<!-- source: DeepWiki mcp.deepwiki.com · repo firefly-iii/firefly-iii · page 1 Introduction to Firefly III · fetched 2026-11-12 -->

# Introduction to Firefly III

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.env.testing](.env.testing)
- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/fr.yml](.github/ISSUE_TEMPLATE/fr.yml)
- [.github/contributing.md](.github/contributing.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/security.md](.github/security.md)
- [.github/support.md](.github/support.md)
- [.gitignore](.gitignore)
- [agents.md](agents.md)
- [app/Http/Controllers/Auth/TwoFactorController.php](app/Http/Controllers/Auth/TwoFactorController.php)
- [app/Http/Controllers/Json/IntroController.php](app/Http/Controllers/Json/IntroController.php)
- [app/Http/Controllers/Profile/MfaController.php](app/Http/Controllers/Profile/MfaController.php)
- [app/Http/Controllers/System/InstallController.php](app/Http/Controllers/System/InstallController.php)
- [app/Http/Middleware/Installer.php](app/Http/Middleware/Installer.php)
- [app/Providers/FireflyServiceProvider.php](app/Providers/FireflyServiceProvider.php)
- [app/Support/System/IsOldVersion.php](app/Support/System/IsOldVersion.php)
- [bootstrap/app.php](bootstrap/app.php)
- [composer.json](composer.json)
- [config/app.php](config/app.php)
- [config/auth.php](config/auth.php)
- [config/breadcrumbs.php](config/breadcrumbs.php)
- [config/broadcasting.php](config/broadcasting.php)
- [config/cache.php](config/cache.php)
- [config/database.php](config/database.php)
- [config/filesystems.php](config/filesystems.php)
- [config/google2fa.php](config/google2fa.php)
- [config/intro.php](config/intro.php)
- [config/logging.php](config/logging.php)
- [config/mail.php](config/mail.php)
- [config/queue.php](config/queue.php)
- [config/services.php](config/services.php)
- [config/session.php](config/session.php)
- [config/view.php](config/view.php)
- [phpunit.xml](phpunit.xml)
- [readme.md](readme.md)

</details>



Firefly III is an open-source, self-hosted personal finance manager designed to help users track their finances, create budgets, and gain insights into their spending habits [readme.md:8](). This document provides a technical overview of Firefly III's architecture, core features, and fundamental concepts.

---

## 1.1 Application Bootstrap and Service Providers

For details on bootstrap configuration, middleware groups, and service bindings, see [Application Bootstrap and Service Providers](#1.1).

---

## 1.2 Routing and Localization

For details on routing tiers, route model binding, and localization configurations, see [Routing and Localization](#1.2).

---

## What is Firefly III?

Firefly III implements a double-entry bookkeeping system to track financial transactions accurately across multiple account types [readme.md:27](). It gives users **insight** into and **control** over their financial records without requiring cloud uploads or third-party aggregators [readme.md:29]().

```mermaid
graph TD
    subgraph "Presentation Layer"
        Web["Web Controller (FireflyIII\Http\Controllers)"]
        API["API Controller (FireflyIII\Api\V1\Controllers)"]
    end
    
    subgraph "Service & Domain Layer"
        ServiceProvider["FireflyServiceProvider"]
        Repositories["Repository Layer (FireflyIII\Repositories)"]
    end
    
    subgraph "Persistence Layer"
        Models["Eloquent Models (FireflyIII\Models)"]
        DB[("Database Connection (config/database.php)")]
    end
    
    Web --> Repositories
    API --> Repositories
    ServiceProvider --> Repositories
    Repositories --> Models
    Models --> DB
```
Sources: [app/Providers/FireflyServiceProvider.php:89-160](), [config/database.php:75-124]()

---

## Core Technical Features

- **Double-Entry Bookkeeping**: Every transaction ties together a source and destination account.
- **REST JSON API**: Comprehensive v1 API backed by Laravel Passport [composer.json:91]().
- **Rule Engine**: Automated transaction filtering and modification using `SearchRuleEngine` [app/Providers/FireflyServiceProvider.php:73-76]().
- **Multi-Currency Support**: Primary currency conversions and exchange rate synchronization [app/Providers/FireflyServiceProvider.php:111]().
- **Security & Multi-Factor Authentication**: Integrated Google2FA (`jc5/google2fa-laravel`) and session encryption [composer.json:87](), [bootstrap/app.php:97]().

Sources: [composer.json:67-111](), [app/Providers/FireflyServiceProvider.php:26-83]()

---

## Architecture and Tech Stack

Firefly III is built on Laravel 13, leveraging modern PHP features, arbitrary-precision math via `bcmath`, and a hybrid frontend stack [composer.json:67-90]().

| Component | Technology / Package | Code Reference |
| :--- | :--- | :--- |
| **Framework** | Laravel 13 | [composer.json:90]() |
| **Math Engine** | `bcmath` (default scale: 12) | [composer.json:69](), [bootstrap/app.php:65]() |
| **Authentication** | Laravel Passport / Session | [composer.json:91](), [config/auth.php:63-77]() |
| **Asset Pipeline** | Vite / Blade Layouts / Vue / Alpine | [.gitignore:14-36]() |
| **Search Parser** | `gdbots/query-parser` | [composer.json:85]() |

Sources: [composer.json:67-110](), [bootstrap/app.php:65-68](), [config/auth.php:63-77]()

---

## Child Sections Overview

- **[Application Bootstrap and Service Providers](#1.1)**: Covers `bootstrap/app.php`, middleware registration, `FireflyServiceProvider`, and repository interface bindings.
- **[Routing and Localization](#1.2)**: Covers `routes/web.php`, `routes/api.php`, authentication tiers, and translation files.

Sources: [bootstrap/app.php:68-141](), [app/Providers/FireflyServiceProvider.php:89-160]()

---

