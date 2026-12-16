<!-- source: DeepWiki mcp.deepwiki.com · repo fleetbase/fleetbase · page 1 Introduction to Fleetbase · fetched 2026-11-17 -->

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

