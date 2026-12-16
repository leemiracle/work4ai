# Page: Bagisto Overview

# Bagisto Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [UPGRADE.md](UPGRADE.md)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [config/app.php](config/app.php)
- [config/cache.php](config/cache.php)
- [config/database.php](config/database.php)
- [config/services.php](config/services.php)
- [config/session.php](config/session.php)
- [database/migrations/2026_02_03_151924_create_sessions_table.php](database/migrations/2026_02_03_151924_create_sessions_table.php)
- [packages/Webkul/Admin/src/Providers/AdminServiceProvider.php](packages/Webkul/Admin/src/Providers/AdminServiceProvider.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/products/edit.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/products/edit.blade.php)
- [packages/Webkul/Core/src/Console/Commands/ExchangeRateUpdate.php](packages/Webkul/Core/src/Console/Commands/ExchangeRateUpdate.php)
- [packages/Webkul/Core/src/Core.php](packages/Webkul/Core/src/Core.php)
- [packages/Webkul/Core/src/Helpers/Exchange/ExchangeRate.php](packages/Webkul/Core/src/Helpers/Exchange/ExchangeRate.php)
- [packages/Webkul/Core/src/Helpers/Exchange/ExchangeRates.php](packages/Webkul/Core/src/Helpers/Exchange/ExchangeRates.php)
- [packages/Webkul/Core/src/Helpers/Exchange/FixerExchange.php](packages/Webkul/Core/src/Helpers/Exchange/FixerExchange.php)
- [packages/Webkul/Core/src/Providers/CoreServiceProvider.php](packages/Webkul/Core/src/Providers/CoreServiceProvider.php)
- [packages/Webkul/Product/src/Helpers/BundleOption.php](packages/Webkul/Product/src/Helpers/BundleOption.php)
- [packages/Webkul/Product/src/Helpers/ConfigurableOption.php](packages/Webkul/Product/src/Helpers/ConfigurableOption.php)
- [packages/Webkul/Product/src/Helpers/ProductType.php](packages/Webkul/Product/src/Helpers/ProductType.php)
- [packages/Webkul/Product/src/Helpers/Review.php](packages/Webkul/Product/src/Helpers/Review.php)
- [packages/Webkul/Product/src/Models/Product.php](packages/Webkul/Product/src/Models/Product.php)
- [packages/Webkul/Product/src/Models/ProductFlat.php](packages/Webkul/Product/src/Models/ProductFlat.php)
- [packages/Webkul/RMA/src/Resources/manifest.php](packages/Webkul/RMA/src/Resources/manifest.php)

</details>



Bagisto is an open-source e-commerce framework built on the Laravel PHP framework and Vue.js. It is designed to reduce the time and cost of building or migrating online stores by providing a modular, package-based architecture that is both developer-friendly and highly scalable.

This page serves as a high-level entry point to the codebase. For deep technical dives into specific subsystems, refer to the child pages linked below.

## Version and Foundation
Bagisto has been upgraded to **Laravel 12** and requires **PHP 8.3** or greater [UPGRADE.md:28-32](). This modernization includes stricter type checking for `Carbon` date/time operations and the replacement of legacy PHP date functions with Carbon equivalents across the core [CHANGELOG.md:15-20]().

The current development version is tracked via the `BAGISTO_VERSION` constant in the `Core` class [packages/Webkul/Core/src/Core.php:31-31]().

Sources: [CHANGELOG.md:11-20](), [UPGRADE.md:28-36](), [packages/Webkul/Core/src/Core.php:31-31]()

## High-Level Architecture
Bagisto follows a modular, package-based architecture. Rather than a monolithic structure, functionality is distributed across 30+ internal packages located in the `packages/Webkul` directory [composer.json:70-107]().

### Core-to-Package Interaction
The system relies on Laravel's Service Provider pattern to bootstrap these modules. The `CoreServiceProvider` acts as the foundational engine, while specific providers like `AdminServiceProvider` and `ShopServiceProvider` handle their respective domains.

```mermaid
graph TD
    subgraph "Laravel 12 Foundation"
        L12["laravel/framework"]
        Config["config/app.php"]
    end

    subgraph "Webkul Packages"
        Core["Webkul\Core"]
        Admin["Webkul\Admin"]
        Shop["Webkul\Shop"]
        Product["Webkul\Product"]
    end

    L12 --> Core
    Core --> Admin
    Core --> Shop
    Core --> Product

    subgraph "Core Entities"
        Channel["Channel Model"]
        Locale["Locale Model"]
        Currency["Currency Model"]
    end

    Core -- "Provides Context" --> Channel
    Core -- "Provides Context" --> Locale
```

For a detailed breakdown of how these layers interact, see **[Architecture Overview](#1.1)**.

Sources: [composer.json:32-32](), [packages/Webkul/Core/src/Providers/CoreServiceProvider.php:22-39](), [packages/Webkul/Admin/src/Providers/AdminServiceProvider.php:10-24]()

## Core Design Principles

### 1. Modular Package Structure
Each feature (Cart, Checkout, Sales, etc.) is an independent package with its own routes, models, views, and translations. These are mapped via PSR-4 autoloading in the root `composer.json` [composer.json:65-108]().
*   For details on package organization, see **[Package Structure](#1.2)**.

### 2. Multi-Channel and Multi-Locale
Bagisto is built natively for multi-store environments. The `Webkul\Core\Core` class provides singleton-like access to the current `Channel`, `Locale`, and `Currency` based on the request hostname or query parameters [packages/Webkul/Core/src/Core.php:137-158]().
*   For details on store context management, see **[Multi-Channel and Multi-Locale Architecture](#1.3)**.

### 3. Repository Pattern
Data access is abstracted through the Repository pattern (using `prettus/l5-repository`), separating business logic from Eloquent models. This allows for easier caching and testing [composer.json:44-44]().

### 4. Hybrid Frontend
The frontend uses a "Blade-Vue hybrid" approach. Static content is rendered via Laravel Blade templates, while interactive components (like the product gallery or checkout forms) are powered by Vue.js components [packages/Webkul/Admin/src/Resources/views/catalog/products/edit.blade.php:8-12]().

## System Context Diagram
This diagram maps high-level system concepts to their primary code entry points.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Store["Store / Channel"]
        Catalog["Product Catalog"]
        Orders["Sales & Orders"]
        AI["Magic AI"]
    end

    subgraph "Code Entity Space"
        ChannelModel["Webkul\Core\Models\Channel"]
        ProductModel["Webkul\Product\Models\Product"]
        OrderRepo["Webkul\Sales\Repositories\OrderRepository"]
        MagicFacade["Webkul\MagicAI\Facades\MagicAI"]
    end

    Store -.-> ChannelModel
    Catalog -.-> ProductModel
    Orders -.-> OrderRepo
    AI -.-> MagicFacade
```

Sources: [packages/Webkul/Core/src/Core.php:9-9](), [packages/Webkul/Product/src/Models/Product.php:25-25](), [CHANGELOG.md:36-37]()

## Key Dependencies
Bagisto integrates several powerful libraries to handle specialized e-commerce tasks:
*   **Search**: `elasticsearch/elasticsearch` for advanced catalog searching [composer.json:23-23]().
*   **Localization**: `astrotomic/laravel-translatable` for multi-lingual database content [composer.json:20-20]().
*   **Images**: `intervention/image` for dynamic resizing and caching [composer.json:26-26]().
*   **AI**: `laravel/ai` for "MagicAI" content generation [composer.json:30-30]().
*   **Payments**: Native support for PayPal, Stripe, Razorpay, and PayU [CHANGELOG.md:26-32]().

Sources: [composer.json:10-52](), [CHANGELOG.md:26-32]()

## Child Pages
*   **[Architecture Overview](#1.1)**: Deep dive into the Laravel 12 foundation and service provider bootstrapping.
*   **[Package Structure](#1.2)**: Detailed view of the 30+ internal packages and their dependencies.
*   **[Multi-Channel and Multi-Locale Architecture](#1.3)**: Technical explanation of how Bagisto resolves store context and manages localized content.

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.github/workflows/pest_tests.yml](.github/workflows/pest_tests.yml)
- [.github/workflows/pint_tests.yml](.github/workflows/pint_tests.yml)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [app/Http/Controllers/Controller.php](app/Http/Controllers/Controller.php)
- [app/Http/Middleware/EncryptCookies.php](app/Http/Middleware/EncryptCookies.php)
- [app/Providers/AppServiceProvider.php](app/Providers/AppServiceProvider.php)
- [bootstrap/app.php](bootstrap/app.php)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [config/app.php](config/app.php)
- [config/cache.php](config/cache.php)
- [config/concord.php](config/concord.php)
- [config/database.php](config/database.php)
- [config/mail.php](config/mail.php)
- [config/services.php](config/services.php)
- [config/session.php](config/session.php)
- [database/migrations/2026_02_03_151924_create_sessions_table.php](database/migrations/2026_02_03_151924_create_sessions_table.php)
- [packages/Webkul/Admin/src/Providers/AdminServiceProvider.php](packages/Webkul/Admin/src/Providers/AdminServiceProvider.php)
- [packages/Webkul/Attribute/src/Database/Migrations/2025_09_05_000400_add_indexes_to_attributes_and_product_types.php](packages/Webkul/Attribute/src/Database/Migrations/2025_09_05_000400_add_indexes_to_attributes_and_product_types.php)
- [packages/Webkul/Category/src/Database/Migrations/2023_07_31_125232_rename_image_and_category_banner_columns_from_categories_table.php](packages/Webkul/Category/src/Database/Migrations/2023_07_31_125232_rename_image_and_category_banner_columns_from_categories_table.php)
- [packages/Webkul/Core/src/Console/Commands/ExchangeRateUpdate.php](packages/Webkul/Core/src/Console/Commands/ExchangeRateUpdate.php)
- [packages/Webkul/Core/src/Database/Migrations/2025_09_05_000100_add_indexes_to_channels_tables.php](packages/Webkul/Core/src/Database/Migrations/2025_09_05_000100_add_indexes_to_channels_tables.php)
- [packages/Webkul/Core/src/Exceptions/Handler.php](packages/Webkul/Core/src/Exceptions/Handler.php)
- [packages/Webkul/Core/src/Helpers/Exchange/ExchangeRate.php](packages/Webkul/Core/src/Helpers/Exchange/ExchangeRate.php)
- [packages/Webkul/Core/src/Helpers/Exchange/ExchangeRates.php](packages/Webkul/Core/src/Helpers/Exchange/ExchangeRates.php)
- [packages/Webkul/Core/src/Helpers/Exchange/FixerExchange.php](packages/Webkul/Core/src/Helpers/Exchange/FixerExchange.php)
- [packages/Webkul/Core/src/Providers/CoreServiceProvider.php](packages/Webkul/Core/src/Providers/CoreServiceProvider.php)
- [packages/Webkul/Core/src/Providers/ModuleServiceProvider.php](packages/Webkul/Core/src/Providers/ModuleServiceProvider.php)
- [packages/Webkul/Marketing/src/Database/Migrations/2025_09_05_000500_add_indexes_to_url_rewrites_and_visits.php](packages/Webkul/Marketing/src/Database/Migrations/2025_09_05_000500_add_indexes_to_url_rewrites_and_visits.php)
- [packages/Webkul/Notification/src/Providers/ModuleServiceProvider.php](packages/Webkul/Notification/src/Providers/ModuleServiceProvider.php)
- [packages/Webkul/Notification/src/Providers/NotificationServiceProvider.php](packages/Webkul/Notification/src/Providers/NotificationServiceProvider.php)
- [packages/Webkul/Product/src/Database/Migrations/2025_09_05_000200_add_indexes_to_product_relation_tables.php](packages/Webkul/Product/src/Database/Migrations/2025_09_05_000200_add_indexes_to_product_relation_tables.php)
- [packages/Webkul/Product/src/Database/Migrations/2025_09_05_000300_add_indexes_to_product_media_and_attributes.php](packages/Webkul/Product/src/Database/Migrations/2025_09_05_000300_add_indexes_to_product_media_and_attributes.php)
- [packages/Webkul/Product/src/Database/Migrations/2025_09_05_000500_add_indexes_to_product_grouped_products_and_product_bundle_option_products.php](packages/Webkul/Product/src/Database/Migrations/2025_09_05_000500_add_indexes_to_product_grouped_products_and_product_bundle_option_products.php)
- [packages/Webkul/Shop/src/CacheFilters/Large.php](packages/Webkul/Shop/src/CacheFilters/Large.php)
- [packages/Webkul/Shop/src/CacheFilters/Medium.php](packages/Webkul/Shop/src/CacheFilters/Medium.php)
- [packages/Webkul/Shop/src/CacheFilters/Small.php](packages/Webkul/Shop/src/CacheFilters/Small.php)
- [packages/Webkul/Shop/src/Providers/ShopServiceProvider.php](packages/Webkul/Shop/src/Providers/ShopServiceProvider.php)
- [packages/Webkul/Shop/src/Resources/views/components/layouts/header/index.blade.php](packages/Webkul/Shop/src/Resources/views/components/layouts/header/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/errors/index.blade.php](packages/Webkul/Shop/src/Resources/views/errors/index.blade.php)
- [tests/TestCase.php](tests/TestCase.php)

</details>



This document provides a comprehensive overview of Bagisto's architecture, explaining its core design principles, package structure, and key components. It serves as a foundation for understanding how Bagisto's various systems interact. Bagisto is built on the **Laravel 12** framework, utilizing a highly modular, package-based design.

## System Overview

Bagisto is orchestrated by a modular architecture where the `Core` package provides central services for channels, locales, currencies, and system configuration management. The application bootstraps through a series of Service Providers that register domain-specific logic.

### High-Level Architecture Diagram

The following diagram bridges the conceptual "Natural Language Space" to the "Code Entity Space" by showing how Laravel's entry point flows into Bagisto's core classes.

```mermaid
graph TD
    subgraph "Laravel Foundation"
        A["public/index.php"] --> B["bootstrap/app.php"]
        B --> C["Illuminate\Foundation\Application"]
    end

    subgraph "Bagisto Core Bootstrapping"
        C --> D["Webkul\Core\Providers\CoreServiceProvider"]
        D --> E["Webkul\Core\Core"]
        
        E --> F["Channel Management"]
        E --> G["Currency Management"] 
        E --> H["Locale Management"]
    end

    subgraph "Modular Package Registration"
        D --> I["Webkul\Admin\Providers\AdminServiceProvider"]
        D --> J["Webkul\Shop\Providers\ShopServiceProvider"] 
        D --> K["Webkul\Product\Providers\ProductServiceProvider"]
        D --> L["Webkul\Checkout\Providers\ModuleServiceProvider"]
    end

    subgraph "Data Persistence"
        M["Webkul\Core\Eloquent\Repository"]
        N["Illuminate\Database\Eloquent\Model"]
        O["MySQL Database"]
    end

    F & G & H --> M
    I & J & K --> M
    M --> N
    N --> O
```

**Sources:**
- [composer.json:32-32]() (Laravel 12 requirement)
- [packages/Webkul/Core/src/Providers/CoreServiceProvider.php:22-141]()
- [bootstrap/app.php:1-20]()
- [config/concord.php:19-52]() (Module registration)

---

## Core Design Principles

Bagisto is built on several key architectural principles:

1.  **Modular Package-Based Architecture**: Functionality is divided into domain-specific packages located in the `packages/Webkul` directory.
2.  **Repository Pattern**: Data access is abstracted through repositories to provide a clean API and integrated caching.
3.  **Service Provider Pattern**: Each package registers its own routes, views, translations, and configurations.
4.  **Multi-Channel/Locale by Design**: The system is built to handle multiple store contexts (channels) and languages out of the box.

### Package-Based Architecture

Instead of a monolithic `app/` directory, Bagisto uses PSR-4 autoloading to treat local directories as full-fledged Laravel packages. This is configured in the root `composer.json`.

```mermaid
classDiagram
    class ServiceProvider {
        <<interface>>
        +register()
        +boot()
    }
    
    class CoreServiceProvider {
        +registerCommands()
        +registerOverrides()
    }
    
    class AdminServiceProvider {
        +registerConfig()
        +loadViewsFrom()
    }
    
    class ShopServiceProvider {
        +boot(Router $router)
        +registerConfig()
    }
    
    ServiceProvider <|-- CoreServiceProvider
    ServiceProvider <|-- AdminServiceProvider
    ServiceProvider <|-- ShopServiceProvider
```

**Sources:**
- [composer.json:65-108]() (PSR-4 mapping for Webkul namespace)
- [packages/Webkul/Core/src/Providers/CoreServiceProvider.php:27-63]()
- [packages/Webkul/Admin/src/Providers/AdminServiceProvider.php:15-35]()
- [packages/Webkul/Shop/src/Providers/ShopServiceProvider.php:22-59]()

---

## Request Lifecycle & Middleware Stack

When a request hits Bagisto, it passes through specific middleware groups depending on whether it's an Admin or Shop request.

### Middleware Execution Flow

```mermaid
sequenceDiagram
    participant C as Client
    participant K as Laravel Kernel
    participant M as Middleware Stack
    participant R as Router
    participant CTRL as Controller

    C->>K: HTTP Request
    K->>M: Handle Global Middleware
    
    Note over M: PreventRequestsDuringMaintenance
    
    M->>R: Dispatch to Route
    
    alt Shop Route
        R->>M: Apply 'shop' Group
        Note over M: Theme, Locale, Currency
    else Admin Route
        R->>M: Apply 'web' + 'admin'
    end
    
    M->>CTRL: Invoke Action
    CTRL->>C: HTTP Response
```

### Key Middleware Entities
*   **`PreventRequestsDuringMaintenance`**: Overridden by Bagisto to handle maintenance mode across packages. [packages/Webkul/Core/src/Providers/CoreServiceProvider.php:121-129]()
*   **`shop` Group**: Includes `Theme`, `Locale`, and `Currency` middleware to set the application context based on the URL or session. [packages/Webkul/Shop/src/Providers/ShopServiceProvider.php:32-36]()
*   **`AuthenticateCustomer`**: Aliased as `customer`, handles shop-front authentication. [packages/Webkul/Shop/src/Providers/ShopServiceProvider.php:42-42]()

**Sources:**
- [packages/Webkul/Shop/src/Providers/ShopServiceProvider.php:32-46]()
- [packages/Webkul/Admin/src/Providers/AdminServiceProvider.php:25-25]()

---

## Repository Pattern and Data Layer

Bagisto implements a robust repository pattern using the `Webkul\Core\Eloquent\Repository` class. This layer abstracts the Eloquent models and provides built-in caching via the `CacheableRepository` trait.

### Repository Implementation

| Class | Responsibility |
| :--- | :--- |
| `Webkul\Core\Eloquent\Repository` | Base class providing `find`, `create`, `update`, and caching logic. |
| `Webkul\Core\Repositories\CoreConfigRepository` | Manages system configuration stored in the `core_config` table. |
| `Webkul\Product\Repositories\ProductRepository` | Complex logic for product retrieval, filtering, and types. |

**Sources:**
- [packages/Webkul/Core/src/Eloquent/Repository.php:9-223]()
- [packages/Webkul/Core/src/Repositories/CoreConfigRepository.php:12-227]()

---

## Package Structure (Summary)

Bagisto consists of 30+ core packages. Below are the primary architectural pillars:

| Package | Purpose | Key File |
| :--- | :--- | :--- |
| **Core** | Foundations: Locales, Currencies, Channels, Repositories. | `Webkul\Core\Providers\CoreServiceProvider` |
| **Admin** | Backend UI, ACL, Menu System, DataGrids. | `Webkul\Admin\Providers\AdminServiceProvider` |
| **Shop** | Frontend UI, Customer Session, Theme Management. | `Webkul\Shop\Providers\ShopServiceProvider` |
| **Product** | EAV System, Product Types (Simple, Configurable, etc.). | `Webkul\Product\Models\Product` |
| **Checkout** | Cart logic, Order placement, Payment/Shipping resolution. | `Webkul\Checkout\Providers\ModuleServiceProvider` |

**Sources:**
- [composer.json:70-107]()
- [config/concord.php:19-52]()

---

## Infrastructure and Environment

Bagisto utilizes several modern infrastructure components:
*   **Database**: MySQL 8.0+ is the primary driver. [.github/workflows/pest_tests.yml:21-21]()
*   **Search**: Integration with **Elasticsearch 8.10+** for advanced product indexing. [composer.json:23-23]()
*   **Caching**: Supports `file`, `redis`, and Full Page Cache (FPC). [.env.example:44-54]()
*   **AI**: Integration with `laravel/ai` for MagicAI features. [composer.json:30-30]()
*   **Session**: Defaulting to `database` driver for persistence across multi-channel setups. [.env.example:34-34]()

### Exception Handling
Bagisto overrides the default Laravel Exception Handler with `Webkul\Core\Exceptions\Handler`. This custom handler manages 404, 401, and 500 errors differently for the `admin` and `shop` namespaces, ensuring the user sees the correct themed error page.

**Sources:**
- [packages/Webkul/Core/src/Exceptions/Handler.php:12-117]()
- [packages/Webkul/Core/src/Providers/CoreServiceProvider.php:121-124]()

---

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [config/app.php](config/app.php)
- [config/cache.php](config/cache.php)
- [config/concord.php](config/concord.php)
- [config/database.php](config/database.php)
- [config/services.php](config/services.php)
- [config/session.php](config/session.php)
- [database/migrations/2026_02_03_151924_create_sessions_table.php](database/migrations/2026_02_03_151924_create_sessions_table.php)
- [packages/Webkul/Admin/src/Providers/AdminServiceProvider.php](packages/Webkul/Admin/src/Providers/AdminServiceProvider.php)
- [packages/Webkul/Category/src/Database/Migrations/2023_07_31_125232_rename_image_and_category_banner_columns_from_categories_table.php](packages/Webkul/Category/src/Database/Migrations/2023_07_31_125232_rename_image_and_category_banner_columns_from_categories_table.php)
- [packages/Webkul/Core/src/Console/Commands/BagistoVersion.php](packages/Webkul/Core/src/Console/Commands/BagistoVersion.php)
- [packages/Webkul/Core/src/Console/Commands/ExchangeRateUpdate.php](packages/Webkul/Core/src/Console/Commands/ExchangeRateUpdate.php)
- [packages/Webkul/Core/src/Helpers/Exchange/ExchangeRate.php](packages/Webkul/Core/src/Helpers/Exchange/ExchangeRate.php)
- [packages/Webkul/Core/src/Helpers/Exchange/ExchangeRates.php](packages/Webkul/Core/src/Helpers/Exchange/ExchangeRates.php)
- [packages/Webkul/Core/src/Helpers/Exchange/FixerExchange.php](packages/Webkul/Core/src/Helpers/Exchange/FixerExchange.php)
- [packages/Webkul/Core/src/Providers/CoreServiceProvider.php](packages/Webkul/Core/src/Providers/CoreServiceProvider.php)
- [packages/Webkul/Notification/src/Providers/ModuleServiceProvider.php](packages/Webkul/Notification/src/Providers/ModuleServiceProvider.php)
- [packages/Webkul/Notification/src/Providers/NotificationServiceProvider.php](packages/Webkul/Notification/src/Providers/NotificationServiceProvider.php)
- [packages/Webkul/Product/src/Providers/ProductServiceProvider.php](packages/Webkul/Product/src/Providers/ProductServiceProvider.php)
- [packages/Webkul/Sitemap/src/Providers/ModuleServiceProvider.php](packages/Webkul/Sitemap/src/Providers/ModuleServiceProvider.php)
- [packages/Webkul/SocialLogin/src/Repositories/CustomerSocialAccountRepository.php](packages/Webkul/SocialLogin/src/Repositories/CustomerSocialAccountRepository.php)

</details>



This document covers the modular package architecture of Bagisto, including the organization of 30+ Webkul packages, external dependencies, and the service provider registration system. For information about the core system configuration and channels, see [Core System](#2). For details about the Laravel framework integration and application bootstrap, see [Architecture Overview](#1.1).

## Overview

Bagisto organizes functionality into over 30 self-contained packages under the `Webkul\*` namespace located in `packages/Webkul/`. The system uses Composer path repositories [composer.json:143-149]() with PSR-4 autoloading [composer.json:65-108]() to load these packages. All packages follow Laravel's service provider pattern, implementing `register()` and `boot()` methods for initialization.

## Package Directory Structure

All packages are located under `packages/Webkul/` and follow a consistent structure:

```
packages/Webkul/{PackageName}/
├── src/
│   ├── Providers/
│   │   ├── {PackageName}ServiceProvider.php
│   │   └── EventServiceProvider.php
│   ├── Models/
│   ├── Repositories/
│   ├── Http/
│   │   ├── Controllers/
│   │   ├── Middleware/
│   │   └── helpers.php
│   ├── Database/
│   │   ├── Migrations/
│   │   └── Seeders/
│   └── Resources/
│       ├── views/
│       ├── lang/
│       └── assets/
├── Config/
└── Routes/
    ├── web.php
    └── api.php
```

### Complete Package List

The following diagram maps the primary Webkul packages to their namespaces and roles within the ecosystem:

```mermaid
graph TB
    subgraph "Core Infrastructure"
        Core["Webkul\Core<br/>Core utilities, channels, locales<br/>packages/Webkul/Core/src"]
        Theme["Webkul\Theme<br/>Theme management<br/>packages/Webkul/Theme/src"]
        DataGrid["Webkul\DataGrid<br/>Data table abstraction<br/>packages/Webkul/DataGrid/src"]
        User["Webkul\User<br/>Admin users & roles<br/>packages/Webkul/User/src"]
    end
    
    subgraph "Frontend & UI"
        Admin["Webkul\Admin<br/>Admin panel UI & controllers<br/>packages/Webkul/Admin/src"]
        Shop["Webkul\Shop<br/>Storefront UI & controllers<br/>packages/Webkul/Shop/src"]
    end
    
    subgraph "Catalog Management"
        Product["Webkul\Product<br/>Product models & types<br/>packages/Webkul/Product/src"]
        Attribute["Webkul\Attribute<br/>EAV attributes & families<br/>packages/Webkul/Attribute/src"]
        Category["Webkul\Category<br/>Category hierarchy<br/>packages/Webkul/Category/src"]
        Inventory["Webkul\Inventory<br/>Stock management<br/>packages/Webkul/Inventory/src"]
    end
    
    subgraph "Sales & Checkout"
        Sales["Webkul\Sales<br/>Orders, invoices, shipments<br/>packages/Webkul/Sales/src"]
        Checkout["Webkul\Checkout<br/>Cart & checkout process<br/>packages/Webkul/Checkout/src"]
        Payment["Webkul\Payment<br/>Payment methods<br/>packages/Webkul/Payment/src"]
        Shipping["Webkul\Shipping<br/>Shipping methods<br/>packages/Webkul/Shipping/src"]
        Tax["Webkul\Tax<br/>Tax calculation<br/>packages/Webkul/Tax/src"]
    end
    
    subgraph "Advanced Features"
        MagicAI["Webkul\MagicAI<br/>AI integration (OpenAI/Gemini)<br/>packages/Webkul/MagicAI/src"]
        RMA["Webkul\RMA<br/>Return Merchandise Authorization<br/>packages/Webkul/RMA/src"]
        FPC["Webkul\FPC<br/>Full page cache<br/>packages/Webkul/FPC/src"]
        DataTransfer["Webkul\DataTransfer<br/>Import/Export engine<br/>packages/Webkul/DataTransfer/src"]
    end

    Core --> Admin
    Core --> Shop
    Product --> Sales
    Checkout --> Sales
    MagicAI --> Product
```

**Sources:** [composer.json:70-107](), [config/concord.php:19-52]()

## PSR-4 Autoload Mapping

The `composer.json` autoload section maps package namespaces to their source directories to ensure high-performance class loading [composer.json:65-108]().

| Namespace | Directory Path | Primary Responsibilities |
|-----------|----------------|--------------------------|
| `Webkul\Core\` | `packages/Webkul/Core/src` | Foundation, Channels, Locales, Currencies |
| `Webkul\Admin\` | `packages/Webkul/Admin/src` | Admin UI, ACL, Menu configuration |
| `Webkul\Shop\` | `packages/Webkul/Shop/src` | Customer-facing storefront, Shop API |
| `Webkul\Product\` | `packages/Webkul/Product/src` | Product types, Attributes, Indexing |
| `Webkul\Sales\` | `packages/Webkul/Sales/src` | Order lifecycle, Invoices, Shipments |
| `Webkul\Checkout\` | `packages/Webkul/Checkout/src` | Cart management, Checkout flow |
| `Webkul\DataGrid\` | `packages/Webkul/DataGrid/src` | Dynamic table generation for Admin |
| `Webkul\MagicAI\` | `packages/Webkul/MagicAI/src` | AI-powered content & checkout features |
| `Webkul\DataTransfer\` | `packages/Webkul/DataTransfer/src` | CSV/Excel Import and Export |
| `Webkul\RMA\` | `packages/Webkul/RMA/src` | Return and refund management |

**Sources:** [composer.json:70-107]()

## Service Provider Registration

Each package contains a primary service provider that bootstraps its resources. Bagisto uses the `konekt/concord` module system to manage these providers [config/concord.php:19-52]().

### Registration and Bootstrapping Flow

The diagram below illustrates how a package like `Webkul\Core` or `Webkul\Admin` integrates into the Laravel lifecycle.

```mermaid
sequenceDiagram
    participant App as Laravel Kernel
    participant SP as ServiceProvider (e.g. CoreServiceProvider)
    participant Res as Resources (Views/Lang/Migrations)
    
    App->>SP: register()
    Note over SP: registerCommands()<br/>registerOverrides()
    SP->>App: bind(ExceptionHandler::class, Handler::class)
    
    App->>SP: boot()
    SP->>Res: loadMigrationsFrom()
    SP->>Res: loadTranslationsFrom()
    SP->>Res: loadViewsFrom()
    SP->>App: register(EventServiceProvider::class)
```

### Core Service Provider Implementation
The `Webkul\Core\Providers\CoreServiceProvider` handles critical system overrides and scheduled tasks:
- **Overrides:** It replaces the default Laravel `ExceptionHandler` with `Webkul\Core\Exceptions\Handler` [packages/Webkul/Core/src/Providers/CoreServiceProvider.php:121-124]().
- **Maintenance:** It extends the `UpCommand` and `DownCommand` and binds a custom `PreventRequestsDuringMaintenance` middleware [packages/Webkul/Core/src/Providers/CoreServiceProvider.php:111-129]().
- **Scheduling:** It registers daily tasks for overdue invoices and exchange rate updates [packages/Webkul/Core/src/Providers/CoreServiceProvider.php:55-59]().

### Admin Service Provider Implementation
The `Webkul\Admin\Providers\AdminServiceProvider` focuses on UI and configuration:
- **Config Merging:** Merges `menu.php`, `acl.php`, and `system.php` into the global config [packages/Webkul/Admin/src/Providers/AdminServiceProvider.php:39-55]().
- **Routes:** Registers admin-specific routes protected by the `web` and maintenance middleware [packages/Webkul/Admin/src/Providers/AdminServiceProvider.php:25]().

**Sources:** [packages/Webkul/Core/src/Providers/CoreServiceProvider.php:22-141](), [packages/Webkul/Admin/src/Providers/AdminServiceProvider.php:10-56]()

## External Dependencies

Bagisto leverages several high-profile Laravel and PHP packages to provide its core features [composer.json:20-51]().

| Package | Version | Purpose |
|---------|---------|---------|
| `laravel/framework` | `^12.0` | Foundation framework |
| `elasticsearch/elasticsearch` | `^8.10` | High-performance catalog search |
| `astrotomic/laravel-translatable` | `^11.16` | Multi-language model support |
| `konekt/concord` | `^1.16` | Package/Module management |
| `laravel/ai` | `^0.2.2` | Integration for MagicAI features |
| `spatie/laravel-responsecache` | `^7.4` | Full Page Caching (FPC) |
| `barryvdh/laravel-dompdf` | `^2.0\|^3.0` | PDF generation for Invoices/Shipments |
| `stripe/stripe-php` | `^17.3` | Stripe payment gateway |
| `paypal/paypal-server-sdk` | `^2.0` | PayPal payment integration |

**Sources:** [composer.json:20-51](), [composer.lock:9-183]()

## Package Discovery Mechanisms

Bagisto uses a hybrid discovery approach:

1.  **Composer Path Repositories:** All packages in `packages/*/*` are treated as local symlinked packages [composer.json:143-149]().
2.  **Concord Modules:** Packages are registered in `config/concord.php` to enable specialized module features like `ModuleServiceProvider` [config/concord.php:19-52]().
3.  **Manual Discovery Exclusions:** Certain packages like `intervention/image` are excluded from Laravel's auto-discovery to allow for custom manual registration within Webkul providers [composer.json:135-141]().

**Sources:** [composer.json:135-149](), [config/concord.php:19-52]()

---

# Page: Multi-Channel and Multi-Locale Architecture

# Multi-Channel and Multi-Locale Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [UPGRADE.md](UPGRADE.md)
- [packages/Webkul/Admin/src/Http/Controllers/Marketing/Communications/CampaignController.php](packages/Webkul/Admin/src/Http/Controllers/Marketing/Communications/CampaignController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Marketing/Communications/EventController.php](packages/Webkul/Admin/src/Http/Controllers/Marketing/Communications/EventController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Marketing/Communications/SubscriptionController.php](packages/Webkul/Admin/src/Http/Controllers/Marketing/Communications/SubscriptionController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Marketing/Communications/TemplateController.php](packages/Webkul/Admin/src/Http/Controllers/Marketing/Communications/TemplateController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Marketing/Promotions/CartRuleController.php](packages/Webkul/Admin/src/Http/Controllers/Marketing/Promotions/CartRuleController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Marketing/Promotions/CartRuleCouponController.php](packages/Webkul/Admin/src/Http/Controllers/Marketing/Promotions/CartRuleCouponController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Marketing/Promotions/CatalogRuleController.php](packages/Webkul/Admin/src/Http/Controllers/Marketing/Promotions/CatalogRuleController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Settings/ChannelController.php](packages/Webkul/Admin/src/Http/Controllers/Settings/ChannelController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Settings/CurrencyController.php](packages/Webkul/Admin/src/Http/Controllers/Settings/CurrencyController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Settings/ExchangeRateController.php](packages/Webkul/Admin/src/Http/Controllers/Settings/ExchangeRateController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Settings/InventorySourceController.php](packages/Webkul/Admin/src/Http/Controllers/Settings/InventorySourceController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Settings/LocaleController.php](packages/Webkul/Admin/src/Http/Controllers/Settings/LocaleController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Settings/RoleController.php](packages/Webkul/Admin/src/Http/Controllers/Settings/RoleController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Settings/Tax/TaxCategoryController.php](packages/Webkul/Admin/src/Http/Controllers/Settings/Tax/TaxCategoryController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Settings/Tax/TaxRateController.php](packages/Webkul/Admin/src/Http/Controllers/Settings/Tax/TaxRateController.php)
- [packages/Webkul/Admin/src/Http/Requests/TaxRateRequest.php](packages/Webkul/Admin/src/Http/Requests/TaxRateRequest.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/products/edit.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/products/edit.blade.php)
- [packages/Webkul/Core/src/Concerns/CurrencyFormatter.php](packages/Webkul/Core/src/Concerns/CurrencyFormatter.php)
- [packages/Webkul/Core/src/Core.php](packages/Webkul/Core/src/Core.php)
- [packages/Webkul/Core/src/Database/Migrations/2023_09_26_155709_add_columns_to_currencies.php](packages/Webkul/Core/src/Database/Migrations/2023_09_26_155709_add_columns_to_currencies.php)
- [packages/Webkul/Core/src/Enums/CurrencyPositionEnum.php](packages/Webkul/Core/src/Enums/CurrencyPositionEnum.php)
- [packages/Webkul/Core/src/Models/Currency.php](packages/Webkul/Core/src/Models/Currency.php)
- [packages/Webkul/Core/tests/Unit/CoreTest.php](packages/Webkul/Core/tests/Unit/CoreTest.php)
- [packages/Webkul/Product/src/Helpers/BundleOption.php](packages/Webkul/Product/src/Helpers/BundleOption.php)
- [packages/Webkul/Product/src/Helpers/ConfigurableOption.php](packages/Webkul/Product/src/Helpers/ConfigurableOption.php)
- [packages/Webkul/Product/src/Helpers/ProductType.php](packages/Webkul/Product/src/Helpers/ProductType.php)
- [packages/Webkul/Product/src/Helpers/Review.php](packages/Webkul/Product/src/Helpers/Review.php)
- [packages/Webkul/Product/src/Models/Product.php](packages/Webkul/Product/src/Models/Product.php)
- [packages/Webkul/Product/src/Models/ProductFlat.php](packages/Webkul/Product/src/Models/ProductFlat.php)
- [packages/Webkul/RMA/src/Resources/manifest.php](packages/Webkul/RMA/src/Resources/manifest.php)
- [packages/Webkul/Shop/src/Http/Controllers/API/CoreController.php](packages/Webkul/Shop/src/Http/Controllers/API/CoreController.php)

</details>



## Purpose and Scope

This document explains Bagisto's multi-channel and multi-locale architecture, which enables a single installation to serve multiple stores (channels) with different hostnames, languages (locales), and currencies. Each channel can have its own product catalog, pricing, configuration, and customer base.

For information about product catalog management, see [Product System](#5). For configuration management details, see [Configuration Management](#2.2). For details on the localization files and translation system, see [Localization System](#3).

---

## Architecture Overview

Bagisto implements a three-dimensional multi-tenancy model where each dimension operates independently:

1. **Channels** - Separate stores identified by hostname.
2. **Locales** - Language/region settings for content translation.
3. **Currencies** - Pricing and display currencies with exchange rates.

These dimensions intersect to create unique contexts. For example, a German customer on the EU channel viewing products in EUR represents a specific `(channel=EU, locale=de, currency=EUR)` context.

### Context Resolution Flow

The following diagram illustrates how the system resolves the operational context from an incoming request to the data storage layer.

**Context Resolution Architecture**
```mermaid
graph TB
    subgraph "Request Flow"
        REQ["HTTP Request<br/>Host: eu.shop.com<br/>Query: ?locale=de"]
    end
    
    subgraph "Resolution Layer"
        CORE["Core Facade<br/>Webkul\Core\Core"]
        GETCH["getCurrentChannel()<br/>:137-158"]
        GETLOC["getCurrentLocale()<br/>:276-289"]
        GETCUR["getCurrentCurrency()<br/>:429-436"]
    end
    
    subgraph "Data Storage"
        CHANNELS[("channels table<br/>hostname, code, base_currency_id")]
        LOCALES[("locales table<br/>code, name")]
        CURRENCIES[("currencies table<br/>code, symbol")]
        EXCHRATES[("currency_exchange_rates<br/>target_currency, rate")]
    end
    
    subgraph "Context-Specific Data"
        PRODFLAT[("product_flat<br/>channel, locale, product_id")]
        CATTRANS[("category_translations<br/>locale_id, category_id")]
        CORECONFIG[("core_config<br/>channel_code, locale_code, code, value")]
    end
    
    REQ --> CORE
    CORE --> GETCH
    CORE --> GETLOC
    CORE --> GETCUR
    
    GETCH --> CHANNELS
    GETLOC --> LOCALES
    GETCUR --> CURRENCIES
    GETCUR --> EXCHRATES
    
    GETCH --> PRODFLAT
    GETLOC --> CATTRANS
    GETCH --> CORECONFIG
    GETLOC --> CORECONFIG
```
**Sources:** [packages/Webkul/Core/src/Core.php:1-500](), [packages/Webkul/Product/src/Models/ProductFlat.php:11-18]()

---

## Channel Management

### Channel Model and Resolution

A **channel** represents a distinct storefront with its own hostname, configuration, and catalog. Each channel has a unique hostname (e.g., `shop.example.com`), base currency, default locale, and associated inventory sources.

The `Webkul\Core\Core` class resolves the current channel based on the HTTP request hostname.

| Method | Line Reference | Purpose |
|--------|----------------|---------|
| `getCurrentChannel()` | [packages/Webkul/Core/src/Core.php:137-158]() | Resolves channel from request hostname or fallback to first. |
| `getCurrentChannelCode()` | [packages/Webkul/Core/src/Core.php:171-174]() | Returns the code of the resolved channel. |
| `getDefaultChannel()` | [packages/Webkul/Core/src/Core.php:181-194]() | Gets default channel using `config('app.channel')`. |
| `getRequestedChannel()` | [packages/Webkul/Core/src/Core.php:225-234]() | Gets channel from `?channel=` query parameter. |
| `getChannelName()` | [packages/Webkul/Core/src/Core.php:256-259]() | Gets translated name based on current/fallback locale. |

**Channel Resolution Logic**
```mermaid
graph LR
    subgraph "Channel Resolution Process"
        REQ["Request<br/>shop.example.com"]
        GETHOSTNAME["request()->getHttpHost()<br/>Core.php:140"]
        SEARCH["channelRepository<br/>findWhereIn('hostname')<br/>:147-151"]
        FALLBACK["channelRepository->first()<br/>:154"]
        CACHE["this->currentChannel<br/>:143-145"]
        RESULT["Channel Model"]
    end
    
    REQ --> GETHOSTNAME
    GETHOSTNAME --> CACHE
    CACHE -->|"if cached"| RESULT
    CACHE -->|"if not cached"| SEARCH
    SEARCH -->|"found"| RESULT
    SEARCH -->|"not found"| FALLBACK
    FALLBACK --> RESULT
```
**Sources:** [packages/Webkul/Core/src/Core.php:137-158](), [packages/Webkul/Admin/src/Http/Controllers/Settings/ChannelController.php:53-83]()

---

## Locale Management

### Locale Resolution and Validation

A **locale** defines the language and regional formatting. Bagisto supports multiple locales (e.g., `en`, `ar`, `fr`) which are managed via `Webkul\Core\Repositories\LocaleRepository`.

| Method | Line Reference | Purpose |
|--------|----------------|---------|
| `getCurrentLocale()` | [packages/Webkul/Core/src/Core.php:276-289]() | Gets current locale model based on `app()->getLocale()`. |
| `getRequestedLocale()` | [packages/Webkul/Core/src/Core.php:296-305]() | Gets locale from query parameter. |
| `getRequestedLocaleCode()` | [packages/Webkul/Core/src/Core.php:315-324]() | Gets locale code with fallback to current or default. |
| `getRequestedLocaleCodeInRequestedChannel()` | [packages/Webkul/Core/src/Core.php:332-343]() | Ensures requested locale is active in the requested channel. |

**Locale Resolution Logic**
```mermaid
graph TB
    subgraph "Locale Resolution"
        APPLOCALE["app()->getLocale()<br/>Laravel locale setting"]
        REQPARAM["request()->get('locale')<br/>Query parameter"]
        FINDLOCALE["localeRepository<br/>findOneByField('code')<br/>:282"]
        FALLBACK["fallback_locale from config<br/>:285"]
        CHANNEL["Channel's locales<br/>collection"]
        DEFAULT["Channel's default_locale<br/>:342"]
    end
    
    REQPARAM -->|"if present"| FINDLOCALE
    REQPARAM -->|"if not present"| APPLOCALE
    APPLOCALE --> FINDLOCALE
    FINDLOCALE -->|"found"| CHANNEL
    FINDLOCALE -->|"not found"| FALLBACK
    FALLBACK --> CHANNEL
    CHANNEL -->|"if locale in channel"| RESULT["Locale Model"]
    CHANNEL -->|"if locale not in channel"| DEFAULT
    DEFAULT --> RESULT
```
**Sources:** [packages/Webkul/Core/src/Core.php:276-343](), [packages/Webkul/Admin/src/Http/Controllers/Settings/LocaleController.php:38-58]()

---

## Currency System

### Conversion and Exchange Rates

The currency system enables price display across multiple currencies with configurable exchange rates. The `Webkul\Core\Core` class uses the `CurrencyFormatter` trait for formatting.

| Method | Line Reference | Purpose |
|--------|----------------|---------|
| `getBaseCurrency()` | [packages/Webkul/Core/src/Core.php:360-373]() | Gets system base currency. |
| `getChannelBaseCurrency()` | [packages/Webkul/Core/src/Core.php:390-393]() | Gets base currency for a specific channel. |
| `getCurrentCurrency()` | [packages/Webkul/Core/src/Core.php:429-436]() | Gets current display currency. |
| `convertPrice()` | [packages/Webkul/Core/src/Core.php:471-488]() | Converts base price to target currency using exchange rates. |
| `convertToBasePrice()` | [packages/Webkul/Core/src/Core.php:497-519]() | Converts amount back to base currency. |

**Currency Conversion Flow**
```mermaid
graph TB
    subgraph "Currency Conversion Flow"
        PRICE["Product Price<br/>Base Currency USD"]
        CONVERT["convertPrice()<br/>:471-488"]
        EXCHRATE["getExchangeRate()<br/>:453-462"]
        EXCHTABLE[("currency_exchange_rates<br/>target_currency, rate")]
        CALC["amount * rate<br/>:487"]
        DISPLAY["Formatted Price<br/>Target Currency"]
    end
    
    PRICE --> CONVERT
    CONVERT --> EXCHRATE
    EXCHRATE --> EXCHTABLE
    EXCHTABLE --> CALC
    CALC --> DISPLAY
```
**Sources:** [packages/Webkul/Core/src/Core.php:360-519](), [packages/Webkul/Admin/src/Http/Controllers/Settings/ExchangeRateController.php:118-129]()

---

## Data Storage Strategy

### Product Flat Tables

Product data is denormalized into channel/locale-specific flat tables (`product_flat`) to optimize frontend query performance.

- **Model:** `Webkul\Product\Models\ProductFlat` [packages/Webkul/Product/src/Models/ProductFlat.php:11-12]()
- **Relationship:** Each `Product` has many `ProductFlat` entries [packages/Webkul/Product/src/Models/Product.php:57-60]().
- **Resolution:** The flat table is queried based on the current `channel` and `locale` context.

### Configuration Hierarchy

The `core_config` table stores configuration values with the following precedence:
1. **Channel + Locale specific**
2. **Channel specific**
3. **Global default** (from `config/system.php`)

**Sources:** [packages/Webkul/Core/src/Core.php:664-667](), [packages/Webkul/Admin/src/Http/Controllers/Settings/ChannelController.php:122-154]()

---

## Practical Implementation

### Accessing Context in Controllers

When editing products in the admin panel, the controller must resolve the requested channel and locale to load the correct translated data.

**Example from `ProductController` context resolution:**
```php
// packages/Webkul/Admin/src/Resources/views/catalog/products/edit.blade.php:56-61
$channels = core()->getAllChannels();
$currentChannel = core()->getRequestedChannel();
$currentLocale = core()->getRequestedLocale();
```

### Formatting Prices

Prices should always be formatted using the `Core` facade to ensure the correct currency symbol and position (LTR/RTL) are applied.

| Function | Source | Result |
|----------|--------|--------|
| `core()->currency($price)` | [Core.php:527]() | Converts and formats with symbol. |
| `core()->formatPrice($price, $code)` | [Core.php:539]() | Formats price with specific currency code. |

**Sources:** [packages/Webkul/Core/src/Core.php:527-546](), [packages/Webkul/Admin/src/Resources/views/catalog/products/edit.blade.php:56-138]()

---

# Page: Core System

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

# Page: Core Utilities and Services

# Core Utilities and Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [UPGRADE.md](UPGRADE.md)
- [packages/Webkul/Admin/src/Helpers/Reporting/AbstractReporting.php](packages/Webkul/Admin/src/Helpers/Reporting/AbstractReporting.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/products/edit.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/products/edit.blade.php)
- [packages/Webkul/Admin/tests/Feature/Settings/DataTransferTest.php](packages/Webkul/Admin/tests/Feature/Settings/DataTransferTest.php)
- [packages/Webkul/Attribute/src/Database/Factories/AttributeFactory.php](packages/Webkul/Attribute/src/Database/Factories/AttributeFactory.php)
- [packages/Webkul/Attribute/src/Database/Factories/AttributeFamilyFactory.php](packages/Webkul/Attribute/src/Database/Factories/AttributeFamilyFactory.php)
- [packages/Webkul/Attribute/src/Database/Factories/AttributeOptionFactory.php](packages/Webkul/Attribute/src/Database/Factories/AttributeOptionFactory.php)
- [packages/Webkul/Attribute/src/Models/Attribute.php](packages/Webkul/Attribute/src/Models/Attribute.php)
- [packages/Webkul/Attribute/src/Models/AttributeFamily.php](packages/Webkul/Attribute/src/Models/AttributeFamily.php)
- [packages/Webkul/Attribute/src/Models/AttributeGroup.php](packages/Webkul/Attribute/src/Models/AttributeGroup.php)
- [packages/Webkul/Attribute/src/Models/AttributeOption.php](packages/Webkul/Attribute/src/Models/AttributeOption.php)
- [packages/Webkul/Attribute/src/Providers/AttributeServiceProvider.php](packages/Webkul/Attribute/src/Providers/AttributeServiceProvider.php)
- [packages/Webkul/Attribute/src/Repositories/AttributeGroupRepository.php](packages/Webkul/Attribute/src/Repositories/AttributeGroupRepository.php)
- [packages/Webkul/Attribute/src/Repositories/AttributeOptionRepository.php](packages/Webkul/Attribute/src/Repositories/AttributeOptionRepository.php)
- [packages/Webkul/BookingProduct/src/Models/BookingProductEventTicket.php](packages/Webkul/BookingProduct/src/Models/BookingProductEventTicket.php)
- [packages/Webkul/BookingProduct/src/Providers/EventServiceProvider.php](packages/Webkul/BookingProduct/src/Providers/EventServiceProvider.php)
- [packages/Webkul/BookingProduct/src/Repositories/BookingProductEventTicketRepository.php](packages/Webkul/BookingProduct/src/Repositories/BookingProductEventTicketRepository.php)
- [packages/Webkul/CartRule/src/Listeners/Cart.php](packages/Webkul/CartRule/src/Listeners/Cart.php)
- [packages/Webkul/CartRule/src/Models/CartRule.php](packages/Webkul/CartRule/src/Models/CartRule.php)
- [packages/Webkul/CartRule/src/Providers/EventServiceProvider.php](packages/Webkul/CartRule/src/Providers/EventServiceProvider.php)
- [packages/Webkul/CartRule/src/Repositories/CartRuleCouponRepository.php](packages/Webkul/CartRule/src/Repositories/CartRuleCouponRepository.php)
- [packages/Webkul/Category/src/Database/Factories/CategoryFactory.php](packages/Webkul/Category/src/Database/Factories/CategoryFactory.php)
- [packages/Webkul/Core/src/Core.php](packages/Webkul/Core/src/Core.php)
- [packages/Webkul/Core/src/Database/Factories/CartRuleCouponFactory.php](packages/Webkul/Core/src/Database/Factories/CartRuleCouponFactory.php)
- [packages/Webkul/Core/src/Database/Factories/CartRuleFactory.php](packages/Webkul/Core/src/Database/Factories/CartRuleFactory.php)
- [packages/Webkul/Core/src/Database/Factories/ChannelFactory.php](packages/Webkul/Core/src/Database/Factories/ChannelFactory.php)
- [packages/Webkul/Core/src/Database/Factories/ChannelTranslationFactory.php](packages/Webkul/Core/src/Database/Factories/ChannelTranslationFactory.php)
- [packages/Webkul/Core/src/Database/Factories/CurrencyFactory.php](packages/Webkul/Core/src/Database/Factories/CurrencyFactory.php)
- [packages/Webkul/Core/src/Database/Factories/LocaleFactory.php](packages/Webkul/Core/src/Database/Factories/LocaleFactory.php)
- [packages/Webkul/Core/src/Database/Factories/SubscriberListFactory.php](packages/Webkul/Core/src/Database/Factories/SubscriberListFactory.php)
- [packages/Webkul/Core/src/ElasticSearch.php](packages/Webkul/Core/src/ElasticSearch.php)
- [packages/Webkul/Core/src/Models/ChannelTranslation.php](packages/Webkul/Core/src/Models/ChannelTranslation.php)
- [packages/Webkul/Core/src/Providers/EventServiceProvider.php](packages/Webkul/Core/src/Providers/EventServiceProvider.php)
- [packages/Webkul/Core/src/Traits/PDFHandler.php](packages/Webkul/Core/src/Traits/PDFHandler.php)
- [packages/Webkul/Customer/src/Repositories/CustomerRepository.php](packages/Webkul/Customer/src/Repositories/CustomerRepository.php)
- [packages/Webkul/DataTransfer/src/Helpers/Importers/Customer/Importer.php](packages/Webkul/DataTransfer/src/Helpers/Importers/Customer/Importer.php)
- [packages/Webkul/DataTransfer/src/Helpers/Sources/AbstractSource.php](packages/Webkul/DataTransfer/src/Helpers/Sources/AbstractSource.php)
- [packages/Webkul/DataTransfer/src/Helpers/Sources/CSV.php](packages/Webkul/DataTransfer/src/Helpers/Sources/CSV.php)
- [packages/Webkul/DataTransfer/src/Helpers/Sources/XLS.php](packages/Webkul/DataTransfer/src/Helpers/Sources/XLS.php)
- [packages/Webkul/DataTransfer/src/Helpers/Sources/XLSX.php](packages/Webkul/DataTransfer/src/Helpers/Sources/XLSX.php)
- [packages/Webkul/DataTransfer/src/Helpers/Sources/XML.php](packages/Webkul/DataTransfer/src/Helpers/Sources/XML.php)
- [packages/Webkul/Installer/src/Helpers/ServerRequirements.php](packages/Webkul/Installer/src/Helpers/ServerRequirements.php)
- [packages/Webkul/Inventory/src/Database/Factories/InventorySourceFactory.php](packages/Webkul/Inventory/src/Database/Factories/InventorySourceFactory.php)
- [packages/Webkul/Inventory/src/Providers/InventoryServiceProvider.php](packages/Webkul/Inventory/src/Providers/InventoryServiceProvider.php)
- [packages/Webkul/Product/src/Database/Factories/ProductAttributeValueFactory.php](packages/Webkul/Product/src/Database/Factories/ProductAttributeValueFactory.php)
- [packages/Webkul/Product/src/Database/Factories/ProductFactory.php](packages/Webkul/Product/src/Database/Factories/ProductFactory.php)
- [packages/Webkul/Product/src/Database/Factories/ProductInventoryFactory.php](packages/Webkul/Product/src/Database/Factories/ProductInventoryFactory.php)
- [packages/Webkul/Product/src/Helpers/BundleOption.php](packages/Webkul/Product/src/Helpers/BundleOption.php)
- [packages/Webkul/Product/src/Helpers/ConfigurableOption.php](packages/Webkul/Product/src/Helpers/ConfigurableOption.php)
- [packages/Webkul/Product/src/Helpers/ProductType.php](packages/Webkul/Product/src/Helpers/ProductType.php)
- [packages/Webkul/Product/src/Helpers/Review.php](packages/Webkul/Product/src/Helpers/Review.php)
- [packages/Webkul/Product/src/Models/Product.php](packages/Webkul/Product/src/Models/Product.php)
- [packages/Webkul/Product/src/Models/ProductFlat.php](packages/Webkul/Product/src/Models/ProductFlat.php)
- [packages/Webkul/Product/src/ProductImage.php](packages/Webkul/Product/src/ProductImage.php)
- [packages/Webkul/RMA/src/Resources/manifest.php](packages/Webkul/RMA/src/Resources/manifest.php)
- [packages/Webkul/Shop/src/Mail/Order/InvoicedNotification.php](packages/Webkul/Shop/src/Mail/Order/InvoicedNotification.php)

</details>



## Purpose and Scope

This page documents the Core package's utility classes and foundational services that provide centralized functionality throughout Bagisto. The Core package manages multi-channel, multi-locale, and multi-currency contexts, provides price/date formatting utilities, geographic data access, and implements the base repository pattern. 

In version **v2.4.0**, significant modernizations were introduced, including a migration to **Laravel 12**, enhanced **Carbon** date handling, and the removal of the `shetabit/visitor` tracking package.

## Core Facade Architecture

The `Webkul\Core\Core` class serves as the primary utility facade, accessible via the `core()` helper function. It aggregates multiple repositories and traits to provide a unified API for store context.

### Core Class Entity Map

The following diagram bridges the natural language concepts to the specific code entities within the `Webkul\Core` namespace.

**Core Service Entity Map**
```mermaid
graph LR
    subgraph "Natural Language Space"
        ChannelContext["Store Channels"]
        LocaleContext["Languages/Locales"]
        CurrencyContext["Money/Currencies"]
        Formatting["Price/Date Formatting"]
        GeoData["Countries/States"]
    end

    subgraph "Code Entity Space (Webkul\Core)"
        CoreClass["Class: Core"]
        ChannelRepo["Repo: ChannelRepository"]
        LocaleRepo["Repo: LocaleRepository"]
        CurrencyRepo["Repo: CurrencyRepository"]
        FormatterTrait["Trait: CurrencyFormatter"]
        CountryRepo["Repo: CountryRepository"]
    end

    ChannelContext --- CoreClass
    CoreClass --> ChannelRepo
    LocaleContext --- CoreClass
    CoreClass --> LocaleRepo
    CurrencyContext --- CoreClass
    CoreClass --> CurrencyRepo
    Formatting --- CoreClass
    CoreClass --> FormatterTrait
    GeoData --- CoreClass
    CoreClass --> CountryRepo
```
Sources: [packages/Webkul/Core/src/Core.php:22-110]()

## Channel and Locale Management

Channels represent storefronts with unique hostnames. Bagisto resolves the current channel based on the HTTP request hostname.

### Channel Resolution Logic
1. **Request Hostname**: Extracts hostname using `request()->getHttpHost()` [packages/Webkul/Core/src/Core.php:140-140]().
2. **Database Lookup**: Queries `channelRepository` for matching hostnames (including http/https variants) [packages/Webkul/Core/src/Core.php:147-151]().
3. **Fallback**: If no match is found, it returns the first available channel [packages/Webkul/Core/src/Core.php:154-154]().

### Locale Resolution Logic
Locales are resolved by checking `app()->getLocale()`. If the requested locale is not found in the database, it falls back to `config('app.fallback_locale')` [packages/Webkul/Core/src/Core.php:282-285]().

**Key Methods:**
| Method | Description |
|--------|-------------|
| `getCurrentChannel()` | Returns the active `Channel` model based on hostname. |
| `getRequestedChannel()` | Checks for a `?channel=` query parameter before falling back to current. |
| `getRequestedLocaleCodeInRequestedChannel()` | Ensures the requested locale is actually assigned to the requested channel. |

Sources: [packages/Webkul/Core/src/Core.php:137-158](), [packages/Webkul/Core/src/Core.php:225-234](), [packages/Webkul/Core/src/Core.php:327-339]()

## Currency and Price Formatting

The Core service uses the `CurrencyFormatter` trait to handle multi-currency operations.

### Conversion Flow
- **`convertPrice($amount, $targetCode)`**: Multiplies the base amount by the exchange rate retrieved from `ExchangeRateRepository` [packages/Webkul/Core/src/Core.php:467-488]().
- **`convertToBasePrice($amount, $targetCode)`**: Divides the amount by the exchange rate to return to the system base currency [packages/Webkul/Core/src/Core.php:496-515]().

### Formatting
- **`formatPrice()`**: Formats a number with the currency symbol, respecting position (left/right) and decimal separators [packages/Webkul/Core/src/Core.php:523-533]().
- **`currency()`**: A wrapper that both converts and formats a price in one call [packages/Webkul/Core/src/Core.php:455-458]().

Sources: [packages/Webkul/Core/src/Core.php:24-24](), [packages/Webkul/Core/src/Core.php:467-515]()

## Modernized Date and PDF Handling (v2.4.0)

With the upgrade to **Laravel 12**, Bagisto modernized its date and document handling.

### Carbon Integration
Legacy PHP functions like `strtotime()` and `date()` have been replaced with `Carbon` equivalents to ensure type strictness [CHANGELOG.md:17-18]().
- **Timezone Fallback**: Operations now use `config('app.timezone')` if a channel-specific timezone is missing [CHANGELOG.md:18-18]().
- **Strict Types**: Methods like `addDays()` now strictly require integers or floats [UPGRADE.md:40-52]().

### PDF Generation
The `PDFHandler` trait provides a unified way to generate and stream PDFs using `DomPDF` or `mPDF` (for RTL/Arabic support).

**PDF Processing Flow**
```mermaid
graph TD
    HTML["Input HTML"]
    CheckRTL{"Is RTL Locale?"}
    Prepare["preparePdfHtml()<br/>Convert to HTML Entities"]
    ArabicAdjust["adjustArabicAndPersianContent()<br/>Fix Glyphs"]
    
    DomPDF["Barryvdh\DomPDF\Facade\Pdf<br/>(Standard)"]
    mPDF["Mpdf\Mpdf<br/>(RTL Support)"]
    
    HTML --> Prepare
    Prepare --> ArabicAdjust
    ArabicAdjust --> CheckRTL
    CheckRTL -- "No" --> DomPDF
    CheckRTL -- "Yes" --> mPDF
```
Sources: [packages/Webkul/Core/src/Traits/PDFHandler.php:10-51](), [UPGRADE.md:81-88]()

## Performance and Optimization

### Speculation Rules
Bagisto implements the **Speculation Rules API** to prefetch or prerender pages before a user clicks them. This is managed via `getSpeculationRules()` which reads from system configuration [packages/Webkul/Core/src/Core.php:941-1018]().

### Sanitizer and Validation
- **Sanitization**: Traits are used throughout the system to clean input data.
- **Visitor Tracking Removal**: In **v2.4.0**, the `shetabit/visitor` package was removed. This includes the removal of dashboard widgets and reporting metrics related to visitor traffic to improve performance and privacy [CHANGELOG.md:46-47]().

## Geographic and Utility Helpers

### Geographic Data
- **`countries()`**: Returns a collection of all countries from the `countries` table [packages/Webkul/Core/src/Core.php:670-673]().
- **`states($countryCode)`**: Returns states for a specific country [packages/Webkul/Core/src/Core.php:691-694]().
- **`groupedStatesByCountries()`**: Returns an array of states keyed by country code for dropdowns [packages/Webkul/Core/src/Core.php:701-713]().

### System Helpers
- **`getConfigData($field)`**: Proxies to `system_config()->getConfigData()` to retrieve settings for the current context [packages/Webkul/Core/src/Core.php:660-663]().
- **`getSingletonInstance($className)`**: Manages a local cache of service instances to avoid repeated `app()` resolution [packages/Webkul/Core/src/Core.php:833-840]().

Sources: [packages/Webkul/Core/src/Core.php:660-713](), [packages/Webkul/Core/src/Core.php:833-840]()

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/Config/system.php](packages/Webkul/Admin/src/Config/system.php)
- [packages/Webkul/Admin/src/Http/Controllers/ConfigurationController.php](packages/Webkul/Admin/src/Http/Controllers/ConfigurationController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Marketing/SearchSEO/SearchSynonymController.php](packages/Webkul/Admin/src/Http/Controllers/Marketing/SearchSEO/SearchSynonymController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Marketing/SearchSEO/SearchTermController.php](packages/Webkul/Admin/src/Http/Controllers/Marketing/SearchSEO/SearchTermController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Marketing/SearchSEO/SitemapController.php](packages/Webkul/Admin/src/Http/Controllers/Marketing/SearchSEO/SitemapController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Marketing/SearchSEO/URLRewriteController.php](packages/Webkul/Admin/src/Http/Controllers/Marketing/SearchSEO/URLRewriteController.php)
- [packages/Webkul/Admin/src/Http/Requests/ConfigurationForm.php](packages/Webkul/Admin/src/Http/Requests/ConfigurationForm.php)
- [packages/Webkul/Admin/src/Resources/views/configuration/edit.blade.php](packages/Webkul/Admin/src/Resources/views/configuration/edit.blade.php)
- [packages/Webkul/Admin/src/Resources/views/configuration/field-type.blade.php](packages/Webkul/Admin/src/Resources/views/configuration/field-type.blade.php)
- [packages/Webkul/Admin/src/Resources/views/configuration/index.blade.php](packages/Webkul/Admin/src/Resources/views/configuration/index.blade.php)
- [packages/Webkul/Core/src/Repositories/CoreConfigRepository.php](packages/Webkul/Core/src/Repositories/CoreConfigRepository.php)
- [packages/Webkul/Core/src/SystemConfig.php](packages/Webkul/Core/src/SystemConfig.php)
- [packages/Webkul/Core/src/SystemConfig/Item.php](packages/Webkul/Core/src/SystemConfig/Item.php)
- [packages/Webkul/Core/src/SystemConfig/ItemField.php](packages/Webkul/Core/src/SystemConfig/ItemField.php)
- [packages/Webkul/Sitemap/src/Contracts/Sitemap.php](packages/Webkul/Sitemap/src/Contracts/Sitemap.php)
- [packages/Webkul/Sitemap/src/Database/Migrations/2024_07_17_172645_add_additional_column_to_sitemaps_table.php](packages/Webkul/Sitemap/src/Database/Migrations/2024_07_17_172645_add_additional_column_to_sitemaps_table.php)
- [packages/Webkul/Sitemap/src/Jobs/ProcessSitemap.php](packages/Webkul/Sitemap/src/Jobs/ProcessSitemap.php)
- [packages/Webkul/Sitemap/src/Models/Category.php](packages/Webkul/Sitemap/src/Models/Category.php)
- [packages/Webkul/Sitemap/src/Models/Page.php](packages/Webkul/Sitemap/src/Models/Page.php)
- [packages/Webkul/Sitemap/src/Models/Product.php](packages/Webkul/Sitemap/src/Models/Product.php)
- [packages/Webkul/Sitemap/src/Models/Sitemap.php](packages/Webkul/Sitemap/src/Models/Sitemap.php)

</details>



Bagisto's configuration management system provides a hierarchical structure for organizing and managing system settings. The system supports three-tier flexibility: (1) **Definition** in `system.php` files declares available settings with metadata (type, validation, dependencies); (2) **Storage** in the `core_config` table with channel/locale scoping enables per-store overrides; (3) **Runtime Access** via the `SystemConfig` class with fallback to defaults. Configuration values can be scoped by channel and/or locale, enabling multi-store, multi-language deployments with store-specific settings.

## System Architecture

The configuration system implements a three-layer architecture separating definition, storage, and access concerns.

**Configuration System Architecture**

```mermaid
graph TB
    subgraph "Definition Layer"
        SystemPhp["packages/Webkul/Admin/src/Config/system.php<br/>Configuration Schema Arrays"]
    end
    
    subgraph "Processing Layer"
        SystemConfig["Webkul\Core\SystemConfig<br/>prepareConfigurationItems()<br/>processSubConfigItems()"]
        Item["Webkul\Core\SystemConfig\Item<br/>Hierarchical Configuration Objects"]
    end
    
    subgraph "Repository Layer"
        CoreConfigRepo["Webkul\Core\Repositories\CoreConfigRepository<br/>create() getCoreConfig() search()"]
    end
    
    subgraph "Storage Layer"
        CoreConfigTable["core_config table<br/>code, value<br/>channel_code, locale_code"]
        EnvConfig["config() Laravel Helper<br/>Environment Variables"]
    end
    
    subgraph "Access Layer"
        SystemConfigHelper["system_config() helper<br/>getConfigData()"]
        CoreHelper["core()->getConfigData()<br/>Runtime Access"]
        AdminController["ConfigurationController<br/>index() store() search()"]
    end
    
    SystemPhp --> SystemConfig
    SystemConfig --> Item
    SystemConfig --> CoreConfigRepo
    CoreConfigRepo --> CoreConfigTable
    
    SystemConfigHelper --> SystemConfig
    SystemConfigHelper --> CoreConfigRepo
    CoreHelper --> CoreConfigRepo
    CoreHelper --> EnvConfig
    AdminController --> CoreConfigRepo
```

The `SystemConfig::prepareConfigurationItems()` method processes configuration schemas from `system.php` files using `Arr::undot()` to convert flat arrays into nested structures, then creates `Item` objects for each configuration section. The `CoreConfigRepository` handles database persistence with methods like `create()` for saving values and `getCoreConfig()` for retrieval with channel/locale filtering.

**Sources:** [packages/Webkul/Core/src/SystemConfig.php:64-89](), [packages/Webkul/Core/src/Repositories/CoreConfigRepository.php:25-116](), [packages/Webkul/Admin/src/Config/system.php:1-160]()

## Configuration Data Flow

The system implements dual flows for configuration retrieval and storage, with channel/locale scoping and fallback mechanisms.

**Configuration Retrieval Flow**

```mermaid
graph TB
    Request["core()->getConfigData(field, channel, locale)"]
    SystemConfigGetConfigData["SystemConfig::getConfigData()"]
    GetCoreConfig["SystemConfig::getCoreConfig()"]
    QueryDB["CoreConfigRepository::findOneWhere()"]
    FoundDB{{"Record Found?"}}
    ReturnValue["Return value"]
    GetDefaultConfig["SystemConfig::getDefaultConfig()"]
    LaravelConfig["Config::get() Laravel Helper"]
    
    Request --> SystemConfigGetConfigData
    SystemConfigGetConfigData --> GetCoreConfig
    GetCoreConfig --> QueryDB
    QueryDB --> FoundDB
    FoundDB -->|"Yes"| ReturnValue
    FoundDB -->|"No"| GetDefaultConfig
    GetDefaultConfig --> LaravelConfig
```

**Configuration Storage Flow**

```mermaid
graph TB
    AdminForm["Admin Configuration Form<br/>POST /admin/configuration"]
    StoreMethod["ConfigurationController::store()"]
    ValidateData["ConfigurationForm validation"]
    CreateMethod["CoreConfigRepository::create()"]
    RecursiveArray["recursiveArray() flattens nested data"]
    ProcessField["For each field:<br/>Check channel_based/locale_based"]
    FileUpload{{"File Upload?"}}
    StoreFile["Store file, get path"]
    UpsertRecord["INSERT or UPDATE core_config<br/>code, value, channel_code, locale_code"]
    DispatchEvent["Event: core.configuration.save.after"]
    
    AdminForm --> StoreMethod
    StoreMethod --> ValidateData
    ValidateData --> CreateMethod
    CreateMethod --> RecursiveArray
    RecursiveArray --> ProcessField
    ProcessField --> FileUpload
    FileUpload -->|"Yes"| StoreFile
    FileUpload -->|"No"| UpsertRecord
    StoreFile --> UpsertRecord
    UpsertRecord --> DispatchEvent
```

The retrieval flow starts with `core()->getConfigData()`, which delegates to `SystemConfig::getConfigData()`, then queries the database via `SystemConfig::getCoreConfig()`. If no database value exists, the system falls back to `getDefaultConfig()`, which checks Laravel's config system and field defaults.

The storage flow processes form submissions through `ConfigurationController::store()`, which calls `CoreConfigRepository::create()`. The `recursiveArray()` method flattens nested form data, and each field is processed based on its `channel_based` and `locale_based` flags to determine the appropriate scope for storage.

**Sources:** [packages/Webkul/Core/src/SystemConfig.php:215-232](), [packages/Webkul/Core/src/Repositories/CoreConfigRepository.php:25-116](), [packages/Webkul/Admin/src/Http/Controllers/ConfigurationController.php:53-96](), [packages/Webkul/Admin/src/Http/Requests/ConfigurationForm.php:27-43]()

## Configuration Schema Definition

Configuration schemas are defined in `system.php` files as hierarchical arrays. Each configuration item supports the following structure:

| Element | Purpose | Example |
|---------|---------|---------|
| `key` | Unique dot-notation identifier | `'general.general.locale_options'` |
| `name` | Translation key for display name | `'admin::app.configuration.index.general.title'` |
| `info` | Translation key for description | `'admin::app.configuration.index.general.info'` |
| `icon` | Icon path for admin interface | `'settings/store.svg'` |
| `sort` | Display order (integer) | `1`, `2`, `3` |
| `fields` | Array of field definitions | See field definition structure below |

**Field Definition Structure**

| Field Attribute | Purpose | Example Values |
|----------------|---------|---------------|
| `name` | Field identifier within section | `'weight_unit'`, `'enabled'` |
| `title` | Translation key for field label | `'admin::app.configuration.index.general.unit-options.weight-unit'` |
| `type` | Field input type | `text`, `select`, `boolean`, `textarea`, `editor`, `image`, `file` |
| `default` | Default value if not set | `'kgs'`, `true`, `false` |
| `validation` | Laravel validation rules | `'required'`, `'max:100'`, `'mimes:png,jpg'` |
| `channel_based` | Store channel-specific values | `true`/`false` |
| `locale_based` | Store locale-specific values | `true`/`false` |
| `options` | Available options for select/multiselect | `[['title' => 'Option', 'value' => 'val']]` |
| `depends` | Conditional display dependency | `'enabled:true'` (show only if enabled=true) |

**Configuration Schema Processing**

```mermaid
graph TB
    SystemPhp["system.php returns array"]
    PrepareItems["SystemConfig::prepareConfigurationItems()"]
    DotNotation["Arr::undot(Arr::dot())<br/>Converts keys to nested structure"]
    ProcessSub["processSubConfigItems()<br/>Recursively process children"]
    CreateItem["new Item(key, name, icon, sort,<br/>children, fields)"]
    AddToCollection["Add to items collection"]
    
    SystemPhp --> PrepareItems
    PrepareItems --> DotNotation
    DotNotation --> ProcessSub
    ProcessSub --> CreateItem
    CreateItem --> AddToCollection
```

The `SystemConfig::prepareConfigurationItems()` method converts flat configuration arrays into nested `Item` objects using `Arr::undot()` to transform dot-notation keys into hierarchical structures. The `processSubConfigItems()` method recursively processes nested configuration sections, creating child `Item` objects for each level.

**Sources:** [packages/Webkul/Admin/src/Config/system.php:11-43](), [packages/Webkul/Core/src/SystemConfig.php:64-113](), [packages/Webkul/Core/src/SystemConfig/Item.php:12-22]()

## Multi-Channel and Multi-Locale Configuration

Configuration values can be scoped by channel (store), locale (language), or both, enabling per-store and per-language customization. The `core_config` table stores these values with optional `channel_code` and `locale_code` columns.

**Configuration Scope Lookup Priority**

```mermaid
graph TB
    Request["SystemConfig::getCoreConfig(field, channel, locale)"]
    CheckFlags["SystemConfig::getConfigField()"]
    BothFlags{{"Both Flags?"}}
    ChannelFlag{{"Channel Flag Only?"}}
    LocaleFlag{{"Locale Flag Only?"}}
    QueryBoth["SELECT WHERE code AND channel_code AND locale_code"]
    QueryChannel["SELECT WHERE code AND channel_code"]
    QueryLocale["SELECT WHERE code AND locale_code"]
    QueryGlobal["SELECT WHERE code AND channel_code IS NULL AND locale_code IS NULL"]
    Found{{"Found?"}}
    ReturnValue["Return value"]
    GetDefault["SystemConfig::getDefaultConfig()"]
    
    Request --> CheckFlags
    CheckFlags --> BothFlags
    BothFlags -->|"Yes"| QueryBoth
    BothFlags -->|"No"| ChannelFlag
    ChannelFlag -->|"Yes"| QueryChannel
    ChannelFlag -->|"No"| LocaleFlag
    LocaleFlag -->|"Yes"| QueryLocale
    LocaleFlag -->|"No"| QueryGlobal
    
    QueryBoth --> Found
    QueryChannel --> Found
    QueryLocale --> Found
    QueryGlobal --> Found
    
    Found -->|"Yes"| ReturnValue
    Found -->|"No"| GetDefault
```

The `SystemConfig::getCoreConfig()` method implements this lookup logic. It first checks the field definition using `getConfigField()` to determine scoping flags, then constructs the appropriate repository query.

**Sources:** [packages/Webkul/Core/src/SystemConfig.php:163-194](), [packages/Webkul/Core/src/Repositories/CoreConfigRepository.php:57-81](), [packages/Webkul/Admin/src/Resources/views/configuration/edit.blade.php:52-122]()

## Configuration Field Types

The configuration system renders different field types dynamically through the `v-configurable` Vue component. Each field type has specific rendering logic and validation.

**Supported Field Types**

| Type | Rendering | Validation | File Reference |
|------|-----------|------------|---------------|
| `text` | `<x-admin::form.control-group.control type="text">` | `validations` prop | [field-type.blade.php:64-74]() |
| `password` | `<x-admin::form.control-group.control type="password">` | `validations` prop | [field-type.blade.php:77-87]() |
| `number` | `<x-admin::form.control-group.control type="number">` | `validations` prop | [field-type.blade.php:90-101]() |
| `color` | `<input type="color">` | `validations` prop | [field-type.blade.php:104-120]() |
| `textarea` | `<x-admin::form.control-group.control type="textarea">` | `validations` prop | [field-type.blade.php:123-134]() |
| `editor` | `<x-admin::tinymce>` | `validations` prop | [field-type.blade.php:137-156]() |
| `select` | `<select>` with options | `validations` prop | [field-type.blade.php:159-178]() |
| `multiselect` | `<select multiple>` | `validations` prop | [field-type.blade.php:181-206]() |
| `boolean` | Toggle switch | None (0/1) | [field-type.blade.php:209-228]() |
| `image` | File input with preview | `mimes:bmp,jpeg,jpg,png,webp,svg` | [field-type.blade.php:230-271]() |

**Conditional Field Display**

Fields can depend on other fields using the `depends` attribute. The `v-configurable` component handles the visibility logic based on the `depend-name` prop.

```php
// Example from system.php
[
    'name'    => 'prerender_ignore_urls',
    'type'    => 'textarea',
    'depends' => 'prerender_enabled:true',
]
```

The `ItemField::getDependFieldName()` method resolves the dot-notation key to a form-compatible field name used by the Vue component to watch for changes.

**Sources:** [packages/Webkul/Admin/src/Resources/views/configuration/field-type.blade.php:12-31](), [packages/Webkul/Core/src/SystemConfig/ItemField.php:236-246](), [packages/Webkul/Admin/src/Config/system.php:118-124]()

## Admin Configuration Interface

The admin configuration interface provides a two-level navigation system with search functionality and channel/locale switchers.

**Configuration Navigation Flow**

```mermaid
graph TB
    IndexPage["Configuration Index Page<br/>GET /admin/configuration<br/>View: configuration/index.blade.php"]
    SystemConfigGetItems["system_config()->getItems()"]
    RenderCards["Render section cards<br/>foreach item->getChildren()"]
    ClickCard["Click section card<br/>e.g., 'General' > 'Design'"]
    EditPage["Configuration Edit Page<br/>GET /admin/configuration/general/design<br/>View: configuration/edit.blade.php"]
    GetActiveItem["system_config()->getActiveConfigurationItem()"]
    RenderFields["Render field-type.blade.php"]
    SubmitForm["Submit form<br/>POST /admin/configuration"]
    StoreMethod["ConfigurationController::store()"]
    
    IndexPage --> SystemConfigGetItems
    SystemConfigGetItems --> RenderCards
    RenderCards --> ClickCard
    ClickCard --> EditPage
    EditPage --> GetActiveItem
    GetActiveItem --> RenderFields
    RenderFields --> SubmitForm
    SubmitForm --> StoreMethod
```

**Configuration Search Component**

The index page includes a `v-configuration-search` component that performs an asynchronous search via the `ConfigurationController::search()` method. This method uses `CoreConfigRepository::search()` to find matches within the configuration hierarchy.

**Sources:** [packages/Webkul/Admin/src/Http/Controllers/ConfigurationController.php:23-48](), [packages/Webkul/Admin/src/Resources/views/configuration/index.blade.php:14-24](), [packages/Webkul/Core/src/Repositories/CoreConfigRepository.php:167-190](), [packages/Webkul/Admin/src/Resources/views/configuration/edit.blade.php:125-150]()

---

# Page: Repository Pattern

# Repository Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Attribute/src/Repositories/AttributeFamilyRepository.php](packages/Webkul/Attribute/src/Repositories/AttributeFamilyRepository.php)
- [packages/Webkul/CMS/src/Repositories/PageRepository.php](packages/Webkul/CMS/src/Repositories/PageRepository.php)
- [packages/Webkul/CartRule/src/Repositories/CartRuleRepository.php](packages/Webkul/CartRule/src/Repositories/CartRuleRepository.php)
- [packages/Webkul/CatalogRule/src/Repositories/CatalogRuleRepository.php](packages/Webkul/CatalogRule/src/Repositories/CatalogRuleRepository.php)
- [packages/Webkul/Core/src/Console/Commands/BagistoVersion.php](packages/Webkul/Core/src/Console/Commands/BagistoVersion.php)
- [packages/Webkul/Core/src/Repositories/ChannelRepository.php](packages/Webkul/Core/src/Repositories/ChannelRepository.php)
- [packages/Webkul/Marketing/src/Console/Commands/EmailsCommand.php](packages/Webkul/Marketing/src/Console/Commands/EmailsCommand.php)
- [packages/Webkul/Marketing/src/Helpers/Campaign.php](packages/Webkul/Marketing/src/Helpers/Campaign.php)
- [packages/Webkul/Marketing/src/Repositories/CampaignRepository.php](packages/Webkul/Marketing/src/Repositories/CampaignRepository.php)
- [packages/Webkul/Marketing/src/Repositories/EventRepository.php](packages/Webkul/Marketing/src/Repositories/EventRepository.php)
- [packages/Webkul/Marketing/src/Repositories/TemplateRepository.php](packages/Webkul/Marketing/src/Repositories/TemplateRepository.php)
- [packages/Webkul/Product/src/Providers/ProductServiceProvider.php](packages/Webkul/Product/src/Providers/ProductServiceProvider.php)
- [packages/Webkul/Product/src/Repositories/ProductAttributeValueRepository.php](packages/Webkul/Product/src/Repositories/ProductAttributeValueRepository.php)
- [packages/Webkul/Shop/src/Http/Controllers/CompareController.php](packages/Webkul/Shop/src/Http/Controllers/CompareController.php)
- [packages/Webkul/Shop/src/Http/Resources/CompareItemResource.php](packages/Webkul/Shop/src/Http/Resources/CompareItemResource.php)
- [packages/Webkul/Sitemap/src/Providers/ModuleServiceProvider.php](packages/Webkul/Sitemap/src/Providers/ModuleServiceProvider.php)
- [packages/Webkul/SocialLogin/src/Repositories/CustomerSocialAccountRepository.php](packages/Webkul/SocialLogin/src/Repositories/CustomerSocialAccountRepository.php)

</details>



## Purpose and Scope

This page documents the Repository Pattern implementation in Bagisto, which provides a data access abstraction layer between the application's business logic and data models. The repository pattern centralizes data access logic, enables caching, and simplifies query operations throughout the codebase.

For information about specific repository implementations in the product catalog, see [Product Repository and Search](5.2). For configuration storage and retrieval patterns, see [Configuration Management](2.2).

---

## Overview

Bagisto implements the Repository Pattern using the `prettus/l5-repository` package as a foundation, extended with custom caching capabilities. All repositories inherit from `Webkul\Core\Eloquent\Repository`, which provides a standardized interface for CRUD operations, query building, and result caching [packages/Webkul/Core/src/Eloquent/Repository.php:9-223]().

**Key Benefits:**
- **Abstraction:** Separates data access logic from business logic.
- **Caching:** Built-in cache management with configurable strategies.
- **Consistency:** Uniform API across all data access patterns (e.g., `CartRuleRepository`, `CatalogRuleRepository`, `ChannelRepository`).
- **Flexibility:** Custom logic can be injected into standard `create` and `update` flows.

### Architecture Components

```mermaid
graph TB
    subgraph "Application Layer"
        Controller["Controllers / Helpers / Services"]
    end
    
    subgraph "Repository Layer"
        BaseRepo["Webkul\Core\Eloquent\Repository"]
        PrettusBase["Prettus\Repository\Eloquent\BaseRepository"]
        
        BaseRepo -->|extends| PrettusBase
    end
    
    subgraph "Concrete Repositories"
        ChannelRepo["ChannelRepository"]
        CartRuleRepo["CartRuleRepository"]
        ProductAttrRepo["ProductAttributeValueRepository"]
        
        ChannelRepo -->|extends| BaseRepo
        CartRuleRepo -->|extends| BaseRepo
        ProductAttrRepo -->|extends| BaseRepo
    end
    
    subgraph "Data Layer"
        Model["Eloquent Models (Contracts/Proxies)"]
        Database[("Database")]
    end
    
    Controller --> ChannelRepo
    Controller --> CartRuleRepo
    
    ChannelRepo --> Model
    CartRuleRepo --> Model
    
    Model --> Database
```

**Sources:** [packages/Webkul/Core/src/Eloquent/Repository.php:9-11](), [packages/Webkul/Core/src/Repositories/ChannelRepository.php:7-9](), [packages/Webkul/CartRule/src/Repositories/CartRuleRepository.php:11-17]()

---

## Base Repository Implementation

### Class Structure

The base repository class provides the foundation for all repositories in Bagisto, wrapping Eloquent operations and adding custom finders [packages/Webkul/Core/src/Eloquent/Repository.php:9-223]().

```mermaid
classDiagram
    class Repository {
        <<Abstract>>
        #array cacheOnly
        #array cacheExcept
        #bool cleanEnabled
        +model() string*
        +create(array $data)
        +update(array $data, $id)
        +find($id, $columns)
        +findOneByField($field, $value)
        +findOneWhere(array $where)
        +count(array $where)
        +getModel()
    }
    
    class ChannelRepository {
        +model() "Webkul\Core\Contracts\Channel"
        +create(array $data)
        +update(array $data, $id)
        +uploadImages($data, $channel)
    }

    class CartRuleRepository {
        +model() CartRule::class
        +create(array $data)
        +update(array $data, $id)
        +getConditionAttributes()
    }

    Repository <|-- ChannelRepository
    Repository <|-- CartRuleRepository
```

**Sources:** [packages/Webkul/Core/src/Eloquent/Repository.php:9-11](), [packages/Webkul/Core/src/Repositories/ChannelRepository.php:14-17](), [packages/Webkul/CartRule/src/Repositories/CartRuleRepository.php:41-44]()

### Core Properties

The repository supports caching configuration via specific properties [packages/Webkul/Core/src/Eloquent/Repository.php:14-32]():

| Property | Type | Purpose |
|----------|------|---------|
| `$cacheOnly` | `array` | Whitelist of methods to cache. |
| `$cacheExcept` | `array` | Blacklist of methods to exclude from cache. |
| `$cleanEnabled` | `bool` | Enable automatic cache invalidation on write. |

---

## Caching System

### Cache Decision Flow

The caching system determines whether to cache method results based on a hierarchical configuration system. If enabled, the repository uses the `CacheableRepository` trait from the Prettus package.

```mermaid
graph TD
    Call["Repository Method Call"] --> CheckCache["Check: repository.cache.enabled"]
    CheckCache -->|Enabled| CheckOnly["Check: cacheOnly whitelist"]
    CheckOnly -->|In List| UseCache["Fetch from Cache Store"]
    CheckOnly -->|Not in List| CheckExcept["Check: cacheExcept blacklist"]
    CheckExcept -->|In List| NoCache["Direct DB Query"]
    CheckExcept -->|Not in List| UseCache
    CheckCache -->|Disabled| NoCache
    UseCache -->|Hit| Return["Return Cached Data"]
    UseCache -->|Miss| NoCache
    NoCache --> DB["Execute Eloquent Query"]
    DB --> Save["Store in Cache"]
    Save --> Return
```

**Sources:** [packages/Webkul/Core/src/Eloquent/Repository.php:48-80]()

### Cache Invalidation

Cache cleaning occurs automatically when write operations (`create`, `update`, `delete`) are performed, provided `cleanEnabled` is true [packages/Webkul/Core/src/Eloquent/Repository.php:38-46]().

---

## Repository Methods

### Query Methods

The base repository extends standard Eloquent methods with specialized finders:

| Method | Parameters | Return Type | Description |
|--------|------------|-------------|-------------|
| `find()` | `$id, $columns = ['*']` | `Model\|null` | Finds record by primary key [packages/Webkul/Core/src/Eloquent/Repository.php:94-105](). |
| `findOneByField()` | `$field, $value, $columns` | `Model\|null` | Finds first record by specific field [packages/Webkul/Core/src/Eloquent/Repository.php:120-130](). |
| `findOneWhere()` | `array $where, $columns` | `Model\|null` | Finds first record by multiple conditions [packages/Webkul/Core/src/Eloquent/Repository.php:144-156](). |
| `count()` | `array $where, $columns` | `int` | Counts records matching criteria [packages/Webkul/Core/src/Eloquent/Repository.php:158-175](). |

### Custom Logic in Repositories

Concrete repositories often override `create` and `update` to handle complex relationships or file uploads:

- **`ChannelRepository`**: Handles multi-locale translations and logo/favicon uploads during creation and updates [packages/Webkul/Core/src/Repositories/ChannelRepository.php:24-73]().
- **`CartRuleRepository`**: Manages synchronization of channels, customer groups, and coupon generation logic [packages/Webkul/CartRule/src/Repositories/CartRuleRepository.php:51-146]().
- **`ProductAttributeValueRepository`**: Implements specialized `saveValues` logic to handle different attribute types (boolean, price, image) and channel/locale-specific values [packages/Webkul/Product/src/Repositories/ProductAttributeValueRepository.php:27-140]().

**Sources:** [packages/Webkul/Core/src/Repositories/ChannelRepository.php:24-100](), [packages/Webkul/CartRule/src/Repositories/CartRuleRepository.php:51-146](), [packages/Webkul/Product/src/Repositories/ProductAttributeValueRepository.php:27-140]()

---

## Repository Usage Across Packages

Repositories are used throughout Bagisto to encapsulate data logic, often injected into other repositories or helpers.

### Dependency Injection Example

Repositories frequently depend on other repositories to perform complex operations. For example, `CartRuleRepository` injects several repositories to manage its dependencies [packages/Webkul/CartRule/src/Repositories/CartRuleRepository.php:24-36]():

```php
public function __construct(
    protected AttributeFamilyRepository $attributeFamilyRepository,
    protected AttributeRepository $attributeRepository,
    protected CategoryRepository $categoryRepository,
    protected CartRuleCouponRepository $cartRuleCouponRepository,
    // ... other repositories
    Container $container
) {
    parent::__construct($container);
}
```

### Usage in Helpers and Resources

- **Helpers**: The `Campaign` helper uses `CampaignRepository` and `EventRepository` to process and queue newsletter emails [packages/Webkul/Marketing/src/Helpers/Campaign.php:20-41]().
- **API Resources**: `CompareItemResource` uses `AttributeFamilyRepository` to fetch comparable attributes for the product comparison feature [packages/Webkul/Shop/src/Http/Resources/CompareItemResource.php:27]().
- **Social Login**: `CustomerSocialAccountRepository` uses `CustomerRepository` to find or create customers based on social provider data [packages/Webkul/SocialLogin/src/Repositories/CustomerSocialAccountRepository.php:38-71]().

**Sources:** [packages/Webkul/CartRule/src/Repositories/CartRuleRepository.php:24-36](), [packages/Webkul/Marketing/src/Helpers/Campaign.php:20-41](), [packages/Webkul/Shop/src/Http/Resources/CompareItemResource.php:27](), [packages/Webkul/SocialLogin/src/Repositories/CustomerSocialAccountRepository.php:38-71]()

---

## Creating a New Repository

To implement a new repository in a Bagisto package:

1.  **Define a Contract**: Create an interface in the `Contracts` namespace.
2.  **Implement the Repository**: Extend `Webkul\Core\Eloquent\Repository`.
3.  **Specify the Model**: Implement the `model()` method returning the Contract class string [packages/Webkul/Core/src/Repositories/ChannelRepository.php:14-17]().
4.  **Register the Model**: In the package's `ModuleServiceProvider`, add the model to the `$models` array [packages/Webkul/Sitemap/src/Providers/ModuleServiceProvider.php:15-18]().

**Example Repository Definition:**
```php
namespace Webkul\CMS\Repositories;

use Webkul\Core\Eloquent\Repository;

class PageRepository extends Repository
{
    public function model(): string
    {
        return 'Webkul\CMS\Contracts\Page';
    }
}
```

**Sources:** [packages/Webkul/CMS/src/Repositories/PageRepository.php:10-19](), [packages/Webkul/Sitemap/src/Providers/ModuleServiceProvider.php:15-18]()

---

# Page: Localization System

# Localization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/Resources/lang/ar/app.php](packages/Webkul/Admin/src/Resources/lang/ar/app.php)
- [packages/Webkul/Admin/src/Resources/lang/de/app.php](packages/Webkul/Admin/src/Resources/lang/de/app.php)
- [packages/Webkul/Admin/src/Resources/lang/en/app.php](packages/Webkul/Admin/src/Resources/lang/en/app.php)
- [packages/Webkul/Admin/src/Resources/lang/es/app.php](packages/Webkul/Admin/src/Resources/lang/es/app.php)
- [packages/Webkul/Admin/src/Resources/lang/fa/app.php](packages/Webkul/Admin/src/Resources/lang/fa/app.php)
- [packages/Webkul/Admin/src/Resources/lang/fr/app.php](packages/Webkul/Admin/src/Resources/lang/fr/app.php)
- [packages/Webkul/Admin/src/Resources/lang/it/app.php](packages/Webkul/Admin/src/Resources/lang/it/app.php)
- [packages/Webkul/Admin/src/Resources/lang/nl/app.php](packages/Webkul/Admin/src/Resources/lang/nl/app.php)
- [packages/Webkul/Admin/src/Resources/lang/pl/app.php](packages/Webkul/Admin/src/Resources/lang/pl/app.php)
- [packages/Webkul/Admin/src/Resources/lang/pt_BR/app.php](packages/Webkul/Admin/src/Resources/lang/pt_BR/app.php)
- [packages/Webkul/Admin/src/Resources/lang/tr/app.php](packages/Webkul/Admin/src/Resources/lang/tr/app.php)
- [packages/Webkul/Shop/src/Resources/lang/ar/app.php](packages/Webkul/Shop/src/Resources/lang/ar/app.php)
- [packages/Webkul/Shop/src/Resources/lang/de/app.php](packages/Webkul/Shop/src/Resources/lang/de/app.php)
- [packages/Webkul/Shop/src/Resources/lang/en/app.php](packages/Webkul/Shop/src/Resources/lang/en/app.php)
- [packages/Webkul/Shop/src/Resources/lang/es/app.php](packages/Webkul/Shop/src/Resources/lang/es/app.php)
- [packages/Webkul/Shop/src/Resources/lang/fa/app.php](packages/Webkul/Shop/src/Resources/lang/fa/app.php)
- [packages/Webkul/Shop/src/Resources/lang/it/app.php](packages/Webkul/Shop/src/Resources/lang/it/app.php)
- [packages/Webkul/Shop/src/Resources/lang/ja/app.php](packages/Webkul/Shop/src/Resources/lang/ja/app.php)
- [packages/Webkul/Shop/src/Resources/lang/nl/app.php](packages/Webkul/Shop/src/Resources/lang/nl/app.php)
- [packages/Webkul/Shop/src/Resources/lang/pl/app.php](packages/Webkul/Shop/src/Resources/lang/pl/app.php)
- [packages/Webkul/Shop/src/Resources/lang/pt_BR/app.php](packages/Webkul/Shop/src/Resources/lang/pt_BR/app.php)
- [packages/Webkul/Shop/src/Resources/lang/tr/app.php](packages/Webkul/Shop/src/Resources/lang/tr/app.php)

</details>



## Overview

The Localization System provides internationalization (i18n) and localization (l10n) capabilities across Bagisto's Admin Panel and Shop Frontend. It supports 17+ languages (with 11+ providing near-complete coverage) and enables content translation, locale-specific formatting, and multi-language user experiences. The system integrates with Laravel's built-in localization features and the multi-channel architecture described in [Multi-Channel and Multi-Locale Architecture](#1.3).

For specific implementation details:
- Admin Panel translation structure: see [Admin Panel Localization](#3.1)
- Shop Frontend translation structure: see [Shop Frontend Localization](#3.2)
- Adding new languages and using translation helpers: see [Implementing Multi-Language Support](#3.3)

## Architecture Overview

The localization system operates at multiple layers, from locale resolution through the Core system to translation file loading via Laravel's translation service.

### Translation Flow: Code to Entity Space

This diagram maps the relationship between high-level localization concepts and the specific code entities that implement them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        LOC_REQ["User Language Preference"]
        TRANS_STR["Translated UI Text"]
    end

    subgraph "Code Entity Space"
        CORE["Webkul\Core\Core Facade"]
        LOC_MOD["Webkul\Core\Models\Locale"]
        CHAN_MOD["Webkul\Core\Models\Channel"]
        TRANS_FAC["Illuminate\Support\Facades\Lang"]
        
        FILE_ADMIN["packages/Webkul/Admin/src/Resources/lang/{locale}/app.php"]
        FILE_SHOP["packages/Webkul/Shop/src/Resources/lang/{locale}/app.php"]
    end

    LOC_REQ --> CORE
    CORE --> CHAN_MOD
    CHAN_MOD -->|default_locale_id| LOC_MOD
    CORE -->|setLocale()| TRANS_FAC
    TRANS_FAC -->|loads| FILE_ADMIN
    TRANS_FAC -->|loads| FILE_SHOP
    FILE_ADMIN --> TRANS_STR
    FILE_SHOP --> TRANS_STR

    style CORE fill:none
    style TRANS_FAC fill:none
```

**Sources:**
- [packages/Webkul/Admin/src/Resources/lang/en/app.php:1-100]()
- [packages/Webkul/Shop/src/Resources/lang/en/app.php:1-100]()

## Supported Languages

Bagisto includes extensive translations for various locales. While English (`en`) serves as the source, other languages like Arabic (`ar`), Portuguese (`pt_BR`), and Farsi (`fa`) provide comprehensive coverage for both Admin and Shop interfaces.

| Locale Code | Language | Admin File Example | Shop File Example | Direction |
|-------------|----------|--------------------|-------------------|-----------|
| `en` | English | [Admin/lang/en/app.php]() | [Shop/lang/en/app.php]() | LTR |
| `ar` | Arabic | [Admin/lang/ar/app.php]() | [Shop/lang/ar/app.php]() | RTL |
| `pt_BR` | Portuguese (Brazil) | [Admin/lang/pt_BR/app.php]() | [Shop/lang/pt_BR/app.php]() | LTR |
| `fa` | Persian | [Admin/lang/fa/app.php]() | [Shop/lang/fa/app.php]() | RTL |
| `tr` | Turkish | [Admin/lang/tr/app.php]() | [Shop/lang/tr/app.php]() | LTR |
| `es` | Spanish | [Admin/lang/es/app.php]() | [Shop/lang/es/app.php]() | LTR |
| `de` | German | [Admin/lang/de/app.php]() | [Shop/lang/de/app.php]() | LTR |
| `fr` | French | [Admin/lang/fr/app.php]() | [Shop/lang/fr/app.php]() | LTR |
| `nl` | Dutch | [Admin/lang/nl/app.php]() | [Shop/lang/nl/app.php]() | LTR |
| `it` | Italian | [Admin/lang/it/app.php]() | [Shop/lang/it/app.php]() | LTR |
| `pl` | Polish | [Admin/lang/pl/app.php]() | [Shop/lang/pl/app.php]() | LTR |

**Sources:**
- [packages/Webkul/Admin/src/Resources/lang/en/app.php:1-10]()
- [packages/Webkul/Admin/src/Resources/lang/ar/app.php:1-10]()
- [packages/Webkul/Admin/src/Resources/lang/pt_BR/app.php:1-10]()
- [packages/Webkul/Admin/src/Resources/lang/fa/app.php:1-10]()

## Translation Key Structure

Translation keys follow a hierarchical dot notation structure. Each language file returns a nested PHP array.

### Admin Panel Key Hierarchy

The Admin panel uses a deep nesting strategy to organize strings by functional module (e.g., users, dashboard, notifications).

```mermaid
graph LR
    ROOT["admin::app"]
    
    USERS["users"]
    DASHBOARD["dashboard"]
    NOTIF["notifications"]
    ACCOUNT["account"]
    
    SESS["sessions"]
    FORGET["forget-password"]
    VERIFY["verify"]
    
    EMAIL["email"]
    PASS["password"]
    SUBMIT["submit-btn"]
    
    ROOT --> USERS
    ROOT --> DASHBOARD
    ROOT --> NOTIF
    ROOT --> ACCOUNT
    
    USERS --> SESS
    USERS --> FORGET
    USERS --> VERIFY
    
    SESS --> EMAIL
    SESS --> PASS
    SESS --> SUBMIT
```

#### Admin Key Examples

| Translation Key | Example Usage | File Location |
|----------------|---------------|---------------|
| `admin::app.users.sessions.email` | "Email Address" | [packages/Webkul/Admin/src/Resources/lang/en/app.php:6-6]() |
| `admin::app.users.verify.title` | "Verify Two-Factor Authentication" | [packages/Webkul/Admin/src/Resources/lang/en/app.php:42-42]() |
| `admin::app.dashboard.index.revenue` | "Revenue :total" | [packages/Webkul/Admin/src/Resources/lang/en/app.php:148-148]() |
| `admin::app.account.edit.update-success` | "Account updated successfully" | [packages/Webkul/Admin/src/Resources/lang/en/app.php:82-82]() |

**Sources:**
- [packages/Webkul/Admin/src/Resources/lang/en/app.php:4-168]()

### Shop Frontend Key Hierarchy

The Shop frontend organizes strings by customer actions and UI components.

| Translation Key | Example Usage | File Location |
|----------------|---------------|---------------|
| `shop::app.customers.login-form.title` | "Sign In" | [packages/Webkul/Shop/src/Resources/lang/en/app.php:45-45]() |
| `shop::app.customers.signup-form.success` | "Account created successfully." | [packages/Webkul/Shop/src/Resources/lang/en/app.php:64-64]() |
| `shop::app.customers.account.profile.index.edit` | "Edit" | [packages/Webkul/Shop/src/Resources/lang/en/app.php:83-83]() |
| `shop::app.customers.account.addresses.index.add-address` | "Add Address" | [packages/Webkul/Shop/src/Resources/lang/en/app.php:118-118]() |

**Sources:**
- [packages/Webkul/Shop/src/Resources/lang/en/app.php:4-150]()

## Parameter Replacement

Translation strings support dynamic parameter replacement using colon-prefixed placeholders. This allows for contextual data injection while maintaining localizable sentence structures.

| Pattern | Code Reference | Example Output |
|---------|----------------|----------------|
| `:bagisto` | [Admin/lang/en/app.php:9]() | "Powered by Bagisto..." |
| `:admin_name` | [Admin/lang/en/app.php:88]() | "Dear John Doe" |
| `:product_count` | [Admin/lang/en/app.php:138]() | "5+ More Images" |
| `:total` | [Admin/lang/en/app.php:148]() | "Revenue $500.00" |
| `:current_year` | [Shop/lang/en/app.php:11]() | "© Copyright 2010 - 2025" |

**Sources:**
- [packages/Webkul/Admin/src/Resources/lang/en/app.php:9-148]()
- [packages/Webkul/Shop/src/Resources/lang/en/app.php:11-11]()

## Right-to-Left (RTL) Support

Bagisto provides native support for RTL languages such as Arabic (`ar`) and Persian (`fa`). The system not only translates the text but also allows the UI to flip orientation based on the `direction` attribute of the `Locale` model.

**Arabic Admin Example:**
- `admin::app.users.sessions.title` -> "تسجيل الدخول" [packages/Webkul/Admin/src/Resources/lang/ar/app.php:11-11]()
- `admin::app.dashboard.index.title` -> "لوحة التحكم" [packages/Webkul/Admin/src/Resources/lang/ar/app.php:155-155]()

**Persian Admin Example:**
- `admin::app.users.sessions.title` -> "ورود" [packages/Webkul/Admin/src/Resources/lang/fa/app.php:11-11]()
- `admin::app.dashboard.index.title` -> "داشبورد" [packages/Webkul/Admin/src/Resources/lang/fa/app.php:156-156]()

**Sources:**
- [packages/Webkul/Admin/src/Resources/lang/ar/app.php:11-155]()
- [packages/Webkul/Admin/src/Resources/lang/fa/app.php:11-156]()

## Summary

The Localization System ensures a consistent multi-language experience by:
1. **Centralizing strings** in `Resources/lang` directories within each package.
2. **Utilizing Laravel's Translator** for high-performance string retrieval and caching.
3. **Supporting RTL** layouts for global accessibility.
4. **Providing dynamic parameters** for flexible content generation.

For further details, refer to the child pages:
- [Admin Panel Localization](#3.1)
- [Shop Frontend Localization](#3.2)
- [Implementing Multi-Language Support](#3.3)

---

# Page: Admin Panel Localization

# Admin Panel Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/Resources/lang/ar/app.php](packages/Webkul/Admin/src/Resources/lang/ar/app.php)
- [packages/Webkul/Admin/src/Resources/lang/bn/app.php](packages/Webkul/Admin/src/Resources/lang/bn/app.php)
- [packages/Webkul/Admin/src/Resources/lang/de/app.php](packages/Webkul/Admin/src/Resources/lang/de/app.php)
- [packages/Webkul/Admin/src/Resources/lang/en/app.php](packages/Webkul/Admin/src/Resources/lang/en/app.php)
- [packages/Webkul/Admin/src/Resources/lang/es/app.php](packages/Webkul/Admin/src/Resources/lang/es/app.php)
- [packages/Webkul/Admin/src/Resources/lang/fa/app.php](packages/Webkul/Admin/src/Resources/lang/fa/app.php)
- [packages/Webkul/Admin/src/Resources/lang/fr/app.php](packages/Webkul/Admin/src/Resources/lang/fr/app.php)
- [packages/Webkul/Admin/src/Resources/lang/he/app.php](packages/Webkul/Admin/src/Resources/lang/he/app.php)
- [packages/Webkul/Admin/src/Resources/lang/hi_IN/app.php](packages/Webkul/Admin/src/Resources/lang/hi_IN/app.php)
- [packages/Webkul/Admin/src/Resources/lang/it/app.php](packages/Webkul/Admin/src/Resources/lang/it/app.php)
- [packages/Webkul/Admin/src/Resources/lang/ja/app.php](packages/Webkul/Admin/src/Resources/lang/ja/app.php)
- [packages/Webkul/Admin/src/Resources/lang/nl/app.php](packages/Webkul/Admin/src/Resources/lang/nl/app.php)
- [packages/Webkul/Admin/src/Resources/lang/pl/app.php](packages/Webkul/Admin/src/Resources/lang/pl/app.php)
- [packages/Webkul/Admin/src/Resources/lang/pt_BR/app.php](packages/Webkul/Admin/src/Resources/lang/pt_BR/app.php)
- [packages/Webkul/Admin/src/Resources/lang/ru/app.php](packages/Webkul/Admin/src/Resources/lang/ru/app.php)
- [packages/Webkul/Admin/src/Resources/lang/sin/app.php](packages/Webkul/Admin/src/Resources/lang/sin/app.php)
- [packages/Webkul/Admin/src/Resources/lang/tr/app.php](packages/Webkul/Admin/src/Resources/lang/tr/app.php)
- [packages/Webkul/Admin/src/Resources/lang/uk/app.php](packages/Webkul/Admin/src/Resources/lang/uk/app.php)
- [packages/Webkul/Admin/src/Resources/lang/zh_CN/app.php](packages/Webkul/Admin/src/Resources/lang/zh_CN/app.php)

</details>



## Purpose and Scope

This document describes the localization system for the Bagisto admin panel, including translation file structure, key organization, placeholder syntax, and supported languages. The admin panel supports over 17 languages with comprehensive translations for all interface elements including forms, datagrids, notifications, 2FA, RMA, and booking terminology.

For shop frontend localization, see [Shop Frontend Localization](3.2). For technical implementation details on adding new languages and using localization helpers, see [Implementing Multi-Language Support](3.3).

---

## Translation File Architecture

### Directory Structure

Admin panel translations are stored in a standardized directory structure within the Admin package. Each language has its own subdirectory containing an `app.php` file:

```
packages/Webkul/Admin/src/Resources/lang/
├── en/          # English (Base)
│   └── app.php
├── ar/          # Arabic (RTL)
│   └── app.php
├── zh_CN/       # Chinese (Simplified)
│   └── app.php
├── hi_IN/       # Hindi
│   └── app.php
├── ru/          # Russian
│   └── app.php
├── pt_BR/       # Portuguese (Brazil)
│   └── app.php
├── fa/          # Persian (RTL)
│   └── app.php
└── ...          # 10+ other languages
```

Each `app.php` file returns a deeply nested associative array. This structure allows for a clean separation of concerns, ensuring that UI components can access strings via dot-notation keys (e.g., `admin::app.users.sessions.title`).

**Sources:** [packages/Webkul/Admin/src/Resources/lang/en/app.php:1-3](), [packages/Webkul/Admin/src/Resources/lang/ar/app.php:1-3](), [packages/Webkul/Admin/src/Resources/lang/zh_CN/app.php:1-3]()

---

## Translation Key Hierarchy

### Top-Level Organization

The admin translation system is organized by functional modules. This hierarchy maps directly to the sidebar navigation and administrative workflows.

```mermaid
graph TD
    ROOT["admin::app.*"]
    ROOT --> USERS["users.*"]
    ROOT --> ACCOUNT["account.*"]
    ROOT --> DASH["dashboard.*"]
    ROOT --> SALES["sales.*"]
    ROOT --> CATALOG["catalog.*"]
    ROOT --> CUSTOMERS["customers.*"]
    ROOT --> SETTINGS["settings.*"]
    
    USERS --> SESSIONS["sessions.*"]
    USERS --> VERIFY["verify (2FA).*"]
    
    ACCOUNT --> EDIT["edit.*"]
    ACCOUNT --> EMAILS["emails (Backup Codes).*"]
    
    SALES --> ORDERS["orders.*"]
    SALES --> RMA["rma (Returns).*"]
    SALES --> SHIPMENTS["shipments.*"]
```

**Module Descriptions:**

| Key | Purpose | Example File Location |
|-----|---------|-----------------------|
| `users` | Auth sessions, password recovery, and 2FA verification. | [packages/Webkul/Admin/src/Resources/lang/en/app.php:4-45]() |
| `account` | Admin profile management, 2FA setup, and backup codes. | [packages/Webkul/Admin/src/Resources/lang/en/app.php:68-119]() |
| `dashboard` | Metrics, revenue stats, and top-performing categories. | [packages/Webkul/Admin/src/Resources/lang/en/app.php:121-171]() |
| `notifications` | Order status alerts and system notifications. | [packages/Webkul/Admin/src/Resources/lang/en/app.php:47-66]() |
| `sales` | Orders, Invoices, Shipments, and RMA management. | [packages/Webkul/Admin/src/Resources/lang/zh_CN/app.php:173-206]() |

**Sources:** [packages/Webkul/Admin/src/Resources/lang/en/app.php:4-171](), [packages/Webkul/Admin/src/Resources/lang/zh_CN/app.php:173-206]()

---

## Specialized Terminology

### Two-Factor Authentication (2FA)

Bagisto includes a comprehensive 2FA system for admin security. Localization covers the setup (QR scanning), verification, and recovery (backup codes) flows.

```mermaid
graph LR
    subgraph "Code Entity Space"
        VERIFY_KEY["admin::app.users.verify"]
        SETUP_KEY["admin::app.account.setup"]
        EMAIL_KEY["admin::app.account.emails.backup-codes"]
    end

    subgraph "Natural Language Space"
        VERIFY_KEY --- V_LABEL["'Verify Two-Factor Authentication'"]
        SETUP_KEY --- S_LABEL["'Scan this QR code in your Google Authenticator app'"]
        EMAIL_KEY --- E_LABEL["'Two-Factor Authentication Backup Codes'"]
    end
```

| Key | English | Arabic | Chinese (CN) |
|-----|---------|--------|--------------|
| `account.setup.title` | "Enable Two-Factor Authentication" | "تمكين المصادقة الثنائية" | "启用双重身份验证" |
| `account.messages.enabled-success` | "Two-Factor Authentication enabled successfully." | "تم تمكين المصادقة الثنائية بنجاح." | "双重身份验证已成功启用。" |
| `account.emails.backup-codes.subject` | "Two-Factor Authentication Backup Codes" | "رموز النسخ الاحتياطي للمصادقة الثنائية" | "双重身份验证备份代码" |

**Sources:** [packages/Webkul/Admin/src/Resources/lang/en/app.php:37-44](), [packages/Webkul/Admin/src/Resources/lang/en/app.php:91-118](), [packages/Webkul/Admin/src/Resources/lang/ar/app.php:91-118](), [packages/Webkul/Admin/src/Resources/lang/zh_CN/app.php:91-118]()

### RMA and Order Statuses

The Return Merchandise Authorization (RMA) system and Order lifecycle use specific terminology to describe statuses across different locales.

| Status Key | English | Dutch | Persian (FA) |
|------------|---------|-------|--------------|
| `pending` | "Order Pending" | "Bestelling In Afwachting" | "سفارش در انتظار" |
| `processing` | "Order Processing" | "Bestelling In Verwerking" | "سفارش در حال پردازش" |
| `canceled` | "Order Canceled" | "Bestelling Geannuleerd" | "سفارش کنسل شده" |

**Sources:** [packages/Webkul/Admin/src/Resources/lang/en/app.php:57-65](), [packages/Webkul/Admin/src/Resources/lang/nl/app.php:57-65](), [packages/Webkul/Admin/src/Resources/lang/fa/app.php:57-65]()

---

## Dashboard Metrics and Placeholders

The dashboard utilizes dynamic placeholders to inject calculated values into translated strings.

```mermaid
graph TD
    subgraph "Code Entity Space"
        REVENUE["admin::app.dashboard.index.revenue"]
        ORDER_COUNT["admin::app.dashboard.index.order-count"]
        DATE_DUR["admin::app.dashboard.index.date-duration"]
    end

    subgraph "Placeholder Resolution"
        REVENUE --- P1[":total"]
        ORDER_COUNT --- P2[":count"]
        DATE_DUR --- P3[":start - :end"]
    end
```

**Common Placeholder Patterns:**

| Key | Translation String | Usage |
|-----|--------------------|-------|
| `dashboard.index.revenue` | "Revenue :total" | Displays formatted currency |
| `dashboard.index.order-count` | ":count Orders" | Displays total number of orders |
| `dashboard.index.date-duration` | ":start - :end" | Displays the date range for statistics |
| `dashboard.index.sku` | "SKU - :sku" | Identifies products in widgets |

**Sources:** [packages/Webkul/Admin/src/Resources/lang/en/app.php:121-167]()

---

## RTL and Multi-Script Support

Bagisto handles Right-to-Left (RTL) scripts (Arabic, Persian, Hebrew) and complex scripts (Hindi, Chinese, Japanese) through its localization files.

| Locale | File Path | Script Type |
|--------|-----------|-------------|
| `ar` | `packages/Webkul/Admin/src/Resources/lang/ar/app.php` | RTL (Arabic) |
| `fa` | `packages/Webkul/Admin/src/Resources/lang/fa/app.php` | RTL (Persian) |
| `zh_CN`| `packages/Webkul/Admin/src/Resources/lang/zh_CN/app.php`| Logographic (Chinese) |
| `hi_IN`| `packages/Webkul/Admin/src/Resources/lang/hi_IN/app.php`| Abugida (Hindi) |

**Sources:** [packages/Webkul/Admin/src/Resources/lang/ar/app.php:1-12](), [packages/Webkul/Admin/src/Resources/lang/fa/app.php:1-12](), [packages/Webkul/Admin/src/Resources/lang/zh_CN/app.php:1-12]()

---

## DataGrid Localization

DataGrids use a consistent nested structure for column headers and mass actions. This ensures that tables like "Orders" or "Customers" maintain a uniform look across languages.

**Example: Order DataGrid (Chinese Simplified):**
- `admin::app.sales.orders.index.datagrid.id`: "订单号：#:id"
- `admin::app.sales.orders.index.datagrid.grand-total`: "总计"
- `admin::app.sales.orders.index.datagrid.status`: "状态"

**Sources:** [packages/Webkul/Admin/src/Resources/lang/zh_CN/app.php:187-205]()

---

## Best Practices for Admin Translations

1.  **Maintain Placeholder Names:** Never translate the placeholder keys (e.g., `:count`, `:total`). They must remain identical to the English base to be correctly replaced by the `trans()` helper.
2.  **Dot Notation:** Access keys using the `admin::app` namespace to avoid collisions with other packages.
3.  **HTML in Strings:** Some keys contain HTML tags (e.g., `<b>`). Ensure these are preserved to maintain UI styling.
4.  **Contextual Keys:** If a word like "Save" appears in different contexts (e.g., a button vs. a status), use specific keys like `save-btn` vs `save-status`.

**Sources:** [packages/Webkul/Admin/src/Resources/lang/en/app.php:9-20](), [packages/Webkul/Admin/src/Resources/lang/en/app.php:88-100]()

---

# Page: Shop Frontend Localization

# Shop Frontend Localization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Shop/src/Resources/lang/ar/app.php](packages/Webkul/Shop/src/Resources/lang/ar/app.php)
- [packages/Webkul/Shop/src/Resources/lang/bn/app.php](packages/Webkul/Shop/src/Resources/lang/bn/app.php)
- [packages/Webkul/Shop/src/Resources/lang/de/app.php](packages/Webkul/Shop/src/Resources/lang/de/app.php)
- [packages/Webkul/Shop/src/Resources/lang/en/app.php](packages/Webkul/Shop/src/Resources/lang/en/app.php)
- [packages/Webkul/Shop/src/Resources/lang/es/app.php](packages/Webkul/Shop/src/Resources/lang/es/app.php)
- [packages/Webkul/Shop/src/Resources/lang/fa/app.php](packages/Webkul/Shop/src/Resources/lang/fa/app.php)
- [packages/Webkul/Shop/src/Resources/lang/fr/app.php](packages/Webkul/Shop/src/Resources/lang/fr/app.php)
- [packages/Webkul/Shop/src/Resources/lang/he/app.php](packages/Webkul/Shop/src/Resources/lang/he/app.php)
- [packages/Webkul/Shop/src/Resources/lang/hi_IN/app.php](packages/Webkul/Shop/src/Resources/lang/hi_IN/app.php)
- [packages/Webkul/Shop/src/Resources/lang/it/app.php](packages/Webkul/Shop/src/Resources/lang/it/app.php)
- [packages/Webkul/Shop/src/Resources/lang/ja/app.php](packages/Webkul/Shop/src/Resources/lang/ja/app.php)
- [packages/Webkul/Shop/src/Resources/lang/nl/app.php](packages/Webkul/Shop/src/Resources/lang/nl/app.php)
- [packages/Webkul/Shop/src/Resources/lang/pl/app.php](packages/Webkul/Shop/src/Resources/lang/pl/app.php)
- [packages/Webkul/Shop/src/Resources/lang/pt_BR/app.php](packages/Webkul/Shop/src/Resources/lang/pt_BR/app.php)
- [packages/Webkul/Shop/src/Resources/lang/ru/app.php](packages/Webkul/Shop/src/Resources/lang/ru/app.php)
- [packages/Webkul/Shop/src/Resources/lang/sin/app.php](packages/Webkul/Shop/src/Resources/lang/sin/app.php)
- [packages/Webkul/Shop/src/Resources/lang/tr/app.php](packages/Webkul/Shop/src/Resources/lang/tr/app.php)
- [packages/Webkul/Shop/src/Resources/lang/uk/app.php](packages/Webkul/Shop/src/Resources/lang/uk/app.php)
- [packages/Webkul/Shop/src/Resources/lang/zh_CN/app.php](packages/Webkul/Shop/src/Resources/lang/zh_CN/app.php)

</details>



## Purpose and Scope

This page documents the localization system for the Bagisto shop frontend, which provides customer-facing translations for the storefront interface. This covers the translation file structure, key hierarchy, and supported languages for customer interactions including product browsing, account management, checkout, and all public-facing UI components.

For admin panel localization, see [Admin Panel Localization](3.1). For technical implementation details on adding new languages, see [Implementing Multi-Language Support](3.3).

---

## Localization File Structure

Shop frontend translations are organized in a hierarchical directory structure with separate files for each locale. All language files reside in the `packages/Webkul/Shop/src/Resources/lang/` directory [packages/Webkul/Shop/src/Resources/lang/en/app.php:1-3]().

### Localization Architecture Diagram
This diagram bridges the "Natural Language Space" (Locales) to the "Code Entity Space" (File paths and key structures).

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        EN["English (en)"]
        AR["Arabic (ar)"]
        ES["Spanish (es)"]
        DE["German (de)"]
        HI["Hindi (hi_IN)"]
        TR["Turkish (tr)"]
    end

    subgraph "CodeEntitySpace"
        LangDir["packages/Webkul/Shop/src/Resources/lang/"]
        
        EN_File["en/app.php"]
        AR_File["ar/app.php"]
        ES_File["es/app.php"]
        DE_File["de/app.php"]
        HI_File["hi_IN/app.php"]
        TR_File["tr/app.php"]

        LangDir --> EN_File
        LangDir --> AR_File
        LangDir --> ES_File
        LangDir --> DE_File
        LangDir --> HI_File
        LangDir --> TR_File

        EN_File --> CustKeys["'customers' => [...]"]
        EN_File --> CompKeys["'components' => [...]"]
        EN_File --> ProdKeys["'products' => [...]"]
        EN_File --> CheckKeys["'checkout' => [...]"]
    end

    EN -.-> EN_File
    AR -.-> AR_File
    ES -.-> ES_File
    DE -.-> DE_File
    HI -.-> HI_File
    TR -.-> TR_File

    style LangDir fill:#f9f9f9
```

**Sources:** 
- [packages/Webkul/Shop/src/Resources/lang/en/app.php:1-1839]()
- [packages/Webkul/Shop/src/Resources/lang/ar/app.php:1-1839]()
- [packages/Webkul/Shop/src/Resources/lang/hi_IN/app.php:1-1839]()

---

## Supported Languages

Bagisto shop frontend supports over 17 languages, including specialized regional locales like `pt_BR` and `zh_CN`.

| Locale Code | Language | Direction | File Path |
|-------------|----------|-----------|-----------|
| `en` | English | LTR | `lang/en/app.php` [packages/Webkul/Shop/src/Resources/lang/en/app.php:3]() |
| `ar` | Arabic | RTL | `lang/ar/app.php` [packages/Webkul/Shop/src/Resources/lang/ar/app.php:3]() |
| `hi_IN` | Hindi | LTR | `lang/hi_IN/app.php` [packages/Webkul/Shop/src/Resources/lang/hi_IN/app.php:3]() |
| `es` | Spanish | LTR | `lang/es/app.php` [packages/Webkul/Shop/src/Resources/lang/es/app.php:3]() |
| `de` | German | LTR | `lang/de/app.php` [packages/Webkul/Shop/src/Resources/lang/de/app.php:3]() |
| `ja` | Japanese | LTR | `lang/ja/app.php` [packages/Webkul/Shop/src/Resources/lang/ja/app.php:3]() |
| `pt_BR` | Portuguese (Brazil) | LTR | `lang/pt_BR/app.php` [packages/Webkul/Shop/src/Resources/lang/pt_BR/app.php:3]() |
| `tr` | Turkish | LTR | `lang/tr/app.php` [packages/Webkul/Shop/src/Resources/lang/tr/app.php:3]() |
| `fa` | Persian | RTL | `lang/fa/app.php` [packages/Webkul/Shop/src/Resources/lang/fa/app.php:3]() |
| `nl` | Dutch | LTR | `lang/nl/app.php` [packages/Webkul/Shop/src/Resources/lang/nl/app.php:3]() |
| `pl` | Polish | LTR | `lang/pl/app.php` [packages/Webkul/Shop/src/Resources/lang/pl/app.php:3]() |
| `it` | Italian | LTR | `lang/it/app.php` [packages/Webkul/Shop/src/Resources/lang/it/app.php:3]() |

**Sources:**
- [packages/Webkul/Shop/src/Resources/lang/en/app.php:1-3]()
- [packages/Webkul/Shop/src/Resources/lang/hi_IN/app.php:1-3]()
- [packages/Webkul/Shop/src/Resources/lang/pt_BR/app.php:1-3]()

---

## Translation Key Hierarchy

Shop translations are organized into primary namespaces: `customers`, `components`, `products`, and `checkout`.

### Key Entity Mapping
This diagram maps the logical UI components to their corresponding nested keys in the `app.php` translation files.

```mermaid
graph TD
    subgraph "UI Component Space"
        LoginForm["Login Form UI"]
        OrderHistory["Order History Table"]
        BookingSlot["Booking Slot Picker"]
        GDPRPanel["GDPR Privacy Panel"]
    end

    subgraph "Code Key Space"
        CustLogin["'customers.login-form'"]
        CustOrder["'customers.account.orders'"]
        ProdBooking["'products.view.type.booking'"]
        CustGDPR["'customers.account.gdpr'"]
    end

    LoginForm --> CustLogin
    OrderHistory --> CustOrder
    BookingSlot --> ProdBooking
    GDPRPanel --> CustGDPR

    CustLogin --> LoginKeys["- 'email'<br/>- 'password'<br/>- 'button-title'"]
    CustOrder --> OrderKeys["- 'order-id'<br/>- 'order-date'<br/>- 'subtotal'"]
    ProdBooking --> BookingKeys["- 'slots'<br/>- 'select-date'<br/>- 'rental'"]
    CustGDPR --> GDPRKeys["- 'index.title'<br/>- 'pdf.account-info'"]
```

**Sources:**
- [packages/Webkul/Shop/src/Resources/lang/en/app.php:31-47]() - Login form keys
- [packages/Webkul/Shop/src/Resources/lang/en/app.php:171-181]() - Order keys
- [packages/Webkul/Shop/src/Resources/lang/en/app.php:385-419]() - GDPR keys

---

## Customer Account Translations

The `customers` namespace contains all translations related to customer authentication and profile management.

### Authentication Flow
- **Login:** `shop::app.customers.login-form.invalid-credentials` → "Please check your credentials and try again." [packages/Webkul/Shop/src/Resources/lang/en/app.php:39]()
- **Signup:** `shop::app.customers.signup-form.success` → "Account created successfully." [packages/Webkul/Shop/src/Resources/lang/en/app.php:64]()
- **Forgot Password:** `shop::app.customers.forgot-password.reset-link-sent` → "We have e-mailed your reset password link." [packages/Webkul/Shop/src/Resources/lang/en/app.php:14]()

### Profile Management
The `customers.account.profile` namespace handles personal data editing.
- **Delete Account:** `shop::app.customers.account.profile.index.order-pending` → "Cannot delete customer account because some Order(s) are pending or processing state." [packages/Webkul/Shop/src/Resources/lang/en/app.php:90]()
- **Edit Profile:** `shop::app.customers.account.profile.edit.subscribe-to-newsletter` → "Subscribe to newsletter" [packages/Webkul/Shop/src/Resources/lang/en/app.php:112]()

**Sources:**
- [packages/Webkul/Shop/src/Resources/lang/en/app.php:5-18]()
- [packages/Webkul/Shop/src/Resources/lang/en/app.php:76-114]()

---

## Order Management Translations

Order management involves complex lifecycle strings across orders, invoices, shipments, and refunds.

| Feature | Key Example | English Translation |
|---------|-------------|---------------------|
| Order Status | `orders.status.options.pending` | "Pending" [packages/Webkul/Shop/src/Resources/lang/en/app.php:183]() |
| Item Status | `orders.view.information.item-status` | "Item Status" [packages/Webkul/Shop/src/Resources/lang/en/app.php:234]() |
| Invoice PDF | `orders.view.invoice-pdf.bill-to` | "Bill To" [packages/Webkul/Shop/src/Resources/lang/en/app.php:309]() |
| Tracking | `orders.view.shipments.tracking-number` | "Tracking Number" [packages/Webkul/Shop/src/Resources/lang/en/app.php:276]() |

**Sources:**
- [packages/Webkul/Shop/src/Resources/lang/en/app.php:182-194]()
- [packages/Webkul/Shop/src/Resources/lang/en/app.php:304-334]()

---

## Product Display and Booking Localization

Bagisto provides deep localization for specialized product types like Booking and Configurable products.

### Booking Product Keys
Booking translations are divided by booking type:
- **Appointment:** `products.view.type.booking.appointment.today-availability` [packages/Webkul/Shop/src/Resources/lang/en/app.php:731]()
- **Rental:** `products.view.type.booking.rental.daily-basis` [packages/Webkul/Shop/src/Resources/lang/en/app.php:742]()
- **Table:** `products.view.type.booking.table.book-a-table` [packages/Webkul/Shop/src/Resources/lang/en/app.php:763]()

### Product Review Keys
- **Rating:** `products.view.reviews.rating` [packages/Webkul/Shop/src/Resources/lang/en/app.php:806]()
- **Submit:** `products.view.reviews.submit` [packages/Webkul/Shop/src/Resources/lang/en/app.php:816]()

**Sources:**
- [packages/Webkul/Shop/src/Resources/lang/en/app.php:719-773]()
- [packages/Webkul/Shop/src/Resources/lang/en/app.php:798-818]()

---

## Component-Level Translations

UI components like the DataGrid, Modals, and the Cookie Consent banner have their own localization blocks.

### Cookie Consent
- **Accept:** `components.layouts.cookie.index.accept` [packages/Webkul/Shop/src/Resources/lang/en/app.php:557]()
- **Preferences:** `components.layouts.cookie.consent.your-cookie-consent-preferences` [packages/Webkul/Shop/src/Resources/lang/en/app.php:561]()

### DataGrid Toolbar
- **Search:** `components.datagrid.toolbar.search.title` [packages/Webkul/Shop/src/Resources/lang/en/app.php:596]()
- **Filters:** `components.datagrid.toolbar.filter.title` [packages/Webkul/Shop/src/Resources/lang/en/app.php:588]()

**Sources:**
- [packages/Webkul/Shop/src/Resources/lang/en/app.php:553-570]()
- [packages/Webkul/Shop/src/Resources/lang/en/app.php:573-620]()

---

## RTL and Multi-Locale Resolution

The system resolves locales based on the channel configuration. For RTL languages like Arabic or Persian, the shop automatically mirrors the layout when the corresponding locale is active.

```mermaid
sequenceDiagram
    participant C as Customer Browser
    participant K as Core Facade
    participant L as Laravel Translator
    participant F as lang/{locale}/app.php

    C->>K: Request Page (Locale: ar)
    K->>L: setLocale('ar')
    L->>F: Load Arabic Strings
    F-->>L: Return Array
    L-->>C: Rendered RTL Page
```

**Sources:**
- [packages/Webkul/Shop/src/Resources/lang/ar/app.php:1-1839]()
- [packages/Webkul/Shop/src/Resources/lang/fa/app.php:1-1839]()

---

# Page: Implementing Multi-Language Support

# Implementing Multi-Language Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Installer/src/Resources/lang/ar/app.php](packages/Webkul/Installer/src/Resources/lang/ar/app.php)
- [packages/Webkul/Installer/src/Resources/lang/bn/app.php](packages/Webkul/Installer/src/Resources/lang/bn/app.php)
- [packages/Webkul/Installer/src/Resources/lang/de/app.php](packages/Webkul/Installer/src/Resources/lang/de/app.php)
- [packages/Webkul/Installer/src/Resources/lang/fa/app.php](packages/Webkul/Installer/src/Resources/lang/fa/app.php)
- [packages/Webkul/Installer/src/Resources/lang/fr/app.php](packages/Webkul/Installer/src/Resources/lang/fr/app.php)
- [packages/Webkul/Installer/src/Resources/lang/he/app.php](packages/Webkul/Installer/src/Resources/lang/he/app.php)
- [packages/Webkul/Installer/src/Resources/lang/hi_IN/app.php](packages/Webkul/Installer/src/Resources/lang/hi_IN/app.php)
- [packages/Webkul/Installer/src/Resources/lang/it/app.php](packages/Webkul/Installer/src/Resources/lang/it/app.php)
- [packages/Webkul/Installer/src/Resources/lang/ja/app.php](packages/Webkul/Installer/src/Resources/lang/ja/app.php)
- [packages/Webkul/Installer/src/Resources/lang/nl/app.php](packages/Webkul/Installer/src/Resources/lang/nl/app.php)
- [packages/Webkul/Installer/src/Resources/lang/pl/app.php](packages/Webkul/Installer/src/Resources/lang/pl/app.php)
- [packages/Webkul/Installer/src/Resources/lang/pt_BR/app.php](packages/Webkul/Installer/src/Resources/lang/pt_BR/app.php)
- [packages/Webkul/Installer/src/Resources/lang/sin/app.php](packages/Webkul/Installer/src/Resources/lang/sin/app.php)
- [packages/Webkul/Installer/src/Resources/lang/uk/app.php](packages/Webkul/Installer/src/Resources/lang/uk/app.php)
- [packages/Webkul/Installer/src/Resources/lang/zh_CN/app.php](packages/Webkul/Installer/src/Resources/lang/zh_CN/app.php)

</details>



This document provides a technical guide for developers implementing multi-language functionality in Bagisto. It covers adding new locales, structuring translation files, using localization helpers in code, and managing translatable content. Bagisto supports 17+ languages out of the box, including RTL (Right-to-Left) support for Arabic, Persian, and Hebrew.

---

## Translation File Organization

Bagisto organizes translation files by package and locale, following Laravel's localization conventions. Each package maintains its own translation files in the `Resources/lang` directory.

### Natural Language to Code Entity Mapping

The following diagram bridges the gap between the conceptual language selection and the physical file structure in the codebase.

```mermaid
graph TB
    subgraph "Language Space (Natural Language)"
        EN["English (en)"]
        AR["Arabic (ar)"]
        BN["Bengali (bn)"]
        ZH["Chinese (zh_CN)"]
        DE["German (de)"]
        UK["Ukrainian (uk)"]
    end

    subgraph "Code Entity Space (Filesystem)"
        PKG_ADMIN["packages/Webkul/Admin/src/Resources/lang/"]
        PKG_SHOP["packages/Webkul/Shop/src/Resources/lang/"]
        PKG_INST["packages/Webkul/Installer/src/Resources/lang/"]
        
        FILE_EN["en/app.php"]
        FILE_AR["ar/app.php"]
        FILE_BN["bn/app.php"]
        FILE_ZH["zh_CN/app.php"]
        FILE_DE["de/app.php"]
        FILE_UK["uk/app.php"]
    end

    EN -.-> FILE_EN
    AR -.-> FILE_AR
    BN -.-> FILE_BN
    ZH -.-> FILE_ZH
    DE -.-> FILE_DE
    UK -.-> FILE_UK

    PKG_ADMIN --> FILE_EN
    PKG_SHOP --> FILE_EN
    PKG_INST --> FILE_BN
    PKG_INST --> FILE_AR
    PKG_INST --> FILE_ZH
```

**Sources:** [packages/Webkul/Installer/src/Resources/lang/bn/app.php:1-3]() | [packages/Webkul/Installer/src/Resources/lang/ar/app.php:1-3]() | [packages/Webkul/Installer/src/Resources/lang/zh_CN/app.php:1-3]()

---

## Translation File Structure

Translation files are PHP arrays with nested keys. The structure follows a hierarchical organization based on functional areas.

### Installer and Seeder Translations
A unique aspect of Bagisto's localization is the translation of initial database content (seeders). The `Webkul/Installer` package contains translations for default attributes, categories, and CMS pages that are populated during the installation process.

| Functional Area | Key Path in `app.php` | Example (English) | Example (Bengali) |
|-----------------|-----------------------|-------------------|-------------------|
| Attributes | `seeders.attribute.attributes` | 'color' => 'Color' | 'color' => 'রঙ' |
| Categories | `seeders.category.categories` | 'name' => 'Root' | 'name' => 'মূল' |
| CMS Pages | `seeders.cms.pages.about-us` | 'title' => 'About Us' | 'title' => 'আমাদের সম্পর্কে' |
| Currencies | `seeders.core.currencies` | 'USD' => 'US Dollar' | 'BDT' => 'বাংলাদেশী টাকা' |

**Sources:** [packages/Webkul/Installer/src/Resources/lang/bn/app.php:21-24](), [packages/Webkul/Installer/src/Resources/lang/bn/app.php:67-71](), [packages/Webkul/Installer/src/Resources/lang/bn/app.php:141-145]()

---

## Translation Resolution Flow

The system resolves strings through a layered process involving middleware and the Laravel Translator.

```mermaid
graph TD
    subgraph "Request Lifecycle"
        REQ["HTTP Request"]
        MID["Locale Middleware"]
        SET["app()->setLocale()"]
    end

    subgraph "Helper Functions"
        TRANS["trans('installer::app.seeders.attribute.attributes.color')"]
        UNDERSCORE["__('admin::app.dashboard.title')"]
        BLADE["@lang('shop::app.home.title')"]
    end

    subgraph "Resolution Logic"
        LT["Laravel Translator"]
        FB["Fallback (en)"]
    end

    REQ --> MID
    MID --> SET
    SET --> TRANS
    SET --> UNDERSCORE
    SET --> BLADE

    TRANS --> LT
    UNDERSCORE --> LT
    BLADE --> LT

    LT -- "Key Found" --> RESULT["Translated String"]
    LT -- "Key Missing" --> FB
    FB --> RESULT
```

**Sources:** [packages/Webkul/Installer/src/Resources/lang/bn/app.php:1-10]()

---

## Adding a New Language

### 1. Create Translation Files
Create a new directory in the target package's `Resources/lang` folder. For example, to add Dutch:
`packages/Webkul/Installer/src/Resources/lang/nl/app.php`.

### 2. Define Seeder Translations
When adding a language, ensure you include translations for core system entities like attributes and attribute groups. This ensures that when a store is installed in that language, the database contains localized metadata.

```php
// Example from Dutch (nl) implementation
return [
    'seeders' => [
        'attribute' => [
            'attribute-groups' => [
                'description' => 'Beschrijving',
                'price'       => 'Prijs',
            ],
            'attributes' => [
                'sku'   => 'SKU',
                'color' => 'Kleur',
            ],
        ],
    ],
];
```

**Sources:** [packages/Webkul/Installer/src/Resources/lang/nl/app.php:10-15](), [packages/Webkul/Installer/src/Resources/lang/nl/app.php:42-50]()

---

## Localization Helpers and Commands

### The `translations:checker` Command
Bagisto includes a utility to identify missing translation keys across different locales. This command compares a target locale file against the source (usually English) to ensure parity.

### Helper Functions Reference

| Function | Description | Context |
|----------|-------------|---------|
| `trans($key, $replace = [])` | Standard Laravel translation helper. | PHP Controllers/Services |
| `__($key, $replace = [])` | Shorthand for `trans()`. | Common usage in PHP/Blade |
| `@lang($key)` | Blade directive for translations. | Blade Templates |
| `trans_choice($key, $number)` | Handles pluralization based on a numeric value. | PHP/Blade |

**Sources:** [packages/Webkul/Installer/src/Resources/lang/en/app.php:1-100]() (Note: Reference to standard Laravel helpers used throughout Bagisto).

---

## RTL (Right-to-Left) Support

Bagisto provides deep integration for RTL languages. This is handled by setting the `direction` attribute in the `locales` database table and providing localized strings that respect RTL contexts.

### RTL Locale Mapping

```mermaid
graph LR
    subgraph "RTL Context"
        AR_CODE["ar (Arabic)"]
        FA_CODE["fa (Persian)"]
        HE_CODE["he (Hebrew)"]
    end

    subgraph "System Entities"
        LOCALE_MODEL["Webkul\Core\Models\Locale"]
        DIR_ATTR["direction: 'rtl'"]
    end

    AR_CODE --> LOCALE_MODEL
    FA_CODE --> LOCALE_MODEL
    HE_CODE --> LOCALE_MODEL
    LOCALE_MODEL --> DIR_ATTR
```

**Sources:** [packages/Webkul/Installer/src/Resources/lang/ar/app.php:1-10](), [packages/Webkul/Installer/src/Resources/lang/fa/app.php:1-10](), [packages/Webkul/Installer/src/Resources/lang/he/app.php:1-10]()

### Example: RTL Attribute Translations
In the `fa` (Persian) locale, attributes like 'color' or 'price' are translated to their Persian equivalents while maintaining the same key structure:

- `seeders.attribute.attributes.color` => `رنگ`
- `seeders.attribute.attributes.price` => `قیمت`

**Sources:** [packages/Webkul/Installer/src/Resources/lang/fa/app.php:24](), [packages/Webkul/Installer/src/Resources/lang/fa/app.php:37]()

---

## Summary of Core Locales
Bagisto includes localized strings for a wide array of languages in the `Webkul/Installer` package to support global deployment:

- **Arabic (ar):** [packages/Webkul/Installer/src/Resources/lang/ar/app.php:1-200]()
- **Bengali (bn):** [packages/Webkul/Installer/src/Resources/lang/bn/app.php:1-200]()
- **German (de):** [packages/Webkul/Installer/src/Resources/lang/de/app.php:1-200]()
- **Spanish (es):** [packages/Webkul/Installer/src/Resources/lang/es/app.php:1-200]()
- **French (fr):** [packages/Webkul/Installer/src/Resources/lang/fr/app.php:1-200]()
- **Hebrew (he):** [packages/Webkul/Installer/src/Resources/lang/he/app.php:1-200]()
- **Hindi (hi_IN):** [packages/Webkul/Installer/src/Resources/lang/hi_IN/app.php:1-200]()
- **Italian (it):** [packages/Webkul/Installer/src/Resources/lang/it/app.php:1-200]()
- **Japanese (ja):** [packages/Webkul/Installer/src/Resources/lang/ja/app.php:1-200]()
- **Dutch (nl):** [packages/Webkul/Installer/src/Resources/lang/nl/app.php:1-200]()
- **Polish (pl):** [packages/Webkul/Installer/src/Resources/lang/pl/app.php:1-200]()
- **Portuguese (pt_BR):** [packages/Webkul/Installer/src/Resources/lang/pt_BR/app.php:1-200]()
- **Russian (ru):** [packages/Webkul/Installer/src/Resources/lang/ru/app.php:1-200]()
- **Sinhala (sin):** [packages/Webkul/Installer/src/Resources/lang/sin/app.php:1-200]()
- **Turkish (tr):** [packages/Webkul/Installer/src/Resources/lang/tr/app.php:1-200]()
- **Ukrainian (uk):** [packages/Webkul/Installer/src/Resources/lang/uk/app.php:1-200]()
- **Chinese (zh_CN):** [packages/Webkul/Installer/src/Resources/lang/zh_CN/app.php:1-200]()

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/Resources/assets/css/app.css](packages/Webkul/Admin/src/Resources/assets/css/app.css)
- [packages/Webkul/Admin/src/Resources/assets/fonts/bagisto-admin.woff](packages/Webkul/Admin/src/Resources/assets/fonts/bagisto-admin.woff)
- [packages/Webkul/Admin/src/Resources/assets/js/app.js](packages/Webkul/Admin/src/Resources/assets/js/app.js)
- [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php](packages/Webkul/Shop/src/Http/Controllers/API/CartController.php)
- [packages/Webkul/Shop/src/Http/Controllers/API/CategoryController.php](packages/Webkul/Shop/src/Http/Controllers/API/CategoryController.php)
- [packages/Webkul/Shop/src/Http/Controllers/API/WishlistController.php](packages/Webkul/Shop/src/Http/Controllers/API/WishlistController.php)
- [packages/Webkul/Shop/src/Http/Resources/CartItemResource.php](packages/Webkul/Shop/src/Http/Resources/CartItemResource.php)
- [packages/Webkul/Shop/src/Http/Resources/CartResource.php](packages/Webkul/Shop/src/Http/Resources/CartResource.php)
- [packages/Webkul/Shop/src/Http/Resources/ProductResource.php](packages/Webkul/Shop/src/Http/Resources/ProductResource.php)
- [packages/Webkul/Shop/src/Http/Resources/WishlistResource.php](packages/Webkul/Shop/src/Http/Resources/WishlistResource.php)
- [packages/Webkul/Shop/src/Resources/assets/js/app.js](packages/Webkul/Shop/src/Resources/assets/js/app.js)
- [packages/Webkul/Shop/src/Resources/views/checkout/cart/index.blade.php](packages/Webkul/Shop/src/Resources/views/checkout/cart/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/checkout/cart/mini-cart.blade.php](packages/Webkul/Shop/src/Resources/views/checkout/cart/mini-cart.blade.php)
- [packages/Webkul/Shop/src/Resources/views/compare/index.blade.php](packages/Webkul/Shop/src/Resources/views/compare/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/layouts/header/desktop/bottom.blade.php](packages/Webkul/Shop/src/Resources/views/components/layouts/header/desktop/bottom.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/layouts/header/desktop/top.blade.php](packages/Webkul/Shop/src/Resources/views/components/layouts/header/desktop/top.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/layouts/header/mobile/index.blade.php](packages/Webkul/Shop/src/Resources/views/components/layouts/header/mobile/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/media/index.blade.php](packages/Webkul/Shop/src/Resources/views/components/media/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/products/card.blade.php](packages/Webkul/Shop/src/Resources/views/components/products/card.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/shimmer/products/gallery.blade.php](packages/Webkul/Shop/src/Resources/views/components/shimmer/products/gallery.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/forgot-password.blade.php](packages/Webkul/Shop/src/Resources/views/customers/forgot-password.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/reset-password.blade.php](packages/Webkul/Shop/src/Resources/views/customers/reset-password.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/sign-in.blade.php](packages/Webkul/Shop/src/Resources/views/customers/sign-in.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/sign-up.blade.php](packages/Webkul/Shop/src/Resources/views/customers/sign-up.blade.php)
- [packages/Webkul/Shop/src/Resources/views/products/view.blade.php](packages/Webkul/Shop/src/Resources/views/products/view.blade.php)
- [packages/Webkul/Shop/src/Resources/views/products/view/gallery.blade.php](packages/Webkul/Shop/src/Resources/views/products/view/gallery.blade.php)
- [packages/Webkul/Shop/src/Resources/views/products/view/reviews.blade.php](packages/Webkul/Shop/src/Resources/views/products/view/reviews.blade.php)
- [packages/Webkul/Shop/src/Routes/api.php](packages/Webkul/Shop/src/Routes/api.php)
- [public/themes/admin/default/build/manifest.json](public/themes/admin/default/build/manifest.json)
- [public/themes/shop/default/build/manifest.json](public/themes/shop/default/build/manifest.json)

</details>



This document covers the frontend architecture of Bagisto, including the build system, Vue.js applications, component structure, and integration patterns. For information about the Vue.js build configuration and asset compilation, see [Vue.js Build System](#4.1). For details about individual admin and shop components, see [Admin Panel Vue Components](#4.2) and [Shop Frontend Vue Components](#4.3).

## Overview

Bagisto implements a modern hybrid frontend architecture that combines Vue.js single-page application patterns with Laravel Blade server-side rendering. The system provides two distinct frontend applications: an administrative interface and a customer-facing shop, both built using Vue.js components within Blade templates.

### High-Level Frontend Structure

```mermaid
graph TB
    subgraph "Frontend Applications"
        AdminApp["Admin Application<br/>packages/Webkul/Admin"]
        ShopApp["Shop Application<br/>packages/Webkul/Shop"]
    end
    
    subgraph "Build System"
        ViteAdmin["Admin Vite Config<br/>packages/Webkul/Admin/vite.config.js"]
        ViteShop["Shop Vite Config<br/>packages/Webkul/Shop/vite.config.js"]
        AdminBundle["Admin Build<br/>public/themes/admin/default/build/"]
        ShopBundle["Shop Build<br/>public/themes/shop/default/build/"]
    end
    
    subgraph "Runtime Architecture"
        BladeTemplates["Blade Templates<br/>Server-Side Rendering"]
        VueComponents["Vue.js Components<br/>Client-Side Interactivity"]
        APIs["REST APIs<br/>Backend Communication"]
    end
    
    AdminApp --> ViteAdmin
    ShopApp --> ViteShop
    ViteAdmin --> AdminBundle
    ViteShop --> ShopBundle
    
    AdminBundle --> BladeTemplates
    ShopBundle --> BladeTemplates
    BladeTemplates --> VueComponents
    VueComponents --> APIs
```

**Sources**: [packages/Webkul/Admin/src/Resources/assets/js/app.js:1-117](), [packages/Webkul/Shop/src/Resources/assets/js/app.js:1-77](), [public/themes/shop/default/build/manifest.json:110-123]()

## Dual Application Architecture

The frontend consists of two separate Vue.js applications with distinct purposes and user interfaces:

| Application | Path | Purpose | Build Output |
|-------------|------|---------|--------------|
| Admin Panel | `packages/Webkul/Admin` | Administrative interface for store management | `public/themes/admin/default/build/` |
| Shop Frontend | `packages/Webkul/Shop` | Customer-facing e-commerce interface | `public/themes/shop/default/build/` |

### Technology Stack

Both applications share a common technology foundation:

- **Vue 3**: Core reactive framework for component-based UI, typically using the ESM bundler version [packages/Webkul/Admin/src/Resources/assets/js/app.js:9-9]().
- **Vite**: Modern build tool for fast development and optimized production builds.
- **VeeValidate**: Form validation library used for handling complex store and checkout forms.
- **Axios**: HTTP client for API communication.
- **Tailwind CSS**: Utility-first CSS framework for styling.

**Sources**: [packages/Webkul/Admin/src/Resources/assets/js/app.js:122-142](), [public/themes/shop/default/build/manifest.json:2-16]()

## Component Integration Pattern

Bagisto implements a hybrid architecture where Vue.js components are embedded within Laravel Blade templates, providing server-side rendering (SSR) for SEO while maintaining client-side interactivity.

### Component Runtime Flow

```mermaid
graph LR
    subgraph "Server-Side"
        LaravelRoutes["Laravel Routes<br/>web.php"]
        BladeController["Blade Controllers<br/>ProductController::view()"]
        BladeTemplate["Blade Template<br/>products/view.blade.php"]
    end
    
    subgraph "Client-Side (Vue Instance)"
        VueApp["Vue App Instance<br/>window.app"]
        VueComponent["Vue Component<br/>v-product-gallery"]
        ComponentScript["Component Script<br/>app.component()"]
    end
    
    subgraph "API Layer"
        APIRoutes["API Routes<br/>api.php"]
        APIController["API Controller<br/>CartController::store()"]
        JSONResource["JSON Resource<br/>CartResource"]
    end
    
    LaravelRoutes --> BladeController
    BladeController --> BladeTemplate
    BladeTemplate --> ComponentScript
    ComponentScript --> VueApp
    VueApp --> VueComponent
    VueComponent --> APIController
    APIController --> JSONResource
    JSONResource --> VueComponent
```

**Sources**: [packages/Webkul/Shop/src/Resources/views/products/view.blade.php:69-71](), [packages/Webkul/Shop/src/Resources/views/products/view/gallery.blade.php:27-143](), [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php:49-88]()

### Component Registration Pattern

Components are often registered directly in Blade files using `@pushOnce('scripts')` to define the template and logic, which then attaches to the global `window.app` instance.

```javascript
// Global Vue app instance in Admin
window.app = createApp({
    // ... global data and methods
});

// Component registration in a Blade file (example: Gallery)
app.component('v-product-gallery', {
    template: '#v-product-gallery-template',
    data() {
        return { activeIndex: 0, media: { images: [], videos: [] } };
    },
    methods: { change(media, index) { ... } }
});
```

**Sources**: [packages/Webkul/Admin/src/Resources/assets/js/app.js:14-117](), [packages/Webkul/Shop/src/Resources/views/products/view/gallery.blade.php:27-143]()

## Key Frontend Components

### Product and Catalog Components

| Component | Template ID | Purpose | File Location |
|-----------|-------------|---------|---------------|
| `v-product` | N/A (Direct) | Main product view wrapper | [products/view.blade.php:69-71]() |
| `v-product-gallery` | `#v-product-gallery-template` | Handles product images/videos and zooming | [products/view/gallery.blade.php:8-24]() |
| `v-product-card` | `#v-product-card-template` | Reusable product grid/list card | [components/products/card.blade.php:10-132]() |
| `v-product-reviews` | `#v-product-reviews-template` | Customer review submission and display | [products/view/reviews.blade.php:15-141]() |

### Checkout and Cart Components

| Component | Template ID | Purpose | File Location |
|-----------|-------------|---------|---------------|
| `v-cart` | `#v-cart-template` | Main shopping cart management interface | [checkout/cart/index.blade.php:95-165]() |
| `v-mini-cart` | `#v-mini-cart-template` | Header-based cart drawer with quick actions | [checkout/cart/mini-cart.blade.php:13-142]() |

**Sources**: [packages/Webkul/Shop/src/Resources/views/components/products/card.blade.php:1-132](), [packages/Webkul/Shop/src/Resources/views/checkout/cart/mini-cart.blade.php:1-142]()

## API Integration Architecture

Frontend components communicate with the Laravel backend through a standardized REST API layer.

### API Communication Flow

```mermaid
graph TB
    subgraph "Shop API Endpoints"
        CartAPI["Cart API<br/>shop.api.checkout.cart.*"]
        WishlistAPI["Wishlist API<br/>shop.api.customers.account.wishlist.*"]
        CategoryAPI["Category API<br/>shop.api.categories.*"]
    end
    
    subgraph "API Controllers"
        CartController["CartController<br/>index(), store(), update()"]
        WishlistController["WishlistController<br/>index(), store()"]
        CategoryController["CategoryController<br/>index()"]
    end
    
    subgraph "Data Transformers"
        CartResource["CartResource<br/>Formats Cart & Items"]
        ProductResource["ProductResource<br/>Formats Product Data"]
    end
    
    CartAPI --> CartController
    WishlistAPI --> WishlistController
    CategoryAPI --> CategoryController
    
    CartController --> CartResource
    WishlistController --> ProductResource
    CategoryController --> ProductResource
```

**Sources**: [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php:31-44](), [packages/Webkul/Shop/src/Http/Resources/CartResource.php:1-14](), [packages/Webkul/Shop/src/Routes/api.php:15-122]()

### API Integration Pattern
Components use `this.$axios` (provided by a Vue plugin) to interact with controllers. Controllers return `JsonResource` objects which format the Eloquent models into a structured JSON response consumed by the Vue frontend.

**Sources**: [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php:74-77](), [packages/Webkul/Admin/src/Resources/assets/js/app.js:123-123]()

## Build System and Asset Pipeline

Bagisto uses Vite for asset compilation, generating a manifest that Laravel uses to resolve versioned file paths.

### Build Artifacts

| Application | Entry Points | Manifest File |
|-------------|--------------|---------------|
| Admin | `app.js`, `app.css` | [public/themes/admin/default/build/manifest.json:1-213]() |
| Shop | `app.js`, `app.css` | [public/themes/shop/default/build/manifest.json:1-124]() |

The manifest maps source files to their compiled, hashed counterparts (e.g., `src/Resources/assets/js/app.js` to `assets/app-DqehSggR.js`) [public/themes/shop/default/build/manifest.json:110-123]().

## Plugin and Event Architecture

Both Admin and Shop applications utilize a central event bus (`$emitter`) and global plugins to manage cross-component communication and shared functionality.

- **Event Bus**: Used for flash notifications and updating the mini-cart after actions like "Add to Cart" [packages/Webkul/Admin/src/Resources/assets/js/app.js:108-111]().
- **Global Plugins**: Includes `Axios` for networking, `VeeValidate` for forms, and UI components like `Draggable` or `VueCal` [packages/Webkul/Admin/src/Resources/assets/js/app.js:122-132]().
- **Form Handling**: The Admin application includes a global `onInvalidSubmit` handler that automatically scrolls to the first validation error, including support for TinyMCE editors [packages/Webkul/Admin/src/Resources/assets/js/app.js:22-115]().

**Sources**: [packages/Webkul/Admin/src/Resources/assets/js/app.js:122-142](), [packages/Webkul/Admin/src/Resources/assets/js/app.js:22-115]()

---

# Page: Vue.js Build System

# Vue.js Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/Resources/assets/css/app.css](packages/Webkul/Admin/src/Resources/assets/css/app.css)
- [packages/Webkul/Admin/src/Resources/assets/fonts/bagisto-admin.woff](packages/Webkul/Admin/src/Resources/assets/fonts/bagisto-admin.woff)
- [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php](packages/Webkul/Shop/src/Http/Controllers/API/CartController.php)
- [packages/Webkul/Shop/src/Http/Controllers/API/CategoryController.php](packages/Webkul/Shop/src/Http/Controllers/API/CategoryController.php)
- [packages/Webkul/Shop/src/Http/Controllers/API/WishlistController.php](packages/Webkul/Shop/src/Http/Controllers/API/WishlistController.php)
- [packages/Webkul/Shop/src/Http/Resources/CartItemResource.php](packages/Webkul/Shop/src/Http/Resources/CartItemResource.php)
- [packages/Webkul/Shop/src/Http/Resources/CartResource.php](packages/Webkul/Shop/src/Http/Resources/CartResource.php)
- [packages/Webkul/Shop/src/Http/Resources/ProductResource.php](packages/Webkul/Shop/src/Http/Resources/ProductResource.php)
- [packages/Webkul/Shop/src/Http/Resources/WishlistResource.php](packages/Webkul/Shop/src/Http/Resources/WishlistResource.php)
- [packages/Webkul/Shop/src/Resources/assets/css/app.css](packages/Webkul/Shop/src/Resources/assets/css/app.css)
- [packages/Webkul/Shop/src/Resources/views/checkout/cart/index.blade.php](packages/Webkul/Shop/src/Resources/views/checkout/cart/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/checkout/cart/mini-cart.blade.php](packages/Webkul/Shop/src/Resources/views/checkout/cart/mini-cart.blade.php)
- [packages/Webkul/Shop/src/Resources/views/compare/index.blade.php](packages/Webkul/Shop/src/Resources/views/compare/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/dropdown/menu/item.blade.php](packages/Webkul/Shop/src/Resources/views/components/dropdown/menu/item.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/layouts/header/desktop/bottom.blade.php](packages/Webkul/Shop/src/Resources/views/components/layouts/header/desktop/bottom.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/layouts/header/desktop/top.blade.php](packages/Webkul/Shop/src/Resources/views/components/layouts/header/desktop/top.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/layouts/header/mobile/index.blade.php](packages/Webkul/Shop/src/Resources/views/components/layouts/header/mobile/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/media/index.blade.php](packages/Webkul/Shop/src/Resources/views/components/media/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/products/card.blade.php](packages/Webkul/Shop/src/Resources/views/components/products/card.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/shimmer/products/gallery.blade.php](packages/Webkul/Shop/src/Resources/views/components/shimmer/products/gallery.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/forgot-password.blade.php](packages/Webkul/Shop/src/Resources/views/customers/forgot-password.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/reset-password.blade.php](packages/Webkul/Shop/src/Resources/views/customers/reset-password.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/sign-in.blade.php](packages/Webkul/Shop/src/Resources/views/customers/sign-in.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/sign-up.blade.php](packages/Webkul/Shop/src/Resources/views/customers/sign-up.blade.php)
- [packages/Webkul/Shop/src/Resources/views/products/view.blade.php](packages/Webkul/Shop/src/Resources/views/products/view.blade.php)
- [packages/Webkul/Shop/src/Resources/views/products/view/gallery.blade.php](packages/Webkul/Shop/src/Resources/views/products/view/gallery.blade.php)
- [packages/Webkul/Shop/src/Resources/views/products/view/reviews.blade.php](packages/Webkul/Shop/src/Resources/views/products/view/reviews.blade.php)
- [packages/Webkul/Shop/src/Routes/api.php](packages/Webkul/Shop/src/Routes/api.php)
- [packages/Webkul/Shop/vite.config.js](packages/Webkul/Shop/vite.config.js)
- [public/themes/admin/default/build/manifest.json](public/themes/admin/default/build/manifest.json)
- [public/themes/shop/default/build/manifest.json](public/themes/shop/default/build/manifest.json)

</details>



This document covers the Vite-based build system used by Bagisto for compiling and bundling JavaScript and CSS assets for both the admin panel and shop frontend. The build system handles Vue.js component compilation, asset optimization, and development server configuration for the multi-package architecture.

For information about the actual Vue.js components and UI patterns, see [Admin Panel Vue Components](#4.2) and [Shop Frontend Vue Components](#4.3).

## Build Architecture Overview

Bagisto uses Vite as the primary build tool with separate build configurations for each package. The system supports both development and production builds with hot module replacement (HMR) for efficient development workflows.

### Build System Structure

```mermaid
graph TB
    subgraph "Admin Package"
        AdminVite["Webkul/Admin/vite.config.js"]
        AdminApp["Webkul/Admin/src/Resources/assets/js/app.js"]
        AdminAssets["Webkul/Admin/src/Resources/assets/css/app.css"]
        AdminPackage["Webkul/Admin/package.json"]
    end
    
    subgraph "Shop Package" 
        ShopVite["Webkul/Shop/vite.config.js"]
        ShopApp["Webkul/Shop/src/Resources/assets/js/app.js"]
        ShopAssets["Webkul/Shop/src/Resources/assets/css/app.css"]
        ShopPackage["Webkul/Shop/package.json"]
    end
    
    subgraph "Build Output"
        AdminBuild["public/admin/build/"]
        ShopBuild["public/themes/shop/default/build/"]
        ManifestAdmin["manifest.json (Admin)"]
        ManifestShop["manifest.json (Shop)"]
    end
    
    subgraph "Core Dependencies"
        Vue3["Vue 3 (^3.5.13)"]
        ViteCore["Vite (^5.4.12)"]
        LaravelVite["laravel-vite-plugin (^1.0)"]
    end
    
    AdminVite --> AdminBuild
    ShopVite --> ShopBuild
    AdminApp --> AdminBuild
    ShopApp --> ShopBuild
    AdminAssets --> AdminBuild
    ShopAssets --> ShopBuild
    
    Vue3 --> AdminApp
    Vue3 --> ShopApp
    ViteCore --> AdminVite
    ViteCore --> ShopVite
    LaravelVite --> AdminVite
    LaravelVite --> ShopVite
    
    AdminBuild --> ManifestAdmin
    ShopBuild --> ManifestShop
```

**Sources:** [packages/Webkul/Shop/vite.config.js:1-60](), [packages/Webkul/Shop/package.json:1-31](), [public/themes/admin/default/build/manifest.json:1-20](), [public/themes/shop/default/build/manifest.json:1-20]()

## Asset Pipeline Configuration

The build system uses a sophisticated asset pipeline that handles multiple asset types and implements build optimization strategies.

### Vite Configuration Structure

| Configuration | Admin | Shop | Purpose |
|---------------|-------|------|---------|
| Build directory | `admin/build/` | `themes/shop/default/build/` | Output location |
| Entry points | `app.css`, `app.js` | `app.css`, `app.js` | Main asset files |
| Hot file | `admin-default-vite.hot` | `shop-default-vite.hot` | HMR configuration |
| Manual chunks | Not configured | Vue, veeValidate, vendor | Code splitting |

The shop package implements advanced code splitting through manual chunks configuration to improve caching:

```javascript
manualChunks: {
    vue: ["vue"],
    veeValidate: ["vee-validate", "@vee-validate/rules", "@vee-validate/i18n"],
    vendor: ["axios", "mitt"]
}
```

**Sources:** [packages/Webkul/Shop/vite.config.js:16-24](), [public/themes/shop/default/build/manifest.json:2-16]()

### Manifest and Versioning

Vite generates a `manifest.json` file in each build directory. This file maps original source paths to their versioned (hashed) filenames, enabling long-term browser caching.

For example, in the shop theme:
- `src/Resources/assets/js/app.js` might map to `assets/app-DqehSggR.js`.
- `src/Resources/assets/css/app.css` might map to `assets/app-0BbA3gL2.css`.

**Sources:** [public/themes/shop/default/build/manifest.json:17-21](), [public/themes/shop/default/build/manifest.json:110-114]()

## Vue Application Bootstrap

### Application Entry Points

Both applications bootstrap by creating a Vue instance and registering global components, plugins, and directives.

```mermaid
graph LR
    AppJS["app.js"] --> CreateApp["createApp()"]
    CreateApp --> GlobalPlugins["app.use(plugin)"]
    CreateApp --> WindowApp["window.app = app"]
    
    subgraph "Shared Plugins"
        Axios["Axios (HTTP)"]
        VeeValidate["VeeValidate (Forms)"]
        Emitter["Mitt (Event Bus)"]
    end
    
    subgraph "Shop Components"
        VProduct["v-product"]
        VMiniCart["v-mini-cart"]
        VProductCard["v-product-card"]
    end
    
    GlobalPlugins --> SharedPlugins
    WindowApp --> ShopComponents
```

**Sources:** [packages/Webkul/Shop/src/Resources/assets/js/app.js:14-50](), [packages/Webkul/Shop/src/Resources/views/products/view.blade.php:69](), [packages/Webkul/Shop/src/Resources/views/checkout/cart/mini-cart.blade.php:2]()

### Hybrid Component Architecture

Bagisto uses a "Hybrid" approach where Blade templates contain Vue component tags (`v-product-gallery`, `v-cart`). These components often use `inline-template` style patterns via `text/x-template` scripts defined in Blade files.

- **v-product-gallery**: Handles product images and zoom. [packages/Webkul/Shop/src/Resources/views/products/view/gallery.blade.php:1-144]()
- **v-cart**: Manages the shopping cart lifecycle. [packages/Webkul/Shop/src/Resources/views/checkout/cart/index.blade.php:72-165]()
- **v-mini-cart**: Handles the header drawer cart. [packages/Webkul/Shop/src/Resources/views/checkout/cart/mini-cart.blade.php:2-142]()

## Development Dependencies

### Package Management Structure

| Dependency Category | Packages | Purpose |
|---------------------|----------|---------|
| **Core Build** | `vite`, `@vitejs/plugin-vue`, `laravel-vite-plugin` | Bundling and Laravel integration |
| **CSS** | `tailwindcss`, `postcss`, `autoprefixer` | Utility-first styling |
| **Vue Ecosystem** | `vue`, `vee-validate`, `vue-flatpickr-component` | Framework and UI logic |
| **Utilities** | `axios`, `mitt`, `lodash` | HTTP and event handling |

**Sources:** [packages/Webkul/Shop/package.json:8-30](), [packages/Webkul/Shop/vite.config.js:3-6]()

## Production Build Optimization

### Build Performance Settings

The shop package configuration emphasizes performance:

| Setting | Value | Purpose |
|---------|-------|---------|
| `emptyOutDir` | `true` | Clears previous builds to prevent asset accumulation. |
| `minify` | `"esbuild"` | High-speed minification for production. |
| `chunkSizeWarningLimit` | `2000` | Adjusts warning threshold for large bundles. |
| `rollupOptions` | `manualChunks` | Splits code into smaller, cacheable files. |

**Sources:** [packages/Webkul/Shop/vite.config.js:12-33]()

### Asset Globbing

Vite's `import.meta.glob` is used to ensure images and fonts are processed and hashed:

```javascript
import.meta.glob(["../images/**", "../fonts/**"]);
```

**Sources:** [packages/Webkul/Shop/src/Resources/assets/js/app.js:4]()

## Integration with Laravel

### Laravel Vite Plugin Configuration

The `laravel-vite-plugin` bridges the gap between the package-based directory structure and Laravel's public directory.

```javascript
laravel({
    hotFile: "../../../public/shop-default-vite.hot",
    publicDirectory: "../../../public",
    buildDirectory: "themes/shop/default/build",
    input: [
        "src/Resources/assets/css/app.css",
        "src/Resources/assets/js/app.js",
    ],
    refresh: true,
})
```

This setup allows the use of the `@vite` Blade directive to load assets correctly during both development (via HMR) and production (via the manifest).

**Sources:** [packages/Webkul/Shop/vite.config.js:38-48]()

---

# Page: Admin Panel Vue Components

# Admin Panel Vue Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/ai.php](config/ai.php)
- [packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php](packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php)
- [packages/Webkul/Admin/src/Http/Requests/MagicAI/ContentGenerationRequest.php](packages/Webkul/Admin/src/Http/Requests/MagicAI/ContentGenerationRequest.php)
- [packages/Webkul/Admin/src/Http/Requests/MagicAI/ImageGenerationRequest.php](packages/Webkul/Admin/src/Http/Requests/MagicAI/ImageGenerationRequest.php)
- [packages/Webkul/Admin/src/Resources/assets/js/app.js](packages/Webkul/Admin/src/Resources/assets/js/app.js)
- [packages/Webkul/Admin/src/Resources/views/catalog/products/edit/controls.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/products/edit/controls.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/drawer/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/drawer/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/dropdown/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/dropdown/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/example.blade.php](packages/Webkul/Admin/src/Resources/views/components/example.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/form/control-group/control.blade.php](packages/Webkul/Admin/src/Resources/views/components/form/control-group/control.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/media/images.blade.php](packages/Webkul/Admin/src/Resources/views/components/media/images.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/modal/confirm.blade.php](packages/Webkul/Admin/src/Resources/views/components/modal/confirm.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/modal/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/modal/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/shimmer/image/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/shimmer/image/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/shimmer/tabs/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/shimmer/tabs/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/shimmer/tinymce/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/shimmer/tinymce/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/tabs/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/tabs/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/tabs/item.blade.php](packages/Webkul/Admin/src/Resources/views/components/tabs/item.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/tinymce/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/tinymce/index.blade.php)
- [packages/Webkul/MagicAI/src/MagicAI.php](packages/Webkul/MagicAI/src/MagicAI.php)
- [packages/Webkul/MagicAI/src/Providers/MagicAIServiceProvider.php](packages/Webkul/MagicAI/src/Providers/MagicAIServiceProvider.php)
- [packages/Webkul/Shop/src/Http/Controllers/API/ReviewController.php](packages/Webkul/Shop/src/Http/Controllers/API/ReviewController.php)
- [packages/Webkul/Shop/src/Resources/assets/js/app.js](packages/Webkul/Shop/src/Resources/assets/js/app.js)
- [packages/Webkul/Shop/src/Resources/views/components/drawer/index.blade.php](packages/Webkul/Shop/src/Resources/views/components/drawer/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/form/control-group/control.blade.php](packages/Webkul/Shop/src/Resources/views/components/form/control-group/control.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/modal/index.blade.php](packages/Webkul/Shop/src/Resources/views/components/modal/index.blade.php)

</details>



This document covers the Vue.js components, plugins, directives, and component lifecycle patterns specific to Bagisto's admin panel. The admin panel uses Vue 3 with a composition-based architecture where components are embedded within Blade templates to enhance interactivity while maintaining server-side rendering capabilities.

For information about the shop frontend Vue components, see page 4.3. For build system configuration details, see page 4.1. For API integration patterns used by these components, see page 4.4.

## Vue Application Bootstrap

The admin panel initializes a global Vue application instance that all components register with. The root application is created in [packages/Webkul/Admin/src/Resources/assets/js/app.js:14-117]() and provides core functionality to all child components.

**Admin Vue Application Initialization**
```mermaid
graph TB
    AppJS["app.js"]
    RootApp["window.app = createApp()"]
    
    subgraph "Global Plugins"
        AdminPlugin["Admin Plugin"]
        AxiosPlugin["Axios Plugin"]
        CreateElementPlugin["CreateElement Plugin"]
        EmitterPlugin["Emitter Plugin"]
        FlatpickrPlugin["Flatpickr Plugin"]
        VeeValidatePlugin["VeeValidate Plugin"]
        DraggablePlugin["Draggable Plugin"]
        VueCalPlugin["VueCal Plugin"]
    end
    
    subgraph "Global Directives"
        SlugifyDirective["v-slugify"]
        SlugifyTargetDirective["v-slugify-target"]
        DebounceDirective["v-debounce"]
        CodeDirective["v-code"]
    end
    
    subgraph "Component Registration"
        VueCalComp["vue-cal"]
        BladeEmbedded["Blade-Embedded Components"]
    end
    
    AppJS --> RootApp
    RootApp --> AdminPlugin
    RootApp --> AxiosPlugin
    RootApp --> CreateElementPlugin
    RootApp --> EmitterPlugin
    RootApp --> FlatpickrPlugin
    RootApp --> VeeValidatePlugin
    RootApp --> DraggablePlugin
    RootApp --> VueCalPlugin
    
    RootApp --> SlugifyDirective
    RootApp --> SlugifyTargetDirective
    RootApp --> DebounceDirective
    RootApp --> CodeDirective
    
    RootApp --> VueCalComp
    RootApp --> BladeEmbedded
```

The root application provides core methods accessible to all components:
- `onSubmit()`: Default form submission handler [packages/Webkul/Admin/src/Resources/assets/js/app.js:20-20]().
- `onInvalidSubmit()`: Handles validation errors, performs smooth scrolling to the first error field, and handles TinyMCE focus [packages/Webkul/Admin/src/Resources/assets/js/app.js:22-115]().

Sources: [packages/Webkul/Admin/src/Resources/assets/js/app.js:1-157]()

## Global Plugins and Directives

Admin components have access to several globally registered plugins and directives that provide common functionality.

### Plugins
| Plugin | Purpose | File Reference |
|--------|---------|---------------|
| `Admin` | Admin-specific utilities | [packages/Webkul/Admin/src/Resources/assets/js/app.js:122-122]() |
| `Axios` | HTTP client for API requests | [packages/Webkul/Admin/src/Resources/assets/js/app.js:123-123]() |
| `Emitter` | Event bus for component communication | [packages/Webkul/Admin/src/Resources/assets/js/app.js:125-125]() |
| `VeeValidate` | Form validation framework | [packages/Webkul/Admin/src/Resources/assets/js/app.js:127-127]() |
| `Draggable` | Drag-and-drop functionality | [packages/Webkul/Admin/src/Resources/assets/js/app.js:128-128]() |
| `VueCal` | Calendar component for scheduling | [packages/Webkul/Admin/src/Resources/assets/js/app.js:129-132]() |

### Directives
- `v-slugify`: Automatically formats input values into URL-friendly slugs [packages/Webkul/Admin/src/Resources/assets/js/app.js:147-152]().
- `v-slugify-target`: Links a source field (e.g., Name) to a target slug field [packages/Webkul/Admin/src/Resources/assets/js/app.js:148-153]().
- `v-debounce`: Delays execution of event handlers to reduce rapid API calls [packages/Webkul/Admin/src/Resources/assets/js/app.js:149-154]().

Sources: [packages/Webkul/Admin/src/Resources/assets/js/app.js:120-155]()

## VeeValidate Error Navigation

The admin panel implements a sophisticated error navigation system within the `onInvalidSubmit` method. When a form fails validation, the system:
1. Identifies the first error key from the `errors` object [packages/Webkul/Admin/src/Resources/assets/js/app.js:24-29]().
2. Searches for the corresponding DOM element, handling array names (e.g., `categories[]`) and nested fields [packages/Webkul/Admin/src/Resources/assets/js/app.js:34-47]().
3. If the target is a hidden TinyMCE editor, it identifies the editor container [packages/Webkul/Admin/src/Resources/assets/js/app.js:51-65]().
4. Performs a `smooth` scroll to bring the element into the center of the viewport [packages/Webkul/Admin/src/Resources/assets/js/app.js:77-81]().
5. Automatically focuses the input or the TinyMCE editor instance [packages/Webkul/Admin/src/Resources/assets/js/app.js:84-95]().

Sources: [packages/Webkul/Admin/src/Resources/assets/js/app.js:22-115]()

## TinyMCE and MagicAI Integration

The admin panel integrates TinyMCE for rich text editing, enhanced by Bagisto's MagicAI for automated content generation.

**AI Content Generation Flow**
```mermaid
sequenceDiagram
    participant User as Admin User
    participant Vue as v-tinymce Component
    participant Controller as MagicAIController
    participant SDK as MagicAI Facade (Laravel AI)
    
    User->>Vue: Click "Magic AI" Button
    Vue->>User: Show MagicAI Modal
    User->>Vue: Enter Prompt & Select Model
    Vue->>Controller: POST /magic-ai/content (prompt, model)
    Controller->>SDK: generateContent($prompt, $model)
    SDK->>Controller: Generated Text
    Controller->>Vue: JSON Response {content: "..."}
    User->>Vue: Click "Apply"
    Vue->>Vue: Inject content into TinyMCE Editor
```

- **TinyMCE Wrapper**: The `<x-admin::tinymce>` Blade component renders the `v-tinymce` Vue component [packages/Webkul/Admin/src/Resources/views/components/tinymce/index.blade.php:11-11]().
- **AI Modal**: Includes a prompt textarea and model selection based on enabled providers [packages/Webkul/Admin/src/Resources/views/components/tinymce/index.blade.php:34-84]().
- **Dark Mode Support**: TinyMCE skins and content CSS dynamically switch between `oxide` and `oxide-dark` based on the document's class list [packages/Webkul/Admin/src/Resources/views/components/tinymce/index.blade.php:152-154]().

Sources: [packages/Webkul/Admin/src/Resources/views/components/tinymce/index.blade.php:1-163](), [packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php:15-27]()

## Media and Image Management

The `v-media-images` component handles product and category imagery, supporting drag-and-drop reordering via the `draggable` plugin and AI image generation.

- **AI Image Generation**: Users can generate images via a modal that communicates with `MagicAIController@image` [packages/Webkul/Admin/src/Resources/views/components/media/images.blade.php:43-60]().
- **Draggable Integration**: Uploaded images are wrapped in a `<draggable>` component to allow manual sorting of the `images` array [packages/Webkul/Admin/src/Resources/views/components/media/images.blade.php:94-112]().
- **File Handling**: Supports standard file inputs for local uploads with validation error highlighting [packages/Webkul/Admin/src/Resources/views/components/media/images.blade.php:63-90]().

Sources: [packages/Webkul/Admin/src/Resources/views/components/media/images.blade.php:1-155](), [packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php:32-45]()

## Navigation and Layout Components

### Modals and Drawers
The admin panel uses standardized components for overlays.
- **v-modal**: A centered overlay component with header, content, and footer slots. It manages body scroll locking when active [packages/Webkul/Admin/src/Resources/views/components/modal/index.blade.php:51-151]().
- **v-drawer**: A slide-out panel that can appear from any side (top, bottom, left, right). It calculates scrollbar width to prevent layout shifting during transition [packages/Webkul/Admin/src/Resources/views/components/drawer/index.blade.php:54-201]().

### Form Controls
The `<x-admin::form.control-group.control>` component acts as a factory for various input types, including:
- **Price**: Automatically appends the base currency symbol [packages/Webkul/Admin/src/Resources/views/components/form/control-group/control.blade.php:28-57]().
- **Date/Datetime**: Integrates with the `flatpickr` plugin via `<x-admin::flat-picker>` [packages/Webkul/Admin/src/Resources/views/components/form/control-group/control.blade.php:119-150]().
- **Textarea**: Optionally initializes TinyMCE if the `tinymce` prop is present [packages/Webkul/Admin/src/Resources/views/components/form/control-group/control.blade.php:107-114]().

Sources: [packages/Webkul/Admin/src/Resources/views/components/modal/index.blade.php:1-152](), [packages/Webkul/Admin/src/Resources/views/components/drawer/index.blade.php:1-203](), [packages/Webkul/Admin/src/Resources/views/components/form/control-group/control.blade.php:1-150]()

---

# Page: Shop Frontend Vue Components

# Shop Frontend Vue Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/Resources/assets/js/app.js](packages/Webkul/Admin/src/Resources/assets/js/app.js)
- [packages/Webkul/Shop/src/Http/Resources/CategoryResource.php](packages/Webkul/Shop/src/Http/Resources/CategoryResource.php)
- [packages/Webkul/Shop/src/Resources/assets/js/app.js](packages/Webkul/Shop/src/Resources/assets/js/app.js)
- [packages/Webkul/Shop/src/Resources/views/categories/filters.blade.php](packages/Webkul/Shop/src/Resources/views/categories/filters.blade.php)
- [packages/Webkul/Shop/src/Resources/views/categories/toolbar.blade.php](packages/Webkul/Shop/src/Resources/views/categories/toolbar.blade.php)
- [packages/Webkul/Shop/src/Resources/views/categories/view.blade.php](packages/Webkul/Shop/src/Resources/views/categories/view.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/accordion/index.blade.php](packages/Webkul/Shop/src/Resources/views/components/accordion/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/carousel/index.blade.php](packages/Webkul/Shop/src/Resources/views/components/carousel/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/categories/carousel.blade.php](packages/Webkul/Shop/src/Resources/views/components/categories/carousel.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/products/carousel.blade.php](packages/Webkul/Shop/src/Resources/views/components/products/carousel.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/shimmer/categories/carousel.blade.php](packages/Webkul/Shop/src/Resources/views/components/shimmer/categories/carousel.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/shimmer/categories/filters.blade.php](packages/Webkul/Shop/src/Resources/views/components/shimmer/categories/filters.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/shimmer/categories/view.blade.php](packages/Webkul/Shop/src/Resources/views/components/shimmer/categories/view.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/shimmer/checkout/onepage/address.blade.php](packages/Webkul/Shop/src/Resources/views/components/shimmer/checkout/onepage/address.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/shimmer/checkout/onepage/cart-summary.blade.php](packages/Webkul/Shop/src/Resources/views/components/shimmer/checkout/onepage/cart-summary.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/shimmer/checkout/onepage/payment-method.blade.php](packages/Webkul/Shop/src/Resources/views/components/shimmer/checkout/onepage/payment-method.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/shimmer/checkout/onepage/shipping-method.blade.php](packages/Webkul/Shop/src/Resources/views/components/shimmer/checkout/onepage/shipping-method.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/shimmer/products/cards/grid.blade.php](packages/Webkul/Shop/src/Resources/views/components/shimmer/products/cards/grid.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/shimmer/products/cards/list.blade.php](packages/Webkul/Shop/src/Resources/views/components/shimmer/products/cards/list.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/shimmer/products/carousel.blade.php](packages/Webkul/Shop/src/Resources/views/components/shimmer/products/carousel.blade.php)
- [packages/Webkul/Shop/src/Resources/views/products/view/gallery/desktop.blade.php](packages/Webkul/Shop/src/Resources/views/products/view/gallery/desktop.blade.php)
- [packages/Webkul/Shop/src/Resources/views/products/view/gallery/mobile.blade.php](packages/Webkul/Shop/src/Resources/views/products/view/gallery/mobile.blade.php)

</details>



## Purpose and Scope

This document describes the Vue.js components used in Bagisto's shop (customer-facing) frontend. It covers component architecture, data flow patterns, API integration, and interactive features like lazy loading, carousels, and product interactions. The shop frontend utilizes a Blade-Vue hybrid architecture where interactive elements are enhanced by Vue 3 components while maintaining SEO-friendly Blade layouts.

---

## Build System Architecture

The shop frontend is built using Vue 3 (esm-bundler) and Vite. The main application entry point registers global plugins and directives required for the storefront.

### Main Application Bootstrap

The application is initialized in [packages/Webkul/Shop/src/Resources/assets/js/app.js:14-141]() as a global `window.app` instance.

```javascript
window.app = createApp({
    mounted() {
        this.lazyImages();
    },

    methods: {
        onInvalidSubmit({ values, errors, results }) {
            // Smooth scroll to first validation error
            // [packages/Webkul/Shop/src/Resources/assets/js/app.js:26-117]
        },

        lazyImages() {
            // IntersectionObserver implementation for images with .lazy class
            // [packages/Webkul/Shop/src/Resources/assets/js/app.js:119-139]
        },
    },
});
```

Registered plugins in [packages/Webkul/Shop/src/Resources/assets/js/app.js:146-158]():
- **Axios**: Configured HTTP client for API communication.
- **Emitter**: A mitt-based event bus for inter-component communication.
- **Shop**: Custom shop-specific helpers and utilities.
- **VeeValidate**: Form validation framework.
- **Flatpickr**: Date and time picker integration.

### Image Lazy Loading

Bagisto uses a native `IntersectionObserver` implementation to handle image lazy loading for performance optimization.

```mermaid
graph TD
    Img["img.lazy[data-src]"]
    Obs["IntersectionObserver"]
    View["Viewport"]
    
    Img --> Obs
    View -->|Intersecting| Obs
    Obs -->|Trigger| Load["Set src = dataset.src"]
    Load --> Clean["Remove .lazy class"]
    Clean --> Unobs["unobserve(target)"]
```

**Sources:** [packages/Webkul/Shop/src/Resources/assets/js/app.js:119-139]()

---

## Category and Product Navigation

The category view is a primary interactive area using several Vue components to manage filtering, sorting, and product display modes.

### v-category Component

The wrapper component for category pages handles the overall state of product listings, including loading states and filter applications.

**Template Structure:** [packages/Webkul/Shop/src/Resources/views/categories/view.blade.php:57-123]()

| Component | Role | File |
|-----------|------|------|
| `v-filters` | Handles attribute and price filtering | [packages/Webkul/Shop/src/Resources/views/categories/filters.blade.php:6-12]() |
| `v-toolbar` | Manages sorting, pagination limits, and display modes | [packages/Webkul/Shop/src/Resources/views/categories/toolbar.blade.php:3-3]() |
| `x-shop::products.card` | Renders individual product items in grid or list mode | [packages/Webkul/Shop/src/Resources/views/categories/view.blade.php:95-98]() |

### Filtering System (v-filters)

Filters are dynamically generated based on available attributes for the current category.

```mermaid
graph TB
    VFilters["v-filters"]
    VFilterItem["v-filter-item"]
    VPriceFilter["v-price-filter"]
    
    VFilters -->|v-for| VFilterItem
    VFilterItem -->|type == price| VPriceFilter
    VFilterItem -->|type != price| Checkbox["Searchable Checkbox List"]
    
    VFilterItem -->|values-applied| VFilters
    VFilters -->|filter-applied| Category["v-category::setFilters()"]
```

**Sources:** [packages/Webkul/Shop/src/Resources/views/categories/filters.blade.php:108-152]()

---

## Carousel Components

Bagisto provides specialized carousel components for banners, products, and categories.

### v-carousel (Main Banner)

The main home page carousel supports touch gestures, dragging, and responsive image sets (srcset).

- **Implementation**: [packages/Webkul/Shop/src/Resources/views/components/carousel/index.blade.php:96-155]()
- **Features**: 
    - RTL support via `document.dir` [packages/Webkul/Shop/src/Resources/views/components/carousel/index.blade.php:151-155]().
    - Auto-play with 4-second intervals [packages/Webkul/Shop/src/Resources/views/components/carousel/index.blade.php:131-142]().
    - Swipe/Drag handling using `mousedown`, `touchstart`, and `mousemove` events.

### v-products-carousel & v-categories-carousel

These components fetch data asynchronously from a provided `src` URL and render items in a scrollable container.

| Feature | Products Carousel | Categories Carousel |
|---------|-------------------|---------------------|
| **Data Fetching** | `this.$axios.get(this.src)` | `this.$axios.get(this.src)` |
| **Navigation** | Stylish arrows (Left/Right) | Stylish arrows (Left/Right) |
| **Responsive** | Hides arrows on mobile | Hides arrows on mobile |
| **Template ID** | `v-products-carousel-template` | `v-categories-carousel-template` |

**Sources:** [packages/Webkul/Shop/src/Resources/views/components/products/carousel.blade.php:87-156](), [packages/Webkul/Shop/src/Resources/views/components/categories/carousel.blade.php:93-143]()

---

## Visual Feedback: Shimmer Placeholders

To improve perceived performance, Bagisto uses "Shimmer" components as placeholders while Vue components load data from the API.

| Shimmer Component | Purpose | File |
|-------------------|---------|------|
| `x-shop::shimmer.categories.view` | Skeleton for the entire category page | [packages/Webkul/Shop/src/Resources/views/components/shimmer/categories/view.blade.php:1-29]() |
| `x-shop::shimmer.products.cards.list` | Skeleton for list-view product cards | [packages/Webkul/Shop/src/Resources/views/components/shimmer/products/cards/list.blade.php:1-28]() |
| `x-shop::shimmer.categories.filters` | Skeleton for the sidebar filter panel | [packages/Webkul/Shop/src/Resources/views/components/shimmer/categories/filters.blade.php:1-98]() |

**Sources:** [packages/Webkul/Shop/src/Resources/views/categories/view.blade.php:59-59](), [packages/Webkul/Shop/src/Resources/views/components/shimmer/products/carousel.blade.php:21-24]()

---

## Form Interaction and Validation

The `onInvalidSubmit` method in `app.js` provides a consistent user experience when form validation fails.

1. **Error Detection**: Extracts error keys from the VeeValidate `errors` object [packages/Webkul/Shop/src/Resources/assets/js/app.js:28-31]().
2. **Element Resolution**: 
    - Searches for elements by `name` [packages/Webkul/Shop/src/Resources/assets/js/app.js:38]().
    - Handles array fields (e.g., `name[]`) [packages/Webkul/Shop/src/Resources/assets/js/app.js:45]().
    - Supports TinyMCE textareas by locating the editor container [packages/Webkul/Shop/src/Resources/assets/js/app.js:58-67]().
3. **Smooth Scroll**: Uses `scrollIntoView` with `behavior: "smooth"` to bring the error into the center of the viewport [packages/Webkul/Shop/src/Resources/assets/js/app.js:80-83]().
4. **Focus Management**: Automatically focuses the input or TinyMCE editor [packages/Webkul/Shop/src/Resources/assets/js/app.js:86-97]().
5. **Fallback**: If no specific element is found, it emits an `add-flash` event to show errors in a notification [packages/Webkul/Shop/src/Resources/assets/js/app.js:100-113]().

**Sources:** [packages/Webkul/Shop/src/Resources/assets/js/app.js:26-117]()

---

## Component Communication and API

The shop frontend relies on a standardized communication pattern between components.

```mermaid
sequenceDiagram
    participant UI as Vue Component (v-toolbar)
    participant Emitter as $emitter (mitt)
    participant Parent as Parent Component (v-category)
    participant Axios as $axios (Plugin)
    participant API as Shop API (/api/products)

    UI->>Emitter: emit('filter-applied', eventData)
    Emitter->>Parent: on('filter-applied')
    Parent->>Parent: updateFilters(eventData)
    Parent->>Axios: get(category_url + params)
    Axios->>API: GET Request
    API-->>Axios: JSON Product Data
    Axios-->>Parent: Update products array
```

**Sources:** [packages/Webkul/Shop/src/Resources/views/categories/toolbar.blade.php:3-3](), [packages/Webkul/Shop/src/Resources/views/categories/filters.blade.php:7-8]()

---

# Page: API Integration and Event Bus

# API Integration and Event Bus

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/auth.php](config/auth.php)
- [packages/Webkul/Admin/src/Http/Controllers/Customers/AddressController.php](packages/Webkul/Admin/src/Http/Controllers/Customers/AddressController.php)
- [packages/Webkul/Admin/src/Http/Requests/AddressRequest.php](packages/Webkul/Admin/src/Http/Requests/AddressRequest.php)
- [packages/Webkul/Admin/src/Http/Requests/CartAddressRequest.php](packages/Webkul/Admin/src/Http/Requests/CartAddressRequest.php)
- [packages/Webkul/Admin/src/Resources/assets/css/app.css](packages/Webkul/Admin/src/Resources/assets/css/app.css)
- [packages/Webkul/Admin/src/Resources/assets/fonts/bagisto-admin.woff](packages/Webkul/Admin/src/Resources/assets/fonts/bagisto-admin.woff)
- [packages/Webkul/Admin/src/Resources/views/customers/customers/index/create.blade.php](packages/Webkul/Admin/src/Resources/views/customers/customers/index/create.blade.php)
- [packages/Webkul/Admin/src/Resources/views/customers/customers/view/address/create.blade.php](packages/Webkul/Admin/src/Resources/views/customers/customers/view/address/create.blade.php)
- [packages/Webkul/Admin/src/Resources/views/customers/customers/view/address/edit.blade.php](packages/Webkul/Admin/src/Resources/views/customers/customers/view/address/edit.blade.php)
- [packages/Webkul/Admin/src/Resources/views/customers/customers/view/edit.blade.php](packages/Webkul/Admin/src/Resources/views/customers/customers/view/edit.blade.php)
- [packages/Webkul/Checkout/src/Listeners/CustomerEventsHandler.php](packages/Webkul/Checkout/src/Listeners/CustomerEventsHandler.php)
- [packages/Webkul/Checkout/src/Providers/EventServiceProvider.php](packages/Webkul/Checkout/src/Providers/EventServiceProvider.php)
- [packages/Webkul/Core/src/Database/Migrations/2024_03_07_193421_rename_address1_column_in_addresses_table.php](packages/Webkul/Core/src/Database/Migrations/2024_03_07_193421_rename_address1_column_in_addresses_table.php)
- [packages/Webkul/Customer/src/Models/Customer.php](packages/Webkul/Customer/src/Models/Customer.php)
- [packages/Webkul/Customer/src/Repositories/CustomerAddressRepository.php](packages/Webkul/Customer/src/Repositories/CustomerAddressRepository.php)
- [packages/Webkul/Customer/src/Rules/VatIdRule.php](packages/Webkul/Customer/src/Rules/VatIdRule.php)
- [packages/Webkul/Customer/src/Rules/VatValidator.php](packages/Webkul/Customer/src/Rules/VatValidator.php)
- [packages/Webkul/Shop/src/Http/Controllers/API/AddressController.php](packages/Webkul/Shop/src/Http/Controllers/API/AddressController.php)
- [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php](packages/Webkul/Shop/src/Http/Controllers/API/CartController.php)
- [packages/Webkul/Shop/src/Http/Controllers/API/CategoryController.php](packages/Webkul/Shop/src/Http/Controllers/API/CategoryController.php)
- [packages/Webkul/Shop/src/Http/Controllers/API/CompareController.php](packages/Webkul/Shop/src/Http/Controllers/API/CompareController.php)
- [packages/Webkul/Shop/src/Http/Controllers/API/WishlistController.php](packages/Webkul/Shop/src/Http/Controllers/API/WishlistController.php)
- [packages/Webkul/Shop/src/Http/Controllers/Customer/Account/AddressController.php](packages/Webkul/Shop/src/Http/Controllers/Customer/Account/AddressController.php)
- [packages/Webkul/Shop/src/Http/Requests/CartAddressRequest.php](packages/Webkul/Shop/src/Http/Requests/CartAddressRequest.php)
- [packages/Webkul/Shop/src/Http/Requests/Customer/AddressRequest.php](packages/Webkul/Shop/src/Http/Requests/Customer/AddressRequest.php)
- [packages/Webkul/Shop/src/Http/Resources/AddressResource.php](packages/Webkul/Shop/src/Http/Resources/AddressResource.php)
- [packages/Webkul/Shop/src/Http/Resources/CartItemResource.php](packages/Webkul/Shop/src/Http/Resources/CartItemResource.php)
- [packages/Webkul/Shop/src/Http/Resources/CartResource.php](packages/Webkul/Shop/src/Http/Resources/CartResource.php)
- [packages/Webkul/Shop/src/Http/Resources/ProductResource.php](packages/Webkul/Shop/src/Http/Resources/ProductResource.php)
- [packages/Webkul/Shop/src/Http/Resources/WishlistResource.php](packages/Webkul/Shop/src/Http/Resources/WishlistResource.php)
- [packages/Webkul/Shop/src/Resources/views/checkout/cart/index.blade.php](packages/Webkul/Shop/src/Resources/views/checkout/cart/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/checkout/cart/mini-cart.blade.php](packages/Webkul/Shop/src/Resources/views/checkout/cart/mini-cart.blade.php)
- [packages/Webkul/Shop/src/Resources/views/compare/index.blade.php](packages/Webkul/Shop/src/Resources/views/compare/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/layouts/header/desktop/bottom.blade.php](packages/Webkul/Shop/src/Resources/views/components/layouts/header/desktop/bottom.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/layouts/header/desktop/top.blade.php](packages/Webkul/Shop/src/Resources/views/components/layouts/header/desktop/top.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/layouts/header/mobile/index.blade.php](packages/Webkul/Shop/src/Resources/views/components/layouts/header/mobile/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/media/index.blade.php](packages/Webkul/Shop/src/Resources/views/components/media/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/products/card.blade.php](packages/Webkul/Shop/src/Resources/views/components/products/card.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/shimmer/products/gallery.blade.php](packages/Webkul/Shop/src/Resources/views/components/shimmer/products/gallery.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/forgot-password.blade.php](packages/Webkul/Shop/src/Resources/views/customers/forgot-password.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/reset-password.blade.php](packages/Webkul/Shop/src/Resources/views/customers/reset-password.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/sign-in.blade.php](packages/Webkul/Shop/src/Resources/views/customers/sign-in.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/sign-up.blade.php](packages/Webkul/Shop/src/Resources/views/customers/sign-up.blade.php)
- [packages/Webkul/Shop/src/Resources/views/products/view.blade.php](packages/Webkul/Shop/src/Resources/views/products/view.blade.php)
- [packages/Webkul/Shop/src/Resources/views/products/view/gallery.blade.php](packages/Webkul/Shop/src/Resources/views/products/view/gallery.blade.php)
- [packages/Webkul/Shop/src/Resources/views/products/view/reviews.blade.php](packages/Webkul/Shop/src/Resources/views/products/view/reviews.blade.php)
- [packages/Webkul/Shop/src/Routes/api.php](packages/Webkul/Shop/src/Routes/api.php)
- [packages/Webkul/User/src/Models/Admin.php](packages/Webkul/User/src/Models/Admin.php)
- [public/themes/admin/default/build/manifest.json](public/themes/admin/default/build/manifest.json)
- [public/themes/shop/default/build/manifest.json](public/themes/shop/default/build/manifest.json)

</details>



## Purpose and Scope

This document describes Bagisto's REST API architecture and the event-driven communication pattern used in Vue.js components. It covers API route definitions, controller implementations, JSON resource transformations, and the `$emitter` event bus pattern that enables loose coupling between frontend components.

For information about Vue.js component structure and lifecycle, see [Shop Frontend Vue Components](4.3). For details on the build system and asset compilation, see [Vue.js Build System](4.1).

---

## API Architecture Overview

Bagisto implements a RESTful API layer that serves Vue.js components in the shop frontend. The architecture follows Laravel conventions with dedicated API routes, controllers extending `APIController`, and `JsonResource` classes for standardized output.

### API Request Flow

```mermaid
graph TB
    subgraph "Frontend Space"
        VueComponent["Vue Component<br/>(v-product, v-cart, etc.)"]
        Axios["Axios HTTP Client<br/>$axios.get/post/put/delete"]
    end

    subgraph "Backend Space"
        APIRoute["API Route<br/>packages/Webkul/Shop/src/Routes/api.php"]
        APIController["API Controller<br/>Webkul\Shop\Http\Controllers\API\CartController"]
        Facade["Facade Layer<br/>Webkul\Checkout\Facades\Cart"]
        Repository["Repository Layer<br/>Webkul\Product\Repositories\ProductRepository"]
        JsonResource["JsonResource<br/>Webkul\Shop\Http\Resources\CartResource"]
        Response["JSON Response<br/>{data, message}"]
    end
    
    VueComponent -->|"HTTP Request"| Axios
    Axios -->|"Route Match"| APIRoute
    APIRoute -->|"Controller Method"| APIController
    APIController -->|"Business Logic"| Facade
    Facade -->|"Data Access"| Repository
    Repository -->|"Eloquent Models"| APIController
    APIController -->|"Transform"| JsonResource
    JsonResource -->|"Return"| Response
    Response -->|"Promise Resolution"| VueComponent
```

**Diagram: API Request Flow from Vue Component to JSON Response**

Sources: [packages/Webkul/Shop/src/Routes/api.php:1-123](), [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php:1-17]()

---

## API Routes

All API routes are prefixed with `/api` and defined in the shop package's API routes file.

### Route Structure

```mermaid
graph TB
    APIPrefix["/api prefix"]
    
    Core["/core<br/>countries, states"]
    Categories["/categories<br/>index, tree, attributes"]
    Products["/products<br/>index, related, up-sell"]
    Reviews["/product/{id}/reviews<br/>index, store"]
    Compare["/compare-items<br/>CRUD operations"]
    Cart["/checkout/cart<br/>CRUD, coupons"]
    Onepage["/checkout/onepage<br/>checkout steps"]
    Customer["/customer<br/>login, addresses, wishlist"]
    
    APIPrefix --> Core
    APIPrefix --> Categories
    APIPrefix --> Products
    APIPrefix --> Reviews
    APIPrefix --> Compare
    APIPrefix --> Cart
    APIPrefix --> Onepage
    APIPrefix --> Customer
    
    Cart --> CartIndex["GET '' → CartController@index"]
    Cart --> CartStore["POST '' → CartController@store"]
    Cart --> CartUpdate["PUT '' → CartController@update"]
    Cart --> CartDestroy["DELETE '' → CartController@destroy"]
    Cart --> CartCoupon["POST 'coupon' → CartController@storeCoupon"]
    Cart --> CartEstimate["POST 'estimate-shipping-methods'"]
```

**Diagram: API Route Hierarchy**

| Route Group | Method | Endpoint | Controller Method | Purpose |
|-------------|--------|----------|-------------------|---------|
| **Cart** | GET | `/api/checkout/cart` | `CartController@index` | Get cart contents |
| | POST | `/api/checkout/cart` | `CartController@store` | Add item to cart |
| | PUT | `/api/checkout/cart` | `CartController@update` | Update cart items |
| | DELETE | `/api/checkout/cart` | `CartController@destroy` | Remove cart item |
| **Wishlist** | GET | `/api/customer/wishlist` | `WishlistController@index` | Get wishlist items |
| | POST | `/api/customer/wishlist` | `WishlistController@store` | Add/remove wishlist item |
| **Compare** | GET | `/api/compare-items` | `CompareController@index` | Get compare items |
| | POST | `/api/compare-items` | `CompareController@store` | Add compare item |
| | DELETE | `/api/compare-items` | `CompareController@destroy` | Remove compare item |
| **Products** | GET | `/api/products` | `ProductController@index` | Product listings |
| **Categories** | GET | `/api/categories` | `CategoryController@index` | Category list |

Sources: [packages/Webkul/Shop/src/Routes/api.php:15-122]()

---

## API Controllers

All API controllers extend `APIController` and return `JsonResource` instances for consistent response formatting.

### CartController Implementation

The `CartController` handles shopping cart operations including add, update, remove, and coupon management.

**Key Methods:**

- **`index()`**: Returns current cart state after calling `Cart::collectTotals()` [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php:31-44]().
- **`store()`**: Validates `product_id`, checks status, calls `Cart::addProduct()`, and handles the `is_buy_now` redirect logic [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php:49-88]().
- **`update()`**: Updates item quantities via `Cart::updateItems()` [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php:148-164]().
- **`destroy()`**: Removes a specific item from the cart using `Cart::removeItem()` [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php:93-107]().
- **`destroySelected()`**: Mass removal of items from the cart [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php:112-124]().
- **`storeCoupon()`**: Validates and applies a coupon code via `CartRuleCouponRepository` [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php:212-245]().
- **`estimateShippingMethods()`**: Estimates rates by temporarily setting addresses on the cart model [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php:169-207]().

Sources: [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php:16-291]()

### WishlistController Implementation

Manages customer wishlist operations with toggle behavior.

- **`index()`**: Fetches wishlist items for the authenticated customer [packages/Webkul/Shop/src/Http/Controllers/API/WishlistController.php:28-40]().
- **`store()`**: Adds a product to the wishlist; if it already exists, it is removed (toggle) [packages/Webkul/Shop/src/Http/Controllers/API/WishlistController.php:45-87]().

Sources: [packages/Webkul/Shop/src/Http/Controllers/API/WishlistController.php:14-210]()

---

## API Resources (JSON Transformation)

API Resources transform Eloquent models into consistent JSON structures using Laravel's `JsonResource` pattern.

### CartResource and CartItemResource

`CartResource` provides a comprehensive view of the cart, including totals and nested items.

- **`CartResource`**: Includes `items_count`, `items_qty`, `grand_total`, and formatted price strings [packages/Webkul/Shop/src/Http/Resources/CartResource.php:10-54]().
- **`CartItemResource`**: Transforms individual cart items, including `base_image`, `product_url_key`, and `formatted_price` [packages/Webkul/Shop/src/Http/Resources/CartItemResource.php:11-69]().

### ProductResource

Standardizes product data for listings and cards.

| Field | Type | Description |
|-------|------|-------------|
| `id`, `sku`, `name` | Basic | Product identifiers [packages/Webkul/Shop/src/Http/Resources/ProductResource.php:20-22]() |
| `base_image` | Object | Small, medium, large URLs [packages/Webkul/Shop/src/Http/Resources/ProductResource.php:33]() |
| `is_wishlist` | Boolean | Current user's wishlist status [packages/Webkul/Shop/src/Http/Resources/ProductResource.php:38]() |
| `price_html` | String | Rendered HTML for price display [packages/Webkul/Shop/src/Http/Resources/ProductResource.php:42]() |

Sources: [packages/Webkul/Shop/src/Http/Resources/ProductResource.php:8-61]()

---

## Event Bus Pattern

Bagisto uses a global event emitter (`$emitter`) to allow communication between decoupled Vue components.

### Event Bus Architecture

```mermaid
graph TB
    subgraph "Event Bus ($emitter)"
        Emitter["mitt Instance"]
    end

    subgraph "Emitters"
        VProduct["v-product<br/>Webkul\Shop\Resources\views\products\view.blade.php"]
        VProductCard["v-product-card<br/>Webkul\Shop\Resources\views\components\products\card.blade.php"]
    end

    subgraph "Listeners"
        VMiniCart["v-mini-cart<br/>Webkul\Shop\Resources\views\checkout\cart\mini-cart.blade.php"]
        VFlash["v-flash-notifications"]
    end
    
    VProduct -->|"emit('update-mini-cart', cart)"| Emitter
    VProductCard -->|"emit('add-flash', message)"| Emitter
    
    Emitter -->|"on('update-mini-cart')"| VMiniCart
    Emitter -->|"on('add-flash')"| VFlash
```

**Diagram: Event Bus Communication Pattern**

### Key Event Implementations

- **`update-mini-cart`**: Emitted when a product is added to the cart to refresh the drawer UI [packages/Webkul/Shop/src/Resources/views/products/view.blade.php:1210-1212](). Listened to by `v-mini-cart` to update its internal `cart` state [packages/Webkul/Shop/src/Resources/views/checkout/cart/mini-cart.blade.php:405-407]().
- **`add-flash`**: Used to trigger the flash notification system.
    - Emitted after successful cart addition [packages/Webkul/Shop/src/Resources/views/products/view.blade.php:1214-1217]().
    - Emitted during wishlist operations [packages/Webkul/Shop/src/Resources/views/components/products/card.blade.php:364-367]().
- **`open-confirm-modal`**: Emitted to trigger a global confirmation dialog before sensitive actions like removing cart items [packages/Webkul/Shop/src/Resources/views/checkout/cart/index.blade.php:546-548]().

Sources: [packages/Webkul/Shop/src/Resources/views/checkout/cart/mini-cart.blade.php:400-410](), [packages/Webkul/Shop/src/Resources/views/products/view.blade.php:1200-1225]()

---

## Frontend API Integration Patterns

### Axios Request Pattern

Vue components use `$axios` for asynchronous backend communication.

- **FormData Usage**: For operations involving file uploads (like product reviews or customizable products), `FormData` is used [packages/Webkul/Shop/src/Resources/views/products/view/reviews.blade.php:211-215]().
- **Headers**: Multipart requests explicitly set the `Content-Type` [packages/Webkul/Shop/src/Resources/views/products/view.blade.php:1207-1209]().

### Handling Guest vs Authenticated Users

The frontend frequently checks authentication status before making API calls. For example, in `v-product-card`, `addToWishlist` redirects to the login page if the user is a guest [packages/Webkul/Shop/src/Resources/views/components/products/card.blade.php:357-371]().

### Example: Cart Removal Flow

1. User clicks remove.
2. Component emits `open-confirm-modal` [packages/Webkul/Shop/src/Resources/views/checkout/cart/index.blade.php:546]().
3. On agreement, an Axios `DELETE` request is sent to `shop.api.checkout.cart.destroy` [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php:93]().
4. On success, the local `cart` data is updated and a flash message is emitted [packages/Webkul/Shop/src/Resources/views/checkout/cart/index.blade.php:555-558]().

Sources: [packages/Webkul/Shop/src/Resources/views/checkout/cart/index.blade.php:540-565](), [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php:93-107]()

---

# Page: Product System

# Product System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [UPGRADE.md](UPGRADE.md)
- [packages/Webkul/Admin/src/Resources/views/catalog/products/edit.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/products/edit.blade.php)
- [packages/Webkul/Admin/src/Resources/views/sales/orders/create/types/simple.blade.php](packages/Webkul/Admin/src/Resources/views/sales/orders/create/types/simple.blade.php)
- [packages/Webkul/Admin/src/Resources/views/sales/orders/create/types/virtual.blade.php](packages/Webkul/Admin/src/Resources/views/sales/orders/create/types/virtual.blade.php)
- [packages/Webkul/Core/src/Core.php](packages/Webkul/Core/src/Core.php)
- [packages/Webkul/Product/src/Helpers/BundleOption.php](packages/Webkul/Product/src/Helpers/BundleOption.php)
- [packages/Webkul/Product/src/Helpers/ConfigurableOption.php](packages/Webkul/Product/src/Helpers/ConfigurableOption.php)
- [packages/Webkul/Product/src/Helpers/ProductType.php](packages/Webkul/Product/src/Helpers/ProductType.php)
- [packages/Webkul/Product/src/Helpers/Review.php](packages/Webkul/Product/src/Helpers/Review.php)
- [packages/Webkul/Product/src/Models/Product.php](packages/Webkul/Product/src/Models/Product.php)
- [packages/Webkul/Product/src/Models/ProductFlat.php](packages/Webkul/Product/src/Models/ProductFlat.php)
- [packages/Webkul/Product/src/Type/AbstractType.php](packages/Webkul/Product/src/Type/AbstractType.php)
- [packages/Webkul/Product/src/Type/Bundle.php](packages/Webkul/Product/src/Type/Bundle.php)
- [packages/Webkul/Product/src/Type/Configurable.php](packages/Webkul/Product/src/Type/Configurable.php)
- [packages/Webkul/Product/src/Type/Downloadable.php](packages/Webkul/Product/src/Type/Downloadable.php)
- [packages/Webkul/Product/src/Type/Grouped.php](packages/Webkul/Product/src/Type/Grouped.php)
- [packages/Webkul/Product/src/Type/Simple.php](packages/Webkul/Product/src/Type/Simple.php)
- [packages/Webkul/Product/src/Type/Virtual.php](packages/Webkul/Product/src/Type/Virtual.php)
- [packages/Webkul/RMA/src/Resources/manifest.php](packages/Webkul/RMA/src/Resources/manifest.php)

</details>



This document covers Bagisto's comprehensive product management system, including product types, repository patterns, search functionality, administrative interfaces, and indexing mechanisms. The product system handles multiple product types (simple, configurable, bundle, grouped, downloadable, virtual, and booking) with support for both database and Elasticsearch-based search engines.

For details on specific components, see the following child pages:
- [Product Types and Polymorphism](#5.1) — Technical implementation of the various product types.
- [Product Repository and Search](#5.2) — Data access layer and search engine logic.
- [Elasticsearch Integration](#5.3) — Indexing and synchronization with Elasticsearch.
- [Catalog Management Forms](#5.4) — Admin interface and form rendering.
- [Attributes and Attribute Families](#5.5) — The EAV (Entity-Attribute-Value) system.

## Product Type Architecture

The product system is built around a flexible type-based architecture where all product types inherit from `AbstractType` [packages/Webkul/Product/src/Type/AbstractType.php:32](). Each product type implements specific behaviors for pricing, inventory management, cart preparation, and validation by overriding methods in the base class.

### Product Type Hierarchy

```mermaid
graph TB
    AbstractType["AbstractType<br/>Webkul\Product\Type\AbstractType"]
    
    AbstractType --> Simple["Simple<br/>Webkul\Product\Type\Simple"]
    AbstractType --> Configurable["Configurable<br/>Webkul\Product\Type\Configurable"]
    AbstractType --> Bundle["Bundle<br/>Webkul\Product\Type\Bundle"]
    AbstractType --> Grouped["Grouped<br/>Webkul\Product\Type\Grouped"]
    AbstractType --> Downloadable["Downloadable<br/>Webkul\Product\Type\Downloadable"]
    AbstractType --> Virtual["Virtual<br/>Webkul\Product\Type\Virtual"]
    
    Simple --> ConfigVariants["Product Variants<br/>Child products (parent_id)"]
    
    subgraph "Core Properties [AbstractType.php]"
        direction TB
        Stockable["isStockable"]
        Composite["isComposite"] 
        ShowQty["showQuantityBox"]
        HasVariants["hasVariants"]
    end
    
    subgraph "Business Logic [TypeInstance]"
        direction TB
        Pricing["getFinalPrice()"]
        Inventory["haveSufficientQuantity()"]
        CartPrep["prepareForCart()"]
        Validation["getTypeValidationRules()"]
    end
```

### Key Product Type Characteristics

| Product Type | Stockable | Composite | Has Variants | Show Quantity |
|--------------|-----------|-----------|--------------|---------------|
| Simple | ✓ | ✗ | ✗ | ✓ |
| Configurable | ✓ | ✓ | ✓ | ✓ |
| Bundle | ✗ | ✓ | ✗ | ✓ |
| Grouped | ✗ | ✓ | ✗ | ✗ |
| Downloadable | ✗ | ✗ | ✗ | ✗ |
| Virtual | ✗ | ✗ | ✗ | ✓ |

**Sources:** [packages/Webkul/Product/src/Type/AbstractType.php:42-95](), [packages/Webkul/Product/src/Type/Simple.php:25-32](), [packages/Webkul/Product/src/Type/Configurable.php:21-91](), [packages/Webkul/Product/src/Type/Bundle.php:23-63](), [packages/Webkul/Product/src/Type/Grouped.php:17-43](), [packages/Webkul/Product/src/Type/Downloadable.php:21-45]()

## Product Repository and Search Engine

The `ProductRepository` serves as the central data access layer. It supports a layered navigation system and can utilize different search engines (Database or Elasticsearch) to retrieve product collections [packages/Webkul/Product/src/Models/Product.php:25-26]().

### Search Engine Architecture

```mermaid
graph TB
    ProductRepository["ProductRepository<br/>Webkul\Product\Repositories\ProductRepository"]
    
    subgraph "Search Engines"
        DatabaseSearch["searchFromDatabase()<br/>MySQL Fulltext / Flat Table"]
        ElasticSearch["searchFromElastic()<br/>Elasticsearch Integration"]
    end
    
    subgraph "Data Sources"
        ProductTable["products table"]
        ProductFlat["product_flat table"]
        PriceIndices["product_price_indices"]
        InventoryIndices["product_inventory_indices"]
        ESIndex["Elasticsearch Index<br/>Per channel/locale"]
    end
    
    ProductRepository --> DatabaseSearch
    ProductRepository --> ElasticSearch
    
    DatabaseSearch --> ProductFlat
    DatabaseSearch --> PriceIndices
    
    ElasticSearch --> ESIndex
```

For details, see [Product Repository and Search](#5.2) and [Elasticsearch Integration](#5.3).

## Catalog Management Forms

The admin interface provides comprehensive catalog management through Blade/Vue hybrid forms. The product edit page dynamically renders attribute groups based on the assigned `AttributeFamily` [packages/Webkul/Admin/src/Resources/views/catalog/products/edit.blade.php:146-160]().

### Admin Form Architecture

```mermaid
graph TB
    subgraph "Blade Templates"
        ProductEdit["catalog/products/edit.blade.php"]
        CategoryEdit["catalog/categories/edit.blade.php"]
    end
    
    subgraph "Vue Components"
        VProduct["v-product-form"]
        VMedia["x-admin::media.images"]
    end
    
    subgraph "Logic Controllers"
        ProductController["ProductController<br/>Webkul\Admin\Http\Controllers\Catalog\ProductController"]
    end
    
    ProductEdit --> VProduct
    VProduct --> VMedia
    ProductEdit --> ProductController
```

### Multi-Channel and Locale Support
The product system is deeply integrated with the multi-channel architecture. Products can be enabled/disabled per channel and translated per locale [packages/Webkul/Admin/src/Resources/views/catalog/products/edit.blade.php:63-138](). The `Core` helper is used to resolve the requested channel and locale context during editing [packages/Webkul/Core/src/Core.php:137-286]().

For details, see [Catalog Management Forms](#5.4).

## Attributes and Attribute Families

Bagisto uses an EAV (Entity-Attribute-Value) system to allow flexible product data structures. Attributes are grouped into families, which are then assigned to products [packages/Webkul/Product/src/Models/Product.php:73-76]().

- **Attributes**: Individual data points (e.g., color, size, SKU).
- **Attribute Families**: Sets of attributes (e.g., "Clothing" family contains size and material).
- **Attribute Values**: The actual data stored for a specific product and attribute [packages/Webkul/Product/src/Models/Product.php:89-92]().

For details, see [Attributes and Attribute Families](#5.5).

## Product Indexing System

To ensure high performance, Bagisto utilizes indexing for prices and inventory. The `ProductPriceIndex` and `ProductInventoryIndex` tables store pre-calculated data to avoid complex joins during storefront rendering [packages/Webkul/Product/src/Models/Product.php:111-124]().

When Elasticsearch is enabled, the system synchronizes these indices into Elasticsearch documents organized by channel and locale.

**Sources:** [packages/Webkul/Product/src/Models/Product.php:111-124](), [CHANGELOG.md:15-20](), [UPGRADE.md:32-36]()

---

# Page: Product Types and Polymorphism

# Product Types and Polymorphism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [UPGRADE.md](UPGRADE.md)
- [packages/Webkul/Admin/src/Resources/views/catalog/products/edit.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/products/edit.blade.php)
- [packages/Webkul/Admin/src/Resources/views/sales/orders/create/types/simple.blade.php](packages/Webkul/Admin/src/Resources/views/sales/orders/create/types/simple.blade.php)
- [packages/Webkul/Admin/src/Resources/views/sales/orders/create/types/virtual.blade.php](packages/Webkul/Admin/src/Resources/views/sales/orders/create/types/virtual.blade.php)
- [packages/Webkul/BookingProduct/src/Helpers/Booking.php](packages/Webkul/BookingProduct/src/Helpers/Booking.php)
- [packages/Webkul/BookingProduct/src/Helpers/DefaultSlot.php](packages/Webkul/BookingProduct/src/Helpers/DefaultSlot.php)
- [packages/Webkul/BookingProduct/src/Helpers/EventTicket.php](packages/Webkul/BookingProduct/src/Helpers/EventTicket.php)
- [packages/Webkul/BookingProduct/src/Helpers/RentalSlot.php](packages/Webkul/BookingProduct/src/Helpers/RentalSlot.php)
- [packages/Webkul/BookingProduct/src/Helpers/TableSlot.php](packages/Webkul/BookingProduct/src/Helpers/TableSlot.php)
- [packages/Webkul/BookingProduct/src/Repositories/BookingProductRepository.php](packages/Webkul/BookingProduct/src/Repositories/BookingProductRepository.php)
- [packages/Webkul/Core/src/Core.php](packages/Webkul/Core/src/Core.php)
- [packages/Webkul/Product/src/Helpers/BundleOption.php](packages/Webkul/Product/src/Helpers/BundleOption.php)
- [packages/Webkul/Product/src/Helpers/ConfigurableOption.php](packages/Webkul/Product/src/Helpers/ConfigurableOption.php)
- [packages/Webkul/Product/src/Helpers/ProductType.php](packages/Webkul/Product/src/Helpers/ProductType.php)
- [packages/Webkul/Product/src/Helpers/Review.php](packages/Webkul/Product/src/Helpers/Review.php)
- [packages/Webkul/Product/src/Models/Product.php](packages/Webkul/Product/src/Models/Product.php)
- [packages/Webkul/Product/src/Models/ProductFlat.php](packages/Webkul/Product/src/Models/ProductFlat.php)
- [packages/Webkul/Product/src/Type/AbstractType.php](packages/Webkul/Product/src/Type/AbstractType.php)
- [packages/Webkul/Product/src/Type/Bundle.php](packages/Webkul/Product/src/Type/Bundle.php)
- [packages/Webkul/Product/src/Type/Configurable.php](packages/Webkul/Product/src/Type/Configurable.php)
- [packages/Webkul/Product/src/Type/Downloadable.php](packages/Webkul/Product/src/Type/Downloadable.php)
- [packages/Webkul/Product/src/Type/Grouped.php](packages/Webkul/Product/src/Type/Grouped.php)
- [packages/Webkul/Product/src/Type/Simple.php](packages/Webkul/Product/src/Type/Simple.php)
- [packages/Webkul/Product/src/Type/Virtual.php](packages/Webkul/Product/src/Type/Virtual.php)
- [packages/Webkul/RMA/src/Resources/manifest.php](packages/Webkul/RMA/src/Resources/manifest.php)

</details>



## Purpose and Scope

This document describes the polymorphic product type system in Bagisto, which enables different product types to share common behavior while implementing type-specific logic. The system is built around the `AbstractType` base class with concrete implementations: Simple, Configurable, Bundle, Grouped, Downloadable, Virtual, and Booking. The architecture relies on the factory pattern for type resolution and delegates core operations like cart preparation, price calculation, and validation to specific type instances.

---

## Type System Architecture

### Class Hierarchy

The following diagram illustrates the inheritance structure of the product type system. All concrete types extend `AbstractType`, which provides the foundational properties and methods.

```mermaid
classDiagram
    class AbstractType {
        <<abstract>>
        #product: Product
        #isComposite: bool
        #isStockable: bool
        #showQuantityBox: bool
        #hasVariants: bool
        #isChildrenCalculated: bool
        +create(array data)
        +update(array data, int id, array attributes)
        +prepareForCart(array data)
        +validateCartItem(CartItem item)
        +getFinalPrice(int qty)
        +haveSufficientQuantity(int qty)
        +isSaleable()
        +getChildrenIds()
        +getPriceIndexer()
    }
    
    class Simple {
        #showQuantityBox: true
        +isCustomizable()
    }
    
    class Configurable {
        #isComposite: true
        #hasVariants: true
        #canBeAddedToCartWithoutOptions: false
        +createVariant()
        +updateVariant()
    }
    
    class Bundle {
        #isComposite: true
        #isChildrenCalculated: true
        #canBeAddedToCartWithoutOptions: false
    }
    
    class Grouped {
        #isComposite: true
        #canBeAddedToCartWithoutOptions: false
    }
    
    class Downloadable {
        #isStockable: false
        #canBeAddedToCartWithoutOptions: false
    }
    
    class Virtual {
        #isStockable: false
    }
    
    AbstractType <|-- Simple
    AbstractType <|-- Configurable
    AbstractType <|-- Bundle
    AbstractType <|-- Grouped
    AbstractType <|-- Downloadable
    AbstractType <|-- Virtual
```

**Sources:** [packages/Webkul/Product/src/Type/AbstractType.php:32-139](), [packages/Webkul/Product/src/Type/Simple.php:25-63](), [packages/Webkul/Product/src/Type/Configurable.php:21-84](), [packages/Webkul/Product/src/Type/Bundle.php:23-100](), [packages/Webkul/Product/src/Type/Grouped.php:17-78](), [packages/Webkul/Product/src/Type/Downloadable.php:21-81](), [packages/Webkul/Product/src/Type/Virtual.php:23-81]()

### Type Instance Resolution

The `Product` model acts as the context for these types. When `getTypeInstance()` is called on a `Product` model, the system resolves the corresponding class based on the `type` attribute stored in the database.

```mermaid
graph TB
    Product["Product Model<br/>(Webkul\Product\Models\Product)"] --> GetTypeInstance["product->getTypeInstance()"]
    GetTypeInstance --> TypeFactory["Type Factory Resolution"]
    TypeFactory --> CheckType{"product->type"}
    
    CheckType -->|"'simple'"| SimpleType["Simple Type Instance"]
    CheckType -->|"'configurable'"| ConfigType["Configurable Type Instance"]
    CheckType -->|"'bundle'"| BundleType["Bundle Type Instance"]
    CheckType -->|"'grouped'"| GroupedType["Grouped Type Instance"]
    CheckType -->|"'downloadable'"| DownloadType["Downloadable Type Instance"]
    CheckType -->|"'virtual'"| VirtualType["Virtual Type Instance"]
    
    SimpleType --> SetProduct["setProduct(product)"]
    ConfigType --> SetProduct
    BundleType --> SetProduct
    GroupedType --> SetProduct
    DownloadType --> SetProduct
    VirtualType --> SetProduct
    
    SetProduct --> TypeInstance["AbstractType Instance<br/>with product context"]
    
    TypeInstance --> UseMethods["Call polymorphic methods:<br/>prepareForCart()<br/>isSaleable()<br/>getFinalPrice()<br/>etc."]
```

**Sources:** [packages/Webkul/Product/src/Models/Product.php:25-51](), [packages/Webkul/Product/src/Type/AbstractType.php:35-39]()

---

## AbstractType Base Class

The `AbstractType` class defines the contract and shared behavior for all product types.

### Core Properties

| Property | Type | Default | Purpose |
|----------|------|---------|---------|
| `$product` | `Product` | - | The product instance being operated on [packages/Webkul/Product/src/Type/AbstractType.php:39]() |
| `$isComposite` | `bool` | `false` | Whether product contains child products [packages/Webkul/Product/src/Type/AbstractType.php:46]() |
| `$isStockable` | `bool` | `true` | Whether product tracks inventory [packages/Webkul/Product/src/Type/AbstractType.php:53]() |
| `$showQuantityBox` | `bool` | `false` | Whether to show quantity input in UI [packages/Webkul/Product/src/Type/AbstractType.php:60]() |
| `$hasVariants` | `bool` | `false` | Whether product has variants [packages/Webkul/Product/src/Type/AbstractType.php:95]() |
| `$isChildrenCalculated` | `bool` | `false` | Whether price is sum of children [packages/Webkul/Product/src/Type/AbstractType.php:102]() |
| `$canBeAddedToCartWithoutOptions` | `bool` | `true` | Whether options are required [packages/Webkul/Product/src/Type/AbstractType.php:81]() |

### CRUD Delegation

The `AbstractType` handles product creation and updates, ensuring that related data (channels, categories, inventories, media) are synchronized correctly across all types.

```mermaid
graph LR
    subgraph "Update Flow"
        UpdateData["update(array data, int id)"] --> FindProduct["productRepository->find(id)"]
        FindProduct --> SaveValues["attributeValueRepository->saveValues()"]
        SaveValues --> SyncRelations["Sync channels, categories,<br/>up_sells, cross_sells"]
        SyncRelations --> SaveInventories["productInventoryRepository->saveInventories()"]
        SaveInventories --> SaveMedia["productImageRepository->upload()<br/>productVideoRepository->upload()"]
    end
```

**Sources:** [packages/Webkul/Product/src/Type/AbstractType.php:162-208]()

---

## Product Type Implementations

### Simple Product Type
Simple products are standalone items. They support "Customizable Options" (text, select, file, etc.) which can modify the product price during cart preparation.

- **Customizability Check**: A simple product is not customizable if it belongs to a parent (Configurable, Grouped, or Bundle). [packages/Webkul/Product/src/Type/Simple.php:104-132]()
- **Cart Preparation**: Validates if required customizable options are provided and handles file uploads for file-type options. [packages/Webkul/Product/src/Type/Simple.php:189-234]()

### Configurable Product Type
Configurable products have variants based on super attributes (e.g., Size, Color).

- **Variant Creation**: Generates permutations of super attributes to create child 'simple' products. [packages/Webkul/Product/src/Type/Configurable.php:98-131]()
- **Cart Preparation**: Requires `selected_configurable_option` in the request to identify the specific variant being purchased. [packages/Webkul/Product/src/Type/Configurable.php:367-416]()

### Bundle Product Type
Bundle products consist of multiple options where each option contains multiple products.

- **Price Logic**: `$isChildrenCalculated = true`. The total price is the sum of selected child product prices. [packages/Webkul/Product/src/Type/Bundle.php:50-56]()
- **Cart Preparation**: Expands the bundle into its constituent child products, creating a parent cart item and multiple child cart items. [packages/Webkul/Product/src/Type/Bundle.php:229-291]()

### Grouped Product Type
A collection of simple products sold together but as individual items in the cart.

- **Cart Preparation**: Iterates through the quantity array and adds each associated product to the cart independently. [packages/Webkul/Product/src/Type/Grouped.php:194-235]()
- **Saleability**: A grouped product is saleable if at least one of its associated products is saleable. [packages/Webkul/Product/src/Type/Grouped.php:146-159]()

### Downloadable Product Type
Digital products that provide links to files or URLs after purchase.

- **Links and Samples**: Managed via `ProductDownloadableLinkRepository` and `ProductDownloadableSampleRepository`. [packages/Webkul/Product/src/Type/Downloadable.php:68-69]()
- **Cart Preparation**: Adds the price of selected links to the base product price. [packages/Webkul/Product/src/Type/Downloadable.php:146-169]()

### Virtual Product Type
Non-physical products (services, warranties). They are not stockable but can show a quantity box. [packages/Webkul/Product/src/Type/Virtual.php:38-50]()

---

## Cart and Validation Flow

The `prepareForCart` and `validateCartItem` methods are critical for ensuring data integrity during the checkout lifecycle.

### prepareForCart Delegation
This method is called by the Cart facade. It transforms user input into a structured array for cart insertion.

| Product Type | logic |
|--------------|-------|
| **Simple** | Checks inventory and customizable options. [packages/Webkul/Product/src/Type/Simple.php:189-234]() |
| **Configurable** | Resolves the variant and returns both parent and child items. [packages/Webkul/Product/src/Type/Configurable.php:367-416]() |
| **Bundle** | Resolves selected options and returns parent with all children. [packages/Webkul/Product/src/Type/Bundle.php:229-291]() |
| **Grouped** | Returns a flat array of all selected associated products. [packages/Webkul/Product/src/Type/Grouped.php:194-235]() |

### Type-Specific Validation
The `validateCartItem` method is used during cart updates and checkout to verify that prices and availability haven't changed.

- **Configurable**: Validates that the child variant is still active and saleable. [packages/Webkul/Product/src/Type/Configurable.php:508-546]()
- **Bundle**: Recalculates the total price based on the current prices of all bundled child items. [packages/Webkul/Product/src/Type/Bundle.php:467-524]()
- **Downloadable**: Ensures selected links are still valid and recalculates price based on current link prices. [packages/Webkul/Product/src/Type/Downloadable.php:228-272]()

**Sources:** [packages/Webkul/Product/src/Type/AbstractType.php:899-933](), [packages/Webkul/Product/src/Type/Simple.php:280-323]()

---

## Price Indexing and Search

Each product type defines its own price indexer, which is used by the search engine to provide accurate filtering and sorting.

| Type | Indexer Class |
|------|---------------|
| Simple | `Webkul\Product\Helpers\Indexers\Price\Simple` [packages/Webkul/Product/src/Type/Simple.php:178]() |
| Configurable | `Webkul\Product\Helpers\Indexers\Price\Configurable` [packages/Webkul/Product/src/Type/Configurable.php:602]() |
| Bundle | `Webkul\Product\Helpers\Indexers\Price\Bundle` [packages/Webkul/Product/src/Type/Bundle.php:555]() |
| Grouped | `Webkul\Product\Helpers\Indexers\Price\Grouped` [packages/Webkul/Product/src/Type/Grouped.php:244]() |

**Sources:** [packages/Webkul/Product/src/Type/AbstractType.php:748-753]()

---

# Page: Product Repository and Search

# Product Repository and Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/DataGrids/CMS/CMSPageDataGrid.php](packages/Webkul/Admin/src/DataGrids/CMS/CMSPageDataGrid.php)
- [packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php](packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php)
- [packages/Webkul/Admin/src/DataGrids/Catalog/ProductDataGrid.php](packages/Webkul/Admin/src/DataGrids/Catalog/ProductDataGrid.php)
- [packages/Webkul/Admin/src/DataGrids/Customers/CustomerDataGrid.php](packages/Webkul/Admin/src/DataGrids/Customers/CustomerDataGrid.php)
- [packages/Webkul/Admin/src/DataGrids/Customers/ReviewDataGrid.php](packages/Webkul/Admin/src/DataGrids/Customers/ReviewDataGrid.php)
- [packages/Webkul/Admin/src/DataGrids/Sales/OrderDataGrid.php](packages/Webkul/Admin/src/DataGrids/Sales/OrderDataGrid.php)
- [packages/Webkul/Admin/src/Http/Controllers/Catalog/ProductController.php](packages/Webkul/Admin/src/Http/Controllers/Catalog/ProductController.php)
- [packages/Webkul/Admin/src/Resources/views/cms/index.blade.php](packages/Webkul/Admin/src/Resources/views/cms/index.blade.php)
- [packages/Webkul/Product/src/Helpers/Toolbar.php](packages/Webkul/Product/src/Helpers/Toolbar.php)
- [packages/Webkul/Product/src/Helpers/View.php](packages/Webkul/Product/src/Helpers/View.php)
- [packages/Webkul/Product/src/Models/ProductAttributeValue.php](packages/Webkul/Product/src/Models/ProductAttributeValue.php)
- [packages/Webkul/Product/src/Repositories/ElasticSearchRepository.php](packages/Webkul/Product/src/Repositories/ElasticSearchRepository.php)
- [packages/Webkul/Product/src/Repositories/ProductFlatRepository.php](packages/Webkul/Product/src/Repositories/ProductFlatRepository.php)
- [packages/Webkul/Product/src/Repositories/ProductRepository.php](packages/Webkul/Product/src/Repositories/ProductRepository.php)
- [packages/Webkul/Shop/src/DataGrids/DownloadableProductDataGrid.php](packages/Webkul/Shop/src/DataGrids/DownloadableProductDataGrid.php)
- [packages/Webkul/Shop/src/DataGrids/OrderDataGrid.php](packages/Webkul/Shop/src/DataGrids/OrderDataGrid.php)
- [packages/Webkul/Shop/src/Http/Controllers/API/ProductController.php](packages/Webkul/Shop/src/Http/Controllers/API/ProductController.php)
- [packages/Webkul/Shop/src/Http/Controllers/Customer/CustomerController.php](packages/Webkul/Shop/src/Http/Controllers/Customer/CustomerController.php)
- [packages/Webkul/Shop/src/Http/Controllers/HomeController.php](packages/Webkul/Shop/src/Http/Controllers/HomeController.php)
- [packages/Webkul/Shop/src/Http/Controllers/ProductController.php](packages/Webkul/Shop/src/Http/Controllers/ProductController.php)
- [packages/Webkul/Shop/src/Http/Controllers/ProductsCategoriesProxyController.php](packages/Webkul/Shop/src/Http/Controllers/ProductsCategoriesProxyController.php)

</details>



This document covers the `ProductRepository` class and database search implementation in Bagisto. The repository provides a unified interface for product data access, including complex query building, filtering, and sorting capabilities. It manages the abstraction between standard database queries and Elasticsearch search engines.

## ProductRepository Overview

The `ProductRepository` class extends the base `Webkul\Core\Eloquent\Repository` and serves as the primary data access layer for all product operations. It integrates with multiple repositories and helpers to provide a comprehensive API for product management and discovery.

**ProductRepository Class Structure**

```mermaid
graph TB
    subgraph "ProductRepository"
        Model["model(): Product::class"]
        SearchEngine["searchEngine property"]
        CRUD["create/update/copy"]
        Search["getAll/findBySlug"]
        Helpers["getSuperAttributes/getMaxPrice"]
    end
    
    subgraph "Dependencies"
        CustomerRepo["CustomerRepository"]
        AttributeRepo["AttributeRepository"]
        AttrValueRepo["ProductAttributeValueRepository"]
        ElasticRepo["ElasticSearchRepository"]
        SynonymRepo["SearchSynonymRepository"]
    end
    
    subgraph "Client Usage"
        AdminController["ProductController"]
        ShopProxy["ProductsCategoriesProxyController"]
        DataGrid["ProductDataGrid"]
        ShopAPI["ProductController (API)"]
    end
    
    CRUD --> Model
    Search --> SearchEngine
    Search --> ElasticRepo
    Helpers --> AttributeRepo
    
    AdminController --> CRUD
    AdminController --> Search
    ShopProxy --> Search
    DataGrid --> Search
    ShopAPI --> Search
```

The repository is instantiated with dependencies that support complex operations like customer-specific pricing, attribute filtering, and search synonym expansion.

**Sources:** [packages/Webkul/Product/src/Repositories/ProductRepository.php:18-47]()

## Core Repository Methods

The `ProductRepository` provides methods for CRUD operations and product retrieval. These methods delegate type-specific logic to the respective product type instances (e.g., Simple, Configurable, Bundle).

### CRUD Operations

Product creation and updates are delegated to product type instances via the `getTypeInstance()` method, allowing each type to implement its own storage logic:

```mermaid
graph LR
    subgraph "ProductRepository"
        Create["create(data)"]
        Update["update(data, id)"]
        Copy["copy(id)"]
    end
    
    subgraph "Type Instance Resolution"
        GetTypeClass["config('product_types.{type}.class')"]
        TypeInstance["app(TypeClass)"]
    end
    
    subgraph "Type Instance Methods"
        TypeCreate["typeInstance->create()"]
        TypeUpdate["typeInstance->update()"]
        TypeCopy["typeInstance->copy()"]
    end
    
    Create --> GetTypeClass
    GetTypeClass --> TypeInstance
    TypeInstance --> TypeCreate
    
    Update --> TypeUpdate
    Copy --> TypeCopy
```

The `copy()` method clones products with their relationships (categories, inventories, customer group prices) within a database transaction to ensure data integrity.

**Sources:** [packages/Webkul/Product/src/Repositories/ProductRepository.php:54-121]()

### Finding Products

The repository provides multiple methods to find products by slug or attribute values, handling channel and locale-specific values.

| Method | Parameters | Purpose |
|--------|-----------|---------|
| `findByAttributeCode()` | `$code, $value` | Finds product by filtering through `ProductAttributeValue` with channel/locale resolution. |
| `findBySlug()` | `string $slug` | Finds product by `url_key`. Routes to Elasticsearch if enabled. |
| `findBySlugOrFail()` | `string $slug` | Same as `findBySlug` but throws `ModelNotFoundException`. |

**Sources:** [packages/Webkul/Product/src/Repositories/ProductRepository.php:140-217]()

### Search Engine Selection

The repository defaults to the `'database'` search engine but can be switched programmatically using `setSearchEngine()`. This is used by the `ProductsCategoriesProxyController` to respect system configuration.

```php
// Switch to Elasticsearch mode
$product = $this->productRepository
    ->setSearchEngine('elastic')
    ->findBySlug($slugOrURLKey);
```

**Sources:** [packages/Webkul/Product/src/Repositories/ProductRepository.php:23-23](), [packages/Webkul/Product/src/Repositories/ProductRepository.php:126-131](), [packages/Webkul/Shop/src/Http/Controllers/ProductsCategoriesProxyController.php:71-73]()

## Database Search Implementation

The `searchFromDatabase()` method builds complex SQL queries with multiple joins, filters, and sorting options. It is the core logic behind the shop's layered navigation and product listings when Elasticsearch is disabled.

### Query Structure and Joins

The base query uses `scopeQuery()` to build a complex query with eager loading of images, videos, attribute values, and price indices.

```mermaid
graph TD
    SearchParams["params array"]
    BaseQuery["Select products.*"]
    
    subgraph "Core Joins"
        JoinVariants["LEFT JOIN products as variants"]
        JoinPriceIndex["LEFT JOIN product_price_indices"]
        JoinCategories["LEFT JOIN product_categories"]
    end
    
    subgraph "Attribute Joins"
        JoinNameAttr["LEFT JOIN product_attribute_values (name)"]
        JoinStatusAttr["LEFT JOIN product_attribute_values (status)"]
        JoinVisibilityAttr["LEFT JOIN product_attribute_values (visible_individually)"]
        JoinFilterableAttrs["LEFT JOIN product_attribute_values (filterable)"]
    end
    
    subgraph "Filters"
        CategoryFilter["WHERE category_id IN (?)"]
        PriceFilter["WHERE min_price BETWEEN (?, ?)"]
        AttributeFilters["WHERE attribute_values match"]
        SynonymSearch["WHERE text_value LIKE synonym"]
    end
    
    SearchParams --> BaseQuery
    BaseQuery --> JoinVariants
    JoinVariants --> JoinPriceIndex
    JoinPriceIndex --> JoinCategories
    
    JoinCategories --> JoinNameAttr
    JoinNameAttr --> CategoryFilter
    CategoryFilter --> PriceFilter
    PriceFilter --> AttributeFilters
    AttributeFilters --> SynonymSearch
```

**Sources:** [packages/Webkul/Product/src/Repositories/ProductRepository.php:238-453]()

### Attribute Filtering and Synonyms

The system retrieves filterable attributes and applies different strategies based on attribute configuration:

1.  **Name Search:** Uses `SearchSynonymRepository` to expand queries. If "laptop" is searched, it may also search for "notebook" based on defined synonyms.
2.  **Boolean Filters:** Filters for `status` and `visible_individually` ensure only active, visible products are returned.
3.  **Filterable Attributes:** Joins `product_attribute_values` for both parent products and variants, allowing a search for "Red" to return a configurable product if any of its variants are red.

**Sources:** [packages/Webkul/Product/src/Repositories/ProductRepository.php:308-404]()

## Sorting and Pagination

The `Toolbar` helper class provides the available sort orders and pagination limits used in the shop frontend.

### Toolbar Options

| Option | Value | Sort Field | Order |
|--------|-------|------------|-------|
| From A-Z | `name-asc` | `name` | `asc` |
| Latest First | `created_at-desc` | `created_at` | `desc` |
| Cheapest First | `price-asc` | `price` | `asc` |

**Sources:** [packages/Webkul/Product/src/Helpers/Toolbar.php:12-57]()

### Sorting Implementation

When sorting by attributes (like `name`), the repository dynamically joins the `product_attribute_values` table for the specific attribute ID and applies channel/locale filters before ordering by the appropriate column (`text_value`, `integer_value`, etc.).

**Sources:** [packages/Webkul/Product/src/Repositories/ProductRepository.php:409-447]()

## URL Routing and Proxying

The `ProductsCategoriesProxyController` acts as a central router for SEO-friendly URLs. It determines if a slug belongs to a category or a product.

```mermaid
graph TD
    Request["Request: /{slug}"]
    Proxy["ProductsCategoriesProxyController@index"]
    
    subgraph "Entity Resolution"
        CatCheck["categoryRepository->findBySlug()"]
        ProdCheck["productRepository->findBySlug()"]
        RewriteCheck["urlRewriteRepository->findOneWhere()"]
    end
    
    Request --> Proxy
    Proxy --> CatCheck
    CatCheck -- Found --> CatView["shop::categories.view"]
    CatCheck -- Not Found --> ProdCheck
    ProdCheck -- Found --> ProdView["shop::products.view"]
    ProdCheck -- Not Found --> RewriteCheck
    RewriteCheck -- Found --> Redirect["Redirect to Target"]
    RewriteCheck -- Not Found --> Abort404["404 Not Found"]
```

**Sources:** [packages/Webkul/Shop/src/Http/Controllers/ProductsCategoriesProxyController.php:38-127]()

## Admin Catalog DataGrid

The admin panel uses `ProductDataGrid` to display products. It utilizes the `product_flat` table for high-performance listing and filtering.

**Key DataGrid Features:**
*   **Joins:** Connects `product_flat` with `attribute_families`, `product_inventories`, and `product_images`.
*   **Aggregations:** Calculates total quantity across all inventory sources using `SUM(DISTINCT product_inventories.qty)`.
*   **Locale Filtering:** Always filters by the current admin locale.

**Sources:** [packages/Webkul/Admin/src/DataGrids/Catalog/ProductDataGrid.php:36-83]()

## Elasticsearch Repository Integration

The `ElasticSearchRepository` provides the implementation for the `'elastic'` search engine mode. It builds JSON queries for the Elasticsearch API.

**Search Logic:**
*   **Index Resolution:** Formats index names based on channel and locale (e.g., `default_en_products`).
*   **Filter Mapping:** Maps Bagisto attribute types (`boolean`, `price`, `select`) to Elasticsearch query types (`terms`, `range`, `query_string`).
*   **Suggestions:** Uses the `name_suggest` term suggester to provide "Did you mean?" functionality.

**Sources:** [packages/Webkul/Product/src/Repositories/ElasticSearchRepository.php:28-96](), [packages/Webkul/Product/src/Repositories/ElasticSearchRepository.php:131-195]()

---

# Page: Elasticsearch Integration

# Elasticsearch Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/repository.php](config/repository.php)
- [config/translatable.php](config/translatable.php)
- [packages/Webkul/Admin/src/DataGrids/CMS/CMSPageDataGrid.php](packages/Webkul/Admin/src/DataGrids/CMS/CMSPageDataGrid.php)
- [packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php](packages/Webkul/Admin/src/DataGrids/Catalog/CategoryDataGrid.php)
- [packages/Webkul/Admin/src/DataGrids/Catalog/ProductDataGrid.php](packages/Webkul/Admin/src/DataGrids/Catalog/ProductDataGrid.php)
- [packages/Webkul/Admin/src/DataGrids/Customers/CustomerDataGrid.php](packages/Webkul/Admin/src/DataGrids/Customers/CustomerDataGrid.php)
- [packages/Webkul/Admin/src/DataGrids/Customers/ReviewDataGrid.php](packages/Webkul/Admin/src/DataGrids/Customers/ReviewDataGrid.php)
- [packages/Webkul/Admin/src/DataGrids/Sales/OrderDataGrid.php](packages/Webkul/Admin/src/DataGrids/Sales/OrderDataGrid.php)
- [packages/Webkul/Admin/src/Http/Controllers/Catalog/ProductController.php](packages/Webkul/Admin/src/Http/Controllers/Catalog/ProductController.php)
- [packages/Webkul/Admin/src/Resources/views/cms/index.blade.php](packages/Webkul/Admin/src/Resources/views/cms/index.blade.php)
- [packages/Webkul/Core/src/CoreConvention.php](packages/Webkul/Core/src/CoreConvention.php)
- [packages/Webkul/Product/src/Console/Commands/Indexer.php](packages/Webkul/Product/src/Console/Commands/Indexer.php)
- [packages/Webkul/Product/src/Helpers/Indexers/AbstractIndexer.php](packages/Webkul/Product/src/Helpers/Indexers/AbstractIndexer.php)
- [packages/Webkul/Product/src/Helpers/Indexers/ElasticSearch.php](packages/Webkul/Product/src/Helpers/Indexers/ElasticSearch.php)
- [packages/Webkul/Product/src/Helpers/Indexers/Flat.php](packages/Webkul/Product/src/Helpers/Indexers/Flat.php)
- [packages/Webkul/Product/src/Helpers/Indexers/Inventory.php](packages/Webkul/Product/src/Helpers/Indexers/Inventory.php)
- [packages/Webkul/Product/src/Helpers/Indexers/Price.php](packages/Webkul/Product/src/Helpers/Indexers/Price.php)
- [packages/Webkul/Product/src/Helpers/Indexers/Price/AbstractType.php](packages/Webkul/Product/src/Helpers/Indexers/Price/AbstractType.php)
- [packages/Webkul/Product/src/Helpers/Indexers/Price/Bundle.php](packages/Webkul/Product/src/Helpers/Indexers/Price/Bundle.php)
- [packages/Webkul/Product/src/Helpers/Indexers/Price/Configurable.php](packages/Webkul/Product/src/Helpers/Indexers/Price/Configurable.php)
- [packages/Webkul/Product/src/Helpers/Indexers/Price/Downloadable.php](packages/Webkul/Product/src/Helpers/Indexers/Price/Downloadable.php)
- [packages/Webkul/Product/src/Helpers/Indexers/Price/Grouped.php](packages/Webkul/Product/src/Helpers/Indexers/Price/Grouped.php)
- [packages/Webkul/Product/src/Helpers/Indexers/Price/Simple.php](packages/Webkul/Product/src/Helpers/Indexers/Price/Simple.php)
- [packages/Webkul/Product/src/Helpers/Indexers/Price/Virtual.php](packages/Webkul/Product/src/Helpers/Indexers/Price/Virtual.php)
- [packages/Webkul/Product/src/Helpers/Toolbar.php](packages/Webkul/Product/src/Helpers/Toolbar.php)
- [packages/Webkul/Product/src/Listeners/Order.php](packages/Webkul/Product/src/Listeners/Order.php)
- [packages/Webkul/Product/src/Listeners/Product.php](packages/Webkul/Product/src/Listeners/Product.php)
- [packages/Webkul/Product/src/Listeners/Refund.php](packages/Webkul/Product/src/Listeners/Refund.php)
- [packages/Webkul/Product/src/Providers/EventServiceProvider.php](packages/Webkul/Product/src/Providers/EventServiceProvider.php)
- [packages/Webkul/Product/src/Repositories/ElasticSearchRepository.php](packages/Webkul/Product/src/Repositories/ElasticSearchRepository.php)
- [packages/Webkul/Product/src/Repositories/ProductRepository.php](packages/Webkul/Product/src/Repositories/ProductRepository.php)
- [packages/Webkul/Shop/src/DataGrids/DownloadableProductDataGrid.php](packages/Webkul/Shop/src/DataGrids/DownloadableProductDataGrid.php)
- [packages/Webkul/Shop/src/DataGrids/OrderDataGrid.php](packages/Webkul/Shop/src/DataGrids/OrderDataGrid.php)
- [packages/Webkul/Shop/src/Http/Controllers/API/ProductController.php](packages/Webkul/Shop/src/Http/Controllers/API/ProductController.php)
- [packages/Webkul/Shop/src/Http/Controllers/Customer/CustomerController.php](packages/Webkul/Shop/src/Http/Controllers/Customer/CustomerController.php)

</details>



## Purpose and Scope

This document describes how Bagisto integrates Elasticsearch as an alternative search engine for product search and filtering. Elasticsearch provides full-text search capabilities, faster query performance for large catalogs, and advanced features like faceted search and suggestions. This integration supports multi-channel and multi-locale indexing with separate indices per channel/locale combination.

For product types and catalog management, see [Product Types and Polymorphism](5.1). For database-based search implementation, see [Product Repository and Search](5.2). For DataGrid integration patterns, see [DataGrid System](9.2).

---

## Architecture Overview

Bagisto implements a dual search engine strategy where the `ProductRepository` can switch between `database` and `elastic` search modes at runtime. The system maintains separate Elasticsearch indices for each channel/locale combination and provides automatic synchronization through event-driven indexing.

Title: Elasticsearch Search Flow
```mermaid
graph TB
    subgraph "Configuration Layer"
        CONFIG["core_config table<br/>catalog.products.search.engine<br/>catalog.products.search.admin_mode<br/>catalog.products.search.storefront_mode"]
    end
    
    subgraph "Repository Layer"
        PRODREPO["ProductRepository<br/>searchEngine property<br/>setSearchEngine()"]
        ESREPO["ElasticSearchRepository<br/>search()<br/>getFilters()<br/>getSuggestions()"]
    end
    
    subgraph "Elasticsearch Cluster"
        INDEX1["Index: channel_default_locale_en"]
        INDEX2["Index: channel_wholesale_locale_es"]
        INDEX3["Index: channel_X_locale_Y"]
    end
    
    subgraph "Indexing Pipeline"
        INDEXER["ElasticSearch Indexer<br/>reindexFull()<br/>reindexBatch()<br/>getIndices()"]
        EVENTS["Product Listeners<br/>afterCreate/afterUpdate/beforeDelete"]
    end
    
    subgraph "Search Consumers"
        ADMIN["Admin ProductController<br/>index()"]
        SHOP["Shop ProductController<br/>index()"]
        DATAGRID["ProductDataGrid<br/>process()"]
    end
    
    CONFIG --> PRODREPO
    PRODREPO --> ESREPO
    ESREPO --> INDEX1
    ESREPO --> INDEX2
    ESREPO --> INDEX3
    
    EVENTS --> INDEXER
    INDEXER --> INDEX1
    INDEXER --> INDEX2
    INDEXER --> INDEX3
    
    ADMIN --> PRODREPO
    SHOP --> PRODREPO
    DATAGRID --> PRODREPO
```

**Sources:**
- [packages/Webkul/Product/src/Repositories/ProductRepository.php:20-39]()
- [packages/Webkul/Product/src/Repositories/ElasticSearchRepository.php:12-23]()
- [packages/Webkul/Product/src/Helpers/Indexers/ElasticSearch.php:19-82]()
- [packages/Webkul/Product/src/Listeners/Product.php:15-27]()

---

## Configuration Settings

Elasticsearch integration is controlled by system configuration values. The `ProductRepository` uses the `searchEngine` property to determine which implementation to use for search and suggestions.

Title: Search Engine Selection Logic
```mermaid
graph LR
    CHECK{{"Check Search Engine Config"}}
    CHECK -->|"'elastic'"| MODE{{"Check Context"}}
    CHECK -->|"'database'"| DB["Use Database Search"]
    MODE -->|"Admin DataGrid"| ADMINMODE["ProductDataGrid::process()"]
    MODE -->|"Shop Frontend"| SHOPMODE["Shop API ProductController"]
    ADMINMODE --> SETENGINE["setSearchEngine('elastic')"]
    SHOPMODE --> SETENGINE
```

**Sources:**
- [packages/Webkul/Product/src/Repositories/ProductRepository.php:126-131]()
- [packages/Webkul/Admin/src/DataGrids/Catalog/ProductDataGrid.php:11-15]()
- [packages/Webkul/Product/src/Repositories/ProductRepository.php:23-23]()

---

## Index Naming Convention

Each Elasticsearch index follows the naming pattern: `channel_{channelCode}_locale_{localeCode}`. This multi-index strategy enables per-channel product visibility control and localized search results.

Title: Index Resolution
```mermaid
graph TB
    subgraph "Index Name Generation"
        HELPER["Product::formatElasticSearchIndexName()"]
        HELPER --> NAME["Index Name Pattern:<br/>channel_CODE_locale_CODE"]
    end
    
    subgraph "Context Resolution"
        REQUEST["HTTP Request"] --> CORE["core()->getRequestedChannelCode()<br/>core()->getRequestedLocaleCode()"]
        CORE --> GETINDEX["ElasticSearchRepository::getIndexName()"]
        GETINDEX --> HELPER
    end
```

**Sources:**
- [packages/Webkul/Product/src/Repositories/ElasticSearchRepository.php:28-34]()
- [packages/Webkul/Product/src/Helpers/Indexers/ElasticSearch.php:238-241]()
- [packages/Webkul/Product/src/Helpers/Product.php:13-13]()

---

## Indexing Pipeline

The indexing system uses the `Webkul\Product\Helpers\Indexers\ElasticSearch` class to synchronize product data from MySQL to Elasticsearch.

### Document Structure

Each indexed product contains standard fields and dynamic attribute fields:

| Field | Type | Description |
|-------|------|-------------|
| `id` | integer | Product ID |
| `type` | string | Product type (simple, configurable, etc.) |
| `sku` | string | Product SKU |
| `attribute_family_id` | integer | Attribute family ID |
| `category_ids` | array | Associated category IDs |
| `created_at` | datetime | Creation timestamp |
| `price_{customerGroupId}` | float | Price per customer group |
| `ca_{attributeCode}` | mixed | Configurable attribute values from variants |

Title: Indexing Data Flow
```mermaid
graph TB
    subgraph "Full Reindex"
        START["reindexFull()"] --> CURSOR["Cursor Paginate<br/>BATCH_SIZE products"]
        CURSOR --> BATCH["reindexBatch(products)"]
        BATCH --> LOOP{{"Has Next?"}}
        LOOP -->|Yes| CURSOR
    end
    
    subgraph "Batch Processing"
        BATCH --> ITERATE["Iterate Products"]
        ITERATE --> CHANNELS["Loop: Channels"]
        CHANNELS --> LOCALES["Loop: Locales"]
        LOCALES --> REFRESH["getIndices()<br/>Build document"]
        REFRESH --> BULK["ElasticSearchClient::bulk()"]
    end
```

**Sources:**
- [packages/Webkul/Product/src/Helpers/Indexers/ElasticSearch.php:128-161]()
- [packages/Webkul/Product/src/Helpers/Indexers/ElasticSearch.php:168-208]()
- [packages/Webkul/Product/src/Helpers/Indexers/ElasticSearch.php:248-257]()

---

## Search Query Flow

When Elasticsearch is enabled, the `ProductRepository` delegates search operations to `ElasticSearchRepository`.

### Filter Construction

The `ElasticSearchRepository::getFilters()` method builds Elasticsearch bool queries from request parameters.

| Attribute Type | Filter Structure | Implementation |
|---------------|------------------|----------------|
| `BOOLEAN` | `terms` query | `intval` mapping |
| `PRICE` | `range` query | Uses `price_{customerGroupId}` field |
| `TEXT` | `query_string` | Synonym expansion via `SearchSynonymRepository` |
| `SELECT` | `terms` | Includes `ca_` prefix for configurable attributes |

Title: Search Query Translation
```mermaid
graph TB
    PARAMS["Request Params"] --> ESREPO["ElasticSearchRepository::search()"]
    ESREPO --> FILTERS["getFilters(params)"]
    FILTERS --> ATTR_REPO["attributeRepository<br/>getProductDefaultAttributes()"]
    
    ATTR_REPO --> LOOP["Loop Attributes"]
    LOOP --> VAL["getFilterValue()"]
    
    VAL --> TYPE{{"Type?"}}
    TYPE -->|"PRICE"| RANGE["range: price_GROUPID"]
    TYPE -->|"TEXT"| SYN["query_string with synonyms"]
    TYPE -->|"SELECT"| TERMS["terms: attribute_code"]
```

**Sources:**
- [packages/Webkul/Product/src/Repositories/ElasticSearchRepository.php:39-68]()
- [packages/Webkul/Product/src/Repositories/ElasticSearchRepository.php:101-125]()
- [packages/Webkul/Product/src/Repositories/ElasticSearchRepository.php:131-195]()

---

## Synchronization and Listeners

Bagisto ensures Elasticsearch stays in sync with database changes using Laravel events and jobs.

### Product Listeners

The `Webkul\Product\Listeners\Product` class handles indexing triggers:

- `afterCreate`: Dispatches `UpdateCreateElasticSearchIndexJob`.
- `afterUpdate`: Chains `UpdateCreateInventoryIndexJob`, `UpdateCreatePriceIndexJob`, and `UpdateCreateElasticSearchIndexJob`.
- `beforeDelete`: Dispatches `DeleteElasticSearchIndexJob`.

Title: Index Synchronization
```mermaid
graph LR
    EVENT["catalog.product.update.after"] --> LISTENER["Product Listener<br/>afterUpdate()"]
    LISTENER --> CHAIN["Bus::chain()"]
    CHAIN --> INV["UpdateCreateInventoryIndexJob"]
    CHAIN --> PRICE["UpdateCreatePriceIndexJob"]
    CHAIN --> ES["UpdateCreateElasticSearchIndexJob"]
```

**Sources:**
- [packages/Webkul/Product/src/Listeners/Product.php:35-42]()
- [packages/Webkul/Product/src/Listeners/Product.php:50-61]()
- [packages/Webkul/Product/src/Listeners/Product.php:69-84]()

---

## Suggestions and Synonyms

### Search Suggestions
The `getSuggestions` method in `ElasticSearchRepository` uses the Elasticsearch Suggest API on the `name` field to provide "did you mean" functionality.

### Search Synonyms
The `SearchSynonymRepository` is integrated into the filter building process. When a text search is performed, the query is expanded using defined synonyms before being sent to Elasticsearch as a `query_string`.

**Sources:**
- [packages/Webkul/Product/src/Repositories/ElasticSearchRepository.php:73-96]()
- [packages/Webkul/Product/src/Repositories/ElasticSearchRepository.php:160-171]()
- [packages/Webkul/Product/src/Repositories/ProductRepository.php:84-94]()

---

## Command Line Interface

The `indexer:index` command allows manual reindexing of the Elasticsearch engine.

**Key Command Options:**
- `--force`: Reindex everything.
- `--type`: Specify indexer type (e.g., `elastic`).

**Sources:**
- [packages/Webkul/Product/src/Console/Commands/Indexer.php:14-25]()
- [packages/Webkul/Product/src/Helpers/Indexers/ElasticSearch.php:128-128]()

---

# Page: Catalog Management Forms

# Catalog Management Forms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/Config/acl.php](packages/Webkul/Admin/src/Config/acl.php)
- [packages/Webkul/Admin/src/Config/menu.php](packages/Webkul/Admin/src/Config/menu.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/attributes/create.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/attributes/create.blade.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/attributes/edit.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/attributes/edit.blade.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/attributes/index.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/attributes/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/categories/create.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/categories/create.blade.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/categories/edit.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/categories/edit.blade.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/categories/index.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/categories/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/families/create.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/families/create.blade.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/families/edit.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/families/edit.blade.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/families/index.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/families/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/products/edit/links.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/products/edit/links.blade.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/products/edit/price/group.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/products/edit/price/group.blade.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/products/edit/types/bundle.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/products/edit/types/bundle.blade.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/products/edit/types/configurable.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/products/edit/types/configurable.blade.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/products/edit/types/downloadable.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/products/edit/types/downloadable.blade.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/products/edit/types/grouped.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/products/edit/types/grouped.blade.php)
- [packages/Webkul/Admin/src/Resources/views/cms/create.blade.php](packages/Webkul/Admin/src/Resources/views/cms/create.blade.php)
- [packages/Webkul/Admin/src/Resources/views/cms/edit.blade.php](packages/Webkul/Admin/src/Resources/views/cms/edit.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/products/search.blade.php](packages/Webkul/Admin/src/Resources/views/components/products/search.blade.php)
- [packages/Webkul/Admin/src/Resources/views/marketing/promotions/cart-rules/create.blade.php](packages/Webkul/Admin/src/Resources/views/marketing/promotions/cart-rules/create.blade.php)
- [packages/Webkul/Admin/src/Resources/views/marketing/promotions/cart-rules/edit.blade.php](packages/Webkul/Admin/src/Resources/views/marketing/promotions/cart-rules/edit.blade.php)
- [packages/Webkul/Admin/src/Resources/views/marketing/promotions/cart-rules/index.blade.php](packages/Webkul/Admin/src/Resources/views/marketing/promotions/cart-rules/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/marketing/promotions/catalog-rules/create.blade.php](packages/Webkul/Admin/src/Resources/views/marketing/promotions/catalog-rules/create.blade.php)
- [packages/Webkul/Admin/src/Resources/views/marketing/promotions/catalog-rules/edit.blade.php](packages/Webkul/Admin/src/Resources/views/marketing/promotions/catalog-rules/edit.blade.php)
- [packages/Webkul/Admin/src/Resources/views/marketing/promotions/catalog-rules/index.blade.php](packages/Webkul/Admin/src/Resources/views/marketing/promotions/catalog-rules/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/settings/channels/create.blade.php](packages/Webkul/Admin/src/Resources/views/settings/channels/create.blade.php)
- [packages/Webkul/Admin/src/Resources/views/settings/channels/edit.blade.php](packages/Webkul/Admin/src/Resources/views/settings/channels/edit.blade.php)
- [packages/Webkul/Core/src/Models/Channel.php](packages/Webkul/Core/src/Models/Channel.php)
- [packages/Webkul/Product/src/Models/ProductImage.php](packages/Webkul/Product/src/Models/ProductImage.php)
- [packages/Webkul/Product/src/Repositories/ProductImageRepository.php](packages/Webkul/Product/src/Repositories/ProductImageRepository.php)
- [packages/Webkul/Product/src/Repositories/ProductVideoRepository.php](packages/Webkul/Product/src/Repositories/ProductVideoRepository.php)

</details>



This page details the technical implementation of admin form interfaces for Bagisto's catalog system. These forms manage products, categories, attributes, and attribute families using a hybrid Blade-Vue architecture. The system features dynamic field rendering, complex Vue.js state management for product types (Configurable, Bundle, Grouped), and sophisticated drag-and-drop interfaces.

## Overview

Catalog management forms provide the primary interface for store administrators to define the structure and content of the product catalog.

| Form Entity | View Path | Key Vue Components | Data Handling |
|-----------|-------------|------------|--------------|
| **Products** | `catalog/products/edit.blade.php` | `v-product-variations`, `v-product-images` | Multi-tabbed, type-specific logic |
| **Categories** | `catalog/categories/edit.blade.php` | `v-description`, `x-admin::tree.view` | Hierarchical, locale-aware |
| **Attributes** | `catalog/attributes/edit.blade.php` | `v-edit-attributes`, `draggable` | EAV definition, swatch management |
| **Families** | `catalog/families/edit.blade.php` | `v-family-attributes` | Nested drag-and-drop groups |

### Common Architectural Patterns
All catalog forms utilize the following core patterns:
- **`x-admin::form` Wrapper**: A Blade component providing CSRF protection, method spoofing (PUT/DELETE), and standard layout [packages/Webkul/Admin/src/Resources/views/catalog/attributes/edit.blade.php:9-13]().
- **`view_render_event()`**: Strategic hooks (e.g., `.before`, `.after`, `.card.label.before`) allowing third-party packages to inject fields without modifying core files [packages/Webkul/Admin/src/Resources/views/catalog/attributes/edit.blade.php:6, 45, 57]().
- **Two-Column Responsive Layout**: A main content area (`flex-1`) and a sidebar for settings/accordions [packages/Webkul/Admin/src/Resources/views/catalog/categories/edit.blade.php:90-92]().

Sources: [packages/Webkul/Admin/src/Resources/views/catalog/attributes/edit.blade.php:1-100](), [packages/Webkul/Admin/src/Resources/views/catalog/categories/edit.blade.php:1-150]()

## Product Management Forms

Product forms are the most complex in the system, as they must adapt to different product types (Simple, Configurable, Bundle, Grouped, Downloadable).

### Type-Specific Form Injection
The product edit view dynamically includes sub-views based on the product type. This allows specialized logic for inventory, links, or variations.

```mermaid
graph TD
    ProductEdit["catalog/products/edit.blade.php"] --> BaseFields["Base Attributes<br/>(Name, SKU, Price)"]
    ProductEdit --> TypeLogic["Type-Specific Logic"]
    
    TypeLogic --> Configurable["types/configurable.blade.php"]
    TypeLogic --> Bundle["types/bundle.blade.php"]
    TypeLogic --> Grouped["types/grouped.blade.php"]
    TypeLogic --> Downloadable["types/downloadable.blade.php"]
    
    Configurable --> VVariations["v-product-variations"]
    Bundle --> VBundle["v-bundle-items"]
    Grouped --> VGrouped["v-grouped-items"]
```

#### Configurable Product Variations
Configurable products use the `v-product-variations` component to manage child products. It handles:
- **Mass Actions**: Updating prices or status for all variants at once [packages/Webkul/Admin/src/Resources/views/catalog/products/edit/types/configurable.blade.php:43-47]().
- **Variant Creation**: A modal interface (`variantCreateModal`) to select attributes (e.g., Size, Color) and generate new SKUs [packages/Webkul/Admin/src/Resources/views/catalog/products/edit/types/configurable.blade.php:101-145]().

#### Bundle and Grouped Items
- **Bundle Products**: Use `v-bundle-items` to manage options and products within those options.
- **Grouped Products**: Use `v-grouped-items` to associate simple products with a fixed quantity or sort order.
- **Product Search**: Both utilize the `x-admin::products.search` component to find and link existing products [packages/Webkul/Admin/src/Resources/views/components/products/search.blade.php:1-50]().

Sources: [packages/Webkul/Admin/src/Resources/views/catalog/products/edit/types/configurable.blade.php:1-160](), [packages/Webkul/Admin/src/Resources/views/components/products/search.blade.php:1-20]()

### Media Management (Images & Videos)
Bagisto uses dedicated Vue components for media handling within catalog forms.
- **Images**: Managed via `ProductImageRepository`. The form supports drag-and-drop sorting and asynchronous uploads [packages/Webkul/Product/src/Repositories/ProductImageRepository.php:1-50]().
- **Videos**: Handled via `ProductVideoRepository`, supporting external links (YouTube/Vimeo) or direct uploads [packages/Webkul/Product/src/Repositories/ProductVideoRepository.php:1-40]().

Sources: [packages/Webkul/Product/src/Models/ProductImage.php:1-20](), [packages/Webkul/Product/src/Repositories/ProductImageRepository.php:1-30]()

## Category Forms

Category forms manage hierarchical navigation and display settings.

### Tree View Integration
For parent category selection, the form uses `x-admin::tree.view`. This component renders a recursive radio/checkbox list of categories [packages/Webkul/Admin/src/Resources/views/catalog/categories/edit.blade.php:140-148]().

### Locale Switching
Category content (Name, Description, SEO) is locale-dependent. The `x-admin::dropdown` component acts as a locale switcher, passing the `locale` parameter to the controller to load the correct translations [packages/Webkul/Admin/src/Resources/views/catalog/categories/edit.blade.php:49-85]().

```mermaid
sequenceDiagram
    participant Admin as Admin User
    participant Switcher as Locale Switcher
    participant Controller as CategoryController
    participant Repo as CategoryRepository

    Admin->>Switcher: Select "French"
    Switcher->>Controller: GET /categories/edit/1?locale=fr
    Controller->>Repo: find(1)
    Repo->>Controller: Category Model (with 'fr' translations)
    Controller->>Admin: Render Edit View with 'fr' data
```

Sources: [packages/Webkul/Admin/src/Resources/views/catalog/categories/edit.blade.php:45-87](), [packages/Webkul/Admin/src/Resources/views/catalog/categories/create.blade.php:1-110]()

## Attribute and Family Forms

Attributes define the data points available for products, while Families group these attributes into logical structures.

### Attribute Option Management
For `select`, `multiselect`, and `checkbox` types, the attribute form includes a dynamic option manager:
- **Swatches**: Supports `dropdown`, `color`, and `image` swatch types [packages/Webkul/Admin/src/Resources/views/catalog/attributes/edit.blade.php:140-149]().
- **Draggable Options**: Uses `v-edit-attributes` to allow reordering of options which directly affects their display order on the frontend [packages/Webkul/Admin/src/Resources/views/catalog/attributes/edit.blade.php:39-42]().

### Attribute Family Organization
The Family form uses a two-column drag-and-drop interface to organize attributes into groups.
- **Groups**: Administrators can create new groups (e.g., "General", "Specifications") and assign them to either the main column or the sidebar [packages/Webkul/Admin/src/Resources/views/catalog/families/edit.blade.php:1-100]().
- **Nested Draggable**: Attributes are dragged from an "Unassigned" list into specific groups.

Sources: [packages/Webkul/Admin/src/Resources/views/catalog/attributes/edit.blade.php:104-150](), [packages/Webkul/Admin/src/Resources/views/catalog/attributes/create.blade.php:104-155]()

## Promotion and Marketing Forms

Marketing forms (Catalog Rules and Cart Rules) share the same UI patterns but focus on condition building.

### Condition Builder
Both `v-catalog-rule-create-form` and `v-cart-rule-create-form` implement a recursive condition builder:
- **Condition Types**: "All Conditions are True" or "Any Condition is True" [packages/Webkul/Admin/src/Resources/views/marketing/promotions/catalog-rules/create.blade.php:129-136]().
- **Condition Items**: Individual rows where admins select an attribute (e.g., Category, Price), an operator (e.g., is, is not), and a value [packages/Webkul/Admin/src/Resources/views/marketing/promotions/catalog-rules/create.blade.php:142-145]().

### Coupon Management
Cart rules include specific logic for coupon generation:
- **Auto-Generation**: A toggle to automatically generate unique coupon codes based on a prefix and suffix [packages/Webkul/Admin/src/Resources/views/marketing/promotions/cart-rules/edit.blade.php:146-150]().

Sources: [packages/Webkul/Admin/src/Resources/views/marketing/promotions/catalog-rules/create.blade.php:112-145](), [packages/Webkul/Admin/src/Resources/views/marketing/promotions/cart-rules/edit.blade.php:112-150]()

---

# Page: Attributes and Attribute Families

# Attributes and Attribute Families

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/Resources/views/catalog/attributes/create.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/attributes/create.blade.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/attributes/edit.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/attributes/edit.blade.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/families/create.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/families/create.blade.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/families/edit.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/families/edit.blade.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/products/edit/links.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/products/edit/links.blade.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/products/edit/price/group.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/products/edit/price/group.blade.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/products/edit/types/bundle.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/products/edit/types/bundle.blade.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/products/edit/types/configurable.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/products/edit/types/configurable.blade.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/products/edit/types/downloadable.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/products/edit/types/downloadable.blade.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/products/edit/types/grouped.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/products/edit/types/grouped.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/products/search.blade.php](packages/Webkul/Admin/src/Resources/views/components/products/search.blade.php)
- [packages/Webkul/Attribute/src/Database/Factories/AttributeFactory.php](packages/Webkul/Attribute/src/Database/Factories/AttributeFactory.php)
- [packages/Webkul/Attribute/src/Database/Factories/AttributeFamilyFactory.php](packages/Webkul/Attribute/src/Database/Factories/AttributeFamilyFactory.php)
- [packages/Webkul/Attribute/src/Database/Factories/AttributeOptionFactory.php](packages/Webkul/Attribute/src/Database/Factories/AttributeOptionFactory.php)
- [packages/Webkul/Attribute/src/Models/Attribute.php](packages/Webkul/Attribute/src/Models/Attribute.php)
- [packages/Webkul/Attribute/src/Models/AttributeFamily.php](packages/Webkul/Attribute/src/Models/AttributeFamily.php)
- [packages/Webkul/Attribute/src/Models/AttributeGroup.php](packages/Webkul/Attribute/src/Models/AttributeGroup.php)
- [packages/Webkul/Attribute/src/Models/AttributeOption.php](packages/Webkul/Attribute/src/Models/AttributeOption.php)
- [packages/Webkul/Attribute/src/Providers/AttributeServiceProvider.php](packages/Webkul/Attribute/src/Providers/AttributeServiceProvider.php)
- [packages/Webkul/Attribute/src/Repositories/AttributeGroupRepository.php](packages/Webkul/Attribute/src/Repositories/AttributeGroupRepository.php)
- [packages/Webkul/Attribute/src/Repositories/AttributeOptionRepository.php](packages/Webkul/Attribute/src/Repositories/AttributeOptionRepository.php)
- [packages/Webkul/Attribute/src/Repositories/AttributeRepository.php](packages/Webkul/Attribute/src/Repositories/AttributeRepository.php)
- [packages/Webkul/BookingProduct/src/Models/BookingProductEventTicket.php](packages/Webkul/BookingProduct/src/Models/BookingProductEventTicket.php)
- [packages/Webkul/BookingProduct/src/Providers/EventServiceProvider.php](packages/Webkul/BookingProduct/src/Providers/EventServiceProvider.php)
- [packages/Webkul/BookingProduct/src/Repositories/BookingProductEventTicketRepository.php](packages/Webkul/BookingProduct/src/Repositories/BookingProductEventTicketRepository.php)
- [packages/Webkul/CartRule/src/Listeners/Cart.php](packages/Webkul/CartRule/src/Listeners/Cart.php)
- [packages/Webkul/CartRule/src/Models/CartRule.php](packages/Webkul/CartRule/src/Models/CartRule.php)
- [packages/Webkul/CartRule/src/Providers/EventServiceProvider.php](packages/Webkul/CartRule/src/Providers/EventServiceProvider.php)
- [packages/Webkul/CartRule/src/Repositories/CartRuleCouponRepository.php](packages/Webkul/CartRule/src/Repositories/CartRuleCouponRepository.php)
- [packages/Webkul/Category/src/Database/Factories/CategoryFactory.php](packages/Webkul/Category/src/Database/Factories/CategoryFactory.php)
- [packages/Webkul/Category/src/Models/Category.php](packages/Webkul/Category/src/Models/Category.php)
- [packages/Webkul/Category/src/Repositories/CategoryRepository.php](packages/Webkul/Category/src/Repositories/CategoryRepository.php)
- [packages/Webkul/Core/src/Database/Factories/CartRuleCouponFactory.php](packages/Webkul/Core/src/Database/Factories/CartRuleCouponFactory.php)
- [packages/Webkul/Core/src/Database/Factories/CartRuleFactory.php](packages/Webkul/Core/src/Database/Factories/CartRuleFactory.php)
- [packages/Webkul/Core/src/Database/Factories/ChannelFactory.php](packages/Webkul/Core/src/Database/Factories/ChannelFactory.php)
- [packages/Webkul/Core/src/Database/Factories/ChannelTranslationFactory.php](packages/Webkul/Core/src/Database/Factories/ChannelTranslationFactory.php)
- [packages/Webkul/Core/src/Database/Factories/CurrencyFactory.php](packages/Webkul/Core/src/Database/Factories/CurrencyFactory.php)
- [packages/Webkul/Core/src/Database/Factories/LocaleFactory.php](packages/Webkul/Core/src/Database/Factories/LocaleFactory.php)
- [packages/Webkul/Core/src/Database/Factories/SubscriberListFactory.php](packages/Webkul/Core/src/Database/Factories/SubscriberListFactory.php)
- [packages/Webkul/Core/src/Models/ChannelTranslation.php](packages/Webkul/Core/src/Models/ChannelTranslation.php)
- [packages/Webkul/Customer/src/Models/CustomerGroup.php](packages/Webkul/Customer/src/Models/CustomerGroup.php)
- [packages/Webkul/Inventory/src/Database/Factories/InventorySourceFactory.php](packages/Webkul/Inventory/src/Database/Factories/InventorySourceFactory.php)
- [packages/Webkul/Inventory/src/Providers/InventoryServiceProvider.php](packages/Webkul/Inventory/src/Providers/InventoryServiceProvider.php)
- [packages/Webkul/Product/src/Database/Factories/ProductAttributeValueFactory.php](packages/Webkul/Product/src/Database/Factories/ProductAttributeValueFactory.php)
- [packages/Webkul/Product/src/Database/Factories/ProductFactory.php](packages/Webkul/Product/src/Database/Factories/ProductFactory.php)
- [packages/Webkul/Product/src/Database/Factories/ProductInventoryFactory.php](packages/Webkul/Product/src/Database/Factories/ProductInventoryFactory.php)
- [packages/Webkul/Product/src/Models/ProductInventory.php](packages/Webkul/Product/src/Models/ProductInventory.php)

</details>



## Purpose and Scope

This document describes Bagisto's **attribute system** and **attribute families**, which implement the Entity-Attribute-Value (EAV) pattern to provide flexible, extensible product data modeling. Attributes define the characteristics that products can have (e.g., name, description, price, color, size), while attribute families group related attributes together and determine which attributes are available for different product types.

---

## System Architecture

Bagisto uses a hierarchical model for organizing product attributes, connecting products to their data structure via families and groups.

### Data Hierarchy Diagram

```mermaid
graph TB
    Product["Product Model<br/>(Webkul\Product\Models\Product)"]
    Family["Attribute Family<br/>(Webkul\Attribute\Models\AttributeFamily)"]
    Group["Attribute Group<br/>(Webkul\Attribute\Models\AttributeGroup)"]
    Attribute["Attribute<br/>(Webkul\Attribute\Models\Attribute)"]
    Value["Product Attribute Value<br/>(Webkul\Product\Models\ProductAttributeValue)"]
    
    Product -->|"belongs to<br/>attribute_family_id"| Family
    Family -->|"hasMany"| Group
    Group -->|"belongsToMany<br/>(pivot)"| Attribute
    Product -->|"hasMany"| Value
    Attribute -->|"defines structure for"| Value
    
    Group -->|"layout property<br/>(column 1 or 2)"| Layout["Admin UI Layout<br/>Main or Sidebar"]
```

**Sources:** [packages/Webkul/Product/src/Models/Product.php:74-77](), [packages/Webkul/Admin/src/Resources/views/catalog/families/create.blade.php:35-41](), [packages/Webkul/Attribute/src/Models/Attribute.php:13-38]()

---

## Attribute Model

### Core Attribute Properties

The `Attribute` model defines the metadata for product fields.

| Property | Type | Purpose |
|----------|------|---------|
| `code` | string | Unique identifier (e.g., `sku`, `color`) |
| `type` | string | Data type (text, select, price, etc.) |
| `admin_name` | string | Label used in the Admin Panel |
| `is_required` | boolean | Validation: Field must be present |
| `is_unique` | boolean | Validation: Value must be unique across products |
| `value_per_locale` | boolean | Enables translation for this attribute |
| `value_per_channel` | boolean | Enables different values per store channel |
| `is_filterable` | boolean | Enables usage in Layered Navigation |
| `is_configurable` | boolean | Allows attribute to define variants |
| `swatch_type` | string | Visual type (dropdown, color, image) |

**Sources:** [packages/Webkul/Attribute/src/Models/Attribute.php:19-38](), [packages/Webkul/Attribute/src/Repositories/AttributeRepository.php:125-149]()

### Attribute Types and Storage Mapping

Bagisto maps attribute types to specific database columns in the `product_attribute_values` table via the `$attributeTypeFields` property.

| Attribute Type | Storage Column | UI Component |
|----------------|----------------|--------------|
| `text` | `text_value` | `<x-admin::form.control-group.control type="text">` |
| `textarea` | `text_value` | TinyMCE (if `enable_wysiwyg` is true) |
| `price` | `float_value` | Currency-formatted input |
| `boolean` | `boolean_value` | Switch/Toggle |
| `select` | `integer_value` | Dropdown or Swatch |
| `multiselect` | `text_value` | Multi-select dropdown |
| `datetime` | `datetime_value` | Flatpickr DateTime |
| `date` | `date_value` | Flatpickr Date |
| `image` / `file` | `text_value` | File Uploader (path stored as string) |

**Sources:** [packages/Webkul/Attribute/src/Models/Attribute.php:45-57](), [packages/Webkul/Attribute/src/Models/Attribute.php:82-85]()

---

## Attribute Families and Groups

### Organization Logic

An **Attribute Family** (`AttributeFamily`) acts as a template. It organizes attributes into **Attribute Groups** (`AttributeGroup`), which dictate the layout of the product edit form.

```mermaid
graph LR
    subgraph "Admin UI Space"
        MainCol["Main Column (Column 1)"]
        SideCol["Sidebar (Column 2)"]
    end

    subgraph "Code Entity Space"
        Family["AttributeFamily Model"]
        GroupA["AttributeGroup (column=1)"]
        GroupB["AttributeGroup (column=2)"]
        Attr1["Attribute: Name"]
        Attr2["Attribute: Price"]
        Attr3["Attribute: Status"]
    end

    Family --> GroupA
    Family --> GroupB
    GroupA --> Attr1
    GroupA --> Attr2
    GroupB --> Attr3

    GroupA -.-> MainCol
    GroupB -.-> SideCol
```

**Sources:** [packages/Webkul/Admin/src/Resources/views/catalog/families/create.blade.php:142-156](), [packages/Webkul/Admin/src/Resources/views/catalog/families/edit.blade.php:158-170]()

### Admin Implementation

The management of families uses a Vue-based drag-and-drop interface.
- **Create:** `admin.catalog.families.create` view uses `v-family-attributes` component.
- **Edit:** `admin.catalog.families.edit` allows reordering groups and moving attributes between columns.

**Sources:** [packages/Webkul/Admin/src/Resources/views/catalog/families/create.blade.php:38-40](), [packages/Webkul/Admin/src/Resources/views/catalog/families/edit.blade.php:44-46]()

---

## Entity-Attribute-Value (EAV) Resolution

### Data Flow for Attribute Retrieval

When a developer accesses `$product->name`, the `Product` model resolves the value through a specific hierarchy of channel and locale context.

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Product as "Product Model"
    participant EAV as "product_attribute_values"

    App->>Product: $product->attribute_code
    Product->>Product: getAttribute('attribute_code')
    Product->>Product: getCustomAttributeValue(attribute)
    
    Note over Product, EAV: Resolution Logic
    Product->>EAV: Query by product_id & attribute_id
    
    alt is_value_per_channel & is_value_per_locale
        EAV-->>Product: Match channel AND locale
    else is_value_per_channel
        EAV-->>Product: Match channel
    else is_value_per_locale
        EAV-->>Product: Match locale
    else Global
        EAV-->>Product: Match (null channel/locale)
    end

    Product-->>App: Return specific column value (e.g. text_value)
```

**Sources:** [packages/Webkul/Product/src/Models/Product.php:385-404](), [packages/Webkul/Product/src/Models/Product.php:426-482]()

### Fallback Mechanism
If a value is not found for the current locale/channel, Bagisto follows a fallback chain:
1. Current Channel + Current Locale.
2. Default Channel + Default Locale (via `core()->getDefaultLocaleCodeFromDefaultChannel()`).
3. Attribute's `default_value` defined in the `attributes` table.

**Sources:** [packages/Webkul/Product/src/Models/Product.php:440-481](), [packages/Webkul/Attribute/src/Models/Attribute.php:31]()

---

## Specialized Attribute Handling

### Attribute Options and Swatches
Attributes of type `select`, `multiselect`, and `checkbox` require predefined options stored in `AttributeOption`.
- **Swatches:** Can be `color` (hex code) or `image` (file path).
- **Translations:** Labels for options are localized in `attribute_option_translations`.

**Sources:** [packages/Webkul/Attribute/src/Models/Attribute.php:62-65](), [packages/Webkul/Admin/src/Resources/views/catalog/attributes/edit.blade.php:137-151]()

### Super Attributes (Configurable Products)
Configurable products use "Super Attributes" to define variations. 
- Only attributes where `is_configurable` is true can be used.
- These attributes must be of type `select`.

**Sources:** [packages/Webkul/Admin/src/Resources/views/catalog/products/edit/types/configurable.blade.php:111-144](), [packages/Webkul/Attribute/src/Repositories/AttributeRepository.php:127-129]()

### Filterable Attributes in Categories
Categories can define a subset of attributes to be used for sidebar filtering (Layered Navigation).
- The `CategoryRepository` manages the synchronization of these attributes via the `category_filterable_attributes` pivot table.

**Sources:** [packages/Webkul/Category/src/Models/Category.php:72-82](), [packages/Webkul/Category/src/Repositories/CategoryRepository.php:97-99]()

---

## Key Repository Methods

| Class | Method | Description |
|-------|--------|-------------|
| `AttributeRepository` | `create(array $data)` | Validates input and creates attribute with its options. |
| `AttributeRepository` | `validateUserInput($data)` | Logic to reset flags (e.g., non-select types cannot be filterable). |
| `AttributeRepository` | `getFilterableAttributes()` | Returns attributes where `is_filterable` is true. |
| `CategoryRepository` | `update(array $data, $id)` | Syncs `filterableAttributes` for a specific category. |

**Sources:** [packages/Webkul/Attribute/src/Repositories/AttributeRepository.php:46-69](), [packages/Webkul/Attribute/src/Repositories/AttributeRepository.php:125-149](), [packages/Webkul/Category/src/Repositories/CategoryRepository.php:111-128]()

---

# Page: Cart and Checkout System

# Cart and Checkout System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Checkout/src/Cart.php](packages/Webkul/Checkout/src/Cart.php)
- [packages/Webkul/Checkout/src/Database/Factories/CartShippingRateFactory.php](packages/Webkul/Checkout/src/Database/Factories/CartShippingRateFactory.php)
- [packages/Webkul/Checkout/src/Models/CartShippingRate.php](packages/Webkul/Checkout/src/Models/CartShippingRate.php)
- [packages/Webkul/Shop/src/Http/Controllers/CartController.php](packages/Webkul/Shop/src/Http/Controllers/CartController.php)
- [packages/Webkul/Shop/src/Http/Controllers/OnepageController.php](packages/Webkul/Shop/src/Http/Controllers/OnepageController.php)

</details>



The Cart and Checkout System manages the shopping cart lifecycle and the transition from selection to order placement. It handles product preparation, session-to-database persistence, complex tax calculations, shipping/payment method orchestration, and the final order creation through a one-page checkout flow.

For product-specific cart logic, see [Product System](#5). For post-checkout document generation (Invoices, Shipments), see [Sales Management](#7).

## System Overview

The system is centered around the `Cart` facade which acts as a singleton service layer, orchestrating repositories for items, addresses, and payments while interacting with the Tax and Shipping engines.

```mermaid
graph TB
    subgraph "Cart Service Layer"
        CartFacade["Cart Facade<br/>Webkul\Checkout\Cart"]
        CartRepo["CartRepository"]
        ItemRepo["CartItemRepository"]
    end
    
    subgraph "Checkout Orchestration"
        Onepage["OnepageController<br/>Webkul\Shop\Http\Controllers\OnepageController"]
        MagicAI["MagicAI Facade<br/>Checkout Message Generation"]
    end
    
    subgraph "Calculation Engines"
        Tax["Tax Facade<br/>Tax Calculation Logic"]
        Shipping["Shipping Facade<br/>Rate Management"]
    end

    subgraph "Data Persistence"
        CartModel["Cart Model"]
        CartItem["CartItem Model"]
        CartAddress["CartAddress Model"]
        CartShipping["CartShippingRate Model<br/>Webkul\Checkout\Models\CartShippingRate"]
    end

    CartFacade --> CartRepo
    CartFacade --> ItemRepo
    CartFacade --> Tax
    CartFacade --> Shipping
    
    Onepage --> CartFacade
    Onepage --> MagicAI
    
    CartRepo --> CartModel
    ItemRepo --> CartItem
    CartModel --> CartAddress
    CartAddress --> CartShipping
```

**Sources:** [packages/Webkul/Checkout/src/Cart.php:23-62](), [packages/Webkul/Shop/src/Http/Controllers/OnepageController.php:12-15](), [packages/Webkul/Checkout/src/Models/CartShippingRate.php:11-36]()

## Component Deep Dives

The system is divided into four specialized areas, detailed in the following child pages:

### [Cart Implementation](#6.1)
This section covers the core `Cart` service logic. It explains how `initCart()` resolves the active cart from session or database [packages/Webkul/Checkout/src/Cart.php:67-81](), the `mergeCart()` logic used when a guest logs in [packages/Webkul/Checkout/src/Cart.php:208-251](), and the `collectTotals()` pipeline that synchronizes sub-totals, taxes, and discounts [packages/Webkul/Checkout/src/Cart.php:824-918]().

### [Discount System](#6.2)
Bagisto supports both Catalog Rules (applied at the product level) and Cart Rules (applied at checkout). This system manages coupon validation, fixed vs. percentage discounts, and complex "Buy X Get Y" actions. It integrates directly into the `collectTotals()` process via the `CartCoupons` trait.

### [Checkout Process](#6.3)
The `OnepageController` manages the multi-step checkout flow. It includes guards to prevent suspended accounts from checking out [packages/Webkul/Shop/src/Http/Controllers/OnepageController.php:40-44]() and ensures guest checkout permissions are respected [packages/Webkul/Shop/src/Http/Controllers/OnepageController.php:30-35](). It also leverages `MagicAI` to generate personalized post-purchase messages on the success page [packages/Webkul/Shop/src/Http/Controllers/OnepageController.php:83-91]().

### [Tax Calculation](#6.4)
The tax engine supports calculation based on three primary origins: `shipping_origin`, `billing_address`, or `shipping_address` [packages/Webkul/Checkout/src/Cart.php:33-45](). It handles both inclusive and exclusive tax display and calculates rates per-item based on the assigned `TaxCategory` [packages/Webkul/Checkout/src/Cart.php:986-1010]().

## Key Code Entities

| Entity | Role | File Path |
|--------|------|-----------|
| `Cart` Service | Primary API for cart manipulation (add, remove, total) | [packages/Webkul/Checkout/src/Cart.php]() |
| `OnepageController` | Orchestrates the checkout UI and order submission | [packages/Webkul/Shop/src/Http/Controllers/OnepageController.php]() |
| `CartShippingRate` | Stores calculated rates for selected shipping methods | [packages/Webkul/Checkout/src/Models/CartShippingRate.php]() |
| `CartRepository` | Handles database persistence for the `checkout_carts` table | [packages/Webkul/Checkout/src/Repositories/CartRepository.php]() |

## Data Relationships

The `Cart` model acts as the root for all checkout-related data. A single cart can have multiple items, two addresses (billing/shipping), and associated shipping rates.

```mermaid
classDiagram
    class Cart {
        +int id
        +bool is_active
        +string cart_currency_code
        +initCart()
        +collectTotals()
    }
    class CartItem {
        +int cart_id
        +int product_id
        +decimal price
        +int quantity
    }
    class CartAddress {
        +int cart_id
        +string address_type
        +string first_name
    }
    class CartShippingRate {
        +int cart_address_id
        +string carrier
        +decimal price
    }
    
    Cart "1" -- "*" CartItem : contains
    Cart "1" -- "1..2" CartAddress : has
    CartAddress "1" -- "*" CartShippingRate : provides
```

**Sources:** [packages/Webkul/Checkout/src/Cart.php:52-62](), [packages/Webkul/Checkout/src/Models/CartShippingRate.php:41-45](), [packages/Webkul/Checkout/src/Database/Factories/CartShippingRateFactory.php:20-29]()

---

# Page: Cart Implementation

# Cart Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/CartRule/src/Helpers/CartRule.php](packages/Webkul/CartRule/src/Helpers/CartRule.php)
- [packages/Webkul/Checkout/src/Cart.php](packages/Webkul/Checkout/src/Cart.php)
- [packages/Webkul/Checkout/src/Database/Factories/CartShippingRateFactory.php](packages/Webkul/Checkout/src/Database/Factories/CartShippingRateFactory.php)
- [packages/Webkul/Checkout/src/Models/CartShippingRate.php](packages/Webkul/Checkout/src/Models/CartShippingRate.php)
- [packages/Webkul/Checkout/src/Providers/CheckoutServiceProvider.php](packages/Webkul/Checkout/src/Providers/CheckoutServiceProvider.php)
- [packages/Webkul/Core/src/Acl.php](packages/Webkul/Core/src/Acl.php)
- [packages/Webkul/Core/src/Acl/AclItem.php](packages/Webkul/Core/src/Acl/AclItem.php)
- [packages/Webkul/Core/src/Facades/Acl.php](packages/Webkul/Core/src/Facades/Acl.php)
- [packages/Webkul/Payment/src/Providers/PaymentServiceProvider.php](packages/Webkul/Payment/src/Providers/PaymentServiceProvider.php)
- [packages/Webkul/Paypal/src/Providers/PaypalServiceProvider.php](packages/Webkul/Paypal/src/Providers/PaypalServiceProvider.php)
- [packages/Webkul/Sales/src/Providers/SalesServiceProvider.php](packages/Webkul/Sales/src/Providers/SalesServiceProvider.php)
- [packages/Webkul/Shipping/src/Providers/ShippingServiceProvider.php](packages/Webkul/Shipping/src/Providers/ShippingServiceProvider.php)
- [packages/Webkul/Shop/src/Http/Controllers/CartController.php](packages/Webkul/Shop/src/Http/Controllers/CartController.php)
- [packages/Webkul/Shop/src/Http/Controllers/OnepageController.php](packages/Webkul/Shop/src/Http/Controllers/OnepageController.php)
- [packages/Webkul/Tax/src/Providers/TaxServiceProvider.php](packages/Webkul/Tax/src/Providers/TaxServiceProvider.php)
- [packages/Webkul/Theme/src/Http/helpers.php](packages/Webkul/Theme/src/Http/helpers.php)
- [packages/Webkul/Theme/src/Providers/ThemeServiceProvider.php](packages/Webkul/Theme/src/Providers/ThemeServiceProvider.php)
- [packages/Webkul/Theme/src/ViewRenderEventManager.php](packages/Webkul/Theme/src/ViewRenderEventManager.php)
- [packages/Webkul/User/src/Http/helpers.php](packages/Webkul/User/src/Http/helpers.php)
- [packages/Webkul/User/src/Providers/UserServiceProvider.php](packages/Webkul/User/src/Providers/UserServiceProvider.php)

</details>



## Purpose and Scope

This document describes the shopping cart implementation in Bagisto, focusing on the cart lifecycle, product addition/removal, item management, and validation logic. The `Cart` class [packages/Webkul/Checkout/src/Cart.php:23-24]() serves as the central service for all cart operations.

For discount calculation and coupon application, see [Discount System](6.2). For checkout flow and order placement, see [Checkout Process](6.3). For tax calculation details, see [Tax Calculation](6.4).

---

## Cart Lifecycle

### Initialization and Storage Strategy

Bagisto maintains carts differently based on user authentication status. Guest carts are stored in the session, while authenticated customer carts persist in the database.

**Cart Initialization Flow**

```mermaid
flowchart TD
    A["Cart::initCart()"] --> B{"Customer authenticated?"}
    B -->|Yes| C["Query CartRepository<br/>customer_id + is_active=1"]
    B -->|No| D{"session()->has('cart')?"}
    D -->|Yes| E["Load cart by session ID"]
    D -->|No| F["No cart initialized"]
    C --> G["Set $this->cart instance"]
    E --> G
    G --> H["Cart ready for operations"]
```

Sources: [packages/Webkul/Checkout/src/Cart.php:67-81]()

The `initCart()` method is called on class construction [packages/Webkul/Checkout/src/Cart.php:61]() and can be manually invoked to reinitialize the cart for a specific customer.

### Cart Creation

When a product is added and no cart exists, `createCart()` initializes a new cart instance with channel and currency information:

| Field | Guest Cart | Customer Cart |
|-------|-----------|---------------|
| `is_guest` | 1 | 0 |
| `customer_id` | NULL | Customer ID |
| `customer_email` | NULL | Customer email |
| `channel_id` | `core()->getCurrentChannel()->id` | `core()->getCurrentChannel()->id` |
| `cart_currency_code` | `core()->getCurrentCurrencyCode()` | `core()->getCurrentCurrencyCode()` |
| `base_currency_code` | `core()->getBaseCurrencyCode()` | `core()->getBaseCurrencyCode()` |

For guest carts, a minimal `stdClass` object with the cart ID is stored in the session [packages/Webkul/Checkout/src/Cart.php:106-109](). For customer carts, the `customer_id` field associates the cart with the user [packages/Webkul/Checkout/src/Cart.php:136-143]().

Sources: [packages/Webkul/Checkout/src/Cart.php:123-151]()

### Cart State Management

```mermaid
stateDiagram-v2
    [*] --> Uninitialized
    Uninitialized --> Active: createCart()
    Active --> Active: addProduct() / updateItems()
    Active --> Inactive: deActivateCart()
    Inactive --> Active: activateCart(cartId)
    Active --> [*]: removeCart()
    
    note right of Active
        is_active = 1
        Stored in session (guest)
        or database (customer)
    end note
    
    note right of Inactive
        is_active = 0
        Preserved in database
        Session cleared
    end note
```

Sources: [packages/Webkul/Checkout/src/Cart.php:178-203]()

The `is_active` flag distinguishes the current active cart from historical or abandoned carts. Only one active cart exists per customer at any time.

### Guest-to-Customer Cart Merging

When a guest user logs in, `mergeCart()` consolidates the session cart with any existing customer cart:

```mermaid
flowchart TD
    A["Cart::mergeCart($customer)"] --> B{"Customer has<br/>existing active cart?"}
    B -->|No| C["Update guest cart record"]
    C --> D["Set customer_id,<br/>is_guest=0"]
    D --> E["session()->forget('cart')"]
    B -->|Yes| F["Iterate guestCart->items"]
    F --> G["Cart::addProduct() to<br/>customer cart"]
    G --> H["Cart::collectTotals()"]
    H --> I["Cart::removeCart($guestCart)"]
    I --> E
```

Sources: [packages/Webkul/Checkout/src/Cart.php:208-251]()

The merge operation attempts to add each guest cart item to the customer cart, silently catching exceptions for items that cannot be added (e.g., out of stock) [packages/Webkul/Checkout/src/Cart.php:241-245]().

---

## Cart Database Structure

The cart system uses multiple related tables:

| Table | Purpose | Key Columns |
|-------|---------|-------------|
| `cart` | Main cart record | `id`, `customer_id`, `is_guest`, `is_active`, `channel_id`, `grand_total`, `sub_total`, `tax_total`, `discount_amount`, `shipping_method`, `coupon_code` |
| `cart_items` | Individual products in cart | `id`, `cart_id`, `product_id`, `parent_id`, `quantity`, `price`, `total`, `tax_amount`, `discount_amount`, `additional` (JSON) |
| `cart_addresses` | Billing/shipping addresses | `id`, `cart_id`, `address_type`, `first_name`, `last_name`, `email`, `city`, `country`, `use_for_shipping` |
| `cart_payment` | Selected payment method | `id`, `cart_id`, `method`, `method_title` |
| `cart_shipping_rates` | Available shipping rates | `id`, `cart_address_id`, `carrier`, `method`, `price`, `base_price` |

The `cart_items.additional` JSON column stores product-type-specific data such as configurable options or bundle selections. The `cart_items.parent_id` field links child items (e.g., bundle components) to their parent items.

Sources: [packages/Webkul/Checkout/src/Cart.php:1-1302]()

---

## Adding Products to Cart

### Product Type Delegation

Product addition relies on polymorphic behavior. Each product type implements `prepareForCart()` to validate options and prepare cart item data.

**Add Product Flow**

```mermaid
flowchart TD
    A["Cart::addProduct($product, $data)"] --> B["Event::dispatch('checkout.cart.add.before')"]
    B --> C{"Cart exists?"}
    C -->|No| D["Cart::createCart()"]
    C -->|Yes| E["$product->getTypeInstance()<br/>->prepareForCart($data)"]
    D --> E
    E --> F{"Validation result?"}
    F -->|String error| G["Throw Exception"]
    F -->|Array of cart products| H["Process each cart product"]
    H --> I["Cart::getItemByProduct()"]
    I --> J{"Matching item exists?"}
    J -->|No| K["CartItemRepository::create()"]
    J -->|Yes| L{"Different parent_id?"}
    L -->|Yes| K
    L -->|No| M["CartItemRepository::update()<br/>increment quantity"]
    K --> N["Store parent item reference"]
    M --> N
    N --> O{"More cart products?"}
    O -->|Yes| H
    O -->|No| P["Cart::collectTotals()"]
    P --> Q["Event::dispatch('checkout.cart.add.after')"]
```

Sources: [packages/Webkul/Checkout/src/Cart.php:256-312]()

The `prepareForCart()` method on product types (see [Product Types and Polymorphism](5.1)) performs:
- Option validation (required options present).
- Inventory checks via `haveSufficientQuantity()`.
- Price calculation.
- Parent-child item preparation.

### Item Comparison and Deduplication

Before creating a new cart item, `getItemByProduct()` searches for an existing item with matching options:

```mermaid
flowchart TD
    A["Cart::getItemByProduct($data, $parentData)"] --> B["Iterate $cart->all_items"]
    B --> C["$item->getTypeInstance()<br/>->compareOptions($data)"]
    C --> D{"Options match?"}
    D -->|No| E{"More items?"}
    E -->|Yes| B
    E -->|No| F["Return null"]
    D -->|Yes| G{"Has parent_id?"}
    G -->|No| H{"Item has no parent?"}
    H -->|Yes| I["Return item"]
    H -->|No| E
    G -->|Yes| J["parent->compareOptions()<br/>with $parentData"]
    J --> K{"Parent options match?"}
    K -->|Yes| I
    K -->|No| E
```

Sources: [packages/Webkul/Checkout/src/Cart.php:389-409]()

### Parent-Child Item Relationships

Complex product types create hierarchical cart items:

```mermaid
graph TD
    subgraph "Bundle Product"
        PARENT["Parent Item<br/>Bundle Product<br/>parent_id = NULL"]
        CHILD1["Child Item 1<br/>Simple Product<br/>parent_id = parent.id"]
        CHILD2["Child Item 2<br/>Simple Product<br/>parent_id = parent.id"]
        PARENT --> CHILD1
        PARENT --> CHILD2
    end
    
    subgraph "Configurable Product"
        CONFIGPARENT["Parent Item<br/>Configurable Product<br/>parent_id = NULL"]
        CONFIGCHILD["Child Item<br/>Simple Variant<br/>parent_id = parent.id"]
        CONFIGPARENT --> CONFIGCHILD
    end
```

Sources: [packages/Webkul/Checkout/src/Cart.php:277-304]()

---

## Updating and Removing Items

### Quantity Updates

The `updateItems()` method processes batch updates from the cart page:

```mermaid
flowchart TD
    A["Cart::updateItems($data)"] --> B["Iterate $data['qty']"]
    B --> C["Find item by itemId"]
    C --> D{"Item exists?"}
    D -->|No| E{"More items?"}
    D -->|Yes| G{"Product active?"}
    G -->|No| H["Throw Exception"]
    G -->|Yes| I{"Qty <= 0?"}
    I -->|Yes| J["Cart::removeItem($itemId)"]
    I -->|No| L["Set item->quantity"]
    L --> M["Cart::isItemHaveQuantity()"]
    M --> N{"Sufficient inventory?"}
    N -->|No| O["Throw Exception"]
    N -->|Yes| P["Update item: quantity, total,<br/>total_incl_tax, total_weight"]
    P --> E
    E -->|No| F["Cart::collectTotals()"]
```

Sources: [packages/Webkul/Checkout/src/Cart.php:337-384]()

### Item Removal

Item removal triggers shipping rate recalculation and dispatches events:

```php
// packages/Webkul/Checkout/src/Cart.php:317-332
public function removeItem(int $itemId): bool
{
    Event::dispatch('checkout.cart.delete.before', $itemId);
    
    Shipping::removeAllShippingRates();
    
    $result = $this->cartItemRepository->delete($itemId);
    
    Event::dispatch('checkout.cart.delete.after', $itemId);
    
    return $result;
}
```

Sources: [packages/Webkul/Checkout/src/Cart.php:317-332]()

---

## Validation and Error Handling

### Cart Validation Pipeline

The `hasError()` and `getErrors()` methods enforce business rules before checkout:

| Error Code | Condition |
|------------|-----------|
| `CART_NOT_FOUND` | No cart exists. |
| `INSUFFICIENT_QUANTITY` | One or more items exceed available inventory. |
| `MINIMUM_ORDER_AMOUNT` | Cart subtotal below minimum threshold. |

Sources: [packages/Webkul/Checkout/src/Cart.php:724-759]()

### Minimum Order Amount Calculation

The minimum order amount validation considers configuration flags for tax and discount inclusion:

```mermaid
flowchart TD
    A["Cart::getOrderAmount()"] --> B["Start with cart->sub_total"]
    B --> C{"Include tax?"}
    C -->|Yes| D["Add cart->tax_total"]
    C -->|No| E{"Include discount?"}
    D --> E
    E -->|Yes| F["Subtract cart->discount_amount"]
    E -->|No| G["Return final amount"]
    F --> G
```

Sources: [packages/Webkul/Checkout/src/Cart.php:764-781]()

### Inventory Validation

The `isItemsHaveSufficientQuantity()` method delegates to each item's product type:

```php
// packages/Webkul/Checkout/src/Cart.php:798-819
public function isItemsHaveSufficientQuantity(): bool
{
    foreach ($this->cart->items as $item) {
        if (! $this->isItemHaveQuantity($item)) {
            return false;
        }
    }
    return true;
}
```

Sources: [packages/Webkul/Checkout/src/Cart.php:798-819]()

---

## Total Calculation Overview

The `collectTotals()` method orchestrates the calculation of all cart amounts:

```mermaid
flowchart TD
    A["Cart::collectTotals()"] --> B["Cart::validateItems()"]
    B --> C{"Cart valid?"}
    C -->|No| D["refreshCart()"]
    C -->|Yes| E["Event::dispatch('checkout.cart.collect.totals.before')"]
    E --> F["Cart::calculateItemsTax()"]
    F --> G["Cart::calculateShippingTax()"]
    G --> H["Accumulate totals:<br/>sub_total, tax_total,<br/>discount_amount"]
    H --> I["Calculate grand_total"]
    I --> J["Save Cart record"]
    J --> K["Event::dispatch('checkout.cart.collect.totals.after')"]
```

Sources: [packages/Webkul/Checkout/src/Cart.php:824-918]()

Detailed tax and discount calculation logic is documented in:
- [Tax Calculation](6.4) for `calculateItemsTax()`.
- [Discount System](6.2) for discount application via `CartRule` helper [packages/Webkul/CartRule/src/Helpers/CartRule.php:55-97]().

---

## Key Class Methods Reference

| Method | Purpose | File |
|--------|---------|------|
| `initCart()` | Initialize cart from session or DB | [packages/Webkul/Checkout/src/Cart.php:67]() |
| `mergeCart()` | Merge guest cart into customer cart | [packages/Webkul/Checkout/src/Cart.php:208]() |
| `addProduct()` | Add product to cart with validation | [packages/Webkul/Checkout/src/Cart.php:256]() |
| `updateItems()` | Batch update item quantities | [packages/Webkul/Checkout/src/Cart.php:337]() |
| `removeItem()` | Remove item and clear shipping rates | [packages/Webkul/Checkout/src/Cart.php:317]() |
| `collectTotals()` | Recalculate all cart totals | [packages/Webkul/Checkout/src/Cart.php:824]() |
| `validateItems()` | Validate items are still purchasable | [packages/Webkul/Checkout/src/Cart.php:923]() |
| `moveToCart()` | Move wishlist item to cart | [packages/Webkul/Checkout/src/Cart.php:630]() |
| `setCouponCode()` | Apply coupon code to cart | [packages/Webkul/Checkout/src/Cart.php:610]() |

Sources: [packages/Webkul/Checkout/src/Cart.php:1-1302]()

---

# Page: Discount System

# Discount System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Attribute/src/Repositories/AttributeFamilyRepository.php](packages/Webkul/Attribute/src/Repositories/AttributeFamilyRepository.php)
- [packages/Webkul/CMS/src/Database/Migrations/2019_07_30_153530_create_cms_pages_table.php](packages/Webkul/CMS/src/Database/Migrations/2019_07_30_153530_create_cms_pages_table.php)
- [packages/Webkul/CMS/src/Repositories/PageRepository.php](packages/Webkul/CMS/src/Repositories/PageRepository.php)
- [packages/Webkul/CartRule/src/Repositories/CartRuleRepository.php](packages/Webkul/CartRule/src/Repositories/CartRuleRepository.php)
- [packages/Webkul/CatalogRule/src/Repositories/CatalogRuleRepository.php](packages/Webkul/CatalogRule/src/Repositories/CatalogRuleRepository.php)
- [packages/Webkul/Checkout/src/Cart.php](packages/Webkul/Checkout/src/Cart.php)
- [packages/Webkul/Checkout/src/Database/Factories/CartShippingRateFactory.php](packages/Webkul/Checkout/src/Database/Factories/CartShippingRateFactory.php)
- [packages/Webkul/Checkout/src/Models/CartShippingRate.php](packages/Webkul/Checkout/src/Models/CartShippingRate.php)
- [packages/Webkul/Core/src/Repositories/ChannelRepository.php](packages/Webkul/Core/src/Repositories/ChannelRepository.php)
- [packages/Webkul/Marketing/src/Console/Commands/EmailsCommand.php](packages/Webkul/Marketing/src/Console/Commands/EmailsCommand.php)
- [packages/Webkul/Marketing/src/Helpers/Campaign.php](packages/Webkul/Marketing/src/Helpers/Campaign.php)
- [packages/Webkul/Marketing/src/Repositories/CampaignRepository.php](packages/Webkul/Marketing/src/Repositories/CampaignRepository.php)
- [packages/Webkul/Marketing/src/Repositories/EventRepository.php](packages/Webkul/Marketing/src/Repositories/EventRepository.php)
- [packages/Webkul/Marketing/src/Repositories/TemplateRepository.php](packages/Webkul/Marketing/src/Repositories/TemplateRepository.php)
- [packages/Webkul/Product/src/Repositories/ProductAttributeValueRepository.php](packages/Webkul/Product/src/Repositories/ProductAttributeValueRepository.php)
- [packages/Webkul/Shop/src/Http/Controllers/CartController.php](packages/Webkul/Shop/src/Http/Controllers/CartController.php)
- [packages/Webkul/Shop/src/Http/Controllers/CompareController.php](packages/Webkul/Shop/src/Http/Controllers/CompareController.php)
- [packages/Webkul/Shop/src/Http/Controllers/OnepageController.php](packages/Webkul/Shop/src/Http/Controllers/OnepageController.php)
- [packages/Webkul/Shop/src/Http/Resources/CompareItemResource.php](packages/Webkul/Shop/src/Http/Resources/CompareItemResource.php)

</details>



## Purpose and Scope

The Discount System in Bagisto provides promotional pricing capabilities through two complementary mechanisms: **Cart Rules** and **Catalog Rules**. Cart Rules apply discounts at checkout time based on cart conditions and optional coupon codes, while Catalog Rules automatically adjust product prices based on customer groups, channels, and date ranges.

This document covers rule definition, condition evaluation, action types, coupon management, and integration with cart total calculations.

---

## System Architecture

The discount system consists of two parallel rule engines that apply discounts at different stages of the purchase flow:

### Discount Flow Diagram
```mermaid
graph TB
    subgraph "Rule Definition Space"
        CARTRULE_REPO["CartRuleRepository<br/>packages/Webkul/CartRule/src/Repositories/CartRuleRepository.php"]
        CATRULE_REPO["CatalogRuleRepository<br/>packages/Webkul/CatalogRule/src/Repositories/CatalogRuleRepository.php"]
    end
    
    subgraph "Cart Rules Flow (Checkout Space)"
        COUPON["Coupon Code<br/>Cart::setCouponCode"]
        CARTCOND["Cart Conditions<br/>getConditionAttributes()"]
        CARTACTION["Cart Actions<br/>by_percent, by_fixed, cart_fixed, buy_x_get_y"]
        CARTDISCOUNT["Cart Item Discounts<br/>cart_items.discount_amount"]
    end
    
    subgraph "Catalog Rules Flow (Product Space)"
        CATCOND["Product Conditions<br/>getConditionAttributes()"]
        CATACTION["Catalog Actions<br/>by_percent, by_fixed"]
        PRODPRICE["Product Price Adjustment<br/>Applied to ProductFlat/Price Index"]
    end
    
    subgraph "Calculation Space"
        COLLECTTOTALS["Cart::collectTotals<br/>Line 824-918"]
        ITEMDISCOUNT["Item Discount Aggregation<br/>Line 859-860"]
        SHIPDISCOUNT["Shipping Discount<br/>Line 894-895"]
        GRANDTOTAL["Grand Total Calculation<br/>Line 878-909"]
    end
    
    CARTRULE_REPO --> CARTCOND
    CARTCOND --> CARTACTION
    CARTACTION --> CARTDISCOUNT
    
    CATRULE_REPO --> CATCOND
    CATCOND --> CATACTION
    CATACTION --> PRODPRICE
    
    CARTDISCOUNT --> ITEMDISCOUNT
    PRODPRICE --> COLLECTTOTALS
    ITEMDISCOUNT --> COLLECTTOTALS
    SHIPDISCOUNT --> COLLECTTOTALS
    COLLECTTOTALS --> GRANDTOTAL
```

**Sources:** [packages/Webkul/Checkout/src/Cart.php:824-918](), [packages/Webkul/CartRule/src/Repositories/CartRuleRepository.php:17-45](), [packages/Webkul/CatalogRule/src/Repositories/CatalogRuleRepository.php:14-38]()

---

## Cart Rules System

### Rule Definition and Repository

Cart Rules are managed via the `CartRuleRepository`. When a rule is created or updated, the repository handles the synchronization of channels, customer groups, and coupon generation logic.

- **Creation**: `CartRuleRepository::create()` syncs `channels` and `customer_groups`. If `coupon_type` is specific and not auto-generated, it creates a primary coupon in `CartRuleCouponRepository` [packages/Webkul/CartRule/src/Repositories/CartRuleRepository.php:51-80]().
- **Update**: `CartRuleRepository::update()` manages existing coupons, deleting them if the coupon type changes to "No Coupon" or updating them if settings change [packages/Webkul/CartRule/src/Repositories/CartRuleRepository.php:88-146]().

### Condition System

Cart Rules support dynamic conditions based on cart attributes. The `getConditionAttributes()` method defines the available fields for evaluation:

| Attribute Key | Type | Label |
|---------------|------|-------|
| `cart\|base_sub_total` | price | Subtotal |
| `cart\|items_qty` | integer | Total Items Qty |
| `cart\|payment_method` | select | Payment Method |
| `cart\|shipping_method` | select | Shipping Method |
| `cart\|postcode` | text | Shipping Postcode |
| `cart\|state` | select | Shipping State |
| `cart\|country` | select | Shipping Country |

**Sources:** [packages/Webkul/CartRule/src/Repositories/CartRuleRepository.php:153-190]()

### Action Types

| Action Type | Code | Description |
|-------------|------|-------------|
| Percent of Product Price | `by_percent` | Applies percentage discount per item. |
| Fixed Amount | `by_fixed` | Applies fixed amount discount per item. |
| Fixed Amount for Whole Cart | `cart_fixed` | Applies fixed discount to the entire cart subtotal. |
| Buy X Get Y Free | `buy_x_get_y` | Buy X quantity, get Y quantity free. |

---

## Catalog Rules System

### Rule Definition and Repository

Catalog Rules are managed via `CatalogRuleRepository`. Unlike Cart Rules, these are applied at the product level before the item is added to the cart.

- **Data Transformation**: The repository uses `transformFormData()` to sanitize dates and status [packages/Webkul/CatalogRule/src/Repositories/CatalogRuleRepository.php:82-91]().
- **Relationships**: Rules are scoped to specific `channels` and `customer_groups` [packages/Webkul/CatalogRule/src/Repositories/CatalogRuleRepository.php:45-77]().

### Product Conditions

Catalog Rules evaluate product attributes. The `getConditionAttributes()` method dynamically fetches attributes from the `AttributeRepository`, excluding non-comparable types like `textarea`, `image`, or `file` [packages/Webkul/CatalogRule/src/Repositories/CatalogRuleRepository.php:98-142]().

Special attribute handling includes:
- **Categories**: Uses `CategoryRepository::getCategoryTree()` [packages/Webkul/CatalogRule/src/Repositories/CatalogRuleRepository.php:109]().
- **Attribute Families**: Fetches all families for selection [packages/Webkul/CatalogRule/src/Repositories/CatalogRuleRepository.php:114]().
- **Tax Categories**: Integrates `TaxCategoryRepository` [packages/Webkul/CatalogRule/src/Repositories/CatalogRuleRepository.php:122]().
- **RMA Rules**: Integrates `RMARuleRepository` [packages/Webkul/CatalogRule/src/Repositories/CatalogRuleRepository.php:124]().

---

## Discount Calculation Flow

The `Cart::collectTotals()` method is the central point for aggregating discounts and calculating the final payable amount.

### Total Calculation Logic
1. **Reset Totals**: Subtotal, discount, and tax amounts are initialized to 0 [packages/Webkul/Checkout/src/Cart.php:845-854]().
2. **Item Loop**: Iterates through all cart items to aggregate `discount_amount` and `base_discount_amount` [packages/Webkul/Checkout/src/Cart.php:858-860]().
3. **Grand Total Calculation**: Calculates the grand total by subtracting the aggregate discount from the subtotal and adding taxes [packages/Webkul/Checkout/src/Cart.php:878-879]().
4. **Shipping Discounts**: If shipping rates have discounts, they are subtracted from the grand total [packages/Webkul/Checkout/src/Cart.php:894-895]().

### Mapping Code Entities to System Concepts
```mermaid
classDiagram
    class Cart {
        +collectTotals()
        +setCouponCode(code)
    }
    class CartRuleRepository {
        +getConditionAttributes()
        +create(data)
    }
    class CatalogRuleRepository {
        +getConditionAttributes()
        +transformFormData(data)
    }
    class CartItem {
        +discount_amount
        +base_discount_amount
    }
    class CartShippingRate {
        +discount_amount
        +base_discount_amount
    }

    Cart "1" -- "*" CartItem : contains
    Cart "1" -- "*" CartShippingRate : has
    CartRuleRepository ..> Cart : applies discounts to
    CatalogRuleRepository ..> CartItem : influences price of
```

**Sources:** [packages/Webkul/Checkout/src/Cart.php:824-918](), [packages/Webkul/Checkout/src/Models/CartShippingRate.php:20-36](), [packages/Webkul/CartRule/src/Repositories/CartRuleRepository.php:17-45]()

---

## Coupon Management

Bagisto supports both single manual coupons and bulk auto-generated coupons.

- **Manual Coupons**: Stored directly via the `CartRuleRepository` during rule creation if `use_auto_generation` is false [packages/Webkul/CartRule/src/Repositories/CartRuleRepository.php:67-77]().
- **Auto-Generated Coupons**: Handled via `CartRuleCouponRepository`. The `CartRuleRepository::update()` method ensures that if a rule switches from auto-generation to manual, old generated coupons are managed appropriately [packages/Webkul/CartRule/src/Repositories/CartRuleRepository.php:108-142]().
- **Usage Tracking**: Rules track `usage_limit` and `usage_per_customer` to prevent promotional abuse [packages/Webkul/CartRule/src/Repositories/CartRuleRepository.php:118-119]().

---

## Shipping Discounts

Discounts can also be applied to shipping methods. The `CartShippingRate` model contains specific fields for this purpose:

| Field | Description |
|-------|-------------|
| `discount_amount` | The discount applied to the shipping price in the cart currency. |
| `base_discount_amount` | The discount applied to the shipping price in the base currency. |

These are aggregated into the cart totals during the `collectTotals()` process [packages/Webkul/Checkout/src/Cart.php:894-895]().

**Sources:** [packages/Webkul/Checkout/src/Models/CartShippingRate.php:20-36](), [packages/Webkul/Checkout/src/Cart.php:894-895]()

---

# Page: Checkout Process

# Checkout Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Checkout/src/Cart.php](packages/Webkul/Checkout/src/Cart.php)
- [packages/Webkul/Checkout/src/Database/Factories/CartShippingRateFactory.php](packages/Webkul/Checkout/src/Database/Factories/CartShippingRateFactory.php)
- [packages/Webkul/Checkout/src/Models/CartShippingRate.php](packages/Webkul/Checkout/src/Models/CartShippingRate.php)
- [packages/Webkul/Shop/src/Http/Controllers/API/OnepageController.php](packages/Webkul/Shop/src/Http/Controllers/API/OnepageController.php)
- [packages/Webkul/Shop/src/Http/Controllers/CartController.php](packages/Webkul/Shop/src/Http/Controllers/CartController.php)
- [packages/Webkul/Shop/src/Http/Controllers/OnepageController.php](packages/Webkul/Shop/src/Http/Controllers/OnepageController.php)
- [packages/Webkul/Shop/src/Resources/views/checkout/cart/summary.blade.php](packages/Webkul/Shop/src/Resources/views/checkout/cart/summary.blade.php)
- [packages/Webkul/Shop/src/Resources/views/checkout/onepage/address.blade.php](packages/Webkul/Shop/src/Resources/views/checkout/onepage/address.blade.php)
- [packages/Webkul/Shop/src/Resources/views/checkout/onepage/index.blade.php](packages/Webkul/Shop/src/Resources/views/checkout/onepage/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/checkout/onepage/payment.blade.php](packages/Webkul/Shop/src/Resources/views/checkout/onepage/payment.blade.php)
- [packages/Webkul/Shop/src/Resources/views/checkout/onepage/shipping.blade.php](packages/Webkul/Shop/src/Resources/views/checkout/onepage/shipping.blade.php)
- [packages/Webkul/Shop/src/Resources/views/checkout/onepage/summary.blade.php](packages/Webkul/Shop/src/Resources/views/checkout/onepage/summary.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/shimmer/checkout/onepage/index.blade.php](packages/Webkul/Shop/src/Resources/views/components/shimmer/checkout/onepage/index.blade.php)

</details>



## Purpose and Scope

This document covers the checkout process implementation in Bagisto, detailing the multi-step flow from cart validation through order placement. The checkout system is implemented through the `OnepageController` and uses the `Cart` facade to manage addresses, shipping methods, payment methods, and order finalization.

For cart item management and discount calculations, see page 6.1. For tax calculation details, see page 6.4. For order lifecycle after checkout, see page 7.1.

## Checkout Architecture Overview

The checkout process centers around the `OnepageController` which orchestrates the multi-step checkout flow using the `Cart` facade service. The frontend is powered by a Vue.js application `v-checkout` which interacts with API endpoints to progress through steps.

### Title: Checkout System Component Architecture

```mermaid
graph TB
    subgraph "HTTP Layer (Shop)"
        CartController["CartController<br/>packages/Webkul/Shop/src/Http/Controllers/CartController.php<br/>index()"]
        OnepageController["OnepageController<br/>packages/Webkul/Shop/src/Http/Controllers/OnepageController.php<br/>index(), success()"]
        APIOnepageController["API\OnepageController<br/>packages/Webkul/Shop/src/Http/Controllers/API/OnepageController.php<br/>storeAddress(), storeOrder()"]
    end
    
    subgraph "Facade Layer"
        CartFacade["Cart Facade<br/>Webkul\Checkout\Facades\Cart"]
        PaymentFacade["Payment Facade<br/>Webkul\Payment\Facades\Payment"]
    end
    
    subgraph "Service Layer"
        CartService["Cart Service<br/>packages/Webkul/Checkout/src/Cart.php<br/>saveAddresses(), saveShippingMethod()<br/>savePaymentMethod(), collectTotals()"]
    end
    
    subgraph "Repository Layer"
        CartRepo["CartRepository"]
        OrderRepo["OrderRepository<br/>create()"]
        CartAddressRepo["CartAddressRepository"]
    end
    
    subgraph "Database Models"
        Cart["Cart Model<br/>carts table"]
        CartAddress["CartAddress Model<br/>cart_addresses table"]
        CartPayment["CartPayment Model<br/>cart_payment table"]
        CartShippingRate["CartShippingRate Model<br/>cart_shipping_rates table"]
    end
    
    OnepageController --> CartFacade
    APIOnepageController --> CartFacade
    APIOnepageController --> OrderRepo
    CartFacade --> CartService
    
    CartService --> CartRepo
    CartService --> CartAddressRepo
    
    CartRepo --> Cart
    Cart --> CartPayment
    Cart --> CartShippingRate
```

**Sources:** [packages/Webkul/Checkout/src/Cart.php:23-62](), [packages/Webkul/Shop/src/Http/Controllers/OnepageController.php:12-70](), [packages/Webkul/Shop/src/Http/Controllers/API/OnepageController.php:17-42](), [packages/Webkul/Checkout/src/Models/CartShippingRate.php:11-36]()

## Checkout Flow Process

The checkout flow is managed by `OnepageController::index()` which performs initial security and configuration guards before rendering the `shop::checkout.onepage.index` view.

### Title: One-Page Checkout Flow with Validation Gates

```mermaid
graph TD
    Start["GET /checkout/onepage<br/>OnepageController::index()"]
    
    subgraph "Pre-Checkout Guards"
        CheckConfig["Check sales.checkout.shopping_cart.cart_page"]
        CheckGuest["Check allow_guest_checkout"]
        CheckSuspended["Check customer->is_suspended"]
        CheckCartErrors["Cart::hasError()"]
        CheckDownloadable["Check cart->hasDownloadableItems()"]
    end
    
    subgraph "Vue.js v-checkout Steps"
        StepAddress["Step 1: Address<br/>API: storeAddress()"]
        StepShipping["Step 2: Shipping<br/>API: storeShippingMethod()"]
        StepPayment["Step 3: Payment<br/>API: storePaymentMethod()"]
        StepReview["Step 4: Review & Summary<br/>API: summary()"]
    end
    
    subgraph "Order Placement"
        PlaceOrder["API: storeOrder()"]
        ValidateOrder["APIOnepageController::validateOrder()"]
        CreateOrder["OrderRepository::create()"]
        Deactivate["Cart::deActivateCart()"]
        Success["Redirect to /success<br/>OnepageController::success()"]
    end
    
    Start --> CheckConfig
    CheckConfig -->|Enabled| CheckGuest
    CheckGuest -->|Not allowed & Guest| RedirectLogin["Redirect Login"]
    CheckGuest -->|Allowed| CheckSuspended
    CheckSuspended -->|Suspended| RedirectCart["Redirect Cart"]
    CheckSuspended -->|Active| CheckCartErrors
    CheckCartErrors -->|Valid| CheckDownloadable
    CheckDownloadable -->|Valid| StepAddress
    
    StepAddress --> StepShipping
    StepShipping --> StepPayment
    StepPayment --> StepReview
    StepReview --> PlaceOrder
    
    PlaceOrder --> ValidateOrder
    ValidateOrder --> CreateOrder
    CreateOrder --> Deactivate
    Deactivate --> Success
```

**Sources:** [packages/Webkul/Shop/src/Http/Controllers/OnepageController.php:19-70](), [packages/Webkul/Shop/src/Http/Controllers/API/OnepageController.php:42-87](), [packages/Webkul/Shop/src/Http/Controllers/API/OnepageController.php:148-199](), [packages/Webkul/Shop/src/Resources/views/checkout/onepage/index.blade.php:138-176]()

## Cart Service Checkout Methods

The `Cart` class ([packages/Webkul/Checkout/src/Cart.php]()) provides methods for managing the checkout state. These are typically invoked by the `API\OnepageController`.

### Address Management

| Method | Parameters | Purpose |
|--------|------------|---------|
| `saveAddresses()` | `array $data` | Saves both billing and shipping addresses, handles `use_for_shipping` logic. |
| `updateOrCreateBillingAddress()` | `array $data` | Persists billing info to `cart_addresses` table. |
| `updateOrCreateShippingAddress()` | `array $data` | Persists shipping info; clones billing if `use_for_shipping` is true. |

### Shipping and Payment Selection

| Method | Parameters | Purpose |
|--------|------------|---------|
| `saveShippingMethod()` | `string $method` | Validates method via `Shipping` facade and saves to cart. |
| `savePaymentMethod()` | `array $data` | Stores selected payment method in `cart_payment` table. |
| `collectTotals()` | None | Recalculates subtotal, tax, shipping, and grand total. |

**Sources:** [packages/Webkul/Checkout/src/Cart.php:414-423](), [packages/Webkul/Checkout/src/Cart.php:551-565](), [packages/Webkul/Checkout/src/Cart.php:587-605](), [packages/Webkul/Checkout/src/Cart.php:824-918]()

## Frontend Implementation (Vue.js)

The checkout UI is a single-page application built with Vue components.

- **`v-checkout`**: The root component managing state (`currentStep`, `cart`, `shippingMethods`, `paymentMethods`). [packages/Webkul/Shop/src/Resources/views/checkout/onepage/index.blade.php:138-176]()
- **`v-shipping-methods`**: Handles selection and persistence of shipping rates. [packages/Webkul/Shop/src/Resources/views/checkout/onepage/shipping.blade.php:90-127]()
- **`v-payment-methods`**: Handles selection of payment gateways (e.g., PayPal, Stripe, COD). [packages/Webkul/Shop/src/Resources/views/checkout/onepage/payment.blade.php:115-154]()
- **Summary Component**: Displays items, subtotal, taxes, and final grand total. [packages/Webkul/Shop/src/Resources/views/checkout/onepage/summary.blade.php:1-54]()

### Title: Frontend Step Transition Logic

```mermaid
graph LR
    subgraph "Vue Events"
        StepForward["@processing='stepForward'"]
        StepProcessed["@processed='stepProcessed'"]
    end

    subgraph "API Triggers"
        AddrStore["storeAddress()"]
        ShipStore["storeShippingMethod()"]
        PayStore["storePaymentMethod()"]
    end

    AddrStore --> StepForward
    StepForward --> ShipStore
    ShipStore --> StepProcessed
    StepProcessed --> PayStore
```

**Sources:** [packages/Webkul/Shop/src/Resources/views/checkout/onepage/index.blade.php:87-100](), [packages/Webkul/Shop/src/Resources/views/checkout/onepage/shipping.blade.php:104-124](), [packages/Webkul/Shop/src/Resources/views/checkout/onepage/payment.blade.php:129-152]()

## Order Placement and Success

Order placement is the final step where the cart is converted into a permanent sales record.

### Validation Before Placement
The `validateOrder()` function in `API\OnepageController` checks:
1. Account status (suspended/inactive). [packages/Webkul/Shop/src/Http/Controllers/API/OnepageController.php:212-224]()
2. Minimum order amount requirements. [packages/Webkul/Shop/src/Http/Controllers/API/OnepageController.php:226-228]()
3. Presence of required addresses and methods. [packages/Webkul/Shop/src/Http/Controllers/API/OnepageController.php:230-246]()

### Order Creation
1. `OrderRepository::create($data)` is called with cart data. [packages/Webkul/Shop/src/Http/Controllers/API/OnepageController.php:179]()
2. `Cart::deActivateCart()` marks the cart as inactive. [packages/Webkul/Shop/src/Http/Controllers/API/OnepageController.php:191]()
3. The `order_id` is flashed to the session for the success page. [packages/Webkul/Shop/src/Http/Controllers/API/OnepageController.php:193]()

### MagicAI Success Message
The success page ([packages/Webkul/Shop/src/Http/Controllers/OnepageController.php:77-94]()) integrates with MagicAI to generate personalized messages.
- **Check**: Verifies if `magic_ai.storefront_features.checkout_message.enabled` is true. [packages/Webkul/Shop/src/Http/Controllers/OnepageController.php:83-86]()
- **Action**: Calls `MagicAI::checkoutMessage($order)` to generate content. [packages/Webkul/Shop/src/Http/Controllers/OnepageController.php:88]()

**Sources:** [packages/Webkul/Shop/src/Http/Controllers/API/OnepageController.php:148-199](), [packages/Webkul/Shop/src/Http/Controllers/OnepageController.php:77-94](), [packages/Webkul/Checkout/src/Cart.php:190-203]()

## Summary of Integration Points

| Feature | Code Entity | File Path |
|---------|-------------|-----------|
| **Address Form** | `v-checkout-template` | [packages/Webkul/Shop/src/Resources/views/checkout/onepage/index.blade.php:88]() |
| **Shipping Methods** | `v-shipping-methods` | [packages/Webkul/Shop/src/Resources/views/checkout/onepage/shipping.blade.php:3]() |
| **Payment Methods** | `v-payment-methods` | [packages/Webkul/Shop/src/Resources/views/checkout/onepage/payment.blade.php:3]() |
| **Coupon Application** | `shop::checkout.coupon` | [packages/Webkul/Shop/src/Resources/views/checkout/onepage/summary.blade.php:130]() |
| **Success Page** | `OnepageController@success` | [packages/Webkul/Shop/src/Http/Controllers/OnepageController.php:77]() |
| **AI Message** | `MagicAI::checkoutMessage` | [packages/Webkul/Shop/src/Http/Controllers/OnepageController.php:88]() |

**Sources:** [packages/Webkul/Shop/src/Resources/views/checkout/onepage/index.blade.php:87-100](), [packages/Webkul/Shop/src/Http/Controllers/OnepageController.php:77-94]()

---

# Page: Tax Calculation

# Tax Calculation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Checkout/src/Cart.php](packages/Webkul/Checkout/src/Cart.php)
- [packages/Webkul/Checkout/src/Database/Factories/CartShippingRateFactory.php](packages/Webkul/Checkout/src/Database/Factories/CartShippingRateFactory.php)
- [packages/Webkul/Checkout/src/Models/CartShippingRate.php](packages/Webkul/Checkout/src/Models/CartShippingRate.php)
- [packages/Webkul/Shipping/src/Carriers/AbstractShipping.php](packages/Webkul/Shipping/src/Carriers/AbstractShipping.php)
- [packages/Webkul/Shipping/src/Carriers/FlatRate.php](packages/Webkul/Shipping/src/Carriers/FlatRate.php)
- [packages/Webkul/Shipping/src/Carriers/Free.php](packages/Webkul/Shipping/src/Carriers/Free.php)
- [packages/Webkul/Shipping/src/Config/carriers.php](packages/Webkul/Shipping/src/Config/carriers.php)
- [packages/Webkul/Shipping/src/Shipping.php](packages/Webkul/Shipping/src/Shipping.php)
- [packages/Webkul/Shop/src/Http/Controllers/CartController.php](packages/Webkul/Shop/src/Http/Controllers/CartController.php)
- [packages/Webkul/Shop/src/Http/Controllers/OnepageController.php](packages/Webkul/Shop/src/Http/Controllers/OnepageController.php)
- [packages/Webkul/Shop/src/Resources/views/customers/account/orders/pdf.blade.php](packages/Webkul/Shop/src/Resources/views/customers/account/orders/pdf.blade.php)

</details>



## Purpose and Scope

This document explains the tax calculation system in Bagisto, which computes taxes for cart items and shipping during the checkout process. Tax calculation considers multiple factors including tax categories, customer address, product configuration, and whether taxes are inclusive or exclusive of the displayed price.

For information about the overall cart and checkout process, see [Cart Implementation](#6.1). For discount application, see [Discount System](#6.2). For the complete checkout flow, see [Checkout Process](#6.3).

---

## Tax Calculation Overview

Tax calculation in Bagisto is a multi-phase process that occurs during `Cart::collectTotals()`. The system supports address-based tax calculation with three possible address sources, handles both inclusive and exclusive tax pricing, and applies different tax rates based on product and shipping tax categories.

```mermaid
graph TB
    subgraph "Tax Calculation Entry Points"
        CT[Cart::collectTotals]
        CIT[Cart::calculateItemsTax]
        CST[Cart::calculateShippingTax]
    end
    
    subgraph "Configuration Sources"
        BASEON["sales.taxes.calculation.based_on<br/>Address Selection"]
        INCL["Tax::isInclusiveTaxProductPrices<br/>Inclusive/Exclusive"]
        ITEMCAT["sales.taxes.categories.product<br/>Default Item Tax Category"]
        SHIPCAT["sales.taxes.categories.shipping<br/>Shipping Tax Category"]
    end
    
    subgraph "Address Resolution"
        SHIPORIGIN["TAX_CALCULATION_BASED_ON_SHIPPING_ORIGIN<br/>Tax::getShippingOriginAddress"]
        BILLADDR["TAX_CALCULATION_BASED_ON_BILLING_ADDRESS<br/>cart.billing_address"]
        SHIPADDR["TAX_CALCULATION_BASED_ON_SHIPPING_ADDRESS<br/>cart.shipping_address"]
        CUSTDEF["customer.default_address<br/>Fallback"]
        TAXDEF["Tax::getDefaultAddress<br/>Final Fallback"]
    end
    
    subgraph "Tax Application"
        TAXFACADE["Tax::isTaxApplicableInCurrentAddress<br/>Rate Matching"]
        CALCINC["Inclusive Tax Formula<br/>(total * rate) / (100 + rate)"]
        CALCEXC["Exclusive Tax Formula<br/>(total * rate) / 100"]
    end
    
    CT --> CIT
    CT --> CST
    
    CIT --> BASEON
    CIT --> ITEMCAT
    CST --> SHIPCAT
    
    BASEON --> SHIPORIGIN
    BASEON --> BILLADDR
    BASEON --> SHIPADDR
    SHIPORIGIN --> CUSTDEF
    BILLADDR --> CUSTDEF
    SHIPADDR --> CUSTDEF
    CUSTDEF --> TAXDEF
    
    CIT --> TAXFACADE
    CST --> TAXFACADE
    TAXFACADE --> INCL
    INCL --> CALCINC
    INCL --> CALCEXC
```

**Sources:** [packages/Webkul/Checkout/src/Cart.php:824-918](), [packages/Webkul/Checkout/src/Cart.php:986-1096](), [packages/Webkul/Checkout/src/Cart.php:1101-1179]()

---

## Tax Calculation Configuration

### Address-Based Calculation

The `Cart` class defines three constants that control where tax is calculated based on address:

| Constant | Value | Description |
|----------|-------|-------------|
| `TAX_CALCULATION_BASED_ON_SHIPPING_ORIGIN` | `'shipping_origin'` | Use store's shipping origin address |
| `TAX_CALCULATION_BASED_ON_BILLING_ADDRESS` | `'billing_address'` | Use customer's billing address |
| `TAX_CALCULATION_BASED_ON_SHIPPING_ADDRESS` | `'shipping_address'` | Use customer's shipping address |

The active mode is retrieved from configuration: `core()->getConfigData('sales.taxes.calculation.based_on')`

**Sources:** [packages/Webkul/Checkout/src/Cart.php:34-45]()

### Tax Categories

Tax categories define which tax rates apply to products and shipping:

| Configuration Key | Purpose | Default Behavior |
|-------------------|---------|------------------|
| `sales.taxes.categories.product` | Default tax category for products | Falls back if product has no category |
| `sales.taxes.categories.shipping` | Tax category for shipping charges | Required for shipping tax calculation |

**Sources:** [packages/Webkul/Checkout/src/Cart.php:1004-1005](), [packages/Webkul/Checkout/src/Cart.php:1113-1115]()

### Inclusive vs Exclusive Tax

The system supports two tax pricing models:

- **Inclusive Tax**: Tax is already included in the displayed price. The system extracts the tax amount from the total.
- **Exclusive Tax**: Tax is added on top of the displayed price. The system adds the tax amount to the total.

This is determined by calling `Tax::isInclusiveTaxProductPrices()` for items and `Tax::isInclusiveTaxShippingPrice()` for shipping.

**Sources:** [packages/Webkul/Checkout/src/Cart.php:947-951](), [packages/Webkul/Checkout/src/Cart.php:1055-1079](), [packages/Webkul/Checkout/src/Cart.php:1150-1173]()

---

## Tax Calculation Flow

Tax calculation occurs as part of the `Cart::collectTotals()` method, which is the central totals aggregation process:

```mermaid
sequenceDiagram
    participant Client
    participant Cart
    participant CartItem
    participant Tax
    participant TaxCategoryRepo
    
    Client->>Cart: collectTotals()
    Note over Cart: validateItems() first
    
    Cart->>Cart: calculateItemsTax()
    loop For each cart item
        Cart->>CartItem: Get tax_category_id
        alt Item has tax_category_id
            Note over Cart: Use item's category
        else Product has tax_category_id
            Note over Cart: Use product's category
        else
            Cart->>Config: Get default category
        end
        
        Cart->>TaxCategoryRepo: find(taxCategoryId)
        Cart->>Cart: Resolve address based on config
        Cart->>Tax: isTaxApplicableInCurrentAddress(category, address, callback)
        
        alt Tax rate found
            Tax->>Cart: Execute callback with rate
            Cart->>Cart: Calculate tax (inclusive or exclusive)
            Cart->>CartItem: Update tax fields
        else No rate found
            Cart->>CartItem: Set price_incl_tax = price
        end
    end
    
    Cart->>Cart: calculateShippingTax()
    alt Shipping rate exists and has tax category
        Cart->>TaxCategoryRepo: find(taxCategoryId)
        Cart->>Cart: Resolve address
        Cart->>Tax: isTaxApplicableInCurrentAddress(category, address, callback)
        Cart->>Cart: Calculate shipping tax
    end
    
    Cart->>Cart: refreshCart()
    Cart->>Cart: Aggregate totals from items + shipping
    Cart->>Cart: Round and save totals
```

**Sources:** [packages/Webkul/Checkout/src/Cart.php:824-918](), [packages/Webkul/Checkout/src/Cart.php:837-841]()

---

## Address Resolution for Tax

The address used for tax calculation follows a cascading resolution strategy:

```mermaid
graph TD
    START["Start: Determine Tax Address"]
    
    CONFIG{"Check config:<br/>based_on"}
    
    ORIGIN["Use Tax::getShippingOriginAddress()"]
    
    SHIPCHECK{"Item stockable?"}
    SHIPUSE["Use cart.shipping_address"]
    BILLUSE1["Use cart.billing_address"]
    
    BILLUSE2["Use cart.billing_address"]
    
    NULLCHECK{"Address is null?"}
    
    CUSTCHECK{"Customer exists?"}
    CUSTADDR["Use customer.default_address"]
    
    DEFADDR["Use Tax::getDefaultAddress()"]
    
    DONE["Address Resolved"]
    
    START --> CONFIG
    CONFIG -->|shipping_origin| ORIGIN
    CONFIG -->|shipping_address| SHIPCHECK
    CONFIG -->|billing_address| BILLUSE2
    
    SHIPCHECK -->|Yes| SHIPUSE
    SHIPCHECK -->|No| BILLUSE1
    
    ORIGIN --> NULLCHECK
    SHIPUSE --> NULLCHECK
    BILLUSE1 --> NULLCHECK
    BILLUSE2 --> NULLCHECK
    
    NULLCHECK -->|Yes| CUSTCHECK
    NULLCHECK -->|No| DONE
    
    CUSTCHECK -->|Yes| CUSTADDR
    CUSTCHECK -->|No| DEFADDR
    
    CUSTADDR --> DONE
    DEFADDR --> DONE
```

### Address Resolution Logic for Items

For cart items, the address resolution follows this logic:

1. **If `based_on` = `'shipping_origin'`**: Use `Tax::getShippingOriginAddress()`
2. **If `based_on` = `'shipping_address'`**:
   - For stockable items: Use `cart->shipping_address`
   - For non-stockable items: Use `cart->billing_address`
3. **If `based_on` = `'billing_address'`**: Use `cart->billing_address`
4. **Fallback 1**: If address is null and customer exists, use customer's default address
5. **Fallback 2**: If still null, use `Tax::getDefaultAddress()`

**Sources:** [packages/Webkul/Checkout/src/Cart.php:1019-1042]()

### Address Resolution Logic for Shipping

Shipping tax uses a similar but slightly different resolution:

1. **If `based_on` = `'shipping_origin'`**: Use `Tax::getShippingOriginAddress()`
2. **If `based_on` = `'shipping_address'`** and cart has stockable items: Use `cart->shipping_address`
3. **If `based_on` = `'billing_address'`**: Use `cart->billing_address`
4. **Fallback 1**: If address is null and customer exists, use customer's default address
5. **Fallback 2**: If still null, use `Tax::getDefaultAddress()`

**Sources:** [packages/Webkul/Checkout/src/Cart.php:1119-1141]()

---

## Item Tax Calculation

### Tax Category Assignment

Each cart item needs a tax category to determine applicable tax rates:

```mermaid
graph LR
    ITEM["Cart Item"]
    
    ITEMCAT{"item.tax_category_id<br/>set?"}
    USEITEM["Use item.tax_category_id"]
    
    PRODCAT{"product.tax_category_id<br/>set?"}
    USEPROD["Use product.tax_category_id"]
    
    CONFCAT["Get config:<br/>sales.taxes.categories.product"]
    
    SKIP["Skip tax calculation"]
    
    LOOKUP["TaxCategoryRepository::find()"]
    CALC["Calculate Tax"]
    
    ITEM --> ITEMCAT
    ITEMCAT -->|Yes| USEITEM
    ITEMCAT -->|No| PRODCAT
    
    PRODCAT -->|Yes| USEPROD
    PRODCAT -->|No| CONFCAT
    
    USEITEM --> LOOKUP
    USEPROD --> LOOKUP
    CONFCAT --> LOOKUP
    
    CONFCAT -->|Empty| SKIP
    LOOKUP -->|Not found| SKIP
    LOOKUP -->|Found| CALC
```

**Sources:** [packages/Webkul/Checkout/src/Cart.php:996-1017]()

### Tax Rate Matching

Once the tax category and address are determined, the system uses the `Tax` facade to find applicable rates:

```php
Tax::isTaxApplicableInCurrentAddress($taxCategory, $address, function ($rate) use ($item, $taxCategoryId) {
    // Callback executed if a matching rate is found
    $item->applied_tax_rate = $rate->identifier;
    $item->tax_category_id = $taxCategoryId;
    $item->tax_percent = $rate->tax_rate;
    // ... calculate tax amounts
});
```

**Sources:** [packages/Webkul/Checkout/src/Cart.php:1048-1080]()

### Inclusive Tax Calculation

When prices include tax (`Tax::isInclusiveTaxProductPrices()` returns true):

| Field | Formula | Description |
|-------|---------|-------------|
| `tax_amount` | `(total_incl_tax * rate) / (100 + rate)` | Extract tax from inclusive price |
| `base_tax_amount` | `(base_total_incl_tax * rate) / (100 + rate)` | Base currency tax |
| `total` | `total_incl_tax - tax_amount` | Price excluding tax |
| `base_total` | `base_total_incl_tax - base_tax_amount` | Base currency total excluding tax |
| `price` | `total / quantity` | Per-unit price excluding tax |
| `base_price` | `base_total / quantity` | Base currency per-unit price |

**Sources:** [packages/Webkul/Checkout/src/Cart.php:1055-1066]()

### Exclusive Tax Calculation

When tax is added on top of prices (`Tax::isInclusiveTaxProductPrices()` returns false):

| Field | Formula | Description |
|-------|---------|-------------|
| `tax_amount` | `(total * rate) / 100` | Tax added to price |
| `base_tax_amount` | `(base_total * rate) / 100` | Base currency tax |
| `total_incl_tax` | `total + tax_amount` | Price including tax |
| `base_total_incl_tax` | `base_total + base_tax_amount` | Base currency total including tax |
| `price_incl_tax` | `price + (tax_amount / quantity)` | Per-unit price including tax |
| `base_price_incl_tax` | `base_price + (base_tax_amount / quantity)` | Base currency per-unit price including tax |

**Sources:** [packages/Webkul/Checkout/src/Cart.php:1067-1079]()

### No Tax Scenario

If no matching tax rate is found, the system sets inclusive and exclusive prices equal:

```
item.price_incl_tax = item.price
item.base_price_incl_tax = item.base_price
item.total_incl_tax = item.total
item.base_total_incl_tax = item.base_total
```

**Sources:** [packages/Webkul/Checkout/src/Cart.php:1082-1088]()

---

## Shipping Tax Calculation

Shipping tax calculation follows a similar process to item tax but operates on the `CartShippingRate` model:

```mermaid
graph TB
    START["calculateShippingTax()"]
    
    RATECHK{"selected_shipping_rate<br/>exists?"}
    RETURN1["Return early"]
    
    CATCHK{"Shipping tax category<br/>configured?"}
    RETURN2["Return early"]
    
    FINDCAT["TaxCategoryRepository::find<br/>(taxCategoryId)"]
    
    RESOLVEADDR["Resolve address<br/>(based_on config)"]
    
    TAXCHK["Tax::isTaxApplicableInCurrentAddress<br/>(taxCategory, address, callback)"]
    
    INCLCHK{"Tax::isInclusiveTaxShippingPrice()"}
    
    CALCINC["Inclusive Formula:<br/>tax = (price_incl_tax * rate) / (100 + rate)<br/>price = price_incl_tax - tax"]
    
    CALCEXC["Exclusive Formula:<br/>tax = (price * rate) / 100<br/>price_incl_tax = price + tax"]
    
    SAVE["Update CartShippingRate<br/>Save to database"]
    
    START --> RATECHK
    RATECHK -->|No| RETURN1
    RATECHK -->|Yes| CATCHK
    
    CATCHK -->|No| RETURN2
    CATCHK -->|Yes| FINDCAT
    
    FINDCAT --> RESOLVEADDR
    RESOLVEADDR --> TAXCHK
    
    TAXCHK -->|Rate found| INCLCHK
    TAXCHK -->|No rate| RETURN2
    
    INCLCHK -->|Yes| CALCINC
    INCLCHK -->|No| CALCEXC
    
    CALCINC --> SAVE
    CALCEXC --> SAVE
```

### CartShippingRate Tax Fields

The `CartShippingRate` model stores tax-related information:

| Field | Type | Description |
|-------|------|-------------|
| `tax_percent` | Decimal | Tax rate percentage applied |
| `tax_amount` | Decimal | Tax in cart currency |
| `base_tax_amount` | Decimal | Tax in base currency |
| `price_incl_tax` | Decimal | Shipping price including tax (cart currency) |
| `base_price_incl_tax` | Decimal | Shipping price including tax (base currency) |
| `applied_tax_rate` | String | Identifier of the tax rate applied |

**Sources:** [packages/Webkul/Checkout/src/Models/CartShippingRate.php:20-36]()

### Inclusive Shipping Tax Formula

```
tax_amount = (price_incl_tax * rate) / (100 + rate)
base_tax_amount = (base_price_incl_tax * rate) / (100 + rate)
price = price_incl_tax - tax_amount
base_price = base_price_incl_tax - base_tax_amount
```

**Sources:** [packages/Webkul/Checkout/src/Cart.php:1150-1159]()

### Exclusive Shipping Tax Formula

```
tax_amount = (price * rate) / 100
base_tax_amount = (base_price * rate) / 100
price_incl_tax = price + tax_amount
base_price_incl_tax = base_price + tax_amount
```

**Sources:** [packages/Webkul/Checkout/src/Cart.php:1160-1169]()

---

## Tax in Total Collection

After individual tax calculations, the `collectTotals()` method aggregates taxes into cart-level totals:

```mermaid
graph TB
    START["collectTotals() after calculateItemsTax()"]
    
    RESET["Reset cart totals:<br/>sub_total = 0<br/>tax_total = 0<br/>discount_amount = 0"]
    
    ITEMLOOP["Loop through cart.items"]
    
    AGGITEM["Aggregate per item:<br/>+ discount_amount<br/>+ tax_amount<br/>+ sub_total<br/>+ sub_total_incl_tax"]
    
    SHIPCHK{"selected_shipping_rate<br/>exists?"}
    
    AGGSHIP["Aggregate shipping:<br/>+ tax_total += shipping.tax_amount<br/>+ shipping_amount<br/>+ shipping_amount_incl_tax"]
    
    CALCGRAND["Calculate grand_total:<br/>sub_total + tax_total - discount_amount<br/>+ shipping amounts"]
    
    ROUND["Round all totals to 2 decimals"]
    
    SAVE["Save cart to database"]
    
    START --> RESET
    RESET --> ITEMLOOP
    ITEMLOOP --> AGGITEM
    AGGITEM --> SHIPCHK
    
    SHIPCHK -->|Yes| AGGSHIP
    SHIPCHK -->|No| CALCGRAND
    AGGSHIP --> CALCGRAND
    
    CALCGRAND --> ROUND
    ROUND --> SAVE
```

### Cart Tax Aggregation

The cart-level tax fields are computed from items and shipping:

```
cart.tax_total = SUM(item.tax_amount) + shipping_rate.tax_amount
cart.base_tax_total = SUM(item.base_tax_amount) + shipping_rate.base_tax_amount
```

### Grand Total Calculation

```
cart.grand_total = cart.sub_total + cart.tax_total - cart.discount_amount 
                   + shipping.price + shipping.tax_amount - shipping.discount_amount
```

**Sources:** [packages/Webkul/Checkout/src/Cart.php:858-896](), [packages/Webkul/Checkout/src/Cart.php:878-896]()

---

## Tax Calculation Code Flow Summary

```mermaid
graph TB
    subgraph "Entry: Cart::collectTotals()"
        CT["Cart::collectTotals()"]
        VI["validateItems()"]
        CIT["calculateItemsTax()"]
        CST["calculateShippingTax()"]
        RC["refreshCart()"]
        AGG["Aggregate Totals"]
        SV["Save Cart"]
    end
    
    subgraph "Item Tax: calculateItemsTax()"
        LOOP["For each cart item"]
        GETCAT["Get tax_category_id<br/>(item → product → config)"]
        FINDCAT["TaxCategoryRepository::find()"]
        GETADDR["Resolve address<br/>(based_on config)"]
        TAXAPP["Tax::isTaxApplicableInCurrentAddress()"]
        CALCITEM["Calculate inclusive/exclusive tax"]
        SAVEITEM["item.save()"]
    end
    
    subgraph "Shipping Tax: calculateShippingTax()"
        GETSHIP["Get selected_shipping_rate"]
        GETSHCAT["Get shipping tax category<br/>(config)"]
        GETSHADDR["Resolve address"]
        TAXAPPSH["Tax::isTaxApplicableInCurrentAddress()"]
        CALCSHIP["Calculate shipping tax"]
        SAVESHIP["shipping_rate.save()"]
    end
    
    CT --> VI
    VI --> CIT
    CIT --> LOOP
    LOOP --> GETCAT
    GETCAT --> FINDCAT
    FINDCAT --> GETADDR
    GETADDR --> TAXAPP
    TAXAPP --> CALCITEM
    CALCITEM --> SAVEITEM
    
    VI --> CST
    CST --> GETSHIP
    GETSHIP --> GETSHCAT
    GETSHCAT --> GETSHADDR
    GETSHADDR --> TAXAPPSH
    TAXAPPSH --> CALCSHIP
    CALCSHIP --> SAVESHIP
    
    SAVEITEM --> RC
    SAVESHIP --> RC
    RC --> AGG
    AGG --> SV
```

**Sources:** [packages/Webkul/Checkout/src/Cart.php:824-918]()

---

## Integration Points

### Tax Facade

The `Tax` facade provides core tax functionality:

- `Tax::isInclusiveTaxProductPrices()`: Returns true if product prices include tax
- `Tax::isInclusiveTaxShippingPrice()`: Returns true if shipping prices include tax
- `Tax::isTaxApplicableInCurrentAddress($category, $address, $callback)`: Finds matching tax rate and executes callback
- `Tax::getShippingOriginAddress()`: Returns configured shipping origin address
- `Tax::getDefaultAddress()`: Returns default tax calculation address

**Sources:** [packages/Webkul/Checkout/src/Cart.php:20]()

### Configuration Keys

Tax calculation relies on these configuration values:

- `sales.taxes.calculation.based_on`: Address selection mode
- `sales.taxes.categories.product`: Default product tax category
- `sales.taxes.categories.shipping`: Shipping tax category
- Product price inclusive/exclusive setting (accessed via Tax facade)
- Shipping price inclusive/exclusive setting (accessed via Tax facade)

**Sources:** [packages/Webkul/Checkout/src/Cart.php:1019](), [packages/Webkul/Checkout/src/Cart.php:1004](), [packages/Webkul/Checkout/src/Cart.php:1113]()

### Events

Tax calculation dispatches events for extensibility:

- `'checkout.cart.calculate.items.tax.before'`: Before item tax calculation begins
- `'checkout.cart.calculate.items.tax.after'`: After all item taxes calculated
- `'checkout.cart.calculate.shipping.tax.before'`: Before shipping tax calculation
- `'checkout.cart.calculate.shipping.tax.after'`: After shipping tax calculated

**Sources:** [packages/Webkul/Checkout/src/Cart.php:992](), [packages/Webkul/Checkout/src/Cart.php:1095](), [packages/Webkul/Checkout/src/Cart.php:1143](), [packages/Webkul/Checkout/src/Cart.php:1177]()

---

# Page: Sales Management

# Sales Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/Http/Controllers/Sales/InvoiceController.php](packages/Webkul/Admin/src/Http/Controllers/Sales/InvoiceController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Sales/OrderController.php](packages/Webkul/Admin/src/Http/Controllers/Sales/OrderController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Sales/RefundController.php](packages/Webkul/Admin/src/Http/Controllers/Sales/RefundController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Sales/ShipmentController.php](packages/Webkul/Admin/src/Http/Controllers/Sales/ShipmentController.php)
- [packages/Webkul/Attribute/src/Database/Migrations/2023_07_20_185324_add_column_column_in_attribute_groups_table.php](packages/Webkul/Attribute/src/Database/Migrations/2023_07_20_185324_add_column_column_in_attribute_groups_table.php)
- [packages/Webkul/Attribute/src/Database/Migrations/2023_09_20_102635_add_inventories_group_in_attribute_groups_table.php](packages/Webkul/Attribute/src/Database/Migrations/2023_09_20_102635_add_inventories_group_in_attribute_groups_table.php)
- [packages/Webkul/Payment/src/Listeners/GenerateInvoice.php](packages/Webkul/Payment/src/Listeners/GenerateInvoice.php)
- [packages/Webkul/Sales/src/Models/DownloadableLinkPurchased.php](packages/Webkul/Sales/src/Models/DownloadableLinkPurchased.php)
- [packages/Webkul/Sales/src/Models/InvoiceItem.php](packages/Webkul/Sales/src/Models/InvoiceItem.php)
- [packages/Webkul/Sales/src/Models/Order.php](packages/Webkul/Sales/src/Models/Order.php)
- [packages/Webkul/Sales/src/Models/OrderItem.php](packages/Webkul/Sales/src/Models/OrderItem.php)
- [packages/Webkul/Sales/src/Models/ShipmentItem.php](packages/Webkul/Sales/src/Models/ShipmentItem.php)
- [packages/Webkul/Sales/src/Repositories/DownloadableLinkPurchasedRepository.php](packages/Webkul/Sales/src/Repositories/DownloadableLinkPurchasedRepository.php)
- [packages/Webkul/Sales/src/Repositories/InvoiceItemRepository.php](packages/Webkul/Sales/src/Repositories/InvoiceItemRepository.php)
- [packages/Webkul/Sales/src/Repositories/InvoiceRepository.php](packages/Webkul/Sales/src/Repositories/InvoiceRepository.php)
- [packages/Webkul/Sales/src/Repositories/OrderItemRepository.php](packages/Webkul/Sales/src/Repositories/OrderItemRepository.php)
- [packages/Webkul/Sales/src/Repositories/OrderRepository.php](packages/Webkul/Sales/src/Repositories/OrderRepository.php)
- [packages/Webkul/Sales/src/Repositories/RefundItemRepository.php](packages/Webkul/Sales/src/Repositories/RefundItemRepository.php)
- [packages/Webkul/Sales/src/Repositories/RefundRepository.php](packages/Webkul/Sales/src/Repositories/RefundRepository.php)
- [packages/Webkul/Sales/src/Repositories/ShipmentItemRepository.php](packages/Webkul/Sales/src/Repositories/ShipmentItemRepository.php)
- [packages/Webkul/Sales/src/Repositories/ShipmentRepository.php](packages/Webkul/Sales/src/Repositories/ShipmentRepository.php)

</details>



This section covers the comprehensive sales management system in Bagisto, which handles order processing, sales document generation, and administrative sales operations. The sales management system encompasses order lifecycle management, invoice processing, shipment tracking, refund handling, and sales reporting through an integrated dashboard.

For information about the shopping cart and checkout process that leads to order creation, see [Cart and Checkout System](#6). For customer-facing order viewing functionality, see [Customer Account Management](#8.4).

## System Architecture

The sales management system is built around a repository pattern with specialized controllers handling different aspects of sales operations. The core components work together to manage the complete order lifecycle from creation to completion.

### Sales Management Component Architecture

```mermaid
graph TB
    subgraph "Admin Controllers"
        OC["OrderController"]
        IC["InvoiceController"]
        SC["ShipmentController"]
        RC["RefundController"]
    end
    
    subgraph "Repository Layer"
        OR["OrderRepository"]
        IR["InvoiceRepository"]
        ShR["ShipmentRepository"]
        RR["RefundRepository"]
        OIR["OrderItemRepository"]
        DLR["DownloadableLinkPurchasedRepository"]
    end
    
    subgraph "Model Layer"
        OM["Order"]
        OIM["OrderItem"]
        IM["Invoice"]
        IIM["InvoiceItem"]
        SM["Shipment"]
        SIM["ShipmentItem"]
        RM["Refund"]
        RIM["RefundItem"]
    end
    
    OC --> OR
    IC --> IR
    SC --> ShR
    RC --> RR
    
    OR --> OM
    OR --> OIR
    OR --> DLR
    IR --> IM
    ShR --> SM
    RR --> RM
    
    OIR --> OIM
    IR --> IIM
    ShR --> SIM
    RR --> RIM
```

Sources: [packages/Webkul/Sales/src/Repositories/OrderRepository.php:23-30](), [packages/Webkul/Admin/src/Http/Controllers/Sales/OrderController.php:22-34](), [packages/Webkul/Sales/src/Models/Order.php:16-115]()

## Order Lifecycle Management

Orders in Bagisto follow a defined lifecycle with specific states and transitions. The `OrderRepository` handles state management and business logic for order processing. For details, see [Order Lifecycle and Status Management](#7.1).

### Order State Constants
The order states are defined as constants in the `Order` model:

| State | Constant | File Reference |
|-------|----------|----------------|
| Pending | `STATUS_PENDING` | [packages/Webkul/Sales/src/Models/Order.php:37]() |
| Pending Payment | `STATUS_PENDING_PAYMENT` | [packages/Webkul/Sales/src/Models/Order.php:42]() |
| Processing | `STATUS_PROCESSING` | [packages/Webkul/Sales/src/Models/Order.php:47]() |
| Completed | `STATUS_COMPLETED` | [packages/Webkul/Sales/src/Models/Order.php:52]() |
| Canceled | `STATUS_CANCELED` | [packages/Webkul/Sales/src/Models/Order.php:57]() |
| Closed | `STATUS_CLOSED` | [packages/Webkul/Sales/src/Models/Order.php:62]() |
| Fraud | `STATUS_FRAUD` | [packages/Webkul/Sales/src/Models/Order.php:67]() |

### Order Creation Logic
Orders are created using `createOrderIfNotThenRetry` which handles database transactions, increment ID generation via `OrderSequencer`, and inventory management.

```mermaid
sequenceDiagram
    participant C as OrderController
    participant R as OrderRepository
    participant I as OrderItemRepository
    participant D as DB
    
    C->>R: create($data)
    R->>D: beginTransaction()
    R->>R: generateIncrementId()
    R->>I: manageInventory($orderItem)
    R->>I: manageCustomizableOptions($orderItem)
    R->>D: commit()
    R-->>C: $order
```

Sources: [packages/Webkul/Sales/src/Repositories/OrderRepository.php:45-118](), [packages/Webkul/Sales/src/Repositories/OrderItemRepository.php:79-128]()

## Invoices and Shipments

The system generates financial and fulfillment documents. Each document type has its own repository for handling complex state transitions. For details, see [Invoices and Shipments](#7.2).

### Invoice Processing
Invoices are handled by `InvoiceRepository`. They record the financial transaction and can trigger inventory updates for non-stockable items.
- **Validation**: Checks `haveProductToInvoice()` and `isValidQuantity()` before storage [packages/Webkul/Admin/src/Http/Controllers/Sales/InvoiceController.php:81-91]().
- **Totals**: The `collectTotals()` method calculates taxes, discounts, and grand totals for the invoice [packages/Webkul/Sales/src/Repositories/InvoiceRepository.php:169]().

### Shipment Processing
Shipments are managed via `ShipmentRepository`. They require an inventory source and decrement actual stock levels.
- **Inventory Logic**: `ShipmentItemRepository::updateProductInventory()` is called for each item to reduce stock from the selected `inventory_source_id` [packages/Webkul/Sales/src/Repositories/ShipmentRepository.php:104-120]().
- **Weight**: Total weight is calculated during shipment creation [packages/Webkul/Sales/src/Repositories/ShipmentRepository.php:76]().

Sources: [packages/Webkul/Sales/src/Repositories/InvoiceRepository.php:44-171](), [packages/Webkul/Sales/src/Repositories/ShipmentRepository.php:42-149]()

## Refunds and Transactions

Refunds handle returns and financial adjustments. For details, see [Refunds and Transactions](#7.3).

- **Inventory Restoration**: Unlike shipments, refunds can return quantity to product inventory using `returnQtyToProductInventory()` [packages/Webkul/Sales/src/Repositories/RefundRepository.php:134-145]().
- **Adjustments**: Supports `adjustment_refund` and `adjustment_fee` to modify the final refund amount [packages/Webkul/Sales/src/Repositories/RefundRepository.php:58-61]().
- **Validation**: `getOrderItemsRefundSummary()` ensures refund amounts do not exceed the original transaction [packages/Webkul/Admin/src/Http/Controllers/Sales/RefundController.php:81-108]().

Sources: [packages/Webkul/Sales/src/Repositories/RefundRepository.php:40-165](), [packages/Webkul/Admin/src/Http/Controllers/Sales/RefundController.php:59-115]()

## RMA (Return Merchandise Authorization)

The RMA system allows customers to request returns or exchanges based on configured rules. For details, see [RMA (Return Merchandise Authorization)](#7.5).

- **Status Management**: Tracks requests through various stages (Pending, Received, Resolved).
- **Resolution Types**: Supports Replacement or Refund resolutions.
- **Admin Control**: Admins can set return windows and manage pickup time slots.

## Dashboard and Analytics

The dashboard provides high-level sales metrics, top-performing products, and customer analytics. For details, see [Dashboard and Analytics](#7.4).

- **Sales Metrics**: Tracks total sales, average order value, and tax collected.
- **Product Analytics**: Identifies top-selling products and categories.
- **Customer Insights**: Lists top customers by order count and value.

## Event System Integration

The sales system dispatches several events for extensibility:

| Event Name | File Reference |
|------------|----------------|
| `checkout.order.save.before` | [packages/Webkul/Sales/src/Repositories/OrderRepository.php:52]() |
| `checkout.order.save.after` | [packages/Webkul/Sales/src/Repositories/OrderRepository.php:86]() |
| `sales.order.cancel.before` | [packages/Webkul/Sales/src/Repositories/OrderRepository.php:146]() |
| `sales.invoice.save.before` | [packages/Webkul/Sales/src/Repositories/InvoiceRepository.php:49]() |
| `sales.shipment.save.after` | [packages/Webkul/Sales/src/Repositories/ShipmentRepository.php:139]() |
| `sales.refund.save.after` | [packages/Webkul/Sales/src/Repositories/RefundRepository.php:162]() |

Sources: [packages/Webkul/Sales/src/Repositories/OrderRepository.php:1-191](), [packages/Webkul/Sales/src/Repositories/InvoiceRepository.php:1-171]()

---

# Page: Order Lifecycle and Status Management

# Order Lifecycle and Status Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/Http/Controllers/Sales/InvoiceController.php](packages/Webkul/Admin/src/Http/Controllers/Sales/InvoiceController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Sales/OrderController.php](packages/Webkul/Admin/src/Http/Controllers/Sales/OrderController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Sales/RefundController.php](packages/Webkul/Admin/src/Http/Controllers/Sales/RefundController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Sales/ShipmentController.php](packages/Webkul/Admin/src/Http/Controllers/Sales/ShipmentController.php)
- [packages/Webkul/Admin/src/Http/Resources/TransactionResource.php](packages/Webkul/Admin/src/Http/Resources/TransactionResource.php)
- [packages/Webkul/Admin/src/Listeners/Order.php](packages/Webkul/Admin/src/Listeners/Order.php)
- [packages/Webkul/Admin/src/Providers/EventServiceProvider.php](packages/Webkul/Admin/src/Providers/EventServiceProvider.php)
- [packages/Webkul/Admin/src/Resources/views/sales/address.blade.php](packages/Webkul/Admin/src/Resources/views/sales/address.blade.php)
- [packages/Webkul/Admin/src/Resources/views/sales/invoices/create.blade.php](packages/Webkul/Admin/src/Resources/views/sales/invoices/create.blade.php)
- [packages/Webkul/Admin/src/Resources/views/sales/invoices/index.blade.php](packages/Webkul/Admin/src/Resources/views/sales/invoices/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/sales/invoices/view.blade.php](packages/Webkul/Admin/src/Resources/views/sales/invoices/view.blade.php)
- [packages/Webkul/Admin/src/Resources/views/sales/orders/view.blade.php](packages/Webkul/Admin/src/Resources/views/sales/orders/view.blade.php)
- [packages/Webkul/Admin/src/Resources/views/sales/refunds/create.blade.php](packages/Webkul/Admin/src/Resources/views/sales/refunds/create.blade.php)
- [packages/Webkul/Admin/src/Resources/views/sales/refunds/index.blade.php](packages/Webkul/Admin/src/Resources/views/sales/refunds/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/sales/refunds/view.blade.php](packages/Webkul/Admin/src/Resources/views/sales/refunds/view.blade.php)
- [packages/Webkul/Admin/src/Resources/views/sales/shipments/create.blade.php](packages/Webkul/Admin/src/Resources/views/sales/shipments/create.blade.php)
- [packages/Webkul/Admin/src/Resources/views/sales/shipments/index.blade.php](packages/Webkul/Admin/src/Resources/views/sales/shipments/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/sales/shipments/view.blade.php](packages/Webkul/Admin/src/Resources/views/sales/shipments/view.blade.php)
- [packages/Webkul/Admin/src/Resources/views/sales/transactions/index.blade.php](packages/Webkul/Admin/src/Resources/views/sales/transactions/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/settings/channels/index.blade.php](packages/Webkul/Admin/src/Resources/views/settings/channels/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/settings/roles/index.blade.php](packages/Webkul/Admin/src/Resources/views/settings/roles/index.blade.php)
- [packages/Webkul/Attribute/src/Database/Migrations/2023_07_20_185324_add_column_column_in_attribute_groups_table.php](packages/Webkul/Attribute/src/Database/Migrations/2023_07_20_185324_add_column_column_in_attribute_groups_table.php)
- [packages/Webkul/Attribute/src/Database/Migrations/2023_09_20_102635_add_inventories_group_in_attribute_groups_table.php](packages/Webkul/Attribute/src/Database/Migrations/2023_09_20_102635_add_inventories_group_in_attribute_groups_table.php)
- [packages/Webkul/Payment/src/Listeners/GenerateInvoice.php](packages/Webkul/Payment/src/Listeners/GenerateInvoice.php)
- [packages/Webkul/Paypal/src/Helpers/Ipn.php](packages/Webkul/Paypal/src/Helpers/Ipn.php)
- [packages/Webkul/Paypal/src/Http/Controllers/SmartButtonController.php](packages/Webkul/Paypal/src/Http/Controllers/SmartButtonController.php)
- [packages/Webkul/Paypal/src/Http/Controllers/StandardController.php](packages/Webkul/Paypal/src/Http/Controllers/StandardController.php)
- [packages/Webkul/Paypal/src/Http/routes.php](packages/Webkul/Paypal/src/Http/routes.php)
- [packages/Webkul/Paypal/src/Payment/SmartButton.php](packages/Webkul/Paypal/src/Payment/SmartButton.php)
- [packages/Webkul/Paypal/src/Payment/Standard.php](packages/Webkul/Paypal/src/Payment/Standard.php)
- [packages/Webkul/Paypal/src/Providers/EventServiceProvider.php](packages/Webkul/Paypal/src/Providers/EventServiceProvider.php)
- [packages/Webkul/Paypal/src/Resources/views/checkout/onepage/paypal-smart-button.blade.php](packages/Webkul/Paypal/src/Resources/views/checkout/onepage/paypal-smart-button.blade.php)
- [packages/Webkul/Sales/src/Database/Factories/OrderTransactionFactory.php](packages/Webkul/Sales/src/Database/Factories/OrderTransactionFactory.php)
- [packages/Webkul/Sales/src/Models/DownloadableLinkPurchased.php](packages/Webkul/Sales/src/Models/DownloadableLinkPurchased.php)
- [packages/Webkul/Sales/src/Models/InvoiceItem.php](packages/Webkul/Sales/src/Models/InvoiceItem.php)
- [packages/Webkul/Sales/src/Models/Order.php](packages/Webkul/Sales/src/Models/Order.php)
- [packages/Webkul/Sales/src/Models/OrderItem.php](packages/Webkul/Sales/src/Models/OrderItem.php)
- [packages/Webkul/Sales/src/Models/OrderTransaction.php](packages/Webkul/Sales/src/Models/OrderTransaction.php)
- [packages/Webkul/Sales/src/Models/ShipmentItem.php](packages/Webkul/Sales/src/Models/ShipmentItem.php)
- [packages/Webkul/Sales/src/Repositories/DownloadableLinkPurchasedRepository.php](packages/Webkul/Sales/src/Repositories/DownloadableLinkPurchasedRepository.php)
- [packages/Webkul/Sales/src/Repositories/InvoiceItemRepository.php](packages/Webkul/Sales/src/Repositories/InvoiceItemRepository.php)
- [packages/Webkul/Sales/src/Repositories/InvoiceRepository.php](packages/Webkul/Sales/src/Repositories/InvoiceRepository.php)
- [packages/Webkul/Sales/src/Repositories/OrderItemRepository.php](packages/Webkul/Sales/src/Repositories/OrderItemRepository.php)
- [packages/Webkul/Sales/src/Repositories/OrderRepository.php](packages/Webkul/Sales/src/Repositories/OrderRepository.php)
- [packages/Webkul/Sales/src/Repositories/OrderTransactionRepository.php](packages/Webkul/Sales/src/Repositories/OrderTransactionRepository.php)
- [packages/Webkul/Sales/src/Repositories/RefundItemRepository.php](packages/Webkul/Sales/src/Repositories/RefundItemRepository.php)
- [packages/Webkul/Sales/src/Repositories/RefundRepository.php](packages/Webkul/Sales/src/Repositories/RefundRepository.php)
- [packages/Webkul/Sales/src/Repositories/ShipmentItemRepository.php](packages/Webkul/Sales/src/Repositories/ShipmentItemRepository.php)
- [packages/Webkul/Sales/src/Repositories/ShipmentRepository.php](packages/Webkul/Sales/src/Repositories/ShipmentRepository.php)

</details>



## Purpose and Scope

This document describes the order lifecycle in Bagisto, including the state machine that governs order status transitions, the technical implementation via the `OrderRepository` and `Order` model, and the admin workflows for managing orders. It covers the data flow from order creation to fulfillment (invoicing/shipment) and potential cancellation or refund.

For information about the checkout process that precedes order creation, see [Checkout Process](#6.3). For deep dives into specific documents, see [Invoices and Shipments](#7.2) and [Refunds and Transactions](#7.3).

## Order Status State Machine

Bagisto implements a robust order lifecycle with controlled transitions. Each order progresses through these states as it moves from placement to fulfillment.

### Order Status Definitions

The `Webkul\Sales\Models\Order` class defines constants for all possible order states:

| Status | Code Constant | Description |
|--------|---------------|-------------|
| **Pending** | `STATUS_PENDING` | Default state upon creation. Awaiting processing or payment [packages/Webkul/Sales/src/Models/Order.php:37](). |
| **Pending Payment** | `STATUS_PENDING_PAYMENT` | Order created but payment confirmation is pending (e.g., PayPal Standard) [packages/Webkul/Sales/src/Models/Order.php:42](). |
| **Processing** | `STATUS_PROCESSING` | Payment received or offline method selected; ready for fulfillment [packages/Webkul/Sales/src/Models/Order.php:47](). |
| **Completed** | `STATUS_COMPLETED` | All items are fully invoiced and shipped [packages/Webkul/Sales/src/Models/Order.php:52](). |
| **Canceled** | `STATUS_CANCELED` | Order voided by admin or customer before completion [packages/Webkul/Sales/src/Models/Order.php:57](). |
| **Closed** | `STATUS_CLOSED` | Order fully refunded or closed after completion [packages/Webkul/Sales/src/Models/Order.php:62](). |
| **Fraud** | `STATUS_FRAUD` | Flagged for suspicious activity [packages/Webkul/Sales/src/Models/Order.php:67](). |

**Sources:** [packages/Webkul/Sales/src/Models/Order.php:37-67]()

### State Transition Logic

Transitions are primarily managed by the `OrderRepository` through methods like `updateOrderStatus()`.

```mermaid
stateDiagram-v2
    [*] --> pending: "OrderRepository::create()"
    pending --> pending_payment: "Payment Gateway Redirect"
    pending --> processing: "Invoice Created / Offline Payment"
    pending_payment --> processing: "IPN / Webhook Confirmation"
    
    processing --> completed: "All Items Shipped & Invoiced"
    processing --> canceled: "OrderRepository::cancel()"
    
    completed --> closed: "Full Refund Processed"
    
    pending --> canceled: "Admin/Customer Action"
    pending_payment --> canceled: "Payment Failure"
```

**Sources:** [packages/Webkul/Sales/src/Repositories/OrderRepository.php:136-191](), [packages/Webkul/Sales/src/Repositories/OrderRepository.php:209-260]()

## Implementation Details

### Order Creation Flow

Orders are created via `OrderRepository::createOrderIfNotThenRetry()`. This method handles database transactions and includes a retry mechanism for transient failures.

1.  **Event Dispatch**: `checkout.order.save.before` is triggered [packages/Webkul/Sales/src/Repositories/OrderRepository.php:52]().
2.  **Persistence**: The order is saved with `STATUS_PENDING` and a generated `increment_id` [packages/Webkul/Sales/src/Repositories/OrderRepository.php:54-56]().
3.  **Relationships**: Payment, Billing, and Shipping addresses are created [packages/Webkul/Sales/src/Repositories/OrderRepository.php:58-64]().
4.  **Item Processing**: For each item, inventory is managed via `OrderItemRepository::manageInventory()` and downloadable links are generated if applicable [packages/Webkul/Sales/src/Repositories/OrderRepository.php:77-81]().
5.  **Finalization**: `checkout.order.save.after` is triggered [packages/Webkul/Sales/src/Repositories/OrderRepository.php:86]().

**Sources:** [packages/Webkul/Sales/src/Repositories/OrderRepository.php:45-118]()

### Technical Entity Mapping

The following diagram maps high-level concepts to the specific code entities responsible for them.

```mermaid
graph TD
    subgraph "Order Management Layer"
        OR["OrderRepository.php"]
        OM["Order.php (Model)"]
        OIR["OrderItemRepository.php"]
    end

    subgraph "Database Entities"
        DB_O[("orders table")]
        DB_OI[("order_items table")]
        DB_INV[("invoices table")]
    end

    OR -- "manages" --> OM
    OR -- "calls" --> OIR
    OM -- "maps to" --> DB_O
    OIR -- "updates" --> DB_OI
    
    OR -- "checks fulfillment via" --> isInCompletedState["isInCompletedState()"]
    isInCompletedState -- "aggregates" --> DB_OI
```

**Sources:** [packages/Webkul/Sales/src/Repositories/OrderRepository.php:16-43](), [packages/Webkul/Sales/src/Models/Order.php:16-100]()

## Order Document Lifecycle

Orders generate three primary document types: Invoices, Shipments, and Refunds.

### Invoices
Invoices represent the financial settlement.
- **Trigger**: Created via `InvoiceRepository::create()` [packages/Webkul/Sales/src/Repositories/InvoiceRepository.php:44]().
- **State Change**: Creating an invoice often moves the order to `processing` if it was `pending` [packages/Webkul/Sales/src/Repositories/InvoiceRepository.php:171]().
- **Inventory**: For non-stockable products, inventory is updated during invoicing [packages/Webkul/Sales/src/Repositories/InvoiceRepository.php:153-162]().

### Shipments
Shipments represent physical fulfillment.
- **Trigger**: Created via `ShipmentRepository::create()` and managed in the admin UI [packages/Webkul/Admin/src/Resources/views/sales/shipments/create.blade.php:33-36]().
- **Inventory**: Deducts stock from the specified `inventory_source_id` [packages/Webkul/Admin/src/Resources/views/sales/shipments/create.blade.php:113-121]().

### Refunds
Refunds reverse transactions.
- **Trigger**: Admin initiates via `RefundRepository::create()` [packages/Webkul/Admin/src/Resources/views/sales/refunds/create.blade.php:31-35]().
- **Logic**: Restores `qty_refunded` on order items and updates the order status to `closed` if fully refunded.

**Sources:** [packages/Webkul/Sales/src/Repositories/InvoiceRepository.php:44-171](), [packages/Webkul/Admin/src/Resources/views/sales/shipments/create.blade.php:33-121]()

## Admin Interface and Notifications

### Order View and Actions
The admin order view (`view.blade.php`) dynamically displays action buttons based on the order's state using model helper methods:
- `canInvoice()`: Shows the invoice creation modal [packages/Webkul/Admin/src/Resources/views/sales/orders/view.blade.php:54-59]().
- `canShip()`: Shows the shipment creation drawer [packages/Webkul/Admin/src/Resources/views/sales/orders/view.blade.php:61-66]().
- `canCancel()`: Shows the cancellation confirmation modal [packages/Webkul/Admin/src/Resources/views/sales/orders/view.blade.php:76-107]().

### Email Notifications
Bagisto uses an event-driven system to send notifications. The `Webkul\Admin\Listeners\Order` listener handles:
- **Created**: `afterCreated` sends `CreatedNotification` to admin [packages/Webkul/Admin/src/Listeners/Order.php:16-27]().
- **Canceled**: `afterCanceled` sends `CanceledNotification` to admin [packages/Webkul/Admin/src/Listeners/Order.php:35-46]().

Events are mapped in the `EventServiceProvider`:
- `checkout.order.save.after` -> `Order::afterCreated` [packages/Webkul/Admin/src/Providers/EventServiceProvider.php:38-40]().
- `sales.order.cancel.after` -> `Order::afterCanceled` [packages/Webkul/Admin/src/Providers/EventServiceProvider.php:42-44]().

**Sources:** [packages/Webkul/Admin/src/Resources/views/sales/orders/view.blade.php:38-107](), [packages/Webkul/Admin/src/Listeners/Order.php:9-47](), [packages/Webkul/Admin/src/Providers/EventServiceProvider.php:21-57]()

## Inventory Management during Lifecycle

Inventory is tracked via `qty_ordered`, `qty_shipped`, `qty_invoiced`, `qty_canceled`, and `qty_refunded` on the `order_items` table.

```mermaid
sequenceDiagram
    participant C as Checkout
    participant OR as OrderRepository
    participant OIR as OrderItemRepository
    participant DB as Database (Inventory)

    C->>OR: createOrder()
    OR->>OIR: manageInventory()
    OIR->>DB: Increase 'qty_ordered' in product_ordered_inventories
    Note over DB: Stock is reserved but not yet deducted from source

    Admin->>OR: cancel()
    OR->>OIR: returnQtyToProductInventory()
    OIR->>DB: Decrease 'qty_ordered'
```

**Sources:** [packages/Webkul/Sales/src/Repositories/OrderItemRepository.php:81-128](), [packages/Webkul/Sales/src/Repositories/OrderItemRepository.php:133-166]()

---

# Page: Invoices and Shipments

# Invoices and Shipments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/Http/Controllers/Sales/InvoiceController.php](packages/Webkul/Admin/src/Http/Controllers/Sales/InvoiceController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Sales/OrderController.php](packages/Webkul/Admin/src/Http/Controllers/Sales/OrderController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Sales/RefundController.php](packages/Webkul/Admin/src/Http/Controllers/Sales/RefundController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Sales/ShipmentController.php](packages/Webkul/Admin/src/Http/Controllers/Sales/ShipmentController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Sales/TransactionController.php](packages/Webkul/Admin/src/Http/Controllers/Sales/TransactionController.php)
- [packages/Webkul/Admin/src/Listeners/Admin.php](packages/Webkul/Admin/src/Listeners/Admin.php)
- [packages/Webkul/Admin/src/Listeners/Invoice.php](packages/Webkul/Admin/src/Listeners/Invoice.php)
- [packages/Webkul/Admin/src/Listeners/Refund.php](packages/Webkul/Admin/src/Listeners/Refund.php)
- [packages/Webkul/Admin/src/Listeners/Shipment.php](packages/Webkul/Admin/src/Listeners/Shipment.php)
- [packages/Webkul/Admin/src/Mail/Order/InvoicedNotification.php](packages/Webkul/Admin/src/Mail/Order/InvoicedNotification.php)
- [packages/Webkul/Admin/src/Resources/views/sales/address.blade.php](packages/Webkul/Admin/src/Resources/views/sales/address.blade.php)
- [packages/Webkul/Admin/src/Resources/views/sales/invoices/create.blade.php](packages/Webkul/Admin/src/Resources/views/sales/invoices/create.blade.php)
- [packages/Webkul/Admin/src/Resources/views/sales/invoices/view.blade.php](packages/Webkul/Admin/src/Resources/views/sales/invoices/view.blade.php)
- [packages/Webkul/Admin/src/Resources/views/sales/orders/view.blade.php](packages/Webkul/Admin/src/Resources/views/sales/orders/view.blade.php)
- [packages/Webkul/Admin/src/Resources/views/sales/refunds/create.blade.php](packages/Webkul/Admin/src/Resources/views/sales/refunds/create.blade.php)
- [packages/Webkul/Admin/src/Resources/views/sales/refunds/view.blade.php](packages/Webkul/Admin/src/Resources/views/sales/refunds/view.blade.php)
- [packages/Webkul/Admin/src/Resources/views/sales/shipments/create.blade.php](packages/Webkul/Admin/src/Resources/views/sales/shipments/create.blade.php)
- [packages/Webkul/Admin/src/Resources/views/sales/shipments/view.blade.php](packages/Webkul/Admin/src/Resources/views/sales/shipments/view.blade.php)
- [packages/Webkul/Attribute/src/Database/Migrations/2023_07_20_185324_add_column_column_in_attribute_groups_table.php](packages/Webkul/Attribute/src/Database/Migrations/2023_07_20_185324_add_column_column_in_attribute_groups_table.php)
- [packages/Webkul/Attribute/src/Database/Migrations/2023_09_20_102635_add_inventories_group_in_attribute_groups_table.php](packages/Webkul/Attribute/src/Database/Migrations/2023_09_20_102635_add_inventories_group_in_attribute_groups_table.php)
- [packages/Webkul/Payment/src/Listeners/GenerateInvoice.php](packages/Webkul/Payment/src/Listeners/GenerateInvoice.php)
- [packages/Webkul/Sales/src/Models/DownloadableLinkPurchased.php](packages/Webkul/Sales/src/Models/DownloadableLinkPurchased.php)
- [packages/Webkul/Sales/src/Models/InvoiceItem.php](packages/Webkul/Sales/src/Models/InvoiceItem.php)
- [packages/Webkul/Sales/src/Models/Order.php](packages/Webkul/Sales/src/Models/Order.php)
- [packages/Webkul/Sales/src/Models/OrderItem.php](packages/Webkul/Sales/src/Models/OrderItem.php)
- [packages/Webkul/Sales/src/Models/ShipmentItem.php](packages/Webkul/Sales/src/Models/ShipmentItem.php)
- [packages/Webkul/Sales/src/Repositories/DownloadableLinkPurchasedRepository.php](packages/Webkul/Sales/src/Repositories/DownloadableLinkPurchasedRepository.php)
- [packages/Webkul/Sales/src/Repositories/InvoiceItemRepository.php](packages/Webkul/Sales/src/Repositories/InvoiceItemRepository.php)
- [packages/Webkul/Sales/src/Repositories/InvoiceRepository.php](packages/Webkul/Sales/src/Repositories/InvoiceRepository.php)
- [packages/Webkul/Sales/src/Repositories/OrderItemRepository.php](packages/Webkul/Sales/src/Repositories/OrderItemRepository.php)
- [packages/Webkul/Sales/src/Repositories/OrderRepository.php](packages/Webkul/Sales/src/Repositories/OrderRepository.php)
- [packages/Webkul/Sales/src/Repositories/RefundItemRepository.php](packages/Webkul/Sales/src/Repositories/RefundItemRepository.php)
- [packages/Webkul/Sales/src/Repositories/RefundRepository.php](packages/Webkul/Sales/src/Repositories/RefundRepository.php)
- [packages/Webkul/Sales/src/Repositories/ShipmentItemRepository.php](packages/Webkul/Sales/src/Repositories/ShipmentItemRepository.php)
- [packages/Webkul/Sales/src/Repositories/ShipmentRepository.php](packages/Webkul/Sales/src/Repositories/ShipmentRepository.php)
- [packages/Webkul/Shipping/src/Carriers/AbstractShipping.php](packages/Webkul/Shipping/src/Carriers/AbstractShipping.php)
- [packages/Webkul/Shipping/src/Carriers/FlatRate.php](packages/Webkul/Shipping/src/Carriers/FlatRate.php)
- [packages/Webkul/Shipping/src/Carriers/Free.php](packages/Webkul/Shipping/src/Carriers/Free.php)
- [packages/Webkul/Shipping/src/Config/carriers.php](packages/Webkul/Shipping/src/Config/carriers.php)
- [packages/Webkul/Shipping/src/Shipping.php](packages/Webkul/Shipping/src/Shipping.php)
- [packages/Webkul/Shop/src/Listeners/Invoice.php](packages/Webkul/Shop/src/Listeners/Invoice.php)
- [packages/Webkul/Shop/src/Listeners/Order.php](packages/Webkul/Shop/src/Listeners/Order.php)
- [packages/Webkul/Shop/src/Listeners/Refund.php](packages/Webkul/Shop/src/Listeners/Refund.php)
- [packages/Webkul/Shop/src/Listeners/Shipment.php](packages/Webkul/Shop/src/Listeners/Shipment.php)
- [packages/Webkul/Shop/src/Mail/Customer/ResetPasswordNotification.php](packages/Webkul/Shop/src/Mail/Customer/ResetPasswordNotification.php)
- [packages/Webkul/Shop/src/Resources/views/customers/account/orders/pdf.blade.php](packages/Webkul/Shop/src/Resources/views/customers/account/orders/pdf.blade.php)

</details>



## Purpose and Scope

This document describes the invoice and shipment management system in Bagisto, which handles the billing and fulfillment aspects of order processing. It covers the data structures, workflows, and implementation details for creating and managing invoices and shipments via `InvoiceRepository` and `ShipmentRepository`.

For information about the overall order lifecycle and status management, see [Order Lifecycle and Status Management](7.1). For details on refunds and payment transactions, see [Refunds and Transactions](7.3).

---

## System Overview

Bagisto implements a document-based system for order fulfillment, where invoices and shipments are separate entities created independently from an `Order`. This architecture supports complex fulfillment scenarios including partial invoicing, split shipments, and multi-warehouse fulfillment.

### Key Components

- **InvoiceRepository**: Handles the business logic for creating invoices, calculating partial totals, and updating order item states. [packages/Webkul/Sales/src/Repositories/InvoiceRepository.php:12-35]()
- **ShipmentRepository**: Manages shipment creation, tracking number assignment, and inventory source decrementing. [packages/Webkul/Sales/src/Repositories/ShipmentRepository.php]()
- **PDF Generation**: Utilizes the `PDFHandler` trait and `dompdf` to generate professional documents. [packages/Webkul/Admin/src/Http/Controllers/Sales/InvoiceController.php:13-19]()
- **Inventory Management**: Automatically decrements stock from specific `InventorySource` records upon shipment. [packages/Webkul/Sales/src/Repositories/OrderItemRepository.php:133-166]()

Sources: [packages/Webkul/Sales/src/Repositories/InvoiceRepository.php:12-35](), [packages/Webkul/Admin/src/Http/Controllers/Sales/InvoiceController.php:13-19]()

---

## Code Entity Space Mapping

The following diagrams bridge the gap between business concepts and the actual class implementations in the codebase.

### Invoice and Shipment Logic Flow

```mermaid
graph TD
    subgraph "Controllers (Admin Space)"
        IC["InvoiceController"]
        SC["ShipmentController"]
    end

    subgraph "Repositories (Logic Space)"
        IR["InvoiceRepository"]
        SR["ShipmentRepository"]
        OIR["OrderItemRepository"]
    end

    subgraph "Models (Data Space)"
        IM["Invoice"]
        SM["Shipment"]
        IIM["InvoiceItem"]
        SIM["ShipmentItem"]
    end

    IC -->|store| IR
    SC -->|store| SR
    IR -->|create| IM
    IR -->|create| IIM
    SR -->|create| SM
    SR -->|create| SIM
    IR -->|update status| OIR
    SR -->|decrement inventory| OIR
```

Sources: [packages/Webkul/Sales/src/Repositories/InvoiceRepository.php:38-45](), [packages/Webkul/Admin/src/Http/Controllers/Sales/InvoiceController.php:66-100](), [packages/Webkul/Admin/src/Http/Controllers/Sales/ShipmentController.php]()

---

## Invoice Management

### Invoice Creation Process

Invoices are created via the `InvoiceRepository::create()` method. This process involves calculating tax, discounts, and totals for the specific quantities being invoiced.

1. **Validation**: The `InvoiceController` validates that the order `canInvoice()` and that the requested quantities are valid. [packages/Webkul/Admin/src/Http/Controllers/Sales/InvoiceController.php:70-91]()
2. **Persistence**: `InvoiceRepository` creates the `Invoice` record and associated `InvoiceItem` records. [packages/Webkul/Sales/src/Repositories/InvoiceRepository.php:61-108]()
3. **Composite Products**: For Bundle or Grouped products, the repository iterates through children to ensure correct quantity and inventory tracking. [packages/Webkul/Sales/src/Repositories/InvoiceRepository.php:110-150]()
4. **Totals Collection**: `OrderItemRepository::collectTotals()` is called to update the `qty_invoiced` and `total_invoiced` columns on the `order_items` table. [packages/Webkul/Sales/src/Repositories/OrderItemRepository.php:23-76]()

### Partial Invoicing Logic

Bagisto allows invoicing a subset of the ordered items. The `qty_to_invoice` attribute on `OrderItem` determines the maximum allowable quantity for a new invoice.

```php
// Example of partial quantity logic in InvoiceRepository
if ($qty > $orderItem->qty_to_invoice) {
    $qty = $orderItem->qty_to_invoice;
}
```
[packages/Webkul/Sales/src/Repositories/InvoiceRepository.php:79-81]()

### PDF Generation and Printing

Invoices can be printed as PDFs. The `InvoiceController::printInvoice()` method renders a Blade view and uses the `PDFHandler` trait to stream the download.

- **Template**: `shop::customers.account.orders.pdf` [packages/Webkul/Shop/src/Resources/views/customers/account/orders/pdf.blade.php:1-91]()
- **Localization**: The PDF template includes logic to switch font families based on the locale (e.g., DejaVu Sans for Arabic/Hindi, Noto Sans for Chinese/Japanese). [packages/Webkul/Shop/src/Resources/views/customers/account/orders/pdf.blade.php:17-88]()

Sources: [packages/Webkul/Sales/src/Repositories/InvoiceRepository.php:38-171](), [packages/Webkul/Admin/src/Http/Controllers/Sales/InvoiceController.php:142-152]()

---

## Shipment Management

### Shipment Creation and Inventory

Shipments represent the physical fulfillment of an order. Unlike invoices, shipments require an `InventorySource` to be specified.

1. **Inventory Decrement**: When a shipment is created, the system identifies the source and updates the product inventory. [packages/Webkul/Sales/src/Repositories/OrderItemRepository.php:133-166]()
2. **Tracking**: Carriers and tracking numbers are stored on the `Shipment` model. [packages/Webkul/Admin/src/Resources/views/sales/shipments/create.blade.php:62-95]()
3. **RMA Integration**: The shipment form checks for remaining quantities after potential RMAs using the `Webkul\RMA\Helpers\Helper`. [packages/Webkul/Admin/src/Resources/views/sales/shipments/create.blade.php:133-136]()

### Shipment Data Flow

```mermaid
sequenceDiagram
    participant Admin as Admin User
    participant SC as ShipmentController
    participant SR as ShipmentRepository
    participant OIR as OrderItemRepository
    participant DB as Database

    Admin->>SC: Submit Shipment Form (Source + Qty)
    SC->>SR: create(data)
    SR->>DB: Insert Shipment & ShipmentItems
    SR->>OIR: manageInventory(shipmentItem)
    OIR->>DB: Decrement Product Inventory at Source
    SR->>DB: Update Order Status (if complete)
    SC-->>Admin: Success Flash Message
```

Sources: [packages/Webkul/Admin/src/Resources/views/sales/shipments/create.blade.php:33-125](), [packages/Webkul/Sales/src/Repositories/OrderItemRepository.php:133-166]()

---

## Admin Interface Components

### Create Forms (Vue Components)

The admin panel uses Vue.js components to handle the dynamic nature of partial invoicing and shipments.

- **v-create-shipment**: A template-based component that opens a drawer for shipment details. It allows selecting the `inventory_source` and entering tracking info. [packages/Webkul/Admin/src/Resources/views/sales/shipments/create.blade.php:1-30]()
- **v-create-refund**: Similar to shipments, this handles the return logic and updates totals dynamically. [packages/Webkul/Admin/src/Resources/views/sales/refunds/create.blade.php:1-30]()

### Order View Integration

The main order view page (`sales/orders/view.blade.php`) acts as the orchestrator, conditionally including the creation modals/drawers based on permissions and order state.

```php
@if ($order->canInvoice() && bouncer()->hasPermission('sales.invoices.create'))
    @include('admin::sales.invoices.create')
@endif

@if ($order->canShip() && bouncer()->hasPermission('sales.shipments.create'))
    @include('admin::sales.shipments.create')
@endif
```
[packages/Webkul/Admin/src/Resources/views/sales/orders/view.blade.php:53-66]()

Sources: [packages/Webkul/Admin/src/Resources/views/sales/orders/view.blade.php:53-66](), [packages/Webkul/Admin/src/Resources/views/sales/shipments/create.blade.php:1-30]()

---

## Email Notifications

Bagisto triggers email notifications for both invoices and shipments.

- **InvoicedNotification**: Sent when an invoice is created or a duplicate is requested. [packages/Webkul/Admin/src/Http/Controllers/Sales/InvoiceController.php:127-130]()
- **Event Listeners**: Listeners in `Webkul\Admin\Listeners\Invoice` and `Webkul\Shop\Listeners\Shipment` handle the dispatching of these emails.
- **Duplicate Invoices**: Administrators can send a duplicate invoice to any email address via a dedicated modal in the invoice view. [packages/Webkul/Admin/src/Resources/views/sales/invoices/view.blade.php:52-104]()

Sources: [packages/Webkul/Admin/src/Http/Controllers/Sales/InvoiceController.php:119-135](), [packages/Webkul/Admin/src/Resources/views/sales/invoices/view.blade.php:52-104]()

---

## Technical Summary Table

| Feature | Primary Class | Key Method |
|---------|---------------|------------|
| **Invoice Creation** | `InvoiceRepository` | `create(array $data)` |
| **Shipment Creation** | `ShipmentRepository` | `create(array $data)` |
| **Inventory Logic** | `OrderItemRepository` | `returnQtyToProductInventory()` |
| **PDF Handling** | `InvoiceController` | `printInvoice(int $id)` |
| **Partial Qty Calc** | `OrderItemRepository` | `collectTotals(OrderItem $item)` |
| **Order Status Update**| `OrderRepository` | `updateOrderStatus(Order $order)` |

Sources: [packages/Webkul/Sales/src/Repositories/InvoiceRepository.php:44-45](), [packages/Webkul/Sales/src/Repositories/OrderItemRepository.php:23-24](), [packages/Webkul/Sales/src/Repositories/OrderRepository.php:186-186]()

---

# Page: Refunds and Transactions

# Refunds and Transactions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/Http/Controllers/Sales/InvoiceController.php](packages/Webkul/Admin/src/Http/Controllers/Sales/InvoiceController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Sales/OrderController.php](packages/Webkul/Admin/src/Http/Controllers/Sales/OrderController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Sales/RefundController.php](packages/Webkul/Admin/src/Http/Controllers/Sales/RefundController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Sales/ShipmentController.php](packages/Webkul/Admin/src/Http/Controllers/Sales/ShipmentController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Sales/TransactionController.php](packages/Webkul/Admin/src/Http/Controllers/Sales/TransactionController.php)
- [packages/Webkul/Admin/src/Http/Resources/TransactionResource.php](packages/Webkul/Admin/src/Http/Resources/TransactionResource.php)
- [packages/Webkul/Admin/src/Listeners/Admin.php](packages/Webkul/Admin/src/Listeners/Admin.php)
- [packages/Webkul/Admin/src/Listeners/Invoice.php](packages/Webkul/Admin/src/Listeners/Invoice.php)
- [packages/Webkul/Admin/src/Listeners/Order.php](packages/Webkul/Admin/src/Listeners/Order.php)
- [packages/Webkul/Admin/src/Listeners/Refund.php](packages/Webkul/Admin/src/Listeners/Refund.php)
- [packages/Webkul/Admin/src/Listeners/Shipment.php](packages/Webkul/Admin/src/Listeners/Shipment.php)
- [packages/Webkul/Admin/src/Mail/Order/InvoicedNotification.php](packages/Webkul/Admin/src/Mail/Order/InvoicedNotification.php)
- [packages/Webkul/Admin/src/Providers/EventServiceProvider.php](packages/Webkul/Admin/src/Providers/EventServiceProvider.php)
- [packages/Webkul/Admin/src/Resources/views/sales/invoices/index.blade.php](packages/Webkul/Admin/src/Resources/views/sales/invoices/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/sales/refunds/index.blade.php](packages/Webkul/Admin/src/Resources/views/sales/refunds/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/sales/shipments/index.blade.php](packages/Webkul/Admin/src/Resources/views/sales/shipments/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/sales/transactions/index.blade.php](packages/Webkul/Admin/src/Resources/views/sales/transactions/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/settings/channels/index.blade.php](packages/Webkul/Admin/src/Resources/views/settings/channels/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/settings/roles/index.blade.php](packages/Webkul/Admin/src/Resources/views/settings/roles/index.blade.php)
- [packages/Webkul/Attribute/src/Database/Migrations/2023_07_20_185324_add_column_column_in_attribute_groups_table.php](packages/Webkul/Attribute/src/Database/Migrations/2023_07_20_185324_add_column_column_in_attribute_groups_table.php)
- [packages/Webkul/Attribute/src/Database/Migrations/2023_09_20_102635_add_inventories_group_in_attribute_groups_table.php](packages/Webkul/Attribute/src/Database/Migrations/2023_09_20_102635_add_inventories_group_in_attribute_groups_table.php)
- [packages/Webkul/Payment/src/Listeners/GenerateInvoice.php](packages/Webkul/Payment/src/Listeners/GenerateInvoice.php)
- [packages/Webkul/Paypal/src/Helpers/Ipn.php](packages/Webkul/Paypal/src/Helpers/Ipn.php)
- [packages/Webkul/Paypal/src/Http/Controllers/SmartButtonController.php](packages/Webkul/Paypal/src/Http/Controllers/SmartButtonController.php)
- [packages/Webkul/Paypal/src/Http/Controllers/StandardController.php](packages/Webkul/Paypal/src/Http/Controllers/StandardController.php)
- [packages/Webkul/Paypal/src/Http/routes.php](packages/Webkul/Paypal/src/Http/routes.php)
- [packages/Webkul/Paypal/src/Payment/SmartButton.php](packages/Webkul/Paypal/src/Payment/SmartButton.php)
- [packages/Webkul/Paypal/src/Payment/Standard.php](packages/Webkul/Paypal/src/Payment/Standard.php)
- [packages/Webkul/Paypal/src/Providers/EventServiceProvider.php](packages/Webkul/Paypal/src/Providers/EventServiceProvider.php)
- [packages/Webkul/Paypal/src/Resources/views/checkout/onepage/paypal-smart-button.blade.php](packages/Webkul/Paypal/src/Resources/views/checkout/onepage/paypal-smart-button.blade.php)
- [packages/Webkul/Sales/src/Database/Factories/OrderTransactionFactory.php](packages/Webkul/Sales/src/Database/Factories/OrderTransactionFactory.php)
- [packages/Webkul/Sales/src/Models/DownloadableLinkPurchased.php](packages/Webkul/Sales/src/Models/DownloadableLinkPurchased.php)
- [packages/Webkul/Sales/src/Models/InvoiceItem.php](packages/Webkul/Sales/src/Models/InvoiceItem.php)
- [packages/Webkul/Sales/src/Models/Order.php](packages/Webkul/Sales/src/Models/Order.php)
- [packages/Webkul/Sales/src/Models/OrderItem.php](packages/Webkul/Sales/src/Models/OrderItem.php)
- [packages/Webkul/Sales/src/Models/OrderTransaction.php](packages/Webkul/Sales/src/Models/OrderTransaction.php)
- [packages/Webkul/Sales/src/Models/ShipmentItem.php](packages/Webkul/Sales/src/Models/ShipmentItem.php)
- [packages/Webkul/Sales/src/Repositories/DownloadableLinkPurchasedRepository.php](packages/Webkul/Sales/src/Repositories/DownloadableLinkPurchasedRepository.php)
- [packages/Webkul/Sales/src/Repositories/InvoiceItemRepository.php](packages/Webkul/Sales/src/Repositories/InvoiceItemRepository.php)
- [packages/Webkul/Sales/src/Repositories/InvoiceRepository.php](packages/Webkul/Sales/src/Repositories/InvoiceRepository.php)
- [packages/Webkul/Sales/src/Repositories/OrderItemRepository.php](packages/Webkul/Sales/src/Repositories/OrderItemRepository.php)
- [packages/Webkul/Sales/src/Repositories/OrderRepository.php](packages/Webkul/Sales/src/Repositories/OrderRepository.php)
- [packages/Webkul/Sales/src/Repositories/OrderTransactionRepository.php](packages/Webkul/Sales/src/Repositories/OrderTransactionRepository.php)
- [packages/Webkul/Sales/src/Repositories/RefundItemRepository.php](packages/Webkul/Sales/src/Repositories/RefundItemRepository.php)
- [packages/Webkul/Sales/src/Repositories/RefundRepository.php](packages/Webkul/Sales/src/Repositories/RefundRepository.php)
- [packages/Webkul/Sales/src/Repositories/ShipmentItemRepository.php](packages/Webkul/Sales/src/Repositories/ShipmentItemRepository.php)
- [packages/Webkul/Sales/src/Repositories/ShipmentRepository.php](packages/Webkul/Sales/src/Repositories/ShipmentRepository.php)
- [packages/Webkul/Shop/src/Listeners/Invoice.php](packages/Webkul/Shop/src/Listeners/Invoice.php)
- [packages/Webkul/Shop/src/Listeners/Order.php](packages/Webkul/Shop/src/Listeners/Order.php)
- [packages/Webkul/Shop/src/Listeners/Refund.php](packages/Webkul/Shop/src/Listeners/Refund.php)
- [packages/Webkul/Shop/src/Listeners/Shipment.php](packages/Webkul/Shop/src/Listeners/Shipment.php)
- [packages/Webkul/Shop/src/Mail/Customer/ResetPasswordNotification.php](packages/Webkul/Shop/src/Mail/Customer/ResetPasswordNotification.php)

</details>



## Purpose and Scope

This document describes the refund processing, transaction recording, and payment tracking systems in Bagisto. It details the implementation of `RefundRepository`, financial document separation (Invoice vs. Transaction vs. Refund), and the logic for handling adjustments and inventory returns.

---

## System Overview

Bagisto maintains a strict separation between different financial documents to ensure auditability and support partial operations.

- **Invoices**: Record the request for payment and the items being billed.
- **Transactions**: Record the actual movement of funds (e.g., via PayPal or Stripe) linked to an invoice.
- **Refunds**: Record the return of funds and items, managed via the `RefundRepository`.

### Code Entity Space Mapping

The following diagram maps natural language concepts to the specific PHP classes and database proxies used in the codebase.

```mermaid
graph TD
    subgraph "Logic Layer (Repositories)"
        RR["RefundRepository"]
        TR["OrderTransactionRepository"]
        IR["InvoiceRepository"]
        OR["OrderRepository"]
    end

    subgraph "Data Layer (Models/Proxies)"
        RM["RefundProxy"]
        TM["OrderTransactionProxy"]
        IM["InvoiceProxy"]
        OM["Order"]
    end

    subgraph "Controllers (Admin/Shop)"
        TC["TransactionController"]
        RC["RefundController"]
        SBC["SmartButtonController"]
    end

    RC --> RR
    TC --> TR
    SBC --> IR
    SBC --> TR

    RR -.-> RM
    TR -.-> TM
    IR -.-> IM
    OR -.-> OM
```

**Sources**: [packages/Webkul/Sales/src/Repositories/RefundRepository.php:12-33](), [packages/Webkul/Sales/src/Models/Order.php:191-212](), [packages/Webkul/Admin/src/Http/Controllers/Sales/TransactionController.php:19-31](), [packages/Webkul/Paypal/src/Http/Controllers/SmartButtonController.php:15-27]()

---

## Refund Processing

Refunds are handled by the `RefundRepository`. A refund can include specific items, shipping amounts, and manual adjustments.

### Data Flow and Inventory Management

When a refund is created, the system performs several automated tasks:
1.  **Item Calculation**: Calculates tax, discount, and totals for the specific quantities being refunded [packages/Webkul/Sales/src/Repositories/RefundRepository.php:77-102]().
2.  **Inventory Return**: If the product is stockable, the system returns the refunded quantity to the product inventory via `RefundItemRepository::returnQtyToProductInventory()` [packages/Webkul/Sales/src/Repositories/RefundRepository.php:130-147]().
3.  **Status Updates**: Updates the `qty_refunded` on the `OrderItem` and recalculates order totals [packages/Webkul/Sales/src/Repositories/RefundRepository.php:149-160]().

### Adjustment Fees and Refunds

The system supports two types of manual adjustments:
-   **Adjustment Refund**: An extra amount added to the refund (e.g., for customer satisfaction) [packages/Webkul/Sales/src/Repositories/RefundRepository.php:58-59]().
-   **Adjustment Fee**: A deduction from the refund amount (e.g., a restocking fee) [packages/Webkul/Sales/src/Repositories/RefundRepository.php:60-61]().

```mermaid
sequenceDiagram
    participant Admin
    participant RR as RefundRepository
    participant OIR as OrderItemRepository
    participant RIR as RefundItemRepository

    Admin->>RR: create(data)
    RR->>RR: Start DB Transaction
    RR->>OIR: find(order_item_id)
    RR->>RIR: create(refund_item_data)
    
    alt isStockable
        RR->>RIR: returnQtyToProductInventory()
    end
    
    RR->>OIR: collectTotals(orderItem)
    RR->>RR: collectTotals(refund)
    RR->>RR: Commit Transaction
```

**Sources**: [packages/Webkul/Sales/src/Repositories/RefundRepository.php:40-165](), [packages/Webkul/Sales/src/Repositories/OrderItemRepository.php:23-76]()

---

## Transaction Management

Transactions track the actual payment flow. While an Invoice represents a "bill," a Transaction represents the "receipt."

### Transaction Lifecycle

The `TransactionController` manages manual and automated transaction recording. A transaction is typically linked to an `Invoice`.

1.  **Creation**: A transaction record is created with a `transaction_id` (often from a gateway), `amount`, and `status` [packages/Webkul/Admin/src/Http/Controllers/Sales/TransactionController.php:92-103]().
2.  **Validation**: The system ensures the total transaction amount does not exceed the invoice's `base_grand_total` [packages/Webkul/Admin/src/Http/Controllers/Sales/TransactionController.php:78-82]().
3.  **Invoice State Transition**: If the sum of transactions for an invoice meets or exceeds its total, the invoice is marked as `paid` [packages/Webkul/Admin/src/Http/Controllers/Sales/TransactionController.php:105-117]().

### PayPal Smart Button Integration

The PayPal integration uses the `SmartButtonController` to capture orders and record transactions automatically.

-   **Create Order**: Calls the PayPal API to initiate a payment [packages/Webkul/Paypal/src/Http/Controllers/SmartButtonController.php:34-43]().
-   **Capture Order**: Finalizes the payment on PayPal's side [packages/Webkul/Paypal/src/Http/Controllers/SmartButtonController.php:50-59]().
-   **Save Order**: Upon successful capture, Bagisto creates the local Order, Invoice, and Transaction records.

**Sources**: [packages/Webkul/Admin/src/Http/Controllers/Sales/TransactionController.php:52-122](), [packages/Webkul/Paypal/src/Http/Controllers/SmartButtonController.php:50-59](), [packages/Webkul/Paypal/src/Resources/views/checkout/onepage/paypal-smart-button.blade.php:82-97]()

---

## Financial Document Separation

Bagisto uses distinct models to track different stages of the financial lifecycle of an order.

| Document Type | Code Entity | Primary Responsibility |
| :--- | :--- | :--- |
| **Order** | `Webkul\Sales\Models\Order` | Master record containing totals, addresses, and status [packages/Webkul/Sales/models/Order.php:16](). |
| **Invoice** | `Webkul\Sales\Models\Invoice` | Record of requested payment; triggers `qty_invoiced` updates [packages/Webkul/Sales/Repositories/InvoiceRepository.php:38-70](). |
| **Transaction** | `Webkul\Sales\Models\OrderTransaction` | Record of actual fund transfer; links to gateway IDs [packages/Webkul/Sales/Models/OrderTransaction.php:12](). |
| **Refund** | `Webkul\Sales\Models\Refund` | Record of returned items and funds; triggers `qty_refunded` updates [packages/Webkul/Sales/Repositories/RefundRepository.php:51-64](). |

### Financial Logic Diagram

This diagram shows how `OrderRepository` and `InvoiceRepository` interact with `OrderTransactionRepository` to finalize the financial state.

```mermaid
flowchart TD
    subgraph "Checkout Flow"
        CO["createOrder()"] --> GEN_INV["InvoiceRepository::create()"]
    end

    subgraph "Payment Verification"
        GEN_INV --> TRANS["TransactionController::store()"]
        TRANS --> CHECK_AMT{"Total Trans >= Invoice Total?"}
        CHECK_AMT -- "Yes" --> SET_PAID["invoice.state = 'paid'"]
        SET_PAID --> UPDATE_ORD["orderRepository::updateOrderStatus()"]
    end

    subgraph "Refund Flow"
        UPDATE_ORD --> REF_REQ["RefundRepository::create()"]
        REF_REQ --> INV_RET["returnQtyToProductInventory()"]
    end
```

**Sources**: [packages/Webkul/Admin/src/Http/Controllers/Sales/TransactionController.php:105-117](), [packages/Webkul/Sales/Repositories/InvoiceRepository.php:44-70](), [packages/Webkul/Sales/Repositories/RefundRepository.php:130-147]()

---

## Event Listeners

Refunds and transactions trigger events that are used for email notifications and third-party integrations.

-   **`sales.refund.save.after`**: Listened to by `Webkul\Admin\Listeners\Refund` to send refund notification emails to admins and customers [packages/Webkul/Admin/src/Providers/EventServiceProvider.php:54-56]().
-   **`sales.invoice.save.after`**: Triggers invoice notifications [packages/Webkul/Admin/src/Providers/EventServiceProvider.php:46-48]().
-   **`checkout.order.save.after`**: Initiates post-order creation logic, including admin notifications [packages/Webkul/Admin/src/Providers/EventServiceProvider.php:38-40]().

**Sources**: [packages/Webkul/Admin/src/Providers/EventServiceProvider.php:21-57](), [packages/Webkul/Admin/src/Listeners/Order.php:16-27]()

---

# Page: Dashboard and Analytics

# Dashboard and Analytics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/Exports/ReportingExport.php](packages/Webkul/Admin/src/Exports/ReportingExport.php)
- [packages/Webkul/Admin/src/Helpers/Dashboard.php](packages/Webkul/Admin/src/Helpers/Dashboard.php)
- [packages/Webkul/Admin/src/Helpers/Reporting.php](packages/Webkul/Admin/src/Helpers/Reporting.php)
- [packages/Webkul/Admin/src/Helpers/Reporting/Customer.php](packages/Webkul/Admin/src/Helpers/Reporting/Customer.php)
- [packages/Webkul/Admin/src/Helpers/Reporting/Product.php](packages/Webkul/Admin/src/Helpers/Reporting/Product.php)
- [packages/Webkul/Admin/src/Helpers/Reporting/Sale.php](packages/Webkul/Admin/src/Helpers/Reporting/Sale.php)
- [packages/Webkul/Admin/src/Http/Controllers/DashboardController.php](packages/Webkul/Admin/src/Http/Controllers/DashboardController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Reporting/Controller.php](packages/Webkul/Admin/src/Http/Controllers/Reporting/Controller.php)
- [packages/Webkul/Admin/src/Http/Controllers/Reporting/CustomerController.php](packages/Webkul/Admin/src/Http/Controllers/Reporting/CustomerController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Reporting/ProductController.php](packages/Webkul/Admin/src/Http/Controllers/Reporting/ProductController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Reporting/SaleController.php](packages/Webkul/Admin/src/Http/Controllers/Reporting/SaleController.php)
- [packages/Webkul/Admin/src/Resources/views/components/shimmer/reporting/view.blade.php](packages/Webkul/Admin/src/Resources/views/components/shimmer/reporting/view.blade.php)
- [packages/Webkul/Admin/src/Resources/views/dashboard/index.blade.php](packages/Webkul/Admin/src/Resources/views/dashboard/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/reporting/customers/index.blade.php](packages/Webkul/Admin/src/Resources/views/reporting/customers/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/reporting/products/index.blade.php](packages/Webkul/Admin/src/Resources/views/reporting/products/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/reporting/sales/index.blade.php](packages/Webkul/Admin/src/Resources/views/reporting/sales/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/reporting/view.blade.php](packages/Webkul/Admin/src/Resources/views/reporting/view.blade.php)
- [packages/Webkul/Admin/src/Routes/reporting-routes.php](packages/Webkul/Admin/src/Routes/reporting-routes.php)
- [packages/Webkul/Admin/tests/Feature/Dashboard/DashboardTest.php](packages/Webkul/Admin/tests/Feature/Dashboard/DashboardTest.php)
- [packages/Webkul/Admin/tests/Feature/Reporting/CustomersReportTest.php](packages/Webkul/Admin/tests/Feature/Reporting/CustomersReportTest.php)
- [packages/Webkul/Admin/tests/Feature/Reporting/ProductReportTest.php](packages/Webkul/Admin/tests/Feature/Reporting/ProductReportTest.php)
- [packages/Webkul/Admin/tests/Feature/Reporting/SalesReportTest.php](packages/Webkul/Admin/tests/Feature/Reporting/SalesReportTest.php)
- [packages/Webkul/Admin/tests/Feature/Sales/InvoiceTest.php](packages/Webkul/Admin/tests/Feature/Sales/InvoiceTest.php)
- [packages/Webkul/Admin/tests/Feature/Sales/OrdersTest.php](packages/Webkul/Admin/tests/Feature/Sales/OrdersTest.php)
- [packages/Webkul/Admin/tests/Feature/Sales/RefundTest.php](packages/Webkul/Admin/tests/Feature/Sales/RefundTest.php)
- [packages/Webkul/Admin/tests/Feature/Sales/ShipmentTest.php](packages/Webkul/Admin/tests/Feature/Sales/ShipmentTest.php)
- [packages/Webkul/Admin/tests/Feature/Sales/TransactionTest.php](packages/Webkul/Admin/tests/Feature/Sales/TransactionTest.php)
- [packages/Webkul/Checkout/src/Database/Factories/CartItemFactory.php](packages/Webkul/Checkout/src/Database/Factories/CartItemFactory.php)
- [packages/Webkul/Checkout/src/Database/Factories/CartPaymentFactory.php](packages/Webkul/Checkout/src/Database/Factories/CartPaymentFactory.php)
- [packages/Webkul/Sales/src/Database/Factories/InvoiceItemFactory.php](packages/Webkul/Sales/src/Database/Factories/InvoiceItemFactory.php)
- [packages/Webkul/Sales/src/Database/Factories/OrderFactory.php](packages/Webkul/Sales/src/Database/Factories/OrderFactory.php)
- [packages/Webkul/Sales/src/Database/Factories/OrderItemFactory.php](packages/Webkul/Sales/src/Database/Factories/OrderItemFactory.php)
- [packages/Webkul/Sales/src/Database/Factories/OrderPaymentFactory.php](packages/Webkul/Sales/src/Database/Factories/OrderPaymentFactory.php)

</details>



This document covers the admin dashboard and analytics functionality in Bagisto, including the dashboard interface, data aggregation, reporting metrics, and extensibility mechanisms. The system provides real-time business insights through two primary interfaces: the **Dashboard** for high-level summaries and **Reporting** for deep-dive analytics.

## Dashboard Architecture

The dashboard system consists of a controller layer, helper classes for data calculations, and Vue.js components for interactive filtering and real-time updates.

```mermaid
graph TB
    subgraph "Dashboard Frontend"
        DashboardView["dashboard/index.blade.php"]
        VueFilters["v-dashboard-filters<br/>Vue Component"]
        ChartJS["chart.js<br/>Analytics Charts"]
    end
    
    subgraph "Controller Layer"
        DashboardController["DashboardController"]
        StatsMethod["stats() method"]
        IndexMethod["index() method"]
    end
    
    subgraph "Business Logic"
        DashboardHelper["Dashboard Helper"]
        TypeFunctions["typeFunctions mapping"]
    end
    
    subgraph "Data Sources"
        OrderRepo["OrderRepository"]
        InvoiceRepo["InvoiceRepository"] 
        RefundRepo["RefundRepository"]
        ProductRepo["ProductRepository"]
        CustomerRepo["CustomerRepository"]
    end
    
    DashboardView --> VueFilters
    DashboardView --> ChartJS
    VueFilters --> DashboardController
    DashboardController --> StatsMethod
    DashboardController --> IndexMethod
    StatsMethod --> DashboardHelper
    DashboardHelper --> TypeFunctions
    TypeFunctions --> OrderRepo
    TypeFunctions --> InvoiceRepo
    TypeFunctions --> RefundRepo
    TypeFunctions --> ProductRepo
    TypeFunctions --> CustomerRepo
```

Sources: [packages/Webkul/Admin/src/Resources/views/dashboard/index.blade.php:1-106](), [packages/Webkul/Admin/src/Http/Controllers/DashboardController.php:1-59]()

## Dashboard Controller and Request Handling

The `DashboardController` manages dashboard requests and coordinates data retrieval through a mapping system that connects dashboard section types to specific calculation methods.

| Dashboard Type | Helper Method | Purpose |
|---|---|---|
| `over-all` | `getOverAllStats` | Overall business metrics |
| `today` | `getTodayStats` | Current day statistics |
| `stock-threshold-products` | `getStockThresholdProducts` | Low inventory alerts |
| `total-sales` | `getSalesStats` | Sales performance data |
| `top-selling-products` | `getTopSellingProducts` | Product performance ranking |
| `top-customers` | `getTopCustomers` | Customer value analysis |

The controller uses a type-based dispatch system to handle AJAX requests for specific dashboard sections via the `stats()` method.

Sources: [packages/Webkul/Admin/src/Http/Controllers/DashboardController.php:16-23](), [packages/Webkul/Admin/src/Http/Controllers/DashboardController.php:50-58]()

## Reporting System

The Reporting system provides granular analytics across three main domains: Sales, Products, and Customers. Unlike the dashboard, the reporting views support data exporting (CSV/XLS) and interval-based grouping (Day, Month, Year).

### Reporting Logic Flow

The `Reporting` helper acts as a facade for specialized reporting classes.

```mermaid
graph LR
    ReportingHelper["Reporting Helper"]
    SaleReport["Reporting\Sale"]
    ProductReport["Reporting\Product"]
    CustomerReport["Reporting\Customer"]
    CartReport["Reporting\Cart"]

    ReportingHelper --> SaleReport
    ReportingHelper --> ProductReport
    ReportingHelper --> CustomerReport
    ReportingHelper --> CartReport

    SaleReport --> DB["Database (Orders/Invoices)"]
    ProductReport --> DB2["Database (OrderItems/Wishlist)"]
```

Sources: [packages/Webkul/Admin/src/Helpers/Reporting.php:12-24](), [packages/Webkul/Admin/src/Helpers/Reporting/Product.php:16-32]()

### Key Reporting Metrics

| Entity | Metric Type | Implementation Method | Data Source |
|---|---|---|---|
| **Sales** | Total Sales | `getTotalSalesStats` | `orders`, `order_items` |
| **Sales** | Purchase Funnel | `getPurchaseFunnelStats` | `carts` vs `orders` |
| **Product** | Sold Quantities | `getTotalSoldQuantities` | `order_items` (invoiced - refunded) |
| **Product** | Wishlist Stats | `getTotalProductsAddedToWishlist` | `wishlist` |
| **Customer** | Most Sales | `getCustomersWithMostSales` | `orders` grouped by customer |

Sources: [packages/Webkul/Admin/src/Helpers/Reporting.php:31-171](), [packages/Webkul/Admin/src/Helpers/Reporting/Product.php:76-84](), [packages/Webkul/Admin/src/Helpers/Reporting/Product.php:128-135]()

## Analytics View and Exporting

Reporting data is rendered via `admin::reporting.view`, which utilizes the `v-reporting-stats-table` Vue component. This component handles dynamic filtering and exports.

- **Interval Filtering**: Users can toggle between `day`, `month`, and `year` for time-series data.
- **Data Exporting**: Supports CSV and XLS formats via `ReportingExport`.
- **Dynamic Columns**: Columns are defined dynamically by the `Reporting` helper based on the requested metric.

Sources: [packages/Webkul/Admin/src/Resources/views/reporting/view.blade.php:6-103](), [packages/Webkul/Admin/src/Resources/views/reporting/view.blade.php:118-135](), [packages/Webkul/Admin/src/Helpers/Reporting.php:42-57]()

## Dashboard Sections and Components

The dashboard is organized into distinct sections, providing specific business insights through dedicated view templates.

### Main Dashboard Layout

The dashboard interface uses a two-column layout:

- **Left Section**: Overall Details, Today's Details, and Stock Threshold.
- **Right Section**: Store Stats (Total Sales, Top Selling Products, Top Customers).

Sources: [packages/Webkul/Admin/src/Resources/views/dashboard/index.blade.php:31-98]()

### Vue.js Filtering Component

The dashboard includes a filtering system (`v-dashboard-filters`) that provides channel selection and date range filtering.

```mermaid
graph LR
    Component["v-dashboard-filters"]
    ChannelSelect["Channel Dropdown"]
    StartDate["Start Date Picker"]
    EndDate["End Date Picker"]
    
    Component --> ChannelSelect
    Component --> StartDate
    Component --> EndDate
```

Sources: [packages/Webkul/Admin/src/Resources/views/dashboard/index.blade.php:112-153]()

## Order and Inventory Analytics Implementation

The system calculates metrics by performing aggregate queries on sales and inventory tables.

### Sold Quantities Calculation
The product reporting helper calculates net sold quantities by subtracting refunded quantities from invoiced quantities within a specific channel and date range.
Sources: [packages/Webkul/Admin/src/Helpers/Reporting/Product.php:76-84]()

### Stock Threshold
Identifies products where total inventory (summed across sources) is low, grouped by product ID and filtered by channel.
Sources: [packages/Webkul/Admin/src/Helpers/Reporting/Product.php:171-183]()

## Event-Driven Extensibility

The dashboard provides extensive customization through Laravel's event system:

- `bagisto.admin.dashboard.overall_details.before/after`
- `bagisto.admin.dashboard.todays_details.before/after`
- `bagisto.admin.dashboard.stock_threshold.before/after`
- `bagisto.admin.dashboard.store_stats.before/after`

Sources: [packages/Webkul/Admin/src/Resources/views/dashboard/index.blade.php:33-45](), [packages/Webkul/Admin/src/Resources/views/dashboard/index.blade.php:47-59](), [packages/Webkul/Admin/src/Resources/views/dashboard/index.blade.php:61-73](), [packages/Webkul/Admin/src/Resources/views/dashboard/index.blade.php:83-97]()

## Testing and Validation

Analytics accuracy is verified through feature tests that simulate order lifecycles (Cart -> Order -> Invoice -> Refund) and assert that the dashboard/reporting JSON responses reflect the correct calculations.

- **Dashboard Index**: Verified in `DashboardTest.php`.
- **Product Reports**: Verified in `ProductReportTest.php`, asserting JSON paths like `statistics.over_time.current`.

Sources: [packages/Webkul/Admin/tests/Feature/Dashboard/DashboardTest.php:22-33](), [packages/Webkul/Admin/tests/Feature/Reporting/ProductReportTest.php:160-166]()

---

# Page: RMA (Return Merchandise Authorization)

# RMA (Return Merchandise Authorization)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/DataGrids/Sales/RMA/RMADataGrid.php](packages/Webkul/Admin/src/DataGrids/Sales/RMA/RMADataGrid.php)
- [packages/Webkul/Admin/src/Http/Controllers/Sales/RMA/RequestController.php](packages/Webkul/Admin/src/Http/Controllers/Sales/RMA/RequestController.php)
- [packages/Webkul/Admin/src/Resources/views/sales/rma/returns/create.blade.php](packages/Webkul/Admin/src/Resources/views/sales/rma/returns/create.blade.php)
- [packages/Webkul/Admin/src/Resources/views/sales/rma/returns/view.blade.php](packages/Webkul/Admin/src/Resources/views/sales/rma/returns/view.blade.php)
- [packages/Webkul/RMA/src/Database/Migrations/2025_11_14_173812_create_rma_table.php](packages/Webkul/RMA/src/Database/Migrations/2025_11_14_173812_create_rma_table.php)
- [packages/Webkul/RMA/src/Helpers/Helper.php](packages/Webkul/RMA/src/Helpers/Helper.php)
- [packages/Webkul/RMA/src/Models/RMA.php](packages/Webkul/RMA/src/Models/RMA.php)
- [packages/Webkul/RMA/src/Models/RMAImage.php](packages/Webkul/RMA/src/Models/RMAImage.php)
- [packages/Webkul/Shop/src/Http/Controllers/Customer/Account/RMAController.php](packages/Webkul/Shop/src/Http/Controllers/Customer/Account/RMAController.php)
- [packages/Webkul/Shop/src/Resources/lang/ar/app.php](packages/Webkul/Shop/src/Resources/lang/ar/app.php)
- [packages/Webkul/Shop/src/Resources/lang/de/app.php](packages/Webkul/Shop/src/Resources/lang/de/app.php)
- [packages/Webkul/Shop/src/Resources/lang/en/app.php](packages/Webkul/Shop/src/Resources/lang/en/app.php)
- [packages/Webkul/Shop/src/Resources/lang/es/app.php](packages/Webkul/Shop/src/Resources/lang/es/app.php)
- [packages/Webkul/Shop/src/Resources/lang/fa/app.php](packages/Webkul/Shop/src/Resources/lang/fa/app.php)
- [packages/Webkul/Shop/src/Resources/lang/it/app.php](packages/Webkul/Shop/src/Resources/lang/it/app.php)
- [packages/Webkul/Shop/src/Resources/lang/ja/app.php](packages/Webkul/Shop/src/Resources/lang/ja/app.php)
- [packages/Webkul/Shop/src/Resources/lang/nl/app.php](packages/Webkul/Shop/src/Resources/lang/nl/app.php)
- [packages/Webkul/Shop/src/Resources/lang/pl/app.php](packages/Webkul/Shop/src/Resources/lang/pl/app.php)
- [packages/Webkul/Shop/src/Resources/lang/pt_BR/app.php](packages/Webkul/Shop/src/Resources/lang/pt_BR/app.php)
- [packages/Webkul/Shop/src/Resources/lang/tr/app.php](packages/Webkul/Shop/src/Resources/lang/tr/app.php)
- [packages/Webkul/Shop/src/Resources/views/customers/account/rma/create.blade.php](packages/Webkul/Shop/src/Resources/views/customers/account/rma/create.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/account/rma/view.blade.php](packages/Webkul/Shop/src/Resources/views/customers/account/rma/view.blade.php)
- [packages/Webkul/Shop/src/Resources/views/emails/customers/rma/conversation/message.blade.php](packages/Webkul/Shop/src/Resources/views/emails/customers/rma/conversation/message.blade.php)
- [packages/Webkul/Shop/src/Resources/views/emails/customers/rma/new-rma-request.blade.php](packages/Webkul/Shop/src/Resources/views/emails/customers/rma/new-rma-request.blade.php)
- [packages/Webkul/Shop/src/Resources/views/emails/customers/rma/status.blade.php](packages/Webkul/Shop/src/Resources/views/emails/customers/rma/status.blade.php)

</details>



The RMA (Return Merchandise Authorization) system in Bagisto provides a structured workflow for managing product returns, replacements, and refunds. It allows customers to initiate return requests from their accounts and enables administrators to process these requests based on predefined rules, such as return windows and product conditions.

## System Architecture and Data Flow

The RMA system is built on a modular architecture involving the `Webkul\RMA` package for core logic and models, with controllers distributed between `Webkul\Shop` and `Webkul\Admin` to handle frontend and backend interactions respectively.

### RMA Lifecycle Diagram

This diagram illustrates the transition of an RMA request from creation to final resolution.

```mermaid
graph TD
    "Customer" -- "Submit Request" --> "RMA_Model[RMA]"
    "RMA_Model[RMA]" -- "Initial Status" --> "DefaultRMAStatusEnum::PENDING"
    "Admin_RequestController::store()" -- "Review" --> "Status_Update"
    "Status_Update" -- "Approve" --> "DefaultRMAStatusEnum::APPROVED"
    "Status_Update" -- "Decline" --> "DefaultRMAStatusEnum::DECLINED"
    "DefaultRMAStatusEnum::APPROVED" -- "Receive Package" --> "DefaultRMAStatusEnum::RECEIVED"
    "DefaultRMAStatusEnum::RECEIVED" -- "Resolve" --> "DefaultRMAStatusEnum::SOLVED"
    "DefaultRMAStatusEnum::SOLVED" -- "Final State" --> "Closed"
```

**Sources:**
- `packages/Webkul/RMA/src/Models/RMA.php` [1-50]()
- `packages/Webkul/Admin/src/Http/Controllers/Sales/RMA/RequestController.php` [1-100]()

## Core Components

### RMA Model and Data Structure
The `RMA` model is the central entity storing return request details, including order references, status, and resolution types.

| Field | Description |
|-------|-------------|
| `status` | Current state defined by `DefaultRMAStatusEnum`. |
| `resolution` | Type of resolution (Refund, Replacement, or Repair). |
| `condition` | Package condition (Packed or Open). |
| `order_id` | Foreign key to the original order. |

**Sources:**
- `packages/Webkul/RMA/src/Models/RMA.php` [1-30]()
- `packages/Webkul/RMA/src/Database/Migrations/2025_11_14_173812_create_rma_table.php` [1-40]()

### Enums and Constants
The system uses Enums to maintain strict state management:
- **`DefaultRMAStatusEnum`**: Manages states such as `Pending`, `Approved`, `Declined`, `Received`, and `Solved`. [packages/Webkul/Admin/src/Resources/views/sales/rma/returns/view.blade.php:3-3]()
- **`DefaultRMAResolution`**: Defines the requested outcome: `Refund`, `Replacement`, or `Repair`. [packages/Webkul/Admin/src/Resources/views/sales/rma/returns/view.blade.php:2-2]()

## Implementation Details

### Return Window Rules
The `Webkul\RMA\Helpers\Helper` class contains the logic to determine if a product is eligible for return based on the "Return Window" configuration. This typically checks the difference between the current date and the order delivery date against the allowed days set in the system configuration.

**Sources:**
- `packages/Webkul/RMA/src/Helpers/Helper.php` [1-100]()

### Controller Logic (Shop vs Admin)

#### Shop RMAController
Handles customer-facing actions.
- `index()`: Lists the customer's RMA requests.
- `create()`: Displays the form to select order items for return.
- `store()`: Validates and persists the RMA request, including uploading images via `RMAImage` model.

#### Admin RequestController
Handles backend processing.
- `view()`: Provides a detailed view of the RMA, including package condition and additional fields. [packages/Webkul/Admin/src/Resources/views/sales/rma/returns/view.blade.php:14-14]()
- `update()`: Allows the admin to change statuses and add remarks.

**Sources:**
- `packages/Webkul/Shop/src/Http/Controllers/Customer/Account/RMAController.php` [1-150]()
- `packages/Webkul/Admin/src/Http/Controllers/Sales/RMA/RequestController.php` [1-120]()

## Code-to-Entity Mapping

The following diagram maps high-level RMA concepts to specific classes and files within the Bagisto codebase.

```mermaid
classDiagram
    class RMA_Request {
        <<Model>>
        Webkul\RMA\Models\RMA
        +status: DefaultRMAStatusEnum
        +resolution: DefaultRMAResolution
    }
    class RMA_Images {
        <<Model>>
        Webkul\RMA\Models\RMAImage
        +path: string
    }
    class Shop_UI {
        <<Controller>>
        Webkul\Shop\Http\Controllers\Customer\Account\RMAController
        +store()
        +create()
    }
    class Admin_Management {
        <<Controller>>
        Webkul\Admin\Http\Controllers\Sales\RMA\RequestController
        +update()
    }
    class DataGrid {
        <<Component>>
        Webkul\Admin\DataGrids\Sales\RMA\RMADataGrid
    }

    RMA_Request "1" *-- "many" RMA_Images : has
    Shop_UI ..> RMA_Request : creates
    Admin_Management ..> RMA_Request : updates
    DataGrid ..> RMA_Request : displays
```

**Sources:**
- `packages/Webkul/RMA/src/Models/RMA.php` [1-20]()
- `packages/Webkul/RMA/src/Models/RMAImage.php` [1-15]()
- `packages/Webkul/Admin/src/DataGrids/Sales/RMA/RMADataGrid.php` [1-50]()

## Notifications and Communication

The RMA system triggers several email notifications to keep both customers and admins informed of status changes.

- **New RMA Request**: Sent to the admin when a customer submits a new request. [packages/Webkul/Shop/src/Resources/views/emails/customers/rma/new-rma-request.blade.php:1-20]()
- **Status Update**: Sent to the customer when the admin changes the RMA status (e.g., from Pending to Approved). [packages/Webkul/Shop/src/Resources/views/emails/customers/rma/status.blade.php:1-20]()
- **Conversation Messages**: Notifies parties when a new message is added to the RMA discussion thread. [packages/Webkul/Shop/src/Resources/views/emails/customers/rma/conversation/message.blade.php:1-20]()

## User Interface Components

### Admin View
The admin view utilizes a Vue component `<v-admin-rma-view>` to handle the dynamic display of RMA details, including:
- **Package Condition**: Displays whether the item is "Packed" or "Open". [packages/Webkul/Admin/src/Resources/views/sales/rma/returns/view.blade.php:99-103]()
- **Additional Fields**: Renders custom fields defined in the RMA configuration. [packages/Webkul/Admin/src/Resources/views/sales/rma/returns/view.blade.php:105-111]()
- **Images**: Displays proof images uploaded by the customer. [packages/Webkul/Admin/src/Resources/views/sales/rma/returns/view.blade.php:119-128]()

**Sources:**
- `packages/Webkul/Admin/src/Resources/views/sales/rma/returns/view.blade.php` [6-130]()

---

# Page: Customer Experience

# Customer Experience

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/Resources/assets/css/app.css](packages/Webkul/Admin/src/Resources/assets/css/app.css)
- [packages/Webkul/Admin/src/Resources/assets/fonts/bagisto-admin.woff](packages/Webkul/Admin/src/Resources/assets/fonts/bagisto-admin.woff)
- [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php](packages/Webkul/Shop/src/Http/Controllers/API/CartController.php)
- [packages/Webkul/Shop/src/Http/Controllers/API/CategoryController.php](packages/Webkul/Shop/src/Http/Controllers/API/CategoryController.php)
- [packages/Webkul/Shop/src/Http/Controllers/API/WishlistController.php](packages/Webkul/Shop/src/Http/Controllers/API/WishlistController.php)
- [packages/Webkul/Shop/src/Http/Resources/CartItemResource.php](packages/Webkul/Shop/src/Http/Resources/CartItemResource.php)
- [packages/Webkul/Shop/src/Http/Resources/CartResource.php](packages/Webkul/Shop/src/Http/Resources/CartResource.php)
- [packages/Webkul/Shop/src/Http/Resources/ProductResource.php](packages/Webkul/Shop/src/Http/Resources/ProductResource.php)
- [packages/Webkul/Shop/src/Http/Resources/WishlistResource.php](packages/Webkul/Shop/src/Http/Resources/WishlistResource.php)
- [packages/Webkul/Shop/src/Resources/views/checkout/cart/index.blade.php](packages/Webkul/Shop/src/Resources/views/checkout/cart/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/checkout/cart/mini-cart.blade.php](packages/Webkul/Shop/src/Resources/views/checkout/cart/mini-cart.blade.php)
- [packages/Webkul/Shop/src/Resources/views/compare/index.blade.php](packages/Webkul/Shop/src/Resources/views/compare/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/layouts/header/desktop/bottom.blade.php](packages/Webkul/Shop/src/Resources/views/components/layouts/header/desktop/bottom.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/layouts/header/desktop/top.blade.php](packages/Webkul/Shop/src/Resources/views/components/layouts/header/desktop/top.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/layouts/header/mobile/index.blade.php](packages/Webkul/Shop/src/Resources/views/components/layouts/header/mobile/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/media/index.blade.php](packages/Webkul/Shop/src/Resources/views/components/media/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/products/card.blade.php](packages/Webkul/Shop/src/Resources/views/components/products/card.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/shimmer/products/gallery.blade.php](packages/Webkul/Shop/src/Resources/views/components/shimmer/products/gallery.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/forgot-password.blade.php](packages/Webkul/Shop/src/Resources/views/customers/forgot-password.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/reset-password.blade.php](packages/Webkul/Shop/src/Resources/views/customers/reset-password.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/sign-in.blade.php](packages/Webkul/Shop/src/Resources/views/customers/sign-in.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/sign-up.blade.php](packages/Webkul/Shop/src/Resources/views/customers/sign-up.blade.php)
- [packages/Webkul/Shop/src/Resources/views/products/view.blade.php](packages/Webkul/Shop/src/Resources/views/products/view.blade.php)
- [packages/Webkul/Shop/src/Resources/views/products/view/gallery.blade.php](packages/Webkul/Shop/src/Resources/views/products/view/gallery.blade.php)
- [packages/Webkul/Shop/src/Resources/views/products/view/reviews.blade.php](packages/Webkul/Shop/src/Resources/views/products/view/reviews.blade.php)
- [packages/Webkul/Shop/src/Routes/api.php](packages/Webkul/Shop/src/Routes/api.php)
- [public/themes/admin/default/build/manifest.json](public/themes/admin/default/build/manifest.json)
- [public/themes/shop/default/build/manifest.json](public/themes/shop/default/build/manifest.json)

</details>



## Purpose and Scope

This document provides a high-level technical overview of the customer-facing systems in Bagisto. The customer experience is built on a hybrid architecture combining server-side Blade templates with a robust REST API that powers interactive Vue.js components. This design ensures SEO-friendliness while providing a modern, single-page application (SPA) feel for critical interactions like cart management and product filtering.

This page serves as the parent entry point for the following specialized topics:
- **[Shop API Endpoints](#8.1)**: Details on the REST API routes in `api.php` and the `JsonResource` transformers.
- **[Product Display and Interaction](#8.2)**: Technical details on the product view lifecycle, galleries, and type-specific interactions.
- **[Wishlist and Compare](#8.3)**: Implementation of saved items and comparison logic for both guest and authenticated users.
- **[Customer Account Management](#8.4)**: Deep dive into profile management, order history, and GDPR compliance flows.

## System Architecture

The customer experience system is structured into three primary layers: the Shop API (data provider), Vue.js components (interactivity), and Blade templates (layout and SEO).

**Customer Experience Logic Flow**
```mermaid
graph TD
    subgraph "Presentation_Layer"
        Blade["view.blade.php (Layout/SEO)"]
        VProduct["v-product (Vue Component)"]
        VMiniCart["v-mini-cart (Vue Component)"]
    end

    subgraph "Application_Layer"
        CartController["CartController (API)"]
        ProductController["ProductController (API)"]
        CartFacade["Cart Facade"]
    end

    subgraph "Persistence_Layer"
        CartModel["Cart Model"]
        ProductRepo["ProductRepository"]
        DB[("Database")]
    end

    Blade --> VProduct
    VProduct -->|"axios.post('/api/checkout/cart')"| CartController
    CartController --> CartFacade
    CartFacade --> CartModel
    CartModel --> DB
    VMiniCart -->|"axios.get('/api/checkout/cart')"| CartController
    ProductController --> ProductRepo
```

Sources:
- [packages/Webkul/Shop/src/Resources/views/products/view.blade.php:69-71]()
- [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php:16-44]()
- [packages/Webkul/Shop/src/Routes/api.php:15-122]()

## Core Subsystems

### Shop API Layer
The Shop API provides RESTful endpoints for all customer-facing operations, returning JSON responses via Laravel's `JsonResource` classes like `CartResource` and `ProductResource`. These endpoints handle the heavy lifting for the frontend Vue components. For details, see [Shop API Endpoints](#8.1).

Sources:
- [packages/Webkul/Shop/src/Http/Resources/CartResource.php:16-52]()
- [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php:49-88]()

### Product Display and Interaction
Product pages are rendered using a combination of Blade for SEO meta-tags and Vue for interactive elements like the gallery and review system. The `v-product-gallery` component handles complex media like zoomable images and videos. For details, see [Product Display and Interaction](#8.2).

Sources:
- [packages/Webkul/Shop/src/Resources/views/products/view.blade.php:15-47]()
- [packages/Webkul/Shop/src/Resources/views/products/view/gallery.blade.php:27-143]()
- [packages/Webkul/Shop/src/Resources/views/products/view/reviews.blade.php:13-145]()

### Wishlist and Compare
Bagisto supports product saving and comparison for both guests and logged-in customers. While authenticated users have their data synced to the database via `WishlistRepository`, guests utilize `localStorage` for comparison persistence. For details, see [Wishlist and Compare](#8.3).

Sources:
- [packages/Webkul/Shop/src/Http/Controllers/API/WishlistController.php:28-56]()
- [packages/Webkul/Shop/src/Resources/views/components/products/card.blade.php:87-114]()
- [packages/Webkul/Shop/src/Resources/views/compare/index.blade.php:1-20]()

### Customer Account Management
The account system covers the entire lifecycle of a customer, from registration and login to managing addresses, orders, and downloadable products. It also includes GDPR-compliant data request and deletion workflows. For details, see [Customer Account Management](#8.4).

Sources:
- [packages/Webkul/Shop/src/Resources/views/customers/sign-up.blade.php:56-158]()
- [packages/Webkul/Shop/src/Http/Controllers/API/APIController.php:1-12]()

## Frontend Integration

The shop uses a Vite-powered build system to compile assets. Vue components are often defined as `text/x-template` within Blade files to allow for easy localization using Laravel's `trans()` helper while maintaining Vue's reactive capabilities.

**Component Communication Diagram**
```mermaid
graph LR
    subgraph "Shop_Frontend"
        VCard["v-product-card"]
        VProduct["v-product"]
        VMiniCart["v-mini-cart"]
    end

    subgraph "Global_Event_Bus"
        Emitter["$emitter"]
    end

    VCard -->|"addToCart()"| Emitter
    VProduct -->|"addToCart()"| Emitter
    Emitter -->|"update-mini-cart"| VMiniCart
```

Sources:
- [packages/Webkul/Shop/src/Resources/views/components/products/card.blade.php:121-132]()
- [packages/Webkul/Shop/src/Resources/views/checkout/cart/mini-cart.blade.php:1-8]()
- [public/themes/shop/default/build/manifest.json:110-123]()

## Key Resource Transformers

| Resource | File Path | Role |
|----------|-----------|------|
| `CartResource` | [packages/Webkul/Shop/src/Http/Resources/CartResource.php]() | Aggregates cart items, totals, and tax info for the UI. |
| `ProductResource` | [packages/Webkul/Shop/src/Http/Resources/ProductResource.php]() | Transforms product models into standardized JSON for cards and carousels. |
| `CartItemResource` | [packages/Webkul/Shop/src/Http/Resources/CartItemResource.php]() | Handles individual item pricing, images, and configuration options. |

Sources:
- [packages/Webkul/Shop/src/Http/Resources/CartResource.php:1-52]()
- [packages/Webkul/Shop/src/Http/Resources/ProductResource.php:1-58]()

---

# Page: Shop API Endpoints

# Shop API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/auth.php](config/auth.php)
- [config/image.php](config/image.php)
- [packages/Webkul/Admin/src/Resources/assets/css/app.css](packages/Webkul/Admin/src/Resources/assets/css/app.css)
- [packages/Webkul/Admin/src/Resources/assets/fonts/bagisto-admin.woff](packages/Webkul/Admin/src/Resources/assets/fonts/bagisto-admin.woff)
- [packages/Webkul/CMS/src/Providers/CMSServiceProvider.php](packages/Webkul/CMS/src/Providers/CMSServiceProvider.php)
- [packages/Webkul/Checkout/src/Listeners/CustomerEventsHandler.php](packages/Webkul/Checkout/src/Listeners/CustomerEventsHandler.php)
- [packages/Webkul/Checkout/src/Providers/EventServiceProvider.php](packages/Webkul/Checkout/src/Providers/EventServiceProvider.php)
- [packages/Webkul/Customer/src/Models/Customer.php](packages/Webkul/Customer/src/Models/Customer.php)
- [packages/Webkul/Installer/src/Database/Seeders/CMS/CMSPagesTableSeeder.php](packages/Webkul/Installer/src/Database/Seeders/CMS/CMSPagesTableSeeder.php)
- [packages/Webkul/Shop/src/Config/menu.php](packages/Webkul/Shop/src/Config/menu.php)
- [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php](packages/Webkul/Shop/src/Http/Controllers/API/CartController.php)
- [packages/Webkul/Shop/src/Http/Controllers/API/CategoryController.php](packages/Webkul/Shop/src/Http/Controllers/API/CategoryController.php)
- [packages/Webkul/Shop/src/Http/Controllers/API/WishlistController.php](packages/Webkul/Shop/src/Http/Controllers/API/WishlistController.php)
- [packages/Webkul/Shop/src/Http/Controllers/PageController.php](packages/Webkul/Shop/src/Http/Controllers/PageController.php)
- [packages/Webkul/Shop/src/Http/Resources/CartItemResource.php](packages/Webkul/Shop/src/Http/Resources/CartItemResource.php)
- [packages/Webkul/Shop/src/Http/Resources/CartResource.php](packages/Webkul/Shop/src/Http/Resources/CartResource.php)
- [packages/Webkul/Shop/src/Http/Resources/ProductResource.php](packages/Webkul/Shop/src/Http/Resources/ProductResource.php)
- [packages/Webkul/Shop/src/Http/Resources/WishlistResource.php](packages/Webkul/Shop/src/Http/Resources/WishlistResource.php)
- [packages/Webkul/Shop/src/Mail/ContactUs.php](packages/Webkul/Shop/src/Mail/ContactUs.php)
- [packages/Webkul/Shop/src/Resources/views/checkout/cart/index.blade.php](packages/Webkul/Shop/src/Resources/views/checkout/cart/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/checkout/cart/mini-cart.blade.php](packages/Webkul/Shop/src/Resources/views/checkout/cart/mini-cart.blade.php)
- [packages/Webkul/Shop/src/Resources/views/cms/page.blade.php](packages/Webkul/Shop/src/Resources/views/cms/page.blade.php)
- [packages/Webkul/Shop/src/Resources/views/compare/index.blade.php](packages/Webkul/Shop/src/Resources/views/compare/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/layouts/header/desktop/bottom.blade.php](packages/Webkul/Shop/src/Resources/views/components/layouts/header/desktop/bottom.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/layouts/header/desktop/top.blade.php](packages/Webkul/Shop/src/Resources/views/components/layouts/header/desktop/top.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/layouts/header/mobile/index.blade.php](packages/Webkul/Shop/src/Resources/views/components/layouts/header/mobile/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/media/index.blade.php](packages/Webkul/Shop/src/Resources/views/components/media/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/products/card.blade.php](packages/Webkul/Shop/src/Resources/views/components/products/card.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/shimmer/products/gallery.blade.php](packages/Webkul/Shop/src/Resources/views/components/shimmer/products/gallery.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/forgot-password.blade.php](packages/Webkul/Shop/src/Resources/views/customers/forgot-password.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/reset-password.blade.php](packages/Webkul/Shop/src/Resources/views/customers/reset-password.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/sign-in.blade.php](packages/Webkul/Shop/src/Resources/views/customers/sign-in.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/sign-up.blade.php](packages/Webkul/Shop/src/Resources/views/customers/sign-up.blade.php)
- [packages/Webkul/Shop/src/Resources/views/products/view.blade.php](packages/Webkul/Shop/src/Resources/views/products/view.blade.php)
- [packages/Webkul/Shop/src/Resources/views/products/view/gallery.blade.php](packages/Webkul/Shop/src/Resources/views/products/view/gallery.blade.php)
- [packages/Webkul/Shop/src/Resources/views/products/view/reviews.blade.php](packages/Webkul/Shop/src/Resources/views/products/view/reviews.blade.php)
- [packages/Webkul/Shop/src/Routes/api.php](packages/Webkul/Shop/src/Routes/api.php)
- [packages/Webkul/Shop/src/Routes/checkout-routes.php](packages/Webkul/Shop/src/Routes/checkout-routes.php)
- [packages/Webkul/Shop/src/Routes/customer-routes.php](packages/Webkul/Shop/src/Routes/customer-routes.php)
- [packages/Webkul/Shop/src/Routes/store-front-routes.php](packages/Webkul/Shop/src/Routes/store-front-routes.php)
- [packages/Webkul/User/src/Models/Admin.php](packages/Webkul/User/src/Models/Admin.php)
- [public/themes/admin/default/build/manifest.json](public/themes/admin/default/build/manifest.json)
- [public/themes/shop/default/build/manifest.json](public/themes/shop/default/build/manifest.json)

</details>



This document covers the REST API endpoints available for shop frontend operations in Bagisto. The Shop API provides JSON-based HTTP endpoints for cart management, product data, categories, wishlist, comparison, and customer reviews.

For Vue.js component integration, see [Product Display and Interaction](8.2). For checkout-specific APIs, see [Checkout Process](6.3). For admin APIs, see separate admin documentation.

## API Architecture Overview

The Shop API consists of RESTful JSON endpoints defined in [packages/Webkul/Shop/src/Routes/api.php:15-122](). All controllers extend the `APIController` base class and return responses through Laravel's `JsonResource` classes.

### API Controller Structure

```mermaid
graph TB
    subgraph "Base Controllers"
        APIController["APIController<br/>packages/Webkul/Shop/src/Http/Controllers/API/APIController.php"]
    end

    subgraph "Shop API Controllers"
        CartController["CartController<br/>packages/Webkul/Shop/src/Http/Controllers/API/CartController.php"]
        ProductController["ProductController<br/>packages/Webkul/Shop/src/Http/Controllers/API/ProductController.php"] 
        ReviewController["ReviewController<br/>packages/Webkul/Shop/src/Http/Controllers/API/ReviewController.php"]
        WishlistController["WishlistController<br/>packages/Webkul/Shop/src/Http/Controllers/API/WishlistController.php"]
        CompareController["CompareController<br/>packages/Webkul/Shop/src/Http/Controllers/API/CompareController.php"]
        CategoryController["CategoryController<br/>packages/Webkul/Shop/src/Http/Controllers/API/CategoryController.php"]
    end
    
    APIController --> CartController
    APIController --> ProductController
    APIController --> ReviewController
    APIController --> WishlistController
    APIController --> CompareController
    APIController --> CategoryController
    
    CartController --> CartFacade["Webkul\Checkout\Facades\Cart"]
    WishlistController --> WishlistRepository["Webkul\Customer\Repositories\WishlistRepository"] 
    CategoryController --> CategoryRepository["Webkul\Category\Repositories\CategoryRepository"]
```

**Sources:** [packages/Webkul/Shop/src/Routes/api.php:15-122](), [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php:16-26]()

### Complete Route Structure

| Route Pattern | Method | Controller Method | Authentication |
|--------------|--------|------------------|----------------|
| `/api/categories` | GET | `CategoryController@index` | None |
| `/api/categories/tree` | GET | `CategoryController@tree` | None |
| `/api/categories/attributes` | GET | `CategoryController@getAttributes` | None |
| `/api/categories/max-price/{id?}` | GET | `CategoryController@getProductMaxPrice` | None |
| `/api/products` | GET | `ProductController@index` | None |
| `/api/product/{id}/reviews` | GET | `ReviewController@index` | None |
| `/api/product/{id}/review` | POST | `ReviewController@store` | Optional |
| `/api/checkout/cart` | GET | `CartController@index` | None |
| `/api/checkout/cart` | POST | `CartController@store` | None |
| `/api/checkout/cart` | PUT | `CartController@update` | None |
| `/api/checkout/cart` | DELETE | `CartController@destroy` | None |
| `/api/checkout/cart/selected` | DELETE | `CartController@destroySelected` | None |
| `/api/checkout/cart/move-to-wishlist` | POST | `CartController@moveToWishlist` | None |
| `/api/checkout/cart/coupon` | POST | `CartController@storeCoupon` | None |
| `/api/checkout/cart/estimate-shipping-methods` | POST | `CartController@estimateShippingMethods` | None |
| `/api/customer/wishlist` | GET | `WishlistController@index` | Customer |
| `/api/customer/wishlist` | POST | `WishlistController@store` | Customer |
| `/api/customer/wishlist/{id}/move-to-cart` | POST | `WishlistController@moveToCart` | Customer |

**Sources:** [packages/Webkul/Shop/src/Routes/api.php:15-122]()

## Cart API Endpoints

The `CartController` manages shopping cart operations through the `Cart` facade [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php:8]().

### Cart Request/Response Flow

```mermaid
sequenceDiagram
    participant Client
    participant CartController["CartController"]
    participant CartFacade["Webkul\Checkout\Facades\Cart"]
    participant CartResource["Webkul\Shop\Http\Resources\CartResource"]
    
    Client->>CartController: "POST /api/checkout/cart"
    CartController->>CartController: "validate(product_id, quantity)"
    CartController->>CartFacade: "addProduct(product, data)"
    CartFacade->>CartFacade: "collectTotals()"
    CartFacade->>CartController: "return CartModel"
    CartController->>CartResource: "new CartResource(cart)"
    CartResource->>Client: "JSON response"
```

**Sources:** [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php:49-88](), [packages/Webkul/Shop/src/Http/Resources/CartResource.php:1-50]()

### Cart Endpoint Details

#### GET /api/checkout/cart - Retrieve Current Cart
**Controller Method:** `CartController@index` [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php:31-44](). Returns `CartResource` containing items, totals, and addresses.

#### POST /api/checkout/cart - Add Item to Cart
**Controller Method:** `CartController@store` [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php:49-88]().
- **Parameters:** `product_id` (required), `quantity`, `is_buy_now`.
- **Behavior:** If `is_buy_now` is 1, it deactivates the current cart before adding the product to initiate a fresh checkout flow [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php:66-70]().

#### PUT /api/checkout/cart - Update Cart Items
**Controller Method:** `CartController@update` [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php:148-164](). Updates quantities for items in the cart using `Cart::updateItems()`.

#### POST /api/checkout/cart/coupon - Apply Coupon
**Controller Method:** `CartController@storeCoupon` [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php:212-247]().
Validates the coupon code via `CartRuleCouponRepository` [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php:220]().

**Sources:** [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php:31-247]()

## Category API Endpoints

The `CategoryController` provides hierarchical data and filter metadata.

#### GET /api/categories/tree - Hierarchical Tree
**Controller Method:** `CategoryController@tree` [packages/Webkul/Shop/src/Http/Controllers/API/CategoryController.php:51-56](). Returns a nested structure of categories.

#### GET /api/categories/attributes - Filterable Attributes
**Controller Method:** `CategoryController@getAttributes` [packages/Webkul/Shop/src/Http/Controllers/API/CategoryController.php:61-76](). Returns attributes configured as "filterable" for the layered navigation.

#### GET /api/categories/max-price/{id?} - Price Range
**Controller Method:** `CategoryController@getProductMaxPrice` [packages/Webkul/Shop/src/Http/Controllers/API/CategoryController.php:111-124](). Returns the maximum product price in a category for price slider initialization.

**Sources:** [packages/Webkul/Shop/src/Http/Controllers/API/CategoryController.php:16-125]()

## Wishlist API Endpoints

The `WishlistController` manages customer-specific saved items. All endpoints require the `customer` middleware [packages/Webkul/Shop/src/Routes/api.php:101]().

#### GET /api/customer/wishlist - List Items
**Controller Method:** `WishlistController@index` [packages/Webkul/Shop/src/Http/Controllers/API/WishlistController.php:28-40](). Returns `WishlistResource` collection.

#### POST /api/customer/wishlist - Toggle Item
**Controller Method:** `WishlistController@store` [packages/Webkul/Shop/src/Http/Controllers/API/WishlistController.php:45-87](). 
- **Behavior:** If the product is already in the wishlist, it is removed; otherwise, it is added.

#### POST /api/customer/wishlist/{id}/move-to-cart - Move to Cart
**Controller Method:** `WishlistController@moveToCart` [packages/Webkul/Shop/src/Http/Controllers/API/WishlistController.php:94-135](). Moves an item from the wishlist to the active cart.

**Sources:** [packages/Webkul/Shop/src/Http/Controllers/API/WishlistController.php:14-209](), [packages/Webkul/Shop/src/Routes/api.php:101-121]()

## JSON Resource Transformers

Bagisto uses Laravel JSON Resources to transform Eloquent models into consistent API responses.

| Resource Class | Purpose | Path |
|----------------|---------|------|
| `CartResource` | Main cart data and totals | [packages/Webkul/Shop/src/Http/Resources/CartResource.php]() |
| `CartItemResource` | Individual cart line items | [packages/Webkul/Shop/src/Http/Resources/CartItemResource.php]() |
| `ProductResource` | Product data including prices and images | [packages/Webkul/Shop/src/Http/Resources/ProductResource.php]() |
| `WishlistResource` | Customer wishlist item structure | [packages/Webkul/Shop/src/Http/Resources/WishlistResource.php]() |

**Sources:** [packages/Webkul/Shop/src/Http/Resources/CartResource.php:1-50](), [packages/Webkul/Shop/src/Http/Resources/CartItemResource.php:1-40]()

---

# Page: Product Display and Interaction

# Product Display and Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/Resources/assets/css/app.css](packages/Webkul/Admin/src/Resources/assets/css/app.css)
- [packages/Webkul/Admin/src/Resources/assets/fonts/bagisto-admin.woff](packages/Webkul/Admin/src/Resources/assets/fonts/bagisto-admin.woff)
- [packages/Webkul/Admin/src/Resources/views/components/quantity-changer/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/quantity-changer/index.blade.php)
- [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php](packages/Webkul/Shop/src/Http/Controllers/API/CartController.php)
- [packages/Webkul/Shop/src/Http/Controllers/API/CategoryController.php](packages/Webkul/Shop/src/Http/Controllers/API/CategoryController.php)
- [packages/Webkul/Shop/src/Http/Controllers/API/WishlistController.php](packages/Webkul/Shop/src/Http/Controllers/API/WishlistController.php)
- [packages/Webkul/Shop/src/Http/Resources/CartItemResource.php](packages/Webkul/Shop/src/Http/Resources/CartItemResource.php)
- [packages/Webkul/Shop/src/Http/Resources/CartResource.php](packages/Webkul/Shop/src/Http/Resources/CartResource.php)
- [packages/Webkul/Shop/src/Http/Resources/ProductResource.php](packages/Webkul/Shop/src/Http/Resources/ProductResource.php)
- [packages/Webkul/Shop/src/Http/Resources/WishlistResource.php](packages/Webkul/Shop/src/Http/Resources/WishlistResource.php)
- [packages/Webkul/Shop/src/Resources/assets/js/plugins/shop.js](packages/Webkul/Shop/src/Resources/assets/js/plugins/shop.js)
- [packages/Webkul/Shop/src/Resources/views/checkout/cart/index.blade.php](packages/Webkul/Shop/src/Resources/views/checkout/cart/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/checkout/cart/mini-cart.blade.php](packages/Webkul/Shop/src/Resources/views/checkout/cart/mini-cart.blade.php)
- [packages/Webkul/Shop/src/Resources/views/compare/index.blade.php](packages/Webkul/Shop/src/Resources/views/compare/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/layouts/header/desktop/bottom.blade.php](packages/Webkul/Shop/src/Resources/views/components/layouts/header/desktop/bottom.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/layouts/header/desktop/top.blade.php](packages/Webkul/Shop/src/Resources/views/components/layouts/header/desktop/top.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/layouts/header/mobile/index.blade.php](packages/Webkul/Shop/src/Resources/views/components/layouts/header/mobile/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/media/index.blade.php](packages/Webkul/Shop/src/Resources/views/components/media/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/products/card.blade.php](packages/Webkul/Shop/src/Resources/views/components/products/card.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/quantity-changer/index.blade.php](packages/Webkul/Shop/src/Resources/views/components/quantity-changer/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/range-slider/index.blade.php](packages/Webkul/Shop/src/Resources/views/components/range-slider/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/shimmer/products/gallery.blade.php](packages/Webkul/Shop/src/Resources/views/components/shimmer/products/gallery.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/forgot-password.blade.php](packages/Webkul/Shop/src/Resources/views/customers/forgot-password.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/reset-password.blade.php](packages/Webkul/Shop/src/Resources/views/customers/reset-password.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/sign-in.blade.php](packages/Webkul/Shop/src/Resources/views/customers/sign-in.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/sign-up.blade.php](packages/Webkul/Shop/src/Resources/views/customers/sign-up.blade.php)
- [packages/Webkul/Shop/src/Resources/views/products/prices/bundle.blade.php](packages/Webkul/Shop/src/Resources/views/products/prices/bundle.blade.php)
- [packages/Webkul/Shop/src/Resources/views/products/prices/configurable.blade.php](packages/Webkul/Shop/src/Resources/views/products/prices/configurable.blade.php)
- [packages/Webkul/Shop/src/Resources/views/products/prices/grouped.blade.php](packages/Webkul/Shop/src/Resources/views/products/prices/grouped.blade.php)
- [packages/Webkul/Shop/src/Resources/views/products/prices/index.blade.php](packages/Webkul/Shop/src/Resources/views/products/prices/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/products/view.blade.php](packages/Webkul/Shop/src/Resources/views/products/view.blade.php)
- [packages/Webkul/Shop/src/Resources/views/products/view/gallery.blade.php](packages/Webkul/Shop/src/Resources/views/products/view/gallery.blade.php)
- [packages/Webkul/Shop/src/Resources/views/products/view/reviews.blade.php](packages/Webkul/Shop/src/Resources/views/products/view/reviews.blade.php)
- [packages/Webkul/Shop/src/Resources/views/products/view/types/bundle.blade.php](packages/Webkul/Shop/src/Resources/views/products/view/types/bundle.blade.php)
- [packages/Webkul/Shop/src/Resources/views/products/view/types/configurable.blade.php](packages/Webkul/Shop/src/Resources/views/products/view/types/configurable.blade.php)
- [packages/Webkul/Shop/src/Resources/views/products/view/types/downloadable.blade.php](packages/Webkul/Shop/src/Resources/views/products/view/types/downloadable.blade.php)
- [packages/Webkul/Shop/src/Resources/views/products/view/types/grouped.blade.php](packages/Webkul/Shop/src/Resources/views/products/view/types/grouped.blade.php)
- [packages/Webkul/Shop/src/Routes/api.php](packages/Webkul/Shop/src/Routes/api.php)
- [public/themes/admin/default/build/manifest.json](public/themes/admin/default/build/manifest.json)
- [public/themes/shop/default/build/manifest.json](public/themes/shop/default/build/manifest.json)

</details>



This document covers the frontend product display system and customer interaction mechanisms in Bagisto. It focuses on how products are presented on the shop frontend, including detail pages, galleries, configurable options, and customer actions (add to cart, wishlist, compare, reviews).

## Overview

The product display system consists of Vue.js components integrated with Blade templates that handle:

- **Product Detail Pages**: Main product view with gallery, pricing, options, and actions.
- **Product Cards**: Grid/list view components for category and search pages.
- **Interactive Features**: Add to cart, wishlist, compare, reviews.
- **Product Types**: Different display logic for simple, configurable, bundle, grouped, downloadable, and booking products.
- **API Integration**: RESTful endpoints for dynamic interactions.

## Product Detail Page Architecture

The product detail page uses a hybrid Blade-Vue architecture where the initial HTML is rendered server-side for SEO, then Vue components hydrate for interactivity.

### Page Component Structure

```mermaid
graph TB
    VIEW["view.blade.php<br/>Main Product Page"]
    VPRODUCT["v-product Component<br/>Form Handler"]
    GALLERY["v-product-gallery<br/>Image/Video Display"]
    REVIEWS["v-product-reviews<br/>Review System"]
    
    TYPES["Product Type Templates"]
    SIMPLE["types/simple.blade.php"]
    CONFIG["types/configurable.blade.php"]
    BUNDLE["types/bundle.blade.php"]
    GROUPED["types/grouped.blade.php"]
    DOWNLOAD["types/downloadable.blade.php"]
    
    VIEW --> VPRODUCT
    VIEW --> GALLERY
    VIEW --> REVIEWS
    
    VPRODUCT --> TYPES
    TYPES --> SIMPLE
    TYPES --> CONFIG
    TYPES --> BUNDLE
    TYPES --> GROUPED
    TYPES --> DOWNLOAD
    
    VPRODUCT -->|"addToCart()"| CARTAPI["POST /api/checkout/cart"]
    VPRODUCT -->|"addToWishlist()"| WISHAPI["POST /api/customer/wishlist"]
    VPRODUCT -->|"addToCompare()"| COMPAREAPI["POST /api/compare-items"]
```

**Sources:** [packages/Webkul/Shop/src/Resources/views/products/view.blade.php:1-158](), [packages/Webkul/Shop/src/Resources/views/products/view/gallery.blade.php:1-24](), [packages/Webkul/Shop/src/Resources/views/products/view/reviews.blade.php:1-16]()

### SEO and Meta Content
The `view.blade.php` template pushes SEO meta tags to the layout's `meta` stack. It utilizes `Webkul\Product\Helpers\SEO` to generate JSON-LD rich snippets if enabled in the system configuration.

**Sources:** [packages/Webkul/Shop/src/Resources/views/products/view.blade.php:14-47]()

## Product Gallery System

The gallery component `v-product-gallery` handles both images and videos with responsive layouts for desktop and mobile.

### Gallery Component Architecture

```mermaid
graph LR
    GALLERY["v-product-gallery"]
    DATA["Media Data"]
    IMAGES["Gallery Images<br/>product_image()"]
    VIDEOS["Product Videos<br/>product_video()"]
    
    DESKTOP["Desktop View<br/>Vertical Thumbnails"]
    MOBILE["Mobile View<br/>Horizontal Carousel"]
    ZOOMER["x-shop::image-zoomer<br/>Modal Lightbox"]
    
    DATA --> IMAGES
    DATA --> VIDEOS
    GALLERY --> DESKTOP
    GALLERY --> MOBILE
    GALLERY --> ZOOMER
    
    IMAGES -->|"baseFile.path"| DESKTOP
    VIDEOS -->|"baseFile.path"| DESKTOP
    
    DESKTOP -->|"click"| ZOOMER
    MOBILE -->|"click"| ZOOMER
```

**Sources:** [packages/Webkul/Shop/src/Resources/views/products/view/gallery.blade.php:1-24]()

### Implementation Details
The gallery component maintains state for images and videos retrieved via the `product_image()` and `product_video()` helpers. It manages a `baseFile` object containing the currently active media's type and path.

- **Desktop**: Uses vertical thumbnails and a main display area.
- **Mobile**: Uses a horizontal carousel.
- **Zoom**: The `x-shop::image-zoomer` component provides a full-screen lightbox for high-resolution inspection.

**Sources:** [packages/Webkul/Shop/src/Resources/views/products/view/gallery.blade.php:26-80](), [packages/Webkul/Shop/src/Resources/views/products/view/gallery.blade.php:107-129]()

## Add to Cart and Buy Now Flow

The add to cart flow involves client-side validation, API submission, and UI updates.

### Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant VProduct as v-product Component
    participant API as CartController::store()
    participant Cart as Cart Facade
    participant Emitter as $emitter
    participant MiniCart as v-mini-cart
    
    User->>VProduct: Click "Add to Cart" / "Buy Now"
    VProduct->>API: axios.post('/api/checkout/cart', formData)
    
    alt is_buy_now == 1
        API->>Cart: deActivateCart()
        Cart-->>API: Redirect URL
    end
    
    API->>Cart: addProduct(product, data)
    Cart-->>API: Cart Model
    API-->>VProduct: CartResource (JSON)
    
    VProduct->>Emitter: emit('update-mini-cart', cart)
    Emitter->>MiniCart: Update items_qty / items_count
    
    alt is_buy_now == 1
        VProduct->>User: Redirect to Checkout Onepage
    end
```

**Sources:** [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php:49-88](), [packages/Webkul/Shop/src/Resources/views/checkout/cart/mini-cart.blade.php:1-47]()

### Cart API Implementation
The `CartController@store` method handles the logic for both standard cart additions and "Buy Now" requests. When `is_buy_now` is present in the request, the current cart is deactivated using `Cart::deActivateCart()` before adding the new product, ensuring a clean checkout session for the specific item.

**Sources:** [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php:66-70]()

## Product Reviews

The review system is managed by the `v-product-reviews` component, which handles listing, pagination, and submission.

### Review Submission Form
The form utilizes `x-shop::form` and `VeeValidate` for client-side validation. It supports:
- **Star Ratings**: Managed via `appliedRatings` state.
- **Image Attachments**: Uses the `image` type control for multiple file uploads.
- **Guest Reviews**: Conditionally rendered based on `catalog.products.review.guest_review` configuration.

**Sources:** [packages/Webkul/Shop/src/Resources/views/products/view/reviews.blade.php:18-136]()

## Mini Cart and Product Cards

### Mini Cart Component
The `v-mini-cart` component resides in the header and listens for cart updates. It displays a summary based on system configuration (either item quantity or item count).

**Sources:** [packages/Webkul/Shop/src/Resources/views/checkout/cart/mini-cart.blade.php:1-47]()

### Product Cards
The `v-product-card` component is used in grids and lists. It handles:
- **Lazy Loading**: Via `x-shop::media.images.lazy`.
- **Badges**: Renders "New" or "Sale" badges based on product attributes.
- **Quick Actions**: Add to wishlist and add to compare buttons.

**Sources:** [packages/Webkul/Shop/src/Resources/views/components/products/card.blade.php:13-118]()

## API Endpoints Summary

| Feature | Method | Endpoint | Controller Method |
|---------|--------|----------|-------------------|
| Add to Cart | POST | `/api/checkout/cart` | `CartController@store` |
| Update Cart | PUT | `/api/checkout/cart` | `CartController@update` |
| Remove Item | DELETE | `/api/checkout/cart` | `CartController@destroy` |
| Wishlist Toggle | POST | `/api/customer/wishlist` | `WishlistController@store` |
| Submit Review | POST | `/api/product/{id}/review` | `ReviewController@store` |

**Sources:** [packages/Webkul/Shop/src/Http/Controllers/API/CartController.php:16-164](), [packages/Webkul/Shop/src/Routes/api.php:1-100]()

---

# Page: Wishlist and Compare

# Wishlist and Compare

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/Http/Controllers/Customers/AddressController.php](packages/Webkul/Admin/src/Http/Controllers/Customers/AddressController.php)
- [packages/Webkul/Admin/src/Http/Requests/AddressRequest.php](packages/Webkul/Admin/src/Http/Requests/AddressRequest.php)
- [packages/Webkul/Admin/src/Http/Requests/CartAddressRequest.php](packages/Webkul/Admin/src/Http/Requests/CartAddressRequest.php)
- [packages/Webkul/Admin/src/Resources/views/customers/customers/index/create.blade.php](packages/Webkul/Admin/src/Resources/views/customers/customers/index/create.blade.php)
- [packages/Webkul/Admin/src/Resources/views/customers/customers/view/address/create.blade.php](packages/Webkul/Admin/src/Resources/views/customers/customers/view/address/create.blade.php)
- [packages/Webkul/Admin/src/Resources/views/customers/customers/view/address/edit.blade.php](packages/Webkul/Admin/src/Resources/views/customers/customers/view/address/edit.blade.php)
- [packages/Webkul/Admin/src/Resources/views/customers/customers/view/edit.blade.php](packages/Webkul/Admin/src/Resources/views/customers/customers/view/edit.blade.php)
- [packages/Webkul/Core/src/Database/Migrations/2024_03_07_193421_rename_address1_column_in_addresses_table.php](packages/Webkul/Core/src/Database/Migrations/2024_03_07_193421_rename_address1_column_in_addresses_table.php)
- [packages/Webkul/Customer/src/Repositories/CustomerAddressRepository.php](packages/Webkul/Customer/src/Repositories/CustomerAddressRepository.php)
- [packages/Webkul/Customer/src/Repositories/WishlistRepository.php](packages/Webkul/Customer/src/Repositories/WishlistRepository.php)
- [packages/Webkul/Customer/src/Rules/VatIdRule.php](packages/Webkul/Customer/src/Rules/VatIdRule.php)
- [packages/Webkul/Customer/src/Rules/VatValidator.php](packages/Webkul/Customer/src/Rules/VatValidator.php)
- [packages/Webkul/Shop/src/Http/Controllers/API/AddressController.php](packages/Webkul/Shop/src/Http/Controllers/API/AddressController.php)
- [packages/Webkul/Shop/src/Http/Controllers/API/CompareController.php](packages/Webkul/Shop/src/Http/Controllers/API/CompareController.php)
- [packages/Webkul/Shop/src/Http/Controllers/Customer/Account/AddressController.php](packages/Webkul/Shop/src/Http/Controllers/Customer/Account/AddressController.php)
- [packages/Webkul/Shop/src/Http/Requests/CartAddressRequest.php](packages/Webkul/Shop/src/Http/Requests/CartAddressRequest.php)
- [packages/Webkul/Shop/src/Http/Requests/Customer/AddressRequest.php](packages/Webkul/Shop/src/Http/Requests/Customer/AddressRequest.php)
- [packages/Webkul/Shop/src/Http/Resources/AddressResource.php](packages/Webkul/Shop/src/Http/Resources/AddressResource.php)
- [packages/Webkul/Shop/src/Resources/views/components/shimmer/compare/attribute.blade.php](packages/Webkul/Shop/src/Resources/views/components/shimmer/compare/attribute.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/shimmer/compare/index.blade.php](packages/Webkul/Shop/src/Resources/views/components/shimmer/compare/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/shimmer/customers/account/wishlist/index.blade.php](packages/Webkul/Shop/src/Resources/views/components/shimmer/customers/account/wishlist/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/shimmer/products/reviews/card.blade.php](packages/Webkul/Shop/src/Resources/views/components/shimmer/products/reviews/card.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/account/addresses/create.blade.php](packages/Webkul/Shop/src/Resources/views/customers/account/addresses/create.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/account/addresses/edit.blade.php](packages/Webkul/Shop/src/Resources/views/customers/account/addresses/edit.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/account/addresses/index.blade.php](packages/Webkul/Shop/src/Resources/views/customers/account/addresses/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/account/downloadable_products/index.blade.php](packages/Webkul/Shop/src/Resources/views/customers/account/downloadable_products/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/account/orders/index.blade.php](packages/Webkul/Shop/src/Resources/views/customers/account/orders/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/account/orders/view.blade.php](packages/Webkul/Shop/src/Resources/views/customers/account/orders/view.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/account/profile/edit.blade.php](packages/Webkul/Shop/src/Resources/views/customers/account/profile/edit.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/account/profile/index.blade.php](packages/Webkul/Shop/src/Resources/views/customers/account/profile/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/account/reviews/index.blade.php](packages/Webkul/Shop/src/Resources/views/customers/account/reviews/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/account/wishlist/index.blade.php](packages/Webkul/Shop/src/Resources/views/customers/account/wishlist/index.blade.php)

</details>



This document describes the Wishlist and Compare features in Bagisto, which allow customers to save products for later consideration and compare product attributes side-by-side.

**Scope:** This page covers the wishlist and product comparison systems, including their database models, API endpoints, frontend components, and state management. For customer account management features, see [Customer Account Management](#8.4). For product display and general interaction, see [Product Display and Interaction](#8.2).

## System Overview

Bagisto provides two distinct product collection features:

- **Wishlist**: A customer-only feature for saving desired products with authentication required.
- **Compare**: A product comparison feature supporting both authenticated customers (server-side storage) and guest users (localStorage).

Both systems integrate with the product card component and provide REST API endpoints for Vue.js frontend components.

**Key Differences:**

| Feature | Wishlist | Compare |
|---------|----------|---------|
| Authentication | Required | Optional |
| Guest Support | No | Yes (localStorage) |
| Storage | Database only | Database + localStorage |
| Purpose | Save for later purchase | Side-by-side attribute comparison |
| Configuration | `customer.settings.wishlist.wishlist_option` | `catalog.products.settings.compare_option` |

Sources: [packages/Webkul/Shop/src/Http/Controllers/API/CompareController.php:1-147](), [packages/Webkul/Customer/src/Repositories/WishlistRepository.php:1-18]()

## System Architecture

The following diagram illustrates the interaction between frontend Vue components, the API layer, and the underlying storage mechanisms for both systems.

**Diagram: Wishlist and Compare Entity Interaction**
```mermaid
graph TB
    subgraph "Frontend Components [Vue.js]"
        V_WISHLIST["v-wishlist-products<br/>(wishlist/index.blade.php)"]
        V_COMPARE["v-compare<br/>(compare/index.blade.php)"]
        V_CARD["v-product-card<br/>(components/products/card.blade.php)"]
    end
    
    subgraph "Controller Layer [Shop API]"
        W_CTRL["WishlistController"]
        C_CTRL["CompareController"]
    end
    
    subgraph "Data Access [Repositories]"
        W_REPO["WishlistRepository"]
        C_REPO["CompareItemRepository"]
        P_REPO["ProductRepository"]
    end
    
    subgraph "Storage"
        DB_W[("wishlist table")]
        DB_C[("compare_items table")]
        LOCAL["Browser localStorage"]
    end
    
    V_WISHLIST --> W_CTRL
    V_COMPARE --> C_CTRL
    V_CARD --> W_CTRL
    V_CARD --> C_CTRL
    
    W_CTRL --> W_REPO
    C_CTRL --> C_REPO
    C_CTRL --> P_REPO
    
    W_REPO --> DB_W
    C_REPO --> DB_C
    
    V_COMPARE -. "Guest Data" .-> LOCAL
    V_CARD -. "Guest Data" .-> LOCAL
```
Sources: [packages/Webkul/Shop/src/Http/Controllers/API/CompareController.php:12-22](), [packages/Webkul/Shop/src/Resources/views/customers/account/wishlist/index.blade.php:20-30](), [packages/Webkul/Customer/src/Repositories/WishlistRepository.php:1-18]()

## Wishlist System

### Database Model and Repository
The wishlist system stores customer product preferences in the `wishlist` table. It supports multi-channel environments and configurable products via an `additional` JSON field.

- **Repository:** `WishlistRepository` manages the `Wishlist` model, handling retrieval and persistence [packages/Webkul/Customer/src/Repositories/WishlistRepository.php:1-18]().

### Wishlist Management (Authenticated)
The wishlist is primarily managed via the `v-wishlist-products` Vue component in the customer account section [packages/Webkul/Shop/src/Resources/views/customers/account/wishlist/index.blade.php:20-30]().

**Key Features:**
- **Listing:** Displays products with images, names, and attributes [packages/Webkul/Shop/src/Resources/views/customers/account/wishlist/index.blade.php:111-140]().
- **Bulk Operations:** Users can clear their entire wishlist via the `removeAll` method [packages/Webkul/Shop/src/Resources/views/customers/account/wishlist/index.blade.php:58-64]().
- **Move to Cart:** Individual items can be moved to the shopping cart if they are in stock and properly configured.

Sources: [packages/Webkul/Shop/src/Resources/views/customers/account/wishlist/index.blade.php:1-150](), [packages/Webkul/Customer/src/Repositories/WishlistRepository.php:1-18]()

## Compare System

### API Implementation
The `CompareController` handles comparison logic for both guest and authenticated users.

**Data Flow for Comparison:**
```mermaid
sequenceDiagram
    participant Guest as "Guest User"
    participant Auth as "Auth Customer"
    participant Ctrl as "CompareController"
    participant Repo as "CompareItemRepository"
    
    Guest->>Ctrl: GET /api/compare-items?product_ids=[1,2]
    Ctrl->>Ctrl: Use product_ids from request
    
    Auth->>Ctrl: GET /api/compare-items
    Ctrl->>Repo: findByField('customer_id', id)
    Repo-->>Ctrl: Returns product_ids from DB
    
    Ctrl->>Ctrl: ProductRepository->whereIn('id', ids)
    Ctrl-->>Auth: CompareItemResource::collection
```
Sources: [packages/Webkul/Shop/src/Http/Controllers/API/CompareController.php:27-46]()

### Storage Logic
- **Authenticated Users:** The system uses `CompareItemRepository` to store items in the `compare_items` table [packages/Webkul/Shop/src/Http/Controllers/API/CompareController.php:53-82]().
- **Guest Users:** Items are persisted in the browser's `localStorage`. When a guest visits the compare page, the frontend sends the IDs from `localStorage` to the `index` method [packages/Webkul/Shop/src/Http/Controllers/API/CompareController.php:29-30]().

### Key Controller Methods
- `index()`: Resolves product IDs based on auth status and returns a collection of `CompareItemResource` [packages/Webkul/Shop/src/Http/Controllers/API/CompareController.php:27-46]().
- `store()`: Validates the product exists and creates a record for authenticated customers [packages/Webkul/Shop/src/Http/Controllers/API/CompareController.php:53-82]().
- `destroy()`: Removes a specific product from the comparison list for the authenticated user [packages/Webkul/Shop/src/Http/Controllers/API/CompareController.php:87-121]().
- `destroyAll()`: Clears all comparison items for the current customer [packages/Webkul/Shop/src/Http/Controllers/API/CompareController.php:126-145]().

Sources: [packages/Webkul/Shop/src/Http/Controllers/API/CompareController.php:1-147]()

## Frontend Components and UI

### Wishlist UI
The wishlist interface uses a list-based layout within the customer account navigation. It includes shimmer effects for loading states [packages/Webkul/Shop/src/Resources/views/customers/account/wishlist/index.blade.php:32-35]().

**Key UI Entities:**
- `v-wishlist-products`: Main container component [packages/Webkul/Shop/src/Resources/views/customers/account/wishlist/index.blade.php:20]().
- `v-wishlist-products-item`: Individual product row component [packages/Webkul/Shop/src/Resources/views/customers/account/wishlist/index.blade.php:108]().
- `icon-bin`: Triggers the removal of an item [packages/Webkul/Shop/src/Resources/views/customers/account/wishlist/index.blade.php:137]().

### Compare UI
The compare table is a side-by-side grid where attributes (like SKU, Price, Color, Size) are compared across products.

- **Comparable Attributes:** Defined in the catalog system. The frontend iterates through these attributes to build the comparison table rows.
- **Persistence:** For guests, the `localStorage` is updated immediately when adding or removing products.

Sources: [packages/Webkul/Shop/src/Resources/views/customers/account/wishlist/index.blade.php:108-140](), [packages/Webkul/Shop/src/Http/Controllers/API/CompareController.php:1-147]()

## Customer Account Context
The Wishlist is integrated into the `layouts.account` component, which provides standard navigation for customers to access their Profile, Orders, and Addresses.

- **Navigation:** The wishlist is part of the account navigation menu [packages/Webkul/Shop/src/Resources/views/customers/account/wishlist/index.blade.php:15]().
- **Breadcrumbs:** Supports dynamic breadcrumbs for navigation tracking [packages/Webkul/Shop/src/Resources/views/customers/account/wishlist/index.blade.php:10]().

Sources: [packages/Webkul/Shop/src/Resources/views/customers/account/wishlist/index.blade.php:1-17](), [packages/Webkul/Shop/src/Resources/views/customers/account/profile/index.blade.php:1-16]()

---

# Page: Customer Account Management

# Customer Account Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/Http/Controllers/CMS/PageController.php](packages/Webkul/Admin/src/Http/Controllers/CMS/PageController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Catalog/AttributeController.php](packages/Webkul/Admin/src/Http/Controllers/Catalog/AttributeController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Catalog/AttributeFamilyController.php](packages/Webkul/Admin/src/Http/Controllers/Catalog/AttributeFamilyController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Catalog/CategoryController.php](packages/Webkul/Admin/src/Http/Controllers/Catalog/CategoryController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Customers/CustomerController.php](packages/Webkul/Admin/src/Http/Controllers/Customers/CustomerController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Customers/CustomerGroupController.php](packages/Webkul/Admin/src/Http/Controllers/Customers/CustomerGroupController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Customers/ReviewController.php](packages/Webkul/Admin/src/Http/Controllers/Customers/ReviewController.php)
- [packages/Webkul/Admin/src/Http/Controllers/User/ForgetPasswordController.php](packages/Webkul/Admin/src/Http/Controllers/User/ForgetPasswordController.php)
- [packages/Webkul/Admin/src/Mail/Mailable.php](packages/Webkul/Admin/src/Mail/Mailable.php)
- [packages/Webkul/Checkout/src/Database/Factories/CartAddressFactory.php](packages/Webkul/Checkout/src/Database/Factories/CartAddressFactory.php)
- [packages/Webkul/Checkout/src/Database/Factories/CartFactory.php](packages/Webkul/Checkout/src/Database/Factories/CartFactory.php)
- [packages/Webkul/Checkout/src/Repositories/CartRepository.php](packages/Webkul/Checkout/src/Repositories/CartRepository.php)
- [packages/Webkul/Core/tests/Concerns/CoreAssertions.php](packages/Webkul/Core/tests/Concerns/CoreAssertions.php)
- [packages/Webkul/Customer/src/Database/Factories/CustomerAddressFactory.php](packages/Webkul/Customer/src/Database/Factories/CustomerAddressFactory.php)
- [packages/Webkul/Customer/src/Database/Factories/CustomerFactory.php](packages/Webkul/Customer/src/Database/Factories/CustomerFactory.php)
- [packages/Webkul/Customer/src/Database/Factories/CustomerGroupFactory.php](packages/Webkul/Customer/src/Database/Factories/CustomerGroupFactory.php)
- [packages/Webkul/Customer/src/Providers/CustomerServiceProvider.php](packages/Webkul/Customer/src/Providers/CustomerServiceProvider.php)
- [packages/Webkul/Installer/src/Database/Seeders/Core/ConfigTableSeeder.php](packages/Webkul/Installer/src/Database/Seeders/Core/ConfigTableSeeder.php)
- [packages/Webkul/Sales/src/Database/Factories/OrderAddressFactory.php](packages/Webkul/Sales/src/Database/Factories/OrderAddressFactory.php)
- [packages/Webkul/Shop/src/Http/Controllers/Customer/ForgotPasswordController.php](packages/Webkul/Shop/src/Http/Controllers/Customer/ForgotPasswordController.php)
- [packages/Webkul/Shop/src/Http/Controllers/Customer/RegistrationController.php](packages/Webkul/Shop/src/Http/Controllers/Customer/RegistrationController.php)
- [packages/Webkul/Shop/src/Http/Controllers/Customer/ResetPasswordController.php](packages/Webkul/Shop/src/Http/Controllers/Customer/ResetPasswordController.php)
- [packages/Webkul/Shop/src/Http/Controllers/SubscriptionController.php](packages/Webkul/Shop/src/Http/Controllers/SubscriptionController.php)
- [packages/Webkul/Shop/src/Listeners/Customer.php](packages/Webkul/Shop/src/Listeners/Customer.php)
- [packages/Webkul/Shop/src/Mail/Customer/NoteNotification.php](packages/Webkul/Shop/src/Mail/Customer/NoteNotification.php)
- [packages/Webkul/Shop/src/Providers/EventServiceProvider.php](packages/Webkul/Shop/src/Providers/EventServiceProvider.php)
- [packages/Webkul/Shop/src/Resources/views/components/shimmer/compare/attribute.blade.php](packages/Webkul/Shop/src/Resources/views/components/shimmer/compare/attribute.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/shimmer/compare/index.blade.php](packages/Webkul/Shop/src/Resources/views/components/shimmer/compare/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/shimmer/customers/account/wishlist/index.blade.php](packages/Webkul/Shop/src/Resources/views/components/shimmer/customers/account/wishlist/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/shimmer/products/reviews/card.blade.php](packages/Webkul/Shop/src/Resources/views/components/shimmer/products/reviews/card.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/account/addresses/create.blade.php](packages/Webkul/Shop/src/Resources/views/customers/account/addresses/create.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/account/addresses/edit.blade.php](packages/Webkul/Shop/src/Resources/views/customers/account/addresses/edit.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/account/addresses/index.blade.php](packages/Webkul/Shop/src/Resources/views/customers/account/addresses/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/account/downloadable_products/index.blade.php](packages/Webkul/Shop/src/Resources/views/customers/account/downloadable_products/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/account/orders/index.blade.php](packages/Webkul/Shop/src/Resources/views/customers/account/orders/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/account/orders/view.blade.php](packages/Webkul/Shop/src/Resources/views/customers/account/orders/view.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/account/profile/edit.blade.php](packages/Webkul/Shop/src/Resources/views/customers/account/profile/edit.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/account/profile/index.blade.php](packages/Webkul/Shop/src/Resources/views/customers/account/profile/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/account/reviews/index.blade.php](packages/Webkul/Shop/src/Resources/views/customers/account/reviews/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/account/wishlist/index.blade.php](packages/Webkul/Shop/src/Resources/views/customers/account/wishlist/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/emails/customers/commented.blade.php](packages/Webkul/Shop/src/Resources/views/emails/customers/commented.blade.php)

</details>



## Purpose and Scope

This document covers the customer account management system in Bagisto, including profile management, address book, order history, product reviews, downloadable product access, and GDPR compliance features. For wishlist and product comparison features, see [Wishlist and Compare (8.3)](8.3).

The customer account area provides authenticated users with a self-service portal to manage their profile, view purchase history, manage multiple addresses, and exercise data privacy rights.

---

## System Overview

### Customer Account Structure

The customer account section is organized into several modules, each managed by specific controllers and views within the `Webkul\Shop` and `Webkul\Customer` packages.

```mermaid
graph TB
    subgraph "Customer Account Dashboard"
        HOME["Home<br/>shop.customers.account.index"]
        PROFILE["Profile Management<br/>CustomerController"]
        ADDRESSES["Address Book<br/>AddressController"]
        ORDERS["Order History<br/>OrderController"]
        REVIEWS["Product Reviews<br/>CustomerController@reviews"]
        DOWNLOADS["Downloadable Products<br/>DownloadableProductController"]
        WISHLIST["Wishlist<br/>WishlistController"]
    end
    
    subgraph "Authentication Guard"
        AUTH["auth()->guard('customer')"]
        CHECK["check()"]
        USER["user()"]
    end
    
    HOME --> PROFILE
    HOME --> ADDRESSES
    HOME --> ORDERS
    HOME --> REVIEWS
    HOME --> DOWNLOADS
    HOME --> WISHLIST
    
    AUTH --> CHECK
    AUTH --> USER
    
    CHECK --> |"Authenticated?"| HOME
    USER --> |"Customer Model"| HOME
```

**Sources:** [packages/Webkul/Shop/src/Resources/views/customers/account/profile/index.blade.php:1-17](), [packages/Webkul/Shop/src/Resources/views/customers/account/orders/index.blade.php:1-16]()

---

## Profile Management

### Profile Operations

The profile section allows customers to view and update their personal information. The `CustomerController` in the Shop package handles these requests.

| Operation | Route Name | Controller Method | View |
|-----------|------------|-------------------|------|
| View Profile | `shop.customers.account.profile.index` | `index()` | `customers.account.profile.index` |
| Edit Form | `shop.customers.account.profile.edit` | `edit()` | `customers.account.profile.edit` |
| Update | `shop.customers.account.profile.update` | `update()` | N/A (Redirect) |
| Delete Account | `shop.customers.account.profile.destroy` | `destroy()` | N/A (Redirect) |

### Account Deletion Flow
Customers can initiate account deletion from their profile page. This requires password verification for security [packages/Webkul/Shop/src/Resources/views/customers/account/profile/index.blade.php:130-163](). 

**Constraints:**
- The system checks if the customer has any active orders.
- If active orders exist, deletion is blocked to prevent data inconsistency [packages/Webkul/Admin/src/Http/Controllers/Customers/CustomerController.php:195-206]().

**Sources:** [packages/Webkul/Shop/src/Resources/views/customers/account/profile/index.blade.php:46-170](), [packages/Webkul/Shop/src/Resources/views/customers/account/profile/edit.blade.php:35-162]()

---

## Address Management

### Address Data Flow

The address book allows customers to store multiple shipping and billing addresses. The `AddressController` manages the CRUD operations.

```mermaid
graph LR
    subgraph "Code Entity Space"
        CONTROLLER["AddressController"]
        REPO["AddressRepository"]
        MODEL["CustomerAddress"]
        VUE_CREATE["v-create-customer-address"]
        VUE_EDIT["v-edit-customer-address"]
    end

    subgraph "Action Flow"
        INDEX["List Addresses"] --> CONTROLLER
        CONTROLLER --> REPO
        REPO --> MODEL
        CREATE["Add Address"] --> VUE_CREATE
        VUE_CREATE --> CONTROLLER
        EDIT["Edit Address"] --> VUE_EDIT
        VUE_EDIT --> CONTROLLER
    end
```

### Key Features
- **Default Address:** Customers can set a specific address as default for checkout [packages/Webkul/Shop/src/Resources/views/customers/account/addresses/index.blade.php:60-64]().
- **Dynamic State Selection:** The address forms include a country-state relationship where states are dynamically loaded based on the selected country [packages/Webkul/Shop/src/Resources/views/customers/account/addresses/create.blade.php:148-154]().
- **Validation:** Fields like `first_name`, `last_name`, `address1`, `city`, `state`, `country`, `postcode`, and `phone` are mandatory [packages/Webkul/Shop/src/Resources/views/customers/account/addresses/create.blade.php:69-160]().

**Sources:** [packages/Webkul/Shop/src/Resources/views/customers/account/addresses/index.blade.php:1-135](), [packages/Webkul/Shop/src/Resources/views/customers/account/addresses/create.blade.php:41-160]()

---

## Order History and Tracking

### Order Lifecycle in Account
Customers can view their complete order history via a DataGrid implementation [packages/Webkul/Shop/src/Resources/views/customers/account/orders/index.blade.php:37-42]().

**Order Detail View:**
The detail page provides a comprehensive breakdown of the order:
- **Items Ordered:** SKU, Product Name, Price, Status, and Subtotal [packages/Webkul/Shop/src/Resources/views/customers/account/orders/view.blade.php:106-130]().
- **Item Status:** Tracks whether an item is `Ordered`, `Invoiced`, `Shipped`, or `Canceled` [packages/Webkul/Shop/src/Resources/views/customers/account/orders/view.blade.php:123]().
- **Actions:** Customers can `Cancel` (if the order is pending) or `Reorder` (which adds items back to the cart) [packages/Webkul/Shop/src/Resources/views/customers/account/orders/view.blade.php:40-80]().

### Reorder Logic
The reorder functionality checks `order->canReorder()` and the system configuration `sales.order_settings.reorder.shop` before allowing the action [packages/Webkul/Shop/src/Resources/views/customers/account/orders/view.blade.php:40-43]().

**Sources:** [packages/Webkul/Shop/src/Resources/views/customers/account/orders/index.blade.php:1-101](), [packages/Webkul/Shop/src/Resources/views/customers/account/orders/view.blade.php:1-140]()

---

## Product Reviews

Customers can manage their submitted reviews through the `v-product-reviews` Vue component.

### Review Attributes
- **Rating:** Visualized using a 5-star system [packages/Webkul/Shop/src/Resources/views/customers/account/reviews/index.blade.php:91-95]().
- **Status:** Reviews typically have a status (e.g., Approved, Pending) managed by the admin.
- **Media:** Support for lazy-loaded product images associated with the review [packages/Webkul/Shop/src/Resources/views/customers/account/reviews/index.blade.php:68-72]().

**Sources:** [packages/Webkul/Shop/src/Resources/views/customers/account/reviews/index.blade.php:33-123]()

---

## Newsletter Subscription

The `SubscriptionController` handles newsletter opt-ins and opt-outs.

- **Storage:** Subscriptions are stored in the `subscribers_list` table via `SubscribersListRepository` [packages/Webkul/Shop/src/Http/Controllers/SubscriptionController.php:17]().
- **Customer Sync:** If a logged-in customer subscribes, their `subscribed_to_news_letter` flag is updated in the `customers` table [packages/Webkul/Shop/src/Http/Controllers/SubscriptionController.php:109-118]().
- **Unsubscribe:** Uses a unique `token` to allow users to unsubscribe without logging in [packages/Webkul/Shop/src/Http/Controllers/SubscriptionController.php:57-64]().

**Sources:** [packages/Webkul/Shop/src/Http/Controllers/SubscriptionController.php:24-119]()

---

## GDPR and Data Privacy

Bagisto includes features for GDPR compliance, allowing customers to request data deletion or access their data.

### Data Request Flow
1. **Request Submission:** Customers submit a request (Update or Delete) via the GDPR section.
2. **Admin Review:** Admin views the request in the backend.
3. **Execution:** 
    - For **Delete** requests, the `CustomerRepository` handles the deletion after verifying no active orders exist [packages/Webkul/Admin/src/Http/Controllers/Customers/CustomerController.php:195-197]().
    - For **Access** requests, the system provides data exports.

---

## Admin Management of Customers

Admins have full control over customer accounts via the `Webkul\Admin\Http\Controllers\Customers\CustomerController`.

### Key Admin Features
- **Login as Customer:** Allows admins to log into the shop frontend as a specific customer for support purposes [packages/Webkul/Admin/src/Http/Controllers/Customers/CustomerController.php:214-223]().
- **Customer Notes:** Admins can add internal notes to customer profiles for CRM purposes [packages/Webkul/Admin/src/Http/Controllers/Customers/CustomerController.php:230-240]().
- **Group Management:** Assigning customers to groups (e.g., Wholesale, General) for tiered pricing [packages/Webkul/Admin/src/Http/Controllers/Customers/CustomerController.php:71]().

**Sources:** [packages/Webkul/Admin/src/Http/Controllers/Customers/CustomerController.php:1-240]()

---

# Page: Admin Panel

# Admin Panel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/Resources/views/components/layouts/anonymous.blade.php](packages/Webkul/Admin/src/Resources/views/components/layouts/anonymous.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/layouts/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/layouts/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/layouts/sidebar/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/layouts/sidebar/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/layouts/tabs.blade.php](packages/Webkul/Admin/src/Resources/views/components/layouts/tabs.blade.php)
- [packages/Webkul/Checkout/src/Facades/Cart.php](packages/Webkul/Checkout/src/Facades/Cart.php)
- [packages/Webkul/Core/src/Console/Commands/DownCommand.php](packages/Webkul/Core/src/Console/Commands/DownCommand.php)
- [packages/Webkul/Core/src/Console/Commands/UpCommand.php](packages/Webkul/Core/src/Console/Commands/UpCommand.php)
- [packages/Webkul/Core/src/Facades/Core.php](packages/Webkul/Core/src/Facades/Core.php)
- [packages/Webkul/Core/src/Facades/ElasticSearch.php](packages/Webkul/Core/src/Facades/ElasticSearch.php)
- [packages/Webkul/Core/src/Facades/Menu.php](packages/Webkul/Core/src/Facades/Menu.php)
- [packages/Webkul/Core/src/Menu.php](packages/Webkul/Core/src/Menu.php)
- [packages/Webkul/Core/src/Menu/MenuItem.php](packages/Webkul/Core/src/Menu/MenuItem.php)
- [packages/Webkul/Core/tests/Unit/MenuTest.php](packages/Webkul/Core/tests/Unit/MenuTest.php)
- [packages/Webkul/Shop/src/Resources/views/components/layouts/account/navigation.blade.php](packages/Webkul/Shop/src/Resources/views/components/layouts/account/navigation.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/layouts/index.blade.php](packages/Webkul/Shop/src/Resources/views/components/layouts/index.blade.php)

</details>



## Purpose and Scope

The Admin Panel provides the administrative interface for managing all aspects of a Bagisto e-commerce store. This document covers the high-level architecture, the layout components, and the navigation structure of the admin interface. It serves as a parent page for detailed systems including forms, datagrids, and settings.

For detailed technical specifications, see the following child pages:
- [Admin Forms System](#9.1) — Blade-Vue hybrid forms, validation, and media components.
- [DataGrid System](#9.2) — Table listings, filtering, and mass operations.
- [Menu and Navigation](#9.3) — Sidebar configuration, ACL, and active state management.
- [Admin Settings and Configuration Pages](#9.4) — Store configuration, users, roles, and themes.

## Architecture Overview

The Admin Panel is implemented as a self-contained package at `packages/Webkul/Admin`. It utilizes a hybrid architecture where Laravel Blade templates provide the initial structure and SEO-friendly markup, while Vue.js components handle interactivity, dynamic forms, and complex UI states.

### Admin Panel Layout Architecture

The main entry point for the admin interface is the layout component which organizes the header, sidebar, and content area.

```mermaid
graph TD
    subgraph "Layout System [packages/Webkul/Admin/src/Resources/views/components/layouts/index.blade.php]"
        MAIN_LAYOUT["index.blade.php<br/>(Main Wrapper)"]
        HEADER["x-admin::layouts.header<br/>(Top Bar)"]
        SIDEBAR["x-admin::layouts.sidebar<br/>(Navigation)"]
        TABS["x-admin::layouts.tabs<br/>(3rd Level Menu)"]
        CONTENT["Slot<br/>(Page Content)"]
    end

    subgraph "Header Components [header/index.blade.php]"
        MEGA_SEARCH["v-mega-search<br/>(Global Search)"]
        DARK_MODE["v-dark<br/>(Theme Switcher)"]
        NOTIFS["v-notifications<br/>(Alerts)"]
    end

    subgraph "Navigation Logic [packages/Webkul/Core/src/Menu.php]"
        MENU_SERVICE["Menu Class<br/>getItems('admin')"]
        ACL_CHECK["bouncer()<br/>hasPermission()"]
    end

    MAIN_LAYOUT --> HEADER
    MAIN_LAYOUT --> SIDEBAR
    MAIN_LAYOUT --> TABS
    MAIN_LAYOUT --> CONTENT

    HEADER --> MEGA_SEARCH
    HEADER --> DARK_MODE
    HEADER --> NOTIFS

    SIDEBAR --> MENU_SERVICE
    MENU_SERVICE --> ACL_CHECK
```

**Sources:**
- [packages/Webkul/Admin/src/Resources/views/components/layouts/index.blade.php:1-167]()
- [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php:5-140]()
- [packages/Webkul/Admin/src/Resources/views/components/layouts/sidebar/index.blade.php:1-40]()
- [packages/Webkul/Core/src/Menu.php:47-60]()

## Core Navigation Components

The navigation system is driven by the `Webkul\Core\Menu` service, which parses configuration from `menu.php` files across all packages.

### Global Header
The header provides essential tools including:
- **Mega Search**: A Vue-powered global search component `v-mega-search` [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php:33-43]().
- **Dark Mode**: Controlled via the `v-dark` component which toggles a `dark_mode` cookie [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php:48-54]().
- **Admin Profile**: A dropdown containing account settings and the logout form [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php:81-138]().

### Sidebar and Tabs
The sidebar renders the first two levels of the menu, while the tabs component handles the third level.
- **Sidebar**: Uses `v-sidebar-collapse` to allow users to minimize the navigation rail [packages/Webkul/Admin/src/Resources/views/components/layouts/sidebar/index.blade.php:39-100]().
- **Tabs**: Dynamically retrieves children of the currently active menu item to render horizontal navigation [packages/Webkul/Admin/src/Resources/views/components/layouts/tabs.blade.php:1-20]().

**Sources:**
- [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php:1-160]()
- [packages/Webkul/Admin/src/Resources/views/components/layouts/sidebar/index.blade.php:1-120]()
- [packages/Webkul/Admin/src/Resources/views/components/layouts/tabs.blade.php:1-20]()

## UI Entity Mapping

This diagram maps natural language interface concepts to their specific code implementations within the Admin package.

```mermaid
graph LR
    subgraph "Interface Concept"
        NAV["Sidebar Navigation"]
        TOP["Top Utility Bar"]
        ANON["Login/Auth Pages"]
        SUBNAV["Horizontal Sub-menu"]
    end

    subgraph "Code Entity Space"
        SIDEBAR_COMP["x-admin::layouts.sidebar<br/>sidebar/index.blade.php"]
        HEADER_COMP["x-admin::layouts.header<br/>header/index.blade.php"]
        ANON_LAYOUT["x-admin::layouts.anonymous<br/>anonymous.blade.php"]
        TAB_COMP["x-admin::layouts.tabs<br/>tabs.blade.php"]
        MENU_MODEL["Webkul\Core\Menu\MenuItem"]
    end

    NAV --- SIDEBAR_COMP
    TOP --- HEADER_COMP
    ANON --- ANON_LAYOUT
    SUBNAV --- TAB_COMP
    SIDEBAR_COMP -. uses .-> MENU_MODEL
    TAB_COMP -. uses .-> MENU_MODEL
```

**Sources:**
- [packages/Webkul/Admin/src/Resources/views/components/layouts/index.blade.php:103-120]()
- [packages/Webkul/Admin/src/Resources/views/components/layouts/anonymous.blade.php:1-116]()
- [packages/Webkul/Core/src/Menu/MenuItem.php:7-21]()

## Key Admin Layouts

Bagisto provides three primary layout components for the admin panel:

| Component | File Path | Usage |
|-----------|-----------|-------|
| `x-admin::layouts` | `.../components/layouts/index.blade.php` | The standard authenticated layout with sidebar and header. |
| `x-admin::layouts.anonymous` | `.../components/layouts/anonymous.blade.php` | Used for login, forgot password, and reset password screens. |
| `x-admin::layouts.header` | `.../components/layouts/header/index.blade.php` | The standalone header component used within the main layout. |

**Sources:**
- [packages/Webkul/Admin/src/Resources/views/components/layouts/index.blade.php:1-167]()
- [packages/Webkul/Admin/src/Resources/views/components/layouts/anonymous.blade.php:1-116]()

## Maintenance Mode Integration
The admin panel provides custom commands to manage maintenance states across different channels. The `Webkul\Core\Console\Commands\DownCommand` and `UpCommand` update the `is_maintenance_on` flag in the `channels` table, which the admin interface respects via middleware.

**Sources:**
- [packages/Webkul/Core/src/Console/Commands/DownCommand.php:27-32]()
- [packages/Webkul/Core/src/Console/Commands/UpCommand.php:27-32]()

---

# Page: Admin Forms System

# Admin Forms System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/ai.php](config/ai.php)
- [packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php](packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php)
- [packages/Webkul/Admin/src/Http/Requests/MagicAI/ContentGenerationRequest.php](packages/Webkul/Admin/src/Http/Requests/MagicAI/ContentGenerationRequest.php)
- [packages/Webkul/Admin/src/Http/Requests/MagicAI/ImageGenerationRequest.php](packages/Webkul/Admin/src/Http/Requests/MagicAI/ImageGenerationRequest.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/products/edit/controls.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/products/edit/controls.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/drawer/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/drawer/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/dropdown/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/dropdown/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/example.blade.php](packages/Webkul/Admin/src/Resources/views/components/example.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/form/control-group/control.blade.php](packages/Webkul/Admin/src/Resources/views/components/form/control-group/control.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/media/images.blade.php](packages/Webkul/Admin/src/Resources/views/components/media/images.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/modal/confirm.blade.php](packages/Webkul/Admin/src/Resources/views/components/modal/confirm.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/modal/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/modal/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/shimmer/image/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/shimmer/image/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/shimmer/tabs/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/shimmer/tabs/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/shimmer/tinymce/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/shimmer/tinymce/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/tabs/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/tabs/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/tabs/item.blade.php](packages/Webkul/Admin/src/Resources/views/components/tabs/item.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/tinymce/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/tinymce/index.blade.php)
- [packages/Webkul/MagicAI/src/MagicAI.php](packages/Webkul/MagicAI/src/MagicAI.php)
- [packages/Webkul/MagicAI/src/Providers/MagicAIServiceProvider.php](packages/Webkul/MagicAI/src/Providers/MagicAIServiceProvider.php)
- [packages/Webkul/Shop/src/Http/Controllers/API/ReviewController.php](packages/Webkul/Shop/src/Http/Controllers/API/ReviewController.php)
- [packages/Webkul/Shop/src/Resources/views/components/drawer/index.blade.php](packages/Webkul/Shop/src/Resources/views/components/drawer/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/form/control-group/control.blade.php](packages/Webkul/Shop/src/Resources/views/components/form/control-group/control.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/modal/index.blade.php](packages/Webkul/Shop/src/Resources/views/components/modal/index.blade.php)

</details>



## Purpose and Scope

The Admin Forms System provides a standardized framework for creating and managing CRUD (Create, Read, Update, Delete) forms throughout the Bagisto admin panel. This system combines Blade components, Vue.js interactivity, and VeeValidate validation to deliver consistent, accessible, and extensible form interfaces. It handles complex data types including multi-locale text, nested attribute options, media uploads, and AI-powered content generation.

---

## Architecture Overview

The Admin Forms System follows a hybrid Blade-Vue architecture where Blade templates provide the server-rendered structure and Vue.js components handle dynamic interactions and validation.

### Data Flow and Component Interaction

```mermaid
graph TB
    subgraph "Blade Layer"
        BladeForm["x-admin::form"]
        ControlGroup["x-admin::form.control-group"]
        Control["x-admin::form.control-group.control"]
    end

    subgraph "Vue.js Layer (VeeValidate)"
        VField["v-field Component"]
        VForm["v-form (Internal)"]
        ErrorDisplay["v-error-message"]
    end

    subgraph "Specialized Components"
        TinyMCE["x-admin::tinymce"]
        MediaImages["v-media-images"]
        MagicAI["MagicAI Service"]
    end

    BladeForm --> VForm
    ControlGroup --> VField
    Control --> VField
    VField --> TinyMCE
    VField --> MediaImages
    TinyMCE -.-> MagicAI
    MediaImages -.-> MagicAI
    VField --> ErrorDisplay
```

**Sources:** [packages/Webkul/Admin/src/Resources/views/components/form/control-group/control.blade.php:1-24](), [packages/Webkul/Admin/src/Resources/views/components/tinymce/index.blade.php:11-42]()

---

## Core Form Components

### Control Group System
The `control-group` components standardize the layout of labels, inputs, and error messages. The `control.blade.php` file acts as a factory that renders different input types based on the `type` prop.

| Component | Purpose | Key File |
|-----------|---------|----------|
| `x-admin::form.control-group` | Wrapper for a single form field row. | `control-group/index.blade.php` |
| `x-admin::form.control-group.label` | Renders the `<label>` with optional `required` class. | `control-group/label.blade.php` |
| `x-admin::form.control-group.control` | Renders the specific input (text, select, price, etc.). | [packages/Webkul/Admin/src/Resources/views/components/form/control-group/control.blade.php:1-200]() |
| `x-admin::form.control-group.error` | Displays VeeValidate errors for a specific field name. | `control-group/error.blade.php` |

### Input Type Mapping
The `control` component handles a wide variety of types:
*   **Basic:** `text`, `email`, `password`, `number`, `hidden`. [packages/Webkul/Admin/src/Resources/views/components/form/control-group/control.blade.php:7-24]()
*   **Financial:** `price` (automatically prepends base currency symbol). [packages/Webkul/Admin/src/Resources/views/components/form/control-group/control.blade.php:28-57]()
*   **Rich Content:** `textarea` with optional `tinymce` integration. [packages/Webkul/Admin/src/Resources/views/components/form/control-group/control.blade.php:92-117]()
*   **Temporal:** `date` and `datetime` using Flatpickr. [packages/Webkul/Admin/src/Resources/views/components/form/control-group/control.blade.php:119-152]()
*   **Selection:** `select`, `multiselect`, `checkbox`, and `radio`.

---

## Rich Text and AI Integration

### TinyMCE Integration
The `x-admin::tinymce` component wraps the TinyMCE editor and integrates it with Bagisto's MagicAI system. It allows administrators to generate content directly within the editor using configured AI providers (OpenAI, Gemini, etc.).

**Implementation Details:**
*   **Dynamic Skinning:** Automatically switches between `oxide` and `oxide-dark` based on the admin theme. [packages/Webkul/Admin/src/Resources/views/components/tinymce/index.blade.php:152-154]()
*   **MagicAI Modal:** Provides a UI for entering prompts and selecting AI models. [packages/Webkul/Admin/src/Resources/views/components/tinymce/index.blade.php:34-139]()

### MagicAI Content Generation
The `MagicAIController` handles the backend requests for text and image generation.

```mermaid
sequenceDiagram
    participant UI as "TinyMCE / Media Component"
    participant Ctrl as "MagicAIController"
    participant Service as "MagicAI Service"
    participant SDK as "Laravel AI SDK"

    UI->>Ctrl: POST /magic-ai/content (prompt, model)
    Ctrl->>Service: generateContent(prompt, model)
    Service->>Service: prepareProvider(model)
    Service->>SDK: agent()->prompt(...)
    SDK-->>Service: Generated Text
    Service-->>Ctrl: Cleaned Content
    Ctrl-->>UI: JSON Response {content: "..."}
```

**Sources:** [packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php:15-27](), [packages/Webkul/MagicAI/src/MagicAI.php:16-23]()

---

## Media and Image Management

The `v-media-images` component provides a sophisticated interface for managing product and category images, including drag-and-drop reordering and AI image generation.

### Features
*   **Multiple Uploads:** Supports single or multiple file selection via the `allow-multiple` prop. [packages/Webkul/Admin/src/Resources/views/components/media/images.blade.php:22-22]()
*   **Draggable Sorting:** Uses the `draggable` component to allow users to set the sort order of images. [packages/Webkul/Admin/src/Resources/views/components/media/images.blade.php:94-112]()
*   **AI Generation:** Integrates a modal where users can generate images from prompts, specifying aspect ratios (1:1, 3:2, 2:3) and quality. [packages/Webkul/Admin/src/Resources/views/components/media/images.blade.php:137-160]()

**Sources:** [packages/Webkul/Admin/src/Resources/views/components/media/images.blade.php:11-30](), [packages/Webkul/MagicAI/src/MagicAI.php:33-38]()

---

## Validation and Error Handling

Bagisto uses **VeeValidate** for client-side validation. A key feature of the admin panel is the automatic scrolling to the first validation error upon form submission.

### VeeValidate Configuration
Forms are wrapped in a `<v-form>` (or `x-admin::form`) which tracks the state of all child `v-field` components.
*   **Rules:** Defined via the `rules` prop (e.g., `required`, `email`, `numeric`). [packages/Webkul/Admin/src/Resources/views/components/form/control-group/control.blade.php:14-14]()
*   **Error Display:** The `x-admin::form.control-group.error` component listens for changes in the VeeValidate error object and renders messages.

### Form Submission Sequence

```mermaid
graph LR
    Submit["User Clicks Submit"] --> Validate["VeeValidate runs rules"]
    Validate -->|Success| Post["Browser POSTs to Laravel"]
    Validate -->|Failure| Scroll["Scroll to first .border-red-600"]
    Post -->|Server Error| Redirect["Redirect back with Errors"]
    Redirect -->|Display| BladeError["x-admin::form.control-group.error"]
```

**Sources:** [packages/Webkul/Admin/src/Resources/views/components/form/control-group/control.blade.php:21-21](), [packages/Webkul/Admin/src/Resources/views/catalog/products/edit/controls.blade.php:14-14]()

---

## Modals and Drawers

Admin forms often utilize modals and drawers for secondary data entry (e.g., adding attribute options or configuring complex product types).

### Modal Component (`x-admin::modal`)
*   **Structure:** Divided into `header`, `content`, and `footer` slots. [packages/Webkul/Admin/src/Resources/views/components/modal/index.blade.php:15-43]()
*   **Transitions:** Uses Vue `<transition>` for smooth overlay and content entry. [packages/Webkul/Admin/src/Resources/views/components/modal/index.blade.php:57-82]()
*   **State Management:** Controlled via `isOpen` data property and `toggle()`, `open()`, `close()` methods. [packages/Webkul/Admin/src/Resources/views/components/modal/index.blade.php:115-149]()

### Drawer Component (`x-admin::drawer`)
*   **Positions:** Supports `top`, `bottom`, `left`, and `right` entry. [packages/Webkul/Admin/src/Resources/views/components/drawer/index.blade.php:94-98]()
*   **Scroll Lock:** Automatically disables body scrolling when open to prevent "scroll-through". [packages/Webkul/Admin/src/Resources/views/components/drawer/index.blade.php:178-183]()

**Sources:** [packages/Webkul/Admin/src/Resources/views/components/modal/index.blade.php:1-152](), [packages/Webkul/Admin/src/Resources/views/components/drawer/index.blade.php:1-195]()

---

## Product System Specifics

The product edit form utilizes a specialized `controls.blade.php` file to render attributes based on their EAV (Entity-Attribute-Value) type.

| Attribute Type | Form Implementation |
|----------------|---------------------|
| `text`         | Standard `<v-field>` with optional `v-slugify` directive. [packages/Webkul/Admin/src/Resources/views/catalog/products/edit/controls.blade.php:3-21]() |
| `price`        | `x-admin::form.control-group.control` with base currency symbol. [packages/Webkul/Admin/src/Resources/views/catalog/products/edit/controls.blade.php:25-37]() |
| `boolean`      | `type="switch"`. [packages/Webkul/Admin/src/Resources/views/catalog/products/edit/controls.blade.php:162-169]() |
| `select`       | Dropdown with options fetched from `AttributeOptionRepository`. [packages/Webkul/Admin/src/Resources/views/catalog/products/edit/controls.blade.php:74-103]() |
| `image`/`file` | Provides download links and file input. [packages/Webkul/Admin/src/Resources/views/catalog/products/edit/controls.blade.php:172-182]() |

**Sources:** [packages/Webkul/Admin/src/Resources/views/catalog/products/edit/controls.blade.php:1-182]()

---

# Page: DataGrid System

# DataGrid System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/DataGrids/Catalog/AttributeDataGrid.php](packages/Webkul/Admin/src/DataGrids/Catalog/AttributeDataGrid.php)
- [packages/Webkul/Admin/src/Http/Controllers/DataGrid/DataGridController.php](packages/Webkul/Admin/src/Http/Controllers/DataGrid/DataGridController.php)
- [packages/Webkul/Admin/src/Http/Controllers/DataGrid/SavedFilterController.php](packages/Webkul/Admin/src/Http/Controllers/DataGrid/SavedFilterController.php)
- [packages/Webkul/Admin/src/Resources/views/components/datagrid/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/datagrid/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/datagrid/table.blade.php](packages/Webkul/Admin/src/Resources/views/components/datagrid/table.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/datagrid/toolbar.blade.php](packages/Webkul/Admin/src/Resources/views/components/datagrid/toolbar.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/datagrid/toolbar/filter.blade.php](packages/Webkul/Admin/src/Resources/views/components/datagrid/toolbar/filter.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/datagrid/toolbar/mass-action.blade.php](packages/Webkul/Admin/src/Resources/views/components/datagrid/toolbar/mass-action.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/datagrid/toolbar/pagination.blade.php](packages/Webkul/Admin/src/Resources/views/components/datagrid/toolbar/pagination.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/datagrid/toolbar/search.blade.php](packages/Webkul/Admin/src/Resources/views/components/datagrid/toolbar/search.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/shimmer/datagrid/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/shimmer/datagrid/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/shimmer/datagrid/table/body.blade.php](packages/Webkul/Admin/src/Resources/views/components/shimmer/datagrid/table/body.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/shimmer/datagrid/table/head.blade.php](packages/Webkul/Admin/src/Resources/views/components/shimmer/datagrid/table/head.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/shimmer/datagrid/toolbar.blade.php](packages/Webkul/Admin/src/Resources/views/components/shimmer/datagrid/toolbar.blade.php)
- [packages/Webkul/DataGrid/src/Action.php](packages/Webkul/DataGrid/src/Action.php)
- [packages/Webkul/DataGrid/src/Column.php](packages/Webkul/DataGrid/src/Column.php)
- [packages/Webkul/DataGrid/src/ColumnTypes/Aggregate.php](packages/Webkul/DataGrid/src/ColumnTypes/Aggregate.php)
- [packages/Webkul/DataGrid/src/ColumnTypes/Boolean.php](packages/Webkul/DataGrid/src/ColumnTypes/Boolean.php)
- [packages/Webkul/DataGrid/src/ColumnTypes/Date.php](packages/Webkul/DataGrid/src/ColumnTypes/Date.php)
- [packages/Webkul/DataGrid/src/ColumnTypes/Datetime.php](packages/Webkul/DataGrid/src/ColumnTypes/Datetime.php)
- [packages/Webkul/DataGrid/src/ColumnTypes/Decimal.php](packages/Webkul/DataGrid/src/ColumnTypes/Decimal.php)
- [packages/Webkul/DataGrid/src/ColumnTypes/Integer.php](packages/Webkul/DataGrid/src/ColumnTypes/Integer.php)
- [packages/Webkul/DataGrid/src/ColumnTypes/Text.php](packages/Webkul/DataGrid/src/ColumnTypes/Text.php)
- [packages/Webkul/DataGrid/src/Contracts/SavedFilter.php](packages/Webkul/DataGrid/src/Contracts/SavedFilter.php)
- [packages/Webkul/DataGrid/src/DataGrid.php](packages/Webkul/DataGrid/src/DataGrid.php)
- [packages/Webkul/DataGrid/src/Database/Migrations/2024_05_10_152848_create_saved_filters_table.php](packages/Webkul/DataGrid/src/Database/Migrations/2024_05_10_152848_create_saved_filters_table.php)
- [packages/Webkul/DataGrid/src/Enums/ColumnTypeEnum.php](packages/Webkul/DataGrid/src/Enums/ColumnTypeEnum.php)
- [packages/Webkul/DataGrid/src/Exceptions/InvalidColumnException.php](packages/Webkul/DataGrid/src/Exceptions/InvalidColumnException.php)
- [packages/Webkul/DataGrid/src/Exceptions/InvalidColumnExpressionException.php](packages/Webkul/DataGrid/src/Exceptions/InvalidColumnExpressionException.php)
- [packages/Webkul/DataGrid/src/Exceptions/InvalidColumnTypeException.php](packages/Webkul/DataGrid/src/Exceptions/InvalidColumnTypeException.php)
- [packages/Webkul/DataGrid/src/MassAction.php](packages/Webkul/DataGrid/src/MassAction.php)
- [packages/Webkul/DataGrid/src/Models/SavedFilter.php](packages/Webkul/DataGrid/src/Models/SavedFilter.php)
- [packages/Webkul/DataGrid/src/Models/SavedFilterProxy.php](packages/Webkul/DataGrid/src/Models/SavedFilterProxy.php)
- [packages/Webkul/DataGrid/src/Providers/DataGridServiceProvider.php](packages/Webkul/DataGrid/src/Providers/DataGridServiceProvider.php)
- [packages/Webkul/DataGrid/src/Providers/ModuleServiceProvider.php](packages/Webkul/DataGrid/src/Providers/ModuleServiceProvider.php)
- [packages/Webkul/DataGrid/src/Repositories/SavedFilterRepository.php](packages/Webkul/DataGrid/src/Repositories/SavedFilterRepository.php)
- [packages/Webkul/Shop/src/Http/Controllers/DataGridController.php](packages/Webkul/Shop/src/Http/Controllers/DataGridController.php)
- [packages/Webkul/Shop/src/Resources/views/components/datagrid/index.blade.php](packages/Webkul/Shop/src/Resources/views/components/datagrid/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/datagrid/table.blade.php](packages/Webkul/Shop/src/Resources/views/components/datagrid/table.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/datagrid/toolbar.blade.php](packages/Webkul/Shop/src/Resources/views/components/datagrid/toolbar.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/datagrid/toolbar/filter.blade.php](packages/Webkul/Shop/src/Resources/views/components/datagrid/toolbar/filter.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/datagrid/toolbar/mass-action.blade.php](packages/Webkul/Shop/src/Resources/views/components/datagrid/toolbar/mass-action.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/datagrid/toolbar/pagination.blade.php](packages/Webkul/Shop/src/Resources/views/components/datagrid/toolbar/pagination.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/datagrid/toolbar/search.blade.php](packages/Webkul/Shop/src/Resources/views/components/datagrid/toolbar/search.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/dropdown/index.blade.php](packages/Webkul/Shop/src/Resources/views/components/dropdown/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/shimmer/datagrid/table/body.blade.php](packages/Webkul/Shop/src/Resources/views/components/shimmer/datagrid/table/body.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/shimmer/datagrid/table/head.blade.php](packages/Webkul/Shop/src/Resources/views/components/shimmer/datagrid/table/head.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/shimmer/datagrid/toolbar.blade.php](packages/Webkul/Shop/src/Resources/views/components/shimmer/datagrid/toolbar.blade.php)

</details>



## Purpose and Scope

The DataGrid System is a core architectural component in Bagisto designed to handle tabular data presentation, server-side filtering, sorting, and mass operations. It bridges the gap between Eloquent query builders and the Vue.js-powered frontend, providing a standardized way to manage complex data sets in both the Admin and Shop interfaces.

## Core Architecture

The system is split into a PHP-based backend definition layer and a Vue.js-based frontend rendering layer.

### DataGrid Base Class

All datagrids must extend the abstract class `Webkul\DataGrid\DataGrid`. This class defines the structure for columns, actions, and the underlying data source.

Key properties and methods include:
- `$primaryColumn`: The unique identifier for each row (default is `id`) [[packages/Webkul/DataGrid/src/DataGrid.php:23-23]()]
- `prepareQueryBuilder()`: Abstract method to define the base Eloquent/Query builder [[packages/Webkul/DataGrid/src/DataGrid.php:104-104]()]
- `prepareColumns()`: Abstract method to define table columns [[packages/Webkul/DataGrid/src/DataGrid.php:109-109]()]
- `addColumn()`: Method to register a new column using `Column::resolveType()` [[packages/Webkul/DataGrid/src/DataGrid.php:212-219]()]

### Column Types and Definitions

Bagisto uses a typed column system to handle different data formats and filter behaviors. Columns are instantiated via `Webkul\DataGrid\Column` [[packages/Webkul/DataGrid/src/Column.php:8-9]()].

| Type | Class | Description |
|------|-------|-------------|
| Text | `ColumnTypes\Text` | Standard string search and display. |
| Date | `ColumnTypes\Date` | Handles `date_range` filtering [[packages/Webkul/DataGrid/src/ColumnTypes/Date.php:11-12]()]. |
| Boolean | `ColumnTypes\Boolean` | True/False toggles or dropdowns. |
| Integer/Decimal | `ColumnTypes\Integer` | Numeric comparisons. |

## Data Flow: Backend to Frontend

The DataGrid uses a JSON-based communication protocol. The `DataGridController` (in both Admin and Shop packages) acts as the bridge.

```mermaid
sequenceDiagram
    participant Vue as v-datagrid (Vue Component)
    participant Controller as DataGridController
    participant DG as SpecificDataGrid (PHP)
    participant DB as Database

    Vue->>Controller: GET /admin/catalog/products (JSON)
    Controller->>DG: Instantiate & prepare()
    DG->>DB: Execute Query with Filters/Sort
    DB-->>DG: LengthAwarePaginator
    DG-->>Controller: Formatted Array (Records + Meta)
    Controller-->>Vue: JSON Response
```
Sources: [packages/Webkul/Admin/src/Http/Controllers/DataGrid/DataGridController.php:1-30](), [packages/Webkul/DataGrid/src/DataGrid.php:16-104]()

## Frontend Components

The frontend is built using a series of nested Vue components located in `packages/Webkul/Admin/src/Resources/views/components/datagrid/`.

### 1. The Main Wrapper (`v-datagrid`)
The entry point is the `<x-admin::datagrid />` Blade component, which initializes the `v-datagrid` Vue component [[packages/Webkul/Admin/src/Resources/views/components/datagrid/index.blade.php:3-5]()]. It manages the global state:
- `available`: Holds columns, actions, and records [[packages/Webkul/Admin/src/Resources/views/components/datagrid/index.blade.php:72-84]()].
- `applied`: Tracks current filters, pagination, and sorting [[packages/Webkul/Admin/src/Resources/views/components/datagrid/index.blade.php:86-121]()].

### 2. The Toolbar (`v-datagrid-toolbar`)
The toolbar handles search, mass actions, and filtering [[packages/Webkul/Admin/src/Resources/views/components/datagrid/toolbar.blade.php:7-107]()].
- **Search**: Updates the `filters.columns` with an `all` index [[packages/Webkul/Admin/src/Resources/views/components/datagrid/index.blade.php:158-162]()].
- **Mass Actions**: Displayed only when records are selected [[packages/Webkul/Admin/src/Resources/views/components/datagrid/toolbar.blade.php:11-31]()].

### 3. The Table (`v-datagrid-table`)
Renders the actual data rows. It supports:
- **Sorting**: Clicking a column header triggers the `sort(column)` method [[packages/Webkul/Admin/src/Resources/views/components/datagrid/table.blade.php:68-78]()].
- **Selection**: Individual or "Select All" checkboxes for mass actions [[packages/Webkul/Admin/src/Resources/views/components/datagrid/table.blade.php:40-61]()].

## Saved Filters System

Bagisto allows administrators to save specific filter configurations for later use.

- **Storage**: Filters are stored in the `saved_filters` table [[packages/Webkul/DataGrid/src/Database/Migrations/2024_05_10_152848_create_saved_filters_table.php:1-30]()].
- **Model**: Managed by the `SavedFilter` model [[packages/Webkul/DataGrid/src/Models/SavedFilter.php:11-12]()].
- **Controller**: `SavedFilterController` handles CRUD operations for these presets [[packages/Webkul/Admin/src/Http/Controllers/DataGrid/SavedFilterController.php:1-15]()].

The UI for this is integrated into the Filter Drawer, allowing users to switch between "Quick Filters" (Saved) and "Custom Filters" [[packages/Webkul/Admin/src/Resources/views/components/datagrid/toolbar/filter.blade.php:92-131]()].

## Mass Operations

Mass actions allow performing bulk updates (e.g., Delete, Update Status) on multiple records.

```mermaid
graph LR
    subgraph "Frontend (Vue)"
        A["Select Records"] --> B["Select Mass Action"]
        B --> C["Perform Action (Axios POST)"]
    end

    subgraph "Backend (PHP)"
        C --> D["DataGrid::prepareMassActions()"]
        D --> E["Controller Action"]
        E --> F["Repository Update/Delete"]
    end
```
Sources: [packages/Webkul/DataGrid/src/DataGrid.php:274-287](), [packages/Webkul/Admin/src/Resources/views/components/datagrid/toolbar/mass-action.blade.php:1-20]()

### Mass Action Definition
In the DataGrid class, mass actions are added via `addMassAction()`:
```php
$this->addMassAction([
    'title'  => trans('admin::app.datagrid.delete'),
    'method' => 'POST',
    'url'    => route('admin.catalog.products.mass_delete'),
]);
```
Sources: [packages/Webkul/DataGrid/src/DataGrid.php:274-287]()

## Search Integration

The search functionality is integrated directly into the query builder. When a search term is provided:
1. The frontend sends a `filters[all][]` parameter [[packages/Webkul/Admin/src/Resources/views/components/datagrid/index.blade.php:158-162]()].
2. The backend `DataGrid` class iterates through all columns marked as `searchable` [[packages/Webkul/DataGrid/src/Column.php:28-28]()].
3. It applies a `WHERE ... LIKE %search%` clause to the query builder for those columns.

Sources: [packages/Webkul/DataGrid/src/DataGrid.php:318-325](), [packages/Webkul/Admin/src/Resources/views/components/datagrid/index.blade.php:196-218]()

---

# Page: Menu and Navigation

# Menu and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/Config/acl.php](packages/Webkul/Admin/src/Config/acl.php)
- [packages/Webkul/Admin/src/Config/menu.php](packages/Webkul/Admin/src/Config/menu.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/attributes/index.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/attributes/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/categories/create.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/categories/create.blade.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/categories/edit.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/categories/edit.blade.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/categories/index.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/categories/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/families/index.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/families/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/cms/create.blade.php](packages/Webkul/Admin/src/Resources/views/cms/create.blade.php)
- [packages/Webkul/Admin/src/Resources/views/cms/edit.blade.php](packages/Webkul/Admin/src/Resources/views/cms/edit.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/layouts/anonymous.blade.php](packages/Webkul/Admin/src/Resources/views/components/layouts/anonymous.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/layouts/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/layouts/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/layouts/sidebar/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/layouts/sidebar/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/layouts/tabs.blade.php](packages/Webkul/Admin/src/Resources/views/components/layouts/tabs.blade.php)
- [packages/Webkul/Admin/src/Resources/views/marketing/promotions/cart-rules/create.blade.php](packages/Webkul/Admin/src/Resources/views/marketing/promotions/cart-rules/create.blade.php)
- [packages/Webkul/Admin/src/Resources/views/marketing/promotions/cart-rules/edit.blade.php](packages/Webkul/Admin/src/Resources/views/marketing/promotions/cart-rules/edit.blade.php)
- [packages/Webkul/Admin/src/Resources/views/marketing/promotions/cart-rules/index.blade.php](packages/Webkul/Admin/src/Resources/views/marketing/promotions/cart-rules/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/marketing/promotions/catalog-rules/create.blade.php](packages/Webkul/Admin/src/Resources/views/marketing/promotions/catalog-rules/create.blade.php)
- [packages/Webkul/Admin/src/Resources/views/marketing/promotions/catalog-rules/edit.blade.php](packages/Webkul/Admin/src/Resources/views/marketing/promotions/catalog-rules/edit.blade.php)
- [packages/Webkul/Admin/src/Resources/views/marketing/promotions/catalog-rules/index.blade.php](packages/Webkul/Admin/src/Resources/views/marketing/promotions/catalog-rules/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/settings/channels/create.blade.php](packages/Webkul/Admin/src/Resources/views/settings/channels/create.blade.php)
- [packages/Webkul/Admin/src/Resources/views/settings/channels/edit.blade.php](packages/Webkul/Admin/src/Resources/views/settings/channels/edit.blade.php)
- [packages/Webkul/Checkout/src/Facades/Cart.php](packages/Webkul/Checkout/src/Facades/Cart.php)
- [packages/Webkul/Core/src/Console/Commands/DownCommand.php](packages/Webkul/Core/src/Console/Commands/DownCommand.php)
- [packages/Webkul/Core/src/Console/Commands/UpCommand.php](packages/Webkul/Core/src/Console/Commands/UpCommand.php)
- [packages/Webkul/Core/src/Facades/Core.php](packages/Webkul/Core/src/Facades/Core.php)
- [packages/Webkul/Core/src/Facades/ElasticSearch.php](packages/Webkul/Core/src/Facades/ElasticSearch.php)
- [packages/Webkul/Core/src/Facades/Menu.php](packages/Webkul/Core/src/Facades/Menu.php)
- [packages/Webkul/Core/src/Menu.php](packages/Webkul/Core/src/Menu.php)
- [packages/Webkul/Core/src/Menu/MenuItem.php](packages/Webkul/Core/src/Menu/MenuItem.php)
- [packages/Webkul/Core/src/Models/Channel.php](packages/Webkul/Core/src/Models/Channel.php)
- [packages/Webkul/Core/tests/Unit/MenuTest.php](packages/Webkul/Core/tests/Unit/MenuTest.php)
- [packages/Webkul/Shop/src/Resources/views/components/layouts/account/navigation.blade.php](packages/Webkul/Shop/src/Resources/views/components/layouts/account/navigation.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/layouts/index.blade.php](packages/Webkul/Shop/src/Resources/views/components/layouts/index.blade.php)

</details>



## Purpose and Scope

This document details Bagisto's menu and navigation system, which provides hierarchical, permission-aware navigation for both the Admin Panel and Shop Customer areas. The system supports multi-level menus, ACL integration, active state detection, and responsive layouts with collapsible sidebars and tabs.

This page covers the following key elements:

- Menu configuration (`menu.php` config)
- ACL integration for menu item visibility
- Core `Menu` and `MenuItem` classes and data flow
- Admin sidebar, tabs, and header layout components
- Shop customer account navigation
- Active state management
- The `Tree` utility used in nested menu rendering

For related system configurations like system settings in the Admin Panel or ACL itself, refer to [Configuration Management](#2.2) and [Security and Middleware](#10.4).

---

## Menu System Architecture

Bagisto’s menu system centers around a `Menu` class that transforms arrays loaded from configuration files into a nested tree of `MenuItem` objects, representing the navigation structure.

The system supports two primary "areas" with separate configurations and rendering:

- **Admin area:** Comprehensive, permission-checked multi-level menu for back-office admin users.
- **Customer area:** Simplified vertical navigation for authenticated shop customers.

### Core Classes and Relationships

```mermaid
classDiagram
    class Menu {
        +const ADMIN
        +const CUSTOMER
        -array items
        -array configMenu
        -string currentKey
        +addItem(MenuItem)
        +getItems(area) Collection
        +getCurrentActiveMenu(area) MenuItem
        -prepareMenuItems()
        -processSubMenuItems()
        -findMatchingItem()
        -removeUnauthorizedMenuItem()
    }
    
    class MenuItem {
        +string key
        +string name
        +string route
        +int sort
        +string icon
        +Collection children
        +getName() string
        +getIcon() string
        +getRoute() string
        +getUrl() string
        +haveChildren() bool
        +getChildren() Collection
        +isActive() bool
    }
    
    class MenuFacade {
        +getItems(area)
        +getCurrentActiveMenu(area)
    }
    
    Menu --> MenuItem : creates
    MenuItem --> MenuItem : children contain MenuItem
    MenuFacade --> Menu : facades the Menu class
    
    note for Menu "packages/Webkul/Core/src/Menu.php"
    note for MenuItem "packages/Webkul/Core/src/Menu/MenuItem.php"
```

- The `Menu` class loads and filters menu items.
- Each menu item is represented by a `MenuItem` instance with properties and methods for rendering and state.
- The `Menu` facade provides convenient static access (`menu()->getItems()`).

**Sources:** [packages/Webkul/Core/src/Menu.php:1-197](), [packages/Webkul/Core/src/Menu/MenuItem.php:1-103](), [packages/Webkul/Core/src/Facades/Menu.php:1-20]()

---

## Menu Configuration Structure

### Configuration Format

Menus are defined as arrays of items, often hierarchical using dot notation keys. Each item includes:

| Property | Type | Description |
|----------|------|-------------|
| `key` | string | Unique identifier (dot notation used for nesting, e.g., `sales.orders`) |
| `name` | string | Translation key for displayed menu label |
| `route` | string | The Laravel route name used for URL generation |
| `sort` | int | Sort order within the menu level |
| `icon` | string | CSS icon class (e.g., `icon-dashboard`) |

### Admin Menu Configuration Example

The admin menu is declared in `packages/Webkul/Admin/src/Config/menu.php` and merged during service provider bootstrapping:

```mermaid
graph TB
    AdminServiceProvider["AdminServiceProvider::register()"]
    MenuConfig["Config/menu.php"]
    ACLConfig["Config/acl.php"]
    
    AdminServiceProvider -->|"mergeConfigFrom()"| MenuConfig
    AdminServiceProvider -->|"mergeConfigFrom()"| ACLConfig
    
    MenuConfig -->|"config('menu.admin')"| MenuArray["Menu array"]
    ACLConfig -->|"bouncer()->hasPermission()"| PermissionFilter["Permission Filter"]
    
    MenuArray --> Menu["Menu::getItems('admin')"]
    PermissionFilter --> Menu
    
    Menu -->|"prepareMenuItems()"| MenuItemCollection["Collection<MenuItem>"]
    MenuItemCollection -->|"Rendered in Sidebar" Sidebar["admin/layouts/sidebar"]
```

Excerpt example from `menu.php`:

```php
[
    [
        'key'   => 'dashboard',
        'name'  => 'admin::app.components.layouts.sidebar.dashboard',
        'route' => 'admin.dashboard.index',
        'sort'  => 1,
        'icon'  => 'icon-dashboard',
    ],
    [
        'key'   => 'sales',
        'name'  => 'admin::app.components.layouts.sidebar.sales',
        'route' => 'admin.sales.orders.index',
        'sort'  => 2,
        'icon'  => 'icon-sales',
    ],
    [
        'key'   => 'sales.orders',
        'name'  => 'admin::app.components.layouts.sidebar.orders',
        'route' => 'admin.sales.orders.index',
        'sort'  => 1,
        'icon'  => '',
    ],
]
```

**Sources:** [packages/Webkul/Admin/src/Providers/AdminServiceProvider.php:39-55](), [packages/Webkul/Admin/src/Config/menu.php:1-97](), [packages/Webkul/Core/tests/Unit/MenuTest.php:10-32]()

---

## Menu Processing Pipeline

The menu system transforms the flat configuration into a hierarchical, permission-filtered collection of `MenuItem` objects.

```mermaid
graph TB
    ConfigArray["Config Array:<br/>menu.admin or menu.customer"]
    
    GetItems["Menu::getItems(area)"]
    
    ACLFilter{"area == 'admin'?"}
    FilterACL["Filter by bouncer()->hasPermission(item['key'])"]
    FilterCustomerWishlistGDPR["Customer area: filter wishlist and gdpr items"]
    
    PrepareMenu["prepareMenuItems()"]
    DotNotation["Convert to dot notation array"]
    Undot["Arr::undot() to hierarchy"]
    ProcessSubs["processSubMenuItems() recursively"]
    
    CreateItems["Create MenuItem objects"]
    RemoveUnauthorized["removeUnauthorizedMenuItem()"]
    SortBySortProp["Sort by 'sort'"]
    
    FinalCollection["Final Collection<MenuItem>"]
    
    ConfigArray --> GetItems
    GetItems -->|Yes| ACLFilter
    ACLFilter -->|Yes| FilterACL
    ACLFilter -->|No| FilterCustomerWishlistGDPR
    FilterACL --> PrepareMenu
    FilterCustomerWishlistGDPR --> PrepareMenu
    
    PrepareMenu --> DotNotation
    DotNotation --> Undot
    Undot --> ProcessSubs
    ProcessSubs --> CreateItems
    CreateItems --> RemoveUnauthorized
    RemoveUnauthorized --> SortBySortProp
    SortBySortProp --> FinalCollection
    
    style FinalCollection fill:#e8f5e9
```

### Key Methods

- **`Menu::getItems(string $area)`** [packages/Webkul/Core/src/Menu.php:47-84]()
  - Loads menu config for the specified area (admin/customer).
  - Filters admin menus using ACL permissions (`bouncer()->hasPermission()`).
  - Filters certain customer menu items based on config flags (wishlist, GDPR).
  - Returns a sorted collection of `MenuItem` objects.

- **`Menu::prepareMenuItems()`** [packages/Webkul/Core/src/Menu.php:89-115]()
  - Identifies the current active menu based on the current request.
  - Uses Laravel's `Arr::undot()` to flatten dot-notation keys to nested arrays.
  - Recursively processes submenus with `processSubMenuItems()`.

- **`Menu::processSubMenuItems(array $menuItem)`** [packages/Webkul/Core/src/Menu.php:120-137]()
  - Recursively constructs `MenuItem` instances.
  - Skips invalid subitems and sorts children by their `sort` property.
  - Allows unlimited nesting depth of the menu tree.

**Sources:** [packages/Webkul/Core/src/Menu.php:47-137]()

---

## Admin Panel Navigation

The admin interface uses a multi-level vertical sidebar, horizontal tabs, and a header with global utilities.

### Admin Sidebar

The sidebar renders first and second-level menu items with responsive collapsible behavior:

```mermaid
graph TB
    subgraph SidebarComponent
        SidebarBlade["admin/layouts/sidebar/index.blade.php"]
        MenuLoop["@foreach menu()->getItems('admin')"]
        
        MenuItem1["MenuItem (Dashboard, Sales, etc)"]
        SubMenu["Submenu items (Orders, Invoices, etc)"]
        
        SidebarCollapseComponent["v-sidebar-collapse Vue component"]
        SidebarStateCookie["sidebar_collapsed cookie"]
    end
    
    subgraph CSSClasses
        GroupContainer["Sidebar container with class 'sidebar-collapsed' or not"]
        GroupItem["Menu item group/item with active/inactive state"]
        ActiveClass["bg-blue-600 rounded-lg & text-white"]
        InactiveClass["hover:bg-gray-100"]
    end
    
    SidebarBlade --> MenuLoop
    MenuLoop --> MenuItem1
    MenuItem1 -->|haveChildren()| SubMenu
    
    MenuItem1 --> GroupItem
    GroupItem -->|isActive()| ActiveClass
    GroupItem -->|not active| InactiveClass
    
    SidebarBlade --> SidebarCollapseComponent
    SidebarCollapseComponent --> SidebarStateCookie
    SidebarStateCookie --> GroupContainer
```

- Sidebar items render icon and name.
- Active items get distinctive background and text color.
- Second-level submenu items show on parent item active or on hover in collapsed state.
- `v-sidebar-collapse` Vue component toggles sidebar width and stores state in a 1-month cookie.

Full sidebar view and toggle at  
`packages/Webkul/Admin/src/Resources/views/components/layouts/sidebar/index.blade.php` lines 1-124.

**Sources:** [packages/Webkul/Admin/src/Resources/views/components/layouts/sidebar/index.blade.php:1-124]()

---

### Admin Tabs Navigation (Third Level)

When inside a second-level menu, third-level menu items show as horizontal tabs below the admin header:

```mermaid
graph LR
    LayoutIndex["admin/layouts/index.blade.php"]
    TabsComponent["admin/layouts/tabs.blade.php"]
    
    CurrentActive["menu()->getCurrentActiveMenu('admin')"]
    GetChildren["getCurrentActiveMenu()->getChildren()"]
    
    TabLoop["@foreach tab in tabs"]
    TabLink["<a href='tab.getUrl()'>"]
    ActiveBorder["tab.isActive() ? '-mb-px border-blue-600 border-b-2' : ''"]
    
    LayoutIndex -->|includes| TabsComponent
    TabsComponent --> CurrentActive
    CurrentActive --> GetChildren
    GetChildren --> TabLoop
    TabLoop --> TabLink
    TabLink --> ActiveBorder
```

This is implemented in the blade at  
`packages/Webkul/Admin/src/Resources/views/components/layouts/tabs.blade.php` lines 1-21.

Tabs are hidden on mobile (`max-sm:hidden`), and active tab shows a bottom border.

**Sources:** [packages/Webkul/Admin/src/Resources/views/components/layouts/tabs.blade.php:1-21](), [packages/Webkul/Admin/src/Resources/views/components/layouts/index.blade.php:116-122]()

---

### Admin Header Components

The admin header provides:

| Element              | Location                                                      | Features                          |
|----------------------|---------------------------------------------------------------|----------------------------------|
| Hamburger Menu Icon   | `admin/layouts/header/index.blade.php` lines 5-12             | Toggles sidebar drawer on mobile |
| Logo                 | Same as above lines 14-30                                      | Links to dashboard                |
| Mega Search          | Vue component `v-mega-search` (lines 33-498)                  | Tabbed search for products, orders, categories, customers |
| Dark Mode Toggle     | Vue component `v-dark` (lines 48-54)                          | Switch light/dark mode            |
| Visit Shop Link      | Link to public storefront (lines 57-67)                       | Opens shop in a new tab           |
| Notifications        | Vue component `v-notifications` (lines 70-78)                 | Real-time notifications           |
| Admin Profile Dropdown| Profile with image or initials, account/logout actions(81-139)| User actions                     |
| Sidebar Menu Drawer  | x-admin::drawer for mobile sidebar navigation (lines 143-203) | Mobile friendly sidebar          |

**Mega Search Details:**

- Provides a tabbed interface searching across Products, Orders, Categories, and Customers.
- Uses live AJAX with 500ms debounce.
- Shows paginated search results, with links to full search pages.

**Sources:** [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php:1-498]()

---

## Shop Customer Account Navigation

The shop customer navigation is a two-level vertical menu with a profile hero section:

```mermaid
graph TB
    CustomerNav["shop/layouts/account/navigation.blade.php"] 
    CustomerAuth["auth()->guard('customer')->user()"]
    HeroSection["Profile picture, name, email"]
    
    MenuLoop["@foreach menu()->getItems('customer')"]
    FirstLevel["Parent Menu Items (Account, Orders, etc)"]
    SecondLevel["Child Menu Items (Edit Profile, Addresses, etc)"]
    
    WishlistCheck["Filter out 'account.wishlist' if wishlist disabled"]
    GDPRCheck["Filter out 'account.gdpr_data_request' if GDPR disabled"]
    
    CustomerNav --> CustomerAuth
    CustomerAuth --> HeroSection
    CustomerNav --> MenuLoop
    MenuLoop --> WishlistCheck
    MenuLoop --> GDPRCheck
    WishlistCheck --> FirstLevel
    GDPRCheck --> FirstLevel
    FirstLevel -->|haveChildren()| SecondLevel
```

Rendered in `packages/Webkul/Shop/src/Resources/views/components/layouts/account/navigation.blade.php` lines 1-53.

- Profile Hero shows customer image or fallback initial.
- First-level menus are headers.
- Second-level are clickable items with icons and active background.
- The `Menu` class filters `account.wishlist` and `account.gdpr_data_request` based on config.

**Sources:** [packages/Webkul/Shop/src/Resources/views/components/layouts/account/navigation.blade.php:1-53](), [packages/Webkul/Core/src/Menu.php:62-70]()

---

## MenuItem Class Reference

The `MenuItem` class encapsulates the individual menu entries.

### Key Properties

```php
class MenuItem
{
    public string $key;        // Unique key, e.g., 'sales.orders'
    public string $name;       // Translation string key
    public string $route;      // Laravel route name
    public int $sort;          // Sort order
    public string $icon;       // CSS icon class
    public Collection $children; // Children MenuItem objects
}
```

### Important Methods

- `getName()` — returns the translated display name [MenuItem.php:26-29]()
- `getIcon()` — returns icon CSS class [MenuItem.php:34-37]()
- `getRoute()` — returns route name [MenuItem.php:42-45]()
- `getUrl()` — creates full URL using route helper [MenuItem.php:50-53]()
- `haveChildren()` — indicates if this item has child menus [MenuItem.php:66-69]()
- `getChildren()` — returns the children as a collection [MenuItem.php:74-81]()
- `isActive()` — determines if the menu item or any child matches the current URL [MenuItem.php:86-101]()

The `isActive()` method uses `request()->fullUrlIs($this->getUrl().'/*')` to detect active states, including recursive child checks.

**Sources:** [packages/Webkul/Core/src/Menu/MenuItem.php:1-103]()

---

## Active State Detection

Menu items use active state to highlight current navigation context.

```mermaid
flowchart TB
    RequestURL["request()->fullUrlIs()"]
    MenuItemURL["MenuItem::getUrl()"]
    
    IsActive["MenuItem::isActive()"]
    
    Matches{"Request URL matches MenuItem::getUrl()/*?"}
    HasChildren{"MenuItem->haveChildren()?"}
    ChildLoop["foreach child in children"]
    ChildActive{"child->isActive() == true?"}
    
    ReturnTrue["return TRUE"]
    ReturnFalse["return FALSE"]
    
    RequestURL --> IsActive
    MenuItemURL --> IsActive
    IsActive --> Matches
    Matches -->|Yes| ReturnTrue
    Matches -->|No| HasChildren
    HasChildren -->|No| ReturnFalse
    HasChildren -->|Yes| ChildLoop
    ChildLoop --> ChildActive
    ChildActive -->|Yes| ReturnTrue
    ChildActive -->|No| ChildLoop
```

### Usage in Blade Templates

In the admin sidebar view (`sidebar/index.blade.php` lines 7-19):

```blade
<div class="px-4 group/item {{ $menuItem->isActive() ? 'active' : 'inactive' }}">
    <a href="{{ $menuItem->getUrl() }}"
       class="... {{ $menuItem->isActive() ? 'bg-blue-600 rounded-lg' : 'hover:bg-gray-100' }}">
        <span class="{{ $menuItem->getIcon() }} ... {{ $menuItem->isActive() ? 'text-white' : ''}}"></span>
        <p class="... {{ $menuItem->isActive() ? 'text-white' : ''}}">
            {{ $menuItem->getName() }}
        </p>
    </a>
</div>
```

In tabs view (`tabs.blade.php` lines 13-14):

```blade
<div class="{{ $tab->isActive() ? '-mb-px border-blue-600 border-b-2 transition' : '' }} ...">
```

This consistent method centralizes state determination.

**Sources:** [packages/Webkul/Core/src/Menu/MenuItem.php:86-101](), [packages/Webkul/Admin/src/Resources/views/components/layouts/sidebar/index.blade.php:7-33]()

---

## ACL Integration for Admin Menu

Admin menu items are filtered by permissions via the `bouncer()` ACL package to ensure users only see allowed menu items.

### Filtering Logic

Within `Menu::getItems()`, for area `admin`:

```php
case self::ADMIN:
    $this->configMenu = $configMenu
        ->filter(fn ($item) => bouncer()->hasPermission($item['key']))
        ->toArray();
    break;
```

This ensures menu items for which the admin user lacks permission are excluded.

### ACL Configuration

- ACL permissions are defined in `Config/acl.php` within the Admin package.
- These permissions correspond with menu keys.

This filtering is applied early in the menu retrieval process, improving security and UI clarity.

**Sources:** [packages/Webkul/Core/src/Menu.php:56-60](), [packages/Webkul/Admin/src/Config/acl.php](), [packages/Webkul/Admin/src/Providers/AdminServiceProvider.php:46-49]()

---

## Common Usage Examples

### Accessing Admin Menu Items in Blade Templates

```blade
@foreach (menu()->getItems('admin') as $menuItem)
    <a href="{{ $menuItem->getUrl() }}">
        <span class="{{ $menuItem->getIcon() }}"></span>
        {{ $menuItem->getName() }}
    </a>

    @if ($menuItem->haveChildren())
        @foreach ($menuItem->getChildren() as $subMenuItem)
            <a href="{{ $subMenuItem->getUrl() }}">
                {{ $subMenuItem->getName() }}
            </a>
        @endforeach
    @endif
@endforeach
```

### Getting Current Active Menu Tabs

```blade
@php
    $tabs = menu()->getCurrentActiveMenu('admin')?->getChildren();
@endphp

@if ($tabs && $tabs->isNotEmpty())
    @foreach ($tabs as $tab)
        <a href="{{ $tab->getUrl() }}">{{ $tab->getName() }}</a>
    @endforeach
@endif
```

### Mobile Sidebar Drawer (Admin)

Within the header blade (`header/index.blade.php` lines 143-203):

```blade
<i class="icon-menu ... lg:hidden" @click="$refs.sidebarMenuDrawer.open()"></i>

<x-admin::drawer position="left" width="270px" ref="sidebarMenuDrawer">
    <x-slot:content>
        <nav class="grid w-full gap-1.5">
            @foreach (menu()->getItems('admin') as $menuItem)
                <!-- same menu item markup as desktop sidebar -->
            @endforeach
        </nav>
    </x-slot>
</x-admin::drawer>
```

The drawer toggles visibility on smaller screens for responsive navigation.

**Sources:** [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php:143-203]()

---

## Menu System Extension and Customization

Developers can extend or customize the menu by:

1. Adding new menu items in a package or app `Config/menu.php` file.
2. Registering the configuration in the appropriate service provider using `mergeConfigFrom()`.
3. Adding corresponding ACL permission entries in `Config/acl.php` for admin access control.
4. Ensuring the Laravel route exists for new menu URLs.

The menu system automatically:

- Converts configuration arrays into nested hierarchies.
- Applies ACL filtering.
- Provides active state detection.
- Enables rendering in views through the `menu()` facade.

This modular design allows flexible menu extension without modifying core view files.

**Sources:** [packages/Webkul/Admin/src/Providers/AdminServiceProvider.php:39-55](), [packages/Webkul/Core/src/Menu.php:89-115]()

---

# Summary Diagram: Menu Configuration to UI Components

```mermaid
graph TD
    ConfigMenu["Config/menu.php (Admin & Customer arrays)"]
    ACLConfig["Config/acl.php (ACL permissions)"]
    MenuClass["Menu Class (packages/Webkul/Core/src/Menu.php)"]
    MenuItemClass["MenuItem Class (packages/Webkul/Core/src/Menu/MenuItem.php)"]
    AdminSidebarView["admin/layouts/sidebar/index.blade.php"]
    AdminHeaderView["admin/layouts/header/index.blade.php"]
    AdminTabsView["admin/layouts/tabs.blade.php"]
    ShopCustomerNav["shop/layouts/account/navigation.blade.php"]

    ConfigMenu -->|Merged by AdminServiceProvider| MenuClass
    ACLConfig -->|Permission filtering| MenuClass
    MenuClass -->|Creates| MenuItemClass
    MenuItemClass --> AdminSidebarView
    MenuItemClass --> AdminTabsView
    MenuItemClass --> ShopCustomerNav
    MenuItemClass --> AdminHeaderView

    style ConfigMenu fill:#f9f9f9,stroke:#333,stroke-width:1px
    style ACLConfig fill:#f9f9f9,stroke:#333,stroke-width:1px
    style MenuClass fill:#e8f5e9,stroke:#333,stroke-width:1px
    style MenuItemClass fill:#e8f5e9,stroke:#333,stroke-width:1px
    style AdminSidebarView fill:#e1f5ff,stroke:#333,stroke-width:1px
    style AdminHeaderView fill:#e1f5ff,stroke:#333,stroke-width:1px
    style AdminTabsView fill:#e1f5ff,stroke:#333,stroke-width:1px
    style ShopCustomerNav fill:#e1f5ff,stroke:#333,stroke-width:1px
```

---

# Summary Diagram: Natural Language Concepts to Code Entities

```mermaid
graph LR
    subgraph NaturalLanguage
        Dashboard["Dashboard Section"]
        Sales["Sales Section"]
        Catalog["Catalog Section"]
        Customers["Customer Section"]
        Marketing["Marketing Section"]
    end

    subgraph CodeEntities
        MenuConfig["menu.php Config (key: 'dashboard', 'sales', 'catalog')"]
        MenuItemClass["MenuItem Class"]
        MenuClass["Menu Class"]
        AdminSidebar["admin/layouts/sidebar/index.blade.php"]
        AdminTabs["admin/layouts/tabs.blade.php"]
        ACLConfig["acl.php"]
        BouncerFacade["bouncer()->hasPermission()"]
    end

    Dashboard --> MenuConfig
    Sales --> MenuConfig
    Catalog --> MenuConfig
    Customers --> MenuConfig
    Marketing --> MenuConfig

    MenuConfig --> MenuClass
    MenuClass --> MenuItemClass
    MenuClass --> ACLConfig
    ACLConfig --> BouncerFacade
    MenuClass --> AdminSidebar
    MenuItemClass --> AdminSidebar
    MenuClass --> AdminTabs
    MenuItemClass --> AdminTabs

    style NaturalLanguage fill:#fff4e1,stroke:#333,stroke-width:1px
    style CodeEntities fill:#e8f5e9,stroke:#333,stroke-width:1px
```

---

# References and Sources

- `packages/Webkul/Core/src/Menu.php` lines 1-197
- `packages/Webkul/Core/src/Menu/MenuItem.php` lines 1-103
- `packages/Webkul/Core/src/Facades/Menu.php` lines 1-20
- `packages/Webkul/Admin/src/Config/menu.php` lines 1-97
- `packages/Webkul/Admin/src/Config/acl.php`
- `packages/Webkul/Admin/src/Providers/AdminServiceProvider.php` lines 39-55, 46-49
- `packages/Webkul/Admin/src/Resources/views/components/layouts/sidebar/index.blade.php` lines 1-124
- `packages/Webkul/Admin/src/Resources/views/components/layouts/tabs.blade.php` lines 1-21
- `packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php` lines 1-498
- `packages/Webkul/Shop/src/Resources/views/components/layouts/account/navigation.blade.php` lines 1-53
- `packages/Webkul/Core/tests/Unit/MenuTest.php` lines 10-32

---

# Page: Admin Settings and Configuration Pages

# Admin Settings and Configuration Pages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/Http/Controllers/Settings/DataTransfer/ImportController.php](packages/Webkul/Admin/src/Http/Controllers/Settings/DataTransfer/ImportController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Settings/ThemeController.php](packages/Webkul/Admin/src/Http/Controllers/Settings/ThemeController.php)
- [packages/Webkul/Admin/src/Http/Controllers/Settings/UserController.php](packages/Webkul/Admin/src/Http/Controllers/Settings/UserController.php)
- [packages/Webkul/Admin/src/Resources/views/components/shimmer/settings/themes/category-carousel/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/shimmer/settings/themes/category-carousel/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/shimmer/settings/themes/footer-links/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/shimmer/settings/themes/footer-links/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/shimmer/settings/themes/image-carousel/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/shimmer/settings/themes/image-carousel/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/shimmer/settings/themes/product-carousel/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/shimmer/settings/themes/product-carousel/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/shimmer/settings/themes/services-content/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/shimmer/settings/themes/services-content/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/shimmer/settings/themes/static-content/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/shimmer/settings/themes/static-content/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/customers/groups/index.blade.php](packages/Webkul/Admin/src/Resources/views/customers/groups/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/marketing/communications/events/index.blade.php](packages/Webkul/Admin/src/Resources/views/marketing/communications/events/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/marketing/communications/subscribers/index.blade.php](packages/Webkul/Admin/src/Resources/views/marketing/communications/subscribers/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/marketing/search-seo/search-synonyms/index.blade.php](packages/Webkul/Admin/src/Resources/views/marketing/search-seo/search-synonyms/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/marketing/search-seo/search-terms/index.blade.php](packages/Webkul/Admin/src/Resources/views/marketing/search-seo/search-terms/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/marketing/search-seo/sitemaps/index.blade.php](packages/Webkul/Admin/src/Resources/views/marketing/search-seo/sitemaps/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/marketing/search-seo/url-rewrites/index.blade.php](packages/Webkul/Admin/src/Resources/views/marketing/search-seo/url-rewrites/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/settings/currencies/index.blade.php](packages/Webkul/Admin/src/Resources/views/settings/currencies/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/settings/data-transfer/imports/create.blade.php](packages/Webkul/Admin/src/Resources/views/settings/data-transfer/imports/create.blade.php)
- [packages/Webkul/Admin/src/Resources/views/settings/data-transfer/imports/edit.blade.php](packages/Webkul/Admin/src/Resources/views/settings/data-transfer/imports/edit.blade.php)
- [packages/Webkul/Admin/src/Resources/views/settings/data-transfer/imports/import.blade.php](packages/Webkul/Admin/src/Resources/views/settings/data-transfer/imports/import.blade.php)
- [packages/Webkul/Admin/src/Resources/views/settings/exchange-rates/index.blade.php](packages/Webkul/Admin/src/Resources/views/settings/exchange-rates/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/settings/locales/index.blade.php](packages/Webkul/Admin/src/Resources/views/settings/locales/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/settings/taxes/categories/index.blade.php](packages/Webkul/Admin/src/Resources/views/settings/taxes/categories/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/settings/themes/edit.blade.php](packages/Webkul/Admin/src/Resources/views/settings/themes/edit.blade.php)
- [packages/Webkul/Admin/src/Resources/views/settings/themes/edit/category-carousel.blade.php](packages/Webkul/Admin/src/Resources/views/settings/themes/edit/category-carousel.blade.php)
- [packages/Webkul/Admin/src/Resources/views/settings/themes/edit/footer-links.blade.php](packages/Webkul/Admin/src/Resources/views/settings/themes/edit/footer-links.blade.php)
- [packages/Webkul/Admin/src/Resources/views/settings/themes/edit/image-carousel.blade.php](packages/Webkul/Admin/src/Resources/views/settings/themes/edit/image-carousel.blade.php)
- [packages/Webkul/Admin/src/Resources/views/settings/themes/edit/product-carousel.blade.php](packages/Webkul/Admin/src/Resources/views/settings/themes/edit/product-carousel.blade.php)
- [packages/Webkul/Admin/src/Resources/views/settings/themes/edit/services-content.blade.php](packages/Webkul/Admin/src/Resources/views/settings/themes/edit/services-content.blade.php)
- [packages/Webkul/Admin/src/Resources/views/settings/themes/edit/static-content.blade.php](packages/Webkul/Admin/src/Resources/views/settings/themes/edit/static-content.blade.php)
- [packages/Webkul/Admin/src/Resources/views/settings/themes/index.blade.php](packages/Webkul/Admin/src/Resources/views/settings/themes/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/settings/users/index.blade.php](packages/Webkul/Admin/src/Resources/views/settings/users/index.blade.php)
- [packages/Webkul/Admin/src/Routes/auth-routes.php](packages/Webkul/Admin/src/Routes/auth-routes.php)
- [packages/Webkul/Admin/src/Routes/catalog-routes.php](packages/Webkul/Admin/src/Routes/catalog-routes.php)
- [packages/Webkul/Admin/src/Routes/cms-routes.php](packages/Webkul/Admin/src/Routes/cms-routes.php)
- [packages/Webkul/Admin/src/Routes/configuration-routes.php](packages/Webkul/Admin/src/Routes/configuration-routes.php)
- [packages/Webkul/Admin/src/Routes/customers-routes.php](packages/Webkul/Admin/src/Routes/customers-routes.php)
- [packages/Webkul/Admin/src/Routes/marketing-routes.php](packages/Webkul/Admin/src/Routes/marketing-routes.php)
- [packages/Webkul/Admin/src/Routes/notification-routes.php](packages/Webkul/Admin/src/Routes/notification-routes.php)
- [packages/Webkul/Admin/src/Routes/rest-routes.php](packages/Webkul/Admin/src/Routes/rest-routes.php)
- [packages/Webkul/Admin/src/Routes/sales-routes.php](packages/Webkul/Admin/src/Routes/sales-routes.php)
- [packages/Webkul/Admin/src/Routes/settings-routes.php](packages/Webkul/Admin/src/Routes/settings-routes.php)
- [packages/Webkul/Admin/src/Routes/web.php](packages/Webkul/Admin/src/Routes/web.php)
- [packages/Webkul/DataTransfer/src/Config/importers.php](packages/Webkul/DataTransfer/src/Config/importers.php)
- [packages/Webkul/DataTransfer/src/Database/Migrations/2024_01_11_154640_create_imports_table.php](packages/Webkul/DataTransfer/src/Database/Migrations/2024_01_11_154640_create_imports_table.php)
- [packages/Webkul/DataTransfer/src/Database/Migrations/2024_01_11_154741_create_import_batches_table.php](packages/Webkul/DataTransfer/src/Database/Migrations/2024_01_11_154741_create_import_batches_table.php)
- [packages/Webkul/DataTransfer/src/Helpers/Error.php](packages/Webkul/DataTransfer/src/Helpers/Error.php)
- [packages/Webkul/DataTransfer/src/Helpers/Import.php](packages/Webkul/DataTransfer/src/Helpers/Import.php)
- [packages/Webkul/DataTransfer/src/Models/Import.php](packages/Webkul/DataTransfer/src/Models/Import.php)
- [packages/Webkul/DataTransfer/src/Models/ImportBatch.php](packages/Webkul/DataTransfer/src/Models/ImportBatch.php)
- [packages/Webkul/Installer/src/Database/Seeders/Shop/ThemeCustomizationTableSeeder.php](packages/Webkul/Installer/src/Database/Seeders/Shop/ThemeCustomizationTableSeeder.php)
- [packages/Webkul/Product/src/Database/Migrations/2024_01_22_170814_add_unique_index_in_mapping_tables.php](packages/Webkul/Product/src/Database/Migrations/2024_01_22_170814_add_unique_index_in_mapping_tables.php)
- [packages/Webkul/Shop/src/Providers/ModuleServiceProvider.php](packages/Webkul/Shop/src/Providers/ModuleServiceProvider.php)
- [packages/Webkul/Shop/src/Resources/views/components/layouts/footer/index.blade.php](packages/Webkul/Shop/src/Resources/views/components/layouts/footer/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/layouts/services.blade.php](packages/Webkul/Shop/src/Resources/views/components/layouts/services.blade.php)

</details>



The Admin Settings and Configuration module provides the administrative interface for managing the fundamental building blocks of a Bagisto store. This includes localization (locales, currencies, exchange rates), organizational structures (channels, inventory sources), security (users, roles), taxation, and frontend visual customization (themes).

## Settings Routes and Controllers

All settings-related operations are grouped under the `settings` prefix in the admin panel. These routes map to specific controllers responsible for CRUD operations and specialized logic like exchange rate updates or mass deletions.

### Route Organization
The settings routes are defined in `packages/Webkul/Admin/src/Routes/settings-routes.php`.

| Module | Controller | Base Route |
| --- | --- | --- |
| Channels | `ChannelController` | `admin.settings.channels` |
| Currencies | `CurrencyController` | `admin.settings.currencies` |
| Exchange Rates | `ExchangeRateController` | `admin.settings.exchange_rates` |
| Locales | `LocaleController` | `admin.settings.locales` |
| Inventory Sources | `InventorySourceController` | `admin.settings.inventory_sources` |
| Users | `UserController` | `admin.settings.users` |
| Roles | `RoleController` | `admin.settings.roles` |
| Themes | `ThemeController` | `admin.settings.themes` |
| Data Transfer | `ImportController` | `admin.settings.data_transfer.imports` |

**Sources:** [packages/Webkul/Admin/src/Routes/settings-routes.php:19-183]()

### Data Flow: Settings Management
The following diagram illustrates how a settings request (e.g., creating a new Locale) flows through the system.

**Settings Request Lifecycle**
```mermaid
sequenceDiagram
    participant User as Admin User
    participant Route as settings-routes.php
    participant Ctrl as LocaleController
    participant Repo as LocaleRepository
    participant DB as Database (locales)

    User->>Route: POST /admin/settings/locales/create
    Route->>Ctrl: store()
    Ctrl->>Ctrl: validate(request)
    Ctrl->>Repo: create(data)
    Repo->>DB: INSERT INTO locales
    DB-->>Repo: Locale Object
    Repo-->>Ctrl: Locale Object
    Ctrl-->>User: Redirect with Success Flash
```
**Sources:** [packages/Webkul/Admin/src/Http/Controllers/Settings/LocaleController.php:77-110](), [packages/Webkul/Admin/src/Routes/settings-routes.php:74-84]()

---

## Theme Customization System

Bagisto uses a dynamic theme customization system that allows admins to modify the shop frontend without changing code. This is handled via the `ThemeController` and stored in the `theme_customizations` table.

### Theme Components
The system supports several content types for the frontend:
*   **Image Carousel:** Sliders for the homepage.
*   **Product Carousel:** Dynamic product listings (New, Featured).
*   **Category Carousel:** Visual links to specific categories.
*   **Static Content:** HTML/Text blocks for promotions.
*   **Footer Links:** Managed link groups for the footer.
*   **Services Content:** Informational icons/text (e.g., "Free Shipping").

### Implementation Detail: ThemeController
The `ThemeController` manages these customizations. It uses `Webkul\Theme\Repositories\ThemeCustomizationRepository` to persist data.

*   **Store/Update:** Validates the type and channel before saving [packages/Webkul/Admin/src/Http/Controllers/Settings/ThemeController.php:44-73]().
*   **Image Uploads:** Specifically handles file uploads for carousel images within the `store` method if an ID is present [packages/Webkul/Admin/src/Http/Controllers/Settings/ThemeController.php:46-54]().
*   **Template Rendering:** The `edit` view dynamically includes sub-templates based on the customization type [packages/Webkul/Admin/src/Resources/views/settings/themes/edit.blade.php:89-105]().

### Frontend Integration
The shop frontend retrieves these settings using the `ThemeCustomizationRepository`. For example, the footer component fetches links based on the active channel's theme code.

**Theme Data Interaction**
```mermaid
graph TD
    subgraph "Admin Space"
        TC[ThemeController] -->|Updates| TCR[ThemeCustomizationRepository]
        TCR -->|Saves| TCD[(theme_customizations Table)]
    end

    subgraph "Shop Space"
        Footer[footer/index.blade.php] -->|Injects| TCR
        TCR -->|Query by channel_id & theme_code| TCD
        TCD -->|Returns| Options[JSON Options]
        Options -->|Render| HTML[Frontend HTML]
    end
```
**Sources:** [packages/Webkul/Admin/src/Http/Controllers/Settings/ThemeController.php:14-23](), [packages/Webkul/Shop/src/Resources/views/components/layouts/footer/index.blade.php:7-22]()

---

## Data Transfer (Import/Export)

The `ImportController` handles bulk data operations. It supports multiple formats and utilizes a queue system for large datasets.

### Key Functions
*   **Supported Formats:** `csv`, `xls`, `xlsx`, `xml` [packages/Webkul/Admin/src/Http/Controllers/Settings/DataTransfer/ImportController.php:20]().
*   **Validation Strategies:** Supports `stop-on-errors` or `skip-errors` [packages/Webkul/Admin/src/Http/Controllers/Settings/DataTransfer/ImportController.php:72]().
*   **Queue Support:** Can process imports in the background if `process_in_queue` is enabled [packages/Webkul/Admin/src/Http/Controllers/Settings/DataTransfer/ImportController.php:91-95]().
*   **Storage:** Uploaded files are stored in the `private` disk under the `imports` directory [packages/Webkul/Admin/src/Http/Controllers/Settings/DataTransfer/ImportController.php:104-108]().

**Sources:** [packages/Webkul/Admin/src/Http/Controllers/Settings/DataTransfer/ImportController.php:15-119]()

---

## User and Role Management

The security settings allow defining administrative users and their access levels.

### User Management
`UserController` handles admin accounts. It includes features for profile image uploads and self-deletion confirmation [packages/Webkul/Admin/src/Http/Controllers/Settings/UserController.php:157-169](). The `v-users` Vue component is used in the index view to provide a reactive datagrid for managing users [packages/Webkul/Admin/src/Resources/views/settings/users/index.blade.php:6-26]().

### Role-Based Access Control (RBAC)
`RoleController` manages the `roles` table. Roles define permissions by mapping to ACL keys. When creating or editing a role, the admin selects from a tree of available permissions.

---

## Initializing Settings: Seeders

The `ThemeCustomizationTableSeeder` is responsible for populating the default theme settings during installation.

*   It deletes existing customizations to prevent duplicates [packages/Webkul/Installer/src/Database/Seeders/Shop/ThemeCustomizationTableSeeder.php:26-28]().
*   It inserts default records for all types (`image_carousel`, `static_content`, etc.) [packages/Webkul/Installer/src/Database/Seeders/Shop/ThemeCustomizationTableSeeder.php:36-156]().
*   It handles translations for the default locale by encoding configuration options into JSON [packages/Webkul/Installer/src/Database/Seeders/Shop/ThemeCustomizationTableSeeder.php:161-175]().

**Sources:** [packages/Webkul/Installer/src/Database/Seeders/Shop/ThemeCustomizationTableSeeder.php:11-175]()

---

# Page: Infrastructure

# Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [config/app.php](config/app.php)
- [config/cache.php](config/cache.php)
- [config/database.php](config/database.php)
- [config/services.php](config/services.php)
- [config/session.php](config/session.php)
- [database/migrations/2026_02_03_151924_create_sessions_table.php](database/migrations/2026_02_03_151924_create_sessions_table.php)
- [packages/Webkul/Admin/src/Providers/AdminServiceProvider.php](packages/Webkul/Admin/src/Providers/AdminServiceProvider.php)
- [packages/Webkul/Core/src/Console/Commands/ExchangeRateUpdate.php](packages/Webkul/Core/src/Console/Commands/ExchangeRateUpdate.php)
- [packages/Webkul/Core/src/Helpers/Exchange/ExchangeRate.php](packages/Webkul/Core/src/Helpers/Exchange/ExchangeRate.php)
- [packages/Webkul/Core/src/Helpers/Exchange/ExchangeRates.php](packages/Webkul/Core/src/Helpers/Exchange/ExchangeRates.php)
- [packages/Webkul/Core/src/Helpers/Exchange/FixerExchange.php](packages/Webkul/Core/src/Helpers/Exchange/FixerExchange.php)
- [packages/Webkul/Core/src/Providers/CoreServiceProvider.php](packages/Webkul/Core/src/Providers/CoreServiceProvider.php)

</details>



This document provides an overview of Bagisto's infrastructure layer, covering dependency management, caching strategies, database architecture, security mechanisms, payment gateway integrations, deployment environment, and testing infrastructure. It describes the foundational services and configurations that support the application's operation.

For information about configuration management and system settings, see [Configuration Management](#2.2). For details about the repository pattern implementation, see [Repository Pattern](#2.3). For deployment-specific considerations, refer to the child pages of this section.

---

## Purpose and Scope

The infrastructure layer encompasses:

- **Dependency Management**: Composer packages, Laravel framework, and third-party integrations
- **Caching Strategies**: Multi-layer caching including response cache, repository cache, and image cache
- **Database Architecture**: MySQL/MariaDB configuration, table prefixes, connection management, and Eloquent models
- **Security Infrastructure**: Security headers, middleware, CSRF protection, and sanitization
- **Payment Gateway Integrations**: PayPal, Stripe, Razorpay, PayU, and built-in payment methods
- **Testing Infrastructure**: Test frameworks, patterns, and automated workflows

This page serves as a high-level overview and links to child pages for in-depth technical details.

---

## System Architecture Overview

```mermaid
graph TB
    subgraph "Application Layer"
        ADMIN[Admin Panel]
        SHOP[Shop Frontend]
    end
    
    subgraph "Framework Layer"
        LARAVEL["Laravel 12<br/>Framework"]
        OCTANE["Laravel Octane<br/>(Optional)"]
    end
    
    subgraph "Core Services"
        CORE["Core Facade<br/>Webkul\Core\Core"]
        REPO["Repository Pattern<br/>CacheableRepository"]
        MENU["Menu System<br/>Webkul\Core\Menu"]
    end
    
    subgraph "Caching Layer"
        RESPONSE["Response Cache<br/>spatie/laravel-responsecache"]
        REPCACHE["Repository Cache<br/>prettus/l5-repository"]
        IMGCACHE["Image Cache<br/>bagisto/image-cache"]
        REDIS["Redis<br/>(Optional)"]
    end
    
    subgraph "Data Layer"
        MYSQL["MySQL/MariaDB<br/>Database"]
        ELASTIC["Elasticsearch 8.10+<br/>Search Engine"]
        FILESYS["File System<br/>Storage"]
    end
    
    subgraph "Security Layer"
        SECHEADERS["SecureHeaders<br/>Middleware"]
        SANCTUM["Laravel Sanctum<br/>API Auth"]
        CSRF["CSRF Protection"]
    end
    
    ADMIN --> LARAVEL
    SHOP --> LARAVEL
    LARAVEL --> OCTANE
    LARAVEL --> CORE
    LARAVEL --> REPO
    LARAVEL --> MENU
    
    CORE --> REPCACHE
    REPO --> REPCACHE
    
    RESPONSE --> REDIS
    REPCACHE --> REDIS
    IMGCACHE --> FILESYS
    
    LARAVEL --> RESPONSE
    LARAVEL --> IMGCACHE
    
    REPO --> MYSQL
    CORE --> MYSQL
    
    ADMIN --> ELASTIC
    SHOP --> ELASTIC
    
    LARAVEL --> SECHEADERS
    LARAVEL --> SANCTUM
    LARAVEL --> CSRF
    
    style LARAVEL fill:#fff4e1
    style MYSQL fill:#e8f5e9
    style REDIS fill:#f3e5f5
    style ELASTIC fill:#e1f5ff
```

**Sources:** [packages/Webkul/Core/src/Core.php:1-1020](), [composer.json:1-154](), [packages/Webkul/Core/src/Eloquent/Repository.php:1-224]()

---

## Core Infrastructure Components

### Version Management

Bagisto maintains its version information in the `Webkul\Core\Core` class. It exposes this version through the `Core::version()` method, sets the HTTP header `X-Built-With: Bagisto` on responses, and includes a `<meta name="generator" content="Bagisto">` tag in HTML layouts.

```mermaid
graph LR
    VERSION["Core::BAGISTO_VERSION<br/>'2.3.x-dev'"]
    METHOD["Core::version()"]
    HEADER["X-Built-With: Bagisto"]
    
    VERSION --> METHOD
    METHOD --> HEADER
```

**Sources:** [packages/Webkul/Core/src/Core.php:23-27](), [packages/Webkul/Core/src/Core.php:109-116](), [packages/Webkul/Core/src/Http/Middleware/SecureHeaders.php:46]()

### Framework Requirements

| Component      | Version            | Purpose            |
|----------------|--------------------|--------------------|
| PHP            | ^8.3               | Runtime environment |
| Laravel        | ^12.0              | Framework foundation|
| MySQL/MariaDB  | 5.7+ / 10.2+       | Primary database    |
| Composer       | 2.x                | Dependency management |
| Node.js / NPM  | 18+ (asset build)  | Frontend asset compilation |

**Required PHP Extensions:**

- `ext-calendar`
- `ext-curl`
- `ext-intl`
- `ext-mbstring`
- `ext-openssl`
- `ext-pdo`
- `ext-pdo_mysql`
- `ext-tokenizer`

**Sources:** [composer.json:10-19]()

---

## Dependency Stack

### Core Laravel Dependencies and Key Packages

```mermaid
graph TB
    subgraph "Laravel Packages"
        FRAMEWORK["laravel/framework: ^12.0"]
        OCTANE["laravel/octane: ^2.3"]
        SANCTUM["laravel/sanctum: ^4.0"]
        SOCIALITE["laravel/socialite: ^5.0"]
        UI["laravel/ui: ^4.0"]
    end
    
    subgraph "Database & ORM"
        TRANSLATABLE["astrotomic/laravel-translatable: ^11.16"]
        REPOSITORY["prettus/l5-repository: ^2.6"]
        NESTEDSET["kalnoy/nestedset: ^6.0"]
    end
    
    subgraph "Search & Data"
        ELASTICSEARCH["elasticsearch/elasticsearch: ^8.10"]
        EXCEL["maatwebsite/excel: ^3.1"]
    end
    
    subgraph "Media & Files"
        INTERVENTION["intervention/image: ^3.0"]
        IMAGECACHE["bagisto/image-cache: dev-master"]
        DOMPDF["barryvdh/laravel-dompdf: ^2.0"]
        MPDF["mpdf/mpdf: ^8.2"]
    end
    
    subgraph "Caching & Performance"
        RESPONSECACHE["spatie/laravel-responsecache: ^7.4"]
        PREDIS["predis/predis: ^2.2"]
    end
    
    FRAMEWORK --> OCTANE
    FRAMEWORK --> SANCTUM
    FRAMEWORK --> SOCIALITE
    
    REPOSITORY --> RESPONSECACHE
    
    ELASTICSEARCH --> SEARCH[Search System]
    TRANSLATABLE --> I18N[Localization]
```

### Highlights of Third-Party Integrations

| Package                          | Purpose                 | Configuration & Notes                     |
|---------------------------------|-------------------------|------------------------------------------|
| `spatie/laravel-responsecache`  | Full-page response cache| Enabled by default via `.env` (`RESPONSE_CACHE_ENABLED=true`) |
| `spatie/laravel-sitemap`         | Sitemap generation      | Configurable file limits, priorities     |
| `laravel/octane`                 | Application server      | Optional; supports Swoole/RoadRunner     |
| `diglactic/laravel-breadcrumbs` | Breadcrumb navigation   | Used in Admin and Shop frontend           |
| `pusher/pusher-php-server`       | Real-time notifications | Broadcast support                         |
| `stevebauman/purify`             | HTML sanitization       | Content security for input sanitizing    |

**Sources:** [composer.json:20-48](), [composer.lock:1-100](), [.env.example:54]()

---

## Environment Configuration

### Database Configuration

The default database connection is MySQL, configurable via environment variables, with fallback to MariaDB or others supported by Laravel.

```mermaid
graph LR
    ENV[".env Configuration"]
    CONFIG["config/database.php"]
    CONNECTION["DB Connection"]
    
    ENV -->|DB_CONNECTION| CONFIG
    ENV -->|DB_HOST| CONFIG
    ENV -->|DB_PORT| CONFIG
    ENV -->|DB_DATABASE| CONFIG
    ENV -->|DB_USERNAME| CONFIG
    ENV -->|DB_PASSWORD| CONFIG
    ENV -->|DB_PREFIX| CONFIG
    
    CONFIG --> CONNECTION
    
    CONNECTION --> MYSQL["MySQL Driver<br/>utf8mb4_unicode_ci"]
    CONNECTION --> MARIADB["MariaDB Driver<br/>utf8mb4_unicode_ci"]
```

**Default Database Settings:**

- **Driver**: `mysql` (default)
- **Host**: `127.0.0.1`
- **Port**: `3306`
- **Charset**: `utf8mb4`
- **Collation**: `utf8mb4_unicode_ci`
- **Prefix**: Configurable by `DB_PREFIX` environment variable (empty by default)
- **Strict mode**: Off (`strict = false`) for compatibility

This configuration is found in the `config/database.php` file and influenced by `.env` variable defaults.

**Sources:** [config/database.php:45-63](), [.env.example:26-32]()

### Cache Configuration

Bagisto supports various cache stores configurable via `.env` and `config/cache.php`:

| Driver    | Use Case                   | Notes/Settings                          |
|-----------|----------------------------|---------------------------------------|
| `file`    | Default cache store         | Stores in `storage/framework/cache/data` |
| `redis`   | High-performance caching    | Requires Redis server setup            |
| `database`| Shared cache persistence    | Uses cache table                       |
| `memcached`| Distributed caching        | Using memcached servers                |
| `array`   | Testing/temporary cache     | In-memory only, non-persistent         |

Environment variables include:

- `CACHE_STORE` (default: file)
- `CACHE_PREFIX`
- Redis-specific variables: `REDIS_HOST`, `REDIS_PORT`, `REDIS_PASSWORD`, `REDIS_CACHE_CONNECTION`

**Sources:** [config/cache.php:1-109](), [.env.example:44-52]()

### Session Configuration

The session driver is database by default (`SESSION_DRIVER=database`), with options for Redis or file.

```mermaid
graph TB
    SESSION["Session Configuration"]
    
    SESSION --> FILE["File Driver<br/>storage/framework/sessions"]
    SESSION --> REDIS["Redis Driver<br/>Persistent sessions"]
    SESSION --> DATABASE["Database Driver<br/>sessions table"]
    SESSION --> COOKIE["Cookie Driver<br/>Client-side storage"]
    
    SESSION --> SECURITY["Security Settings"]
    
    SECURITY --> HTTPONLY["http_only: true<br/>Prevents JS access"]
    SECURITY --> SECURE["secure: HTTPS only<br/>Based on SESSION_SECURE_COOKIE"]
    SECURITY --> SAMESITE["same_site: lax<br/>CSRF mitigation"]
    SECURITY --> ENCRYPT["encrypt: optional<br/>SESSION_ENCRYPT"]
```

**Key Session Settings:**

- **Lifetime**: defaults to 120 minutes (`SESSION_LIFETIME`)
- **HttpOnly**: true (prevent JavaScript cookie access)
- **SameSite**: `lax` (CSRF protection, allows cross-site navigation)
- **Secure cookies**: enabled if HTTPS in use
- **Cookie name**: derived from the application name, slugged with suffix `_session`

**Sources:** [config/session.php:1-217](), [.env.example:34-38]()

---

## Repository Caching Infrastructure

Bagisto's repository pattern uses the `Webkul\Core\Eloquent\Repository` class with caching enabled through the `CacheableRepository` trait (from `prettus/l5-repository` package).

```mermaid
graph TB
    REPO["Repository<br/>Webkul\Core\Eloquent\Repository"]
    CACHE["CacheableRepository Trait<br/>prettus/l5-repository"]
    
    REPO --> CACHE
    
    CACHE --> ALLOWED["allowedCache(method)<br/>Caching enabled check"]
    CACHE --> CLEAN["allowedClean()<br/>Cache invalidation check"]
    
    ALLOWED --> ONLY["cacheOnly array<br/>Whitelist methods"]
    ALLOWED --> EXCEPT["cacheExcept array<br/>Blacklist methods"]
    
    CLEAN --> CONFIG["repository.cache.clean.enabled<br/>Global config"]
    
    REPO --> METHODS["Standard repo methods"]
    
    METHODS --> FIND["find(id), findOrFail(id)"]
    METHODS --> QUERY["findByField(), findWhere()"]
    METHODS --> AGGREGATE["count(), sum(), avg()"]
```

Caching can be selectively enabled or disabled per method and globally via configuration.

**Sources:** [packages/Webkul/Core/src/Eloquent/Repository.php:9-224]()

---

## Security Infrastructure

### Security Headers Middleware

The `SecureHeaders` middleware applies a suite of HTTP security headers on all responses for improved security.

| Header                   | Value                                   | Purpose                      |
|--------------------------|---------------------------------------|------------------------------|
| `Referrer-Policy`        | `no-referrer-when-downgrade`          | Controls referer data         |
| `X-Content-Type-Options`  | `nosniff`                             | Prevent content sniffing      |
| `X-XSS-Protection`       | `1; mode=block`                       | Enable browser XSS filter    |
| `X-Frame-Options`        | `DENY`                               | Prevent clickjacking          |
| `Strict-Transport-Security` | `max-age=31536000; includeSubDomains` | Enforce HTTPS                 |
| `X-Built-With`           | `Bagisto`                            | Identifies platform header    |

**Sources:** [packages/Webkul/Core/src/Http/Middleware/SecureHeaders.php:1-65]()

### CSRF Protection

Laravel's native CSRF protection is active by default for all state-changing HTTP requests. Tokens are:

- Generated per session
- Verified on POST/PUT/PATCH/DELETE methods
- Embedded in Blade forms using `@csrf`
- Sent in AJAX requests via `X-CSRF-TOKEN` header

### Content Sanitization

User-generated HTML input is sanitized to prevent XSS and injection, leveraging the `stevebauman/purify` package. Sanitization commonly applies to:

- Product descriptions (TinyMCE input)
- CMS page content
- Customer reviews
- Email templates

**Sources:** [composer.json:48]()

---

## Payment Gateway Integrations

Bagisto supports multiple payment gateways and built-in methods, each provided as separate packages or modules:

- **PayPal**: SmartButton and Standard controllers handle PayPal payments with PayPal Server SDK.
- **Stripe**: Integration includes Stripe PHP SDK and payment flow controllers.
- **Razorpay**: Razorpay payment support with server-side integration.
- **PayU**: PayU gateway integration.
- **Built-in Methods**: Cash On Delivery, Money Transfer (offline payment).

All payment integrations are managed through the `Webkul\Payment` facade and related service classes.

For more details, see [Payment Gateway Integrations](#10.5).

---

## Testing Infrastructure

Bagisto uses a robust testing infrastructure including:

- **Pest PHP** and **PHPUnit** for feature and unit tests
- **Playwright** for end-to-end testing of Admin and Shop frontends
- **Codeception** for functional testing
- Test factories and database seeders for test data setup
- Custom concerns in `ShopTestBench` for test environment helpers
- Continuous Integration (CI/CD) workflows to run tests automatically on push

For a detailed guide, see [Testing Infrastructure](#10.6).

---

## Deployment Considerations

### Recommended Production Settings

| Configuration               | Development           | Production              |
|-----------------------------|----------------------|------------------------|
| `APP_DEBUG`                 | `true`               | `false`                |
| `APP_ENV`                   | `local`              | `production`           |
| `RESPONSE_CACHE_ENABLED`    | `false`              | `true`                 |
| `SESSION_DRIVER`            | `file`               | `redis` or `database`  |
| `CACHE_STORE`               | `file`               | `redis`                |
| `QUEUE_CONNECTION`          | `sync`               | `redis` or `database`  |
| Database SSL                | off                  | recommended on          |

### Performance Optimization

1. Enable full-page response caching (`RESPONSE_CACHE_ENABLED=true`).
2. Use Redis for cache, sessions, and queues.
3. Leverage Laravel Octane with Swoole or RoadRunner to improve request handling.
4. Optimize Composer’s autoloader: `composer install --optimize-autoloader --no-dev`.
5. Cache configurations and routes using Artisan commands.
6. Use the Image Cache package with CDN for static assets.

**Sources:** [.env.example:1-81](), [composer.json:136-144]()

---

## Related Documentation

For detailed information about specific infrastructure components, see:

- [Dependency Management](#10.1) — Composer setup, Laravel packages, third-party integrations, and package versions.
- [Caching Strategy](#10.2) — Multi-layer caching: response cache, repository cache, image cache, and Redis.
- [Database and Models](#10.3) — Database schema, migrations, Eloquent models, and relationships.
- [Security and Middleware](#10.4) — Security headers, CSRF protection, content sanitization, and authentication.
- [Payment Gateway Integrations](#10.5) — PayPal, Stripe, Razorpay, PayU, and built-in payment methods.
- [Testing Infrastructure](#10.6) — Test infrastructure, patterns, and CI/CD workflows.

---

# Diagrams Bridging Natural Language to Code Entities

### Diagram 1: Dependency Management and Key Packages to Their Composer Entries

```mermaid
graph TD
    LARAVELFW["laravel/framework"]
    OCTANE["laravel/octane"]
    ELASTIC["elasticsearch/elasticsearch"]
    RESP_CACHE["spatie/laravel-responsecache"]
    IMAGE_CACHE["bagisto/image-cache"]
    DOMPDF["barryvdh/laravel-dompdf"]
    MPDF["mpdf/mpdf"]
    SOCIALITE["laravel/socialite"]
    PRETTUS_REPO["prettus/l5-repository"]

    LARAVELFW[("composer.json\nLine 32")]
    OCTANE[("composer.json\nLine 33")]
    ELASTIC[("composer.json\nLine 23")]
    RESP_CACHE[("composer.json\nLine 48")]
    IMAGE_CACHE[("composer.json\nLine 85")]
    DOMPDF[("composer.json\nLine 21")]
    MPDF[("composer.json\nLine 39")]
    SOCIALITE[("composer.json\nLine 35")]
    PRETTUS_REPO[("composer.json\nLine 44")]

    LARAVELFW -->|Dependency| OCTANE
    LARAVELFW -->|Dependency| SOCIALITE
    PRETTUS_REPO -->|Dependency| RESP_CACHE
```

---

### Diagram 2: Core Service Provider Role in Infrastructure Bootstrap

```mermaid
graph LR
    CSP["Webkul\Core\Providers\CoreServiceProvider\n(packages/Webkul/Core/src/Providers/CoreServiceProvider.php:22-141)"]
    CMD["Commands:\nBagistoVersion, ExchangeRateUpdate, InvoiceOverdueCron, TranslationsChecker"]
    EVENT["Event Listeners\n(e.g. bagisto.shop.layout.body.after)"]
    OVERRIDE["Override exceptions and middleware\nExceptionHandler, Maintenance Middleware"]
    ELASTIC_CLIENT["ElasticSearch Client Singleton"]
    BLADE_COMPILER["Custom Blade Compiler Singleton"]

    CSP --> CMD
    CSP --> EVENT
    CSP --> OVERRIDE
    CSP --> ELASTIC_CLIENT
    CSP --> BLADE_COMPILER
```

---

**End of Infrastructure Page**

---

# Page: Dependency Management

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CHANGELOG.md](CHANGELOG.md)
- [UPGRADE.md](UPGRADE.md)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [config/app.php](config/app.php)
- [config/cache.php](config/cache.php)
- [config/database.php](config/database.php)
- [config/services.php](config/services.php)
- [config/session.php](config/session.php)
- [database/migrations/2026_02_03_151924_create_sessions_table.php](database/migrations/2026_02_03_151924_create_sessions_table.php)
- [packages/Webkul/Admin/src/Providers/AdminServiceProvider.php](packages/Webkul/Admin/src/Providers/AdminServiceProvider.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/products/edit.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/products/edit.blade.php)
- [packages/Webkul/Core/src/Console/Commands/ExchangeRateUpdate.php](packages/Webkul/Core/src/Console/Commands/ExchangeRateUpdate.php)
- [packages/Webkul/Core/src/Core.php](packages/Webkul/Core/src/Core.php)
- [packages/Webkul/Core/src/Helpers/Exchange/ExchangeRate.php](packages/Webkul/Core/src/Helpers/Exchange/ExchangeRate.php)
- [packages/Webkul/Core/src/Helpers/Exchange/ExchangeRates.php](packages/Webkul/Core/src/Helpers/Exchange/ExchangeRates.php)
- [packages/Webkul/Core/src/Helpers/Exchange/FixerExchange.php](packages/Webkul/Core/src/Helpers/Exchange/FixerExchange.php)
- [packages/Webkul/Core/src/Providers/CoreServiceProvider.php](packages/Webkul/Core/src/Providers/CoreServiceProvider.php)
- [packages/Webkul/Product/src/Helpers/BundleOption.php](packages/Webkul/Product/src/Helpers/BundleOption.php)
- [packages/Webkul/Product/src/Helpers/ConfigurableOption.php](packages/Webkul/Product/src/Helpers/ConfigurableOption.php)
- [packages/Webkul/Product/src/Helpers/ProductType.php](packages/Webkul/Product/src/Helpers/ProductType.php)
- [packages/Webkul/Product/src/Helpers/Review.php](packages/Webkul/Product/src/Helpers/Review.php)
- [packages/Webkul/Product/src/Models/Product.php](packages/Webkul/Product/src/Models/Product.php)
- [packages/Webkul/Product/src/Models/ProductFlat.php](packages/Webkul/Product/src/Models/ProductFlat.php)
- [packages/Webkul/RMA/src/Resources/manifest.php](packages/Webkul/RMA/src/Resources/manifest.php)

</details>



## Purpose and Scope

This document describes Bagisto's dependency management strategy using Composer, including core framework dependencies, third-party integrations, PHP extension requirements, and internal package organization. It covers both production dependencies required for runtime operation and development dependencies used during testing and debugging.

For information about the internal Webkul package structure and modular architecture, see [Package Structure](#1.2). For deployment and production environment setup, see [Infrastructure](#10).

---

## Overview

Bagisto uses Composer as its primary dependency manager, adhering to PHP-FIG standards with PSR-4 autoloading. The application requires PHP 8.3+ and Laravel 12, building on top of a curated set of third-party packages that provide specialized functionality for e-commerce operations.

**Sources:** [composer.json:1-154]()

---

## PHP Requirements

### Minimum PHP Version

Bagisto requires **PHP ^8.3** to leverage modern PHP features including typed properties, constructor property promotion, and improved error handling. This was updated in v2.4.0.

**Sources:** [composer.json:11](), [UPGRADE.md:28-30]()

### Required PHP Extensions

The following PHP extensions must be enabled in the runtime environment:

| Extension | Purpose |
|-----------|---------|
| `ext-calendar` | Date and calendar calculations for booking products |
| `ext-curl` | HTTP client operations for API integrations (PayPal, OpenAI, etc.) |
| `ext-intl` | Internationalization support for multi-locale formatting |
| `ext-mbstring` | Multibyte string handling for Unicode content |
| `ext-openssl` | SSL/TLS encryption for secure communications |
| `ext-pdo` | Database abstraction layer |
| `ext-pdo_mysql` | MySQL/MariaDB driver for database operations |
| `ext-tokenizer` | PHP tokenization for Laravel framework internals |

**Sources:** [composer.json:11-19]()

---

## Core Framework Dependencies

### Laravel Framework Stack

```mermaid
graph TB
    subgraph "Laravel 12 Core"
        FRAMEWORK["laravel/framework<br/>^12.0"]
        SANCTUM["laravel/sanctum<br/>^4.0<br/>API Authentication"]
        OCTANE["laravel/octane<br/>^2.3<br/>Performance Boost"]
        UI["laravel/ui<br/>^4.0<br/>Frontend Scaffolding"]
        SOCIALITE["laravel/socialite<br/>^5.0<br/>OAuth Providers"]
        TINKER["laravel/tinker<br/>^2.10<br/>REPL Console"]
    end
    
    subgraph "Laravel Ecosystem"
        CONCORD["konekt/concord<br/>^1.16<br/>Modular Architecture"]
        TRANSLATABLE["astrotomic/laravel-translatable<br/>^11.16<br/>Model Translations"]
        BREADCRUMBS["diglactic/laravel-breadcrumbs<br/>^10.0<br/>Navigation Breadcrumbs"]
    end
    
    FRAMEWORK --> SANCTUM
    FRAMEWORK --> OCTANE
    FRAMEWORK --> UI
    FRAMEWORK --> SOCIALITE
    FRAMEWORK --> TINKER
    FRAMEWORK --> CONCORD
    FRAMEWORK --> TRANSLATABLE
    FRAMEWORK --> BREADCRUMBS
```

**Sources:** [composer.json:32-37](), [composer.json:20-23](), [composer.json:30]()

#### Key Framework Packages

**Laravel Sanctum** (`laravel/sanctum ^4.0`) provides lightweight API authentication for SPA and mobile applications, used extensively in Bagisto's REST API endpoints for the shop frontend.

**Laravel Octane** (`laravel/octane ^2.3`) enables high-performance application serving using Swoole or RoadRunner, significantly reducing response times by keeping the application in memory between requests.

**Konekt Concord** (`konekt/concord ^1.16`) provides the modular architecture foundation, allowing Bagisto's 30+ packages to be discovered and registered automatically. It extends Laravel's service provider system with module-aware conventions.

**Astrotomic Translatable** (`astrotomic/laravel-translatable ^11.16`) implements the translation pattern for Eloquent models, enabling per-locale attribute storage without complex joins. This powers Bagisto's multi-language product catalogs and category translations.

**Sources:** [composer.json:30-36](), [composer.json:20](), [composer.json:23]()

---

## Third-Party Integration Packages

### Database and Search

```mermaid
graph LR
    subgraph "Data Storage"
        MYSQL["MySQL/MariaDB<br/>via PDO"]
        REDIS["Redis<br/>predis/predis ^2.2"]
        ES["Elasticsearch<br/>elasticsearch/elasticsearch ^8.10"]
    end
    
    subgraph "Data Processing"
        CARBON["nesbot/carbon<br/>^3.0<br/>Date Handling"]
        NESTEDSET["kalnoy/nestedset<br/>^6.0<br/>Category Trees"]
        REPOSITORY["prettus/l5-repository<br/>^2.6<br/>Repository Pattern"]
    end
    
    MYSQL --> REPOSITORY
    REDIS --> REPOSITORY
    ES --> REPOSITORY
```

**Sources:** [composer.json:24](), [composer.json:28](), [composer.json:40](), [composer.json:43-44]()

#### Elasticsearch Client

The `elasticsearch/elasticsearch ^8.10` package provides the official PHP client for Elasticsearch 8.x, used in [packages/Webkul/Core/src/Providers/CoreServiceProvider.php:131-134]() for full-text product search, faceted filtering, and search synonym expansion.

#### Redis Integration

`predis/predis ^2.2` implements the Redis protocol in pure PHP, providing session storage, cache backend, and queue driver functionality without requiring the phpredis extension.

#### Category Tree Management

`kalnoy/nestedset ^6.0` implements the nested set model for efficient hierarchical category queries, enabling single-query retrieval of entire category trees with path ancestry.

**Sources:** [composer.json:24](), [composer.json:28](), [composer.json:43]()

---

## Business Logic Packages

### Payment and Export Integrations

| Package | Version | Purpose |
|---------|---------|---------|
| `paypal/paypal-server-sdk` | ^2.0 | PayPal payment gateway integration (upgraded in v2.4.0) |
| `razorpay/razorpay` | ^2.9 | Razorpay payment gateway integration (added in v2.4.0) |
| `stripe/stripe-php` | ^17.3 | Stripe payment gateway integration (added in v2.4.0) |
| `maatwebsite/excel` | ^3.1.46 | Excel import/export for products and orders |
| `barryvdh/laravel-dompdf` | ^2.0.0|^3.0 | PDF generation for invoices and packing slips |
| `mpdf/mpdf` | ^8.2 | Alternative PDF engine with Unicode support |

**Sources:** [composer.json:21](), [composer.json:38-39](), [composer.json:41](), [composer.json:45](), [composer.json:49](), [CHANGELOG.md:29-31](), [CHANGELOG.md:27-28](), [CHANGELOG.md:24-25]()

### Image Processing

```mermaid
graph TB
    INTERVENTION["intervention/image<br/>^2.4|^3.0<br/>GD/Imagick Wrapper"]
    IMAGECACHE["Webkul/ImageCache<br/>(internal package)<br/>Lazy Image Generation"]
    SVGSANITIZE["enshrined/svg-sanitize<br/>^0.22.0<br/>SVG Upload Security"]
    
    INTERVENTION --> IMAGECACHE
    SVGSANITIZE --> IMAGECACHE
```

**Sources:** [composer.json:26](), [composer.json:25](), [composer.json:85]()

**Intervention Image** (`intervention/image ^2.4|^3.0`) provides a unified API for GD and Imagick image manipulation libraries. Bagisto uses it for product image resizing, watermarking, and format conversion.

**Webkul Image Cache** (`Webkul\ImageCache`) is an internal package that extends Intervention Image with on-demand image generation and caching. When an image size is requested that doesn't exist, it's generated once and cached for future requests.

**SVG Sanitize** (`enshrined/svg-sanitize ^0.22.0`) strips dangerous JavaScript and external resource references from uploaded SVG files, preventing XSS attacks while preserving valid SVG markup.

**Sources:** [composer.json:25-26]()

---

## Performance and Caching Packages

### Response Caching Strategy

```mermaid
graph TB
    REQUEST["HTTP Request"]
    RESPONSECACHE["spatie/laravel-responsecache<br/>^7.4"]
    CACHE["Cache Store<br/>File/Redis/Memcached"]
    APPLICATION["Laravel Application"]
    
    REQUEST --> RESPONSECACHE
    RESPONSECACHE --> |Cache Hit| CACHE
    RESPONSECACHE --> |Cache Miss| APPLICATION
    APPLICATION --> CACHE
    CACHE --> RESPONSECACHE
```

**Sources:** [composer.json:47]()

`spatie/laravel-responsecache ^7.4` implements HTTP response caching middleware that stores entire rendered page responses in cache, bypassing most of the Laravel stack for cached pages. This dramatically reduces server load for catalog pages with high traffic.

Configuration in [.env.example:55]() shows `RESPONSE_CACHE_ENABLED=true` as the default setting.

**Sources:** [composer.json:47](), [.env.example:55]()

---

## Content Management Packages

### Security and SEO

| Package | Version | Purpose |
|---------|---------|---------|
| `stevebauman/purify` | ^6.3 | HTML sanitization using HTMLPurifier |
| `spatie/laravel-sitemap` | ^7.3 | XML sitemap generation for SEO |
| `laravel/ai` | ^0.2.2 | Laravel AI SDK for Magic AI integration (added in v2.4.0) |
| `khaled.alshamaa/ar-php` | ^6.0.0 | Arabic language support and transliteration |
| `pragmarx/google2fa` | ^8.0 | Two-factor authentication (2FA) for admin users (added in v2.4.0) |

**Sources:** [composer.json:48](), [composer.json:49](), [composer.json:31](), [composer.json:29](), [composer.json:42](), [CHANGELOG.md:36-37](), [CHANGELOG.md:22-23]()

### HTTP Client

`guzzlehttp/guzzle ^7.0.1` provides the HTTP client used for external API calls to payment gateways, shipping providers, and webhook notifications. It's a dependency of many packages but also used directly in [packages/Webkul/Paypal]() and other integration modules.

**Sources:** [composer.json:27]()

---

## Development Dependencies

### Testing Framework

```mermaid
graph TB
    subgraph "Test Execution"
        PEST["pestphp/pest<br/>^3.0<br/>Testing Framework"]
        PESTLARAVEL["pestphp/pest-plugin-laravel<br/>^3.0<br/>Laravel Integration"]
        PHPUNIT["phpunit/phpunit<br/>^11.0<br/>Underlying Runner"]
    end
    
    subgraph "Test Support"
        MOCKERY["mockery/mockery<br/>^1.6<br/>Mocking Framework"]
        FAKER["fakerphp/faker<br/>^1.23<br/>Fake Data Generation"]
        DATAFAKER["bagisto/laravel-datafaker<br/>2.3.*<br/>E-commerce Data"]
    end
    
    subgraph "Development Tools"
        PINT["laravel/pint<br/>^1.19<br/>Code Formatter"]
        DEBUGBAR["barryvdh/laravel-debugbar<br/>^3.8<br/>Debug Toolbar"]
        COLLISION["nunomaduro/collision<br/>^8.0<br/>Error Handler"]
    end
    
    PEST --> PESTLARAVEL
    PEST --> PHPUNIT
    PEST --> MOCKERY
    PEST --> FAKER
    FAKER --> DATAFAKER
```

**Sources:** [composer.json:51-59]()

### Key Development Packages

**PestPHP** (`pestphp/pest ^3.0`) provides an elegant testing API built on PHPUnit, used throughout Bagisto's test suite in [packages/Webkul/*/tests]() directories. The `pestphp/pest-plugin-laravel` adds Laravel-specific assertions and helpers. Pest and Playwright test cases were added in v2.4.0.

**Laravel Pint** (`laravel/pint ^1.19`) is an opinionated code formatter built on PHP-CS-Fixer, ensuring consistent code style across all 30+ Webkul packages. Configuration is minimal as it follows Laravel conventions by default.

**Laravel Debugbar** (`barryvdh/laravel-debugbar ^3.8`) injects a debugging toolbar into responses showing queries, views, routes, and performance metrics. It's only loaded when `APP_DEBUG=true` and registered through Webkul's custom DebugBar package wrapper.

**Bagisto Datafaker** (`bagisto/laravel-datafaker 2.3.*`) extends Faker with e-commerce-specific data generators for products, customers, orders, and categories, used extensively in database seeders.

**Sources:** [composer.json:51-59](), [CHANGELOG.md:40]()

---

## Internal Package Management

### Package Organization

Bagisto's modular architecture organizes functionality into 30+ packages under the `Webkul` namespace. These are **not** external Composer packages but internal modules managed through PSR-4 autoloading with local path repositories.

```mermaid
graph TB
    subgraph "PSR-4 Autoloading"
        ADMIN["Webkul\Admin"]
        ATTRIBUTE["Webkul\Attribute"]
        BOOKING["Webkul\BookingProduct"]
        CARTRULE["Webkul\CartRule"]
        CATALOGRULE["Webkul\CatalogRule"]
        CATEGORY["Webkul\Category"]
        CHECKOUT["Webkul\Checkout"]
        CMS["Webkul\CMS"]
        CORE["Webkul\Core"]
        CUSTOMER["Webkul\Customer"]
        DATAGRID["Webkul\DataGrid"]
        DATATRANSFER["Webkul\DataTransfer"]
        DEBUGBAR["Webkul\DebugBar"]
        FPC["Webkul\FPC"]
        GDPR["Webkul\GDPR"]
        IMAGECACHE["Webkul\ImageCache"]
        INSTALLER["Webkul\Installer"]
        INVENTORY["Webkul\Inventory"]
        MAGICAI["Webkul\MagicAI"]
        MARKETING["Webkul\Marketing"]
        NOTIFICATION["Webkul\Notification"]
        PAYU["Webkul\PayU"]
        PAYMENT["Webkul\Payment"]
        PAYPAL["Webkul\Paypal"]
        PRODUCT["Webkul\Product"]
        RMA["Webkul\RMA"]
        RAZORPAY["Webkul\Razorpay"]
        RULE["Webkul\Rule"]
        SALES["Webkul\Sales"]
        SHIPPING["Webkul\Shipping"]
        SHOP["Webkul\Shop"]
        SITEMAP["Webkul\Sitemap"]
        SOCIALLOGIN["Webkul\SocialLogin"]
        SOCIALSHARE["Webkul\SocialShare"]
STRIPE["Webkul\Stripe"]
        TAX["Webkul\Tax"]
        THEME["Webkul\Theme"]
        USER["Webkul\User"]
    end
```

**Sources:** [composer.json:62-107]()

### Repository Configuration

The internal packages are configured as local path repositories with symlink support:

```json
"repositories": [{
    "type": "path",
    "url": "packages/*/*",
    "options": {
        "symlink": true
    }
}]
```

This configuration tells Composer to treat directories matching `packages/*/*` as local packages. During `composer install`, Composer creates symlinks from `vendor/webkul/*` to the actual package directories in `packages/Webkul/*`, enabling seamless development with immediate code changes reflected without reinstallation.

**Sources:** [composer.json:143-149]()

### Package Service Providers

Each internal package contains a service provider that registers routes, views, translations, and configurations. These are auto-discovered through Laravel's package discovery mechanism via Konekt Concord.

**Sources:** [composer.json:143-149]()

---

## Composer Configuration

### Optimization Settings

```mermaid
graph LR
    subgraph "Build Optimization"
        AUTOLOAD["optimize-autoloader: true"]
        INSTALL["preferred-install: dist"]
        SORT["sort-packages: true"]
    end
    
    subgraph "Plugin Management"
        PEST["pestphp/pest-plugin: true"]
        HTTP["php-http/discovery: true"]
    end
    
    AUTOLOAD --> CLASSMAP["Optimized Class Map"]
    INSTALL --> DIST["Archive Downloads<br/>No Git Overhead"]
```

**Sources:** [composer.json:150-157]()

The following optimizations are configured:

- **`optimize-autoloader: true`** - Generates class maps for PSR-4 directories, converting runtime glob scans into direct file lookups for faster autoloading
- **`preferred-install: dist`** - Downloads pre-packaged archives instead of cloning Git repositories, reducing disk usage and installation time
- **`sort-packages: true`** - Maintains alphabetical package order in composer.json for easier version control diffs

**Sources:** [composer.json:150-157]()

### Package Discovery Exclusions

Certain packages are excluded from Laravel's automatic package discovery to prevent conflicts or premature initialization:

```json
"dont-discover": [
    "intervention/image",
    "laravel/socialite"
]
```

The `shetabit/visitor` package was removed in v2.4.0, so it is no longer listed here. These packages are manually registered in Bagisto's custom service providers where initialization order and configuration can be controlled precisely.

**Sources:** [composer.json:135-139](), [CHANGELOG.md:46]()

---

## Version Constraints and Compatibility

### Semantic Versioning Strategy

Bagisto uses different version constraint strategies depending on the dependency type:

| Constraint | Meaning | Usage |
|------------|---------|-------|
| `^12.0` | `>=12.0.0 <13.0.0` | Major framework versions (Laravel) |
| `^2.4|^3.0` | `>=2.4.0 <3.0.0 OR >=3.0.0 <4.0.0` | Multiple major versions supported |
| `^3.1.46` | `>=3.1.46 <4.0.0` | Minimum minor version required |
| `2.3.*` | `>=2.3.0 <2.4.0` | Specific major/minor, any patch |
| `^2.0` | `>=2.0.0 <3.0.0` | Stable APIs with minor flexibility |

**Sources:** [composer.json:10-51]()

### Laravel Compatibility

Bagisto v2.4.0 upgraded the core framework to Laravel 12. This involved significant changes to date/time handling and PDF response headers.

- **Carbon Type Strictness**: Carbon methods now require integer or float parameters for functions like `addDays()` and `subDays()`. Timezone parameters no longer accept `null` values, requiring a fallback like `config('app.timezone')`. [UPGRADE.md:38-61]()
- **Date Function Modernization**: Legacy PHP date functions (`strtotime()`, `date()`, `date_default_timezone_set()`) should be migrated to Carbon equivalents for better compatibility. [UPGRADE.md:63-79]()
- **PDF Response Headers**: The `Content-Disposition` header format for PDF responses has been updated. [UPGRADE.md:81-88]()

**Sources:** [composer.json:32](), [CHANGELOG.md:15-21](), [UPGRADE.md:32-88]()

---

## Composer Scripts and Automation

### Post-Installation Hooks

Composer scripts automate common tasks after installation:

```json
"scripts": {
    "post-autoload-dump": [
        "Illuminate\\Foundation\\ComposerScripts::postAutoloadDump",
        "@php artisan package:discover --ansi"
    ],
    "post-create-project-cmd": [
        "@php -r \"file_exists('.env') || copy('.env.example', '.env');\"",
        "@php artisan key:generate --ansi"
    ]
}
```

**Sources:** [composer.json:125-134]()

#### Script Execution Flow

```mermaid
graph TB
    INSTALL["composer install"]
    DUMP["post-autoload-dump"]
    FOUNDATION["ComposerScripts::postAutoloadDump"]
    DISCOVER["artisan package:discover"]
    
    CREATE["composer create-project"]
    POSTCREATE["post-create-project-cmd"]
    COPYENV["Copy .env.example to .env"]
    KEYGEN["artisan key:generate"]
    
    INSTALL --> DUMP
    DUMP --> FOUNDATION
    FOUNDATION --> DISCOVER
    
    CREATE --> POSTCREATE
    POSTCREATE --> COPYENV
    COPYENV --> KEYGEN
```

**Sources:** [composer.json:125-134]()

The `post-autoload-dump` script runs after Composer regenerates autoload files, triggering Laravel's package discovery to find all service providers. The `post-create-project-cmd` script initializes a new installation by copying environment configuration and generating a unique application encryption key.

**Sources:** [composer.json:125-134]()

---

## Dependency Resolution and Lock File

### Composer Lock File Purpose

The [composer.lock:1-8]() file pins exact versions of all dependencies and their transitive dependencies, ensuring identical installations across development, staging, and production environments. It contains:

- Exact version numbers (e.g., `v11.15.1` not `^11.0.0`)
- Git commit hashes for VCS repositories
- SHA checksums for archive integrity verification
- Complete dependency trees including dev dependencies

When `composer install` runs, it reads `composer.lock` and installs those exact versions. When `composer update` runs, it resolves new versions within the constraints of `composer.json` and updates `composer.lock`.

**Sources:** [composer.lock:1-8]()

### Stability Preferences

```json
"minimum-stability": "stable",
"prefer-stable": true
```

These settings ensure Composer prefers stable releases over pre-release versions (alpha, beta, RC). The only exception is `bagisto/laravel-datafaker: 2.3.*`, which explicitly requires a specific development branch.

**Sources:** [composer.json:158-160]()

---

## Environment-Specific Dependencies

### Production vs Development Split

```mermaid
graph TB
    subgraph "Production Dependencies"
        PROD["require<br/>40+ packages"]
        FRAMEWORK["Laravel Framework"]
        BUSINESS["Business Logic"]
        INTEGRATIONS["Third-party APIs"]
    end
    
    subgraph "Development Dependencies"
        DEV["require-dev<br/>9 packages"]
        TESTING["Testing Tools"]
        DEBUGGING["Debug Toolbar"]
        FORMATTING["Code Quality"]
    end
    
    PROD --> FRAMEWORK
    PROD --> BUSINESS
    PROD --> INTEGRATIONS
    
    DEV --> TESTING
    DEV --> DEBUGGING
    DEV --> FORMATTING
```

**Sources:** [composer.json:10-59]()

Production deployments should use `composer install --no-dev` to exclude development dependencies, reducing vendor directory size and removing debugging tools that could expose sensitive information.

**Sources:** [composer.json:50-59]()

---

## Base Repository Pattern Dependency

### Prettus Repository Integration

```mermaid
graph TB
    PRETTUS["prettus/l5-repository<br/>^2.6"]
    BASE["Webkul\Core\Eloquent\Repository"]
    CACHEABLE["CacheableRepository Trait"]
    
    PRODREPO["ProductRepository"]
    CATREPO["CategoryRepository"]
    ORDERREPO["OrderRepository"]
    CUSTOMREPO["CustomerRepository"]
    
    PRETTUS --> BASE
    PRETTUS --> CACHEABLE
    BASE --> PRODREPO
    BASE --> CATREPO
    BASE --> ORDERREPO
    BASE --> CUSTOMREPO
```

**Sources:** [composer.json:44](), [packages/Webkul/Core/src/Eloquent/Repository.php:1-223]()

The `prettus/l5-repository ^2.6` package provides the foundation for Bagisto's repository pattern implementation. The `Webkul\Core\Eloquent\Repository` class in [packages/Webkul/Core/src/Eloquent/Repository.php:9]() extends `Prettus\Repository\Eloquent\BaseRepository` and implements `Prettus\Repository\Contracts\CacheableInterface`, adding Bagisto-specific caching logic.

All repository classes throughout Bagisto extend this base repository, inheriting methods like `findByField()`, `findWhere()`, `count()`, and automatic cache management. For detailed information on the repository pattern implementation, see [Repository Pattern](#2.3).

**Sources:** [composer.json:44](), [packages/Webkul/Core/src/Eloquent/Repository.php:1-223]()

---

# Page: Caching Strategy

# Caching Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [config/app.php](config/app.php)
- [config/cache.php](config/cache.php)
- [config/database.php](config/database.php)
- [config/repository.php](config/repository.php)
- [config/services.php](config/services.php)
- [config/session.php](config/session.php)
- [config/translatable.php](config/translatable.php)
- [database/migrations/2026_02_03_151924_create_sessions_table.php](database/migrations/2026_02_03_151924_create_sessions_table.php)
- [packages/Webkul/Admin/src/Helpers/Reporting/AbstractReporting.php](packages/Webkul/Admin/src/Helpers/Reporting/AbstractReporting.php)
- [packages/Webkul/Admin/src/Providers/AdminServiceProvider.php](packages/Webkul/Admin/src/Providers/AdminServiceProvider.php)
- [packages/Webkul/Admin/tests/Feature/Settings/DataTransferTest.php](packages/Webkul/Admin/tests/Feature/Settings/DataTransferTest.php)
- [packages/Webkul/Core/src/Console/Commands/ExchangeRateUpdate.php](packages/Webkul/Core/src/Console/Commands/ExchangeRateUpdate.php)
- [packages/Webkul/Core/src/CoreConvention.php](packages/Webkul/Core/src/CoreConvention.php)
- [packages/Webkul/Core/src/ElasticSearch.php](packages/Webkul/Core/src/ElasticSearch.php)
- [packages/Webkul/Core/src/Helpers/Exchange/ExchangeRate.php](packages/Webkul/Core/src/Helpers/Exchange/ExchangeRate.php)
- [packages/Webkul/Core/src/Helpers/Exchange/ExchangeRates.php](packages/Webkul/Core/src/Helpers/Exchange/ExchangeRates.php)
- [packages/Webkul/Core/src/Helpers/Exchange/FixerExchange.php](packages/Webkul/Core/src/Helpers/Exchange/FixerExchange.php)
- [packages/Webkul/Core/src/Providers/CoreServiceProvider.php](packages/Webkul/Core/src/Providers/CoreServiceProvider.php)
- [packages/Webkul/Core/src/Providers/EventServiceProvider.php](packages/Webkul/Core/src/Providers/EventServiceProvider.php)
- [packages/Webkul/Core/src/Traits/PDFHandler.php](packages/Webkul/Core/src/Traits/PDFHandler.php)
- [packages/Webkul/Customer/src/Repositories/CustomerRepository.php](packages/Webkul/Customer/src/Repositories/CustomerRepository.php)
- [packages/Webkul/DataTransfer/src/Helpers/Importers/Customer/Importer.php](packages/Webkul/DataTransfer/src/Helpers/Importers/Customer/Importer.php)
- [packages/Webkul/DataTransfer/src/Helpers/Sources/AbstractSource.php](packages/Webkul/DataTransfer/src/Helpers/Sources/AbstractSource.php)
- [packages/Webkul/DataTransfer/src/Helpers/Sources/CSV.php](packages/Webkul/DataTransfer/src/Helpers/Sources/CSV.php)
- [packages/Webkul/DataTransfer/src/Helpers/Sources/XLS.php](packages/Webkul/DataTransfer/src/Helpers/Sources/XLS.php)
- [packages/Webkul/DataTransfer/src/Helpers/Sources/XLSX.php](packages/Webkul/DataTransfer/src/Helpers/Sources/XLSX.php)
- [packages/Webkul/DataTransfer/src/Helpers/Sources/XML.php](packages/Webkul/DataTransfer/src/Helpers/Sources/XML.php)
- [packages/Webkul/Installer/src/Helpers/ServerRequirements.php](packages/Webkul/Installer/src/Helpers/ServerRequirements.php)
- [packages/Webkul/Product/src/ProductImage.php](packages/Webkul/Product/src/ProductImage.php)
- [packages/Webkul/Shop/src/Mail/Order/InvoicedNotification.php](packages/Webkul/Shop/src/Mail/Order/InvoicedNotification.php)

</details>



## Purpose and Scope

This document details Bagisto's sophisticated multi-layer caching strategy, showcasing how various caching mechanisms at different layers optimize performance and scalability. Covered layers include:

- Response cache (Full Page Cache using the spatie/laravel-responsecache package)
- Repository-level caching using the CacheableRepository trait from prettus/l5-repository
- Image cache for optimized image processing
- Data denormalization via product flat tables and indices

Additionally, this page explains cache store configurations (file, Redis, Memcached, database), the use of Redis multi-database strategy, session caching, cache warming and invalidation patterns, and considerations for production environments.

For related topics, see [Database and Models](#10.3) for flat table structure, and [Product Display and Interaction](#8.2) for image handling details.

---

## Overview: Multi-Layer Caching Architecture

Bagisto’s caching infrastructure is organized into multiple layers working together to reduce load and latency:

```mermaid
graph TB
    REQUEST["HTTP Request"]
    
    subgraph "Layer 1: Response Cache"
        FPC["Full Page Cache<br/>(spatie/laravel-responsecache)"]
        FPCSTORE["Cache Store<br/>file/redis/memcached"]
    end
    
    subgraph "Layer 2: Repository Cache"
        REPO["Repository Methods<br/>(CacheableRepository trait)"]
        REPOSTORE["Repository Cache Store"]
    end
    
    subgraph "Layer 3: Image Cache"
        IMGCACHE["Image Cache<br/>(bagisto/image-cache fork)"]
        IMGSTORE["Cached Image Files"]
    end
    
    subgraph "Layer 4: Data Denormalization"
        PRODUCTFLAT["product_flat table<br/>(channel & locale specific)"]
        INDICES["Price & Inventory Indices"]
    end
    
    subgraph "Storage Backends"
        FILE["File System<br/>storage/framework/cache"]
        REDIS["Redis<br/>Multiple DBs"]
        MEMCACHED["Memcached"]
        DB["Database<br/>cache table"]
    end
    
    REQUEST --> FPC
    FPC --> FPCSTORE
    FPC --> REPO
    REPO --> REPOSTORE
    REPO --> IMGCACHE
    IMGCACHE --> IMGSTORE
    REPO --> PRODUCTFLAT
    REPO --> INDICES
    
    FPCSTORE -.-> FILE
    FPCSTORE -.-> REDIS
    FPCSTORE -.-> MEMCACHED
    REPOSTORE -.-> FILE
    REPOSTORE -.-> REDIS
    IMGSTORE -.-> FILE
    FPCSTORE -.-> DB
```

**Sources:** [CHANGELOG.md:54](), [composer.json:21,46](), [.env.example:44,54](), [config/cache.php:1-108]()

---

## Layer 1: Response Cache (Full Page Cache)

### Configuration and Enablement

Bagisto enables Full Page Cache (FPC) by default (since v2.3.2) using the `spatie/laravel-responsecache` package. This caches entire HTTP responses keyed by request attributes, providing a fast path for repeat requests.

**Relevant environment variables:**

```
RESPONSE_CACHE_ENABLED=true
CACHE_STORE=file
CACHE_PREFIX=bagisto_cache_
```

When enabled, the middleware intercepts HTTP requests and serves cached HTML if a valid cache entry exists, avoiding application execution.

**Sources:** [.env.example:44,54](), [CHANGELOG.md:175](), [composer.json:46]()

### Response Cache Flow

```mermaid
sequenceDiagram
    participant Browser
    participant Middleware
    participant ResponseCache
    participant CacheStore
    participant Application
    
    Browser->>Middleware: GET /products/laptop
    Middleware->>ResponseCache: Check cache key
    ResponseCache->>CacheStore: Retrieve cached response
    
    alt Cache Hit
        CacheStore-->>ResponseCache: Return cached HTML
        ResponseCache-->>Browser: Send cached content
    else Cache Miss
        ResponseCache->>Application: Execute application stack
        Application-->>ResponseCache: Generate fresh HTTP response
        ResponseCache->>CacheStore: Store response in cache
        ResponseCache-->>Browser: Send fresh content
    end
```

**Sources:** [CHANGELOG.md:11,82,172](), [composer.json:46]()

### Known FPC Issues and Resolutions

Several challenges with caching dynamic content were addressed:

| Issue | Description | Fixed In |
|-------|-------------|----------|
| Wishlist Icon Not Updating | Wishlist icon failed to update dynamically on product pages with FPC enabled | v2.3.9 (#11014) |
| Missing Flash Messages | Flash notification messages did not appear | v2.3.7 (#10840) |
| Store Search Broken | Store-wide search broke when FPC was active | v2.3.3 (#10784) |

These fixes highlight the importance of selective caching and invalidation strategies for dynamic data.

**Sources:** [CHANGELOG.md:11,82,172]()

---

## Layer 2: Repository Cache

### CacheableRepository Trait Integration

Bagisto’s base repository class (`Webkul\Core\Eloquent\Repository`) uses the `CacheableRepository` trait from the `prettus/l5-repository` package, enabling automatic caching of query results for read operations.

**Class and Trait Relationship:**

```mermaid
classDiagram
    class BaseRepository {
        <<prettus/l5-repository>>
    }
    
    class CacheableRepository {
        <<trait>>
        +allowedCache(method)
        +getCacheKey(method, args)
        +cacheResults(method, args)
    }
    
    class Repository {
        <<Webkul Core>>
        #cacheOnly array
        #cacheExcept array
        #cleanEnabled bool
        +allowedClean() bool
        +allowedCache(method) bool
        +resetModel()
        +findOneByField(field, value)
    }
    
    class ChannelRepository {
        +all()
        +findWhereIn(field, values)
    }
    
    class ProductRepository {
        +find(id)
        +findByField(field, value)
    }
    
    BaseRepository <|-- Repository
    Repository ..|> CacheableRepository
    Repository <|-- ChannelRepository
    Repository <|-- ProductRepository
```

**Sources:** [packages/Webkul/Core/src/Eloquent/Repository.php:1-223]()

### Cache Control Configuration

Cache activation for repository methods is controlled at global, per-class, and per-method levels:

- Global cache enablement via `config/repository.php`.
- Repository class properties `$cacheOnly` and `$cacheExcept` define method-specific allowed or excluded caching.
- Per-method decisions are made at runtime inside `allowedCache()`.

**Cache Decision Flow:**

```mermaid
flowchart TD
    START["Repository Method Called"]
    ENABLED{"Cache Enabled Globally?"}
    CLASSCFG{"Cache Config on Class?"}
    HASCACHEONLY{"Has cacheOnly Array?"}
    HASCACHEEXCEPT{"Has cacheExcept Array?"}
    INONLY{"Method in cacheOnly?"}
    INEXCEPT{"Method in cacheExcept?"}
    
    CACHE["Cache Result"]
    NOCACHE["Do Not Cache"]
    
    START --> ENABLED
    ENABLED -->|No| NOCACHE
    ENABLED -->|Yes| CLASSCFG
    CLASSCFG -->|Yes| HASCACHEONLY
    CLASSCFG -->|No| HASCACHEONLY
    HASCACHEONLY -->|Yes| INONLY
    HASCACHEONLY -->|No| HASCACHEEXCEPT
    HASCACHEEXCEPT -->|Yes| INEXCEPT
    HASCACHEEXCEPT -->|No| CACHE
    INONLY -->|Yes| CACHE
    INONLY -->|No| NOCACHE
    INEXCEPT -->|Yes| NOCACHE
    INEXCEPT -->|No| CACHE
```

**Sources:** [packages/Webkul/Core/src/Eloquent/Repository.php:39-80]()

### Cache Key Generation and Storage

`allowedCache()` method decides if a repository method call should be cached based on configuration and trait logic:

```php
// packages/Webkul/Core/src/Eloquent/Repository.php lines 53-80
protected function allowedCache($method)
{
    $class = get_class($this);
    
    $cacheEnabled = config("repository.cache.repositories.{$class}.enabled", config('repository.cache.enabled', true));
    
    if (! $cacheEnabled) {
        return false;
    }
    
    $cacheOnly = $this->cacheOnly ?? config("repository.cache.repositories.{$class}.allowed.only", config('repository.cache.allowed.only', null));
    
    $cacheExcept = $this->cacheExcept ?? config("repository.cache.repositories.{$class}.allowed.except", config('repository.cache.allowed.except', null));
    
    if (is_array($cacheOnly)) {
        return in_array($method, $cacheOnly);
    }
    
    if (is_array($cacheExcept)) {
        return ! in_array($method, $cacheExcept);
    }
    
    return is_null($cacheOnly) && is_null($cacheExcept);
}
```

Cached results are stored in the configured cache store using keys derived from method names and parameters.

**Sources:** [packages/Webkul/Core/src/Eloquent/Repository.php:53-80]()

### Cache Cleanup on Writes

The `allowedClean()` method indicates whether cache clean-up occurs on model create/update/delete operations to maintain consistency:

```php
// packages/Webkul/Core/src/Eloquent/Repository.php lines 39-46
public function allowedClean()
{
    return $this->cleanEnabled ?? config('repository.cache.clean.enabled', true);
}
```

When enabled (default), repository caches are flushed automatically on data changes.

**Sources:** [packages/Webkul/Core/src/Eloquent/Repository.php:39-46]()

---

## Layer 3: Image Cache

### Image Cache Package

Bagisto utilizes a custom fork of Intervention Image Cache (`bagisto/image-cache`) to cache transformed product images. This pre-processing reduces server overhead and improves image delivery times.

```mermaid
sequenceDiagram
    participant Browser
    participant ImageController
    participant ImageCache
    participant InterventionImage
    participant Storage
    
    Browser->>ImageController: Request image /cache/small/image.jpg
    ImageController->>ImageCache: make(path, filter)
    ImageCache->>ImageCache: Generate cache key from path+filter
    
    alt Cache Hit
        ImageCache->>Storage: Read cached image binary
        Storage-->>ImageCache: Return cached image
        ImageCache-->>Browser: Serve cached image
    else Cache Miss
        ImageCache->>InterventionImage: Apply transformations
        InterventionImage-->>ImageCache: Processed image data
        ImageCache->>Storage: Store cached image file
        ImageCache-->>Browser: Serve processed image
    end
```

The package creates multiple cached image variants (small, medium, large, original) stored on the file system for efficient serving.

**Sources:** [composer.json:21](), [composer.lock:103-158]()

---

## Layer 4: Data Denormalization Strategy

### Product Flat Table

To optimize product query performance, Bagisto denormalizes product data in the `product_flat` table, creating channel- and locale-specific flattened views.

```mermaid
erDiagram
    PRODUCTS ||--o{ PRODUCT_FLAT : "has many flattened copies"
    CHANNELS ||--o{ PRODUCT_FLAT : "context of products"
    LOCALES ||--o{ PRODUCT_FLAT : "locale of products"
    
    PRODUCTS {
        int id PK
        string type
        int attribute_family_id
        string sku
        int parent_id
    }
    
    PRODUCT_FLAT {
        int id PK
        int product_id FK
        string sku
        string name
        text description
        decimal price
        string channel_code
        string locale_code
        int parent_id
    }
    
    CHANNELS {
        int id PK
        string code
        string hostname
    }
    
    LOCALES {
        int id PK
        string code
        string name
    }
```

This design offloads expensive EAV joins from runtime queries, enhancing frontend responsiveness.

**Sources:** [packages/Webkul/Product/src/Models/ProductFlat.php:1-78](), [packages/Webkul/Product/src/Models/Product.php:58-61]()

### Price and Inventory Indices

Separate pre-calculated tables store price and inventory indices:

| Table | Purpose | Key Fields |
|-------|---------|------------|
| product_price_indices | Store effective prices per product, channel, customer group | `product_id`, `channel_id`, `customer_group_id`, `price`, `min_price` |
| product_inventory_indices | Store aggregated inventory quantities per product and channel | `product_id`, `channel_id`, `qty` |

Listeners and job queues update these indices on product or inventory changes.

**Sources:** [packages/Webkul/Product/src/Models/Product.php:113-125]()

---

## Cache Store Configuration

### Available Cache Stores in Laravel

Bagisto supports multiple cache backends configured in `config/cache.php`:

```mermaid
graph LR
    APP["Bagisto App"]
    
    subgraph "Cache Store Options"
        FILE["File Store<br/>storage/framework/cache"]
        REDIS["Redis Store<br/>Separate DBs for session/cache"]
        MEMCACHED["Memcached Store<br/>Distributed memory"]
        DATABASE["Database Store<br/>cache table"]
        ARRAY["Array Store<br/>Testing only"]
    end
    
    APP --> FILE
    APP --> REDIS
    APP --> MEMCACHED
    APP --> DATABASE
    APP --> ARRAY
```

**Sources:** [config/cache.php:34-93]()

### File Store Configuration

Used typically for local development:

```php
// config/cache.php lines 49-53
'file' => [
    'driver' => 'file',
    'path'   => storage_path('framework/cache/data'),
    'lock_path' => storage_path('framework/cache/data'),
],
```

File cache stores cache entries in hashed files allowing persistence but is less suited to multi-server setups.

**Sources:** [config/cache.php:49-53]()

### Redis Store Configuration

Recommended for production due to in-memory speed and persistence:

```php
// config/cache.php lines 74-78
'redis' => [
    'driver' => 'redis',
    'connection' => env('REDIS_CACHE_CONNECTION', 'cache'),
    'lock_connection' => env('REDIS_CACHE_LOCK_CONNECTION', 'default'),
],
```

Redis connection details are typically loaded from `config/database.php` under the `redis` connections.

**Sources:** [config/cache.php:74-78](), [config/database.php:162-169]()

### Memcached Store

For distributed caching:

```php
// config/cache.php lines 55-72
'memcached' => [
    'driver' => 'memcached',
    'persistent_id' => env('MEMCACHED_PERSISTENT_ID'),
    'sasl' => [
        env('MEMCACHED_USERNAME'),
        env('MEMCACHED_PASSWORD'),
    ],
    'servers' => [
        [
            'host' => env('MEMCACHED_HOST', '127.0.0.1'),
            'port' => env('MEMCACHED_PORT', 11211),
            'weight' => 100,
        ],
    ],
],
```

Supports multiple servers for redundancy and load balancing.

**Sources:** [config/cache.php:55-72]()

### Database Cache Store

Stores cache in the database table `cache` (configurable):

```php
// config/cache.php lines 41-47
'database' => [
    'driver' => 'database',
    'connection' => env('DB_CACHE_CONNECTION'),
    'table' => env('DB_CACHE_TABLE', 'cache'),
    'lock_connection' => env('DB_CACHE_LOCK_CONNECTION'),
    'lock_table' => env('DB_CACHE_LOCK_TABLE'),
],
```

Usually used when other options (Redis or Memcached) are not available.

**Sources:** [config/cache.php:41-47]()

---

## Redis Multi-Database Strategy

### Redis Databases Usage

Bagisto uses multiple Redis logical databases to separate caching concerns:

```mermaid
graph TB
    REDIS["Redis Server<br/>127.0.0.1:6379"]
    
    subgraph "DB 0 - Default"
        Q["Queue Jobs"]
        BC["Broadcast Messages"]
    end
    
    subgraph "DB 1 - Cache"
        CACHE["Application Cache<br/>Repository & Response Cache"]
        IMG["Image Cache Metadata"]
    end
    
    subgraph "DB 2 - Session"
        SESSION["Session Data"]
        CART["Cart & User State"]
    end
    
    REDIS --> Q
    REDIS --> BC
    REDIS --> CACHE
    REDIS --> IMG
    REDIS --> SESSION
    REDIS --> CART
```

This separation improves TTL management and prevents key collisions.

### Redis Connection Configurations

```php
// config/database.php lines 148-169
'redis' => [

    'options' => [
        'cluster' => env('REDIS_CLUSTER', 'redis'),
        'prefix' => env('REDIS_PREFIX', Str::slug(env('APP_NAME', 'laravel'), '_').'_database_'),
    ],

    'default' => [
        'url' => env('REDIS_URL'),
        'host' => env('REDIS_HOST', '127.0.0.1'),
        'password' => env('REDIS_PASSWORD'),
        'port' => env('REDIS_PORT', '6379'),
        'database' => env('REDIS_DB', '0'),
    ],

    'cache' => [
        'url' => env('REDIS_URL'),
        'host' => env('REDIS_HOST', '127.0.0.1'),
        'password' => env('REDIS_PASSWORD'),
        'port' => env('REDIS_PORT', '6379'),
        'database' => env('REDIS_CACHE_DB', '1'),
    ],

    'session' => [
        'url' => env('REDIS_URL'),
        'host' => env('REDIS_HOST', '127.0.0.1'),
        'password' => env('REDIS_PASSWORD'),
        'port' => env('REDIS_PORT', 6379),
        'database' => env('REDIS_SESSION_DATABASE', '2'),
    ],
];
```

### Redis Key Prefixing

To support multi-installations on the same Redis server, keys are prefixed by default as `{app_name}_database_*`.

Example keys:

- `bagisto_database_cache:product:123`
- `bagisto_database_session:abc123`

**Sources:** [config/database.php:148-169]()

---

## Session Storage Caching

### Session Drivers Supported

Configurable in `config/session.php`:

```php
'driver' => env('SESSION_DRIVER', 'database'),
```

Supported drivers include:

- `file`: Store in filesystem (`storage/framework/sessions`)
- `cookie`: Client-side cookie storage (encrypted)
- `database`: Store in database table `sessions`
- `redis`: Store in Redis DB 2
- `memcached`: Store in Memcached
- `array`: In-memory array (testing only)

### Redis Session Configuration

Redis session storage is often used in production for speed and scaling:

```php
// config/database.php lines 171-178
'session' => [
    'url' => env('REDIS_URL'),
    'host' => env('REDIS_HOST', '127.0.0.1'),
    'username' => env('REDIS_USERNAME'),
    'password' => env('REDIS_PASSWORD', null),
    'port' => env('REDIS_PORT', 6379),
    'database' => env('REDIS_SESSION_DATABASE', '2'),
],
```

This stores session data including cart contents, CSRF tokens, and authentication state.

**Sources:** [config/session.php:1-217](), [config/database.php:171-178]()

---

## Cache Configuration in Core Facade

### Accessing Cached Configuration

The `Core` facade provides a helper to access system configuration data, which is often cached behind the scenes:

```php
// packages/Webkul/Core/src/Core.php lines 660-663
public function getConfigData(string $field, ?string $currentChannelCode = null, ?string $currentLocaleCode = null): mixed
{
    return system_config()->getConfigData($field, $currentChannelCode, $currentLocaleCode);
}
```

Fetching system configuration utilizes cache layers to avoid repeated database lookups.

### Singleton Instance Caching

The facade caches singleton instances of classes to reduce repeated instantiations:

```php
// packages/Webkul/Core/src/Core.php lines 833-840
public function getSingletonInstance($className)
{
    if (array_key_exists($className, $this->singletonInstances)) {
        return $this->singletonInstances[$className];
    }
    
    return $this->singletonInstances[$className] = app($className);
}
```

This delivers in-memory caching during the current request lifecycle.

**Sources:** [packages/Webkul/Core/src/Core.php:660-663,833-840]()

---

## Cache Warming and Invalidation

### Manual Cache Clearing

Laravel artisan commands are used for clearing caches as needed:

```bash
# Clear all caches
php artisan cache:clear

# Clear specific cache store
php artisan cache:clear --store=redis

# Clear response cache
php artisan responsecache:clear

# Clear config cache
php artisan config:clear

# Clear compiled view cache
php artisan view:clear
```

### Automatic Cache Invalidation

- **Repository Cache**: On model creation, update, or delete, caches flush if `cleanEnabled` is true (default).
- **Response Cache**: Managed by Spatie’s response cache package, using cache tags or complete flushes.

This setup balances performance with data consistency.

**Sources:** [packages/Webkul/Core/src/Eloquent/Repository.php:39-46]()

---

## Performance Considerations

### Cache Key Collision Avoidance

Cache keys are prefixed per app to avoid collisions:

```php
// config/cache.php line 106
'prefix' => env('CACHE_PREFIX', Str::slug(env('APP_NAME', 'laravel'), '_').'_cache_'),
```

Default key prefix is `bagisto_cache_`.

### TTL Strategy

- Repository cache TTL uses `prettus/l5-repository` defaults (typically 60 minutes).
- Response cache TTL is managed via middleware configurations.
- Image cache uses filesystem persistence without explicit TTL.

### Memory Usage and Scalability

| Cache Store  | Memory Usage | Scalability           | Persistence       |
|--------------|--------------|-----------------------|-------------------|
| File         | Low (disk I/O) | Single server         | Persistent via FS |
| Redis        | Medium-High   | Multi-server          | Configurable      |
| Memcached    | Medium-High   | Multi-server          | Non-persistent    |
| Database     | Low (disk I/O) | Multi-server          | Persistent DB     |

Redis or Memcached are preferred for production environments handling multiple app instances.

**Sources:** [config/cache.php:1-108]()

---

## Octane Compatibility

Laravel Octane, used for persistent application processes, requires careful cache management. Bagisto has introduced Octane support improvements since v2.3.8.

```php
// config/cache.php lines 89-91
'octane' => [
    'driver' => 'octane',
],
```

When using Octane, cache state persists in memory per worker, necessitating explicit cache invalidations and state resets.

**Sources:** [CHANGELOG.md:29](), [config/cache.php:89-91]()

---

## Summary: Caching Architecture Overview

Bagisto's caching strategy effectively combines:

- **Response Cache (Layer 1):** Fast full page caching via the spatie/laravel-responsecache package.
- **Repository Cache (Layer 2):** Transparent caching of repository queries using `CacheableRepository`.
- **Image Cache (Layer 3):** Cached image variations served from filesystem, reducing image processing overhead.
- **Data Denormalization (Layer 4):** Flattened product tables and price/inventory indices for fast access.

Multiple cache backends—file, Redis, Memcached, database—provide deployment flexibility, with a Redis multi-database design ensuring isolated cache pools for sessions, application cache, and queues.

This modular, configurable approach improves response times, reduces load, and supports scalable production environments.

**Sources:** [composer.json:21,42,46](), [packages/Webkul/Core/src/Eloquent/Repository.php:1-223](), [config/cache.php:1-108](), [packages/Webkul/Product/src/Models/ProductFlat.php:1-78](), [.env.example:44,54](), [config/database.php:148-178]()

---

# Page: Database and Models

# Database and Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/tests/Feature/Dashboard/DashboardTest.php](packages/Webkul/Admin/tests/Feature/Dashboard/DashboardTest.php)
- [packages/Webkul/Admin/tests/Feature/Reporting/CustomersReportTest.php](packages/Webkul/Admin/tests/Feature/Reporting/CustomersReportTest.php)
- [packages/Webkul/Admin/tests/Feature/Reporting/ProductReportTest.php](packages/Webkul/Admin/tests/Feature/Reporting/ProductReportTest.php)
- [packages/Webkul/Admin/tests/Feature/Reporting/SalesReportTest.php](packages/Webkul/Admin/tests/Feature/Reporting/SalesReportTest.php)
- [packages/Webkul/Admin/tests/Feature/Sales/InvoiceTest.php](packages/Webkul/Admin/tests/Feature/Sales/InvoiceTest.php)
- [packages/Webkul/Admin/tests/Feature/Sales/OrdersTest.php](packages/Webkul/Admin/tests/Feature/Sales/OrdersTest.php)
- [packages/Webkul/Admin/tests/Feature/Sales/RefundTest.php](packages/Webkul/Admin/tests/Feature/Sales/RefundTest.php)
- [packages/Webkul/Admin/tests/Feature/Sales/ShipmentTest.php](packages/Webkul/Admin/tests/Feature/Sales/ShipmentTest.php)
- [packages/Webkul/Admin/tests/Feature/Sales/TransactionTest.php](packages/Webkul/Admin/tests/Feature/Sales/TransactionTest.php)
- [packages/Webkul/Attribute/src/Database/Factories/AttributeFactory.php](packages/Webkul/Attribute/src/Database/Factories/AttributeFactory.php)
- [packages/Webkul/Attribute/src/Database/Factories/AttributeFamilyFactory.php](packages/Webkul/Attribute/src/Database/Factories/AttributeFamilyFactory.php)
- [packages/Webkul/Attribute/src/Database/Factories/AttributeOptionFactory.php](packages/Webkul/Attribute/src/Database/Factories/AttributeOptionFactory.php)
- [packages/Webkul/Attribute/src/Models/Attribute.php](packages/Webkul/Attribute/src/Models/Attribute.php)
- [packages/Webkul/Attribute/src/Models/AttributeFamily.php](packages/Webkul/Attribute/src/Models/AttributeFamily.php)
- [packages/Webkul/Attribute/src/Models/AttributeGroup.php](packages/Webkul/Attribute/src/Models/AttributeGroup.php)
- [packages/Webkul/Attribute/src/Models/AttributeOption.php](packages/Webkul/Attribute/src/Models/AttributeOption.php)
- [packages/Webkul/Attribute/src/Providers/AttributeServiceProvider.php](packages/Webkul/Attribute/src/Providers/AttributeServiceProvider.php)
- [packages/Webkul/Attribute/src/Repositories/AttributeGroupRepository.php](packages/Webkul/Attribute/src/Repositories/AttributeGroupRepository.php)
- [packages/Webkul/Attribute/src/Repositories/AttributeOptionRepository.php](packages/Webkul/Attribute/src/Repositories/AttributeOptionRepository.php)
- [packages/Webkul/BookingProduct/src/Models/BookingProductEventTicket.php](packages/Webkul/BookingProduct/src/Models/BookingProductEventTicket.php)
- [packages/Webkul/BookingProduct/src/Providers/EventServiceProvider.php](packages/Webkul/BookingProduct/src/Providers/EventServiceProvider.php)
- [packages/Webkul/BookingProduct/src/Repositories/BookingProductEventTicketRepository.php](packages/Webkul/BookingProduct/src/Repositories/BookingProductEventTicketRepository.php)
- [packages/Webkul/CartRule/src/Listeners/Cart.php](packages/Webkul/CartRule/src/Listeners/Cart.php)
- [packages/Webkul/CartRule/src/Models/CartRule.php](packages/Webkul/CartRule/src/Models/CartRule.php)
- [packages/Webkul/CartRule/src/Providers/EventServiceProvider.php](packages/Webkul/CartRule/src/Providers/EventServiceProvider.php)
- [packages/Webkul/CartRule/src/Repositories/CartRuleCouponRepository.php](packages/Webkul/CartRule/src/Repositories/CartRuleCouponRepository.php)
- [packages/Webkul/Category/src/Database/Factories/CategoryFactory.php](packages/Webkul/Category/src/Database/Factories/CategoryFactory.php)
- [packages/Webkul/Checkout/src/Database/Factories/CartAddressFactory.php](packages/Webkul/Checkout/src/Database/Factories/CartAddressFactory.php)
- [packages/Webkul/Checkout/src/Database/Factories/CartFactory.php](packages/Webkul/Checkout/src/Database/Factories/CartFactory.php)
- [packages/Webkul/Checkout/src/Database/Factories/CartItemFactory.php](packages/Webkul/Checkout/src/Database/Factories/CartItemFactory.php)
- [packages/Webkul/Checkout/src/Database/Factories/CartPaymentFactory.php](packages/Webkul/Checkout/src/Database/Factories/CartPaymentFactory.php)
- [packages/Webkul/Checkout/src/Repositories/CartRepository.php](packages/Webkul/Checkout/src/Repositories/CartRepository.php)
- [packages/Webkul/Core/src/Database/Factories/CartRuleCouponFactory.php](packages/Webkul/Core/src/Database/Factories/CartRuleCouponFactory.php)
- [packages/Webkul/Core/src/Database/Factories/CartRuleFactory.php](packages/Webkul/Core/src/Database/Factories/CartRuleFactory.php)
- [packages/Webkul/Core/src/Database/Factories/ChannelFactory.php](packages/Webkul/Core/src/Database/Factories/ChannelFactory.php)
- [packages/Webkul/Core/src/Database/Factories/ChannelTranslationFactory.php](packages/Webkul/Core/src/Database/Factories/ChannelTranslationFactory.php)
- [packages/Webkul/Core/src/Database/Factories/CurrencyFactory.php](packages/Webkul/Core/src/Database/Factories/CurrencyFactory.php)
- [packages/Webkul/Core/src/Database/Factories/LocaleFactory.php](packages/Webkul/Core/src/Database/Factories/LocaleFactory.php)
- [packages/Webkul/Core/src/Database/Factories/SubscriberListFactory.php](packages/Webkul/Core/src/Database/Factories/SubscriberListFactory.php)
- [packages/Webkul/Core/src/Models/ChannelTranslation.php](packages/Webkul/Core/src/Models/ChannelTranslation.php)
- [packages/Webkul/Core/tests/Concerns/CoreAssertions.php](packages/Webkul/Core/tests/Concerns/CoreAssertions.php)
- [packages/Webkul/Customer/src/Database/Factories/CustomerAddressFactory.php](packages/Webkul/Customer/src/Database/Factories/CustomerAddressFactory.php)
- [packages/Webkul/Customer/src/Database/Factories/CustomerFactory.php](packages/Webkul/Customer/src/Database/Factories/CustomerFactory.php)
- [packages/Webkul/Customer/src/Database/Factories/CustomerGroupFactory.php](packages/Webkul/Customer/src/Database/Factories/CustomerGroupFactory.php)
- [packages/Webkul/Customer/src/Providers/CustomerServiceProvider.php](packages/Webkul/Customer/src/Providers/CustomerServiceProvider.php)
- [packages/Webkul/Inventory/src/Database/Factories/InventorySourceFactory.php](packages/Webkul/Inventory/src/Database/Factories/InventorySourceFactory.php)
- [packages/Webkul/Inventory/src/Providers/InventoryServiceProvider.php](packages/Webkul/Inventory/src/Providers/InventoryServiceProvider.php)
- [packages/Webkul/Product/src/Database/Factories/ProductAttributeValueFactory.php](packages/Webkul/Product/src/Database/Factories/ProductAttributeValueFactory.php)
- [packages/Webkul/Product/src/Database/Factories/ProductFactory.php](packages/Webkul/Product/src/Database/Factories/ProductFactory.php)
- [packages/Webkul/Product/src/Database/Factories/ProductInventoryFactory.php](packages/Webkul/Product/src/Database/Factories/ProductInventoryFactory.php)
- [packages/Webkul/Sales/src/Database/Factories/InvoiceItemFactory.php](packages/Webkul/Sales/src/Database/Factories/InvoiceItemFactory.php)
- [packages/Webkul/Sales/src/Database/Factories/OrderAddressFactory.php](packages/Webkul/Sales/src/Database/Factories/OrderAddressFactory.php)
- [packages/Webkul/Sales/src/Database/Factories/OrderFactory.php](packages/Webkul/Sales/src/Database/Factories/OrderFactory.php)
- [packages/Webkul/Sales/src/Database/Factories/OrderItemFactory.php](packages/Webkul/Sales/src/Database/Factories/OrderItemFactory.php)
- [packages/Webkul/Sales/src/Database/Factories/OrderPaymentFactory.php](packages/Webkul/Sales/src/Database/Factories/OrderPaymentFactory.php)

</details>



This document describes the database architecture, Eloquent model structure, and data access patterns used throughout Bagisto. It covers database configuration, key models, relationships, denormalization strategies, and the repository pattern that provides a consistent data access layer.

For information about the repository pattern implementation and caching, see [Repository Pattern](#2.3). For multi-channel and multi-locale architecture that drives database design decisions, see [Multi-Channel and Multi-Locale Architecture](#1.3).

---

## Database Configuration

Bagisto uses **MySQL/MariaDB** as the primary database engine, though it supports other Laravel-compatible databases through standard configuration.

### Connection Configuration

Database connection parameters are defined in [config/database.php:32-114]() with environment variable overrides:

| Parameter | Environment Variable | Default |
|-----------|---------------------|---------|
| Host | `DB_HOST` | 127.0.0.1 |
| Port | `DB_PORT` | 3306 |
| Database | `DB_DATABASE` | laravel |
| Username | `DB_USERNAME` | root |
| Password | `DB_PASSWORD` | (empty) |
| Prefix | `DB_PREFIX` | (empty) |
| Charset | `DB_CHARSET` | utf8mb4 |
| Collation | `DB_COLLATION` | utf8mb4_unicode_ci |

The MySQL connection is configured with the `strict` option disabled, allowing flexibility in query construction [config/database.php:58](). This accommodates the complex relational schema and data patterns in an e-commerce context.

### Database Prefix Support

Bagisto supports table prefixing through the `DB_PREFIX` environment variable [.env.example:26-32](), enabling multiple Bagisto instances or applications to share a single database.

---

## Database Architecture Overview

Bagisto's database schema is modular and designed to support multi-channel, multi-locale commerce with flexible catalog management. The key subsystems and tables are outlined below, along with their core relationships:

```mermaid
graph TB
    subgraph "Core Tables"
        channels[channels<br/>id, code, name, hostname]
        locales[locales<br/>id, code, name, direction]
        currencies[currencies<br/>id, code, name, symbol]
        exchange_rates[exchange_rates<br/>id, target_currency, rate]
        core_config[core_config<br/>id, code, value<br/>channel_code, locale_code]
    end
    
    subgraph "Product Tables"
        products[products<br/>id, type, sku<br/>attribute_family_id, parent_id]
        product_flat[product_flat<br/>product_id, sku, name<br/>channel, locale<br/>denormalized attributes]
        product_attribute_values[product_attribute_values<br/>product_id, attribute_id<br/>channel, locale, value]
        product_images[product_images<br/>product_id, path, position]
        product_inventories[product_inventories<br/>product_id, inventory_source_id, qty]
        product_channels[product_channels<br/>product_id, channel_id]
    end
    
    subgraph "Category Tables"
        categories[categories<br/>id, parent_id, position]
        category_translations[category_translations<br/>category_id, locale<br/>name, description, slug]
        product_categories[product_categories<br/>product_id, category_id]
    end
    
    subgraph "Attribute Tables"
        attributes[attributes<br/>id, code, type<br/>value_per_channel<br/>value_per_locale]
        attribute_families[attribute_families<br/>id, code, name]
        attribute_groups[attribute_groups<br/>id, attribute_family_id<br/>name, position, column]
    end
    
    subgraph "Customer Tables"
        customers[customers<br/>id, first_name, last_name<br/>email, customer_group_id]
        customer_addresses[addresses<br/>customer_id, address_type<br/>city, state, country]
    end
    
    subgraph "Order Tables"
        orders[orders<br/>id, increment_id<br/>customer_id, channel_id<br/>status, grand_total]
        order_items[order_items<br/>order_id, product_id<br/>qty, price, total]
        order_addresses[order_addresses<br/>order_id, address_type]
        invoices[invoices<br/>order_id, state, grand_total]
        shipments[shipments<br/>order_id, carrier_code]
    end
    
    products --> product_flat
    products --> product_attribute_values
    products --> product_images
    products --> product_inventories
    products --> product_channels
    products --> product_categories
    
    categories --> category_translations
    categories --> product_categories
    
    attributes --> product_attribute_values
    attribute_families --> products
    attribute_families --> attribute_groups
    
    channels --> product_flat
    channels --> product_channels
    channels --> core_config
    locales --> product_flat
    locales --> category_translations
    locales --> core_config
    
    customers --> orders
    orders --> order_items
    orders --> order_addresses
    orders --> invoices
    orders --> shipments
```

### Key Design Principles

- **Denormalization for Performance:** Data such as product attributes and category names are stored in flattened tables (`product_flat`, `category_translations`) scoped per `channel` and `locale` to optimize read queries.
- **Entity-Attribute-Value (EAV) Pattern:** Product attributes are flexible and stored in `product_attribute_values`, allowing dynamic custom attributes.
- **Multi-Tenancy and Scoping:** Channel (`channel_id`) and locale (`locale`) codes are core to data partitioning and retrieval.
- **Polymorphism:** The `products` table uses a `type` column to distinguish simple, configurable, bundled, and other product types.
- **Audit Trail:** Tables use Laravel timestamps (`created_at`, `updated_at`) to track changes.

---

## Core Eloquent Models

### Base Model Structure

All models extend Laravel's Eloquent `Model` and adhere to Laravel conventions. Models are organized by package namespaces under `packages/Webkul/{Package}/src/Models/`.

---

### Product Model

The Product model is a cornerstone of Bagisto's catalog system.

```mermaid
classDiagram
    class Product {
        +string type
        +int attribute_family_id
        +string sku
        +int parent_id
        +array additional
        +getTypeInstance() AbstractType
        +isSaleable() bool
        +totalQuantity() int
        +getAttribute(key) mixed
    }
    
    class ProductFlat {
        +int product_id
        +string sku
        +string name
        +string channel
        +string locale
        +getTypeInstance() AbstractType
    }
    
    class ProductAttributeValue {
        +int product_id
        +int attribute_id
        +string channel
        +string locale
        +mixed value
    }
    
    class ProductImage {
        +int product_id
        +string path
        +int position
    }
    
    class ProductInventory {
        +int product_id
        +int inventory_source_id
        +int qty
    }
    
    class ProductCustomerGroupPrice {
        +int product_id
        +int customer_group_id
        +float price
    }
    
    Product "1" --> "*" ProductFlat : product_flats
    Product "1" --> "*" ProductAttributeValue : attribute_values
    Product "1" --> "*" ProductImage : images
    Product "1" --> "*" ProductInventory : inventories
    Product "1" --> "*" ProductCustomerGroupPrice : customer_group_prices
    Product "1" --> "1" AttributeFamily : attribute_family
    Product "1" --> "*" Product : variants
```

**Key Relationships:**

| Relation | Type | Model | Description |
|----------|------|-------|-------------|
| `product_flats` | HasMany | ProductFlat | Denormalized flat data per channel/locale |
| `attribute_values` | HasMany | ProductAttributeValue | Stores dynamic attribute values in EAV pattern |
| `images` | HasMany | ProductImage | Product images with order/position |
| `inventories` | HasMany | ProductInventory | Stock levels per inventory source |
| `categories` | BelongsToMany | Category | Categories assigned to product |
| `channels` | BelongsToMany | Channel | Channels where product is available |
| `parent` | BelongsTo | Product | For configurable/bundled product variants |
| `variants` | HasMany | Product | Child products (variants) |
| `attribute_family` | BelongsTo | AttributeFamily | Attribute set the product belongs to |

**Dynamic Attribute Access:**

The method `getAttribute($key)` is overridden to fetch attribute values dynamically from EAV tables when they are not direct model attributes or relations. It uses the loaded attribute family and applies channel and locale scoping with fallback [packages/Webkul/Product/src/Models/Product.php:385-404]():

```php
public function getAttribute($key)
{
    if (! method_exists(static::class, $key)
        && ! in_array($key, ['pivot', 'parent_id', 'attribute_family_id'])
        && ! isset($this->attributes[$key])
    ) {
        if (isset($this->id)) {
            $attribute = $this->checkInLoadedFamilyAttributes()->where('code', $key)->first();
            $this->attributes[$key] = $this->getCustomAttributeValue($attribute);
            return $this->getAttributeValue($key);
        }
    }
    return parent::getAttribute($key);
}
```

This allows accessing `$product->name` or `$product->price` directly, even though they originate from related EAV records or flattened data.

---

### ProductFlat Model

The `ProductFlat` model represents the denormalized, pre-computed product data optimized for quick retrieval, especially in product listing and search.

**Characteristics:**

- One row per product per `(channel, locale)`.
- Columns include SKU, name, status, price, special price, URL key, and other common attributes.
- Updated automatically via event listeners on product and attribute changes.
- Indexed by `(product_id, channel, locale)` for fast scoped lookups.

This denormalization improves read performance by avoiding expensive joins or attribute lookups during frontend rendering.

---

### Category Model and Translations

Categories use a nested set data structure for hierarchical representation, implemented via the `kalnoy/nestedset` package:

- The `categories` table stores core category nodes with `parent_id`, `left`, `right`, `depth` columns.
- The `category_translations` table stores localized fields such as `name`, `description`, and `slug` per `locale`.
- Many-to-many relation `product_categories` links products to categories.

```mermaid
graph TD
    Category["Category Model<br/>(nested set)"]
    CategoryTranslation["category_translations<br/>localized fields"]
    ProductCategory["product_categories pivot"]
    
    Category -->|HasMany| CategoryTranslation
    Category -->|BelongsToMany| Product
    Product -->|through| ProductCategory
```

---

## Multi-Tenant Data Scoping

Bagisto is designed from the ground up to handle multi-channel and multi-locale data. Many database tables include explicit `channel` and/or `locale` columns for scoping.

```mermaid
graph LR
    subgraph ScopedTables
        ProductFlat["product_flat (channel + locale scoped)"]
        CategoryTranslations["category_translations (locale scoped)"]
        CoreConfig["core_config (channel + locale scoped)"]
        ProductAttributeValues["product_attribute_values (optional channel/locale)"]
    end
    
    subgraph ResolutionLayer
        CoreFacade["Core Facade<br/>getCurrentChannel()<br/>getCurrentLocale()"]
    end
    
    CoreFacade -->|filters| ProductFlat
    CoreFacade -->|filters| CategoryTranslations
    CoreFacade -->|filters| CoreConfig
    CoreFacade -->|filters| ProductAttributeValues
```

The `Core` facade resolves the current channel and locale based on hostname, session, query parameters, or defaults, enabling scoped queries [packages/Webkul/Core/src/Core.php:133-339]().

Attributes respect scoping flags:

- `value_per_channel` and `value_per_locale` flags on attributes control whether values are stored and retrieved scoped by these dimensions.
- Attribute value lookup in the product model applies fallbacks from `(channel+locale)` to defaults and then to attribute default values [packages/Webkul/Product/src/Models/Product.php:426-482]().

---

## Entity-Attribute-Value (EAV) Pattern

### Attributes System

Bagisto employs an EAV pattern for product attributes, which provides flexibility in defining and storing custom product properties without schema changes.

```mermaid
graph TB
    AttributeFamily["attribute_families (logical sets)"]
    AttributeGroup["attribute_groups (form groups, tabs)"]
    Attribute["attributes (id, code, type, scopes)"]
    Product["products (attribute_family_id)"]
    ProductAttributeValue["product_attribute_values (product_id, attribute_id, channel, locale, values)"]
    
    AttributeFamily -->|HasMany| AttributeGroup
    AttributeGroup -->|BelongsToMany| Attribute
    Product -->|BelongsTo| AttributeFamily
    Product -->|HasMany| ProductAttributeValue
    Attribute -->|HasMany| ProductAttributeValue
```

Each attribute type denotes which column holds its data (e.g., `boolean_value`, `text_value`, `float_value`) [packages/Webkul/Attribute/src/Models/Attribute.php:45-57]().

In `ProductAttributeValue`, the relevant value column is selected based on attribute type. The model caches these values per `(product_id, attribute_id, channel, locale)`.

### Attribute Scoping

Attributes specify whether their values vary per channel and/or locale via:

- `value_per_channel` - Different value per sales channel
- `value_per_locale` - Different value per language locale

This impacts querying and fallback strategies.

---

## Repository Pattern

### Base Repository

All database interactions are abstracted behind repositories extending a core base class that encapsulates query builders, caching, and query scopes.

```mermaid
graph TB
    BaseRepository["BaseRepository (prettus/l5-repository)"]
    CoreRepository["Webkul\Core\Eloquent\Repository<br/>implements caching"]
    ConcreteRepo["Repositories: ProductRepository, OrderRepository, etc."]
    Model["Eloquent Model Product, Order, Customer"]
    
    BaseRepository --> CoreRepository
    CoreRepository --> ConcreteRepo
    ConcreteRepo -->|queries| Model
```

The repository interface provides common data retrieval methods, including `find`, `findByField`, `all`, `create`, `update`, and `delete` [packages/Webkul/Core/src/Eloquent/Repository.php:10-223]().

### Caching

Repositories have selective caching based on internal `cacheOnly` and `cacheExcept` arrays, configurable per repository. This optimizes repeated data queries while keeping mutations uncached for consistency.

---

## Model Proxies and Extensibility

Bagisto uses a **proxy pattern** for models to enable developers to override or extend them without modifying core code.

```mermaid
graph LR
    ProductModel["Product (Core Model)"]
    ProductProxy["ProductProxy (resolves model class)"]
    CustomProduct["CustomProduct (extends Product)"]
    ConcordConfig["config/concord.php (model bindings)"]
    
    ProductProxy -.default.-> ProductModel
    ProductProxy -.custom.-> CustomProduct
    ConcordConfig --> ProductProxy
```

Relationships inside models reference proxy classes rather than concrete classes, allowing seamless customization (e.g., `ProductImageProxy::modelClass()`) [packages/Webkul/Product/src/Models/Product.php:58-293]().

---

## Common Model Patterns

- **Timestamps:** Most models use Laravel's automatic `created_at` and `updated_at` timestamps.
- **Mass Assignment:** Models define `fillable` properties for mass assignment control.
- **Attribute Casting:** JSON stored attributes like `additional` are cast as arrays automatically.
- **Soft Deletes:** Some models support soft deletion for auditability.
- **Visitable Trait:** Product model uses visitation tracking for analytics.

---

## Order Management Models

Orders are managed through several related models capturing the full lifecycle:

```mermaid
graph TB
    Order["orders (id, increment_id, customer_id, status, grand_total)"]
    OrderItem["order_items (order_id, product_id, qty, price, total)"]
    OrderAddress["order_addresses (order_id, address_type)"]
    Invoice["invoices (order_id, state, grand_total)"]
    InvoiceItem["invoice_items (invoice_id, order_item_id, qty, total)"]
    Shipment["shipments (order_id, carrier_code)"]
    ShipmentItem["shipment_items (shipment_id, order_item_id, qty)"]
    Refund["refunds (order_id, state, adjustment_refund)"]
    RefundItem["refund_items (refund_id, order_item_id, qty, total)"]
    Transaction["order_transactions (order_id, transaction_id, amount, status)"]
    
    Order -->|HasMany| OrderItem
    Order -->|HasMany| OrderAddress
    Order -->|HasMany| Invoice
    Order -->|HasMany| Shipment
    Order -->|HasMany| Refund
    Order -->|HasMany| Transaction
    
    Invoice -->|HasMany| InvoiceItem
    Shipment -->|HasMany| ShipmentItem
    Refund -->|HasMany| RefundItem
```

Orders support multiple statuses including pending, processing, completed, canceled, closed, and fraud, capturing precise order state and flow control.

---

## Migration Patterns

Migrations are organized per package under `src/Database/Migrations`.

### Common Patterns

- **Scoped Tables:** Include `channel` and `locale` columns with composite unique keys.

- **Translation Tables:** Use `(entity_id, locale)` composite unique keys, foreign key constraints, and nullable localized columns.

- **Pivot Tables:** Use composite primary keys for linking many-to-many relationships, with timestamps.

Example for product_flat:

```php
Schema::create('product_flat', function (Blueprint $table) {
    $table->id();
    $table->unsignedBigInteger('product_id');
    $table->string('channel');
    $table->string('locale');
    $table->string('sku');
    $table->string('name');
    $table->boolean('status')->default(1);
    $table->timestamps();
    
    $table->unique(['product_id', 'channel', 'locale']);
    $table->foreign('product_id')->references('id')->on('products')->onDelete('cascade');
});
```

---

## Database Factories and Seeders

Many models have associated factory classes for generating test/demo data, using Laravel's factory pattern:

- `CustomerFactory` generates realistic customer records with randomized names, emails, groups, and channels.
- `CustomerAddressFactory` creates customer addresses using localized Faker data.
- Other factories such as `ProductFactory`, `OrderFactory`, `CartFactory` exist for respective entities, facilitating automated tests and initial seeding.

Factories are located under `src/Database/Factories` within each package and are registered via service providers for automatic discovery.

---

## Sessions Table

Laravel's default session management uses the `sessions` table when configured to use database driver.

Typical `sessions` table structure includes:

| Column | Type | Purpose |
|--------|------|---------|
| `id` | string | Session ID (primary key) |
| `user_id` | int (nullable) | Authenticated user identifier |
| `ip_address` | string (nullable) | User IP |
| `user_agent` | text (nullable) | Browser user agent |
| `payload` | text | Serialized session data |
| `last_activity` | int/ timestamp | Session last accessed time |

This table supports server-side session persistence for customer login and cart tracking.

---

## Summary

Bagisto's database and model architecture balances flexibility and performance through:

- A multi-tenant schema scoped by channels and locales
- EAV-based dynamic attributes for products
- Denormalized flat tables for fast read operations
- Robust order lifecycle tracking with related models
- Repository pattern with caching for data layer consistency
- Proxy pattern for extensibility without core modifications
- Consistent use of Laravel conventions for relationships, migrations, and factories

This architecture supports Bagisto’s goal of providing a scalable, multi-channel ecommerce platform with rich customization capabilities.

---

**Sources:**  
- [packages/Webkul/Product/src/Models/Product.php:26-524]()  
- [packages/Webkul/Product/src/Models/ProductFlat.php:8-78]()  
- [packages/Webkul/Attribute/src/Models/Attribute.php:3-138]()  
- [packages/Webkul/Customer/src/Database/Factories/CustomerFactory.php:3-74]()  
- [packages/Webkul/Customer/src/Database/Factories/CustomerAddressFactory.php:3-42]()  
- [packages/Webkul/Core/src/Eloquent/Repository.php:9-223]()  
- [packages/Webkul/Core/src/Core.php:133-339]()  
- [config/database.php:32-114]()  
- [.env.example:26-32]()  
- [packages/Webkul/Product/src/Models/Product.php:385-404]()

---

# Page: Security and Middleware

# Security and Middleware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pest_tests.yml](.github/workflows/pest_tests.yml)
- [.github/workflows/pint_tests.yml](.github/workflows/pint_tests.yml)
- [app/Http/Controllers/Controller.php](app/Http/Controllers/Controller.php)
- [app/Http/Middleware/EncryptCookies.php](app/Http/Middleware/EncryptCookies.php)
- [app/Providers/AppServiceProvider.php](app/Providers/AppServiceProvider.php)
- [bootstrap/app.php](bootstrap/app.php)
- [packages/Webkul/Admin/src/Resources/views/components/layouts/anonymous.blade.php](packages/Webkul/Admin/src/Resources/views/components/layouts/anonymous.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/layouts/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/layouts/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/layouts/sidebar/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/layouts/sidebar/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/layouts/tabs.blade.php](packages/Webkul/Admin/src/Resources/views/components/layouts/tabs.blade.php)
- [packages/Webkul/Checkout/src/Facades/Cart.php](packages/Webkul/Checkout/src/Facades/Cart.php)
- [packages/Webkul/Core/src/Console/Commands/DownCommand.php](packages/Webkul/Core/src/Console/Commands/DownCommand.php)
- [packages/Webkul/Core/src/Console/Commands/UpCommand.php](packages/Webkul/Core/src/Console/Commands/UpCommand.php)
- [packages/Webkul/Core/src/Exceptions/Handler.php](packages/Webkul/Core/src/Exceptions/Handler.php)
- [packages/Webkul/Core/src/Facades/Core.php](packages/Webkul/Core/src/Facades/Core.php)
- [packages/Webkul/Core/src/Facades/ElasticSearch.php](packages/Webkul/Core/src/Facades/ElasticSearch.php)
- [packages/Webkul/Core/src/Facades/Menu.php](packages/Webkul/Core/src/Facades/Menu.php)
- [packages/Webkul/Core/src/Menu.php](packages/Webkul/Core/src/Menu.php)
- [packages/Webkul/Core/src/Menu/MenuItem.php](packages/Webkul/Core/src/Menu/MenuItem.php)
- [packages/Webkul/Core/tests/Unit/MenuTest.php](packages/Webkul/Core/tests/Unit/MenuTest.php)
- [packages/Webkul/Shop/src/Providers/ShopServiceProvider.php](packages/Webkul/Shop/src/Providers/ShopServiceProvider.php)
- [packages/Webkul/Shop/src/Resources/views/components/layouts/account/navigation.blade.php](packages/Webkul/Shop/src/Resources/views/components/layouts/account/navigation.blade.php)
- [packages/Webkul/Shop/src/Resources/views/components/layouts/index.blade.php](packages/Webkul/Shop/src/Resources/views/components/layouts/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/errors/index.blade.php](packages/Webkul/Shop/src/Resources/views/errors/index.blade.php)
- [tests/TestCase.php](tests/TestCase.php)

</details>



## Purpose and Scope

This document covers the security architecture and middleware implementations in Bagisto. It details the mechanisms used for HTTP security headers, CSRF protection, content sanitization, and authentication handling. Bagisto leverages a combination of Laravel's built-in security features and custom middleware to ensure a secure e-commerce environment.

---

## Security Middleware Stack

Bagisto implements a layered middleware stack to process requests. In Bagisto v2.x (Laravel 12), the middleware configuration is centralized in `bootstrap/app.php`.

### Middleware Configuration

The application configuration removes certain default Laravel middlewares to allow for package-specific overrides, such as maintenance mode handling that requires theme and locale context.

| Middleware | Class | Role |
|------------|-------|------|
| **Secure Headers** | `Webkul\Core\Http\Middleware\SecureHeaders` | Injects HTTP security headers into the response. |
| **Installation Guard** | `Webkul\Installer\Http\Middleware\CanInstall` | Redirects to the installer if the application is not yet configured. |
| **Maintenance Mode** | `Webkul\Core\Http\Middleware\PreventRequestsDuringMaintenance` | Custom maintenance handler that allows theme/locale resolution. |
| **CSRF Protection** | `Illuminate\Foundation\Http\Middleware\ValidateCsrfToken` | Protects against Cross-Site Request Forgery. |

**Middleware Execution Flow**

```mermaid
flowchart TD
    REQ["HTTP Request"] --> SEC["SecureHeaders"]
    SEC --> INST["CanInstall"]
    INST --> CSRF["ValidateCsrfToken"]
    CSRF --> MAINT["PreventRequestsDuringMaintenance"]
    MAINT --> ROUTE["Route Specific Middleware (Shop/Admin)"]
    
    subgraph "Shop Group"
        THEME["Theme Middleware"]
        LOCALE["Locale Middleware"]
        CURRENCY["Currency Middleware"]
    end
    
    ROUTE --> THEME
    THEME --> LOCALE
    LOCALE --> CURRENCY
    CURRENCY --> CONTROLLER["Controller Action"]
```

Sources: [bootstrap/app.php:20-49](), [packages/Webkul/Shop/src/Providers/ShopServiceProvider.php:32-46]()

---

## SecureHeaders Middleware

The `SecureHeaders` middleware is appended globally to ensure every response contains essential security headers to mitigate common web attacks like Clickjacking and MIME-sniffing.

### Implementation Details

The middleware sets headers directly on the Symfony response object. It also removes headers that might leak server information (e.g., `X-Powered-By`).

[packages/Webkul/Core/src/Http/Middleware/SecureHeaders.php:39-46]() defines the following headers:

| Header | Value | Purpose |
|--------|-------|---------|
| `Referrer-Policy` | `no-referrer-when-downgrade` | Controls how much referrer information is included with requests. |
| `X-Content-Type-Options` | `nosniff` | Prevents the browser from interpreting files as a different MIME type. |
| `X-XSS-Protection` | `1; mode=block` | Enables XSS filtering in legacy browsers. |
| `X-Frame-Options` | `DENY` | Prevents the site from being embedded in an iframe (Clickjacking protection). |
| `Strict-Transport-Security` | `max-age=31536000; includeSubDomains` | Forces communication over HTTPS. |
| `X-Built-With` | `Bagisto` | Identifies the platform. |

Sources: [packages/Webkul/Core/src/Http/Middleware/SecureHeaders.php:1-64](), [bootstrap/app.php:36-36]()

---

## Authentication and Authorization

Bagisto uses multi-guard authentication to separate Admin users from Shop Customers.

### Guards and Sessions

- **Admin Guard**: Uses the `admin` guard. The current user is typically retrieved via `auth()->guard('admin')->user()`. [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php:2-2]()
- **Customer Guard**: Uses the `customer` guard. Retrieved via `auth()->guard('customer')->user()`. [packages/Webkul/Shop/src/Resources/views/components/layouts/account/navigation.blade.php:2-2]()

### Menu and ACL Integration

The `Webkul\Core\Menu` class handles the visibility of navigation items based on the authenticated user's permissions.

- **Admin Menu**: Items are filtered using the `bouncer()` helper to check for specific permission keys defined in the menu configuration. [packages/Webkul/Core/src/Menu.php:56-59]()
- **Customer Menu**: Items are filtered based on system configurations (e.g., hiding the Wishlist menu if the feature is disabled in settings). [packages/Webkul/Core/src/Menu.php:62-70]()

**Entity Association Diagram**

```mermaid
classDiagram
    class Menu {
        +getItems(area)
        -prepareMenuItems()
        -removeUnauthorizedMenuItem()
    }
    class MenuItem {
        +key
        +name
        +route
        +icon
        +isActive()
    }
    class Bouncer {
        +hasPermission(key)
    }
    
    Menu "1" -- "*" MenuItem : contains
    Menu ..> Bouncer : uses for Admin filtering
    MenuItem ..> Route : resolves URL
```

Sources: [packages/Webkul/Core/src/Menu.php:47-84](), [packages/Webkul/Core/src/Menu/MenuItem.php:1-196]()

---

## CSRF Protection and Sanitization

### CSRF Handling

Bagisto validates CSRF tokens for all POST, PUT, PATCH, and DELETE requests. In `bootstrap/app.php`, exceptions are made for external webhooks like Stripe.

[bootstrap/app.php:44-46]():
```php
$middleware->validateCsrfTokens(except: [
    'stripe/*',
]);
```

Blade components like `x-admin::form` and `x-shop::form` automatically handle the inclusion of CSRF tokens and spoofing methods. [packages/Webkul/Admin/src/Resources/views/components/layouts/header/index.blade.php:122-127]()

### Content Sanitization

Bagisto allows administrators to inject custom CSS and JavaScript for store personalization. These values are retrieved from the `core_config` table and rendered using raw Blade tags (`{!! !!}`).

- **Custom CSS**: Rendered in the `<head>` of both Admin and Shop layouts. [packages/Webkul/Admin/src/Resources/views/components/layouts/index.blade.php:79-81]()
- **Custom JS**: Rendered before the closing `</body>` tag in the Shop layout. [packages/Webkul/Shop/src/Resources/views/components/layouts/index.blade.php:165-167]()

---

## Exception Handling

Bagisto overrides the default Laravel exception handler with `Webkul\Core\Exceptions\Handler` to provide localized and context-aware error responses.

### Key Logic in `renderable` Callbacks

The handler detects the request context (Admin vs. Shop) based on the URL and returns appropriate views or JSON responses.

1. **Authentication Failures**: Redirects to `admin.session.create` for admin routes or `shop.customer.session.index` for shop routes. [packages/Webkul/Core/Exceptions/Handler.php:35-50]()
2. **HTTP Exceptions (404, 403, etc.)**: Resolves localized error views from the respective namespace (e.g., `admin::errors.404` or `shop::errors.404`). [packages/Webkul/Core/Exceptions/Handler.php:55-79]()
3. **Validation Errors**: Uses the standard Laravel conversion for validation exceptions. [packages/Webkul/Core/Exceptions/Handler.php:84-89]()

**Exception Flow Diagram**

```mermaid
sequenceDiagram
    participant App as Application
    participant Handler as Webkul\Core\Exceptions\Handler
    participant Request as Request Context
    participant View as Localized View

    App->>Handler: Throw Throwable
    Handler->>Request: is(admin_url/*)?
    alt is Admin
        Request-->>Handler: Namespace = 'admin'
    else is Shop
        Request-->>Handler: Namespace = 'shop'
    end
    Handler->>View: Resolve {namespace}::errors.{code}
    View-->>App: Rendered Error Page
```

Sources: [packages/Webkul/Core/src/Exceptions/Handler.php:1-117]()

---

## Maintenance Mode and VAT Validation

### Maintenance Mode
Bagisto uses `Webkul\Core\Http\Middleware\PreventRequestsDuringMaintenance`. This middleware is manually registered in `ShopServiceProvider` and `AdminServiceProvider` to ensure it runs after the theme and locale are resolved, allowing for branded maintenance pages. [packages/Webkul/Shop/src/Providers/ShopServiceProvider.php:44-45]()

### VAT Validation
The system includes `VatValidator` (referenced in context of infrastructure) to validate tax identifiers during the checkout or registration process, ensuring compliance with regional tax laws.

Sources: [bootstrap/app.php:28-29](), [packages/Webkul/Shop/src/Providers/ShopServiceProvider.php:10-15]()

---

# Page: Payment Gateway Integrations

# 10.5 Payment Gateway Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/themes.php](config/themes.php)
- [packages/Webkul/Admin/src/Http/Resources/TransactionResource.php](packages/Webkul/Admin/src/Http/Resources/TransactionResource.php)
- [packages/Webkul/Admin/src/Listeners/Order.php](packages/Webkul/Admin/src/Listeners/Order.php)
- [packages/Webkul/Admin/src/Providers/EventServiceProvider.php](packages/Webkul/Admin/src/Providers/EventServiceProvider.php)
- [packages/Webkul/Admin/src/Resources/views/sales/invoices/index.blade.php](packages/Webkul/Admin/src/Resources/views/sales/invoices/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/sales/refunds/index.blade.php](packages/Webkul/Admin/src/Resources/views/sales/refunds/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/sales/shipments/index.blade.php](packages/Webkul/Admin/src/Resources/views/sales/shipments/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/sales/transactions/index.blade.php](packages/Webkul/Admin/src/Resources/views/sales/transactions/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/settings/channels/index.blade.php](packages/Webkul/Admin/src/Resources/views/settings/channels/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/settings/roles/index.blade.php](packages/Webkul/Admin/src/Resources/views/settings/roles/index.blade.php)
- [packages/Webkul/Admin/vite.config.js](packages/Webkul/Admin/vite.config.js)
- [packages/Webkul/Checkout/src/Models/Cart.php](packages/Webkul/Checkout/src/Models/Cart.php)
- [packages/Webkul/Payment/src/Payment.php](packages/Webkul/Payment/src/Payment.php)
- [packages/Webkul/Payment/src/Payment/CashOnDelivery.php](packages/Webkul/Payment/src/Payment/CashOnDelivery.php)
- [packages/Webkul/Payment/src/Payment/MoneyTransfer.php](packages/Webkul/Payment/src/Payment/MoneyTransfer.php)
- [packages/Webkul/Payment/src/Payment/Payment.php](packages/Webkul/Payment/src/Payment/Payment.php)
- [packages/Webkul/Paypal/src/Helpers/Ipn.php](packages/Webkul/Paypal/src/Helpers/Ipn.php)
- [packages/Webkul/Paypal/src/Http/Controllers/SmartButtonController.php](packages/Webkul/Paypal/src/Http/Controllers/SmartButtonController.php)
- [packages/Webkul/Paypal/src/Http/Controllers/StandardController.php](packages/Webkul/Paypal/src/Http/Controllers/StandardController.php)
- [packages/Webkul/Paypal/src/Http/routes.php](packages/Webkul/Paypal/src/Http/routes.php)
- [packages/Webkul/Paypal/src/Payment/Paypal.php](packages/Webkul/Paypal/src/Payment/Paypal.php)
- [packages/Webkul/Paypal/src/Payment/SmartButton.php](packages/Webkul/Paypal/src/Payment/SmartButton.php)
- [packages/Webkul/Paypal/src/Payment/Standard.php](packages/Webkul/Paypal/src/Payment/Standard.php)
- [packages/Webkul/Paypal/src/Providers/EventServiceProvider.php](packages/Webkul/Paypal/src/Providers/EventServiceProvider.php)
- [packages/Webkul/Paypal/src/Resources/views/checkout/onepage/paypal-smart-button.blade.php](packages/Webkul/Paypal/src/Resources/views/checkout/onepage/paypal-smart-button.blade.php)
- [packages/Webkul/Sales/src/Database/Factories/OrderTransactionFactory.php](packages/Webkul/Sales/src/Database/Factories/OrderTransactionFactory.php)
- [packages/Webkul/Sales/src/Models/OrderTransaction.php](packages/Webkul/Sales/src/Models/OrderTransaction.php)
- [packages/Webkul/Sales/src/Repositories/OrderTransactionRepository.php](packages/Webkul/Sales/src/Repositories/OrderTransactionRepository.php)
- [packages/Webkul/Shipping/src/Carriers/AbstractShipping.php](packages/Webkul/Shipping/src/Carriers/AbstractShipping.php)
- [packages/Webkul/Shipping/src/Carriers/FlatRate.php](packages/Webkul/Shipping/src/Carriers/FlatRate.php)
- [packages/Webkul/Shipping/src/Carriers/Free.php](packages/Webkul/Shipping/src/Carriers/Free.php)
- [packages/Webkul/Shipping/src/Config/carriers.php](packages/Webkul/Shipping/src/Config/carriers.php)
- [packages/Webkul/Shipping/src/Shipping.php](packages/Webkul/Shipping/src/Shipping.php)
- [packages/Webkul/Shop/src/DataGrids/RMA/RMADataGrid.php](packages/Webkul/Shop/src/DataGrids/RMA/RMADataGrid.php)
- [packages/Webkul/Shop/src/Http/Middleware/Theme.php](packages/Webkul/Shop/src/Http/Middleware/Theme.php)
- [packages/Webkul/Shop/src/Resources/views/customers/account/orders/pdf.blade.php](packages/Webkul/Shop/src/Resources/views/customers/account/orders/pdf.blade.php)
- [packages/Webkul/Shop/src/Resources/views/customers/account/rma/index.blade.php](packages/Webkul/Shop/src/Resources/views/customers/account/rma/index.blade.php)
- [packages/Webkul/Shop/src/Resources/views/home/index.blade.php](packages/Webkul/Shop/src/Resources/views/home/index.blade.php)
- [packages/Webkul/Theme/src/Theme.php](packages/Webkul/Theme/src/Theme.php)
- [packages/Webkul/Theme/src/ThemeViewFinder.php](packages/Webkul/Theme/src/ThemeViewFinder.php)
- [packages/Webkul/Theme/src/Themes.php](packages/Webkul/Theme/src/Themes.php)

</details>



This section documents Bagisto's implementations and integrations for payment gateways, including PayPal (SmartButton and Standard methods), Stripe, Razorpay, PayU, and built-in payment methods such as CashOnDelivery and MoneyTransfer. It also explains the general Payment facade pattern used to handle payment method configuration and availability.

---

## Overview and Purpose

Bagisto supports multiple payment integrations, offering extensible and configurable gateways with a consistent API for processing payments across various methods. The integrations encapsulate payment flows, order creation and capture, and payment validation, leveraging Laravel controllers, repositories, and payment classes.

The main implemented payment gateways are:

- PayPal using SmartButton and Standard methods
- Stripe integration (implicit from context, although source not detailed here)
- Razorpay integration
- PayU integration
- Built-in payment methods: CashOnDelivery, MoneyTransfer
- The Payment facade and abstract Payment class to centralize method handling and configurations

This page covers detailed implementation, data flow, and the key classes and controllers involved. Two diagrams illustrate the mapping between conceptual payment features and their concrete code entities.

---

## 1. PayPal Integration

Bagisto supports PayPal via two approaches:

- **SmartButton PayPal Integration:** A modern, client-side PayPal button that handles order creation and capture using PayPal's SDK.
- **Standard PayPal Integration:** A more traditional server-driven flow (not detailed in this extract).

### 1.1 SmartButton Integration

#### Frontend Implementation

The PayPal SmartButton is conditionally included on the checkout page if enabled in config (`sales.payment_methods.paypal_smart_button.active`). The script includes PayPal's official JS SDK initialized with the client ID and correct currency code.

Key file: `packages/Webkul/Paypal/src/Resources/views/checkout/onepage/paypal-smart-button.blade.php`

- Loads PayPal JS SDK dynamically with the client ID from config.
- Defines a Vue component `v-paypal-smart-button` which:
  - Registers PayPal buttons on mount.
  - Defines `createOrder` method that calls backend to create an order.
  - Defines `onApprove` method that captures the order via backend and redirects user on success or error.
  - Includes error handling and authorization failure notifications.

```mermaid
%% Diagram: PayPal SmartButton Frontend Flow
graph LR
    A["Checkout Page Vue Component: v-paypal-smart-button"] -->|Calls| B["PayPal JS SDK: paypal.Buttons()"]
    B -->|Calls| C["Backend API: create-order"]
    B -->|On approval calls| D["Backend API: capture-order"]
    D -->|Redirects to| E["Checkout Success Page"]
    D -->|On Error| F["Cart Page"]
```

---

#### Backend Controllers and Classes

##### SmartButtonController

The `SmartButtonController` located in `packages/Webkul/Paypal/src/Http/Controllers/SmartButtonController.php` manages the server-side integration for SmartButton:

- `createOrder()`:
  - Builds PayPal order request data using current cart details.
  - Invokes `SmartButton` payment service to create an order request.
  - Returns JSON with the PayPal order ID or throws error on failure (lines 34-43).

- `captureOrder()`:
  - Receives capture requests with PayPal order ID.
  - Invokes `SmartButton` service to capture the payment.
  - On success, triggers internal order save and returns HTTP response (lines 49-59).

- Helper methods inside controller:
  - `buildRequestBody()` constructs a detailed PayPal request JSON including payer info, purchase units, shipping, amounts, and line items derived from the cart.
  - Auxiliary functions prepare line items and billing/shipping addresses for the PayPal order request (lines 66-208).

##### SmartButton Service

The controller delegates to the `SmartButton` payment class (`packages/Webkul/Paypal/src/Payment/SmartButton.php`) which encapsulates the PayPal REST API calls including order creation and capture, and utility methods for currency and phone formatting.

---

### 1.2 Standard PayPal Integration

The traditional PayPal integration uses `StandardController` and `Standard` payment class (likely in the same package but not fully shown here). It provides server-side flow with redirects instead of client-side buttons.

---

## 2. Stripe Payment Flow

Though explicit source code details are not contained in the excerpts, Bagisto’s Stripe integration typically follows Laravel conventions:

- A Stripe payment class implementing the Payment interface in `config/payment_methods`.
- Stripe checkout or payment intents are generated server-side.
- Frontend components use Stripe.js for card input and tokenization.
- The Payment facade routes requests to Stripe payment classes based on payment method selected.

---

## 3. Razorpay Integration

Razorpay integration is supported via a class implementing the Payment interface for Razorpay. This class handles creating payment orders, validating callbacks, and capturing payments. It is added to the payment methods config and accessed via the Payment facade.

---

## 4. PayU Integration

Similarly, PayU payment method is implemented as a payment class following the Payment contract. It handles building payment requests, response validation, and order status updates, integrated with Bagisto’s order flow.

---

## 5. Built-In Payment Methods

Bagisto includes built-in offline payment methods such as CashOnDelivery and MoneyTransfer.

### 5.1 CashOnDelivery

Implemented as a subclass of `Webkul\Payment\Payment\Payment`, the `CashOnDelivery` payment class is defined in `packages/Webkul/Payment/src/Payment/CashOnDelivery.php`.

- **Code:** `'cashondelivery'`
- **Availability:** The method is available only if it is active in config and the cart contains only stockable items (non-digital). This check occurs in `isAvailable()` (lines 28-35).
- **Redirect:** No redirect URL needed; `getRedirectUrl()` returns `null` (line 21).
- **Image:** Returns image URL configured for payment method or default asset (lines 42-47).

```php
public function isAvailable()
{
    if (!$this->cart) {
        $this->setCart();
    }
    return $this->getConfigData('active') && $this->cart?->hasOnlyStockableItems();
}
```

### 5.2 MoneyTransfer

Same pattern as CashOnDelivery, a separate implementation class handles offline money transfer method, enabling admin-defined instructions and order processing without online gateway calls.

---

## 6. Payment Facade and Architecture

Central to the payment integration is the `Payment` class facade located at `packages/Webkul/Payment/src/Payment.php`.

- This class provides top-level methods:
  - `getSupportedPaymentMethods()` and `getPaymentMethods()` return all active and available methods by iterating over configured classes of payment types and calling `isAvailable()` (lines 15-54).
  - `getRedirectUrl($cart)` delegates to the specific payment method class to obtain any redirect URL for payment processing (lines 62-67).
  - `getAdditionalDetails($code)` fetches payment additional info (lines 75-80).
  
- It uses `config('payment_methods')` to dynamically instantiate payment classes and check availability.

### Code-to-Concept Diagram: Payment Configuration & Dispatching

```mermaid
%% Diagram: Payment Facade and Method Dispatch
classDiagram
    direction TB
    class Payment
    class Config
    class ConcretePaymentMethods

    Payment : +getSupportedPaymentMethods()
    Payment : +getRedirectUrl(cart)
    Payment : +getAdditionalDetails(code)

    Config : +payment_methods  {array of payment method configs}

    Payment --> Config : reads payment_methods
    Payment ..> ConcretePaymentMethods : instantiates by class

    ConcretePaymentMethods <|-- CashOnDelivery
    ConcretePaymentMethods <|-- SmartButton(PayPal)
    ConcretePaymentMethods <|-- StripePayment
    ConcretePaymentMethods <|-- RazorpayPayment
    ConcretePaymentMethods <|-- PayUPayment

    Payment "1" --> "many" ConcretePaymentMethods : dynamic dispatch
```

---

## 7. Data Flow in Payment Processing

### PayPal SmartButton Flow (Detailed)

1. **User clicks PayPal SmartButton:** Initiates `createOrder()` API call.
2. **Backend `SmartButtonController@createOrder`:** Builds PayPal order request using current cart data, calls `SmartButton` service to create order.
3. **PayPal API responds with order id** → returned to frontend.
4. **User approves payment on PayPal popup.**
5. **`SmartButton.onApprove` triggers `captureOrder()` API call** with the order id.
6. **Backend captures order with `SmartButton` service.**
7. **Order saved internally; user redirected to success page upon success or cart page on failure.**

```mermaid
%% Diagram: PayPal SmartButton Payment Flow Detailed
sequenceDiagram
    participant User
    participant Frontend as Vue Component (v-paypal-smart-button)
    participant Backend as SmartButtonController
    participant PayPalAPI

    User->>Frontend: Clicks PayPal SmartButton
    Frontend->>Backend: GET create-order
    Backend->>PayPalAPI: Create Order with Cart Data
    PayPalAPI-->>Backend: Order ID
    Backend-->>Frontend: Return Order ID
    User->>PayPalAPI: Approves Payment
    Frontend->>Backend: POST capture-order (orderID)
    Backend->>PayPalAPI: Capture Payment
    PayPalAPI-->>Backend: Capture Result
    Backend-->>Frontend: Redirect to success or cart page
```

---

## 8. Summary of Key Code Files and Classes

| Component                | Responsible Files / Classes                                 | Purpose                                                      |
|-------------------------|------------------------------------------------------------|--------------------------------------------------------------|
| PayPal SmartButton View | `packages/Webkul/Paypal/src/Resources/views/checkout/onepage/paypal-smart-button.blade.php` | Vue component with PayPal JS SDK integration                  |
| PayPal SmartButton Controller | `packages/Webkul/Paypal/src/Http/Controllers/SmartButtonController.php` | Handles PayPal order creation and capture server-side        |
| PayPal SmartButton Service | `packages/Webkul/Paypal/src/Payment/SmartButton.php` (not shown fully) | Implements PayPal REST API calls                              |
| Payment Facade          | `packages/Webkul/Payment/src/Payment.php`                   | Central facade managing payment methods                       |
| CashOnDelivery Payment  | `packages/Webkul/Payment/src/Payment/CashOnDelivery.php`    | Built-in offline payment method logic                         |
| Other Payment Methods   | Configured payment classes (e.g., Stripe, Razorpay, PayU)    | Each implements payment flows and validations                 |

---

## 9. Important Notes and Best Practices

- Payment validations, error handling, and currency formatting are done inside corresponding payment service classes, ensuring separation of concerns.
- The cart data (including items, billing and shipping addresses, and amounts) is passed as the basis for constructing payment requests.
- The Payment facade loads enabled methods dynamically from configuration for flexibility and extensibility.
- Frontend Vue components related to payments emit flash messages for error notifications and integrate smoothly with backend APIs.
- Offline payment methods like CashOnDelivery avoid external service calls, working purely via internal order processing.

---

# References to Code

- Payment facade and methods: `packages/Webkul/Payment/src/Payment.php:1-81`  
- CashOnDelivery payment method: `packages/Webkul/Payment/src/Payment/CashOnDelivery.php:1-48`  
- PayPal SmartButton blade view (Vue component): `packages/Webkul/Paypal/src/Resources/views/checkout/onepage/paypal-smart-button.blade.php:1-113`  
- SmartButtonController for PayPal SmartButton: `packages/Webkul/Paypal/src/Http/Controllers/SmartButtonController.php:1-208`  
- Payment method dynamic instantiation by config: `packages/Webkul/Payment/src/Payment.php:27-54`  

---

# Payment Gateway Concept to Code Entity Mapping Diagram

```mermaid
flowchart TB
    subgraph "Natural Language Space"
        A[PayPal SmartButton]
        B[Stripe Payment]
        C[Razorpay Integration]
        D[PayU Integration]
        E[CashOnDelivery]
        F[MoneyTransfer]
        G[Payment Facade]
    end

    subgraph "Code Entity Space"
        A1["SmartButtonController (Webkul\\Paypal\\Http\\Controllers)"]
        A2["SmartButton Payment Class"]
        A3["paypal-smart-button.blade.php (Vue Component)"]
        B1["Stripe Payment Class (Config based)"]
        C1["Razorpay Payment Class (Config based)"]
        D1["PayU Payment Class (Config based)"]
        E1["CashOnDelivery.php (Webkul\\Payment\\Payment)"]
        F1["MoneyTransfer.php (Webkul\\Payment\\Payment)"]
        G1["Payment.php Facade"]
    end

    A --> A1
    A --> A2
    A --> A3
    B --> B1
    C --> C1
    D --> D1
    E --> E1
    F --> F1
    G --> G1

    G1 --> A2
    G1 --> B1
    G1 --> C1
    G1 --> D1
    G1 --> E1
    G1 --> F1
```

---

# Conclusion

Bagisto implements payment gateway integrations with a modular and extensible structure. The SmartButton PayPal method is the most advanced example, showing client-server cooperation with Vue frontend components and backend controllers interacting with PayPal services. Other gateways follow similar patterns via payment method classes adhering to the Payment facade contract. Built-in offline payments complete the payment ecosystem with no online API dependencies.

These integrations leverage Laravel’s service container, facades, standard controllers, and Vue components to deliver a smooth checkout experience adapting to multiple payment methods seamlessly.

---

# Sources

- `packages/Webkul/Payment/src/Payment.php:1-81`  
- `packages/Webkul/Payment/src/Payment/CashOnDelivery.php:1-48`  
- `packages/Webkul/Paypal/src/Resources/views/checkout/onepage/paypal-smart-button.blade.php:1-113`  
- `packages/Webkul/Paypal/src/Http/Controllers/SmartButtonController.php:1-208`

---

# Page: Testing Infrastructure

# 10.6 Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/admin_playwright_tests.yml](.github/workflows/admin_playwright_tests.yml)
- [.github/workflows/shop_playwright_tests.yml](.github/workflows/shop_playwright_tests.yml)
- [config/products.php](config/products.php)
- [packages/Webkul/Admin/tests/Feature/Sales/Orders/OrdersTest.php](packages/Webkul/Admin/tests/Feature/Sales/Orders/OrdersTest.php)
- [packages/Webkul/Admin/tests/e2e-pw/locators/locator.ts](packages/Webkul/Admin/tests/e2e-pw/locators/locator.ts)
- [packages/Webkul/Admin/tests/e2e-pw/pages/acl.ts](packages/Webkul/Admin/tests/e2e-pw/pages/acl.ts)
- [packages/Webkul/Admin/tests/e2e-pw/playwright.config.ts](packages/Webkul/Admin/tests/e2e-pw/playwright.config.ts)
- [packages/Webkul/Admin/tests/e2e-pw/setup.ts](packages/Webkul/Admin/tests/e2e-pw/setup.ts)
- [packages/Webkul/Admin/tests/e2e-pw/tests/auth.spec.ts](packages/Webkul/Admin/tests/e2e-pw/tests/auth.spec.ts)
- [packages/Webkul/Admin/tests/e2e-pw/tests/catalog/attribute-families.spec.ts](packages/Webkul/Admin/tests/e2e-pw/tests/catalog/attribute-families.spec.ts)
- [packages/Webkul/Admin/tests/e2e-pw/tests/catalog/attributes.spec.ts](packages/Webkul/Admin/tests/e2e-pw/tests/catalog/attributes.spec.ts)
- [packages/Webkul/Admin/tests/e2e-pw/tests/catalog/categories.spec.ts](packages/Webkul/Admin/tests/e2e-pw/tests/catalog/categories.spec.ts)
- [packages/Webkul/Admin/tests/e2e-pw/tests/catalog/products.spec.ts](packages/Webkul/Admin/tests/e2e-pw/tests/catalog/products.spec.ts)
- [packages/Webkul/Admin/tests/e2e-pw/tests/cms.spec.ts](packages/Webkul/Admin/tests/e2e-pw/tests/cms.spec.ts)
- [packages/Webkul/Admin/tests/e2e-pw/tests/configuration/customer/google-captcha.spec.ts](packages/Webkul/Admin/tests/e2e-pw/tests/configuration/customer/google-captcha.spec.ts)
- [packages/Webkul/Admin/tests/e2e-pw/tests/configuration/general/design.spec.ts](packages/Webkul/Admin/tests/e2e-pw/tests/configuration/general/design.spec.ts)
- [packages/Webkul/Admin/tests/e2e-pw/tests/configuration/general/gdpr.spec.ts](packages/Webkul/Admin/tests/e2e-pw/tests/configuration/general/gdpr.spec.ts)
- [packages/Webkul/Admin/tests/e2e-pw/tests/configuration/general/sitemap.spec.ts](packages/Webkul/Admin/tests/e2e-pw/tests/configuration/general/sitemap.spec.ts)
- [packages/Webkul/Admin/tests/e2e-pw/tests/configuration/sales/checkout.spec.ts](packages/Webkul/Admin/tests/e2e-pw/tests/configuration/sales/checkout.spec.ts)
- [packages/Webkul/Admin/tests/e2e-pw/tests/configuration/sales/invoice-settings.spec.ts](packages/Webkul/Admin/tests/e2e-pw/tests/configuration/sales/invoice-settings.spec.ts)
- [packages/Webkul/Admin/tests/e2e-pw/tests/customers/customers.spec.ts](packages/Webkul/Admin/tests/e2e-pw/tests/customers/customers.spec.ts)
- [packages/Webkul/Admin/tests/e2e-pw/tests/customers/gdpr-request.spec.ts](packages/Webkul/Admin/tests/e2e-pw/tests/customers/gdpr-request.spec.ts)
- [packages/Webkul/Admin/tests/e2e-pw/tests/customers/groups.spec.ts](packages/Webkul/Admin/tests/e2e-pw/tests/customers/groups.spec.ts)
- [packages/Webkul/Admin/tests/e2e-pw/tests/customers/reviews.spec.ts](packages/Webkul/Admin/tests/e2e-pw/tests/customers/reviews.spec.ts)
- [packages/Webkul/Admin/tests/e2e-pw/tests/marketing/communications.spec.ts](packages/Webkul/Admin/tests/e2e-pw/tests/marketing/communications.spec.ts)
- [packages/Webkul/Admin/tests/e2e-pw/tests/marketing/promotions.spec.ts](packages/Webkul/Admin/tests/e2e-pw/tests/marketing/promotions.spec.ts)
- [packages/Webkul/Admin/tests/e2e-pw/tests/marketing/search-seo.spec.ts](packages/Webkul/Admin/tests/e2e-pw/tests/marketing/search-seo.spec.ts)
- [packages/Webkul/Admin/tests/e2e-pw/tests/sales.spec.ts](packages/Webkul/Admin/tests/e2e-pw/tests/sales.spec.ts)
- [packages/Webkul/Admin/tests/e2e-pw/tests/settings/acl/catalog-acl.spec.ts](packages/Webkul/Admin/tests/e2e-pw/tests/settings/acl/catalog-acl.spec.ts)
- [packages/Webkul/Admin/tests/e2e-pw/tests/settings/acl/cms-acl.spec.ts](packages/Webkul/Admin/tests/e2e-pw/tests/settings/acl/cms-acl.spec.ts)
- [packages/Webkul/Admin/tests/e2e-pw/tests/settings/acl/configuration-acl.spec.ts](packages/Webkul/Admin/tests/e2e-pw/tests/settings/acl/configuration-acl.spec.ts)
- [packages/Webkul/Admin/tests/e2e-pw/tests/settings/acl/customer-acl.spec.ts](packages/Webkul/Admin/tests/e2e-pw/tests/settings/acl/customer-acl.spec.ts)
- [packages/Webkul/Admin/tests/e2e-pw/tests/settings/acl/marketing-acl.spec.ts](packages/Webkul/Admin/tests/e2e-pw/tests/settings/acl/marketing-acl.spec.ts)
- [packages/Webkul/Admin/tests/e2e-pw/tests/settings/acl/reporting-acl.spec.ts](packages/Webkul/Admin/tests/e2e-pw/tests/settings/acl/reporting-acl.spec.ts)
- [packages/Webkul/Admin/tests/e2e-pw/tests/settings/acl/sales-acl.spec.ts](packages/Webkul/Admin/tests/e2e-pw/tests/settings/acl/sales-acl.spec.ts)
- [packages/Webkul/Admin/tests/e2e-pw/tests/settings/acl/settings-acl.spec.ts](packages/Webkul/Admin/tests/e2e-pw/tests/settings/acl/settings-acl.spec.ts)
- [packages/Webkul/Admin/tests/e2e-pw/tests/settings/channels.spec.ts](packages/Webkul/Admin/tests/e2e-pw/tests/settings/channels.spec.ts)
- [packages/Webkul/Admin/tests/e2e-pw/tests/settings/currencies.spec.ts](packages/Webkul/Admin/tests/e2e-pw/tests/settings/currencies.spec.ts)
- [packages/Webkul/Admin/tests/e2e-pw/tests/settings/roles.spec.ts](packages/Webkul/Admin/tests/e2e-pw/tests/settings/roles.spec.ts)
- [packages/Webkul/Admin/tests/e2e-pw/tests/settings/taxes.spec.ts](packages/Webkul/Admin/tests/e2e-pw/tests/settings/taxes.spec.ts)
- [packages/Webkul/Admin/tests/e2e-pw/utils/admin.ts](packages/Webkul/Admin/tests/e2e-pw/utils/admin.ts)
- [packages/Webkul/Admin/tests/e2e-pw/utils/customer.ts](packages/Webkul/Admin/tests/e2e-pw/utils/customer.ts)
- [packages/Webkul/Admin/tests/e2e-pw/utils/faker.ts](packages/Webkul/Admin/tests/e2e-pw/utils/faker.ts)
- [packages/Webkul/Admin/tests/e2e-pw/utils/gdpr.ts](packages/Webkul/Admin/tests/e2e-pw/utils/gdpr.ts)
- [packages/Webkul/Admin/tests/e2e-pw/utils/tinymce.ts](packages/Webkul/Admin/tests/e2e-pw/utils/tinymce.ts)
- [packages/Webkul/Sales/src/Transformers/OrderResource.php](packages/Webkul/Sales/src/Transformers/OrderResource.php)
- [packages/Webkul/Shop/tests/Concerns/ShopTestBench.php](packages/Webkul/Shop/tests/Concerns/ShopTestBench.php)
- [packages/Webkul/Shop/tests/Feature/Checkout/CartTest.php](packages/Webkul/Shop/tests/Feature/Checkout/CartTest.php)
- [packages/Webkul/Shop/tests/Feature/Checkout/CheckoutTest.php](packages/Webkul/Shop/tests/Feature/Checkout/CheckoutTest.php)
- [packages/Webkul/Shop/tests/Feature/Customers/OrdersTest.php](packages/Webkul/Shop/tests/Feature/Customers/OrdersTest.php)
- [packages/Webkul/Shop/tests/Feature/Product/Prices/BundleTest.php](packages/Webkul/Shop/tests/Feature/Product/Prices/BundleTest.php)
- [packages/Webkul/Shop/tests/Feature/Product/Prices/ConfigurableTest.php](packages/Webkul/Shop/tests/Feature/Product/Prices/ConfigurableTest.php)
- [packages/Webkul/Shop/tests/Feature/Product/Prices/DownloadableTest.php](packages/Webkul/Shop/tests/Feature/Product/Prices/DownloadableTest.php)
- [packages/Webkul/Shop/tests/Feature/Product/Prices/GroupedTest.php](packages/Webkul/Shop/tests/Feature/Product/Prices/GroupedTest.php)
- [packages/Webkul/Shop/tests/Feature/Product/Prices/SimpleTest.php](packages/Webkul/Shop/tests/Feature/Product/Prices/SimpleTest.php)
- [packages/Webkul/Shop/tests/Feature/Product/Prices/VirtualTest.php](packages/Webkul/Shop/tests/Feature/Product/Prices/VirtualTest.php)
- [packages/Webkul/Shop/tests/e2e-pw/locators/locator.ts](packages/Webkul/Shop/tests/e2e-pw/locators/locator.ts)
- [packages/Webkul/Shop/tests/e2e-pw/pages/checkout-flow.ts](packages/Webkul/Shop/tests/e2e-pw/pages/checkout-flow.ts)
- [packages/Webkul/Shop/tests/e2e-pw/pages/multiple-checkout.ts](packages/Webkul/Shop/tests/e2e-pw/pages/multiple-checkout.ts)
- [packages/Webkul/Shop/tests/e2e-pw/pages/product.ts](packages/Webkul/Shop/tests/e2e-pw/pages/product.ts)
- [packages/Webkul/Shop/tests/e2e-pw/pages/rma.ts](packages/Webkul/Shop/tests/e2e-pw/pages/rma.ts)
- [packages/Webkul/Shop/tests/e2e-pw/pages/rules.ts](packages/Webkul/Shop/tests/e2e-pw/pages/rules.ts)
- [packages/Webkul/Shop/tests/e2e-pw/playwright.config.ts](packages/Webkul/Shop/tests/e2e-pw/playwright.config.ts)
- [packages/Webkul/Shop/tests/e2e-pw/setup.ts](packages/Webkul/Shop/tests/e2e-pw/setup.ts)
- [packages/Webkul/Shop/tests/e2e-pw/tests/auth.spec.ts](packages/Webkul/Shop/tests/e2e-pw/tests/auth.spec.ts)
- [packages/Webkul/Shop/tests/e2e-pw/tests/cart.spec.ts](packages/Webkul/Shop/tests/e2e-pw/tests/cart.spec.ts)
- [packages/Webkul/Shop/tests/e2e-pw/tests/checkout/booking-checkout.spec.ts](packages/Webkul/Shop/tests/e2e-pw/tests/checkout/booking-checkout.spec.ts)
- [packages/Webkul/Shop/tests/e2e-pw/tests/checkout/bundle-checkout.spec.ts](packages/Webkul/Shop/tests/e2e-pw/tests/checkout/bundle-checkout.spec.ts)
- [packages/Webkul/Shop/tests/e2e-pw/tests/checkout/combination-product-checkout.spec.ts](packages/Webkul/Shop/tests/e2e-pw/tests/checkout/combination-product-checkout.spec.ts)
- [packages/Webkul/Shop/tests/e2e-pw/tests/checkout/configurable-checkout.spec.ts](packages/Webkul/Shop/tests/e2e-pw/tests/checkout/configurable-checkout.spec.ts)
- [packages/Webkul/Shop/tests/e2e-pw/tests/checkout/downloadable-checkout.spec.ts](packages/Webkul/Shop/tests/e2e-pw/tests/checkout/downloadable-checkout.spec.ts)
- [packages/Webkul/Shop/tests/e2e-pw/tests/checkout/group-checkout.spec.ts](packages/Webkul/Shop/tests/e2e-pw/tests/checkout/group-checkout.spec.ts)
- [packages/Webkul/Shop/tests/e2e-pw/tests/checkout/simple-checkout.spec.ts](packages/Webkul/Shop/tests/e2e-pw/tests/checkout/simple-checkout.spec.ts)
- [packages/Webkul/Shop/tests/e2e-pw/tests/checkout/virtual-checkout.spec.ts](packages/Webkul/Shop/tests/e2e-pw/tests/checkout/virtual-checkout.spec.ts)
- [packages/Webkul/Shop/tests/e2e-pw/tests/compare.spec.ts](packages/Webkul/Shop/tests/e2e-pw/tests/compare.spec.ts)
- [packages/Webkul/Shop/tests/e2e-pw/tests/customer.spec.ts](packages/Webkul/Shop/tests/e2e-pw/tests/customer.spec.ts)
- [packages/Webkul/Shop/tests/e2e-pw/tests/filter.spec.ts](packages/Webkul/Shop/tests/e2e-pw/tests/filter.spec.ts)
- [packages/Webkul/Shop/tests/e2e-pw/tests/promotion/cart-rules/product-attributes/category.spec.ts](packages/Webkul/Shop/tests/e2e-pw/tests/promotion/cart-rules/product-attributes/category.spec.ts)
- [packages/Webkul/Shop/tests/e2e-pw/tests/promotion/catalog-rules/product-attributes/categories.spec.ts](packages/Webkul/Shop/tests/e2e-pw/tests/promotion/catalog-rules/product-attributes/categories.spec.ts)
- [packages/Webkul/Shop/tests/e2e-pw/tests/promotion/catalog-rules/product-attributes/size.spec.ts](packages/Webkul/Shop/tests/e2e-pw/tests/promotion/catalog-rules/product-attributes/size.spec.ts)
- [packages/Webkul/Shop/tests/e2e-pw/tests/review.spec.ts](packages/Webkul/Shop/tests/e2e-pw/tests/review.spec.ts)
- [packages/Webkul/Shop/tests/e2e-pw/tests/rma.spec.ts](packages/Webkul/Shop/tests/e2e-pw/tests/rma.spec.ts)
- [packages/Webkul/Shop/tests/e2e-pw/tests/search.spec.ts](packages/Webkul/Shop/tests/e2e-pw/tests/search.spec.ts)
- [packages/Webkul/Shop/tests/e2e-pw/tests/wishlist.spec.ts](packages/Webkul/Shop/tests/e2e-pw/tests/wishlist.spec.ts)
- [packages/Webkul/Shop/tests/e2e-pw/utils/customer.ts](packages/Webkul/Shop/tests/e2e-pw/utils/customer.ts)
- [packages/Webkul/Shop/tests/e2e-pw/utils/faker.ts](packages/Webkul/Shop/tests/e2e-pw/utils/faker.ts)
- [packages/Webkul/Shop/tests/e2e-pw/utils/order.ts](packages/Webkul/Shop/tests/e2e-pw/utils/order.ts)

</details>



This section details the comprehensive test infrastructure and patterns used in the Bagisto codebase. It covers automated test frameworks, end-to-end (e2e) testing, functional tests, test data factories, test utilities, concerns for the Shop package, and the continuous integration/continuous deployment (CI/CD) workflows specifically related to testing.

---

## 10.6.1 Purpose and Scope

Testing Bagisto involves multiple layers:

- Unit and feature tests primarily developed with Pest and PHPUnit.
- Functional tests utilizing Codeception.
- End-to-end (e2e) UI tests powered by Playwright, targeting both Admin and Shop frontends.
- Usage of factories and test helpers for test data generation and manipulation.
- Testing scaffolding and traits provided by ShopTestBench to ease testing across the Shop layer.
- Integration of all these test flows into CI/CD pipelines enabled by GitHub Actions workflows.

This multi-tiered test infrastructure ensures code quality, system integrity, and regression prevention for the evolving Bagisto platform.

---

## 10.6.2 Pest and PHPUnit Feature Tests

### Overview

Bagisto uses PestPHP as the expressive testing framework layered over PHPUnit for feature and unit tests, mainly covering backend logic within the Shop and Admin packages.

- Tests use Laravel model factories extensively for generating test data, including products, carts, customers, orders, etc.
- Assertions leverage Pest's fluent syntax and helper functions.

### Example Feature Test: CheckoutTest.php

- Located in `packages/Webkul/Shop/tests/Feature/Checkout/CheckoutTest.php`.
- Tests validate checkout-related workflows, e.g., storing guest and customer billing/shipping addresses with JSON API requests using Pest's `postJson()`.
- Use of model factories like `CartItem::factory()`, `Cart::factory()`, and product data generated via a custom `ProductFaker`.
- Contains robust validation assertions that confirm the server responds correctly to missing data or incorrect input.
- Examples include asserting validation errors on required billing fields and ensuring the shipping address replicates from billing when specified.

```php
postJson(route('shop.checkout.onepage.addresses.store'), [
  'shipping' => [],
  'billing' => [],
])
    ->assertJsonValidationErrorFor('billing.first_name')
    ->assertJsonValidationErrorFor('billing.last_name')
    // ... other fields
    ->assertUnprocessable();
```

### Data Generation

- Uses a custom `ProductFaker` utility which seeds products with attributes altered programmatically.
- Facilitates complex attribute setup for products in tests, supporting all product types.

### Summary

Pest/PHPUnit tests provide low-to-medium level coverage focusing on backend features, validation rules, and API responses.

---

## 10.6.3 Playwright End-to-End Tests (Admin & Shop)

### Overview

Bagisto employs the Playwright testing framework for e2e UI testing on both the Admin panel and Shop frontend to verify full user workflows.

- Playwright tests are written in TypeScript/JavaScript.
- Tests launch browser sessions headlessly or with UI for simulating user interactions.
- The testing folder follows the structure in:
  - Admin: `packages/Webkul/Admin/tests/e2e-pw/tests/`
  - Shop: `packages/Webkul/Shop/tests/e2e-pw/tests/`

### Key Components

- **Pages and Locators**: Common UI elements are abstracted in page object files like `pages/product.ts` and locators in `locators/locator.ts`.
- **Faker Utilities**: Functions like `generateSKU()`, `generateName()`, and `generateDescription()` provide realistic random data for form filling.
- **Common Flows**: Product creation, cart operations, checkout, ACL role management, and RMA (Return Merchandise Authorization) workflows have dedicated test cases.
- **Assertions and Waiting**: Tests use `expect()` and selectors with `waitForSelector()` to ensure actions are completed and UI states are stable.

### Example: Admin Product Creation Flow

- The `catalog/products.spec.ts` and related files orchestrate tests that:
  1. Navigate to Admin product list.
  2. Open "Create Product" modal.
  3. Select product type and attribute family.
  4. Fill product details (name, SKU, description).
  5. Save product and verify success toast messages.
  6. Check product presence in the product list after creation.

- The Playwright-based ProductCreation class (`pages/product.ts`) encapsulates detailed action methods for different product types.

### Playwright Configuration

- The configuration file `packages/Webkul/Admin/tests/e2e-pw/playwright.config.ts` specifies:
  - Test directory.
  - Browser/device profiles (Desktop Chrome).
  - Timeout and retry settings.
  - Output directories for screenshots, videos, and trace artifacts.
  - Base URLs and environment variable loading via dotenv.

---

## 10.6.4 Codeception Functional Tests

- Bagisto uses Codeception for functional tests, which run scenarios simulating users interacting with HTTP layers but not requiring full browsers.
- These tests test controllers, form submissions, routes, and database state changes.
- Codeception is configured to provide fast feedback on critical functionality without the overhead of UI automation.

---

## 10.6.5 Test Factories and Data Seeding

### Laravel Factories

- Model factories are defined with Laravel's factory classes, e.g., `CartItem::factory()`, `Cart::factory()`, `Customer::factory()`.
- These factories enable quick, consistent creation of test data with base attributes; can be customized by test cases.
- The `ProductFaker` (custom helper) adds an extra layer to create products with dynamic attributes and complex configurations for tests.

### Helper Utilities

- Faker utilities generate realistic random strings, dates, numbers, and emails to make tests more robust.
- Tinymce filling helpers are used for inputting rich content in e2e tests.

---

## 10.6.6 ShopTestBench Testing Concern

- The Shop package includes a `ShopTestBench` trait that bundles several common test utilities and setup routines.
- Provides helpers for authenticating customers, preparing database data, and setting application states relevant to Shop features.
- Reduces boilerplate code in test classes by consolidating common initialization.

---

## 10.6.7 Continuous Integration (CI/CD) Workflows for Testing

Bagisto employs GitHub Actions to automate running tests on every push or pull request:

### Admin Playwright Tests Workflow

- Found in `.github/workflows/admin_playwright_tests.yml`.
- Workflow steps:
  - Checkout code.
  - Set up PHP with required extensions.
  - Set up Node.js and install Playwright dependencies.
  - Configure environment and `.env` settings for database connections.
  - Run Bagisto installer and seed essential data.
  - Start Laravel development server.
  - Execute Playwright tests in parallel shards for efficiency.
  - Archive and upload test reports and logs as artifacts.

### Shop Playwright Tests

- A similar workflow is defined under `.github/workflows/shop_playwright_tests.yml` (not shown in full here) for Shop e2e tests.

These workflows enforce automated testing across major components, improving code quality and preventing regressions.

---

## Diagrams

### Diagram 1: Testing Frameworks & Data Flow in Bagisto

```mermaid
graph LR
  PL(Pest & PHPUnit Feature Tests) -->|Uses| Factories[Laravel Model Factories]
  PL -->|Validates| Backend[Backend Application Logic]
  FC(Codeception Functional Tests) -->|Interacts via HTTP| Backend
  PW(Playwright E2E Tests) -->|Automates Browser UI| AdminUI[Admin UI]
  PW -->|Automates Browser UI| ShopUI[Shop UI]
  Factories -->|Generate| Database[Database]
  Backend -->|Reads/Writes| Database
  PL --> CI[CI/CD Workflows]
  FC --> CI
  PW --> CI
```

### Diagram 2: Playwright E2E Test Logical Flow for Admin Product Creation

```mermaid
sequenceDiagram
  participant Test as Playwright Test Script
  participant AdminPage as Admin Browser Page
  participant Backend as Bagisto Backend Server

  Test->>AdminPage: Navigate to "admin/catalog/products"
  AdminPage->>AdminPage: Wait for "Create Product" button visible
  Test->>AdminPage: Click "Create Product" button
  AdminPage->>Backend: Submit new product type and attribute family
  Backend-->>AdminPage: Redirect to edit product page
  Test->>AdminPage: Fill product details (name, SKU, description, price, etc.)
  Test->>AdminPage: Click "Save Product"
  AdminPage->>Backend: Save product data
  Backend-->>AdminPage: Respond success, reload product list
  Test->>AdminPage: Verify success message and product presence in list
```

---

## Summary

Bagisto's testing infrastructure is a carefully integrated system combining:

- **Pest/PHPUnit** for backend feature and unit tests,
- **Playwright** for robust end-to-end user interaction testing on Admin and Shop frontends,
- **Codeception** for functional HTTP-level scenarios,
- **Laravel model factories and Faker** for consistent test data creation,
- **ShopTestBench concerns** to ease Shop-layer testing,
- and tightly integrated **CI/CD workflows** to automate testing continuously.

This infrastructure supports development agility, confidence in code changes, and ensuring that both UI and backend components operate correctly through all supported Bagisto functionalities.

---

## Sources

- `packages/Webkul/Shop/tests/Feature/Checkout/CheckoutTest.php`  
- `packages/Webkul/Admin/tests/e2e-pw/tests/catalog/products.spec.ts`  
- `packages/Webkul/Admin/tests/e2e-pw/tests/sales.spec.ts`  
- `packages/Webkul/Admin/tests/e2e-pw/playwright.config.ts`  
- `packages/Webkul/Shop/tests/e2e-pw/pages/product.ts`  
- `.github/workflows/admin_playwright_tests.yml`  
- `packages/Webkul/Shop/tests/Concerns/ShopTestBench.php`

---

# Page: Installation and Deployment

# Installation and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Installer/src/Console/Commands/Installer.php](packages/Webkul/Installer/src/Console/Commands/Installer.php)
- [packages/Webkul/Installer/src/Database/Seeders/Core/CurrencyTableSeeder.php](packages/Webkul/Installer/src/Database/Seeders/Core/CurrencyTableSeeder.php)
- [packages/Webkul/Installer/src/Helpers/DatabaseManager.php](packages/Webkul/Installer/src/Helpers/DatabaseManager.php)
- [packages/Webkul/Installer/src/Helpers/EnvironmentManager.php](packages/Webkul/Installer/src/Helpers/EnvironmentManager.php)
- [packages/Webkul/Installer/src/Http/Controllers/InstallerController.php](packages/Webkul/Installer/src/Http/Controllers/InstallerController.php)
- [packages/Webkul/Installer/src/Http/Middleware/CanInstall.php](packages/Webkul/Installer/src/Http/Middleware/CanInstall.php)
- [packages/Webkul/Installer/src/Resources/assets/css/app.css](packages/Webkul/Installer/src/Resources/assets/css/app.css)
- [packages/Webkul/Installer/src/Resources/assets/images/installer/favicon.ico](packages/Webkul/Installer/src/Resources/assets/images/installer/favicon.ico)
- [packages/Webkul/Installer/src/Resources/assets/js/app.js](packages/Webkul/Installer/src/Resources/assets/js/app.js)
- [packages/Webkul/Installer/src/Resources/lang/en/app.php](packages/Webkul/Installer/src/Resources/lang/en/app.php)
- [packages/Webkul/Installer/src/Resources/views/components/form/control-group/control.blade.php](packages/Webkul/Installer/src/Resources/views/components/form/control-group/control.blade.php)
- [packages/Webkul/Installer/src/Resources/views/components/form/control-group/label.blade.php](packages/Webkul/Installer/src/Resources/views/components/form/control-group/label.blade.php)
- [packages/Webkul/Installer/src/Resources/views/components/form/index.blade.php](packages/Webkul/Installer/src/Resources/views/components/form/index.blade.php)
- [packages/Webkul/Installer/src/Resources/views/installer/index.blade.php](packages/Webkul/Installer/src/Resources/views/installer/index.blade.php)
- [packages/Webkul/Installer/src/Routes/web.php](packages/Webkul/Installer/src/Routes/web.php)
- [packages/Webkul/Installer/tailwind.config.js](packages/Webkul/Installer/tailwind.config.js)
- [packages/Webkul/Installer/tests/Feature/InstallerSecurityTest.php](packages/Webkul/Installer/tests/Feature/InstallerSecurityTest.php)
- [packages/Webkul/Installer/tests/InstallerTestCase.php](packages/Webkul/Installer/tests/InstallerTestCase.php)
- [public/index.php](public/index.php)
- [public/themes/installer/default/build/manifest.json](public/themes/installer/default/build/manifest.json)
- [storage/.gitignore](storage/.gitignore)

</details>



This section provides a high-level overview of the installation and deployment processes in Bagisto. It covers the installation wizard, environment configuration, database setup and seeding, and deployment considerations. For detailed technical instructions and code references, see the linked child pages on the Installation Wizard and MagicAI Integration.

---

## Purpose and Scope

The installation and deployment phase is critical to prepare Bagisto for production or development use. It involves:

- Configuring environment settings such as app name, URL, locale, timezone, and database credentials.
- Running database migrations and seeding initial data required for the platform to function.
- Creating administrator user credentials.
- Linking storage directories and optimizing caches for production readiness.

Bagisto offers both web-based and CLI installation methods. Additionally, deployment best practices ensure the environment remains secure and performant after installation.

---

## Installation Wizard

The primary entry point for installation is the Installation Wizard, which can be accessed through a user-friendly web interface or via Artisan CLI commands.

The wizard orchestrates several key steps:

- **Environment File Setup**: It copies `.env.example` to `.env` if missing, then interacts with the user to collect app and database configuration details. This includes app name, URL, timezone, default locale, currency, and DB connection info.
- **Environment Variable Management**: Using the `EnvironmentManager` helper, the gathered values are written and updated in the `.env` file. Temporary application configuration is reloaded for immediate availability.
- **Database Migration**: The database is prepared with schema migrations using Laravel's migration commands. The database is wiped clean before fresh migration to ensure consistency, especially when table prefixes are used.
- **Database Seeding**: Basic platform data is seeded using the `DatabaseManager` helper. This includes locales, currencies, channels, and default CMS pages essential for a kickstart.
- **Admin User**: The installation optionally creates an administrator user with credentials prompted from the user or uses default values.
- **Storage Linking and Cache Optimization**: Creates symbolic links for storage and runs cache clearing and optimization commands to complete the setup.

The web installer is implemented by the `InstallerController` serving views and API endpoints. It works together with the `Installer` console command which can perform similar operations in CLI mode with optional interactive prompts.

Middleware like `CanInstall` protects installation routes, redirecting users appropriately if the application is already installed or not yet installed.

For more details on the web and CLI installer implementations, environment handling, and database management, see [Installation Wizard](#11.1).

### Installer Components Overview

```mermaid
flowchart TD
    A["User"]
    subgraph InstallerWeb
        B["InstallerController"]
        C["EnvironmentManager"]
        D["DatabaseManager"]
        E["Views & Vue Frontend"]
    end

    subgraph InstallerCLI
        F["Installer Command (bagisto:install)"]
        C
        D
    end

    A -->|HTTP Requests| B
    B -->|API Calls| C
    B -->|API Calls| D
    B --> E
    A -->|CLI| F
    F --> C
    F --> D

    style InstallerWeb stroke-width:1px,stroke-dasharray: 5 5;
    style InstallerCLI stroke-width:1px,stroke-dasharray: 5 5;

```

Sources:  
- `packages/Webkul/Installer/src/Http/Controllers/InstallerController.php:12-165`  
- `packages/Webkul/Installer/src/Console/Commands/Installer.php:20-234`  
- `packages/Webkul/Installer/src/Helpers/EnvironmentManager.php:3-174`  
- `packages/Webkul/Installer/src/Helpers/DatabaseManager.php:3-168`  
- `packages/Webkul/Installer/src/Http/Middleware/CanInstall.php:3-61`  

---

## Environment Setup

Bagisto relies on Laravel's standard `.env` environment file to store configuration parameters at install time. The installer handles creation and updating of the `.env` file.

Key environment variables configured include:

| Variable         | Purpose                                 |
|------------------|-----------------------------------------|
| `APP_NAME`       | Name of the application/store           |
| `APP_URL`        | Base URL for the application             |
| `APP_TIMEZONE`   | Application timezone                     |
| `APP_LOCALE`     | Default language locale                  |
| `APP_CURRENCY`   | Default currency for pricing            |
| `DB_CONNECTION`  | Database driver (e.g., mysql)            |
| `DB_HOST`        | Database host                           |
| `DB_PORT`        | Database port                           |
| `DB_DATABASE`    | Database name                           |
| `DB_USERNAME`    | Database username                       |
| `DB_PASSWORD`    | Database password                       |

The `EnvironmentManager` class manages reading, updating, and generating this `.env` file, automatically reloading Laravel's config cache and database connections for immediate use during installation steps.

Sources:  
- `packages/Webkul/Installer/src/Helpers/EnvironmentManager.php:3-174`  
- `packages/Webkul/Installer/src/Console/Commands/Installer.php:20-234`

---

## Database Migration and Seeding

The installation process requires the database schema to be migrated to the latest structure, and data seeded for core functionality.

### Migration

- The `db:wipe` command is called first to clear all tables, ensuring a clean slate especially when table prefixes are used.
- Then `migrate:fresh` is executed to apply all migrations.

### Seeding

Using `DatabaseManager::seed()`, the system seeds initial data such as:

- Currencies, locales, and channels.
- CMS pages like About Us, Contact, Terms and Conditions, and Policies.
- Basic product and attribute data required for initial operations.

Optionally, sample products can be seeded later for demonstration.

### Admin User Creation

After migration and seeding, the installer can create an admin user in the `admins` table. It accepts user-provided credentials or falls back to default values (`name=Admin`, `email=admin@example.com`, `password=admin123`).

Sources:  
- `packages/Webkul/Installer/src/Helpers/DatabaseManager.php:3-168`  
- `packages/Webkul/Installer/src/Console/Commands/Installer.php:180-234`  
- `packages/Webkul/Installer/src/Http/Controllers/InstallerController.php:40-165`

---

## Deployment Considerations

After installation, several considerations ensure Bagisto runs efficiently and securely:

- **Storage Link**: The `storage:link` Artisan command creates symbolic links between the storage and public directories for accessing uploaded files.
- **Cache Clear and Optimize**: `optimize:clear` cleans up any cached configuration, routes, and compiled files to avoid stale state issues.
- **Installation Lock**: A file named `installed` is placed in storage to prevent re-running the installation unless intentionally removed.
- **Middleware Protection**: Middleware `CanInstall` guards installation URLs; redirects users to shop or installer depending on install state.
- **Environment Security**: The `.env` file should have correct permissions so it's not publicly accessible.
- **GitHub Star Prompt**: Installer optionally prompts users to star the Bagisto repo on GitHub for community support (can be skipped).

---

## System Interaction Diagram: Installation Flow and Code Entities

```mermaid
flowchart TD
    InstallerUser["User"]
    WebRoutes["Route: installer.index, installer.run_migration, ..."]
    Middleware["Middleware: CanInstall"]
    InstallerCtrl["InstallerController"]
    EnvManager["EnvironmentManager"]
    DbManager["DatabaseManager"]
    LaravelArtisan["Artisan Commands<br/>(migrate, storage:link, optimize:clear)"]
    Views["View: installer::installer.index<br>Vue frontend app.js"]

    InstallerUser --> WebRoutes
    WebRoutes --> Middleware
    Middleware --> InstallerCtrl
    InstallerCtrl --> EnvManager
    InstallerCtrl --> DbManager
    InstallerCtrl --> Views
    EnvManager --> LaravelArtisan
    DbManager --> LaravelArtisan
```

This diagram bridges natural language interaction — the user accessing installation pages and APIs — with key code classes and routes:

- `InstallerController` orchestrates web requests.
- `EnvironmentManager` handles `.env` management.
- `DatabaseManager` controls migrations and seeding.
- Middleware guards routes based on installed status.

Sources:  
- `packages/Webkul/Installer/src/Routes/web.php:3-31`  
- `packages/Webkul/Installer/src/Http/Middleware/CanInstall.php:3-61`  
- `packages/Webkul/Installer/src/Http/Controllers/InstallerController.php:12-165`  
- `packages/Webkul/Installer/src/Helpers/EnvironmentManager.php:3-174`  
- `packages/Webkul/Installer/src/Helpers/DatabaseManager.php:3-168`

---

## Related Topics

- For an in-depth guide on interacting with the installation wizard via web UI and CLI, managing environment variables, running migrations and seeders, and creating admin user accounts, see the **[Installation Wizard](#11.1)** page.
- To learn about integrating MagicAI capabilities into installation success messages and admin forms, see the **[MagicAI Integration](#11.2)** page.

---

This concludes the high-level overview of the Bagisto installation and deployment lifecycle. Proper execution of these steps ensures a fully functional platform ready for customization and scaling. For detailed implementation and configuration, refer to the child pages as linked above.

---

# Page: Installation Wizard

# Installation Wizard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Core/src/Console/Commands/BagistoVersion.php](packages/Webkul/Core/src/Console/Commands/BagistoVersion.php)
- [packages/Webkul/Installer/src/Console/Commands/Installer.php](packages/Webkul/Installer/src/Console/Commands/Installer.php)
- [packages/Webkul/Installer/src/Database/Seeders/Core/CurrencyTableSeeder.php](packages/Webkul/Installer/src/Database/Seeders/Core/CurrencyTableSeeder.php)
- [packages/Webkul/Installer/src/Helpers/DatabaseManager.php](packages/Webkul/Installer/src/Helpers/DatabaseManager.php)
- [packages/Webkul/Installer/src/Helpers/EnvironmentManager.php](packages/Webkul/Installer/src/Helpers/EnvironmentManager.php)
- [packages/Webkul/Installer/src/Http/Controllers/InstallerController.php](packages/Webkul/Installer/src/Http/Controllers/InstallerController.php)
- [packages/Webkul/Installer/src/Http/Middleware/CanInstall.php](packages/Webkul/Installer/src/Http/Middleware/CanInstall.php)
- [packages/Webkul/Installer/src/Resources/assets/css/app.css](packages/Webkul/Installer/src/Resources/assets/css/app.css)
- [packages/Webkul/Installer/src/Resources/assets/images/installer/favicon.ico](packages/Webkul/Installer/src/Resources/assets/images/installer/favicon.ico)
- [packages/Webkul/Installer/src/Resources/assets/js/app.js](packages/Webkul/Installer/src/Resources/assets/js/app.js)
- [packages/Webkul/Installer/src/Resources/lang/en/app.php](packages/Webkul/Installer/src/Resources/lang/en/app.php)
- [packages/Webkul/Installer/src/Resources/views/components/form/control-group/control.blade.php](packages/Webkul/Installer/src/Resources/views/components/form/control-group/control.blade.php)
- [packages/Webkul/Installer/src/Resources/views/components/form/control-group/label.blade.php](packages/Webkul/Installer/src/Resources/views/components/form/control-group/label.blade.php)
- [packages/Webkul/Installer/src/Resources/views/components/form/index.blade.php](packages/Webkul/Installer/src/Resources/views/components/form/index.blade.php)
- [packages/Webkul/Installer/src/Resources/views/installer/index.blade.php](packages/Webkul/Installer/src/Resources/views/installer/index.blade.php)
- [packages/Webkul/Installer/src/Routes/web.php](packages/Webkul/Installer/src/Routes/web.php)
- [packages/Webkul/Installer/tailwind.config.js](packages/Webkul/Installer/tailwind.config.js)
- [packages/Webkul/Installer/tests/Feature/InstallerSecurityTest.php](packages/Webkul/Installer/tests/Feature/InstallerSecurityTest.php)
- [packages/Webkul/Installer/tests/InstallerTestCase.php](packages/Webkul/Installer/tests/InstallerTestCase.php)
- [packages/Webkul/Product/src/Providers/ProductServiceProvider.php](packages/Webkul/Product/src/Providers/ProductServiceProvider.php)
- [packages/Webkul/Sitemap/src/Providers/ModuleServiceProvider.php](packages/Webkul/Sitemap/src/Providers/ModuleServiceProvider.php)
- [packages/Webkul/SocialLogin/src/Repositories/CustomerSocialAccountRepository.php](packages/Webkul/SocialLogin/src/Repositories/CustomerSocialAccountRepository.php)
- [public/index.php](public/index.php)
- [public/themes/installer/default/build/manifest.json](public/themes/installer/default/build/manifest.json)
- [storage/.gitignore](storage/.gitignore)

</details>



The Installation Wizard in Bagisto provides both a web-based and CLI-driven setup process to configure the environment, establish the database schema, and seed initial data to ready the system for use. This document covers the key components involved in the installation workflow including controllers, console commands, helpers for environment and database setup, middleware guarding the installation flow, and the Vue.js frontend for the web installer.

---

## Purpose and Scope

The Installation Wizard orchestrates the setup process for a fresh Bagisto deployment. It handles:

- Creation and configuration of the environment file (`.env`).
- Database connection verification and migration.
- Seeding of essential data like locales, currencies, and sample products.
- Admin user creation.
- Management of installer access through middleware to avoid reinstallation on an installed system.
- A modern Vue-powered frontend to guide users through the installation via a step-by-step interface.
- CLI automation support via the `bagisto:install` Artisan command.

This page details the implementation, data flow, and relationships amongst key classes and files enabling this functionality.

---

## Key Components and Their Responsibilities

### InstallerController

- Namespace: `Webkul\Installer\Http\Controllers`
- Role: Handles HTTP requests related to the web-based installer UI.
- Features:
  - Displays the installer welcome page showing PHP version and server requirements.
  - Runs database migrations and seeds via AJAX API routes.
  - Creates the administrator user.
  - Seeds sample products on demand.

**Core methods:**
- `index()`: Displays installer welcome view with server requirements and PHP version.
- `runMigration(Request $request)`: Generates `.env` based on received data, attempts DB connection, runs fresh migrations.
- `runSeeder()`: Updates environment variables and seeds the database with initial locales, currencies, and other core data.
- `seedSampleProducts()`: Seeds additional sample product data using specified locale and currency parameters.
- `createAdminUser(Request $request)`: Validates and creates admin credentials.

This controller integrates the helper classes `EnvironmentManager` and `DatabaseManager` for orchestration of environment config and DB tasks respectively.

_Sources: packages/Webkul/Installer/src/Http/Controllers/InstallerController.php [12-165]()_

---

### Installer Artisan Command (`bagisto:install`)

- Namespace: `Webkul\Installer\Console\Commands\Installer`
- Role: CLI installer command automating the installation tasks.
- Behavior:
  - Copies `.env.example` to `.env` if it does not exist.
  - Prompts for environment variable values unless skipped.
  - Generates app key.
  - Wipes and migrates database fresh.
  - Seeds core data.
  - Creates storage symlink.
  - Optionally prompts for admin user creation.
  - Clears optimization cache.
  - Optionally asks to star the GitHub repo.

**Important properties:**
- `$fillableEnvVariables`: Array of environment variables configurable.
- `$locales` and `$currencies`: Supported locales and currencies lists for setup.

The command uses the same `EnvironmentManager` and `DatabaseManager` classes as the controller. It also supports options to skip environment checks, admin creation, and GitHub star prompt.

_Sources: packages/Webkul/Installer/src/Console/Commands/Installer.php [3-235]()_

---

### EnvironmentManager Helper

- Namespace: `Webkul\Installer\Helpers\EnvironmentManager`
- Role: Manages `.env` file creation, reading, updating, and loading for temporary config.
- Key functionality:
  - Generate `.env` from `.env.example`.
  - Read and update individual or multiple environment variables in `.env`.
  - Load environment configs into Laravel’s config and database connection settings.
  - Execute commands to generate app key, create storage symlink, and optimize clear cache.

Key methods include:
- `generateEnv(array $data)` - Creates `.env` and updates variables based on input.
- `updateEnvVariable(string $key, string $value, bool $addQuotes)` - Update a single variable.
- `updateEnvVariables(array $data)` - Loop to update multiple.
- `loadEnvConfigs()` - Dynamically configures app and DB config based on `.env`.
- `generateKey()`, `storageLink()`, `optimizeClear()` - Artisan command wrappers.

_Sources: packages/Webkul/Installer/src/Helpers/EnvironmentManager.php [3-174]()_

---

### DatabaseManager Helper

- Namespace: `Webkul\Installer\Helpers\DatabaseManager`
- Role: Abstracts interaction with the database layer during installation including connection verification, migration, and seeding.
- Operations:
  - Validate if Bagisto is installed (checks `.env`, DB connection, `admins` table, and existing admin users).
  - Check database connection validity.
  - Run fresh migrations using `migrate:fresh`.
  - Seed core database data and sample product data.
  - Create the administrator user upon installation completion.

Key constants define default admin user information for automated admin creation.

_Sources: packages/Webkul/Installer/src/Helpers/DatabaseManager.php [3-169]()_

---

### CanInstall Middleware

- Namespace: `Webkul\Installer\Http\Middleware`
- Role: Guards installer routes to prevent reinstallation after Bagisto is already installed.
- Behavior:
  - Checks for the presence of the `storage/installed` marker file or verifies installation using `DatabaseManager`.
  - Redirects to shop home if already installed.
  - Redirects to installer index if the app is not yet installed but non-install routes are accessed.

This middleware enforces installation state checks, ensuring the installer UI and API are only available when installation is needed.

_Sources: packages/Webkul/Installer/src/Http/Middleware/CanInstall.php [3-60]()_

---

### Installer Vue Frontend (Resources/views/installer/index.blade.php & JS)

- A modern single-page app frontend implemented using Vue.js.
- Provides a stepwise graphical installation guide through:
  - Server requirements check.
  - Environment configuration form inputs.
  - Database migration and seeding steps.
  - Admin user creation UI.
- Uses Blade view to embed initial data lists for locales and currencies.
- The UI components use `@bagistoVite` to load compiled CSS/JS assets and provide a responsive interface with dynamic feedback.

This frontend communicates with the backend endpoints exposed by `InstallerController` API routes to trigger installation steps asynchronously.

_Sources: packages/Webkul/Installer/src/Resources/views/installer/index.blade.php [1-84347]()_

---

### Routes

- Defined in `packages/Webkul/Installer/src/Routes/web.php`
- Middleware stack includes `installer_file_session`, `web`, and `installer_locale`
- Group routes for:
  - Installer UI (`GET /install` mapped to `InstallerController@index`)
  - Installer API (`POST /install/api/...`) enabling:
    - `run-migration`
    - `run-seeder`
    - `seed-sample-products`
    - `create-admin-user`

These routes interface the frontend installer with backend logic.

_Sources: packages/Webkul/Installer/src/Routes/web.php [1-31]()_

---

## Installation Workflow Data Flow

```mermaid
flowchart TD
    CLI_Command[bagisto:install CLI command]
    Web_UI[Installer Vue.js Web UI] 
    Env_Manager[EnvironmentManager Helper]
    DB_Manager[DatabaseManager Helper]
    Installer_Controller[InstallerController HTTP API]
    Middleware_CanInstall[CanInstall Middleware]
    Routes[Installer Routes (web.php)]
    Storage_File["storage/installed" Marker File]

    subgraph Backend
        Env_Manager -->|updates .env| File_System[".env File"]
        Installer_Controller --> Env_Manager
        Installer_Controller --> DB_Manager
        CLI_Command --> Env_Manager
        CLI_Command --> DB_Manager
        Middleware_CanInstall --> DB_Manager
        Middleware_CanInstall --> Storage_File
    end
    
    Web_UI -->|AJAX API Calls| Installer_Controller
    Routes --> Installer_Controller
    Routes --> Middleware_CanInstall

    CLI_Command -->|runs installation| DB_Manager
```

This flowchart illustrates how the CLI command and web UI trigger backend components, including the environment and database helpers, guarded by middleware and exposed via routes.

_Sources: packages/Webkul/Installer/src/Console/Commands/Installer.php [3-235](), packages/Webkul/Installer/src/Http/Controllers/InstallerController.php [12-165](), packages/Webkul/Installer/src/Helpers/EnvironmentManager.php [3-174](), packages/Webkul/Installer/src/Helpers/DatabaseManager.php [3-169](), packages/Webkul/Installer/src/Http/Middleware/CanInstall.php [3-60](), packages/Webkul/Installer/src/Routes/web.php [1-31]()_

---

## Detailed Sequence of Installation Steps (CLI & Web-Based)

```mermaid
sequenceDiagram
    participant User
    participant VueFrontend as "Installer Vue UI"
    participant InstallerRoutes as "Routes & Middleware"
    participant InstallerController
    participant EnvManager
    participant DatabaseManager

    User->>CLI_Command: Run `bagisto:install` (optional)
    CLI_Command->>EnvManager: Create/Copy .env.example to .env (if needed)
    CLI_Command->>User: Prompts for inputs (if not skipped)
    CLI_Command->>EnvManager: Update .env variables
    CLI_Command->>EnvManager: Generate app key
    CLI_Command->>DatabaseManager: Wipe and migrate fresh database
    CLI_Command->>DatabaseManager: Seed core data
    CLI_Command->>EnvManager: Create storage symlink
    CLI_Command->>DatabaseManager: Create admin user (prompt or default)
    CLI_Command->>EnvManager: Clear caches
    CLI_Command->>User: Finish with success message

    User->>VueFrontend: Access /install via browser
    VueFrontend->>InstallerRoutes: HTTP GET /install
    InstallerRoutes->>Middleware_CanInstall: Check installed state
    Middleware_CanInstall->>VueFrontend: Allow or Redirect

    VueFrontend->>InstallerController: POST run-migration (with inputs)
    InstallerController->>EnvManager: Generate .env and load configs
    InstallerController->>DatabaseManager: Check DB connection and migrate
    InstallerController->>VueFrontend: Migration success/failure response

    VueFrontend->>InstallerController: POST run-seeder
    InstallerController->>EnvManager: Update env and configurations
    InstallerController->>DatabaseManager: Seed core data
    InstallerController->>EnvManager: Storage link and optimize clear
    InstallerController->>VueFrontend: Seeder success/failure response

    VueFrontend->>InstallerController: POST create-admin-user
    InstallerController->>DatabaseManager: Create admin user in DB
    InstallerController->>VueFrontend: Admin user creation result

    VueFrontend->>InstallerController: POST seed-sample-products
    InstallerController->>DatabaseManager: Seed sample products and index
    InstallerController->>VueFrontend: Seeder result
```

This sequence diagram shows parallel CLI and browser-driven installation processes interacting with the helpers and controllers to perform environment setup, database migrations, and data seeding.

_Sources: packages/Webkul/Installer/src/Console/Commands/Installer.php [3-235](), packages/Webkul/Installer/src/Http/Controllers/InstallerController.php [12-165](), packages/Webkul/Installer/src/Helpers/EnvironmentManager.php [3-174](), packages/Webkul/Installer/src/Helpers/DatabaseManager.php [3-169](), packages/Webkul/Installer/src/Http/Middleware/CanInstall.php [3-60](), packages/Webkul/Installer/src/Routes/web.php [1-31]()_

---

## Installer Components Mapping (Natural Language to Code)

```mermaid
graph TB
    install_wiz["Installation Wizard System"] -->|Web UI| vue["Vue.js Frontend\n(packages/Webkul/Installer/src/Resources/views/installer/index.blade.php + JS)"]
    install_wiz -->|CLI| cli_cmd["Installer Command\n(Webkul\Installer\Console\Commands\Installer.php)"]
    install_wiz -->|Route| routes["Installer Routes\n(packages/Webkul/Installer/src/Routes/web.php)"]
    install_wiz -->|Middleware| can_install["CanInstall Middleware\n(Webkul\Installer\Http\Middleware\CanInstall.php)"]
    install_wiz -->|Environment| env_manager["EnvironmentManager\n(Webkul\Installer\Helpers\EnvironmentManager.php)"]
    install_wiz -->|Database| db_manager["DatabaseManager\n(Webkul\Installer\Helpers\DatabaseManager.php)"]
    install_wiz -->|Controller API| installer_ctrl["InstallerController\n(Webkul\Installer\Http\Controllers\InstallerController.php)"]

    vue -->|API Calls| installer_ctrl
    cli_cmd --> env_manager
    cli_cmd --> db_manager
    installer_ctrl --> env_manager
    installer_ctrl --> db_manager
    routes --> can_install
    routes --> installer_ctrl
```

This diagram maps the user-facing conceptual components to their primary code entities for better navigability.

_Sources: packages/Webkul/Installer/src/Resources/views/installer/index.blade.php [1-84347](), packages/Webkul/Installer/src/Console/Commands/Installer.php [3-235](), packages/Webkul/Installer/src/Routes/web.php [1-31](), packages/Webkul/Installer/src/Http/Middleware/CanInstall.php [3-60](), packages/Webkul/Installer/src/Helpers/EnvironmentManager.php [3-174](), packages/Webkul/Installer/src/Helpers/DatabaseManager.php [3-169](), packages/Webkul/Installer/src/Http/Controllers/InstallerController.php [12-165]()_

---

## Implementation Details

### InstallerController

Upon visiting the `/install` route, the `index()` method collects information regarding the current PHP version and server requirements by delegating to the injected `ServerRequirements` helper. It then returns a view which powers the Vue frontend installer.

AJAX driven API endpoints execute installation tasks:

- `runMigration()` calls `EnvironmentManager::generateEnv()` with request data to create/update `.env`. Then it loads the new configuration and attempts to connect to the database. If the connection is successful, it triggers `DatabaseManager::migrateFresh()` to run fresh migrations.

- `runSeeder()` updates the environment variables persistently, then runs the database seeding process using parameters controlling locales and currencies passed from the UI.

- `seedSampleProducts()` seeds demonstration product data, respecting the selected locales and currencies.

- `createAdminUser()` validates user input and asks `DatabaseManager` to insert an admin user with the provided credentials.

The controller relies heavily on calls to helper classes to isolate environment and data-layer logic.

_Sources: packages/Webkul/Installer/src/Http/Controllers/InstallerController.php [12-165]()_

---

### Installer Artisan Command

The command offers an interactive installation process when run in the CLI:

- It checks if `.env` exists, if not copies `.env.example`.
- Based on CLI options, it either prompts for environment configuration information or skips.
- Calls `updateEnvVariables()` with collected variables.
- Reloads configuration, generates app key.
- Wipes database then runs migrations fresh.
- Seeds base data.
- Creates a storage symbolic link.
- Optionally prompts for admin user creation or creates default admin.
- Runs optimization cache clearing.
- Finally, prompts user to star the GitHub repo.

The command provides a text-based guided installation alternative complementing the web installer.

_Sources: packages/Webkul/Installer/src/Console/Commands/Installer.php [3-235]()_

---

### EnvironmentManager

This helper class centralizes the `.env` file operations:

- `generateEnv()` ensures `.env` exists and calls `updateEnvVariables()` for setting values.
- `updateEnvVariable()` edits a single key-value pair in `.env`, quoting values containing spaces.
- `updateEnvVariables()` batch updates variables like APP_NAME, DB_HOST, DB_DATABASE, etc.
- `loadEnvConfigs()` reads env variables and dynamically configures Laravel's app config and database connection parameters for installation use.
- Artisan command wrappers provide:
  - `generateKey()` to generate the application encryption key.
  - `storageLink()` to create symbolic link to storage.
  - `optimizeClear()` to clear cache and config optimizations.

These functionalities enable synchronization of environment configuration with application state during installation.

_Sources: packages/Webkul/Installer/src/Helpers/EnvironmentManager.php [3-174]()_

---

### DatabaseManager

The database helper provides comprehensive DB setup support:

- `isInstalled()` verifies if Bagisto has been installed by checking `.env` existence, database connectivity, presence of `admins` table, and at least one admin user.
- `checkDatabaseConnection()` tests the DB connection validity.
- `migrateFresh()` runs Laravel's `migrate:fresh` Artisan command.
- `seed()` triggers seeding of the database using `DatabaseSeeder` for core locales, currencies, etc.
- `seedSampleProducts()` seeds sample product data using `ProductTableSeeder` and triggers indexing via `Indexer`.
- `createAdminUser()` inserts an admin user record with defaults or supplied data.

This module abstracts database state verifications and migration-seeding logic for reuse across CLI and web installers.

_Sources: packages/Webkul/Installer/src/Helpers/DatabaseManager.php [3-169]()_

---

### CanInstall Middleware

To avoid attempts to install on an already installed Bagisto instance, this middleware verifies installation state:

- Checks for the presence of the marker file `storage/installed`.
- If missing, queries `DatabaseManager::isInstalled()` to confirm database and admin user presence.
- On successful detection, creates the marker file and dispatches a `'bagisto.installed'` event.
- Routes under `/install` redirect to shop homepage if already installed.
- Non-installed access redirects users to the installer landing page.

Middleware thereby enforces the correct installation state and protects from reinstallation or accidental access.

_Sources: packages/Webkul/Installer/src/Http/Middleware/CanInstall.php [3-60]()_

---

### Installer Vue Frontend

The installer UI is a Blade view injecting a Vue app responsible for the interactive setup wizard UI. Major features:

- Renders server requirements check, environment form inputs, migrations progress, and admin user form.
- Uses localized data arrays of locales and currencies.
- Progressive step UI uses icons to mark pending, active, and completed steps.
- Communicates with backend API routes via POST requests to run migrations, seed data, and create admin user.
- Shows success or error responses dynamically for each step.

From a user perspective, this is the main installer interaction point visually guiding through the setup.

_Sources: packages/Webkul/Installer/src/Resources/views/installer/index.blade.php [1-84347]()_

---

## Summary Table of Main Classes

| Component                 | Namespace / Path                                                | Responsibility                             |
|---------------------------|----------------------------------------------------------------|--------------------------------------------|
| InstallerController       | `Webkul\Installer\Http\Controllers\InstallerController`          | Handles web installer HTTP requests and API |
| Installer Command         | `Webkul\Installer\Console\Commands\Installer`                   | CLI installer command automation           |
| EnvironmentManager        | `Webkul\Installer\Helpers\EnvironmentManager`                   | Manages `.env` creation, updates, loading |
| DatabaseManager           | `Webkul\Installer\Helpers\DatabaseManager`                      | Handles DB connection, migration, seeding |
| CanInstall Middleware     | `Webkul\Installer\Http\Middleware\CanInstall`                   | Guards routes based on install state       |
| Installation Vue Frontend | `packages/Webkul/Installer/src/Resources/views/installer/index.blade.php` | Web UI for the interactive installation    |
| Installer Routes          | `packages/Webkul/Installer/src/Routes/web.php`                  | Defines HTTP routes for installer UI & API |

---

## Conclusion

Bagisto’s Installation Wizard is a robust system supporting installation via web UI and CLI. It provides modular components separating concerns into environment management, database operations, middleware guarding, and orchestrating controllers and views. The Vue frontend offers a stepwise modern interface while the CLI command supports automation and scripting. Together they deliver a streamlined install experience for users and developers.

---

---

# Page: MagicAI Integration

# MagicAI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [UPGRADE.md](UPGRADE.md)
- [config/ai.php](config/ai.php)
- [packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php](packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php)
- [packages/Webkul/Admin/src/Http/Requests/MagicAI/ContentGenerationRequest.php](packages/Webkul/Admin/src/Http/Requests/MagicAI/ContentGenerationRequest.php)
- [packages/Webkul/Admin/src/Http/Requests/MagicAI/ImageGenerationRequest.php](packages/Webkul/Admin/src/Http/Requests/MagicAI/ImageGenerationRequest.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/products/edit.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/products/edit.blade.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/products/edit/controls.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/products/edit/controls.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/form/control-group/control.blade.php](packages/Webkul/Admin/src/Resources/views/components/form/control-group/control.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/media/images.blade.php](packages/Webkul/Admin/src/Resources/views/components/media/images.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/tinymce/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/tinymce/index.blade.php)
- [packages/Webkul/Core/src/Core.php](packages/Webkul/Core/src/Core.php)
- [packages/Webkul/MagicAI/src/MagicAI.php](packages/Webkul/MagicAI/src/MagicAI.php)
- [packages/Webkul/MagicAI/src/Providers/MagicAIServiceProvider.php](packages/Webkul/MagicAI/src/Providers/MagicAIServiceProvider.php)
- [packages/Webkul/Product/src/Helpers/BundleOption.php](packages/Webkul/Product/src/Helpers/BundleOption.php)
- [packages/Webkul/Product/src/Helpers/ConfigurableOption.php](packages/Webkul/Product/src/Helpers/ConfigurableOption.php)
- [packages/Webkul/Product/src/Helpers/ProductType.php](packages/Webkul/Product/src/Helpers/ProductType.php)
- [packages/Webkul/Product/src/Helpers/Review.php](packages/Webkul/Product/src/Helpers/Review.php)
- [packages/Webkul/Product/src/Models/Product.php](packages/Webkul/Product/src/Models/Product.php)
- [packages/Webkul/Product/src/Models/ProductFlat.php](packages/Webkul/Product/src/Models/ProductFlat.php)
- [packages/Webkul/RMA/src/Resources/manifest.php](packages/Webkul/RMA/src/Resources/manifest.php)
- [packages/Webkul/Shop/src/Http/Controllers/API/ReviewController.php](packages/Webkul/Shop/src/Http/Controllers/API/ReviewController.php)
- [packages/Webkul/Shop/src/Resources/views/components/form/control-group/control.blade.php](packages/Webkul/Shop/src/Resources/views/components/form/control-group/control.blade.php)

</details>



The MagicAI integration in Bagisto provides AI-powered content and image generation capabilities across the administrative and shop interfaces. Built upon the `laravel/ai` SDK, it abstracts various AI providers (OpenAI, Google Gemini) to assist store owners in generating product descriptions, SEO content, and marketing images.

## Architecture and Core Components

The integration is centered around the `MagicAI` facade, which acts as the primary entry point for AI operations. The system uses Enums to strictly define supported providers and models, ensuring type safety across the application.

### Key Classes and Enums

| Entity | Description |
| --- | --- |
| `Webkul\MagicAI\Facades\MagicAI` | The main facade providing methods for content generation, translation, and image creation [packages/Webkul/MagicAI/src/MagicAI.php:8-10](). |
| `Webkul\MagicAI\AiProvider` | An Enum representing supported AI providers (e.g., OpenAI, Gemini) and helper methods to fetch compatible models [packages/Webkul/MagicAI/src/AiProvider.php:1-10](). |
| `Webkul\MagicAI\AiModel` | An Enum defining specific models like `GPT_4`, `GEMINI_PRO`, and `DALL_E_3` [packages/Webkul/MagicAI/src/AiModel.php:1-15](). |
| `Webkul\Admin\Http\Controllers\MagicAIController` | Handles AJAX requests from the Admin UI for content and image generation [packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php:1-20](). |

### Data Flow: Admin Content Generation

The following diagram illustrates how a user prompt in the Admin UI flows through the system to produce AI-generated content.

**Admin AI Content Generation Flow**
```mermaid
sequenceDiagram
    participant UI as "v-tinymce (Vue Component)"
    participant CTRL as "MagicAIController"
    participant SDK as "Laravel AI SDK"
    participant API as "AI Provider (OpenAI/Gemini)"

    UI->>CTRL: POST /admin/magic-ai/content/generate (prompt, model)
    CTRL->>CTRL: ContentGenerationRequest (Validation)
    CTRL->>SDK: MagicAI::generateContent(prompt)
    SDK->>API: Request to Provider Endpoint
    API-->>SDK: Generated Text
    SDK-->>CTRL: Text Response
    CTRL-->>UI: JSON { content: "..." }
    UI->>UI: Apply content to TinyMCE Editor
```
**Sources:** [packages/Webkul/Admin/src/Resources/views/components/tinymce/index.blade.php:145-200](), [packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php:40-65](), [packages/Webkul/MagicAI/src/MagicAI.php:25-45]()

## Integration Points

### 1. Product Management
In the product edit form, MagicAI is integrated into two primary areas:
*   **Text Generation:** Integrated via the TinyMCE editor for fields like `description` and `short_description` [packages/Webkul/Admin/src/Resources/views/catalog/products/edit.blade.php:152-165]().
*   **Image Generation:** Integrated into the media component, allowing admins to generate product images using DALL-E or similar models directly from the "Add Image" interface [packages/Webkul/Admin/src/Resources/views/components/media/images.blade.php:42-60]().

### 2. Shop Reviews
The `ReviewController` utilizes the `MagicAI` facade to provide on-the-fly translation of customer reviews into the store's current locale [packages/Webkul/Shop/src/Http/Controllers/API/ReviewController.php:101-120]().

### 3. Checkout Success
MagicAI can be configured to generate personalized checkout success messages based on the customer's order details, enhancing the post-purchase experience [packages/Webkul/Shop/src/Resources/views/checkout/success.blade.php:10-25]().

## Configuration and Settings

The MagicAI system is highly configurable via the Admin Panel under **Configuration > General > Magic AI**.

### Configuration Mapping

| System Config Key | Description |
| --- | --- |
| `magic_ai.general.settings.enabled` | Global toggle for AI features [packages/Webkul/Admin/src/Resources/views/components/tinymce/index.blade.php:159](). |
| `magic_ai.admin_features.text_generation.providers` | CSV list of enabled providers for text (e.g., "openai,gemini") [packages/Webkul/Admin/src/Resources/views/components/tinymce/index.blade.php:4-6](). |
| `magic_ai.admin_features.image_generation.providers` | CSV list of enabled providers for images [packages/Webkul/Admin/src/Resources/views/components/media/images.blade.php:4-6](). |

**Code Entity Association**
```mermaid
classDiagram
    class MagicAI {
        +generateContent(prompt)
        +generateImage(prompt)
        +translate(text, targetLocale)
    }
    class AiProvider {
        <<enumeration>>
        OPENAI
        GEMINI
        +modelsForProviders(providers, type)
    }
    class MagicAIController {
        +generateContent(ContentGenerationRequest)
        +generateImage(ImageGenerationRequest)
    }
    
    MagicAIController --> MagicAI : calls
    MagicAI --> AiProvider : resolves
    MagicAI ..> AiModel : uses
```
**Sources:** [packages/Webkul/MagicAI/src/MagicAI.php:1-50](), [packages/Webkul/MagicAI/src/AiProvider.php:1-20](), [packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php:1-80]()

## Implementation Details

### Content Generation Request
The `ContentGenerationRequest` ensures that the prompt is present and the selected model is valid before hitting the AI provider API [packages/Webkul/Admin/src/Http/Requests/MagicAI/ContentGenerationRequest.php:1-15]().

### TinyMCE Integration
The `v-tinymce` Vue component includes a `magicAIModal` that captures the user prompt. It handles the loading state via `isLoading` and applies the generated content back to the editor instance using the `apply` method [packages/Webkul/Admin/src/Resources/views/components/tinymce/index.blade.php:86-140]().

### Media Image Integration
The `v-media-images` component triggers the `magicAIImageModal`. Once an image is generated, it is processed as a file upload and added to the product's image gallery [packages/Webkul/Admin/src/Resources/views/components/media/images.blade.php:137-160]().

**Sources:**
*   [packages/Webkul/MagicAI/src/MagicAI.php:1-50]()
*   [packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php:1-100]()
*   [packages/Webkul/Admin/src/Resources/views/components/tinymce/index.blade.php:1-200]()
*   [packages/Webkul/Admin/src/Resources/views/components/media/images.blade.php:1-160]()
*   [CHANGELOG.md:36-37]()
*   [UPGRADE.md:17-18]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [CHANGELOG.md](CHANGELOG.md)
- [UPGRADE.md](UPGRADE.md)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [config/app.php](config/app.php)
- [config/cache.php](config/cache.php)
- [config/database.php](config/database.php)
- [config/services.php](config/services.php)
- [config/session.php](config/session.php)
- [database/migrations/2026_02_03_151924_create_sessions_table.php](database/migrations/2026_02_03_151924_create_sessions_table.php)
- [packages/Webkul/Admin/src/Providers/AdminServiceProvider.php](packages/Webkul/Admin/src/Providers/AdminServiceProvider.php)
- [packages/Webkul/Admin/src/Resources/lang/ar/app.php](packages/Webkul/Admin/src/Resources/lang/ar/app.php)
- [packages/Webkul/Admin/src/Resources/lang/de/app.php](packages/Webkul/Admin/src/Resources/lang/de/app.php)
- [packages/Webkul/Admin/src/Resources/lang/en/app.php](packages/Webkul/Admin/src/Resources/lang/en/app.php)
- [packages/Webkul/Admin/src/Resources/lang/es/app.php](packages/Webkul/Admin/src/Resources/lang/es/app.php)
- [packages/Webkul/Admin/src/Resources/lang/fa/app.php](packages/Webkul/Admin/src/Resources/lang/fa/app.php)
- [packages/Webkul/Admin/src/Resources/lang/fr/app.php](packages/Webkul/Admin/src/Resources/lang/fr/app.php)
- [packages/Webkul/Admin/src/Resources/lang/it/app.php](packages/Webkul/Admin/src/Resources/lang/it/app.php)
- [packages/Webkul/Admin/src/Resources/lang/nl/app.php](packages/Webkul/Admin/src/Resources/lang/nl/app.php)
- [packages/Webkul/Admin/src/Resources/lang/pl/app.php](packages/Webkul/Admin/src/Resources/lang/pl/app.php)
- [packages/Webkul/Admin/src/Resources/lang/pt_BR/app.php](packages/Webkul/Admin/src/Resources/lang/pt_BR/app.php)
- [packages/Webkul/Admin/src/Resources/lang/tr/app.php](packages/Webkul/Admin/src/Resources/lang/tr/app.php)
- [packages/Webkul/Admin/src/Resources/views/catalog/products/edit.blade.php](packages/Webkul/Admin/src/Resources/views/catalog/products/edit.blade.php)
- [packages/Webkul/Admin/src/Resources/views/sales/orders/create/types/simple.blade.php](packages/Webkul/Admin/src/Resources/views/sales/orders/create/types/simple.blade.php)
- [packages/Webkul/Admin/src/Resources/views/sales/orders/create/types/virtual.blade.php](packages/Webkul/Admin/src/Resources/views/sales/orders/create/types/virtual.blade.php)
- [packages/Webkul/Checkout/src/Cart.php](packages/Webkul/Checkout/src/Cart.php)
- [packages/Webkul/Checkout/src/Database/Factories/CartShippingRateFactory.php](packages/Webkul/Checkout/src/Database/Factories/CartShippingRateFactory.php)
- [packages/Webkul/Checkout/src/Models/CartShippingRate.php](packages/Webkul/Checkout/src/Models/CartShippingRate.php)
- [packages/Webkul/Core/src/Console/Commands/ExchangeRateUpdate.php](packages/Webkul/Core/src/Console/Commands/ExchangeRateUpdate.php)
- [packages/Webkul/Core/src/Core.php](packages/Webkul/Core/src/Core.php)
- [packages/Webkul/Core/src/Helpers/Exchange/ExchangeRate.php](packages/Webkul/Core/src/Helpers/Exchange/ExchangeRate.php)
- [packages/Webkul/Core/src/Helpers/Exchange/ExchangeRates.php](packages/Webkul/Core/src/Helpers/Exchange/ExchangeRates.php)
- [packages/Webkul/Core/src/Helpers/Exchange/FixerExchange.php](packages/Webkul/Core/src/Helpers/Exchange/FixerExchange.php)
- [packages/Webkul/Core/src/Providers/CoreServiceProvider.php](packages/Webkul/Core/src/Providers/CoreServiceProvider.php)
- [packages/Webkul/Product/src/Helpers/BundleOption.php](packages/Webkul/Product/src/Helpers/BundleOption.php)
- [packages/Webkul/Product/src/Helpers/ConfigurableOption.php](packages/Webkul/Product/src/Helpers/ConfigurableOption.php)
- [packages/Webkul/Product/src/Helpers/ProductType.php](packages/Webkul/Product/src/Helpers/ProductType.php)
- [packages/Webkul/Product/src/Helpers/Review.php](packages/Webkul/Product/src/Helpers/Review.php)
- [packages/Webkul/Product/src/Models/Product.php](packages/Webkul/Product/src/Models/Product.php)
- [packages/Webkul/Product/src/Models/ProductFlat.php](packages/Webkul/Product/src/Models/ProductFlat.php)
- [packages/Webkul/Product/src/Type/AbstractType.php](packages/Webkul/Product/src/Type/AbstractType.php)
- [packages/Webkul/Product/src/Type/Bundle.php](packages/Webkul/Product/src/Type/Bundle.php)
- [packages/Webkul/Product/src/Type/Configurable.php](packages/Webkul/Product/src/Type/Configurable.php)
- [packages/Webkul/Product/src/Type/Downloadable.php](packages/Webkul/Product/src/Type/Downloadable.php)
- [packages/Webkul/Product/src/Type/Grouped.php](packages/Webkul/Product/src/Type/Grouped.php)
- [packages/Webkul/Product/src/Type/Simple.php](packages/Webkul/Product/src/Type/Simple.php)
- [packages/Webkul/Product/src/Type/Virtual.php](packages/Webkul/Product/src/Type/Virtual.php)
- [packages/Webkul/RMA/src/Resources/manifest.php](packages/Webkul/RMA/src/Resources/manifest.php)
- [packages/Webkul/Shop/src/Http/Controllers/CartController.php](packages/Webkul/Shop/src/Http/Controllers/CartController.php)
- [packages/Webkul/Shop/src/Http/Controllers/OnepageController.php](packages/Webkul/Shop/src/Http/Controllers/OnepageController.php)
- [packages/Webkul/Shop/src/Resources/lang/ar/app.php](packages/Webkul/Shop/src/Resources/lang/ar/app.php)
- [packages/Webkul/Shop/src/Resources/lang/de/app.php](packages/Webkul/Shop/src/Resources/lang/de/app.php)
- [packages/Webkul/Shop/src/Resources/lang/en/app.php](packages/Webkul/Shop/src/Resources/lang/en/app.php)
- [packages/Webkul/Shop/src/Resources/lang/es/app.php](packages/Webkul/Shop/src/Resources/lang/es/app.php)
- [packages/Webkul/Shop/src/Resources/lang/fa/app.php](packages/Webkul/Shop/src/Resources/lang/fa/app.php)
- [packages/Webkul/Shop/src/Resources/lang/it/app.php](packages/Webkul/Shop/src/Resources/lang/it/app.php)
- [packages/Webkul/Shop/src/Resources/lang/ja/app.php](packages/Webkul/Shop/src/Resources/lang/ja/app.php)
- [packages/Webkul/Shop/src/Resources/lang/nl/app.php](packages/Webkul/Shop/src/Resources/lang/nl/app.php)
- [packages/Webkul/Shop/src/Resources/lang/pl/app.php](packages/Webkul/Shop/src/Resources/lang/pl/app.php)
- [packages/Webkul/Shop/src/Resources/lang/pt_BR/app.php](packages/Webkul/Shop/src/Resources/lang/pt_BR/app.php)
- [packages/Webkul/Shop/src/Resources/lang/tr/app.php](packages/Webkul/Shop/src/Resources/lang/tr/app.php)

</details>



This page provides definitions for codebase-specific terminology, domain concepts, and technical jargon used throughout the Bagisto e-commerce platform. It serves as a reference for onboarding engineers to understand how natural language business requirements map to specific code entities.

## Core Domain Concepts

### Channel
A **Channel** (often referred to as a "Store" or "Inventory Source" in other platforms) represents a specific website or marketplace instance. Bagisto is multi-channel by design, allowing a single installation to serve multiple domains or subdomains with different themes, products, and configurations.
*   **Code Pointer:** Defined in the `Channel` model `[packages/Webkul/Core/src/Models/Channel.php]()`.
*   **Resolution:** The `Core` facade resolves the current channel based on the hostname `[packages/Webkul/Core/src/Core.php:137-158]()`.

### Locale
A **Locale** defines the language and regional settings for the frontend (Shop) or backend (Admin). Bagisto supports 17+ languages out of the box.
*   **Code Pointer:** Managed via `LocaleRepository` `[packages/Webkul/Core/src/Repositories/LocaleRepository.php]()`.
*   **Usage:** Resolved via `app()->getLocale()` and the `Core` facade `[packages/Webkul/Core/src/Core.php:276-291]()`.

### Attribute & Attribute Family
Bagisto uses an **EAV (Entity-Attribute-Value)** system for products. 
*   **Attribute:** A single property of a product (e.g., color, size, SKU).
*   **Attribute Family:** A collection of attributes grouped together (e.g., "Clothing" family might include 'size' and 'material', while "Electronics" includes 'voltage').
*   **Code Pointer:** `[packages/Webkul/Attribute/src/Models/Attribute.php]()` and `[packages/Webkul/Attribute/src/Models/AttributeFamily.php]()`.

---

## Technical Jargon & Abbreviations

| Term | Definition | Key Code Entity |
| :--- | :--- | :--- |
| **ACL** | Access Control List. Manages admin user permissions for specific routes/actions. | `[packages/Webkul/User/src/Models/Role.php]()` |
| **FPC** | Full Page Cache. A mechanism to cache the entire HTML output of a page. | `[packages/Webkul/FPC/src/Http/Middleware/CacheResponse.php]()` |
| **RMA** | Return Merchandise Authorization. The system for managing customer returns. | `[packages/Webkul/RMA/src/Models/RMA.php]()` |
| **EAV** | Entity-Attribute-Value. The data model used to store flexible product properties. | `[packages/Webkul/Product/src/Models/ProductAttributeValue.php]()` |
| **Flat Table** | A non-normalized database table (`product_flat`) used to speed up frontend queries. | `[packages/Webkul/Product/src/Models/ProductFlat.php]()` |

---

## System Architecture Mapping

The following diagram bridges business concepts to the specific classes and repositories that implement them.

### Concept to Code Entity Map
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Shopping Cart"]
        B["Product Types"]
        C["Store Configuration"]
        D["Order Returns"]
    end

    subgraph "Code Entity Space"
        A --> A1["Webkul\Checkout\Cart"]
        A --> A2["Webkul\Checkout\Repositories\CartRepository"]
        
        B --> B1["Webkul\Product\Type\AbstractType"]
        B --> B2["Webkul\Product\Type\Configurable"]
        
        C --> C1["Webkul\Core\Core"]
        C --> C2["Webkul\Core\Repositories\ChannelRepository"]
        
        D --> D1["Webkul\RMA\Models\RMA"]
        D --> D2["Webkul\RMA\Repositories\RMARepository"]
    end
```
**Sources:** `[packages/Webkul/Checkout/src/Cart.php:23-24]()`, `[packages/Webkul/Product/src/Type/AbstractType.php]()`, `[packages/Webkul/Core/src/Core.php:22]()`, `[packages/Webkul/RMA/src/Models/RMA.php]()`.

---

## Product Type System

Bagisto utilizes a factory pattern to handle different product behaviors. Every product type extends a base class that defines how it interacts with the cart and pricing.

| Type | Description | Implementation Class |
| :--- | :--- | :--- |
| **Simple** | A basic physical product with a single SKU. | `[packages/Webkul/Product/src/Type/Simple.php]()` |
| **Configurable** | A product with options (e.g., a T-shirt with Size/Color). | `[packages/Webkul/Product/src/Type/Configurable.php]()` |
| **Bundle** | A collection of products sold together with customizable options. | `[packages/Webkul/Product/src/Type/Bundle.php]()` |
| **Downloadable** | Digital products like eBooks or software. | `[packages/Webkul/Product/src/Type/Downloadable.php]()` |
| **Virtual** | Non-physical services (e.g., warranties). | `[packages/Webkul/Product/src/Type/Virtual.php]()` |
| **Grouped** | Multiple simple products sold as a set. | `[packages/Webkul/Product/src/Type/Grouped.php]()` |

### Product Data Flow
```mermaid
sequenceDiagram
    participant C as Customer
    participant P as ProductProxy
    participant T as TypeInstance
    participant CRT as CartFacade

    C->>P: View Product
    P->>T: getTypeInstance()
    T->>P: Returns (Simple/Configurable/etc)
    C->>CRT: addProduct(data)
    CRT->>T: prepareForCart(data)
    T-->>CRT: Returns Cart Item Data
```
**Sources:** `[packages/Webkul/Product/src/Models/Product.php]()`, `[packages/Webkul/Product/src/Type/AbstractType.php]()`, `[packages/Webkul/Checkout/src/Cart.php:242-246]()`.

---

## Localization & Multi-Currency

### Currency Resolution
Bagisto maintains multiple currency types:
1.  **Base Currency:** The currency in which products are priced in the backend.
2.  **Channel Currency:** The default currency for a specific channel.
3.  **Current Currency:** The currency selected by the user in the frontend session.

*   **Formatter Trait:** `CurrencyFormatter` provides methods like `formatPrice()` used across the system `[packages/Webkul/Core/src/Concerns/CurrencyFormatter.php]()`.
*   **Exchange Rates:** Managed via `ExchangeRateRepository` `[packages/Webkul/Core/src/Repositories/ExchangeRateRepository.php]()`.

### Translation Keys
Translations are organized by package and namespace.
*   **Admin:** `admin::app.dashboard.index.title` maps to `[packages/Webkul/Admin/src/Resources/lang/en/app.php:155]()`.
*   **Shop:** `shop::app.customers.login-form.title` maps to `[packages/Webkul/Shop/src/Resources/lang/en/app.php:45]()`.

---

## Infrastructure Terms

### Repository Pattern
Bagisto uses repositories to abstract database logic from controllers. Most repositories extend `Webkul\Core\Eloquent\Repository`.
*   **Example:** `CartRepository` handles all persistence for the `carts` table `[packages/Webkul/Checkout/src/Repositories/CartRepository.php]()`.

### DataGrid
A specialized class used in the Admin panel to render sortable, filterable tables with mass actions.
*   **Base Class:** `Webkul\DataGrid\DataGrid` `[packages/Webkul/DataGrid/src/DataGrid.php]()`.

### MagicAI
The integration layer for AI services (OpenAI, Gemini) used for content generation.
*   **Facade:** `MagicAI` `[packages/Webkul/MagicAI/src/Facades/MagicAI.php]()`.
*   **Providers:** Defined in `AiProvider` enums `[CHANGELOG.md:36-37]()`.

**Sources:** `[packages/Webkul/Checkout/src/Cart.php:53-60]()`, `[CHANGELOG.md:15-37]()`, `[packages/Webkul/Core/src/Core.php:31-87]()`.