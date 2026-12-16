<!-- source: DeepWiki mcp.deepwiki.com · repo akaunting/akaunting · page 1 Overview · fetched 2026-11-12 -->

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

