<!-- source: DeepWiki mcp.deepwiki.com · repo akaunting/akaunting · page 4 Module System and App Marketplace · fetched 2026-11-12 -->

# Module System and App Marketplace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Abstracts/Listeners/Update.php](app/Abstracts/Listeners/Update.php)
- [app/Console/Commands/FinishUpdate.php](app/Console/Commands/FinishUpdate.php)
- [app/Console/Commands/Update.php](app/Console/Commands/Update.php)
- [app/Http/Controllers/Install/Updates.php](app/Http/Controllers/Install/Updates.php)
- [app/Http/Controllers/Modules/Item.php](app/Http/Controllers/Modules/Item.php)
- [app/Http/Controllers/Modules/My.php](app/Http/Controllers/Modules/My.php)
- [app/Http/Controllers/Modules/Tiles.php](app/Http/Controllers/Modules/Tiles.php)
- [app/Interfaces/Listener/ShouldUpdateAllCompanies.php](app/Interfaces/Listener/ShouldUpdateAllCompanies.php)
- [app/Jobs/Install/DisableModule.php](app/Jobs/Install/DisableModule.php)
- [app/Jobs/Install/DownloadModule.php](app/Jobs/Install/DownloadModule.php)
- [app/Jobs/Install/EnableModule.php](app/Jobs/Install/EnableModule.php)
- [app/Jobs/Install/FinishUpdate.php](app/Jobs/Install/FinishUpdate.php)
- [app/Jobs/Install/InstallModule.php](app/Jobs/Install/InstallModule.php)
- [app/Jobs/Install/UninstallModule.php](app/Jobs/Install/UninstallModule.php)
- [app/Traits/Modules.php](app/Traits/Modules.php)
- [app/Traits/Settings.php](app/Traits/Settings.php)
- [app/Traits/SiteApi.php](app/Traits/SiteApi.php)
- [app/Utilities/Info.php](app/Utilities/Info.php)
- [app/Utilities/Versions.php](app/Utilities/Versions.php)
- [app/View/Components/Link.php](app/View/Components/Link.php)
- [resources/assets/js/components/AkauntingCountdown.vue](resources/assets/js/components/AkauntingCountdown.vue)
- [resources/assets/js/components/AkauntingSwitch.vue](resources/assets/js/components/AkauntingSwitch.vue)
- [resources/lang/en-GB/modules.php](resources/lang/en-GB/modules.php)
- [resources/views/components/form/group/switch.blade.php](resources/views/components/form/group/switch.blade.php)
- [resources/views/components/layouts/modules/show/buttons.blade.php](resources/views/components/layouts/modules/show/buttons.blade.php)
- [resources/views/components/layouts/modules/show/information.blade.php](resources/views/components/layouts/modules/show/information.blade.php)
- [resources/views/components/layouts/modules/show/price.blade.php](resources/views/components/layouts/modules/show/price.blade.php)
- [resources/views/components/layouts/modules/show/toggle.blade.php](resources/views/components/layouts/modules/show/toggle.blade.php)
- [resources/views/components/link/index.blade.php](resources/views/components/link/index.blade.php)
- [resources/views/components/link/loading.blade.php](resources/views/components/link/loading.blade.php)
- [resources/views/install/updates/edit.blade.php](resources/views/install/updates/edit.blade.php)
- [resources/views/install/updates/index.blade.php](resources/views/install/updates/index.blade.php)
- [resources/views/modules/home/index.blade.php](resources/views/modules/home/index.blade.php)
- [resources/views/modules/item/documentation.blade.php](resources/views/modules/item/documentation.blade.php)
- [resources/views/modules/item/pre_sale.blade.php](resources/views/modules/item/pre_sale.blade.php)
- [resources/views/modules/item/show.blade.php](resources/views/modules/item/show.blade.php)
- [resources/views/modules/my/index.blade.php](resources/views/modules/my/index.blade.php)
- [resources/views/modules/tiles/index.blade.php](resources/views/modules/tiles/index.blade.php)

</details>



The purpose of this page is to provide a high-level overview of the Akaunting module and app ecosystem, its integration with `api.akaunting.com` for discovery and licensing, the Composer `installer-paths` architecture, and how modules extend core accounting functionality. 

As a PARENT page, this document summarizes the system architecture and delegates deep technical implementation details to its designated child pages:
- For module discovery, the API client trait, subscription validation, installation pipeline, and UI, see [Module Management and Marketplace](#4.1).
- For core/module version checking, update execution workflows, multi-tenant migrations, and listeners, see [Updates and Versioning](#4.2).
- For code scaffolding, artisan generators, console utilities, and vendor overrides, see [Module Scaffolding and Console Tooling](#4.3).

---

## Ecosystem Architecture and API Integration

Akaunting relies on an external marketplace hosted at `api.akaunting.com` to discover, download, and license third-party modules. The integration is managed by the `App\Traits\SiteApi` and `App\Traits\Modules` traits, which append authentication tokens and system telemetry (PHP version, MySQL version, core version, company counts) to requests made via Guzzle HTTP clients.

```mermaid
graph TB
    subgraph "Code Entity Space"
        SiteApi["App\\Traits\\SiteApi"]
        ModulesTrait["App\\Traits\\Modules"]
        ItemController["App\\Http\\Controllers\\Modules\\Item"]
        VersionsUtil["App\\Utilities\\Versions"]
    end
    
    subgraph "Natural Language Space"
        RemoteAPI["Akaunting Marketplace API (api.akaunting.com)"]
        CacheLayer["Laravel Cache Repository"]
    end
    
    RemoteAPI -->|"JSON Payload"| SiteApi
    SiteApi -->|"HTTP Response Data"| ModulesTrait
    ModulesTrait -->|"Cached Responses (1h-6h TTL)"| CacheLayer
    ModulesTrait --> ItemController
    VersionsUtil --> ModulesTrait
```

**Sources:** [app/Traits/Modules.php:14-33](), [app/Traits/SiteApi.php:14-44](), [app/Utilities/Versions.php:83-147]()

---

## Overview of Module Management

Modules are packaged as Composer packages and placed in the `modules/` directory rather than `vendor/`, utilizing the `mnsami/composer-custom-directory-installer` package via `installer-paths` rules in `composer.json`. 

The management layer allows administrators to browse modules, view details via `App\Http\Controllers\Modules\Item`, validate licenses, and execute the synchronous installation pipeline (download, unzip, copy, install). For detailed documentation on these operations, see [Module Management and Marketplace](#4.1).

```mermaid
graph TB
    subgraph "Code Entity Space"
        DownloadJob["App\\Jobs\\Install\\DownloadFile"]
        UnzipJob["App\\Jobs\\Install\\UnzipFile"]
        CopyJob["App\\Jobs\\Install\\CopyFiles"]
        InstallJob["App\\Jobs\\Install\\InstallModule"]
    end
    
    subgraph "Natural Language Space"
        Stage1["1. Download .zip Package"]
        Stage2["2. Extract Archive"]
        Stage3["3. Mirror Files to modules/"]
        Stage4["4. Run Artisan Module Install"]
    end
    
    Stage1 --> DownloadJob
    Stage2 --> UnzipJob
    Stage3 --> CopyJob
    Stage4 --> InstallJob
```

**Sources:** [app/Http/Controllers/Modules/Item.php:86-288](), [composer.json:94-97]()

---

## Updates, Versioning, and Multi-Tenancy

Core updates and module updates are tracked using the `App\Utilities\Versions` utility class and managed by `App\Http\Controllers\Install\Updates`. When updates are applied, the `App\Jobs\Install\FinishUpdate` job inspects update listeners to determine if database migrations should execute globally across all tenants or once for the application.

For detailed information on version comparison logic, update event listeners, and multi-tenant migration pipelines, see [Updates and Versioning](#4.2).

**Sources:** [app/Utilities/Versions.php:72-198](), [app/Http/Controllers/Install/Updates.php:18-60](), [app/Jobs/Install/FinishUpdate.php:72-134]()

---

## Scaffolding and Console Tooling

Developers create and maintain custom modules using integrated console commands, stubs, and configuration definitions found in `config/module.php`. Vendor package overrides can be placed in `overrides/` to customize core behavior without modifying core files directly.

For a complete guide on scaffolding tools, artisan generators, and configuration files, see [Module Scaffolding and Console Tooling](#4.3).

**Sources:** [app/Console/Commands/Update.php:1-30](), [app/Console/Commands/FinishUpdate.php:1-67]()

---

