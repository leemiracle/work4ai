<!-- source: DeepWiki mcp.deepwiki.com · repo vendurehq/vendure · page 1 Overview · fetched 2026-11-17 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_and_test.yml](.github/workflows/build_and_test.yml)
- [.github/workflows/publish_and_install.yml](.github/workflows/publish_and_install.yml)
- [.github/workflows/scripts/dashboard-tests.js](.github/workflows/scripts/dashboard-tests.js)
- [.github/workflows/scripts/setup-test-plugin.js](.github/workflows/scripts/setup-test-plugin.js)
- [.github/workflows/scripts/smoke-tests.js](.github/workflows/scripts/smoke-tests.js)
- [.github/workflows/scripts/test-plugin/dashboard/index.tsx](.github/workflows/scripts/test-plugin/dashboard/index.tsx)
- [.github/workflows/scripts/test-plugin/test.plugin.ts](.github/workflows/scripts/test-plugin/test.plugin.ts)
- [.github/workflows/verdaccio/config.yaml](.github/workflows/verdaccio/config.yaml)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/settings.json](.vscode/settings.json)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [e2e-common/test-config.ts](e2e-common/test-config.ts)
- [lerna.json](lerna.json)
- [packages/admin-ui-plugin/package.json](packages/admin-ui-plugin/package.json)
- [packages/admin-ui/README.md](packages/admin-ui/README.md)
- [packages/admin-ui/package.json](packages/admin-ui/package.json)
- [packages/admin-ui/scripts/extract-translations.js](packages/admin-ui/scripts/extract-translations.js)
- [packages/asset-server-plugin/package.json](packages/asset-server-plugin/package.json)
- [packages/common/package.json](packages/common/package.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/create/package.json](packages/create/package.json)
- [packages/create/templates/vite.config.hbs](packages/create/templates/vite.config.hbs)
- [packages/dashboard/scripts/check-i18n-sync.sh](packages/dashboard/scripts/check-i18n-sync.sh)
- [packages/dev-server/package.json](packages/dev-server/package.json)
- [packages/email-plugin/package.json](packages/email-plugin/package.json)
- [packages/testing/package.json](packages/testing/package.json)
- [packages/ui-devkit/package.json](packages/ui-devkit/package.json)
- [scripts/publish-to-verdaccio.sh](scripts/publish-to-verdaccio.sh)

</details>



This document introduces Vendure as a headless e-commerce framework, explaining its architecture philosophy, core capabilities, and primary components. For detailed information about the monorepo package structure, see [Monorepo Structure](#1.1). For fundamental concepts like Channels, RequestContext, and multi-tenancy, see [Key Concepts](#1.2).

## Purpose and Scope

Vendure is a modern, headless e-commerce framework built with TypeScript on NestJS, TypeORM, and GraphQL. It provides a flexible, extensible backend for building custom e-commerce solutions with support for multi-channel sales, multiple currencies, and complex catalog management.

**Sources:** [packages/core/package.json:1-15]()

## Architecture Philosophy

Vendure follows several core architectural principles:

1.  **Headless Architecture**: The backend exposes GraphQL APIs (Admin and Shop) with no assumptions about the frontend implementation. [packages/core/package.json:13-13]()
2.  **Plugin-Based Extensibility**: Core functionality can be extended through the `@VendurePlugin` decorator without modifying core code. [packages/core/src/plugin/vendure-plugin.ts:1-100]()
3.  **Multi-Channel Support**: A single Vendure instance can serve multiple sales channels with channel-specific pricing, products, and settings. [CHANGELOG.md:18-18]()
4.  **Type Safety**: End-to-end TypeScript with generated types from GraphQL schemas. [packages/core/package.json:14-14]()
5.  **Database Agnostic**: Uses TypeORM to support PostgreSQL, MySQL, MariaDB, and SQLite. [packages/core/package.json:82-82](), [packages/core/package.json:103-107]()

## System Architecture

The following diagram illustrates the relationship between the high-level system components and their corresponding code entities.

### Core System Map
```mermaid
graph TB
    subgraph "Application Entry Points"
        Bootstrap["bootstrap()<br/>packages/core/src/bootstrap.ts"]
        BootstrapWorker["bootstrapWorker()<br/>packages/core/src/bootstrap-worker.ts"]
    end
    
    subgraph "Configuration"
        VendureConfig["VendureConfig<br/>packages/core/src/config/vendure-config.ts"]
        ConfigService["ConfigService<br/>packages/core/src/config/config.service.ts"]
    end
    
    subgraph "Core Framework (NestJS)"
        AppModule["AppModule<br/>packages/core/src/app.module.ts"]
        ApiModule["ApiModule<br/>packages/core/src/api/api.module.ts"]
        ServiceModule["ServiceModule<br/>packages/core/src/service/service.module.ts"]
        PluginModule["PluginModule<br/>packages/core/src/plugin/plugin.module.ts"]
    end
    
    subgraph "GraphQL APIs"
        AdminAPI["Admin API<br/>packages/core/src/api/schema/admin-api/"]
        ShopAPI["Shop API<br/>packages/core/src/api/schema/shop-api/"]
    end
    
    subgraph "Core Services"
        OrderService["OrderService<br/>packages/core/src/service/services/order.service.ts"]
        ProductService["ProductService<br/>packages/core/src/service/services/product.service.ts"]
    end
    
    subgraph "Data Layer"
        TypeORM["TypeORM<br/>@nestjs/typeorm"]
        Database[("PostgreSQL / MySQL<br/>MariaDB / SQLite")]
    end
    
    Bootstrap --> VendureConfig
    BootstrapWorker --> VendureConfig
    VendureConfig --> ConfigService
    Bootstrap --> AppModule
    AppModule --> ApiModule
    AppModule --> ServiceModule
    AppModule --> PluginModule
    ApiModule --> AdminAPI
    ApiModule --> ShopAPI
    ServiceModule --> OrderService
    ServiceModule --> ProductService
    ServiceModule --> TypeORM
    TypeORM --> Database
```
**Sources:** [packages/core/package.json:42-82](), [packages/core/package.json:103-107]()

## Core Components

### Backend Framework (@vendure/core)

The `@vendure/core` package provides the main backend framework built on NestJS. It includes:

-   **Bootstrap Functions**: `bootstrap()` and `bootstrapWorker()` initialize the main server and background worker processes.
-   **Configuration System**: `VendureConfig` defines all system configuration, including `OrderTaxCalculationStrategy` and `EntityAccessControlStrategy`. [CHANGELOG.md:10-11]()
-   **Service Layer**: Business logic services like `OrderService` and `ProductService`. [CHANGELOG.md:54-54]()
-   **API Layer**: GraphQL schema generation and resolvers using Apollo Server. [packages/core/package.json:43-48]()

**Sources:** [packages/core/package.json:1-118]()

### GraphQL APIs

Vendure exposes two GraphQL APIs:

| API | Purpose | Access Control |
| :--- | :--- | :--- |
| **Admin API** | Administrative operations | Permission-based via `@Allow` decorators |
| **Shop API** | Customer-facing operations | Automatic filtering (e.g., published products) |

**Sources:** [packages/core/package.json:42-66]()

### Admin Interfaces

Vendure currently supports two admin interfaces, both of which can be served via the `@vendure/admin-ui-plugin`.

### Admin UI Ecosystem
```mermaid
graph LR
    subgraph "Legacy Admin UI"
        AngularApp["@vendure/admin-ui<br/>Angular 19<br/>Clarity Design System"]
    end
    
    subgraph "Modern Dashboard"
        ReactApp["@vendure/dashboard<br/>React 19<br/>Radix UI + Tailwind"]
    end
    
    subgraph "Plugin Layer"
        AdminUIPlugin["@vendure/admin-ui-plugin<br/>Express middleware"]
    end
    
    subgraph "Extension Tooling"
        UIDevkit["@vendure/ui-devkit<br/>Extension compiler"]
    end
    
    AngularApp --> AdminUIPlugin
    ReactApp --> AdminUIPlugin
    UIDevkit --> AngularApp
    UIDevkit --> ReactApp
    AdminUIPlugin --> CoreAPI["Core Admin GraphQL API"]
```

1.  **Legacy Admin UI** (`@vendure/admin-ui`): Angular 19-based interface using Clarity Design System. [packages/admin-ui/package.json:36-51]()
2.  **Modern Dashboard**: React 19-based interface using Radix UI, Tailwind CSS, and `gql.tada` for type-safe GraphQL. [CHANGELOG.md:7-7](), [CHANGELOG.md:21-29]()

**Sources:** [packages/admin-ui/package.json:1-121](), [packages/admin-ui-plugin/package.json:1-40]()

### Plugin Architecture

Plugins use the `@VendurePlugin` decorator to register metadata that extends the core system.

-   **@vendure/asset-server-plugin**: Image processing with Sharp and S3-compatible storage. [packages/asset-server-plugin/package.json:28-43]()
-   **@vendure/email-plugin**: Email templating with Handlebars and MJML. [packages/email-plugin/package.json:32-34]()
-   **@vendure/job-queue-plugin**: Background job processing with BullMQ. [CHANGELOG.md:47-47]()

**Sources:** [packages/asset-server-plugin/package.json:1-45](), [packages/email-plugin/package.json:1-46]()

## Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Language** | TypeScript 5.8.2 |
| **Backend** | NestJS 11.x, TypeORM 0.3.x |
| **API** | GraphQL 16.x, Apollo Server 4.x |
| **Databases** | PostgreSQL, MySQL, MariaDB, SQLite |
| **Admin UI** | Angular 19 (Legacy), React 19 (Modern) |

**Sources:** [packages/core/package.json:42-83](), [packages/admin-ui/package.json:36-44]()

## Monorepo Structure

Vendure is organized as a Lerna-managed monorepo (version 3.6.0) with synchronized versioning across all packages.

For detailed information about individual packages and their relationships, see [Monorepo Structure](#1.1).

**Sources:** [lerna.json:1-11](), [packages/core/package.json:1-3]()

## Key Capabilities

### Multi-Channel E-Commerce
Supports multiple sales channels with channel-aware entities like `ProductOptionGroup` and `ProductOption`. [CHANGELOG.md:18-18]()

### Extensibility
The plugin system allows for custom entities, API extensions, and custom strategies (e.g., `OrderMergeStrategy`). [CHANGELOG.md:14-14]()

### Development & Testing Infrastructure
-   **@vendure/testing**: E2E testing utilities with multi-database support. [packages/testing/package.json:1-60]()
-   **@vendure/cli**: Code generation and migration tools (e.g., Radix to Base UI migration). [CHANGELOG.md:7-7]()
-   **dev-server**: Full development environment with instrumentation support. [packages/dev-server/package.json:1-14]()

**Sources:** [packages/testing/package.json:1-60](), [packages/dev-server/package.json:1-41]()

## Getting Started

To create a new Vendure project:

```bash
npx @vendure/create my-shop
```

This uses `@vendure/create` to scaffold a project with configured core, admin interfaces, and database setup. [packages/create/package.json:1-53]()

For detailed development setup, see [Getting Started](#7.1).

---

