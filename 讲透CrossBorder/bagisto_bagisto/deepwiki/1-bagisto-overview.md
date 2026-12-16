<!-- source: DeepWiki mcp.deepwiki.com · repo bagisto/bagisto · page 1 Bagisto Overview · fetched 2026-11-17 -->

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

