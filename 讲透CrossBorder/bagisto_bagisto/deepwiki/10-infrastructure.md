<!-- source: DeepWiki mcp.deepwiki.com · repo bagisto/bagisto · page 10 Infrastructure · fetched 2026-11-17 -->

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

