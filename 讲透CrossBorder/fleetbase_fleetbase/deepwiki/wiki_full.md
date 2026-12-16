# Page: Introduction to Fleetbase

# Introduction to Fleetbase

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE.md](LICENSE.md)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [api/composer.json](api/composer.json)
- [api/composer.lock](api/composer.lock)
- [console/package.json](console/package.json)
- [console/pnpm-lock.yaml](console/pnpm-lock.yaml)
- [docker-compose.override.yml.example](docker-compose.override.yml.example)
- [scripts/docker-install.sh](scripts/docker-install.sh)

</details>



## Purpose and Scope

This document provides a technical introduction to Fleetbase, a modular logistics and supply chain operating system. It covers the system's architecture, core components, technology stack, and extension model. For detailed installation instructions, see [Local Installation](#3.3). For information on specific system components, refer to [Backend Architecture](#2.1), [Frontend Architecture](#2.2), and [Extension and Package System](#2.3).

**Sources:** [README.md:28-30](), [api/composer.json:1-4](), [console/package.json:1-5]()

## What is Fleetbase?

Fleetbase is a self-hosted, open-source logistics and supply chain operating system (LSOS) designed to manage fleet operations, orders, deliveries, and supply chain processes [README.md:28-30](). It provides a modular platform where functionality can be extended through installable extensions, making it adaptable to various logistics and supply chain use cases [README.md:79-83]().

The system is licensed under AGPL-3.0 [LICENSE.md:1-5]() and consists of two primary codebases:
- **API**: Laravel-based backend located in `api/` implementing `fleetbase/fleetbase` [api/composer.json:1-4]() and utilizing various modular API packages.
- **Console**: Ember.js-based frontend located in `console/` implementing `@fleetbase/console` with pluggable engines [console/package.json:1-5]().

**Sources:** [README.md:28-30](), [api/composer.json:1-10](), [console/package.json:1-8](), [LICENSE.md:1-5]()

## System Architecture Overview

```mermaid
graph TB
    subgraph "Client_Layer"
        Browser["Web Browser"]
        Mobile["Mobile Apps<br/>Storefront & Navigator"]
        CLI["@fleetbase/cli"]
    end
    
    subgraph "Frontend_Console"
        Console["@fleetbase/console<br/>Port 4200"]
        EmberCore["@fleetbase/ember-core"]
        EmberUI["@fleetbase/ember-ui"]
        
        subgraph "Engine_Modules"
            FleetOpsEngine["@fleetbase/fleetops-engine"]
            StorefrontEngine["@fleetbase/storefront-engine"]
            IAMEngine["@fleetbase/iam-engine"]
            DevEngine["@fleetbase/dev-engine"]
            RegistryEngine["@fleetbase/registry-bridge-engine"]
        end
    end
    
    subgraph "HTTP_Layer"
        Nginx["Nginx Reverse Proxy<br/>Port 80"]
        FrankenPHP["Caddy + FrankenPHP<br/>Port 8000"]
    end
    
    subgraph "Backend_API"
        Laravel["Laravel 10 + Octane"]
        CoreAPI["fleetbase/core-api"]
        FleetOpsAPI["fleetbase/fleetops-api"]
        StorefrontAPI["fleetbase/storefront-api"]
        RegistryAPI["fleetbase/registry-bridge"]
    end
    
    subgraph "Background_Services"
        QueueWorkers["php artisan queue:work"]
    end
    
    subgraph "Real_Time"
        SocketCluster["SocketCluster<br/>Port 38000"]
    end
    
    subgraph "Data_Layer"
        MySQL["MySQL 8.0"]
        Redis["Redis<br/>Cache & Queue"]
        S3["S3 Storage"]
    end
    
    Browser --> Console
    Mobile --> Nginx
    CLI --> Nginx
    
    Console --> EmberCore
    Console --> EmberUI
    EmberCore --> FleetOpsEngine
    EmberCore --> StorefrontEngine
    EmberCore --> IAMEngine
    EmberCore --> DevEngine
    EmberCore --> RegistryEngine
    
    Console --> Nginx
    Console --> SocketCluster
    
    Nginx --> FrankenPHP
    FrankenPHP --> Laravel
    
    Laravel --> CoreAPI
    Laravel --> FleetOpsAPI
    Laravel --> StorefrontAPI
    Laravel --> RegistryAPI
    
    Laravel --> MySQL
    Laravel --> Redis
    Laravel --> S3
    Laravel --> SocketCluster
    
    QueueWorkers --> Redis
    QueueWorkers --> MySQL
```

**Fleetbase Three-Tier Architecture**

The architecture follows a three-tier pattern with clear separation between presentation (Ember.js), application (Laravel), and data layers. The system uses a modular approach where both frontend and backend can be extended through engines and API modules respectively [console/package.json:29-33](), [api/composer.json:20-27]().

**Sources:** [api/composer.json:20-43](), [console/package.json:34-66](), [README.md:79-96]()

## Core Components

### Monorepo Structure

The Fleetbase repository is organized as a monorepo containing:

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `api/` | Laravel backend application | `composer.json`, `composer.lock` |
| `console/` | Ember.js frontend application | `package.json`, `pnpm-lock.yaml` |
| `scripts/` | Utility scripts | `docker-install.sh` |

For detailed information about the monorepo organization, see [Monorepo Structure](#1.1).

**Sources:** [api/composer.json:1-4](), [console/package.json:1-5](), [scripts/docker-install.sh:1-10]()

### Backend: Laravel API

The backend is built on Laravel 10 with high-performance serving via Octane:

- **Framework**: `laravel/framework` ^10.0 with `laravel/octane` ^2.3 [api/composer.json:29-30]().
- **Modular API Packages**:
  - `fleetbase/core-api`: Base functionality for the LSOS [api/composer.json:23]().
  - `fleetbase/fleetops-api`: Fleet management and operations [api/composer.json:24]().
  - `fleetbase/storefront-api`: E-commerce and storefront functionality [api/composer.json:26]().
  - `fleetbase/registry-bridge`: Extension registry integration [api/composer.json:25]().

**Sources:** [api/composer.json:20-43]()

### Frontend: Ember.js Console

The frontend console (`@fleetbase/console`) is an Ember application (Octane edition) with an engine-based architecture [console/package.json:1-5, 149-151]():

- **Core Libraries**:
  - `@fleetbase/ember-core`: Base services and utilities [console/package.json:37]().
  - `@fleetbase/ember-ui`: Shared UI components [console/package.json:38]().
  - `@fleetbase/fleetops-data`: Data models for fleet operations [console/package.json:39]().

- **Engine Modules** (lazy-loaded):
  - `@fleetbase/fleetops-engine`: Fleet management UI [console/package.json:40]().
  - `@fleetbase/storefront-engine`: Storefront management UI [console/package.json:45]().
  - `@fleetbase/iam-engine`: Identity and access management UI [console/package.json:41]().
  - `@fleetbase/dev-engine`: Developer tools UI [console/package.json:36]().

**Sources:** [console/package.json:34-66](), [console/pnpm-lock.yaml:14-48]()

## Technology Stack

### Backend Stack

| Component | Technology | Configuration |
|-----------|-----------|---------------|
| **Language** | PHP >= 8.0 | [api/composer.json:21]() |
| **Framework** | Laravel 10 | [api/composer.json:29]() |
| **Application Server** | Laravel Octane | [api/composer.json:30]() |
| **Database** | MySQL | [scripts/docker-install.sh:145]() |
| **Cache/Queue** | Redis | [api/composer.json:36]() |
| **File Storage** | AWS S3 | [api/composer.json:32]() |

**Sources:** [api/composer.json:20-43](), [scripts/docker-install.sh:126-158]()

### Frontend Stack

| Component | Technology | Configuration |
|-----------|-----------|---------------|
| **Framework** | Ember.js (Octane) | [console/package.json:149-151]() |
| **Build Tool** | Ember CLI ~5.4.2 | [console/package.json:92]() |
| **Package Manager** | pnpm 9.5.0 | [console/package.json:174]() |
| **UI Styling** | TailwindCSS | [console/package.json:142]() |
| **Real-time** | SocketCluster | [docker-compose.override.yml.example:22]() |

**Sources:** [console/package.json:67-145](), [docker-compose.override.yml.example:19-25]()

## Extension Model

```mermaid
graph TB
    subgraph "Registry_System"
        RegistryURL["registry.fleetbase.io"]
    end
    
    subgraph "Backend_Extensions"
        CoreAPI["fleetbase/core-api"]
        FleetOps["fleetbase/fleetops-api"]
        Storefront["fleetbase/storefront-api"]
    end
    
    subgraph "Frontend_Extensions"
        FleetOpsEng["@fleetbase/fleetops-engine"]
        StorefrontEng["@fleetbase/storefront-engine"]
        ExtensionsGenerator["fleetbase-extensions-generator"]
    end
    
    RegistryURL -->|"Composer Repository"| FleetOps
    RegistryURL -->|"Composer Repository"| Storefront
    
    CoreAPI -->|"Extended by"| FleetOps
    CoreAPI -->|"Extended by"| Storefront
    
    ExtensionsGenerator -->|"Generates"| FleetOpsEng
    ExtensionsGenerator -->|"Generates"| StorefrontEng
```

**Extension Architecture**

Fleetbase implements a modular system where extensions consist of backend API packages and frontend engines. Backend extensions are managed via Composer, pointing to the Fleetbase registry [api/composer.json:52-57](). Frontend extensions are integrated as Ember Engines and managed during the build process via the `fleetbase-extensions-generator` [console/package.json:29-33]().

**Sources:** [api/composer.json:52-57](), [console/package.json:29-33, 62]()

## Configuration and Environment

### Installation Script

The `docker-install.sh` script provides an interactive wizard to configure the environment, including:
- Host/IP binding [scripts/docker-install.sh:87-88]().
- Environment selection (development/production) [scripts/docker-install.sh:91-98]().
- Database setup (Internal Docker MySQL or External) [scripts/docker-install.sh:128-135]().
- Mail driver configuration (SMTP, Mailgun, Postmark, etc.) [scripts/docker-install.sh:178-181]().

**Sources:** [scripts/docker-install.sh:78-181]()

### Environment Variables

Configuration is primarily handled via environment variables, often defined in a `docker-compose.override.yml` file [docker-compose.override.yml.example:1-25]().

| Variable | Purpose |
|----------|---------|
| `CONSOLE_HOST` | URL for the frontend console [docker-compose.override.yml.example:8]() |
| `MAIL_MAILER` | Selected mail driver [docker-compose.override.yml.example:10]() |
| `SOCKETCLUSTER_OPTIONS` | Origin and security settings for WebSockets [docker-compose.override.yml.example:22]() |

**Sources:** [docker-compose.override.yml.example:1-25]()

---

# Page: Monorepo Structure

# Monorepo Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [api/composer.json](api/composer.json)
- [api/composer.lock](api/composer.lock)
- [console/package.json](console/package.json)
- [console/pnpm-lock.yaml](console/pnpm-lock.yaml)
- [database.mmd](database.mmd)
- [erd-dark.svg](erd-dark.svg)
- [erd.svg](erd.svg)

</details>



## Purpose and Scope

This document explains the organization of the Fleetbase monorepo, including the directory structure, package dependencies, and how frontend and backend components are organized within the repository. It covers the physical layout of code, package management strategies, and the separation between application code and extension modules.

For information about the extension loading mechanism and runtime architecture, see [Extension and Package System](#2.3). For Docker deployment configurations, see [Docker Configuration](#3.1). For CI/CD workflows that build and publish these components, see [CI/CD Pipelines](#7.1).

---

## Repository Structure Overview

The Fleetbase repository follows a monorepo pattern with three primary top-level directories: `console` (frontend), `api` (backend), and `packages` (submodules/extensions). The structure enables simultaneous development of both frontend and backend while maintaining clear separation of concerns.

```mermaid
graph TB
    Root["fleetbase/ (Repository Root)"]
    
    Console["console/ (Ember.js Frontend)"]
    API["api/ (Laravel Backend)"]
    Packages["packages/ (Submodules & Extensions)"]
    GithubWF[".github/workflows/ (CI/CD Pipelines)"]
    
    ConsolePackageJSON["console/package.json (@fleetbase/console)"]
    ConsoleLib["console/lib/fleetbase-extensions-generator"]
    
    APIComposerJSON["api/composer.json (fleetbase/fleetbase)"]
    APIVendor["api/vendor/ (Composer Packages)"]
    
    Submodules["fleetops, storefront, core-api, etc."]
    
    Root --> Console
    Root --> API
    Root --> Packages
    Root --> GithubWF
    
    Console --> ConsolePackageJSON
    Console --> ConsoleLib
    
    API --> APIComposerJSON
    API --> APIVendor
    
    Packages --> Submodules
```

**Directory Structure:**

| Directory | Purpose | Technology | Package Name |
|-----------|---------|------------|--------------|
| `console/` | Frontend application | Ember.js 5.4 | `@fleetbase/console` |
| `api/` | Backend application | Laravel 10 + Octane | `fleetbase/fleetbase` |
| `packages/` | Modular extensions and core libraries | Various (PHP/JS) | Multiple |
| `.github/workflows/` | CI/CD automation | GitHub Actions | N/A |

**Sources:** [console/package.json:1-5](), [api/composer.json:1-4](), [.gitmodules:1-44]()

---

## Frontend Console Structure

The console directory contains an Ember.js 5.4 application that implements the operator interface. It uses a custom addon system located in `lib/fleetbase-extensions-generator` to discover and integrate extension engines at build time.

```mermaid
graph TB
    ConsoleRoot["console/ (@fleetbase/console v0.7.33)"]
    
    subgraph "Core Application"
        PackageJSON["package.json"]
        LibAddon["lib/fleetbase-extensions-generator/"]
    end
    
    subgraph "Ember Engine Dependencies"
        CoreUI["@fleetbase/ember-ui ^0.3.26"]
        EmberCore["@fleetbase/ember-core ^0.3.18"]
        FleetOpsEngine["@fleetbase/fleetops-engine ^0.6.40"]
        StorefrontEngine["@fleetbase/storefront-engine ^0.4.14"]
        IAMEngine["@fleetbase/iam-engine ^0.1.8"]
        RegistryEngine["@fleetbase/registry-bridge-engine ^0.1.9"]
    end
    
    subgraph "Package Management"
        PNPMLock["pnpm-lock.yaml"]
        Overrides["pnpm.overrides"]
    end
    
    ConsoleRoot --> PackageJSON
    ConsoleRoot --> LibAddon
    ConsoleRoot --> PNPMLock
    
    PackageJSON --> CoreUI
    PackageJSON --> EmberCore
    PackageJSON --> FleetOpsEngine
    PackageJSON --> StorefrontEngine
    PackageJSON --> IAMEngine
    PackageJSON --> RegistryEngine
    
    PackageJSON --> Overrides
```

**Key Files and Directories:**

| Path | Purpose | Line References |
|------|---------|-----------------|
| `console/package.json` | Package metadata, dependencies, npm scripts | [console/package.json:1-175]() |
| `console/lib/fleetbase-extensions-generator/` | Custom addon for extension discovery | [console/package.json:29-33]() |
| `console/pnpm-lock.yaml` | PNPM package lock file | [console/pnpm-lock.yaml:1-12]() |

**Package Manager Configuration:**

The console uses PNPM version `9.5.0`. This is enforced via the `packageManager` field: [console/package.json:174](). PNPM overrides are configured to ensure consistent versions of core UI and data packages: [console/package.json:152-158]().

**Ember Engines Architecture:**

The console application loads several primary Ember Engines representing functional domains:

| Engine Package | Version | Purpose |
|----------------|---------|---------|
| `@fleetbase/fleetops-engine` | ^0.6.40 | Fleet operations management |
| `@fleetbase/storefront-engine` | ^0.4.14 | E-commerce and storefront management |
| `@fleetbase/iam-engine` | ^0.1.8 | Identity and Access Management |
| `@fleetbase/registry-bridge-engine` | ^0.1.9 | Extension registry bridge |
| `@fleetbase/ledger-engine` | ^0.0.1 | Financial ledger management |

**Sources:** [console/package.json:34-45](), [console/pnpm-lock.yaml:31-45]()

---

## Backend API Structure

The API directory contains a Laravel 10 application configured for high performance via Laravel Octane. It delegates logic to modular API packages installed from a private registry.

```mermaid
graph TB
    APIRoot["api/ (fleetbase/fleetbase)"]
    
    subgraph "Laravel Application"
        ComposerJSON["composer.json"]
        AppDir["app/ (PSR-4 App\\)"]
        DatabaseDir["database/ (Factories & Seeders)"]
    end
    
    subgraph "Core API Dependencies"
        CoreAPI["fleetbase/core-api ^1.6.40"]
        FleetOpsAPI["fleetbase/fleetops-api ^0.6.40"]
        StorefrontAPI["fleetbase/storefront-api ^0.4.14"]
        RegistryBridge["fleetbase/registry-bridge ^0.1.9"]
    end
    
    subgraph "Infrastructure Packages"
        Octane["laravel/octane ^2.3"]
        Framework["laravel/framework ^10.0"]
        Redis["predis/predis ^2.1"]
    end
    
    APIRoot --> ComposerJSON
    APIRoot --> AppDir
    APIRoot --> DatabaseDir
    
    ComposerJSON --> CoreAPI
    ComposerJSON --> FleetOpsAPI
    ComposerJSON --> StorefrontAPI
    ComposerJSON --> RegistryBridge
    ComposerJSON --> Octane
    ComposerJSON --> Framework
```

**Key Files and Directories:**

| Path | Purpose | Line References |
|------|---------|-----------------|
| `api/composer.json` | Package metadata and dependency constraints | [api/composer.json:1-111]() |
| `api/composer.lock` | Composer dependency lock file | [api/composer.lock:1-7]() |
| `api/app/` | Main application namespace (`App\`) | [api/composer.json:58-60]() |
| `api/database/` | Database factories and seeders | [api/composer.json:61-63]() |

**Core API Package Dependencies:**

| Package | Version | Purpose |
|---------|---------|---------|
| `fleetbase/core-api` | ^1.6.40 | Foundation logic, auth, and organization management |
| `fleetbase/fleetops-api` | ^0.6.40 | Logistics, routing, and fleet management |
| `fleetbase/storefront-api` | ^0.4.14 | Headless commerce and order management |
| `fleetbase/registry-bridge` | ^0.1.9 | Integration with the extension registry |

**PHP Version Constraint:**

The API requires PHP version 8.0 through 8.2.30: [api/composer.json:21]().

**Sources:** [api/composer.json:20-43](), [api/composer.json:58-64]()

---

## Packages and Submodules

Fleetbase uses Git submodules and local packages to manage the modular nature of the system. These are located in the `packages/` directory and are often mirrored as separate repositories.

**Submodule Mapping:**

| Path | Repository | Purpose |
|------|------------|---------|
| `packages/fleetops` | `fleetbase/fleetops.git` | Logistics engine |
| `packages/storefront` | `fleetbase/storefront.git` | Commerce engine |
| `packages/core-api` | `fleetbase/core-api.git` | Core backend framework |
| `packages/ember-core` | `fleetbase/ember-core.git` | Frontend core library |
| `packages/ember-ui` | `fleetbase/ember-ui.git` | Frontend UI component library |
| `packages/iam-engine` | `fleetbase/iam-engine.git` | Identity management UI |

**Sources:** [.gitmodules:1-44]()

---

## Extension and Registry System

The monorepo integrates with a private Composer registry for backend packages and uses a discovery mechanism for frontend extensions.

```mermaid
graph LR
    subgraph "Frontend Discovery"
        ExtGen["fleetbase-extensions-generator"]
        ExtIndexer["fleetbase-extensions-indexer"]
    end
    
    subgraph "Backend Registry"
        FleetbaseRegistry["https://registry.fleetbase.io"]
    end
    
    ConsolePkg["console/package.json"] --> ExtGen
    ConsolePkg --> ExtIndexer
    
    APIPkg["api/composer.json"] -->|"repositories"| FleetbaseRegistry
```

**Frontend Extension Indexing:**
The `fleetbase-extensions-indexer` package is used to manage extension metadata: [console/package.json:62](). The generator addon handles the actual integration into the Ember build: [console/package.json:29-32]().

**Backend Registry Configuration:**
The API is configured to pull packages from the Fleetbase private registry: [api/composer.json:52-57]().

**Sources:** [console/package.json:29-62](), [api/composer.json:52-57]()

---

## Repository Metadata

**License:**
The entire monorepo is licensed under AGPL-3.0-or-later:
- Console: [console/package.json:7]()
- API: [api/composer.json:9]()

**Package Managers:**
- **Frontend:** pnpm@9.5.0 [console/package.json:174]()
- **Backend:** Composer 2.x [api/composer.json:100-108]()

**Node.js Requirement:**
The console requires Node.js version 18 or higher: [console/package.json:146-148]().

**Sources:** [console/package.json:7-174](), [api/composer.json:9-108]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RELEASE.md](RELEASE.md)
- [api/composer.json](api/composer.json)
- [api/composer.lock](api/composer.lock)
- [console/package.json](console/package.json)
- [console/pnpm-lock.yaml](console/pnpm-lock.yaml)
- [docker-compose.override.yml.example](docker-compose.override.yml.example)
- [docker-compose.yml](docker-compose.yml)
- [docker/Dockerfile](docker/Dockerfile)
- [scripts/docker-install.sh](scripts/docker-install.sh)

</details>



## Purpose and Scope

This document provides a comprehensive overview of Fleetbase's system architecture, describing how the frontend console, backend API, infrastructure services, and deployment components interact to form a complete Logistics and Supply Chain Operating System (LSOS). This page covers the high-level structure, technology stack, and integration patterns that connect all major subsystems.

For detailed information about specific subsystems, see:
- Backend implementation details: [Backend Architecture](#2.1)
- Frontend implementation details: [Frontend Architecture](#2.2)
- Extension loading mechanisms: [Extension and Package System](#2.3)
- HTTP server configuration: [Web Server Configuration](#2.4)
- Real-time communication: [Real-Time Communication](#2.5)

---

## Technology Stack Overview

Fleetbase is built on a modern, containerized architecture that separates concerns between presentation (frontend), business logic (backend), and infrastructure services.

### Core Technologies

| Layer | Technology | Version | Purpose |
|-------|-----------|---------|---------|
| Frontend | Ember.js | 5.4.1 | Single-page application framework |
| Frontend Build | ember-cli | 5.4.2 | Build toolchain and development server |
| Backend | Laravel | 10.x | API framework and business logic |
| Backend Runtime | Laravel Octane + FrankenPHP | 2.3 + 1.11 | High-performance PHP execution |
| Web Server | Caddy (via FrankenPHP) | - | HTTP server and reverse proxy |
| Database | MySQL | 8.0 | Primary data persistence |
| Cache & Queue | Redis | 4-alpine | In-memory data store |
| Real-time | SocketCluster | v17.4.0 | WebSocket server |
| Container Runtime | Docker | - | Application containerization |
| Package Manager (Frontend) | pnpm | 9.5.0 | Node.js dependency management |
| Package Manager (Backend) | Composer | - | PHP dependency management |

**Sources:** [console/package.json:1-174](), [api/composer.json:1-110](), [docker/Dockerfile:1-172]()

---

## System Architecture Overview

### Complete System Diagram

```mermaid
graph TB
    subgraph "Client Layer"
        Browser["Web Browser"]
    end
    
    subgraph "Frontend - @fleetbase/console"
        EmberApp["Ember Application<br/>console/app/app.js"]
        Routes["Router<br/>console/app/router.js"]
        
        subgraph "Ember Engines"
            DevEngine["@fleetbase/dev-engine"]
            FleetOpsEngine["@fleetbase/fleetops-engine"]
            StorefrontEngine["@fleetbase/storefront-engine"]
            IAMEngine["@fleetbase/iam-engine"]
            RegistryEngine["@fleetbase/registry-bridge-engine"]
        end
        
        Services["Services<br/>session, universe,<br/>extension-manager"]
    end
    
    subgraph "Backend - fleetbase/fleetbase"
        Caddy["Caddy Web Server<br/>Caddyfile"]
        FrankenPHP["FrankenPHP Runtime"]
        OctaneServer["Laravel Octane<br/>octane:frankenphp"]
        
        subgraph "Laravel Application"
            Kernel["app/Http/Kernel.php"]
            Controllers["Controllers<br/>app/Http/Controllers"]
        end
        
        subgraph "API Packages"
            CoreAPI["fleetbase/core-api"]
            FleetOpsAPI["fleetbase/fleetops-api"]
            StorefrontAPI["fleetbase/storefront-api"]
            RegistryAPI["fleetbase/registry-bridge"]
        end
        
        QueueWorker["Queue Worker<br/>artisan queue:work"]
        Scheduler["Scheduler<br/>go-crond"]
    end
    
    subgraph "Infrastructure Services"
        MySQL["MySQL Database<br/>mysql:8.0"]
        Redis["Redis<br/>redis:4-alpine"]
        SocketCluster["SocketCluster<br/>socketcluster/socketcluster"]
    end
    
    subgraph "External Services"
        S3["AWS S3<br/>File Storage"]
        SES["Email Services<br/>SES/SendGrid/Mailgun"]
        Stripe["Stripe API<br/>stripe-php v17"]
    end
    
    Browser -->|HTTP/HTTPS| EmberApp
    EmberApp --> Routes
    Routes --> DevEngine
    Routes --> FleetOpsEngine
    Routes --> StorefrontEngine
    Routes --> IAMEngine
    Routes --> RegistryEngine
    Routes --> Services
    
    Services -->|REST API| Caddy
    Services -->|WebSocket| SocketCluster
    
    Caddy --> FrankenPHP
    FrankenPHP --> OctaneServer
    OctaneServer --> Kernel
    Kernel --> Controllers
    
    Controllers --> CoreAPI
    Controllers --> FleetOpsAPI
    Controllers --> StorefrontAPI
    Controllers --> RegistryAPI
    
    CoreAPI --> MySQL
    FleetOpsAPI --> MySQL
    StorefrontAPI --> MySQL
    RegistryAPI --> MySQL
    
    CoreAPI --> Redis
    QueueWorker --> Redis
    QueueWorker --> MySQL
    Scheduler --> MySQL
    
    CoreAPI --> S3
    CoreAPI --> SES
    CoreAPI --> Stripe
```

**Sources:** [console/package.json:34-44](), [api/composer.json:20-41](), [docker/Dockerfile:1-172](), [docker-compose.yml:1-119]()

---

## Architecture Layers

### 1. Frontend Layer (Ember.js Console)

The frontend is a **single-page application (SPA)** built with Ember.js 5.4.1, utilizing the Octane edition with modern component patterns. The application follows a modular architecture using Ember Engines for domain isolation.

#### Key Components

- **Main Application**: `@fleetbase/console` defined in `console/package.json`.
- **Core Dependencies**: 
  - `@fleetbase/ember-core` - Shared logic and base classes.
  - `@fleetbase/ember-ui` - Component library.
  - `@fleetbase/fleetops-data` - Ember Data models for FleetOps.
  
#### Extension Architecture

The console uses a custom extension system built with the `lib/fleetbase-extensions-generator` addon that discovers installed Ember Engines from `node_modules` at build time.

**Sources:** [console/package.json:2-3](), [console/package.json:29-33](), [console/package.json:34-45]()

---

### 2. Backend Layer (Laravel API)

The backend is a **Laravel 10.x application** running on **Laravel Octane with FrankenPHP**, providing a high-performance runtime.

#### Core Architecture

```mermaid
graph TB
    subgraph "HTTP Request Lifecycle"
        Request["HTTP Request<br/>Port 8000"]
        Caddy["Caddy<br/>Caddyfile"]
        FrankenPHP["FrankenPHP"]
        
        subgraph "Laravel Core"
            Octane["Laravel Octane"]
            Kernel["Kernel::handle"]
            Router["Router::dispatch"]
            Controller["Controller Action"]
        end
        
        Response["HTTP Response"]
    end
    
    Request --> Caddy
    Caddy --> FrankenPHP
    FrankenPHP --> Octane
    Octane --> Kernel
    Kernel --> Router
    Router --> Controller
    Controller --> Response
```

**Sources:** [docker/Dockerfile:158-172](), [api/composer.json:29-30]()

#### API Package System

The backend implements a **modular package architecture** where domain-specific logic is separated into Composer packages:

| Package | Purpose |
|---------|---------|
| `fleetbase/core-api` | Foundation services, authentication, and core logic. |
| `fleetbase/fleetops-api` | Fleet operations, routing, and driver management. |
| `fleetbase/storefront-api` | E-commerce, products, and storefront orders. |
| `fleetbase/registry-bridge` | Extension registry and bridge integration. |

**Sources:** [api/composer.json:23-27]()

---

### 3. Infrastructure Services Layer

#### MySQL Database

Primary relational database running MySQL 8.0. In the bundled Docker setup, it initializes with a `fleetbase` database.

**Service Name**: `database` (Docker Compose) [docker-compose.yml:11-27]()

#### Redis Cache & Queue

Redis 4-alpine serves as the primary driver for:
1. **Cache**: `CACHE_DRIVER=redis` [docker-compose.yml:48]()
2. **Queue Backend**: `QUEUE_CONNECTION=redis` [docker-compose.yml:47]()

**Service Name**: `cache` (Docker Compose) [docker-compose.yml:2-9]()

#### SocketCluster

WebSocket server providing real-time bidirectional communication.

**Service Name**: `socket` (Docker Compose) [docker-compose.yml:28-40]()
**Broadcasting**: `BROADCAST_DRIVER=socketcluster` [docker/Dockerfile:73]()

---

### 4. Background Processing

#### Queue Worker

Long-running process executing queued jobs.
**Command**: `php artisan queue:work` [docker/Dockerfile:151]()
**Service Name**: `queue` (Docker Compose) [docker-compose.yml:56-74]()

#### Scheduler (Cron)

Go-based cron daemon (`go-crond`) executing scheduled tasks.
**Command**: `go-crond --verbose root:./crontab` [docker/Dockerfile:141]()
**Service Name**: `scheduler` (Docker Compose) [docker-compose.yml:41-54]()

---

## Deployment Architecture

### Container Structure

```mermaid
graph LR
    subgraph "Docker Compose Services"
        Console["console<br/>Port 4200"]
        Application["application<br/>Port 8000"]
        Queue["queue"]
        Scheduler["scheduler"]
        Database["database<br/>Port 3306"]
        Cache["cache<br/>Redis"]
        Socket["socket<br/>Port 38000"]
    end
    
    Console -.->|API Requests| Application
    Application --> Database
    Application --> Cache
    Queue --> Database
    Queue --> Cache
    Scheduler --> Database
```

**Sources:** [docker-compose.yml:1-119]()

### Build Stages

The Dockerfile uses multi-stage builds with several target stages:

| Stage | Purpose | Entry Command |
|-------|---------|---------------|
| `base` | Common foundation with PHP 8.2 and extensions | - |
| `app` | Production application server | `php artisan octane:frankenphp` |
| `scheduler` | Cron daemon | `go-crond --verbose root:./crontab` |
| `events` | Queue worker | `php artisan queue:work` |

**Sources:** [docker/Dockerfile:3-172]()

---

## Configuration Management

### Environment-Based Configuration

The system uses a layered configuration approach:

1. **Environment Variables**: Defined in `docker-compose.yml` or `.env` files.
2. **Docker Build Args**: `ENVIRONMENT` arg used to toggle between production/development [docker/Dockerfile:81-82]().
3. **Frontend Config**: `fleetbase.config.json` mounted into the console container [docker-compose.yml:85]().

**Sources:** [docker/Dockerfile:70-82](), [docker-compose.yml:91-106]()

---

## External Service Integration

Fleetbase integrates with various external services via PHP libraries:
- **AWS S3**: `league/flysystem-aws-s3-v3` [api/composer.json:32]()
- **Stripe**: `stripe/stripe-php` [api/composer.json:40]()
- **Mail Services**: Support for Mailgun, Postmark, SendGrid, and Resend [api/composer.json:38-42]().

---

## Summary

Fleetbase's architecture is a modular, containerized LSOS that separates concerns between a modern Ember.js frontend and a high-performance Laravel/FrankenPHP backend. It leverages Redis for speed and SocketCluster for real-time capabilities, all orchestrated via Docker.

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Caddyfile](Caddyfile)
- [RELEASE.md](RELEASE.md)
- [api/.gitignore](api/.gitignore)
- [api/app/Exceptions/Handler.php](api/app/Exceptions/Handler.php)
- [api/app/Http/Kernel.php](api/app/Http/Kernel.php)
- [api/app/Providers/RouteServiceProvider.php](api/app/Providers/RouteServiceProvider.php)
- [api/composer.json](api/composer.json)
- [api/composer.lock](api/composer.lock)
- [api/config/cors.php](api/config/cors.php)
- [api/config/logging.php](api/config/logging.php)
- [api/config/octane.php](api/config/octane.php)
- [api/config/services.php](api/config/services.php)
- [console/app/deprecation-workflow.js](console/app/deprecation-workflow.js)
- [console/app/templates/onboard/index.hbs](console/app/templates/onboard/index.hbs)
- [console/package.json](console/package.json)
- [console/pnpm-lock.yaml](console/pnpm-lock.yaml)
- [console/tailwind.config.js](console/tailwind.config.js)
- [docker-compose.yml](docker-compose.yml)
- [docker/Dockerfile](docker/Dockerfile)

</details>



## Purpose and Scope

This document details the Laravel-based API backend architecture of Fleetbase, including its modular structure, service integrations, and runtime environment. It covers the core API module, domain-specific extension modules, configuration management, and the request lifecycle under a persistent PHP environment.

For information about the frontend Ember.js architecture, see [Frontend Architecture](#2.2). For details on the extension system and package management, see [Extension and Package System](#2.3). For web server and HTTP routing configuration, see [Web Server Configuration](#2.4).

## Technology Stack

Fleetbase's backend is built on a modern high-performance PHP stack:

| Component | Technology | Version/Details |
|-----------|-----------|-----------------|
| Framework | Laravel | `^10.0` |
| PHP Version | PHP | `8.2` (Runtime support `>=8.0 <=8.2.30`) |
| Application Server | Laravel Octane + FrankenPHP | `dunglas/frankenphp:1.11-php8.2-bookworm` |
| Web Server | Caddy | Built into FrankenPHP, 24 threads |
| Package Manager | Composer | Registry: `https://registry.fleetbase.io` |

**Sources:** [api/composer.json:21-30](), [docker/Dockerfile:3](), [Caddyfile:2-4](), [api/composer.json:52-56]()

### Laravel Octane with FrankenPHP

The application runs on Laravel Octane using FrankenPHP as the underlying server. Unlike traditional PHP-FPM, this setup keeps the Laravel application in memory between requests, eliminating the overhead of booting the framework for every HTTP call.

**Execution Command:**
```bash
php artisan octane:frankenphp --max-requests=1000 --port=8000 --host=0.0.0.0
```

**Server Configuration (Caddyfile):**
```
frankenphp {
    num_threads 24
}
```

This configuration provides:
- **Persistent PHP process**: Application state is maintained across requests.
- **Worker recycling**: Workers restart after 1000 requests to prevent memory leaks [docker/Dockerfile:166]().
- **Concurrency**: 24 threads handling simultaneous requests [Caddyfile:3]().
- **Automatic symlink resolution**: `resolve_root_symlink` ensures deployment compatibility [Caddyfile:13]().

**Sources:** [docker/Dockerfile:161](), [docker/Dockerfile:166](), [Caddyfile:1-15](), [api/config/octane.php:41]()

## Modular Architecture

Fleetbase utilizes a modular approach where the main `api` repository acts as a thin wrapper that pulls in core and domain-specific logic via Composer packages.

### Module Dependency Structure

```mermaid
graph TB
    subgraph "Application Layer"
        App["App (api/app/)"]
    end
    
    subgraph "Core Module"
        CoreAPI["fleetbase/core-api<br/>^1.6.40"]
    end
    
    subgraph "Domain Extensions"
        FleetOps["fleetbase/fleetops-api<br/>^0.6.40"]
        Storefront["fleetbase/storefront-api<br/>^0.4.14"]
        Registry["fleetbase/registry-bridge<br/>^0.1.9"]
        Ledger["fleetbase/ledger-api<br/>^0.0.1"]
    end
    
    subgraph "Framework"
        Laravel["laravel/framework<br/>^10.0"]
        Octane["laravel/octane<br/>^2.3"]
    end
    
    subgraph "Infrastructure Services"
        AWS["aws/aws-sdk-php<br/>3.379.0"]
        Redis["predis/predis<br/>^2.1"]
        Stripe["stripe/stripe-php<br/>^17.0"]
        Excel["maatwebsite/excel<br/>^3.1"]
    end
    
    App --> CoreAPI
    App --> FleetOps
    App --> Storefront
    App --> Ledger
    
    CoreAPI --> Laravel
    FleetOps --> CoreAPI
    Storefront --> CoreAPI
    
    App --> Laravel
    Laravel --> Octane
    
    App --> AWS
    App --> Redis
    App --> Stripe
```

**Sources:** [api/composer.json:20-43](), [api/composer.lock:127]()

### Key API Packages

1.  **Core API (`fleetbase/core-api`)**: Provides foundational identity and access management (IAM), organization multi-tenancy, and utility functions like `Utils::resolveCurrencyCode()` [RELEASE.md:10]().
2.  **FleetOps API (`fleetbase/fleetops-api`)**: Handles logistics logic, including the `OrchestrationPayloadBuilder` and vehicle capacity management [RELEASE.md:13-16]().
3.  **Storefront API (`fleetbase/storefront-api`)**: Manages e-commerce entities, products, and checkout flows [api/composer.json:26]().
4.  **Registry Bridge (`fleetbase/registry-bridge`)**: Interfaces with the Fleetbase extension registry for dynamic package discovery [api/composer.json:25]().

## Request Lifecycle & Octane Events

Because the application is persistent, Octane uses an event-driven lifecycle to reset state and manage resources between requests.

### Octane Event Flow

```mermaid
sequenceDiagram
    participant Worker as "FrankenPHP Worker"
    participant Octane as "Laravel Octane"
    participant Listeners as "Event Listeners"
    participant App as "Laravel App"
    
    Note over Worker: Worker Starts
    Worker->>Octane: WorkerStarting
    Octane->>Listeners: EnsureUploadedFilesAreValid
    
    Note over Worker: Request Received
    Worker->>Octane: RequestReceived
    Octane->>Listeners: prepareApplicationForNextRequest()
    Octane->>App: Handle Request
    
    Note over App: Controller Logic
    App-->>Octane: Response
    
    Octane->>Worker: RequestHandled
    
    Note over Worker: After Response Sent
    Octane->>Listeners: OperationTerminated
    Listeners->>Listeners: DisconnectFromDatabases
    Listeners->>Listeners: CollectGarbage (if > 50MB)
```

### Critical State Management

The `OperationTerminated` event is essential for preventing resource exhaustion in the persistent environment:
- **`DisconnectFromDatabases`**: Closes connections to prevent "too many connections" errors [api/config/octane.php:108]().
- **`CollectGarbage`**: Forces PHP garbage collection if memory usage exceeds 50MB [api/config/octane.php:109-210]().
- **`FlushTemporaryContainerInstances`**: Clears instances that should not persist to the next request [api/config/octane.php:107]().

**Sources:** [api/config/octane.php:67-110](), [api/config/octane.php:210]()

## Application Structure

### Middleware Stack

Requests are processed through a global stack defined in the Kernel:

```php
protected $middleware = [
    \App\Http\Middleware\TrustProxies::class,
    \Illuminate\Http\Middleware\HandleCors::class,
    \App\Http\Middleware\PreventRequestsDuringMaintenance::class,
    \Illuminate\Foundation\Http\Middleware\ValidatePostSize::class,
    \App\Http\Middleware\TrimStrings::class,
    \Illuminate\Foundation\Http\Middleware\ConvertEmptyStringsToNull::class,
];
```

**Sources:** [api/app/Http/Kernel.php:16-24]()

### CORS Configuration

The backend strictly controls cross-origin access, allowing requests from the console and specific frontend hosts:

```php
'allowed_origins' => array_filter([
    'http://localhost:4200', 
    env('CONSOLE_HOST'), 
    Utils::addWwwToUrl(env('CONSOLE_HOST')), 
    ...Utils::arrayFrom(env('FRONTEND_HOSTS', ''))
]),
```

**Sources:** [api/config/cors.php:24]()

## Runtime Environment & Infrastructure

### Service Orchestration

Fleetbase runs as a set of specialized containers defined in `docker-compose.yml`:

| Service | Image | Command / Role |
|---------|-------|----------------|
| `application` | `fleetbase/fleetbase-api` | `octane:frankenphp` (API Traffic) |
| `queue` | `fleetbase/fleetbase-api` | `artisan queue:work` (Background jobs) |
| `scheduler` | `fleetbase/fleetbase-api` | `go-crond` (Cron/Scheduled tasks) |
| `socket` | `socketcluster/socketcluster` | Real-time WebSocket server |
| `database` | `mysql:8.0-oracle` | Primary data store |
| `cache` | `redis:4-alpine` | Cache and Queue broker |

**Sources:** [docker-compose.yml:1-119](), [docker/Dockerfile:139-171]()

### PHP Extensions & Spatial Support

The Docker build includes a custom compilation of the `php-geos` extension to support complex spatial operations used in logistics routing.

```bash
# Download and compile GEOS
RUN curl -fsSL -o php-geos.zip https://github.com/libgeos/php-geos/archive/...zip \
    && cd php-geos-* && ./autogen.sh && ./configure && make install
```

Other critical extensions include `pdo_mysql`, `redis`, `bcmath` (for financial precision), and `pcntl` (for process management).

**Sources:** [docker/Dockerfile:11-50]()

### Performance Optimizations

- **OPcache**: Managed via `appstract/laravel-opcache` to optimize bytecode [api/composer.json:22]().
- **Resource Limits**: PHP is tuned for high-throughput with `memory_limit = 600M` and `upload_max_filesize = 600M` [docker/Dockerfile:55]().
- **Zstd/Gzip Compression**: Handled at the Caddy/FrankenPHP layer for response efficiency [Caddyfile:10]().

**Sources:** [docker/Dockerfile:53-55](), [Caddyfile:10]()

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/app/app.js](console/app/app.js)
- [console/app/controllers/auth/login.js](console/app/controllers/auth/login.js)
- [console/app/controllers/auth/two-fa.js](console/app/controllers/auth/two-fa.js)
- [console/app/index.html](console/app/index.html)
- [console/app/initializers/load-runtime-config.js](console/app/initializers/load-runtime-config.js)
- [console/app/instance-initializers/apply-router-fix.js](console/app/instance-initializers/apply-router-fix.js)
- [console/app/instance-initializers/set-application-instance.js](console/app/instance-initializers/set-application-instance.js)
- [console/app/router.js](console/app/router.js)
- [console/app/routes/auth/two-fa.js](console/app/routes/auth/two-fa.js)
- [console/app/styles/console.css](console/app/styles/console.css)
- [console/app/templates/auth/login.hbs](console/app/templates/auth/login.hbs)
- [console/app/templates/auth/two-fa.hbs](console/app/templates/auth/two-fa.hbs)
- [console/app/utils/remove-boot-loader.js](console/app/utils/remove-boot-loader.js)
- [console/app/utils/runtime-config.js](console/app/utils/runtime-config.js)
- [console/config/environment.js](console/config/environment.js)
- [console/ember-cli-build.js](console/ember-cli-build.js)
- [console/public/favicon/site.webmanifest](console/public/favicon/site.webmanifest)
- [console/router.map.js](console/router.map.js)
- [console/tests/unit/utils/remove-boot-loader-test.js](console/tests/unit/utils/remove-boot-loader-test.js)
- [console/tests/unit/utils/runtime-config-test.js](console/tests/unit/utils/runtime-config-test.js)

</details>



This document covers the frontend architecture of the Fleetbase console application, which is built using Ember.js. It provides an overview of the application structure, routing system, component architecture, and extension mechanisms that power the web-based user interface.

For information about backend API architecture, see [Backend Architecture](2.1). For details about the extension and package system, see [Extension and Package System](2.3).

## Overview

The Fleetbase frontend is an Ember.js single-page application (SPA) that serves as the primary console interface for the logistics and supply chain operating system. The application is located in the `console/` directory and provides a modular, extensible architecture that supports both core functionality and third-party extensions through the Ember engines system.

## Application Structure

### Core Application Framework

```mermaid
graph TB
    APP["App (class App extends Application)"]
    
    subgraph "Core Dependencies"
        EMBER_CORE["@fleetbase/ember-core"]
        EMBER_UI["@fleetbase/ember-ui"]
        EMBER_SOURCE["ember-source"]
    end
    
    subgraph "Application Layer"
        ROUTER["router.js (class Router extends EmberRouter)"]
        APP_JS["app.js (Application Bootstrap)"]
        ENV_CONFIG["config/environment.js (module.exports = function)"]
    end
    
    subgraph "Feature Engines"
        FLEETOPS["@fleetbase/fleetops-engine"]
        IAM["@fleetbase/iam-engine"]
        STOREFRONT["@fleetbase/storefront-engine"]
        REGISTRY["@fleetbase/registry-bridge-engine"]
        DEV["@fleetbase/dev-engine"]
    end
    
    APP --> EMBER_CORE
    APP --> EMBER_UI
    APP --> EMBER_SOURCE
    
    APP --> ROUTER
    APP --> APP_JS
    APP --> ENV_CONFIG
    
    APP --> FLEETOPS
    APP --> IAM
    APP --> STOREFRONT
    APP --> REGISTRY
    APP --> DEV
```

The application follows standard Ember.js conventions. The `App` class initializes with support for `extensions` and `engines` [console/app/app.js:7-13](). It uses `loadInitializers` to boot the application based on the module prefix defined in the environment configuration [console/app/app.js:15-15]().

Sources: [console/app/app.js:7-15](), [console/app/router.js:1-7](), [console/config/environment.js:9-21]()

### Application Initialization and Runtime Config

Fleetbase uses a specialized initialization sequence to handle runtime configuration before the application fully boots. This allows the same build to be configured via a JSON file in different environments.

1.  **Initializer**: The `load-runtime-config` initializer runs after internationalization polyfills but before the SocketCluster client [console/app/initializers/load-runtime-config.js:35-41]().
2.  **Defer Readiness**: The initializer calls `application.deferReadiness()` to pause the Ember boot process [console/app/initializers/load-runtime-config.js:20-20]().
3.  **Fetch Config**: It invokes `loadRuntimeConfig()`, which attempts to fetch `/fleetbase.config.json` [console/app/utils/runtime-config.js:151-171]().
4.  **Mapping**: Values from the JSON are mapped to internal Ember configuration paths using `RUNTIME_CONFIG_MAP` [console/app/utils/runtime-config.js:9-18]().
5.  **Advance Readiness**: Once applied, `application.advanceReadiness()` is called to resume booting [console/app/initializers/load-runtime-config.js:26-26]().

Sources: [console/app/initializers/load-runtime-config.js:15-41](), [console/app/utils/runtime-config.js:9-18](), [console/app/utils/runtime-config.js:151-190]()

## Routing Architecture

### Route Structure

The routing system uses a nested structure that separates authentication flows from the main application console.

| Route | Path | Purpose |
|-------|------|---------|
| `auth.login` | `/` | Primary entry point for unauthenticated users [console/app/router.js:16-16]() |
| `auth.two-fa` | `/two-fa` | Secondary authentication challenge [console/app/router.js:19-19]() |
| `console.home` | `/` | Main dashboard after authentication [console/app/router.js:28-28]() |
| `console.admin` | `/admin` | System-level administration routes [console/app/router.js:39-62]() |
| `virtual` | `/:slug` | Dynamic routing for loaded extensions [console/app/router.js:10-10]() |

Sources: [console/app/router.js:9-65]()

### Authentication and 2FA Flow

The authentication system implements a multi-step flow. The `AuthLoginController` handles the initial credentials and checks for 2FA requirements [console/app/controllers/auth/login.js:108-125]().

```mermaid
sequenceDiagram
    participant U as "User"
    participant L as "AuthLoginController"
    participant S as "SessionService"
    participant A as "API Backend"
    participant T as "AuthTwoFaController"
    
    U->>L: "login(event)"
    L->>S: "checkForTwoFactor(identity)"
    S->>A: "POST /auth/two-fa-check"
    
    alt "2FA Enabled"
        A-->>S: "{twoFaSession, isTwoFaEnabled: true}"
        L->>L: "transitionTo('auth.two-fa', token)"
        L->>T: "setupController()"
        U->>T: "verifyCode()"
        T->>A: "POST /two-fa/verify"
        A-->>T: "{authToken}"
        T->>S: "authenticate('authenticator:fleetbase', authToken)"
    else "No 2FA"
        A-->>S: "{isTwoFaEnabled: false}"
        L->>S: "authenticate('authenticator:fleetbase', credentials)"
    end
    
    S-->>U: "transitionTo('console')"
```

The `AuthTwoFaRoute` validates the 2FA session in the `beforeModel` hook by calling the `/two-fa/validate` endpoint [console/app/routes/auth/two-fa.js:55-84](). If the session is expired, it triggers `invalidateTwoFaSession` and redirects to login [console/app/routes/auth/two-fa.js:103-113]().

Sources: [console/app/controllers/auth/login.js:86-151](), [console/app/controllers/auth/two-fa.js:126-162](), [console/app/routes/auth/two-fa.js:55-85]()

## Component Architecture

### Data Flow and Services

Controllers and components interact with the backend and application state through injected services.

*   **fetch**: Used for making direct HTTP requests to the Fleetbase API [console/app/controllers/auth/two-fa.js:24-24]().
*   **session**: Manages authentication state and persistence [console/app/controllers/auth/login.js:11-11]().
*   **notifications**: Provides UI feedback via toast messages [console/app/controllers/auth/two-fa.js:31-31]().
*   **intl**: Handles localized string translations [console/app/controllers/auth/two-fa.js:45-45]().

Sources: [console/app/controllers/auth/two-fa.js:17-45](), [console/app/controllers/auth/login.js:9-14]()

### UI Templates

The UI is built using Handlebars templates. For example, the 2FA interface uses the `OtpInput` component for code entry and a `Countdown` component to show session expiry [console/app/templates/auth/two-fa.hbs:22-27]().

```handlebars
{{! Example from two-fa.hbs }}
<OtpInput @onInputCompleted={{this.handleOtpInput}} @size={{6}} />
{{#if this.countdownReady}}
    <Countdown @expiry={{this.twoFactorSessionExpiresAfter}} @onCountdownEnd={{this.handleCodeExpired}} />
{{/if}}
```

Sources: [console/app/templates/auth/two-fa.hbs:1-49]()

## Extension and Engine Integration

The application is designed to be extensible via "Engines". The environment configuration includes an `extensions` array in the `APP` object [console/config/environment.js:25-25](). These extensions are often discovered at build time and registered in the application instance.

### Dynamic Routing for Engines

The `virtual` route is a key architectural feature that allows extensions to mount their own routing trees under a slug [console/app/router.js:10-10](). This is replicated within the console and admin namespaces to allow extensions to provide both user-facing and administrative interfaces [console/app/router.js:31-38](), [console/app/router.js:53-53]().

Sources: [console/app/router.js:9-65](), [console/config/environment.js:23-27]()

## Build System

The build process is managed by `ember-cli-build.js`. It configures asset fingerprinting, excluding specific external libraries like Leaflet and SocketCluster from the standard fingerprinting process to maintain predictable paths [console/ember-cli-build.js:14-16](). 

It also handles the generation of the `fleetbase.config.json` file in the build tree, which is critical for the runtime configuration system [console/ember-cli-build.js:37-45]().

Sources: [console/ember-cli-build.js:10-48]()

---

# Page: Extension and Package System

# Extension and Package System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/app/components/fleetbase-blog.hbs](console/app/components/fleetbase-blog.hbs)
- [console/app/components/fleetbase-blog.js](console/app/components/fleetbase-blog.js)
- [console/app/controllers/virtual.js](console/app/controllers/virtual.js)
- [console/app/initializers/load-intl-polyfills.js](console/app/initializers/load-intl-polyfills.js)
- [console/app/instance-initializers/initialize-registries.js](console/app/instance-initializers/initialize-registries.js)
- [console/app/instance-initializers/set-application-instance.js](console/app/instance-initializers/set-application-instance.js)
- [console/app/instance-initializers/setup-extensions.js](console/app/instance-initializers/setup-extensions.js)
- [console/app/routes/application.js](console/app/routes/application.js)
- [console/app/routes/console.js](console/app/routes/console.js)
- [console/config/ember-intl.js](console/config/ember-intl.js)
- [console/lib/fleetbase-extensions-generator/index.js](console/lib/fleetbase-extensions-generator/index.js)

</details>



## Purpose and Scope

This document details Fleetbase's dual-layer extension system, which enables modular functionality through frontend Ember Engines and backend Laravel packages. The system operates in two phases: a build-time discovery and generation phase that scans `node_modules` for extensions and produces routing configuration, followed by a runtime loading phase that fetches extension metadata from the API and initializes engines. 

For information about the broader frontend architecture, see [Frontend Architecture](2.2). For deployment of extension packages, see [Container Deployment](7.3).

---

## Architecture Overview

Fleetbase implements a parallel extension architecture where frontend functionality is packaged as Ember Engines and backend logic is distributed as Laravel packages. Both layers share a common naming convention and discovery mechanism.

### System Flow Diagram

```mermaid
graph TB
    subgraph "Build Time"
        PackageJSON["package.json files<br/>in node_modules"]
        ExtGen["fleetbase-extensions-generator<br/>Ember Addon"]
        Shims["app/extensions/*.js<br/>Extension Shims"]
        Loaders["app/extensions/index.js<br/>Dynamic Import Loaders"]
        RouterFile["app/router.js<br/>Engine Mount Points"]
        Manifest["public/extensions.json<br/>Extension Manifest"]
    end
    
    subgraph "Runtime"
        InstanceInit["setup-extensions<br/>Instance Initializer"]
        ExtManager["ExtensionManager Service<br/>setupExtensions/waitForBoot"]
        APIEndpoint["API: /extensions<br/>Extension Metadata"]
        UniverseSvc["Universe Service<br/>Extension Registry"]
        Engines["Mounted Ember Engines<br/>FleetOps, Storefront, IAM"]
    end
    
    subgraph "Backend"
        LaravelPkg["Laravel Packages<br/>packages/core-api, fleetops-api"]
        ServiceProvider["Service Providers<br/>Auto-discovery"]
        Routes["API Routes<br/>int/v1 namespace"]
    end
    
    PackageJSON --> ExtGen
    ExtGen --> Shims
    ExtGen --> Loaders
    ExtGen --> RouterFile
    ExtGen --> Manifest
    
    InstanceInit --> ExtManager
    ExtManager --> APIEndpoint
    APIEndpoint --> UniverseSvc
    UniverseSvc --> Engines
    
    Engines -.->|"Calls API"| Routes
    Routes --> LaravelPkg
    LaravelPkg --> ServiceProvider
    
    Manifest -.->|"Published to API"| APIEndpoint
```

**Sources:** [console/lib/fleetbase-extensions-generator/index.js:1-12]() [console/app/instance-initializers/setup-extensions.js:5-10]() [console/app/routes/application.js:81-91]()

The system enforces separation of concerns:
- **Frontend engines** provide UI components, routes, and user interactions.
- **Backend packages** expose API endpoints, business logic, and data models.
- **Extension metadata** bridges the two layers through a shared identifier (package name).

---

## Build-Time Extension Discovery

The `fleetbase-extensions-generator` addon runs during the Ember build process to discover installed extensions and generate necessary integration code.

### Discovery Process

Extensions are identified by scanning `node_modules` for packages that contain specific keywords in their `package.json`:

| Required Keyword | Purpose |
|-----------------|---------|
| `fleetbase-extension` | Identifies the package as a Fleetbase extension |
| `ember-engine` | Indicates the package is an Ember Engine |

**Sources:** [console/lib/fleetbase-extensions-generator/index.js:103-105]()

The scanning process uses `fast-glob` to examine both direct dependencies (`node_modules/*/package.json`) and nested dependencies (`node_modules/*/*/package.json`), ensuring extensions are discovered regardless of package manager hoisting behavior.

```mermaid
graph LR
    Start["Build Start<br/>ember-cli-build.js"] --> ExtGen["fleetbase-extensions-generator<br/>included() hook"]
    ExtGen --> Clean["Clean Old Files<br/>rm -rf app/extensions"]
    Clean --> Scan["Scan node_modules<br/>fast-glob"]
    Scan --> Filter["Filter by Keywords<br/>fleetbase-extension<br/>ember-engine"]
    Filter --> Dedupe["Deduplicate<br/>seenPackages Set"]
    Dedupe --> Generate["Generate 4 Artifacts"]
    
    Generate --> Shims["Extension Shims"]
    Generate --> Loaders["Extension Loaders"]
    Generate --> Router["Router Mounts"]
    Generate --> Manifest["Public Manifest"]
```

**Sources:** [console/lib/fleetbase-extensions-generator/index.js:38-50]() [console/lib/fleetbase-extensions-generator/index.js:83-120]()

### Extension Metadata Structure

Each discovered extension is represented by an object containing specific fields extracted from its `package.json` via the `only()` helper function:

```javascript
{
  name: '@fleetbase/fleetops-engine',
  description: 'Fleet operations management',
  version: '0.2.4',
  fleetbase: {
    route: 'operations',
    mount: 'console'
  },
  keywords: ['fleetbase-extension', 'ember-engine'],
  license: 'AGPL-3.0',
  repository: {...}
}
```

**Sources:** [console/lib/fleetbase-extensions-generator/index.js:113]() [console/lib/fleetbase-extensions-generator/index.js:122-135]()

The `fleetbase` key in `package.json` controls mounting behavior:
- `fleetbase.route`: Custom route path (defaults to package name without `-engine` suffix).
- `fleetbase.mount`: Mounting location (`'console'` for nested under `/console`, `'root'` for top-level).

---

## Generated Artifacts

The build system produces four distinct artifacts that integrate extensions into the Ember application.

### Extension Shims

For each extension with an `addon/extension.js` file, a shim is created in `app/extensions/[mount-path].js`. These shims copy the extension's entry point into the application namespace, enabling dynamic imports.

**File Path Pattern:** `app/extensions/{mountPath}.js`

**Generated Content:**
The generator prepends a standard header to the content of the extension's original `extension.js`.

**Sources:** [console/lib/fleetbase-extensions-generator/index.js:15-36]() [console/lib/fleetbase-extensions-generator/index.js:148-170]()

### Extension Loaders

The `app/extensions/index.js` file exports a mapping of package names to loader functions, enabling lazy loading of extension code. If no extensions are found, an empty loader is generated to satisfy module dependencies and prevent build failures.

**Sources:** [console/lib/fleetbase-extensions-generator/index.js:71-78]() [console/lib/fleetbase-extensions-generator/index.js:172-195]()

### Router Modifications

The addon uses Abstract Syntax Tree (AST) manipulation via `recast` to inject `this.mount()` calls into the router. This happens automatically for each discovered extension during the `generateRouter(extensions)` call.

**Sources:** [console/lib/fleetbase-extensions-generator/index.js:79]()

The generated mount call structure typically looks like:
```javascript
this.mount('@fleetbase/fleetops-engine', {
  as: 'operations',
  path: 'operations'
});
```

### Public Manifest

A `public/extensions.json` file is generated containing metadata about all installed extensions. This file can be used by the backend or deployment scripts to synchronize extension availability.

**Sources:** [console/lib/fleetbase-extensions-generator/index.js:80]()

---

## Runtime Extension Loading

After the build system generates integration code, extensions must be loaded and setup at runtime.

### Instance Initializer Sequence

The `setup-extensions` instance initializer executes after core registries and widgets are initialized.

**Initialization Flow:**

```mermaid
sequenceDiagram
    participant App as "Ember Application"
    participant Init as "setup-extensions<br/>Instance Initializer"
    participant ExtMgr as "ExtensionManager Service"
    participant Universe as "Universe Service"
    
    App->>Init: Initialize instance
    Init->>ExtMgr: setupExtensions(appInstance, universe)
    ExtMgr-->>Init: Setup complete
    Init-->>App: Proceed with boot
```

**Sources:** [console/app/instance-initializers/setup-extensions.js:5-17]() [console/app/instance-initializers/initialize-registries.js:7-20]()

### Boot Synchronization

The `ApplicationRoute` ensures that the application waits for extensions to boot before proceeding with the model hook.

**Sources:** [console/app/routes/application.js:81-85]()

---

## Extension Mounting and Registration

Extensions can mount at different levels in the routing hierarchy. The `getExtensionMountPath` function determines the default mount name by stripping `-engine` from the package name segments.

**Sources:** [console/lib/fleetbase-extensions-generator/index.js:137-146]()

### Console-Mounted Extensions

Most extensions mount under the `/console` route. The `ConsoleRoute` ensures authentication is required for these extensions and executes extension hooks during the route lifecycle.

**Sources:** [console/app/routes/console.js:22-30]() [console/app/routes/console.js:39-42]() [console/app/routes/console.js:49-51]()

---

## Development Workflow

### Hot Reload During Development

In development mode, the extension generator watches extension files for changes using `chokidar` and automatically regenerates integration code:

```mermaid
graph LR
    DevStart["Development Server<br/>included() hook"] --> Watch["watchExtensionFiles()"]
    Watch --> Change["File Change Detected<br/>node_modules/**/extension.js"]
    Change --> Regen["generateExtensionFiles()"]
    Regen --> Rebuild["Ember Rebuild"]
```

**Sources:** [console/lib/fleetbase-extensions-generator/index.js:38-50]()

This enables rapid iteration on extension code without restarting the development server. The generator specifically cleans up the `app/extensions` directory before every generation to ensure no stale files remain.

**Sources:** [console/lib/fleetbase-extensions-generator/index.js:53-58]()

---

## Extension Discovery Algorithm

The complete extension discovery process follows this logic:

```mermaid
graph TB
    Start["generateExtensionFiles()"] --> Clean["fs.rmSync(extensionsDir)"]
    Clean --> GetExts["getExtensions()"]
    GetExts --> Glob["fast-glob scan node_modules"]
    
    Glob --> Loop["For each package.json"]
    Loop --> Check1{"'fleetbase-extension' &<br/>'ember-engine' keywords?"}
    
    Check1 -->|No| Loop
    Check1 -->|Yes| Check2{"Already seen package?"}
    
    Check2 -->|Yes| Loop
    Check2 -->|No| Push["Add to extensions array"]
    
    Push --> Loop
    Loop -->|Done| GenArtifacts["Generate Shims, Loaders,<br/>Router, & Manifest"]
```

**Sources:** [console/lib/fleetbase-extensions-generator/index.js:52-81]() [console/lib/fleetbase-extensions-generator/index.js:83-120]()

---

# Page: Web Server Configuration

# Web Server Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.s3deploy.yml](.s3deploy.yml)
- [Caddyfile](Caddyfile)
- [api/app/Http/Middleware/Authenticate.php](api/app/Http/Middleware/Authenticate.php)
- [api/config/octane.php](api/config/octane.php)
- [console/Dockerfile](console/Dockerfile)
- [console/app/deprecation-workflow.js](console/app/deprecation-workflow.js)
- [console/nginx.conf](console/nginx.conf)
- [docker/httpd/Dockerfile](docker/httpd/Dockerfile)
- [docker/httpd/vhost.conf](docker/httpd/vhost.conf)

</details>



This document describes the web server architecture and configuration for Fleetbase's HTTP layer. It covers the Nginx reverse proxy, Caddy with FrankenPHP application server, and the specialized configuration for the Ember.js frontend console.

---

## Architecture Overview

Fleetbase uses a multi-tier HTTP architecture to separate concerns between the frontend assets and the backend API processing:

1.  **Frontend Nginx (Console)**: Serves the Ember.js single-page application (SPA) and handles client-side routing fallbacks. [console/nginx.conf:1-23]()
2.  **API Reverse Proxy (Nginx)**: Acts as the primary entry point for API requests, providing buffering, compression, and security hardening. [docker/httpd/vhost.conf:1-43]()
3.  **Application Server (Caddy + FrankenPHP)**: A high-performance PHP server running Laravel Octane with persistent worker processes. [Caddyfile:1-15]()

### HTTP Request Flow Architecture

```mermaid
graph TB
    subgraph "External Traffic"
        Client["Client (Browser/Mobile)"]
    end

    subgraph "Frontend Layer (Port 4200)"
        ConsoleNginx["Nginx (Console)<br/>console/nginx.conf"]
        EmberAssets["Ember.js Assets<br/>/usr/share/nginx/html"]
    end

    subgraph "API Gateway Layer (Port 80)"
        ApiNginx["Nginx (API Proxy)<br/>docker/httpd/vhost.conf"]
    end

    subgraph "Application Layer (Port 8000)"
        CaddyServer["Caddy (FrankenPHP)<br/>Caddyfile"]
        LaravelOctane["Laravel Octane<br/>(frankenphp)"]
    end

    Client -->|":4200 /"| ConsoleNginx
    ConsoleNginx --> EmberAssets
    
    Client -->|":80 /api/*"| ApiNginx
    ApiNginx -->|"proxy_pass"| CaddyServer
    CaddyServer -->|"php_server"| LaravelOctane
```

**Sources:**
- [console/nginx.conf:1-23]()
- [docker/httpd/vhost.conf:1-43]()
- [Caddyfile:1-15]()
- [api/config/octane.php:41]()

---

## Frontend Web Server (Console)

The Fleetbase Console is served by a dedicated Nginx instance. It is optimized for an Ember.js SPA, ensuring that deep-linked URLs are correctly routed to `index.html`.

### SPA Routing and Configuration
The console's Nginx configuration includes a specific block for the runtime configuration file `fleetbase.config.json`. This file is served with strict "no-cache" headers to ensure the UI always receives the latest environment-specific settings (like API endpoints) without requiring a rebuild of the container. [console/nginx.conf:10-18]()

| Location | Behavior |
| :--- | :--- |
| `/` | Uses `try_files $uri $uri/ /index.html` to support client-side routing. [console/nginx.conf:5-8]() |
| `/fleetbase.config.json` | Served with `Cache-Control: no-cache`. If missing, returns `{}`. [console/nginx.conf:11-22]() |

**Sources:**
- [console/nginx.conf:1-23]()
- [console/Dockerfile:42-54]()

---

## API Reverse Proxy (Nginx)

The API proxy is defined in `docker/httpd/vhost.conf`. It sits in front of the FrankenPHP application server to handle heavy lifting like Gzip compression and large file uploads.

### Performance and Limits
The proxy is configured to handle large payloads, essential for logistics operations involving document uploads or large batch imports.

- **Max Body Size**: `600M` [docker/httpd/vhost.conf:16]()
- **Timeouts**: All proxy timeouts (connect, send, read) are set to `600s` to prevent premature termination of long-running API requests. [docker/httpd/vhost.conf:9-12]()
- **Gzip**: Enabled for `application/json`, `application/javascript`, and `text/css` with a minimum length of 1100 bytes. [docker/httpd/vhost.conf:23-31]()

### Open File Cache
To improve performance when serving static assets from the API's public directory, Nginx maintains a cache of file descriptors. [docker/httpd/vhost.conf:34-37]()

**Sources:**
- [docker/httpd/vhost.conf:1-43]()
- [docker/httpd/Dockerfile:1-7]()

---

## FrankenPHP & Laravel Octane

Fleetbase utilizes **FrankenPHP** via **Laravel Octane** to serve the API. Unlike traditional PHP-FPM, FrankenPHP keeps the Laravel application in memory between requests.

### Caddyfile Configuration
The `Caddyfile` configures the underlying Caddy server that powers FrankenPHP. It is tuned for high concurrency with `num_threads 24`. [Caddyfile:1-4]()

```mermaid
graph LR
    subgraph "Caddy Engine"
        Caddyfile["Caddyfile"]
        PhpServer["php_server directive"]
    end
    
    subgraph "Laravel Octane"
        OctaneConfig["api/config/octane.php"]
        Workers["FrankenPHP Workers"]
    end

    Caddyfile -->|Configures| PhpServer
    PhpServer -->|Dispatches to| Workers
    Workers -->|Reads| OctaneConfig
```

### Octane Configuration
The `octane.php` config file defines how the application behaves in this persistent state environment.

- **Server Type**: Defaults to `frankenphp`. [api/config/octane.php:41]()
- **Garbage Collection**: Octane is configured to trigger garbage collection when memory usage reaches `50MB` to maintain long-term stability of the worker processes. [api/config/octane.php:210]()
- **Watch Folders**: In development mode, Octane watches directories like `app`, `config`, and `routes` to restart workers on code changes. [api/config/octane.php:186-197]()

**Sources:**
- [Caddyfile:1-15]()
- [api/config/octane.php:26-210]()

---

## Static Asset Deployment (S3)

For production environments where assets are offloaded to S3, the `.s3deploy.yml` file defines the caching and compression strategy for various file types.

| Route Pattern | Cache-Control | Gzip |
| :--- | :--- | :--- |
| `.js`, `.css`, `.svg` | `max-age=600, public` | Yes |
| `.png`, `.jpg` | `max-age=600, public` | No |
| `.html` | `public, max-age=0, must-revalidate` | Yes |

**Sources:**
- [.s3deploy.yml:1-17]()

---

## Summary of Ports and Bindings

| Service | Port | Configuration File | Role |
| :--- | :--- | :--- | :--- |
| **Console UI** | 4200 | `console/nginx.conf` | Serves Ember.js Frontend |
| **API Proxy** | 80 | `docker/httpd/vhost.conf` | External API Gateway |
| **App Server** | 8000 | `Caddyfile` | FrankenPHP/Laravel Octane |

**Sources:**
- [console/nginx.conf:2]()
- [docker/httpd/vhost.conf:2]()
- [Caddyfile:8]()

---

# Page: Real-Time Communication

# Real-Time Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RELEASE.md](RELEASE.md)
- [console/app/app.js](console/app/app.js)
- [console/app/index.html](console/app/index.html)
- [console/app/initializers/load-runtime-config.js](console/app/initializers/load-runtime-config.js)
- [console/app/instance-initializers/apply-router-fix.js](console/app/instance-initializers/apply-router-fix.js)
- [console/app/utils/runtime-config.js](console/app/utils/runtime-config.js)
- [console/config/environment.js](console/config/environment.js)
- [console/ember-cli-build.js](console/ember-cli-build.js)
- [console/public/favicon/site.webmanifest](console/public/favicon/site.webmanifest)
- [console/tests/unit/utils/runtime-config-test.js](console/tests/unit/utils/runtime-config-test.js)
- [docker-compose.yml](docker-compose.yml)
- [docker/Dockerfile](docker/Dockerfile)
- [infra/helm/templates/_helpers.tpl](infra/helm/templates/_helpers.tpl)
- [infra/helm/templates/redis.yaml](infra/helm/templates/redis.yaml)
- [infra/helm/templates/service.yaml](infra/helm/templates/service.yaml)
- [infra/helm/templates/socketcluster.yaml](infra/helm/templates/socketcluster.yaml)

</details>



## Purpose and Scope

This document details the real-time communication infrastructure in Fleetbase, specifically the integration and configuration of SocketCluster for WebSocket-based bidirectional communication between the frontend console and backend services. This covers the WebSocket server deployment, client connection configuration, broadcasting setup, and environment-specific deployment patterns.

For general system architecture context, see [System Architecture](#2). For deployment infrastructure details, see [Kubernetes with Helm](#7.5) and [Container Deployment](#7.3).

---

## Architecture Overview

Fleetbase uses **SocketCluster** as a standalone WebSocket server for real-time communication. SocketCluster operates as an independent service separate from the Laravel API, handling persistent WebSocket connections and message routing between clients and the backend.

### Real-Time Communication Flow

```mermaid
graph TB
    subgraph "Frontend Console [@fleetbase/console]"
        EmberApp["Ember Application [app.js]"]
        SocketConfig["Socket Config [environment.js]"]
        RuntimeConfig["Runtime Config [runtime-config.js]"]
    end
    
    subgraph "SocketCluster Server"
        SCServer["SocketCluster Server [socketcluster/socketcluster]"]
        SCWorkers["SC Worker Processes"]
        SCBrokers["SC Broker Processes"]
    end
    
    subgraph "Backend API [fleetbase-api]"
        LaravelApp["Laravel Application"]
        BroadcastDriver["Broadcasting Driver [BROADCAST_DRIVER=socketcluster]"]
        RedisQueue["Redis Queue [QUEUE_CONNECTION=redis]"]
    end
    
    subgraph "Infrastructure"
        RedisCache["Redis [redis:4-alpine]"]
    end
    
    EmberApp --> RuntimeConfig
    RuntimeConfig --> SocketConfig
    SocketConfig -->|"WebSocket [ws:// or wss://]"| SCServer
    
    SCServer --> SCWorkers
    SCServer --> SCBrokers
    SCWorkers --> RedisCache
    SCBrokers --> RedisCache
    
    LaravelApp --> BroadcastDriver
    BroadcastDriver --> RedisQueue
    RedisQueue --> RedisCache
    
    RedisCache -->|"Pub/Sub"| SCWorkers
    SCWorkers -->|"Push to Clients"| EmberApp
```

**Sources:** [console/config/environment.js:39-44](), [docker-compose.yml:28-40](), [docker/Dockerfile:73](), [infra/helm/templates/socketcluster.yaml:1-36]()

The architecture employs a multi-tier design:
1. **Frontend** establishes persistent WebSocket connections to SocketCluster using configuration derived from environment variables or runtime overrides [console/app/utils/runtime-config.js:12-15]().
2. **SocketCluster** manages connections, channels, and message routing via Redis pub/sub [docker-compose.yml:34-36]().
3. **Backend** publishes events through Laravel's broadcasting system, specifically configured with the `socketcluster` driver [docker/Dockerfile:73]().
4. **Redis** acts as the message broker between the Laravel queue workers and SocketCluster [docker-compose.yml:47-51]().

---

## Frontend Socket Configuration

The Ember console configures SocketCluster connection parameters through environment variables, with support for runtime overrides via `fleetbase.config.json`.

### Environment Configuration Schema

| Configuration Key | Environment Variable | Default Value | Purpose |
|------------------|---------------------|---------------|---------|
| `socket.path` | `SOCKETCLUSTER_PATH` | `/socketcluster/` | WebSocket endpoint path |
| `socket.hostname` | `SOCKETCLUSTER_HOST` | `null` | SocketCluster server hostname |
| `socket.secure` | `SOCKETCLUSTER_SECURE` | `false` | Enable WSS (secure WebSocket) |
| `socket.port` | `SOCKETCLUSTER_PORT` | `38000` | SocketCluster server port |

**Sources:** [console/config/environment.js:39-44]()

### Runtime Configuration Overrides

Fleetbase supports dynamic reconfiguration of socket parameters without rebuilding the frontend assets. The `load-runtime-config` initializer fetches `fleetbase.config.json` before the application boots [console/app/initializers/load-runtime-config.js:20-33]().

The following mapping is used to apply these overrides:
- `SOCKETCLUSTER_PATH` -> `socket.path`
- `SOCKETCLUSTER_HOST` -> `socket.hostname`
- `SOCKETCLUSTER_SECURE` -> `socket.secure`
- `SOCKETCLUSTER_PORT` -> `socket.port`

**Sources:** [console/app/utils/runtime-config.js:9-15](), [console/app/utils/runtime-config.js:34-48]()

---

## SocketCluster Server Deployment

SocketCluster is deployed as a containerized service. The deployment strategy varies by environment, utilizing different port mappings and service discovery mechanisms.

### Docker Compose Configuration (Local Development)

In local development, the `socket` service uses the `socketcluster/socketcluster:v17.4.0` image [docker-compose.yml:28-29]().

```yaml
# From docker-compose.yml
socket:
  image: socketcluster/socketcluster:v17.4.0
  ports:
    - "38000:8000"
  environment:
    SOCKETCLUSTER_WORKERS: 10
    SOCKETCLUSTER_BROKERS: 10
```

- **Internal Port:** 8000
- **External Port:** 38000
- **Default Connection:** `ws://localhost:38000/socketcluster/`

**Sources:** [docker-compose.yml:28-40]()

### Kubernetes Deployment Architecture

In Kubernetes, SocketCluster is deployed with a dedicated Service and Ingress.

```mermaid
graph TB
    subgraph "Service Layer [Service: socketcluster]"
        SCService["Service [port: 80, targetPort: 8000]"]
    end
    
    subgraph "Pod Layer [Deployment: socketcluster]"
        SCDeployment["Deployment [replicas: 1]"]
        SCContainer["Container [socketcluster:v19.1.2]"]
    end
    
    subgraph "Configuration [helm.commonVariables]"
        SCHost["SOCKETCLUSTER_HOST [socketcluster.namespace.svc]"]
        SCPort["SOCKETCLUSTER_PORT [80]"]
    end
    
    SCService -->|"targetPort"| SCContainer
    SCDeployment --> SCContainer
    SCHost -.-> SCContainer
    SCPort -.-> SCContainer
```

**Sources:** [infra/helm/templates/socketcluster.yaml:1-36](), [infra/helm/templates/_helpers.tpl:58-61]()

#### Kubernetes Resource Definitions

**Deployment Specification:**
The Kubernetes deployment uses a newer version of SocketCluster (`v19.1.2`) compared to the local development environment [infra/helm/templates/socketcluster.yaml:17]().

```yaml
# From infra/helm/templates/socketcluster.yaml
containers:
  - name: socketcluster
    image: socketcluster/socketcluster:v19.1.2
    ports:
      - containerPort: 8000
    env:
      - name: SOCKETCLUSTER_PORT
        value: "8000"
```

**Service Specification:**
The service exposes the cluster internal port **80** which maps to the container's **8000** [infra/helm/templates/socketcluster.yaml:32-34]().

---

## Environment Variable Configuration

Application containers receive SocketCluster connection information through common environment variables defined in Helm templates.

### Helm Common Variables Template

```yaml
# From infra/helm/templates/_helpers.tpl
{{- define "helm.commonVariables" -}}
- name: SOCKETCLUSTER_PORT
  value: "80"
- name: SOCKETCLUSTER_HOST
  value: socketcluster.{{ .Release.Namespace }}.svc.cluster.local
{{- end }}
```

**Sources:** [infra/helm/templates/_helpers.tpl:53-62]()

### Backend Integration Variables

The backend API and its supporting services (queue, scheduler) are configured to use SocketCluster for broadcasting via the following environment variables:

- `BROADCAST_DRIVER=socketcluster` [docker/Dockerfile:73]()
- `QUEUE_CONNECTION=redis` [docker/Dockerfile:74]()

In the `docker-compose.yml` environment, the `application` service is explicitly linked to these drivers [docker-compose.yml:94-100]().

---

## Client Connection Initialization

The frontend establishes WebSocket connections during application initialization. The sequence is governed by Ember initializers to ensure configuration is loaded before the socket client attempts to connect.

### Initialization Sequence

1. **`load-runtime-config`**: Runs after internationalization polyfills but before the socket client. It fetches `fleetbase.config.json` and applies it to the application config [console/app/initializers/load-runtime-config.js:35-41]().
2. **`apply-runtime-config`**: Maps the raw JSON keys (e.g., `SOCKETCLUSTER_HOST`) to internal Ember config paths (e.g., `socket.hostname`) [console/app/utils/runtime-config.js:55-66]().
3. **`load-socketcluster-client`**: (Referenced in ordering) Initializes the actual connection using the resolved hostname and port [console/app/initializers/load-runtime-config.js:40]().

**Sources:** [console/app/initializers/load-runtime-config.js:15-41](), [console/app/utils/runtime-config.js:9-18]()

---

## Port Mapping Matrix

| Environment | Container Port | Service/Exposed Port | Client Connection Port | Protocol |
|------------|---------------|---------------------|----------------------|----------|
| **Local Development** | 8000 [docker-compose.yml:33]() | 38000 [docker-compose.yml:33]() | 38000 | `ws://` |
| **Kubernetes (Internal)** | 8000 [socketcluster.yaml:19]() | 80 [socketcluster.yaml:33]() | 80 | `ws://` |
| **Kubernetes (External)** | 8000 | (Ingress) | 443 | `wss://` |

---

## Integration with Infrastructure

### Redis as the Pub/Sub Backbone

SocketCluster relies on Redis for scaling and receiving messages from the Laravel backend. In the `docker-compose.yml` setup, the `socket` service environment is often configured to point to the `cache` service [docker-compose.yml:2-10]().

### Backend Broadcasting Flow

1. **Event Dispatch**: Laravel application dispatches an event.
2. **Queueing**: If the event implements `ShouldBroadcast`, it is pushed to the Redis queue (`QUEUE_CONNECTION=redis`) [docker/Dockerfile:74]().
3. **Processing**: The `events` container (running `php artisan queue:work`) processes the job [docker/Dockerfile:151]().
4. **Broadcasting**: The `socketcluster` broadcast driver sends the message to Redis pub/sub [docker/Dockerfile:73]().
5. **Distribution**: SocketCluster workers pick up the message from Redis and push it to connected clients.

**Sources:** [docker/Dockerfile:71-78](), [docker/Dockerfile:148-151](), [docker-compose.yml:56-74]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RELEASE.md](RELEASE.md)
- [docker-compose.override.yml.example](docker-compose.override.yml.example)
- [docker-compose.yml](docker-compose.yml)
- [docker/Dockerfile](docker/Dockerfile)
- [scripts/docker-install.sh](scripts/docker-install.sh)

</details>



This page provides an overview of the local development environment for Fleetbase, including prerequisites, setup procedures, and the architecture of the development stack. For detailed information on specific aspects, see [Docker Configuration](#3.1), [Configuration Management](#3.2), [Local Installation](#3.3), and [Development Tools and Build System](#3.4).

## Purpose and Scope

This document covers the complete local development environment setup for Fleetbase, including:

- System prerequisites and tooling requirements
- Docker Compose service architecture
- Environment configuration structure
- Development vs production setup differences
- Port mappings and service access points

This page focuses on the **initial setup and architecture** of the development environment. For deployment to staging or production environments, see [Deployment](#7).

Sources: [README.md:98-124](), [scripts/docker-install.sh:1-170]()

---

## Prerequisites

Fleetbase requires the following tools to be installed on your development machine:

| Tool | Minimum Version | Purpose |
|------|----------------|---------|
| **Docker** | Latest stable | Container runtime for all services |
| **Docker Compose** | v2 | Multi-container orchestration |
| **Node.js** | v14+ | Frontend console build system |
| **Git** | Any | Version control |
| **OpenSSL** | Any | Application key generation |

### Backend Dependencies

The core API is built with PHP 8.2 and runs on the FrankenPHP server as specified in the Docker configuration [docker/Dockerfile:3-26](). It requires several extensions for logistics operations, including GEOS for spatial geometry [docker/Dockerfile:28-50]().

### Frontend Dependencies

The console application requires Node.js for its build system. The development environment globally installs `pnpm` and `ember-cli` to manage frontend builds [docker/Dockerfile:58]().

Sources: [README.md:102-105](), [docker/Dockerfile:3-58](), [scripts/docker-install.sh:48-61]()

---

## Quick Start

The fastest way to get Fleetbase running locally is via the Fleetbase CLI or the provided installation script:

```bash
git clone git@github.com:fleetbase/fleetbase.git
cd fleetbase && ./scripts/docker-install.sh
```

The script will prompt for:
1. **Host binding** (default: `localhost`) [scripts/docker-install.sh:87-88]()
2. **Environment type** (development or production) [scripts/docker-install.sh:91-98]()
3. **Database Configuration** (Internal Docker MySQL or External) [scripts/docker-install.sh:130-135]()

After installation completes, access:
- **Console**: `http://localhost:4200`
- **API**: `http://localhost:8000`

Sources: [README.md:107-124](), [scripts/docker-install.sh:80-158]()

---

## Docker Compose Service Architecture

The development environment consists of multiple interconnected services orchestrated via Docker Compose. The following diagram illustrates the service dependencies and port mappings:

```mermaid
graph TB
    subgraph "Frontend Services"
        Console["console<br/>Port 4200<br/>Ember.js App"]
        HTTPD["httpd<br/>Port 8000<br/>Nginx/Caddy Proxy"]
    end
    
    subgraph "Backend Services"
        App["application<br/>FrankenPHP/Octane<br/>Internal: 8000"]
        Scheduler["scheduler<br/>go-crond<br/>No exposed port"]
        Queue["queue<br/>php artisan queue:work<br/>No exposed port"]
    end
    
    subgraph "Infrastructure Services"
        Redis["cache<br/>Redis 4-alpine"]
        MySQL["database<br/>Port 3306<br/>MySQL 8.0"]
        Socket["socket<br/>Port 38000<br/>SocketCluster v17.4.0"]
    end
    
    Console -->|API Requests| HTTPD
    Console -->|WebSocket| Socket
    HTTPD -->|Proxy| App
    
    App -->|Queue Jobs| Redis
    App -->|Persistent Data| MySQL
    App -->|Cache| Redis
    
    Queue -->|Read Jobs| Redis
    Queue -->|Write Results| MySQL
    
    Scheduler -->|Scheduled Tasks| MySQL
    
    Socket -->|Pub/Sub| Redis
```

Sources: [docker-compose.yml:1-119]()

### Service Details

| Service | Image / Build Context | Purpose |
|---------|-----------------------|---------|
| **console** | `./console` | Frontend Ember.js application [docker-compose.yml:76-85]() |
| **httpd** | `./docker/httpd` | Reverse proxy for the API [docker-compose.yml:112-119]() |
| **application** | `fleetbase-api:latest` | Main Laravel API running on FrankenPHP [docker-compose.yml:87-110]() |
| **scheduler** | `fleetbase-api:latest` | Cron runner for Laravel scheduled tasks [docker-compose.yml:41-54]() |
| **queue** | `fleetbase-api:latest` | Background job processor [docker-compose.yml:56-74]() |
| **cache** | `redis:4-alpine` | Cache and queue driver [docker-compose.yml:2-9]() |
| **database** | `mysql:8.0-oracle` | Primary SQL database [docker-compose.yml:11-26]() |
| **socket** | `socketcluster/socketcluster` | Real-time communication server [docker-compose.yml:28-39]() |

Sources: [docker-compose.yml:1-119]()

---

## Development Architecture: Code Entity Mapping

The following diagram maps the Docker services to their corresponding code entry points and configuration files:

```mermaid
graph TB
    subgraph "Console Service"
        ConsoleApp["console/app/"]
        FleetbaseConfig["console/fleetbase.config.json"]
    end
    
    subgraph "Application Service"
        OctaneCmd["php artisan octane:frankenphp<br/>--watch"]
        Caddyfile["/fleetbase/Caddyfile"]
        LaravelApp["/fleetbase/api"]
        EnvFile["api/.env"]
        DeployScript["api/deploy.sh"]
    end
    
    subgraph "Scheduler Service"
        CrondCmd["go-crond --verbose<br/>root:./crontab"]
        CrontabFile["docker/crontab"]
    end
    
    subgraph "Queue Service"
        QueueCmd["php artisan queue:work"]
    end
    
    subgraph "Configuration Files"
        DockerCompose["docker-compose.yml"]
        DockerOverride["docker-compose.override.yml"]
        InstallScript["scripts/docker-install.sh"]
    end
    
    InstallScript -->|"Generates secrets"| DockerOverride
    InstallScript -->|"Configures"| FleetbaseConfig
    
    DockerCompose -->|"Starts"| OctaneCmd
    DockerCompose -->|"Starts"| CrondCmd
    DockerCompose -->|"Starts"| QueueCmd
    
    OctaneCmd --> Caddyfile
    OctaneCmd --> LaravelApp
    LaravelApp --> EnvFile
    LaravelApp --> DeployScript
    
    CrondCmd --> CrontabFile
```

Sources: [docker/Dockerfile:134-172](), [docker-compose.yml:87-110](), [scripts/docker-install.sh:28-36]()

### Key Configuration Files

| File Path | Service | Purpose |
|-----------|---------|---------|
| `console/fleetbase.config.json` | console | Runtime API and WebSocket configuration [docker-compose.yml:85]() |
| `api/.env` | application | Laravel environment variables [docker-compose.yml:90]() |
| `docker-compose.override.yml` | all | Local environment customizations [docker-compose.override.yml.example:1-25]() |
| `docker/crontab` | scheduler | Scheduled task definitions [docker/Dockerfile:135]() |
| `api/deploy.sh` | application | Post-deployment migration and setup script [docker/Dockerfile:131]() |

Sources: [docker-compose.yml:85-90](), [docker/Dockerfile:131-135](), [docker-compose.override.yml.example:1-25]()

---

## Environment Configuration Flow

The installation script `docker-install.sh` orchestrates the configuration of both frontend and backend services by generating secrets and setting environment variables:

```mermaid
sequenceDiagram
    participant Script as docker-install.sh
    participant Override as docker-compose.override.yml
    participant App as application container
    
    Script->>Script: Prompt for HOST and ENVIRONMENT
    Script->>Script: gen_secret() for DB and App Keys
    
    Script->>Override: Write database credentials
    Script->>Override: Set CONSOLE_HOST and APP_DEBUG
    
    Script->>App: docker compose up -d
    Script->>App: Wait for Database Healthcheck
    Script->>App: Execute api/deploy.sh
```

Sources: [scripts/docker-install.sh:28-158]()

### Generated Configuration

The `docker-install.sh` script generates secure credentials for the internal database and application keys [scripts/docker-install.sh:152-158](). It also allows overriding service settings via `docker-compose.override.yml` for things like `SOCKETCLUSTER_OPTIONS` to handle CORS in development [docker-compose.override.yml.example:19-25]().

---

## Development vs Production Mode

The `docker/Dockerfile` provides specific stages for development that include features like file watching:

| Aspect | Development (`app-dev`) | Production (`app`) |
|--------|-----------------------|-------------------|
| **Entrypoint** | `docker-php-entrypoint` [docker/Dockerfile:160]() | `/sbin/ssm-parent` [docker/Dockerfile:170]() |
| **Command** | `php artisan octane:frankenphp --watch` [docker/Dockerfile:161]() | `php artisan octane:frankenphp` [docker/Dockerfile:171]() |
| **Hot Reload** | Enabled via `--watch` | Disabled |
| **Config Source** | Local `.env` and environment vars | AWS SSM (via `ssm-parent`) |

Sources: [docker/Dockerfile:158-172]()

---

## PHP Extension: GEOS Compilation

The development environment includes a custom compilation of the `php-geos` extension, which is critical for spatial logistics operations [docker/Dockerfile:28-50](). This is compiled from source within the Docker build process to ensure compatibility with the PHP 8.2 base image.

Sources: [docker/Dockerfile:28-50]()

---

## Next Steps

For detailed information on specific aspects of the development environment:

- **[Docker Configuration](#3.1)**: Deep dive into docker-compose.yml and multi-stage Dockerfile builds
- **[Configuration Management](#3.2)**: Environment variables and runtime configuration system
- **[Local Installation](#3.3)**: Step-by-step guide to installing Fleetbase locally
- **[Development Tools and Build System](#3.4)**: Ember CLI build process and development tooling

For deployment to production environments, see [Deployment](#7).

---

# Page: Docker Configuration

# Docker Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [RELEASE.md](RELEASE.md)
- [api/app/Http/Middleware/Authenticate.php](api/app/Http/Middleware/Authenticate.php)
- [docker-compose.yml](docker-compose.yml)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/crontab](docker/crontab)
- [docker/httpd/Dockerfile](docker/httpd/Dockerfile)
- [docker/httpd/vhost.conf](docker/httpd/vhost.conf)

</details>



This document describes the Docker containerization strategy for Fleetbase, including multi-stage Dockerfile builds, service orchestration via Docker Compose, and the Docker buildx bake system used for CI/CD.

---

## Overview

Fleetbase uses Docker for local development and production deployments. The containerization strategy consists of:

- **Multi-stage Dockerfile** at [docker/Dockerfile:1-172]() producing four service variants (`app`, `scheduler`, `events`, `app-dev`).
- **Docker Compose orchestration** at [docker-compose.yml:1-120]() defining eight services for local development.
- **Nginx Reverse Proxy** at [docker/httpd/vhost.conf:1-43]() for handling traffic to the FrankenPHP application server.

---

## Multi-Stage Dockerfile Architecture

### Base Image and Extensions

The Dockerfile uses `dunglas/frankenphp:1.11-php8.2-bookworm` as the base image [docker/Dockerfile:3](), providing FrankenPHP with PHP 8.2.

**Diagram: Build Process and Stage Inheritance**

```mermaid
graph TB
    base["base stage<br/>(dunglas/frankenphp:1.11-php8.2-bookworm)"]
    
    subgraph "Core Installation"
        sys["apt-get install<br/>git, nodejs, npm, uuid-runtime"]
        ext["install-php-extensions<br/>pdo_mysql, redis, gd, bcmath, etc."]
        geos["Compile GEOS<br/>libgeos-dev + autogen.sh"]
        node["npm install -g<br/>pnpm, ember-cli, chokidar"]
    end
    
    subgraph "App Setup"
        uuid["uuidgen > .fleetbase-id"]
        comp["composer install<br/>--no-dev --optimize-autoloader"]
        logs["mkdir storage/logs"]
    end

    scheduler["scheduler stage<br/>CMD: go-crond"]
    events["events stage<br/>CMD: artisan queue:work"]
    app_dev["app-dev stage<br/>CMD: octane:frankenphp --watch"]
    app_prod["app stage<br/>ENTRYPOINT: ssm-parent"]

    base --> sys
    sys --> ext
    ext --> geos
    geos --> node
    node --> uuid
    uuid --> comp
    comp --> logs
    
    logs --> scheduler
    logs --> events
    logs --> app_dev
    logs --> app_prod
```

**Sources:** [docker/Dockerfile:1-172]()

### PHP Extensions and Spatial Support

The base stage installs critical extensions via `install-php-extensions` [docker/Dockerfile:11-26](). Notably, GEOS (Geometry Engine, Open Source) is required for spatial operations in FleetOps and is compiled manually:

1. Installs build dependencies like `libgeos-dev` [docker/Dockerfile:29-37]().
2. Downloads `php-geos` source from GitHub [docker/Dockerfile:40-41]().
3. Runs `./autogen.sh`, `./configure`, and `make` [docker/Dockerfile:45-47]().
4. Enables the extension via `docker-php-ext-enable geos` [docker/Dockerfile:48]().

**Sources:** [docker/Dockerfile:11-50]()

### Build Stages and Variants

The Dockerfile defines specific stages to optimize for different environments:

| Stage | Name | Entry Point | Command | Purpose |
|-------|------|-------------|---------|---------|
| `scheduler-dev` | [docker/Dockerfile:139-142]() | `[]` | `go-crond --verbose root:./crontab` | Local cron execution |
| `scheduler` | [docker/Dockerfile:144-147]() | `ssm-parent` | `go-crond --verbose root:./crontab` | Production cron with AWS SSM |
| `events-dev` | [docker/Dockerfile:154-157]() | `[]` | `php artisan queue:work` | Local queue worker |
| `events` | [docker/Dockerfile:149-152]() | `ssm-parent` | `php artisan queue:work` | Production queue worker |
| `app-dev` | [docker/Dockerfile:159-162]() | `docker-php-entrypoint` | `octane:frankenphp --watch` | Dev server with hot-reload |
| `app` | [docker/Dockerfile:169-172]() | `ssm-parent` | `octane:frankenphp` | Production application server |

**Sources:** [docker/Dockerfile:139-172]()

---

## Docker Compose Service Orchestration

### Service Dependency Graph

The `docker-compose.yml` file defines the local development stack.

**Diagram: Local Service Connectivity**

```mermaid
graph LR
    subgraph "Infrastructure"
        db["database<br/>(mysql:8.0-oracle)"]
        redis["cache<br/>(redis:4-alpine)"]
        sc["socket<br/>(socketcluster:v17.4.0)"]
    end

    subgraph "Backend Services"
        app["application<br/>(fleetbase-api)"]
        q["queue<br/>(artisan queue:work)"]
        cron["scheduler<br/>(go-crond)"]
    end

    subgraph "Frontend & Proxy"
        ui["console<br/>(ember-cli)"]
        nginx["httpd<br/>(nginx:stable-alpine)"]
    end

    nginx -- "proxy_pass" --> app
    app -- "mysql://" --> db
    app -- "tcp://" --> redis
    app -- "broadcast" --> sc
    q -- "depends_on" --> redis
    cron -- "depends_on" --> db
```

**Sources:** [docker-compose.yml:1-120]()

### Key Service Definitions

#### Database and Cache
- **database**: Uses `mysql:8.0-oracle` [docker-compose.yml:12](). It mounts `./docker/database/` to `/docker-entrypoint-initdb.d/` [docker-compose.yml:17]() for automatic schema initialization.
- **cache**: Uses `redis:4-alpine` [docker-compose.yml:3](). It acts as both the application cache and the queue driver [docker-compose.yml:47-48]().

#### Application and Workers
- **application**: The main Laravel service [docker-compose.yml:87](). It mounts `./api/.env` for local configuration [docker-compose.yml:90](). It relies on `BROADCAST_DRIVER: socketcluster` for real-time features [docker-compose.yml:100]().
- **queue**: Runs `php artisan queue:work` [docker-compose.yml:58](). It has a healthcheck that monitors the queue status via artisan [docker-compose.yml:60-64]().
- **scheduler**: Runs `go-crond` to execute the Laravel task scheduler defined in the `crontab` file [docker/crontab:1]().

#### Frontend and Web Server
- **console**: Builds the Ember.js application [docker-compose.yml:76-81]().
- **httpd**: A custom Nginx build [docker/httpd/Dockerfile:2]() that acts as a reverse proxy. It uses a template `vhost.conf` [docker/httpd/vhost.conf:1-43]() to forward traffic to the `application` service on port 8000 [docker/httpd/vhost.conf:41]().

**Sources:** [docker-compose.yml:1-120](), [docker/crontab:1](), [docker/httpd/vhost.conf:1-43]()

---

## Configuration and Initialization

### Environment Variable Mapping

The services communicate using internal Docker network hostnames.

| Code Entity | Variable | Value in Compose | Source |
| :--- | :--- | :--- | :--- |
| Laravel DB Connection | `DATABASE_URL` | `mysql://root@database/fleetbase` | [docker-compose.yml:93]() |
| Laravel Redis Connection | `REDIS_URL` | `tcp://cache` | [docker-compose.yml:98]() |
| Laravel Cache Path | `CACHE_PATH` | `/fleetbase/api/storage/framework/cache` | [docker-compose.yml:96]() |
| Nginx Proxy Target | `NGINX_APPLICATION_HOSTNAME` | `application` | [docker/httpd/Dockerfile:4]() |

### Instance Identification

During the Docker build, a unique instance ID is generated:
1. `uuidgen` creates a unique ID stored in `/fleetbase/api/.fleetbase-id` [docker/Dockerfile:94]().
2. This ID is exported as `FLEETBASE_INSTANCE_ID` in `/etc/environment` [docker/Dockerfile:97-98]().

### Web Server Optimization

The Nginx configuration in `vhost.conf` includes several performance and security tweaks:
- **Security**: `server_tokens off` to hide Nginx version [docker/httpd/vhost.conf:6]().
- **Uploads**: `client_max_body_size 600M` to match PHP settings [docker/httpd/vhost.conf:16]().
- **Compression**: Gzip is enabled for `application/javascript`, `application/json`, and `text/css` [docker/httpd/vhost.conf:23-31]().
- **Proxy Timeouts**: Set to 600 seconds to accommodate long-running API requests [docker/httpd/vhost.conf:9-12]().

**Sources:** [docker/Dockerfile:94-98](), [docker/httpd/vhost.conf:1-43](), [docker-compose.yml:87-111]()

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/.ssm-parent.yaml](api/.ssm-parent.yaml)
- [api/config/broadcasting.php](api/config/broadcasting.php)
- [api/config/cache.php](api/config/cache.php)
- [api/config/filesystems.php](api/config/filesystems.php)
- [api/config/mail.php](api/config/mail.php)
- [console/app/app.js](console/app/app.js)
- [console/app/index.html](console/app/index.html)
- [console/app/initializers/load-runtime-config.js](console/app/initializers/load-runtime-config.js)
- [console/app/instance-initializers/apply-router-fix.js](console/app/instance-initializers/apply-router-fix.js)
- [console/app/utils/runtime-config.js](console/app/utils/runtime-config.js)
- [console/config/environment.js](console/config/environment.js)
- [console/config/icons.js](console/config/icons.js)
- [console/config/utils/as-array.js](console/config/utils/as-array.js)
- [console/ember-cli-build.js](console/ember-cli-build.js)
- [console/environments/.env.development](console/environments/.env.development)
- [console/environments/.env.production](console/environments/.env.production)
- [console/public/favicon/site.webmanifest](console/public/favicon/site.webmanifest)
- [console/tests/unit/utils/runtime-config-test.js](console/tests/unit/utils/runtime-config-test.js)

</details>



## Purpose and Scope

This document details the configuration management system used throughout Fleetbase, including frontend runtime configuration, backend environment variables, service-specific settings, and infrastructure configuration. The system employs a multi-layered approach with build-time configuration, runtime configuration loading, and environment-specific overrides.

For information about deploying with these configurations, see [7.3 Container Deployment]() and [7.4 Cloud Deployment (AWS)](). For Docker service orchestration, see [3.1 Docker Configuration]().

---

## Configuration Architecture Overview

Fleetbase implements a three-tier configuration system that operates across frontend, backend, and infrastructure layers.

```mermaid
graph TB
    subgraph "Frontend Configuration [console/]"
        BuildConfig["environment.js<br/>Build-time Config"]
        RuntimeConfig["fleetbase.config.json<br/>Runtime Config"]
        RuntimeUtils["utils/runtime-config.js<br/>Mapping & Coercion"]
    end
    
    subgraph "Backend Configuration [api/]"
        DotEnv[".env<br/>Environment Variables"]
        LaravelConfigs["config/*.php<br/>Service Configs"]
        OctaneConfig["config/octane.php<br/>Octane Settings"]
    end
    
    subgraph "Infrastructure Configuration"
        DockerOverride["docker-compose.override.yml<br/>Container Env Vars"]
        Caddyfile["Caddyfile<br/>Web Server Config"]
    end
    
    RuntimeUtils -- "maps to" --> BuildConfig
    BuildConfig -- "serves" --> RuntimeConfig
    
    DockerOverride -- "populates" --> DotEnv
    DockerOverride -- "configures" --> Caddyfile
    
    DotEnv -- "consumed by" --> LaravelConfigs
    DotEnv -- "consumed by" --> OctaneConfig
```

**Sources:** [console/config/environment.js:1-108](), [console/app/utils/runtime-config.js:1-190](), [api/config/filesystems.php:1-80](), [api/config/mail.php:1-140]()

---

## Frontend Configuration System

The Ember.js console employs a dual-configuration strategy: build-time configuration via `environment.js` and runtime configuration via `fleetbase.config.json`.

### Build-Time Configuration

The primary configuration file `console/config/environment.js` defines application settings that are compiled into the JavaScript bundle at build time [console/config/environment.js:9-80]().

**Configuration Structure:**

| Section | Key Variables | Purpose |
|---------|--------------|---------|
| `APP` | `autoboot`, `extensions`, `disableRuntimeConfig` | Application bootstrap settings [console/config/environment.js:23-27]() |
| `API` | `host`, `namespace` | Backend API endpoint configuration [console/config/environment.js:29-32]() |
| `osrm` | `host` | OSRM routing service endpoint [console/config/environment.js:34-37]() |
| `socket` | `hostname`, `port`, `secure`, `path` | SocketCluster WebSocket configuration [console/config/environment.js:39-44]() |
| `defaultValues` | `categoryImage`, `userImage`, etc. | Fallback assets for entities [console/config/environment.js:50-64]() |

**Sources:** [console/config/environment.js:9-80]()

### Runtime Configuration System

The runtime configuration system allows environment-specific configuration (like API endpoints) to be modified without rebuilding the application. This is handled by the `load-runtime-config` initializer [console/app/initializers/load-runtime-config.js:15-33]().

```mermaid
graph TD
    A["Application Start"] --> B["load-runtime-config Initializer"]
    B --> C["application.deferReadiness()"]
    C --> D{"is disableRuntimeConfig true?"}
    D -- "No" --> E["fetch('/fleetbase.config.json')"]
    E --> F["applyRuntimeConfig()"]
    F --> G["coerceValue()"]
    G --> H["set(config, path, value)"]
    H --> I["application.advanceReadiness()"]
    D -- "Yes" --> I
```

**Implementation Details:**
- **Mapping**: The `RUNTIME_CONFIG_MAP` in `runtime-config.js` maps external JSON keys (e.g., `API_HOST`) to internal Ember config paths (e.g., `API.host`) [console/app/utils/runtime-config.js:9-18]().
- **Coercion**: The `coerceValue` function ensures types are correct, such as parsing `SOCKETCLUSTER_PORT` as an integer or converting `EXTENSIONS` to an array [console/app/utils/runtime-config.js:34-48]().
- **Caching**: In production, the config is cached in `localStorage` for 1 hour to reduce HTTP requests [console/app/utils/runtime-config.js:140-165]().
- **Build Integration**: During `ember-cli-build.js`, the file `fleetbase.config.json` is excluded from fingerprinting so it can be replaced at runtime [console/ember-cli-build.js:15-16]().

**Sources:** [console/app/initializers/load-runtime-config.js:15-41](), [console/app/utils/runtime-config.js:9-190](), [console/ember-cli-build.js:10-48]()

---

## Backend Configuration System

The Laravel backend uses standard `.env` patterns but is optimized for the Fleetbase modular architecture.

### Filesystem and Storage
The backend supports multiple storage drivers, primarily configured via `api/config/filesystems.php`. It defaults to the `public` disk but supports `s3` and `gcs` (Google Cloud Storage) [api/config/filesystems.php:16-63]().

**Sources:** [api/config/filesystems.php:1-80]()

### Mail Configuration
Fleetbase supports a wide array of mail transports including `smtp`, `ses`, `mailgun`, `postmark`, and `microsoft-graph` [api/config/mail.php:36-102]().

| Transport | Required Env Vars |
|-----------|-------------------|
| `ses` | `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_DEFAULT_REGION` [api/config/mail.php:48-53]() |
| `smtp` | `MAIL_HOST`, `MAIL_PORT`, `MAIL_USERNAME`, `MAIL_PASSWORD` [api/config/mail.php:37-46]() |
| `microsoft-graph` | `MICROSOFT_GRAPH_CLIENT_ID`, `MICROSOFT_GRAPH_TENANT_ID` [api/config/mail.php:69-79]() |

**Sources:** [api/config/mail.php:1-140]()

---

## Environment Variable Reference

### Console (Frontend)
These variables are typically defined in `console/environments/.env.[development|production]` or passed to the build process.

| Variable | Default (Dev) | Internal Path |
|----------|---------------|---------------|
| `API_HOST` | `http://localhost:8000` | `API.host` [console/config/environment.js:30]() |
| `API_NAMESPACE` | `int/v1` | `API.namespace` [console/config/environment.js:31]() |
| `SOCKETCLUSTER_HOST` | `localhost` | `socket.hostname` [console/config/environment.js:41]() |
| `SOCKETCLUSTER_PORT` | `38000` | `socket.port` [console/config/environment.js:43]() |
| `OSRM_HOST` | `https://router.project-osrm.org` | `osrm.host` [console/config/environment.js:35]() |

**Sources:** [console/environments/.env.development:1-7](), [console/config/environment.js:29-44]()

### API (Backend)
Common variables found in `api/config/*.php`.

| Variable | Purpose | Default |
|----------|---------|---------|
| `FILESYSTEM_DRIVER` | Default storage disk | `public` [api/config/filesystems.php:16]() |
| `MAIL_MAILER` | Default mail driver | `ses` [api/config/mail.php:16]() |
| `AWS_BUCKET` | S3/GCS bucket name | N/A [api/config/filesystems.php:49]() |
| `GOOGLE_CLOUD_PROJECT_ID` | GCS Project ID | `your-project-id` [api/config/filesystems.php:56]() |

**Sources:** [api/config/filesystems.php:1-63](), [api/config/mail.php:1-102]()

---

## Configuration Loading Flow

The initialization sequence for the Console application ensures that configuration is fully resolved before the UI renders.

```mermaid
sequenceDiagram
    participant Browser
    participant App as App (app.js)
    participant Init as load-runtime-config
    participant Utils as runtime-config.js
    participant Server as fleetbase.config.json

    Browser->>App: Load Application
    App->>Init: initialize()
    Init->>App: application.deferReadiness()
    Init->>Utils: loadRuntimeConfig()
    Utils->>Server: GET /fleetbase.config.json
    Server-->>Utils: JSON Config Data
    Utils->>Utils: applyRuntimeConfig(data)
    Note over Utils: set(config, 'API.host', data.API_HOST)
    Utils-->>Init: Done
    Init->>App: application.advanceReadiness()
    App->>Browser: Render UI with correct API_HOST
```

**Sources:** [console/app/app.js:15-16](), [console/app/initializers/load-runtime-config.js:15-33](), [console/app/utils/runtime-config.js:151-189]()

---

# Page: Local Installation

# Local Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [api/deploy.sh](api/deploy.sh)
- [docker-compose.override.yml.example](docker-compose.override.yml.example)
- [scripts/docker-install.sh](scripts/docker-install.sh)

</details>



This page provides a detailed technical guide for installing Fleetbase on a local development or production environment. The installation process primarily utilizes a specialized interactive script, `docker-install.sh`, which orchestrates Docker and Docker Compose to ensure environment parity.

---

## Prerequisites

Before executing the installation script, verify that the host system meets these requirements:

| Requirement | Minimum Version | Purpose |
|-------------|----------------|---------|
| Docker | 20.10+ | Container runtime for all services |
| Docker Compose | v2.0+ | Multi-container orchestration (required by script) |
| Git | 2.0+ | Repository cloning |
| OpenSSL | 1.1+ | Generation of `APP_KEY` and random secrets |
| Node.js | v14+ | Required if using the `@fleetbase/cli` wrapper |

**Port Availability Check:**
The installer checks for the following default ports. If occupied, a warning is issued, though the script does not block execution:
- `8000`: API (FrankenPHP/Octane)
- `4200`: Console (Ember.js)
- `3306`: MySQL Database
- `38000`: SocketCluster (WebSockets)

Sources: [scripts/docker-install.sh:47-75](), [README.md:102-106]()

---

## Automated Installation Flow

Fleetbase provides two primary paths for automated installation: the global CLI and the direct repository script.

### 1. Quick Install via CLI
```bash
npm install -g @fleetbase/cli
flb install-fleetbase
```

### 2. Direct Script Execution
```bash
git clone git@github.com:fleetbase/fleetbase.git  
cd fleetbase && ./scripts/docker-install.sh
```

### Installation Implementation Logic

The `docker-install.sh` script follows a structured execution path to prepare the environment:

```mermaid
flowchart TD
    Start["Start ./scripts/docker-install.sh"] --> PreFlight["Pre-flight Checks<br/>(docker, git, openssl, ports)"]
    PreFlight --> CoreConf["Core Configuration<br/>(Host, Env, App Name)"]
    
    CoreConf --> DBConf{"Database Mode?"}
    DBConf -- "Internal" --> GenCreds["Generate Secure Random<br/>DB_PASSWORD & DB_ROOT_PASSWORD"]
    DBConf -- "External" --> UserInput["Prompt for Host, Port,<br/>User, Pass, Name"]
    
    GenCreds --> MailConf["Mail Configuration<br/>(SMTP, Mailgun, SES, etc.)"]
    UserInput --> MailConf
    
    MailConf --> GenFiles["Generate Config Files<br/>docker-compose.override.yml<br/>console/fleetbase.config.json"]
    
    GenFiles --> ComposeUp["docker compose up -d"]
    ComposeUp --> WaitDB["Wait for DB Readiness<br/>(Healthcheck or mysqladmin ping)"]
    
    WaitDB --> RunDeploy["Execute api/deploy.sh<br/>(Migrations, Seeds, Registry)"]
    RunDeploy --> Success["Installation Complete"]
```

Sources: [scripts/docker-install.sh:42-170](), [README.md:107-124]()

---

## Configuration State Management

The installation script generates two primary artifacts that define the system's runtime state.

### 1. `docker-compose.override.yml`
This file injects environment variables into the `application` and `socket` services. The script uses `gen_secret` [scripts/docker-install.sh:28]() to create unique credentials for every installation.

Key variables injected:
- `APP_KEY`: Laravel encryption key.
- `DATABASE_URL`: Formatted as `mysql://user:pass@host:port/db`.
- `CONSOLE_HOST`: The URL where the frontend is accessible.
- `MAIL_*`: SMTP or API credentials for mail delivery.

### 2. `console/fleetbase.config.json`
This file is consumed by the Ember.js frontend at runtime to locate backend services.
- `API_HOST`: Points to the FrankenPHP server (default `:8000`).
- `SOCKETCLUSTER_HOST`: Points to the WebSocket server.
- `SOCKETCLUSTER_SECURE`: Boolean flag determined by the `ENVIRONMENT` choice (Production = true).

Sources: [scripts/docker-install.sh:172-242](), [docker-compose.override.yml.example:1-25]()

---

## Data Flow: Post-Install Initialization

Once containers are "Up", the script triggers `api/deploy.sh` inside the `application` container to transition the database from empty to operational.

```mermaid
sequenceDiagram
    participant Script as docker-install.sh
    participant App as Application Container
    participant DB as MySQL Container
    participant Reg as Fleetbase Registry

    Script->>App: docker compose exec application ./deploy.sh
    Note over App: Start api/deploy.sh
    App->>DB: php artisan mysql:createdb
    App->>DB: php artisan migrate --force
    App->>DB: php artisan fleetbase:seed
    App->>DB: php artisan fleetbase:create-permissions
    App->>Reg: php artisan registry:init
    Note over App: Clear & Optimize Caches
    App-->>Script: Exit 0 (Success)
```

**Key Deployment Tasks:**
- **`mysql:createdb`**: Ensures the target database exists [api/deploy.sh:7]().
- **`fleetbase:seed`**: Populates essential system data [api/deploy.sh:16]().
- **`registry:init`**: Connects the local instance to the Fleetbase extension registry [api/deploy.sh:36]().

Sources: [api/deploy.sh:1-40](), [scripts/docker-install.sh:244-255]()

---

## Docker Service Architecture

The local installation orchestrates several specialized containers defined in the root `docker-compose.yml`.

| Service | Image/Dockerfile Target | Role |
|---------|-------------------------|------|
| `application` | `app-dev` / `app` | FrankenPHP server running Laravel Octane |
| `console` | `console` | Nginx serving the Ember.js SPA |
| `socket` | `socketcluster` | Node.js based real-time message broker |
| `database` | `mysql:8.0` | Primary relational data store |
| `redis` | `redis:alpine` | Cache and Queue driver |
| `scheduler` | `scheduler` | `go-crond` for Laravel scheduled tasks |
| `events` | `events` | Laravel Queue worker (`queue:work`) |

**Container Communication:**
The `application` service connects to `database` and `redis` using the service names as hostnames within the Docker network. The `DATABASE_URL` is constructed as `mysql://${DB_USERNAME}:${DB_PASSWORD}@database/${DB_DATABASE}` [scripts/docker-install.sh:156]().

Sources: [scripts/docker-install.sh:152-158](), [README.md:126-135]()

---

## Verification and Access

After the script finishes, the environment is accessible at:

1.  **Fleetbase Console**: `http://${HOST}:4200`
2.  **API Entry Point**: `http://${HOST}:8000`
3.  **API Health Check**: `http://${HOST}:8000/api/_info`

### Common Post-Install Commands

**Viewing Logs:**
```bash
docker compose logs -f application
```

**Restarting Octane (FrankenPHP):**
```bash
docker compose exec application php artisan octane:reload
```

**Running Manual Migrations:**
```bash
docker compose exec application php artisan migrate
```

Sources: [README.md:126-135](), [api/deploy.sh:38-39]()

---

# Page: Development Tools and Build System

# Development Tools and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/.ember-cli](console/.ember-cli)
- [console/.eslintignore](console/.eslintignore)
- [console/.eslintrc.js](console/.eslintrc.js)
- [console/.github/workflows/ci.yml](console/.github/workflows/ci.yml)
- [console/.gitignore](console/.gitignore)
- [console/.prettierignore](console/.prettierignore)
- [console/.prettierrc.js](console/.prettierrc.js)
- [console/.stylelintignore](console/.stylelintignore)
- [console/.stylelintrc.js](console/.stylelintrc.js)
- [console/.template-lintrc.js](console/.template-lintrc.js)
- [console/.watchmanconfig](console/.watchmanconfig)
- [console/app/app.js](console/app/app.js)
- [console/app/index.html](console/app/index.html)
- [console/app/initializers/load-runtime-config.js](console/app/initializers/load-runtime-config.js)
- [console/app/instance-initializers/apply-router-fix.js](console/app/instance-initializers/apply-router-fix.js)
- [console/app/routes/application.js](console/app/routes/application.js)
- [console/app/routes/console.js](console/app/routes/console.js)
- [console/app/utils/runtime-config.js](console/app/utils/runtime-config.js)
- [console/config/ember-intl.js](console/config/ember-intl.js)
- [console/config/environment.js](console/config/environment.js)
- [console/ember-cli-build.js](console/ember-cli-build.js)
- [console/lib/fleetbase-extensions-generator/index.js](console/lib/fleetbase-extensions-generator/index.js)
- [console/public/favicon/site.webmanifest](console/public/favicon/site.webmanifest)
- [console/tests/unit/utils/runtime-config-test.js](console/tests/unit/utils/runtime-config-test.js)

</details>



This document covers Fleetbase's development tooling and build system, focusing on the Ember CLI build process, the extension generation system, and development workflow. These tools enable modular extension development and seamless integration of Fleetbase engines.

For information about Docker image builds and binary compilation, see [7.2 Build System](). For deployment automation, see [7.1 CI/CD Pipelines]().

## Overview

The Fleetbase console development environment centers around three primary systems:

| System | Purpose | Key Files |
|--------|---------|-----------|
| Ember CLI Build | Main build orchestration and asset compilation | [console/ember-cli-build.js:1-48]() |
| Extension Generator | Extension discovery and code generation | [console/lib/fleetbase-extensions-generator/index.js:12-81]() |
| Configuration Management | Environment and runtime configuration | [console/config/environment.js:8-107]() |

The extension generator is an Ember addon that runs during the build process to automatically discover installed extensions, generate shims, create dynamic import loaders, and inject route mounts into the router via AST manipulation.

Sources: [console/ember-cli-build.js:1-48](), [console/lib/fleetbase-extensions-generator/index.js:12-81](), [console/config/environment.js:8-107]()

## Ember CLI Build Configuration

The console application uses a customized Ember CLI build process defined in `ember-cli-build.js`. This configuration manages asset fingerprinting, internationalization, and runtime configuration trees.

### Build Pipeline Architecture

```mermaid
graph TB
    EmberApp["EmberApp Instance (ember-cli/lib/broccoli/ember-app)"]
    EmberCLIBuild["console/ember-cli-build.js"]
    ExtensionGen["fleetbase-extensions-generator (Ember Addon)"]
    RuntimeConfig["Runtime Config Tree (broccoli-funnel)"]
    WriteFile["writeFile (broccoli-file-creator)"]
    
    EmberCLIBuild --> EmberApp
    EmberApp --> ExtensionGen
    EmberApp --> RuntimeConfig
    
    ExtensionGen --> ShimsGen["Extension Shims (app/extensions/*.js)"]
    ExtensionGen --> LoadersGen["Extension Loaders (app/extensions/index.js)"]
    ExtensionGen --> RouterGen["Router Generation (app/router.js)"]
    ExtensionGen --> ManifestGen["Extensions Manifest (public/extensions.json)"]
    
    RuntimeConfig --> ConfigJSON["fleetbase.config.json"]
    WriteFile --> ConfigJSON
```

Sources: [console/ember-cli-build.js:4-11](), [console/ember-cli-build.js:37-47](), [console/lib/fleetbase-extensions-generator/index.js:45-50]()

### Asset and Internationalization Configuration

The build system excludes specific dynamic assets from fingerprinting to ensure they remain accessible at fixed paths for the runtime loader and external services.

**Fingerprint Exclusions**: [console/ember-cli-build.js:14-16]()
- `leaflet/` and `leaflet-images/`
- `socketcluster-client.min.js`
- `fleetbase.config.json`
- `extensions.json`

**Internationalization (Intl)**: The build process is configured to be silent during compilation [console/ember-cli-build.js:24-26](). The application initializes the locale at runtime in the `ApplicationRoute` based on user preferences [console/app/routes/application.js:127-130](), defaulting to `en-US` as defined in the intl config [console/config/ember-intl.js:17]().

Sources: [console/ember-cli-build.js:14-26](), [console/app/routes/application.js:127-130](), [console/config/ember-intl.js:17]()

### Runtime Configuration Tree

The build system handles the `fleetbase.config.json` file differently based on the `DISABLE_RUNTIME_CONFIG` environment variable.

[console/ember-cli-build.js:37-47]()

1. If `DISABLE_RUNTIME_CONFIG` is true, it creates an empty JSON object using `broccoli-file-creator`.
2. Otherwise, it uses `broccoli-funnel` to pull the existing `fleetbase.config.json` from the project root into the build output.

Sources: [console/ember-cli-build.js:37-47]()

## Extension Generator System

The `fleetbase-extensions-generator` is a custom Ember addon that implements the core extension discovery and code generation system. This addon runs during the build process and development server startup.

### Extension Generator Lifecycle

```mermaid
sequenceDiagram
    participant EmberCLI as "Ember CLI Build"
    participant Addon as "fleetbase-extensions-generator"
    participant FS as "File System"
    participant AST as "Recast AST Processor"
    
    EmberCLI->>Addon: included(app)
    Addon->>Addon: generateExtensionFiles()
    Addon->>FS: rmSync(app/extensions/)
    Addon->>Addon: getExtensions()
    FS->>Addon: Scan node_modules for package.json
    Addon->>Addon: Filter by 'fleetbase-extension' keyword
    Addon->>FS: generateExtensionShims()
    Addon->>FS: generateExtensionLoaders()
    Addon->>AST: generateRouter() (Recast)
    Addon->>FS: generateExtensionsManifest()
    Addon->>Addon: watchExtensionFiles() (Dev Mode)
```

Sources: [console/lib/fleetbase-extensions-generator/index.js:38-50](), [console/lib/fleetbase-extensions-generator/index.js:52-81]()

### Extension Discovery Mechanism

The addon discovers extensions by scanning `node_modules` for packages with specific keywords in their `package.json`.

**Discovery Algorithm**: [console/lib/fleetbase-extensions-generator/index.js:83-120]()
- It uses `fast-glob` to find `package.json` files in `node_modules` (including scoped packages).
- It filters for packages containing both `fleetbase-extension` and `ember-engine` keywords [console/lib/fleetbase-extensions-generator/index.js:103]().
- It deduplicates packages by name to handle complex dependency trees [console/lib/fleetbase-extensions-generator/index.js:108-112]().

Sources: [console/lib/fleetbase-extensions-generator/index.js:83-120]()

### Generated File Artifacts

The generator creates several files in the `app/extensions/` directory, which is excluded from version control [console/.gitignore:31]().

| File | Purpose | Logic |
|------|---------|-------|
| `app/extensions/*.js` | Extension Shims | Copies `addon/extension.js` from the extension package to the local app [console/lib/fleetbase-extensions-generator/index.js:148-170]() |
| `app/extensions/index.js` | Extension Loaders | Generates dynamic imports for all discovered extensions [console/lib/fleetbase-extensions-generator/index.js:172-219]() |
| `app/router.js` | Router Mounts | Uses `recast` to inject `this.mount()` calls into the router map [console/lib/fleetbase-extensions-generator/index.js:221-321]() |
| `public/extensions.json` | Manifest | A JSON list of all active extensions for the frontend [console/lib/fleetbase-extensions-generator/index.js:323-339]() |

Sources: [console/lib/fleetbase-extensions-generator/index.js:148-339](), [console/.gitignore:31]()

## Configuration Management

Fleetbase uses a layered configuration approach, starting with build-time environment variables and extending to runtime overrides.

### Configuration Loading Flow

```mermaid
graph TD
    EnvJS["console/config/environment.js (Build Time)"]
    RuntimeInit["load-runtime-config.js (Initializer)"]
    FetchConfig["fetch('/fleetbase.config.json')"]
    ApplyConfig["applyRuntimeConfig()"]
    ConfigObj["@fleetbase/console/config/environment"]

    EnvJS --> ConfigObj
    RuntimeInit --> FetchConfig
    FetchConfig --> ApplyConfig
    ApplyConfig --> ConfigObj
```

Sources: [console/config/environment.js:8-80](), [console/app/initializers/load-runtime-config.js:15-33](), [console/app/utils/runtime-config.js:151-189]()

### Runtime Configuration Initializer

The `load-runtime-config` initializer runs before the application boots to ensure environment-specific settings (like API hosts) are applied.

**Initialization Steps**: [console/app/initializers/load-runtime-config.js:15-33]()
1. Calls `application.deferReadiness()` to pause boot.
2. Fetches `fleetbase.config.json` from the server.
3. Applies overrides to the internal `config` object.
4. Calls `application.advanceReadiness()` to resume boot.

**Allowed Runtime Keys**: [console/app/utils/runtime-config.js:9-18]()
Only specific keys can be overridden at runtime for security: `API_HOST`, `API_NAMESPACE`, `SOCKETCLUSTER_PATH`, `SOCKETCLUSTER_HOST`, `SOCKETCLUSTER_SECURE`, `SOCKETCLUSTER_PORT`, `OSRM_HOST`, and `EXTENSIONS`.

Sources: [console/app/initializers/load-runtime-config.js:15-41](), [console/app/utils/runtime-config.js:9-18]()

### Local Storage Caching

To improve performance, runtime configuration is cached in `localStorage` for 1 hour [console/app/utils/runtime-config.js:25]().

- **Cache Validation**: The system checks if the cached version matches the current application version [console/app/utils/runtime-config.js:83-86]().
- **TTL Enforcement**: If the cache age exceeds `CACHE_TTL`, it is ignored [console/app/utils/runtime-config.js:92-95]().

Sources: [console/app/utils/runtime-config.js:25-103]()

## Development Tooling and Utilities

### Application Lifecycle Hooks

The `ApplicationRoute` and `ConsoleRoute` utilize a `hook-service` to allow extensions to tap into the application lifecycle without modifying core code.

- `application:before-model`: Triggered before the application loads its initial data [console/app/routes/application.js:85]().
- `console:after-model`: Triggered after the console route has loaded the brand settings [console/app/routes/console.js:40]().

Sources: [console/app/routes/application.js:85](), [console/app/routes/console.js:40]()

### Router Refresh Patch

Due to a known issue in Ember.js regarding dynamic segments and query parameters, Fleetbase applies a custom patch during the instance initialization phase.

**Router Patch**: [console/app/instance-initializers/apply-router-fix.js:19-31]()
This ensures that refreshing a route with dynamic segments does not cause application state inconsistencies. It is executed before extension loading [console/app/instance-initializers/apply-router-fix.js:37]().

Sources: [console/app/instance-initializers/apply-router-fix.js:19-38]()

---

# Page: Authentication and Authorization

# Authentication and Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/app/controllers/auth/login.js](console/app/controllers/auth/login.js)
- [console/app/controllers/auth/two-fa.js](console/app/controllers/auth/two-fa.js)
- [console/app/controllers/auth/verification.js](console/app/controllers/auth/verification.js)
- [console/app/controllers/onboard/index.js](console/app/controllers/onboard/index.js)
- [console/app/controllers/onboard/verify-email.js](console/app/controllers/onboard/verify-email.js)
- [console/app/router.js](console/app/router.js)
- [console/app/routes/auth/two-fa.js](console/app/routes/auth/two-fa.js)
- [console/app/routes/auth/verification.js](console/app/routes/auth/verification.js)
- [console/app/routes/onboard/verify-email.js](console/app/routes/onboard/verify-email.js)
- [console/app/templates/auth/login.hbs](console/app/templates/auth/login.hbs)
- [console/app/templates/auth/two-fa.hbs](console/app/templates/auth/two-fa.hbs)
- [console/app/templates/auth/verification.hbs](console/app/templates/auth/verification.hbs)
- [console/app/templates/onboard/verify-email.hbs](console/app/templates/onboard/verify-email.hbs)
- [console/tests/unit/controllers/auth/verification-test.js](console/tests/unit/controllers/auth/verification-test.js)
- [console/tests/unit/routes/auth/verification-test.js](console/tests/unit/routes/auth/verification-test.js)

</details>



This document describes Fleetbase's authentication and authorization system, covering user login flows, session management, two-factor authentication (2FA), and the Identity and Access Management (IAM) framework. This page focuses on the technical implementation of authentication mechanisms and permission models.

For detailed information about specific authentication flows (login, 2FA verification, password reset), see [Authentication Flows](#4.1). For detailed 2FA implementation, see [Two-Factor Authentication](#4.2). For user management, roles, and permissions configuration, see [User Model and Permissions](#4.3).

## System Architecture Overview

The authentication system in Fleetbase is built as a multi-layered architecture with frontend (Ember.js) and backend (Laravel) components. The frontend uses Ember Simple Auth with a custom `authenticator:fleetbase`, while the backend provides RESTful authentication endpoints.

### Authentication System Architecture

```mermaid
graph TB
    subgraph "Frontend Layer - Ember.js Console"
        AuthLoginController["AuthLoginController<br/>controllers/auth/login.js"]
        AuthTwoFaController["AuthTwoFaController<br/>controllers/auth/two-fa.js"]
        AuthTwoFaRoute["AuthTwoFaRoute<br/>routes/auth/two-fa.js"]
        AuthVerificationController["AuthVerificationController<br/>controllers/auth/verification.js"]
        SessionService["session (Service)<br/>from @fleetbase/ember-core"]
        FetchService["fetch (Service)<br/>HTTP Client"]
    end
    
    subgraph "API Endpoints"
        AuthLogin["POST /auth/login"]
        TwoFaCheck["POST /two-fa/check"]
        TwoFaValidate["POST /two-fa/validate"]
        TwoFaVerify["POST /two-fa/verify"]
        TwoFaResend["POST /two-fa/resend"]
        AuthVerifyEmail["POST /auth/verify-email"]
        AuthCreateSession["POST /auth/create-verification-session"]
    end
    
    subgraph "Data Models - Frontend"
        UserModel["UserModel<br/>models/user.js"]
        CompanyModel["CompanyModel<br/>models/company.js"]
    end
    
    subgraph "Storage"
        SessionStore["Session Store<br/>localStorage/sessionStorage"]
        MySQL["MySQL Database<br/>users, roles, permissions"]
    end
    
    AuthLoginController --> SessionService
    AuthLoginController --> FetchService
    AuthTwoFaController --> SessionService
    AuthTwoFaController --> FetchService
    AuthTwoFaRoute --> FetchService
    AuthVerificationController --> FetchService
    
    SessionService --> SessionStore
    
    AuthLoginController --> TwoFaCheck
    AuthLoginController --> AuthLogin
    AuthTwoFaRoute --> TwoFaValidate
    AuthTwoFaController --> TwoFaVerify
    AuthVerificationController --> AuthVerifyEmail
    AuthLoginController --> AuthCreateSession
    
    UserModel --> MySQL
    CompanyModel --> MySQL
    
    AuthLogin -.->|authToken| SessionService
    TwoFaVerify -.->|authToken| SessionService
    AuthVerifyEmail -.->|token| SessionService
```

**Sources:** [console/app/router.js:15-22](), [console/app/controllers/auth/login.js:7-151](), [console/app/controllers/auth/two-fa.js:11-162](), [console/app/routes/auth/two-fa.js:4-85](), [console/app/controllers/auth/verification.js:8-78]()

## Authentication Components

### Frontend Components

| Component | File Path | Key Methods/Properties |
|-----------|-----------|------------------------|
| **AuthLoginController** | `console/app/controllers/auth/login.js` | `login()`, `sendUserForEmailVerification()`, `identity`, `password`, `rememberMe` |
| **AuthTwoFaController** | `console/app/controllers/auth/two-fa.js` | `verifyCode()`, `resendCode()`, `cancelTwoFactor()`, `token`, `clientToken` |
| **AuthVerificationController** | `console/app/controllers/auth/verification.js` | `verifyCode()`, `resendEmail()`, `resendBySms()`, `code`, `token` |
| **OnboardVerifyEmailController** | `console/app/controllers/onboard/verify-email.js` | Extends `AuthVerificationController`, overrides `verifyCode()` for onboarding |
| **AuthTwoFaRoute** | `console/app/routes/auth/two-fa.js` | `beforeModel()`, `setupController()`, validates 2FA session |
| **session (Service)** | From `@fleetbase/ember-core` | `authenticate()`, `checkForTwoFactor()`, `manuallyAuthenticate()`, `store.persist()` |

### Route Structure

The authentication routes are defined in the router:

```javascript
// console/app/router.js
this.route('auth', function () {
    this.route('login', { path: '/' });
    this.route('forgot-password');
    this.route('reset-password', { path: '/reset-password/:id' });
    this.route('two-fa');
    this.route('verification');
});
this.route('onboard', function () {
    this.route('verify-email');
});
```

**Sources:** [console/app/router.js:15-22](), [console/app/router.js:12-14](), [console/app/controllers/auth/login.js:1-250](), [console/app/controllers/auth/two-fa.js:1-240](), [console/app/controllers/auth/verification.js:1-127]()

## Standard Authentication Flow

The standard login process authenticates users through an identity (email/username) and password combination, with conditional 2FA verification. For more details, see [Authentication Flows](#4.1).

### Login Flow with 2FA Check

```mermaid
sequenceDiagram
    participant User
    participant AuthLoginController
    participant session
    participant API
    
    User->>AuthLoginController: Enter identity & password
    AuthLoginController->>session: checkForTwoFactor(identity)
    session->>API: POST /two-fa/check
    API-->>session: {twoFaSession, isTwoFaEnabled}
    
    alt isTwoFaEnabled === true
        AuthLoginController->>session: store.persist({identity})
        AuthLoginController->>Router: transitionTo('auth.two-fa', {token: twoFaSession})
    else isTwoFaEnabled === false
        AuthLoginController->>session: authenticate('authenticator:fleetbase', {identity, password})
        session->>API: POST /auth/login
        API-->>session: {authToken}
    end
```

**Sources:** [console/app/controllers/auth/login.js:86-151](), [console/app/controllers/auth/two-fa.js:126-162]()

## Two-Factor Authentication

The 2FA system provides an additional security layer using time-based verification codes. The system uses a `clientToken` to track session expiration client-side. For details, see [Two-Factor Authentication](#4.2).

**Key Features:**
- **OTP Input:** Uses the `OtpInput` component for code entry [console/app/templates/auth/two-fa.hbs:22-22]().
- **Countdown Timer:** Displays a real-time countdown until the 2FA session expires [console/app/templates/auth/two-fa.hbs:25-28]().
- **Resend Logic:** Allows users to request a new code if the previous one expired or was not received [console/app/controllers/auth/two-fa.js:171-195]().

**Sources:** [console/app/controllers/auth/two-fa.js:1-240](), [console/app/templates/auth/two-fa.hbs:1-49]()

## User Model and Permissions

Fleetbase implements a hierarchical permission resolution system that aggregates permissions from direct assignments, roles, and policies. For details, see [User Model and Permissions](#4.3).

**Authorization Concepts:**
- **Permissions:** Granular access rights to specific actions or resources.
- **Roles:** Collections of permissions assigned to users.
- **Policies:** Dynamic rules that can be attached to users or roles to grant/deny permissions.
- **Multi-Tenancy:** Users are scoped to organizations (companies), and access is restricted based on organization membership [console/app/models/company.js:1-106]().

**Sources:** [console/app/controllers/console/admin/organizations/index/users.js:127-143](), [console/app/models/company.js:1-106]()

## Security Features

### Failed Login Tracking
The system tracks failed login attempts and displays a warning banner after 3 attempts, suggesting the user reset their password [console/app/controllers/auth/login.js:133-134](), [console/app/templates/auth/login.hbs:10-30]().

### Email Verification
New accounts or unverified logins are redirected to verification flows.
- **Standard Verification:** Handled by `AuthVerificationController` [console/app/controllers/auth/verification.js:60-78]().
- **Onboarding Verification:** Handled by `OnboardVerifyEmailController` [console/app/controllers/onboard/verify-email.js:21-39]().

**Sources:** [console/app/controllers/auth/login.js:136-138](), [console/app/controllers/auth/verification.js:1-127](), [console/app/templates/auth/login.hbs:10-30]()

---

# Page: Authentication Flows

# Authentication Flows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/app/components/console-wormhole.hbs](console/app/components/console-wormhole.hbs)
- [console/app/components/github-card.js](console/app/components/github-card.js)
- [console/app/components/modals/validate-password.hbs](console/app/components/modals/validate-password.hbs)
- [console/app/components/modals/validate-password.js](console/app/components/modals/validate-password.js)
- [console/app/controllers/auth/login.js](console/app/controllers/auth/login.js)
- [console/app/controllers/auth/reset-password.js](console/app/controllers/auth/reset-password.js)
- [console/app/controllers/auth/two-fa.js](console/app/controllers/auth/two-fa.js)
- [console/app/controllers/auth/verification.js](console/app/controllers/auth/verification.js)
- [console/app/controllers/onboard/index.js](console/app/controllers/onboard/index.js)
- [console/app/controllers/onboard/verify-email.js](console/app/controllers/onboard/verify-email.js)
- [console/app/router.js](console/app/router.js)
- [console/app/routes/auth/forgot-password.js](console/app/routes/auth/forgot-password.js)
- [console/app/routes/auth/reset-password.js](console/app/routes/auth/reset-password.js)
- [console/app/routes/auth/two-fa.js](console/app/routes/auth/two-fa.js)
- [console/app/routes/auth/verification.js](console/app/routes/auth/verification.js)
- [console/app/routes/invite/for-user.js](console/app/routes/invite/for-user.js)
- [console/app/routes/onboard/verify-email.js](console/app/routes/onboard/verify-email.js)
- [console/app/templates/auth/forgot-password.hbs](console/app/templates/auth/forgot-password.hbs)
- [console/app/templates/auth/login.hbs](console/app/templates/auth/login.hbs)
- [console/app/templates/auth/reset-password.hbs](console/app/templates/auth/reset-password.hbs)
- [console/app/templates/auth/two-fa.hbs](console/app/templates/auth/two-fa.hbs)
- [console/app/templates/auth/verification.hbs](console/app/templates/auth/verification.hbs)
- [console/app/templates/install.hbs](console/app/templates/install.hbs)
- [console/app/templates/invite/for-user.hbs](console/app/templates/invite/for-user.hbs)
- [console/app/templates/onboard/verify-email.hbs](console/app/templates/onboard/verify-email.hbs)
- [console/tests/unit/controllers/auth/verification-test.js](console/tests/unit/controllers/auth/verification-test.js)
- [console/tests/unit/routes/auth/verification-test.js](console/tests/unit/routes/auth/verification-test.js)

</details>



## Purpose and Scope

This document details the authentication mechanisms in Fleetbase, covering how users log in, verify their identity through two-factor authentication, and maintain authenticated sessions. It explains the frontend authentication controllers, backend API endpoints, session management, and middleware that protect routes.

For information about user permissions and role-based access control, see [User Model and Permissions](4.3). For two-factor authentication setup and configuration, see [Two-Factor Authentication](4.2).

## Authentication Architecture Overview

Fleetbase implements a session-based authentication system with support for two-factor authentication, email verification, and password reset flows. The frontend Ember.js console communicates with the Laravel backend API to authenticate users and manage sessions.

### System Interaction Diagram

The following diagram illustrates the flow from the Ember.js frontend components to the backend infrastructure.

```mermaid
graph TB
    subgraph "Frontend - Ember Console"
        LoginController["AuthLoginController<br/>(auth/login.js)"]
        TwoFaController["AuthTwoFaController<br/>(auth/two-fa.js)"]
        VerifyController["AuthVerificationController<br/>(auth/verification.js)"]
        SessionService["session service"]
        FetchService["fetch service"]
    end
    
    subgraph "Backend - Laravel API"
        AuthEndpoints["Auth API Endpoints<br/>/auth/*"]
        TwoFaEndpoints["2FA API Endpoints<br/>/two-fa/*"]
        OnboardEndpoints["Onboard API Endpoints<br/>/onboard/*"]
    end
    
    subgraph "Data Storage"
        Redis["Redis<br/>Session Data"]
        MySQL["MySQL<br/>User Data"]
    end
    
    LoginController --> SessionService
    TwoFaController --> SessionService
    VerifyController --> SessionService
    
    LoginController --> FetchService
    TwoFaController --> FetchService
    VerifyController --> FetchService
    
    FetchService --> AuthEndpoints
    FetchService --> TwoFaEndpoints
    FetchService --> OnboardEndpoints
    
    AuthEndpoints --> Redis
    TwoFaEndpoints --> Redis
    AuthEndpoints --> MySQL
    TwoFaEndpoints --> MySQL
```

**Sources:** [console/app/router.js:15-22](), [console/app/controllers/auth/login.js:1-151](), [console/app/controllers/auth/two-fa.js:11-162](), [console/app/controllers/auth/verification.js:8-78]()

## Authentication Routes

The authentication system defines several routes in the Ember router for different authentication flows:

| Route | Path | Purpose |
|-------|------|---------|
| `auth.login` | `/auth/` | Main login page | [console/app/router.js:16]() |
| `auth.two-fa` | `/auth/two-fa` | Two-factor authentication verification | [console/app/router.js:19]() |
| `auth.verification` | `/auth/verification` | Email verification for existing users | [console/app/router.js:20]() |
| `auth.forgot-password` | `/auth/forgot-password` | Password reset request | [console/app/router.js:17]() |
| `auth.reset-password` | `/auth/reset-password/:id` | Password reset form | [console/app/router.js:18]() |
| `onboard.verify-email` | `/onboard/verify-email` | Email verification during onboarding | [console/app/router.js:13]() |
| `invite.for-user` | `/join/org/:public_id` | Organization invitation acceptance | [console/app/router.js:25]() |

**Sources:** [console/app/router.js:9-65]()

## Standard Login Flow

The standard login flow authenticates users with email/password credentials. The `AuthLoginController` handles the login process and determines the appropriate next step based on the user's account status.

### Login Process Sequence

```mermaid
sequenceDiagram
    participant User
    participant LoginController as "AuthLoginController"
    participant SessionService as "session service"
    participant Backend as "Laravel API"
    
    User->>LoginController: "Enter credentials + submit"
    LoginController->>LoginController: "login(event)"
    
    alt "Check for 2FA"
        LoginController->>SessionService: "checkForTwoFactor(identity)"
        SessionService->>Backend: "POST /check-two-factor"
        Backend-->>SessionService: "{isTwoFaEnabled, twoFaSession}"
        
        alt "2FA is enabled"
            SessionService-->>LoginController: "{isTwoFaEnabled: true}"
            LoginController->>User: "transitionTo('auth.two-fa')"
        end
    end
    
    alt "Standard authentication"
        LoginController->>SessionService: "authenticate('authenticator:fleetbase', {identity, password})"
        
        alt "User not verified"
            SessionService-->>LoginController: "Error: not verified"
            LoginController->>LoginController: "sendUserForEmailVerification(identity)"
            LoginController->>Backend: "POST /auth/create-verification-session"
            LoginController->>User: "transitionTo('auth.verification')"
        end
        
        alt "Password reset required"
            SessionService-->>LoginController: "Error: reset required"
            LoginController->>LoginController: "sendUserForPasswordReset(identity)"
            LoginController->>User: "transitionTo('auth.forgot-password')"
        end
        
        alt "Success"
            SessionService-->>LoginController: "Authenticated"
            LoginController->>User: "transitionTo('console')"
        end
    end
```

**Sources:** [console/app/controllers/auth/login.js:86-151](), [console/app/controllers/auth/login.js:178-187](), [console/app/controllers/auth/login.js:196-201]()

### Login Controller Key Methods

| Method | Purpose |
|--------|---------|
| `login(event)` | Main login action that handles form submission and 2FA checks. | [console/app/controllers/auth/login.js:86-151]() |
| `sendUserForEmailVerification(email)` | Creates verification session and redirects unverified users. | [console/app/controllers/auth/login.js:178-187]() |
| `sendUserForPasswordReset(email)` | Redirects users requiring password reset to the forgot password flow. | [console/app/controllers/auth/login.js:196-201]() |
| `setRedirect()` | Sets post-login redirect URL from `shift` query parameter. | [console/app/controllers/auth/login.js:208-214]() |

**Sources:** [console/app/controllers/auth/login.js:1-255]()

## Two-Factor Authentication Flow

When 2FA is enabled, the user is redirected to the `auth.two-fa` route. This route validates the 2FA session before allowing the user to enter their OTP.

### 2FA Authentication Sequence

```mermaid
sequenceDiagram
    participant User
    participant Route as "AuthTwoFaRoute"
    participant Controller as "AuthTwoFaController"
    participant Backend as "Laravel API"
    
    Route->>Route: "beforeModel(transition)"
    Route->>Backend: "POST /two-fa/validate"
    Backend-->>Route: "{clientToken, expired}"
    
    alt "Session Valid"
        Route->>Controller: "setupController()"
        Controller->>Controller: "getExpirationDateFromClientToken()"
        User->>Controller: "Enters OTP"
        Controller->>Backend: "POST /two-fa/verify"
        Backend-->>Controller: "{authToken}"
        Controller->>User: "session.authenticate() -> transitionTo('console')"
    else "Session Expired"
        Route->>User: "invalidateTwoFaSession() -> transitionTo('auth.login')"
    end
```

**Sources:** [console/app/routes/auth/two-fa.js:55-84](), [console/app/controllers/auth/two-fa.js:126-162](), [console/app/controllers/auth/two-fa.js:243-259]()

### Two-Factor Controller Methods

| Method | Purpose |
|--------|---------|
| `verifyCode(event)` | Verifies the entered OTP code against the backend. | [console/app/controllers/auth/two-fa.js:126-162]() |
| `resendCode()` | Requests a new OTP code via the `two-fa/resend` endpoint. | [console/app/controllers/auth/two-fa.js:171-195]() |
| `cancelTwoFactor()` | Invalidates the 2FA session and returns the user to login. | [console/app/controllers/auth/two-fa.js:203-212]() |
| `getExpirationDateFromClientToken(token)` | Decodes a base64 client token to extract the expiration timestamp. | [console/app/controllers/auth/two-fa.js:243-259]() |

**Sources:** [console/app/controllers/auth/two-fa.js:1-275]()

## Verification and Onboarding Flows

Verification flows handle email and phone validation for new and existing users.

### Email Verification Flow
The `AuthVerificationController` and `OnboardVerifyEmailController` share logic for validating codes sent via email or SMS.

- **Verification Submission:** The `verifyCode` task sends the `token`, `code`, and `email` to the backend. If successful, it may manually authenticate the user using the returned token. [console/app/controllers/auth/verification.js:60-78]()
- **Resending Codes:** Users can request a new code via SMS (`resendBySms`) or Email (`resendEmail`), which triggers modals for contact info confirmation. [console/app/controllers/auth/verification.js:80-126]()

### Onboarding Specifics
The `OnboardVerifyEmailController` specifically targets the `onboard/verify-email` endpoint during the initial signup process. [console/app/controllers/onboard/verify-email.js:21-39]()

## Password Reset Flow

The password reset process is a two-step flow: requesting a link and setting a new password.

1.  **Request Link:** Handled by `auth.forgot-password`. Users submit their email to receive a secure link. [console/app/templates/auth/forgot-password.hbs:27-56]()
2.  **Reset Password:** The `AuthResetPasswordController` handles the `auth.reset-password` route. It takes the `id` from the URL and a `code` from query parameters, along with the new password, and submits them to `auth/reset-password`. [console/app/controllers/auth/reset-password.js:45-59]()

## Session Management

Authentication state is managed by the Ember `session` service.

- **Manual Authentication:** In flows like email verification, the application can bypass the standard login form using `session.manuallyAuthenticate(token)`. [console/app/controllers/auth/verification.js:68]()
- **Persistence:** The session store is used to persist temporary data (like the user's identity during 2FA) across route transitions. [console/app/routes/auth/two-fa.js:74-78]()
- **Failed Attempts:** The `AuthLoginController` tracks `failedAttempts`. If the count reaches 3, a warning is displayed to the user with a link to the forgot password flow. [console/app/controllers/auth/login.js:133](), [console/app/templates/auth/login.hbs:10-30]()

**Sources:** [console/app/controllers/auth/login.js:11-151](), [console/app/controllers/auth/verification.js:14-68]()

---

# Page: Two-Factor Authentication

# Two-Factor Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/app/components/configure/2fa.hbs](console/app/components/configure/2fa.hbs)
- [console/app/components/configure/2fa.js](console/app/components/configure/2fa.js)
- [console/app/components/two-fa-enforcement-alert.hbs](console/app/components/two-fa-enforcement-alert.hbs)
- [console/app/components/two-fa-enforcement-alert.js](console/app/components/two-fa-enforcement-alert.js)
- [console/app/components/two-fa-settings.hbs](console/app/components/two-fa-settings.hbs)
- [console/app/components/two-fa-settings.js](console/app/components/two-fa-settings.js)
- [console/app/controllers/auth/login.js](console/app/controllers/auth/login.js)
- [console/app/controllers/auth/two-fa.js](console/app/controllers/auth/two-fa.js)
- [console/app/controllers/console.js](console/app/controllers/console.js)
- [console/app/controllers/console/admin/two-fa-settings.js](console/app/controllers/console/admin/two-fa-settings.js)
- [console/app/controllers/console/settings/two-fa.js](console/app/controllers/console/settings/two-fa.js)
- [console/app/controllers/install.js](console/app/controllers/install.js)
- [console/app/router.js](console/app/router.js)
- [console/app/routes/auth/two-fa.js](console/app/routes/auth/two-fa.js)
- [console/app/routes/console/admin/two-fa-settings.js](console/app/routes/console/admin/two-fa-settings.js)
- [console/app/serializers/two-fa-settings.js](console/app/serializers/two-fa-settings.js)
- [console/app/styles/app.css](console/app/styles/app.css)
- [console/app/templates/auth/login.hbs](console/app/templates/auth/login.hbs)
- [console/app/templates/auth/two-fa.hbs](console/app/templates/auth/two-fa.hbs)
- [console/app/templates/console.hbs](console/app/templates/console.hbs)
- [console/app/templates/console/admin/two-fa-settings.hbs](console/app/templates/console/admin/two-fa-settings.hbs)
- [console/app/templates/console/settings/two-fa.hbs](console/app/templates/console/settings/two-fa.hbs)
- [console/tests/integration/components/configure/2fa-test.js](console/tests/integration/components/configure/2fa-test.js)
- [console/tests/unit/serializers/two-fa-settings-test.js](console/tests/unit/serializers/two-fa-settings-test.js)

</details>



## Purpose and Scope

This document details the Two-Factor Authentication (2FA) system in Fleetbase, which provides an additional security layer beyond standard username/password authentication. It covers the frontend route architecture, controller actions, session validation, code verification process, and backend API integration.

For information about the initial login flow and credential authentication, see [Authentication Flows](#4.1). For user permission management and role-based access control, see [User Model and Permissions](#4.3).

---

## Overview

The Fleetbase 2FA system implements a time-limited One-Time Password (OTP) verification flow. When enabled for a user, the authentication process requires a verification code sent to the user after successful credential validation. The system supports code resending, session expiration tracking, and cancellation functionality.

**Key Features:**
- 6-digit OTP verification via `OtpInput` component.
- Time-limited session tokens validated via `clientToken`.
- Code resend functionality with `resendCode` action.
- Session expiration countdown via `Countdown` component.
- Backend validation before route access in `beforeModel`.
- Graceful session cancellation via `invalidate` endpoint.

**Sources:** [console/app/controllers/auth/two-fa.js:11-111](), [console/app/routes/auth/two-fa.js:1-114]()

---

## Authentication Flow with Two-Factor Authentication

```mermaid
sequenceDiagram
    participant User
    participant LoginController as "AuthLoginController"
    participant SessionService as "Session Service"
    participant BackendAPI as "Backend API"
    participant TwoFaRoute as "AuthTwoFaRoute"
    participant TwoFaController as "AuthTwoFaController"
    
    User->>LoginController: "Enter credentials (identity, password)"
    LoginController->>SessionService: "checkForTwoFactor(identity)"
    SessionService->>BackendAPI: "POST check-for-two-factor"
    BackendAPI-->>SessionService: "{twoFaSession, isTwoFaEnabled}"
    
    alt 2FA Enabled
        SessionService-->>LoginController: "isTwoFaEnabled: true"
        LoginController->>SessionService: "store.persist({identity})"
        LoginController->>User: "Redirect to auth.two-fa?token={twoFaSession}"
        
        User->>TwoFaRoute: "Navigate to auth.two-fa"
        TwoFaRoute->>SessionService: "store.restore()"
        SessionService-->>TwoFaRoute: "{identity}"
        TwoFaRoute->>BackendAPI: "POST two-fa/validate {token, identity}"
        BackendAPI-->>TwoFaRoute: "{clientToken, expired}"
        
        alt Session Valid
            TwoFaRoute->>SessionService: "store.persist({identity, token, clientToken})"
            TwoFaRoute->>TwoFaController: "setupController()"
            TwoFaController->>User: "Display OTP input form"
            
            User->>TwoFaController: "Enter 6-digit code"
            TwoFaController->>BackendAPI: "POST two-fa/verify {token, code, clientToken, identity}"
            
            alt Code Valid
                BackendAPI-->>TwoFaController: "{authToken}"
                TwoFaController->>SessionService: "authenticate('authenticator:fleetbase', {authToken})"
                SessionService-->>TwoFaController: "Authenticated"
                TwoFaController->>User: "Redirect to console"
            else Code Invalid/Expired
                BackendAPI-->>TwoFaController: "Error"
                TwoFaController->>User: "Show error notification"
            end
        else Session Expired
            TwoFaRoute->>BackendAPI: "POST two-fa/invalidate"
            TwoFaRoute->>User: "Redirect to auth.login"
        end
    else 2FA Not Enabled
        SessionService-->>LoginController: "isTwoFaEnabled: false"
        LoginController->>SessionService: "authenticate('authenticator:fleetbase', {identity, password})"
        LoginController->>User: "Redirect to console"
    end
```

**Description:** This sequence diagram illustrates the complete authentication flow when Two-Factor Authentication is enabled. The flow begins with standard credential validation in `AuthLoginController`, then checks if 2FA is enabled via `session.checkForTwoFactor`. If enabled, a 2FA session is created and the user is redirected to the `auth.two-fa` route.

**Sources:** [console/app/controllers/auth/login.js:86-151](), [console/app/routes/auth/two-fa.js:55-84](), [console/app/controllers/auth/two-fa.js:126-162]()

---

## Route Architecture

### Route Definitions

The 2FA routes are defined in the router under the `auth` and `console` namespaces:

| Route Path | Route Name | Purpose |
|------------|------------|---------|
| `/auth/two-fa` | `auth.two-fa` | Main 2FA verification screen |
| `/settings/two-fa` | `console.settings.two-fa` | User 2FA settings configuration |
| `/admin/two-fa-settings` | `console.admin.two-fa-settings` | System-wide 2FA configuration |

**Sources:** [console/app/router.js:19](), [console/app/router.js:36](), [console/app/router.js:52]()

### AuthTwoFaRoute Class

The `AuthTwoFaRoute` class manages session validation before allowing access to the 2FA verification screen.

**Query Parameters:**
- `token`: The 2FA session token generated during login [console/app/routes/auth/two-fa.js:39-42]().
- `clientToken`: Base64-encoded token containing expiration timestamp and validation data [console/app/routes/auth/two-fa.js:43-46]().

**Key Methods:**

| Method | Purpose |
|--------|---------|
| `beforeModel(transition)` | Validates the 2FA session with the backend via `two-fa/validate` [console/app/routes/auth/two-fa.js:55-85](). |
| `setupController(controller)` | Restores session data and initializes the controller state [console/app/routes/auth/two-fa.js:92-101](). |
| `invalidateTwoFaSession(token, identity)` | Cancels an expired 2FA session and redirects to login [console/app/routes/auth/two-fa.js:103-113](). |

**Sources:** [console/app/routes/auth/two-fa.js:38-114]()

---

## Controller Components

### AuthTwoFaController

The `AuthTwoFaController` manages the user interaction and verification logic for the 2FA screen.

**Tracked Properties:**
- `token`: 2FA session token from backend [console/app/controllers/auth/two-fa.js:53]().
- `identity`: User's identity (email/username) [console/app/controllers/auth/two-fa.js:60]().
- `clientToken`: Base64 validation token [console/app/controllers/auth/two-fa.js:69]().
- `verificationCode`: User-entered OTP code [console/app/controllers/auth/two-fa.js:77]().
- `twoFactorSessionExpiresAfter`: Date object for expiration [console/app/controllers/auth/two-fa.js:93]().
- `countdownReady`: Boolean for countdown timer state [console/app/controllers/auth/two-fa.js:102]().
- `isCodeExpired`: Boolean indicating code expiration [console/app/controllers/auth/two-fa.js:111]().

**Sources:** [console/app/controllers/auth/two-fa.js:48-111]()

### Controller Actions

```mermaid
graph TB
    subgraph "AuthTwoFaController Actions"
        VerifyCode["verifyCode(event)<br/>console/app/controllers/auth/two-fa.js:126"]
        ResendCode["resendCode()<br/>console/app/controllers/auth/two-fa.js:171"]
        CancelTwoFactor["cancelTwoFactor()<br/>console/app/controllers/auth/two-fa.js:203"]
        HandleCodeExpired["handleCodeExpired()<br/>console/app/controllers/auth/two-fa.js:219"]
        HandleOtpInput["handleOtpInput(otpValue)<br/>console/app/controllers/auth/two-fa.js:231"]
    end
    
    subgraph "Backend Endpoints"
        VerifyAPI["POST two-fa/verify"]
        ResendAPI["POST two-fa/resend"]
        InvalidateAPI["POST two-fa/invalidate"]
    end
    
    VerifyCode -->|"two-fa/verify"| VerifyAPI
    ResendCode -->|"two-fa/resend"| ResendAPI
    CancelTwoFactor -->|"two-fa/invalidate"| InvalidateAPI
    
    HandleCodeExpired -->|"Set isCodeExpired=true"| UIState["UI Update"]
    HandleOtpInput -->|"Auto-trigger"| VerifyCode
```

**Description:** This diagram maps the controller actions to their backend API calls. `HandleOtpInput` is triggered by the `OtpInput` component in the template [console/app/templates/auth/two-fa.hbs:22]().

**Sources:** [console/app/controllers/auth/two-fa.js:126-234](), [console/app/templates/auth/two-fa.hbs:20-48]()

---

## Code Verification Process

### OTP Input Handling

The verification screen uses an `OtpInput` component [console/app/templates/auth/two-fa.hbs:22]() that accepts a 6-digit code. When all digits are entered, the `handleOtpInput` action is triggered:

```javascript
@action handleOtpInput(otpValue) {
    this.verificationCode = otpValue;
    this.verifyCode();
}
```
**Sources:** [console/app/controllers/auth/two-fa.js:231-234]()

### Verification Logic

The `verifyCode` action performs the following steps:

1. **Session Validation**: Checks if `clientToken` exists [console/app/controllers/auth/two-fa.js:135-138]().
2. **Backend Verification**: Sends `POST two-fa/verify` with session and identity details [console/app/controllers/auth/two-fa.js:141-146]().
3. **Authentication**: On success, calls `this.session.authenticate` with the received `authToken` [console/app/controllers/auth/two-fa.js:152]().
4. **Redirect**: Transitions to the `console` route [console/app/controllers/auth/two-fa.js:153]().

**Sources:** [console/app/controllers/auth/two-fa.js:126-162]()

---

## Session Management and Expiration

### Client Token Structure

The `clientToken` is a Base64-encoded string. The controller decodes this token to determine the UTC expiration date:

```javascript
getExpirationDateFromClientToken(clientToken) {
    const decoder = new TextDecoder();
    const binString = atob(clientToken);
    // ... decoding logic ...
    const parts = decodedString.split('|');
    const expiresAt = this.convertUtcToClientTime(parts[0]);
    return expiresAt;
}
```
**Sources:** [console/app/controllers/auth/two-fa.js:243-263]()

### Session Expiration Flow

The `Countdown` component in the template [console/app/templates/auth/two-fa.hbs:27]() triggers `handleCodeExpired` when the time limit is reached. This sets `isCodeExpired` to true, prompting the user to resend the code [console/app/controllers/auth/two-fa.js:219-222]().

---

## System Configuration

### Admin 2FA Settings

The `ConsoleAdminTwoFaSettingsController` manages system-wide 2FA requirements.

**Key Tasks:**
- `loadSystemTwoFaConfig`: Fetches current settings from `two-fa/config` [console/app/controllers/console/admin/two-fa-settings.js:142-151]().
- `saveTwoFactorSettingsForAdmin`: Persists changes to the system-wide policy [console/app/controllers/console/admin/two-fa-settings.js:159-171]().

**Sources:** [console/app/controllers/console/admin/two-fa-settings.js:14-172]()

### TwoFaSettings Component

A shared component `TwoFaSettingsComponent` [console/app/components/two-fa-settings.js:21]() is used to toggle 2FA and select methods (e.g., email, SMS).

**Functionality:**
- `onTwoFaToggled`: Enables/disables 2FA [console/app/components/two-fa-settings.js:109-128]().
- `onTwoFaEnforcedToggled`: Toggles requirement for all users [console/app/components/two-fa-settings.js:138-144]().
- `onTwoFaSelected`: Updates the preferred authentication method [console/app/components/two-fa-settings.js:154-160]().

**Sources:** [console/app/components/two-fa-settings.js:21-169](), [console/app/components/two-fa-settings.hbs:1-31]()

---

## Backend API Integration

The 2FA system integrates with the following backend endpoints:

| Endpoint | Method | Purpose | Code Reference |
|----------|--------|---------|----------------|
| `two-fa/validate` | POST | Validate 2FA session | [console/app/routes/auth/two-fa.js:66]() |
| `two-fa/verify` | POST | Verify OTP code | [console/app/controllers/auth/two-fa.js:141]() |
| `two-fa/resend` | POST | Request new code | [console/app/controllers/auth/two-fa.js:177]() |
| `two-fa/invalidate` | POST | Cancel session | [console/app/controllers/auth/two-fa.js:205]() |
| `two-fa/config` | GET/POST| Admin configuration | [console/app/controllers/console/admin/two-fa-settings.js:143]() |

**Sources:** [console/app/controllers/auth/two-fa.js:11-274](), [console/app/controllers/console/admin/two-fa-settings.js:142-160]()

---

# Page: User Model and Permissions

# User Model and Permissions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/app/controllers/console/admin/organizations/index/users.js](console/app/controllers/console/admin/organizations/index/users.js)
- [console/app/controllers/console/admin/schedule-monitor/logs.js](console/app/controllers/console/admin/schedule-monitor/logs.js)
- [console/app/controllers/console/admin/virtual.js](console/app/controllers/console/admin/virtual.js)
- [console/app/models/company.js](console/app/models/company.js)
- [console/app/models/user.js](console/app/models/user.js)
- [console/app/routes/console/admin/schedule-monitor.js](console/app/routes/console/admin/schedule-monitor.js)
- [console/app/routes/console/admin/schedule-monitor/logs.js](console/app/routes/console/admin/schedule-monitor/logs.js)
- [console/app/templates/console/admin/schedule-monitor.hbs](console/app/templates/console/admin/schedule-monitor.hbs)
- [console/app/templates/console/admin/schedule-monitor/logs.hbs](console/app/templates/console/admin/schedule-monitor/logs.hbs)
- [console/app/templates/console/admin/virtual.hbs](console/app/templates/console/admin/virtual.hbs)

</details>



This page documents the User model structure, the roles and permissions system, and how authentication and authorization work in Fleetbase. It covers user attributes, organization relationships, permission checking mechanisms, and session management.

For information about authentication flows and login processes, see [Authentication Flows](#4.1). For details on two-factor authentication implementation, see [Two-Factor Authentication](#4.2). For organization management interfaces, see [Organization Management](#6.1).

---

## Purpose and Scope

The User model is central to Fleetbase's Identity and Access Management (IAM) system. This document covers:

- User model structure and key attributes
- User-organization relationships in a multi-tenant architecture
- Roles, permissions, and policy-based access control
- Session management and authentication tokens
- User device tracking and session persistence
- Frontend and backend authorization mechanisms

---

## User Model Structure

### UserModel Class Definition

The `UserModel` class extends Ember Data's `Model` class and is defined at [console/app/models/user.js:9-220](). It provides the core data structure for user entities in the Fleetbase system.

### Core User Attributes

The following table lists all attributes defined in the `UserModel`:

| Attribute | Type | Decorator | Description |
|-----------|------|-----------|-------------|
| `public_id` | String | `@attr('string')` | Unique public identifier for the user |
| `company_uuid` | String | `@attr('string')` | Primary organization UUID reference |
| `avatar_uuid` | String | `@attr('string')` | Reference to user's avatar file UUID |
| `name` | String | `@attr('string')` | Full name of the user |
| `avatar_url` | String | `@attr('string')` | URL to user's avatar image (defaults via config) |
| `email` | String | `@attr('string')` | Email address (used for authentication) |
| `password` | String | `@attr('string')` | Password (write-only, not retrieved) |
| `phone` | String | `@attr('string')` | Phone number (used for 2FA and contact) |
| `company_name` | String | `@attr('string')` | Name of primary company |
| `date_of_birth` | String | `@attr('string')` | User's date of birth |
| `timezone` | String | `@attr('string')` | User's preferred timezone |
| `country` | String | `@attr('string')` | User's country |
| `ip_address` | String | `@attr('string')` | Last known IP address |
| `aws_customer_id` | String | `@attr('string')` | AWS Stripe customer identifier |
| `slug` | String | `@attr('string')` | URL-friendly identifier |
| `role_name` | String | `@attr('string')` | Display name of assigned role |
| `type` | String | `@attr('string')` | User type classification |
| `session_status` | String | `@attr('string')` | Session status (active/inactive) |
| `status` | String | `@attr('string')` | User account status |
| `locale` | String | `@attr('string')` | User's locale preference |
| `is_online` | Boolean | `@attr('boolean')` | Current online status |
| `is_admin` | Boolean | `@attr('boolean')` | System administrator flag |
| `is_subscribed` | Boolean | `@attr('boolean')` | Subscription status |
| `is_trialing` | Boolean | `@attr('boolean')` | Trial period status |
| `company_onboarding_completed` | Boolean | `@attr('boolean')` | Onboarding completion flag |
| `meta` | Object | `@attr('raw')` | Metadata object (includes 2FA settings) |
| `subscription` | Object | `@attr('raw')` | Subscription details |

**Sources:** [console/app/models/user.js:10-39]()

### Date Attributes

Time-based attributes tracked in the `UserModel`:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `last_seen_at` | Date | Last activity timestamp |
| `phone_verified_at` | Date | Phone verification timestamp |
| `email_verified_at` | Date | Email verification timestamp |
| `trial_ends_at` | Date | Trial subscription end date |
| `last_login` | Date | Last successful login timestamp |
| `deleted_at` | Date | Soft delete timestamp |
| `created_at` | Date | Record creation timestamp |
| `updated_at` | Date | Last update timestamp |

**Sources:** [console/app/models/user.js:46-54]()

### Model Relationships

The `UserModel` defines the following Ember Data relationships:

```mermaid
graph TB
    UserModel["UserModel<br/>(user.js)"]
    Role["Role Model<br/>@belongsTo('role')"]
    Policy["Policy Model<br/>@hasMany('policy')"]
    Permission["Permission Model<br/>@hasMany('permission')"]
    
    UserModel -->|"belongsTo"| Role
    UserModel -->|"hasMany"| Policy
    UserModel -->|"hasMany"| Permission
    
    Role -.->|"has"| Permission
    Policy -.->|"has"| Permission
```

**Relationship Definitions:**
- `@belongsTo('role')` - Single role assignment per user [console/app/models/user.js:42]()
- `@hasMany('policy')` - Direct policy assignments [console/app/models/user.js:43]()
- `@hasMany('permission')` - Direct permission grants [console/app/models/user.js:44]()

**Sources:** [console/app/models/user.js:41-44]()

### UserModel Methods

The `UserModel` provides the following instance methods:

| Method | Parameters | Returns | Purpose |
|--------|------------|---------|---------|
| `deactivate()` | None | Promise | Sets `session_status` to 'inactive' via PATCH `/users/deactivate/:id` |
| `activate()` | None | Promise | Sets `session_status` to 'active' via PATCH `/users/activate/:id` |
| `verify()` | None | Promise | Sets `email_verified_at` via PATCH `/users/verify/:id` |
| `removeFromCurrentCompany()` | None | Promise | Removes user from company via DELETE `/users/remove-from-company/:id` |
| `resendInvite()` | None | Promise | Resends invitation email via POST `/users/resend-invite` |
| `getPermissions()` | None | Array | Aggregates all permissions from direct, role, and policy sources |

**Sources:** [console/app/models/user.js:57-139]()

### Computed Properties

Key computed properties in the `UserModel`:

| Property | Computation | Description |
|----------|-------------|-------------|
| `allPermissions` | `getPermissions()` | Getter that returns aggregated permissions |
| `isTwoFactorEnabled` | `meta.two_factor_enabled` | Boolean indicating 2FA status |
| `isAdmin` | `is_admin === true` | Boolean for admin access |
| `isEmailVerified` | `isValid(email_verified_at)` | Email verification status |
| `isPhoneVerified` | `isValid(phone_verified_at)` | Phone verification status |
| `emailIsNotVerified` | `not('isEmailVerified')` | Inverted email verification |
| `phoneIsNotVerified` | `not('isPhoneVerified')` | Inverted phone verification |
| `lastLogin` | Formatted `last_login` | Human-readable last login time |
| `createdAgo` | `formatDistanceToNow(created_at)` | Relative creation time |
| `updatedAgo` | `formatDistanceToNow(updated_at)` | Relative update time |

**Sources:** [console/app/models/user.js:141-219]()

---

## Company (Organization) Model

### Company Model Structure

The `Company` model (defined at [console/app/models/company.js:7-105]()) represents organizations in the multi-tenant architecture. Each company can have multiple users and owns resources scoped to its context.

**Key Company Attributes:**

| Attribute | Type | Purpose |
|-----------|------|---------|
| `uuid` | String | Primary identifier |
| `public_id` | String | Public-facing identifier |
| `owner_uuid` | String | Reference to owner user |
| `name` | String | Organization name |
| `slug` | String | URL-friendly identifier |
| `currency` | String | Default currency setting |
| `timezone` | String | Default timezone |
| `phone` | String | Organization contact phone |
| `status` | String | Active/inactive status |
| `users_count` | Number | Count of users in organization |
| `onboarding_completed` | Boolean | Onboarding status flag |

**Sources:** [console/app/models/company.js:8-36]()

### Company Relationships

```mermaid
graph TB
    CompanyModel["Company Model<br/>(company.js)"]
    OwnerUser["User Model<br/>@belongsTo('user')<br/>owner_uuid"]
    LogoFile["File Model<br/>@belongsTo('file')<br/>logo_uuid"]
    BackdropFile["File Model<br/>@belongsTo('file')<br/>backdrop_uuid"]
    Users["User Collection<br/>loadUsers() method"]
    
    CompanyModel -->|"owner"| OwnerUser
    CompanyModel -->|"logo"| LogoFile
    CompanyModel -->|"backdrop"| BackdropFile
    CompanyModel -.->|"async load"| Users
```

**Sources:** [console/app/models/company.js:16-19](), [console/app/models/company.js:92-104]()

### Company-User Relationship

The multi-tenant architecture links users to companies via the `company_uuid` attribute on the `UserModel`:

```mermaid
graph LR
    UserModel["UserModel<br/>company_uuid attribute"]
    CompanyModel["Company Model<br/>uuid attribute"]
    
    UserModel -->|"references"| CompanyModel
    
    subgraph UserContext["User Context"]
        UserModel
        UserPerms["User Permissions<br/>(scoped to company)"]
        UserSession["Session Data<br/>(company context)"]
    end
    
    subgraph CompanyContext["Company Context"]
        CompanyModel
        CompanyResources["Company Resources"]
        CompanySettings["Company Settings"]
        CompanyUsers["Company Users"]
    end
    
    CompanyModel -->|"owns"| CompanyResources
    CompanyModel -->|"has"| CompanySettings
    CompanyModel -->|"contains"| CompanyUsers
```

**Sources:** [console/app/models/user.js:12](), [console/app/models/company.js:9]()

### Company Methods

The `Company` model provides methods for organization management:

| Method | Signature | Purpose |
|--------|-----------|---------|
| `transferOwnership()` | `(newOwner, params)` | Transfers company ownership via POST `/companies/transfer-ownership` |
| `leave()` | `(user, params)` | Removes user from company via POST `/companies/leave` |
| `loadUsers()` | `(params)` | Loads company users via GET `/companies/:id/users` |

**Sources:** [console/app/models/company.js:78-104]()

---

## Permission Resolution System

### Permission Aggregation Hierarchy

The `getPermissions()` method in `UserModel` implements a multi-level permission aggregation system. Permissions are collected from four sources in the following priority order:

```mermaid
graph TB
    subgraph "Permission Sources"
        DirectPerms["1. Direct Permissions<br/>user.permissions"]
        RolePerms["2. Role Permissions<br/>user.role.permissions"]
        RolePolicyPerms["3. Role Policy Permissions<br/>user.role.policies[].permissions"]
        UserPolicyPerms["4. User Policy Permissions<br/>user.policies[].permissions"]
    end
    
    subgraph "Aggregation Process"
        PermArray["permissions = []"]
        GetDirect["permissions.pushObjects<br/>(user.permissions)"]
        GetRole["permissions.pushObjects<br/>(role.permissions)"]
        IterateRolePolicies["for each policy in role.policies<br/>permissions.pushObjects<br/>(policy.permissions)"]
        IterateUserPolicies["for each policy in user.policies<br/>permissions.pushObjects<br/>(policy.permissions)"]
        ReturnPerms["return permissions"]
    end
    
    DirectPerms --> GetDirect
    RolePerms --> GetRole
    RolePolicyPerms --> IterateRolePolicies
    UserPolicyPerms --> IterateUserPolicies
    
    PermArray --> GetDirect
    GetDirect --> GetRole
    GetRole --> IterateRolePolicies
    IterateRolePolicies --> IterateUserPolicies
    IterateUserPolicies --> ReturnPerms
```

**Sources:** [console/app/models/user.js:104-139]()

### getPermissions() Implementation

The permission resolution algorithm follows this sequence:

**Step 1: Direct User Permissions**
```javascript
// Line 108-110
if (this.get('permissions')) {
    permissions.pushObjects(this.get('permissions').toArray());
}
```

**Step 2: Role Permissions**
```javascript
// Line 114-116
if (this.get('role.permissions')) {
    permissions.pushObjects(this.get('role.permissions').toArray());
}
```

**Step 3: Role Policy Permissions**
```javascript
// Line 118-125
if (this.get('role.policies')) {
    for (let i = 0; i < this.get('role.policies').length; i++) {
        const policy = this.get('role.policies').objectAt(i);
        if (policy.get('permissions')) {
            permissions.pushObjects(policy.get('permissions').toArray());
        }
    }
}
```

**Step 4: Direct User Policy Permissions**
```javascript
// Line 129-136
if (this.get('policies')) {
    for (let i = 0; i < this.get('policies').length; i++) {
        const policy = this.get('policies').objectAt(i);
        if (policy.get('permissions')) {
            permissions.pushObjects(policy.get('permissions').toArray());
        }
    }
}
```

**Sources:** [console/app/models/user.js:104-138]()

---

## Admin User Management

### Admin Organization User Interface

System administrators can manage users within organizations through a nested routing structure. The admin interface provides user listing, impersonation, and password management capabilities.

**Admin User Routes:**

| Route Name | Path | Controller |
|------------|------|------------|
| `console.admin.organizations.index` | `/admin/organizations` | Lists all companies |
| `console.admin.organizations.index.users` | `/admin/organizations/:id/users` | `ConsoleAdminOrganizationsIndexUsersController` |

**Sources:** [console/app/controllers/console/admin/organizations/index/users.js:7]()

### User Management Table Configuration

The users table in the admin panel displays the following columns:

```mermaid
graph LR
    UsersTable["User Management Table"]
    
    subgraph Columns["Table Columns"]
        NameCol["Name Column<br/>valuePath: 'name'"]
        RoleCol["Role Column<br/>valuePath: 'roleName'"]
        PhoneCol["Phone Column<br/>valuePath: 'phone'"]
        EmailCol["Email Column<br/>valuePath: 'email'"]
        StatusCol["Status Column<br/>cellComponent: 'table/cell/status'"]
        ActionsCol["Actions Dropdown<br/>cellComponent: 'table/cell/dropdown'"]
    end
    
    subgraph Actions["Admin Actions"]
        Impersonate["Impersonate User<br/>fn: impersonateUser"]
        ChangePassword["Change Password<br/>fn: changeUserPassword"]
    end
    
    UsersTable --> Columns
    ActionsCol --> Actions
```

**Sources:** [console/app/controllers/console/admin/organizations/index/users.js:70-119]()

### User Impersonation

Administrators can impersonate users to access the system from their perspective. The impersonation flow:

```mermaid
sequenceDiagram
    participant Admin
    participant AdminController["ConsoleAdminOrganizationsIndexUsersController"]
    participant FetchService["fetch Service"]
    participant API["Laravel API<br/>/auth/impersonate"]
    participant SessionService["session Service"]
    participant Router
    
    Admin->>AdminController: Click "Impersonate" action
    AdminController->>FetchService: POST /auth/impersonate {user.id}
    FetchService->>API: Request impersonation token
    API->>API: Generate impersonation token
    API->>FetchService: Return {token}
    FetchService->>AdminController: Receive token
    AdminController->>Router: transitionTo('console')
    AdminController->>SessionService: manuallyAuthenticate(token)
    SessionService->>SessionService: Update session with new token
    AdminController->>Admin: Notify: "Now impersonating {email}"
    AdminController->>Admin: Reload window (600ms delay)
```

**Implementation:** [console/app/controllers/console/admin/organizations/index/users.js:127-143]()

### Admin Password Management

Administrators can change passwords for users via a modal dialog:

```javascript
@action changeUserPassword(user) {
    this.modalsManager.show('modals/change-user-password', {
        keepOpen: true,
        user,
    });
}
```

**Sources:** [console/app/controllers/console/admin/organizations/index/users.js:150-155]()

---

## System Administration Features

Beyond user management, the admin console includes system-level monitoring tools like the **Schedule Monitor**.

### Schedule Monitor Task Logs

The system tracks scheduled tasks and their execution logs. This is managed via the `ConsoleAdminScheduleMonitorLogsController`.

```mermaid
graph TD
    ScheduleRoute["ConsoleAdminScheduleMonitorRoute"]
    LogsRoute["ConsoleAdminScheduleMonitorLogsRoute"]
    LogsController["ConsoleAdminScheduleMonitorLogsController"]
    FetchService["fetch Service"]
    
    ScheduleRoute -->|"GET schedule-monitor/tasks"| FetchService
    LogsRoute -->|"GET schedule-monitor/:id"| FetchService
    LogsController -->|"reload Task"| FetchService
    FetchService -->|"GET schedule-monitor/:id/logs"| API["Laravel API"]
```

**Implementation:**
- **Route:** [console/app/routes/console/admin/schedule-monitor.js:4-10]()
- **Logs Controller:** [console/app/controllers/console/admin/schedule-monitor/logs.js:7-65]()
- **Template:** [console/app/templates/console/admin/schedule-monitor/logs.hbs:1-36]()

**Sources:** [console/app/routes/console/admin/schedule-monitor/logs.js:1-14](), [console/app/controllers/console/admin/schedule-monitor/logs.js:38-40]()

---

## Summary

The User model and permissions system in Fleetbase provides:

- **Multi-tenant architecture** with organization-based isolation via `company_uuid` [console/app/models/user.js:12]().
- **Role-based access control** with granular permissions aggregated from roles and policies [console/app/models/user.js:104-139]().
- **Session management** including impersonation capabilities for system administrators [console/app/controllers/console/admin/organizations/index/users.js:127-143]().
- **System Monitoring** for scheduled tasks and administrative logs [console/app/routes/console/admin/schedule-monitor/logs.js:11-13]().

The system is designed to scale across organizations while maintaining security boundaries and providing flexible permission models for different use cases.

---

# Page: Core Features

# Core Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/app/controllers/console/notifications.js](console/app/controllers/console/notifications.js)
- [console/app/instance-initializers/initialize-widgets.js](console/app/instance-initializers/initialize-widgets.js)
- [console/app/instance-initializers/load-extensions.js](console/app/instance-initializers/load-extensions.js)
- [console/app/models/dashboard-widget.js](console/app/models/dashboard-widget.js)
- [console/app/models/dashboard.js](console/app/models/dashboard.js)
- [console/app/models/notification.js](console/app/models/notification.js)
- [console/app/routes/console/notifications.js](console/app/routes/console/notifications.js)
- [console/app/templates/console/home.hbs](console/app/templates/console/home.hbs)
- [console/app/templates/console/notifications.hbs](console/app/templates/console/notifications.hbs)
- [console/tests/integration/components/notification-list-test.js](console/tests/integration/components/notification-list-test.js)
- [console/tests/integration/components/notifications-list-test.js](console/tests/integration/components/notifications-list-test.js)

</details>



## Introduction

This page documents the core user-facing features and functionality within the Fleetbase console. These features provide essential capabilities for managing logistics operations, user accounts, organizations, and system administration. The core features are built into the platform and available across all Fleetbase installations.

## Feature Overview

The Fleetbase console provides several core features that work together to create a comprehensive logistics management interface:

```mermaid
flowchart TB
    subgraph "Core Console Features"
        direction TB
        DashboardSystem["Dashboard & Widgets"]
        AccountManagement["Account Management"]
        OrganizationSettings["Organization Settings"]
        AdminFeatures["Admin Features"]
        NotificationSystem["Notifications"]
        BrandingCustomization["Branding & Customization"]
        TwoFactorAuth["Two-Factor Authentication"]
        Internationalization["Internationalization (i18n)"]
        
        DashboardSystem --- AccountManagement
        AccountManagement --- OrganizationSettings
        OrganizationSettings --- AdminFeatures
        AdminFeatures --- BrandingCustomization
        NotificationSystem --- TwoFactorAuth
        TwoFactorAuth --- Internationalization
    end
```

Sources: [console/app/templates/console/home.hbs:1-7](), [console/app/models/dashboard.js:1-97](), [console/app/controllers/console/notifications.js:1-188]()

## Core Service Architecture

The Fleetbase console is built on a service-oriented architecture that provides shared functionality across all features:

Core Services Implementation
```mermaid
graph TB
    subgraph "Ember Services"
        UniverseService["universe service"]
        FetchService["fetch service"]
        NotificationsService["notifications service"]
        StoreService["store service"]
        SocketService["socket service"]
        
        UniverseService -->|"manages"| DashboardWidgets["Dashboard Widgets"]
        FetchService -->|"handles"| APIRequests["API Requests"]
        NotificationsService -->|"displays"| UserFeedback["User Feedback"]
        StoreService -->|"persists"| NotificationModel["Notification Model"]
        SocketService -->|"triggers"| RealTimeEvents["Real-Time Events"]
    end
    
    subgraph "Core Controllers"
        NotificationsController["NotificationsController"]
        ConsoleHome["Console Home"]
        
        NotificationsController -->|"uses"| UniverseService
        NotificationsController -->|"uses"| FetchService
        NotificationsController -->|"uses"| SocketService
    end
```

Sources: [console/app/controllers/console/notifications.js:15-51](), [console/app/instance-initializers/initialize-widgets.js:9-15](), [console/app/models/dashboard.js:53-55]()

## Dashboard and Widget System

The Dashboard system provides a customizable interface for users to monitor operations. It consists of dashboards populated with widgets that are registered during application initialization.

For details, see [Dashboard and Widgets](#5.1).

### Dashboard System Architecture
```mermaid
graph TD
    subgraph "Dashboard Data Model"
        DashboardModel["DashboardModel"]
        DashboardWidgetModel["DashboardWidgetModel"]
        
        DashboardModel -->|"hasMany"| DashboardWidgetModel
        DashboardWidgetModel -->|"belongsTo"| DashboardModel
    end
    
    subgraph "Initialization Logic"
        InitializeWidgets["initialize-widgets.js"]
        LoadExtensions["load-extensions.js"]
        WidgetService["universe/widget-service"]
        
        LoadExtensions -->|"runs before"| InitializeWidgets
        InitializeWidgets -->|"calls registerWidgets"| WidgetService
    end
    
    subgraph "Registry"
        WidgetContract["Widget Contract"]
        DefaultWidgets["Default Widgets (Blog, Github)"]
        
        InitializeWidgets -->|"instantiates"| WidgetContract
        WidgetContract -->|"defines"| DefaultWidgets
    end
```

### Key Components
*   **DashboardModel**: Manages widgets via `addWidget()` and `removeWidget()` methods [console/app/models/dashboard.js:52-89]().
*   **Widget Registration**: Occurs in `initialize-widgets.js` after extensions are loaded [console/app/instance-initializers/initialize-widgets.js:43-47]().
*   **Default Widgets**: Includes the "Fleetbase Blog" and "Github Card" widgets [console/app/instance-initializers/initialize-widgets.js:18-37]().

Sources: [console/app/models/dashboard.js:6-100](), [console/app/models/dashboard-widget.js:5-58](), [console/app/instance-initializers/initialize-widgets.js:1-47]()

## Notifications System

The notifications system handles real-time delivery and management of user alerts. It utilizes WebSockets for live updates and provides a centralized interface for bulk actions.

For details, see [Notifications System](#5.2).

### Notifications Architecture
```mermaid
graph TD
    subgraph "Notification Entities"
        NotificationModel["NotificationModel"]
        NotificationsController["NotificationsController"]
        NotificationsRoute["ConsoleNotificationsRoute"]
    end
    
    subgraph "Event Flow"
        Universe["universe service"]
        Socket["socket service"]
        
        Socket -->|"receives"| NotificationEvent["notification.received"]
        NotificationEvent -->|"triggers"| Universe
        Universe -->|"refreshes"| NotificationsRoute
    end
    
    subgraph "Actions"
        BulkDelete["bulk-delete"]
        MarkRead["mark-as-read"]
        
        NotificationsController -->|"calls"| BulkDelete
        NotificationsController -->|"calls"| MarkRead
    end
```

### Key Functionality
*   **Real-time Updates**: The `NotificationsController` listens for `notification.received` events on the `universe` service to refresh the model [console/app/controllers/console/notifications.js:96-100]().
*   **Bulk Management**: Supports `selectAll`, `delete`, and `read` (mark as read) actions for multiple notifications [console/app/controllers/console/notifications.js:121-173]().
*   **Persistence**: Notifications are represented by the `NotificationModel`, which tracks `read_at` and `created_at` timestamps [console/app/models/notification.js:5-52]().

Sources: [console/app/controllers/console/notifications.js:9-188](), [console/app/models/notification.js:1-52](), [console/app/templates/console/notifications.hbs:1-51]()

## Account and Settings Management

Fleetbase provides comprehensive tools for users to manage their profiles and for organizations to configure their environment, including branding and security preferences.

For details, see [Account and Settings Management](#5.3).

### Management Features
*   **Profile Management**: Users can update personal details and preferences.
*   **Organization Switching**: Allows users to move between different company contexts.
*   **Security**: Enforcement of security policies like Two-Factor Authentication (2FA) [console/app/templates/console/home.hbs:3-3]().

Sources: [console/app/templates/console/home.hbs:1-7]()

## Internationalization (i18n)

The platform supports multiple languages and locales through a centralized i18n system. This ensures that all UI elements, including notifications and dashboard widgets, are localizable.

For details, see [Internationalization](#5.4).

### i18n Implementation
*   **Translation Helpers**: The `t` helper is used extensively in templates for localizing strings (e.g., `{{t "common.notifications"}}`) [console/app/templates/console/notifications.hbs:1-1]().
*   **Dynamic Content**: Notification data subjects and messages are handled through the notification model's data attribute [console/app/templates/console/notifications.hbs:26-27]().

Sources: [console/app/templates/console/notifications.hbs:1-49](), [console/app/models/notification.js:11-11]()

---

# Page: Dashboard and Widgets

# Dashboard and Widgets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/app/components/dashboard/count.hbs](console/app/components/dashboard/count.hbs)
- [console/app/components/dashboard/metric.hbs](console/app/components/dashboard/metric.hbs)
- [console/app/components/dashboard/metric.js](console/app/components/dashboard/metric.js)
- [console/app/components/github-card.hbs](console/app/components/github-card.hbs)
- [console/app/instance-initializers/initialize-widgets.js](console/app/instance-initializers/initialize-widgets.js)
- [console/app/instance-initializers/load-extensions.js](console/app/instance-initializers/load-extensions.js)
- [console/app/models/dashboard-widget.js](console/app/models/dashboard-widget.js)
- [console/app/models/dashboard.js](console/app/models/dashboard.js)
- [console/app/serializers/dashboard-widget.js](console/app/serializers/dashboard-widget.js)
- [console/app/serializers/dashboard.js](console/app/serializers/dashboard.js)
- [console/app/templates/console/home.hbs](console/app/templates/console/home.hbs)
- [console/tests/unit/serializers/dashboard-test.js](console/tests/unit/serializers/dashboard-test.js)
- [console/tests/unit/serializers/dashboard-widget-test.js](console/tests/unit/serializers/dashboard-widget-test.js)

</details>



## Purpose and Scope

This document covers the customizable dashboard system in Fleetbase's console frontend, including the widget architecture, dashboard management, and the extensible widget registry. The dashboard provides users with a configurable interface displaying various information panels (widgets) in a grid-based layout.

For user interface components and general frontend architecture, see [Frontend Architecture](#2.2). For extension development and the package system that enables custom widgets, see [Extension and Package System](#2.3).

## Dashboard Data Model

The dashboard system is built around two primary Ember Data models that define the relationship between dashboards and their constituent widgets.

Title: Dashboard Entity Relationship
```mermaid
erDiagram
    "DashboardModel" ||--o{ "DashboardWidgetModel" : contains
    "DashboardModel" {
        string id
        string company_uuid
        string user_uuid
        string name
        string extension
        boolean is_default
        array tags
        object options
        object meta
        date created_at
        date updated_at
    }
    "DashboardWidgetModel" {
        string id
        string dashboard_uuid
        string name
        string component
        object grid_options
        object options
        date created_at
        date updated_at
    }
```

### DashboardModel

Located at [console/app/models/dashboard.js:6-100](), this model extends Ember Data `Model` and includes:

**Relationships:**
- `widgets`: `hasMany` relationship to `dashboard-widget` models (async: false for eager loading) [console/app/models/dashboard.js:12]()

**Attributes:**
- `company_uuid`, `user_uuid`: Foreign keys for ownership [console/app/models/dashboard.js:8-9]()
- `name`: Dashboard display name [console/app/models/dashboard.js:15]()
- `extension`: Extension identifier (e.g., `"core"`) [console/app/models/dashboard.js:16]()
- `is_default`: Boolean flag for default dashboard [console/app/models/dashboard.js:17]()
- `tags`: Array of tag strings [console/app/models/dashboard.js:18]()
- `options`: Object for dashboard-level configuration [console/app/models/dashboard.js:19]()
- `meta`: Object for metadata storage [console/app/models/dashboard.js:20]()

**Methods:**
- `addWidget(widget)`: Creates and persists a new widget to this dashboard [console/app/models/dashboard.js:52-69]()
- `removeWidget(widget)`: Removes and destroys a widget from this dashboard [console/app/models/dashboard.js:71-89]()
- `getRegistry()`: Retrieves the dashboard widget registry from the universe service [console/app/models/dashboard.js:91-99]()

### DashboardWidgetModel

Located at [console/app/models/dashboard-widget.js:5-58](), this model includes:

**Relationships:**
- `dashboard`: `belongsTo` relationship to parent dashboard [console/app/models/dashboard-widget.js:10]()

**Attributes:**
- `dashboard_uuid`: Foreign key to parent dashboard [console/app/models/dashboard-widget.js:7]()
- `name`: Widget instance name [console/app/models/dashboard-widget.js:13]()
- `component`: Ember component name to render [console/app/models/dashboard-widget.js:14]()
- `grid_options`: Object defining grid layout properties (`w`, `h`, `minW`, `minH`) [console/app/models/dashboard-widget.js:15]()
- `options`: Object for widget-specific configuration [console/app/models/dashboard-widget.js:16]()

**Methods:**
- `updateProperties(properties)`: Updates widget properties and persists to backend via `this.save()` [console/app/models/dashboard-widget.js:54-57]()

Sources: [console/app/models/dashboard.js:1-100](), [console/app/models/dashboard-widget.js:1-58]()

## Widget Registry System

The widget system operates through a centralized registry managed by the `universe/widget-service`. This registry maintains collections of available widgets that can be added to dashboards.

Title: Widget Registration Flow
```mermaid
graph TB
    subgraph "Widget Registration Flow"
        INITIALIZER["initialize-widgets.js"]
        APP_INSTANCE["appInstance"]
        WIDGET_SERVICE["universe/widget-service"]
        WIDGET_CONTRACT["Widget (@fleetbase/ember-core/contracts)"]
        DASHBOARD_MODEL["DashboardModel"]
    end
    
    INITIALIZER -->|"lookup('service:universe/widget-service')"| APP_INSTANCE
    APP_INSTANCE -->|returns| WIDGET_SERVICE
    INITIALIZER -->|"new Widget({...})"| WIDGET_CONTRACT
    INITIALIZER -->|"registerDashboard('dashboard')"| WIDGET_SERVICE
    INITIALIZER -->|"registerWidgets('dashboard', widgets)"| WIDGET_SERVICE
    DASHBOARD_MODEL -->|"getRegistry()"| WIDGET_SERVICE
    DASHBOARD_MODEL -->|"lookup('service:universe')"| APP_INSTANCE
```

The widget registration occurs during application initialization through the `initialize-widgets` instance initializer, which runs **after** the `load-extensions` initializer completes [console/app/instance-initializers/initialize-widgets.js:45]().

1. The initializer looks up `service:universe/widget-service` [console/app/instance-initializers/initialize-widgets.js:10]()
2. Registers the dashboard with `widgetService.registerDashboard('dashboard')` [console/app/instance-initializers/initialize-widgets.js:15]()
3. Creates `Widget` instances using the `Widget` contract [console/app/instance-initializers/initialize-widgets.js:19-37]()
4. Registers the widget array with `widgetService.registerWidgets('dashboard', widgets)` [console/app/instance-initializers/initialize-widgets.js:40]()

Sources: [console/app/instance-initializers/initialize-widgets.js:1-47](), [console/app/instance-initializers/load-extensions.js:1-20](), [console/app/models/dashboard.js:91-99]()

## Default Widgets

Fleetbase includes two default widgets registered during application startup:

| Widget ID | Name | Component | Description | Grid Size |
|-----------|------|-----------|-------------|-----------|
| `fleetbase-blog` | Fleetbase Blog | `fleetbase-blog` | Lists latest news and events | 8x9 (min 8x9) |
| `fleetbase-github-card` | Github Card | `github-card` | Displays current Github stats | 4x8 (min 4x8) |

The GitHub card widget (`github-card`) fetches data from the official repository and displays stats like stars, watchers, and forks [console/app/components/github-card.hbs:8-46]().

Sources: [console/app/instance-initializers/initialize-widgets.js:18-37](), [console/app/components/github-card.hbs:1-49]()

## Metric and Count Widgets

The system provides specialized components for displaying metrics and counts.

### MetricComponent
The `MetricComponent` [console/app/components/dashboard/metric.js:8]() handles data fetching for dashboard sections. It uses `ember-concurrency` tasks to load data from an endpoint defined in `args.options.endpoint` [console/app/components/dashboard/metric.js:22-38]().

### Dynamic Rendering
The metric template dynamically renders sub-widgets using the `{{component}}` helper based on the widget's component name [console/app/components/dashboard/metric.hbs:14-16](). Common sub-components include `Dashboard::Count` [console/app/components/dashboard/count.hbs:1]().

Title: Metric Data Flow
```mermaid
sequenceDiagram
    participant MC as "MetricComponent"
    participant FETCH as "Fetch Service"
    participant API as "API Endpoint"
    participant TPL as "metric.hbs"

    MC->>MC: "loadDashboard.perform()"
    MC->>FETCH: "get(options.endpoint)"
    FETCH->>API: "GET /v1/..."
    API-->>FETCH: "JSON Dashboard Data"
    FETCH-->>MC: "dashboards[]"
    MC->>TPL: "Set this.dashboard"
    TPL->>TPL: "each this.dashboard.widgets"
    TPL->>TPL: "render 'dashboard/' + widget.component"
```

Sources: [console/app/components/dashboard/metric.js:8-39](), [console/app/components/dashboard/metric.hbs:1-18](), [console/app/components/dashboard/count.hbs:1-6]()

## Widget Lifecycle and Persistence

The dashboard widget system manages widget instances through Ember Data models with full CRUD persistence.

### Adding Widgets
The `addWidget(widget)` method on `DashboardModel` [console/app/models/dashboard.js:52]() creates a `dashboard-widget` record in the store and calls `.save()` to persist it to the backend [console/app/models/dashboard.js:55-59]().

### Removing Widgets
The `removeWidget(widget)` method [console/app/models/dashboard.js:71]() looks up the record via `peekRecord` and calls `destroyRecord()` to perform a `DELETE` request to the API [console/app/models/dashboard.js:74-79]().

Sources: [console/app/models/dashboard.js:52-89]()

## Main Dashboard Template

The main dashboard interface is rendered through the console home route template.

### Template Structure
Located at [console/app/templates/console/home.hbs:1-7](), the template provides:
1. **Security Alert**: `TwoFaEnforcementAlert` component [console/app/templates/console/home.hbs:3]()
2. **Dashboard Component**: Rendered with `@extension="core"` [console/app/templates/console/home.hbs:4]()
3. **Wormhole Target**: DOM element `#console-home-wormhole` for dynamic content injection [console/app/templates/console/home.hbs:7]()

Sources: [console/app/templates/console/home.hbs:1-7]()

---

# Page: Notifications System

# Notifications System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/app/components/configure/notification-channels.js](console/app/components/configure/notification-channels.js)
- [console/app/controllers/console/notifications.js](console/app/controllers/console/notifications.js)
- [console/app/controllers/console/settings/notifications.js](console/app/controllers/console/settings/notifications.js)
- [console/app/initializers/load-socketcluster-client.js](console/app/initializers/load-socketcluster-client.js)
- [console/app/models/category.js](console/app/models/category.js)
- [console/app/models/custom-field-value.js](console/app/models/custom-field-value.js)
- [console/app/models/custom-field.js](console/app/models/custom-field.js)
- [console/app/models/notification.js](console/app/models/notification.js)
- [console/app/routes/console/notifications.js](console/app/routes/console/notifications.js)
- [console/app/routes/console/settings/notifications.js](console/app/routes/console/settings/notifications.js)
- [console/app/templates/console/notifications.hbs](console/app/templates/console/notifications.hbs)
- [console/app/templates/console/settings/notifications.hbs](console/app/templates/console/settings/notifications.hbs)
- [console/tests/integration/components/notification-list-test.js](console/tests/integration/components/notification-list-test.js)
- [console/tests/integration/components/notifications-list-test.js](console/tests/integration/components/notifications-list-test.js)
- [console/tests/unit/models/custom-field-test.js](console/tests/unit/models/custom-field-test.js)
- [console/tests/unit/models/custom-field-value-test.js](console/tests/unit/models/custom-field-value-test.js)

</details>



## Purpose and Scope

The Notifications System manages the creation, delivery, storage, and display of notifications to users across multiple channels within Fleetbase. This system provides in-app notifications, email notifications, push notifications, and real-time WebSocket-based notification delivery. This document covers the notification channel configuration, delivery mechanisms, user preference management, and the frontend notification display components.

---

## Notification Architecture Overview

The Notifications System is built on Laravel's notification infrastructure with custom extensions for multi-channel delivery and real-time updates via SocketCluster.

```mermaid
graph TB
    subgraph "Frontend - Ember.js Console"
        NotifRoute["ConsoleNotificationsRoute<br/>console/app/routes/console/notifications.js"]
        NotifController["NotificationsController<br/>console/app/controllers/console/notifications.js"]
        NotifTemplate["notifications.hbs<br/>console/app/templates/console/notifications.hbs"]
        NotifModel["NotificationModel<br/>console/app/models/notification.js"]
        UniverseSvc["Universe Service<br/>(Event Bus)"]
    end
    
    subgraph "Backend - Laravel API"
        NotifController_API["NotificationsController"]
        NotifRegistry["Notification Registry"]
    end
    
    subgraph "Notification Channels"
        DatabaseChannel["Database Channel<br/>notifications table"]
        MailChannel["Mail Channel"]
        BroadcastChannel["Broadcast Channel"]
        PushChannel["Push Notification Channel<br/>APN / Firebase"]
    end
    
    subgraph "Delivery Infrastructure"
        SocketCluster["SocketCluster<br/>Port 38000"]
        MailService["Mail Service<br/>SES/SMTP"]
        PushService["Push Notification Service<br/>FCM/APNS"]
        DatabaseStore[("MySQL Database<br/>notifications table")]
    end
    
    NotifRoute --> NotifController
    NotifController --> NotifTemplate
    NotifTemplate --> NotifModel
    UniverseSvc -- "notification.received" --> NotifController
    
    NotifController --> NotifController_API
    NotifController_API --> DatabaseChannel
    NotifController_API --> MailChannel
    NotifController_API --> BroadcastChannel
    NotifController_API --> PushChannel
    
    DatabaseChannel --> DatabaseStore
    MailChannel --> MailService
    BroadcastChannel --> SocketCluster
    PushChannel --> PushService
    
    SocketCluster -- "WebSocket Event" --> UniverseSvc
    NotifModel -- "markAsRead()" --> NotifController_API
```

**Sources:** [console/app/controllers/console/notifications.js:9-43](), [console/app/routes/console/notifications.js:7-27](), [console/app/models/notification.js:5-52]()

---

## Notification Channels Configuration

Fleetbase supports multiple notification delivery channels, configurable via the console settings.

### Push Notifications (APN & Firebase)
The `ConfigureNotificationChannelsComponent` handles the configuration for Apple Push Notification service (APN) and Firebase Cloud Messaging (FCM).

*   **APN Configuration:** Includes `key_id`, `team_id`, `app_bundle_id`, and `private_key_path` [console/app/components/configure/notification-channels.js:16-25]().
*   **Firebase Configuration:** Managed via service account `credentials` [console/app/components/configure/notification-channels.js:26-28]().
*   **Testing:** The `test()` action allows sending a test push notification with a custom title and message to specific tokens [console/app/components/configure/notification-channels.js:153-171]().

### SMS Notification Settings
Organization-wide SMS settings are managed in the notification settings controller.
*   **Alphanumeric Sender ID:** Companies can enable a custom sender ID (up to 11 characters) for SMS branding [console/app/controllers/console/settings/notifications.js:37-58]().
*   **Toggle:** Controlled via `alpha_numeric_sender_id_enabled` in company options [console/app/controllers/console/settings/notifications.js:37-40]().

**Sources:** [console/app/components/configure/notification-channels.js:1-172](), [console/app/controllers/console/settings/notifications.js:37-58](), [console/app/templates/console/settings/notifications.hbs:31-44]()

---

## User Notification Preferences

Users and organizations can define which "notifiables" (recipients) receive specific notification types.

### Registry and Notifiables
The system fetches a registry of available notifications and a list of valid notifiable entities (e.g., specific users or roles) [console/app/routes/console/settings/notifications.js:10-15]().

### Preference Mapping
The `ConsoleSettingsNotificationsController` maps notification definitions to transport methods:
*   **Transport Methods:** Default to `email` and `sms` [console/app/controllers/console/settings/notifications.js:14]().
*   **Key Generation:** Uses `createNotificationKey` to uniquely identify settings for a specific notification type [console/app/controllers/console/settings/notifications.js:68]().
*   **Storage:** Settings are persisted via the `notifications/save-settings` API endpoint [console/app/controllers/console/settings/notifications.js:105-115]().

**Sources:** [console/app/routes/console/settings/notifications.js:10-24](), [console/app/controllers/console/settings/notifications.js:67-85](), [console/app/templates/console/settings/notifications.hbs:9-29]()

---

## Frontend Notification Management

The `NotificationsController` provides the logic for interacting with the user's notification inbox.

### Key Functions and Actions

| Function | File Reference | Description |
| :--- | :--- | :--- |
| `markNotificationAsRead` | [console/app/controllers/console/notifications.js:182-187]() | Marks a single notification as read and triggers a `notifications.read` universe event. |
| `read` (Bulk) | [console/app/controllers/console/notifications.js:143-160]() | Filters selected unread notifications and sends a `PUT` request to `notifications/mark-as-read`. |
| `delete` (Bulk) | [console/app/controllers/console/notifications.js:121-136]() | Deletes selected notifications via `DELETE` request to `notifications/bulk-delete`. |
| `selectAll` | [console/app/controllers/console/notifications.js:167-173]() | Toggles selection of all notifications in the current model. |

### Real-time Refresh
The controller listens for the `notification.received` event on the `universe` service. When a new notification arrives via WebSockets, the controller refreshes the route's model to display the new item [console/app/controllers/console/notifications.js:97-99]().

**Sources:** [console/app/controllers/console/notifications.js:93-188](), [console/app/templates/console/notifications.hbs:1-51]()

---

## Data Model: Notification

The `NotificationModel` represents the structure of a notification stored in the database.

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `data` | `raw` | Contains the payload (subject, message, etc.) [console/app/models/notification.js:11](). |
| `read_at` | `date` | Timestamp when the notification was viewed [console/app/models/notification.js:15](). |
| `created_at` | `date` | Timestamp when the notification was generated [console/app/models/notification.js:16](). |

### Computed Properties
*   **`createdAgo`**: Uses `date-fns` to provide a human-readable relative time (e.g., "3 minutes ago") [console/app/models/notification.js:19-21]().
*   **`unread`**: Returns true if `read_at` is null [console/app/models/notification.js:39-41]().

**Sources:** [console/app/models/notification.js:1-52]()

---

## Real-Time Notification Delivery

Real-time notifications are delivered through the SocketCluster WebSocket server.

```mermaid
sequenceDiagram
    participant API as "Laravel API"
    participant SC as "SocketCluster (Port 38000)"
    participant Uni as "Universe Service (Ember)"
    participant Ctrl as "NotificationsController"

    API->>SC: Broadcast Notification Event
    SC->>Uni: Emit 'notification.received'
    Uni->>Ctrl: Trigger universe.on('notification.received')
    Ctrl->>Ctrl: this.router.refresh()
```

**Sources:** [console/app/controllers/console/notifications.js:97-99](), [console/app/initializers/load-socketcluster-client.js]() (referenced by name).

---

# Page: Account and Settings Management

# Account and Settings Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/config/app.php](api/config/app.php)
- [console/app/controllers/console/account.js](console/app/controllers/console/account.js)
- [console/app/controllers/console/account/auth.js](console/app/controllers/console/account/auth.js)
- [console/app/controllers/console/account/index.js](console/app/controllers/console/account/index.js)
- [console/app/controllers/console/account/organizations.js](console/app/controllers/console/account/organizations.js)
- [console/app/controllers/console/admin.js](console/app/controllers/console/admin.js)
- [console/app/controllers/console/settings.js](console/app/controllers/console/settings.js)
- [console/app/controllers/console/settings/auth.js](console/app/controllers/console/settings/auth.js)
- [console/app/controllers/console/settings/index.js](console/app/controllers/console/settings/index.js)
- [console/app/routes/console/account/organizations.js](console/app/routes/console/account/organizations.js)
- [console/app/serializers/user.js](console/app/serializers/user.js)
- [console/app/templates/console/account.hbs](console/app/templates/console/account.hbs)
- [console/app/templates/console/account/auth.hbs](console/app/templates/console/account/auth.hbs)
- [console/app/templates/console/account/index.hbs](console/app/templates/console/account/index.hbs)
- [console/app/templates/console/account/organizations.hbs](console/app/templates/console/account/organizations.hbs)
- [console/app/templates/console/settings.hbs](console/app/templates/console/settings.hbs)
- [console/app/templates/console/settings/auth.hbs](console/app/templates/console/settings/auth.hbs)
- [console/app/templates/console/settings/index.hbs](console/app/templates/console/settings/index.hbs)
- [console/app/utils/get-two-fa-methods.js](console/app/utils/get-two-fa-methods.js)
- [console/fleetbase.config.json](console/fleetbase.config.json)

</details>



This document describes the user account and organization settings management system in Fleetbase. It covers personal profile management, authentication security (including 2FA), organization-level branding, and the mechanism for switching between multiple organization contexts.

---

## Overview

The Fleetbase console categorizes settings into two primary domains:

1.  **User Account Settings**: Personal identity, contact information, regional preferences (timezone/locale), and security credentials. Managed via the `ConsoleAccountIndexController` [console/app/controllers/console/account/index.js:9-158]().
2.  **Organization Settings**: Company-wide metadata, currency defaults, and branding assets (logos/backdrops). Managed via the `ConsoleSettingsIndexController` [console/app/controllers/console/settings/index.js]().

---

## Data Flow and Serialization

The system uses Ember Data to synchronize settings between the frontend and the Laravel-based API. To protect sensitive data and prevent state corruption, a custom `UserSerializer` is employed.

### User Data Lifecycle

```mermaid
graph TD
    subgraph "Frontend (Ember.js)"
        Store["DS.Store"]
        Controller["ConsoleAccountIndexController"]
        Serializer["UserSerializer"]
    end

    subgraph "Backend (Laravel API)"
        API["UsersController"]
        DB[("Database: users table")]
    end

    Controller -- "user.save()" --> Serializer
    Serializer -- "serialize()" --> API
    API -- "update" --> DB
    DB -- "payload" --> API
    API -- "JSON API" --> Serializer
    Serializer -- "normalize()" --> Store

    class Store,Controller,Serializer frontend;
    class API,DB backend;
```

**Sources**: [console/app/serializers/user.js:4-62](), [console/app/controllers/console/account/index.js:90-113]()

### Key Serialization Logic
The `UserSerializer` implements specific guards:
*   **Sensitive Fields**: The `serialize` method explicitly deletes `password`, `email_verified_at`, and server-managed timestamps before sending data to the API [console/app/serializers/user.js:45-61]().
*   **Partial Updates**: The `normalize` method prevents incoming partial payloads from overwriting existing data in the store, specifically preserving the `avatar_url` if the incoming value is null [console/app/serializers/user.js:22-39]().

---

## User Profile Management

Users manage their identity through the `console.account.index` route.

### Profile Attributes
The profile interface [console/app/templates/console/account/index.hbs:35-57]() allows editing:
*   **Name & Email**: Basic identity fields. Changing the email triggers a password validation requirement [console/app/controllers/console/account/index.js:98-100]().
*   **Phone**: Integrated with `PhoneInput` for international formatting [console/app/templates/console/account/index.hbs:38-40]().
*   **Timezone**: Loaded dynamically from the `lookup/timezones` API endpoint [console/app/controllers/console/account/index.js:139-145]().

### Avatar Management
Avatars are handled as file uploads. The `uploadNewPhoto` action [console/app/controllers/console/account/index.js:63-82]() uses the `fetch` service to upload to a specific path: `uploads/{company_uuid}/users/{user_slug}`. Once uploaded, the `avatar_uuid` and `avatar_url` are updated on the user model and persisted.

---

## Authentication and Security Settings

Security settings are managed in the `ConsoleAccountAuthController` [console/app/controllers/console/account/auth.js:14-212]().

### Password Change Flow
Changing a password requires validating the current password via a modal [console/app/controllers/console/account/auth.js:147-158](). Upon validation, the new password is sent to the `users/change-password` endpoint [console/app/controllers/console/account/auth.js:128-131]().

### Two-Factor Authentication (2FA)
The system supports 2FA if enabled globally in the system configuration.

| Component | Logic |
| :--- | :--- |
| **System Config** | Loaded from `two-fa/config` [console/app/controllers/console/account/auth.js:199-211](). |
| **User Settings** | Loaded/Saved via `users/two-fa` [console/app/controllers/console/account/auth.js:166-192](). |
| **Methods** | Retrieved via `getTwoFaMethods` utility [console/app/controllers/console/account/auth.js:60](). |

---

## Organization Management

Users can belong to multiple organizations and manage settings for those they own.

### Organization Settings
The `console.settings.index` template [console/app/templates/console/settings/index.hbs:1-72]() provides forms for:
*   **Metadata**: Name, description, and public ID [console/app/templates/console/settings/index.hbs:8-19]().
*   **Regional Defaults**: Default currency and timezone for the organization [console/app/templates/console/settings/index.hbs:13-18]().
*   **Branding**: Uploading a `logo` and `backdrop` which are stored as file relationships [console/app/templates/console/settings/index.hbs:26-68]().

### Organization Switching
The `ConsoleAccountOrganizationsController` handles the logic for moving between company contexts.

```mermaid
sequenceDiagram
    participant User
    participant Controller as "ConsoleAccountOrganizationsController"
    participant API as "API (auth/switch-organization)"
    
    User->>Controller: switchOrganization(org)
    Controller->>User: Show confirm modal
    User->>Controller: Confirm
    Controller->>API: POST { next: org.uuid }
    API-->>Controller: 200 OK
    Controller->>Controller: flushRequestCache()
    Controller->>User: window.location.reload()
```

**Sources**: [console/app/controllers/console/account/organizations.js:81-107]()

### Leaving and Deleting Organizations
*   **Leaving**: A user can leave an organization unless it is their only one [console/app/controllers/console/account/organizations.js:21-23]().
*   **Ownership Transfer**: If an owner tries to leave an organization with other members, they must transfer ownership first [console/app/controllers/console/account/organizations.js:47-57]().
*   **Deletion**: Owners can delete organizations, which permanently removes all associated data [console/app/controllers/console/account/organizations.js:109-139]().

---

## Navigation and Menu Service

The settings and account interfaces use the `Universe` menu service to render sidebar items dynamically. This allows extensions to inject their own settings panels [console/app/templates/console/settings.hbs:7-25]().

**Key Sidebar Items**:
*   Organization Settings [console/app/templates/console/settings.hbs:4]()
*   Two-Factor Authentication [console/app/templates/console/settings.hbs:5]()
*   Notification Preferences [console/app/templates/console/settings.hbs:6]()

**Sources**: [console/app/templates/console/settings.hbs:1-29](), [console/app/controllers/console/settings.js:4-7]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TRANSLATING.md](TRANSLATING.md)
- [api/resources/lang/ar/auth.php](api/resources/lang/ar/auth.php)
- [api/resources/lang/ar/pagination.php](api/resources/lang/ar/pagination.php)
- [api/resources/lang/ar/passwords.php](api/resources/lang/ar/passwords.php)
- [api/resources/lang/ar/validation.php](api/resources/lang/ar/validation.php)
- [api/resources/lang/es-mx/auth.php](api/resources/lang/es-mx/auth.php)
- [api/resources/lang/es-mx/pagination.php](api/resources/lang/es-mx/pagination.php)
- [api/resources/lang/es-mx/passwords.php](api/resources/lang/es-mx/passwords.php)
- [api/resources/lang/es-mx/validation.php](api/resources/lang/es-mx/validation.php)
- [api/resources/lang/fa/auth.php](api/resources/lang/fa/auth.php)
- [api/resources/lang/fa/pagination.php](api/resources/lang/fa/pagination.php)
- [api/resources/lang/fa/passwords.php](api/resources/lang/fa/passwords.php)
- [api/resources/lang/fa/validation.php](api/resources/lang/fa/validation.php)
- [api/resources/lang/uz/auth.php](api/resources/lang/uz/auth.php)
- [api/resources/lang/uz/pagination.php](api/resources/lang/uz/pagination.php)
- [api/resources/lang/uz/passwords.php](api/resources/lang/uz/passwords.php)
- [api/resources/lang/uz/validation.php](api/resources/lang/uz/validation.php)
- [console/app/components/fleetbase-blog.hbs](console/app/components/fleetbase-blog.hbs)
- [console/app/components/fleetbase-blog.js](console/app/components/fleetbase-blog.js)
- [console/app/controllers/virtual.js](console/app/controllers/virtual.js)
- [console/app/initializers/load-intl-polyfills.js](console/app/initializers/load-intl-polyfills.js)
- [console/app/instance-initializers/initialize-registries.js](console/app/instance-initializers/initialize-registries.js)
- [console/app/instance-initializers/setup-extensions.js](console/app/instance-initializers/setup-extensions.js)
- [console/translations/bg-bg.yaml](console/translations/bg-bg.yaml)
- [console/translations/en-us.yaml](console/translations/en-us.yaml)
- [console/translations/es-mx.yaml](console/translations/es-mx.yaml)
- [console/translations/fa-ir.yaml](console/translations/fa-ir.yaml)
- [console/translations/pt-br.yaml](console/translations/pt-br.yaml)
- [console/translations/uz-uz.yaml](console/translations/uz-uz.yaml)

</details>



## Purpose and Scope

This document details the internationalization (i18n) system in Fleetbase, which provides multi-language support across the platform. It covers the dual-layer architecture (Laravel API and Ember.js Console), locale management, translation file formats, and the polyfill system for browser compatibility.

---

## System Overview

Fleetbase implements a modular i18n system that handles translations for both the backend API (PHP/Laravel) and the frontend Console (Ember.js). The system is designed to be extensible, allowing core packages and third-party extensions to contribute their own translation strings.

### Key Technologies
- **Frontend**: Uses `ember-intl` for runtime translation lookups and `FormatJS` polyfills for consistent internationalization API support across browsers [console/app/initializers/load-intl-polyfills.js:11-16]().
- **Backend**: Uses standard Laravel localization features with language files stored in PHP arrays [api/resources/lang/fa/auth.php:3-15]().
- **Storage Format**: Frontend translations use **YAML** (`.yaml`) for readability and nested structures [TRANSLATING.md:14-16]().

---

## Console i18n Implementation

The Console application uses `ember-intl` as its primary translation engine. Translations are loaded during the application's initialization phase.

### Polyfill Initialization
To ensure consistent behavior for date, number, and relative time formatting, Fleetbase uses an initializer to load `Intl` polyfills before the application starts.

```mermaid
sequenceDiagram
    participant App as "Ember Application"
    participant Init as "load-intl-polyfills.js"
    participant Poly as "@formatjs Polyfills"
    participant LocaleData as "Locale Data"

    App->>Init: initialize(application)
    Init->>App: deferReadiness()
    par Base Polyfills
        Init->>Poly: loadBasePolyfills()
        Note over Poly: NumberFormat, PluralRules,<br/>DateTimeFormat, RelativeTimeFormat
    and Locale Specific
        Init->>LocaleData: loadLocaleData(lang)
        Note over LocaleData: Dynamic import from @formatjs/intl-*
    end
    Poly-->>Init: Complete
    LocaleData-->>Init: Complete
    Init->>App: advanceReadiness()
```
**Sources:** [console/app/initializers/load-intl-polyfills.js:11-42]()

### Translation File Structure (YAML)
Frontend translations are organized into hierarchical namespaces. The base language is American English (`en-us.yaml`) [TRANSLATING.md:14-15]().

| Namespace | Purpose | Example Key |
| :--- | :--- | :--- |
| `app` | Application metadata | `app.name` |
| `common` | Reusable UI strings | `common.save`, `common.delete` |
| `auth` | Authentication flows | `auth.login.title` |
| `resource` | Model names (Singular/Plural) | `resource.user`, `resource.users` |

**Sources:** [console/translations/en-us.yaml:1-250](), [TRANSLATING.md:42-50]()

---

## API i18n Implementation

The Laravel-based API handles translations for server-side validation messages, authentication errors, and system notifications. These are stored in `api/resources/lang/{locale}/`.

### Data Flow: Natural Language to Code Entity
This diagram illustrates how a localized validation error is resolved in the backend.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["'فیلد :attribute الزامی است.' (Farsi)"]
    end

    subgraph "Code Entity Space"
        ValidationFile["api/resources/lang/fa/validation.php"]
        LangKey["'required' => 'فیلد :attribute الزامی است.'"]
        Validator["Laravel Validator"]
    end

    Validator -->|Lookup Key| ValidationFile
    ValidationFile -->|Retrieve| LangKey
    LangKey -->|Interpolate| UserMsg
```
**Sources:** [api/resources/lang/fa/validation.php:1-110]()

---

## Locale Management

### User and Company Preferences
Locales are managed at both the User and Company levels. The `User` model stores the preferred `locale` [console/app/models/user.js:32](), while the `Company` model tracks the `timezone` and `country` [console/app/models/company.js:32-33]().

### Supported Locales (Partial List)
Fleetbase currently includes translations for:
- **English (US)**: `en-us.yaml` [console/translations/en-us.yaml:1]()
- **Uzbek**: `uz-uz.yaml` [console/translations/uz-uz.yaml:1]()
- **Farsi (Iran)**: `fa-ir.yaml` [console/translations/fa-ir.yaml:1]()
- **Bulgarian**: `bg-bg.yaml` [console/translations/bg-bg.yaml:1]()
- **Portuguese (Brazil)**: `pt-br.yaml` [console/translations/pt-br.yaml:1]()

---

## Extension Translation System

Fleetbase is modular; extensions (Engines) contain their own translation files. When an extension is loaded, its translations are merged into the main application registry.

```mermaid
graph LR
    subgraph "Main App"
        Core["console/translations/"]
    end

    subgraph "Extension: FleetOps"
        FO["fleetops/translations/"]
    end

    subgraph "Extension: Storefront"
        SF["storefront/translations/"]
    end

    Registry["Merged Translation Registry"]

    Core --> Registry
    FO --> Registry
    SF --> Registry
```

**Sources:** [TRANSLATING.md:7-18](), [TRANSLATING.md:80-90]()

---

## Contributing Translations

Contributors follow a standardized process to add or update languages:
1. **Format**: All new files must be in YAML format [TRANSLATING.md:14]().
2. **Placeholders**: Keep dynamic placeholders like `{count}` or `{resource}` intact [TRANSLATING.md:54-55]().
3. **Naming**: Files must follow the `{language}-{region}.yaml` convention (e.g., `zh-cn.yaml`) [TRANSLATING.md:19-24]().

### Translation Patterns
Strings often include logic for pluralization or dynamic resource naming:
- **Interpolation**: `delete-selected-count: "Delete {count} Selected"` [console/translations/en-us.yaml:14]()
- **Resource Loading**: `loading-resource: "Loading {resource}"` [console/translations/en-us.yaml:98]()

**Sources:** [TRANSLATING.md:25-66](), [console/translations/en-us.yaml:1-130]()

---

# Page: Administration

# Administration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/app/controllers/console/admin/organizations/index.js](console/app/controllers/console/admin/organizations/index.js)
- [console/app/controllers/console/admin/organizations/index/users.js](console/app/controllers/console/admin/organizations/index/users.js)
- [console/app/controllers/console/admin/schedule-monitor/logs.js](console/app/controllers/console/admin/schedule-monitor/logs.js)
- [console/app/controllers/console/admin/virtual.js](console/app/controllers/console/admin/virtual.js)
- [console/app/models/company.js](console/app/models/company.js)
- [console/app/routes/console/admin/organizations/index.js](console/app/routes/console/admin/organizations/index.js)
- [console/app/routes/console/admin/schedule-monitor.js](console/app/routes/console/admin/schedule-monitor.js)
- [console/app/routes/console/admin/schedule-monitor/logs.js](console/app/routes/console/admin/schedule-monitor/logs.js)
- [console/app/serializers/company.js](console/app/serializers/company.js)
- [console/app/templates/console/admin.hbs](console/app/templates/console/admin.hbs)
- [console/app/templates/console/admin/organizations/index.hbs](console/app/templates/console/admin/organizations/index.hbs)
- [console/app/templates/console/admin/organizations/index/users.hbs](console/app/templates/console/admin/organizations/index/users.hbs)
- [console/app/templates/console/admin/schedule-monitor.hbs](console/app/templates/console/admin/schedule-monitor.hbs)
- [console/app/templates/console/admin/schedule-monitor/logs.hbs](console/app/templates/console/admin/schedule-monitor/logs.hbs)
- [console/app/templates/console/admin/virtual.hbs](console/app/templates/console/admin/virtual.hbs)

</details>



This document covers the administrative features and interfaces for managing Fleetbase system-wide operations. Administration capabilities include organization management, user oversight, system configuration, and branding customization. These features are accessible via the `console.admin` route namespace and require administrative privileges.

The administration system is implemented primarily in the console application through:
- Admin routes under `console/app/routes/console/admin/` [console/app/routes/console/admin/organizations/index.js:1-20]()
- Admin controllers in `console/app/controllers/console/admin/` [console/app/controllers/console/admin/organizations/index.js:1-155]()
- Admin templates in `console/app/templates/console/admin/` [console/app/templates/console/admin.hbs:1-41]()
- Backend API endpoints with `view: admin` query parameters [console/app/routes/console/admin/organizations/index.js:17-17]()

Sources: [console/app/templates/console/admin.hbs:1-41](), [console/app/controllers/console/admin/organizations/index.js:1-155](), [console/app/routes/console/admin/organizations/index.js:1-20]()

## Administration Architecture

### Route Structure

The admin interface is organized under the `console.admin` route namespace. The sidebar navigation is injected into the main layout using `EmberWormhole` [console/app/templates/console/admin.hbs:3-3]().

| Route | Controller | Purpose |
|-------|-----------|---------|
| `console.admin.index` | - | Admin dashboard overview |
| `console.admin.organizations` | `ConsoleAdminOrganizationsController` | Organization listing and management |
| `console.admin.organizations.index.users` | `ConsoleAdminOrganizationsIndexUsersController` | Organization user management overlay |
| `console.admin.branding` | - | System branding configuration |
| `console.admin.two-fa-settings` | - | Two-factor authentication settings |
| `console.admin.schedule-monitor` | - | Scheduled task monitoring |
| `console.admin.config.services` | - | External services configuration |
| `console.admin.config.mail` | - | Mail system configuration |
| `console.admin.config.filesystem` | - | File storage configuration |
| `console.admin.config.queue` | - | Queue system configuration |
| `console.admin.config.socket` | - | WebSocket configuration |
| `console.admin.config.notification-channels` | - | Push notification configuration |

**Admin Menu Structure Diagram**

```mermaid
graph TB
    AdminRoot["console.admin"]
    
    AdminIndex["console.admin.index"]
    AdminOrgs["console.admin.organizations"]
    AdminOrgUsers["console.admin.organizations.index.users"]
    AdminBrand["console.admin.branding"]
    Admin2FA["console.admin.two-fa-settings"]
    AdminSchedule["console.admin.schedule-monitor"]
    
    ConfigPanel["System Config Panel"]
    ConfigServices["console.admin.config.services"]
    ConfigMail["console.admin.config.mail"]
    ConfigFS["console.admin.config.filesystem"]
    ConfigQueue["console.admin.config.queue"]
    ConfigSocket["console.admin.config.socket"]
    ConfigNotif["console.admin.config.notification-channels"]
    
    VirtualItems["universe.adminMenuItems<br/>(Extension Items)"]
    VirtualPanels["universe.adminMenuPanels<br/>(Extension Panels)"]
    
    AdminRoot --> AdminIndex
    AdminRoot --> AdminOrgs
    AdminOrgs --> AdminOrgUsers
    AdminRoot --> AdminBrand
    AdminRoot --> Admin2FA
    AdminRoot --> AdminSchedule
    AdminRoot --> VirtualItems
    AdminRoot --> VirtualPanels
    
    AdminRoot --> ConfigPanel
    ConfigPanel --> ConfigServices
    ConfigPanel --> ConfigMail
    ConfigPanel --> ConfigFS
    ConfigPanel --> ConfigQueue
    ConfigPanel --> ConfigSocket
    ConfigPanel --> ConfigNotif
```

Sources: [console/app/templates/console/admin.hbs:1-41](), [console/app/controllers/console/admin/organizations/index.js:143-143]()

### Data Flow Architecture

The following diagram illustrates how the Admin console interacts with the backend to manage system resources like Organizations (Companies).

```mermaid
sequenceDiagram
    participant Browser
    participant AdminRoute["ConsoleAdminOrganizationsRoute"]
    participant Controller["ConsoleAdminOrganizationsController"]
    participant Store["Ember Data Store"]
    participant API["Laravel API /companies"]
    
    Browser->>AdminRoute: Navigate to console.admin.organizations
    AdminRoute->>Store: query('company', {view: 'admin', ...params})
    Store->>API: GET /companies?view=admin&page=1&limit=20
    API-->>Store: JSON:API response (Company Models)
    Store-->>Controller: company records
    Controller-->>Browser: Render <Table @rows={{@model}}>
    
    Note over Controller: Controller tracks query params:<br/>name, page, limit, sort
    
    Browser->>Controller: goToCompany(company)
    Controller->>AdminRoute: transitionTo('console.admin.organizations.index.users', public_id)
```

Sources: [console/app/controllers/console/admin/organizations/index.js:1-155](), [console/app/routes/console/admin/organizations/index.js:1-20](), [console/app/templates/console/admin/organizations/index.hbs:8-19]()

## Organization Management

Organization management is handled via the `ConsoleAdminOrganizationsController`. This allows administrators to view, filter, and export company data across the entire system.

- **Organization/Company Administration**: For details on creating and managing organizations, see [Organization Management](#6.1).
- **Ownership Transfer**: The `Company` model provides a `transferOwnership` method [console/app/models/company.js:78-83]() which calls the `companies/transfer-ownership` API endpoint.

**Key Model Attributes**
The `Company` model tracks essential metadata including `onboarding_completed` [console/app/models/company.js:36-36](), `users_count` [console/app/models/company.js:28-28](), and geographic/financial settings like `currency`, `timezone`, and `country` [console/app/models/company.js:30-32]().

Sources: [console/app/controllers/console/admin/organizations/index.js:12-155](), [console/app/models/company.js:7-105]()

## User Management

User administration within the admin console allows for high-level oversight of all users belonging to various organizations.

- **Impersonation**: Administrators can impersonate users via the `impersonateUser` action [console/app/controllers/console/admin/organizations/index/users.js:127-143](), which authenticates the admin as the target user using a token from `auth/impersonate`.
- **Password Management**: Admins can trigger password resets for any user via the `changeUserPassword` action [console/app/controllers/console/admin/organizations/index/users.js:150-155]().
- **Organization Users**: For details on managing users within a specific organization, see [User Management](#6.2).

Sources: [console/app/controllers/console/admin/organizations/index/users.js:127-155]()

## Console Layout and Navigation

The administrative interface uses a modular layout system with a dedicated sidebar for system-level tools.

- **Sidebar Customization**: The admin sidebar supports dynamic items and panels registered through the `menuService` [console/app/templates/console/admin.hbs:10-28]().
- **Virtual Views**: Fleetbase supports "virtual" routes that can render components from lazy-loaded engines [console/app/templates/console/admin/virtual.hbs:7-7]().
- **Navigation Details**: For more on the layout structure and routing, see [Console Layout and Navigation](#6.3).

Sources: [console/app/templates/console/admin.hbs:10-36](), [console/app/templates/console/admin/virtual.hbs:1-11]()

## System Configuration and Monitoring

Fleetbase provides a centralized UI for managing environment-level configurations and monitoring system health.

- **Service Configuration**: Manage settings for mail, filesystems, queues, and sockets directly from the console [console/app/templates/console/admin.hbs:30-35]().
- **Schedule Monitor**: Provides a real-time view of scheduled tasks, their last run status, and execution logs [console/app/templates/console/admin/schedule-monitor.hbs:18-29]().
- **Execution Logs**: Detailed logs for scheduled tasks include memory usage, runtime, and console output [console/app/templates/console/admin/schedule-monitor/logs.hbs:20-30]().
- **Configuration Details**: For technical details on configuring the backend services, see [System Configuration](#6.4).

Sources: [console/app/templates/console/admin.hbs:29-36](), [console/app/templates/console/admin/schedule-monitor.hbs:1-34](), [console/app/templates/console/admin/schedule-monitor/logs.hbs:1-36]()

---

# Page: Organization Management

# Organization Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/app/controllers/console/admin/organizations/index.js](console/app/controllers/console/admin/organizations/index.js)
- [console/app/controllers/console/admin/organizations/index/users.js](console/app/controllers/console/admin/organizations/index/users.js)
- [console/app/controllers/console/admin/schedule-monitor/logs.js](console/app/controllers/console/admin/schedule-monitor/logs.js)
- [console/app/controllers/console/admin/virtual.js](console/app/controllers/console/admin/virtual.js)
- [console/app/models/comment.js](console/app/models/comment.js)
- [console/app/models/company.js](console/app/models/company.js)
- [console/app/routes/console/admin/organizations/index.js](console/app/routes/console/admin/organizations/index.js)
- [console/app/routes/console/admin/schedule-monitor.js](console/app/routes/console/admin/schedule-monitor.js)
- [console/app/routes/console/admin/schedule-monitor/logs.js](console/app/routes/console/admin/schedule-monitor/logs.js)
- [console/app/serializers/comment.js](console/app/serializers/comment.js)
- [console/app/serializers/company.js](console/app/serializers/company.js)
- [console/app/templates/console/admin.hbs](console/app/templates/console/admin.hbs)
- [console/app/templates/console/admin/organizations/index.hbs](console/app/templates/console/admin/organizations/index.hbs)
- [console/app/templates/console/admin/organizations/index/users.hbs](console/app/templates/console/admin/organizations/index/users.hbs)
- [console/app/templates/console/admin/schedule-monitor.hbs](console/app/templates/console/admin/schedule-monitor.hbs)
- [console/app/templates/console/admin/schedule-monitor/logs.hbs](console/app/templates/console/admin/schedule-monitor/logs.hbs)
- [console/app/templates/console/admin/virtual.hbs](console/app/templates/console/admin/virtual.hbs)
- [console/tests/unit/models/comment-test.js](console/tests/unit/models/comment-test.js)
- [console/tests/unit/serializers/comment-test.js](console/tests/unit/serializers/comment-test.js)

</details>



Organization management in Fleetbase encompasses both user-facing operations (creating, joining, and switching organizations) and administrative operations (viewing, filtering, and managing all organizations system-wide). Organizations, represented as `company` entities in the backend, provide multi-tenancy isolation and are the primary container for users, permissions, and business data.

This document covers:
- Organization data model and relationships
- Administrative interface for viewing and managing organizations
- Organization user management and impersonation
- Ownership transfer and membership lifecycle

## Organization Data Model

Organizations are represented as `Company` models in the frontend and `company` entities in the backend. Each organization has an owner, contains users, and provides isolated multi-tenant data spaces.

**Entity Relationship Model**

```mermaid
erDiagram
    "Company[console/app/models/company.js]" {
        string public_id
        string uuid
        string name
        string description
        string phone
        string owner_uuid
        string currency
        string country
        string timezone
        integer users_count
        boolean onboarding_completed
        datetime created_at
        datetime updated_at
    }
    
    "User[console/app/models/user.js]" {
        string uuid
        string name
        string email
        string phone
    }
    
    "File[console/app/models/file.js]" {
        string uuid
        string url
    }
    
    "Company[console/app/models/company.js]" ||--|| "User[console/app/models/user.js]" : "owner (belongsTo)"
    "Company[console/app/models/company.js]" ||--o{ "User[console/app/models/user.js]" : "users (loadUsers)"
    "Company[console/app/models/company.js]" ||--o| "File[console/app/models/file.js]" : "logo (belongsTo)"
    "Company[console/app/models/company.js]" ||--o| "File[console/app/models/file.js]" : "backdrop (belongsTo)"
```

**Core Attributes**

| Attribute | Type | Description |
|-----------|------|-------------|
| `public_id` | String | Public identifier for URL routing [console/app/models/company.js:10]() |
| `name` | String | Organization name [console/app/models/company.js:22]() |
| `owner_uuid` | String | Foreign key to owner User [console/app/models/company.js:11]() |
| `users_count` | Number | Computed count of users in the org [console/app/models/company.js:28]() |
| `onboarding_completed`| Boolean | Status of the organization setup [console/app/models/company.js:36]() |

**CompanySerializer Embedded Relationships**

The `CompanySerializer` utilizes `EmbeddedRecordsMixin` to ensure the `owner` relationship is always embedded in the API response payload, preventing N+1 request issues when listing organizations.

[console/app/serializers/company.js:4-14]()

Sources: [console/app/models/company.js:1-105](), [console/app/serializers/company.js:1-15]()

## Administrative Organizations View

System administrators manage all organizations through the admin console. This interface is accessible via the `console.admin.organizations` route.

**Admin Menu Entry**

The link is defined in the admin sidebar:
[console/app/templates/console/admin.hbs:5]()

### Organizations Listing Interface

The `ConsoleAdminOrganizationsController` manages the state for the organization table, including search, pagination, and sorting.

**Tracked State and Query Params**

| Property | Default | Query Param | Description |
|----------|---------|-------------|-------------|
| `page` | `1` | Yes | Current page [console/app/controllers/console/admin/organizations/index.js:31]() |
| `limit` | `20` | Yes | Items per page [console/app/controllers/console/admin/organizations/index.js:38]() |
| `sort` | `'-created_at'` | Yes | Sorting criteria [console/app/controllers/console/admin/organizations/index.js:45]() |
| `name` | - | Yes | Filter by name [console/app/controllers/console/admin/organizations/index.js:52]() |

**Table Column Configuration**

The table displays critical organization metadata, including owner details and user counts.

[console/app/controllers/console/admin/organizations/index.js:80-123]()

**Data Loading Sequence**

The route triggers a store query with the `admin` view parameter to fetch all organizations across the system.

[console/app/routes/console/admin/organizations/index.js:16-18]()

```mermaid
sequenceDiagram
    participant Route as "ConsoleAdminOrganizationsRoute[console/app/routes/console/admin/organizations/index.js]"
    participant Store as "EmberDataStore"
    participant API as "Backend API (/companies)"
    
    Route->>Store: query('company', { view: 'admin', ...params })
    Store->>API: GET /companies?view=admin&page=1...
    API-->>Store: JSON (including meta & embedded owners)
    Store-->>Route: RecordArray<Company>
```

Sources: [console/app/controllers/console/admin/organizations/index.js:12-123](), [console/app/routes/console/admin/organizations/index.js:1-19]()

## Organization User Management

Clicking an organization in the admin list navigates to a nested route that displays an overlay containing all users belonging to that specific organization.

**Navigation and Overlay**

The `goToCompany` action transitions to the nested users route:
[console/app/controllers/console/admin/organizations/index.js:142-144]()

The `ConsoleAdminOrganizationsIndexUsersController` manages this overlay, which uses a sliding `Overlay` component.
[console/app/templates/console/admin/organizations/index/users.hbs:2-12]()

### Administrative User Actions

Within the organization users overlay, administrators can perform privileged actions:

1.  **Impersonation**: Allows an admin to assume the identity of a specific user. This involves fetching an impersonation token and manually authenticating the session.
    [console/app/controllers/console/admin/organizations/index/users.js:127-143]()
2.  **Password Reset**: Admins can trigger a password change modal for any user in the organization.
    [console/app/controllers/console/admin/organizations/index/users.js:150-155]()

**Impersonation Logic Flow**

```mermaid
graph TD
    "Action: impersonateUser[console/app/controllers/console/admin/organizations/index/users.js:127]" --> "POST auth/impersonate"
    "POST auth/impersonate" --> "Receive Token"
    "Receive Token" --> "session.manuallyAuthenticate(token)"
    "session.manuallyAuthenticate(token)" --> "window.location.reload()"
```

Sources: [console/app/controllers/console/admin/organizations/index/users.js:7-191](), [console/app/templates/console/admin/organizations/index/users.hbs:1-37]()

## Organization Lifecycle Methods

The `Company` model encapsulates logic for organization-level operations that interact with the backend API via the `fetch` service.

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `transferOwnership` | Transfers the owner role to another user | [console/app/models/company.js:78-83]() |
| `leave` | Removes a user from the organization | [console/app/models/company.js:85-90]() |
| `loadUsers` | Fetches and sets the users relationship for the org | [console/app/models/company.js:92-104]() |

**Data Export**

Organizations can be exported in bulk from the admin index. The `exportOrganization` action gathers selected row IDs and utilizes the `crud` service to trigger a download.
[console/app/controllers/console/admin/organizations/index.js:151-154]()

Sources: [console/app/models/company.js:74-104](), [console/app/controllers/console/admin/organizations/index.js:151-154]()

---

# Page: User Management

# User Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/app/controllers/console/admin/organizations/index.js](console/app/controllers/console/admin/organizations/index.js)
- [console/app/models/user.js](console/app/models/user.js)
- [console/app/routes/console/admin/organizations/index.js](console/app/routes/console/admin/organizations/index.js)
- [console/app/routes/invite/for-user.js](console/app/routes/invite/for-user.js)
- [console/app/serializers/company.js](console/app/serializers/company.js)
- [console/app/templates/console/admin.hbs](console/app/templates/console/admin.hbs)
- [console/app/templates/console/admin/organizations/index.hbs](console/app/templates/console/admin/organizations/index.hbs)
- [console/app/templates/console/admin/organizations/index/users.hbs](console/app/templates/console/admin/organizations/index/users.hbs)
- [console/app/templates/install.hbs](console/app/templates/install.hbs)
- [console/app/templates/invite/for-user.hbs](console/app/templates/invite/for-user.hbs)

</details>



## Purpose and Scope

This page documents the administrative user management capabilities within Fleetbase organizations. It covers the user data model, lifecycle operations (activation, deactivation, verification), organization-level user administration, permission resolution, and administrative actions like impersonation and password management.

For information about authentication flows and login processes, see [Authentication Flows](). For two-factor authentication setup, see [Two-Factor Authentication](). For details on the permission system architecture and policy resolution, see [User Model and Permissions](). For organization-level administration and settings, see [Organization Management]().

---

## User Data Model

### Core User Model Structure

The `UserModel` class defines the complete user data structure with attributes, relationships, and methods for user lifecycle management.

**User Attributes and Identifiers**

| Attribute | Type | Description |
|-----------|------|-------------|
| `public_id` | string | Public identifier for the user |
| `company_uuid` | string | UUID of the user's primary organization |
| `avatar_uuid` | string | UUID of the user's avatar file |
| `name` | string | Full name of the user |
| `email` | string | Email address (used for authentication) |
| `phone` | string | Phone number |
| `company_name` | string | Name of the user's company |
| `date_of_birth` | string | User's date of birth |
| `timezone` | string | User's preferred timezone |
| `country` | string | User's country |
| `role_name` | string | Name of the user's assigned role |
| `session_status` | string | Current session status (active/inactive) |
| `status` | string | User account status |
| `is_online` | boolean | Whether the user is currently online |
| `is_admin` | boolean | Whether the user has admin privileges |
| `meta` | raw | Metadata including 2FA settings |

**User Model Relationships**

```mermaid
graph TD
    User["UserModel<br/>(console/app/models/user.js)"]
    Role["Role Model"]
    Policy["Policy Model"]
    Permission["Permission Model"]
    
    User -->|"@belongsTo('role')"| Role
    User -->|"@hasMany('policy')"| Policy
    User -->|"@hasMany('permission')"| Permission
    Role -->|"hasMany"| Permission
    Role -->|"hasMany"| Policy
    Policy -->|"hasMany"| Permission
```

**Sources:** [console/app/models/user.js:9-54]()

---

## User Lifecycle Operations

The `UserModel` provides methods for managing user lifecycle states and operations within the organization.

### User State Management Methods

```mermaid
graph LR
    subgraph "User States"
        Active["Active<br/>session_status: 'active'"]
        Inactive["Inactive<br/>session_status: 'inactive'"]
        Verified["Verified<br/>email_verified_at: Date"]
        Unverified["Unverified<br/>email_verified_at: null"]
    end
    
    subgraph "UserModel Methods"
        Activate["activate()<br/>PATCH users/activate/:id"]
        Deactivate["deactivate()<br/>PATCH users/deactivate/:id"]
        Verify["verify()<br/>PATCH users/verify/:id"]
        RemoveUser["removeFromCurrentCompany()<br/>DELETE users/remove-from-company/:id"]
        ResendInvite["resendInvite()<br/>POST users/resend-invite"]
    end
    
    Inactive -->|"activate()"| Active
    Active -->|"deactivate()"| Inactive
    Unverified -->|"verify()"| Verified
    Verified -->|"removeFromCurrentCompany()"| RemoveUser
```

### Key Lifecycle Methods

**`deactivate()`** - Deactivates a user account by calling `PATCH users/deactivate/${this.id}` and updating the local `session_status` to 'inactive' [console/app/models/user.js:57-66]().

**`activate()`** - Reactivates a previously deactivated user account by calling `PATCH users/activate/${this.id}` and updating the local `session_status` to 'active' [console/app/models/user.js:68-77]().

**`verify()`** - Marks a user's email as verified via `PATCH users/verify/${this.id}` and updates the `email_verified_at` property [console/app/models/user.js:79-88]().

**`removeFromCurrentCompany()`** - Deletes the user's association with the current company via `DELETE users/remove-from-company/${this.id}` [console/app/models/user.js:90-95]().

**`resendInvite()`** - Triggers a resend of the invitation email via `POST users/resend-invite` [console/app/models/user.js:97-102]().

**Sources:** [console/app/models/user.js:57-102]()

---

## Permission Resolution System

Users inherit permissions from multiple sources. The `getPermissions()` method aggregates all applicable permissions from direct assignments, roles, and policies [console/app/models/user.js:104-139]().

### Permission Resolution Hierarchy

```mermaid
graph TB
    subgraph "UserModel Resolution"
        GetPerms["getPermissions()"]
        DirectPerms["Direct user.permissions"]
        RolePerms["user.role.permissions"]
        RolePolicies["user.role.policies[*].permissions"]
        UserPolicies["user.policies[*].permissions"]
    end
    
    DirectPerms --> GetPerms
    RolePerms --> GetPerms
    RolePolicies --> GetPerms
    UserPolicies --> GetPerms
    GetPerms -->|"Computed Property"| AllPerms["allPermissions"]
```

### Permission Aggregation Logic

The `getPermissions()` method follows this resolution order:

1. **Direct User Permissions** - Permissions assigned directly to the user [console/app/models/user.js:108-110]().
2. **Role Permissions** - Permissions from the user's assigned role [console/app/models/user.js:114-116]().
3. **Role Policy Permissions** - Permissions from policies attached to the user's role [console/app/models/user.js:118-126]().
4. **User Policy Permissions** - Permissions from policies directly attached to the user [console/app/models/user.js:129-136]().

**Sources:** [console/app/models/user.js:104-148]()

---

## Organization User Administration

Administrators manage users via the `ConsoleAdminOrganizationsController` and its nested users view.

### Organization List View

The primary administration entry point is the organizations index, which displays companies and their owners [console/app/controllers/console/admin/organizations/index.js:80-123]().

| Column | Value Path | Source |
|--------|------------|--------|
| Name | `name` | [console/app/controllers/console/admin/organizations/index.js:81-88]() |
| Owner Name | `owner.name` | [console/app/controllers/console/admin/organizations/index.js:89-95]() |
| Owner Email | `owner.email` | [console/app/controllers/console/admin/organizations/index.js:96-103]() |
| Users Count | `users_count` | [console/app/controllers/console/admin/organizations/index.js:114-118]() |

### Navigating to Users

When a row is clicked in the organization table, the `goToCompany` action triggers a transition to the nested users route [console/app/controllers/console/admin/organizations/index.js:142-144]().

```javascript
@action goToCompany(company) {
    this.router.transitionTo('console.admin.organizations.index.users', company.public_id);
}
```

**Sources:** [console/app/controllers/console/admin/organizations/index.js:1-155](), [console/app/templates/console/admin/organizations/index.hbs:1-22]()

---

## User Invitation System

Fleetbase utilizes an invitation flow for onboarding users into organizations.

### Invitation Acceptance

The `InviteForUserRoute` loads the application branding [console/app/routes/invite/for-user.js:7-9](), while the template provides a form for entering the invitation code [console/app/templates/invite/for-user.hbs:20-33]().

```mermaid
sequenceDiagram
    participant User as Invited User
    participant Route as InviteForUserRoute
    participant Template as invite/for-user.hbs
    participant API as Backend API
    
    Route->>API: store.findRecord('brand', 1)
    Template->>User: Show invitation code input
    User->>Template: Enter code and submit
    Template->>API: acceptInvite()
```

**Sources:** [console/app/routes/invite/for-user.js:1-11](), [console/app/templates/invite/for-user.hbs:1-36]()

---

## User Data Loading and Serialization

### Company Serializer

The `CompanySerializer` ensures that the organization's owner is always included in the payload by using the `EmbeddedRecordsMixin` [console/app/serializers/company.js:4-15]().

```javascript
get attrs() {
    return {
        owner: { embedded: 'always' },
    };
}
```

### Route Model Hooks

The administration route fetches companies with an `admin` view parameter to ensure administrative fields (like `users_count`) are populated [console/app/routes/console/admin/organizations/index.js:16-18]().

```javascript
model(params) {
    return this.store.query('company', { view: 'admin', ...params });
}
```

**Sources:** [console/app/serializers/company.js:1-15](), [console/app/routes/console/admin/organizations/index.js:1-20]()

---

## User Computed Properties

The `UserModel` includes several computed properties for status and date formatting:

| Property | Type | Logic |
|----------|------|-------|
| `isAdmin` | boolean | `this.is_admin === true` [console/app/models/user.js:154-156]() |
| `isEmailVerified` | boolean | Checks `email_verified_at` validity [console/app/models/user.js:163-165]() |
| `isPhoneVerified` | boolean | Checks `phone_verified_at` validity [console/app/models/user.js:167-169]() |
| `lastLogin` | string | Formats `last_login` or returns "Never" [console/app/models/user.js:171-177]() |
| `createdAt` | string | Formats `created_at` as `yyyy-MM-dd HH:mm` [console/app/models/user.js:207-212]() |

**Sources:** [console/app/models/user.js:141-220]()

---

# Page: Console Layout and Navigation

# Console Layout and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [console/app/components/two-fa-settings.hbs](console/app/components/two-fa-settings.hbs)
- [console/app/components/two-fa-settings.js](console/app/components/two-fa-settings.js)
- [console/app/controllers/console.js](console/app/controllers/console.js)
- [console/app/controllers/console/admin/two-fa-settings.js](console/app/controllers/console/admin/two-fa-settings.js)
- [console/app/controllers/console/home.js](console/app/controllers/console/home.js)
- [console/app/models/template-query.js](console/app/models/template-query.js)
- [console/app/models/template.js](console/app/models/template.js)
- [console/app/routes/console/account/virtual.js](console/app/routes/console/account/virtual.js)
- [console/app/routes/console/admin.js](console/app/routes/console/admin.js)
- [console/app/routes/console/admin/virtual.js](console/app/routes/console/admin/virtual.js)
- [console/app/routes/console/settings/virtual.js](console/app/routes/console/settings/virtual.js)
- [console/app/routes/console/virtual.js](console/app/routes/console/virtual.js)
- [console/app/routes/virtual.js](console/app/routes/virtual.js)
- [console/app/styles/console.css](console/app/styles/console.css)
- [console/app/templates/console.hbs](console/app/templates/console.hbs)
- [console/app/templates/console/account/virtual.hbs](console/app/templates/console/account/virtual.hbs)
- [console/app/templates/console/admin/two-fa-settings.hbs](console/app/templates/console/admin/two-fa-settings.hbs)
- [console/app/templates/console/settings/two-fa.hbs](console/app/templates/console/settings/two-fa.hbs)
- [console/app/templates/console/settings/virtual.hbs](console/app/templates/console/settings/virtual.hbs)
- [console/app/templates/console/virtual.hbs](console/app/templates/console/virtual.hbs)
- [console/router.map.js](console/router.map.js)

</details>



This document details the administrative console's structure, routing system, navigation menus, and layout components. It covers how the Fleetbase console organizes its interface, handles route-based navigation, and utilizes virtual views for dynamic content rendering.

---

## Console Layout Structure

The console interface is defined in a top-level layout template that organizes the header, sidebar, main content area, and various global utility components.

### Layout Component Hierarchy

```mermaid
graph TD
    Container["Layout::Container [console/app/templates/console.hbs]"]
    Header["Layout::Header"]
    Main["Layout::Main"]
    Sidebar["Layout::Sidebar"]
    Section["Layout::Section"]
    Outlet["{{outlet}} (Route Content)"]
    MobileNav["Layout::MobileNavbar"]
    
    Container --> Header
    Container --> Main
    Main --> Sidebar
    Main --> Section
    Section --> Outlet
    Container --> MobileNav
    
    subgraph "Global Utilities"
        Chat["ChatContainer"]
        Wormhole["ConsoleWormhole"]
        Impersonator["ImpersonatorTray"]
    end
    Container --- Chat
```

**Diagram: Console Component Hierarchy**

The `console.hbs` template serves as the primary wrapper for the authenticated application state. It manages the visibility of the sidebar and injects global components like the `ChatContainer` and `ImpersonatorTray`.

**Sources:** [console/app/templates/console.hbs:1-40]()

### Sidebar Context and Visibility

The `ConsoleController` manages the operational state of the sidebar. It tracks whether the sidebar should be hidden based on the current route and handles manual toggle actions.

*   **Hidden Routes**: Certain routes like `console.home`, `console.notifications`, and `console.virtual` are configured to hide the sidebar by default [console/app/controllers/console.js:24-24]().
*   **Sidebar Context**: The sidebar context is initialized via the `setSidebarContext` action, which also triggers a `universe` event for other services to consume [console/app/controllers/console.js:84-93]().
*   **Route Change Logic**: A listener on `routeDidChange` evaluates if the sidebar should be shown or hidden whenever the user navigates [console/app/controllers/console.js:35-61]().

**Sources:** [console/app/controllers/console.js:10-93]()

---

## Routing and Navigation

### Console Route Map

The application's routing is defined in `router.map.js`. The `console` route acts as a pivot point for all authenticated features.

| Route Path | Route Name | Purpose |
| :--- | :--- | :--- |
| `/` | `console.home` | Main dashboard landing page |
| `/admin` | `console.admin` | System-wide administrative settings |
| `/account` | `console.account` | User profile and organization switching |
| `/~/:slug` | `virtual` | Top-level virtual engine views |
| `/:slug` | `console.virtual` | Contextual virtual engine views |

**Sources:** [console/router.map.js:9-66]()

### Admin Configuration Routes

The administrative section contains specialized routes for system-level infrastructure configuration:

```mermaid
graph LR
    Admin["console.admin"]
    Config["console.admin.config"]
    
    Admin --> Config
    Config --> DB["database"]
    Config --> Cache["cache"]
    Config --> FS["filesystem"]
    Config --> Mail["mail"]
    Config --> Push["notification-channels"]
    Config --> Queue["queue"]
    Config --> Socket["socket"]
```

**Diagram: Admin Configuration Route Map**

**Sources:** [console/router.map.js:41-51]()

---

## Virtual Views and Engine Integration

Fleetbase uses "Virtual Views" to render content from decoupled engines or dynamic components without requiring a unique route for every single page.

### Virtual Route Implementation

Virtual routes (e.g., `console.virtual`, `console.admin.virtual`) typically use a slug to look up a component or engine to render.

```handlebars
{{! console/app/templates/console/virtual.hbs }}
<Layout::Section::Body class="overflow-y-scroll h-full">
    <LazyEngineComponent 
        @component={{@model.component}} 
        @params={{@model.componentParams}} 
    />
</Layout::Section::Body>
```

**Sources:** [console/app/templates/console/virtual.hbs:1-6]()

### Navigation Menu Integration

Navigation items are passed to the `Layout::Header` and `Layout::MobileNavbar` components. The `ConsoleController` provides these lists, which include:
*   `menuItems`: Main application navigation [console/app/templates/console.hbs:5-5]().
*   `organizationMenuItems`: Organization-specific actions [console/app/templates/console.hbs:6-6]().
*   `userMenuItems`: User profile and session management [console/app/templates/console.hbs:7-7]().

**Sources:** [console/app/templates/console.hbs:1-32]()

---

## Case Study: 2FA Settings Navigation

The Two-Factor Authentication (2FA) settings demonstrate how a specific administrative feature is integrated into the console layout.

### Controller and Component Interaction

The `ConsoleAdminTwoFaSettingsController` manages the state for system-wide 2FA configuration. It uses the `fetch` service to interact with the backend API.

1.  **Loading**: On initialization, it performs the `loadSystemTwoFaConfig` task [console/app/controllers/console/admin/two-fa-settings.js:77-80]().
2.  **Data Flow**: The configuration is passed to the `TwoFaSettings` component [console/app/templates/console/admin/two-fa-settings.hbs:11-19]().
3.  **Persistence**: The `saveSettings` action triggers a POST request to `two-fa/config` [console/app/controllers/console/admin/two-fa-settings.js:159-171]().

### 2FA Navigation Components

| File | Role |
| :--- | :--- |
| `console/app/controllers/console/admin/two-fa-settings.js` | Manages 2FA config state and API calls [14-172]() |
| `console/app/templates/console/admin/two-fa-settings.hbs` | Layout for the 2FA admin page [1-29]() |
| `console/app/components/two-fa-settings.js` | Logic for 2FA method selection (Email/SMS) [21-169]() |
| `console/app/components/two-fa-settings.hbs` | UI for toggling and selecting 2FA methods [1-31]() |

**Sources:** [console/app/controllers/console/admin/two-fa-settings.js:14-172](), [console/app/components/two-fa-settings.js:21-169]()

---

## Global Navigation Actions

The `ConsoleController` handles high-level actions that affect the entire session or organization context.

*   **Invalidate Session**: Logs the user out by invalidating the current session [console/app/controllers/console.js:111-114]().
*   **Create or Join Organization**: Opens a modal (`modals/create-or-join-org`) allowing users to expand their organization list [console/app/controllers/console.js:121-188]().
*   **Switch Organization**: Triggers a confirmation modal before reloading the application in a new organization context [console/app/controllers/console.js:195-203]().

**Sources:** [console/app/controllers/console.js:100-203]()

---

# Page: System Configuration

# System Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/config/broadcasting.php](api/config/broadcasting.php)
- [api/config/cache.php](api/config/cache.php)
- [api/config/filesystems.php](api/config/filesystems.php)
- [api/config/mail.php](api/config/mail.php)
- [console/app/components/configure/filesystem.hbs](console/app/components/configure/filesystem.hbs)
- [console/app/components/configure/filesystem.js](console/app/components/configure/filesystem.js)
- [console/app/components/configure/mail.hbs](console/app/components/configure/mail.hbs)
- [console/app/components/configure/notification-channels.hbs](console/app/components/configure/notification-channels.hbs)
- [console/app/components/configure/queue.hbs](console/app/components/configure/queue.hbs)
- [console/app/components/configure/services.hbs](console/app/components/configure/services.hbs)
- [console/app/components/configure/services.js](console/app/components/configure/services.js)
- [console/app/components/dashboard/count.js](console/app/components/dashboard/count.js)
- [console/app/controllers/console/admin/branding.js](console/app/controllers/console/admin/branding.js)
- [console/app/templates/console/admin/branding.hbs](console/app/templates/console/admin/branding.hbs)

</details>



This document describes Fleetbase's system-level configuration interfaces and settings available to administrators. System configuration covers infrastructure-level settings such as database connections, filesystem drivers, mail services, queue systems, caching, and external service integrations.

For organization-level settings (name, branding, timezone), see [Organization Management](#6.1). For user account preferences, see [Internationalization](#5.4). For deployment-level configuration, see [7. Deployment]().

## Configuration Architecture

Fleetbase uses a layered configuration system with multiple sources and scopes. The backend utilizes Laravel's configuration repository, while the frontend provides a management interface via the Admin Console.

### Data Flow: System Settings Management

The following diagram illustrates how system configurations are managed from the Ember.js console and persisted to the Laravel backend.

```mermaid
sequenceDiagram
    participant UI as "Configure::FilesystemComponent (Ember)"
    participant Fetch as "Fetch Service (Ember)"
    participant Controller as "SettingsController (Laravel)"
    participant Config as "Config Facade (Laravel)"
    participant Storage as "Filesystem Manager"

    UI->>Fetch: get('settings/filesystem-config')
    Fetch->>Controller: GET /api/v1/settings/filesystem-config
    Controller-->>UI: JSON { driver, s3, gcs, ... }
    UI->>UI: setConfigValues(config)
    
    Note over UI: User modifies Driver to 's3'
    
    UI->>Fetch: post('settings/filesystem-config', data)
    Fetch->>Controller: POST /api/v1/settings/filesystem-config
    Controller->>Config: set('filesystems.default', driver)
    Controller-->>UI: 200 OK (Success Notification)
    
    UI->>Fetch: post('settings/test-filesystem-config')
    Fetch->>Controller: POST /api/v1/settings/test-filesystem-config
    Controller->>Storage: disk(driver)->put('test.txt')
    Storage-->>Controller: Success/Failure
    Controller-->>UI: { status: 'success', message: '...' }
```

**Sources:** [console/app/components/configure/filesystem.js:43-91](), [api/config/filesystems.php:1-16]()

## Admin Configuration Interface

The Admin Console provides dedicated components for managing system infrastructure. These are located in the `console/app/components/configure/` directory.

### Configuration Components Mapping

| Component Name | File Path | Configuration Target |
|----------------|-----------|----------------------|
| `Configure::Filesystem` | [console/app/components/configure/filesystem.js]() | S3, GCS, Local storage |
| `Configure::Mail` | [console/app/components/configure/mail.hbs]() | SMTP, SES, Mailgun, Postmark |
| `Configure::Queue` | [console/app/components/configure/queue.hbs]() | Beanstalkd, SQS, Redis |
| `Configure::Services` | [console/app/components/configure/services.js]() | AWS, Google Maps, Twilio, Sentry |
| `Configure::NotificationChannels` | [console/app/components/configure/notification-channels.hbs]() | APN (Apple), FCM (Firebase) |

**Sources:** [console/app/components/configure/filesystem.hbs:1-42](), [console/app/components/configure/mail.hbs:1-60](), [console/app/components/configure/queue.hbs:1-21](), [console/app/components/configure/services.hbs:1-41](), [console/app/components/configure/notification-channels.hbs:1-64]()

## Filesystem Configuration

Fleetbase supports local storage and multiple cloud providers for handling file uploads and system assets.

### Supported Drivers and Disks
The configuration is defined in `api/config/filesystems.php`.

| Disk | Driver | Description |
|------|--------|-------------|
| `local` | `local` | Private storage in `storage/app` [api/config/filesystems.php:33-36]() |
| `public` | `local` | Publicly accessible storage via symlink [api/config/filesystems.php:38-42]() |
| `s3` | `s3` | Amazon S3 compatible storage [api/config/filesystems.php:44-52]() |
| `gcs` | `gcs` | Google Cloud Storage [api/config/filesystems.php:54-62]() |

### Cloud Storage Implementation
For GCS, Fleetbase uses the `UniformBucketLevelAccessVisibility` handler [api/config/filesystems.php:61](). In the Admin Console, users can upload a Service Account JSON key which is handled by the `uploadGcsCredentialsFile` action in the `ConfigureFilesystemComponent` [console/app/components/configure/filesystem.js:98-116]().

**Sources:** [api/config/filesystems.php:1-81](), [console/app/components/configure/filesystem.js:56-76]()

## Mail Configuration

The mail system supports a variety of transport drivers with a default set via the `MAIL_MAILER` environment variable [api/config/mail.php:16]().

### Mail Transports

| Transport | Driver | Key Configuration Fields |
|-----------|--------|--------------------------|
| **SMTP** | `smtp` | Host, Port, Encryption, Username, Password [api/config/mail.php:37-46]() |
| **SES** | `ses` | AWS Key, Secret, Region [api/config/mail.php:48-53]() |
| **Microsoft Graph** | `microsoft-graph` | Client ID, Secret, Tenant ID [api/config/mail.php:69-79]() |
| **Failover** | `failover` | Sequential list of mailers (e.g., `smtp`, then `log`) [api/config/mail.php:95-101]() |

### Global Settings
All outgoing mail uses a global "From" address and name configured in `api/config/mail.php`:
- **Address:** `env('MAIL_FROM_ADDRESS', 'hello@fleetbase.io')` [api/config/mail.php:116]()
- **Name:** `env('MAIL_FROM_NAME', 'Fleetbase')` [api/config/mail.php:117]()

**Sources:** [api/config/mail.php:1-139](), [console/app/components/configure/mail.hbs:1-45]()

## Cache and Real-Time Configuration

### Cache Stores
Fleetbase defaults to `redis` for caching [api/config/cache.php:18]().

| Store | Driver | Purpose |
|-------|--------|---------|
| `redis` | `redis` | Primary production cache [api/config/cache.php:76-80]() |
| `octane` | `octane` | High-performance cache for FrankenPHP/Swoole [api/config/cache.php:91-93]() |
| `dynamodb`| `dynamodb`| AWS-native distributed cache [api/config/cache.php:82-89]() |

### Broadcasting
Broadcasting enables real-time updates via WebSockets. The default driver is `socketcluster` [api/config/broadcasting.php:18]().
- **Connections:** Supports `pusher`, `ably`, `redis`, and `log` [api/config/broadcasting.php:31-62]().

**Sources:** [api/config/cache.php:1-110](), [api/config/broadcasting.php:1-64]()

## Queue Configuration

The queue system manages background jobs. Configuration is toggled via the `Configure::Queue` component [console/app/components/configure/queue.hbs:1-21]().

### Supported Queue Connections
- **Beanstalkd:** Requires Host and Queue name [console/app/components/configure/queue.hbs:5-8]().
- **SQS (AWS):** Requires Prefix, Queue name, and Suffix [console/app/components/configure/queue.hbs:9-13]().
- **Redis:** Default driver used in standard Docker installations.

**Sources:** [console/app/components/configure/queue.hbs:1-25]()

## System Branding

System-wide branding (logos and icons) is managed by the `ConsoleAdminBrandingController`. This configuration overrides default assets used in the login screen and console header.

```mermaid
graph LR
    subgraph "Admin Branding UI"
        IconUpload["uploadIcon()"]
        LogoUpload["uploadLogo()"]
        ThemeSelect["setTheme()"]
    end

    subgraph "Backend API"
        UploadRoute["POST /api/v1/uploads"]
        SaveSettings["POST /api/v1/branding-settings"]
    end

    subgraph "Storage"
        SystemDir["uploads/system/"]
    end

    IconUpload --> UploadRoute
    LogoUpload --> UploadRoute
    UploadRoute --> SystemDir
    ThemeSelect --> SaveSettings
```

### Branding Logic
- **Default Theme:** Can be toggled between `light` and `dark` [console/app/controllers/console/admin/branding.js:41]().
- **Asset Fallbacks:** If no custom logo is provided, the system defaults to `/images/fleetbase-logo-svg.svg` [console/app/controllers/console/admin/branding.js:91]().
- **Storage Path:** Custom branding assets are stored in the `uploads/system` path [console/app/controllers/console/admin/branding.js:135]().

**Sources:** [console/app/controllers/console/admin/branding.js:1-168](), [console/app/templates/console/admin/branding.hbs:1-67]()

## External Service Integrations

The `Configure::Services` component manages credentials for third-party providers.

| Service | Configuration Keys |
|---------|-------------------|
| **AWS** | Access Key, Secret, Region [console/app/components/configure/services.hbs:2-4]() |
| **Google Maps** | API Key, Locale [console/app/components/configure/services.hbs:8-9]() |
| **Twilio** | SID, Token, From Number [console/app/components/configure/services.hbs:13-15]() |
| **Sentry** | DSN [console/app/components/configure/services.hbs:29]() |
| **IP Info** | API Key [console/app/components/configure/services.hbs:40]() |

**Sources:** [console/app/components/configure/services.hbs:1-47]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-binaries.yml](.github/workflows/build-binaries.yml)
- [.github/workflows/cd.yml](.github/workflows/cd.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/create-release.yml](.github/workflows/create-release.yml)
- [.github/workflows/discord-announcement.yml](.github/workflows/discord-announcement.yml)
- [.github/workflows/publish-docker-images.yml](.github/workflows/publish-docker-images.yml)
- [builds/osx/build-osx.sh](builds/osx/build-osx.sh)
- [docker-bake.hcl](docker-bake.hcl)

</details>



## Purpose and Scope

This page provides an overview of Fleetbase's deployment architecture, deployment options, and the overall deployment process. It covers the foundational concepts and workflows used to deploy Fleetbase across different environments, from local development to production cloud infrastructure.

For detailed information about specific deployment methods, see:
- CI/CD automation and workflows: [CI/CD Pipelines](#7.1)
- Docker image building and multi-platform compilation: [Build System](#7.2)
- Local and containerized deployments: [Container Deployment](#7.3)
- AWS infrastructure and ECS deployment: [Cloud Deployment (AWS)](#7.4)
- Kubernetes deployment with Helm charts: [Kubernetes with Helm](#7.5)
- Database migrations and pre-deployment hooks: [Deployment Scripts](#7.6)

For local development environment setup, see [Development Environment](#3). For configuration management details, see [Configuration Management](#3.2).

## Deployment Architecture Overview

Fleetbase supports multiple deployment strategies, each tailored to different use cases. The system is designed as a containerized application with clear separation between services, making it portable across various infrastructure platforms.

### Deployment Topology

**Deployment Topology and Service Mapping**

```mermaid
graph TB
    subgraph "Source Control"
        MainBranch["main branch"]
        DeployBranches["deploy/* branches"]
        Tags["v* tags"]
    end
    
    subgraph "GitHub Actions Workflows"
        CIWorkflow[".github/workflows/ci.yml<br/>jobs: build"]
        CDWorkflow[".github/workflows/cd.yml<br/>jobs: setup, build_service, build_frontend"]
    end
    
    subgraph "Build Configuration"
        DockerBake["docker-bake.hcl"]
        AppDockerfile["docker/Dockerfile<br/>targets: app, scheduler, events, app-release"]
        ConsoleDockerfile["console/Dockerfile"]
        HttpdDockerfile["docker/httpd/Dockerfile"]
    end
    
    subgraph "Container Images"
        ECRImages["AWS ECR<br/>$REGISTRY:app-$VERSION<br/>$REGISTRY:scheduler-$VERSION<br/>$REGISTRY:events-$VERSION"]
        DockerHubImages["Docker Hub<br/>fleetbase/fleetbase-api:$VERSION<br/>fleetbase/fleetbase-console:$VERSION"]
    end
    
    subgraph "Deployment Targets"
        LocalCompose["docker-compose.yml<br/>services: application, scheduler,<br/>queue, console, httpd"]
        ECSFargate["AWS ECS Services<br/>$PROJECT-$STACK-api<br/>$PROJECT-$STACK-scheduler<br/>$PROJECT-$STACK-events"]
        K8sHelm["Kubernetes Deployments<br/>app, events, scheduler"]
    end
    
    MainBranch --> CIWorkflow
    DeployBranches --> CDWorkflow
    Tags --> DockerHubImages
    
    CIWorkflow --> DockerBake
    CDWorkflow --> DockerBake
    
    DockerBake --> AppDockerfile
    DockerBake --> ConsoleDockerfile
    DockerBake --> HttpdDockerfile
    
    AppDockerfile --> ECRImages
    AppDockerfile --> DockerHubImages
    ConsoleDockerfile --> DockerHubImages
    
    ECRImages --> ECSFargate
    DockerHubImages --> LocalCompose
    DockerHubImages --> K8sHelm
```

**Sources:** [.github/workflows/ci.yml:3-9](), [.github/workflows/cd.yml:3-5](), [docker-bake.hcl:1-84](), [docker-compose.yml:1-115]()

### Core Deployment Services

Fleetbase deployments consist of five primary services that work together:

| docker-compose.yml service | docker-bake.hcl target | Image | Command | Purpose |
|----------------------------|------------------------|-------|---------|---------|
| `application` | `app` | `fleetbase/fleetbase-api:latest` | FrankenPHP server | Main Laravel API with Octane |
| `scheduler` | `scheduler` | `fleetbase/fleetbase-api:latest` | `go-crond --verbose root:./crontab` | Cron job execution |
| `queue` | `events` | `fleetbase/fleetbase-api:latest` | `php artisan queue:work` | Background job processing |
| `console` | `fleetbase-console` | `fleetbase/fleetbase-console:latest` | nginx serve | Ember.js frontend static assets |
| `httpd` | `app-httpd` | Custom build | nginx | Reverse proxy to application service |

Additionally, each deployment requires supporting infrastructure services defined in [docker-compose.yml:1-115]():

| Service | Image | Port | Purpose |
|---------|-------|------|---------|
| `database` | `mysql:8.0-oracle` | 3306 | Primary data store |
| `cache` | `redis:4-alpine` | internal | Cache and queue backend |
| `socket` | `socketcluster/socketcluster:v17.4.0` | 38000 | WebSocket real-time communication |

**Sources:** [docker-compose.yml:1-115](), [docker-bake.hcl:16-84](), [.github/workflows/cd.yml:76-134]()

## Deployment Workflows

### Branch-Based Deployment Strategy

Fleetbase uses a branch-based deployment strategy where different branches trigger different workflows defined in [.github/workflows/]().

**GitHub Actions Workflow Triggers and Outputs**

```mermaid
graph TB
    subgraph "GitHub Events"
        PushMain["push to main"]
        PushDeploy["push to deploy/*"]
        PushTag["push tag v*"]
        PullRequest["pull_request to main"]
    end
    
    subgraph ".github/workflows/ci.yml"
        CIBuild["job: build<br/>steps:<br/>- Checkout Code<br/>- Set up Docker Buildx<br/>- Prepare Composer Auth<br/>- Build and Release"]
    end
    
    subgraph ".github/workflows/cd.yml"
        CDSetup["job: setup<br/>outputs: environment<br/>steps:<br/>- Extract env from branch name"]
        CDBuildService["job: build_service<br/>steps:<br/>- Configure AWS<br/>- Login to ECR<br/>- docker/bake-action<br/>- Resolve ECS Targets<br/>- Deploy images"]
        CDBuildFrontend["job: build_frontend<br/>steps:<br/>- Get infra config<br/>- Install Node/pnpm<br/>- Build console<br/>- Deploy to S3"]
    end
    
    subgraph "Build Artifacts"
        BakeApp["docker-bake.hcl<br/>target: app<br/>tags: app-$VERSION, api-$VERSION"]
        BakeScheduler["docker-bake.hcl<br/>target: scheduler<br/>tags: scheduler-$VERSION"]
        BakeEvents["docker-bake.hcl<br/>target: events<br/>tags: events-$VERSION"]
        ConsoleS3["S3 Bucket<br/>$STATIC_DEPLOY_BUCKET or<br/>$PROJECT-$STACK-console"]
    end
    
    PushMain --> CIBuild
    PullRequest --> CIBuild
    PushTag --> CIBuild
    
    PushDeploy --> CDSetup
    CDSetup --> CDBuildService
    CDSetup --> CDBuildFrontend
    
    CIBuild --> BakeApp
    CIBuild --> BakeScheduler
    CIBuild --> BakeEvents
    
    CDBuildService --> BakeApp
    CDBuildService --> BakeScheduler
    CDBuildService --> BakeEvents
    
    CDBuildFrontend --> ConsoleS3
```

**Workflow Triggers:**

| Event | Workflow | Jobs | Deployment |
|-------|----------|------|------------|
| `push` to `main` | [.github/workflows/ci.yml:3-9]() | `build` | None (validation only) |
| `pull_request` to `main` | [.github/workflows/ci.yml:3-9]() | `build` | None (validation only) |
| `push` to `deploy/*` | [.github/workflows/cd.yml:3-5]() | `setup`, `build_service`, `build_frontend` | Deploys to ECS and S3 |
| `push` tag `v*` | [.github/workflows/ci.yml:6-7]() | `build` | Triggers release workflow |

**Sources:** [.github/workflows/ci.yml:1-38](), [.github/workflows/cd.yml:1-249]()

### CD Workflow Execution Flow

**CD Pipeline Step-by-Step Execution**

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant GitHub as "GitHub"
    participant Setup as "job: setup"
    participant BuildSvc as "job: build_service"
    participant ECR as "AWS ECR"
    participant EcsTool as "ecs-tool"
    participant ECS as "ECS Services"
    participant BuildFE as "job: build_frontend"
    participant S3 as "S3 Bucket"
    
    Dev->>GitHub: git push deploy/production
    GitHub->>Setup: trigger cd.yml
    Setup->>Setup: Extract environment from branch name<br/>(sed 's|deploy/||')
    Setup-->>BuildSvc: output: environment
    Setup-->>BuildFE: output: environment
    
    BuildSvc->>BuildSvc: Set SHORT_COMMIT=$(echo $GITHUB_SHA | cut -c -8)
    BuildSvc->>BuildSvc: Set STACK=$(basename $GITHUB_REF)
    BuildSvc->>BuildSvc: Configure AWS Credentials<br/>(role: $PROJECT-$STACK-deployer)
    BuildSvc->>ECR: Login to ECR
    BuildSvc->>BuildSvc: docker/bake-action@v2<br/>files: docker-bake.hcl<br/>env: REGISTRY, VERSION, GITHUB_AUTH_KEY
    BuildSvc->>ECR: Push app-$VERSION, scheduler-$VERSION, events-$VERSION
    
    BuildSvc->>BuildSvc: Resolve ECS Targets<br/>detect NEW_CLUSTER or legacy
    BuildSvc->>BuildSvc: wget ecs-tool_1.9.6
    BuildSvc->>EcsTool: ./ecs-tool run ./deploy.sh
    EcsTool->>ECS: Run task with deploy.sh
    BuildSvc->>EcsTool: ./ecs-tool deploy -s $API_SERVICE -s $SCHEDULER_SERVICE -s $EVENTS_SERVICE
    EcsTool->>ECS: Update services with new images
    
    par Frontend Build
        BuildFE->>BuildFE: Configure AWS Credentials
        BuildFE->>BuildFE: wget ssm-parent<br/>./ssm-parent -n /actions/$PROJECT/$STACK/configuration
        BuildFE->>BuildFE: pnpm install & pnpm build --environment production
        BuildFE->>S3: ./s3deploy -source console/dist -bucket $DEPLOY_BUCKET
    end
```

**Key Steps in build_service job:**

1. **Environment Extraction** [.github/workflows/cd.yml:22-27](): Extracts environment from branch name using `sed 's|deploy/||'`
2. **Dynamic Variables** [.github/workflows/cd.yml:47-51](): Sets `SHORT_COMMIT` (first 8 chars of SHA) and `STACK` (branch name)
3. **AWS Authentication** [.github/workflows/cd.yml:53-58](): Assumes role `arn:aws:iam::$AWS_ACCOUNT_NUMBER:role/$PROJECT-$STACK-deployer`
4. **ECR Login** [.github/workflows/cd.yml:60-62](): Uses `aws-actions/amazon-ecr-login@v1`
5. **Docker Build** [.github/workflows/cd.yml:64-74](): Executes `docker/bake-action@v2` with `docker-bake.hcl`
6. **ECS Target Resolution** [.github/workflows/cd.yml:76-112](): Detects naming scheme by checking cluster existence
7. **Download ecs-tool** [.github/workflows/cd.yml:113-115](): Fetches `ecs-tool_1.9.6_linux_amd64.tar.gz`
8. **Pre-deployment** [.github/workflows/cd.yml:117-128](): Runs `./ecs-tool run ./deploy.sh` as one-off task
9. **Service Deployment** [.github/workflows/cd.yml:130-134](): Runs `./ecs-tool deploy -s $API_SERVICE -s $SCHEDULER_SERVICE -s $EVENTS_SERVICE`

**Key Steps in build_frontend job:**

1. **Configuration Retrieval** [.github/workflows/cd.yml:164-172](): Uses `ssm-parent` to fetch `/actions/$PROJECT/$STACK/configuration`
2. **Dependency Installation** [.github/workflows/cd.yml:179-226](): Sets up Node 18, pnpm 9.5.0, creates `.npmrc` with auth tokens
3. **Build** [.github/workflows/cd.yml:228-233](): Runs `pnpm build --environment production` in `console/` directory
4. **S3 Deployment** [.github/workflows/cd.yml:235-248](): Uses `s3deploy_2.11.0` to upload `console/dist` to S3 bucket

**Sources:** [.github/workflows/cd.yml:15-134](), [.github/workflows/cd.yml:136-248]()

## Deployment Options

### Local Development Deployment

The fastest way to get Fleetbase running is using the Docker-based local installation via [scripts/docker-install.sh:1-170]():

```bash
git clone git@github.com:fleetbase/fleetbase.git  
cd fleetbase && ./scripts/docker-install.sh
```

**Installation Script Execution Flow:**

| Step | Code Reference | Action |
|------|----------------|--------|
| 1. Host Prompt | [scripts/docker-install.sh:10-12]() | `read -rp "Enter host or IP address to bind to [localhost]:"` |
| 2. Environment Prompt | [scripts/docker-install.sh:17-26]() | Accepts `development` or `production`, sets `USE_HTTPS`, `APP_DEBUG`, `SC_SECURE` |
| 3. Project Root | [scripts/docker-install.sh:40-42]() | `SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"` |
| 4. Generate APP_KEY | [scripts/docker-install.sh:51]() | `APP_KEY="base64:$(openssl rand -base64 32 | tr -d '\n')"` |
| 5. Update Override | [scripts/docker-install.sh:63-96]() | Creates or updates `docker-compose.override.yml` with `APP_KEY`, `CONSOLE_HOST`, `ENVIRONMENT`, `APP_DEBUG` |
| 6. Write Config | [scripts/docker-install.sh:105-113]() | Writes `console/fleetbase.config.json` with `API_HOST`, `SOCKETCLUSTER_HOST`, `SOCKETCLUSTER_PORT`, `SOCKETCLUSTER_SECURE` |
| 7. Start Stack | [scripts/docker-install.sh:120]() | `docker compose up -d` |
| 8. Wait for DB | [scripts/docker-install.sh:137-157]() | Polls `docker inspect -f '{{.State.Health.Status}}'` until `healthy` or timeout (60s) |
| 9. Run Migrations | [scripts/docker-install.sh:164]() | `docker compose exec application bash -c "./deploy.sh"` |
| 10. Restart | [scripts/docker-install.sh:165]() | `docker compose up -d` |

After installation, services are accessible at:
- Console: `http://localhost:4200` (service: `console`)
- API: `http://localhost:8000` (service: `httpd` → `application`)
- SocketCluster: `ws://localhost:38000` (service: `socket`)

**Sources:** [scripts/docker-install.sh:1-170](), [README.md:96-110]()

### AWS ECS Deployment

Production deployments target AWS ECS Fargate with a complete managed infrastructure stack. The deployment includes:

- **Compute**: ECS Fargate cluster with three services (api, scheduler, events)
- **Database**: RDS MySQL 8.0 with Multi-AZ
- **Cache**: ElastiCache Redis
- **Storage**: S3 with CloudFront CDN for console distribution
- **Networking**: VPC, Application Load Balancer, security groups

Deployment is triggered automatically by pushing to `deploy/qa` or `deploy/production` branches. The CD workflow handles:
- Building and pushing Docker images to ECR
- Running database migrations via `deploy.sh`
- Updating ECS service task definitions
- Deploying frontend to S3

For detailed AWS deployment architecture and setup, see [Cloud Deployment (AWS)](#7.4).

**Sources:** [README.md:148-176](), [.github/workflows/cd.yml:15-119]()

### Kubernetes Deployment

Fleetbase can be deployed to Kubernetes clusters using Helm charts. This option provides flexibility for organizations with existing Kubernetes infrastructure or multi-cloud requirements.

The deployment uses the same container images published to Docker Hub but orchestrates them using Kubernetes primitives (Deployments, Services, Ingress, ConfigMaps, Secrets).

For detailed Kubernetes deployment instructions, see [Kubernetes with Helm](#7.5).

**Sources:** [README.md:69]()

## Docker Image Build System

### Build Targets and Matrix Strategy

The [docker-bake.hcl:1-84]() configuration defines multiple build targets using a matrix strategy for building service variants from the same Dockerfile.

**docker-bake.hcl Target Definitions**

```mermaid
graph TB
    subgraph "Build Groups"
        DefaultGroup["group 'default'<br/>targets: app, app-httpd"]
        ReleaseGroup["group 'release'<br/>targets: fleetbase-console, fleetbase-api"]
    end
    
    subgraph "Target: app (Matrix)"
        AppMatrix["target 'app'<br/>matrix: tgt = ['app', 'scheduler', 'events']"]
        AppVariant["Variant: app<br/>dockerfile: docker/Dockerfile<br/>target: app<br/>tags: app-$VERSION, api-$VERSION"]
        SchedulerVariant["Variant: scheduler<br/>dockerfile: docker/Dockerfile<br/>target: scheduler<br/>tags: scheduler-$VERSION"]
        EventsVariant["Variant: events<br/>dockerfile: docker/Dockerfile<br/>target: events<br/>tags: events-$VERSION"]
    end
    
    subgraph "Target: app-httpd"
        HttpdTarget["target 'app-httpd'<br/>dockerfile: docker/httpd/Dockerfile<br/>tags: app-httpd-$VERSION"]
    end
    
    subgraph "Target: fleetbase-console"
        ConsoleTarget["target 'fleetbase-console'<br/>context: ./console<br/>dockerfile: Dockerfile<br/>platforms: linux/amd64, linux/arm64<br/>tags: fleetbase-console:$VERSION"]
    end
    
    subgraph "Target: fleetbase-api"
        APITarget["target 'fleetbase-api'<br/>dockerfile: docker/Dockerfile<br/>target: app-release<br/>platforms: linux/amd64, linux/arm64<br/>tags: fleetbase-api:$VERSION"]
    end
    
    DefaultGroup --> AppMatrix
    DefaultGroup --> HttpdTarget
    ReleaseGroup --> ConsoleTarget
    ReleaseGroup --> APITarget
    
    AppMatrix --> AppVariant
    AppMatrix --> SchedulerVariant
    AppMatrix --> EventsVariant
```

**Matrix Strategy Implementation:**

The `app` target uses a matrix to build three variants from the same configuration [docker-bake.hcl:16-50]():

```hcl
target "app" {
  name = "app-${tgt}"
  matrix = {
    tgt = ["app", "scheduler", "events"]
  }
  target = tgt  // Sets Dockerfile build stage
  tags = notequal("", REGISTRY) ? concat(
    formatlist(GCP ? "${REGISTRY}/${tgt}:%s" : "${REGISTRY}:${tgt}-%s", compact(["latest", VERSION])),
    tgt == "app" ? formatlist(GCP ? "${REGISTRY}/api:%s" : "${REGISTRY}:api-%s", compact(["latest", VERSION])) : []
  ) : []
}
```

**Build Target Details:**

| Target | Dockerfile | Build Stage | Platforms | Tag Format (AWS) | Tag Format (GCP) |
|--------|-----------|-------------|-----------|------------------|------------------|
| `app` (matrix variant) | `docker/Dockerfile` | `app` | `linux/amd64` | `$REGISTRY:app-$VERSION`, `$REGISTRY:api-$VERSION` | `$REGISTRY/app:$VERSION`, `$REGISTRY/api:$VERSION` |
| `scheduler` (matrix variant) | `docker/Dockerfile` | `scheduler` | `linux/amd64` | `$REGISTRY:scheduler-$VERSION` | `$REGISTRY/scheduler:$VERSION` |
| `events` (matrix variant) | `docker/Dockerfile` | `events` | `linux/amd64` | `$REGISTRY:events-$VERSION` | `$REGISTRY/events:$VERSION` |
| `app-httpd` | `docker/httpd/Dockerfile` | (none) | `linux/amd64` | `$REGISTRY:app-httpd-$VERSION` | `$REGISTRY/app-httpd:$VERSION` |
| `fleetbase-console` | `console/Dockerfile` | (none) | `linux/amd64`, `linux/arm64` | `$REGISTRY/fleetbase-console:$VERSION` | `$REGISTRY/fleetbase-console:$VERSION` |
| `fleetbase-api` | `docker/Dockerfile` | `app-release` | `linux/amd64`, `linux/arm64` | `$REGISTRY/fleetbase-api:$VERSION` | `$REGISTRY/fleetbase-api:$VERSION` |

**Sources:** [docker-bake.hcl:1-84]()

### Binary Compilation (FrankenPHP)

Beyond container images, Fleetbase provides standalone binaries for Linux and macOS using FrankenPHP. These are compiled via GitHub Actions:

- **Linux Build**: Uses `builds/linux/build-linux.sh` on `ubuntu-latest` [.github/workflows/build-binaries.yml:17-37]().
- **macOS Build**: Uses `builds/osx/build-osx.sh` on `macos-latest`, targeting ARM64 [.github/workflows/build-binaries.yml:38-64]().

The macOS build process [builds/osx/build-osx.sh:1-135]() involves:
1. Setting up PHP 8.4 using `asdf` or `brew`.
2. Cloning FrankenPHP and patching its build scripts.
3. Injecting `libgeos` support into the static PHP CLI builder [builds/osx/build-osx.sh:130-134]().
4. Compiling a static binary that includes the PHP runtime and Fleetbase application.

**Sources:** [.github/workflows/build-binaries.yml:1-64](), [builds/osx/build-osx.sh:1-135]()

## Service Configuration in Docker Compose

### Local Docker Compose Services

The [docker-compose.yml:1-115]() defines the complete local stack with eight services:

**docker-compose.yml Service Dependency Graph**

```mermaid
graph TB
    subgraph "Frontend Layer"
        ConsoleSvc["service: console<br/>image: fleetbase/fleetbase-console:latest<br/>ports: 4200:4200<br/>volumes: ./console/fleetbase.config.json"]
    end
    
    subgraph "Reverse Proxy"
        HttpdSvc["service: httpd<br/>build: docker/httpd/Dockerfile<br/>ports: 8000:80<br/>depends_on: application"]
    end
    
    subgraph "Application Services"
        AppSvc["service: application<br/>image: fleetbase/fleetbase-api:latest<br/>volumes: ./api/.env<br/>depends_on: database, cache, queue"]
        QueueSvc["service: queue<br/>image: fleetbase/fleetbase-api:latest<br/>command: php artisan queue:work<br/>depends_on: database, cache<br/>healthcheck: php artisan queue:status"]
        SchedulerSvc["service: scheduler<br/>image: fleetbase/fleetbase-api:latest<br/>command: go-crond --verbose root:./crontab<br/>depends_on: database, cache"]
    end
    
    subgraph "Data Layer"
        DbSvc["service: database<br/>image: mysql:8.0-oracle<br/>ports: 3306:3306<br/>volumes: ./docker/database/<br/>healthcheck: mysqladmin ping"]
        CacheSvc["service: cache<br/>image: redis:4-alpine<br/>healthcheck: redis-cli ping"]
    end
    
    subgraph "Real-Time Layer"
        SocketSvc["service: socket<br/>image: socketcluster/socketcluster:v17.4.0<br/>platform: linux/amd64<br/>ports: 38000:8000<br/>env: SOCKETCLUSTER_WORKERS=10"]
    end
    
    ConsoleSvc -->|mount config| ConsoleSvc
    HttpdSvc --> AppSvc
    AppSvc --> DbSvc
    AppSvc --> CacheSvc
    AppSvc --> QueueSvc
    QueueSvc --> DbSvc
    QueueSvc --> CacheSvc
    SchedulerSvc --> DbSvc
    SchedulerSvc --> CacheSvc
```

**Service Specifications:**

| Service Name | Image | Command Override | Ports | Health Check | depends_on |
|--------------|-------|------------------|-------|--------------|------------|
| `cache` [docker-compose.yml:2-9]() | `redis:4-alpine` | (none) | (none) | `redis-cli ping` | (none) |
| `database` [docker-compose.yml:11-26]() | `mysql:8.0-oracle` | (none) | `3306:3306` | `mysqladmin ping -h localhost` | (none) |
| `socket` [docker-compose.yml:28-39]() | `socketcluster/socketcluster:v17.4.0` | (none) | `38000:8000` | (none) | (none) |
| `scheduler` [docker-compose.yml:41-54]() | `fleetbase/fleetbase-api:latest` | `go-crond --verbose root:./crontab` | (none) | (none) | `database`, `cache` |
| `queue` [docker-compose.yml:56-74]() | `fleetbase/fleetbase-api:latest` | `php artisan queue:work` | (none) | `php artisan queue:status` | `database`, `cache` |
| `console` [docker-compose.yml:76-81]() | `fleetbase/fleetbase-console:latest` | (none) | `4200:4200` | (none) | (none) |
| `application` [docker-compose.yml:83-106]() | `fleetbase/fleetbase-api:latest` | (none, uses FrankenPHP) | (none) | (none) | `database`, `cache`, `queue` |
| `httpd` [docker-compose.yml:108-115]() | Custom build from `docker/httpd/Dockerfile` | (none, nginx) | `8000:80` | (none) | `application` |

**Sources:** [docker-compose.yml:1-115]()

## Pre-Deployment Hooks

### The `deploy.sh` Script

Before each deployment, Fleetbase runs the `deploy.sh` script to perform database migrations and other setup tasks. This ensures the database schema is up-to-date before new application code runs.

**In ECS deployments** [.github/workflows/cd.yml:117-128]():
```bash
env "ECS_RUN.SERVICE=${API_SERVICE}" "ECS_RUN.LAUNCH_TYPE=FARGATE" \
  ./ecs-tool run -l "ecs-tool" \
    --image_tag '{container_name}-${{ env.VERSION }}' \
    --cluster "${CLUSTER}" \
    --task_definition "${TASK_DEF}" \
    --container_name "${CONTAINER_NAME}" \
    ./deploy.sh
```

**In local deployments** [scripts/docker-install.sh:164]():
```bash
docker compose exec application bash -c "./deploy.sh"
```

The script is executed as a one-off task before service updates to prevent running migrations on outdated code.

**Sources:** [.github/workflows/cd.yml:117-128](), [scripts/docker-install.sh:164]()

## Service Naming Conventions

### ECS Service Resolution

The CD workflow includes intelligent service name resolution in the "Resolve ECS Targets" step [.github/workflows/cd.yml:76-112]() to support both legacy and modern naming schemes.

**Detection Logic:**

```bash
# Detect naming scheme by checking if new cluster exists
NEW_CLUSTER="${PROJECT}-${STACK}-cluster"
if aws ecs describe-clusters --region "${AWS_REGION}" --clusters "${NEW_CLUSTER}" \
    --query "clusters[?status=='ACTIVE'].clusterArn" --output text 2>/dev/null | grep -q .; then
  # New scheme: use cluster suffix and service prefixes
  CLUSTER="${NEW_CLUSTER}"
  SERVICE_PREFIX="${PROJECT}-${STACK}-"
  SERVICE_BASE="api"
else
  # Legacy scheme: no suffixes/prefixes
  CLUSTER="${PROJECT}-${STACK}"
  SERVICE_PREFIX=""
  SERVICE_BASE="app"
fi
```

**Sources:** [.github/workflows/cd.yml:76-112]()

## Next Steps

For specific deployment scenarios, refer to the following pages:

- **Automated Deployments**: See [CI/CD Pipelines](#7.1) for GitHub Actions workflows
- **Building Images**: See [Build System](#7.2) for Docker build configuration and binary compilation
- **Local Setup**: See [Container Deployment](#7.3) for Docker Compose details
- **AWS Production**: See [Cloud Deployment (AWS)](#7.4) for ECS, RDS, and infrastructure setup
- **Kubernetes**: See [Kubernetes with Helm](#7.5) for Helm chart deployment
- **Migrations**: See [Deployment Scripts](#7.6) for pre-deployment hooks and database migrations

---

# Page: CI/CD Pipelines

# CI/CD Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/custom.md](.github/ISSUE_TEMPLATE/custom.md)
- [.github/workflows/build-binaries.yml](.github/workflows/build-binaries.yml)
- [.github/workflows/cd.yml](.github/workflows/cd.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/create-release.yml](.github/workflows/create-release.yml)
- [.github/workflows/discord-announcement.yml](.github/workflows/discord-announcement.yml)
- [.github/workflows/publish-docker-images.yml](.github/workflows/publish-docker-images.yml)
- [PULL_REQUEST_TEMPLATE.md](PULL_REQUEST_TEMPLATE.md)
- [builds/osx/build-osx.sh](builds/osx/build-osx.sh)
- [docker-bake.hcl](docker-bake.hcl)
- [workflows/README.md](workflows/README.md)
- [workflows/gitlab-ci.yml](workflows/gitlab-ci.yml)

</details>



This document details the continuous integration and continuous deployment (CI/CD) infrastructure for Fleetbase, covering GitHub Actions workflows, Docker build processes, and automated deployment to cloud environments. The system orchestrates multi-stage builds and deployments for both the Laravel API backend and Ember.js console frontend.

## Overview

The Fleetbase CI/CD system consists of several GitHub Actions workflows located in `.github/workflows/`. These workflows handle everything from pull request validation to production deployments and binary distribution.

### Workflow Inventory

| Workflow File | Trigger | Purpose |
|---------------|---------|---------|
| `ci.yml` | Push to `main`, PRs, version tags | Validates builds using `docker-bake.hcl` without pushing images. |
| `cd.yml` | Push to `deploy/*` branches | Deploys backend services to AWS ECS and frontend to S3. |
| `create-release.yml` | Push version tags (`v*`) | Creates official GitHub releases with `RELEASE.md` content. |
| `build-binaries.yml` | After release completion | Compiles static FrankenPHP binaries for Linux and macOS. |
| `publish-docker-images.yml`| Push version tags (`v*`) | Builds and pushes official images to Docker Hub. |
| `discord-announcement.yml` | After release completion | Sends release notifications to Discord via webhooks. |

### Workflow Trigger Architecture

```mermaid
graph TB
    subgraph "GitHub Events"
        PushMain["git push origin main"]
        PushTag["git push origin v*"]
        PushDeploy["git push origin deploy/*"]
        PullRequest["Pull Request to main"]
    end
    
    subgraph "CI Workflow (.github/workflows/ci.yml)"
        CIWorkflow["on: push.branches: [main]<br/>on: push.tags: [v*]<br/>on: pull_request"]
        CIBuild["docker/bake-action@v2<br/>files: ./docker-bake.hcl"]
    end
    
    subgraph "Release Workflows"
        CreateRelease["create-release.yml<br/>on: push.tags: [v*]"]
        BuildBinaries["build-binaries.yml<br/>on: workflow_run: Create Release"]
        PublishDocker["publish-docker-images.yml<br/>on: push.tags: [v*]"]
        DiscordAnnounce["discord-announcement.yml<br/>on: workflow_run: Create Release"]
    end
    
    subgraph "CD Workflow (.github/workflows/cd.yml)"
        CDSetup["setup job<br/>Extract environment from branch"]
        BuildServiceJob["build_service job<br/>AWS ECS deployment"]
        BuildFrontendJob["build_frontend job<br/>S3 static deployment"]
    end
    
    PushMain --> CIWorkflow
    PullRequest --> CIWorkflow
    PushTag --> CIWorkflow
    PushTag --> CreateRelease
    PushTag --> PublishDocker
    PushDeploy --> CDSetup
    
    CIWorkflow --> CIBuild
    
    CreateRelease --> BuildBinaries
    CreateRelease --> DiscordAnnounce
    
    CDSetup --> BuildServiceJob
    BuildServiceJob --> BuildFrontendJob
```

Sources: [.github/workflows/ci.yml:3-9](), [.github/workflows/cd.yml:3-5](), [.github/workflows/create-release.yml:2-5](), [.github/workflows/build-binaries.yml:3-7](), [.github/workflows/publish-docker-images.yml:3-6](), [.github/workflows/discord-announcement.yml:3-6]()

## Continuous Integration Pipeline

The CI pipeline in `.github/workflows/ci.yml` validates code changes through automated container builds. It ensures that the monorepo remains buildable across all core components.

### CI Workflow Steps
1. **Checkout Code**: Retrieves source code with `submodules: recursive` to include all internal packages [[.github/workflows/ci.yml:17-20]]().
2. **Prepare Composer Auth**: Injects `_GITHUB_AUTH_TOKEN` into a `composer-auth.json` file to allow the Docker build to pull private PHP dependencies [[.github/workflows/ci.yml:25-31]]().
3. **Build and Release**: Uses `docker/bake-action@v2` with `./docker-bake.hcl` to trigger multi-target builds [[.github/workflows/ci.yml:33-38]]().

Sources: [.github/workflows/ci.yml:17-38]()

## Continuous Deployment Pipeline

The CD pipeline in `.github/workflows/cd.yml` handles the complex orchestration of building images, running migrations, and updating cloud infrastructure.

### Environment & Target Resolution
The `setup` job extracts the environment name (e.g., `staging`, `production`) from the branch name `deploy/{environment}` [[.github/workflows/cd.yml:16-27]](). 

The `build_service` job dynamically resolves AWS ECS targets based on the naming scheme [[.github/workflows/cd.yml:76-112]]():
- **New Scheme**: Uses `${PROJECT}-${STACK}-cluster`.
- **Legacy Scheme**: Uses `${PROJECT}-${STACK}`.
- **Services**: Resolves names for `API_SERVICE`, `SCHEDULER_SERVICE`, and `EVENTS_SERVICE`.

### Backend Service Deployment Sequence

```mermaid
graph TB
    subgraph "Build & Push"
        Bake["docker/bake-action@v2<br/>Targets: app, scheduler, events<br/>Push to ECR"]
    end
    
    subgraph "Pre-Deployment"
        RunDeploy["ecs-tool run<br/>Executes ./deploy.sh<br/>Database Migrations"]
    end
    
    subgraph "Service Update"
        DeployServices["ecs-tool deploy<br/>Updates ECS Services<br/>Rolling Update"]
    end
    
    Bake --> RunDeploy
    RunDeploy --> DeployServices
```

The pipeline uses `ecs-tool` to run `deploy.sh` as a standalone Fargate task before updating the long-running services [[.github/workflows/cd.yml:113-134]]().

Sources: [.github/workflows/cd.yml:76-134]()

### Frontend Console Deployment
The `build_frontend` job builds the Ember.js application and syncs assets to S3.
- **SSM Configuration**: Uses `ssm-parent` to fetch secrets and configuration from AWS Systems Manager [[.github/workflows/cd.yml:164-173]]().
- **Build Environment**: Installs Node.js 18 and `pnpm` 9.5.0 [[.github/workflows/cd.yml:174-185]]().
- **Registry Auth**: Configures `.npmrc` for both GitHub Packages and the private Fleetbase registry [[.github/workflows/cd.yml:200-209]]().

Sources: [.github/workflows/cd.yml:136-209]()

## Docker Bake System

The `docker-bake.hcl` file is the central configuration for all Docker builds. It uses HCL to define targets, matrices, and tagging logic.

### Build Matrix Strategy
The `app` target uses a matrix to build three distinct functional images from the same context [[docker-bake.hcl:16-22]]():
- `app` (The API server)
- `scheduler` (The task runner)
- `events` (The SocketCluster event server)

### Tagging Logic
The configuration generates tags dynamically based on the `REGISTRY`, `VERSION`, and `GCP` variables [[docker-bake.hcl:31-42]](). If the target is the base `app`, it also creates an `api` alias for backwards compatibility.

Sources: [docker-bake.hcl:16-42]()

## Binary Distribution Pipeline

The `build-binaries.yml` workflow automates the creation of standalone Fleetbase binaries using FrankenPHP.

### Compilation Process
1. **Linux Build**: Runs `./builds/linux/build-linux.sh` on an `ubuntu-latest` runner [[.github/workflows/build-binaries.yml:17-26]]().
2. **macOS Build**: Runs `./builds/osx/build-osx.sh` on a `macos-latest` runner [[.github/workflows/build-binaries.yml:38-54]]().
3. **Artifact Upload**: If triggered by a release, it uploads the resulting binaries (e.g., `fleetbase-linux-x86_64`, `fleetbase-darwin-arm64`) to the GitHub Release [[.github/workflows/build-binaries.yml:27-37]](), [[.github/workflows/build-binaries.yml:55-64]]().

### macOS Build Details
The `build-osx.sh` script handles complex dependency management for static PHP compilation:
- Installs PHP 8.4 via `asdf` if not present [[builds/osx/build-osx.sh:63-95]]().
- Clones and patches `frankenphp` for static building [[builds/osx/build-osx.sh:97-110]]().
- Injects `libgeos` support into the `static-php-cli` build process [[builds/osx/build-osx.sh:130-143]]().

Sources: [.github/workflows/build-binaries.yml:17-64](), [builds/osx/build-osx.sh:63-143]()

## Release Management

Fleetbase uses a multi-stage release process triggered by Git tags.

### Release Workflow Chain
1. **Create Release**: Triggered by `v*` tags. It publishes the GitHub Release using `RELEASE.md` as the body [[.github/workflows/create-release.yml:1-21]]().
2. **Docker Hub Release**: `publish-docker-images.yml` builds and pushes the `fleetbase-console` and `fleetbase-api` targets to Docker Hub [[.github/workflows/publish-docker-images.yml:1-51]]().
3. **Announcements**: `discord-announcement.yml` fetches the release notes and posts them to a Discord webhook [[.github/workflows/discord-announcement.yml:1-61]]().

Sources: [.github/workflows/create-release.yml:1-21](), [.github/workflows/publish-docker-images.yml:1-51](), [.github/workflows/discord-announcement.yml:1-61]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-binaries.yml](.github/workflows/build-binaries.yml)
- [.github/workflows/create-release.yml](.github/workflows/create-release.yml)
- [.github/workflows/discord-announcement.yml](.github/workflows/discord-announcement.yml)
- [.github/workflows/publish-docker-images.yml](.github/workflows/publish-docker-images.yml)
- [RELEASE.md](RELEASE.md)
- [builds/linux/build-linux.sh](builds/linux/build-linux.sh)
- [builds/linux/spc/libgeos-linux.php](builds/linux/spc/libgeos-linux.php)
- [builds/linux/spc/libgeos-unix.php](builds/linux/spc/libgeos-unix.php)
- [builds/linux/static-build.Dockerfile](builds/linux/static-build.Dockerfile)
- [builds/osx/build-osx.sh](builds/osx/build-osx.sh)
- [builds/osx/spc/UnixBuilderBase-macos.php](builds/osx/spc/UnixBuilderBase-macos.php)
- [builds/osx/spc/libgeos-macos.php](builds/osx/spc/libgeos-macos.php)
- [builds/osx/spc/libgeos-unix.php](builds/osx/spc/libgeos-unix.php)
- [docker-compose.yml](docker-compose.yml)
- [docker/Dockerfile](docker/Dockerfile)

</details>



This document describes the build system for Fleetbase, covering Docker image construction, FrankenPHP static binary compilation, and build automation workflows. The build system supports multiple deployment targets and produces both containerized images and standalone executables.

---

## Overview

The Fleetbase build system consists of three primary components:

1.  **Docker Image Builds**: Multi-stage builds producing service-specific container images.
2.  **Binary Compilation**: FrankenPHP static executables for Linux (x86_64) and macOS (ARM64) with embedded application code.
3.  **Frontend Assets**: Ember.js console build with extension generation.

Sources: [docker/Dockerfile:1-172](), [.github/workflows/build-binaries.yml:1-64](), [RELEASE.md:45-51]()

---

## Docker Build Architecture

### Build Configuration via docker-bake

The build system uses Docker Bake (HCL) to define a build matrix from a single `Dockerfile`. This allows generating specialized images for the API, Scheduler, and Queue Worker from a common base.

```mermaid
graph TB
    subgraph "docker-bake.hcl Configuration"
        Bake["docker-bake.hcl"]
        ConsoleTarget["fleetbase-console"]
        APITarget["fleetbase-api"]
    end
    
    subgraph "Dockerfile Stages"
        Base["base stage<br/>PHP 8.2 + Extensions"]
        App["app stage<br/>Production API"]
        AppDev["app-dev stage<br/>Development + Watch"]
        Sched["scheduler stage<br/>go-crond"]
        Events["events stage<br/>Queue Worker"]
    end

    APITarget --> Base
    Base --> App
    Base --> AppDev
    Base --> Sched
    Base --> Events
    
    ConsoleTarget --> ConsoleBuild["Console Nginx Image"]
```

**Docker Build Targets**

| Target | Base Stage | Entry Point | Command | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| `app` | `base` | `ssm-parent` | `octane:frankenphp` | Production API (Port 8000) |
| `app-dev` | `base` | `docker-php-entrypoint` | `octane:frankenphp --watch` | Local Dev with hot reload |
| `scheduler` | `base` | `ssm-parent` | `go-crond` | Cron task execution |
| `events` | `base` | `ssm-parent` | `artisan queue:work` | Background job processing |

Sources: [.github/workflows/publish-docker-images.yml:42-50](), [docker/Dockerfile:138-172](), [docker-compose.yml:41-111]()

### Multi-Stage Dockerfile Implementation

The `Dockerfile` implements a heavy base stage to cache system dependencies and PHP extensions, followed by light service-specific stages.

**Key Build Steps in Base Stage:**
1.  **System Packages**: Installs `git`, `nodejs`, `npm`, `pnpm`, and `uuid-runtime` [docker/Dockerfile:6-8]().
2.  **PHP Extensions**: Installs core extensions (`pdo_mysql`, `redis`, `gd`, `imagick`, etc.) using `install-php-extensions` [docker/Dockerfile:10-26]().
3.  **GEOS Compilation**: Downloads and compiles `php-geos` from source to enable spatial operations [docker/Dockerfile:28-50]().
4.  **SSM Parent**: Copies `ssm-parent` for AWS Parameter Store integration at runtime [docker/Dockerfile:61]().
5.  **Composer Optimization**: Copies `composer.json` and `composer.lock` separately to leverage layer caching for vendor dependencies [docker/Dockerfile:110-113]().

Sources: [docker/Dockerfile:1-137]()

---

## FrankenPHP Static Binary Compilation

Fleetbase produces standalone static binaries that embed the entire PHP runtime, the FrankenPHP server, and the Laravel application code into a single executable.

### Compilation Workflow

The build process is managed by GitHub Actions and uses `static-php-cli` (SPC) to link all components.

```mermaid
graph TD
    subgraph "Source Components"
        PHP["PHP 8.2 Runtime"]
        FPHP["FrankenPHP Source"]
        AppCode["/api (Laravel Code)"]
        GEOS["libgeos (Static Lib)"]
    end

    subgraph "Build Process (build-osx.sh / static-build.Dockerfile)"
        SPC["static-php-cli"]
        Patch["Patch source.json & ext.json"]
        Embed["EMBED=dist/app"]
        Compile["./build-static.sh"]
    end

    PHP --> SPC
    FPHP --> SPC
    AppCode --> Embed
    GEOS --> Patch
    SPC --> Compile
    Embed --> Compile
    Compile --> Binary["fleetbase-linux-x86_64 / fleetbase-darwin-arm64"]
```

### Linux Build (x86_64)
The Linux build uses a specialized Docker image `dunglas/frankenphp:static-builder` [builds/linux/static-build.Dockerfile:2]().
- **Dependency Injection**: It patches `source.json` and `ext.json` within the `static-php-cli` configuration to include `libgeos` [builds/linux/static-build.Dockerfile:35-53]().
- **Application Embedding**: The application code from `./api` is copied to `/go/src/app/dist/app` and embedded during the final build step [builds/linux/static-build.Dockerfile:7-93]().

### macOS Build (ARM64)
The macOS build runs natively on `macos-latest` runners using `asdf` to manage a temporary PHP 8.4 build environment [builds/osx/build-osx.sh:87-94]().
- **Build Flags**: Sets specific `CPPFLAGS` and `LDFLAGS` to link Homebrew-installed libraries like `openssl@3` and `libxml2` on Apple Silicon [builds/osx/build-osx.sh:82-85]().
- **Framework Linking**: Patches the Caddy build process to include the macOS `CoreServices` framework [builds/osx/build-osx.sh:160-166]().

Sources: [builds/linux/static-build.Dockerfile:1-93](), [builds/osx/build-osx.sh:1-188](), [.github/workflows/build-binaries.yml:1-64]()

---

## Build Automation Workflows

### CI/CD Integration

Fleetbase uses a multi-stage workflow to ensure releases are consistent across Docker and Binaries.

| Workflow | Trigger | Action |
| :--- | :--- | :--- |
| `Create Release` | Tag `v*` | Creates GitHub Release and uploads `RELEASE.md` [`.github/workflows/create-release.yml:1-20`]() |
| `Fleetbase Docker Images` | Tag `v*` | Uses `docker/bake-action` to push images to Docker Hub [`.github/workflows/publish-docker-images.yml:1-51`]() |
| `Build Fleetbase Binaries` | Release Created | Compiles static binaries and attaches them to the release [`.github/workflows/build-binaries.yml:1-64`]() |
| `Discord Announcement` | Release Created | Sends `RELEASE.md` content to Discord via webhook [`.github/workflows/discord-announcement.yml:1-61`]() |

### Release Versioning
The version is centrally defined in the `Dockerfile` and updated during the release process.
- **Current Version**: `0.7.33` [docker/Dockerfile:78]()
- **Component Tracking**: The `RELEASE.md` file tracks individual versions for `core-api`, `fleetops`, and `ember-ui` [RELEASE.md:45-51]().

Sources: [RELEASE.md:1-61](), [.github/workflows/publish-docker-images.yml:1-51](), [.github/workflows/build-binaries.yml:1-64]()

---

## Build System Entity Map

This diagram maps build-time environment variables and scripts to the resulting infrastructure entities.

```mermaid
graph LR
    subgraph "Input Space"
        ENV_VER["FLEETBASE_VERSION (0.7.33)"]
        ENV_ENV["APP_ENV (production)"]
        GH_KEY["GITHUB_AUTH_KEY"]
    end

    subgraph "Script Space"
        DS["deploy.sh"]
        BS["build-static.sh"]
        BAKE["docker-bake.hcl"]
    end

    subgraph "Entity Space"
        API_IMG["fleetbase/fleetbase-api:latest"]
        CON_IMG["fleetbase/fleetbase-console:latest"]
        BIN_LX["fleetbase-linux-x86_64"]
        BIN_OSX["fleetbase-darwin-arm64"]
    end

    ENV_VER --> API_IMG
    GH_KEY --> API_IMG
    BAKE --> API_IMG
    BAKE --> CON_IMG
    BS --> BIN_LX
    BS --> BIN_OSX
    DS --> API_IMG
```

Sources: [docker/Dockerfile:78-85](), [builds/linux/build-linux.sh:13](), [builds/osx/build-osx.sh:32](), [.github/workflows/publish-docker-images.yml:23-24]()

---

# Page: Container Deployment

# Container Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RELEASE.md](RELEASE.md)
- [api/deploy.sh](api/deploy.sh)
- [docker-compose.override.yml.example](docker-compose.override.yml.example)
- [docker-compose.yml](docker-compose.yml)
- [docker/Dockerfile](docker/Dockerfile)
- [scripts/docker-install.sh](scripts/docker-install.sh)

</details>



This document details the Docker Compose deployment configuration for Fleetbase, covering local development and staging environments. For production cloud deployments, see [Cloud Deployment (AWS)](#7.4) and [Kubernetes with Helm](#7.5). For details about the CI/CD automation that builds these containers, see [CI/CD Pipelines](#7.1) and [Build System](#7.2).

## Overview

Fleetbase uses Docker Compose to orchestrate eight containerized services that together provide the complete application stack. This deployment pattern is suitable for local development, testing, and small-scale staging environments. The configuration uses pre-built images from Docker Hub (`fleetbase/fleetbase-api:latest`) or locally built images during development.

The deployment architecture separates concerns into distinct service containers: database persistence (MySQL), caching and queueing (Redis), real-time communication (SocketCluster), background processing (scheduler and queue workers), HTTP serving (Nginx), API processing (Laravel Octane with FrankenPHP), and frontend delivery (Ember.js console).

Sources: [docker-compose.yml:1-115]()

## Service Architecture

### Service Dependency Graph

```mermaid
graph TB
    httpd["httpd<br/>(Nginx Proxy)"]
    console["console<br/>(Ember.js Frontend)"]
    application["application<br/>(Laravel Octane API)"]
    scheduler["scheduler<br/>(Cron Jobs)"]
    queue["queue<br/>(Queue Worker)"]
    database["database<br/>(MySQL 8.0)"]
    cache["cache<br/>(Redis 4-alpine)"]
    socket["socket<br/>(SocketCluster v17.4.0)"]
    
    httpd -->|"proxy :80 → :8000"| application
    application -->|"depends_on"| database
    application -->|"depends_on"| cache
    application -->|"depends_on"| queue
    queue -->|"depends_on"| database
    queue -->|"depends_on"| cache
    scheduler -->|"depends_on"| database
    scheduler -->|"depends_on"| cache
    console -.->|"browser connects"| httpd
    console -.->|"WebSocket :38000"| socket
```

Sources: [docker-compose.yml:1-115]()

### Container to Image Mapping

| Service | Image | Purpose | Ports Exposed |
|---------|-------|---------|---------------|
| `cache` | `redis:4-alpine` | Cache and queue backend | None (internal only) |
| `database` | `mysql:8.0-oracle` | Persistent data storage | `3306:3306` |
| `socket` | `socketcluster/socketcluster:v17.4.0` | Real-time WebSocket server | `38000:8000` |
| `scheduler` | `fleetbase/fleetbase-api:latest` | Cron job execution | None |
| `queue` | `fleetbase/fleetbase-api:latest` | Background job processing | None |
| `console` | Build from `./console/Dockerfile` | Frontend Ember.js application | `4200:4200` |
| `application` | `fleetbase/fleetbase-api:latest` | Main API server (Laravel Octane) | None (proxied via httpd) |
| `httpd` | Built from `docker/httpd/Dockerfile` | Nginx reverse proxy | `8000:80` |

Sources: [docker-compose.yml:2-115](), [docker/Dockerfile:1-172]()

## Service Definitions

### Cache Service (Redis)

The `cache` service provides Redis 4-alpine for both caching and queue message storage. It includes a health check that pings Redis every 10 seconds with 5-second timeout and 5 retries.

```yaml
cache:
  image: redis:4-alpine
  restart: unless-stopped
  healthcheck:
    test: ["CMD", "redis-cli", "ping"]
    interval: 10s
    timeout: 5s
    retries: 5
```

Sources: [docker-compose.yml:2-9]()

### Database Service (MySQL)

The `database` service runs MySQL 8.0 with the `fleetbase` database created automatically. It mounts initialization scripts from `docker/database/` and persists data to `docker/database/mysql/`.

**Port Mapping**: `3306:3306` allows direct database access from the host machine for debugging.

**Volume Mounts**:
- `./docker/database/:/docker-entrypoint-initdb.d/` - Initialization scripts
- `./docker/database/mysql:/var/lib/mysql` - Persistent storage

Sources: [docker-compose.yml:11-26]()

### Socket Service (SocketCluster)

The `socket` service provides real-time WebSocket communication using SocketCluster v17.4.0. It's configured with 10 workers and 10 brokers for concurrent connection handling.

**Platform**: Explicitly set to `linux/amd64` for compatibility.

**Configuration**: The `SOCKETCLUSTER_OPTIONS` environment variable can be overridden via `docker-compose.override.yml` to set CORS origins:
- Production: `{"origins":"https://yourdomain.com:*"}`
- Development: `{"origins":"http://localhost:*"}`

Sources: [docker-compose.yml:28-40](), [docker-compose.override.yml.example:19-25]()

### Scheduler Service

The `scheduler` service executes scheduled tasks using `go-crond`, a Go-based cron daemon. It uses the same `fleetbase/fleetbase-api:latest` image as the application but with a different entrypoint.

**Command**: `["go-crond", "--verbose", "root:./crontab"]`

The crontab file is embedded in the Docker image at build time from [docker/crontab]().

**Environment Variables**:
- `DATABASE_URL`: `mysql://root@database/fleetbase`
- `QUEUE_CONNECTION`: `redis`
- `CACHE_DRIVER`: `redis`
- `REDIS_URL`: `tcp://cache`

Sources: [docker-compose.yml:41-54](), [docker/Dockerfile:133-136]()

### Queue Service

The `queue` service processes background jobs from the Redis queue using Laravel's queue worker. It includes a health check that runs `php artisan queue:status` every 30 seconds.

**Command**: `["php", "artisan", "queue:work"]`

**Health Check**:
```yaml
healthcheck:
  test: ["CMD", "php", "artisan", "queue:status"]
  interval: 30s
  timeout: 10s
  retries: 3
```

Sources: [docker-compose.yml:56-74]()

### Console Service

The `console` service serves the Ember.js frontend application. It mounts the runtime configuration file `fleetbase.config.json` to allow dynamic configuration without rebuilding the image.

**Volume Mount**: `./console/fleetbase.config.json:/usr/share/nginx/html/fleetbase.config.json`

Sources: [docker-compose.yml:76-85]()

### Application Service

The `application` service is the core Laravel Octane API server running on FrankenPHP. It mounts the `.env` file for environment-specific configuration and depends on database, cache, and queue services.

**Volume Mount**: `./api/.env:/fleetbase/api/.env`

**Key Environment Variables**:
- `ENVIRONMENT`: `development`
- `DATABASE_URL`: `mysql://root@database/fleetbase`
- `QUEUE_CONNECTION`: `redis`
- `CACHE_DRIVER`: `redis`
- `BROADCAST_DRIVER`: `socketcluster`
- `REGISTRY_HOST`: `https://registry.fleetbase.io`
- `OSRM_HOST`: `https://router.project-osrm.org`

The default command from the Dockerfile starts Octane with FrankenPHP: `php artisan octane:frankenphp --max-requests=1000 --port=8000 --host=0.0.0.0`

Sources: [docker-compose.yml:87-110](), [docker/Dockerfile:169-171]()

### HTTPD Service (Nginx)

The `httpd` service provides an Nginx reverse proxy that routes HTTP traffic to the application service.

**Build Context**:
```yaml
httpd:
  build:
    context: .
    dockerfile: docker/httpd/Dockerfile
  ports:
    - "8000:80"
  depends_on:
    - application
```

Sources: [docker-compose.yml:112-118]()

## Environment Configuration Flow

```mermaid
graph LR
    env_file["./api/.env<br/>(Host File)"]
    config_file["./console/fleetbase.config.json<br/>(Host File)"]
    
    env_vars["Environment Variables<br/>(docker-compose.yml)"]
    
    app_container["application container<br/>/fleetbase/api/.env"]
    console_container["console container<br/>/usr/share/nginx/html/fleetbase.config.json"]
    
    scheduler_env["scheduler environment"]
    queue_env["queue environment"]
    
    env_file -->|"volume mount"| app_container
    config_file -->|"volume mount"| console_container
    env_vars -->|"runtime injection"| scheduler_env
    env_vars -->|"runtime injection"| queue_env
    env_vars -->|"runtime injection"| app_container
```

Sources: [docker-compose.yml:41-111]()

## Docker Image Build Targets

The `fleetbase/fleetbase-api:latest` image is built from a multi-stage Dockerfile with several named targets. The docker-compose configuration uses different stages for different services:

### Multi-Stage Build Diagram

```mermaid
graph TB
    base["base<br/>(dunglas/frankenphp:1.11-php8.2-bookworm)"]
    
    scheduler_dev["scheduler-dev<br/>(go-crond entrypoint)"]
    scheduler["scheduler<br/>(ssm-parent + go-crond)"]
    events_dev["events-dev<br/>(queue:work)"]
    events["events<br/>(ssm-parent + queue:work)"]
    app_dev["app-dev<br/>(octane:frankenphp --watch)"]
    app_release["app-release<br/>(octane:frankenphp)"]
    app["app<br/>(ssm-parent + octane:frankenphp)"]
    
    base --> scheduler_dev
    base --> scheduler
    base --> events_dev
    base --> events
    base --> app_dev
    base --> app_release
    base --> app
```

### Target Usage Mapping

| Build Target | Used By | Purpose |
|--------------|---------|---------|
| `base` | All targets | Common base with PHP extensions, Composer, Node.js, go-crond |
| `scheduler-dev` | Local development | Scheduler without ssm-parent |
| `scheduler` | Production | Scheduler with ssm-parent for config management |
| `events-dev` | Local development | Queue worker without ssm-parent |
| `events` | Production | Queue worker with ssm-parent |
| `app-dev` | Local development | API with file watching enabled |
| `app-release` | Docker Hub releases | Production API without ssm-parent |
| `app` | AWS/GCP deployment | Production API with ssm-parent |

Sources: [docker/Dockerfile:139-171]()

## Volume Mounts and Persistence

### Persistent Data Volumes

```mermaid
graph LR
    host_db["./docker/database/mysql"]
    host_init["./docker/database/"]
    host_env["./api/.env"]
    host_config["./console/fleetbase.config.json"]
    
    db_data["/var/lib/mysql<br/>(database container)"]
    db_init["/docker-entrypoint-initdb.d/<br/>(database container)"]
    app_env["/fleetbase/api/.env<br/>(application container)"]
    console_config["/usr/share/nginx/html/fleetbase.config.json<br/>(console container)"]
    
    host_db -->|"persistent storage"| db_data
    host_init -->|"initialization scripts"| db_init
    host_env -->|"environment config"| app_env
    host_config -->|"runtime config"| console_config
```

Sources: [docker-compose.yml:16-90]()

## Deployment Automation

The `scripts/docker-install.sh` script provides an interactive wizard to configure and deploy these containers. It handles:

1.  **Pre-flight checks**: Validating Docker, Git, and port availability.
2.  **Secret generation**: Creating secure random passwords for the database.
3.  **Environment selection**: Configuring `development` or `production` modes.
4.  **Database setup**: Choosing between bundled MySQL or external RDS.

Once containers are running, the `api/deploy.sh` script is executed within the `application` container to finalize the environment:

| Function | Command |
|----------|---------|
| Create Database | `php artisan mysql:createdb` |
| Migrate Schema | `php artisan migrate --force` |
| Seed Data | `php artisan fleetbase:seed` |
| Setup Permissions | `php artisan fleetbase:create-permissions` |
| Sync Scheduler | `php artisan schedule-monitor:sync` |
| Initialize Registry | `php artisan registry:init` |

Sources: [scripts/docker-install.sh:45-158](), [api/deploy.sh:1-40]()

## Service Management

### Initial Setup

```bash
# Pull latest images
docker compose pull

# Start services
docker compose up -d

# Run deployment lifecycle
docker compose exec application bash -c "./deploy.sh"
```

Sources: [RELEASE.md:34-42]()

---

# Page: Cloud Deployment (AWS)

# Cloud Deployment (AWS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cd.yml](.github/workflows/cd.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/cloud.yml](.github/workflows/cloud.yml)
- [api/.ssm-parent.yaml](api/.ssm-parent.yaml)
- [docker-bake.hcl](docker-bake.hcl)

</details>



This document describes the deployment architecture and processes for running Fleetbase on Amazon Web Services (AWS). The system uses ECS Fargate for container orchestration, RDS MySQL for the database, ElastiCache Redis for caching, S3 for static assets, and CloudFront for CDN distribution. The deployment is fully automated through GitHub Actions CD pipelines.

For local Docker-based deployments, see [Container Deployment](#7.3). For Kubernetes deployments on GCP, see [Kubernetes with Helm](#7.5). For the CI/CD pipeline overview, see [CI/CD Pipelines](#7.1).

## AWS Infrastructure Overview

The AWS deployment architecture leverages managed services to provide a scalable, highly available logistics platform. The infrastructure is provisioned to support three separate ECS services, managed database and cache layers, and a globally distributed frontend.

### Infrastructure Components

```mermaid
graph TB
    subgraph "Network Layer"
        VPC["VPC<br/>Private Subnets + NAT"]
        ALB["Application Load Balancer<br/>SSL/TLS Termination"]
        SG["Security Groups<br/>Service Isolation"]
    end
    
    subgraph "Compute - ECS Fargate"
        Cluster["ECS Cluster<br/>{PROJECT}-{STACK}-cluster"]
        APIService["ECS Service: API<br/>{PROJECT}-{STACK}-api<br/>Auto-scaling"]
        SchedulerService["ECS Service: Scheduler<br/>{PROJECT}-{STACK}-scheduler<br/>Single Replica"]
        EventsService["ECS Service: Events<br/>{PROJECT}-{STACK}-events<br/>Auto-scaling"]
    end
    
    subgraph "Data Layer"
        RDS["RDS MySQL 8.0<br/>Multi-AZ<br/>Automated Backups"]
        ElastiCache["ElastiCache Redis<br/>Cache Cluster<br/>Queue Backend"]
    end
    
    subgraph "Storage & CDN"
        ECR["ECR Registry<br/>{REGISTRY}/{PROJECT}-{STACK}"]
        S3Console["S3 Bucket<br/>{PROJECT}-{STACK}-console"]
        CloudFront["CloudFront Distribution<br/>Global Edge Locations"]
    end
    
    subgraph "Messaging"
        SQS["SQS Queue<br/>Background Jobs"]
        SES["SES<br/>Email Delivery"]
    end
    
    subgraph "Configuration"
        SSM["SSM Parameter Store<br/>/actions/{PROJECT}/{STACK}/configuration"]
        Secrets["Secrets Manager<br/>Database Credentials"]
    end
    
    ALB --> APIService
    Cluster --> APIService
    Cluster --> SchedulerService
    Cluster --> EventsService
    
    APIService --> RDS
    APIService --> ElastiCache
    APIService --> S3Console
    SchedulerService --> RDS
    EventsService --> RDS
    EventsService --> ElastiCache
    EventsService --> SQS
    
    ECR --> APIService
    ECR --> SchedulerService
    ECR --> EventsService
    
    S3Console --> CloudFront
    
    APIService --> SES
    
    SSM --> APIService
    Secrets --> RDS
    
    VPC --> Cluster
    SG --> APIService
```

**Sources:** [.github/workflows/cd.yml:15-135](), [.github/workflows/cd.yml:136-249]()

### Service Architecture

| Service | Purpose | Scaling | Health Checks |
|---------|---------|---------|---------------|
| API | HTTP application server (Laravel Octane) | Horizontal auto-scaling | ALB health endpoint |
| Scheduler | Cron job execution (go-crond) | Single replica | Container status |
| Events | Queue worker (php artisan queue:work) | Horizontal auto-scaling | Queue status command |

**Sources:** [docker-bake.hcl:16-50](), [.github/workflows/cd.yml:95-98]()

## CD Pipeline Architecture

The continuous deployment pipeline is triggered when code is pushed to branches matching the pattern `deploy/*` [.github/workflows/cd.yml:3-5](). The branch name determines the target environment (e.g., `deploy/staging` deploys to staging, `deploy/production` deploys to production) [.github/workflows/cd.yml:22-27]().

### Pipeline Stages

```mermaid
graph TB
    subgraph "GitHub Actions Trigger"
        Push["Push to deploy/*<br/>Branch Name"]
        ExtractEnv["Extract Environment<br/>ENVIRONMENT = branch_name.replace('deploy/', '')"]
    end
    
    subgraph "Build Stage"
        Checkout["Checkout Code<br/>with submodules: recursive"]
        Buildx["Setup Docker Buildx<br/>Multi-platform support"]
        Version["Set VERSION<br/>SHORT_COMMIT = GITHUB_SHA[0:8]"]
        AWSCreds["Configure AWS Credentials<br/>role-to-assume: arn:aws:iam::{ACCOUNT}:role/{PROJECT}-{STACK}-deployer"]
        ECRLogin["Login to ECR<br/>aws-actions/amazon-ecr-login@v1"]
    end
    
    subgraph "Docker Build"
        Bake["docker/bake-action@v2<br/>REGISTRY={ECR_REGISTRY}/{PROJECT}-{STACK}<br/>VERSION={SHORT_COMMIT}"]
        PushECR["Push to ECR<br/>app-{VERSION}<br/>scheduler-{VERSION}<br/>events-{VERSION}"]
    end
    
    subgraph "Service Resolution"
        DetectScheme["Resolve ECS Targets<br/>Check for new vs legacy naming"]
        NewScheme["New Scheme<br/>cluster: {PROJECT}-{STACK}-cluster<br/>services: {PROJECT}-{STACK}-api/scheduler/events"]
        LegacyScheme["Legacy Scheme<br/>cluster: {PROJECT}-{STACK}<br/>services: app/scheduler/events"]
    end
    
    subgraph "Deployment"
        PreDeploy["Run deploy.sh<br/>ECS Task via ecs-tool<br/>Migrations + Setup"]
        DeployServices["Deploy Services<br/>ecs-tool deploy<br/>API + Scheduler + Events"]
    end
    
    Push --> ExtractEnv
    ExtractEnv --> Checkout
    Checkout --> Buildx
    Buildx --> Version
    Version --> AWSCreds
    AWSCreds --> ECRLogin
    ECRLogin --> Bake
    Bake --> PushECR
    PushECR --> DetectScheme
    DetectScheme --> NewScheme
    DetectScheme --> LegacyScheme
    NewScheme --> PreDeploy
    LegacyScheme --> PreDeploy
    PreDeploy --> DeployServices
```

**Sources:** [.github/workflows/cd.yml:1-135](), [.github/workflows/cd.yml:22-27](), [.github/workflows/cd.yml:47-51]()

### Environment Extraction

The pipeline extracts the target environment from the branch name using shell string manipulation:

```bash
ENVIRONMENT=$(echo "${{ github.ref_name }}" | sed 's|deploy/||')
```

This value is then used throughout the pipeline to load environment-specific secrets and construct AWS resource ARNs [.github/workflows/cd.yml:22-27]().

**Sources:** [.github/workflows/cd.yml:22-27]()

## Docker Image Building

Images are built using the `docker-bake-action` which references the `docker-bake.hcl` configuration [.github/workflows/cd.yml:64-75](). The build process creates three service variants from the same Dockerfile using multi-stage builds.

### Build Configuration

The `REGISTRY` environment variable is constructed as `{ECR_REGISTRY_URL}/{PROJECT}-{STACK}` [.github/workflows/cd.yml:67](). The `VERSION` is set to the short commit SHA [.github/workflows/cd.yml:49-50]().

For AWS deployments, the `GCP` variable is set to `false`, which affects tag formatting in `docker-bake.hcl`. With `GCP=false`, tags follow the pattern `{REGISTRY}:{SERVICE}-{VERSION}` [docker-bake.hcl:31-42]().

Example tags produced:
- `{REGISTRY}:app-{VERSION}` [docker-bake.hcl:34]()
- `{REGISTRY}:scheduler-{VERSION}` [docker-bake.hcl:34]()
- `{REGISTRY}:events-{VERSION}` [docker-bake.hcl:34]()

Additionally, the `app` target generates alias tags for `api` for backwards compatibility [docker-bake.hcl:38-41]().

**Sources:** [docker-bake.hcl:1-50](), [.github/workflows/cd.yml:64-74](), [.github/workflows/cd.yml:47-51]()

### Bake Action Invocation

The `GITHUB_AUTH_KEY` is passed through to enable Composer to authenticate with private GitHub packages during the build process [.github/workflows/cd.yml:69]().

**Sources:** [.github/workflows/cd.yml:64-74]()

## Service Naming and Resolution

The deployment supports two naming schemes for backwards compatibility with existing infrastructure [.github/workflows/cd.yml:81-93]():

### New Naming Scheme
- **Cluster:** `{PROJECT}-{STACK}-cluster` [.github/workflows/cd.yml:81-85]()
- **Services:** `{PROJECT}-{STACK}-api`, `{PROJECT}-{STACK}-scheduler`, `{PROJECT}-{STACK}-events` [.github/workflows/cd.yml:86-98]()
- **Task Definition:** `{PROJECT}-{STACK}-api` [.github/workflows/cd.yml:99]()

### Legacy Naming Scheme
- **Cluster:** `{PROJECT}-{STACK}` [.github/workflows/cd.yml:90]()
- **Services:** `app`, `scheduler`, `events` [.github/workflows/cd.yml:91-98]()
- **Task Definition:** `{PROJECT}-{STACK}-app` [.github/workflows/cd.yml:99]()

The pipeline automatically detects which scheme to use by checking if the new cluster exists using `aws ecs describe-clusters` [.github/workflows/cd.yml:82-83]().

**Sources:** [.github/workflows/cd.yml:76-112]()

### Container Name Resolution

The container name is extracted from the task definition to ensure the correct image reference during deployment [.github/workflows/cd.yml:102-103]().

**Sources:** [.github/workflows/cd.yml:102-103]()

## Pre-Deployment Hook Execution

Before deploying the new service versions, the pipeline runs the `deploy.sh` script inside an ECS task [.github/workflows/cd.yml:121-128](). This ensures database migrations and any other setup tasks are completed before the new containers receive traffic.

### ECS Task Execution

The `ecs-tool run` command creates a one-off Fargate task using the task definition and executes `./deploy.sh` inside the container [.github/workflows/cd.yml:122-128]().

**Sources:** [.github/workflows/cd.yml:113-128]()

## Service Deployment

After the pre-deployment hook completes successfully, the pipeline deploys the three ECS services (`api`, `scheduler`, `events`) using `ecs-tool` [.github/workflows/cd.yml:131-134]().

### Deployment Process

```mermaid
graph TB
    subgraph "ecs-tool deploy"
        UpdateTaskDef["Update Task Definition<br/>New image:{container}-{VERSION}"]
        UpdateAPI["Update ECS Service: API<br/>Force new deployment"]
        UpdateScheduler["Update ECS Service: Scheduler<br/>Force new deployment"]
        UpdateEvents["Update ECS Service: Events<br/>Force new deployment"]
        WaitStable["Wait for Services Stable<br/>Check deployment status"]
    end
    
    subgraph "ECS Service Update"
        StopOld["Stop Old Tasks<br/>Graceful shutdown"]
        StartNew["Start New Tasks<br/>Health checks"]
        RegisterALB["Register with ALB<br/>API service only"]
    end
    
    UpdateTaskDef --> UpdateAPI
    UpdateTaskDef --> UpdateScheduler
    UpdateTaskDef --> UpdateEvents
    
    UpdateAPI --> StopOld
    UpdateScheduler --> StopOld
    UpdateEvents --> StopOld
    
    StopOld --> StartNew
    StartNew --> RegisterALB
    RegisterALB --> WaitStable
```

**Sources:** [.github/workflows/cd.yml:131-134]()

## Frontend Console Deployment

The frontend console is built separately and deployed to S3 for CloudFront distribution [.github/workflows/cd.yml:136-249](). This process runs after the backend services are successfully deployed.

### Console Build Process

```mermaid
graph TB
    subgraph "Environment Configuration"
        SSMFetch["Fetch SSM Parameters<br/>/actions/{PROJECT}/{STACK}/configuration<br/>ssm-parent tool"]
        LoadEnv["Load into Environment<br/>API_HOST, CloudFront URLs"]
    end
    
    subgraph "Build Dependencies"
        SetupNode["Setup Node.js 18<br/>actions/setup-node@v3"]
        SetupPNPM["Install pnpm 9.5.0<br/>pnpm/action-setup@v4"]
        RestoreCache["Restore pnpm Cache<br/>actions/cache@v3"]
        CreateNPMRC["Create .npmrc<br/>GitHub + Fleetbase tokens"]
    end
    
    subgraph "Build Configuration"
        PNPMInstall["pnpm install<br/>console/"]
        PNPMBuild["pnpm build --environment production<br/>Ember production build"]
    end
    
    subgraph "Deployment"
        DetectBucket["Detect S3 Bucket Name<br/>New: {PROJECT}-{STACK}-console<br/>Legacy: {PROJECT}-{STACK}"]
        S3Deploy["s3deploy tool<br/>Upload console/dist to S3"]
        CloudFrontInvalidate["CloudFront Invalidation<br/>Automatic via S3 events"]
    end
    
    SSMFetch --> LoadEnv
    LoadEnv --> SetupNode
    SetupNode --> SetupPNPM
    SetupPNPM --> RestoreCache
    RestoreCache --> CreateNPMRC
    CreateNPMRC --> PNPMInstall
    PNPMInstall --> PNPMBuild
    PNPMBuild --> DetectBucket
    DetectBucket --> S3Deploy
    S3Deploy --> CloudFrontInvalidate
```

**Sources:** [.github/workflows/cd.yml:136-249]()

### SSM Parameter Retrieval

Configuration values are fetched from AWS Systems Manager Parameter Store using `ssm-parent` [.github/workflows/cd.yml:168-170](). The configuration paths are defined as `/$PROJECT/common/` and `/$PROJECT/$ENVIRONMENT` [api/.ssm-parent.yaml:4]().

**Sources:** [.github/workflows/cd.yml:164-172](), [api/.ssm-parent.yaml:1-5]()

### S3 Deployment

The built console assets are uploaded using `s3deploy` [.github/workflows/cd.yml:247-248](). The pipeline detects the bucket name by checking for the new naming scheme `{PROJECT}-{STACK}-console` [.github/workflows/cd.yml:236-243]().

**Sources:** [.github/workflows/cd.yml:236-249]()

## IAM Permissions

The deployment requires an IAM role with permissions for ECR, ECS, S3, and SSM operations. The role ARN is constructed as `arn:aws:iam::{AWS_ACCOUNT_NUMBER}:role/${{ env.PROJECT }}-${{ env.STACK }}-deployer` [.github/workflows/cd.yml:56]().

**Sources:** [.github/workflows/cd.yml:53-58](), [.github/workflows/cd.yml:157-162]()

## Environment Configuration

The system uses GitHub Actions environments to manage environment-specific configuration [.github/workflows/cd.yml:33](). When the pipeline extracts the environment name from the branch, it loads secrets from the corresponding GitHub environment.

**Sources:** [.github/workflows/cd.yml:11-13](), [.github/workflows/cd.yml:33](), [.github/workflows/cd.yml:140]()

---

# Page: Kubernetes with Helm

# Kubernetes with Helm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/eks-cd.yml](.github/workflows/eks-cd.yml)
- [.github/workflows/gcp-cd.yml](.github/workflows/gcp-cd.yml)
- [console/app.yaml](console/app.yaml)
- [infra/helm/.helmignore](infra/helm/.helmignore)
- [infra/helm/Chart.yaml](infra/helm/Chart.yaml)
- [infra/helm/mysql.txt](infra/helm/mysql.txt)
- [infra/helm/secrets.env](infra/helm/secrets.env)
- [infra/helm/templates/NOTES.txt](infra/helm/templates/NOTES.txt)
- [infra/helm/templates/_helpers.tpl](infra/helm/templates/_helpers.tpl)
- [infra/helm/templates/certificate.yaml](infra/helm/templates/certificate.yaml)
- [infra/helm/templates/deployment.yaml](infra/helm/templates/deployment.yaml)
- [infra/helm/templates/deployment_services.yaml](infra/helm/templates/deployment_services.yaml)
- [infra/helm/templates/hooks.yaml](infra/helm/templates/hooks.yaml)
- [infra/helm/templates/ingress.yaml](infra/helm/templates/ingress.yaml)
- [infra/helm/templates/redis.yaml](infra/helm/templates/redis.yaml)
- [infra/helm/templates/service.yaml](infra/helm/templates/service.yaml)
- [infra/helm/templates/socketcluster.yaml](infra/helm/templates/socketcluster.yaml)
- [infra/helm/values.yaml](infra/helm/values.yaml)

</details>



This document describes the Kubernetes deployment configuration for Fleetbase using Helm charts. It covers the Helm chart structure, Kubernetes resource definitions, service orchestration, configuration management, and GCP-specific features. For AWS-based cloud deployment, see [Cloud Deployment (AWS)](#7.4). For general Docker-based deployment, see [Container Deployment](#7.3).

## Overview

The Fleetbase Helm chart in [infra/helm/]() deploys five Kubernetes Deployments to orchestrate the complete application stack:

| Deployment | Replicas | Container(s) | Image Pattern (GCP) | Image Pattern (Default) |
|-----------|----------|--------------|---------------------|------------------------|
| `helm-fullname` | `.Values.replicaCount` (default: 2) | `app-httpd`, `app` | `REPO/app-httpd:TAG` | `REPO:app-httpd-TAG` |
| `helm-fullname-events` | 1 | `events` | `REPO/events:TAG` | `REPO:events-TAG` |
| `helm-fullname-scheduler` | 1 | `scheduler` | `REPO/scheduler:TAG` | `REPO:scheduler-TAG` |
| `redis` | 1 | `redis` | `redis:6-alpine` | `redis:6-alpine` |
| `socketcluster` | 1 | `socketcluster` | `socketcluster/socketcluster:v19.1.2` | `socketcluster/socketcluster:v19.1.2` |

The chart uses template helpers from [infra/helm/templates/_helpers.tpl:1-73]() to generate resource names and common configuration. The `.Values.gcp` flag [infra/helm/values.yaml:85]() controls image naming conventions for GCP Artifact Registry versus Docker Hub/ECR.

**Sources:** [infra/helm/values.yaml:5,85](), [infra/helm/templates/deployment.yaml:2-4](), [infra/helm/templates/deployment_services.yaml:2-4,65-67](), [infra/helm/templates/redis.yaml:2-4](), [infra/helm/templates/socketcluster.yaml:2-4]()

## Kubernetes Resource Architecture

**Diagram: Helm Chart Kubernetes Resources and Traffic Flow**

```mermaid
graph TB
    subgraph "Ingress Layer"
        IngressRes["networking.k8s.io/v1 Ingress<br/>name: include helm.fullname"]
        ManagedCertRes["networking.gke.io/v1 ManagedCertificate<br/>name: managed-cert"]
        FrontendConfigRes["networking.gke.io/v1beta1 FrontendConfig<br/>name: httpsredirect"]
    end
    
    subgraph "Services"
        AppSvc["v1 Service<br/>name: include helm.fullname<br/>selector: service=app<br/>port: .Values.service.port"]
        SocketSvc["v1 Service<br/>name: socketcluster<br/>selector: app=socketcluster<br/>port: 80 -> 8000"]
        RedisSvc["v1 Service<br/>name: redis-service<br/>selector: app=redis<br/>port: 6379"]
    end
    
    subgraph "Deployments"
        AppDep["apps/v1 Deployment<br/>name: include helm.fullname<br/>label: service=app<br/>replicas: .Values.replicaCount"]
        EventsDep["apps/v1 Deployment<br/>name: include helm.fullname-events<br/>label: service=events<br/>replicas: 1"]
        SchedulerDep["apps/v1 Deployment<br/>name: include helm.fullname-scheduler<br/>label: service=scheduler<br/>replicas: 1"]
        RedisDep["apps/v1 Deployment<br/>name: redis<br/>label: app=redis<br/>replicas: 1"]
        SocketDep["apps/v1 Deployment<br/>name: socketcluster<br/>label: app=socketcluster<br/>replicas: 1"]
    end
    
    subgraph "Pods"
        AppPod["app-httpd container<br/>+ app container"]
        EventsPod["events container<br/>command: php artisan queue:work"]
        SchedulerPod["scheduler container"]
        RedisPod["redis:6-alpine"]
        SocketPod["socketcluster/socketcluster:v19.1.2<br/>SOCKETCLUSTER_PORT=8000"]
    end
    
    subgraph "Configuration"
        Secret["v1 Secret<br/>name: infra-provided-secret"]
        CommonVars["Template: helm.commonVariables<br/>CACHE_URL CACHE_DRIVER<br/>SOCKETCLUSTER_HOST SOCKETCLUSTER_PORT"]
    end
    
    subgraph "Hooks"
        DeployJob["batch/v1 Job<br/>name: RELEASE-deploy<br/>helm.sh/hook: pre-install pre-upgrade<br/>args: ./deploy.sh"]
    end
    
    IngressRes -->|".Values.api_host -> /*"| AppSvc
    IngressRes -->|".Values.socketcluster_host -> /*"| SocketSvc
    ManagedCertRes -.annotates.-> IngressRes
    FrontendConfigRes -.annotates.-> IngressRes
    
    AppSvc --> AppDep
    SocketSvc --> SocketDep
    RedisSvc --> RedisDep
    
    AppDep --> AppPod
    EventsDep --> EventsPod
    SchedulerDep --> SchedulerPod
    RedisDep --> RedisPod
    SocketDep --> SocketPod
    
    Secret -.envFrom.-> AppPod
    Secret -.envFrom.-> EventsPod
    Secret -.envFrom.-> SchedulerPod
    Secret -.envFrom.-> DeployJob
    
    CommonVars -.env.-> AppPod
    CommonVars -.env.-> EventsPod
    CommonVars -.env.-> SchedulerPod
    CommonVars -.env.-> DeployJob
    
    DeployJob -.runs before.-> AppDep
```

**Sources:** [infra/helm/templates/ingress.yaml:10-60](), [infra/helm/templates/service.yaml:1-17](), [infra/helm/templates/deployment.yaml:1-88](), [infra/helm/templates/deployment_services.yaml:1-125](), [infra/helm/templates/redis.yaml:1-33](), [infra/helm/templates/socketcluster.yaml:1-36](), [infra/helm/templates/hooks.yaml:1-50](), [infra/helm/templates/certificate.yaml:1-19]()

## Service Deployments

### Main Application Deployment

The primary deployment [infra/helm/templates/deployment.yaml:1-88]() creates a pod with two containers: `{{ .Chart.Name }}-httpd` (Nginx/FrankenPHP server) and `{{ .Chart.Name }}` (Laravel Application).

**Diagram: Main Application Deployment Structure**

```mermaid
graph TB
    subgraph "Deployment Spec"
        DepMeta["metadata:<br/>name: include helm.fullname<br/>labels: service=app"]
        DepSpec["spec:<br/>replicas: .Values.replicaCount<br/>selector.matchLabels: service=app"]
    end
    
    subgraph "Pod Template"
        PodMeta["template.metadata:<br/>labels: service=app"]
        HTTPDContainer["containers[0]:<br/>name: Chart.Name-httpd<br/>image: conditional on .Values.gcp<br/>env: NGINX_APPLICATION_HOSTNAME=localhost<br/>ports.containerPort: .Values.service.port"]
        AppContainer["containers[1]:<br/>name: Chart.Name<br/>image: conditional on .Values.gcp<br/>envFrom: secretRef infra-provided-secret<br/>env: include helm.commonVariables"]
    end
    
    subgraph "Image Selection"
        GCPCondition{".Values.gcp"}
        GCPImages["GCP true:<br/>REPO/app-httpd:TAG<br/>REPO/app:TAG"]
        DefaultImages["GCP false:<br/>REPO:app-httpd-TAG<br/>REPO:app-TAG"]
    end
    
    subgraph "Health Checks"
        Liveness["livenessProbe:<br/>httpGet: / on port http"]
        Readiness["readinessProbe:<br/>httpGet: / on port http"]
    end
    
    DepMeta --> DepSpec
    DepSpec --> PodMeta
    PodMeta --> HTTPDContainer
    PodMeta --> AppContainer
    
    GCPCondition -->|true| GCPImages
    GCPCondition -->|false| DefaultImages
    GCPImages --> HTTPDContainer
    GCPImages --> AppContainer
    DefaultImages --> HTTPDContainer
    DefaultImages --> AppContainer
    
    HTTPDContainer --> Liveness
    HTTPDContainer --> Readiness
```

**Container Specifications:**

| Field | `app-httpd` Container | `app` Container |
|-------|---------------------|----------------|
| Image (GCP) | `{{ .Values.image.repository }}/app-httpd:{{ .Values.image.tag }}` [deployment.yaml:38]() | `{{ .Values.image.repository }}/app:{{ .Values.image.tag }}` [deployment.yaml:64]() |
| Image (Default) | `{{ .Values.image.repository }}:app-httpd-{{ .Values.image.tag }}` [deployment.yaml:40]() | `{{ .Values.image.repository }}:app-{{ .Values.image.tag }}` [deployment.yaml:66]() |
| Ports | `containerPort: {{ .Values.service.port }}` [deployment.yaml:48]() | None |
| Environment | `NGINX_APPLICATION_HOSTNAME: localhost` [deployment.yaml:44-45]() | `envFrom: infra-provided-secret` + `helm.commonVariables` [deployment.yaml:69-73]() |

**Sources:** [infra/helm/templates/deployment.yaml:1-88](), [infra/helm/templates/_helpers.tpl:53-62](), [infra/helm/templates/service.yaml:14-16]()

### Background Service Deployments

The chart deploys two background services in separate pods, both defined in [infra/helm/templates/deployment_services.yaml:1-125]():

#### Events Worker

Processes asynchronous jobs using Laravel's queue worker:
- **Command**: `["php", "artisan", "queue:work"]` [infra/helm/templates/deployment_services.yaml:35]()
- **Replicas**: 1 (fixed) [infra/helm/templates/deployment_services.yaml:10]()
- **Service Label**: `service: events` [infra/helm/templates/deployment_services.yaml:6]()

#### Scheduler

Executes cron-based task scheduling:
- **Image**: `REPOSITORY/scheduler:TAG` (GCP) or `REPOSITORY:scheduler-TAG` (default) [infra/helm/templates/deployment_services.yaml:101-103]()
- **Replicas**: 1 (fixed) [infra/helm/templates/deployment_services.yaml:73]()
- **Service Label**: `service: scheduler` [infra/helm/templates/deployment_services.yaml:69]()

**Sources:** [infra/helm/templates/deployment_services.yaml:1-125](), [infra/helm/templates/_helpers.tpl:53-62]()

### Redis and SocketCluster

Redis provides caching and queue backend services, while SocketCluster handles real-time WebSocket communication.

| Component | Configuration | Reference |
|-----------|--------------|-----------|
| **Redis** | Image: `redis:6-alpine`, Port: 6379, Service: `redis-service` | [redis.yaml:1-33]() |
| **SocketCluster** | Image: `socketcluster/socketcluster:v19.1.2`, Port: 8000, Service: `socketcluster` | [socketcluster.yaml:1-36]() |

**Sources:** [infra/helm/templates/redis.yaml:1-33](), [infra/helm/templates/socketcluster.yaml:1-36]()

## Inter-Service Communication

The `helm.commonVariables` template helper [infra/helm/templates/_helpers.tpl:53-62]() defines environment variables injected into all application containers to facilitate service discovery within the cluster.

**Diagram: Service Discovery and Environment Variable Flow**

```mermaid
graph TB
    subgraph "Template Helper"
        CommonVars["helm.commonVariables<br/>_helpers.tpl:53-62"]
        CacheURL["CACHE_URL:<br/>tcp://redis-service.NAMESPACE.svc.cluster.local/1"]
        CacheDriver["CACHE_DRIVER: redis"]
        SocketPort["SOCKETCLUSTER_PORT: 80"]
        SocketHost["SOCKETCLUSTER_HOST:<br/>socketcluster.NAMESPACE.svc.cluster.local"]
    end
    
    subgraph "Deployment Manifests"
        AppDep["deployment.yaml:73<br/>env: include helm.commonVariables"]
        EventsDep["deployment_services.yaml:48<br/>env: include helm.commonVariables"]
        SchedulerDep["deployment_services.yaml:110<br/>env: include helm.commonVariables"]
        HookJob["hooks.yaml:38<br/>env: include helm.commonVariables"]
    end
    
    subgraph "Target Services"
        RedisService["Service: redis-service<br/>port 6379"]
        SocketService["Service: socketcluster<br/>port 80"]
    end
    
    CommonVars --> CacheURL
    CommonVars --> CacheDriver
    CommonVars --> SocketPort
    CommonVars --> SocketHost
    
    CacheURL --> AppDep
    CacheURL --> EventsDep
    CacheURL --> SchedulerDep
    CacheURL --> HookJob
    
    AppDep -.connects to.-> RedisService
    EventsDep -.connects to.-> RedisService
    AppDep -.connects to.-> SocketService
```

**Sources:** [infra/helm/templates/_helpers.tpl:53-62](), [infra/helm/templates/deployment.yaml:73](), [infra/helm/templates/deployment_services.yaml:48,110](), [infra/helm/templates/hooks.yaml:38]()

## CI/CD and Multi-Cloud Support

Fleetbase provides GitHub Actions workflows for deploying to both Google Kubernetes Engine (GKE) and Amazon Elastic Kubernetes Service (EKS).

### GCP Deployment (GKE)

The GCP workflow [ .github/workflows/gcp-cd.yml:1-186]() uses Helm to upgrade the deployment and `gcloud` to deploy the frontend console to App Engine.

**Key Helm Commands (GCP):**
```bash
helm upgrade -i fleetbase infra/helm \
  -n {{ env.PROJECT }}-{{ env.STACK }} \
  --set image.repository={{ env.REGISTRY }} \
  --set image.tag={{ env.VERSION }} \
  --set 'api_host={{ env.API_HOST }}' \
  --set 'socketcluster_host={{ env.SOCKETCLUSTER_HOST }}' \
  --set 'ingress.annotations.kubernetes\.io/ingress\.global-static-ip-name={{ env.PROJECT }}-{{ env.STACK }}'
```
**Sources:** [ .github/workflows/gcp-cd.yml:95-96]()

### AWS Deployment (EKS)

The EKS workflow [ .github/workflows/eks-cd.yml:1-171]() configures Helm for AWS Load Balancer Controller (ALB).

**Key Helm Configuration (EKS):**
- `gcp=false` [ .github/workflows/eks-cd.yml:72]()
- `ingress.className=alb` [ .github/workflows/eks-cd.yml:73]()
- `service.type=NodePort` [ .github/workflows/eks-cd.yml:75]()

**Sources:** [ .github/workflows/eks-cd.yml:64-75]()

## Deployment Hooks

[infra/helm/templates/hooks.yaml:1-50]() defines a Kubernetes Job that executes before installation or upgrade to handle database migrations.

**Hook Job Specification:**

| Field | Value | Line |
|-------|-------|------|
| `metadata.annotations."helm.sh/hook"` | `pre-install,pre-upgrade` | [hooks.yaml:12]() |
| `spec.template.spec.containers[0].args` | `["./deploy.sh"]` | [hooks.yaml:36]() |
| `envFrom.secretRef` | `infra-provided-secret` | [hooks.yaml:39-41]() |

This ensures the `./deploy.sh` script runs migrations against the database before the new application pods start.

**Sources:** [infra/helm/templates/hooks.yaml:1-50](), [infra/helm/templates/_helpers.tpl:53-62]()

---

# Page: Deployment Scripts

# Deployment Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [api/deploy.sh](api/deploy.sh)
- [docker-compose.override.yml.example](docker-compose.override.yml.example)
- [docker/crontab](docker/crontab)
- [scripts/docker-install.sh](scripts/docker-install.sh)

</details>



## Purpose and Scope

This document covers the deployment scripts used to initialize, configure, and update Fleetbase instances. These scripts handle environment setup, database migrations, and application bootstrapping for both local development and production deployments.

For information about automated CI/CD workflows, see [CI/CD Pipelines](#7.1). For Docker image building, see [Build System](#7.2). For container orchestration and service management, see [Container Deployment](#7.3).

---

## Overview

Fleetbase uses two primary deployment scripts to manage the lifecycle of an installation:

| Script | Location | Purpose | Execution Context |
|--------|----------|---------|-------------------|
| `docker-install.sh` | [scripts/docker-install.sh:2-184]() | Interactive installation and initial setup | Local host (bash) |
| `deploy.sh` | [api/deploy.sh:1-39]() | Database migrations and application preparation | Inside application container |

These scripts are invoked at different stages of the deployment lifecycle:

**Deployment Lifecycle Flow**

```mermaid
graph TD
    User["User / CI System"]
    InstallScript["docker-install.sh"]
    DockerCompose["docker compose up -d"]
    AppContainer["Application Container"]
    DeployScript["deploy.sh"]
    MigrationsDB["Database Migrations"]
    CacheOpcache["Cache Optimization"]
    Ready["Application Ready"]
    
    User --> InstallScript
    InstallScript --> DockerCompose
    DockerCompose --> AppContainer
    AppContainer --> DeployScript
    DeployScript --> MigrationsDB
    DeployScript --> CacheOpcache
    MigrationsDB --> Ready
    CacheOpcache --> Ready
    
    InstallScript -.generates.-> EnvConfig["Environment Config"]
    InstallScript -.generates.-> AppKey["APP_KEY"]
    EnvConfig --> AppContainer
    AppKey --> AppContainer
```

**Sources:** [scripts/docker-install.sh:2-184](), [api/deploy.sh:1-39](), [README.md:123-124]()

---

## docker-install.sh Script

The `docker-install.sh` script provides an interactive installation experience for setting up Fleetbase. It handles environment configuration, security key generation, and orchestrates the initial deployment.

### Script Flow

**Script Execution Flow Diagram**

```mermaid
flowchart TD
    Start["bash docker-install.sh"]
    PreFlight["Pre-flight Checks<br/>(Lines 45-75)"]
    CoreConfig["Core Configuration<br/>(Lines 80-114)"]
    DBConfig["Database Configuration<br/>(Lines 126-158)"]
    MailConfig["Mail Configuration<br/>(Lines 163-181)"]
    WriteEnv["Generate Override & Config<br/>(Lines 184+)"]
    
    Start --> PreFlight
    PreFlight --> CoreConfig
    CoreConfig --> DBConfig
    DBConfig --> MailConfig
    MailConfig --> WriteEnv
```

**Sources:** [scripts/docker-install.sh:45-75](), [scripts/docker-install.sh:80-114](), [scripts/docker-install.sh:126-158](), [scripts/docker-install.sh:163-181]()

### Key Features

#### 1. Pre-flight Checks
The script verifies required tools (`docker`, `git`, `openssl`) and checks for port availability (8000, 4200, 3306, 38000) to prevent conflicts during startup [scripts/docker-install.sh:45-75]().

#### 2. Non-Interactive Mode
The script supports a `--non-interactive` flag for CI/CD environments, which skips prompts and uses safe defaults [scripts/docker-install.sh:21-25]().

#### 3. Database Configuration
Users can choose between a bundled Docker MySQL instance or an external server (e.g., AWS RDS). For bundled instances, the script automatically generates secure, random credentials [scripts/docker-install.sh:126-158]().

#### 4. Mail Configuration
The script provides an interactive wizard to configure various mail drivers, including SMTP, Mailgun, Postmark, SendGrid, Resend, and AWS SES [scripts/docker-install.sh:163-181]().

---

## deploy.sh Script

The `deploy.sh` script runs inside the application container (usually triggered by `docker-install.sh` or a CI/CD runner) and performs the core application bootstrapping tasks.

### Script Implementation

The script executes a sequence of Laravel Artisan commands to prepare the environment:

| Step | Command | Purpose |
|------|---------|---------|
| 1 | `php artisan mysql:createdb` | Ensures the target database exists [api/deploy.sh:7]() |
| 2 | `php artisan migrate --force` | Runs standard schema migrations [api/deploy.sh:10]() |
| 3 | `php artisan sandbox:migrate --force` | Runs migrations for the sandbox environment [api/deploy.sh:13]() |
| 4 | `php artisan fleetbase:seed` | Seeds the database with initial data [api/deploy.sh:16]() |
| 5 | `php artisan fleetbase:create-permissions` | Initializes the IAM system (permissions/roles) [api/deploy.sh:19]() |
| 6 | `php artisan registry:init` | Initializes the internal registry [api/deploy.sh:36]() |
| 7 | `php artisan config:cache` | Optimizes performance by caching configuration [api/deploy.sh:32]() |

**Sources:** [api/deploy.sh:7-36]()

### Data Flow and Service Interaction

**Deployment Logic Data Flow**

```mermaid
sequenceDiagram
    participant Script as deploy.sh
    participant Artisan as php artisan
    participant DB as MySQL Database
    participant Registry as Registry System
    
    Script->>Artisan: mysql:createdb (Line 7)
    Artisan->>DB: CREATE DATABASE IF NOT EXISTS
    
    Script->>Artisan: migrate --force (Line 10)
    Artisan->>DB: Apply Schema Changes
    
    Script->>Artisan: fleetbase:seed (Line 16)
    Artisan->>DB: Insert Default Data
    
    Script->>Artisan: fleetbase:create-permissions (Line 19)
    Artisan->>DB: Populate Roles/Permissions
    
    Script->>Artisan: registry:init (Line 36)
    Artisan->>Registry: Initialize Extension Registry
```

**Sources:** [api/deploy.sh:7-36]()

---

## Environment Configuration

Deployment is heavily influenced by environment variables defined in `docker-compose.override.yml`.

### Override Management
The `docker-install.sh` script generates a `docker-compose.override.yml` based on user input. This file injects critical runtime configuration into the containers:

- **Application Service**: Sets `CONSOLE_HOST`, `MAIL_MAILER`, and integration keys (Google Maps, Twilio, etc.) [docker-compose.override.yml.example:6-17]().
- **Socket Service**: Configures `SOCKETCLUSTER_OPTIONS` to manage allowed origins and security settings for WebSockets [docker-compose.override.yml.example:19-25]().

### Scheduled Tasks
The deployment includes a crontab entry that ensures the Laravel scheduler runs every minute within the container environment:

[docker/crontab:1]()
`* * * * * php /fleetbase/api/artisan schedule:run`

This is synchronized during deployment via `php artisan schedule-monitor:sync` [api/deploy.sh:25]().

---

## Best Practices

### Idempotency
The `deploy.sh` script is designed to be safe to run multiple times. Commands like `migrate --force` [api/deploy.sh:10]() and `registry:init` [api/deploy.sh:36]() handle existing states gracefully.

### Cache Management
To ensure a clean state after deployment, the script clears existing caches before re-optimizing:
- `php artisan cache:clear` [api/deploy.sh:28]()
- `php artisan route:clear` [api/deploy.sh:29]()

### Queue Handling
The script triggers `php artisan queue:restart` [api/deploy.sh:22]() to signal all queue workers to restart after the code has been updated, preventing them from running stale code.

---

**Sources:** [scripts/docker-install.sh:1-184](), [api/deploy.sh:1-40](), [docker-compose.override.yml.example:1-25](), [docker/crontab:1](), [README.md:123-124]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cd.yml](.github/workflows/cd.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [README.md](README.md)
- [RELEASE.md](RELEASE.md)
- [api/composer.json](api/composer.json)
- [api/composer.lock](api/composer.lock)
- [console/app/app.js](console/app/app.js)
- [console/app/controllers/auth/login.js](console/app/controllers/auth/login.js)
- [console/app/controllers/auth/two-fa.js](console/app/controllers/auth/two-fa.js)
- [console/app/index.html](console/app/index.html)
- [console/app/initializers/load-runtime-config.js](console/app/initializers/load-runtime-config.js)
- [console/app/instance-initializers/apply-router-fix.js](console/app/instance-initializers/apply-router-fix.js)
- [console/app/router.js](console/app/router.js)
- [console/app/routes/application.js](console/app/routes/application.js)
- [console/app/routes/auth/two-fa.js](console/app/routes/auth/two-fa.js)
- [console/app/routes/console.js](console/app/routes/console.js)
- [console/app/templates/auth/login.hbs](console/app/templates/auth/login.hbs)
- [console/app/templates/auth/two-fa.hbs](console/app/templates/auth/two-fa.hbs)
- [console/app/utils/runtime-config.js](console/app/utils/runtime-config.js)
- [console/config/ember-intl.js](console/config/ember-intl.js)
- [console/config/environment.js](console/config/environment.js)
- [console/ember-cli-build.js](console/ember-cli-build.js)
- [console/lib/fleetbase-extensions-generator/index.js](console/lib/fleetbase-extensions-generator/index.js)
- [console/package.json](console/package.json)
- [console/pnpm-lock.yaml](console/pnpm-lock.yaml)
- [console/public/favicon/site.webmanifest](console/public/favicon/site.webmanifest)
- [console/tests/unit/utils/runtime-config-test.js](console/tests/unit/utils/runtime-config-test.js)
- [docker-bake.hcl](docker-bake.hcl)
- [docker-compose.override.yml.example](docker-compose.override.yml.example)
- [docker-compose.yml](docker-compose.yml)
- [docker/Dockerfile](docker/Dockerfile)
- [scripts/docker-install.sh](scripts/docker-install.sh)

</details>



This glossary defines technical terms, domain-specific jargon, and architectural concepts used within the Fleetbase codebase. It serves as a reference for onboarding engineers to understand the implementation of logistics abstractions and the interplay between the modular components.

## Core Concepts & Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Console** | The Ember.js-based frontend application providing the administrative and operational interface. | `[console/package.json:2-5]()` |
| **Engine** | An Ember Engine used to isolate functional modules (e.g., FleetOps, IAM) within the Console. | `[console/package.json:106-106]()` |
| **LSOS** | Logistics and Supply Chain Operating System; the conceptual framework Fleetbase is built upon. | `[console/package.json:5-5]()` |
| **Octane** | The modern Ember.js programming model (using Glimmer components and tracked properties). | `[console/package.json:149-151]()` |
| **FrankenPHP** | The PHP application server used to run the Laravel API with high performance via Go. | `[docker/Dockerfile:3-3]()` |
| **Orchestrator** | The logic layer responsible for capacity corrections and resource allocation in FleetOps. | `[RELEASE.md:1-4]()` |
| **Virtual Route** | A dynamic routing mechanism used to load extension views via a slug. | `[console/app/router.js:10-10]()` |

### Natural Language to Code Entity: Core System
The following diagram maps high-level system components to their specific implementation entities in the repository.

**System Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Fleetbase API"]
        B["Fleetbase Console"]
        C["Background Worker"]
        D["Job Scheduler"]
    end

    subgraph "Code Entity Space"
        A --> E["laravel/octane (FrankenPHP)"]
        B --> F["@fleetbase/console (Ember.js)"]
        C --> G["php artisan queue:work"]
        D --> H["go-crond (root:./crontab)"]
    end

    E -- "Defined in" --> I["docker/Dockerfile:164-166"]
    F -- "Defined in" --> J["console/package.json:2-5"]
    G -- "Defined in" --> K["docker/Dockerfile:151-151"]
    H -- "Defined in" --> L["docker/Dockerfile:141-141"]
```
Sources: `[docker/Dockerfile:141-166]()`, `[console/package.json:2-5]()`

---

## Technical Jargon & Abbreviations

### 1. IAM (Identity and Access Management)
The system used for managing users, organizations, and permissions. In the codebase, this is often referred to as the `iam-engine` on the frontend and `core-api` on the backend.
*   **Implementation**: Frontend logic is encapsulated in `@fleetbase/iam-engine`.
*   **Sources**: `[console/package.json:41-41]()`, `[api/composer.json:23-23]()`

### 2. FleetOps
The primary module for logistics operations, including vehicle tracking, order management, and routing.
*   **Key Attributes**: `payload_capacity_volume`, `payload_capacity_pallets`, and `payload_capacity_parcels` are standard naming conventions for vehicle capacity.
*   **Sources**: `[RELEASE.md:13-15]()`, `[console/package.json:40-40]()`

### 3. SocketCluster
The WebSocket framework used for real-time updates across the platform, such as live driver tracking.
*   **Implementation**: Configured via the `BROADCAST_DRIVER` environment variable.
*   **Sources**: `[docker/Dockerfile:73-73]()`, `[docker-compose.yml:28-30]()`

---

## Data Flow & Architecture Concepts

### Request Lifecycle (API)
Fleetbase uses Laravel Octane with FrankenPHP. Unlike traditional PHP-FPM, the application remains in memory between requests.

**Octane Request Flow**
```mermaid
sequenceDiagram
    participant C as Client (Console)
    participant H as HTTPD (Nginx/Caddy)
    participant F as FrankenPHP (Octane)
    participant L as Laravel Kernel
    participant R as Redis (Cache/Queue)

    C->>H: Request to /api/v1/vehicles
    H->>F: Proxy to port 8000
    F->>L: Handle Request (Worker)
    L->>R: Check Cache/Session
    R-->>L: Return Data
    L-->>F: Response Object
    F-->>H: HTTP Stream
    H-->>C: JSON Response
```
Sources: `[docker/Dockerfile:160-161]()`, `[docker-compose.yml:112-119]()`, `[api/composer.json:29-30]()`

### Extension Discovery
Extensions are registered dynamically. On the frontend, the `fleetbase-extensions-generator` and `fleetbase-extensions-indexer` manage the inclusion of external modules into the Ember build.
*   **Sources**: `[console/package.json:31-31]()`, `[console/package.json:62-62]()`

---

## Infrastructure Terms

*   **SSM-Parent**: A utility used in Docker entrypoints to manage environment variables from AWS System Manager (SSM) Parameter Store.
    *   **Sources**: `[docker/Dockerfile:61-61]()`, `[docker/Dockerfile:145-145]()`
*   **Bake (Docker Bake)**: The high-level build command used in CI/CD to build multiple targets (api, console, scheduler) simultaneously.
    *   **Sources**: `[docker-bake.hcl:8-14]()`, `[.github/workflows/ci.yml:33-37]()`
*   **GEOS**: A C++ library for processing geometry, required by the PHP API for spatial operations (Service Zones, Geofencing).
    *   **Sources**: `[docker/Dockerfile:28-37]()`

### Natural Language to Code Entity: Infrastructure
Mapping deployment concepts to the `docker-compose` and `Dockerfile` definitions.

**Infrastructure Entity Mapping**
```mermaid
graph LR
    subgraph "Infrastructure Concept"
        DB["Relational Database"]
        CH["Key-Value Cache"]
        WS["WebSocket Server"]
        APP["PHP Application"]
    end

    subgraph "Docker Service Name"
        DB --> DB_S["database"]
        CH --> CH_S["cache"]
        WS --> WS_S["socket"]
        APP --> APP_S["application"]
    end

    DB_S -- "Uses Image" --> MYSQL["mysql:8.0-oracle"]
    CH_S -- "Uses Image" --> REDIS["redis:4-alpine"]
    WS_S -- "Uses Image" --> SC["socketcluster/socketcluster"]
    APP_S -- "Uses Image" --> FAPI["fleetbase/fleetbase-api"]

    style DB_S stroke-dasharray: 5 5
    style CH_S stroke-dasharray: 5 5
```
Sources: `[docker-compose.yml:3-12]()`, `[docker-compose.yml:28-29]()`, `[docker-compose.yml:87-88]()`

---

## Deployment & CI/CD Terms

| Term | Context | Reference |
| :--- | :--- | :--- |
| **GHA** | GitHub Actions; used for both CI (testing) and CD (deployment). | `[.github/workflows/ci.yml:1-3]()` |
| **Fargate** | The AWS serverless compute engine where the API and workers are deployed. | `[.github/workflows/cd.yml:122-122]()` |
| **ECR** | Amazon Elastic Container Registry; where Docker images are stored after `docker-bake`. | `[.github/workflows/cd.yml:60-63]()` |
| **ECS-Tool** | A custom CLI utility used to deploy task definitions and run migrations on AWS ECS. | `[.github/workflows/cd.yml:113-115]()` |

Sources: `[.github/workflows/cd.yml:1-135]()`, `[docker-bake.hcl:1-84]()`