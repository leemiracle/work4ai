<!-- source: DeepWiki mcp.deepwiki.com · repo firefly-iii/firefly-iii · page 6 Configuration and Installation · fetched 2026-11-12 -->

# Configuration and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.env.testing](.env.testing)
- [.gitignore](.gitignore)
- [app/Http/Controllers/System/InstallController.php](app/Http/Controllers/System/InstallController.php)
- [app/Http/Middleware/Installer.php](app/Http/Middleware/Installer.php)
- [app/Providers/FireflyServiceProvider.php](app/Providers/FireflyServiceProvider.php)
- [app/Support/System/IsOldVersion.php](app/Support/System/IsOldVersion.php)
- [bootstrap/app.php](bootstrap/app.php)
- [composer.json](composer.json)
- [config/app.php](config/app.php)
- [config/auth.php](config/auth.php)
- [config/broadcasting.php](config/broadcasting.php)
- [config/cache.php](config/cache.php)
- [config/database.php](config/database.php)
- [config/filesystems.php](config/filesystems.php)
- [config/logging.php](config/logging.php)
- [config/mail.php](config/mail.php)
- [config/queue.php](config/queue.php)
- [config/services.php](config/services.php)
- [config/session.php](config/session.php)
- [config/view.php](config/view.php)
- [phpunit.xml](phpunit.xml)

</details>



This document provides a technical overview of setting up and configuring Firefly III. It details system requirements, environment-driven configuration, database setups, authentication methods, and the internal installation pipeline managed by the application. 

This is a parent wiki page. For comprehensive details on specific configuration domains, consult the child pages:
- [Environment Configuration](#6.1)
- [Authentication Options](#6.2)
- [Database Schema and Migrations](#6.3)
- [Installer and Upgrade Flow](#6.4)

## High-Level Installation Workflow

Firefly III is a Laravel-based application. The installation process bridges the gap between the environment configuration and the persistent data state.

Title: "High-Level Installation Workflow"
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        A["Set Environment Variables"]
        B["Initialize Database"]
        C["Generate Security Keys"]
    end

    subgraph "Code Entity Space"
        D[".env / .env.example"]
        E["InstallController::runCommand"]
        F["Artisan::call('migrate')"]
        G["Passport::keyPath"]
    end

    A -.-> D
    B -.-> E
    E --> F
    C -.-> G
    
    style D font-family:monospace
    style E font-family:monospace
    style F font-family:monospace
    style G font-family:monospace
```
Sources: [app/Http/Controllers/System/InstallController.php:58-67](), [composer.json:164-188]()

## System Requirements

The application defines its strict runtime requirements inside `composer.json` and `bootstrap/app.php`.

| Component | Requirement | Code Reference |
| :--- | :--- | :--- |
| **PHP Version** | `>= 8.5` | [composer.json:68-68]() |
| **BCMath Extension** | Required for precision financial math (`bcscale(12)`) | [composer.json:69-69](), [bootstrap/app.php:65-65]() |
| **Intl Extension** | Required for localization and formatting | [composer.json:73-73]() |
| **PDO Extension** | Required for database connectivity | [composer.json:77-77]() |
| **Database** | MySQL, PostgreSQL, or SQLite | [config/database.php:76-113]() |

Sources: [composer.json:67-83](), [bootstrap/app.php:64-65](), [config/database.php:75-114]()

## Summary of Configuration Child Topics

### 6.1 Environment Configuration
Firefly III relies heavily on environment variables defined in `.env` (seeded from `.env.example`). This includes database drivers and credentials for MySQL, PostgreSQL, or SQLite, mail server configurations, logging levels, caching/session drivers (File, Redis, Memcached), and feature flags in `config/firefly.php`.
For details, see [Environment Configuration](#6.1).

### 6.2 Authentication Options
The application supports multiple authentication guards and flows: standard internal session-based web authentication, password resets, Multi-Factor Authentication (MFA via Google2FA), admin/user management, and external `REMOTE_USER` headers processed via `AUTHENTICATION_GUARD` for reverse proxy setups. API access is managed through Laravel Passport.
For details, see [Authentication Options](#6.2).

### 6.3 Database Schema and Migrations
The database layer evolves through Laravel migrations. Notable migrations cover user groups, multi-piggy relationships, native amount handling, and period statistics. Seeders populate essential reference data including default currencies, transaction types, and user roles.
For details, see [Database Schema and Migrations](#6.3).

### 6.4 Installer and Upgrade Flow
The setup and automated upgrade lifecycle is controlled by `InstallController` and the `Installer` middleware. It checks for missing tables or outdated schema versions via `IsOldVersion`, executes migration and key-generation commands sequentially, and tracks the application version and build time.
For details, see [Installer and Upgrade Flow](#6.4).

## The Installation Pipeline and Middleware Lifecycle

Once installed, incoming HTTP requests traverse the middleware pipeline defined in `bootstrap/app.php`. The `Installer` middleware evaluates whether the database requires installation or upgrading before permitting normal application access.

Title: "Request Lifecycle and Installer Middleware"
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        N1["Incoming HTTP Request"]
        N2["Check If Installed or Outdated"]
        N3["Execute Request Pipeline"]
    end

    subgraph "Code Entity Space"
        C1["bootstrap/app.php"]
        C2["FireflyIII\\Http\\Middleware\\Installer"]
        C3["FireflyIII\\Http\\Controllers\\System\\InstallController"]
        C4["FireflyIII\\Http\\Middleware\\Authenticate"]
    end

    N1 --> C1
    C1 --> C2
    C2 -- "Has No Tables / Old Version" --> C3
    C2 -- "Up to Date" --> C4
    C4 --> N3
```
Sources: [bootstrap/app.php:75-140](), [app/Http/Middleware/Installer.php:50-80]()

Key middleware components in the request stack include:
* `SecureHeaders`: Enforces Content Security Policy and security HTTP headers [bootstrap/app.php:87-87]().
* `Installer`: Intercepts uninitialized instances and redirects to `/install` [app/Http/Middleware/Installer.php:66-73]().
* `StartFireflyIIISession`: Custom session initialization handling advanced return-URL features [bootstrap/app.php:99-99]().
* `Binder`: Handles custom route-model binding [bootstrap/app.php:102-102]().
* `Range`: Sets the global date range context for financial queries based on user session or preferences [bootstrap/app.php:134-134]().

Sources: [bootstrap/app.php:75-140](), [app/Http/Middleware/Installer.php:37-80]()

---

