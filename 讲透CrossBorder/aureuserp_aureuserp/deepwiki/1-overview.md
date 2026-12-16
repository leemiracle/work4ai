<!-- source: DeepWiki mcp.deepwiki.com · repo aureuserp/aureuserp · page 1 Overview · fetched 2026-11-17 -->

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

