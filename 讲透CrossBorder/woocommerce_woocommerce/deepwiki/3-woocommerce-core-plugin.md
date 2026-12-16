<!-- source: DeepWiki mcp.deepwiki.com · repo woocommerce/woocommerce · page 3 WooCommerce Core Plugin · fetched 2026-11-17 -->

# WooCommerce Core Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pnpmfile.cjs](.pnpmfile.cjs)
- [.syncpackrc](.syncpackrc)
- [changelog.txt](changelog.txt)
- [package.json](package.json)
- [packages/php/email-editor/changelog.md](packages/php/email-editor/changelog.md)
- [packages/php/email-editor/composer.json](packages/php/email-editor/composer.json)
- [packages/php/email-editor/composer.lock](packages/php/email-editor/composer.lock)
- [plugins/woocommerce/.gitignore](plugins/woocommerce/.gitignore)
- [plugins/woocommerce/bin/composer/mozart/composer.lock](plugins/woocommerce/bin/composer/mozart/composer.lock)
- [plugins/woocommerce/bin/composer/phpcs/composer.lock](plugins/woocommerce/bin/composer/phpcs/composer.lock)
- [plugins/woocommerce/bin/composer/phpunit/composer.lock](plugins/woocommerce/bin/composer/phpunit/composer.lock)
- [plugins/woocommerce/bin/composer/wp/composer.lock](plugins/woocommerce/bin/composer/wp/composer.lock)
- [plugins/woocommerce/client/admin/package.json](plugins/woocommerce/client/admin/package.json)
- [plugins/woocommerce/client/admin/webpack.config.js](plugins/woocommerce/client/admin/webpack.config.js)
- [plugins/woocommerce/client/blocks/package.json](plugins/woocommerce/client/blocks/package.json)
- [plugins/woocommerce/client/blocks/tests/integration/helpers/integration-test-editor.tsx](plugins/woocommerce/client/blocks/tests/integration/helpers/integration-test-editor.tsx)
- [plugins/woocommerce/client/blocks/tests/js/config/global-mocks.js](plugins/woocommerce/client/blocks/tests/js/config/global-mocks.js)
- [plugins/woocommerce/client/blocks/tests/js/jest.config.js](plugins/woocommerce/client/blocks/tests/js/jest.config.js)
- [plugins/woocommerce/client/blocks/tests/utils/lock-unlock.ts](plugins/woocommerce/client/blocks/tests/utils/lock-unlock.ts)
- [plugins/woocommerce/client/blocks/tsconfig.base.json](plugins/woocommerce/client/blocks/tsconfig.base.json)
- [plugins/woocommerce/client/blocks/tsconfig.json](plugins/woocommerce/client/blocks/tsconfig.json)
- [plugins/woocommerce/client/blocks/webpack.config.js](plugins/woocommerce/client/blocks/webpack.config.js)
- [plugins/woocommerce/client/legacy/js/admin/system-status.js](plugins/woocommerce/client/legacy/js/admin/system-status.js)
- [plugins/woocommerce/composer.json](plugins/woocommerce/composer.json)
- [plugins/woocommerce/composer.lock](plugins/woocommerce/composer.lock)
- [plugins/woocommerce/includes/admin/class-wc-admin-status.php](plugins/woocommerce/includes/admin/class-wc-admin-status.php)
- [plugins/woocommerce/includes/admin/meta-boxes/views/html-product-data-panel.php](plugins/woocommerce/includes/admin/meta-boxes/views/html-product-data-panel.php)
- [plugins/woocommerce/includes/admin/views/html-admin-page-status-report.php](plugins/woocommerce/includes/admin/views/html-admin-page-status-report.php)
- [plugins/woocommerce/includes/class-wc-rate-limiter.php](plugins/woocommerce/includes/class-wc-rate-limiter.php)
- [plugins/woocommerce/includes/class-woocommerce.php](plugins/woocommerce/includes/class-woocommerce.php)
- [plugins/woocommerce/includes/rest-api/Controllers/Version2/class-wc-rest-system-status-v2-controller.php](plugins/woocommerce/includes/rest-api/Controllers/Version2/class-wc-rest-system-status-v2-controller.php)
- [plugins/woocommerce/includes/tracks/events/class-wc-coupons-tracking.php](plugins/woocommerce/includes/tracks/events/class-wc-coupons-tracking.php)
- [plugins/woocommerce/includes/tracks/events/class-wc-status-tracking.php](plugins/woocommerce/includes/tracks/events/class-wc-status-tracking.php)
- [plugins/woocommerce/includes/wc-core-functions.php](plugins/woocommerce/includes/wc-core-functions.php)
- [plugins/woocommerce/includes/widgets/class-wc-widget-layered-nav.php](plugins/woocommerce/includes/widgets/class-wc-widget-layered-nav.php)
- [plugins/woocommerce/includes/widgets/class-wc-widget-product-categories.php](plugins/woocommerce/includes/widgets/class-wc-widget-product-categories.php)
- [plugins/woocommerce/package.json](plugins/woocommerce/package.json)
- [plugins/woocommerce/readme.txt](plugins/woocommerce/readme.txt)
- [plugins/woocommerce/src/Blocks/AssetsController.php](plugins/woocommerce/src/Blocks/AssetsController.php)
- [plugins/woocommerce/src/Container.php](plugins/woocommerce/src/Container.php)
- [plugins/woocommerce/tests/legacy/unit-tests/rest-api/Tests/Version2/system-status.php](plugins/woocommerce/tests/legacy/unit-tests/rest-api/Tests/Version2/system-status.php)
- [plugins/woocommerce/tests/legacy/unit-tests/rest-api/Tests/Version3/system-status.php](plugins/woocommerce/tests/legacy/unit-tests/rest-api/Tests/Version3/system-status.php)
- [plugins/woocommerce/tests/legacy/unit-tests/util/class-wc-rate-limiter.php](plugins/woocommerce/tests/legacy/unit-tests/util/class-wc-rate-limiter.php)
- [plugins/woocommerce/tests/legacy/unit-tests/util/class-wc-tests-core-functions.php](plugins/woocommerce/tests/legacy/unit-tests/util/class-wc-tests-core-functions.php)
- [plugins/woocommerce/tests/php/includes/rest-api/Controllers/Version2/class-wc-rest-system-status-v2-controller-test.php](plugins/woocommerce/tests/php/includes/rest-api/Controllers/Version2/class-wc-rest-system-status-v2-controller-test.php)
- [plugins/woocommerce/tests/php/includes/wc-core-functions-test.php](plugins/woocommerce/tests/php/includes/wc-core-functions-test.php)
- [plugins/woocommerce/tests/php/src/Blocks/AssetsController.php](plugins/woocommerce/tests/php/src/Blocks/AssetsController.php)
- [plugins/woocommerce/tests/php/src/Internal/AbilitiesApi/AbilitiesApiIntegrationTest.php](plugins/woocommerce/tests/php/src/Internal/AbilitiesApi/AbilitiesApiIntegrationTest.php)
- [plugins/woocommerce/woocommerce.php](plugins/woocommerce/woocommerce.php)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



This document provides an overview of the main WooCommerce plugin architecture, including its entry point, core classes, initialization sequence, and key subsystems. It covers the fundamental structures and patterns that form the foundation of WooCommerce functionality.

For detailed information about specific subsystems:  
- Plugin initialization and bootstrap process: see [Plugin Architecture and Initialization](#3.1)  
- Dependency injection system: see [Dependency Injection Container](#3.2)  
- Installation and database updates: see [Installation and Update System](#3.3)  
- Feature management: see [Feature Management System](#3.4)  
- Database schema: see [Database Schema Management](#3.5)  

---

## Plugin Entry Point

The WooCommerce plugin starts in the `woocommerce.php` file located at the plugin root, which acts as the WordPress plugin entry point. This file is responsible for several key tasks:

- Defining the `WC_PLUGIN_FILE` constant (the main plugin file identifier).
- Loading the PSR-4 autoloader and initializing Jetpack packages.
- Including the main `WooCommerce` class declaration.
- Creating the global dependency injection container.
- Defining helper global functions `WC()` and `wc_get_container()` for accessing the main plugin instance and service container respectively.

**Architectural Flow from WordPress to Core Classes**

```mermaid
graph TD
    WP["WordPress Plugin System"]
    ENTRY["woocommerce.php"]
    AUTOLOADER["src/Autoloader.php"]
    PACKAGES["src/Packages.php"]
    WC_CLASS["includes/class-woocommerce.php"]
    CONTAINER["Automattic\\WooCommerce\\Container"]
    WC_FUNC["WC() function"]
    CONTAINER_FUNC["wc_get_container() function"]
    
    WP --> ENTRY
    ENTRY --> AUTOLOADER
    ENTRY --> PACKAGES
    ENTRY --> WC_CLASS
    ENTRY --> CONTAINER
    ENTRY --> WC_FUNC
    ENTRY --> CONTAINER_FUNC
    
    WC_FUNC --> WC_CLASS
    CONTAINER_FUNC --> CONTAINER
```

Sources: [plugins/woocommerce/woocommerce.php:1-68]()

---

## Autoloading and Package System

WooCommerce sets up its autoloading and package system early in the bootstrap process:

- **Autoloader**: The `Automattic\WooCommerce\Autoloader` class implements PSR-4 autoloading for the main `Automattic\WooCommerce` namespace, mapping to `src/`. It is initialized in `woocommerce.php`.

- **Packages**: Jetpack-style packages and supporting dependencies are bootstrapped via `src/Packages.php`.

- **Composer Autoloader**: The plugin uses Composer for external dependencies, configured with PSR-4, PSR-0, and classmap autoloading (e.g., Rest API controllers in `includes/rest-api/`). Some directories like legacy code are excluded from class maps to optimize autoloading.

This layered autoloading facilitates modular, testable code loading and dependency isolation.

Sources: [plugins/woocommerce/composer.json:92-112](), [plugins/woocommerce/woocommerce.php:24-30]()

---

## The WooCommerce Singleton Class

At the heart of the plugin is the `WooCommerce` class (declared in `includes/class-woocommerce.php`), which embodies the singleton pattern to ensure a single globally accessible instance.

```mermaid
classDiagram
    class WooCommerce {
        - static $_instance
        + string version
        + string db_version
        + WC_Session session
        + WC_Query query
        + WC_Product_Factory product_factory
        + WC_Countries countries
        + WC_Cart cart
        + WC_Customer customer
        + WC_Order_Factory order_factory
        + WC_Structured_Data structured_data
        + static instance()
        - __clone()
        - __wakeup()
        + __get()
        + __set()
        + on_plugins_loaded()
        + init()
        + load_rest_api()
    }

    class Container {
        + get(string $id)
        + has(string $id)
    }

    WooCommerce --> Container : uses via wc_get_container()
```

### Key Properties

The class encapsulates core subsystems as public properties for ease of access and integration:

| Property            | Type                    | Purpose                          |
|---------------------|-------------------------|---------------------------------|
| `version`           | string                  | Plugin version number            |
| `db_version`        | string                  | Database schema version          |
| `session`           | `WC_Session`            | Session management               |
| `query`             | `WC_Query`              | Custom query modification        |
| `product_factory`   | `WC_Product_Factory`     | Product object factory           |
| `countries`         | `WC_Countries`          | Geographical data                |
| `cart`              | `WC_Cart`               | Shopping cart operations         |
| `customer`          | `WC_Customer`           | Customer data                    |
| `order_factory`     | `WC_Order_Factory`       | Order object factory             |
| `structured_data`   | `WC_Structured_Data`     | Schema generation for SEO        |

### Lazy Loading via Magic Methods

`__get()` and `__set()` allow deferred initialization of certain subsystems, especially the legacy or complex ones such as:

- Payment gateways registry
- Shipping methods
- Mailer system
- Checkout process
- Legacy REST API stub (for backward compatibility)

This deferred loading helps optimize performance and resource usage.

Sources: [plugins/woocommerce/includes/class-woocommerce.php:48-235]()

---

## Plugin Initialization Sequence

WooCommerce follows a structured initialization sequence to boot the plugin cleanly within WordPress's event lifecycle:

```mermaid
sequenceDiagram
    participant WP as WordPress
    participant Entry as woocommerce.php
    participant WC as WooCommerce Class
    participant Container as DI Container
    participant Install as WC_Install
    participant Services as Internal Services

    WP->>Entry: Load plugin file
    Entry->>Entry: Load Autoloader and Packages
    Entry->>WC: Instantiate singleton
    Entry->>Container: Create DI container
    
    WC->>WC: define_constants()
    WC->>WC: define_tables()
    WC->>WC: includes()
    WC->>WC: init_hooks()
    
    WP->>WC: plugins_loaded hook fires
    WC->>WC: on_plugins_loaded()
    WC->>WP: Fire woocommerce_loaded
    
    WP->>WC: after_setup_theme hook fires
    WC->>WC: setup_environment()
    WC->>WC: include_template_functions()
    
    WP->>WC: init hook (priority 0)
    WC->>WC: init()
    WC->>Container: Initialize FeaturesController, CustomOrdersTableController, and other services
    WC->>Services: Setup batch processing, cache invalidators, email improvements, etc.
    
    WP->>Install: init hook (priority 5)
    Install->>Install: check_version()
```

### Initialization Phases and Hooks

| Phase                   | Hook                  | Priority | Purpose                                  |
|-------------------------|-----------------------|----------|------------------------------------------|
| Constant Definitions     | Constructor           | N/A      | Define core plugin constants             |
| Table Constants         | Constructor           | N/A      | Define custom database table names      |
| Include Files           | Constructor           | N/A      | Load required PHP files                  |
| Register Hooks          | Constructor           | N/A      | Register WP action/filter hooks          |
| Plugins Loaded          | `plugins_loaded`       | -1       | Trigger plugin loaded event              |
| Jetpack Connection Init | `plugins_loaded`       | 1        | Initialize Jetpack connection integration|
| Theme Setup             | `after_setup_theme`    | Default  | Setup image sizes, templates, taxonomies|
| Core Init               | `init`                 | 0        | Initialize sessions, queries, core hooks |
| Version Checks          | `init`                 | 5        | Perform database schema version checks  |
| REST API Setup          | `rest_api_init`        | Default  | Register REST API routes                 |

Sources: [plugins/woocommerce/includes/class-woocommerce.php:260-353](), [plugins/woocommerce/includes/class-wc-install.php:356-372]()

---

## Constants Definition

WooCommerce defines numerous constants early for use throughout the plugin:

**Plugin and Path Constants**

```
WC_PLUGIN_FILE           // Absolute path to main plugin file (woocommerce.php)
WC_ABSPATH               // Absolute path to plugin base directory
WC_PLUGIN_BASENAME       // Plugin basename for WP hooks
WC_VERSION               // Current plugin version string
WC_TEMPLATE_PATH         // Template directory (default 'woocommerce/')
WC_ROUNDING_PRECISION    // Math rounding precision (6)
WC_DISCOUNT_ROUNDING_MODE// Discount rounding mode (2)
```

**Database Table Name Constants**

Each custom table gets a constant including the prefix using `$wpdb->prefix`:

```
woocommerce_sessions
woocommerce_api_keys
woocommerce_attribute_taxonomies
woocommerce_downloadable_product_permissions
woocommerce_order_items
woocommerce_order_itemmeta
woocommerce_tax_rates
woocommerce_tax_rate_locations
woocommerce_shipping_zones
woocommerce_shipping_zone_locations
woocommerce_shipping_zone_methods
woocommerce_payment_tokens
woocommerce_payment_tokenmeta
```

These constants allow unified, maintainable database queries across the codebase.

Sources: [plugins/woocommerce/includes/class-woocommerce.php:686-750]()

---

## Dependency Injection Container

WooCommerce uses a dependency injection container to manage internal services and encourage loose coupling. The container class is `Automattic\WooCommerce\Container` and is instantiated in the plugin entry point, stored globally as `$GLOBALS['wc_container']`.

### Service Container Architecture

```mermaid
graph TB
    Container["wc_get_container()<br/>Automattic\\WooCommerce\\Container"]
    
    subgraph "Core Services"
        Features["FeaturesController"]
        HPOS["CustomOrdersTableController"]
        Sync["DataSynchronizer"]
        AttrLookup["ProductAttributesLookup\\DataRegenerator"]
        AttrStore["ProductAttributesLookup\\LookupDataStore"]
    end
    
    subgraph "Admin Services"
        Marketplace["Marketplace"]
        EmailImprov["EmailImprovements"]
        ComingSoon["ComingSoonRequestHandler"]
    end
    
    subgraph "Utility Services"
        RestApiStub["LegacyRestApiStub"]
        OptionSanitizer["OptionSanitizer"]
        WebhookUtil["WebhookUtil"]
    end
    
    Container --> Features
    Container --> HPOS
    Container --> Sync
    Container --> AttrLookup
    Container --> AttrStore
    Container --> Marketplace
    Container --> EmailImprov
    Container --> ComingSoon
    Container --> RestApiStub
    Container --> OptionSanitizer
    Container --> WebhookUtil
    
    WC_Class["WooCommerce Class"] -.uses.-> Container
    Features -.controls.-> HPOS
    HPOS -.uses.-> Sync
```

- Services are instantiated lazily on-demand when requested via `get()` method.
- The container interface follows PSR-11 conventions allowing `get($id)` and `has($id)`.
- This DI system enhances modularity and testability of core plugin components.

Example usages:

```php
// Get a FeaturesController instance
$features = wc_get_container()->get( FeaturesController::class );

// Check if CustomOrdersTableController is available
if ( wc_get_container()->has( CustomOrdersTableController::class ) ) {
    // ...
}
```

Sources: [plugins/woocommerce/woocommerce.php:38-59](), [plugins/woocommerce/includes/class-woocommerce.php:532-576]()

---

## Core Subsystems Initialization

Within the `WooCommerce::init()` method (hooked on WordPress `init`), the plugin initializes various subsystems vital to its operation:

```mermaid
graph LR
    Init["WooCommerce::init()"]
    
    Init --> LoadTextDomain["load_plugin_textdomain()"]
    Init --> InitSession["init_session_class()"]
    Init --> InitQuery["init_query_class()"]
    Init --> InitHooks["init_hooks()"]
    Init --> Container["Initialize Container Services"]
    
    Container --> Features["FeaturesController::init()"]
    Container --> HPOS["CustomOrdersTableController::init()"]
    Container --> BatchProcessing["BatchProcessingController::initialize()"]
    Container --> ProductCache["ProductCacheController::init()"]
    Container --> ComingSoon["ComingSoonRequestHandler::init()"]
    Container --> EmailImprov["EmailImprovements::init()"]
    Container --> MCPAdapter["MCPAdapterProvider::init()"]
    
    InitHooks --> OrderHooks["Order lifecycle hooks"]
    InitHooks --> ProductHooks["Product lifecycle hooks"]
    InitHooks --> CartHooks["Cart and Checkout hooks"]
    InitHooks --> AdminHooks["Admin area hooks"]
```

### Session Management

WooCommerce initializes its session handler during `init()`:

- **Frontend sessions** use `WC_Session_Handler`, which implements session persistence via cookies and stores session data in the `woocommerce_sessions` database table.

- **Backend/admin** sessions use the `WC_Session` no-op implementation to avoid starting sessions unnecessarily.

### Query Handling

The `WC_Query` class customizes WordPress queries to enhance product visibility and filtering:

- Supports product searches with custom parameters.
- Manages catalog and search exclusions, ordering by price/popularity/rating.
- Handles product taxonomy queries for categories and attributes.

The singleton holds a `query` property which is initialized here.

Sources: [plugins/woocommerce/includes/class-woocommerce.php:395-648]()

---

## Hook System Architecture

WooCommerce uses WordPress's hook system extensively to inject its behavior:

| Registration Point      | Purpose                           | Examples                          |
|------------------------|---------------------------------|---------------------------------|
| Constructor's `init_hooks` | Core lifecycle hooks            | `plugins_loaded`, `after_setup_theme`, `init` |
| `WooCommerce::init()`    | Main functional hooks            | `woocommerce_init`, textdomain loading |
| Subsystem `init()`       | Feature/module-specific hooks    | HPOS, FeaturesController, Admin UI |
| Specific action hooks    | Entity lifecycle events           | `woocommerce_product_set_stock`, `woocommerce_order_status_changed` |

Common hook naming conventions:
- `woocommerce_{event}`: Core system events
- `woocommerce_before_{action}` / `woocommerce_after_{action}`: Wrappers around Woo hooks
- `woocommerce_{entity}_{operation}`: For products, orders, coupons, etc.

These hooks enable extensibility and modular event processing.

Sources: [plugins/woocommerce/includes/class-woocommerce.php:312-353]()

---

## REST API Loading

WooCommerce loads REST API endpoints conditionally during request dispatch:

```mermaid
graph TD
    LoadAPI["WooCommerce::load_rest_api()"]
    CheckContext{"is_request('rest-api')"}
    
    LoadAPI --> CheckContext
    CheckContext -->|Yes| LoadControllers["Include REST API Controllers"]
    CheckContext -->|No| Skip["Skip API loading"]
    
    LoadControllers --> CoreAPI["src/RestApi/"]
    LoadControllers --> AdminAPI["src/Admin/API/"]
    LoadControllers --> LegacyAPI["includes/rest-api/<br/>(if legacy plugin active)"]
    
    CoreAPI --> RegisterRoutes["register_rest_route()"]
    AdminAPI --> RegisterRoutes
    LegacyAPI --> RegisterRoutes
```

- The modern **Core API (v3)** is located in `src/RestApi/`.
- **Admin API endpoints** reside in `src/Admin/API/`.
- The **Legacy API (v1, v2)** is optionally available via a separate legacy plugin.
- The REST API loading is tied to the `rest_api_init` hook, ensuring routes register only during API requests.

Sources: [plugins/woocommerce/includes/class-woocommerce.php:465-490]()

---

## Installation and Update System

The `WC_Install` class manages plugin installation, database schema creation, and upgrades. It hooks into plugin activation and runs version checks on initialization:

```mermaid
sequenceDiagram
    participant WP as WordPress
    participant Install as WC_Install
    participant DB as Database
    participant Container as DI Container
    participant AS as Action Scheduler

    WP->>Install: register_activation_hook triggers on install
    Install->>Install: install() called
    Install->>Install: Acquire installation lock
    Install->>DB: create_tables() for custom tables
    Install->>DB: create_options(), create_pages()
    Install->>Install: setup_environment() (initial setup)
    
    WP->>Install: init hook (priority 5)
    Install->>Install: check_version()
    Install->>Install: Compare DB version
    
    alt Database update needed
        Install->>AS: Schedule update callbacks via Action Scheduler
        AS->>Install: Execute update callbacks `wc_update_XXX_YYY`
        Install->>DB: Perform schema/data updates
        Install->>Install: update_db_version()
    end
    
    alt New Install
        Install->>WP: Fire `woocommerce_newly_installed`
        Install->>Container: Enable High-Performance Order Storage (HPOS) if appropriate
        Install->>Install: Add "coming soon" flags
        Install->>Install: Enable email improvements
    end
```

### Database Updates

- Database updates are mapped by version in the static `$db_updates` array inside `WC_Install`.  
- Updates are run asynchronously on scheduled background jobs powered by the Action Scheduler library.
- Actual update functions are located in `includes/wc-update-functions.php`.

Example update callback array snippet:

```php
private static $db_updates = array(
    '7.5.0' => array(
        'wc_update_750_add_columns_to_order_stats_table',
        'wc_update_750_disable_new_product_management_experience',
    ),
    '10.7.0' => array(
        'wc_update_1070_disable_hpos_sync_on_read',
    ),
);
```

Sources: [plugins/woocommerce/includes/class-wc-install.php:49-470](), [plugins/woocommerce/includes/wc-update-functions.php:1-17]()

---

## Package Dependencies

The WooCommerce plugin is built on several key PHP and JavaScript dependencies managed via Composer and pnpm:

### PHP Dependencies (from `composer.json`)

| Package                   | Purpose                                   |
|---------------------------|-------------------------------------------|
| `automattic/jetpack-autoloader` | Unified autoloading integration for Jetpack and WooCommerce packages |
| `automattic/jetpack-connection`  | Jetpack authentication and connection utilities |
| `woocommerce/action-scheduler`   | Background job/queue processing for async tasks |
| `maxmind-db/reader`              | GeoIP IP location database reading |
| `opis/json-schema`              | JSON schema validation for REST data |
| `wordpress/abilities-api`        | Feature and capabilities API |
| `wordpress/mcp-adapter`          | Model Context Protocol adapter |

Sources: [plugins/woocommerce/composer.json:45-60]()

### JavaScript Packages (from `package.json`)

The plugin builds three primary JavaScript packages separately, then integrates their output assets:

| Package                | Description                     |
|------------------------|---------------------------------|
| `@woocommerce/admin-library` | React-based admin interface components |
| `@woocommerce/block-library` | Gutenberg blocks for WooCommerce |
| `@woocommerce/classic-assets` | Legacy frontend scripts and styles |

The build orchestrated via pnpm scripts supports parallel builds, caching, and asset compilation.

Sources: [plugins/woocommerce/package.json:13-43]()

---

## Build System

WooCommerce uses a multi-stage build process coordinated by pnpm scripts:

```mermaid
graph TB
    subgraph "Build Commands"
        BuildMain["pnpm build"]
        BuildAdmin["pnpm build:admin"]
        BuildBlocks["pnpm build:blocks"]
        BuildClassic["pnpm build:classic-assets"]
    end
    
    subgraph "Dependencies"
        AdminLib["@woocommerce/admin-library"]
        BlockLib["@woocommerce/block-library"]
        ClassicLib["@woocommerce/classic-assets"]
    end
    
    subgraph "Build Output"
        AdminAssets["assets/client/admin/"]
        BlockAssets["assets/client/blocks/"]
        ClassicAssets["assets/css/ and assets/js/"]
    end
    
    BuildMain --> BuildAdmin
    BuildMain --> BuildBlocks
    BuildMain --> BuildClassic
    
    BuildAdmin -.-> AdminLib
    BuildBlocks -.-> BlockLib
    BuildClassic -.-> ClassicLib
    
    AdminLib --> AdminAssets
    BlockLib --> BlockAssets
    ClassicLib --> ClassicAssets
```

- The build process includes transpiling JavaScript with Babel and Webpack bundling.
- Assets are compiled and copied to the plugin’s `assets/` directory.
- `wp-textdomain` is run post-build to extract translatable strings.

Sources: [plugins/woocommerce/package.json:13-24]()

---

## Testing Infrastructure

WooCommerce maintains a rich testing suite covering PHP, JavaScript, REST API, E2E, and performance tests:

| Test Type          | Tool           | Command           | Location                    |
|--------------------|----------------|-------------------|-----------------------------|
| PHP Unit Tests     | PHPUnit        | `pnpm test:php`   | `tests/php/` and `tests/legacy/unit-tests` |
| JS Unit Tests      | Jest           | `pnpm test:unit`  | Package-specific test files |
| End-to-End Tests   | Playwright     | `pnpm test:e2e`   | `tests/e2e-pw/`             |
| API Tests          | Playwright     | `pnpm test:api`   | API test dirs under e2e     |
| Performance Tests  | k6             | `pnpm test:perf`  | `tests/performance/`        |

Test environment setup leverages `@wordpress/env` with Docker, supporting multiple WordPress and PHP versions, and different configurations like HPOS on/off.

Sources: [plugins/woocommerce/package.json:56-87]()

---

## Configuration Files

Various configuration files are present in the plugin root to facilitate standards, build, and test automation:

| File              | Purpose                                |
|-------------------|----------------------------------------|
| `phpcs.xml`       | PHP CodeSniffer rules for WordPress PHP standards |
| `phpunit.xml`     | PHPUnit testing configuration           |
| `phpstan.neon`    | Static analysis via PHPStan              |
| `composer.json`   | Composer PHP dependency management      |
| `package.json`    | JS package management and scripts       |
| `.wp-env.json`    | Local WordPress dev environment config  |
| `wireit` config   | Build caching and incremental tooling   |

Sources: [plugins/woocommerce/composer.json:1-207](), [plugins/woocommerce/package.json:1-96]()

---

This overview covers the fundamental architecture of the WooCommerce core plugin. For deep technical details and specific subsystem explanations, refer to the child pages:

- [Plugin Architecture and Initialization](#3.1)  
- [Dependency Injection Container](#3.2)  
- [Installation and Update System](#3.3)  
- [Feature Management System](#3.4)  
- [Database Schema Management](#3.5)  

---

# Summary Diagram: Plugin Start to Core Classes

```mermaid
graph TD
    WP["WordPress Plugin System"]
    ENTRY["woocommerce.php (plugin entry file)"]
    AUTOLOADER["src/Autoloader.php (PSR-4)"]
    PACKAGES["src/Packages.php (Jetpack packages)"]
    WC_CLASS["includes/class-woocommerce.php (WooCommerce class)"]
    CONTAINER["Automattic\\WooCommerce\\Container (DI container)"]
    WC_FUNC["WC() function (Singleton accessor)"]
    CONTAINER_FUNC["wc_get_container() (Service container accessor)"]

    WP --> ENTRY
    ENTRY --> AUTOLOADER
    ENTRY --> PACKAGES
    ENTRY --> WC_CLASS
    ENTRY --> CONTAINER
    ENTRY --> WC_FUNC
    ENTRY --> CONTAINER_FUNC

    WC_FUNC --> WC_CLASS
    CONTAINER_FUNC --> CONTAINER
```

# Summary Diagram: Lifecycle and Key Subsystems

```mermaid
graph LR
    WC["WooCommerce Singleton"]
    Session["WC_Session Management"]
    Query["WC_Query Custom Queries"]
    Features["FeaturesController"]
    HPOS["CustomOrdersTableController"]
    BatchProc["BatchProcessingController"]
    ProductCache["ProductCacheController"]
    EmailImprov["EmailImprovements"]
    MCP["MCPAdapterProvider"]
    Container["Dependency Injection Container"]

    WC --> Session
    WC --> Query
    WC --> Container

    Container --> Features
    Container --> HPOS
    Container --> BatchProc
    Container --> ProductCache
    Container --> EmailImprov
    Container --> MCP
```

Sources:  
[plugins/woocommerce/woocommerce.php:1-68]()  
[plugins/woocommerce/includes/class-woocommerce.php:48-648]()  
[plugins/woocommerce/includes/class-wc-install.php:49-470]()  
[plugins/woocommerce/includes/wc-update-functions.php:1-17]()  
[plugins/woocommerce/package.json:13-43]()  
[plugins/woocommerce/composer.json:45-60]()

---

