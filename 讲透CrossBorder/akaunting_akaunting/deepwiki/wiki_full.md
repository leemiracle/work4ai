# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.gitignore](.gitignore)
- [.htaccess](.htaccess)
- [app/Abstracts/Factory.php](app/Abstracts/Factory.php)
- [app/Abstracts/ImportMultipleSheets.php](app/Abstracts/ImportMultipleSheets.php)
- [app/Abstracts/Job.php](app/Abstracts/Job.php)
- [app/Abstracts/JobShouldQueue.php](app/Abstracts/JobShouldQueue.php)
- [app/Http/Kernel.php](app/Http/Kernel.php)
- [app/Http/Middleware/AddWWWAuthenticateHeader.php](app/Http/Middleware/AddWWWAuthenticateHeader.php)
- [app/Http/Middleware/Authenticate.php](app/Http/Middleware/Authenticate.php)
- [app/Http/Middleware/AuthenticateOnceWithDynamicApi.php](app/Http/Middleware/AuthenticateOnceWithDynamicApi.php)
- [app/Http/Middleware/AuthenticateOnceWithOAuth.php](app/Http/Middleware/AuthenticateOnceWithOAuth.php)
- [app/Http/Middleware/IdentifyCompany.php](app/Http/Middleware/IdentifyCompany.php)
- [app/Providers/Macro.php](app/Providers/Macro.php)
- [app/Providers/Queue.php](app/Providers/Queue.php)
- [app/Providers/Route.php](app/Providers/Route.php)
- [app/Traits/Companies.php](app/Traits/Companies.php)
- [app/Traits/Sources.php](app/Traits/Sources.php)
- [app/Utilities/Modules.php](app/Utilities/Modules.php)
- [app/Utilities/QueueCollection.php](app/Utilities/QueueCollection.php)
- [app/Utilities/helpers.php](app/Utilities/helpers.php)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [config/app.php](config/app.php)
- [config/debugbar.php](config/debugbar.php)
- [config/ide-helper.php](config/ide-helper.php)
- [config/version.php](config/version.php)
- [modules/.gitkeep](modules/.gitkeep)
- [nginx.example.com.conf](nginx.example.com.conf)
- [overrides/Illuminate/View/Concerns/ManagesStacks.php](overrides/Illuminate/View/Concerns/ManagesStacks.php)
- [routes/web.php](routes/web.php)

</details>



## Purpose and Scope

Akaunting is an open-source, web-based multi-tenant accounting platform designed for small businesses and freelancers. Built upon a **Laravel 10** backend [composer.json:55]() and a hybrid **Vue.js** frontend, Akaunting covers core financial and business domains including invoicing, bill tracking, banking transactions, contact management (customers and vendors), and an extensible module marketplace.

This document serves as the parent overview page introducing Akaunting's architecture and major subsystems. For deep technical details, refer to the child pages:
- For framework architecture, routing, and middleware stacks, see [Core Framework and Architecture](#1.1).
- For company isolation and tenancy mechanics, see [Multi-tenancy System](#1.2).
- For security layers, WAF, authentication, and RBAC, see [Security and Authorization](#1.3).
- For installation pipelines, setup wizards, and update workflows, see [Installation, Setup Wizard, and Updates](#1.4).

Sources: [`composer.json:1-79`](), [`config/version.php:1-25`]()

---

## System Architecture

Akaunting employs a layered architecture separating infrastructure, tenant management, core business logic, and presentation layers. The platform runs on PHP 8.1+ [composer.json:16]() and integrates robust third-party packages for security (`akaunting/laravel-firewall`), modularity (`akaunting/laravel-module`), permission management (`santigarcor/laratrust`), and configuration (`akaunting/laravel-setting`).

```mermaid
graph TB
    subgraph "Infrastructure Layer"
        PHP["PHP 8.1+ Runtime Engine"]
        Laravel["App\Http\Kernel<br/>Laravel 10 Framework"]
        Database[("Database<br/>MySQL / PostgreSQL / SQLite")]
    end

    subgraph "Tenant & Security Layer"
        IdentifyCompany["App\Http\Middleware\IdentifyCompany<br/>company.identify"]
        CompanyModel["App\Models\Common\Company<br/>Tenant Root"]
        Firewall["Akaunting\Firewall\Provider<br/>WAF Security"]
        Laratrust["Santigarcor\Laratrust<br/>RBAC Authorization"]
    end

    subgraph "Core Business Domains"
        Document["App\Models\Document\Document<br/>Invoices & Bills"]
        Transaction["App\Models\Banking\Transaction<br/>Income & Expenses"]
        Contact["App\Models\Common\Contact<br/>Customers & Vendors"]
        Module["App\Utilities\Modules<br/>App Marketplace"]
    end

    PHP --> Laravel
    Laravel --> Firewall
    Firewall --> IdentifyCompany
    IdentifyCompany --> CompanyModel
    CompanyModel --> Laratrust
    CompanyModel --> Document
    CompanyModel --> Transaction
    CompanyModel --> Contact
    CompanyModel --> Module
    Document --> Database
    Transaction --> Database
    Contact --> Database
```

Sources: [`composer.json:15-78`](), [`app/Http/Kernel.php:32-145`](), [`app/Utilities/Modules.php:1-93`]()

---

## Core Framework and Architecture

Akaunting is powered by Laravel 10, relying on Composer for dependency management and custom installer paths to mount modules into the `modules/` directory [`composer.json:90-98`]. The application's HTTP pipeline is organized into route groups (`web`, `admin`, `portal`, `api`, `signed`) defined in `App\Http\Kernel` [`app/Http/Kernel.php:32-145`]. Global helpers, event listeners, and service providers (such as `App\Providers\Queue`) coordinate asynchronous job execution, multi-tenant payload injection, and package bootstrapping [`app/Providers/Queue.php:30-128`].

For detailed information on dependency wiring, service providers, middleware stacks, and HTTP routing, see [Core Framework and Architecture](#1.1).

Sources: [`composer.json:30-127`](), [`app/Http/Kernel.php:1-191`](), [`app/Providers/Queue.php:1-130`]()

---

## Multi-tenancy System

Multi-tenancy in Akaunting is structured around the `App\Models\Common\Company` model, which acts as the tenant root. Incoming requests pass through `App\Http\Middleware\IdentifyCompany` (`company.identify`), which resolves the current company context and binds it to the service container [`app/Http/Kernel.php:179`]. Business models inherit tenant scoping via global Eloquent scopes, ensuring all database queries are automatically segregated by `company_id`. Helpers like `company()` and `company_id()` provide global access to the active tenant state [`app/Utilities/helpers.php:74-114`].

For detailed information on tenant isolation, global scopes, and the `Tenants` trait, see [Multi-tenancy System](#1.2).

Sources: [`app/Http/Kernel.php:179`](), [`app/Utilities/helpers.php:74-114`]()

---

## Security and Authorization

Security is enforced through a multi-layered defense model. A Web Application Firewall (`akaunting/laravel-firewall`) monitors requests against XSS, SQL injection, and local file inclusion threats [`composer.json:32`, `app/Http/Kernel.php:43`]. Authentication is handled via Laravel Sanctum for APIs and session guards for web UI [`composer.json:56`]. Authorization relies on **Laratrust** (`santigarcor/laratrust`), mapping users to `App\Models\Auth\Role` and `App\Models\Auth\Permission` instances [`composer.json:69`]. Additional middleware guards enforce subscription plan limits (`plan.limits`) and module subscription compliance (`module.subscription`) [`app/Http/Kernel.php:183-184`].

For detailed information on WAF configuration, RBAC permissions, and plan limit enforcement, see [Security and Authorization](#1.3).

Sources: [`composer.json:32,56,69`](), [`app/Http/Kernel.php:43,183-184`]()

---

## Installation, Setup Wizard, and Updates

Akaunting supports both web-based installation wizards and Artisan command-line setup routines. The installation pipeline verifies server requirements (PHP extensions and file permissions), generates environment configuration (`.env`), initializes database schemas and seeders, and launches the initial company onboarding wizard. Core and module updates are managed via automated download, extraction, and migration jobs executed through console utilities and version configuration (`config/version.php`) [`config/version.php:1-25`].

For detailed information on the installation workflow, requirement checks, and update procedures, see [Installation, Setup Wizard, and Updates](#1.4).

Sources: [`config/version.php:1-25`](), [`composer.json:1-171`]()

---

# Page: Core Framework and Architecture

# Core Framework and Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.gitignore](.gitignore)
- [.htaccess](.htaccess)
- [app/Abstracts/Http/Controller.php](app/Abstracts/Http/Controller.php)
- [app/Http/Controllers/Api/Common/Translations.php](app/Http/Controllers/Api/Common/Translations.php)
- [app/Http/Controllers/Portal/Payments.php](app/Http/Controllers/Portal/Payments.php)
- [app/Http/Kernel.php](app/Http/Kernel.php)
- [app/Listeners/Auth/Login.php](app/Listeners/Auth/Login.php)
- [app/Listeners/Auth/Logout.php](app/Listeners/Auth/Logout.php)
- [app/Listeners/Report/AddAccounts.php](app/Listeners/Report/AddAccounts.php)
- [app/Listeners/Report/AddBasis.php](app/Listeners/Report/AddBasis.php)
- [app/Listeners/Report/AddCustomers.php](app/Listeners/Report/AddCustomers.php)
- [app/Listeners/Report/AddDate.php](app/Listeners/Report/AddDate.php)
- [app/Listeners/Report/AddDiscount.php](app/Listeners/Report/AddDiscount.php)
- [app/Listeners/Report/AddExpenseCategories.php](app/Listeners/Report/AddExpenseCategories.php)
- [app/Listeners/Report/AddIncomeCategories.php](app/Listeners/Report/AddIncomeCategories.php)
- [app/Listeners/Report/AddIncomeExpenseCategories.php](app/Listeners/Report/AddIncomeExpenseCategories.php)
- [app/Listeners/Report/AddPeriod.php](app/Listeners/Report/AddPeriod.php)
- [app/Listeners/Report/AddSearchString.php](app/Listeners/Report/AddSearchString.php)
- [app/Listeners/Report/AddVendors.php](app/Listeners/Report/AddVendors.php)
- [app/Listeners/Update/V30/Version3013.php](app/Listeners/Update/V30/Version3013.php)
- [app/Listeners/Update/V30/Version3014.php](app/Listeners/Update/V30/Version3014.php)
- [app/Listeners/Update/V32/Version322.php](app/Listeners/Update/V32/Version322.php)
- [app/Providers/App.php](app/Providers/App.php)
- [app/Providers/Event.php](app/Providers/Event.php)
- [app/Providers/Macro.php](app/Providers/Macro.php)
- [app/Providers/Route.php](app/Providers/Route.php)
- [app/Reports/DiscountSummary.php](app/Reports/DiscountSummary.php)
- [app/Utilities/Overrider.php](app/Utilities/Overrider.php)
- [app/View/Components/DeleteButton.php](app/View/Components/DeleteButton.php)
- [app/View/Components/DeleteLink.php](app/View/Components/DeleteLink.php)
- [app/View/Components/Table/Tr.php](app/View/Components/Table/Tr.php)
- [app/View/Components/Tooltip.php](app/View/Components/Tooltip.php)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [config/api.php](config/api.php)
- [config/app.php](config/app.php)
- [config/auth.php](config/auth.php)
- [config/broadcasting.php](config/broadcasting.php)
- [config/cache.php](config/cache.php)
- [config/charts.php](config/charts.php)
- [config/cors.php](config/cors.php)
- [config/database.php](config/database.php)
- [config/filesystems.php](config/filesystems.php)
- [config/ide-helper.php](config/ide-helper.php)
- [config/mail.php](config/mail.php)
- [config/queue.php](config/queue.php)
- [config/services.php](config/services.php)
- [config/session.php](config/session.php)
- [config/view.php](config/view.php)
- [database/migrations/2026_09_12_000000_core_v324.php](database/migrations/2026_09_12_000000_core_v324.php)
- [modules/.gitkeep](modules/.gitkeep)
- [nginx.example.com.conf](nginx.example.com.conf)
- [overrides/Illuminate/View/Concerns/ManagesStacks.php](overrides/Illuminate/View/Concerns/ManagesStacks.php)
- [phpunit.xml](phpunit.xml)
- [public/.htaccess](public/.htaccess)
- [public/index.php](public/index.php)
- [resources/lang/en-GB/updates.php](resources/lang/en-GB/updates.php)
- [resources/views/components/delete-button.blade.php](resources/views/components/delete-button.blade.php)
- [resources/views/components/reports/detail/table/header.blade.php](resources/views/components/reports/detail/table/header.blade.php)
- [resources/views/components/reports/filter.blade.php](resources/views/components/reports/filter.blade.php)
- [resources/views/components/table/actions.blade.php](resources/views/components/table/actions.blade.php)
- [resources/views/components/tooltip.blade.php](resources/views/components/tooltip.blade.php)
- [resources/views/portal/invoices/finish.blade.php](resources/views/portal/invoices/finish.blade.php)
- [resources/views/portal/payments/preview.blade.php](resources/views/portal/payments/preview.blade.php)
- [resources/views/portal/payments/show.blade.php](resources/views/portal/payments/show.blade.php)
- [resources/views/portal/payments/signed.blade.php](resources/views/portal/payments/signed.blade.php)
- [resources/views/vendor/money/components/money.blade.php](resources/views/vendor/money/components/money.blade.php)
- [routes/api.php](routes/api.php)
- [routes/common.php](routes/common.php)
- [routes/guest.php](routes/guest.php)
- [routes/install.php](routes/install.php)
- [routes/portal.php](routes/portal.php)
- [routes/signed.php](routes/signed.php)
- [routes/web.php](routes/web.php)
- [tests/CreatesApplication.php](tests/CreatesApplication.php)
- [tests/Feature/Common/ReportsTest.php](tests/Feature/Common/ReportsTest.php)
- [tests/Feature/Document/DocumentTaxRateTest.php](tests/Feature/Document/DocumentTaxRateTest.php)
- [tests/TestCase.php](tests/TestCase.php)
- [tests/Unit/ExampleTest.php](tests/Unit/ExampleTest.php)

</details>



This document describes Akaunting's foundational framework layer, including its Laravel 10 base, dependency management via Composer, the multi-layered middleware stack, HTTP routing configuration, event/listener wiring, and integration with third-party packages. For multi-tenancy implementation details, see [Multi-tenancy System](#1.2). For security-specific middleware and authorization, see [Security and Authorization](#1.3).

---

## Laravel 10 Foundation

Akaunting is built on **Laravel 10.x**, a modern PHP framework that provides the architectural foundation for the entire application. The framework selection is declared in `[composer.json:55]()` as `"laravel/framework": "^10.0"`.

### PHP Requirements

The application requires **PHP 8.1 or higher** with specific extensions:

| Extension | Purpose |
|-----------|---------|
| `bcmath` | Arbitrary precision mathematics for financial calculations |
| `ctype` | Character type checking |
| `curl` | HTTP client for external API calls |
| `dom` | XML DOM manipulation |
| `fileinfo` | File type detection |
| `intl` | Internationalization support |
| `gd` | Image processing |
| `json` | JSON encoding/decoding |
| `mbstring` | Multibyte string handling |
| `openssl` | Encryption and secure communications |
| `tokenizer` | PHP tokenizer for parsing |
| `xml` | XML processing |
| `zip` | Archive handling for modules |

Sources: `[composer.json:16-29]()`

### Application Configuration

The core application configuration is centralized in `[config/app.php]()`. Key configuration aspects:

- **Application Name**: `env('APP_NAME', 'Akaunting')` — `[config/app.php:17]()`
- **Installation Status**: `env('APP_INSTALLED', false)` — `[config/app.php:19]()`
- **Eager Loading**: `env('APP_EAGER_LOAD', true)` — `[config/app.php:23]()`
- **Default Timezone**: `env('APP_TIMEZONE', 'UTC')` — `[config/app.php:90]()`
- **Default Locale**: `env('APP_LOCALE', 'en-GB')` — `[config/app.php:103]()`
- **API Throttle**: `env('APP_THROTTLES_API', '60')` requests per minute — `[config/app.php:26]()`

Sources: `[config/app.php:1-223]()`

---

## Dependency Management Architecture

Akaunting uses Composer for dependency management with a carefully curated set of packages organized into three categories: Akaunting-specific packages, Laravel ecosystem packages, and third-party integrations.

### Dependency Graph

```mermaid
graph TB
    subgraph "Akaunting Core Packages"
        AkauntingApex["akaunting/laravel-apexcharts"]
        AkauntingFirewall["akaunting/laravel-firewall"]
        AkauntingLanguage["akaunting/laravel-language"]
        AkauntingMenu["akaunting/laravel-menu"]
        AkauntingModule["akaunting/laravel-module"]
        AkauntingMoney["akaunting/laravel-money"]
        AkauntingSetting["akaunting/laravel-setting"]
        AkauntingVersion["akaunting/laravel-version"]
    end
    
    subgraph "Laravel Ecosystem"
        LaravelFramework["laravel/framework"]
        LaravelSanctum["laravel/sanctum"]
        LaravelUI["laravel/ui"]
        Livewire["livewire/livewire"]
    end
    
    subgraph "Security & Authorization"
        Laratrust["santigarcor/laratrust"]
        Bugsnag["bugsnag/bugsnag-laravel"]
        Sentry["sentry/sentry-laravel"]
    end
    
    subgraph "Document & Data Processing"
        DomPDF["barryvdh/laravel-dompdf"]
        Excel["maatwebsite/excel"]
        Markdown["graham-campbell/markdown"]
        Image["intervention/image"]
    end
    
    LaravelFramework --> AkauntingModule
    LaravelFramework --> Livewire
    LaravelFramework --> Laratrust
```

Sources: `[composer.json:15-79]()`, `[composer.lock:8-183]()`

### Akaunting-Specific Packages

Akaunting maintains custom Laravel packages that extend the framework with business-specific functionality:

| Package | Version | Purpose |
|---------|---------|---------|
| `akaunting/laravel-apexcharts` | ^3.0 | Server-side chart generation for dashboards — `[composer.json:30]()` |
| `akaunting/laravel-debugbar-collector` | ^2.0 | Custom debug collectors for development — `[composer.json:31]()` |
| `akaunting/laravel-firewall` | ^2.0 | Web Application Firewall (WAF) with XSS/SQLi detection — `[composer.json:32]()` |
| `akaunting/laravel-language` | ^1.0 | Automatic language detection and switching — `[composer.json:33]()` |
| `akaunting/laravel-menu` | ^3.0 | Dynamic menu and sidebar management — `[composer.json:34]()` |
| `akaunting/laravel-module` | ^4.0 | Module loading, installation, and lifecycle management — `[composer.json:35]()` |
| `akaunting/laravel-money` | ^5.0 | Currency formatting and conversion — `[composer.json:36]()` |
| `akaunting/laravel-mutable-observer` | ^2.0 | Mutable Eloquent observers for conditional event handling — `[composer.json:37]()` |
| `akaunting/laravel-setting` | ^1.2 | Persistent key-value settings storage — `[composer.json:38]()` |
| `akaunting/laravel-sortable` | ^2.0 | Sortable Eloquent models and Blade directives — `[composer.json:39]()` |
| `akaunting/laravel-version` | ^1.0 | Version comparison and update detection — `[composer.json:40]()` |

Sources: `[composer.json:30-40]()`

---

## Middleware Stack Architecture

Akaunting implements a multi-layer middleware system (`App\Http\Kernel`) that processes every HTTP request through distinct security, tenant identification, and business logic layers.

### Middleware Execution Flow

```mermaid
graph TB
    Request["HTTP Request"] --> Global["App\Http\Kernel::$middleware"]
    Global --> Web["Middleware Group: web"]
    Web --> RouteGroup["Route Middleware: admin / api / portal"]
    RouteGroup --> IdentifyCompany["App\Http\Middleware\IdentifyCompany"]
    IdentifyCompany --> Auth["App\Http\Middleware\Authenticate"]
    Auth --> Permissions["Laratrust\Middleware\LaratrustPermission"]
    Permissions --> ReadOnly["App\Http\Middleware\CheckForReadOnlyMode"]
    ReadOnly --> Controller["Controller Action"]
```

Sources: `[app/Http/Kernel.php:16-145]()`

### Global Middleware

The global middleware stack runs on every request:

```php
protected $middleware = [
    \App\Http\Middleware\TrustHosts::class,
    \App\Http\Middleware\TrustProxies::class,
    \App\Http\Middleware\DisableQuic::class,
    \Illuminate\Http\Middleware\HandleCors::class,
    \Illuminate\Foundation\Http\Middleware\CheckForMaintenanceMode::class,
    \Illuminate\Foundation\Http\Middleware\ValidatePostSize::class,
    \App\Http\Middleware\TrimStrings::class,
    \Illuminate\Foundation\Http\Middleware\ConvertEmptyStringsToNull::class,
];
```

Sources: `[app/Http/Kernel.php:16-25]()`

### Middleware Groups and Aliases

Akaunting defines groups such as `web`, `api`, `admin`, `portal`, `signed`, and `common`. Key middleware aliases mapped in `[app/Http/Kernel.php:154-192]()` include:
- `company.identify` → `App\Http\Middleware\IdentifyCompany::class`
- `plan.limits` → `App\Http\Middleware\RedirectIfHitPlanLimits::class`
- `read.only` → `App\Http\Middleware\CheckForReadOnlyMode::class`
- `permission` → `Laratrust\Middleware\LaratrustPermission::class`

Sources: `[app/Http/Kernel.php:32-192]()`

---

## Service Provider Registration

Akaunting registers framework and custom application service providers via `[config/app.php:156-201]()`. Custom providers handle event binding, macros, model observers, route mapping, and view composition.

### Custom Application Providers

| Provider | Purpose |
|----------|---------|
| `App\Providers\App` | Application-level bootstrapping and configuration |
| `App\Providers\Auth` | Custom authentication logic and guards |
| `App\Providers\Binding` | Service container bindings |
| `App\Providers\Blade` | Custom Blade directives and components |
| `App\Providers\Event` | Event listener registration |
| `App\Providers\Macro` | Laravel macro extensions |
| `App\Providers\Observer` | Eloquent model observers |
| `App\Providers\Queue` | Queue configuration and job handling |
| `App\Providers\Route` | Route registration and configuration |
| `App\Providers\Validation` | Custom validation rules |
| `App\Providers\ViewComposer` | View composer bindings for shared data |

Sources: `[config/app.php:189-201]()`

---

## Event and Listener Wiring

Event-driven architecture is coordinated through `App\Providers\Event`, which extends Laravel's `EventServiceProvider` (`[app/Providers/Event.php:5-8]()`). It maps core business domain events to their corresponding listeners and subscribers.

### Event Mapping Implementation

Events such as document creation (`App\Events\Document\DocumentCreated`), payment reception (`App\Events\Document\PaymentReceived`), and installation updates (`App\Events\Install\UpdateFinished`) trigger sequences of listeners. For instance, `UpdateFinished` maps to update version migrations and history loggers (`[app/Providers/Event.php:15-38]()`).

```mermaid
graph LR
    UpdateFinished["App\Events\Install\UpdateFinished"] --> Version300["App\Listeners\Update\V30\Version300"]
    UpdateFinished --> Version320["App\Listeners\Update\V32\Version320"]
    DocumentCreated["App\Events\Document\DocumentCreated"] --> CreateHistory["App\Listeners\Document\CreateDocumentCreatedHistory"]
    DocumentCreated --> IncreaseNumber["App\Listeners\Document\IncreaseNextDocumentNumber"]
    PaymentReceived["App\Events\Document\PaymentReceived"] --> CreateTransaction["App\Listeners\Document\CreateDocumentTransaction"]
```

Sources: `[app/Providers/Event.php:14-134]()`

### Event Subscribers

`App\Providers\Event` also registers subscribers (such as report filter and category binders) under the `$subscribe` property (`[app/Providers/Event.php:141-158]()`).

Sources: `[app/Providers/Event.php:1-159]()`

---

## Autoloading Configuration and Overrides

Akaunting uses PSR-4 autoloading with custom namespace mappings and vendor exclusions in `[composer.json:99-127]()`.

### PSR-4 Namespace Mappings & Exclusions

```json
"autoload": {
    "psr-4": {
        "App\\": ["app/"],
        "Akaunting\\Module\\Commands\\": "overrides/akaunting/laravel-module/Commands/",
        "Database\\Factories\\": "database/factories/",
        "Database\\Seeds\\": "database/seeds/",
        "Illuminate\\Translation\\": "overrides/Illuminate/Translation/",
        "Illuminate\\View\\Concerns\\": "overrides/Illuminate/View/Concerns/",
        "Livewire\\": "overrides/livewire/livewire/",
        "Maatwebsite\\Excel\\": "overrides/maatwebsite/excel/",
        "Modules\\": "modules/",
        "Symfony\\Component\\Process\\": "overrides/symfony/process/"
    },
    "files": [
        "app/Utilities/helpers.php"
    ]
}
```

Vendors classes are excluded via `"exclude-from-classmap"` to prioritize localized overrides in `overrides/` (`[composer.json:112-123]()`).

Sources: `[composer.json:99-127]()`

---

## HTTP Routing Architecture

Routing is partitioned into multiple dedicated files (`routes/web.php`, `routes/admin.php`, `routes/api.php`, `routes/portal.php`, `routes/signed.php`, and `routes/modules/`). Livewire script routing is explicitly defined to handle subdirectory deployments:

```php
Livewire::setScriptRoute(function ($handle) {
    $base = request()->getBasePath();
    return Route::get($base . '/vendor/livewire/livewire/dist/livewire.min.js', $handle);
});
```

Sources: `[routes/web.php:12-16]()`

---

## Third-Party Package Integrations

Key packages integrated into the core architecture include:
- **Livewire 3.x**: Powers dynamic frontend components (`[composer.json:63]()`).
- **Laratrust**: Implements Role-Based Access Control via middleware (`[composer.json:69]()`, `[app/Http/Kernel.php:190-192]()`).
- **Laravel Firewall**: Provides WAF and threat mitigation (`[composer.json:32]()`, `[app/Http/Kernel.php:43]()`).
- **Laravel Money**: Manages multi-currency formatting and conversions (`[composer.json:36]()`, `[app/Utilities/Overrider.php:65]()`).

Sources: `[composer.json:32-69]()`, `[app/Http/Kernel.php:43-192]()`

---

# Page: Multi-tenancy System

# Multi-tenancy System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Abstracts/Model.php](app/Abstracts/Model.php)
- [app/Console/Commands/StorageTempClear.php](app/Console/Commands/StorageTempClear.php)
- [app/Events/Common/CompanyDeleted.php](app/Events/Common/CompanyDeleted.php)
- [app/Events/Common/CompanyDeleting.php](app/Events/Common/CompanyDeleting.php)
- [app/Exceptions/Common/LastDashboard.php](app/Exceptions/Common/LastDashboard.php)
- [app/Exceptions/Common/NotUserDashboard.php](app/Exceptions/Common/NotUserDashboard.php)
- [app/Http/Middleware/AddXHeader.php](app/Http/Middleware/AddXHeader.php)
- [app/Http/Middleware/ValidateSignature.php](app/Http/Middleware/ValidateSignature.php)
- [app/Http/Requests/Module/Install.php](app/Http/Requests/Module/Install.php)
- [app/Jobs/Auth/CreatePermission.php](app/Jobs/Auth/CreatePermission.php)
- [app/Jobs/Auth/CreateRole.php](app/Jobs/Auth/CreateRole.php)
- [app/Jobs/Auth/DeletePermission.php](app/Jobs/Auth/DeletePermission.php)
- [app/Jobs/Auth/DeleteRole.php](app/Jobs/Auth/DeleteRole.php)
- [app/Jobs/Auth/DeleteUser.php](app/Jobs/Auth/DeleteUser.php)
- [app/Jobs/Auth/UpdatePermission.php](app/Jobs/Auth/UpdatePermission.php)
- [app/Jobs/Auth/UpdateRole.php](app/Jobs/Auth/UpdateRole.php)
- [app/Jobs/Common/DeleteCompany.php](app/Jobs/Common/DeleteCompany.php)
- [app/Jobs/Common/DeleteDashboard.php](app/Jobs/Common/DeleteDashboard.php)
- [app/Jobs/Common/UpdateDashboard.php](app/Jobs/Common/UpdateDashboard.php)
- [app/Jobs/Install/CopyFiles.php](app/Jobs/Install/CopyFiles.php)
- [app/Jobs/Install/DownloadFile.php](app/Jobs/Install/DownloadFile.php)
- [app/Jobs/Install/UnzipFile.php](app/Jobs/Install/UnzipFile.php)
- [app/Listeners/Common/ClearPlansCache.php](app/Listeners/Common/ClearPlansCache.php)
- [app/Listeners/Module/FinishUninstallation.php](app/Listeners/Module/FinishUninstallation.php)
- [app/Listeners/Report/AddGroup.php](app/Listeners/Report/AddGroup.php)
- [app/Models/Auth/Permission.php](app/Models/Auth/Permission.php)
- [app/Models/Auth/Role.php](app/Models/Auth/Role.php)
- [app/Models/Auth/User.php](app/Models/Auth/User.php)
- [app/Models/Common/Company.php](app/Models/Common/Company.php)
- [app/Models/Setting/Setting.php](app/Models/Setting/Setting.php)
- [app/Scopes/Company.php](app/Scopes/Company.php)
- [app/Scopes/Contact.php](app/Scopes/Contact.php)
- [app/Scopes/Document.php](app/Scopes/Document.php)
- [app/Scopes/Transaction.php](app/Scopes/Transaction.php)
- [app/Traits/Scopes.php](app/Traits/Scopes.php)
- [app/Traits/Tenants.php](app/Traits/Tenants.php)
- [database/factories/Category.php](database/factories/Category.php)
- [resources/lang/en-GB/customers.php](resources/lang/en-GB/customers.php)
- [resources/lang/en-GB/dashboards.php](resources/lang/en-GB/dashboards.php)

</details>



This document explains Akaunting's company-based multi-tenancy architecture, which enables multiple independent companies (tenants) to share a single application instance while maintaining strict data isolation. Each company's data is segregated using a `company_id` column, with automatic query filtering enforced through Eloquent global scopes.

For information about security and authorization within a company context, see [Security and Authorization](#1.3). For user management and company membership, see [User and Permission Management](#6.1).

---

## Architecture Overview

Akaunting implements a **shared database, single schema** multi-tenancy pattern where all companies store their data in the same database tables, distinguished by a `company_id` foreign key column. The system automatically filters all queries to include only the current company's data through a combination of global scopes, middleware, and context management.

```mermaid
graph TB
    Request["HTTP Request"] --> Middleware["App\Http\Middleware\IdentifyCompany"]
    Middleware --> SetContext["App\Models\Common\Company::makeCurrent()"]
    SetContext --> Container["Illuminate\Container\Container"]
    
    Query["Eloquent Query"] --> AbstractModel["App\Abstracts\Model"]
    AbstractModel --> TenantsTrait["App\Traits\Tenants"]
    TenantsTrait --> CompanyScope["App\Scopes\Company"]
    CompanyScope --> AddWhere["WHERE company_id = ?"]
    
    Container -.->|Reads Current ID| CompanyScope
    
    SetContext --> SettingLoader["setting()->setExtraColumns('company_id')"]
    SetContext --> Overrider["App\Utilities\Overrider::load()"]
    
    style Container fill:#f9f9f9
    style CompanyScope fill:#f9f9f9
    style TenantsTrait fill:#f9f9f9
```

**Multi-Tenancy Flow Diagram**

Sources: [app/Traits/Tenants.php:1-30](), [app/Abstracts/Model.php:21-26](), [app/Scopes/Company.php:10-51]()

---

## Core Components

### Company Model

The `App\Models\Common\Company` model serves as the central tenant entity. All business data models have a `company_id` foreign key referencing this table.

| Property | Description |
|----------|-------------|
| **Primary Key** | `id` |
| **Key Attributes** | `domain`, `enabled` |
| **Dynamic Attributes** | Settings loaded as attributes (e.g., `name`, `email`, `currency`) |
| **Relationships** | `users()`, `documents()`, `transactions()`, `accounts()`, `contacts()`, etc. |

**Key Methods:**

- `Company::makeCurrent()` - Establishes a company as the active tenant
- `Company::getCurrent()` - Retrieves the currently active company from the container
- `Company::forgetCurrent()` - Removes the current company from context
- `isCurrent()` / `isNotCurrent()` - Check if this company is the active tenant

Sources: [app/Models/Common/Company.php:25-248]()

### Tenants Trait

All models that require company scoping use the `App\Traits\Tenants` trait, which automatically applies the `App\Scopes\Company` global scope during the boot process.

```mermaid
graph LR
    Model["App\Abstracts\Model"] --> UsesTrait["use Tenants"]
    UsesTrait --> BootMethod["bootTenants()"]
    BootMethod --> AddScope["addGlobalScope(new App\Scopes\Company)"]
    
    Document["App\Models\Document\Document"] -.->|extends| Model
    Transaction["App\Models\Banking\Transaction"] -.->|extends| Model
    Contact["App\Models\Common\Contact"] -.->|extends| Model
    Category["App\Models\Setting\Category"] -.->|extends| Model
```

**Tenants Trait Integration**

The trait provides helper methods such as `isTenantable()` and `isNotTenantable()` to determine whether a model instance participates in multi-tenant filtering.

Sources: [app/Traits/Tenants.php:1-30](), [app/Abstracts/Model.php:21-26]()

### Company Global Scope

The `App\Scopes\Company` scope automatically adds `WHERE company_id = ?` clauses to all queries for tenanted models. This scope reads the current company ID from the application container using `company_id()`.

**Scope Application Example:**

```mermaid
sequenceDiagram
    participant C as Controller
    participant M as App\Abstracts\Model
    participant S as App\Scopes\Company
    participant D as Database
    participant A as Container
    
    C->>M: Document::query()
    M->>S: apply(Builder $builder, Model $model)
    S->>A: company_id()
    A-->>S: Active Company ID (e.g., 5)
    S->>S: scopeColumnExists() check
    S->>D: SELECT * FROM documents WHERE company_id = 5
    D-->>M: Filtered results
    M-->>C: Collection of Documents
```

**Query Scoping Sequence**

Sources: [app/Scopes/Company.php:10-51](), [app/Traits/Scopes.php:33-68]()

---

## Company Context Management

### IdentifyCompany Middleware

The `company.identify` middleware establishes the current company context for each request. It is applied to major route groups such as `api`, `common`, `admin`, `wizard`, `portal`, and `signed`.

The middleware resolves the company from session data, request parameters, domain mapping, or user default settings, and then invokes `Company::makeCurrent()` to bind the tenant to the application container.

Sources: [app/Models/Common/Company.php:25-28]()

### Setting Company Context Programmatically

```mermaid
graph TB
    Start[Company Resolution] --> LoadCompany["Company::find($id)"]
    LoadCompany --> MakeCurrent["company->makeCurrent()"]
    
    MakeCurrent --> Event1["event(new CompanyMakingCurrent)"]
    Event1 --> BindContainer["app->instance(Company::class, $this)"]
    BindContainer --> LoadSettings["setting()->setExtraColumns(['company_id' => $id])"]
    LoadSettings --> ForgetCache["setting()->forgetAll()"]
    ForgetCache --> ReloadSettings["setting()->load(true)"]
    ReloadSettings --> Override["Overrider::load()"]
    Override --> Event2["event(new CompanyMadeCurrent)"]
    
    style BindContainer fill:#f9f9f9
    style LoadSettings fill:#f9f9f9
```

**makeCurrent() Process Flow**

The `makeCurrent()` method fires lifecycle events (`CompanyMakingCurrent`, `CompanyMadeCurrent`), binds the instance, configures setting extra columns, and loads tenant-specific overrides.

Sources: [app/Models/Common/Company.php:25-87]()

---

## Data Isolation Mechanism

### Automatic Query Filtering

Every model extending `App\Abstracts\Model` inherits company scoping through `App\Traits\Tenants`. Specific tables such as `migrations`, `jobs`, `sessions`, `firewall_ips`, and `notifications` are explicitly skipped by `App\Scopes\Company` to prevent breaking system-level or user-centric features.

**Bypassing Company Scope:**

To query across all companies (e.g., for system maintenance or administrative tasks), use the `allCompanies()` scope defined on `App\Abstracts\Model`:

```php
// Normal query - filtered by current company
$documents = Document::all(); // WHERE company_id = 5

// Query all companies - removes global scope
$documents = Document::allCompanies()->get(); // No company_id filter
```

Sources: [app/Abstracts/Model.php:77-80](), [app/Scopes/Company.php:34-41]()

### Company Scope on Relationships

Relationships automatically inherit the company scope from their parent models because Eloquent relationship queries pass through the underlying model builders which have the `App\Scopes\Company` scope attached.

Sources: [app/Models/Common/Company.php:89-250](), [app/Abstracts/Model.php:55-58]()

---

## User-Company Relationships

Users can belong to multiple companies through a many-to-many relationship managed by the `App\Models\Auth\UserCompany` pivot table.

```mermaid
erDiagram
    USERS ||--o{ USER_COMPANIES : has
    COMPANIES ||--o{ USER_COMPANIES : has
    
    USERS {
        int id PK
        string email UK
        string name
        boolean enabled
    }
    
    USER_COMPANIES {
        int user_id FK
        int company_id FK
    }
    
    COMPANIES {
        int id PK
        string domain UK
        boolean enabled
    }
```

**User-Company Relationship Schema**

**User-Company Methods:**

| Method | Description |
|--------|-------------|
| `User::companies()` | Returns all companies the user belongs to via `UserCompany` |
| `Company::users()` | Returns all users belonging to the company |
| `User::setCompanyIds()` | Attaches `company_ids` attributes to the user instance |

Sources: [app/Models/Auth/User.php:23-79](), [app/Models/Common/Company.php:25-28]()

### Company Switching

When a user switches active companies, `Company::forgetCurrent()` clears the container instance and cached settings before invoking `makeCurrent()` on the target company.

Sources: [app/Models/Common/Company.php:25-87]()

---

## Company-Specific Settings

The `App\Models\Setting\Setting` model uses the company context to store and retrieve key-value configuration pairs per tenant. The `Company` boot process automatically loads common settings as dynamic attributes.

Sources: [app/Models/Setting/Setting.php:1-37](), [app/Models/Common/Company.php:71-87]()

---

## Preventing Cross-Tenant Data Leakage

### Models with Company Scope

Core financial and operational models such as `Document`, `Transaction`, `Contact`, `Account`, `Category`, `Tax`, `Currency`, and `Item` include `company_id` and apply `App\Scopes\Company`.

### Models Without Company Scope

Certain models like `App\Models\Auth\User`, `App\Models\Auth\Role`, and `App\Models\Auth\Permission` do not enforce `App\Scopes\Company` directly because users and global permissions span multiple companies or system contexts.

Sources: [app/Models/Auth/User.php:23-26](), [app/Models/Auth/Role.php:12-15](), [app/Models/Auth/Permission.php:11-14]()

---

## Summary

Akaunting's multi-tenancy system ensures strict data isolation across a shared database schema via `App\Scopes\Company`, container-bound context management through `Company::makeCurrent()`, and trait-based integration across Eloquent models.

Sources: [app/Traits/Tenants.php:1-30](), [app/Abstracts/Model.php:21-26](), [app/Scopes/Company.php:1-51]()

---

# Page: Security and Authorization

# Security and Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Abstracts/Notification.php](app/Abstracts/Notification.php)
- [app/Events/Email/TooManyEmailsSent.php](app/Events/Email/TooManyEmailsSent.php)
- [app/Exceptions/Common/TooManyEmailsSent.php](app/Exceptions/Common/TooManyEmailsSent.php)
- [app/Exceptions/Handler.php](app/Exceptions/Handler.php)
- [app/Exceptions/Trackers/Bugsnag.php](app/Exceptions/Trackers/Bugsnag.php)
- [app/Exceptions/Trackers/Sentry.php](app/Exceptions/Trackers/Sentry.php)
- [app/Http/Controllers/Api/Settings/Settings.php](app/Http/Controllers/Api/Settings/Settings.php)
- [app/Http/Controllers/Auth/Login.php](app/Http/Controllers/Auth/Login.php)
- [app/Http/Controllers/Modals/InvoiceEmails.php](app/Http/Controllers/Modals/InvoiceEmails.php)
- [app/Http/Controllers/Modals/TransactionEmails.php](app/Http/Controllers/Modals/TransactionEmails.php)
- [app/Http/Middleware/Firewall/Xss.php](app/Http/Middleware/Firewall/Xss.php)
- [app/Listeners/Email/ReportTooManyEmailsSent.php](app/Listeners/Email/ReportTooManyEmailsSent.php)
- [app/Listeners/Email/TellFirewallTooManyEmailsSent.php](app/Listeners/Email/TellFirewallTooManyEmailsSent.php)
- [app/Models/Setting/EmailTemplate.php](app/Models/Setting/EmailTemplate.php)
- [app/Traits/Cloud.php](app/Traits/Cloud.php)
- [app/Traits/Emails.php](app/Traits/Emails.php)
- [app/Traits/Firewall.php](app/Traits/Firewall.php)
- [app/Traits/Permissions.php](app/Traits/Permissions.php)
- [app/Traits/Plans.php](app/Traits/Plans.php)
- [app/Traits/Trackers.php](app/Traits/Trackers.php)
- [app/View/Components/Script/Exceptions/Trackers.php](app/View/Components/Script/Exceptions/Trackers.php)
- [config/bugsnag.php](config/bugsnag.php)
- [config/firewall.php](config/firewall.php)
- [config/logging.php](config/logging.php)
- [config/sentry.php](config/sentry.php)
- [resources/assets/js/exceptions/trackers/bugsnag.js](resources/assets/js/exceptions/trackers/bugsnag.js)
- [resources/assets/js/exceptions/trackers/sentry.js](resources/assets/js/exceptions/trackers/sentry.js)
- [resources/lang/en-GB/errors.php](resources/lang/en-GB/errors.php)
- [resources/views/components/layouts/portal/finish/content.blade.php](resources/views/components/layouts/portal/finish/content.blade.php)
- [resources/views/errors/403.blade.php](resources/views/errors/403.blade.php)
- [resources/views/errors/404.blade.php](resources/views/errors/404.blade.php)
- [resources/views/errors/500.blade.php](resources/views/errors/500.blade.php)
- [resources/views/portal/invoices/index.blade.php](resources/views/portal/invoices/index.blade.php)
- [resources/views/portal/payments/index.blade.php](resources/views/portal/payments/index.blade.php)
- [tests/Feature/Email/TooManyEmailsSentTest.php](tests/Feature/Email/TooManyEmailsSentTest.php)

</details>



This document details Akaunting's security architecture, including the Web Application Firewall (WAF), authentication mechanisms, role-based access control (RBAC), multi-tenancy security, business rule enforcement, and exception/error tracking. The system implements defense-in-depth across multiple distinct security layers that every request must traverse.

For information about multi-tenancy data isolation, see [Multi-tenancy System](#1.2). For user management and company membership, see [User and Permission Management](#6.1).

Sources: `[app/Http/Kernel.php:16-211]()`, `[app/Exceptions/Handler.php:1-209]()`

---

## Security Architecture Overview

Akaunting implements a layered security model where each request passes through multiple validation gates before reaching business logic. The architecture ensures that unauthorized access, cross-tenant data leakage, and subscription violations are prevented at multiple checkpoints.

```mermaid
graph TB
    Request["HTTP Request"]
    
    subgraph Layer1["Layer 1: Perimeter Defense"]
        WAF["App\\Http\\Middleware\\Firewall\\Xss"]
        CORS["Illuminate\\Http\\Middleware\\HandleCors"]
        CSRF["App\\Http\\Middleware\\VerifyCsrfToken"]
        Maintenance["Illuminate\\Foundation\\Http\\Middleware\\CheckForMaintenanceMode"]
    end
    
    subgraph Layer2["Layer 2: Tenant Isolation"]
        CompanyID["App\\Http\\Middleware\\IdentifyCompany"]
        CompanyScope["App\\Scopes\\Company"]
    end
    
    subgraph Layer3["Layer 3: Authentication"]
        AuthCheck["Illuminate\\Auth\\Middleware\\Authenticate"]
        AuthDisabled["App\\Http\\Middleware\\LogoutIfUserDisabled"]
    end
    
    subgraph Layer4["Layer 4: Authorization"]
        Permission["Laratrust\\Middleware\\LaratrustPermissionMiddleware"]
        Role["Laratrust\\Middleware\\LaratrustRoleMiddleware"]
        Ability["Laratrust\\Middleware\\LaratrustAbilityMiddleware"]
    end
    
    subgraph Layer5["Layer 5: Business Rules"]
        PlanLimits["App\\Http\\Middleware\\RedirectIfHitPlanLimits"]
        ModuleSub["App\\Http\\Middleware\\RedirectIfHitModuleSubscription"]
    end
    
    subgraph Layer6["Layer 6: Read-Only Protection"]
        ReadOnly["App\\Http\\Middleware\\CheckForReadOnlyMode"]
    end
    
    Request --> WAF
    WAF --> CORS
    CORS --> CSRF
    CSRF --> Maintenance
    Maintenance --> CompanyID
    CompanyID --> CompanyScope
    CompanyScope --> AuthCheck
    AuthCheck --> AuthDisabled
    AuthDisabled --> Permission
    Permission --> Role
    Role --> Ability
    Ability --> PlanLimits
    PlanLimits --> ModuleSub
    ModuleSub --> ReadOnly
    ReadOnly --> Controller["App\\Abstracts\\Http\\Controller"]
```

Sources: `[app/Http/Kernel.php:16-211]`, `[composer.json:32,42,56,69]`

---

## Web Application Firewall (WAF)

Akaunting uses the `akaunting/laravel-firewall` package to provide perimeter defense against common web attacks. The firewall middleware is applied globally to `web`, `api`, and `signed` middleware groups, scanning all incoming requests before any other processing occurs. Configuration parameters are managed via `config/firewall.php`.

### Protected Attack Vectors

| Attack Type | Detection Method | Action |
|-------------|------------------|--------|
| **XSS (Cross-Site Scripting)** | Pattern matching in request parameters (`App\Http\Middleware\Firewall\Xss`) | Block request |
| **SQLi (SQL Injection)** | SQL keyword detection in inputs | Block request |
| **LFI (Local File Inclusion)** | File path traversal patterns (`#\.\/#is`) | Block request |
| **RFI (Remote File Inclusion)** | URL patterns in parameters | Block request |

The firewall operates at the earliest stage of request processing, before session establishment or routing, ensuring malicious requests never reach application logic.

```mermaid
graph LR
    HTTP["HTTP Request"]
    
    subgraph Firewall["akaunting/laravel-firewall"]
        Scanner["Request Scanner"]
        XSS["App\\Http\\Middleware\\Firewall\\Xss"]
        SQLi["firewall.sqli"]
        LFI["firewall.lfi"]
        RFI["firewall.rfi"]
    end
    
    Block["403 Forbidden Response"]
    Allow["Pass to Next Middleware"]
    
    HTTP --> Scanner
    Scanner --> XSS
    Scanner --> SQLi
    Scanner --> LFI
    Scanner --> RFI
    
    XSS -->|Malicious| Block
    SQLi -->|Malicious| Block
    LFI -->|Malicious| Block
    RFI -->|Malicious| Block
    
    XSS -->|Clean| Allow
    SQLi -->|Clean| Allow
    LFI -->|Clean| Allow
    RFI -->|Clean| Allow
```

Sources: `[composer.json:32]`, `[app/Http/Kernel.php:42,59,133]`, `[config/firewall.php:1-213]`

---

## Authentication Mechanisms

Akaunting supports three authentication mechanisms depending on the access context: session-based for web users via `App\Http\Controllers\Auth\Login`, Sanctum tokens for API access, and HTTP Basic Auth for one-time API requests.

### Session-Based Authentication

The `auth` middleware verifies user identity via Laravel's session system. Applied to `admin`, `wizard`, `portal`, and `preview` middleware groups, it ensures only logged-in users access protected areas.

```mermaid
graph TB
    Request["Request to Admin Panel"]
    
    subgraph AuthMiddleware["Illuminate\\Auth\\Middleware\\Authenticate"]
        SessionCheck["Check Session for user_id"]
        LoadUser["user() Helper Call"]
        CheckEnabled["Verify user.enabled = true"]
    end
    
    Redirect["Redirect to route('login')"]
    Next["Continue to Authorization"]
    
    Request --> SessionCheck
    SessionCheck -->|No Session| Redirect
    SessionCheck -->|Has Session| LoadUser
    LoadUser --> CheckEnabled
    CheckEnabled -->|enabled = false| Redirect
    CheckEnabled -->|enabled = true| Next
```

Sources: `[app/Http/Kernel.php:76-88,100-109,111-119,154]`, `[app/Http/Controllers/Auth/Login.php:38-60]`

### API Authentication

The `api` middleware group uses two authentication methods:

- **`auth.basic.once`**: HTTP Basic Authentication for stateless API requests without session persistence
- **`laravel/sanctum`**: Token-based authentication for persistent API access

The `permission:read-api` middleware ensures the authenticated user has API access rights.

```mermaid
graph LR
    APIRequest["API Request"]
    
    subgraph APIAuth["API Authentication Pipeline"]
        BasicOnce["auth.basic.once"]
        Sanctum["Laravel Sanctum Token Auth"]
    end
    
    PermCheck["permission:read-api"]
    CompanyCtx["App\\Http\\Middleware\\IdentifyCompany"]
    Success["Execute API Logic"]
    Fail["401 Unauthorized"]
    
    APIRequest --> BasicOnce
    APIRequest --> Sanctum
    BasicOnce -->|Valid| PermCheck
    Sanctum -->|Valid| PermCheck
    BasicOnce -->|Invalid| Fail
    Sanctum -->|Invalid| Fail
    PermCheck -->|Has Permission| CompanyCtx
    PermCheck -->|No Permission| Fail
    CompanyCtx --> Success
```

Sources: `[app/Http/Kernel.php:50-60,172]`, `[composer.json:56]`

### Disabled User Auto-Logout

The `auth.disabled` middleware (aliased to `LogoutIfUserDisabled`) checks if the authenticated user's `enabled` flag is false. If disabled, the user is automatically logged out and redirected. This middleware runs after authentication but before authorization, ensuring disabled users cannot access any protected resources.

**Applied to:** `api`, `admin`, `wizard`, `portal`, `preview` middleware groups.

Sources: `[app/Http/Kernel.php:52,79,93,104,114,173]`, `[app/Http/Controllers/Auth/Login.php:48-60]`

---

## Role-Based Access Control (RBAC)

Akaunting uses the `santigarcor/laratrust` package to implement a comprehensive RBAC system with three layers: Roles, Permissions, and Abilities. The `App\Models\Auth\User` model integrates with Laratrust via trait composition (`App\Traits\Permissions`).

### Core Entities

```mermaid
erDiagram
    User ||--o{ UserRole : has
    Role ||--o{ UserRole : assigned_to
    Role ||--o{ PermissionRole : has
    Permission ||--o{ PermissionRole : assigned_to
    
    User {
        int id
        string name
        string email
        boolean enabled
    }
    
    Role {
        int id
        string name
        string display_name
    }
    
    Permission {
        int id
        string name
        string display_name
    }
    
    UserRole {
        int user_id
        int role_id
    }
    
    PermissionRole {
        int permission_id
        int role_id
    }
```

Sources: `[app/Models/Auth/User.php:1-435]`, `[app/Models/Auth/Role.php:1-103]`, `[app/Models/Auth/Permission.php:1-81]`, `[app/Traits/Permissions.php:14-36]`

### Laratrust Middleware

Three Laratrust middleware types enforce authorization:

| Middleware | Syntax | Description |
|------------|--------|-------------|
| **`permission`** | `permission:read-admin-panel` | Checks if user has specific permission |
| **`role`** | `role:admin` | Checks if user has specific role |
| **`ability`** | `ability:admin,read-admin-panel` | Checks role AND permission (combined) |

These middleware are applied throughout the routing structure to protect specific routes and middleware groups.

Sources: `[app/Http/Kernel.php:54,85,190-192]`, `[composer.json:69]`

### User Types and Scopes

Akaunting defines primary user types through permission-based scopes in `App\Models\Auth\User`:

- **Admin/Employee**: `read-admin-panel` permission (`isNotCustomer()`)
- **Customer**: `read-client-portal` permission (`isCustomer()`)
- **Employee**: Role: `employee` (`isEmployee()`)

Sources: `[app/Models/Auth/User.php:228-263,300-333]`

---

## Multi-Tenancy Security Isolation

Multi-tenancy security is enforced through the `App\Http\Middleware\IdentifyCompany` middleware and the global `App\Scopes\Company` scope applied via the `App\Traits\Tenants` trait. See [Multi-tenancy System](#1.2) for detailed data isolation patterns.

### Company Context Establishment

The `company.identify` middleware runs after authentication and establishes the current company context by calling `App\Models\Common\Company::makeCurrent()`.

Sources: `[app/Http/Kernel.php:55,64,80,94,104,115,128,175]`, `[app/Models/Common/Company.php:601-626]`

---

## Business Rule Enforcement

### Plan Limits & Module Subscriptions

- **`plan.limits`**: Enforced via `App\Http\Middleware\RedirectIfHitPlanLimits` on the `admin` group.
- **`module.subscription`**: Enforced via `App\Http\Middleware\RedirectIfHitModuleSubscription` to verify active module subscriptions.
- **`read.only`**: Enforced via `App\Http\Middleware\CheckForReadOnlyMode` to block write operations (POST, PUT, PATCH, DELETE) in maintenance or read-only modes.

Sources: `[app/Http/Kernel.php:86,87,178,179,186]`

---

## Exception and Error Tracking

Akaunting centralizes error handling, logging, and error reporting through `App\Exceptions\Handler` alongside integrations with Sentry (`App\Exceptions\Trackers\Sentry`, `config/sentry.php`) and Bugsnag (`App\Exceptions\Trackers\Bugsnag`, `config/bugsnag.php`).

```mermaid
graph TB
    Exception["Thrown Exception / Throwable"]
    
    subgraph Handler["App\\Exceptions\\Handler"]
        ReportMethod["report(Throwable $exception)"]
        RenderMethod["render($request, Throwable $exception)"]
    end
    
    subgraph Trackers["Error Trackers"]
        SentryCapture["Sentry\\Laravel\\Integration::captureUnhandledException"]
        BugsnagCapture["Bugsnag Report Callback"]
    end
    
    subgraph LogChannels["Logging Configuration (config/logging.php)"]
        StackLog["Stack Channel"]
        SingleLog["Single / Daily File Log"]
        SentryLog["Sentry Log Channel"]
    end
    
    Exception --> ReportMethod
    Exception --> RenderMethod
    
    ReportMethod --> SentryCapture
    ReportMethod --> BugsnagCapture
    ReportMethod --> StackLog
    
    SentryCapture --> SentryLog
    BugsnagCapture --> SingleLog
```

### Exception Handler Routing and Redirection
- **API Requests**: Handled via `request_is_api($request)` returning structured JSON responses.
- **Web Requests (Debug Mode Off)**: Custom error views (`resources/views/errors/404.blade.php`, `resources/views/errors/500.blade.php`, `resources/views/errors/403.blade.php`) handle 404, 500, and authorization failures securely without leaking database traces.
- **Third-Party Trackers**: Configured via `config/sentry.php` and `config/bugsnag.php`, attaching Akaunting version metadata (`Akaunting\Version\Version::short()`) and custom request tags before dispatching reports.

Sources: `[app/Exceptions/Handler.php:1-209]`, `[config/sentry.php:1-112]`, `[app/Exceptions/Trackers/Sentry.php:1-66]`, `[app/Exceptions/Trackers/Bugsnag.php:1-25]`, `[config/logging.php:1-161]`, `[resources/views/errors/404.blade.php:1-36]`

---

## Middleware Pipeline Diagram

```mermaid
graph TB
    Request["Request to Admin Dashboard"]
    
    subgraph Kernel["App\\Http\\Kernel Pipeline"]
        Firewall["App\\Http\\Middleware\\Firewall\\Xss"]
        Auth["Illuminate\\Auth\\Middleware\\Authenticate"]
        AuthDisabled["App\\Http\\Middleware\\LogoutIfUserDisabled"]
        Identify["App\\Http\\Middleware\\IdentifyCompany"]
        ReadOnly["App\\Http\\Middleware\\CheckForReadOnlyMode"]
        Permission["Laratrust\\Middleware\\LaratrustPermissionMiddleware"]
    end
    
    Controller["App\\Http\\Controllers\\Admin\\Dashboard"]
    
    Request --> Firewall
    Firewall --> Auth
    Auth --> AuthDisabled
    AuthDisabled --> Identify
    Identify --> ReadOnly
    ReadOnly --> Permission
    Permission --> Controller
```

Sources: `[app/Http/Kernel.php:16-211]`

---

## Security Configuration Reference

### Middleware Groups and Security Layers

| Group | Firewall | Auth | Tenant | RBAC | Business Rules |
|-------|----------|------|--------|------|----------------|
| **api** | ✓ | auth.basic.once | ✓ | permission:read-api | read.only |
| **admin** | ✓ | auth + auth.disabled | ✓ | permission:read-admin-panel | plan.limits + module.subscription + read.only |
| **portal** | ✓ | auth + auth.disabled | ✓ | permission:read-client-portal | read.only |

Sources: `[app/Http/Kernel.php:31-143]`

---

## Summary

Akaunting's security architecture implements defense-in-depth across perimeter defense (WAF), tenant isolation, authentication, RBAC authorization, business rule enforcement, and robust error/exception tracking via Sentry and Bugsnag integrations.

Sources: `[app/Exceptions/Handler.php:1-209]`, `[app/Http/Kernel.php:16-211]`

---

# Page: Installation, Setup Wizard, and Updates

# Installation, Setup Wizard, and Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.env.testing](.env.testing)
- [.npmrc](.npmrc)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [app/Abstracts/Http/SettingController.php](app/Abstracts/Http/SettingController.php)
- [app/Abstracts/Listeners/Update.php](app/Abstracts/Listeners/Update.php)
- [app/Console/Commands/FinishUpdate.php](app/Console/Commands/FinishUpdate.php)
- [app/Console/Commands/Install.php](app/Console/Commands/Install.php)
- [app/Console/Commands/InstallRefresh.php](app/Console/Commands/InstallRefresh.php)
- [app/Console/Commands/Update.php](app/Console/Commands/Update.php)
- [app/Console/Kernel.php](app/Console/Kernel.php)
- [app/Events/Wizard/WizardCompleted.php](app/Events/Wizard/WizardCompleted.php)
- [app/Http/Controllers/Install/Database.php](app/Http/Controllers/Install/Database.php)
- [app/Http/Controllers/Install/Language.php](app/Http/Controllers/Install/Language.php)
- [app/Http/Controllers/Install/Requirements.php](app/Http/Controllers/Install/Requirements.php)
- [app/Http/Controllers/Install/Settings.php](app/Http/Controllers/Install/Settings.php)
- [app/Http/Controllers/Install/Updates.php](app/Http/Controllers/Install/Updates.php)
- [app/Http/Controllers/Modules/Item.php](app/Http/Controllers/Modules/Item.php)
- [app/Http/Controllers/Modules/Tiles.php](app/Http/Controllers/Modules/Tiles.php)
- [app/Http/Controllers/Wizard/Companies.php](app/Http/Controllers/Wizard/Companies.php)
- [app/Http/Controllers/Wizard/Currencies.php](app/Http/Controllers/Wizard/Currencies.php)
- [app/Http/Controllers/Wizard/Finish.php](app/Http/Controllers/Wizard/Finish.php)
- [app/Http/Requests/Common/Company.php](app/Http/Requests/Common/Company.php)
- [app/Http/Requests/Install/Setting.php](app/Http/Requests/Install/Setting.php)
- [app/Http/Requests/Wizard/Company.php](app/Http/Requests/Wizard/Company.php)
- [app/Interfaces/Listener/ShouldUpdateAllCompanies.php](app/Interfaces/Listener/ShouldUpdateAllCompanies.php)
- [app/Jobs/Install/DisableModule.php](app/Jobs/Install/DisableModule.php)
- [app/Jobs/Install/DownloadModule.php](app/Jobs/Install/DownloadModule.php)
- [app/Jobs/Install/EnableModule.php](app/Jobs/Install/EnableModule.php)
- [app/Jobs/Install/FinishUpdate.php](app/Jobs/Install/FinishUpdate.php)
- [app/Jobs/Install/InstallModule.php](app/Jobs/Install/InstallModule.php)
- [app/Jobs/Install/UninstallModule.php](app/Jobs/Install/UninstallModule.php)
- [app/Listeners/Menu/ShowInNotifications.php](app/Listeners/Menu/ShowInNotifications.php)
- [app/Listeners/Menu/ShowInSettings.php](app/Listeners/Menu/ShowInSettings.php)
- [app/Listeners/Update/V32/Version320.php](app/Listeners/Update/V32/Version320.php)
- [app/Traits/Modules.php](app/Traits/Modules.php)
- [app/Traits/Settings.php](app/Traits/Settings.php)
- [app/Traits/SiteApi.php](app/Traits/SiteApi.php)
- [app/Utilities/Info.php](app/Utilities/Info.php)
- [app/Utilities/Installer.php](app/Utilities/Installer.php)
- [app/Utilities/Versions.php](app/Utilities/Versions.php)
- [app/View/Components/Layouts/Wizard/Scripts.php](app/View/Components/Layouts/Wizard/Scripts.php)
- [config/laravel-model-caching.php](config/laravel-model-caching.php)
- [config/version.php](config/version.php)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [resources/assets/js/Wizard.vue](resources/assets/js/Wizard.vue)
- [resources/assets/js/views/wizard/Company.vue](resources/assets/js/views/wizard/Company.vue)
- [resources/assets/js/views/wizard/Currencies.vue](resources/assets/js/views/wizard/Currencies.vue)
- [resources/assets/js/views/wizard/Finish.vue](resources/assets/js/views/wizard/Finish.vue)
- [resources/assets/js/views/wizard/Steps.vue](resources/assets/js/views/wizard/Steps.vue)
- [resources/assets/js/wizard.js](resources/assets/js/wizard.js)
- [resources/lang/en-GB/companies.php](resources/lang/en-GB/companies.php)
- [resources/lang/en-GB/install.php](resources/lang/en-GB/install.php)
- [resources/lang/en-US/companies.php](resources/lang/en-US/companies.php)
- [resources/views/bulk-actions/common/companies/edit.blade.php](resources/views/bulk-actions/common/companies/edit.blade.php)
- [resources/views/components/layouts/wizard/scripts.blade.php](resources/views/components/layouts/wizard/scripts.blade.php)
- [resources/views/install/database/create.blade.php](resources/views/install/database/create.blade.php)
- [resources/views/install/language/create.blade.php](resources/views/install/language/create.blade.php)
- [resources/views/install/requirements/show.blade.php](resources/views/install/requirements/show.blade.php)
- [resources/views/install/updates/index.blade.php](resources/views/install/updates/index.blade.php)
- [resources/views/wizard/companies/edit.blade.php](resources/views/wizard/companies/edit.blade.php)
- [resources/views/wizard/currencies/index.blade.php](resources/views/wizard/currencies/index.blade.php)
- [resources/views/wizard/finish/index.blade.php](resources/views/wizard/finish/index.blade.php)
- [routes/wizard.php](routes/wizard.php)
- [server.php](server.php)
- [webpack.mix.js](webpack.mix.js)

</details>



This page details the technical implementation of Akaunting's deployment pipeline, initial system setup, multi-step onboarding wizard, and core/module update mechanics. It covers both web-based wizards and command-line interfaces (`Artisan`), environment configuration, requirement verification, database seeding, tenant onboarding, and version synchronization.

---

## 1. Installation Pipeline (Web Wizard & Artisan CLI)

Akaunting supports two distinct installation pathways: a graphical Web Installation Wizard (`/install`) and an Artisan CLI command (`php artisan install`). Both routes rely on the core orchestration logic implemented in `App\Utilities\Installer` [app/Utilities/Installer.php:21-335]() and the console command runner `App\Console\Commands\Install`.

The installation sequence initializes database connections, executes schema migrations, seeds mandatory permissions, generates cryptographic keys, and constructs the initial administrative user and tenant company record.

```mermaid
graph TD
    subgraph "Entrypoints"
        Web[("/install Web UI")]
        CLI["php artisan install"]
    end

    subgraph "Orchestration & Validation"
        Installer["App\Utilities\Installer"]
        ReqCheck["checkServerRequirements()"]
        EnvGen["createDefaultEnvFile()"]
        DBVal["isDbValid()"]
        DBMig["createDbTables()"]
    end

    subgraph "Execution Targets"
        Migration["Illuminate\Support\Facades\Artisan::call('migrate')"]
        Seeder["Database\Seeds\Permissions"]
        UserJob["App\Jobs\Auth\CreateUser"]
        CompanyJob["App\Jobs\Common\CreateCompany"]
    end

    Web --> Installer
    CLI --> Installer
    Installer --> ReqCheck
    Installer --> EnvGen
    Installer --> DBVal
    DBVal -->|Valid| DBMig
    DBMig --> Migration
    DBMig --> Seeder
    Installer --> UserJob
    Installer --> CompanyJob

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class Web,CLI,Installer,ReqCheck,EnvGen,DBVal,DBMig,Migration,Seeder,UserJob,CompanyJob default;
```

Sources: [app/Utilities/Installer.php:21-199](), [app/Console/Commands/Install.php]()

---

## 2. Server Requirements & Environment (.env) Generation

Before database initialization, the installation utility verifies runtime constraints and configures the environment file (`.env`).

### Requirement Validation
`App\Utilities\Installer::checkServerRequirements()` inspects PHP configuration directives, necessary extensions, and writable directory permissions [app/Utilities/Installer.php:23-128](). The verification array checks:
* PHP version compatibility via `Console::run('help')` [app/Utilities/Installer.php:123-125]()
* Disabled features (`safe_mode`, `register_globals`, `magic_quotes_gpc`) [app/Utilities/Installer.php:27-38]()
* Enabled directives (`file_uploads`, `proc_open`, `proc_close`) [app/Utilities/Installer.php:39-49]()
* Required extensions (`PDO`, `bcmath`, `ctype`, `curl`, `dom`, `fileinfo`, `intl`, `gd`, `json`, `mbstring`, `openssl`, `tokenizer`, `xml`, `zip`) [app/Utilities/Installer.php:51-105]()
* Write permissions on `storage/app`, `storage/app/uploads`, `storage/framework`, and `storage/logs` [app/Utilities/Installer.php:107-121]()

### Environment and Database Configuration
Once requirements pass, `App\Utilities\Installer::createDefaultEnvFile()` duplicates `.env.example` to `.env` if missing and generates a base64-encoded application key (`APP_KEY`) [app/Utilities/Installer.php:135-146](). 

Database connectivity is tested dynamically without committing invalid credentials via `App\Utilities\Installer::isDbValid()` [app/Utilities/Installer.php:182-198]():
```php
Config::set('database.connections.install_test', [
    'host'      => $host,
    'port'      => $port,
    'database'  => $database,
    'username'  => $username,
    'password'  => $password,
    'driver'    => $connection = config('database.default', 'mysql'),
    'charset'   => config("database.connections.$connection.charset", 'utf8mb4'),
]);
```
If connection validation succeeds, table creation runs through `Artisan::call('migrate', ['--force' => true])` followed by permission seeding [app/Utilities/Installer.php:148-167]().

Sources: [app/Utilities/Installer.php:23-199]()

---

## 3. Company Onboarding Wizard

Following core installation, unauthenticated or newly authenticated administrators are directed through the multi-step company onboarding wizard defined in `routes/wizard.php`. The wizard manages company configuration, currency setup, tax preferences, and module recommendations.

| Wizard Step | Controller | Vue Component | Description |
| :--- | :--- | :--- | :--- |
| **Company Details** | `App\Http\Controllers\Wizard\Companies` | `resources/assets/js/views/wizard/Company.vue` | Sets api key, tax number, financial year start, address, country, and logo. |
| **Currencies** | `App\Http\Controllers\Wizard\Currencies` | `resources/assets/js/views/wizard/Currencies.vue` | Configures default and active multi-currency exchange rates. |
| **Finish** | `App\Http\Controllers\Wizard\Finish` | `resources/assets/js/views/wizard/Finish.vue` | Finalizes onboarding, logs tenant state, and displays recommended apps. |

```mermaid
graph TD
    subgraph "Routing Layer"
        WizardRoutes["routes/wizard.php"]
    end

    subgraph "Controller Space"
        CompanyCtrl["App\Http\Controllers\Wizard\Companies"]
        CurrencyCtrl["App\Http\Controllers\Wizard\Currencies"]
        FinishCtrl["App\Http\Controllers\Wizard\Finish"]
    end

    subgraph "Frontend View Components"
        CompanyView["resources/assets/js/views/wizard/Company.vue"]
        CurrencyView["resources/assets/js/views/wizard/Currencies.vue"]
        FinishView["resources/assets/js/views/wizard/Finish.vue"]
    end

    WizardRoutes --> CompanyCtrl
    WizardRoutes --> CurrencyCtrl
    WizardRoutes --> FinishCtrl

    CompanyCtrl --> CompanyView
    CurrencyCtrl --> CurrencyView
    FinishCtrl --> FinishView

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class WizardRoutes,CompanyCtrl,CurrencyCtrl,FinishCtrl,CompanyView,CurrencyView,FinishView default;
```

The final step triggers a `PATCH` request to `/wizard/finish` which marks the setup workflow complete and dispatches initial settings handlers [resources/assets/js/views/wizard/Finish.vue:118-123]().

Sources: [routes/wizard.php](), [resources/assets/js/views/wizard/Company.vue:1-111](), [resources/assets/js/views/wizard/Currencies.vue:1-87](), [resources/assets/js/views/wizard/Finish.vue:1-151]()

---

## 4. Core Update Workflow & Version Management

Akaunting queries `api.akaunting.com` to check for core and module updates using the `App\Utilities\Versions` utility class [app/Utilities/Versions.php:15-198]() and `App\Traits\SiteApi`.

### Version Checking & Telemetry
System telemetry is compiled via `App\Utilities\Info::all()`, capturing running versions of Akaunting, Laravel, PHP, MySQL, Guzzle, Livewire, and Omnipay [app/Utilities/Info.php:15-64](). 

`Versions::all()` constructs an API query string containing installed module aliases and requests upgrade metadata [app/Utilities/Versions.php:83-147](). Subscription status and licensing limits are enforced via `Versions::enforceSubscriptionStatus()` [app/Utilities/Versions.php:200-223]().

### Update Execution Pipeline
When an administrator triggers an update:
1. **Download**: `App\Jobs\Install\DownloadFile` fetches the target release archive.
2. **Unzip**: `App\Jobs\Install\UnzipFile` extracts the payload to a temporary directory.
3. **Copy**: `App\Jobs\Install\CopyFiles` overwrites core files or module files.
4. **Migration & Completion**: `App\Jobs\Install\FinishUpdate` runs multi-tenant migrations and executes version-specific event listeners (e.g., `App\Listeners\Update\V32\Version320`) to safely upgrade schema attributes and settings across tenants.

Sources: [app/Utilities/Versions.php:15-198](), [app/Utilities/Info.php:15-104](), [app/Jobs/Install/FinishUpdate.php](), [app/Listeners/Update/V32/Version320.php]()

---

# Page: Document Management System

# Document Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Abstracts/View/Components/Documents/Form.php](app/Abstracts/View/Components/Documents/Form.php)
- [app/Abstracts/View/Components/Documents/Show.php](app/Abstracts/View/Components/Documents/Show.php)
- [app/Abstracts/View/Components/Documents/Template.php](app/Abstracts/View/Components/Documents/Template.php)
- [app/Abstracts/View/Components/Transactions/Show.php](app/Abstracts/View/Components/Transactions/Show.php)
- [app/Abstracts/View/Components/Transactions/Template.php](app/Abstracts/View/Components/Transactions/Template.php)
- [app/Jobs/Common/DuplicateContact.php](app/Jobs/Common/DuplicateContact.php)
- [app/Models/Banking/Transaction.php](app/Models/Banking/Transaction.php)
- [app/Models/Common/Contact.php](app/Models/Common/Contact.php)
- [app/Models/Document/Document.php](app/Models/Document/Document.php)
- [app/Traits/Documents.php](app/Traits/Documents.php)
- [app/Traits/Transactions.php](app/Traits/Transactions.php)
- [app/Traits/ViewComponents.php](app/Traits/ViewComponents.php)
- [resources/views/banking/recurring_transactions/show.blade.php](resources/views/banking/recurring_transactions/show.blade.php)
- [resources/views/components/documents/show/more-buttons.blade.php](resources/views/components/documents/show/more-buttons.blade.php)
- [resources/views/components/transactions/show/buttons.blade.php](resources/views/components/transactions/show/buttons.blade.php)
- [resources/views/components/transactions/show/more-buttons.blade.php](resources/views/components/transactions/show/more-buttons.blade.php)
- [resources/views/purchases/recurring_bills/show.blade.php](resources/views/purchases/recurring_bills/show.blade.php)
- [resources/views/sales/recurring_invoices/show.blade.php](resources/views/sales/recurring_invoices/show.blade.php)

</details>



## Purpose and Scope

The Document Management System is the core financial document engine in Akaunting, responsible for processing sales invoices and purchase bills. It implements a robust **dual-calculation architecture**—performing real-time computations client-side for user experience, while re-calculating and enforcing integrity server-side. The subsystem coordinates multi-currency conversions, complex multi-tier taxes, recurring schedules, and automatic state transitions tied to financial transactions.

As a parent page, this document provides a high-level architectural overview. For deep technical specifics, refer to the child pages:
- [Document Data Models](#2.1) — Detailed explanation of `Document`, `DocumentItem`, `DocumentTotal`, `DocumentItemTax`, and `DocumentHistory` models.
- [Document Creation and Editing](#2.2) — Document creation forms, `documents.js` Vue application, validation, and the `CreateDocumentItemsAndTotals` job pipeline.
- [Document Display and Print Templates](#2.3) — Template rendering engines, Blade component structures, and print styling.
- [Document Lifecycle and Status Management](#2.4) — State machine transitions, payment-driven status updates, and recurring workflows.
- [Customer Portal and Payments](#2.5) — Customer portal access, signed URLs, and gateway payment integrations via Omnipay.

Sources: [app/Models/Document/Document.php:22-24](), [app/Traits/Documents.php:69-107]()

## Document Types and Core Architecture

```mermaid
graph TB
    subgraph "Document Model Space"
        DocModel["App\Models\Document\Document"]
        DocScope["App\Scopes\Document"]
        DocTrait["App\Traits\Documents"]
    end

    subgraph "Document Types"
        Inv["Document::INVOICE_TYPE ('invoice')"]
        Bill["Document::BILL_TYPE ('bill')"]
        InvRec["Document::INVOICE_RECURRING_TYPE ('invoice-recurring')"]
        BillRec["Document::BILL_RECURRING_TYPE ('bill-recurring')"]
    end

    subgraph "Related Core Models"
        ContactModel["App\Models\Common\Contact"]
        CurrencyModel["App\Models\Setting\Currency"]
        TxnModel["App\Models\Banking\Transaction"]
    end

    Inv --> DocModel
    Bill --> DocModel
    InvRec --> DocModel
    BillRec --> DocModel
    
    DocModel --> DocScope
    DocModel --> DocTrait
    DocModel --> ContactModel
    DocModel --> CurrencyModel
    DocModel --> TxnModel
```

The base `Document` model handles both invoices and bills via its `type` attribute, distinguishing between standard documents and recurring templates [app/Models/Document/Document.php:26-30](). Global scopes automatically isolate standard documents from recurring templates [app/Models/Document/Document.php:108-111]().

Sources: [app/Models/Document/Document.php:26-30](), [app/Models/Document/Document.php:108-111]()

## Dual-Calculation Architecture

```mermaid
graph LR
    subgraph "Client-Side UX"
        VueApp["resources/assets/js/views/common/documents.js"]
        CalcUX["onCalculateTotal() / calculateItemTax()"]
    end

    subgraph "Server-Side Integrity"
        Controller["InvoicesController / BillsController"]
        JobPipeline["App\Jobs\Document\CreateDocumentItemsAndTotals"]
        ItemJob["App\Jobs\Document\CreateDocumentItem"]
    end

    VueApp --> CalcUX
    CalcUX -->|"Real-time DOM updates"| Controller
    Controller --> JobPipeline
    JobPipeline --> ItemJob
```

To balance responsive UI interactivity with strict accounting precision, the system implements two calculation layers:
1. **Client-Side Calculation**: Managed by the Vue application (`resources/assets/js/views/common/documents.js`), providing instantaneous subtotal, discount, tax, and grand total updates as line items change.
2. **Server-Side Calculation**: Executed during form submissions via job pipelines (`App\Jobs\Document\CreateDocumentItemsAndTotals`) to ensure database integrity, proper currency precision rounding, and storage of authoritative totals.

For implementation details, see [Document Creation and Editing](#2.2).

Sources: [app/Abstracts/View/Components/Documents/Form.php:17-20](), [resources/views/components/documents/form/totals.blade.php:1-247]()

## Document and Transaction Relationships

```mermaid
graph TB
    subgraph "Document Entity"
        Document["App\Models\Document\Document"]
        GetPaid["getPaidAttribute()"]
        GetDue["getAmountDueAttribute()"]
    end

    subgraph "Banking Domain"
        Transaction["App\Models\Banking\Transaction"]
        TxnLink["document_id FK"]
    end

    Transaction -->|"Belongs to Document"| TxnLink
    TxnLink --> Document
    Document --> GetPaid
    GetPaid --> GetDue
```

Documents link directly to payment transactions via the `document_id` column on the `transactions` table [app/Models/Banking/Transaction.php:47](). The `Document` model calculates total payments received dynamically through `getPaidAttribute()`, which converts multi-currency transactions into the document's native currency [app/Models/Document/Document.php:373-407]().

Sources: [app/Models/Document/Document.php:373-407](), [app/Models/Banking/Transaction.php:47]()

## Child Pages Reference

For comprehensive technical documentation on specific components of the Document Management System, consult the following child pages:

1. **[Document Data Models](#2.1)** — Covers database schemas, Eloquent relationships, accessors, scopes, and the `Cloneable` / `Recurring` patterns for `Document`, `DocumentItem`, `DocumentTotal`, `DocumentItemTax`, and `DocumentHistory`.
2. **[Document Creation and Editing](#2.2)** — Details form requests, `documents.js` real-time computation logic, tax ordering rules, and the `CreateDocumentItemsAndTotals` job execution pipeline.
3. **[Document Display and Print Templates](#2.3)** — Explains Blade component structures (`Template.php`, `Form.php`, `Show.php`), CSS styling, and stack extension points.
4. **[Document Lifecycle and Status Management](#2.4)** — Outlines status state machines (`draft` → `sent`/`received` → `partial` → `paid` → `cancelled`), recurring background jobs, and reconciliation checks.
5. **[Customer Portal and Payments](#2.5)** — Explores the client-facing portal, signed URL validation, payment gateway abstraction layers, and Omnipay integration.

Sources: [app/Abstracts/View/Components/Documents/Template.php:18-21](), [app/Abstracts/View/Components/Documents/Show.php:18-21]()

---

# Page: Document Data Models

# Document Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Http/Controllers/Banking/RecurringTransactions.php](app/Http/Controllers/Banking/RecurringTransactions.php)
- [app/Http/Controllers/Purchases/RecurringBills.php](app/Http/Controllers/Purchases/RecurringBills.php)
- [app/Http/Controllers/Sales/RecurringInvoices.php](app/Http/Controllers/Sales/RecurringInvoices.php)
- [app/Jobs/Auth/CreateUser.php](app/Jobs/Auth/CreateUser.php)
- [app/Jobs/Auth/UpdateUser.php](app/Jobs/Auth/UpdateUser.php)
- [app/Jobs/Banking/CreateTransaction.php](app/Jobs/Banking/CreateTransaction.php)
- [app/Jobs/Banking/UpdateTransaction.php](app/Jobs/Banking/UpdateTransaction.php)
- [app/Jobs/Common/CreateItem.php](app/Jobs/Common/CreateItem.php)
- [app/Jobs/Common/CreateReport.php](app/Jobs/Common/CreateReport.php)
- [app/Jobs/Common/UpdateItem.php](app/Jobs/Common/UpdateItem.php)
- [app/Jobs/Common/UpdateReport.php](app/Jobs/Common/UpdateReport.php)
- [app/Jobs/Document/CreateDocument.php](app/Jobs/Document/CreateDocument.php)
- [app/Jobs/Document/CreateDocumentItem.php](app/Jobs/Document/CreateDocumentItem.php)
- [app/Jobs/Document/CreateDocumentItemsAndTotals.php](app/Jobs/Document/CreateDocumentItemsAndTotals.php)
- [app/Jobs/Document/UpdateDocument.php](app/Jobs/Document/UpdateDocument.php)
- [app/Models/Banking/Transaction.php](app/Models/Banking/Transaction.php)
- [app/Models/Common/Contact.php](app/Models/Common/Contact.php)
- [app/Models/Document/Document.php](app/Models/Document/Document.php)
- [app/Models/Document/DocumentHistory.php](app/Models/Document/DocumentHistory.php)
- [app/Models/Document/DocumentItem.php](app/Models/Document/DocumentItem.php)
- [app/Models/Document/DocumentItemTax.php](app/Models/Document/DocumentItemTax.php)
- [app/Models/Document/DocumentTotal.php](app/Models/Document/DocumentTotal.php)
- [app/Traits/Transactions.php](app/Traits/Transactions.php)
- [app/View/Components/Form/Buttons.php](app/View/Components/Form/Buttons.php)
- [resources/assets/js/views/common/documents.js](resources/assets/js/views/common/documents.js)
- [resources/lang/en-GB/documents.php](resources/lang/en-GB/documents.php)
- [resources/views/banking/recurring_transactions/show.blade.php](resources/views/banking/recurring_transactions/show.blade.php)
- [resources/views/components/documents/form/buttons.blade.php](resources/views/components/documents/form/buttons.blade.php)
- [resources/views/components/documents/form/content.blade.php](resources/views/components/documents/form/content.blade.php)
- [resources/views/components/documents/form/items.blade.php](resources/views/components/documents/form/items.blade.php)
- [resources/views/components/documents/form/line-item.blade.php](resources/views/components/documents/form/line-item.blade.php)
- [resources/views/components/documents/form/main.blade.php](resources/views/components/documents/form/main.blade.php)
- [resources/views/components/documents/form/totals.blade.php](resources/views/components/documents/form/totals.blade.php)
- [resources/views/components/documents/script.blade.php](resources/views/components/documents/script.blade.php)
- [resources/views/components/documents/show/content.blade.php](resources/views/components/documents/show/content.blade.php)
- [resources/views/components/documents/show/more-buttons.blade.php](resources/views/components/documents/show/more-buttons.blade.php)
- [resources/views/components/transactions/show/buttons.blade.php](resources/views/components/transactions/show/buttons.blade.php)
- [resources/views/components/transactions/show/more-buttons.blade.php](resources/views/components/transactions/show/more-buttons.blade.php)
- [resources/views/purchases/recurring_bills/show.blade.php](resources/views/purchases/recurring_bills/show.blade.php)
- [resources/views/sales/recurring_invoices/show.blade.php](resources/views/sales/recurring_invoices/show.blade.php)

</details>



## Purpose and Scope

This page provides technical documentation for the document data models in Akaunting's financial management system (`App\Models\Document\Document` and its related models). Documents represent financial instruments such as invoices and bills, along with their line items (`App\Models\Document\DocumentItem`), totals (`App\Models\Document\DocumentTotal`), item-level taxes (`App\Models\Document\DocumentItemTax`), and audit logs (`App\Models\Document\DocumentHistory`). 

For information regarding payment transaction recording, see [Transaction Management](#5.1). For document creation and editing user interfaces, see [Document Creation and Editing](#2.2).

Sources: [app/Models/Document/Document.php:1-223](), [app/Models/Document/DocumentItem.php:1-170]()

---

## Document Model Overview

The `App\Models\Document\Document` model serves as the core Eloquent entity for all financial documents in Akaunting. It is a polymorphic model representing both sales documents (invoices) and purchase documents (bills), including their recurring templates.

### Document Types

The `App\Models\Document\Document` class defines four type constants:

| Constant | Value | Purpose |
|----------|-------|---------|
| `INVOICE_TYPE` | `'invoice'` | Standard customer invoices |
| `INVOICE_RECURRING_TYPE` | `'invoice-recurring'` | Recurring invoice templates |
| `BILL_TYPE` | `'bill'` | Vendor bills (purchases) |
| `BILL_RECURRING_TYPE` | `'bill-recurring'` | Recurring bill templates |

Sources: [app/Models/Document/Document.php:26-30]()

### Key Model Characteristics

- **Table:** `documents`
- **Extends:** `App\Abstracts\Model` (which provides multi-tenancy via `company_id`)
- **Primary Traits:** `HasFactory`, `Documents`, `Cloneable`, `Contacts`, `Currencies`, `DateTime`, `Media`, `Recurring`
- **Global Scope:** `App\Scopes\Document` applied via `booted()` for automatic filtering
- **Soft Deletes:** Enabled via `deleted_at` timestamp

Sources: [app/Models/Document/Document.php:22-31](), [app/Models/Document/Document.php:104-111]()

---

## Document Entity Relationships

```mermaid
erDiagram
    Document ||--o{ DocumentItem : "has many items()"
    Document ||--o{ DocumentTotal : "has many totals()"
    Document ||--o{ DocumentHistory : "has many histories()"
    Document ||--o{ Transaction : "has many transactions()"
    Document }o--|| Contact : "belongs to contact()"
    Document }o--|| Currency : "uses currency()"
    Document }o--|| Category : "belongs to category()"
    Document ||--o| Recurring : "morphOne recurring()"
    Document }o--o| Document : "parent/children relationship"
    
    DocumentItem }o--|| Item : "references item()"
    DocumentItem ||--o{ DocumentItemTax : "has many taxes()"
    
    DocumentItemTax }o--|| Tax : "references tax"
    
    Document {
        int id
        int company_id
        string type
        string document_number
        string status
        datetime issued_at
        datetime due_at
        decimal amount
        string currency_code
        decimal currency_rate
        int contact_id
        int category_id
    }
    
    DocumentItem {
        int id
        int document_id
        int item_id
        string name
        decimal quantity
        decimal price
        decimal total
    }
    
    DocumentItemTax {
        int id
        int document_id
        int document_item_id
        int tax_id
        string name
        decimal amount
    }
    
    DocumentTotal {
        int id
        int document_id
        string code
        string name
        decimal amount
        int sort_order
    }
```

Sources: [app/Models/Document/Document.php:113-184](), [app/Models/Document/DocumentItem.php:71-89](), [app/Models/Common/Contact.php:108-166]()

---

## Core Document Attributes

### Fillable Attributes and Database Schema

The `App\Models\Document\Document` model defines fillable properties across several functional domains:
- **Identity & Type:** `company_id`, `type`, `document_number`, `order_number`, `status` [app/Models/Document/Document.php:35-40]()
- **Dates:** `issued_at`, `due_at` [app/Models/Document/Document.php:41-42]()
- **Financials:** `amount`, `currency_code`, `currency_rate`, `discount_type`, `discount_rate` [app/Models/Document/Document.php:43-47]()
- **Denormalized Contact Data:** `contact_id`, `contact_name`, `contact_email`, `contact_tax_number`, `contact_phone`, `contact_address`, `contact_country`, `contact_state`, `contact_zip_code`, `contact_city` [app/Models/Document/Document.php:48-58]()
- **Metadata & Presentation:** `category_id`, `title`, `subheading`, `notes`, `footer`, `template`, `color`, `parent_id`, `created_from`, `created_by` [app/Models/Document/Document.php:59-68]()

### Appended Attributes and Casting

The model appends runtime attributes such as `attachment`, `amount_without_tax`, `discount`, `paid`, `received_at`, `status_label`, `sent_at`, `reconciled`, and `contact_location` [app/Models/Document/Document.php:33](). 

Type casting configuration:
```php
protected $casts = [
    'issued_at'     => 'datetime',
    'due_at'        => 'datetime',
    'amount'        => 'double',
    'currency_rate' => 'double',
    'deleted_at'    => 'datetime',
];
```
Sources: [app/Models/Document/Document.php:33](), [app/Models/Document/Document.php:75-81]()

---

## Document Items and Item-Level Taxes

### DocumentItem Model Architecture

`App\Models\Document\DocumentItem` represents line entries belonging to a document. Key characteristics:
- **Table:** `document_items` [app/Models/Document/DocumentItem.php:14]()
- **Traits:** `Cloneable`, `Currencies` [app/Models/Document/DocumentItem.php:12]()
- **Eager Loading:** Always loads `taxes` via `protected $with = ['taxes'];` [app/Models/Document/DocumentItem.php:21]()
- **Appends:** `discount`, `tax_ids`, `tax_rates` [app/Models/Document/DocumentItem.php:23]()

```mermaid
graph TB
    DocumentModel["App\\Models\\Document\\Document"]
    ItemModel["App\\Models\\Document\\DocumentItem"]
    TaxPivot["App\\Models\\Document\\DocumentItemTax"]
    CreateJob["App\\Jobs\\Document\\CreateDocumentItem"]
    
    DocumentModel -->|"items()"| ItemModel
    ItemModel -->|"taxes()"| TaxPivot
    CreateJob -->|"persists"| ItemModel
    CreateJob -->|"persists tax rates"| TaxPivot
```

Sources: [app/Models/Document/DocumentItem.php:10-89](), [app/Jobs/Document/CreateDocumentItem.php:29-164]()

---

## Document Totals and Financial Computation Pipeline

### DocumentTotal Model

`App\Models\Document\DocumentTotal` stores component amounts generated during calculation phases (`sub_total`, `item_discount`, `discount`, `tax`, `total`) [app/Jobs/Document/CreateDocumentItemsAndTotals.php:38-158](). Each row maintains a `sort_order` index [app/Models/Document/Document.php:181-184]().

### Calculation Job Flow

The calculation flow is driven by `App\Jobs\Document\CreateDocumentItemsAndTotals` and `App\Jobs\Document\CreateDocumentItem`:

```mermaid
graph LR
    RequestData["Request Input (Items & Discounts)"] --> CreateItems["App\\Jobs\\Document\\CreateDocumentItem"]
    CreateItems --> ComputeTaxes["Calculate Inclusive/Exclusive/Withholding/Compound Taxes"]
    ComputeTaxes --> CreateTotals["App\\Jobs\\Document\\CreateDocumentItemsAndTotals"]
    CreateTotals --> PersistTotals["Insert DocumentTotal Records"]
    PersistTotals --> FinalAmount["Final Document Amount"]
```

Sources: [app/Jobs/Document/CreateDocumentItemsAndTotals.php:29-159](), [app/Jobs/Document/CreateDocumentItem.php:29-164]()

---

## Recurring Patterns and Cloning

### Cloneable Relationships

When duplicating documents (such as during recurring generation or cloning actions), `App\Models\Document\Document` specifies cloneable relations via `cloneable_relations`:

```php
public $cloneable_relations = ['items', 'recurring', 'totals'];
```
Similarly, `App\Models\Document\DocumentItem` defines `cloneable_relations = ['taxes']` [app/Models/Document/DocumentItem.php:59]().

### Recurring Parent-Child Linkage

Recurring documents utilize the `recurring()` morphOne relationship to `App\Models\Common\Recurring`, while child instances reference their template via `parent_id` and the `parent()` relationship scope:

```php
public function parent()
{
    return $this->belongsTo('App\Models\Document\Document', 'parent_id')->isRecurring();
}
```

Sources: [app/Models/Document/Document.php:101](), [app/Models/Document/Document.php:156-169]()

---

## Multi-Currency Support

Each document locks in the exchange rate and currency code at creation time via `currency_code` and `currency_rate` [app/Models/Document/Document.php:44-45](). The relationship is defined as:

```php
public function currency()
{
    return $this->belongsTo('App\Models\Setting\Currency', 'currency_code', 'code');
}
```
When transactions are attached, amounts are converted dynamically using the `convertBetween()` helper method provided by the `Currencies` trait [app/Models/Document/Document.php:398-400]().

Sources: [app/Models/Document/Document.php:128-131]()

---

## Query Scopes and Status Management

### Scopes

The `App\Models\Document\Document` model includes query scopes for filtering by status, date, and type:
- `scopeType(Builder $query, string $type)` [app/Models/Document/Document.php:226]()
- `scopeInvoice(Builder $query)` [app/Models/Document/Document.php:231]()
- `scopeBill(Builder $query)` [app/Models/Document/Document.php:236]()
- `scopeInvoiceRecurring(Builder $query)` [app/Models/Document/Document.php:241]()
- `scopeBillRecurring(Builder $query)` [app/Models/Document/Document.php:248]()

### Status Management

Statuses progress from `draft` to `sent`/`received`, `partial`, `paid`, or `cancelled`. The `getStatusLabelAttribute()` accessor maps these states to CSS classes for UI badges [app/Models/Document/Document.php:469-480]().

Sources: [app/Models/Document/Document.php:226-255](), [app/Models/Document/Document.php:469-480]()

---

## Summary of Key Files

| Class / Component | File Path | Role |
|-------------------|-----------|------|
| `App\Models\Document\Document` | [app/Models/Document/Document.php:1-223]() | Main financial document model |
| `App\Models\Document\DocumentItem` | [app/Models/Document/DocumentItem.php:1-170]() | Line items entity |
| `App\Models\Document\DocumentTotal` | [app/Models/Document/DocumentTotal.php:1-1]() | Subtotals, discounts, taxes, and grand totals |
| `App\Jobs\Document\CreateDocumentItemsAndTotals` | [app/Jobs/Document/CreateDocumentItemsAndTotals.php:1-159]() | Job pipeline computing document totals |
| `App\Jobs\Document\CreateDocumentItem` | [app/Jobs/Document/CreateDocumentItem.php:1-180Job]() | Line item calculation and tax assignment |
| `App\Models\Banking\Transaction` | [app/Models/Banking\Transaction.php:1-230]() | Payment transaction linkages |

Sources: [app/Models/Document/Document.php:1-223](), [app/Models/Document/DocumentItem.php:1-170](), [app/Jobs/Document/CreateDocumentItemsAndTotals.php:1-159]()

---

# Page: Document Creation and Editing

# Document Creation and Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Events/Document/DocumentMarkedSent.php](app/Events/Document/DocumentMarkedSent.php)
- [app/Http/Controllers/Portal/Invoices.php](app/Http/Controllers/Portal/Invoices.php)
- [app/Http/Middleware/Money.php](app/Http/Middleware/Money.php)
- [app/Http/Requests/Auth/User.php](app/Http/Requests/Auth/User.php)
- [app/Http/Requests/Banking/Transaction.php](app/Http/Requests/Banking/Transaction.php)
- [app/Http/Requests/Banking/Transfer.php](app/Http/Requests/Banking/Transfer.php)
- [app/Http/Requests/Common/Contact.php](app/Http/Requests/Common/Contact.php)
- [app/Http/Requests/Common/Import.php](app/Http/Requests/Common/Import.php)
- [app/Http/Requests/Common/Item.php](app/Http/Requests/Common/Item.php)
- [app/Http/Requests/Document/Document.php](app/Http/Requests/Document/Document.php)
- [app/Http/Requests/Document/DocumentItem.php](app/Http/Requests/Document/DocumentItem.php)
- [app/Http/Requests/Portal/InvoiceConfirm.php](app/Http/Requests/Portal/InvoiceConfirm.php)
- [app/Http/Requests/Portal/InvoicePayment.php](app/Http/Requests/Portal/InvoicePayment.php)
- [app/Http/Requests/Portal/Profile.php](app/Http/Requests/Portal/Profile.php)
- [app/Http/Requests/Setting/Category.php](app/Http/Requests/Setting/Category.php)
- [app/Http/Requests/Setting/Currency.php](app/Http/Requests/Setting/Currency.php)
- [app/Http/Requests/Setting/Setting.php](app/Http/Requests/Setting/Setting.php)
- [app/Http/Requests/Setting/Tax.php](app/Http/Requests/Setting/Tax.php)
- [app/Jobs/Document/CreateDocumentItem.php](app/Jobs/Document/CreateDocumentItem.php)
- [app/Jobs/Document/CreateDocumentItemsAndTotals.php](app/Jobs/Document/CreateDocumentItemsAndTotals.php)
- [app/Listeners/Document/MarkDocumentCancelled.php](app/Listeners/Document/MarkDocumentCancelled.php)
- [app/Listeners/Document/MarkDocumentReceived.php](app/Listeners/Document/MarkDocumentReceived.php)
- [app/Listeners/Document/MarkDocumentSent.php](app/Listeners/Document/MarkDocumentSent.php)
- [app/Listeners/Document/MarkDocumentViewed.php](app/Listeners/Document/MarkDocumentViewed.php)
- [app/Listeners/Document/SendDocumentViewNotification.php](app/Listeners/Document/SendDocumentViewNotification.php)
- [app/Models/Document/DocumentHistory.php](app/Models/Document/DocumentHistory.php)
- [app/Models/Document/DocumentItem.php](app/Models/Document/DocumentItem.php)
- [app/Models/Document/DocumentItemTax.php](app/Models/Document/DocumentItemTax.php)
- [app/Models/Document/DocumentTotal.php](app/Models/Document/DocumentTotal.php)
- [app/Providers/Validation.php](app/Providers/Validation.php)
- [app/View/Components/Documents/Form/Advanced.php](app/View/Components/Documents/Form/Advanced.php)
- [app/View/Components/Documents/Form/Buttons.php](app/View/Components/Documents/Form/Buttons.php)
- [app/View/Components/Documents/Form/Company.php](app/View/Components/Documents/Form/Company.php)
- [app/View/Components/Documents/Form/Content.php](app/View/Components/Documents/Form/Content.php)
- [app/View/Components/Documents/Form/Footer.php](app/View/Components/Documents/Form/Footer.php)
- [app/View/Components/Documents/Form/Items.php](app/View/Components/Documents/Form/Items.php)
- [app/View/Components/Documents/Form/LineItem.php](app/View/Components/Documents/Form/LineItem.php)
- [app/View/Components/Documents/Form/Main.php](app/View/Components/Documents/Form/Main.php)
- [app/View/Components/Documents/Form/Metadata.php](app/View/Components/Documents/Form/Metadata.php)
- [app/View/Components/Documents/Form/Note.php](app/View/Components/Documents/Form/Note.php)
- [app/View/Components/Documents/Form/Totals.php](app/View/Components/Documents/Form/Totals.php)
- [app/View/Components/Documents/Script.php](app/View/Components/Documents/Script.php)
- [app/View/Components/Documents/Show/GetPaid.php](app/View/Components/Documents/Show/GetPaid.php)
- [app/View/Components/Documents/Show/MakePayment.php](app/View/Components/Documents/Show/MakePayment.php)
- [app/View/Components/Form/Buttons.php](app/View/Components/Form/Buttons.php)
- [resources/assets/js/views/common/documents.js](resources/assets/js/views/common/documents.js)
- [resources/lang/en-GB/auth.php](resources/lang/en-GB/auth.php)
- [resources/lang/en-GB/documents.php](resources/lang/en-GB/documents.php)
- [resources/lang/en-GB/passwords.php](resources/lang/en-GB/passwords.php)
- [resources/lang/en-GB/validation.php](resources/lang/en-GB/validation.php)
- [resources/views/components/documents/form/advanced.blade.php](resources/views/components/documents/form/advanced.blade.php)
- [resources/views/components/documents/form/buttons.blade.php](resources/views/components/documents/form/buttons.blade.php)
- [resources/views/components/documents/form/content.blade.php](resources/views/components/documents/form/content.blade.php)
- [resources/views/components/documents/form/items.blade.php](resources/views/components/documents/form/items.blade.php)
- [resources/views/components/documents/form/line-item.blade.php](resources/views/components/documents/form/line-item.blade.php)
- [resources/views/components/documents/form/main.blade.php](resources/views/components/documents/form/main.blade.php)
- [resources/views/components/documents/form/totals.blade.php](resources/views/components/documents/form/totals.blade.php)
- [resources/views/components/documents/script.blade.php](resources/views/components/documents/script.blade.php)
- [resources/views/components/documents/show/content.blade.php](resources/views/components/documents/show/content.blade.php)
- [resources/views/components/layouts/auth/slider.blade.php](resources/views/components/layouts/auth/slider.blade.php)
- [resources/views/portal/invoices/preview.blade.php](resources/views/portal/invoices/preview.blade.php)
- [resources/views/portal/invoices/show.blade.php](resources/views/portal/invoices/show.blade.php)
- [resources/views/portal/invoices/signed.blade.php](resources/views/portal/invoices/signed.blade.php)
- [resources/views/purchases/bills/create.blade.php](resources/views/purchases/bills/create.blade.php)
- [resources/views/purchases/bills/edit.blade.php](resources/views/purchases/bills/edit.blade.php)
- [resources/views/purchases/bills/print.blade.php](resources/views/purchases/bills/print.blade.php)
- [resources/views/purchases/bills/show.blade.php](resources/views/purchases/bills/show.blade.php)
- [resources/views/sales/invoices/create.blade.php](resources/views/sales/invoices/create.blade.php)
- [resources/views/sales/invoices/edit.blade.php](resources/views/sales/invoices/edit.blade.php)
- [resources/views/sales/invoices/print_classic.blade.php](resources/views/sales/invoices/print_classic.blade.php)
- [resources/views/sales/invoices/print_default.blade.php](resources/views/sales/invoices/print_default.blade.php)
- [resources/views/sales/invoices/print_modern.blade.php](resources/views/sales/invoices/print_modern.blade.php)
- [resources/views/sales/invoices/show.blade.php](resources/views/sales/invoices/show.blade.php)
- [tests/Feature/Performance/N1QueryOptimizationTest.php](tests/Feature/Performance/N1QueryOptimizationTest.php)
- [tests/Unit/Utilities/CalculationToQuantityTest.php](tests/Unit/Utilities/CalculationToQuantityTest.php)

</details>



This page documents the create and edit forms, the `documents.js` Vue application, real-time calculation logic (taxes, discounts, currency conversion), validation requests, form submission flow, and the `CreateDocumentItemsAndTotals` job pipeline within the Akaunting codebase.

## Overview

The document creation and editing architecture bridges a rich client-side Vue.js interface with server-side validation and job pipelines. The frontend application is powered by `resources/assets/js/views/common/documents.js`, which handles reactive updates for line items, real-time tax/discount calculations, multi-currency conversion, and state management via the `Form` plugin (`resources/assets/js/plugins/form.js`).

**Document Creation Flow and Code Mapping:**

```mermaid
flowchart TB
    UserAction["User Action in UI"] --> onSelectedItem["onSelectedItem()"]
    onSelectedItem --> onAddItem["onAddItem()"]
    onAddItem --> FormItems["form.items.push()"]
    FormItems --> ItemsArray["items.push()"]
    ItemsArray --> onCalculateTotal["onCalculateTotal()"]
    
    UserInput["User modifies quantity/price/tax"] --> onCalculateTotal
    onCalculateTotal --> calculateTotalBeforeDiscountAndTax["calculateTotalBeforeDiscountAndTax()"]
    onCalculateTotal --> calculateItemTax["calculateItemTax()"]
    calculateItemTax --> calculateTotalsTax["calculateTotalsTax()"]
    calculateTotalsTax --> UpdateTotals["Update totals.sub, totals.taxes, totals.total"]
    
    SubmitAction["User Submits Form"] --> FormSubmit["form.submit()"]
    FormSubmit --> Controller["Document Controller"]
    Controller --> CreateDocumentItemsAndTotals["CreateDocumentItemsAndTotals Job"]
    CreateDocumentItemsAndTotals --> DocumentSaved["Document saved with items and totals"]
```

Sources:
- [resources/assets/js/views/common/documents.js:23-121]()
- [app/Jobs/Document/CreateDocumentItemsAndTotals.php:16-159]()

---

## Vue.js Application Structure

The document form Vue application is mounted on `#main-body` (`[resources/assets/js/views/common/documents.js:23-28]()`) and coordinates form state, line items, taxes, and totals.

**Vue Application Data Model & Component Architecture:**

```mermaid
classDiagram
    class DocumentVueApp {
        +Form form
        +Object totals
        +Array items
        +Array selected_items
        +Array taxes
        +Object currency_symbol
        +onCalculateTotal()
        +onAddItem()
        +onSelectedTax()
        +onChangeCurrency()
    }
    
    class Form {
        +Array items
        +String currency_code
        +Number currency_rate
        +Number discount
        +String discount_type
        +submit()
    }
    
    class TotalsData {
        +Number sub
        +Number item_discount
        +Number discount
        +Array taxes
        +Number total
    }
    
    class ItemData {
        +Number item_id
        +String name
        +String description
        +Number quantity
        +Number price
        +Array tax_ids
        +Number discount
        +String discount_type
        +Number total
    }
    
    DocumentVueApp --> Form
    DocumentVueApp --> TotalsData
    DocumentVueApp --> ItemData
```

### Blade Components for Form Layout

The server-side Blade templates structure the DOM elements that the Vue instance binds to:

| Component | File Path | Purpose |
|-----------|-----------|---------|
| `x-documents.form.items` | `resources/views/components/documents/form/items.blade.php` | Main items table container and headers |
| `x-documents.form.line-item` | `resources/views/components/documents/form/line-item.blade.php` | Individual item row with drag handle, inputs, taxes |
| `x-documents.form.totals` | `resources/views/components/documents/form/totals.blade.php` | Totals summary table (subtotal, taxes, discounts, grand total) |

Sources:
- [resources/assets/js/views/common/documents.js:34-91]()
- [resources/views/components/documents/form/items.blade.php:1-124]()
- [resources/views/components/documents/form/line-item.blade.php:1-128]()
- [resources/views/components/documents/form/totals.blade.php:1-125]()

---

## Dynamic Line Item Management

Line items are managed via reactive arrays inside `documents.js` and rendered using `resources/views/components/documents/form/line-item.blade.php`. Items can be added via the item selection component or created inline, and reordered using `vuedraggable` (`[resources/views/components/documents/form/line-item.blade.php:1]()`).

**Item Selection and Addition Sequence:**

```mermaid
sequenceDiagram
    participant User
    participant DocumentsJS as "documents.js"
    participant LineItemBlade as "line-item.blade.php"
    participant FormPlugin as "Form Plugin"
    
    User->>LineItemBlade: Enter item name / select catalog item
    LineItemBlade->>DocumentsJS: onAddItem() / onSelectedItem()
    DocumentsJS->>DocumentsJS: Push to form.items & items array
    DocumentsJS->>DocumentsJS: onCalculateTotal()
    User->>LineItemBlade: Modify quantity or price
    LineItemBlade->>DocumentsJS: @input="onCalculateTotal"
    DocumentsJS->>DocumentsJS: Recalculate subtotal, taxes, totals
```

### Drag-and-Drop Reordering
When items are reordered via drag-and-drop, the `onItemSortUpdate` hook updates the index positions (`[resources/assets/js/views/common/documents.js:1]()`).

Sources:
- [resources/assets/js/views/common/documents.js:23-121]()
- [resources/views/components/documents/form/line-item.blade.php:1-128]()

---

## Real-Time Calculation Logic

Real-time calculation is handled by `onCalculateTotal()` in `documents.js`, executing client-side computations for sub-totals, discounts, taxes, and currency conversions before form submission.

### Tax Calculation Pipeline
The `calculateItemTax()` method processes five distinct tax types sequentially:
1. **Inclusive Taxes**: Extracted from the gross price (`price - (price / (1 + rate/100))`).
2. **Fixed Taxes**: Computed as `rate * quantity`.
3. **Normal Taxes**: Computed as `price_for_tax * (rate / 100)`.
4. **Withholding Taxes**: Computed as negative values (`-price_for_tax * (rate / 100)`).
5. **Compound Taxes**: Applied against the running total including prior taxes.

### Discount Application
Discounts operate at two levels:
- **Line Item Discounts**: Computed per row in `calculateTotalBeforeDiscountAndTax()` (`[resources/assets/js/views/common/documents.js]` ).
- **Document-Level Discounts**: Managed via `onAddTotalDiscount()` (`[resources/assets/js/views/common/documents.js]`), supporting percentage or fixed modes distributed across items.

Sources:
- [resources/assets/js/views/common/documents.js:1192]()
- [resources/views/components/documents/form/totals.blade.php:1-125]()

---

## Validation Requests

Incoming HTTP requests for document creation and updates are validated by `App\Http\Requests\Document\Document`.

**Validation Rules Overview (`[app/Http/Requests/Document/Document.php:48-68]()`):**
- `type`: Required string (`invoice` or `bill`).
- `document_number`: Required string, unique per company and document type.
- `issued_at` & `due_at`: Required date formats (`Y-m-d H:i:s`), with `issued_at` before or equal to `due_at`.
- `items.*.name`: Required string (max 255 chars).
- `items.*.price`: Required amount format.
- `currency_code`: Required valid currency string.
- `contact_id`: Required integer.

**Money Normalization Middleware:**
Prior to reaching form requests, `App\Http\Middleware\Money` normalizes numeric inputs and currency symbols across `amount`, `sale_price`, `purchase_price`, and line item prices (`[app/Http/Middleware/Money.php:20-99]()`).

Sources:
- [app/Http/Requests/Document/Document.php:10-127]()
- [app/Http/Middleware/Money.php:11-121]()

---

## Form Submission and `CreateDocumentItemsAndTotals` Job Pipeline

When the form is submitted via the Vue `Form` plugin, the controller persists the parent `Document` model and dispatches the `CreateDocumentItemsAndTotals` job to handle line items, taxes, and document totals (`[app/Jobs/Document/CreateDocumentItemsAndTotals.php:16-159]()`).

**Job Execution Flow:**

```mermaid
sequenceDiagram
    participant Controller as "Document Controller"
    participant Job as "CreateDocumentItemsAndTotals"
    participant ItemJob as "CreateDocumentItem"
    participant DB as "Database"
    
    Controller->>Job: Dispatch(document, request)
    Job->>Job: createItems()
    loop For each line item
        Job->>ItemJob: Calculate taxes & discounts
        ItemJob->>DB: Insert DocumentItem & DocumentItemTax
    end
    Job->>DB: Create DocumentTotal (sub_total)
    Job->>DB: Create DocumentTotal (item_discount)
    Job->>DB: Create DocumentTotal (discount)
    Job->>DB: Create DocumentTotal (tax records)
    Job->>DB: Create DocumentTotal (extra totals / shipping)
    Job->>DB: Create DocumentTotal (total)
    Job-->>Controller: Pipeline complete
```

### Job Responsibilities
- **`CreateDocumentItemsAndTotals`**: Coordinates subtotal aggregation, line item discounts, global document discounts, aggregated tax totals, extra totals (e.g., shipping), and final grand total persistence into the `document_totals` table (`[app/Jobs/Document/CreateDocumentItemsAndTotals.php:29-159]()`).
- **`CreateDocumentItem`**: Handles individual item creation and calculates item-specific tax breakdowns (`[app/Jobs/Document/CreateDocumentItem.php]()`).

Sources:
- [app/Jobs/Document/CreateDocumentItemsAndTotals.php:16-159]()

---

# Page: Document Display and Print Templates

# Document Display and Print Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/View/Components/Contacts/Show/Content.php](app/View/Components/Contacts/Show/Content.php)
- [app/View/Components/Documents/Index/Information.php](app/View/Components/Documents/Index/Information.php)
- [app/View/Components/Script/Declaration.php](app/View/Components/Script/Declaration.php)
- [app/View/Components/Table/Actions.php](app/View/Components/Table/Actions.php)
- [public/css/print.css](public/css/print.css)
- [resources/views/banking/transfers/print_default.blade.php](resources/views/banking/transfers/print_default.blade.php)
- [resources/views/components/documents/index/information.blade.php](resources/views/components/documents/index/information.blade.php)
- [resources/views/components/documents/show/template.blade.php](resources/views/components/documents/show/template.blade.php)
- [resources/views/components/documents/template/classic.blade.php](resources/views/components/documents/template/classic.blade.php)
- [resources/views/components/documents/template/default.blade.php](resources/views/components/documents/template/default.blade.php)
- [resources/views/components/documents/template/line-item.blade.php](resources/views/components/documents/template/line-item.blade.php)
- [resources/views/components/documents/template/modern.blade.php](resources/views/components/documents/template/modern.blade.php)
- [resources/views/components/script/declaration.blade.php](resources/views/components/script/declaration.blade.php)
- [resources/views/components/transactions/show/template.blade.php](resources/views/components/transactions/show/template.blade.php)
- [resources/views/components/transactions/template/default.blade.php](resources/views/components/transactions/template/default.blade.php)
- [resources/views/components/transfers/show/content.blade.php](resources/views/components/transfers/show/content.blade.php)
- [resources/views/components/transfers/template/default.blade.php](resources/views/components/transfers/template/default.blade.php)
- [resources/views/components/transfers/template/second.blade.php](resources/views/components/transfers/template/second.blade.php)
- [resources/views/components/transfers/template/third.blade.php](resources/views/components/transfers/template/third.blade.php)

</details>



## Purpose and Scope

This page documents Akaunting's document template system for displaying and printing financial documents (invoices, bills, etc.). It covers the three built-in templates (`default`, `modern`, `classic`), the Blade component structure, print-specific styling via `print.css`, line-item rendering logic, and the stack-based extension points that allow modules to customize document output.

For information about the database structure behind documents, see [Document Data Models](#2.1). For information about creating and editing documents, see [Document Creation and Editing](#2.2).

## Template System Overview

Akaunting includes three built-in document templates that share a common structure but differ in visual styling:

| Template | File | Key Characteristics |
|----------|------|---------------------|
| Default | `default.blade.php` | Clean layout with bordered sections, company logo and details split left/right |
| Modern | `modern.blade.php` | Colored header/footer sections using `$backgroundColor`, circular logo badge |
| Classic | `classic.blade.php` | Traditional design with decorative frame around document number, dashed borders |

All templates render through a switch statement in the show template component that selects the appropriate template based on document settings.

**Template Selection Flow**

```mermaid
flowchart LR
    ShowTemplate["x-documents.show.template"] --> SwitchCase["@switch($documentTemplate)"]
    SwitchCase --> DefaultCase["@case('default')"]
    SwitchCase --> ModernCase["@case('modern')"]
    SwitchCase --> ClassicCase["@case('classic')"]
    SwitchCase --> CustomCase["@default (custom template)"]
    
    DefaultCase --> DefaultBlade["x-documents.template.default"]
    ModernCase --> ModernBlade["x-documents.template.modern"]
    ClassicCase --> ClassicBlade["x-documents.template.classic"]
    CustomCase --> IncludeCustom["@include($documentTemplate)"]
    
    DefaultBlade --> LineItem["x-documents.template.line-item"]
    ModernBlade --> LineItem
    ClassicBlade --> LineItem
```

Sources:
- [resources/views/components/documents/show/template.blade.php]()
- [resources/views/components/documents/template/default.blade.php]()
- [resources/views/components/documents/template/modern.blade.php]()
- [resources/views/components/documents/template/classic.blade.php]()
- [resources/views/components/documents/template/line-item.blade.php]()

## Template Structure and Sections

All templates follow a consistent structural pattern with six major sections, each wrapped in Blade stack directives for extensibility:

**Template Section Hierarchy**

```mermaid
flowchart TD
    Root["<div class='print-template'>"] --> Title["Title Section (lines 1-12)"]
    Root --> Company["Company Section (lines 14-85)"]
    Root --> Contact["Contact & Document Info (lines 87-220)"]
    Root --> Items["Items Table (lines 222-311)"]
    Root --> Footer["Footer/Totals (lines 313-392)"]
    
    Title --> TitleStack["@stack('title_input_start')"]
    Company --> LogoStack["@stack('company_logo_input_start')"]
    Company --> NameStack["@stack('company_name_input_start')"]
    Contact --> ContactNameStack["@stack('name_input_start')"]
    Items --> ItemsLoop["@foreach($document->items)"]
    ItemsLoop --> LineItemComponent["x-documents.template.line-item"]
    Footer --> NotesStack["@stack('notes_input_start')"]
    Footer --> TotalsLoop["@foreach($document->totals_sorted)"]
```

### Section 1: Document Title

Displays the document type heading (e.g., "INVOICE", "BILL").

```php
<div class="text text-dark">
    @stack('title_input_start')
    <h3>{{ $textDocumentTitle }}</h3>
    @stack('title_input_end')
</div>
```

Sources:
- [resources/views/components/documents/template/default.blade.php]()
- [resources/views/components/documents/template/modern.blade.php]()
- [resources/views/components/documents/template/classic.blade.php]()

### Section 2: Company Information

Renders the issuing company's details with conditional visibility flags:

| Variable | Purpose |
|----------|---------|
| `$hideCompanyLogo` | Controls logo display |
| `$hideCompanyDetails` | Hides entire company block |
| `$hideCompanyName` | Hides company name only |
| `$hideCompanyAddress` | Hides address |
| `$hideCompanyTaxNumber` | Hides tax registration number |
| `$hideCompanyPhone` | Hides phone number |
| `$hideCompanyEmail` | Hides email address |

**Default Template Layout**: Logo left (58% width), company details right (42% width) with `border-bottom-1` separator.

**Modern Template Difference**: Both columns wrapped in colored header bar using inline style `background-color:{{ $backgroundColor }}` with `-webkit-print-color-adjust: exact` for print preservation.

**Classic Template Difference**: Logo positioned with `c-logo` class, followed by decorative frame containing document number.

Sources:
- [resources/views/components/documents/template/default.blade.php]()
- [resources/views/components/documents/template/modern.blade.php]()
- [resources/views/components/documents/template/classic.blade.php]()

### Section 3: Contact and Document Details

Split into two columns: contact information (60% width) and document metadata (40% width).

**Contact Column Stack Points**:
- `name_input_start/end` - Customer/vendor name
- `address_input_start/end` - Mailing address
- `tax_number_input_start/end` - Tax ID
- `phone_input_start/end` - Phone number
- `email_input_start/end` - Email address

**Document Metadata Stack Points**:
- `document_number_input_start/end` - Invoice/bill number
- `order_number_input_start/end` - Purchase order reference
- `issued_at_input_start/end` - Issue date
- `due_at_input_start/end` - Due/expiry date

Sources:
- [resources/views/components/documents/template/default.blade.php]()
- [resources/views/components/documents/template/modern.blade.php]()
- [resources/views/components/documents/template/classic.blade.php]()

### Section 4: Items Table

Renders line items in a table structure with customizable columns.

**Column Configuration**:
Columns are conditionally rendered based on hide flags and the `localisation.discount_location` setting (values: `'total'`, `'item'`, `'both'`).

**Standard Columns**:
1. Item name/description - `class="item"` (40% width)
2. Quantity - `class="quantity"` (10% width, right-aligned)
3. Price - `class="price"` (20% width, right-aligned)
4. Discount - `class="discount"` (10% width, conditional)
5. Total - `class="total"` (20% width, right-aligned)

**Tbody Iteration**:
```php
@foreach($document->items as $item)
    <x-documents.template.line-item
        type="{{ $type }}"
        :item="$item"
        :document="$document"
        hide-items="{{ $hideItems }}"
        hide-name="{{ $hideName }}"
        hide-description="{{ $hideDescription }}"
        hide-quantity="{{ $hideQuantity }}"
        hide-price="{{ $hidePrice }}"
        hide-discount="{{ $hideDiscount }}"
        hide-amount="{{ $hideAmount }}"
    />
@endforeach
```

Sources:
- [resources/views/components/documents/template/default.blade.php]()
- [resources/views/components/documents/template/modern.blade.php]()
- [resources/views/components/documents/template/classic.blade.php]()

## Line Item Component

The `line-item.blade.php` component (`x-documents.template.line-item`) renders a single table row for each document item with extensive stack extension points.

**Component Structure**

```mermaid
flowchart TD
    TR["<tr>"] --> ItemIDStackStart["@stack($item->id . '_line_item_start')"]
    TR --> NameTD["Name/Description TD"]
    TR --> QuantityTD["Quantity TD"]
    TR --> PriceTD["Price TD"]
    TR --> DiscountTD["Discount TD (conditional)"]
    TR --> TotalTD["Total TD"]
    TR --> ItemIDStackEnd["@stack($item->id . '_line_item_end')"]
    
    NameTD --> NameStack["@stack('name_td_start')"]
    NameTD --> NameContent["Item Name"]
    NameTD --> DescContent["Description (truncated to 500 chars)"]
    NameTD --> CustomFieldsStack["@stack('item_custom_fields')"]
    NameTD --> ItemCustomStack["@stack('item_custom_fields_' . $item->id)"]
    NameTD --> NameStackEnd["@stack('name_td_end')"]
```

### Column Rendering Logic

**Name/Description Column**:
```php
@if (! $hideItems || (! $hideName && ! $hideDescription))
    <td class="item text text-alignment-left ltr:text-left rtl:text-right max-w-0">
        @if (! $hideName)
            {{ $item->name }} <br/>
        @endif
        
        @if (! $hideDescription)
            @if (! empty($item->description))
                <div class="small-text break-words">
                    <x-nl2br :value="\Illuminate\Support\Str::limit($item->description, 500)" />
                </div>
            @endif
        @endif
        
        @stack('item_custom_fields')
        @stack('item_custom_fields_' . $item->id)
    </td>
@endif
```

**Quantity Column**:
Displays `$item->quantity` right-aligned.

**Price Column**:
Uses `<x-money>` component to format `$item->price` with `$document->currency_code`.

**Discount Column**:
Conditional rendering based on `localisation.discount_location` setting. Handles two discount types: percentage and fixed.

**Total Column**:
Displays `$item->total` formatted with `<x-money>` component.

Sources:
- [resources/views/components/documents/template/line-item.blade.php]()

## Print CSS Styling System

The `public/css/print.css` file provides all document display and print styling. It is loaded on document show pages and print views.

### Core Layout System

**Column Grid Classes**:
- `.col-100`: 100% width
- `.col-60`: 60% width
- `.col-40`: 40% width
- `.col-58`: 58% width
- `.col-42`: 42% width
- `.col-50`: 50% width
- `.col-33`: 33% width

All use `display: inline-block; vertical-align: top` for inline alignment.

### RTL/LTR Bidirectional Support

Directional classes adapt to `html[dir]` attribute via utilities handling text alignment, floats, margins, and padding.

Sources:
- [public/css/print.css]()

## Template Rendering Flow

The template rendering process involves several components working together:

**Document Show Page to Template Component**

```mermaid
sequenceDiagram
    participant Controller as "Invoices/Bills Controller"
    participant ShowBlade as "show.blade.php"
    participant ShowContent as "x-documents.show.content"
    participant ShowTemplate as "x-documents.show.template"
    participant TemplateSwitch as "@switch($documentTemplate)"
    participant TemplateBlade as "Template Blade File"
    participant LineItem as "x-documents.template.line-item"
    
    Controller->>ShowBlade: Pass $invoice/$bill
    ShowBlade->>ShowContent: Pass type, document
    ShowContent->>ShowTemplate: Pass template name, props
    ShowTemplate->>TemplateSwitch: Evaluate template name
    TemplateSwitch->>TemplateBlade: Load specific template
    TemplateBlade->>TemplateBlade: Render sections with @stack points
    TemplateBlade->>LineItem: @foreach items, render each
    LineItem-->>TemplateBlade: Return item HTML
    TemplateBlade-->>ShowTemplate: Return complete template HTML
    ShowTemplate-->>ShowContent: Return wrapped in shadow-2xl card
    ShowContent-->>ShowBlade: Return complete content
    ShowBlade-->>Controller: Return final HTML
```

### Template Resolution Process

The `x-documents.show.template` component acts as a dispatcher switching between `classic`, `modern`, `default`, or fallback custom templates via `@include($documentTemplate)`.

Sources:
- [resources/views/components/documents/show/template.blade.php]()

## Transaction and Transfer Templates

In addition to document templates, Akaunting provides similar template systems for transactions (income/expenses) and transfers.

### Transaction Templates

Transaction templates follow the same pattern as document templates but with a simpler structure (`x-transactions.template.default`), rendering company information, transaction details, contact information, related documents, and tax breakdown.

Sources:
- [resources/views/components/transactions/template/default.blade.php]()

### Transfer Templates

Transfer templates (`default`, `second`, `third`) are specialized for displaying bank account transfers between accounts, supporting vertical or side-by-side account layouts.

Sources:
- [resources/views/components/transfers/template/default.blade.php]()
- [resources/views/components/transfers/template/second.blade.php]()
- [resources/views/components/transfers/template/third.blade.php]()

---

# Page: Document Lifecycle and Status Management

# Document Lifecycle and Status Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Console/Commands/BillReminder.php](app/Console/Commands/BillReminder.php)
- [app/Console/Commands/InvoiceReminder.php](app/Console/Commands/InvoiceReminder.php)
- [app/Console/Commands/RecurringCheck.php](app/Console/Commands/RecurringCheck.php)
- [app/Events/Document/DocumentCreated.php](app/Events/Document/DocumentCreated.php)
- [app/Events/Document/DocumentRecurring.php](app/Events/Document/DocumentRecurring.php)
- [app/Http/Controllers/Common/Uploads.php](app/Http/Controllers/Common/Uploads.php)
- [app/Listeners/Document/SendDocumentRecurringNotification.php](app/Listeners/Document/SendDocumentRecurringNotification.php)
- [app/Listeners/Document/SettingFieldCreated.php](app/Listeners/Document/SettingFieldCreated.php)
- [app/Listeners/Document/SettingFieldUpdated.php](app/Listeners/Document/SettingFieldUpdated.php)
- [app/Models/Banking/Transaction.php](app/Models/Banking/Transaction.php)
- [app/Models/Common/Contact.php](app/Models/Common/Contact.php)
- [app/Models/Common/Recurring.php](app/Models/Common/Recurring.php)
- [app/Models/Document/Document.php](app/Models/Document/Document.php)
- [app/Traits/Recurring.php](app/Traits/Recurring.php)
- [app/Traits/Transactions.php](app/Traits/Transactions.php)
- [app/Traits/Uploads.php](app/Traits/Uploads.php)
- [app/Utilities/Recurring.php](app/Utilities/Recurring.php)
- [app/View/Components/Documents/Show/Schedule.php](app/View/Components/Documents/Show/Schedule.php)
- [app/View/Components/Form/Group/Attachment.php](app/View/Components/Form/Group/Attachment.php)
- [app/View/Components/Form/Group/Recurring.php](app/View/Components/Form/Group/Recurring.php)
- [resources/assets/js/components/AkauntingRecurring.vue](resources/assets/js/components/AkauntingRecurring.vue)
- [resources/lang/en-GB/recurring.php](resources/lang/en-GB/recurring.php)
- [resources/views/banking/recurring_transactions/index.blade.php](resources/views/banking/recurring_transactions/index.blade.php)
- [resources/views/banking/recurring_transactions/show.blade.php](resources/views/banking/recurring_transactions/show.blade.php)
- [resources/views/components/documents/form/recurring.blade.php](resources/views/components/documents/form/recurring.blade.php)
- [resources/views/components/documents/index/recurring_templates.blade.php](resources/views/components/documents/index/recurring_templates.blade.php)
- [resources/views/components/documents/show/more-buttons.blade.php](resources/views/components/documents/show/more-buttons.blade.php)
- [resources/views/components/form/group/recurring.blade.php](resources/views/components/form/group/recurring.blade.php)
- [resources/views/components/transactions/show/buttons.blade.php](resources/views/components/transactions/show/buttons.blade.php)
- [resources/views/components/transactions/show/more-buttons.blade.php](resources/views/components/transactions/show/more-buttons.blade.php)
- [resources/views/purchases/recurring_bills/show.blade.php](resources/views/purchases/recurring_bills/show.blade.php)
- [resources/views/sales/recurring_invoices/show.blade.php](resources/views/sales/recurring_invoices/show.blade.php)
- [tests/Feature/Commands/RecurringCheckTest.php](tests/Feature/Commands/RecurringCheckTest.php)

</details>



This page details the status lifecycle of documents (invoices and bills) in Akaunting, including the state machine governing status transitions, payment-based status calculation, history tracking, recurring document templates, and banking reconciliation logic. Documents progress through states based on user actions and linked transactions, with automatic status updates as payments are recorded.

For information about document data models and relationships, see [Document Data Models](#2.1). For document creation and editing workflows, see [Document Creation and Editing](#2.2).

---

## Purpose and Scope

This documentation covers:
- The primary document statuses and their meanings
- Status transition rules and the state machine
- Payment-based status calculation (`paid`, `partial`, `amount_due`)
- The `DocumentHistory` model and status change tracking
- Recurring document schedules and automated generation via console commands
- Reconciliation state and its impact on document editability
- Code-level mapping of document operations to Eloquent models and traits

---

## Document Status Values

Documents in Akaunting use the `status` column in the `documents` table to track their lifecycle state. The `Document` model defines and handles the following statuses:

| Status | Description | Applicable To |
|--------|-------------|---------------|
| `draft` | Document created but not yet issued | Invoices, Bills |
| `sent` | Invoice sent to customer | Invoices only |
| `received` | Bill received from vendor | Bills only |
| `viewed` | Document viewed by contact via portal | Invoices, Bills |
| `partial` | Partially paid, amount due > 0 | Invoices, Bills |
| `paid` | Fully paid, amount due = 0 | Invoices, Bills |
| `cancelled` | Document cancelled, no further action | Invoices, Bills |

Sources: [app/Models/Document/Document.php:33-68](), [app/Models/Document/Document.php:469-480]()

---

## Document Status State Machine

The following diagram illustrates the valid status transitions for documents:

```mermaid
stateDiagram-v2
    [*] --> draft: "Create Document"
    
    draft --> sent: "Mark as Sent (invoice)"
    draft --> received: "Mark as Received (bill)"
    draft --> cancelled: "Cancel"
    
    sent --> viewed: "Contact Views Portal"
    received --> viewed: "Contact Views Portal"
    
    sent --> partial: "Record Partial Payment"
    received --> partial: "Record Partial Payment"
    viewed --> partial: "Record Partial Payment"
    
    partial --> paid: "Complete Payment"
    sent --> paid: "Record Full Payment"
    received --> paid: "Record Full Payment"
    viewed --> paid: "Record Full Payment"
    
    sent --> cancelled: "Cancel"
    received --> cancelled: "Cancel"
    viewed --> cancelled: "Cancel"
    partial --> cancelled: "Cancel"
    
    paid --> [*]
    cancelled --> [*]
```

**Key Transition Rules:**

1. **Draft to Sent/Received:** Triggered by user action (invoices use `sent`, bills use `received`).
2. **Sent/Received to Viewed:** Automatic when the contact views the document via a signed portal URL.
3. **Any to Partial:** Automatic when `0 < paid < amount` after a transaction is recorded.
4. **Any to Paid:** Automatic when `paid >= amount` after a transaction is recorded.
5. **Non-Paid to Cancelled:** User action via the cancellation route.
6. **Paid documents cannot be cancelled** (immutable final state).

Sources: [app/Models/Document/Document.php:469-480](), [app/Models/Document/Document.php:537-739]()

---

## Payment-Based Status Calculation

Document statuses are automatically updated based on linked transactions. The system calculates key attributes dynamically through Eloquent accessors.

### Code Entity Mapping: Payment and Reconciliation Architecture

The following diagram bridges natural language document lifecycle concepts with the underlying code entities (`App\Models\Document\Document`, `App\Models\Banking\Transaction`, and traits).

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        LP["Paid Amount Calculation"]
        LAD["Amount Due Calculation"]
        LR["Reconciliation Verification"]
    end

    subgraph CodeSpace["Code Entity Space"]
        DocModel["App\\Models\\Document\\Document"]
        TxModel["App\\Models\\Banking\\Transaction"]
        GetPaid["App\\Models\\Document\\Document::getPaidAttribute()"]
        GetDue["App\\Models\\Document\\Document::getAmountDueAttribute()"]
        GetReconciled["App\\Models\\Document\\Document::getReconciledAttribute()"]
        TxRel["App\\Models\\Document\\Document::transactions()"]
    end

    LP --> GetPaid
    LAD --> GetDue
    LR --> GetReconciled

    GetPaid --> TxRel
    GetReconciled --> TxRel
    TxRel --> TxModel
```

### Paid Amount Calculation

The `getPaidAttribute()` accessor calculates total payments with multi-currency support:

1. **Early Return:** If `status == 'paid'`, return full `amount` [app/Models/Document/Document.php:379-381]().
2. **Transaction Loading:** Lazy eager-load the `transactions` relationship if not already loaded [app/Models/Document/Document.php:390-392]().
3. **Currency Conversion:** For each transaction, if `transaction.currency_code != document.currency_code`, convert using currency conversion traits [app/Models/Document/Document.php:398-400]().
4. **Precision Handling:** Round the result to currency precision using `currency($code)->getPrecision()` [app/Models/Document/Document.php:387]().

Sources: [app/Models/Document/Document.php:373-407]()

### Amount Due Calculation

The `getAmountDueAttribute()` accessor computes the outstanding balance by subtracting `paid` from `amount`, rounded to the specific currency precision.

Sources: [app/Models/Document/Document.php:457-462]()

---

## DocumentHistory Tracking

The `DocumentHistory` model tracks status changes, sent/received timestamps, and significant events in a document's lifecycle.

### Relationship Structure

1. **`histories()`**: Returns all history records ordered by creation date [app/Models/Document/Document.php:143-146]().
2. **`last_history()`**: Returns the most recent history record with a default fallback [app/Models/Document/Document.php:148-154]().

### Tracked Status Events and Timestamps

- **Sent At Accessor (`getSentAtAttribute()`)**: Finds the first history record with status `sent` [app/Models/Document/Document.php:275-284]().
- **Received At Accessor (`getReceivedAtAttribute()`)**: Finds the first history record with status `received` [app/Models/Document/Document.php:286-295]().

Sources: [app/Models/Document/Document.php:143-154](), [app/Models/Document/Document.php:275-295]()

---

## Recurring Templates and Automated Generation

Recurring documents (invoices and bills) are managed via the `Recurring` trait and processed by scheduled Artisan console commands.

### Code Entity Mapping: Recurring Lifecycle

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        CheckSched["Check Scheduled Recurring Rules"]
        GenModel["Generate Document/Transaction Instance"]
        DispatchEvt["Dispatch Recurring Events"]
    end

    subgraph CodeSpace["Code Entity Space"]
        Cmd["App\\Console\\Commands\\RecurringCheck::handle()"]
        Trait["App\\Traits\\Recurring::getRecurringSchedule()"]
        RecModel["App\\Models\\Common\\Recurring"]
        DocClass["App\\Models\\Document\\Document"]
        Evt["App\\Events\\Document\\DocumentRecurring"]
    end

    CheckSched --> Cmd
    Cmd --> RecModel
    Cmd --> Trait
    GenModel --> DocClass
    DispatchEvt --> Evt
```

### Execution Pipeline

1. **`RecurringCheck` Command**: Iterates through active recurring schedules (`Recurring::active()`) [app/Console/Commands/RecurringCheck.php:51-57]().
2. **Schedule Transformation**: Utilizes `Recurr\Transformer\ArrayTransformer` inside `App\Traits\Recurring` to compute due dates based on frequency, interval, and limits [app/Traits/Recurring.php:98-108]().
3. **Model Instantiation**: Clones relations (`items`, `totals`) via `Cloner\Cloneable` and saves new document instances [app/Console/Commands/RecurringCheck.php:171-195]().
4. **Event Dispatching**: Fires `DocumentRecurring` and `TransactionRecurring` events upon successful creation [app/Console/Commands/RecurringCheck.php:180-192]().

Sources: [app/Console/Commands/RecurringCheck.php:40-195](), [app/Traits/Recurring.php:98-126]()

---

## Reconciliation State

Reconciliation marks when transactions have been verified against bank statements. Reconciled documents have restricted editability.

### Reconciled Attribute Calculation

The `getReconciledAttribute()` accessor determines if a document is fully reconciled:
1. Returns `0` if the document amount is zero [app/Models/Document/Document.php:416-418]().
2. Iterates over linked transactions and sums amounts where `reconciled = 1` [app/Models/Document/Document.php:427-443]().
3. Uses `bccomp()` for precise decimal comparison against `amount` [app/Models/Document/Document.php:445]().

### Impact on Document Operations

| Action | Allowed When Reconciled | Code Reference |
|--------|------------------------|----------------|
| **Edit** | ❌ No | [app/Models/Document/Document.php:565]() |
| **Show** | ✅ Yes | Always available |
| **Duplicate** | ✅ Yes | Always available |
| **Add Payment** | ❌ No (indirect) | Restricted by totals |
| **Print / PDF** | ✅ Yes | Always available |
| **Cancel** | ✅ Yes | [app/Models/Document/Document.php:690-701]() |
| **Delete** | ❌ No | Protected by transaction reconciliation checks |

Sources: [app/Models/Document/Document.php:414-450](), [app/Models/Document/Document.php:537-739]()

---

## Status-Based Action Availability

The `getLineActionsAttribute()` method dynamically generates available actions based on document status and reconciliation state [app/Models/Document/Document.php:537-739]().

- **Add Payment Action:** Available when status is not `paid`, is not a recurring template, and has outstanding balances [app/Models/Document/Document.php:590-621]().
- **Cancel Action:** Available for non-draft, non-recurring documents that are not already cancelled [app/Models/Document/Document.php:649-706]().

Sources: [app/Models/Document/Document.php:537-739]()

---

# Page: Customer Portal and Payments

# Customer Portal and Payments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Abstracts/Http/PaymentController.php](app/Abstracts/Http/PaymentController.php)
- [app/Http/Controllers/Api/Common/Translations.php](app/Http/Controllers/Api/Common/Translations.php)
- [app/Http/Controllers/Portal/Invoices.php](app/Http/Controllers/Portal/Invoices.php)
- [app/Http/Controllers/Portal/Payments.php](app/Http/Controllers/Portal/Payments.php)
- [app/Http/Controllers/Settings/Company.php](app/Http/Controllers/Settings/Company.php)
- [app/Http/Controllers/Settings/Email.php](app/Http/Controllers/Settings/Email.php)
- [app/Http/Controllers/Settings/Invoice.php](app/Http/Controllers/Settings/Invoice.php)
- [app/Http/Controllers/Settings/Localisation.php](app/Http/Controllers/Settings/Localisation.php)
- [app/Http/Controllers/Settings/Modules.php](app/Http/Controllers/Settings/Modules.php)
- [app/Http/Controllers/Settings/Schedule.php](app/Http/Controllers/Settings/Schedule.php)
- [app/Http/Requests/Common/Report.php](app/Http/Requests/Common/Report.php)
- [app/Jobs/Setting/CreateEmailTemplate.php](app/Jobs/Setting/CreateEmailTemplate.php)
- [app/Jobs/Setting/DeleteEmailTemplate.php](app/Jobs/Setting/DeleteEmailTemplate.php)
- [app/Jobs/Setting/UpdateEmailTemplate.php](app/Jobs/Setting/UpdateEmailTemplate.php)
- [app/Traits/Omnipay.php](app/Traits/Omnipay.php)
- [app/View/Components/Documents/Show/GetPaid.php](app/View/Components/Documents/Show/GetPaid.php)
- [app/View/Components/Documents/Show/MakePayment.php](app/View/Components/Documents/Show/MakePayment.php)
- [config/api.php](config/api.php)
- [database/seeds/EmailTemplates.php](database/seeds/EmailTemplates.php)
- [public/.htaccess](public/.htaccess)
- [public/img/credit_card/amex.png](public/img/credit_card/amex.png)
- [public/img/credit_card/chip.png](public/img/credit_card/chip.png)
- [public/img/credit_card/dinersclub.png](public/img/credit_card/dinersclub.png)
- [public/img/credit_card/discover.png](public/img/credit_card/discover.png)
- [public/img/credit_card/jcb.png](public/img/credit_card/jcb.png)
- [public/img/credit_card/mastercard.png](public/img/credit_card/mastercard.png)
- [public/img/credit_card/troy.png](public/img/credit_card/troy.png)
- [public/img/credit_card/unionpay.png](public/img/credit_card/unionpay.png)
- [public/img/credit_card/visa.png](public/img/credit_card/visa.png)
- [public/index.php](public/index.php)
- [resources/assets/js/components/CreditCard/Card.vue](resources/assets/js/components/CreditCard/Card.vue)
- [resources/assets/js/components/CreditCard/CardForm.vue](resources/assets/js/components/CreditCard/CardForm.vue)
- [resources/views/common/reports/create.blade.php](resources/views/common/reports/create.blade.php)
- [resources/views/common/reports/edit.blade.php](resources/views/common/reports/edit.blade.php)
- [resources/views/portal/invoices/finish.blade.php](resources/views/portal/invoices/finish.blade.php)
- [resources/views/portal/invoices/preview.blade.php](resources/views/portal/invoices/preview.blade.php)
- [resources/views/portal/invoices/show.blade.php](resources/views/portal/invoices/show.blade.php)
- [resources/views/portal/invoices/signed.blade.php](resources/views/portal/invoices/signed.blade.php)
- [resources/views/portal/payments/preview.blade.php](resources/views/portal/payments/preview.blade.php)
- [resources/views/portal/payments/show.blade.php](resources/views/portal/payments/show.blade.php)
- [resources/views/portal/payments/signed.blade.php](resources/views/portal/payments/signed.blade.php)
- [resources/views/purchases/bills/create.blade.php](resources/views/purchases/bills/create.blade.php)
- [resources/views/purchases/bills/edit.blade.php](resources/views/purchases/bills/edit.blade.php)
- [resources/views/purchases/bills/print.blade.php](resources/views/purchases/bills/print.blade.php)
- [resources/views/purchases/bills/show.blade.php](resources/views/purchases/bills/show.blade.php)
- [resources/views/sales/invoices/create.blade.php](resources/views/sales/invoices/create.blade.php)
- [resources/views/sales/invoices/edit.blade.php](resources/views/sales/invoices/edit.blade.php)
- [resources/views/sales/invoices/print_classic.blade.php](resources/views/sales/invoices/print_classic.blade.php)
- [resources/views/sales/invoices/print_default.blade.php](resources/views/sales/invoices/print_default.blade.php)
- [resources/views/sales/invoices/print_modern.blade.php](resources/views/sales/invoices/print_modern.blade.php)
- [resources/views/sales/invoices/show.blade.php](resources/views/sales/invoices/show.blade.php)
- [resources/views/settings/localisation/edit.blade.php](resources/views/settings/localisation/edit.blade.php)
- [resources/views/settings/modules/edit.blade.php](resources/views/settings/modules/edit.blade.php)
- [routes/api.php](routes/api.php)
- [routes/common.php](routes/common.php)
- [routes/guest.php](routes/guest.php)
- [routes/install.php](routes/install.php)
- [routes/portal.php](routes/portal.php)
- [routes/signed.php](routes/signed.php)
- [tests/Feature/Performance/N1QueryOptimizationTest.php](tests/Feature/Performance/N1QueryOptimizationTest.php)

</details>



This page covers the technical implementation of Akaunting's customer-facing portal, invoice preview and signed links architecture, the portal payment execution flows, the payment gateway abstraction layer (`PaymentController` and `Omnipay`), and client-side credit card management components.

---

## 1. Customer Portal Access and Routing

The customer portal allows clients to access their financial documents without needing an administrative account. Customers authenticate via contact-linked user accounts or access documents securely via signed cryptographic URLs (`URL::signedRoute`) and guest preview routes.

The core HTTP control logic for portal invoices is handled by `App\Http\Controllers\Portal\Invoices` [app/Http/Controllers/Portal/Invoices.php:16-244]():
- **`index()`**: Fetches a paginated/collected list of invoices belonging to the authenticated user's contact record (`user()->contact->id`), eager loading relationships like `contact`, `histories`, `items`, and `payments` [app/Http/Controllers/Portal/Invoices.php:30-37]().
- **`show()`**: Loads the specific invoice with full relations (`items.taxes.tax`, `totals`, `transactions`, etc.), resolves available payment methods via `Modules::getPaymentMethods()`, fires a `DocumentViewed` event, and switches transaction translation text depending on the request context [app/Http/Controllers/Portal/Invoices.php:46-77]().
- **`preview()` & `signed()`**: Validates signed or preview constraints, filters installed payment gateway routes dynamically, and generates secure signed URLs for guest interactions [app/Http/Controllers/Portal/Invoices.php:135-208]().

```mermaid
graph TD
    A[ClientRequest] -->|"/portal/invoices"| B[App\Http\Controllers\Portal\Invoices::index]
    A -->|"/signed/invoices/{id}"| C[App\Http\Controllers\Portal\Invoices::signed]
    A -->|"/preview/invoices/{id}"| D[App\Http\Controllers\Portal\Invoices::preview]
    
    B --> E[Document::invoice]
    C --> F[URL::signedRoute]
    D --> G[Modules::getPaymentMethods]
    
    E --> H[portal.invoices.index]
    F --> I[portal.invoices.signed]
    G --> J[portal.invoices.preview]

    classDef default stroke:#000,fill:#fff;
```
*Sources: [app/Http/Controllers/Portal/Invoices.php:30-77](), [app/Http/Controllers/Portal/Invoices.php:135-208]()*

---

## 2. Invoice Presentation and Template Rendering

Portal invoice templates use specialized Blade layouts located in `resources/views/portal/invoices/`. Depending on whether the client is logged into the portal, viewing a signed link, or previewing an uncommitted document, the UI adapts to display payment method tabs, historical transactions, and action buttons.

### Signed Links and Payment Method Tabs

In `resources/views/portal/invoices/signed.blade.php` and `resources/views/portal/invoices/show.blade.php`, payment methods retrieved from modules are dynamically rendered as interactive tabs using Alpine.js (`x-data="{ active: '...' }"`) and Swiper component wrappers if there are more than three payment methods [resources/views/portal/invoices/signed.blade.php:32-65](), [resources/views/portal/invoices/show.blade.php:23-56]().

```mermaid
graph TD
    A[PortalView: show.blade.php / signed.blade.php] -->|Check Payment Methods| B[Modules::getPaymentMethods]
    B --> C{Count > 3?}
    C -->|Yes| D[Swiper Slider Integration]
    C -->|No| E[Inline Flex Tabs]
    D --> F[Dynamic Component method_show_html]
    E --> F
    F --> G[CreditCard or Gateway Redirect Form]

    classDef default stroke:#000,fill:#fff;
```
*Sources: [resources/views/portal/invoices/signed.blade.php:32-77](), [resources/views/portal/invoices/show.blade.php:23-68]()*

---

## 3. Payment Gateway Abstraction (`PaymentController`, `Omnipay`)

Payment processing in Akaunting is abstracted through a common gateway layer built around `App\Abstracts\Http\PaymentController` and the `App\Traits\Omnipay` trait. This architecture allows third-party payment modules (such as PayPal, Stripe, Authorize.Net) to hook into the core document payment lifecycle uniformly.

```mermaid
classDiagram
    class PaymentController {
        <<abstract>>
        +__construct()
        +show()
        +pay()
        +redirect()
        +cancel()
    }

    class Omnipay {
        +getGateway()
        +purchase()
        +completePurchase()
    }

    class PortalPayments {
        +index()
        +show()
    }

    class ModulePaymentGateway {
        +show()
        +pay()
    }

    PaymentController <|-- ModulePaymentGateway
    PaymentController --> Omnipay
    PortalPayments --> PaymentController

    classDef default stroke:#000,fill:#fff;
```
*Sources: [app/Http/Controllers/Portal/Invoices.php:62-77](), [app/Http/Controllers/Portal/Payments.php:1-50]() (cluster)*

---

## 4. Credit Card Component Integration

Client-side credit card entry and selection are driven by Vue.js components located in `resources/assets/js/components/CreditCard/CardForm.vue` and `Card.vue`. 

`CardForm.vue` manages two primary modes:
1. **Saved Cards**: Lists previously registered customer payment tokens (`cards`), enabling one-click charges via `onRegisterCard(id)` and `onSelectedCard(key)` [resources/assets/js/components/CreditCard/CardForm.vue:3-53]().
2. **New Card Entry**: Renders a dynamic credit card preview (`Card.vue`) combined with reactive input fields for cardholder name, card number with masking, expiration month/year select dropdowns, and CVV validation [resources/assets/js/components/CreditCard/CardForm.vue:55-139]().

```mermaid
sequenceDiagram
    participant User
    participant CardForm as CardForm.vue
    participant CardPreview as Card.vue
    participant Gateway as PaymentGateway

    User->>CardForm: Select "New Card" or Saved Token
    alt New Card
        CardForm->>CardPreview: bind formData (cardName, cardNumber, expiry)
        User->>CardForm: Input Credit Card details
        CardForm->>CardForm: Validate fields (validations.card_number)
        User->>CardForm: Click Submit
    else Saved Card
        User->>CardForm: Click onRegisterCard(id)
    end
    CardForm->>Gateway: POST transaction payload / token
    Gateway-->>CardForm: Return Payment Status / Redirect
```
*Sources: [resources/assets/js/components/CreditCard/CardForm.vue:1-139]()*.

---

# Page: User Interface Framework

# User Interface Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Http/Livewire/Tab/Pin.php](app/Http/Livewire/Tab/Pin.php)
- [presets.js](presets.js)
- [public/akaunting-js/generalAction.js](public/akaunting-js/generalAction.js)
- [public/css/app.css](public/css/app.css)
- [resources/assets/js/components/NotificationPlugin/Notification.vue](resources/assets/js/components/NotificationPlugin/Notification.vue)
- [resources/assets/js/components/NotificationPlugin/Notifications.vue](resources/assets/js/components/NotificationPlugin/Notifications.vue)
- [resources/assets/js/components/NotificationPlugin/index.js](resources/assets/js/components/NotificationPlugin/index.js)
- [resources/assets/js/mixins/global.js](resources/assets/js/mixins/global.js)
- [resources/assets/js/mixins/wizardAction.js](resources/assets/js/mixins/wizardAction.js)
- [resources/assets/js/views/auth/common.js](resources/assets/js/views/auth/common.js)
- [resources/assets/js/views/common/contacts.js](resources/assets/js/views/common/contacts.js)
- [resources/assets/sass/app.css](resources/assets/sass/app.css)
- [resources/views/components/contacts/show/content.blade.php](resources/views/components/contacts/show/content.blade.php)
- [resources/views/components/documents/index/content.blade.php](resources/views/components/documents/index/content.blade.php)
- [resources/views/components/form/index.blade.php](resources/views/components/form/index.blade.php)
- [resources/views/components/index/category.blade.php](resources/views/components/index/category.blade.php)
- [resources/views/components/table/td.blade.php](resources/views/components/table/td.blade.php)
- [resources/views/components/table/th.blade.php](resources/views/components/table/th.blade.php)
- [resources/views/components/tabs/index.blade.php](resources/views/components/tabs/index.blade.php)
- [resources/views/components/tabs/nav-link.blade.php](resources/views/components/tabs/nav-link.blade.php)
- [resources/views/components/tabs/nav-pin.blade.php](resources/views/components/tabs/nav-pin.blade.php)
- [resources/views/components/tabs/nav.blade.php](resources/views/components/tabs/nav.blade.php)
- [resources/views/livewire/tab/pin.blade.php](resources/views/livewire/tab/pin.blade.php)
- [resources/views/widgets/account_balance.blade.php](resources/views/widgets/account_balance.blade.php)
- [resources/views/widgets/cash_flow.blade.php](resources/views/widgets/cash_flow.blade.php)
- [safelist.txt](safelist.txt)

</details>



The Akaunting User Interface Framework combines Vue.js components, Tailwind CSS styling, Blade templates, Alpine.js, and Livewire to create a hybrid, responsive frontend architecture. This page provides a high-level overview of the UI architecture, design system, form components, interactive elements, and layout hierarchies.

For deep technical details, see the child pages:
- [Vue Application Architecture](#3.1)
- [Styling and Design System](#3.2)
- [Form Components](#3.3)
- [Interactive UI Elements](#3.4)
- [Layouts, Menus, and Livewire Components](#3.5)

```mermaid
graph TD
    subgraph "UI Framework Overview"
        BladeTemplates["Blade Templates & Components"]
        VueApp["Vue.js Applications & Global Mixins"]
        AlpineLivewire["Alpine.js & Livewire Components"]
        TailwindCSS["Tailwind CSS & presets.js"]
    end

    BladeTemplates -->|"renders"| TailwindCSS
    VueApp -->|"global registration"| Resources["resources/assets/js/mixins/global.js"]
    AlpineLivewire -->|"state management"| DOM["DOM Interactions"]

    subgraph "Child Architectural Modules"
        VueArch["3.1 Vue Application Architecture"]
        StylingSys["3.2 Styling and Design System"]
        FormComps["3.3 Form Components"]
        InteractiveEls["3.4 Interactive UI Elements"]
        LayoutsMenus["3.5 Layouts, Menus, & Livewire"]
    end

    Resources -.-> VueArch
    TailwindCSS -.-> StylingSys
    Resources -.-> FormComps
    DOM -.-> InteractiveEls
    BladeTemplates -.-> LayoutsMenus
```

Sources: [resources/assets/js/mixins/global.js:59-93](), [presets.js:1-18](), [resources/assets/sass/app.css:1-7]()

---

## 3.1 Vue Application Architecture

Akaunting structures its frontend around Vue.js (version 2.7), utilizing a global mixin pattern (`global.js`) to register core UI components globally across all views [resources/assets/js/mixins/global.js:1-93](). Element UI libraries are integrated alongside custom plugins like forms, bulk actions, and error trackers (Bugsnag/Sentry) [resources/assets/js/mixins/global.js:34-55](). View-specific entry points (such as `contacts.js`, `items.js`, and `documents.js`) manage dedicated domain pages.

For comprehensive details on mixins, component registration, and view scripts, see [Vue Application Architecture](#3.1).

```mermaid
graph TD
    subgraph "Code Entity Space"
        GlobalJS["resources/assets/js/mixins/global.js"]
        ElementUI["Element UI components (Select, Button, Tooltip)"]
        ExceptionTrackers["Bugsnag / Sentry trackers"]
        ViewScripts["View Entrypoints (contacts.js, documents.js)"]
    end

    GlobalJS -->|"registers"| ElementUI
    GlobalJS -->|"boots"| ExceptionTrackers
    ViewScripts -->|"extends"| GlobalJS
```

Sources: [resources/assets/js/mixins/global.js:1-93]()

---

## 3.2 Styling and Design System

The application relies on Tailwind CSS configured via `presets.js`, which establishes the custom color palette (including `purple`, `green`, `red`, `orange`, `blue`, and `black`), Quicksand font families, and safelist rules [presets.js:1-74](). Styles are compiled through `app.css`, which incorporates third-party custom CSS and Tailwind layers [resources/assets/sass/app.css:1-63](). Support for RTL/LTR layouts and print stylesheets (`print.css`) ensures documents render consistently across locales.

For further information on Tailwind configuration, color palettes, and compilation, see [Styling and Design System](#3.2).

```mermaid
graph TD
    subgraph "Styling Code Entities"
        PresetsJS["presets.js"]
        AppCSS["resources/assets/sass/app.css"]
        TailwindBase["Tailwind CSS Base/Components/Utilities"]
    end

    PresetsJS -->|"defines themes & safelists"| AppCSS
    AppCSS -->|"imports"| TailwindBase
```

Sources: [presets.js:1-74](), [resources/assets/sass/app.css:1-63]()

---

## 3.3 Form Components

A suite of reusable form components provides unified data entry interfaces integrated with Blade `x-form.group.*` components. These include specialized inputs such as `AkauntingSelect`, `AkauntingSelectRemote`, `AkauntingDate`, `AkauntingMoney`, rich text editors (`AkauntingHtmlEditor`), and dropzone file uploaders (`AkauntingDropzoneFileUpload`) [resources/assets/js/mixins/global.js:5-20](). Many support an 'Add New' modal workflow directly from dropdown selectors.

For property definitions, events, slots, and validation bindings, see [Form Components](#3.3).

```mermaid
graph TD
    subgraph "Form Component Entities"
        GlobalMixin["resources/assets/js/mixins/global.js"]
        SelectComp["AkauntingSelect.vue"]
        RemoteComp["AkauntingSelectRemote.vue"]
        MoneyComp["AkauntingMoney.vue"]
        DateComp["AkauntingDate.vue"]
    end

    GlobalMixin --> SelectComp
    GlobalMixin --> RemoteComp
    GlobalMixin --> MoneyComp
    GlobalMixin --> DateComp
```

Sources: [resources/assets/js/mixins/global.js:5-93]()

---

## 3.4 Interactive UI Elements

Client-side DOM behaviors are coordinated through `generalAction.js`, handling table row navigation, tooltips, dropdown positioning via Popper.js, accordions, and marquee text truncation (`[data-truncate-marquee]`) [public/akaunting-js/generalAction.js:1-189](). Modals (`AkauntingModal`, `AkauntingModalAddNew`) and index table layouts manage data interaction states.

For implementation specifics on client interactions, tables, and modal triggers, see [Interactive UI Elements](#3.4).

```mermaid
graph TD
    subgraph "Interactive Code Entities"
        GeneralAction["public/akaunting-js/generalAction.js"]
        TableComponents["resources/views/components/table/td.blade.php"]
        ModalComp["AkauntingModalAddNew.vue"]
    end

    GeneralAction -->|"manages row clicks & tooltips"| TableComponents
    ModalComp -->|"handles forms & popups"| GeneralAction
```

Sources: [public/akaunting-js/generalAction.js:1-189](), [resources/views/components/table/td.blade.php:1-44]()

---

## 3.5 Layouts, Menus, and Livewire Components

Akaunting organizes page structure into distinct layout hierarchies including `admin`, `portal`, `modules`, `wizard`, `print`, and `signed`. Navigation menus are constructed via middleware and presenters, while Livewire components power real-time UI features like notifications, favourites, pin tabs (`app/Http/Livewire/Tab/Pin.php`), and global search [resources/views/components/tabs/index.blade.php:1-26]().

For layout templates, menu builders, and Livewire component structures, see [Layouts, Menus, and Livewire Components](#3.5).

```mermaid
graph TD
    subgraph "Layout and Livewire Entities"
        TabsIndex["resources/views/components/tabs/index.blade.php"]
        PinLivewire["app/Http/Livewire/Tab/Pin.php"]
        PinView["resources/views/livewire/tab/pin.blade.php"]
    end

    TabsIndex -->|"hosts dynamic tabs"| PinView
    PinLivewire -->|"powers backend state"| PinView
```

Sources: [resources/views/components/tabs/index.blade.php:1-26](), [app/Http/Livewire/Tab/Pin.php:1-1]()

---

# Page: Vue Application Architecture

# Vue Application Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Http/Controllers/Common/BulkActions.php](app/Http/Controllers/Common/BulkActions.php)
- [app/Http/Livewire/Tab/Pin.php](app/Http/Livewire/Tab/Pin.php)
- [app/View/Components/Show/Right.php](app/View/Components/Show/Right.php)
- [resources/assets/js/components/NotificationPlugin/Notification.vue](resources/assets/js/components/NotificationPlugin/Notification.vue)
- [resources/assets/js/components/NotificationPlugin/Notifications.vue](resources/assets/js/components/NotificationPlugin/Notifications.vue)
- [resources/assets/js/components/NotificationPlugin/index.js](resources/assets/js/components/NotificationPlugin/index.js)
- [resources/assets/js/mixins/global.js](resources/assets/js/mixins/global.js)
- [resources/assets/js/mixins/wizardAction.js](resources/assets/js/mixins/wizardAction.js)
- [resources/assets/js/plugins/bulk-action.js](resources/assets/js/plugins/bulk-action.js)
- [resources/assets/js/plugins/error.js](resources/assets/js/plugins/error.js)
- [resources/assets/js/plugins/form.js](resources/assets/js/plugins/form.js)
- [resources/assets/js/views/auth/common.js](resources/assets/js/views/auth/common.js)
- [resources/assets/js/views/auth/users.js](resources/assets/js/views/auth/users.js)
- [resources/assets/js/views/banking/transfers.js](resources/assets/js/views/banking/transfers.js)
- [resources/assets/js/views/common/companies.js](resources/assets/js/views/common/companies.js)
- [resources/assets/js/views/common/contacts.js](resources/assets/js/views/common/contacts.js)
- [resources/assets/js/views/common/items.js](resources/assets/js/views/common/items.js)
- [resources/assets/js/views/common/reports.js](resources/assets/js/views/common/reports.js)
- [resources/assets/js/views/modules/apps.js](resources/assets/js/views/modules/apps.js)
- [resources/views/components/contacts/show/content.blade.php](resources/views/components/contacts/show/content.blade.php)
- [resources/views/components/documents/index/content.blade.php](resources/views/components/documents/index/content.blade.php)
- [resources/views/components/dropdown/index.blade.php](resources/views/components/dropdown/index.blade.php)
- [resources/views/components/layouts/install/content.blade.php](resources/views/components/layouts/install/content.blade.php)
- [resources/views/components/layouts/modules/bar.blade.php](resources/views/components/layouts/modules/bar.blade.php)
- [resources/views/components/modules/banners.blade.php](resources/views/components/modules/banners.blade.php)
- [resources/views/components/pagination.blade.php](resources/views/components/pagination.blade.php)
- [resources/views/components/show/content/left.blade.php](resources/views/components/show/content/left.blade.php)
- [resources/views/components/show/content/right.blade.php](resources/views/components/show/content/right.blade.php)
- [resources/views/components/tabs/index.blade.php](resources/views/components/tabs/index.blade.php)
- [resources/views/components/tabs/nav-link.blade.php](resources/views/components/tabs/nav-link.blade.php)
- [resources/views/components/tabs/nav-pin.blade.php](resources/views/components/tabs/nav-pin.blade.php)
- [resources/views/components/tabs/nav.blade.php](resources/views/components/tabs/nav.blade.php)
- [resources/views/livewire/common/search.blade.php](resources/views/livewire/common/search.blade.php)
- [resources/views/livewire/tab/pin.blade.php](resources/views/livewire/tab/pin.blade.php)

</details>



This page details the Vue.js frontend architecture of Akaunting, focusing on the global mixin pattern, centralized plugin ecosystem (Form, BulkAction, Notification), Element UI integration, component registration, and page-specific application instances (`contacts.js`, `items.js`, etc.).

## Overview and Architecture Hierarchy

Akaunting employs a hybrid frontend architecture where server-rendered Blade templates host page-level Vue 2.7.14 instances. Rather than using a single Single Page Application (SPA) entry point, individual pages bootstrap lightweight Vue instances that extend a shared global mixin.

```mermaid
graph TB
    subgraph "Base Library & UI Space"
        Vue["Vue 2.7.14<br/>resources/assets/js/mixins/global.js"]
        ElementUI["Element UI<br/>resources/assets/js/mixins/global.js"]
        ThirdParty["Third-Party Libs<br/>Swiper, GLightbox, NProgress"]
    end

    subgraph "Core Mixin & Plugin Code Space"
        GlobalMixin["GlobalMixin<br/>resources/assets/js/mixins/global.js"]
        FormPlugin["Form<br/>resources/assets/js/plugins/form.js"]
        BulkActionPlugin["BulkAction<br/>resources/assets/js/plugins/bulk-action.js"]
        NotificationPlugin["NotificationPlugin<br/>resources/assets/js/components/NotificationPlugin/index.js"]
    end

    subgraph "Page-Specific Application Space"
        ContactsApp["contacts.js<br/>resources/assets/js/views/common/contacts.js"]
        ItemsApp["items.js<br/>resources/assets/js/views/common/items.js"]
        AppsApp["apps.js<br/>resources/assets/js/views/modules/apps.js"]
    end

    Vue --> GlobalMixin
    ElementUI --> GlobalMixin
    ThirdParty --> GlobalMixin

    GlobalMixin --> FormPlugin
    GlobalMixin --> BulkActionPlugin
    GlobalMixin --> NotificationPlugin

    GlobalMixin --> ContactsApp
    GlobalMixin --> ItemsApp
    GlobalMixin --> AppsApp
```

Sources: [resources/assets/js/mixins/global.js:1-93](), [resources/assets/js/views/common/contacts.js:1-35](), [resources/assets/js/views/common/items.js:1-26]()

---

## Global Mixin Pattern and Component Registration

The global mixin (`resources/assets/js/mixins/global.js`) establishes the runtime environment for all Akaunting page views. It defines global data properties (`currency`, `connect`, `cardData`), lifecycle hooks (`mounted`), and registers over thirty custom UI components alongside selected Element UI primitives.

### Component Registration Architecture

```mermaid
graph LR
    subgraph "Code Entity Space: global.js"
        GlobalMixin["export default components<br/>resources/assets/js/mixins/global.js"]
    end

    subgraph "Custom Component Domain"
        Dropzone["AkauntingDropzoneFileUpload"]
        Select["AkauntingSelect"]
        Modal["AkauntingModal"]
        Money["AkauntingMoney"]
    end

    subgraph "Element UI Domain"
        ElSelect["Select / Option"]
        ElSteps["Steps / Step"]
        ElButton["Button / Link"]
        ElTooltip["Tooltip / ColorPicker"]
    end

    GlobalMixin --> Dropzone
    GlobalMixin --> Select
    GlobalMixin --> Modal
    GlobalMixin --> Money

    GlobalMixin --> ElSelect
    GlobalMixin --> ElSteps
    GlobalMixin --> ElButton
    GlobalMixin --> ElTooltip
```

Sources: [resources/assets/js/mixins/global.js:5-93]()

Any page-level Vue instance that includes `Global` inherits component definitions such as `AkauntingSelect` [resources/assets/js/mixins/global.js:16](), `AkauntingDate` [resources/assets/js/mixins/global.js:18](), `AkauntingMoney` [resources/assets/js/mixins/global.js:13](), and `AkauntingModal` [resources/assets/js/mixins/global.js:12](), making them globally available across Blade views without local imports.

Sources: [resources/assets/js/mixins/global.js:59-93]()

---

## Element UI Integration

Element UI is integrated into the Vue application for advanced form controls and layout components. Specific components such as `Select`, `Option`, `Steps`, `Step`, `Button`, `Link`, `Tooltip`, and `ColorPicker` are imported and registered within the global mixin or specific view entry points [resources/assets/js/mixins/global.js:34-93](). 

For module management and specialized workflows (e.g., `apps.js`), plugins like `Progress` from Element UI are registered explicitly via `Vue.use(DashboardPlugin, Progress)` [resources/assets/js/views/modules/apps.js:14-18]().

Sources: [resources/assets/js/mixins/global.js:34-93](), [resources/assets/js/views/modules/apps.js:14-18]()

---

## Form, BulkAction, and Notification Plugins

Akaunting implements custom utility plugins to manage form states, list bulk operations, and notification toasts.

### Form Plugin (`plugins/form.js`)
The `Form` class inspects a target HTML form element by ID, parses its inputs, handles data binding, tracks validation errors via `Errors` (`resources/assets/js/plugins/error.js`), and manages submission lifecycle states [resources/assets/js/plugins/form.js:3-140]().

```mermaid
sequenceDiagram
    participant User
    participant View as "Vue Instance (contacts.js / items.js)"
    participant FormClass as "Form Plugin (form.js)"
    participant Axios as "axios"
    participant Backend as "Laravel Controller"

    User->>View: Interacts with form inputs
    View->>FormClass: form.submit() / asyncSubmit()
    FormClass->>Axios: POST/PUT request with form payload
    Axios->>Backend: HTTP dispatch
    Backend-->>Axios: Response (200 OK or 422 Unprocessable)
    alt Validation Error (422)
        Axios-->>FormClass: Error payload
        FormClass->>View: form.errors.set(...)
    else Success
        Axios-->>FormClass: Success response
        FormClass->>View: Redirect or confirmation
    end
```

Sources: [resources/assets/js/plugins/form.js:3-150](), [resources/assets/js/views/common/contacts.js:32-32]()

### BulkAction Plugin (`plugins/bulk-action.js`)
The `BulkAction` class coordinates row selections on index tables (`contacts`, `items`, `documents`), managing selected primary keys, select-all toggles, and modal confirmation states [resources/assets/js/plugins/bulk-action.js:5-217](). When an action (such as `delete` or `export`) is executed, it posts the selected IDs to `App\Http\Controllers\Common\BulkActions::action()` [app/Http/Controllers/Common/BulkActions.php:21-167]().

Sources: [resources/assets/js/plugins/bulk-action.js:5-217](), [app/Http/Controllers/Common/BulkActions.php:21-167]()

### Notification System (`NotificationPlugin`)
The Notification plugin provides toast message feedback [resources/assets/js/components/NotificationPlugin/index.js:1-81](). It exposes `Vue.prototype.$notify` to trigger notifications with configurable vertical alignment (`top`, `bottom`), horizontal alignment (`left`, `center`, `right`), timeouts, and types (`info`, `success`, `danger`, `warning`) [resources/assets/js/components/NotificationPlugin/Notification.vue:88-126](). Furthermore, `checkNotify()` in the global mixin automatically reads Laravel flash notifications on page mount and queues them into the notification state [resources/assets/js/mixins/global.js:265-287]().

Sources: [resources/assets/js/components/NotificationPlugin/index.js:1-81](), [resources/assets/js/components/NotificationPlugin/Notification.vue:1-259](), [resources/assets/js/mixins/global.js:265-287]()

---

## View-Specific Vue Instances

Different functional domains instantiate dedicated Vue entry points that extend `Global`. 

### Contacts Application (`contacts.js`)
Mounted to `#main-body`, `contacts.js` manages contact forms, client portal login validation via autocomplete AJAX calls (`onCanLogin`), and dynamic contact persons arrays (`onAddPerson`, `onDeletePerson`) [resources/assets/js/views/common/contacts.js:23-166]().

```mermaid
graph TB
    subgraph "Code Entity Space: contacts.js"
        ContactVue["new Vue instance<br/>resources/assets/js/views/common/contacts.js"]
        ContactForm["Form('contact')<br/>resources/assets/js/plugins/form.js"]
        ContactBulk["BulkAction('contacts')<br/>resources/assets/js/plugins/bulk-action.js"]
    end

    subgraph "Methods Domain"
        CanLogin["onCanLogin(event)<br/>resources/assets/js/views/common/contacts.js:66"]
        AddPerson["onAddPerson()<br/>resources/assets/js/views/common/contacts.js:139"]
        DeletePerson["onDeletePerson(index)<br/>resources/assets/js/views/common/contacts.js:154"]
    end

    ContactVue --> ContactForm
    ContactVue --> ContactBulk
    ContactVue --> CanLogin
    ContactVue --> AddPerson
    ContactVue --> DeletePerson
```

Sources: [resources/assets/js/views/common/contacts.js:23-166]()

### Items Application (`items.js`)
The items view (`resources/assets/js/views/common/items.js`) mounts to `#app`, instantiating a `Form('item')` and `BulkAction('items')`. It watches `form.sale_price` and `form.purchase_price` to sanitize decimal inputs against malformed character sequences (e.g. multiple decimal separators) and manages purchase/sale information toggles [resources/assets/js/views/common/items.js:21-134]().

Sources: [resources/assets/js/views/common/items.js:1-134]()

Sources: [resources/assets/js/mixins/global.js:1-93](), [resources/assets/js/plugins/form.js:1-150](), [resources/assets/js/plugins/bulk-action.js:1-100](), [resources/assets/js/components/NotificationPlugin/Notification.vue:1-150](), [resources/assets/js/views/common/contacts.js:1-166](), [resources/assets/js/views/common/items.js:1-134]()

---

# Page: Styling and Design System

# Styling and Design System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [presets.js](presets.js)
- [public/akaunting-js/generalAction.js](public/akaunting-js/generalAction.js)
- [public/css/app.css](public/css/app.css)
- [public/css/element.css](public/css/element.css)
- [public/css/print.css](public/css/print.css)
- [resources/assets/sass/app.css](resources/assets/sass/app.css)
- [resources/views/banking/transfers/print_default.blade.php](resources/views/banking/transfers/print_default.blade.php)
- [resources/views/components/documents/show/template.blade.php](resources/views/components/documents/show/template.blade.php)
- [resources/views/components/documents/template/classic.blade.php](resources/views/components/documents/template/classic.blade.php)
- [resources/views/components/documents/template/default.blade.php](resources/views/components/documents/template/default.blade.php)
- [resources/views/components/documents/template/line-item.blade.php](resources/views/components/documents/template/line-item.blade.php)
- [resources/views/components/documents/template/modern.blade.php](resources/views/components/documents/template/modern.blade.php)
- [resources/views/components/form/index.blade.php](resources/views/components/form/index.blade.php)
- [resources/views/components/index/category.blade.php](resources/views/components/index/category.blade.php)
- [resources/views/components/table/td.blade.php](resources/views/components/table/td.blade.php)
- [resources/views/components/table/th.blade.php](resources/views/components/table/th.blade.php)
- [resources/views/components/transactions/show/template.blade.php](resources/views/components/transactions/show/template.blade.php)
- [resources/views/components/transactions/template/default.blade.php](resources/views/components/transactions/template/default.blade.php)
- [resources/views/components/transfers/show/content.blade.php](resources/views/components/transfers/show/content.blade.php)
- [resources/views/components/transfers/template/default.blade.php](resources/views/components/transfers/template/default.blade.php)
- [resources/views/components/transfers/template/second.blade.php](resources/views/components/transfers/template/second.blade.php)
- [resources/views/components/transfers/template/third.blade.php](resources/views/components/transfers/template/third.blade.php)
- [resources/views/purchases/vendors/show.blade.php](resources/views/purchases/vendors/show.blade.php)
- [resources/views/sales/customers/show.blade.php](resources/views/sales/customers/show.blade.php)
- [resources/views/widgets/account_balance.blade.php](resources/views/widgets/account_balance.blade.php)
- [resources/views/widgets/cash_flow.blade.php](resources/views/widgets/cash_flow.blade.php)
- [safelist.txt](safelist.txt)

</details>



This page documents Akaunting's styling infrastructure: the Tailwind CSS configuration (`presets.js`), custom theme extensions (colors, animations, spacing), CSS compilation workflow (`app.css`), Element UI theming, print stylesheets (`print.css`) for document templates, and RTL/LTR support.

For Vue components that consume these styles, see page 3.1. For form component styling patterns, see page 3.3. For document template rendering logic, see page 2.3.

---

## Overview

The styling system consists of:

| Component | Source File | Compiled Output | Purpose |
|-----------|-------------|-----------------|---------|
| Tailwind Config | `presets.js` | `public/css/app.css` | Design tokens, custom utilities |
| Main Stylesheet | `resources/assets/sass/app.css` | `public/css/app.css` | Application styles, third-party overrides |
| Print Styles | `public/css/print.css` | `public/css/print.css` | PDF/printable document templates |
| Element UI | N/A | `public/css/element.css` | Element UI component library |
| Quill Editor | `public/css/third_party/vue-html-editor_custom.css` | Included in `app.css` | Rich text editor styling |
| Dropzone | `public/css/third_party/dropzone_custom.css` | Included in `app.css` | File upload widget styling |

Compilation happens via Laravel Mix, processing Tailwind directives and PostCSS transforms.

Sources: [presets.js:1-527](), [resources/assets/sass/app.css:1-7](), [public/css/print.css:1-10]()

---

## Tailwind Configuration and Design Tokens

### Tailwind Configuration Architecture

**Diagram: Tailwind Configuration Flow**

```mermaid
graph TB
    subgraph "Source Files"
        presetsJS["presets.js"]
        safelistTxt["safelist.txt"]
        appSass["resources/assets/sass/app.css"]
    end
    
    subgraph "Design Token Extensions"
        colors["colors_object"]
        fontSize["fontSize_object"]
        fontFamily["fontFamily_sans"]
        animation["animation_object"]
    end
    
    subgraph "Compiled Output"
        appCSS["public/css/app.css"]
        printCSS["public/css/print.css"]
    end
    
    presetsJS -->|"theme.extend"| colors
    presetsJS -->|"theme.extend"| fontSize
    presetsJS -->|"theme.extend"| fontFamily
    presetsJS -->|"theme.extend"| animation
    
    safelistTxt -->|"safelist_patterns"| appCSS
    
    appSass -->|"tailwind_base"| appCSS
    appSass -->|"tailwind_components"| appCSS
    appSass -->|"tailwind_utilities"| appCSS
    
    presetsJS --> printCSS
```

Sources: [presets.js:1-527](), [safelist.txt:1-111](), [resources/assets/sass/app.css:4-6]()

### Color Palette

The `theme.extend.colors` object in `presets.js` defines the color system [presets.js:86-282]():

**Primary Colors:**

| Color Key | DEFAULT | 500 Shade | Usage Context |
|-----------|---------|-----------|---------------|
| `green` | `#6ea152` | `#6ea152` | Primary buttons, success states, "Save" actions |
| `purple` | `#55588b` | `#55588b` | Secondary actions, menu highlights, brand color |
| `red` | `#cc0000` | `#cc0000` | Error states, delete buttons, validation failures |
| `orange` | `#f59e0b` | `#f59e0b` | Warning states, "sent" document status |
| `blue` | `#006ea6` | `#006ea6` | Info states, links, "partial" payment status |
| `black` | `#424242` | `#424242` | Body text, table borders |

Each primary color includes a 50-900 shade scale (e.g., `green-50` through `green-900`) for consistent tonal variations [presets.js:87-251]().

Sources: [presets.js:86-282]()

### Typography Configuration

Font family customization [presets.js:1-9]():

```javascript
fontFamily['sans'] = [
  'Quicksand',
  'system-ui'
];
```

Custom font sizes [presets.js:76-84]():

| Class | Size | Line Height |
|-------|------|-------------|
| `text-2xl` | 1.375rem (22px) | 1.5rem |
| `text-3xl` | 1.5rem (24px) | 1.75rem |
| `text-4xl` | 1.75rem (28px) | 2rem |
| `text-5xl` | 2.25rem (36px) | 2.5rem |
| `text-6xl` | 2.5rem (40px) | 2.75rem |

Sources: [presets.js:3-9,76-84]()

### Custom Animations

The `theme.extend.animation` and `theme.extend.keyframes` objects define custom animations [presets.js:311-397]():

**Diagram: Animation System**

```mermaid
graph TB
    subgraph "Animation Definitions"
        marqueeKF["marquee_keyframe"]
        submitKF["submit_keyframe"]
        vibrateKF["vibrate_keyframe"]
        pulsateKF["pulsate_keyframe"]
    end
    
    subgraph "Utility Classes"
        animateMarquee["animate-marquee"]
        animateSubmit["animate-submit"]
        animateVibrate["animate-vibrate"]
        animatePulsate["animate-pulsate"]
    end
    
    subgraph "Usage Context"
        tableTD["table_cells"]
        buttonLoading["button_loading"]
        toastNotif["flash_messages"]
    end
    
    marqueeKF --> animateMarquee
    submitKF --> animateSubmit
    vibrateKF --> animateVibrate
    pulsateKF --> animatePulsate
    
    animateMarquee --> tableTD
    animateSubmit --> buttonLoading
    animateVibrate --> toastNotif
```

Sources: [presets.js:311-397](), [public/akaunting-js/generalAction.js:372-444]()

### Safelist Patterns

Dynamic class generation patterns are declared in `safelist.txt` [safelist.txt:1-111]() to ensure that dynamically constructed status color classes, responsive sizing, and RTL/LTR variants are retained during compilation.

Sources: [safelist.txt:1-111](), [presets.js:20-68]()

---

## CSS Architecture

### CSS Layer Structure

**Diagram: CSS Compilation Pipeline**

```mermaid
graph TB
    subgraph "Source Files"
        appSass["resources/assets/sass/app.css"]
        quillCSS["vue-html-editor_custom.css"]
        dropzoneCSS["dropzone_custom.css"]
    end
    
    subgraph "Tailwind Directives"
        tailwindBase["tailwind_base"]
        tailwindComponents["tailwind_components"]
        tailwindUtilities["tailwind_utilities"]
    end
    
    subgraph "Custom Layers"
        layerContainer["layer_container"]
        layerUtilities["layer_utilities"]
        layerBase["layer_base"]
    end
    
    subgraph "Compiled Output"
        appCompiled["public/css/app.css"]
    end
    
    appSass --> tailwindBase
    appSass --> tailwindComponents
    appSass --> tailwindUtilities
    appSass --> layerContainer
    appSass --> layerUtilities
    appSass --> layerBase
    
    quillCSS --> appCompiled
    dropzoneCSS --> appCompiled
    
    tailwindBase --> appCompiled
    tailwindComponents --> appCompiled
    tailwindUtilities --> appCompiled
    layerContainer --> appCompiled
    layerUtilities --> appCompiled
    layerBase --> appCompiled
```

Sources: [resources/assets/sass/app.css:1-757](), [public/css/print.css:1-862]()

### Base Layer Customization

Form input styling [resources/assets/sass/app.css:65-87]():

```css
@layer base {
    .has-error input, .has-error select, .has-error textarea {
        border: 1px solid #cc0000 !important;
    }
    
    .input-money {
        @apply w-full text-sm px-3 py-2.5 mt-1 rounded-lg border border-light-gray text-black placeholder-light-gray bg-white disabled:bg-gray-200 focus:outline-none focus:ring-transparent focus:border-purple;
    }
}
```

Element UI integration overrides [resources/assets/sass/app.css:280-542]() adapt select components and pickers to match the Akaunting design tokens.

Sources: [resources/assets/sass/app.css:65-542]()

---

## Print Stylesheet System

### Template Architecture

```mermaid
graph TB
    subgraph "Print CSS"
        General["general_styles"]
        Default["default_template"]
        Classic["classic_template"]
        Modern["modern_template"]
    end
    
    subgraph "Blade Templates"
        DefaultBlade["default.blade.php"]
        ClassicBlade["classic.blade.php"]
        ModernBlade["modern.blade.php"]
    end
    
    Default --> DefaultBlade
    Classic --> ClassicBlade
    Modern --> ModernBlade
```

Sources: [public/css/print.css:1-862](), [resources/views/components/documents/template/default.blade.php:1-392]()

### Column Layout and Table Styles

Print layouts use a percentage-based column system (`.col-100`, `.col-60`, `.col-40`, `.col-58`, `.col-42`) defined in `public/css/print.css` [public/css/print.css:382-420](). Line items tables use `.lines` with bottom borders and automatic layout fitting [public/css/print.css:421-468]().

Sources: [public/css/print.css:382-468](), [resources/views/components/documents/template/default.blade.php:87-220]()

### RTL Support

Directional classes automatically adapt based on the `html[dir]` attribute [public/css/print.css:32-349]() to support right-to-left languages properly in exported PDFs and print views.

Sources: [public/css/print.css:32-349](), [resources/views/components/documents/template/default.blade.php:230-237]()

---

## Element UI Theming

Element UI components (`<el-select>`, `<el-date-picker>`) are styled via CSS overrides in `resources/assets/sass/app.css` [resources/assets/sass/app.css:280-542]() to align with Tailwind border radii, focus rings, and input padding. The `.el-select__footer` class provides styling for inline "Add New" creation triggers [resources/assets/sass/app.css:354-379]().

Sources: [resources/assets/sass/app.css:280-542](), [public/css/element.css:1-32]()

---

## Summary

The Akaunting styling system integrates Tailwind CSS via `presets.js`, layered CSS rules in `resources/assets/sass/app.css`, specialized PDF print styles in `public/css/print.css`, third-party component overrides (Quill, Dropzone, Element UI), and built-in RTL/LTR layout management.

Sources: [presets.js:1-527](), [resources/assets/sass/app.css:1-757](), [public/css/print.css:1-862]()

---

# Page: Form Components

# Form Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Abstracts/View/Components/Form.php](app/Abstracts/View/Components/Form.php)
- [app/Events/Common/SearchStringApplied.php](app/Events/Common/SearchStringApplied.php)
- [app/Events/Common/SearchStringApplying.php](app/Events/Common/SearchStringApplying.php)
- [app/Http/Requests/Common/ReportShow.php](app/Http/Requests/Common/ReportShow.php)
- [app/Models/Common/Item.php](app/Models/Common/Item.php)
- [app/Models/Common/Media.php](app/Models/Common/Media.php)
- [app/Traits/Translations.php](app/Traits/Translations.php)
- [app/View/Components/Documents/Form/Contact.php](app/View/Components/Documents/Form/Contact.php)
- [app/View/Components/Documents/Form/ItemButton.php](app/View/Components/Documents/Form/ItemButton.php)
- [app/View/Components/Form/Group/Category.php](app/View/Components/Form/Group/Category.php)
- [app/View/Components/Form/Group/Contact.php](app/View/Components/Form/Group/Contact.php)
- [app/View/Components/Form/Group/Country.php](app/View/Components/Form/Group/Country.php)
- [app/View/Components/Form/Group/Currency.php](app/View/Components/Form/Group/Currency.php)
- [app/View/Components/Form/Group/File.php](app/View/Components/Form/Group/File.php)
- [app/View/Components/Form/Group/Tax.php](app/View/Components/Form/Group/Tax.php)
- [app/View/Components/Form/Input/Ffile.php](app/View/Components/Form/Input/Ffile.php)
- [app/View/Components/SearchString.php](app/View/Components/SearchString.php)
- [app/View/Presenters/Menu.php](app/View/Presenters/Menu.php)
- [database/factories/Reconciliation.php](database/factories/Reconciliation.php)
- [resources/assets/js/components/AkauntingColor.vue](resources/assets/js/components/AkauntingColor.vue)
- [resources/assets/js/components/AkauntingCompanyEdit.vue](resources/assets/js/components/AkauntingCompanyEdit.vue)
- [resources/assets/js/components/AkauntingConnectTransactions.vue](resources/assets/js/components/AkauntingConnectTransactions.vue)
- [resources/assets/js/components/AkauntingContactCard.vue](resources/assets/js/components/AkauntingContactCard.vue)
- [resources/assets/js/components/AkauntingCurrencyConversion.vue](resources/assets/js/components/AkauntingCurrencyConversion.vue)
- [resources/assets/js/components/AkauntingDate.vue](resources/assets/js/components/AkauntingDate.vue)
- [resources/assets/js/components/AkauntingDocumentButton.vue](resources/assets/js/components/AkauntingDocumentButton.vue)
- [resources/assets/js/components/AkauntingDropzoneFileUpload.vue](resources/assets/js/components/AkauntingDropzoneFileUpload.vue)
- [resources/assets/js/components/AkauntingEditItemColumns.vue](resources/assets/js/components/AkauntingEditItemColumns.vue)
- [resources/assets/js/components/AkauntingItemButton.vue](resources/assets/js/components/AkauntingItemButton.vue)
- [resources/assets/js/components/AkauntingModal.vue](resources/assets/js/components/AkauntingModal.vue)
- [resources/assets/js/components/AkauntingModalAddNew.vue](resources/assets/js/components/AkauntingModalAddNew.vue)
- [resources/assets/js/components/AkauntingRadioGroup.vue](resources/assets/js/components/AkauntingRadioGroup.vue)
- [resources/assets/js/components/AkauntingSearch.vue](resources/assets/js/components/AkauntingSearch.vue)
- [resources/assets/js/components/AkauntingSelect.vue](resources/assets/js/components/AkauntingSelect.vue)
- [resources/assets/js/components/AkauntingSelectRemote.vue](resources/assets/js/components/AkauntingSelectRemote.vue)
- [resources/assets/js/components/Inputs/BaseInput.vue](resources/assets/js/components/Inputs/BaseInput.vue)
- [resources/assets/js/components/Modal.vue](resources/assets/js/components/Modal.vue)
- [resources/assets/js/components/SearchString/FilterMain.vue](resources/assets/js/components/SearchString/FilterMain.vue)
- [resources/assets/js/components/SearchString/FilteredList.vue](resources/assets/js/components/SearchString/FilteredList.vue)
- [resources/assets/js/components/SearchString/Filters.vue](resources/assets/js/components/SearchString/Filters.vue)
- [resources/assets/js/components/SearchString/SearchString.vue](resources/assets/js/components/SearchString/SearchString.vue)
- [resources/assets/js/plugins/functions.js](resources/assets/js/plugins/functions.js)
- [resources/assets/js/views/install/Database.vue](resources/assets/js/views/install/Database.vue)
- [resources/assets/js/views/install/Language.vue](resources/assets/js/views/install/Language.vue)
- [resources/assets/js/views/install/Requirements.vue](resources/assets/js/views/install/Requirements.vue)
- [resources/assets/js/views/install/Settings.vue](resources/assets/js/views/install/Settings.vue)
- [resources/lang/en-GB/search_string.php](resources/lang/en-GB/search_string.php)
- [resources/views/components/documents/form/company.blade.php](resources/views/components/documents/form/company.blade.php)
- [resources/views/components/documents/form/contact.blade.php](resources/views/components/documents/form/contact.blade.php)
- [resources/views/components/documents/form/item-button.blade.php](resources/views/components/documents/form/item-button.blade.php)
- [resources/views/components/documents/form/metadata.blade.php](resources/views/components/documents/form/metadata.blade.php)
- [resources/views/components/email/footer.blade.php](resources/views/components/email/footer.blade.php)
- [resources/views/components/form/group/account.blade.php](resources/views/components/form/group/account.blade.php)
- [resources/views/components/form/group/category.blade.php](resources/views/components/form/group/category.blade.php)
- [resources/views/components/form/group/checkbox.blade.php](resources/views/components/form/group/checkbox.blade.php)
- [resources/views/components/form/group/contact.blade.php](resources/views/components/form/group/contact.blade.php)
- [resources/views/components/form/group/country.blade.php](resources/views/components/form/group/country.blade.php)
- [resources/views/components/form/group/currency.blade.php](resources/views/components/form/group/currency.blade.php)
- [resources/views/components/form/group/editor.blade.php](resources/views/components/form/group/editor.blade.php)
- [resources/views/components/form/group/email.blade.php](resources/views/components/form/group/email.blade.php)
- [resources/views/components/form/group/file.blade.php](resources/views/components/form/group/file.blade.php)
- [resources/views/components/form/group/number.blade.php](resources/views/components/form/group/number.blade.php)
- [resources/views/components/form/group/password.blade.php](resources/views/components/form/group/password.blade.php)
- [resources/views/components/form/group/radio.blade.php](resources/views/components/form/group/radio.blade.php)
- [resources/views/components/form/group/select.blade.php](resources/views/components/form/group/select.blade.php)
- [resources/views/components/form/group/tax.blade.php](resources/views/components/form/group/tax.blade.php)
- [resources/views/components/form/group/text.blade.php](resources/views/components/form/group/text.blade.php)
- [resources/views/components/form/group/textarea.blade.php](resources/views/components/form/group/textarea.blade.php)
- [resources/views/components/form/group/toggle.blade.php](resources/views/components/form/group/toggle.blade.php)
- [resources/views/components/form/input/email.blade.php](resources/views/components/form/input/email.blade.php)
- [resources/views/components/form/input/hidden.blade.php](resources/views/components/form/input/hidden.blade.php)
- [resources/views/components/form/input/input.blade.php](resources/views/components/form/input/input.blade.php)
- [resources/views/components/form/input/number.blade.php](resources/views/components/form/input/number.blade.php)
- [resources/views/components/form/input/password.blade.php](resources/views/components/form/input/password.blade.php)
- [resources/views/components/form/input/text.blade.php](resources/views/components/form/input/text.blade.php)
- [resources/views/components/form/input/textarea.blade.php](resources/views/components/form/input/textarea.blade.php)
- [resources/views/components/form/label.blade.php](resources/views/components/form/label.blade.php)
- [resources/views/components/layouts/auth/scripts.blade.php](resources/views/components/layouts/auth/scripts.blade.php)
- [resources/views/components/layouts/modules/item.blade.php](resources/views/components/layouts/modules/item.blade.php)
- [resources/views/components/media/file.blade.php](resources/views/components/media/file.blade.php)
- [resources/views/components/modules/item.blade.php](resources/views/components/modules/item.blade.php)
- [resources/views/components/search-string.blade.php](resources/views/components/search-string.blade.php)
- [resources/views/components/show/accordion/index.blade.php](resources/views/components/show/accordion/index.blade.php)
- [resources/views/components/show/summary/index.blade.php](resources/views/components/show/summary/index.blade.php)
- [resources/views/components/show/summary/left.blade.php](resources/views/components/show/summary/left.blade.php)
- [resources/views/components/table/actions-mobile.blade.php](resources/views/components/table/actions-mobile.blade.php)
- [resources/views/modals/invoices/email.blade.php](resources/views/modals/invoices/email.blade.php)
- [resources/views/modals/transactions/email.blade.php](resources/views/modals/transactions/email.blade.php)
- [resources/views/settings/email-templates/edit.blade.php](resources/views/settings/email-templates/edit.blade.php)
- [resources/views/vendor/pagination/bootstrap-4.blade.php](resources/views/vendor/pagination/bootstrap-4.blade.php)
- [resources/views/vendor/pagination/default.blade.php](resources/views/vendor/pagination/default.blade.php)

</details>



## Purpose and Scope

This document details the reusable Vue.js form components that provide the primary user input mechanisms throughout Akaunting. These components include `AkauntingSelect`, `AkauntingSelectRemote`, `AkauntingDate`, `AkauntingMoney`, file upload dropzones (`AkauntingDropzoneFileUpload`), rich text editors, and supporting modal infrastructure. The page covers their props, events, slots, the "Add New" record creation workflow, and integration with server-side Blade `x-form.group.*` components.

For information about the Global Mixin pattern and component registration, see [Vue Application Architecture](#3.1). For styling details, see [Styling and Design System](#3.2). For other interactive UI elements, see [Interactive UI Elements](#3.4).

---

## Component Architecture Overview

Akaunting's form component architecture bridges server-side Laravel Blade components with reactive Vue.js components running on Element UI. 

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        SelectComponent["Select Field"]
        RemoteSelect["Remote Select Field"]
        DatePicker["Date Picker"]
        FileUpload["Dropzone Upload"]
    end

    subgraph "CodeEntitySpace"
        AkauntingSelect["AkauntingSelect.vue"]
        AkauntingSelectRemote["AkauntingSelectRemote.vue"]
        AkauntingDate["AkauntingDate.vue"]
        AkauntingDropzoneFileUpload["AkauntingDropzoneFileUpload.vue"]
        CategoryComponent["App\\View\\Components\\Form\\Group\\Category"]
        CategoryBlade["resources/views/components/form/group/category.blade.php"]
    end

    SelectComponent --> AkauntingSelect
    RemoteSelect --> AkauntingSelectRemote
    DatePicker --> AkauntingDate
    FileUpload --> AkauntingDropzoneFileUpload

    CategoryComponent --> CategoryBlade
    CategoryBlade -.renders.-> AkauntingSelect
```

**Sources:** [resources/assets/js/components/AkauntingSelect.vue:1-143](), [resources/assets/js/components/AkauntingSelectRemote.vue:1-150](), [resources/assets/js/components/AkauntingDate.vue:1-31](), [resources/assets/js/components/AkauntingDropzoneFileUpload.vue:1-62](), [app/View/Components/Form/Group/Category.php:1-184](), [resources/views/components/form/group/category.blade.php:1-45]()

---

## AkauntingSelect and AkauntingSelectRemote

The `AkauntingSelect` and `AkauntingSelectRemote` components encapsulate Element UI's `el-select` implementation [resources/assets/js/components/AkauntingSelect.vue:13-24](), [resources/assets/js/components/AkauntingSelectRemote.vue:14-24](), adding built-in validation wrappers, custom option rendering via slots, and inline record creation through the "Add New" modal system.

```mermaid
graph LR
    subgraph "CodeEntitySpace"
        ElSelect["el-select"]
        AkauntingSelect["resources/assets/js/components/AkauntingSelect.vue"]
        AkauntingSelectRemote["resources/assets/js/components/AkauntingSelectRemote.vue"]
        AddNewModal["resources/assets/js/components/AkauntingModalAddNew.vue"]
    end

    AkauntingSelect --> ElSelect
    AkauntingSelectRemote --> ElSelect
    AkauntingSelect --> AddNewModal
    AkauntingSelectRemote --> AddNewModal
```

### Core Select Features
- **Filtering**: Client-side filtering via `el-select` or server-side queries via `remoteMethod` [resources/assets/js/components/AkauntingSelectRemote.vue:14-21]().
- **Hierarchical Rendering**: Supports nested tree structures using `option.level` parameters [resources/assets/js/components/AkauntingSelect.vue:83-85]().
- **Inline Add New**: Appends an action item footer to the dropdown list that triggers `AkauntingModalAddNew` [resources/assets/js/components/AkauntingSelect.vue:31-62](), [resources/assets/js/components/AkauntingModalAddNew.vue:1-77]().

**Sources:** [resources/assets/js/components/AkauntingSelect.vue:1-143](), [resources/assets/js/components/AkauntingSelectRemote.vue:1-150](), [resources/assets/js/components/AkauntingModalAddNew.vue:1-77]()

---

## AkauntingDate and AkauntingMoney

### AkauntingDate
`AkauntingDate` [resources/assets/js/components/AkauntingDate.vue:1-31]() wraps `vue-flatpickr-component` [resources/assets/js/components/AkauntingDate.vue:34-42]() to manage date inputs with localized configurations, hidden year options, and automatic payment term calculation (`addDays`) [resources/assets/js/components/AkauntingDate.vue:184-196]().

### AkauntingMoney
`AkauntingMoney` provides formatted currency inputs using the `v-money` directive. It dynamically adapts decimal marks, thousands separators, and precision according to the company's active currency settings.

**Sources:** [resources/assets/js/components/AkauntingDate.vue:1-221]()

---

## Specialized Form Components: Dropzone and Editor

### AkauntingDropzoneFileUpload
The `AkauntingDropzoneFileUpload` component [resources/assets/js/components/AkauntingDropzoneFileUpload.vue:1-62]() manages single and multiple file uploads using the Dropzone library [resources/assets/js/components/AkauntingDropzoneFileUpload.vue:65-68](). It supports custom preview containers, file type icons (PDF, Word, Excel, images), and automatic file array synchronization [resources/assets/js/components/AkauntingDropzoneFileUpload.vue:11-60]().

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        DropzoneComp["AkauntingDropzoneFileUpload.vue"]
        DropzoneLib["dropzone (npm package)"]
        PreviewSingle["previewSingle ref"]
        PreviewMultiple["previewMultiple ref"]
    end

    DropzoneComp --> DropzoneLib
    DropzoneComp --> PreviewSingle
    DropzoneComp --> PreviewMultiple
```

### Editor Form Groups
Rich text editor form groups (`x-form.group.editor`) integrate HTML editing capabilities into document descriptions and email templates, binding values directly to underlying form models.

**Sources:** [resources/assets/js/components/AkauntingDropzoneFileUpload.vue:1-165]()

---

## The 'Add New' Modal Feature

The "Add New" feature allows users to create missing reference records (such as categories, customers, or items) inline from select dropdowns.

```mermaid
sequenceDiagram
    participant User
    participant Select as AkauntingSelect.vue
    participant Modal as AkauntingModalAddNew.vue
    participant API as Backend Controller

    User->>Select: Click "Add New" footer item
    Select->>Modal: Initialize component & set show=true
    User->>Modal: Fill dynamic form fields
    Modal->>API: Submit form via AJAX (POST)
    API-->>Modal: Return created record JSON
    Modal->>Select: Emit @submit / add option
    Select->>Select: Select new record automatically
```

**Sources:** [resources/assets/js/components/AkauntingSelect.vue:31-62](), [resources/assets/js/components/AkauntingModalAddNew.vue:1-77]()

---

## Blade x-form.group.* Integration

Server-side form rendering relies on Blade component groups located under `resources/views/components/form/group/`. 

For example, the Category form group component (`App\View\Components\Form\Group\Category`) queries active categories, configures select parameters, handles hierarchical grouping, and renders `resources/views/components/form/group/category.blade.php` [app/View/Components/Form/Group/Category.php:1-184](), [resources/views/components/form/group/category.blade.php:1-45]().

```mermaid
graph TB
    subgraph "CodeEntitySpace"
        CategoryPHP["App\\View\\Components\\Form\\Group\\Category"]
        CategoryBlade["resources/views/components/form/group/category.blade.php"]
        SelectBlade["resources/views/components/form/group/select.blade.php"]
        VueSelect["AkauntingSelect.vue"]
    end

    CategoryPHP --> CategoryBlade
    CategoryBlade --> SelectBlade
    SelectBlade -.renders.-> VueSelect
```

**Sources:** [app/View/Components/Form/Group/Category.php:1-184](), [resources/views/components/form/group/category.blade.php:1-45]()

---

# Page: Interactive UI Elements

# Interactive UI Elements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Http/Controllers/Modals/Categories.php](app/Http/Controllers/Modals/Categories.php)
- [app/Http/Controllers/Modals/Customers.php](app/Http/Controllers/Modals/Customers.php)
- [app/Http/Controllers/Modals/Items.php](app/Http/Controllers/Modals/Items.php)
- [app/Http/Controllers/Modals/Taxes.php](app/Http/Controllers/Modals/Taxes.php)
- [app/Http/Controllers/Modals/Vendors.php](app/Http/Controllers/Modals/Vendors.php)
- [presets.js](presets.js)
- [public/akaunting-js/generalAction.js](public/akaunting-js/generalAction.js)
- [public/css/app.css](public/css/app.css)
- [public/css/custom_loading.css](public/css/custom_loading.css)
- [resources/assets/js/views/settings/categories.js](resources/assets/js/views/settings/categories.js)
- [resources/assets/sass/app.css](resources/assets/sass/app.css)
- [resources/views/auth/users/index.blade.php](resources/views/auth/users/index.blade.php)
- [resources/views/banking/accounts/index.blade.php](resources/views/banking/accounts/index.blade.php)
- [resources/views/banking/reconciliations/index.blade.php](resources/views/banking/reconciliations/index.blade.php)
- [resources/views/banking/transactions/index.blade.php](resources/views/banking/transactions/index.blade.php)
- [resources/views/banking/transfers/index.blade.php](resources/views/banking/transfers/index.blade.php)
- [resources/views/common/companies/index.blade.php](resources/views/common/companies/index.blade.php)
- [resources/views/common/dashboards/index.blade.php](resources/views/common/dashboards/index.blade.php)
- [resources/views/common/items/index.blade.php](resources/views/common/items/index.blade.php)
- [resources/views/components/form/index.blade.php](resources/views/components/form/index.blade.php)
- [resources/views/components/index/category.blade.php](resources/views/components/index/category.blade.php)
- [resources/views/components/index/container.blade.php](resources/views/components/index/container.blade.php)
- [resources/views/components/layouts/admin/head.blade.php](resources/views/components/layouts/admin/head.blade.php)
- [resources/views/components/layouts/auth/head.blade.php](resources/views/components/layouts/auth/head.blade.php)
- [resources/views/components/layouts/modules/head.blade.php](resources/views/components/layouts/modules/head.blade.php)
- [resources/views/components/layouts/portal/head.blade.php](resources/views/components/layouts/portal/head.blade.php)
- [resources/views/components/layouts/preview/head.blade.php](resources/views/components/layouts/preview/head.blade.php)
- [resources/views/components/layouts/signed/head.blade.php](resources/views/components/layouts/signed/head.blade.php)
- [resources/views/components/layouts/wizard/head.blade.php](resources/views/components/layouts/wizard/head.blade.php)
- [resources/views/components/loading/absolute.blade.php](resources/views/components/loading/absolute.blade.php)
- [resources/views/components/loading/content.blade.php](resources/views/components/loading/content.blade.php)
- [resources/views/components/loading/menu.blade.php](resources/views/components/loading/menu.blade.php)
- [resources/views/components/reports/show.blade.php](resources/views/components/reports/show.blade.php)
- [resources/views/components/table/td.blade.php](resources/views/components/table/td.blade.php)
- [resources/views/components/table/th.blade.php](resources/views/components/table/th.blade.php)
- [resources/views/modals/categories/create.blade.php](resources/views/modals/categories/create.blade.php)
- [resources/views/modals/companies/edit.blade.php](resources/views/modals/companies/edit.blade.php)
- [resources/views/modals/customers/create.blade.php](resources/views/modals/customers/create.blade.php)
- [resources/views/modals/customers/edit.blade.php](resources/views/modals/customers/edit.blade.php)
- [resources/views/modals/items/create.blade.php](resources/views/modals/items/create.blade.php)
- [resources/views/modals/taxes/create.blade.php](resources/views/modals/taxes/create.blade.php)
- [resources/views/modals/vendors/create.blade.php](resources/views/modals/vendors/create.blade.php)
- [resources/views/modals/vendors/edit.blade.php](resources/views/modals/vendors/edit.blade.php)
- [resources/views/purchases/bills/index.blade.php](resources/views/purchases/bills/index.blade.php)
- [resources/views/purchases/vendors/index.blade.php](resources/views/purchases/vendors/index.blade.php)
- [resources/views/sales/customers/index.blade.php](resources/views/sales/customers/index.blade.php)
- [resources/views/sales/invoices/index.blade.php](resources/views/sales/invoices/index.blade.php)
- [resources/views/settings/categories/create.blade.php](resources/views/settings/categories/create.blade.php)
- [resources/views/settings/categories/edit.blade.php](resources/views/settings/categories/edit.blade.php)
- [resources/views/settings/currencies/index.blade.php](resources/views/settings/currencies/index.blade.php)
- [resources/views/settings/taxes/index.blade.php](resources/views/settings/taxes/index.blade.php)
- [resources/views/widgets/account_balance.blade.php](resources/views/widgets/account_balance.blade.php)
- [resources/views/widgets/cash_flow.blade.php](resources/views/widgets/cash_flow.blade.php)
- [safelist.txt](safelist.txt)

</details>



## Purpose and Scope

This document covers the client-side interactive UI components in Akaunting, including dropdowns, tooltips, modals, table navigation, accordions, index/table listing components, and dynamic UI behavior. These elements enhance user experience through dynamic behavior without full page reloads, working alongside Vue.js and Blade components.

---

## Client-Side Interactions Overview

The application's interactive behaviors are centralized in `public/akaunting-js/generalAction.js`, which provides vanilla JavaScript functionality for dropdowns, tooltips, table navigation, accordions, marquee animations, and loading states.

```mermaid
graph TB
    subgraph "Client-Side Interaction System [generalAction.js]"
        GeneralAction["generalAction.js"]
        Popper["Popper.js Positioning Engine"]
        
        GeneralAction --> Dropdowns["Dropdown Menus<br/>runDropdown()"]
        GeneralAction --> Tooltips["Tooltips<br/>runTooltip()"]
        GeneralAction --> Tables["Table Navigation<br/>[data-table-body]"]
        GeneralAction --> Accordion["Accordion<br/>toggleSub() / expandSub()"]
        GeneralAction --> Marquee["Marquee Animation<br/>[data-truncate-marquee]"]
        GeneralAction --> Loading["Loading States<br/>[data-link-loading]"]
    end
    
    subgraph "Code Entity Space [View & Components]"
        IndexContainer["x-index.container"]
        TableComp["x-table"]
        ModalComp["AkauntingModal.vue"]
        ModalAddNew["AkauntingModalAddNew.vue"]
    end
    
    GeneralAction -.->|"Drives DOM Elements"| IndexContainer
    IndexContainer --> TableComp
    ModalComp --> ModalAddNew
```

**Sources:** [public/akaunting-js/generalAction.js:1-514]()

---

## Dropdowns and Tooltips

### Dropdown Implementation

Dropdowns are triggered by elements with `[data-dropdown-toggle]` attributes and positioned via Popper.js (`[public/akaunting-js/generalAction.js:172-240]()`).

```mermaid
graph LR
    User["User Interaction"] --> Event["Click Event<br/>[data-dropdown-toggle]"]
    Event --> Check["isClickable()"]
    Check --> Run["runDropdown()"]
    Run --> Popper["Popper.createPopper()"]
    Popper --> Toggle["Toggle .hidden / .block"]
```

**Sources:** [public/akaunting-js/generalAction.js:129-240]()

### Tooltip Implementation

Tooltips trigger on hover events and utilize Popper for positioning (`[public/akaunting-js/generalAction.js:243-338]()`).

**Sources:** [public/akaunting-js/generalAction.js:243-338]()

---

## Table Navigation and Index Listing Components

Index views use structured Blade components such as `<x-index.container>`, `<x-table>`, and `<x-pagination>` (e.g., [resources/views/auth/users/index.blade.php:20-103](), [resources/views/common/items/index.blade.php:38-143](), [resources/views/banking/accounts/index.blade.php:21-112]()). 

### Table Row Click Navigation

```mermaid
graph LR
    Table["table[data-table-body]"] --> Rows["tr[href]"]
    Rows --> TD["td Elements"]
    TD --> Click["click Event"]
    Click --> Navigate["window.location.href = row_href"]
    TD --> Middle["mousedown (Middle Button)"]
    Middle --> Open["window.open(row_href, '_blank')"]
```

**Navigation Rules:**
- Active on screen widths `<768px` or `>1200px`.
- Excludes bulk action checkboxes (`[data-bulkaction]`) and action dropdown columns.
- On mobile devices (`≤768px`), action icons trigger modal bottom sheets (`[data-mobile-actions-modal]`).

**Sources:** [public/akaunting-js/generalAction.js:12-74](), [resources/views/auth/users/index.blade.php:20-103]()

---

## Accordion and Collapse

The accordion system manages collapsible sections and table rows recursively via `toggleSub()`, `collapseSub()`, and `expandSub()` (`[public/akaunting-js/generalAction.js:77-126]()`). CSS animations are defined using details/summary transitions and `.active-collapse` classes ([resources/assets/sass/app.css:121-147]()).

```mermaid
graph TB
    Trigger["toggleSub(key, event)"] --> Check{"isExpanded?"}
    Check -->|Yes| Collapse["collapseSub(key, event)<br/>Add .rotate-90, Toggle .collapse-sub"]
    Check -->|No| Expand["expandSub(key, event)<br/>Remove .rotate-90, Toggle .active-collapse"]
    Collapse --> Recurse["Collapse Child Nodes<br/>[data-collapse=key]"]
```

**Sources:** [public/akaunting-js/generalAction.js:77-126](), [resources/assets/sass/app.css:121-147]()

---

## Marquee Text Animation

Long or truncated text elements tagged with `[data-truncate-marquee]` animate as a scrolling marquee on hover when text width exceeds parent boundaries (`[public/akaunting-js/generalAction.js:371-465]()`).

**Sources:** [public/akaunting-js/generalAction.js:371-465]()

---

## Modal System

Akaunting features a robust modal architecture powered by Vue components: `AkauntingModal` for standard dialogs/confirmations and `AkauntingModalAddNew` for dynamic form rendering.

### Modal Architecture

```mermaid
graph TB
    subgraph "Vue Component Space"
        Modal["AkauntingModal.vue"]
        ModalAddNew["AkauntingModalAddNew.vue"]
        Controller["App\\Http\\Controllers\\Modals\\Categories.php"]
    end
    
    Controller -->|Returns JSON with HTML| ModalAddNew
    ModalAddNew -->|Renders Form Dynamically| RuntimeComp["Vue.component() Runtime Compilation"]
    Modal -->|Emits Events| Parent["Parent Vue Instance"]
```

**Sources:** [resources/assets/js/components/AkauntingModal.vue:1-180](), [resources/assets/js/components/AkauntingModalAddNew.vue:1-377](), [app/Http/Controllers/Modals/Categories.php:34-90]()

---

## Loading States and Auto-Height Textareas

- **Loading States**: Links featuring `[data-link-loading]` toggle `.disabled-link` and display animated spinners (`[public/akaunting-js/generalAction.js:355-368]`).
- **Auto-Height Textareas**: Elements with `[textarea-auto-height]` automatically adjust their height on input (`[public/akaunting-js/generalAction.js:341-353]`).

**Sources:** [public/akaunting-js/generalAction.js:341-368]()

---

## Summary

Akaunting's interactive UI combines vanilla JavaScript (`generalAction.js`) with Popper.js positioning, Vue.js components (`AkauntingModal`, `AkauntingModalAddNew`), and Blade index components (`x-table`, `x-index.container`) to provide fluid client-side behaviors without sacrificing backend integrity.

**Sources:** [public/akaunting-js/generalAction.js:1-514](), [resources/assets/js/components/AkauntingModal.vue:1-180](), [resources/views/auth/users/index.blade.php:20-103]()

---

# Page: Layouts, Menus, and Livewire Components

# Layouts, Menus, and Livewire Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Abstracts/BulkAction.php](app/Abstracts/BulkAction.php)
- [app/BulkActions/Purchases/Bills.php](app/BulkActions/Purchases/Bills.php)
- [app/BulkActions/Sales/Invoices.php](app/BulkActions/Sales/Invoices.php)
- [app/Events/Common/RelationshipCounting.php](app/Events/Common/RelationshipCounting.php)
- [app/Events/Common/RelationshipDeleting.php](app/Events/Common/RelationshipDeleting.php)
- [app/Events/Menu/AdminCreating.php](app/Events/Menu/AdminCreating.php)
- [app/Events/Menu/NewwCreating.php](app/Events/Menu/NewwCreating.php)
- [app/Events/Menu/NotificationsCreating.php](app/Events/Menu/NotificationsCreating.php)
- [app/Events/Menu/PortalCreating.php](app/Events/Menu/PortalCreating.php)
- [app/Events/Menu/ProfileCreating.php](app/Events/Menu/ProfileCreating.php)
- [app/Events/Menu/SettingsCreating.php](app/Events/Menu/SettingsCreating.php)
- [app/Events/Menu/SettingsFinished.php](app/Events/Menu/SettingsFinished.php)
- [app/Http/Livewire/Menu/Favorite.php](app/Http/Livewire/Menu/Favorite.php)
- [app/Http/Livewire/Menu/Favorites.php](app/Http/Livewire/Menu/Favorites.php)
- [app/Http/Livewire/Menu/Neww.php](app/Http/Livewire/Menu/Neww.php)
- [app/Http/Livewire/Menu/Notifications.php](app/Http/Livewire/Menu/Notifications.php)
- [app/Http/Livewire/Menu/Profile.php](app/Http/Livewire/Menu/Profile.php)
- [app/Http/Livewire/Menu/Settings.php](app/Http/Livewire/Menu/Settings.php)
- [app/Http/Livewire/Notification/Browser.php](app/Http/Livewire/Notification/Browser.php)
- [app/Http/Livewire/Report/Pin.php](app/Http/Livewire/Report/Pin.php)
- [app/Http/Livewire/Report/Pins.php](app/Http/Livewire/Report/Pins.php)
- [app/Http/Middleware/AdminMenu.php](app/Http/Middleware/AdminMenu.php)
- [app/Http/Middleware/PortalMenu.php](app/Http/Middleware/PortalMenu.php)
- [app/Jobs/Common/CreateMediableForDownload.php](app/Jobs/Common/CreateMediableForDownload.php)
- [app/Jobs/Common/CreateZipForDownload.php](app/Jobs/Common/CreateZipForDownload.php)
- [app/Jobs/Document/DownloadDocument.php](app/Jobs/Document/DownloadDocument.php)
- [app/Traits/Relationships.php](app/Traits/Relationships.php)
- [app/View/Components/EmptyPage.php](app/View/Components/EmptyPage.php)
- [app/View/Components/Layouts/Admin/Menu.php](app/View/Components/Layouts/Admin/Menu.php)
- [app/View/Components/Title.php](app/View/Components/Title.php)
- [config/livewire.php](config/livewire.php)
- [resources/lang/en-GB/bulk_actions.php](resources/lang/en-GB/bulk_actions.php)
- [resources/views/common/reports/index.blade.php](resources/views/common/reports/index.blade.php)
- [resources/views/components/empty-page.blade.php](resources/views/components/empty-page.blade.php)
- [resources/views/components/layouts/admin.blade.php](resources/views/components/layouts/admin.blade.php)
- [resources/views/components/layouts/admin/header.blade.php](resources/views/components/layouts/admin/header.blade.php)
- [resources/views/components/layouts/admin/menu.blade.php](resources/views/components/layouts/admin/menu.blade.php)
- [resources/views/components/layouts/admin/scripts.blade.php](resources/views/components/layouts/admin/scripts.blade.php)
- [resources/views/components/layouts/auth.blade.php](resources/views/components/layouts/auth.blade.php)
- [resources/views/components/layouts/error.blade.php](resources/views/components/layouts/error.blade.php)
- [resources/views/components/layouts/install.blade.php](resources/views/components/layouts/install.blade.php)
- [resources/views/components/layouts/modules.blade.php](resources/views/components/layouts/modules.blade.php)
- [resources/views/components/layouts/portal.blade.php](resources/views/components/layouts/portal.blade.php)
- [resources/views/components/layouts/portal/header.blade.php](resources/views/components/layouts/portal/header.blade.php)
- [resources/views/components/layouts/portal/menu.blade.php](resources/views/components/layouts/portal/menu.blade.php)
- [resources/views/components/layouts/portal/scripts.blade.php](resources/views/components/layouts/portal/scripts.blade.php)
- [resources/views/components/layouts/preview/header.blade.php](resources/views/components/layouts/preview/header.blade.php)
- [resources/views/components/layouts/print/scripts.blade.php](resources/views/components/layouts/print/scripts.blade.php)
- [resources/views/components/layouts/signed.blade.php](resources/views/components/layouts/signed.blade.php)
- [resources/views/components/layouts/signed/header.blade.php](resources/views/components/layouts/signed/header.blade.php)
- [resources/views/components/title.blade.php](resources/views/components/title.blade.php)
- [resources/views/livewire/menu/favorite.blade.php](resources/views/livewire/menu/favorite.blade.php)
- [resources/views/livewire/menu/neww.blade.php](resources/views/livewire/menu/neww.blade.php)
- [resources/views/livewire/menu/settings.blade.php](resources/views/livewire/menu/settings.blade.php)
- [resources/views/livewire/notification/browser/firefox.blade.php](resources/views/livewire/notification/browser/firefox.blade.php)
- [resources/views/livewire/notification/browser/index.blade.php](resources/views/livewire/notification/browser/index.blade.php)
- [resources/views/livewire/report/pin.blade.php](resources/views/livewire/report/pin.blade.php)
- [resources/views/livewire/report/pins.blade.php](resources/views/livewire/report/pins.blade.php)

</details>



This document details the layout architecture, dynamic menu construction pipeline via middleware and events, and interactive Livewire components (notifications, favourites, pins, and search/menu items) that power the Akaunting frontend workspace.

---

## 3.5.1 Layout Hierarchy

Akaunting employs a component-based layout system built on top of Laravel Blade components. Depending on the context (administration backend, client portal, module marketplace, installation wizard, document printing, or signed external links), different layout skeletons are loaded to structure the viewport.

The primary layouts implemented in the codebase include:
- **Admin Layout**: The central backend control center (`resources/views/components/layouts/admin.blade.php`) [resources/views/components/layouts/admin.blade.php:1-99]() which includes the `AdminMenu` sidebar, header slots, browser notifications, and main content stacks.
- **Portal Layout**: The client-facing dashboard layout (`resources/views/components/layouts/portal.blade.php`) tailored for customers and vendors accessing shared documents.
- **Modules Layout**: Extends the administrative structure specifically for managing app marketplace entries (`resources/views/components/layouts/modules.blade.php`) [resources/views/components/layouts/modules.blade.php:1-83]().
- **Wizard/Install Layout**: Used during initial setup and onboarding pipelines (`resources/views/components/layouts/install.blade.php`) ().
- **Print & Signed Layouts**: Specialized minimal layouts designed for generating PDF documents or rendering secure externally signed URLs (`resources/views/components/layouts/signed.blade.php` and `resources/views/components/layouts/print/scripts.blade.php`) ().

```mermaid
graph TD
    Request[HTTP Request] --> Router{Route Group}
    Router -->|Admin Routes| AdminLayout[resources/views/components/layouts/admin.blade.php]
    Router -->|Portal Routes| PortalLayout[resources/views/components/layouts/portal.blade.php]
    Router -->|Modules Routes| ModulesLayout[resources/views/components/layouts/modules.blade.php]
    Router -->|Setup / Wizard| InstallLayout[resources/views/components/layouts/install.blade.php]
    Router -->|Print / PDF| PrintLayout[resources/views/components/layouts/print/scripts.blade.php]
    Router -->|Signed URL| SignedLayout[resources/views/components/layouts/signed.blade.php]

    AdminLayout --> AdminMenuComp[resources/views/components/layouts/admin/menu.blade.php]
    PortalLayout --> PortalMenuComp[resources/views/components/layouts/portal/menu.blade.php]
    ModulesLayout --> AdminMenuComp

    style Request fill:none,stroke:#333,stroke-width:2px
    style Router fill:none,stroke:#333,stroke-width:2px
    style AdminLayout fill:none,stroke:#333,stroke-width:2px
    style PortalLayout fill:none,stroke:#333,stroke-width:2px
    style ModulesLayout fill:none,stroke:#333,stroke-width:2px
    style InstallLayout fill:none,stroke:#333,stroke-width:2px
    style PrintLayout fill:none,stroke:#333,stroke-width:2px
    style SignedLayout fill:none,stroke:#333,stroke-width:2px
```
*Figure 3.5.1: Layout Routing Hierarchy to Blade Components*

Sources:
- `resources/views/components/layouts/admin.blade.php` [resources/views/components/layouts/admin.blade.php:1-99]()
- `resources/views/components/layouts/modules.blade.php` [resources/views/components/layouts/modules.blade.php:1-83]()

---

## 3.5.2 Menu Building Middleware and Presenters

Navigation structures within the admin and portal layouts are rendered dynamically using dedicated HTTP middleware combined with Laravel event listeners. 

### Middleware Orchestration
When an authenticated request hits the application, the `AdminMenu` middleware (`app/Http/Middleware/AdminMenu.php`) [app/Http/Middleware/AdminMenu.php:1-35]() intercepts the request. It checks if the user session is active and invokes the global `menu()` factory to build the 'admin' menu group, firing lifecycle events such as `AdminCreating` [app/Http/Middleware/AdminMenu.php:5-31]() and `AdminCreated` [app/Http/Middleware/AdminMenu.php:6-30](). Similarly, the `PortalMenu` middleware handles customer-facing sidebar generation.

```mermaid
graph TD
    IncomingRequest[HTTP Incoming Request] --> AuthCheck{Auth Check}
    AuthCheck -->|Authenticated| AdminMenuMiddleware[app/Http/Middleware/AdminMenu.php]
    AuthCheck -->|Guest| NextPipeline[Pass to Next Middleware]
    
    AdminMenuMiddleware --> MenuFactory[menu()->create('admin')]
    MenuFactory --> FireCreating[event(AdminCreating)]
    FireCreating --> ModuleInjections[Modules & Core Listeners Inject Items]
    ModuleInjections --> FireCreated[event(AdminCreated)]
    FireCreated --> RenderView[Blade Sidebar Component rendering/menu.blade.php]

    style IncomingRequest fill:none,stroke:#333,stroke-width:2px
    style AuthCheck fill:none,stroke:#333,stroke-width:2px
    style AdminMenuMiddleware fill:none,stroke:#333,stroke-width:2px
    style MenuFactory fill:none,stroke:#333,stroke-width:2px
    style FireCreating fill:none,stroke:#333,stroke-width:2px
    style ModuleInjections fill:none,stroke:#333,stroke-width:2px
    style FireCreated fill:none,stroke:#333,stroke-width:2px
    style RenderView fill:none,stroke:#333,stroke-width:2px
```
*Figure 3.5.2: Menu Building Middleware and Event Flow*

Sources:
- `app/Http/Middleware/AdminMenu.php` [app/Http/Middleware/AdminMenu.php:1-35]()

---

## 3.5.3 Livewire Components for Notifications, Favourites, Pins, and Search

Akaunting uses Livewire components embedded inside layouts to manage reactive UI fragments without full page reloads.

### Core Livewire Components
- **Notifications**: Managed by classes such as `App\Http\Livewire\Notification\Browser` and rendered via notifications views in the admin header. They handle browser permission requests and unread notification indicators (`resources/views/components/layouts/admin/menu.blade.php`) [resources/views/components/layouts/admin/menu.blade.php:71-89]().
- **Favourites**: The `App\Http\Livewire\Menu\Favorites` component handles pinning frequent pages and rendering quick-access shortcuts in the sidebar (`resources/views/components/layouts/admin/menu.blade.php`) [resources/views/components/layouts/admin/menu.blade.php:116-116]().
- **Pins**: Used extensively in reports and dashboards via `App\Http\Livewire\Report\Pins` (`resources/views/common/reports/index.blade.php`) [resources/views/common/reports/index.blade.php:19-19]() and `App\Http\Livewire\Report\Pin` [resources/views/common/reports/index.blade.php:58-58]() to bookmark reports.
- **Search & Add New**: Handled via modal components and live search widgets like `App\Http\Livewire\Menu\Neww` for quick resource creation.

```mermaid
graph TD
    LivewireRoot[Livewire Component Lifecycle] --> FavComponent[App\Http\Livewire\Menu\Favorites]
    LivewireRoot --> PinComponent[App\Http\Livewire\Report\Pin]
    LivewireRoot --> PinsComponent[App\Http\Livewire\Report\Pins]
    LivewireRoot --> BrowserNotif[App\Http\Livewire\Notification\Browser]
    LivewireRoot --> NewwMenu[App\Http\Livewire\Menu\Neww]

    FavComponent --> DB[(Company Settings / User State)]
    PinComponent --> DB
    PinsComponent --> DB
    BrowserNotif --> UserNotifications[User Unread Notifications Table]
    NewwMenu --> QuickActionModal[Quick Create Modal Window]

    style LivewireRoot fill:none,stroke:#333,stroke-width:2px
    style FavComponent fill:none,stroke:#333,stroke-width:2px
    style PinComponent fill:none,stroke:#333,stroke-width:2px
    style PinsComponent fill:none,stroke:#333,stroke-width:2px
    style BrowserNotif fill:none,stroke:#333,stroke-width:2px
    style NewwMenu fill:none,stroke:#333,stroke-width:2px
    style DB fill:none,stroke:#333,stroke-width:2px
    style UserNotifications fill:none,stroke:#333,stroke-width:2px
    style QuickActionModal fill:none,stroke:#333,stroke-width:2px
```
*Figure 3.5.3: Livewire Component Architecture and State Storage*

Sources:
- `resources/views/common/reports/index.blade.php` [resources/views/common/reports/index.blade.php:19-94]()
- `resources/views/components/layouts/admin/menu.blade.php` [resources/views/components/layouts/admin/menu.blade.php:71-118]()

---

# Page: Module System and App Marketplace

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

# Page: Module Management and Marketplace

# Module Management and Marketplace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Abstracts/Commands/Module.php](app/Abstracts/Commands/Module.php)
- [app/Abstracts/Listeners/Update.php](app/Abstracts/Listeners/Update.php)
- [app/Console/Commands/DownloadModule.php](app/Console/Commands/DownloadModule.php)
- [app/Console/Commands/FinishUpdate.php](app/Console/Commands/FinishUpdate.php)
- [app/Console/Commands/UninstallModule.php](app/Console/Commands/UninstallModule.php)
- [app/Console/Commands/Update.php](app/Console/Commands/Update.php)
- [app/Console/Stubs/Modules/json.stub](app/Console/Stubs/Modules/json.stub)
- [app/Events/Install/UpdateCacheCleared.php](app/Events/Install/UpdateCacheCleared.php)
- [app/Events/Module/Copied.php](app/Events/Module/Copied.php)
- [app/Events/Module/Installed.php](app/Events/Module/Installed.php)
- [app/Events/Module/Uninstalled.php](app/Events/Module/Uninstalled.php)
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
- [app/Listeners/Module/ClearCache.php](app/Listeners/Module/ClearCache.php)
- [app/Listeners/Module/FinishInstallation.php](app/Listeners/Module/FinishInstallation.php)
- [app/Listeners/Module/InstallExtraModules.php](app/Listeners/Module/InstallExtraModules.php)
- [app/Listeners/Module/UpdateExtraModules.php](app/Listeners/Module/UpdateExtraModules.php)
- [app/Listeners/Update/CreateModuleUpdatedHistory.php](app/Listeners/Update/CreateModuleUpdatedHistory.php)
- [app/Models/Module/ModuleHistory.php](app/Models/Module/ModuleHistory.php)
- [app/Traits/Modules.php](app/Traits/Modules.php)
- [app/Traits/Settings.php](app/Traits/Settings.php)
- [app/Traits/SiteApi.php](app/Traits/SiteApi.php)
- [app/Utilities/Info.php](app/Utilities/Info.php)
- [app/Utilities/ModuleActivator.php](app/Utilities/ModuleActivator.php)
- [app/Utilities/Versions.php](app/Utilities/Versions.php)
- [app/View/Components/Link.php](app/View/Components/Link.php)
- [app/View/Components/UpdateAlert.php](app/View/Components/UpdateAlert.php)
- [overrides/akaunting/laravel-module/Commands/DeleteCommand.php](overrides/akaunting/laravel-module/Commands/DeleteCommand.php)
- [overrides/akaunting/laravel-module/Commands/DisableCommand.php](overrides/akaunting/laravel-module/Commands/DisableCommand.php)
- [overrides/akaunting/laravel-module/Commands/EnableCommand.php](overrides/akaunting/laravel-module/Commands/EnableCommand.php)
- [overrides/akaunting/laravel-module/Commands/InstallCommand.php](overrides/akaunting/laravel-module/Commands/InstallCommand.php)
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
- [resources/views/components/update-alert.blade.php](resources/views/components/update-alert.blade.php)
- [resources/views/install/updates/edit.blade.php](resources/views/install/updates/edit.blade.php)
- [resources/views/install/updates/index.blade.php](resources/views/install/updates/index.blade.php)
- [resources/views/modules/home/index.blade.php](resources/views/modules/home/index.blade.php)
- [resources/views/modules/item/documentation.blade.php](resources/views/modules/item/documentation.blade.php)
- [resources/views/modules/item/pre_sale.blade.php](resources/views/modules/item/pre_sale.blade.php)
- [resources/views/modules/item/show.blade.php](resources/views/modules/item/show.blade.php)
- [resources/views/modules/my/index.blade.php](resources/views/modules/my/index.blade.php)
- [resources/views/modules/tiles/index.blade.php](resources/views/modules/tiles/index.blade.php)

</details>



## Purpose and Scope

This document covers the Module Management and Marketplace system in Akaunting, which provides module discovery, installation, lifecycle management, and marketplace integration. The system connects to `api.akaunting.com` via `App\Traits\SiteApi` and `App\Traits\Modules` to fetch available modules, handles the multi-step installation pipeline through `App\Http\Controllers\Modules\Item`, and manages module enable, disable, and uninstall operations. Modules extend core functionality and can be installed per-company in a multi-tenant environment.

For information about the update system and subscription enforcement, see page 4.2.

Sources: [app/Traits/Modules.php:14-255](), [app/Http/Controllers/Modules/Item.php:18-236](), [app/Traits/SiteApi.php:12-82]()

## System Architecture

The module system integrates marketplace discovery with lifecycle management through several interconnected components, bridging controller actions, trait clients, jobs, and the underlying multi-tenant `Module` model.

### Architecture Diagram

```mermaid
graph TB
    subgraph "Controllers"
        ItemController["App\Http\Controllers\Modules\Item"]
    end
    
    subgraph "Traits"
        ModulesTrait["App\Traits\Modules"]
        SiteApiTrait["App\Traits\SiteApi"]
    end
    
    subgraph "Marketplace API"
        ApiServer["api.akaunting.com"]
    end
    
    subgraph "Installation Jobs"
        DownloadFile["App\Jobs\Install\DownloadFile"]
        UnzipFile["App\Jobs\Install\UnzipFile"]
        CopyFiles["App\Jobs\Install\CopyFiles"]
        InstallModule["App\Jobs\Install\InstallModule"]
        EnableModule["App\Jobs\Install\EnableModule"]
        DisableModule["App\Jobs\Install\DisableModule"]
        UninstallModule["App\Jobs\Install\UninstallModule"]
    end
    
    subgraph "Models"
        ModuleModel["App\Models\Module\Module"]
    end
    
    subgraph "Storage"
        TempStorage["storage/app/temp"]
        ModulesStorage["storage/app/modules"]
        ModulesDir["modules/"]
    end
    
    ItemController -->|"uses"| ModulesTrait
    ModulesTrait -->|"uses"| SiteApiTrait
    SiteApiTrait -->|"HTTP GET/POST"| ApiServer
    
    ItemController -->|"dispatch"| DownloadFile
    ItemController -->|"dispatch"| UnzipFile
    ItemController -->|"dispatch"| CopyFiles
    ItemController -->|"dispatch"| InstallModule
    ItemController -->|"dispatch"| EnableModule
    ItemController -->|"dispatch"| DisableModule
    ItemController -->|"dispatch"| UninstallModule
    
    DownloadFile -->|"stores to"| TempStorage
    UnzipFile -->|"extracts to"| ModulesStorage
    CopyFiles -->|"copies to"| ModulesDir
    InstallModule -->|"creates record"| ModuleModel
    EnableModule -->|"updates"| ModuleModel
    DisableModule -->|"updates"| ModuleModel
    UninstallModule -->|"deletes"| ModuleModel
    
    ModulesTrait -->|"queries"| ModuleModel
```

Sources: [app/Traits/Modules.php:14-255](), [app/Traits/SiteApi.php:12-82](), [app/Http/Controllers/Modules/Item.php:18-32]()

### Core Components

#### Modules Trait (`app/Traits/Modules.php`)

The `Modules` trait provides the primary interface for module operations:

| Method | Purpose | Cache Duration |
|--------|---------|----------------|
| `getModules()` | Fetch all modules from marketplace | 1 hour | [app/Traits/Modules.php:36-51]() |
| `getModule($alias)` | Fetch single module details | None | [app/Traits/Modules.php:54-59]() |
| `getInstalledModules()` | Get locally installed modules | 6 hours | [app/Traits/Modules.php:234-255]() |
| `moduleExists($alias)` | Check if module files exist | None | [app/Traits/Modules.php:406-413]() |
| `moduleIsEnabled($alias)` | Check module enabled status | None | [app/Traits/Modules.php:415-422]() |

#### SiteApi Trait (`app/Traits/SiteApi.php`)

Handles HTTP communication with `api.akaunting.com`:

- Base URI: `https://api.akaunting.com/` [app/Traits/SiteApi.php:14]()
- Authentication: Bearer token via `Info::getApiKey()` [app/Traits/SiteApi.php:21]()
- Headers: Includes `Akaunting` version, `Language`, and system `Information` [app/Traits/SiteApi.php:20-27]()
- Methods: `getResponse()`, `getResponseBody()`, `getResponseData()` [app/Traits/SiteApi.php:46-81]()

#### Item Controller (`app/Http/Controllers/Modules/Item.php`)

Manages HTTP endpoints for module operations:

| Method | Route | Permission | Action |
|--------|-------|------------|--------|
| `show($alias)` | `apps.app.show` | None | Display module details | [app/Http/Controllers/Modules/Item.php:41-77]() |
| `steps($request)` | `apps.steps` | `create-modules-item` | Return installation steps | [app/Http/Controllers/Modules/Item.php:86-131]() |
| `download($request)` | `apps.download` | `create-modules-item` | Download module | [app/Http/Controllers/Modules/Item.php:140-163]() |
| `unzip($request)` | `apps.unzip` | `create-modules-item` | Unzip module | [app/Http/Controllers/Modules/Item.php:172-195]() |
| `copy($request)` | `apps.copy` | `create-modules-item` | Copy files | [app/Http/Controllers/Modules/Item.php:204-229]() |
| `enable($alias)` | `apps.app.enable` | `update-modules-item` | Enable module | [app/Http/Controllers/Modules/Item.php:309-326]() |
| `disable($alias)` | `apps.app.disable` | `update-modules-item` | Disable module | [app/Http/Controllers/Modules/Item.php:328-345]() |
| `uninstall($alias)` | `apps.app.uninstall` | `delete-modules-item` | Uninstall module | [app/Http/Controllers/Modules/Item.php:290-307]() |

Sources: [app/Traits/Modules.php:36-255](), [app/Traits/SiteApi.php:12-82](), [app/Http/Controllers/Modules/Item.php:25-345]()

## Installation Pipeline

The installation follows a multi-step pipeline where each step is a separate HTTP request routed to `App\Http\Controllers\Modules\Item` methods that dispatch specific job classes.

### Installation Flow Diagram

```mermaid
sequenceDiagram
    participant Browser
    participant ItemCtrl as "App\Http\Controllers\Modules\Item"
    participant DownloadJob as "App\Jobs\Install\DownloadFile"
    participant UnzipJob as "App\Jobs\Install\UnzipFile"
    participant CopyJob as "App\Jobs\Install\CopyFiles"
    participant InstallJob as "App\Jobs\Install\InstallModule"
    participant Storage as "File System"
    participant DB as "App\Models\Module\Module"
    
    Browser->>ItemCtrl: POST /apps/steps
    ItemCtrl-->>Browser: JSON: [download, unzip, copy, install]
    
    Browser->>ItemCtrl: POST /apps/download
    ItemCtrl->>DownloadJob: dispatch(DownloadFile)
    DownloadJob->>Storage: Write to storage/app/temp/{alias}.zip
    DownloadJob-->>ItemCtrl: Return path
    ItemCtrl-->>Browser: JSON: {success, path}
    
    Browser->>ItemCtrl: POST /apps/unzip
    ItemCtrl->>UnzipJob: dispatch(UnzipFile)
    UnzipJob->>Storage: Extract to storage/app/modules/{alias}
    UnzipJob-->>ItemCtrl: Return path
    ItemCtrl-->>Browser: JSON: {success, path}
    
    Browser->>ItemCtrl: POST /apps/copy
    ItemCtrl->>CopyJob: dispatch(CopyFiles)
    CopyJob->>Storage: Mirror to modules/{alias}
    CopyJob->>ItemCtrl: event(App\Events\Module\Copied)
    ItemCtrl-->>Browser: JSON: {success, alias}
    
    Browser->>ItemCtrl: POST /apps/install
    ItemCtrl->>InstallJob: dispatch(InstallModule)
    InstallJob->>DB: Create Module record
    InstallJob-->>ItemCtrl: Return void
    ItemCtrl-->>Browser: JSON: {success, redirect}
```

Sources: [app/Http/Controllers/Modules/Item.php:85-236](), [app/Jobs/Install/DownloadFile.php](), [app/Jobs/Install/UnzipFile.php](), [app/Jobs/Install/CopyFiles.php](), [app/Jobs/Install/InstallModule.php]()

### Step Determination Logic

The `steps()` method in `App\Http\Controllers\Modules\Item` determines whether full download or re-installation is required [app/Http/Controllers/Modules/Item.php:86-131]():

```mermaid
flowchart TD
    Start["Item::steps()"] --> Check{"$this->moduleExists($alias)"}
    
    Check -->|Yes| OnlyInstall["Return 1 step:<br/>install"]
    Check -->|No| AllSteps["Return 4 steps:<br/>download, unzip,<br/>copy, install"]
    
    OnlyInstall --> Return["JSON response"]
    AllSteps --> Return
```

Sources: [app/Http/Controllers/Modules/Item.php:86-131]()

## Module Operations

### Enabling, Disabling, and Uninstalling

Modules can be managed individually per company using `App\Http\Controllers\Modules\Item` methods that invoke console commands wrapped in jobs.

- **Enable**: `Item::enable($alias)` dispatches `App\Jobs\Install\EnableModule` [app/Http/Controllers/Modules/Item.php:309-326]().
- **Disable**: `Item::disable($alias)` dispatches `App\Jobs\Install\DisableModule` [app/Http/Controllers/Modules/Item.php:328-345]().
- **Uninstall**: `Item::uninstall($alias)` dispatches `App\Jobs\Install\UninstallModule` [app/Http/Controllers/Modules/Item.php:290-307]().

Sources: [app/Http/Controllers/Modules/Item.php:290-345](), [app/Jobs/Install/EnableModule.php](), [app/Jobs/Install/DisableModule.php](), [app/Jobs/Install/UninstallModule.php]()

## Subscription Enforcement

Akaunting validates module subscriptions through `App\Utilities\Versions::latest($alias)` and `App\Utilities\Versions::enforceSubscriptionStatus()` [app/Utilities/Versions.php:72-247](). If a subscription expires or is canceled, automated enforcement dispatches disable or uninstall jobs across tenant companies.

Sources: [app/Traits/Modules.php:429-515](), [app/Utilities/Versions.php:72-247]()

## Marketplace API Integration

The `Modules` trait integrates with `api.akaunting.com` using `App\Traits\SiteApi` to query endpoints for items, releases, reviews, documentation, and categories, utilizing Laravel's `Cache` facade for 1-hour or 6-hour caching tiers [app/Traits/Modules.php:36-232](), [app/Traits/SiteApi.php:12-82]().

Sources: [app/Traits/Modules.php:36-232](), [app/Traits/SiteApi.php:12-82]()

---

# Page: Updates and Versioning

# Updates and Versioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Abstracts/Listeners/Update.php](app/Abstracts/Listeners/Update.php)
- [app/Console/Commands/FinishUpdate.php](app/Console/Commands/FinishUpdate.php)
- [app/Console/Commands/Update.php](app/Console/Commands/Update.php)
- [app/Http/Controllers/Install/Updates.php](app/Http/Controllers/Install/Updates.php)
- [app/Http/Controllers/Modules/Item.php](app/Http/Controllers/Modules/Item.php)
- [app/Http/Controllers/Modules/Tiles.php](app/Http/Controllers/Modules/Tiles.php)
- [app/Interfaces/Listener/ShouldUpdateAllCompanies.php](app/Interfaces/Listener/ShouldUpdateAllCompanies.php)
- [app/Jobs/Install/DisableModule.php](app/Jobs/Install/DisableModule.php)
- [app/Jobs/Install/DownloadModule.php](app/Jobs/Install/DownloadModule.php)
- [app/Jobs/Install/EnableModule.php](app/Jobs/Install/EnableModule.php)
- [app/Jobs/Install/FinishUpdate.php](app/Jobs/Install/FinishUpdate.php)
- [app/Jobs/Install/InstallModule.php](app/Jobs/Install/InstallModule.php)
- [app/Jobs/Install/UninstallModule.php](app/Jobs/Install/UninstallModule.php)
- [app/Listeners/Report/AddAccounts.php](app/Listeners/Report/AddAccounts.php)
- [app/Listeners/Report/AddBasis.php](app/Listeners/Report/AddBasis.php)
- [app/Listeners/Report/AddCustomers.php](app/Listeners/Report/AddCustomers.php)
- [app/Listeners/Report/AddDate.php](app/Listeners/Report/AddDate.php)
- [app/Listeners/Report/AddDiscount.php](app/Listeners/Report/AddDiscount.php)
- [app/Listeners/Report/AddExpenseCategories.php](app/Listeners/Report/AddExpenseCategories.php)
- [app/Listeners/Report/AddIncomeCategories.php](app/Listeners/Report/AddIncomeCategories.php)
- [app/Listeners/Report/AddIncomeExpenseCategories.php](app/Listeners/Report/AddIncomeExpenseCategories.php)
- [app/Listeners/Report/AddPeriod.php](app/Listeners/Report/AddPeriod.php)
- [app/Listeners/Report/AddSearchString.php](app/Listeners/Report/AddSearchString.php)
- [app/Listeners/Report/AddVendors.php](app/Listeners/Report/AddVendors.php)
- [app/Listeners/Update/V30/Version3013.php](app/Listeners/Update/V30/Version3013.php)
- [app/Listeners/Update/V30/Version3014.php](app/Listeners/Update/V30/Version3014.php)
- [app/Listeners/Update/V32/Version322.php](app/Listeners/Update/V32/Version322.php)
- [app/Providers/Event.php](app/Providers/Event.php)
- [app/Reports/DiscountSummary.php](app/Reports/DiscountSummary.php)
- [app/Traits/Modules.php](app/Traits/Modules.php)
- [app/Traits/Settings.php](app/Traits/Settings.php)
- [app/Traits/SiteApi.php](app/Traits/SiteApi.php)
- [app/Utilities/Info.php](app/Utilities/Info.php)
- [app/Utilities/Versions.php](app/Utilities/Versions.php)
- [config/version.php](config/version.php)
- [resources/views/components/reports/detail/table/header.blade.php](resources/views/components/reports/detail/table/header.blade.php)
- [resources/views/components/reports/filter.blade.php](resources/views/components/reports/filter.blade.php)
- [resources/views/install/updates/index.blade.php](resources/views/install/updates/index.blade.php)
- [resources/views/vendor/money/components/money.blade.php](resources/views/vendor/money/components/money.blade.php)
- [tests/Feature/Common/ReportsTest.php](tests/Feature/Common/ReportsTest.php)

</details>



## Purpose and Scope

This document covers the update and versioning system for both Akaunting core and modules. It explains how version information is stored via configuration (`config/version.php`), how the system checks for available updates through the marketplace API (`App\Utilities\Versions`), the multi-step update workflow (`App\Http\Controllers\Install\Updates`), how `FinishUpdate` manages multi-tenant migrations (`App\Jobs\Install\FinishUpdate`), and how per-version update listeners are wired (`App\Providers\Event`). For information about initial module setup, see [Module Management and Marketplace](#4.1).

---

## Core Version Configuration

Akaunting's core version information is defined in a static configuration file `config/version.php` that specifies the current product version and build status.

### Version Structure and Helpers

The version configuration uses semantic versioning metadata read by `version()` helper functions:

| Field | Purpose | Example Value |
|-------|---------|---------------|
| `name` | Product name | `"Akaunting"` |
| `code` | Release codename | `"Speed"` |
| `major` | Major version number | `"3"` |
| `minor` | Minor version number | `"2"` |
| `patch` | Patch version number | `"3"` |
| `build` | Build identifier | `""` |
| `status` | Release status | `"Stable"` |
| `date` | Release date | `"30-August-2026"` |
| `time` | Release time | `"18:00"` |
| `zone` | Time zone | `"GMT +3"` |

Sources: [config/version.php:1-25]()

---

## Version Checking System

The `App\Utilities\Versions` utility class manages version checking for both core and modules by communicating with the Akaunting site API via traits like `App\Traits\SiteApi`.

```mermaid
graph TB
    subgraph "Code Entity Space"
        Req["Versions::all()"]
        InfoUtil["Info::all()"]
        ApiTrait["SiteApi::getResponse()"]
        CacheLayer["Cache::remember()"]
        VerClass["Versions::getLatestVersion()"]
    end

    Req --> CacheLayer
    CacheLayer -->|Miss| InfoUtil
    InfoUtil --> ApiTrait
    ApiTrait --> VerClass
    VerClass --> CacheLayer
```

### Version Checking Flow

1. `App\Utilities\Versions::all()` checks the `versions` cache key with a 6-hour TTL [app/Utilities/Versions.php:83-86]().
2. System context is gathered using `App\Utilities\Info::all()` [app/Utilities/Info.php:15-43]().
3. Requests are sent to the marketplace API using `App\Traits\SiteApi::siteApiRequest()` with custom headers containing authorization keys and system version payload [app/Traits/SiteApi.php:16-44]().
4. Response objects are processed into `stdClass` version structures via `App\Utilities\Versions::getLatestVersion()` [app/Utilities/Versions.php:173-198]().

Sources: [app/Utilities/Versions.php:83-147](), [app/Traits/SiteApi.php:16-44](), [app/Utilities/Info.php:15-43]()

---

## Update Workflow

Updates follow a sequential multi-step pipeline coordinated by `App\Http\Controllers\Install\Updates` and executed through asynchronous or controller-dispatched jobs.

```mermaid
graph TD
    subgraph "Code Entity Space"
        Ctrl["App\Http\Controllers\Install\Updates::steps()"]
        Download["App\Jobs\Install\DownloadFile"]
        Unzip["App\Jobs\Install\UnzipFile"]
        Copy["App\Jobs\Install\CopyFiles"]
        Finish["App\Jobs\Install\FinishUpdate"]
        ConsoleRun["App\Utilities\Console::run()"]
    end

    Ctrl -->|Step 1| Download
    Download -->|Step 2| Unzip
    Unzip -->|Step 3| Copy
    Copy -->|Step 4| Finish
    Finish -->|Executes| ConsoleRun
```

### Update Steps and AJAX Endpoints

| Step | Action | Route | Job Class / Handler |
|------|--------|-------|---------------------|
| 1 | Download Archive | `route('updates.download')` | `App\Jobs\Install\DownloadFile` [app/Http/Controllers/Install/Updates.php:172-199]() |
| 2 | Extract Archive | `route('updates.unzip')` | `App\Jobs\Install\UnzipFile` [app/Http/Controllers/Install/Updates.php:208-235]() |
| 3 | Copy Files | `route('updates.copy')` | `App\Jobs\Install\CopyFiles` [app/Http/Controllers/Install/Updates.php:244-270]() |
| 4 | Finish Update | `route('updates.finish')` | `App\Jobs\Install\FinishUpdate` [app/Http/Controllers/Install/Updates.php:279-305]() |

Sources: [app/Http/Controllers/Install/Updates.php:121-163](), [app/Http/Controllers/Modules/Item.php:140-236]()

---

## FinishUpdate Job and Multi-Tenant Migration Logic

The `App\Jobs\Install\FinishUpdate` job orchestrates post-copy execution across tenants or companies. It determines listener scopes and drives artisan update finalization commands.

### Multi-Tenant Scope Determination

- **Core Updates**: Executed against the target company identifier context [app/Jobs/Install/FinishUpdate.php:72-76]().
- **Module Updates**: Inspected via `App\Jobs\Install\FinishUpdate::getListenerTypeOfModule()` to check whether update listeners implement `App\Interfaces\Listener\ShouldUpdateAllCompanies` [app/Jobs/Install/FinishUpdate.php:81-134]().
  - If `ShouldUpdateAllCompanies` is present, updates apply to all companies (`all`) [app/Jobs/Install/FinishUpdate.php:122-126]().
  - Otherwise, updates target the specific active company (`one`) or require no data migrations (`none`) [app/Jobs/Install/FinishUpdate.php:127-130]().

Sources: [app/Jobs/Install/FinishUpdate.php:1-135](), [app/Interfaces/Listener/ShouldUpdateAllCompanies.php:1-8]()

---

## Update Listeners and Version Wiring

Core version updates are registered as event listeners under `App\Providers\Event`. When the `App\Events\Install\UpdateFinished` event fires, historical and specific version listeners are triggered sequentially.

### Registered Version Listeners

`App\Providers\Event` binds update version migration classes to `App\Events\Install\UpdateFinished`:

```php
\App\Events\Install\UpdateFinished::class => [
    \App\Listeners\Update\CreateModuleUpdatedHistory::class,
    \App\Listeners\Module\UpdateExtraModules::class,
    \App\Listeners\Update\V30\Version300::class,
    \App\Listeners\Update\V30\Version303::class,
    // ... intermediate version listeners ...
    \App\Listeners\Update\V31\Version310::class,
    \App\Listeners\Update\V32\Version320::class,
    \App\Listeners\Update\V32\Version322::class,
],
```

Sources: [app/Providers/Event.php:15-38]()

---

## Changelog Retrieval

The `App\Utilities\Versions::changelog()` method fetches release notes from GitHub, filters out prereleases and historical versions using `version_compare()`, and converts release markdown bodies via `GrahamCampbell\Markdown\Facades\Markdown` [app/Utilities/Versions.php:19-70]().

Sources: [app/Utilities/Versions.php:19-70](), [resources/views/install/updates/index.blade.php:129-138]()

---

# Page: Module Scaffolding and Console Tooling

# Module Scaffolding and Console Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.gitignore](.gitignore)
- [.htaccess](.htaccess)
- [app/Abstracts/Commands/Module.php](app/Abstracts/Commands/Module.php)
- [app/Console/Commands/UninstallModule.php](app/Console/Commands/UninstallModule.php)
- [app/Console/Commands/UpdateAll.php](app/Console/Commands/UpdateAll.php)
- [app/Console/Stubs/Modules/component.stub](app/Console/Stubs/Modules/component.stub)
- [app/Console/Stubs/Modules/listeners/install.stub](app/Console/Stubs/Modules/listeners/install.stub)
- [app/Console/Stubs/Modules/providers/event.stub](app/Console/Stubs/Modules/providers/event.stub)
- [app/Console/Stubs/Modules/routes/admin.stub](app/Console/Stubs/Modules/routes/admin.stub)
- [app/Console/Stubs/Modules/routes/portal.stub](app/Console/Stubs/Modules/routes/portal.stub)
- [app/Console/Stubs/Modules/scaffold/provider.stub](app/Console/Stubs/Modules/scaffold/provider.stub)
- [app/Events/Install/UpdateCacheCleared.php](app/Events/Install/UpdateCacheCleared.php)
- [app/Events/Module/Copied.php](app/Events/Module/Copied.php)
- [app/Events/Module/Uninstalled.php](app/Events/Module/Uninstalled.php)
- [app/Http/Kernel.php](app/Http/Kernel.php)
- [app/Listeners/Module/ClearCache.php](app/Listeners/Module/ClearCache.php)
- [app/Listeners/Module/FinishInstallation.php](app/Listeners/Module/FinishInstallation.php)
- [app/Listeners/Update/CreateModuleUpdatedHistory.php](app/Listeners/Update/CreateModuleUpdatedHistory.php)
- [app/Models/Module/ModuleHistory.php](app/Models/Module/ModuleHistory.php)
- [app/Providers/Macro.php](app/Providers/Macro.php)
- [app/Providers/Route.php](app/Providers/Route.php)
- [app/Utilities/Console.php](app/Utilities/Console.php)
- [app/Utilities/ModuleActivator.php](app/Utilities/ModuleActivator.php)
- [artisan](artisan)
- [bootstrap/app.php](bootstrap/app.php)
- [bootstrap/autoload.php](bootstrap/autoload.php)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [config/app.php](config/app.php)
- [config/ide-helper.php](config/ide-helper.php)
- [config/module.php](config/module.php)
- [index.php](index.php)
- [modules/.gitkeep](modules/.gitkeep)
- [nginx.example.com.conf](nginx.example.com.conf)
- [overrides/Illuminate/View/Concerns/ManagesStacks.php](overrides/Illuminate/View/Concerns/ManagesStacks.php)
- [overrides/akaunting/laravel-module/Commands/DeleteCommand.php](overrides/akaunting/laravel-module/Commands/DeleteCommand.php)
- [overrides/akaunting/laravel-module/Commands/DisableCommand.php](overrides/akaunting/laravel-module/Commands/DisableCommand.php)
- [overrides/akaunting/laravel-module/Commands/EnableCommand.php](overrides/akaunting/laravel-module/Commands/EnableCommand.php)
- [overrides/akaunting/laravel-module/Commands/InstallCommand.php](overrides/akaunting/laravel-module/Commands/InstallCommand.php)
- [routes/web.php](routes/web.php)

</details>



## Purpose and Scope
This section details the module scaffolding architecture, stub generation rules, artisan command tooling, console execution utilities, and the mechanism for overriding third-party vendor packages via the `overrides/` directory within Akaunting.

---

## Configuration and Module Paths (`config/module.php`)

The module system is heavily configured via `config/module.php`, which governs namespace declarations, stub paths, active file mappings, and generator toggles [config/module.php:1-128](). 

The configuration array specifies where modules are stored, how their assets are published, and which component folders are dynamically generated upon scaffolding a new module.

```php
return [
    'namespace' => 'Modules',
    'paths' => [
        'modules' => base_path(env('MODULE_PATHS_MODULES', 'modules')),
        'assets' => public_path(env('MODULE_PATHS_ASSETS', 'modules')),
        'migration' => base_path(env('MODULE_PATHS_MIGRATION', 'database/migrations')),
    ],
];
```

### Generator Directory Mappings
Under `config/module.php`, the `generator` key dictates which subdirectories are created inside a new module and whether generation is enabled for them [config/module.php:100-128]():

| Generator Key | Target Subdirectory | Default Status |
| :--- | :--- | :--- |
| `command` | `Console` | Enabled (`true`) [config/module.php:102-102]() |
| `migration` | `Database/Migrations` | Enabled (`true`) [config/module.php:103-103]() |
| `seeder` | `Database/Seeds` | Enabled (`true`) [config/module.php:104-104]() |
| `factory` | `Database/Factories` | Enabled (`true`) [config/module.php:105-105]() |
| `model` | `Models` | Enabled (`true`) [config/module.php:106-106]() |
| `controller` | `Http/Controllers` | Enabled (`true`) [config/module.php:107-107]() |
| `request` | `Http/Requests` | Enabled (`true`) [config/module.php:109-109]() |
| `provider` | `Providers` | Enabled (`true`) [config/module.php:110-110]() |
| `lang` | `Resources/lang/en-GB` | Enabled (`true`) [config/module.php:113-113]() |
| `view` | `Resources/views` | Enabled (`true`) [config/module.php:114-114]() |
| `listener` | `Listeners` | Enabled (`true`) [config/module.php:118-118]() |
| `job` | `Jobs` | Enabled (`true`) [config/module.php:121-121]() |
| `route` | `Routes` | Enabled (`true`) [config/module.php:124-124]() |

Sources: `[config/module.php:1-128]()`

---

## Module Stubs and Artisan Generators

When running generator commands, Akaunting reads stub templates from `app/Console/Stubs/Modules` as defined in `config/module.php` [config/module.php:23-38](). 

### Stub File Mapping
The stub definitions specify source-to-destination mappings and token replacements:

- **Listeners**: `listeners/install` maps to `Listeners/FinishInstallation.php` [config/module.php:27-27]()
- **Providers**: `providers/event` maps to `Providers/Event.php` [config/module.php:28-28]()
- **Routes**: `routes/admin` and `routes/portal` map to `Routes/admin.php` and `Routes/portal.php` [config/module.php:29-30]()
- **Localization**: `lang/general` maps to `Resources/lang/en-GB/general.php` [config/module.php:31-31]()
- **Views**: `views/index` maps to `Resources/views/index.blade.php` [config/module.php:32-32]()
- **Assets & Build**: `composer.json`, `webpack.mix.js`, and `package.json` [config/module.php:33-37]()

### Replacement Tokens
String replacements such as `ALIAS`, `STUDLY_NAME`, `LOWER_NAME`, and `MODULE_NAMESPACE` are dynamically swapped during scaffolding based on the `replacements` configuration block [config/module.php:39-56]().

```mermaid
graph TD
    A["ArtisanCommand"] -->|"reads config"| B["ConfigModule"["config/module.php"]]
    B -->|"locates stubs"| C["StubFiles"["app/Console/Stubs/Modules/"]]
    C -->|"applies replacements"| D["ScaffoldedModule"["modules/"]]
    D -->|"activates via"| E["ModuleActivator"["app/Utilities/ModuleActivator.php"]]
```
Sources: `[config/module.php:23-58]()`, `[app/Utilities/ModuleActivator.php:1-179]()`

---

## Console Execution Utility (`App\Utilities\Console`)

Akaunting provides a dedicated `App\Utilities\Console` helper class to execute shell and Artisan commands programmatically, capture outputs, log executions, and filter out non-critical error strings [app/Utilities/Console.php:10-56]().

### Implementation Details
The `run` method wraps Symfony's `Process` component, executing shell commands relative to the base application path [app/Utilities/Console.php:12-36]().

```php
namespace App\Utilities;

use Illuminate\Console\Application;
use Illuminate\Support\Str;
use Symfony\Component\Process\Process;
use Throwable;

class Console
{
    public static function run($string, $timeout = 0)
    {
        $command = Application::formatCommandString($string);

        logger('Console command:: ' . $command);

        try {
            $process = Process::fromShellCommandline($command, base_path());
            $process->setTimeout($timeout);

            $process->mustRun();

            $output = $process->getOutput();

            if (static::isValidOutput($output)) {
                return true;
            }
        } catch (Throwable $e) {
            $output = $e->getMessage();
        }

        logger('Console output:: ' . $output);

        return static::formatOutput($output);
    }
    // ...
}
```

### Output Validation and Formatting
- `isValidOutput($output)`: Evaluates whether the process output contains benign strings or known non-blocking warnings (such as JSON content-type headers or CSRF mismatches) [app/Utilities/Console.php:47-55]().
- `formatOutput($output)`: Sanitizes terminal responses by converting newlines to HTML breaks, stripping quotes, and removing control characters [app/Utilities/Console.php:38-45]().

```mermaid
graph TD
    A["CallerCode"] -->|"invokes"| B["ConsoleRun"["App\\Utilities\\Console::run"]]
    B -->|"executes via"| C["Process"["Symfony\\Component\\Process\\Process"]]
    C -->|"returns output"| D["ConsoleFormat"["App\\Utilities\\Console::formatOutput"]]
    D -->|"validates via"| E["ConsoleValidate"["App\\Utilities\\Console::isValidOutput"]]
```
Sources: `[app/Utilities/Console.php:10-56]()`

---

## Vendor Package Overrides (`overrides/`)

To customize or patch third-party package behaviors without modifying files directly inside the `vendor/` directory, Akaunting leverages a robust override pattern defined in `composer.json` [composer.json:100-123]().

### Autoloading Replacements
The root `composer.json` redirects PSR-4 namespaces to point directly to local override folders inside `overrides/`, while excluding the corresponding original classes from the classmap [composer.json:100-123]().

```json
"autoload": {
    "psr-4": {
        "App\\": ["app/"],
        "Akaunting\\Module\\Commands\\": "overrides/akaunting/laravel-module/Commands/",
        "Database\\Factories\\": "database/factories/",
        "Database\\Seeds\\": "database/seeds/",
        "Illuminate\\Translation\\": "overrides/Illuminate/Translation/",
        "Illuminate\\View\\Concerns\\": "overrides/Illuminate/View/Concerns/",
        "Livewire\\": "overrides/livewire/livewire/",
        "Maatwebsite\\Excel\\": "overrides/maatwebsite/excel/",
        "Modules\\": "modules/",
        "Symfony\\Component\\Process\\": "overrides/symfony/process/"
    },
    "exclude-from-classmap": [
        "vendor/akaunting/laravel-module/src/Commands/DeleteCommand.php",
        "vendor/akaunting/laravel-module/src/Commands/DisableCommand.php",
        "vendor/akaunting/laravel-module/src/Commands/EnableCommand.php",
        "vendor/akaunting/laravel-module/src/Commands/InstallCommand.php",
        "vendor/laravel/framework/src/Illuminate/Translation/MessageSelector.php",
        "vendor/laravel/framework/src/Illuminate/View/Concerns/ManagesStacks.php",
        "vendor/livewire/livewire/src/Mechanisms/HandleRequests/HandleRequests.php",
        "vendor/maatwebsite/excel/src/Fakes/ExcelFake.php",
        "vendor/maatwebsite/excel/src/QueuedWriter.php",
        "vendor/symfony/process/PhpExecutableFinder.php"
    ]
}
```

### Key Override Targets
- **Module Commands**: Overrides `akaunting/laravel-module` delete, disable, enable, and install commands [composer.json:102]().
- **Framework Components**: Overrides parts of `Illuminate\Translation` and `Illuminate\View\Concerns` [composer.json:105-106]().
- **Livewire & Excel**: Customizes request handling and export fakes for `livewire/livewire` and `maatwebsite/excel` [composer.json:107-108]().

Sources: `[composer.json:100-123]()`

---

# Page: Banking and Financial Management

# Banking and Financial Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Http/Controllers/Banking/Accounts.php](app/Http/Controllers/Banking/Accounts.php)
- [app/Http/Controllers/Settings/Currencies.php](app/Http/Controllers/Settings/Currencies.php)
- [app/Http/Controllers/Settings/Taxes.php](app/Http/Controllers/Settings/Taxes.php)
- [app/Models/Banking/Account.php](app/Models/Banking/Account.php)
- [app/Models/Banking/Transaction.php](app/Models/Banking/Transaction.php)
- [app/Models/Common/Contact.php](app/Models/Common/Contact.php)
- [app/Models/Document/Document.php](app/Models/Document/Document.php)
- [app/Models/Setting/Currency.php](app/Models/Setting/Currency.php)
- [app/Models/Setting/Tax.php](app/Models/Setting/Tax.php)
- [app/Traits/Transactions.php](app/Traits/Transactions.php)
- [resources/assets/js/views/banking/accounts.js](resources/assets/js/views/banking/accounts.js)
- [resources/assets/js/views/settings/currencies.js](resources/assets/js/views/settings/currencies.js)
- [resources/assets/js/views/settings/taxes.js](resources/assets/js/views/settings/taxes.js)
- [resources/lang/en-GB/accounts.php](resources/lang/en-GB/accounts.php)
- [resources/lang/en-GB/categories.php](resources/lang/en-GB/categories.php)
- [resources/lang/en-GB/messages.php](resources/lang/en-GB/messages.php)
- [resources/lang/en-GB/taxes.php](resources/lang/en-GB/taxes.php)
- [resources/views/banking/accounts/show.blade.php](resources/views/banking/accounts/show.blade.php)
- [resources/views/banking/recurring_transactions/show.blade.php](resources/views/banking/recurring_transactions/show.blade.php)
- [resources/views/components/documents/show/more-buttons.blade.php](resources/views/components/documents/show/more-buttons.blade.php)
- [resources/views/components/transactions/show/buttons.blade.php](resources/views/components/transactions/show/buttons.blade.php)
- [resources/views/components/transactions/show/more-buttons.blade.php](resources/views/components/transactions/show/more-buttons.blade.php)
- [resources/views/purchases/recurring_bills/show.blade.php](resources/views/purchases/recurring_bills/show.blade.php)
- [resources/views/sales/recurring_invoices/show.blade.php](resources/views/sales/recurring_invoices/show.blade.php)
- [resources/views/settings/currencies/create.blade.php](resources/views/settings/currencies/create.blade.php)
- [resources/views/settings/currencies/edit.blade.php](resources/views/settings/currencies/edit.blade.php)
- [resources/views/settings/taxes/create.blade.php](resources/views/settings/taxes/create.blade.php)
- [resources/views/settings/taxes/edit.blade.php](resources/views/settings/taxes/edit.blade.php)

</details>



## Purpose and Scope

The Banking and Financial Management system in Akaunting provides high-level tools for tracking financial accounts, processing income and expense transactions, executing account transfers, reconciling statements, and handling multi-currency conversions. 

As a parent page, this document provides a high-level overview of the banking subsystem. For deep technical details, implementation specifics, and form workflows, please refer to the child pages:
- [Transaction Management](#5.1)
- [Transfer Management and Controllers](#5.2)
- [Accounts, Reconciliation, and Currencies](#5.3)

Sources:
- [app/Models/Banking/Account.php:11-235]()
- [app/Models/Banking/Transaction.php:18-30]()

## Banking Subsystem Architecture

The banking subsystem centers around financial `Account` entities, which accumulate money movements via `Transaction` models and `Transfer` pairings. These entities interact with `Currency` definitions and link to external `Document` records (such as invoices and bills) for payment tracking.

```mermaid
flowchart TB
    subgraph CodeEntitySpace["Code Entity Space"]
        Account["App\\Models\\Banking\\Account"]
        Transaction["App\\Models\\Banking\\Transaction"]
        Transfer["App\\Models\\Banking\\Transfer"]
        Currency["App\\Models\\Setting\\Currency"]
        Document["App\\Models\\Document\\Document"]
        Controller["App\\Http\\Controllers\\Banking\\Accounts"]
    end

    Controller -->|"manages"| Account
    Account -->|"hasMany"| Transaction
    Account -->|"uses"| Currency
    Transaction -->|"links via document_id"| Document
    Transfer -->|"contains l/r transactions"| Transaction
```
Sources:
- [app/Models/Banking/Account.php:49-67]()
- [app/Models/Banking/Transaction.php:38-57]()
- [app/Http/Controllers/Banking/Accounts.php:17-178]()

## Transaction Management

Transactions represent individual financial movements, encompassing standard incomes, expenses, splits, transfers, and recurring schedules. The `Transaction` model defines eight distinct core types and handles integration with taxes and documents.

For a comprehensive breakdown of the `Transaction` model, its eight transaction variants, document-transaction linkage for payments, `TransactionTax` mechanics, split transactions, and recurring templates, see [Transaction Management](#5.1).

Sources:
- [app/Models/Banking/Transaction.php:18-30]()
- [app/Traits/Transactions.php:10-123]()

## Transfer Management and Controllers

Transfers allow users to move funds between different accounts. The system models a transfer as a paired set of transactions (`expense-transfer` and `income-transfer`) coordinated through the `Transfer` model and handled by dedicated banking controllers and routes.

For details on transfer workflows, multi-currency transfer calculations, controller patterns, and banking routes, see [Transfer Management and Controllers](#5.2).

Sources:
- [app/Models/Banking/Transfer.php]()
- [app/Http/Controllers/Banking/Accounts.php:17-112]()

## Accounts, Reconciliation, and Currencies

Bank and cash accounts maintain balances derived from opening balances and associated transactions. Reconciliations allow users to match system records against bank statements, while the currency system manages exchange rates and formatting rules across all financial calculations.

For details on account balance calculations, the reconciliation workflow view, and currency conversion helpers, see [Accounts, Reconciliation, and Currencies](#5.3).

Sources:
- [app/Models/Banking/Account.php:123-147]()
- [app/Models/Setting/Currency.php:11-46]()

---

# Page: Transaction Management

# Transaction Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Events/Banking/TransactionSplitted.php](app/Events/Banking/TransactionSplitted.php)
- [app/Events/Banking/TransactionSplitting.php](app/Events/Banking/TransactionSplitting.php)
- [app/Http/Controllers/Banking/RecurringTransactions.php](app/Http/Controllers/Banking/RecurringTransactions.php)
- [app/Http/Controllers/Modals/DocumentTransactions.php](app/Http/Controllers/Modals/DocumentTransactions.php)
- [app/Http/Controllers/Purchases/RecurringBills.php](app/Http/Controllers/Purchases/RecurringBills.php)
- [app/Http/Controllers/Sales/RecurringInvoices.php](app/Http/Controllers/Sales/RecurringInvoices.php)
- [app/Jobs/Auth/CreateUser.php](app/Jobs/Auth/CreateUser.php)
- [app/Jobs/Auth/UpdateUser.php](app/Jobs/Auth/UpdateUser.php)
- [app/Jobs/Banking/CreateBankingDocumentTransaction.php](app/Jobs/Banking/CreateBankingDocumentTransaction.php)
- [app/Jobs/Banking/CreateTransaction.php](app/Jobs/Banking/CreateTransaction.php)
- [app/Jobs/Banking/MatchBankingDocumentTransaction.php](app/Jobs/Banking/MatchBankingDocumentTransaction.php)
- [app/Jobs/Banking/SplitTransaction.php](app/Jobs/Banking/SplitTransaction.php)
- [app/Jobs/Banking/UpdateBankingDocumentTransaction.php](app/Jobs/Banking/UpdateBankingDocumentTransaction.php)
- [app/Jobs/Banking/UpdateTransaction.php](app/Jobs/Banking/UpdateTransaction.php)
- [app/Jobs/Common/CreateItem.php](app/Jobs/Common/CreateItem.php)
- [app/Jobs/Common/CreateReport.php](app/Jobs/Common/CreateReport.php)
- [app/Jobs/Common/UpdateItem.php](app/Jobs/Common/UpdateItem.php)
- [app/Jobs/Common/UpdateReport.php](app/Jobs/Common/UpdateReport.php)
- [app/Jobs/Document/CreateDocument.php](app/Jobs/Document/CreateDocument.php)
- [app/Jobs/Document/UpdateDocument.php](app/Jobs/Document/UpdateDocument.php)
- [app/Models/Banking/Transaction.php](app/Models/Banking/Transaction.php)
- [app/Models/Banking/Transfer.php](app/Models/Banking/Transfer.php)
- [app/Models/Common/Contact.php](app/Models/Common/Contact.php)
- [app/Models/Document/Document.php](app/Models/Document/Document.php)
- [app/Traits/Currencies.php](app/Traits/Currencies.php)
- [app/Traits/Transactions.php](app/Traits/Transactions.php)
- [resources/assets/js/plugins/money.js](resources/assets/js/plugins/money.js)
- [resources/lang/en-GB/transactions.php](resources/lang/en-GB/transactions.php)
- [resources/lang/en-GB/transfers.php](resources/lang/en-GB/transfers.php)
- [resources/views/banking/recurring_transactions/show.blade.php](resources/views/banking/recurring_transactions/show.blade.php)
- [resources/views/components/documents/show/get-paid.blade.php](resources/views/components/documents/show/get-paid.blade.php)
- [resources/views/components/documents/show/make-payment.blade.php](resources/views/components/documents/show/make-payment.blade.php)
- [resources/views/components/documents/show/more-buttons.blade.php](resources/views/components/documents/show/more-buttons.blade.php)
- [resources/views/components/form/accordion/head.blade.php](resources/views/components/form/accordion/head.blade.php)
- [resources/views/components/form/section/head.blade.php](resources/views/components/form/section/head.blade.php)
- [resources/views/components/show/accordion/head.blade.php](resources/views/components/show/accordion/head.blade.php)
- [resources/views/components/transactions/show/attachment.blade.php](resources/views/components/transactions/show/attachment.blade.php)
- [resources/views/components/transactions/show/buttons.blade.php](resources/views/components/transactions/show/buttons.blade.php)
- [resources/views/components/transactions/show/children.blade.php](resources/views/components/transactions/show/children.blade.php)
- [resources/views/components/transactions/show/content.blade.php](resources/views/components/transactions/show/content.blade.php)
- [resources/views/components/transactions/show/create.blade.php](resources/views/components/transactions/show/create.blade.php)
- [resources/views/components/transactions/show/more-buttons.blade.php](resources/views/components/transactions/show/more-buttons.blade.php)
- [resources/views/components/transactions/show/schedule.blade.php](resources/views/components/transactions/show/schedule.blade.php)
- [resources/views/components/transactions/show/transfer.blade.php](resources/views/components/transactions/show/transfer.blade.php)
- [resources/views/components/transfers/show/attachment.blade.php](resources/views/components/transfers/show/attachment.blade.php)
- [resources/views/components/transfers/show/create.blade.php](resources/views/components/transfers/show/create.blade.php)
- [resources/views/components/transfers/show/transactions.blade.php](resources/views/components/transfers/show/transactions.blade.php)
- [resources/views/components/widgets/header.blade.php](resources/views/components/widgets/header.blade.php)
- [resources/views/modals/documents/payment.blade.php](resources/views/modals/documents/payment.blade.php)
- [resources/views/purchases/recurring_bills/show.blade.php](resources/views/purchases/recurring_bills/show.blade.php)
- [resources/views/sales/recurring_invoices/show.blade.php](resources/views/sales/recurring_invoices/show.blade.php)
- [tests/Feature/Banking/DocumentTransactionsTest.php](tests/Feature/Banking/DocumentTransactionsTest.php)
- [tests/Feature/Banking/SplitTransactionTest.php](tests/Feature/Banking/SplitTransactionTest.php)

</details>



## Purpose and Scope

This document details the transaction management subsystem in Akaunting (`App\Models\Banking\Transaction`), which handles all financial movements including income, expenses, and transfers between accounts. Transactions serve as core banking records and link to documents (`App\Models\Document\Document`) as payment records via `document_id`. This page covers the `Transaction` model, its 8 transaction type variants, payment processing jobs (`CreateBankingDocumentTransaction`, `UpdateBankingDocumentTransaction`), modal handling (`App\Http\Controllers\Modals\DocumentTransactions`), tax handling via `TransactionTax`, recurring transaction templates, and multi-currency conversions using `App\Traits\Currencies`.

Sources: [app/Models/Banking/Transaction.php:18-30](), [app/Models/Document/Document.php:22-68]()

---

## Transaction Model Overview

The `Transaction` model ([app/Models/Banking/Transaction.php:18-30]()) represents all financial movements in Akaunting. Each transaction belongs to a company (multi-tenant tenant root), links to an account (`App\Models\Banking\Account`), and optionally references a contact (`App\Models\Common\Contact`), category (`App\Models\Setting\Category`), document, or recurring template.

### Core Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `type` | string | One of 8 transaction type constants |
| `number` | string | Auto-generated transaction number |
| `account_id` | integer | Bank account where transaction occurs |
| `paid_at` | datetime | Transaction date/time |
| `amount` | double | Transaction amount in `currency_code` |
| `currency_code` | string | Currency code (e.g., USD, EUR) |
| `currency_rate` | double | Exchange rate at transaction time |
| `document_id` | integer | Optional link to invoice/bill being paid |
| `contact_id` | integer | Customer/vendor/employee involved |
| `category_id` | integer | Transaction category (income/expense) |
| `payment_method` | string | Payment method (cash, bank transfer, etc.) |
| `reference` | string | External reference number |
| `parent_id` | integer | Parent transaction for recurring templates |
| `split_id` | integer | Parent transaction for split transactions |

Sources: [app/Models/Banking/Transaction.php:38-57]()

---

## Transaction Types

Akaunting defines 8 distinct transaction types through constants inside `Transaction`, organized into income and expense categories with transfer, split, and recurring variants [app/Models/Banking/Transaction.php:22-29]().

```mermaid
graph TB
    subgraph "Code Entity Space: Income Variants"
        INCOME["Transaction::INCOME_TYPE"]
        INCOME_TRANSFER["Transaction::INCOME_TRANSFER_TYPE"]
        INCOME_SPLIT["Transaction::INCOME_SPLIT_TYPE"]
        INCOME_RECURRING["Transaction::INCOME_RECURRING_TYPE"]
    end
    
    subgraph "Code Entity Space: Expense Variants"
        EXPENSE["Transaction::EXPENSE_TYPE"]
        EXPENSE_TRANSFER["Transaction::EXPENSE_TRANSFER_TYPE"]
        EXPENSE_SPLIT["Transaction::EXPENSE_SPLIT_TYPE"]
        EXPENSE_RECURRING["Transaction::EXPENSE_RECURRING_TYPE"]
    end
    
    INCOME_RECURRING -->|"generates"| INCOME
    EXPENSE_RECURRING -->|"generates"| EXPENSE
    
    INCOME_TRANSFER -.->|"paired with"| EXPENSE_TRANSFER
    
    INCOME -->|"split into"| INCOME_SPLIT
    EXPENSE -->|"split into"| EXPENSE_SPLIT
```
Sources: [app/Models/Banking/Transaction.php:22-29]()

**Transaction Type Matrix**

| Type Constant | Value | Purpose |
|---------------|-------|---------|
| `INCOME_TYPE` | `income` | Standard income transaction (sales, payments received) |
| `INCOME_TRANSFER_TYPE` | `income-transfer` | Destination side of account transfer |
| `INCOME_SPLIT_TYPE` | `income-split` | Individual line item in split income |
| `INCOME_RECURRING_TYPE` | `income-recurring` | Template for recurring income |
| `EXPENSE_TYPE` | `expense` | Standard expense transaction (purchases, payments made) |
| `EXPENSE_TRANSFER_TYPE` | `expense-transfer` | Source side of account transfer |
| `EXPENSE_SPLIT_TYPE` | `expense-split` | Individual line item in split expense |
| `EXPENSE_RECURRING_TYPE` | `expense-recurring` | Template for recurring expense |

Sources: [app/Models/Banking/Transaction.php:22-29]()

---

## Data Model and Relationships

```mermaid
graph TB
    Transaction["App\Models\Banking\Transaction"]
    Account["App\Models\Banking\Account"]
    Contact["App\Models\Common\Contact"]
    Category["App\Models\Setting\Category"]
    Currency["App\Models\Setting\Currency"]
    Document["App\Models\Document\Document"]
    TransactionTax["App\Models\Banking\TransactionTax"]
    Transfer["App\Models\Banking\Transfer"]
    Recurring["App\Models\Common\Recurring"]
    
    Transaction -->|"account()"| Account
    Transaction -->|"contact()"| Contact
    Transaction -->|"category()"| Category
    Transaction -->|"currency()"| Currency
    Transaction -->|"document() / invoice() / bill()"| Document
    Transaction -->|"taxes()"| TransactionTax
    Transaction -->|"recurring()"| Recurring
    Transaction -->|"transfer()"| Transfer
    Transaction -->|"splits()"| Transaction
    
    Account -->|"currency_code"| Currency
    Contact -->|"currency_code"| Currency
    Document -->|"transactions()"| Transaction
```
Sources: [app/Models/Banking/Transaction.php:106-182](), [app/Models/Document/Document.php:128-179]()

### Key Relationships

* **`account()`**: Links to `App\Models\Banking\Account` [app/Models/Banking/Transaction.php:106-109]().
* **`contact()`**: Links to `App\Models\Common\Contact` [app/Models/Banking/Transaction.php:126-129]().
* **`document()` / `invoice()` / `bill()`**: Links to `App\Models\Document\Document` [app/Models/Banking/Transaction.php:136-144]().
* **`category()`**: Links to `App\Models\Setting\Category` [app/Models/Banking/Transaction.php:116-119]().
* **`taxes()`**: Has many `App\Models\Banking\TransactionTax` [app/Models/Banking/Transaction.php:179-182]().
* **`recurring()`**: Morph one relationship to `App\Models\Common\Recurring` [app/Models/Banking/Transaction.php:151-154]().

Sources: [app/Models/Banking/Transaction.php:106-182]()

---

## Transaction-Document Linkage and Payment Processing

Transactions link to documents (`Document`) through `document_id`. Payments against invoices and bills are handled via modal controllers like `App\Http\Controllers\Modals\DocumentTransactions` and processed by dedicated jobs such as `App\Jobs\Banking\CreateBankingDocumentTransaction` and `App\Jobs\Banking\UpdateBankingDocumentTransaction`.

### Payment Flow and Code Execution Architecture

```mermaid
sequenceDiagram
    participant User
    participant DocumentTransactionsModal as DocumentTransactions (Controller)
    participant CreateJob as CreateBankingDocumentTransaction (Job)
    participant CreateTxJob as CreateTransaction (Job)
    participant DocumentModel as Document (Model)

    User->>DocumentTransactionsModal: POST /modals/documents/{document}/transactions
    DocumentTransactionsModal->>CreateJob: dispatch(new CreateBankingDocumentTransaction($document, $request))
    CreateJob->>CreateJob: prepareRequest() & checkAmount()
    CreateJob->>CreateTxJob: dispatch(new CreateTransaction($request))
    CreateTxJob-->>CreateJob: returns Transaction instance
    CreateJob->>DocumentModel: save() with updated status (paid/partial)
    CreateJob->>DocumentModel: dispatch(new CreateDocumentHistory(...))
    CreateJob-->>DocumentTransactionsModal: JSON Response with success
```
Sources: [app/Http/Controllers/Modals/DocumentTransactions.php:162-179](), [app/Jobs/Banking/CreateBankingDocumentTransaction.php:30-49]()

### Payment Creation & Overpayment Validation

The `CreateBankingDocumentTransaction` job prepares default attributes (such as `company_id`, `paid_at`, `currency_rate`, `account_id`, `payment_method`) if omitted [app/Jobs/Banking/CreateBankingDocumentTransaction.php:51-72]() and enforces precision-safe amount comparisons using `bcmath` (`bccomp`) [app/Jobs/Banking/CreateBankingDocumentTransaction.php:74-122](). If a payment exceeds the remaining document balance, an overpayment exception is thrown [app/Jobs/Banking/CreateBankingDocumentTransaction.php:100-117]().

Similarly, `UpdateBankingDocumentTransaction` adjusts the document paid amount calculation by subtracting the existing transaction amount before re-validating against the total document balance [app/Jobs/Banking/UpdateBankingDocumentTransaction.php:31-119]().

Sources: [app/Jobs/Banking/CreateBankingDocumentTransaction.php:51-122](), [app/Jobs/Banking/UpdateBankingDocumentTransaction.php:31-119]()

---

## Tax Management

Transactions support line and transaction-level taxes through `TransactionTax`. 

* **Model Association**: `Transaction::taxes()` maps to `App\Models\Banking\TransactionTax` [app/Models/Banking/Transaction.php:179-182]().
* **Attributes**: Stores `transaction_id`, `tax_id`, `name`, and `amount`.

Sources: [app/Models/Banking/Transaction.php:179-182]()

---

## Recurring Transactions

Recurring transaction templates utilize the `*-recurring` type variants [app/Models/Banking/Transaction.php:25,29]() and link to the polymorphic `Recurring` model via `recurring()` [app/Models/Banking/Transaction.php:151-154](). 

* **Scopes**: `scopeIncomeRecurring` and `scopeExpenseRecurring` query active templates whose underlying `recurring` relation is not soft-deleted [app/Models/Banking/Transaction.php:208-230]().

Sources: [app/Models/Banking/Transaction.php:25-29](), [app/Models/Banking/Transaction.php:151-154](), [app/Models/Banking/Transaction.php:208-230]()

---

## Currency Handling

Transactions incorporate multi-currency capabilities via `App\Traits\Currencies` [app/Models/Banking/Transaction.php:8](), storing `currency_code` and `currency_rate` [app/Models/Banking/Transaction.php:45-46]() at creation time to preserve historical rates.

* **Conversion Methods**: `convert()`, `convertToDefault()`, `convertFromDefault()`, and `convertBetween()` allow cross-currency calculations [app/Traits/Currencies.php:9-54]().

Sources: [app/Models/Banking/Transaction.php:45-46](), [app/Traits/Currencies.php:9-54]()

---

# Page: Transfer Management and Controllers

# Transfer Management and Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Events/Banking/TransferCreated.php](app/Events/Banking/TransferCreated.php)
- [app/Events/Banking/TransferCreating.php](app/Events/Banking/TransferCreating.php)
- [app/Events/Banking/TransferDeleted.php](app/Events/Banking/TransferDeleted.php)
- [app/Events/Banking/TransferDeleting.php](app/Events/Banking/TransferDeleting.php)
- [app/Events/Banking/TransferUpdated.php](app/Events/Banking/TransferUpdated.php)
- [app/Events/Banking/TransferUpdating.php](app/Events/Banking/TransferUpdating.php)
- [app/Http/Controllers/Auth/Users.php](app/Http/Controllers/Auth/Users.php)
- [app/Http/Controllers/Banking/Reconciliations.php](app/Http/Controllers/Banking/Reconciliations.php)
- [app/Http/Controllers/Banking/Transactions.php](app/Http/Controllers/Banking/Transactions.php)
- [app/Http/Controllers/Banking/Transfers.php](app/Http/Controllers/Banking/Transfers.php)
- [app/Http/Controllers/Common/Contacts.php](app/Http/Controllers/Common/Contacts.php)
- [app/Http/Controllers/Common/Items.php](app/Http/Controllers/Common/Items.php)
- [app/Http/Controllers/Purchases/Bills.php](app/Http/Controllers/Purchases/Bills.php)
- [app/Http/Controllers/Purchases/Vendors.php](app/Http/Controllers/Purchases/Vendors.php)
- [app/Http/Controllers/Sales/Customers.php](app/Http/Controllers/Sales/Customers.php)
- [app/Http/Controllers/Sales/Invoices.php](app/Http/Controllers/Sales/Invoices.php)
- [app/Http/ViewComposers/DocumentRecurring.php](app/Http/ViewComposers/DocumentRecurring.php)
- [app/Jobs/Banking/CreateTransfer.php](app/Jobs/Banking/CreateTransfer.php)
- [app/Jobs/Banking/DeleteTransfer.php](app/Jobs/Banking/DeleteTransfer.php)
- [app/Jobs/Banking/UpdateTransfer.php](app/Jobs/Banking/UpdateTransfer.php)
- [app/View/Components/Documents/Form/RecurringMetadata.php](app/View/Components/Documents/Form/RecurringMetadata.php)
- [app/View/Components/Form/Group/PaymentTerm.php](app/View/Components/Form/Group/PaymentTerm.php)
- [public/css/print.css](public/css/print.css)
- [resources/assets/js/views/banking/transactions.js](resources/assets/js/views/banking/transactions.js)
- [resources/views/auth/users/show.blade.php](resources/views/auth/users/show.blade.php)
- [resources/views/banking/accounts/create.blade.php](resources/views/banking/accounts/create.blade.php)
- [resources/views/banking/accounts/edit.blade.php](resources/views/banking/accounts/edit.blade.php)
- [resources/views/banking/recurring_transactions/create.blade.php](resources/views/banking/recurring_transactions/create.blade.php)
- [resources/views/banking/recurring_transactions/edit.blade.php](resources/views/banking/recurring_transactions/edit.blade.php)
- [resources/views/banking/transactions/create.blade.php](resources/views/banking/transactions/create.blade.php)
- [resources/views/banking/transactions/edit.blade.php](resources/views/banking/transactions/edit.blade.php)
- [resources/views/banking/transfers/create.blade.php](resources/views/banking/transfers/create.blade.php)
- [resources/views/banking/transfers/edit.blade.php](resources/views/banking/transfers/edit.blade.php)
- [resources/views/banking/transfers/print_default.blade.php](resources/views/banking/transfers/print_default.blade.php)
- [resources/views/components/documents/form/recurring_metadata.blade.php](resources/views/components/documents/form/recurring_metadata.blade.php)
- [resources/views/components/documents/show/template.blade.php](resources/views/components/documents/show/template.blade.php)
- [resources/views/components/documents/template/classic.blade.php](resources/views/components/documents/template/classic.blade.php)
- [resources/views/components/documents/template/default.blade.php](resources/views/components/documents/template/default.blade.php)
- [resources/views/components/documents/template/line-item.blade.php](resources/views/components/documents/template/line-item.blade.php)
- [resources/views/components/documents/template/modern.blade.php](resources/views/components/documents/template/modern.blade.php)
- [resources/views/components/form/group/payment_term.blade.php](resources/views/components/form/group/payment_term.blade.php)
- [resources/views/components/transactions/show/template.blade.php](resources/views/components/transactions/show/template.blade.php)
- [resources/views/components/transactions/template/default.blade.php](resources/views/components/transactions/template/default.blade.php)
- [resources/views/components/transfers/show/content.blade.php](resources/views/components/transfers/show/content.blade.php)
- [resources/views/components/transfers/template/default.blade.php](resources/views/components/transfers/template/default.blade.php)
- [resources/views/components/transfers/template/second.blade.php](resources/views/components/transfers/template/second.blade.php)
- [resources/views/components/transfers/template/third.blade.php](resources/views/components/transfers/template/third.blade.php)
- [routes/admin.php](routes/admin.php)

</details>



## Purpose and Scope

This page documents the transfer system, which enables moving funds between accounts within Akaunting. It covers the transfer data model, create/edit forms, display templates, and the relationship between transfers and paired transactions. This page also explains shared patterns used by document and banking controllers (`App\Http\Controllers\Sales\Invoices`, `App\Http\Controllers\Purchases\Bills`, and `App\Http\Controllers\Banking\Transactions`).

For information about the `Transaction` model and transaction types, see [Transaction Management](#5.1). For information about document templates used by invoices and bills, see [Document Display and Print Templates](#2.3).

---

## Transfer System Architecture

Transfers in Akaunting represent the movement of money between two accounts owned by the same company. Each transfer creates two linked transactions: an expense transaction (withdrawal from the source account via `App\Jobs\Banking\CreateTransfer`) and an income transaction (deposit to the destination account).

```mermaid
graph TB
    subgraph "Code Entity Space"
        TransferModel["App\\Models\\Banking\\Transfer"]
        ExpenseTransaction["App\\Models\\Banking\\Transaction<br/>(type: expense)"]
        IncomeTransaction["App\\Models\\Banking\\Transaction<br/>(type: income)"]
        FromAccount["App\\Models\\Banking\\Account<br/>(from_account)"]
        ToAccount["App\\Models\\Banking\\Account<br/>(to_account)"]
        CreateJob["App\\Jobs\\Banking\\CreateTransfer"]
    end

    subgraph "Natural Language Space"
        TransferSys["Transfer System"]
    end

    TransferSys --> CreateJob
    CreateJob --> TransferModel
    TransferModel -->|"has one"| ExpenseTransaction
    TransferModel -->|"has one"| IncomeTransaction
    TransferModel -->|"belongs to"| FromAccount
    TransferModel -->|"belongs to"| ToAccount
    ExpenseTransaction -->|"account_id"| FromAccount
    IncomeTransaction -->|"account_id"| ToAccount
    ExpenseTransaction -.->|"paired via transfer_id"| IncomeTransaction
```

**Sources:** [resources/views/components/transfers/template/default.blade.php:1-273](), [resources/views/components/transfers/template/second.blade.php:64-154]()

---

## Transfer Data Model and Relationships

The `Transfer` model maintains relationships to both accounts and their paired transactions. Each transfer stores currency information and exchange rates for both accounts, enabling multi-currency transfers.

### Transfer Attributes

| Attribute | Description |
|-----------|-------------|
| `from_account_id` | Source account (`expense_account` relationship) |
| `to_account_id` | Destination account (`income_account` relationship) |
| `from_currency_code` | Currency code of source account |
| `to_currency_code` | Currency code of destination account |
| `from_account_rate` | Exchange rate for source account |
| `to_account_rate` | Exchange rate for destination account |
| `amount` | Transfer amount |
| `transferred_at` | Date of transfer |
| `description` | Transfer description |
| `payment_method` | Payment method code |
| `reference` | Reference number |

### Paired Transaction Creation Workflow

When a transfer is created via `App\Jobs\Banking\CreateTransfer`, the system generates two linked transactions:

```mermaid
graph LR
    subgraph "Execution Flow"
        Req["HTTP POST /transfers"] --> Job["App\\Jobs\\Banking\\CreateTransfer"]
        Job --> Val["Validate Request Data"]
        Val --> Exp["Create Expense Transaction<br/>account_id = from_account_id<br/>type = 'expense'"]
        Val --> Inc["Create Income Transaction<br/>account_id = to_account_id<br/>type = 'income'"]
        Exp --> Link["Link via transfer_id"]
        Inc --> Link
        Link --> Save["Save Transfer Record"]
    end
```

**Sources:** [app/Http/Controllers/Banking/Transfers.php]()

---

## Transfer Creation and Editing Forms

### Form Structure

Transfer forms use a two-section layout: **General** information and **Other** details. The forms dynamically handle currency exchange rates when accounts use different currencies.

#### General Section

The general section includes:
- `from_account_id` select dropdown
- `to_account_id` select dropdown
- Currency rate fields (displayed conditionally with `v-if="show_rate"`)
- `transferred_at` date picker
- `amount` money input with dynamic currency
- `description` textarea (optional)

#### Currency Rate Handling

When the selected accounts use different currencies, the form displays exchange rate fields using Vue.js directives to:
- Show/hide rate fields based on currency differences (`v-if="show_rate"`)
- Disable rate fields for the default currency (`v-disabled="form.from_currency_code == '{{ default_currency() }}'"`)
- Store currency codes in hidden fields (`v-model="form.from_currency_code"`)

#### Other Section

This section includes:
- `payment_method` selector (cash, bank_transfer, credit_card, etc.)
- `reference` text field (optional)
- File attachment upload
- Hidden `currency_code` and `currency_rate` fields

**Sources:** [resources/views/banking/transfers/create.blade.php:1-82](), [resources/views/banking/transfers/edit.blade.php:1-94]()

---

## Transfer Display Templates

Akaunting provides three transfer display templates: **default**, **second**, and **third**. Each template presents the same information with different layouts and visual hierarchy.

### Template Comparison

| Template | Layout | Primary Use Case |
|----------|--------|------------------|
| Default | Vertical stacked sections | Standard print/PDF |
| Second | Details first, accounts below | Compact display |
| Third | Side-by-side accounts | Comparison emphasis |

### Default Template Structure

```mermaid
graph TB
    subgraph "View Components"
        DefaultComp["components.transfers.template.default"]
        SecondComp["components.transfers.template.second"]
        ThirdComp["components.transfers.template.third"]
    end

    subgraph "Render Elements"
        FromSec["From Account Block"]
        ToSec["To Account Block"]
        DetailsSec["Transfer Metadata Block"]
        AmountSec["Amount Display Block"]
    end

    DefaultComp --> FromSec
    DefaultComp --> ToSec
    DefaultComp --> DetailsSec
    DefaultComp --> AmountSec
```

Key features:
- Border-bottom separation between sections
- Dashed borders for detail fields (`border-bottom-dashed-black`)
- Colored background for amount (`background-color: #55588B`)
- Stack extension points (`@stack('from_account_start')`, etc.)

**Sources:** [resources/views/components/transfers/template/default.blade.php:1-273](), [resources/views/components/transfers/template/second.blade.php:1-268](), [resources/views/components/transfers/template/third.blade.php:1-282]()

---

## Transfer Print Views and Show Page

Akaunting provides dedicated print layouts for transfers, loading the appropriate template via routes like `/transfers/{id}/print`. The print layout uses `x-layouts.print`, which applies print-specific styles from `public/css/print.css`.

The transfer show page displays the transfer template alongside metadata and related transactions using a two-column structure via `resources/views/components/transfers/show/content.blade.php`.

**Sources:** [public/css/print.css:1-325](), [resources/views/banking/transfers/print_default.blade.php:1-9]()

---

## Document and Transaction Controllers Shared Patterns

Controllers such as `App\Http\Controllers\Sales\Invoices`, `App\Http\Controllers\Purchases\Bills`, and `App\Http\Controllers\Banking\Transactions` share common architectural patterns for handling validation, job dispatching, and response formatting.

### Shared Controller Method Flow

```mermaid
graph TB
    subgraph "Controller Layer"
        InvCtrl["App\\Http\\Controllers\\Sales\\Invoices"]
        BillCtrl["App\\Http\\Controllers\\Purchases\\Bills"]
        TxCtrl["App\\Http\\Controllers\\Banking\\Transactions"]
    end

    subgraph "Request & Job Layer"
        Req["App\\Http\\Requests\\Document\\Document"]
        Job["App\\Jobs\\Document\\CreateDocument / UpdateDocument"]
    end

    subgraph "Response Handling"
        JsonRes["JsonResponse / Ajax Dispatch"]
        Redirect["Redirect to Show/Index"]
    end

    InvCtrl -->|"store/update"| Req
    BillCtrl -->|"store/update"| Req
    Req --> Job
    Job --> JsonRes
    JsonRes --> Redirect
```

### Invoices and Bills Controller Implementation

Both `App\Http\Controllers\Sales\Invoices` and `App\Http\Controllers\Purchases\Bills` use the `App\Traits\Documents` trait. They explicitly gate state-change actions (such as marking as sent, received, or cancelled) behind Laratrust permissions in their constructors:

```php
public function __construct()
{
    parent::__construct();
    $this->middleware('permission:read-sales-invoices')->only('printInvoice', 'pdfInvoice');
    $this->middleware('permission:update-sales-invoices')->only('markSent', 'markCancelled', 'restoreInvoice', 'emailInvoice');
}
```

Similarly, `App\Http\Controllers\Banking\Transactions` gates financial operations and document matching behind `read-banking-transactions` and `update-banking-transactions` permissions.

**Sources:** [app/Http/Controllers/Sales/Invoices.php:19-40](), [app/Http/Controllers/Purchases/Bills.php:17-38](), [app/Http/Controllers/Banking/Transactions.php:29-50]()

---

## Transfer Routes and Admin Routing

Transfer routes operate within the authenticated admin middleware group defined in `routes/admin.php`. They map standard CRUD operations along with specialized print and export endpoints.

| Route Name | HTTP Method | Target Controller Action | Purpose |
|------------|-------------|--------------------------|---------|
| `transfers.index` | GET | `Banking\\Transfers@index` | List all transfers |
| `transfers.create` | GET | `Banking\\Transfers@create` | Show create form |
| `transfers.store` | POST | `Banking\\Transfers@store` | Create new transfer |
| `transfers.edit` | GET | `Banking\\Transfers@edit` | Show edit form |
| `transfers.update` | PATCH | `Banking\\Transfers@update` | Update existing transfer |
| `transfers.show` | GET | `Banking\\Transfers@show` | Display transfer details |

**Sources:** [routes/admin.php:1-107]()

---

# Page: Accounts, Reconciliation, and Currencies

# Accounts, Reconciliation, and Currencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Events/Banking/TransactionSplitted.php](app/Events/Banking/TransactionSplitted.php)
- [app/Events/Banking/TransactionSplitting.php](app/Events/Banking/TransactionSplitting.php)
- [app/Http/Controllers/Banking/Accounts.php](app/Http/Controllers/Banking/Accounts.php)
- [app/Http/Controllers/Modals/DocumentTransactions.php](app/Http/Controllers/Modals/DocumentTransactions.php)
- [app/Http/Controllers/Settings/Currencies.php](app/Http/Controllers/Settings/Currencies.php)
- [app/Http/Controllers/Settings/Taxes.php](app/Http/Controllers/Settings/Taxes.php)
- [app/Jobs/Banking/CreateBankingDocumentTransaction.php](app/Jobs/Banking/CreateBankingDocumentTransaction.php)
- [app/Jobs/Banking/CreateReconciliation.php](app/Jobs/Banking/CreateReconciliation.php)
- [app/Jobs/Banking/MatchBankingDocumentTransaction.php](app/Jobs/Banking/MatchBankingDocumentTransaction.php)
- [app/Jobs/Banking/SplitTransaction.php](app/Jobs/Banking/SplitTransaction.php)
- [app/Jobs/Banking/UpdateBankingDocumentTransaction.php](app/Jobs/Banking/UpdateBankingDocumentTransaction.php)
- [app/Jobs/Banking/UpdateReconciliation.php](app/Jobs/Banking/UpdateReconciliation.php)
- [app/Models/Banking/Account.php](app/Models/Banking/Account.php)
- [app/Models/Banking/Reconciliation.php](app/Models/Banking/Reconciliation.php)
- [app/Models/Banking/Transfer.php](app/Models/Banking/Transfer.php)
- [app/Models/Setting/Currency.php](app/Models/Setting/Currency.php)
- [app/Models/Setting/Tax.php](app/Models/Setting/Tax.php)
- [app/Traits/Currencies.php](app/Traits/Currencies.php)
- [database/migrations/2022_08_29_000000_core_v307.php](database/migrations/2022_08_29_000000_core_v307.php)
- [resources/assets/js/components/AkauntingMoney.vue](resources/assets/js/components/AkauntingMoney.vue)
- [resources/assets/js/plugins/money.js](resources/assets/js/plugins/money.js)
- [resources/assets/js/views/banking/accounts.js](resources/assets/js/views/banking/accounts.js)
- [resources/assets/js/views/banking/reconciliations.js](resources/assets/js/views/banking/reconciliations.js)
- [resources/assets/js/views/settings/currencies.js](resources/assets/js/views/settings/currencies.js)
- [resources/assets/js/views/settings/taxes.js](resources/assets/js/views/settings/taxes.js)
- [resources/lang/en-GB/accounts.php](resources/lang/en-GB/accounts.php)
- [resources/lang/en-GB/categories.php](resources/lang/en-GB/categories.php)
- [resources/lang/en-GB/messages.php](resources/lang/en-GB/messages.php)
- [resources/lang/en-GB/taxes.php](resources/lang/en-GB/taxes.php)
- [resources/views/auth/forgot/create.blade.php](resources/views/auth/forgot/create.blade.php)
- [resources/views/auth/login/create.blade.php](resources/views/auth/login/create.blade.php)
- [resources/views/auth/reset/create.blade.php](resources/views/auth/reset/create.blade.php)
- [resources/views/banking/accounts/show.blade.php](resources/views/banking/accounts/show.blade.php)
- [resources/views/banking/reconciliations/create.blade.php](resources/views/banking/reconciliations/create.blade.php)
- [resources/views/banking/reconciliations/edit.blade.php](resources/views/banking/reconciliations/edit.blade.php)
- [resources/views/banking/transfers/show.blade.php](resources/views/banking/transfers/show.blade.php)
- [resources/views/common/import/create.blade.php](resources/views/common/import/create.blade.php)
- [resources/views/components/button/loading.blade.php](resources/views/components/button/loading.blade.php)
- [resources/views/components/documents/show/get-paid.blade.php](resources/views/components/documents/show/get-paid.blade.php)
- [resources/views/components/documents/show/make-payment.blade.php](resources/views/components/documents/show/make-payment.blade.php)
- [resources/views/components/form/buttons.blade.php](resources/views/components/form/buttons.blade.php)
- [resources/views/components/layouts/modules/show/releases.blade.php](resources/views/components/layouts/modules/show/releases.blade.php)
- [resources/views/components/layouts/modules/show/reviews.blade.php](resources/views/components/layouts/modules/show/reviews.blade.php)
- [resources/views/components/modules/items.blade.php](resources/views/components/modules/items.blade.php)
- [resources/views/components/widgets/header.blade.php](resources/views/components/widgets/header.blade.php)
- [resources/views/modals/documents/payment.blade.php](resources/views/modals/documents/payment.blade.php)
- [resources/views/settings/currencies/create.blade.php](resources/views/settings/currencies/create.blade.php)
- [resources/views/settings/currencies/edit.blade.php](resources/views/settings/currencies/edit.blade.php)
- [resources/views/settings/taxes/create.blade.php](resources/views/settings/taxes/create.blade.php)
- [resources/views/settings/taxes/edit.blade.php](resources/views/settings/taxes/edit.blade.php)
- [tests/Feature/Banking/DocumentTransactionsTest.php](tests/Feature/Banking/DocumentTransactionsTest.php)
- [tests/Feature/Banking/SplitTransactionTest.php](tests/Feature/Banking/SplitTransactionTest.php)

</details>



This page covers the technical implementation of bank and cash accounts, opening balances, the reconciliation workflow and its associated Vue view, as well as currency management and conversion helpers used throughout financial calculations in Akaunting.

---

## 1. Bank and Cash Accounts Management

Financial institutions, bank accounts, and cash drawers are represented by the `App\Models\Banking\Account` model [app/Models/Banking/Account.php:11-235]() and managed via `App\Http\Controllers\Banking\Accounts` [app/Http/Controllers/Banking/Accounts.php:17-320]().

### Account Data Model and Relationships
The `Account` model uses the `Cloneable`, `HasFactory`, and `Transactions` traits [app/Models/Banking/Account.php:13](). Mass-assignable attributes include `company_id`, `type`, `name`, `number`, `currency_code`, `opening_balance`, `bank_name`, `bank_phone`, `bank_address`, and `enabled` [app/Models/Banking/Account.php:29]().

Key relationships include:
- `currency()`: Belongs to `App\Models\Setting\Currency` [app/Models/Banking/Account.php:49-52]().
- `transactions()`: Has many `App\Models\Banking\Transaction` [app/Models/Banking/Account.php:64-67]().
- `income_transactions()` / `expense_transactions()`: Filtered relations based on transaction types [app/Models/Banking/Account.php:54-62]().
- `reconciliations()`: Has many `App\Models\Banking\Reconciliation` [app/Models/Banking/Reconciliation.php]().

### Balance Calculation
The current account balance is computed dynamically via the `getBalanceAttribute()` accessor [app/Models/Banking/Account.php:123-147](). It takes the `opening_balance`, adds aggregated income transactions, and subtracts outgoing expense transactions [app/Models/Banking/Account.php:126-146](). When eager-loaded with summary aggregates via `withSum()`, balance queries bypass subqueries to optimize listing performance [app/Models/Banking/Account.php:130-138]().

```mermaid
graph TD
    subcode["Code Entity Space"]
        A["App\Http\Controllers\Banking\Accounts"] -->|Dispatches| B["App\Jobs\Banking\CreateAccount"]
        A -->|Dispatches| C["App\Jobs\Banking\UpdateAccount"]
        A -->|Queries| D["App\Models\Banking\Account"]
        D -->|Calculates balance via| E["getBalanceAttribute()"]
        D -->|Has many| F["App\Models\Banking\Transaction"]
        D -->|Has many| G["App\Models\Banking\Reconciliation"]
    end
```
*Sources: [app/Http/Controllers/Banking/Accounts.php:17-206](), [app/Models/Banking/Account.php:11-235]()*

---

## 2. Reconciliation Workflow

Bank reconciliation ensures that internal ledger records match external bank statements for a given date range.

### Models and Controllers
Reconciliations are governed by the `App\Models\Banking\Reconciliation` model and processed through dedicated jobs:
- `App\Jobs\Banking\CreateReconciliation` [app/Jobs/Banking/CreateReconciliation.php]()
- `App\Jobs\Banking\UpdateReconciliation` [app/Jobs/Banking/UpdateReconciliation.php]()

The reconciliation form views collect the opening balance, closing balance, start date (`started_at`), end date (`ended_at`), and account reference (`account_id`) [resources/views/banking/reconciliations/create.blade.php:17-57](), [resources/views/banking/reconciliations/edit.blade.php:13-19]().

### Transaction Clearing Rules
Transactions falling within the date window can be flagged as reconciled. 
- Validation rules prevent modifying or deleting transactions or documents that involve reconciled records (`messages.warning.reconciled_tran`, `messages.warning.reconciled_doc`) [resources/lang/en-GB/messages.php:45-46]().

*Sources: [resources/views/banking/reconciliations/create.blade.php:1-315](), [resources/views/banking/reconciliations/edit.blade.php:1-265](), [resources/lang/en-GB/messages.php:42-52]()*

---

## 3. Reconciliation Vue View and Client-Side Interaction

The reconciliation interface relies on `resources/assets/js/views/banking/reconciliations.js` to manage client-side state, track cleared checkmarks, and recalculate differences between ledger sums and bank statements in real time.

### Client-Side Calculation Flow
When users interact with transaction checkboxes (`@change="onCalculate"`), the Vue component computes the cleared total and validates it against the user-supplied closing balance.
- Checkboxes bind directly to form transaction states: `v-model="form.transactions...` [resources/views/banking/reconciliations/edit.blade.php:100-110]().
- Hidden inputs pass state payloads back to `App\Http\Controllers\Banking\Reconciliations` upon submission.

```mermaid
graph TD
    subcode["Reconciliation View & JS Binding"]
        V["resources/views/banking/reconciliations/create.blade.php"] -->|Loads JS| JS["resources/assets/js/views/banking/reconciliations.js"]
        JS -->|Triggers onCalculate| CC["Client-side Balance Delta Check"]
        CC -->|Updates DOM| DOM["Dynamic Difference & Cleared Totals"]
        DOM -->|Submits to| RC["App\Http\Controllers\Banking\Reconciliations"]
        RC -->|Dispatches| JR["App\Jobs\Banking\CreateReconciliation"]
    end
```
*Sources: [resources/views/banking/reconciliations/create.blade.php:1-315](), [resources/views/banking/reconciliations/edit.blade.php:1-114](), [resources/assets/js/views/banking/reconciliations.js]() *

---

## 4. Currencies, Rates, and Conversion Helpers

Akaunting supports multi-currency financial recording, maintaining individual exchange rates against a default company currency.

### Master Data Models and Controllers
- `App\Models\Setting\Currency`: Manages currency codes, symbols, precision, and exchange rates.
- `App\Http\Controllers\Settings\Currencies`: Handles CRUD operations for currency configuration [app/Http/Controllers/Settings/Currencies.php:13-227]() and supplies active rates via `config()` [app/Http/Controllers/Settings/Currencies.php:229-248]().

### Conversion Helpers and Traits
The `App\Traits\Currencies` trait [app/Traits/Currencies.php]() provides methods like `convertBetween()` to handle multi-currency conversions across documents and transactions [app/Jobs/Banking/CreateBankingDocumentTransaction.php:84-88](). 

The frontend component `AkauntingMoney` (`resources/assets/js/components/AkauntingMoney.vue`) wraps `v-money` to format inputs dynamically according to the active currency precision, decimal mark, thousands separator, and symbol placement [resources/assets/js/components/AkauntingMoney.vue:159-191]().

```mermaid
graph TD
    subcode["Currency & Conversion Architecture"]
        CC["App\Http\Controllers\Settings\Currencies"] -->|Stores/Updates| CM["App\Models\Setting\Currency"]
        CT["App\Traits\Currencies"] -->|Provides helper| CB["convertBetween()"]
        CB -->|Used in Job| JBT["App\Jobs\Banking\CreateBankingDocumentTransaction"]
        AM["AkauntingMoney.vue"] -->|Renders format via| VM["v-money library"]
    end
```
*Sources: [app/Http/Controllers/Settings/Currencies.php:1-248](), [app/Traits/Currencies.php](), [app/Jobs/Banking/CreateBankingDocumentTransaction.php:17-123](), [resources/assets/js/components/AkauntingMoney.vue:1-250]()*

---

# Page: Administration and Configuration

# Administration and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Http/Controllers/Settings/Categories.php](app/Http/Controllers/Settings/Categories.php)
- [app/Http/Controllers/Settings/Defaults.php](app/Http/Controllers/Settings/Defaults.php)
- [app/Models/Setting/Category.php](app/Models/Setting/Category.php)
- [app/Traits/Categories.php](app/Traits/Categories.php)
- [app/View/Components/Form/Group/NumberDigit.php](app/View/Components/Form/Group/NumberDigit.php)
- [config/search-string.php](config/search-string.php)
- [config/setting.php](config/setting.php)
- [config/type.php](config/type.php)
- [resources/assets/js/views/settings/settings.js](resources/assets/js/views/settings/settings.js)
- [resources/lang/en-GB/general.php](resources/lang/en-GB/general.php)
- [resources/lang/en-GB/reports.php](resources/lang/en-GB/reports.php)
- [resources/lang/en-GB/settings.php](resources/lang/en-GB/settings.php)
- [resources/lang/en-US/general.php](resources/lang/en-US/general.php)
- [resources/lang/en-US/reports.php](resources/lang/en-US/reports.php)
- [resources/views/components/form/group/number_digit.blade.php](resources/views/components/form/group/number_digit.blade.php)
- [resources/views/components/index/bulkaction/all.blade.php](resources/views/components/index/bulkaction/all.blade.php)
- [resources/views/components/index/bulkaction/single.blade.php](resources/views/components/index/bulkaction/single.blade.php)
- [resources/views/settings/categories/index.blade.php](resources/views/settings/categories/index.blade.php)
- [resources/views/settings/categories/sub_category.blade.php](resources/views/settings/categories/sub_category.blade.php)
- [resources/views/settings/default/edit.blade.php](resources/views/settings/default/edit.blade.php)
- [resources/views/settings/email/edit.blade.php](resources/views/settings/email/edit.blade.php)
- [resources/views/settings/invoice/edit.blade.php](resources/views/settings/invoice/edit.blade.php)
- [resources/views/settings/schedule/edit.blade.php](resources/views/settings/schedule/edit.blade.php)

</details>



The Administration and Configuration system in Akaunting manages users, permissions, roles, company settings, and master data such as currencies, taxes, and categories. All administrative functionality operates within the context of Akaunting's multi-tenant architecture, ensuring strict data isolation between companies.

This page provides a high-level overview of the administrative subsystems. For detailed information, see:
- [User and Permission Management](#6.1) — User model, Laratrust integration, RBAC, user types, and portal access
- [System Configuration and Settings](#6.2) — Settings model, Company dynamic attributes, localization, currency, tax, and category master data
- [Contacts, Items, and Master Data](#6.3) — Contact models (customers, vendors, employees), Item catalog, and index/form views
- [Email, Notifications, and Scheduled Commands](#6.4) — Mail settings, notification classes, reminders, and console scheduling

## Core Administrative Components

Akaunting's administration system bridges core security middlewares, configuration models, and master data entities to orchestrate runtime behavior.

| Component | Purpose | Key Models | Key Files |
|-----------|---------|------------|-----------|
| **User & Permission Management** | Controls user access, roles, and permissions across companies | `App\Models\Auth\User`, `App\Models\Auth\Role`, `App\Models\Auth\Permission` | [app/Models/Auth/User.php](), [app/Models/Auth/Role.php]() |
| **System Configuration** | Manages per-company settings and application-wide configuration | `App\Models\Setting\Setting`, `App\Models\Common\Company` | [app/Models/Setting/Setting.php](), [app/Models/Common/Company.php]() |
| **Master Data Management** | Manages currencies, taxes, and categories as reusable data entities | `App\Models\Setting\Currency`, `App\Models\Setting\Tax`, `App\Models\Setting\Category` | [app/Models/Setting/Currency.php](), [app/Models/Setting/Tax.php](), [app/Models/Setting/Category.php]() |

**Sources:** [app/Models/Auth/User.php:1-435](), [app/Models/Setting/Setting.php:1-37](), [app/Models/Setting/Currency.php:1-239]()

### Administrative Middleware Stack

The `admin` middleware group defined in `App\Http\Kernel` enforces security, tenancy, and plan limits for all administrative operations:

Title: Administrative Middleware Pipeline
```mermaid
graph LR
    Request["HTTPRequest"] --> Auth["Authenticate<br/>App\Http\Middleware\Authenticate"]
    Auth --> Disabled["LogoutIfUserDisabled<br/>App\Http\Middleware\LogoutIfUserDisabled"]
    Disabled --> CompanyId["IdentifyCompany<br/>App\Http\Middleware\IdentifyCompany"]
    CompanyId --> ReadOnly["CheckForReadOnlyMode<br/>App\Http\Middleware\CheckForReadOnlyMode"]
    ReadOnly --> Wizard["RedirectIfWizardNotCompleted<br/>App\Http\Middleware\RedirectIfWizardNotCompleted"]
    Wizard --> Menu["AdminMenu<br/>App\Http\Middleware\AdminMenu"]
    Menu --> Permission["LaratrustPermission<br/>App\Http\Middleware\Permission"]
    Permission --> PlanLimits["RedirectIfHitPlanLimits<br/>App\Http\Middleware\PlanLimits"]
    PlanLimits --> Controller["Controller"]
```

**Sources:** [app/Http/Kernel.php:76-88]()

## User and Permission Management Overview

Akaunting implements Role-Based Access Control (RBAC) utilizing the Laratrust package, providing granular permission management across multiple company contexts. Users can belong to multiple companies simultaneously with distinct roles per company.

For detailed information about user management, roles, permissions, invitations, and contact linking, see [User and Permission Management](#6.1).

**Sources:** [app/Models/Auth/User.php:1-435](), [app/Models/Auth/Role.php:1-103]()

## Multi-Company Administration

Multi-tenancy in Akaunting is implemented at the application level through the `App\Models\Common\Company` model and associated identification middleware. When a request arrives, `App\Http\Middleware\IdentifyCompany` resolves the active tenant and binds it to the service container.

The `Company` model dynamically loads settings as virtual attributes using `setCommonSettingsAsAttributes()` [app/Models/Common/Company.php:293-332](), making configuration properties like `$company->name` and `$company->currency` directly accessible on the model instance. Users link to companies via the `user_companies` pivot table managed through the `companies()` relationship on `App\Models\Auth\User` [app/Models/Auth/User.php:75-93]().

**Sources:** [app/Models/Common/Company.php:293-332](), [app/Models/Auth/User.php:75-93]()

## System Configuration and Master Data

Configuration is handled via key-value records in the `App\Models\Setting\Setting` model, structured into logical namespaces (`company.*`, `default.*`, `localisation.*`, `invoice.*`). Master data entities like `App\Models\Setting\Currency`, `App\Models\Setting\Tax`, and `App\Models\Setting\Category` provide structured lookup tables for transactional processing.

For detailed explanations of setting pages, master data models, and seeders, see [System Configuration and Settings](#6.2). For contacts and items, see [Contacts, Items, and Master Data](#6.3). For mail and notifications, see [Email, Notifications, and Scheduled Commands](#6.4).

**Sources:** [app/Models/Setting/Setting.php:1-37](), [app/Models/Setting/Category.php:1-50](), [config/search-string.php:94-126]()

### Master Data Architecture

Title: Master Data and Configuration Structure
```mermaid
graph TB
    subgraph "Settings Layer"
        SettingModel["App\Models\Setting\Setting"]
        CompanyModel["App\Models\Common\Company"]
    end
    
    subgraph "Master Data Layer"
        Currency["App\Models\Setting\Currency"]
        Tax["App\Models\Setting\Tax"]
        Category["App\Models\Setting\Category"]
    end
    
    CompanyModel -->|"loads settings"| SettingModel
    Currency -->|"formats amounts"| CompanyModel
    Tax -->|"applied to documents"| CompanyModel
    Category -->|"classifies records"| CompanyModel
```

**Sources:** [app/Models/Setting/Setting.php:1-37](), [app/Models/Setting/Category.php:20-51]()

## Data Isolation and Tenancy

All tenant-aware administrative models apply the `App\Traits\Tenants` trait, which automatically attaches a global scope filtering queries by `company_id`.

```php
protected static function bootTenants()
{
    static::addGlobalScope(new Company);
}
```

To bypass tenant scoping for super-administrator tasks or background jobs, models can use the `allCompanies()` query scope or disable tenancy by setting `protected $tenantable = false;`.

**Sources:** [app/Traits/Tenants.php:1-30](), [app/Scopes/Company.php]()

## Update System and Administrative Routes

Akaunting includes an automated update pipeline managed via update listeners and the console scheduler, executing version-specific database migrations and cache clearing. Administrative routes are registered under `routes/admin.php` and grouped into functional domains including `auth`, `common`, `sales`, `purchases`, `banking`, and `settings`.

**Sources:** [routes/admin.php:1-284](), [app/Providers/Event.php:1-154]()

---

# Page: User and Permission Management

# User and Permission Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Abstracts/Model.php](app/Abstracts/Model.php)
- [app/Http/Controllers/Portal/Dashboard.php](app/Http/Controllers/Portal/Dashboard.php)
- [app/Jobs/Auth/CreateInvitation.php](app/Jobs/Auth/CreateInvitation.php)
- [app/Jobs/Common/CreateCompany.php](app/Jobs/Common/CreateCompany.php)
- [app/Jobs/Common/UpdateCompany.php](app/Jobs/Common/UpdateCompany.php)
- [app/Listeners/Banking/IncreaseNextTransactionNumber.php](app/Listeners/Banking/IncreaseNextTransactionNumber.php)
- [app/Listeners/Update/V30/Version300.php](app/Listeners/Update/V30/Version300.php)
- [app/Listeners/Update/V30/Version303.php](app/Listeners/Update/V30/Version303.php)
- [app/Listeners/Update/V30/Version304.php](app/Listeners/Update/V30/Version304.php)
- [app/Models/Auth/Permission.php](app/Models/Auth/Permission.php)
- [app/Models/Auth/Role.php](app/Models/Auth/Role.php)
- [app/Models/Auth/User.php](app/Models/Auth/User.php)
- [app/Models/Auth/UserInvitation.php](app/Models/Auth/UserInvitation.php)
- [app/Models/Common/Company.php](app/Models/Common/Company.php)
- [app/Models/Setting/Setting.php](app/Models/Setting/Setting.php)
- [app/Traits/Permissions.php](app/Traits/Permissions.php)
- [app/Traits/Tenants.php](app/Traits/Tenants.php)
- [app/Traits/Users.php](app/Traits/Users.php)
- [database/migrations/2022_06_28_000000_core_v304.php](database/migrations/2022_06_28_000000_core_v304.php)
- [database/migrations/2023_06_22_000000_core_v3016.php](database/migrations/2023_06_22_000000_core_v3016.php)
- [public/css/third_party/vue-html-editor_custom.css](public/css/third_party/vue-html-editor_custom.css)
- [resources/assets/js/components/AkauntingHtmlEditor.vue](resources/assets/js/components/AkauntingHtmlEditor.vue)
- [resources/views/auth/users/create.blade.php](resources/views/auth/users/create.blade.php)
- [resources/views/auth/users/edit.blade.php](resources/views/auth/users/edit.blade.php)
- [resources/views/common/companies/create.blade.php](resources/views/common/companies/create.blade.php)
- [resources/views/common/companies/edit.blade.php](resources/views/common/companies/edit.blade.php)
- [resources/views/common/items/create.blade.php](resources/views/common/items/create.blade.php)
- [resources/views/common/items/edit.blade.php](resources/views/common/items/edit.blade.php)
- [resources/views/portal/dashboard/index.blade.php](resources/views/portal/dashboard/index.blade.php)
- [resources/views/portal/profile/edit.blade.php](resources/views/portal/profile/edit.blade.php)
- [resources/views/purchases/vendors/create.blade.php](resources/views/purchases/vendors/create.blade.php)
- [resources/views/purchases/vendors/edit.blade.php](resources/views/purchases/vendors/edit.blade.php)
- [resources/views/sales/customers/create.blade.php](resources/views/sales/customers/create.blade.php)
- [resources/views/sales/customers/edit.blade.php](resources/views/sales/customers/edit.blade.php)
- [resources/views/settings/company/edit.blade.php](resources/views/settings/company/edit.blade.php)
- [resources/views/widgets/donut_chart.blade.php](resources/views/widgets/donut_chart.blade.php)
- [resources/views/widgets/line_chart.blade.php](resources/views/widgets/line_chart.blade.php)

</details>



This document describes the user authentication, role-based access control (RBAC), and permission system in Akaunting. It covers the `User` model, role/permission relationships via Laratrust, user types (admin, employee, customer), multi-company user membership, and the middleware stack that enforces authorization.

For information about company multi-tenancy and data isolation, see [Multi-tenancy System](#1.2). For information about WAF and authentication mechanisms, see [Security and Authorization](#1.3).

---

## Architecture Overview

Akaunting implements RBAC using the **Laratrust** package. Users belong to one or more companies, have roles within each company context, and roles contain collections of permissions. The system distinguishes between internal users (admin panel access) and external customers (client portal access).

### User Authorization Flow

```mermaid
graph TB
    Request["HTTP Request"]
    Auth["auth Middleware<br/>Authenticate::class"]
    Disabled["auth.disabled Middleware<br/>LogoutIfUserDisabled::class"]
    CompanyCtx["company.identify Middleware<br/>IdentifyCompany::class"]
    PermCheck["permission Middleware<br/>LaratrustPermission::class"]
    RoleCheck["role Middleware<br/>LaratrustRole::class"]
    AbilityCheck["ability Middleware<br/>LaratrustAbility::class"]
    
    User["User Model<br/>LaratrustUserTrait"]
    Role["Role Model<br/>LaratrustRole"]
    Permission["Permission Model<br/>LaratrustPermission"]
    UserRole["user_roles Table"]
    PermRole["permission_role Table"]
    UserCompany["user_companies Table"]
    
    Request --> Auth
    Auth --> Disabled
    Disabled --> CompanyCtx
    CompanyCtx --> PermCheck
    CompanyCtx --> RoleCheck
    CompanyCtx --> AbilityCheck
    
    PermCheck --> Permission
    RoleCheck --> Role
    AbilityCheck --> Role
    AbilityCheck --> Permission
    
    User --> UserRole
    Role --> UserRole
    Role --> PermRole
    Permission --> PermRole
    User --> UserCompany
```

Sources: [app/Models/Auth/User.php:18-25](), [app/Models/Auth/Role.php:8-14](), [app/Models/Auth/Permission.php:7-13]()

---

## User Model

The `User` model (`App\Models\Auth\User`) represents authenticated users in the system. It extends Laravel's `Authenticatable` and uses multiple traits for functionality.

### Core Traits and Features

| Trait | Purpose |
|-------|---------|
| `LaratrustUserTrait` | Provides RBAC methods (`hasRole()`, `hasPermission()`, `isAbleTo()`) [app/Models/Auth/User.php:19-25]() |
| `Tenants` | Multi-company scoping [app/Models/Auth/User.php:11-25]() |
| `Media` | Profile picture attachment [app/Models/Auth/User.php:8-25]() |
| `SoftDeletes` | Soft deletion support [app/Models/Auth/User.php:16-25]() |
| `Sortable` | Sortable columns for listing [app/Models/Auth/User.php:5-25]() |
| `SearchString` | Advanced search capabilities [app/Models/Auth/User.php:20-25]() |

### Key Relationships

```mermaid
graph LR
    User["User Model<br/>users table"]
    Company["Company Model<br/>companies table"]
    Contact["Contact Model<br/>contacts table"]
    Role["Role Model<br/>roles table"]
    Dashboard["Dashboard Model<br/>dashboards table"]
    
    User -->|"belongsToMany<br/>UserCompany pivot"| Company
    User -->|"hasOne<br/>user_id"| Contact
    User -->|"belongsToMany<br/>UserRole pivot"| Role
    User -->|"belongsToMany<br/>UserDashboard pivot"| Dashboard
```

Sources: [app/Models/Auth/User.php:76-98]()

### User Attributes

```php
// Fillable attributes
['name', 'email', 'password', 'locale', 'enabled', 'landing_page', 'created_from', 'created_by']

// Hidden attributes
['password', 'remember_token']

// Casts
'enabled' => 'boolean'
'last_logged_in_at' => 'datetime'
```

Sources: [app/Models/Auth/User.php:34-55]()

### User Lifecycle Events

The `User` model implements a boot method that manages the `company_ids` virtual attribute:

- **`retrieved` event**: Calls `setCompanyIds()` to attach a `company_ids` array attribute with all company IDs the user belongs to [app/Models/Auth/User.php:67-69]().
- **`saving` event**: Calls `unsetCompanyIds()` to remove the virtual attribute before database persistence [app/Models/Auth/User.php:71-73]().

Sources: [app/Models/Auth/User.php:63-74]()

---

## Role and Permission System

Akaunting uses **Laratrust** for RBAC implementation. The system is company-scoped, meaning roles and permissions exist per-company.

### Role Model

```mermaid
graph TB
    Role["Role Model<br/>LaratrustRole"]
    Perm["Permission Model<br/>LaratrustPermission"]
    User["User Model"]
    
    Role -->|"belongsToMany<br/>permission_role"| Perm
    User -->|"belongsToMany<br/>user_roles"| Role
    
    Role -->|"Cloneable<br/>cloneable_relations"| Perm
    Role -.->|"Tenants Trait<br/>company_id scope"| CompanyScope["Company Scope"]
```

**Fillable Attributes:**
- `name` - Machine name (e.g., `admin`, `employee`)
- `display_name` - Human-readable name
- `description` - Role description
- `created_from`, `created_by` - Audit fields

**Features:**
- **Cloneable**: Can duplicate roles with associated permissions via `cloneable_relations = ['permissions']`.
- **Company-scoped**: Automatically filtered by current company via the `Tenants` trait.
- **Sortable**: Default sort by `display_name`.

Sources: [app/Models/Auth/Role.php:1-103]()

### Permission Model

```mermaid
graph TB
    Permission["Permission Model<br/>LaratrustPermission"]
    
    Permission -->|"Appended Attribute"| Title["title<br/>Transformed display_name"]
    Permission -->|"Scope: action"| ActionScope["action<br/>read-%, create-%, etc."]
    
    Examples["Permission Examples:<br/>read-admin-panel<br/>read-client-portal<br/>create-sales-invoices<br/>update-banking-transactions<br/>delete-auth-users"]
    
    Permission -.-> Examples
```

**Fillable Attributes:**
- `name` - Machine name (format: `{action}-{module}-{resource}`)
- `display_name` - Human-readable name (e.g., "Create Sales Invoices")
- `description` - Permission description

**Naming Convention:**
```
{action}-{module}-{resource}
```

Sources: [app/Models/Auth/Permission.php:1-81]()

### Permission Scopes

The `action()` scope filters permissions by action prefix [app/Models/Auth/Permission.php:57-60]():

```php
Permission::action('read')->get();  // Returns all read-* permissions
Permission::action('create')->get(); // Returns all create-* permissions
```

Sources: [app/Models/Auth/Permission.php:57-60]()

---

## User Types and Scopes

Akaunting distinguishes between three primary user types based on permissions:

### User Type Classification

```mermaid
graph TB
    User["User Model"]
    
    Admin["Admin/Employee Users<br/>read-admin-panel permission"]
    Customer["Customer Users<br/>read-client-portal permission"]
    
    User --> AdminCheck{"hasPermission<br/>read-admin-panel"}
    User --> CustomerCheck{"hasPermission<br/>read-client-portal"}
    
    AdminCheck -->|"true"| Admin
    CustomerCheck -->|"true"| Customer
    
    Admin -->|"Access"| AdminPanel["Admin Panel<br/>Main Interface"]
    Customer -->|"Access"| Portal["Client Portal<br/>Customer Interface"]
    
    Employee["Employee Subset<br/>hasRole employee"]
    Admin -.->|"can be"| Employee
```

### User Type Methods and Scopes

| Method/Scope | Description | Implementation |
|--------------|-------------|----------------|
| `isCustomer()` | Check if user has portal access | `$user->can('read-client-portal')` [app/Models/Auth/User.php:229-232]() |
| `isEmployee()` | Check if user has employee role | `$user->hasRole('employee')` [app/Models/Auth/User.php:296-299]() |
| `scopeIsCustomer()` | Query scope for customers | `wherePermissionIs('read-client-portal')` [app/Models/Auth/User.php:229-232]() |
| `scopeIsEmployee()` | Query scope for employees | `whereHasRole('employee')` [app/Models/Auth/User.php:296-299]() |

Sources: [app/Models/Auth/User.php:228-264], [app/Models/Auth/User.php:296-333]()

---

## Multi-Company User Management

Users in Akaunting can belong to multiple companies with different roles in each.

### Company-User Relationship

```mermaid
graph TB
    User["User Model<br/>users.id"]
    Company["Company Model<br/>companies.id"]
    UserCompany["user_companies Pivot<br/>user_id, company_id"]
    UserRole["user_roles Pivot<br/>user_id, role_id, company_id"]
    Role["Role Model<br/>roles.id, company_id"]
    
    User -->|"belongsToMany"| UserCompany
    Company -->|"belongsToMany"| UserCompany
    UserCompany -.-> Company
    
    User --> UserRole
    Role --> UserRole
    UserRole -.->|"Scoped to"| Company
    
    VirtualAttr["company_ids Attribute<br/>Array of company IDs"]
    User -.->|"retrieved event<br/>setCompanyIds"| VirtualAttr
```

Sources: [app/Models/Auth/User.php:76-79](), [app/Models/Common/Company.php:278-281]()

### Company Context Establishment

The `company.identify` middleware establishes the current company context for each request:
1. Resolves company ID from route, session, or user's default company.
2. Calls `Company::getCurrent()` or `Company::makeCurrent($company)`.
3. Sets company-specific settings and currency overrides.
4. All subsequent queries are automatically scoped to this company via global scopes.

Sources: [app/Models/Common/Company.php:601-666]()

---

## Contact Linking

Users can be linked to `Contact` records to enable customer/vendor portal access and associate documents/transactions with user accounts.

### User-Contact Relationship

```mermaid
graph LR
    User["User Model<br/>users table"]
    Contact["Contact Model<br/>contacts table<br/>user_id field"]
    
    Invoice["Document Invoice<br/>contact_id"]
    Transaction["Transaction<br/>contact_id"]
    
    User -->|"hasOne<br/>user_id"| Contact
    Contact -->|"belongsTo"| User
    
    Contact --> Invoice
    Contact --> Transaction
    
    ContactTypes["Contact Types:<br/>customer<br/>vendor<br/>employee"]
    Contact -.-> ContactTypes
```

**Key Points:**
- **Contact-to-User**: One-to-one relationship via the `user_id` field on contacts [app/Models/Auth/User.php:81-84]().
- **Portal Access**: Customers with linked users can access the client portal.
- **Document Association**: Invoices/bills link to contacts, which map to users.

Sources: [app/Models/Auth/User.php:81-84](), [app/Models/Common/Company.php:150-153]()

---

## Middleware and Authorization Stack

The authorization system is enforced through a layered middleware stack defined in the HTTP kernel.

### Authorization Middleware Hierarchy

```mermaid
graph TB
    Request["HTTP Request"]
    
    subgraph "Authentication Layer"
        Auth["auth<br/>Authenticate::class"]
        AuthDisabled["auth.disabled<br/>LogoutIfUserDisabled::class"]
    end
    
    subgraph "Context Layer"
        CompanyIdentify["company.identify<br/>IdentifyCompany::class"]
    end
    
    subgraph "Authorization Layer"
        Permission["permission<br/>LaratrustPermission::class"]
        Role["role<br/>LaratrustRole::class"]
        Ability["ability<br/>LaratrustAbility::class"]
    end
    
    subgraph "Business Rules"
        PlanLimits["plan.limits<br/>RedirectIfHitPlanLimits::class"]
        ModuleSub["module.subscription<br/>RedirectIfHitModuleSubscription::class"]
    end
    
    Request --> Auth
    Auth --> AuthDisabled
    AuthDisabled --> CompanyIdentify
    CompanyIdentify --> Permission
    CompanyIdentify --> Role
    CompanyIdentify --> Ability
    Permission --> PlanLimits
    Role --> PlanLimits
    Ability --> PlanLimits
    PlanLimits --> ModuleSub
```

Sources: [app/Http/Kernel.php:152-193]()

---

## Permission Naming Convention

Permissions follow a structured naming pattern `{action}-{module}-{resource}` for consistency and organization.

### Common Permission Examples

| Permission | Description | Usage |
|------------|-------------|-------|
| `read-admin-panel` | Access admin interface | Admin/employee users |
| `read-client-portal` | Access customer portal | Customer users |
| `create-sales-invoices` | Create invoices | Sales operations |
| `update-banking-transactions` | Edit transactions | Banking operations |
| `delete-auth-users` | Delete users | User management |

Sources: [app/Models/Auth/Permission.php:57-60](), [app/Traits/Permissions.php:18-26]()

---

## Search and Filtering

Both `User` and `Role` models implement the `SearchString` trait for advanced filtering and pagination via `scopeCollect()` [app/Models/Auth/User.php:189-210]().

Sources: [app/Models/Auth/User.php:189-210](), [app/Abstracts/Model.php:103-127]()

---

# Page: System Configuration and Settings

# System Configuration and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Abstracts/Http/PaymentController.php](app/Abstracts/Http/PaymentController.php)
- [app/Http/Controllers/Banking/Accounts.php](app/Http/Controllers/Banking/Accounts.php)
- [app/Http/Controllers/Settings/Categories.php](app/Http/Controllers/Settings/Categories.php)
- [app/Http/Controllers/Settings/Company.php](app/Http/Controllers/Settings/Company.php)
- [app/Http/Controllers/Settings/Currencies.php](app/Http/Controllers/Settings/Currencies.php)
- [app/Http/Controllers/Settings/Defaults.php](app/Http/Controllers/Settings/Defaults.php)
- [app/Http/Controllers/Settings/Email.php](app/Http/Controllers/Settings/Email.php)
- [app/Http/Controllers/Settings/Invoice.php](app/Http/Controllers/Settings/Invoice.php)
- [app/Http/Controllers/Settings/Localisation.php](app/Http/Controllers/Settings/Localisation.php)
- [app/Http/Controllers/Settings/Modules.php](app/Http/Controllers/Settings/Modules.php)
- [app/Http/Controllers/Settings/Schedule.php](app/Http/Controllers/Settings/Schedule.php)
- [app/Http/Controllers/Settings/Taxes.php](app/Http/Controllers/Settings/Taxes.php)
- [app/Http/Requests/Common/Report.php](app/Http/Requests/Common/Report.php)
- [app/Jobs/Setting/CreateEmailTemplate.php](app/Jobs/Setting/CreateEmailTemplate.php)
- [app/Jobs/Setting/DeleteEmailTemplate.php](app/Jobs/Setting/DeleteEmailTemplate.php)
- [app/Jobs/Setting/UpdateEmailTemplate.php](app/Jobs/Setting/UpdateEmailTemplate.php)
- [app/Models/Banking/Account.php](app/Models/Banking/Account.php)
- [app/Models/Setting/Category.php](app/Models/Setting/Category.php)
- [app/Models/Setting/Currency.php](app/Models/Setting/Currency.php)
- [app/Models/Setting/Tax.php](app/Models/Setting/Tax.php)
- [app/Traits/Categories.php](app/Traits/Categories.php)
- [app/Traits/Omnipay.php](app/Traits/Omnipay.php)
- [app/View/Components/Form/Group/NumberDigit.php](app/View/Components/Form/Group/NumberDigit.php)
- [config/search-string.php](config/search-string.php)
- [config/setting.php](config/setting.php)
- [config/type.php](config/type.php)
- [database/seeds/Accounts.php](database/seeds/Accounts.php)
- [database/seeds/Categories.php](database/seeds/Categories.php)
- [database/seeds/Currencies.php](database/seeds/Currencies.php)
- [database/seeds/DatabaseSeeder.php](database/seeds/DatabaseSeeder.php)
- [database/seeds/EmailTemplates.php](database/seeds/EmailTemplates.php)
- [database/seeds/Modules.php](database/seeds/Modules.php)
- [database/seeds/Reports.php](database/seeds/Reports.php)
- [database/seeds/Settings.php](database/seeds/Settings.php)
- [resources/assets/js/views/banking/accounts.js](resources/assets/js/views/banking/accounts.js)
- [resources/assets/js/views/settings/currencies.js](resources/assets/js/views/settings/currencies.js)
- [resources/assets/js/views/settings/settings.js](resources/assets/js/views/settings/settings.js)
- [resources/assets/js/views/settings/taxes.js](resources/assets/js/views/settings/taxes.js)
- [resources/lang/en-GB/accounts.php](resources/lang/en-GB/accounts.php)
- [resources/lang/en-GB/categories.php](resources/lang/en-GB/categories.php)
- [resources/lang/en-GB/demo.php](resources/lang/en-GB/demo.php)
- [resources/lang/en-GB/general.php](resources/lang/en-GB/general.php)
- [resources/lang/en-GB/messages.php](resources/lang/en-GB/messages.php)
- [resources/lang/en-GB/reports.php](resources/lang/en-GB/reports.php)
- [resources/lang/en-GB/settings.php](resources/lang/en-GB/settings.php)
- [resources/lang/en-GB/taxes.php](resources/lang/en-GB/taxes.php)
- [resources/lang/en-US/general.php](resources/lang/en-US/general.php)
- [resources/lang/en-US/reports.php](resources/lang/en-US/reports.php)
- [resources/views/banking/accounts/show.blade.php](resources/views/banking/accounts/show.blade.php)
- [resources/views/common/reports/create.blade.php](resources/views/common/reports/create.blade.php)
- [resources/views/common/reports/edit.blade.php](resources/views/common/reports/edit.blade.php)
- [resources/views/components/form/group/number_digit.blade.php](resources/views/components/form/group/number_digit.blade.php)
- [resources/views/components/index/bulkaction/all.blade.php](resources/views/components/index/bulkaction/all.blade.php)
- [resources/views/components/index/bulkaction/single.blade.php](resources/views/components/index/bulkaction/single.blade.php)
- [resources/views/reports/profit_loss/table/row.blade.php](resources/views/reports/profit_loss/table/row.blade.php)
- [resources/views/settings/categories/index.blade.php](resources/views/settings/categories/index.blade.php)
- [resources/views/settings/categories/sub_category.blade.php](resources/views/settings/categories/sub_category.blade.php)
- [resources/views/settings/currencies/create.blade.php](resources/views/settings/currencies/create.blade.php)
- [resources/views/settings/currencies/edit.blade.php](resources/views/settings/currencies/edit.blade.php)
- [resources/views/settings/default/edit.blade.php](resources/views/settings/default/edit.blade.php)
- [resources/views/settings/email/edit.blade.php](resources/views/settings/email/edit.blade.php)
- [resources/views/settings/invoice/edit.blade.php](resources/views/settings/invoice/edit.blade.php)
- [resources/views/settings/localisation/edit.blade.php](resources/views/settings/localisation/edit.blade.php)
- [resources/views/settings/modules/edit.blade.php](resources/views/settings/modules/edit.blade.php)
- [resources/views/settings/schedule/edit.blade.php](resources/views/settings/schedule/edit.blade.php)
- [resources/views/settings/taxes/create.blade.php](resources/views/settings/taxes/create.blade.php)
- [resources/views/settings/taxes/edit.blade.php](resources/views/settings/taxes/edit.blade.php)

</details>



This leaf page provides full technical documentation for Akaunting's system configuration and settings subsystem. It details the `Setting` model's database-driven key-value architecture, the `Company` model's dynamic attribute loading mechanism via `Overrider`, specific settings management pages (Invoice, Default, Email, Schedule, Localisation), financial and structural master data (`Currency`, `Tax`, and `Category`), and the database seeders responsible for populating default records.

---

## 1. Settings Model and Key-Value Architecture

Akaunting avoids static configuration files for tenant-specific options by utilizing a database-backed key-value store. The `App\Models\Setting\Setting` model maps directly to the `settings` table, linking configuration keys and text values to specific tenant companies.

```mermaid
graph TB
    subgraph Database["Database Storage"]
        SettingTable["settings table<br/>(id, company_id, key, value)"]
    end
    
    subgraph Models["Code Entity Space"]
        SettingModel["App\Models\Setting\Setting"]
        CompanyModel["App\Models\Common\Company"]
    end
    
    SettingTable -->|"Eloquent ORM"| SettingModel
    SettingModel -->|"Scoped by company_id via Tenants trait"| CompanyModel
```

**Key Characteristics:**
- **No Timestamps**: The `Setting` model disables Eloquent timestamps (`timestamps = false`), storing only `company_id`, `key`, and `value`.
- **Dot-Notation Namespacing**: Keys follow a `group.setting_name` pattern (e.g., `company.name`, `invoice.number_prefix`, `default.currency`), allowing prefix-based filtering via `Setting::prefix($group)` [app/Models/Setting/Setting.php:33-36]().

Sources: [app/Models/Setting/Setting.php:1-37]()

---

## 2. Company Model Dynamic Attribute Loading & Overrider

When a tenant company is identified and made current via `App\Models\Common\Company::makeCurrent()`, Akaunting loads all associated key-value settings from the database and injects them into Laravel's runtime configuration container using `App\Utilities\Overrider`.

```mermaid
sequenceDiagram
    participant Middleware as CompanyIdentifyMiddleware
    participant Company as App\Models\Common\Company
    participant SettingPkg as anlutro/l4-settings
    participant Overrider as App\Utilities\Overrider
    participant Config as Illuminate\Config\Repository

    Middleware->>Company: makeCurrent(id)
    Company->>SettingPkg: setting()->load(true)
    SettingPkg-->>Company: Retrieve settings for company_id
    Company->>Overrider: Overrider::load('settings')
    Overrider->>Config: config()->set(key, value)
    Company->>Company: setCommonSettingsAsAttributes()
    Company-->>Middleware: Tenant context established
```

### Dynamic Property Injection
During the `retrieved` lifecycle event or company activation, `setCommonSettingsAsAttributes()` iterates through configuration groups like `company.*` and `default.*`, dynamically binding database values as Eloquent attributes (e.g., `$company->name`, `$company->currency`).

Sources: [app/Models/Common/Company.php:293-332](), [app/Models/Common/Company.php:601-626]()

---

## 3. Settings Pages and Controllers

Administrative configuration pages are handled by controllers under `App\Http\Controllers\Settings\`. Each controller validates requests and dispatches update jobs or persists changes to the `settings` table.

```mermaid
graph TB
    subgraph Controllers["App\Http\Controllers\Settings"]
        DefaultsCtrl["Defaults.php<br/>(default account, language, list limit)"]
        InvoiceCtrl["Invoice.php<br/>(invoice prefix, terms, templates)"]
        EmailCtrl["Email.php<br/>(SMTP, protocol, mail settings)"]
        ScheduleCtrl["Schedule.php<br/>(reminders, automated tasks)"]
        LocalisationCtrl["Localisation.php<br/>(timezone, date format, fiscal year)"]
    end
    
    subgraph Jobs["App\Jobs\Setting"]
        UpdateSettingJob["UpdateSettings / Job Pipeline"]
    end
    
    Controllers -->|"Dispatches"| UpdateSettingJob
    UpdateSettingJob -->|"Persists to database"| SettingTable[(settings table)]
```

### Key Settings Controllers & Modules:
- **Defaults**: Managed by `App\Http\Controllers\Settings\Defaults`, configuring system-wide defaults like `default.currency`, `default.account`, and list pagination limits [resources/views/settings/default/edit.blade.php]().
- **Invoice**: Managed via `resources/views/settings/invoice/edit.blade.php`, controlling prefixes, digit padding, next number counters, templates (`default`, `classic`, `modern`), and column labels [resources/views/settings/invoice/edit.blade.php:1-116]().
- **Email**: Configured via `App\Http\Controllers\Settings\Email` and `resources/views/settings/email/edit.blade.php`, managing mail drivers, SMTP parameters, and test dispatches.
- **Schedule**: Handled by `resources/views/settings/schedule/edit.blade.php`, defining automation parameters such as invoice reminders and recurring transaction frequencies.
- **Localisation**: Managed via `resources/views/settings/localisation/edit.blade.php`, capturing timezone, date separators, fiscal year start dates, and percentage symbol placements [resources/lang/en-GB/settings.php:21-58]().

Sources: [resources/views/settings/invoice/edit.blade.php:1-116](), [resources/lang/en-GB/settings.php:21-58]()

---

## 4. Master Data Models: Currency, Tax, and Category

Master data defines the structural entities used across documents, transactions, and reporting.

```mermaid
erDiagram
    Company ||--o{ Currency : "defines"
    Company ||--o{ Tax : "defines"
    Company ||--o{ Category : "defines"
    Category ||--o{ Category : "hierarchical parent_id"
    
    Currency {
        int id PK
        string code
        double rate
        int precision
        string symbol
    }
    
    Tax {
        int id PK
        string name
        double rate
        string type
    }
    
    Category {
        int id PK
        string name
        string type
        int parent_id FK
    }
```

### 4.1 Currency Model (`App\Models\Setting\Currency`)
Stores exchange rates relative to the base currency, formatting precision, decimal marks, and separator definitions. It implements intelligent accessors that fall back to the `akaunting/laravel-money` package definitions when custom values are null [app/Models/Setting/Currency.php:132-195]().

### 4.2 Tax Model (`App\Models\Setting\Tax`)
Defines reusable tax rates and calculation mechanics. Supported types include `normal`, `inclusive`, `fixed`, `compound`, and `withholding`. Scopes such as `Tax::normal()` and `Tax::fixed()` filter calculations dynamically [app/Models/Setting/Tax.php:67-119]().

### 4.3 Category Model (`App\Models\Setting\Category`)
Provides categorization for transactions, items, and documents (`income`, `expense`, `item`, `other`). It supports multi-level hierarchies via self-referencing `parent_id` fields and custom color badges [app/Models/Setting/Category.php:22-32]().

Sources: [app/Models/Setting/Currency.php:1-239](), [app/Models/Setting/Tax.php:1-182](), [app/Models/Setting/Category.php:1-315]()

---

## 5. Seeders for Default Configuration

When a company is initialized or seeded, database seeders populate baseline settings, currencies, and categories.

```mermaid
graph LR
    DatabaseSeeder["DatabaseSeeder"] --> SettingsSeeder["database/seeds/Settings.php"]
    DatabaseSeeder --> CurrenciesSeeder["database/seeds/Currencies.php"]
    DatabaseSeeder --> CategoriesSeeder["database/seeds/Categories.php"]
    
    SettingsSeeder -->|"Inserts initial key-value pairs"| SettingsTable[(settings)]
    CurrenciesSeeder -->|"Inserts ISO currencies"| CurrenciesTable[(currencies)]
    CategoriesSeeder -->|"Inserts default chart of accounts"| CategoriesTable[(categories)]
```

- **`Database\Seeders\Settings`**: Inserts default system keys (`company.email`, `default.currency`, `invoice.number_next`).
- **`Database\Seeders\Currencies`**: Populates standard global currency codes and exchange rates.
- **`Database\Seeders\Categories`**: Seeds fundamental income and expense categories (e.g., Sales, General Expenses) mapped through `App\Models\Setting\Category` constants [app/Models/Setting/Category.php:24-28]().

Sources: [database/seeds/Settings.php](), [database/seeds/Currencies.php](), [database/seeds/Categories.php]()

---

# Page: Contacts, Items, and Master Data

# Contacts, Items, and Master Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Abstracts/View/Components/Contacts/Index.php](app/Abstracts/View/Components/Contacts/Index.php)
- [app/Abstracts/View/Components/Documents/Index.php](app/Abstracts/View/Components/Documents/Index.php)
- [app/BulkActions/Auth/Users.php](app/BulkActions/Auth/Users.php)
- [app/BulkActions/Banking/Accounts.php](app/BulkActions/Banking/Accounts.php)
- [app/BulkActions/Banking/Reconciliations.php](app/BulkActions/Banking/Reconciliations.php)
- [app/BulkActions/Banking/Transfers.php](app/BulkActions/Banking/Transfers.php)
- [app/BulkActions/Common/Companies.php](app/BulkActions/Common/Companies.php)
- [app/BulkActions/Common/Items.php](app/BulkActions/Common/Items.php)
- [app/BulkActions/Settings/Categories.php](app/BulkActions/Settings/Categories.php)
- [app/BulkActions/Settings/Currencies.php](app/BulkActions/Settings/Currencies.php)
- [app/BulkActions/Settings/Taxes.php](app/BulkActions/Settings/Taxes.php)
- [app/Events/Common/ContactCreated.php](app/Events/Common/ContactCreated.php)
- [app/Events/Common/ContactCreating.php](app/Events/Common/ContactCreating.php)
- [app/Events/Common/ContactDeleted.php](app/Events/Common/ContactDeleted.php)
- [app/Events/Common/ContactDeleting.php](app/Events/Common/ContactDeleting.php)
- [app/Events/Common/SearchStringApplied.php](app/Events/Common/SearchStringApplied.php)
- [app/Events/Common/SearchStringApplying.php](app/Events/Common/SearchStringApplying.php)
- [app/Http/Requests/Common/ReportShow.php](app/Http/Requests/Common/ReportShow.php)
- [app/Jobs/Common/CreateContact.php](app/Jobs/Common/CreateContact.php)
- [app/Jobs/Common/DeleteContact.php](app/Jobs/Common/DeleteContact.php)
- [app/Jobs/Common/UpdateContact.php](app/Jobs/Common/UpdateContact.php)
- [app/Listeners/Common/PreparingResponse.php](app/Listeners/Common/PreparingResponse.php)
- [app/Models/Common/Item.php](app/Models/Common/Item.php)
- [app/Traits/Contacts.php](app/Traits/Contacts.php)
- [app/Traits/Translations.php](app/Traits/Translations.php)
- [app/View/Components/Documents/Form/ItemButton.php](app/View/Components/Documents/Form/ItemButton.php)
- [app/View/Components/Form/Group/Account.php](app/View/Components/Form/Group/Account.php)
- [app/View/Components/Layouts/Admin/Head.php](app/View/Components/Layouts/Admin/Head.php)
- [app/View/Components/SearchString.php](app/View/Components/SearchString.php)
- [public/css/element.css](public/css/element.css)
- [resources/assets/js/components/AkauntingCompanyEdit.vue](resources/assets/js/components/AkauntingCompanyEdit.vue)
- [resources/assets/js/components/AkauntingContactCard.vue](resources/assets/js/components/AkauntingContactCard.vue)
- [resources/assets/js/components/AkauntingDocumentButton.vue](resources/assets/js/components/AkauntingDocumentButton.vue)
- [resources/assets/js/components/AkauntingEditItemColumns.vue](resources/assets/js/components/AkauntingEditItemColumns.vue)
- [resources/assets/js/components/AkauntingItemButton.vue](resources/assets/js/components/AkauntingItemButton.vue)
- [resources/assets/js/components/AkauntingModal.vue](resources/assets/js/components/AkauntingModal.vue)
- [resources/assets/js/components/AkauntingModalAddNew.vue](resources/assets/js/components/AkauntingModalAddNew.vue)
- [resources/assets/js/components/AkauntingSearch.vue](resources/assets/js/components/AkauntingSearch.vue)
- [resources/assets/js/components/AkauntingSelect.vue](resources/assets/js/components/AkauntingSelect.vue)
- [resources/assets/js/components/AkauntingSelectRemote.vue](resources/assets/js/components/AkauntingSelectRemote.vue)
- [resources/assets/js/components/Modal.vue](resources/assets/js/components/Modal.vue)
- [resources/assets/js/plugins/functions.js](resources/assets/js/plugins/functions.js)
- [resources/lang/en-GB/search_string.php](resources/lang/en-GB/search_string.php)
- [resources/views/components/contacts/form/general.blade.php](resources/views/components/contacts/form/general.blade.php)
- [resources/views/components/contacts/index/content.blade.php](resources/views/components/contacts/index/content.blade.php)
- [resources/views/components/contacts/show/buttons.blade.php](resources/views/components/contacts/show/buttons.blade.php)
- [resources/views/components/documents/form/company.blade.php](resources/views/components/documents/form/company.blade.php)
- [resources/views/components/documents/form/item-button.blade.php](resources/views/components/documents/form/item-button.blade.php)
- [resources/views/components/form/group/country.blade.php](resources/views/components/form/group/country.blade.php)
- [resources/views/components/form/group/select.blade.php](resources/views/components/form/group/select.blade.php)
- [resources/views/components/index/summary.blade.php](resources/views/components/index/summary.blade.php)
- [resources/views/components/search-string.blade.php](resources/views/components/search-string.blade.php)
- [resources/views/components/show/content/index.blade.php](resources/views/components/show/content/index.blade.php)
- [resources/views/components/show/summary/right.blade.php](resources/views/components/show/summary/right.blade.php)
- [resources/views/components/table/actions-mobile.blade.php](resources/views/components/table/actions-mobile.blade.php)
- [resources/views/purchases/vendors/show.blade.php](resources/views/purchases/vendors/show.blade.php)
- [resources/views/sales/customers/show.blade.php](resources/views/sales/customers/show.blade.php)

</details>



This page provides full technical documentation for the master data subsystems in Akaunting, specifically covering **Contacts** (Customers, Vendors, and Employees), the **Item Catalogue** (Products and Services), and their associated user interfaces, component interactions, and bulk actions.

---

## 1. Contact Management (Customers, Vendors, and Employees)

Contacts in Akaunting represent entities with whom the business interacts financially. They are managed through a unified underlying data structure differentiated by the `type` attribute or via dedicated traits.

### The Contact Model and Traits
The `App\Traits\Contacts` trait provides business logic for evaluating whether a given model instance represents a customer, vendor, or employee, alongside managing dynamic contact type configurations and address formatting [app/Traits/Contacts.php:5-103]().

- **Type Checking Functions**:
  - `isCustomer()`: Checks if the type matches configured customer types [app/Traits/Contacts.php:7-12]().
  - `isVendor()`: Checks if the type matches configured vendor types [app/Traits/Contacts.php:14-19]().
  - `isEmployee()`: Checks if the type matches configured employee types [app/Traits/Contacts.php:21-26]().
- **Address Formatting**:
  - `getFormattedAddress()`: Reads setting configuration (`default.address_format`) and interpolates placeholders such as `{city}`, `{country}`, `{state}`, and `{zip_code}` [app/Traits/Contacts.php:80-102]().

### Contact Job Pipelines
Modifications to contacts are executed through dedicated job classes following Akaunting's command-bus architecture:
- `App\Jobs\Common\CreateContact`: Handles validation, metadata assignment, and persistence for new contacts.
- `App\Jobs\Common\UpdateContact`: Processes updates to existing contact profiles.
- `App\Jobs\Common\DeleteContact`: Manages removal or soft-deleting of contact records.

### Views and Layouts
Contact show pages utilize dedicated Blade components. For example, the vendor show view (`resources/views/purchases/vendors/show.blade.php`) integrates layout wrappers, info slots, and action buttons [resources/views/purchases/vendors/show.blade.php:1-31](). Similarly, customer views use `resources/views/sales/customers/show.blade.php`. Form inputs are organized via composite partials like `resources/views/components/contacts/form/general.blade.php`.

```mermaid
graph TD
    A["Browser Request"] --> B["VendorController / CustomerController"]
    B --> C["CreateContact / UpdateContact Job"]
    C --> D["Contact Model"]
    D --> E["Database Persistence"]
    
    subclass App\Traits\Contacts
        style A fill:none
    end

    Sources: [app/Traits/Contacts.php:5-103](), [resources/views/purchases/vendors/show.blade.php:1-31]()
```

---

## 2. Item Catalogue

The Item catalogue handles products and services offered or procured by the organization, storing attributes such as sales prices, purchase prices, SKU, descriptions, and tax assignments.

### Item Model Structure
The `App\Models\Common\Item` model represents catalogue entries. It interfaces directly with invoice/bill line items through document relationships.

### Interactive Item Selection UI
When building documents, users can search or create items on the fly using `AkauntingItemButton.vue`:
- Renders a dropdown list of matching items with real-time filtering [resources/assets/js/components/AkauntingItemButton.vue:2-64]().
- Leverages `v-money` components to display formatted item prices [resources/assets/js/components/AkauntingItemButton.vue:38-45]().
- Provides a trigger to open an inline creation modal (`onItemCreate`) [resources/assets/js/components/AkauntingItemButton.vue:59-62]().

```mermaid
graph TD
    A["AkauntingItemButton.vue"] -->|User Types Query| B["sortedItems Computed Property"]
    B -->|Selects Item| C["onItemSelected Event"]
    A -->|Clicks Create New| D["onItemCreate Modal Trigger"]
    D --> E["AkauntingModalAddNew.vue"]

    Sources: [resources/assets/js/components/AkauntingItemButton.vue:1-66]()
```

---

## 3. Master Data UI Framework and Components

Master data forms rely on a hybrid Vue.js and Blade component architecture to provide smooth search, remote data loading, and modal creation workflows.

### Select Components (`AkauntingSelect` & `AkauntingSelectRemote`)
- `resources/assets/js/components/AkauntingSelect.vue`: Standard dropdown component wrapping Element UI's `<el-select>`, adding features like "Add New" footer slots and remote searching hooks [resources/assets/js/components/AkauntingSelect.vue:1-46]().
- `resources/assets/js/components/AkauntingSelectRemote.vue`: Optimized for large datasets, performing asynchronous queries against backend endpoints [resources/assets/js/components/AkauntingSelectRemote.vue:1-55]().
- `resources/views/components/form/group/select.blade.php`: Blade wrapper component deciding whether to instantiate `<akaunting-select>` or `<akaunting-select-remote>` based on configuration parameters [resources/views/components/form/group/select.blade.php:1-127]().

### Contact Card Component (`AkauntingContactCard`)
`AkauntingContactCard.vue` provides an interactive card interface for selecting documents' customers/vendors [resources/assets/js/components/AkauntingContactCard.vue:1-120](). It supports initial empty states with a "Create Contact" CTA, inline search filtering, and detailed summary views upon selection.

### Search and Filtering (`SearchString`)
The `App\View\Components\SearchString` component parses configuration files (e.g., `config/search-string.php`) to build multi-parameter filter tokens [app/View/Components/SearchString.php:1-88](). It interacts with `AkauntingSearch.vue` to render dynamic tag groups, operator selectors, and value inputs in index views [resources/assets/js/components/AkauntingSearch.vue:1-41]().

```mermaid
graph TD
    A["SearchString Blade Component"] -->|Reads config/search-string.php| B["App\View\Components\SearchString"]
    B -->|Renders Component View| C["AkauntingSearch.vue"]
    C -->|Applies Filter Tags| D["Eloquent Query Builder Scope"]

    Sources: [app/View/Components/SearchString.php:1-88](), [resources/assets/js/components/AkauntingSearch.vue:1-41]()
```

---

## 4. Bulk Actions and Batch Operations

Master data listings (such as items, customers, and vendors) support batch operations handled by the bulk action engine.

- **Batch Processors**: Classes such as `App\BulkActions\Common\Items` define allowed operations (e.g., enable, disable, delete, export) across multiple selected entity IDs.
- **Workflow**: 
  1. User selects records on the index data table.
  2. Submits action via `resources/views/components/table/actions-mobile.blade.php` or desktop equivalent.
  3. The corresponding bulk action class loops through collection IDs and executes state mutations or dispatches queue jobs.

```mermaid
graph TD
    A["Index Table Selection"] --> B["BulkAction Dispatcher"]
    B --> C["App\BulkActions\Common\Items"]
    C -->|Iterate Records| D["Model State Mutation / Deletion"]
    D --> E["Redirect with Success Notification"]

    Sources: [app/BulkActions/Common/Items.php]()
```

---

## Sources
- [app/Traits/Contacts.php:5-103]()
- [resources/views/purchases/vendors/show.blade.php:1-31]()
- [resources/assets/js/components/AkauntingItemButton.vue:1-66]()
- [resources/assets/js/components/AkauntingSelect.vue:1-46]()
- [resources/assets/js/components/AkauntingSelectRemote.vue:1-55]()
- [resources/assets/js/components/AkauntingContactCard.vue:1-120]()
- [resources/views/components/form/group/select.blade.php:1-127]()
- [app/View/Components/SearchString.php:1-88]()
- [resources/assets/js/components/AkauntingSearch.vue:1-41]()

---

# Page: Email, Notifications, and Scheduled Commands

# Email, Notifications, and Scheduled Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Console/Commands/BillReminder.php](app/Console/Commands/BillReminder.php)
- [app/Console/Commands/InvoiceReminder.php](app/Console/Commands/InvoiceReminder.php)
- [app/Console/Commands/RecurringCheck.php](app/Console/Commands/RecurringCheck.php)
- [app/Events/Document/DocumentRecurring.php](app/Events/Document/DocumentRecurring.php)
- [app/Events/Document/DocumentSending.php](app/Events/Document/DocumentSending.php)
- [app/Http/Controllers/Common/Uploads.php](app/Http/Controllers/Common/Uploads.php)
- [app/Http/Requests/Common/CustomMail.php](app/Http/Requests/Common/CustomMail.php)
- [app/Jobs/Banking/SendTransaction.php](app/Jobs/Banking/SendTransaction.php)
- [app/Jobs/Banking/SendTransactionAsCustomMail.php](app/Jobs/Banking/SendTransactionAsCustomMail.php)
- [app/Jobs/Document/SendDocument.php](app/Jobs/Document/SendDocument.php)
- [app/Jobs/Document/SendDocumentAsCustomMail.php](app/Jobs/Document/SendDocumentAsCustomMail.php)
- [app/Listeners/Document/SendDocumentRecurringNotification.php](app/Listeners/Document/SendDocumentRecurringNotification.php)
- [app/Notifications/Auth/Invitation.php](app/Notifications/Auth/Invitation.php)
- [app/Notifications/Auth/Reset.php](app/Notifications/Auth/Reset.php)
- [app/Notifications/Banking/Transaction.php](app/Notifications/Banking/Transaction.php)
- [app/Notifications/Common/DownloadCompleted.php](app/Notifications/Common/DownloadCompleted.php)
- [app/Notifications/Common/DownloadFailed.php](app/Notifications/Common/DownloadFailed.php)
- [app/Notifications/Common/ExportCompleted.php](app/Notifications/Common/ExportCompleted.php)
- [app/Notifications/Common/ExportFailed.php](app/Notifications/Common/ExportFailed.php)
- [app/Notifications/Common/ImportCompleted.php](app/Notifications/Common/ImportCompleted.php)
- [app/Notifications/Common/ImportFailed.php](app/Notifications/Common/ImportFailed.php)
- [app/Notifications/Email/InvalidEmail.php](app/Notifications/Email/InvalidEmail.php)
- [app/Notifications/Portal/PaymentReceived.php](app/Notifications/Portal/PaymentReceived.php)
- [app/Notifications/Purchase/Bill.php](app/Notifications/Purchase/Bill.php)
- [app/Notifications/Sale/Invoice.php](app/Notifications/Sale/Invoice.php)
- [app/Traits/Recurring.php](app/Traits/Recurring.php)
- [app/Traits/Uploads.php](app/Traits/Uploads.php)
- [app/Utilities/Recurring.php](app/Utilities/Recurring.php)
- [app/View/Components/Form/Group/Attachment.php](app/View/Components/Form/Group/Attachment.php)
- [resources/lang/az-AZ/accounts.php](resources/lang/az-AZ/accounts.php)
- [resources/lang/bs-BA/email_templates.php](resources/lang/bs-BA/email_templates.php)
- [resources/lang/bs-BA/payments.php](resources/lang/bs-BA/payments.php)
- [resources/lang/bs-BA/revenues.php](resources/lang/bs-BA/revenues.php)
- [resources/lang/ca-ES/header.php](resources/lang/ca-ES/header.php)
- [resources/lang/en-AU/email_templates.php](resources/lang/en-AU/email_templates.php)
- [resources/lang/en-GB/email_templates.php](resources/lang/en-GB/email_templates.php)
- [resources/lang/en-GB/notifications.php](resources/lang/en-GB/notifications.php)
- [resources/lang/en-US/countries.php](resources/lang/en-US/countries.php)
- [resources/lang/en-US/customers.php](resources/lang/en-US/customers.php)
- [resources/lang/en-US/documents.php](resources/lang/en-US/documents.php)
- [resources/lang/en-US/email_templates.php](resources/lang/en-US/email_templates.php)
- [resources/lang/en-US/import.php](resources/lang/en-US/import.php)
- [resources/lang/en-US/modules.php](resources/lang/en-US/modules.php)
- [resources/lang/en-US/notifications.php](resources/lang/en-US/notifications.php)
- [resources/lang/en-US/portal.php](resources/lang/en-US/portal.php)
- [resources/lang/en-US/validation.php](resources/lang/en-US/validation.php)
- [resources/lang/id-ID/countries.php](resources/lang/id-ID/countries.php)
- [resources/lang/is-IS/email_templates.php](resources/lang/is-IS/email_templates.php)
- [resources/lang/lt-LT/email_templates.php](resources/lang/lt-LT/email_templates.php)
- [resources/views/vendor/mail/html/message.blade.php](resources/views/vendor/mail/html/message.blade.php)
- [resources/views/vendor/mail/markdown/message.blade.php](resources/views/vendor/mail/markdown/message.blade.php)
- [resources/views/vendor/notifications/email.blade.php](resources/views/vendor/notifications/email.blade.php)
- [tests/Feature/Commands/RecurringCheckTest.php](tests/Feature/Commands/RecurringCheckTest.php)

</details>



This section documents the infrastructure powering outbound communications in Akaunting, including mail configuration, dynamic email templates, the abstract notification system, automated document reminders, recurring transaction/document checks, and console command scheduling.

---

## 1. Mail Settings and Email Templates

Akaunting manages email delivery settings dynamically per company and application-wide via key-value settings. Email content is decoupled from application logic using template aliases stored in language files and retrieved through the `App\Models\Setting\EmailTemplate` model.

Templates support dynamic substitution tags (such as `{invoice_number}`, `{invoice_total}`, `{customer_name}`, and `{company_name}`) which are parsed at runtime when notifications are built.

*   Template definitions and localized subject/body strings: `[resources/lang/en-GB/email_templates.php:1-64]()`
*   Template alias lookup: `[app/Notifications/Sale/Invoice.php:53-53]()`

---

## 2. Notification Abstraction and Notification Classes

All notifications extend the base `App\Abstracts\Notification` class, providing unified support for multi-channel dispatch (Email via `toMail()` and database/UI dashboard logs via `toArray()`).

### Concrete Notification Classes

*   **`App\Notifications\Sale\Invoice`**: Handles outgoing sales invoices, reminders, and recurring notices [app/Notifications/Sale/Invoice.php:13-166](). It supports PDF attachment generation (`storeDocumentPdfAndGetPath`), media attachments, and tag replacement mappings (`getTags()` and `getTagsReplacement()`).
*   **`App\Notifications\Purchase\Bill`**: Manages purchase bill notices and reminders [app/Notifications/Purchase\Bill.php:1-114]().
*   **`App\Notifications\Portal\PaymentReceived`**: Sends payment receipts to customers when revenue transactions are recorded [app/Notifications/Portal\PaymentReceived.php:1-152]().

```mermaid
graph TD
    subgraph "Notification System Architecture"
        BaseNotification["App\\Abstracts\\Notification"] --> SaleInvoice["App\\Notifications\\Sale\\Invoice"]
        BaseNotification --> PurchaseBill["App\\Notifications\\Purchase\\Bill"]
        BaseNotification --> PortalPayment["App\\Notifications\\Portal\\PaymentReceived"]
        
        SaleInvoice --> ToMail["toMail(): MailMessage + Attachments"]
        SaleInvoice --> ToArray["toArray(): Database Notification Payload"]
        SaleInvoice --> Tags["getTagsReplacement(): Tag Interpolation"]
    end
```
*Sources: [app/Notifications/Sale/Invoice.php:13-166](), [app/Notifications/Purchase\Bill.php:1-114](), [app/Notifications/Portal\PaymentReceived.php:1-152]()*

---

## 3. Invoice and Bill Reminders

Automated background commands scan the database for unpaid or overdue documents and dispatch reminders based on company-level schedules.

### Console Commands

*   **`App\Console\Commands\InvoiceReminder`** (`reminder:invoice`): Scans active companies where invoices fall within the review window (`subMonth()` to `addWeek()`) [app/Console/Commands/InvoiceReminder.php:34-53](). It checks `setting('schedule.send_invoice_reminder')`, parses configured day offsets (`setting('schedule.invoice_days')`), and fires the `DocumentReminded` event [app/Console/Commands/InvoiceReminder.php:61-97]().
*   **`App\Console\Commands\BillReminder`** (`reminder:bill`): Performs equivalent checks for purchase bills [app/Console/Commands/BillReminder.php:34-99]().

```mermaid
graph TD
    subgraph "Reminder Command Pipeline"
        Cmd["reminder:invoice / reminder:bill"] --> QueryCompanies["Company::whereHas(...)"]
        QueryCompanies --> CheckSetting["setting('schedule.send_invoice_reminder')"]
        CheckSetting --> ParseDays["Explode setting('schedule.invoice_days')"]
        ParseDays --> QueryDocs["Document::invoice().accrued().notPaid().due($date)"]
        QueryDocs --> FireEvent["event(new DocumentReminded($doc, Notification::class))"]
    end
```
*Sources: [app/Console/Commands/InvoiceReminder.php:34-99](), [app/Console/Commands/BillReminder.php:34-99]()*

---

## 4. Recurring Checks and Rules Engine

Recurring invoices, bills, and transactions are governed by the `App\Console\Commands\RecurringCheck` console command (`recurring:check`) combined with the `App\Traits\Recurring` trait [app/Console/Commands/RecurringCheck.php:19-214](), [app/Traits/Recurring.php:1-181]().

### Workflow and Execution

1.  **Cursor iteration**: Iterates through active `Recurring` schedules across all companies (`Recurring::active()->allCompanies()->cursor()`) [app/Console/Commands/RecurringCheck.php:51-57]().
2.  **Company Health Check**: Skips or prunes schedules for disabled companies or companies with no active users in the last 3 months [app/Console/Commands/RecurringCheck.php:77-105]().
3.  **Recurrence Transformation**: Utilizes the `recurr/recurr` library (`Recurr\Rule` and `ArrayTransformer`) to calculate scheduled dates [app/Traits/Recurring.php:98-126]().
4.  **Model Instantiation**: Clones template items/totals and persists the new instance within a database transaction [app/Console/Commands/RecurringCheck.php:171-195]().
5.  **Event Dispatch**: Dispatches creation and recurring events (e.g., `DocumentCreated` and `DocumentRecurring`) [app/Console/Commands/RecurringCheck.php:180-186]().

```mermaid
graph TD
    subgraph "Recurring Execution Pipeline"
        RecurringCmd["RecurringCheck::handle()"] --> FetchSchedules["Recurring::active()->allCompanies()"]
        FetchSchedules --> ValidateCompany["Verify Company Enabled & Active Users"]
        ValidateCompany --> GetSchedules["RecurringCheck::getRemainingSchedules()"]
        GetSchedules --> TransformRule["ArrayTransformer->transform(Rule)"]
        TransformRule --> RecurMethod["RecurringCheck::recur($template, $schedule_date)"]
        RecurMethod --> DBTrans["DB::transaction()"]
        DBTrans --> CloneModel["Clone Template Model & Relations"]
        CloneModel --> FireEvents["event(new DocumentRecurring($model))"]
        FireEvents --> NotifyListener["SendDocumentRecurringNotification"]
    end
```
*Sources: [app/Console/Commands/RecurringCheck.php:40-195](), [app/Traits/Recurring.php:98-126](), [app/Listeners/Document/SendDocumentRecurringNotification.php:1-58]()*

---

## 5. Console Scheduler

Scheduled commands are registered in Laravel's console kernel. The scheduler executes reminder checks and recurring generation daily:

*   `reminder:invoice`: Dispatches invoice overdue reminders.
*   `reminder:bill`: Dispatches bill reminders.
*   `recurring:check`: Generates recurring invoices, bills, and transactions.
*   `recurring:check --prune`: Cleans up schedules for dormant or orphaned companies.

*Sources: [app/Console/Commands/RecurringCheck.php:26-26](), [app/Console/Commands/InvoiceReminder.php:20-20](), [app/Console/Commands/BillReminder.php:20-20]()*

---

# Page: Reporting, Dashboards, and Data Exchange

# Reporting, Dashboards, and Data Exchange

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Abstracts/Import.php](app/Abstracts/Import.php)
- [app/Abstracts/Listeners/Report.php](app/Abstracts/Listeners/Report.php)
- [app/Abstracts/Report.php](app/Abstracts/Report.php)
- [app/Abstracts/Widget.php](app/Abstracts/Widget.php)
- [app/Events/Import/RowPreparing.php](app/Events/Import/RowPreparing.php)
- [app/Exports/Banking/Transactions.php](app/Exports/Banking/Transactions.php)
- [app/Exports/Common/Items.php](app/Exports/Common/Items.php)
- [app/Exports/Purchases/Vendors.php](app/Exports/Purchases/Vendors.php)
- [app/Exports/Settings/Categories.php](app/Exports/Settings/Categories.php)
- [app/Exports/Settings/Taxes.php](app/Exports/Settings/Taxes.php)
- [app/Http/Controllers/Common/Widgets.php](app/Http/Controllers/Common/Widgets.php)
- [app/Http/Requests/Common/ItemTax.php](app/Http/Requests/Common/ItemTax.php)
- [app/Http/Requests/Common/Widget.php](app/Http/Requests/Common/Widget.php)
- [app/Imports/Banking/Transactions.php](app/Imports/Banking/Transactions.php)
- [app/Imports/Banking/Transfers.php](app/Imports/Banking/Transfers.php)
- [app/Imports/Common/Items.php](app/Imports/Common/Items.php)
- [app/Imports/Common/Sheets/ItemTaxes.php](app/Imports/Common/Sheets/ItemTaxes.php)
- [app/Imports/Common/Sheets/Items.php](app/Imports/Common/Sheets/Items.php)
- [app/Imports/Purchases/Vendors.php](app/Imports/Purchases/Vendors.php)
- [app/Imports/Settings/Categories.php](app/Imports/Settings/Categories.php)
- [app/Imports/Settings/Taxes.php](app/Imports/Settings/Taxes.php)
- [app/Listeners/Report/AddContacts.php](app/Listeners/Report/AddContacts.php)
- [app/Listeners/Update/V31/Version315.php](app/Listeners/Update/V31/Version315.php)
- [app/Reports/ExpenseSummary.php](app/Reports/ExpenseSummary.php)
- [app/Reports/IncomeExpenseSummary.php](app/Reports/IncomeExpenseSummary.php)
- [app/Reports/IncomeSummary.php](app/Reports/IncomeSummary.php)
- [app/Reports/ProfitLoss.php](app/Reports/ProfitLoss.php)
- [app/Reports/TaxSummary.php](app/Reports/TaxSummary.php)
- [app/Traits/Charts.php](app/Traits/Charts.php)
- [app/Traits/DateTime.php](app/Traits/DateTime.php)
- [app/Traits/Import.php](app/Traits/Import.php)
- [app/Traits/SearchString.php](app/Traits/SearchString.php)
- [app/Widgets/AccountBalance.php](app/Widgets/AccountBalance.php)
- [app/Widgets/CashFlow.php](app/Widgets/CashFlow.php)
- [app/Widgets/Currencies.php](app/Widgets/Currencies.php)
- [app/Widgets/ExpensesByCategory.php](app/Widgets/ExpensesByCategory.php)
- [app/Widgets/Payables.php](app/Widgets/Payables.php)
- [app/Widgets/ProfitLoss.php](app/Widgets/ProfitLoss.php)
- [app/Widgets/Receivables.php](app/Widgets/Receivables.php)
- [resources/assets/js/components/AkauntingWidget.vue](resources/assets/js/components/AkauntingWidget.vue)
- [resources/assets/js/views/common/dashboards.js](resources/assets/js/views/common/dashboards.js)
- [resources/lang/en-GB/widgets.php](resources/lang/en-GB/widgets.php)
- [resources/views/common/dashboards/show.blade.php](resources/views/common/dashboards/show.blade.php)
- [resources/views/livewire/menu/notifications.blade.php](resources/views/livewire/menu/notifications.blade.php)
- [resources/views/reports/tax_summary/content/footer.blade.php](resources/views/reports/tax_summary/content/footer.blade.php)
- [resources/views/vendor/apexcharts/script.blade.php](resources/views/vendor/apexcharts/script.blade.php)
- [resources/views/widgets/currencies.blade.php](resources/views/widgets/currencies.blade.php)
- [resources/views/widgets/receivables_payables.blade.php](resources/views/widgets/receivables_payables.blade.php)

</details>



## Purpose and Scope

This section provides a high-level architectural overview of Akaunting's analytics, dashboard visualization, and data exchange subsystems. These components enable users to generate financial statements, monitor business metrics through interactive widgets via Apexcharts, and perform bulk data movement through Excel-based import and export pipelines.

The architecture relies on abstract base classes, event listeners for dynamic filtering, and integration with third-party packages such as `Maatwebsite\Excel` and `akaunting/apexcharts`. 

For deep technical details, refer to the following child pages:
- [Report Engine](#7.1)
- [Dashboards and Widgets](#7.2)
- [Import and Export Pipelines](#7.3)
- [REST API Layer](#7.4)

---

## 7.1 Report Engine

The Report Engine serves as the core analytical framework for generating financial statements, tax summaries, and income/expense breakdowns. At its foundation is the abstract `App\Abstracts\Report` class [app/Abstracts/Report.php:29-30](), which establishes standard properties for financial data aggregation, chart generation (`bar` and `donut`), view resolution, and date range handling.

Concrete report implementations, such as `App\Reports\ProfitLoss` [app/Reports/ProfitLoss.php:14-15]() and `App\Reports\TaxSummary` [app/Reports/TaxSummary.php:14-15](), extend this base class to define specific data queries, table layouts, and custom calculation routines (e.g., gross and net profit computations). Report listeners (`App\Abstracts\Listeners\Report`) [app/Abstracts/Listeners\Report.php:13-14]() subscribe to framework events (`FilterShowing`, `FilterApplying`, `GroupShowing`) to dynamically populate dropdown selections like accounts, categories, and customer lists.

```mermaid
graph TD
    A["Request"] --> B["App\Abstracts\Report"]
    B --> C["App\Reports\ProfitLoss"]
    B --> D["App\Reports\TaxSummary"]
    B --> E["App\Abstracts\Listeners\Report"]
    E --> F["FilterShowing / FilterApplying"]
    C --> G["Data Aggregation & Set Totals"]
    D --> G
```
*Sources: [app/Abstracts/Report.php:29-115](), [app/Reports/ProfitLoss.php:14-48](), [app/Abstracts/Listeners/Report.php:13-38]()*

For complete documentation on report customization, Blade tables, and export options, see [Report Engine](#7.1).

---

## 7.2 Dashboards and Widgets

Akaunting features a customizable dashboard and widget layout system managed by the `Dashboard` and `Widget` Eloquent models. The widget architecture is anchored by the abstract `App\Abstracts\Widget` base class, which standardizes data fetching, setting overrides, and view rendering.

Built-in analytical widgets include `App\Widgets\CashFlow` [app/Widgets/CashFlow.php:13-15]() and `App\Widgets\ExpensesByCategory` [app/Widgets/ExpensesByCategory.php:8-9](), both of which utilize the `App\Traits\Charts` trait [app/Traits/Charts.php:8-9]() to compile dataset values for rendering. On the presentation layer, the Vue component `akaunting-widget` [resources/assets/js/components/AkauntingWidget.vue:101-102]() handles widget creation, inline setting modifications, and modal form validation.

```mermaid
graph TD
    A["Dashboard Model"] --> B["App\Abstracts\Widget"]
    B --> C["App\Widgets\CashFlow"]
    B --> D["App\Widgets\ExpensesByCategory"]
    C --> E["App\Traits\Charts"]
    D --> E
    B --> F["akaunting-widget Vue Component"]
```
*Sources: [app/Abstracts/Widget.php](), [app/Widgets/CashFlow.php:13-38](), [app/Widgets/ExpensesByCategory.php:8-27](), [app/Traits/Charts.php:8-27](), [resources/assets/js/components/AkauntingWidget.vue:1-90]*

For details on configuring widgets, creating custom classes, and handling chart formatters, see [Dashboards and Widgets](#7.2).

---

## 7.3 Import and Export Pipelines

Data exchange functionality relies on robust import and export pipelines built on top of `Maatwebsite\Excel`. The abstract `App\Import` class [app/Abstracts/Import.php:27-28]() implements chunk reading, heading row detection, and row mapping interfaces (`WithChunkReading`, `WithHeadingRow`, `WithMapping`, `ToModel`) [app/Abstracts/Import.php:27-28]().

During imports, the `map()` method [app/Abstracts/Import.php:48-93]() sanitizes row encoding, assigns tenant `company_id` values, resolves creator IDs, and normalizes date formats [app/Abstracts/Import.php:71-86](). Helper traits such as `App\Traits\Import` [app/Traits/Import.php:34-36]() handle complex relational lookups, resolving foreign keys like `account_id`, `category_id`, and `contact_id` from names, emails, or account numbers.

```mermaid
graph TD
    A["Excel Upload File"] --> B["App\Abstracts\Import"]
    B --> C["Maatwebsite\Excel Batching"]
    C --> D["App\Traits\Import Lookup Helpers"]
    D --> E["Database Insertion / Validation"]
```
*Sources: [app/Abstracts/Import.php:27-93](), [app/Traits/Import.php:34-82]*

For deep dives into per-entity importers, sample XLSX generation, date/money normalisation, and background queue notifications, see [Import and Export Pipelines](#7.3).

---

## 7.4 REST API Layer

Akaunting provides a secure REST API layer enabling external applications to interact with core entities such as documents, transactions, contacts, companies, and system settings. Authentication is handled via Laravel Sanctum tokens, ensuring secure multi-tenant request isolation.

Controller endpoints process incoming JSON payloads, validated via dedicated FormRequests, and return transformed data using Eloquent API Resources.

For route definitions, authentication middleware, and resource schemas, see [REST API Layer](#7.4).

---

# Page: Report Engine

# Report Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Abstracts/Listeners/Report.php](app/Abstracts/Listeners/Report.php)
- [app/Abstracts/Report.php](app/Abstracts/Report.php)
- [app/Exports/Common/Reports.php](app/Exports/Common/Reports.php)
- [app/Http/Livewire/Menu/Favorite.php](app/Http/Livewire/Menu/Favorite.php)
- [app/Http/Livewire/Menu/Favorites.php](app/Http/Livewire/Menu/Favorites.php)
- [app/Http/Livewire/Report/Pin.php](app/Http/Livewire/Report/Pin.php)
- [app/Http/Livewire/Report/Pins.php](app/Http/Livewire/Report/Pins.php)
- [app/Listeners/Report/AddAccounts.php](app/Listeners/Report/AddAccounts.php)
- [app/Listeners/Report/AddBasis.php](app/Listeners/Report/AddBasis.php)
- [app/Listeners/Report/AddContacts.php](app/Listeners/Report/AddContacts.php)
- [app/Listeners/Report/AddCustomers.php](app/Listeners/Report/AddCustomers.php)
- [app/Listeners/Report/AddDate.php](app/Listeners/Report/AddDate.php)
- [app/Listeners/Report/AddDiscount.php](app/Listeners/Report/AddDiscount.php)
- [app/Listeners/Report/AddExpenseCategories.php](app/Listeners/Report/AddExpenseCategories.php)
- [app/Listeners/Report/AddIncomeCategories.php](app/Listeners/Report/AddIncomeCategories.php)
- [app/Listeners/Report/AddIncomeExpenseCategories.php](app/Listeners/Report/AddIncomeExpenseCategories.php)
- [app/Listeners/Report/AddPeriod.php](app/Listeners/Report/AddPeriod.php)
- [app/Listeners/Report/AddSearchString.php](app/Listeners/Report/AddSearchString.php)
- [app/Listeners/Report/AddVendors.php](app/Listeners/Report/AddVendors.php)
- [app/Listeners/Update/V30/Version3013.php](app/Listeners/Update/V30/Version3013.php)
- [app/Listeners/Update/V30/Version3014.php](app/Listeners/Update/V30/Version3014.php)
- [app/Listeners/Update/V32/Version322.php](app/Listeners/Update/V32/Version322.php)
- [app/Providers/Event.php](app/Providers/Event.php)
- [app/Reports/DiscountSummary.php](app/Reports/DiscountSummary.php)
- [app/Reports/ExpenseSummary.php](app/Reports/ExpenseSummary.php)
- [app/Reports/IncomeExpenseSummary.php](app/Reports/IncomeExpenseSummary.php)
- [app/Reports/IncomeSummary.php](app/Reports/IncomeSummary.php)
- [app/Reports/ProfitLoss.php](app/Reports/ProfitLoss.php)
- [app/Reports/TaxSummary.php](app/Reports/TaxSummary.php)
- [app/Traits/DateTime.php](app/Traits/DateTime.php)
- [app/Traits/SearchString.php](app/Traits/SearchString.php)
- [config/livewire.php](config/livewire.php)
- [resources/views/common/reports/index.blade.php](resources/views/common/reports/index.blade.php)
- [resources/views/components/index/default.blade.php](resources/views/components/index/default.blade.php)
- [resources/views/components/index/disable.blade.php](resources/views/components/index/disable.blade.php)
- [resources/views/components/reports/detail/table.blade.php](resources/views/components/reports/detail/table.blade.php)
- [resources/views/components/reports/detail/table/footer.blade.php](resources/views/components/reports/detail/table/footer.blade.php)
- [resources/views/components/reports/detail/table/header.blade.php](resources/views/components/reports/detail/table/header.blade.php)
- [resources/views/components/reports/detail/table/row.blade.php](resources/views/components/reports/detail/table/row.blade.php)
- [resources/views/components/reports/filter.blade.php](resources/views/components/reports/filter.blade.php)
- [resources/views/components/reports/summary.blade.php](resources/views/components/reports/summary.blade.php)
- [resources/views/components/reports/summary/table.blade.php](resources/views/components/reports/summary/table.blade.php)
- [resources/views/components/reports/summary/table/body.blade.php](resources/views/components/reports/summary/table/body.blade.php)
- [resources/views/components/reports/summary/table/row.blade.php](resources/views/components/reports/summary/table/row.blade.php)
- [resources/views/livewire/report/pin.blade.php](resources/views/livewire/report/pin.blade.php)
- [resources/views/livewire/report/pins.blade.php](resources/views/livewire/report/pins.blade.php)
- [resources/views/reports/profit_loss/content/footer.blade.php](resources/views/reports/profit_loss/content/footer.blade.php)
- [resources/views/reports/profit_loss/content/header.blade.php](resources/views/reports/profit_loss/content/header.blade.php)
- [resources/views/reports/profit_loss/table/footer.blade.php](resources/views/reports/profit_loss/table/footer.blade.php)
- [resources/views/reports/tax_summary/content/footer.blade.php](resources/views/reports/tax_summary/content/footer.blade.php)
- [resources/views/reports/tax_summary/content/header.blade.php](resources/views/reports/tax_summary/content/header.blade.php)
- [resources/views/reports/tax_summary/table/footer.blade.php](resources/views/reports/tax_summary/table/footer.blade.php)
- [resources/views/vendor/money/components/money.blade.php](resources/views/vendor/money/components/money.blade.php)
- [tests/Feature/Common/ReportsTest.php](tests/Feature/Common/ReportsTest.php)

</details>



## Purpose and Scope
The Report Engine is a core analytics and financial reporting subsystem within Akaunting. It provides an extensible, event-driven framework for generating, filtering, grouping, rendering, and exporting financial reports such as Profit & Loss, Tax Summaries, and Income/Expense breakdowns. This page details the architectural design of the abstract `Report` class, concrete financial report implementations, the event-driven listener architecture used for dynamic filtering and categorization, Blade rendering structures, and the export pipeline.

---

## 1. Abstract Report Architecture (`App\Abstracts\Report`)

At the heart of the reporting system is the abstract base class `App\Abstracts\Report` [app/Abstracts/Report.php:29](). Every financial report in Akaunting extends this class, inheriting standard initialization sequences, chart generation capabilities via ApexCharts [app/Abstracts/Report.php:5](), date-handling traits [app/Abstracts/Report.php:21](), search string parsing [app/Abstracts/Report.php:22](), and localization utilities [app/Abstracts/Report.php:23]().

### Core Properties and Lifecycle
When a report controller instantiates a concrete report subclass, the constructor accepts an optional `App\Models\Common\Report` database model instance and triggers the data loading pipeline [app/Abstracts/Report.php:97-112]().

*   `$model`: The persisted report configuration model instance [app/Abstracts/Report.php:33]().
*   `$tables`: Associative array defining the data tables/sections rendered in the report view [app/Abstracts/Report.php:53]().
*   `$dates`: Array of formatted date periods or intervals generated by financial year/range settings [app/Abstracts/Report.php:55]().
*   `$row_values`: Multi-dimensional array storing calculated metric totals keyed by table, row ID, and date [app/Abstracts/Report.php:59]().
*   `$footer_totals`: Aggregated totals across all rows per date column [app/Abstracts/Report.php:61]().

The initialization lifecycle managed by `load()` executes the following sequence [app/Abstracts/Report.php:116-129]():
1. `setYear()`: Establishes active financial periods.
2. `setViews()`: Registers Blade view template overrides.
3. `setTables()`: Defines the primary table sections.
4. `setDates()`: Configures reporting intervals (weekly, monthly, quarterly, yearly).
5. `setFilters()`: Pulls active filters via event listeners.
6. `setRows()`: Populates row definitions based on active grouping.
7. `loadData()`: Fires `DataLoading`, executes abstract `setData()`, and fires `DataLoaded` [app/Abstracts/Report.php:131-138]().

```mermaid
graph TD
    Controller["ReportController"] -->|Instantiates| ConcreteReport["Concrete Report Class (e.g. ProfitLoss)"]
    ConcreteReport -->|Calls constructor| AbstractReport["App\Abstracts\Report"]
    AbstractReport -->|load()| SetYear["setYear()"]
    AbstractReport -->|load()| SetViews["setViews()"]
    AbstractReport -->|load()| SetTables["setTables()"]
    AbstractReport -->|load()| SetDates["setDates()"]
    AbstractReport -->|load()| SetFilters["setFilters()"]
    AbstractReport -->|load()| SetRows["setRows()"]
    AbstractReport -->|loadData()| EventLoading["event(new DataLoading)"]
    EventLoading --> SetData["setData() (Abstract)"]
    SetData --> EventLoaded["event(new DataLoaded)"]
```
*Sources: [app/Abstracts/Report.php:29-138](), [app/Abstracts/Report.php:116-138]()*

---

## 2. Built-in Reports: Profit & Loss and Tax Summary

Concrete reports implement the abstract `setData()` method to aggregate transactions and documents according to accounting standards (cash vs. accrual basis).

### Profit & Loss Report (`App\Reports\ProfitLoss`)
The `ProfitLoss` report (`[app/Reports/ProfitLoss.php:14]()`) aggregates incomes, direct costs (COGS), and expenses.
*   **Cash Basis**: Queries `Transaction::INCOME_TYPE` and `Transaction::EXPENSE_TYPE` filtered by payment date (`paid_at`) and categorized accordingly [app/Reports/ProfitLoss.php:52-70]().
*   **Accrual Basis**: Incorporates documents (`Document::INVOICE_TYPE` and `Document::BILL_TYPE`) via `getDocumentQuery()`, reflecting recurring schedules using `Recurring::reflect()`, alongside non-document transactions [app/Reports/ProfitLoss.php:71-124]().
*   **Calculations**: Computes gross profit (`income - direct_costs`) and net profit dynamically across reporting periods [app/Reports/ProfitLoss.php:126-127]().

### Tax Summary Report (`App\Reports\TaxSummary`)
The `TaxSummary` report (`[app/Reports/TaxSummary.php:14]()`) groups data by tax rates and withholding configurations.
*   Tables are dynamically established based on enabled `Tax` models (`[app/Reports/TaxSummary.php:39-46]()`).
*   `setData()` handles cash-basis tax collection via paid invoices/bills and accrual-basis tax accumulation via issued documents (`[app/Reports/TaxSummary.php:48-100]()`).
*   `setTotals()` evaluates item-level and transaction-level tax codes (`code != 'tax'`), normalizes currencies using `convertToDefault()`, and assigns figures to row values and footer totals (`[app/Reports/TaxSummary.php:102-169]`).

```mermaid
graph TD
    ProfitLoss["App\Reports\ProfitLoss"] -->|Cash Basis| TxQuery["Transaction Queries (paid_at)"]
    ProfitLoss -->|Accrual Basis| DocQuery["Document & Transaction Queries (issued_at)"]
    DocQuery --> Recur["Recurring::reflect()"]
    ProfitLoss --> Calc["setGrossProfit() & setNetProfit()"]

    TaxSummary["App\Reports\TaxSummary"] --> TaxTables["Tax::enabled()->pluck('name')"]
    TaxSummary --> TaxData["setTotals() parsing Document/Transaction Tax Totals"]
    TaxData --> Currency["convertToDefault()"]
```
*Sources: [app/Reports/ProfitLoss.php:14-128](), [app/Reports/TaxSummary.php:14-100]()*

---

## 3. Report Event Listeners and Filtering Pipeline

To maintain modularity, report filters, groups, and row structures are populated dynamically via Laravel event listeners registered in `App\Providers\Event` (`[app/Providers/Event.php:141-158]()`).

### Listener Architecture
Abstract listener `App\Abstracts\Listeners\Report` (`[app/Abstracts/Listeners\Report.php:13]`) handles lifecycle events including `FilterShowing`, `FilterApplying`, `GroupShowing`, `GroupApplying`, and `RowsShowing` (`[app/Abstracts/Listeners\Report.php:19-25]()`).

Concrete listeners such as `App\Listeners\Report\AddIncomeExpenseCategories` (`[app/Listeners/Report/AddIncomeExpenseCategories.php:11]()`) bind specific report classes (e.g., `ProfitLoss`, `IncomeExpenseSummary`) to filter options and row generators:
*   **`handleFilterShowing`**: Attaches category multiselect filters and route mapping (`[app/Listeners/Report/AddIncomeExpenseCategories.php:25-36]()`).
*   **`handleGroupShowing`**: Registers grouping options such as `category` (`[app/Listeners/Report/AddIncomeExpenseCategories.php:44-51]()`).
*   **`handleRowsShowing`**: Queries underlying database models, establishing row names, values, and hierarchical tree nodes (`[app/Listeners/Report/AddIncomeExpenseCategories.php:59-74]()`).

```mermaid
graph TD
    SubscribedEvents["Event Service Provider Subscriber List"] -->|Listens to| FilterEvt["FilterShowing / RowsShowing"]
    FilterEvt --> BaseListener["App\Abstracts\Listeners\Report"]
    BaseListener --> SkipCheck["skipThisClass($event)"]
    SkipCheck --> ConcreteListener["App\Listeners\Report\AddIncomeExpenseCategories"]
    ConcreteListener -->|Populates| Filters["$event->class->filters"]
    ConcreteListener -->|Populates| Rows["$event->class->row_values / row_names"]
```
*Sources: [app/Providers/Event.php:141-158](), [app/Abstracts/Listeners\Report.php:13-38](), [app/Listeners/Report/AddIncomeExpenseCategories.php:11-74]()*

---

## 4. Report Blade Tables and Views

Reports render through a hierarchical Blade template structure. The master index view (`resources/views/common/reports/index.blade.php`) lists available reports categorized by accounting domain, supporting UI pinning via livewire components (`livewire:report.pins`) and contextual actions [resources/views/common/reports/index.blade.php:1-94]().

### Detail View Components
Detail reports utilize modular Blade partials and components registered in the report's `$views` array [app/Reports/ProfitLoss.php:30-39]():
*   **Header**: Renders date period columns and column header titles (`resources/views/reports/profit_loss/content/header.blade.php`) [resources/views/reports/profit_loss/content/header.blade.php:1-19]().
*   **Rows**: Iterates through grouped entities, applying money formatters (`<x-money>`) and CSS alignment classes (`$class->column_name_width`, `$class->column_value_width`).
*   **Footer**: Computes net profit/loss or balance summaries, rendering negative figures inside parentheses with red warning text (`resources/views/reports/profit_loss/content/footer.blade.php`) [resources/views/reports/profit_loss/content/footer.blade.php:1-30]().

```mermaid
graph TD
    IndexView["resources/views/common/reports/index.blade.php"] -->|Renders| ReportCard["Report Item & Pin Livewire Component"]
    ReportCard --> ShowRoute["reports.show Route"]
    ShowRoute --> DetailView["Report Detail Template"]
    DetailView --> HeaderPart["detail.content.header"]
    DetailView --> TableRows["detail.table.row"]
    DetailView --> FooterPart["detail.content.footer"]
    FooterPart --> MoneyComponent["<x-money> / formatting"]
```
*Sources: [resources/views/common/reports/index.blade.php:1-94](), [app/Reports/ProfitLoss.php:30-39](), [resources/views/reports/profit_loss/content/footer.blade.php:1-30]()*

---

## 5. Report Export Pipeline

Reports can be exported to spreadsheet formats (Excel/CSV) using the export utility `App\Exports\Common\Reports` (`[app/Exports/Common/Reports.php]()`). 
*   The export runner invokes the active report's data loading lifecycle, collects table headings, row names, calculated period metrics, and footer sums, and serializes them using the Maatwebsite Excel abstraction layer (`App\Utilities\Export`).
*   Exports respect active date filters, search parameters, and multi-currency conversions established during report calculation.

```mermaid
graph TD
    ExportController["Export Controller"] -->|Instantiates| ExportClass["App\Exports\Common\Reports"]
    ExportClass -->|Loads Report| ReportInstance["Report Class Instance"]
    ReportInstance -->|Retrieves| Tables["Tables, Rows, & Footer Totals"]
    Tables --> Serializer["Maatwebsite Excel Exporter"]
    Serializer --> Download["Generated File Download"]
```
*Sources: [app/Abstracts/Report.php:15](), [app/Exports/Common/Reports.php]()*

---

# Page: Dashboards and Widgets

# Dashboards and Widgets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Abstracts/Widget.php](app/Abstracts/Widget.php)
- [app/Http/Controllers/Common/Companies.php](app/Http/Controllers/Common/Companies.php)
- [app/Http/Controllers/Common/Dashboards.php](app/Http/Controllers/Common/Dashboards.php)
- [app/Http/Controllers/Common/Reports.php](app/Http/Controllers/Common/Reports.php)
- [app/Http/Controllers/Common/Widgets.php](app/Http/Controllers/Common/Widgets.php)
- [app/Http/Requests/Common/Widget.php](app/Http/Requests/Common/Widget.php)
- [app/Jobs/Common/CreateDashboard.php](app/Jobs/Common/CreateDashboard.php)
- [app/Jobs/Common/CreateWidget.php](app/Jobs/Common/CreateWidget.php)
- [app/Jobs/Common/DeleteWidget.php](app/Jobs/Common/DeleteWidget.php)
- [app/Jobs/Common/UpdateWidget.php](app/Jobs/Common/UpdateWidget.php)
- [app/Listeners/Update/V31/Version315.php](app/Listeners/Update/V31/Version315.php)
- [app/Models/Common/Dashboard.php](app/Models/Common/Dashboard.php)
- [app/Models/Common/Report.php](app/Models/Common/Report.php)
- [app/Models/Common/Widget.php](app/Models/Common/Widget.php)
- [app/Traits/Charts.php](app/Traits/Charts.php)
- [app/Utilities/Reports.php](app/Utilities/Reports.php)
- [app/Utilities/Widgets.php](app/Utilities/Widgets.php)
- [app/Widgets/AccountBalance.php](app/Widgets/AccountBalance.php)
- [app/Widgets/CashFlow.php](app/Widgets/CashFlow.php)
- [app/Widgets/Currencies.php](app/Widgets/Currencies.php)
- [app/Widgets/ExpensesByCategory.php](app/Widgets/ExpensesByCategory.php)
- [app/Widgets/Payables.php](app/Widgets/Payables.php)
- [app/Widgets/ProfitLoss.php](app/Widgets/ProfitLoss.php)
- [app/Widgets/Receivables.php](app/Widgets/Receivables.php)
- [database/factories/Widget.php](database/factories/Widget.php)
- [database/seeds/Dashboards.php](database/seeds/Dashboards.php)
- [resources/assets/js/components/AkauntingWidget.vue](resources/assets/js/components/AkauntingWidget.vue)
- [resources/assets/js/views/common/dashboards.js](resources/assets/js/views/common/dashboards.js)
- [resources/lang/en-GB/widgets.php](resources/lang/en-GB/widgets.php)
- [resources/views/common/dashboards/show.blade.php](resources/views/common/dashboards/show.blade.php)
- [resources/views/livewire/menu/notifications.blade.php](resources/views/livewire/menu/notifications.blade.php)
- [resources/views/vendor/apexcharts/script.blade.php](resources/views/vendor/apexcharts/script.blade.php)
- [resources/views/widgets/currencies.blade.php](resources/views/widgets/currencies.blade.php)
- [resources/views/widgets/receivables_payables.blade.php](resources/views/widgets/receivables_payables.blade.php)
- [tests/Feature/Common/DashboardsTest.php](tests/Feature/Common/DashboardsTest.php)

</details>



This leaf page details the implementation of dashboards, widget models, the widget abstraction layer, built-in core widgets (`CashFlow`, `ExpensesByCategory`, `ProfitLoss`, `AccountBalance`), chart traits using ApexCharts, and the hybrid Vue/Blade interface (`AkauntingWidget.vue` and controllers).

---

## 1. Dashboard and Widget Data Models

Dashboards serve as customizable landing containers for users within a company tenant, while Widgets represent individual analytical or summary blocks rendered inside a dashboard.

### Eloquent Models and Relationships
- **`Dashboard` Model (`App\Models\Common\Dashboard`)**: Represents a dashboard container belonging to a company and associated with one or many users via a pivot table. Handles scopes like `enabled()`.
- **`Widget` Model (`App\Models\Common\Widget`)**: Represents an individual widget instance configured on a specific dashboard (`dashboard_id`). It stores configuration settings (such as width, limits, and custom parameters) as a JSON column (`settings`) [app/Http/Controllers/Common/Widgets.php:39-42]().

### Dashboard Creation Pipeline
When a user or system event initializes a dashboard (e.g., via `CreateDashboard`), the job resolves valid admin users, creates the dashboard record, and triggers default core widget population [app/Jobs/Common/CreateDashboard.php:18-41]().

```mermaid
graph TD
    A["CreateDashboard Job"] --> B["Validate Admin Users"]
    B --> C["Insert Dashboard Record"]
    C --> D["Attach Users pivot"]
    D --> E["Widgets::optimizeCoreWidgets()"]
    E --> F["CreateWidget Jobs for Core Classes"]

    sub-class ["Code Entities"]
    style A fill:none
    style E fill:none
end
```
*Sources: `app/Jobs/Common/CreateDashboard.php` (18-145), `app/Http/Controllers/Common/Dashboards.php` (51-85)*

---

## 2. Widget Abstraction Layer (`App\Abstracts\Widget`)

All widgets extend the abstract base class `App\Abstracts\Widget` and register themselves via the `App\Utilities\Widgets` class utility.

### Key Abstract Properties and Methods
- `$default_name`: Translation string key for the widget's default title.
- `$default_settings`: Array containing default configurations like `width` (e.g., `'100'` or `'50'`) and `limit`.
- `$allowed_methods`: Array of publicly accessible methods callable via AJAX endpoints (default includes `show`) [app/Http/Controllers/Common/Widgets.php:221-227]().
- `show()`: Abstract or base method executed to prepare dataset variables and return the corresponding Blade partial view via `$this->view(...)`.

The `App\Utilities\Widgets` utility scans core widgets (`Receivables`, `Payables`, `CashFlow`, `ProfitLoss`, `ExpensesByCategory`, `AccountBalance`, `Currencies`) and discovers third-party module widgets through event dispatch (`App\Events\Widget\ClassesCreated`) [app/Utilities/Widgets.php:15-51]().

```mermaid
graph TD
    A["Widgets::getClasses()"] --> B["Load Core Widgets Array"]
    A --> C["Scan Enabled Modules"]
    C --> D["Dispatch Widget\ClassesCreated Event"]
    D --> E["Filter by User Permissions canRead()"]
    E --> F["Return Valid Widget Class Map"]

    sub-class ["Code Entities"]
    style A fill:none
    style D fill:none
end
```
*Sources: `app/Utilities/Widgets.php` (15-63), `app/Abstracts\Widget.php`()*

---

## 3. Built-In Core Widgets

Core widgets provide out-of-the-box financial analytics displayed on default dashboards.

### CashFlow (`App\Widgets\CashFlow`)
- Extends `Widget` and uses traits `Charts`, `Currencies`, and `DateTime` [app/Widgets/CashFlow.php:13-16]().
- Calculates monthly or quarterly incoming and outgoing transaction totals, deriving net profit arrays [app/Widgets/CashFlow.php:40-47]().
- Renders a stacked column and line chart using ApexCharts with custom monetary formatters [app/Widgets/CashFlow.php:48-62]().

### ExpensesByCategory (`App\Widgets\ExpensesByCategory`)
- Extends `Widget` [app/Widgets/ExpensesByCategory.php:8-9]().
- Associates with the `App\Reports\ExpenseSummary` report class [app/Widgets/ExpensesByCategory.php:14]().
- Iterates over expense categories with sub-categories, aggregates transaction amounts converted to the company default currency, and feeds a donut chart [app/Widgets/ExpensesByCategory.php:30-38]().

```mermaid
graph TD
    A["ExpensesByCategory::setData()"] --> B["Category::with('expense_transactions')->expense()->getWithoutChildren()"]
    B --> C["Apply Filters & Convert Currency"]
    C --> D["addMoneyToDonutChart()"]
    D --> E["Generate Donut Chart Instance"]

    sub-class ["Code Entities"]
    style A fill:none
    style B fill:none
end
```
*Sources: `app/Widgets/ExpensesByCategory.php` (28-48), `app/Widgets/CashFlow.php` (40-80)*

---

## 4. Chart Traits and ApexCharts Integration (`App\Traits\Charts`)

The `App\Traits\Charts` trait abstracts chart generation logic across reports and widgets using the `Akaunting\Apexcharts\Chart` package [app/Traits/Charts.php:8-9]().

### Features
- **Donut Charts**: `addToDonutChart()` and `addMoneyToDonutChart()` accumulate labeled slices, applying fallback prorated values if all sums equal zero [app/Traits/Charts.php:22-38, 43-47]().
- **Bar/Column Charts**: `addToBarChart()` and `getBarChart()` configure multi-series or single-series categorical distributions [app/Traits/Charts.php:72-96]().
- **Number Formatter (`getChartLabelFormatter`)**: Generates raw JavaScript functions (`Balping\JsonRaw\Raw`) to format axis labels and tooltips according to tenant currency settings (decimal marks, thousands separators, symbol placement, and precision) [app/Traits/Charts.php:98-173]().

```mermaid
graph TD
    A["Charts Trait Methods"] --> B["getDonutChart()"]
    A --> C["getBarChart()"]
    A --> D["getChartLabelFormatter()"]
    D --> E["Construct Raw JS Money Formatter Function"]
    E --> F["ApexCharts Localization & Options"]

    sub-class ["Code Entities"]
    style A fill:none
    style D fill:none
end
```
*Sources: `app/Traits/Charts.php` (8-176)*

---

## 5. Frontend Integration and Controllers

Dashboards and widgets are managed via dedicated controllers and a Vue.js administrative modal component.

### Controllers
- **`App\Http\Controllers\Common\Dashboards`**: Manages dashboard CRUD operations, tab switching via `session('dashboard_id')`, date-picker ranges, and authorization checks via `Laratrust` middleware [app/Http/Controllers/Common/Dashboards.php:24-31, 51-85]().
- **`App\Http\Controllers\Common\Widgets`**: Handles widget settings updates, creation, deletion, and secured dynamic data retrieval via `getData()` [app/Http/Controllers/Common/Widgets.php:196-228]().
  - *Security Enforcement*: `getData()` validates that widget identifiers contain only alphanumeric characters (`preg_match('/^[a-zA-Z0-9]+$/')`) and checks method execution against `$allowed_methods` whitelist arrays to prevent arbitrary internal method traversal [app/Http/Controllers/Common/Widgets.php:201-227]().

### Vue Component (`AkauntingWidget.vue`)
- Located at `resources/assets/js/components/AkauntingWidget.vue`.
- Wraps `AkauntingModal` to provide an interactive form for creating or modifying widget parameters (name, class selection dropdown from available widget types, width, limit, and sort index) [resources/assets/js/components/AkauntingWidget.vue:1-89]().
- Communicates asynchronously via `axios` with the backend `Widgets` controller.

```mermaid
graph TD
    A["User clicks Edit Widget"] --> B["Dashboards show.blade.php renders akaunting-widget"]
    B --> C["AkauntingWidget.vue Modal Opens"]
    C --> D["User Submits Form Data"]
    D --> E["Axios POST/PUT to Common\Widgets Controller"]
    E --> F["UpdateWidget Job Dispatched"]
    F --> G["JSON Response & Page Redirect"]

    sub-class ["Code Entities"]
    style A fill:none
    style E fill:none
end
```
*Sources: `resources/views/common/dashboards/show.blade.php` (98-115), `resources/assets/js/components/AkauntingWidget.vue` (1-90), `app/Http/Controllers/Common/Widgets.php` (137-168)*

---

# Page: Import and Export Pipelines

# Import and Export Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Abstracts/Export.php](app/Abstracts/Export.php)
- [app/Abstracts/Import.php](app/Abstracts/Import.php)
- [app/Events/Common/DatesFormating.php](app/Events/Common/DatesFormating.php)
- [app/Events/Common/ImportViewCreated.php](app/Events/Common/ImportViewCreated.php)
- [app/Events/Common/ImportViewCreating.php](app/Events/Common/ImportViewCreating.php)
- [app/Events/Export/HeadingsPreparing.php](app/Events/Export/HeadingsPreparing.php)
- [app/Events/Export/RowsPreparing.php](app/Events/Export/RowsPreparing.php)
- [app/Events/Import/RowPreparing.php](app/Events/Import/RowPreparing.php)
- [app/Exports/Banking/Transactions.php](app/Exports/Banking/Transactions.php)
- [app/Exports/Common/Items.php](app/Exports/Common/Items.php)
- [app/Exports/Purchases/Vendors.php](app/Exports/Purchases/Vendors.php)
- [app/Exports/Settings/Categories.php](app/Exports/Settings/Categories.php)
- [app/Exports/Settings/Taxes.php](app/Exports/Settings/Taxes.php)
- [app/Http/Controllers/Common/Import.php](app/Http/Controllers/Common/Import.php)
- [app/Http/Middleware/DateFormat.php](app/Http/Middleware/DateFormat.php)
- [app/Http/Middleware/Dropzone.php](app/Http/Middleware/Dropzone.php)
- [app/Http/Requests/Common/ItemTax.php](app/Http/Requests/Common/ItemTax.php)
- [app/Imports/Banking/Transactions.php](app/Imports/Banking/Transactions.php)
- [app/Imports/Banking/Transfers.php](app/Imports/Banking/Transfers.php)
- [app/Imports/Common/Items.php](app/Imports/Common/Items.php)
- [app/Imports/Common/Sheets/ItemTaxes.php](app/Imports/Common/Sheets/ItemTaxes.php)
- [app/Imports/Common/Sheets/Items.php](app/Imports/Common/Sheets/Items.php)
- [app/Imports/Purchases/Vendors.php](app/Imports/Purchases/Vendors.php)
- [app/Imports/Settings/Categories.php](app/Imports/Settings/Categories.php)
- [app/Imports/Settings/Taxes.php](app/Imports/Settings/Taxes.php)
- [app/Traits/Import.php](app/Traits/Import.php)
- [app/Utilities/Import.php](app/Utilities/Import.php)
- [app/View/Components/Form/Group/Import.php](app/View/Components/Form/Group/Import.php)
- [app/View/Components/Form/Input/Import.php](app/View/Components/Form/Input/Import.php)
- [config/dompdf.php](config/dompdf.php)
- [config/excel.php](config/excel.php)
- [config/import.php](config/import.php)
- [public/css/third_party/dropzone_custom.css](public/css/third_party/dropzone_custom.css)
- [public/files/import/bills.xlsx](public/files/import/bills.xlsx)
- [public/files/import/categories.xlsx](public/files/import/categories.xlsx)
- [public/files/import/customers.xlsx](public/files/import/customers.xlsx)
- [public/files/import/invoices.xlsx](public/files/import/invoices.xlsx)
- [public/files/import/items.xlsx](public/files/import/items.xlsx)
- [public/files/import/recurring-bills.xlsx](public/files/import/recurring-bills.xlsx)
- [public/files/import/recurring-invoices.xlsx](public/files/import/recurring-invoices.xlsx)
- [public/files/import/recurring-transactions.xlsx](public/files/import/recurring-transactions.xlsx)
- [public/files/import/taxes.xlsx](public/files/import/taxes.xlsx)
- [public/files/import/transactions.xlsx](public/files/import/transactions.xlsx)
- [public/files/import/transfers.xlsx](public/files/import/transfers.xlsx)
- [public/files/import/vendors.xlsx](public/files/import/vendors.xlsx)
- [public/img/import.png](public/img/import.png)
- [resources/assets/js/components/AkauntingImport.vue](resources/assets/js/components/AkauntingImport.vue)
- [resources/lang/en-GB/import.php](resources/lang/en-GB/import.php)
- [resources/views/banking/transactions/import.blade.php](resources/views/banking/transactions/import.blade.php)
- [resources/views/components/form/group/import.blade.php](resources/views/components/form/group/import.blade.php)

</details>



This document details the import and export pipelines built on top of Maatwebsite Excel (`Maatwebsite\Excel`). It covers the abstract base classes for batch processing, concrete entity implementations, sample XLSX templates, normalization mechanics for dates and character encodings, form request validations, and asynchronous queue execution with user notifications.

---

## 1. Import and Export Abstraction Layers

Akaunting standardizes data exchange using abstract base classes that enforce queueing, locale preferences, chunked reading, strict null comparisons, and automated mapping.

*   **`App\Abstracts\Import`**: Extracted base class implementing `ShouldQueue`, `SkipsEmptyRows`, `WithChunkReading`, `WithHeadingRow`, `WithLimit`, `WithMapping`, `WithValidation`, and `ToModel` [app/Abstracts/Import.php:27-28](). It provides row encoding sanitization, date normalization, and dynamic rule validation against form requests.
*   **`App\Abstracts\Export`**: Extracted base class implementing `FromCollection`, `ShouldAutoSize`, `ShouldQueue`, `WithHeadings`, `WithMapping`, `WithTitle`, `WithStrictNullComparison`, and `WithEvents` [app/Abstracts/Export.php:27-28](). It integrates OWASP CSV injection countermeasures, auto-sizing, and dropdown data validations (`columnValidations`).

### Import and Export Execution Flow

```mermaid
graph TD
    subcode["Code Entity Space"]
    Req["Request / File Upload"] --> Utl["App\Utilities\Import::fromExcel()"]
    Utl --> Chk{{"should_queue()?"}}
    
    Chk -->|Yes| Q["Maatwebsite\Excel\Concerns\Exportable / Queue"]
    Chk -->|No| Sync["Direct $class->import()"]
    
    Q --> Impl["App\Abstracts\Import"]
    Sync --> Impl
    
    Impl --> Map["map(array $row)"]
    Map --> Sanit["sanitizeRowEncoding()"]
    Map --> DateNorm["Excel Date / Fallback Parsing"]
    Map --> Evt["event(new RowPreparing)"]
    
    Evt --> Val["withValidator()"]
    Val --> ReqCls["App\Abstracts\Http\FormRequest"]
    ReqCls --> Model["ToModel::model()"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [app/Abstracts/Import.php:27-168](), [app/Abstracts/Export.php:27-101](), [app/Utilities/Import.php:24-121]()*

---

## 2. Per-Entity Importers and Exporters

Concrete classes extend the base abstractions to handle specific business domains (Banking, Settings, Common, Invoices, Bills).

### Importer Implementations
*   **`App\Imports\Banking\Transactions`**: Maps transaction rows, resolving related accounts, categories, contacts, and currency codes via traits [app/Imports/Banking/Transactions.php:10-51]().
*   **`App\Imports\Settings\Categories`**: Extends `App\Abstracts\Import` to process category hierarchies, verifying row duplication through `hasRow()` [app/Imports/Settings/Categories.php:9-66]().
*   **`App\Imports\Banking\Transfers`**: Handles dual-leg transfers by dynamically dispatching underlying expense and income creation jobs [app/Imports/Banking/Transfers.php:15-120]().

### Exporter Implementations
*   **`App\Exports\Banking\Transactions`**: Collects transactions with relationships (`account`, `category`, `contact`, `document`), maps attributes to friendly string names, and sets up column formatting for dates (`NumberFormat::FORMAT_DATE_YYYYMMDD`) [app/Exports/Banking/Transactions.php:12-76]().

### Import Helper Traits
The `App\Traits\Import` trait supplies helper methods to translate imported text identifiers into primary keys:
*   `getAccountId($row)`: Resolves account IDs from `account_id`, `account_name`, `account_number`, or `currency_code` [app/Traits/Import.php:65-82]().
*   `getCategoryId($row, $type)`: Resolves category IDs from names or IDs [app/Traits/Import.php:84-95]().
*   `getContactId($row, $type)`: Resolves customer/vendor contact IDs from email or name [app/Traits/Import.php:102-117]().
*   `getCurrencyCode($row)`: Validates or creates missing currencies on the fly using `CurrencyRequest` rules [app/Traits/Import.php:119-155]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    Imp["App\Abstracts\Import"] --> Trt["App\Traits\Import"]
    Trt --> Acc["getAccountId()"]
    Trt --> Cat["getCategoryId()"]
    Trt --> Cnt["getContactId()"]
    Trt --> Cur["getCurrencyCode()"]
    
    Imp --> Sub1["App\Imports\Banking\Transactions"]
    Imp --> Sub2["App\Imports\Settings\Categories"]
    Imp --> Sub3["App\Imports\Banking\Transfers"]
    
    Exp["App\Abstracts\Export"] --> ExpSub["App\Exports\Banking\Transactions"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [app/Traits/Import.php:34-184](), [app/Imports/Banking/Transactions.php:10-61](), [app/Imports/Settings/Categories.php:9-67](), [app/Imports/Banking/Transfers.php:15-63](), [app/Exports/Banking/Transactions.php:12-77()*

---

## 3. Normalization and Middleware Pipelines

### Row Encoding and Data Sanitization
Incoming spreadsheet rows are scrubbed prior to validation. `App\Abstracts\Import::map()` passes row arrays through `sanitizeRowEncoding()`, which checks string fields using `mb_check_encoding()` and converts invalid multi-byte sequences to UTF-8 to prevent queue serialization failures [app/Abstracts/Import.php:48-109]().

### Date Normalization
Date fields (`paid_at`, `invoiced_at`, `billed_at`, `due_at`, `issued_at`, `transferred_at`) undergo dual-mode parsing:
1. If the value is numeric, it is treated as an Excel serial date and converted via `PhpOffice\PhpSpreadsheet\Shared\Date::excelToDateTimeObject()` [app/Abstracts/Import.php:78-79]().
2. If the value is a string, it is parsed via `App\Utilities\Date::parseWithFallbackLocales()` using the user's preferred locale [app/Abstracts/Import.php:81-82]().

### Security and Export Protection
`App\Exports\Export::map()` implements safeguards against **OWASP CSV Injection** by stripping leading formula characters (`=`, `+`, `-`, `@`) and neutralizing embedded tabs or newlines [app/Exports/Export.php:65-95]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    RawRow["Raw Spreadsheet Row"] --> Enc["sanitizeRowEncoding()"]
    Enc --> DateP["Excel Serial / Date::parseWithFallbackLocales()"]
    DateP --> Evt["RowPreparing Event"]
    Evt --> Val["withValidator() -> FormRequest Rules"]
    
    ExpCol["Eloquent Model Collection"] --> ExpMap["App\Exports\Export::map()"]
    ExpMap --> CSVGuard["CSV Injection Neutralization (=, +, -, @)"]
    CSVGuard --> Sheet["Spreadsheet Generation"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [app/Abstracts/Import.php:48-109](), [app/Abstracts/Export.php:65-95]()*

---

## 4. Sample Templates, Utilities, and Queued Notifications

### Sample XLSX Templates
Akaunting provides pre-built sample spreadsheet templates under `public/files/import/` to guide users on expected column headers and structures:
*   `public/files/import/invoices.xlsx` [public/files/import/invoices.xlsx:1-1()]()
*   `public/files/import/bills.xlsx` [public/files/import/bills.xlsx:1-1()]()
*   `public/files/import/transactions.xlsx` [public/files/import/transactions.xlsx:1-1()]()
*   `public/files/import/recurring-invoices.xlsx` [public/files/import/recurring-invoices.xlsx:1-1()]()
*   `public/files/import/recurring-bills.xlsx` [public/files/import/recurring-bills.xlsx:1-1()]()

### Import Utility Wrapper
The `App\Utilities\Import::fromExcel()` helper orchestrates execution, handling sheet validation checks, synchronous imports, or background queue dispatching [app/Utilities/Import.php:24-69](). 

When queued (`should_queue()`), `importQueue()` dispatches the import job to the `imports` queue and chains a notification callback:

```php
$class->queue($file)->onQueue('imports')->chain([
    new NotifyUser(user(), new ImportCompleted($translation, $total_rows))
]);
```
*(Source: [app/Utilities/Import.php:106-121]())*

```mermaid
graph TD
    subcode["Code Entity Space"]
    UsrReq["HTTP Request (File Upload)"] --> Util["App\Utilities\Import::fromExcel()"]
    Util --> ChkSheets{{"hasMissingSheets()?"}}
    ChkSheets -->|Yes| Err["Return Error Response"]
    ChkSheets -->|No| Mode{{"should_queue()?"}}
    
    Mode -->|Yes| QDispatch["$class->queue()->onQueue('imports')"]
    QDispatch --> Chain["chain(NotifyUser)"]
    Chain --> Notif["App\Notifications\Common\ImportCompleted"]
    
    Mode -->|No| SyncImp["$class->import($file)"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [app/Utilities/Import.php:24-121](), [app/Jobs/Auth/NotifyUser.php](), [app/Notifications/Common/ImportCompleted.php]()*

---

# Page: REST API Layer

# RESTian API Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Http/Controllers/Api/Auth/Users.php](app/Http/Controllers/Api/Auth/Users.php)
- [app/Http/Controllers/Api/Banking/Accounts.php](app/Http/Controllers/Api/Banking/Accounts.php)
- [app/Http/Controllers/Api/Banking/Reconciliations.php](app/Http/Controllers/Api/Banking/Reconciliations.php)
- [app/Http/Controllers/Api/Banking/Transactions.php](app/Http/Controllers/Api/Banking/Transactions.php)
- [app/Http/Controllers/Api/Banking/Transfers.php](app/Http/Controllers/Api/Banking/Transfers.php)
- [app/Http/Controllers/Api/Common/Companies.php](app/Http/Controllers/Api/Common/Companies.php)
- [app/Http/Controllers/Api/Common/Contacts.php](app/Http/Controllers/Api/Common/Contacts.php)
- [app/Http/Controllers/Api/Common/Dashboards.php](app/Http/Controllers/Api/Common/Dashboards.php)
- [app/Http/Controllers/Api/Common/Items.php](app/Http/Controllers/Api/Common/Items.php)
- [app/Http/Controllers/Api/Common/Reports.php](app/Http/Controllers/Api/Common/Reports.php)
- [app/Http/Controllers/Api/Common/Translations.php](app/Http/Controllers/Api/Common/Translations.php)
- [app/Http/Controllers/Api/Document/DocumentTransactions.php](app/Http/Controllers/Api/Document/DocumentTransactions.php)
- [app/Http/Controllers/Api/Document/Documents.php](app/Http/Controllers/Api/Document/Documents.php)
- [app/Http/Controllers/Api/Settings/Categories.php](app/Http/Controllers/Api/Settings/Categories.php)
- [app/Http/Controllers/Api/Settings/Currencies.php](app/Http/Controllers/Api/Settings/Currencies.php)
- [app/Http/Controllers/Api/Settings/Taxes.php](app/Http/Controllers/Api/Settings/Taxes.php)
- [app/Http/Controllers/Portal/Payments.php](app/Http/Controllers/Portal/Payments.php)
- [config/api.php](config/api.php)
- [public/.htaccess](public/.htaccess)
- [public/index.php](public/index.php)
- [resources/views/portal/invoices/finish.blade.php](resources/views/portal/invoices/finish.blade.php)
- [resources/views/portal/payments/preview.blade.php](resources/views/portal/payments/preview.blade.php)
- [resources/views/portal/payments/show.blade.php](resources/views/portal/payments/show.blade.php)
- [resources/views/portal/payments/signed.blade.php](resources/views/portal/payments/signed.blade.php)
- [routes/api.php](routes/api.php)
- [routes/common.php](routes/common.php)
- [routes/guest.php](routes/guest.php)
- [routes/install.php](routes/install.php)
- [routes/portal.php](routes/portal.php)
- [routes/signed.php](routes/signed.php)

</details>



## Purpose and Scope
The REST API layer in Akaunting provides a programmatic interface for external clients, integrations, and mobile applications to interact with the platform. It exposes standardized endpoints for core business domains—including documents (invoices and bills), banking transactions, contacts, companies, items, and settings—leveraging Laravel's resource routing, request validation, API resource transformers, and controller inheritance patterns.

---

## 1. API Routing and Middleware Configuration
All REST API routes are registered within `routes/api.php` [routes/api.php:1-84](), prefixed with `api` and protected by authentication and domain middleware. Standard RESTful endpoints are generated using Laravel's `Route::apiResource` helper, avoiding HTML-specific `create` and `edit` routes.

Resource groups like documents, accounts, reconciliations, transactions, and transfers are decorated with request-normalization middleware such as `date.format`, `money`, and `dropzone` [routes/api.php:43-58]().

```mermaid
graph TD
    Client["ClientRequest"] --> ApiRoute["routes/api.php"]
    ApiRoute --> Middleware["MiddlewareStack(date.format,money,dropzone)"]
    Middleware --> ApiController["ApiController(Documents,Transactions,Companies)"]
    
    sub5["Sources: routes/api.php"]
    style sub5 fill:none,stroke:none
```
*Figure 1: API Request Routing Pipeline*

### Sources
- `routes/api.php` [routes/api.php:1-84]()

---

## 2. API Controllers and Base Architecture
All API controllers extend `App\Abstracts\Http\ApiController`, which provides shared helper methods for handling JSON responses, validation errors, and status codes (e.g., `created()`, `noContent()`, `errorInternal()`, `errorBadRequest()`). 

Controllers delegate business logic execution to Jobs rather than performing direct database mutations. For example, `App\Http\Controllers\Api\Document\Documents` handles CRUD operations for documents by dispatching `CreateDocument`, `UpdateDocument`, and `DeleteDocument` jobs [app/Http/Controllers/Api/Document/Documents.php:80-117](). Similarly, `App\Http\Controllers\Api\Common\Companies` manages tenant company records and validates user accessibility [app/Http/Controllers/Api/Common/Companies.php:24-129]().

```mermaid
graph TD
    Req["HTTP_Request"] --> DocCtrl["App\\Http\\Controllers\\Api\\Document\\Documents"]
    DocCtrl --> CreateJob["App\\Jobs\\Document\\CreateDocument"]
    CreateJob --> DocModel["App\\Models\\Document\\Document"]
    DocCtrl --> ResTrans["App\\Http\\Resources\\Document\\Document"]
    ResTrans --> JSON["JsonResponse"]

    sub2["Sources: app/Http/Controllers/Api/Document/Documents.php"]
    style sub2 fill:none,stroke:none
```
*Figure 2: Document API Execution Flow*

### Sources
- `app/Http/Controllers/Api/Document/Documents.php` [app/Http/Controllers/Api/Document/Documents.php:1-119]()
- `app/Http/Controllers/Api/Common/Companies.php` [app/Http/Controllers/Api/Common/Companies.php:1-148]()
- `app/Http/Controllers/Api/Auth/Users.php` [app/Http/Controllers/Api/Auth/Users.php:1-134]()
- `app/Http/Controllers/Api/Banking/Transactions.php` [app/Http/Controllers/Api/Banking/Transactions.php:1-93]()

---

## 3. Sub-Resource Routing: Document Transactions
Nested resources are supported for relationships such as document-associated transactions. The `DocumentTransactions` controller handles transactions bound to a specific parent document ID [app/Http/Controllers/Api/Document/DocumentTransactions.php:14-125]().

Constructor-based middleware inspects Laratrust permissions (`create-banking-transactions`, `read-banking-transactions`, etc.) [app/Http/Controllers/Api/Document/DocumentTransactions.php:19-26]() to enforce Role-Based Access Control (RBAC) per HTTP verb. Store and update operations validate inputs against `App\Http\Requests\Banking\Transaction` and dispatch banking jobs [app/Http/Controllers/Api/Document/DocumentTransactions.php:66-104]().

### Sources
- `app/Http/Controllers/Api/Document/DocumentTransactions.php` [app/Http/Controllers/Api/Document/DocumentTransactions.php:1-125]()

---

## 4. Eloquent Resources and Data Transformation
To decouple internal database schemas from external API contracts, Akaunting utilizes Laravel API Resources (`Illuminate\Http\Resources\Json\JsonResource`). 

Controllers return either single resource instances or resource collections (e.g., `Resource::collection($documents)`) [app/Http/Controllers/Api/Document/Documents.php:24]() which automatically format relationships (such as contact, items, histories, totals, and transactions) into structured JSON payloads with pagination metadata.

### Sources
- `app/Http/Controllers/Api/Document/Documents.php` [app/Http/Controllers/Api/Document/Documents.php:20-71]()
- `app/Http/Controllers/Api/Banking/Transactions.php` [app/Http/Controllers/Api/Banking/Transactions.php:20-36]()
- `app/Http/Controllers/Api/Common/Items.php` [app/Http/Controllers/Api/Common/Items.php:20-42]()

---

# Page: Testing, Database, and Development Workflow

# Testing, Database, and Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Exceptions/Settings/LastCategoryDelete.php](app/Exceptions/Settings/LastCategoryDelete.php)
- [app/Jobs/Common/CreateItemTaxes.php](app/Jobs/Common/CreateItemTaxes.php)
- [app/Jobs/Setting/DeleteCategory.php](app/Jobs/Setting/DeleteCategory.php)
- [app/Listeners/Document/SendDocumentPaymentNotification.php](app/Listeners/Document/SendDocumentPaymentNotification.php)
- [app/Models/Common/ItemTax.php](app/Models/Common/ItemTax.php)
- [app/Utilities/Date.php](app/Utilities/Date.php)
- [database/factories/Account.php](database/factories/Account.php)
- [database/factories/Contact.php](database/factories/Contact.php)
- [database/factories/Currency.php](database/factories/Currency.php)
- [database/factories/Dashboard.php](database/factories/Dashboard.php)
- [database/factories/Document.php](database/factories/Document.php)
- [database/factories/Item.php](database/factories/Item.php)
- [database/factories/Tax.php](database/factories/Tax.php)
- [database/factories/Transaction.php](database/factories/Transaction.php)
- [database/factories/Transfer.php](database/factories/Transfer.php)
- [database/factories/User.php](database/factories/User.php)
- [database/seeds/TestCompany.php](database/seeds/TestCompany.php)
- [tests/Feature/Auth/UsersTest.php](tests/Feature/Auth/UsersTest.php)
- [tests/Feature/Banking/AccountsTest.php](tests/Feature/Banking/AccountsTest.php)
- [tests/Feature/Banking/ReconciliationsTest.php](tests/Feature/Banking/ReconciliationsTest.php)
- [tests/Feature/Banking/TransactionsTest.php](tests/Feature/Banking/TransactionsTest.php)
- [tests/Feature/Banking/TransfersTest.php](tests/Feature/Banking/TransfersTest.php)
- [tests/Feature/Commands/BillReminderTest.php](tests/Feature/Commands/BillReminderTest.php)
- [tests/Feature/Commands/InvoiceReminderTest.php](tests/Feature/Commands/InvoiceReminderTest.php)
- [tests/Feature/Common/ItemsTest.php](tests/Feature/Common/ItemsTest.php)
- [tests/Feature/FeatureTestCase.php](tests/Feature/FeatureTestCase.php)
- [tests/Feature/Purchases/BillsTest.php](tests/Feature/Purchases/BillsTest.php)
- [tests/Feature/Purchases/VendorsTest.php](tests/Feature/Purchases/VendorsTest.php)
- [tests/Feature/Sales/CustomersTest.php](tests/Feature/Sales/CustomersTest.php)
- [tests/Feature/Sales/InvoicesTest.php](tests/Feature/Sales/InvoicesTest.php)
- [tests/Feature/Settings/CategoriesTest.php](tests/Feature/Settings/CategoriesTest.php)
- [tests/Feature/Settings/CurrenciesTest.php](tests/Feature/Settings/CurrenciesTest.php)
- [tests/Feature/Settings/TaxesTest.php](tests/Feature/Settings/TaxesTest.php)
- [tests/Feature/Wizard/CompaniesTest.php](tests/Feature/Wizard/CompaniesTest.php)
- [tests/Feature/Wizard/CurrenciesTest.php](tests/Feature/Wizard/CurrenciesTest.php)
- [tests/Unit/Imports/Banking/TransfersImportTest.php](tests/Unit/Imports/Banking/TransfersImportTest.php)
- [tests/Unit/Utilities/DateImportParsingTest.php](tests/Unit/Utilities/DateImportParsingTest.php)

</details>



This page provides a high-level overview of the developer-facing infrastructure in Akaunting, encompassing database schema management, seeding, testing methodologies, and asset build pipelines. 

For detailed technical documentation, please refer to the respective child pages:
- **[Database Schema, Migrations, and Seeders](#8.1)** — Core migration conventions (`core_vXXX`), seeders (`Settings`, `Categories`, `Currencies`, `Accounts`, `Dashboards`, `SampleData`, `TestCompany`), and Eloquent model factories.
- **[Test Suite and CI](#8.2)** — `FeatureTestCase`, feature and unit test organization, PHPUnit configuration, `.env.testing`, and GitHub Actions CI workflows.
- **[Build Tooling and Asset Pipeline](#8.3)** — Webpack Mix bundles, `package.json` scripts, Tailwind CSS safelist, and `public/` compiled asset layouts.

---

## 1. Database Infrastructure and Seeding

Akaunting manages multi-tenant database state through versioned database migrations and comprehensive seeders that populate initial master data, settings, and test companies. Model factories generate realistic test data using Laravel's factory state pattern.

```mermaid
graph TD
    sub5["Database Initialization"]
    sub5 -->|Runs| sub6["Database\\Seeds\\TestCompany"]
    sub6 -->|Dispatches| sub7["App\\Jobs\\Common\\CreateCompany"]
    sub6 -->|Calls| sub8["Database\\Seeds\\Permissions"]
    sub5 -->|Uses Factories| sub9["Database\\Factories\\Document"]
    sub5 -->|Uses Factories| sub10["Database\\Factories\\Transaction"]
    sub5 -->|Uses Factories| sub11["Database\\Factories\\Contact"]

    style sub5 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style sub6 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style sub7 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style sub8 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style sub9 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style sub10 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style sub11 fill:#f9f9f9,stroke:#333,stroke-width:2px
```
*Figure 1: Database Seeding and Factory Architecture mapping natural language seed steps to code entities.*

For details on schema conventions, structural migrations, and specific seeders like `TestCompany`, see [Database Schema, Migrations, and Seeders](#8.1).

Sources: `database/seeds/TestCompany.php:14-136]`, `database/factories/Document.php:23-54]`, `database/factories/Transaction.php:12-57]`.

---

## 2. Test Suite Architecture

The test suite relies heavily on PHPUnit and extends a shared base test case class, `Tests\Feature\FeatureTestCase`, which provisions authenticated sessions, company bindings, and localized requests.

```mermaid
graph TD
    sub12["PHPUnit Test Runner"] --> sub13["Tests\\Feature\\FeatureTestCase"]
    sub13 --> sub14["Tests\\Feature\\Sales\\InvoicesTest"]
    sub13 --> sub15["Tests\\Feature\\Purchases\\BillsTest"]
    sub13 --> sub16["Tests\\Feature\\Common\\ItemsTest"]
    sub13 --> sub17["Tests\\Feature\\Banking\\TransfersTest"]

    sub14 -->|Asserts UI/State| sub18["App\\Models\\Document\\Document"]
    sub15 -->|Asserts UI/State| sub18
    sub16 -->|Asserts UI/State| sub19["App\\Models\\Common\\Item"]
    sub17 -->|Asserts UI/State| sub20["App\\Models\\Banking\\Transfer"]

    style sub12 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style sub13 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style sub14 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style sub15 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style sub16 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style sub17 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style sub18 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style sub19 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style sub20 fill:#f9f9f9,stroke:#333,stroke-width:2px
```
*Figure 2: Feature Test Hierarchy bridging test classes and underlying domain models.*

For details on test isolation, test database setup, and CI configurations, see [Test Suite and CI](#8.2).

Sources: `tests/Feature/FeatureTestCase.php:9-63]`, `tests/Feature/Sales/InvoicesTest.php:19-117]`, `tests/Feature/Purchases/BillsTest.php:18-69]`, `tests/Feature/Common/ItemsTest.php:13-43]`, `tests/Feature/Banking/TransfersTest.php:13-38]`.

---

## 3. Asset Build Tooling and Pipeline

Akaunting uses Laravel Mix (Webpack) alongside Tailwind CSS and custom Vue components to compile front-end assets. Asset configurations define scripts, stylesheets, and custom safelists for dynamic CSS generation.

For details on configuration bundles, package scripts, and compiled output paths, see [Build Tooling and Asset Pipeline](#8.3).

Sources: `tests/Feature/Purchases/BillsTest.php:76-82]`, `tests/Feature/Common/ItemsTest.php:146-149]`.

---

# Page: Database Schema, Migrations, and Seeders

# Database Schema, Migrations, and Seeders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Console/Commands/CompanySeed.php](app/Console/Commands/CompanySeed.php)
- [app/Console/Commands/SampleData.php](app/Console/Commands/SampleData.php)
- [app/Console/Commands/UserSeed.php](app/Console/Commands/UserSeed.php)
- [app/Jobs/Common/CreateItemTaxes.php](app/Jobs/Common/CreateItemTaxes.php)
- [app/Listeners/Document/SendDocumentPaymentNotification.php](app/Listeners/Document/SendDocumentPaymentNotification.php)
- [app/Models/Common/ItemTax.php](app/Models/Common/ItemTax.php)
- [database/factories/Account.php](database/factories/Account.php)
- [database/factories/Contact.php](database/factories/Contact.php)
- [database/factories/Currency.php](database/factories/Currency.php)
- [database/factories/Dashboard.php](database/factories/Dashboard.php)
- [database/factories/Document.php](database/factories/Document.php)
- [database/factories/Item.php](database/factories/Item.php)
- [database/factories/Tax.php](database/factories/Tax.php)
- [database/factories/Transaction.php](database/factories/Transaction.php)
- [database/factories/Transfer.php](database/factories/Transfer.php)
- [database/factories/User.php](database/factories/User.php)
- [database/seeds/Accounts.php](database/seeds/Accounts.php)
- [database/seeds/Categories.php](database/seeds/Categories.php)
- [database/seeds/Company.php](database/seeds/Company.php)
- [database/seeds/Currencies.php](database/seeds/Currencies.php)
- [database/seeds/DatabaseSeeder.php](database/seeds/DatabaseSeeder.php)
- [database/seeds/Modules.php](database/seeds/Modules.php)
- [database/seeds/Reports.php](database/seeds/Reports.php)
- [database/seeds/SampleData.php](database/seeds/SampleData.php)
- [database/seeds/Settings.php](database/seeds/Settings.php)
- [database/seeds/TestCompany.php](database/seeds/TestCompany.php)
- [database/seeds/User.php](database/seeds/User.php)
- [resources/lang/en-GB/demo.php](resources/lang/en-GB/demo.php)
- [resources/views/reports/profit_loss/table/row.blade.php](resources/views/reports/profit_loss/table/row.blade.php)
- [tests/Feature/Auth/UsersTest.php](tests/Feature/Auth/UsersTest.php)
- [tests/Feature/Banking/AccountsTest.php](tests/Feature/Banking/AccountsTest.php)
- [tests/Feature/Banking/ReconciliationsTest.php](tests/Feature/Banking/ReconciliationsTest.php)
- [tests/Feature/Banking/TransfersTest.php](tests/Feature/Banking/TransfersTest.php)
- [tests/Feature/Commands/BillReminderTest.php](tests/Feature/Commands/BillReminderTest.php)
- [tests/Feature/Commands/InvoiceReminderTest.php](tests/Feature/Commands/InvoiceReminderTest.php)
- [tests/Feature/FeatureTestCase.php](tests/Feature/FeatureTestCase.php)
- [tests/Feature/Wizard/CompaniesTest.php](tests/Feature/Wizard/CompaniesTest.php)
- [tests/Feature/Wizard/CurrenciesTest.php](tests/Feature/Wizard/CurrenciesTest.php)

</details>



## Purpose and Scope
This section details the database schema management strategy in Akaunting, focusing on versioned migration conventions (`core_vXXX`), database seeders for bootstrapping core reference data, companies, and test environments, and Eloquent model factories used for testing and mock generation.

---

## 1. Migration Convention (`core_vXXX`) and Schema Evolution

Akaunting organizes database schema changes using sequential timestamps combined with descriptive component identifiers. Core migrations typically follow the convention of creating and altering tables for multi-tenant isolation (relying on `company_id` foreign keys) and domain entities such as documents, transactions, and settings.

During installation or core updates, database migrations are invoked via Laravel's migrator or custom artisan commands like `module:migrate` which is handled programmatically during test setup [database/seeds/TestCompany.php:48-51](). Tenant-aware database tables enforce company scoping through global scopes, ensuring strict data separation across companies.

### Migration Execution Flow

```mermaid
graph TD
    A["Artisan::call('migrate')"] --> B["Illuminate\Database\Migrations\Migrator"]
    B --> C["Database\Migrations\Core_vXXX"]
    C --> D["Schema::create/table"]
    D --> E["Database Tables Updated"]

    sub-class["Code Entities"]
    style sub-class fill:none,stroke:none
```
*Sources: [database/seeds/TestCompany.php:42-52]*

---

## 2. Core Seeders and Bootstrapping Pipeline

Seeders are responsible for populating initial configuration values, default categories, system currencies, accounts, and test environments. The primary orchestrator for test environments is the `TestCompany` seeder [database/seeds/TestCompany.php:14-40](), which coordinates role migrations, company creation, user assignments, customer contacts, and module installations.

### Seeder Hierarchy and Execution

The following table summarizes the key database seeders and their operational responsibilities:

| Seeder Class | File Path | Primary Responsibility |
| :--- | :--- | :--- |
| `TestCompany` | `database/seeds/TestCompany.php` | Bootstraps a complete test company instance, user, customer, and modules [database/seeds/TestCompany.php:14-40]() |
| `Settings` | `database/seeds/Settings.php` | Initializes default company settings, invoice titles, and offline payment methods [database/seeds/Settings.php:8-51]() |
| `Categories` | `database/seeds/Categories.php` | Creates default income, expense, and transfer categories [database/seeds/Categories.php:11-104]() |
| `SampleData` | `database/seeds/SampleData.php` | Generates a customizable volume of random contacts, items, accounts, bills, and invoices [database/seeds/SampleData.php:14-67]() |

### Seeder Execution Pipeline

```mermaid
graph TD
    TC[Database\Seeds\TestCompany] -->|unguard| MR[migrateRoles]
    TC -->|call| Perm[Database\Seeds\Permissions]
    TC -->|dispatch| CC[App\Jobs\Common\CreateCompany]
    CC -->|makeCurrent| CU[App\Jobs\Auth\CreateUser]
    CU -->|dispatch| CContact[App\Jobs\Common\CreateContact]
    CContact -->|install| IM[installModules]
    
    Settings[Database\Seeds\Settings] -->|setting()->set| StVal[Initial Settings & Payment Methods]
    Cat[Database\Seeds\Categories] -->|dispatch| CreateCat[App\Jobs\Setting\CreateCategory]
    Sample[Database\Seeds\SampleData] -->|factory()->create| MockData[Contacts, Items, Accounts, Documents]

    sub-class["Code Entities"]
    style sub-class fill:none,stroke:none
```
*Sources: [database/seeds/TestCompany.php:23-40](), [database/seeds/Settings.php:15-22](), [database/seeds/Categories.php:20-27](), [database/seeds/SampleData.php:21-66]()*

---

## 3. Model Factories and Test Data Generation

Akaunting leverages Laravel model factories extending `App\Abstracts\Factory` to generate realistic mock data for automated feature tests and sample data generation. Factories support complex states such as income/expense variants, recurring schedules, and status lifecycles.

### Transaction and Document Factories

The `Transaction` factory handles random or state-specific generation of income and expense records, calculating document numbers via `App\Interfaces\Utility\TransactionNumber` [database/factories/Transaction.php:12-147](). Similarly, the `Document` factory manages invoice and bill states (draft, sent, viewed, partial, paid, cancelled) [database/factories/Document.php:23-219]().

### Factory State Lifecycle

```mermaid
graph TD
    AbstractFactory["App\Abstracts\Factory"] --> TransFactory["Database\Factories\Transaction"]
    AbstractFactory --> DocFactory["Database\Factories\Document"]
    
    TransFactory -->|income()| IncState["Income Contact & Category"]
    TransFactory -->|expense()| ExpState["Vendor Contact & Category"]
    TransFactory -->|recurring()| RecState["Recurring Frequencies & Limits"]
    
    DocFactory -->|invoice()| InvState["Customer & Invoice Number"]
    DocFactory -->|bill()| BillState["Vendor & Bill Number"]
    DocFactory -->|status states| StatusState["draft / sent / paid / cancelled"]

    sub-class["Code Entities"]
    style sub-class fill:none,stroke:none
```
*Sources: [database/factories/Transaction.php:35-131](), [database/factories/Document.php:39-219]*

---

# Page: Test Suite and CI

# Test Suite and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.gitignore](.gitignore)
- [.htaccess](.htaccess)
- [app/Exceptions/Settings/LastCategoryDelete.php](app/Exceptions/Settings/LastCategoryDelete.php)
- [app/Http/Kernel.php](app/Http/Kernel.php)
- [app/Jobs/Setting/DeleteCategory.php](app/Jobs/Setting/DeleteCategory.php)
- [app/Listeners/Auth/Login.php](app/Listeners/Auth/Login.php)
- [app/Listeners/Auth/Logout.php](app/Listeners/Auth/Logout.php)
- [app/Providers/App.php](app/Providers/App.php)
- [app/Providers/Macro.php](app/Providers/Macro.php)
- [app/Providers/Route.php](app/Providers/Route.php)
- [app/Utilities/Date.php](app/Utilities/Date.php)
- [app/Utilities/Overrider.php](app/Utilities/Overrider.php)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [config/app.php](config/app.php)
- [config/auth.php](config/auth.php)
- [config/broadcasting.php](config/broadcasting.php)
- [config/cache.php](config/cache.php)
- [config/charts.php](config/charts.php)
- [config/cors.php](config/cors.php)
- [config/database.php](config/database.php)
- [config/filesystems.php](config/filesystems.php)
- [config/ide-helper.php](config/ide-helper.php)
- [config/mail.php](config/mail.php)
- [config/queue.php](config/queue.php)
- [config/services.php](config/services.php)
- [config/session.php](config/session.php)
- [config/view.php](config/view.php)
- [modules/.gitkeep](modules/.gitkeep)
- [nginx.example.com.conf](nginx.example.com.conf)
- [overrides/Illuminate/View/Concerns/ManagesStacks.php](overrides/Illuminate/View/Concerns/ManagesStacks.php)
- [phpunit.xml](phpunit.xml)
- [resources/lang/en-GB/updates.php](resources/lang/en-GB/updates.php)
- [routes/web.php](routes/web.php)
- [tests/CreatesApplication.php](tests/CreatesApplication.php)
- [tests/Feature/Banking/TransactionsTest.php](tests/Feature/Banking/TransactionsTest.php)
- [tests/Feature/Common/ItemsTest.php](tests/Feature/Common/ItemsTest.php)
- [tests/Feature/Purchases/BillsTest.php](tests/Feature/Purchases/BillsTest.php)
- [tests/Feature/Purchases/VendorsTest.php](tests/Feature/Purchases/VendorsTest.php)
- [tests/Feature/Sales/CustomersTest.php](tests/Feature/Sales/CustomersTest.php)
- [tests/Feature/Sales/InvoicesTest.php](tests/Feature/Sales/InvoicesTest.php)
- [tests/Feature/Settings/CategoriesTest.php](tests/Feature/Settings/CategoriesTest.php)
- [tests/Feature/Settings/CurrenciesTest.php](tests/Feature/Settings/CurrenciesTest.php)
- [tests/Feature/Settings/TaxesTest.php](tests/Feature/Settings/TaxesTest.php)
- [tests/TestCase.php](tests/TestCase.php)
- [tests/Unit/ExampleTest.php](tests/Unit/ExampleTest.php)
- [tests/Unit/Imports/Banking/TransfersImportTest.php](tests/Unit/Imports/Banking/TransfersImportTest.php)
- [tests/Unit/Utilities/DateImportParsingTest.php](tests/Unit/Utilities/DateImportParsingTest.php)

</details>



## Purpose and Scope
This document details the test suite and Continuous Integration (CI) architecture of Akaunting. It covers the test runner environment, the base test classes (`FeatureTestCase`), the organization of feature and unit tests across business domains, configuration files (`phpunit.xml`, `.env.testing`), and the automated GitHub Actions pipeline that executes parallel testing across multiple PHP versions.

---

## 1. Test Suite Architecture and Base Test Classes

The Akaunting test suite is built on top of PHPUnit and Laravel's testing helper components. Feature tests extend a common base class, `Tests\Feature\FeatureTestCase`, which provisions the multi-tenant test environment, sets up company scopes, handles authentication helpers, and manages database states.

### Key Test Classes and Base Setup
Feature tests such as `InvoicesTest`, `BillsTest`, `ItemsTest`, and `CustomersTest` inherit from `FeatureTestCase` [tests/Feature/Sales/InvoicesTest.php:17-19](), [tests/Feature/Purchases/BillsTest.php:16-18](), [tests/Feature/Common/ItemsTest.php:11-13](), [tests/Feature/Sales/CustomersTest.php:11-13](). These classes make use of model factories, request generators, and assertions for database records, HTTP status codes, and flash messages.

```mermaid
graph TD
    A["PHPUnit Test Runner"] --> B["Tests\\Feature\\FeatureTestCase"]
    B --> C["Tests\\Feature\\Sales\\InvoicesTest"]
    B --> D["Tests\\Feature\\Purchases\\BillsTest"]
    B --> E["Tests\\Feature\\Common\\ItemsTest"]
    B --> F["Tests\\Feature\\Sales\\CustomersTest"]
    C --> G["Database::factory()"]
    D --> G
    E --> G
    F --> G

    sublink1["Sources: tests/Feature/Sales/InvoicesTest.php:17-19, tests/Feature/Purchases/BillsTest.php:16-18, tests/Feature/Common/ItemsTest.php:11-13, tests/Feature/Sales/CustomersTest.php:11-13"]
```
*Sources: `tests/Feature/Sales/InvoicesTest.php:17-19`, `tests/Feature/Purchases/BillsTest.php:16-18`, `tests/Feature/Common/ItemsTest.php:11-13`, `tests/Feature/Sales/CustomersTest.php:11-13`*

---

## 2. Test Organization (Feature vs. Unit Tests)

The `tests/` directory is structured into distinct subdirectories mapped under the `Tests\\` PSR-4 namespace in `composer.json` [composer.json:128-132]().

| Test Category | Path | Scope and Purpose |
| :--- | :--- | :--- |
| **Feature Tests** | `tests/Feature/` | End-to-end HTTP requests, controller assertions, tenant scoping, CRUD operations across modules (Sales, Purchases, Banking, Common, Settings). |
| **Unit Tests** | `tests/Unit/` | Isolated tests for individual components, utility parsers (`DateImportParsingTest`), import/export logic (`TransfersImportTest`), and business rule calculations. |

```mermaid
graph TD
    Root["Tests Directory tests/"] --> Feature["tests/Feature/"]
    Root --> Unit["tests/Unit/"]
    Feature --> Sales["Sales/ (InvoicesTest.php, CustomersTest.php)"]
    Feature --> Purchases["Purchases/ (BillsTest.php, VendorsTest.php)"]
    Feature --> Common["Common/ (ItemsTest.php)"]
    Unit --> BankingUnit["Banking/ (TransfersImportTest.php)"]
    Unit --> UtilityUnit["Utilities/ (DateImportParsingTest.php)"]

    sublink2["Sources: composer.json:128-132, tests/Feature/Sales/InvoicesTest.php:3-19, tests/Feature/Purchases/BillsTest.php:3-18"]
```
*Sources: `composer.json:128-132`, `tests/Feature/Sales/InvoicesTest.php:3-19`, `tests/Feature/Purchases/BillsTest.php:3-18`*

---

## 3. Configuration and Environment Setup

Testing relies on dedicated configuration and environment files to prevent data corruption on production or local development databases.

* **Environment Copying**: In CI and automated test scripts, `.env.testing` is copied to `.env` before test execution [.github/workflows/tests.yml:38-39]().
* **Test Dependencies**: Development dependencies specified in `composer.json` include `phpunit/phpunit` (`^10.5.63`), `brianium/paratest` (`^7.3.2`), and `nunomaduro/collision` (`^7.0`) [composer.json:80-89]().
* **Test Invocation Script**: The `composer test` script installs dependencies, sets up autoloaders, and prepares the environment [composer.json:157-160]().

```mermaid
graph LR
    EnvTesting[".env.testing"] -->|Copy action| Env[".env"]
    Env --> PhpUnit["PHPUnit Execution"]
    PhpUnit --> Parallel["php artisan test --parallel"]

    sublink3["Sources: .github/workflows/tests.yml:38-51, composer.json:157-160"]
```
*Sources: `.github/workflows/tests.yml:38-51`, `composer.json:157-160`*

---

## 4. Continuous Integration Pipeline (GitHub Actions)

Akaunting uses GitHub Actions (`.github/workflows/tests.yml`) to run the test suite automatically on every push, pull request, and daily schedule [.github/workflows/tests.yml:1-9]().

### Workflow Execution Flow

1. **Matrix Strategy**: Tests run across PHP versions `8.1`, `8.2`, and `8.3` on `ubuntu-latest` [.github/workflows/tests.yml:13-20]().
2. **Setup Steps**:
   - Checks out the repository code [.github/workflows/tests.yml:22-23]().
   - Restores Composer dependency cache using `actions/cache` [.github/workflows/tests.yml:25-30]().
   - Sets up PHP via `shivammathur/setup-php` with necessary extensions (`bcmath`, `ctype`, `dom`, `fileinfo`, `intl`, `gd`, `json`, `mbstring`, `pdo`, `pdo_sqlite`, `openssl`, `sqlite`, `xml`, `zip`) [.github/workflows/tests.yml:31-36]().
3. **Asset Compilation**:
   - Copies `.env.testing` to `.env` [.github/workflows/tests.yml:38-39]().
   - Installs Node dependencies (`npm install`) and compiles assets (`npm run production`) [.github/workflows/tests.yml:41-45]().
4. **Execution**:
   - Installs test dependencies via `composer test` [.github/workflows/tests.yml:47-48]().
   - Executes the test suite in parallel using `php artisan test --parallel` [.github/workflows/tests.yml:50-51]().

```mermaid
graph TD
    Trigger["GitHub Action Trigger (push, PR, schedule)"] --> Checkout["Checkout Code actions/checkout@v4"]
    Checkout --> Cache["Cache Composer Dependencies"]
    Cache --> SetupPHP["Setup PHP (8.1, 8.2, 8.3) + Extensions"]
    SetupPHP --> CopyEnv["Copy .env.testing to .env"]
    CopyEnv --> NPM["Install NPM & Compile Assets (npm run production)"]
    NPM --> Composer["Run composer test"]
    Composer --> ParallelTests["Execute Parallel Tests (php artisan test --parallel)"]

    sublink4["Sources: .github/workflows/tests.yml:1-51"]
```
*Sources: `.github/workflows/tests.yml:1-51`*

---

# Page: Build Tooling and Asset Pipeline

# Build Tooling and Asset Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.env.testing](.env.testing)
- [.npmrc](.npmrc)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [app/Console/Commands/Install.php](app/Console/Commands/Install.php)
- [app/Console/Commands/InstallRefresh.php](app/Console/Commands/InstallRefresh.php)
- [app/Console/Kernel.php](app/Console/Kernel.php)
- [app/Http/Controllers/Install/Database.php](app/Http/Controllers/Install/Database.php)
- [app/Http/Controllers/Install/Language.php](app/Http/Controllers/Install/Language.php)
- [app/Http/Controllers/Install/Requirements.php](app/Http/Controllers/Install/Requirements.php)
- [app/Http/Controllers/Install/Settings.php](app/Http/Controllers/Install/Settings.php)
- [app/Http/Requests/Install/Setting.php](app/Http/Requests/Install/Setting.php)
- [app/Listeners/Menu/ShowInNotifications.php](app/Listeners/Menu/ShowInNotifications.php)
- [app/Listeners/Menu/ShowInSettings.php](app/Listeners/Menu/ShowInSettings.php)
- [app/Utilities/Installer.php](app/Utilities/Installer.php)
- [config/laravel-model-caching.php](config/laravel-model-caching.php)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [presets.js](presets.js)
- [public/akaunting-js/generalAction.js](public/akaunting-js/generalAction.js)
- [public/css/app.css](public/css/app.css)
- [resources/assets/sass/app.css](resources/assets/sass/app.css)
- [resources/lang/en-GB/install.php](resources/lang/en-GB/install.php)
- [resources/views/components/form/index.blade.php](resources/views/components/form/index.blade.php)
- [resources/views/components/index/category.blade.php](resources/views/components/index/category.blade.php)
- [resources/views/components/table/td.blade.php](resources/views/components/table/td.blade.php)
- [resources/views/components/table/th.blade.php](resources/views/components/table/th.blade.php)
- [resources/views/install/database/create.blade.php](resources/views/install/database/create.blade.php)
- [resources/views/install/language/create.blade.php](resources/views/install/language/create.blade.php)
- [resources/views/install/requirements/show.blade.php](resources/views/install/requirements/show.blade.php)
- [resources/views/widgets/account_balance.blade.php](resources/views/widgets/account_balance.blade.php)
- [resources/views/widgets/cash_flow.blade.php](resources/views/widgets/cash_flow.blade.php)
- [safelist.txt](safelist.txt)
- [server.php](server.php)
- [webpack.mix.js](webpack.mix.js)

</details>



This page documents the build tooling, asset compilation pipeline, and frontend dependency management for Akaunting. It details how [package.json]() scripts orchestrate Node.js tasks, how [webpack.mix.js]() bundles modular JavaScript views and stylesheets using Laravel Mix, and how [presets.js]() and [safelist.txt]() govern the Tailwind CSS design system compilation into the [public/]() layout.

---

## 1. Package Configuration and Build Scripts

Akaunting manages its frontend dependencies and compilation workflows through Node.js and npm. The project specifies a strict Node version engine constraint (`>=18 <21`) inside [package.json]() to guarantee compatibility with Webpack 5 and Laravel Mix [package.json:5-7]().

The build interface exposes several primary commands mapped to `npm run` [package.json:8-16]():
* `dev` / `development`: Runs an unminified compilation pass using [webpack.mix.js]().
* `watch`: Keeps Webpack running in watch mode, recompiling assets upon file changes.
* `watch-poll`: Executes watch mode with polling enabled (`--watch-options-poll=1000`), useful for containerized or virtualized environments [package.json:12]().
* `hot`: Enables hot module replacement (HMR) via Laravel Mix [package.json:13]().
* `prod` / `production`: Triggers an optimized production build, enabling asset versioning/hashing [package.json:14-15]().

```mermaid
graph TD
    A["package.json"] -->|"npm run dev"| B[webpack.mix.js]
    A -->|"npm run prod"| C["webpack.mix.js --production"]
    B --> D["Unminified Assets in public/"]
    C --> E["Minified & Versioned Assets in public/"]

    sub: package.json scripts and execution flow
```
*Sources: [package.json:1-108]()*

---

## 2. Webpack Mix Asset Bundling Architecture

The core compilation logic is centralized in [webpack.mix.js](), which acts as a wrapper around Webpack 5 via Laravel Mix [webpack.mix.js:1-82](). The configuration defines a public output path set to `public/` and assigns custom filename patterns for chunks and main bundles [webpack.mix.js:18-24]().

Instead of compiling a single monolithic script, Akaunting splits its JavaScript architecture into view-specific bundles corresponding to administrative modules (Auth, Banking, Common, Settings, Install, Wizard, Modules, and Portal) [webpack.mix.js:35-72]().

### Key Compilation Targets
* **Authentication**: [webpack.mix.js:36-37]() compiles `resources/assets/js/views/auth/common.js` and `users.js` into `public/js/auth/`.
* **Banking**: [webpack.mix.js:40-43]() compiles accounts, transactions, transfers, and reconciliations into `public/js/banking/`.
* **Common Views**: [webpack.mix.js:46-52]() compiles core entities like contacts, companies, dashboards, documents (`documents.min.js`), imports, items, and reports.
* **Install & Wizard**: [webpack.mix.js:55-59]() handles setup wizard flows (`wizard.min.js`) and database/requirement installations.
* **Settings & Modules**: [webpack.mix.js:62-71]() manages category, currency, tax, and application setting scripts alongside app marketplace scripts.

```mermaid
graph TD
    subgraph JS_Inputs ["JavaScript Sources (resources/assets/js/)"]
        Auth["views/auth/common.js"]
        Banking["views/banking/transactions.js"]
        Common["views/common/documents.js"]
        Settings["views/settings/settings.js"]
    end

    subgraph Mix ["webpack.mix.js & Laravel Mix"]
        Webpack["Webpack 5 Bundler"]
        VueLoader["vue-loader (.vue support)"]
        PostCSS["PostCSS & Tailwind"]
    end

    subgraph Public_Output ["Compiled Output (public/)"]
        PubAuth["public/js/auth/common.min.js"]
        PubBanking["public/js/banking/transactions.min.js"]
        PubCommon["public/js/common/documents.min.js"]
        PubSettings["public/js/settings/settings.min.js"]
        PubCSS["public/css/app.css"]
    end

    Auth --> Webpack
    Banking --> Webpack
    Common --> Webpack
    Settings --> Webpack
    
    Webpack --> VueLoader
    VueLoader --> PubAuth
    VueLoader --> PubBanking
    VueLoader --> PubCommon
    VueLoader --> PubSettings

    ResourcesSass["resources/assets/sass/app.css"] --> PostCSS
    PostCSS --> PubCSS

    sub: Webpack Mix Asset Bundling Pipeline
```
*Sources: [webpack.mix.js:1-82]()*

---

## 3. Tailwind CSS Design System and Safelist

Styling in Akaunting is powered by Tailwind CSS v3, structured through [presets.js]() and compiled via PostCSS [webpack.mix.js:75-78](). 

### Configuration & Presets
The [presets.js]() file defines custom design tokens, extending the default theme with [Quicksand]() as the primary sans font family [presets.js:5-9](), custom font sizes [presets.js:76-84](), and a robust brand color palette including `green`, `purple`, `red`, `orange`, `blue`, `black`, `lilac`, `golden`, `rose`, `silver`, `pastel_green`, and `peach_orange` [presets.js:86-225]().

### Safelist Strategy
Because Akaunting dynamically generates utility classes in backend Blade components, database-driven settings, and UI presenters (such as [vendor/akaunting/laravel-menu/src/Presenters/Admin/Tailwind.php]()), a comprehensive regex safelist is maintained in [presets.js]() and augmented by [safelist.txt]() [presets.js:13-68](), [safelist.txt:1-116](). 

The safelist ensures that critical dynamic utilities are never purged during production builds:
* Margins and padding with RTL/LTR directional variants (`^p-`, `^m-`, `ltr:`, `rtl:`) [presets.js:25-34]()
* Positioning utilities (`^left-`, `^right-`, `^inset-`, `^top-`, `^bottom-`) [presets.js:35-63]()
* Width, height, and transform utilities (`^w`, `^h`, `^translate`) [presets.js:46-67]()
* Specific hover states and breakpoint overrides defined in [safelist.txt]() [safelist.txt:1-116]()

```mermaid
graph TD
    Presets["presets.js"] --> TailwindEngine["Tailwind CSS Purge & Compile Engine"]
    SafelistTxt["safelist.txt"] --> TailwindEngine
    BladeViews["resources/views/**/*.blade.php"] --> TailwindEngine
    VueFiles["resources/assets/js/**/*.vue"] --> TailwindEngine
    
    TailwindEngine --> OutputCSS["public/css/app.css"]

    sub: Tailwind CSS Compilation and Safelist Resolution
```
*Sources: [presets.js:1-68]*, [safelist.txt:1-116]*, [webpack.mix.js:75-78]()*

---

## 4. Compiled Asset Layout and Production Versioning

All compiled assets are output into the public directory layout referenced by Blade templates and asset helpers:
* `public/js/`: Contains modular subdirectories (`auth/`, `banking/`, `common/`, `settings/`, `install/`, `wizard/`, `modules/`, `portal/`) containing minified `.min.js` bundles [webpack.mix.js:35-72]().
* `public/css/app.css`: The master stylesheet compiled from [resources/assets/sass/app.css](), which imports Quill editor styles, Dropzone styles, and Tailwind directives (`@tailwind base`, `@tailwind components`, `@tailwind utilities`) [resources/assets/sass/app.css:1-6](), [webpack.mix.js:75-77]().

### Production Versioning Workflow
When running production builds (`npm run production`), [webpack.mix.js]() executes `mix.version()` [webpack.mix.js:80-82](). This appends unique content hashes to asset filenames and updates Laravel's internal manifest mapping, preventing browser caching issues after core updates or plugin installations.

```mermaid
graph LR
    DevBuild["npm run dev"] --> Unhashed["public/js/.../*.min.js (Static Names)"]
    ProdBuild["npm run prod"] --> Versioned["public/js/.../*.min.js?id=hash"]
    ProdBuild --> Manifest["mix-manifest.json Mapping"]

    sub: Development vs Production Asset Layout Flow
```
*Sources: [webpack.mix.js:17-83]*, [package.json:8-16]()*

---

# Page: Localization and Internationalization

# Localization and Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Http/Controllers/Settings/Categories.php](app/Http/Controllers/Settings/Categories.php)
- [app/Models/Setting/Category.php](app/Models/Setting/Category.php)
- [app/Traits/Categories.php](app/Traits/Categories.php)
- [config/language.php](config/language.php)
- [config/search-string.php](config/search-string.php)
- [config/setting.php](config/setting.php)
- [config/type.php](config/type.php)
- [resources/lang/ar-SA/bulk_actions.php](resources/lang/ar-SA/bulk_actions.php)
- [resources/lang/ar-SA/documents.php](resources/lang/ar-SA/documents.php)
- [resources/lang/ar-SA/general.php](resources/lang/ar-SA/general.php)
- [resources/lang/ar-SA/import.php](resources/lang/ar-SA/import.php)
- [resources/lang/ar-SA/install.php](resources/lang/ar-SA/install.php)
- [resources/lang/ar-SA/invoices.php](resources/lang/ar-SA/invoices.php)
- [resources/lang/ar-SA/items.php](resources/lang/ar-SA/items.php)
- [resources/lang/ar-SA/messages.php](resources/lang/ar-SA/messages.php)
- [resources/lang/ar-SA/modules.php](resources/lang/ar-SA/modules.php)
- [resources/lang/ar-SA/notifications.php](resources/lang/ar-SA/notifications.php)
- [resources/lang/ar-SA/reconciliations.php](resources/lang/ar-SA/reconciliations.php)
- [resources/lang/ar-SA/recurring.php](resources/lang/ar-SA/recurring.php)
- [resources/lang/ar-SA/reports.php](resources/lang/ar-SA/reports.php)
- [resources/lang/ar-SA/settings.php](resources/lang/ar-SA/settings.php)
- [resources/lang/ar-SA/transfers.php](resources/lang/ar-SA/transfers.php)
- [resources/lang/ar-SA/validation.php](resources/lang/ar-SA/validation.php)
- [resources/lang/ar-SA/widgets.php](resources/lang/ar-SA/widgets.php)
- [resources/lang/bn-BD/accounts.php](resources/lang/bn-BD/accounts.php)
- [resources/lang/ca-ES/accounts.php](resources/lang/ca-ES/accounts.php)
- [resources/lang/ca-ES/customers.php](resources/lang/ca-ES/customers.php)
- [resources/lang/ca-ES/general.php](resources/lang/ca-ES/general.php)
- [resources/lang/da-DK/accounts.php](resources/lang/da-DK/accounts.php)
- [resources/lang/de-DE/bulk_actions.php](resources/lang/de-DE/bulk_actions.php)
- [resources/lang/de-DE/companies.php](resources/lang/de-DE/companies.php)
- [resources/lang/de-DE/customers.php](resources/lang/de-DE/customers.php)
- [resources/lang/de-DE/documents.php](resources/lang/de-DE/documents.php)
- [resources/lang/de-DE/general.php](resources/lang/de-DE/general.php)
- [resources/lang/de-DE/header.php](resources/lang/de-DE/header.php)
- [resources/lang/de-DE/import.php](resources/lang/de-DE/import.php)
- [resources/lang/de-DE/invoices.php](resources/lang/de-DE/invoices.php)
- [resources/lang/de-DE/items.php](resources/lang/de-DE/items.php)
- [resources/lang/de-DE/messages.php](resources/lang/de-DE/messages.php)
- [resources/lang/de-DE/modules.php](resources/lang/de-DE/modules.php)
- [resources/lang/de-DE/notifications.php](resources/lang/de-DE/notifications.php)
- [resources/lang/de-DE/recurring.php](resources/lang/de-DE/recurring.php)
- [resources/lang/de-DE/reports.php](resources/lang/de-DE/reports.php)
- [resources/lang/de-DE/settings.php](resources/lang/de-DE/settings.php)
- [resources/lang/de-DE/taxes.php](resources/lang/de-DE/taxes.php)
- [resources/lang/de-DE/transactions.php](resources/lang/de-DE/transactions.php)
- [resources/lang/de-DE/validation.php](resources/lang/de-DE/validation.php)
- [resources/lang/en-GB/general.php](resources/lang/en-GB/general.php)
- [resources/lang/en-GB/reports.php](resources/lang/en-GB/reports.php)
- [resources/lang/en-US/general.php](resources/lang/en-US/general.php)
- [resources/lang/en-US/reports.php](resources/lang/en-US/reports.php)
- [resources/lang/es-CO/auth.php](resources/lang/es-CO/auth.php)
- [resources/lang/fr-FR/auth.php](resources/lang/fr-FR/auth.php)
- [resources/lang/fr-FR/bulk_actions.php](resources/lang/fr-FR/bulk_actions.php)
- [resources/lang/fr-FR/countries.php](resources/lang/fr-FR/countries.php)
- [resources/lang/fr-FR/documents.php](resources/lang/fr-FR/documents.php)
- [resources/lang/fr-FR/general.php](resources/lang/fr-FR/general.php)
- [resources/lang/fr-FR/header.php](resources/lang/fr-FR/header.php)
- [resources/lang/fr-FR/import.php](resources/lang/fr-FR/import.php)
- [resources/lang/fr-FR/install.php](resources/lang/fr-FR/install.php)
- [resources/lang/fr-FR/messages.php](resources/lang/fr-FR/messages.php)
- [resources/lang/fr-FR/modules.php](resources/lang/fr-FR/modules.php)
- [resources/lang/fr-FR/notifications.php](resources/lang/fr-FR/notifications.php)
- [resources/lang/fr-FR/passwords.php](resources/lang/fr-FR/passwords.php)
- [resources/lang/fr-FR/reports.php](resources/lang/fr-FR/reports.php)
- [resources/lang/fr-FR/settings.php](resources/lang/fr-FR/settings.php)
- [resources/lang/fr-FR/transactions.php](resources/lang/fr-FR/transactions.php)
- [resources/lang/fr-FR/updates.php](resources/lang/fr-FR/updates.php)
- [resources/lang/fr-FR/validation.php](resources/lang/fr-FR/validation.php)
- [resources/lang/hi-IN/accounts.php](resources/lang/hi-IN/accounts.php)
- [resources/lang/id-ID/currencies.php](resources/lang/id-ID/currencies.php)
- [resources/lang/ne-NP/general.php](resources/lang/ne-NP/general.php)
- [resources/lang/pt-BR/auth.php](resources/lang/pt-BR/auth.php)
- [resources/lang/pt-BR/updates.php](resources/lang/pt-BR/updates.php)
- [resources/lang/sl-SI/accounts.php](resources/lang/sl-SI/accounts.php)
- [resources/lang/sl-SI/general.php](resources/lang/sl-SI/general.php)
- [resources/lang/sv-SE/accounts.php](resources/lang/sv-SE/accounts.php)
- [resources/lang/sv-SE/general.php](resources/lang/sv-SE/general.php)
- [resources/lang/tr-TR/accounts.php](resources/lang/tr-TR/accounts.php)
- [resources/lang/tr-TR/auth.php](resources/lang/tr-TR/auth.php)
- [resources/lang/tr-TR/bills.php](resources/lang/tr-TR/bills.php)
- [resources/lang/tr-TR/documents.php](resources/lang/tr-TR/documents.php)
- [resources/lang/tr-TR/general.php](resources/lang/tr-TR/general.php)
- [resources/lang/tr-TR/header.php](resources/lang/tr-TR/header.php)
- [resources/lang/tr-TR/import.php](resources/lang/tr-TR/import.php)
- [resources/lang/tr-TR/invoices.php](resources/lang/tr-TR/invoices.php)
- [resources/lang/tr-TR/messages.php](resources/lang/tr-TR/messages.php)
- [resources/lang/tr-TR/modules.php](resources/lang/tr-TR/modules.php)
- [resources/lang/tr-TR/notifications.php](resources/lang/tr-TR/notifications.php)
- [resources/lang/tr-TR/passwords.php](resources/lang/tr-TR/passwords.php)
- [resources/lang/tr-TR/reports.php](resources/lang/tr-TR/reports.php)
- [resources/lang/tr-TR/settings.php](resources/lang/tr-TR/settings.php)
- [resources/lang/tr-TR/transactions.php](resources/lang/tr-TR/transactions.php)
- [resources/lang/tr-TR/updates.php](resources/lang/tr-TR/updates.php)
- [resources/lang/tr-TR/validation.php](resources/lang/tr-TR/validation.php)
- [resources/views/settings/categories/index.blade.php](resources/views/settings/categories/index.blade.php)
- [resources/views/settings/categories/sub_category.blade.php](resources/views/settings/categories/sub_category.blade.php)

</details>



## Purpose and Scope

This document provides a high-level overview of Akaunting's localization and internationalization (i18n/l10n) architecture. The platform supports multi-language operations, region-specific formatting, Right-to-Left (RTL) text layouts, and automated translation synchronization with Crowdin. 

For deep technical details on per-locale file layouts, specific translation keys, and formatting mechanics, see the child pages:
- [Translation File Structure and Keys](#9.1)
- [Runtime Localization Mechanics](#9.2)

---

## Translation Files and Resource Organization

Akaunting stores localization assets within Laravel's standard directory layout under `resources/lang/`, where `en-GB` serves as the primary source locale [resources/lang/en-GB/general.php:1-86](). Translation keys are grouped into functional domains such as general UI elements, financial documents, messages, and settings.

For a comprehensive breakdown of directory hierarchies, specific key structures across core modules, and conventions for adding custom translation strings, see [Translation File Structure and Keys](#9.1).

```mermaid
graph TB
    LangDir["resources/lang/"] --> EnGB["en-GB/ (Source)"]
    LangDir --> DeDE["de-DE/ (German)"]
    LangDir --> EsES["es-ES/ (Spanish)"]
    LangDir --> ArSA["ar-SA/ (Arabic - RTL)"]
    
    EnGB --> GeneralPhp["general.php"]
    EnGB --> MessagesPhp["messages.php"]
    EnGB --> InvoicesPhp["invoices.php"]

    Sources: [resources/lang/en-GB/general.php:1-86]()
```

---

## Runtime Localization Mechanics

Runtime localization manages how locales are detected, persisted, and applied to incoming HTTP requests. The process integrates `akaunting/laravel-language` middleware with user preferences, company defaults, and browser header detection.

For details on the locale detection priority stack, the `Translations` trait, date/number/money formatting middleware, and RTL layout handling, see [Runtime Localization Mechanics](#9.2).

```mermaid
graph TB
    Request["HTTP Request"] --> LangMW["Akaunting\\Language\\Middleware\\SetLocale"]
    LangMW --> SessionCheck["Check Session Locale"]
    SessionCheck -->|Found| SetApp["App::setLocale()"]
    SessionCheck -->|Not Found| UserPref["Check User/Company Setting"]
    UserPref --> SetApp
    SetApp --> Output["Rendered UI / RTL Layout"]

    Sources: [config/language.php:90-97]()
```

---

## Language Package Configuration (`config/language.php`)

The `akaunting/laravel-language` package configures allowed locales, fallback strategies, route prefixes, and flags rendering. The configuration file defines the active language list and runtime options.

[config/language.php:139-160]()
```php
    'allowed' => [
        'ar-SA',
        'de-DE',
        'en-GB',
        'es-ES',
        'fr-FR',
        'tr-TR',
        'zh-CN',
    ],
```

The configuration controls auto-detection from browser headers, session vs. referer strategies, and carbon/date library integrations [config/language.php:38-76]().

Sources: [config/language.php:38-160]()

---

## Crowdin Integration and Translation Workflows

Akaunting uses Crowdin to manage community translations. Synchronization between the GitHub repository and the Crowdin platform is handled through automated workflows.

```mermaid
graph TB
    SourceCode["resources/lang/en-GB/*.php"] -->|GitHub Action| CrowdinAPI["Crowdin Platform"]
    CrowdinAPI -->|Community Translators| CrowdinAPI
    CrowdinAPI -->|Pull Request| TargetCode["resources/lang/{locale}/*.php"]

    Sources: [.github/workflows/translations.yml]()
```

The synchronization process uploads master source files (`en-GB`), downloads completed translations for supported locales, and generates automated pull requests for review and merging into the codebase.

Sources: [.github/workflows/translations.yml]()

---

# Page: Translation File Structure and Keys

# Translation File Structure and Keys

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/Http/Controllers/Settings/Categories.php](app/Http/Controllers/Settings/Categories.php)
- [app/Models/Setting/Category.php](app/Models/Setting/Category.php)
- [app/Traits/Categories.php](app/Traits/Categories.php)
- [config/search-string.php](config/search-string.php)
- [config/setting.php](config/setting.php)
- [config/type.php](config/type.php)
- [resources/lang/bs-BA/documents.php](resources/lang/bs-BA/documents.php)
- [resources/lang/bs-BA/general.php](resources/lang/bs-BA/general.php)
- [resources/lang/bs-BA/recurring.php](resources/lang/bs-BA/recurring.php)
- [resources/lang/bs-BA/reports.php](resources/lang/bs-BA/reports.php)
- [resources/lang/bs-BA/settings.php](resources/lang/bs-BA/settings.php)
- [resources/lang/ca-ES/documents.php](resources/lang/ca-ES/documents.php)
- [resources/lang/ca-ES/reports.php](resources/lang/ca-ES/reports.php)
- [resources/lang/ca-ES/transactions.php](resources/lang/ca-ES/transactions.php)
- [resources/lang/da-DK/bills.php](resources/lang/da-DK/bills.php)
- [resources/lang/da-DK/documents.php](resources/lang/da-DK/documents.php)
- [resources/lang/da-DK/footer.php](resources/lang/da-DK/footer.php)
- [resources/lang/da-DK/general.php](resources/lang/da-DK/general.php)
- [resources/lang/da-DK/import.php](resources/lang/da-DK/import.php)
- [resources/lang/da-DK/install.php](resources/lang/da-DK/install.php)
- [resources/lang/da-DK/invoices.php](resources/lang/da-DK/invoices.php)
- [resources/lang/da-DK/messages.php](resources/lang/da-DK/messages.php)
- [resources/lang/da-DK/modules.php](resources/lang/da-DK/modules.php)
- [resources/lang/da-DK/notifications.php](resources/lang/da-DK/notifications.php)
- [resources/lang/da-DK/passwords.php](resources/lang/da-DK/passwords.php)
- [resources/lang/da-DK/portal.php](resources/lang/da-DK/portal.php)
- [resources/lang/da-DK/reconciliations.php](resources/lang/da-DK/reconciliations.php)
- [resources/lang/da-DK/recurring.php](resources/lang/da-DK/recurring.php)
- [resources/lang/da-DK/reports.php](resources/lang/da-DK/reports.php)
- [resources/lang/da-DK/settings.php](resources/lang/da-DK/settings.php)
- [resources/lang/da-DK/transfers.php](resources/lang/da-DK/transfers.php)
- [resources/lang/en-AU/customers.php](resources/lang/en-AU/customers.php)
- [resources/lang/en-AU/documents.php](resources/lang/en-AU/documents.php)
- [resources/lang/en-AU/general.php](resources/lang/en-AU/general.php)
- [resources/lang/en-AU/import.php](resources/lang/en-AU/import.php)
- [resources/lang/en-AU/messages.php](resources/lang/en-AU/messages.php)
- [resources/lang/en-AU/portal.php](resources/lang/en-AU/portal.php)
- [resources/lang/en-AU/reports.php](resources/lang/en-AU/reports.php)
- [resources/lang/en-AU/settings.php](resources/lang/en-AU/settings.php)
- [resources/lang/en-AU/transactions.php](resources/lang/en-AU/transactions.php)
- [resources/lang/en-AU/validation.php](resources/lang/en-AU/validation.php)
- [resources/lang/en-GB/bills.php](resources/lang/en-GB/bills.php)
- [resources/lang/en-GB/general.php](resources/lang/en-GB/general.php)
- [resources/lang/en-GB/invoices.php](resources/lang/en-GB/invoices.php)
- [resources/lang/en-GB/reports.php](resources/lang/en-GB/reports.php)
- [resources/lang/en-US/general.php](resources/lang/en-US/general.php)
- [resources/lang/en-US/messages.php](resources/lang/en-US/messages.php)
- [resources/lang/en-US/reports.php](resources/lang/en-US/reports.php)
- [resources/lang/fr-FR/recurring.php](resources/lang/fr-FR/recurring.php)
- [resources/lang/hi-IN/bills.php](resources/lang/hi-IN/bills.php)
- [resources/lang/hi-IN/bulk_actions.php](resources/lang/hi-IN/bulk_actions.php)
- [resources/lang/hi-IN/documents.php](resources/lang/hi-IN/documents.php)
- [resources/lang/hi-IN/general.php](resources/lang/hi-IN/general.php)
- [resources/lang/hi-IN/import.php](resources/lang/hi-IN/import.php)
- [resources/lang/hi-IN/invoices.php](resources/lang/hi-IN/invoices.php)
- [resources/lang/hi-IN/items.php](resources/lang/hi-IN/items.php)
- [resources/lang/hi-IN/messages.php](resources/lang/hi-IN/messages.php)
- [resources/lang/hi-IN/recurring.php](resources/lang/hi-IN/recurring.php)
- [resources/lang/hi-IN/reports.php](resources/lang/hi-IN/reports.php)
- [resources/lang/hi-IN/settings.php](resources/lang/hi-IN/settings.php)
- [resources/lang/hi-IN/transactions.php](resources/lang/hi-IN/transactions.php)
- [resources/lang/hi-IN/validation.php](resources/lang/hi-IN/validation.php)
- [resources/lang/ne-NP/settings.php](resources/lang/ne-NP/settings.php)
- [resources/lang/nl-NL/accounts.php](resources/lang/nl-NL/accounts.php)
- [resources/lang/nl-NL/auth.php](resources/lang/nl-NL/auth.php)
- [resources/lang/nl-NL/companies.php](resources/lang/nl-NL/companies.php)
- [resources/lang/nl-NL/customers.php](resources/lang/nl-NL/customers.php)
- [resources/lang/nl-NL/documents.php](resources/lang/nl-NL/documents.php)
- [resources/lang/nl-NL/general.php](resources/lang/nl-NL/general.php)
- [resources/lang/nl-NL/header.php](resources/lang/nl-NL/header.php)
- [resources/lang/nl-NL/import.php](resources/lang/nl-NL/import.php)
- [resources/lang/nl-NL/install.php](resources/lang/nl-NL/install.php)
- [resources/lang/nl-NL/invoices.php](resources/lang/nl-NL/invoices.php)
- [resources/lang/nl-NL/messages.php](resources/lang/nl-NL/messages.php)
- [resources/lang/nl-NL/modules.php](resources/lang/nl-NL/modules.php)
- [resources/lang/nl-NL/notifications.php](resources/lang/nl-NL/notifications.php)
- [resources/lang/nl-NL/passwords.php](resources/lang/nl-NL/passwords.php)
- [resources/lang/nl-NL/recurring.php](resources/lang/nl-NL/recurring.php)
- [resources/lang/nl-NL/reports.php](resources/lang/nl-NL/reports.php)
- [resources/lang/nl-NL/settings.php](resources/lang/nl-NL/settings.php)
- [resources/lang/nl-NL/transactions.php](resources/lang/nl-NL/transactions.php)
- [resources/lang/nl-NL/validation.php](resources/lang/nl-NL/validation.php)
- [resources/lang/pt-BR/bulk_actions.php](resources/lang/pt-BR/bulk_actions.php)
- [resources/lang/pt-BR/customers.php](resources/lang/pt-BR/customers.php)
- [resources/lang/pt-BR/documents.php](resources/lang/pt-BR/documents.php)
- [resources/lang/pt-BR/general.php](resources/lang/pt-BR/general.php)
- [resources/lang/pt-BR/import.php](resources/lang/pt-BR/import.php)
- [resources/lang/pt-BR/invoices.php](resources/lang/pt-BR/invoices.php)
- [resources/lang/pt-BR/messages.php](resources/lang/pt-BR/messages.php)
- [resources/lang/pt-BR/modules.php](resources/lang/pt-BR/modules.php)
- [resources/lang/pt-BR/notifications.php](resources/lang/pt-BR/notifications.php)
- [resources/lang/pt-BR/passwords.php](resources/lang/pt-BR/passwords.php)
- [resources/lang/pt-BR/reports.php](resources/lang/pt-BR/reports.php)
- [resources/lang/pt-BR/settings.php](resources/lang/pt-BR/settings.php)
- [resources/lang/pt-BR/validation.php](resources/lang/pt-BR/validation.php)
- [resources/lang/pt-PT/demo.php](resources/lang/pt-PT/demo.php)
- [resources/lang/pt-PT/reconciliations.php](resources/lang/pt-PT/reconciliations.php)
- [resources/lang/pt-PT/reports.php](resources/lang/pt-PT/reports.php)
- [resources/lang/sq-AL/items.php](resources/lang/sq-AL/items.php)
- [resources/lang/sq-AL/notifications.php](resources/lang/sq-AL/notifications.php)
- [resources/lang/tr-TR/email_templates.php](resources/lang/tr-TR/email_templates.php)
- [resources/lang/tr-TR/items.php](resources/lang/tr-TR/items.php)
- [resources/views/settings/categories/index.blade.php](resources/views/settings/categories/index.blade.php)
- [resources/views/settings/categories/sub_category.blade.php](resources/views/settings/categories/sub_category.blade.php)

</details>



## Purpose and Scope

This document specifies the localization (l10n) and internationalization (i18n) architecture in Akaunting. It details the per-locale directory layout within `resources/lang/`, examines the core translation files (`general.php`, `messages.php`, `documents.php`, `settings.php`, and `validation.php`), and outlines the code conventions used to invoke, add, or override translation keys across controllers, views, and configuration bindings.

---

## Per-Locale Directory Layout

Akaunting stores localization assets inside the `resources/lang/` directory, structured using ISO locale codes (e.g., `en-GB`, `en-US`, `pt-BR`, `da-DK`, `nl-NL`). Each locale directory contains a set of PHP files returning associative arrays of translation keys.

```
resources/
└── lang/
    ├── en-GB/
    │   ├── general.php
    │   ├── invoices.php
    │   ├── bills.php
    │   ├── reports.php
    │   ├── messages.php
    │   └── settings.php
    ├── pt-BR/
    └── nl-NL/
```

When the framework processes a translation string (such as via Laravel's `trans()` or `trans_choice()` helpers), it resolves the active locale via the localization middleware and loads the corresponding array keys from these files.

### Diagram: Translation Lookup & Resolution Pipeline
```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    sub6["CodeEntitySpace"]

    sub5 --> sub6

    sub6 --> A["Illuminate\Http\Request"]
    A -->|Determines Locale| B["App\Traits\Translations"]
    B --> C["Illuminate\Translation\Translator"]
    C --> D["resources/lang/{locale}/general.php"]
    C --> E["resources/lang/{locale}/invoices.php"]
    C --> F["resources/lang/{locale}/settings.php"]
    
    D --> G["Array Return Value"]
    E --> G
    F --> G

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
```
*Sources: `resources/lang/en-GB/general.php:1-146]`, `[resources/lang/en-GB/invoices.php:1-84]`, `[config/setting.php:1-144`]*

---

## Core Key Files

Akaunting organizes strings into domain-specific files to separate general terms from module-specific or business logic entities.

### 1. `general.php`
The `general.php` file contains application-wide nouns, standard UI verbs (add, edit, delete, save, cancel), frequency definitions (daily, weekly, monthly), and core entity labels (`[resources/lang/en-GB/general.php:1-146]()`).
- **Entity Pluralization:** `dashboards`, `items`, `invoices`, `customers`, `accounts`, `categories`
- **Actions & States:** `add`, `edit`, `delete`, `enabled`, `disabled`, `loading`, `save_and_send`

### 2. `messages.php`
Stores system notification templates, validation feedback, and confirmation prompts. It handles dynamic replacements for entity creation, updates, and errors.

### 3. `documents.php`, `invoices.php`, and `bills.php`
Document-specific terminology covers line items, subtotals, tax totals, and document-specific status histories. For instance, `resources/lang/en-GB/invoices.php` defines invoice numbers, due dates, and PDF/Email actions (`[resources/lang/en-GB/invoices.php:1-83]()`).

### 4. `settings.php`
Contains labels for company preferences, default tax configurations, invoice numbering formatting, and localized date/time parameters (`[config/setting.php:1-144]()`).

### 5. `validation.php`
Provides custom attribute translations and rule overrides used by Form Requests across the application (e.g., `App\Http\Requests\Setting\Category` or `App\Http\Requests\Common\Import`).

---

## Conventions for Adding and Overriding Strings

Strings are queried using dot-notation, combining the filename (as the translation group prefix) and the array key.

### Pluralization and Choice Strings
Akaunting uses pipe (`|`) characters within translation values to handle singular and plural forms via `trans_choice()`:
```php
'dashboards' => 'Dashboard|Dashboards',
'items' => 'Item|Items',
```
Invoked in Blade templates via `[resources/views/settings/categories/index.blade.php:1-18]()`:
```php
{{ trans_choice('general.categories', 2) }}
```

### Parameter Substitution
Placeholders prefixed with a colon (`:`) allow dynamic variable injection at runtime:
```php
'delete_confirm' => 'Confirm delete :name :type?',
'disabled_type' => 'This :type is disabled',
```
Passed programmatically:
```php
trans('messages.success.created', ['type' => trans_choice('general.categories', 1)])
```

### Configuration-Driven Translation Mapping
The application configuration files link model types and system domains directly to their translation namespaces. For example, `config/type.php` maps contact types and document types to translation prefixes and form description fields (`[config/type.php:58-117]()`):

```php
// config/type.php excerpt
'contact' => [
    Contact::CUSTOMER_TYPE => [
        'translation' => [
            'prefix' => 'customers',
            'section_general_description' => 'customers.form_description.general',
        ],
    ],
]
```

### Diagram: Configuration & Type System Translation Mapping
```mermaid
graph TD
    sub7["NaturalLanguageSpace"]
    sub8["CodeEntitySpace"]

    sub7 --> sub8

    sub8 --> Cfg["config/type.php"]
    Cfg -->|Defines Prefix| Trt["App\Traits\Categories"]
    Trt -->|Resolves Types| Ctrl["App\Http\Controllers\Settings\Categories"]
    Ctrl -->|Passes to View| View["resources/views/settings/categories/index.blade.php"]
    View -->|Calls trans_choice| Ldr["Illuminate\Translation\Translator"]
    Ldr --> File["resources/lang/en-GB/general.php"]

    style Cfg fill:none,stroke:#000,stroke-width:1px
    style Trt fill:none,stroke:#000,stroke-width:1px
    style Ctrl fill:none,stroke:#000,stroke-width:1px
    style View fill:none,stroke:#000,stroke-width:1px
    style Ldr fill:none,stroke:#000,stroke-width:1px
    style File fill:none,stroke:#000,stroke-width:1px
```
*Sources: `[config/type.php:1-159]`, `[app/Traits/Categories.php:1-208]`, `[app/Http/Controllers/Settings/Categories.php:1-51]`, `[resources/views/settings/categories/index.blade.php:1-38]`*

---

# Page: Runtime Localization Mechanics

# Runtime Localization Mechanics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.gitignore](.gitignore)
- [.htaccess](.htaccess)
- [app/Events/Common/SearchStringApplied.php](app/Events/Common/SearchStringApplied.php)
- [app/Events/Common/SearchStringApplying.php](app/Events/Common/SearchStringApplying.php)
- [app/Http/Kernel.php](app/Http/Kernel.php)
- [app/Http/Middleware/Money.php](app/Http/Middleware/Money.php)
- [app/Http/Requests/Auth/User.php](app/Http/Requests/Auth/User.php)
- [app/Http/Requests/Banking/Transaction.php](app/Http/Requests/Banking/Transaction.php)
- [app/Http/Requests/Banking/Transfer.php](app/Http/Requests/Banking/Transfer.php)
- [app/Http/Requests/Common/Contact.php](app/Http/Requests/Common/Contact.php)
- [app/Http/Requests/Common/Import.php](app/Http/Requests/Common/Import.php)
- [app/Http/Requests/Common/Item.php](app/Http/Requests/Common/Item.php)
- [app/Http/Requests/Common/ReportShow.php](app/Http/Requests/Common/ReportShow.php)
- [app/Http/Requests/Document/Document.php](app/Http/Requests/Document/Document.php)
- [app/Http/Requests/Document/DocumentItem.php](app/Http/Requests/Document/DocumentItem.php)
- [app/Http/Requests/Portal/InvoiceConfirm.php](app/Http/Requests/Portal/InvoiceConfirm.php)
- [app/Http/Requests/Portal/InvoicePayment.php](app/Http/Requests/Portal/InvoicePayment.php)
- [app/Http/Requests/Portal/Profile.php](app/Http/Requests/Portal/Profile.php)
- [app/Http/Requests/Setting/Category.php](app/Http/Requests/Setting/Category.php)
- [app/Http/Requests/Setting/Currency.php](app/Http/Requests/Setting/Currency.php)
- [app/Http/Requests/Setting/Setting.php](app/Http/Requests/Setting/Setting.php)
- [app/Http/Requests/Setting/Tax.php](app/Http/Requests/Setting/Tax.php)
- [app/Models/Common/Item.php](app/Models/Common/Item.php)
- [app/Providers/Macro.php](app/Providers/Macro.php)
- [app/Providers/Route.php](app/Providers/Route.php)
- [app/Providers/Validation.php](app/Providers/Validation.php)
- [app/Traits/Translations.php](app/Traits/Translations.php)
- [app/View/Components/Documents/Form/ItemButton.php](app/View/Components/Documents/Form/ItemButton.php)
- [app/View/Components/SearchString.php](app/View/Components/SearchString.php)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [config/app.php](config/app.php)
- [config/ide-helper.php](config/ide-helper.php)
- [config/language.php](config/language.php)
- [modules/.gitkeep](modules/.gitkeep)
- [nginx.example.com.conf](nginx.example.com.conf)
- [overrides/Illuminate/View/Concerns/ManagesStacks.php](overrides/Illuminate/View/Concerns/ManagesStacks.php)
- [resources/assets/js/components/AkauntingCompanyEdit.vue](resources/assets/js/components/AkauntingCompanyEdit.vue)
- [resources/assets/js/components/AkauntingContactCard.vue](resources/assets/js/components/AkauntingContactCard.vue)
- [resources/assets/js/components/AkauntingDocumentButton.vue](resources/assets/js/components/AkauntingDocumentButton.vue)
- [resources/assets/js/components/AkauntingEditItemColumns.vue](resources/assets/js/components/AkauntingEditItemColumns.vue)
- [resources/assets/js/components/AkauntingItemButton.vue](resources/assets/js/components/AkauntingItemButton.vue)
- [resources/assets/js/components/AkauntingModal.vue](resources/assets/js/components/AkauntingModal.vue)
- [resources/assets/js/components/AkauntingModalAddNew.vue](resources/assets/js/components/AkauntingModalAddNew.vue)
- [resources/assets/js/components/AkauntingSearch.vue](resources/assets/js/components/AkauntingSearch.vue)
- [resources/assets/js/components/AkauntingSelect.vue](resources/assets/js/components/AkauntingSelect.vue)
- [resources/assets/js/components/AkauntingSelectRemote.vue](resources/assets/js/components/AkauntingSelectRemote.vue)
- [resources/assets/js/components/Modal.vue](resources/assets/js/components/Modal.vue)
- [resources/assets/js/plugins/functions.js](resources/assets/js/plugins/functions.js)
- [resources/lang/bn-BD/accounts.php](resources/lang/bn-BD/accounts.php)
- [resources/lang/ca-ES/accounts.php](resources/lang/ca-ES/accounts.php)
- [resources/lang/ca-ES/customers.php](resources/lang/ca-ES/customers.php)
- [resources/lang/ca-ES/general.php](resources/lang/ca-ES/general.php)
- [resources/lang/da-DK/accounts.php](resources/lang/da-DK/accounts.php)
- [resources/lang/en-GB/auth.php](resources/lang/en-GB/auth.php)
- [resources/lang/en-GB/passwords.php](resources/lang/en-GB/passwords.php)
- [resources/lang/en-GB/search_string.php](resources/lang/en-GB/search_string.php)
- [resources/lang/en-GB/validation.php](resources/lang/en-GB/validation.php)
- [resources/lang/es-CO/auth.php](resources/lang/es-CO/auth.php)
- [resources/lang/hi-IN/accounts.php](resources/lang/hi-IN/accounts.php)
- [resources/lang/id-ID/currencies.php](resources/lang/id-ID/currencies.php)
- [resources/lang/ne-NP/general.php](resources/lang/ne-NP/general.php)
- [resources/lang/pt-BR/auth.php](resources/lang/pt-BR/auth.php)
- [resources/lang/pt-BR/updates.php](resources/lang/pt-BR/updates.php)
- [resources/lang/sl-SI/accounts.php](resources/lang/sl-SI/accounts.php)
- [resources/lang/sl-SI/general.php](resources/lang/sl-SI/general.php)
- [resources/lang/sv-SE/accounts.php](resources/lang/sv-SE/accounts.php)
- [resources/lang/sv-SE/general.php](resources/lang/sv-SE/general.php)
- [resources/lang/tr-TR/accounts.php](resources/lang/tr-TR/accounts.php)
- [resources/lang/tr-TR/auth.php](resources/lang/tr-TR/auth.php)
- [resources/lang/tr-TR/header.php](resources/lang/tr-TR/header.php)
- [resources/lang/tr-TR/notifications.php](resources/lang/tr-TR/notifications.php)
- [resources/lang/tr-TR/updates.php](resources/lang/tr-TR/updates.php)
- [resources/views/components/documents/form/company.blade.php](resources/views/components/documents/form/company.blade.php)
- [resources/views/components/documents/form/item-button.blade.php](resources/views/components/documents/form/item-button.blade.php)
- [resources/views/components/form/group/country.blade.php](resources/views/components/form/group/country.blade.php)
- [resources/views/components/form/group/select.blade.php](resources/views/components/form/group/select.blade.php)
- [resources/views/components/layouts/auth/slider.blade.php](resources/views/components/layouts/auth/slider.blade.php)
- [resources/views/components/search-string.blade.php](resources/views/components/search-string.blade.php)
- [resources/views/components/table/actions-mobile.blade.php](resources/views/components/table/actions-mobile.blade.php)
- [routes/web.php](routes/web.php)
- [tests/Unit/Utilities/CalculationToQuantityTest.php](tests/Unit/Utilities/CalculationToQuantityTest.php)

</details>



## Purpose and Scope

This document details the runtime localization mechanics in Akaunting, focusing on locale detection, middleware-driven language switching, the `Translations` trait architecture, custom `Illuminate\Translation` framework overrides, formatting middleware for monetary values and dates, and dynamic Right-to-Left (RTL) layout switching in the user interface.

Sources: [`app/Http/Kernel.php:33-136`](), [`composer.json:100-111`](), [`app/Traits/Translations.php:1-1`](), [`config/language.php:1-1`]

---

## 1. Locale Detection and Switching Pipeline

Akaunting manages user locales dynamically per HTTP request via specialized middleware and session state. The `language` middleware is injected into major routing groups (`web`, `api`, `signed`) to intercept requests and configure the application locale before controllers execute.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["User Locale Request"]
    end
    subgraph "CodeEntitySpace"
        B["AppHttpKernel:middlewareGroups"] --> C["languageMiddleware"]
        C --> D["IlluminateSupportFacadesApp:setLocale"]
        D --> E["AkauntingLanguagePackage"]
    end
    A --> B
```
*Diagram 1: Request Localization Pipeline bridging language selection to framework execution.*

Sources: [`app/Http/Kernel.php:33-136`](), [`composer.json:33-33`]()

---

## 2. The `Translations` Trait and Translation Resolution

The `App\Traits\Translations` trait provides core helper functions across components, models, and views to resolve language strings dynamically, accounting for company-specific overrides, fallback locales, and pluralization rules.

When components like `App\View\Components\SearchString` resolve filters and column headers, they invoke translation search chains defined within the trait.

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        F["AppTraitsTranslations:findTranslation"] --> G["IlluminateSupportFacadesLang:trans"]
        G --> H["IlluminateTranslationTranslator"]
        H --> I["resources/lang Directory"]
    end
```
*Diagram 2: Translation Resolution Flow within Code Entity Space.*

Sources: [`app/View/Components/SearchString.php:6-12`](), [`app/Traits/Translations.php:1-1`]()

---

## 3. Overridden `Illuminate\Translation` and Localization Package Integration

Akaunting overrides core Laravel translation and view components to extend localization behavior. In `composer.json`, the application maps custom class paths under the `autoload` section to inject custom logic over framework defaults while excluding native framework files that conflict with multi-tenant localization.

| Component Overridden | Source Path Override | Target Excluded Vendor File |
| :--- | :--- | :--- |
| `Illuminate\Translation\` | `overrides/Illuminate/Translation/` | `vendor/laravel/framework/src/Illuminate/Translation/MessageSelector.php` |
| `Illuminate\View\Concerns\` | `overrides/Illuminate/View/Concerns/` | `vendor/laravel/framework/src/Illuminate/View/Concerns/ManagesStacks.php` |

Sources: [`composer.json:100-123`]()

---

## 4. Date, Number, and Money Formatting Middleware & Normalization

Data formatting across inputs, responses, and storage layers uses dedicated middleware and utility classes. Monetary values and timestamps are normalized according to company settings and user locale profiles.

- **Money Middleware (`money`):** Intercepts incoming and outgoing request payloads to parse currency symbols, decimal separators, and precision rules. Defined in `app/Http/Kernel.php` as an alias.
- **Date Format Middleware (`date.format`):** Standardizes date string representations (`issued_at`, `due_at`) to uniform database formats (`Y-m-d H:i:s`) regardless of UI presentation formats.

Sources: [`app/Http/Kernel.php:187-190`](), [`app/Http/Requests/Document/Document.php:129-151`]()

---

## 5. RTL (Right-to-Left) Layout Handling & UI Integration

Akaunting supports bidirectional layouts (LTR and RTL) natively within its Blade templates, Tailwind CSS configurations, and Vue.js components. 

UI components utilize CSS logical properties and directional utility classes (such as `ltr:mr-2 rtl:ml-2`, `ltr:float-left rtl:float-right`, and `ltr:right-2 rtl:left-2`) to dynamically flip margins, paddings, text alignments, and icon rotations.

- **Select Dropdowns (`AkauntingSelect.vue`):** Adapts dropdown arrow positions, option indentation padding, and badge placements using Tailwind RTL prefix classes.
- **Search Filters (`AkauntingSearch.vue`):** Dynamically adjusts tag closing button offsets and search input padding based on the active document writing direction.

Sources: [`resources/assets/js/components/AkauntingSelect.vue:83-92`](), [`resources/assets/js/components/AkauntingSearch.vue:11-39`]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.gitignore](.gitignore)
- [.htaccess](.htaccess)
- [app/Abstracts/Factory.php](app/Abstracts/Factory.php)
- [app/Abstracts/ImportMultipleSheets.php](app/Abstracts/ImportMultipleSheets.php)
- [app/Abstracts/Job.php](app/Abstracts/Job.php)
- [app/Abstracts/JobShouldQueue.php](app/Abstracts/JobShouldQueue.php)
- [app/Abstracts/Listeners/Update.php](app/Abstracts/Listeners/Update.php)
- [app/Console/Commands/FinishUpdate.php](app/Console/Commands/FinishUpdate.php)
- [app/Console/Commands/Update.php](app/Console/Commands/Update.php)
- [app/Http/Controllers/Install/Updates.php](app/Http/Controllers/Install/Updates.php)
- [app/Http/Controllers/Modules/Item.php](app/Http/Controllers/Modules/Item.php)
- [app/Http/Controllers/Modules/Tiles.php](app/Http/Controllers/Modules/Tiles.php)
- [app/Http/Controllers/Settings/Categories.php](app/Http/Controllers/Settings/Categories.php)
- [app/Http/Kernel.php](app/Http/Kernel.php)
- [app/Http/Middleware/AddWWWAuthenticateHeader.php](app/Http/Middleware/AddWWWAuthenticateHeader.php)
- [app/Http/Middleware/Authenticate.php](app/Http/Middleware/Authenticate.php)
- [app/Http/Middleware/AuthenticateOnceWithDynamicApi.php](app/Http/Middleware/AuthenticateOnceWithDynamicApi.php)
- [app/Http/Middleware/AuthenticateOnceWithOAuth.php](app/Http/Middleware/AuthenticateOnceWithOAuth.php)
- [app/Http/Middleware/IdentifyCompany.php](app/Http/Middleware/IdentifyCompany.php)
- [app/Interfaces/Listener/ShouldUpdateAllCompanies.php](app/Interfaces/Listener/ShouldUpdateAllCompanies.php)
- [app/Jobs/Install/DisableModule.php](app/Jobs/Install/DisableModule.php)
- [app/Jobs/Install/DownloadModule.php](app/Jobs/Install/DownloadModule.php)
- [app/Jobs/Install/EnableModule.php](app/Jobs/Install/EnableModule.php)
- [app/Jobs/Install/FinishUpdate.php](app/Jobs/Install/FinishUpdate.php)
- [app/Jobs/Install/InstallModule.php](app/Jobs/Install/InstallModule.php)
- [app/Jobs/Install/UninstallModule.php](app/Jobs/Install/UninstallModule.php)
- [app/Models/Banking/Transaction.php](app/Models/Banking/Transaction.php)
- [app/Models/Common/Contact.php](app/Models/Common/Contact.php)
- [app/Models/Document/Document.php](app/Models/Document/Document.php)
- [app/Models/Setting/Category.php](app/Models/Setting/Category.php)
- [app/Providers/Macro.php](app/Providers/Macro.php)
- [app/Providers/Queue.php](app/Providers/Queue.php)
- [app/Providers/Route.php](app/Providers/Route.php)
- [app/Traits/Categories.php](app/Traits/Categories.php)
- [app/Traits/Companies.php](app/Traits/Companies.php)
- [app/Traits/Modules.php](app/Traits/Modules.php)
- [app/Traits/Settings.php](app/Traits/Settings.php)
- [app/Traits/SiteApi.php](app/Traits/SiteApi.php)
- [app/Traits/Sources.php](app/Traits/Sources.php)
- [app/Traits/Transactions.php](app/Traits/Transactions.php)
- [app/Utilities/Info.php](app/Utilities/Info.php)
- [app/Utilities/Modules.php](app/Utilities/Modules.php)
- [app/Utilities/QueueCollection.php](app/Utilities/QueueCollection.php)
- [app/Utilities/Versions.php](app/Utilities/Versions.php)
- [app/Utilities/helpers.php](app/Utilities/helpers.php)
- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [config/app.php](config/app.php)
- [config/debugbar.php](config/debugbar.php)
- [config/ide-helper.php](config/ide-helper.php)
- [config/search-string.php](config/search-string.php)
- [config/setting.php](config/setting.php)
- [config/type.php](config/type.php)
- [modules/.gitkeep](modules/.gitkeep)
- [nginx.example.com.conf](nginx.example.com.conf)
- [overrides/Illuminate/View/Concerns/ManagesStacks.php](overrides/Illuminate/View/Concerns/ManagesStacks.php)
- [resources/lang/en-GB/general.php](resources/lang/en-GB/general.php)
- [resources/lang/en-GB/reports.php](resources/lang/en-GB/reports.php)
- [resources/lang/en-US/general.php](resources/lang/en-US/general.php)
- [resources/lang/en-US/reports.php](resources/lang/en-US/reports.php)
- [resources/views/banking/recurring_transactions/show.blade.php](resources/views/banking/recurring_transactions/show.blade.php)
- [resources/views/components/documents/show/more-buttons.blade.php](resources/views/components/documents/show/more-buttons.blade.php)
- [resources/views/components/transactions/show/buttons.blade.php](resources/views/components/transactions/show/buttons.blade.php)
- [resources/views/components/transactions/show/more-buttons.blade.php](resources/views/components/transactions/show/more-buttons.blade.php)
- [resources/views/install/updates/index.blade.php](resources/views/install/updates/index.blade.php)
- [resources/views/purchases/recurring_bills/show.blade.php](resources/views/purchases/recurring_bills/show.blade.php)
- [resources/views/sales/recurring_invoices/show.blade.php](resources/views/sales/recurring_invoices/show.blade.php)
- [resources/views/settings/categories/index.blade.php](resources/views/settings/categories/index.blade.php)
- [resources/views/settings/categories/sub_category.blade.php](resources/views/settings/categories/sub_category.blade.php)
- [routes/web.php](routes/web.php)

</details>



## Purpose and Scope
This page defines core domain concepts, architectural patterns, technical jargon, abbreviations, and codebase-specific terms used throughout the Akaunting platform. Each entry provides a technical definition, explains its role within the Laravel 10 architecture, and maps the concept to concrete classes, traits, and functions in the codebase.

---

## Core Domain and Technical Terms

### Alias
A unique string identifier used to designate modules (apps) and specific configuration keys across the marketplace and local file system. 
- **Implementation:** Modules are stored under `modules/{Alias}` and registered via `[app/Traits/Modules.php:54-59]()`. The `Versions` utility utilizes the alias to query `[app/Utilities/Versions.php:72-81]()` for updates and subscription data from the central API.

### BulkAction
A mechanism for performing batch operations (e.g., delete, enable, disable) on multiple Eloquent model records simultaneously from list tables in the UI.
- **Implementation:** Processes submitted resource IDs through dedicated bulk controllers or job pipelines.

### Contact
A unified domain model representing customers, vendors, and employees (`App\Models\Common\Contact`).
- **Implementation:** Differentiated by type (`customer`, `vendor`, `employee`). Contacts are linked directly to documents (`[app/Models/Document/Document.php:123-126]()`) and transactions (`[app/Models/Banking/Transaction.php:126-129]()`).

### Document
The base financial record representing sales (invoices) and purchases (bills) (`App\Models\Document\Document`).
- **Implementation:** Defined by `type` constants (`invoice`, `bill`, `invoice-recurring`, `bill-recurring`) in `[app/Models/Document/Document.php:26-29]`. It manages line items, calculations, history, and status tracking globally scoped to the active company `[app/Models/Document/Document.php:108-111]()`.

### DocumentTotal
An auxiliary record (`App\Models\Document\DocumentTotal`) storing calculated line sub-totals, discounts, taxes, and grand totals associated with a `Document`.
- **Implementation:** Retrieved and sorted via relationships defined in `[app/Models/Document/Document.php:171-184]()`.

### Overrider
A directory-level override mechanism where core vendor packages (such as `laravel-module`, `excel`, `translation`, and `livewire`) are patched locally inside the `overrides/` folder.
- **Implementation:** Configured in `[composer.json:100-111]()` via custom PSR-4 namespaces and class exclusions.

### Portal
The client-facing interface group allowing customers to view shared invoices, check payment history, and execute payments via gateway integrations.
- **Implementation:** Governed by the `portal` middleware stack in `[app/Http/Kernel.php:102-111]()`, enforcing client permissions and the portal menu presenter.

### Plan Limits
An enforcement layer that restricts feature access, transaction counts, or module installations based on the company's active subscription tier.
- **Implementation:** Intercepted by the `plan.limits` middleware alias mapped to `[app/Http/Middleware/RedirectIfHitPlanLimits.php]()` in `[app/Http/Kernel.php:183]()`.

### Protected Module
An essential core module or app that cannot be uninstalled or disabled by tenant administrators.
- **Implementation:** Defined within configuration arrays (e.g., `config/module.php`), bypassing standard subscription disabling logic in `[app/Utilities/Versions.php:200-210]()`.

### Reconciliation
The financial process of matching internal bank transactions against real-world bank statements for an account over a specific timeframe (`App\Models\Banking\Reconciliation`).
- **Implementation:** Filterable and queryable using `[config/search-string.php:145-156]()`.

### Recurring / Recurable
A polymorphic design pattern enabling any model (such as an invoice, bill, or transaction) to repeat automatically on a defined schedule (daily, weekly, monthly, yearly).
- **Implementation:** Handled via the `Recurring` trait (`[app/Models/Document/Document.php:166-169]()`, `[app/Models/Banking/Transaction.php:151-154]()`) linking to the `Recurring` polymorphic model (`recurable`).

### Search String
A query language parser that translates natural-language search filters into Eloquent query builder constraints.
- **Implementation:** Powered by `lorisleiva/laravel-search-string`, configured globally and per-model in `[config/search-string.php:31-42]()`.

### Signed Routes
Secure, cryptographically signed HTTP routes used for generating temporary external links (e.g., customer invoice payment view links).
- **Implementation:** Protected by the `signed` middleware group in `[app/Http/Kernel.php:123-136]()` utilizing `[app/Http/Middleware/ValidateSignature.php]()`.

### Site API
An internal communication layer connecting the Akaunting instance to `api.akaunting.com` for module management, authentication checking, and version telemetry.
- **Implementation:** Implemented via the `SiteApi` trait (`[app/Traits/Modules.php:8]`, `[app/Traits/SiteApi.php]()`).

### Split Transaction
A transaction that is divided into multiple sub-allocations across distinct categories or accounts.
- **Implementation:** Defined by transaction types such as `income-split` and `expense-split` (`[app/Models/Banking/Transaction.php:24-28]()`) and managed through `splits()` relationships (`[app/Models/Banking/Transaction.php:169-172]()`).

### Tenants Trait
A multi-tenant scope implementation that automatically filters Eloquent queries by the currently active company identifier.
- **Implementation:** Applied to company-aware models to enforce data isolation across database tables.

### Transaction Types
Classifications governing cash flow movements (`income`, `expense`, and their variants).
- **Implementation:** Eight standard transaction types defined as constants in `[app/Models/Banking/Transaction.php:22-30]()`.

### Update Listener
Event handlers and job pipelines that execute database migrations and cleanup scripts when upgrading core Akaunting or installed modules.
- **Implementation:** Coordinated through jobs such as `[app/Jobs/Install/FinishUpdate.php]()` and artisan commands like `[app/Console/Commands/FinishUpdate.php]()`.

### Widget
Reusable dashboard UI components that render charts, metric summaries, or tabular data.
- **Implementation:** Displayed dynamically via helper functions like `[app/Utilities/helpers.php:58-72]()`.

### Withholding / Compound Tax
Advanced tax structures where multiple tax rates apply to a single document item or transaction.
- **Implementation:** Managed via `DocumentItemTax` and `TransactionTax` relational models linked to `App\Models\Setting\Tax`.

### Wizard
Step-by-step onboarding or installation flows guiding users through initial setup.
- **Implementation:** Managed by the `wizard` middleware stack (`[app/Http/Kernel.php:92-100]()`) and dedicated installation controllers.

---

## Architectural Mapping Diagrams

The following diagrams bridge natural language domain concepts to their exact code implementations in the codebase.

### Domain Concept to Code Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Invoice["Invoice / Bill"]
        NL_Transaction["Income / Expense Transaction"]
        NL_Contact["Customer / Vendor"]
        NL_Recurring["Recurring Schedule"]
    end

    subgraph "Code Entity Space"
        CE_Document["App\Models\Document\Document\n[app/Models/Document/Document.php:22]"]
        CE_Transaction["App\Models\Banking\Transaction\n[app/Models/Banking/Transaction.php:18]"]
        CE_Contact["App\Models\Common\Contact\n[app/Models/Common/Contact.php]"]
        CE_Recurring["App\Traits\Recurring\n[app/Models/Document/Document.php:166]"]
    end

    NL_Invoice --> CE_Document
    NL_Transaction --> CE_Transaction
    NL_Contact --> CE_Contact
    NL_Recurring --> CE_Recurring

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:2px;
```
*Sources: [app/Models/Document/Document.php:22-184](), [app/Models/Banking/Transaction.php:18-30](), [app/Models/Common/Contact.php]()*

### Platform Infrastructure Mapping

```mermaid
graph TD
    subgraph "Domain Term"
        DT_Module["Module Alias & Marketplace"]
        DT_Security["Signed Routes & WAF"]
        DT_Tenant["Multi-tenancy Scope"]
    end

    subgraph "Implementation Classes"
        IC_Modules["App\Traits\Modules\n[app/Traits/Modules.php:14]"]
        IC_Versions["App\Utilities\Versions\n[app/Utilities/Versions.php:15]"]
        IC_Kernel["App\Http\Kernel Middleware Groups\n[app/Http/Kernel.php:32]"]
        IC_Company["App\Http\Middleware\IdentifyCompany\n[app/Http/Middleware/IdentifyCompany.php]"]
    end

    DT_Module --> IC_Modules
    DT_Module --> IC_Versions
    DT_Security --> IC_Kernel
    DT_Tenant --> IC_Company

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:2px;
```
*Sources: [app/Traits/Modules.php:14-33](), [app/Utilities/Versions.php:15-81](), [app/Http/Kernel.php:32-136](), [app/Http/Middleware/IdentifyCompany.php]()*