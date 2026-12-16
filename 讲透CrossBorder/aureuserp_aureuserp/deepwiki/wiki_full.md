# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [bootstrap/providers.php](bootstrap/providers.php)
- [config/database.php](config/database.php)
- [plugins/webkul/blogs/package.json](plugins/webkul/blogs/package.json)
- [plugins/webkul/blogs/postcss.config.js](plugins/webkul/blogs/postcss.config.js)
- [plugins/webkul/blogs/resources/css/index.css](plugins/webkul/blogs/resources/css/index.css)
- [plugins/webkul/blogs/resources/dist/blogs.css](plugins/webkul/blogs/resources/dist/blogs.css)
- [plugins/webkul/blogs/tailwind.config.js](plugins/webkul/blogs/tailwind.config.js)
- [plugins/webkul/inventories/database/migrations/2026_07_21_130000_provision_company_virtual_locations.php](plugins/webkul/inventories/database/migrations/2026_07_21_130000_provision_company_virtual_locations.php)
- [plugins/webkul/inventories/database/seeders/LocationSeeder.php](plugins/webkul/inventories/database/seeders/LocationSeeder.php)
- [plugins/webkul/inventories/src/Models/Concerns/ChecksCrossCompanyTransfer.php](plugins/webkul/inventories/src/Models/Concerns/ChecksCrossCompanyTransfer.php)
- [plugins/webkul/inventories/src/Observers/CompanyObserver.php](plugins/webkul/inventories/src/Observers/CompanyObserver.php)
- [plugins/webkul/inventories/src/Services/CompanyLocationProvisioner.php](plugins/webkul/inventories/src/Services/CompanyLocationProvisioner.php)
- [plugins/webkul/partners/src/Models/Bank.php](plugins/webkul/partners/src/Models/Bank.php)
- [plugins/webkul/projects/src/Enums/TaskState.php](plugins/webkul/projects/src/Enums/TaskState.php)
- [plugins/webkul/projects/src/Filament/Pages/Dashboard.php](plugins/webkul/projects/src/Filament/Pages/Dashboard.php)
- [plugins/webkul/projects/src/Filament/Widgets/StatsOverviewWidget.php](plugins/webkul/projects/src/Filament/Widgets/StatsOverviewWidget.php)
- [plugins/webkul/projects/src/Filament/Widgets/TaskByStageChart.php](plugins/webkul/projects/src/Filament/Widgets/TaskByStageChart.php)
- [plugins/webkul/projects/src/Filament/Widgets/TaskByStateChart.php](plugins/webkul/projects/src/Filament/Widgets/TaskByStateChart.php)
- [plugins/webkul/projects/src/Filament/Widgets/TopAssigneesWidget.php](plugins/webkul/projects/src/Filament/Widgets/TopAssigneesWidget.php)
- [plugins/webkul/projects/src/Filament/Widgets/TopProjectsWidget.php](plugins/webkul/projects/src/Filament/Widgets/TopProjectsWidget.php)
- [plugins/webkul/projects/src/Models/ActivityPlan.php](plugins/webkul/projects/src/Models/ActivityPlan.php)
- [plugins/webkul/projects/src/Policies/ActivityPlanPolicy.php](plugins/webkul/projects/src/Policies/ActivityPlanPolicy.php)
- [plugins/webkul/recruitments/src/Filament/Pages/Recruitments.php](plugins/webkul/recruitments/src/Filament/Pages/Recruitments.php)
- [plugins/webkul/recruitments/src/Filament/Widgets/ApplicantChartWidget.php](plugins/webkul/recruitments/src/Filament/Widgets/ApplicantChartWidget.php)
- [plugins/webkul/recruitments/src/Filament/Widgets/JobPositionStatsWidget.php](plugins/webkul/recruitments/src/Filament/Widgets/JobPositionStatsWidget.php)
- [plugins/webkul/recruitments/src/Models/Applicant.php](plugins/webkul/recruitments/src/Models/Applicant.php)
- [plugins/webkul/recruitments/src/Models/CandidateSkill.php](plugins/webkul/recruitments/src/Models/CandidateSkill.php)
- [plugins/webkul/support/resources/lang/ar/support.php](plugins/webkul/support/resources/lang/ar/support.php)
- [plugins/webkul/support/resources/lang/en/support.php](plugins/webkul/support/resources/lang/en/support.php)
- [plugins/webkul/support/resources/lang/es/support.php](plugins/webkul/support/resources/lang/es/support.php)
- [plugins/webkul/support/resources/lang/fr/support.php](plugins/webkul/support/resources/lang/fr/support.php)
- [plugins/webkul/support/resources/lang/pt_BR/support.php](plugins/webkul/support/resources/lang/pt_BR/support.php)
- [plugins/webkul/support/src/Exceptions/CrossCompanyException.php](plugins/webkul/support/src/Exceptions/CrossCompanyException.php)
- [plugins/webkul/support/src/Filament/Concerns/HandlesCrossCompanyException.php](plugins/webkul/support/src/Filament/Concerns/HandlesCrossCompanyException.php)
- [plugins/webkul/support/src/Support/CompanyConsistencyGuard.php](plugins/webkul/support/src/Support/CompanyConsistencyGuard.php)
- [plugins/webkul/support/src/SupportServiceProvider.php](plugins/webkul/support/src/SupportServiceProvider.php)
- [plugins/webkul/support/src/Traits/BelongsToCompany.php](plugins/webkul/support/src/Traits/BelongsToCompany.php)
- [plugins/webkul/support/src/Traits/ChecksCompanyConsistency.php](plugins/webkul/support/src/Traits/ChecksCompanyConsistency.php)
- [plugins/webkul/support/src/Traits/HasFilamentDefaults.php](plugins/webkul/support/src/Traits/HasFilamentDefaults.php)
- [plugins/webkul/support/src/Traits/PDFHandler.php](plugins/webkul/support/src/Traits/PDFHandler.php)
- [plugins/webkul/support/src/helpers.php](plugins/webkul/support/src/helpers.php)
- [plugins/webkul/support/tests/Feature/Workflows/CompanyWriteIsolationTest.php](plugins/webkul/support/tests/Feature/Workflows/CompanyWriteIsolationTest.php)
- [plugins/webkul/website/package.json](plugins/webkul/website/package.json)
- [plugins/webkul/website/postcss.config.js](plugins/webkul/website/postcss.config.js)
- [plugins/webkul/website/resources/css/index.css](plugins/webkul/website/resources/css/index.css)
- [plugins/webkul/website/resources/dist/website.css](plugins/webkul/website/resources/dist/website.css)
- [plugins/webkul/website/resources/views/filament/customer/footer/index.blade.php](plugins/webkul/website/resources/views/filament/customer/footer/index.blade.php)
- [plugins/webkul/website/resources/views/filament/customer/header/auth-links.blade.php](plugins/webkul/website/resources/views/filament/customer/header/auth-links.blade.php)
- [plugins/webkul/website/resources/views/filament/customer/pages/homepage.blade.php](plugins/webkul/website/resources/views/filament/customer/pages/homepage.blade.php)
- [plugins/webkul/website/resources/views/filament/customer/resources/page/pages/view-record.blade.php](plugins/webkul/website/resources/views/filament/customer/resources/page/pages/view-record.blade.php)
- [plugins/webkul/website/tailwind.config.js](plugins/webkul/website/tailwind.config.js)
- [postcss.config.js](postcss.config.js)
- [public/css/blogs/blogs.css](public/css/blogs/blogs.css)
- [public/css/website/website.css](public/css/website/website.css)

</details>



AureusERP is an open-source Enterprise Resource Planning (ERP) solution designed for modern businesses, built on Laravel 13 and Filament 5 [README.md:1-55](). The system adopts a modular, plugin-based architecture where business domains and foundational services are packaged into self-contained plugins under the `webkul/*` namespace, orchestrated through service providers and Filament panel providers [bootstrap/providers.php:1-73]().

This page serves as a high-level parent overview of the system. For deep technical specifics, refer to the child pages:
- For architectural patterns, Filament panels (`admin`, `customer`, `pos`), and multi-tenancy, see [System Architecture](#1.1).
- For environment configuration, the `erp:install` command, and asset pipelines, see [Installation and Setup](#1.2).
- For plugin management (`PluginManager`), package definitions, and authoring workflows, see [Plugin System](#1.3).

Sources: [README.md:1-55](), [bootstrap/providers.php:1-73]()

## System Architecture

AureusERP implements a layered architecture combining Laravel 13 services, Livewire 4 reactivity, and Filament 5 admin panels. The core foundation package `Webkul\Support\SupportServiceProvider` provides database dialects, routing macros, and Filament defaults, while specialized panels handle distinct user interfaces (`AdminPanelProvider`, `CustomerPanelProvider`, `PosPanelProvider`) [bootstrap/providers.php:1-42](), [plugins/webkul/support/src/SupportServiceProvider.php:32-92]().

Multi-tenancy is enforced at the company level via `Webkul\Support\Models\Company` and associated context services, ensuring data isolation across business transactions. Access control relies on Filament Shield integration with `Webkul\Security\Models\Role` and granular permissions.

```mermaid
graph TB
    subgraph "Framework Layer"
        Laravel["Laravel 13<br/>app()"]
        Filament["Filament 5<br/>Filament\Panel"]
    end
    
    subgraph "Panel Providers"
        AdminPanel["AdminPanelProvider<br/>bootstrap/providers.php"]
        CustomerPanel["CustomerPanelProvider<br/>bootstrap/providers.php"]
        PosPanel["PosPanelProvider<br/>bootstrap/providers.php"]
    end
    
    subgraph "Core & Support Layer"
        SupportProvider["SupportServiceProvider<br/>plugins/webkul/support/src/SupportServiceProvider.php"]
        CompanyContext["CompanyContext<br/>plugins/webkul/support/src/Services/CompanyContext.php"]
        PluginMgr["PluginManager<br/>Webkul\PluginManager"]
    end
    
    Laravel --> Filament
    Filament --> AdminPanel
    Filament --> CustomerPanel
    Filament --> PosPanel
    AdminPanel --> SupportProvider
    SupportProvider --> CompanyContext
    SupportProvider --> PluginMgr
```

For detailed information on plugin wiring, panel configurations, multi-tenancy (`CompanyScope`), and permission management, see [System Architecture](#1.1).

Sources: [bootstrap/providers.php:1-42](), [plugins/webkul/support/src/SupportServiceProvider.php:32-92]()

## Installation and Setup

Setting up AureusERP in a development or production environment is managed through standard Laravel CLI tooling and custom artisan commands. The primary installation routine is executed via `php artisan erp:install`, which runs database migrations, core seeders, Filament Shield role generation, and initial administrator configuration [README.md:160-197]().

Asset compilation is powered by Vite and Tailwind CSS 4, aligning frontend assets across plugins (`public/css/website/website.css`) [public/css/website/website.css:1-1](). Environment settings (`.env`) and database connection strings (`config/database.php`) dictate multi-database driver compatibility (MySQL, MariaDB, PostgreSQL).

```mermaid
graph LR
    subgraph "CLI & Initialization"
        ArtisanCommand["php artisan erp:install<br/>Console/Commands"]
        DatabaseSeeder["DatabaseSeeder<br/>plugins/webkul/support/src/Database/Seeders/DatabaseSeeder.php"]
    end
    
    subgraph "Configuration & Build"
        EnvConfig[".env & config/database.php"]
        VitePipeline["Vite Asset Pipeline<br/>package.json"]
    end
    
    ArtisanCommand --> DatabaseSeeder
    DatabaseSeeder --> EnvConfig
    VitePipeline --> ArtisanCommand
```

For comprehensive instructions on running migrations, setting up Docker/production assets, and configuring environment variables, see [Installation and Setup](#1.2).

Sources: [README.md:160-197](), [plugins/webkul/support/src/SupportServiceProvider.php:49-92](), [public/css/website/website.css:1-1]()

## Plugin System

The AureusERP ecosystem is organized into independent, modular plugins registered in `bootstrap/providers.php` [bootstrap/providers.php:1-73](). Each plugin extends `Webkul\PluginManager\PackageServiceProvider` and defines its metadata, migrations, settings, and dependencies using the `Webkul\PluginManager\Package` fluent definition API [plugins/webkul/support/src/SupportServiceProvider.php:42-92]().

The `PluginManager` provides administrative oversight, tracking installation states, executing dynamic installation/uninstallation routines (`down()` migrations and cleanup), and managing inter-plugin dependencies (`plugin_dependencies` table).

```mermaid
graph TD
    subgraph "Plugin Definition"
        PackageConfig["PackageServiceProvider<br/>Webkul\PluginManager\Package"]
        SupportProvider["SupportServiceProvider<br/>plugins/webkul/support/src/SupportServiceProvider.php"]
    end
    
    subgraph "Management & Execution"
        PluginManagerResource["PluginResource<br/>Webkul\PluginManager"]
        PluginTable["plugins & plugin_dependencies<br/>Database Tables"]
    end
    
    PackageConfig --> SupportProvider
    SupportProvider --> PluginManagerResource
    PluginManagerResource --> PluginTable
```

For details on authoring custom plugins, handling package definitions, and managing install/uninstall workflows, see [Plugin System](#1.3).

Sources: [bootstrap/providers.php:1-73](), [plugins/webkul/support/src/SupportServiceProvider.php:42-92]()

## High-Level Business Domains

AureusERP covers comprehensive enterprise workflows by distributing functionality across specialized plugins and navigation groups. Below is an overview of the primary business domains integrated into the system:

| Business Domain | Core Plugins & Namespace | Key Responsibilities |
|-----------------|--------------------------|----------------------|
| **Sales** | `webkul/sales`, `webkul/product`, `webkul/partner` | Quotations, sales orders, price lists, customer management, and sales order lifecycles. |
| **Purchase** | `webkul/purchases`, `webkul/partner` | Vendor purchase orders, purchase agreements (requisitions), and supplier pricing. |
| **Inventory** | `webkul/inventories`, `webkul/barcode` | Stock levels, warehouse operations (receipts, deliveries, internal transfers), lots/serial numbers, and barcode scanning. |
| **Accounting** | `webkul/accounts`, `webkul/invoice`, `webkul/payment` | Unified `AccountMove` documents (invoices, bills, credit notes), chart of accounts, journals, taxes, and payments. |
| **Manufacturing** | `webkul/manufacturing` | Manufacturing orders, work orders, bills of material (BoM), and work center capacity planning. |
| **Point of Sale (POS)** | `webkul/point-of-sale` | Offline-first Vue till application, sessions, cash registers, restaurant floor plans, and receipt printing. |
| **CRM** | `webkul/crm` | Lead tracking, sales opportunities, Kanban pipelines, and sales team assignments. |
| **HR & Time** | `webkul/employee`, `webkul/time-off`, `webkul/timesheet`, `webkul/recruitments` | Employee profiles, departments, time-off requests, leave approvals, timesheet tracking, and recruitment pipelines. |

Sources: [bootstrap/providers.php:1-73](), [plugins/webkul/support/src/SupportServiceProvider.php:32-92]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.scribe/.filehashes](.scribe/.filehashes)
- [.scribe/auth.md](.scribe/auth.md)
- [CHANGELOG.md](CHANGELOG.md)
- [app/Providers/Filament/AdminPanelProvider.php](app/Providers/Filament/AdminPanelProvider.php)
- [bootstrap/app.php](bootstrap/app.php)
- [plugins/webkul/contacts/src/ContactPlugin.php](plugins/webkul/contacts/src/ContactPlugin.php)
- [plugins/webkul/employees/src/EmployeePlugin.php](plugins/webkul/employees/src/EmployeePlugin.php)
- [plugins/webkul/inventories/src/InventoryPlugin.php](plugins/webkul/inventories/src/InventoryPlugin.php)
- [plugins/webkul/inventories/src/Models/Concerns/ChecksCrossCompanyTransfer.php](plugins/webkul/inventories/src/Models/Concerns/ChecksCrossCompanyTransfer.php)
- [plugins/webkul/invoices/src/InvoicePlugin.php](plugins/webkul/invoices/src/InvoicePlugin.php)
- [plugins/webkul/projects/src/ProjectPlugin.php](plugins/webkul/projects/src/ProjectPlugin.php)
- [plugins/webkul/purchases/src/PurchasePlugin.php](plugins/webkul/purchases/src/PurchasePlugin.php)
- [plugins/webkul/recruitments/src/RecruitmentPlugin.php](plugins/webkul/recruitments/src/RecruitmentPlugin.php)
- [plugins/webkul/sales/src/SalePlugin.php](plugins/webkul/sales/src/SalePlugin.php)
- [plugins/webkul/security/routes/api.php](plugins/webkul/security/routes/api.php)
- [plugins/webkul/security/src/Http/Controllers/API/V1/AuthController.php](plugins/webkul/security/src/Http/Controllers/API/V1/AuthController.php)
- [plugins/webkul/security/src/Models/Scopes/OwnershipScope.php](plugins/webkul/security/src/Models/Scopes/OwnershipScope.php)
- [plugins/webkul/security/src/SecurityServiceProvider.php](plugins/webkul/security/src/SecurityServiceProvider.php)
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
- [plugins/webkul/support/src/Models/Scopes/AllowedCompanyScope.php](plugins/webkul/support/src/Models/Scopes/AllowedCompanyScope.php)
- [plugins/webkul/support/src/Models/Scopes/CompaniesScope.php](plugins/webkul/support/src/Models/Scopes/CompaniesScope.php)
- [plugins/webkul/support/src/Models/Scopes/CompanyScope.php](plugins/webkul/support/src/Models/Scopes/CompanyScope.php)
- [plugins/webkul/support/src/Services/CompanyContext.php](plugins/webkul/support/src/Services/CompanyContext.php)
- [plugins/webkul/support/src/Support/CompanyConsistencyGuard.php](plugins/webkul/support/src/Support/CompanyConsistencyGuard.php)
- [plugins/webkul/support/src/SupportPlugin.php](plugins/webkul/support/src/SupportPlugin.php)
- [plugins/webkul/support/src/SupportServiceProvider.php](plugins/webkul/support/src/SupportServiceProvider.php)
- [plugins/webkul/support/src/Traits/BelongsToCompany.php](plugins/webkul/support/src/Traits/BelongsToCompany.php)
- [plugins/webkul/support/src/Traits/ChecksCompanyConsistency.php](plugins/webkul/support/src/Traits/ChecksCompanyConsistency.php)
- [plugins/webkul/support/src/Traits/HasFilamentDefaults.php](plugins/webkul/support/src/Traits/HasFilamentDefaults.php)
- [plugins/webkul/support/src/Traits/PDFHandler.php](plugins/webkul/support/src/Traits/PDFHandler.php)
- [plugins/webkul/support/src/helpers.php](plugins/webkul/support/src/helpers.php)
- [plugins/webkul/support/tests/Feature/Workflows/CompanyWriteIsolationTest.php](plugins/webkul/support/tests/Feature/Workflows/CompanyWriteIsolationTest.php)
- [plugins/webkul/time-off/src/TimeOffPlugin.php](plugins/webkul/time-off/src/TimeOffPlugin.php)
- [plugins/webkul/website/src/WebsitePlugin.php](plugins/webkul/website/src/WebsitePlugin.php)
- [public/css/support/support.css](public/css/support/support.css)
- [resources/css/filament/admin/theme.css](resources/css/filament/admin/theme.css)
- [routes/web.php](routes/web.php)
- [vite.config.js](vite.config.js)

</details>



## Purpose and Scope

This document details the architectural foundation of the AureusERP system. It covers the modular plugin-based structure, Filament panel providers (`admin`, `customer`, and `pos`), multi-tenancy implementation via companies, `CompanyScope`, and `AllowedCompanyScope`, as well as permission management integrated with Filament Shield.

For installation instructions, see [Installation and Setup](#1.2). For details on plugin development, see [Plugin System](#1.3).

---

## Layered Architecture Overview

The codebase is organized into a four-tier architecture separating the framework foundation, core infrastructure, business domain plugins, and data persistence layers.

```mermaid
graph TB
    subgraph "Framework Layer"
        Laravel["Illuminate\Foundation\Application"]
        Filament["Filament\Panel"]
        FilamentShield["BezhanSalleh\FilamentShield\FilamentShieldPlugin"]
    end
    
    subgraph "Core Infrastructure"
        AdminPanel["App\Providers\Filament\AdminPanelProvider"]
        Support["Webkul\Support\SupportServiceProvider"]
        PluginMgr["Webkul\PluginManager\PluginManagerServiceProvider"]
        PermMgr["Webkul\Support\PermissionManager"]
    end
    
    subgraph "Business Domain Plugins"
        Sales["Webkul\Sale\SalePlugin"]
        Purchase["Webkul\Purchase\PurchasePlugin"]
        Inventory["Webkul\Inventory\InventoryPlugin"]
        Invoice["Webkul\Invoice\InvoicePlugin"]
        Website["Webkul\Website\WebsitePlugin"]
    end
    
    subgraph "Data Layer"
        Models["Illuminate\Database\Eloquent\Model"]
        DB[("Database\nPostgreSQL / MySQL")]
    end
    
    Laravel --> Filament
    Filament --> AdminPanel
    FilamentShield --> PermMgr
    
    AdminPanel --> Support
    AdminPanel --> PluginMgr
    AdminPanel --> FilamentShield
    
    Support --> PermMgr
    PluginMgr --> Support
    
    Sales --> Support
    Purchase --> Support
    Inventory --> Support
    Invoice --> Support
    Website --> Support
    
    Sales --> Models
    Purchase --> Models
    Inventory --> Models
    Invoice --> Models
    Website --> Models
    
    Models --> DB
```

**Sources:** [app/Providers/Filament/AdminPanelProvider.php:1-120](), [plugins/webkul/support/src/SupportServiceProvider.php:1-92](), [plugins/webkul/website/src/WebsitePlugin.php:1-108]()

---

## Filament Panel Providers

The application registers multiple distinct Filament panels to isolate administrative, customer portal, and point-of-sale interfaces.

### Admin Panel Provider (`admin`)

The primary back-office panel is configured in `AdminPanelProvider`. It establishes global table configurations, branding, and core plugins [app/Providers/Filament/AdminPanelProvider.php:32-120]():

- **Path & ID**: Configured with id `admin` at path `/admin` [app/Providers/Filament/AdminPanelProvider.php:40-41]().
- **Theme & Branding**: Uses a compiled custom stylesheet `resources/css/filament/admin/theme.css`, custom logo, and favicon [app/Providers/Filament/AdminPanelProvider.php:42-46]().
- **Global Table Defaults**: Bootstraps tables with loading skeletons and large filter forms [app/Providers/Filament/AdminPanelProvider.php:57-59]().
- **Navigation Groups**: Maps enumeration cases from `Webkul\Support\Enums\NavigationGroup` to Filament navigation groups [app/Providers/Filament/AdminPanelProvider.php:67-75]().
- **Plugins**: Registers `FilamentShieldPlugin` and `SpatieTranslatablePlugin` [app/Providers/Filament/AdminPanelProvider.php:76-97]().
- **Middleware**: Applies cookie encryption, session start, localization via `SetLocale`, and brand settings via `ApplyBrandSettings` [app/Providers/Filament/AdminPanelProvider.php:99-111]().
- **Multi-Factor Authentication**: Enforces `AppAuthentication` with recovery capabilities [app/Providers/Filament/AdminPanelProvider.php:115-118]().

**Sources:** [app/Providers/Filament/AdminPanelProvider.php:32-120]()

### Customer and POS Panels

Additional panels are contributed dynamically by plugins such as `WebsitePlugin` for customer portals [plugins/webkul/website/src/WebsitePlugin.php:41-88]() and the POS plugin for point-of-sale registers. Each panel configures its own authentication guards, resources, clusters, and navigation hooks independently while sharing the underlying Eloquent models and database tables.

**Sources:** [plugins/webkul/website/src/WebsitePlugin.php:41-108]()

---

## Plugin-Based Architecture

AureusERP relies on a modular package architecture where business domains (Sales, Purchase, Inventory, Accounting, etc.) are packaged as independent plugins.

```mermaid
classDiagram
    class PackageServiceProvider {
        +string $name
        +string $viewNamespace
        +configureCustomPackage(Package $package)
        +packageBooted()
    }
    
    class SupportServiceProvider {
        +static string $name
        +configureCustomPackage(Package $package)
        +packageBooted()
    }
    
    class WebsitePlugin {
        +getId() string
        +register(Panel $panel)
        +boot(Panel $panel)
    }
    
    PackageServiceProvider <|-- SupportServiceProvider
    WebsitePlugin ..|> Filament\Contracts\Plugin
```

**Sources:** [plugins/webkul/support/src/SupportServiceProvider.php:32-94](), [plugins/webkul/website/src/WebsitePlugin.php:23-113]()

Each plugin extends base package service providers to register migrations, seeders, views, translation files, and settings classes. The `PluginManager` tracks installation state in the `plugins` and `plugin_dependencies` database tables [plugins/webkul/support/src/SupportServiceProvider.php:49-51]().

**Sources:** [plugins/webkul/support/src/SupportServiceProvider.php:49-51](), [plugins/webkul/website/src/WebsitePlugin.php:23-113]()

---

## Multi-Tenancy via Companies and Scopes

Multi-tenancy is enforced through the `Company` model and query scoping mechanisms (`CompanyScope`, `AllowedCompanyScope`).

```mermaid
graph TB
    subgraph "Multi-Tenancy Execution Flow"
        Request["Incoming Request"] --> Context["Webkul\Support\Services\CompanyContext"]
        Context --> ActiveID["Active Company ID"]
        ActiveID --> Scope["Webkul\Support\Models\Scopes\CompanyScope"]
        Scope --> Query["Eloquent Query Builder"]
        Query --> DB[(Database Table with company_id)]
    end
```

### Key Multi-Tenancy Components

- **`Company` Model**: Represents operational business entities and branches hierarchically using a `parent_id` foreign key.
- **`CompanyScope`**: Automatically applies a `company_id` constraint to Eloquent queries based on the user's active session context.
- **`AllowedCompanyScope`**: Restricts record visibility to companies explicitly associated with the authenticated user via the `user_allowed_companies` pivot table [plugins/webkul/support/database/migrations/2024_12_10_100944_create_user_allowed_companies_table.php]().
- **`CrossCompanyException`**: Thrown when a write operation attempts to cross tenant boundaries without authorization [plugins/webkul/support/src/Exceptions/CrossCompanyException.php]().

**Sources:** [plugins/webkul/support/src/Services/CompanyContext.php](), [plugins/webkul/support/src/Models/Scopes/CompanyScope.php](), [plugins/webkul/support/src/Models/Scopes/AllowedCompanyScope.php](), [plugins/webkul/support/src/Exceptions/CrossCompanyException.php]()

---

## Permission Management with Filament Shield

Access control is unified across all plugins using `FilamentShieldPlugin` paired with Spatie's permissions package.

```mermaid
graph LR
    User["Webkul\Security\Models\User"] --> Roles["Webkul\Security\Models\Role"]
    Roles --> Permissions["Spatie\Permission\Models\Permission"]
    
    AdminPanelProvider --> ShieldPlugin["BezhanSalleh\FilamentShield\FilamentShieldPlugin"]
    ShieldPlugin --> PermManager["Webkul\Support\PermissionManager"]
    PermManager --> ConflictResolution["Namespace & Conflict Resolver"]
```

### Permission Key Resolution

To prevent naming collisions between plugins that define identically named resources (e.g., `ProductCategoryResource` in both the Invoices and Sales plugins), the system intercepts permission generation through `PermissionManager` to prefix resource keys with their respective plugin identifiers.

Policies evaluate these generated keys explicitly (e.g., `view_any_invoice_product::category`) against the authenticated user instance.

**Sources:** [app/Providers/Filament/AdminPanelProvider.php:76-94](), [plugins/webkul/support/src/SupportServiceProvider.php:96-106]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bootstrap/providers.php](bootstrap/providers.php)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [plugins/webkul/accounts/database/migrations/2025_01_30_054955_create_accounts_account_companies_table.php](plugins/webkul/accounts/database/migrations/2025_01_30_054955_create_accounts_account_companies_table.php)
- [plugins/webkul/accounts/database/seeders/AccountSeeder.php](plugins/webkul/accounts/database/seeders/AccountSeeder.php)
- [plugins/webkul/accounts/database/seeders/AccountTagSeeder.php](plugins/webkul/accounts/database/seeders/AccountTagSeeder.php)
- [plugins/webkul/accounts/database/seeders/IncotermSeeder.php](plugins/webkul/accounts/database/seeders/IncotermSeeder.php)
- [plugins/webkul/accounts/database/seeders/JournalSeeder.php](plugins/webkul/accounts/database/seeders/JournalSeeder.php)
- [plugins/webkul/accounts/database/seeders/PaymentDueTermSeeder.php](plugins/webkul/accounts/database/seeders/PaymentDueTermSeeder.php)
- [plugins/webkul/accounts/database/seeders/PaymentMethodLineSeeder.php](plugins/webkul/accounts/database/seeders/PaymentMethodLineSeeder.php)
- [plugins/webkul/accounts/database/seeders/PaymentTermSeeder.php](plugins/webkul/accounts/database/seeders/PaymentTermSeeder.php)
- [plugins/webkul/blogs/package.json](plugins/webkul/blogs/package.json)
- [plugins/webkul/blogs/postcss.config.js](plugins/webkul/blogs/postcss.config.js)
- [plugins/webkul/blogs/resources/css/index.css](plugins/webkul/blogs/resources/css/index.css)
- [plugins/webkul/blogs/resources/dist/blogs.css](plugins/webkul/blogs/resources/dist/blogs.css)
- [plugins/webkul/blogs/tailwind.config.js](plugins/webkul/blogs/tailwind.config.js)
- [plugins/webkul/invoices/src/Models/Bill.php](plugins/webkul/invoices/src/Models/Bill.php)
- [plugins/webkul/invoices/src/Models/CreditNote.php](plugins/webkul/invoices/src/Models/CreditNote.php)
- [plugins/webkul/invoices/src/Models/Invoice.php](plugins/webkul/invoices/src/Models/Invoice.php)
- [plugins/webkul/invoices/src/Models/Refund.php](plugins/webkul/invoices/src/Models/Refund.php)
- [plugins/webkul/plugin-manager/src/Console/Commands/InstallERP.php](plugins/webkul/plugin-manager/src/Console/Commands/InstallERP.php)
- [plugins/webkul/products/database/seeders/DatabaseSeeder.php](plugins/webkul/products/database/seeders/DatabaseSeeder.php)
- [plugins/webkul/products/database/seeders/ProductCategorySeeder.php](plugins/webkul/products/database/seeders/ProductCategorySeeder.php)
- [plugins/webkul/website/package.json](plugins/webkul/website/package.json)
- [plugins/webkul/website/postcss.config.js](plugins/webkul/website/postcss.config.js)
- [plugins/webkul/website/resources/css/index.css](plugins/webkul/website/resources/css/index.css)
- [plugins/webkul/website/resources/dist/website.css](plugins/webkul/website/resources/dist/website.css)
- [plugins/webkul/website/resources/views/filament/customer/footer/index.blade.php](plugins/webkul/website/resources/views/filament/customer/footer/index.blade.php)
- [plugins/webkul/website/resources/views/filament/customer/header/auth-links.blade.php](plugins/webkul/website/resources/views/filament/customer/header/auth-links.blade.php)
- [plugins/webkul/website/resources/views/filament/customer/pages/homepage.blade.php](plugins/webkul/website/resources/views/filament/customer/pages/homepage.blade.php)
- [plugins/webkul/website/resources/views/filament/customer/resources/page/pages/view-record.blade.php](plugins/webkul/website/resources/views/filament/customer/resources/page/pages/view-record.blade.php)
- [plugins/webkul/website/tailwind.config.js](plugins/webkul/website/tailwind.config.js)
- [postcss.config.js](postcss.config.js)
- [public/css/blogs/blogs.css](public/css/blogs/blogs.css)
- [public/css/filament/filament/app.css](public/css/filament/filament/app.css)
- [public/css/website/website.css](public/css/website/website.css)
- [public/js/filament/filament/app.js](public/js/filament/filament/app.js)
- [public/js/filament/forms/components/code-editor.js](public/js/filament/forms/components/code-editor.js)
- [public/js/filament/forms/components/date-time-picker.js](public/js/filament/forms/components/date-time-picker.js)
- [public/js/filament/forms/components/file-upload.js](public/js/filament/forms/components/file-upload.js)
- [public/js/filament/forms/components/markdown-editor.js](public/js/filament/forms/components/markdown-editor.js)
- [public/js/filament/forms/components/rich-editor.js](public/js/filament/forms/components/rich-editor.js)
- [public/js/filament/forms/components/select.js](public/js/filament/forms/components/select.js)
- [public/js/filament/schemas/schemas.js](public/js/filament/schemas/schemas.js)
- [public/js/filament/support/support.js](public/js/filament/support/support.js)
- [public/js/filament/tables/components/columns/select.js](public/js/filament/tables/components/columns/select.js)
- [public/js/filament/tables/tables.js](public/js/filament/tables/tables.js)
- [public/js/filament/widgets/components/chart.js](public/js/filament/widgets/components/chart.js)
- [public/js/filament/widgets/components/stats-overview/stat/chart.js](public/js/filament/widgets/components/stats-overview/stat/chart.js)

</details>



This document covers the installation, configuration, and build pipeline of the AureusERP system, detailing the core ERP installation command [plugins/webkul/plugin-manager/src/Console/Commands/InstallERP.php:32-38](), database migrations and seeders, `.env` and `config/` settings, asset compilation workflows via Vite [composer.json:82](), and production/Docker deployment assets. For information regarding plugin architecture, consult [Plugin System](#1.3). For system-wide architectural patterns, see [System Architecture](#1.1).

---

## Overview

AureusERP is structured as a modular Laravel application [composer.json:2-4]() driven by Filament panel providers [bootstrap/providers.php:4-6]() and a dynamic plugin registration engine [bootstrap/providers.php:7-72](). Deployment and setup are handled through automated Artisan commands, environment configurations, and a Node-based asset build pipeline [composer.json:82]().

---

## Core ERP Installation (`erp:install`)

### Installation Command & Execution Flow

The primary entry point for setting up the database and initializing administrative users is the `erp:install` Artisan command implemented by `InstallERP` [plugins/webkul/plugin-manager/src/Console/Commands/InstallERP.php:25-39]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        Cmd["InstallERP.php\n(Webkul\\PluginManager\\Console\\Commands\\InstallERP)"]
        Method["handle()\nplugins/webkul/plugin-manager/src/Console/Commands/InstallERP.php"]
        Check["isAlreadyInstalled()\nstorage/installed"]
        Migrate["runMigrations()\nartisan migrate"]
        Shield["generateRolesAndPermissions()\nBezhanSalleh\\FilamentShield"]
        Seed["runSeeder()\nartisan db:seed"]
        Admin["createAdminUser()\nusers table"]
    end

    subgraph "Natural Language Space"
        Start["Run php artisan erp:install"] --> CheckInst{"Already Installed?"}
        CheckInst -->|Yes| Confirm["Prompt Reinstallation"]
        CheckInst -->|No| RunFlow["Execute Setup Pipeline"]
        RunFlow --> Migrate
        Migrate --> Shield
        Shield --> Seed
        Seed --> Admin
    end

    Cmd --> Method
    Method --> Check
    Method --> Migrate
    Method --> Shield
    Method --> Seed
    Method --> Admin

    style Cmd fill:#none
    style Method fill:#none
```
*Figure 1: Natural Language to Code Entity Mapping for Installation*

**Command Signature and Options:**
- `--force`: Force reinstallation without interactive prompt.
- `--admin-name`: Admin user name [plugins/webkul/plugin-manager/src/Console/Commands/InstallERP.php:34]().
- `--admin-email`: Admin user email [plugins/webkul/plugin-manager/src/Console/Commands/InstallERP.php:35]().
- `--admin-password`: Admin user password [plugins/webkul/plugin-manager/src/Console/Commands/InstallERP.php:36]().
- `--country`: Country code for default currency derivation [plugins/webkul/plugin-manager/src/Console/Commands/InstallERP.php:37]().
- `--currency`: Currency ISO code for default company [plugins/webkul/plugin-manager/src/Console/Commands/InstallERP.php:38]().

```mermaid
flowchart TD
    Start["php artisan erp:install"] --> CheckInstalled{"storage/installed exists?"}
    CheckInstalled -->|Yes| CheckForce{"--force flag present?"}
    CheckInstalled -->|No| RunMigrations["runMigrations()"]
    
    CheckForce -->|Yes| Wipe["wipeDatabase() migrate:fresh"]
    CheckForce -->|No| Cancel["Abort Installation"]
    
    Wipe --> RunMigrations
    RunMigrations --> GenerateRoles["generateRolesAndPermissions()"]
    GenerateRoles --> StorageLink["storageLink()"]
    StorageLink --> ResolveLoc["resolveLocalisation()"]
    ResolveLoc --> RunSeeders["runSeeder() db:seed"]
    RunSeeders --> CreateAdmin["createAdminUser()"]
    CreateAdmin --> MarkInstalled["markAsInstalled()"]
    MarkInstalled --> DispatchEvent["Event: aureus.installed"]
    DispatchEvent --> Done["Installation Successful"]

    classDef default stroke:#000,fill:none;
```
*Figure 2: Installation Workflow Architecture*

Sources: [plugins/webkul/plugin-manager/src/Console/Commands/InstallERP.php:32-96]()

---

## Migrations and Seeders

### Database Migrations Architecture

AureusERP coordinates migrations across core packages and modular plugins [composer.json:89-94](). 
- **Core Migrations**: Establish foundational tables including `users`, `roles`, `permissions`, `companies`, `plugins`, `plugin_dependencies`, and `settings`.
- **Plugin Migrations**: Injected via service providers and executed during plugin registration or `php artisan migrate`.
- **Postgres Sequence Sync**: `Package::syncPostgresSequences()` is called after seeding to synchronize serial sequence counters in PostgreSQL environments [plugins/webkul/plugin-manager/src/Console/Commands/InstallERP.php:217]().

```mermaid
flowchart TD
    subgraph "Migration Pipeline"
        Start["artisan migrate"] --> Core["Run Core Framework Migrations"]
        Core --> PluginMigrate["Run Plugin Migrations from plugins/*/database/migrations"]
        PluginMigrate --> SettingsMigrate["Run Settings Migrations from database/settings"]
        SettingsMigrate --> SeedExec["Execute Database Seeders db:seed"]
        SeedExec --> SyncSeq["Package::syncPostgresSequences()"]
    end

    classDef default stroke:#000,fill:none;
```
*Figure 3: Migration and Seeding Pipeline*

Sources: [plugins/webkul/plugin-manager/src/Console/Commands/InstallERP.php:197-220](), [composer.json:89-94]()

---

## Environment and Configuration Settings (`.env` and `config/`)

### Environment Settings (`.env.example`)

The root configuration template relies on standard Laravel keys alongside AureusERP-specific configurations. Key environmental controls include:
- `APP_NAME`, `APP_ENV`, `APP_KEY`, `APP_DEBUG`, `APP_URL`
- Database drivers (`DB_CONNECTION=sqlite`, `mysql`, `pgsql`)
- Queue and cache drivers (`QUEUE_CONNECTION=database`, `CACHE_STORE=database`)

### Configuration Files (`config/`)

Configuration files control package bindings, authentication guards, media libraries, and API generation parameters:
- `config/filament.php`: Admin panel branding and path configurations.
- `config/sanctum.php`: API token authentication settings for mobile and headless integration.
- `config/scribe.php`: API documentation generator configuration.

Sources: [composer.json:11-39](), [composer.lock:1-125]()

---

## Asset Build Pipeline (`vite`, `package.json`)

### Frontend Dependencies and Compilation

AureusERP utilizes Vite alongside Laravel and Livewire for asset compilation. The primary scripts and dev runners are declared in `composer.json` and package manifests.

```mermaid
graph TB
    subgraph "Code Entity Space"
        PackageJSON["package.json\n(Root and plugin manifests)"]
        ViteConfig["vite.config.js\n(Asset bundling rules)"]
        ComposerScript["Composer Dev Script\n(Concurrent servers & Vite)"]
    end

    subgraph "Natural Language Space"
        DevCmd["Run composer dev"] --> Concurrently["Execute concurrently: serve, queue, pail, vite"]
        Concurrently --> ViteBuild["Compile Tailwind v4 assets via Vite"]
    end

    ComposerScript --> PackageJSON
    PackageJSON --> ViteConfig
    PackageJSON --> DevCmd

    style PackageJSON fill:#none
    style ViteConfig fill:#none
    style ComposerScript fill:#none
```
*Figure 4: Asset Build Pipeline Architecture*

**Development Command Definition:**
```json
"dev": [
    "Composer\\Config::disableProcessTimeout",
    "npx concurrently -c \"#93c5fd,#c4b5fd,#fb7185,#fdba74\" \"php artisan serve\" \"php artisan queue:listen --tries=1\" \"php artisan pail --timeout=0\" \"npm run dev\" --names=server,queue,logs,vite"
]
```
Sources: [composer.json:80-83]()

---

## Docker and Production Deployment Assets

### Production Deployment Strategy

For production environments, AureusERP requires:
1. **Environment Initialization**: Copy `.env.example` to `.env`, generate `APP_KEY`.
2. **Dependency Optimization**: Execute `composer install --no-dev --optimize-autoloader`.
3. **Asset Compilation**: Run `npm ci && npm run build` to compile production assets.
4. **Database & Storage Setup**: Run `php artisan erp:install` (or `php artisan migrate --force` followed by `php artisan db:seed`).
5. **Queue & Scheduler Workers**: Configure Supervisor to manage `php artisan queue:work` and cron to run `php artisan schedule:run`.

Sources: [composer.json:63-84](), [plugins/webkul/plugin-manager/src/Console/Commands/InstallERP.php:60-96]()

---

## Verification and Troubleshooting

### Verification Checklist

1. Verify the installation marker file exists: `storage/installed` [plugins/webkul/plugin-manager/src/Console/Commands/InstallERP.php:103]().
2. Confirm migrations have run successfully: `php artisan migrate:status`.
3. Verify Filament Shield roles are generated [plugins/webkul/plugin-manager/src/Console/Commands/InstallERP.php:225]().
4. Access the administration panel at `/admin`.

Sources: [plugins/webkul/plugin-manager/src/Console/Commands/InstallERP.php:101-106](), [plugins/webkul/plugin-manager/src/Console/Commands/InstallERP.php:225-235]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [database/seeders/DatabaseSeeder.php](database/seeders/DatabaseSeeder.php)
- [plugins/webkul/chatter/src/Services/ChatterCleanupService.php](plugins/webkul/chatter/src/Services/ChatterCleanupService.php)
- [plugins/webkul/contacts/src/ContactPlugin.php](plugins/webkul/contacts/src/ContactPlugin.php)
- [plugins/webkul/employees/database/migrations/2025_08_20_082638_add_unique_user_id_to_employees_employees_table.php](plugins/webkul/employees/database/migrations/2025_08_20_082638_add_unique_user_id_to_employees_employees_table.php)
- [plugins/webkul/employees/src/EmployeePlugin.php](plugins/webkul/employees/src/EmployeePlugin.php)
- [plugins/webkul/fields/src/Policies/FieldPolicy.php](plugins/webkul/fields/src/Policies/FieldPolicy.php)
- [plugins/webkul/full-calendar/src/FullCalendarServiceProvider.php](plugins/webkul/full-calendar/src/FullCalendarServiceProvider.php)
- [plugins/webkul/inventories/src/InventoryPlugin.php](plugins/webkul/inventories/src/InventoryPlugin.php)
- [plugins/webkul/invoices/src/InvoicePlugin.php](plugins/webkul/invoices/src/InvoicePlugin.php)
- [plugins/webkul/plugin-manager/.gitignore](plugins/webkul/plugin-manager/.gitignore)
- [plugins/webkul/plugin-manager/database/seeders/PluginSeeder.php](plugins/webkul/plugin-manager/database/seeders/PluginSeeder.php)
- [plugins/webkul/plugin-manager/package-lock.json](plugins/webkul/plugin-manager/package-lock.json)
- [plugins/webkul/plugin-manager/package.json](plugins/webkul/plugin-manager/package.json)
- [plugins/webkul/plugin-manager/resources/css/index.css](plugins/webkul/plugin-manager/resources/css/index.css)
- [plugins/webkul/plugin-manager/resources/dist/plugin.css](plugins/webkul/plugin-manager/resources/dist/plugin.css)
- [plugins/webkul/plugin-manager/resources/lang/ar/filament/resources/plugin.php](plugins/webkul/plugin-manager/resources/lang/ar/filament/resources/plugin.php)
- [plugins/webkul/plugin-manager/resources/lang/ar/views/uninstall-modal.php](plugins/webkul/plugin-manager/resources/lang/ar/views/uninstall-modal.php)
- [plugins/webkul/plugin-manager/resources/lang/en/filament/resources/plugin.php](plugins/webkul/plugin-manager/resources/lang/en/filament/resources/plugin.php)
- [plugins/webkul/plugin-manager/resources/lang/en/views/uninstall-modal.php](plugins/webkul/plugin-manager/resources/lang/en/views/uninstall-modal.php)
- [plugins/webkul/plugin-manager/resources/views/uninstall-modal.blade.php](plugins/webkul/plugin-manager/resources/views/uninstall-modal.blade.php)
- [plugins/webkul/plugin-manager/src/Console/Commands/InstallCommand.php](plugins/webkul/plugin-manager/src/Console/Commands/InstallCommand.php)
- [plugins/webkul/plugin-manager/src/Console/Commands/UninstallCommand.php](plugins/webkul/plugin-manager/src/Console/Commands/UninstallCommand.php)
- [plugins/webkul/plugin-manager/src/Filament/Resources/PluginResource.php](plugins/webkul/plugin-manager/src/Filament/Resources/PluginResource.php)
- [plugins/webkul/plugin-manager/src/Filament/Resources/PluginResource/Pages/ListPlugins.php](plugins/webkul/plugin-manager/src/Filament/Resources/PluginResource/Pages/ListPlugins.php)
- [plugins/webkul/plugin-manager/src/Models/Plugin.php](plugins/webkul/plugin-manager/src/Models/Plugin.php)
- [plugins/webkul/plugin-manager/src/Package.php](plugins/webkul/plugin-manager/src/Package.php)
- [plugins/webkul/plugin-manager/src/PluginManagerServiceProvider.php](plugins/webkul/plugin-manager/src/PluginManagerServiceProvider.php)
- [plugins/webkul/plugin-manager/src/Policies/PluginPolicy.php](plugins/webkul/plugin-manager/src/Policies/PluginPolicy.php)
- [plugins/webkul/projects/resources/lang/ar/filament/resources/task.php](plugins/webkul/projects/resources/lang/ar/filament/resources/task.php)
- [plugins/webkul/projects/src/ProjectPlugin.php](plugins/webkul/projects/src/ProjectPlugin.php)
- [plugins/webkul/purchases/src/PurchasePlugin.php](plugins/webkul/purchases/src/PurchasePlugin.php)
- [plugins/webkul/recruitments/src/RecruitmentPlugin.php](plugins/webkul/recruitments/src/RecruitmentPlugin.php)
- [plugins/webkul/sales/src/SalePlugin.php](plugins/webkul/sales/src/SalePlugin.php)
- [plugins/webkul/support/src/SupportPlugin.php](plugins/webkul/support/src/SupportPlugin.php)
- [plugins/webkul/time-off/src/TimeOffPlugin.php](plugins/webkul/time-off/src/TimeOffPlugin.php)
- [plugins/webkul/website/src/WebsitePlugin.php](plugins/webkul/website/src/WebsitePlugin.php)
- [public/css/plugins/plugins.css](public/css/plugins/plugins.css)
- [routes/web.php](routes/web.php)

</details>



This document describes the modular plugin architecture in AureusERP, covering the `PluginManager` component, `Package` definitions, dependency tracking, installation/uninstallation workflows, and the process for authoring new plugins. For information about overall system architecture and Filament panel providers, see [System Architecture](#1.1). For details on permission generation during plugin installation, see [Permissions and Access Control](#2.3).

---

## Plugin Architecture Overview

AureusERP implements a modular plugin system where business domains (Sales, Purchase, Inventory, HR, etc.) are packaged as self-contained plugins. Each plugin extends `PackageServiceProvider`, registers configuration via the fluent `Package` interface, declares dependencies, manages its own migrations, seeders, views, translations, and integrates with Filament Shield for permission generation.

```mermaid
graph TB
    subgraph "Plugin Structure"
    ServiceProvider["Webkul\\PluginManager\\Package<br/>plugins/webkul/plugin-manager/src/Package.php"]
    InstallCommand["Webkul\\PluginManager\\Console\\Commands\\InstallCommand<br/>plugins/webkul/plugin-manager/src/Console/Commands/InstallCommand.php"]
    UninstallCommand["Webkul\\PluginManager\\Console\\Commands\\UninstallCommand<br/>plugins/webkul/plugin-manager/src/Console/Commands/UninstallCommand.php"]
    end

    subgraph "Plugin Registry & UI"
    PluginModel["Webkul\\PluginManager\\Models\\Plugin<br/>plugins/webkul/plugin-manager/src/Models/Plugin.php"]
    PluginResource["Webkul\\PluginManager\\Filament\\Resources\\PluginResource<br/>plugins/webkul/plugin-manager/src/Filament/Resources/PluginResource.php"]
    ListPlugins["Webkul\\PluginManager\\Filament\\Resources\\PluginResource\\Pages\\ListPlugins<br/>plugins/webkul/plugin-manager/src/Filament/Resources/PluginResource/Pages/ListPlugins.php"]
    end

    ServiceProvider -->|"configures"| InstallCommand
    ServiceProvider -->|"configures"| UninstallCommand
    InstallCommand -->|"updates/creates"| PluginModel
    UninstallCommand -->|"deletes/updates"| PluginModel
    PluginResource -->|"manages"| PluginModel
    ListPlugins -->|"syncs"| PluginModel
```

**Sources:** [plugins/webkul/plugin-manager/src/Package.php:1-303](), [plugins/webkul/plugin-manager/src/Console/Commands/InstallCommand.php:1-233](), [plugins/webkul/plugin-manager/src/Filament/Resources/PluginResource.php:1-57]()

---

## Package Definitions and Configuration

Each plugin defines its package configuration inside its service provider using the `Package` fluent API [plugins/webkul/plugin-manager/src/Package.php:18-137](). The `Webkul\PluginManager\Package` class inherits from Spatie's package tools base package and adds AureusERP-specific metadata and hooks.

### Configuration Methods

| Method | Parameters | Description |
|--------|------------|-------------|
| `hasInstallCommand()` | `Closure $callable` | Registers a custom `InstallCommand` instance [plugins/webkul/plugin-manager/src/Package.php:38-47]() |
| `hasUninstallCommand()` | `Closure $callable` | Registers a custom `UninstallCommand` instance [plugins/webkul/plugin-manager/src/Package.php:49-58]() |
| `isCore()` | `bool $isCore = true` | Marks the plugin as core (excluded from standard UI management) [plugins/webkul/plugin-manager/src/Package.php:60-65]() |
| `runsSettings()` | `bool $runsSettings = true` | Indicates plugin handles settings migrations [plugins/webkul/plugin-manager/src/Package.php:67-72]() |
| `hasDependency()` | `string $dependency` | Registers a single required plugin dependency [plugins/webkul/plugin-manager/src/Package.php:115-120]() |
| `hasDependencies()` | `...$dependencies` | Registers multiple plugin dependencies [plugins/webkul/plugin-manager/src/Package.php:122-130]() |
| `icon()` | `string $icon` | Sets the plugin icon identifier [plugins/webkul/plugin-manager/src/Package.php:132-137]() |

**Sources:** [plugins/webkul/plugin-manager/src/Package.php:18-137]()

---

## Installation and Uninstallation Workflows

### CLI Installation (`InstallCommand`)

The `InstallCommand` handles package installation via the Artisan console (`{plugin}:install`) [plugins/webkul/plugin-manager/src/Console/Commands/InstallCommand.php:44-53](). It resolves and recursively installs missing dependencies, publishes assets, runs migrations and seeders, updates the `plugins` table, and regenerates permission caches [plugins/webkul/plugin-manager/src/Console/Commands/InstallCommand.php:55-181]().

```mermaid
sequenceDiagram
    participant User as CLI User
    participant Cmd as InstallCommand
    participant Pkg as Package
    participant DB as Database (plugins)
    
    User->>Cmd: php artisan {plugin}:install
    Cmd->>Pkg: check dependencies
    alt Has Dependencies & Choice == Install
        Cmd->>Cmd: recursively call dependency:install
    end
    Cmd->>Cmd: publish config, assets, migrations
    alt runsMigrations
        Cmd->>Cmd: runMigrations()
    end
    alt runsSeeders
        Cmd->>Cmd: runSeeders()
    end
    Cmd->>Pkg: updateOrCreate()
    Pkg->>DB: persist plugin status (is_installed = true)
    Cmd->>Cmd: regenerateAdminPanelPermissions()
    Cmd->>Pkg: refreshPluginCaches()
```

**Sources:** [plugins/webkul/plugin-manager/src/Console/Commands/InstallCommand.php:44-181](), [plugins/webkul/plugin-manager/src/Package.php:148-169]()

### CLI Uninstallation (`UninstallCommand`)

The `UninstallCommand` handles uninstallation via `{plugin}:uninstall` [plugins/webkul/plugin-manager/src/Console/Commands/UninstallCommand.php:23-32](). It validates whether any installed dependents rely on the package before proceeding, rolls back database migrations in reverse order, drops tables, and deletes the plugin record [plugins/webkul/plugin-manager/src/Console/Commands/UninstallCommand.php:34-77]().

```mermaid
flowchart TD
    Start["php artisan {plugin}:uninstall"] --> CheckInstalled{"Is Installed?"}
    CheckInstalled -->|No| ErrorNotInstalled["Abort: Not installed"]
    CheckInstalled -->|Yes| CheckDependents{"Has Installed Dependents?"}
    CheckDependents -->|Yes| ErrorDependents["Abort: Uninstall dependents first"]
    CheckDependents -->|No| ConfirmPrompt{"Confirmed or --force?"}
    ConfirmPrompt -->|No| Cancel["Uninstallation Cancelled"]
    ConfirmPrompt -->|Yes| DropTables["dropTables() rollback migrations"]
    DropTables --> DeleteRecord["package->delete()"]
    DeleteRecord --> RefreshCaches["Package::refreshPluginCaches()"]
```

**Sources:** [plugins/webkul/plugin-manager/src/Console/Commands/UninstallCommand.php:23-149]()

---

## Dependency Handling and Data Impact Analysis

The `PluginManager` plugin provides a visual interface (`PluginResource`) and data impact modals when managing plugins.

### Data Impact and Modal Inspection

When uninstalling through the Filament interface (`plugins/webkul/plugin-manager/resources/views/uninstall-modal.blade.php`), the system checks dependent plugins and scans migration files to compute affected database tables and record counts [plugins/webkul/plugin-manager/resources/views/uninstall-modal.blade.php:1-102]().

```mermaid
graph TB
    subgraph "Code Entities"
    PluginResource["Webkul\\PluginManager\\Filament\\Resources\\PluginResource<br/>plugins/webkul/plugin-manager/src/Filament/Resources/PluginResource.php"]
    UninstallModal["uninstall-modal.blade.php<br/>plugins/webkul/plugin-manager/resources/views/uninstall-modal.blade.php"]
    ListPlugins["Webkul\\PluginManager\\Filament\\Resources\\PluginResource\\Pages\\ListPlugins<br/>plugins/webkul/plugin-manager/src/Filament/Resources/PluginResource/Pages/ListPlugins.php"]
    PluginSeeder["Webkul\\PluginManager\\Database\\Seeders\\PluginSeeder<br/>plugins/webkul/plugin-manager/database/seeders/PluginSeeder.php"]
    end

    subgraph "Behavioral Workflow"
    SyncAction["ListPlugins::syncPlugins()<br/>Scans composer.json & upserts plugins"]
    UninstallModalView["Displays Dependents & Table Record Counts"]
    end

    ListPlugins -->|"syncs"| SyncAction
    PluginResource -->|"renders modal"| UninstallModalView
    PluginSeeder -->|"initializes"| PluginModel["Webkul\\PluginManager\\Models\\Plugin"]
```

**Sources:** [plugins/webkul/plugin-manager/src/Filament/Resources/PluginResource.php:1-57](), [plugins/webkul/plugin-manager/src/Filament/Resources/PluginResource/Pages/ListPlugins.php:1-121](), [plugins/webkul/plugin-manager/resources/views/uninstall-modal.blade.php:1-102](), [plugins/webkul/plugin-manager/database/seeders/PluginSeeder.php:1-36]()

---

## Authoring a New Plugin

To author a new plugin within AureusERP:

1. Create a directory under `plugins/webkul/{plugin-name}`.
2. Define a `composer.json` containing name, description, version, and autoload configuration [plugins/webkul/plugin-manager/src/Package.php:150-161]().
3. Create a Service Provider extending `PackageServiceProvider` (or implementing Filament's `Plugin` contract, such as `Webkul\Sale\SalePlugin` or `Webkul\Website\WebsitePlugin`) [plugins/webkul/website/src/WebsitePlugin.php:23-28](), [plugins/webkul/sales/src/SalePlugin.php:9-14]().
4. Configure the `Package` instance within `configurePackage()`:
   ```php
   public function configurePackage(Package $package): void
   {
       $package->name('my-plugin')
           ->hasViews()
           ->hasTranslations()
           ->hasMigrations(['2025_01_01_000000_create_my_plugin_table'])
           ->runsMigrations()
           ->hasInstallCommand(function (InstallCommand $command) {
               $command->installDependencies()->runsMigrations();
           });
   }
   ```
5. Run the plugin sync action in the admin panel or execute `php artisan db:seed --class="Webkul\PluginManager\Database\Seeders\PluginSeeder"` [plugins/webkul/plugin-manager/database/seeders/PluginSeeder.php:1-36](), [plugins/webkul/plugin-manager/src/Filament/Resources/PluginResource/Pages/ListPlugins.php:70-120]().

**Sources:** [plugins/webkul/website/src/WebsitePlugin.php:1-108](), [plugins/webkul/sales/src/SalePlugin.php:1-53](), [plugins/webkul/plugin-manager/src/Package.php:1-303]()

---

# Page: Core Framework Concepts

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

# Page: Filament Resource Pattern

# Filament Resource Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/accounting/src/Filament/Clusters/Vendors/Resources/VendorResource.php](plugins/webkul/accounting/src/Filament/Clusters/Vendors/Resources/VendorResource.php)
- [plugins/webkul/accounts/src/Filament/Resources/BillResource/Schemas/BillForm.php](plugins/webkul/accounts/src/Filament/Resources/BillResource/Schemas/BillForm.php)
- [plugins/webkul/accounts/src/Filament/Resources/CustomerResource.php](plugins/webkul/accounts/src/Filament/Resources/CustomerResource.php)
- [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Schemas/InvoiceForm.php](plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Schemas/InvoiceForm.php)
- [plugins/webkul/accounts/src/Filament/Resources/PartnerResource.php](plugins/webkul/accounts/src/Filament/Resources/PartnerResource.php)
- [plugins/webkul/contacts/src/Filament/Resources/PartnerResource.php](plugins/webkul/contacts/src/Filament/Resources/PartnerResource.php)
- [plugins/webkul/employees/src/Filament/Resources/EmployeeResource.php](plugins/webkul/employees/src/Filament/Resources/EmployeeResource.php)
- [plugins/webkul/employees/src/Filament/Resources/EmployeeResource/Pages/ViewEmployee.php](plugins/webkul/employees/src/Filament/Resources/EmployeeResource/Pages/ViewEmployee.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/PutawayRuleResource/Schemas/PutawayRuleForm.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/PutawayRuleResource/Schemas/PutawayRuleForm.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/RouteResource.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/RouteResource.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/StorageCategoryResource.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/StorageCategoryResource.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/StorageCategoryResource/Pages/ManageCapacityByPackages.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/StorageCategoryResource/Pages/ManageCapacityByPackages.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/StorageCategoryResource/Pages/ManageCapacityByProducts.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/StorageCategoryResource/Pages/ManageCapacityByProducts.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/StorageCategoryResource/Pages/ManageLocations.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/StorageCategoryResource/Pages/ManageLocations.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/StorageCategoryResource/RelationManagers/CapacityByPackagesRelationManager.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/StorageCategoryResource/RelationManagers/CapacityByPackagesRelationManager.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/StorageCategoryResource/RelationManagers/CapacityByProductsRelationManager.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/StorageCategoryResource/RelationManagers/CapacityByProductsRelationManager.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/OperationResource/Schemas/OperationForm.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/OperationResource/Schemas/OperationForm.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/ScrapResource/Schemas/ScrapForm.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/ScrapResource/Schemas/ScrapForm.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/LotResource/Schemas/LotForm.php](plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/LotResource/Schemas/LotForm.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/PackageResource.php](plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/PackageResource.php)
- [plugins/webkul/inventories/src/Models/StorageCategoryCapacity.php](plugins/webkul/inventories/src/Models/StorageCategoryCapacity.php)
- [plugins/webkul/inventories/src/Services/MoveCompleter.php](plugins/webkul/inventories/src/Services/MoveCompleter.php)
- [plugins/webkul/inventories/src/Services/MoveMerger.php](plugins/webkul/inventories/src/Services/MoveMerger.php)
- [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/VendorResource.php](plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/VendorResource.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Configurations/Resources/WorkCenterResource/Schemas/WorkCenterForm.php](plugins/webkul/manufacturing/src/Filament/Clusters/Configurations/Resources/WorkCenterResource/Schemas/WorkCenterForm.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource/Schemas/ManufacturingOrderForm.php](plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource/Schemas/ManufacturingOrderForm.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Products/Resources/BillsOfMaterialResource/Schemas/BillOfMaterialForm.php](plugins/webkul/manufacturing/src/Filament/Clusters/Products/Resources/BillsOfMaterialResource/Schemas/BillOfMaterialForm.php)
- [plugins/webkul/partners/src/Filament/Resources/PartnerResource.php](plugins/webkul/partners/src/Filament/Resources/PartnerResource.php)
- [plugins/webkul/products/src/Filament/Resources/CategoryResource.php](plugins/webkul/products/src/Filament/Resources/CategoryResource.php)
- [plugins/webkul/projects/src/Filament/Resources/ProjectResource.php](plugins/webkul/projects/src/Filament/Resources/ProjectResource.php)
- [plugins/webkul/projects/src/Filament/Resources/TaskResource.php](plugins/webkul/projects/src/Filament/Resources/TaskResource.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource/Schemas/OrderForm.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource/Schemas/OrderForm.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource/Schemas/PurchaseAgreementForm.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource/Schemas/PurchaseAgreementForm.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/VendorResource.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/VendorResource.php)
- [plugins/webkul/purchases/src/Services/ReceiptPlanner.php](plugins/webkul/purchases/src/Services/ReceiptPlanner.php)
- [plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/ApplicantResource.php](plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/ApplicantResource.php)
- [plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/CandidateResource.php](plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/CandidateResource.php)
- [plugins/webkul/sales/resources/lang/en/filament/clusters/configurations/resources/activity-plan.php](plugins/webkul/sales/resources/lang/en/filament/clusters/configurations/resources/activity-plan.php)
- [plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ActivityPlanResource.php](plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ActivityPlanResource.php)
- [plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ActivityPlanResource/Pages/EditActivityPlan.php](plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ActivityPlanResource/Pages/EditActivityPlan.php)
- [plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ActivityPlanResource/Pages/ManageActivityPlanTemplates.php](plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ActivityPlanResource/Pages/ManageActivityPlanTemplates.php)
- [plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ActivityPlanResource/Pages/ViewActivityPlan.php](plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ActivityPlanResource/Pages/ViewActivityPlan.php)
- [plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ActivityPlanResource/RelationManagers/ActivityTemplateRelationManager.php](plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ActivityPlanResource/RelationManagers/ActivityTemplateRelationManager.php)
- [plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ActivityTypeResource/Pages/CreateActivityType.php](plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ActivityTypeResource/Pages/CreateActivityType.php)
- [plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ActivityTypeResource/Pages/EditActivityType.php](plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ActivityTypeResource/Pages/EditActivityType.php)
- [plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ActivityTypeResource/Pages/ViewActivityType.php](plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ActivityTypeResource/Pages/ViewActivityType.php)
- [plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ProductCategoryResource/Pages/CreateProductCategory.php](plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ProductCategoryResource/Pages/CreateProductCategory.php)
- [plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ProductCategoryResource/Pages/EditProductCategory.php](plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ProductCategoryResource/Pages/EditProductCategory.php)
- [plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ProductCategoryResource/Pages/ManageProducts.php](plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ProductCategoryResource/Pages/ManageProducts.php)
- [plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ProductCategoryResource/Pages/ViewProductCategory.php](plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ProductCategoryResource/Pages/ViewProductCategory.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Schemas/QuotationForm.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Schemas/QuotationForm.php)
- [plugins/webkul/security/src/Filament/Clusters/Settings/Pages/ManageActivity.php](plugins/webkul/security/src/Filament/Clusters/Settings/Pages/ManageActivity.php)
- [plugins/webkul/support/database/migrations/2024_12_12_115256_create_activity_types_table.php](plugins/webkul/support/database/migrations/2024_12_12_115256_create_activity_types_table.php)
- [plugins/webkul/support/resources/lang/en/filament/resources/activity-type.php](plugins/webkul/support/resources/lang/en/filament/resources/activity-type.php)
- [plugins/webkul/support/src/Filament/Resources/ActivityTypeResource.php](plugins/webkul/support/src/Filament/Resources/ActivityTypeResource.php)
- [plugins/webkul/support/src/Models/ActivityType.php](plugins/webkul/support/src/Models/ActivityType.php)
- [plugins/webkul/support/src/Traits/HasRecordNavigationTabs.php](plugins/webkul/support/src/Traits/HasRecordNavigationTabs.php)
- [plugins/webkul/time-off/src/Filament/Clusters/Configurations/Resources/AccrualPlanResource.php](plugins/webkul/time-off/src/Filament/Clusters/Configurations/Resources/AccrualPlanResource.php)
- [plugins/webkul/time-off/src/Filament/Clusters/Configurations/Resources/PublicHolidayResource/Schemas/PublicHolidayForm.php](plugins/webkul/time-off/src/Filament/Clusters/Configurations/Resources/PublicHolidayResource/Schemas/PublicHolidayForm.php)
- [plugins/webkul/website/src/Filament/Admin/Resources/PartnerResource.php](plugins/webkul/website/src/Filament/Admin/Resources/PartnerResource.php)

</details>



**Purpose**: This document explains the Filament Resource pattern used throughout AureusERP to define CRUD interfaces for business entities. Resources serve as the primary structural unit for admin panel functionality, configuring forms, tables, infolists, pages, and actions for models like `Employee`, `Partner`, `Task`, `Quotation`, and `Operation`.

For information about the UI components used within resources (Repeater, ProgressStepper, etc.), see [UI Components and Tables](#2.2). For permission integration, see [Permissions and Access Control](#2.3).

---

## Resource Class Structure

Every Filament Resource in AureusERP extends `Filament\Resources\Resource` and follows a consistent structural pattern. The resource class acts as a central configuration point that defines how a model is presented and managed in the admin panel.

### Core Properties and Natural Language Mapping

The following diagram bridges natural language business domain concepts directly to their code entity representations within AureusERP:

```mermaid
graph TB
    sub5[""Natural Language Space: Employee Management""] --> sub6[""Code Entity Space: EmployeeResource""]
    
    sub6 --> Class[""EmployeeResource<br/>plugins/webkul/employees/src/Filament/Resources/EmployeeResource.php""]
    Class --> Form[""form(Schema $schema)<br/>EmployeeForm::configure()""]
    Class --> Table[""table(Table $table)<br/>EmployeesTable::configure()""]
    Class --> Infolist[""infolist(Schema $schema)<br/>EmployeeInfolist::configure()""]
    Class --> Pages[""getPages()<br/>ListEmployees, CreateEmployee, EditEmployee, ViewEmployee""]
    Class --> SubNav[""getRecordSubNavigation()<br/>ManageSkill, ManageResume""]
```

Sources: [plugins/webkul/employees/src/Filament/Resources/EmployeeResource.php:25-112]()

---

## Form Schema Pattern

The `form()` method returns a `Schema` containing form components organized hierarchically. Forms typically follow a structured layout using progress steppers, sections, and tabs.

### Form Configuration Flow

```mermaid
graph TD
    Schema[""Schema<br/>QuotationForm::configure()""]
    
    ProgressStepper[""FormProgressStepper<br/>OrderState Options""]
    GeneralSection[""Section: General<br/>Customer & Dates""]
    TabsContainer[""Tabs Container<br/>Lines & Info""]
    
    Schema --> ProgressStepper
    Schema --> GeneralSection
    Schema --> TabsContainer
    
    Tab1[""Tab: Order Lines<br/>Repeater + Summary""]
    Tab2[""Tab: Other Info<br/>Fieldsets""]
    
    TabsContainer --> Tab1
    TabsContainer --> Tab2
```

Sources: [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Schemas/QuotationForm.php:57-83]()

---

## Table Schema Pattern

The `table()` method configures the list view with columns, filters, actions, and grouping capabilities using classes like `PartnersTable`, `EmployeesTable`, or `TasksTable`.

### Table Architecture

```mermaid
graph LR
    Table[""table(Table $table)<br/>EmployeesTable::configure()""]
    
    Columns[""columns()<br/>TextColumn, BadgeColumn""]
    Filters[""filters()<br/>QueryBuilder Constraints""]
    Actions[""recordActions()<br/>View, Edit, Delete""]
    
    Table --> Columns
    Table --> Filters
    Table --> Actions
```

Sources: [plugins/webkul/employees/src/Filament/Resources/EmployeeResource.php:76-79]()

---

## Infolist Schema Pattern

The `infolist()` method defines read-only views for View pages, utilizing entry components such as `TextEntry` and `RepeatableEntry` configured via dedicated schema classes like `EmployeeInfolist` or `PartnerInfolist`.

Sources: [plugins/webkul/employees/src/Filament/Resources/EmployeeResource.php:81-84](), [plugins/webkul/partners/src/Filament/Resources/PartnerResource.php:60-78]()

---

## Common Form Patterns

### Relationship Field with Soft Delete Support

A consistent pattern for handling relationships with trashed records across modules such as sales, inventories, and employees:

```php
Select::make('partner_id')
    ->relationship(
        name: 'partner',
        titleAttribute: 'name',
        modifyQueryUsing: fn (Builder $query, $state) => $query->withTrashed()
            ->where(hide_deleted_unless_selected($state))
    )
```

Sources: [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/OperationResource/Schemas/OperationForm.php:88-95](), [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Schemas/QuotationForm.php:90-97]()

### Custom Fields Integration via Trait

Resources integrate custom fields dynamically via the `HasCustomFields` trait, merging custom definitions into forms, infolists, and tables:

```php
class EmployeeResource extends Resource
{
    use HasCustomFields;

    public static function form(Schema $schema): Schema
    {
        return EmployeeForm::configure($schema, static::getCustomFormFields());
    }
}
```

Sources: [plugins/webkul/employees/src/Filament/Resources/EmployeeResource.php:25-74]()

---

## Page Organization & Sub-Navigation

Resources define their page routes through the `getPages()` method and can provide record-level sub-navigation using `getRecordSubNavigation()`.

```php
public static function getRecordSubNavigation(Page $page): array
{
    return $page->generateNavigationItems([
        ViewEmployee::class,
        EditEmployee::class,
        ManageSkill::class,
        ManageResume::class,
    ]);
}
```

Sources: [plugins/webkul/employees/src/Filament/Resources/EmployeeResource.php:86-94]()

---

## Summary

The Filament Resource pattern provides a robust, declarative foundation for all AureusERP modules:
1. **Encapsulation**: Models are cleanly bound to dedicated Resource classes.
2. **Reusability**: Forms, tables, and infolists are split into dedicated schema builder classes.
3. **Extensibility**: Traits like `HasCustomFields` and unified Base Resources (`BaseVendorResource`, `BasePartnerResource`) enable seamless cross-plugin integration.

Sources: [plugins/webkul/employees/src/Filament/Resources/EmployeeResource.php:25-112](), [plugins/webkul/partners/src/Filament/Resources/PartnerResource.php:18-99]()

---

# Page: UI Components and Tables

# UI Components and Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Providers/Filament/AdminPanelProvider.php](app/Providers/Filament/AdminPanelProvider.php)
- [app/Providers/Filament/CustomerPanelProvider.php](app/Providers/Filament/CustomerPanelProvider.php)
- [config/livewire.php](config/livewire.php)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [plugins/webkul/blogs/src/Filament/Admin/Resources/PostResource/Schemas/PostForm.php](plugins/webkul/blogs/src/Filament/Admin/Resources/PostResource/Schemas/PostForm.php)
- [plugins/webkul/employees/src/Filament/Resources/EmployeeResource/Schemas/EmployeeForm.php](plugins/webkul/employees/src/Filament/Resources/EmployeeResource/Schemas/EmployeeForm.php)
- [plugins/webkul/fields/resources/lang/ar/filament/resources/field.php](plugins/webkul/fields/resources/lang/ar/filament/resources/field.php)
- [plugins/webkul/fields/resources/lang/en/filament/resources/field.php](plugins/webkul/fields/resources/lang/en/filament/resources/field.php)
- [plugins/webkul/fields/resources/lang/es/filament/resources/field.php](plugins/webkul/fields/resources/lang/es/filament/resources/field.php)
- [plugins/webkul/fields/resources/views/filament/forms/components/progress-stepper/steps.blade.php](plugins/webkul/fields/resources/views/filament/forms/components/progress-stepper/steps.blade.php)
- [plugins/webkul/fields/src/Filament/Resources/FieldResource.php](plugins/webkul/fields/src/Filament/Resources/FieldResource.php)
- [plugins/webkul/fields/src/Models/Field.php](plugins/webkul/fields/src/Models/Field.php)
- [plugins/webkul/fields/src/Traits/HasCustomFields.php](plugins/webkul/fields/src/Traits/HasCustomFields.php)
- [plugins/webkul/inventories/src/Facades/Inventory.php](plugins/webkul/inventories/src/Facades/Inventory.php)
- [plugins/webkul/manufacturing/.gitignore](plugins/webkul/manufacturing/.gitignore)
- [plugins/webkul/manufacturing/package.json](plugins/webkul/manufacturing/package.json)
- [plugins/webkul/manufacturing/postcss.config.js](plugins/webkul/manufacturing/postcss.config.js)
- [plugins/webkul/manufacturing/resources/css/index.css](plugins/webkul/manufacturing/resources/css/index.css)
- [plugins/webkul/manufacturing/resources/dist/manufacturing.css](plugins/webkul/manufacturing/resources/dist/manufacturing.css)
- [plugins/webkul/manufacturing/resources/lang/en/filament/clusters/operations/resources/manufacturing-order/pages/overview-manufacturing-order.php](plugins/webkul/manufacturing/resources/lang/en/filament/clusters/operations/resources/manufacturing-order/pages/overview-manufacturing-order.php)
- [plugins/webkul/manufacturing/resources/lang/en/filament/clusters/products/resources/bill-of-material/pages/bill-of-material-overview.php](plugins/webkul/manufacturing/resources/lang/en/filament/clusters/products/resources/bill-of-material/pages/bill-of-material-overview.php)
- [plugins/webkul/manufacturing/resources/views/filament/clusters/products/resources/bill-of-material/pages/bill-of-material-overview.blade.php](plugins/webkul/manufacturing/resources/views/filament/clusters/products/resources/bill-of-material/pages/bill-of-material-overview.blade.php)
- [plugins/webkul/partners/src/Filament/Resources/PartnerResource/Schemas/PartnerForm.php](plugins/webkul/partners/src/Filament/Resources/PartnerResource/Schemas/PartnerForm.php)
- [plugins/webkul/partners/src/Filament/Resources/PartnerResource/Tables/PartnersTable.php](plugins/webkul/partners/src/Filament/Resources/PartnerResource/Tables/PartnersTable.php)
- [plugins/webkul/products/src/Filament/Resources/PriceListResource/Pages/ViewPriceList.php](plugins/webkul/products/src/Filament/Resources/PriceListResource/Pages/ViewPriceList.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource/Schemas/OrderInfolist.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource/Schemas/OrderInfolist.php)
- [plugins/webkul/security/src/Filament/Resources/RoleResource/Pages/ListRoles.php](plugins/webkul/security/src/Filament/Resources/RoleResource/Pages/ListRoles.php)
- [plugins/webkul/security/src/Filament/Resources/UserResource/Schemas/UserForm.php](plugins/webkul/security/src/Filament/Resources/UserResource/Schemas/UserForm.php)
- [plugins/webkul/support/resources/css/index.css](plugins/webkul/support/resources/css/index.css)
- [plugins/webkul/support/resources/css/repeater.css](plugins/webkul/support/resources/css/repeater.css)
- [plugins/webkul/support/resources/dist/support.css](plugins/webkul/support/resources/dist/support.css)
- [plugins/webkul/support/resources/views/components/column-manager.blade.php](plugins/webkul/support/resources/views/components/column-manager.blade.php)
- [plugins/webkul/support/resources/views/filament/forms/components/repeater/table.blade.php](plugins/webkul/support/resources/views/filament/forms/components/repeater/table.blade.php)
- [plugins/webkul/support/resources/views/filament/infolists/components/repeatable-entry/table.blade.php](plugins/webkul/support/resources/views/filament/infolists/components/repeatable-entry/table.blade.php)
- [plugins/webkul/support/resources/views/quick-navigation.blade.php](plugins/webkul/support/resources/views/quick-navigation.blade.php)
- [plugins/webkul/support/resources/views/tables/actions/tags.blade.php](plugins/webkul/support/resources/views/tables/actions/tags.blade.php)
- [plugins/webkul/support/resources/views/tables/columns/progress-bar-entry.blade.php](plugins/webkul/support/resources/views/tables/columns/progress-bar-entry.blade.php)
- [plugins/webkul/support/resources/views/tables/infolists/progress-bar-entry.blade.php](plugins/webkul/support/resources/views/tables/infolists/progress-bar-entry.blade.php)
- [plugins/webkul/support/src/Filament/Forms/Components/Repeater.php](plugins/webkul/support/src/Filament/Forms/Components/Repeater.php)
- [plugins/webkul/support/src/Filament/Forms/Components/Repeater/TableColumn.php](plugins/webkul/support/src/Filament/Forms/Components/Repeater/TableColumn.php)
- [plugins/webkul/support/src/Filament/Infolists/Components/RepeatableEntry.php](plugins/webkul/support/src/Filament/Infolists/Components/RepeatableEntry.php)
- [plugins/webkul/support/src/Filament/Infolists/Components/Repeater/TableColumn.php](plugins/webkul/support/src/Filament/Infolists/Components/Repeater/TableColumn.php)
- [plugins/webkul/table-views/resources/lang/en/app.php](plugins/webkul/table-views/resources/lang/en/app.php)
- [plugins/webkul/table-views/resources/lang/en/filament/actions/create-view.php](plugins/webkul/table-views/resources/lang/en/filament/actions/create-view.php)
- [plugins/webkul/table-views/resources/lang/en/filament/concerns/has-table-views.php](plugins/webkul/table-views/resources/lang/en/filament/concerns/has-table-views.php)
- [plugins/webkul/table-views/resources/views/components/tables/table-views/index.blade.php](plugins/webkul/table-views/resources/views/components/tables/table-views/index.blade.php)
- [plugins/webkul/table-views/resources/views/filament/resources/pages/list-records/favorites-views.blade.php](plugins/webkul/table-views/resources/views/filament/resources/pages/list-records/favorites-views.blade.php)
- [plugins/webkul/table-views/src/Filament/Actions/CreateViewAction.php](plugins/webkul/table-views/src/Filament/Actions/CreateViewAction.php)
- [plugins/webkul/table-views/src/Filament/Actions/EditViewAction.php](plugins/webkul/table-views/src/Filament/Actions/EditViewAction.php)
- [plugins/webkul/table-views/src/Filament/Components/PresetView.php](plugins/webkul/table-views/src/Filament/Components/PresetView.php)
- [plugins/webkul/table-views/src/Filament/Components/SavedView.php](plugins/webkul/table-views/src/Filament/Components/SavedView.php)
- [plugins/webkul/table-views/src/Filament/Concerns/HasTableViews.php](plugins/webkul/table-views/src/Filament/Concerns/HasTableViews.php)
- [plugins/webkul/table-views/src/TableViewsServiceProvider.php](plugins/webkul/table-views/src/TableViewsServiceProvider.php)
- [plugins/webkul/website/resources/views/filament/customer/pages/auth/login.blade.php](plugins/webkul/website/resources/views/filament/customer/pages/auth/login.blade.php)
- [plugins/webkul/website/resources/views/filament/customer/pages/auth/password-reset/request-password-reset.blade.php](plugins/webkul/website/resources/views/filament/customer/pages/auth/password-reset/request-password-reset.blade.php)
- [plugins/webkul/website/resources/views/filament/customer/pages/auth/password-reset/reset-password.blade.php](plugins/webkul/website/resources/views/filament/customer/pages/auth/password-reset/reset-password.blade.php)
- [plugins/webkul/website/resources/views/filament/customer/pages/auth/register.blade.php](plugins/webkul/website/resources/views/filament/customer/pages/auth/register.blade.php)
- [plugins/webkul/website/src/PortalContributions.php](plugins/webkul/website/src/PortalContributions.php)
- [public/css/filament/admin/theme.css](public/css/filament/admin/theme.css)
- [public/css/filament/customer/theme.css](public/css/filament/customer/theme.css)
- [public/css/manufacturing/manufacturing.css](public/css/manufacturing/manufacturing.css)
- [public/css/support/support.css](public/css/support/support.css)
- [resources/css/filament/admin/theme.css](resources/css/filament/admin/theme.css)
- [resources/css/filament/customer/theme.css](resources/css/filament/customer/theme.css)
- [resources/css/filament/shared/compact.css](resources/css/filament/shared/compact.css)
- [resources/css/filament/shared/theme.css](resources/css/filament/shared/theme.css)
- [resources/views/vendor/filament-panels/livewire/topbar.blade.php](resources/views/vendor/filament-panels/livewire/topbar.blade.php)
- [vite.config.js](vite.config.js)

</details>



## Purpose and Scope

This document describes the custom UI components, table views, column managers, theming infrastructure, saved/preset table views, custom fields, and quick navigation mechanisms used throughout AureusERP. These components extend Filament's base functionality to support line-item table views, compact styling, persistent filter views, dynamic field extensions, and application-wide navigation. For information about the underlying Filament Resource patterns, see [Filament Resource Pattern](#2.1). For permission controls, see [Permissions and Access Control](#2.3).

---

## System Overview

The AureusERP UI framework extends standard Filament components with advanced enterprise features. The primary data presentation and layout components include tabular repeaters for forms and infolists, flexible table views with saved/preset state management, custom fields injection, and panel-wide theming.

**Component and Framework Architecture**

```mermaid
graph TB
    subgraph "Filament Base Classes"
        BaseRepeater["BaseRepeater<br/>(Filament\Forms\Components\Repeater)"]
        BaseRepeatableEntry["BaseRepeatableEntry<br/>(Filament\Infolists\Components\RepeatableEntry)"]
    end
    
    subgraph "Webkul Support Components"
        Repeater["Repeater<br/>Webkul\Support\Filament\Forms\Components\Repeater"]
        RepeatableEntry["RepeatableEntry<br/>Webkul\Support\Infolists\Components\RepeatableEntry"]
        TableColumn["TableColumn<br/>Webkul\Support\Filament\Forms\Components\Repeater\TableColumn"]
    end
    
    subgraph "Table Views & Customization"
        HasTableViews["HasTableViews<br/>Webkul\TableViews\Filament\Concerns\HasTableViews"]
        SavedView["SavedView<br/>Webkul\TableViews\Filament\Components\SavedView"]
        PresetView["PresetView<br/>Webkul\TableViews\Filament\Components\PresetView"]
        HasCustomFields["HasCustomFields<br/>Webkul\Fields\Traits\HasCustomFields"]
        FieldModel["Field<br/>Webkul\Fields\Models\Field"]
    end
    
    BaseRepeater --> Repeater
    BaseRepeatableEntry --> RepeatableEntry
    Repeater --> TableColumn
    RepeatableEntry --> TableColumn
    
    HasTableViews --> SavedView
    HasTableViews --> PresetView
    HasCustomFields --> FieldModel
```

Sources:
- [plugins/webkul/support/src/Filament/Forms/Components/Repeater.php:1-38]()
- [plugins/webkul/support/src/Filament/Infolists/Components/RepeatableEntry.php:1-29]()
- [plugins/webkul/table-views/src/Filament/Concerns/HasTableViews.php:1-50]()
- [plugins/webkul/fields/src/Traits/HasCustomFields.php:1-40]()

---

## Repeater Component with Table View & Column Manager

The custom `Repeater` and `RepeatableEntry` components render nested record collections as structured tables rather than vertical blocks.

### Implementation Details

`Webkul\Support\Filament\Forms\Components\Repeater` extends Filament's base repeater and integrates `HasColumnManager` [plugins/webkul/support/src/Filament/Forms/Components/Repeater.php:13-15](). When `table()` is invoked, it switches its default view to `support::filament.forms.components.repeater.table` [plugins/webkul/support/src/Filament/Forms/Components/Repeater.php:31-38].

Similarly, `Webkul\Support\Filament\Infolists\Components\RepeatableEntry` provides read-only tabular rendering for infolists [plugins/webkul/support/src/Filament/Infolists/Components/RepeatableEntry.php:13-34].

**Repeater Data Flow and Column State Resolution**

```mermaid
graph TD
    UserAction["User Configures Table Columns<->table(array $columns)"] --> Evaluate["Repeater::evaluate($this->tableColumns)"]
    Evaluate --> ReadSession["session($this->getColumnManagerSessionKey(), [])"]
    ReadSession --> FilterCols["filter(fn(TableColumn $column) => isToggled)"]
    FilterCols --> ReturnVisible["getTableColumns() returns visible columns"]
    ReturnVisible --> RenderView["Render support::filament.forms.components.repeater.table"]
```

Sources:
- [plugins/webkul/support/src/Filament/Forms/Components/Repeater.php:45-165]()
- [plugins/webkul/support/src/Filament/Infolists/Components/RepeatableEntry.php:22-120]()

---

## Theming and Styling Infrastructure

AureusERP configures Filament panels with dedicated CSS theme assets, dark mode support, and compact spacing rules.

### Panel Providers and Theme Assets

The `AdminPanelProvider` and `CustomerPanelProvider` bind compiled Tailwind stylesheets via the `->theme()` method, utilizing file modification timestamps for cache-busting [app/Providers/Filament/AdminPanelProvider.php:42]():

```php
->theme(asset('css/filament/admin/theme.css').'?v='.filemtime(public_path('css/filament/admin/theme.css')))
```

### Compact CSS Rules

The shared compact stylesheet (`resources/css/filament/shared/compact.css`) defines tighter padding, font sizes, and input dimensions for high-density enterprise data entry. For example, `.fi-fo-table-repeater.fi-compact` trims padding and borders, while `.fi-ta-header-cell` and `.fi-ta-cell` reduce vertical padding [resources/css/filament/shared/compact.css:26-92].

Sources:
- [app/Providers/Filament/AdminPanelProvider.php:38-60]()
- [resources/css/filament/shared/theme.css:1-50]()
- [resources/css/filament/shared/compact.css:1-122]()

---

## Table Views, Saved Views and Preset Views

Resource listing pages incorporate the `HasTableViews` trait to allow users to save customized filter, search, and column configurations, as well as load pre-defined preset views.

### Architecture of Table Views

```mermaid
graph TD
    ListRecordsPage["ListRecords Page<br/>uses HasTableViews"] --> ResolveViews["getTableViews() / getPresetViews()"]
    ResolveViews --> SavedViewComp["SavedView<br/>Webkul\TableViews\Filament\Components\SavedView"]
    ResolveViews --> PresetViewComp["PresetView<br/>Webkul\TableViews\Filament\Components\PresetView"]
    SavedViewComp --> ApplyQuery["Applies Filters, Sort, and Search to Table Builder"]
    PresetViewComp --> ApplyQuery
```

Sources:
- [plugins/webkul/table-views/src/Filament/Concerns/HasTableViews.php:1-80]()
- [plugins/webkul/table-views/src/Filament/Components/SavedView.php:1-50]()
- [plugins/webkul/table-views/src/Filament/Components/PresetView.php:1-50]()

---

## Custom Fields Subsystem

The `fields` plugin allows dynamic expansion of Eloquent models and Filament forms via runtime-defined custom fields.

### Core Entities and Traits

- `Webkul\Fields\Models\Field`: Stores field metadata, model association, type (e.g. text, select, boolean), and options.
- `Webkul\Fields\Traits\HasCustomFields`: Injected into Eloquent models to dynamically cast, retrieve, and store custom field values in JSON or relational attributes.
- `FieldResource`: Filament resource for managing custom field definitions within the admin panel.

Sources:
- [plugins/webkul/fields/src/Models/Field.php:1-50]()
- [plugins/webkul/fields/src/Traits/HasCustomFields.php:1-45]()
- [plugins/webkul/fields/src/Filament/Resources/FieldResource.php:1-40]()

---

## Quick Navigation & Topbar App Menu

The admin panel topbar [resources/views/vendor/filament-panels/livewire/topbar.blade.php:1-113]() features a custom application menu overlay (`.fi-app-menu`) triggered by `icon-menu`. 

### Topbar Navigation Flow

```mermaid
graph TD
    TopbarRender["topbar.blade.php renders topbar"] --> CheckAdmin["$isAdminPanel check"]
    CheckAdmin -->|true| AppMenuTrigger["Render App Menu Icon Button<br/>x-on:click='isOpen = true'"]
    AppMenuTrigger --> Teleport["x-teleport='body' renders modal overlay"]
    Teleport --> IterateNav["Loop filament()->getNavigation() groups"]
    IterateNav --> RenderItems["Render navigation group links with icons and labels"]
```

Sources:
- [app/Providers/Filament/AdminPanelProvider.php:67-75]()
- [resources/views/vendor/filament-panels/livewire/topbar.blade.php:43-113]()
- [plugins/webkul/support/resources/views/quick-navigation.blade.php:1-20]()

---

# Page: Permissions and Access Control

# Permissions and Access Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.scribe/.filehashes](.scribe/.filehashes)
- [.scribe/auth.md](.scribe/auth.md)
- [bootstrap/app.php](bootstrap/app.php)
- [config/filament-shield.php](config/filament-shield.php)
- [config/sanctum.php](config/sanctum.php)
- [plugins/webkul/accounting/resources/dist/accounting.css](plugins/webkul/accounting/resources/dist/accounting.css)
- [plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/aged-payable.blade.php](plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/aged-payable.blade.php)
- [plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/aged-receivable.blade.php](plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/aged-receivable.blade.php)
- [plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/balance-sheet.blade.php](plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/balance-sheet.blade.php)
- [plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/general-ledger.blade.php](plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/general-ledger.blade.php)
- [plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/partner-ledger.blade.php](plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/partner-ledger.blade.php)
- [plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/profit-loss.blade.php](plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/profit-loss.blade.php)
- [plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/trial-balance.blade.php](plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/trial-balance.blade.php)
- [plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/AgedPayable.php](plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/AgedPayable.php)
- [plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/AgedReceivable.php](plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/AgedReceivable.php)
- [plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/BalanceSheet.php](plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/BalanceSheet.php)
- [plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/GeneralLedger.php](plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/GeneralLedger.php)
- [plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/PartnerLedger.php](plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/PartnerLedger.php)
- [plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/ProfitLoss.php](plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/ProfitLoss.php)
- [plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/TrialBalance.php](plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/TrialBalance.php)
- [plugins/webkul/plugin-manager/src/PermissionManager.php](plugins/webkul/plugin-manager/src/PermissionManager.php)
- [plugins/webkul/security/database/migrations/2025_08_21_082229_alter_roles_table.php](plugins/webkul/security/database/migrations/2025_08_21_082229_alter_roles_table.php)
- [plugins/webkul/security/database/migrations/2025_08_21_101646_alter_users_table.php](plugins/webkul/security/database/migrations/2025_08_21_101646_alter_users_table.php)
- [plugins/webkul/security/resources/lang/en/filament/resources/role/pages/create-role.php](plugins/webkul/security/resources/lang/en/filament/resources/role/pages/create-role.php)
- [plugins/webkul/security/resources/lang/en/filament/resources/user.php](plugins/webkul/security/resources/lang/en/filament/resources/user.php)
- [plugins/webkul/security/resources/lang/en/filament/resources/user/pages/edit-user.php](plugins/webkul/security/resources/lang/en/filament/resources/user/pages/edit-user.php)
- [plugins/webkul/security/routes/api.php](plugins/webkul/security/routes/api.php)
- [plugins/webkul/security/src/Filament/Clusters/Settings/Pages/ManageCurrency.php](plugins/webkul/security/src/Filament/Clusters/Settings/Pages/ManageCurrency.php)
- [plugins/webkul/security/src/Filament/Clusters/Settings/Pages/ManageUsers.php](plugins/webkul/security/src/Filament/Clusters/Settings/Pages/ManageUsers.php)
- [plugins/webkul/security/src/Filament/Resources/RoleResource.php](plugins/webkul/security/src/Filament/Resources/RoleResource.php)
- [plugins/webkul/security/src/Filament/Resources/RoleResource/Pages/CreateRole.php](plugins/webkul/security/src/Filament/Resources/RoleResource/Pages/CreateRole.php)
- [plugins/webkul/security/src/Filament/Resources/RoleResource/Pages/EditRole.php](plugins/webkul/security/src/Filament/Resources/RoleResource/Pages/EditRole.php)
- [plugins/webkul/security/src/Filament/Resources/RoleResource/Pages/ViewRole.php](plugins/webkul/security/src/Filament/Resources/RoleResource/Pages/ViewRole.php)
- [plugins/webkul/security/src/Filament/Resources/UserResource.php](plugins/webkul/security/src/Filament/Resources/UserResource.php)
- [plugins/webkul/security/src/Filament/Resources/UserResource/Pages/EditUser.php](plugins/webkul/security/src/Filament/Resources/UserResource/Pages/EditUser.php)
- [plugins/webkul/security/src/Filament/Resources/UserResource/Pages/ViewUsers.php](plugins/webkul/security/src/Filament/Resources/UserResource/Pages/ViewUsers.php)
- [plugins/webkul/security/src/Http/Controllers/API/V1/AuthController.php](plugins/webkul/security/src/Http/Controllers/API/V1/AuthController.php)
- [plugins/webkul/security/src/Models/Company.php](plugins/webkul/security/src/Models/Company.php)
- [plugins/webkul/security/src/Models/Role.php](plugins/webkul/security/src/Models/Role.php)
- [plugins/webkul/security/src/Models/Scopes/OwnershipScope.php](plugins/webkul/security/src/Models/Scopes/OwnershipScope.php)
- [plugins/webkul/security/src/Models/User.php](plugins/webkul/security/src/Models/User.php)
- [plugins/webkul/security/src/Policies/CompanyPolicy.php](plugins/webkul/security/src/Policies/CompanyPolicy.php)
- [plugins/webkul/security/src/Policies/RolePolicy.php](plugins/webkul/security/src/Policies/RolePolicy.php)
- [plugins/webkul/security/src/Policies/TeamPolicy.php](plugins/webkul/security/src/Policies/TeamPolicy.php)
- [plugins/webkul/security/src/Policies/UserPolicy.php](plugins/webkul/security/src/Policies/UserPolicy.php)
- [plugins/webkul/security/src/SecurityServiceProvider.php](plugins/webkul/security/src/SecurityServiceProvider.php)
- [plugins/webkul/security/tests/Feature/API/V1/AuthTest.php](plugins/webkul/security/tests/Feature/API/V1/AuthTest.php)
- [plugins/webkul/security/tests/Feature/Workflows/TokenRevocationTest.php](plugins/webkul/security/tests/Feature/Workflows/TokenRevocationTest.php)
- [plugins/webkul/support/src/Models/Scopes/AllowedCompanyScope.php](plugins/webkul/support/src/Models/Scopes/AllowedCompanyScope.php)
- [plugins/webkul/support/src/Models/Scopes/CompaniesScope.php](plugins/webkul/support/src/Models/Scopes/CompaniesScope.php)
- [plugins/webkul/support/src/Models/Scopes/CompanyScope.php](plugins/webkul/support/src/Models/Scopes/CompanyScope.php)
- [plugins/webkul/support/src/Services/CompanyContext.php](plugins/webkul/support/src/Services/CompanyContext.php)
- [public/css/accounting/accounting.css](public/css/accounting/accounting.css)

</details>



## Purpose and Scope

This document details the permissions and access control architecture in AureusERP. It covers Filament Shield integration, policy-based authorization, custom `PermissionManager` naming and key generation, record-level ownership and company scoping (`HasOwnershipScope`, `CompanyScope`), and API authentication using Laravel Sanctum with token lifecycle management.

For broader user account management, see [User and Security Management](#9); for company-level multi-tenancy isolation, see [Company and Branch Management](#8.2).

---

## Filament Shield Integration and Authorization Architecture

AureusERP leverages `BezhanSalleh\FilamentShield` to bridge Filament resources, pages, and widgets with Spatie's `laravel-permission` role-based access control engine. Authorization is evaluated via Laravel's `Gate` and resource-specific Policy classes (`UserPolicy`, `RolePolicy`, etc.).

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        HTTPReq["IncomingHttpRequest"]
        AdminUI["FilamentAdminPanel"]
        APIClient["RestApiConsumer"]
    end

    subgraph "CodeEntitySpace"
        PanelAuth["Webkul\\Security\\Models\\User::canAccessPanel"]
        GateCheck["Illuminate\\Support\\Facades\\Gate"]
        PolicyClass["Webkul\\Security\\Policies\\RolePolicy"]
        SpatieRole["Spatie\\Permission\\Models\\Role"]
        SanctumGuard["Laravel\\Sanctum\\Sanctum"]
    end

    HTTPReq --> PanelAuth
    APIClient --> SanctumGuard
    AdminUI --> PolicyClass
    PolicyClass --> GateCheck
    GateCheck --> SpatieRole
    PanelAuth --> SpatieRole

    style PanelAuth fill:#f9f9f9,stroke:#333,stroke-width:1px
    style GateCheck fill:#f9f9f9,stroke:#333,stroke-width:1px
    style PolicyClass fill:#f9f9f9,stroke:#333,stroke-width:1px
    style SpatieRole fill:#f9f9f9,stroke:#333,stroke-width:1px
    style SanctumGuard fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Title: Authorization and Guard Integration Architecture

**Sources:** [plugins/webkul/security/src/Models/User.php:77-80](), [plugins/webkul/security/src/SecurityServiceProvider.php:54-76](), [plugins/webkul/security/src/Filament/Resources/RoleResource.php:31-95]()

---

## PermissionManager Naming and Key Generation

Because AureusERP features a modular plugin architecture where multiple packages may define entities with identical names (e.g., `ProductResource` in Sales, Inventory, and Purchase), raw Filament Shield permission keys would collide. The system solves this via `PermissionManager` by prefixing permission keys with plugin identifiers.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        PluginDev["PluginAuthor"]
        ResName["DuplicateResourceName"]
    end

    subgraph "CodeEntitySpace"
        PermMgr["Webkul\\PluginManager\\PermissionManager"]
        ShieldConfig["config/filament-shield.php"]
        RoleForm["Webkul\\Security\\Filament\\Resources\\RoleResource::getAllFormPermissions"]
        EditRolePage["Webkul\\Security\\Filament\\Resources\\RoleResource\\Pages\\EditRole"]
    end

    PluginDev --> ResName
    ResName --> PermMgr
    PermMgr --> ShieldConfig
    ShieldConfig --> RoleForm
    RoleForm --> EditRolePage

    style PermMgr fill:#f9f9f9,stroke:#333,stroke-width:1px
    style ShieldConfig fill:#f9f9f9,stroke:#333,stroke-width:1px
    style RoleForm fill:#f9f9f9,stroke:#333,stroke-width:1px
    style EditRolePage fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Title: Permission Key Resolution and Management Flow

**Sources:** [plugins/webkul/plugin-manager/src/PermissionManager.php:1-67](), [plugins/webkul/security/src/Filament/Resources/RoleResource.php:136-150](), [plugins/webkul/security/src/Filament/Resources/RoleResource/Pages/EditRole.php:62-82]()

---

## Ownership and Company Scopes

Data visibility in AureusERP is constrained by two distinct scoping mechanisms:
1. **Company Scope (`CompanyScope`)**: Restricts records to the currently active company context managed by `CompanyContext`.
2. **Ownership Scope (`HasOwnershipScope`)**: Restricts records based on the user's `resource_permission` setting (`PermissionType::GLOBAL`, `PermissionType::INDIVIDUAL`, or `PermissionType::GROUP`).

```mermaid
graph TB
    subgraph "Query Scoping Pipeline"
        Builder["Eloquent\\Builder"]
        CompanyFilter["Webkul\\Support\\Models\\Scopes\\CompanyScope"]
        OwnershipFilter["Webkul\\Security\\Traits\\HasOwnershipScope"]
        BypassGate["Gate::before('bypass_ownership_scope')"]
        FinalQuery["ScopedDatabaseQuery"]
    end

    Builder --> CompanyFilter
    CompanyFilter --> OwnershipFilter
    OwnershipFilter --> BypassGate
    BypassGate --> FinalQuery

    style CompanyFilter fill:#f9f9f9,stroke:#333,stroke-width:1px
    style OwnershipFilter fill:#f9f9f9,stroke:#333,stroke-width:1px
    style BypassGate fill:#f9f9f9,stroke:#333,stroke-width:1px
    style FinalQuery fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Title: Database Query Scoping Pipeline

**Sources:** [plugins/webkul/security/src/Models/User.php:33-73](), [plugins/webkul/security/src/SecurityServiceProvider.php:63-76](), [plugins/webkul/support/src/Models/Scopes/CompanyScope.php:1-37]()

---

## API Authentication via Sanctum

REST API endpoints are secured using Laravel Sanctum with custom token validation rules and revocation hooks registered in `SecurityServiceProvider`.

```mermaid
sequenceDiagram
    participant Client as APIClient
    participant Sanctum as Laravel\\Sanctum
    participant Provider as SecurityServiceProvider
    participant UserModel as Webkul\\Security\\Models\\User

    Client->>Sanctum: HTTP Request with Bearer Token
    Sanctum->>Provider: Authenticate Access Token Callback
    Provider->>UserModel: Check if tokenable->is_active
    alt User is Active
        UserModel-->>Provider: true
        Provider-->>Sanctum: Valid Token
        Sanctum-->>Client: 200 OK / Response Data
    else User Inactive or Deleted
        UserModel-->>Provider: false
        Provider-->>Sanctum: Invalid Token
        Sanctum-->>Client: 401 Unauthorized
    end
```

Title: Sanctum Token Validation Sequence

**Sources:** [plugins/webkul/security/src/SecurityServiceProvider.php:54-61](), [plugins/webkul/security/src/Models/User.php:145-148]()

---

## Role and User Management Implementation

The security plugin provides administrative interfaces for roles and users via `RoleResource` and `UserResource`.

### Role Management and Permissions Sync
Roles are configured through `RoleResource` and edited via `EditRole`, which handles synchronization of permission matrices, bulk toggle states (`permissions_sync_mode`), and protection against deleting core system roles [plugins/webkul/security/src/Filament/Resources/RoleResource.php:1-197](), [plugins/webkul/security/src/Filament/Resources/RoleResource/Pages/EditRole.php:1-113]().

### User Security Constraints
`UserResource` implements strict validation rules ensuring that the first user in the system retains admin privileges, and that the last remaining admin role cannot be removed [plugins/webkul/security/src/Filament/Resources/UserResource.php:80-116](). Furthermore, users cannot modify their own `resource_permission` level [plugins/webkul/security/src/Filament/Resources/UserResource/Pages/EditUser.php:102-124]().

**Sources:** [plugins/webkul/security/src/Filament/Resources/RoleResource.php:31-197](), [plugins/webkul/security/src/Filament/Resources/RoleResource/Pages/EditRole.php:1-113](), [plugins/webkul/security/src/Filament/Resources/UserResource.php:75-153](), [plugins/webkul/security/src/Filament/Resources/UserResource/Pages/EditUser.php:102-124]()

---

# Page: Multi-Company, Localization and Branding

# Multi-Company, Localization and Branding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [app/Filament/Support/View/Components/ButtonComponent.php](app/Filament/Support/View/Components/ButtonComponent.php)
- [app/Http/Middleware/ApplyBrandSettings.php](app/Http/Middleware/ApplyBrandSettings.php)
- [app/Http/Middleware/SetLocale.php](app/Http/Middleware/SetLocale.php)
- [app/Providers/AppServiceProvider.php](app/Providers/AppServiceProvider.php)
- [app/Support/BrandPalette.php](app/Support/BrandPalette.php)
- [config/app.php](config/app.php)
- [lang/ar/admin.php](lang/ar/admin.php)
- [lang/en/admin.php](lang/en/admin.php)
- [lang/es/admin.php](lang/es/admin.php)
- [lang/fr/admin.php](lang/fr/admin.php)
- [lang/pt_BR/admin.php](lang/pt_BR/admin.php)
- [plugins/webkul/employees/src/Filament/Clusters/Reportings/Resources/EmployeeSkillResource.php](plugins/webkul/employees/src/Filament/Clusters/Reportings/Resources/EmployeeSkillResource.php)
- [plugins/webkul/employees/src/Models/Calendar.php](plugins/webkul/employees/src/Models/Calendar.php)
- [plugins/webkul/employees/src/Models/CalendarAttendance.php](plugins/webkul/employees/src/Models/CalendarAttendance.php)
- [plugins/webkul/employees/src/Models/Department.php](plugins/webkul/employees/src/Models/Department.php)
- [plugins/webkul/employees/src/Models/DepartureReason.php](plugins/webkul/employees/src/Models/DepartureReason.php)
- [plugins/webkul/employees/src/Models/Employee.php](plugins/webkul/employees/src/Models/Employee.php)
- [plugins/webkul/employees/src/Models/EmployeeCategory.php](plugins/webkul/employees/src/Models/EmployeeCategory.php)
- [plugins/webkul/employees/src/Models/EmployeeJobPosition.php](plugins/webkul/employees/src/Models/EmployeeJobPosition.php)
- [plugins/webkul/employees/src/Models/EmployeeSkill.php](plugins/webkul/employees/src/Models/EmployeeSkill.php)
- [plugins/webkul/inventories/src/Models/Concerns/ChecksCrossCompanyTransfer.php](plugins/webkul/inventories/src/Models/Concerns/ChecksCrossCompanyTransfer.php)
- [plugins/webkul/plugin-manager/src/Console/Commands/FindMissingTranslations.php](plugins/webkul/plugin-manager/src/Console/Commands/FindMissingTranslations.php)
- [plugins/webkul/security/database/migrations/2026_01_23_074142_add_multi_factor_auth_columns_in_users_table.php](plugins/webkul/security/database/migrations/2026_01_23_074142_add_multi_factor_auth_columns_in_users_table.php)
- [plugins/webkul/support/database/settings/2026_06_12_000001_create_brand_settings.php](plugins/webkul/support/database/settings/2026_06_12_000001_create_brand_settings.php)
- [plugins/webkul/support/resources/lang/ar/filament/clusters/manage-branding.php](plugins/webkul/support/resources/lang/ar/filament/clusters/manage-branding.php)
- [plugins/webkul/support/resources/lang/ar/filament/pages/profile.php](plugins/webkul/support/resources/lang/ar/filament/pages/profile.php)
- [plugins/webkul/support/resources/lang/ar/support.php](plugins/webkul/support/resources/lang/ar/support.php)
- [plugins/webkul/support/resources/lang/en/filament/clusters/manage-branding.php](plugins/webkul/support/resources/lang/en/filament/clusters/manage-branding.php)
- [plugins/webkul/support/resources/lang/en/filament/pages/profile.php](plugins/webkul/support/resources/lang/en/filament/pages/profile.php)
- [plugins/webkul/support/resources/lang/en/support.php](plugins/webkul/support/resources/lang/en/support.php)
- [plugins/webkul/support/resources/lang/es/filament/clusters/manage-branding.php](plugins/webkul/support/resources/lang/es/filament/clusters/manage-branding.php)
- [plugins/webkul/support/resources/lang/es/support.php](plugins/webkul/support/resources/lang/es/support.php)
- [plugins/webkul/support/resources/lang/fr/filament/clusters/manage-branding.php](plugins/webkul/support/resources/lang/fr/filament/clusters/manage-branding.php)
- [plugins/webkul/support/resources/lang/fr/support.php](plugins/webkul/support/resources/lang/fr/support.php)
- [plugins/webkul/support/resources/lang/pt_BR/filament/clusters/manage-branding.php](plugins/webkul/support/resources/lang/pt_BR/filament/clusters/manage-branding.php)
- [plugins/webkul/support/resources/lang/pt_BR/support.php](plugins/webkul/support/resources/lang/pt_BR/support.php)
- [plugins/webkul/support/resources/views/filament/clusters/settings/pages/branding-color-hint.blade.php](plugins/webkul/support/resources/views/filament/clusters/settings/pages/branding-color-hint.blade.php)
- [plugins/webkul/support/resources/views/filament/clusters/settings/pages/branding-color-preview.blade.php](plugins/webkul/support/resources/views/filament/clusters/settings/pages/branding-color-preview.blade.php)
- [plugins/webkul/support/resources/views/pages/profile.blade.php](plugins/webkul/support/resources/views/pages/profile.blade.php)
- [plugins/webkul/support/src/Exceptions/CrossCompanyException.php](plugins/webkul/support/src/Exceptions/CrossCompanyException.php)
- [plugins/webkul/support/src/Filament/Clusters/Settings/Pages/ManageBranding.php](plugins/webkul/support/src/Filament/Clusters/Settings/Pages/ManageBranding.php)
- [plugins/webkul/support/src/Filament/Concerns/HandlesCrossCompanyException.php](plugins/webkul/support/src/Filament/Concerns/HandlesCrossCompanyException.php)
- [plugins/webkul/support/src/Filament/Pages/Profile.php](plugins/webkul/support/src/Filament/Pages/Profile.php)
- [plugins/webkul/support/src/Models/Company.php](plugins/webkul/support/src/Models/Company.php)
- [plugins/webkul/support/src/Settings/BrandSettings.php](plugins/webkul/support/src/Settings/BrandSettings.php)
- [plugins/webkul/support/src/Support/CompanyConsistencyGuard.php](plugins/webkul/support/src/Support/CompanyConsistencyGuard.php)
- [plugins/webkul/support/src/SupportServiceProvider.php](plugins/webkul/support/src/SupportServiceProvider.php)
- [plugins/webkul/support/src/Traits/BelongsToCompany.php](plugins/webkul/support/src/Traits/BelongsToCompany.php)
- [plugins/webkul/support/src/Traits/ChecksCompanyConsistency.php](plugins/webkul/support/src/Traits/ChecksCompanyConsistency.php)
- [plugins/webkul/support/src/Traits/HasFilamentDefaults.php](plugins/webkul/support/src/Traits/HasFilamentDefaults.php)
- [plugins/webkul/support/src/Traits/HasRtlSupport.php](plugins/webkul/support/src/Traits/HasRtlSupport.php)
- [plugins/webkul/support/src/Traits/PDFHandler.php](plugins/webkul/support/src/Traits/PDFHandler.php)
- [plugins/webkul/support/src/helpers.php](plugins/webkul/support/src/helpers.php)
- [plugins/webkul/support/tests/Feature/Workflows/CompanyWriteIsolationTest.php](plugins/webkul/support/tests/Feature/Workflows/CompanyWriteIsolationTest.php)

</details>



## Purpose and Scope
This document covers the technical architecture of the AureusERP support plugin (`webkul/support`), focusing on multi-company tenant scoping, internationalization (i18n), Right-to-Left (RTL) layout engines, formatting helpers, and runtime branding customization. It details how the framework maintains data integrity across multi-company environments, processes localized requests, and dynamically injects brand-specific palettes and assets into Filament panels.

---

## 1. Multi-Company Architecture and Data Isolation

AureusERP provides multi-company and multi-branch tenancy through the core support plugin. Tenancy context is managed globally per request and enforced via database query scopes and relationship consistency checks.

### `CompanyContext` Service and Switcher
The `CompanyContext` service manages the user's active company selections and allowed company scopes `[plugins/webkul/support/src/Services/CompanyContext.php]`. The active company selection is persisted in session storage and controlled via the `CompanyContextController` endpoint `[plugins/webkul/support/src/SupportServiceProvider.php:110-112]`.

In the Filament admin panel, a render hook injects a company switcher dropdown into the global search bar header (`PanelsRenderHook::GLOBAL_SEARCH_BEFORE`) `[plugins/webkul/support/src/SupportServiceProvider.php:114-126]`.

```mermaid
graph TD
    UserSelection["User Selects Company"] -->|"POST /company-context/set"| Controller["CompanyContextController::set"]
    Controller -->|"Updates Session"| Context["CompanyContext Service"]
    Context -->|"Filters Queries"| Scope["CompanyScope"]
    Scope -->|"SQL Where Clause"| DB[(Database)]

    classDef default stroke:#000,fill:none;
```
*Sources: `plugins/webkul/support/src/SupportServiceProvider.php:110-126`, `plugins/webkul/support/src/Services/CompanyContext.php`*

### `BelongsToCompany` and `CompanyScope`
Eloquent models belonging to a company use the `BelongsToCompany` trait. When a query is executed, the `CompanyScope` global scope restricts results to the active company context unless a super-admin bypasses the check via policy gates (`bypass_company_scope`) `[plugins/webkul/support/src/SupportServiceProvider.php:96-106]`.

```mermaid
graph TD
    NaturalSpace["Natural Language: Multi-Company Data Isolation"] --> CodeSpace

    subgraph CodeSpace ["Code Entity Space"]
        CC["Webkul\\Support\\Services\\CompanyContext"]
        CS["Webkul\\Support\\Models\\Scopes\\CompanyScope"]
        BTC["Webkul\\Support\\Traits\\BelongsToCompany"]
        CCG["Webkul\\Support\\Support\\CompanyConsistencyGuard"]
        CCE["Webkul\\Support\\Exceptions\\CrossCompanyException"]

        CC -->|"Provides active ID"| CS
        BTC -->|"Applies global scope"| CS
        CCG -->|"Throws on mismatch"| CCE
    end

    classDef default stroke:#000,fill:none;
```
*Sources: `plugins/webkul/support/src/SupportServiceProvider.php:96-106`, `plugins/webkul/support/src/Models/Scopes/CompanyScope.php`, `plugins/webkul/support/src/Traits/BelongsToCompany.php`, `plugins/webkul/support/src/Support/CompanyConsistencyGuard.php`, `plugins/webkul/support/src/Exceptions/CrossCompanyException.php`*

### Consistency Guards and Cross-Company Exceptions
To prevent data corruption where a record in Company A references a related entity (e.g., a Warehouse, Journal, or Partner) in Company B, the `CompanyConsistencyGuard` validates relationship boundaries during model saving. If a mismatch is detected, it throws a `CrossCompanyException` `[plugins/webkul/support/src/Exceptions/CrossCompanyException.php]`, aborting database transactions.

*Sources: `plugins/webkul/support/src/Support/CompanyConsistencyGuard.php`, `plugins/webkul/support/src/Exceptions/CrossCompanyException.php`*

---

## 2. Localization and RTL Support

### `SetLocale` Middleware
Incoming requests pass through the `SetLocale` middleware, which resolves the active application locale based on the following precedence order `[app/Http/Middleware/SetLocale.php:18-34]`:
1. URL query parameter (`?lang=...`)
2. Session state (`Session::get('locale')`)
3. Authenticated user's `language` attribute (`$user->language`)
4. Application default fallback locale (`config('app.locale')`)

```mermaid
graph TD
    Request["Incoming Request"] --> Query{"Query ?lang= set?"}
    Query -->|Yes| SetQuery["Use Query Lang & Update Session"]
    Query -->|No| SessionCheck{"Session 'locale' set?"}
    SessionCheck -->|Yes| SetSession["Use Session Lang"]
    SessionCheck -->|No| UserCheck{"Authenticated User Language?"}
    UserCheck -->|Yes| SetUser["Use User->language"]
    UserCheck -->|No| Fallback["Use config app.locale"]

    SetQuery --> Apply["App::setLocale($locale)"]
    SetSession --> Apply
    SetUser --> Apply
    Fallback --> Apply

    classDef default stroke:#000,fill:none;
```
*Sources: `app/Http/Middleware/SetLocale.php:18-44`*

### Translation Files and Structure
Translations are managed via language directories under `lang/` and plugin-specific resource folders. For example, navigation labels and system terms are defined across language packs (`lang/en/admin.php`, `lang/ar/admin.php`) `[lang/en/admin.php:1-31], [lang/ar/admin.php:1-31]`.

*Sources: `lang/en/admin.php:1-31`, `lang/ar/admin.php:1-31`*

### RTL Layout Engine
The `HasRtlSupport` trait and helper functions handle Right-to-Left formatting for Arabic and other RTL languages `[plugins/webkul/support/src/Traits/HasRtlSupport.php]`. 

For rendered HTML output (such as PDF invoices and generated reports), the `prepare_rtl_html()` function parses the DOM using `DOMDocument` and `DOMXPath`, reversing table cell ordering (`<td>`, `<th>`) and applying Arabic Unicode glyph shaping via `ArPHP\I18N\Arabic` where applicable `[plugins/webkul/support/src/helpers.php:134-179]`.

*Sources: `plugins/webkul/support/src/Traits/HasRtlSupport.php`, `plugins/webkul/support/src/helpers.php:134-179`*

---

## 3. Formatting Helpers

The framework provides robust helper functions in `plugins/webkul/support/src/helpers.php` for handling currency, time conversions, and numerical checks.

### Currency and Money Formatting
The `money()` helper formats numeric amounts using Laravel's `Number::currency` utility, integrating with active currency settings and locale rules `[plugins/webkul/support/src/helpers.php:69-91]`:
* Automatically resolves the default currency code via `default_currency_code()` if omitted.
* Forces Latin numerals (`-u-nu-latn`) for strict numeric parsing unless running under an RTL context.
* Supports division scaling factors (`$divideBy`) for unit conversions.

```php
// Example helper signature
money(float|Closure $amount, string|Closure|null $currency = null, int $divideBy = 0, string|Closure|null $locale = null): string
```
*Sources: `plugins/webkul/support/src/helpers.php:24-91`*

### Time and Float Utilities
* `format_float_time()`: Converts fractional decimal hours into `HH:MM` time formats `[plugins/webkul/support/src/helpers.php:181-195]`.
* `parse_float_time()`: Parses `HH:MM` strings back into decimal float hours `[plugins/webkul/support/src/helpers.php:197-214]`.

*Sources: `plugins/webkul/support/src/helpers.php:181-214`*

---

## 4. Runtime Branding and Theming Engine

AureusERP allows administrators to customize system branding, color palettes, logos, and favicons dynamically via the Filament settings cluster.

### Settings and Management UI
* `BrandSettings`: A Spatie-based settings class storing branding configurations (`plugins/webkul/support/src/Settings/BrandSettings.php`).
* `ManageBranding`: A Filament Settings Page providing color pickers, preset palette selection tabs, and logo/favicon upload fields (`plugins/webkul/support/src/Filament/Clusters/Settings/Pages/ManageBranding.php:27-154`).

*Sources: `plugins/webkul/support/src/Settings/BrandSettings.php`, `plugins/webkul/support/src/Filament/Clusters/Settings/Pages/ManageBranding.php:27-154`*

### Middleware Application and Palette Generation
The `ApplyBrandSettings` middleware intercepts HTTP requests inside Filament panels, fetching stored brand configurations and registering custom color palettes and assets at runtime `[app/Http/Middleware/ApplyBrandSettings.php:17-94]`.

```mermaid
graph TD
    Request["Incoming Filament Panel Request"] --> Middleware["ApplyBrandSettings Middleware"]
    Middleware --> FetchSettings["Retrieve BrandSettings"]
    FetchSettings --> ProcessColors["Map Primary, Success, Danger, Warning, Info Colors"]
    ProcessColors --> PaletteGen["BrandPalette::fromHex() Generation"]
    PaletteGen --> Register["FilamentColor::register()"]
    Middleware --> Assets["Inject Custom Logo, Dark Logo, Favicon & Height"]
    Assets --> Next["Proceed to Request ($next)"]

    classDef default stroke:#000,fill:none;
```
*Sources: `app/Http/Middleware/ApplyBrandSettings.php:17-94`, `app/Support/BrandPalette.php`*

---

## Sources
- `plugins/webkul/support/src/SupportServiceProvider.php`
- `plugins/webkul/support/src/Services/CompanyContext.php`
- `plugins/webkul/support/src/Models/Company.php`
- `plugins/webkul/support/src/Models/Scopes/CompanyScope.php`
- `plugins/webkul/support/src/Traits/BelongsToCompany.php`
- `plugins/webkul/support/src/Support/CompanyConsistencyGuard.php`
- `plugins/webkul/support/src/Exceptions/CrossCompanyException.php`
- `plugins/webkul/support/src/helpers.php`
- `app/Http/Middleware/SetLocale.php`
- `plugins/webkul/support/src/Traits/HasRtlSupport.php`
- `lang/en/admin.php`
- `lang/ar/admin.php`
- `plugins/webkul/support/src/Settings/BrandSettings.php`
- `plugins/webkul/support/src/Filament/Clusters/Settings/Pages/ManageBranding.php`
- `app/Http/Middleware/ApplyBrandSettings.php`
- `app/Support/BrandPalette.php`

---

# Page: Chatter, Activities and Calendars

# Chatter, Activities and Calendars

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/chatter/database/migrations/2025_03_12_072356_add_column_is_read_to_chatter_messages_table.php](plugins/webkul/chatter/database/migrations/2025_03_12_072356_add_column_is_read_to_chatter_messages_table.php)
- [plugins/webkul/chatter/resources/dist/chatter.css](plugins/webkul/chatter/resources/dist/chatter.css)
- [plugins/webkul/chatter/resources/views/filament/infolists/components/activities/content-text-entry.blade.php](plugins/webkul/chatter/resources/views/filament/infolists/components/activities/content-text-entry.blade.php)
- [plugins/webkul/chatter/resources/views/filament/infolists/components/activities/repeatable-entry.blade.php](plugins/webkul/chatter/resources/views/filament/infolists/components/activities/repeatable-entry.blade.php)
- [plugins/webkul/chatter/resources/views/filament/infolists/components/activities/title-text-entry.blade.php](plugins/webkul/chatter/resources/views/filament/infolists/components/activities/title-text-entry.blade.php)
- [plugins/webkul/chatter/resources/views/filament/infolists/components/messages/content-text-entry.blade.php](plugins/webkul/chatter/resources/views/filament/infolists/components/messages/content-text-entry.blade.php)
- [plugins/webkul/chatter/resources/views/filament/infolists/components/messages/repeatable-entry.blade.php](plugins/webkul/chatter/resources/views/filament/infolists/components/messages/repeatable-entry.blade.php)
- [plugins/webkul/chatter/resources/views/filament/infolists/components/messages/title-text-entry.blade.php](plugins/webkul/chatter/resources/views/filament/infolists/components/messages/title-text-entry.blade.php)
- [plugins/webkul/chatter/resources/views/filament/widgets/chatter.blade.php](plugins/webkul/chatter/resources/views/filament/widgets/chatter.blade.php)
- [plugins/webkul/chatter/resources/views/livewire/chatter-panel.blade.php](plugins/webkul/chatter/resources/views/livewire/chatter-panel.blade.php)
- [plugins/webkul/chatter/src/ChatterServiceProvider.php](plugins/webkul/chatter/src/ChatterServiceProvider.php)
- [plugins/webkul/chatter/src/Filament/Actions/ChatterAction.php](plugins/webkul/chatter/src/Filament/Actions/ChatterAction.php)
- [plugins/webkul/manufacturing/database/factories/OrderFactory.php](plugins/webkul/manufacturing/database/factories/OrderFactory.php)
- [plugins/webkul/manufacturing/database/factories/UnbuildOrderFactory.php](plugins/webkul/manufacturing/database/factories/UnbuildOrderFactory.php)
- [plugins/webkul/manufacturing/database/factories/WorkCenterFactory.php](plugins/webkul/manufacturing/database/factories/WorkCenterFactory.php)
- [plugins/webkul/manufacturing/database/factories/WorkCenterProductivityLogFactory.php](plugins/webkul/manufacturing/database/factories/WorkCenterProductivityLogFactory.php)
- [plugins/webkul/manufacturing/resources/lang/ar/system.php](plugins/webkul/manufacturing/resources/lang/ar/system.php)
- [plugins/webkul/manufacturing/resources/lang/en/system.php](plugins/webkul/manufacturing/resources/lang/en/system.php)
- [plugins/webkul/manufacturing/src/Models/WorkCenter.php](plugins/webkul/manufacturing/src/Models/WorkCenter.php)
- [plugins/webkul/manufacturing/src/Models/WorkCenterProductivityLog.php](plugins/webkul/manufacturing/src/Models/WorkCenterProductivityLog.php)
- [plugins/webkul/manufacturing/src/Models/WorkCenterProductivityLoss.php](plugins/webkul/manufacturing/src/Models/WorkCenterProductivityLoss.php)
- [plugins/webkul/products/src/Filament/Resources/CategoryResource.php](plugins/webkul/products/src/Filament/Resources/CategoryResource.php)
- [plugins/webkul/sales/resources/lang/en/filament/clusters/configurations/resources/activity-plan.php](plugins/webkul/sales/resources/lang/en/filament/clusters/configurations/resources/activity-plan.php)
- [plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ActivityPlanResource.php](plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ActivityPlanResource.php)
- [plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ActivityPlanResource/Pages/EditActivityPlan.php](plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ActivityPlanResource/Pages/EditActivityPlan.php)
- [plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ActivityPlanResource/Pages/ManageActivityPlanTemplates.php](plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ActivityPlanResource/Pages/ManageActivityPlanTemplates.php)
- [plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ActivityPlanResource/Pages/ViewActivityPlan.php](plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ActivityPlanResource/Pages/ViewActivityPlan.php)
- [plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ActivityPlanResource/RelationManagers/ActivityTemplateRelationManager.php](plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ActivityPlanResource/RelationManagers/ActivityTemplateRelationManager.php)
- [plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ActivityTypeResource/Pages/CreateActivityType.php](plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ActivityTypeResource/Pages/CreateActivityType.php)
- [plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ActivityTypeResource/Pages/EditActivityType.php](plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ActivityTypeResource/Pages/EditActivityType.php)
- [plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ActivityTypeResource/Pages/ViewActivityType.php](plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ActivityTypeResource/Pages/ViewActivityType.php)
- [plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ProductCategoryResource/Pages/CreateProductCategory.php](plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ProductCategoryResource/Pages/CreateProductCategory.php)
- [plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ProductCategoryResource/Pages/EditProductCategory.php](plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ProductCategoryResource/Pages/EditProductCategory.php)
- [plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ProductCategoryResource/Pages/ManageProducts.php](plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ProductCategoryResource/Pages/ManageProducts.php)
- [plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ProductCategoryResource/Pages/ViewProductCategory.php](plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ProductCategoryResource/Pages/ViewProductCategory.php)
- [plugins/webkul/security/src/Filament/Clusters/Settings/Pages/ManageActivity.php](plugins/webkul/security/src/Filament/Clusters/Settings/Pages/ManageActivity.php)
- [plugins/webkul/support/database/migrations/2024_12_12_115256_create_activity_types_table.php](plugins/webkul/support/database/migrations/2024_12_12_115256_create_activity_types_table.php)
- [plugins/webkul/support/database/migrations/2026_04_29_065935_add_resource_columns_in_calendar_leaves_table.php](plugins/webkul/support/database/migrations/2026_04_29_065935_add_resource_columns_in_calendar_leaves_table.php)
- [plugins/webkul/support/database/migrations/2026_05_01_065935_add_resource_columns_in_calendar_attendances_table.php](plugins/webkul/support/database/migrations/2026_05_01_065935_add_resource_columns_in_calendar_attendances_table.php)
- [plugins/webkul/support/resources/lang/en/filament/resources/activity-type.php](plugins/webkul/support/resources/lang/en/filament/resources/activity-type.php)
- [plugins/webkul/support/src/Filament/Resources/ActivityTypeResource.php](plugins/webkul/support/src/Filament/Resources/ActivityTypeResource.php)
- [plugins/webkul/support/src/Models/ActivityType.php](plugins/webkul/support/src/Models/ActivityType.php)
- [plugins/webkul/support/src/Models/Calendar.php](plugins/webkul/support/src/Models/Calendar.php)
- [plugins/webkul/support/src/Models/CalendarAttendance.php](plugins/webkul/support/src/Models/CalendarAttendance.php)
- [plugins/webkul/support/src/Models/CalendarLeave.php](plugins/webkul/support/src/Models/CalendarLeave.php)
- [plugins/webkul/support/src/Traits/HasRecordNavigationTabs.php](plugins/webkul/support/src/Traits/HasRecordNavigationTabs.php)
- [public/css/chatter/chatter.css](public/css/chatter/chatter.css)
- [resources/svg/pin.svg](resources/svg/pin.svg)
- [resources/svg/un-pin.svg](resources/svg/un-pin.svg)

</details>



The scope of this section covers the communication, logging, task tracking, and working-time scheduling framework within AureusERP. This subsystem is split across the `chatter` plugin for contextual discussions, notes, and activity feeds, the `support` plugin for foundational definitions like `ActivityType` and `Calendar`, and manufacturing/sales integration for capacity planning.

---

## 2.5.1 Chatter Messaging and Activity Log Subsystem

The chatter subsystem provides real-time event logging, discussion threads, document pinning, attachment handling, and follower management on any Eloquent model implementing chatter traits. 

The primary entry point in Filament resources is `ChatterAction`, which instantiates the chatter interface modal or embedded view [plugins/webkul/chatter/src/Filament/Actions/ChatterAction.php:14-334]. The livewire component `ChatterPanel` renders the active tab (`messages`, `activities`, filters, files, and followers) [plugins/webkul/chatter/resources/views/livewire/chatter-panel.blade.php:1-153].

Messages and activity entries are structured via specialized infolist entry components:
- Message content rendering: [plugins/webkul/chatter/resources/views/filament/infolists/components/messages/content-text-entry.blade.php:1-123]
- Message header/title rendering: [plugins/webkul/chatter/resources/views/filament/infolists/components/messages/title-text-entry.blade.php:1-40]
- Activity content rendering: [plugins/webkul/chatter/resources/views/filament/infolists/components/activities/content-text-entry.blade.php:1-110]
- Activity header/title rendering: [plugins/webkul/chatter/resources/views/filament/infolists/components/activities/title-text-entry.blade.php:1-40]

### Chatter Subsystem Architecture

```mermaid
graph TD
    A["ChatterAction"] -->|Configures & Opens| B["ChatterPanel"]
    B -->|Renders Chat Feed| C["content-text-entry.blade.php"]
    B -->|Renders Chat Headers| D["title-text-entry.blade.php"]
    B -->|Renders Activities| E["activities/content-text-entry.blade.php"]
    B -->|Renders Activity Actions| F["activities/title-text-entry.blade.php"]
    
    subgraph "Code Entity Space"
        A
        B
        C
        D
        E
        F
    end
```
Sources: [plugins/webkul/chatter/src/Filament/Actions/ChatterAction.php:14-333](), [plugins/webkul/chatter/resources/views/livewire/chatter-panel.blade.php:1-152](), [plugins/webkul/chatter/resources/views/filament/infolists/components/messages/content-text-entry.blade.php:1-123](), [plugins/webkul/chatter/resources/views/filament/infolists/components/messages/title-text-entry.blade.php:1-39](), [plugins/webkul/chatter/resources/views/filament/infolists/components/activities/content-text-entry.blade.php:1-109](), [plugins/webkul/chatter/resources/views/filament/infolists/components/activities/title-text-entry.blade.php:1-40]()

---

## 2.5.2 Activity Types and Plans

Activities in AureusERP represent scheduled tasks tied to records (such as phone calls, emails, or meetings). They are configured globally through `ActivityTypeResource` and structured via `ActivityPlanResource`.

- `ActivityTypeResource`: Defines the administrative resource for managing base activity configurations (icons, default summaries, email templates) [plugins/webkul/support/src/Filament/Resources/ActivityTypeResource.php:1-57].
- `ActivityPlanResource`: Manages grouped collections of template activities that can be automatically assigned to sales orders, projects, or CRM leads [plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ActivityPlanResource.php:1-72].

Sources: [plugins/webkul/support/src/Filament/Resources/ActivityTypeResource.php:1-57](), [plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ActivityPlanResource.php:1-72]()

---

## 2.5.3 Shared Calendar and Working-Time Models

The system implements robust schedule management using the `Calendar` model [plugins/webkul/support/src/Models/Calendar.php:17-56]. Calendars manage work shifts, attendances (`CalendarAttendance`), leaves (`CalendarLeave`), and timezones.

### Key Calendar Engine Methods
- `planHours(float $hours, Carbon $dayDt, bool $computeLeaves = false, ?Closure $filter = null, $resource = null)`: Calculates future or past datetimes by traversing valid working time intervals [plugins/webkul/support/src/Models/Calendar.php:72-123].
- `getWorkIntervalsBatch(...)`: Computes net work intervals by subtracting leave periods from gross attendance intervals [plugins/webkul/support/src/Models/Calendar.php:156-195].
- `getAttendanceIntervalsBatch(...)`: Retrieves raw attendance blocks [plugins/webkul/support/src/Models/Calendar.php:197-217].

Manufacturing work centers (`WorkCenter`) leverage the `Calendar` engine to schedule production steps and find available capacity slots via methods like `findFirstAvailableSlot()` [plugins/webkul/manufacturing/src/Models/WorkCenter.php:140-177] and `workingIntervals()` [plugins/webkul/manufacturing/src/Models/WorkCenter.php:203-206].

### Calendar Scheduling & Work Center Integration

```mermaid
graph TD
    WC["WorkCenter"] -->|Queries Working Intervals| CAL["Calendar"]
    CAL -->|Calls getWorkIntervalsBatch| CAL_BATCH["Calendar::getWorkIntervalsBatch"]
    CAL -->|Calls planHours| PLAN["Calendar::planHours"]
    CAL -->|Queries Attendances| CA["CalendarAttendance"]
    CAL -->|Queries Leaves| CL["CalendarLeave"]
    
    subgraph "Code Entity Space"
        WC
        CAL
        CAL_BATCH
        PLAN
        CA
        CL
    end
```
Sources: [plugins/webkul/support/src/Models/Calendar.php:17-217](), [plugins/webkul/manufacturing/src/Models/WorkCenter.php:25-209]()

---

# Page: Financial Management

# Financial Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/accounts/src/AccountManager.php](plugins/webkul/accounts/src/AccountManager.php)
- [plugins/webkul/accounts/src/AccountServiceProvider.php](plugins/webkul/accounts/src/AccountServiceProvider.php)
- [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Actions/PayAction.php](plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Actions/PayAction.php)
- [plugins/webkul/accounts/src/Filament/Resources/JournalResource.php](plugins/webkul/accounts/src/Filament/Resources/JournalResource.php)
- [plugins/webkul/accounts/src/Models/Journal.php](plugins/webkul/accounts/src/Models/Journal.php)
- [plugins/webkul/accounts/src/Models/Move.php](plugins/webkul/accounts/src/Models/Move.php)
- [plugins/webkul/accounts/src/Models/MoveLine.php](plugins/webkul/accounts/src/Models/MoveLine.php)
- [plugins/webkul/accounts/src/Models/Payment.php](plugins/webkul/accounts/src/Models/Payment.php)
- [plugins/webkul/accounts/src/Models/PaymentRegister.php](plugins/webkul/accounts/src/Models/PaymentRegister.php)
- [plugins/webkul/accounts/src/Models/Tax.php](plugins/webkul/accounts/src/Models/Tax.php)
- [plugins/webkul/accounts/src/TaxManager.php](plugins/webkul/accounts/src/TaxManager.php)
- [plugins/webkul/support/src/Models/Currency.php](plugins/webkul/support/src/Models/Currency.php)

</details>



The Financial Management subsystem in Aureus ERP provides a comprehensive accounting architecture centered around the unified `Move` model (`Webkul\Account\Models\Move`), which handles customer invoices, vendor bills, credit notes, refunds, and payment entries within a single database table (`accounts_account_moves`) [plugins/webkul/accounts/src/Models/Move.php:38-46](). Orchestrated via `AccountManager` [plugins/webkul/accounts/src/AccountManager.php:17-127]() and supported by domain services like `TaxManager` [plugins/webkul/accounts/src/TaxManager.php:10-192]() and `MoveWorkflow`, the subsystem manages double-entry bookkeeping, taxation, multi-currency conversions, and reporting.

As a parent page, this document outlines the core architecture and high-level relationships. For deep technical implementation details, form schemas, and resource workflows, refer to the respective child pages below.

---

## Unified Document Architecture

All financial documents in the system share the same core `Move` model structure [plugins/webkul/accounts/src/Models/Move.php:38-46](), differentiated by their `move_type` enum attributes and managed through specialized Filament resources.

```mermaid
graph TB
    subgraph "Core Data Entity"
        Move["Move Model<br/>(accounts_account_moves)"]
    end
    
    subgraph "Document Types (move_type)"
        OUT_INVOICE["OUT_INVOICE<br/>Customer Invoice"]
        IN_INVOICE["IN_INVOICE<br/>Vendor Bill"]
        OUT_REFUND["OUT_REFUND<br/>Customer Credit Note"]
        IN_REFUND["IN_REFUND<br/>Vendor Refund"]
        ENTRY["ENTRY<br/>Payment Entry"]
    end
    
    Move --> OUT_INVOICE
    Move --> IN_INVOICE
    Move --> OUT_REFUND
    Move --> IN_REFUND
    Move --> ENTRY
```

**Diagram Title**: Financial Document Model - Unified Move Architecture

Sources: [plugins/webkul/accounts/src/Models/Move.php:38-46](), [plugins/webkul/accounts/src/Models/Move.php:50-56]()

---

## Accounting Subsystem Child Pages

The financial management domain is divided into six specialized child pages covering distinct operational areas:

### 3.1 Invoice Management
Covers the customer invoice lifecycle (`DRAFT` through `POSTED` and `CANCEL`), Filament form schemas, line item management (`MoveLine`), automated tax calculations, and resource actions such as confirmation, cancellation, preview, and printing/sending. For details, see [Invoice Management](#3.1).

Sources: [plugins/webkul/accounts/src/Models/Move.php:38-124](), [plugins/webkul/accounts/src/Models/MoveLine.php:30-88]()

### 3.2 Bill Management
Details vendor bill handling under the `IN_INVOICE` document type, bill-specific table views and resource configurations, vendor cluster integrations, and associated validation workflows. For details, see [Bill Management](#3.2).

Sources: [plugins/webkul/accounts/src/Models/Move.php:53-53]()

### 3.3 Credit Notes and Refunds
Explains the `MoveReversal` system, `OUT_REFUND` and `IN_REFUND` document types, `MoveWorkflow` reversal orchestration services, and the complete refund processing lifecycle. For details, see [Credit Notes and Refunds](#3.3).

Sources: [plugins/webkul/accounts/src/Models/Move.php:52-54](), [plugins/webkul/accounts/src/AccountManager.php:53-56]()

### 3.4 Payment Processing
Describes `PayAction`, `PaymentRegister` and `PaymentRegistrar` models, payment methods, terms, partial/full settlements, ledger reconciliation, and `payment_state` transitions (`NOT_PAID`, `PARTIAL`, `PAID`, `IN_PAYMENT`). For details, see [Payment Processing](#3.4).

Sources: [plugins/webkul/accounts/src/Models/Payment.php:30-78](), [plugins/webkul/accounts/src/Models/PaymentRegister.php:22-58](), [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Actions/PayAction.php:31-150]()

### 3.5 Chart of Accounts, Journals and Taxes
Documents the `Account` and `Journal` models, journal entries and items, multi-currency support (`Currency`), tax configuration, fiscal positions, and tax computation via `TaxManager`. For details, see [Chart of Accounts, Journals and Taxes](#3.5).

Sources: [plugins/webkul/accounts/src/Models/Journal.php:27-68](), [plugins/webkul/accounts/src/TaxManager.php:10-122](), [plugins/webkul/support/src/Models/Currency.php:13-35]()

### 3.6 Accounting Reporting and Dashboards
Covers the accounting reporting cluster (General Ledger, Partner Ledger, Aged Receivable/Payable, Trial Balance, Profit & Loss, Balance Sheet) and dashboard widgets tracking financial performance and revenue metrics. For details, see [Accounting Reporting and Dashboards](#3.6).

Sources: [plugins/webkul/accounts/src/AccountServiceProvider.php:47-122]()

---

# Page: Invoice Management

# Invoice Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/accounts/database/migrations/2025_04_10_053345_alter_accounts_account_moves_table.php](plugins/webkul/accounts/database/migrations/2025_04_10_053345_alter_accounts_account_moves_table.php)
- [plugins/webkul/accounts/database/migrations/2025_04_10_053349_alter_accounts_account_move_lines_table.php](plugins/webkul/accounts/database/migrations/2025_04_10_053349_alter_accounts_account_move_lines_table.php)
- [plugins/webkul/accounts/resources/lang/en/filament/resources/invoice/actions/preview.php](plugins/webkul/accounts/resources/lang/en/filament/resources/invoice/actions/preview.php)
- [plugins/webkul/accounts/resources/lang/en/filament/resources/invoice/actions/print-and-send.php](plugins/webkul/accounts/resources/lang/en/filament/resources/invoice/actions/print-and-send.php)
- [plugins/webkul/accounts/resources/lang/en/filament/resources/invoice/pages/list-invoice.php](plugins/webkul/accounts/resources/lang/en/filament/resources/invoice/pages/list-invoice.php)
- [plugins/webkul/accounts/resources/views/bill/actions/preview/index.blade.php](plugins/webkul/accounts/resources/views/bill/actions/preview/index.blade.php)
- [plugins/webkul/accounts/resources/views/credit-note/actions/preview/index.blade.php](plugins/webkul/accounts/resources/views/credit-note/actions/preview/index.blade.php)
- [plugins/webkul/accounts/resources/views/invoice/actions/preview/index.blade.php](plugins/webkul/accounts/resources/views/invoice/actions/preview/index.blade.php)
- [plugins/webkul/accounts/resources/views/refund/actions/preview/index.blade.php](plugins/webkul/accounts/resources/views/refund/actions/preview/index.blade.php)
- [plugins/webkul/accounts/src/Filament/Resources/BillResource.php](plugins/webkul/accounts/src/Filament/Resources/BillResource.php)
- [plugins/webkul/accounts/src/Filament/Resources/BillResource/Pages/CreateBill.php](plugins/webkul/accounts/src/Filament/Resources/BillResource/Pages/CreateBill.php)
- [plugins/webkul/accounts/src/Filament/Resources/BillResource/Pages/EditBill.php](plugins/webkul/accounts/src/Filament/Resources/BillResource/Pages/EditBill.php)
- [plugins/webkul/accounts/src/Filament/Resources/BillResource/Pages/ListBills.php](plugins/webkul/accounts/src/Filament/Resources/BillResource/Pages/ListBills.php)
- [plugins/webkul/accounts/src/Filament/Resources/BillResource/Pages/ViewBill.php](plugins/webkul/accounts/src/Filament/Resources/BillResource/Pages/ViewBill.php)
- [plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource.php](plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource.php)
- [plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource/Pages/CreateCreditNote.php](plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource/Pages/CreateCreditNote.php)
- [plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource/Pages/EditCreditNote.php](plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource/Pages/EditCreditNote.php)
- [plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource/Pages/ListCreditNotes.php](plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource/Pages/ListCreditNotes.php)
- [plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource/Pages/ViewCreditNote.php](plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource/Pages/ViewCreditNote.php)
- [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource.php](plugins/webkul/accounts/src/Filament/Resources/InvoiceResource.php)
- [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Actions/CancelAction.php](plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Actions/CancelAction.php)
- [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Actions/ConfirmAction.php](plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Actions/ConfirmAction.php)
- [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Actions/PreviewAction.php](plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Actions/PreviewAction.php)
- [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Actions/PrintAndSendAction.php](plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Actions/PrintAndSendAction.php)
- [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Actions/ResetToDraftAction.php](plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Actions/ResetToDraftAction.php)
- [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Actions/SetAsCheckedAction.php](plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Actions/SetAsCheckedAction.php)
- [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Pages/CreateInvoice.php](plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Pages/CreateInvoice.php)
- [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Pages/EditInvoice.php](plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Pages/EditInvoice.php)
- [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Pages/ViewInvoice.php](plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Pages/ViewInvoice.php)
- [plugins/webkul/accounts/src/Filament/Resources/RefundResource.php](plugins/webkul/accounts/src/Filament/Resources/RefundResource.php)
- [plugins/webkul/accounts/src/Filament/Resources/RefundResource/Pages/CreateRefund.php](plugins/webkul/accounts/src/Filament/Resources/RefundResource/Pages/CreateRefund.php)
- [plugins/webkul/accounts/src/Filament/Resources/RefundResource/Pages/EditRefund.php](plugins/webkul/accounts/src/Filament/Resources/RefundResource/Pages/EditRefund.php)
- [plugins/webkul/accounts/src/Filament/Resources/RefundResource/Pages/ListRefunds.php](plugins/webkul/accounts/src/Filament/Resources/RefundResource/Pages/ListRefunds.php)
- [plugins/webkul/accounts/src/Filament/Resources/RefundResource/Pages/ViewRefund.php](plugins/webkul/accounts/src/Filament/Resources/RefundResource/Pages/ViewRefund.php)
- [plugins/webkul/inventories/resources/views/filament/clusters/operations/actions/print-delivery-slip.blade.php](plugins/webkul/inventories/resources/views/filament/clusters/operations/actions/print-delivery-slip.blade.php)
- [plugins/webkul/inventories/resources/views/filament/clusters/operations/actions/print-picking-operations.blade.php](plugins/webkul/inventories/resources/views/filament/clusters/operations/actions/print-picking-operations.blade.php)
- [plugins/webkul/inventories/resources/views/filament/clusters/products/packages/actions/print-with-content.blade.php](plugins/webkul/inventories/resources/views/filament/clusters/products/packages/actions/print-with-content.blade.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/OperationResource.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/OperationResource.php)
- [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/BillResource/Pages/EditBill.php](plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/BillResource/Pages/EditBill.php)
- [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/BillResource/Pages/ListBills.php](plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/BillResource/Pages/ListBills.php)
- [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/BillResource/Pages/ViewBill.php](plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/BillResource/Pages/ViewBill.php)
- [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/RefundResource/Pages/ViewRefund.php](plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/RefundResource/Pages/ViewRefund.php)
- [plugins/webkul/manufacturing/resources/views/filament/clusters/operations/actions/print/print-mo.blade.php](plugins/webkul/manufacturing/resources/views/filament/clusters/operations/actions/print/print-mo.blade.php)
- [plugins/webkul/purchases/resources/views/filament/admin/clusters/orders/orders/actions/print-purchase-order.blade.php](plugins/webkul/purchases/resources/views/filament/admin/clusters/orders/orders/actions/print-purchase-order.blade.php)
- [plugins/webkul/purchases/resources/views/filament/admin/clusters/orders/orders/actions/print-quotation.blade.php](plugins/webkul/purchases/resources/views/filament/admin/clusters/orders/orders/actions/print-quotation.blade.php)
- [plugins/webkul/purchases/resources/views/filament/admin/clusters/orders/purchase-agreements/print.blade.php](plugins/webkul/purchases/resources/views/filament/admin/clusters/orders/purchase-agreements/print.blade.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource/Pages/CreatePurchaseAgreement.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource/Pages/CreatePurchaseAgreement.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource/Pages/EditPurchaseAgreement.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource/Pages/EditPurchaseAgreement.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource/Pages/ViewPurchaseAgreement.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource/Pages/ViewPurchaseAgreement.php)
- [plugins/webkul/purchases/src/Models/RequisitionLine.php](plugins/webkul/purchases/src/Models/RequisitionLine.php)
- [plugins/webkul/sales/resources/views/sales/quotation.blade.php](plugins/webkul/sales/resources/views/sales/quotation.blade.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource.php)

</details>



## Purpose and Scope

This document details the customer invoice management system within the accounting subsystem. It covers the lifecycle of customer invoices (type `OUT_INVOICE`), from draft creation through posting, payment, and credit note generation. For vendor bill management, see [Bill Management](#3.2). For credit note workflows, see [Credit Notes and Refunds](#3.3). For payment processing mechanics, see [Payment Processing](#3.4).

The invoice system uses the `Invoice` model [plugins/webkul/accounts/src/Models/Invoice.php]() and `AccountMove` base model [plugins/webkul/accounts/src/Models/Move.php:25-411]() differentiated by `move_type` enum values. Customer invoices flow from sales orders (see [Sales Order Lifecycle](#4.2)) and maintain referential integrity through related sales links.

Sources: [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource.php:1-98](), [plugins/webkul/accounts/src/Models/Invoice.php:1-17]()

---

## Core Data Model

### Invoice and AccountMove Model

Customer invoices are managed via `InvoiceResource` [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource.php:26-98]() wrapping the `Invoice` model, which extends `AccountMove`. The structure includes document tracking, partner references, dates, payment terms, and calculated amounts.

**Sequence Prefix Generation:** [plugins/webkul/accounts/src/Models/Move.php:384-410]()

Sources: [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource.php:26-98](), [plugins/webkul/accounts/src/Models/Move.php:384-410]()

### State Enums

Title: "Invoice State and Payment State Enums"
```mermaid
graph TD
    subgraph MoveState["MoveState Enum"]
        DRAFT["DRAFT<br/>(Editable)"]
        POSTED["POSTED<br/>(Locked)"]
        CANCEL["CANCEL<br/>(Void)"]
    end
    
    subgraph PaymentState["PaymentState Enum"]
        NOT_PAID["NOT_PAID"]
        IN_PAYMENT["IN_PAYMENT"]
        PARTIAL["PARTIAL"]
        PAID["PAID"]
        REVERSED["REVERSED"]
        BLOCKED["BLOCKED"]
    end
```
Sources: [plugins/webkul/accounts/src/Models/Move.php:143-148](), [plugins/webkul/accounts/src/Enums/PaymentState.php:1-76]()

---

## Invoice Lifecycle State Machine

Title: "Invoice Lifecycle State Machine"
```mermaid
stateDiagram-v2
    [*] --> DRAFT: Create Invoice<br/>CreateInvoice::mount
    
    DRAFT --> POSTED: Confirm<br/>ConfirmAction::action<br/>Account::confirm
    DRAFT --> CANCEL: Cancel<br/>CancelAction::action<br/>Account::cancel
    
    POSTED --> DRAFT: Reset to Draft<br/>ResetToDraftAction::action<br/>Account::resetToDraft
    POSTED --> PAID: Register Payment<br/>PayAction::action<br/>createPayment + createMove
    POSTED --> CREDIT_NOTE: Generate Credit Note<br/>ReverseAction::action<br/>createMove with OUT_REFUND
    
    CANCEL --> DRAFT: Reset to Draft<br/>ResetToDraftAction::action
    
    PAID --> [*]
    CREDIT_NOTE --> [*]
```

### State Transition Rules

| From | To | Trigger | Code Reference |
|------|-----|---------|----------------|
| null | DRAFT | User creates invoice | [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Pages/CreateInvoice.php:47-60]() |
| DRAFT | POSTED | User confirms via ConfirmAction | [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Actions/ConfirmAction.php:1-59]() |
| DRAFT | CANCEL | User cancels via CancelAction | [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Actions/CancelAction.php:1-38]() |
| POSTED | PAID | User registers payment via PayAction | [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Actions/PayAction.php:86-103]() |
| POSTED | DRAFT | User resets via ResetToDraftAction | [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Actions/ResetToDraftAction.php:1-40]() |

Sources: [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Pages/CreateInvoice.php:1-73](), [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Pages/EditInvoice.php:21-81]()

---

## Form Schema and UI Components

### InvoiceResource Form Structure

Title: "Invoice Form Architecture"
```mermaid
graph TB
    Form["InvoiceForm::configure"]
    
    Form --> GeneralSection["Section: General"]
    Form --> Tabs["Tabs: Lines, Info, Terms"]
    
    GeneralSection --> PartnerSelect["Select: partner_id"]
    GeneralSection --> InvoiceDate["DatePicker: invoice_date"]
    GeneralSection --> DueDate["DueDate / Payment Terms"]
    
    Tabs --> InvoiceLinesTab["Tab: Invoice Lines"]
    Tabs --> OtherInfoTab["Tab: Other Information"]
    Tabs --> TermsTab["Tab: Terms & Conditions"]
    
    InvoiceLinesTab --> ProductRepeater["InvoiceForm::getProductRepeater"]
    InvoiceLinesTab --> LivewireSummary["Livewire: InvoiceSummary"]
```

Sources: [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource.php:49-52](), [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Pages/EditInvoice.php:21-81]()

---

## Product Line Items Management

### Repeater Component Structure

Invoice lines are managed using the custom `Repeater` component exposed via `InvoiceResource::getProductRepeater()` [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource.php:74-77]().

Title: "Invoice Line Item Flow"
```mermaid
graph LR
    Repeater["Repeater: products"]
    Repeater --> ProductSelect["Select: product_id"]
    Repeater --> QuantityInput["TextInput: quantity"]
    Repeater --> PriceInput["TextInput: price_unit"]
    Repeater --> Subtotal["Hidden: price_subtotal"]
```

Sources: [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource.php:74-77]()

---

## Invoice Actions

### Action Component Mapping

Title: "Invoice Header Actions Mapping"
```mermaid
graph TD
    EditInvoice["EditInvoice Page<br/>getHeaderActions"]
    
    EditInvoice --> ChatterAction["ChatterAction"]
    EditInvoice --> PrintAndSendAction["PrintAndSendAction"]
    EditInvoice --> PreviewAction["PreviewAction"]
    EditInvoice --> PayAction["PayAction"]
    EditInvoice --> ConfirmAction["ConfirmAction"]
    EditInvoice --> CancelAction["CancelAction"]
    EditInvoice --> SetAsCheckedAction["SetAsCheckedAction"]
    EditInvoice --> ReverseAction["ReverseAction"]
    EditInvoice --> ResetToDraftAction["ResetToDraftAction"]
    EditInvoice --> DeleteAction["DeleteAction"]
```

Sources: [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Pages/EditInvoice.php:50-81]()

---

## Payment Processing Workflow

### PayAction Double-Entry Flow

Title: "Payment Processing Sequence"
```mermaid
sequenceDiagram
    participant User
    participant PayAction
    participant Payment
    participant AccountMove
    
    User->>PayAction: Submit payment modal
    PayAction->>Payment: createPayment()
    PayAction->>AccountMove: createMove() (ENTRY type)
    PayAction->>AccountMove: Update payment_state = PAID
```

Sources: [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Pages/EditInvoice.php:61]()

---

## Credit Note Generation

### ReverseAction Flow

Credit notes reverse customer invoices by creating an `OUT_REFUND` type move through `ReverseAction` configured in `EditInvoice` [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Pages/EditInvoice.php:66-70]().

Sources: [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Pages/EditInvoice.php:66-70]()

---

## PDF Generation and Email

### Preview Template

The invoice preview template renders via `PreviewAction` using views located at `plugins/webkul/accounts/resources/views/invoice/actions/preview/index.blade.php` [plugins/webkul/accounts/resources/views/invoice/actions/preview/index.blade.php:1-226]().

Sources: [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Pages/EditInvoice.php:57-60](), [plugins/webkul/accounts/resources/views/invoice/actions/preview/index.blade.php:1-226]()

---

## Validation and Business Rules

All record saves trigger recalculations and state validations in `EditInvoice::afterSave()` [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Pages/EditInvoice.php:83-88]():

```php
protected function afterSave(): void
{
    AccountFacade::computeAccountMove($this->getRecord());

    $this->refreshRecordState();
}
```

Sources: [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Pages/EditInvoice.php:83-88]()

---

## Integration Points

Invoices link to sales orders and customer partner entities, ensuring multi-company data isolation via company scopes.

Sources: [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource.php:26-98]()

---

# Page: Bill Management

# Bill Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/accounting/src/Filament/Clusters/Customers/Resources/InvoiceResource.php](plugins/webkul/accounting/src/Filament/Clusters/Customers/Resources/InvoiceResource.php)
- [plugins/webkul/accounting/src/Filament/Clusters/Vendors/Resources/BillResource.php](plugins/webkul/accounting/src/Filament/Clusters/Vendors/Resources/BillResource.php)
- [plugins/webkul/accounting/src/Filament/Clusters/Vendors/Resources/RefundResource.php](plugins/webkul/accounting/src/Filament/Clusters/Vendors/Resources/RefundResource.php)
- [plugins/webkul/accounts/resources/lang/ar/filament/resources/bill.php](plugins/webkul/accounts/resources/lang/ar/filament/resources/bill.php)
- [plugins/webkul/accounts/resources/lang/en/filament/resources/bill.php](plugins/webkul/accounts/resources/lang/en/filament/resources/bill.php)
- [plugins/webkul/accounts/resources/lang/en/filament/resources/invoice.php](plugins/webkul/accounts/resources/lang/en/filament/resources/invoice.php)
- [plugins/webkul/accounts/resources/lang/es/filament/resources/bill.php](plugins/webkul/accounts/resources/lang/es/filament/resources/bill.php)
- [plugins/webkul/accounts/resources/lang/fr/filament/resources/bill.php](plugins/webkul/accounts/resources/lang/fr/filament/resources/bill.php)
- [plugins/webkul/accounts/resources/lang/pt_BR/filament/resources/bill.php](plugins/webkul/accounts/resources/lang/pt_BR/filament/resources/bill.php)
- [plugins/webkul/accounts/src/Filament/Resources/BillResource/Tables/BillsTable.php](plugins/webkul/accounts/src/Filament/Resources/BillResource/Tables/BillsTable.php)
- [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Tables/InvoicesTable.php](plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Tables/InvoicesTable.php)
- [plugins/webkul/accounts/src/Filament/Resources/PartnerResource/Pages/ManageBankAccounts.php](plugins/webkul/accounts/src/Filament/Resources/PartnerResource/Pages/ManageBankAccounts.php)
- [plugins/webkul/accounts/tests/Feature/Filament/PartnerInvoicesTabTest.php](plugins/webkul/accounts/tests/Feature/Filament/PartnerInvoicesTabTest.php)
- [plugins/webkul/invoices/src/Filament/Clusters/Customers/Resources/InvoiceResource.php](plugins/webkul/invoices/src/Filament/Clusters/Customers/Resources/InvoiceResource.php)
- [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/BillResource.php](plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/BillResource.php)
- [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/RefundResource.php](plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/RefundResource.php)
- [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/RefundResource/Pages/ListRefunds.php](plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/RefundResource/Pages/ListRefunds.php)
- [plugins/webkul/partners/src/Filament/Resources/PartnerResource/Pages/ManageAddresses.php](plugins/webkul/partners/src/Filament/Resources/PartnerResource/Pages/ManageAddresses.php)
- [plugins/webkul/partners/src/Filament/Resources/PartnerResource/Pages/ManageContacts.php](plugins/webkul/partners/src/Filament/Resources/PartnerResource/Pages/ManageContacts.php)
- [plugins/webkul/partners/src/Filament/Resources/PartnerResource/RelationManagers/AddressesRelationManager.php](plugins/webkul/partners/src/Filament/Resources/PartnerResource/RelationManagers/AddressesRelationManager.php)
- [plugins/webkul/partners/src/Filament/Resources/PartnerResource/RelationManagers/ContactsRelationManager.php](plugins/webkul/partners/src/Filament/Resources/PartnerResource/RelationManagers/ContactsRelationManager.php)

</details>



## Purpose and Scope

This document describes the vendor bill management system in AureusERP. Bills (vendor invoices) represent amounts owed to suppliers and are implemented as `AccountMove` records with `move_type = IN_INVOICE`. The system handles bill creation, approval, payment tracking, and vendor refund generation across the core accounting framework and the specialized `invoices` and `accounting` plugin vendor clusters.

For customer-facing invoicing, see [Invoice Management](#3.1). For credit notes and refunds, see [Credit Notes and Refunds](#3.3). For payment processing, see [Payment Processing](#3.4).

---

## Data Model and Move Types

Bills share the underlying `AccountMove` data model with customer invoices but are distinguished by the `move_type` field. Vendor bills use `IN_INVOICE`, whereas vendor refunds use `IN_REFUND`.

```mermaid
erDiagram
    ACCOUNT_MOVE ||--o{ MOVE_LINE : "has lines"
    ACCOUNT_MOVE }o--|| PARTNER : "vendor"
    ACCOUNT_MOVE }o--|| COMPANY : "company context"
    ACCOUNT_MOVE }o--|| CURRENCY : "currency"
    ACCOUNT_MOVE }o--o| ACCOUNT_MOVE : "reversed_entry"
    ACCOUNT_MOVE }o--o| PAYMENT_TERM : "invoicePaymentTerm"
    ACCOUNT_MOVE }o--o| BANK_ACCOUNT : "partnerBank"
    
    MOVE_LINE }o--|| PRODUCT : "product"
    MOVE_LINE }o--|| UOM : "uom"
    MOVE_LINE }o--o{ TAX : "taxes"
    
    REFUND ||--o| BILL : "extends"
```

Title: "Vendor Bill Data Model Relationships"
Sources: [plugins/webkul/accounts/src/Filament/Resources/BillResource/Tables/BillsTable.php:25-30](), [plugins/webkul/accounts/tests/Feature/Filament/PartnerInvoicesTabTest.php:61-74]()

---

## Invoices Plugin Vendor Cluster

The plugin architecture organizes vendor operations into distinct Filament clusters. Specifically, the `invoices` plugin and `accounting` plugin provide dedicated vendor clusters (`Webkul\Invoice\Filament\Clusters\Vendors`) housing `BillResource` and `RefundResource`.

```mermaid
graph TB
    subgraph "Invoices Plugin Vendor Cluster"
        VendorCluster["Webkul\Invoice\Filament\Clusters\Vendors"]
        InvoiceBillResource["Webkul\Invoice\Filament\Clusters\Vendors\Resources\BillResource"]
        InvoiceRefundResource["Webkul\Invoice\Filament\Clusters\Vendors\Resources\RefundResource"]
        InvoiceSummaryWidget["Webkul\Invoice\Livewire\InvoiceSummary"]
    end

    subgraph "Base Account Package"
        BaseBillRes["Webkul\Account\Filament\Resources\BillResource"]
        BaseRefundRes["Webkul\Account\Filament\Resources\RefundResource"]
    end

    InvoiceBillResource --> BaseBillRes
    InvoiceRefundResource --> BaseRefundRes
    InvoiceBillResource --> InvoiceSummaryWidget
    VendorCluster --> InvoiceBillResource
    VendorCluster --> InvoiceRefundResource
```

Title: "Vendor Cluster Architecture"
Sources: [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/BillResource.php:19-56](), [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/RefundResource.php:16-46]()

---

## Bill Resource and Table Implementation

The underlying table structure for vendor bills is configured via `BillsTable`, which supports reorderable columns, custom summarizers, state badges, and due date computations.

```mermaid
graph LR
    TableClass["Webkul\Account\Filament\Resources\BillResource\Tables\BillsTable"] --> NameCol["TextColumn: name<br/>Number / Searchable"]
    TableClass --> StateCol["TextColumn: state<br/>Badge Column"]
    TableClass --> VendorCol["TextColumn: invoice_partner_display_name<br/>Vendor Name"]
    TableClass --> DueDateCol["TextColumn: invoice_date_due<br/>Conditional Color/Diff"]
    TableClass --> TotalCol["TextColumn: amount_total_in_currency_signed<br/>Sum Summarizer"]
    TableClass --> PaymentStateCol["TextColumn: payment_state<br/>Badge & Icon"]
```

Title: "Bills Table Column Pipeline"
Sources: [plugins/webkul/accounts/src/Filament/Resources/BillResource/Tables/BillsTable.php:33-146]()

---

## Bill-Specific Actions and Product Repeaters

Within the vendor cluster resources (such as `Webkul\Invoice\Filament\Clusters\Vendors\Resources\BillResource`), product repeaters are enriched with extra item actions like direct product navigation.

```mermaid
sequenceDiagram
    participant User
    participant Repeater["Product Repeater"]
    participant Action["openProduct Action"]
    participant ProductRes["ProductResource"]

    User->>Repeater: Click extra item action
    Repeater->>Action: Execute openProduct
    Action->>Action: Get product_id from item state
    Action->>ProductRes: Generate edit URL for record
    ProductRes-->>User: Open product in new tab
```

Title: "Product Repeater Action Flow"
Sources: [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/BillResource.php:67-84]()

---

## Preset Table Views for Refunds

The `ListRefunds` page inside the vendor cluster configures specific preset table views filtering by `MoveType::IN_REFUND`.

```mermaid
graph TB
    ListRefundsPage["Webkul\Invoice\Filament\Clusters\Vendors\Resources\RefundResource\Pages\ListRefunds"] --> PresetViews["getPresetTableViews()"]
    PresetViews --> RefundPreset["'in_refund' PresetView<br/>move_type = IN_REFUND"]
    PresetViews --> ParentViews["Parent Preset Views<br/>(excluding invoice/in_refund)"]
```

Title: "Refund List Preset Views"
Sources: [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/RefundResource/Pages/ListRefunds.php:13-32]()

---

## Summary of Key Classes

| Class Path | Role / Purpose |
|------------|----------------|
| `Webkul\Account\Filament\Resources\BillResource\Tables\BillsTable` | Core table configuration for vendor bills, summarizers, and due date formatting. |
| `Webkul\Invoice\Filament\Clusters\Vendors\Resources\BillResource` | Vendor cluster bill resource with custom product repeater actions. |
| `Webkul\Invoice\Filament\Clusters\Vendors\Resources\RefundResource` | Vendor cluster refund resource handling `IN_REFUND` records. |
| `Webkul\Invoice\Filament\Clusters\Vendors\Resources\RefundResource\Pages\ListRefunds` | List page implementing `HasTableViews` and `in_refund` preset views. |

Sources: [plugins/webkul/accounts/src/Filament/Resources/BillResource/Tables/BillsTable.php:33-36](), [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/BillResource.php:19-84](), [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/RefundResource.php:16-67](), [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/RefundResource/Pages/ListRefunds.php:13-32]()

---

# Page: Credit Notes and Refunds

# Credit Notes and Refunds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/accounts/resources/lang/ar/account-manager.php](plugins/webkul/accounts/resources/lang/ar/account-manager.php)
- [plugins/webkul/accounts/resources/lang/en/account-manager.php](plugins/webkul/accounts/resources/lang/en/account-manager.php)
- [plugins/webkul/accounts/resources/lang/es/account-manager.php](plugins/webkul/accounts/resources/lang/es/account-manager.php)
- [plugins/webkul/accounts/resources/lang/fr/account-manager.php](plugins/webkul/accounts/resources/lang/fr/account-manager.php)
- [plugins/webkul/accounts/resources/lang/pt_BR/account-manager.php](plugins/webkul/accounts/resources/lang/pt_BR/account-manager.php)
- [plugins/webkul/accounts/src/Filament/Resources/BillResource.php](plugins/webkul/accounts/src/Filament/Resources/BillResource.php)
- [plugins/webkul/accounts/src/Filament/Resources/BillResource/Pages/CreateBill.php](plugins/webkul/accounts/src/Filament/Resources/BillResource/Pages/CreateBill.php)
- [plugins/webkul/accounts/src/Filament/Resources/BillResource/Pages/EditBill.php](plugins/webkul/accounts/src/Filament/Resources/BillResource/Pages/EditBill.php)
- [plugins/webkul/accounts/src/Filament/Resources/BillResource/Pages/ListBills.php](plugins/webkul/accounts/src/Filament/Resources/BillResource/Pages/ListBills.php)
- [plugins/webkul/accounts/src/Filament/Resources/BillResource/Pages/ViewBill.php](plugins/webkul/accounts/src/Filament/Resources/BillResource/Pages/ViewBill.php)
- [plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource.php](plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource.php)
- [plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource/Pages/CreateCreditNote.php](plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource/Pages/CreateCreditNote.php)
- [plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource/Pages/EditCreditNote.php](plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource/Pages/EditCreditNote.php)
- [plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource/Pages/ListCreditNotes.php](plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource/Pages/ListCreditNotes.php)
- [plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource/Pages/ViewCreditNote.php](plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource/Pages/ViewCreditNote.php)
- [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource.php](plugins/webkul/accounts/src/Filament/Resources/InvoiceResource.php)
- [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Pages/CreateInvoice.php](plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Pages/CreateInvoice.php)
- [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Pages/EditInvoice.php](plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Pages/EditInvoice.php)
- [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Pages/ViewInvoice.php](plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Pages/ViewInvoice.php)
- [plugins/webkul/accounts/src/Filament/Resources/RefundResource.php](plugins/webkul/accounts/src/Filament/Resources/RefundResource.php)
- [plugins/webkul/accounts/src/Filament/Resources/RefundResource/Pages/CreateRefund.php](plugins/webkul/accounts/src/Filament/Resources/RefundResource/Pages/CreateRefund.php)
- [plugins/webkul/accounts/src/Filament/Resources/RefundResource/Pages/EditRefund.php](plugins/webkul/accounts/src/Filament/Resources/RefundResource/Pages/EditRefund.php)
- [plugins/webkul/accounts/src/Filament/Resources/RefundResource/Pages/ListRefunds.php](plugins/webkul/accounts/src/Filament/Resources/RefundResource/Pages/ListRefunds.php)
- [plugins/webkul/accounts/src/Filament/Resources/RefundResource/Pages/ViewRefund.php](plugins/webkul/accounts/src/Filament/Resources/RefundResource/Pages/ViewRefund.php)
- [plugins/webkul/accounts/src/Services/DynamicLineSynchronizer.php](plugins/webkul/accounts/src/Services/DynamicLineSynchronizer.php)
- [plugins/webkul/accounts/src/Services/MoveWorkflow.php](plugins/webkul/accounts/src/Services/MoveWorkflow.php)
- [plugins/webkul/accounts/tests/Feature/Workflows/MoveReversalTest.php](plugins/webkul/accounts/tests/Feature/Workflows/MoveReversalTest.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/OperationResource.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/OperationResource.php)
- [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/BillResource/Pages/EditBill.php](plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/BillResource/Pages/EditBill.php)
- [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/BillResource/Pages/ListBills.php](plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/BillResource/Pages/ListBills.php)
- [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/BillResource/Pages/ViewBill.php](plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/BillResource/Pages/ViewBill.php)
- [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/RefundResource/Pages/ViewRefund.php](plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/RefundResource/Pages/ViewRefund.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource/Pages/CreatePurchaseAgreement.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource/Pages/CreatePurchaseAgreement.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource/Pages/EditPurchaseAgreement.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource/Pages/EditPurchaseAgreement.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource/Pages/ViewPurchaseAgreement.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource/Pages/ViewPurchaseAgreement.php)
- [plugins/webkul/purchases/src/Models/RequisitionLine.php](plugins/webkul/purchases/src/Models/RequisitionLine.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource.php)

</details>



## Purpose and Scope

This document provides a comprehensive technical overview of the Credit Notes and Refunds subsystem within the AureusERP accounting module. It covers the architectural design of the `MoveReversal` system, the underlying `MoveType` enums (`OUT_REFUND` and `IN_REFUND`), orchestration via `MoveWorkflow::reverse()`, and the operational refund workflow from document creation to reconciliation and posting.

Sources:
- [plugins/webkul/accounts/src/Services/MoveWorkflow.php:119-187]()
- [plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource.php:15-38]()
- [plugins/webkul/accounts/src/Filament/Resources/RefundResource.php:14-39]()

---

## Overview of `OUT_REFUND` and `IN_REFUND` Types

In AureusERP's accounting subsystem, credit notes and refunds are modeled as specialized journal entries (`Move` entities) discriminated by the `MoveType` enumeration.

- **`OUT_REFUND`**: Represents customer credit notes or outbound refunds. It reverses or reduces customer invoices (`OUT_INVOICE`). Managed by `CreditNoteResource`.
- **`IN_REFUND`**: Represents vendor refunds or inbound supplier credit notes. It reverses or reduces vendor bills (`IN_INVOICE`). Managed by `RefundResource`.

```mermaid
graph TD
    subgraph "Natural Language & Business Domains"
        CN["Customer Credit Note"]
        VR["Vendor Refund"]
    end

    subgraph "Code Entity Space"
        OR["Webkul\Account\Enums\MoveType::OUT_REFUND"]
        IR["Webkul\Account\Enums\MoveType::IN_REFUND"]
        CR["Webkul\Account\Filament\Resources\CreditNoteResource"]
        RR["Webkul\Account\Filament\Resources\RefundResource"]
        CM["Webkul\Account\Models\CreditNote"]
        RM["Webkul\Account\Models\Refund"]
    end

    CN -->|Maps To| OR
    VR -->|Maps To| IR
    OR --> CR
    IR --> RR
    CR --> CM
    RR --> RM
```

Sources:
- [plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource.php:15-38]()
- [plugins/webkul/accounts/src/Filament/Resources/RefundResource.php:14-39]()

---

## The `MoveReversal` System and `MoveWorkflow` Reversal Services

The reversal of posted journal entries, invoices, and bills is orchestrated by `MoveWorkflow::reverse()` in `plugins/webkul/accounts/src/Services/MoveWorkflow.php`. When a user invokes a reversal action from a Filament resource page (such as `EditInvoice` or `EditBill`), the system dispatches collection operations to replicate the original move and invert necessary balance elements.

### Key Methods in `MoveWorkflow`

| Method | Signature | Role |
|-------|-----------|------|
| `reverse()` | `reverse(Collection $moves, array $defaultValuesPerMove = [], bool $cancel = false): Collection` | Unreconciles existing partial matches if cancelling, iterates over collection to build reversals via `buildReversal()`, and inverts balance attributes for non-standard entry types. |
| `buildReversal()` | `buildReversal(AccountMove $move, array $defaultValues): AccountMove` | Replicates the base `AccountMove`, sets `move_type` using the type reverse mapping, links `reversed_entry_id`, resets state to `DRAFT`, and replicates child `MoveLine` entities along with tax relations. |

```mermaid
sequenceDiagram
    participant UI as EditInvoice/EditBill Page
    participant MW as Webkul\Account\Services\MoveWorkflow
    participant MC as Webkul\Account\Services\MoveCalculator
    participant DB as Eloquent Database

    UI->>MW: reverse(Collection $moves, $defaultValues, $cancel)
    alt Cancel Mode
        MW->>DB: Delete matched debits/credits
    end
    loop For each Move
        MW->>MW: buildReversal(AccountMove $move, $defaultValues)
        MW->>DB: Replicate Move & MoveLines
        MW->>MC: recompute($reversal)
        MC-->>MW: Return computed reversal
    end
    MW-->>UI: Return Collection of reversals
```

Sources:
- [plugins/webkul/accounts/src/Services/MoveWorkflow.php:119-187]()
- [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Pages/EditInvoice.php:66-70]()
- [plugins/webkul/accounts/src/Filament/Resources/BillResource/Pages/EditBill.php:64-68]()

---

## Refund and Credit Note Workflow

The lifecycle of credit notes and refunds transitions through distinct operational phases controlled by Filament resource pages, actions, and background state calculators.

### State Transitions and Data Flow

1. **Draft Creation**: Records are created via `CreateCreditNote` or `CreateRefund`, initializing default journal configurations and computing initial line balances via `AccountFacade::computeAccountMove()`.
2. **Editing and Recalculation**: Modifications to line items trigger `afterSave()` hooks which call `AccountFacade::computeAccountMove($this->getRecord())`.
3. **Posting and Reconciliation**: When confirmed/posted via `MoveWorkflow::post()`, if a `reversed_entry_id` is present and posted, `reconcileAgainstReversedEntry()` automatically reconciles the credit note or refund against the original source document.

```mermaid
stateDiagram-v2
    [*] --> DRAFT: CreateRecord / Mount
    DRAFT --> POSTED: MoveWorkflow::post()
    DRAFT --> CANCEL: MoveWorkflow::cancel()
    POSTED --> DRAFT: MoveWorkflow::resetToDraft()
    POSTED --> [*]: Reconciled / Completed
    CANCEL --> [*]
```

Sources:
- [plugins/webkul/accounts/src/Services/MoveWorkflow.php:29-117]()
- [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Pages/EditInvoice.php:50-81]()
- [plugins/webkul/accounts/src/Filament/Resources/BillResource/Pages/EditBill.php:50-79]()

---

## Technical Implementation Details

### Resource Query Scoping

Both `CreditNoteResource` and `RefundResource` extend parent invoice and bill resources, applying global query constraints to filter records by their specific `MoveType`.

```mermaid
graph TD
    subgraph "Class Architecture & Scopes"
        IR["Webkul\Account\Filament\Resources\InvoiceResource"] -->|Extends| CR["Webkul\Account\Filament\Resources\CreditNoteResource"]
        BR["Webkul\Account\Filament\Resources\BillResource"] -->|Extends| RR["Webkul\Account\Filament\Resources\RefundResource"]
        
        CR -->|getEloquentQuery()| CQ["where('move_type', MoveType::OUT_REFUND)"]
        RR -->|getEloquentQuery()| RQ["where('move_type', MoveType::IN_REFUND)"]
    end
```

Sources:
- [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource.php:89-98]()
- [plugins/webkul/accounts/src/Filament/Resources/BillResource.php:89-98]()
- [plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource.php:31-37]()
- [plugins/webkul/accounts/src/Filament/Resources/RefundResource.php:32-38]()

### Summary of Key Code Classes and Services

| Component | Namespace / Path | Responsibility |
|-----------|------------------|----------------|
| `MoveWorkflow` | `Webkul\Account\Services\MoveWorkflow` | Executes core transaction verbs: `cancel()`, `post()`, `markChecked()`, `resetToDraft()`, `reverse()`, and `buildReversal()`. |
| `CreditNoteResource` | `Webkul\Account\Filament\Resources\CreditNoteResource` | Filament resource providing CRUD views (`ListCreditNotes`, `CreateCreditNote`, `EditCreditNote`, `ViewCreditNote`) for `OUT_REFUND` moves. |
| `RefundResource` | `Webkul\Account\Filament\Resources\RefundResource` | Filament resource providing CRUD views for `IN_REFUND` vendor refunds. |
| `EditInvoice` / `EditBill` | `Webkul\Account\Filament\Resources\InvoiceResource\Pages\EditInvoice` | Filament edit pages exposing `ReverseAction` configured with reverse resource mappings. |

Sources:
- [plugins/webkul/accounts/src/Services/MoveWorkflow.php:27-187]()
- [plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource.php:15-38]()
- [plugins/webkul/accounts/src/Filament/Resources/RefundResource.php:14-39]()
- [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Pages/EditInvoice.php:32-70]()
- [plugins/webkul/accounts/src/Filament/Resources/BillResource/Pages/EditBill.php:32-68]()

---

# Page: Payment Processing

# Payment Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/accounting/resources/lang/en/filament/clusters/accounting/resources/journal-item.php](plugins/webkul/accounting/resources/lang/en/filament/clusters/accounting/resources/journal-item.php)
- [plugins/webkul/accounting/resources/lang/en/filament/exports/journal-entry.php](plugins/webkul/accounting/resources/lang/en/filament/exports/journal-entry.php)
- [plugins/webkul/accounting/resources/lang/en/filament/exports/journal-item.php](plugins/webkul/accounting/resources/lang/en/filament/exports/journal-item.php)
- [plugins/webkul/accounting/resources/views/filament/widgets/journal-chart-widget.blade.php](plugins/webkul/accounting/resources/views/filament/widgets/journal-chart-widget.blade.php)
- [plugins/webkul/accounting/src/Filament/Clusters/Accounting/Resources/JournalItemResource.php](plugins/webkul/accounting/src/Filament/Clusters/Accounting/Resources/JournalItemResource.php)
- [plugins/webkul/accounting/src/Filament/Clusters/Accounting/Resources/JournalItemResource/Pages/ListJournalItems.php](plugins/webkul/accounting/src/Filament/Clusters/Accounting/Resources/JournalItemResource/Pages/ListJournalItems.php)
- [plugins/webkul/accounting/src/Filament/Clusters/Customers/Resources/CreditNoteResource.php](plugins/webkul/accounting/src/Filament/Clusters/Customers/Resources/CreditNoteResource.php)
- [plugins/webkul/accounting/src/Filament/Clusters/Vendors/Resources/PaymentResource.php](plugins/webkul/accounting/src/Filament/Clusters/Vendors/Resources/PaymentResource.php)
- [plugins/webkul/accounting/src/Filament/Widgets/JournalChartWidget.php](plugins/webkul/accounting/src/Filament/Widgets/JournalChartWidget.php)
- [plugins/webkul/accounts/database/migrations/2026_07_21_120000_null_company_on_payment_terms.php](plugins/webkul/accounts/database/migrations/2026_07_21_120000_null_company_on_payment_terms.php)
- [plugins/webkul/accounts/resources/lang/ar/filament/resources/payment-term.php](plugins/webkul/accounts/resources/lang/ar/filament/resources/payment-term.php)
- [plugins/webkul/accounts/resources/lang/en/filament/resources/payment-term.php](plugins/webkul/accounts/resources/lang/en/filament/resources/payment-term.php)
- [plugins/webkul/accounts/resources/lang/en/filament/resources/payment-term/pages/create-payment-term.php](plugins/webkul/accounts/resources/lang/en/filament/resources/payment-term/pages/create-payment-term.php)
- [plugins/webkul/accounts/resources/lang/en/filament/resources/payment-term/pages/edit-payment-term.php](plugins/webkul/accounts/resources/lang/en/filament/resources/payment-term/pages/edit-payment-term.php)
- [plugins/webkul/accounts/resources/lang/en/filament/resources/payment.php](plugins/webkul/accounts/resources/lang/en/filament/resources/payment.php)
- [plugins/webkul/accounts/resources/lang/es/filament/resources/payment-term.php](plugins/webkul/accounts/resources/lang/es/filament/resources/payment-term.php)
- [plugins/webkul/accounts/src/AccountManager.php](plugins/webkul/accounts/src/AccountManager.php)
- [plugins/webkul/accounts/src/AccountServiceProvider.php](plugins/webkul/accounts/src/AccountServiceProvider.php)
- [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Actions/PayAction.php](plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Actions/PayAction.php)
- [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Pages/ListInvoices.php](plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Pages/ListInvoices.php)
- [plugins/webkul/accounts/src/Filament/Resources/JournalResource.php](plugins/webkul/accounts/src/Filament/Resources/JournalResource.php)
- [plugins/webkul/accounts/src/Filament/Resources/PaymentResource.php](plugins/webkul/accounts/src/Filament/Resources/PaymentResource.php)
- [plugins/webkul/accounts/src/Filament/Resources/PaymentResource/Schemas/PaymentInfolist.php](plugins/webkul/accounts/src/Filament/Resources/PaymentResource/Schemas/PaymentInfolist.php)
- [plugins/webkul/accounts/src/Filament/Resources/PaymentResource/Tables/PaymentsTable.php](plugins/webkul/accounts/src/Filament/Resources/PaymentResource/Tables/PaymentsTable.php)
- [plugins/webkul/accounts/src/Filament/Resources/PaymentTermResource.php](plugins/webkul/accounts/src/Filament/Resources/PaymentTermResource.php)
- [plugins/webkul/accounts/src/Filament/Resources/PaymentTermResource/Schemas/PaymentTermInfolist.php](plugins/webkul/accounts/src/Filament/Resources/PaymentTermResource/Schemas/PaymentTermInfolist.php)
- [plugins/webkul/accounts/src/Http/Requests/IncotermRequest.php](plugins/webkul/accounts/src/Http/Requests/IncotermRequest.php)
- [plugins/webkul/accounts/src/Http/Requests/PaymentDueTermRequest.php](plugins/webkul/accounts/src/Http/Requests/PaymentDueTermRequest.php)
- [plugins/webkul/accounts/src/Http/Requests/PaymentTermRequest.php](plugins/webkul/accounts/src/Http/Requests/PaymentTermRequest.php)
- [plugins/webkul/accounts/src/Models/Journal.php](plugins/webkul/accounts/src/Models/Journal.php)
- [plugins/webkul/accounts/src/Models/Move.php](plugins/webkul/accounts/src/Models/Move.php)
- [plugins/webkul/accounts/src/Models/MoveLine.php](plugins/webkul/accounts/src/Models/MoveLine.php)
- [plugins/webkul/accounts/src/Models/Payment.php](plugins/webkul/accounts/src/Models/Payment.php)
- [plugins/webkul/accounts/src/Models/PaymentRegister.php](plugins/webkul/accounts/src/Models/PaymentRegister.php)
- [plugins/webkul/accounts/src/Models/PaymentTerm.php](plugins/webkul/accounts/src/Models/PaymentTerm.php)
- [plugins/webkul/accounts/src/Models/Tax.php](plugins/webkul/accounts/src/Models/Tax.php)
- [plugins/webkul/accounts/src/TaxManager.php](plugins/webkul/accounts/src/TaxManager.php)
- [plugins/webkul/accounts/tests/Feature/API/V1/PaymentTermTest.php](plugins/webkul/accounts/tests/Feature/API/V1/PaymentTermTest.php)
- [plugins/webkul/blogs/src/Filament/Admin/Clusters/Configurations/Resources/CategoryResource/Tables/CategoriesTable.php](plugins/webkul/blogs/src/Filament/Admin/Clusters/Configurations/Resources/CategoryResource/Tables/CategoriesTable.php)
- [plugins/webkul/blogs/src/Filament/Admin/Clusters/Configurations/Resources/TagResource/Schemas/TagForm.php](plugins/webkul/blogs/src/Filament/Admin/Clusters/Configurations/Resources/TagResource/Schemas/TagForm.php)
- [plugins/webkul/blogs/src/Filament/Admin/Clusters/Configurations/Resources/TagResource/Tables/TagsTable.php](plugins/webkul/blogs/src/Filament/Admin/Clusters/Configurations/Resources/TagResource/Tables/TagsTable.php)
- [plugins/webkul/invoices/resources/lang/en/filament/clusters/customers/resources/payment.php](plugins/webkul/invoices/resources/lang/en/filament/clusters/customers/resources/payment.php)
- [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/PaymentResource.php](plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/PaymentResource.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Tables/QuotationsTable.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Tables/QuotationsTable.php)
- [plugins/webkul/support/src/Models/Currency.php](plugins/webkul/support/src/Models/Currency.php)

</details>



The Payment Processing module within AureusERP manages the entire lifecycle of financial settlements for customer invoices and vendor bills. This page details the implementation of `PayAction`, `PaymentRegister`, the `PaymentRegistrar` service, payment terms and methods, account reconciliation, and `payment_state` state machine transitions.

## Payment Processing Architecture

This diagram bridges natural language concepts to the underlying PHP classes and database models responsible for payment execution in the `accounts` plugin.

```mermaid
graph TD
    subgraph "Natural Language Space"
        InvoicePayment["Invoice Payment Action"]
        PaymentForm["Payment Registration Form"]
        PaymentRecord["Payment Transaction"]
        AccountingJournal["Journal Entry Integration"]
    end

    subgraph "Code Entity Space"
        PayAction["Webkul\\Account\\Filament\\Resources\\InvoiceResource\\Actions\\PayAction"]
        PaymentRegisterModel["Webkul\\Account\\Models\\PaymentRegister"]
        PaymentRegistrarService["Webkul\\Account\\Services\\PaymentRegistrar"]
        PaymentModel["Webkul\\Account\\Models\\Payment"]
        MoveModel["Webkul\\Account\\Models\\Move"]
        MoveLineModel["Webkul\\Account\\Models\\MoveLine"]
    end

    InvoicePayment -->|"Invoked via"| PayAction
    PaymentForm -->|"Populates"| PaymentRegisterModel
    PayAction -->|"Dispatched to"| PaymentRegistrarService
    PaymentRegistrarService -->|"Persists"| PaymentModel
    PaymentRegistrarService -->|"Creates"| MoveModel
    MoveModel -->|"Generates"| MoveLineModel
```

Sources:
- [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Actions/PayAction.php:31-105]()
- [plugins/webkul/accounts/src/Models/Payment.php:30-78]()
- [plugins/webkul/accounts/src/Models/PaymentRegister.php:22-58]()

---

## 2. `PayAction` and Payment Execution

Payments against posted invoices are triggered via `PayAction` (`[plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Actions/PayAction.php]()`), which instantiates a temporary `PaymentRegister` model instance to compute default amounts, available journals, payment method lines, and partner bank configurations.

### Data Flow during Payment Registration

```mermaid
graph TD
    Start["User Clicks Pay Action"] --> Init["Initialize PaymentRegister"]
    Init --> Compute["Compute Batches & Available Journals"]
    Compute --> Render["Render Filament Form Schema"]
    Render --> Submit["User Submits Form Data"]
    Submit --> CallManager["AccountManager::createPayments()"]
    CallManager --> Registrar["PaymentRegistrar::register()"]
    Registrar --> CreatePayment["Create Payment Model"]
    CreatePayment --> CreateMove["Create Accounting Move"]
    CreateMove --> CreateLines["Create Debit/Credit MoveLines"]
    CreateLines --> UpdateState["Update Invoice payment_state"]
```

Sources:
- [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Actions/PayAction.php:67-150]()
- [plugins/webkul/accounts/src/AccountManager.php:17-127]()

When submitted, `PayAction` invokes `AccountManager::createPayments()` (`[plugins/webkul/accounts/src/AccountManager.php:113-116]()`), which delegates execution to the `PaymentRegistrar` service. This service validates residual balances, generates balancing journal entries (`Move`), and links payment items to the source invoice moves.

Sources:
- [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Actions/PayAction.php:106-258]()
- [plugins/webkul/accounts/src/AccountManager.php:113-116]()

---

## 3. Payment Methods and Terms

Payment terms dictate maturity dates and installment breakdowns for invoices, managed through `PaymentTermResource` (`[plugins/webkul/accounts/src/Filament/Resources/PaymentTermResource.php]()`).

### Payment Terms Structure

* **`PaymentTerm`**: Defines the master payment term record (e.g., "30 Days", "Immediate Payment").
* **`PaymentDueTerm`**: Managed via `PaymentDueTermRelationManager` (`[plugins/webkul/accounts/src/Filament/Resources/PaymentTermResource.php:16-16]()`), specifying percentage distributions, days, and fixed due calculations.
* **`PaymentMethod` & `PaymentMethodLine`**: Configure available payment channels (manual, bank transfer, checks) linked to specific journals (`Journal`) and accounts (`Account`).

Sources:
- [plugins/webkul/accounts/src/Filament/Resources/PaymentTermResource.php:22-82]()
- [plugins/webkul/accounts/src/Models/Payment.php:129-138]()

---

## 4. Payment States and Transitions (`payment_state`)

The lifecycle of an invoice's payment status is governed by the `PaymentState` enum on the `Move` model (`[plugins/webkul/accounts/src/Models/Move.php:19-20]()`).

### Payment States

| State Enum | Description |
|------------|-------------|
| `NOT_PAID` | The invoice has been posted but no payments have been registered against it. |
| `PARTIAL` | Partial payment received; a residual balance remains. |
| `IN_PAYMENT` | Payment processing is underway through connected bank feeds or pending electronic clearances. |
| `PAID` | The invoice residual amount has reached zero. |
| `REVERSED` | Fully credited or reversed via credit notes (`MoveReversal`). |

### State Transition Flow

```mermaid
graph TD
    Draft["Draft"] -->|"Post Move"| NotPaid["NOT_PAID"]
    NotPaid -->|"Register Partial Payment"| Partial["PARTIAL"]
    NotPaid -->|"Register Full Payment"| Paid["PAID"]
    NotPaid -->|"Initiate Bank Payment"| InPayment["IN_PAYMENT"]
    Partial -->|"Pay Remaining Balance"| Paid
    InPayment -->|"Payment Cleared"| Paid
    Paid -->|"Create Credit Note"| Reversed["REVERSED"]
```

Sources:
- [plugins/webkul/accounts/src/Models/Move.php:19-20]()
- [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Actions/PayAction.php:97-103]()

---

## 5. Reconciliation Engine

Reconciliation matches debit and credit `MoveLine` records (`[plugins/webkul/accounts/src/Models/MoveLine.php:30-88]()`) to clear open receivables and payables.

### Reconciliation Services

* **`Reconciler` Service**: Orchestrates full and partial reconciliations.
* **`FullReconcile` Model**: Groups fully settled move lines sharing a matching number.
* **`PartialReconcile` Model**: Records partial settlements where residual amounts remain on one or more lines.

```mermaid
graph TD
    InvoiceLine["MoveLine (Receivable/Payable)"] -->|"Reconciler::reconcile()"| Checkable["Assert Reconcilable"]
    Checkable -->|"Match Debits and Credits"| BalanceCheck{{"Balance == 0?"}}
    BalanceCheck -->|Yes| FullRec["Create FullReconcile Record"]
    BalanceCheck -->|No| PartRec["Create PartialReconcile Record"]
    FullRec --> UpdateLines["Mark Lines as Reconciled"]
    PartRec --> UpdateResidual["Update amount_residual"]
```

Sources:
- [plugins/webkul/accounts/src/AccountManager.php:93-111]()
- [plugins/webkul/accounts/src/Models/MoveLine.php:180-208]()

---

## 6. Database Schema Summary

The payment subsystem interacts with the following database tables:

1. `accounts_account_payments`: Core payment records (`Payment`).
2. `accounts_payment_registers`: Temporary wizard and batch storage (`PaymentRegister`).
3. `accounts_account_moves`: Accounting journal entries and invoices (`Move`).
4. `accounts_account_move_lines`: Ledger posting lines (`MoveLine`).
5. `accounts_accounts_move_payment`: Pivot table linking payments to invoice moves.
6. `accounts_full_reconciles` & `accounts_partial_reconciles`: Reconciliation mapping tables.

Sources:
- [plugins/webkul/accounts/src/Models/Payment.php:37-37]()
- [plugins/webkul/accounts/src/Models/PaymentRegister.php:27-27]()
- [plugins/webkul/accounts/src/Models/Move.php:46-46]()
- [plugins/webkul/accounts/src/Models/MoveLine.php:36-36]()

---

# Page: Chart of Accounts, Journals and Taxes

# Chart of Accounts, Journals and Taxes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/accounting/resources/lang/ar/filament/clusters/accounting/resources/journal-entry.php](plugins/webkul/accounting/resources/lang/ar/filament/clusters/accounting/resources/journal-entry.php)
- [plugins/webkul/accounting/resources/lang/ar/filament/clusters/vendors/resources/vendor/relation-manager/bank-account-relation-manager.php](plugins/webkul/accounting/resources/lang/ar/filament/clusters/vendors/resources/vendor/relation-manager/bank-account-relation-manager.php)
- [plugins/webkul/accounting/resources/lang/en/filament/clusters/accounting/resources/journal-entry.php](plugins/webkul/accounting/resources/lang/en/filament/clusters/accounting/resources/journal-entry.php)
- [plugins/webkul/accounting/resources/lang/en/filament/clusters/vendors/resources/vendor/relation-manager/bank-account-relation-manager.php](plugins/webkul/accounting/resources/lang/en/filament/clusters/vendors/resources/vendor/relation-manager/bank-account-relation-manager.php)
- [plugins/webkul/accounting/resources/lang/es/filament/clusters/accounting/resources/journal-entry.php](plugins/webkul/accounting/resources/lang/es/filament/clusters/accounting/resources/journal-entry.php)
- [plugins/webkul/accounting/resources/lang/es/filament/clusters/vendors/resources/vendor/relation-manager/bank-account-relation-manager.php](plugins/webkul/accounting/resources/lang/es/filament/clusters/vendors/resources/vendor/relation-manager/bank-account-relation-manager.php)
- [plugins/webkul/accounting/resources/lang/fr/filament/clusters/accounting/resources/journal-entry.php](plugins/webkul/accounting/resources/lang/fr/filament/clusters/accounting/resources/journal-entry.php)
- [plugins/webkul/accounting/resources/lang/fr/filament/clusters/vendors/resources/vendor/relation-manager/bank-account-relation-manager.php](plugins/webkul/accounting/resources/lang/fr/filament/clusters/vendors/resources/vendor/relation-manager/bank-account-relation-manager.php)
- [plugins/webkul/accounting/resources/lang/pt_BR/filament/clusters/accounting/resources/journal-entry.php](plugins/webkul/accounting/resources/lang/pt_BR/filament/clusters/accounting/resources/journal-entry.php)
- [plugins/webkul/accounting/resources/lang/pt_BR/filament/clusters/vendors/resources/vendor/relation-manager/bank-account-relation-manager.php](plugins/webkul/accounting/resources/lang/pt_BR/filament/clusters/vendors/resources/vendor/relation-manager/bank-account-relation-manager.php)
- [plugins/webkul/accounting/src/Filament/Clusters/Accounting/Resources/JournalEntryResource.php](plugins/webkul/accounting/src/Filament/Clusters/Accounting/Resources/JournalEntryResource.php)
- [plugins/webkul/accounting/src/Filament/Clusters/Accounting/Resources/JournalEntryResource/Schemas/JournalEntryForm.php](plugins/webkul/accounting/src/Filament/Clusters/Accounting/Resources/JournalEntryResource/Schemas/JournalEntryForm.php)
- [plugins/webkul/accounting/src/Filament/Clusters/Accounting/Resources/JournalEntryResource/Schemas/JournalEntryInfolist.php](plugins/webkul/accounting/src/Filament/Clusters/Accounting/Resources/JournalEntryResource/Schemas/JournalEntryInfolist.php)
- [plugins/webkul/accounting/src/Filament/Clusters/Accounting/Resources/JournalEntryResource/Tables/JournalEntriesTable.php](plugins/webkul/accounting/src/Filament/Clusters/Accounting/Resources/JournalEntryResource/Tables/JournalEntriesTable.php)
- [plugins/webkul/accounting/src/Filament/Clusters/Accounting/Resources/JournalItemResource/Tables/JournalItemsTable.php](plugins/webkul/accounting/src/Filament/Clusters/Accounting/Resources/JournalItemResource/Tables/JournalItemsTable.php)
- [plugins/webkul/accounting/tests/Feature/Filament/JournalEntryFormTest.php](plugins/webkul/accounting/tests/Feature/Filament/JournalEntryFormTest.php)
- [plugins/webkul/accounts/.gitignore](plugins/webkul/accounts/.gitignore)
- [plugins/webkul/accounts/database/migrations/2026_04_17_000001_add_parent_id_to_accounts_accounts_table.php](plugins/webkul/accounts/database/migrations/2026_04_17_000001_add_parent_id_to_accounts_accounts_table.php)
- [plugins/webkul/accounts/package-lock.json](plugins/webkul/accounts/package-lock.json)
- [plugins/webkul/accounts/package.json](plugins/webkul/accounts/package.json)
- [plugins/webkul/accounts/postcss.config.js](plugins/webkul/accounts/postcss.config.js)
- [plugins/webkul/accounts/resources/css/index.css](plugins/webkul/accounts/resources/css/index.css)
- [plugins/webkul/accounts/resources/dist/accounts.css](plugins/webkul/accounts/resources/dist/accounts.css)
- [plugins/webkul/accounts/resources/lang/ar/filament/resources/account.php](plugins/webkul/accounts/resources/lang/ar/filament/resources/account.php)
- [plugins/webkul/accounts/resources/lang/ar/filament/resources/account/pages/manage-accounts.php](plugins/webkul/accounts/resources/lang/ar/filament/resources/account/pages/manage-accounts.php)
- [plugins/webkul/accounts/resources/lang/ar/filament/resources/tax.php](plugins/webkul/accounts/resources/lang/ar/filament/resources/tax.php)
- [plugins/webkul/accounts/resources/lang/ar/system.php](plugins/webkul/accounts/resources/lang/ar/system.php)
- [plugins/webkul/accounts/resources/lang/en/filament/resources/account.php](plugins/webkul/accounts/resources/lang/en/filament/resources/account.php)
- [plugins/webkul/accounts/resources/lang/en/filament/resources/account/pages/manage-accounts.php](plugins/webkul/accounts/resources/lang/en/filament/resources/account/pages/manage-accounts.php)
- [plugins/webkul/accounts/resources/lang/en/filament/resources/fiscal-position.php](plugins/webkul/accounts/resources/lang/en/filament/resources/fiscal-position.php)
- [plugins/webkul/accounts/resources/lang/en/filament/resources/journal.php](plugins/webkul/accounts/resources/lang/en/filament/resources/journal.php)
- [plugins/webkul/accounts/resources/lang/en/filament/resources/tax.php](plugins/webkul/accounts/resources/lang/en/filament/resources/tax.php)
- [plugins/webkul/accounts/resources/lang/en/filament/resources/tax/pages/edit-tax.php](plugins/webkul/accounts/resources/lang/en/filament/resources/tax/pages/edit-tax.php)
- [plugins/webkul/accounts/resources/lang/en/filament/resources/tax/pages/view-tax.php](plugins/webkul/accounts/resources/lang/en/filament/resources/tax/pages/view-tax.php)
- [plugins/webkul/accounts/resources/lang/en/system.php](plugins/webkul/accounts/resources/lang/en/system.php)
- [plugins/webkul/accounts/resources/lang/es/filament/resources/tax.php](plugins/webkul/accounts/resources/lang/es/filament/resources/tax.php)
- [plugins/webkul/accounts/resources/lang/es/system.php](plugins/webkul/accounts/resources/lang/es/system.php)
- [plugins/webkul/accounts/resources/lang/pt_BR/filament/resources/tax.php](plugins/webkul/accounts/resources/lang/pt_BR/filament/resources/tax.php)
- [plugins/webkul/accounts/resources/lang/pt_BR/system.php](plugins/webkul/accounts/resources/lang/pt_BR/system.php)
- [plugins/webkul/accounts/resources/views/filament/resources/account-resource/pages/manage-accounts.blade.php](plugins/webkul/accounts/resources/views/filament/resources/account-resource/pages/manage-accounts.blade.php)
- [plugins/webkul/accounts/src/Exceptions/InvalidTaxFormulaException.php](plugins/webkul/accounts/src/Exceptions/InvalidTaxFormulaException.php)
- [plugins/webkul/accounts/src/Filament/Resources/AccountResource.php](plugins/webkul/accounts/src/Filament/Resources/AccountResource.php)
- [plugins/webkul/accounts/src/Filament/Resources/AccountResource/Pages/ManageAccounts.php](plugins/webkul/accounts/src/Filament/Resources/AccountResource/Pages/ManageAccounts.php)
- [plugins/webkul/accounts/src/Filament/Resources/AccountTagResource/Tables/AccountTagsTable.php](plugins/webkul/accounts/src/Filament/Resources/AccountTagResource/Tables/AccountTagsTable.php)
- [plugins/webkul/accounts/src/Filament/Resources/FiscalPositionResource.php](plugins/webkul/accounts/src/Filament/Resources/FiscalPositionResource.php)
- [plugins/webkul/accounts/src/Filament/Resources/TaxResource.php](plugins/webkul/accounts/src/Filament/Resources/TaxResource.php)
- [plugins/webkul/accounts/src/Filament/Resources/TaxResource/Pages/CreateTax.php](plugins/webkul/accounts/src/Filament/Resources/TaxResource/Pages/CreateTax.php)
- [plugins/webkul/accounts/src/Filament/Resources/TaxResource/Pages/EditTax.php](plugins/webkul/accounts/src/Filament/Resources/TaxResource/Pages/EditTax.php)
- [plugins/webkul/accounts/src/Filament/Resources/TaxResource/Pages/ViewTax.php](plugins/webkul/accounts/src/Filament/Resources/TaxResource/Pages/ViewTax.php)
- [plugins/webkul/accounts/src/Filament/Resources/TaxResource/Schemas/TaxForm.php](plugins/webkul/accounts/src/Filament/Resources/TaxResource/Schemas/TaxForm.php)
- [plugins/webkul/accounts/src/Models/Account.php](plugins/webkul/accounts/src/Models/Account.php)
- [plugins/webkul/accounts/src/Services/PaymentRegistrar.php](plugins/webkul/accounts/src/Services/PaymentRegistrar.php)
- [plugins/webkul/accounts/tests/Feature/Filament/TaxFormTest.php](plugins/webkul/accounts/tests/Feature/Filament/TaxFormTest.php)
- [plugins/webkul/accounts/tests/Feature/Workflows/JournalEntryTest.php](plugins/webkul/accounts/tests/Feature/Workflows/JournalEntryTest.php)
- [plugins/webkul/chatter/resources/lang/ar/livewire/chatter-panel.php](plugins/webkul/chatter/resources/lang/ar/livewire/chatter-panel.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/LocationResource/Schemas/LocationInfolist.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/LocationResource/Schemas/LocationInfolist.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/LocationResource/Tables/LocationsTable.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/LocationResource/Tables/LocationsTable.php)
- [plugins/webkul/support/database/migrations/2025_10_10_080114_create_currency_rates_table.php](plugins/webkul/support/database/migrations/2025_10_10_080114_create_currency_rates_table.php)
- [plugins/webkul/support/resources/lang/ar/filament/resources/currency.php](plugins/webkul/support/resources/lang/ar/filament/resources/currency.php)
- [plugins/webkul/support/resources/lang/ar/filament/resources/currency/pages/edit-currency.php](plugins/webkul/support/resources/lang/ar/filament/resources/currency/pages/edit-currency.php)
- [plugins/webkul/support/resources/lang/ar/filament/resources/currency/pages/view-currency.php](plugins/webkul/support/resources/lang/ar/filament/resources/currency/pages/view-currency.php)
- [plugins/webkul/support/resources/lang/en/filament/resources/currency.php](plugins/webkul/support/resources/lang/en/filament/resources/currency.php)
- [plugins/webkul/support/resources/lang/en/filament/resources/currency/pages/create-currency.php](plugins/webkul/support/resources/lang/en/filament/resources/currency/pages/create-currency.php)
- [plugins/webkul/support/resources/lang/en/filament/resources/currency/pages/edit-currency.php](plugins/webkul/support/resources/lang/en/filament/resources/currency/pages/edit-currency.php)
- [plugins/webkul/support/resources/lang/en/filament/resources/currency/pages/list-currency.php](plugins/webkul/support/resources/lang/en/filament/resources/currency/pages/list-currency.php)
- [plugins/webkul/support/resources/lang/en/filament/resources/currency/pages/view-currency.php](plugins/webkul/support/resources/lang/en/filament/resources/currency/pages/view-currency.php)
- [plugins/webkul/support/resources/lang/es/filament/resources/currency.php](plugins/webkul/support/resources/lang/es/filament/resources/currency.php)
- [plugins/webkul/support/resources/lang/es/filament/resources/currency/pages/edit-currency.php](plugins/webkul/support/resources/lang/es/filament/resources/currency/pages/edit-currency.php)
- [plugins/webkul/support/resources/lang/es/filament/resources/currency/pages/view-currency.php](plugins/webkul/support/resources/lang/es/filament/resources/currency/pages/view-currency.php)
- [plugins/webkul/support/resources/lang/fr/filament/resources/currency.php](plugins/webkul/support/resources/lang/fr/filament/resources/currency.php)
- [plugins/webkul/support/resources/lang/fr/filament/resources/currency/pages/edit-currency.php](plugins/webkul/support/resources/lang/fr/filament/resources/currency/pages/edit-currency.php)
- [plugins/webkul/support/src/Filament/Resources/CurrencyResource.php](plugins/webkul/support/src/Filament/Resources/CurrencyResource.php)
- [plugins/webkul/support/src/Filament/Resources/CurrencyResource/Pages/CreateCurrency.php](plugins/webkul/support/src/Filament/Resources/CurrencyResource/Pages/CreateCurrency.php)
- [plugins/webkul/support/src/Filament/Resources/CurrencyResource/Pages/EditCurrency.php](plugins/webkul/support/src/Filament/Resources/CurrencyResource/Pages/EditCurrency.php)
- [plugins/webkul/support/src/Filament/Resources/CurrencyResource/Pages/ListCurrencies.php](plugins/webkul/support/src/Filament/Resources/CurrencyResource/Pages/ListCurrencies.php)
- [plugins/webkul/support/src/Filament/Resources/CurrencyResource/Pages/ViewCurrency.php](plugins/webkul/support/src/Filament/Resources/CurrencyResource/Pages/ViewCurrency.php)
- [plugins/webkul/support/src/Filament/Resources/CurrencyResource/Tables/CurrenciesTable.php](plugins/webkul/support/src/Filament/Resources/CurrencyResource/Tables/CurrenciesTable.php)
- [plugins/webkul/support/src/Models/CurrencyRate.php](plugins/webkul/support/src/Models/CurrencyRate.php)
- [public/css/accounts/accounts.css](public/css/accounts/accounts.css)

</details>



## Purpose and Scope

This section documents the foundational financial infrastructure of the AureusERP accounting subsystem. It covers the data structures, validation workflows, and Filament administration interfaces for the Chart of Accounts (`Account`), accounting journals (`Journal`), double-entry journal entries and items (`JournalEntry` / `JournalEntryResource`), tax configurations and repartition rules (`TaxResource`), fiscal positions (`FiscalPositionResource`), and multi-currency management (`CurrencyResource`).

---

## 1. Chart of Accounts and Account Management

The Chart of Accounts is anchored by the `Account` model (`plugins/webkul/accounts/src/Models/Account.php`), which provides hierarchical structuring, multi-company isolation via `BelongsToCompanies`, and custom field extensibility (`HasCustomFields`).

### Account Model Architecture

Accounts are categorized using the `AccountType` enum and support parent-child relationships to build multi-tier reporting hierarchies. 

- **Hierarchy & Traversal**: The `parent()` and `children()` relations allow recursive tree structures [plugins/webkul/accounts/src/Models/Account.php:58-66](). The `getDescendantIds()` method flattens and retrieves all recursive child IDs [plugins/webkul/accounts/src/Models/Account.php:73-78]().
- **Company Resolution**: The `resolveForCompany()` static method checks if an account belongs to the current company context, falling back to matching codes in the active tenant scope [plugins/webkul/accounts/src/Models/Account.php:90-118]().
- **Partner Account Discovery**: The `mostUsedForPartner()` method queries historical ledger usage to rank and suggest accounts for specific partner transactions [plugins/webkul/accounts/src/Models/Account.php:145-175]().

```mermaid
title "Account Model and Chart of Accounts Entity Mapping"
graph TD
    AccountModel["Account (plugins/webkul/accounts/src/Models/Account.php)"] -->|BelongsTo| Parent["Account (parent_id)"]
    AccountModel -->|HasMany| Children["Account (children)"]
    AccountModel -->|BelongsToMany| Taxes["Tax (accounts_account_taxes)"]
    AccountModel -->|BelongsToMany| Journals["Journal (accounts_account_journals)"]
    AccountModel -->|HasMany| MoveLines["MoveLine (accounts_account_move_lines)"]
    AccountResource["AccountResource (plugins/webkul/accounts/src/Filament/Resources/AccountResource.php)"] -->|Manages| AccountModel

    sublink1["References: plugins/webkul/accounts/src/Models/Account.php:20-143"]
    sublink2["References: plugins/webkul/accounts/src/Filament/Resources/AccountResource.php:16-64"]
```
*Sources: `plugins/webkul/accounts/src/Models/Account.php`, `plugins/webkul/accounts/src/Filament/Resources/AccountResource.php`*

---

## 2. Journals and Journal Configuration

Journals group similar accounting transactions (e.g., Sales, Purchases, Cash, Bank, General). They dictate sequencing rules, default accounts, and allowed payment methods.

### Key Journal Attributes

Journals are managed through accounting configurations and link directly to specialized control accounts:
- **Journal Types**: Enforced via `JournalType` (e.g., General, Sales, Purchase, Cash, Bank).
- **Default Accounts**: Configured with default, profit, loss, suspense, and bank accounts [plugins/webkul/accounts/resources/lang/en/filament/resources/journal.php:19-24]().
- **Payment Method Lines**: Separate incoming and outgoing payment accounts for receipts and disbursements [plugins/webkul/accounts/resources/lang/en/filament/resources/journal.php:33-57]().

```mermaid
title "Journal and Financial Integration Data Flow"
graph LR
    Journal["Journal Model"] -->|HasType| JournalType["JournalType Enum"]
    Journal -->|Configures| DefaultAcc["Default / Suspense Accounts"]
    Journal -->|Generates| Move["JournalEntry / Move"]
    Move -->|Contains| MoveLines["MoveLine Items"]

    sublink1["References: plugins/webkul/accounts/src/Filament/Resources/TaxResource.php"]
```
*Sources: `plugins/webkul/accounts/resources/lang/en/filament/resources/journal.php`*

---

## 3. Journal Entries and Items

Journal entries (`JournalEntryResource`) represent complete accounting transactions consisting of balanced debit and credit lines (`MoveLine`).

### JournalEntryResource & Form Implementation

The `JournalEntryResource` class (`plugins/webkul/accounting/src/Filament/Clusters/Accounting/Resources/JournalEntryResource.php`) manages index, create, edit, and view views under the Accounting cluster.

- **Progress Stepper**: The form schema embeds a `FormProgressStepper` tracking the `MoveState` (Draft, Posted, Cancel) [plugins/webkul/accounting/src/Filament/Clusters/Accounting/Resources/JournalEntryResource/Schemas/JournalEntryForm.php:54-70]().
- **Line Repeaters**: Uses advanced table repeaters to handle multi-line debit/credit entries, allowing dynamic calculation of currencies, taxes, discounts, and partner allocations [plugins/webkul/accounting/resources/lang/en/filament/clusters/accounting/resources/journal-entry.php:38-65]().
- **Sub-Navigation**: Contextual sub-navigation dynamically links related payment records when originating from a payment operation [plugins/webkul/accounting/src/Filament/Clusters/Accounting/Resources/JournalEntryResource.php:74-94]().

```mermaid
title "Journal Entry Form and State Transition Workflow"
graph TD
    Draft["MoveState::DRAFT"] -->|Post Action| Posted["MoveState::POSTED"]
    Posted -->|Cancel Action| Cancel["MoveState::CANCEL"]
    Draft -->|Edit & Save| Draft

    JournalEntryForm["JournalEntryForm (JournalEntryForm.php)"] -->|Renders| Stepper["FormProgressStepper"]
    JournalEntryForm -->|Renders| Repeater["Line Repeater (Journal Items)"]
    JournalEntryForm -->|Validates| Balances["Debit / Credit Balance Check"]

    sublink1["References: plugins/webkul/accounting/src/Filament/Clusters/Accounting/Resources/JournalEntryResource.php:24-105"]
    sublink2["References: plugins/webkul/accounting/src/Filament/Clusters/Accounting/Resources/JournalEntryResource/Schemas/JournalEntryForm.php:50-125"]
```
*Sources: `plugins/webkul/accounting/src/Filament/Clusters/Accounting/Resources/JournalEntryResource.php`, `plugins/webkul/accounting/src/Filament/Clusters/Accounting/Resources/JournalEntryResource/Schemas/JournalEntryForm.php`*

---

## 4. Taxes and Fiscal Positions

Tax calculation and compliance are governed by `TaxResource` (`plugins/webkul/accounts/src/Filament/Resources/TaxResource.php`) and `FiscalPositionResource` (`plugins/webkul/accounts/src/Filament/Resources/FiscalPositionResource.php`).

### Tax Configuration and Repartition Validation

Taxes support multiple computation types (`AmountType`), scopes (`TypeTaxUse`), and repartition lines for invoices and refunds.

- **Repartition Line Validation**: The `validateRepartitionData()` method ensures that invoice and refund lines contain exactly one `base` repartition line, at least one `tax` repartition line, matching counts, and percentage sums balancing to `100%` (or `-100%` for negative tax lines) [plugins/webkul/accounts/src/Filament/Resources/TaxResource.php:112-167]().
- **Amount Types**: Excludes `GROUP` and `CODE` tax types from manual amount inputs, as group taxes aggregate children and code taxes rely on custom formulas [plugins/webkul/accounts/src/Filament/Resources/TaxResource.php:53-62]().
- **Fiscal Positions**: Adapt taxes and accounts dynamically based on customer location and tax mapping rules [plugins/webkul/accounting/resources/lang/en/filament/clusters/accounting/resources/journal-entry.php:74-75]().

```mermaid
title "Tax Repartition Validation and Computation Pipeline"
graph TD
    InputTaxes["Tax Form Data"] --> CheckGroup{"AmountType == GROUP or CODE?"}
    CheckGroup -->|Yes| SkipAmount["Bypass Direct Amount Input"]
    CheckGroup -->|No| RequireAmount["Require Numeric Tax Amount"]
    InputTaxes --> ValidateRep["TaxResource::validateRepartitionData()"]
    ValidateRep --> CheckBase{"Exactly 1 Base Line?"}
    CheckBase -->|Yes| CheckTax{"At Least 1 Tax Line?"}
    CheckTax -->|Yes| CheckSum{"Percentages Sum to 100%?"}
    CheckSum -->|Yes| Valid["Tax Configuration Validated"]

    sublink1["References: plugins/webkul/accounts/src/Filament/Resources/TaxResource.php:38-168"]
```
*Sources: `plugins/webkul/accounts/src/Filament/Resources/TaxResource.php`, `plugins/webkul/accounts/src/Filament/Resources/FiscalPositionResource.php`*

---

## 5. Currencies and Multi-Currency Support

Multi-currency accounting across AureusERP is managed through `CurrencyResource` (`plugins/webkul/support/src/Filament/Resources/CurrencyResource.php`).

### Currency Management Features

- **Format Configuration**: Defines decimal places and rounding precision for precise financial calculations [plugins/webkul/support/resources/lang/en/filament/resources/currency.php:24-32]().
- **Historic Exchange Rates**: Manages historic currency rates relative to the base currency (e.g., USD) via inline rate repeaters [plugins/webkul/support/resources/lang/en/filament/resources/currency.php:42-55]().
- **Usage Guards**: Prevents deletion or deactivation of currencies that are actively referenced by companies or transactions [plugins/webkul/support/resources/lang/en/filament/resources/currency.php:94-106]().

```mermaid
title "Currency Resource Entity and Rate Management"
graph TD
    CurrencyResource["CurrencyResource (CurrencyResource.php)"] -->|Manages| CurrencyModel["Currency Model"]
    CurrencyModel -->|HasMany| CurrencyRates["CurrencyRate Model"]
    CurrencyResource -->|Validates Usage| CompanyGuard["Company Usage Check"]

    sublink1["References: plugins/webkul/support/src/Filament/Resources/CurrencyResource.php:19-65"]
    sublink2["References: plugins/webkul/support/resources/lang/en/filament/resources/currency.php:10-55"]
```
*Sources: `plugins/webkul/support/src/Filament/Resources/CurrencyResource.php`, `plugins/webkul/support/resources/lang/en/filament/resources/currency.php`*

---

# Page: Accounting Reporting and Dashboards

# Accounting Reporting and Dashboards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/filament-shield.php](config/filament-shield.php)
- [plugins/webkul/accounting/resources/dist/accounting.css](plugins/webkul/accounting/resources/dist/accounting.css)
- [plugins/webkul/accounting/resources/lang/en/filament/widgets/journal-charts-widget.php](plugins/webkul/accounting/resources/lang/en/filament/widgets/journal-charts-widget.php)
- [plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/aged-payable.blade.php](plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/aged-payable.blade.php)
- [plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/aged-receivable.blade.php](plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/aged-receivable.blade.php)
- [plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/balance-sheet.blade.php](plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/balance-sheet.blade.php)
- [plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/general-ledger.blade.php](plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/general-ledger.blade.php)
- [plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/partner-ledger.blade.php](plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/partner-ledger.blade.php)
- [plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/profit-loss.blade.php](plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/profit-loss.blade.php)
- [plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/trial-balance.blade.php](plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/trial-balance.blade.php)
- [plugins/webkul/accounting/resources/views/filament/widgets/journal-charts-widget.blade.php](plugins/webkul/accounting/resources/views/filament/widgets/journal-charts-widget.blade.php)
- [plugins/webkul/accounting/src/AccountingServiceProvider.php](plugins/webkul/accounting/src/AccountingServiceProvider.php)
- [plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/AgedPayable.php](plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/AgedPayable.php)
- [plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/AgedReceivable.php](plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/AgedReceivable.php)
- [plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/BalanceSheet.php](plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/BalanceSheet.php)
- [plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/GeneralLedger.php](plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/GeneralLedger.php)
- [plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/PartnerLedger.php](plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/PartnerLedger.php)
- [plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/ProfitLoss.php](plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/ProfitLoss.php)
- [plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/TrialBalance.php](plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/TrialBalance.php)
- [plugins/webkul/accounting/src/Filament/Widgets/JournalChartsWidget.php](plugins/webkul/accounting/src/Filament/Widgets/JournalChartsWidget.php)
- [plugins/webkul/accounting/src/Livewire/InvoiceSummary.php](plugins/webkul/accounting/src/Livewire/InvoiceSummary.php)
- [plugins/webkul/accounts/resources/lang/en/filament/resources/partner.php](plugins/webkul/accounts/resources/lang/en/filament/resources/partner.php)
- [plugins/webkul/invoices/src/Filament/Pages/Invoices.php](plugins/webkul/invoices/src/Filament/Pages/Invoices.php)
- [plugins/webkul/invoices/src/Filament/Widgets/BillStatsWidget.php](plugins/webkul/invoices/src/Filament/Widgets/BillStatsWidget.php)
- [plugins/webkul/invoices/src/Filament/Widgets/CustomerRevenueChart.php](plugins/webkul/invoices/src/Filament/Widgets/CustomerRevenueChart.php)
- [plugins/webkul/invoices/src/Filament/Widgets/InvoiceStatsWidget.php](plugins/webkul/invoices/src/Filament/Widgets/InvoiceStatsWidget.php)
- [plugins/webkul/invoices/src/Filament/Widgets/RevenueOverTimeWidget.php](plugins/webkul/invoices/src/Filament/Widgets/RevenueOverTimeWidget.php)
- [plugins/webkul/invoices/src/Filament/Widgets/SalespersonPerformanceChart.php](plugins/webkul/invoices/src/Filament/Widgets/SalespersonPerformanceChart.php)
- [plugins/webkul/invoices/src/Filament/Widgets/TopBillsWidget.php](plugins/webkul/invoices/src/Filament/Widgets/TopBillsWidget.php)
- [plugins/webkul/invoices/src/Filament/Widgets/TopInvoicesWidget.php](plugins/webkul/invoices/src/Filament/Widgets/TopInvoicesWidget.php)
- [plugins/webkul/invoices/src/InvoiceServiceProvider.php](plugins/webkul/invoices/src/InvoiceServiceProvider.php)
- [plugins/webkul/invoices/src/Livewire/InvoiceSummary.php](plugins/webkul/invoices/src/Livewire/InvoiceSummary.php)
- [plugins/webkul/plugin-manager/src/PermissionManager.php](plugins/webkul/plugin-manager/src/PermissionManager.php)
- [plugins/webkul/purchases/src/Filament/Admin/Widgets/PurchaseStatsWidget.php](plugins/webkul/purchases/src/Filament/Admin/Widgets/PurchaseStatsWidget.php)
- [plugins/webkul/purchases/src/Filament/Admin/Widgets/PurchaseTrendWidget.php](plugins/webkul/purchases/src/Filament/Admin/Widgets/PurchaseTrendWidget.php)
- [plugins/webkul/purchases/src/Filament/Admin/Widgets/TopOrdersWidget.php](plugins/webkul/purchases/src/Filament/Admin/Widgets/TopOrdersWidget.php)
- [plugins/webkul/purchases/src/Filament/Admin/Widgets/VendorSpendChart.php](plugins/webkul/purchases/src/Filament/Admin/Widgets/VendorSpendChart.php)
- [plugins/webkul/sales/src/Filament/Widgets/MonthlySalesChart.php](plugins/webkul/sales/src/Filament/Widgets/MonthlySalesChart.php)
- [plugins/webkul/sales/src/Filament/Widgets/RevenueByCategoryChart.php](plugins/webkul/sales/src/Filament/Widgets/RevenueByCategoryChart.php)
- [plugins/webkul/sales/src/Filament/Widgets/SaleStatsOverview.php](plugins/webkul/sales/src/Filament/Widgets/SaleStatsOverview.php)
- [plugins/webkul/sales/src/Filament/Widgets/TopCustomersTable.php](plugins/webkul/sales/src/Filament/Widgets/TopCustomersTable.php)
- [plugins/webkul/sales/src/Filament/Widgets/TopQuotationsTable.php](plugins/webkul/sales/src/Filament/Widgets/TopQuotationsTable.php)
- [public/css/accounting/accounting.css](public/css/accounting/accounting.css)

</details>



## Purpose and Scope
This section documents the technical implementation of the accounting reporting cluster and executive financial dashboards within AureusERP. It details the architecture of financial reporting pages (General Ledger, Partner Ledger, Aged Receivables/Payables, Trial Balance, Profit & Loss, and Balance Sheet), export facilities (Excel and PDF streams), computed data pipelines, and reactive Filament widgets managing invoice, bill, and revenue metrics.

Sources:
- `plugins/webkul/accounting/src/AccountingServiceProvider.php` [plugins/webkul/accounting/src/AccountingServiceProvider.php:1-64]()
- `plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/GeneralLedger.php` [plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/GeneralLedger.php:1-165]()
- `plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/AgedReceivable.php` [plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/AgedReceivable.php:1-167]()

---

## 1. Reporting Cluster Architecture
The reporting infrastructure is organized under the `Reporting` cluster in the accounting plugin. Reporting pages extend Filament’s base `Page` class, incorporate form interaction traits (`InteractsWithForms`, `HasFiltersForm`), and enforce fine-grained access control using `HasPageShield`.

### Core Traits and Components
- **`HasPageShield`**: Restricts page access based on permissions defined in `getPagePermission()` (e.g., `page_accounting_general_ledger` or `page_accounting_aged_receivable`).
- **`ShowsCurrencyNotice`**: Injects currency conversion and reporting context notices into report templates via `[plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/partials/currency-notice.blade.php]()`.
- **Export Actions**: Header actions leverage `Maatwebsite\Excel\Facades\Excel` for `.xlsx` generation and `Barryvdh\DomPDF\Facade\Pdf` for streamable PDF reports formatted in landscape A4.

```mermaid
graph TD
    PageClass["Page (GeneralLedger / AgedReceivable)"] --> InteractsWithForms["InteractsWithForms"]
    PageClass --> HasPageShield["HasPageShield"]
    PageClass --> ShowsCurrencyNotice["ShowsCurrencyNotice"]
    PageClass --> FormSchema["getFormSchema() [DatePicker, Select, DateRangePicker]"]
    PageClass --> HeaderActions["getHeaderActions() [Excel, PDF]"]
    HeaderActions --> ExcelExport["Maatwebsite\Excel (Exports/*Export)"]
    HeaderActions --> PDFExport["Barryvdh\DomPDF (Facades\Pdf)"]

    subCode-Reporting["Reporting Architecture Mapping"]
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources:* 
- `plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/GeneralLedger.php` [plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/GeneralLedger.php:29-115]()
- `plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/AgedReceivable.php` [plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/AgedReceivable.php:27-135]()

---

## 2. General Ledger and Partner Ledger
The General Ledger (`GeneralLedger`) and Partner Ledger (`PartnerLedger`) offer hierarchical transaction inspection by grouping `MoveLine` models under respective accounts or trading partners.

### Implementation Mechanics
- **Computed Datasets**: Heavy data aggregation is offloaded to Livewire computed properties (`#[Computed]`), returning structured arrays containing period opening balances, running totals, debits, and credits.
- **Lazy Line Expansion**: Tables render summary rows initially. Clicking an account or partner triggers asynchronous wire actions (`toggleAccountLines` / `togglePartnerLines`) that load child `MoveLine` entries on demand, optimizing DOM payload sizes.
- **Filtering**: Date ranges are parsed and normalized via `NormalizeDateFilter`, accompanied by multi-select journal constraints (`Journal::pluck('name', 'id')`).

```mermaid
graph TD
    UserBrowser["Browser UI (general-ledger.blade.php)"] -->|"Click Row / toggleAccountLines()"| LivewireComponent["GeneralLedger (GeneralLedger.php)"]
    LivewireComponent -->|"parseDateRange()"| ComputedData["generalLedgerData #[Computed]"]
    ComputedData -->|"Query MoveLine & Account"| Database[("Database (Database DB)")]
    Database -->|"Return Aggregates"| ComputedData
    ComputedData -->|"Render Expanded Tree"| UserBrowser

    subCode-Ledger["General Ledger Data Flow"]
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources:* 
- `plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/GeneralLedger.php` [plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/GeneralLedger.php:40-165]()
- `plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/general-ledger.blade.php` [plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/general-ledger.blade.php:1-107]()
- `plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/partner-ledger.blade.php` [plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/partner-ledger.blade.php:1-106]()

---

## 3. Aged Receivables and Aged Payables
Aged Receivables (`AgedReceivable`) and Aged Payables (`AgedPayable`) categorize outstanding partner balances across time brackets relative to an `as_of_date`.

### Configuration and Bucketing
- **Basis Selection**: Calculations can be anchored on either `due_date` or `invoice_date`.
- **Period Intervals**: Configurable period lengths (`30`, `60`, `90` days) dynamically build ageing columns (Current, 1-30, 31-60, 61-90, 91-120, Older).
- **Unposted Entry Detection**: The report scans for unposted `MoveState::DRAFT` entries prior to or included in the reporting timeframe, rendering a warning badge (`$hasUnposted`) if discrepancies are detected.

```markdown
| Column / Ageing Bucket | Description |
|------------------------|-------------|
| **At Date / Current**   | Amounts not yet due or falling within the current date range. |
| **Period 1-4**         | Incremental brackets based on selected period length (e.g., 1-30, 31-60). |
| **Older**              | Residual balances exceeding the maximum period threshold. |
| **Total**              | Aggregate outstanding balance per partner. |
```

Sources:
- `plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/AgedReceivable.php` [plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/AgedReceivable.php:40-167]()
- `plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/AgedPayable.php` [plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/AgedPayable.php:40-167]()
- `plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/aged-receivable.blade.php` [plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/aged-receivable.blade.php:1-125]()

---

## 4. Trial Balance, Profit & Loss, and Balance Sheet
These summary financial statements synthesize journal entries into standardized accounting frameworks.
- **Trial Balance (`TrialBalance`)**: Verifies mathematical equality of debits and credits across all accounts for a given date range.
- **Profit & Loss (`ProfitLoss`)**: Aggregates income and expense accounts to calculate net operating income.
- **Balance Sheet (`BalanceSheet`)**: Summarizes assets, liabilities, and equity to reflect the organization's financial standing at a specific point in time.

Sources:
- `plugins/webkul/accounting/src/AccountingServiceProvider.php` [plugins/webkul/accounting/src/AccountingServiceProvider.php:1-64]()

---

## 5. Invoice and Revenue Dashboard Widgets
Dashboard metrics and visualizations are driven by specialized Filament stats widgets, table widgets, and chart widgets located in the `invoices` and `accounting` plugins.

### Key Widgets
- **`InvoiceStatsWidget`**: Extends `StatsOverviewWidget` to display core metrics (Total Invoiced Amount, Invoice Count, Paid Total, Unpaid Total) filtered by date and payment states.
- **`TopInvoicesWidget`**: Renders top customer invoices ordered by `amount_total_signed` with direct drill-down capability via `InvoiceResource::getUrl()`.
- **`RevenueOverTimeWidget`**: Plots revenue trends across configurable periods.
- **`JournalChartWidget`**: Provides graphical breakdowns of journal activity within the accounting dashboard.
- **`HasInvoiceDashboardFilters`**: Shared trait providing date range bindings and scoped queries (`customerInvoices()`) for dashboard components.

```mermaid
graph TD
    DashboardView["Filament Dashboard Panel"] --> InvoiceStats["InvoiceStatsWidget (StatsOverviewWidget)"]
    DashboardView --> TopInvoices["TopInvoicesWidget (TableWidget)"]
    DashboardView --> RevenueChart["RevenueOverTimeWidget (ChartWidget)"]
    DashboardView --> JournalChart["JournalChartWidget"]
    
    InvoiceStats --> HasFilters["HasInvoiceDashboardFilters Trait"]
    TopInvoices --> HasFilters
    RevenueChart --> HasFilters
    
    HasFilters -->|customerInvoices()| InvoiceModel["Webkul\Invoice\Models\Move"]

    subCode-Widgets["Dashboard Widget Orchestration"]
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources:* 
- `plugins/webkul/invoices/src/Filament/Widgets/InvoiceStatsWidget.php` [plugins/webkul/invoices/src/Filament/Widgets/InvoiceStatsWidget.php:1-68]()
- `plugins/webkul/invoices/src/Filament/Widgets/TopInvoicesWidget.php` [plugins/webkul/invoices/src/Filament/Widgets/TopInvoicesWidget.php:1-86]()
- `plugins/webkul/accounting/src/AccountingServiceProvider.php` [plugins/webkul/accounting/src/AccountingServiceProvider.php:51-56]()

---

# Page: Sales Management

# Sales Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/ScrapResource/Pages/CreateScrap.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/ScrapResource/Pages/CreateScrap.php)
- [plugins/webkul/inventories/src/Http/Controllers/API/V1/QuantityController.php](plugins/webkul/inventories/src/Http/Controllers/API/V1/QuantityController.php)
- [plugins/webkul/inventories/src/Http/Controllers/API/V1/ScrapController.php](plugins/webkul/inventories/src/Http/Controllers/API/V1/ScrapController.php)
- [plugins/webkul/inventories/src/InventoryManager.php](plugins/webkul/inventories/src/InventoryManager.php)
- [plugins/webkul/inventories/src/InventoryServiceProvider.php](plugins/webkul/inventories/src/InventoryServiceProvider.php)
- [plugins/webkul/inventories/src/Models/Location.php](plugins/webkul/inventories/src/Models/Location.php)
- [plugins/webkul/inventories/src/Models/Move.php](plugins/webkul/inventories/src/Models/Move.php)
- [plugins/webkul/inventories/src/Models/MoveLine.php](plugins/webkul/inventories/src/Models/MoveLine.php)
- [plugins/webkul/inventories/src/Models/Operation.php](plugins/webkul/inventories/src/Models/Operation.php)
- [plugins/webkul/inventories/src/Models/ProductQuantity.php](plugins/webkul/inventories/src/Models/ProductQuantity.php)
- [plugins/webkul/inventories/src/Models/Scrap.php](plugins/webkul/inventories/src/Models/Scrap.php)
- [plugins/webkul/inventories/tests/Feature/Workflows/OperationChangeTest.php](plugins/webkul/inventories/tests/Feature/Workflows/OperationChangeTest.php)
- [plugins/webkul/manufacturing/src/ManufacturingServiceProvider.php](plugins/webkul/manufacturing/src/ManufacturingServiceProvider.php)
- [plugins/webkul/manufacturing/src/Models/Warehouse.php](plugins/webkul/manufacturing/src/Models/Warehouse.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource/Actions/ConfirmAction.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource/Actions/ConfirmAction.php)
- [plugins/webkul/purchases/src/Models/OrderLine.php](plugins/webkul/purchases/src/Models/OrderLine.php)
- [plugins/webkul/purchases/src/PurchaseOrder.php](plugins/webkul/purchases/src/PurchaseOrder.php)
- [plugins/webkul/purchases/src/PurchaseServiceProvider.php](plugins/webkul/purchases/src/PurchaseServiceProvider.php)
- [plugins/webkul/sales/resources/lang/en/filament/pages/sales-dashboard.php](plugins/webkul/sales/resources/lang/en/filament/pages/sales-dashboard.php)
- [plugins/webkul/sales/src/Filament/Pages/SalesDashboard.php](plugins/webkul/sales/src/Filament/Pages/SalesDashboard.php)
- [plugins/webkul/sales/src/SaleManager.php](plugins/webkul/sales/src/SaleManager.php)
- [plugins/webkul/sales/src/SaleServiceProvider.php](plugins/webkul/sales/src/SaleServiceProvider.php)

</details>



## Purpose and Scope

The Sales Management module (`sales` plugin) orchestrates the end-to-end commercial workflow within AureusERP, guiding transactions from initial customer quotations through formal order confirmation, inventory fulfillment, and financial invoicing. Centralized business logic is coordinated by the `SaleManager` facade [plugins/webkul/sales/src/SaleManager.php:14-95](), bridging product configurations, inventory operations, and accounting ledgers.

As a parent documentation page, this section provides a high-level conceptual overview of the sales domain. For deep technical specifications, implementation details, and code-level walkthroughs, refer to the dedicated child pages:
- **Quotations and Orders**: See [Quotations and Orders](#4.1) for `QuotationResource` forms, PDF email actions, and order line math.
- **Sales Order Lifecycle**: See [Sales Order Lifecycle](#4.2) for `SaleManager` workflow orchestration, pull rules, and state machines.
- **Customer Management**: See [Customer Management](#4.3) for `Partner` entity integration and customer relationship mappings.
- **Sales Settings and Dashboards**: See [Sales Settings and Dashboards](#4.4) for configuration panels and revenue analytics widgets.

Sources:
- [plugins/webkul/sales/src/SaleManager.php:14-95]()
- [plugins/webkul/sales/src/SaleServiceProvider.php:39-106]()

---

## Big Picture: The Sales Pipeline

The sales lifecycle transitions through distinct document statuses managed by `SaleManager` services, interacting closely with inventory procurement (`ProcurementRequester`) and invoicing (`Invoicer`).

Diagram: Sales Workflow Domain to Code Mapping
```mermaid
flowchart TB
    subgraph NaturalLanguage["Business Domain Space"]
        DraftQuote["Draft Quotation"] --> SentQuote["Sent Quotation"]
        SentQuote --> ConfirmedOrder["Confirmed Sale Order"]
        ConfirmedOrder --> Fulfillment["Inventory Fulfillment & Delivery"]
        ConfirmedOrder --> Billing["Invoice Generation"]
    end

    subgraph CodeSpace["Code Entity Space"]
        Manager["Webkul\Sale\SaleManager"]
        Workflow["Webkul\Sale\Services\OrderWorkflow"]
        Procure["Webkul\Sale\Services\ProcurementRequester"]
        Inv["Webkul\Sale\Services\Invoicer"]
        
        Manager -->|"confirmSaleOrder()"| Workflow
        Workflow -->|"applyInventoryRules()"| Procure
        Manager -->|"createInvoice()"| Inv
    end

    DraftQuote -.-> Manager
    ConfirmedOrder -.-> Manager
```
Sources:
- [plugins/webkul/sales/src/SaleManager.php:14-95]()
- [plugins/webkul/sales/src/Services/OrderWorkflow.php]()
- [plugins/webkul/sales/src/Services/ProcurementRequester.php]()

---

### 4.1 Quotations and Orders

Quotations represent preliminary commercial offers before being converted into confirmed sales orders. The user interface is built on Filament using `QuotationResource`, featuring structured form schemas, repeaters for line items, real-time summary components, and document actions such as PDF generation and email dispatch (`SendByEmailAction`).

For detailed documentation on form structures, table configurations, infolists, order line calculations, lock/cancel mechanics, and email dispatchers, see [Quotations and Orders](#4.1).

Sources:
- [plugins/webkul/sales/src/SaleManager.php:24-94]()
- [plugins/webkul/sales/src/SaleServiceProvider.php:39-106]()

---

### 4.2 Sales Order Lifecycle

Once a quotation is confirmed, `SaleManager` invokes workflow services to lock document states, apply inventory pull rules through `ProcurementRequester`, calculate delivered versus invoiced quantities, and generate downstream account moves (`AccountMove`). The lifecycle handles state progression from `DRAFT` through `SENT` and `SALE`, or into `CANCEL`.

For comprehensive details on state transitions, inventory fulfillment triggers, procurement grouping, and invoicing policies, see [Sales Order Lifecycle](#4.2).

Diagram: SaleManager Lifecycle Orchestration
```mermaid
flowchart LR
    subgraph ExecutionFlow["Lifecycle Execution Flow"]
        O1["Order::DRAFT"] -->|"SaleManager::confirmSaleOrder()"| O2["Order::SALE"]
        O2 -->|"ProcurementRequester::requestForLines()"| InvOp["Inventory Operation"]
        O2 -->|"Invoicer::invoiceOrder()"| AccMove["AccountMove Invoice"]
    end
    
    subgraph FacadeMethods["Facade Methods"]
        M1["computeSaleOrder()"]
        M2["cancelSaleOrder()"]
        M3["backToQuotation()"]
    end

    O2 -.-> M1
    O2 -.-> M2
    O2 -.-> M3
```
Sources:
- [plugins/webkul/sales/src/SaleManager.php:34-84]()
- [plugins/webkul/sales/src/SaleServiceProvider.php:108-125]()

---

### 4.3 Customer Management

Customers in the sales subsystem are represented as `Partner` entities with rank and tag filtering. Sales orders bind customer records to track default billing addresses (`partner_invoice_id`), shipping destinations (`partner_shipping_id`), commercial parents, and assigned salespersons or price lists.

For details on partner schema integration, customer-specific fields, and relationship bindings in sales transactions, see [Customer Management](#4.3).

Sources:
- [plugins/webkul/sales/src/SaleServiceProvider.php:137-155]()
- [plugins/webkul/sales/src/Models/Order.php]()

---

### 4.4 Sales Settings and Dashboards

The sales plugin provides administrative configuration settings—such as quotation validity periods, invoice policies (ordered vs. delivered quantities), pricing rules, and product defaults—alongside analytical dashboard widgets. These widgets track key performance indicators including total revenue, top-performing customers, top products, and monthly revenue performance charts.

For full coverage of settings panels and dashboard metrics widgets, see [Sales Settings and Dashboards](#4.4).

Sources:
- [plugins/webkul/sales/src/SaleServiceProvider.php:80-86]()
- [plugins/webkul/sales/src/Filament/Pages/SalesDashboard.php]()

---

# Page: Quotations and Orders

# Quotations and Orders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/DeliveryResource.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/DeliveryResource.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/DropshipResource.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/DropshipResource.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/InternalResource.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/InternalResource.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/ReceiptResource.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/ReceiptResource.php)
- [plugins/webkul/sales/resources/lang/ar/app.php](plugins/webkul/sales/resources/lang/ar/app.php)
- [plugins/webkul/sales/resources/lang/ar/filament/clusters/orders/resources/quotation.php](plugins/webkul/sales/resources/lang/ar/filament/clusters/orders/resources/quotation.php)
- [plugins/webkul/sales/resources/lang/en/app.php](plugins/webkul/sales/resources/lang/en/app.php)
- [plugins/webkul/sales/resources/lang/en/filament/clusters/orders/resources/quotation.php](plugins/webkul/sales/resources/lang/en/filament/clusters/orders/resources/quotation.php)
- [plugins/webkul/sales/resources/lang/es/app.php](plugins/webkul/sales/resources/lang/es/app.php)
- [plugins/webkul/sales/resources/lang/es/filament/clusters/orders/resources/quotation.php](plugins/webkul/sales/resources/lang/es/filament/clusters/orders/resources/quotation.php)
- [plugins/webkul/sales/resources/lang/fr/app.php](plugins/webkul/sales/resources/lang/fr/app.php)
- [plugins/webkul/sales/resources/lang/fr/filament/clusters/orders/resources/quotation.php](plugins/webkul/sales/resources/lang/fr/filament/clusters/orders/resources/quotation.php)
- [plugins/webkul/sales/resources/lang/pt_BR/app.php](plugins/webkul/sales/resources/lang/pt_BR/app.php)
- [plugins/webkul/sales/resources/lang/pt_BR/filament/clusters/orders/resources/quotation.php](plugins/webkul/sales/resources/lang/pt_BR/filament/clusters/orders/resources/quotation.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderResource.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderResource.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Actions/BackToQuotationAction.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Actions/BackToQuotationAction.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Actions/CancelQuotationAction.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Actions/CancelQuotationAction.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Actions/ConfirmAction.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Actions/ConfirmAction.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Actions/CreateInvoiceAction.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Actions/CreateInvoiceAction.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Actions/LockAndUnlockAction.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Actions/LockAndUnlockAction.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Actions/SendByEmailAction.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Actions/SendByEmailAction.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Pages/CreateQuotation.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Pages/CreateQuotation.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Pages/EditQuotation.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Pages/EditQuotation.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Pages/ViewQuotation.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Pages/ViewQuotation.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Schemas/QuotationInfolist.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Schemas/QuotationInfolist.php)
- [plugins/webkul/sales/src/Filament/Clusters/ToInvoice/Resources/OrderToInvoiceResource.php](plugins/webkul/sales/src/Filament/Clusters/ToInvoice/Resources/OrderToInvoiceResource.php)
- [plugins/webkul/sales/src/Filament/Clusters/ToInvoice/Resources/OrderToInvoiceResource/Pages/EditOrderToInvoice.php](plugins/webkul/sales/src/Filament/Clusters/ToInvoice/Resources/OrderToInvoiceResource/Pages/EditOrderToInvoice.php)
- [plugins/webkul/sales/src/Filament/Clusters/ToInvoice/Resources/OrderToInvoiceResource/Pages/ViewOrderToInvoice.php](plugins/webkul/sales/src/Filament/Clusters/ToInvoice/Resources/OrderToInvoiceResource/Pages/ViewOrderToInvoice.php)
- [plugins/webkul/sales/src/Filament/Clusters/ToInvoice/Resources/OrderToUpsellResource.php](plugins/webkul/sales/src/Filament/Clusters/ToInvoice/Resources/OrderToUpsellResource.php)
- [plugins/webkul/sales/src/Services/ProcurementRequester.php](plugins/webkul/sales/src/Services/ProcurementRequester.php)
- [plugins/webkul/sales/tests/Feature/Documents/QuotationDocumentTest.php](plugins/webkul/sales/tests/Feature/Documents/QuotationDocumentTest.php)

</details>



This document provides a comprehensive technical overview of the Quotations and Orders management subsystem within AureusERP (`plugins/webkul/sales`). It covers `QuotationResource` form, table, and infolist schemas, PDF generation via `SendByEmailAction`, workflow state transitions via `ConfirmAction`, `CancelQuotationAction`, `BackToQuotationAction`, `LockAndUnlockAction`, and real-time/server-side order line calculations.

---

## 1. QuotationResource Architecture and UI Components

The quotation and sales order management interface is built on Filament resources, pages, and clusters. The main resource class (`QuotationResource`) handles listing, creation, editing, and viewing of quotations and orders, while specialized subclasses like `OrderResource` [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderResource.php:18-73]() and `OrderToInvoiceResource` [plugins/webkul/sales/src/Filament/Clusters/ToInvoice/Resources/OrderToInvoiceResource.php:16-56]() scope records by state or invoice status.

### 1.1 Code Entity Mapping: Resource Pages & Actions

```mermaid
classDiagram
    class QuotationResource {
        +form(Schema $schema) Schema
        +table(Table $table) Table
        +infolist(Schema $schema) Schema
        +getPages() array
    }
    
    class CreateQuotation {
        +afterCreate() void
        +getRedirectUrl() string
    }
    
    class EditQuotation {
        +getHeaderActions() array
        +afterSave() void
    }
    
    class ViewQuotation {
        +getHeaderActions() array
    }
    
    class SendByEmailAction {
        +getDefaultName() string
        +setUp() void
    }
    
    class ConfirmAction {
        +getDefaultName() string
        +setUp() void
    }
    
    class CancelQuotationAction {
        +getDefaultName() string
        +setUp() void
    }
    
    class LockAndUnlockAction {
        +getDefaultName() string
        +setUp() void
    }

    QuotationResource <|-- OrderResource
    QuotationResource --> CreateQuotation : "routes 'create'"
    QuotationResource --> EditQuotation : "routes 'edit'"
    QuotationResource --> ViewQuotation : "routes 'view'"
    EditQuotation --> SendByEmailAction : "executes"
    EditQuotation --> ConfirmAction : "executes"
    EditQuotation --> CancelQuotationAction : "executes"
    EditQuotation --> LockAndUnlockAction : "executes"
```

Sources:
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource.php]()
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderResource.php]()
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Pages/EditQuotation.php]()
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Pages/CreateQuotation.php]()
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Pages/ViewQuotation.php]()

---

## 2. SendByEmailAction & PDF Generation

The `SendByEmailAction` class handles generating quotation PDFs on the fly and dispatching them via email to selected partners.

### 2.1 Email and PDF Generation Flow

```mermaid
flowchart TD
    Start["SendByEmailAction::setUp()"] --> BeforeFill["beforeFormFilled(Order $record)"]
    BeforeFill --> LoadPdf["Pdf::loadView('sales::sales.quotation', ['record' => $record, 'isPdf' => true])"]
    LoadPdf --> SetPaper["setPaper('A4', 'portrait')"]
    SetPaper --> PutStorage["Storage::disk('public')->put($filePath, $pdf->output())"]
    PutStorage --> FillForm["$action->fillForm([...])"]
    
    FillForm --> UserModal["User fills modal form (partners, subject, description, file)"]
    UserModal --> ActionTrigger["action(Order $record, array $data, Component $livewire)"]
    
    ActionTrigger --> SaleOrderFacade["SaleOrder::sendQuotationOrOrderByEmail($record, $data)"]
    SaleOrderFacade --> HandleResults["handleEmailResults(array $result)"]
    HandleResults --> Refresh["$livewire->refreshFormData(['state'])"]
```

Sources:
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Actions/SendByEmailAction.php:20-93]()

### 2.2 Implementation Details

- **PDF Generation**: Uses `Barryvdh\DomPDF\Facade\Pdf` to render the `sales::sales.quotation` Blade view [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Actions/SendByEmailAction.php:34-36]().
- **Storage**: Stored on the `public` disk under `sales-orders/{name}-{timestamp}.pdf` [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Actions/SendByEmailAction.php:38-41]().
- **Form Schema**: Exposes multi-select `partners`, text `subject`, rich text `description`, and a downloadable `FileUpload` component [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Actions/SendByEmailAction.php:51-80]().
- **Visibility**: Hidden when the order state is `SALE` or `CANCEL` [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Actions/SendByEmailAction.php:85]().
- **Notification Handling**: Categorizes email dispatch results (all success, all failed, partial success, or no recipients) using Filament notifications [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Actions/SendByEmailAction.php:95-141]().

Sources:
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Actions/SendByEmailAction.php:20-193]()

---

## 3. Workflow Actions: Confirm, Cancel, Lock, and Back-to-Quotation

State transitions are governed by dedicated Filament Actions attached to `EditQuotation` and `ViewQuotation` pages [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Pages/EditQuotation.php:37-59](), [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Pages/ViewQuotation.php:22-44]().

### 3.1 Action Lifecycle & State Machine Mapping

```mermaid
flowchart TD
    subgraph "OrderState Enum"
        Draft["OrderState::DRAFT"]
        Sent["OrderState::SENT"]
        Sale["OrderState::SALE"]
        Cancel["OrderState::CANCEL"]
    end
    
    Draft -->|"ConfirmAction"| Sale
    Sent -->|"ConfirmAction"| Sale
    
    Draft -->|"CancelQuotationAction"| Cancel
    Sent -->|"CancelQuotationAction"| Cancel
    Sale -->|"CancelQuotationAction"| Cancel
    
    Cancel -->|"BackToQuotationAction"| Draft
    
    Sale -->|"LockAndUnlockAction"| LockedState["Locked / Unlocked Order"]
```

Sources:
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Actions/ConfirmAction.php]()
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Actions/CancelQuotationAction.php]()
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Actions/LockAndUnlockAction.php]()
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Actions/BackToQuotationAction.php]()

### 3.2 Action Descriptions

| Action Class | Role & Implementation Details | Cites |
|--------------|-------------------------------|-------|
| `ConfirmAction` | Converts a quotation to a confirmed sales order by invoking `SaleOrder::confirmSaleOrder($record)`. Redirects to `OrderResource` edit page upon success. Hidden if state is `SALE` or `CANCEL`. | [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Actions/ConfirmAction.php:14-57]() |
| `CancelQuotationAction` | Cancels quotations/orders via `SaleManagerFacade::cancelSaleOrder()`. Supports direct cancellation or send-and-cancel with email notification schema. | [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Actions/CancelQuotationAction.php:19-120]() |
| `LockAndUnlockAction` | Toggles the `locked` property on confirmed sale orders (`OrderState::SALE`). Switches button icon, color, and label dynamically. | [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Actions/LockAndUnlockAction.php:10-30]() |
| `BackToQuotationAction` | Resets a cancelled or sent order back to a working draft state. | [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Actions/BackToQuotationAction.php]() |
| `CreateInvoiceAction` | Generates customer invoices from orders based on delivery status and advance payment configurations. | [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Actions/CreateInvoiceAction.php:19-101]() |

Sources:
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Actions/ConfirmAction.php]()
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Actions/CancelQuotationAction.php]()
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Actions/LockAndUnlockAction.php]()
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Actions/CreateInvoiceAction.php]()

---

## 4. Order Line Calculations and Lifecycle hooks

Calculations are executed on the client-side via livewire/repeater reactivity and on the server-side via `SaleOrder::computeSaleOrder()` during `afterSave()` and `afterCreate()` lifecycle hooks [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Pages/EditQuotation.php:61-75](), [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Pages/CreateQuotation.php:43-55]().

### 4.1 Calculation Pipeline

```mermaid
flowchart LR
    RecordSave["Record Save / Create"] --> ComputeSaleOrder["SaleOrder::computeSaleOrder($record)"]
    ComputeSaleOrder --> LoopLines["Iterate Order Lines"]
    LoopLines --> ComputeLine["SaleOrder::computeSaleOrderLine($line)"]
    
    ComputeLine --> QtyInvoiced["computeQtyInvoiced()"]
    ComputeLine --> QtyDelivered["computeQtyDelivered()"]
    ComputeLine --> Subtotal["Calculate Subtotal & Taxes"]
    
    Subtotal --> Aggregate["Aggregate amount_untaxed, amount_tax, amount_total"]
    Aggregate --> UpdateRecord["Save Order Totals & Statuses"]
```

Sources:
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Pages/EditQuotation.php:61-75]()
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Pages/CreateQuotation.php:43-55]()

Sources:
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/quotation.php]()
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Actions/SendByEmailAction.php]()
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Pages/EditQuotation.php]()
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Actions/ConfirmAction.php]()
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Actions/CancelQuotationAction.php]()
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Actions/LockAndUnlockAction.php]()

---

# Page: Sales Order Lifecycle

# Sales Order Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/accounts/resources/views/livewire/invoice-summary.blade.php](plugins/webkul/accounts/resources/views/livewire/invoice-summary.blade.php)
- [plugins/webkul/accounts/src/Livewire/InvoiceSummary.php](plugins/webkul/accounts/src/Livewire/InvoiceSummary.php)
- [plugins/webkul/chatter/resources/lang/ar/notifications.php](plugins/webkul/chatter/resources/lang/ar/notifications.php)
- [plugins/webkul/chatter/resources/lang/en/livewire/chatter-panel.php](plugins/webkul/chatter/resources/lang/en/livewire/chatter-panel.php)
- [plugins/webkul/chatter/resources/lang/en/notifications.php](plugins/webkul/chatter/resources/lang/en/notifications.php)
- [plugins/webkul/chatter/resources/views/filament/actions/follower-action.blade.php](plugins/webkul/chatter/resources/views/filament/actions/follower-action.blade.php)
- [plugins/webkul/chatter/src/Filament/Actions/Chatter/ActivityAction.php](plugins/webkul/chatter/src/Filament/Actions/Chatter/ActivityAction.php)
- [plugins/webkul/chatter/src/Filament/Actions/Chatter/FileAction.php](plugins/webkul/chatter/src/Filament/Actions/Chatter/FileAction.php)
- [plugins/webkul/chatter/src/Filament/Actions/Chatter/FiltersAction.php](plugins/webkul/chatter/src/Filament/Actions/Chatter/FiltersAction.php)
- [plugins/webkul/chatter/src/Filament/Actions/Chatter/FollowerAction.php](plugins/webkul/chatter/src/Filament/Actions/Chatter/FollowerAction.php)
- [plugins/webkul/chatter/src/Filament/Actions/Chatter/LogAction.php](plugins/webkul/chatter/src/Filament/Actions/Chatter/LogAction.php)
- [plugins/webkul/chatter/src/Filament/Actions/Chatter/MessageAction.php](plugins/webkul/chatter/src/Filament/Actions/Chatter/MessageAction.php)
- [plugins/webkul/chatter/src/Livewire/ChatterPanel.php](plugins/webkul/chatter/src/Livewire/ChatterPanel.php)
- [plugins/webkul/chatter/src/Models/Message.php](plugins/webkul/chatter/src/Models/Message.php)
- [plugins/webkul/chatter/src/Notifications/ChatterDatabaseNotification.php](plugins/webkul/chatter/src/Notifications/ChatterDatabaseNotification.php)
- [plugins/webkul/chatter/src/Services/ChatterNotificationService.php](plugins/webkul/chatter/src/Services/ChatterNotificationService.php)
- [plugins/webkul/chatter/src/Support/ChatterMentions.php](plugins/webkul/chatter/src/Support/ChatterMentions.php)
- [plugins/webkul/chatter/src/Traits/HasChatter.php](plugins/webkul/chatter/src/Traits/HasChatter.php)
- [plugins/webkul/chatter/src/Traits/HasLogActivity.php](plugins/webkul/chatter/src/Traits/HasLogActivity.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/DeliveryResource.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/DeliveryResource.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/DropshipResource.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/DropshipResource.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/InternalResource.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/InternalResource.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/ReceiptResource.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/ReceiptResource.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/ScrapResource/Pages/CreateScrap.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/ScrapResource/Pages/CreateScrap.php)
- [plugins/webkul/inventories/src/Http/Controllers/API/V1/QuantityController.php](plugins/webkul/inventories/src/Http/Controllers/API/V1/QuantityController.php)
- [plugins/webkul/inventories/src/Http/Controllers/API/V1/ScrapController.php](plugins/webkul/inventories/src/Http/Controllers/API/V1/ScrapController.php)
- [plugins/webkul/inventories/src/InventoryManager.php](plugins/webkul/inventories/src/InventoryManager.php)
- [plugins/webkul/inventories/src/InventoryServiceProvider.php](plugins/webkul/inventories/src/InventoryServiceProvider.php)
- [plugins/webkul/inventories/src/Models/Location.php](plugins/webkul/inventories/src/Models/Location.php)
- [plugins/webkul/inventories/src/Models/Move.php](plugins/webkul/inventories/src/Models/Move.php)
- [plugins/webkul/inventories/src/Models/MoveLine.php](plugins/webkul/inventories/src/Models/MoveLine.php)
- [plugins/webkul/inventories/src/Models/Operation.php](plugins/webkul/inventories/src/Models/Operation.php)
- [plugins/webkul/inventories/src/Models/ProductQuantity.php](plugins/webkul/inventories/src/Models/ProductQuantity.php)
- [plugins/webkul/inventories/src/Models/Scrap.php](plugins/webkul/inventories/src/Models/Scrap.php)
- [plugins/webkul/inventories/tests/Feature/Workflows/OperationChangeTest.php](plugins/webkul/inventories/tests/Feature/Workflows/OperationChangeTest.php)
- [plugins/webkul/manufacturing/src/ManufacturingServiceProvider.php](plugins/webkul/manufacturing/src/ManufacturingServiceProvider.php)
- [plugins/webkul/manufacturing/src/Models/Warehouse.php](plugins/webkul/manufacturing/src/Models/Warehouse.php)
- [plugins/webkul/point-of-sale/resources/views/filament/admin/clusters/orders/resources/order/summary.blade.php](plugins/webkul/point-of-sale/resources/views/filament/admin/clusters/orders/resources/order/summary.blade.php)
- [plugins/webkul/purchases/resources/views/livewire/order-summary.blade.php](plugins/webkul/purchases/resources/views/livewire/order-summary.blade.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource/Actions/ConfirmAction.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource/Actions/ConfirmAction.php)
- [plugins/webkul/purchases/src/Filament/Customer/Clusters/Account/Resources/OrderResource.php](plugins/webkul/purchases/src/Filament/Customer/Clusters/Account/Resources/OrderResource.php)
- [plugins/webkul/purchases/src/Filament/Customer/Clusters/Account/Resources/PurchaseOrderResource.php](plugins/webkul/purchases/src/Filament/Customer/Clusters/Account/Resources/PurchaseOrderResource.php)
- [plugins/webkul/purchases/src/Models/Order.php](plugins/webkul/purchases/src/Models/Order.php)
- [plugins/webkul/purchases/src/Models/OrderLine.php](plugins/webkul/purchases/src/Models/OrderLine.php)
- [plugins/webkul/purchases/src/PurchaseOrder.php](plugins/webkul/purchases/src/PurchaseOrder.php)
- [plugins/webkul/purchases/src/PurchaseServiceProvider.php](plugins/webkul/purchases/src/PurchaseServiceProvider.php)
- [plugins/webkul/sales/database/migrations/2025_03_05_073635_create_sales_order_options_table.php](plugins/webkul/sales/database/migrations/2025_03_05_073635_create_sales_order_options_table.php)
- [plugins/webkul/sales/resources/views/livewire/quotation-summary.blade.php](plugins/webkul/sales/resources/views/livewire/quotation-summary.blade.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderResource.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderResource.php)
- [plugins/webkul/sales/src/Filament/Clusters/ToInvoice/Resources/OrderToInvoiceResource.php](plugins/webkul/sales/src/Filament/Clusters/ToInvoice/Resources/OrderToInvoiceResource.php)
- [plugins/webkul/sales/src/Filament/Clusters/ToInvoice/Resources/OrderToInvoiceResource/Pages/EditOrderToInvoice.php](plugins/webkul/sales/src/Filament/Clusters/ToInvoice/Resources/OrderToInvoiceResource/Pages/EditOrderToInvoice.php)
- [plugins/webkul/sales/src/Filament/Clusters/ToInvoice/Resources/OrderToInvoiceResource/Pages/ViewOrderToInvoice.php](plugins/webkul/sales/src/Filament/Clusters/ToInvoice/Resources/OrderToInvoiceResource/Pages/ViewOrderToInvoice.php)
- [plugins/webkul/sales/src/Filament/Clusters/ToInvoice/Resources/OrderToUpsellResource.php](plugins/webkul/sales/src/Filament/Clusters/ToInvoice/Resources/OrderToUpsellResource.php)
- [plugins/webkul/sales/src/Models/Order.php](plugins/webkul/sales/src/Models/Order.php)
- [plugins/webkul/sales/src/Models/OrderLine.php](plugins/webkul/sales/src/Models/OrderLine.php)
- [plugins/webkul/sales/src/Models/OrderOption.php](plugins/webkul/sales/src/Models/OrderOption.php)
- [plugins/webkul/sales/src/SaleManager.php](plugins/webkul/sales/src/SaleManager.php)
- [plugins/webkul/sales/src/SaleServiceProvider.php](plugins/webkul/sales/src/SaleServiceProvider.php)

</details>



## Purpose and Scope

This document details the lifecycle of sales orders within the AureusERP system, managed by the `SaleManager` facade (`[plugins/webkul/sales/src/SaleManager.php:14-95]`). It covers state transitions, order computations via `OrderCalculator`, workflow actions handled by `OrderWorkflow`, invoice generation through `Invoicer`, and inventory rule application through `ProcurementRequester`.

**Related Documentation:**
- For quotation form structure and UI components, see [Quotations and Orders](#4.1)
- For customer relationship management, see [Customer Management](#4.3)
- For invoice generation from sales orders, see [Invoice Management](#3.1)
- For inventory operations triggered by sales, see [Inventory Operations](#6.1)

---

## State Machine & Orchestration via SaleManager

The sales order lifecycle is managed through the `OrderState` enum with primary states (`DRAFT`, `SENT`, `SALE`, `CANCEL`) `[plugins/webkul/sales/src/Models/Order.php:94-105]()`. Orchestration is centralized in `SaleManager`, which delegates specialized responsibilities to dedicated service classes: `OrderWorkflow`, `OrderCalculator`, `Invoicer`, `ProcurementRequester`, and `OrderMailer` (`[plugins/webkul/sales/src/SaleManager.php:16-22]()`).

### State Transition Diagram (Code Entity Space)

```mermaid
stateDiagram-v2
    direction LR
    [*] --> DRAFT: "OrderFactory / CreateQuotation"
    DRAFT --> SENT: "OrderWorkflow::sendByEmail()"
    SENT --> DRAFT: "OrderWorkflow::backToQuotation()"
    DRAFT --> SALE: "OrderWorkflow::confirm()"
    SENT --> SALE: "OrderWorkflow::confirm()"
    SALE --> DRAFT: "OrderWorkflow::backToQuotation()"
    DRAFT --> CANCEL: "OrderWorkflow::cancel()"
    SENT --> CANCEL: "OrderWorkflow::cancel()"
    SALE --> CANCEL: "OrderWorkflow::cancel()"
    CANCEL --> DRAFT: "OrderWorkflow::backToQuotation()"
    SALE --> [*]: "Complete / Delivered / Invoiced"
```

| State | Description | Business Meaning | `locked` Behavior |
|-------|-------------|------------------|-------------------|
| **DRAFT** | Initial quotation state | Quotation under preparation | Editable by default |
| **SENT** | Quotation sent to customer | Awaiting customer review | Editable |
| **SALE** | Confirmed sales order | Active order, triggers downstream inventory/procurement | Locked based on settings |
| **CANCEL** | Canceled order | No further processing | Non-editable |

Sources:
- `[plugins/webkul/sales/src/SaleManager.php:16-95]()`
- `[plugins/webkul/sales/src/Models/Order.php:94-105]()`

---

## Order Creation and Computation

### OrderCalculator and Computation Flow

Order totals, taxes, lines, and statuses are recalculated through `OrderCalculator` (`[plugins/webkul/sales/src/SaleManager.php:18]()`). When an order is created or updated, `SaleManager::computeSaleOrder()` iterates through order lines, computing individual lines and aggregating totals (`[plugins/webkul/sales/src/SaleManager.php:56-64]()`).

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        A["Recalculate Sales Order"]
    end
    subgraph "Code Entity Space"
        B["SaleManager::computeSaleOrder(Order $record)"] --> C["OrderCalculator::recompute(Order $record)"]
        C --> D["OrderLine iteration"]
        D --> E["SaleManager::computeSaleOrderLine(OrderLine $line)"]
        E --> F["OrderCalculator::recomputeLine(OrderLine $line)"]
        F --> G["Aggregate amount_untaxed, amount_tax, amount_total"]
        G --> H["Order::save()"]
    end
    A --> B
```

Sources:
- `[plugins/webkul/sales/src/SaleManager.php:56-64]()`

---

## State Transitions & Workflow Services

All major state transitions are handled by `OrderWorkflow` behind the `SaleManager` facade methods:

- **Confirming Orders**: `SaleManager::confirmSaleOrder(Order $record)` transitions the order to `SALE`, locks it if configured, and triggers inventory provisioning `[plugins/webkul/sales/src/SaleManager.php:34-37]()`.
- **Canceling Orders**: `SaleManager::cancelSaleOrder(Order $record, array $data = [])` handles cancellation `[plugins/webkul/sales/src/SaleManager.php:44-47]()`.
- **Reactivating Quotations**: `SaleManager::backToQuotation(Order $record)` resets canceled or confirmed orders back to quotation workflows `[plugins/webkul/sales/src/SaleManager.php:39-42]()`.
- **Locking/Unlocking**: `SaleManager::lockAndUnlock(Order $record)` toggles the `locked` property `[plugins/webkul/sales/src/SaleManager.php:29-32]()`.

Sources:
- `[plugins/webkul/sales/src/SaleManager.php:24-47]()`

---

## Procurement & Inventory Integration

### ProcurementRequester Integration

When sales orders are confirmed, inventory rules and procurement requests are generated through `ProcurementRequester` via `SaleManager::applyInventoryRules()` (`[plugins/webkul/sales/src/SaleManager.php:66-69]()`). This evaluates storable order lines against warehouse routing rules and stock levels `[plugins/webkul/inventories/src/InventoryManager.php:84-87]()`.

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        A["Confirm Sales Order"]
    end
    subgraph "Code Entity Space"
        B["SaleManager::confirmSaleOrder(Order $record)"] --> C["SaleManager::applyInventoryRules($lines)"]
        C --> D["ProcurementRequester::requestForLines()"]
        D --> E["InventoryManager::runProcurements()"]
        E --> F["Create Inventory Operations & Move Records"]
    end
    A --> B
```

Sources:
- `[plugins/webkul/sales/src/SaleManager.php:66-69]()`
- `[plugins/webkul/inventories/src/InventoryManager.php:84-87]()`

---

## Invoice Generation & Management

### Invoicer Service

Invoices are generated using `Invoicer` via the `SaleManager::createInvoice()` and `SaleManager::createAccountMove()` methods (`[plugins/webkul/sales/src/SaleManager.php:49-54,81-84]()`).

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        A["Create Customer Invoice"]
    end
    subgraph "Code EntitySpace"
        B["SaleManager::createInvoice(Order $record, array $data)"] --> C["Invoicer::invoiceOrder(Order $record, array $data)"]
        C --> D["Invoicer::createInvoice(Order $record)"]
        D --> E["AccountMove generation (OUT_INVOICE)"]
        E --> F["SaleManager::computeSaleOrder(Order $record)"]
    end
    A --> B
```

Sources:
- `[plugins/webkul/sales/src/SaleManager.php:49-54,81-84]()`

---

## Deliveries and To-Invoice Clusters

Sales orders interact directly with the inventory delivery operations and invoice clusters:
- **Deliveries Cluster**: Tracks outgoing stock operations tied to `Order` records through `Operation` and `Move` models (`[plugins/webkul/inventories/src/Models/Operation.php:71]()`).
- **To-Invoice Cluster**: Aggregates orders with `invoice_status = TO_INVOICE` (`[plugins/webkul/sales/src/Models/Order.php:75,96]()`), allowing bulk or single-order invoicing through `OrderToInvoiceResource` (`[plugins/webkul/sales/src/Filament/Clusters/ToInvoice/Resources/OrderToInvoiceResource.php]()`).

Sources:
- `[plugins/webkul/sales/src/Models/Order.php:70-97]()`
- `[plugins/webkul/inventories/src/Models/Operation.php:71]()`

---

# Page: Customer Management

# Customer Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/accounting/src/Filament/Clusters/Vendors/Resources/VendorResource.php](plugins/webkul/accounting/src/Filament/Clusters/Vendors/Resources/VendorResource.php)
- [plugins/webkul/accounts/src/Filament/Resources/CustomerResource.php](plugins/webkul/accounts/src/Filament/Resources/CustomerResource.php)
- [plugins/webkul/accounts/src/Filament/Resources/PartnerResource.php](plugins/webkul/accounts/src/Filament/Resources/PartnerResource.php)
- [plugins/webkul/analytics/src/AnalyticServiceProvider.php](plugins/webkul/analytics/src/AnalyticServiceProvider.php)
- [plugins/webkul/contacts/src/ContactServiceProvider.php](plugins/webkul/contacts/src/ContactServiceProvider.php)
- [plugins/webkul/contacts/src/Filament/Resources/PartnerResource.php](plugins/webkul/contacts/src/Filament/Resources/PartnerResource.php)
- [plugins/webkul/employees/src/EmployeeServiceProvider.php](plugins/webkul/employees/src/EmployeeServiceProvider.php)
- [plugins/webkul/employees/src/Filament/Resources/EmployeeResource.php](plugins/webkul/employees/src/Filament/Resources/EmployeeResource.php)
- [plugins/webkul/employees/src/Filament/Resources/EmployeeResource/Pages/ViewEmployee.php](plugins/webkul/employees/src/Filament/Resources/EmployeeResource/Pages/ViewEmployee.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/RouteResource.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/RouteResource.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/StorageCategoryResource.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/StorageCategoryResource.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/PackageResource.php](plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/PackageResource.php)
- [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/VendorResource.php](plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/VendorResource.php)
- [plugins/webkul/partners/database/migrations/2025_03_28_115218_add_address_columns_in_partners_partners_table.php](plugins/webkul/partners/database/migrations/2025_03_28_115218_add_address_columns_in_partners_partners_table.php)
- [plugins/webkul/partners/database/migrations/2026_07_30_100000_null_company_on_non_user_partners.php](plugins/webkul/partners/database/migrations/2026_07_30_100000_null_company_on_non_user_partners.php)
- [plugins/webkul/partners/resources/lang/en/enums/account-type.php](plugins/webkul/partners/resources/lang/en/enums/account-type.php)
- [plugins/webkul/partners/resources/lang/en/filament/resources/address.php](plugins/webkul/partners/resources/lang/en/filament/resources/address.php)
- [plugins/webkul/partners/src/Enums/AccountType.php](plugins/webkul/partners/src/Enums/AccountType.php)
- [plugins/webkul/partners/src/Filament/Resources/AddressResource.php](plugins/webkul/partners/src/Filament/Resources/AddressResource.php)
- [plugins/webkul/partners/src/Filament/Resources/PartnerResource.php](plugins/webkul/partners/src/Filament/Resources/PartnerResource.php)
- [plugins/webkul/partners/src/Models/Address.php](plugins/webkul/partners/src/Models/Address.php)
- [plugins/webkul/partners/src/Models/Partner.php](plugins/webkul/partners/src/Models/Partner.php)
- [plugins/webkul/partners/src/PartnerServiceProvider.php](plugins/webkul/partners/src/PartnerServiceProvider.php)
- [plugins/webkul/payments/src/PaymentServiceProvider.php](plugins/webkul/payments/src/PaymentServiceProvider.php)
- [plugins/webkul/projects/src/Filament/Resources/ProjectResource.php](plugins/webkul/projects/src/Filament/Resources/ProjectResource.php)
- [plugins/webkul/projects/src/Filament/Resources/TaskResource.php](plugins/webkul/projects/src/Filament/Resources/TaskResource.php)
- [plugins/webkul/projects/src/ProjectServiceProvider.php](plugins/webkul/projects/src/ProjectServiceProvider.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/VendorResource.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/VendorResource.php)
- [plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/ApplicantResource.php](plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/ApplicantResource.php)
- [plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/CandidateResource.php](plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/CandidateResource.php)
- [plugins/webkul/recruitments/src/RecruitmentServiceProvider.php](plugins/webkul/recruitments/src/RecruitmentServiceProvider.php)
- [plugins/webkul/time-off/database/migrations/2025_08_13_120000_alter_private_name_column_in_time_off_leaves_table.php](plugins/webkul/time-off/database/migrations/2025_08_13_120000_alter_private_name_column_in_time_off_leaves_table.php)
- [plugins/webkul/time-off/src/Filament/Clusters/Configurations/Resources/AccrualPlanResource.php](plugins/webkul/time-off/src/Filament/Clusters/Configurations/Resources/AccrualPlanResource.php)
- [plugins/webkul/time-off/src/TimeOffServiceProvider.php](plugins/webkul/time-off/src/TimeOffServiceProvider.php)
- [plugins/webkul/website/src/Filament/Admin/Resources/PartnerResource.php](plugins/webkul/website/src/Filament/Admin/Resources/PartnerResource.php)

</details>



## Purpose and Scope

This document describes how customers are managed within the sales workflow of AureusERP. Customers are represented as `Partner` entities with specific type filtering and are referenced throughout sales orders, quotations, and related operations. This page focuses on customer-specific relationships and data flow in the sales context.

For comprehensive information about the Partner entity model itself, including customer/vendor classification, contact information, and general partner configuration, see [Partner Configuration](#8.1). For the broader sales order lifecycle, see [Sales Order Lifecycle](#4.2).

---

## Customer as Partner Entity

In AureusERP, customers are implemented as `Partner` records (`Webkul\Partner\Models\Partner`). The system uses a unified partner model where the same entity can represent customers, vendors, suppliers, or other business contacts. In the sales context, partners are specifically filtered and referenced as customers.

### Database Relationships

The sales order system (`Webkul\Sales\Models\Order`) maintains multiple partner references to handle different customer-related addresses and roles:

```mermaid
erDiagram
    PARTNER {
        bigint id PK
        string name
        string email
        string phone
        text street1
        text street2
        string city
        string zip
        bigint country_id FK
        bigint state_id FK
    }
    
    ORDER {
        bigint id PK
        string name
        bigint partner_id FK "Main Customer"
        bigint partner_invoice_id FK "Invoice Address"
        bigint partner_shipping_id FK "Shipping Address"
        bigint commercial_partner_id FK "Commercial Partner"
        bigint order_partner_id FK "Order Partner"
        enum state
        decimal amount_total
    }
    
    ORDER_LINE {
        bigint id PK
        bigint order_id FK
        bigint order_partner_id FK "Line-level Customer"
        bigint product_id FK
        decimal product_qty
        decimal price_unit
    }
    
    PARTNER ||--o{ ORDER : "customer"
    PARTNER ||--o{ ORDER : "invoice_address"
    PARTNER ||--o{ ORDER : "shipping_address"
    PARTNER ||--o{ ORDER : "commercial_partner"
    PARTNER ||--o{ ORDER_LINE : "order_partner"
```

Sources:
- [plugins/webkul/sales/src/Models/Order.php:30-74]()
- [plugins/webkul/sales/src/Models/Order.php:121-159]()
- [plugins/webkul/sales/src/Models/OrderLine.php:31-44]()
- [plugins/webkul/sales/src/Models/OrderLine.php:103-106]()

---

## Customer References in Sales Orders

### Order-Level Customer Fields

The `Order` model maintains five distinct partner references for different purposes:

| Field | Column Name | Purpose | Relationship Method |
|-------|-------------|---------|-------------------|
| Main Customer | `partner_id` | Primary customer for the order | `partner()` |
| Invoice Address | `partner_invoice_id` | Billing contact/address | `partnerInvoice()` |
| Shipping Address | `partner_shipping_id` | Delivery contact/address | `partnerShipping()` |
| Commercial Partner | `commercial_partner_id` | Top-level business entity | Not explicit method |
| Order Partner | `order_partner_id` | Order-level partner reference | Not explicit method |

Sources:
- [plugins/webkul/sales/src/Models/Order.php:36-51]()
- [plugins/webkul/sales/src/Models/Order.php:121-159]()

### Order Line-Level Customer Reference

Each `OrderLine` record (`Webkul\Sales\Models\OrderLine`) also maintains an `order_partner_id` reference. This field is automatically synchronized from the parent order's `partner_id` during order computation:

```mermaid
flowchart TD
    Order["Order<br/>partner_id: 123"]
    ComputeSaleOrder["SaleManager::computeSaleOrder()"]
    OrderLine1["OrderLine 1<br/>order_partner_id: ?"]
    OrderLine2["OrderLine 2<br/>order_partner_id: ?"]
    SyncPartner["Sync order_partner_id<br/>from parent order"]
    
    Order --> ComputeSaleOrder
    ComputeSaleOrder --> OrderLine1
    ComputeSaleOrder --> OrderLine2
    OrderLine1 --> SyncPartner
    OrderLine2 --> SyncPartner
    SyncPartner --> UpdatedLine1["OrderLine 1<br/>order_partner_id: 123"]
    SyncPartner --> UpdatedLine2["OrderLine 2<br/>order_partner_id: 123"]
```

The synchronization occurs in `SaleManager::computeSaleOrder()`.

Sources:
- [plugins/webkul/sales/src/SaleManager.php:95]()
- [plugins/webkul/sales/src/Models/OrderLine.php:36]()
- [plugins/webkul/sales/src/Models/OrderLine.php:103-106]()

---

## Customer Selection in Quotation/Order Creation

### Form Schema Configuration

Customer selection is handled through a `Select` component in the quotation form. The customer field appears in the "General" section of the quotation/order form.

Sources:
- [plugins/webkul/sales/resources/lang/en/filament/clusters/orders/resources/quotation.php:11-21]()

### Customer Data Population on Creation

When a new quotation is created, the system automatically populates all customer-related fields from the selected partner:

```mermaid
flowchart LR
    SelectPartner["User Selects<br/>Partner (ID: 456)"]
    MutateData["CreateQuotation::mutateFormDataBeforeCreate()"]
    FetchPartner["Partner::find(456)"]
    PopulateFields["Populate Customer Fields"]
    
    SelectPartner --> MutateData
    MutateData --> FetchPartner
    FetchPartner --> PopulateFields
    
    PopulateFields --> SetCommercial["commercial_partner_id: 456"]
    PopulateFields --> SetShipping["partner_shipping_id: 456"]
    PopulateFields --> SetInvoice["partner_invoice_id: 456"]
    PopulateFields --> SetOrder["order_partner_id: 456"]
```

The logic in `CreateQuotation::mutateFormDataBeforeCreate()` handles this initialization.

Sources:
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Pages/CreateQuotation.php:42-56]()

---

## Customer Data Flow in Sales Workflows

### Customer Reference Propagation

The `SaleManager` ensures customer references are consistently maintained throughout the order lifecycle. During order computation, customer information cascades from the order to all order lines:

```mermaid
flowchart TD
    Start["SaleManager::computeSaleOrder(order)"]
    IterateLines["Iterate order.lines"]
    SyncFields["Synchronize Customer Fields"]
    
    Start --> IterateLines
    IterateLines --> SyncFields
    
    SyncFields --> SetState["line.state = order.state"]
    SyncFields --> SetSalesman["line.salesman_id = order.user_id"]
    SyncFields --> SetPartner["line.order_partner_id = order.partner_id"]
    SyncFields --> SetInvoiceStatus["line.invoice_status = order.invoice_status"]
    
    SetPartner --> ComputeLine["computeSaleOrderLine(line)"]
    ComputeLine --> SaveLine["line.save()"]
```

Sources:
- [plugins/webkul/sales/src/SaleManager.php:95]()
- [plugins/webkul/sales/src/SaleManager.php:95]()

### Customer in Activity Logging

The `Order` model maintains activity logs that track changes to customer relationships. The logged attributes include `partner.name`, `partnerInvoice.name`, and `partnerShipping.name`.

Sources:
- [plugins/webkul/sales/src/Models/Order.php:76-109]()

---

## Customer Communication Workflows

### Email Communication

The `SaleManager` provides methods for sending quotations and cancellation notices to customers. Customer email addresses are retrieved from the `Partner` model:

```mermaid
flowchart TD
    SendAction["SendByEmailAction<br/>triggered"]
    SelectPartners["User selects<br/>customer partner(s)"]
    SaleManagerSend["SaleManager::sendQuotationOrOrderByEmail()"]
    FetchPartners["Partner::whereIn('id', partners).get()"]
    
    SendAction --> SelectPartners
    SelectPartners --> SaleManagerSend
    SaleManagerSend --> FetchPartners
    
    FetchPartners --> IteratePartners["Iterate each partner"]
    IteratePartners --> CheckEmail{"partner.email<br/>exists?"}
    
    CheckEmail -->|No| AddFailed["Add to failed:<br/>'No email address'"]
    CheckEmail -->|Yes| SendEmail["EmailService::send()"]
    
    SendEmail --> Success["Add to sent"]
    SendEmail --> Error["Add to failed:<br/>error message"]
```

The email sending workflow validates customer email addresses and tracks success/failure.

Sources:
- [plugins/webkul/sales/src/SaleManager.php:95]()
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Actions/SendByEmailAction.php:82-89]()

### Customer Communication Data Structure

When sending emails, the system constructs a payload containing customer information:

```php
$payload = [
    'record_name'    => $record->name,
    'model_name'     => $record->state->getLabel(),
    'subject'        => $data['subject'],
    'description'    => $data['description'],
    'to'             => [
        'address' => $partner->email,  // Customer email from Partner
        'name'    => $partner->name,   // Customer name from Partner
    ],
];
```

Sources:
- [plugins/webkul/sales/src/SaleManager.php:95]()
- [plugins/webkul/sales/src/SaleManager.php:95]()

---

## Customer Integration with Other Modules

### Customer in Inventory Operations

When a sales order is confirmed via `SaleManager::confirmSaleOrder()`, the system applies pull rules to create inventory operations. These operations inherit the customer context through the `sale_order_id` linkage.

Sources:
- [plugins/webkul/sales/src/SaleManager.php:64-77]()
- [plugins/webkul/sales/src/SaleManager.php:95]()
- [plugins/webkul/sales/src/SaleManager.php:95]()

### Customer in Accounting/Invoicing

Sales orders generate accounting moves (invoices) that reference the customer partner. The `SaleManager::createAccountMove()` method transfers customer information to the invoice:

```mermaid
graph LR
    Order["Order<br/>partner_id: 123<br/>partner_invoice_id: 123<br/>fiscal_position_id: 5<br/>payment_term_id: 2"]
    CreateInvoice["SaleManager::createAccountMove()"]
    AccountMove["AccountMove<br/>(OUT_INVOICE)<br/>partner_id: 123<br/>fiscal_position_id: 5<br/>invoice_payment_term_id: 2"]
    
    Order --> CreateInvoice
    CreateInvoice --> AccountMove
```

Sources:
- [plugins/webkul/sales/src/SaleManager.php:95]()

---

## Customer Query and Filtering

### Partner Selection UI Components

The system uses Filament's `Select` component configured to query partners. The partner selection includes multiple partner selection for email actions, searchable interfaces, and preloaded options.

Sources:
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Actions/SendByEmailAction.php:54-59]()
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Actions/CancelQuotationAction.php:72-78]()

---

## Customer Display in Order Views

### Table Columns

In the quotation/order list tables, customer information is displayed through the `customer` column mapped to `Order.partner`.

Sources:
- [plugins/webkul/sales/resources/lang/en/filament/clusters/orders/resources/quotation.php:174-188]()

### Infolist Entries

In the quotation/order detail view, customer information is displayed in the "General" section.

Sources:
- [plugins/webkul/sales/resources/lang/en/filament/clusters/orders/resources/quotation.php:273-284]()

---

## Customer-Specific Computed Fields

### Invoice Status Calculation

The system tracks invoice status at the order level based on line-level statuses. Customer-related payment terms and fiscal positions influence how invoices are generated and tracked.

Sources:
- [plugins/webkul/sales/src/SaleManager.php:95]()

### Delivery Status Tracking

Delivery status computation affects customer order fulfillment visibility throughout the sales lifecycle.

Sources:
- [plugins/webkul/sales/src/SaleManager.php:95]()

---

## Summary

Customer management in the sales module leverages the unified `Partner` entity model with specific filtering and relationships for sales contexts. Key aspects include:

1. **Multi-Reference Architecture**: Orders maintain separate partner references for customer, invoice address, shipping address, and commercial partner roles.
2. **Automatic Synchronization**: Customer references cascade from orders to order lines during computation.
3. **Communication Integration**: Customer email addresses from partner records enable quotation and cancellation notifications.
4. **Cross-Module Integration**: Customer context flows into inventory operations and accounting moves.
5. **UI Consistency**: Partner selection components provide searchable, preloaded interfaces for customer selection.

The customer management system is tightly integrated with the `SaleManager` facade, which orchestrates all customer-related data flow throughout the sales lifecycle.

Primary Implementation Files:
- [plugins/webkul/sales/src/Models/Order.php]()
- [plugins/webkul/sales/src/Models/OrderLine.php]()
- [plugins/webkul/sales/src/SaleManager.php]()
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/]()

---

# Page: Sales Settings and Dashboards

# Sales Settings and Dashboards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/accounts/database/migrations/2025_12_16_074557_add_journal_id_in_accounts_accounts_move_reversals_table.php](plugins/webkul/accounts/database/migrations/2025_12_16_074557_add_journal_id_in_accounts_accounts_move_reversals_table.php)
- [plugins/webkul/purchases/resources/lang/ar/filament/admin/widgets/purchase-dashboard.php](plugins/webkul/purchases/resources/lang/ar/filament/admin/widgets/purchase-dashboard.php)
- [plugins/webkul/purchases/resources/lang/en/filament/admin/widgets/purchase-dashboard.php](plugins/webkul/purchases/resources/lang/en/filament/admin/widgets/purchase-dashboard.php)
- [plugins/webkul/purchases/resources/lang/es/filament/admin/widgets/purchase-dashboard.php](plugins/webkul/purchases/resources/lang/es/filament/admin/widgets/purchase-dashboard.php)
- [plugins/webkul/purchases/resources/lang/fr/filament/admin/widgets/purchase-dashboard.php](plugins/webkul/purchases/resources/lang/fr/filament/admin/widgets/purchase-dashboard.php)
- [plugins/webkul/purchases/resources/lang/pt_BR/filament/admin/widgets/purchase-dashboard.php](plugins/webkul/purchases/resources/lang/pt_BR/filament/admin/widgets/purchase-dashboard.php)
- [plugins/webkul/purchases/src/Filament/Admin/Pages/Purchases.php](plugins/webkul/purchases/src/Filament/Admin/Pages/Purchases.php)
- [plugins/webkul/purchases/src/Filament/Admin/Widgets/TopPurchasedProductsWidget.php](plugins/webkul/purchases/src/Filament/Admin/Widgets/TopPurchasedProductsWidget.php)
- [plugins/webkul/purchases/src/Filament/Admin/Widgets/TopVendorsWidget.php](plugins/webkul/purchases/src/Filament/Admin/Widgets/TopVendorsWidget.php)
- [plugins/webkul/sales/database/settings/2025_02_05_094022_create_sales_product_settings.php](plugins/webkul/sales/database/settings/2025_02_05_094022_create_sales_product_settings.php)
- [plugins/webkul/sales/database/settings/2025_02_05_094025_create_sales_price_settings.php](plugins/webkul/sales/database/settings/2025_02_05_094025_create_sales_price_settings.php)
- [plugins/webkul/sales/database/settings/2025_02_05_095000_create_sales_invoice_settings.php](plugins/webkul/sales/database/settings/2025_02_05_095000_create_sales_invoice_settings.php)
- [plugins/webkul/sales/database/settings/2025_02_05_095005_create_sales_quotation_and_order_settings.php](plugins/webkul/sales/database/settings/2025_02_05_095005_create_sales_quotation_and_order_settings.php)
- [plugins/webkul/sales/resources/lang/en/filament/clusters/settings/pages/manage-invoice.php](plugins/webkul/sales/resources/lang/en/filament/clusters/settings/pages/manage-invoice.php)
- [plugins/webkul/sales/resources/lang/en/filament/clusters/settings/pages/manage-pricing.php](plugins/webkul/sales/resources/lang/en/filament/clusters/settings/pages/manage-pricing.php)
- [plugins/webkul/sales/resources/lang/en/filament/clusters/settings/pages/manage-products.php](plugins/webkul/sales/resources/lang/en/filament/clusters/settings/pages/manage-products.php)
- [plugins/webkul/sales/resources/lang/en/filament/clusters/settings/pages/manage-quotation-and-order.php](plugins/webkul/sales/resources/lang/en/filament/clusters/settings/pages/manage-quotation-and-order.php)
- [plugins/webkul/sales/resources/lang/en/filament/pages/sales-dashboard.php](plugins/webkul/sales/resources/lang/en/filament/pages/sales-dashboard.php)
- [plugins/webkul/sales/src/Filament/Clusters/Settings/Pages/ManageInvoice.php](plugins/webkul/sales/src/Filament/Clusters/Settings/Pages/ManageInvoice.php)
- [plugins/webkul/sales/src/Filament/Clusters/Settings/Pages/ManagePricing.php](plugins/webkul/sales/src/Filament/Clusters/Settings/Pages/ManagePricing.php)
- [plugins/webkul/sales/src/Filament/Clusters/Settings/Pages/ManageProducts.php](plugins/webkul/sales/src/Filament/Clusters/Settings/Pages/ManageProducts.php)
- [plugins/webkul/sales/src/Filament/Clusters/Settings/Pages/ManageQuotationAndOrder.php](plugins/webkul/sales/src/Filament/Clusters/Settings/Pages/ManageQuotationAndOrder.php)
- [plugins/webkul/sales/src/Filament/Pages/SalesDashboard.php](plugins/webkul/sales/src/Filament/Pages/SalesDashboard.php)
- [plugins/webkul/sales/src/Filament/Widgets/SalesPersonPerformanceChart.php](plugins/webkul/sales/src/Filament/Widgets/SalesPersonPerformanceChart.php)
- [plugins/webkul/sales/src/Filament/Widgets/TopProductsTable.php](plugins/webkul/sales/src/Filament/Widgets/TopProductsTable.php)
- [plugins/webkul/sales/src/Filament/Widgets/TopSalesOrdersTable.php](plugins/webkul/sales/src/Filament/Widgets/TopSalesOrdersTable.php)
- [plugins/webkul/sales/src/Settings/InvoiceSettings.php](plugins/webkul/sales/src/Settings/InvoiceSettings.php)
- [plugins/webkul/sales/src/Settings/PriceSettings.php](plugins/webkul/sales/src/Settings/PriceSettings.php)
- [plugins/webkul/sales/src/Settings/ProductSettings.php](plugins/webkul/sales/src/Settings/ProductSettings.php)

</details>



This page documents section **4.4** of the AureusERP codebase, covering the sales settings pages (products, pricing, invoicing, quotations & orders) and the sales dashboard widgets (revenue metrics, top customers/products, performance charts, and sales tables).

---

## 1. Sales Settings Pages Architecture

Sales settings are implemented as Filament `SettingsPage` components [plugins/webkul/sales/src/Filament/Clusters/Settings/Pages/ManageQuotationAndOrder.php:15]() under the central `Settings` cluster [plugins/webkul/sales/src/Filament/Clusters/Settings/Pages/ManageQuotationAndOrder.php:29](). Each settings page binds to a dedicated settings class managed via Laravel's spatie-laravel-settings persistence layer, backed by database settings migrations. 

The configuration sections include:
- **Product Settings (`ManageProducts`)**: Manages product variants, units of measure (UOM), packagings, and price lists [plugins/webkul/sales/src/Filament/Clusters/Settings/Pages/ManageProducts.php:57-68]().
- **Quotation and Order Settings (`ManageQuotationAndOrder`)**: Configures default quotation validity periods and locks confirmed sales [plugins/webkul/sales/src/Filament/Clusters/Settings/Pages/ManageQuotationAndOrder.php:57-67]().
- **Pricing Settings (`ManagePricing`)**: Enables or disables discounts and margins [plugins/webkul/sales/src/Filament/Clusters/Settings/Pages/ManagePricing.php:56-61]().
- **Invoice Settings (`ManageInvoice`)**: Configures invoice policies (e.g., ordering vs. delivery policy via `InvoicePolicy`) [plugins/webkul/sales/src/Filament/Clusters/Settings/Pages/ManageInvoice.php:57-62]().

```mermaid
graph TD
    SettingsCluster["Webkul\Support\Filament\Clusters\Settings"] --> ManageProducts["ManageProducts (ProductSettings)"]
    SettingsCluster --> ManageQuotationAndOrder["ManageQuotationAndOrder (QuotationAndOrderSettings)"]
    SettingsCluster --> ManagePricing["ManagePricing (PriceSettings)"]
    SettingsCluster --> ManageInvoice["ManageInvoice (InvoiceSettings)"]

    ManageProducts --> ProductSettingsModel["Webkul\Product\Settings\ProductSettings"]
    ManageQuotationAndOrder --> QuotationSettingsModel["Webkul\Sale\Settings\QuotationAndOrderSettings"]
    ManagePricing --> PriceSettingsModel["Webkul\Sale\Settings\PriceSettings"]
    ManageInvoice --> InvoiceSettingsModel["Webkul\Sale\Settings\InvoiceSettings"]

    classDef code font-family:monospace,background:#f4f4f4;
    class SettingsCluster,ManageProducts,ManageQuotationAndOrder,ManagePricing,ManageInvoice code;
```

*Sources:*
- [plugins/webkul/sales/src/Filament/Clusters/Settings/Pages/ManageQuotationAndOrder.php:1-70]()
- [plugins/webkul/sales/src/Filament/Clusters/Settings/Pages/ManageInvoice.php:1-65]()
- [plugins/webkul/sales/src/Filament/Clusters/Settings/Pages/ManagePricing.php:1-64]()
- [plugins/webkul/sales/src/Filament/Clusters/Settings/Pages/ManageProducts.php:1-74]()

---

## 2. Sales Dashboard & Filtering System

The `SalesDashboard` extends Filament’s base dashboard [plugins/webkul/sales/src/Filament/Pages/SalesDashboard.php:30]() and utilizes the `HasFiltersForm` trait [plugins/webkul/sales/src/Filament/Pages/SalesDashboard.php:32]() alongside `HasPageShield` [plugins/webkul/sales/src/Filament/Pages/SalesDashboard.php:33]() to enforce `page_sale_sales_dashboard` permissions [plugins/webkul/sales/src/Filament/Pages/SalesDashboard.php:37-40]().

### Filters Form Schema
The dashboard header exposes a multi-column filter section (`filtersForm`) supporting date range bounds, country selection, product filtering, category filtering, team selection, and salesperson assignment [plugins/webkul/sales/src/Filament/Pages/SalesDashboard.php:57-104](). These filter states are injected into all underlying dashboard widgets via traits like `HasSaleDashboardFilters`.

```mermaid
sequenceDiagram
    participant User as Admin User
    participant Dashboard as SalesDashboard
    participant Form as filtersForm (Schema)
    participant Widget as Widget (e.g. TopProductsTable)

    User->>Dashboard: Access /admin/sales
    Dashboard->>Form: Render filter inputs (Date, Country, Product, Category, Team, SalesPerson)
    User->>Form: Apply filter criteria
    Form->>Dashboard: Refresh Livewire state
    Dashboard->>Widget: Query datasets with applied filters
    Widget--Render-->User: Display updated metrics and tables
```

*Sources:*
- [plugins/webkul/sales/src/Filament/Pages/SalesDashboard.php:1-133]()
- [plugins/webkul/sales/resources/lang/en/filament/pages/sales-dashboard.php:1-17]()

---

## 3. Sales Dashboard Widgets

The dashboard orchestrates an array of overview statistics, charts, and record tables [plugins/webkul/sales/src/Filament/Pages/SalesDashboard.php:120-132](). 

| Widget Class | Type | Description |
| :--- | :--- | :--- |
| `SaleStatsOverview` | KPI Metrics | High-level summary of total sales, quotation conversion rates, and revenue metrics. |
| `MonthlySalesChart` | Line/Bar Chart | Visualizes chronological revenue trends over monthly periods. |
| `RevenueByCategoryChart` | Donut/Pie Chart | Categorizes total sales volume by product category. |
| `SalesPersonPerformanceChart` | Bar Chart | Aggregates individual salesperson revenue contribution [plugins/webkul/sales/src/Filament/Widgets/SalesPersonPerformanceChart.php:10-70](). |
| `TopProductsTable` | Table Widget | Renders highest-grossing products with custom HTML share bars [plugins/webkul/sales/src/Filament/Widgets/TopProductsTable.php:14-95](). |
| `TopCustomersTable` | Table Widget | Lists primary key client partners generating maximum revenue. |
| `TopSalesOrdersTable` | Table Widget | Displays highest-value confirmed orders with delivery and invoice status badges [plugins/webkul/sales/src/Filament/Widgets/TopSalesOrdersTable.php:16-81](). |
| `TopQuotationsTable` | Table Widget | Tracks high-value pending quotations and proposals. |

### Top Products Table Implementation Details
`TopProductsTable` extends `TableWidget` [plugins/webkul/sales/src/Filament/Widgets/TopProductsTable.php:8]() and calculates relative revenue distribution using a custom `shareBar()` helper method that outputs inline HTML progress bars scaled against the peak revenue product [plugins/webkul/sales/src/Filament/Widgets/TopProductsTable.php:85-94]().

```mermaid
classDiagram
    class BaseDashboard {
        +filtersForm(Schema $schema)
        +getWidgets()
    }
    class SalesDashboard {
        #static string $routePath
        +getPagePermission()
        +getWidgets()
    }
    class TopProductsTable {
        #getTableQuery()
        #getTableColumns()
        #shareBar(float $revenue)
    }
    class TopSalesOrdersTable {
        #getTableQuery()
        #getTableColumns()
    }
    class SalesPersonPerformanceChart {
        #getData()
        #getOptions()
    }

    BaseDashboard <|-- SalesDashboard
    SalesDashboard --> TopProductsTable : renders
    SalesDashboard --> TopSalesOrdersTable : renders
    SalesDashboard --> SalesPersonPerformanceChart : renders

    classDef code font-family:monospace,background:#f4f4f4;
    class BaseDashboard,SalesDashboard,TopProductsTable,TopSalesOrdersTable,SalesPersonPerformanceChart code;
```

*Sources:*
- [plugins/webkul/sales/src/Filament/Pages/SalesDashboard.php:1-133]()
- [plugins/webkul/sales/src/Filament/Widgets/TopProductsTable.php:1-95]()
- [plugins/webkul/sales/src/Filament/Widgets/TopSalesOrdersTable.php:1-81]()
- [plugins/webkul/sales/src/Filament/Widgets/SalesPersonPerformanceChart.php:1-70]()

---

# Page: Purchasing Management

# Purchasing Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/purchases/resources/lang/ar/filament/admin/clusters/orders/resources/order.php](plugins/webkul/purchases/resources/lang/ar/filament/admin/clusters/orders/resources/order.php)
- [plugins/webkul/purchases/resources/lang/en/filament/admin/clusters/configurations/resources/vendor-price.php](plugins/webkul/purchases/resources/lang/en/filament/admin/clusters/configurations/resources/vendor-price.php)
- [plugins/webkul/purchases/resources/lang/en/filament/admin/clusters/orders/resources/order.php](plugins/webkul/purchases/resources/lang/en/filament/admin/clusters/orders/resources/order.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource/Pages/ManageReceipts.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource/Pages/ManageReceipts.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseOrderReceiptResource.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseOrderReceiptResource.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseOrderResource.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseOrderResource.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/QuotationBillResource.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/QuotationBillResource.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/QuotationReceiptResource.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/QuotationReceiptResource.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/QuotationResource.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/QuotationResource.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderDeliveryResource.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderDeliveryResource.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderDeliveryResource/Pages/EditDelivery.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderDeliveryResource/Pages/EditDelivery.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderDeliveryResource/Pages/ManageMoves.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderDeliveryResource/Pages/ManageMoves.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderDeliveryResource/Pages/ViewDelivery.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderDeliveryResource/Pages/ViewDelivery.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderInvoiceResource.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderInvoiceResource.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderInvoiceResource/Pages/EditInvoice.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderInvoiceResource/Pages/EditInvoice.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderInvoiceResource/Pages/ManagePayments.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderInvoiceResource/Pages/ManagePayments.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderInvoiceResource/Pages/ViewInvoice.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderInvoiceResource/Pages/ViewInvoice.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderResource/Pages/ManageDeliveries.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderResource/Pages/ManageDeliveries.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderResource/Pages/ManageInvoices.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderResource/Pages/ManageInvoices.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationDeliveryResource.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationDeliveryResource.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationInvoiceResource.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationInvoiceResource.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Pages/ManageDeliveries.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Pages/ManageDeliveries.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Pages/ManageInvoices.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Pages/ManageInvoices.php)

</details>



The Purchasing Management module handles the complete procurement lifecycle within AureusERP, spanning from purchase agreements (requisitions) and vendor price lists to purchase orders, inventory receipts, and vendor bills. This document provides a high-level overview of the purchasing subsystem, its core workflows, and how it integrates with inventory and financial accounting.

For deep technical details, implementation specifics, and code-level walkthroughs, refer to the dedicated child pages:
- [Purchase Orders](#5.1)
- [Vendor Management](#5.2)
- [Purchase Agreements](#5.3)

---

## Overview of the Purchase Cycle

The procurement process orchestrates interactions across purchasing, inventory, and accounting plugins. The lifecycle begins with purchase agreements or direct quotations, transitions into confirmed purchase orders, generates inventory receipts upon delivery, and culminates in vendor bill reconciliation.

```mermaid
graph LR
    PA["Requisition<br/>(Purchase Agreement)"] -->|"Convert / Copy"| PO["Order<br/>(Purchase Order)"]
    PO -->|"DRAFT → SENT → PURCHASE"| Confirmed["Confirmed Order"]
    Confirmed -->|"Generate"| Receipt["Operation<br/>(Inventory Receipt)"]
    Confirmed -->|"Generate"| Bill["AccountMove<br/>(IN_INVOICE)"]
    Receipt -->|"Update Stock"| Stock["ProductQuantity"]
    Bill -->|"Payment"| Paid["Paid Bill"]
    
    Vendor["Partner<br/>(sub_type: supplier)"] -.->|"Supplies via Price List"| PO
    Product["Product"] -.->|"Line Items"| PO
```

**Core Models and Resources:**
- `Order` ([plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource.php]()) — Base model for Requests for Quotation (RFQs) and Purchase Orders.
- `Requisition` ([plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/QuotationResource.php]()) — Framework agreements and blanket orders.
- `Partner` — Vendor entities supplying goods and services.
- `AccountMove` — Vendor bills (`IN_INVOICE`) generated from purchase orders.
- `Operation` — Incoming inventory receipts fulfilling order lines.

Sources: [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource.php:1-50](), [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/QuotationResource.php:1-45]()

---

## 5.1 Purchase Orders

Purchase orders represent binding agreements with vendors to procure goods or services. Managed primarily through `OrderResource`, `QuotationResource`, and `PurchaseOrderResource`, orders follow a strictly governed state machine (`DRAFT` → `SENT` → `PURCHASE` → `DONE` / `CANCELED`).

Key aspects covered in the child page include:
- **Order Resource Structure:** Form schemas, product repeaters, pricing calculations, and summary components.
- **State Flow & Actions:** Transitioning between draft, sent, purchased, and locked states using actions like `ConfirmAction` and cancellation handlers.
- **Inventory and Accounting Integration:** Generating inventory receipts (`QuotationReceiptResource`) and vendor bills (`ManageBills`).

For detailed documentation, implementation patterns, and workflows, see [Purchase Orders](#5.1).

Sources: [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource.php:1-71](), [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseOrderResource.php:1-40]()

---

## 5.2 Vendor Management

Vendors are modeled as specialized `Partner` entities within AureusERP, distinguished by supplier attributes and price lists. The system tracks vendor-specific product codes, lead times, minimum purchase quantities (`min_qty`), and currency-specific pricing structures.

Key aspects covered in the child page include:
- **Partner & Supplier Configuration:** Managing vendor profiles, addresses, and contacts across purchasing and accounting clusters.
- **Vendor Price Lists:** Supplier information mapping products to vendors with validity dates, discounts, and volume thresholds.
- **Cross-Cluster Relationships:** How vendor data flows into purchase orders and invoice matching.

For detailed documentation, database schema definitions, and vendor configuration guides, see [Vendor Management](#5.2).

Sources: [plugins/webkul/purchases/resources/lang/en/filament/admin/clusters/configurations/resources/vendor-price.php:1-60]()

---

## 5.3 Purchase Agreements

Purchase Agreements (Requisitions) allow organizations to negotiate long-term terms or blanket orders with vendors before issuing individual purchase orders. The `PurchaseAgreementResource` manages these framework contracts, enabling streamlined line copying and RFQ conversion.

Key aspects covered in the child page include:
- **Requisition Models:** Managing `Requisition` records and `RequisitionLine` items.
- **Agreement Types:** Differentiating between blanket orders and competitive bidding processes.
- **Conversion Workflows:** Transforming agreement lines into active purchase orders.

For detailed documentation, state transitions, and form configurations, see [Purchase Agreements](#5.3).

Sources: [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/QuotationResource.php:65-77]()

---

# Page: Purchase Orders

# Purchase Orders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/DeliveryResource/Pages/CreateDelivery.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/DeliveryResource/Pages/CreateDelivery.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/DeliveryResource/Pages/EditDelivery.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/DeliveryResource/Pages/EditDelivery.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/DeliveryResource/Pages/ViewDelivery.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/DeliveryResource/Pages/ViewDelivery.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/DropshipResource/Pages/CreateDropship.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/DropshipResource/Pages/CreateDropship.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/DropshipResource/Pages/EditDropship.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/DropshipResource/Pages/EditDropship.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/DropshipResource/Pages/ViewDropship.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/DropshipResource/Pages/ViewDropship.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/InternalResource/Pages/CreateInternal.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/InternalResource/Pages/CreateInternal.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/InternalResource/Pages/EditInternal.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/InternalResource/Pages/EditInternal.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/InternalResource/Pages/ViewInternal.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/InternalResource/Pages/ViewInternal.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/ReceiptResource/Pages/CreateReceipt.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/ReceiptResource/Pages/CreateReceipt.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/ReceiptResource/Pages/EditReceipt.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/ReceiptResource/Pages/EditReceipt.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/ReceiptResource/Pages/ViewReceipt.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/ReceiptResource/Pages/ViewReceipt.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/ScrapResource/Pages/CreateScrap.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/ScrapResource/Pages/CreateScrap.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/ScrapResource/Pages/EditScrap.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/ScrapResource/Pages/EditScrap.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/ScrapResource/Pages/ViewScrap.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/ScrapResource/Pages/ViewScrap.php)
- [plugins/webkul/inventories/src/Http/Controllers/API/V1/QuantityController.php](plugins/webkul/inventories/src/Http/Controllers/API/V1/QuantityController.php)
- [plugins/webkul/inventories/src/Http/Controllers/API/V1/ScrapController.php](plugins/webkul/inventories/src/Http/Controllers/API/V1/ScrapController.php)
- [plugins/webkul/inventories/src/InventoryManager.php](plugins/webkul/inventories/src/InventoryManager.php)
- [plugins/webkul/inventories/src/InventoryServiceProvider.php](plugins/webkul/inventories/src/InventoryServiceProvider.php)
- [plugins/webkul/inventories/src/Models/Location.php](plugins/webkul/inventories/src/Models/Location.php)
- [plugins/webkul/inventories/src/Models/Move.php](plugins/webkul/inventories/src/Models/Move.php)
- [plugins/webkul/inventories/src/Models/MoveLine.php](plugins/webkul/inventories/src/Models/MoveLine.php)
- [plugins/webkul/inventories/src/Models/Operation.php](plugins/webkul/inventories/src/Models/Operation.php)
- [plugins/webkul/inventories/src/Models/ProductQuantity.php](plugins/webkul/inventories/src/Models/ProductQuantity.php)
- [plugins/webkul/inventories/src/Models/Scrap.php](plugins/webkul/inventories/src/Models/Scrap.php)
- [plugins/webkul/inventories/tests/Feature/Workflows/OperationChangeTest.php](plugins/webkul/inventories/tests/Feature/Workflows/OperationChangeTest.php)
- [plugins/webkul/manufacturing/src/ManufacturingServiceProvider.php](plugins/webkul/manufacturing/src/ManufacturingServiceProvider.php)
- [plugins/webkul/manufacturing/src/Models/Warehouse.php](plugins/webkul/manufacturing/src/Models/Warehouse.php)
- [plugins/webkul/purchases/resources/lang/ar/filament/admin/clusters/orders/resources/order/actions/send-email.php](plugins/webkul/purchases/resources/lang/ar/filament/admin/clusters/orders/resources/order/actions/send-email.php)
- [plugins/webkul/purchases/resources/lang/ar/filament/admin/clusters/orders/resources/order/actions/send-po-email.php](plugins/webkul/purchases/resources/lang/ar/filament/admin/clusters/orders/resources/order/actions/send-po-email.php)
- [plugins/webkul/purchases/resources/lang/en/filament/admin/clusters/orders/resources/order/actions/send-email.php](plugins/webkul/purchases/resources/lang/en/filament/admin/clusters/orders/resources/order/actions/send-email.php)
- [plugins/webkul/purchases/resources/lang/en/filament/admin/clusters/orders/resources/order/actions/send-po-email.php](plugins/webkul/purchases/resources/lang/en/filament/admin/clusters/orders/resources/order/actions/send-po-email.php)
- [plugins/webkul/purchases/resources/lang/es/filament/admin/clusters/orders/resources/order/actions/send-email.php](plugins/webkul/purchases/resources/lang/es/filament/admin/clusters/orders/resources/order/actions/send-email.php)
- [plugins/webkul/purchases/resources/lang/es/filament/admin/clusters/orders/resources/order/actions/send-po-email.php](plugins/webkul/purchases/resources/lang/es/filament/admin/clusters/orders/resources/order/actions/send-po-email.php)
- [plugins/webkul/purchases/resources/lang/fr/filament/admin/clusters/orders/resources/order/actions/send-email.php](plugins/webkul/purchases/resources/lang/fr/filament/admin/clusters/orders/resources/order/actions/send-email.php)
- [plugins/webkul/purchases/resources/lang/fr/filament/admin/clusters/orders/resources/order/actions/send-po-email.php](plugins/webkul/purchases/resources/lang/fr/filament/admin/clusters/orders/resources/order/actions/send-po-email.php)
- [plugins/webkul/purchases/resources/lang/pt_BR/filament/admin/clusters/orders/resources/order/actions/send-email.php](plugins/webkul/purchases/resources/lang/pt_BR/filament/admin/clusters/orders/resources/order/actions/send-email.php)
- [plugins/webkul/purchases/resources/lang/pt_BR/filament/admin/clusters/orders/resources/order/actions/send-po-email.php](plugins/webkul/purchases/resources/lang/pt_BR/filament/admin/clusters/orders/resources/order/actions/send-po-email.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource/Actions/ConfirmAction.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource/Actions/ConfirmAction.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource/Actions/SendEmailAction.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource/Actions/SendEmailAction.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource/Actions/SendPOEmailAction.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource/Actions/SendPOEmailAction.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource/Pages/CreateOrder.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource/Pages/CreateOrder.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource/Pages/EditOrder.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource/Pages/EditOrder.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource/Pages/ViewOrder.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource/Pages/ViewOrder.php)
- [plugins/webkul/purchases/src/Models/OrderLine.php](plugins/webkul/purchases/src/Models/OrderLine.php)
- [plugins/webkul/purchases/src/PurchaseOrder.php](plugins/webkul/purchases/src/PurchaseOrder.php)
- [plugins/webkul/purchases/src/PurchaseServiceProvider.php](plugins/webkul/purchases/src/PurchaseServiceProvider.php)
- [plugins/webkul/sales/src/SaleManager.php](plugins/webkul/sales/src/SaleManager.php)
- [plugins/webkul/sales/src/SaleServiceProvider.php](plugins/webkul/sales/src/SaleServiceProvider.php)

</details>



## Purpose and Scope

This document details the technical implementation of the Purchase Order subsystem in AureusERP, managed through the `purchases` plugin (`Webkul\Purchase`). Purchase Orders (POs) serve as official procurement documents tracking supplier commitments, goods receipts via inventory integration, and vendor billing via the accounting subsystem.

Sources: [plugins/webkul/purchases/src/PurchaseServiceProvider.php:37-41]()

## Purchase Order Lifecycle and State Machine

Purchase orders transition through a strict state machine managed by `OrderWorkflow` and exposed via the `purchase_order` facade (`Webkul\Purchase\PurchaseOrder`).

```mermaid
stateDiagram-v2
    direction LR
    
    [*] --> DRAFT: "createOrder"
    DRAFT --> SENT: "sendRFQ / sendPurchaseOrder"
    SENT --> PURCHASE: "ConfirmAction / confirmPurchaseOrder"
    PURCHASE --> DONE: "All items received & billed"
    DRAFT --> CANCELLED: "cancelPurchaseOrder"
    SENT --> CANCELLED: "cancelPurchaseOrder"
    PURCHASE --> CANCELLED: "cancelPurchaseOrder"
    CANCELLED --> [*]
    DRAFT --> SENT: "backToDraft / unlockPurchaseOrder"
    DONE --> [*]

    note right of DRAFT
      Initial RFQ state (`OrderWorkflow::class`)
    end note
    
    note right of SENT
      Sent to vendor via `DocumentGenerator`
    end note
    
    note right of PURCHASE
      Confirmed order; inventory receipts planned
    end note
    
    note right of DONE
      Fully completed order cycle
    end note
```

Sources: [plugins/webkul/purchases/src/PurchaseOrder.php:14-72]()

## Core Components and Data Structure

The purchase order architecture centers around the `Order` and `OrderLine` models, tightly integrated with inventory receipt planners and accounting billers.

```mermaid
classDiagram
    class PurchaseOrderFacade {
        <<facade>>
        +sendRFQ(Order record, array data)
        +confirmPurchaseOrder(Order record)
        +cancelPurchaseOrder(Order record)
        +createPurchaseOrderBill(Order record)
    }

    class OrderWorkflow {
        +confirm(Order record)
        +cancel(Order record)
        +backToDraft(Order record)
        +lock(Order record)
    }

    class ReceiptPlanner {
        +syncFromLines(Collection lines)
        +procuredQuantity(OrderLine line)
        +outgoingAndIncomingMoves(OrderLine line)
    }

    class Biller {
        +createBill(Order record)
    }

    class Order {
        +state: OrderState
        +partner_id: int
        +date_order: datetime
        +date_planned: datetime
        +amount_untaxed: float
        +amount_tax: float
        +amount_total: float
    }

    class OrderLine {
        +order_id: int
        +product_id: int
        +qty: float
        +price_unit: float
        +price_subtotal: float
    }

    PurchaseOrderFacade --> OrderWorkflow: delegates
    PurchaseOrderFacade --> ReceiptPlanner: delegates
    PurchaseOrderFacade --> Biller: delegates
    Order "1" *-- "many" OrderLine: contains
```

Sources: [plugins/webkul/purchases/src/PurchaseOrder.php:14-130]()

## OrderResource and Filament UI Architecture

Purchase orders are managed inside the admin panel via `OrderResource`, which configures the underlying List, Create, Edit, and View pages.

```mermaid
graph TD
    subgraph "Code Entity Space"
        OrderResource["OrderResource"]
        ListOrders["ListOrders Page"]
        CreateOrder["CreateOrder Page"]
        EditOrder["EditOrder Page"]
        ViewOrder["ViewOrder Page"]
        ConfirmAction["ConfirmAction"]
        ReceiptPlanner["ReceiptPlanner"]
        CreateBillAction["CreateBillAction"]
        SendPOEmailAction["SendPOEmailAction"]
    end

    OrderResource --> ListOrders
    OrderResource --> CreateOrder
    OrderResource --> EditOrder
    OrderResource --> ViewOrder
    
    EditOrder --> ConfirmAction
    EditOrder --> CreateBillAction
    EditOrder --> SendPOEmailAction
    ConfirmAction --> ReceiptPlanner
```

Sources: [plugins/webkul/purchases/src/PurchaseOrder.php:29-79]()

## ConfirmAction and ReceiptPlanner

When an order is confirmed via `ConfirmAction` (invoking `OrderWorkflow::confirm()`), the system triggers the inventory receipt pipeline through `ReceiptPlanner`. 

- **Receipt Planning**: `ReceiptPlanner::syncFromLines()` evaluates order lines and automatically provisions inbound warehouse operations (Receipts) via inventory rules and procurement routes.
- **Quantity Tracking**: `ReceiptPlanner::procuredQuantity()` and `ReceiptPlanner::outgoingAndIncomingMoves()` bridge the purchase lines with inventory move records (`Webkul\Inventory\Models\Move`).

Sources: [plugins/webkul/purchases/src/PurchaseOrder.php:44-47](), [plugins/webkul/purchases/src/PurchaseOrder.php:101-114]()

## Email and Print Actions

Communication with vendors is handled by document generation and mailer services:
- **PDF Generation**: `DocumentGenerator` builds Request for Quotation (RFQ) and Purchase Order PDFs (`requestForQuotationPdf` and `purchaseOrderPdf`).
- **Email Dispatch**: Actions like `SendPOEmailAction` and `SendEmailAction` utilize filament mail bindings and template renderers to transmit order notifications to vendor partner records.

Sources: [plugins/webkul/purchases/src/PurchaseOrder.php:116-124]()

## Bill Creation and Accounting Integration

Once products are received or upon agreement terms, vendor bills can be created via `Biller::createBill()` (exposed as `CreateBillAction`).

```mermaid
graph TD
    subgraph "Code Entity Space"
        Order["Order model"]
        Biller["Webkul\\Purchase\\Services\\Biller"]
        AccountMove["Webkul\\Account\\Models\\Move"]
        OrderCalculator["Webkul\\Purchase\\Services\\OrderCalculator"]
    end

    Order -->|"Calls createBill()"| Biller
    Biller -->|"Generates IN_INVOICE type"| AccountMove
    Biller -->|"Triggers recompute"| OrderCalculator
    OrderCalculator -->|"Updates invoice_status"| Order
```

- **Bill Generation**: `Biller` constructs an `AccountMove` of type vendor bill (`IN_INVOICE`), copying line items, taxes, and pricing units from the `Order`.
- **Status Synchronization**: Following bill creation, `OrderCalculator::recompute()` recalculates the order's financial totals and updates `invoice_status`.

Sources: [plugins/webkul/purchases/src/PurchaseOrder.php:74-79](), [plugins/webkul/purchases/src/PurchaseOrder.php:126-129]()

---

# Page: Vendor Management

# Vendor Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/accounts/src/Filament/Resources/PartnerResource/Schemas/AccountPartnerSchema.php](plugins/webkul/accounts/src/Filament/Resources/PartnerResource/Schemas/AccountPartnerSchema.php)
- [plugins/webkul/accounts/src/Filament/Resources/ProductCategoryResource.php](plugins/webkul/accounts/src/Filament/Resources/ProductCategoryResource.php)
- [plugins/webkul/accounts/src/Models/Category.php](plugins/webkul/accounts/src/Models/Category.php)
- [plugins/webkul/accounts/src/Models/Partner.php](plugins/webkul/accounts/src/Models/Partner.php)
- [plugins/webkul/accounts/src/Models/Product.php](plugins/webkul/accounts/src/Models/Product.php)
- [plugins/webkul/accounts/tests/Feature/Filament/BillResourceTest.php](plugins/webkul/accounts/tests/Feature/Filament/BillResourceTest.php)
- [plugins/webkul/accounts/tests/Feature/Filament/CreditNoteResourceTest.php](plugins/webkul/accounts/tests/Feature/Filament/CreditNoteResourceTest.php)
- [plugins/webkul/accounts/tests/Feature/Filament/InvoiceResourceTest.php](plugins/webkul/accounts/tests/Feature/Filament/InvoiceResourceTest.php)
- [plugins/webkul/accounts/tests/Feature/Filament/RefundResourceTest.php](plugins/webkul/accounts/tests/Feature/Filament/RefundResourceTest.php)
- [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/VendorResource/Pages/CreateVendor.php](plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/VendorResource/Pages/CreateVendor.php)
- [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/VendorResource/Pages/EditVendor.php](plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/VendorResource/Pages/EditVendor.php)
- [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/VendorResource/Pages/ListVendors.php](plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/VendorResource/Pages/ListVendors.php)
- [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/VendorResource/Pages/ManageAddresses.php](plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/VendorResource/Pages/ManageAddresses.php)
- [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/VendorResource/Pages/ManageBankAccounts.php](plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/VendorResource/Pages/ManageBankAccounts.php)
- [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/VendorResource/Pages/ManageContacts.php](plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/VendorResource/Pages/ManageContacts.php)
- [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/VendorResource/Pages/ViewVendor.php](plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/VendorResource/Pages/ViewVendor.php)
- [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/VendorResource/RelationManagers/BankAccountsRelationManager.php](plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/VendorResource/RelationManagers/BankAccountsRelationManager.php)
- [plugins/webkul/partners/database/migrations/2024_12_11_101420_create_partners_bank_accounts_table.php](plugins/webkul/partners/database/migrations/2024_12_11_101420_create_partners_bank_accounts_table.php)
- [plugins/webkul/partners/resources/lang/en/filament/resources/bank-account.php](plugins/webkul/partners/resources/lang/en/filament/resources/bank-account.php)
- [plugins/webkul/partners/src/Filament/Resources/BankAccountResource.php](plugins/webkul/partners/src/Filament/Resources/BankAccountResource.php)
- [plugins/webkul/products/database/migrations/2026_09_24_000000_add_unique_barcode_to_products_products_table.php](plugins/webkul/products/database/migrations/2026_09_24_000000_add_unique_barcode_to_products_products_table.php)
- [plugins/webkul/products/src/Filament/Resources/PackagingResource.php](plugins/webkul/products/src/Filament/Resources/PackagingResource.php)
- [plugins/webkul/products/src/Filament/Resources/PackagingResource/Pages/ManagePackagings.php](plugins/webkul/products/src/Filament/Resources/PackagingResource/Pages/ManagePackagings.php)
- [plugins/webkul/products/src/Filament/Resources/PackagingResource/Schemas/PackagingForm.php](plugins/webkul/products/src/Filament/Resources/PackagingResource/Schemas/PackagingForm.php)
- [plugins/webkul/products/src/Filament/Resources/ProductResource/Schemas/ProductForm.php](plugins/webkul/products/src/Filament/Resources/ProductResource/Schemas/ProductForm.php)
- [plugins/webkul/products/src/Http/Requests/PackagingRequest.php](plugins/webkul/products/src/Http/Requests/PackagingRequest.php)
- [plugins/webkul/products/src/Http/Requests/ProductRequest.php](plugins/webkul/products/src/Http/Requests/ProductRequest.php)
- [plugins/webkul/products/src/Models/Packaging.php](plugins/webkul/products/src/Models/Packaging.php)
- [plugins/webkul/products/src/ProductServiceProvider.php](plugins/webkul/products/src/ProductServiceProvider.php)
- [plugins/webkul/products/src/Rules/UniqueBarcode.php](plugins/webkul/products/src/Rules/UniqueBarcode.php)
- [plugins/webkul/products/tests/Feature/Workflows/BarcodeUniquenessTest.php](plugins/webkul/products/tests/Feature/Workflows/BarcodeUniquenessTest.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Configurations/Resources/VendorPriceResource.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Configurations/Resources/VendorPriceResource.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Products/Resources/ProductResource/Pages/ManageVendors.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Products/Resources/ProductResource/Pages/ManageVendors.php)
- [plugins/webkul/purchases/src/Listeners/ComputePurchaseOrderFromMoveListener.php](plugins/webkul/purchases/src/Listeners/ComputePurchaseOrderFromMoveListener.php)
- [plugins/webkul/purchases/src/Models/Product.php](plugins/webkul/purchases/src/Models/Product.php)
- [plugins/webkul/purchases/tests/Feature/Workflows/OrderBillingTest.php](plugins/webkul/purchases/tests/Feature/Workflows/OrderBillingTest.php)
- [plugins/webkul/purchases/tests/Helpers/PurchaseHelper.php](plugins/webkul/purchases/tests/Helpers/PurchaseHelper.php)
- [plugins/webkul/sales/src/Listeners/ComputeSaleOrderFromMoveListener.php](plugins/webkul/sales/src/Listeners/ComputeSaleOrderFromMoveListener.php)
- [plugins/webkul/sales/tests/Feature/Workflows/OrderInvoicingTest.php](plugins/webkul/sales/tests/Feature/Workflows/OrderInvoicingTest.php)
- [plugins/webkul/sales/tests/Helpers/SaleHelper.php](plugins/webkul/sales/tests/Helpers/SaleHelper.php)
- [plugins/webkul/support/src/Database/Factories/Concerns/HasCompanyDefault.php](plugins/webkul/support/src/Database/Factories/Concerns/HasCompanyDefault.php)
- [plugins/webkul/support/src/Models/ActivityPlan.php](plugins/webkul/support/src/Models/ActivityPlan.php)
- [plugins/webkul/support/src/Models/UtmCampaign.php](plugins/webkul/support/src/Models/UtmCampaign.php)
- [plugins/webkul/time-off/src/Models/LeaveAllocation.php](plugins/webkul/time-off/src/Models/LeaveAllocation.php)

</details>



## Overview and Scope

Vendor Management in AureusERP utilizes the unified `Partner` model with `sub_type='supplier'` to represent vendor entities. Vendors are integrated throughout the purchase cycle, from purchase orders and agreements to bills, bank accounts, and payment processing. The system supports vendor-specific pricing through supplier information (`ProductSupplier`) and maintains vendor bank accounts for automated disbursements.

This page documents:
- Vendor data model (`Partner` entity with `sub_type='supplier'`)
- Vendor-specific pricing configuration via `ProductSupplier` (handling `min_qty`, `currency_id`, and unit prices)
- Integration with purchase orders ([OrderResource](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource.php))
- Integration with vendor bills ([BillResource](plugins/webkul/accounts/src/Filament/Resources/BillResource.php))
- Bank account management (`BankAccountResource`) across purchase and accounting clusters

Sources:
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Configurations/Resources/VendorPriceResource.php:17-58]()
- [plugins/webkul/accounts/src/Models/Partner.php:10-43]()

---

## Vendor Data Model

### Partner Model with sub_type='supplier'

Vendors are represented by the `Partner` model with `sub_type='supplier'`. This model is shared with customers (`sub_type='customer'`), providing a unified contact management framework across the entire ERP.

```mermaid
classDiagram
    class Partner {
        +id: bigint
        +account_type: enum
        +sub_type: string
        +name: string
        +email: string
        +phone: string
        +tax_id: string
        +property_supplier_payment_term_id: FK
        +property_outbound_payment_method_line_id: FK
        +bankAccounts()
        +supplierInformation()
    }
    
    class ProductSupplier {
        +product_id: FK
        +partner_id: FK
        +currency_id: FK
        +min_qty: decimal
        +price: decimal
        +sort: integer
        +product()
        +partner()
        +currency()
    }
    
    class BankAccount {
        +id: bigint
        +partner_id: FK
        +account_number: string
        +account_holder_name: string
        +bank_name: string
    }
    
    Partner "1" --> "*" ProductSupplier: "supplierInformation"
    Partner "1" --> "*" BankAccount: "bankAccounts"
```

Sources:
- [plugins/webkul/accounts/src/Models/Partner.php:10-43]()
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Configurations/Resources/VendorPriceResource.php:17-21]()

### Key Vendor Fields and Relationships

Vendors (`sub_type='supplier'`) leverage specific fields on the `Partner` and `Webkul\Account\Models\Partner` models:

| Field | Type | Description |
|-------|------|-------------|
| `sub_type` | string | Set to `'supplier'` for vendors |
| `name` | string | Vendor organization or personal name |
| `property_supplier_payment_term_id` | FK | Default payment term applied to purchase bills/orders |
| `property_outbound_payment_method_line_id` | FK | Preferred payment method line for vendor remittances |
| `property_account_payable_id` | FK | Associated payable account override |

Sources:
- [plugins/webkul/accounts/src/Models/Partner.php:14-40]()

---

## Vendor Pricing Configuration (Supplier Information)

### ProductSupplier Model

Vendor-specific pricing is managed through the `ProductSupplier` model (exposed via `VendorPriceResource`), linking products to vendors with quantity-break rules and multi-currency support.

```mermaid
graph TD
    VR["VendorPriceResource\n(ProductSupplier)"] --> Model["Webkul\Purchase\Models\ProductSupplier"]
    Model --> Prod["Product\n(product_id)"]
    Model --> Part["Partner\n(partner_id)"]
    Model --> Curr["Currency\n(currency_id)"]
```

Sources:
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Configurations/Resources/VendorPriceResource.php:17-58]()

### Vendor Price Selection Logic

When a vendor is selected or changed in purchase orders, the system queries `supplierInformation` for matching rules based on minimum quantities (`min_qty`), currency, and priority sorting (`sort`).

```mermaid
flowchart TD
    Start["Vendor Selected in OrderResource"] --> FindVendor["Find Partner Model"]
    FindVendor --> LoopProds["Iterate Order Line Products"]
    LoopProds --> QuerySup["Query ProductSupplier\nwhere partner_id = vendor\nwhere currency_id = currency\nwhere min_qty <= product_qty"]
    QuerySup --> SortSup["Sort by sort DESC / min_qty DESC"]
    SortSup --> MatchCheck{Matches found?}
    MatchCheck -->|Yes| UseSupPrice["Apply ProductSupplier price"]
    MatchCheck -->|No| UseDefault["Fall back to Product cost or price"]
    UseSupPrice --> UpdateLine["Update line price_unit"]
    UseDefault --> UpdateLine
    UpdateLine --> CalcTotals["Recalculate Line Totals"]
```

Sources:
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Configurations/Resources/VendorPriceResource.php:17-58]()

---

## Vendor Relationships Across Purchase and Accounting Clusters

### Integration with Purchase Orders

Within purchase orders (`OrderResource`), selecting a vendor executes reactive hooks that instantly populate default terms and recalculate line item pricing via supplier price lists.

```mermaid
graph LR
    OrderRes["OrderResource"] -->|selects partner_id| VendorPart["Partner (supplier)"]
    VendorPart -->|property_supplier_payment_term_id| Term["PaymentTerm"]
    VendorPart -->|bankAccounts| BankAcc["BankAccount"]
    VendorPart -->|supplierInformation| ProdSup["ProductSupplier"]
```

Sources:
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Configurations/Resources/VendorPriceResource.php:17-58]()

### Integration with Vendor Bills and Bank Accounts

Vendor bills (`BillResource`) and bank accounts (`BankAccountResource`) tie partner records directly into accounting ledgers and payment runs.

```mermaid
classDiagram
    class BillResource {
        +table(Table table)
        +form(Schema schema)
    }
    
    class BankAccountResource {
        +getEloquentQuery()
        +form(Schema schema)
        +table(Table table)
    }
    
    class BankAccount {
        +partner_id: FK
        +account_number: string
        +bank_name: string
    }
    
    BillResource --> BankAccount: "partner_bank_id"
    BankAccountResource --> BankAccount: "manages"
```

Sources:
- [plugins/webkul/partners/src/Filament/Resources/BankAccountResource.php:13-45]()

---

## Summary Table of Vendor Management Classes

| Class Name | Namespace | Role / Purpose |
|------------|-----------|----------------|
| `Partner` | `Webkul\Partner\Models` / `Webkul\Account\Models` | Base entity representing suppliers and customers. |
| `ProductSupplier` | `Webkul\Purchase\Models` | Manages vendor-specific product price lists and quantity breaks. |
| `VendorPriceResource` | `Webkul\Purchase\Filament\Admin\Clusters\Configurations\Resources` | Filament resource for managing supplier price records. |
| `BankAccount` | `Webkul\Partner\Models` | Stores banking details for vendor remittance processing. |
| `BankAccountResource` | `Webkul\Partner\Filament\Resources` | Filament CRUD interface for bank accounts. |

Sources:
- [plugins/webkul/partners/src/Filament/Resources/BankAccountResource.php:13-15]()
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Configurations/Resources/VendorPriceResource.php:17-21]()

---

# Page: Purchase Agreements

# Purchase Agreements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/accounts/src/Filament/Resources/BillResource.php](plugins/webkul/accounts/src/Filament/Resources/BillResource.php)
- [plugins/webkul/accounts/src/Filament/Resources/BillResource/Pages/CreateBill.php](plugins/webkul/accounts/src/Filament/Resources/BillResource/Pages/CreateBill.php)
- [plugins/webkul/accounts/src/Filament/Resources/BillResource/Pages/EditBill.php](plugins/webkul/accounts/src/Filament/Resources/BillResource/Pages/EditBill.php)
- [plugins/webkul/accounts/src/Filament/Resources/BillResource/Pages/ListBills.php](plugins/webkul/accounts/src/Filament/Resources/BillResource/Pages/ListBills.php)
- [plugins/webkul/accounts/src/Filament/Resources/BillResource/Pages/ViewBill.php](plugins/webkul/accounts/src/Filament/Resources/BillResource/Pages/ViewBill.php)
- [plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource.php](plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource.php)
- [plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource/Pages/CreateCreditNote.php](plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource/Pages/CreateCreditNote.php)
- [plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource/Pages/EditCreditNote.php](plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource/Pages/EditCreditNote.php)
- [plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource/Pages/ListCreditNotes.php](plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource/Pages/ListCreditNotes.php)
- [plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource/Pages/ViewCreditNote.php](plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource/Pages/ViewCreditNote.php)
- [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource.php](plugins/webkul/accounts/src/Filament/Resources/InvoiceResource.php)
- [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Pages/CreateInvoice.php](plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Pages/CreateInvoice.php)
- [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Pages/EditInvoice.php](plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Pages/EditInvoice.php)
- [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Pages/ViewInvoice.php](plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Pages/ViewInvoice.php)
- [plugins/webkul/accounts/src/Filament/Resources/RefundResource.php](plugins/webkul/accounts/src/Filament/Resources/RefundResource.php)
- [plugins/webkul/accounts/src/Filament/Resources/RefundResource/Pages/CreateRefund.php](plugins/webkul/accounts/src/Filament/Resources/RefundResource/Pages/CreateRefund.php)
- [plugins/webkul/accounts/src/Filament/Resources/RefundResource/Pages/EditRefund.php](plugins/webkul/accounts/src/Filament/Resources/RefundResource/Pages/EditRefund.php)
- [plugins/webkul/accounts/src/Filament/Resources/RefundResource/Pages/ListRefunds.php](plugins/webkul/accounts/src/Filament/Resources/RefundResource/Pages/ListRefunds.php)
- [plugins/webkul/accounts/src/Filament/Resources/RefundResource/Pages/ViewRefund.php](plugins/webkul/accounts/src/Filament/Resources/RefundResource/Pages/ViewRefund.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/OperationResource.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/OperationResource.php)
- [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/BillResource/Pages/EditBill.php](plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/BillResource/Pages/EditBill.php)
- [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/BillResource/Pages/ListBills.php](plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/BillResource/Pages/ListBills.php)
- [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/BillResource/Pages/ViewBill.php](plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/BillResource/Pages/ViewBill.php)
- [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/RefundResource/Pages/ViewRefund.php](plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/RefundResource/Pages/ViewRefund.php)
- [plugins/webkul/purchases/resources/lang/ar/filament/admin/clusters/orders/resources/order.php](plugins/webkul/purchases/resources/lang/ar/filament/admin/clusters/orders/resources/order.php)
- [plugins/webkul/purchases/resources/lang/en/filament/admin/clusters/configurations/resources/vendor-price.php](plugins/webkul/purchases/resources/lang/en/filament/admin/clusters/configurations/resources/vendor-price.php)
- [plugins/webkul/purchases/resources/lang/en/filament/admin/clusters/orders/resources/order.php](plugins/webkul/purchases/resources/lang/en/filament/admin/clusters/orders/resources/order.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource/Pages/ManageReceipts.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource/Pages/ManageReceipts.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource/Pages/CreatePurchaseAgreement.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource/Pages/CreatePurchaseAgreement.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource/Pages/EditPurchaseAgreement.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource/Pages/EditPurchaseAgreement.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource/Pages/ViewPurchaseAgreement.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource/Pages/ViewPurchaseAgreement.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseOrderReceiptResource.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseOrderReceiptResource.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseOrderResource.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseOrderResource.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/QuotationBillResource.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/QuotationBillResource.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/QuotationReceiptResource.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/QuotationReceiptResource.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/QuotationResource.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/QuotationResource.php)
- [plugins/webkul/purchases/src/Models/RequisitionLine.php](plugins/webkul/purchases/src/Models/RequisitionLine.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderDeliveryResource.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderDeliveryResource.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderDeliveryResource/Pages/EditDelivery.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderDeliveryResource/Pages/EditDelivery.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderDeliveryResource/Pages/ManageMoves.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderDeliveryResource/Pages/ManageMoves.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderDeliveryResource/Pages/ViewDelivery.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderDeliveryResource/Pages/ViewDelivery.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderInvoiceResource.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderInvoiceResource.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderInvoiceResource/Pages/EditInvoice.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderInvoiceResource/Pages/EditInvoice.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderInvoiceResource/Pages/ManagePayments.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderInvoiceResource/Pages/ManagePayments.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderInvoiceResource/Pages/ViewInvoice.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderInvoiceResource/Pages/ViewInvoice.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderResource/Pages/ManageDeliveries.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderResource/Pages/ManageDeliveries.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderResource/Pages/ManageInvoices.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/OrderResource/Pages/ManageInvoices.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationDeliveryResource.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationDeliveryResource.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationInvoiceResource.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationInvoiceResource.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Pages/ManageDeliveries.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Pages/ManageDeliveries.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Pages/ManageInvoices.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Pages/ManageInvoices.php)

</details>



## Purpose and Scope

Purchase Agreements (internally represented as `Requisition` records) are contractual arrangements with vendors that establish pricing and terms for future purchases. This document covers the creation, management, and lifecycle of purchase agreements, including their integration with purchase orders. For information about creating purchase orders, see [Purchase Orders](#5.1). For vendor configuration and pricing, see [Vendor Management](#5.2).

**Sources:** `[plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource.php:26-30]()`

---

## System Overview

Purchase Agreements enable buyers to pre-negotiate terms with vendors and then reference those agreements when creating purchase orders. The system supports blanket orders with validity periods and automatically populates purchase order line items from agreement data.

### Feature Toggle

Purchase Agreements are an optional feature controlled by the `enable_purchase_agreements` setting in `OrderSettings`. When disabled, the resource is not registered in the navigation, and the agreement field is hidden in purchase order forms.

**Sources:** `[plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource.php:65-72]()`

---

## Data Model and Relationships

```mermaid
erDiagram
    Requisition ||--o{ RequisitionLine : "has lines"
    Requisition }o--|| Partner : "vendor"
    Requisition }o--o| User : "buyer"
    Requisition }o--|| Company : "company"
    Requisition }o--|| Currency : "currency"
    Order }o--o| Requisition : "references"
    
    RequisitionLine }o--|| Product : "product"
    RequisitionLine }o--|| UOM : "unit of measure"
    RequisitionLine }o--|| Requisition : "belongs to"
    
    Requisition {
        bigint id PK
        string name
        enum state
        enum type
        bigint partner_id FK
        bigint user_id FK
        bigint company_id FK
        bigint currency_id FK
        date starts_at
        date ends_at
        string reference
        text description
    }
    
    RequisitionLine {
        bigint id PK
        bigint requisition_id FK
        bigint product_id FK
        bigint uom_id FK
        decimal qty
        decimal price_unit
    }
    
    Order {
        bigint id PK
        bigint requisition_id FK
        string name
        enum state
    }
```

**Diagram: Purchase Agreement Data Model**

The `Requisition` model serves as the central entity, with `RequisitionLine` records containing product details. Purchase orders (`Order`) reference agreements via `requisition_id`.

**Sources:** `[plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource.php:23-23]()`

---

## Agreement Types

The system defines agreement types through the `RequisitionType` enum:

| Type | Code Value | Description | Validity Period Required |
|------|------------|-------------|-------------------------|
| Blanket Order | `BLANKET_ORDER` | Long-term agreement with negotiated prices | Yes (`starts_at`, `ends_at`) |

Blanket orders include start and end dates that define the validity period. The date range fields are conditionally visible based on the selected type.

**Sources:** `[plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource.php:26-30]()`

---

## State Management

```mermaid
stateDiagram-v2
    [*] --> DRAFT: Create Agreement
    DRAFT --> CLOSED: Complete/Confirm
    DRAFT --> CANCELED: Cancel
    CLOSED --> [*]
    CANCELED --> [*]
    
    note right of DRAFT
        Can edit all fields
        Can add/remove lines
    end note
    
    note right of CLOSED
        Cannot edit
        Cannot delete
        Can still view
    end note
    
    note right of CANCELED
        Cannot edit
        Can delete/restore
    end note
```

**Diagram: Purchase Agreement State Transitions**

### State Definitions

- **DRAFT**: Initial state; all fields editable
- **CLOSED**: Agreement finalized; editing disabled, deletion prevented
- **CANCELED**: Agreement cancelled; editing disabled

Form fields are conditionally disabled based on state.

**Sources:** `[plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource.php:98-106]()`

---

## Resource Structure

### Form Components

The `PurchaseAgreementResource::form()` method structures the UI into several sections:

```mermaid
graph TD
    Form["PurchaseAgreementResource::form()"] --> GeneralSection["Section: General"]
    Form --> Tabs["Tabs"]
    
    GeneralSection --> Vendor["Select: partner_id"]
    GeneralSection --> Buyer["Select: user_id"]
    GeneralSection --> Type["Select: type"]
    GeneralSection --> Currency["Select: currency_id"]
    GeneralSection --> ValidityGroup["Group: Validity Period"]
    GeneralSection --> Reference["TextInput: reference"]
    GeneralSection --> Company["Select: company_id"]
    
    ValidityGroup --> StartDate["DatePicker: starts_at"]
    ValidityGroup --> EndDate["DatePicker: ends_at"]
    
    Tabs --> ProductsTab["Tab: Products"]
    Tabs --> AdditionalTab["Tab: Additional (Custom Fields)"]
    Tabs --> TermsTab["Tab: Terms"]
    
    ProductsTab --> LinesRepeater["Repeater: lines"]
    TermsTab --> Description["RichEditor: description"]
```

**Diagram: Purchase Agreement Form Component Hierarchy**

**Sources:** `[plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource.php:74-77]()`

---

## Product Lines Management

### Lines Repeater

Line items are managed via nested relation managers and repeaters attached to the requisition record (`RequisitionLine`).

**Sources:** `[plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource.php:93-96]()`

---

## Integration with Purchase Orders

```mermaid
sequenceDiagram
    participant User
    participant OrderForm as OrderResource::form()
    participant RequisitionSelect as Select: requisition_id
    participant Requisition as Requisition Model

    User->>OrderForm: Create Purchase Order
    User->>RequisitionSelect: Select Agreement
    RequisitionSelect->>Requisition: find($state)
    Requisition-->>RequisitionSelect: Requisition with lines
    
    loop For each line in requisition
        RequisitionSelect->>OrderForm: Populate product, uom, qty, price
    end
    
    OrderForm-->>User: Display populated order
```

**Diagram: Agreement-to-Order Population Flow**

### Agreement Selection in Purchase Orders

When a purchase order references an active purchase agreement, the line items from the agreement are automatically injected into the purchase order form.

**Sources:** `[plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource.php:98-106]()`

---

## Table View and Filtering

### Table Columns

The `PurchaseAgreementResource::table()` method configures a data table mapping fields like `name`, `partner.name`, `type`, `starts_at`, `ends_at`, and `state`.

**Sources:** `[plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource.php:79-86]()`

### Query Builder Filters

The table supports advanced filtering through `QueryBuilder` constraints for partners, dates, states, and textual searches.

**Sources:** `[plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource.php:79-86]()`

---

## Record Actions

### Single Record Actions

The table provides contextual actions based on record state, enforcing validation rules such as `canBeConfirmed` and `canBeClosed`.

**Sources:** `[plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource.php:93-106]()`

---

## Custom Fields Integration

Purchase Agreements support the `HasCustomFields` trait, enabling dynamic field extension across forms, tables, and infolists.

**Sources:** `[plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource.php:28-28]()`

---

## Navigation and Routing

### Navigation Configuration

The resource is configured under the `Orders` cluster with navigation icon `heroicon-o-document-check` and sort order 3.

**Sources:** `[plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource.php:32-38]()`

### Page Routes

Defines routes for listing, creation, editing, viewing, and managing related RFQs.

**Sources:** `[plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource.php:127-136]()`

---

# Page: Inventory Management

# Inventory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/ScrapResource/Pages/CreateScrap.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/ScrapResource/Pages/CreateScrap.php)
- [plugins/webkul/inventories/src/Http/Controllers/API/V1/QuantityController.php](plugins/webkul/inventories/src/Http/Controllers/API/V1/QuantityController.php)
- [plugins/webkul/inventories/src/Http/Controllers/API/V1/ScrapController.php](plugins/webkul/inventories/src/Http/Controllers/API/V1/ScrapController.php)
- [plugins/webkul/inventories/src/InventoryManager.php](plugins/webkul/inventories/src/InventoryManager.php)
- [plugins/webkul/inventories/src/InventoryServiceProvider.php](plugins/webkul/inventories/src/InventoryServiceProvider.php)
- [plugins/webkul/inventories/src/Models/Location.php](plugins/webkul/inventories/src/Models/Location.php)
- [plugins/webkul/inventories/src/Models/Move.php](plugins/webkul/inventories/src/Models/Move.php)
- [plugins/webkul/inventories/src/Models/MoveLine.php](plugins/webkul/inventories/src/Models/MoveLine.php)
- [plugins/webkul/inventories/src/Models/Operation.php](plugins/webkul/inventories/src/Models/Operation.php)
- [plugins/webkul/inventories/src/Models/ProductQuantity.php](plugins/webkul/inventories/src/Models/ProductQuantity.php)
- [plugins/webkul/inventories/src/Models/Scrap.php](plugins/webkul/inventories/src/Models/Scrap.php)
- [plugins/webkul/inventories/tests/Feature/Workflows/OperationChangeTest.php](plugins/webkul/inventories/tests/Feature/Workflows/OperationChangeTest.php)
- [plugins/webkul/manufacturing/src/ManufacturingServiceProvider.php](plugins/webkul/manufacturing/src/ManufacturingServiceProvider.php)
- [plugins/webkul/manufacturing/src/Models/Warehouse.php](plugins/webkul/manufacturing/src/Models/Warehouse.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource/Actions/ConfirmAction.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource/Actions/ConfirmAction.php)
- [plugins/webkul/purchases/src/Models/OrderLine.php](plugins/webkul/purchases/src/Models/OrderLine.php)
- [plugins/webkul/purchases/src/PurchaseOrder.php](plugins/webkul/purchases/src/PurchaseOrder.php)
- [plugins/webkul/purchases/src/PurchaseServiceProvider.php](plugins/webkul/purchases/src/PurchaseServiceProvider.php)
- [plugins/webkul/sales/src/SaleManager.php](plugins/webkul/sales/src/SaleManager.php)
- [plugins/webkul/sales/src/SaleServiceProvider.php](plugins/webkul/sales/src/SaleServiceProvider.php)

</details>



The Inventory Management system tracks product movements, stock levels, storage locations, and warehouse operations through an orchestrated, operation-based workflow. The module is coordinated by `InventoryManager` [plugins/webkul/inventories/src/InventoryManager.php:21-153]() and integrates deeply with sales, purchasing, and manufacturing plugins to automate inventory transfers.

This is a parent wiki page. For comprehensive details, refer to the following child pages:
- [Inventory Operations](#6.1) — Document OperationResource and Receipt/Delivery/Internal/Dropship resources, operation types and states, and actions.
- [Stock and Location Management](#6.2) — Explain ProductQuantity (quants), reservation deltas, ManageQuantities pages, scrap, location types and putaway strategies.
- [Lots and Traceability](#6.3) — Detail LotResource, ProductTracking enum (QTY/LOT/SERIAL), expiration dates, lot assignment in move lines and serial uniqueness.
- [Warehouse Configuration, Routes and Rules](#6.4) — Document WarehouseResource, OperationType, Location, Route/Rule (push-pull) configuration, storage categories, package types and multi-step routes.
- [Barcode Scanning App](#6.5) — Describe the barcode plugin: Livewire Operation/Transfers/Adjustments screens, routes, native app support and its own authentication layer.

---

## 1. Inventory Orchestration and Core Architecture

The inventory subsystem revolves around top-level transfer documents (`Operation`) that break down into individual product movements (`Move`) and detailed stock lines (`MoveLine`) [plugins/webkul/inventories/src/Models/Operation.php:1-42](), [plugins/webkul/inventories/src/Models/Move.php:33-82](), [plugins/webkul/inventories/src/Models/MoveLine.php:21-50](). 

The `InventoryManager` service facade coordinates workflows such as confirming transfers, reserving stock, completing operations, and managing backorders [plugins/webkul/inventories/src/InventoryManager.php:21-153]().

```mermaid
erDiagram
    InventoryManager["InventoryManager"] ||--o{ TransferWorkflow : "orchestrates"
    TransferWorkflow ||--|{ Operation : "manages"
    Operation ||--|{ Move : "contains"
    Move ||--|{ MoveLine : "detailed_by"
    MoveLine ||--|| ProductQuantity : "updates_quant"
    Location ||--|{ ProductQuantity : "stores"
    ProductQuantity }o--|| Product : "tracks"
```
Sources: [plugins/webkul/inventories/src/InventoryManager.php:21-153](), [plugins/webkul/inventories/src/Models/Operation.php:36-72](), [plugins/webkul/inventories/src/Models/Move.php:33-82](), [plugins/webkul/inventories/src/Models/MoveLine.php:21-50](), [plugins/webkul/inventories/src/Models/ProductQuantity.php:26-51]()

---

## 2. Inventory Operations

Inventory operations represent physical or logical transfers of products (Receipts, Deliveries, Internal Transfers, and Dropships). Operations progress through states from draft to done, utilizing action handlers for validation, returns, and availability checks [plugins/webkul/inventories/src/InventoryManager.php:34-57]().

For detailed documentation on operation resources, operation types, and workflow actions, see [Inventory Operations](#6.1).

Sources: [plugins/webkul/inventories/src/InventoryManager.php:34-57](), [plugins/webkul/inventories/src/Models/Operation.php:36-84]()

---

## 3. Stock and Location Management

Product stock is tracked at granular levels through the `ProductQuantity` model (quants), which records quantities, reservations, and incoming/outgoing levels per location, lot, and package [plugins/webkul/inventories/src/Models/ProductQuantity.php:26-52](). Locations are organized hierarchically and categorized by types such as internal, transit, and inventory [plugins/webkul/inventories/src/Models/Location.php:26-66]().

For detailed information on stock quants, reservation deltas, inventory adjustments, and putaway strategies, see [Stock and Location Management](#6.2).

Sources: [plugins/webkul/inventories/src/Models/ProductQuantity.php:26-132](), [plugins/webkul/inventories/src/Models/Location.php:26-66]()

---

## 4. Lots and Traceability

For products requiring batch or serial tracking, the `ProductTracking` enum governs behavior, while the `Lot` model manages serial numbers, expiration dates, and alert schedules [plugins/webkul/inventories/src/Models/MoveLine.php:21-58](). Move lines bind specific lots to inventory operations to ensure full audit trails.

For detailed documentation on lot configuration, tracking modes, and expiration rules, see [Lots and Traceability](#6.3).

Sources: [plugins/webkul/inventories/src/Models/MoveLine.php:21-58]()

---

## 5. Warehouse Configuration, Routes and Rules

Warehouses (`WarehouseResource`), locations, storage categories, and package types form the spatial topology of the inventory plugin. Push and pull rules dictate how products automatically flow between locations based on route definitions [plugins/webkul/inventories/src/InventoryServiceProvider.php:48-112]().

For detailed configuration guides on multi-step routes, warehouses, storage categories, and push-pull rules, see [Warehouse Configuration, Routes and Rules](#6.4).

Sources: [plugins/webkul/inventories/src/InventoryServiceProvider.php:48-112]()

---

## 6. Barcode Scanning App

The inventory subsystem includes a dedicated barcode scanning companion interface. It provides Livewire-driven screens for operation picking, batch transfers, inventory adjustments, and native barcode reader integration with a separate authentication layer.

For detailed workflows, screen routes, and application setup, see [Barcode Scanning App](#6.5).

Sources: [plugins/webkul/inventories/src/InventoryServiceProvider.php:48-112]()

---

# Page: Inventory Operations

# Inventory Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/accounts/resources/lang/pt_BR/models/move.php](plugins/webkul/accounts/resources/lang/pt_BR/models/move.php)
- [plugins/webkul/accounts/src/Filament/Resources/BillResource.php](plugins/webkul/accounts/src/Filament/Resources/BillResource.php)
- [plugins/webkul/accounts/src/Filament/Resources/BillResource/Pages/CreateBill.php](plugins/webkul/accounts/src/Filament/Resources/BillResource/Pages/CreateBill.php)
- [plugins/webkul/accounts/src/Filament/Resources/BillResource/Pages/EditBill.php](plugins/webkul/accounts/src/Filament/Resources/BillResource/Pages/EditBill.php)
- [plugins/webkul/accounts/src/Filament/Resources/BillResource/Pages/ListBills.php](plugins/webkul/accounts/src/Filament/Resources/BillResource/Pages/ListBills.php)
- [plugins/webkul/accounts/src/Filament/Resources/BillResource/Pages/ViewBill.php](plugins/webkul/accounts/src/Filament/Resources/BillResource/Pages/ViewBill.php)
- [plugins/webkul/accounts/src/Filament/Resources/BillResource/Schemas/BillForm.php](plugins/webkul/accounts/src/Filament/Resources/BillResource/Schemas/BillForm.php)
- [plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource.php](plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource.php)
- [plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource/Pages/CreateCreditNote.php](plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource/Pages/CreateCreditNote.php)
- [plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource/Pages/EditCreditNote.php](plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource/Pages/EditCreditNote.php)
- [plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource/Pages/ListCreditNotes.php](plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource/Pages/ListCreditNotes.php)
- [plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource/Pages/ViewCreditNote.php](plugins/webkul/accounts/src/Filament/Resources/CreditNoteResource/Pages/ViewCreditNote.php)
- [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource.php](plugins/webkul/accounts/src/Filament/Resources/InvoiceResource.php)
- [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Pages/CreateInvoice.php](plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Pages/CreateInvoice.php)
- [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Pages/EditInvoice.php](plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Pages/EditInvoice.php)
- [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Pages/ViewInvoice.php](plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Pages/ViewInvoice.php)
- [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Schemas/InvoiceForm.php](plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Schemas/InvoiceForm.php)
- [plugins/webkul/accounts/src/Filament/Resources/RefundResource.php](plugins/webkul/accounts/src/Filament/Resources/RefundResource.php)
- [plugins/webkul/accounts/src/Filament/Resources/RefundResource/Pages/CreateRefund.php](plugins/webkul/accounts/src/Filament/Resources/RefundResource/Pages/CreateRefund.php)
- [plugins/webkul/accounts/src/Filament/Resources/RefundResource/Pages/EditRefund.php](plugins/webkul/accounts/src/Filament/Resources/RefundResource/Pages/EditRefund.php)
- [plugins/webkul/accounts/src/Filament/Resources/RefundResource/Pages/ListRefunds.php](plugins/webkul/accounts/src/Filament/Resources/RefundResource/Pages/ListRefunds.php)
- [plugins/webkul/accounts/src/Filament/Resources/RefundResource/Pages/ViewRefund.php](plugins/webkul/accounts/src/Filament/Resources/RefundResource/Pages/ViewRefund.php)
- [plugins/webkul/inventories/resources/lang/ar/filament/clusters/operations/actions/return.php](plugins/webkul/inventories/resources/lang/ar/filament/clusters/operations/actions/return.php)
- [plugins/webkul/inventories/resources/lang/en/filament/clusters/operations/actions/return.php](plugins/webkul/inventories/resources/lang/en/filament/clusters/operations/actions/return.php)
- [plugins/webkul/inventories/resources/lang/es/filament/clusters/operations/actions/return.php](plugins/webkul/inventories/resources/lang/es/filament/clusters/operations/actions/return.php)
- [plugins/webkul/inventories/resources/lang/fr/filament/clusters/operations/actions/return.php](plugins/webkul/inventories/resources/lang/fr/filament/clusters/operations/actions/return.php)
- [plugins/webkul/inventories/resources/lang/pt_BR/filament/clusters/configurations/resources/uom-category.php](plugins/webkul/inventories/resources/lang/pt_BR/filament/clusters/configurations/resources/uom-category.php)
- [plugins/webkul/inventories/resources/lang/pt_BR/filament/clusters/operations/actions/return.php](plugins/webkul/inventories/resources/lang/pt_BR/filament/clusters/operations/actions/return.php)
- [plugins/webkul/inventories/resources/lang/pt_BR/filament/clusters/operations/resources/quantity/pages/manage-quantities.php](plugins/webkul/inventories/resources/lang/pt_BR/filament/clusters/operations/resources/quantity/pages/manage-quantities.php)
- [plugins/webkul/inventories/resources/lang/pt_BR/filament/clusters/operations/resources/replenishment.php](plugins/webkul/inventories/resources/lang/pt_BR/filament/clusters/operations/resources/replenishment.php)
- [plugins/webkul/inventories/resources/lang/pt_BR/filament/clusters/products/resources/product.php](plugins/webkul/inventories/resources/lang/pt_BR/filament/clusters/products/resources/product.php)
- [plugins/webkul/inventories/resources/lang/pt_BR/filament/clusters/products/resources/product/pages/manage-quantities.php](plugins/webkul/inventories/resources/lang/pt_BR/filament/clusters/products/resources/product/pages/manage-quantities.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/PutawayRuleResource/Schemas/PutawayRuleForm.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/PutawayRuleResource/Schemas/PutawayRuleForm.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/StorageCategoryResource/Pages/ManageCapacityByPackages.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/StorageCategoryResource/Pages/ManageCapacityByPackages.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/StorageCategoryResource/Pages/ManageCapacityByProducts.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/StorageCategoryResource/Pages/ManageCapacityByProducts.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/StorageCategoryResource/Pages/ManageLocations.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/StorageCategoryResource/Pages/ManageLocations.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/StorageCategoryResource/RelationManagers/CapacityByPackagesRelationManager.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/StorageCategoryResource/RelationManagers/CapacityByPackagesRelationManager.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/StorageCategoryResource/RelationManagers/CapacityByProductsRelationManager.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/StorageCategoryResource/RelationManagers/CapacityByProductsRelationManager.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Actions/CancelAction.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Actions/CancelAction.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Actions/ReturnAction.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Actions/ReturnAction.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Actions/TodoAction.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Actions/TodoAction.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Actions/ValidateAction.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Actions/ValidateAction.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/OperationResource.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/OperationResource.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/OperationResource/Schemas/OperationForm.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/OperationResource/Schemas/OperationForm.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/QuantityResource/Pages/ManageQuantities.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/QuantityResource/Pages/ManageQuantities.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/QuantityResource/Tables/QuantitiesTable.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/QuantityResource/Tables/QuantitiesTable.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/ScrapResource/Schemas/ScrapForm.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/ScrapResource/Schemas/ScrapForm.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/LotResource/Schemas/LotForm.php](plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/LotResource/Schemas/LotForm.php)
- [plugins/webkul/inventories/src/Models/StorageCategoryCapacity.php](plugins/webkul/inventories/src/Models/StorageCategoryCapacity.php)
- [plugins/webkul/inventories/src/Services/MoveCompleter.php](plugins/webkul/inventories/src/Services/MoveCompleter.php)
- [plugins/webkul/inventories/src/Services/MoveMerger.php](plugins/webkul/inventories/src/Services/MoveMerger.php)
- [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/BillResource/Pages/EditBill.php](plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/BillResource/Pages/EditBill.php)
- [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/BillResource/Pages/ListBills.php](plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/BillResource/Pages/ListBills.php)
- [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/BillResource/Pages/ViewBill.php](plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/BillResource/Pages/ViewBill.php)
- [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/RefundResource/Pages/ViewRefund.php](plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/RefundResource/Pages/ViewRefund.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Configurations/Resources/WorkCenterResource/Schemas/WorkCenterForm.php](plugins/webkul/manufacturing/src/Filament/Clusters/Configurations/Resources/WorkCenterResource/Schemas/WorkCenterForm.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource/Schemas/ManufacturingOrderForm.php](plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource/Schemas/ManufacturingOrderForm.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Products/Resources/BillsOfMaterialResource/Schemas/BillOfMaterialForm.php](plugins/webkul/manufacturing/src/Filament/Clusters/Products/Resources/BillsOfMaterialResource/Schemas/BillOfMaterialForm.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource/Schemas/OrderForm.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource/Schemas/OrderForm.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource/Pages/CreatePurchaseAgreement.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource/Pages/CreatePurchaseAgreement.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource/Pages/EditPurchaseAgreement.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource/Pages/EditPurchaseAgreement.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource/Pages/ViewPurchaseAgreement.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource/Pages/ViewPurchaseAgreement.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource/Schemas/PurchaseAgreementForm.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/PurchaseAgreementResource/Schemas/PurchaseAgreementForm.php)
- [plugins/webkul/purchases/src/Models/RequisitionLine.php](plugins/webkul/purchases/src/Models/RequisitionLine.php)
- [plugins/webkul/purchases/src/Services/ReceiptPlanner.php](plugins/webkul/purchases/src/Services/ReceiptPlanner.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource.php)
- [plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Schemas/QuotationForm.php](plugins/webkul/sales/src/Filament/Clusters/Orders/Resources/QuotationResource/Schemas/QuotationForm.php)
- [plugins/webkul/time-off/src/Filament/Clusters/Configurations/Resources/PublicHolidayResource/Schemas/PublicHolidayForm.php](plugins/webkul/time-off/src/Filament/Clusters/Configurations/Resources/PublicHolidayResource/Schemas/PublicHolidayForm.php)

</details>



Inventory Operations in AureusERP manage the physical movement of goods between stock locations, tracking the flow of products through supply chain nodes via the `Operation` model and its underlying relational items. This document covers `OperationResource`, specialized operation subclasses (`ReceiptResource`, `InternalResource`, `DeliveryResource`, `DropshipResource`), operation types, lifecycle states, and Filament header/table actions (`ValidateAction`, `ReturnAction`, `TodoAction`, `CancelAction`, check availability, and print slips).

## Overview and Operation Resources

Inventory transfers are orchestrated centrally through `OperationResource` [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/OperationResource.php:26-30](), which does not register a standalone global navigation entry (`$shouldRegisterNavigation = false`) [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/OperationResource.php:32](), but rather dispatches to specialized clustered resources depending on the underlying `OperationType`.

```mermaid
graph TD
    subgraph "Code Entity Space"
        OR["OperationResource"]
        RR["ReceiptResource"]
        IR["InternalResource"]
        DR["DeliveryResource"]
        DS["DropshipResource"]
        OF["OperationForm"]
        OT["OperationsTable"]
        
        OR -->|"getUrl()"| RR
        OR -->|"getUrl()"| IR
        OR -->|"getUrl()"| DR
        OR -->|"getUrl()"| DS
        OR -->|"form()"| OF
        OR -->|"table()"| OT
    end
```

Sources:
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/OperationResource.php:26-118]()
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/OperationResource/Schemas/OperationForm.php:50-63]()

The dynamic resolution of URLs across incoming, internal, outgoing, and dropship operations is handled inside `OperationResource::getUrl()` [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/OperationResource.php:99-118]():

```php
$resource = match ($parameters['record']?->operationType->type) {
    Enums\OperationType::INCOMING => ReceiptResource::class,
    Enums\OperationType::INTERNAL => InternalResource::class,
    Enums\OperationType::OUTGOING => DeliveryResource::class,
    Enums\OperationType::DROPSHIP => DropshipResource::class,
    default                       => null,
};
```

`OperationResource` also defines preset table views (`todo`, `my`, `favorite`, `draft`, `waiting`, `ready`, and `late`) that filter query scopes based on state transitions and user assignments [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/OperationResource.php:120-153]().

Sources:
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/OperationResource.php:99-153]()

---

## Operation Types and States

Inventory operations support four primary types and a strict state machine implemented via `OperationState` and visualized via progress steppers in `OperationForm` [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/OperationResource/Schemas/OperationForm.php:63-85]().

| Operation Type | Enum Class / Value | Source Location | Destination Location |
|----------------|--------------------|-----------------|----------------------|
| **Incoming** | `Enums\OperationType::INCOMING` | External Partner / Vendor | Internal Warehouse |
| **Internal** | `Enums\OperationType::INTERNAL` | Internal Warehouse Location | Internal Warehouse Location |
| **Outgoing** | `Enums\OperationType::OUTGOING` | Internal Warehouse Location | External Partner / Customer |
| **Dropship** | `Enums\OperationType::DROPSHIP` | External Partner / Vendor | External Partner / Customer |

```mermaid
stateDiagram-v2
    [*] --> DRAFT: "Create Operation"
    DRAFT --> CONFIRMED: "TodoAction"
    CONFIRMED --> ASSIGNED: "CheckAvailabilityAction"
    ASSIGNED --> DONE: "ValidateAction"
    DRAFT --> CANCELED: "CancelAction"
    CONFIRMED --> CANCELED: "CancelAction"
    ASSIGNED --> CANCELED: "CancelAction"
    DONE --> [*]
    CANCELED --> [*]
```

Sources:
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/OperationResource.php:99-107]()
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/OperationResource/Schemas/OperationForm.php:63-85]()

---

## Operation Structure and Data Flow

```mermaid
classDiagram
    class Operation {
        +string name
        +OperationState state
        +int partner_id
        +int operation_type_id
        +int source_location_id
        +int destination_location_id
        +HasMany moves()
    }
    
    class Move {
        +string name
        +MoveState state
        +int product_id
        +decimal product_uom_qty
        +decimal quantity
        +HasMany lines()
    }
    
    class MoveLine {
        +MoveState state
        +decimal qty
        +int lot_id
    }
    
    class ValidateAction {
        +executeDoneTransfer()
    }
    
    Operation "1" --> "*" Move: "contains"
    Move "1" --> "*" MoveLine: "detailed by"
    ValidateAction --> Operation: "completes transfer via InventoryFacade"
```

Sources:
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Actions/ValidateAction.php:15-104]()
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/OperationResource/Schemas/OperationForm.php:38-43]()

---

## Key Operation Actions

Operations provide rich Filament header and table actions to transition states, handle backorders, and print slips.

### Validate Action (`ValidateAction`)
`ValidateAction` finalizes the inventory transfer [plugins/webkul/inventories/src/Filament/Clusters/Operations/Actions/ValidateAction.php:15-104](). It inspects whether backorders should be created based on `CreateBackorder` configuration (`NEVER`, `ALWAYS`, or `ASK`) [plugins/webkul/inventories/src/Filament/Clusters/Operations/Actions/ValidateAction.php:41-86](). Upon confirmation, it invokes `InventoryFacade::completeTransfer($record, $cancelBackOrder)` inside a database transaction [plugins/webkul/inventories/src/Filament/Clusters/Operations/Actions/ValidateAction.php:58-64]().

### Return, Todo, Cancel, and Availability Actions
- **TodoAction**: Transitions a `DRAFT` operation to `CONFIRMED`.
- **CheckAvailabilityAction**: Allocates quantities from source locations, creating `MoveLine` records and pushing states to `ASSIGNED`.
- **CancelAction**: Reverts or terminates uncompleted operations (`DRAFT`, `CONFIRMED`, `ASSIGNED`) into `CANCELED`.
- **ReturnAction**: Spawns a reverse inventory transfer operation with inverted source and destination locations.
- **Print Slips**: Generates PDF picking lists, delivery slips, or receipt reports for warehouse workers.

Sources:
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Actions/ValidateAction.php:15-104]()

---

# Page: Stock and Location Management

# Stock and Location Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/PackagingResource.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/PackagingResource.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/ProductAttributeResource.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/ProductAttributeResource.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/OperationResource/Pages/ManageMoves.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/OperationResource/Pages/ManageMoves.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/QuantityResource.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/QuantityResource.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/ScrapResource.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/ScrapResource.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/ScrapResource/Pages/CreateScrap.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/ScrapResource/Pages/CreateScrap.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/LotResource/Pages/ManageQuantities.php](plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/LotResource/Pages/ManageQuantities.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ManageAttributes.php](plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ManageAttributes.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ManageMoves.php](plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ManageMoves.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ManageQuantities.php](plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ManageQuantities.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ManageVariants.php](plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ManageVariants.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Reporting/Resources/MoveResource.php](plugins/webkul/inventories/src/Filament/Clusters/Reporting/Resources/MoveResource.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Reporting/Resources/MoveResource/Tables/MovesTable.php](plugins/webkul/inventories/src/Filament/Clusters/Reporting/Resources/MoveResource/Tables/MovesTable.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Reporting/Resources/QuantityResource.php](plugins/webkul/inventories/src/Filament/Clusters/Reporting/Resources/QuantityResource.php)
- [plugins/webkul/inventories/src/Http/Controllers/API/V1/QuantityController.php](plugins/webkul/inventories/src/Http/Controllers/API/V1/QuantityController.php)
- [plugins/webkul/inventories/src/Http/Controllers/API/V1/ScrapController.php](plugins/webkul/inventories/src/Http/Controllers/API/V1/ScrapController.php)
- [plugins/webkul/inventories/src/InventoryManager.php](plugins/webkul/inventories/src/InventoryManager.php)
- [plugins/webkul/inventories/src/InventoryServiceProvider.php](plugins/webkul/inventories/src/InventoryServiceProvider.php)
- [plugins/webkul/inventories/src/Models/Location.php](plugins/webkul/inventories/src/Models/Location.php)
- [plugins/webkul/inventories/src/Models/Move.php](plugins/webkul/inventories/src/Models/Move.php)
- [plugins/webkul/inventories/src/Models/MoveLine.php](plugins/webkul/inventories/src/Models/MoveLine.php)
- [plugins/webkul/inventories/src/Models/Operation.php](plugins/webkul/inventories/src/Models/Operation.php)
- [plugins/webkul/inventories/src/Models/ProductQuantity.php](plugins/webkul/inventories/src/Models/ProductQuantity.php)
- [plugins/webkul/inventories/src/Models/Scrap.php](plugins/webkul/inventories/src/Models/Scrap.php)
- [plugins/webkul/inventories/tests/Feature/Workflows/OperationChangeTest.php](plugins/webkul/inventories/tests/Feature/Workflows/OperationChangeTest.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Configurations/Resources/OperationResource.php](plugins/webkul/manufacturing/src/Filament/Clusters/Configurations/Resources/OperationResource.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/WorkOrderResource.php](plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/WorkOrderResource.php)
- [plugins/webkul/manufacturing/src/ManufacturingServiceProvider.php](plugins/webkul/manufacturing/src/ManufacturingServiceProvider.php)
- [plugins/webkul/manufacturing/src/Models/Warehouse.php](plugins/webkul/manufacturing/src/Models/Warehouse.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource/Actions/ConfirmAction.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource/Actions/ConfirmAction.php)
- [plugins/webkul/purchases/src/Models/OrderLine.php](plugins/webkul/purchases/src/Models/OrderLine.php)
- [plugins/webkul/purchases/src/PurchaseOrder.php](plugins/webkul/purchases/src/PurchaseOrder.php)
- [plugins/webkul/purchases/src/PurchaseServiceProvider.php](plugins/webkul/purchases/src/PurchaseServiceProvider.php)
- [plugins/webkul/sales/src/SaleManager.php](plugins/webkul/sales/src/SaleManager.php)
- [plugins/webkul/sales/src/SaleServiceProvider.php](plugins/webkul/sales/src/SaleServiceProvider.php)

</details>



## Purpose and Scope

This document details the stock and location management architecture within the AureusERP inventory subsystem (`inventories`). It covers the implementation of stock quants (`ProductQuantity`), reservation deltas via move lines, the `ManageQuantities` Filament resource pages, location types and hierarchies, scrap processing, and automated putaway strategies. For broader inventory operations, see [Inventory Operations](#6.1), and for traceability details, see [Lots and Traceability](#6.3).

Sources: 
- [plugins/webkul/inventories/src/InventoryServiceProvider.php:42-115]()
- [plugins/webkul/inventories/src/InventoryManager.php:21-153]()

---

## ProductQuantity (Quants) and Stock Tracking

Stock quants are tracked via the `ProductQuantity` model (`inventories_product_quantities`), representing specific quantities of a product at a given location, optionally associated with a lot, package, partner, or owner.

```mermaid
classDiagram
    class ProductQuantity {
        +float quantity
        +float reserved_quantity
        +float counted_quantity
        +float difference_quantity
        +int product_id
        +int location_id
        +int lot_id
        +int package_id
        +getAvailableQuantityAttribute() float
        +applyCountedDifference() void
        +syncPackagePlacement() void
    }
    class Product {
        +string name
        +boolean is_storable
    }
    class Location {
        +string name
        +string type
    }
    class Lot {
        +string name
    }
    class Package {
        +string name
    }

    ProductQuantity --> Product : "product_id"
    ProductQuantity --> Location : "location_id"
    ProductQuantity --> Lot : "lot_id"
    ProductQuantity --> Package : "package_id"
```

Sources:
- [plugins/webkul/inventories/src/Models/ProductQuantity.php:26-114]()

### Key Quant Attributes and Computations

- **`quantity` / `reserved_quantity`**: Total physical stock present and the portion currently reserved for outgoing operations or manufacturing orders [plugins/webkul/inventories/src/Models/ProductQuantity.php:33-35]().
- **`available_quantity`**: Accessor computing `quantity - reserved_quantity` [plugins/webkul/inventories/src/Models/ProductQuantity.php:128-131]().
- **Inventory Adjustments**: When physical counts are entered (`counted_quantity`), `applyCountedDifference()` automatically computes inventory discrepancy and logs corresponding adjustment moves against the inventory adjustment location [plugins/webkul/inventories/src/Models/ProductQuantity.php:203-231]().

Sources:
- [plugins/webkul/inventories/src/Models/ProductQuantity.php:26-231]()

---

## Reservation Deltas and Move Line Integration

When inventory move lines (`MoveLine`) are created, updated, or deleted, the system dynamically updates quant reservation levels by invoking `ProductQuantity::applyReservationDelta()`.

```mermaid
sequenceDiagram
    participant ML as MoveLine
    participant PQ as ProductQuantity
    participant DB as Database

    Note over ML,PQ: MoveLine creation/deletion/update triggers delta
    ML->>PQ: applyReservationDelta(product, location, delta, lot, package)
    PQ->>DB: Query matching quant record
    alt Quant Exists
        PQ->>DB: Increment/Decrement reserved_quantity
    else Missing Quant
        PQ->>DB: Insert new quant record with delta reservation
    end
    DB-->>PQ: Updated Quant State
```

Sources:
- [plugins/webkul/inventories/src/Models/MoveLine.php:146-212]()

Reservation behavior respects whether a move bypasses reservations (e.g. incoming receipts from suppliers typically do not reserve stock at source, whereas outgoing deliveries reserve stock immediately upon picking/confirmation) [plugins/webkul/inventories/src/Models/MoveLine.php:147-159]().

Sources:
- [plugins/webkul/inventories/src/Models/MoveLine.php:130-213]()

---

## ManageQuantities Filament Pages and Resources

Stock quantities are administered through `QuantityResource` under the Operations cluster, utilizing the `ManageQuantities` page controller.

```mermaid
flowchart TD
    subgraph "Filament Resource Layer"
        QR["QuantityResource"]
        MQ["ManageQuantities (Page)"]
        QF["QuantityForm"]
        QT["QuantitiesTable"]
    end

    subgraph "Data Layer"
        PQModel["ProductQuantity Model"]
    end

    QR --> MQ
    MQ --> QF
    MQ --> QT
    QT --> PQModel
    QF --> PQModel
```

Sources:
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/QuantityResource.php:18-74]()

The table view exposes real-time filters for location stock, available versus reserved quantities, serial/lot traceability, and direct adjustment actions.

Sources:
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/QuantityResource.php:43-46]()

---

## Location Types and Hierarchy

Locations (`Location` model, `inventories_locations`) define physical and virtual storage nodes within warehouses. The system utilizes a strict classification of location types via the `LocationType` enum:

1. **`VIEW`**: Hierarchical grouping container with no physical stock holding.
2. **`INTERNAL`**: Physical stock locations inside warehouses (e.g., racks, shelves, stock rooms).
3. **`CUSTOMER`**: Virtual partner locations representing shipment destinations.
4. **`SUPPLIER`**: Virtual partner locations representing vendor sources.
5. **`INVENTORY`**: Virtual locations used for inventory loss/gain adjustments and counting discrepancies.
6. **`PRODUCTION`**: Virtual locations used by manufacturing plugins to consume and output components.
7. **`TRANSIT`**: Intermediate locations used during multi-step transfers and inter-company dropshipping.

Sources:
- [plugins/webkul/inventories/src/Models/Location.php:1-85]()

---

## Scrap Management

Scrap handling (`Scrap` model and `ScrapResource`) allows damaged or obsolete stock to be written off from internal locations to scrap locations.

```mermaid
flowchart LR
    SL["Internal Location"] -->|Scrap Action| SM["Scrap Record"]
    SM -->|Creates Inventory Move| IM["Move (Internal to Scrap Location)"]
    IM -->|Updates Quant| PQ["ProductQuantity (Decremented)"]
```

Sources:
- [plugins/webkul/inventories/src/Models/Scrap.php:1-92]()

When a scrap record is validated, the system generates a reverse/write-off stock move that deducts quantities from the source internal location and deposits them into the designated scrap virtual location.

Sources:
- [plugins/webkul/inventories/src/Models/Scrap.php:40-88]()

---

## Putaway Strategies

Putaway strategies determine where incoming stock should be placed upon receipt. The `InventoryManager` delegates putaway resolution to the `PutawayPlanner` service.

```mermaid
sequenceDiagram
    participant OM as Operation / Receipt
    participant PP as PutawayPlanner
    participant IM as InventoryManager
    participant DB as Database

    OM->>IM: applyPutawayStrategy(moveLines)
    IM->>PP: assignLocations(moveLines)
    PP->>DB: Evaluate Putaway Rules (Category, Product, Package)
    DB-->>PP: Target Location / Bin
    PP-->>IM: Mutate destination_location_id on MoveLine
```

Sources:
- [plugins/webkul/inventories/src/InventoryManager.php:129-132]()

Rules can target specific storage categories, product categories, or package types, automatically redirecting incoming items from receiving docks to optimal warehouse storage locations.

Sources:
- [plugins/webkul/inventories/src/InventoryManager.php:129-132]()

---

# Page: Lots and Traceability

# Lots and Traceability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/accounts/src/Casts/CompanyProperty.php](plugins/webkul/accounts/src/Casts/CompanyProperty.php)
- [plugins/webkul/accounts/src/Filament/Resources/ProductResource/Schemas/AccountProductSchema.php](plugins/webkul/accounts/src/Filament/Resources/ProductResource/Schemas/AccountProductSchema.php)
- [plugins/webkul/inventories/resources/lang/ar/filament/clusters/operations/resources/operation.php](plugins/webkul/inventories/resources/lang/ar/filament/clusters/operations/resources/operation.php)
- [plugins/webkul/inventories/resources/lang/ar/filament/clusters/products/resources/lot.php](plugins/webkul/inventories/resources/lang/ar/filament/clusters/products/resources/lot.php)
- [plugins/webkul/inventories/resources/lang/ar/system.php](plugins/webkul/inventories/resources/lang/ar/system.php)
- [plugins/webkul/inventories/resources/lang/en/filament/clusters/configurations/resources/location.php](plugins/webkul/inventories/resources/lang/en/filament/clusters/configurations/resources/location.php)
- [plugins/webkul/inventories/resources/lang/en/filament/clusters/configurations/resources/operation-type.php](plugins/webkul/inventories/resources/lang/en/filament/clusters/configurations/resources/operation-type.php)
- [plugins/webkul/inventories/resources/lang/en/filament/clusters/configurations/resources/route.php](plugins/webkul/inventories/resources/lang/en/filament/clusters/configurations/resources/route.php)
- [plugins/webkul/inventories/resources/lang/en/filament/clusters/configurations/resources/rule.php](plugins/webkul/inventories/resources/lang/en/filament/clusters/configurations/resources/rule.php)
- [plugins/webkul/inventories/resources/lang/en/filament/clusters/configurations/resources/warehouse.php](plugins/webkul/inventories/resources/lang/en/filament/clusters/configurations/resources/warehouse.php)
- [plugins/webkul/inventories/resources/lang/en/filament/clusters/operations/resources/operation.php](plugins/webkul/inventories/resources/lang/en/filament/clusters/operations/resources/operation.php)
- [plugins/webkul/inventories/resources/lang/en/filament/clusters/operations/resources/quantity.php](plugins/webkul/inventories/resources/lang/en/filament/clusters/operations/resources/quantity.php)
- [plugins/webkul/inventories/resources/lang/en/filament/clusters/operations/resources/replenishment.php](plugins/webkul/inventories/resources/lang/en/filament/clusters/operations/resources/replenishment.php)
- [plugins/webkul/inventories/resources/lang/en/filament/clusters/products/resources/lot.php](plugins/webkul/inventories/resources/lang/en/filament/clusters/products/resources/lot.php)
- [plugins/webkul/inventories/resources/lang/en/system.php](plugins/webkul/inventories/resources/lang/en/system.php)
- [plugins/webkul/inventories/resources/lang/es/filament/clusters/operations/resources/operation.php](plugins/webkul/inventories/resources/lang/es/filament/clusters/operations/resources/operation.php)
- [plugins/webkul/inventories/resources/lang/es/filament/clusters/products/resources/lot.php](plugins/webkul/inventories/resources/lang/es/filament/clusters/products/resources/lot.php)
- [plugins/webkul/inventories/resources/lang/es/system.php](plugins/webkul/inventories/resources/lang/es/system.php)
- [plugins/webkul/inventories/resources/lang/pt_BR/filament/clusters/products/resources/lot.php](plugins/webkul/inventories/resources/lang/pt_BR/filament/clusters/products/resources/lot.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/LotResource.php](plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/LotResource.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/LotResource/Pages/CreateLot.php](plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/LotResource/Pages/CreateLot.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/LotResource/Pages/EditLot.php](plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/LotResource/Pages/EditLot.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/LotResource/Tables/LotsTable.php](plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/LotResource/Tables/LotsTable.php)
- [plugins/webkul/inventories/src/Filament/Widgets/OperationTypeCardWidget.php](plugins/webkul/inventories/src/Filament/Widgets/OperationTypeCardWidget.php)
- [plugins/webkul/inventories/src/Models/Lot.php](plugins/webkul/inventories/src/Models/Lot.php)
- [plugins/webkul/inventories/src/Models/Rule.php](plugins/webkul/inventories/src/Models/Rule.php)
- [plugins/webkul/support/src/Filament/Contributions/AbstractSchemaRegistry.php](plugins/webkul/support/src/Filament/Contributions/AbstractSchemaRegistry.php)
- [plugins/webkul/support/src/Filament/Contributions/SchemaRegistry.php](plugins/webkul/support/src/Filament/Contributions/SchemaRegistry.php)
- [tests/TestCase.php](tests/TestCase.php)

</details>



## Purpose and Scope

This document details the lots and serial number traceability system within the AureusERP inventory management module. It covers tracking modes (`ProductTracking` enum via `QTY`, `LOT`, `SERIAL`), the `Lot` model structure and database schema, `LotResource` management and discovery rules, expiration date tracking, serial number generation and constraints, and on-hand quantity calculations.

For general inventory operations, see [Inventory Operations](#6.1). For stock and location management, see [Stock and Location Management](#6.2). For product-level configuration, see [Product Configuration](#7.1).

---

## ProductTracking Modes

The system supports three distinct tracking modes managed through the `ProductTracking` enum, which determines how inventory quantities and identification are validated:

| Tracking Mode | Description | Use Case |
|--------------|-------------|----------|
| `QTY` | Quantity-based tracking | Standard commodities and bulk goods where individual unit tracking is unnecessary |
| `LOT` | Lot/batch tracking | Products produced or received in batches (e.g., manufactured goods, food items) |
| `SERIAL` | Serial number tracking | Individual unit tracking with unique identifiers (e.g., electronics, specialized machinery) |

When `tracking` is configured as `LOT` or `SERIAL`, inventory movements and quantity adjustments mandate the assignment of specific `Lot` records.

```mermaid
graph TB
    subgraph "Natural Language Space"
        StandardProduct["Standard Quantity Product"]
        BatchProduct["Batch / Lot Product"]
        SerialProduct["Unique Serialized Product"]
    end

    subgraph "Code Entity Space"
        EnumQTY["ProductTracking::QTY<br/>plugins/webkul/inventories/src/Enums/ProductTracking.php"]
        EnumLOT["ProductTracking::LOT<br/>plugins/webkul/inventories/src/Enums/ProductTracking.php"]
        EnumSERIAL["ProductTracking::SERIAL<br/>plugins/webkul/inventories/src/Enums/ProductTracking.php"]
    end

    StandardProduct --> EnumQTY
    BatchProduct --> EnumLOT
    SerialProduct --> EnumSERIAL
```

**Diagram: Bridging Tracking Modes to ProductTracking Enum**

**Sources:**
- [plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/LotResource.php:23-97]()
- [plugins/webkul/inventories/src/Models/Lot.php:1-166]()

---

## Lot Model and Database Structure

```mermaid
erDiagram
    Lot ||--|| Product : "product"
    Lot ||--o{ UOM : "uom"
    Lot ||--o{ Location : "location"
    Lot ||--o{ Company : "company"
    Lot ||--o{ User : "creator"
    Lot ||--o{ ProductQuantity : "quantities"

    Lot {
        int id PK
        string name
        string reference
        text description
        json properties
        boolean expiry_reminded
        datetime expiration_date
        datetime use_date
        datetime removal_date
        datetime alert_date
        int product_id FK
        int uom_id FK
        int location_id FK
        int company_id FK
        int creator_id FK
        timestamp created_at
        timestamp updated_at
    }

    ProductQuantity {
        int id PK
        int product_id FK
        int location_id FK
        int lot_id FK
        decimal quantity
    }
```

**Diagram: Lot Data Model and Database Relationships**

The `Lot` model (`Webkul\Inventory\Models\Lot`) represents a batch or serial number mapped to the `inventories_lots` database table. Key attributes and methods include:
- **Database Table**: `inventories_lots` [plugins/webkul/inventories/src/Models/Lot.php:26]()
- **Traits**: Uses `BelongsToCompany`, `ChecksCompanyConsistency`, `HasCustomFields`, and `HasFactory` [plugins/webkul/inventories/src/Models/Lot.php:21-24]().
- **Relationships**: Belongs to `Product`, `UOM`, `Location`, `Company`, and `User` (`creator`) [plugins/webkul/inventories/src/Models/Lot.php:61-84](). Has many `ProductQuantity` records [plugins/webkul/inventories/src/Models/Lot.php:86-89]().
- **Total Quantity Calculation**: Aggregates internal non-scrap quantities via `getTotalQuantityAttribute()` [plugins/webkul/inventories/src/Models/Lot.php:100-107]().
- **Serial Generation**: Provides `generateLotNames()` and `getNextSerial()` for automated serial numbering [plugins/webkul/inventories/src/Models/Lot.php:109-151]().

**Sources:**
- [plugins/webkul/inventories/src/Models/Lot.php:1-166]()

---

## Lot Resource and Management UI

The `LotResource` class (`Webkul\Inventory\Filament\Clusters\Products\Resources\LotResource`) provides the Filament CRUD interface under the Products cluster.

```mermaid
graph LR
    subgraph "Code Entity Space"
        Resource["Webkul\Inventory\Filament\Clusters\Products\Resources\LotResource"]
        Table["Webkul\Inventory\Filament\Clusters\Products\Resources\LotResource\Tables\LotsTable"]
        Model["Webkul\Inventory\Models\Lot"]
        PagesList["ListLots / CreateLot / EditLot / ViewLot / ManageQuantities"]
    end

    Resource --> Table
    Resource --> PagesList
    Table --> Model
```

**Diagram: LotResource Architecture and Code Binding**

### Discovery and Configuration
- **Discovery Check**: `LotResource::isDiscovered()` evaluates whether `TraceabilitySettings::enable_lots_serial_numbers` is active, or if running in the console [plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/LotResource.php:37-44]().
- **Global Search**: Supports searching by lot `name` and related `product.name` [plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/LotResource.php:51-61]().
- **Sub-Navigation**: Exposes sub-navigation items for viewing, editing, and managing quantities (`ManageQuantities`) [plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/LotResource.php:78-85]().

### Table Configuration (`LotsTable`)
Configured via `LotsTable::configure()`, the table includes:
- Columns for `name`, `product.name`, `reference`, calculated `total_quantity` (via `internalQuantities` sum query), and timestamps [plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/LotResource/Tables/LotsTable.php:26-60]().
- Grouping options by product name, location, and creation date [plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/LotResource/Tables/LotsTable.php:61-69]().
- Bulk action printing for barcode generation using DomPDF (`inventories::filament.clusters.products.lots.actions.print`) [plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/LotResource/Tables/LotsTable.php:118-132]().

**Sources:**
- [plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/LotResource.php:1-97]()
- [plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/LotResource/Tables/LotsTable.php:1-154]()

---

## Serial Number Generation and Constraints

The `Lot` model includes built-in methods to generate sequential serial numbers and batch names.

- `generateLotNames(string $firstLot, int $count)`: Parses numeric segments within the initial string and increments them with zero-padding retention [plugins/webkul/inventories/src/Models/Lot.php:109-134]().
- `getNextSerial(Company $company, Product $product)`: Queries the latest serial number for a given product and company scope, generating the subsequent identifier or defaulting to `'0001'` [plugins/webkul/inventories/src/Models/Lot.php:136-151]().

**Sources:**
- [plugins/webkul/inventories/src/Models/Lot.php:109-151]()
- [plugins/webkul/inventories/resources/lang/en/filament/clusters/operations/resources/operation.php:70-94]()

---

## Expiration and Date Tracking

The `Lot` model tracks several datetime attributes related to shelf life and expiration management:
- `expiration_date`: The hard expiration timestamp [plugins/webkul/inventories/src/Models/Lot.php:48]()
- `use_date`: The recommended use-by date [plugins/webkul/inventories/src/Models/Lot.php:49]()
- `removal_date`: The date when stock should be pulled from inventory [plugins/webkul/inventories/src/Models/Lot.php:50]()
- `alert_date`: The threshold date triggering expiration warnings [plugins/webkul/inventories/src/Models/Lot.php:51]()
- `expiry_reminded`: Boolean flag indicating if an alert notification has been dispatched [plugins/webkul/inventories/src/Models/Lot.php:47]()

**Sources:**
- [plugins/webkul/inventories/src/Models/Lot.php:28-52]()

---

# Page: Warehouse Configuration, Routes and Rules

# Warehouse Configuration, Routes and Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/inventories/database/migrations/2025_01_06_072349_create_inventories_operation_types_table.php](plugins/webkul/inventories/database/migrations/2025_01_06_072349_create_inventories_operation_types_table.php)
- [plugins/webkul/inventories/database/migrations/2026_05_15_103923_create_inventories_putaway_rule_package_types_table.php](plugins/webkul/inventories/database/migrations/2026_05_15_103923_create_inventories_putaway_rule_package_types_table.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/LocationResource.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/LocationResource.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/LocationResource/Pages/CreateLocation.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/LocationResource/Pages/CreateLocation.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/LocationResource/Pages/EditLocation.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/LocationResource/Pages/EditLocation.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/OperationTypeResource.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/OperationTypeResource.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/OperationTypeResource/Pages/CreateOperationType.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/OperationTypeResource/Pages/CreateOperationType.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/OperationTypeResource/Pages/EditOperationType.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/OperationTypeResource/Pages/EditOperationType.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/PackageTypeResource.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/PackageTypeResource.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/ProductCategoryResource.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/ProductCategoryResource.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/PutawayRuleResource.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/PutawayRuleResource.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/RouteResource/Pages/CreateRoute.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/RouteResource/Pages/CreateRoute.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/RouteResource/Pages/EditRoute.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/RouteResource/Pages/EditRoute.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/RuleResource.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/RuleResource.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/RuleResource/Pages/CreateRule.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/RuleResource/Pages/CreateRule.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/RuleResource/Pages/EditRule.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/RuleResource/Pages/EditRule.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/WarehouseResource.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/WarehouseResource.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/WarehouseResource/Pages/CreateWarehouse.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/WarehouseResource/Pages/CreateWarehouse.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/WarehouseResource/Pages/EditWarehouse.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/WarehouseResource/Pages/EditWarehouse.php)
- [plugins/webkul/inventories/src/Http/Requests/ProductRequest.php](plugins/webkul/inventories/src/Http/Requests/ProductRequest.php)
- [plugins/webkul/inventories/src/Http/Resources/V1/ProductResource.php](plugins/webkul/inventories/src/Http/Resources/V1/ProductResource.php)
- [plugins/webkul/inventories/src/Models/Category.php](plugins/webkul/inventories/src/Models/Category.php)
- [plugins/webkul/inventories/src/Models/OperationType.php](plugins/webkul/inventories/src/Models/OperationType.php)
- [plugins/webkul/inventories/src/Models/PutawayRule.php](plugins/webkul/inventories/src/Models/PutawayRule.php)
- [plugins/webkul/inventories/src/Models/Warehouse.php](plugins/webkul/inventories/src/Models/Warehouse.php)
- [plugins/webkul/invoices/src/Models/Category.php](plugins/webkul/invoices/src/Models/Category.php)

</details>



## Purpose and Scope

This page details the implementation of warehouse configuration, operation types, location hierarchies, push-pull routing rules, storage categories, and package types within the AureusERP inventory subsystem. It covers the core Filament resources, Eloquent models, settings flags, and data flows responsible for structuring physical and logical inventory spaces.

---

## Warehouse Resource & Model Architecture

The `WarehouseResource` class provides the Filament admin CRUD interface for managing `Warehouse` records, registered within the `Configurations` cluster (`[plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/WarehouseResource.php:23-33]()`). Warehouses serve as top-level organizational entities that group location hierarchies, operation types, and default routing rules.

The underlying `Warehouse` model extends Eloquent, implements Spatie's `Sortable` interface, and uses the `BelongsToCompany` trait for tenant isolation (`[plugins/webkul/inventories/src/Models/Warehouse.php:35-40]()`).

### Key Model Attributes and Relationships

```mermaid
graph TD
    WarehouseModel["Warehouse (Webkul\Inventory\Models\Warehouse)"] -->|hasMany| Locations["Location (Webkul\Inventory\Models\Location)"]
    WarehouseModel -->|hasMany| OperationTypes["OperationType (Webkul\Inventory\Models\OperationType)"]
    WarehouseModel -->|belongsTo| Company["Company (Webkul\Support\Models\Company)"]
    WarehouseModel -->|belongsTo| ViewLocation["viewLocation (Location)"]
    WarehouseModel -->|belongsTo| LotStockLocation["lotStockLocation (Location)"]
    WarehouseModel -->|belongsTo| InputStockLocation["inputStockLocation (Location)"]
    WarehouseModel -->|belongsTo| OutputStockLocation["outputStockLocation (Location)"]
    WarehouseModel -->|belongsTo| PickType["pickType (OperationType)"]
    WarehouseModel -->|belongsToMany| Routes["Route (Webkul\Inventory\Models\Route)"]
```
*Sources: [plugins/webkul/inventories/src/Models/Warehouse.php:35-212]()*, *[plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/WarehouseResource.php:23-33]()*

The `Warehouse` model defines default locations such as `view_location_id`, `lot_stock_location_id`, `input_stock_location_id`, `qc_stock_location_id`, `output_stock_location_id`, and `pack_stock_location_id` (`[plugins/webkul/inventories/src/Models/Warehouse.php:56-61]()`). It also configures reception, delivery, and manufacture step enums (`[plugins/webkul/inventories/src/Models/Warehouse.php:77-81]`). Record navigation tabs on `WarehouseResource` include views for editing and managing routes (`[plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/WarehouseResource.php:69-76]()`).

Sources: `[plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/WarehouseResource.php:23-88]()`, `[plugins/webkul/inventories/src/Models/Warehouse.php:35-212]()`

---

## Operation Types and Sequences

Operation types define specific workflows for inventory movements, such as receipts, deliveries, internal transfers, and dropships. The `OperationTypeResource` exposes configuration management for `OperationType` models within the configurations cluster (`[plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/OperationTypeResource.php:19-27]()`).

### Operation Type Lifecycle and Creation Flow

```mermaid
graph TD
    CreateOpPage["CreateOperationType (Webkul\Inventory\Filament\Clusters\Configurations\Resources\OperationTypeResource\Pages\CreateOperationType)"] -->|mutateFormDataBeforeCreate| MatchType{"OperationType Enum Match"}
    MatchType -->|INCOMING| SrcSupplier["Source: Supplier Location Type"]
    MatchType -->|OUTGOING| SrcReplenish["Source: Replenish Location in Warehouse"]
    MatchType -->|INTERNAL| SrcReplenish
    MatchType -->|DROPSHIP| SrcSupplier
    CreateOpPage -->|model created event| EnsureSeq["OperationType::ensureSequence()"]
    EnsureSeq -->|SequenceService::ensureFor| SequenceModel["Sequence (Webkul\Support\Models\Sequence)"]
```
*Sources: [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/OperationTypeResource/Pages/CreateOperationType.php:38-75]*, *[plugins/webkul/inventories/src/Models/OperationType.php:161-168]()*

The `CreateOperationType` page intercepts form data prior to record insertion via `mutateFormDataBeforeCreate` to automatically assign default source and destination locations based on the operation type (`[plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/OperationTypeResource/Pages/CreateOperationType.php:38-75]()`). Upon creation, `OperationType::boot()` triggers `ensureSequence()`, which invokes `SequenceService::ensureFor()` to establish code generation rules (`[plugins/webkul/inventories/src/Models/OperationType.php:161-168]()`).

Sources: `[plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/OperationTypeResource.php:19-67]`, `[plugins/webkul/inventories/src/Models/OperationType.php:28-203]`, `[plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/OperationTypeResource/Pages/CreateOperationType.php:13-76]()`

---

## Location and Storage Hierarchy

Locations represent physical or virtual spaces where stock is held, consumed, or produced. Managed via `LocationResource`, the visibility of location configurations is controlled by global warehouse settings (`[plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/LocationResource.php:21-42]()`).

```php
public static function isDiscovered(): bool
{
    if (app()->runningInConsole()) {
        return true;
    }

    return settings(WarehouseSettings::class)->enable_locations;
}
```
*Sources: [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/LocationResource.php:35-42]()*

The `EditLocation` page provides PDF printing capabilities via `Barryvdh\DomPDF\Facade\Pdf` to generate location barcode labels and documents (`[plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/LocationResource/Pages/EditLocation.php:54-68]()`).

Sources: `[plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/LocationResource.php:21-86]`, `[plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/LocationResource/Pages/EditLocation.php:19-78]()`

---

## Push-Pull Rules and Routes

Inventory routing is governed by push-pull rules linking routes, operation types, source locations, and destination locations. The `RuleResource` handles rule definitions when multi-step routes are enabled in settings (`[plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/RuleResource.php:21-42]()`).

```php
public static function isDiscovered(): bool
{
    if (app()->runningInConsole()) {
        return true;
    }

    return settings(WarehouseSettings::class)->enable_multi_steps_routes;
}
```
*Sources: [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/RuleResource.php:35-42]()*

To ensure referential integrity, `RuleResource::getEloquentQuery()` eagerly loads soft-deleted source locations, destination locations, and parent routes (`[plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/RuleResource.php:79-92]()`).

Sources: `[plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/RuleResource.php:21-92]()`

---

## Storage Categories and Package Types

Storage categories and package types structure how items are packed and stored within warehouse locations. The `PackageTypeResource` provides administrative CRUD capabilities for `PackageType` models (`[plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/PackageTypeResource.php:20-33]()`).

Package types are conditionally discovered based on operation settings:

```php
public static function isDiscovered(): bool
{
    if (app()->runningInConsole()) {
        return true;
    }

    return settings(OperationSettings::class)->enable_packages;
}
```
*Sources: [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/PackageTypeResource.php:44-51]()*

Sources: `[plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/PackageTypeResource.php:20-77]()`

---

# Page: Barcode Scanning App

# Barcode Scanning App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/barcode/resources/dist/barcode.css](plugins/webkul/barcode/resources/dist/barcode.css)
- [plugins/webkul/barcode/resources/dist/barcode.js](plugins/webkul/barcode/resources/dist/barcode.js)
- [plugins/webkul/barcode/resources/lang/ar/app.php](plugins/webkul/barcode/resources/lang/ar/app.php)
- [plugins/webkul/barcode/resources/lang/en/app.php](plugins/webkul/barcode/resources/lang/en/app.php)
- [plugins/webkul/barcode/resources/lang/es/app.php](plugins/webkul/barcode/resources/lang/es/app.php)
- [plugins/webkul/barcode/resources/lang/fr/app.php](plugins/webkul/barcode/resources/lang/fr/app.php)
- [plugins/webkul/barcode/resources/lang/pt_BR/app.php](plugins/webkul/barcode/resources/lang/pt_BR/app.php)
- [plugins/webkul/barcode/resources/views/components/sidebar/native.blade.php](plugins/webkul/barcode/resources/views/components/sidebar/native.blade.php)
- [plugins/webkul/barcode/resources/views/components/sidebar/web.blade.php](plugins/webkul/barcode/resources/views/components/sidebar/web.blade.php)
- [plugins/webkul/barcode/resources/views/layouts/app.blade.php](plugins/webkul/barcode/resources/views/layouts/app.blade.php)
- [plugins/webkul/barcode/resources/views/livewire/adjustments.blade.php](plugins/webkul/barcode/resources/views/livewire/adjustments.blade.php)
- [plugins/webkul/barcode/resources/views/livewire/dashboard.blade.php](plugins/webkul/barcode/resources/views/livewire/dashboard.blade.php)
- [plugins/webkul/barcode/resources/views/livewire/operation.blade.php](plugins/webkul/barcode/resources/views/livewire/operation.blade.php)
- [plugins/webkul/barcode/resources/views/livewire/transfers.blade.php](plugins/webkul/barcode/resources/views/livewire/transfers.blade.php)
- [plugins/webkul/barcode/routes/web.php](plugins/webkul/barcode/routes/web.php)
- [plugins/webkul/barcode/src/BarcodeServiceProvider.php](plugins/webkul/barcode/src/BarcodeServiceProvider.php)
- [plugins/webkul/barcode/src/Livewire/Adjustments.php](plugins/webkul/barcode/src/Livewire/Adjustments.php)
- [plugins/webkul/barcode/src/Livewire/Dashboard.php](plugins/webkul/barcode/src/Livewire/Dashboard.php)
- [plugins/webkul/barcode/src/Livewire/Operation.php](plugins/webkul/barcode/src/Livewire/Operation.php)
- [plugins/webkul/barcode/src/Livewire/Transfers.php](plugins/webkul/barcode/src/Livewire/Transfers.php)
- [plugins/webkul/barcode/src/Support/NativeApp.php](plugins/webkul/barcode/src/Support/NativeApp.php)
- [plugins/webkul/barcode/src/Support/Navigation.php](plugins/webkul/barcode/src/Support/Navigation.php)
- [plugins/webkul/barcode/tests/Feature/BarcodeAdjustmentsTest.php](plugins/webkul/barcode/tests/Feature/BarcodeAdjustmentsTest.php)
- [plugins/webkul/plugin-manager/src/Filament/Resources/PluginResource/Tables/PluginsTable.php](plugins/webkul/plugin-manager/src/Filament/Resources/PluginResource/Tables/PluginsTable.php)
- [public/css/barcode/barcode.css](public/css/barcode/barcode.css)
- [public/js/barcode/barcode.js](public/js/barcode/barcode.js)

</details>



The Barcode Scanning App (`webkul/barcode`) is a specialized plugin within AureusERP that provides a streamlined, mobile-friendly interface for warehouse operators to manage inventory operations, transfers, adjustments, and manufacturing orders via barcode scanning and direct touch interactions. 

---

## 1. Plugin Registration and Routing Architecture

The barcode plugin is registered through `Webkul\Barcode\BarcodeServiceProvider`, which extends `Webkul\PluginManager\PackageServiceProvider`. It depends on the `inventories` plugin and registers its custom Livewire components, routes, styles, and scripts during the package boot cycle.

```mermaid
graph TD
    A["BarcodeServiceProvider"] -->|configureCustomPackage| B["PackageDefinition"]
    A -->|packageBooted| C["Livewire Components Register"]
    A -->|packageBooted| D["FilamentAsset Register"]
    C --> E["Operation"]
    C --> F["Transfers"]
    C --> G["Adjustments"]
    C --> H["Dashboard"]

    classDef default stroke:#000,fill:none;
```
Sources: `[plugins/webkul/barcode/src/BarcodeServiceProvider.php:21-65]()`

Routes are defined under `plugins/webkul/barcode/routes/web.php` and are restricted to the admin panel using the `SetUpPanel::class.string.':admin'` middleware and protected by a dedicated `Authenticate` middleware layer.

```mermaid
graph TD
    R1["routes/web.php"] -->|'/admin/barcode'| R2["SetUpPanel:admin"]
    R2 --> R3["Login Route (Login::class)"]
    R2 --> R4["Authenticate::class Middleware"]
    R4 --> R5["Dashboard (Dashboard::class)"]
    R4 --> R6["Adjustments (Adjustments::class)"]
    R4 --> R7["Transfers (OperationType -> Transfers::class)"]
    R4 --> R8["Operation (OperationType & Operation -> Operation::class)"]

    classDef default stroke:#000,fill:none;
```
Sources: `[plugins/webkul/barcode/routes/web.php:1-41]()`, `[plugins/webkul/barcode/src/BarcodeServiceProvider.php:45-50]()`

---

## 2. Livewire Core Screens and Components

The application relies on several Livewire components to render real-time UI views optimized for mobile and handheld barcode scanners:

### Transfers Screen (`Transfers.php`)
The `Transfers` component lists operations associated with a specific `OperationType`. It supports searching operations by reference, viewing transfer states, and dynamically loading more records via pagination.

```mermaid
graph TD
    T1["Transfers Route"] -->|GET /operations/{operationType}| T2["Webkul\Barcode\Livewire\Transfers"]
    T2 -->|renders| T3["plugins/webkul/barcode/resources/views/livewire/transfers.blade.php"]
    T3 -->|alpineScanner| T4["Html5Qrcode Reader"]
    T3 -->|wire:submit| T5["openOperation()"]

    classDef default stroke:#000,fill:none;
```
Sources: `[plugins/webkul/barcode/src/Livewire/Transfers.php]`, `[plugins/webkul/barcode/resources/views/livewire/transfers.blade.php:1-105]()`, `[plugins/webkul/barcode/routes/web.php:33]()`

### Operation Screen (`Operation.php`)
The `Operation` component handles specific inventory movements (Receipts, Deliveries, Internal Transfers). It tracks counted quantities per move line, resolves scanned barcodes (products, lots, packages, or move lines), and supports editing move-line details such as source locations, quantities, and lot/serial numbers.

```mermaid
graph TD
    O1["Operation Route"] -->|GET /operations/{operationType}/transfers/{operation}| O2["Webkul\Barcode\Livewire\Operation"]
    O2 -->|renders| O3["plugins/webkul/barcode/resources/views/livewire/operation.blade.php"]
    O2 -->|scan() / resolveScan()| O4["MoveLine Quantities Update"]
    O2 -->|confirmMoveLineEdit()| O5["Inventory Database Commit"]

    classDef default stroke:#000,fill:none;
```
Sources: `[plugins/webkul/barcode/src/Livewire/Operation.php:28-174]()`, `[plugins/webkul/barcode/resources/views/livewire/operation.blade.php:1-113]()`, `[plugins/webkul/barcode/routes/web.php:34]()`

### Adjustments Screen (`Adjustments.php`)
The `Adjustments` component provides inventory counting by location, product, or lot. Operators can scan items to increment counted quantities or set absolute values, computing differences against on-hand quantities before applying adjustments to stock.

```mermaid
graph TD
    A1["Adjustments Route"] -->|GET /inventory-adjustments| A2["Webkul\Barcode\Livewire\Adjustments"]
    A2 -->|renders| A3["plugins/webkul/barcode/resources/views/livewire/adjustments.blade.php"]
    A2 -->|confirmQuantityEdit()| A4["ProductQuantity Stock Adjustment"]

    classDef default stroke:#000,fill:none;
```
Sources: `[plugins/webkul/barcode/src/Livewire/Adjustments.php]`, `[plugins/webkul/barcode/resources/views/livewire/adjustments.blade.php:1-103]()`, `[plugins/webkul/barcode/routes/web.php:32]()`

---

## 3. Barcode Scanner and Client-Side Integration

Client-side camera scanning is powered by an Alpine.js data component (`barcodeScanner`) wrapping the `Html5Qrcode` library. The scanner script is registered as a Filament asset and injected into the barcode app layout.

```mermaid
graph TD
    JS1["plugins/webkul/barcode/resources/dist/barcode.js"] -->|alpine:init| JS2["Alpine.data('barcodeScanner')"]
    JS2 -->|start()| JS3["Html5Qrcode(#barcode-reader)"]
    JS3 -->|decodedText| JS4["Livewire Wire.set(property, decodedText)"]
    JS4 -->|trigger| JS5["Livewire Action Execution ($wire[action]())"]

    classDef default stroke:#000,fill:none;
```
Sources: `[plugins/webkul/barcode/resources/dist/barcode.js:10-176]()`, `[plugins/webkul/barcode/src/BarcodeServiceProvider.php:52-56]()`

---

## 4. Native App Support and Authentication

The barcode plugin layout (`plugins/webkul/barcode/resources/views/layouts/app.blade.php`) integrates with NativePHP remote and mobile bridges via `Webkul\Barcode\Support\NativeApp`. When native navigation is enabled, custom mobile headers and native shell persistence middleware are utilized.

```mermaid
graph TD
    L1["layouts/app.blade.php"] -->|NativeApp::usesNativeNavigation()| L2{"Native Shell Enabled?"}
    L2 -->|Yes| L3["Render Native Header & Sidebar Components"]
    L2 -->|No| L4["Render Web Header & Standard Layout"]
    L1 --> L5["<x-nativephp-remote::bridge-scripts />"]

    classDef default stroke:#000,fill:none;
```
Sources: `[plugins/webkul/barcode/resources/views/layouts/app.blade.php:1-107]()`, `[plugins/webkul/barcode/routes/web.php:14-15]()`

---

# Page: Product Management

# Product Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/accounts/src/Filament/Resources/ProductResource.php](plugins/webkul/accounts/src/Filament/Resources/ProductResource.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/ProductResource.php](plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/ProductResource.php)
- [plugins/webkul/inventories/src/Models/Product.php](plugins/webkul/inventories/src/Models/Product.php)
- [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/ProductResource.php](plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/ProductResource.php)
- [plugins/webkul/products/resources/lang/ar/filament/resources/product.php](plugins/webkul/products/resources/lang/ar/filament/resources/product.php)
- [plugins/webkul/products/resources/lang/en/filament/resources/product.php](plugins/webkul/products/resources/lang/en/filament/resources/product.php)
- [plugins/webkul/products/resources/lang/es/filament/resources/category.php](plugins/webkul/products/resources/lang/es/filament/resources/category.php)
- [plugins/webkul/products/resources/lang/es/filament/resources/packaging.php](plugins/webkul/products/resources/lang/es/filament/resources/packaging.php)
- [plugins/webkul/products/resources/lang/es/filament/resources/product.php](plugins/webkul/products/resources/lang/es/filament/resources/product.php)
- [plugins/webkul/products/src/Filament/Resources/ProductResource.php](plugins/webkul/products/src/Filament/Resources/ProductResource.php)
- [plugins/webkul/products/src/Filament/Resources/ProductResource/Tables/ProductsTable.php](plugins/webkul/products/src/Filament/Resources/ProductResource/Tables/ProductsTable.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Products/Resources/ProductResource.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Products/Resources/ProductResource.php)
- [plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource.php](plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource.php)
- [plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/CreateProduct.php](plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/CreateProduct.php)
- [plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/EditProduct.php](plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/EditProduct.php)
- [plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ListProducts.php](plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ListProducts.php)
- [plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ManageAttributes.php](plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ManageAttributes.php)
- [plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ManageMoves.php](plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ManageMoves.php)
- [plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ManageVariants.php](plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ManageVariants.php)
- [plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ViewProduct.php](plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ViewProduct.php)

</details>



## Purpose and Scope

Product Management defines sellable items, services, raw materials, and their variants within AureusERP. It serves as a foundational catalog integrated across Sales, Purchase, Inventory, Manufacturing, and Accounting modules. 

The core resource classes and models manage product definitions, pricing, tracking modes, and relationships:
- `Webkul\Product\Filament\Resources\ProductResource` [plugins/webkul/products/src/Filament/Resources/ProductResource.php:21-22]()
- `Webkul\Inventory\Models\Product` [plugins/webkul/inventories/src/Models/Product.php:27-28]()
- Cluster-specific product resources in Invoices, Inventory, Sales, and Purchasing plugins [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/ProductResource.php:24-25](), [plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/ProductResource.php:21-22](), [plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource.php:23-24](), [plugins/webkul/purchases/src/Filament/Admin/Clusters/Products/Resources/ProductResource.php:24-25]()

This page provides a high-level overview. For deep technical configurations, see [Product Configuration](#7.1). For variant management, see [Product Attributes and Variants](#7.2).

### Product Resource Inheritance Hierarchy

```mermaid
graph TB
    subgraph "Base Product Package"
        BaseProductResource["Webkul\Product\Filament\Resources\ProductResource"]
        BaseProduct["Webkul\Product\Models\Product"]
    end

    subgraph "Plugin Extensions"
        InventoryProduct["Webkul\Inventory\Models\Product"]
        InventoryProductResource["Webkul\Inventory\Filament\Clusters\Products\Resources\ProductResource"]
        InvoiceProductResource["Webkul\Invoice\Filament\Clusters\Vendors\Resources\ProductResource"]
        SaleProductResource["Webkul\Sale\Filament\Clusters\Products\Resources\ProductResource"]
        PurchaseProductResource["Webkul\Purchase\Filament\Admin\Clusters\Products\Resources\ProductResource"]
    end

    BaseProduct --> InventoryProduct
    BaseProductResource --> InventoryProductResource
    BaseProductResource --> InvoiceProductResource
    BaseProductResource --> SaleProductResource
    BaseProductResource --> PurchaseProductResource
```

Sources: [plugins/webkul/products/src/Filament/Resources/ProductResource.php:21-22](), [plugins/webkul/inventories/src/Models/Product.php:27-28](), [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/ProductResource.php:24-25](), [plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/ProductResource.php:21-22](), [plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource.php:23-24](), [plugins/webkul/purchases/src/Filament/Admin/Clusters/Products/Resources/ProductResource.php:24-25]()

---

## 7.1 Product Configuration

Product configuration encompasses core attributes, types (`ProductType` enum), units of measure (UOM), storable flags (`is_storable`), barcode uniqueness constraints, packaging, categories, and price lists. Products are organized through Filament forms, infolists, and tables (`ProductForm`, `ProductInfolist`, `ProductsTable`).

The base resource handles dynamic UOM defaulting based on product type (such as resolving working hours for services via `getDefaultUomIdByProductType`) and merges custom form/table fields [plugins/webkul/products/src/Filament/Resources/ProductResource.php:58-141]().

For detailed documentation on form sections, UOM resolution logic, barcode validation, and pricing configurations, see [Product Configuration](#7.1).

Sources: [plugins/webkul/products/src/Filament/Resources/ProductResource.php:13-19](), [plugins/webkul/products/src/Filament/Resources/ProductResource.php:58-141]()

---

## 7.2 Product Attributes and Variants

Products support configurable variants through parent-child relationships where `is_configurable` enables attribute mapping and variant generation. The subsystem manages attributes via `AttributeResource`, specialized pages like `ManageAttributes` and `ManageVariants`, actions like `GenerateVariantsAction`, registry tracking via `ProductUsageRegistry`, and safety guards such as `VariantInUseException`.

Modules like Sales extend variant management by conditionally enforcing settings checks (e.g., `ProductSettings::enable_variants`) in classes such as `ManageVariants` [plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ManageVariants.php:9-26]().

For detailed information on attribute management, variant generation workflows, and usage protections, see [Product Attributes and Variants](#7.2).

Sources: [plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ManageVariants.php:9-26](), [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/ProductResource.php:50-51]()

---

# Page: Product Configuration

# Product Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/accounts/resources/lang/en/enums/tax-include-override.php](plugins/webkul/accounts/resources/lang/en/enums/tax-include-override.php)
- [plugins/webkul/accounts/src/Enums/TaxIncludeOverride.php](plugins/webkul/accounts/src/Enums/TaxIncludeOverride.php)
- [plugins/webkul/accounts/src/Filament/Resources/ProductResource.php](plugins/webkul/accounts/src/Filament/Resources/ProductResource.php)
- [plugins/webkul/inventories/resources/lang/ar/filament/clusters/products/resources/product/actions/update-quantity.php](plugins/webkul/inventories/resources/lang/ar/filament/clusters/products/resources/product/actions/update-quantity.php)
- [plugins/webkul/inventories/resources/lang/ar/filament/clusters/products/resources/product/pages/edit-product.php](plugins/webkul/inventories/resources/lang/ar/filament/clusters/products/resources/product/pages/edit-product.php)
- [plugins/webkul/inventories/resources/lang/en/filament/clusters/products/resources/product/actions/update-quantity.php](plugins/webkul/inventories/resources/lang/en/filament/clusters/products/resources/product/actions/update-quantity.php)
- [plugins/webkul/inventories/resources/lang/en/filament/clusters/products/resources/product/pages/edit-product.php](plugins/webkul/inventories/resources/lang/en/filament/clusters/products/resources/product/pages/edit-product.php)
- [plugins/webkul/inventories/resources/lang/es/filament/clusters/products/resources/product/pages/edit-product.php](plugins/webkul/inventories/resources/lang/es/filament/clusters/products/resources/product/pages/edit-product.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/ProductResource.php](plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/ProductResource.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/ProductResource/Actions/UpdateQuantityAction.php](plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/ProductResource/Actions/UpdateQuantityAction.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/ProductResource/Pages/EditProduct.php](plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/ProductResource/Pages/EditProduct.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ViewProduct.php](plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ViewProduct.php)
- [plugins/webkul/inventories/src/Models/Product.php](plugins/webkul/inventories/src/Models/Product.php)
- [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/ProductResource.php](plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/ProductResource.php)
- [plugins/webkul/products/database/migrations/2026_09_24_000000_add_unique_barcode_to_products_products_table.php](plugins/webkul/products/database/migrations/2026_09_24_000000_add_unique_barcode_to_products_products_table.php)
- [plugins/webkul/products/resources/lang/ar/filament/resources/product.php](plugins/webkul/products/resources/lang/ar/filament/resources/product.php)
- [plugins/webkul/products/resources/lang/en/filament/resources/product.php](plugins/webkul/products/resources/lang/en/filament/resources/product.php)
- [plugins/webkul/products/resources/lang/es/filament/resources/category.php](plugins/webkul/products/resources/lang/es/filament/resources/category.php)
- [plugins/webkul/products/resources/lang/es/filament/resources/packaging.php](plugins/webkul/products/resources/lang/es/filament/resources/packaging.php)
- [plugins/webkul/products/resources/lang/es/filament/resources/product.php](plugins/webkul/products/resources/lang/es/filament/resources/product.php)
- [plugins/webkul/products/src/Filament/Resources/PackagingResource.php](plugins/webkul/products/src/Filament/Resources/PackagingResource.php)
- [plugins/webkul/products/src/Filament/Resources/PackagingResource/Pages/ManagePackagings.php](plugins/webkul/products/src/Filament/Resources/PackagingResource/Pages/ManagePackagings.php)
- [plugins/webkul/products/src/Filament/Resources/PackagingResource/Schemas/PackagingForm.php](plugins/webkul/products/src/Filament/Resources/PackagingResource/Schemas/PackagingForm.php)
- [plugins/webkul/products/src/Filament/Resources/ProductResource.php](plugins/webkul/products/src/Filament/Resources/ProductResource.php)
- [plugins/webkul/products/src/Filament/Resources/ProductResource/Pages/CreateProduct.php](plugins/webkul/products/src/Filament/Resources/ProductResource/Pages/CreateProduct.php)
- [plugins/webkul/products/src/Filament/Resources/ProductResource/Pages/EditProduct.php](plugins/webkul/products/src/Filament/Resources/ProductResource/Pages/EditProduct.php)
- [plugins/webkul/products/src/Filament/Resources/ProductResource/Pages/ViewProduct.php](plugins/webkul/products/src/Filament/Resources/ProductResource/Pages/ViewProduct.php)
- [plugins/webkul/products/src/Filament/Resources/ProductResource/Schemas/ProductForm.php](plugins/webkul/products/src/Filament/Resources/ProductResource/Schemas/ProductForm.php)
- [plugins/webkul/products/src/Filament/Resources/ProductResource/Tables/ProductsTable.php](plugins/webkul/products/src/Filament/Resources/ProductResource/Tables/ProductsTable.php)
- [plugins/webkul/products/src/Http/Requests/PackagingRequest.php](plugins/webkul/products/src/Http/Requests/PackagingRequest.php)
- [plugins/webkul/products/src/Http/Requests/ProductRequest.php](plugins/webkul/products/src/Http/Requests/ProductRequest.php)
- [plugins/webkul/products/src/Models/Packaging.php](plugins/webkul/products/src/Models/Packaging.php)
- [plugins/webkul/products/src/ProductServiceProvider.php](plugins/webkul/products/src/ProductServiceProvider.php)
- [plugins/webkul/products/src/Rules/UniqueBarcode.php](plugins/webkul/products/src/Rules/UniqueBarcode.php)
- [plugins/webkul/products/tests/Feature/Workflows/BarcodeUniquenessTest.php](plugins/webkul/products/tests/Feature/Workflows/BarcodeUniquenessTest.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Configurations/Resources/VendorPriceResource.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Configurations/Resources/VendorPriceResource.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Products/Resources/ProductResource.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Products/Resources/ProductResource.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Products/Resources/ProductResource/Pages/ManageVendors.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Products/Resources/ProductResource/Pages/ManageVendors.php)
- [plugins/webkul/purchases/src/Models/Product.php](plugins/webkul/purchases/src/Models/Product.php)
- [plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource.php](plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource.php)
- [plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/CreateProduct.php](plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/CreateProduct.php)
- [plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/EditProduct.php](plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/EditProduct.php)
- [plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ListProducts.php](plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ListProducts.php)
- [plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ManageAttributes.php](plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ManageAttributes.php)
- [plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ManageMoves.php](plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ManageMoves.php)
- [plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ManageVariants.php](plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ManageVariants.php)
- [plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ViewProduct.php](plugins/webkul/sales/src/Filament/Clusters/Products/Resources/ProductResource/Pages/ViewProduct.php)
- [plugins/webkul/support/src/Database/Factories/Concerns/HasCompanyDefault.php](plugins/webkul/support/src/Database/Factories/Concerns/HasCompanyDefault.php)
- [plugins/webkul/support/src/Models/ActivityPlan.php](plugins/webkul/support/src/Models/ActivityPlan.php)
- [plugins/webkul/support/src/Models/UtmCampaign.php](plugins/webkul/support/src/Models/UtmCampaign.php)
- [plugins/webkul/time-off/src/Models/LeaveAllocation.php](plugins/webkul/time-off/src/Models/LeaveAllocation.php)

</details>



## Purpose and Scope

This document details the technical implementation of product configuration within the AureusERP `products` and `inventories` plugins. It covers `Webkul\Product\Filament\Resources\ProductResource`, `Webkul\Product\Filament\Resources\ProductResource\Schemas\ProductForm`, the `ProductType` enumeration, Units of Measure (`UOM`) resolution logic, the `is_storable` property, composite unique barcode validation via `Webkul\Product\Rules\UniqueBarcode`, packaging configuration using `Webkul\Product\Filament\Resources\PackagingResource`, and category/price list configurations.

Sources:
- [plugins/webkul/products/src/Filament/Resources/ProductResource.php:21-142]()
- [plugins/webkul/products/src/Filament/Resources/ProductResource/Schemas/ProductForm.php:27-59]()

---

## ProductResource & ProductForm Architecture

Products are managed through Filament resources and schema definitions spread across the modular architecture. The core resource class `Webkul\Product\Filament\Resources\ProductResource` registers global search fields, model labels, custom form/infolist injections via `Webkul\Field\Filament\Traits\HasCustomFields`, and eager-loaded relations.

```mermaid
flowchart TB
    subgraph "Product Resource & Schema Space"
        PR["ProductResource\n(plugins/webkul/products/src/Filament/Resources/ProductResource.php)"]
        PF["ProductForm\n(plugins/webkul/products/src/Filament/Resources/ProductResource/Schemas/ProductForm.php)"]
        PT["ProductsTable\n(plugins/webkul/products/src/Filament/Resources/ProductResource/Tables/ProductsTable.php)"]
        Reg["ProductSchemaRegistry\n(plugins/webkul/products/src/Filament/Resources/ProductResource/Support/ProductSchemaRegistry.php)"]
        UB["UniqueBarcode Rule\n(plugins/webkul/products/src/Rules/UniqueBarcode.php)"]
    end

    subgraph "Model Space"
        BaseProd["Webkul\Product\Models\Product"]
        InvProd["Webkul\Inventory\Models\Product"]
    end

    PR -->|configures form| PF
    PR -->|configures table| PT
    PR -->|eager loads UOM & Registry| BaseProd
    PF -->|renders slots| Reg
    PF -->|validates barcode| UB
    BaseProd <|-- InvProd
```

Sources:
- [plugins/webkul/products/src/Filament/Resources/ProductResource.php:21-114]()
- [plugins/webkul/products/src/Filament/Resources/ProductResource/Schemas/ProductForm.php:29-59]()
- [plugins/webkul/inventories/src/Models/Product.php:27-55]()

---

## Product Types and UOM Resolution

The `ProductType` Enum controls whether a product is treated as a physical good or a non-physical service. When a user toggles the `type` field in `ProductForm`, the `afterStateUpdated` closure dynamically sets default Units of Measure (`uom_id` and `uom_po_id`) by invoking `ProductResource::getDefaultUomIdByProductType()`.

```mermaid
graph LR
    subgraph "Enum & Resolution Space"
        PT["ProductType Enum\n(Webkul\Product\Enums\ProductType)"]
        UomLogic["ProductResource::getDefaultUomIdByProductType()\n(plugins/webkul/products/src/Filament/Resources/ProductResource.php:116-141)"]
        UomModel["Webkul\Support\Models\UOM"]
    end

    PT -->|selects type| UomLogic
    UomLogic -->|if SERVICE| Hours["Working Time / Hours Category"]
    UomLogic -->|if GOODS| Unit["Unit Category"]
    Hours --> UomModel
    Unit --> UomModel
```

- **`ProductType::GOODS`**: Default physical products requiring inventory operations, logistics properties (weight/volume), and unit categories.
- **`ProductType::SERVICE`**: Non-storable service offerings. Resolves default UOMs to the `Working Time` category (`Hours`).

Sources:
- [plugins/webkul/products/src/Filament/Resources/ProductResource.php:116-141]()
- [plugins/webkul/products/src/Filament/Resources/ProductResource/Schemas/ProductForm.php:134-148]()

---

## Storable Flag, Tracking, and Inventory Validations

For inventory-tracked plugins (`Webkul\Inventory\Models\Product`), the `is_storable` boolean flag distinguishes storable goods from consumables and services. 

### Before-Save Guards (`EditProduct`)
When updating a product in inventory contexts (`plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/ProductResource/Pages/EditProduct.php`), several business rule validations execute before saving:
1. **Reordering Rules Check**: If `is_storable` is set to `false` while reordering rules (`orderPoints`) exist, execution halts with a persistent notification.
2. **Move History Check**: Toggling `is_storable` is prohibited if completed move lines (`MoveState::DONE`) or reserved stock (`MoveState::ASSIGNED`) exist.
3. **Available Quantity Check**: Disabling `is_storable` requires zero available quantity (`available_qty` checked against `uom->rounding`).
4. **Tracking Updates**: Upgrading tracking from quantity-only (`ProductTracking::QTY`) to `LOT` or `SERIAL` requires existing internal inventory stock to be associated with valid lot records.

Sources:
- [plugins/webkul/inventories/src/Models/Product.php:39-52]()
- [plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/ProductResource/Pages/EditProduct.php:17-100]()

---

## Barcode Uniqueness and Validation Rules

Barcodes are enforced to be unique per company via database-level composite unique constraints and form-level validation rules.

```mermaid
sequenceDiagram
    participant User as Filament Admin
    participant Form as ProductForm
    participant Rule as UniqueBarcode Rule
    participant DB as products_products Table

    User->>Form: Enter Barcode & Company
    Form->>Rule: Webkul\Product\Rules\UniqueBarcode(company_id, record)
    Rule->>DB: Query LOWER(barcode) & company_id
    alt Duplicate Found in Same Company
        DB-->>Rule: Exists Match
        Rule-->>Form: Validation Error (Unique constraint violation)
        Form-->>User: Show Validation Message
    else Unique Barcode
        DB-->>Rule: No Match
        Rule-->>Form: Pass
        Form->>DB: Save/Update Record
    end
```

### Migration and Constraint
Migration `2026_09_24_000000_add_unique_barcode_to_products_products_table.php` cleans up duplicate blank or matching barcodes per company, setting duplicates to `null`, and applies a composite unique index on `['company_id', 'barcode']`.

Sources:
- [plugins/webkul/products/src/Filament/Resources/ProductResource/Schemas/ProductForm.php:152-155]()
- [plugins/webkul/products/src/Rules/UniqueBarcode.php]()
- [plugins/webkul/products/database/migrations/2026_09_24_000000_add_unique_barcode_to_products_products_table.php:14-57]()

---

## Packaging Configuration

Product packaging defines how items are grouped into containers, boxes, or pallets for logistics and warehouse operations.

```mermaid
graph TB
    subgraph "Packaging Space"
        PR["PackagingResource\n(plugins/webkul/products/src/Filament/Resources/PackagingResource.php)"]
        Model["Webkul\Product\Models\Packaging"]
        Form["PackagingForm\n(plugins/webkul/products/src/Filament/Resources/PackagingResource/Schemas/PackagingForm.php)"]
        Table["PackagingsTable\n(plugins/webkul/products/src/Filament/Resources/PackagingResource/Tables/PackagingsTable.php)"]
    end

    PR -->|manages model| Model
    PR -->|renders schema| Form
    PR -->|renders table| Table
```

### Packaging Attributes
| Field | Description | Required |
|-------|-------------|----------|
| `name` | Packaging identifier name | Yes |
| `barcode` | Packaging barcode | No |
| `product_id` | Foreign key to `products_products` | Yes |
| `qty` | Number of base units contained | Yes |
| `company_id` | Multi-tenant company context | No |

Sources:
- [plugins/webkul/products/src/Filament/Resources/PackagingResource.php:13-33]()
- [plugins/webkul/products/src/Models/Packaging.php]()

---

## Categories, Price Lists, and System Integration

Products are organized hierarchically via categories (`Webkul\Product\Models\Category`) and tagged using `products_tags`. 

- **Category Assignment**: Mandatory on the `ProductForm` settings section (`category_id`).
- **Price Lists & Rules**: Supported through price rule migrations and relational models (`products_price_lists` and consolidated price list infrastructure) allowing dynamic pricing rules based on customer tiers or quantity breaks.

Sources:
- [plugins/webkul/products/src/Filament/Resources/ProductResource/Schemas/ProductForm.php:156-159]()
- [plugins/webkul/products/src/ProductServiceProvider.php:30-49]()

---

# Page: Product Attributes and Variants

# Product Attributes and Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/products/resources/lang/ar/exceptions/variant-in-use.php](plugins/webkul/products/resources/lang/ar/exceptions/variant-in-use.php)
- [plugins/webkul/products/resources/lang/ar/filament/resources/attribute.php](plugins/webkul/products/resources/lang/ar/filament/resources/attribute.php)
- [plugins/webkul/products/resources/lang/ar/filament/resources/attribute/pages/edit-attribute.php](plugins/webkul/products/resources/lang/ar/filament/resources/attribute/pages/edit-attribute.php)
- [plugins/webkul/products/resources/lang/ar/filament/resources/attribute/pages/view-attribute.php](plugins/webkul/products/resources/lang/ar/filament/resources/attribute/pages/view-attribute.php)
- [plugins/webkul/products/resources/lang/en/exceptions/variant-in-use.php](plugins/webkul/products/resources/lang/en/exceptions/variant-in-use.php)
- [plugins/webkul/products/resources/lang/en/filament/resources/attribute.php](plugins/webkul/products/resources/lang/en/filament/resources/attribute.php)
- [plugins/webkul/products/resources/lang/en/filament/resources/attribute/pages/edit-attribute.php](plugins/webkul/products/resources/lang/en/filament/resources/attribute/pages/edit-attribute.php)
- [plugins/webkul/products/resources/lang/en/filament/resources/attribute/pages/view-attribute.php](plugins/webkul/products/resources/lang/en/filament/resources/attribute/pages/view-attribute.php)
- [plugins/webkul/products/resources/lang/en/filament/resources/product/actions/generate-variants.php](plugins/webkul/products/resources/lang/en/filament/resources/product/actions/generate-variants.php)
- [plugins/webkul/products/resources/lang/es/exceptions/variant-in-use.php](plugins/webkul/products/resources/lang/es/exceptions/variant-in-use.php)
- [plugins/webkul/products/resources/lang/es/filament/resources/attribute.php](plugins/webkul/products/resources/lang/es/filament/resources/attribute.php)
- [plugins/webkul/products/resources/lang/es/filament/resources/attribute/pages/edit-attribute.php](plugins/webkul/products/resources/lang/es/filament/resources/attribute/pages/edit-attribute.php)
- [plugins/webkul/products/resources/lang/es/filament/resources/attribute/pages/view-attribute.php](plugins/webkul/products/resources/lang/es/filament/resources/attribute/pages/view-attribute.php)
- [plugins/webkul/products/resources/lang/pt_BR/exceptions/variant-in-use.php](plugins/webkul/products/resources/lang/pt_BR/exceptions/variant-in-use.php)
- [plugins/webkul/products/src/Exceptions/VariantInUseException.php](plugins/webkul/products/src/Exceptions/VariantInUseException.php)
- [plugins/webkul/products/src/Filament/Resources/AttributeResource.php](plugins/webkul/products/src/Filament/Resources/AttributeResource.php)
- [plugins/webkul/products/src/Filament/Resources/AttributeResource/Pages/EditAttribute.php](plugins/webkul/products/src/Filament/Resources/AttributeResource/Pages/EditAttribute.php)
- [plugins/webkul/products/src/Filament/Resources/AttributeResource/Pages/ViewAttribute.php](plugins/webkul/products/src/Filament/Resources/AttributeResource/Pages/ViewAttribute.php)
- [plugins/webkul/products/src/Filament/Resources/ProductResource/Actions/GenerateVariantsAction.php](plugins/webkul/products/src/Filament/Resources/ProductResource/Actions/GenerateVariantsAction.php)
- [plugins/webkul/products/src/Filament/Resources/ProductResource/Pages/ManageAttributes.php](plugins/webkul/products/src/Filament/Resources/ProductResource/Pages/ManageAttributes.php)
- [plugins/webkul/products/src/Http/Controllers/API/V1/ProductAttributeController.php](plugins/webkul/products/src/Http/Controllers/API/V1/ProductAttributeController.php)
- [plugins/webkul/products/src/Http/Controllers/API/V1/ProductVariantController.php](plugins/webkul/products/src/Http/Controllers/API/V1/ProductVariantController.php)
- [plugins/webkul/products/src/Models/Attribute.php](plugins/webkul/products/src/Models/Attribute.php)
- [plugins/webkul/products/src/Models/AttributeOption.php](plugins/webkul/products/src/Models/AttributeOption.php)
- [plugins/webkul/products/src/Models/Product.php](plugins/webkul/products/src/Models/Product.php)
- [plugins/webkul/products/src/Models/ProductAttribute.php](plugins/webkul/products/src/Models/ProductAttribute.php)
- [plugins/webkul/products/src/Support/ProductUsageRegistry.php](plugins/webkul/products/src/Support/ProductUsageRegistry.php)
- [plugins/webkul/products/tests/Feature/Workflows/ProductUsageRegistryTest.php](plugins/webkul/products/tests/Feature/Workflows/ProductUsageRegistryTest.php)

</details>



## Purpose and Scope

This document provides detailed technical documentation on the Product Attributes and Variants system in Aureus ERP. The system enables the creation of configurable products with multiple variants based on attributes such as size, color, material, etc. This documentation covers the data model, management interfaces (`AttributeResource`, `ManageAttributes`, `ManageVariants`), variant generation logic (`GenerateVariantsAction`), usage registries (`ProductUsageRegistry`), and exception handling (`VariantInUseException`). For information about basic product creation and configuration, see page 7.1 (Product Configuration).

Sources:
- [plugins/webkul/products/src/Filament/Resources/AttributeResource.php:1-38]()
- [plugins/webkul/products/src/Filament/Resources/ProductResource/Pages/ManageAttributes.php:1-28]()
- [plugins/webkul/products/src/Support/ProductUsageRegistry.php:1-15]()

---

## System Overview

The Product Attributes and Variants system allows administrators to define global attributes and their options, associate them with configurable parent products, and generate matrix variants. Each generated variant is a separate `Product` record linked via `parent_id`.

```mermaid
erDiagram
    Product ||--o{ Product : "parent_id"
    Product ||--o{ ProductAttribute : "attributes"
    ProductAttribute }o--|| Attribute : "attribute"
    ProductAttribute ||--o{ ProductAttributeValue : "values"
    ProductAttributeValue }o--|| AttributeOption : "option"
    Attribute ||--o{ AttributeOption : "options"
    Product ||--o{ ProductCombination : "combinations"

    Product {
        int id
        string name
        decimal price
        int parent_id
        boolean is_configurable
    }

    Attribute {
        int id
        string name
        enum type
    }

    AttributeOption {
        int id
        int attribute_id
        string name
        string color
        decimal extra_price
    }
```

Sources:
- [plugins/webkul/products/src/Models/Product.php:119-172]()
- [plugins/webkul/products/src/Models/ProductAttribute.php:36-54]()

---

## Attribute Management via AttributeResource

Global attributes are managed through `AttributeResource`, which acts as the Filament resource container for `Attribute` models.

```php
class AttributeResource extends Resource
{
    protected static ?string $model = Attribute::class;
    protected static string|BackedEnum|null $navigationIcon = 'heroicon-o-swatch';
    protected static bool $shouldRegisterNavigation = false;
    protected static bool $isGloballySearchable = false;

    public static function form(Schema $schema): Schema
    {
        return AttributeForm::configure($schema);
    }

    public static function table(Table $table): Table
    {
        return AttributesTable::configure($table);
    }
}
```

Key aspects of `AttributeResource`:
- It is hidden from global navigation (`$shouldRegisterNavigation = false`) because it is primarily accessed contextually or through sub-resources like `ManageAttributes`.
- It registers forms, tables, and infolists through modular schema classes.

Sources:
- [plugins/webkul/products/src/Filament/Resources/AttributeResource.php:14-38]()

---

## Product Attributes and ManageAttributes Page

The `ManageAttributes` page extends Filament's `ManageRelatedRecords` and manages the `attributes` relationship on the parent `Product` model.

```mermaid
graph TB
    ProductRecord["Product Model"]
    ManageAttributesPage["ManageAttributes Page<br/>(ManageRelatedRecords)"]
    AttributeSelect["Select Attribute<br/>(With Trashed Scope)"]
    OptionSelect["Select Options<br/>(Multiple)"]
    GenerateAction["GenerateVariantsAction"]
    
    ProductRecord -->|"HasMany attributes"| ManageAttributesPage
    ManageAttributesPage --> AttributeSelect
    ManageAttributesPage --> OptionSelect
    ManageAttributesPage --> GenerateAction
```

In `ManageAttributes`, users associate global attributes to a product and choose specific option values:
- The attribute selection dropdown queries available attributes, supporting soft deletes via `withTrashed()` and `hide_deleted_unless_selected($state)` [plugins/webkul/products/src/Filament/Resources/ProductResource/Pages/ManageAttributes.php:50-55]().
- It prevents duplicate attribute assignment using `disableOptionWhen()` [plugins/webkul/products/src/Filament/Resources/ProductResource/Pages/ManageAttributes.php:59-62]().
- Inline creation of new attributes is supported via `createOptionForm(fn (Schema $schema): Schema => AttributeResource::form($schema))` [plugins/webkul/products/src/Filament/Resources/ProductResource/Pages/ManageAttributes.php:66]().

Sources:
- [plugins/webkul/products/src/Filament/Resources/ProductResource/Pages/ManageAttributes.php:28-83]()

---

## Variant Generation via GenerateVariantsAction

The `GenerateVariantsAction` is a custom Filament action registered in the header of the `ManageAttributes` page table. It triggers the matrix generation of child variants based on the assigned attribute options.

```php
class GenerateVariantsAction extends Action
{
    protected function setUp(): void
    {
        parent::setUp();

        $this
            ->icon('heroicon-o-cube')
            ->label(__('products::filament/resources/product/actions/generate-variants.label'))
            ->color('primary')
            ->action(function (ManageAttributes $livewire) {
                $this->record = $livewire->getRecord();

                try {
                    $this->record->generateVariants();
                    // Success Notification
                } catch (ProductInUseException $e) {
                    $e->notify();
                } catch (Throwable $e) {
                    report($e);
                    // Error Notification
                }
            })
            ->hidden(fn (ManageAttributes $livewire) => $livewire->getRecord()->attributes->isEmpty());
    }
}
```

Key mechanics:
- It invokes `generateVariants()` on the parent `Product` model.
- It is hidden if the product has no attributes assigned (`attributes->isEmpty()`).
- It catches `ProductInUseException` and system errors gracefully, dispatching appropriate Filament notifications.

Sources:
- [plugins/webkul/products/src/Filament/Resources/ProductResource/Actions/GenerateVariantsAction.php:25-60]()

---

## Usage Validation: ProductUsageRegistry and VariantInUseException

To prevent data corruption, deleting or modifying attributes and variants in active use triggers usage checks.

### ProductUsageRegistry

`ProductUsageRegistry` maintains a registry of Eloquent models representing product or variant usage across different plugins (e.g., sales orders, purchase orders, inventory moves).

```php
class ProductUsageRegistry
{
    protected static array $models = [];

    public static function register(string ...$models): void
    {
        foreach ($models as $model) {
            static::$models[$model] = $model;
        }
    }

    public static function isAnyProductInUse($productIds): bool
    {
        $productIds = collect($productIds)->all();
        if ($productIds === []) {
            return false;
        }

        foreach (static::$models as $model) {
            $query = $model::query()->withoutGlobalScopes();
            if (! static::tableExists($query->getModel())) {
                continue;
            }
            $columns = static::productColumns($query->getModel());
            if ($columns === []) {
                continue;
            }
            $query->where(function ($usage) use ($columns, $productIds): void {
                foreach ($columns as $column) {
                    $usage->orWhereIn($column, $productIds);
                }
            });
            if ($query->exists()) {
                return true;
            }
        }
        return false;
    }
}
```

### VariantInUseException & ProductInUseException

When a product or attribute value with active transactional dependencies (such as order lines or stock moves) is modified or deleted:
- `ProductAttribute` model boot hooks intercept `deleting` events and check `VariantUsage::productHasVariantsInUse()`, throwing `VariantInUseException` if variants are locked in transactions [plugins/webkul/products/src/Models/ProductAttribute.php:69-80]().
- `ManageAttributes` checks `isInUse()` before allowing structural modifications, throwing `ProductInUseException` if violated [plugins/webkul/products/src/Filament/Resources/ProductResource/Pages/ManageAttributes.php:107-117]().

Sources:
- [plugins/webkul/products/src/Support/ProductUsageRegistry.php:1-113]()
- [plugins/webkul/products/src/Models/ProductAttribute.php:61-80]()

---

## Managing Variants via ManageVariants Page

The `ManageVariants` page manages the `variants` relationship (`parent_id`) for a configurable product. 

```mermaid
graph TB
    ParentProduct["Configurable Product"]
    ManageVariantsPage["ManageVariants Page<br/>(ManageRelatedRecords)"]
    VariantTable["Variants Table<br/>Lists child products"]
    VariantRecord["Variant Product Record"]

    ParentProduct -->|"HasMany variants"| ManageVariantsPage
    ManageVariantsPage --> VariantTable
    VariantTable --> VariantRecord
```

- Each variant is a full `Product` instance with its own SKU, price adjustments, and stock quants.
- Administrators can edit individual variant attributes, pricing, and images directly from this relation manager.

Sources:
- [plugins/webkul/products/src/Models/Product.php:164-167]()

---

## API Integration

Product variants are fully exposed via REST API controllers. `ProductVariantController` allows listing, syncing (`store`), viewing, and updating product variants under `/api/v1/products/{product_id}/variants`.

```php
class ProductVariantController extends Controller
{
    public function store(string $product)
    {
        Gate::authorize('create', Product::class);

        $product = Product::findOrFail($product);
        $product->generateVariants();
        $product->fresh();

        return ProductResource::collection($product->variants)->additional(['message' => 'Product variants synced successfully.']);
    }
}
```

Sources:
- [plugins/webkul/products/src/Http/Controllers/API/V1/ProductVariantController.php:24-84]()

---

# Page: Partner & Company Management

# Partner & Company Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/analytics/src/AnalyticServiceProvider.php](plugins/webkul/analytics/src/AnalyticServiceProvider.php)
- [plugins/webkul/contacts/src/ContactServiceProvider.php](plugins/webkul/contacts/src/ContactServiceProvider.php)
- [plugins/webkul/employees/src/EmployeeServiceProvider.php](plugins/webkul/employees/src/EmployeeServiceProvider.php)
- [plugins/webkul/partners/database/migrations/2025_03_28_115218_add_address_columns_in_partners_partners_table.php](plugins/webkul/partners/database/migrations/2025_03_28_115218_add_address_columns_in_partners_partners_table.php)
- [plugins/webkul/partners/database/migrations/2026_07_30_100000_null_company_on_non_user_partners.php](plugins/webkul/partners/database/migrations/2026_07_30_100000_null_company_on_non_user_partners.php)
- [plugins/webkul/partners/resources/lang/en/enums/account-type.php](plugins/webkul/partners/resources/lang/en/enums/account-type.php)
- [plugins/webkul/partners/resources/lang/en/filament/resources/address.php](plugins/webkul/partners/resources/lang/en/filament/resources/address.php)
- [plugins/webkul/partners/src/Enums/AccountType.php](plugins/webkul/partners/src/Enums/AccountType.php)
- [plugins/webkul/partners/src/Filament/Resources/AddressResource.php](plugins/webkul/partners/src/Filament/Resources/AddressResource.php)
- [plugins/webkul/partners/src/Models/Address.php](plugins/webkul/partners/src/Models/Address.php)
- [plugins/webkul/partners/src/Models/Partner.php](plugins/webkul/partners/src/Models/Partner.php)
- [plugins/webkul/partners/src/PartnerServiceProvider.php](plugins/webkul/partners/src/PartnerServiceProvider.php)
- [plugins/webkul/payments/src/PaymentServiceProvider.php](plugins/webkul/payments/src/PaymentServiceProvider.php)
- [plugins/webkul/projects/src/ProjectServiceProvider.php](plugins/webkul/projects/src/ProjectServiceProvider.php)
- [plugins/webkul/recruitments/src/RecruitmentServiceProvider.php](plugins/webkul/recruitments/src/RecruitmentServiceProvider.php)
- [plugins/webkul/time-off/database/migrations/2025_08_13_120000_alter_private_name_column_in_time_off_leaves_table.php](plugins/webkul/time-off/database/migrations/2025_08_13_120000_alter_private_name_column_in_time_off_leaves_table.php)
- [plugins/webkul/time-off/src/TimeOffServiceProvider.php](plugins/webkul/time-off/src/TimeOffServiceProvider.php)

</details>



## Purpose and Scope

This document provides a high-level overview of the Partner and Company management systems in Aureus ERP. The `Partner` model serves as a unified entity for customers, vendors, and contacts across Sales, Purchase, and Accounting modules [plugins/webkul/partners/src/Models/Partner.php:29-33](). The `Company` model implements multi-tenancy with hierarchical branch structures. 

For detailed technical documentation on partner models, relation managers, and schema contributions, see [Partner Configuration](#8.1). For details on company resources, branch hierarchies, and data isolation, see [Company and Branch Management](#8.2).

Related pages: [Customer Management](#4.3), [Vendor Management](#5.2), [User Management](#9.1).

## Module Overview

The system provides two core management components:
1. **Partner Management**: Unified entity representing customers, vendors, and contacts with address books, bank accounts, and tags.
2. **Company Management**: Multi-tenant organization structure supporting hierarchical branches, default company context, and company-scoped data isolation.

### System Architecture

```mermaid
graph TB
    subgraph "Data Models"
        Partner["Partner Model<br/>plugins/webkul/partners/src/Models/Partner.php"]
        Company["Company Model<br/>plugins/webkul/support/src/Models/Company.php"]
    end
    
    subgraph "Child Modules"
        PartnerConfig["8.1 Partner Configuration"]
        CompanyConfig["8.2 Company & Branch Management"]
    end
    
    Company -->|"parent_id (branches)"| Company
    Company -->|"partner_id"| Partner
    Partner -->|"addresses / contacts"| Partner
    
    PartnerConfig --> Partner
    CompanyConfig --> Company
```

Sources: [plugins/webkul/partners/src/Models/Partner.php:1-175](), [plugins/webkul/partners/src/PartnerServiceProvider.php:1-43]()

## Partner Entities Overview

The `Partner` model (`partners_partners` table) acts as the central repository for all external entities such as customers, vendors, suppliers, and internal employee-linked contacts [plugins/webkul/partners/src/Models/Partner.php:29-37](). Partners support hierarchical parent-child relationships where sub-records represent addresses or individual contacts [plugins/webkul/partners/src/Models/Partner.php:135-146]().

For detailed configuration of schemas, tables, and relation managers, see [Partner Configuration](#8.1).

Sources: [plugins/webkul/partners/src/Models/Partner.php:29-175](), [plugins/webkul/partners/database/migrations/2025_03_28_115218_add_address_columns_in_partners_partners_table.php:1-51]()

## Company and Multi-Tenancy Overview

Companies represent the top-level tenants and operational branches within Aureus ERP. The system uses hierarchical company structures via `parent_id` and enforces company-scoped data isolation across transactions and master data. Users navigate and interact within specific company contexts determined by `default_company_id` and `allowedCompanies()`.

For detailed implementation of `CompanyResource`, branch relation managers, and scoping guards, see [Company and Branch Management](#8.2).

Sources: [plugins/webkul/partners/src/Models/Partner.php:27](), [plugins/webkul/partners/src/PartnerServiceProvider.php:1-43]()

---

# Page: Partner Configuration

# Partner Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Providers/Filament/CustomerPanelProvider.php](app/Providers/Filament/CustomerPanelProvider.php)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [plugins/webkul/accounts/src/Filament/Resources/PartnerResource/Schemas/AccountPartnerSchema.php](plugins/webkul/accounts/src/Filament/Resources/PartnerResource/Schemas/AccountPartnerSchema.php)
- [plugins/webkul/accounts/tests/Feature/Filament/BillResourceTest.php](plugins/webkul/accounts/tests/Feature/Filament/BillResourceTest.php)
- [plugins/webkul/accounts/tests/Feature/Filament/CreditNoteResourceTest.php](plugins/webkul/accounts/tests/Feature/Filament/CreditNoteResourceTest.php)
- [plugins/webkul/accounts/tests/Feature/Filament/InvoiceResourceTest.php](plugins/webkul/accounts/tests/Feature/Filament/InvoiceResourceTest.php)
- [plugins/webkul/accounts/tests/Feature/Filament/RefundResourceTest.php](plugins/webkul/accounts/tests/Feature/Filament/RefundResourceTest.php)
- [plugins/webkul/employees/resources/lang/ar/filament/resources/employee.php](plugins/webkul/employees/resources/lang/ar/filament/resources/employee.php)
- [plugins/webkul/employees/resources/lang/en/filament/resources/employee.php](plugins/webkul/employees/resources/lang/en/filament/resources/employee.php)
- [plugins/webkul/employees/resources/lang/es/filament/resources/employee.php](plugins/webkul/employees/resources/lang/es/filament/resources/employee.php)
- [plugins/webkul/employees/resources/lang/fr/filament/resources/employee.php](plugins/webkul/employees/resources/lang/fr/filament/resources/employee.php)
- [plugins/webkul/employees/resources/lang/pt_BR/filament/resources/employee.php](plugins/webkul/employees/resources/lang/pt_BR/filament/resources/employee.php)
- [plugins/webkul/employees/src/Filament/Resources/EmployeeResource/Tables/EmployeesTable.php](plugins/webkul/employees/src/Filament/Resources/EmployeeResource/Tables/EmployeesTable.php)
- [plugins/webkul/fields/resources/views/filament/forms/components/progress-stepper/steps.blade.php](plugins/webkul/fields/resources/views/filament/forms/components/progress-stepper/steps.blade.php)
- [plugins/webkul/partners/database/migrations/2024_12_11_101420_create_partners_bank_accounts_table.php](plugins/webkul/partners/database/migrations/2024_12_11_101420_create_partners_bank_accounts_table.php)
- [plugins/webkul/partners/resources/lang/ar/filament/resources/partner.php](plugins/webkul/partners/resources/lang/ar/filament/resources/partner.php)
- [plugins/webkul/partners/resources/lang/en/filament/resources/bank-account.php](plugins/webkul/partners/resources/lang/en/filament/resources/bank-account.php)
- [plugins/webkul/partners/resources/lang/en/filament/resources/partner.php](plugins/webkul/partners/resources/lang/en/filament/resources/partner.php)
- [plugins/webkul/partners/resources/lang/es/filament/resources/partner.php](plugins/webkul/partners/resources/lang/es/filament/resources/partner.php)
- [plugins/webkul/partners/resources/lang/fr/filament/resources/partner.php](plugins/webkul/partners/resources/lang/fr/filament/resources/partner.php)
- [plugins/webkul/partners/resources/lang/pt_BR/filament/resources/partner.php](plugins/webkul/partners/resources/lang/pt_BR/filament/resources/partner.php)
- [plugins/webkul/partners/src/Filament/Resources/BankAccountResource.php](plugins/webkul/partners/src/Filament/Resources/BankAccountResource.php)
- [plugins/webkul/partners/src/Filament/Resources/PartnerResource/Tables/PartnersTable.php](plugins/webkul/partners/src/Filament/Resources/PartnerResource/Tables/PartnersTable.php)
- [plugins/webkul/purchases/src/Listeners/ComputePurchaseOrderFromMoveListener.php](plugins/webkul/purchases/src/Listeners/ComputePurchaseOrderFromMoveListener.php)
- [plugins/webkul/purchases/tests/Feature/Workflows/OrderBillingTest.php](plugins/webkul/purchases/tests/Feature/Workflows/OrderBillingTest.php)
- [plugins/webkul/purchases/tests/Helpers/PurchaseHelper.php](plugins/webkul/purchases/tests/Helpers/PurchaseHelper.php)
- [plugins/webkul/sales/src/Listeners/ComputeSaleOrderFromMoveListener.php](plugins/webkul/sales/src/Listeners/ComputeSaleOrderFromMoveListener.php)
- [plugins/webkul/sales/tests/Feature/Workflows/OrderInvoicingTest.php](plugins/webkul/sales/tests/Feature/Workflows/OrderInvoicingTest.php)
- [plugins/webkul/sales/tests/Helpers/SaleHelper.php](plugins/webkul/sales/tests/Helpers/SaleHelper.php)
- [plugins/webkul/support/resources/views/tables/actions/tags.blade.php](plugins/webkul/support/resources/views/tables/actions/tags.blade.php)
- [plugins/webkul/table-views/resources/views/filament/resources/pages/list-records/favorites-views.blade.php](plugins/webkul/table-views/resources/views/filament/resources/pages/list-records/favorites-views.blade.php)
- [plugins/webkul/website/resources/views/filament/customer/pages/auth/login.blade.php](plugins/webkul/website/resources/views/filament/customer/pages/auth/login.blade.php)
- [plugins/webkul/website/resources/views/filament/customer/pages/auth/password-reset/request-password-reset.blade.php](plugins/webkul/website/resources/views/filament/customer/pages/auth/password-reset/request-password-reset.blade.php)
- [plugins/webkul/website/resources/views/filament/customer/pages/auth/password-reset/reset-password.blade.php](plugins/webkul/website/resources/views/filament/customer/pages/auth/password-reset/reset-password.blade.php)
- [plugins/webkul/website/resources/views/filament/customer/pages/auth/register.blade.php](plugins/webkul/website/resources/views/filament/customer/pages/auth/register.blade.php)
- [plugins/webkul/website/src/PortalContributions.php](plugins/webkul/website/src/PortalContributions.php)
- [public/css/filament/admin/theme.css](public/css/filament/admin/theme.css)
- [public/css/filament/customer/theme.css](public/css/filament/customer/theme.css)
- [resources/css/filament/customer/theme.css](resources/css/filament/customer/theme.css)
- [resources/css/filament/shared/compact.css](resources/css/filament/shared/compact.css)
- [resources/css/filament/shared/theme.css](resources/css/filament/shared/theme.css)
- [resources/views/vendor/filament-panels/livewire/topbar.blade.php](resources/views/vendor/filament-panels/livewire/topbar.blade.php)

</details>



## Purpose and Scope

This page documents the Partner module configuration within AureusERP (`https://github.com/aureuserp/aureuserp`). It covers the core `Partner` model structure, `PartnerSchemaRegistry` contributions, `PartnersTable` list configuration, relation managers for addresses, contacts, and bank accounts, and the tag management subsystem.

Sources: [plugins/webkul/partners/src/Models/Partner.php]()

---

## Partner Data Model

### Core Entity Structure

The `Partner` model in the `partners_partners` table serves as a polymorphic entity representing companies, individuals, and addresses through the `account_type` enum discriminator.

**Title**: Partner Model Schema

```mermaid
erDiagram
    partners_partners {
        bigint id PK
        enum account_type "INDIVIDUAL|COMPANY|ADDRESS"
        bigint parent_id FK "self-reference"
        bigint responsible_user_id FK "users.id"
        bigint title_id FK
        bigint industry_id FK
        bigint country_id FK
        bigint state_id FK
        string name
        string email
        string phone
        string mobile
        string website
        string tax_id
        string reference
        string job_title
        string avatar
        text street1
        text street2
        string city
        string zip
    }
    
    partners_partners ||--o{ partners_partners : "parent_id"
    partners_partners }o--|| users : "responsible_user_id"
    
    sales_orders }o--|| partners_partners : "partner_id"
    sales_orders }o--|| partners_partners : "partner_invoice_id"
    sales_orders }o--|| partners_partners : "partner_shipping_id"
```

**Account Type Enum Values**:
- `INDIVIDUAL`: Person/contact records
- `COMPANY`: Business entity records  
- `ADDRESS`: Physical location records linked to parent

Sources: [plugins/webkul/partners/src/Models/Partner.php](), [plugins/webkul/partners/src/Enums/AccountType.php]()

### Relationship Methods

The `Partner` model defines key relationships used across modules:

| Method | Type | Related Model | Usage |
|--------|------|---------------|-------|
| `parent()` | BelongsTo | `Partner` | Hierarchical company-contact linking |
| `children()` | HasMany | `Partner` | Retrieve contacts/addresses for a company |
| `responsibleUser()` | BelongsTo | `User` | Account manager assignment |
| `title()` | BelongsTo | `Title` | Honorific (Mr., Ms., Dr.) |
| `industry()` | BelongsTo | `Industry` | Business sector classification |
| `country()`, `state()` | BelongsTo | `Country`, `State` | Geographic data |
| `tags()` | BelongsToMany | `Tag` | Categorization via `partners_partner_tags` |
| `salesOrders()` | HasMany | `Order` | Customer orders where this partner is the customer |

Sources: [plugins/webkul/partners/src/Models/Partner.php:100-160]()

---

## PartnerSchemaRegistry Contributions

The `PartnerSchemaRegistry` (`Webkul\Partner\Filament\Resources\PartnerResource\Support\PartnerSchemaRegistry`) acts as an extension point where external plugins (such as accounts, sales, and purchases) can dynamically contribute form fields, table columns, and grouping rules to the partner resource without directly modifying core files.

**Title**: PartnerSchemaRegistry Flow

```mermaid
graph TD
    Registry["PartnerSchemaRegistry"]
    PluginModule["External Plugin<br/>(e.g., Accounts/Sales)"]
    PartnerResource["PartnerResource / PartnersTable"]
    
    PluginModule -->|"registers schema contributions"| Registry
    Registry -->|"renders form fields & tabs"| PartnerResource
    Registry -->|"renders table columns & groups"| PartnersTable["PartnersTable"]
```

- **Form Sections/Tabs**: Modules append billing, accounting, or purchasing defaults to the partner form.
- **Table Columns & Groups**: Table configurations merge registry columns via `Registry::renderTable('columns')` and grouping definitions via `Registry::renderTable('groups')`.

Sources: [plugins/webkul/partners/src/Filament/Resources/PartnerResource/Tables/PartnersTable.php:38-121](), [plugins/webkul/accounts/src/Filament/Resources/PartnerResource/Schemas/AccountPartnerSchema.php]()

---

## PartnersTable and List Configuration

The `PartnersTable` (`Webkul\Partner\Filament\Resources\PartnerResource\Tables\PartnersTable`) defines the comprehensive table structure for viewing, searching, grouping, and filtering partners in Filament.

### Table Architecture

**Title**: PartnersTable Layout Structure

```mermaid
graph TD
    Table["Table::configure()"]
    Columns["Columns (Stack / Split)"]
    Avatar["ImageColumn: avatar"]
    MainInfo["Stack: name, job_title, parent, email, phone"]
    RegistryCols["Registry::renderTable('columns')"]
    Groups["Groups (account_type, parent, title, industry)"]
    Filters["QueryBuilder Filters (SlideOver Modal)"]
    Actions["Record Actions (Tags, Activity, Edit, Delete)"]

    Table --> Columns
    Columns --> Avatar
    Columns --> MainInfo
    Columns --> RegistryCols
    Table --> Groups
    Table --> Filters
    Table --> Actions
```

### Table Features
- **Stacked & Split Layouts**: Combines circular avatars with bold record names, job titles, hierarchical parent indicators, emails, and phone numbers.
- **Advanced Filtering**: Utilizes Filament's `QueryBuilder` inside a slide-over modal filter form (`FiltersLayout::Modal`) [plugins/webkul/partners/src/Filament/Resources/PartnerResource/Tables/PartnersTable.php:123-131]().
- **Record Actions**: Embeds interactive badge actions for `tags` and chatter activity tracking via `ActivityTableAction` [plugins/webkul/partners/src/Filament/Resources/PartnerResource/Tables/PartnersTable.php:132-138]().

Sources: [plugins/webkul/partners/src/Filament/Resources/PartnerResource/Tables/PartnersTable.php:41-138]()

---

## Relation Managers and Tags

### Addresses Relation Manager
Manages physical locations and sub-types (`INVOICE`, `DELIVERY`, `OTHER`) linked to the parent partner record via `parent_id`.

### Contacts Relation Manager
Handles individuals (`INDIVIDUAL` account type) associated with a parent `COMPANY` partner entity.

### Bank Accounts Relation Manager
Manages financial accounts linked through the `partners_bank_accounts` table, tracking account numbers, bank names, IBANs, and BIC/SWIFT codes.

| Column / Field | Type | Description |
|----------------|------|-------------|
| `partner_id` | FK | References `partners_partners.id` |
| `bank_id` | String | Bank identifier code |
| `account_number` | String | Account number |
| `iban` | String | International Bank Account Number |
| `bic_swift` | String | SWIFT/BIC routing code |

Sources: [plugins/webkul/partners/src/Filament/Resources/BankAccountResource.php:11-45](), [plugins/webkul/partners/database/migrations/2024_12_11_101420_create_partners_bank_accounts_table.php]()

### Tags Subsystem
Partners utilize many-to-many tag relationships via the `partners_partner_tags` pivot table. Tags provide custom color-coded categorizations rendered through UI components and filter constraints [plugins/webkul/partners/src/Filament/Resources/PartnerResource/Tables/PartnersTable.php:133-136]().

Sources: [plugins/webkul/partners/src/Models/Partner.php:125-135](), [plugins/webkul/support/resources/views/tables/actions/tags.blade.php]()

---

## Cross-Module Integration

Partners integrate heavily into sales, purchases, and accounting workflows:

| Module | Foreign Key | Model Method | Usage Context |
|--------|-------------|--------------|---------------|
| Sales | `Order.partner_id` | `partner()` | Customer on quotations/orders |
| Sales | `Order.partner_invoice_id` | `partnerInvoice()` | Billing address |
| Sales | `Order.partner_shipping_id` | `partnerShipping()` | Delivery address |
| Accounts | `AccountMove.partner_id` | `partner()` | Invoice/bill customer or vendor |
| Purchases | `PurchaseOrder.partner_id` | `vendor()` | Vendor on purchase orders |

Sources: [plugins/webkul/sales/src/Models/Order.php:121-159](), [plugins/webkul/accounts/src/Filament/Resources/PartnerResource/Schemas/AccountPartnerSchema.php]()

---

# Page: Company and Branch Management

# Company and Branch Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/employees/src/Filament/Clusters/Reportings/Resources/EmployeeSkillResource.php](plugins/webkul/employees/src/Filament/Clusters/Reportings/Resources/EmployeeSkillResource.php)
- [plugins/webkul/employees/src/Models/Calendar.php](plugins/webkul/employees/src/Models/Calendar.php)
- [plugins/webkul/employees/src/Models/CalendarAttendance.php](plugins/webkul/employees/src/Models/CalendarAttendance.php)
- [plugins/webkul/employees/src/Models/Department.php](plugins/webkul/employees/src/Models/Department.php)
- [plugins/webkul/employees/src/Models/DepartureReason.php](plugins/webkul/employees/src/Models/DepartureReason.php)
- [plugins/webkul/employees/src/Models/Employee.php](plugins/webkul/employees/src/Models/Employee.php)
- [plugins/webkul/employees/src/Models/EmployeeCategory.php](plugins/webkul/employees/src/Models/EmployeeCategory.php)
- [plugins/webkul/employees/src/Models/EmployeeJobPosition.php](plugins/webkul/employees/src/Models/EmployeeJobPosition.php)
- [plugins/webkul/employees/src/Models/EmployeeSkill.php](plugins/webkul/employees/src/Models/EmployeeSkill.php)
- [plugins/webkul/security/resources/lang/en/filament/resources/company.php](plugins/webkul/security/resources/lang/en/filament/resources/company.php)
- [plugins/webkul/security/src/Filament/Resources/CompanyResource.php](plugins/webkul/security/src/Filament/Resources/CompanyResource.php)
- [plugins/webkul/security/src/Filament/Resources/CompanyResource/Pages/ListCompanies.php](plugins/webkul/security/src/Filament/Resources/CompanyResource/Pages/ListCompanies.php)
- [plugins/webkul/security/src/Filament/Resources/CompanyResource/RelationManagers/BranchesRelationManager.php](plugins/webkul/security/src/Filament/Resources/CompanyResource/RelationManagers/BranchesRelationManager.php)
- [plugins/webkul/support/src/Filament/Resources/CompanyResource.php](plugins/webkul/support/src/Filament/Resources/CompanyResource.php)
- [plugins/webkul/support/src/Filament/Resources/CompanyResource/Pages/ListCompanies.php](plugins/webkul/support/src/Filament/Resources/CompanyResource/Pages/ListCompanies.php)
- [plugins/webkul/support/src/Filament/Resources/CompanyResource/RelationManagers/BranchesRelationManager.php](plugins/webkul/support/src/Filament/Resources/CompanyResource/RelationManagers/BranchesRelationManager.php)
- [plugins/webkul/support/src/Models/Company.php](plugins/webkul/support/src/Models/Company.php)
- [plugins/webkul/support/src/Traits/RestrictToAllowedCompanies.php](plugins/webkul/support/src/Traits/RestrictToAllowedCompanies.php)

</details>



This document describes the company and branch management subsystem in AureusERP, which provides multi-tenant data isolation and hierarchical organizational structures. Companies serve as the primary tenant entity throughout the system, scoping all business data (orders, invoices, inventory, etc.) to specific organizational units. Each company can have child branches that inherit company-level configurations while maintaining separate addresses and contact information.

For information about partner entities (customers/vendors), see [Partner Configuration](#8.1). For user-company relationships and access control, see [User Management](#9.1).

## Company Data Model

The `Company` model (`[plugins/webkul/support/src/Models/Company.php]`) serves as the central tenant entity with hierarchical support through self-referencing relationships.

### Core Relationships

```mermaid
erDiagram
    CompanyModel["Webkul\Support\Models\Company"] ||--o{ CompanyModel : "branches (parent_id)"
    CompanyModel ||--o| PartnerModel : "partner (partner_id)"
    CompanyModel ||--o| CurrencyModel : "currency"
    CompanyModel ||--o| CountryModel : "country"
    CompanyModel ||--o| StateModel : "state"
    CompanyModel ||--o{ UserModel : "creator"

    CompanyModel {
        int id
        string name
        string registration_number
        string company_id
        string tax_id
        int parent_id
        int partner_id
        int currency_id
        int country_id
        int state_id
        int creator_id
        bool is_active
    }
```
*Sources: `[plugins/webkul/support/src/Models/Company.php:24-114]()`*

### Company-Partner Linking

Companies are linked to `Partner` records for branding and profile management. When a `Company` record is created, a corresponding `Partner` record is automatically generated via boot hooks [plugins/webkul/support/src/Models/Company.php:163-190]().

```mermaid
graph LR
    Company["Webkul\Support\Models\Company"] -->|"partner_id"| Partner["Webkul\Partner\Models\Partner"]
    Partner -->|"stores"| Avatar["avatar (Company Logo)"]
    Company -->|"color"| Color["Brand Color"]
```
*Sources: `[plugins/webkul/support/src/Models/Company.php:109-113]`, `[plugins/webkul/support/src/Models/Company.php:163-190]()`*

## Company Resource Structure

The `CompanyResource` provides CRUD operations with a comprehensive form, tables, infolists, and relation managers.

### Resource Classes

- Base Resource: `[plugins/webkul/support/src/Filament/Resources/CompanyResource.php]()`
- Security Resource Extension: `[plugins/webkul/security/src/Filament/Resources/CompanyResource.php]()`

The `CompanyResource` customizes its Eloquent query to apply ownership scopes and remove the `AllowedCompanyScope` globally for administrative management [plugins/webkul/security/src/Filament/Resources/CompanyResource.php:27-32]():

```php
public static function getEloquentQuery(): Builder
{
    return parent::getEloquentQuery()
        ->ownership()
        ->withoutGlobalScope(AllowedCompanyScope::class);
}
```
*Sources: `[plugins/webkul/security/src/Filament/Resources/CompanyResource.php:27-32]`*

## Branch Hierarchy

Companies can have multiple child branches through the `parent_id` self-referencing foreign key. Branches are managed via the `BranchesRelationManager` (`[plugins/webkul/security/src/Filament/Resources/CompanyResource/RelationManagers/BranchesRelationManager.php]()` extending `[plugins/webkul/support/src/Filament/Resources/CompanyResource/RelationManagers/BranchesRelationManager.php]()`).

### Branch Relationship Structure

```mermaid
classDiagram
    class Company {
        +id int
        +parent_id int
        +branches() HasMany
        +parent() BelongsTo
        +isBranch() bool
        +isParent() bool
    }

    class BranchesRelationManager {
        #string $relationship = "branches"
        +form(Schema $schema) Schema
        +table(Table $table) Table
    }

    Company ||--o{ Company : "has many branches"
    BranchesRelationManager --> Company : "manages branches relationship"
```
*Sources: `[plugins/webkul/support/src/Models/Company.php:84-102]`, `[plugins/webkul/support/src/Filament/Resources/CompanyResource/RelationManagers/BranchesRelationManager.php:46-50]()`*

## Multi-Company Data Isolation and Scoping

AureusERP isolates tenant data using global scopes and traits such as `AllowedCompanyScope` (`[plugins/webkul/support/src/Models/Scopes/AllowedCompanyScope.php]`) and `RestrictToAllowedCompanies` (`[plugins/webkul/support/src/Traits/RestrictToAllowedCompanies.php]`).

### Data Isolation Flow

```mermaid
flowchart TD
    Request["Incoming HTTP Request / Filament Query"] --> ModelQuery["Eloquent Model Query"]
    ModelQuery --> ScopeCheck{Uses BelongsToCompany / CompanyScope?}
    ScopeCheck -->|Yes| ApplyScope["Apply AllowedCompanyScope / CompanyScope WHERE company_id IN allowed_companies"]
    ScopeCheck -->|No| StandardQuery["Execute Standard Query"]
    ApplyScope --> ReturnData["Return Company-Scoped Records"]
    StandardQuery --> ReturnData
```
*Sources: `[plugins/webkul/support/src/Models/Company.php:21-26]`, `[plugins/webkul/security/src/Filament/Resources/CompanyResource.php:27-32]()`*

## List Page and Tabs

The `ListCompanies` page (`[plugins/webkul/support/src/Filament/Resources/CompanyResource/Pages/ListCompanies.php]`) supports filtering records through tabs such as `all` and `archived` (soft-deleted records) [plugins/webkul/support/src/Filament/Resources/CompanyResource/Pages/ListCompanies.php:16-27]():

```php
public function getTabs(): array
{
    return [
        'all' => Tab::make(__('support::filament/resources/company/pages/list-company.tabs.all'))
            ->badge(Company::withoutGlobalScope(AllowedCompanyScope::class)->count()),
        'archived' => Tab::make(__('support::filament/resources/company/pages/list-company.tabs.archived'))
            ->badge(Company::withoutGlobalScope(AllowedCompanyScope::class)->onlyTrashed()->count())
            ->modifyQueryUsing(function ($query) {
                return $query->onlyTrashed();
            }),
    ];
}
```
*Sources: `[plugins/webkul/support/src/Filament/Resources/CompanyResource/Pages/ListCompanies.php:16-27]()`*

---

# Page: User and Security Management

# User and Security Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [config/sanctum.php](config/sanctum.php)
- [plugins/webkul/security/database/migrations/2025_08_21_082229_alter_roles_table.php](plugins/webkul/security/database/migrations/2025_08_21_082229_alter_roles_table.php)
- [plugins/webkul/security/database/migrations/2025_08_21_101646_alter_users_table.php](plugins/webkul/security/database/migrations/2025_08_21_101646_alter_users_table.php)
- [plugins/webkul/security/resources/lang/en/filament/resources/role/pages/create-role.php](plugins/webkul/security/resources/lang/en/filament/resources/role/pages/create-role.php)
- [plugins/webkul/security/resources/lang/en/filament/resources/user.php](plugins/webkul/security/resources/lang/en/filament/resources/user.php)
- [plugins/webkul/security/resources/lang/en/filament/resources/user/pages/edit-user.php](plugins/webkul/security/resources/lang/en/filament/resources/user/pages/edit-user.php)
- [plugins/webkul/security/src/Filament/Clusters/Settings/Pages/ManageCurrency.php](plugins/webkul/security/src/Filament/Clusters/Settings/Pages/ManageCurrency.php)
- [plugins/webkul/security/src/Filament/Clusters/Settings/Pages/ManageUsers.php](plugins/webkul/security/src/Filament/Clusters/Settings/Pages/ManageUsers.php)
- [plugins/webkul/security/src/Filament/Resources/RoleResource.php](plugins/webkul/security/src/Filament/Resources/RoleResource.php)
- [plugins/webkul/security/src/Filament/Resources/RoleResource/Pages/CreateRole.php](plugins/webkul/security/src/Filament/Resources/RoleResource/Pages/CreateRole.php)
- [plugins/webkul/security/src/Filament/Resources/RoleResource/Pages/EditRole.php](plugins/webkul/security/src/Filament/Resources/RoleResource/Pages/EditRole.php)
- [plugins/webkul/security/src/Filament/Resources/RoleResource/Pages/ViewRole.php](plugins/webkul/security/src/Filament/Resources/RoleResource/Pages/ViewRole.php)
- [plugins/webkul/security/src/Filament/Resources/UserResource.php](plugins/webkul/security/src/Filament/Resources/UserResource.php)
- [plugins/webkul/security/src/Filament/Resources/UserResource/Pages/EditUser.php](plugins/webkul/security/src/Filament/Resources/UserResource/Pages/EditUser.php)
- [plugins/webkul/security/src/Filament/Resources/UserResource/Pages/ViewUsers.php](plugins/webkul/security/src/Filament/Resources/UserResource/Pages/ViewUsers.php)
- [plugins/webkul/security/src/Models/Company.php](plugins/webkul/security/src/Models/Company.php)
- [plugins/webkul/security/src/Models/Role.php](plugins/webkul/security/src/Models/Role.php)
- [plugins/webkul/security/src/Models/User.php](plugins/webkul/security/src/Models/User.php)
- [plugins/webkul/security/src/Policies/CompanyPolicy.php](plugins/webkul/security/src/Policies/CompanyPolicy.php)
- [plugins/webkul/security/src/Policies/RolePolicy.php](plugins/webkul/security/src/Policies/RolePolicy.php)
- [plugins/webkul/security/src/Policies/TeamPolicy.php](plugins/webkul/security/src/Policies/TeamPolicy.php)
- [plugins/webkul/security/src/Policies/UserPolicy.php](plugins/webkul/security/src/Policies/UserPolicy.php)
- [plugins/webkul/security/tests/Feature/API/V1/AuthTest.php](plugins/webkul/security/tests/Feature/API/V1/AuthTest.php)
- [plugins/webkul/security/tests/Feature/Workflows/TokenRevocationTest.php](plugins/webkul/security/tests/Feature/Workflows/TokenRevocationTest.php)

</details>



This section provides a high-level overview of user management, role-based access control (RBAC), multi-factor authentication (MFA), API token handling via Laravel Sanctum, and multi-company permission scoping within AureusERP. 

For detailed technical breakdowns, consult the child pages:
- [User Management](#9.1) — Covers `UserResource` form sections, `is_default` flags, localization/status fields, profile management, MFA columns, and user-company relationships.
- [Roles and Permissions](#9.2) — Covers `RoleResource`, `resource_permission` enums, team memberships, Filament Shield integration, policies, and permission key generation.

---

## Architecture Overview

The AureusERP security subsystem combines several packages (`Webkul\Security`, `spatie/laravel-permission`, `bezhansalleh/filament-shield`, and Laravel Sanctum) to secure web panels and API endpoints.

```mermaid
graph TD
    User["Webkul\Security\Models\User"] -->|hasRoles| SpatieRole["Spatie\Permission\Models\Role"]
    User -->|hasOwnershipScope| Policy["Webkul\Security\Policies\UserPolicy"]
    User -->|hasMany| Company["Webkul\Support\Models\Company"]
    User -->|allowedCompanies| Allowed["user_allowed_companies pivot"]
    RoleResource["Webkul\Security\Filament\Resources\RoleResource"] -->|extends| FilamentShield["BezhanSalleh\FilamentShield"]
    UserResource["Webkul\Security\Filament\Resources\UserResource"] -->|configures| User
    
    subclass UserEntity [User]
    subclass RoleEntity [Role]
```

Sources: [plugins/webkul/security/src/Models/User.php:31-38](), [plugins/webkul/security/src/Filament/Resources/UserResource.php:25-36](), [plugins/webkul/security/src/Filament/Resources/RoleResource.php:31-40]()

---

## Authentication, MFA and API Tokens

Authentication in AureusERP supports standard session logins via Filament admin panels as well as stateless API requests using Laravel Sanctum [config/sanctum.php:40-85]().

### Multi-Factor Authentication (MFA)
The security `User` model integrates with Filament's built-in multi-factor authentication features [plugins/webkul/security/src/Models/User.php:6-11](), supporting:
- App-based TOTP authentication (`HasAppAuthentication` and `HasAppAuthenticationRecovery`)
- Email-based multi-factor authentication (`HasEmailAuthentication`)

### Sanctum API Tokens
API consumers authenticate through Laravel Sanctum (`guard => ['web']` in [config/sanctum.php:40]()). Users can generate or revoke API tokens programmatically. For example, password updates automatically trigger token revocation via `revokeApiTokens()` in `Webkul\Security\Models\User` [plugins/webkul/security/src/Models/User.php:145-148](), called from `EditUser` [plugins/webkul/security/src/Filament/Resources/UserResource/Pages/EditUser.php:35-50]().

Sources: [plugins/webkul/security/src/Models/User.php:6-11](), [plugins/webkul/security/src/Models/User.php:145-148](), [config/sanctum.php:40-85](), [plugins/webkul/security/src/Filament/Resources/UserResource/Pages/EditUser.php:35-50]()

---

## User Management Overview

User accounts are administered centrally through `UserResource` [plugins/webkul/security/src/Filament/Resources/UserResource.php:25-164]() and backed by `Webkul\Security\Models\User` [plugins/webkul/security/src/Models/User.php:31-186](). 

Key aspects documented in the child page include:
- **Form Sections**: Grouping into General Information, Permissions, Avatar, Language & Status, and Multi-Company contexts [plugins/webkul/security/resources/lang/en/filament/resources/user.php:20-60]().
- **System Protection**: The `is_default` flag and admin validation rules ensure the primary administrator account and last remaining admin role cannot be inadvertently removed [plugins/webkul/security/src/Filament/Resources/UserResource.php:75-116]().
- **Partner Synchronization**: Automatic creation and updating of linked `Partner` entities upon user save [plugins/webkul/security/src/Models/User.php:136-185]().

For detailed form definitions and table views, see [User Management](#9.1).

Sources: [plugins/webkul/security/src/Filament/Resources/UserResource.php:25-164](), [plugins/webkul/security/src/Models/User.php:31-186](), [plugins/webkul/security/resources/lang/en/filament/resources/user.php:20-60]()

---

## Roles, Permissions and Policies

Role-based access is powered by Spatie Permission and managed in the UI via `RoleResource` [plugins/webkul/security/src/Filament/Resources/RoleResource.php:31-106](). 

Key concepts covered in the child page:
- **Filament Shield Integration**: Automatic discovery of resources, pages, and widgets to generate granular permissions [plugins/webkul/security/src/Filament/Resources/RoleResource.php:152-187]().
- **System Role Safeguards**: `Role` model hooks prevent modification or deletion of core system roles (`admin`, `super_admin`) [plugins/webkul/security/src/Models/Role.php:25-42]().
- **Policies**: Fine-grained authorization logic implemented in classes like `UserPolicy` [plugins/webkul/security/src/Policies/UserPolicy.php:9-116](), checking record ownership and scope permissions.

For detailed breakdown of permission sync modes and form schemas, see [Roles and Permissions](#9.2).

Sources: [plugins/webkul/security/src/Filament/Resources/RoleResource.php:31-106](), [plugins/webkul/security/src/Models/Role.php:25-42](), [plugins/webkul/security/src/Policies/UserPolicy.php:9-116]()

---

## Multi-Company Permissions & Scoping

Users operate within specific company boundaries enforced by the multi-tenant architecture:
- **Default Company**: Defined via `default_company_id`, establishing the primary tenant context on login [plugins/webkul/security/src/Models/User.php:47]().
- **Allowed Companies**: Linked via the `user_allowed_companies` pivot table, determining which company switchers are available to the user [plugins/webkul/security/src/Models/User.php:118-121]().
- **Resource Permission Scope**: The `resource_permission` attribute (`PermissionType` enum) dictates whether a user has `GLOBAL`, `INDIVIDUAL`, or `GROUP`-level data visibility [plugins/webkul/security/src/Models/User.php:48]().

```mermaid
flowchart LR
    User["Webkul\Security\Models\User"] -->|defaultCompany| Default["Company Context"]
    User -->|allowedCompanies| Allowed["Allowed Companies List"]
    User -->|resource_permission| Enum["PermissionType (GLOBAL/INDIVIDUAL/GROUP)"]
    User -->|canAccessPanel| Panel["Filament Admin Panel"]
```

Sources: [plugins/webkul/security/src/Models/User.php:47-56](), [plugins/webkul/security/src/Models/User.php:118-126]()

---

# Page: User Management

# User Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [app/Http/Middleware/SetLocale.php](app/Http/Middleware/SetLocale.php)
- [config/app.php](config/app.php)
- [config/sanctum.php](config/sanctum.php)
- [lang/ar/admin.php](lang/ar/admin.php)
- [lang/en/admin.php](lang/en/admin.php)
- [lang/es/admin.php](lang/es/admin.php)
- [lang/fr/admin.php](lang/fr/admin.php)
- [lang/pt_BR/admin.php](lang/pt_BR/admin.php)
- [plugins/webkul/plugin-manager/src/Console/Commands/FindMissingTranslations.php](plugins/webkul/plugin-manager/src/Console/Commands/FindMissingTranslations.php)
- [plugins/webkul/security/database/migrations/2025_08_21_082229_alter_roles_table.php](plugins/webkul/security/database/migrations/2025_08_21_082229_alter_roles_table.php)
- [plugins/webkul/security/database/migrations/2025_08_21_101646_alter_users_table.php](plugins/webkul/security/database/migrations/2025_08_21_101646_alter_users_table.php)
- [plugins/webkul/security/database/migrations/2026_01_23_074142_add_multi_factor_auth_columns_in_users_table.php](plugins/webkul/security/database/migrations/2026_01_23_074142_add_multi_factor_auth_columns_in_users_table.php)
- [plugins/webkul/security/resources/lang/en/filament/resources/role/pages/create-role.php](plugins/webkul/security/resources/lang/en/filament/resources/role/pages/create-role.php)
- [plugins/webkul/security/resources/lang/en/filament/resources/user.php](plugins/webkul/security/resources/lang/en/filament/resources/user.php)
- [plugins/webkul/security/resources/lang/en/filament/resources/user/pages/edit-user.php](plugins/webkul/security/resources/lang/en/filament/resources/user/pages/edit-user.php)
- [plugins/webkul/security/src/Filament/Clusters/Settings/Pages/ManageCurrency.php](plugins/webkul/security/src/Filament/Clusters/Settings/Pages/ManageCurrency.php)
- [plugins/webkul/security/src/Filament/Clusters/Settings/Pages/ManageUsers.php](plugins/webkul/security/src/Filament/Clusters/Settings/Pages/ManageUsers.php)
- [plugins/webkul/security/src/Filament/Resources/RoleResource.php](plugins/webkul/security/src/Filament/Resources/RoleResource.php)
- [plugins/webkul/security/src/Filament/Resources/RoleResource/Pages/CreateRole.php](plugins/webkul/security/src/Filament/Resources/RoleResource/Pages/CreateRole.php)
- [plugins/webkul/security/src/Filament/Resources/RoleResource/Pages/EditRole.php](plugins/webkul/security/src/Filament/Resources/RoleResource/Pages/EditRole.php)
- [plugins/webkul/security/src/Filament/Resources/RoleResource/Pages/ViewRole.php](plugins/webkul/security/src/Filament/Resources/RoleResource/Pages/ViewRole.php)
- [plugins/webkul/security/src/Filament/Resources/UserResource.php](plugins/webkul/security/src/Filament/Resources/UserResource.php)
- [plugins/webkul/security/src/Filament/Resources/UserResource/Pages/EditUser.php](plugins/webkul/security/src/Filament/Resources/UserResource/Pages/EditUser.php)
- [plugins/webkul/security/src/Filament/Resources/UserResource/Pages/ViewUsers.php](plugins/webkul/security/src/Filament/Resources/UserResource/Pages/ViewUsers.php)
- [plugins/webkul/security/src/Models/Company.php](plugins/webkul/security/src/Models/Company.php)
- [plugins/webkul/security/src/Models/Role.php](plugins/webkul/security/src/Models/Role.php)
- [plugins/webkul/security/src/Models/User.php](plugins/webkul/security/src/Models/User.php)
- [plugins/webkul/security/src/Policies/CompanyPolicy.php](plugins/webkul/security/src/Policies/CompanyPolicy.php)
- [plugins/webkul/security/src/Policies/RolePolicy.php](plugins/webkul/security/src/Policies/RolePolicy.php)
- [plugins/webkul/security/src/Policies/TeamPolicy.php](plugins/webkul/security/src/Policies/TeamPolicy.php)
- [plugins/webkul/security/src/Policies/UserPolicy.php](plugins/webkul/security/src/Policies/UserPolicy.php)
- [plugins/webkul/security/tests/Feature/API/V1/AuthTest.php](plugins/webkul/security/tests/Feature/API/V1/AuthTest.php)
- [plugins/webkul/security/tests/Feature/Workflows/TokenRevocationTest.php](plugins/webkul/security/tests/Feature/Workflows/TokenRevocationTest.php)
- [plugins/webkul/support/resources/lang/ar/filament/pages/profile.php](plugins/webkul/support/resources/lang/ar/filament/pages/profile.php)
- [plugins/webkul/support/resources/lang/en/filament/pages/profile.php](plugins/webkul/support/resources/lang/en/filament/pages/profile.php)
- [plugins/webkul/support/resources/views/pages/profile.blade.php](plugins/webkul/support/resources/views/pages/profile.blade.php)
- [plugins/webkul/support/src/Filament/Pages/Profile.php](plugins/webkul/support/src/Filament/Pages/Profile.php)
- [plugins/webkul/support/src/Traits/HasRtlSupport.php](plugins/webkul/support/src/Traits/HasRtlSupport.php)

</details>



## Purpose and Scope

This document describes the user management subsystem in AureusERP, covering user creation, multi-factor authentication (MFA), localization, user profile handling, role-based security constraints, and multi-company relationships. The system manages user accounts via `UserResource` [plugins/webkul/security/src/Filament/Resources/UserResource.php:25-164]() in the security plugin and `Profile` [plugins/webkul/support/src/Filament/Pages/Profile.php:31-143]() in the support plugin.

For roles and permissions, see [Roles and Permissions](#9.2). For company multi-tenancy, see [Company and Branch Management](#8.2).

---

## User Model and Core Attributes

The user entity is implemented through the `User` model [plugins/webkul/security/src/Models/User.php:31-186](), extending Laravel's base user model and integrating Spatie permissions, ownership scopes, and multi-factor authentication contracts.

### Core Attributes and Casts

| Attribute | Data Type | Purpose / Cast |
|-----------|-----------|----------------|
| `name` | string | Display name |
| `email` | string | Authentication email |
| `password` | hashed string | Credentials |
| `is_active` | boolean | Controls `canAccessPanel(Panel $panel)` check [plugins/webkul/security/src/Models/User.php:77-80]() |
| `is_default` | boolean | System protection flag preventing unauthorized deletion |
| `language` | string | Preferred user locale |
| `resource_permission` | `PermissionType` enum | Data access scope (GLOBAL/INDIVIDUAL/GROUP) [plugins/webkul/security/src/Models/User.php:48-54]() |
| `default_company_id` | integer | Primary company context foreign key [plugins/webkul/security/src/Models/User.php:47-53]() |
| `partner_id` | integer | Linked partner record for avatars and contacts [plugins/webkul/security/src/Models/User.php:43-116]() |

**Sources:** [plugins/webkul/security/src/Models/User.php:31-60]()

### Multi-Factor Authentication (MFA) Integration

The `User` model implements Filament's MFA contracts (`HasAppAuthentication`, `HasAppAuthenticationRecovery`, `HasEmailAuthentication`) [plugins/webkul/security/src/Models/User.php:31-38]() and uses corresponding traits (`InteractsWithAppAuthentication`, `InteractsWithAppAuthenticationRecovery`, `InteractsWithEmailAuthentication`) added via database migrations (`add_multi_factor_auth_columns_in_users_table.php`).

```mermaid
graph TD
    User["User Model\nplugins/webkul/security/src/Models/User.php"] --> HasApp["HasAppAuthentication"]
    User --> HasAppRec["HasAppAuthenticationRecovery"]
    User --> HasEmail["HasEmailAuthentication"]
    User --> Traits["InteractsWithAppAuthentication\nInteractsWithEmailAuthentication"]
```

**Sources:** [plugins/webkul/security/src/Models/User.php:31-38](), [plugins/webkul/security/database/migrations/2026_01_23_074142_add_multi_factor_auth_columns_in_users_table.php:1-30]()

---

## UserResource Form Sections & Validation

`UserResource` [plugins/webkul/security/src/Filament/Resources/UserResource.php:25-164]() organizes user management into structured form sections defined in `UserForm` and handled by resource pages (`CreateUser`, `EditUser`, `ViewUsers`).

```mermaid
graph TB
    subgraph "Code Entity Space"
        UR["UserResource\nplugins/webkul/security/src/Filament/Resources/UserResource.php"]
        EU["EditUser\nplugins/webkul/security/src/Filament/Resources/UserResource/Pages/EditUser.php"]
        UF["UserForm Schema\nplugins/webkul/security/src/Filament/Resources/UserResource/Schemas/UserForm.php"]
        Model["User Model\nplugins/webkul/security/src/Models/User.php"]
    end

    subgraph "Natural Language Space"
        AdminPanel["Admin Panel UI"] -->|CRUD| UR
        UR -->|Configures| UF
        EU -->|Handles Passwords| Model
    end
```
**Sources:** [plugins/webkul/security/src/Filament/Resources/UserResource.php:25-73](), [plugins/webkul/security/src/Filament/Resources/UserResource/Pages/EditUser.php:32-65]()

### Administrative Safeguards & Role Constraints

To protect system integrity, `UserResource` implements strict validation checks on admin roles and deletions:
- `canDeleteUser(User $record)`: Prevents deleting the logged-in user or any record where `is_default` is true [plugins/webkul/security/src/Filament/Resources/UserResource.php:75-78]().
- `ensureAdminRoleConstraints(?User $record, array $roleIds)`: Throws a `ValidationException` if an attempt is made to remove the admin role from the first user ID or drop the last remaining admin in the system [plugins/webkul/security/src/Filament/Resources/UserResource.php:80-116]().

**Sources:** [plugins/webkul/security/src/Filament/Resources/UserResource.php:75-116]()

---

## Profile Page and Localization

The user profile subsystem allows users to update their personal information, preferred language, and security settings.

### Profile Form Implementation

The `Profile` page (`Webkul\Support\Filament\Pages\Profile`) [plugins/webkul/support/src/Filament/Pages/Profile.php:31-143]() defines form schemas for updating avatars, names, emails, and language preferences.

```mermaid
graph TD
    ProfilePage["Profile\nWebkul\Support\Filament\Pages\Profile"] --> EditProfileForm["editProfileForm()"]
    ProfilePage --> EditPasswordForm["editPasswordForm()"]
    EditProfileForm --> AvatarInput["FileUpload avatar\ndirectory: users/avatars"]
    EditProfileForm --> LangSelect["Select language\nconfig('app.supported_locales')"]
    ProfilePage --> MFAChk{"Filament::hasMultiFactorAuthentication()"}
    MFAChk -->|True| MFASchema["multiFactorAuthenticationSchema"]
```

**Sources:** [plugins/webkul/support/src/Filament/Pages/Profile.php:52-143]()

### Language & Localization Workflow

Language selection on user profiles and requests interacts with `SetLocale` middleware [app/Http/Middleware/SetLocale.php:11-44]() to resolve the active application locale:

```mermaid
graph LR
    Req["Incoming Request\napp/Http/Middleware/SetLocale.php"] --> Query["Query Param ?lang="]
    Query -->|If null| SessionLoc["Session locale"]
    SessionLoc -->|If null| UserLang["User Model -> language"]
    UserLang -->|If null| AppFallback["config('app.locale')"]
    AppFallback --> SetApp["App::setLocale(locale)"]
```

**Sources:** [app/Http/Middleware/SetLocale.php:18-42]()

---

## User-Company Relationships & Multi-Tenancy

Users maintain robust multi-company relationships through dedicated foreign keys and pivot tables.

| Relationship | Method | Target Model | Description |
|--------------|--------|--------------|-------------|
| Default Company | `defaultCompany()` | `Company` | BelongsTo relationship via `default_company_id` [plugins/webkul/security/src/Models/User.php:123-126]() |
| Allowed Companies | `allowedCompanies()` | `Company` | BelongsToMany relationship via `user_allowed_companies` [plugins/webkul/security/src/Models/User.php:118-121]() |
| Partner Profile | `partner()` | `Partner` | BelongsTo relationship ignoring CompanyScope [plugins/webkul/security/src/Models/User.php:112-116]() |
| Employee Record | `employee()` | `Employee` | HasOne relationship [plugins/webkul/security/src/Models/User.php:97-100]() |

**Sources:** [plugins/webkul/security/src/Models/User.php:97-126]()

---

## Sources

- [plugins/webkul/security/src/Filament/Resources/UserResource.php]()
- [plugins/webkul/security/src/Models/User.php]()
- [plugins/webkul/support/src/Filament/Pages/Profile.php]()
- [app/Http/Middleware/SetLocale.php]()
- [plugins/webkul/security/src/Filament/Resources/UserResource/Pages/EditUser.php]()
- [plugins/webkul/security/database/migrations/2026_01_23_074142_add_multi_factor_auth_columns_in_users_table.php]()

---

# Page: Roles and Permissions

# Roles and Permissions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.scribe/.filehashes](.scribe/.filehashes)
- [.scribe/auth.md](.scribe/auth.md)
- [bootstrap/app.php](bootstrap/app.php)
- [config/filament-shield.php](config/filament-shield.php)
- [config/sanctum.php](config/sanctum.php)
- [plugins/webkul/accounting/resources/dist/accounting.css](plugins/webkul/accounting/resources/dist/accounting.css)
- [plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/aged-payable.blade.php](plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/aged-payable.blade.php)
- [plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/aged-receivable.blade.php](plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/aged-receivable.blade.php)
- [plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/balance-sheet.blade.php](plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/balance-sheet.blade.php)
- [plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/general-ledger.blade.php](plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/general-ledger.blade.php)
- [plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/partner-ledger.blade.php](plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/partner-ledger.blade.php)
- [plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/profit-loss.blade.php](plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/profit-loss.blade.php)
- [plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/trial-balance.blade.php](plugins/webkul/accounting/resources/views/filament/clusters/reporting/pages/trial-balance.blade.php)
- [plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/AgedPayable.php](plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/AgedPayable.php)
- [plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/AgedReceivable.php](plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/AgedReceivable.php)
- [plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/BalanceSheet.php](plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/BalanceSheet.php)
- [plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/GeneralLedger.php](plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/GeneralLedger.php)
- [plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/PartnerLedger.php](plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/PartnerLedger.php)
- [plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/ProfitLoss.php](plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/ProfitLoss.php)
- [plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/TrialBalance.php](plugins/webkul/accounting/src/Filament/Clusters/Reporting/Pages/TrialBalance.php)
- [plugins/webkul/plugin-manager/src/PermissionManager.php](plugins/webkul/plugin-manager/src/PermissionManager.php)
- [plugins/webkul/security/database/migrations/2025_08_21_082229_alter_roles_table.php](plugins/webkul/security/database/migrations/2025_08_21_082229_alter_roles_table.php)
- [plugins/webkul/security/database/migrations/2025_08_21_101646_alter_users_table.php](plugins/webkul/security/database/migrations/2025_08_21_101646_alter_users_table.php)
- [plugins/webkul/security/resources/lang/en/filament/resources/role/pages/create-role.php](plugins/webkul/security/resources/lang/en/filament/resources/role/pages/create-role.php)
- [plugins/webkul/security/resources/lang/en/filament/resources/user.php](plugins/webkul/security/resources/lang/en/filament/resources/user.php)
- [plugins/webkul/security/resources/lang/en/filament/resources/user/pages/edit-user.php](plugins/webkul/security/resources/lang/en/filament/resources/user/pages/edit-user.php)
- [plugins/webkul/security/routes/api.php](plugins/webkul/security/routes/api.php)
- [plugins/webkul/security/src/Filament/Clusters/Settings/Pages/ManageCurrency.php](plugins/webkul/security/src/Filament/Clusters/Settings/Pages/ManageCurrency.php)
- [plugins/webkul/security/src/Filament/Clusters/Settings/Pages/ManageUsers.php](plugins/webkul/security/src/Filament/Clusters/Settings/Pages/ManageUsers.php)
- [plugins/webkul/security/src/Filament/Resources/RoleResource.php](plugins/webkul/security/src/Filament/Resources/RoleResource.php)
- [plugins/webkul/security/src/Filament/Resources/RoleResource/Pages/CreateRole.php](plugins/webkul/security/src/Filament/Resources/RoleResource/Pages/CreateRole.php)
- [plugins/webkul/security/src/Filament/Resources/RoleResource/Pages/EditRole.php](plugins/webkul/security/src/Filament/Resources/RoleResource/Pages/EditRole.php)
- [plugins/webkul/security/src/Filament/Resources/RoleResource/Pages/ViewRole.php](plugins/webkul/security/src/Filament/Resources/RoleResource/Pages/ViewRole.php)
- [plugins/webkul/security/src/Filament/Resources/UserResource.php](plugins/webkul/security/src/Filament/Resources/UserResource.php)
- [plugins/webkul/security/src/Filament/Resources/UserResource/Pages/EditUser.php](plugins/webkul/security/src/Filament/Resources/UserResource/Pages/EditUser.php)
- [plugins/webkul/security/src/Filament/Resources/UserResource/Pages/ViewUsers.php](plugins/webkul/security/src/Filament/Resources/UserResource/Pages/ViewUsers.php)
- [plugins/webkul/security/src/Http/Controllers/API/V1/AuthController.php](plugins/webkul/security/src/Http/Controllers/API/V1/AuthController.php)
- [plugins/webkul/security/src/Models/Company.php](plugins/webkul/security/src/Models/Company.php)
- [plugins/webkul/security/src/Models/Role.php](plugins/webkul/security/src/Models/Role.php)
- [plugins/webkul/security/src/Models/Scopes/OwnershipScope.php](plugins/webkul/security/src/Models/Scopes/OwnershipScope.php)
- [plugins/webkul/security/src/Models/User.php](plugins/webkul/security/src/Models/User.php)
- [plugins/webkul/security/src/Policies/CompanyPolicy.php](plugins/webkul/security/src/Policies/CompanyPolicy.php)
- [plugins/webkul/security/src/Policies/RolePolicy.php](plugins/webkul/security/src/Policies/RolePolicy.php)
- [plugins/webkul/security/src/Policies/TeamPolicy.php](plugins/webkul/security/src/Policies/TeamPolicy.php)
- [plugins/webkul/security/src/Policies/UserPolicy.php](plugins/webkul/security/src/Policies/UserPolicy.php)
- [plugins/webkul/security/src/SecurityServiceProvider.php](plugins/webkul/security/src/SecurityServiceProvider.php)
- [plugins/webkul/security/tests/Feature/API/V1/AuthTest.php](plugins/webkul/security/tests/Feature/API/V1/AuthTest.php)
- [plugins/webkul/security/tests/Feature/Workflows/TokenRevocationTest.php](plugins/webkul/security/tests/Feature/Workflows/TokenRevocationTest.php)
- [plugins/webkul/support/src/Models/Scopes/AllowedCompanyScope.php](plugins/webkul/support/src/Models/Scopes/AllowedCompanyScope.php)
- [plugins/webkul/support/src/Models/Scopes/CompaniesScope.php](plugins/webkul/support/src/Models/Scopes/CompaniesScope.php)
- [plugins/webkul/support/src/Models/Scopes/CompanyScope.php](plugins/webkul/support/src/Models/Scopes/CompanyScope.php)
- [plugins/webkul/support/src/Services/CompanyContext.php](plugins/webkul/support/src/Services/CompanyContext.php)
- [public/css/accounting/accounting.css](public/css/accounting/accounting.css)

</details>



## Purpose and Scope

This document covers the role-based access control (RBAC) system in AureusERP, including role assignments, permission generation, resource-level access control via `resource_permission` enums, team memberships, Filament Shield integration, policies, and permission key generation. The system uses Filament Shield integrated with Spatie's Laravel Permission package to provide granular access control across all plugins and resources.

For user management and user-company relationships, see [User Management](#9.1). For company multi-tenancy, see [Company and Branch Management](#8.2).

Sources: [plugins/webkul/security/src/Filament/Resources/UserResource.php:1-164](), [plugins/webkul/security/src/Filament/Resources/RoleResource.php:1-197](), [config/filament-shield.php:1-206]()

---

## System Architecture

The permission system consists of several interconnected components that work together to enforce access control throughout the application, bridging user identity, role assignments, Spatie permission models, Filament Shield discovery, and ownership scopes.

```mermaid
graph TB
    User["User<br/>(Webkul\\Security\\Models\\User)"]
    Role["Role<br/>(Webkul\\Security\\Models\\Role)"]
    Permission["Permission<br/>(Spatie\\Permission\\Models\\Permission)"]
    Team["Team<br/>(user_team pivot)"]
    RoleResource["RoleResource<br/>(Webkul\\Security\\Filament\\Resources\\RoleResource)"]
    UserResource["UserResource<br/>(Webkul\\Security\\Filament\\Resources\\UserResource)"]
    FilamentShield["FilamentShield<br/>(BezhanSalleh\\FilamentShield\\Facades\\FilamentShield)"]
    
    User -->|"belongsToMany"| Role
    User -->|"belongsToMany"| Team
    User -->|"has resource_permission"| ResourcePermissionEnum["resource_permission<br/>(PermissionType enum)"]
    
    Role -->|"belongsToMany"| Permission
    
    RoleResource -->|"discoverResources()"| FilamentShield
    UserResource -->|"getEloquentQuery()->ownership()"| User
    
    FilamentShield -->|"generates permissions"| Permission
```

Sources: [plugins/webkul/security/src/Filament/Resources/UserResource.php:21-36](), [plugins/webkul/security/src/Filament/Resources/RoleResource.php:28-187](), [plugins/webkul/security/src/Models/User.php:31-95]()

---

## User Permission Configuration

Users are assigned permissions through three mechanisms: roles, teams, and a resource permission type (`resource_permission`) that determines data visibility scope.

### User Form Schema & Attributes

The `User` model merges fillable attributes for security settings, defining `resource_permission` as a `PermissionType` enum and establishing relationships with `teams`, `allowedCompanies`, and `roles` [plugins/webkul/security/src/Models/User.php:40-126]().

```mermaid
graph LR
    UserForm["UserForm schema"] --> RolesSelect["roles relation"]
    UserForm --> ResourcePermField["resource_permission enum"]
    UserForm --> TeamsSelect["teams relation"]
    
    ResourcePermField --> EnumClass["Webkul\\Security\\Enums\\PermissionType"]
```

Sources: [plugins/webkul/security/src/Models/User.php:40-57](), [plugins/webkul/security/src/Filament/Resources/UserResource.php:60-63]()

### Resource Permission Types

The `resource_permission` attribute controls which records a user can access based on ownership scoping (`HasOwnershipScope`):

* `GLOBAL`: Unrestricted access across records.
* `INDIVIDUAL`: Access restricted to records created by the user (`creator_id = user.id`) [plugins/webkul/security/src/Models/User.php:67-73]().
* `GROUP`: Access restricted to records created by members of the user's assigned teams.

Sources: [plugins/webkul/security/src/Models/User.php:31-73]()

---

## Role Management and `RoleResource`

Roles are managed through Filament Shield's resource extension (`RoleResource`) and stored in the database using Spatie's permission tables [plugins/webkul/security/src/Filament/Resources/RoleResource.php:31-32]().

### Role Form & Synchronization (`EditRole`)

When editing roles via `EditRole`, form data is prepared and synchronized using `getAllFormPermissions()` and `syncPermissionsByNames()` [plugins/webkul/security/src/Filament/Resources/RoleResource/Pages/EditRole.php:50-86](). Protected system roles invoke deletion guards [plugins/webkul/security/src/Filament/Resources/RoleResource/Pages/EditRole.php:29-40]().

```mermaid
sequenceDiagram
    participant Admin as Admin User
    participant EditRole as EditRole Page
    participant RoleResource as RoleResource
    participant DB as Database
    
    Admin->>EditRole: Submit Role Form
    EditRole->>RoleResource: getAllFormPermissions()
    EditRole->>EditRole: mutateFormDataBeforeSave()
    EditRole->>DB: Save Role
    EditRole->>DB: syncPermissionsByNames(permissions)
```

Sources: [plugins/webkul/security/src/Filament/Resources/RoleResource.php:136-150](), [plugins/webkul/security/src/Filament/Resources/RoleResource/Pages/EditRole.php:62-89]()

---

## Permission Generation and Naming

Permissions are discovered and generated via `FilamentShield` integration in `RoleResource`.

### Discovery & Prefixes

`RoleResource` defines standard permission prefixes and discovers plugin resources while excluding management models like `RoleResource` itself [plugins/webkul/security/src/Filament/Resources/RoleResource.php:65-187]().

```mermaid
flowchart TD
    Start["RoleResource::getResources()"] --> Discover["FilamentShield::discoverResources()"]
    Discover --> Reject["Reject RoleResource & Exclusions"]
    Reject --> MapKeys["Map Model & Resource FQCN"]
    MapKeys --> GetAllFormPermissions["getAllFormPermissions()"]
```

Sources: [plugins/webkul/security/src/Filament/Resources/RoleResource.php:65-187]()

### Permission Prefixes

| Prefix | Scope / Operation |
|---|---|
| `view` | View single record |
| `view_any` | View index / listing |
| `create` | Create new records |
| `update` | Update existing records |
| `delete` | Soft delete record |
| `delete_any` | Bulk soft delete |

Sources: [plugins/webkul/security/src/Filament/Resources/RoleResource.php:65-75]()

---

## Policy-Based Authorization and Protection Constraints

Resource policies and `UserResource` enforce strict constraints regarding admin users and role assignments.

### Admin Role Constraints (`UserResource`)

`UserResource::ensureAdminRoleConstraints()` inspects protected admin role IDs (`getProtectedAdminRoleIds()`) and throws a `ValidationException` if an administrator attempts to remove the last admin or strip admin rights from the initial user record [plugins/webkul/security/src/Filament/Resources/UserResource.php:80-153]().

```mermaid
graph TD
    UserEdit["UserResource::ensureAdminRoleConstraints"] --> GetAdminRoles["getProtectedAdminRoleIds()"]
    GetAdminRoles --> CheckFirstUser{"Is first user & !willBeAdmin?"}
    CheckFirstUser -->|Yes| Throw1["ValidationException: first-user-must-be-admin"]
    CheckFirstUser -->|No| CheckLastAdmin{"Admin count == 1 & removing admin?"}
    CheckLastAdmin -->|Yes| Throw2["ValidationException: cannot-remove-last-admin"]
    CheckLastAdmin -->|No| Allow["Proceed with save"]
```

Sources: [plugins/webkul/security/src/Filament/Resources/UserResource.php:80-116]()

---

## Team Memberships and API Authentication

Users maintain team memberships through the `user_team` pivot table (`teams()` relationship) [plugins/webkul/security/src/Models/User.php:92-95](). Additionally, `SecurityServiceProvider` configures Laravel Sanctum token authentication to verify that tokenable users remain active (`is_active` flag) [plugins/webkul/security/src/SecurityServiceProvider.php:54-56]().

```mermaid
sequenceDiagram
    participant API as API Client
    participant Sanctum as Laravel Sanctum
    participant SecurityProv as SecurityServiceProvider
    participant User as User Model
    
    API->>Sanctum: Request with Bearer Token
    Sanctum->>SecurityProv: authenticateAccessTokensUsing() callback
    SecurityProv->>User: Check tokenable->is_active
    User-->>SecurityProv: boolean status
    SecurityProv-->>Sanctum: Validate token access
```

Sources: [plugins/webkul/security/src/SecurityServiceProvider.php:54-56](), [plugins/webkul/security/src/Models/User.php:31-79]()

---

# Page: HR and Time Management

# HR and Time Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/accounting/src/Filament/Clusters/Vendors/Resources/VendorResource.php](plugins/webkul/accounting/src/Filament/Clusters/Vendors/Resources/VendorResource.php)
- [plugins/webkul/accounts/src/Filament/Resources/CustomerResource.php](plugins/webkul/accounts/src/Filament/Resources/CustomerResource.php)
- [plugins/webkul/accounts/src/Filament/Resources/PartnerResource.php](plugins/webkul/accounts/src/Filament/Resources/PartnerResource.php)
- [plugins/webkul/contacts/src/Filament/Resources/PartnerResource.php](plugins/webkul/contacts/src/Filament/Resources/PartnerResource.php)
- [plugins/webkul/employees/src/Filament/Resources/EmployeeResource.php](plugins/webkul/employees/src/Filament/Resources/EmployeeResource.php)
- [plugins/webkul/employees/src/Filament/Resources/EmployeeResource/Pages/ViewEmployee.php](plugins/webkul/employees/src/Filament/Resources/EmployeeResource/Pages/ViewEmployee.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/RouteResource.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/RouteResource.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/StorageCategoryResource.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/StorageCategoryResource.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/PackageResource.php](plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/PackageResource.php)
- [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/VendorResource.php](plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/VendorResource.php)
- [plugins/webkul/partners/src/Filament/Resources/PartnerResource.php](plugins/webkul/partners/src/Filament/Resources/PartnerResource.php)
- [plugins/webkul/projects/src/Filament/Resources/ProjectResource.php](plugins/webkul/projects/src/Filament/Resources/ProjectResource.php)
- [plugins/webkul/projects/src/Filament/Resources/TaskResource.php](plugins/webkul/projects/src/Filament/Resources/TaskResource.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/VendorResource.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/VendorResource.php)
- [plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/ApplicantResource.php](plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/ApplicantResource.php)
- [plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/CandidateResource.php](plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/CandidateResource.php)
- [plugins/webkul/time-off/src/Filament/Clusters/Configurations/Resources/AccrualPlanResource.php](plugins/webkul/time-off/src/Filament/Clusters/Configurations/Resources/AccrualPlanResource.php)
- [plugins/webkul/website/src/Filament/Admin/Resources/PartnerResource.php](plugins/webkul/website/src/Filament/Admin/Resources/PartnerResource.php)

</details>



## Purpose and Scope

This document provides a high-level overview of the HR and Time Management subsystem within AureusERP. The module orchestrates employee lifecycle management, organizational hierarchies, recruitment pipelines, time tracking (timesheets), and comprehensive time-off management with multi-stage approval workflows. 

As a parent wiki page, this document outlines the fundamental domains and links to dedicated child pages for granular technical specifications:
- For calendar widgets, FullCalendar integration, leave allocations, accrual plans, and balance checks, see [Time-Off Management](#10.1).
- For approval actions, `State` enum transitions, managerial flows, and reporting, see [Leave Approval Workflow](#10.2).
- For employee profiles, skills, resumes, departments, job positions, and activity plans, see [Employees and Organization Configuration](#10.3).
- For job positions, candidates, applicants, stages, refuse reasons, and recruitment dashboards, see [Recruitment](#10.4).

---

## HR & Time Management Architecture

The HR and Time Management subsystem integrates several specialized plugins (`employees`, `time-off`, `recruitments`, `projects`, etc.) to provide complete personnel operations. 

```mermaid
graph TB
    subgraph "Code Entity Space"
        ER["EmployeeResource<br/>plugins/webkul/employees/src/Filament/Resources/EmployeeResource.php"]
        TOR["TimeOffResource<br/>plugins/webkul/time-off/src/Filament/Clusters/Management/Resources/TimeOffResource.php"]
        MTOR["MyTimeOffResource<br/>plugins/webkul/time-off/src/Filament/Clusters/MyTime/Resources/MyTimeOffResource.php"]
        APR["ApplicantResource<br/>plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/ApplicantResource.php"]
        CAR["CandidateResource<br/>plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/CandidateResource.php"]
        APR_PLAN["AccrualPlanResource<br/>plugins/webkul/time-off/src/Filament/Clusters/Configurations/Resources/AccrualPlanResource.php"]
    end

    subgraph "Business Domains"
        ED["Employees & Organization"]
        TOM["Time-Off Requests"]
        AW["Approval Workflows"]
        REC["Recruitment Pipeline"]
    end

    ED --> ER
    TOM --> TOR
    TOM --> MTOR
    AW --> TOR
    REC --> APR
    REC --> CAR
    TOM --> APR_PLAN
```
**Sources:**
- [plugins/webkul/employees/src/Filament/Resources/EmployeeResource.php:25-112]()
- [plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/ApplicantResource.php:22-89]()
- [plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/CandidateResource.php:22-101]()
- [plugins/webkul/time-off/src/Filament/Clusters/Configurations/Resources/AccrualPlanResource.php:20-74]()

---

## Time-Off Management

The time-off module governs employee vacation, sick leaves, and custom absence categories. It incorporates dynamic business-day calculators, overlap validators, and visual calendar representations powered by FullCalendar.

For comprehensive details on calendar widgets, `Leave` models, `HolidayStatus` types, allocations, accrual plans, public holidays, and balance-checking logic, refer to [Time-Off Management](#10.1).

**Sources:**
- [plugins/webkul/time-off/src/Filament/Clusters/Configurations/Resources/AccrualPlanResource.php:20-74]()

---

## Leave Approval Workflow

Leave requests progress through a rigorous state machine ranging from initial submission to final managerial validation or refusal. Managers utilize specialized Filament resource clusters to inspect, approve, or reject employee requests.

For detailed documentation on `TimeOffResource` approval actions, `State` enum transitions, self-service request handling via `MyTimeOffResource`, and employee/type reporting, refer to [Leave Approval Workflow](#10.2).

```mermaid
graph LR
    subgraph "Workflow State Space"
        S_CONFIRM["State::CONFIRM<br/>(Submitted)"]
        S_VAL1["State::VALIDATE_ONE<br/>(Manager Review)"]
        S_VAL2["State::VALIDATE_TWO<br/>(Final Approval)"]
        S_REFUSE["State::REFUSE<br/>(Rejected)"]
    end

    S_CONFIRM -->|approvalAction| S_VAL1
    S_CONFIRM -->|refuseAction| S_REFUSE
    S_VAL1 -->|approvalAction| S_VAL2
    S_VAL1 -->|refuseAction| S_REFUSE
```
**Sources:**
- [plugins/webkul/time-off/src/Filament/Clusters/Configurations/Resources/AccrualPlanResource.php:20-74]()

---

## Employees and Organization Configuration

The employee records module manages professional profiles, department affiliations, job positions, employment types, work locations, departure reasons, and customized activity plans. It also extends employee profiles with detailed skills and resume relation managers.

For complete coverage of `EmployeeResource`, skills management (`ManageSkill`), and resume tracking (`ManageResume`), refer to [Employees and Organization Configuration](#10.3).

**Sources:**
- [plugins/webkul/employees/src/Filament/Resources/EmployeeResource.php:25-112]()

---

## Recruitment

The recruitment plugin handles candidate sourcing and applicant tracking pipelines. It structures recruitment workflows around job positions, candidates, applicants, customizable pipeline stages, refusal reasons, degrees, and recruitment dashboard widgets.

For implementation specifics regarding `ApplicantResource`, `CandidateResource`, and stage configurations, refer to [Recruitment](#10.4).

**Sources:**
- [plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/ApplicantResource.php:22-89]()
- [plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/CandidateResource.php:22-101]()

---

# Page: Time-Off Management

# Time-Off Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/partners/src/Filament/Resources/BankResource.php](plugins/webkul/partners/src/Filament/Resources/BankResource.php)
- [plugins/webkul/partners/src/Policies/BankAccountPolicy.php](plugins/webkul/partners/src/Policies/BankAccountPolicy.php)
- [plugins/webkul/partners/src/Policies/BankPolicy.php](plugins/webkul/partners/src/Policies/BankPolicy.php)
- [plugins/webkul/partners/src/Policies/IndustryPolicy.php](plugins/webkul/partners/src/Policies/IndustryPolicy.php)
- [plugins/webkul/partners/src/Policies/TagPolicy.php](plugins/webkul/partners/src/Policies/TagPolicy.php)
- [plugins/webkul/partners/src/Policies/TitlePolicy.php](plugins/webkul/partners/src/Policies/TitlePolicy.php)
- [plugins/webkul/time-off/database/seeders/DatabaseSeeder.php](plugins/webkul/time-off/database/seeders/DatabaseSeeder.php)
- [plugins/webkul/time-off/resources/lang/ar/filament/widgets/calendar-widget.php](plugins/webkul/time-off/resources/lang/ar/filament/widgets/calendar-widget.php)
- [plugins/webkul/time-off/resources/lang/en/filament/clusters/configurations/resources/leave-type.php](plugins/webkul/time-off/resources/lang/en/filament/clusters/configurations/resources/leave-type.php)
- [plugins/webkul/time-off/resources/lang/en/filament/clusters/configurations/resources/mandatory-days.php](plugins/webkul/time-off/resources/lang/en/filament/clusters/configurations/resources/mandatory-days.php)
- [plugins/webkul/time-off/resources/lang/en/filament/clusters/management/resources/time-off.php](plugins/webkul/time-off/resources/lang/en/filament/clusters/management/resources/time-off.php)
- [plugins/webkul/time-off/resources/lang/en/filament/clusters/my-time/resources/my-allocation/pages/create-allocation.php](plugins/webkul/time-off/resources/lang/en/filament/clusters/my-time/resources/my-allocation/pages/create-allocation.php)
- [plugins/webkul/time-off/resources/lang/en/filament/clusters/my-time/resources/my-time-off/pages/create-time-off.php](plugins/webkul/time-off/resources/lang/en/filament/clusters/my-time/resources/my-time-off/pages/create-time-off.php)
- [plugins/webkul/time-off/resources/lang/en/filament/clusters/my-time/resources/my-time-off/pages/edit-time-off.php](plugins/webkul/time-off/resources/lang/en/filament/clusters/my-time/resources/my-time-off/pages/edit-time-off.php)
- [plugins/webkul/time-off/resources/lang/en/filament/widgets/calendar-widget.php](plugins/webkul/time-off/resources/lang/en/filament/widgets/calendar-widget.php)
- [plugins/webkul/time-off/resources/lang/en/filament/widgets/overview-calendar-widget.php](plugins/webkul/time-off/resources/lang/en/filament/widgets/overview-calendar-widget.php)
- [plugins/webkul/time-off/resources/lang/es/filament/widgets/calendar-widget.php](plugins/webkul/time-off/resources/lang/es/filament/widgets/calendar-widget.php)
- [plugins/webkul/time-off/resources/lang/fr/filament/widgets/calendar-widget.php](plugins/webkul/time-off/resources/lang/fr/filament/widgets/calendar-widget.php)
- [plugins/webkul/time-off/resources/lang/pt_BR/filament/widgets/calendar-widget.php](plugins/webkul/time-off/resources/lang/pt_BR/filament/widgets/calendar-widget.php)
- [plugins/webkul/time-off/src/Filament/Clusters/Configurations/Resources/LeaveTypeResource.php](plugins/webkul/time-off/src/Filament/Clusters/Configurations/Resources/LeaveTypeResource.php)
- [plugins/webkul/time-off/src/Filament/Clusters/Configurations/Resources/PublicHolidayResource.php](plugins/webkul/time-off/src/Filament/Clusters/Configurations/Resources/PublicHolidayResource.php)
- [plugins/webkul/time-off/src/Filament/Clusters/Management/Resources/AllocationResource.php](plugins/webkul/time-off/src/Filament/Clusters/Management/Resources/AllocationResource.php)
- [plugins/webkul/time-off/src/Filament/Clusters/Management/Resources/AllocationResource/Schemas/AllocationForm.php](plugins/webkul/time-off/src/Filament/Clusters/Management/Resources/AllocationResource/Schemas/AllocationForm.php)
- [plugins/webkul/time-off/src/Filament/Clusters/Management/Resources/TimeOffResource.php](plugins/webkul/time-off/src/Filament/Clusters/Management/Resources/TimeOffResource.php)
- [plugins/webkul/time-off/src/Filament/Clusters/Management/Resources/TimeOffResource/Pages/CreateTimeOff.php](plugins/webkul/time-off/src/Filament/Clusters/Management/Resources/TimeOffResource/Pages/CreateTimeOff.php)
- [plugins/webkul/time-off/src/Filament/Clusters/Management/Resources/TimeOffResource/Pages/EditTimeOff.php](plugins/webkul/time-off/src/Filament/Clusters/Management/Resources/TimeOffResource/Pages/EditTimeOff.php)
- [plugins/webkul/time-off/src/Filament/Clusters/MyTime/Resources/MyAllocationResource.php](plugins/webkul/time-off/src/Filament/Clusters/MyTime/Resources/MyAllocationResource.php)
- [plugins/webkul/time-off/src/Filament/Clusters/MyTime/Resources/MyAllocationResource/Pages/CreateMyAllocation.php](plugins/webkul/time-off/src/Filament/Clusters/MyTime/Resources/MyAllocationResource/Pages/CreateMyAllocation.php)
- [plugins/webkul/time-off/src/Filament/Clusters/MyTime/Resources/MyAllocationResource/Schemas/MyAllocationForm.php](plugins/webkul/time-off/src/Filament/Clusters/MyTime/Resources/MyAllocationResource/Schemas/MyAllocationForm.php)
- [plugins/webkul/time-off/src/Filament/Clusters/MyTime/Resources/MyTimeOffResource.php](plugins/webkul/time-off/src/Filament/Clusters/MyTime/Resources/MyTimeOffResource.php)
- [plugins/webkul/time-off/src/Filament/Clusters/MyTime/Resources/MyTimeOffResource/Pages/CreateMyTimeOff.php](plugins/webkul/time-off/src/Filament/Clusters/MyTime/Resources/MyTimeOffResource/Pages/CreateMyTimeOff.php)
- [plugins/webkul/time-off/src/Filament/Clusters/MyTime/Resources/MyTimeOffResource/Pages/EditMyTimeOff.php](plugins/webkul/time-off/src/Filament/Clusters/MyTime/Resources/MyTimeOffResource/Pages/EditMyTimeOff.php)
- [plugins/webkul/time-off/src/Filament/Clusters/Reporting/Resources/ByEmployeeResource.php](plugins/webkul/time-off/src/Filament/Clusters/Reporting/Resources/ByEmployeeResource.php)
- [plugins/webkul/time-off/src/Filament/Clusters/Reporting/Resources/ByEmployeeResource/Pages/CreateByEmployee.php](plugins/webkul/time-off/src/Filament/Clusters/Reporting/Resources/ByEmployeeResource/Pages/CreateByEmployee.php)
- [plugins/webkul/time-off/src/Filament/Clusters/Reporting/Resources/ByEmployeeResource/Pages/EditByEmployee.php](plugins/webkul/time-off/src/Filament/Clusters/Reporting/Resources/ByEmployeeResource/Pages/EditByEmployee.php)
- [plugins/webkul/time-off/src/Filament/Clusters/Reporting/Resources/ByEmployeeResource/Pages/ListByEmployees.php](plugins/webkul/time-off/src/Filament/Clusters/Reporting/Resources/ByEmployeeResource/Pages/ListByEmployees.php)
- [plugins/webkul/time-off/src/Filament/Clusters/Reporting/Resources/ByEmployeeResource/Pages/ViewByEmployee.php](plugins/webkul/time-off/src/Filament/Clusters/Reporting/Resources/ByEmployeeResource/Pages/ViewByEmployee.php)
- [plugins/webkul/time-off/src/Filament/Pages/ByType.php](plugins/webkul/time-off/src/Filament/Pages/ByType.php)
- [plugins/webkul/time-off/src/Filament/Pages/Overview.php](plugins/webkul/time-off/src/Filament/Pages/Overview.php)
- [plugins/webkul/time-off/src/Filament/Widgets/CalendarWidget.php](plugins/webkul/time-off/src/Filament/Widgets/CalendarWidget.php)
- [plugins/webkul/time-off/src/Filament/Widgets/LeaveTypeWidget.php](plugins/webkul/time-off/src/Filament/Widgets/LeaveTypeWidget.php)
- [plugins/webkul/time-off/src/Filament/Widgets/MyTimeOffWidget.php](plugins/webkul/time-off/src/Filament/Widgets/MyTimeOffWidget.php)
- [plugins/webkul/time-off/src/Filament/Widgets/OverviewCalendarWidget.php](plugins/webkul/time-off/src/Filament/Widgets/OverviewCalendarWidget.php)
- [plugins/webkul/time-off/src/Traits/LeaveAccrualPlan.php](plugins/webkul/time-off/src/Traits/LeaveAccrualPlan.php)
- [plugins/webkul/time-off/src/Traits/TimeOffHelper.php](plugins/webkul/time-off/src/Traits/TimeOffHelper.php)
- [plugins/webkul/timesheets/src/Filament/Resources/TimesheetResource.php](plugins/webkul/timesheets/src/Filament/Resources/TimesheetResource.php)
- [plugins/webkul/timesheets/src/Models/Timesheet.php](plugins/webkul/timesheets/src/Models/Timesheet.php)
- [plugins/webkul/timesheets/src/Policies/TimesheetPolicy.php](plugins/webkul/timesheets/src/Policies/TimesheetPolicy.php)

</details>



## Purpose and Scope

This document describes the time-off (leave) management subsystem within the HR module (`plugins/webkul/time-off`). It covers the creation, validation, visualization, and approval of employee time-off requests, including vacation, sick leave, and other leave types (`Leave` model). The system provides calendar-based Filament widgets (`CalendarWidget` and `OverviewCalendarWidget`) using FullCalendar, automatic business day calculations excluding weekends (`TimeOffHelper`), overlap validation, leave balance tracking against allocations (`LeaveAllocation`), accrual plans, public holidays, and balance checking.

For information about the approval workflow and state transitions, see [Leave Approval Workflow](#10.2). For employee management and organizational structure, see page 10.

**Sources:** [plugins/webkul/time-off/src/Filament/Widgets/CalendarWidget.php:1-135](), [plugins/webkul/time-off/src/Filament/Clusters/Management/Resources/TimeOffResource.php:1-83](), [plugins/webkul/time-off/src/Traits/TimeOffHelper.php:1-144]()

---

## Core Components

### Leave Model and HolidayStatus

The `Leave` model represents an individual time-off request managed by resources such as `TimeOffResource` and `MyTimeOffResource`. The `HolidayStatus` (or `LeaveType`) model defines leave categories, configuration options such as whether allocation is required (`requires_allocation`), whether supporting documents are required, and dashboard visibility (`show_on_dashboard`).

**Sources:** [plugins/webkul/time-off/src/Traits/TimeOffHelper.php:24-26](), [plugins/webkul/time-off/src/Filament/Widgets/MyTimeOffWidget.php:14-16]()

---

### Resource Structure: Manager vs Employee Views

The system provides two parallel resource hierarchies for different user roles: management views via `TimeOffResource` under the `Management` cluster, and personal employee views via `MyTimeOffResource` under the `MyTime` cluster.

```mermaid
graph TB
    subgraph "Management Cluster"
        TimeOffResource["TimeOffResource<br/>plugins/webkul/time-off/src/Filament/Clusters/Management/Resources/TimeOffResource.php"]
        ListTimeOff["ListTimeOff"]
        CreateTimeOff["CreateTimeOff"]
        EditTimeOff["EditTimeOff"]
        ViewTimeOff["ViewTimeOff"]
    end
    
    subgraph "MyTime Cluster"
        MyTimeOffResource["MyTimeOffResource<br/>plugins/webkul/time-off/src/Filament/Clusters/MyTime/Resources/MyTimeOffResource.php"]
        ListMyTimeOffs["ListMyTimeOffs"]
        CreateMyTimeOff["CreateMyTimeOff<br/>plugins/webkul/time-off/src/Filament/Clusters/MyTime/Resources/MyTimeOffResource/Pages/CreateMyTimeOff.php"]
        EditMyTimeOff["EditMyTimeOff"]
        ViewMyTimeOff["ViewMyTimeOff"]
    end
    
    subgraph "Shared Infrastructure"
        TimeOffHelper["TimeOffHelper<br/>plugins/webkul/time-off/src/Traits/TimeOffHelper.php"]
        Leave["Leave Model<br/>plugins/webkul/time-off/src/Models/Leave.php"]
    end
    
    TimeOffResource --> ListTimeOff
    TimeOffResource --> CreateTimeOff
    TimeOffResource --> EditTimeOff
    TimeOffResource --> ViewTimeOff
    
    MyTimeOffResource --> ListMyTimeOffs
    MyTimeOffResource --> CreateMyTimeOff
    MyTimeOffResource --> EditMyTimeOff
    MyTimeOffResource --> ViewMyTimeOff
    
    TimeOffResource -.-> TimeOffHelper
    MyTimeOffResource -.-> TimeOffHelper
    TimeOffHelper -.-> Leave
```

**Sources:** [plugins/webkul/time-off/src/Filament/Clusters/Management/Resources/TimeOffResource.php:22-83](), [plugins/webkul/time-off/src/Filament/Clusters/MyTime/Resources/MyTimeOffResource.php:20-61](), [plugins/webkul/time-off/src/Traits/TimeOffHelper.php:28-45](), [plugins/webkul/time-off/src/Filament/Clusters/MyTime/Resources/MyTimeOffResource/Pages/CreateMyTimeOff.php:10-37]()

---

## Calendar Widgets for Visualization

### CalendarWidget - Individual Employee View

The `CalendarWidget` extends `FullCalendarWidget` to provide an interactive calendar interface for viewing, creating, and modifying leave entries.

```mermaid
graph LR
    subgraph "Widget Layer"
        CalendarWidget["CalendarWidget<br/>plugins/webkul/time-off/src/Filament/Widgets/CalendarWidget.php"]
        OverviewCalendarWidget["OverviewCalendarWidget<br/>plugins/webkul/time-off/src/Filament/Widgets/OverviewCalendarWidget.php"]
        MyTimeOffWidget["MyTimeOffWidget<br/>plugins/webkul/time-off/src/Filament/Widgets/MyTimeOffWidget.php"]
    end
    
    subgraph "Base Classes & Traits"
        FullCalendarWidget["FullCalendarWidget<br/>Webkul\\FullCalendar"]
        TimeOffHelper["TimeOffHelper Trait"]
    end
    
    CalendarWidget --> FullCalendarWidget
    CalendarWidget --> TimeOffHelper
    OverviewCalendarWidget --> FullCalendarWidget
    OverviewCalendarWidget --> TimeOffHelper
    MyTimeOffWidget --> Leave["Leave & LeaveAllocation Models"]
```

The widget configures FullCalendar options via `config()`, defining initial views (`dayGridMonth`), header toolbars, business hours (`09:00` to `17:00` for days 1-5), and custom CSS class mappings for event states and half-day markers [plugins/webkul/time-off/src/Filament/Widgets/CalendarWidget.php:66-134](). Modal actions handle editing and validation securely via `TimeOffHelper` [plugins/webkul/time-off/src/Filament/Widgets/CalendarWidget.php:137-177]().

**Sources:** [plugins/webkul/time-off/src/Filament/Widgets/CalendarWidget.php:31-177](), [plugins/webkul/time-off/src/Filament/Widgets/OverviewCalendarWidget.php:23-91]()

---

### MyTimeOffWidget - Leave Balance Dashboard

The `MyTimeOffWidget` extends `DashboardStatsWidget` to render statistics and trend charts for active leave allocations and pending requests per employee [plugins/webkul/time-off/src/Filament/Widgets/MyTimeOffWidget.php:18-75]().

It queries leave types requiring allocation (`requires_allocation`), computes available balances by subtracting taken leaves from approved allocations (`calculateAvailableDays`), and summarizes pending confirmation requests (`calculatePendingRequests`) [plugins/webkul/time-off/src/Filament/Widgets/MyTimeOffWidget.php:46-143]().

**Sources:** [plugins/webkul/time-off/src/Filament/Widgets/MyTimeOffWidget.php:18-144]()

---

## Time-Off Request Form Schema & Allocations

The form schema and validation rules are centralized in the `TimeOffHelper` trait. This trait provides `getFormSchema()` which builds form components for employees and managers, including employee and department selectors, leave type (`holiday_status_id`) filtered by company context, date pickers, half-day toggles, and live duration computations [plugins/webkul/time-off/src/Traits/TimeOffHelper.php:47-144]().

**Sources:** [plugins/webkul/time-off/src/Traits/TimeOffHelper.php:28-144]()

---

## Balance Checking and Accrual Plans

When creating or editing time-off requests, `mutateTimeOffData()` executes a strict validation and calculation pipeline [plugins/webkul/time-off/src/Traits/TimeOffHelper.php:30-45]():
1. Updates employee and company data (`updateEmployeeAndCompanyData`).
2. Calculates business days and duration numbers (`calculateBusinessDaysAndNumbers`).
3. Validates against overlapping leave requests (`handleLeaveOverlap`).
4. Validates leave allocations against available balances (`handleLeaveAllocation`) when required by the leave type.
5. Sets the initial state to `State::CONFIRM` [plugins/webkul/time-off/src/Traits/TimeOffHelper.php:40]().

**Sources:** [plugins/webkul/time-off/src/Traits/TimeOffHelper.php:30-45]()

---

## Summary of Key Files

| File Path | Purpose |
|-----------|---------|
| [plugins/webkul/time-off/src/Filament/Widgets/CalendarWidget.php]() | Employee FullCalendar widget for time-off requests |
| [plugins/webkul/time-off/src/Filament/Widgets/OverviewCalendarWidget.php]() | Manager multi-month overview calendar widget |
| [plugins/webkul/time-off/src/Filament/Widgets/MyTimeOffWidget.php]() | Dashboard stats widget showing leave balances and trends |
| [plugins/webkul/time-off/src/Traits/TimeOffHelper.php]() | Shared business logic for form schemas, duration, and validations |
| [plugins/webkul/time-off/src/Filament/Clusters/Management/Resources/TimeOffResource.php]() | Management resource for all employee time-off records |
| [plugins/webkul/time-off/src/Filament/Clusters/MyTime/Resources/MyTimeOffResource.php]() | Personal employee resource for time-off management |
| [plugins/webkul/time-off/src/Filament/Clusters/Configurations/Resources/LeaveTypeResource.php]() | Leave type (HolidayStatus) configuration resource |

**Sources:** [plugins/webkul/time-off/src/Filament/Widgets/CalendarWidget.php:1-135](), [plugins/webkul/time-off/src/Filament/Widgets/OverviewCalendarWidget.php:1-91](), [plugins/webkul/time-off/src/Filament/Widgets/MyTimeOffWidget.php:1-144](), [plugins/webkul/time-off/src/Traits/TimeOffHelper.php:1-144](), [plugins/webkul/time-off/src/Filament/Clusters/Management/Resources/TimeOffResource.php:1-83](), [plugins/webkul/time-off/src/Filament/Clusters/MyTime/Resources/MyTimeOffResource.php:1-75](), [plugins/webkul/time-off/src/Filament/Clusters/Configurations/Resources/LeaveTypeResource.php:1-58]()

---

# Page: Leave Approval Workflow

# Leave Approval Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/partners/src/Filament/Resources/BankResource.php](plugins/webkul/partners/src/Filament/Resources/BankResource.php)
- [plugins/webkul/partners/src/Policies/BankAccountPolicy.php](plugins/webkul/partners/src/Policies/BankAccountPolicy.php)
- [plugins/webkul/partners/src/Policies/BankPolicy.php](plugins/webkul/partners/src/Policies/BankPolicy.php)
- [plugins/webkul/partners/src/Policies/IndustryPolicy.php](plugins/webkul/partners/src/Policies/IndustryPolicy.php)
- [plugins/webkul/partners/src/Policies/TagPolicy.php](plugins/webkul/partners/src/Policies/TagPolicy.php)
- [plugins/webkul/partners/src/Policies/TitlePolicy.php](plugins/webkul/partners/src/Policies/TitlePolicy.php)
- [plugins/webkul/time-off/database/seeders/DatabaseSeeder.php](plugins/webkul/time-off/database/seeders/DatabaseSeeder.php)
- [plugins/webkul/time-off/resources/lang/ar/filament/widgets/calendar-widget.php](plugins/webkul/time-off/resources/lang/ar/filament/widgets/calendar-widget.php)
- [plugins/webkul/time-off/resources/lang/en/filament/clusters/management/resources/time-off.php](plugins/webkul/time-off/resources/lang/en/filament/clusters/management/resources/time-off.php)
- [plugins/webkul/time-off/resources/lang/en/filament/clusters/my-time/resources/my-allocation/pages/create-allocation.php](plugins/webkul/time-off/resources/lang/en/filament/clusters/my-time/resources/my-allocation/pages/create-allocation.php)
- [plugins/webkul/time-off/resources/lang/en/filament/clusters/my-time/resources/my-time-off/pages/create-time-off.php](plugins/webkul/time-off/resources/lang/en/filament/clusters/my-time/resources/my-time-off/pages/create-time-off.php)
- [plugins/webkul/time-off/resources/lang/en/filament/clusters/my-time/resources/my-time-off/pages/edit-time-off.php](plugins/webkul/time-off/resources/lang/en/filament/clusters/my-time/resources/my-time-off/pages/edit-time-off.php)
- [plugins/webkul/time-off/resources/lang/en/filament/widgets/calendar-widget.php](plugins/webkul/time-off/resources/lang/en/filament/widgets/calendar-widget.php)
- [plugins/webkul/time-off/resources/lang/en/filament/widgets/overview-calendar-widget.php](plugins/webkul/time-off/resources/lang/en/filament/widgets/overview-calendar-widget.php)
- [plugins/webkul/time-off/resources/lang/es/filament/widgets/calendar-widget.php](plugins/webkul/time-off/resources/lang/es/filament/widgets/calendar-widget.php)
- [plugins/webkul/time-off/resources/lang/fr/filament/widgets/calendar-widget.php](plugins/webkul/time-off/resources/lang/fr/filament/widgets/calendar-widget.php)
- [plugins/webkul/time-off/resources/lang/pt_BR/filament/widgets/calendar-widget.php](plugins/webkul/time-off/resources/lang/pt_BR/filament/widgets/calendar-widget.php)
- [plugins/webkul/time-off/src/Filament/Clusters/Management/Resources/AllocationResource/Schemas/AllocationForm.php](plugins/webkul/time-off/src/Filament/Clusters/Management/Resources/AllocationResource/Schemas/AllocationForm.php)
- [plugins/webkul/time-off/src/Filament/Clusters/Management/Resources/TimeOffResource.php](plugins/webkul/time-off/src/Filament/Clusters/Management/Resources/TimeOffResource.php)
- [plugins/webkul/time-off/src/Filament/Clusters/Management/Resources/TimeOffResource/Pages/CreateTimeOff.php](plugins/webkul/time-off/src/Filament/Clusters/Management/Resources/TimeOffResource/Pages/CreateTimeOff.php)
- [plugins/webkul/time-off/src/Filament/Clusters/Management/Resources/TimeOffResource/Pages/EditTimeOff.php](plugins/webkul/time-off/src/Filament/Clusters/Management/Resources/TimeOffResource/Pages/EditTimeOff.php)
- [plugins/webkul/time-off/src/Filament/Clusters/MyTime/Resources/MyAllocationResource/Pages/CreateMyAllocation.php](plugins/webkul/time-off/src/Filament/Clusters/MyTime/Resources/MyAllocationResource/Pages/CreateMyAllocation.php)
- [plugins/webkul/time-off/src/Filament/Clusters/MyTime/Resources/MyAllocationResource/Schemas/MyAllocationForm.php](plugins/webkul/time-off/src/Filament/Clusters/MyTime/Resources/MyAllocationResource/Schemas/MyAllocationForm.php)
- [plugins/webkul/time-off/src/Filament/Clusters/MyTime/Resources/MyTimeOffResource.php](plugins/webkul/time-off/src/Filament/Clusters/MyTime/Resources/MyTimeOffResource.php)
- [plugins/webkul/time-off/src/Filament/Clusters/MyTime/Resources/MyTimeOffResource/Pages/CreateMyTimeOff.php](plugins/webkul/time-off/src/Filament/Clusters/MyTime/Resources/MyTimeOffResource/Pages/CreateMyTimeOff.php)
- [plugins/webkul/time-off/src/Filament/Clusters/MyTime/Resources/MyTimeOffResource/Pages/EditMyTimeOff.php](plugins/webkul/time-off/src/Filament/Clusters/MyTime/Resources/MyTimeOffResource/Pages/EditMyTimeOff.php)
- [plugins/webkul/time-off/src/Filament/Clusters/Reporting/Resources/ByEmployeeResource.php](plugins/webkul/time-off/src/Filament/Clusters/Reporting/Resources/ByEmployeeResource.php)
- [plugins/webkul/time-off/src/Filament/Clusters/Reporting/Resources/ByEmployeeResource/Pages/CreateByEmployee.php](plugins/webkul/time-off/src/Filament/Clusters/Reporting/Resources/ByEmployeeResource/Pages/CreateByEmployee.php)
- [plugins/webkul/time-off/src/Filament/Clusters/Reporting/Resources/ByEmployeeResource/Pages/EditByEmployee.php](plugins/webkul/time-off/src/Filament/Clusters/Reporting/Resources/ByEmployeeResource/Pages/EditByEmployee.php)
- [plugins/webkul/time-off/src/Filament/Clusters/Reporting/Resources/ByEmployeeResource/Pages/ListByEmployees.php](plugins/webkul/time-off/src/Filament/Clusters/Reporting/Resources/ByEmployeeResource/Pages/ListByEmployees.php)
- [plugins/webkul/time-off/src/Filament/Clusters/Reporting/Resources/ByEmployeeResource/Pages/ViewByEmployee.php](plugins/webkul/time-off/src/Filament/Clusters/Reporting/Resources/ByEmployeeResource/Pages/ViewByEmployee.php)
- [plugins/webkul/time-off/src/Filament/Pages/ByType.php](plugins/webkul/time-off/src/Filament/Pages/ByType.php)
- [plugins/webkul/time-off/src/Filament/Pages/Overview.php](plugins/webkul/time-off/src/Filament/Pages/Overview.php)
- [plugins/webkul/time-off/src/Filament/Widgets/CalendarWidget.php](plugins/webkul/time-off/src/Filament/Widgets/CalendarWidget.php)
- [plugins/webkul/time-off/src/Filament/Widgets/LeaveTypeWidget.php](plugins/webkul/time-off/src/Filament/Widgets/LeaveTypeWidget.php)
- [plugins/webkul/time-off/src/Filament/Widgets/MyTimeOffWidget.php](plugins/webkul/time-off/src/Filament/Widgets/MyTimeOffWidget.php)
- [plugins/webkul/time-off/src/Filament/Widgets/OverviewCalendarWidget.php](plugins/webkul/time-off/src/Filament/Widgets/OverviewCalendarWidget.php)
- [plugins/webkul/time-off/src/Traits/TimeOffHelper.php](plugins/webkul/time-off/src/Traits/TimeOffHelper.php)

</details>



## Purpose and Scope

This document describes the approval workflow system for time-off (leave) requests in AureusERP. It covers the state machine governing leave request transitions, managerial approval actions, validation rules enforced during submission and approval, resource access control across manager and employee interfaces, and reporting by employee and leave type.

For information about creating and managing time-off requests, see [Time-Off Management](#10.1). For details on employee records and organizational structure, see [User Management](#9.1).

---

## Overview

The leave approval workflow implements a multi-stage approval process using a state machine with terminal states defined by the `State` enum [plugins/webkul/time-off/src/Enums/State.php](). Leave requests are created in the `CONFIRM` state and progress through validation stages until reaching `VALIDATE_TWO` (approved) or `REFUSE` (rejected). The workflow enforces allocation balance checks, overlap detection, and state-based access control to prevent unauthorized modifications.

**Sources**: [plugins/webkul/time-off/src/Filament/Clusters/Management/Resources/TimeOffResource.php:1-83](), [plugins/webkul/time-off/src/Traits/TimeOffHelper.php:1-465]()

---

## State Machine

The `State` enum defines the lifecycle of a leave request. All new requests are created with `State::CONFIRM` and transition through validation stages based on managerial actions.

```mermaid
stateDiagram-v2
    [*] --> CONFIRM: "Leave::create() via TimeOffHelper::mutateTimeOffData()"
    CONFIRM --> VALIDATE_ONE: "approve action (first approval)"
    CONFIRM --> VALIDATE_TWO: "approve action (single-stage)"
    CONFIRM --> REFUSE: "refuse action"
    VALIDATE_ONE --> VALIDATE_TWO: "approve action (second approval)"
    VALIDATE_ONE --> REFUSE: "refuse action"
    VALIDATE_TWO --> [*]: "Fully approved"
    REFUSE --> [*]: "Rejected"
    
    note right of CONFIRM
        Initial state set in
        TimeOffHelper::mutateTimeOffData()
        Line 40
    end note
    
    note right of VALIDATE_TWO
        Final approved state
        Cannot be edited by employee
    end note
```

### State Definitions

| State | Value | Label | Description | Color (Filament) |
|-------|-------|-------|-------------|------------------|
| `CONFIRM` | `confirm` | "To Approve" | Initial state for new leave requests | `warning` |
| `VALIDATE_ONE` | `validate_one` | "First Approval" | Intermediate approval stage | `info` |
| `VALIDATE_TWO` | `validate_two` | "Approved" | Final approved state | `success` |
| `REFUSE` | `refuse` | "Refused" | Rejected request | `danger` |

**Sources**: [plugins/webkul/time-off/src/Filament/Widgets/CalendarWidget.php:25-30](), [plugins/webkul/time-off/src/Traits/TimeOffHelper.php:40-44]()

---

## Approval Actions

### Manager Approval Interface

The `TimeOffResource` provides managerial approval actions as record actions in the table view (`TimeOffsTable`). The approve action transitions the state forward, while the refuse action sets the state to `REFUSE`.

```mermaid
graph TB
    subgraph "Code Entity Space"
        TimeOffsTable["TimeOffsTable::configure()"]
        ApproveAction["Action::make('approve')"]
        RefuseAction["Action::make('refuse')"]
        LeaveModel["Leave Model"]
    end
    
    subgraph "State Logic"
        CheckState{"record->state === VALIDATE_ONE?"}
        SetValidateTwo1["update(['state' => VALIDATE_TWO])"]
        SetValidateTwo2["update(['state' => VALIDATE_TWO])"]
        SetRefuse["update(['state' => REFUSE])"]
    end
    
    TimeOffsTable --> ApproveAction
    TimeOffsTable --> RefuseAction
    
    ApproveAction --> CheckState
    CheckState -->|"Yes"| SetValidateTwo1
    CheckState -->|"No"| SetValidateTwo2
    SetValidateTwo1 --> LeaveModel
    SetValidateTwo2 --> LeaveModel
    
    RefuseAction --> SetRefuse
    SetRefuse --> LeaveModel
    
    style ApproveAction fill:#d4edda
    style RefuseAction fill:#f8d7da
    style CheckState fill:#fff3cd
```

#### Approve Action Implementation

The approve action implements conditional state transitions:
- **If current state is `VALIDATE_ONE`**: Transitions to `VALIDATE_TWO` (second approval).
- **Otherwise**: Transitions directly to `VALIDATE_TWO` (single-stage approval).
- **Hidden when**: `record->state === State::VALIDATE_TWO->value`.
- **Label**: Dynamic based on current state ("Validate" for `VALIDATE_ONE`, "Approve" otherwise).

The action sends a success notification upon completion and updates the record immediately.

#### Refuse Action Implementation

The refuse action sets the state to `REFUSE`:
- **Visibility**: Hidden when `record->state === State::REFUSE->value`.
- **Action**: Updates `state` field to `State::REFUSE->value`.
- **Notification**: Sends success notification confirming refusal.

**Sources**: [plugins/webkul/time-off/src/Filament/Clusters/Management/Resources/TimeOffResource.php:1-83]()

---

## Resource Access Control

The system provides two separate Filament resources with different access models: `TimeOffResource` for managers and `MyTimeOffResource` for employees.

```mermaid
graph TB
    subgraph "Manager Interface"
        TimeOffResource["TimeOffResource"]
        ManagementCluster["Management::class cluster"]
        AllLeaves["Query: all Leave records across company"]
        ApprovalActions["Approval actions visible"]
    end
    
    subgraph "Employee Interface"
        MyTimeOffResource["MyTimeOffResource"]
        MyTimeCluster["MyTime::class cluster"]
        MyLeaves["Query: user's Leave records"]
        NoApprovalActions["No approval actions"]
        ConditionalEdit["isEditableState() check"]
    end
    
    subgraph "isEditableState() Method (MyTimeOffResource.php:62-69)"
        StateCheck{"state in [REFUSE, VALIDATE_ONE, VALIDATE_TWO]?"}
        ReturnFalse["return false (locked)"]
        ReturnTrue["return true (editable)"]
    end
    
    TimeOffResource --> ManagementCluster
    TimeOffResource --> AllLeaves
    TimeOffResource --> ApprovalActions
    
    MyTimeOffResource --> MyTimeCluster
    MyTimeOffResource --> MyLeaves
    MyTimeOffResource --> NoApprovalActions
    MyTimeOffResource --> ConditionalEdit
    
    ConditionalEdit --> StateCheck
    StateCheck -->|"Yes"| ReturnFalse
    StateCheck -->|"No"| ReturnTrue
    
    style TimeOffResource fill:#e1f5ff
    style MyTimeOffResource fill:#fff4e1
    style StateCheck fill:#ffe1e1
```

### TimeOffResource (Manager Interface)

The `TimeOffResource` [plugins/webkul/time-off/src/Filament/Clusters/Management/Resources/TimeOffResource.php:22-83]() provides full management capabilities:
- **Cluster**: `Management::class` (navigation group for managers)
- **Query Scope**: All leave records across all employees
- **Actions Available**: Approve, Refuse, View, Edit, Delete
- **Form Access**: Visible employee selection field (`$isVisible = true`)

### MyTimeOffResource (Employee Interface)

The `MyTimeOffResource` [plugins/webkul/time-off/src/Filament/Clusters/MyTime/Resources/MyTimeOffResource.php:20-75]() provides employee self-service:
- **Cluster**: `MyTime::class` (navigation group for employees)
- **Query Scope**: Filtered to current user's leave records
- **Actions Available**: View, Edit, Delete (no approval actions)
- **Form Access**: Hidden employee selection field (`$isVisible = false`)
- **Editability**: Controlled by `isEditableState()` [plugins/webkul/time-off/src/Filament/Clusters/MyTime/Resources/MyTimeOffResource.php:62-69]

```php
public static function isEditableState(?Leave $record): bool
{
    return ! in_array($record?->state, [
        State::REFUSE,
        State::VALIDATE_ONE,
        State::VALIDATE_TWO,
    ]);
}
```

This ensures employees can only edit requests in `CONFIRM` state (pending first approval).

**Sources**: [plugins/webkul/time-off/src/Filament/Clusters/Management/Resources/TimeOffResource.php:22-83](), [plugins/webkul/time-off/src/Filament/Clusters/MyTime/Resources/MyTimeOffResource.php:20-75]()

---

## Validation Rules

The `TimeOffHelper` trait [plugins/webkul/time-off/src/Traits/TimeOffHelper.php:28-465]() implements validation rules enforced during leave request creation and modification. Validation occurs in the `mutateTimeOffData()` method called by both creation and edit pages.

```mermaid
graph TD
    subgraph "Code Entity Space: TimeOffHelper"
        Start["mutateTimeOffData(array $data, ?int $excludeRecordId, ?Action $action)"]
        UpdateEmployee["updateEmployeeAndCompanyData(array &$data)"]
        CalcBusinessDays["calculateBusinessDaysAndNumbers(array &$data)"]
        CheckOverlap["handleLeaveOverlap(array $data, ?int $excludeRecordId, ?Action $action)"]
        CheckAllocation["handleLeaveAllocation(array $data, ?Action $action)"]
        AssignState["$data['state'] = State::CONFIRM->value"]
    end
    
    Start --> UpdateEmployee
    UpdateEmployee --> CalcBusinessDays
    CalcBusinessDays --> CheckOverlap
    CheckOverlap --> CheckAllocation
    CheckAllocation --> AssignState
    AssignState --> ReturnData["return $data"]
    
    style Start fill:#e1f5ff
    style ReturnData fill:#d4edda
```

### Overlap Validation

The `handleLeaveOverlap()` method prevents double-booking:
1. **Employee Lookup**: Retrieves `Employee` record from `data['employee_id']`.
2. **Overlap Check**: Calls overlap detection queries checking date ranges.
3. **Exclusion**: Excludes the current record during edits via `$excludeRecordId`.
4. **Halt Action**: Sends a danger notification and halts form submission if an overlap is detected.

### Allocation Balance Validation

The `handleLeaveAllocation()` method enforces leave balance limits:
1. **Leave Type Check**: Retrieves `LeaveType` to check `requires_allocation`.
2. **Calculate Allocated Days**: Sums `LeaveAllocation.number_of_days` for the employee and leave type where state is `VALIDATE_TWO`.
3. **Calculate Taken Days**: Sums `Leave.number_of_days` for the employee and leave type excluding `REFUSE`.
4. **Balance Validation**: Computes available balance (`totalAllocated - totalTaken`) and halts if `requestedDays > availableBalance`.

**Sources**: [plugins/webkul/time-off/src/Traits/TimeOffHelper.php:28-465]()

---

## Reporting by Employee and Type

AureusERP provides dedicated reporting clusters and pages to analyze leave distribution and trends across employees and leave types.

```mermaid
graph LR
    subgraph "Reporting Cluster"
        ReportingRoot["Reporting::class"]
        ByEmployeeRes["ByEmployeeResource"]
        ByTypePage["ByType Page"]
    end
    
    subgraph "Resource Implementation"
        ByEmployeeTable["BaseByEmployeeResource::table()"]
        DefaultGroup["defaultGroup('employee.name')"]
    end
    
    ReportingRoot --> ByEmployeeRes
    ReportingRoot --> ByTypePage
    ByEmployeeRes --> ByEmployeeTable
    ByEmployeeTable --> DefaultGroup
    
    style ReportingRoot fill:#e1f5ff
    style ByEmployeeRes fill:#fff4e1
```

### ByEmployeeResource

The `ByEmployeeResource` [plugins/webkul/time-off/src/Filament/Clusters/Reporting/Resources/ByEmployeeResource.php:15-48]() extends the base `TimeOffResource` under the `Reporting::class` cluster:
- **Model**: `Leave::class` [plugins/webkul/time-off/src/Filament/Clusters/Reporting/Resources/ByEmployeeResource.php:17]
- **Cluster**: `Reporting::class` [plugins/webkul/time-off/src/Filament/Clusters/Reporting/Resources/ByEmployeeResource.php:21]
- **Table Grouping**: Automatically groups leave records by employee name via `defaultGroup('employee.name')` [plugins/webkul/time-off/src/Filament/Clusters/Reporting/Resources/ByEmployeeResource.php:33-37]

### ByType Page

The `ByType` reporting page [plugins/webkul/time-off/src/Filament/Pages/ByType.php]() provides aggregated breakdowns of time-off requests categorized by `LeaveType` (holiday status), enabling management to review resource allocation and departmental absence volumes.

**Sources**: [plugins/webkul/time-off/src/Filament/Clusters/Reporting/Resources/ByEmployeeResource.php:1-48](), [plugins/webkul/time-off/src/Filament/Pages/ByType.php]()

---

## Summary

The leave approval workflow integrates a four-state machine (`CONFIRM`, `VALIDATE_ONE`, `VALIDATE_TWO`, `REFUSE`) managed through `TimeOffResource` and `MyTimeOffResource`. Validation rules implemented in `TimeOffHelper` enforce strict overlap detection and allocation balance checks before record persistence. Management and reporting clusters (`Management`, `MyTime`, and `Reporting`) provide tailored views, including employee-grouped tables via `ByEmployeeResource` and type-based reporting via the `ByType` page.

---

# Page: Employees and Organization Configuration

# Employees and Organization Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/employees/resources/lang/ar/filament/resources/employee.php](plugins/webkul/employees/resources/lang/ar/filament/resources/employee.php)
- [plugins/webkul/employees/resources/lang/en/filament/resources/employee.php](plugins/webkul/employees/resources/lang/en/filament/resources/employee.php)
- [plugins/webkul/employees/resources/lang/es/filament/resources/employee.php](plugins/webkul/employees/resources/lang/es/filament/resources/employee.php)
- [plugins/webkul/employees/resources/lang/fr/filament/resources/employee.php](plugins/webkul/employees/resources/lang/fr/filament/resources/employee.php)
- [plugins/webkul/employees/resources/lang/pt_BR/filament/resources/employee.php](plugins/webkul/employees/resources/lang/pt_BR/filament/resources/employee.php)
- [plugins/webkul/employees/src/Filament/Clusters/Configurations/Resources/ActivityPlanResource.php](plugins/webkul/employees/src/Filament/Clusters/Configurations/Resources/ActivityPlanResource.php)
- [plugins/webkul/employees/src/Filament/Clusters/Configurations/Resources/ActivityPlanResource/Pages/EditActivityPlan.php](plugins/webkul/employees/src/Filament/Clusters/Configurations/Resources/ActivityPlanResource/Pages/EditActivityPlan.php)
- [plugins/webkul/employees/src/Filament/Clusters/Configurations/Resources/ActivityPlanResource/Pages/ViewActivityPlan.php](plugins/webkul/employees/src/Filament/Clusters/Configurations/Resources/ActivityPlanResource/Pages/ViewActivityPlan.php)
- [plugins/webkul/employees/src/Filament/Clusters/Configurations/Resources/DepartureReasonResource.php](plugins/webkul/employees/src/Filament/Clusters/Configurations/Resources/DepartureReasonResource.php)
- [plugins/webkul/employees/src/Filament/Clusters/Configurations/Resources/EmploymentTypeResource.php](plugins/webkul/employees/src/Filament/Clusters/Configurations/Resources/EmploymentTypeResource.php)
- [plugins/webkul/employees/src/Filament/Clusters/Configurations/Resources/JobPositionResource.php](plugins/webkul/employees/src/Filament/Clusters/Configurations/Resources/JobPositionResource.php)
- [plugins/webkul/employees/src/Filament/Clusters/Configurations/Resources/JobPositionResource/Pages/EditJobPosition.php](plugins/webkul/employees/src/Filament/Clusters/Configurations/Resources/JobPositionResource/Pages/EditJobPosition.php)
- [plugins/webkul/employees/src/Filament/Clusters/Configurations/Resources/JobPositionResource/Pages/ViewJobPosition.php](plugins/webkul/employees/src/Filament/Clusters/Configurations/Resources/JobPositionResource/Pages/ViewJobPosition.php)
- [plugins/webkul/employees/src/Filament/Clusters/Configurations/Resources/SkillTypeResource.php](plugins/webkul/employees/src/Filament/Clusters/Configurations/Resources/SkillTypeResource.php)
- [plugins/webkul/employees/src/Filament/Clusters/Configurations/Resources/SkillTypeResource/Pages/EditSkillType.php](plugins/webkul/employees/src/Filament/Clusters/Configurations/Resources/SkillTypeResource/Pages/EditSkillType.php)
- [plugins/webkul/employees/src/Filament/Clusters/Configurations/Resources/SkillTypeResource/Pages/ManageSkillLevels.php](plugins/webkul/employees/src/Filament/Clusters/Configurations/Resources/SkillTypeResource/Pages/ManageSkillLevels.php)
- [plugins/webkul/employees/src/Filament/Clusters/Configurations/Resources/SkillTypeResource/Pages/ManageSkills.php](plugins/webkul/employees/src/Filament/Clusters/Configurations/Resources/SkillTypeResource/Pages/ManageSkills.php)
- [plugins/webkul/employees/src/Filament/Clusters/Configurations/Resources/SkillTypeResource/Pages/ViewSkillType.php](plugins/webkul/employees/src/Filament/Clusters/Configurations/Resources/SkillTypeResource/Pages/ViewSkillType.php)
- [plugins/webkul/employees/src/Filament/Clusters/Configurations/Resources/WorkLocationResource.php](plugins/webkul/employees/src/Filament/Clusters/Configurations/Resources/WorkLocationResource.php)
- [plugins/webkul/employees/src/Filament/Clusters/Reportings/Resources/EmployeeSkillResource.php](plugins/webkul/employees/src/Filament/Clusters/Reportings/Resources/EmployeeSkillResource.php)
- [plugins/webkul/employees/src/Filament/Resources/DepartmentResource.php](plugins/webkul/employees/src/Filament/Resources/DepartmentResource.php)
- [plugins/webkul/employees/src/Filament/Resources/EmployeeResource/Tables/EmployeesTable.php](plugins/webkul/employees/src/Filament/Resources/EmployeeResource/Tables/EmployeesTable.php)
- [plugins/webkul/employees/src/Models/ActivityPlan.php](plugins/webkul/employees/src/Models/ActivityPlan.php)
- [plugins/webkul/employees/src/Models/Calendar.php](plugins/webkul/employees/src/Models/Calendar.php)
- [plugins/webkul/employees/src/Models/CalendarAttendance.php](plugins/webkul/employees/src/Models/CalendarAttendance.php)
- [plugins/webkul/employees/src/Models/Department.php](plugins/webkul/employees/src/Models/Department.php)
- [plugins/webkul/employees/src/Models/DepartureReason.php](plugins/webkul/employees/src/Models/DepartureReason.php)
- [plugins/webkul/employees/src/Models/Employee.php](plugins/webkul/employees/src/Models/Employee.php)
- [plugins/webkul/employees/src/Models/EmployeeCategory.php](plugins/webkul/employees/src/Models/EmployeeCategory.php)
- [plugins/webkul/employees/src/Models/EmployeeJobPosition.php](plugins/webkul/employees/src/Models/EmployeeJobPosition.php)
- [plugins/webkul/employees/src/Models/EmployeeSkill.php](plugins/webkul/employees/src/Models/EmployeeSkill.php)
- [plugins/webkul/employees/src/Traits/Resources/Department/DepartmentEmployee.php](plugins/webkul/employees/src/Traits/Resources/Department/DepartmentEmployee.php)
- [plugins/webkul/employees/src/Traits/Resources/Employee/EmployeeSkillRelation.php](plugins/webkul/employees/src/Traits/Resources/Employee/EmployeeSkillRelation.php)
- [plugins/webkul/partners/resources/lang/ar/filament/resources/partner.php](plugins/webkul/partners/resources/lang/ar/filament/resources/partner.php)
- [plugins/webkul/partners/resources/lang/en/filament/resources/partner.php](plugins/webkul/partners/resources/lang/en/filament/resources/partner.php)
- [plugins/webkul/partners/resources/lang/es/filament/resources/partner.php](plugins/webkul/partners/resources/lang/es/filament/resources/partner.php)
- [plugins/webkul/partners/resources/lang/fr/filament/resources/partner.php](plugins/webkul/partners/resources/lang/fr/filament/resources/partner.php)
- [plugins/webkul/partners/resources/lang/pt_BR/filament/resources/partner.php](plugins/webkul/partners/resources/lang/pt_BR/filament/resources/partner.php)
- [plugins/webkul/projects/resources/lang/en/filament/clusters/configurations/resources/project-stage.php](plugins/webkul/projects/resources/lang/en/filament/clusters/configurations/resources/project-stage.php)
- [plugins/webkul/projects/resources/lang/en/filament/clusters/configurations/resources/task-stage.php](plugins/webkul/projects/resources/lang/en/filament/clusters/configurations/resources/task-stage.php)
- [plugins/webkul/projects/src/Filament/Clusters/Configurations/Resources/ProjectStageResource.php](plugins/webkul/projects/src/Filament/Clusters/Configurations/Resources/ProjectStageResource.php)
- [plugins/webkul/projects/src/Filament/Clusters/Configurations/Resources/TaskStageResource.php](plugins/webkul/projects/src/Filament/Clusters/Configurations/Resources/TaskStageResource.php)
- [plugins/webkul/projects/src/Filament/Resources/ProjectResource/Pages/ManageTaskStages.php](plugins/webkul/projects/src/Filament/Resources/ProjectResource/Pages/ManageTaskStages.php)
- [plugins/webkul/recruitments/src/Filament/Clusters/Configurations/Resources/JobPositionResource.php](plugins/webkul/recruitments/src/Filament/Clusters/Configurations/Resources/JobPositionResource.php)
- [plugins/webkul/support/src/Filament/Resources/CalendarResource.php](plugins/webkul/support/src/Filament/Resources/CalendarResource.php)
- [plugins/webkul/support/src/Models/Company.php](plugins/webkul/support/src/Models/Company.php)

</details>



## Purpose and Scope
This document provides full technical details for the employee management and organization configuration subsystem within AureusERP (`plugins/webkul/employees`). It covers the implementation of `EmployeeResource`, employee skills and resume integration, hierarchical departments (`DepartmentResource`), job positions (`JobPositionResource`), employment types, work locations, departure reasons, and configuration-driven workflows such as `ActivityPlanResource`.

---

## 1. Employee Resource and Profile Architecture

The `EmployeeResource` class governs the administrative lifecycle of employee profiles, rendering complex multi-tab layouts for work information, private details, HR settings, and relational skills or resumes. Employees integrate closely with `Partner` entities [plugins/webkul/employees/src/Filament/Resources/EmployeeResource/Tables/EmployeesTable.php:46-50] to share address books, contact channels, and avatar providers.

The interface is driven by `EmployeesTable`, which defines card-based grid layouts, multi-column filters, and custom select filters for skills and resumes [plugins/webkul/employees/src/Filament/Resources/EmployeeResource/Tables/EmployeesTable.php:116-141].

### Skill and Resume Filtering
The table configuration provides built-in query filters that query the underlying relational models:
- `skills`: Filters records based on associated employee skill records (`EmployeeSkill`) via relationship constraints (`plugins/webkul/employees/src/Filament/Resources/EmployeeResource/Tables/EmployeesTable.php:130-135`).
- `resumes`: Filters records linked to specific resume lines (`plugins/webkul/employees/src/Filament/Resources/EmployeeResource/Tables/EmployeesTable.php:136-141`).
- `EmployeeSkillResource` exposes reporting views for aggregated cross-employee skill tracking [plugins/webkul/employees/src/Filament/Clusters/Reportings/Resources/EmployeeSkillResource.php:16-62].

```mermaid
graph TD
    A["EmployeesTable"] --> B["EmployeeResource"]
    B --> C["Employee Model"]
    C --> D["EmployeeSkill Model"]
    C --> E["Resume Model"]
    C --> F["Partner Model"]
    
    sub: "Code Entity Space"
    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style C fill:#fff,stroke:#333,stroke-width:2px
    style D fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
```
*Diagram 1: Employee Data and Resource Mapping*

Sources:
- `plugins/webkul/employees/src/Filament/Resources/EmployeeResource/Tables/EmployeesTable.php` [plugins/webkul/employees/src/Filament/Resources/EmployeeResource/Tables/EmployeesTable.php:40-148]()
- `plugins/webkul/employees/src/Filament/Clusters/Reportings/Resources/EmployeeSkillResource.php` [plugins/webkul/employees/src/Filament/Clusters/Reportings/Resources/EmployeeSkillResource.php:16-62]()

---

## 2. Organizational Units and Departments

Departments are organized hierarchically using the `DepartmentResource` class (`plugins/webkul/employees/src/Filament/Resources/DepartmentResource.php`). It provides custom record sub-navigation, linking direct views, edits, and a dedicated employee management relation manager page (`ManageEmployee`).

### Department Implementation Details
- **Model Association**: Backed by the `Department` Eloquent model [plugins/webkul/employees/src/Filament/Resources/DepartmentResource.php:20-25].
- **Global Search**: Supports searchable attributes including `name`, `manager.name`, and `company.name` [plugins/webkul/employees/src/Filament/Resources/DepartmentResource.php:41-44].
- **Sub-Navigation**: Implements `getRecordSubNavigation` to inject dynamic tab navigation items across department views [plugins/webkul/employees/src/Filament/Resources/DepartmentResource.php:76-83]:
  - `ViewDepartment`
  - `EditDepartment`
  - `ManageEmployee`

```mermaid
graph TD
    "DepartmentResource" -->|"Routes To"| "ViewDepartment"
    "DepartmentResource" -->|"Routes To"| "EditDepartment"
    "DepartmentResource" -->|"Routes To"| "ManageEmployee"
    "DepartmentResource" -->|"Queries"| "Department Model"
    "Department Model" -->|"Belongs To"| "Employee Manager"
    "Department Model" -->|"Belongs To"| "Company Model"

    sub: "Code Entity Space"
    style DepartmentResource fill:#fff,stroke:#333,stroke-width:2px
    style ViewDepartment fill:#fff,stroke:#333,stroke-width:2px
    style EditDepartment fill:#fff,stroke:#333,stroke-width:2px
    style ManageEmployee fill:#fff,stroke:#333,stroke-width:2px
```
*Diagram 2: Department Navigation and Model Relations*

Sources:
- `plugins/webkul/employees/src/Filament/Resources/DepartmentResource.php` [plugins/webkul/employees/src/Filament/Resources/DepartmentResource.php:23-96]()

---

## 3. Job Positions, Employment Types, and Work Locations

Employee metadata configuration centers on modular lookup and reference resources grouped under the configuration cluster.

### Job Position Configuration
`JobPositionResource` manages employee roles via the `EmployeeJobPosition` model (`plugins/webkul/employees/src/Filament/Clusters/Configurations/Resources/JobPositionResource.php`). It is isolated under the `Configurations` cluster (`plugins/webkul/employees/src/Filament/Clusters/Configurations.php`).

```php
// Structure of JobPositionResource model binding
protected static ?string $model = EmployeeJobPosition::class;
protected static ?string $cluster = Configurations::class;
```
*(Reference: [plugins/webkul/employees/src/Filament/Clusters/Configurations/Resources/JobPositionResource.php:18-25]())*

### Supporting Lookup Resources
- **Employment Types**: Configured via `EmploymentTypeResource`, defining part-time, full-time, contractor, or temporary classifications.
- **Work Locations**: Configured via `WorkLocationResource`, mapping physical office locations, remote sites, or hybrid desks to employees.
- **Departure Reasons**: Handled via `DepartureReasonResource`, categorizing termination or resignation causes (e.g., resignation, retirement, termination).

Sources:
- `plugins/webkul/employees/src/Filament/Clusters/Configurations/Resources/JobPositionResource.php` [plugins/webkul/employees/src/Filament/Clusters/Configurations/Resources/JobPositionResource.php:18-65]()

---

## 4. Activity Plans and Template Management

The HR subsystem utilizes structured workflows for onboarding or offboarding employees through `ActivityPlanResource` (`plugins/webkul/employees/src/Filament/Clusters/Configurations/Resources/ActivityPlanResource.php`).

### Activity Plan Architecture
- **Model**: `ActivityPlan` (`plugins/webkul/employees/src/Models/ActivityPlan.php`)
- **Relation Managers**: Integrates `ActivityTemplateRelationManager` to attach specific task templates, deadlines, and responsible user mappings to each plan [plugins/webkul/employees/src/Filament/Clusters/Configurations/Resources/ActivityPlanResource.php:46-51].
- **Pages**: Registers index, view, and edit lifecycle pages [plugins/webkul/employees/src/Filament/Clusters/Configurations/Resources/ActivityPlanResource.php:53-60].

Sources:
- `plugins/webkul/employees/src/Filament/Clusters/Configurations/Resources/ActivityPlanResource.php` [plugins/webkul/employees/src/Filament/Clusters/Configurations/Resources/ActivityPlanResource.php:18-61]()

---

# Page: Recruitment

# Recruitment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [config/database.php](config/database.php)
- [plugins/webkul/accounting/src/Filament/Clusters/Vendors/Resources/VendorResource.php](plugins/webkul/accounting/src/Filament/Clusters/Vendors/Resources/VendorResource.php)
- [plugins/webkul/accounts/src/Filament/Resources/AccountTagResource.php](plugins/webkul/accounts/src/Filament/Resources/AccountTagResource.php)
- [plugins/webkul/accounts/src/Filament/Resources/CustomerResource.php](plugins/webkul/accounts/src/Filament/Resources/CustomerResource.php)
- [plugins/webkul/accounts/src/Filament/Resources/PartnerResource.php](plugins/webkul/accounts/src/Filament/Resources/PartnerResource.php)
- [plugins/webkul/blogs/src/Filament/Admin/Clusters/Configurations/Resources/TagResource.php](plugins/webkul/blogs/src/Filament/Admin/Clusters/Configurations/Resources/TagResource.php)
- [plugins/webkul/contacts/src/Filament/Resources/PartnerResource.php](plugins/webkul/contacts/src/Filament/Resources/PartnerResource.php)
- [plugins/webkul/employees/src/Filament/Clusters/Configurations/Resources/EmployeeCategoryResource.php](plugins/webkul/employees/src/Filament/Clusters/Configurations/Resources/EmployeeCategoryResource.php)
- [plugins/webkul/employees/src/Filament/Resources/EmployeeResource.php](plugins/webkul/employees/src/Filament/Resources/EmployeeResource.php)
- [plugins/webkul/employees/src/Filament/Resources/EmployeeResource/Pages/ViewEmployee.php](plugins/webkul/employees/src/Filament/Resources/EmployeeResource/Pages/ViewEmployee.php)
- [plugins/webkul/inventories/database/migrations/2026_07_21_130000_provision_company_virtual_locations.php](plugins/webkul/inventories/database/migrations/2026_07_21_130000_provision_company_virtual_locations.php)
- [plugins/webkul/inventories/database/seeders/LocationSeeder.php](plugins/webkul/inventories/database/seeders/LocationSeeder.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/RouteResource.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/RouteResource.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/StorageCategoryResource.php](plugins/webkul/inventories/src/Filament/Clusters/Configurations/Resources/StorageCategoryResource.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/PackageResource.php](plugins/webkul/inventories/src/Filament/Clusters/Products/Resources/PackageResource.php)
- [plugins/webkul/inventories/src/Observers/CompanyObserver.php](plugins/webkul/inventories/src/Observers/CompanyObserver.php)
- [plugins/webkul/inventories/src/Services/CompanyLocationProvisioner.php](plugins/webkul/inventories/src/Services/CompanyLocationProvisioner.php)
- [plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/VendorResource.php](plugins/webkul/invoices/src/Filament/Clusters/Vendors/Resources/VendorResource.php)
- [plugins/webkul/partners/src/Filament/Resources/PartnerResource.php](plugins/webkul/partners/src/Filament/Resources/PartnerResource.php)
- [plugins/webkul/partners/src/Filament/Resources/TagResource.php](plugins/webkul/partners/src/Filament/Resources/TagResource.php)
- [plugins/webkul/partners/src/Models/Bank.php](plugins/webkul/partners/src/Models/Bank.php)
- [plugins/webkul/products/database/migrations/2026_04_15_044431_add_columns_in_products_product_suppliers_table.php](plugins/webkul/products/database/migrations/2026_04_15_044431_add_columns_in_products_product_suppliers_table.php)
- [plugins/webkul/products/src/Models/Category.php](plugins/webkul/products/src/Models/Category.php)
- [plugins/webkul/products/src/Models/ProductSupplier.php](plugins/webkul/products/src/Models/ProductSupplier.php)
- [plugins/webkul/projects/resources/lang/en/filament/resources/project.php](plugins/webkul/projects/resources/lang/en/filament/resources/project.php)
- [plugins/webkul/projects/resources/lang/en/filament/resources/task.php](plugins/webkul/projects/resources/lang/en/filament/resources/task.php)
- [plugins/webkul/projects/src/Enums/TaskState.php](plugins/webkul/projects/src/Enums/TaskState.php)
- [plugins/webkul/projects/src/Filament/Clusters/Configurations/Resources/TagResource.php](plugins/webkul/projects/src/Filament/Clusters/Configurations/Resources/TagResource.php)
- [plugins/webkul/projects/src/Filament/Pages/Dashboard.php](plugins/webkul/projects/src/Filament/Pages/Dashboard.php)
- [plugins/webkul/projects/src/Filament/Resources/ProjectResource.php](plugins/webkul/projects/src/Filament/Resources/ProjectResource.php)
- [plugins/webkul/projects/src/Filament/Resources/TaskResource.php](plugins/webkul/projects/src/Filament/Resources/TaskResource.php)
- [plugins/webkul/projects/src/Filament/Widgets/StatsOverviewWidget.php](plugins/webkul/projects/src/Filament/Widgets/StatsOverviewWidget.php)
- [plugins/webkul/projects/src/Filament/Widgets/TaskByStageChart.php](plugins/webkul/projects/src/Filament/Widgets/TaskByStageChart.php)
- [plugins/webkul/projects/src/Filament/Widgets/TaskByStateChart.php](plugins/webkul/projects/src/Filament/Widgets/TaskByStateChart.php)
- [plugins/webkul/projects/src/Filament/Widgets/TopAssigneesWidget.php](plugins/webkul/projects/src/Filament/Widgets/TopAssigneesWidget.php)
- [plugins/webkul/projects/src/Filament/Widgets/TopProjectsWidget.php](plugins/webkul/projects/src/Filament/Widgets/TopProjectsWidget.php)
- [plugins/webkul/projects/src/Models/ActivityPlan.php](plugins/webkul/projects/src/Models/ActivityPlan.php)
- [plugins/webkul/projects/src/Policies/ActivityPlanPolicy.php](plugins/webkul/projects/src/Policies/ActivityPlanPolicy.php)
- [plugins/webkul/purchases/database/migrations/2026_04_15_044345_add_destination_address_id_in_purchases_orders_table.php](plugins/webkul/purchases/database/migrations/2026_04_15_044345_add_destination_address_id_in_purchases_orders_table.php)
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/VendorResource.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/VendorResource.php)
- [plugins/webkul/recruitments/resources/lang/en/filament/clusters/configurations/resources/stage.php](plugins/webkul/recruitments/resources/lang/en/filament/clusters/configurations/resources/stage.php)
- [plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/ApplicantResource.php](plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/ApplicantResource.php)
- [plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/CandidateResource.php](plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/CandidateResource.php)
- [plugins/webkul/recruitments/src/Filament/Clusters/Configurations/Resources/ApplicantCategoryResource.php](plugins/webkul/recruitments/src/Filament/Clusters/Configurations/Resources/ApplicantCategoryResource.php)
- [plugins/webkul/recruitments/src/Filament/Clusters/Configurations/Resources/DegreeResource.php](plugins/webkul/recruitments/src/Filament/Clusters/Configurations/Resources/DegreeResource.php)
- [plugins/webkul/recruitments/src/Filament/Clusters/Configurations/Resources/RefuseReasonResource.php](plugins/webkul/recruitments/src/Filament/Clusters/Configurations/Resources/RefuseReasonResource.php)
- [plugins/webkul/recruitments/src/Filament/Clusters/Configurations/Resources/StageResource.php](plugins/webkul/recruitments/src/Filament/Clusters/Configurations/Resources/StageResource.php)
- [plugins/webkul/recruitments/src/Filament/Pages/Recruitments.php](plugins/webkul/recruitments/src/Filament/Pages/Recruitments.php)
- [plugins/webkul/recruitments/src/Filament/Widgets/ApplicantChartWidget.php](plugins/webkul/recruitments/src/Filament/Widgets/ApplicantChartWidget.php)
- [plugins/webkul/recruitments/src/Filament/Widgets/JobPositionStatsWidget.php](plugins/webkul/recruitments/src/Filament/Widgets/JobPositionStatsWidget.php)
- [plugins/webkul/recruitments/src/Models/Applicant.php](plugins/webkul/recruitments/src/Models/Applicant.php)
- [plugins/webkul/recruitments/src/Models/CandidateSkill.php](plugins/webkul/recruitments/src/Models/CandidateSkill.php)
- [plugins/webkul/sales/resources/lang/en/filament/clusters/configurations/resources/product-category.php](plugins/webkul/sales/resources/lang/en/filament/clusters/configurations/resources/product-category.php)
- [plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ProductCategoryResource.php](plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/ProductCategoryResource.php)
- [plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/TagResource.php](plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/TagResource.php)
- [plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/TeamResource.php](plugins/webkul/sales/src/Filament/Clusters/Configuration/Resources/TeamResource.php)
- [plugins/webkul/sales/src/Models/Category.php](plugins/webkul/sales/src/Models/Category.php)
- [plugins/webkul/sales/src/Models/Product.php](plugins/webkul/sales/src/Models/Product.php)
- [plugins/webkul/sales/src/Models/Tag.php](plugins/webkul/sales/src/Models/Tag.php)
- [plugins/webkul/time-off/src/Filament/Clusters/Configurations/Resources/AccrualPlanResource.php](plugins/webkul/time-off/src/Filament/Clusters/Configurations/Resources/AccrualPlanResource.php)
- [plugins/webkul/website/src/Filament/Admin/Resources/PartnerResource.php](plugins/webkul/website/src/Filament/Admin/Resources/PartnerResource.php)

</details>



The recruitment plugin (`plugins/webkul/recruitments`) manages the end-to-end talent acquisition lifecycle within AureusERP. It integrates candidate sourcing, application tracking across configurable recruitment stages, job position management, configuration parameters (degrees, refuse reasons, applicant categories), and dashboard analytics widgets.

---

## 1. Job Positions and Configuration Entities

The recruitment framework relies on several foundational configuration models and Filament resources situated primarily within configuration clusters. These entities establish the dropdown options, pipeline stages, and classification rules for open positions.

### Configuration Resources
- **StageResource**: Manages recruitment pipeline stages (`plugins/webkul/recruitments/src/Filament/Clusters/Configurations/Resources/StageResource.php`() []), defining sequence orders and pipeline progression rules for applicants.
- **DegreeResource**: Configures educational degrees (`plugins/webkul/recruitments/src/Filament/Clusters/Configurations/Resources/DegreeResource.php`() []) assigned to candidate profiles.
- **RefuseReasonResource**: Maintains standardized codes and reasons for rejecting candidates (`plugins/webkul/recruitments/src/Filament/Clusters/Configurations/Resources/RefuseReasonResource.php`() []).
- **ApplicantCategoryResource**: Handles tagging and categorization for incoming applicant pools (`plugins/webkul/recruitments/src/Filament/Clusters/Configurations/Resources/ApplicantCategoryResource.php`() []).

Sources:
- `plugins/webkul/recruitments/src/Filament/Clusters/Configurations/Resources/StageResource.php`()
- `plugins/webkul/recruitments/src/Filament/Clusters/Configurations/Resources/DegreeResource.php`()
- `plugins/webkul/recruitments/src/Filament/Clusters/Configurations/Resources/RefuseReasonResource.php`()
- `plugins/webkul/recruitments/src/Filament/Clusters/Configurations/Resources/ApplicantCategoryResource.php`()

---

## 2. Candidates and Applicants Management

The recruitment plugin bifurcates individual profiles from active job openings using two core resources: `CandidateResource` and `ApplicantResource`.

### Candidate Records
`CandidateResource` (`plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/CandidateResource.php`() []) maintains master candidate profiles.
- **Model**: `Webkul\Recruitment\Models\Candidate`
- **Key Attributes**: `name`, `email_from`, `phone`, `company.name`, and `degree.name` [plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/CandidateResource.php:46-55]()
- **Global Search**: Enabled across name, email, phone, and related degrees or companies [plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/CandidateResource.php:46-55]().
- **Relation Managers**: Supports candidate skills management via `ManageSkill` page routes [plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/CandidateResource.php:83-100]().

### Applicant Records
`ApplicantResource` (`plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/ApplicantResource.php`() []) tracks specific job applications tied to candidates.
- **Model**: `Webkul\Recruitment\Models\Applicant` [plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/ApplicantResource.php:26-27]()
- **Cluster**: Grouped under `Webkul\Recruitment\Filament\Clusters\Applications` [plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/ApplicantResource.php:30-31]()
- **Global Search Title**: Resolves dynamically to the associated candidate's name (`$record->candidate->name`) [plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/ApplicantResource.php:44-47]().
- **Pages**: Provides List, View, Edit, and Skill Management views [plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/ApplicantResource.php:80-89]().

```mermaid
title "Recruitment Entity Relationship Architecture"
classDiagram
    class Candidate {
        +string name
        +string email_from
        +string phone
        +int degree_id
    }
    class Applicant {
        +int candidate_id
        +int job_position_id
        +int stage_id
    }
    class Stage {
        +string name
        +int sequence
    }
    class Degree {
        +string name
    }
    Candidate --> Degree : "has"
    Candidate "1" --> "*" Applicant : "applies as"
    Applicant --> Stage : "progresses through"
```

Sources:
- `plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/CandidateResource.php`()
- `plugins/webkul/recruitments/src/Filament/Clusters/Applications/Resources/ApplicantResource.php`()

---

## 3. Recruitment Dashboard and Widgets

The recruitment dashboard summarizes key performance indicators, pipeline velocity, and position metrics.

### Dashboard Page
- **Recruitments Page**: Defined at `plugins/webkul/recruitments/src/Filament/Pages/Recruitments.php`() [], serving as the host container for recruitment widgets.

### Analytics Widgets
- **JobPositionStatsWidget**: Aggregates metrics by open position (`plugins/webkul/recruitments/src/Filament/Widgets/JobPositionStatsWidget.php`() []).
- **ApplicantChartWidget**: Renders visual distribution graphs of incoming applicant cohorts (`plugins/webkul/recruitments/src/Filament/Widgets/ApplicantChartWidget.php`() []).

```mermaid
title "Bridge to Code: Recruitment Dashboard & Widgets"
graph TD
    DashboardPage["Recruitments Page<br/>Webkul\Recruitment\Filament\Pages\Recruitments"] --> StatsWidget["JobPositionStatsWidget<br/>Webkul\Recruitment\Filament\Widgets\JobPositionStatsWidget"]
    DashboardPage --> ChartWidget["ApplicantChartWidget<br/>Webkul\Recruitment\Widgets\ApplicantChartWidget"]
    StatsWidget --> DB[(Database Tables)]
    ChartWidget --> DB
```

Sources:
- `plugins/webkul/recruitments/src/Filament/Pages/Recruitments.php`()
- `plugins/webkul/recruitments/src/Filament/Widgets/JobPositionStatsWidget.php`()
- `plugins/webkul/recruitments/src/Filament/Widgets/ApplicantChartWidget.php`()

---

# Page: Manufacturing

# Manufacturing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/manufacturing/database/migrations/2026_03_31_064247_create_manufacturing_orders_table.php](plugins/webkul/manufacturing/database/migrations/2026_03_31_064247_create_manufacturing_orders_table.php)
- [plugins/webkul/manufacturing/resources/lang/ar/filament/clusters/operations/actions/done.php](plugins/webkul/manufacturing/resources/lang/ar/filament/clusters/operations/actions/done.php)
- [plugins/webkul/manufacturing/resources/lang/ar/filament/clusters/operations/resources/manufacturing-order.php](plugins/webkul/manufacturing/resources/lang/ar/filament/clusters/operations/resources/manufacturing-order.php)
- [plugins/webkul/manufacturing/resources/lang/ar/filament/clusters/operations/resources/manufacturing-order/pages/list-manufacturing-orders.php](plugins/webkul/manufacturing/resources/lang/ar/filament/clusters/operations/resources/manufacturing-order/pages/list-manufacturing-orders.php)
- [plugins/webkul/manufacturing/resources/lang/en/filament/clusters/operations/actions/done.php](plugins/webkul/manufacturing/resources/lang/en/filament/clusters/operations/actions/done.php)
- [plugins/webkul/manufacturing/resources/lang/en/filament/clusters/operations/resources/manufacturing-order.php](plugins/webkul/manufacturing/resources/lang/en/filament/clusters/operations/resources/manufacturing-order.php)
- [plugins/webkul/manufacturing/resources/lang/en/filament/clusters/operations/resources/manufacturing-order/pages/list-manufacturing-orders.php](plugins/webkul/manufacturing/resources/lang/en/filament/clusters/operations/resources/manufacturing-order/pages/list-manufacturing-orders.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/CancelAction.php](plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/CancelAction.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/ConfirmAction.php](plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/ConfirmAction.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/DoneAction.php](plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/DoneAction.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/PlanAction.php](plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/PlanAction.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/StartAction.php](plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/StartAction.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/UnplanAction.php](plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/UnplanAction.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource.php](plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource/Pages/CreateManufacturingOrder.php](plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource/Pages/CreateManufacturingOrder.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource/Pages/EditManufacturingOrder.php](plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource/Pages/EditManufacturingOrder.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource/Pages/ListManufacturingOrders.php](plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource/Pages/ListManufacturingOrders.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource/Pages/ViewManufacturingOrder.php](plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource/Pages/ViewManufacturingOrder.php)
- [plugins/webkul/manufacturing/src/ManufacturingManager.php](plugins/webkul/manufacturing/src/ManufacturingManager.php)
- [plugins/webkul/manufacturing/src/Models/Move.php](plugins/webkul/manufacturing/src/Models/Move.php)
- [plugins/webkul/manufacturing/src/Models/Order.php](plugins/webkul/manufacturing/src/Models/Order.php)
- [plugins/webkul/manufacturing/src/Models/WorkOrder.php](plugins/webkul/manufacturing/src/Models/WorkOrder.php)

</details>



### Purpose and Scope

The manufacturing plugin provides comprehensive production management capabilities for AureusERP, orchestrating the end-to-end assembly and fabrication lifecycle. It integrates raw material consumption, component reservations, work center productivity tracking, and multi-step routing with the core inventory and product management subsystems. 

As a parent wiki page, this section delivers a high-level conceptual overview of the manufacturing workflow. For granular technical specifications, implementation details, and workflow parameters, consult the child pages:
- [Manufacturing Orders and Work Orders](#11.1)
- [Bills of Material and Work Centers](#11.2)

---

## Architecture Overview

The manufacturing subsystem revolves around the `ManufacturingManager` facade [plugins/webkul/manufacturing/src/ManufacturingManager.php:11-68] which delegates operations to dedicated services like `OrderWorkflow`, `ProductionRecorder`, and `KitExpander`. Production is tracked via the `Order` model (manufacturing orders) [plugins/webkul/manufacturing/src/Models/Order.php:42-79] and broken down into individual operational steps via the `WorkOrder` model [plugins/webkul/manufacturing/src/Models/WorkOrder.php:25-51].

```mermaid
graph TD
    subgraph "Filament UI Layer"
        MOR["ManufacturingOrderResource\nplugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource.php"]
        CA["ConfirmAction\nplugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/ConfirmAction.php"]
        PA["PlanAction\nplugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/PlanAction.php"]
        DA["DoneAction\nplugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/DoneAction.php"]
    end

    subgraph "Orchestration Layer"
        MM["ManufacturingManager\nplugins/webkul/manufacturing/src/ManufacturingManager.php"]
    end

    subgraph "Domain Models"
        MO["Order\nplugins/webkul/manufacturing/src/Models/Order.php"]
        WO["WorkOrder\nplugins/webkul/manufacturing/src/Models/WorkOrder.php"]
        MV["Move\nplugins/webkul/manufacturing/src/Models/Move.php"]
    end

    MOR --> CA
    MOR --> PA
    MOR --> DA
    CA --> MM
    PA --> MM
    DA --> MM
    MM --> MO
    MO --> WO
    MO --> MV
```
*Sources: [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource.php:28-36](), [plugins/webkul/manufacturing/src/ManufacturingManager.php:11-68](), [plugins/webkul/manufacturing/src/Models/Order.php:42-79](), [plugins/webkul/manufacturing/src/Models/WorkOrder.php:25-51](), [plugins/webkul/manufacturing/src/Models/Move.php:15-40]()*

---

## 11.1 Manufacturing Orders and Work Orders

Manufacturing orders serve as instructions to assemble or manufacture a specific quantity of a product using a defined Bill of Material (BoM). Each order coordinates raw material stock reservations and generates child work orders for shop floor execution. State transitions—such as moving from `DRAFT` to `CONFIRMED`, `PLANNED`, `PROGRESS`, and `DONE`—are managed through structured Filament actions and the `ManufacturingManager` facade. Inventory movements are tightly coupled via an extended `Move` model that handles raw material consumption and finished goods output.

For full implementation details, state machine actions, reservation flows, and inventory integration, see [Manufacturing Orders and Work Orders](#11.1).

Sources: 
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource.php:28-137]()
- [plugins/webkul/manufacturing/src/Models/Order.php:42-210]()
- [plugins/webkul/manufacturing/src/Models/WorkOrder.php:25-148]()
- [plugins/webkul/manufacturing/src/ManufacturingManager.php:11-68]()
- [plugins/webkul/manufacturing/src/Models/Move.php:15-40]()

---

## 11.2 Bills of Material and Work Centers

Bills of Material (BoMs) define the component recipes, kits, and byproducts required to manufacture finished goods. The BoM subsystem handles multi-level component explosions and variant-specific consumption rules. On the shop floor side, work centers represent physical or virtual manufacturing units that govern capacity, operational efficiencies, setup/cleanup times, and productivity logs.

For comprehensive details on BoM structures, kit expansion algorithms, work center configuration, and productivity tracking, see [Bills of Material and Work Centers](#11.2).

Sources:
- [plugins/webkul/manufacturing/src/Models/Order.php:163-166]()
- [plugins/webkul/manufacturing/src/Models/WorkOrder.php:85-88]()
- [plugins/webkul/manufacturing/src/ManufacturingManager.php:64-67]()

---

# Page: Manufacturing Orders and Work Orders

# Manufacturing Orders and Work Orders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/accounting/resources/lang/en/filament/clusters/configurations/resources/journal/pages/manage-journal-entries.php](plugins/webkul/accounting/resources/lang/en/filament/clusters/configurations/resources/journal/pages/manage-journal-entries.php)
- [plugins/webkul/accounting/src/Filament/Clusters/Configuration/Resources/JournalResource.php](plugins/webkul/accounting/src/Filament/Clusters/Configuration/Resources/JournalResource.php)
- [plugins/webkul/accounting/src/Filament/Clusters/Configuration/Resources/JournalResource/Pages/ManageJournalEntries.php](plugins/webkul/accounting/src/Filament/Clusters/Configuration/Resources/JournalResource/Pages/ManageJournalEntries.php)
- [plugins/webkul/accounting/src/Models/Invoice.php](plugins/webkul/accounting/src/Models/Invoice.php)
- [plugins/webkul/accounts/src/Filament/Resources/FiscalPositionResource/Pages/EditFiscalPosition.php](plugins/webkul/accounts/src/Filament/Resources/FiscalPositionResource/Pages/EditFiscalPosition.php)
- [plugins/webkul/accounts/src/Filament/Resources/FiscalPositionResource/Pages/ViewFiscalPosition.php](plugins/webkul/accounts/src/Filament/Resources/FiscalPositionResource/Pages/ViewFiscalPosition.php)
- [plugins/webkul/accounts/src/Filament/Resources/JournalResource/Pages/EditJournal.php](plugins/webkul/accounts/src/Filament/Resources/JournalResource/Pages/EditJournal.php)
- [plugins/webkul/accounts/src/Filament/Resources/JournalResource/Pages/ViewJournal.php](plugins/webkul/accounts/src/Filament/Resources/JournalResource/Pages/ViewJournal.php)
- [plugins/webkul/accounts/src/Filament/Resources/PaymentTermResource/Pages/CreatePaymentTerm.php](plugins/webkul/accounts/src/Filament/Resources/PaymentTermResource/Pages/CreatePaymentTerm.php)
- [plugins/webkul/accounts/src/Filament/Resources/PaymentTermResource/Pages/EditPaymentTerm.php](plugins/webkul/accounts/src/Filament/Resources/PaymentTermResource/Pages/EditPaymentTerm.php)
- [plugins/webkul/accounts/src/Filament/Resources/PaymentTermResource/Pages/ViewPaymentTerm.php](plugins/webkul/accounts/src/Filament/Resources/PaymentTermResource/Pages/ViewPaymentTerm.php)
- [plugins/webkul/accounts/src/Filament/Resources/TaxResource/Pages/ListTaxes.php](plugins/webkul/accounts/src/Filament/Resources/TaxResource/Pages/ListTaxes.php)
- [plugins/webkul/manufacturing/database/migrations/2026_03_31_064247_create_manufacturing_orders_table.php](plugins/webkul/manufacturing/database/migrations/2026_03_31_064247_create_manufacturing_orders_table.php)
- [plugins/webkul/manufacturing/resources/lang/ar/filament/clusters/operations/actions/done.php](plugins/webkul/manufacturing/resources/lang/ar/filament/clusters/operations/actions/done.php)
- [plugins/webkul/manufacturing/resources/lang/ar/filament/clusters/operations/resources/manufacturing-order.php](plugins/webkul/manufacturing/resources/lang/ar/filament/clusters/operations/resources/manufacturing-order.php)
- [plugins/webkul/manufacturing/resources/lang/ar/filament/clusters/operations/resources/manufacturing-order/pages/list-manufacturing-orders.php](plugins/webkul/manufacturing/resources/lang/ar/filament/clusters/operations/resources/manufacturing-order/pages/list-manufacturing-orders.php)
- [plugins/webkul/manufacturing/resources/lang/en/filament/clusters/operations/actions/done.php](plugins/webkul/manufacturing/resources/lang/en/filament/clusters/operations/actions/done.php)
- [plugins/webkul/manufacturing/resources/lang/en/filament/clusters/operations/resources/manufacturing-order.php](plugins/webkul/manufacturing/resources/lang/en/filament/clusters/operations/resources/manufacturing-order.php)
- [plugins/webkul/manufacturing/resources/lang/en/filament/clusters/operations/resources/manufacturing-order/pages/list-manufacturing-orders.php](plugins/webkul/manufacturing/resources/lang/en/filament/clusters/operations/resources/manufacturing-order/pages/list-manufacturing-orders.php)
- [plugins/webkul/manufacturing/resources/lang/en/filament/clusters/operations/resources/manufacturing-order/pages/manage-transfers.php](plugins/webkul/manufacturing/resources/lang/en/filament/clusters/operations/resources/manufacturing-order/pages/manage-transfers.php)
- [plugins/webkul/manufacturing/src/Enums/BillOfMaterialType.php](plugins/webkul/manufacturing/src/Enums/BillOfMaterialType.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/CancelAction.php](plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/CancelAction.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/ConfirmAction.php](plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/ConfirmAction.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/DoneAction.php](plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/DoneAction.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/PlanAction.php](plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/PlanAction.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/StartAction.php](plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/StartAction.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/UnplanAction.php](plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/UnplanAction.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource.php](plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource/Pages/CreateManufacturingOrder.php](plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource/Pages/CreateManufacturingOrder.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource/Pages/EditManufacturingOrder.php](plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource/Pages/EditManufacturingOrder.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource/Pages/ListManufacturingOrders.php](plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource/Pages/ListManufacturingOrders.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource/Pages/ManageTransfers.php](plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource/Pages/ManageTransfers.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource/Pages/OverviewManufacturingOrder.php](plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource/Pages/OverviewManufacturingOrder.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource/Pages/ViewManufacturingOrder.php](plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource/Pages/ViewManufacturingOrder.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/TransferResource/Pages/ManageMoves.php](plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/TransferResource/Pages/ManageMoves.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/TransferResource/Pages/ViewTransfer.php](plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/TransferResource/Pages/ViewTransfer.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Products/Resources/BillsOfMaterialResource/Pages/BillOfMaterialOverview.php](plugins/webkul/manufacturing/src/Filament/Clusters/Products/Resources/BillsOfMaterialResource/Pages/BillOfMaterialOverview.php)
- [plugins/webkul/manufacturing/src/ManufacturingManager.php](plugins/webkul/manufacturing/src/ManufacturingManager.php)
- [plugins/webkul/manufacturing/src/Models/BillOfMaterial.php](plugins/webkul/manufacturing/src/Models/BillOfMaterial.php)
- [plugins/webkul/manufacturing/src/Models/Move.php](plugins/webkul/manufacturing/src/Models/Move.php)
- [plugins/webkul/manufacturing/src/Models/Order.php](plugins/webkul/manufacturing/src/Models/Order.php)
- [plugins/webkul/manufacturing/src/Models/WorkOrder.php](plugins/webkul/manufacturing/src/Models/WorkOrder.php)

</details>



This page documents the technical implementation of manufacturing orders and work orders within the AureusERP manufacturing plugin (`webkul/manufacturing`). It covers the core Eloquent models (`Order` and `WorkOrder`), service orchestration via the `ManufacturingManager` facade, lifecycle actions (Confirm, Plan/Unplan, Start, Done, Cancel), reservation states, and deep integration with the inventory move subsystem.

---

## 1. Core Data Models: `Order` and `WorkOrder`

The manufacturing subsystem revolves around two primary models: `Webkul\Manufacturing\Models\Order` representing a Manufacturing Order (MO), and `Webkul\Manufacturing\Models\WorkOrder` representing individual task steps executed at a work center.

### Manufacturing Order (`Order`)
The `Order` model maps to the `manufacturing_orders` database table [`plugins/webkul/manufacturing/src/Models/Order.php:46`](). It manages multi-tenancy via `BelongsToCompany` [`plugins/webkul/manufacturing/src/Models/Order.php:44`](), activity logging via `HasLogActivity` [`plugins/webkul/manufacturing/src/Models/Order.php:44`](), and Chatter integration via `HasChatter` [`plugins/webkul/manufacturing/src/Models/Order.php:44`]().

Key attributes and relations include:
- **State & Priority:** Cast to enums `ManufacturingOrderState` and `ManufacturingOrderPriority` [`plugins/webkul/manufacturing/src/Models/Order.php:80-84`]().
- **Quantities:** Decimal precision attributes for `quantity`, `quantity_producing`, and `product_uom_qty` [`plugins/webkul/manufacturing/src/Models/Order.php:87-89`]().
- **Relations:** 
  - `product()`: Links to `Webkul\Product\Models\Product` [`plugins/webkul/manufacturing/src/Models/Order.php:123-126`]().
  - `billOfMaterial()`: Links to `BillOfMaterial` [`plugins/webkul/manufacturing/src/Models/Order.php:163-166`]().
  - `workOrders()`: Has-many relationship to `WorkOrder` [`plugins/webkul/manufacturing/src/Models/Order.php:193-196`]().
  - `rawMaterialMoves()`: Component inventory movements linked via `raw_material_order_id` [`plugins/webkul/manufacturing/src/Models/Order.php:198-201`]().
  - `finishedMoves()`: Produced goods movements linked via `order_id` [`plugins/webkul/manufacturing/src/Models/Order.php:203-206`]().

### Work Order (`WorkOrder`)
The `WorkOrder` model maps to the `manufacturing_work_orders` table [`plugins/webkul/manufacturing/src/Models/WorkOrder.php:29`](). It implements `Spatie\EloquentSortable\Sortable` to maintain execution sequences [plugins/webkul/manufacturing/src/Models/WorkOrder.php:25]().

Key attributes and relations include:
- **State & Availability:** Cast to `WorkOrderState` and `WorkOrderProductionAvailability` [plugins/webkul/manufacturing/src/Models/WorkOrder.php:53-54]().
- **Duration Tracking:** Decimal fields for `expected_duration`, `duration`, `duration_per_unit`, and integer `duration_percent` [plugins/webkul/manufacturing/src/Models/WorkOrder.php:56-63]().
- **Relations:**
  - `workCenter()`: Links to `WorkCenter` [plugins/webkul/manufacturing/src/Models/WorkOrder.php:85-88]().
  - `manufacturingOrder()`: Parent `Order` reference [plugins/webkul/manufacturing/src/Models/WorkOrder.php:100-103]().
  - `operation()`: Associated routing operation [plugins/webkul/manufacturing/src/Models/WorkOrder.php:110-113]().
  - `blockedByWorkOrders()` / `dependentWorkOrders()`: Many-to-many dependencies via `manufacturing_work_order_dependencies` [plugins/webkul/manufacturing/src/Models/WorkOrder.php:134-142]().

```mermaid
classDiagram
    class Order {
        +int id
        +string name
        +ManufacturingOrderState state
        +ManufacturingOrderReservationState reservation_state
        +float quantity
        +float quantity_producing
        +product()
        +billOfMaterial()
        +workOrders()
        +rawMaterialMoves()
        +finishedMoves()
    }

    class WorkOrder {
        +int id
        +string name
        +WorkOrderState state
        +float expected_duration
        +float duration
        +workCenter()
        +manufacturingOrder()
        +operation()
        +rawMaterialMoves()
        +finishedMoves()
        +blockedByWorkOrders()
    }

    class Move {
        +int id
        +string name
        +MoveState state
        +float product_uom_qty
        +rawMaterialOrder()
        +order()
        +workOrder()
    }

    Order "1" --> "*" WorkOrder : "has"
    Order "1" --> "*" Move : "rawMaterialMoves / finishedMoves"
    WorkOrder "1" --> "*" Move : "rawMaterialMoves / finishedMoves"
    WorkOrder "*" --> "*" WorkOrder : "blockedByWorkOrders"
```

Sources:
- `plugins/webkul/manufacturing/src/Models/Order.php`
- `plugins/webkul/manufacturing/src/Models/WorkOrder.php`

---

## 2. Service Orchestration: `ManufacturingManager`

The `Webkul\Manufacturing\ManufacturingManager` class acts as a service facade encapsulating business workflows [plugins/webkul/manufacturing/src/ManufacturingManager.php:11-17](). It delegates complex operations to specialized workflow and recording services.

### Core Facade Methods
- `confirmManufacturingOrder(Order $order): Order`: Invokes `OrderWorkflow::confirm()` [plugins/webkul/manufacturing/src/ManufacturingManager.php:19-22]().
- `startManufacturingOrder(Order $order): Order`: Invokes `OrderWorkflow::start()` [plugins/webkul/manufacturing/src/ManufacturingManager.php:24-27]().
- `planManufacturingOrder(Order $order): Order`: Invokes `OrderWorkflow::plan()` [plugins/webkul/manufacturing/src/ManufacturingManager.php:29-32]().
- `unplanManufacturingOrder(Order $order): Order`: Invokes `OrderWorkflow::unplan()` [plugins/webkul/manufacturing/src/ManufacturingManager.php:34-37]().
- `doneManufacturingOrder(Order $order): void`: Invokes `OrderWorkflow::complete()` [plugins/webkul/manufacturing/src/ManufacturingManager.php:39-42]().
- `cancelManufacturingOrder(Order $order): Order`: Invokes `OrderWorkflow::cancel()` [plugins/webkul/manufacturing/src/ManufacturingManager.php:44-47]().
- `planWorkOrders(Order $order, bool $replan = false): Order`: Schedules child work orders [plugins/webkul/manufacturing/src/ManufacturingManager.php:54-57]().
- `settleProduction(Order $order, bool $cancelBackorder = false): bool`: Delegates to `ProductionRecorder::record()` [plugins/webkul/manufacturing/src/ManufacturingManager.php:59-62]().

Sources:
- `plugins/webkul/manufacturing/src/ManufacturingManager.php`

---

## 3. State Actions and Lifecycle Transitions

Manufacturing orders transition through states (`DRAFT`, `CONFIRMED`, `PROGRESS`, `TO_CLOSE`, `DONE`, `CANCEL`) via dedicated Filament actions located in `Webkul\Manufacturing\Filament\Clusters\Operations\Actions`.

### Lifecycle State Machine
```mermaid
stateDiagram
    direction S
    [*] --> DRAFT : "Create"
    DRAFT --> CONFIRMED : "ConfirmAction"
    CONFIRMED --> PROGRESS : "StartAction / WorkOrder Start"
    CONFIRMED --> PLANNED : "PlanAction"
    PLANNED --> CONFIRMED : "UnplanAction"
    PROGRESS --> TO_CLOSE : "Record Production"
    TO_CLOSE --> DONE : "DoneAction"
    PROGRESS --> DONE : "DoneAction"
    CONFIRMED --> CANCEL : "CancelAction"
    PROGRESS --> CANCEL : "CancelAction"
    DRAFT --> CANCEL : "CancelAction"
    CANCEL --> [*]
    DONE --> [*]
```

### Action Implementations
- **`ConfirmAction`**: Available when state is `DRAFT` [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/ConfirmAction.php:52](). Triggers `ManufacturingFacade::confirmManufacturingOrder($record)` within a database transaction [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/ConfirmAction.php:32]().
- **`DoneAction`**: Handles order completion. It checks serial number uniqueness, marks manual unpicked raw material moves as picked, validates consumption and quantity produced issues, and presents warning modals if discrepancies exist [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/DoneAction.php:44-84]().
- **Other Actions**: `PlanAction`, `UnplanAction`, `StartAction`, and `CancelAction` orchestrate intermediate scheduling and state flags.

Sources:
- `plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/ConfirmAction.php`
- `plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Actions/DoneAction.php`
- `plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource/Pages/EditManufacturingOrder.php`

---

## 4. Reservation States and Inventory Move Integration

Manufacturing orders coordinate closely with the inventory module via the `Webkul\Manufacturing\Models\Move` class, which extends `Webkul\Inventory\Models\Move` [plugins/webkul/manufacturing/src/Models/Move.php:11]().

### Inventory Integration Mechanics
1. **Component Moves (`raw_material_order_id`)**: When an MO is created or confirmed, raw material moves are generated. Their destination location points to the MO's `production_location_id` [plugins/webkul/manufacturing/src/Models/Move.php:165](), and scheduled dates align with `started_at` [plugins/webkul/manufacturing/src/Models/Move.php:167]().
2. **Finished Product Moves (`order_id`)**: Finished goods moves originate from `production_location_id` and move to `destination_location_id` upon completion [plugins/webkul/manufacturing/src/Models/Move.php:184-192]().
3. **Automatic Confirmation**: Eloquent event hooks in `Move::created()` automatically invoke `InventoryFacade::confirmMoves()` for non-draft, non-done manufacturing moves [plugins/webkul/manufacturing/src/Models/Move.php:201-218]().
4. **Reservation States**: The `reservation_state` attribute (`ManufacturingOrderReservationState`) reflects whether component stock is `WAITING`, `CONFIRMED`, or `ASSIGNED` (Ready) [plugins/webkul/manufacturing/src/Models/Order.php:83](), as evaluated in overview pages like `OverviewManufacturingOrder` [plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource/Pages/OverviewManufacturingOrder.php:84-89]().

```mermaid
sequenceDiagram
    participant UI as "EditManufacturingOrder / ConfirmAction"
    participant Facade as "ManufacturingManager"
    participant Workflow as "OrderWorkflow"
    participant MoveModel as "Move (Eloquent)"
    participant Inventory as "InventoryFacade"

    UI->>Facade: confirmManufacturingOrder(Order $order)
    Facade->>Workflow: confirm(Order $order)
    Workflow->>MoveModel: create raw material & finished moves
    Note over MoveModel: static::created() event fires
    MoveModel->>Inventory: confirmMoves(Collection $moves)
    Inventory-->>MoveModel: Stock reserved / Move state updated
    MoveModel-->>Workflow: Reservation status updated (ASSIGNED/WAITING)
    Workflow-->>UI: Order state updated to CONFIRMED
```

Sources:
- `plugins/webkul/manufacturing/src/Models/Move.php`
- `plugins/webkul/manufacturing/src/Models/Order.php`
- `plugins/webkul/manufacturing/src/Filament/Clusters/Operations/Resources/ManufacturingOrderResource/Pages/OverviewManufacturingOrder.php`

---

# Page: Bills of Material and Work Centers

# Bills of Material and Work Centers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/manufacturing/database/factories/OrderFactory.php](plugins/webkul/manufacturing/database/factories/OrderFactory.php)
- [plugins/webkul/manufacturing/database/factories/UnbuildOrderFactory.php](plugins/webkul/manufacturing/database/factories/UnbuildOrderFactory.php)
- [plugins/webkul/manufacturing/database/factories/WorkCenterFactory.php](plugins/webkul/manufacturing/database/factories/WorkCenterFactory.php)
- [plugins/webkul/manufacturing/database/factories/WorkCenterProductivityLogFactory.php](plugins/webkul/manufacturing/database/factories/WorkCenterProductivityLogFactory.php)
- [plugins/webkul/manufacturing/resources/lang/ar/filament/clusters/products/resources/bill-of-material.php](plugins/webkul/manufacturing/resources/lang/ar/filament/clusters/products/resources/bill-of-material.php)
- [plugins/webkul/manufacturing/resources/lang/ar/system.php](plugins/webkul/manufacturing/resources/lang/ar/system.php)
- [plugins/webkul/manufacturing/resources/lang/en/filament/clusters/configurations.php](plugins/webkul/manufacturing/resources/lang/en/filament/clusters/configurations.php)
- [plugins/webkul/manufacturing/resources/lang/en/filament/clusters/configurations/resources/work-center.php](plugins/webkul/manufacturing/resources/lang/en/filament/clusters/configurations/resources/work-center.php)
- [plugins/webkul/manufacturing/resources/lang/en/filament/clusters/configurations/resources/work-center/pages/create-work-center.php](plugins/webkul/manufacturing/resources/lang/en/filament/clusters/configurations/resources/work-center/pages/create-work-center.php)
- [plugins/webkul/manufacturing/resources/lang/en/filament/clusters/configurations/resources/work-center/pages/edit-work-center.php](plugins/webkul/manufacturing/resources/lang/en/filament/clusters/configurations/resources/work-center/pages/edit-work-center.php)
- [plugins/webkul/manufacturing/resources/lang/en/filament/clusters/configurations/resources/work-center/pages/list-work-centers.php](plugins/webkul/manufacturing/resources/lang/en/filament/clusters/configurations/resources/work-center/pages/list-work-centers.php)
- [plugins/webkul/manufacturing/resources/lang/en/filament/clusters/configurations/resources/work-center/pages/view-work-center.php](plugins/webkul/manufacturing/resources/lang/en/filament/clusters/configurations/resources/work-center/pages/view-work-center.php)
- [plugins/webkul/manufacturing/resources/lang/en/filament/clusters/products/resources/bill-of-material.php](plugins/webkul/manufacturing/resources/lang/en/filament/clusters/products/resources/bill-of-material.php)
- [plugins/webkul/manufacturing/resources/lang/en/system.php](plugins/webkul/manufacturing/resources/lang/en/system.php)
- [plugins/webkul/manufacturing/resources/lang/es/filament/clusters/products.php](plugins/webkul/manufacturing/resources/lang/es/filament/clusters/products.php)
- [plugins/webkul/manufacturing/resources/lang/es/filament/clusters/products/resources/bill-of-material.php](plugins/webkul/manufacturing/resources/lang/es/filament/clusters/products/resources/bill-of-material.php)
- [plugins/webkul/manufacturing/resources/lang/es/filament/clusters/products/resources/bill-of-material/pages/bill-of-material-overview.php](plugins/webkul/manufacturing/resources/lang/es/filament/clusters/products/resources/bill-of-material/pages/bill-of-material-overview.php)
- [plugins/webkul/manufacturing/resources/lang/es/filament/clusters/products/resources/bill-of-material/pages/create-bill-of-material.php](plugins/webkul/manufacturing/resources/lang/es/filament/clusters/products/resources/bill-of-material/pages/create-bill-of-material.php)
- [plugins/webkul/manufacturing/resources/lang/es/filament/clusters/products/resources/bill-of-material/pages/edit-bill-of-material.php](plugins/webkul/manufacturing/resources/lang/es/filament/clusters/products/resources/bill-of-material/pages/edit-bill-of-material.php)
- [plugins/webkul/manufacturing/resources/lang/es/filament/clusters/products/resources/bill-of-material/pages/list-bills-of-material.php](plugins/webkul/manufacturing/resources/lang/es/filament/clusters/products/resources/bill-of-material/pages/list-bills-of-material.php)
- [plugins/webkul/manufacturing/resources/lang/es/filament/clusters/products/resources/product/pages/bill-of-materials.php](plugins/webkul/manufacturing/resources/lang/es/filament/clusters/products/resources/product/pages/bill-of-materials.php)
- [plugins/webkul/manufacturing/resources/lang/es/filament/clusters/products/resources/product/pages/list-products.php](plugins/webkul/manufacturing/resources/lang/es/filament/clusters/products/resources/product/pages/list-products.php)
- [plugins/webkul/manufacturing/resources/lang/es/filament/clusters/settings/pages/manage-operations.php](plugins/webkul/manufacturing/resources/lang/es/filament/clusters/settings/pages/manage-operations.php)
- [plugins/webkul/manufacturing/resources/lang/es/filament/clusters/settings/pages/manage-planning.php](plugins/webkul/manufacturing/resources/lang/es/filament/clusters/settings/pages/manage-planning.php)
- [plugins/webkul/manufacturing/resources/lang/fr/filament/clusters/products/resources/bill-of-material.php](plugins/webkul/manufacturing/resources/lang/fr/filament/clusters/products/resources/bill-of-material.php)
- [plugins/webkul/manufacturing/resources/lang/pt_BR/filament/clusters/products/resources/bill-of-material.php](plugins/webkul/manufacturing/resources/lang/pt_BR/filament/clusters/products/resources/bill-of-material.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Configurations/Resources/WorkCenterResource.php](plugins/webkul/manufacturing/src/Filament/Clusters/Configurations/Resources/WorkCenterResource.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Configurations/Resources/WorkCenterResource/Pages/CreateWorkCenter.php](plugins/webkul/manufacturing/src/Filament/Clusters/Configurations/Resources/WorkCenterResource/Pages/CreateWorkCenter.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Configurations/Resources/WorkCenterResource/Pages/EditWorkCenter.php](plugins/webkul/manufacturing/src/Filament/Clusters/Configurations/Resources/WorkCenterResource/Pages/EditWorkCenter.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Products/Resources/BillsOfMaterialResource.php](plugins/webkul/manufacturing/src/Filament/Clusters/Products/Resources/BillsOfMaterialResource.php)
- [plugins/webkul/manufacturing/src/Filament/Clusters/Products/Resources/BillsOfMaterialResource/Tables/BillsOfMaterialTable.php](plugins/webkul/manufacturing/src/Filament/Clusters/Products/Resources/BillsOfMaterialResource/Tables/BillsOfMaterialTable.php)
- [plugins/webkul/manufacturing/src/Models/WorkCenter.php](plugins/webkul/manufacturing/src/Models/WorkCenter.php)
- [plugins/webkul/manufacturing/src/Models/WorkCenterProductivityLog.php](plugins/webkul/manufacturing/src/Models/WorkCenterProductivityLog.php)
- [plugins/webkul/manufacturing/src/Models/WorkCenterProductivityLoss.php](plugins/webkul/manufacturing/src/Models/WorkCenterProductivityLoss.php)
- [plugins/webkul/support/database/migrations/2026_04_29_065935_add_resource_columns_in_calendar_leaves_table.php](plugins/webkul/support/database/migrations/2026_04_29_065935_add_resource_columns_in_calendar_leaves_table.php)
- [plugins/webkul/support/database/migrations/2026_05_01_065935_add_resource_columns_in_calendar_attendances_table.php](plugins/webkul/support/database/migrations/2026_05_01_065935_add_resource_columns_in_calendar_attendances_table.php)
- [plugins/webkul/support/src/Models/Calendar.php](plugins/webkul/support/src/Models/Calendar.php)
- [plugins/webkul/support/src/Models/CalendarAttendance.php](plugins/webkul/support/src/Models/CalendarAttendance.php)
- [plugins/webkul/support/src/Models/CalendarLeave.php](plugins/webkul/support/src/Models/CalendarLeave.php)

</details>



This page covers the technical design and implementation of Bills of Material (BoMs), kit expansion, BoM overview capabilities, Work Centers, capacity management, and productivity logs within the AureusERP manufacturing plugin (`plugins/webkul/manufacturing`).

---

## 1. Bills of Material Types and Components

Bills of Material (BoMs) describe the hierarchical component structure required to manufacture a product or assemble a kit. They are managed through `BillsOfMaterialResource` within the Products cluster (`plugins/webkul/manufacturing/src/Filament/Clusters/Products/Resources/BillsOfMaterialResource.php`).

### Structure and Configuration
A BoM record (`BillOfMaterial`) associates a parent product (or specific product variant) with a quantity, unit of measure (UOM), operation type, company context, and a BoM type (`plugins/webkul/manufacturing/resources/lang/en/filament/clusters/products/resources/bill-of-material.php`).

- **General Information**: Links reference codes (e.g. `BOM-001`), target products or variants, base quantities, and standard UOMs.
- **Components Tab**: Specifies child components, variant filtering rules, consumption operations, highlighting rules, quantities, and unit of measures. A validation rule ensures that a component cannot be identical to the manufactured product itself (`plugins/webkul/manufacturing/resources/lang/en/filament/clusters/products/resources/bill-of-material.php`).
- **Operations Tab**: Defines routing, sequencing, and work center allocations.
- **By-products Tab**: Tracks secondary products generated alongside the primary manufacturing output.

```mermaid
graph TD
    BoM["BillOfMaterial Model"] -->|hasMany| Comps["BoM Components"]
    BoM -->|hasMany| Ops["BoM Operations"]
    BoM -->|hasMany| ByProds["BoM By-Products"]
    Comps -->|belongsTo| Prod["Product Model"]
    Ops -->|belongsTo| WC["WorkCenter Model"]
    
    subclass[Code Entities]
    classDef fileClass fill:#f9f,stroke:#333,stroke-width:2px;
    class BillsOfMaterialResource fileClass
```
*Sources: `plugins/webkul/manufacturing/src/Filament/Clusters/Products/Resources/BillsOfMaterialResource.php`, `plugins/webkul/manufacturing/resources/lang/en/filament/clusters/products/resources/bill-of-material.php`*

---

## 2. Kit Expansion

A key feature of the BoM model is supporting **Kit BoMs**. Unlike standard manufacturing BoMs that trigger a full Manufacturing Order (MO), a kit BoM groups components together for sales orders or transfers directly (`plugins/webkul/manufacturing/resources/lang/en/filament/clusters/products/resources/bill-of-material.php`).

- **Kit Information**: As outlined in the miscellaneous section of the resource form, kit BoMs let sales orders and inventory transfers expand the parent kit item into its underlying component lines automatically without creating production orders.
- **Lead Times**: Configurable preparation and manufacturing lead times (`manufacturing-lead-time`, `days-to-prepare-manufacturing-order`) help planning engines calculate availability dates accurately.

```mermaid
graph LR
    SO["Sales Order / Transfer"] -->|Contains Kit Item| Kit["Kit BillOfMaterial"]
    Kit -->|Expands To| Comp1["Component Line A"]
    Kit -->|Expands To| Comp2["Component Line B"]
```
*Sources: `plugins/webkul/manufacturing/resources/lang/en/filament/clusters/products/resources/bill-of-material.php`*

---

## 3. BoM Overview Page

To inspect BoM hierarchies and structured breakdowns, `BillsOfMaterialResource` registers a dedicated custom overview page route (`BillOfMaterialOverview`) alongside standard CRUD pages (`plugins/webkul/manufacturing/src/Filament/Clusters/Products/Resources/BillsOfMaterialResource.php`):

- `index`: `ListBillsOfMaterial::route('/')`
- `create`: `CreateBillOfMaterial::route('/create')`
- `overview`: `BillOfMaterialOverview::route('/{record}/overview')`
- `view`: `ViewBillOfMaterial::route('/{record}')`
- `edit`: `EditBillOfMaterial::route('/{record}/edit')`

Record-level sub-navigation integrates the overview seamlessly into the Filament resource UI via `getRecordSubNavigation()`.

```mermaid
graph TD
    BOMRes["BillsOfMaterialResource"] --> Index["ListBillsOfMaterial"]
    BOMRes --> Create["CreateBillOfMaterial"]
    BOMRes --> View["ViewBillOfMaterial"]
    BOMRes --> Edit["EditBillOfMaterial"]
    BOMRes --> Overview["BillOfMaterialOverview"]
```
*Sources: `plugins/webkul/manufacturing/src/Filament/Clusters/Products/Resources/BillsOfMaterialResource.php`*

---

## 4. Work Centers, Capacity and Productivity Logs

Work centers represent machines, production lines, or specialized worker teams where operations take place. They are managed through `WorkCenterResource` under the Configurations cluster (`plugins/webkul/manufacturing/src/Filament/Clusters/Configurations/Resources/WorkCenterResource.php`).

### WorkCenter Model and Properties
The `WorkCenter` model (`plugins/webkul/manufacturing/src/Models/WorkCenter.php`) tracks:
- **Operating state & efficiencies**: `working_state` (tracked via `WorkCenterWorkingState` enum), `time_efficiency`, `oee_target`, and `costs_per_hour`.
- **Timing metrics**: `setup_time` and `cleanup_time`.
- **Schedules**: Associated work calendars (`Calendar`) linked through `calendar_id`.

```mermaid
graph TD
    WC["WorkCenter Model"] -->|belongsTo| Cal["Calendar Model"]
    WC -->|hasMany| Ops["Operation Model"]
    WC -->|hasMany| Caps["WorkCenterCapacity Model"]
    WC -->|hasMany| WO["WorkOrder Model"]
    WC -->|hasMany| Logs["WorkCenterProductivityLog Model"]
    WC -->|belongsToMany| AltWC["Alternative Work Centers"]
```
*Sources: `plugins/webkul/manufacturing/src/Models/WorkCenter.php`*

### Capacity Management
Work centers support default capacities as well as product-specific capacity rules (`WorkCenterCapacity`) [plugins/webkul/manufacturing/src/Models/WorkCenter.php:119-138]().
- `capacityFor(?Product $product)`: Computes the maximum concurrent output or batch capacity for a specific product or falls back to `default_capacity`.
- `setupAndCleanupTime(?Product $product)`: Aggregates setup and cleanup durations from specific capacity rule definitions or standard defaults.
- `findFirstAvailableSlot()`: Scans working calendar intervals to schedule operations and calculate available production time windows.

### Productivity Logs and Loss Tracking
Productivity and downtime are recorded via `WorkCenterProductivityLog` (`plugins/webkul/manufacturing/src/Models/WorkCenterProductivityLog.php`) and categorized using `WorkCenterProductivityLoss` (`plugins/webkul/manufacturing/src/Models/WorkCenterProductivityLoss.php`).

- **Lifecycle hooks**: When a productivity log is created or updated, model events automatically recalculate work center working states, update work order durations, and handle runtime splits for overruns [plugins/webkul/manufacturing/src/Models/WorkCenterProductivityLog.php:83-143]().
- **Duration Calculation**: `computeDuration()` computes log durations using calendar working hours or raw timestamps depending on whether the loss type is productive or non-productive [plugins/webkul/manufacturing/src/Models/WorkCenterProductivityLog.php:145-160](), [plugins/webkul/manufacturing/src/Models/WorkCenterProductivityLoss.php:47-67]().

```mermaid
sequenceDiagram
    participant User
    participant Log as WorkCenterProductivityLog
    participant WC as WorkCenter
    participant WO as WorkOrder

    User->>Log: Stop / Complete Log
    Log->>Log: update(finished_at: now())
    Log->>Log: splitOffOverrun()
    Log->>WO: computeDuration() & save()
    Log->>WC: computeWorkingState() & save()
```
*Sources: `plugins/webkul/manufacturing/src/Models/WorkCenterProductivityLog.php`, `plugins/webkul/manufacturing/src/Models/WorkCenterProductivityLoss.php`*

---

# Page: Point of Sale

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

# Page: Till Application and Offline Sync

# Till Application and Offline Sync

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Providers/Filament/PosPanelProvider.php](app/Providers/Filament/PosPanelProvider.php)
- [plugins/webkul/point-of-sale/resources/dist/point-of-sale.css](plugins/webkul/point-of-sale/resources/dist/point-of-sale.css)
- [plugins/webkul/point-of-sale/resources/dist/point-of-sale.js](plugins/webkul/point-of-sale/resources/dist/point-of-sale.js)
- [plugins/webkul/point-of-sale/resources/js/point-of-sale.js](plugins/webkul/point-of-sale/resources/js/point-of-sale.js)
- [plugins/webkul/point-of-sale/resources/js/till/App.vue](plugins/webkul/point-of-sale/resources/js/till/App.vue)
- [plugins/webkul/point-of-sale/resources/js/till/components/Cart.vue](plugins/webkul/point-of-sale/resources/js/till/components/Cart.vue)
- [plugins/webkul/point-of-sale/resources/js/till/components/CustomerModal.vue](plugins/webkul/point-of-sale/resources/js/till/components/CustomerModal.vue)
- [plugins/webkul/point-of-sale/resources/js/till/components/FloorScreen.vue](plugins/webkul/point-of-sale/resources/js/till/components/FloorScreen.vue)
- [plugins/webkul/point-of-sale/resources/js/till/components/LotModal.vue](plugins/webkul/point-of-sale/resources/js/till/components/LotModal.vue)
- [plugins/webkul/point-of-sale/resources/js/till/components/NoteModal.vue](plugins/webkul/point-of-sale/resources/js/till/components/NoteModal.vue)
- [plugins/webkul/point-of-sale/resources/js/till/components/Numpad.vue](plugins/webkul/point-of-sale/resources/js/till/components/Numpad.vue)
- [plugins/webkul/point-of-sale/resources/js/till/components/PaymentPad.vue](plugins/webkul/point-of-sale/resources/js/till/components/PaymentPad.vue)
- [plugins/webkul/point-of-sale/resources/js/till/components/ProductFormModal.vue](plugins/webkul/point-of-sale/resources/js/till/components/ProductFormModal.vue)
- [plugins/webkul/point-of-sale/resources/js/till/components/ReceiptBody.vue](plugins/webkul/point-of-sale/resources/js/till/components/ReceiptBody.vue)
- [plugins/webkul/point-of-sale/resources/js/till/main.js](plugins/webkul/point-of-sale/resources/js/till/main.js)
- [plugins/webkul/point-of-sale/resources/js/till/store/till.js](plugins/webkul/point-of-sale/resources/js/till/store/till.js)
- [plugins/webkul/point-of-sale/resources/lang/ar/filament/admin/clusters/configurations/resources/floor.php](plugins/webkul/point-of-sale/resources/lang/ar/filament/admin/clusters/configurations/resources/floor.php)
- [plugins/webkul/point-of-sale/resources/lang/ar/filament/pos/pages/orders.php](plugins/webkul/point-of-sale/resources/lang/ar/filament/pos/pages/orders.php)
- [plugins/webkul/point-of-sale/resources/lang/ar/filament/pos/pages/terminal.php](plugins/webkul/point-of-sale/resources/lang/ar/filament/pos/pages/terminal.php)
- [plugins/webkul/point-of-sale/resources/lang/en/filament/pos/pages/orders.php](plugins/webkul/point-of-sale/resources/lang/en/filament/pos/pages/orders.php)
- [plugins/webkul/point-of-sale/resources/lang/en/filament/pos/pages/registers.php](plugins/webkul/point-of-sale/resources/lang/en/filament/pos/pages/registers.php)
- [plugins/webkul/point-of-sale/resources/lang/en/filament/pos/pages/terminal.php](plugins/webkul/point-of-sale/resources/lang/en/filament/pos/pages/terminal.php)
- [plugins/webkul/point-of-sale/resources/lang/es/filament/admin/clusters/configurations/resources/floor.php](plugins/webkul/point-of-sale/resources/lang/es/filament/admin/clusters/configurations/resources/floor.php)
- [plugins/webkul/point-of-sale/resources/lang/es/filament/pos/pages/orders.php](plugins/webkul/point-of-sale/resources/lang/es/filament/pos/pages/orders.php)
- [plugins/webkul/point-of-sale/resources/lang/es/filament/pos/pages/terminal.php](plugins/webkul/point-of-sale/resources/lang/es/filament/pos/pages/terminal.php)
- [plugins/webkul/point-of-sale/resources/lang/fr/filament/admin/clusters/configurations/resources/floor.php](plugins/webkul/point-of-sale/resources/lang/fr/filament/admin/clusters/configurations/resources/floor.php)
- [plugins/webkul/point-of-sale/resources/lang/fr/filament/pos/pages/orders.php](plugins/webkul/point-of-sale/resources/lang/fr/filament/pos/pages/orders.php)
- [plugins/webkul/point-of-sale/resources/lang/fr/filament/pos/pages/terminal.php](plugins/webkul/point-of-sale/resources/lang/fr/filament/pos/pages/terminal.php)
- [plugins/webkul/point-of-sale/resources/lang/pt_BR/filament/admin/clusters/configurations/resources/floor.php](plugins/webkul/point-of-sale/resources/lang/pt_BR/filament/admin/clusters/configurations/resources/floor.php)
- [plugins/webkul/point-of-sale/resources/lang/pt_BR/filament/pos/pages/orders.php](plugins/webkul/point-of-sale/resources/lang/pt_BR/filament/pos/pages/orders.php)
- [plugins/webkul/point-of-sale/resources/lang/pt_BR/filament/pos/pages/terminal.php](plugins/webkul/point-of-sale/resources/lang/pt_BR/filament/pos/pages/terminal.php)
- [plugins/webkul/point-of-sale/resources/views/filament/pos/pages/orders.blade.php](plugins/webkul/point-of-sale/resources/views/filament/pos/pages/orders.blade.php)
- [plugins/webkul/point-of-sale/resources/views/filament/pos/pages/registers.blade.php](plugins/webkul/point-of-sale/resources/views/filament/pos/pages/registers.blade.php)
- [plugins/webkul/point-of-sale/resources/views/filament/pos/pages/till.blade.php](plugins/webkul/point-of-sale/resources/views/filament/pos/pages/till.blade.php)
- [plugins/webkul/point-of-sale/src/Filament/Pos/Pages/Home.php](plugins/webkul/point-of-sale/src/Filament/Pos/Pages/Home.php)
- [plugins/webkul/point-of-sale/src/Filament/Pos/Pages/Orders.php](plugins/webkul/point-of-sale/src/Filament/Pos/Pages/Orders.php)
- [plugins/webkul/point-of-sale/src/Filament/Pos/Pages/Registers.php](plugins/webkul/point-of-sale/src/Filament/Pos/Pages/Registers.php)
- [plugins/webkul/point-of-sale/src/Filament/Pos/Pages/Terminal.php](plugins/webkul/point-of-sale/src/Filament/Pos/Pages/Terminal.php)
- [plugins/webkul/point-of-sale/src/Http/Requests/OrderSyncRequest.php](plugins/webkul/point-of-sale/src/Http/Requests/OrderSyncRequest.php)
- [plugins/webkul/point-of-sale/src/Services/BootLoader.php](plugins/webkul/point-of-sale/src/Services/BootLoader.php)
- [plugins/webkul/point-of-sale/src/Services/OrderProcessor.php](plugins/webkul/point-of-sale/src/Services/OrderProcessor.php)
- [plugins/webkul/point-of-sale/src/Services/PickingGenerator.php](plugins/webkul/point-of-sale/src/Services/PickingGenerator.php)
- [plugins/webkul/point-of-sale/src/Services/SessionPickingGenerator.php](plugins/webkul/point-of-sale/src/Services/SessionPickingGenerator.php)
- [plugins/webkul/point-of-sale/tests/Feature/Filament/TerminalTest.php](plugins/webkul/point-of-sale/tests/Feature/Filament/TerminalTest.php)
- [plugins/webkul/point-of-sale/tests/Feature/Workflows/DraftSyncTest.php](plugins/webkul/point-of-sale/tests/Feature/Workflows/DraftSyncTest.php)
- [plugins/webkul/point-of-sale/tests/Feature/Workflows/OrderStockFailureTest.php](plugins/webkul/point-of-sale/tests/Feature/Workflows/OrderStockFailureTest.php)
- [public/css/point-of-sale/point-of-sale.css](public/css/point-of-sale/point-of-sale.css)
- [public/js/point-of-sale/point-of-sale.js](public/js/point-of-sale/point-of-sale.js)

</details>



## Purpose and Scope

This document details the architecture and implementation of the AureusERP Point of Sale (POS) offline-first Till application. It covers the Vue reactive state management store, IndexedDB local persistence layer, the offline synchronization queue (`SyncQueue`), the backend `BootLoader` payload generation, server-side processing via `OrderProcessor` and `OrderSyncRequest`, and the draft merging strategy.

---

## 1. BootLoader and Terminal Initialization

The POS terminal initialization begins when a user accesses an open session through the Livewire terminal page [plugins/webkul/point-of-sale/src/Filament/Pos/Pages/Terminal.php:32-43](). 

The `BootLoader` service collects all necessary master data, configurations, active orders, inventories, and translations from the Laravel backend, packaging them into a structured JSON payload for the client-side Vue till application [plugins/webkul/point-of-sale/src/Services/BootLoader.php:56-87]().

```mermaid
graph TD
    subgraph "Backend"
        A["Terminal::bootPayload()"] -->|Calls| B["BootLoader::load()"]
        B -->|Queries| C["Config, Session, Products, Categories, Stock, Taxes, Partners"]
        C -->|Returns Array| D["Bootstrap JSON Payload"]
    end
    subgraph "Client"
        D -->|Bootstraps| E["Till Store App.vue"]
    end

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Sources: [plugins/webkul/point-of-sale/src/Filament/Pos/Pages/Terminal.php:50-59](), [plugins/webkul/point-of-sale/src/Services/BootLoader.php:56-87]()*

The payload includes localization directives, currency formats, uoms, categories, product variants, price lists, payment methods, open orders, and stock levels [plugins/webkul/point-of-sale/src/Services/BootLoader.php:62-86]().

---

## 2. Vue Till Store and IndexedDB Persistence

The core state of the POS terminal is managed inside a reactive Vue class store (`Till`) located in `plugins/webkul/point-of-sale/resources/js/till/store/till.js` [plugins/webkul/point-of-sale/resources/js/till/store/till.js:91-201]().

### Store Architecture
- **State Properties**: Tracks active screens, search queries, order lists (`orders`), active order/line UUIDs, floor maps, numpad buffers, modal visibilities, and payment states [plugins/webkul/point-of-sale/resources/js/till/store/till.js:107-201]().
- **Master Records**: Managed via `createRecordSets` using master indexes for products, categories, partners, and taxes [plugins/webkul/point-of-sale/resources/js/till/store/till.js:103-105]().
- **Local Persistence**: Integrated with IndexedDB (`TillDatabase`) via debounced background synchronization (`PERSIST_DEBOUNCE = 200`) to guarantee offline survivability [plugins/webkul/point-of-sale/resources/js/till/store/till.js:4-8]().

```mermaid
graph TD
    subgraph "Client State"
        A["Till Class Store"] -->|Reactivity| B["Vue UI Components"]
        A -->|Debounced Changes| C["TillDatabase IndexedDB"]
    end
    subgraph "Offline Queue"
        A -->|Unsynced Orders| D["SyncQueue"]
        D -->|Network Online| E["REST API Endpoint"]
    end

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Sources: [plugins/webkul/point-of-sale/resources/js/till/store/till.js:1-105]()*

---

## 3. SyncQueue and Offline Synchronization

The `SyncQueue` manages background synchronization of draft orders, payments, and state transitions when the client transitions from offline to online states.

- **Batching & Retries**: Queues local modifications and dispatches batches to the server endpoint.
- **Error Handling**: Captures server validation errors or conflicts and associates them back with client-side order UUIDs.

```mermaid
graph TD
    subgraph "Sync Flow"
        A["Till Store Action"] -->|Enqueues| B["SyncQueue"]
        B -->|Network Available| C["OrderSyncRequest / REST API"]
        C -->|Success| D["Mark Synced / Update ID Map"]
        C -->|Failure / Conflict| E["Store Error & Retry Later"]
    end

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Sources: [plugins/webkul/point-of-sale/resources/js/till/store/till.js:6](), [plugins/webkul/point-of-sale/src/Services/OrderProcessor.php:128-185]()*

---

## 4. OrderProcessor, OrderSyncRequest, and Draft Merging

When orders or drafts are synchronized to the server, `OrderProcessor` and `OrderSyncRequest` handle validation, line synchronization, tax recomputation, payment recording, and draft merging [plugins/webkul/point-of-sale/src/Services/OrderProcessor.php:33-86]().

### Order Processing Workflow
1. **Locking & Ownership**: Locks the incoming order by UUID inside a database transaction to prevent race conditions [plugins/webkul/point-of-sale/src/Services/OrderProcessor.php:49-52]().
2. **Draft Refresh vs Creation**: If the order exists and is in `DRAFT` state, lines and payments are synchronized. If settled, it rejects duplicate or conflicting settlements [plugins/webkul/point-of-sale/src/Services/OrderProcessor.php:54-74]().
3. **Draft Batch Saving**: Supports batch saving of drafts (`saveDraftBatch`), returning structured error payloads for any invalid items without failing the entire batch [plugins/webkul/point-of-sale/src/Services/OrderProcessor.php:164-185]().

```mermaid
graph TD
    subgraph "Server Processing"
        A["Incoming Payload / Sync"] -->|Lock by UUID| B["OrderProcessor::process()"]
        B -->|Check State| C{"Is Draft?"}
        C -->|Yes| D["Refresh Draft Lines & Prune"]
        C -->|No| E["Verify Settled Payments"]
        D -->|Recalculate| F["OrderCalculator / Tax Compute"]
        F -->|Mark Paid| G["OrderWorkflow::markPaid()"]
        G -->|Invoice Requested?| H["PosInvoicer::invoice()"]
    end

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Sources: [plugins/webkul/point-of-sale/src/Services/OrderProcessor.php:33-126]()*

---

## Summary of Key Classes and Files

| Component | File Path | Role |
| :--- | :--- | :--- |
| `BootLoader` | `plugins/webkul/point-of-sale/src/Services/BootLoader.php` | Assembles master data, products, taxes, and session state for the initial client payload [plugins/webkul/point-of-sale/src/Services/BootLoader.php:43-87]() |
| `Terminal` | `plugins/webkul/point-of-sale/src/Filament/Pos/Pages/Terminal.php` | Filament page hosting the POS terminal view and exposing boot/sync endpoints [plugins/webkul/point-of-sale/src/Filament/Pos/Pages/Terminal.php:18-74]() |
| `Till` Store | `plugins/webkul/point-of-sale/resources/js/till/store/till.js` | Vue reactive store managing UI state, numpad input, and IndexedDB integration [plugins/webkul/point-of-sale/resources/js/till/store/till.js:91-201]() |
| `OrderProcessor` | `plugins/webkul/point-of-sale/src/Services/OrderProcessor.php` | Handles order persistence, line synchronization, draft batching, and payment settlement [plugins/webkul/point-of-sale/src/Services/OrderProcessor.php:33-185]() |

Sources: [plugins/webkul/point-of-sale/src/Services/BootLoader.php:43-87](), [plugins/webkul/point-of-sale/src/Filament/Pos/Pages/Terminal.php:18-74](), [plugins/webkul/point-of-sale/resources/js/till/store/till.js:91-201](), [plugins/webkul/point-of-sale/src/Services/OrderProcessor.php:33-185]()

---

# Page: POS Configuration, Sessions and Payments

# POS Configuration, Sessions and Payments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/point-of-sale/database/factories/ConfigFactory.php](plugins/webkul/point-of-sale/database/factories/ConfigFactory.php)
- [plugins/webkul/point-of-sale/database/factories/PaymentMethodFactory.php](plugins/webkul/point-of-sale/database/factories/PaymentMethodFactory.php)
- [plugins/webkul/point-of-sale/database/migrations/2026_09_17_100001_create_pos_payment_methods_table.php](plugins/webkul/point-of-sale/database/migrations/2026_09_17_100001_create_pos_payment_methods_table.php)
- [plugins/webkul/point-of-sale/database/migrations/2026_09_17_100002_create_pos_configs_table.php](plugins/webkul/point-of-sale/database/migrations/2026_09_17_100002_create_pos_configs_table.php)
- [plugins/webkul/point-of-sale/database/migrations/2026_09_17_100007_create_pos_sessions_table.php](plugins/webkul/point-of-sale/database/migrations/2026_09_17_100007_create_pos_sessions_table.php)
- [plugins/webkul/point-of-sale/database/migrations/2026_09_17_100015_create_pos_payments_table.php](plugins/webkul/point-of-sale/database/migrations/2026_09_17_100015_create_pos_payments_table.php)
- [plugins/webkul/point-of-sale/resources/css/index.css](plugins/webkul/point-of-sale/resources/css/index.css)
- [plugins/webkul/point-of-sale/resources/js/till/components/OrderTabs.vue](plugins/webkul/point-of-sale/resources/js/till/components/OrderTabs.vue)
- [plugins/webkul/point-of-sale/resources/js/till/components/ReceiptScreen.vue](plugins/webkul/point-of-sale/resources/js/till/components/ReceiptScreen.vue)
- [plugins/webkul/point-of-sale/resources/lang/ar/filament/admin/clusters/configurations/resources/config.php](plugins/webkul/point-of-sale/resources/lang/ar/filament/admin/clusters/configurations/resources/config.php)
- [plugins/webkul/point-of-sale/resources/lang/ar/filament/admin/clusters/configurations/resources/payment-method.php](plugins/webkul/point-of-sale/resources/lang/ar/filament/admin/clusters/configurations/resources/payment-method.php)
- [plugins/webkul/point-of-sale/resources/lang/en/filament/admin/clusters/configurations/resources/config.php](plugins/webkul/point-of-sale/resources/lang/en/filament/admin/clusters/configurations/resources/config.php)
- [plugins/webkul/point-of-sale/resources/lang/en/filament/admin/clusters/configurations/resources/payment-method.php](plugins/webkul/point-of-sale/resources/lang/en/filament/admin/clusters/configurations/resources/payment-method.php)
- [plugins/webkul/point-of-sale/resources/lang/en/filament/admin/pages/registers.php](plugins/webkul/point-of-sale/resources/lang/en/filament/admin/pages/registers.php)
- [plugins/webkul/point-of-sale/resources/lang/en/models/session.php](plugins/webkul/point-of-sale/resources/lang/en/models/session.php)
- [plugins/webkul/point-of-sale/resources/lang/es/filament/admin/clusters/configurations/resources/config.php](plugins/webkul/point-of-sale/resources/lang/es/filament/admin/clusters/configurations/resources/config.php)
- [plugins/webkul/point-of-sale/resources/lang/es/filament/admin/clusters/configurations/resources/payment-method.php](plugins/webkul/point-of-sale/resources/lang/es/filament/admin/clusters/configurations/resources/payment-method.php)
- [plugins/webkul/point-of-sale/resources/lang/fr/filament/admin/clusters/configurations/resources/config.php](plugins/webkul/point-of-sale/resources/lang/fr/filament/admin/clusters/configurations/resources/config.php)
- [plugins/webkul/point-of-sale/resources/lang/fr/filament/admin/clusters/configurations/resources/payment-method.php](plugins/webkul/point-of-sale/resources/lang/fr/filament/admin/clusters/configurations/resources/payment-method.php)
- [plugins/webkul/point-of-sale/resources/lang/pt_BR/filament/admin/clusters/configurations/resources/config.php](plugins/webkul/point-of-sale/resources/lang/pt_BR/filament/admin/clusters/configurations/resources/config.php)
- [plugins/webkul/point-of-sale/resources/lang/pt_BR/filament/admin/clusters/configurations/resources/payment-method.php](plugins/webkul/point-of-sale/resources/lang/pt_BR/filament/admin/clusters/configurations/resources/payment-method.php)
- [plugins/webkul/point-of-sale/resources/views/filament/admin/pages/registers.blade.php](plugins/webkul/point-of-sale/resources/views/filament/admin/pages/registers.blade.php)
- [plugins/webkul/point-of-sale/resources/views/filament/pos/pages/terminal.blade.php](plugins/webkul/point-of-sale/resources/views/filament/pos/pages/terminal.blade.php)
- [plugins/webkul/point-of-sale/resources/views/filament/pos/partials/modals/draft-orders.blade.php](plugins/webkul/point-of-sale/resources/views/filament/pos/partials/modals/draft-orders.blade.php)
- [plugins/webkul/point-of-sale/resources/views/filament/pos/partials/modals/opening-control.blade.php](plugins/webkul/point-of-sale/resources/views/filament/pos/partials/modals/opening-control.blade.php)
- [plugins/webkul/point-of-sale/resources/views/livewire/register-controls.blade.php](plugins/webkul/point-of-sale/resources/views/livewire/register-controls.blade.php)
- [plugins/webkul/point-of-sale/src/Filament/Admin/Clusters/Configurations/Resources/ConfigResource/Pages/CreateConfig.php](plugins/webkul/point-of-sale/src/Filament/Admin/Clusters/Configurations/Resources/ConfigResource/Pages/CreateConfig.php)
- [plugins/webkul/point-of-sale/src/Filament/Admin/Clusters/Configurations/Resources/ConfigResource/Schemas/ConfigForm.php](plugins/webkul/point-of-sale/src/Filament/Admin/Clusters/Configurations/Resources/ConfigResource/Schemas/ConfigForm.php)
- [plugins/webkul/point-of-sale/src/Filament/Admin/Clusters/Configurations/Resources/PaymentMethodResource/Schemas/PaymentMethodForm.php](plugins/webkul/point-of-sale/src/Filament/Admin/Clusters/Configurations/Resources/PaymentMethodResource/Schemas/PaymentMethodForm.php)
- [plugins/webkul/point-of-sale/src/Filament/Admin/Clusters/Configurations/Resources/PaymentMethodResource/Schemas/PaymentMethodInfolist.php](plugins/webkul/point-of-sale/src/Filament/Admin/Clusters/Configurations/Resources/PaymentMethodResource/Schemas/PaymentMethodInfolist.php)
- [plugins/webkul/point-of-sale/src/Filament/Admin/Clusters/Configurations/Resources/PaymentMethodResource/Tables/PaymentMethodsTable.php](plugins/webkul/point-of-sale/src/Filament/Admin/Clusters/Configurations/Resources/PaymentMethodResource/Tables/PaymentMethodsTable.php)
- [plugins/webkul/point-of-sale/src/Filament/Admin/Clusters/Orders/Actions/CashMovementAction.php](plugins/webkul/point-of-sale/src/Filament/Admin/Clusters/Orders/Actions/CashMovementAction.php)
- [plugins/webkul/point-of-sale/src/Filament/Admin/Clusters/Orders/Actions/CloseSessionAction.php](plugins/webkul/point-of-sale/src/Filament/Admin/Clusters/Orders/Actions/CloseSessionAction.php)
- [plugins/webkul/point-of-sale/src/Filament/Admin/Clusters/Orders/Resources/OrderResource/Pages/ViewOrder.php](plugins/webkul/point-of-sale/src/Filament/Admin/Clusters/Orders/Resources/OrderResource/Pages/ViewOrder.php)
- [plugins/webkul/point-of-sale/src/Filament/Admin/Clusters/Orders/Resources/SessionResource/Pages/ViewSession.php](plugins/webkul/point-of-sale/src/Filament/Admin/Clusters/Orders/Resources/SessionResource/Pages/ViewSession.php)
- [plugins/webkul/point-of-sale/src/Filament/Admin/Clusters/Reporting/Pages/OrderReport.php](plugins/webkul/point-of-sale/src/Filament/Admin/Clusters/Reporting/Pages/OrderReport.php)
- [plugins/webkul/point-of-sale/src/Filament/Admin/Clusters/Settings/Pages/ManageAccounts.php](plugins/webkul/point-of-sale/src/Filament/Admin/Clusters/Settings/Pages/ManageAccounts.php)
- [plugins/webkul/point-of-sale/src/Filament/Admin/Pages/Registers.php](plugins/webkul/point-of-sale/src/Filament/Admin/Pages/Registers.php)
- [plugins/webkul/point-of-sale/src/Http/Controllers/API/V1/BootController.php](plugins/webkul/point-of-sale/src/Http/Controllers/API/V1/BootController.php)
- [plugins/webkul/point-of-sale/src/Http/Resources/V1/SessionResource.php](plugins/webkul/point-of-sale/src/Http/Resources/V1/SessionResource.php)
- [plugins/webkul/point-of-sale/src/Livewire/RegisterControls.php](plugins/webkul/point-of-sale/src/Livewire/RegisterControls.php)
- [plugins/webkul/point-of-sale/src/Models/Config.php](plugins/webkul/point-of-sale/src/Models/Config.php)
- [plugins/webkul/point-of-sale/src/Models/PaymentMethod.php](plugins/webkul/point-of-sale/src/Models/PaymentMethod.php)
- [plugins/webkul/point-of-sale/src/Models/Session.php](plugins/webkul/point-of-sale/src/Models/Session.php)
- [plugins/webkul/point-of-sale/src/PointOfSaleServiceProvider.php](plugins/webkul/point-of-sale/src/PointOfSaleServiceProvider.php)
- [plugins/webkul/point-of-sale/src/Services/CatalogLoader.php](plugins/webkul/point-of-sale/src/Services/CatalogLoader.php)
- [plugins/webkul/point-of-sale/src/Services/ClosingControlReport.php](plugins/webkul/point-of-sale/src/Services/ClosingControlReport.php)
- [plugins/webkul/point-of-sale/src/Services/ClosingEntryBuilder.php](plugins/webkul/point-of-sale/src/Services/ClosingEntryBuilder.php)
- [plugins/webkul/point-of-sale/src/Services/OrderWorkflow.php](plugins/webkul/point-of-sale/src/Services/OrderWorkflow.php)
- [plugins/webkul/point-of-sale/src/Services/PaymentMethodProvisioner.php](plugins/webkul/point-of-sale/src/Services/PaymentMethodProvisioner.php)
- [plugins/webkul/point-of-sale/src/Services/SessionReconciler.php](plugins/webkul/point-of-sale/src/Services/SessionReconciler.php)
- [plugins/webkul/point-of-sale/src/Services/SessionWorkflow.php](plugins/webkul/point-of-sale/src/Services/SessionWorkflow.php)
- [plugins/webkul/point-of-sale/tests/Feature/Workflows/BootPayloadTest.php](plugins/webkul/point-of-sale/tests/Feature/Workflows/BootPayloadTest.php)
- [plugins/webkul/point-of-sale/tests/Feature/Workflows/CatalogTest.php](plugins/webkul/point-of-sale/tests/Feature/Workflows/CatalogTest.php)
- [plugins/webkul/point-of-sale/tests/Feature/Workflows/ConfigTest.php](plugins/webkul/point-of-sale/tests/Feature/Workflows/ConfigTest.php)
- [plugins/webkul/point-of-sale/tests/Feature/Workflows/OrderInvoicingTest.php](plugins/webkul/point-of-sale/tests/Feature/Workflows/OrderInvoicingTest.php)
- [plugins/webkul/point-of-sale/tests/Feature/Workflows/OrderTest.php](plugins/webkul/point-of-sale/tests/Feature/Workflows/OrderTest.php)
- [plugins/webkul/point-of-sale/tests/Feature/Workflows/SessionClosingEntryTest.php](plugins/webkul/point-of-sale/tests/Feature/Workflows/SessionClosingEntryTest.php)
- [plugins/webkul/point-of-sale/tests/Feature/Workflows/SessionTest.php](plugins/webkul/point-of-sale/tests/Feature/Workflows/SessionTest.php)

</details>



This page details the technical architecture and implementation of Point of Sale (POS) configurations, register setup, session workflows, payment methods, refunds, and order invoicing within the AureusERP `point-of-sale` plugin (`Webkul\PointOfSale`).

---

## 1. POS Configuration & Registers (`Config`)

The POS configuration subsystem manages terminal setups, operational options, accounting parameters, and inventory linkages. It centers around the `Config` model (`plugins/webkul/point-of-sale/src/Models/Config.php`) and is managed via Filament resources and schemas (`plugins/webkul/point-of-sale/src/Filament/Admin/Clusters/Configurations/Resources/ConfigResource/Schemas/ConfigForm.php`).

### Configuration Schema and Data Structure

Terminals are stored in the `pos_configs` table (`plugins/webkul/point-of-sale/database/migrations/2026_09_17_100002_create_pos_configs_table.php`). Each config record binds a warehouse (`warehouse_id`), operational receipts/returns types, journals (`journal_id`, `invoice_journal_id`, `cogs_journal_id`), accounts (`receivable_account_id`, `stock_output_account_id`, `balancing_account_id`), and payment methods via pivot tables (`pos_config_payment_methods`).

The `ConfigForm` structures configuration into vertical tabs:
- **Restaurant Mode**: Enables table management, split bills (`enable_split_bill`), early receipt printing (`enable_print_bill`), takeaway rules, and floor mappings (`plugins/webkul/point-of-sale/src/Filament/Admin/Clusters/Configurations/Resources/ConfigResource/Schemas/ConfigForm.php:74-127`).
- **Payment**: Configures payment methods, maximum cash discrepancy limits (`amount_authorized_diff`), cash rounding (`enable_cash_rounding`), and tips (`plugins/webkul/point-of-sale/src/Filament/Admin/Clusters/Configurations/Resources/ConfigResource/Schemas/ConfigForm.php:129-145`).
- **Accounting**: Defines session journals, closing entry breakdowns, fiscal positions, and COGS posting (`plugins/webkul/point-of-sale/resources/lang/en/filament/admin/clusters/configurations/resources/config.php:88-110`).

```mermaid
title "POS Configuration Entity and Schema Mapping"

graph TD
    A["ConfigModel<br/>plugins/webkul/point-of-sale/src/Models/Config.php"] --> B["ConfigForm<br/>...ConfigResource/Schemas/ConfigForm.php"]
    A --> C["ConfigMigration<br/>...create_pos_configs_table.php"]
    A --> D["ConfigTest<br/>...tests/Feature/Workflows/ConfigTest.php"]
    
    B --> E["RestaurantTab<br/>is_restaurant, floors"]
    B --> F["PaymentTab<br/>paymentMethods, rounding"]
    B --> G["AccountingTab<br/>journal_id, receivable_account_id"]
    
    C --> H[("pos_configs Table")]
    C --> I[("pos_config_payment_methods Table")]
```
*Sources: `plugins/webkul/point-of-sale/src/Models/Config.php:48-114`, `plugins/webkul/point-of-sale/src/Filament/Admin/Clusters/Configurations/Resources/ConfigResource/Schemas/ConfigForm.php:27-145`, `plugins/webkul/point-of-sale/tests/Feature/Workflows/ConfigTest.php:34-40`*

---

## 2. Session Workflow & Register Control

Register sessions manage the active operating state of a POS terminal. The session lifecycle transitions through distinct states managed by `SessionWorkflow` (`plugins/webkul/point-of-sale/src/Services/SessionWorkflow.php`) and monitored via the `Registers` page (`plugins/webkul/point-of-sale/src/Filament/Admin/Pages/Registers.php`) and `RegisterControls` Livewire component (`plugins/webkul/point-of-sale/src/Livewire/RegisterControls.php`).

### Session States (`SessionState`)

Sessions track progression using the `SessionState` enum:
1. `OPENING_CONTROL`: Initial state requiring a cash count check (`cash_balance_start`).
2. `OPENED`: Active till state where orders and cash movements are processed.
3. `CLOSING_CONTROL`: Requested closing state for counting drawer contents (`cash_balance_end_real`).
4. `CLOSED`: Finalized state generating the accounting journal entries.

```mermaid
title "Session Lifecycle and Register Control Architecture"

graph TD
    SF["SessionWorkflow<br/>plugins/webkul/point-of-sale/src/Services/SessionWorkflow.php"] -->|open| ST1["SessionState::OPENING_CONTROL"]
    ST1 -->|confirmOpeningControl| ST2["SessionState::OPENED"]
    ST2 -->|requestClosing| ST3["SessionState::CLOSING_CONTROL"]
    ST3 -->|close| ST4["SessionState::CLOSED"]
    
    RC["RegisterControls<br/>plugins/webkul/point-of-sale/src/Livewire/RegisterControls.php"] -->|confirmOpening| SF
    RP["RegistersPage<br/>plugins/webkul/point-of-sale/src/Filament/Admin/Pages/Registers.php"] -->|badgeFor| ST2
```
*Sources: `plugins/webkul/point-of-sale/src/Services/SessionWorkflow.php:30-131`, `plugins/webkul/point-of-sale/src/Livewire/RegisterControls.php:59-211`, `plugins/webkul/point-of-sale/src/Filament/Admin/Pages/Registers.php:70-137`*

### Opening and Closing Control Logic

When opening a register from the `Registers` admin view (`plugins/webkul/point-of-sale/src/Filament/Admin/Pages/Registers.php:169-197`), `PointOfSale::openSession($config)` evaluates preflight checks and instantiates a `Session`. 

The `RegisterControls` component handles physical cash counting via denomination bills (`getBills()`):
- `moneyDetailsTotal()` computes the sum of inputted cash denominations (`plugins/webkul/point-of-sale/src/Livewire/RegisterControls.php:140-149`).
- `confirmOpening()` calls `SessionWorkflow::confirmOpeningControl()` to set starting cash balance and transition the session to `OPENED` (`plugins/webkul/point-of-sale/src/Livewire/RegisterControls.php:193-211`).
- `close()` computes expected balances (`session->expectedCashBalance()`), records variances (`cash_difference`), and dispatches `SessionClosed` events (`plugins/webkul/point-of-sale/src/Services/SessionWorkflow.php:104-131`).

*Sources: `plugins/webkul/point-of-sale/src/Livewire/RegisterControls.php:116-211`, `plugins/webkul/point-of-sale/src/Services/SessionWorkflow.php:62-131`, `plugins/webkul/point-of-sale/src/Filament/Admin/Pages/Registers.php:169-197`*

---

## 3. Payment Methods & Terminals

Payment methods define how transactions are settled in the POS terminal. They are mapped to accounting journals and terminal integration protocols.

### Payment Method Architecture

- **Model**: `PaymentMethod` (`plugins/webkul/point-of-sale/src/Models/PaymentMethod.php`)
- **Form Schema**: `PaymentMethodForm` (`plugins/webkul/point-of-sale/src/Filament/Admin/Clusters/Configurations/Resources/PaymentMethodResource/Schemas/PaymentMethodForm.php`)
- **Table Listing**: `PaymentMethodsTable` (`plugins/webkul/point-of-sale/src/Filament/Admin/Clusters/Configurations/Resources/PaymentMethodResource/Tables/PaymentMethodsTable.php`)

Payment methods support types such as `CASH`, `BANK`, `CREDIT_CARD`, and `PAY_LATER`. When linked to a bank journal, an `outstanding_account_id` is required for reconciliation (`plugins/webkul/point-of-sale/src/Filament/Admin/Clusters/Configurations/Resources/PaymentMethodResource/Schemas/PaymentMethodForm.php:78-86`).

```mermaid
title "Payment Method and Journal Data Flow"

graph TD
    PM["PaymentMethodModel<br/>...src/Models/PaymentMethod.php"] --> PMF["PaymentMethodForm<br/>...PaymentMethodForm.php"]
    PM --> PMT["PaymentMethodsTable<br/>...PaymentMethodsTable.php"]
    
    PMF --> J["JournalModel<br/>Webkul\\Account\\Models\\Journal"]
    PMF --> ACCT["Accounts<br/>receivableAccount, outstandingAccount"]
    
    PM --> CFG["ConfigModel<br/>pos_config_payment_methods pivot"]
```
*Sources: `plugins/webkul/point-of-sale/src/Filament/Admin/Clusters/Configurations/Resources/PaymentMethodResource/Schemas/PaymentMethodForm.php:18-90`, `plugins/webkul/point-of-sale/src/Filament/Admin/Clusters/Configurations/Resources/PaymentMethodResource/Tables/PaymentMethodsTable.php:28-66`*

*Sources: `plugins/webkul/point-of-sale/src/Filament/Admin/Clusters/Configurations/Resources/PaymentMethodResource/Schemas/PaymentMethodForm.php:18-90`, `plugins/webkul/point-of-sale/src/Filament/Admin/Clusters/Configurations/Resources/PaymentMethodResource/Tables/PaymentMethodsTable.php:28-66`*

---

## 4. Refunds and Order Invoicing

### Order Invoicing Workflow

Completed POS orders can be invoiced either individually or aggregated during session closing. The `OrderWorkflow` and `SessionReconciler` coordinate invoice creation against the configured invoice journal (`invoice_journal_id`) and receivable accounts (`receivable_account_id`).

### Refund Processing

Refunds in the POS subsystem leverage the core financial refund engines (`MoveReversal` and `OUT_REFUND`/`IN_REFUND` types). When a return operation type (`return_operation_type_id`) is triggered on a terminal config, inventory movements are reversed, and credit notes are generated against the customer's account balance.

*Sources: `plugins/webkul/point-of-sale/src/Models/Config.php:96-104`, `plugins/webkul/point-of-sale/src/Services/SessionWorkflow.php:104-131`*

---

# Page: Restaurant Floors and Tables

# Restaurant Floors and Tables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/point-of-sale/resources/js/till/components/FloorPlanEditor.vue](plugins/webkul/point-of-sale/resources/js/till/components/FloorPlanEditor.vue)
- [plugins/webkul/point-of-sale/resources/js/till/components/FloorZoom.vue](plugins/webkul/point-of-sale/resources/js/till/components/FloorZoom.vue)
- [plugins/webkul/point-of-sale/resources/js/till/components/floor-canvas.js](plugins/webkul/point-of-sale/resources/js/till/components/floor-canvas.js)
- [plugins/webkul/point-of-sale/resources/lang/ar/filament/admin/clusters/orders/actions/refund-order.php](plugins/webkul/point-of-sale/resources/lang/ar/filament/admin/clusters/orders/actions/refund-order.php)
- [plugins/webkul/point-of-sale/resources/lang/ar/system.php](plugins/webkul/point-of-sale/resources/lang/ar/system.php)
- [plugins/webkul/point-of-sale/resources/lang/en/filament/admin/clusters/orders/actions/refund-order.php](plugins/webkul/point-of-sale/resources/lang/en/filament/admin/clusters/orders/actions/refund-order.php)
- [plugins/webkul/point-of-sale/resources/lang/en/system.php](plugins/webkul/point-of-sale/resources/lang/en/system.php)
- [plugins/webkul/point-of-sale/resources/lang/es/filament/admin/clusters/orders/actions/refund-order.php](plugins/webkul/point-of-sale/resources/lang/es/filament/admin/clusters/orders/actions/refund-order.php)
- [plugins/webkul/point-of-sale/resources/lang/es/system.php](plugins/webkul/point-of-sale/resources/lang/es/system.php)
- [plugins/webkul/point-of-sale/resources/lang/fr/filament/admin/clusters/orders/actions/refund-order.php](plugins/webkul/point-of-sale/resources/lang/fr/filament/admin/clusters/orders/actions/refund-order.php)
- [plugins/webkul/point-of-sale/resources/lang/fr/system.php](plugins/webkul/point-of-sale/resources/lang/fr/system.php)
- [plugins/webkul/point-of-sale/resources/lang/pt_BR/filament/admin/clusters/orders/actions/refund-order.php](plugins/webkul/point-of-sale/resources/lang/pt_BR/filament/admin/clusters/orders/actions/refund-order.php)
- [plugins/webkul/point-of-sale/resources/lang/pt_BR/system.php](plugins/webkul/point-of-sale/resources/lang/pt_BR/system.php)
- [plugins/webkul/point-of-sale/src/Filament/Admin/Clusters/Orders/Actions/RefundOrderAction.php](plugins/webkul/point-of-sale/src/Filament/Admin/Clusters/Orders/Actions/RefundOrderAction.php)

</details>



## Purpose and Scope

This page documents the restaurant floor and table management subsystem within the Point of Sale (POS) plugin of AureusERP. It covers the Vue.js-based interactive floor plan layout engine (`FloorPlanEditor.vue`), canvas transformations and viewport sizing (`floor-canvas.js`), zoom controls (`FloorZoom.vue`), table positioning workflows, guest tracking, and takeaway mode mechanics. The subsystem allows waitstaff and managers to visually arrange dining areas, assign orders to specific tables, track guest counts, and manage take-out orders seamlessly within the offline-first till application.

Sources:
- `plugins/webkul/point-of-sale/resources/js/till/components/FloorPlanEditor.vue` [plugins/webkul/point-of-sale/resources/js/till/components/FloorPlanEditor.vue:1-150]()
- `plugins/webkul/point-of-sale/resources/js/till/components/floor-canvas.js` [plugins/webkul/point-of-sale/resources/js/till/components/floor-canvas.js:1-135]()
- `plugins/webkul/point-of-sale/resources/js/till/components/FloorZoom.vue` [plugins/webkul/point-of-sale/resources/js/till/components/FloorZoom.vue:1-28]()

---

## Floor and Table Management Architecture

The restaurant module coordinates dining room layouts through reactive state synchronization injected via the `till` provider. Floor plans maintain attributes such as background colors, background images, dimensions, and collection of table items with positional and dimensional properties (`position_h`, `position_v`, `width`, `height`, `color`).

```mermaid
graph TD
    A["TillStateProvider"] -->|"inject('till')"| B["FloorPlanEditor.vue"]
    B -->|"uses"| C["floor-canvas.js"]
    B -->|"renders"| D["FloorZoom.vue"]
    C -->|"observes container"| E["ResizeObserver"]
    C -->|"computes scale & dimensions"| F["ViewportFrame"]
    B -->|"updates coordinates"| G["movePlanTable() / resizePlanTable()"]
```

Sources:
- `plugins/webkul/point-of-sale/resources/js/till/components/FloorPlanEditor.vue` [plugins/webkul/point-of-sale/resources/js/till/components/FloorPlanEditor.vue:1-107]()
- `plugins/webkul/point-of-sale/resources/js/till/components/floor-canvas.js` [plugins/webkul/point-of-sale/resources/js/till/components/floor-canvas.js:1-48]()

---

## FloorPlanEditor Canvas and Zoom Controls

The `FloorPlanEditor` component provides an interactive canvas where dining tables can be repositioned and resized via pointer events. It interacts with `useFloorCanvas` to handle viewport resizing, aspect ratio calculation, background image loading, and scaling constraints.

### Key Composables and Functions

- `useFloorCanvas(container, draft, tables, options)`: Manages container dimensions via a `ResizeObserver`, tracks background image natural dimensions, and calculates responsive scaling (`fitScale`, `scale`) [plugins/webkul/point-of-sale/resources/js/till/components/floor-canvas.js:9-135]().
- `startMove(event, table)`: Initiates table dragging when the primary mouse button is pressed and the plan is not locked, setting pointer capture and recording initial pointer coordinates [plugins/webkul/point-of-sale/resources/js/till/components/FloorPlanEditor.vue:86-107]().
- `startResize(event, table)`: Handles table resizing gestures independently of dragging [plugins/webkul/point-of-sale/resources/js/till/components/FloorPlanEditor.vue:109-128]().
- `track(event)`: Computes delta movement scaled by the current canvas zoom factor and calls `till.movePlanTable()` or `till.resizePlanTable()` [plugins/webkul/point-of-sale/resources/js/till/components/FloorPlanEditor.vue:130-143]().

```mermaid
sequenceDiagram
    participant User as "User Pointer"
    participant Editor as "FloorPlanEditor.vue"
    participant Canvas as "floor-canvas.js"
    participant Till as "till Store"

    User->>Editor: pointerdown (startMove)
    Editor->>Canvas: hold()
    Editor->>User: setPointerCapture()
    User->>Editor: pointermove (track)
    Editor->>Till: movePlanTable(key, newLeft, newTop)
    User->>Editor: pointerup (release)
    Editor->>Canvas: release()
```

Sources:
- `plugins/webkul/point-of-sale/resources/js/till/components/FloorPlanEditor.vue` [plugins/webkul/point-of-sale/resources/js/till/components/FloorPlanEditor.vue:1-150]()
- `plugins/webkul/point-of-sale/resources/js/till/components/floor-canvas.js` [plugins/webkul/point-of-sale/resources/js/till/components/floor-canvas.js:1-135]()
- `plugins/webkul/point-of-sale/resources/js/till/components/FloorZoom.vue` [plugins/webkul/point-of-sale/resources/js/till/components/FloorZoom.vue:1-28]()

---

## Floor Screen, Guest Tracking, and Takeaway Mode

The floor screen interfaces with active dining sessions, enabling waitstaff to monitor occupied tables, track guest counts per table, and switch between dine-in floor plans and takeaway (counter) modes.

### Validation and Integrity Checks

When tables are modified or sessions are closed, system validations verify that tables do not contain unresolved open orders:
- Tables with open orders trigger validation notices preventing deletion or premature session closure [plugins/webkul/point-of-sale/resources/lang/en/system.php:92-94]().
- Localization keys define messaging across multiple locales (English, Portuguese, French, Arabic, Spanish) ensuring consistency when tables or orders go missing during offline synchronization [plugins/webkul/point-of-sale/resources/lang/en/system.php:73-83]().

```mermaid
graph TD
    A["Floor Screen Selection"] -->|"Dine-In"| B["FloorPlanEditor Canvas"]
    A -->|"Takeaway"| C["Counter / Quick Sale Mode"]
    B -->|"Select Table"| D["Guest Tracking & Order Association"]
    D -->|"Open Orders Check"| E{"Has Open Orders?"}
    E -->|Yes| F["Block Table Removal / Warn User"]
    E -->|No| G["Allow Move / Delete / Close Session"]
```

Sources:
- `plugins/webkul/point-of-sale/resources/lang/en/system.php` [plugins/webkul/point-of-sale/resources/lang/en/system.php:73-94]()
- `plugins/webkul/point-of-sale/resources/lang/pt_BR/system.php` [plugins/webkul/point-of-sale/resources/lang/pt_BR/system.php:73-94]()
- `plugins/webkul/point-of-sale/resources/lang/fr/system.php` [plugins/webkul/point-of-sale/resources/lang/fr/system.php:73-94]()
- `plugins/webkul/point-of-sale/resources/lang/ar/system.php` [plugins/webkul/point-of-sale/resources/lang/ar/system.php:73-94]()
- `plugins/webkul/point-of-sale/resources/lang/es/system.php` [plugins/webkul/point-of-sale/resources/lang/es/system.php:73-94]()

---

# Page: CRM

# CRM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/crm/database/factories/LeadFactory.php](plugins/webkul/crm/database/factories/LeadFactory.php)
- [plugins/webkul/crm/resources/lang/ar/filament/clusters/sales/resources/activity.php](plugins/webkul/crm/resources/lang/ar/filament/clusters/sales/resources/activity.php)
- [plugins/webkul/crm/resources/lang/en/filament/clusters/sales/resources/activity.php](plugins/webkul/crm/resources/lang/en/filament/clusters/sales/resources/activity.php)
- [plugins/webkul/crm/resources/lang/es/filament/clusters/sales/resources/activity.php](plugins/webkul/crm/resources/lang/es/filament/clusters/sales/resources/activity.php)
- [plugins/webkul/crm/src/CRMServiceProvider.php](plugins/webkul/crm/src/CRMServiceProvider.php)
- [plugins/webkul/crm/src/Filament/Clusters/Configurations/Resources/TeamResource/Pages/ManageTeamMembers.php](plugins/webkul/crm/src/Filament/Clusters/Configurations/Resources/TeamResource/Pages/ManageTeamMembers.php)
- [plugins/webkul/crm/src/Filament/Clusters/Leads/Resources/LeadResource/Pages/ListLeads.php](plugins/webkul/crm/src/Filament/Clusters/Leads/Resources/LeadResource/Pages/ListLeads.php)
- [plugins/webkul/crm/src/Filament/Clusters/Reporting/Resources/ForecastResource.php](plugins/webkul/crm/src/Filament/Clusters/Reporting/Resources/ForecastResource.php)
- [plugins/webkul/crm/src/Filament/Clusters/Reporting/Resources/ForecastResource/Pages/ListForecast.php](plugins/webkul/crm/src/Filament/Clusters/Reporting/Resources/ForecastResource/Pages/ListForecast.php)
- [plugins/webkul/crm/src/Filament/Clusters/Sales/Resources/ActivityResource/Pages/ListActivities.php](plugins/webkul/crm/src/Filament/Clusters/Sales/Resources/ActivityResource/Pages/ListActivities.php)
- [plugins/webkul/crm/src/Filament/Clusters/Sales/Resources/CustomerResource/Pages/ListCustomers.php](plugins/webkul/crm/src/Filament/Clusters/Sales/Resources/CustomerResource/Pages/ListCustomers.php)
- [plugins/webkul/crm/src/Filament/Clusters/Sales/Resources/OpportunityResource/Pages/ListOpportunities.php](plugins/webkul/crm/src/Filament/Clusters/Sales/Resources/OpportunityResource/Pages/ListOpportunities.php)
- [plugins/webkul/crm/src/Filament/Clusters/Sales/Resources/QuotationResource/Pages/ListQuotations.php](plugins/webkul/crm/src/Filament/Clusters/Sales/Resources/QuotationResource/Pages/ListQuotations.php)
- [plugins/webkul/crm/src/Filament/Clusters/Sales/Resources/TeamResource/Tables/TeamsTable.php](plugins/webkul/crm/src/Filament/Clusters/Sales/Resources/TeamResource/Tables/TeamsTable.php)
- [plugins/webkul/crm/src/Filament/Concerns/IsCRMReportResource.php](plugins/webkul/crm/src/Filament/Concerns/IsCRMReportResource.php)
- [plugins/webkul/crm/src/Filament/Support/Reports/Dimension.php](plugins/webkul/crm/src/Filament/Support/Reports/Dimension.php)
- [plugins/webkul/crm/src/Filament/Support/Reports/Pages/ReportPage.php](plugins/webkul/crm/src/Filament/Support/Reports/Pages/ReportPage.php)
- [plugins/webkul/crm/src/Models/Lead.php](plugins/webkul/crm/src/Models/Lead.php)
- [plugins/webkul/crm/tests/Feature/Filament/Leads/LeadListLayoutTest.php](plugins/webkul/crm/tests/Feature/Filament/Leads/LeadListLayoutTest.php)
- [plugins/webkul/crm/tests/Feature/Filament/Reporting/ForecastKanbanTest.php](plugins/webkul/crm/tests/Feature/Filament/Reporting/ForecastKanbanTest.php)
- [plugins/webkul/crm/tests/Feature/Filament/Reporting/ReportEngineTest.php](plugins/webkul/crm/tests/Feature/Filament/Reporting/ReportEngineTest.php)
- [plugins/webkul/crm/tests/Feature/Filament/Reporting/ReportPagesTest.php](plugins/webkul/crm/tests/Feature/Filament/Reporting/ReportPagesTest.php)
- [plugins/webkul/crm/tests/Feature/Filament/Sales/CustomerListTest.php](plugins/webkul/crm/tests/Feature/Filament/Sales/CustomerListTest.php)
- [plugins/webkul/crm/tests/Feature/Filament/Sales/OpportunityKanbanTest.php](plugins/webkul/crm/tests/Feature/Filament/Sales/OpportunityKanbanTest.php)
- [plugins/webkul/crm/tests/Feature/Filament/Sales/QuotationBoardAndActionsTest.php](plugins/webkul/crm/tests/Feature/Filament/Sales/QuotationBoardAndActionsTest.php)
- [plugins/webkul/crm/tests/Feature/Filament/Sales/TeamResourceTest.php](plugins/webkul/crm/tests/Feature/Filament/Sales/TeamResourceTest.php)
- [plugins/webkul/crm/tests/Feature/Filament/SimilarLeads/SimilarLeadsTest.php](plugins/webkul/crm/tests/Feature/Filament/SimilarLeads/SimilarLeadsTest.php)
- [plugins/webkul/crm/tests/Helpers/CRMHelper.php](plugins/webkul/crm/tests/Helpers/CRMHelper.php)

</details>



## Purpose and Scope

The CRM plugin provides comprehensive customer relationship management capabilities within AureusERP, encompassing lead acquisition, opportunity tracking through customizable sales pipelines, sales team management, and analytical reporting. The core domain revolves around the `Lead` model (`[plugins/webkul/crm/src/Models/Lead.php:36-40]()`), which manages both unstructured inquiries (leads) and qualified sales deals (opportunities), orchestrating transitions, scoring, conversion, and chatter integration (`[plugins/webkul/crm/src/Models/Lead.php:13-14]()`). 

This parent page provides a high-level architectural overview of the CRM subsystem. Detailed technical specifications are organized into the following child pages:
- [Leads, Opportunities and Kanban](#13.1)
- [Sales Teams and CRM Reporting](#13.2)

---

## Architecture Overview

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Inquiries & Leads"]
        B["Qualified Opportunities"]
        C["Sales Pipelines & Kanban"]
        D["Sales Teams & Assignment"]
        E["Forecasts & Analytics"]
    end

    subgraph "Code Entity Space"
        F["Webkul\Crm\Models\Lead"]
        G["Webkul\Crm\Filament\Clusters\Leads\Resources\LeadResource\Pages\ListLeads"]
        H["Webkul\Crm\Filament\Clusters\Sales\Resources\OpportunityResource\Pages\ListOpportunities"]
        I["Webkul\Crm\Filament\Clusters\Configurations\Resources\TeamResource"]
        J["Webkul\Crm\Services\TeamMembership"]
        K["Webkul\Crm\Filament\Support\Reports\Pages\ReportPage"]
    end

    A --> F
    B --> F
    C --> G
    C --> H
    D --> I
    D --> J
    E --> K
```
*Figure 1: Mapping CRM business concepts to core PHP classes.*

Sources: `[plugins/webkul/crm/src/Models/Lead.php:36-40]`, `[plugins/webkul/crm/src/Filament/Clusters/Leads/Resources/LeadResource/Pages/ListLeads.php:39-41]`, `[plugins/webkul/crm/src/Filament/Clusters/Sales/Resources/OpportunityResource/Pages/ListOpportunities.php:43-50]`, `[plugins/webkul/crm/src/Filament/Clusters/Configurations/Resources/TeamResource/Pages/ManageTeamMembers.php:33-40]`, `[plugins/webkul/crm/src/Filament/Support/Reports/Pages/ReportPage.php:28-31]`

---

## 13.1 Leads, Opportunities and Kanban

Leads and opportunities are unified under a single underlying database structure (`crm_leads`) but distinguished by their `LeadType` enum (`[plugins/webkul/crm/src/Models/Lead.php:18]()`). The Filament interface exposes distinct resource pages such as `ListLeads` (`[plugins/webkul/crm/src/Filament/Clusters/Leads/Resources/LeadResource/Pages/ListLeads.php:39-41]()`) and `ListOpportunities` (`[plugins/webkul/crm/src/Filament/Clusters/Sales/Resources/OpportunityResource/Pages/ListOpportunities.php:43-50]()`), supporting multi-view layouts like Kanban boards, list tables, and summary graphs. 

Similar records detection mechanisms evaluate contact points (normalized email addresses, sanitized phone numbers, and company affiliations) to prevent duplicate data entry and support record consolidation via `LeadMerger`.

For deep technical details on the Lead model, Kanban column rendering, similar lead detection algorithms, and opportunity actions, see [Leads, Opportunities and Kanban](#13.1).

Sources: `[plugins/webkul/crm/src/Models/Lead.php:36-102]`, `[plugins/webkul/crm/src/Filament/Clusters/Leads/Resources/LeadResource/Pages/ListLeads.php:39-60]`, `[plugins/webkul/crm/src/Filament/Clusters/Sales/Resources/OpportunityResource/Pages/ListOpportunities.php:43-105]`

---

## 13.2 Sales Teams and CRM Reporting

Sales execution is structured around sales teams managed via `TeamResource` and its related manager pages like `ManageTeamMembers` (`[plugins/webkul/crm/src/Filament/Clusters/Configurations/Resources/TeamResource/Pages/ManageTeamMembers.php:33-40]()`). Teams encapsulate quota targets, membership configurations, and automated distribution rules handled by services like `TeamMembership` (`[plugins/webkul/crm/src/Filament/Clusters/Configurations/Resources/TeamResource/Pages/ManageTeamMembers.php:29]()`).

Analytical dashboards and reporting pages extend `ReportPage` (`[plugins/webkul/crm/src/Filament/Support/Reports/Pages/ReportPage.php:28-31]()`), providing dynamic aggregations for pipelines, forecasts, lead velocity, and activity metrics across configurable dimensions and timeframes.

For deep technical details on team management, lead assignment logic, and the reporting engine, see [Sales Teams and CRM Reporting](#13.2).

```mermaid
graph TD
    subgraph "Natural Language Space"
        L["Team Configuration"]
        M["Member Sync"]
        N["Report Engine"]
    end

    subgraph "Code Entity Space"
        O["Webkul\Crm\Filament\Clusters\Configurations\Resources\TeamResource"]
        P["Webkul\Crm\Services\TeamMembership"]
        Q["Webkul\Crm\Filament\Support\Reports\Pages\ReportPage"]
    end

    L --> O
    M --> P
    N --> Q
```
*Figure 2: Architectural components for Teams and Reporting.*

Sources: `[plugins/webkul/crm/src/Filament/Clusters/Configurations/Resources/TeamResource/Pages/ManageTeamMembers.php:29-40]`, `[plugins/webkul/crm/src/Filament/Support/Reports/Pages/ReportPage.php:28-31]`

---

# Page: Leads, Opportunities and Kanban

# Leads, Opportunities and Kanban

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/crm/.gitignore](plugins/webkul/crm/.gitignore)
- [plugins/webkul/crm/database/migrations/2026_10_28_000043_change_color_to_hex_on_crm_leads_table.php](plugins/webkul/crm/database/migrations/2026_10_28_000043_change_color_to_hex_on_crm_leads_table.php)
- [plugins/webkul/crm/resources/css/index.css](plugins/webkul/crm/resources/css/index.css)
- [plugins/webkul/crm/resources/dist/crm.css](plugins/webkul/crm/resources/dist/crm.css)
- [plugins/webkul/crm/resources/js/kanban-board.js](plugins/webkul/crm/resources/js/kanban-board.js)
- [plugins/webkul/crm/resources/lang/ar/filament/kanban.php](plugins/webkul/crm/resources/lang/ar/filament/kanban.php)
- [plugins/webkul/crm/resources/lang/ar/filament/similar-leads.php](plugins/webkul/crm/resources/lang/ar/filament/similar-leads.php)
- [plugins/webkul/crm/resources/lang/en/filament/kanban.php](plugins/webkul/crm/resources/lang/en/filament/kanban.php)
- [plugins/webkul/crm/resources/lang/en/filament/similar-leads.php](plugins/webkul/crm/resources/lang/en/filament/similar-leads.php)
- [plugins/webkul/crm/resources/lang/es/filament/kanban.php](plugins/webkul/crm/resources/lang/es/filament/kanban.php)
- [plugins/webkul/crm/resources/lang/es/filament/similar-leads.php](plugins/webkul/crm/resources/lang/es/filament/similar-leads.php)
- [plugins/webkul/crm/resources/lang/fr/filament/kanban.php](plugins/webkul/crm/resources/lang/fr/filament/kanban.php)
- [plugins/webkul/crm/resources/lang/fr/filament/similar-leads.php](plugins/webkul/crm/resources/lang/fr/filament/similar-leads.php)
- [plugins/webkul/crm/resources/lang/pt_BR/filament/kanban.php](plugins/webkul/crm/resources/lang/pt_BR/filament/kanban.php)
- [plugins/webkul/crm/resources/lang/pt_BR/filament/similar-leads.php](plugins/webkul/crm/resources/lang/pt_BR/filament/similar-leads.php)
- [plugins/webkul/crm/resources/views/filament/kanban/board.blade.php](plugins/webkul/crm/resources/views/filament/kanban/board.blade.php)
- [plugins/webkul/crm/src/Filament/Concerns/ManagesKanbanColumns.php](plugins/webkul/crm/src/Filament/Concerns/ManagesKanbanColumns.php)
- [plugins/webkul/crm/src/Filament/Concerns/ManagesOpportunityKanbanCards.php](plugins/webkul/crm/src/Filament/Concerns/ManagesOpportunityKanbanCards.php)
- [plugins/webkul/crm/src/Filament/Concerns/ShowsSimilarLeadsBoard.php](plugins/webkul/crm/src/Filament/Concerns/ShowsSimilarLeadsBoard.php)
- [plugins/webkul/crm/src/Filament/Support/KanbanCard.php](plugins/webkul/crm/src/Filament/Support/KanbanCard.php)
- [plugins/webkul/crm/src/Services/LeadMerger.php](plugins/webkul/crm/src/Services/LeadMerger.php)
- [plugins/webkul/crm/tests/Feature/Filament/Sales/ActivityKanbanColumnsTest.php](plugins/webkul/crm/tests/Feature/Filament/Sales/ActivityKanbanColumnsTest.php)
- [plugins/webkul/crm/tests/Feature/Filament/Sales/OpportunityActionsTest.php](plugins/webkul/crm/tests/Feature/Filament/Sales/OpportunityActionsTest.php)
- [plugins/webkul/crm/tests/Feature/Filament/Sales/OpportunityKanbanColumnsTest.php](plugins/webkul/crm/tests/Feature/Filament/Sales/OpportunityKanbanColumnsTest.php)
- [public/css/crm/crm.css](public/css/crm/crm.css)
- [public/js/crm/crm-kanban-board.js](public/js/crm/crm-kanban-board.js)
- [tests/e2e-pw/pages/07_crmManagement.ts](tests/e2e-pw/pages/07_crmManagement.ts)
- [tests/e2e-pw/tests/07_crm/01_crmPipelineKanban.spec.ts](tests/e2e-pw/tests/07_crm/01_crmPipelineKanban.spec.ts)
- [tests/e2e-pw/tests/07_crm/02_crmLeads.spec.ts](tests/e2e-pw/tests/07_crm/02_crmLeads.spec.ts)
- [tests/e2e-pw/tests/07_crm/03_crmOpportunities.spec.ts](tests/e2e-pw/tests/07_crm/03_crmOpportunities.spec.ts)
- [tests/e2e-pw/tests/07_crm/04_crmSalesTeams.spec.ts](tests/e2e-pw/tests/07_crm/04_crmSalesTeams.spec.ts)
- [tests/e2e-pw/tests/07_crm/05_crmSalesPages.spec.ts](tests/e2e-pw/tests/07_crm/05_crmSalesPages.spec.ts)
- [tests/e2e-pw/tests/07_crm/06_crmReporting.spec.ts](tests/e2e-pw/tests/07_crm/06_crmReporting.spec.ts)
- [tests/e2e-pw/tests/07_crm/07_crmConfigurations.spec.ts](tests/e2e-pw/tests/07_crm/07_crmConfigurations.spec.ts)

</details>



## Purpose and Scope
This document details the technical implementation of the AureusERP CRM plugin's lead management, Kanban board architecture, column management traits, duplicate lead detection, `LeadMerger` services, and opportunity actions. It serves developers seeking to understand or extend the CRM pipeline workflow.

---

## 1. The Lead Model and Pipeline Architecture
The CRM module organizes prospective sales through the `Lead` model, which can operate either as an un-qualified lead or an advanced opportunity mapped to pipeline stages (`Stage`). 

- **Leads vs. Opportunities:** Records share a unified schema where opportunities are distinguished by active stage assignments, expected revenue, and probabilities.
- **State Management:** Pipeline progression relies on custom Livewire components and Filament resource pages configured for multi-layout views (list, kanban, graph, grid).

Sources: 
- `tests/e2e-pw/pages/07_crmManagement.ts` [tests/e2e-pw/pages/07_crmManagement.ts:1-276]()
- `tests/e2e-pw/tests/07_crm/02_crmLeads.spec.ts` [tests/e2e-pw/tests/07_crm/02_crmLeads.spec.ts:1-61]()

---

## 2. Kanban Board Rendering and Column Management

The Kanban interface renders columns dynamically using custom Blade views (`plugins/webkul/crm/resources/views/filament/kanban/board.blade.php`), styled via Tailwind CSS definitions (`plugins/webkul/crm/resources/css/index.css`), and managed programmatically through the `ManagesKanbanColumns` trait.

### Column Management Trait (`ManagesKanbanColumns`)
The `ManagesKanbanColumns` trait provides abstract hooks and concrete Livewire actions for adding, editing, and deleting board columns (such as pipeline stages or activity types):

```php
trait ManagesKanbanColumns
{
    abstract public function canAddKanbanColumn(): bool;
    abstract public function getAddKanbanColumnLabel(): string;
    protected function storeKanbanColumn(mixed $name, array $attributes = []): ?string { ... }
    public function addKanbanColumnAction(): Action { ... }
    public function editKanbanColumnAction(): Action { ... }
    public function deleteKanbanColumnAction(): Action { ... }
}
```
*Cited from `plugins/webkul/crm/src/Filament/Concerns/ManagesKanbanColumns.php` [plugins/webkul/crm/src/Filament/Concerns/ManagesKanbanColumns.php:13-168]().*

### Board Rendering Data Flow
Columns enforce WIP (Work In Progress) limits, display item counts, and support dynamic color coding (`crm-kanban-column-*` and `crm-kanban-count-*`).

```mermaid
graph TD
    A["ListOpportunities Page"] -->|Uses| B["ManagesKanbanColumns Trait"]
    B -->|Renders| C["board.blade.php View"]
    C -->|Applies Styles| D["index.css Tailwind Rules"]
    B -->|Executes Action| E["Stage Model"]
    
    classDef default stroke:#000,fill:none;
```
**Figure 1:** *Natural Language to Code Entity Space: Kanban Board Rendering and Column Mutation Architecture.*

Sources:
- `plugins/webkul/crm/resources/views/filament/kanban/board.blade.php` [plugins/webkul/crm/resources/views/filament/kanban/board.blade.php:1-135]()
- `plugins/webkul/crm/src/Filament/Concerns/ManagesKanbanColumns.php` [plugins/webkul/crm/src/Filament/Concerns/ManagesKanbanColumns.php:1-198]()
- `plugins/webkul/crm/resources/css/index.css` [plugins/webkul/crm/resources/css/index.css:1-244]()

---

## 3. Similar Leads Detection and LeadMerger Service

To prevent data duplication, the CRM module pairs duplicate detection traits with a dedicated merging service.

- **Duplicate Detection (`ShowsSimilarLeadsBoard`):** Scans incoming records against existing email domains, phone numbers, or company names, rendering matching candidates inside a specialized review interface.
- **Merging Engine (`LeadMerger`):** Combines duplicate records by consolidating related activities, Chatter messages, and transactional line items into a singular master lead.

```mermaid
graph TD
    A["Incoming Lead Data"] -->|Evaluates Match| B["ShowsSimilarLeadsBoard Trait"]
    B -->|Identifies Duplicates| C["LeadMerger Service"]
    C -->|Consolidates Activities & Chatter| D["Master Lead Record"]
    C -->|Purges / Archives| E["Duplicate Lead Record"]

    classDef default stroke:#000,fill:none;
```
**Figure 2:** *Natural Language to Code Entity Space: Duplicate Lead Identification and Consolidation via LeadMerger.*

Sources:
- `plugins/webkul/crm/src/Filament/Concerns/ShowsSimilarLeadsBoard.php` []()
- `plugins/webkul/crm/src/Services/LeadMerger.php` []()

---

## 4. Opportunity Actions and Feature Testing

Opportunities support various lifecycle actions (such as marking as won/lost, scheduling next activities, or converting to quotations). 

### Automated Testing Coverage
Feature tests validate UI state transitions and permission boundaries for Kanban column manipulation:

```php
it('adds a stage from the board just before the won stage(s)', function () {
    actingAsStageColumnManager();
    CRMHelper::wonStage();

    Livewire::withQueryParams(['activeTableView' => 'default'])->test(ListOpportunities::class)
        ->call('addKanbanColumn', '  Negotiation (board test)  ')
        ->assertNotified(__('crm::filament/kanban.add-column.created', ['name' => 'Negotiation (board test)']));
});
```
*Cited from `plugins/webkul/crm/tests/Feature/Filament/Sales/OpportunityKanbanColumnsTest.php` [plugins/webkul/crm/tests/Feature/Filament/Sales/OpportunityKanbanColumnsTest.php:25-33].*

Sources:
- `plugins/webkul/crm/tests/Feature/Filament/Sales/OpportunityKanbanColumnsTest.php` [plugins/webkul/crm/tests/Feature/Filament/Sales/OpportunityKanbanColumnsTest.php:1-312]()
- `plugins/webkul/crm/tests/Feature/Filament/Sales/ActivityKanbanColumnsTest.php` [plugins/webkul/crm/tests/Feature/Filament/Sales/ActivityKanbanColumnsTest.php:1-256]()

---

# Page: Sales Teams and CRM Reporting

# Sales Teams and CRM Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/webkul/crm/database/factories/LeadFactory.php](plugins/webkul/crm/database/factories/LeadFactory.php)
- [plugins/webkul/crm/resources/lang/ar/filament/assignment.php](plugins/webkul/crm/resources/lang/ar/filament/assignment.php)
- [plugins/webkul/crm/resources/lang/ar/filament/clusters/sales/resources/activity.php](plugins/webkul/crm/resources/lang/ar/filament/clusters/sales/resources/activity.php)
- [plugins/webkul/crm/resources/lang/en/filament/assignment.php](plugins/webkul/crm/resources/lang/en/filament/assignment.php)
- [plugins/webkul/crm/resources/lang/en/filament/clusters/sales/resources/activity.php](plugins/webkul/crm/resources/lang/en/filament/clusters/sales/resources/activity.php)
- [plugins/webkul/crm/resources/lang/es/filament/assignment.php](plugins/webkul/crm/resources/lang/es/filament/assignment.php)
- [plugins/webkul/crm/resources/lang/es/filament/clusters/sales/resources/activity.php](plugins/webkul/crm/resources/lang/es/filament/clusters/sales/resources/activity.php)
- [plugins/webkul/crm/resources/lang/fr/filament/assignment.php](plugins/webkul/crm/resources/lang/fr/filament/assignment.php)
- [plugins/webkul/crm/resources/lang/pt_BR/filament/assignment.php](plugins/webkul/crm/resources/lang/pt_BR/filament/assignment.php)
- [plugins/webkul/crm/src/CRMServiceProvider.php](plugins/webkul/crm/src/CRMServiceProvider.php)
- [plugins/webkul/crm/src/Filament/Clusters/Configurations/Resources/TeamResource/Pages/CreateTeam.php](plugins/webkul/crm/src/Filament/Clusters/Configurations/Resources/TeamResource/Pages/CreateTeam.php)
- [plugins/webkul/crm/src/Filament/Clusters/Configurations/Resources/TeamResource/Pages/ManageTeamMembers.php](plugins/webkul/crm/src/Filament/Clusters/Configurations/Resources/TeamResource/Pages/ManageTeamMembers.php)
- [plugins/webkul/crm/src/Filament/Clusters/Leads/Resources/LeadResource/Pages/ListLeads.php](plugins/webkul/crm/src/Filament/Clusters/Leads/Resources/LeadResource/Pages/ListLeads.php)
- [plugins/webkul/crm/src/Filament/Clusters/Reporting/Resources/ForecastResource.php](plugins/webkul/crm/src/Filament/Clusters/Reporting/Resources/ForecastResource.php)
- [plugins/webkul/crm/src/Filament/Clusters/Reporting/Resources/ForecastResource/Pages/ListForecast.php](plugins/webkul/crm/src/Filament/Clusters/Reporting/Resources/ForecastResource/Pages/ListForecast.php)
- [plugins/webkul/crm/src/Filament/Clusters/Sales/Resources/ActivityResource/Pages/ListActivities.php](plugins/webkul/crm/src/Filament/Clusters/Sales/Resources/ActivityResource/Pages/ListActivities.php)
- [plugins/webkul/crm/src/Filament/Clusters/Sales/Resources/CustomerResource/Pages/ListCustomers.php](plugins/webkul/crm/src/Filament/Clusters/Sales/Resources/CustomerResource/Pages/ListCustomers.php)
- [plugins/webkul/crm/src/Filament/Clusters/Sales/Resources/OpportunityResource/Pages/ListOpportunities.php](plugins/webkul/crm/src/Filament/Clusters/Sales/Resources/OpportunityResource/Pages/ListOpportunities.php)
- [plugins/webkul/crm/src/Filament/Clusters/Sales/Resources/QuotationResource/Pages/ListQuotations.php](plugins/webkul/crm/src/Filament/Clusters/Sales/Resources/QuotationResource/Pages/ListQuotations.php)
- [plugins/webkul/crm/src/Filament/Clusters/Sales/Resources/TeamResource/Tables/TeamsTable.php](plugins/webkul/crm/src/Filament/Clusters/Sales/Resources/TeamResource/Tables/TeamsTable.php)
- [plugins/webkul/crm/src/Filament/Concerns/ConfirmsTeamMoves.php](plugins/webkul/crm/src/Filament/Concerns/ConfirmsTeamMoves.php)
- [plugins/webkul/crm/src/Filament/Concerns/IsCRMReportResource.php](plugins/webkul/crm/src/Filament/Concerns/IsCRMReportResource.php)
- [plugins/webkul/crm/src/Filament/Support/Reports/Dimension.php](plugins/webkul/crm/src/Filament/Support/Reports/Dimension.php)
- [plugins/webkul/crm/src/Filament/Support/Reports/Pages/ReportPage.php](plugins/webkul/crm/src/Filament/Support/Reports/Pages/ReportPage.php)
- [plugins/webkul/crm/src/Models/Lead.php](plugins/webkul/crm/src/Models/Lead.php)
- [plugins/webkul/crm/src/Services/TeamMembership.php](plugins/webkul/crm/src/Services/TeamMembership.php)
- [plugins/webkul/crm/tests/Feature/Filament/Configurations/SalesTeamFormTest.php](plugins/webkul/crm/tests/Feature/Filament/Configurations/SalesTeamFormTest.php)
- [plugins/webkul/crm/tests/Feature/Filament/Leads/LeadListLayoutTest.php](plugins/webkul/crm/tests/Feature/Filament/Leads/LeadListLayoutTest.php)
- [plugins/webkul/crm/tests/Feature/Filament/Reporting/ForecastKanbanTest.php](plugins/webkul/crm/tests/Feature/Filament/Reporting/ForecastKanbanTest.php)
- [plugins/webkul/crm/tests/Feature/Filament/Reporting/ReportEngineTest.php](plugins/webkul/crm/tests/Feature/Filament/Reporting/ReportEngineTest.php)
- [plugins/webkul/crm/tests/Feature/Filament/Reporting/ReportPagesTest.php](plugins/webkul/crm/tests/Feature/Filament/Reporting/ReportPagesTest.php)
- [plugins/webkul/crm/tests/Feature/Filament/Sales/CustomerListTest.php](plugins/webkul/crm/tests/Feature/Filament/Sales/CustomerListTest.php)
- [plugins/webkul/crm/tests/Feature/Filament/Sales/OpportunityKanbanTest.php](plugins/webkul/crm/tests/Feature/Filament/Sales/OpportunityKanbanTest.php)
- [plugins/webkul/crm/tests/Feature/Filament/Sales/QuotationBoardAndActionsTest.php](plugins/webkul/crm/tests/Feature/Filament/Sales/QuotationBoardAndActionsTest.php)
- [plugins/webkul/crm/tests/Feature/Filament/Sales/TeamResourceTest.php](plugins/webkul/crm/tests/Feature/Filament/Sales/TeamResourceTest.php)
- [plugins/webkul/crm/tests/Feature/Filament/SimilarLeads/SimilarLeadsTest.php](plugins/webkul/crm/tests/Feature/Filament/SimilarLeads/SimilarLeadsTest.php)
- [plugins/webkul/crm/tests/Helpers/CRMHelper.php](plugins/webkul/crm/tests/Helpers/CRMHelper.php)

</details>



## Purpose and Scope

This document details the technical implementation of sales team management, membership synchronization, automated lead assignment rules, forecast planning resources, and the core reporting engine within the CRM plugin of AureusERP. It covers data structures, service classes, Filament resources, and report processing logic.

---

## 1. Sales Teams Architecture and Membership

Sales teams organize users, manage workloads, and scope pipeline opportunities across companies. The configuration cluster provides `TeamResource` to manage team records, while `ManageTeamMembers` handles personnel allocations and rule-based assignment parameters.

Team memberships are synchronized via the `TeamMembership` service class, which evaluates user roles, active statuses, and domain assignment rules against incoming leads or opportunities. Team members specify maximum workload capacities (`assignment_max`), opt-out flags (`assignment_optout`), and filtering domains (`assignment_domain`).

```mermaid
graph TD
    subgraph "Code Entity Space"
        TR["TeamResource"]
        MTM["ManageTeamMembers"]
        TM["TeamMembership"]
        TeamModel["Team"]
        MemberModel["TeamMember"]
        
        TR -->|manages| TeamModel
        MTM -->|manages relation| MemberModel
        TM -->|syncs records| MemberModel
        TeamModel -->|has many| MemberModel
    end
    
    subgraph "Natural Language Space"
        A["Team Configuration UI"] -->|CRUD| B["Sales Teams"]
        B -->|Contains| C["Team Members"]
        C -->|Evaluates Limits| D["Lead Assignment"]
    end

    TR -.-> A
    TeamModel -.-> B
    MemberModel -.-> C
    TM -.-> D
```
*Diagram 1: Code-entity mapping for Sales Team configuration and membership synchronization.*

### Key Classes and Operations
* **`TeamResource`**: Defines the configuration resource layout for team entities within the CRM configuration cluster (`plugins/webkul/crm/tests/Feature/Filament/Configurations/SalesTeamFormTest.php`).
* **`ManageTeamMembers`**: Implements `ManageRelatedRecords` to manage team personnel, rendering user avatars, email, phone, and lead limits (`plugins/webkul/crm/src/Filament/Clusters/Configurations/Resources/TeamResource/Pages/ManageTeamMembers.php`).
* **`TeamMembership`**: Coordinates synchronization rules for team membership records upon page mount or team modifications (`plugins/webkul/crm/src/Services/TeamMembership.php`).

Sources:
- `plugins/webkul/crm/tests/Feature/Filament/Configurations/SalesTeamFormTest.php:1-161`
- `plugins/webkul/crm/src/Filament/Clusters/Configurations/Resources/TeamResource/Pages/ManageTeamMembers.php:1-158`

---

## 2. Lead Assignment Rules and Configuration

Automated lead assignment routes incoming leads or opportunities to available team members based on capacity limits, domain filters, and multi-team constraints.

The global configuration parameters are stored via `CRMSettings`, dictating whether rule-based assignment (`use_auto_assignment`) and multi-team memberships (`multi_teams`) are enabled. When a lead enters the system, the routing logic checks each member's assignment ceiling (`assignment_max`), current monthly assigned count (`leadsAssignedLastMonth`), and domain matching (`assignment_domain`).

```
[Lead Creation] -> [CRMSettings Check] -> [Rule Evaluation]
                                                |
          +-------------------------------------+
          v
[Check assignment_max] -> [Check assignment_optout] -> [Assign to User]
```

### Filtering and Team Scoping
Sales team pipelines filter opportunities by injecting query builder rules. For example, `ListOpportunities` parses query string parameters to dynamically apply team-based constraints (`plugins/webkul/crm/src/Filament/Clusters/Sales/Resources/OpportunityResource/Pages/ListOpportunities.php`):

```php
if ($teamId = request()->integer('team')) {
    $this->activeTableView ??= 'my_pipeline';
    $this->tableFilters = [
        'queryBuilder' => [
            'rules' => [
                'team' => LeadTableFilters::teamRule($teamId),
            ],
        ],
    ];
}
```

Sources:
- `plugins/webkul/crm/tests/Feature/Filament/Configurations/SalesTeamFormTest.php:41-58`
- `plugins/webkul/crm/src/Filament/Clusters/Sales/Resources/OpportunityResource/Pages/ListOpportunities.php:62-77`

---

## 3. Forecast Resource and Pipeline Planning

The forecast reporting cluster provides structured visibility into expected deal closings over time. `ForecastResource` coordinates the `ListForecast` page, rendering a Kanban-style board structured by monthly closing dates.

### Kanban Board Layout and Aggregation
The forecast board groups opportunities by expected closing month (`expected_closing_date`). Un-dated opportunities are placed in a dedicated `'none'` initial column, while subsequent columns represent chronological monthly buckets (`YYYY-MM`).

```mermaid
graph TD
    subgraph "Code Entity Space"
        FR["ForecastResource"]
        LF["ListForecast"]
        FRpt["ForecastReport"]
        Dim["Dimension"]
        
        FR -->|registers page| LF
        LF -->|uses report engine| FRpt
        FRpt -->|uses dimensions| Dim
    end
    
    subgraph "Natural Language Space"
        A["Forecast Cluster"] -->|Index Page| B["Monthly Kanban Board"]
        B -->|Columns| C["Expected Closing Dates"]
        C -->|Calculates| D["Prorated Revenue"]
    end

    FR -.-> A
    LF -.-> B
    Dim -.-> C
    FRpt -.-> D
```
*Diagram 2: Code-entity mapping for the Forecast Resource and reporting structures.*

### Key Forecast Logic
* **Column Generation**: `ListForecast` evaluates the date range of existing opportunities, appending the current month and the next three upcoming months by default (`plugins/webkul/crm/tests/Feature/Filament/Reporting/ForecastKanbanTest.php`).
* **Column Coloring**: Highlights the current month column using primary coloring while past or distant future columns default to gray states.
* **Filtering Controls**: Provides saved preset views (`default`, `open`, `won`, `lost`) to filter deals by pipeline outcome.

Sources:
- `plugins/webkul/crm/tests/Feature/Filament/Reporting/ForecastKanbanTest.php:1-179`
- `plugins/webkul/crm/src/Filament/Clusters/Reporting/Resources/ForecastResource.php`

---

## 4. CRM Report Engine and Report Pages

The reporting engine powers the analytics cluster (`ForecastResource`, `PipelineAnalysisResource`, `LeadAnalysisResource`, `ActivityAnalysisResource`). It unifies data querying, metric calculations, dimensions, and layout toggling between lists and graphical charts.

### Base Architecture (`ReportPage`)
The `ReportPage` abstract class extends Filament's `ListRecords` to provide shared reporting capabilities (`plugins/webkul/crm/src/Filament/Support/Reports/Pages/ReportPage.php`):

```php
abstract class ReportPage extends ListRecords
{
    use HasCRMClusterNavigation, HasCRMTableViews, HasViewLayouts;

    #[Session]
    public ?string $graphMeasure = null;

    #[Session]
    public ?string $graphSplitBy = null;
    
    // ...
}
```

### Measures and Dimensions
* **Measures**: Define aggregation functions and formatting rules (e.g., `count`, `expected_revenue`, `prorated_revenue`, `probability`, `days_to_assign`).
* **Dimensions**: Group records by specific attributes such as stage, salesperson, sales team, or creation month.
* **SQL Expression Handlers (`Sql`)**: Provide database-agnostic expression helpers (e.g., `Sql::text()`) to ensure compatibility across MySQL and PostgreSQL when grouping by relational columns (`plugins/webkul/crm/tests/Feature/Filament/Sales/OpportunityKanbanTest.php`).

### View Layout Switching
Report pages support multiple view layouts (`ViewLayout::GRAPH`, `ViewLayout::LIST`, `ViewLayout::KANBAN`). In `ViewLayout::GRAPH`, the table layout disables pagination and record actions, embedding a `ReportChart` instance into the empty state container (`plugins/webkul/crm/src/Filament/Support/Reports/Pages/ReportPage.php`).

Sources:
- `plugins/webkul/crm/tests/Feature/Filament/Reporting/ReportEngineTest.php:1-116`
- `plugins/webkul/crm/src/Filament/Support/Reports/Pages/ReportPage.php:28-123`
- `plugins/webkul/crm/tests/Feature/Filament/Sales/OpportunityKanbanTest.php:173-178`

---

# Page: Projects, Timesheets and Website

# Projects, Timesheets and Website

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.pgtest](.env.pgtest)
- [plugins/webkul/accounts/src/Models/MoveReversal.php](plugins/webkul/accounts/src/Models/MoveReversal.php)
- [plugins/webkul/analytics/src/Models/Record.php](plugins/webkul/analytics/src/Models/Record.php)
- [plugins/webkul/barcode/README.md](plugins/webkul/barcode/README.md)
- [plugins/webkul/barcode/src/Http/Middleware/Authenticate.php](plugins/webkul/barcode/src/Http/Middleware/Authenticate.php)
- [plugins/webkul/barcode/src/Http/Responses/LoginResponse.php](plugins/webkul/barcode/src/Http/Responses/LoginResponse.php)
- [plugins/webkul/blogs/database/migrations/2025_09_03_070414_alter_blogs_posts_table.php](plugins/webkul/blogs/database/migrations/2025_09_03_070414_alter_blogs_posts_table.php)
- [plugins/webkul/blogs/database/migrations/2026_08_13_000002_make_blogs_posts_translatable.php](plugins/webkul/blogs/database/migrations/2026_08_13_000002_make_blogs_posts_translatable.php)
- [plugins/webkul/blogs/database/migrations/2026_08_19_000001_make_blogs_categories_translatable.php](plugins/webkul/blogs/database/migrations/2026_08_19_000001_make_blogs_categories_translatable.php)
- [plugins/webkul/blogs/src/BlogServiceProvider.php](plugins/webkul/blogs/src/BlogServiceProvider.php)
- [plugins/webkul/blogs/src/Models/Category.php](plugins/webkul/blogs/src/Models/Category.php)
- [plugins/webkul/blogs/src/Models/Post.php](plugins/webkul/blogs/src/Models/Post.php)
- [plugins/webkul/blogs/src/Models/Tag.php](plugins/webkul/blogs/src/Models/Tag.php)
- [plugins/webkul/projects/src/Models/Milestone.php](plugins/webkul/projects/src/Models/Milestone.php)
- [plugins/webkul/projects/src/Models/Project.php](plugins/webkul/projects/src/Models/Project.php)
- [plugins/webkul/projects/src/Models/ProjectStage.php](plugins/webkul/projects/src/Models/ProjectStage.php)
- [plugins/webkul/projects/src/Models/Tag.php](plugins/webkul/projects/src/Models/Tag.php)
- [plugins/webkul/projects/src/Models/Task.php](plugins/webkul/projects/src/Models/Task.php)
- [plugins/webkul/projects/src/Models/TaskStage.php](plugins/webkul/projects/src/Models/TaskStage.php)
- [plugins/webkul/support/src/Filament/Concerns/TranslatableManageRecords.php](plugins/webkul/support/src/Filament/Concerns/TranslatableManageRecords.php)
- [plugins/webkul/support/src/Filament/TranslatableContentDriver.php](plugins/webkul/support/src/Filament/TranslatableContentDriver.php)
- [plugins/webkul/timesheets/src/TimesheetServiceProvider.php](plugins/webkul/timesheets/src/TimesheetServiceProvider.php)
- [plugins/webkul/website/database/migrations/2026_08_13_000001_make_website_pages_translatable.php](plugins/webkul/website/database/migrations/2026_08_13_000001_make_website_pages_translatable.php)
- [plugins/webkul/website/src/Http/Responses/LogoutResponse.php](plugins/webkul/website/src/Http/Responses/LogoutResponse.php)
- [plugins/webkul/website/src/Models/Page.php](plugins/webkul/website/src/Models/Page.php)
- [plugins/webkul/website/src/Models/Partner.php](plugins/webkul/website/src/Models/Partner.php)
- [plugins/webkul/website/src/WebsiteServiceProvider.php](plugins/webkul/website/src/WebsiteServiceProvider.php)

</details>



This page provides a high-level overview of the AureusERP supporting operational modules: project and task management, timesheets, website pages, blog publishing, and the customer portal interface. These modules integrate with core enterprise data (such as partners, employees, and users) to deliver collaborative project tracking and external web presence capabilities.

For full implementation details, see the child pages:
- [Projects and Tasks](#14.1) — Document ProjectResource and TaskResource, stages, milestones, tags, timesheets and project dashboard widgets
- [Website, Blogs and Customer Portal](#14.2) — Explain the customer Filament panel, portal access contributions, website pages and blog posts/categories (translatable), and website dashboard widgets

---

## 14.1 Projects, Tasks and Timesheets Overview

The project management module centers around the `Project` model [plugins/webkul/projects/src/Models/Project.php:26-198]() and `Task` model [plugins/webkul/projects/src/Models/Task.php:27-209](), enabling organizations to structure work into distinct stages [plugins/webkul/projects/src/Models/ProjectStage.php:19-78](), track allocated versus effective hours, and manage milestones. Projects can enforce permissions via ownership scopes and associate with specific company records through multi-tenancy traits (`BelongsToCompany`).

Timesheets tie directly into tasks and projects to capture work duration and labor hours. For deep technical documentation on resource schemas, task kanban boards, milestones, and timesheet logging, refer to [Projects and Tasks](#14.1).

Diagram: Project and Task Model Relationships

```mermaid
graph TD
    ProjectStage["ProjectStage (plugins/webkul/projects/src/Models/ProjectStage.php)"] -->|hasMany| Project["Project (plugins/webkul/projects/src/Models/Project.php)"]
    Project -->|hasMany| Task["Task (plugins/webkul/projects/src/Models/Task.php)"]
    Task -->|hasMany| Timesheet["Timesheet (plugins/webkul/projects/src/Models/Task.php)"]
    Task -->|belongsTo| Milestone["Milestone (plugins/webkul/projects/src/Models/Task.php)"]
```

Sources: [plugins/webkul/projects/src/Models/Project.php:1-198](), [plugins/webkul/projects/src/Models/Task.php:1-209](), [plugins/webkul/projects/src/Models/ProjectStage.php:1-78]()

---

## 14.2 Website, Blogs and Customer Portal Overview

The website and blog subsystems supply content management and customer-facing portal features. Managed through service providers like `WebsiteServiceProvider` [plugins/webkul/website/src/WebsiteServiceProvider.php:25-121]() and `BlogServiceProvider` [plugins/webkul/blogs/src/BlogServiceProvider.php:13-62](), the platform supports translatable database content for web pages (`Page`) [plugins/webkul/website/src/Models/Page.php:15-70]() and blog posts (`Post`) [plugins/webkul/blogs/src/Models/Post.php:18-135]() grouped by categories (`Category`) [plugins/webkul/blogs/src/Models/Category.php:17-74]().

Additionally, the customer panel provides authenticated portal access for external partners to view orders, invoices, and project statuses. For complete details on portal routing, translation handling via Spatie translatable traits, and content schemas, refer to [Website, Blogs and Customer Portal](#14.2).

Diagram: Website and Blog Architecture Entities

```mermaid
graph TD
    WebsiteServiceProvider["WebsiteServiceProvider (plugins/webkul/website/src/WebsiteServiceProvider.php)"] -->|registers| Page["Page (plugins/webkul/website/src/Models/Page.php)"]
    BlogServiceProvider["BlogServiceProvider (plugins/webkul/blogs/src/BlogServiceProvider.php)"] -->|registers| Post["Post (plugins/webkul/blogs/src/Models/Post.php)"]
    Category["Category (plugins/webkul/blogs/src/Models/Category.php)"] -->|hasMany| Post
```

Sources: [plugins/webkul/website/src/WebsiteServiceProvider.php:1-121](), [plugins/webkul/blogs/src/BlogServiceProvider.php:1-62](), [plugins/webkul/website/src/Models/Page.php:1-70](), [plugins/webkul/blogs/src/Models/Post.php:1-135](), [plugins/webkul/blogs/src/Models/Category.php:1-74]()

---

# Page: Projects and Tasks

# Projects and Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [config/database.php](config/database.php)
- [plugins/webkul/accounts/src/Models/MoveReversal.php](plugins/webkul/accounts/src/Models/MoveReversal.php)
- [plugins/webkul/analytics/src/Models/Record.php](plugins/webkul/analytics/src/Models/Record.php)
- [plugins/webkul/blogs/src/Models/Category.php](plugins/webkul/blogs/src/Models/Category.php)
- [plugins/webkul/blogs/src/Models/Post.php](plugins/webkul/blogs/src/Models/Post.php)
- [plugins/webkul/blogs/src/Models/Tag.php](plugins/webkul/blogs/src/Models/Tag.php)
- [plugins/webkul/inventories/database/migrations/2026_07_21_130000_provision_company_virtual_locations.php](plugins/webkul/inventories/database/migrations/2026_07_21_130000_provision_company_virtual_locations.php)
- [plugins/webkul/inventories/database/seeders/LocationSeeder.php](plugins/webkul/inventories/database/seeders/LocationSeeder.php)
- [plugins/webkul/inventories/src/Observers/CompanyObserver.php](plugins/webkul/inventories/src/Observers/CompanyObserver.php)
- [plugins/webkul/inventories/src/Services/CompanyLocationProvisioner.php](plugins/webkul/inventories/src/Services/CompanyLocationProvisioner.php)
- [plugins/webkul/partners/src/Models/Bank.php](plugins/webkul/partners/src/Models/Bank.php)
- [plugins/webkul/projects/src/Enums/TaskState.php](plugins/webkul/projects/src/Enums/TaskState.php)
- [plugins/webkul/projects/src/Filament/Pages/Dashboard.php](plugins/webkul/projects/src/Filament/Pages/Dashboard.php)
- [plugins/webkul/projects/src/Filament/Widgets/StatsOverviewWidget.php](plugins/webkul/projects/src/Filament/Widgets/StatsOverviewWidget.php)
- [plugins/webkul/projects/src/Filament/Widgets/TaskByStageChart.php](plugins/webkul/projects/src/Filament/Widgets/TaskByStageChart.php)
- [plugins/webkul/projects/src/Filament/Widgets/TaskByStateChart.php](plugins/webkul/projects/src/Filament/Widgets/TaskByStateChart.php)
- [plugins/webkul/projects/src/Filament/Widgets/TopAssigneesWidget.php](plugins/webkul/projects/src/Filament/Widgets/TopAssigneesWidget.php)
- [plugins/webkul/projects/src/Filament/Widgets/TopProjectsWidget.php](plugins/webkul/projects/src/Filament/Widgets/TopProjectsWidget.php)
- [plugins/webkul/projects/src/Models/ActivityPlan.php](plugins/webkul/projects/src/Models/ActivityPlan.php)
- [plugins/webkul/projects/src/Models/Milestone.php](plugins/webkul/projects/src/Models/Milestone.php)
- [plugins/webkul/projects/src/Models/Project.php](plugins/webkul/projects/src/Models/Project.php)
- [plugins/webkul/projects/src/Models/ProjectStage.php](plugins/webkul/projects/src/Models/ProjectStage.php)
- [plugins/webkul/projects/src/Models/Tag.php](plugins/webkul/projects/src/Models/Tag.php)
- [plugins/webkul/projects/src/Models/Task.php](plugins/webkul/projects/src/Models/Task.php)
- [plugins/webkul/projects/src/Models/TaskStage.php](plugins/webkul/projects/src/Models/TaskStage.php)
- [plugins/webkul/projects/src/Policies/ActivityPlanPolicy.php](plugins/webkul/projects/src/Policies/ActivityPlanPolicy.php)
- [plugins/webkul/recruitments/src/Filament/Pages/Recruitments.php](plugins/webkul/recruitments/src/Filament/Pages/Recruitments.php)
- [plugins/webkul/recruitments/src/Filament/Widgets/ApplicantChartWidget.php](plugins/webkul/recruitments/src/Filament/Widgets/ApplicantChartWidget.php)
- [plugins/webkul/recruitments/src/Filament/Widgets/JobPositionStatsWidget.php](plugins/webkul/recruitments/src/Filament/Widgets/JobPositionStatsWidget.php)
- [plugins/webkul/recruitments/src/Models/Applicant.php](plugins/webkul/recruitments/src/Models/Applicant.php)
- [plugins/webkul/recruitments/src/Models/CandidateSkill.php](plugins/webkul/recruitments/src/Models/CandidateSkill.php)
- [plugins/webkul/time-off/resources/lang/en/filament/clusters/configurations/resources/leave-type.php](plugins/webkul/time-off/resources/lang/en/filament/clusters/configurations/resources/leave-type.php)
- [plugins/webkul/time-off/resources/lang/en/filament/clusters/configurations/resources/mandatory-days.php](plugins/webkul/time-off/resources/lang/en/filament/clusters/configurations/resources/mandatory-days.php)
- [plugins/webkul/time-off/src/Filament/Clusters/Configurations/Resources/LeaveTypeResource.php](plugins/webkul/time-off/src/Filament/Clusters/Configurations/Resources/LeaveTypeResource.php)
- [plugins/webkul/time-off/src/Filament/Clusters/Configurations/Resources/PublicHolidayResource.php](plugins/webkul/time-off/src/Filament/Clusters/Configurations/Resources/PublicHolidayResource.php)
- [plugins/webkul/time-off/src/Filament/Clusters/Management/Resources/AllocationResource.php](plugins/webkul/time-off/src/Filament/Clusters/Management/Resources/AllocationResource.php)
- [plugins/webkul/time-off/src/Filament/Clusters/MyTime/Resources/MyAllocationResource.php](plugins/webkul/time-off/src/Filament/Clusters/MyTime/Resources/MyAllocationResource.php)
- [plugins/webkul/time-off/src/Traits/LeaveAccrualPlan.php](plugins/webkul/time-off/src/Traits/LeaveAccrualPlan.php)
- [plugins/webkul/timesheets/src/Filament/Resources/TimesheetResource.php](plugins/webkul/timesheets/src/Filament/Resources/TimesheetResource.php)
- [plugins/webkul/timesheets/src/Models/Timesheet.php](plugins/webkul/timesheets/src/Models/Timesheet.php)
- [plugins/webkul/timesheets/src/Policies/TimesheetPolicy.php](plugins/webkul/timesheets/src/Policies/TimesheetPolicy.php)
- [plugins/webkul/website/src/Models/Page.php](plugins/webkul/website/src/Models/Page.php)

</details>



## Purpose and Scope
The Projects and Tasks subsystem (`Webkul\Project`) provides comprehensive project management capabilities within AureusERP. It handles the lifecycle of projects, granular task distribution, task stages, milestones, tag management, timesheet integration, and operational analytics via dedicated Filament dashboard widgets. This document details the underlying Eloquent models, Filament resource implementations, architectural data flows, and analytical widgets.

Sources:
- `plugins/webkul/projects/src/Models/Task.php`
- `plugins/webkul/projects/src/Filament/Pages/Dashboard.php`

---

## Core Data Models: Project and Task

The subsystem revolves around the `Project` and `Task` models, which establish relationships with partners, users, companies, milestones, and timesheets. 

The `Task` model (`plugins/webkul/projects/src/Models/Task.php`) implements `Sortable` via `SortableTrait`, supports soft deletes (`SoftDeletes`), activity logging (`HasLogActivity`), chatter (`HasChatter`), custom fields (`HasCustomFields`), and ownership scope (`HasOwnershipScope`).

```mermaid
graph TD
    ProjectModel["Project (plugins/webkul/projects/src/Models/Project.php)"] -->|hasMany| TaskModel["Task (plugins/webkul/projects/src/Models/Task.php)"]
    ProjectModel -->|hasMany| ProjectStageModel["ProjectStage"]
    TaskModel -->|belongsTo| TaskStageModel["TaskStage"]
    TaskModel -->|belongsTo| MilestoneModel["Milestone"]
    TaskModel -->|belongsToMany| TagModel["Tag"]
    TaskModel -->|hasMany| TimesheetModel["Timesheet (plugins/webkul/timesheets/src/Models/Timesheet.php)"]
    TaskModel -->|belongsToMany| UserModel["User (Webkul\Security\Models\User)"]
    TaskModel -->|belongsTo| PartnerModel["Partner (Webkul\Partner\Models\Partner)"]

    subclassDef code fill:#fff,stroke:#333,stroke-width:1px;
    class ProjectModel,TaskModel,TimesheetModel code;
```
*Figure 1: Entity Relationship Mapping for Projects and Tasks*

Sources:
- `plugins/webkul/projects/src/Models/Task.php`

---

## Task Lifecycle and Boot Logic

Tasks automatically capture context upon creation and synchronization. The `Task::boot()` method handles the automatic assignment of the creator ID (`creator_id`) from the authenticated user and resolves the company scope (`company_id`) by inspecting the parent `Project` model (bypassing global scopes if necessary) or falling back to the current active company context (`current_company_id()`). Furthermore, updates to a `Task` cascade property adjustments down to associated `Timesheet` records (`plugins/webkul/projects/src/Models/Task.php`).

```mermaid
sequenceDiagram
    participant User as Auth::user()
    participant Task as Task::class
    participant Project as Project::class
    participant DB as Database

    User->>Task: create(attributes)
    Task->>Task: static::creating callback triggered
    Task->>Project: find project_id (without CompanyScope)
    Project-->>Task: return Project instance
    Task->>Task: set company_id or fallback to current_company_id()
    Task->>DB: persist Task record
    Task->>Task: static::updated callback triggered
    Task->>DB: update related Timesheets project_id/partner_id/company_id
```
*Figure 2: Task Creation and Synchronization Flow*

Sources:
- `plugins/webkul/projects/src/Models/Task.php`

---

## Timesheet Integration

Time tracking within projects is managed through the `Timesheet` model (`plugins/webkul/timesheets/src/Models/Timesheet.php`), which hooks into tasks and projects to log billable or non-billable hours (`unit_amount`). 

Timesheets aggregate user hours and task counts across projects, which powers analytical dashboard widgets.

Sources:
- `plugins/webkul/projects/src/Filament/Widgets/TopAssigneesWidget.php`
- `plugins/webkul/projects/src/Filament/Widgets/TopProjectsWidget.php`
- `plugins/webkul/timesheets/src/Models/Timesheet.php`

---

## Project Dashboard and Widgets

The project dashboard is implemented via `Webkul\Project\Filament\Pages\Dashboard` (`plugins/webkul/projects/src/Filament/Pages/Dashboard.php`). It utilizes Filament's `HasFiltersForm` trait to provide comprehensive filtering across selected projects, assignees, tags, partners, and custom date ranges (`DashboardDateRange`).

```mermaid
graph TD
    DashboardPage["Dashboard (plugins/webkul/projects/src/Filament/Pages/Dashboard.php)"] -->|filtersForm| FiltersSchema["Schema Components: selectedProjects, selectedAssignees, selectedTags, selectedPartners, DashboardDateRange"]
    DashboardPage -->|getWidgets| StatsOverview["StatsOverviewWidget"]
    DashboardPage -->|getWidgets| StageChart["TaskByStageChart"]
    DashboardPage -->|getWidgets| StateChart["TaskByStateChart"]
    DashboardPage -->|getWidgets| AssigneesWidget["TopAssigneesWidget (plugins/webkul/projects/src/Filament/Widgets/TopAssigneesWidget.php)"]
    DashboardPage -->|getWidgets| ProjectsWidget["TopProjectsWidget (plugins/webkul/projects/src/Filament/Widgets/TopProjectsWidget.php)"]
```
*Figure 3: Project Dashboard Architecture and Widgets*

### Top Assignees and Top Projects Widgets

The `TopAssigneesWidget` (`plugins/webkul/projects/src/Filament/Widgets/TopAssigneesWidget.php`) queries `Timesheet` records joined with `users`, applying filters for projects, assignees, and partners within a selected date range. It aggregates total hours spent (`SUM(unit_amount)`) and distinct tasks completed (`COUNT(DISTINCT task_id)`), ordered descending, and limits results to the top 5 contributors.

Similarly, `TopProjectsWidget` (`plugins/webkul/projects/src/Filament/Widgets/TopProjectsWidget.php`) queries `Timesheet` records joined with `projects_projects`, factoring in project tags, assignees, and partners to compute top project allocations.

Sources:
- `plugins/webkul/projects/src/Filament/Pages/Dashboard.php`
- `plugins/webkul/projects/src/Filament/Widgets/TopAssigneesWidget.php`
- `plugins/webkul/projects/src/Filament/Widgets/TopProjectsWidget.php`

---

## Security, Permissions, and Shield Integration

The project management module integrates with `BezhanSalleh\FilamentShield` via traits such as `HasPageShield` and `HasWidgetShield`. 
- `Dashboard` enforces `page_project_dashboard` (`plugins/webkul/projects/src/Filament/Pages/Dashboard.php`).
- `TopAssigneesWidget` restricts access via `widget_project_top_assignees_widget` (`plugins/webkul/projects/src/Filament/Widgets/TopAssigneesWidget.php`).
- `TopProjectsWidget` restricts access via `widget_project_top_projects_widget` (`plugins/webkul/projects/src/Filament/Widgets/TopProjectsWidget.php`).

Sources:
- `plugins/webkul/projects/src/Filament/Pages/Dashboard.php`
- `plugins/webkul/projects/src/Filament/Widgets/TopAssigneesWidget.php`
- `plugins/webkul/projects/src/Filament/Widgets/TopProjectsWidget.php`

---

# Page: Website, Blogs and Customer Portal

# Website, Blogs and Customer Portal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.pgtest](.env.pgtest)
- [plugins/webkul/barcode/README.md](plugins/webkul/barcode/README.md)
- [plugins/webkul/barcode/src/Http/Middleware/Authenticate.php](plugins/webkul/barcode/src/Http/Middleware/Authenticate.php)
- [plugins/webkul/barcode/src/Http/Responses/LoginResponse.php](plugins/webkul/barcode/src/Http/Responses/LoginResponse.php)
- [plugins/webkul/blogs/database/migrations/2025_03_06_093011_create_blogs_categories_table.php](plugins/webkul/blogs/database/migrations/2025_03_06_093011_create_blogs_categories_table.php)
- [plugins/webkul/blogs/database/migrations/2025_03_06_094011_create_blogs_posts_table.php](plugins/webkul/blogs/database/migrations/2025_03_06_094011_create_blogs_posts_table.php)
- [plugins/webkul/blogs/database/migrations/2025_03_07_065635_create_blogs_tags_table.php](plugins/webkul/blogs/database/migrations/2025_03_07_065635_create_blogs_tags_table.php)
- [plugins/webkul/blogs/database/migrations/2025_03_07_065715_create_blogs_post_tags_table.php](plugins/webkul/blogs/database/migrations/2025_03_07_065715_create_blogs_post_tags_table.php)
- [plugins/webkul/blogs/database/migrations/2025_09_03_070414_alter_blogs_posts_table.php](plugins/webkul/blogs/database/migrations/2025_09_03_070414_alter_blogs_posts_table.php)
- [plugins/webkul/blogs/database/migrations/2026_08_13_000002_make_blogs_posts_translatable.php](plugins/webkul/blogs/database/migrations/2026_08_13_000002_make_blogs_posts_translatable.php)
- [plugins/webkul/blogs/database/migrations/2026_08_19_000001_make_blogs_categories_translatable.php](plugins/webkul/blogs/database/migrations/2026_08_19_000001_make_blogs_categories_translatable.php)
- [plugins/webkul/blogs/resources/lang/ar/filament/customer/resources/post/pages/list-records.php](plugins/webkul/blogs/resources/lang/ar/filament/customer/resources/post/pages/list-records.php)
- [plugins/webkul/blogs/resources/lang/ar/filament/customer/resources/post/pages/view-post.php](plugins/webkul/blogs/resources/lang/ar/filament/customer/resources/post/pages/view-post.php)
- [plugins/webkul/blogs/resources/lang/en/filament/admin/clusters/configurations/resources/category.php](plugins/webkul/blogs/resources/lang/en/filament/admin/clusters/configurations/resources/category.php)
- [plugins/webkul/blogs/resources/lang/en/filament/admin/clusters/configurations/resources/category/pages/manage-categories.php](plugins/webkul/blogs/resources/lang/en/filament/admin/clusters/configurations/resources/category/pages/manage-categories.php)
- [plugins/webkul/blogs/resources/lang/en/filament/admin/clusters/configurations/resources/category/pages/view-blog.php](plugins/webkul/blogs/resources/lang/en/filament/admin/clusters/configurations/resources/category/pages/view-blog.php)
- [plugins/webkul/blogs/resources/lang/en/filament/admin/clusters/configurations/resources/tag.php](plugins/webkul/blogs/resources/lang/en/filament/admin/clusters/configurations/resources/tag.php)
- [plugins/webkul/blogs/resources/lang/en/filament/admin/clusters/configurations/resources/tag/pages/manage-tags.php](plugins/webkul/blogs/resources/lang/en/filament/admin/clusters/configurations/resources/tag/pages/manage-tags.php)
- [plugins/webkul/blogs/resources/lang/en/filament/admin/resources/post.php](plugins/webkul/blogs/resources/lang/en/filament/admin/resources/post.php)
- [plugins/webkul/blogs/resources/lang/en/filament/customer/resources/post.php](plugins/webkul/blogs/resources/lang/en/filament/customer/resources/post.php)
- [plugins/webkul/blogs/resources/lang/en/filament/customer/resources/post/pages/list-records.php](plugins/webkul/blogs/resources/lang/en/filament/customer/resources/post/pages/list-records.php)
- [plugins/webkul/blogs/resources/lang/en/filament/customer/resources/post/pages/view-post.php](plugins/webkul/blogs/resources/lang/en/filament/customer/resources/post/pages/view-post.php)
- [plugins/webkul/blogs/resources/lang/es/filament/customer/resources/post/pages/list-records.php](plugins/webkul/blogs/resources/lang/es/filament/customer/resources/post/pages/list-records.php)
- [plugins/webkul/blogs/resources/lang/es/filament/customer/resources/post/pages/view-post.php](plugins/webkul/blogs/resources/lang/es/filament/customer/resources/post/pages/view-post.php)
- [plugins/webkul/blogs/resources/lang/fr/filament/customer/resources/post/pages/list-records.php](plugins/webkul/blogs/resources/lang/fr/filament/customer/resources/post/pages/list-records.php)
- [plugins/webkul/blogs/resources/lang/fr/filament/customer/resources/post/pages/view-post.php](plugins/webkul/blogs/resources/lang/fr/filament/customer/resources/post/pages/view-post.php)
- [plugins/webkul/blogs/resources/lang/pt_BR/filament/customer/resources/post/pages/list-records.php](plugins/webkul/blogs/resources/lang/pt_BR/filament/customer/resources/post/pages/list-records.php)
- [plugins/webkul/blogs/resources/lang/pt_BR/filament/customer/resources/post/pages/view-post.php](plugins/webkul/blogs/resources/lang/pt_BR/filament/customer/resources/post/pages/view-post.php)
- [plugins/webkul/blogs/resources/views/filament/customer/resources/category/pages/list-records.blade.php](plugins/webkul/blogs/resources/views/filament/customer/resources/category/pages/list-records.blade.php)
- [plugins/webkul/blogs/resources/views/filament/customer/resources/category/pages/view-record.blade.php](plugins/webkul/blogs/resources/views/filament/customer/resources/category/pages/view-record.blade.php)
- [plugins/webkul/blogs/resources/views/filament/customer/resources/category/partials/filters.blade.php](plugins/webkul/blogs/resources/views/filament/customer/resources/category/partials/filters.blade.php)
- [plugins/webkul/blogs/resources/views/filament/customer/resources/post/pages/list-records.blade.php](plugins/webkul/blogs/resources/views/filament/customer/resources/post/pages/list-records.blade.php)
- [plugins/webkul/blogs/resources/views/filament/customer/resources/post/pages/view-record.blade.php](plugins/webkul/blogs/resources/views/filament/customer/resources/post/pages/view-record.blade.php)
- [plugins/webkul/blogs/src/BlogServiceProvider.php](plugins/webkul/blogs/src/BlogServiceProvider.php)
- [plugins/webkul/blogs/src/Filament/Admin/Clusters/Configurations/Resources/CategoryResource.php](plugins/webkul/blogs/src/Filament/Admin/Clusters/Configurations/Resources/CategoryResource.php)
- [plugins/webkul/blogs/src/Filament/Admin/Clusters/Configurations/Resources/CategoryResource/Pages/ManageCategories.php](plugins/webkul/blogs/src/Filament/Admin/Clusters/Configurations/Resources/CategoryResource/Pages/ManageCategories.php)
- [plugins/webkul/blogs/src/Filament/Admin/Clusters/Configurations/Resources/TagResource/Pages/ManageTags.php](plugins/webkul/blogs/src/Filament/Admin/Clusters/Configurations/Resources/TagResource/Pages/ManageTags.php)
- [plugins/webkul/blogs/src/Filament/Admin/Resources/PostResource.php](plugins/webkul/blogs/src/Filament/Admin/Resources/PostResource.php)
- [plugins/webkul/blogs/src/Filament/Admin/Resources/PostResource/Pages/CreatePost.php](plugins/webkul/blogs/src/Filament/Admin/Resources/PostResource/Pages/CreatePost.php)
- [plugins/webkul/blogs/src/Filament/Admin/Resources/PostResource/Pages/EditPost.php](plugins/webkul/blogs/src/Filament/Admin/Resources/PostResource/Pages/EditPost.php)
- [plugins/webkul/blogs/src/Filament/Admin/Resources/PostResource/Pages/ListPosts.php](plugins/webkul/blogs/src/Filament/Admin/Resources/PostResource/Pages/ListPosts.php)
- [plugins/webkul/blogs/src/Filament/Admin/Resources/PostResource/Pages/ViewPost.php](plugins/webkul/blogs/src/Filament/Admin/Resources/PostResource/Pages/ViewPost.php)
- [plugins/webkul/blogs/src/Filament/Customer/Concerns/ListsBlogPosts.php](plugins/webkul/blogs/src/Filament/Customer/Concerns/ListsBlogPosts.php)
- [plugins/webkul/blogs/src/Filament/Customer/Resources/CategoryResource.php](plugins/webkul/blogs/src/Filament/Customer/Resources/CategoryResource.php)
- [plugins/webkul/blogs/src/Filament/Customer/Resources/CategoryResource/Pages/ListCategories.php](plugins/webkul/blogs/src/Filament/Customer/Resources/CategoryResource/Pages/ListCategories.php)
- [plugins/webkul/blogs/src/Filament/Customer/Resources/CategoryResource/Pages/ViewCategory.php](plugins/webkul/blogs/src/Filament/Customer/Resources/CategoryResource/Pages/ViewCategory.php)
- [plugins/webkul/blogs/src/Filament/Customer/Resources/PostResource.php](plugins/webkul/blogs/src/Filament/Customer/Resources/PostResource.php)
- [plugins/webkul/blogs/src/Filament/Customer/Resources/PostResource/Pages/ViewPost.php](plugins/webkul/blogs/src/Filament/Customer/Resources/PostResource/Pages/ViewPost.php)
- [plugins/webkul/support/src/Filament/Concerns/HasTranslationFallback.php](plugins/webkul/support/src/Filament/Concerns/HasTranslationFallback.php)
- [plugins/webkul/support/src/Filament/Concerns/TranslatableCreateRecord.php](plugins/webkul/support/src/Filament/Concerns/TranslatableCreateRecord.php)
- [plugins/webkul/support/src/Filament/Concerns/TranslatableEditRecord.php](plugins/webkul/support/src/Filament/Concerns/TranslatableEditRecord.php)
- [plugins/webkul/support/src/Filament/Concerns/TranslatableListRecords.php](plugins/webkul/support/src/Filament/Concerns/TranslatableListRecords.php)
- [plugins/webkul/support/src/Filament/Concerns/TranslatableManageRecords.php](plugins/webkul/support/src/Filament/Concerns/TranslatableManageRecords.php)
- [plugins/webkul/support/src/Filament/Concerns/TranslatableViewRecord.php](plugins/webkul/support/src/Filament/Concerns/TranslatableViewRecord.php)
- [plugins/webkul/support/src/Filament/TranslatableContentDriver.php](plugins/webkul/support/src/Filament/TranslatableContentDriver.php)
- [plugins/webkul/support/tests/Feature/Locale/ProfileLanguageUpdateTest.php](plugins/webkul/support/tests/Feature/Locale/ProfileLanguageUpdateTest.php)
- [plugins/webkul/support/tests/Feature/Locale/SetLocaleMiddlewareTest.php](plugins/webkul/support/tests/Feature/Locale/SetLocaleMiddlewareTest.php)
- [plugins/webkul/timesheets/src/TimesheetServiceProvider.php](plugins/webkul/timesheets/src/TimesheetServiceProvider.php)
- [plugins/webkul/website/database/migrations/2026_08_13_000001_make_website_pages_translatable.php](plugins/webkul/website/database/migrations/2026_08_13_000001_make_website_pages_translatable.php)
- [plugins/webkul/website/resources/lang/en/filament/admin/pages/dashboard.php](plugins/webkul/website/resources/lang/en/filament/admin/pages/dashboard.php)
- [plugins/webkul/website/resources/lang/en/filament/admin/widgets/blog-chart.php](plugins/webkul/website/resources/lang/en/filament/admin/widgets/blog-chart.php)
- [plugins/webkul/website/resources/lang/en/filament/admin/widgets/stats-overview.php](plugins/webkul/website/resources/lang/en/filament/admin/widgets/stats-overview.php)
- [plugins/webkul/website/src/Filament/Admin/Clusters/Settings/Pages/ManageContacts.php](plugins/webkul/website/src/Filament/Admin/Clusters/Settings/Pages/ManageContacts.php)
- [plugins/webkul/website/src/Filament/Admin/Pages/WebsiteDashboard.php](plugins/webkul/website/src/Filament/Admin/Pages/WebsiteDashboard.php)
- [plugins/webkul/website/src/Filament/Admin/Resources/PageResource.php](plugins/webkul/website/src/Filament/Admin/Resources/PageResource.php)
- [plugins/webkul/website/src/Filament/Admin/Resources/PageResource/Pages/CreatePage.php](plugins/webkul/website/src/Filament/Admin/Resources/PageResource/Pages/CreatePage.php)
- [plugins/webkul/website/src/Filament/Admin/Resources/PageResource/Pages/EditPage.php](plugins/webkul/website/src/Filament/Admin/Resources/PageResource/Pages/EditPage.php)
- [plugins/webkul/website/src/Filament/Admin/Resources/PageResource/Pages/ListPages.php](plugins/webkul/website/src/Filament/Admin/Resources/PageResource/Pages/ListPages.php)
- [plugins/webkul/website/src/Filament/Admin/Resources/PageResource/Pages/ViewPage.php](plugins/webkul/website/src/Filament/Admin/Resources/PageResource/Pages/ViewPage.php)
- [plugins/webkul/website/src/Filament/Admin/Widgets/BlogAuthorsChart.php](plugins/webkul/website/src/Filament/Admin/Widgets/BlogAuthorsChart.php)
- [plugins/webkul/website/src/Filament/Admin/Widgets/BlogChart.php](plugins/webkul/website/src/Filament/Admin/Widgets/BlogChart.php)
- [plugins/webkul/website/src/Filament/Admin/Widgets/BlogStatusPieChart.php](plugins/webkul/website/src/Filament/Admin/Widgets/BlogStatusPieChart.php)
- [plugins/webkul/website/src/Filament/Admin/Widgets/CategoriesPieChart.php](plugins/webkul/website/src/Filament/Admin/Widgets/CategoriesPieChart.php)
- [plugins/webkul/website/src/Filament/Admin/Widgets/RecentBlogsTable.php](plugins/webkul/website/src/Filament/Admin/Widgets/RecentBlogsTable.php)
- [plugins/webkul/website/src/Filament/Admin/Widgets/StatsOverview.php](plugins/webkul/website/src/Filament/Admin/Widgets/StatsOverview.php)
- [plugins/webkul/website/src/Filament/Admin/Widgets/TopCategoriesTable.php](plugins/webkul/website/src/Filament/Admin/Widgets/TopCategoriesTable.php)
- [plugins/webkul/website/src/Filament/Customer/Pages/Homepage.php](plugins/webkul/website/src/Filament/Customer/Pages/Homepage.php)
- [plugins/webkul/website/src/Filament/Customer/Resources/PageResource.php](plugins/webkul/website/src/Filament/Customer/Resources/PageResource.php)
- [plugins/webkul/website/src/Filament/Customer/Resources/PageResource/Pages/ViewPage.php](plugins/webkul/website/src/Filament/Customer/Resources/PageResource/Pages/ViewPage.php)
- [plugins/webkul/website/src/Http/Responses/LogoutResponse.php](plugins/webkul/website/src/Http/Responses/LogoutResponse.php)
- [plugins/webkul/website/src/Models/Partner.php](plugins/webkul/website/src/Models/Partner.php)
- [plugins/webkul/website/src/WebsiteServiceProvider.php](plugins/webkul/website/src/WebsiteServiceProvider.php)

</details>



### Purpose and Scope

This page documents the technical implementation of the website, blog, and customer portal architecture within the AureusERP codebase. It covers the structural configuration of the customer Filament panel, portal access provisioning via the `website` and `blogs` plugins, translatable content management systems (CMS) for web pages and blog posts, and administrative analytics widgets designed to monitor site traffic, blog velocity, and engagement metrics.

---

## 1. Customer Filament Panel and Portal Access

The customer portal infrastructure is provisioned by `Webkul\Website\WebsiteServiceProvider` [plugins/webkul/website/src/WebsiteServiceProvider.php:25-121] and enhanced by the dependent `Webkul\Blog\BlogServiceProvider` [plugins/webkul/blogs/src/BlogServiceProvider.php:13-62]. The system registers custom cookie handling exceptions, listener bindings for visitor tracking, and event hooks for customer authentication on the `customer` guard.

Upon a successful customer login event (`Illuminate\Auth\Events\Login`), the application updates the partner's last login timestamp and synchronizes the session with visitor tracking data via `Webkul\Website\Services\VisitorTracker` [plugins/webkul/website/src/WebsiteServiceProvider.php:75-83]:

```php
Event::listen(Login::class, function (Login $event): void {
    if ($event->guard !== 'customer') {
        return;
    }

    $event->user->forceFill(['last_login_at' => now()])->saveQuietly();

    app(VisitorTracker::class)->linkPartner($event->user, request()->cookie(VisitorCookie::VISITOR->value));
});
```

Cookie encryption bypasses tracking cookies using `EncryptCookies::except(VisitorCookie::names())` [plugins/webkul/website/src/WebsiteServiceProvider.php:85], ensuring tracking IDs remain readable by frontend visitors. Request handling hooks register `Webkul\Website\Listeners\TrackWebsiteVisit` [plugins/webkul/website/src/WebsiteServiceProvider.php:87] to record interaction metrics.

```mermaid
graph TD
    A["Login Event (customer guard)"] --> B{{"Event::listen(Login::class)"}}
    B --> C["Update last_login_at on Partner Model"]
    C --> D["Webkul\Website\Services\VisitorTracker::linkPartner()"]
    D --> E["Bind Visitor Cookie to Authenticated User"]
    
    F["HTTP Request Handled"] --> G{{"Event::listen(RequestHandled::class)"}}
    G --> H["Webkul\Website\Listeners\TrackWebsiteVisit"]
    H --> I["Record Visitor Metrics & Traffic"]

    classDef default stroke:#000,fill:#fff;
```
*Sources: [plugins/webkul/website/src/WebsiteServiceProvider.php:75-87]*

---

## 2. Website Pages and Translatable CMS

Website pages are managed via `Webkul\Website\Filament\Admin\Resources\PageResource` [plugins/webkul/website/src/Filament/Admin/Resources/PageResource.php:22-76]. The underlying model (`Webkul\Website\Models\Page`) supports localized attributes using `LaraZeus\SpatieTranslatable\Resources\Concerns\Translatable` [plugins/webkul/website/src/Filament/Admin/Resources/PageResource.php:24]. 

Schema configuration is handled modularly through dedicated form, table, and infolist classes:
- **Form Configuration**: `Webkul\Website\Filament\Admin\Resources\PageResource\Schemas\PageForm`
- **Table Index**: `Webkul\Website\Filament\Admin\Resources\PageResource\Tables\PagesTable`
- **Infolist View**: `Webkul\Website\Filament\Admin\Resources\PageResource\Schemas\PageInfolist`
- **Custom Fields**: Integrated through `Webkul\Field\Filament\Traits\HasCustomFields` [plugins/webkul/website/src/Filament/Admin/Resources/PageResource.php:24].

```mermaid
graph TD
    PageResource["Webkul\Website\Filament\Admin\Resources\PageResource"] --> HasCustomFields["Webkul\Field\Filament\Traits\HasCustomFields"]
    PageResource --> Translatable["LaraZeus\SpatieTranslatable"]
    PageResource --> PageForm["PageForm::configure()"]
    PageResource --> PagesTable["PagesTable::configure()"]
    PageResource --> PageInfolist["PageInfolist::configure()"]
    
    subgraph Database Models
        PageModel["Webkul\Website\Models\Page"]
    end

    PageForm --> PageModel
    PagesTable --> PageModel
    PageInfolist --> PageModel

    classDef default stroke:#000,fill:#fff;
```
*Sources: [plugins/webkul/website/src/Filament/Admin/Resources/PageResource.php:22-57]*

---

## 3. Blog Subsystem (Posts, Categories, and Tags)

The blog module (`blogs` plugin) adds comprehensive publishing capabilities to the website framework. It depends directly on the `website` plugin [plugins/webkul/blogs/src/BlogServiceProvider.php:37-39].

### Post Management
Administrative management of articles occurs through `Webkul\Blog\Filament\Admin\Resources\PostResource` [plugins/webkul/blogs/src/Filament/Admin/Resources/PostResource.php:23-89]. Customer-facing blog presentation is handled via `Webkul\Blog\Filament\Customer\Resources\PostResource` [plugins/webkul/blogs/src/Filament/Customer/Resources/PostResource.php:11-62], which scopes queries to published posts:

```php
public static function getEloquentQuery(): Builder
{
    return parent::getEloquentQuery()->where('is_published', true);
}
```

Routing utilizes slug route key names (`protected static ?string $recordRouteKeyName = 'slug'`) [plugins/webkul/blogs/src/Filament/Customer/Resources/PostResource.php:17].

### Categories and Translatable Content
Categories are administered via `Webkul\Blog\Filament\Admin\Clusters\Configurations\Resources\CategoryResource` [plugins/webkul/blogs/src/Filament/Admin/Clusters/Configurations\Resources\CategoryResource.php:15-53] under the `Configurations` cluster. The associated management page `ManageCategories` [plugins/webkul/blogs/src/Filament/Admin/Clusters/Configurations\Resources\CategoryResource\Pages\ManageCategories.php:14-51] utilizes `TranslatableManageRecords` and provides tabbed filtering for active and archived categories:

```php
public function getTabs(): array
{
    return [
        'all' => Tab::make(__('blogs::filament/admin/clusters/configurations/resources/category/pages/manage-categories.tabs.all'))
            ->badge(Category::count()),
        'archived' => Tab::make(__('blogs::filament/admin/clusters/configurations/resources/category/pages/manage-categories.tabs.archived'))
            ->badge(Category::onlyTrashed()->count())
            ->modifyQueryUsing(fn ($query) => $query->onlyTrashed()),
    ];
}
```

### Customer-Facing Blade Templates
Blog listings and views leverage responsive grid layouts with automatic excerpt generation and tag badge integration [plugins/webkul/blogs/resources/views/filament/customer/resources/post/pages/list-records.blade.php:1-101]. SEO and OpenGraph metadata are injected dynamically via `@push('styles')` blocks in view templates [plugins/webkul/blogs/resources/views/filament/customer/resources/post/pages/view-record.blade.php:2-26].

```mermaid
graph TD
    AdminPost["Webkul\Blog\Filament\Admin\Resources\PostResource"] --> AdminPages["CreatePost, EditPost, ViewPost, ListPosts"]
    CustomerPost["Webkul\Blog\Filament\Customer\Resources\PostResource"] --> ViewPost["Webkul\Blog\Filament\Customer\Resources\PostResource\Pages\ViewPost"]
    
    CategoryRes["Webkul\Blog\Filament\Admin\Clusters\Configurations\Resources\CategoryResource"] --> ManageCats["ManageCategories"]
    ManageCats --> CatTabs["Tabs: All & Archived (Soft Deletes)"]

    PostModel["Webkul\Blog\Models\Post"] --> TranslatablePost["Translatable Attributes (title, content, etc.)"]
    CatModel["Webkul\Blog\Models\Category"] --> TranslatableCat["Translatable Attributes (name, slug)"]

    classDef default stroke:#000,fill:#fff;
```
*Sources: [plugins/webkul/blogs/src/Filament/Admin/Resources/PostResource.php:23-89], [plugins/webkul/blogs/src/Filament/Customer/Resources/PostResource.php:11-62], [plugins/webkul/blogs/src/Filament/Admin/Clusters/Configurations/Resources/CategoryResource.php:15-53], [plugins/webkul/blogs/src/Filament/Admin/Clusters/Configurations/Resources/CategoryResource/Pages/ManageCategories.php:14-51]*

---

## 4. Website Dashboards and Widgets

The administrative dashboard for the website is implemented in `Webkul\Website\Filament\Admin\Pages\WebsiteDashboard` [plugins/webkul/website/src/Filament/Admin/Pages/WebsiteDashboard.php:25-94]. It integrates page filtering (`HasFiltersForm`) and security shielding (`HasPageShield`).

### Filter Configuration
Administrators can filter metrics by a custom date range and specific authors [plugins/webkul/website/src/Filament/Admin/Pages/WebsiteDashboard.php:48-65]:

```php
public function filtersForm(Schema $schema): Schema
{
    return $schema
        ->schema([
            ...DashboardDateRange::make(
                label: __('website::filament/admin/pages/dashboard.date-range'),
                startKey: 'from_date',
                endKey: 'to_date',
            ),
            Select::make('author_id')
                ->label(__('website::filament/admin/pages/dashboard.author'))
                ->options(User::query()->pluck('name', 'id'))
                ->searchable()
                ->placeholder(__('website::filament/admin/pages/dashboard.all-author')),
        ])
        ->columns(1);
}
```

### Conditional Widget Stack
The dashboard dynamically compiles its widget array based on whether the `blogs` plugin is active [plugins/webkul/website/src/Filament/Admin/Pages/WebsiteDashboard.php:80-93]:

```php
public function getWidgets(): array
{
    return array_filter([
        StatsOverview::class,
        ...(Package::isPluginInstalled('blogs') ? [
            BlogChart::class,
            CategoriesPieChart::class,
            BlogAuthorsChart::class,
            BlogStatusPieChart::class,
            TopCategoriesTable::class,
            RecentBlogsTable::class,
        ] : []),
    ]);
}
```

- **StatsOverview**: Computes total, published, and draft counts for pages and blog posts using period trends [plugins/webkul/website/src/Filament/Admin/Widgets/StatsOverview.php:16-174].
- **BlogChart**: Aggregates published and draft posts grouped by month using SQL month-bucket logic [plugins/webkul/website/src/Filament/Admin/Widgets/BlogChart.php:10-122].

```mermaid
graph TD
    Dashboard["Webkul\Website\Filament\Admin\Pages\WebsiteDashboard"] --> Filters["filtersForm() (DateRange & Author Selector)"]
    Dashboard --> WidgetsRegistry["getWidgets()"]
    
    WidgetsRegistry --> StatsOverview["Webkul\Website\Filament\Admin\Widgets\StatsOverview"]
    WidgetsRegistry --> BlogPluginCheck{"Package::isPluginInstalled('blogs')"}
    
    BlogPluginCheck -->|Yes| BlogChart["Webkul\Website\Filament\Admin\Widgets\BlogChart"]
    BlogPluginCheck -->|Yes| CategoriesPie["CategoriesPieChart"]
    BlogPluginCheck -->|Yes| BlogAuthors["BlogAuthorsChart"]
    BlogPluginCheck -->|Yes| RecentBlogs["RecentBlogsTable"]

    classDef default stroke:#000,fill:#fff;
```
*Sources: [plugins/webkul/website/src/Filament/Admin/Pages/WebsiteDashboard.php:25-94], [plugins/webkul/website/src/Filament/Admin/Widgets/StatsOverview.php:16-174], [plugins/webkul/website/src/Filament/Admin/Widgets/BlogChart.php:10-122]*

---

# Page: Platform Infrastructure

# Platform Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [phpunit.xml](phpunit.xml)
- [plugins/webkul/accounting/tests/Feature/Filament/JournalEntryBalanceTest.php](plugins/webkul/accounting/tests/Feature/Filament/JournalEntryBalanceTest.php)
- [plugins/webkul/inventories/tests/Feature/API/V1/MoveTest.php](plugins/webkul/inventories/tests/Feature/API/V1/MoveTest.php)
- [plugins/webkul/partners/tests/Feature/API/V1/AddressTest.php](plugins/webkul/partners/tests/Feature/API/V1/AddressTest.php)
- [plugins/webkul/partners/tests/Feature/API/V1/BankAccountTest.php](plugins/webkul/partners/tests/Feature/API/V1/BankAccountTest.php)
- [plugins/webkul/partners/tests/Feature/API/V1/IndustryTest.php](plugins/webkul/partners/tests/Feature/API/V1/IndustryTest.php)
- [plugins/webkul/partners/tests/Feature/API/V1/PartnerTest.php](plugins/webkul/partners/tests/Feature/API/V1/PartnerTest.php)
- [plugins/webkul/partners/tests/Feature/API/V1/TagTest.php](plugins/webkul/partners/tests/Feature/API/V1/TagTest.php)
- [plugins/webkul/partners/tests/Feature/API/V1/TitleTest.php](plugins/webkul/partners/tests/Feature/API/V1/TitleTest.php)
- [plugins/webkul/projects/tests/Feature/API/V1/MilestoneTest.php](plugins/webkul/projects/tests/Feature/API/V1/MilestoneTest.php)
- [plugins/webkul/projects/tests/Feature/API/V1/ProjectStageTest.php](plugins/webkul/projects/tests/Feature/API/V1/ProjectStageTest.php)
- [plugins/webkul/projects/tests/Feature/API/V1/ProjectTest.php](plugins/webkul/projects/tests/Feature/API/V1/ProjectTest.php)
- [plugins/webkul/projects/tests/Feature/API/V1/TagTest.php](plugins/webkul/projects/tests/Feature/API/V1/TagTest.php)
- [plugins/webkul/projects/tests/Feature/API/V1/TaskStageTest.php](plugins/webkul/projects/tests/Feature/API/V1/TaskStageTest.php)
- [plugins/webkul/projects/tests/Feature/API/V1/TaskTest.php](plugins/webkul/projects/tests/Feature/API/V1/TaskTest.php)
- [plugins/webkul/sales/tests/Feature/API/V1/OrderDeliveryTest.php](plugins/webkul/sales/tests/Feature/API/V1/OrderDeliveryTest.php)
- [plugins/webkul/sales/tests/Feature/API/V1/OrderInvoiceTest.php](plugins/webkul/sales/tests/Feature/API/V1/OrderInvoiceTest.php)
- [plugins/webkul/sales/tests/Feature/API/V1/OrderLineTest.php](plugins/webkul/sales/tests/Feature/API/V1/OrderLineTest.php)
- [plugins/webkul/sales/tests/Feature/API/V1/OrderTest.php](plugins/webkul/sales/tests/Feature/API/V1/OrderTest.php)
- [plugins/webkul/support/database/factories/UOMFactory.php](plugins/webkul/support/database/factories/UOMFactory.php)
- [plugins/webkul/support/tests/Feature/API/V1/CurrencyTest.php](plugins/webkul/support/tests/Feature/API/V1/CurrencyTest.php)
- [plugins/webkul/support/tests/Helpers/TestBootstrapHelper.php](plugins/webkul/support/tests/Helpers/TestBootstrapHelper.php)
- [plugins/webkul/website/src/Services/IpGeolocation.php](plugins/webkul/website/src/Services/IpGeolocation.php)
- [plugins/webkul/website/tests/Feature/VisitorTrackingTest.php](plugins/webkul/website/tests/Feature/VisitorTrackingTest.php)

</details>



## Purpose and Scope

This page provides an architectural overview of AureusERP's platform infrastructure, detailing cross-cutting engineering concerns that support modular plugin development, secure external integrations, robust automated testing, and scalable production deployments. 

As a parent page, this section summarizes core technical foundations and links out to dedicated child pages for deep dives into specific subsystems:
- **REST API and Documentation**: External integrations via JSON APIs and automated Scribe docs. For details, see [REST API and Documentation](#15.1).
- **Testing Strategy**: Comprehensive Pest feature suites, test helpers, and end-to-end specifications. For details, see [Testing Strategy](#15.2).
- **Configuration, Build and Deployment**: Environment setup, database lifecycles, asset pipelines, and CI/CD automation. For details, see [Configuration, Build and Deployment](#15.3).

---

## 1. REST API and Documentation

AureusERP exposes a comprehensive V1 REST API enabling external clients, third-party integrations, and native mobile/desktop apps to interact with business domains (inventory, products, sales, projects, accounts, and partners). Authentication is handled via Laravel Sanctum tokens, enforcing role-based permissions and multi-company data isolation scopes. API request validation and resource transformation layers ensure strict payload conformity and consistent JSON output structures.

API documentation is automatically generated using Scribe, configured via `config/scribe.php` and outputting documentation artifacts to `.scribe/`. Test coverage verifying API route behaviors, permissions, and request validation can be found across various plugin test directories, such as `plugins/webkul/sales/tests/Feature/API/V1/OrderTest.php` and `plugins/webkul/projects/tests/Feature/API/V1/TagTest.php`.

```mermaid
graph TD
    Client["Client App"] -->|Bearer Token| Sanctum["Laravel Sanctum Auth"]
    Sanctum -->|Authorized Request| Router["AdminApiV1 Routes"]
    Router -->|Validates & Transforms| Controllers["V1 API Controllers"]
    Controllers -->|Interacts| Models["Eloquent Models"]
    Controllers -->|Generates Docs| Scribe["Scribe Documentation (.scribe/)"]

    classDef default stroke:#000,fill:none;
```
*Figure 1.1: REST API Request Flow and Documentation Pipeline.*

For detailed information on controllers, request/resource classes, Sanctum configuration, and Scribe documentation generation, see [REST API and Documentation](#15.1).

**Sources:**
- `plugins/webkul/sales/tests/Feature/API/V1/OrderTest.php:1-211`
- `plugins/webkul/projects/tests/Feature/API/V1/TagTest.php:1-148`

---

## 2. Testing Strategy

The testing architecture relies heavily on Pest PHP for expressive feature, workflow, and API integration testing. Test suites are structured across plugin boundaries and mapped centrally within `phpunit.xml` (`phpunit.xml:7-53`). 

To handle complex inter-plugin dependencies and database seeding cleanly during feature tests, AureusERP utilizes `TestBootstrapHelper` (`plugins/webkul/support/tests/Helpers/TestBootstrapHelper.php:32-82`). This helper ensures required plugins are dynamically installed, migrations are executed, and baseline reference data is seeded before test execution. End-to-end (e2e) user workflows are further validated via Playwright specs and page object models.

```mermaid
graph TD
    Pest["Pest Test Runner"] -->|Executes Suites| Xml["phpunit.xml Suites"]
    Xml -->|Bootstraps DB & Plugins| TBH["TestBootstrapHelper"]
    TBH -->|Installs & Seeds| PluginDB["Database / Tables"]
    TBH -->|Boots Providers| PSP["PackageServiceProvider"]
    Pest -->|Factories| Models["Eloquent Models & Factories"]

    classDef default stroke:#000,fill:none;
```
*Figure 2.1: Automated Testing and Bootstrap Architecture.*

For detailed coverage of Pest feature tests, `TestBootstrapHelper`, plugin test helpers, model factories, test suites, and Playwright e2e specifications, see [Testing Strategy](#15.2).

**Sources:**
- `plugins/webkul/support/tests/Helpers/TestBootstrapHelper.php:32-195`
- `phpunit.xml:1-72`
- `plugins/accounting/tests/Feature/Filament/JournalEntryBalanceTest.php:18-32`

---

## 3. Configuration, Build and Deployment

AureusERP's deployment and runtime environment is driven by modular configuration files in `config/`, custom service bootstrap providers, version-controlled database migrations, and comprehensive seeders. The asset compilation pipeline relies on Vite and `package.json` scripts to bundle administrative and customer portal assets.

Production environments leverage Docker containerization assets and automated GitHub Actions workflows for continuous integration, code quality checks, and deployment orchestration.

```mermaid
graph TD
    Repo["GitHub Repository"] -->|Triggers CI/CD| GH["GitHub Actions Workflows"]
    GH -->|Installs Dependencies| Comp["Composer & NPM"]
    Comp -->|Builds Assets| Vite["Vite Asset Compiler"]
    Vite -->|Packages Image| Docker["Docker Production Container"]
    Docker -->|Executes Migrations & Seeders| DB["Production Database"]

    classDef default stroke:#000,fill:none;
```
*Figure 3.1: Build and Deployment Pipeline.*

For detailed information on configuration files, bootstrap providers, route registration, database migrations, asset compilation pipelines, Docker assets, and GitHub Actions CI/CD workflows, see [Configuration, Build and Deployment](#15.3).

**Sources:**
- `phpunit.xml:59-71`
- `plugins/webkul/support/tests/Helpers/TestBootstrapHelper.php:32-82`

---

# Page: REST API and Documentation

# REST API and Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.scribe/.filehashes](.scribe/.filehashes)
- [.scribe/auth.md](.scribe/auth.md)
- [.scribe/endpoints.cache/00.yaml](.scribe/endpoints.cache/00.yaml)
- [.scribe/endpoints.cache/01.yaml](.scribe/endpoints.cache/01.yaml)
- [.scribe/endpoints.cache/02.yaml](.scribe/endpoints.cache/02.yaml)
- [.scribe/endpoints.cache/03.yaml](.scribe/endpoints.cache/03.yaml)
- [.scribe/endpoints.cache/05.yaml](.scribe/endpoints.cache/05.yaml)
- [.scribe/endpoints.cache/06.yaml](.scribe/endpoints.cache/06.yaml)
- [.scribe/endpoints.cache/08.yaml](.scribe/endpoints.cache/08.yaml)
- [.scribe/endpoints/00.yaml](.scribe/endpoints/00.yaml)
- [.scribe/endpoints/01.yaml](.scribe/endpoints/01.yaml)
- [.scribe/endpoints/02.yaml](.scribe/endpoints/02.yaml)
- [.scribe/endpoints/03.yaml](.scribe/endpoints/03.yaml)
- [.scribe/endpoints/05.yaml](.scribe/endpoints/05.yaml)
- [.scribe/endpoints/06.yaml](.scribe/endpoints/06.yaml)
- [.scribe/endpoints/08.yaml](.scribe/endpoints/08.yaml)
- [bootstrap/app.php](bootstrap/app.php)
- [config/scribe.php](config/scribe.php)
- [plugins/webkul/inventories/database/factories/OperationTypeFactory.php](plugins/webkul/inventories/database/factories/OperationTypeFactory.php)
- [plugins/webkul/inventories/database/factories/ProductQuantityFactory.php](plugins/webkul/inventories/database/factories/ProductQuantityFactory.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Actions/CheckAvailabilityAction.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Actions/CheckAvailabilityAction.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Actions/Print/ReturnSlipAction.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Actions/Print/ReturnSlipAction.php)
- [plugins/webkul/inventories/src/Http/Controllers/API/V1/DeliveryController.php](plugins/webkul/inventories/src/Http/Controllers/API/V1/DeliveryController.php)
- [plugins/webkul/inventories/src/Http/Controllers/API/V1/DropshipController.php](plugins/webkul/inventories/src/Http/Controllers/API/V1/DropshipController.php)
- [plugins/webkul/inventories/src/Http/Controllers/API/V1/InternalTransferController.php](plugins/webkul/inventories/src/Http/Controllers/API/V1/InternalTransferController.php)
- [plugins/webkul/inventories/src/Http/Controllers/API/V1/OperationController.php](plugins/webkul/inventories/src/Http/Controllers/API/V1/OperationController.php)
- [plugins/webkul/inventories/src/Http/Controllers/API/V1/ReceiptController.php](plugins/webkul/inventories/src/Http/Controllers/API/V1/ReceiptController.php)
- [plugins/webkul/inventories/src/Http/Requests/ProductQuantityRequest.php](plugins/webkul/inventories/src/Http/Requests/ProductQuantityRequest.php)
- [plugins/webkul/inventories/src/Http/Requests/ScrapRequest.php](plugins/webkul/inventories/src/Http/Requests/ScrapRequest.php)
- [plugins/webkul/inventories/src/Support/CrossCompanyTransferGuard.php](plugins/webkul/inventories/src/Support/CrossCompanyTransferGuard.php)
- [plugins/webkul/inventories/tests/Feature/API/V1/DeliveryTest.php](plugins/webkul/inventories/tests/Feature/API/V1/DeliveryTest.php)
- [plugins/webkul/inventories/tests/Feature/API/V1/DropshipTest.php](plugins/webkul/inventories/tests/Feature/API/V1/DropshipTest.php)
- [plugins/webkul/inventories/tests/Feature/API/V1/InternalTransferTest.php](plugins/webkul/inventories/tests/Feature/API/V1/InternalTransferTest.php)
- [plugins/webkul/inventories/tests/Feature/API/V1/QuantityTest.php](plugins/webkul/inventories/tests/Feature/API/V1/QuantityTest.php)
- [plugins/webkul/inventories/tests/Feature/API/V1/ReceiptTest.php](plugins/webkul/inventories/tests/Feature/API/V1/ReceiptTest.php)
- [plugins/webkul/inventories/tests/Feature/API/V1/ScrapTest.php](plugins/webkul/inventories/tests/Feature/API/V1/ScrapTest.php)
- [plugins/webkul/security/routes/api.php](plugins/webkul/security/routes/api.php)
- [plugins/webkul/security/src/Http/Controllers/API/V1/AuthController.php](plugins/webkul/security/src/Http/Controllers/API/V1/AuthController.php)
- [plugins/webkul/security/src/Models/Scopes/OwnershipScope.php](plugins/webkul/security/src/Models/Scopes/OwnershipScope.php)
- [plugins/webkul/security/src/SecurityServiceProvider.php](plugins/webkul/security/src/SecurityServiceProvider.php)
- [plugins/webkul/support/src/Models/Scopes/AllowedCompanyScope.php](plugins/webkul/support/src/Models/Scopes/AllowedCompanyScope.php)
- [plugins/webkul/support/src/Models/Scopes/CompaniesScope.php](plugins/webkul/support/src/Models/Scopes/CompaniesScope.php)
- [plugins/webkul/support/src/Models/Scopes/CompanyScope.php](plugins/webkul/support/src/Models/Scopes/CompanyScope.php)
- [plugins/webkul/support/src/Services/CompanyContext.php](plugins/webkul/support/src/Services/CompanyContext.php)

</details>



## Purpose and Scope

This document details the REST API architecture, authentication mechanisms, controller implementations, query filtering patterns, and automated documentation tooling (Scribe) utilized within the AureusERP platform. The V1 REST API exposes core business domains—including inventory operations, product catalogs, sales, purchases, partner management, and accounting—enabling external client integration and programmatic administration under strict multi-tenant and role-based access control.

---

## 1. Authentication and Security

API authentication across the platform is handled via **Laravel Sanctum**. Access tokens are validated and bound to user activity states through hooks configured in the security plugin service provider.

When a client makes a request to the API, Sanctum intercepts the request via bearer token authentication. The `SecurityServiceProvider` registers a custom token validation closure using `Sanctum::authenticateAccessTokensUsing()` which ensures that the associated user model is active (`is_active` is true) [plugins/webkul/security/src/SecurityServiceProvider.php:54-56](). Furthermore, token revocation handlers are registered to automatically revoke active API tokens when a user initiates a password reset [plugins/webkul/security/src/SecurityServiceProvider.php:57-61]().

```mermaid
graph TD
    subgraph "Client Request Space"
        Client["Client App"] -->| "HTTP Request + Bearer Token" | Middleware["Sanctum Middleware"]
    end

    subgraph "Authentication & Security Space"
        Middleware -->| "Validates Token" | AuthenticateToken["Sanctum::authenticateAccessTokensUsing"]
        AuthenticateToken -->| "Check is_active" | UserModel["Webkul\Security\Models\User"]
        UserModel -->| "Authorized / Denied" | Controller["API Controller"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Diagram: API Authentication and Token Validation Flow*

**Sources:**
- `plugins/webkul/security/src/SecurityServiceProvider.php` [plugins/webkul/security/src/SecurityServiceProvider.php:1-92]()

---

## 2. V1 Controllers and Query Filtering

AureusERP V1 API controllers (such as `OperationController` for inventory operations, and category/payment-term controllers) leverage **Spatie Query Builder** to dynamically handle API filtering, sorting, and relationship inclusion via clean query parameters.

### Query Building and Resource Serialization

Controllers extend standard base controller patterns and define strict allowlists for data exposure. For example, `OperationController` defines an array of `$allowedIncludes` (`user`, `owner`, `operationType`, `sourceLocation`, `destinationLocation`, `moves`, `moveLines`, etc.) [plugins/webkul/inventories/src/Http/Controllers/API/V1/OperationController.php:27-46](). 

Incoming queries use `QueryBuilder::for()` to bind request parameters to Eloquent models, applying exact and partial filters (`AllowedFilter::exact()`, `AllowedFilter::partial()`), allowed sorts, and pagination before transforming the collection through resource classes like `OperationResource` [plugins/webkul/inventories/src/Http/Controllers/API/V1/OperationController.php:50-75]().

```mermaid
graph TD
    subgraph "HTTP Request"
        APIReq["GET /admin/api/v1/..."] -->| "Query Parameters (filter, sort, include)" | Router["Laravel Router"]
    end

    subgraph "Controller & Query Space"
        Router -->| "Dispatch" | OpCtrl["Webkul\Inventory\Http\Controllers\API\V1\OperationController"]
        OpCtrl -->| "Build Query" | QueryBuilder["Spatie\QueryBuilder\QueryBuilder"]
        QueryBuilder -->| "Apply Filters & Includes" | EloquentModel["Webkul\Inventory\Models\Operation"]
    end

    subgraph "Serialization Space"
        EloquentModel -->| "Paginated Results" | Resource["Webkul\Inventory\Http\Resources\V1\OperationResource"]
        Resource -->| "JSON Response" | ClientResponse["Client"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Diagram: Query Building and Serialization Architecture*

**Sources:**
- `plugins/webkul/inventories/src/Http/Controllers/API/V1/OperationController.php` [plugins/webkul/inventories/src/Http/Controllers/API/V1/OperationController.php:1-430]()

---

## 3. API Documentation with Scribe

AureusERP uses **Scribe** by Knuckles IT to automatically generate comprehensive API documentation from route definitions, form requests, and controller annotations.

### Documentation Artifacts and Configuration

The generated documentation assets reside primarily in the `.scribe/` directory, which maintains structured YAML endpoint descriptions grouped by domain modules:

- `.scribe/endpoints/00.yaml` & `.scribe/endpoints.cache/00.yaml` — Account API Management (Payment terms, journals, etc.) [._scribe/endpoints/00.yaml:1-196](), [._scribe/endpoints.cache/00.yaml:1-198]()
- `.scribe/endpoints/01.yaml` & `.scribe/endpoints.cache/01.yaml` — Inventory API Management (Warehouses, operations) [._scribe/endpoints.cache/01.yaml:1-205](), [._scribe/endpoints/01.yaml:1-205]()
- `.scribe/endpoints/02.yaml` & `.scribe/endpoints.cache/02.yaml` — Partner API Management (Titles, contacts) [._scribe/endpoints/02.yaml:1-218](), [._scribe/endpoints.cache/02.yaml:1-217]()
- `.scribe/endpoints/03.yaml` & `.scribe/endpoints.cache/03.yaml` — Product API Management (Categories, attributes) [._scribe/endpoints/03.yaml:1-207](), [._scribe/endpoints.cache/03.yaml:1-208]()
- `.scribe/endpoints/05.yaml` & `.scribe/endpoints.cache/05.yaml` — Purchase API Management (Vendor price lists) [._scribe/endpoints.cache/05.yaml:1-201](), [._scribe/endpoints/05.yaml:1-201]()

Each YAML specification defines HTTP methods, route URIs, authentication requirements, header schemas, query parameters (such as `include`, `filter[name]`, `sort`, `page`), body parameters, and standard response payloads (status codes 200, 201, 401, 422).

```mermaid
graph TD
    subgraph "Documentation Generation"
        Codebase["Controllers & Form Requests"] -->| "php artisan scribe:generate" | ScribeEngine["Scribe Documentation Engine"]
        ScribeEngine -->| "Reads config/scribe.php" | ConfigFile["config/scribe.php"]
    end

    subgraph "Output Artifacts"
        ScribeEngine -->| "Output YAML Specs" | YamlFiles[".scribe/endpoints/*.yaml"]
        ScribeEngine -->| "Output Cache" | CacheFiles[".scribe/endpoints.cache/*.yaml"]
        YamlFiles -->| "Render HTML Portal" | HtmlDocs["Public API Reference Docs"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Diagram: Scribe Documentation Generation Workflow*

**Sources:**
- `.scribe/endpoints/00.yaml` [._scribe/endpoints/00.yaml:1-196]()
- `.scribe/endpoints.cache/00.yaml` [._scribe/endpoints.cache/00.yaml:1-198]()
- `.scribe/endpoints/01.yaml` [._scribe/endpoints/01.yaml:1-205]()
- `.scribe/endpoints.cache/01.yaml` [._scribe/endpoints.cache/01.yaml:1-205]()
- `.scribe/endpoints/02.yaml` [._scribe/endpoints/02.yaml:1-218]()
- `.scribe/endpoints.cache/02.yaml` [._scribe/endpoints.cache/02.yaml:1-217]()
- `.scribe/endpoints/03.yaml` [._scribe/endpoints/03.yaml:1-207]()
- `.scribe/endpoints.cache/03.yaml` [._scribe/endpoints.cache/03.yaml:1-208]()
- `.scribe/endpoints/05.yaml` [._scribe/endpoints/05.yaml:1-201]()
- `.scribe/endpoints.cache/05.yaml` [._scribe/endpoints.cache/05.yaml:1-201]()

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/Pull_Request.md](.github/Pull_Request.md)
- [.github/workflows/pest_tests.yml](.github/workflows/pest_tests.yml)
- [.github/workflows/playwright_report.yml](.github/workflows/playwright_report.yml)
- [.github/workflows/playwright_tests.yml](.github/workflows/playwright_tests.yml)
- [.gitignore](.gitignore)
- [phpunit.xml](phpunit.xml)
- [plugins/webkul/accounting/tests/Feature/Filament/JournalEntryBalanceTest.php](plugins/webkul/accounting/tests/Feature/Filament/JournalEntryBalanceTest.php)
- [plugins/webkul/accounts/tests/Feature/Workflows/CashRoundingTest.php](plugins/webkul/accounts/tests/Feature/Workflows/CashRoundingTest.php)
- [plugins/webkul/accounts/tests/Feature/Workflows/CreditNoteTest.php](plugins/webkul/accounts/tests/Feature/Workflows/CreditNoteTest.php)
- [plugins/webkul/accounts/tests/Feature/Workflows/CurrencyTest.php](plugins/webkul/accounts/tests/Feature/Workflows/CurrencyTest.php)
- [plugins/webkul/accounts/tests/Feature/Workflows/FiscalPositionTest.php](plugins/webkul/accounts/tests/Feature/Workflows/FiscalPositionTest.php)
- [plugins/webkul/accounts/tests/Feature/Workflows/InvoiceTest.php](plugins/webkul/accounts/tests/Feature/Workflows/InvoiceTest.php)
- [plugins/webkul/accounts/tests/Feature/Workflows/PaymentTermTest.php](plugins/webkul/accounts/tests/Feature/Workflows/PaymentTermTest.php)
- [plugins/webkul/accounts/tests/Feature/Workflows/RefundTest.php](plugins/webkul/accounts/tests/Feature/Workflows/RefundTest.php)
- [plugins/webkul/accounts/tests/Feature/Workflows/TaxGroupTest.php](plugins/webkul/accounts/tests/Feature/Workflows/TaxGroupTest.php)
- [plugins/webkul/accounts/tests/Feature/Workflows/VendorBillTest.php](plugins/webkul/accounts/tests/Feature/Workflows/VendorBillTest.php)
- [plugins/webkul/accounts/tests/Helpers/AccountHelper.php](plugins/webkul/accounts/tests/Helpers/AccountHelper.php)
- [plugins/webkul/inventories/tests/Feature/API/V1/MoveTest.php](plugins/webkul/inventories/tests/Feature/API/V1/MoveTest.php)
- [plugins/webkul/inventories/tests/Feature/Workflows/ScrapTest.php](plugins/webkul/inventories/tests/Feature/Workflows/ScrapTest.php)
- [plugins/webkul/inventories/tests/Helpers/InventoryHelper.php](plugins/webkul/inventories/tests/Helpers/InventoryHelper.php)
- [plugins/webkul/manufacturing/tests/Feature/Workflows/ManufacturingOrderTest.php](plugins/webkul/manufacturing/tests/Feature/Workflows/ManufacturingOrderTest.php)
- [plugins/webkul/manufacturing/tests/Feature/Workflows/OneStepManufacturingOrderTest.php](plugins/webkul/manufacturing/tests/Feature/Workflows/OneStepManufacturingOrderTest.php)
- [plugins/webkul/manufacturing/tests/Feature/Workflows/ThreeStepsManufacturingOrderTest.php](plugins/webkul/manufacturing/tests/Feature/Workflows/ThreeStepsManufacturingOrderTest.php)
- [plugins/webkul/manufacturing/tests/Feature/Workflows/TwoStepsManufacturingOrderTest.php](plugins/webkul/manufacturing/tests/Feature/Workflows/TwoStepsManufacturingOrderTest.php)
- [plugins/webkul/manufacturing/tests/Feature/Workflows/WorkOrderTest.php](plugins/webkul/manufacturing/tests/Feature/Workflows/WorkOrderTest.php)
- [plugins/webkul/partners/tests/Feature/API/V1/AddressTest.php](plugins/webkul/partners/tests/Feature/API/V1/AddressTest.php)
- [plugins/webkul/partners/tests/Feature/API/V1/BankAccountTest.php](plugins/webkul/partners/tests/Feature/API/V1/BankAccountTest.php)
- [plugins/webkul/partners/tests/Feature/API/V1/IndustryTest.php](plugins/webkul/partners/tests/Feature/API/V1/IndustryTest.php)
- [plugins/webkul/partners/tests/Feature/API/V1/PartnerTest.php](plugins/webkul/partners/tests/Feature/API/V1/PartnerTest.php)
- [plugins/webkul/partners/tests/Feature/API/V1/TagTest.php](plugins/webkul/partners/tests/Feature/API/V1/TagTest.php)
- [plugins/webkul/partners/tests/Feature/API/V1/TitleTest.php](plugins/webkul/partners/tests/Feature/API/V1/TitleTest.php)
- [plugins/webkul/projects/tests/Feature/API/V1/MilestoneTest.php](plugins/webkul/projects/tests/Feature/API/V1/MilestoneTest.php)
- [plugins/webkul/projects/tests/Feature/API/V1/ProjectStageTest.php](plugins/webkul/projects/tests/Feature/API/V1/ProjectStageTest.php)
- [plugins/webkul/projects/tests/Feature/API/V1/ProjectTest.php](plugins/webkul/projects/tests/Feature/API/V1/ProjectTest.php)
- [plugins/webkul/projects/tests/Feature/API/V1/TagTest.php](plugins/webkul/projects/tests/Feature/API/V1/TagTest.php)
- [plugins/webkul/projects/tests/Feature/API/V1/TaskStageTest.php](plugins/webkul/projects/tests/Feature/API/V1/TaskStageTest.php)
- [plugins/webkul/projects/tests/Feature/API/V1/TaskTest.php](plugins/webkul/projects/tests/Feature/API/V1/TaskTest.php)
- [plugins/webkul/purchases/tests/Feature/Workflows/PurchaseOrderTest.php](plugins/webkul/purchases/tests/Feature/Workflows/PurchaseOrderTest.php)
- [plugins/webkul/purchases/tests/Feature/Workflows/TwoStepPurchaseOrderTest.php](plugins/webkul/purchases/tests/Feature/Workflows/TwoStepPurchaseOrderTest.php)
- [plugins/webkul/sales/tests/Feature/API/V1/OrderDeliveryTest.php](plugins/webkul/sales/tests/Feature/API/V1/OrderDeliveryTest.php)
- [plugins/webkul/sales/tests/Feature/API/V1/OrderInvoiceTest.php](plugins/webkul/sales/tests/Feature/API/V1/OrderInvoiceTest.php)
- [plugins/webkul/sales/tests/Feature/API/V1/OrderLineTest.php](plugins/webkul/sales/tests/Feature/API/V1/OrderLineTest.php)
- [plugins/webkul/sales/tests/Feature/API/V1/OrderTest.php](plugins/webkul/sales/tests/Feature/API/V1/OrderTest.php)
- [plugins/webkul/sales/tests/Feature/Workflows/ChainedPullRouteSaleOrderTest.php](plugins/webkul/sales/tests/Feature/Workflows/ChainedPullRouteSaleOrderTest.php)
- [plugins/webkul/sales/tests/Feature/Workflows/OneStepSaleOrderTest.php](plugins/webkul/sales/tests/Feature/Workflows/OneStepSaleOrderTest.php)
- [plugins/webkul/sales/tests/Feature/Workflows/SaleOrderTest.php](plugins/webkul/sales/tests/Feature/Workflows/SaleOrderTest.php)
- [plugins/webkul/sales/tests/Feature/Workflows/ThreeStepsSaleOrderTest.php](plugins/webkul/sales/tests/Feature/Workflows/ThreeStepsSaleOrderTest.php)
- [plugins/webkul/sales/tests/Feature/Workflows/TwoStepsSaleOrderTest.php](plugins/webkul/sales/tests/Feature/Workflows/TwoStepsSaleOrderTest.php)
- [plugins/webkul/support/database/factories/UOMFactory.php](plugins/webkul/support/database/factories/UOMFactory.php)
- [plugins/webkul/support/tests/Feature/API/V1/CurrencyTest.php](plugins/webkul/support/tests/Feature/API/V1/CurrencyTest.php)
- [plugins/webkul/support/tests/Helpers/SecurityHelper.php](plugins/webkul/support/tests/Helpers/SecurityHelper.php)
- [plugins/webkul/support/tests/Helpers/TestBootstrapHelper.php](plugins/webkul/support/tests/Helpers/TestBootstrapHelper.php)
- [plugins/webkul/website/src/Services/IpGeolocation.php](plugins/webkul/website/src/Services/IpGeolocation.php)
- [plugins/webkul/website/tests/Feature/VisitorTrackingTest.php](plugins/webkul/website/tests/Feature/VisitorTrackingTest.php)
- [tests/e2e-pw/.gitignore](tests/e2e-pw/.gitignore)
- [tests/e2e-pw/locator/erp_locator.ts](tests/e2e-pw/locator/erp_locator.ts)
- [tests/e2e-pw/package-lock.json](tests/e2e-pw/package-lock.json)
- [tests/e2e-pw/package.json](tests/e2e-pw/package.json)
- [tests/e2e-pw/pages/01_pluginManagement.ts](tests/e2e-pw/pages/01_pluginManagement.ts)
- [tests/e2e-pw/pages/04_salesManagement.ts](tests/e2e-pw/pages/04_salesManagement.ts)
- [tests/e2e-pw/pages/05_purchaseManagement.ts](tests/e2e-pw/pages/05_purchaseManagement.ts)
- [tests/e2e-pw/pages/06_inventoriesManagement.ts](tests/e2e-pw/pages/06_inventoriesManagement.ts)
- [tests/e2e-pw/pages/06_websiteManagement.ts](tests/e2e-pw/pages/06_websiteManagement.ts)
- [tests/e2e-pw/playwright.config.ts](tests/e2e-pw/playwright.config.ts)
- [tests/e2e-pw/setup.ts](tests/e2e-pw/setup.ts)
- [tests/e2e-pw/tests/01_plugins/01_plugins.spec.ts](tests/e2e-pw/tests/01_plugins/01_plugins.spec.ts)
- [tests/e2e-pw/tests/04_sales/01_salesCustomers.spec.ts](tests/e2e-pw/tests/04_sales/01_salesCustomers.spec.ts)
- [tests/e2e-pw/tests/04_sales/02_salesProducts.spec.ts](tests/e2e-pw/tests/04_sales/02_salesProducts.spec.ts)
- [tests/e2e-pw/tests/04_sales/03_salesQuotations.spec.ts](tests/e2e-pw/tests/04_sales/03_salesQuotations.spec.ts)
- [tests/e2e-pw/tests/04_sales/04_salesFlow.spec.ts](tests/e2e-pw/tests/04_sales/04_salesFlow.spec.ts)
- [tests/e2e-pw/tests/05_inventories/01_inventorySettings.spec.ts](tests/e2e-pw/tests/05_inventories/01_inventorySettings.spec.ts)
- [tests/e2e-pw/tests/05_inventories/03_inventoryProducts.spec.ts](tests/e2e-pw/tests/05_inventories/03_inventoryProducts.spec.ts)
- [tests/e2e-pw/tests/05_inventories/04_inventoryOperations.spec.ts](tests/e2e-pw/tests/05_inventories/04_inventoryOperations.spec.ts)
- [tests/e2e-pw/tests/05_inventories/05_inventoryFlow.spec.ts](tests/e2e-pw/tests/05_inventories/05_inventoryFlow.spec.ts)
- [tests/e2e-pw/tests/05_inventories/06_inventoryConfigurations.spec.ts](tests/e2e-pw/tests/05_inventories/06_inventoryConfigurations.spec.ts)

</details>



This page documents the testing strategy of AureusERP, covering the dual-layered testing architecture consisting of Pest PHP feature/workflow tests for backend domain logic and Playwright end-to-end (E2E) browser specifications for UI workflows.

---

## 1. Backend Testing with Pest and PHPUnit

AureusERP utilizes Pest (built on top of PHPUnit) for testing core business logic, API endpoints, module workflows, and database interactions across its modular plugin architecture.

### PHPUnit Test Suites (`phpunit.xml`)
The test execution layout is configured in `phpunit.xml`, which isolates test suites by plugin domain (e.g., `AccountFeature`, `InventoryFeature`, `SaleFeature`, `PurchaseFeature`). Each test suite maps to a dedicated feature directory within its respective plugin [phpunit.xml:7-53]().

```xml
<testsuites>
    <testsuite name="AccountFeature">
        <directory>plugins/webkul/accounts/tests/Feature</directory>
    </testsuite>
    <testsuite name="InventoryFeature">
        <directory>plugins/webkul/inventories/tests/Feature</directory>
    </testsuite>
    <testsuite name="SaleFeature">
        <directory>plugins/webkul/sales/tests/Feature</directory>
    </testsuite>
    <!-- ... -->
</testsuites>
```

### Test Bootstrapping (`TestBootstrapHelper`)
Because AureusERP features a dynamic plugin system where modules can be installed or uninstalled independently, backend feature tests use `TestBootstrapHelper` to programmatically ensure required plugins, database tables, and seeders are loaded before test execution [plugins/webkul/support/tests/Helpers/TestBootstrapHelper.php:11-82]().

```mermaid
graph TD
    subgraph "Test Execution"
        A["Pest Test Case"] -->|Calls| B["TestBootstrapHelper::ensurePluginInstalled()"]
    end
    subgraph "Bootstrap Phase"
        B -->|Checks Schema| C["Schema::hasTable()"]
        C -->|Missing| D["Artisan::call(plugin:install)"]
        D -->|Seeds Data| E["TestBootstrapHelper::ensurePluginSeeded()"]
        E -->|Marks Active| F["TestBootstrapHelper::ensurePluginMarkedInstalled()"]
        F -->|Boots Providers| G["TestBootstrapHelper::bootInstalledPluginProviders()"]
    end
    
    style A fill:#fff,stroke:#000,stroke-width:2px
    style B fill:#fff,stroke:#000,stroke-width:2px
    style C fill:#fff,stroke:#000,stroke-width:2px
    style D fill:#fff,stroke:#000,stroke-width:2px
    style E fill:#fff,stroke:#000,stroke-width:2px
    style F fill:#fff,stroke:#000,stroke-width:2px
    style G fill:#fff,stroke:#000,stroke-width:2px
```

*Figure 1: Pest test bootstrap workflow linking test suites to `TestBootstrapHelper`.*

The helper maps plugin names to their primary database tables (e.g., `'inventories' => 'inventories_operations'`) and handles transactional rollbacks using a dedicated `test_bootstrap` connection [plugins/webkul/support/tests/Helpers/TestBootstrapHelper.php:21-30, 84-110]().

Sources:
- `phpunit.xml` [phpunit.xml:1-72]()
- `plugins/webkul/support/tests/Helpers/TestBootstrapHelper.php` [plugins/webkul/support/tests/Helpers/TestBootstrapHelper.php:1-202]()

---

## 2. End-to-End (E2E) Testing with Playwright

End-to-end user journeys are verified using Playwright, located in `tests/e2e-pw/`. The test suite covers installation, sales workflows, inventory operations, and purchasing configurations.

### Configuration (`playwright.config.ts`)
Playwright execution is governed by `tests/e2e-pw/playwright.config.ts`, which sets default timeouts, reporters (HTML, JSON, and list), and parallel execution parameters [tests/e2e-pw/playwright.config.ts:1-61]().

```typescript
export default defineConfig({
    testDir: "./tests",
    timeout: 420 * 1000,
    expect: { timeout: 50 * 1000 },
    fullyParallel: !!process.env.CI,
    workers: 1,
    use: {
        baseURL: process.env.BASE_URL ?? "http://127.0.0.1:8000",
        actionTimeout: 30 * 1000,
        screenshot: { mode: "only-on-failure", fullPage: true },
    },
});
```

### Locator Architecture (`ErpLocators`)
To shield test specs from changes in Filament's underlying DOM structure, `ErpLocators` centralizes element selectors across plugins [tests/e2e-pw/locator/erp_locator.ts:14-167](). Additionally, `anyDialog` handles Filament modal variations across roles (`role="dialog"` vs `role="alertdialog"`) [tests/e2e-pw/locator/erp_locator.ts:11-13]().

```typescript
export const anyDialog = (page: Page): Locator =>
    page.locator('[role="dialog"], [role="alertdialog"]');
```

### Page Object Pattern
Test specs interact with the ERP via modular Page Objects (e.g., `PluginManagementPage`, `InventoriesManagementPage`, `SalesFlowPage`), encapsulating navigational routes, form interactions, and assertions [tests/e2e-pw/pages/01_pluginManagement.ts:6-27](), [tests/e2e-pw/pages/06_inventoriesManagement.ts:83-100]().

```mermaid
graph TD
    subgraph "Test Spec Space"
        A["inventoryConfigurations.spec.ts"] -->|Instantiates| B["InventoriesManagementPage"]
        C["04_salesFlow.spec.ts"] -->|Instantiates| D["SalesFlowPage"]
    end
    
    subgraph "Page Object Space"
        B -->|Uses| E["ErpLocators"]
        D -->|Uses| E
        B -->|Calls| F["PluginManagementPage"]
    end
    
    subgraph "DOM & Router Space"
        E -->|Queries Selector| G["Filament Panel DOM (/admin/...)"]
    end

    style A fill:#fff,stroke:#000,stroke-width:2px
    style B fill:#fff,stroke:#000,stroke-width:2px
    style C fill:#fff,stroke:#000,stroke-width:2px
    style D fill:#fff,stroke:#000,stroke-width:2px
    style E fill:#fff,stroke:#000,stroke-width:2px
    style F fill:#fff,stroke:#000,stroke-width:2px
    style G fill:#fff,stroke:#000,stroke-width:2px
```

*Figure 2: Architectural mapping from Playwright specs to Page Objects and `ErpLocators`.*

Sources:
- `tests/e2e-pw/playwright.config.ts` [tests/e2e-pw/playwright.config.ts:1-61]()
- `tests/e2e-pw/locator/erp_locator.ts` [tests/e2e-pw/locator/erp_locator.ts:1-167]()
- `tests/e2e-pw/pages/01_pluginManagement.ts` [tests/e2e-pw/pages/01_pluginManagement.ts:1-183]()
- `tests/e2e-pw/pages/06_inventoriesManagement.ts` [tests/e2e-pw/pages/06_inventoriesManagement.ts:83-204]()

---

## 3. Continuous Integration Pipelines

Automated testing is enforced on every push and pull request via GitHub Actions workflows.

### Pest Workflow (`pest_tests.yml`)
The Pest CI workflow spins up MySQL and PostgreSQL database services, sets up PHP 8.3, runs the `php artisan erp:install` command, and executes the Pest test suite [`.github/workflows/pest_tests.yml:1-92`]().

### Playwright Workflow (`playwright_tests.yml`)
The Playwright CI workflow sets up sharded jobs (`shard_index: [1..6]`) across database engines, compiles assets, launches the local Laravel server via `php artisan serve`, and executes E2E specs [`.github/workflows/playwright_tests.yml:16-190`]().

Sources:
- `.github/workflows/pest_tests.yml` [.github/workflows/pest_tests.yml:1-92]()
- `.github/workflows/playwright_tests.yml` [.github/workflows/playwright_tests.yml:1-190]()

---

# Page: Configuration, Build and Deployment

# Configuration, Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/Pull_Request.md](.github/Pull_Request.md)
- [.github/workflows/pest_tests.yml](.github/workflows/pest_tests.yml)
- [.github/workflows/playwright_report.yml](.github/workflows/playwright_report.yml)
- [.github/workflows/playwright_tests.yml](.github/workflows/playwright_tests.yml)
- [.gitignore](.gitignore)
- [bootstrap/providers.php](bootstrap/providers.php)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [plugins/webkul/blogs/package.json](plugins/webkul/blogs/package.json)
- [plugins/webkul/blogs/postcss.config.js](plugins/webkul/blogs/postcss.config.js)
- [plugins/webkul/blogs/resources/css/index.css](plugins/webkul/blogs/resources/css/index.css)
- [plugins/webkul/blogs/resources/dist/blogs.css](plugins/webkul/blogs/resources/dist/blogs.css)
- [plugins/webkul/blogs/tailwind.config.js](plugins/webkul/blogs/tailwind.config.js)
- [plugins/webkul/contacts/src/ContactPlugin.php](plugins/webkul/contacts/src/ContactPlugin.php)
- [plugins/webkul/employees/src/EmployeePlugin.php](plugins/webkul/employees/src/EmployeePlugin.php)
- [plugins/webkul/inventories/src/InventoryPlugin.php](plugins/webkul/inventories/src/InventoryPlugin.php)
- [plugins/webkul/invoices/src/InvoicePlugin.php](plugins/webkul/invoices/src/InvoicePlugin.php)
- [plugins/webkul/projects/src/ProjectPlugin.php](plugins/webkul/projects/src/ProjectPlugin.php)
- [plugins/webkul/purchases/src/PurchasePlugin.php](plugins/webkul/purchases/src/PurchasePlugin.php)
- [plugins/webkul/recruitments/src/RecruitmentPlugin.php](plugins/webkul/recruitments/src/RecruitmentPlugin.php)
- [plugins/webkul/sales/src/SalePlugin.php](plugins/webkul/sales/src/SalePlugin.php)
- [plugins/webkul/support/src/SupportPlugin.php](plugins/webkul/support/src/SupportPlugin.php)
- [plugins/webkul/support/tests/Helpers/SecurityHelper.php](plugins/webkul/support/tests/Helpers/SecurityHelper.php)
- [plugins/webkul/time-off/src/TimeOffPlugin.php](plugins/webkul/time-off/src/TimeOffPlugin.php)
- [plugins/webkul/website/package.json](plugins/webkul/website/package.json)
- [plugins/webkul/website/postcss.config.js](plugins/webkul/website/postcss.config.js)
- [plugins/webkul/website/resources/css/index.css](plugins/webkul/website/resources/css/index.css)
- [plugins/webkul/website/resources/dist/website.css](plugins/webkul/website/resources/dist/website.css)
- [plugins/webkul/website/resources/views/filament/customer/footer/index.blade.php](plugins/webkul/website/resources/views/filament/customer/footer/index.blade.php)
- [plugins/webkul/website/resources/views/filament/customer/header/auth-links.blade.php](plugins/webkul/website/resources/views/filament/customer/header/auth-links.blade.php)
- [plugins/webkul/website/resources/views/filament/customer/pages/homepage.blade.php](plugins/webkul/website/resources/views/filament/customer/pages/homepage.blade.php)
- [plugins/webkul/website/resources/views/filament/customer/resources/page/pages/view-record.blade.php](plugins/webkul/website/resources/views/filament/customer/resources/page/pages/view-record.blade.php)
- [plugins/webkul/website/src/WebsitePlugin.php](plugins/webkul/website/src/WebsitePlugin.php)
- [plugins/webkul/website/tailwind.config.js](plugins/webkul/website/tailwind.config.js)
- [postcss.config.js](postcss.config.js)
- [public/css/blogs/blogs.css](public/css/blogs/blogs.css)
- [public/css/filament/filament/app.css](public/css/filament/filament/app.css)
- [public/css/website/website.css](public/css/website/website.css)
- [public/js/filament/filament/app.js](public/js/filament/filament/app.js)
- [public/js/filament/forms/components/code-editor.js](public/js/filament/forms/components/code-editor.js)
- [public/js/filament/forms/components/date-time-picker.js](public/js/filament/forms/components/date-time-picker.js)
- [public/js/filament/forms/components/file-upload.js](public/js/filament/forms/components/file-upload.js)
- [public/js/filament/forms/components/markdown-editor.js](public/js/filament/forms/components/markdown-editor.js)
- [public/js/filament/forms/components/rich-editor.js](public/js/filament/forms/components/rich-editor.js)
- [public/js/filament/forms/components/select.js](public/js/filament/forms/components/select.js)
- [public/js/filament/schemas/schemas.js](public/js/filament/schemas/schemas.js)
- [public/js/filament/support/support.js](public/js/filament/support/support.js)
- [public/js/filament/tables/components/columns/select.js](public/js/filament/tables/components/columns/select.js)
- [public/js/filament/tables/tables.js](public/js/filament/tables/tables.js)
- [public/js/filament/widgets/components/chart.js](public/js/filament/widgets/components/chart.js)
- [public/js/filament/widgets/components/stats-overview/stat/chart.js](public/js/filament/widgets/components/stats-overview/stat/chart.js)
- [routes/web.php](routes/web.php)
- [tests/e2e-pw/.gitignore](tests/e2e-pw/.gitignore)
- [tests/e2e-pw/locator/erp_locator.ts](tests/e2e-pw/locator/erp_locator.ts)
- [tests/e2e-pw/package-lock.json](tests/e2e-pw/package-lock.json)
- [tests/e2e-pw/package.json](tests/e2e-pw/package.json)
- [tests/e2e-pw/pages/01_pluginManagement.ts](tests/e2e-pw/pages/01_pluginManagement.ts)
- [tests/e2e-pw/pages/04_salesManagement.ts](tests/e2e-pw/pages/04_salesManagement.ts)
- [tests/e2e-pw/pages/05_purchaseManagement.ts](tests/e2e-pw/pages/05_purchaseManagement.ts)
- [tests/e2e-pw/pages/06_inventoriesManagement.ts](tests/e2e-pw/pages/06_inventoriesManagement.ts)
- [tests/e2e-pw/pages/06_websiteManagement.ts](tests/e2e-pw/pages/06_websiteManagement.ts)
- [tests/e2e-pw/playwright.config.ts](tests/e2e-pw/playwright.config.ts)
- [tests/e2e-pw/setup.ts](tests/e2e-pw/setup.ts)
- [tests/e2e-pw/tests/01_plugins/01_plugins.spec.ts](tests/e2e-pw/tests/01_plugins/01_plugins.spec.ts)
- [tests/e2e-pw/tests/04_sales/01_salesCustomers.spec.ts](tests/e2e-pw/tests/04_sales/01_salesCustomers.spec.ts)
- [tests/e2e-pw/tests/04_sales/02_salesProducts.spec.ts](tests/e2e-pw/tests/04_sales/02_salesProducts.spec.ts)
- [tests/e2e-pw/tests/04_sales/03_salesQuotations.spec.ts](tests/e2e-pw/tests/04_sales/03_salesQuotations.spec.ts)
- [tests/e2e-pw/tests/04_sales/04_salesFlow.spec.ts](tests/e2e-pw/tests/04_sales/04_salesFlow.spec.ts)
- [tests/e2e-pw/tests/05_inventories/01_inventorySettings.spec.ts](tests/e2e-pw/tests/05_inventories/01_inventorySettings.spec.ts)
- [tests/e2e-pw/tests/05_inventories/03_inventoryProducts.spec.ts](tests/e2e-pw/tests/05_inventories/03_inventoryProducts.spec.ts)
- [tests/e2e-pw/tests/05_inventories/04_inventoryOperations.spec.ts](tests/e2e-pw/tests/05_inventories/04_inventoryOperations.spec.ts)
- [tests/e2e-pw/tests/05_inventories/05_inventoryFlow.spec.ts](tests/e2e-pw/tests/05_inventories/05_inventoryFlow.spec.ts)
- [tests/e2e-pw/tests/05_inventories/06_inventoryConfigurations.spec.ts](tests/e2e-pw/tests/05_inventories/06_inventoryConfigurations.spec.ts)

</details>



## Purpose and Scope
This section details the engineering infrastructure governing AureusERP, covering configuration files, application bootstrapping, routing, dependency management, database installation pipelines, production hardening, and continuous integration/continuous deployment (CI/CD) pipelines via GitHub Actions.

---

## 1. Configuration Architecture and Environment Settings

AureusERP leverages standard Laravel configuration patterns housed in the `config/` directory combined with environment variables defined in `.env` files (initialized via `.env.example`). Because of the modular plugin architecture (`wikimedia/composer-merge-plugin`), individual packages contribute their own configuration files and migrations which are auto-discovered or merged during the application boot lifecycle [composer.json:38-93]().

The environment setup routine during CI/CD execution demonstrates how database drivers (MySQL vs. PostgreSQL), application keys, and debugging flags are injected into `.env` prior to test execution or deployment [.github/workflows/playwright_tests.yml:120-133]().

```mermaid
graph TD
    Env[".env File"] --> Config["Laravel config/ Loader"]
    Config --> App["Application Services"]
    Plugins["plugins/*/*/config/"] --> MergePlugin["wikimedia/composer-merge-plugin"]
    MergePlugin --> Config
    
    sub: "Code Entities"
    Config -.-> C1["config/app.php"]
    Config -.-> C2["config/database.php"]
    Config -.-> C3["config/filament.php"]
```
*Figure 15.3.1: Configuration data flow merging core and plugin configuration parameters.*

**Sources:**
- `composer.json` [composer.json:38-93]()
- `.github/workflows/playwright_tests.yml` [.github/workflows/playwright_tests.yml:120-133]()

---

## 2. Application Bootstrap and Route Registration

Application service providers are registered centrally within the Laravel framework bootstrap pipeline. Core web routes are kept minimal, relying primarily on Filament panel routing providers while routing unauthenticated users to login endpoints via `routes/web.php` [routes/web.php:1-6]().

```php
Route::redirect('/admin-login', '/admin/login')
    ->name('login');
```
*[routes/web.php:5-6]()*

**Sources:**
- `routes/web.php` [routes/web.php:1-6]()

---

## 3. Database Migrations, Seeders and the Installation Pipeline

Database initialization and schema provisioning are handled by the custom Artisan command `erp:install`. This command runs database migrations, configures default roles/permissions (via Filament Shield), and seeds administrative users and company defaults.

During automated test suites (Pest and Playwright), the installer is executed in non-interactive mode with force flags [.github/workflows/pest_tests.yml:83-90]():

```bash
php artisan erp:install \
  --force \
  --admin-name="Example" \
  --admin-email="admin@example.com" \
  --admin-password="admin123"
```

```mermaid
graph TD
    CLI["php artisan erp:install"] --> Migrations["Database Migrations"]
    Migrations --> Shield["Filament Shield Setup"]
    Shield --> Seeders["Database Seeders"]
    Seeders --> AdminUser["Default Admin User Created"]

    sub: "Code Entities"
    CLI -.-> Cmd["ErpInstallCommand"]
    Seeders -.-> DatabaseSeeder["DatabaseSeeder.php"]
```
*Figure 15.3.2: Database provisioning flow executed by the installation command.*

**Sources:**
- `.github/workflows/pest_tests.yml` [.github/workflows/pest_tests.yml:83-90]()
- `.github/workflows/playwright_tests.yml` [.github/workflows/playwright_tests.yml:166-173]()

---

## 4. Dependencies, Composer Merge Plugin and Asset Compilation

AureusERP manages PHP dependencies via Composer [composer.json:11-39]() and utilizes `wikimedia/composer-merge-plugin` to dynamically aggregate `composer.json` files from all active plugins located under `plugins/*/*/composer.json` [composer.json:89-94]().

### Composer Script Hooks
Composer is configured with post-autoload-dump and post-update-cmd hooks to streamline package discovery and asset publishing [composer.json:63-71]():
- `Illuminate\Foundation\ComposerScripts::postAutoloadDump`
- `php artisan package:discover --ansi`
- `php artisan filament:upgrade`
- `php artisan vendor:publish --tag=laravel-assets --ansi --force`

Front-end assets leverage Vite and Tailwind CSS. The root and plugin workspaces compile modern Javascript and CSS bundles utilized by Filament panels and custom components.

**Sources:**
- `composer.json` [composer.json:11-104]()

---

## 5. Production Deployment and Docker Environments

Transitioning an AureusERP instance from local development to production requires environment hardening and cache optimization. As observed in automated CI pipelines prior to end-to-end testing, production deployment sequences follow these steps [.github/workflows/playwright_tests.yml:174-179]():

1. Update `APP_ENV` to `production` in `.env` [.github/workflows/playwright_tests.yml:176]()
2. Enforce HTTPS schemes in service providers if applicable [.github/workflows/playwright_tests.yml:177]()
3. Clear and rebuild application configuration caches via `php artisan config:clear` [.github/workflows/playwright_tests.yml:178-179]()

```mermaid
sequenceDiagram
    participant CI as CI/CD Pipeline / Deployer
    participant Env as .env File
    participant Artisan as Artisan CLI
    participant Server as Laravel HTTP Server

    CI->>Env: Set APP_ENV=production & APP_DEBUG=false
    CI->>Artisan: php artisan config:clear
    CI->>Artisan: php artisan route:cache
    CI->>Artisan: php artisan view:cache
    CI->>Server: php artisan serve or FrankenPHP/Nginx
    Server-->>CI: Application Ready (Production Mode)
```
*Figure 15.3.3: Production deployment lifecycle sequence.*

**Sources:**
- `.github/workflows/playwright_tests.yml` [.github/workflows/playwright_tests.yml:174-179]()

---

## 6. Continuous Integration and CI/CD Workflows

AureusERP utilizes GitHub Actions for automated regression testing and browser validation across multiple database engines (MySQL and PostgreSQL).

### Pest Test Workflow (`pest_tests.yml`)
Runs PHP unit and feature tests using Pest across matrix environments [.github/workflows/pest_tests.yml:1-92]():
- **Matrix:** PHP 8.3, MySQL 8.0 & PostgreSQL 16 [.github/workflows/pest_tests.yml:16-17]()
- **Services:** Spawns health-checked database containers [.github/workflows/pest_tests.yml:39-51]()
- **Execution:** Installs dependencies, generates application keys, runs `erp:install`, and executes `vendor/bin/pest` [.github/workflows/pest_tests.yml:64-92]()

### Playwright E2E Test Workflow (`playwright_tests.yml`)
Executes browser-based end-to-end tests across sharded matrix jobs [.github/workflows/playwright_tests.yml:1-190]():
- **Matrix:** Shards (1-6) over MySQL and PostgreSQL [._github/workflows/playwright_tests.yml:21-26]()
- **Setup:** Installs Node.js dependencies, configures Playwright browsers, sets up test `.env` files, builds the application database via `php artisan erp:install`, and launches `php artisan serve` [._github/workflows/playwright_tests.yml:110-185]()

**Sources:**
- `.github/workflows/pest_tests.yml` [.github/workflows/pest_tests.yml:1-92]()
- `.github/workflows/playwright_tests.yml` [.github/workflows/playwright_tests.yml:1-190]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [plugins/webkul/accounts/src/AccountManager.php](plugins/webkul/accounts/src/AccountManager.php)
- [plugins/webkul/accounts/src/AccountServiceProvider.php](plugins/webkul/accounts/src/AccountServiceProvider.php)
- [plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Actions/PayAction.php](plugins/webkul/accounts/src/Filament/Resources/InvoiceResource/Actions/PayAction.php)
- [plugins/webkul/accounts/src/Filament/Resources/JournalResource.php](plugins/webkul/accounts/src/Filament/Resources/JournalResource.php)
- [plugins/webkul/accounts/src/Models/Journal.php](plugins/webkul/accounts/src/Models/Journal.php)
- [plugins/webkul/accounts/src/Models/Move.php](plugins/webkul/accounts/src/Models/Move.php)
- [plugins/webkul/accounts/src/Models/MoveLine.php](plugins/webkul/accounts/src/Models/MoveLine.php)
- [plugins/webkul/accounts/src/Models/Payment.php](plugins/webkul/accounts/src/Models/Payment.php)
- [plugins/webkul/accounts/src/Models/PaymentRegister.php](plugins/webkul/accounts/src/Models/PaymentRegister.php)
- [plugins/webkul/accounts/src/Models/Tax.php](plugins/webkul/accounts/src/Models/Tax.php)
- [plugins/webkul/accounts/src/TaxManager.php](plugins/webkul/accounts/src/TaxManager.php)
- [plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/ScrapResource/Pages/CreateScrap.php](plugins/webkul/inventories/src/Filament/Clusters/Operations/Resources/ScrapResource/Pages/CreateScrap.php)
- [plugins/webkul/inventories/src/Http/Controllers/API/V1/QuantityController.php](plugins/webkul/inventories/src/Http/Controllers/API/V1/QuantityController.php)
- [plugins/webkul/inventories/src/Http/Controllers/API/V1/ScrapController.php](plugins/webkul/inventories/src/Http/Controllers/API/V1/ScrapController.php)
- [plugins/webkul/inventories/src/InventoryManager.php](plugins/webkul/inventories/src/InventoryManager.php)
- [plugins/webkul/inventories/src/InventoryServiceProvider.php](plugins/webkul/inventories/src/InventoryServiceProvider.php)
- [plugins/webkul/inventories/src/Models/Concerns/ChecksCrossCompanyTransfer.php](plugins/webkul/inventories/src/Models/Concerns/ChecksCrossCompanyTransfer.php)
- [plugins/webkul/inventories/src/Models/Location.php](plugins/webkul/inventories/src/Models/Location.php)
- [plugins/webkul/inventories/src/Models/Move.php](plugins/webkul/inventories/src/Models/Move.php)
- [plugins/webkul/inventories/src/Models/MoveLine.php](plugins/webkul/inventories/src/Models/MoveLine.php)
- [plugins/webkul/inventories/src/Models/Operation.php](plugins/webkul/inventories/src/Models/Operation.php)
- [plugins/webkul/inventories/src/Models/ProductQuantity.php](plugins/webkul/inventories/src/Models/ProductQuantity.php)
- [plugins/webkul/inventories/src/Models/Scrap.php](plugins/webkul/inventories/src/Models/Scrap.php)
- [plugins/webkul/inventories/tests/Feature/Workflows/OperationChangeTest.php](plugins/webkul/inventories/tests/Feature/Workflows/OperationChangeTest.php)
- [plugins/webkul/manufacturing/src/ManufacturingServiceProvider.php](plugins/webkul/manufacturing/src/ManufacturingServiceProvider.php)
- [plugins/webkul/manufacturing/src/Models/Warehouse.php](plugins/webkul/manufacturing/src/Models/Warehouse.php)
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
- [plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource/Actions/ConfirmAction.php](plugins/webkul/purchases/src/Filament/Admin/Clusters/Orders/Resources/OrderResource/Actions/ConfirmAction.php)
- [plugins/webkul/purchases/src/Models/OrderLine.php](plugins/webkul/purchases/src/Models/OrderLine.php)
- [plugins/webkul/purchases/src/PurchaseOrder.php](plugins/webkul/purchases/src/PurchaseOrder.php)
- [plugins/webkul/purchases/src/PurchaseServiceProvider.php](plugins/webkul/purchases/src/PurchaseServiceProvider.php)
- [plugins/webkul/sales/src/SaleManager.php](plugins/webkul/sales/src/SaleManager.php)
- [plugins/webkul/sales/src/SaleServiceProvider.php](plugins/webkul/sales/src/SaleServiceProvider.php)
- [plugins/webkul/support/resources/lang/ar/support.php](plugins/webkul/support/resources/lang/ar/support.php)
- [plugins/webkul/support/resources/lang/en/support.php](plugins/webkul/support/resources/lang/en/support.php)
- [plugins/webkul/support/resources/lang/es/support.php](plugins/webkul/support/resources/lang/es/support.php)
- [plugins/webkul/support/resources/lang/fr/support.php](plugins/webkul/support/resources/lang/fr/support.php)
- [plugins/webkul/support/resources/lang/pt_BR/support.php](plugins/webkul/support/resources/lang/pt_BR/support.php)
- [plugins/webkul/support/src/Exceptions/CrossCompanyException.php](plugins/webkul/support/src/Exceptions/CrossCompanyException.php)
- [plugins/webkul/support/src/Filament/Concerns/HandlesCrossCompanyException.php](plugins/webkul/support/src/Filament/Concerns/HandlesCrossCompanyException.php)
- [plugins/webkul/support/src/Models/Currency.php](plugins/webkul/support/src/Models/Currency.php)
- [plugins/webkul/support/src/Support/CompanyConsistencyGuard.php](plugins/webkul/support/src/Support/CompanyConsistencyGuard.php)
- [plugins/webkul/support/src/SupportServiceProvider.php](plugins/webkul/support/src/SupportServiceProvider.php)
- [plugins/webkul/support/src/Traits/BelongsToCompany.php](plugins/webkul/support/src/Traits/BelongsToCompany.php)
- [plugins/webkul/support/src/Traits/ChecksCompanyConsistency.php](plugins/webkul/support/src/Traits/ChecksCompanyConsistency.php)
- [plugins/webkul/support/src/Traits/HasFilamentDefaults.php](plugins/webkul/support/src/Traits/HasFilamentDefaults.php)
- [plugins/webkul/support/src/Traits/PDFHandler.php](plugins/webkul/support/src/Traits/PDFHandler.php)
- [plugins/webkul/support/src/helpers.php](plugins/webkul/support/src/helpers.php)
- [plugins/webkul/support/tests/Feature/Workflows/CompanyWriteIsolationTest.php](plugins/webkul/support/tests/Feature/Workflows/CompanyWriteIsolationTest.php)
- [public/css/point-of-sale/point-of-sale.css](public/css/point-of-sale/point-of-sale.css)

</details>



This wiki page provides formal technical definitions, implementation details, and codebase pointers for AureusERP's domain-specific concepts, architectural patterns, core models, and service facades.

---

## 1. Core Domain Models

### Move
A polymorphic concept representing either a stock movement transaction in inventory or a double-entry journal entry in accounting. 
* **Inventory Move**: Represents the physical or logical transfer of a specific product quantity between locations (`Webkul\Inventory\Models\Move`). It tracks states like `draft`, `waiting`, `confirmed`, `assigned`, and `done` [plugins/webkul/inventories/src/Models/Move.php:33-100]().
* **Accounting Move**: Represents financial documents such as customer invoices, vendor bills, credit notes, and journal entries (`Webkul\Account\Models\Move`), handling statuses (`draft`, `posted`, `cancel`) and payment states (`not_paid`, `paid`, `partial`) [plugins/webkul/accounts/src/Models/Move.php:38-124]().

### MoveLine
A detailed line-item component associated with a `Move`.
* **Inventory Move Line**: Breaks down a stock move into finer tracking details, including serial numbers, lots, and precise quantities assigned to an operation.
* **Accounting Move Line**: Represents individual debit and credit ledger rows (`Webkul\Account\Models\MoveLine`) linked to specific accounts, analytic distributions, and tax lines [plugins/webkul/accounts/src/Models/MoveLine.php:30-88]().

### Quant (Product Quantity)
The foundational unit for physical inventory tracking (`Webkul\Inventory\Models\ProductQuantity`). A quant records the exact on-hand quantity, reserved quantity, counted quantity, and difference quantity for a specific product at a specific warehouse location, optionally constrained by a lot, package, or partner [plugins/webkul/inventories/src/Models/ProductQuantity.php:26-52]().

### Operation (Transfer)
An overarching warehouse transaction group (`Webkul\Inventory\Models\Operation`) that bundles multiple inventory `Move` instances [plugins/webkul/inventories/src/Model/Operation.php](). Operations categorize warehouse workflows into receipts, deliveries, internal transfers, and dropships.

```mermaid
graph TD
    Op["Operation (Transfer)"] --> M1["Move 1 (Product A)"]
    Op --> M2["Move 2 (Product B)"]
    M1 --> ML1["MoveLine (Lot / Serial)"]
    M1 --> Quant["ProductQuantity (Quant)"]
```
*Sources: [plugins/webkul/inventories/src/InventoryManager.php:21-32](), [plugins/webkul/inventories/src/Models/Move.php:33-100](), [plugins/webkul/inventories/src/Models/ProductQuantity.php:26-52]()*

---

## 2. Procurement & Manufacturing Concepts

### Requisition (Purchase Agreement)
A procurement framework document (`Webkul\Purchase\Models\Requisition`) that establishes purchasing agreements, calls for bids, or blanket orders with vendors before generating formal Requests for Quotations (RFQs) or Purchase Orders.

### BoM (Bill of Materials)
A structured recipe defining the component hierarchy, quantities, and operations required to manufacture a finished or kit product (`Webkul\Manufacturing\Models\BillOfMaterial`). BoMs drive multi-level manufacturing orders, component reservations, and kit expansions during sales order processing.

```mermaid
graph TD
    NL_BoM["Bill of Materials (BoM)"] --> Code_BoM["Webkul\Manufacturing\Models\BillOfMaterial"]
    NL_Req["Purchase Agreement / Requisition"] --> Code_Req["Webkul\Purchase\Models\Requisition"]
    NL_Op["Warehouse Operation"] --> Code_Op["Webkul\Inventory\Models\Operation"]
    
    Code_BoM --> Code_MO["Manufacturing Order"]
    Code_Req --> Code_PO["Purchase Order / RFQ"]
    Code_Op --> Code_Move["Inventory Move Collection"]
```
*Sources: [plugins/webkul/purchases/src/PurchaseOrder.php:14-22](), [plugins/webkul/inventories/src/InventoryManager.php:21-32]()*

---

## 3. POS & Support Infrastructure

### Till
The offline-first frontend state container and Vue application engine (`Webkul\PointOfSale` Vue store) running in POS terminals [plugins/webkul/point-of-sale/resources/js/till/store/till.js:91-105](). It manages local IndexedDB persistence, cart calculations, tax engines, offline sync queues, and active register sessions.

### Chatter
A cross-cutting messaging, activity logging, and communication subsystem (`Webkul\Chatter\Traits\HasChatter`, `Webkul\Chatter\Traits\HasLogActivity`) attached to core Eloquent models [plugins/webkul/accounts/src/Models/Move.php:42](). It enables record-level comments, audit trail logging, and scheduled task management.

### Plugin
The modular architectural package unit (`Webkul\PluginManager\Package`) used across AureusERP [plugins/webkul/accounts/src/AccountServiceProvider.php:47-52](). Each plugin functions as an independent Laravel package with its own service providers, migrations, seeders, Filament resources, and API routes managed by the central plugin loader.

```mermaid
graph TD
    NL_Till["POS Till Frontend App"] --> Code_Till["Webkul\PointOfSale (till.js)"]
    NL_Chatter["Activity & Audit Chatter"] --> Code_Chatter["Webkul\Chatter\Traits\HasChatter"]
    NL_Plugin["Modular Plugin Unit"] --> Code_Plugin["Webkul\PluginManager\Package"]
    
    Code_Till --> Code_Sync["SyncQueue & IndexedDB"]
    Code_Chatter --> Code_Log["HasLogActivity"]
    Code_Plugin --> Code_SP["PackageServiceProvider"]
```
*Sources: [plugins/webkul/accounts/src/Models/Move.php:38-43](), [plugins/webkul/accounts/src/AccountServiceProvider.php:47-52](), [plugins/webkul/support/src/SupportServiceProvider.php:32-41](), [plugins/webkul/point-of-sale/resources/js/till/store/till.js:91-105]()*

---

## 4. Multi-Tenancy, Scopes & UI Patterns

### CompanyScope
A global Eloquent query scope (`Webkul\Support\Models\Scopes\CompanyScope`) that restricts database queries to the user's active company context (`CompanyContext`), ensuring data isolation in multi-tenant deployments [plugins/webkul/accounts/src/Models/MoveLine.php:25]().

### Preset View (Saved View)
A user interface pattern allowing custom filters, groupings, and column configurations to be saved within Filament resources for rapid data analysis and quick navigation.

### Domain Service Facades
Architectural entry points that encapsulate complex domain workflows into clean service APIs:
* `InventoryManager`: Orchestrates transfers, reservations, backorders, and push-pull rules [plugins/webkul/inventories/src/InventoryManager.php:21-32]().
* `SaleManager`: Orchestrates quotation confirmations, procurement requests, and invoice generation [plugins/webkul/sales/src/SaleManager.php:14-22]().
* `AccountManager`: Handles double-entry postings, reversals, and reconciliation [plugins/webkul/accounts/src/AccountManager.php:17-26]().
* `PurchaseOrder`: Manages RFQs, receipts, and vendor bill creation [plugins/webkul/purchases/src/PurchaseOrder.php:14-22]().

```mermaid
graph TD
    NL_Scope["Company Multi-Tenancy Scope"] --> Code_Scope["Webkul\Support\Models\Scopes\CompanyScope"]
    NL_InvFacade["Inventory Domain Service"] --> Code_Inv["Webkul\Inventory\InventoryManager"]
    NL_SaleFacade["Sales Domain Service"] --> Code_Sale["Webkul\Sale\SaleManager"]
    NL_AccFacade["Accounting Domain Service"] --> Code_Acc["Webkul\Account\AccountManager"]
    NL_PurFacade["Purchasing Domain Service"] --> Code_Pur["Webkul\Purchase\PurchaseOrder"]
    
    Code_Scope --> Code_Model["Eloquent Models"]
    Code_Inv --> Code_Workflow["TransferWorkflow"]
    Code_Sale --> Code_Invoicer["OrderWorkflow & Invoicer"]
    Code_Acc --> Code_MoveWorkflow["MoveWorkflow"]
    Code_Pur --> Code_Receipts["ReceiptPlanner"]
```
*Sources: [plugins/webkul/inventories/src/InventoryManager.php:21-32](), [plugins/webkul/sales/src/SaleManager.php:14-22](), [plugins/webkul/accounts/src/AccountManager.php:17-26](), [plugins/webkul/purchases/src/PurchaseOrder.php:14-22](), [plugins/webkul/accounts/src/Models/MoveLine.php:25]()*

---