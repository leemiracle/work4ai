<!-- source: DeepWiki mcp.deepwiki.com · repo bagisto/bagisto · page 2 Core System · fetched 2026-11-17 -->

# Core System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [UPGRADE.md](UPGRADE.md)
- [packages/Webkul/Admin/src/Http/Controllers/ConfigurationController.php](packages/Webkul/Admin/src/Http/Controllers/ConfigurationController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Marketing/SearchSEO/SearchSynonymController.php](packages/Webkul/Admin/src/Http/Controllers/Marketing/SearchSEO/SearchSynonymController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Marketing/SearchSEO/SearchTermController.php](packages/Webkul/Admin/src/Http/Controllers/Marketing/SearchSEO/SearchTermController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Marketing/SearchSEO/SitemapController.php](packages/Webkul/Admin/src/Http/Controllers/Marketing/SearchSEO/SitemapController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Marketing/SearchSEO/URLRewriteController.php](packages/Webkul/Admin/src/Http/Controllers/Marketing/SearchSEO/URLRewriteController.php)
- [packages/Webkul/Admin/src/Http/Requests/ConfigurationForm.php](packages/Webkul/Admin/src/Http/Requests/ConfigurationForm.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/products/edit.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/products/edit.blade.php)
- [packages/Webkul/Admin/src/Resources/views/configuration/edit.blade.php](packages/Webkul/Admin/src/Resources/views/configuration/edit.blade.php)
- [packages/Webkul/Admin/src/Resources/views/configuration/field-type.blade.php](packages/Webkul/Admin/src/Resources/views/configuration/field-type.blade.php)
- [packages/Webkul/Admin/src/Resources/views/configuration/index.blade.php](packages/Webkul/Admin/src/Resources/views/configuration/index.blade.php)
- [packages/Webkul/Core/src/Core.php](packages/Webkul/Core/src/Core.php)
- [packages/Webkul/Core/src/Repositories/CoreConfigRepository.php](packages/Webkul/Core/src/Repositories/CoreConfigRepository.php)
- [packages/Webkul/Core/src/SystemConfig.php](packages/Webkul/Core/src/SystemConfig.php)
- [packages/Webkul/Core/src/SystemConfig/Item.php](packages/Webkul/Core/src/SystemConfig/Item.php)
- [packages/Webkul/Core/src/SystemConfig/ItemField.php](packages/Webkul/Core/src/SystemConfig/ItemField.php)
- [packages/Webkul/Product/src/Helpers/BundleOption.php](packages/Webkul/Product/src/Helpers/BundleOption.php)
- [packages/Webkul/Product/src/Helpers/ConfigurableOption.php](packages/Webkul/Product/src/Helpers/ConfigurableOption.php)
- [packages/Webkul/Product/src/Helpers/ProductType.php](packages/Webkul/Product/src/Helpers/ProductType.php)
- [packages/Webkul/Product/src/Helpers/Review.php](packages/Webkul/Product/src/Helpers/Review.php)
- [packages/Webkul/Product/src/Models/Product.php](packages/Webkul/Product/src/Models/Product.php)
- [packages/Webkul/Product/src/Models/ProductFlat.php](packages/Webkul/Product/src/Models/ProductFlat.php)
- [packages/Webkul/RMA/src/Resources/manifest.php](packages/Webkul/RMA/src/Resources/manifest.php)
- [packages/Webkul/Sitemap/src/Contracts/Sitemap.php](packages/Webkul/Sitemap/src/Contracts/Sitemap.php)
- [packages/Webkul/Sitemap/src/Database/Migrations/2024_07_17_172645_add_additional_column_to_sitemaps_table.php](packages/Webkul/Sitemap/src/Database/Migrations/2024_07_17_172645_add_additional_column_to_sitemaps_table.php)
- [packages/Webkul/Sitemap/src/Jobs/ProcessSitemap.php](packages/Webkul/Sitemap/src/Jobs/ProcessSitemap.php)
- [packages/Webkul/Sitemap/src/Models/Category.php](packages/Webkul/Sitemap/src/Models/Category.php)
- [packages/Webkul/Sitemap/src/Models/Page.php](packages/Webkul/Sitemap/src/Models/Page.php)
- [packages/Webkul/Sitemap/src/Models/Product.php](packages/Webkul/Sitemap/src/Models/Product.php)
- [packages/Webkul/Sitemap/src/Models/Sitemap.php](packages/Webkul/Sitemap/src/Models/Sitemap.php)

</details>



The Core System provides fundamental services for Bagisto's multi-channel e-commerce platform, including channel management, locale handling, currency operations, and system configuration management. Following the **v2.4.0 upgrade to Laravel 12**, the core system has been modernized with stricter type checking and enhanced Carbon date/time integration.

For detailed documentation on specific subsystems, see the following child pages:
- [Core Utilities and Services](#2.1) — Details on the `Core` facade, formatting, and the removal of visitor tracking in v2.4.0.
- [Configuration Management](#2.2) — Technical details on `SystemConfig` definitions, field types, and storage.
- [Repository Pattern](#2.3) — Documentation of the `Eloquent` repository base class and caching strategies.

## Core Service Overview

The primary entry point is the `Webkul\Core\Core` class, which acts as a centralized service for core operations. It manages the current application context including channels, locales, and currencies.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Context["Application Context"]
        Settings["System Settings"]
    end

    subgraph "Code Entity Space"
        CoreFacade["Core Facade"]
        CoreClass["Webkul\Core\Core"]
        ChannelRepo["ChannelRepository"]
        ConfigRepo["CoreConfigRepository"]
        
        CoreFacade --> CoreClass
        CoreClass --> ChannelRepo
        CoreClass --> ConfigRepo
        
        CoreClass --> |"getCurrentChannel()"| ChannelModel["Webkul\Core\Models\Channel"]
        CoreClass --> |"getConfigData()"| ConfigData["core_config table"]
    end
    
    Context -.-> CoreClass
    Settings -.-> ConfigRepo
```

**Core System Architecture**

The `Core` class maintains singleton instances of current channel, locale, and currency contexts. In v2.4.0, it includes modernized date handling methods that interface with `Carbon` to ensure Laravel 12 compatibility.

Sources: [packages/Webkul/Core/src/Core.php:22-110](), [CHANGELOG.md:15-21]()

## Channel and Locale Management

Channels represent different storefronts. The system resolves the current channel based on the HTTP hostname and maintains fallback logic for missing configurations.

### Channel Resolution Process

```mermaid
flowchart TD
    Request["HTTP Request"] --> GetHostname["request()->getHttpHost()"]
    GetHostname --> FindChannel["channelRepository->findWhereIn()"]
    FindChannel --> ChannelFound{"Channel Found?"}
    ChannelFound -->|"Yes"| SetCurrent["$this->currentChannel = $channel"]
    ChannelFound -->|"No"| GetFirst["channelRepository->first()"]
    GetFirst --> SetCurrent
    SetCurrent --> ChannelContext["Current Channel Context"]
```

**Channel Resolution Flow**

The system matches channels by hostname variants and falls back to the first available channel if no match is found.

| Method | Purpose | Fallback Behavior |
|--------|---------|-------------------|
| `getCurrentChannel()` | Get active channel by hostname | First available channel |
| `getDefaultChannel()` | Get configured default channel | First available channel |
| `getRequestedChannel()` | Get channel from query params | Current channel |

Sources: [packages/Webkul/Core/src/Core.php:137-158](), [packages/Webkul/Core/src/Core.php:181-194](), [packages/Webkul/Core/src/Core.php:225-234]()

## Currency and Date Handling

The currency system handles multi-currency support, while the date system has been overhauled for **Laravel 12** to enforce strict type checking.

### Modernized Date Handling (v2.4.0+)
As of v2.4.0, all legacy PHP date functions like `strtotime()` and `date()` have been migrated to `Carbon` equivalents within the Core system to prevent strictness issues.

```php
// v2.4.0 Carbon Strictness Example
// Methods like addDays() now require integers, not strings.
$date->addDays(1); // Correct
$date->setTimezone($channel->timezone ?: config('app.timezone')); // Non-null fallback
```

Sources: [UPGRADE.md:32-79](), [CHANGELOG.md:110-116]()

## System Configuration Management

The configuration system provides a hierarchical structure for managing application settings with support for channel and locale-based scoping.

### Configuration Architecture

```mermaid
graph TB
    subgraph "Admin UI"
        ConfigIndex["configuration/index.blade.php"]
        ConfigEdit["configuration/edit.blade.php"]
        FieldType["configuration/field-type.blade.php"]
    end

    subgraph "Backend Logic"
        ConfigController["ConfigurationController"]
        ConfigRepo["CoreConfigRepository"]
        SystemConfig["SystemConfig"]
        
        ConfigIndex --> ConfigController
        ConfigEdit --> ConfigController
        ConfigController --> ConfigRepo
        ConfigRepo --> SystemConfig
    end
```

**Configuration Data Flow**

The `Webkul\Core\Repositories\CoreConfigRepository` handles the persistence of settings. It uses a `recursiveArray` method to process nested form data into dot-notation keys for the `core_config` database table.

| Configuration Type | Storage Logic | Example Key |
|-------------------|---------------|-------------|
| Global | Single record | `general.general.locale_options.weight_unit` |
| Channel-based | Per channel | `sales.carriers.flatrate.active` |
| Locale-based | Per locale | `general.content.header_offer.title` |

Sources: [packages/Webkul/Core/src/Repositories/CoreConfigRepository.php:25-116](), [packages/Webkul/Admin/src/Http/Controllers/ConfigurationController.php:53-96](), [packages/Webkul/Admin/src/Resources/views/configuration/field-type.blade.php:1-31]()

## Core Utilities and Helper Functions

The Core system provides utility methods for common operations. The `core()` helper function provides global access to the `Webkul\Core\Core` service instance.

### Utility Method Categories

| Category | Methods | Purpose |
|----------|---------|---------|
| Date/Time | `formatDate()`, `channelTimeStamp()` | Laravel 12/Carbon compliant date handling |
| Geography | `countries()`, `states()` | Country and state data access |
| Validation | `isCountryRequired()`, `isStateRequired()` | Address validation rules |
| Email | `getSenderEmailDetails()` | Email configuration retrieval |

**Note:** The `shetabit/visitor` package and associated tracking utilities were removed in version 2.4.0 to streamline the core package.

Sources: [packages/Webkul/Core/src/Core.php:117-120](), [CHANGELOG.md:45-47](), [UPGRADE.md:13-14]()

---

