# Page: Overview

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

# Page: Monorepo Structure

# Monorepo Structure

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
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [e2e-common/test-config.ts](e2e-common/test-config.ts)
- [lerna.json](lerna.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/admin-ui-plugin/package.json](packages/admin-ui-plugin/package.json)
- [packages/admin-ui/README.md](packages/admin-ui/README.md)
- [packages/admin-ui/package.json](packages/admin-ui/package.json)
- [packages/admin-ui/scripts/extract-translations.js](packages/admin-ui/scripts/extract-translations.js)
- [packages/asset-server-plugin/package.json](packages/asset-server-plugin/package.json)
- [packages/common/package.json](packages/common/package.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/create/package.json](packages/create/package.json)
- [packages/create/templates/vite.config.hbs](packages/create/templates/vite.config.hbs)
- [packages/dashboard/package.json](packages/dashboard/package.json)
- [packages/dashboard/scripts/check-i18n-sync.sh](packages/dashboard/scripts/check-i18n-sync.sh)
- [packages/dev-server/package.json](packages/dev-server/package.json)
- [packages/email-plugin/package.json](packages/email-plugin/package.json)
- [packages/graphiql-plugin/package.json](packages/graphiql-plugin/package.json)
- [packages/testing/package.json](packages/testing/package.json)
- [packages/ui-devkit/package.json](packages/ui-devkit/package.json)
- [scripts/publish-to-verdaccio.sh](scripts/publish-to-verdaccio.sh)

</details>



This document describes the Lerna-managed monorepo organization of the Vendure codebase, including all packages, their categories, interdependencies, and structural patterns. It covers the workspace configuration, versioning strategy, and how packages are built and published.

For information about the core backend architecture and module structure, see [Core Backend](#2). For details about the plugin system and how plugins extend the monorepo, see [Plugin System](#5).

## Overview

Vendure is organized as a Lerna-managed monorepo with all packages versioned synchronously. The repository uses NPM workspaces and contains 14 packages divided into four categories: core packages, UI packages, plugin packages, and development tools.

**Monorepo Configuration Diagram**

```mermaid
graph TB
    Root["Root<br/>(Lerna 3.6.0)"]
    LernaJSON["lerna.json<br/>packages: packages/*<br/>version: 3.6.0"]
    PackageRoot["packages/<br/>(14 packages)"]
    
    Root --> LernaJSON
    Root --> PackageRoot
    
    subgraph Core["Core Packages"]
        Common["@vendure/common"]
        Core["@vendure/core"]
    end
    
    subgraph UI["UI Packages"]
        AdminUI["@vendure/admin-ui"]
        Dashboard["@vendure/dashboard"]
        UIDevkit["@vendure/ui-devkit"]
    end
    
    subgraph Plugins["Plugin Packages"]
        AdminUIPlugin["@vendure/admin-ui-plugin"]
        AssetServer["@vendure/asset-server-plugin"]
        Email["@vendure/email-plugin"]
        GraphiQL["@vendure/graphiql-plugin"]
        JobQueue["@vendure/job-queue-plugin"]
        Payments["@vendure/payments-plugin"]
    end
    
    subgraph DevTools["Development Tools"]
        CLI["@vendure/cli"]
        Create["@vendure/create"]
        Testing["@vendure/testing"]
        DevServer["dev-server<br/>(private)"]
    end
    
    PackageRoot --> Core
    PackageRoot --> UI
    PackageRoot --> Plugins
    PackageRoot --> DevTools
```

**Sources:** [lerna.json:1-11](), [packages/core/package.json:1-117](), [packages/common/package.json:1-33]()

## Lerna Configuration

The monorepo uses Lerna for workspace management and synchronized versioning. All packages share the same version number (`3.6.0`) and are published together.

**Key Configuration:**

| Property | Value | Purpose |
|----------|-------|---------|
| `packages` | `["packages/*"]` | Defines package locations |
| `version` | `3.6.0` | Synchronized version across all packages |
| `npmClient` | `npm` | Package manager (NPM) |
| `command.version.push` | `false` | Prevents automatic git push on version |

**Sources:** [lerna.json:1-11]()

## Package Categories

The monorepo contains 14 packages organized into four categories based on their purpose and dependencies.

**Package Overview Table**

| Package | Category | Type | Main Export | Description |
|---------|----------|------|-------------|-------------|
| `@vendure/common` | Core | Library | `lib/index.js` | Shared types and utilities |
| `@vendure/core` | Core | Library | `dist/index.js` | Backend framework (NestJS + TypeORM) |
| `@vendure/admin-ui` | UI | Library | `package/fesm2022/*.mjs` | Angular 19 admin interface |
| `@vendure/dashboard` | UI | Application | Multiple build targets | React 19 admin interface |
| `@vendure/ui-devkit` | UI | Library | `client/index.js` | Extension authoring tools |
| `@vendure/admin-ui-plugin` | Plugin | Library | `lib/index.js` | Serves admin UI via Express |
| `@vendure/asset-server-plugin` | Plugin | Library | `lib/index.js` | Image processing with Sharp |
| `@vendure/email-plugin` | Plugin | Library | `lib/index.js` | Email templating with Handlebars/MJML |
| `@vendure/graphiql-plugin` | Plugin | Library | `lib/index.js` | GraphiQL API explorer |
| `@vendure/job-queue-plugin` | Plugin | Library | `lib/index.js` | BullMQ/Pub-Sub queue backends |
| `@vendure/payments-plugin` | Plugin | Library | `lib/index.js` | Payment provider integrations |
| `@vendure/cli` | Dev Tool | Binary | `dist/index.js` | Project scaffolding CLI |
| `@vendure/create` | Dev Tool | Binary | `index.js` | Project generator |
| `@vendure/testing` | Dev Tool | Library | `lib/index.js` | E2E test utilities |
| `dev-server` | Dev Tool | Application | `index.js` | Development environment (private) |

**Sources:** [packages/core/package.json:1-36](), [packages/common/package.json:1-28](), [packages/admin-ui/package.json:1-34](), [packages/create/package.json:1-28](), [packages/testing/package.json:1-23](), [packages/dashboard/package.json:1-20](), [packages/graphiql-plugin/package.json:1-20]()

## Package Dependency Graph

The following diagram illustrates the dependency relationships between packages using actual package names from `package.json` dependencies.

**Package Dependency Graph**

```mermaid
graph TB
    Common["@vendure/common<br/>version: 3.6.0"]
    Core["@vendure/core<br/>dependencies:<br/>@vendure/common"]
    
    AdminUI["@vendure/admin-ui<br/>dependencies:<br/>@vendure/common"]
    Dashboard["@vendure/dashboard<br/>dependencies:<br/>@vendure/core<br/>@vendure/common"]
    UIDevkit["@vendure/ui-devkit<br/>dependencies:<br/>@vendure/admin-ui<br/>@vendure/common"]
    
    AdminUIPlugin["@vendure/admin-ui-plugin<br/>devDependencies:<br/>@vendure/admin-ui<br/>@vendure/core<br/>@vendure/common"]
    AssetServer["@vendure/asset-server-plugin<br/>devDependencies:<br/>@vendure/core<br/>@vendure/common"]
    Email["@vendure/email-plugin<br/>devDependencies:<br/>@vendure/core<br/>@vendure/common"]
    GraphiQL["@vendure/graphiql-plugin<br/>devDependencies:<br/>@vendure/core<br/>@vendure/common"]
    
    CLI["@vendure/cli<br/>devDependencies:<br/>@vendure/core"]
    Create["@vendure/create<br/>dependencies:<br/>@vendure/common<br/>devDependencies:<br/>@vendure/core"]
    Testing["@vendure/testing<br/>dependencies:<br/>@vendure/common<br/>devDependencies:<br/>@vendure/core"]
    DevServer["dev-server<br/>dependencies:<br/>@vendure/core<br/>@vendure/common<br/>@vendure/admin-ui-plugin<br/>@vendure/asset-server-plugin<br/>@vendure/email-plugin"]
    
    Core --> Common
    AdminUI --> Common
    Dashboard --> Core
    Dashboard --> Common
    UIDevkit --> AdminUI
    UIDevkit --> Common
    
    AdminUIPlugin --> AdminUI
    AdminUIPlugin --> Core
    AdminUIPlugin --> Common
    AssetServer --> Core
    AssetServer --> Common
    Email --> Core
    Email --> Common
    GraphiQL --> Core
    GraphiQL --> Common
    
    CLI --> Core
    Create --> Common
    Create --> Core
    Testing --> Common
    Testing --> Core
    DevServer --> Core
    DevServer --> Common
    DevServer --> AdminUIPlugin
    DevServer --> AssetServer
    DevServer --> Email
```

**Sources:** [packages/core/package.json:52](), [packages/admin-ui/package.json:56](), [packages/admin-ui-plugin/package.json:28-30](), [packages/asset-server-plugin/package.json:33-34](), [packages/email-plugin/package.json:41-42](), [packages/graphiql-plugin/package.json:24-25](), [packages/create/package.json:41-34](), [packages/testing/package.json:40-54](), [packages/dev-server/package.json:21-29]()

## Core Package Structure

### @vendure/common

The foundation package providing shared types, interfaces, and generated GraphQL types. It has no dependencies on other Vendure packages.

**Key Characteristics:**
- **Main Export:** `lib/index.js` with subpath exports via `lib/*`
- **Build Output:** TypeScript compiled to `lib/` directory
- **Version:** Synchronized at `3.6.0`
- **Purpose:** Type definitions for client-server communication

**Build Scripts:**
```
watch: tsc -p ./tsconfig.build.json -w
build: rimraf lib && tsc -p ./tsconfig.build.json
```

**Sources:** [packages/common/package.json:1-33]()

### @vendure/core

The central backend framework built on NestJS, TypeORM, and GraphQL. All plugins and applications depend on this package.

**Key Characteristics:**
- **Main Export:** `dist/index.js` with TypeScript types at `dist/index.d.ts`
- **Build Output:** Dual compilation to `dist/` (main) and CLI tools
- **Dependencies:** 40+ production dependencies including NestJS, TypeORM, GraphQL, Apollo Server
- **Peer Dependencies:** Optional `ioredis` for Redis support

**Build Scripts:**
```
tsc:watch: tsc -p ./build/tsconfig.build.json --watch
copy:watch: ts-node build/copy-static.ts watch
build: rimraf dist && tsc (main) && tsc (CLI) && copy-static
watch: concurrently npm:tsc:watch npm:copy:watch
```

**Published Files:**
- `dist/**/*` - Compiled JavaScript and type definitions
- `cli/**/*` - CLI tool files

**Sources:** [packages/core/package.json:1-117]()

## UI Package Structure

### @vendure/admin-ui

The legacy Angular 19-based admin interface using Clarity Design System.

**Key Characteristics:**
- **Build System:** Angular CLI with `ng build`
- **Output:** `package/` directory with ESM2022 modules
- **Exports:** Multiple entry points for ESM consumption
- **Dependencies:** Angular 19.x, Clarity Design, Apollo Client, ProseMirror

**Build Scripts:**
```
build:app: ng build vendure-admin --configuration production
build: copy-package-json && set-version && build-public-api && ng build vendure-admin-lib && compile-styles
watch: ng build --watch=true
```

**i18n Support:**
- 25 languages with 797 tokens per language
- Translation extraction via `extract-translations.js` [packages/admin-ui/scripts/extract-translations.js]()
- Uses `@ngx-translate/core` with MessageFormat

**Sources:** [packages/admin-ui/package.json:1-121]()

### @vendure/dashboard

The modern React 19-based admin interface.

**Key Characteristics:**
- **Build System:** Vite
- **Output:** `dist/` directory
- **Dependencies:** React 19.x, Radix UI, Tailwind CSS, Tanstack Query/Router, `gql.tada` for type-safe GraphQL.
- **i18n Support:** Uses `react-i18next` and `i18next-http-backend`. Sync check script `check-i18n-sync.sh` [packages/dashboard/scripts/check-i18n-sync.sh]()

**Build Scripts:**
```
build: vite build
dev: vite dev
```

**Sources:** [packages/dashboard/package.json:1-20]()

### @vendure/ui-devkit

Library for authoring admin UI extensions compatible with both Angular and React interfaces.

**Key Characteristics:**
- **Dual Build:** Client library (Rollup) and compiler (TypeScript)
- **Main Export:** `client/index.js` for runtime, `compiler/` for build tools
- **Published Directories:** `client/`, `compiler/`, `scaffold/`

**Build Scripts:**
```
build:client: rimraf ./client && rollup -c rollup.config.mjs --configProduction
build:compiler: rimraf ./compiler && tsc -p tsconfig.compiler.json
build: npm run build:client && npm run build:compiler
```

**Sources:** [packages/ui-devkit/package.json:1-64]()

## Plugin Package Structure

All plugin packages follow a consistent structure pattern:

**Standard Plugin Structure:**

| Element | Pattern | Example |
|---------|---------|---------|
| Main export | `lib/index.js` | Entry point for plugin |
| Type definitions | `lib/index.d.ts` | TypeScript types |
| Build output | `lib/` directory | Compiled JavaScript |
| Build script | `rimraf lib && tsc -p ./tsconfig.build.json` | Clean and compile |
| Watch script | `tsc -p ./tsconfig.build.json --watch` | Development mode |
| Dependencies | Core as `devDependencies` | Prevents version conflicts |

**Plugin Dependency Pattern:**

Plugins declare `@vendure/core` and `@vendure/common` as `devDependencies` rather than `dependencies` to avoid version conflicts when used in user projects. The host application provides these packages.

```json
"devDependencies": {
    "@vendure/core": "3.6.0",
    "@vendure/common": "3.6.0"
}
```

**Example: Asset Server Plugin Structure**

```
@vendure/asset-server-plugin
├── lib/                    (build output)
├── src/                    (source TypeScript)
├── package.json
├── tsconfig.build.json
└── dependencies:
    ├── sharp: ~0.34.5      (image processing)
    ├── file-type: ^19.0.0  (MIME detection)
    └── fs-extra: ^11.2.0   (file operations)
```

**Sources:** [packages/asset-server-plugin/package.json:1-45](), [packages/email-plugin/package.json:1-46](), [packages/graphiql-plugin/package.json:1-20]()

## Development Tool Structure

### dev-server (Private Package)

The development server package orchestrates a complete Vendure instance with all plugins for local testing.

**Key Characteristics:**
- **Private:** `"private": true` - Not published to NPM
- **Dependencies:** Includes core, common, and all major plugins
- **Scripts:** Separate server and worker processes

**Run Scripts:**
```
dev:server: node -r ts-node/register -r dotenv/config -r tsconfig-paths/register index.ts
dev:worker: node -r ts-node/register -r dotenv/config -r tsconfig-paths/register index-worker.ts
dev: concurrently npm:dev:server npm:dev:worker
populate: node -r ts-node/register -r dotenv/config populate-dev-server.ts
```

**Registered Dependencies:**
- `@vendure/core`, `@vendure/common`, `@vendure/admin-ui-plugin`
- `@vendure/asset-server-plugin`, `@vendure/email-plugin`
- `@vendure/testing`, `@vendure/ui-devkit`

**Sources:** [packages/dev-server/package.json:1-42]()

### @vendure/create

Project generator providing a CLI for scaffolding new Vendure projects.

**Key Characteristics:**
- **Binary:** `create` command at `./index.js`
- **Build Process:** Copies assets, compiles TypeScript
- **Dependencies:** Uses `@clack/prompts` for interactive CLI

**Build Scripts:**
```
copy-assets: rimraf assets && ts-node ./build.ts
build: npm run copy-assets && rimraf lib && tsc -p ./tsconfig.build.json
```

**Published Files:**
- `index.js` - Binary entry point
- `lib/**/*` - Compiled library
- `assets/**/*` - Template files

**Sources:** [packages/create/package.json:1-52]()

### @vendure/testing

E2E testing utilities providing helpers for multi-database testing.

**Key Characteristics:**
- **Main Export:** `lib/index.js`
- **Dependencies:** Includes `sql.js` for in-memory SQLite testing
- **Dev Dependencies:** MySQL2, PostgreSQL drivers for database testing

**Key Test Utilities:**
- `@graphql-typed-document-node/core` for type-safe GraphQL
- `faker` for test data generation
- `form-data` for multipart upload testing

**Sources:** [packages/testing/package.json:1-60]()

## Build System Patterns

### Compilation Scripts

All TypeScript packages use consistent build patterns with `tsc` and `rimraf`:

**TypeScript Compilation Pattern:**

```mermaid
graph LR
    Source["src/**/*.ts"]
    TSConfig["tsconfig.build.json"]
    Clean["rimraf lib or dist"]
    Compile["tsc -p tsconfig.build.json"]
    Output["lib/ or dist/"]
    
    Source --> Compile
    TSConfig --> Compile
    Clean --> Compile
    Compile --> Output
```

**Watch Mode Pattern:**

Most packages provide a `watch` script for development:
- Core packages: `tsc -p ./tsconfig.build.json --watch`
- Core package special: `concurrently npm:tsc:watch npm:copy:watch` (parallel watch)
- Admin UI: `ng build --watch=true`

**Sources:** [packages/core/package.json:22-25](), [packages/common/package.json:11](), [packages/admin-ui/package.json:14]()

### Version Synchronization

All packages maintain synchronized versions through Lerna:

**Version Update Flow:**

```mermaid
graph TB
    LernaVersion["lerna version<br/>Updates version in lerna.json"]
    PackageUpdate["Updates all package.json files<br/>to matching version"]
    CrossRef["Updates internal package<br/>dependencies to match"]
    GitTag["Creates git tag<br/>(optional: push disabled)"]
    
    LernaVersion --> PackageUpdate
    PackageUpdate --> CrossRef
    CrossRef --> GitTag
```

**Internal Dependency Versions:**

When package A depends on package B, both must have the same version:
- `"@vendure/core": "3.6.0"`
- `"@vendure/common": "3.6.0"`

This is automatically maintained by Lerna during version bumps.

**Sources:** [lerna.json:3-8](), [packages/core/package.json:2](), [packages/common/package.json:3]()

## Publishing Configuration

### NPM Access Control

Most packages are published publicly with access control specified in `publishConfig`:

```json
"publishConfig": {
    "access": "public"
}
```

**Exception:** `dev-server` is marked `"private": true` and never published.

### Published Files

Each package declares which files to include in the NPM package:

| Package | Files Pattern | Purpose |
|---------|--------------|---------|
| `@vendure/core` | `dist/**/*`, `cli/**/*` | Compiled code and CLI tools |
| `@vendure/common` | `lib/**/*` | Compiled library |
| `@vendure/admin-ui` | Via `publishConfig.directory: "package"` | Built Angular app |
| Plugins | `lib/**/*` | Compiled plugin code |
| `@vendure/email-plugin` | `lib/**/*`, `templates/**/*`, `dev-mailbox.html` | Includes email templates |
| `@vendure/create` | `index.js`, `lib/**/*`, `assets/**/*` | Binary, library, and scaffolding templates |

**Sources:** [packages/core/package.json:38-40](), [packages/common/package.json:22-24](), [packages/admin-ui/package.json:22-24](), [packages/email-plugin/package.json:7-11](), [packages/create/package.json:8-12]()

## TypeScript Configuration

All packages use TypeScript 5.8.2 with consistent compilation settings defined in package-specific `tsconfig.build.json` files.

**Common TypeScript Patterns:**

| Pattern | Package Types | Location |
|---------|--------------|----------|
| Dual output | `@vendure/core` | Main: `dist/`, CLI: separate config |
| Standard library | Most plugins, common | Single `lib/` output |
| Angular specific | `@vendure/admin-ui` | Uses Angular CLI config |
| Dual build | `@vendure/ui-devkit` | Client (Rollup) + Compiler (tsc) |

**Compiler Version:**
```json
"devDependencies": {
    "typescript": "5.8.2"
}
```

All packages pin to the same TypeScript version for consistency.

**Sources:** [packages/core/package.json:107](), [packages/common/package.json:31](), [packages/admin-ui/package.json:119]()

## Test Configuration

### Unit Testing

Packages use Vitest for unit tests with consistent script patterns:

```json
"test": "vitest --run"
```

Packages with unit tests:
- `@vendure/core` [packages/core/package.json:27]()
- `@vendure/common` [packages/common/package.json:14]()
- `@vendure/email-plugin` [packages/email-plugin/package.json:20]()
- `@vendure/testing` [packages/testing/package.json:34]()

### E2E Testing

E2E tests use a shared configuration from `e2e-common/vitest.config.mts`:

```json
"e2e": "cross-env PACKAGE=core vitest --config ../../e2e-common/vitest.config.mts --run",
"e2e:watch": "cross-env PACKAGE=core vitest --config ../../e2e-common/vitest.config.mts"
```

Packages with E2E tests:
- `@vendure/core` [packages/core/package.json:28-29]()
- `@vendure/asset-server-plugin` [packages/asset-server-plugin/package.json:19-20]()
- `@vendure/dashboard` [packages/dashboard/package.json:17-18]()

The `PACKAGE` environment variable selects the test suite to run.

**Sources:** [packages/core/package.json:27-29](), [packages/asset-server-plugin/package.json:19-20](), [packages/dashboard/package.json:17-18]()

## Workspace Package Resolution

The monorepo uses NPM workspaces for package resolution. When one package depends on another, NPM symlinks from `node_modules/@vendure/<package>` to the local `packages/<package>` directory.

**Package Resolution Flow:**

```mermaid
graph TB
    DevServer["dev-server/package.json<br/>dependencies:<br/>@vendure/core: 3.6.0"]
    NodeModules["node_modules/@vendure/core<br/>(symlink)"]
    LocalCore["packages/core/<br/>(source)"]
    
    DevServer --> NodeModules
    NodeModules -.symlink.-> LocalCore
```

This allows:
- Immediate propagation of changes during development
- No need to rebuild dependencies during watch mode
- True monorepo development experience

**Sources:** [packages/dev-server/package.json:21-29]()

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [packages/admin-ui/src/lib/core/src/common/generated-types.ts](packages/admin-ui/src/lib/core/src/common/generated-types.ts)
- [packages/common/src/generated-shop-types.ts](packages/common/src/generated-shop-types.ts)
- [packages/common/src/generated-types.ts](packages/common/src/generated-types.ts)
- [packages/core/e2e/graphql/generated-e2e-admin-types.ts](packages/core/e2e/graphql/generated-e2e-admin-types.ts)
- [packages/core/src/api/common/get-api-type.ts](packages/core/src/api/common/get-api-type.ts)
- [packages/core/src/api/common/request-context.spec.ts](packages/core/src/api/common/request-context.spec.ts)
- [packages/core/src/api/common/request-context.ts](packages/core/src/api/common/request-context.ts)
- [packages/core/src/api/config/generate-permissions.ts](packages/core/src/api/config/generate-permissions.ts)
- [packages/core/src/api/decorators/allow.decorator.ts](packages/core/src/api/decorators/allow.decorator.ts)
- [packages/core/src/api/decorators/api.decorator.ts](packages/core/src/api/decorators/api.decorator.ts)
- [packages/core/src/api/decorators/request-context.decorator.ts](packages/core/src/api/decorators/request-context.decorator.ts)
- [packages/core/src/api/resolvers/shop/shop-customer.resolver.ts](packages/core/src/api/resolvers/shop/shop-customer.resolver.ts)
- [packages/core/src/service/helpers/utils/translate-entity.spec.ts](packages/core/src/service/helpers/utils/translate-entity.spec.ts)
- [packages/core/src/service/helpers/utils/translate-entity.ts](packages/core/src/service/helpers/utils/translate-entity.ts)
- [schema-admin.json](schema-admin.json)
- [schema-shop.json](schema-shop.json)

</details>



This document explains the fundamental concepts and architectural patterns that underpin Vendure. Understanding these concepts is essential for working with Vendure effectively, whether you are configuring a server, developing plugins, or customizing behavior.

---

## RequestContext

The `RequestContext` is the most fundamental concept in Vendure. It is an object that encapsulates all the context needed to process a request, including the active channel, language, and session information.

Every service method in Vendure accepts a `RequestContext` as its first parameter, making all operations context-aware. This allows Vendure to handle multi-channel, multi-language scenarios correctly.

### Data Flow and Context Extraction

The `RequestContext` is typically created during the authentication/guard phase and attached to the Express `Request` object.

```mermaid
graph TB
    ["Incoming HTTP Request"] -- "GraphQL or REST" --> [internal_setRequestContext]
    [internal_setRequestContext] -- "Stores ctx on req object" --> [RequestContextStore]
    
    subgraph "RequestContext Entity [packages/core/src/api/common/request-context.ts:179-185]"
        direction TB
        _languageCode["_languageCode: LanguageCode"]
        _channel["_channel: Channel"]
        _session["_session: CachedSession"]
        _apiType["_apiType: ApiType"]
    end

    [RequestContextStore] --> [CtxDecorator]
    [CtxDecorator] -- "Extracts ctx via internal_getRequestContext" --> [ResolverHandler]
    [ResolverHandler] -- "Passes ctx to" --> [ServiceLayer]
```

**Sources:** [packages/core/src/api/common/request-context.ts:179-185](), [packages/core/src/api/common/request-context.ts:75-109](), [packages/core/src/api/decorators/request-context.decorator.ts:23-27]()

### Transaction Management
The `RequestContext` also acts as a carrier for database transactions. When a transaction is started, a new `RequestContext` is created with a `TRANSACTION_MANAGER_KEY` symbol pointing to the TypeORM `EntityManager`. This ensures that all service calls using that context participate in the same atomic operation.

**Sources:** [packages/core/src/api/common/request-context.ts:33-48](), [packages/core/src/api/common/request-context.ts:134-141]()

---

## Channels and Multi-Tenancy

Channels enable multi-tenant architectures where a single Vendure instance can serve multiple storefronts, brands, or sales channels. Each `Channel` entity [packages/common/src/generated-shop-types.ts:179-200]() defines defaults for currency, language, and tax zones.

### Channel-Aware Entities
Entities in Vendure are often "ChannelAware". This means they are linked to one or more channels. When a request comes in, the `RequestContext` identifies the active channel (usually via a `vendure-token` header), and the service layer filters data accordingly.

| Concept | Implementation |
|---------|----------------|
| **Channel Assignment** | Entities like `Product` and `Collection` have a many-to-many relationship with `Channel`. |
| **Pricing** | `ProductVariantPrice` is scoped to a `Channel`, allowing different prices per storefront. |
| **Inventory** | Stock levels can be managed per `StockLocation`, which are in turn assigned to `Channels`. |

**Sources:** [packages/common/src/generated-shop-types.ts:179-200](), [CHANGELOG.md:18-18]()

---

## Plugin Architecture

Plugins are the primary extension mechanism. A Vendure plugin is a NestJS module decorated with `@VendurePlugin`.

### Plugin Extension Points
Plugins can extend the system in several ways:
1. **Configuration**: Modify the `VendureConfig` before the server starts.
2. **Database**: Add custom TypeORM entities.
3. **API**: Extend the Admin or Shop GraphQL schemas with custom types, queries, and mutations.
4. **Logic**: Register new services and event subscribers.

```mermaid
graph LR
    subgraph "Plugin Metadata [packages/core/src/plugin/vendure-plugin.ts:164-192]"
        ConfigFn["configuration: PluginConfigurationFn"]
        Entities["entities: Type[]"]
        AdminExt["adminApiExtensions: APIExtensionDefinition"]
        ShopExt["shopApiExtensions: APIExtensionDefinition"]
    end

    ConfigFn --> [VendureConfig]
    Entities --> [TypeORM]
    AdminExt --> [AdminGraphQLSchema]
    ShopExt --> [ShopGraphQLSchema]
```

**Sources:** [packages/core/src/api/decorators/allow.decorator.ts:51-51](), [packages/core/src/api/common/request-context.ts:149-154]()

---

## Translation System

Vendure is localized from the ground up. Entities that contain text (like `Product` or `Collection`) do not store strings directly. Instead, they link to a `Translation` entity.

### `translateEntity` Helper
The `translateEntity` function is used throughout the service layer to "unwrap" the correct translation based on the `LanguageCode` provided in the `RequestContext`.

```typescript
// Internal logic of entity translation
// packages/core/src/service/helpers/utils/translate-entity.ts:39-147
export function translateEntity<T>(translatable: T, languageCode: LanguageCode): Translated<T> {
    // 1. Find translation matching languageCode
    // 2. Fallback to DEFAULT_LANGUAGE_CODE if not found
    // 3. Merge translated fields into the base entity
}
```

**Sources:** [packages/core/src/service/helpers/utils/translate-entity.ts:39-73](), [packages/core/src/service/helpers/utils/translate-entity.ts:154-165]()

---

## Permissions and Security

Security is enforced using the `@Allow()` decorator on resolvers and controllers.

### Permission Logic
- **OR Logic**: If multiple permissions are passed to `@Allow(P1, P2)`, the user needs **any one** of them to proceed.
- **Owner Permission**: The `Permission.Owner` is a special case used for customers accessing their own data (e.g., their own orders).

```mermaid
graph TD
    [Request] --> [AuthGuard]
    [AuthGuard] -- "Read Metadata" --> [AllowDecorator]
    [AllowDecorator] -- "Check user permissions in ctx" --> [PermissionCheck]
    [PermissionCheck] -- "Match?" --> [Success/Forbidden]
```

**Sources:** [packages/core/src/api/decorators/allow.decorator.ts:4-51](), [packages/core/src/api/common/request-context.spec.ts:133-161]()

---

## Custom Fields

Custom fields allow for schema extension without modifying core code. They are defined in the configuration and automatically handled by the system.

### Supported Types
Vendure supports various custom field types including `string`, `int`, `float`, `boolean`, `datetime`, `relation` (to other entities), and `json`.

**Sources:** [packages/common/src/generated-shop-types.ts:142-156](), [packages/common/src/generated-shop-types.ts:169-177]()

---

# Page: Core Backend

# Core Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/e2e/fixtures/test-plugins/slow-mutation-plugin.ts](packages/core/e2e/fixtures/test-plugins/slow-mutation-plugin.ts)
- [packages/core/e2e/fixtures/test-plugins/with-config.ts](packages/core/e2e/fixtures/test-plugins/with-config.ts)
- [packages/core/e2e/fixtures/test-plugins/with-global-providers.ts](packages/core/e2e/fixtures/test-plugins/with-global-providers.ts)
- [packages/core/e2e/parallel-transactions.e2e-spec.ts](packages/core/e2e/parallel-transactions.e2e-spec.ts)
- [packages/core/e2e/plugin.e2e-spec.ts](packages/core/e2e/plugin.e2e-spec.ts)
- [packages/core/src/api/api-internal-modules.ts](packages/core/src/api/api-internal-modules.ts)
- [packages/core/src/api/api.module.ts](packages/core/src/api/api.module.ts)
- [packages/core/src/api/common/parse-context.ts](packages/core/src/api/common/parse-context.ts)
- [packages/core/src/api/config/configure-graphql-module.ts](packages/core/src/api/config/configure-graphql-module.ts)
- [packages/core/src/api/config/get-final-vendure-schema.ts](packages/core/src/api/config/get-final-vendure-schema.ts)
- [packages/core/src/api/config/graphql-custom-fields.ts](packages/core/src/api/config/graphql-custom-fields.ts)
- [packages/core/src/api/constants.ts](packages/core/src/api/constants.ts)
- [packages/core/src/api/index.ts](packages/core/src/api/index.ts)
- [packages/core/src/api/middleware/exception-logger.filter.ts](packages/core/src/api/middleware/exception-logger.filter.ts)
- [packages/core/src/app.module.ts](packages/core/src/app.module.ts)
- [packages/core/src/bootstrap.ts](packages/core/src/bootstrap.ts)
- [packages/core/src/common/types/injectable-strategy.ts](packages/core/src/common/types/injectable-strategy.ts)
- [packages/core/src/config/config.module.ts](packages/core/src/config/config.module.ts)
- [packages/core/src/config/config.service.mock.ts](packages/core/src/config/config.service.mock.ts)
- [packages/core/src/config/config.service.ts](packages/core/src/config/config.service.ts)
- [packages/core/src/config/default-config.ts](packages/core/src/config/default-config.ts)
- [packages/core/src/config/index.ts](packages/core/src/config/index.ts)
- [packages/core/src/config/logger/default-logger.spec.ts](packages/core/src/config/logger/default-logger.spec.ts)
- [packages/core/src/config/logger/default-logger.ts](packages/core/src/config/logger/default-logger.ts)
- [packages/core/src/config/logger/vendure-logger.ts](packages/core/src/config/logger/vendure-logger.ts)
- [packages/core/src/config/tax/default-order-tax-calculation-strategy.ts](packages/core/src/config/tax/default-order-tax-calculation-strategy.ts)
- [packages/core/src/config/tax/order-level-tax-calculation-strategy.ts](packages/core/src/config/tax/order-level-tax-calculation-strategy.ts)
- [packages/core/src/config/tax/order-tax-calculation-strategy.spec.ts](packages/core/src/config/tax/order-tax-calculation-strategy.spec.ts)
- [packages/core/src/config/tax/order-tax-calculation-strategy.ts](packages/core/src/config/tax/order-tax-calculation-strategy.ts)
- [packages/core/src/config/vendure-config.ts](packages/core/src/config/vendure-config.ts)
- [packages/core/src/data-import/data-import.module.ts](packages/core/src/data-import/data-import.module.ts)
- [packages/core/src/entity/custom-entity-fields.ts](packages/core/src/entity/custom-entity-fields.ts)
- [packages/core/src/entity/fulfillment/fulfillment.entity.ts](packages/core/src/entity/fulfillment/fulfillment.entity.ts)
- [packages/core/src/i18n/i18n-error.ts](packages/core/src/i18n/i18n-error.ts)
- [packages/core/src/migrate.ts](packages/core/src/migrate.ts)
- [packages/core/src/plugin/dynamic-plugin-api.module.ts](packages/core/src/plugin/dynamic-plugin-api.module.ts)
- [packages/core/src/plugin/plugin-metadata.ts](packages/core/src/plugin/plugin-metadata.ts)
- [packages/core/src/plugin/plugin.module.ts](packages/core/src/plugin/plugin.module.ts)
- [packages/core/src/plugin/vendure-plugin.ts](packages/core/src/plugin/vendure-plugin.ts)
- [packages/core/src/service/index.ts](packages/core/src/service/index.ts)
- [packages/core/src/service/service.module.ts](packages/core/src/service/service.module.ts)
- [packages/dev-server/test-plugins/dynamic-entities-plugin.ts](packages/dev-server/test-plugins/dynamic-entities-plugin.ts)

</details>



The Core Backend is the central server framework of Vendure, built on NestJS, TypeORM, and GraphQL. It provides the runtime application server, data persistence, GraphQL API endpoints, and the plugin extension system. This document covers the overall architecture, entry points, module organization, and how the configuration system integrates these components.

For information about the configuration lifecycle and VendureConfig details, see [Configuration System](#2.1). For the bootstrap sequence and initialization, see [Bootstrap Process](#2.2). For details on NestJS module structure, see [Module Architecture](#2.3).

## Overview

The `@vendure/core` package implements a headless e-commerce backend framework that:

- Exposes dual GraphQL APIs (Admin API and Shop API) on a single Express server.
- Uses TypeORM for database persistence across PostgreSQL, MySQL, MariaDB, and SQLite. [packages/core/src/config/vendure-config.ts:7]()
- Provides a plugin system via the `@VendurePlugin` decorator for extensibility. [packages/core/src/plugin/vendure-plugin.ts:164]()
- Runs as either a server process or a worker process for background job processing. [packages/core/src/bootstrap.ts:34-32]()
- Uses dependency injection throughout via NestJS. [packages/core/src/app.module.ts:1-18]()

### Core Backend Technology Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| Application Framework | NestJS | Dependency injection, module system, HTTP server |
| GraphQL Server | Apollo Server | GraphQL schema execution and API serving |
| Database ORM | TypeORM | Entity mapping and database abstraction |
| HTTP Server | Express | Underlying HTTP server and middleware |
| Session Management | cookie-session | Cookie-based session tracking |

Sources: [packages/core/src/app.module.ts:1-30](), [packages/core/src/api/config/configure-graphql-module.ts:1-65](), [packages/core/src/bootstrap.ts:1-11]()

## Entry Points and Process Context

The core backend supports two execution modes: server and worker. Both modes use the same codebase but bootstrap differently.

### Bootstrap Functions

The `bootstrap` function is used for the main API server, while `bootstrapWorker` is used for background task processing. [packages/core/src/bootstrap.ts:133-144]()

```mermaid
graph TB
    bootstrap["bootstrap(config)<br/>packages/core/src/bootstrap.ts:133"]
    bootstrapWorker["bootstrapWorker(config)<br/>packages/core/src/bootstrap.ts:225"]
    preBootstrapConfig["preBootstrapConfig()<br/>packages/core/src/bootstrap.ts:255"]
    
    AppModule["AppModule<br/>packages/core/src/app.module.ts:31"]
    WorkerModule["WorkerModule<br/>packages/core/src/worker/worker.module.ts"]
    
    NestApp["INestApplication<br/>HTTP Server"]
    NestContext["INestApplicationContext<br/>Worker Context"]
    
    VendureWorker["VendureWorker<br/>packages/core/src/worker/vendure-worker.ts"]
    
    bootstrap --> preBootstrapConfig
    bootstrapWorker --> preBootstrapConfig
    
    preBootstrapConfig --> AppModule
    preBootstrapConfig --> WorkerModule
    
    AppModule --> NestApp
    WorkerModule --> NestContext
    
    NestContext --> VendureWorker
    
    NestApp --> |"app.listen(port)"| ServerRunning["Server listening on port"]
    VendureWorker --> |"worker.startJobQueue()"| JobQueueRunning["Processing background jobs"]
```

### Server Bootstrap Flow

The `bootstrap()` function initializes the HTTP server: [packages/core/src/bootstrap.ts:133-163]()

1.  Calls `preBootstrapConfig()` to process user configuration and set up entities. [packages/core/src/bootstrap.ts:255-260]()
2.  Sets process context to 'server' via `setProcessContext('server')`. [packages/core/src/bootstrap.ts:167]()
3.  Dynamically imports `AppModule`. [packages/core/src/bootstrap.ts:170]()
4.  Creates NestJS application with `NestFactory.create<NestExpressApplication>()`. [packages/core/src/bootstrap.ts:173]()
5.  Configures cookie sessions if using cookie-based authentication. [packages/core/src/bootstrap.ts:182]()
6.  Starts HTTP server with `app.listen(port, hostname)`. [packages/core/src/bootstrap.ts:211]()

Sources: [packages/core/src/bootstrap.ts:133-220](), [packages/core/src/bootstrap.ts:255-294]()

## Module Hierarchy

The core backend organizes functionality into NestJS modules with a clear dependency hierarchy.

### Root Module Structure

```mermaid
graph TB
    AppModule["AppModule<br/>@Module()<br/>packages/core/src/app.module.ts:18"]
    
    ProcessContextModule["ProcessContextModule"]
    ConfigModule["ConfigModule<br/>packages/core/src/config/config.module.ts:11"]
    I18nModule["I18nModule"]
    ApiModule["ApiModule<br/>packages/core/src/api/api.module.ts"]
    PluginModule["PluginModule.forRoot()<br/>packages/core/src/plugin/plugin.module.ts"]
    HealthCheckModule["HealthCheckModule"]
    ServiceModule["ServiceModule<br/>packages/core/src/service/service.module.ts:151"]
    ConnectionModule["ConnectionModule"]
    
    AppModule --> ProcessContextModule
    AppModule --> ConfigModule
    AppModule --> I18nModule
    AppModule --> ApiModule
    AppModule --> PluginModule
    AppModule --> HealthCheckModule
    AppModule --> ServiceModule
    AppModule --> ConnectionModule
    
    ServiceModule --> |"uses"| ConnectionModule
    ApiModule --> |"uses"| ServiceModule
    ApiModule --> |"uses"| ConnectionModule
```

### ServiceModule Composition

The `ServiceModule` contains the bulk of the business logic and provides services used by the API layer. [packages/core/src/service/service.module.ts:151-155]()

- **Services**: Classes like `ProductService`, `OrderService`, and `CustomerService` that handle entity persistence and business rules. [packages/core/src/service/service.module.ts:76-115]()
- **Helpers**: Utility classes like `OrderCalculator`, `ListQueryBuilder`, and `RequestContextService` that support service operations. [packages/core/src/service/service.module.ts:117-144]()

Sources: [packages/core/src/app.module.ts:18-30](), [packages/core/src/service/service.module.ts:76-155]()

## Configuration System

The configuration system uses a two-phase approach: user configuration is processed during `preBootstrapConfig()`, then accessed throughout the application via `ConfigService`. [packages/core/src/config/config.service.ts:33-39]()

### Configuration Flow

```mermaid
graph TB
    UserConfig["User VendureConfig<br/>Partial configuration"]
    defaultConfig["defaultConfig<br/>packages/core/src/config/default-config.ts:72<br/>Baseline defaults"]
    
    preBootstrapConfig["preBootstrapConfig()<br/>packages/core/src/bootstrap.ts:255"]
    setConfig["setConfig(userConfig)<br/>packages/core/src/config/config-helpers.ts"]
    
    runPluginConfigurations["runPluginConfigurations()<br/>Plugin config functions"]
    setEntityIdStrategy["setEntityIdStrategy()<br/>packages/core/src/entity/set-entity-id-strategy.ts"]
    setMoneyStrategy["setMoneyStrategy()<br/>packages/core/src/entity/set-money-strategy.ts"]
    validateCustomFields["validateCustomFieldsConfig()<br/>packages/core/src/entity/validate-custom-fields-config.ts"]
    registerCustomEntityFields["registerCustomEntityFields()<br/>packages/core/src/entity/register-custom-entity-fields.ts"]
    
    RuntimeConfig["RuntimeVendureConfig<br/>Final merged config"]
    
    ConfigService["ConfigService<br/>packages/core/src/config/config.service.ts:29<br/>Injectable config accessor"]
    
    UserConfig --> preBootstrapConfig
    defaultConfig --> setConfig
    preBootstrapConfig --> setConfig
    
    setConfig --> runPluginConfigurations
    runPluginConfigurations --> setEntityIdStrategy
    setEntityIdStrategy --> setMoneyStrategy
    setMoneyStrategy --> validateCustomFields
    validateCustomFields --> registerCustomEntityFields
    
    registerCustomEntityFields --> RuntimeConfig
    RuntimeConfig --> |"getConfig()"| ConfigService
```

### ConfigService Interface

The `ConfigService` provides typed access to all configuration sections. [packages/core/src/config/config.service.ts:29-131]()

| Property | Type | Description |
|----------|------|-------------|
| `apiOptions` | `Required<ApiOptions>` | API paths, ports, CORS, middleware. [packages/core/src/config/config.service.ts:41]() |
| `authOptions` | `AuthOptions` | Authentication strategies, session config. [packages/core/src/config/config.service.ts:45]() |
| `catalogOptions` | `Required<CatalogOptions>` | Product pricing, stock strategies. [packages/core/src/config/config.service.ts:49]() |
| `dbConnectionOptions`| `DataSourceOptions` | TypeORM connection settings. [packages/core/src/config/config.service.ts:73]() |
| `customFields` | `Required<CustomFields>` | Custom field definitions for all entities. [packages/core/src/config/config.service.ts:101]() |
| `plugins` | `Array<DynamicModule \| Type<any>>` | Registered plugin modules. [packages/core/src/config/config.service.ts:108]() |

Sources: [packages/core/src/config/config.service.ts:29-168](), [packages/core/src/config/default-config.ts:72-127](), [packages/core/src/bootstrap.ts:255-294]()

## Plugin System Integration

Plugins extend the core backend using the `@VendurePlugin` decorator, which registers metadata that the bootstrap process incorporates. [packages/core/src/plugin/vendure-plugin.ts:164]()

### Plugin Metadata Processing

The bootstrap process extracts and processes plugin metadata:

1.  **Entity Collection**: `getEntitiesFromPlugins()` extracts entities from plugin metadata and adds them to the TypeORM entity list. [packages/core/src/plugin/plugin-metadata.ts:27]()
2.  **Configuration Functions**: `getConfigurationFunction()` identifies plugin functions that modify `VendureConfig`. [packages/core/src/plugin/plugin-metadata.ts:27]()
3.  **API Extensions**: Plugins can define `shopApiExtensions` and `adminApiExtensions` to add GraphQL types and resolvers. [packages/core/src/plugin/vendure-plugin.ts:47-48]()

Sources: [packages/core/src/plugin/vendure-plugin.ts:1-192](), [packages/core/src/bootstrap.ts:27-28](), [packages/core/src/plugin/plugin-metadata.ts:27-28]()

## GraphQL API Schema Generation

The core backend generates the final GraphQL schema through a pipeline that incorporates plugins and custom fields. [packages/core/src/api/config/configure-graphql-module.ts:127-134]()

### Schema Generation Pipeline

The `getFinalVendureSchema` function orchestrates the schema build: [packages/core/src/api/config/get-final-vendure-schema.ts:19]()

1.  **Load Base Schema**: Loads `.graphql` files from the core package. [packages/core/src/api/config/configure-graphql-module.ts:23]()
2.  **Add Custom Fields**: `addGraphQLCustomFields` generates SDL for user-defined custom fields. [packages/core/src/api/config/graphql-custom-fields.ts:28]()
3.  **Plugin Extensions**: Incorporates schema extensions defined in `VendurePlugin` metadata. [packages/core/src/api/config/configure-graphql-module.ts:125]()
4.  **Generate Resolvers**: `generateResolvers` creates the necessary GraphQL resolvers for the merged schema. [packages/core/src/api/config/generate-resolvers.ts:18]()

Sources: [packages/core/src/api/config/configure-graphql-module.ts:35-135](), [packages/core/src/api/config/graphql-custom-fields.ts:28-131](), [packages/core/src/api/config/get-final-vendure-schema.ts:19-20]()

## Middleware and Request Pipeline

The core backend applies middleware at the NestJS level, configured in `AppModule`. [packages/core/src/app.module.ts:37-69]()

### Request Processing Pipeline

1.  **I18n Middleware**: Handles language detection via `I18nService`. [packages/core/src/app.module.ts:41]()
2.  **Cookie Session**: Manages session persistence using `cookie-session`. [packages/core/src/app.module.ts:50-61]()
3.  **Apollo Plugins**: Custom plugins like `TranslateErrorsPlugin` and `AssetInterceptorPlugin` run within the Apollo Server context. [packages/core/src/api/config/configure-graphql-module.ts:83-87]()
4.  **ID Codec**: If a non-default `EntityIdStrategy` is used, the `IdCodecPlugin` automatically encodes/decodes IDs in the API layer. [packages/core/src/api/config/configure-graphql-module.ts:92-98]()

Sources: [packages/core/src/app.module.ts:31-91](), [packages/core/src/api/config/configure-graphql-module.ts:67-119]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/guides/developer-guide/settings-store/index.mdx](docs/docs/guides/developer-guide/settings-store/index.mdx)
- [docs/docs/reference/typescript-api/services/asset-service.mdx](docs/docs/reference/typescript-api/services/asset-service.mdx)
- [packages/core/e2e/custom-fields.e2e-spec.ts](packages/core/e2e/custom-fields.e2e-spec.ts)
- [packages/core/e2e/fixtures/test-plugins/settings-store-rw-permissions-plugin.ts](packages/core/e2e/fixtures/test-plugins/settings-store-rw-permissions-plugin.ts)
- [packages/core/e2e/settings-store-rw-permissions.e2e-spec.ts](packages/core/e2e/settings-store-rw-permissions.e2e-spec.ts)
- [packages/core/src/api/common/validate-custom-field-value.spec.ts](packages/core/src/api/common/validate-custom-field-value.spec.ts)
- [packages/core/src/api/common/validate-custom-field-value.ts](packages/core/src/api/common/validate-custom-field-value.ts)
- [packages/core/src/api/middleware/auth-guard.ts](packages/core/src/api/middleware/auth-guard.ts)
- [packages/core/src/api/resolvers/admin/global-settings.resolver.ts](packages/core/src/api/resolvers/admin/global-settings.resolver.ts)
- [packages/core/src/api/resolvers/admin/settings-store.resolver.ts](packages/core/src/api/resolvers/admin/settings-store.resolver.ts)
- [packages/core/src/api/schema/admin-api/settings-store.api.graphql](packages/core/src/api/schema/admin-api/settings-store.api.graphql)
- [packages/core/src/api/schema/common/custom-field-types.graphql](packages/core/src/api/schema/common/custom-field-types.graphql)
- [packages/core/src/app.module.ts](packages/core/src/app.module.ts)
- [packages/core/src/bootstrap.ts](packages/core/src/bootstrap.ts)
- [packages/core/src/common/permission-definition.ts](packages/core/src/common/permission-definition.ts)
- [packages/core/src/common/types/injectable-strategy.ts](packages/core/src/common/types/injectable-strategy.ts)
- [packages/core/src/config/auth/default-verification-token-strategy.ts](packages/core/src/config/auth/default-verification-token-strategy.ts)
- [packages/core/src/config/config.module.ts](packages/core/src/config/config.module.ts)
- [packages/core/src/config/config.service.mock.ts](packages/core/src/config/config.service.mock.ts)
- [packages/core/src/config/config.service.ts](packages/core/src/config/config.service.ts)
- [packages/core/src/config/custom-field/custom-field-types.ts](packages/core/src/config/custom-field/custom-field-types.ts)
- [packages/core/src/config/default-config.ts](packages/core/src/config/default-config.ts)
- [packages/core/src/config/index.ts](packages/core/src/config/index.ts)
- [packages/core/src/config/order/order-by-code-access-strategy.ts](packages/core/src/config/order/order-by-code-access-strategy.ts)
- [packages/core/src/config/settings-store/settings-store-types.ts](packages/core/src/config/settings-store/settings-store-types.ts)
- [packages/core/src/config/tax/default-order-tax-calculation-strategy.ts](packages/core/src/config/tax/default-order-tax-calculation-strategy.ts)
- [packages/core/src/config/tax/order-level-tax-calculation-strategy.ts](packages/core/src/config/tax/order-level-tax-calculation-strategy.ts)
- [packages/core/src/config/tax/order-tax-calculation-strategy.spec.ts](packages/core/src/config/tax/order-tax-calculation-strategy.spec.ts)
- [packages/core/src/config/tax/order-tax-calculation-strategy.ts](packages/core/src/config/tax/order-tax-calculation-strategy.ts)
- [packages/core/src/config/vendure-config.ts](packages/core/src/config/vendure-config.ts)
- [packages/core/src/entity/custom-entity-fields.ts](packages/core/src/entity/custom-entity-fields.ts)
- [packages/core/src/entity/register-custom-entity-fields.ts](packages/core/src/entity/register-custom-entity-fields.ts)
- [packages/core/src/service/helpers/settings-store/settings-store.service.ts](packages/core/src/service/helpers/settings-store/settings-store.service.ts)

</details>



The Configuration System manages all settings and behavior customization in Vendure. This document explains how configuration is defined, processed during bootstrap, and accessed at runtime via the `ConfigService`.

---

## Purpose and Scope

The Configuration System provides:

1.  A strongly-typed interface (`VendureConfig`) defining all configurable aspects of Vendure.
2.  A two-phase lifecycle: pre-bootstrap processing and runtime access.
3.  Plugin hooks to modify configuration before the application starts.
4.  Runtime access to configuration via `ConfigService`.
5.  Initialization and teardown of injectable strategies (e.g., `AssetStorageStrategy`, `OrderProcess`).

**Sources:** [packages/core/src/config/vendure-config.ts:72-1623](), [packages/core/src/bootstrap.ts:255-294]()

---

## Configuration Lifecycle

```mermaid
graph TB
    UserConfig["User Defines VendureConfig<br/>(Partial)"]
    PreBootstrap["preBootstrapConfig()<br/>[bootstrap.ts:255-294]"]
    SetConfig["setConfig()<br/>Merge with defaultConfig"]
    PluginConfig["runPluginConfigurations()<br/>[bootstrap.ts:333-342]<br/>Plugins modify config"]
    EntitySetup["Entity Setup<br/>- setEntityIdStrategy<br/>- setMoneyStrategy<br/>- validateCustomFieldsConfig<br/>- registerCustomEntityFields"]
    RuntimeConfig["RuntimeVendureConfig<br/>(Frozen)"]
    ConfigService["ConfigService<br/>Runtime Access"]
    Bootstrap["bootstrap() / bootstrapWorker()"]
    
    UserConfig --> PreBootstrap
    PreBootstrap --> SetConfig
    SetConfig --> PluginConfig
    PluginConfig --> EntitySetup
    EntitySetup --> RuntimeConfig
    RuntimeConfig --> ConfigService
    RuntimeConfig --> Bootstrap
```

**Diagram: Configuration Processing Flow**

The configuration lifecycle consists of:

1.  **User Definition**: Developer provides `Partial<VendureConfig>` to `bootstrap()` or `bootstrapWorker()` [packages/core/src/bootstrap.ts:133-144]().
2.  **Pre-Bootstrap Processing**: `preBootstrapConfig()` merges user config with defaults using `setConfig()` [packages/core/src/bootstrap.ts:255-294]().
3.  **Plugin Configuration**: Each plugin's `configuration` function can modify the config object before it is frozen [packages/core/src/bootstrap.ts:333-342]().
4.  **Entity Setup**: Custom fields are validated and registered, and entity strategies (ID, Money) are set [packages/core/src/bootstrap.ts:285-294]().
5.  **Runtime Access**: The resulting `RuntimeVendureConfig` is accessed via the `ConfigService` [packages/core/src/config/config.service.ts:30-39]().

**Sources:** [packages/core/src/bootstrap.ts:255-294](), [packages/core/src/bootstrap.ts:333-342](), [packages/core/src/config/config-helpers.ts:14-14]()

---

## VendureConfig Structure

The `VendureConfig` interface defines the schema for all system settings.

| Configuration Section | Purpose | Key Code Entities |
| :--- | :--- | :--- |
| `apiOptions` | GraphQL API configuration | `ApiOptions` [packages/core/src/config/vendure-config.ts:79-241]() |
| `authOptions` | Authentication and Sessions | `AuthOptions` [packages/core/src/config/vendure-config.ts:243-524]() |
| `catalogOptions` | Product and Collection logic | `CatalogOptions` [packages/core/src/config/vendure-config.ts:526-620]() |
| `entityOptions` | Global entity behaviors | `EntityOptions` [packages/core/src/config/vendure-config.ts:622-658]() |
| `orderOptions` | Order logic and strategies | `OrderOptions` [packages/core/src/config/vendure-config.ts:763-952]() |
| `paymentOptions` | Payment processes and handlers | `PaymentOptions` [packages/core/src/config/vendure-config.ts:954-1010]() |
| `shippingOptions` | Shipping and Fulfillment | `ShippingOptions` [packages/core/src/config/vendure-config.ts:1012-1065]() |
| `taxOptions` | Tax calculation strategies | `TaxOptions` [packages/core/src/config/vendure-config.ts:1067-1115]() |
| `customFields` | Schema extensions | `CustomFields` [packages/core/src/config/custom-field/custom-field-types.ts:19-19]() |
| `systemOptions` | Health, Cache, and Errors | `SystemOptions` [packages/core/src/config/vendure-config.ts:1191-1258]() |

**Sources:** [packages/core/src/config/vendure-config.ts:69-1623]()

---

## Default Configuration

The `defaultConfig` object provides baseline settings used if not explicitly overridden.

```mermaid
graph TB
    subgraph "defaultConfig [default-config.ts:72-253]"
        DefaultLogger["DefaultLogger<br/>level: Info"]
        ApiDefaults["API Defaults<br/>port: 3000<br/>adminApiPath: 'admin-api'"]
        AuthDefaults["Auth Defaults<br/>tokenMethod: 'cookie'<br/>sessionDuration: '1y'"]
        StrategyDefaults["Strategy Defaults<br/>AutoIncrementIdStrategy<br/>BcryptPasswordHashingStrategy"]
    end
    
    defaultConfig["defaultConfig"]
    defaultConfig --> DefaultLogger
    defaultConfig --> ApiDefaults
    defaultConfig --> AuthDefaults
    defaultConfig --> StrategyDefaults
```

**Diagram: Default Configuration Components**

Key default values include:

*   **API Port**: `3000` [packages/core/src/config/default-config.ts:78]().
*   **Token Method**: `'cookie'` [packages/core/src/config/default-config.ts:102]().
*   **ID Strategy**: `AutoIncrementIdStrategy` [packages/core/src/config/default-config.ts:99]().
*   **Hashing**: `BcryptPasswordHashingStrategy` [packages/core/src/config/default-config.ts:124]().
*   **Job Queue**: `InMemoryJobQueueStrategy` [packages/core/src/config/default-config.ts:198]().

**Sources:** [packages/core/src/config/default-config.ts:72-253]()

---

## Configuration Service

The `ConfigService` is a NestJS injectable that provides readonly access to the `RuntimeVendureConfig`.

```mermaid
graph TB
    ConfigService["ConfigService [config.service.ts]"]
    ActiveConfig["activeConfig: RuntimeVendureConfig"]
    
    subgraph "Getters"
        api["apiOptions"]
        auth["authOptions"]
        catalog["catalogOptions"]
        custom["customFields"]
    end
    
    ConfigService --> ActiveConfig
    ActiveConfig --> api
    ActiveConfig --> auth
    ActiveConfig --> catalog
    ActiveConfig --> custom
```

**Diagram: ConfigService Runtime Access**

### Implementation Details
*   **Initialization**: The constructor calls `getConfig()` to retrieve the frozen configuration singleton [packages/core/src/config/config.service.ts:34-39]().
*   **Custom Fields Discovery**: The `getCustomFieldsForAllEntities()` method dynamically scans for custom fields on non-core entities that might not be explicitly defined in the config object [packages/core/src/config/config.service.ts:132-158]().
*   **Immutability**: The configuration is frozen after bootstrap, preventing runtime modification.

**Sources:** [packages/core/src/config/config.service.ts:30-168]()

---

## Strategy Initialization Lifecycle

The `ConfigModule` manages the initialization and destruction of all injectable strategies.

```mermaid
graph TB
    ConfigModule["ConfigModule [config.module.ts]"]
    
    subgraph "Lifecycle"
        Bootstrap["onApplicationBootstrap()"]
        Shutdown["onApplicationShutdown()"]
    end
    
    subgraph "Logic"
        InitStrat["initInjectableStrategies()"]
        InitOps["initConfigurableOperations()"]
        DestroyStrat["destroyInjectableStrategies()"]
    end
    
    Bootstrap --> InitStrat
    Bootstrap --> InitOps
    Shutdown --> DestroyStrat
    Shutdown --> Reset["resetConfig()"]
```

**Diagram: Strategy Initialization Lifecycle**

### Injectable Strategies
Strategies like `AuthenticationStrategy` or `JobQueueStrategy` can implement the `InjectableStrategy` interface [packages/core/src/common/types/injectable-strategy.ts:10-33]().
1.  **Init**: During `onApplicationBootstrap`, the `ConfigModule` calls `strategy.init(injector)` for every strategy defined in the config [packages/core/src/config/config.module.ts:39-46]().
2.  **Destroy**: During `onApplicationShutdown`, it calls `strategy.destroy()` [packages/core/src/config/config.module.ts:48-54]().
3.  **Reset**: Finally, `resetConfig()` is called to ensure no configuration state persists if the process continues (e.g., in testing or migration runners) [packages/core/src/config/config.module.ts:36-36]().

**Sources:** [packages/core/src/config/config.module.ts:15-183](), [packages/core/src/common/types/injectable-strategy.ts:10-33]()

---

## Custom Fields Configuration

Custom fields allow extending the database schema and GraphQL API for core entities.

### Registration Process
1.  **Validation**: `validateCustomFieldsConfig()` ensures field names don't conflict and types are valid [packages/core/src/bootstrap.ts:289-289]().
2.  **DB Schema**: `registerCustomEntityFields()` uses TypeORM decorators (`Column`, `ManyToOne`, `JoinTable`) to dynamically add fields to entity classes at runtime [packages/core/src/entity/register-custom-entity-fields.ts:31-138]().
3.  **Relational Fields**: For `relation` type custom fields, the system handles `ManyToOne` or `ManyToMany` mappings based on the `list` property [packages/core/src/entity/register-custom-entity-fields.ts:45-56]().

### Configuration Example
```typescript
customFields: {
  Product: [
    { name: 'infoUrl', type: 'string' },
    { name: 'downloadable', type: 'boolean', defaultValue: false }
  ]
}
```

**Sources:** [packages/core/src/entity/register-custom-entity-fields.ts:31-138](), [packages/core/src/config/custom-field/custom-field-types.ts:101-129]()

---

# Page: Bootstrap Process

# Bootstrap Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)
- [packages/core/src/app.module.ts](packages/core/src/app.module.ts)
- [packages/core/src/bootstrap.ts](packages/core/src/bootstrap.ts)
- [packages/core/src/common/types/injectable-strategy.ts](packages/core/src/common/types/injectable-strategy.ts)
- [packages/core/src/config/config.module.ts](packages/core/src/config/config.module.ts)
- [packages/core/src/config/config.service.mock.ts](packages/core/src/config/config.service.mock.ts)
- [packages/core/src/config/config.service.ts](packages/core/src/config/config.service.ts)
- [packages/core/src/config/default-config.ts](packages/core/src/config/default-config.ts)
- [packages/core/src/config/index.ts](packages/core/src/config/index.ts)
- [packages/core/src/config/tax/default-order-tax-calculation-strategy.ts](packages/core/src/config/tax/default-order-tax-calculation-strategy.ts)
- [packages/core/src/config/tax/order-level-tax-calculation-strategy.ts](packages/core/src/config/tax/order-level-tax-calculation-strategy.ts)
- [packages/core/src/config/tax/order-tax-calculation-strategy.spec.ts](packages/core/src/config/tax/order-tax-calculation-strategy.spec.ts)
- [packages/core/src/config/tax/order-tax-calculation-strategy.ts](packages/core/src/config/tax/order-tax-calculation-strategy.ts)
- [packages/core/src/config/vendure-config.ts](packages/core/src/config/vendure-config.ts)
- [packages/core/src/entity/custom-entity-fields.ts](packages/core/src/entity/custom-entity-fields.ts)
- [packages/create/src/constants.ts](packages/create/src/constants.ts)
- [packages/create/src/create-vendure-app.ts](packages/create/src/create-vendure-app.ts)
- [packages/create/src/gather-user-responses.ts](packages/create/src/gather-user-responses.ts)
- [packages/create/src/helpers.ts](packages/create/src/helpers.ts)
- [packages/create/src/types.ts](packages/create/src/types.ts)
- [packages/create/templates/.env.hbs](packages/create/templates/.env.hbs)
- [packages/create/templates/Dockerfile.hbs](packages/create/templates/Dockerfile.hbs)
- [packages/create/templates/docker-compose.hbs](packages/create/templates/docker-compose.hbs)
- [packages/create/templates/environment.d.hbs](packages/create/templates/environment.d.hbs)
- [packages/create/templates/gitignore.template](packages/create/templates/gitignore.template)
- [packages/create/templates/index-worker.hbs](packages/create/templates/index-worker.hbs)
- [packages/create/templates/index.hbs](packages/create/templates/index.hbs)
- [packages/create/templates/monorepo/root-gitignore.template](packages/create/templates/monorepo/root-gitignore.template)
- [packages/create/templates/monorepo/root-package.json.hbs](packages/create/templates/monorepo/root-package.json.hbs)
- [packages/create/templates/monorepo/root-readme.hbs](packages/create/templates/monorepo/root-readme.hbs)
- [packages/create/templates/monorepo/storefront-env.hbs](packages/create/templates/monorepo/storefront-env.hbs)
- [packages/create/templates/readme.hbs](packages/create/templates/readme.hbs)
- [packages/create/templates/tsconfig.template.json](packages/create/templates/tsconfig.template.json)
- [packages/create/templates/vendure-config.hbs](packages/create/templates/vendure-config.hbs)
- [packages/dev-server/index-worker.ts](packages/dev-server/index-worker.ts)
- [packages/dev-server/index.ts](packages/dev-server/index.ts)

</details>



## Purpose and Scope

This document describes how Vendure applications initialize and start up, covering the two-phase bootstrap process that transforms user configuration into a running application. The process handles both the main HTTP server and background worker processes.

For information about the configuration options themselves, see [Configuration System](#2.1). For the module structure after bootstrap completes, see [Module Architecture](#2.3).

## Overview

The bootstrap process transforms a user's `VendureConfig` into a running Vendure application through two distinct phases:

1. **Pre-Bootstrap Configuration Phase** - Validates and processes configuration, registers entities, and prepares the runtime config.
2. **Application Bootstrap Phase** - Creates and starts the NestJS application (server or worker).

Vendure provides two entry points:
- `bootstrap()` - Starts the main HTTP server with GraphQL APIs. [packages/core/src/bootstrap.ts:132-205]()
- `bootstrapWorker()` - Starts a background worker for job processing. [packages/core/src/bootstrap.ts:207-253]()

### Bootstrap Architecture

```mermaid
flowchart TD
    UserConfig["Partial<VendureConfig><br/>User-provided"]
    
    PreBootstrap["preBootstrapConfig()"]
    
    RuntimeConfig["RuntimeVendureConfig<br/>Complete & validated"]
    
    ServerPath["bootstrap()"]
    WorkerPath["bootstrapWorker()"]
    
    ServerApp["NestExpressApplication<br/>HTTP + GraphQL APIs"]
    WorkerApp["INestApplicationContext<br/>Job queue processing"]
    
    UserConfig --> PreBootstrap
    PreBootstrap --> RuntimeConfig
    RuntimeConfig --> ServerPath
    RuntimeConfig --> WorkerPath
    ServerPath --> ServerApp
    WorkerPath --> WorkerApp
```

Sources: [packages/core/src/bootstrap.ts:160-198](), [packages/core/src/bootstrap.ts:225-250]()

## Phase 1: Pre-Bootstrap Configuration

The `preBootstrapConfig()` function executes before creating the NestJS application. It ensures all configuration is validated, entities are registered, and plugins have modified the config. [packages/core/src/bootstrap.ts:255-294]()

### Configuration Processing Pipeline

```mermaid
flowchart TD
    Start["preBootstrapConfig(userConfig)"]
    
    SetConfig["setConfig(userConfig)"]
    GetEntities["getAllEntities(userConfig)"]
    
    UpdateConfig["setConfig() with:<br/>- entities"]
    
    GetConfig["config = getConfig()"]
    SetLogger1["Logger.useLogger(config.logger)"]
    
    RunPlugins["runPluginConfigurations(config)"]
    
    SetIdStrategy["setEntityIdStrategy()"]
    SetMoneyStrategy["setMoneyStrategy()"]
    
    ValidateCustomFields["validateCustomFieldsConfig()"]
    ValidFails{Valid?}
    ThrowError["throw Error"]
    
    RegisterFields["registerCustomEntityFields()"]
    RunModifiers["runEntityMetadataModifiers()"]
    SetHeaders["setExposedHeaders()"]
    
    ReturnConfig["return RuntimeVendureConfig"]
    
    Start --> SetConfig
    SetConfig --> GetEntities
    GetEntities --> UpdateConfig
    UpdateConfig --> GetConfig
    GetConfig --> SetLogger1
    SetLogger1 --> RunPlugins
    RunPlugins --> SetIdStrategy
    SetIdStrategy --> SetMoneyStrategy
    SetMoneyStrategy --> ValidateCustomFields
    ValidateCustomFields --> ValidFails
    ValidFails -->|false| ThrowError
    ValidFails -->|true| RegisterFields
    RegisterFields --> RunModifiers
    RunModifiers --> SetHeaders
    SetHeaders --> ReturnConfig
```

Sources: [packages/core/src/bootstrap.ts:255-294]()

### Entity Collection and Validation

The `getAllEntities()` function aggregates entities from core and plugins, validating for name conflicts: [packages/core/src/bootstrap.ts:347-363]()

| Step | Function | Description |
|------|----------|-------------|
| 1 | Get core entities | Retrieves `Object.values(coreEntitiesMap)` [packages/core/src/bootstrap.ts:348]() |
| 2 | Get plugin entities | Calls `getEntitiesFromPlugins(userConfig.plugins)` [packages/core/src/bootstrap.ts:349]() |
| 3 | Check conflicts | Validates no plugin entity has same name as existing entity [packages/core/src/bootstrap.ts:352-360]() |
| 4 | Return combined | Returns `Array<Type<any>>` of all entity classes |

### Plugin Configuration Execution

Each plugin's `configuration` function (if defined) runs sequentially, allowing plugins to modify the config: [packages/core/src/bootstrap.ts:333-342]()

```mermaid
sequenceDiagram
    participant Boot as runPluginConfigurations
    participant Config as RuntimeVendureConfig
    
    loop For each plugin in config.plugins
        Boot->>Boot: getConfigurationFunction(plugin)
        alt configFn exists
            Boot->>Config: await configFn(config)
            Config-->>Boot: modified config
            Boot->>Boot: Object.assign(config, result)
        end
    end
    Boot->>Boot: return config
```

## Phase 2: Server Bootstrap

The `bootstrap()` function creates and starts the main HTTP server with GraphQL APIs. [packages/core/src/bootstrap.ts:160-198]()

### Server Bootstrap Sequence

```mermaid
flowchart TD
    Start["bootstrap(userConfig, options)"]
    
    PreBoot["config = await preBootstrapConfig(userConfig)"]
    SetLogger["Logger.useLogger(config.logger)"]
    CheckCompat["checkPluginCompatibility(config, options)"]
    
    ImportApp["const appModule = await import('./app.module.js')"]
    SetContext["setProcessContext('server')"]
    
    CreateApp["app = await NestFactory.create&lt;NestExpressApplication&gt;(<br/>appModule.AppModule, options)"]
    
    SetLogger2["app.useLogger(new Logger())"]
    
    CheckCookie{tokenMethod<br/>includes 'cookie'?}
    ConfigCookies["configureSessionCookies(app, config)"]
    
    Listen["await app.listen(port, hostname)"]
    EnableShutdown["app.enableShutdownHooks()"]
    
    Return["return app"]
    
    Start --> PreBoot
    PreBoot --> SetLogger
    SetLogger --> CheckCompat
    CheckCompat --> ImportApp
    ImportApp --> SetContext
    SetContext --> CreateApp
    CreateApp --> SetLogger2
    SetLogger2 --> CheckCookie
    CheckCookie -->|yes| ConfigCookies
    CheckCookie -->|no| Listen
    ConfigCookies --> Listen
    Listen --> EnableShutdown
    EnableShutdown --> Return
```

Sources: [packages/core/src/bootstrap.ts:160-198]()

### Dynamic AppModule Import

The `AppModule` must be imported after `preBootstrapConfig()` completes. This ensures entities are registered before the module decorator evaluates: [packages/core/src/bootstrap.ts:169-172]()

```typescript
// The AppModule *must* be loaded only after the entities have been set in the
// config, so that they are available when the AppModule decorator is evaluated.
const appModule = await import('./app.module.js');
```

### Session Cookie Configuration

When `tokenMethod` is `'cookie'` or includes `'cookie'`, the `configureSessionCookies()` function applies the `cookie-session` middleware. [packages/core/src/bootstrap.ts:476-491]()

```typescript
const cookieName = typeof cookieOptions?.name !== 'string' 
    ? cookieOptions.name?.shop 
    : cookieOptions.name;

app.use(
    cookieSession({
        ...cookieOptions,
        name: cookieName ?? DEFAULT_COOKIE_NAME,
    }),
);
```

Sources: [packages/core/src/bootstrap.ts:476-491](), [packages/core/src/bootstrap.ts:184-189]()

### Plugin Compatibility Checking

Vendure validates that plugins are compatible with the current core version. [packages/core/src/bootstrap.ts:296-328]()

```mermaid
flowchart TD
    Start["checkPluginCompatibility(config, ignoredPlugins)"]
    Loop["For each plugin"]
    GetCompat["getCompatibility(plugin)"]
    CheckSemver["satisfies(VENDURE_VERSION, range)"]
    IsIgnored{Ignored?}
    LogError["Logger.error()"]
    Throw["throw InternalServerError"]
    
    Start --> Loop
    Loop --> GetCompat
    GetCompat --> CheckSemver
    CheckSemver -->|Compatible| Loop
    CheckSemver -->|Incompatible| IsIgnored
    IsIgnored -->|Yes| Loop
    IsIgnored -->|No| LogError
    LogError --> Throw
```

Sources: [packages/core/src/bootstrap.ts:296-328]()

## Phase 2: Worker Bootstrap

The `bootstrapWorker()` function creates a worker process for background job processing without HTTP endpoints. [packages/core/src/bootstrap.ts:225-250]()

### Database Synchronization Disabled

The `disableSynchronize()` function forces `synchronize: false` for workers to prevent concurrent schema modifications. [packages/core/src/bootstrap.ts:423-432]()

### Database Table Validation

The `validateDbTablesForWorker()` function polls the database to ensure tables exist before proceeding, preventing workers from starting before the main server has initialized the schema. [packages/core/src/bootstrap.ts:442-474]()

## Configuration Management

### ConfigService Runtime Access

The `ConfigService` provides type-safe access to configuration at runtime by wrapping the active configuration object. [packages/core/src/config/config.service.ts:29-167]()

```typescript
@Injectable()
export class ConfigService implements VendureConfig {
    private activeConfig: RuntimeVendureConfig;

    constructor() {
        this.activeConfig = getConfig();
    }
    // ...
}
```

### Configuration Cleanup on Shutdown

The `ConfigModule` resets configuration when the application shuts down to prevent state leakage between bootstrap cycles (e.g., during tests or migrations). [packages/core/src/config/config.module.ts:26-37]()

Sources: [packages/core/src/config/config.module.ts:36]()

## Bootstrap Options

### BootstrapOptions Interface

Options passed to `bootstrap()` to customize NestJS behavior or compatibility checks. [packages/core/src/bootstrap.ts:45-104]()

| Option | Type | Purpose |
|--------|------|---------|
| `nestApplicationOptions` | `NestApplicationOptions` | Options passed to `NestFactory.create()`. [packages/core/src/bootstrap.ts:50]() |
| `ignoreCompatibilityErrorsForPlugins` | `Array<DynamicModule \| Type<any>>` | Plugins to exempt from version checks. [packages/core/src/bootstrap.ts:74]() |
| `onBeforeAppListen` | `Function` | Callback for final app configuration (e.g. Swagger). [packages/core/src/bootstrap.ts:103]() |

## Code Entity Reference

### Primary Bootstrap Functions

| Function | File | Purpose |
|----------|------|---------|
| `bootstrap()` | [packages/core/src/bootstrap.ts:132]() | Main server entry point |
| `bootstrapWorker()` | [packages/core/src/bootstrap.ts:207]() | Worker entry point |
| `preBootstrapConfig()` | [packages/core/src/bootstrap.ts:255]() | Pre-bootstrap configuration processing |

### Key Classes

| Class | File | Purpose |
|-------|------|---------|
| `ConfigService` | [packages/core/src/config/config.service.ts:29]() | Runtime configuration access |
| `ConfigModule` | [packages/core/src/config/config.module.ts:11]() | Manages strategy initialization |
| `AppModule` | [packages/core/src/app.module.ts:18]() | Root application module |
| `VendureWorker` | [packages/core/src/worker/vendure-worker.ts]() | Wrapper for the worker application |

Sources: [packages/core/src/bootstrap.ts](), [packages/core/src/config/config.service.ts](), [packages/core/src/config/config.module.ts](), [packages/core/src/app.module.ts]()

---

# Page: Module Architecture

# Module Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/e2e/fixtures/test-plugins/slow-mutation-plugin.ts](packages/core/e2e/fixtures/test-plugins/slow-mutation-plugin.ts)
- [packages/core/e2e/fixtures/test-plugins/with-config.ts](packages/core/e2e/fixtures/test-plugins/with-config.ts)
- [packages/core/e2e/fixtures/test-plugins/with-global-providers.ts](packages/core/e2e/fixtures/test-plugins/with-global-providers.ts)
- [packages/core/e2e/parallel-transactions.e2e-spec.ts](packages/core/e2e/parallel-transactions.e2e-spec.ts)
- [packages/core/e2e/plugin.e2e-spec.ts](packages/core/e2e/plugin.e2e-spec.ts)
- [packages/core/src/api/api-internal-modules.ts](packages/core/src/api/api-internal-modules.ts)
- [packages/core/src/api/api.module.ts](packages/core/src/api/api.module.ts)
- [packages/core/src/api/common/parse-context.ts](packages/core/src/api/common/parse-context.ts)
- [packages/core/src/api/config/configure-graphql-module.ts](packages/core/src/api/config/configure-graphql-module.ts)
- [packages/core/src/api/config/get-final-vendure-schema.ts](packages/core/src/api/config/get-final-vendure-schema.ts)
- [packages/core/src/api/config/graphql-custom-fields.ts](packages/core/src/api/config/graphql-custom-fields.ts)
- [packages/core/src/api/constants.ts](packages/core/src/api/constants.ts)
- [packages/core/src/api/index.ts](packages/core/src/api/index.ts)
- [packages/core/src/api/middleware/exception-logger.filter.ts](packages/core/src/api/middleware/exception-logger.filter.ts)
- [packages/core/src/app.module.ts](packages/core/src/app.module.ts)
- [packages/core/src/bootstrap.ts](packages/core/src/bootstrap.ts)
- [packages/core/src/common/types/injectable-strategy.ts](packages/core/src/common/types/injectable-strategy.ts)
- [packages/core/src/config/config.module.ts](packages/core/src/config/config.module.ts)
- [packages/core/src/config/config.service.mock.ts](packages/core/src/config/config.service.mock.ts)
- [packages/core/src/config/config.service.ts](packages/core/src/config/config.service.ts)
- [packages/core/src/config/default-config.ts](packages/core/src/config/default-config.ts)
- [packages/core/src/config/index.ts](packages/core/src/config/index.ts)
- [packages/core/src/config/logger/default-logger.spec.ts](packages/core/src/config/logger/default-logger.spec.ts)
- [packages/core/src/config/logger/default-logger.ts](packages/core/src/config/logger/default-logger.ts)
- [packages/core/src/config/logger/vendure-logger.ts](packages/core/src/config/logger/vendure-logger.ts)
- [packages/core/src/config/tax/default-order-tax-calculation-strategy.ts](packages/core/src/config/tax/default-order-tax-calculation-strategy.ts)
- [packages/core/src/config/tax/order-level-tax-calculation-strategy.ts](packages/core/src/config/tax/order-level-tax-calculation-strategy.ts)
- [packages/core/src/config/tax/order-tax-calculation-strategy.spec.ts](packages/core/src/config/tax/order-tax-calculation-strategy.spec.ts)
- [packages/core/src/config/tax/order-tax-calculation-strategy.ts](packages/core/src/config/tax/order-tax-calculation-strategy.ts)
- [packages/core/src/config/vendure-config.ts](packages/core/src/config/vendure-config.ts)
- [packages/core/src/data-import/data-import.module.ts](packages/core/src/data-import/data-import.module.ts)
- [packages/core/src/entity/custom-entity-fields.ts](packages/core/src/entity/custom-entity-fields.ts)
- [packages/core/src/entity/fulfillment/fulfillment.entity.ts](packages/core/src/entity/fulfillment/fulfillment.entity.ts)
- [packages/core/src/i18n/i18n-error.ts](packages/core/src/i18n/i18n-error.ts)
- [packages/core/src/migrate.ts](packages/core/src/migrate.ts)
- [packages/core/src/plugin/dynamic-plugin-api.module.ts](packages/core/src/plugin/dynamic-plugin-api.module.ts)
- [packages/core/src/plugin/plugin-metadata.ts](packages/core/src/plugin/plugin-metadata.ts)
- [packages/core/src/plugin/plugin.module.ts](packages/core/src/plugin/plugin.module.ts)
- [packages/core/src/plugin/vendure-plugin.ts](packages/core/src/plugin/vendure-plugin.ts)
- [packages/core/src/service/index.ts](packages/core/src/service/index.ts)
- [packages/core/src/service/service.module.ts](packages/core/src/service/service.module.ts)
- [packages/dev-server/test-plugins/dynamic-entities-plugin.ts](packages/dev-server/test-plugins/dynamic-entities-plugin.ts)

</details>



## Purpose and Scope

This document explains the NestJS module structure that organizes Vendure's backend functionality. It covers the hierarchy of core modules, how they interact through dependency injection, and how plugins integrate into the module system. For information about the bootstrap process that initializes these modules, see [Bootstrap Process](#2.2). For details about the configuration system that modules consume, see [Configuration System](#2.1).

---

## Core Module Hierarchy

Vendure's module architecture follows NestJS conventions, with `AppModule` serving as the root module that imports and coordinates all other modules. The architecture separates concerns into distinct module types: API handling, business logic, data access, configuration, and plugin extensions.

### Application Root Module

Title: Core Module Import Tree
```mermaid
graph TB
    AppModule["AppModule<br/>(app.module.ts)"]
    
    ProcessContextModule["ProcessContextModule"]
    ConfigModule["ConfigModule"]
    I18nModule["I18nModule"]
    ApiModule["ApiModule"]
    PluginModule["PluginModule.forRoot()"]
    HealthCheckModule["HealthCheckModule"]
    ServiceModule["ServiceModule"]
    ConnectionModule["ConnectionModule"]
    
    AppModule --> ProcessContextModule
    AppModule --> ConfigModule
    AppModule --> I18nModule
    AppModule --> ApiModule
    AppModule --> PluginModule
    AppModule --> HealthCheckModule
    AppModule --> ServiceModule
    AppModule --> ConnectionModule
    
    ConfigModule --> ConfigService["ConfigService<br/>(provides config access)"]
    
    ApiModule --> AdminApiModule["AdminApiModule"]
    ApiModule --> ShopApiModule["ShopApiModule"]
    ApiModule --> GraphQLSetup["GraphQL Configuration"]
    
    PluginModule --> UserPlugins["User-defined plugins<br/>from config.plugins"]
```

**Module Import Order**: The `AppModule` imports modules in a specific sequence to ensure proper dependency resolution. `ProcessContextModule` and `ConfigModule` are imported first as they provide foundational services needed by other modules.

Sources: [packages/core/src/app.module.ts:18-30]()

---

## AppModule - Root Application Module

The `AppModule` class serves as the entry point for the entire application. It implements `NestModule` to configure middleware and `OnApplicationShutdown` for cleanup logic.

### Key Responsibilities

| Responsibility | Implementation |
|---|---|
| Module orchestration | Imports all core and plugin modules |
| Middleware registration | Configures i18n, cookie sessions, and custom middleware |
| Shutdown handling | Logs shutdown signals and performs cleanup |

### Middleware Configuration

The `AppModule.configure()` method applies middleware to specific API routes. Default middleware includes:

- **i18next handler**: Applied to both `adminApiPath` and `shopApiPath` for internationalization [packages/core/src/app.module.ts:41-45]().
- **Cookie session middleware**: Conditionally applied when separate cookie names are configured for Admin and Shop APIs [packages/core/src/app.module.ts:50-61]().
- **Custom middleware**: User-defined middleware from `config.apiOptions.middleware` [packages/core/src/app.module.ts:47-48]().

Middleware can be marked with `beforeListen: true` to apply before the server starts listening, or left unmarked to apply during normal request processing [packages/core/src/app.module.ts:63-64]().

Sources: [packages/core/src/app.module.ts:31-91]()

---

## ApiModule - GraphQL API Layer

The `ApiModule` manages both Admin and Shop GraphQL APIs, including schema generation, resolver registration, and request processing.

Title: API Layer Internal Structure
```mermaid
graph TB
    ApiModule["ApiModule<br/>(api.module.ts)"]
    
    subgraph "Imported Modules"
        ServiceModule["ServiceModule"]
        ConnectionModule["ConnectionModule"]
        DataImportModule["DataImportModule"]
        I18nModule["I18nModule"]
        ApiSharedModule["ApiSharedModule"]
    end
    
    subgraph "GraphQL Setup"
        ShopGraphQL["Shop GraphQL Module<br/>configureGraphQLModule()"]
        AdminGraphQL["Admin GraphQL Module<br/>configureGraphQLModule()"]
    end
    
    subgraph "Global Providers"
        AuthGuard["APP_GUARD: AuthGuard"]
        IdInterceptor["APP_INTERCEPTOR: IdInterceptor"]
        CustomFieldInterceptor["APP_INTERCEPTOR: CustomFieldProcessingInterceptor"]
        ErrorInterceptor["APP_INTERCEPTOR: TranslateErrorResultInterceptor"]
        ExceptionFilter["APP_FILTER: ExceptionLoggerFilter"]
    end
    
    ApiModule --> ServiceModule
    ApiModule --> ConnectionModule
    ApiModule --> DataImportModule
    ApiModule --> I18nModule
    ApiModule --> ApiSharedModule
    
    ApiModule --> ShopGraphQL
    ApiModule --> AdminGraphQL
    
    ApiModule --> AuthGuard
    ApiModule --> IdInterceptor
    ApiModule --> CustomFieldInterceptor
    ApiModule --> ErrorInterceptor
    ApiModule --> ExceptionFilter
```

### GraphQL Module Configuration

Each API type (Shop and Admin) gets its own dynamically configured GraphQL module via `configureGraphQLModule()`. This function:

1. Loads GraphQL type definitions from `.graphql` files [packages/core/src/api/config/configure-graphql-module.ts:127-134]().
2. Generates the final schema including custom fields and plugin extensions [packages/core/src/api/config/configure-graphql-module.ts:102-126]().
3. Registers resolvers from core and plugins [packages/core/src/api/config/configure-graphql-module.ts:76-81]().
4. Configures Apollo Server with middleware plugins like `TranslateErrorsPlugin` and `AssetInterceptorPlugin` [packages/core/src/api/config/configure-graphql-module.ts:83-87]().

The function uses `GraphQLModule.forRootAsync()` with the Apollo driver, injecting dependencies like `ConfigService`, `I18nService`, and `IdCodecService` [packages/core/src/api/config/configure-graphql-module.ts:38-64]().

Sources: [packages/core/src/api/api.module.ts:19-87](), [packages/core/src/api/config/configure-graphql-module.ts:32-135]()

---

## ServiceModule - Business Logic Layer

The `ServiceModule` contains the core business logic services. These services are organized into two categories: `services` (entity-specific logic) and `helpers` (cross-cutting logic like state machines and calculators).

### Exported Services and Helpers

The `ServiceModule` provides a wide range of services including:
- **Core Services**: `OrderService`, `ProductService`, `ProductVariantService`, `CustomerService`, `ChannelService`, and `AuthService` [packages/core/src/service/service.module.ts:76-115]().
- **Helper Services**: `OrderCalculator`, `OrderStateMachine`, `FulfillmentStateMachine`, `RequestContextService`, and `EntityHydrator` [packages/core/src/service/service.module.ts:117-144]().

The module pattern ensures services are singleton instances managed by NestJS dependency injection and are exported for use in the `ApiModule` and plugins [packages/core/src/service/service.module.ts:151-155]().

Sources: [packages/core/src/service/service.module.ts:1-156]()

---

## ConfigModule - Configuration Management

The `ConfigModule` provides centralized access to the application configuration through the `ConfigService`.

Title: Configuration Strategy Lifecycle
```mermaid
graph TB
    ConfigModule["ConfigModule<br/>(config.module.ts)"]
    ConfigService["ConfigService<br/>(provides VendureConfig)"]
    
    subgraph "Lifecycle Hooks"
        OnBootstrap["onApplicationBootstrap()"]
        OnShutdown["onApplicationShutdown()"]
    end
    
    subgraph "Initialization"
        InitStrategies["initInjectableStrategies()"]
        InitOperations["initConfigurableOperations()"]
    end
    
    subgraph "Cleanup"
        DestroyStrategies["destroyInjectableStrategies()"]
        DestroyOperations["destroyConfigurableOperations()"]
        ResetConfig["resetConfig()"]
    end
    
    ConfigModule --> ConfigService
    ConfigModule --> OnBootstrap
    ConfigModule --> OnShutdown
    
    OnBootstrap --> InitStrategies
    OnBootstrap --> InitOperations
    
    OnShutdown --> DestroyStrategies
    OnShutdown --> DestroyOperations
    OnShutdown --> ResetConfig
    
    InitStrategies --> StrategyList["Strategies:<br/>- AuthenticationStrategy[]<br/>- TaxZoneStrategy<br/>- OrderMergeStrategy<br/>- JobQueueStrategy<br/>- etc."]
    
    InitOperations --> OperationList["Operations:<br/>- PaymentMethodHandler[]<br/>- CollectionFilter[]<br/>- PromotionAction[]<br/>- ShippingCalculator[]<br/>- etc."]
```

### Strategy and Operation Lifecycle

The `ConfigModule` manages the initialization and cleanup of two types of configurable components:

- **Injectable Strategies**: Configurable strategy classes that implement the `InjectableStrategy` interface. These receive an `Injector` during `init()` to access other services [packages/core/src/config/config.module.ts:39-46](). Examples include `AuthenticationStrategy`, `AssetNamingStrategy`, and `JobQueueStrategy` [packages/core/src/config/config.module.ts:70-170]().
- **Configurable Operations**: Operations that extend `ConfigurableOperationDef`, such as `PaymentMethodHandler`, `PromotionAction`, and `ShippingCalculator` [packages/core/src/config/config.module.ts:172-183]().

The module ensures proper initialization order during bootstrap and cleanup during shutdown, including a call to `resetConfig()` to prevent state leakage [packages/core/src/config/config.module.ts:26-37]().

Sources: [packages/core/src/config/config.module.ts:11-183]()

---

## Dependency Injection and Service Sharing

NestJS dependency injection enables loose coupling between modules. Services are shared through three primary mechanisms:

### 1. Module Exports
Modules explicitly export providers they want to share. For example, `ConfigModule` exports `ConfigService` [packages/core/src/config/config.module.ts:13](), and `ServiceModule` exports all business logic services [packages/core/src/service/service.module.ts:154]().

### 2. ConfigService Access Pattern
The `ConfigService` exposes configuration options through getter properties that return typed configuration objects [packages/core/src/config/config.service.ts:41-130](). It consumes the global configuration state managed via `getConfig()` [packages/core/src/config/config.service.ts:34]().

### 3. Dynamic API Modules
The `ApiModule` and `PluginModule` utilize dynamic module generation to incorporate plugin-specific functionality. Plugins can extend the GraphQL schema for both Shop and Admin APIs [packages/core/src/api/config/configure-graphql-module.ts:127-134]().

Sources: [packages/core/src/config/config.service.ts:29-167](), [packages/core/src/api/api.module.ts:19-87](), [packages/core/src/service/service.module.ts:151-155]()

---

## Module Initialization Lifecycle

The module initialization follows a specific sequence during application bootstrap:

Title: System Initialization Flow
```mermaid
sequenceDiagram
    participant Bootstrap as bootstrap()
    participant PreBootstrap as preBootstrapConfig()
    participant NestFactory as NestFactory.create()
    participant AppModule as AppModule
    participant ConfigModule as ConfigModule
    participant Strategies as Injectable Strategies
    participant Operations as Configurable Operations
    
    Bootstrap->>PreBootstrap: Configure entities & config
    PreBootstrap->>PreBootstrap: setConfig(userConfig)
    PreBootstrap->>PreBootstrap: Run plugin configurations
    PreBootstrap->>PreBootstrap: Validate custom fields
    PreBootstrap-->>Bootstrap: RuntimeVendureConfig
    
    Bootstrap->>NestFactory: Create application
    NestFactory->>AppModule: Instantiate module tree
    AppModule->>ConfigModule: Import & instantiate
    
    ConfigModule->>Strategies: onApplicationBootstrap()
    Strategies->>Strategies: strategy.init(injector)
    
    ConfigModule->>Operations: onApplicationBootstrap()
    Operations->>Operations: operation.init(injector)
    
    Note over AppModule: Application ready
```

### Bootstrap Phases

1. **Pre-Bootstrap Configuration**: The `bootstrap` function calls internal setup routines to merge `defaultConfig` with user overrides [packages/core/src/bootstrap.ts:140-164]().
2. **Module Instantiation**: `NestFactory.create(AppModule)` triggers the creation of the module dependency graph [packages/core/src/bootstrap.ts:187-190]().
3. **Lifecycle Hooks**: `onApplicationBootstrap` in `ConfigModule` triggers the `init()` method on all registered strategies and operations [packages/core/src/config/config.module.ts:21-24]().

Sources: [packages/core/src/bootstrap.ts:131-210](), [packages/core/src/config/config.module.ts:15-67]()

---

## Module Architecture Summary

| Module | Primary Role | Key Exports |
|--------|-------------|-------------|
| `AppModule` | Root orchestrator, middleware configuration [packages/core/src/app.module.ts:18-30]() | None (root module) |
| `ApiModule` | GraphQL API layer, request handling [packages/core/src/api/api.module.ts:19-87]() | Resolvers |
| `ServiceModule` | Business logic services [packages/core/src/service/service.module.ts:151-155]() | Core services (OrderService, ProductService, etc.) |
| `ConfigModule` | Configuration access and lifecycle management [packages/core/src/config/config.module.ts:11-14]() | ConfigService |
| `ConnectionModule` | Database connection management [packages/core/src/connection/connection.module.ts]() | TypeORM DataSource |
| `PluginModule` | Plugin integration [packages/core/src/plugin/plugin.module.ts]() | Plugin providers |
| `I18nModule` | Internationalization [packages/core/src/i18n/i18n.module.ts]() | I18nService |

Sources: [packages/core/src/app.module.ts](), [packages/core/src/api/api.module.ts](), [packages/core/src/service/service.module.ts](), [packages/core/src/config/config.module.ts]()

---

# Page: GraphQL APIs

# GraphQL APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/admin-ui/src/lib/core/src/common/generated-types.ts](packages/admin-ui/src/lib/core/src/common/generated-types.ts)
- [packages/common/src/generated-shop-types.ts](packages/common/src/generated-shop-types.ts)
- [packages/common/src/generated-types.ts](packages/common/src/generated-types.ts)
- [packages/core/e2e/fixtures/test-plugins/slow-mutation-plugin.ts](packages/core/e2e/fixtures/test-plugins/slow-mutation-plugin.ts)
- [packages/core/e2e/fixtures/test-plugins/with-config.ts](packages/core/e2e/fixtures/test-plugins/with-config.ts)
- [packages/core/e2e/fixtures/test-plugins/with-global-providers.ts](packages/core/e2e/fixtures/test-plugins/with-global-providers.ts)
- [packages/core/e2e/graphql/generated-e2e-admin-types.ts](packages/core/e2e/graphql/generated-e2e-admin-types.ts)
- [packages/core/e2e/parallel-transactions.e2e-spec.ts](packages/core/e2e/parallel-transactions.e2e-spec.ts)
- [packages/core/e2e/plugin.e2e-spec.ts](packages/core/e2e/plugin.e2e-spec.ts)
- [packages/core/src/api/api-internal-modules.ts](packages/core/src/api/api-internal-modules.ts)
- [packages/core/src/api/api.module.ts](packages/core/src/api/api.module.ts)
- [packages/core/src/api/common/parse-context.ts](packages/core/src/api/common/parse-context.ts)
- [packages/core/src/api/config/configure-graphql-module.ts](packages/core/src/api/config/configure-graphql-module.ts)
- [packages/core/src/api/config/get-final-vendure-schema.ts](packages/core/src/api/config/get-final-vendure-schema.ts)
- [packages/core/src/api/config/graphql-custom-fields.ts](packages/core/src/api/config/graphql-custom-fields.ts)
- [packages/core/src/api/constants.ts](packages/core/src/api/constants.ts)
- [packages/core/src/api/index.ts](packages/core/src/api/index.ts)
- [packages/core/src/api/middleware/exception-logger.filter.ts](packages/core/src/api/middleware/exception-logger.filter.ts)
- [packages/core/src/config/logger/default-logger.spec.ts](packages/core/src/config/logger/default-logger.spec.ts)
- [packages/core/src/config/logger/default-logger.ts](packages/core/src/config/logger/default-logger.ts)
- [packages/core/src/config/logger/vendure-logger.ts](packages/core/src/config/logger/vendure-logger.ts)
- [packages/core/src/data-import/data-import.module.ts](packages/core/src/data-import/data-import.module.ts)
- [packages/core/src/entity/fulfillment/fulfillment.entity.ts](packages/core/src/entity/fulfillment/fulfillment.entity.ts)
- [packages/core/src/i18n/i18n-error.ts](packages/core/src/i18n/i18n-error.ts)
- [packages/core/src/migrate.ts](packages/core/src/migrate.ts)
- [packages/core/src/plugin/dynamic-plugin-api.module.ts](packages/core/src/plugin/dynamic-plugin-api.module.ts)
- [packages/core/src/plugin/plugin-metadata.ts](packages/core/src/plugin/plugin-metadata.ts)
- [packages/core/src/plugin/plugin.module.ts](packages/core/src/plugin/plugin.module.ts)
- [packages/core/src/plugin/vendure-plugin.ts](packages/core/src/plugin/vendure-plugin.ts)
- [packages/core/src/service/index.ts](packages/core/src/service/index.ts)
- [packages/core/src/service/service.module.ts](packages/core/src/service/service.module.ts)
- [packages/dev-server/test-plugins/dynamic-entities-plugin.ts](packages/dev-server/test-plugins/dynamic-entities-plugin.ts)
- [schema-admin.json](schema-admin.json)
- [schema-shop.json](schema-shop.json)

</details>



## Purpose and Scope

This document provides an overview of Vendure's GraphQL API architecture, covering the dual Admin and Shop APIs, their configuration, schema sources, and how they are exposed via HTTP endpoints. For detailed information about the 13-step schema transformation process, see [Schema Generation](#3.1). For specifics on the Admin API operations and permissions, see [Admin API](#3.2). For the customer-facing Shop API, see [Shop API](#3.3). For TypeScript type generation from schemas using `@graphql-codegen`, see [Type Generation](#3.4).

## Dual API Architecture

Vendure exposes two distinct GraphQL APIs that serve different purposes and audiences. Both APIs share the same underlying NestJS services and TypeORM data layer but differ in operations, authorization, and data visibility.

| API Type | Purpose | Access Control | Typical Port | Default Path |
|----------|---------|----------------|--------------|--------------|
| **Admin API** | Backend administration and management | Permission-based with `@Allow` decorators | 3000 | `/admin-api` |
| **Shop API** | Customer-facing storefront operations | Public with automatic filtering | 3000 | `/shop-api` |

### API System Overview
The following diagram illustrates how requests flow from clients through the dual API layer into the core business logic.

```mermaid
graph TB
    subgraph "Clients"
        AdminUI["Admin UI / Dashboard"]
        Storefront["Storefront Client"]
    end
    
    subgraph "HTTP Server Port 3000"
        AdminEndpoint["/admin-api<br/>GraphQL Endpoint"]
        ShopEndpoint["/shop-api<br/>GraphQL Endpoint"]
    end
    
    subgraph "ApiModule [packages/core/src/api/api.module.ts]"
        subgraph "Admin GraphQL"
            AdminSchema["Admin Schema<br/>Full CRUD"]
            AdminResolvers["Admin Resolvers<br/>(e.g. AdministratorResolver)"]
        end
        
        subgraph "Shop GraphQL"
            ShopSchema["Shop Schema<br/>Read-optimized"]
            ShopResolvers["Shop Resolvers<br/>(e.g. ShopOrderResolver)"]
        end
    end
    
    subgraph "ServiceModule [packages/core/src/service/service.module.ts]"
        Services["Core Services<br/>OrderService<br/>ProductService"]
    end
    
    AdminUI --> AdminEndpoint
    Storefront --> ShopEndpoint
    
    AdminEndpoint --> AdminSchema
    ShopEndpoint --> ShopSchema
    
    AdminSchema --> AdminResolvers
    ShopSchema --> ShopResolvers
    
    AdminResolvers --> Services
    ShopResolvers --> Services
```
**Sources:** [packages/core/src/api/api.module.ts:1-121](), [packages/core/src/api/api-internal-modules.ts:15-100](), [packages/core/src/service/service.module.ts:76-115]()

## API Endpoints and Configuration

The GraphQL APIs are configured through the `apiOptions` property of the `VendureConfig`. The `ApiModule` sets up both endpoints using NestJS's `GraphQLModule` with the Apollo driver.

The configuration is handled by `configureGraphQLModule`, which dynamically creates the Apollo server options, including custom plugins for ID encoding, error translation, and asset handling.

```mermaid
graph LR
    subgraph "GraphQL Configuration"
        ConfigService["ConfigService"]
        Options["GraphQLApiOptions"]
        Factory["configureGraphQLModule<br/>(packages/core/src/api/config/configure-graphql-module.ts)"]
    end
    
    subgraph "Apollo Plugins"
        IdCodec["IdCodecPlugin"]
        TranslateErr["TranslateErrorsPlugin"]
        AssetInt["AssetInterceptorPlugin"]
    end
    
    ConfigService --> Factory
    Options --> Factory
    Factory --> IdCodec
    Factory --> TranslateErr
    Factory --> AssetInt
```
**Sources:** [packages/core/src/api/config/configure-graphql-module.ts:21-63](), [packages/core/src/api/config/configure-graphql-module.ts:83-98]()

## Schema Definition and Sources

GraphQL schemas in Vendure are not static files; they are generated by merging base definitions with dynamic extensions from plugins and configuration.

### Base Schema and Extensions
- **Base Files**: Core definitions for entities like `Product`, `Order`, and `Address` [packages/common/src/generated-types.ts:48-65]().
- **Custom Fields**: Entities are dynamically extended with a `customFields` property based on the `CustomFields` configuration [packages/core/src/api/config/graphql-custom-fields.ts:28-32]().
- **Plugin Extensions**: Plugins can provide `shopApiExtensions` or `adminApiExtensions` to add new queries and mutations.

### Custom Field Extension Logic
The `addGraphQLCustomFields` function inspects the configuration and injects types into the schema. For example, it generates `Create{EntityName}CustomFieldsInput` types for writeable fields [packages/core/src/api/config/graphql-custom-fields.ts:160-170]().

**Sources:** [packages/core/src/api/config/graphql-custom-fields.ts:28-170](), [schema-admin.json:1-50](), [schema-shop.json:1-50]()

## Type Generation with @graphql-codegen

To ensure end-to-end type safety, Vendure uses `@graphql-codegen` to produce TypeScript definitions from the finalized GraphQL schemas. These types are used by both the backend resolvers and the frontend clients.

### Generated Type Artifacts
The codebase maintains several generated files serving different environments:

| File Path | Purpose |
|-----------|---------|
| `packages/common/src/generated-types.ts` | Shared types for core and Admin API [packages/common/src/generated-types.ts:1-20]() |
| `packages/common/src/generated-shop-types.ts` | Types specific to the Shop API [packages/common/src/generated-shop-types.ts:1-20]() |
| `packages/admin-ui/src/lib/core/src/common/generated-types.ts` | Types for the Angular/React Admin UIs [packages/admin-ui/src/lib/core/src/common/generated-types.ts:1-20]() |
| `packages/core/e2e/graphql/generated-e2e-admin-types.ts` | Types for E2E testing [packages/core/e2e/graphql/generated-e2e-admin-types.ts:1-23]() |

**Sources:** [packages/common/src/generated-types.ts:1-20](), [packages/common/src/generated-shop-types.ts:1-20](), [packages/admin-ui/src/lib/core/src/common/generated-types.ts:1-21]()

## Resolver Generation and Internal Modules

Resolvers are organized into internal modules within `packages/core/src/api/api-internal-modules.ts`. These modules group resolvers by API type (Admin vs Shop) and entity type.

### Admin vs Shop Resolvers
- **Admin Resolvers**: Include operations for management like `AdministratorResolver`, `PromotionResolver`, and `TaxRateResolver` [packages/core/src/api/api-internal-modules.ts:101-134]().
- **Shop Resolvers**: Include customer-facing operations like `ShopOrderResolver` and `ShopProductsResolver` [packages/core/src/api/api-internal-modules.ts:136-145]().

### Entity Resolvers
Specialized entity resolvers (e.g., `ProductEntityResolver`, `OrderEntityResolver`) handle field-level resolution for complex relations and computed fields [packages/core/src/api/api-internal-modules.ts:47-92]().

**Sources:** [packages/core/src/api/api-internal-modules.ts:15-145](), [packages/core/src/api/config/configure-graphql-module.ts:76-81]()

---

# Page: Schema Generation

# Schema Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/guides/developer-guide/settings-store/index.mdx](docs/docs/guides/developer-guide/settings-store/index.mdx)
- [docs/docs/reference/typescript-api/services/asset-service.mdx](docs/docs/reference/typescript-api/services/asset-service.mdx)
- [packages/core/e2e/custom-fields.e2e-spec.ts](packages/core/e2e/custom-fields.e2e-spec.ts)
- [packages/core/e2e/fixtures/test-plugins/settings-store-rw-permissions-plugin.ts](packages/core/e2e/fixtures/test-plugins/settings-store-rw-permissions-plugin.ts)
- [packages/core/e2e/fixtures/test-plugins/slow-mutation-plugin.ts](packages/core/e2e/fixtures/test-plugins/slow-mutation-plugin.ts)
- [packages/core/e2e/fixtures/test-plugins/with-config.ts](packages/core/e2e/fixtures/test-plugins/with-config.ts)
- [packages/core/e2e/fixtures/test-plugins/with-global-providers.ts](packages/core/e2e/fixtures/test-plugins/with-global-providers.ts)
- [packages/core/e2e/parallel-transactions.e2e-spec.ts](packages/core/e2e/parallel-transactions.e2e-spec.ts)
- [packages/core/e2e/plugin.e2e-spec.ts](packages/core/e2e/plugin.e2e-spec.ts)
- [packages/core/e2e/settings-store-rw-permissions.e2e-spec.ts](packages/core/e2e/settings-store-rw-permissions.e2e-spec.ts)
- [packages/core/src/api/api-internal-modules.ts](packages/core/src/api/api-internal-modules.ts)
- [packages/core/src/api/api.module.ts](packages/core/src/api/api.module.ts)
- [packages/core/src/api/common/parse-context.ts](packages/core/src/api/common/parse-context.ts)
- [packages/core/src/api/common/validate-custom-field-value.spec.ts](packages/core/src/api/common/validate-custom-field-value.spec.ts)
- [packages/core/src/api/common/validate-custom-field-value.ts](packages/core/src/api/common/validate-custom-field-value.ts)
- [packages/core/src/api/config/configure-graphql-module.ts](packages/core/src/api/config/configure-graphql-module.ts)
- [packages/core/src/api/config/get-final-vendure-schema.ts](packages/core/src/api/config/get-final-vendure-schema.ts)
- [packages/core/src/api/config/graphql-custom-fields.ts](packages/core/src/api/config/graphql-custom-fields.ts)
- [packages/core/src/api/constants.ts](packages/core/src/api/constants.ts)
- [packages/core/src/api/index.ts](packages/core/src/api/index.ts)
- [packages/core/src/api/middleware/auth-guard.ts](packages/core/src/api/middleware/auth-guard.ts)
- [packages/core/src/api/middleware/exception-logger.filter.ts](packages/core/src/api/middleware/exception-logger.filter.ts)
- [packages/core/src/api/resolvers/admin/global-settings.resolver.ts](packages/core/src/api/resolvers/admin/global-settings.resolver.ts)
- [packages/core/src/api/resolvers/admin/settings-store.resolver.ts](packages/core/src/api/resolvers/admin/settings-store.resolver.ts)
- [packages/core/src/api/schema/admin-api/settings-store.api.graphql](packages/core/src/api/schema/admin-api/settings-store.api.graphql)
- [packages/core/src/api/schema/common/custom-field-types.graphql](packages/core/src/api/schema/common/custom-field-types.graphql)
- [packages/core/src/common/permission-definition.ts](packages/core/src/common/permission-definition.ts)
- [packages/core/src/config/auth/default-verification-token-strategy.ts](packages/core/src/config/auth/default-verification-token-strategy.ts)
- [packages/core/src/config/custom-field/custom-field-types.ts](packages/core/src/config/custom-field/custom-field-types.ts)
- [packages/core/src/config/logger/default-logger.spec.ts](packages/core/src/config/logger/default-logger.spec.ts)
- [packages/core/src/config/logger/default-logger.ts](packages/core/src/config/logger/default-logger.ts)
- [packages/core/src/config/logger/vendure-logger.ts](packages/core/src/config/logger/vendure-logger.ts)
- [packages/core/src/config/order/order-by-code-access-strategy.ts](packages/core/src/config/order/order-by-code-access-strategy.ts)
- [packages/core/src/config/settings-store/settings-store-types.ts](packages/core/src/config/settings-store/settings-store-types.ts)
- [packages/core/src/data-import/data-import.module.ts](packages/core/src/data-import/data-import.module.ts)
- [packages/core/src/entity/fulfillment/fulfillment.entity.ts](packages/core/src/entity/fulfillment/fulfillment.entity.ts)
- [packages/core/src/entity/register-custom-entity-fields.ts](packages/core/src/entity/register-custom-entity-fields.ts)
- [packages/core/src/i18n/i18n-error.ts](packages/core/src/i18n/i18n-error.ts)
- [packages/core/src/migrate.ts](packages/core/src/migrate.ts)
- [packages/core/src/plugin/dynamic-plugin-api.module.ts](packages/core/src/plugin/dynamic-plugin-api.module.ts)
- [packages/core/src/plugin/plugin-metadata.ts](packages/core/src/plugin/plugin-metadata.ts)
- [packages/core/src/plugin/plugin.module.ts](packages/core/src/plugin/plugin.module.ts)
- [packages/core/src/plugin/vendure-plugin.ts](packages/core/src/plugin/vendure-plugin.ts)
- [packages/core/src/service/helpers/settings-store/settings-store.service.ts](packages/core/src/service/helpers/settings-store/settings-store.service.ts)
- [packages/core/src/service/index.ts](packages/core/src/service/index.ts)
- [packages/core/src/service/service.module.ts](packages/core/src/service/service.module.ts)
- [packages/dev-server/test-plugins/dynamic-entities-plugin.ts](packages/dev-server/test-plugins/dynamic-entities-plugin.ts)

</details>



This document explains Vendure's GraphQL schema generation system, which transforms base GraphQL schema definitions through a 13-step pipeline to produce the final Admin and Shop API schemas. This process incorporates plugin extensions, custom fields, permissions, and type-safe TypeScript definitions.

For information about the GraphQL APIs themselves, see [Admin API](#3.2) and [Shop API](#3.3). For plugin development that extends schemas, see [Plugin Extension Points](#5.2).

---

## Purpose and Scope

Vendure's schema generation system serves two primary purposes:

1. **Schema Transformation**: Converting base GraphQL schema files into production schemas that include plugin extensions, custom fields, authentication types, error codes, and runtime configuration.
2. **Type Generation**: Producing type-safe TypeScript definitions for both server and client code using `@graphql-codegen`.

The system maintains two separate API schemas:
- **Admin API**: Full CRUD operations with permission checks.
- **Shop API**: Customer-facing, filtered operations with automatic visibility logic.

The core logic for this orchestration resides in `getFinalVendureSchema` which coordinates the various transformation steps.

**Sources:** [packages/core/src/api/config/configure-graphql-module.ts:127-134](), [packages/core/src/api/config/get-final-vendure-schema.ts:1-20]()

---

## Architecture Overview

The following diagram maps the logical flow of schema generation to the specific code entities responsible for the transformation.

### Schema Generation Logic Map
```mermaid
graph TB
    subgraph "Input Space"
        BaseFiles["Base .graphql files"]
        Plugins["VendurePlugin Metadata"]
        CFields["CustomFields Config"]
    end
    
    subgraph "Code Entity Space (Transformation)"
        GFVS["getFinalVendureSchema()"]
        AGCF["addGraphQLCustomFields()"]
        GLO["generateListOptions()"]
        GR["generateResolvers()"]
    end
    
    subgraph "Output Space"
        AdminGQL["Admin GraphQL Schema"]
        ShopGQL["Shop GraphQL Schema"]
        TSGen["@graphql-codegen Output"]
    end
    
    BaseFiles --> GFVS
    Plugins --> GFVS
    CFields --> AGCF
    
    GFVS --> AGCF
    GFVS --> GLO
    
    AGCF --> AdminGQL
    AGCF --> ShopGQL
    
    AdminGQL --> GR
    ShopGQL --> GR
    
    AdminGQL --> TSGen
```
**Sources:** [packages/core/src/api/config/get-final-vendure-schema.ts:1-20](), [packages/core/src/api/config/graphql-custom-fields.ts:28-32](), [packages/core/src/api/config/configure-graphql-module.ts:75-81]()

---

## The 13-Step Transformation Pipeline

The schema generation pipeline processes base schemas through sequential steps to produce the final runtime schemas. This is primarily handled within the `getFinalVendureSchema` function.

### Step 1: Plugin Schema Extensions
Plugins can extend schemas by providing `adminApiExtensions` and `shopApiExtensions` in their metadata. These extensions are merged into the base schema using `extendSchema`.

**Sources:** [packages/core/src/plugin/vendure-plugin.ts:80-110](), [packages/core/src/api/config/get-final-vendure-schema.ts:1-20]()

### Step 2: Generate List Options
For every entity type that has a corresponding list type (e.g., `ProductList`), the pipeline generates filter, sort, and pagination input types automatically via `generateListOptions`.

**Sources:** [packages/core/src/api/config/get-final-vendure-schema.ts:1-20]()

### Step 3: Add GraphQL Custom Fields
Custom fields configured in `VendureConfig` are added to their respective entity types. The function `addGraphQLCustomFields` generates GraphQL field definitions, input types, and custom field configuration types.

**Implementation Detail:**
- It iterates through `customFieldsConfig` retrieved via `getCustomFieldsConfigWithoutInterfaces`.
- It distinguishes between `publicOnly` (Shop API) and internal fields.
- It generates specific types for `struct` custom fields using `getStructTypeName`.

**Sources:** [packages/core/src/api/config/graphql-custom-fields.ts:28-52](), [packages/core/src/api/config/graphql-custom-fields.ts:107-113]()

### Steps 4-7: Entity-Specific Custom Fields
These steps handle custom fields for specific order-related entities that require special treatment or have unique requirements (e.g., `OrderLine`, `ShippingLine`, `Payment`, `OrderModification`).

**Sources:** [packages/core/src/api/config/get-final-vendure-schema.ts:1-20]()

### Step 8: Add Authentication Types
Generates GraphQL types for all configured `AuthenticationStrategy` instances, enabling multiple authentication methods.

**Sources:** [packages/core/src/api/config/get-final-vendure-schema.ts:1-20]()

### Step 9: Generate Error Code Enum
Analyzes error result types in the schema to extract error codes and combine them into a single `ErrorCode` enum.

**Sources:** [packages/core/src/api/config/get-final-vendure-schema.ts:1-20]()

### Step 10: Add Server Configuration
Adds a `serverConfig` query field to the Admin API exposing runtime configuration (like custom field definitions) to the UI.

**Sources:** [packages/core/src/api/resolvers/admin/global-settings.resolver.ts:1-20]()

### Step 11: Add Permissions Enum
Combines all permission values (core and plugin-defined) into a `Permission` enum.

**Sources:** [packages/core/src/api/middleware/auth-guard.ts:55-60]()

### Step 12: Add Active Order
For the Shop API, the pipeline adds the `activeOrder` query field.

**Sources:** [packages/core/src/api/config/get-final-vendure-schema.ts:1-20]()

### Step 13: Add Register Customer Custom Fields
Custom fields configured for the `Customer` entity are added to the registration input type in the Shop API.

**Sources:** [packages/core/src/api/config/get-final-vendure-schema.ts:1-20]()

---

## Custom Fields Integration

Custom fields are a core extension mechanism in Vendure. They are defined in the configuration and then projected into both the GraphQL Schema and the Database Schema.

### Custom Field Schema Mapping
The `addGraphQLCustomFields` function performs the mapping from `CustomFieldConfig` to GraphQL SDL.

| Custom Field Type | GraphQL Scalar/Type | Implementation Reference |
|-------------------|---------------------|--------------------------|
| `string` / `text` | `String` | [packages/core/src/api/config/graphql-custom-fields.ts:240-250]() |
| `int` | `Int` | [packages/core/src/api/config/graphql-custom-fields.ts:251-255]() |
| `float` | `Float` | [packages/core/src/api/config/graphql-custom-fields.ts:256-260]() |
| `boolean` | `Boolean` | [packages/core/src/api/config/graphql-custom-fields.ts:261-265]() |
| `datetime` | `DateTime` (Scalar) | [packages/core/src/api/config/graphql-custom-fields.ts:43-47]() |
| `relation` | Entity Name | [packages/core/src/api/config/graphql-custom-fields.ts:65-70]() |
| `struct` | Generated Type | [packages/core/src/api/config/graphql-custom-fields.ts:107-113]() |

### Database Projection
While the API schema is generated, the database schema must also be updated. This is handled by `registerCustomFieldsForEntity`, which uses TypeORM decorators dynamically.

```mermaid
graph LR
    subgraph "VendureConfig"
        CF_Config["CustomFieldConfig"]
    end
    
    subgraph "Schema Pipeline"
        AGCF["addGraphQLCustomFields"]
    end
    
    subgraph "Entity Registration"
        RCFE["registerCustomFieldsForEntity"]
    end
    
    CF_Config --> AGCF
    CF_Config --> RCFE
    
    AGCF --> GQL_Schema["GraphQL SDL"]
    RCFE --> DB_Schema["TypeORM Metadata / DB Columns"]
```
**Sources:** [packages/core/src/entity/register-custom-entity-fields.ts:31-42](), [packages/core/src/api/config/graphql-custom-fields.ts:28-32]()

---

## Type Generation and Codegen

Vendure uses `@graphql-codegen` to ensure that the TypeScript types used in the core and by developers match the generated schema.

### Code Generation Workflow
1. **Schema Generation**: `configureGraphQLModule` calls `buildSchemaForApi`.
2. **Schema Printing**: The resulting `GraphQLSchema` is printed to a string using `printSchema`.
3. **Codegen**: This schema is used as the source for generating types in `packages/common/lib/generated-types.ts`.

**Sources:** [packages/core/src/api/config/configure-graphql-module.ts:75-81](), [packages/core/src/api/config/configure-graphql-module.ts:102-102]()

### Runtime Resolvers
The `generateResolvers` function is responsible for creating NestJS-compatible resolvers for the dynamically added fields (like `customFields` and `relation` custom fields).

**Sources:** [packages/core/src/api/config/configure-graphql-module.ts:76-81](), [packages/core/src/api/config/generate-resolvers.ts:1-20]()

---

## Validation and Constraints

The schema generation pipeline includes validation steps to ensure consistency:

- **Relation Validation**: `addGraphQLCustomFields` checks if the target entity of a `relation` type custom field exists in the schema. If it's missing from the Shop API, it suggests setting `public: false`.
- **Field Conflicts**: It warns if an entity already has a `customFields` field defined manually.
- **Pattern/Range Validation**: Custom field configurations like `pattern`, `min`, and `max` are enforced at the API level during mutation execution, though they are not currently represented as GraphQL constraints.

**Sources:** [packages/core/src/api/config/graphql-custom-fields.ts:54-59](), [packages/core/src/api/config/graphql-custom-fields.ts:65-82](), [packages/core/e2e/custom-fields.e2e-spec.ts:47-50]()

---

# Page: Admin API

# Admin API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/reference/typescript-api/entities/administrator.mdx](docs/docs/reference/typescript-api/entities/administrator.mdx)
- [packages/admin-ui/src/lib/core/src/common/generated-types.ts](packages/admin-ui/src/lib/core/src/common/generated-types.ts)
- [packages/common/src/generated-shop-types.ts](packages/common/src/generated-shop-types.ts)
- [packages/common/src/generated-types.ts](packages/common/src/generated-types.ts)
- [packages/core/e2e/administrator.e2e-spec.ts](packages/core/e2e/administrator.e2e-spec.ts)
- [packages/core/e2e/auth.e2e-spec.ts](packages/core/e2e/auth.e2e-spec.ts)
- [packages/core/e2e/channel.e2e-spec.ts](packages/core/e2e/channel.e2e-spec.ts)
- [packages/core/e2e/facet.e2e-spec.ts](packages/core/e2e/facet.e2e-spec.ts)
- [packages/core/e2e/graphql/generated-e2e-admin-types.ts](packages/core/e2e/graphql/generated-e2e-admin-types.ts)
- [packages/core/e2e/role.e2e-spec.ts](packages/core/e2e/role.e2e-spec.ts)
- [packages/core/src/api/resolvers/admin/facet.resolver.ts](packages/core/src/api/resolvers/admin/facet.resolver.ts)
- [packages/core/src/api/schema/admin-api/facet.api.graphql](packages/core/src/api/schema/admin-api/facet.api.graphql)
- [packages/core/src/common/self-refreshing-cache.spec.ts](packages/core/src/common/self-refreshing-cache.spec.ts)
- [packages/core/src/common/self-refreshing-cache.ts](packages/core/src/common/self-refreshing-cache.ts)
- [packages/core/src/entity/administrator/administrator.entity.ts](packages/core/src/entity/administrator/administrator.entity.ts)
- [packages/core/src/service/services/administrator.service.ts](packages/core/src/service/services/administrator.service.ts)
- [packages/core/src/service/services/channel.service.ts](packages/core/src/service/services/channel.service.ts)
- [packages/core/src/service/services/country.service.ts](packages/core/src/service/services/country.service.ts)
- [packages/core/src/service/services/facet-value.service.ts](packages/core/src/service/services/facet-value.service.ts)
- [packages/core/src/service/services/facet.service.ts](packages/core/src/service/services/facet.service.ts)
- [packages/core/src/service/services/role.service.ts](packages/core/src/service/services/role.service.ts)
- [packages/core/src/service/services/zone.service.ts](packages/core/src/service/services/zone.service.ts)
- [schema-admin.json](schema-admin.json)
- [schema-shop.json](schema-shop.json)

</details>



## Purpose and Scope

The Admin API is Vendure's GraphQL interface for administrative operations, providing full Create, Read, Update, and Delete (CRUD) capabilities for managing an e-commerce system. This API is designed for use by administrators and staff members with appropriate permissions, exposing approximately 200 operations for comprehensive system management.

For information about how the Admin API schema is generated through the 13-step transformation pipeline, see [Schema Generation](#3.1). For the customer-facing API with restricted access, see [Shop API](#3.3). For details on TypeScript type generation from the GraphQL schema, see [Type Generation](#3.4).

**Sources:** [schema-admin.json:1-10]()

---

## API Architecture Overview

```mermaid
graph TB
    subgraph "Admin API Entry Points"
        QueryRoot["Query<br/>(~100 query operations)"]
        MutationRoot["Mutation<br/>(~100 mutation operations)"]
    end
    
    subgraph "Core Query Categories"
        CatalogQueries["Catalog Queries<br/>products, productVariants,<br/>collections, facets"]
        OrderQueries["Order Queries<br/>orders, order,<br/>eligibleShippingMethods"]
        CustomerQueries["Customer Queries<br/>customers, customer,<br/>customerGroups"]
        AdminQueries["Admin Queries<br/>administrators, roles,<br/>activeAdministrator"]
        SystemQueries["System Queries<br/>globalSettings, channels,<br/>jobQueues, metricSummary"]
    end
    
    subgraph "Core Mutation Categories"
        CatalogMutations["Catalog Mutations<br/>createProduct, updateProduct,<br/>deleteProduct, assignProductsToChannel"]
        OrderMutations["Order Mutations<br/>addItemToDraftOrder,<br/>transitionOrderToState,<br/>addFulfillmentToOrder"]
        CustomerMutations["Customer Mutations<br/>createCustomer, updateCustomer,<br/>addNoteToCustomer"]
        AdminMutations["Admin Mutations<br/>createAdministrator,<br/>updateAdministrator,<br/>assignRoleToAdministrator"]
        SystemMutations["System Mutations<br/>updateGlobalSettings,<br/>createChannel, login, logout"]
    end
    
    subgraph "Permission Layer"
        AllowDecorator["@Allow Decorator<br/>Permission checks"]
        PermissionEnum["Permission Enum<br/>~40 permission types"]
    end
    
    subgraph "Request Context"
        RequestContext["RequestContext<br/>User, Channel, Language"]
        AuthCheck["Authentication Check"]
        PermCheck["Permission Check"]
    end
    
    QueryRoot --> CatalogQueries
    QueryRoot --> OrderQueries
    QueryRoot --> CustomerQueries
    QueryRoot --> AdminQueries
    QueryRoot --> SystemQueries
    
    MutationRoot --> CatalogMutations
    MutationRoot --> OrderMutations
    MutationRoot --> CustomerMutations
    MutationRoot --> AdminMutations
    MutationRoot --> SystemMutations
    
    QueryRoot --> RequestContext
    MutationRoot --> RequestContext
    
    RequestContext --> AuthCheck
    AuthCheck --> PermCheck
    PermCheck --> AllowDecorator
    AllowDecorator --> PermissionEnum
```

**Admin API Request Flow**

The Admin API processes all requests through a `RequestContext` that carries authentication and channel information. Each resolver method is protected by the `@Allow` decorator which enforces permission requirements before executing operations.

**Sources:** [schema-admin.json:1-100](), [packages/common/src/generated-types.ts:1-50]()

---

## Authentication System

```mermaid
graph LR
    subgraph "Authentication Flow"
        LoginMutation["login Mutation<br/>Input: username, password, rememberMe"]
        AuthResult["AuthenticationResult<br/>Union: CurrentUser | InvalidCredentialsError"]
        CurrentUser["CurrentUser<br/>id, identifier, channels"]
        InvalidCreds["InvalidCredentialsError<br/>errorCode, message"]
    end
    
    subgraph "Session Management"
        SessionToken["Session Token<br/>(Cookie or Header)"]
        MeQuery["me Query<br/>Returns CurrentUser"]
        LogoutMutation["logout Mutation<br/>Clears session"]
    end
    
    subgraph "Administrator Entity"
        Administrator["Administrator<br/>id, emailAddress, user,<br/>firstName, lastName"]
        User["User<br/>id, identifier, roles"]
        Role["Role<br/>id, code, permissions"]
    end
    
    LoginMutation --> AuthResult
    AuthResult --> CurrentUser
    AuthResult --> InvalidCreds
    
    CurrentUser --> SessionToken
    SessionToken --> MeQuery
    MeQuery --> Administrator
    
    Administrator --> User
    User --> Role
    
    SessionToken --> LogoutMutation
```

**Admin Authentication Types**

| Type | Purpose | Fields |
|------|---------|--------|
| `AuthenticationInput` | Login credentials | `native.username`, `native.password` |
| `AuthenticationResult` | Login response | Union of `CurrentUser` or `InvalidCredentialsError` |
| `CurrentUser` | Authenticated user info | `id`, `identifier`, `channels` |
| `Administrator` | Admin user entity | `emailAddress`, `firstName`, `lastName`, `user` |

The authentication flow uses the `login` mutation which accepts `AuthenticationInput` and returns an `AuthenticationResult`. Upon successful authentication, a session token is established (typically via cookie), and subsequent requests include this token for authentication verification.

**Sources:** [schema-admin.json:1-50](), [packages/common/src/generated-types.ts:300-320](), [packages/core/e2e/graphql/generated-e2e-admin-types.ts:304-315]()

---

## Permission System

```mermaid
graph TB
    subgraph "Permission Enum Values"
        SuperAdmin["SuperAdmin<br/>(All permissions)"]
        
        CatalogPerms["Catalog Permissions<br/>CreateCatalog, ReadCatalog,<br/>UpdateCatalog, DeleteCatalog"]
        
        OrderPerms["Order Permissions<br/>CreateOrder, ReadOrder,<br/>UpdateOrder, DeleteOrder"]
        
        CustomerPerms["Customer Permissions<br/>CreateCustomer, ReadCustomer,<br/>UpdateCustomer, DeleteCustomer"]
        
        SettingsPerms["Settings Permissions<br/>CreateSettings, ReadSettings,<br/>UpdateSettings, DeleteSettings"]
        
        SystemPerms["System Permissions<br/>CreateSystem, ReadSystem,<br/>UpdateSystem, DeleteSystem"]
    end
    
    subgraph "Permission Assignment"
        Role["Role Entity<br/>code, description, permissions[]"]
        AdminUser["Administrator<br/>user.roles[]"]
    end
    
    subgraph "Permission Enforcement"
        AllowDec["@Allow Decorator<br/>On resolver methods"]
        PermCheck["Permission Check<br/>RequestContext.user.permissions"]
        ForbiddenError["ForbiddenError<br/>If insufficient permissions"]
    end
    
    Role --> AdminUser
    AdminUser --> PermCheck
    AllowDec --> PermCheck
    PermCheck --> ForbiddenError
    
    SuperAdmin -.implies.-> CatalogPerms
    SuperAdmin -.implies.-> OrderPerms
    SuperAdmin -.implies.-> CustomerPerms
    SuperAdmin -.implies.-> SettingsPerms
    SuperAdmin -.implies.-> SystemPerms
```

**Permission Enumeration**

The `Permission` enum defines granular access controls across different areas of the system:

| Permission Category | Permissions | Applied To |
|---------------------|-------------|------------|
| **Catalog** | `CreateCatalog`, `ReadCatalog`, `UpdateCatalog`, `DeleteCatalog` | Products, Collections, Facets, Assets |
| **Order** | `CreateOrder`, `ReadOrder`, `UpdateOrder`, `DeleteOrder` | Orders, Fulfillments, Payments, Refunds |
| **Customer** | `CreateCustomer`, `ReadCustomer`, `UpdateCustomer`, `DeleteCustomer` | Customers, Customer Groups, Addresses |
| **Promotion** | `CreatePromotion`, `ReadPromotion`, `UpdatePromotion`, `DeletePromotion` | Promotions, Coupons |
| **Settings** | `CreateSettings`, `ReadSettings`, `UpdateSettings`, `DeleteSettings` | Channels, Countries, Tax Rates, Zones |
| **Administrator** | `CreateAdministrator`, `ReadAdministrator`, `UpdateAdministrator`, `DeleteAdministrator` | Administrators, Roles |
| **System** | `CreateSystem`, `ReadSystem`, `UpdateSystem`, `DeleteSystem` | Global Settings, Server Configuration |
| **Special** | `Authenticated`, `Public`, `Owner`, `SuperAdmin` | Access modifiers |

The `@Allow` decorator is applied at the resolver level to enforce these permissions. For example, a mutation to create a product would require `CreateCatalog` permission.

**Sources:** [packages/common/src/generated-types.ts:7000-7100](), [schema-admin.json:1-50]()

---

## Query Operations

### Catalog Queries

```mermaid
graph LR
    subgraph "Product Queries"
        Products["products(options)<br/>Returns: ProductList"]
        Product["product(id, slug)<br/>Returns: Product"]
        ProductVariants["productVariants(options, productId)<br/>Returns: ProductVariantList"]
        ProductVariant["productVariant(id)<br/>Returns: ProductVariant"]
    end
    
    subgraph "Collection Queries"
        Collections["collections(options)<br/>Returns: CollectionList"]
        Collection["collection(id, slug)<br/>Returns: Collection"]
        PreviewCollectionVariants["previewCollectionVariants(input, options)<br/>Returns: ProductVariantList"]
        CollectionFilters["collectionFilters()<br/>Returns: ConfigurableOperationDefinition[]"]
    end
    
    subgraph "Facet Queries"
        Facets["facets(options)<br/>Returns: FacetList"]
        Facet["facet(id)<br/>Returns: Facet"]
        FacetValues["facetValues(options)<br/>Returns: FacetValueList"]
        FacetValue["facetValue(id)<br/>Returns: FacetValue"]
    end
    
    subgraph "Asset Queries"
        Assets["assets(options)<br/>Returns: AssetList"]
        Asset["asset(id)<br/>Returns: Asset"]
        Tags["tags(options)<br/>Returns: TagList"]
        Tag["tag(id)<br/>Returns: Tag"]
    end
    
    subgraph "Options"
        ListOptions["ListOptions<br/>filter, sort, skip, take"]
        FilterParameter["FilterParameter<br/>field-specific operators"]
        SortParameter["SortParameter<br/>field: ASC/DESC"]
    end
    
    Products --> ListOptions
    Collections --> ListOptions
    Facets --> ListOptions
    Assets --> ListOptions
    
    ListOptions --> FilterParameter
    ListOptions --> SortParameter
```

**Catalog Query Operations**

| Query | Input | Output | Permission | Description |
|-------|-------|--------|------------|-------------|
| `products` | `ProductListOptions` | `ProductList` | `ReadCatalog` | List all products with filtering, sorting, pagination |
| `product` | `id` or `slug` | `Product` | `ReadCatalog` | Get single product by ID or slug |
| `productVariants` | `ProductVariantListOptions`, `productId?` | `ProductVariantList` | `ReadCatalog` | List product variants, optionally filtered by product |
| `productVariant` | `id` | `ProductVariant` | `ReadCatalog` | Get single product variant |
| `collections` | `CollectionListOptions` | `CollectionList` | `ReadCatalog` | List all collections |
| `collection` | `id` or `slug` | `Collection` | `ReadCatalog` | Get single collection |
| `facets` | `FacetListOptions` | `FacetList` | `ReadCatalog` | List all facets |
| `facet` | `id` | `Facet` | `ReadCatalog` | Get single facet |
| `assets` | `AssetListOptions` | `AssetList` | `ReadCatalog` | List all assets |
| `asset` | `id` | `Asset` | `ReadCatalog` | Get single asset |

**List Options Pattern**

All list queries accept options for filtering, sorting, and pagination:
- `filter`: Field-specific filters using operators like `eq`, `contains`, `gt`, `lt`, `between`
- `filterOperator`: Combine multiple filters with `AND` or `OR`
- `sort`: Sort by one or more fields in ascending or descending order
- `skip`: Offset for pagination
- `take`: Limit for pagination

**Sources:** [schema-admin.json:1-200](), [packages/common/src/generated-types.ts:200-500]()

---

### Order Queries

```mermaid
graph LR
    subgraph "Order Queries"
        Orders["orders(options)<br/>Returns: OrderList"]
        Order["order(id)<br/>Returns: Order"]
        EligibleShipping["eligibleShippingMethodsForDraftOrder(orderId)<br/>Returns: ShippingMethodQuote[]"]
    end
    
    subgraph "Order Entity Structure"
        OrderEntity["Order<br/>code, state, total, subTotal,<br/>shipping, lines[], payments[],<br/>fulfillments[], customer"]
        OrderLine["OrderLine<br/>productVariant, quantity,<br/>unitPrice, linePrice,<br/>discounts, taxLines"]
        Payment["Payment<br/>method, amount, state,<br/>transactionId, metadata"]
        Fulfillment["Fulfillment<br/>state, method, trackingCode,<br/>lines[]"]
    end
    
    subgraph "Order State Machine"
        OrderState["OrderState Enum<br/>Created, AddingItems, ArrangingPayment,<br/>PaymentAuthorized, PaymentSettled,<br/>PartiallyShipped, Shipped,<br/>PartiallyDelivered, Delivered,<br/>Modifying, Cancelled"]
    end
    
    Orders --> OrderEntity
    Order --> OrderEntity
    
    OrderEntity --> OrderLine
    OrderEntity --> Payment
    OrderEntity --> Fulfillment
    OrderEntity --> OrderState
```

**Order Query Operations**

| Query | Input | Output | Permission | Description |
|-------|-------|--------|------------|-------------|
| `orders` | `OrderListOptions` | `OrderList` | `ReadOrder` | List all orders with filtering and sorting |
| `order` | `id` | `Order` | `ReadOrder` | Get single order by ID |
| `eligibleShippingMethodsForDraftOrder` | `orderId` | `ShippingMethodQuote[]` | `ReadOrder` | Get available shipping methods for draft order |

**Order Filtering**

The `OrderFilterParameter` supports filtering by:
- `code`, `state`, `active`, `totalWithTax`
- `customerLastName`, `transactionId`
- Date ranges: `orderPlacedAt`, `createdAt`, `updatedAt`
- Aggregate fields: `totalQuantity`

**Sources:** [schema-admin.json:1-200](), [packages/common/src/generated-types.ts:5000-5500]()

---

### Customer and Administrator Queries

```mermaid
graph LR
    subgraph "Customer Queries"
        Customers["customers(options)<br/>Returns: CustomerList"]
        Customer["customer(id)<br/>Returns: Customer"]
        CustomerGroups["customerGroups(options)<br/>Returns: CustomerGroupList"]
        CustomerGroup["customerGroup(id)<br/>Returns: CustomerGroup"]
    end
    
    subgraph "Administrator Queries"
        Administrators["administrators(options)<br/>Returns: AdministratorList"]
        Administrator["administrator(id)<br/>Returns: Administrator"]
        ActiveAdministrator["activeAdministrator()<br/>Returns: Administrator"]
        Roles["roles(options)<br/>Returns: RoleList"]
        Role["role(id)<br/>Returns: Role"]
    end
    
    subgraph "Current User Query"
        Me["me()<br/>Returns: CurrentUser"]
        CurrentUserType["CurrentUser<br/>id, identifier, channels"]
    end
    
    Me --> CurrentUserType
```

**Customer Query Operations**

| Query | Input | Output | Permission | Description |
|-------|-------|--------|------------|-------------|
| `customers` | `CustomerListOptions` | `CustomerList` | `ReadCustomer` | List all customers |
| `customer` | `id` | `Customer` | `ReadCustomer` | Get single customer |
| `customerGroups` | `CustomerGroupListOptions` | `CustomerGroupList` | `ReadCustomer` | List customer groups |
| `customerGroup` | `id` | `CustomerGroup` | `ReadCustomer` | Get single customer group |

**Administrator Query Operations**

| Query | Input | Output | Permission | Description |
|-------|-------|--------|------------|-------------|
| `administrators` | `AdministratorListOptions` | `AdministratorList` | `ReadAdministrator` | List all administrators |
| `administrator` | `id` | `Administrator` | `ReadAdministrator` | Get single administrator |
| `activeAdministrator` | - | `Administrator` | `Authenticated` | Get currently logged-in administrator |
| `roles` | `RoleListOptions` | `RoleList` | `ReadAdministrator` | List all roles |
| `role` | `id` | `Role` | `ReadAdministrator` | Get single role |
| `me` | - | `CurrentUser` | `Authenticated` | Get current user information |

**Sources:** [schema-admin.json:1-200](), [packages/common/src/generated-types.ts:1000-1500]()

---

### System and Configuration Queries

```mermaid
graph TB
    subgraph "Channel Queries"
        Channels["channels(options)<br/>Returns: ChannelList"]
        Channel["channel(id)<br/>Returns: Channel"]
        ActiveChannel["activeChannel()<br/>Returns: Channel"]
    end
    
    subgraph "Settings Queries"
        GlobalSettings["globalSettings()<br/>Returns: GlobalSettings"]
        Countries["countries(options)<br/>Returns: CountryList"]
        Country["country(id)<br/>Returns: Country"]
        TaxRates["taxRates(options)<br/>Returns: TaxRateList"]
        TaxCategories["taxCategories(options)<br/>Returns: TaxCategoryList"]
        Zones["zones(options)<br/>Returns: ZoneList"]
    end
    
    subgraph "Job Queue Queries"
        Jobs["jobs(options)<br/>Returns: JobList"]
        Job["job(jobId)<br/>Returns: Job"]
        JobsById["jobsById(jobIds[])<br/>Returns: Job[]"]
        JobQueues["jobQueues()<br/>Returns: JobQueue[]"]
        JobBufferSize["jobBufferSize(bufferIds[])<br/>Returns: JobBufferSize[]"]
    end
    
    subgraph "Payment & Shipping Queries"
        PaymentMethods["paymentMethods(options)<br/>Returns: PaymentMethodList"]
        PaymentMethod["paymentMethod(id)<br/>Returns: PaymentMethod"]
        ShippingMethods["shippingMethods(options)<br/>Returns: ShippingMethodList"]
        ShippingMethod["shippingMethod(id)<br/>Returns: ShippingMethod"]
    end
    
    subgraph "Stock Queries"
        StockLocations["stockLocations(options)<br/>Returns: StockLocationList"]
        StockLocation["stockLocation(id)<br/>Returns: StockLocation"]
    end
    
    subgraph "Metrics Query"
        MetricSummary["metricSummary(input)<br/>Returns: MetricSummary[]"]
    end
```

**System Query Operations**

| Query | Input | Output | Permission | Description |
|-------|-------|--------|------------|-------------|
| `globalSettings` | - | `GlobalSettings` | `ReadSettings` | Get global configuration settings |
| `channels` | `ChannelListOptions` | `ChannelList` | `ReadSettings` | List all channels |
| `channel` | `id` | `Channel` | `ReadSettings` | Get single channel |
| `activeChannel` | - | `Channel` | `Authenticated` | Get currently active channel |
| `paymentMethods` | `PaymentMethodListOptions` | `PaymentMethodList` | `ReadSettings` | List payment methods |
| `shippingMethods` | `ShippingMethodListOptions` | `ShippingMethodList` | `ReadSettings` | List shipping methods |
| `taxRates` | `TaxRateListOptions` | `TaxRateList` | `ReadSettings` | List tax rates |
| `taxCategories` | `TaxCategoryListOptions` | `TaxCategoryList` | `ReadSettings` | List tax categories |
| `zones` | `ZoneListOptions` | `ZoneList` | `ReadSettings` | List zones (tax/shipping regions) |
| `countries` | `CountryListOptions` | `CountryList` | `ReadSettings` | List countries |
| `stockLocations` | `StockLocationListOptions` | `StockLocationList` | `ReadSettings` | List stock/warehouse locations |

**Job Queue Queries**

| Query | Input | Output | Permission | Description |
|-------|-------|--------|------------|-------------|
| `jobs` | `JobListOptions` | `JobList` | `ReadSystem` | List background jobs |
| `job` | `jobId` | `Job` | `ReadSystem` | Get single job status |
| `jobsById` | `jobIds[]` | `Job[]` | `ReadSystem` | Get multiple jobs by ID |
| `jobQueues` | - | `JobQueue[]` | `ReadSystem` | List all job queues |
| `jobBufferSize` | `bufferIds[]` | `JobBufferSize[]` | `ReadSystem` | Get buffered job counts |

**Metrics Query**

| Query | Input | Output | Permission | Description |
|-------|-------|--------|------------|-------------|
| `metricSummary` | `MetricSummaryInput` | `MetricSummary[]` | `ReadSystem` | Get sales/order metrics for time intervals |

**Sources:** [schema-admin.json:1-200](), [packages/common/src/generated-types.ts:2000-3000]()

---

## Mutation Operations

### Catalog Mutations

```mermaid
graph TB
    subgraph "Product Mutations"
        CreateProduct["createProduct(input)<br/>Returns: Product"]
        UpdateProduct["updateProduct(input)<br/>Returns: Product"]
        UpdateProducts["updateProducts(input[])<br/>Returns: Product[]"]
        DeleteProduct["deleteProduct(id)<br/>Returns: DeletionResponse"]
        DeleteProducts["deleteProducts(ids[])<br/>Returns: DeletionResponse[]"]
        
        CreateProductVariants["createProductVariants(input[])<br/>Returns: ProductVariant[]"]
        UpdateProductVariants["updateProductVariants(input[])<br/>Returns: ProductVariant[]"]
        DeleteProductVariant["deleteProductVariant(id)<br/>Returns: DeletionResponse"]
        DeleteProductVariants["deleteProductVariants(ids[])<br/>Returns: DeletionResponse[]"]
    end
    
    subgraph "Collection Mutations"
        CreateCollection["createCollection(input)<br/>Returns: Collection"]
        UpdateCollection["updateCollection(input)<br/>Returns: Collection"]
        DeleteCollection["deleteCollection(id)<br/>Returns: DeletionResponse"]
        DeleteCollections["deleteCollections(ids[])<br/>Returns: DeletionResponse[]"]
        MoveCollection["moveCollection(input)<br/>Returns: Collection"]
    end
    
    subgraph "Asset Mutations"
        CreateAssets["createAssets(input[])<br/>Returns: CreateAssetResult[]"]
        UpdateAsset["updateAsset(input)<br/>Returns: Asset"]
        DeleteAsset["deleteAsset(input)<br/>Returns: DeletionResponse"]
        DeleteAssets["deleteAssets(input)<br/>Returns: DeletionResponse[]"]
        AssignAssetsToChannel["assignAssetsToChannel(input)<br/>Returns: Asset[]"]
    end
    
    subgraph "Channel Assignment"
        AssignProductsToChannel["assignProductsToChannel(input)<br/>Returns: Product[]"]
        RemoveProductsFromChannel["removeProductsFromChannel(input)<br/>Returns: Product[]"]
        AssignProductVariantsToChannel["assignProductVariantsToChannel(input)<br/>Returns: ProductVariant[]"]
        RemoveProductVariantsFromChannel["removeProductVariantsFromChannel(input)<br/>Returns: ProductVariant[]"]
        AssignCollectionsToChannel["assignCollectionsToChannel(input)<br/>Returns: Collection[]"]
        RemoveCollectionsFromChannel["removeCollectionsFromChannel(input)<br/>Returns: Collection[]"]
        AssignFacetsToChannel["assignFacetsToChannel(input)<br/>Returns: Facet[]"]
        RemoveFacetsFromChannel["removeFacetsFromChannel(input)<br/>Returns: RemoveFacetFromChannelResult[]"]
    end
```

**Product Mutation Operations**

| Mutation | Input | Output | Permission | Description |
|----------|-------|--------|------------|-------------|
| `createProduct` | `CreateProductInput` | `Product` | `CreateCatalog` | Create new product |
| `updateProduct` | `UpdateProductInput` | `Product` | `UpdateCatalog` | Update existing product |
| `updateProducts` | `UpdateProductInput[]` | `Product[]` | `UpdateCatalog` | Batch update products |
| `deleteProduct` | `id` | `DeletionResponse` | `DeleteCatalog` | Delete single product |
| `deleteProducts` | `ids[]` | `DeletionResponse[]` | `DeleteCatalog` | Batch delete products |
| `createProductVariants` | `CreateProductVariantInput[]` | `ProductVariant[]` | `CreateCatalog` | Create variants for product |
| `updateProductVariants` | `UpdateProductVariantInput[]` | `ProductVariant[]` | `UpdateCatalog` | Update product variants |
| `deleteProductVariant` | `id` | `DeletionResponse` | `DeleteCatalog` | Delete single variant |
| `deleteProductVariants` | `ids[]` | `DeletionResponse[]` | `DeleteCatalog` | Batch delete variants |

**Collection Mutation Operations**

| Mutation | Input | Output | Permission | Description |
|----------|-------|--------|------------|-------------|
| `createCollection` | `CreateCollectionInput` | `Collection` | `CreateCatalog` | Create new collection |
| `updateCollection` | `UpdateCollectionInput` | `Collection` | `UpdateCatalog` | Update existing collection |
| `deleteCollection` | `id` | `DeletionResponse` | `DeleteCatalog` | Delete single collection |
| `deleteCollections` | `ids[]` | `DeletionResponse[]` | `DeleteCatalog` | Batch delete collections |
| `moveCollection` | `MoveCollectionInput` | `Collection` | `UpdateCatalog` | Change collection hierarchy position |

**Asset Mutation Operations**

| Mutation | Input | Output | Permission | Description |
|----------|-------|--------|------------|-------------|
| `createAssets` | `CreateAssetInput[]` | `CreateAssetResult[]` | `CreateCatalog` | Upload multiple assets |
| `updateAsset` | `UpdateAssetInput` | `Asset` | `UpdateCatalog` | Update asset metadata |
| `deleteAsset` | `DeleteAssetInput` | `DeletionResponse` | `DeleteCatalog` | Delete single asset |
| `deleteAssets` | `DeleteAssetsInput` | `DeletionResponse` | `DeleteCatalog` | Batch delete assets |

**Channel Assignment Mutations**

| Mutation | Input | Output | Permission | Description |
|----------|-------|--------|------------|-------------|
| `assignProductsToChannel` | `AssignProductsToChannelInput` | `Product[]` | `UpdateCatalog` | Assign products to channel |
| `removeProductsFromChannel` | `RemoveProductsFromChannelInput` | `Product[]` | `UpdateCatalog` | Remove products from channel |
| `assignProductVariantsToChannel` | `AssignProductVariantsToChannelInput` | `ProductVariant[]` | `UpdateCatalog` | Assign variants to channel |
| `removeProductVariantsFromChannel` | `RemoveProductVariantsFromChannelInput` | `ProductVariant[]` | `UpdateCatalog` | Remove variants from channel |
| `assignCollectionsToChannel` | `AssignCollectionsToChannelInput` | `Collection[]` | `UpdateCatalog` | Assign collections to channel |
| `removeCollectionsFromChannel` | `RemoveCollectionsFromChannelInput` | `Collection[]` | `UpdateCatalog` | Remove collections from channel |
| `assignFacetsToChannel` | `AssignFacetsToChannelInput` | `Facet[]` | `UpdateCatalog` | Assign facets to channel |
| `removeFacetsFromChannel` | `RemoveFacetsFromChannelInput` | `RemoveFacetFromChannelResult[]` | `UpdateCatalog` | Remove facets from channel |

**Sources:** [schema-admin.json:1-500](), [packages/common/src/generated-types.ts:10000-12000](), [packages/core/e2e/facet.e2e-spec.ts:15-38](), [packages/core/src/service/services/facet.service.ts:48-59]()

---

### Order Mutations

```mermaid
graph TB
    subgraph "Draft Order Mutations"
        CreateDraftOrder["createDraftOrder()<br/>Returns: Order"]
        AddItemToDraftOrder["addItemToDraftOrder(orderId, input)<br/>Returns: UpdateOrderItemsResult"]
        AdjustDraftOrderLine["adjustDraftOrderLine(orderId, input)<br/>Returns: UpdateOrderItemsResult"]
        RemoveDraftOrderLine["removeDraftOrderLine(orderId, orderLineId)<br/>Returns: RemoveOrderItemsResult"]
        SetDraftOrderShippingAddress["setDraftOrderShippingAddress(orderId, input)<br/>Returns: Order"]
        SetDraftOrderBillingAddress["setDraftOrderBillingAddress(orderId, input)<br/>Returns: Order"]
        SetDraftOrderCustomFields["setDraftOrderCustomFields(orderId, input)<br/>Returns: Order"]
        ApplyCouponCodeToDraftOrder["applyCouponCodeToDraftOrder(orderId, couponCode)<br/>Returns: ApplyCouponCodeResult"]
        RemoveCouponCodeFromDraftOrder["removeCouponCodeFromDraftOrder(orderId, couponCode)<br/>Returns: Order"]
        SetDraftOrderShippingMethod["setDraftOrderShippingMethod(orderId, shippingMethodId)<br/>Returns: SetOrderShippingMethodResult"]
    end
    
    subgraph "Order State Transitions"
        TransitionOrderToState["transitionOrderToState(id, state)<br/>Returns: TransitionOrderToStateResult"]
        OrderStateEnum["OrderState Enum<br/>AddingItems → ArrangingPayment →<br/>PaymentAuthorized → PaymentSettled →<br/>Shipped → Delivered"]
    end
    
    subgraph "Payment Mutations"
        AddManualPaymentToOrder["addManualPaymentToOrder(input)<br/>Returns: AddManualPaymentToOrderResult"]
        TransitionPaymentToState["transitionPaymentToState(id, state)<br/>Returns: TransitionPaymentToStateResult"]
        SettlePayment["settlePayment(id)<br/>Returns: SettlePaymentResult"]
        CancelPayment["cancelPayment(id)<br/>Returns: CancelPaymentResult"]
    end
    
    subgraph "Fulfillment Mutations"
        AddFulfillmentToOrder["addFulfillmentToOrder(input)<br/>Returns: AddFulfillmentToOrderResult"]
        TransitionFulfillmentToState["transitionFulfillmentToState(id, state)<br/>Returns: TransitionFulfillmentToStateResult"]
        CancelOrder["cancelOrder(input)<br/>Returns: CancelOrderResult"]
    end
    
    subgraph "Refund Mutations"
        RefundOrder["refundOrder(input)<br/>Returns: RefundOrderResult"]
        SettleRefund["settleRefund(input)<br/>Returns: SettleRefundResult"]
        CancelRefund["cancelRefund(input)<br/>Returns: CancelRefundResult"]
    end
    
    subgraph "Order Modification"
        ModifyOrder["modifyOrder(input)<br/>Returns: ModifyOrderResult"]
        AddNoteToOrder["addNoteToOrder(input)<br/>Returns: Order"]
        UpdateOrderNote["updateOrderNote(input)<br/>Returns: HistoryEntry"]
        DeleteOrderNote["deleteOrderNote(id)<br/>Returns: DeletionResponse"]
    end
    
    TransitionOrderToState --> OrderStateEnum
```

**Draft Order Mutation Operations**

| Mutation | Input | Output | Permission | Description |
|----------|-------|--------|------------|-------------|
| `createDraftOrder` | - | `Order` | `CreateOrder` | Create empty draft order |
| `addItemToDraftOrder` | `orderId`, `AddItemToDraftOrderInput` | `UpdateOrderItemsResult` | `CreateOrder` | Add item to draft order |
| `adjustDraftOrderLine` | `orderId`, `AdjustDraftOrderLineInput` | `UpdateOrderItemsResult` | `UpdateOrder` | Adjust line quantity |
| `removeDraftOrderLine` | `orderId`, `orderLineId` | `RemoveOrderItemsResult` | `UpdateOrder` | Remove line from order |
| `setDraftOrderShippingAddress` | `orderId`, `CreateAddressInput` | `Order` | `UpdateOrder` | Set shipping address |
| `setDraftOrderBillingAddress` | `orderId`, `CreateAddressInput` | `Order` | `UpdateOrder` | Set billing address |
| `setDraftOrderCustomer` | `orderId`, `customerId` | `SetOrderCustomerResult` | `UpdateOrder` | Assign customer to order |
| `setDraftOrderShippingMethod` | `orderId`, `shippingMethodId` | `SetOrderShippingMethodResult` | `UpdateOrder` | Set shipping method |
| `applyCouponCodeToDraftOrder` | `orderId`, `couponCode` | `ApplyCouponCodeResult` | `UpdateOrder` | Apply coupon to order |

**Order State Transition Mutations**

| Mutation | Input | Output | Permission | Description |
|----------|-------|--------|------------|-------------|
| `transitionOrderToState` | `id`, `state` | `TransitionOrderToStateResult` | `UpdateOrder` | Move order to next state |
| `addManualPaymentToOrder` | `AddManualPaymentToOrderInput` | `AddManualPaymentToOrderResult` | `UpdateOrder` | Add manual payment (cash, check) |
| `transitionPaymentToState` | `id`, `state` | `TransitionPaymentToStateResult` | `UpdateOrder` | Transition payment state |
| `settlePayment` | `id` | `SettlePaymentResult` | `UpdateOrder` | Mark payment as settled |
| `cancelPayment` | `id` | `CancelPaymentResult` | `UpdateOrder` | Cancel payment |

**Fulfillment Mutations**

| Mutation | Input | Output | Permission | Description |
|----------|-------|--------|------------|-------------|
| `addFulfillmentToOrder` | `AddFulfillmentToOrderInput` | `AddFulfillmentToOrderResult` | `UpdateOrder` | Create fulfillment for order lines |
| `transitionFulfillmentToState` | `id`, `state` | `TransitionFulfillmentToStateResult` | `UpdateOrder` | Transition fulfillment state |
| `cancelOrder` | `CancelOrderInput` | `CancelOrderResult` | `UpdateOrder` | Cancel order/lines |

**Refund Mutations**

| Mutation | Input | Output | Permission | Description |
|----------|-------|--------|------------|-------------|
| `refundOrder` | `RefundOrderInput` | `RefundOrderResult` | `UpdateOrder` | Create refund for order |
| `settleRefund` | `SettleRefundInput` | `SettleRefundResult` | `UpdateOrder` | Mark refund as settled |
| `cancelRefund` | `CancelRefundInput` | `CancelRefundResult` | `UpdateOrder` | Cancel refund |

**Order Modification**

| Mutation | Input | Output | Permission | Description |
|----------|-------|--------|------------|-------------|
| `modifyOrder` | `ModifyOrderInput` | `ModifyOrderResult` | `UpdateOrder` | Modify settled order (add/remove items, adjust prices) |
| `addNoteToOrder` | `AddNoteToOrderInput` | `Order` | `UpdateOrder` | Add note to order history |
| `updateOrderNote` | `UpdateOrderNoteInput` | `HistoryEntry` | `UpdateOrder` | Update existing order note |
| `deleteOrderNote` | `id` | `DeletionResponse` | `UpdateOrder` | Delete order note |

**Sources:** [schema-admin.json:1-500](), [packages/common/src/generated-types.ts:15000-18000]()

---

### Customer and Administrator Mutations

```mermaid
graph LR
    subgraph "Customer Mutations"
        CreateCustomer["createCustomer(input, password)<br/>Returns: CreateCustomerResult"]
        UpdateCustomer["updateCustomer(input)<br/>Returns: Customer"]
        DeleteCustomer["deleteCustomer(id)<br/>Returns: DeletionResponse"]
        DeleteCustomers["deleteCustomers(ids[])<br/>Returns: DeletionResponse[]"]
        CreateCustomerAddress["createCustomerAddress(customerId, input)<br/>Returns: Address"]
        UpdateCustomerAddress["updateCustomerAddress(input)<br/>Returns: Address"]
        DeleteCustomerAddress["deleteCustomerAddress(id)<br/>Returns: Success"]
        AddNoteToCustomer["addNoteToCustomer(input)<br/>Returns: Customer"]
        UpdateCustomerNote["updateCustomerNote(input)<br/>Returns: HistoryEntry"]
        DeleteCustomerNote["deleteCustomerNote(id)<br/>Returns: DeletionResponse"]
    end
    
    subgraph "Customer Group Mutations"
        CreateCustomerGroup["createCustomerGroup(input)<br/>Returns: CustomerGroup"]
        UpdateCustomerGroup["updateCustomerGroup(input)<br/>Returns: CustomerGroup"]
        DeleteCustomerGroup["deleteCustomerGroup(id)<br/>Returns: DeletionResponse"]
        DeleteCustomerGroups["deleteCustomerGroups(ids[])<br/>Returns: DeletionResponse[]"]
        AddCustomersToGroup["addCustomersToGroup(groupId, customerIds[])<br/>Returns: CustomerGroup"]
        RemoveCustomersFromGroup["removeCustomersFromGroup(groupId, customerIds[])<br/>Returns: CustomerGroup"]
    end
    
    subgraph "Administrator Mutations"
        CreateAdministrator["createAdministrator(input)<br/>Returns: Administrator"]
        UpdateAdministrator["updateAdministrator(input)<br/>Returns: Administrator"]
        UpdateActiveAdministrator["updateActiveAdministrator(input)<br/>Returns: Administrator"]
        DeleteAdministrator["deleteAdministrator(id)<br/>Returns: DeletionResponse"]
        DeleteAdministrators["deleteAdministrators(ids[])<br/>Returns: DeletionResponse[]"]
        AssignRoleToAdministrator["assignRoleToAdministrator(administratorId, roleId)<br/>Returns: Administrator"]
    end
    
    subgraph "Role Mutations"
        CreateRole["createRole(input)<br/>Returns: Role"]
        UpdateRole["updateRole(input)<br/>Returns: Role"]
        DeleteRole["deleteRole(id)<br/>Returns: DeletionResponse"]
        DeleteRoles["deleteRoles(ids[])<br/>Returns: DeletionResponse[]"]
    end
```

**Customer Mutation Operations**

| Mutation | Input | Output | Permission | Description |
|----------|-------|--------|------------|-------------|
| `createCustomer` | `CreateCustomerInput`, `password` | `CreateCustomerResult` | `CreateCustomer` | Create new customer |
| `updateCustomer` | `UpdateCustomerInput` | `Customer` | `UpdateCustomer` | Update customer details |
| `deleteCustomer` | `id` | `DeletionResponse` | `DeleteCustomer` | Delete single customer |
| `deleteCustomers` | `ids[]` | `DeletionResponse[]` | `DeleteCustomer` | Batch delete customers |
| `createCustomerAddress` | `customerId`, `CreateAddressInput` | `Address` | `UpdateCustomer` | Add address to customer |
| `updateCustomerAddress` | `UpdateAddressInput` | `Address` | `UpdateCustomer` | Update customer address |
| `deleteCustomerAddress` | `id` | `Success` | `UpdateCustomer` | Delete customer address |
| `addNoteToCustomer` | `AddNoteToCustomerInput` | `Customer` | `UpdateCustomer` | Add note to customer history |
| `updateCustomerNote` | `UpdateCustomerNoteInput` | `HistoryEntry` | `UpdateCustomer` | Update customer note |
| `deleteCustomerNote` | `id` | `DeletionResponse` | `UpdateCustomer` | Delete customer note |

**Customer Group Mutation Operations**

| Mutation | Input | Output | Permission | Description |
|----------|-------|--------|------------|-------------|
| `createCustomerGroup` | `CreateCustomerGroupInput` | `CustomerGroup` | `CreateCustomer` | Create customer group |
| `updateCustomerGroup` | `UpdateCustomerGroupInput` | `CustomerGroup` | `UpdateCustomer` | Update customer group |
| `deleteCustomerGroup` | `id` | `DeletionResponse` | `DeleteCustomer` | Delete customer group |
| `deleteCustomerGroups` | `ids[]` | `DeletionResponse[]` | `DeleteCustomer` | Batch delete groups |
| `addCustomersToGroup` | `groupId`, `customerIds[]` | `CustomerGroup` | `UpdateCustomer` | Add customers to group |
| `removeCustomersFromGroup` | `groupId`, `customerIds[]` | `CustomerGroup` | `UpdateCustomer` | Remove customers from group |

**Administrator Mutation Operations**

| Mutation | Input | Output | Permission | Description |
|----------|-------|--------|------------|-------------|
| `createAdministrator` | `CreateAdministratorInput` | `Administrator` | `CreateAdministrator` | Create new administrator |
| `updateAdministrator` | `UpdateAdministratorInput` | `Administrator` | `UpdateAdministrator` | Update administrator |
| `updateActiveAdministrator` | `UpdateActiveAdministratorInput` | `Administrator` | `Authenticated` | Update own profile |
| `deleteAdministrator` | `id` | `DeletionResponse` | `DeleteAdministrator` | Delete administrator |
| `deleteAdministrators` | `ids[]` | `DeletionResponse[]` | `DeleteAdministrator` | Batch delete administrators |
| `assignRoleToAdministrator` | `administratorId`, `roleId` | `Administrator` | `UpdateAdministrator` | Assign role to administrator |

**Role Mutation Operations**

| Mutation | Input | Output | Permission | Description |
|----------|-------|--------|------------|-------------|
| `createRole` | `CreateRoleInput` | `Role` | `CreateAdministrator` | Create new role |
| `updateRole` | `UpdateRoleInput` | `Role` | `UpdateAdministrator` | Update role permissions |
| `deleteRole` | `id` | `DeletionResponse` | `DeleteAdministrator` | Delete role |
| `deleteRoles` | `ids[]` | `DeletionResponse[]` | `DeleteAdministrator` | Batch delete roles |

**Sources:** [schema-admin.json:1-500](), [packages/common/src/generated-types.ts:12000-15000](), [packages/core/src/service/services/administrator.service.ts:129-150](), [packages/core/src/service/services/role.service.ts:10-17]()

---

### System Configuration Mutations

```mermaid
graph TB
    subgraph "Global Settings"
        UpdateGlobalSettings["updateGlobalSettings(input)<br/>Returns: UpdateGlobalSettingsResult"]
    end
    
    subgraph "Channel Mutations"
        CreateChannel["createChannel(input)<br/>Returns: CreateChannelResult"]
        UpdateChannel["updateChannel(input)<br/>Returns: UpdateChannelResult"]
        DeleteChannel["deleteChannel(id)<br/>Returns: DeletionResponse"]
        DeleteChannels["deleteChannels(ids[])<br/>Returns: DeletionResponse[]"]
    end
    
    subgraph "Payment Method Mutations"
        CreatePaymentMethod["createPaymentMethod(input)<br/>Returns: PaymentMethod"]
        UpdatePaymentMethod["updatePaymentMethod(input)<br/>Returns: PaymentMethod"]
        DeletePaymentMethod["deletePaymentMethod(id, force)<br/>Returns: DeletionResponse"]
        DeletePaymentMethods["deletePaymentMethods(ids[], force)<br/>Returns: DeletionResponse[]"]
        AssignPaymentMethodsToChannel["assignPaymentMethodsToChannel(input)<br/>Returns: PaymentMethod[]"]
        RemovePaymentMethodsFromChannel["removePaymentMethodsFromChannel(input)<br/>Returns: PaymentMethod[]"]
    end
    
    subgraph "Shipping Method Mutations"
        CreateShippingMethod["createShippingMethod(input)<br/>Returns: ShippingMethod"]
        UpdateShippingMethod["updateShippingMethod(input)<br/>Returns: ShippingMethod"]
        DeleteShippingMethod["deleteShippingMethod(id)<br/>Returns: DeletionResponse"]
        DeleteShippingMethods["deleteShippingMethods(ids[])<br/>Returns: DeletionResponse[]"]
        AssignShippingMethodsToChannel["assignShippingMethodsToChannel(input)<br/>Returns: ShippingMethod[]"]
        RemoveShippingMethodsFromChannel["removeShippingMethodsFromChannel(input)<br/>Returns: ShippingMethod[]"]
    end
    
    subgraph "Tax Mutations"
        CreateTaxCategory["createTaxCategory(input)<br/>Returns: TaxCategory"]
        UpdateTaxCategory["updateTaxCategory(input)<br/>Returns: TaxCategory"]
        DeleteTaxCategory["deleteTaxCategory(id)<br/>Returns: DeletionResponse"]
        DeleteTaxCategories["deleteTaxCategories(ids[])<br/>Returns: DeletionResponse[]"]
        CreateTaxRate["createTaxRate(input)<br/>Returns: TaxRate"]
        UpdateTaxRate["updateTaxRate(input)<br/>Returns: TaxRate"]
        DeleteTaxRate["deleteTaxRate(id)<br/>Returns: DeletionResponse"]
        DeleteTaxRates["deleteTaxRates(ids[])<br/>Returns: DeletionResponse[]"]
    end
    
    subgraph "Zone and Country Mutations"
        CreateZone["createZone(input)<br/>Returns: Zone"]
        UpdateZone["updateZone(input)<br/>Returns: Zone"]
        DeleteZone["deleteZone(id)<br/>Returns: DeletionResponse"]
        DeleteZones["deleteZones(ids[])<br/>Returns: DeletionResponse[]"]
        AddMembersToZone["addMembersToZone(zoneId, memberIds[])<br/>Returns: Zone"]
        RemoveMembersFromZone["removeMembersFromZone(zoneId, memberIds[])<br/>Returns: Zone"]
        CreateCountry["createCountry(input)<br/>Returns: Country"]
        UpdateCountry["updateCountry(input)<br/>Returns: Country"]
        DeleteCountry["deleteCountry(id)<br/>Returns: DeletionResponse"]
        DeleteCountries["deleteCountries(ids[])<br/>Returns: DeletionResponse[]"]
    end
    
    subgraph "Stock Location Mutations"
        CreateStockLocation["createStockLocation(input)<br/>Returns: StockLocation"]
        UpdateStockLocation["updateStockLocation(input)<br/>Returns: StockLocation"]
        DeleteStockLocation["deleteStockLocation(input)<br/>Returns: DeletionResponse"]
        DeleteStockLocations["deleteStockLocations(input[])<br/>Returns: DeletionResponse[]"]
        AssignStockLocationsToChannel["assignStockLocationsToChannel(input)<br/>Returns: StockLocation[]"]
        RemoveStockLocationsFromChannel["removeStockLocationsFromChannel(input)<br/>Returns: StockLocation[]"]
    end
```

**Global Settings Mutations**

| Mutation | Input | Output | Permission | Description |
|----------|-------|--------|------------|-------------|
| `updateGlobalSettings` | `UpdateGlobalSettingsInput` | `UpdateGlobalSettingsResult` | `UpdateSettings` | Update global configuration |

**Channel Mutations**

| Mutation | Input | Output | Permission | Description |
|----------|-------|--------|------------|-------------|
| `createChannel` | `CreateChannelInput` | `CreateChannelResult` | `CreateSettings` | Create new channel |
| `updateChannel` | `UpdateChannelInput` | `UpdateChannelResult` | `UpdateSettings` | Update channel |
| `deleteChannel` | `id` | `DeletionResponse` | `DeleteSettings` | Delete channel |
| `deleteChannels` | `ids[]` | `DeletionResponse[]` | `DeleteSettings` | Batch delete channels |

**Payment Method Mutations**

| Mutation | Input | Output | Permission | Description |
|----------|-------|--------|------------|-------------|
| `createPaymentMethod` | `CreatePaymentMethodInput` | `PaymentMethod` | `CreateSettings` | Create payment method |
| `updatePaymentMethod` | `UpdatePaymentMethodInput` | `PaymentMethod` | `UpdateSettings` | Update payment method |
| `deletePaymentMethod` | `id`, `force` | `DeletionResponse` | `DeleteSettings` | Delete payment method |
| `assignPaymentMethodsToChannel` | `AssignPaymentMethodsToChannelInput` | `PaymentMethod[]` | `UpdateSettings` | Assign to channel |
| `removePaymentMethodsFromChannel` | `RemovePaymentMethodsFromChannelInput` | `PaymentMethod[]` | `UpdateSettings` | Remove from channel |

**Shipping Method Mutations**

| Mutation | Input | Output | Permission | Description |
|----------|-------|--------|------------|-------------|
| `createShippingMethod` | `CreateShippingMethodInput` | `ShippingMethod` | `CreateSettings` | Create shipping method |
| `updateShippingMethod` | `UpdateShippingMethodInput` | `ShippingMethod` | `UpdateSettings` | Update shipping method |
| `deleteShippingMethod` | `id` | `DeletionResponse` | `DeleteSettings` | Delete shipping method |
| `assignShippingMethodsToChannel` | `AssignShippingMethodsToChannelInput` | `ShippingMethod[]` | `UpdateSettings` | Assign to channel |
| `removeShippingMethodsFromChannel` | `RemoveShippingMethodsFromChannelInput` | `ShippingMethod[]` | `UpdateSettings` | Remove from channel |

**Tax Configuration Mutations**

| Mutation | Input | Output | Permission | Description |
|----------|-------|--------|------------|-------------|
| `createTaxCategory` | `CreateTaxCategoryInput` | `TaxCategory` | `CreateSettings` | Create tax category |
| `updateTaxCategory` | `UpdateTaxCategoryInput` | `TaxCategory` | `UpdateSettings` | Update tax category |
| `deleteTaxCategory` | `id` | `DeletionResponse` | `DeleteSettings` | Delete tax category |
| `createTaxRate` | `CreateTaxRateInput` | `TaxRate` | `CreateSettings` | Create tax rate |
| `updateTaxRate` | `UpdateTaxRateInput` | `TaxRate` | `UpdateSettings` | Update tax rate |
| `deleteTaxRate` | `id` | `DeletionResponse` | `DeleteSettings` | Delete tax rate |

**Zone and Country Mutations**

| Mutation | Input | Output | Permission | Description |
|----------|-------|--------|------------|-------------|
| `createZone` | `CreateZoneInput` | `Zone` | `CreateSettings` | Create zone (tax/shipping region) |
| `updateZone` | `UpdateZoneInput` | `Zone` | `UpdateSettings` | Update zone |
| `deleteZone` | `id` | `DeletionResponse` | `DeleteSettings` | Delete zone |
| `addMembersToZone` | `zoneId`, `memberIds[]` | `Zone` | `UpdateSettings` | Add countries to zone |
| `removeMembersFromZone` | `zoneId`, `memberIds[]` | `Zone` | `UpdateSettings` | Remove countries from zone |
| `createCountry` | `CreateCountryInput` | `Country` | `CreateSettings` | Create country |
| `updateCountry` | `UpdateCountryInput` | `Country` | `UpdateSettings` | Update country |
| `deleteCountry` | `id` | `DeletionResponse` | `DeleteSettings` | Delete country |

**Stock Location Mutations**

| Mutation | Input | Output | Permission | Description |
|----------|-------|--------|------------|-------------|
| `createStockLocation` | `CreateStockLocationInput` | `StockLocation` | `CreateSettings` | Create stock location |
| `updateStockLocation` | `UpdateStockLocationInput` | `StockLocation` | `UpdateSettings` | Update stock location |
| `deleteStockLocation` | `DeleteStockLocationInput` | `DeletionResponse` | `DeleteSettings` | Delete stock location |
| `assignStockLocationsToChannel` | `AssignStockLocationsToChannelInput` | `StockLocation[]` | `UpdateSettings` | Assign to channel |
| `removeStockLocationsFromChannel` | `RemoveStockLocationsFromChannelInput` | `StockLocation[]` | `UpdateSettings` | Remove from channel |

**Sources:** [schema-admin.json:1-500](), [packages/common/src/generated-types.ts:18000-22000](), [packages/core/e2e/channel.e2e-spec.ts:71-90](), [packages/core/src/service/services/channel.service.ts:4-10]()

---

## Error Handling

```mermaid
graph TB
    subgraph "Error Result Types"
        ErrorResult["ErrorResult Interface<br/>errorCode, message"]
    end
    
    subgraph "Common Error Types"
        InvalidCredentialsError["InvalidCredentialsError<br/>Authentication failed"]
        ForbiddenError["ForbiddenError<br/>Insufficient permissions"]
        EntityNotFoundError["EntityNotFoundError<br/>Entity does not exist"]
        IllegalOperationError["IllegalOperationError<br/>Operation not allowed"]
        UserInputError["UserInputError<br/>Invalid input data"]
    end
    
    subgraph "Order-Specific Errors"
        OrderStateTransitionError["OrderStateTransitionError<br/>Invalid state transition<br/>fromState, toState, transitionError"]
        PaymentStateTransitionError["PaymentStateTransitionError<br/>Invalid payment transition"]
        FulfillmentStateTransitionError["FulfillmentStateTransitionError<br/>Invalid fulfillment transition"]
        InsufficientStockError["InsufficientStockError<br/>Not enough stock<br/>quantityAvailable, order"]
        OrderModificationError["OrderModificationError<br/>Cannot modify order"]
        RefundOrderError["RefundOrderError<br/>Refund failed"]
        EmptyOrderLineSelectionError["EmptyOrderLineSelectionError<br/>No lines selected"]
        ItemsAlreadyFulfilledError["ItemsAlreadyFulfilledError<br/>Lines already fulfilled"]
    end
    
    subgraph "Payment Errors"
        PaymentOrderMismatchError["PaymentOrderMismatchError<br/>Payment belongs to different order"]
        RefundPaymentIdMissingError["RefundPaymentIdMissingError<br/>Payment ID required for refund"]
        ManualPaymentStateError["ManualPaymentStateError<br/>Cannot add manual payment"]
        PaymentMethodMissingError["PaymentMethodMissingError<br/>Payment method required"]
    end
    
    subgraph "Catalog Errors"
        MimeTypeError["MimeTypeError<br/>Invalid file type<br/>fileName, mimeType"]
        NoChangesSpecifiedError["NoChangesSpecifiedError<br/>No changes provided"]
        NothingToRefundError["NothingToRefundError<br/>Refund amount is zero"]
        FacetInUseError["FacetInUseError<br/>Cannot delete facet in use"]
    end
    
    subgraph "Channel Errors"
        LanguageNotAvailableError["LanguageNotAvailableError<br/>Language not configured"]
        ChannelDefaultLanguageError["ChannelDefaultLanguageError<br/>Cannot remove default language"]
    end
    
    ErrorResult --> InvalidCredentialsError
    ErrorResult --> ForbiddenError
    ErrorResult --> EntityNotFoundError
    ErrorResult --> IllegalOperationError
    ErrorResult --> UserInputError
    
    ErrorResult --> OrderStateTransitionError
    ErrorResult --> PaymentStateTransitionError
    ErrorResult --> FulfillmentStateTransitionError
    ErrorResult --> InsufficientStockError
    ErrorResult --> OrderModificationError
    ErrorResult --> RefundOrderError
    
    ErrorResult --> PaymentOrderMismatchError
    ErrorResult --> RefundPaymentIdMissingError
    ErrorResult --> ManualPaymentStateError
    
    ErrorResult --> MimeTypeError
    ErrorResult --> NoChangesSpecifiedError
    ErrorResult --> LanguageNotAvailableError
    ErrorResult --> FacetInUseError
```

**Error Result Pattern**

All errors in the Admin API implement the `ErrorResult` interface with two fields:
- `errorCode`: Enumeration value identifying the error type
- `message`: Human-readable error description

Many mutations return union types that include both success types and error types. For example:

```typescript
type CreateAssetResult = Asset | MimeTypeError
type TransitionOrderToStateResult = Order | OrderStateTransitionError
type RefundOrderResult = Refund | QuantityTooGreatError | RefundOrderError | ...
```

**Common Error Categories**

| Error Type | errorCode | When Returned | Contains |
|------------|-----------|---------------|----------|
| `InvalidCredentialsError` | `INVALID_CREDENTIALS_ERROR` | Login fails | `errorCode`, `message` |
| `ForbiddenError` | `FORBIDDEN_ERROR` | Insufficient permissions | `errorCode`, `message` |
| `EntityNotFoundError` | `ENTITY_NOT_FOUND_ERROR` | Entity ID doesn't exist | `errorCode`, `message` |
| `OrderStateTransitionError` | `ORDER_STATE_TRANSITION_ERROR` | Invalid order state change | `errorCode`, `message`, `fromState`, `toState`, `transitionError` |
| `InsufficientStockOnHandError` | `INSUFFICIENT_STOCK_ON_HAND_ERROR` | Not enough inventory | `errorCode`, `message`, `quantityAvailable`, `order` |
| `MimeTypeError` | `MIME_TYPE_ERROR` | Invalid file type uploaded | `errorCode`, `message`, `fileName`, `mimeType` |
| `PaymentStateTransitionError` | `PAYMENT_STATE_TRANSITION_ERROR` | Invalid payment transition | `errorCode`, `message`, `fromState`, `toState`, `transitionError` |
| `LanguageNotAvailableError` | `LANGUAGE_NOT_AVAILABLE_ERROR` | Language not in GlobalSettings | `errorCode`, `message`, `languageCode` |
| `FacetInUseError` | `FACET_IN_USE_ERROR` | Attempt to delete a Facet that is assigned to a Product | `errorCode`, `message`, `productCount` |

**Error Code Enum**

The `ErrorCode` enum contains all possible error codes:

```typescript
enum ErrorCode {
  UNKNOWN_ERROR
  INVALID_CREDENTIALS_ERROR
  FORBIDDEN_ERROR
  ENTITY_NOT_FOUND_ERROR
  ORDER_STATE_TRANSITION_ERROR
  INSUFFICIENT_STOCK_ON_HAND_ERROR
  // ... ~50 more error codes
}
```

**Sources:** [packages/common/src/generated-types.ts:25000-27000](), [schema-admin.json:1-100](), [packages/core/e2e/channel.e2e-spec.ts:85-90](), [packages/core/src/service/services/facet.service.ts:18-19]()

---

## Admin API vs Shop API Comparison

```mermaid
graph TB
    subgraph "Admin API Characteristics"
        AdminAuth["Authentication Required<br/>Administrator/User account"]
        AdminPerms["Permission Checks<br/>@Allow decorator with Permission enum"]
        AdminOps["Full CRUD Operations<br/>~200 operations"]
        AdminData["Complete Data Access<br/>All fields, including internal"]
        AdminFilters["No Automatic Filtering<br/>Can query disabled/private entities"]
    end
    
    subgraph "Shop API Characteristics"
        ShopAuth["Optional Authentication<br/>Customer account or guest"]
        ShopPerms["No Permission System<br/>Fixed access rules"]
        ShopOps["Limited Read Operations<br/>~50 operations"]
        ShopData["Filtered Data Access<br/>Public fields only"]
        ShopFilters["Automatic Filtering<br/>enabled=true, isPrivate=false"]
    end
    
    subgraph "Shared Backend"
        Services["Core Services<br/>ProductService, OrderService, etc."]
        StateMachines["State Machines<br/>Order, Payment, Fulfillment"]
        Database["Database Layer<br/>TypeORM entities"]
    end
    
    AdminAuth --> Services
    AdminPerms --> Services
    AdminOps --> Services
    
    ShopAuth --> Services
    ShopPerms --> Services
    ShopOps --> Services
    
    Services --> StateMachines
    Services --> Database
```

**Key Differences**

| Aspect | Admin API | Shop API |
|--------|-----------|----------|
| **Authentication** | Required (Administrator) | Optional (Customer/Guest) |
| **Authorization** | Fine-grained permissions via `@Allow` | Fixed, role-based |
| **Operations** | ~200 operations (Query + Mutation) | ~50 operations (mostly Query) |
| **Data Access** | Full access to all entities | Filtered to public, enabled entities |
| **Mutations** | Full CRUD for all entities | Limited to customer actions (cart, orders, profile) |
| **Order Management** | Complete order lifecycle management | Customer can only create/view own orders |
| **Product Data** | Includes disabled, private products | Only enabled, public products |
| **Collections** | Includes private collections | Only public collections |
| **Pricing** | Can view/edit all channel prices | Channel-specific pricing only |
| **Channels** | Can manage multiple channels | Single active channel context |
| **Error Handling** | Detailed error types | Simplified error responses |
| **Custom Fields** | Can read/write internal custom fields | Only public custom fields |

**Operation Availability**

| Operation Type | Admin API | Shop API |
|----------------|-----------|----------|
| Create Product | ✅ `createProduct` | ❌ |
| Update Product | ✅ `updateProduct` | ❌ |
| Delete Product | ✅ `deleteProduct` | ❌ |
| Query Products | ✅ All products | ✅ Enabled products only |
| Create Order | ✅ `createDraftOrder` | ✅ `addItemToOrder` (active order) |
| Update Order | ✅ Full modification | ✅ Limited (adjust quantities) |
| Cancel Order | ✅ Any order | ❌ |
| View All Orders | ✅ All orders | ❌ |
| View Own Orders | ✅ `orders` query | ✅ `activeOrder`, `orderByCode` |
| Manage Fulfillments | ✅ Create/transition | ❌ |
| Process Refunds | ✅ Full refund operations | ❌ |
| Manage Customers | ✅ Full CRUD | ✅ Can update own profile |
| Manage Administrators | ✅ Full CRUD | ❌ |
| Configure Settings | ✅ Channels, zones, taxes, etc. | ❌ |

**Data Filtering Examples**

Admin API - Returns all products:
```graphql
query {
  products {
    items {
      id
      name
      enabled  # Can be true or false
    }
  }
}
```

Shop API - Returns only enabled products:
```graphql
query {
  products {
    items {
      id
      name
      # enabled field not exposed; all results have enabled=true
    }
  }
}
```

**Sources:** [schema-admin.json:1-100](), [schema-shop.json:1-100](), [packages/common/src/generated-types.ts:1-100](), [packages/common/src/generated-shop-types.ts:1-100]()

---

## Type Safety and Code Generation

The Admin API benefits from comprehensive TypeScript type generation. The `@graphql-codegen` tool processes the GraphQL schema and generates TypeScript types that ensure type safety across the entire stack.

**Generated Type Files**

| File | Purpose | Usage |
|------|---------|-------|
| `packages/common/src/generated-types.ts` | Shared types for Admin API | Used by core, plugins, and consumers |
| `packages/admin-ui/src/lib/core/src/common/generated-types.ts` | Angular Admin UI types | Used by Angular admin application |
| `packages/core/e2e/graphql/generated-e2e-admin-types.ts` | E2E test types | Used in integration tests |
| `packages/*/e2e/graphql/generated-e2e-*-types.ts` | Plugin-specific test types | Used in plugin E2E tests |

**Type Generation Example**

From the schema definition:
```graphql
type Query {
  product(id: ID, slug: String): Product
}

type Product {
  id: ID!
  name: String!
  enabled: Boolean!
  variants: [ProductVariant!]!
}
```

Generated TypeScript types:
```typescript
export type Product = {
  __typename?: 'Product';
  id: Scalars['ID']['output'];
  name: Scalars['String']['output'];
  enabled: Scalars['Boolean']['output'];
  variants: Array<ProductVariant>;
};

export type QueryProductArgs = {
  id?: InputMaybe<Scalars['ID']['input']>;
  slug?: InputMaybe<Scalars['String']['input']>;
};
```

This type safety extends to input types, output types, enums, and union types throughout the API.

**Sources:** [packages/common/src/generated-types.ts:1-100](), [packages/admin-ui/src/lib/core/src/common/generated-types.ts:1-100](), [packages/core/e2e/graphql/generated-e2e-admin-types.ts:1-100]()

---

# Page: Shop API

# Shop API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/admin-ui/src/lib/core/src/common/generated-types.ts](packages/admin-ui/src/lib/core/src/common/generated-types.ts)
- [packages/common/src/generated-shop-types.ts](packages/common/src/generated-shop-types.ts)
- [packages/common/src/generated-types.ts](packages/common/src/generated-types.ts)
- [packages/core/e2e/entity-id-strategy.e2e-spec.ts](packages/core/e2e/entity-id-strategy.e2e-spec.ts)
- [packages/core/e2e/graphql/generated-e2e-admin-types.ts](packages/core/e2e/graphql/generated-e2e-admin-types.ts)
- [packages/core/e2e/order-taxes.e2e-spec.ts](packages/core/e2e/order-taxes.e2e-spec.ts)
- [packages/core/e2e/shop-catalog.e2e-spec.ts](packages/core/e2e/shop-catalog.e2e-spec.ts)
- [packages/core/src/api/common/graphql-value-transformer.ts](packages/core/src/api/common/graphql-value-transformer.ts)
- [packages/core/src/api/middleware/asset-interceptor-plugin.ts](packages/core/src/api/middleware/asset-interceptor-plugin.ts)
- [packages/core/src/api/middleware/id-interceptor.ts](packages/core/src/api/middleware/id-interceptor.ts)
- [schema-admin.json](schema-admin.json)
- [schema-shop.json](schema-shop.json)

</details>



The Shop API is the customer-facing GraphQL API that provides read-only access to product catalog data and order management operations for end customers. It exposes approximately 50 operations compared to the Admin API's 200+ operations, with automatic filtering to show only enabled and public entities.

For administrative operations and full CRUD capabilities, see [Admin API](#3.2). For the schema generation pipeline that produces both APIs, see [Schema Generation](#3.1).

---

## Purpose and Scope

The Shop API enables storefront applications to:

- Browse products, collections, and facets
- Manage the active shopping cart (Order)
- Create and manage customer accounts
- Place and track orders
- Handle authentication for customers
- Search the product catalog

All responses automatically filter out disabled products, private collections, and other administrative-only data. Operations are designed for unauthenticated browsing with optional customer authentication for account-specific features.

**Sources:** [schema-shop.json:1-20](), [packages/common/src/generated-shop-types.ts:1-100]()

---

## API Endpoint and Schema Structure

### Endpoint Configuration

The Shop API is served at the same base URL as the Admin API but with different operations and permissions. Both APIs share the GraphQL execution context and the same underlying core services.

```mermaid
graph TB
    Client["Storefront Client"]
    Gateway["GraphQL Gateway<br/>Port 3000"]
    ShopSchema["Shop Schema<br/>~50 operations"]
    AdminSchema["Admin Schema<br/>~200 operations"]
    
    ShopResolver["Shop Resolvers<br/>packages/core/src/api/resolvers/shop"]
    AdminResolver["Admin Resolvers<br/>packages/core/src/api/resolvers/admin"]
    
    Services["Core Services<br/>OrderService<br/>ProductService<br/>CustomerService"]
    
    AutoFilter["Automatic Filters<br/>enabled = true<br/>isPrivate = false"]
    
    Client -->|"Shop API queries"| Gateway
    Gateway --> ShopSchema
    Gateway --> AdminSchema
    
    ShopSchema --> ShopResolver
    AdminSchema --> AdminResolver
    
    ShopResolver --> AutoFilter
    AutoFilter --> Services
    AdminResolver --> Services
```

**Sources:** [schema-shop.json:1-100](), [packages/common/src/generated-shop-types.ts:1-300]()

---

## Query Operations

### Available Queries

The Shop API exposes the following query operations:

| Query | Purpose | Authentication Required |
|-------|---------|-------------------------|
| `activeChannel` | Get current channel information | No |
| `activeCustomer` | Get logged-in customer details | Yes |
| `activeOrder` | Get current shopping cart | No |
| `availableCountries` | List enabled countries | No |
| `collections` | List product collections | No |
| `collection` | Get single collection by id/slug | No |
| `eligibleShippingMethods` | Get shipping options for active order | No |
| `eligiblePaymentMethods` | Get payment options for active order | No |
| `facets` | List product facets | No |
| `facet` | Get single facet | No |
| `me` | Get current user info | Yes |
| `nextOrderStates` | Get possible order state transitions | No |
| `order` | Get order by id (own orders only) | Yes |
| `orderByCode` | Get order by code (2-hour guest access) | No |
| `product` | Get single product by id/slug | No |
| `products` | List products with pagination | No |
| `search` | Search products with filters | No |
| `activePaymentMethods` | Get active payment methods | No |
| `activeShippingMethods` | Get active shipping methods | No |

**Sources:** [schema-shop.json:1-50](), [packages/common/src/generated-shop-types.ts:1-500]()

### Catalog Query Examples

```mermaid
graph LR
    subgraph "Shop API Catalog Queries"
        Q1["products query"]
        Q2["collections query"]
        Q3["search query"]
        Q4["facets query"]
    end
    
    subgraph "Resolvers"
        R1["ShopProductsResolver"]
        R2["ShopCollectionsResolver"]
        R3["ShopSearchResolver"]
        R4["ShopFacetsResolver"]
    end
    
    subgraph "Services Layer"
        PS["ProductService"]
        CS["CollectionService"]
        SS["SearchService"]
        FS["FacetService"]
    end
    
    subgraph "Filtering"
        F1["Filter: enabled = true"]
        F2["Filter: isPrivate = false"]
        F3["Channel Filtering"]
    end
    
    Q1 --> R1 --> PS
    Q2 --> R2 --> CS
    Q3 --> R3 --> SS
    Q4 --> R4 --> FS
    
    PS --> F1
    CS --> F2
    SS --> F3
```

**Sources:** [schema-shop.json:1-100](), [packages/core/e2e/shop-catalog.e2e-spec.ts:75-119]()

---

## Mutation Operations

### Order Management Mutations

The Shop API provides mutations for managing the active shopping cart:

| Mutation | Purpose | Description |
|----------|---------|-------------|
| `addItemToOrder` | Add product variant | Adds single item to active order |
| `addItemsToOrder` | Bulk add items | Adds multiple items, returns partial errors |
| `removeOrderLine` | Remove order line | Removes specific line item |
| `removeAllOrderLines` | Clear cart | Removes all line items |
| `adjustOrderLine` | Update quantity | Changes quantity of existing line |
| `applyCouponCode` | Apply promotion | Adds coupon code to order |
| `removeCouponCode` | Remove promotion | Removes coupon code |
| `transitionOrderToState` | Change order state | Moves order through workflow |
| `setOrderShippingAddress` | Set shipping address | Sets/updates shipping address |
| `setOrderBillingAddress` | Set billing address | Sets/updates billing address |
| `setOrderShippingMethod` | Select shipping | Chooses shipping method |
| `addPaymentToOrder` | Process payment | Adds payment to order |

**Sources:** [schema-shop.json:50-150](), [packages/common/src/generated-shop-types.ts:26-38]()

### Customer Account Mutations

```mermaid
graph TB
    subgraph "Customer Account Operations"
        Register["registerCustomerAccount<br/>Create new account"]
        Verify["verifyCustomerAccount<br/>Confirm email"]
        Login["login/authenticate<br/>Sign in"]
        UpdateCust["updateCustomer<br/>Update profile"]
        ReqReset["requestPasswordReset<br/>Initiate reset"]
        DoReset["resetPassword<br/>Complete reset"]
    end
    
    subgraph "Address Management"
        CreateAddr["createCustomerAddress"]
        UpdateAddr["updateCustomerAddress"]
        DeleteAddr["deleteCustomerAddress"]
    end
    
    subgraph "Email Changes"
        ReqEmail["requestUpdateCustomerEmailAddress"]
        ConfEmail["updateCustomerEmailAddress"]
    end
    
    Register --> Verify
    Verify --> Login
    Login --> UpdateCust
    
    Login --> CreateAddr
    CreateAddr --> UpdateAddr
    UpdateAddr --> DeleteAddr
    
    Login --> ReqEmail
    ReqEmail --> ConfEmail
    
    UpdateCust --> ReqReset
    ReqReset --> DoReset
```

**Sources:** [schema-shop.json:150-250](), [packages/common/src/generated-shop-types.ts:140-141]()

---

## Active Order Management

### Order Lifecycle in Shop API

The Shop API manages an "active order" which represents the current shopping cart. This order persists across sessions for authenticated customers.

```mermaid
stateDiagram-v2
    [*] --> Created: addItemToOrder
    
    Created --> AddingItems: addItemToOrder
    AddingItems --> AddingItems: adjustOrderLine
    AddingItems --> ArrangingPayment: setOrderShippingAddress
    
    ArrangingPayment --> ArrangingPayment: setOrderBillingAddress
    ArrangingPayment --> ArrangingPayment: setOrderShippingMethod
    ArrangingPayment --> PaymentAuthorized: addPaymentToOrder
    
    PaymentAuthorized --> PaymentSettled
    PaymentSettled --> [*]
    
    AddingItems --> [*]: removeAllOrderLines
    
    note right of Created
        activeOrder query returns
        the order in this state
    end note
    
    note right of PaymentSettled
        Order no longer "active"
        Use order query instead
    end note
```

**Sources:** [packages/common/src/generated-shop-types.ts:24-38](), [packages/core/e2e/order-taxes.e2e-spec.ts:165-185]()

### Active Order Result Types

The `activeOrder` query returns a union type:

```typescript
// Type definition from generated types
export type ActiveOrderResult = NoActiveOrderError | Order;
```

**Sources:** [packages/common/src/generated-shop-types.ts:24-24]()

---

## Automatic Data Filtering

### Filter Application

The Shop API automatically applies visibility filters to all queries. For example, products and variants are filtered by `enabled`, and collections/facets by `isPrivate`.

| Entity | Filter Applied | Description |
|--------|----------------|-------------|
| Product | `enabled = true` | Only active products shown |
| ProductVariant | `enabled = true` | Only active variants shown |
| Collection | `isPrivate = false` | Public collections only |
| Facet | `isPrivate = false` | Public facets only |
| Channel | Active channel only | Only current channel's data |

```mermaid
graph TB
    Request["Shop API Request"]
    Context["RequestContext<br/>Contains channel info"]
    Resolver["Shop Resolver"]
    Service["Business Service"]
    
    subgraph "Automatic Filters"
        F1["enabled = true"]
        F2["isPrivate = false"]
        F3["channelId = context.channelId"]
    end
    
    Query["Database Query<br/>TypeORM FindOptions"]
    Results["Filtered Results"]
    
    Request --> Context
    Context --> Resolver
    Resolver --> Service
    Service --> F1
    Service --> F2
    Service --> F3
    
    F1 --> Query
    F2 --> Query
    F3 --> Query
    
    Query --> Results
    Results --> Resolver
```

**Sources:** [packages/core/e2e/shop-catalog.e2e-spec.ts:75-119](), [packages/core/e2e/shop-catalog.e2e-spec.ts:157-172]()

---

## ID Interception and Codecs

Incoming requests to the Shop API have their IDs automatically decoded from the format provided by the storefront (e.g., hashed or prefixed IDs) into internal database IDs.

### IdInterceptor
The `IdInterceptor` class uses `GraphqlValueTransformer` to traverse incoming GraphQL variables and decode any fields of type `ID` or `IDOperators`.

```typescript
// packages/core/src/api/middleware/id-interceptor.ts:56-68
    private decodeIdArguments(
        graphqlValueTransformer: GraphqlValueTransformer,
        definition: OperationDefinitionNode,
        variables: Record<string, any> = {},
    ) {
        const typeTree = graphqlValueTransformer.getInputTypeTree(definition);
        graphqlValueTransformer.transformValues(typeTree, variables, (value, type) => {
            if (type?.name === 'ID') {
                return this.idCodecService.decode(value);
            }
            // ...
            return value;
        });
        return variables;
    }
```

**Sources:** [packages/core/src/api/middleware/id-interceptor.ts:27-69](), [packages/core/src/api/common/graphql-value-transformer.ts:38-56]()

---

## Authentication and Authorization

### Authentication Flow

The Shop API handles customer authentication through several strategies (e.g., Native, OIDC).

```mermaid
sequenceDiagram
    participant Client as Storefront Client
    participant ShopAPI as Shop API
    participant Auth as AuthService
    participant Session as SessionService
    participant Customer as CustomerService
    
    Client->>ShopAPI: mutation login(username, password)
    ShopAPI->>Auth: authenticate(credentials)
    Auth->>Customer: getUserByEmailAddress()
    Customer-->>Auth: User entity
    Auth->>Auth: Verify password
    Auth->>Session: createNewAuthenticatedSession()
    Session-->>Auth: Session with token
    Auth-->>ShopAPI: CurrentUser
    ShopAPI-->>Client: { user, channels, token }
    
    Note over Client,ShopAPI: Subsequent requests include token
    
    Client->>ShopAPI: query activeCustomer (with token)
    ShopAPI->>Session: validateSession(token)
    Session-->>ShopAPI: RequestContext with user
    ShopAPI->>Customer: findOneByUserId()
    Customer-->>ShopAPI: Customer entity
    ShopAPI-->>Client: Customer data
```

**Sources:** [packages/common/src/generated-shop-types.ts:128-140](), [packages/core/e2e/entity-id-strategy.e2e-spec.ts:29-38]()

### Authentication Result Types

```typescript
// Login/authenticate returns union type
export type AuthenticationResult = CurrentUser | InvalidCredentialsError | NotVerifiedError;
```

**Sources:** [packages/common/src/generated-shop-types.ts:140-140]()

---

## Asset Interception

The `AssetInterceptorPlugin` ensures that any `Asset` entities returned in a GraphQL response have their URLs transformed into absolute URLs by the configured `AssetStorageStrategy`.

```typescript
// packages/core/src/api/middleware/asset-interceptor-plugin.ts:52-69
        this.graphqlValueTransformer.transformValues(typeTree, data, (value, type) => {
            if (!type) {
                return value;
            }
            const isAssetType = this.isAssetType(type);
            const isUnionWithAssetType = isUnionType(type) && type.getTypes().find(t => this.isAssetType(t));
            if (isAssetType || isUnionWithAssetType) {
                if (value && !Array.isArray(value)) {
                    if (value.preview) {
                        value.preview = toAbsoluteUrl(request, value.preview);
                    }
                    if (value.source) {
                        value.source = toAbsoluteUrl(request, value.source);
                    }
                }
            }
            return value;
        });
```

**Sources:** [packages/core/src/api/middleware/asset-interceptor-plugin.ts:14-76](), [packages/core/src/api/common/graphql-value-transformer.ts:61-126]()

---

## Search Functionality

The Shop API provides a comprehensive search operation. While core services handle the logic, the Shop API exposes a `SearchInput` for term-based and facet-based filtering.

```typescript
export type SearchInput = {
    term?: InputMaybe<Scalars['String']['input']>;
    facetValueFilters?: InputMaybe<Array<FacetValueFilterInput>>;
    facetValueOperator?: InputMaybe<LogicalOperator>;
    collectionId?: InputMaybe<Scalars['ID']['input']>;
    collectionSlug?: InputMaybe<Scalars['String']['input']>;
    groupByProduct?: InputMaybe<Scalars['Boolean']['input']>;
    // ... pagination and sorting
};
```

**Sources:** [schema-shop.json:1-100](), [packages/common/src/generated-shop-types.ts:199-210]()

---

## Scalar Types

The Shop API uses several custom scalar types for data consistency.

| Scalar | Purpose | Example Value |
|--------|---------|---------------|
| `DateTime` | ISO 8601 timestamp | `"2024-01-15T10:30:00Z"` |
| `JSON` | Arbitrary JSON data | `{"key": "value"}` |
| `Money` | Monetary value in cents | `1299` (for $12.99) |

```typescript
export type Scalars = {
    ID: { input: string | number; output: string | number };
    String: { input: string; output: string };
    Boolean: { input: boolean; output: boolean };
    Int: { input: number; output: number };
    Float: { input: number; output: number };
    DateTime: { input: any; output: any };
    JSON: { input: any; output: any };
    Money: { input: number; output: number };
};
```

**Sources:** [packages/common/src/generated-shop-types.ts:12-22](), [packages/core/e2e/graphql/generated-e2e-admin-types.ts:13-23]()

---

# Page: Type Generation

# Type Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/README.md](docs/README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/admin-ui/src/lib/core/src/common/generated-types.ts](packages/admin-ui/src/lib/core/src/common/generated-types.ts)
- [packages/common/src/generated-shop-types.ts](packages/common/src/generated-shop-types.ts)
- [packages/common/src/generated-types.ts](packages/common/src/generated-types.ts)
- [packages/core/e2e/graphql/generated-e2e-admin-types.ts](packages/core/e2e/graphql/generated-e2e-admin-types.ts)
- [packages/dashboard/package.json](packages/dashboard/package.json)
- [packages/graphiql-plugin/package.json](packages/graphiql-plugin/package.json)
- [schema-admin.json](schema-admin.json)
- [schema-shop.json](schema-shop.json)
- [scripts/docs/docgen-utils.ts](scripts/docs/docgen-utils.ts)
- [scripts/docs/generate-graphql-docs.ts](scripts/docs/generate-graphql-docs.ts)
- [scripts/docs/generate-typescript-docs.ts](scripts/docs/generate-typescript-docs.ts)
- [scripts/docs/typescript-docgen-types.ts](scripts/docs/typescript-docgen-types.ts)
- [scripts/docs/typescript-docs-parser.ts](scripts/docs/typescript-docs-parser.ts)
- [scripts/docs/typescript-docs-renderer.ts](scripts/docs/typescript-docs-renderer.ts)

</details>



## Purpose and Scope

This document explains how TypeScript types are automatically generated from GraphQL schemas in Vendure. The type generation system provides compile-time type safety for GraphQL operations across the Admin API, Shop API, and all plugin extensions. For information about how GraphQL schemas are created through the 13-step transformation pipeline, see [Schema Generation](3.1). For details about the Admin and Shop APIs themselves, see [Admin API](3.2) and [Shop API](3.3).

---

## Overview

Vendure uses `@graphql-codegen` to automatically generate TypeScript type definitions from GraphQL schemas. This ensures that both server-side resolvers and client-side GraphQL queries benefit from full type safety, catching errors at compile time rather than runtime.

The type generation process transforms GraphQL schemas (stored as introspection JSON) into TypeScript type definitions that are distributed across multiple packages for different consumption patterns.

**Key Benefits:**
- Type-safe GraphQL queries and mutations using `TypedDocumentNode`.
- Automatic synchronization between schema and TypeScript types.
- Plugin extensions (custom fields, new types) automatically get typed.
- Support for modern `gql.tada` type-safe GraphQL in the new Dashboard.

Sources: [package.json:22-23](), [package-lock.json:23-28]()

---

## Type Generation Architecture

```mermaid
graph TB
    subgraph "Schema Sources"
        AdminJSON["schema-admin.json<br/>Introspection Result"]
        ShopJSON["schema-shop.json<br/>Introspection Result"]
    end
    
    subgraph "Code Generation Tool Chain"
        CodegenScript["scripts/codegen/<br/>generate-graphql-types.ts"]
        GQLTadaScript["scripts/codegen/<br/>generate-gql-tada-types.ts"]
        GraphQLCodegen["@graphql-codegen/cli"]
        TypeScriptPlugin["@graphql-codegen/typescript"]
        OperationsPlugin["@graphql-codegen/typescript-operations"]
        TypedDocPlugin["@graphql-codegen/typed-document-node"]
    end
    
    subgraph "Generated Type Outputs"
        CommonAdmin["packages/common/src/<br/>generated-types.ts"]
        CommonShop["packages/common/src/<br/>generated-shop-types.ts"]
        AdminUI["packages/admin-ui/src/lib/core/<br/>src/common/generated-types.ts"]
        E2ETypes["packages/core/e2e/graphql/<br/>generated-e2e-admin-types.ts"]
        DashboardTypes["packages/dashboard/src/<br/>graphql/types.ts"]
    end
    
    AdminJSON --> CodegenScript
    ShopJSON --> CodegenScript
    AdminJSON --> GQLTadaScript
    
    CodegenScript --> GraphQLCodegen
    GraphQLCodegen --> TypeScriptPlugin
    GraphQLCodegen --> OperationsPlugin
    GraphQLCodegen --> TypedDocPlugin
    
    TypeScriptPlugin --> CommonAdmin
    TypeScriptPlugin --> CommonShop
    TypeScriptPlugin --> AdminUI
    TypeScriptPlugin --> E2ETypes
    
    GQLTadaScript --> DashboardTypes
```

**Diagram: Type Generation Data Flow**

The system consumes the results of the schema transformation pipeline (introspection JSON) and uses them as input to the GraphQL Code Generator tool chain and `gql.tada` scripts to produce TypeScript type definitions.

Sources: [package.json:22-23](), [schema-admin.json:1](), [schema-shop.json:1]()

---

## GraphQL Codegen Tool Configuration

Vendure utilizes the official GraphQL Code Generator ecosystem with the following specific plugins:

| Package | Version | Purpose |
|---------|---------|---------|
| `@graphql-codegen/cli` | 6.0.0 | Main orchestrator for the generation process |
| `@graphql-codegen/typescript` | 5.0.1 | Generates base TypeScript types from GraphQL schemas |
| `@graphql-codegen/typescript-operations` | 5.0.1 | Generates types for specific GraphQL operations (queries/mutations) |
| `@graphql-codegen/typed-document-node` | 6.0.1 | Generates `TypedDocumentNode` for type-safe queries |
| `gql.tada` | 1.8.10 | Provides "Tada" types for the modern React Dashboard |

The code generation process is triggered via the following npm scripts:

```bash
# Full generation including plugins and tada types
npm run codegen

# Specific tada type generation for the Dashboard
npm run codegen:gql-tada
```

Sources: [package.json:22-23](), [package-lock.json:23-28](), [package-lock.json:37]()

---

## Generated Type File Structure

### Common Package Types

The `@vendure/common` package exports generated types shared across the ecosystem.

**`packages/common/src/generated-types.ts`** - Admin API Types:
[packages/common/src/generated-types.ts:1-20]()
- Defines standard utility types: `Maybe<T>`, `InputMaybe<T>`, `Exact<T>`.
- Maps GraphQL Scalars to TypeScript types (e.g., `Money` to `number`, `DateTime` to `any`).
- Exports all Entity types (e.g., `Administrator`, `Address`) and Input types (e.g., `AddItemInput`).

**`packages/common/src/generated-shop-types.ts`** - Shop API Types:
[packages/common/src/generated-shop-types.ts:1-22]()
- Similar structure to Admin types but scoped to the Shop API schema.
- Includes shop-specific types like `ActiveOrderResult`.

---

## Output Location Matrix

```mermaid
graph LR
    subgraph "Type Consumers"
        Common["@vendure/common"]
        AdminUI["@vendure/admin-ui"]
        Dashboard["@vendure/dashboard"]
        E2E["E2E Tests"]
    end
    
    subgraph "Files"
        CommonFile["generated-types.ts"]
        ShopFile["generated-shop-types.ts"]
        E2EAdmin["generated-e2e-admin-types.ts"]
        TadaFile["gql.tada types"]
    end
    
    Common --> CommonFile
    Common --> ShopFile
    AdminUI --> CommonFile
    Dashboard --> TadaFile
    E2E --> E2EAdmin
```

**Diagram: Generated Type Distribution**

| Location | Purpose | API Coverage |
|----------|---------|--------------|
| `packages/common/src/` | Shared types for server and client | Admin + Shop APIs |
| `packages/admin-ui/src/lib/core/src/common/` | Legacy Angular Admin UI types | Admin API |
| `packages/core/e2e/graphql/` | Core E2E test types | Admin API |
| `packages/dashboard/` | Modern React Dashboard types | Admin API (via `gql.tada`) |

Sources: [packages/common/src/generated-types.ts:1](), [packages/admin-ui/src/lib/core/src/common/generated-types.ts:1](), [packages/core/e2e/graphql/generated-e2e-admin-types.ts:1](), [packages/dashboard/package.json:109]()

---

## Type-Safe GraphQL Operations

### TypedDocumentNode Pattern

Used extensively in E2E tests, `TypedDocumentNode` provides a bridge between a GraphQL document and its associated TypeScript types for variables and results.

[packages/core/e2e/graphql/generated-e2e-admin-types.ts:2-11]()
- Imports `TypedDocumentNode` from `@graphql-typed-document-node/core`.
- Ensures that when a query is executed, the `variables` argument is correctly typed and the returned `data` is mapped to the specific operation result.

### gql.tada Integration

The modern React Dashboard (`@vendure/dashboard`) uses `gql.tada` for a more integrated type experience. Unlike the legacy approach which generates thousands of individual operation types, `gql.tada` uses the schema to provide types directly on the `gql` template literal.

Sources: [packages/dashboard/package.json:109](), [package.json:23]()

---

## Code Generation Workflow

The generation script `scripts/codegen/generate-graphql-types.ts` performs the following steps:

1.  **Plugin Compilation**: Compiles the custom codegen plugins located in `scripts/codegen/plugins`.
2.  **Schema Loading**: Reads the `schema-admin.json` and `schema-shop.json` files generated by the API modules.
3.  **Codegen Execution**: Invokes `@graphql-codegen/cli` with a configuration object for each target package.
4.  **Tada Generation**: Executes `generate-gql-tada-types.ts` to update the Dashboard's type definitions.

Sources: [package.json:22-23](), [schema-admin.json:1]()

---

## Utility Types Reference

All generated files include a set of utility types to handle the nuances of GraphQL's nullability and optionality:

| Type | Implementation | Purpose |
|------|----------------|---------|
| `Maybe<T>` | `T \| null` | Represents a field that can be null. |
| `InputMaybe<T>` | `Maybe<T>` | Represents an input field that can be null or omitted. |
| `Exact<T>` | `{ [K in keyof T]: T[K] }` | Ensures no extra properties are added to an object. |
| `Incremental<T>` | Union with `__typename` | Handles partial data in fragments or incremental loading. |

Sources: [packages/common/src/generated-types.ts:2-8](), [packages/core/e2e/graphql/generated-e2e-admin-types.ts:3-11]()

---

# Page: Core Services

# Core Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/e2e/collection.e2e-spec.ts](packages/core/e2e/collection.e2e-spec.ts)
- [packages/core/e2e/fixtures/test-payment-methods.ts](packages/core/e2e/fixtures/test-payment-methods.ts)
- [packages/core/e2e/graphql/shop-definitions.ts](packages/core/e2e/graphql/shop-definitions.ts)
- [packages/core/e2e/order-modification.e2e-spec.ts](packages/core/e2e/order-modification.e2e-spec.ts)
- [packages/core/e2e/order.e2e-spec.ts](packages/core/e2e/order.e2e-spec.ts)
- [packages/core/e2e/product-channel.e2e-spec.ts](packages/core/e2e/product-channel.e2e-spec.ts)
- [packages/core/e2e/product-option.e2e-spec.ts](packages/core/e2e/product-option.e2e-spec.ts)
- [packages/core/e2e/product.e2e-spec.ts](packages/core/e2e/product.e2e-spec.ts)
- [packages/core/e2e/shop-order.e2e-spec.ts](packages/core/e2e/shop-order.e2e-spec.ts)
- [packages/core/e2e/stock-control.e2e-spec.ts](packages/core/e2e/stock-control.e2e-spec.ts)
- [packages/core/src/api/resolvers/admin/collection.resolver.ts](packages/core/src/api/resolvers/admin/collection.resolver.ts)
- [packages/core/src/api/resolvers/admin/order.resolver.ts](packages/core/src/api/resolvers/admin/order.resolver.ts)
- [packages/core/src/api/resolvers/admin/product-option.resolver.ts](packages/core/src/api/resolvers/admin/product-option.resolver.ts)
- [packages/core/src/api/resolvers/admin/product.resolver.ts](packages/core/src/api/resolvers/admin/product.resolver.ts)
- [packages/core/src/api/resolvers/entity/collection-entity.resolver.ts](packages/core/src/api/resolvers/entity/collection-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/country-entity.resolver.ts](packages/core/src/api/resolvers/entity/country-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/facet-entity.resolver.ts](packages/core/src/api/resolvers/entity/facet-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/facet-value-entity.resolver.ts](packages/core/src/api/resolvers/entity/facet-value-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/product-entity.resolver.ts](packages/core/src/api/resolvers/entity/product-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/product-option-entity.resolver.ts](packages/core/src/api/resolvers/entity/product-option-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/product-option-group-entity.resolver.ts](packages/core/src/api/resolvers/entity/product-option-group-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/product-variant-entity.resolver.ts](packages/core/src/api/resolvers/entity/product-variant-entity.resolver.ts)
- [packages/core/src/api/resolvers/shop/shop-order.resolver.ts](packages/core/src/api/resolvers/shop/shop-order.resolver.ts)
- [packages/core/src/api/resolvers/shop/shop-products.resolver.ts](packages/core/src/api/resolvers/shop/shop-products.resolver.ts)
- [packages/core/src/api/schema/admin-api/collection.api.graphql](packages/core/src/api/schema/admin-api/collection.api.graphql)
- [packages/core/src/api/schema/admin-api/order.api.graphql](packages/core/src/api/schema/admin-api/order.api.graphql)
- [packages/core/src/api/schema/admin-api/product-option-group.api.graphql](packages/core/src/api/schema/admin-api/product-option-group.api.graphql)
- [packages/core/src/api/schema/admin-api/product.api.graphql](packages/core/src/api/schema/admin-api/product.api.graphql)
- [packages/core/src/config/payment/dummy-payment-method-handler.ts](packages/core/src/config/payment/dummy-payment-method-handler.ts)
- [packages/core/src/config/payment/example-payment-method-handler.ts](packages/core/src/config/payment/example-payment-method-handler.ts)
- [packages/core/src/config/payment/payment-method-eligibility-checker.ts](packages/core/src/config/payment/payment-method-eligibility-checker.ts)
- [packages/core/src/config/payment/payment-method-handler.ts](packages/core/src/config/payment/payment-method-handler.ts)
- [packages/core/src/service/helpers/locale-string-hydrator/locale-string-hydrator.ts](packages/core/src/service/helpers/locale-string-hydrator/locale-string-hydrator.ts)
- [packages/core/src/service/helpers/order-modifier/order-modifier.ts](packages/core/src/service/helpers/order-modifier/order-modifier.ts)
- [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts](packages/core/src/service/helpers/order-state-machine/order-state-machine.ts)
- [packages/core/src/service/helpers/order-state-machine/order-state.ts](packages/core/src/service/helpers/order-state-machine/order-state.ts)
- [packages/core/src/service/helpers/utils/order-utils.spec.ts](packages/core/src/service/helpers/utils/order-utils.spec.ts)
- [packages/core/src/service/helpers/utils/order-utils.ts](packages/core/src/service/helpers/utils/order-utils.ts)
- [packages/core/src/service/services/collection.service.ts](packages/core/src/service/services/collection.service.ts)
- [packages/core/src/service/services/fulfillment.service.ts](packages/core/src/service/services/fulfillment.service.ts)
- [packages/core/src/service/services/order.service.ts](packages/core/src/service/services/order.service.ts)
- [packages/core/src/service/services/payment.service.ts](packages/core/src/service/services/payment.service.ts)
- [packages/core/src/service/services/product-option-group.service.ts](packages/core/src/service/services/product-option-group.service.ts)
- [packages/core/src/service/services/product-option.service.ts](packages/core/src/service/services/product-option.service.ts)
- [packages/core/src/service/services/product-variant.service.ts](packages/core/src/service/services/product-variant.service.ts)
- [packages/core/src/service/services/product.service.ts](packages/core/src/service/services/product.service.ts)
- [packages/core/src/service/services/stock-movement.service.ts](packages/core/src/service/services/stock-movement.service.ts)

</details>



Core Services are the primary business logic layer in Vendure, responsible for managing orders, products, payments, fulfillment, and inventory operations. These services are implemented as NestJS `@Injectable()` classes that encapsulate domain logic and coordinate between entities, state machines, and data access layers.

This page provides an overview of the core service architecture and the main service categories. For detailed information on specific domains, see:
- Order lifecycle and payment processing: [Order Management](#4.1)
- Product and collection management: [Catalog Management](#4.2)
- Inventory tracking and stock movements: [Stock Management](#4.3)
- Tax calculation and zone strategies: [Tax System](#4.4)

## Service Architecture

Core services are located in `packages/core/src/service/services/` and follow a consistent architectural pattern:

### Service Component Interaction
```mermaid
graph TB
    Resolver["GraphQL Resolver<br/>(admin-order.resolver.ts,<br/>shop-order.resolver.ts)"]
    Service["Core Service<br/>(order.service.ts)"]
    Helper["Helper Services<br/>(order-calculator.ts,<br/>order-modifier.ts,<br/>order-state-machine.ts)"]
    Connection["TransactionalConnection"]
    Repository["TypeORM Repository"]
    Entity["Entity<br/>(order.entity.ts)"]
    EventBus["EventBus"]
    ConfigService["ConfigService"]
    
    Resolver -->|"@Transaction()"| Service
    Service --> Helper
    Service --> Connection
    Service --> EventBus
    Service --> ConfigService
    Connection --> Repository
    Repository --> Entity
    Service -->|"publish events"| EventBus
    
    Helper --> Connection
    Helper --> ConfigService
```

**Service Characteristics:**
- Decorated with `@Injectable()` for NestJS dependency injection [packages/core/src/service/services/order.service.ts:141]()
- Decorated with `@Instrument()` for performance monitoring [packages/core/src/service/services/order.service.ts:142]()
- Use `TransactionalConnection` for database access [packages/core/src/service/services/order.service.ts:145]()
- Publish domain events via `EventBus` [packages/core/src/service/services/order.service.ts:100]()
- Coordinate with helper classes for complex operations [packages/core/src/service/services/order.service.ts:150-153]()

**Sources:** [packages/core/src/service/services/order.service.ts:141-168](), [packages/core/src/service/services/collection.service.ts:77-99]()

## Main Service Categories

### Order Services

### Order Service Dependencies
```mermaid
graph LR
    OrderService["OrderService"]
    OrderModifier["OrderModifier"]
    OrderCalculator["OrderCalculator"]
    OrderStateMachine["OrderStateMachine"]
    PaymentService["PaymentService"]
    FulfillmentService["FulfillmentService"]
    
    OrderService --> OrderModifier
    OrderService --> OrderCalculator
    OrderService --> OrderStateMachine
    OrderService --> PaymentService
    OrderService --> FulfillmentService
    
    OrderModifier --> OrderCalculator
    OrderModifier --> StockMovementService["StockMovementService"]
    
    PaymentService --> PaymentStateMachine["PaymentStateMachine"]
    FulfillmentService --> FulfillmentStateMachine["FulfillmentStateMachine"]
```

| Service | Purpose | Key Methods | Location |
|---------|---------|-------------|----------|
| `OrderService` | Order lifecycle management, CRUD operations | `create()`, `addItemToOrder()`, `transitionToState()` | [packages/core/src/service/services/order.service.ts:143]() |
| `OrderModifier` | Order content modification | `modifyOrder()`, `updateOrderLineQuantity()` | [packages/core/src/service/helpers/order-modifier/order-modifier.ts:86]() |
| `OrderCalculator` | Price and tax calculations | `calculateOrderTotals()`, `applyPriceAdjustments()` | [packages/core/src/service/helpers/order-calculator/order-calculator.ts]() |
| `OrderStateMachine` | State transition validation | `transition()`, `getNextStates()` | [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:17]() |
| `PaymentService` | Payment processing and refunds | `createPayment()`, `settlePayment()`, `createRefund()` | [packages/core/src/service/services/payment.service.ts]() |
| `FulfillmentService` | Order fulfillment operations | `create()`, `transitionToState()` | [packages/core/src/service/services/fulfillment.service.ts]() |

**Sources:** [packages/core/src/service/services/order.service.ts:143-168](), [packages/core/src/service/helpers/order-modifier/order-modifier.ts:84-101](), [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:16-23]()

### Catalog Services

### Catalog Management Flow
```mermaid
graph TB
    ProductService["ProductService"]
    ProductVariantService["ProductVariantService"]
    CollectionService["CollectionService"]
    FacetValueService["FacetValueService"]
    AssetService["AssetService"]
    
    ProductService -->|"manages variants"| ProductVariantService
    ProductService -->|"assigns facets"| FacetValueService
    ProductService -->|"updates assets"| AssetService
    
    CollectionService -->|"filters variants"| ProductVariantService
    CollectionService -->|"applies filters"| CollectionFilters["collectionFilters<br/>(ConfigService)"]
    CollectionService -->|"enqueues jobs"| ApplyFiltersQueue["apply-collection-filters<br/>JobQueue"]
    
    ProductVariantService -->|"manages prices"| PriceService["ProductVariantPrice"]
    ProductVariantService -->|"tracks stock"| StockLevelService["StockLevelService"]
```

| Service | Purpose | Key Methods | Location |
|---------|---------|-------------|----------|
| `ProductService` | Product CRUD and channel assignment | `create()`, `update()`, `assignProductsToChannel()` | [packages/core/src/service/services/product.service.ts:57]() |
| `ProductVariantService` | Variant management and pricing | `create()`, `update()`, `applyChannelPriceAndTax()` | [packages/core/src/service/services/product-variant.service.ts:72]() |
| `CollectionService` | Dynamic collections with filters | `create()`, `update()`, `triggerApplyFiltersJob()` | [packages/core/src/service/services/collection.service.ts:79]() |
| `FacetValueService` | Faceted search/filtering support | `findByIds()`, `findByFacetId()` | [packages/core/src/service/services/facet-value.service.ts]() |
| `AssetService` | Asset management for products | `create()`, `updateFeaturedAsset()`, `updateEntityAssets()` | [packages/core/src/service/services/asset.service.ts]() |

**Sources:** [packages/core/src/service/services/product.service.ts:57-73](), [packages/core/src/service/services/product-variant.service.ts:72-91](), [packages/core/src/service/services/collection.service.ts:79-99]()

### Stock Management Services

```mermaid
graph TB
    StockMovementService["StockMovementService"]
    StockLevelService["StockLevelService"]
    
    StockMovementService -->|"creates"| Allocation["Allocation"]
    StockMovementService -->|"creates"| Sale["Sale"]
    StockMovementService -->|"creates"| Cancellation["Cancellation"]
    StockMovementService -->|"creates"| Release["Release"]
    StockMovementService -->|"creates"| StockAdjustment["StockAdjustment"]
    
    StockMovementService -->|"updates"| StockLevelService
    StockLevelService -->|"queries"| StockLevel["StockLevel<br/>(per location)"]
    
    OrderService["OrderService"] -->|"allocates on checkout"| StockMovementService
    FulfillmentService["FulfillmentService"] -->|"creates sales"| StockMovementService
    OrderModifier["OrderModifier"] -->|"releases/cancels"| StockMovementService
```

**Stock Movement Types:**
- `Allocation`: Reserved for an order (not yet fulfilled) [packages/core/src/entity/stock-movement/allocation.entity.ts]()
- `Sale`: Fulfilled and removed from inventory [packages/core/src/entity/stock-movement/sale.entity.ts]()
- `Cancellation`: Returned to inventory from fulfilled items [packages/core/src/entity/stock-movement/cancellation.entity.ts]()
- `Release`: Returned to inventory from allocated items [packages/core/src/entity/stock-movement/release.entity.ts]()
- `StockAdjustment`: Manual inventory adjustments [packages/core/src/entity/stock-movement/stock-adjustment.entity.ts]()

**Sources:** [packages/core/src/service/services/stock-movement.service.ts](), [packages/core/e2e/stock-control.e2e-spec.ts:163-238]()

## Service Interaction Patterns

### Order Item Addition Flow

```mermaid
sequenceDiagram
    participant Resolver as shop-order.resolver.ts
    participant OrderService as OrderService
    participant OrderModifier as OrderModifier
    participant StockMovement as StockMovementService
    participant OrderCalc as OrderCalculator
    participant EventBus as EventBus
    
    Resolver->>OrderService: addItemToOrder(productVariantId, quantity)
    OrderService->>OrderModifier: getExistingOrderLine()
    OrderModifier-->>OrderService: orderLine
    OrderService->>OrderModifier: constrainQuantityToSaleable()
    OrderModifier->>ProductVariantService: getSaleableStockLevel()
    ProductVariantService-->>OrderModifier: availableQuantity
    OrderModifier-->>OrderService: correctedQuantity
    OrderService->>OrderModifier: updateOrderLineQuantity()
    OrderService->>OrderCalc: applyPriceAdjustments(order)
    OrderCalc-->>OrderService: updatedOrder
    OrderService->>EventBus: publish(OrderLineEvent)
    OrderService-->>Resolver: updatedOrder
```

**Sources:** [packages/core/src/service/services/order.service.ts:143-168](), [packages/core/src/service/helpers/order-modifier/order-modifier.ts:116-150]()

### Collection Filter Application

```mermaid
sequenceDiagram
    participant Event as ProductEvent/ProductVariantEvent
    participant CollectionService as CollectionService
    participant JobQueue as apply-collection-filters
    participant Filter as CollectionFilter
    participant DB as Database
    
    Event->>CollectionService: onModuleInit() subscription
    CollectionService->>CollectionService: debounceTime(50ms)
    CollectionService->>JobQueue: add(applyFiltersJob)
    
    Note over JobQueue: Background processing
    JobQueue->>CollectionService: process job
    CollectionService->>Filter: apply(queryBuilder, args)
    Filter->>DB: build filtered query
    DB-->>Filter: matching variant IDs
    CollectionService->>DB: update collection.productVariants
    CollectionService->>EventBus: publish(CollectionModificationEvent)
```

**Sources:** [packages/core/src/service/services/collection.service.ts:104-145](), [packages/core/src/service/services/collection.service.ts:127-160]()

## State Machines

State machines enforce valid transitions and execute lifecycle hooks for orders, payments, and fulfillments.

### State Machine Architecture

```mermaid
graph TB
    StateMachine["FSM<State, Data><br/>(finite-state-machine.ts)"]
    Config["StateMachineConfig<br/>transitions<br/>onTransitionStart<br/>onTransitionEnd<br/>onError"]
    
    OrderStateMachine["OrderStateMachine"] --> StateMachine
    PaymentStateMachine["PaymentStateMachine"] --> StateMachine
    FulfillmentStateMachine["FulfillmentStateMachine"] --> StateMachine
    RefundStateMachine["RefundStateMachine"] --> StateMachine
    
    OrderStateMachine --> OrderProcess["OrderProcess[]<br/>(from VendureConfig)"]
    Config --> OrderProcess
    
    OrderProcess --> CustomTransitions["Custom Transitions"]
    OrderProcess --> Hooks["onTransitionStart()<br/>onTransitionEnd()<br/>onTransitionError()"]
```

| State Machine | Entity | Location |
|---------------|--------|----------|
| `OrderStateMachine` | `Order` | [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:17]() |
| `PaymentStateMachine` | `Payment` | [packages/core/src/service/helpers/payment-state-machine/payment-state.ts]() |
| `FulfillmentStateMachine` | `Fulfillment` | [packages/core/src/service/helpers/fulfillment-state-machine/fulfillment-state.ts]() |
| `RefundStateMachine` | `Refund` | [packages/core/src/service/helpers/refund-state-machine/refund-state-machine.ts]() |

**Sources:** [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:16-98](), [packages/core/src/service/helpers/order-state-machine/order-state.ts:1-80]()

### Order State Transitions

```mermaid
stateDiagram-v2
    [*] --> Created
    Created --> AddingItems
    AddingItems --> ArrangingPayment
    AddingItems --> Cancelled
    ArrangingPayment --> PaymentAuthorized
    ArrangingPayment --> PaymentSettled
    ArrangingPayment --> AddingItems
    ArrangingPayment --> Cancelled
    PaymentAuthorized --> PaymentSettled
    PaymentAuthorized --> Cancelled
    PaymentSettled --> PartiallyShipped
    PaymentSettled --> Shipped
    PaymentSettled --> PartiallyDelivered
    PaymentSettled --> Delivered
    PaymentSettled --> Cancelled
    PaymentSettled --> Modifying
    PartiallyShipped --> Shipped
    PartiallyShipped --> PartiallyDelivered
    PartiallyShipped --> Cancelled
    Shipped --> PartiallyDelivered
    Shipped --> Delivered
    Shipped --> Cancelled
    PartiallyDelivered --> Delivered
    PartiallyDelivered --> Cancelled
    Modifying --> ArrangingAdditionalPayment
    ArrangingAdditionalPayment --> PaymentSettled
    ArrangingAdditionalPayment --> Modifying
```

**Transition Methods:**
- `OrderStateMachine.transition()`: Validates and executes transition [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:38-43]()
- `OrderStateMachine.canTransition()`: Checks if transition is valid [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:29-31]()
- `OrderStateMachine.getNextStates()`: Returns valid next states [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:33-36]()

**Sources:** [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:16-98](), [packages/core/e2e/order.e2e-spec.ts:201-216]()

## Helper Services and Utilities

Services leverage specialized helper classes for complex operations:

1. **Calculation Helpers**: Encapsulate complex pricing, tax, and shipping calculations
   - `OrderCalculator` [packages/core/src/service/helpers/order-calculator/order-calculator.ts]()
   - `ShippingCalculator` [packages/core/src/service/helpers/shipping-calculator/shipping-calculator.ts]()
   - `ProductPriceApplicator` [packages/core/src/service/helpers/product-price-applicator/product-price-applicator.ts]()

2. **Query Helpers**: Build type-safe, filtered database queries
   - `ListQueryBuilder` [packages/core/src/service/helpers/list-query-builder/list-query-builder.ts]()

3. **Translation Helpers**: Handle multi-language entities
   - `TranslatableSaver` [packages/core/src/service/helpers/translatable-saver/translatable-saver.ts]()
   - `TranslatorService` [packages/core/src/service/helpers/translator/translator.service.ts]()
   - `LocaleStringHydrator` [packages/core/src/service/helpers/locale-string-hydrator/locale-string-hydrator.ts]()

4. **Validation Helpers**: Enforce business rules
   - `SlugValidator` [packages/core/src/service/helpers/slug-validator/slug-validator.ts]()

**Sources:** [packages/core/src/service/services/order.service.ts:144-168](), [packages/core/src/service/services/product.service.ts:59-72](), [packages/core/src/service/helpers/order-calculator/order-calculator.ts]()

## Event-Driven Architecture

Services publish domain events via `EventBus` to enable reactive behaviors:

**Common Events:**
- `OrderEvent`: Order created, updated, deleted [packages/core/src/event-bus/events/order-event.ts]()
- `OrderStateTransitionEvent`: Order state changed [packages/core/src/event-bus/events/order-state-transition-event.ts]()
- `OrderLineEvent`: Order line created, updated, deleted [packages/core/src/event-bus/events/order-line-event.ts]()
- `ProductEvent`: Product created, updated, deleted [packages/core/src/event-bus/events/product-event.ts]()
- `ProductVariantEvent`: Variant created, updated [packages/core/src/event-bus/events/product-variant-event.ts]()
- `CollectionModificationEvent`: Collection contents changed [packages/core/src/event-bus/events/collection-modification-event.ts]()

**Sources:** [packages/core/src/service/services/order.service.ts:100-106](), [packages/core/src/service/services/collection.service.ts:104-125]()

---

# Page: Order Management

# Order Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/e2e/fixtures/test-payment-methods.ts](packages/core/e2e/fixtures/test-payment-methods.ts)
- [packages/core/e2e/graphql/shop-definitions.ts](packages/core/e2e/graphql/shop-definitions.ts)
- [packages/core/e2e/order-modification.e2e-spec.ts](packages/core/e2e/order-modification.e2e-spec.ts)
- [packages/core/e2e/order-promotion.e2e-spec.ts](packages/core/e2e/order-promotion.e2e-spec.ts)
- [packages/core/e2e/order.e2e-spec.ts](packages/core/e2e/order.e2e-spec.ts)
- [packages/core/e2e/shop-order.e2e-spec.ts](packages/core/e2e/shop-order.e2e-spec.ts)
- [packages/core/e2e/stock-control.e2e-spec.ts](packages/core/e2e/stock-control.e2e-spec.ts)
- [packages/core/src/api/resolvers/admin/channel.resolver.ts](packages/core/src/api/resolvers/admin/channel.resolver.ts)
- [packages/core/src/api/resolvers/admin/order.resolver.ts](packages/core/src/api/resolvers/admin/order.resolver.ts)
- [packages/core/src/api/resolvers/admin/promotion.resolver.ts](packages/core/src/api/resolvers/admin/promotion.resolver.ts)
- [packages/core/src/api/resolvers/admin/seller.resolver.ts](packages/core/src/api/resolvers/admin/seller.resolver.ts)
- [packages/core/src/api/resolvers/admin/shipping-method.resolver.ts](packages/core/src/api/resolvers/admin/shipping-method.resolver.ts)
- [packages/core/src/api/resolvers/entity/order-entity.resolver.ts](packages/core/src/api/resolvers/entity/order-entity.resolver.ts)
- [packages/core/src/api/resolvers/shop/shop-order.resolver.ts](packages/core/src/api/resolvers/shop/shop-order.resolver.ts)
- [packages/core/src/api/schema/admin-api/channel.api.graphql](packages/core/src/api/schema/admin-api/channel.api.graphql)
- [packages/core/src/api/schema/admin-api/order.api.graphql](packages/core/src/api/schema/admin-api/order.api.graphql)
- [packages/core/src/api/schema/admin-api/shipping-method.api.graphql](packages/core/src/api/schema/admin-api/shipping-method.api.graphql)
- [packages/core/src/api/schema/common/channel.type.graphql](packages/core/src/api/schema/common/channel.type.graphql)
- [packages/core/src/api/schema/common/order.type.graphql](packages/core/src/api/schema/common/order.type.graphql)
- [packages/core/src/config/payment/dummy-payment-method-handler.ts](packages/core/src/config/payment/dummy-payment-method-handler.ts)
- [packages/core/src/config/payment/example-payment-method-handler.ts](packages/core/src/config/payment/example-payment-method-handler.ts)
- [packages/core/src/config/payment/payment-method-eligibility-checker.ts](packages/core/src/config/payment/payment-method-eligibility-checker.ts)
- [packages/core/src/config/payment/payment-method-handler.ts](packages/core/src/config/payment/payment-method-handler.ts)
- [packages/core/src/entity/order-line/order-line.entity.ts](packages/core/src/entity/order-line/order-line.entity.ts)
- [packages/core/src/entity/order/order.entity.ts](packages/core/src/entity/order/order.entity.ts)
- [packages/core/src/service/helpers/order-calculator/order-calculator.spec.ts](packages/core/src/service/helpers/order-calculator/order-calculator.spec.ts)
- [packages/core/src/service/helpers/order-calculator/order-calculator.ts](packages/core/src/service/helpers/order-calculator/order-calculator.ts)
- [packages/core/src/service/helpers/order-modifier/order-modifier.ts](packages/core/src/service/helpers/order-modifier/order-modifier.ts)
- [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts](packages/core/src/service/helpers/order-state-machine/order-state-machine.ts)
- [packages/core/src/service/helpers/order-state-machine/order-state.ts](packages/core/src/service/helpers/order-state-machine/order-state.ts)
- [packages/core/src/service/helpers/utils/order-utils.spec.ts](packages/core/src/service/helpers/utils/order-utils.spec.ts)
- [packages/core/src/service/helpers/utils/order-utils.ts](packages/core/src/service/helpers/utils/order-utils.ts)
- [packages/core/src/service/services/fulfillment.service.ts](packages/core/src/service/services/fulfillment.service.ts)
- [packages/core/src/service/services/order-testing.service.ts](packages/core/src/service/services/order-testing.service.ts)
- [packages/core/src/service/services/order.service.ts](packages/core/src/service/services/order.service.ts)
- [packages/core/src/service/services/payment-method.service.ts](packages/core/src/service/services/payment-method.service.ts)
- [packages/core/src/service/services/payment.service.ts](packages/core/src/service/services/payment.service.ts)
- [packages/core/src/service/services/promotion.service.ts](packages/core/src/service/services/promotion.service.ts)
- [packages/core/src/service/services/shipping-method.service.ts](packages/core/src/service/services/shipping-method.service.ts)
- [packages/core/src/service/services/stock-movement.service.ts](packages/core/src/service/services/stock-movement.service.ts)

</details>



## Purpose and Scope

This document covers the order management system in Vendure, including order creation, lifecycle, state transitions, and core operations. Order management handles the complete workflow from initial cart creation through payment and fulfillment.

For detailed information on specific aspects:
- Order state transitions and the state machine: see [Order State Machine](#4.1.1)
- Payment processing and settlement: see [Payment Processing](#4.1.2)  
- Post-completion order modifications: see [Order Modification](#4.1.3)

---

## System Architecture

The order management system is built around `OrderService` as the central orchestrator, coordinating with specialized helpers and related services to manage the complete order lifecycle.

### Core Components

```mermaid
graph TB
    subgraph "Core Service Layer"
        OrderService["OrderService<br/>(order.service.ts)"]
    end
    
    subgraph "Helper Components"
        OrderStateMachine["OrderStateMachine<br/>State Transitions"]
        OrderModifier["OrderModifier<br/>Content Modification"]
        OrderCalculator["OrderCalculator<br/>Price Calculation"]
        OrderMerger["OrderMerger<br/>Order Merging"]
        ShippingCalculator["ShippingCalculator<br/>Shipping Costs"]
    end
    
    subgraph "Related Services"
        PaymentService["PaymentService<br/>Payment Processing"]
        FulfillmentService["FulfillmentService<br/>Order Fulfillment"]
        StockMovementService["StockMovementService<br/>Inventory Tracking"]
        CustomerService["CustomerService<br/>Customer Data"]
        PromotionService["PromotionService<br/>Discounts & Promotions"]
    end
    
    subgraph "Data Layer"
        OrderEntity["Order Entity<br/>order.entity.ts"]
        OrderLineEntity["OrderLine Entity<br/>order-line.entity.ts"]
        PaymentEntity["Payment Entity"]
        FulfillmentEntity["Fulfillment Entity"]
    end
    
    OrderService --> OrderStateMachine
    OrderService --> OrderModifier
    OrderService --> OrderCalculator
    OrderService --> OrderMerger
    OrderService --> ShippingCalculator
    
    OrderService --> PaymentService
    OrderService --> FulfillmentService
    OrderService --> StockMovementService
    OrderService --> CustomerService
    OrderService --> PromotionService
    
    OrderService --> OrderEntity
    OrderService --> OrderLineEntity
    OrderEntity --> PaymentEntity
    OrderEntity --> FulfillmentEntity
```

**Sources:** [packages/core/src/service/services/order.service.ts:143-168](), [packages/core/src/service/helpers/order-modifier/order-modifier.ts:86-101]()

---

## Order Lifecycle

Orders progress through a series of states managed by the `OrderStateMachine`. The default process defines the following state flow:

```mermaid
stateDiagram-v2
    [*] --> Created
    Created --> AddingItems: "transitionToState"
    Created --> Draft: "createDraft"
    
    AddingItems --> ArrangingPayment: "Customer proceeds to checkout"
    AddingItems --> Cancelled: "Cancel order"
    
    ArrangingPayment --> PaymentAuthorized: "Payment authorized"
    ArrangingPayment --> AddingItems: "Back to cart"
    ArrangingPayment --> Cancelled: "Cancel order"
    
    PaymentAuthorized --> PaymentSettled: "Payment settled"
    PaymentAuthorized --> Cancelled: "Cancel order"
    
    PaymentSettled --> PartiallyShipped: "Some items fulfilled"
    PaymentSettled --> Shipped: "All items fulfilled"
    PaymentSettled --> Modifying: "Begin modification"
    
    PartiallyShipped --> Shipped: "Remaining items fulfilled"
    PartiallyShipped --> PartiallyDelivered: "Some items delivered"
    
    Shipped --> PartiallyDelivered: "Some items delivered"
    Shipped --> Delivered: "All items delivered"
    
    PartiallyDelivered --> Delivered: "Remaining items delivered"
    
    Modifying --> ArrangingAdditionalPayment: "Additional payment needed"
    Modifying --> PaymentSettled: "Modification complete"
    
    ArrangingAdditionalPayment --> PaymentSettled: "Additional payment settled"
    
    Delivered --> [*]
    Cancelled --> [*]
    Draft --> [*]
```

**Sources:** [packages/core/src/service/helpers/order-state-machine/order-state.ts:42-48](), [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:17-98]()

### State Definitions

| State | Description | Active Flag |
|-------|-------------|-------------|
| `Created` | Initial state after order creation | `true` |
| `Draft` | Administrative draft order | `false` |
| `AddingItems` | Customer building cart | `true` |
| `ArrangingPayment` | Customer at checkout | `true` |
| `PaymentAuthorized` | Payment authorized but not settled | `false` |
| `PaymentSettled` | Payment completed | `false` |
| `PartiallyShipped` | Some items fulfilled | `false` |
| `Shipped` | All items fulfilled | `false` |
| `PartiallyDelivered` | Some items delivered | `false` |
| `Delivered` | All items delivered | `false` |
| `Modifying` | Order being modified after completion | `false` |
| `ArrangingAdditionalPayment` | Awaiting additional payment after modification | `false` |
| `Cancelled` | Order cancelled | `false` |

**Sources:** [packages/core/src/service/helpers/order-state-machine/order-state.ts:1-61](), [packages/core/src/entity/order/order.entity.ts:72-82]()

---

## Core Operations

### Order Creation and Item Management

The `OrderService` provides methods for creating and managing order contents. Items can be added individually or in bulk for efficiency.

#### Creating Orders

```mermaid
sequenceDiagram
    participant Client
    participant OrderService
    participant OrderStateMachine
    participant Database
    
    Client->>OrderService: create(ctx, userId?)
    OrderService->>Database: Create empty Order entity
    OrderService->>OrderStateMachine: transitionToState('AddingItems')
    OrderStateMachine->>Database: Update order.state
    OrderService->>Client: Return Order
```

**Key Methods:**
- `create(ctx, userId?)` - Creates a new regular order [packages/core/src/service/services/order.service.ts:449-466]()
- `createDraft(ctx)` - Creates a draft order for admin use [packages/core/src/service/services/order.service.ts:468-480]()
- `createEmptyOrderEntity(ctx)` - Initializes order entity [packages/core/src/service/services/order.service.ts:482-497]()

**Sources:** [packages/core/src/service/services/order.service.ts:449-497]()

#### Adding Items

The system supports both single-item and bulk-item additions. The bulk method (`addItemsToOrder`) is more efficient as it fetches the order once and applies price adjustments once at the end.

```mermaid
graph LR
    subgraph "addItemsToOrder Flow"
        A["Validate quantities<br/>and state"] --> B["Get/Create OrderLines"]
        B --> C["Update quantities"]
        C --> D["Stock allocation"]
        D --> E["Apply price adjustments"]
        E --> F["Save and return"]
    end
```

**Key Methods:**
- `addItemToOrder(ctx, orderId, productVariantId, quantity, customFields, relations)` - Adds single item [packages/core/src/service/services/order.service.ts:566-585]()
- `addItemsToOrder(ctx, orderId, items, relations)` - Adds multiple items efficiently [packages/core/src/service/services/order.service.ts:598-710]()
- `adjustOrderLine(ctx, orderId, orderLineId, quantity, customFields, relations)` - Adjusts existing line [packages/core/src/service/services/order.service.ts:718-737]()
- `adjustOrderLines(ctx, orderId, lines, relations)` - Bulk adjust lines [packages/core/src/service/services/order.service.ts:749-854]()

**Sources:** [packages/core/src/service/services/order.service.ts:566-854]()

#### Stock Constraint Enforcement

When adding items, the `OrderModifier.constrainQuantityToSaleable()` method ensures requested quantities don't exceed available stock:

**Sources:** [packages/core/src/service/helpers/order-modifier/order-modifier.ts:116-132]()

### OrderLine Management

`OrderLine` entities represent individual line items in an order. The system handles custom fields to allow different OrderLines for the same ProductVariant with different customizations.

```mermaid
graph TB
    A["Add Item Request"] --> B{"Existing OrderLine<br/>with matching<br/>customFields?"}
    B -->|Yes| C["Update quantity<br/>on existing line"]
    B -->|No| D["Create new OrderLine"]
    C --> E["Apply price adjustments"]
    D --> E
    E --> F["Return updated Order"]
```

**Key Methods:**
- `getOrCreateOrderLine(ctx, order, productVariantId, customFields)` - Gets existing or creates new line [packages/core/src/service/helpers/order-modifier/order-modifier.ts:160-206]()
- `getExistingOrderLine(ctx, order, productVariantId, customFields)` - Finds matching line [packages/core/src/service/helpers/order-modifier/order-modifier.ts:139-153]()
- `updateOrderLineQuantity(ctx, orderLine, quantity, order)` - Updates line quantity [packages/core/src/service/helpers/order-modifier/order-modifier.ts:214-249]()

**Sources:** [packages/core/src/service/helpers/order-modifier/order-modifier.ts:139-249]()

---

## Payment Integration

The order management system coordinates with `PaymentService` to handle payment processing. Orders can have multiple payments, supporting partial payments and payment failures.

### Payment Workflow

```mermaid
sequenceDiagram
    participant Shop as Shop API
    participant OrderService
    participant PaymentService
    participant PaymentHandler
    participant OrderStateMachine
    
    Shop->>OrderService: addPaymentToOrder(orderId, input)
    OrderService->>PaymentService: createPayment(ctx, order, amount, method, metadata)
    PaymentService->>PaymentHandler: createPayment()
    PaymentHandler->>PaymentService: CreatePaymentResult
    PaymentService->>OrderService: Payment entity
    OrderService->>OrderStateMachine: Update order state based on payment state
    OrderStateMachine->>OrderService: Updated order
    OrderService->>Shop: Order with payment
```

**Key Methods:**
- `addPaymentToOrder(ctx, orderId, input)` - Adds payment to order [packages/core/src/service/services/order.service.ts:1217-1336]()
- `settlePayment(ctx, paymentId)` - Settles authorized payment [packages/core/src/service/services/order.service.ts:1502-1520]()
- `transitionPaymentToState(ctx, paymentId, state)` - Manually transition payment state [packages/core/src/service/services/order.service.ts:1522-1553]()

**Sources:** [packages/core/src/service/services/order.service.ts:1217-1553](), [packages/core/src/service/services/payment.service.ts:104-148]()

### Payment States and Order Transitions

Payment state affects order state transitions:

| Payment State | Resulting Order State |
|---------------|----------------------|
| `Settled` (single-step) | `PaymentSettled` |
| `Authorized` (two-step) | `PaymentAuthorized` |
| `Declined` | Remains in `ArrangingPayment` |
| `Error` | Remains in `ArrangingPayment` |

**Sources:** [packages/core/src/service/services/order.service.ts:1217-1336]()

---

## Fulfillment and Delivery

Once payment is settled, orders can be fulfilled. The system tracks fulfillments and transitions orders through shipping and delivery states.

### Fulfillment Creation

```mermaid
graph TB
    A["Admin creates<br/>fulfillment"] --> B["FulfillmentService.create()"]
    B --> C["Validate OrderLines<br/>not already fulfilled"]
    C --> D["Create Sale<br/>stock movements"]
    D --> E["Create Fulfillment entity"]
    E --> F["Update Order state"]
    F --> G{"All items<br/>fulfilled?"}
    G -->|Yes| H["Transition to 'Shipped'"]
    G -->|No| I["Transition to 'PartiallyShipped'"]
```

**Key Methods:**
- `createFulfillment(ctx, input)` - Creates fulfillment for order lines [packages/core/src/service/services/order.service.ts:1405-1500]()
- `transitionFulfillmentToState(ctx, fulfillmentId, state)` - Updates fulfillment state [packages/core/src/service/services/order.service.ts:1569-1593]()

**Sources:** [packages/core/src/service/services/order.service.ts:1405-1593](), [packages/core/src/service/services/fulfillment.service.ts:50-147]()

### Stock Movements

The order lifecycle creates various stock movement types:

| Movement Type | When Created | Effect |
|---------------|--------------|--------|
| `Allocation` | Order placed (payment authorized/settled) | Reserves stock, increments `stockAllocated` |
| `Sale` | Fulfillment created | Decreases `stockOnHand` |
| `Cancellation` | Fulfilled items cancelled | Increases `stockOnHand` |
| `Release` | Allocated items cancelled | Decreases `stockAllocated` |

**Sources:** [packages/core/src/service/services/stock-movement.service.ts:139-275]()

---

## Order Cancellation and Refunds

Orders can be cancelled fully or partially. The system handles stock releases and refund processing.

### Cancellation Flow

```mermaid
graph TB
    A["Cancel Order Request"] --> B{"Order active?"}
    B -->|Yes| C["Error: Cannot cancel<br/>active order"]
    B -->|No| D["Process OrderLine<br/>cancellations"]
    D --> E["Create Release<br/>stock movements"]
    E --> F["Create Cancellation<br/>stock movements"]
    F --> G["Update OrderLine<br/>quantities"]
    G --> H["Optionally cancel<br/>shipping charges"]
    H --> I["Recalculate totals"]
    I --> J["Create history entry"]
```

**Key Methods:**
- `cancelOrder(ctx, input)` - Cancels entire order or specific lines [packages/core/src/service/services/order.service.ts:1357-1403]()
- `cancelOrderByOrderLines(ctx, input, lineInputs)` - Internal cancellation logic [packages/core/src/service/helpers/order-modifier/order-modifier.ts:251-374]()

**Sources:** [packages/core/src/service/services/order.service.ts:1357-1403](), [packages/core/src/service/helpers/order-modifier/order-modifier.ts:251-374]()

### Refund Processing

```mermaid
sequenceDiagram
    participant Admin
    participant OrderService
    participant PaymentService
    participant PaymentHandler
    participant RefundStateMachine
    
    Admin->>OrderService: refundOrder(input)
    OrderService->>PaymentService: createRefund(ctx, input, order, payment)
    PaymentService->>PaymentHandler: createRefund()
    PaymentHandler->>PaymentService: CreateRefundResult
    PaymentService->>RefundStateMachine: transition(refund, state)
    RefundStateMachine->>PaymentService: Updated refund
    PaymentService->>OrderService: Refund entity
    OrderService->>Admin: RefundOrderResult
```

**Key Methods:**
- `refundOrder(ctx, input)` - Creates refund for order [packages/core/src/service/services/order.service.ts:1595-1608]()
- `settleRefund(ctx, input)` - Settles pending refund [packages/core/src/service/services/order.service.ts:1610-1615]()

**Sources:** [packages/core/src/service/services/order.service.ts:1595-1615](), [packages/core/src/service/services/payment.service.ts:224-300]()

---

## Multi-Channel Considerations

Orders are associated with one or more `Channel` entities, enabling multi-tenant and multi-storefront scenarios.

### Channel Assignment

Orders are automatically assigned to the current channel during creation:

**Sources:** [packages/core/src/service/services/order.service.ts:457-458]()

### Channel-Specific Data

Certain order-related data varies by channel:

- **ProductVariant Prices**: Different prices per channel [packages/core/src/service/services/order.service.ts:280-290]()
- **Stock Levels**: Managed per channel via `MultiChannelStockLocationStrategy`
- **Promotions**: Active promotions are channel-specific [packages/core/src/service/services/promotion.service.ts:87-91]()
- **Shipping Methods**: Eligible methods filtered by channel

**Sources:** [packages/core/src/service/services/order.service.ts:280-290](), [packages/core/src/service/services/promotion.service.ts:84-91]()

---

## API Integration Points

The order management system is exposed through both Shop and Admin GraphQL APIs.

### Shop API Resolver

The `ShopOrderResolver` provides customer-facing operations:

**Key Mutations:**
- `addItemToOrder` - Add item to active order [packages/core/src/api/resolvers/shop/shop-order.resolver.ts:334-353]()
- `addItemsToOrder` - Add multiple items efficiently [packages/core/src/api/resolvers/shop/shop-order.resolver.ts:358-375]()
- `adjustOrderLine` - Adjust line quantity [packages/core/src/api/resolvers/shop/shop-order.resolver.ts:380-395]()
- `removeOrderLine` - Remove line from order [packages/core/src/api/resolvers/shop/shop-order.resolver.ts:397-412]()
- `setOrderShippingAddress` - Set shipping address [packages/core/src/api/resolvers/shop/shop-order.resolver.ts:149-163]()
- `setOrderShippingMethod` - Select shipping method [packages/core/src/api/resolvers/shop/shop-order.resolver.ts:261-275]()
- `addPaymentToOrder` - Add payment [packages/core/src/api/resolvers/shop/shop-order.resolver.ts:444-459]()

**Sources:** [packages/core/src/api/resolvers/shop/shop-order.resolver.ts:1-522]()

### Admin API Resolver

The `OrderResolver` provides administrative operations:

**Key Mutations:**
- `settlePayment` - Settle authorized payment [packages/core/src/api/resolvers/admin/order.resolver.ts:78-83]()
- `cancelPayment` - Cancel payment [packages/core/src/api/resolvers/admin/order.resolver.ts:86-93]()
- `addFulfillmentToOrder` - Create fulfillment [packages/core/src/api/resolvers/admin/order.resolver.ts:98-103]()
- `cancelOrder` - Cancel order [packages/core/src/api/resolvers/admin/order.resolver.ts:108-113]()
- `refundOrder` - Create refund [packages/core/src/api/resolvers/admin/order.resolver.ts:118-123]()
- `modifyOrder` - Modify completed order [packages/core/src/api/resolvers/admin/order.resolver.ts:160-165]()
- `transitionOrderToState` - Manually transition state [packages/core/src/api/resolvers/admin/order.resolver.ts:146-151]()

**Sources:** [packages/core/src/api/resolvers/admin/order.resolver.ts:1-205]()

---

## Order Interceptors

The system provides extension points via `OrderInterceptor` to implement custom validation or business logic:

```mermaid
graph LR
    A["Order Operation"] --> B{"willAddItemToOrder?"}
    B -->|Interceptor returns error| C["Return error to client"]
    B -->|No error| D{"willAdjustOrderLine?"}
    D -->|Interceptor returns error| C
    D -->|No error| E{"willRemoveItemFromOrder?"}
    E -->|Interceptor returns error| C
    E -->|No error| F["Continue operation"]
```

**Interceptor Methods:**
- `willAddItemToOrder(ctx, order, args)` - Called before adding item [packages/core/src/service/services/order.service.ts:661-672]()
- `willAdjustOrderLine(ctx, order, args)` - Called before adjusting line [packages/core/src/service/services/order.service.ts:771-783]()
- `willRemoveItemFromOrder(ctx, order, orderLine)` - Called before removing line [packages/core/src/service/services/order.service.ts:892-898]()

**Sources:** [packages/core/src/service/services/order.service.ts:661-898]()

---

## Configuration and Limits

Order management behavior can be configured via `VendureConfig.orderOptions`:

| Option | Type | Description |
|--------|------|-------------|
| `orderItemsLimit` | `number` | Maximum total items per order |
| `orderLineItemsLimit` | `number` | Maximum items per order line |
| `orderCodeStrategy` | `OrderCodeStrategy` | Strategy for generating order codes |
| `orderPlacedStrategy` | `OrderPlacedStrategy` | Determines when order becomes inactive |
| `orderInterceptors` | `OrderInterceptor[]` | Custom validation hooks |
| `process` | `OrderProcess[]` | Custom state machine processes |

**Sources:** [packages/core/src/service/services/order.service.ts:396-429](), [packages/core/e2e/shop-order.e2e-spec.ts:117-119]()

---

## Order History Tracking

All significant order events are tracked via `HistoryEntry` entities:

**Common History Entry Types:**
- `ORDER_STATE_TRANSITION` - State changes
- `ORDER_PAYMENT_TRANSITION` - Payment state changes
- `ORDER_FULFILLMENT` - Fulfillment created
- `ORDER_CANCELLATION` - Order cancelled
- `ORDER_REFUND_TRANSITION` - Refund state changes
- `ORDER_MODIFIED` - Order modification completed

**Sources:** [packages/core/src/service/services/order.service.ts:23-39](), [packages/core/e2e/order.e2e-spec.ts:64-70]()

---

## Draft Orders

The system supports draft orders for administrative purposes, allowing staff to build orders on behalf of customers:

**Draft Order Operations:**
- `createDraftOrder` - Create empty draft [packages/core/src/api/schema/admin-api/order.api.graphql:42]()
- `deleteDraftOrder` - Delete draft [packages/core/src/api/schema/admin-api/order.api.graphql:44]()
- `addItemToDraftOrder` - Add item [packages/core/src/api/schema/admin-api/order.api.graphql:46]()
- `adjustDraftOrderLine` - Adjust line [packages/core/src/api/schema/admin-api/order.api.graphql:48]()
- `setCustomerForDraftOrder` - Assign customer [packages/core/src/api/schema/admin-api/order.api.graphql:51-55]()

Draft orders have `active = false` and remain in the `Draft` state until transitioned by an administrator.

**Sources:** [packages/core/src/api/schema/admin-api/order.api.graphql:42-72](), [packages/core/src/service/services/order.service.ts:468-480]()

---

# Page: Order State Machine

# Order State Machine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/e2e/fixtures/test-payment-methods.ts](packages/core/e2e/fixtures/test-payment-methods.ts)
- [packages/core/e2e/graphql/shop-definitions.ts](packages/core/e2e/graphql/shop-definitions.ts)
- [packages/core/e2e/order-modification.e2e-spec.ts](packages/core/e2e/order-modification.e2e-spec.ts)
- [packages/core/e2e/order-promotion.e2e-spec.ts](packages/core/e2e/order-promotion.e2e-spec.ts)
- [packages/core/e2e/order.e2e-spec.ts](packages/core/e2e/order.e2e-spec.ts)
- [packages/core/e2e/shop-order.e2e-spec.ts](packages/core/e2e/shop-order.e2e-spec.ts)
- [packages/core/e2e/stock-control.e2e-spec.ts](packages/core/e2e/stock-control.e2e-spec.ts)
- [packages/core/src/api/resolvers/admin/channel.resolver.ts](packages/core/src/api/resolvers/admin/channel.resolver.ts)
- [packages/core/src/api/resolvers/admin/order.resolver.ts](packages/core/src/api/resolvers/admin/order.resolver.ts)
- [packages/core/src/api/resolvers/admin/promotion.resolver.ts](packages/core/src/api/resolvers/admin/promotion.resolver.ts)
- [packages/core/src/api/resolvers/admin/seller.resolver.ts](packages/core/src/api/resolvers/admin/seller.resolver.ts)
- [packages/core/src/api/resolvers/admin/shipping-method.resolver.ts](packages/core/src/api/resolvers/admin/shipping-method.resolver.ts)
- [packages/core/src/api/resolvers/entity/order-entity.resolver.ts](packages/core/src/api/resolvers/entity/order-entity.resolver.ts)
- [packages/core/src/api/resolvers/shop/shop-order.resolver.ts](packages/core/src/api/resolvers/shop/shop-order.resolver.ts)
- [packages/core/src/api/schema/admin-api/channel.api.graphql](packages/core/src/api/schema/admin-api/channel.api.graphql)
- [packages/core/src/api/schema/admin-api/order.api.graphql](packages/core/src/api/schema/admin-api/order.api.graphql)
- [packages/core/src/api/schema/admin-api/shipping-method.api.graphql](packages/core/src/api/schema/admin-api/shipping-method.api.graphql)
- [packages/core/src/api/schema/common/channel.type.graphql](packages/core/src/api/schema/common/channel.type.graphql)
- [packages/core/src/api/schema/common/order.type.graphql](packages/core/src/api/schema/common/order.type.graphql)
- [packages/core/src/config/payment/dummy-payment-method-handler.ts](packages/core/src/config/payment/dummy-payment-method-handler.ts)
- [packages/core/src/config/payment/example-payment-method-handler.ts](packages/core/src/config/payment/example-payment-method-handler.ts)
- [packages/core/src/config/payment/payment-method-eligibility-checker.ts](packages/core/src/config/payment/payment-method-eligibility-checker.ts)
- [packages/core/src/config/payment/payment-method-handler.ts](packages/core/src/config/payment/payment-method-handler.ts)
- [packages/core/src/entity/order-line/order-line.entity.ts](packages/core/src/entity/order-line/order-line.entity.ts)
- [packages/core/src/entity/order/order.entity.ts](packages/core/src/entity/order/order.entity.ts)
- [packages/core/src/service/helpers/order-calculator/order-calculator.spec.ts](packages/core/src/service/helpers/order-calculator/order-calculator.spec.ts)
- [packages/core/src/service/helpers/order-calculator/order-calculator.ts](packages/core/src/service/helpers/order-calculator/order-calculator.ts)
- [packages/core/src/service/helpers/order-modifier/order-modifier.ts](packages/core/src/service/helpers/order-modifier/order-modifier.ts)
- [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts](packages/core/src/service/helpers/order-state-machine/order-state-machine.ts)
- [packages/core/src/service/helpers/order-state-machine/order-state.ts](packages/core/src/service/helpers/order-state-machine/order-state.ts)
- [packages/core/src/service/helpers/utils/order-utils.spec.ts](packages/core/src/service/helpers/utils/order-utils.spec.ts)
- [packages/core/src/service/helpers/utils/order-utils.ts](packages/core/src/service/helpers/utils/order-utils.ts)
- [packages/core/src/service/services/fulfillment.service.ts](packages/core/src/service/services/fulfillment.service.ts)
- [packages/core/src/service/services/order-testing.service.ts](packages/core/src/service/services/order-testing.service.ts)
- [packages/core/src/service/services/order.service.ts](packages/core/src/service/services/order.service.ts)
- [packages/core/src/service/services/payment-method.service.ts](packages/core/src/service/services/payment-method.service.ts)
- [packages/core/src/service/services/payment.service.ts](packages/core/src/service/services/payment.service.ts)
- [packages/core/src/service/services/promotion.service.ts](packages/core/src/service/services/promotion.service.ts)
- [packages/core/src/service/services/shipping-method.service.ts](packages/core/src/service/services/shipping-method.service.ts)
- [packages/core/src/service/services/stock-movement.service.ts](packages/core/src/service/services/stock-movement.service.ts)

</details>



## Purpose and Scope

The Order State Machine manages the lifecycle of an `Order` entity through a series of well-defined states and transitions. It enforces valid state changes, prevents invalid transitions, and provides hooks for custom business logic at each transition point. This system ensures orders progress correctly from creation through payment, fulfillment, and delivery or cancellation.

This document covers the order-level state machine. For payment-specific states, see [Payment Processing](#4.1.2). For fulfillment states, see the fulfillment system documentation.

**Sources:** [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:1-99](), [packages/core/src/service/helpers/order-state-machine/order-state.ts:1-61]()

---

## Core Order States

The base `OrderState` type defines the fundamental states that every order can be in. The system defines three base states, with additional states added by the `defaultOrderProcess`:

| State | Description |
|-------|-------------|
| `Created` | Initial state when an order is first instantiated |
| `Draft` | Order created via Admin API without activating it |
| `AddingItems` | Customer is actively adding items to their cart |
| `Cancelled` | Order has been cancelled (terminal state) |

The `defaultOrderProcess` extends these with:

| State | Description |
|-------|-------------|
| `ArrangingPayment` | Customer has proceeded to checkout |
| `PaymentAuthorized` | Payment has been authorized but not yet settled |
| `PaymentSettled` | Payment has been captured/settled |
| `PartiallyShipped` | Some order items have been shipped |
| `Shipped` | All items have been shipped |
| `PartiallyDelivered` | Some items have been delivered |
| `Delivered` | All items have been delivered (terminal state) |
| `Modifying` | Order is being modified post-completion |
| `ArrangingAdditionalPayment` | Additional payment needed after modification |

**Sources:** [packages/core/src/service/helpers/order-state-machine/order-state.ts:42-48](), [packages/core/src/entity/order/order.entity.ts:72-72]()

---

## Typical Order State Flow

The following diagram illustrates the standard progression of an order through the state machine:

Standard Order State Transitions
```mermaid
stateDiagram-v2
    [*] --> Created
    Created --> AddingItems: "OrderService.create()"
    Created --> Draft: "OrderService.createDraft()"
    
    AddingItems --> AddingItems: "addItemToOrder()"
    AddingItems --> ArrangingPayment: "transitionToState('ArrangingPayment')"
    AddingItems --> Cancelled: "cancelOrder()"
    
    ArrangingPayment --> PaymentAuthorized: "addPaymentToOrder() (Authorized)"
    ArrangingPayment --> AddingItems: "transitionToState('AddingItems')"
    
    PaymentAuthorized --> PaymentSettled: "settlePayment()"
    PaymentAuthorized --> Cancelled: "cancelOrder()"
    
    PaymentSettled --> PartiallyShipped: "createFulfillment() (Partial)"
    PaymentSettled --> Shipped: "createFulfillment() (Full)"
    PaymentSettled --> Modifying: "modifyOrder()"
    
    PartiallyShipped --> Shipped: "Fulfillment transitions"
    
    Shipped --> PartiallyDelivered: "transitionFulfillmentToState()"
    Shipped --> Delivered: "transitionFulfillmentToState()"
    
    PartiallyDelivered --> Delivered: "Complete Delivery"
    
    Modifying --> ArrangingAdditionalPayment: "Price Increase"
    Modifying --> PaymentSettled: "Price Decrease/No Change"
    
    ArrangingAdditionalPayment --> PaymentSettled: "addPaymentToOrder()"
    
    Delivered --> [*]
    Cancelled --> [*]
    
    Draft --> AddingItems: "transitionToState('AddingItems')"
```

**Sources:** [packages/core/src/service/helpers/order-state-machine/order-state.ts:7-40](), [packages/core/src/service/services/order.service.ts:460-466]()

---

## OrderStateMachine Architecture

### Class Structure

Order State Machine Code Entities
```mermaid
graph TB
    subgraph "Configuration Space"
        VendureConfig["VendureConfig"]
        OrderOptions["OrderOptions.process"]
        OrderProcess["OrderProcess Interface"]
    end
    
    subgraph "Logic Space"
        OrderStateMachine["OrderStateMachine Class"]
        FSM["FSM Utility Class"]
        StateMachineConfig["StateMachineConfig Type"]
    end
    
    subgraph "Execution Space"
        OrderService["OrderService"]
        Order["Order Entity"]
        RequestContext["RequestContext"]
    end
    
    VendureConfig --> OrderOptions
    OrderOptions --> OrderProcess
    OrderProcess --> OrderStateMachine
    
    OrderStateMachine --> StateMachineConfig
    OrderStateMachine --> FSM
    
    OrderService --> OrderStateMachine
    OrderService -- "updates" --> Order
    
    FSM -- "validates" --> Order
```

The `OrderStateMachine` class is responsible for:
- Merging all configured `OrderProcess` transition definitions [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:48-52]().
- Validating the transition graph for consistency [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:54-58]().
- Delegating actual transitions to the `FSM` class [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:39-41]().
- Coordinating lifecycle hooks (`onTransitionStart`, `onTransitionEnd`) across all registered processes [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:64-82]().

**Sources:** [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:16-98]()

---

## OrderStateMachine Class Methods

The `OrderStateMachine` provides the following public interface:

### `getInitialState()`
Returns `'Created'`, the starting state for all new orders.

**Source:** [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:25-27]()

### `canTransition(currentState, newState)`
Returns a boolean indicating whether transitioning from `currentState` to `newState` is allowed by the configured transition rules using the `FSM` utility.

**Source:** [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:29-31]()

### `getNextStates(order)`
Returns an array of all states that the given order can transition to from its current state.

**Source:** [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:33-36]()

### `transition(ctx, order, state)`
Attempts to transition the order to the specified state. It executes all `onTransitionStart` hooks; if any returns `false` or a `string`, the transition is aborted. On success, it updates `order.state` and runs `onTransitionEnd` hooks.

**Source:** [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:38-43]()

---

## OrderProcess Configuration

The state machine is configured via one or more `OrderProcess` objects passed to `VendureConfig.orderOptions.process`. Each `OrderProcess` defines:

### Transition Definitions
A `Transitions` object mapping state names to arrays of target states. Multiple definitions are merged during the `OrderStateMachine` initialization.

```typescript
// Example merge logic in OrderStateMachine
const allTransitions = orderProcesses.reduce(
    (transitions, process) =>
        mergeTransitionDefinitions(transitions, process.transitions as Transitions<any>),
    {} as Transitions<OrderState>,
);
```

**Source:** [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:48-52]()

### Lifecycle Hooks

| Hook | When Called | Return Value |
|------|-------------|--------------|
| `onTransitionStart` | Before attempting transition | `false` or `string` blocks transition |
| `onTransitionEnd` | After successful transition | Return value ignored |
| `onTransitionError` | When transition fails | Used for logging/cleanup |

**Sources:** [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:64-91](), [packages/core/src/service/helpers/order-state-machine/order-state.ts:50-60]()

---

## State Transitions in Practice

### Triggering Transitions from OrderService

The `OrderService` is the primary consumer of the `OrderStateMachine`. It wraps transitions in the `transitionToState` method which also handles persistence and event publishing.

Service Transition Data Flow
```mermaid
graph LR
    subgraph "OrderService Methods"
        OS_AddPayment["addPaymentToOrder()"]
        OS_Settle["settlePayment()"]
        OS_Cancel["cancelOrder()"]
        OS_Fulfill["createFulfillment()"]
    end
    
    subgraph "State Machine Logic"
        OSM_Transition["OrderStateMachine.transition()"]
        FSM_Logic["FSM.transitionTo()"]
    end
    
    subgraph "Persistence & Events"
        DB_Save["TransactionalConnection.save()"]
        EventBus["EventBus.publish(OrderStateTransitionEvent)"]
    end
    
    OS_AddPayment --> OSM_Transition
    OS_Settle --> OSM_Transition
    OS_Cancel --> OSM_Transition
    OS_Fulfill --> OSM_Transition
    
    OSM_Transition --> FSM_Logic
    FSM_Logic --> DB_Save
    DB_Save --> EventBus
```

**Sources:** [packages/core/src/service/services/order.service.ts:449-466](), [packages/core/src/service/services/order.service.ts:1011-1022]()

---

## State Validation and Error Handling

### Validation on Initialization

When the `OrderStateMachine` initializes, it validates the merged transition definitions using `validateTransitionDefinition`. This ensures that the state graph is valid and that an initial state exists.

**Source:** [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:54-61]()

### Runtime Transition Errors

When a transition fails (either because it is disallowed by the graph or blocked by an `onTransitionStart` hook):

1. The `onError` handler in `OrderStateMachine` is called [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:83-90]().
2. It throws an `IllegalOperationError` [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:91-94]().
3. In the GraphQL API, this is often caught and returned as an `OrderStateTransitionError` [packages/core/src/common/error/generated-graphql-shop-errors.ts:73]().

---

## Order State History

Every state transition is recorded as a `HistoryEntry`. This is handled within the `OrderService.transitionToState` method, which calls the `HistoryService` to create an entry of type `ORDER_STATE_TRANSITION`.

**Sources:** [packages/core/src/service/services/order.service.ts:1019-1022](), [packages/core/src/entity/history-entry/history-entry.entity.ts:23-23]()

---

## Integration with Other Systems

### Order Calculator
The `OrderCalculator` is invoked during transitions that might affect pricing (like moving back to `AddingItems` from `ArrangingPayment`). It applies taxes, promotions, and shipping calculations.

**Source:** [packages/core/src/service/helpers/order-calculator/order-calculator.ts:53-110]()

### Stock Management
Transitions to states like `PaymentSettled` or `Cancelled` trigger stock movements (Allocations, Sales, or Releases) via the `StockMovementService`.

**Source:** [packages/core/src/service/helpers/order-modifier/order-modifier.ts:93-93]()

### Promotions
Promotions are re-validated and applied during the `AddingItems` and `ArrangingPayment` states. Once an order is no longer active (placed), the promotions are "locked" to the order.

**Source:** [packages/core/src/service/services/promotion.service.ts:164-175]()

---

## Summary

The Order State Machine is a centralized logic provider that ensures the integrity of the order lifecycle. By combining a rigid state graph with flexible `OrderProcess` hooks, Vendure allows for complex e-commerce workflows (like multi-stage approvals or external ERP integrations) while maintaining a consistent core state.

**Sources:** [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:1-99](), [packages/core/src/service/services/order.service.ts:141-168]()

---

# Page: Payment Processing

# Payment Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/e2e/fixtures/test-payment-methods.ts](packages/core/e2e/fixtures/test-payment-methods.ts)
- [packages/core/e2e/graphql/shop-definitions.ts](packages/core/e2e/graphql/shop-definitions.ts)
- [packages/core/e2e/order-modification.e2e-spec.ts](packages/core/e2e/order-modification.e2e-spec.ts)
- [packages/core/e2e/order.e2e-spec.ts](packages/core/e2e/order.e2e-spec.ts)
- [packages/core/e2e/shop-order.e2e-spec.ts](packages/core/e2e/shop-order.e2e-spec.ts)
- [packages/core/e2e/stock-control.e2e-spec.ts](packages/core/e2e/stock-control.e2e-spec.ts)
- [packages/core/src/api/resolvers/admin/order.resolver.ts](packages/core/src/api/resolvers/admin/order.resolver.ts)
- [packages/core/src/api/resolvers/shop/shop-order.resolver.ts](packages/core/src/api/resolvers/shop/shop-order.resolver.ts)
- [packages/core/src/api/schema/admin-api/order.api.graphql](packages/core/src/api/schema/admin-api/order.api.graphql)
- [packages/core/src/config/payment/dummy-payment-method-handler.ts](packages/core/src/config/payment/dummy-payment-method-handler.ts)
- [packages/core/src/config/payment/example-payment-method-handler.ts](packages/core/src/config/payment/example-payment-method-handler.ts)
- [packages/core/src/config/payment/payment-method-eligibility-checker.ts](packages/core/src/config/payment/payment-method-eligibility-checker.ts)
- [packages/core/src/config/payment/payment-method-handler.ts](packages/core/src/config/payment/payment-method-handler.ts)
- [packages/core/src/service/helpers/order-modifier/order-modifier.ts](packages/core/src/service/helpers/order-modifier/order-modifier.ts)
- [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts](packages/core/src/service/helpers/order-state-machine/order-state-machine.ts)
- [packages/core/src/service/helpers/order-state-machine/order-state.ts](packages/core/src/service/helpers/order-state-machine/order-state.ts)
- [packages/core/src/service/helpers/utils/order-utils.spec.ts](packages/core/src/service/helpers/utils/order-utils.spec.ts)
- [packages/core/src/service/helpers/utils/order-utils.ts](packages/core/src/service/helpers/utils/order-utils.ts)
- [packages/core/src/service/services/fulfillment.service.ts](packages/core/src/service/services/fulfillment.service.ts)
- [packages/core/src/service/services/order.service.ts](packages/core/src/service/services/order.service.ts)
- [packages/core/src/service/services/payment.service.ts](packages/core/src/service/services/payment.service.ts)
- [packages/core/src/service/services/stock-movement.service.ts](packages/core/src/service/services/stock-movement.service.ts)

</details>



## Purpose and Scope

This document covers the payment processing system in Vendure, including payment creation, authorization, settlement, cancellation, and refunds. It explains the payment lifecycle, the `PaymentMethodHandler` extension system, and how payments integrate with the order workflow via the `OrderService` and `PaymentService`.

For information about the overall order lifecycle and state management, see [Order State Machine (4.1.1)](). For order modification and adjustments after payment, see [Order Modification (4.1.3)]().

---

## Payment Lifecycle Overview

Payments in Vendure follow a finite state machine pattern. The system supports both single-stage (immediate settlement) and two-stage (authorize then settle) payment flows, managed by the `PaymentStateMachine`.

### Payment States

| State | Description | Transitions To |
|-------|-------------|----------------|
| `Created` | Initial state when payment entity is created. | `Authorized`, `Settled`, `Declined`, `Error` |
| `Authorized` | Payment amount has been authorized but not captured. | `Settled`, `Cancelled`, `Error` |
| `Settled` | Payment has been captured/settled successfully. | (final state) |
| `Cancelled` | Authorized payment was cancelled before settlement. | (final state) |
| `Declined` | Payment was declined by the payment provider. | (final state) |
| `Error` | An error occurred during payment processing. | (final state) |

**Sources:** [packages/core/src/service/helpers/payment-state-machine/payment-state.ts:1-17](), [packages/core/src/service/services/payment.service.ts:57-57]()

### Payment State Machine Diagram

```mermaid
stateDiagram-v2
    [*] --> Created: Payment initialized
    Created --> Authorized: createPayment returns "Authorized"
    Created --> Settled: createPayment returns "Settled"
    Created --> Declined: createPayment returns "Declined"
    Created --> Error: createPayment returns "Error"
    
    Authorized --> Settled: settlePayment() successful
    Authorized --> Cancelled: cancelPayment() called
    Authorized --> Error: settlement/cancellation failed
    
    Settled --> [*]
    Cancelled --> [*]
    Declined --> [*]
    Error --> [*]
```

**Sources:** [packages/core/src/service/helpers/payment-state-machine/payment-state.ts:1-17](), [packages/core/src/service/services/payment.service.ts:131-147]()

---

## Payment Creation Flow

The payment creation process involves coordination between the Shop API, `OrderService`, `PaymentService`, and the configured `PaymentMethodHandler`.

### Data Flow: Shop API to Handler

```mermaid
sequenceDiagram
    participant C as Shop Client
    participant R as ShopOrderResolver
    participant OS as OrderService
    participant PS as PaymentService
    participant H as PaymentMethodHandler
    participant DB as TransactionalConnection (DB)
    
    C->>R: addPaymentToOrder(input)
    R->>OS: addPaymentToOrder(ctx, orderId, input)
    OS->>PS: createPayment(ctx, order, amount, method, metadata)
    PS->>H: createPayment(ctx, order, amount, args, metadata)
    H-->>PS: CreatePaymentResult
    PS->>DB: save(new Payment)
    PS->>OS: return Payment
    OS->>OS: transitionOrderToState(ctx, orderId, 'PaymentSettled' | 'PaymentAuthorized')
    OS-->>R: return Order
    R-->>C: AddPaymentToOrderResult
```

**Sources:** [packages/core/src/api/resolvers/shop/shop-order.resolver.ts:421-440](), [packages/core/src/service/services/order.service.ts:1299-1367](), [packages/core/src/service/services/payment.service.ts:104-148]()

### Key Implementation Details

1.  **OrderService.addPaymentToOrder**: Validates that the order is in the `ArrangingPayment` state before proceeding. It calculates the required amount and calls the `PaymentService`. [packages/core/src/service/services/order.service.ts:1299-1315]()
2.  **PaymentService.createPayment**: Retrieves the `PaymentMethodHandler` and its associated `PaymentMethodEligibilityChecker`. If the checker passes, it executes the handler's `createPayment` method. [packages/core/src/service/services/payment.service.ts:111-130]()
3.  **Order Transition**: After a payment is created, the `OrderService` checks if the order is now fully covered by payments using `totalCoveredByPayments()`. If so, it transitions the order state. [packages/core/src/service/services/order.service.ts:1347-1364]()

---

## PaymentMethodHandler Integration

Vendure integrates with payment providers via the `PaymentMethodHandler` class. This class abstracts the provider-specific logic for authorization, settlement, and refunds.

### Code Entity Association

| Logic Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| **Handler Definition** | `PaymentMethodHandler` | [packages/core/src/config/payment/payment-method-handler.ts:89-89]() |
| **Creation Result** | `CreatePaymentResult` | [packages/core/src/config/payment/payment-method-handler.ts:14-34]() |
| **Settlement Logic** | `settlePayment()` | [packages/core/src/config/payment/payment-method-handler.ts:177-184]() |
| **Refund Logic** | `createRefund()` | [packages/core/src/config/payment/payment-method-handler.ts:272-280]() |

### Handler Interface Overview

A handler must implement `createPayment` and optionally `settlePayment`, `cancelPayment`, and `createRefund`.

```typescript
// Example Handler Implementation Structure
export const myPaymentHandler = new PaymentMethodHandler({
    code: 'my-payment-provider',
    args: { apiKey: { type: 'string' } },
    createPayment: async (ctx, order, amount, args, metadata) => {
        // Provider logic here
        return {
            amount,
            state: 'Authorized',
            transactionId: 'abc-123',
            metadata: { custom: 'data' }
        };
    },
    settlePayment: async (ctx, order, payment, args) => {
        // Capture logic here
        return { success: true };
    }
});
```

**Sources:** [packages/core/src/config/payment/payment-method-handler.ts:135-167](), [packages/core/src/config/payment/payment-method-handler.ts:177-204]()

---

## Settlement and Refunds

### Payment Settlement

Settlement is the process of capturing an "Authorized" payment. This is typically an administrative action performed via the Admin API.

*   **Mutation**: `settlePayment(id: ID!)` [packages/core/src/api/schema/admin-api/order.api.graphql:9-9]()
*   **Service Method**: `OrderService.settlePayment()` calls `PaymentService.settlePayment()`, which triggers the handler's `settlePayment` method. [packages/core/src/service/services/order.service.ts:1369-1422]()

### Refund Processing

Refunds are associated with a specific `Payment`. Vendure supports full and partial refunds.

```mermaid
graph TD
    A["Admin: refundOrder(input)"] --> B["OrderService: refundOrder()"]
    B --> C["Validate Amount <= (Payment - Refunds)"]
    C --> D["PaymentService: createRefund()"]
    D --> E["Handler: createRefund()"]
    E --> F["Refund Entity Created"]
    F --> G["Order Lines Adjusted"]
```

**Sources:** [packages/core/src/service/services/order.service.ts:1681-1834](), [packages/core/src/service/services/payment.service.ts:211-294]()

#### Refund State Machine
Refunds also use a state machine with states: `Pending`, `Settled`, `Failed`. If a handler does not implement `createRefund`, the refund is created in a `Pending` state and must be manually settled via `settleRefund`.

**Sources:** [packages/core/src/service/helpers/refund-state-machine/refund-state.ts:1-20](), [packages/core/src/service/services/order.service.ts:1836-1863]()

---

## Multiple Payments and Coverage

Vendure allows an order to be paid for using multiple payments (e.g., Gift Card + Credit Card).

### Coverage Calculation Logic
The system uses the `totalCoveredByPayments` utility to determine if an order is ready to transition to `PaymentSettled`.

```typescript
// Logic found in order-utils.ts
export function totalCoveredByPayments(order: Order, state?: PaymentState | PaymentState[]): number {
    // Sums all payments where state is not 'Error' or 'Declined'
    // Subtracts any 'Settled' refunds from the total
}
```

**Sources:** [packages/core/src/service/helpers/utils/order-utils.ts:18-43]()

### Manual Payments
Administrators can add manual payments to an order (e.g., for bank transfers or cash) using the `addManualPaymentToOrder` mutation. This bypasses external provider logic but still creates a `Payment` entity and updates the order's coverage.

**Sources:** [packages/core/src/api/schema/admin-api/order.api.graphql:32-40](), [packages/core/src/service/services/order.service.ts:1477-1532]()

---

# Page: Order Modification

# Order Modification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/e2e/fixtures/test-payment-methods.ts](packages/core/e2e/fixtures/test-payment-methods.ts)
- [packages/core/e2e/graphql/shop-definitions.ts](packages/core/e2e/graphql/shop-definitions.ts)
- [packages/core/e2e/order-modification.e2e-spec.ts](packages/core/e2e/order-modification.e2e-spec.ts)
- [packages/core/e2e/order.e2e-spec.ts](packages/core/e2e/order.e2e-spec.ts)
- [packages/core/e2e/shop-order.e2e-spec.ts](packages/core/e2e/shop-order.e2e-spec.ts)
- [packages/core/e2e/stock-control.e2e-spec.ts](packages/core/e2e/stock-control.e2e-spec.ts)
- [packages/core/src/api/resolvers/admin/order.resolver.ts](packages/core/src/api/resolvers/admin/order.resolver.ts)
- [packages/core/src/api/resolvers/shop/shop-order.resolver.ts](packages/core/src/api/resolvers/shop/shop-order.resolver.ts)
- [packages/core/src/api/schema/admin-api/order.api.graphql](packages/core/src/api/schema/admin-api/order.api.graphql)
- [packages/core/src/config/payment/dummy-payment-method-handler.ts](packages/core/src/config/payment/dummy-payment-method-handler.ts)
- [packages/core/src/config/payment/example-payment-method-handler.ts](packages/core/src/config/payment/example-payment-method-handler.ts)
- [packages/core/src/config/payment/payment-method-eligibility-checker.ts](packages/core/src/config/payment/payment-method-eligibility-checker.ts)
- [packages/core/src/config/payment/payment-method-handler.ts](packages/core/src/config/payment/payment-method-handler.ts)
- [packages/core/src/service/helpers/order-modifier/order-modifier.ts](packages/core/src/service/helpers/order-modifier/order-modifier.ts)
- [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts](packages/core/src/service/helpers/order-state-machine/order-state-machine.ts)
- [packages/core/src/service/helpers/order-state-machine/order-state.ts](packages/core/src/service/helpers/order-state-machine/order-state.ts)
- [packages/core/src/service/helpers/utils/order-utils.spec.ts](packages/core/src/service/helpers/utils/order-utils.spec.ts)
- [packages/core/src/service/helpers/utils/order-utils.ts](packages/core/src/service/helpers/utils/order-utils.ts)
- [packages/core/src/service/services/fulfillment.service.ts](packages/core/src/service/services/fulfillment.service.ts)
- [packages/core/src/service/services/order.service.ts](packages/core/src/service/services/order.service.ts)
- [packages/core/src/service/services/payment.service.ts](packages/core/src/service/services/payment.service.ts)
- [packages/core/src/service/services/stock-movement.service.ts](packages/core/src/service/services/stock-movement.service.ts)

</details>



This document describes the order modification system in Vendure, which allows administrators to make changes to orders after they have been completed by customers. Order modification enables adding items, adjusting quantities, applying surcharges, updating addresses, and recalculating prices while maintaining an audit trail of all changes.

For information about the initial order placement flow, see [Order Management](#4.1). For payment processing details, see [Payment Processing](#4.1.2). For the order state machine that controls valid transitions, see [Order State Machine](#4.1.1).

## Purpose and Scope

Order modification provides a structured way to alter completed orders in response to customer requests, inventory adjustments, pricing corrections, or other business needs. The system:

- Transitions orders to a special `Modifying` state during modification [packages/core/src/service/services/order.service.ts:1425-1425]()
- Tracks all changes via `OrderModification` entities [packages/core/src/entity/order-modification/order-modification.entity:1-100]()
- Automatically handles price recalculation, promotions, and tax adjustments [packages/core/src/service/helpers/order-modifier/order-modifier.ts:610-647]()
- Creates refunds when order totals decrease [packages/core/src/service/helpers/order-modifier/order-modifier.ts:653-688]()
- Supports dry-run mode to preview changes before committing [packages/core/src/service/helpers/order-modifier/order-modifier.ts:648-650]()
- Maintains order history and audit trails [packages/core/src/service/helpers/order-modifier/order-modifier.ts:588-605]()

## System Architecture

The order modification flow is orchestrated by the `OrderService`, which utilizes the `OrderModifier` helper to perform the heavy lifting of business logic.

```mermaid
graph TB
    subgraph "Admin API"
        ModifyOrderMutation["modifyOrder mutation<br/>(admin-api/order.api.graphql:30)"]
    end
    
    subgraph "Order Service Layer"
        OrderService["OrderService<br/>modifyOrder()<br/>(order.service.ts:1417-1439)"]
        OrderStateMachine["OrderStateMachine<br/>transition()<br/>(order-state-machine.ts:38)"]
    end
    
    subgraph "Order Modifier"
        OrderModifier["OrderModifier<br/>modifyOrder()<br/>(order-modifier.ts:376-698)"]
        ValidateInput["Validate Input<br/>noChangesSpecified()"]
        ProcessItems["Process Items<br/>addItems, adjustOrderLines"]
        ProcessSurcharges["Process Surcharges"]
        ProcessAddresses["Update Addresses"]
        ProcessCoupons["Apply Coupon Codes"]
        ProcessShipping["Set Shipping Methods"]
    end
    
    subgraph "Supporting Services"
        OrderCalculator["OrderCalculator<br/>applyPriceAdjustments()"]
        PromotionService["PromotionService<br/>runPromotionSideEffects()"]
        PaymentService["PaymentService<br/>createRefund()"]
        StockMovementService["StockMovementService<br/>createAllocations/Releases()"]
    end
    
    subgraph "Database Entities"
        Order["Order entity<br/>(order.entity.ts)"]
        OrderModification["OrderModification entity<br/>(order-modification.entity.ts)"]
        OrderModificationLine["OrderModificationLine entity<br/>(order-modification-line.entity.ts)"]
        Refund["Refund entity<br/>(refund.entity.ts)"]
        Payment["Payment entity<br/>(payment.entity.ts)"]
    end
    
    ModifyOrderMutation --> OrderService
    OrderService -->|"1. Transition to 'Modifying'"| OrderStateMachine
    OrderService -->|"2. Execute modification"| OrderModifier
    OrderService -->|"3. Transition back"| OrderStateMachine
    
    OrderModifier --> ValidateInput
    OrderModifier --> ProcessItems
    OrderModifier --> ProcessSurcharges
    OrderModifier --> ProcessAddresses
    OrderModifier --> ProcessCoupons
    OrderModifier --> ProcessShipping
    
    ProcessItems --> OrderCalculator
    ProcessItems --> StockMovementService
    OrderModifier --> PromotionService
    OrderModifier --> PaymentService
    
    OrderModifier --> OrderModification
    OrderModification --> OrderModificationLine
    PaymentService --> Refund
    Refund --> Payment
    OrderModifier --> Order
```

**Sources:** [packages/core/src/service/services/order.service.ts:1417-1439](), [packages/core/src/service/helpers/order-modifier/order-modifier.ts:376-698](), [packages/core/src/api/schema/admin-api/order.api.graphql:28-30]()

## Modification Workflow

The order modification process follows a strict sequence to ensure data consistency and financial integrity.

```mermaid
sequenceDiagram
    participant Admin
    participant OrderService
    participant OrderStateMachine
    participant OrderModifier
    participant OrderCalculator
    participant PaymentService
    participant Database

    Admin->>OrderService: modifyOrder(input)
    OrderService->>OrderStateMachine: transition to 'Modifying'
    OrderStateMachine-->>OrderService: state changed
    
    OrderService->>OrderModifier: modifyOrder(ctx, input, order)
    
    alt dryRun = false
        OrderModifier->>OrderModifier: validate input
        OrderModifier->>OrderModifier: process addItems
        OrderModifier->>OrderModifier: process adjustOrderLines
        OrderModifier->>OrderModifier: process surcharges
        OrderModifier->>OrderModifier: update addresses
        OrderModifier->>OrderModifier: apply coupon codes
        OrderModifier->>OrderModifier: set shipping methods
        
        OrderModifier->>OrderCalculator: applyPriceAdjustments()
        OrderCalculator-->>OrderModifier: recalculated order
        
        alt total decreased
            OrderModifier->>PaymentService: createRefund()
            PaymentService-->>OrderModifier: refund created
        end
        
        OrderModifier->>Database: save OrderModification
        OrderModifier->>Database: save Order
        OrderModifier-->>OrderService: {order, modification}
    else dryRun = true
        OrderModifier->>OrderModifier: calculate changes in memory
        OrderModifier-->>OrderService: {order, modification} (not saved)
    end
    
    OrderService->>OrderStateMachine: transition back to previous state
    OrderStateMachine-->>OrderService: state restored
    OrderService-->>Admin: modified order
```

**Sources:** [packages/core/src/service/services/order.service.ts:1417-1439](), [packages/core/src/service/helpers/order-modifier/order-modifier.ts:376-698]()

## Order Modification Entity

The `OrderModification` entity creates an audit trail of all changes made to an order. It tracks the net price change and references specific changes to lines and surcharges.

| Field | Type | Description |
|-------|------|-------------|
| `id` | ID | Unique identifier |
| `order` | Order | The order being modified |
| `lines` | OrderModificationLine[] | Line item changes (quantity/price) |
| `surcharges` | Surcharge[] | Added surcharges |
| `payment` | Payment | Associated payment for additional charges |
| `refund` | Refund | Associated refund for price decreases |
| `priceChange` | number | Net change in order total |
| `note` | string | Administrator's note about the change |
| `shippingAddressChange` | UpdateOrderAddressInput | Changed shipping address details |
| `billingAddressChange` | UpdateOrderAddressInput | Changed billing address details |
| `isSettled` | boolean | Whether financial changes (refunds/payments) are settled |

**Sources:** [packages/core/src/entity/order-modification/order-modification.entity:1-100](), [packages/core/src/service/helpers/order-modifier/order-modifier.ts:90]()

## Modification Input

The `ModifyOrderInput` type defines the set of operations that can be performed in a single modification request.

```mermaid
graph LR
    ModifyOrderInput["ModifyOrderInput<br/>(order.api.graphql:185)"]
    
    ModifyOrderInput --> dryRun["dryRun: Boolean<br/>preview changes"]
    ModifyOrderInput --> orderId["orderId: ID<br/>target order"]
    ModifyOrderInput --> addItems["addItems: AddItemInput[]<br/>new items to add"]
    ModifyOrderInput --> adjustOrderLines["adjustOrderLines: OrderLineInput[]<br/>quantity adjustments"]
    ModifyOrderInput --> surcharges["surcharges: SurchargeInput[]<br/>additional charges"]
    ModifyOrderInput --> updateShippingAddress["updateShippingAddress<br/>new shipping address"]
    ModifyOrderInput --> updateBillingAddress["updateBillingAddress<br/>new billing address"]
    ModifyOrderInput --> couponCodes["couponCodes: String[]<br/>apply/remove coupons"]
    ModifyOrderInput --> shippingMethodIds["shippingMethodIds: ID[]<br/>change shipping"]
    ModifyOrderInput --> refunds["refunds: AdministratorRefundInput[]<br/>refund specifications"]
    ModifyOrderInput --> note["note: String<br/>modification reason"]
    ModifyOrderInput --> options["options: ModifyOrderOptions<br/>freeze promotions, recalc shipping"]
```

**Sources:** [packages/core/src/api/schema/admin-api/order.api.graphql:185-206]()

## State Machine Integration

Order modification requires specific state transitions to protect the integrity of the order. The order must typically be in the `PaymentSettled` state before it can be modified.

The `OrderService.modifyOrder` method [packages/core/src/service/services/order.service.ts:1417-1439]() manages these transitions:

1.  **Transition to `Modifying`**: Locks the order for changes.
2.  **Execute Modification**: The `OrderModifier` performs business logic.
3.  **Transition Back**: Returns the order to its previous state (or `ArrangingPayment` if a balance is owed).

**Sources:** [packages/core/src/service/services/order.service.ts:1417-1439](), [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts:38-43]()

## Adding Items

The `addItems` operation allows adding new product variants to a completed order.

The process in `OrderModifier.modifyOrder` [packages/core/src/service/helpers/order-modifier/order-modifier.ts:413-442]():
1.  **Get/Create Line**: Uses `getOrCreateOrderLine` [packages/core/src/service/helpers/order-modifier/order-modifier.ts:160-206]() to find existing or create new lines.
2.  **Stock Check**: Calls `constrainQuantityToSaleable` [packages/core/src/service/helpers/order-modifier/order-modifier.ts:116-132]() to ensure availability.
3.  **Update Quantity**: Calls `updateOrderLineQuantity` [packages/core/src/service/helpers/order-modifier/order-modifier.ts:214-249]().
4.  **Allocations**: Creates stock allocations if the order is already placed via `StockMovementService.createAllocationsForOrderLines` [packages/core/src/service/services/stock-movement.service.ts:153-174]().
5.  **Tracking**: Creates an `OrderModificationLine` [packages/core/src/service/helpers/order-modifier/order-modifier.ts:438-441]() to record the addition.

**Sources:** [packages/core/src/service/helpers/order-modifier/order-modifier.ts:413-442](), [packages/core/src/service/services/stock-movement.service.ts:153-174]()

## Adjusting Order Lines

The `adjustOrderLines` operation changes quantities of existing items.

The adjustment process [packages/core/src/service/helpers/order-modifier/order-modifier.ts:444-505]():
1.  **Find Line**: Locates the `OrderLine` by ID.
2.  **Quantity Increase**: Validates stock and creates new allocations [packages/core/src/service/helpers/order-modifier/order-modifier.ts:472-475]().
3.  **Quantity Decrease**: Performs a partial cancellation via `cancelOrderByOrderLines` [packages/core/src/service/helpers/order-modifier/order-modifier.ts:251-374](), which creates stock releases [packages/core/src/service/helpers/order-modifier/order-modifier.ts:348]().
4.  **Tracking**: Creates an `OrderModificationLine` [packages/core/src/service/helpers/order-modifier/order-modifier.ts:488-491]().

**Sources:** [packages/core/src/service/helpers/order-modifier/order-modifier.ts:444-505](), [packages/core/src/service/helpers/order-modifier/order-modifier.ts:251-374]()

## Surcharges and Adjustments

Surcharges allow adding arbitrary costs or discounts (negative surcharges) to an order.

The `OrderModifier` processes surcharges by creating `Surcharge` entities [packages/core/src/service/helpers/order-modifier/order-modifier.ts:507-536](). If a surcharge is negative, it is treated as a discount and factored into refund calculations [packages/core/src/service/helpers/order-modifier/order-modifier.ts:528-531]().

**Sources:** [packages/core/src/service/helpers/order-modifier/order-modifier.ts:507-536]()

## Address and Coupon Updates

-   **Addresses**: Updates `shippingAddress` or `billingAddress` on the `Order` entity, resolving country codes via `CountryService` [packages/core/src/service/helpers/order-modifier/order-modifier.ts:541-571]().
-   **Coupons**: Updates the `couponCodes` array on the order. New codes are validated via `PromotionService.validateCouponCode` [packages/core/src/service/helpers/order-modifier/order-modifier.ts:573-608]().

**Sources:** [packages/core/src/service/helpers/order-modifier/order-modifier.ts:541-608]()

## Price Recalculation and Refunds

### Recalculation
After all structural changes are applied, the system recalculates the order totals:
1.  Calls `OrderCalculator.applyPriceAdjustments` [packages/core/src/service/helpers/order-modifier/order-modifier.ts:637-639]().
2.  Optionally recalculates shipping costs if requested [packages/core/src/service/helpers/order-modifier/order-modifier.ts:641-643]().

### Refunds
If the new total is less than the initial total, a refund must be processed:
1.  **Validation**: Ensures `refunds` input is provided [packages/core/src/service/helpers/order-modifier/order-modifier.ts:653-657]().
2.  **Execution**: Calls `PaymentService.createRefund` [packages/core/src/service/helpers/order-modifier/order-modifier.ts:678]() for each payment being refunded.
3.  **Linkage**: Associates the refund with the `OrderModification` entity [packages/core/src/service/helpers/order-modifier/order-modifier.ts:684]().

**Sources:** [packages/core/src/service/helpers/order-modifier/order-modifier.ts:610-688]()

## Dry Run Mode

The `dryRun` flag [packages/core/src/service/helpers/order-modifier/order-modifier.ts:648-650]() is a critical feature for Admin UIs to provide immediate feedback. When enabled, the `OrderModifier` applies all changes to the entities in memory and calculates the resulting prices, but does not commit any changes to the database. This allows the administrator to see the exact financial impact (price change, required refund) before finalizing.

**Sources:** [packages/core/src/service/helpers/order-modifier/order-modifier.ts:648-650]()

## Error Handling

The modification process returns a union of error types defined in the GraphQL schema [packages/core/src/api/schema/admin-api/order.api.graphql:367-424](). Common errors include:

-   `OrderModificationStateError`: Order not in the correct state for modification.
-   `NoChangesSpecifiedError`: The input contained no modifications.
-   `RefundPaymentIdMissingError`: Total decreased but no payment ID was provided for the refund.
-   `InsufficientStockError`: A quantity increase could not be fulfilled.

**Sources:** [packages/core/src/service/helpers/order-modifier/order-modifier.ts:390-395](), [packages/core/src/api/schema/admin-api/order.api.graphql:367-424]()

---

# Page: Catalog Management

# Catalog Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/e2e/collection.e2e-spec.ts](packages/core/e2e/collection.e2e-spec.ts)
- [packages/core/e2e/product-channel.e2e-spec.ts](packages/core/e2e/product-channel.e2e-spec.ts)
- [packages/core/e2e/product-option.e2e-spec.ts](packages/core/e2e/product-option.e2e-spec.ts)
- [packages/core/e2e/product.e2e-spec.ts](packages/core/e2e/product.e2e-spec.ts)
- [packages/core/src/api/resolvers/admin/collection.resolver.ts](packages/core/src/api/resolvers/admin/collection.resolver.ts)
- [packages/core/src/api/resolvers/admin/product-option.resolver.ts](packages/core/src/api/resolvers/admin/product-option.resolver.ts)
- [packages/core/src/api/resolvers/admin/product.resolver.ts](packages/core/src/api/resolvers/admin/product.resolver.ts)
- [packages/core/src/api/resolvers/entity/collection-entity.resolver.ts](packages/core/src/api/resolvers/entity/collection-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/country-entity.resolver.ts](packages/core/src/api/resolvers/entity/country-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/facet-entity.resolver.ts](packages/core/src/api/resolvers/entity/facet-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/facet-value-entity.resolver.ts](packages/core/src/api/resolvers/entity/facet-value-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/product-entity.resolver.ts](packages/core/src/api/resolvers/entity/product-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/product-option-entity.resolver.ts](packages/core/src/api/resolvers/entity/product-option-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/product-option-group-entity.resolver.ts](packages/core/src/api/resolvers/entity/product-option-group-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/product-variant-entity.resolver.ts](packages/core/src/api/resolvers/entity/product-variant-entity.resolver.ts)
- [packages/core/src/api/resolvers/shop/shop-products.resolver.ts](packages/core/src/api/resolvers/shop/shop-products.resolver.ts)
- [packages/core/src/api/schema/admin-api/collection.api.graphql](packages/core/src/api/schema/admin-api/collection.api.graphql)
- [packages/core/src/api/schema/admin-api/product-option-group.api.graphql](packages/core/src/api/schema/admin-api/product-option-group.api.graphql)
- [packages/core/src/api/schema/admin-api/product.api.graphql](packages/core/src/api/schema/admin-api/product.api.graphql)
- [packages/core/src/service/helpers/locale-string-hydrator/locale-string-hydrator.ts](packages/core/src/service/helpers/locale-string-hydrator/locale-string-hydrator.ts)
- [packages/core/src/service/services/collection.service.ts](packages/core/src/service/services/collection.service.ts)
- [packages/core/src/service/services/product-option-group.service.ts](packages/core/src/service/services/product-option-group.service.ts)
- [packages/core/src/service/services/product-option.service.ts](packages/core/src/service/services/product-option.service.ts)
- [packages/core/src/service/services/product-variant.service.ts](packages/core/src/service/services/product-variant.service.ts)
- [packages/core/src/service/services/product.service.ts](packages/core/src/service/services/product.service.ts)

</details>



This document covers the catalog management system in Vendure, which handles Products, ProductVariants, and Collections. It explains how the product hierarchy works, how Collections dynamically filter variants, how multi-channel pricing operates, and the GraphQL APIs that expose these capabilities.

For details on product structures and variants, see [Products and Variants](#4.2.1). For details on dynamic collections and filters, see [Collections and Filters](#4.2.2).

## Product and Variant Architecture

Vendure uses a two-level product structure: `Product` entities contain metadata and translations, while `ProductVariant` entities represent the actual purchasable items with distinct SKUs, prices, and stock levels.

```mermaid
graph TB
    subgraph "Product Hierarchy"
        Product["Product<br/>id, enabled, translations"]
        PV1["ProductVariant<br/>SKU, price, stock"]
        PV2["ProductVariant<br/>SKU, price, stock"]
        PV3["ProductVariant<br/>SKU, price, stock"]
    end
    
    subgraph "Product Options"
        PG1["ProductOptionGroup<br/>Size"]
        PO1["ProductOption<br/>Small"]
        PO2["ProductOption<br/>Large"]
        
        PG2["ProductOptionGroup<br/>Color"]
        PO3["ProductOption<br/>Red"]
        PO4["ProductOption<br/>Blue"]
    end
    
    subgraph "Pricing Per Channel"
        PVP1["ProductVariantPrice<br/>channelId: T_1<br/>currencyCode: USD<br/>price: 1000"]
        PVP2["ProductVariantPrice<br/>channelId: T_2<br/>currencyCode: GBP<br/>price: 800"]
    end
    
    Product -->|"has many"| PV1
    Product -->|"has many"| PV2
    Product -->|"has many"| PV3
    
    Product -->|"optionGroups"| PG1
    Product -->|"optionGroups"| PG2
    
    PG1 -->|"contains"| PO1
    PG1 -->|"contains"| PO2
    PG2 -->|"contains"| PO3
    PG2 -->|"contains"| PO4
    
    PV1 -->|"options"| PO1
    PV1 -->|"options"| PO3
    
    PV1 -->|"productVariantPrices"| PVP1
    PV1 -->|"productVariantPrices"| PVP2
```

**Product Hierarchy and Pricing Model**

Sources: [packages/core/src/entity/product/product.entity.ts:1-60](), [packages/core/src/entity/product-variant/product-variant.entity.ts:1-120](), [packages/core/src/entity/product-variant/product-variant-price.entity.ts:1-40]()

### Product Entity Structure

The `Product` entity stores translatable metadata and acts as a container for variants. The `ProductService` provides CRUD operations through methods like `findAll()` [packages/core/src/service/services/product.service.ts:75-124](), `findOne()` [packages/core/src/service/services/product.service.ts:127-148](), `create()` [packages/core/src/service/services/product.service.ts:228-248](), and `update()` [packages/core/src/service/services/product.service.ts:250-279]().

For details on how products relate to variants and options, see [Products and Variants](#4.2.1).

Sources: [packages/core/src/service/services/product.service.ts:57-73](), [packages/core/src/entity/product/product.entity.ts:1-60]()

### ProductVariant Specification

`ProductVariant` represents the actual purchasable SKU. The `ProductVariantService` handles variant operations [packages/core/src/service/services/product-variant.service.ts:72-91]() with methods like `getVariantsByProductId()` [packages/core/src/service/services/product-variant.service.ts:163-203]() and `create()` [packages/core/src/service/services/product-variant.service.ts:382-394]().

For details on variant configuration and channel assignment, see [Products and Variants](#4.2.1).

Sources: [packages/core/src/service/services/product-variant.service.ts:72-124](), [packages/core/src/entity/product-variant/product-variant.entity.ts:1-120]()

## Collection System

Collections provide dynamic product categorization using configurable filters. Unlike static assignments, Collections automatically include/exclude variants based on filter criteria.

```mermaid
graph TB
    subgraph "Collection Hierarchy"
        Root["Root Collection<br/>isRoot: true<br/>Cannot be deleted"]
        Electronics["Collection: Electronics<br/>filters: [facetValueId: electronics]"]
        Computers["Collection: Computers<br/>filters: [facetValueId: computers]<br/>inheritFilters: true"]
    end
    
    subgraph "Filter Application"
        JobQueue["JobQueue<br/>apply-collection-filters"]
        FilterJob["ApplyCollectionFiltersJobData<br/>collectionIds: [...]"]
        Process["applyCollectionFiltersInternal()<br/>Updates variant relations"]
    end
    
    subgraph "Event Triggers"
        ProductEvent["ProductEvent"]
        VariantEvent["ProductVariantEvent"]
        TriggerJob["triggerApplyFiltersJob()"]
    end
    
    Root -->|"parent"| Electronics
    Electronics -->|"parent"| Computers
    
    ProductEvent --> TriggerJob
    VariantEvent --> TriggerJob
    TriggerJob --> JobQueue
    
    JobQueue --> FilterJob
    FilterJob --> Process
```

**Collection Filter Application Architecture**

Sources: [packages/core/src/service/services/collection.service.ts:104-191]()

### Collection Hierarchy and Navigation

Collections form a tree structure with a single Root Collection per Channel [packages/core/src/service/services/collection.service.ts:80-81](). The `CollectionService` provides hierarchy navigation through methods like `getParent()` [packages/core/src/service/services/collection.service.ts:293-310]() and `getBreadcrumbs()` [packages/core/src/service/services/collection.service.ts:325-342]().

For details on the collection hierarchy and filter inheritance, see [Collections and Filters](#4.2.2).

Sources: [packages/core/src/service/services/collection.service.ts:79-99](), [packages/core/src/entity/collection/collection.entity.ts:1-80]()

### ConfigurableOperation Filters

Collections use `ConfigurableOperation` filters to define membership criteria. These filters are processed asynchronously via the `apply-collection-filters` job queue [packages/core/src/service/services/collection.service.ts:127-191]().

For details on the filter application job queue and specific filter types, see [Collections and Filters](#4.2.2).

Sources: [packages/core/src/service/services/collection.service.ts:58-69](), [packages/core/src/service/services/collection.service.ts:685-794]()

## GraphQL API Operations

### Admin API Operations

The Admin API exposes full CRUD operations for catalog management through the `ProductResolver` [packages/core/src/api/resolvers/admin/product.resolver.ts:44-275]() and `CollectionResolver` [packages/core/src/api/resolvers/admin/collection.resolver.ts:32-170]().

**Key Admin Queries/Mutations**:
- `products`: List products with pagination and filtering [packages/core/src/api/resolvers/admin/product.resolver.ts:53-59]().
- `createProduct`: Create a new product [packages/core/src/api/resolvers/admin/product.resolver.ts:112-118]().
- `assignProductsToChannel`: Assign products to a specific channel [packages/core/src/api/resolvers/admin/product.resolver.ts:223-230]().
- `collections`: List collections [packages/core/src/api/resolvers/admin/collection.resolver.ts:40-46]().

Sources: [packages/core/src/api/resolvers/admin/product.resolver.ts:44-275](), [packages/core/src/api/schema/admin-api/product.api.graphql:1-65]()

### Shop API and Entity Resolvers

The Shop API provides a read-only view of the catalog, automatically filtering out disabled or private entities [packages/core/src/api/resolvers/shop/shop-products.resolver.ts:28-158]().

Entity resolvers dynamically populate related data:
- `ProductVariantEntityResolver`: Resolves prices, assets, and options for variants [packages/core/src/api/resolvers/entity/product-variant-entity.resolver.ts:27-154]().
- `ProductEntityResolver`: Resolves variants and collections for products [packages/core/src/api/resolvers/entity/product-entity.resolver.ts:29-142]().
- `CollectionEntityResolver`: Resolves product variants and hierarchy for collections [packages/core/src/api/resolvers/entity/collection-entity.resolver.ts:28-164]().

Sources: [packages/core/src/api/resolvers/entity/product-variant-entity.resolver.ts:27-154](), [packages/core/src/api/resolvers/entity/product-entity.resolver.ts:29-142](), [packages/core/src/api/resolvers/entity/collection-entity.resolver.ts:28-164]()

## Service Layer Architecture

The catalog management services follow a consistent pattern for data access and business logic.

```mermaid
graph TB
    subgraph "Service Layer"
        ProductService["ProductService"]
        ProductVariantService["ProductVariantService"]
        CollectionService["CollectionService"]
    end
    
    subgraph "Helper Services"
        TranslatableSaver["TranslatableSaver<br/>Handles entity translations"]
        ListQueryBuilder["ListQueryBuilder<br/>Builds paginated queries"]
        SlugValidator["SlugValidator<br/>Ensures unique slugs"]
    end
    
    subgraph "Data Layer"
        TransactionalConnection["TransactionalConnection"]
        Entities["TypeORM Entities"]
    end
    
    ProductService --> TranslatableSaver
    ProductService --> ListQueryBuilder
    ProductService --> TransactionalConnection
    TransactionalConnection --> Entities
```

**Catalog Service Layer Dependencies**

Sources: [packages/core/src/service/services/product.service.ts:60-73](), [packages/core/src/service/services/product-variant.service.ts:73-91](), [packages/core/src/service/services/collection.service.ts:84-99]()

---

# Page: Products and Variants

# Products and Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/e2e/collection.e2e-spec.ts](packages/core/e2e/collection.e2e-spec.ts)
- [packages/core/e2e/fixtures/test-plugins/list-query-plugin.ts](packages/core/e2e/fixtures/test-plugins/list-query-plugin.ts)
- [packages/core/e2e/list-query-builder.e2e-spec.ts](packages/core/e2e/list-query-builder.e2e-spec.ts)
- [packages/core/e2e/product-channel.e2e-spec.ts](packages/core/e2e/product-channel.e2e-spec.ts)
- [packages/core/e2e/product-option.e2e-spec.ts](packages/core/e2e/product-option.e2e-spec.ts)
- [packages/core/e2e/product.e2e-spec.ts](packages/core/e2e/product.e2e-spec.ts)
- [packages/core/src/api/resolvers/admin/collection.resolver.ts](packages/core/src/api/resolvers/admin/collection.resolver.ts)
- [packages/core/src/api/resolvers/admin/product-option.resolver.ts](packages/core/src/api/resolvers/admin/product-option.resolver.ts)
- [packages/core/src/api/resolvers/admin/product.resolver.ts](packages/core/src/api/resolvers/admin/product.resolver.ts)
- [packages/core/src/api/resolvers/entity/collection-entity.resolver.ts](packages/core/src/api/resolvers/entity/collection-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/country-entity.resolver.ts](packages/core/src/api/resolvers/entity/country-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/facet-entity.resolver.ts](packages/core/src/api/resolvers/entity/facet-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/facet-value-entity.resolver.ts](packages/core/src/api/resolvers/entity/facet-value-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/product-entity.resolver.ts](packages/core/src/api/resolvers/entity/product-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/product-option-entity.resolver.ts](packages/core/src/api/resolvers/entity/product-option-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/product-option-group-entity.resolver.ts](packages/core/src/api/resolvers/entity/product-option-group-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/product-variant-entity.resolver.ts](packages/core/src/api/resolvers/entity/product-variant-entity.resolver.ts)
- [packages/core/src/api/resolvers/shop/shop-products.resolver.ts](packages/core/src/api/resolvers/shop/shop-products.resolver.ts)
- [packages/core/src/api/schema/admin-api/collection.api.graphql](packages/core/src/api/schema/admin-api/collection.api.graphql)
- [packages/core/src/api/schema/admin-api/product-option-group.api.graphql](packages/core/src/api/schema/admin-api/product-option-group.api.graphql)
- [packages/core/src/api/schema/admin-api/product.api.graphql](packages/core/src/api/schema/admin-api/product.api.graphql)
- [packages/core/src/api/schema/common/common-types.graphql](packages/core/src/api/schema/common/common-types.graphql)
- [packages/core/src/common/types/common-types.ts](packages/core/src/common/types/common-types.ts)
- [packages/core/src/entity/product-variant/product-variant.entity.ts](packages/core/src/entity/product-variant/product-variant.entity.ts)
- [packages/core/src/entity/product/product.entity.ts](packages/core/src/entity/product/product.entity.ts)
- [packages/core/src/service/helpers/list-query-builder/connection-utils.ts](packages/core/src/service/helpers/list-query-builder/connection-utils.ts)
- [packages/core/src/service/helpers/list-query-builder/list-query-builder.ts](packages/core/src/service/helpers/list-query-builder/list-query-builder.ts)
- [packages/core/src/service/helpers/list-query-builder/parse-channel-param.ts](packages/core/src/service/helpers/list-query-builder/parse-channel-param.ts)
- [packages/core/src/service/helpers/list-query-builder/parse-filter-params.spec.ts](packages/core/src/service/helpers/list-query-builder/parse-filter-params.spec.ts)
- [packages/core/src/service/helpers/list-query-builder/parse-filter-params.ts](packages/core/src/service/helpers/list-query-builder/parse-filter-params.ts)
- [packages/core/src/service/helpers/list-query-builder/parse-sort-params.spec.ts](packages/core/src/service/helpers/list-query-builder/parse-sort-params.spec.ts)
- [packages/core/src/service/helpers/list-query-builder/parse-sort-params.ts](packages/core/src/service/helpers/list-query-builder/parse-sort-params.ts)
- [packages/core/src/service/helpers/locale-string-hydrator/locale-string-hydrator.ts](packages/core/src/service/helpers/locale-string-hydrator/locale-string-hydrator.ts)
- [packages/core/src/service/services/collection.service.ts](packages/core/src/service/services/collection.service.ts)
- [packages/core/src/service/services/product-option-group.service.ts](packages/core/src/service/services/product-option-group.service.ts)
- [packages/core/src/service/services/product-option.service.ts](packages/core/src/service/services/product-option.service.ts)
- [packages/core/src/service/services/product-variant.service.ts](packages/core/src/service/services/product-variant.service.ts)
- [packages/core/src/service/services/product.service.ts](packages/core/src/service/services/product.service.ts)

</details>



This document explains the Product and ProductVariant data model in Vendure's catalog system. It covers the entity relationships, option groups, multi-channel assignment, pricing strategy, and the GraphQL API for managing products.

For information about organizing products into collections using filters, see [Collections and Filters](#4.2.2). For inventory tracking and stock management, see [Stock Management](#4.3).

## Overview

Vendure uses a two-tier product model where a `Product` represents a general item (e.g., "T-Shirt"), while `ProductVariant` entities represent specific purchasable SKUs (e.g., "T-Shirt, Red, Medium"). This model accommodates products with multiple options (size, color, material) while maintaining a single product entity for management purposes.

Each ProductVariant can have:
- Channel-specific pricing in multiple currencies via `ProductVariantPrice` [packages/core/src/entity/product-variant/product-variant-price.entity.ts]()
- Stock levels tracked per location via `StockLevel` [packages/core/src/service/services/product-variant.service.ts:84]()
- Unique SKU, assets, and translations
- Options selected from `ProductOptionGroup` entities [packages/core/src/entity/product-option-group/product-option-group.entity.ts]()

Sources: [packages/core/src/entity/product/product.entity.ts](), [packages/core/src/entity/product-variant/product-variant.entity.ts]()

## Product-Variant Entity Model

The relationship between catalog entities is managed through TypeORM decorators and the `TransactionalConnection` [packages/core/src/connection/transactional-connection.ts]().

"Product Catalog Entity Relationship"
```mermaid
erDiagram
    Product ||--o{ ProductVariant : "has variants"
    Product ||--o{ ProductOptionGroup : "defines"
    Product ||--o{ ProductTranslation : "translates"
    Product }o--o{ FacetValue : "categorized by"
    Product }o--o{ Channel : "assigned to"
    Product }o--o{ Asset : "has"
    
    ProductVariant ||--o{ ProductVariantTranslation : "translates"
    ProductVariant ||--o{ ProductVariantPrice : "priced in"
    ProductVariant ||--o{ StockLevel : "stocked at"
    ProductVariant }o--o{ ProductOption : "combines"
    ProductVariant }o--o{ FacetValue : "categorized by"
    ProductVariant }o--o{ Channel : "assigned to"
    ProductVariant }o--o{ Asset : "has"
    ProductVariant }o--|| TaxCategory : "taxed by"
    
    ProductOptionGroup ||--o{ ProductOption : "contains"
    ProductOptionGroup ||--o{ ProductOptionGroupTranslation : "translates"
    
    ProductVariantPrice }o--|| Channel : "for channel"
    
    Collection }o--o{ ProductVariant : "includes"
```

Sources: [packages/core/src/entity/product/product.entity.ts](), [packages/core/src/entity/product-variant/product-variant.entity.ts](), [packages/core/src/entity/product-option-group/product-option-group.entity.ts](), [packages/core/src/entity/product-variant/product-variant-price.entity.ts]()

## Product Entity

The `Product` entity represents a high-level catalog item. It does not directly track price or stock—those are managed at the variant level.

### Key Properties

| Property | Type | Description |
|----------|------|-------------|
| `id` | ID | Primary identifier |
| `enabled` | boolean | Whether product is active |
| `slug` | string | URL-friendly identifier (translatable) |
| `name` | string | Product name (translatable) |
| `description` | string | Product description (translatable) |
| `featuredAsset` | Asset | Primary image |
| `assets` | Asset[] | Additional images |
| `variants` | ProductVariant[] | All product variants |
| `optionGroups` | ProductOptionGroup[] | Available option groups |
| `facetValues` | FacetValue[] | Classification facets |
| `channels` | Channel[] | Assigned channels |
| `translations` | ProductTranslation[] | Localized content |

Sources: [packages/core/src/entity/product/product.entity.ts:1-100]()

### Soft Deletion

Products use soft deletion—the `deletedAt` timestamp marks deleted products without removing data. Queries automatically filter soft-deleted products using `where: { deletedAt: IsNull() }` [packages/core/src/service/services/product.service.ts:111]().

Sources: [packages/core/src/service/services/product.service.ts:111-143]()

## ProductVariant Entity

The `ProductVariant` entity represents a specific purchasable item with a unique SKU. Variants are the atomic unit for pricing, inventory, and ordering.

### Key Properties

| Property | Type | Description |
|----------|------|-------------|
| `id` | ID | Primary identifier |
| `productId` | ID | Parent product reference |
| `enabled` | boolean | Whether variant is purchasable |
| `sku` | string | Stock keeping unit (unique) |
| `name` | string | Variant name (translatable) |
| `options` | ProductOption[] | Selected options (e.g., "Red", "Large") |
| `facetValues` | FacetValue[] | Variant-specific facets |
| `featuredAsset` | Asset | Primary image |
| `assets` | Asset[] | Additional images |
| `taxCategory` | TaxCategory | Tax classification |
| `productVariantPrices` | ProductVariantPrice[] | Channel/currency prices |
| `stockLevels` | StockLevel[] | Stock per location |
| `channels` | Channel[] | Assigned channels |
| `trackInventory` | GlobalFlag | Whether to track stock |
| `outOfStockThreshold` | number | Minimum stock before unavailable |

Sources: [packages/core/src/entity/product-variant/product-variant.entity.ts:1-150]()

### Price Resolution

Prices are resolved at query time based on the request's channel and currency. The `ProductVariantEntityResolver` handles these fields lazily [packages/core/src/api/resolvers/entity/product-variant-entity.resolver.ts:49-67]().

"ProductVariant Price Resolution Flow"
```mermaid
graph TD
    Request["GraphQL Request (ctx.channelId, ctx.currency)"]
    Resolver["ProductVariantEntityResolver"]
    PriceField["@ResolveField price()"]
    Service["ProductVariantService.hydratePriceFields()"]
    PVP["ProductVariantPrice lookup"]
    TaxCalc["ProductPriceApplicator"]
    Result["price, priceWithTax, currencyCode"]
    
    Request --> Resolver
    Resolver --> PriceField
    PriceField --> Service
    Service --> PVP
    Service --> TaxCalc
    PVP --> Result
    TaxCalc --> Result
```

Sources: [packages/core/src/api/resolvers/entity/product-variant-entity.resolver.ts:49-75](), [packages/core/src/service/services/product-variant.service.ts:131-146](), [packages/core/src/service/helpers/product-price-applicator/product-price-applicator.ts]()

## Product Options and Option Groups

Products can have configurable options organized into `ProductOptionGroup` entities. Each group contains multiple `ProductOption` choices. ProductVariants select one option from each group.

### Structure

"Option and Variant Mapping"
```mermaid
graph LR
    Product["Product: T-Shirt"]
    SizeGroup["ProductOptionGroup: Size"]
    ColorGroup["ProductOptionGroup: Color"]
    Small["ProductOption: Small"]
    Medium["ProductOption: Medium"]
    Large["ProductOption: Large"]
    Red["ProductOption: Red"]
    Blue["ProductOption: Blue"]
    
    Variant1["ProductVariant: T-Shirt-S-Red<br/>SKU: TSHIRT-S-R"]
    Variant2["ProductVariant: T-Shirt-M-Blue<br/>SKU: TSHIRT-M-B"]
    
    Product --> SizeGroup
    Product --> ColorGroup
    SizeGroup --> Small
    SizeGroup --> Medium
    SizeGroup --> Large
    ColorGroup --> Red
    ColorGroup --> Blue
    
    Variant1 -.selects.-> Small
    Variant1 -.selects.-> Red
    Variant2 -.selects.-> Medium
    Variant2 -.selects.-> Blue
```

Sources: [packages/core/src/entity/product-option-group/product-option-group.entity.ts](), [packages/core/src/entity/product-option/product-option.entity.ts]()

### Adding and Removing Option Groups

Option groups are managed through `ProductService`:

- **Add:** `addOptionGroupToProduct` - Associates an existing option group with a product [packages/core/src/service/services/product.service.ts:72]().
- **Remove:** `removeOptionGroupFromProduct` - Removes the group. If variants use options from this group, it returns `ProductOptionInUseError` [packages/core/src/service/services/product.service.ts:20]().

Sources: [packages/core/src/service/services/product.service.ts:20](), [packages/core/src/service/services/product-option-group.service.ts]()

## Multi-Channel Product Assignment

Products and variants can be assigned to multiple channels independently. When a product is assigned to a channel, its variants are typically assigned as well via the `AssignProductsToChannelInput` [packages/core/src/service/services/product.service.ts:3]().

### Assignment Operations

| Operation | Description | Service Method |
|-----------|-------------|----------------|
| Assign Products to Channel | Assigns product + all variants | `ProductService.assignProductsToChannel()` [packages/core/src/service/services/product.service.ts:3]() |
| Remove Products from Channel | Removes product + all variants | `ProductService.removeProductsFromChannel()` [packages/core/src/service/services/product.service.ts:9]() |
| Assign Variants to Channel | Assigns only specific variants | `ProductVariantService.assignProductVariantsToChannel()` [packages/core/src/service/services/product-variant.service.ts:3]() |
| Remove Variants from Channel | Removes only specific variants | `ProductVariantService.removeProductVariantsFromChannel()` [packages/core/src/service/services/product-variant.service.ts:11]() |

Sources: [packages/core/src/service/services/product.service.ts:3-10](), [packages/core/src/service/services/product-variant.service.ts:3-12]()

### Channel-Specific Visibility

"Multi-Channel Visibility Logic"
```mermaid
graph TB
    DefaultChannel["Default Channel (T_1)"]
    SecondChannel["Second Channel (T_2)"]
    
    Product["Product: Laptop"]
    Variant1["Variant 1: 8GB"]
    Variant2["Variant 2: 16GB"]
    
    DefaultChannel -.assigned.-> Product
    DefaultChannel -.assigned.-> Variant1
    DefaultChannel -.assigned.-> Variant2
    
    SecondChannel -.assigned.-> Product
    SecondChannel -.assigned.-> Variant1
    
    Query1["Query from Default Channel<br/>Returns: Both variants"]
    Query2["Query from Second Channel<br/>Returns: Only Variant 1"]
    
    Product --> Query1
    Product --> Query2
    Variant1 --> Query1
    Variant2 --> Query1
    Variant1 --> Query2
```

When querying from a non-default channel, only entities assigned to that channel are visible [packages/core/e2e/product-channel.e2e-spec.ts:152-167]().

Sources: [packages/core/src/api/resolvers/entity/product-entity.resolver.ts](), [packages/core/e2e/product-channel.e2e-spec.ts:172-188]()

## Pricing System

### ProductVariantPrice Entity

Prices are associate a price with a specific variant, channel, and currency [packages/core/src/entity/product-variant/product-variant-price.entity.ts]().

| Property | Type | Description |
|----------|------|-------------|
| `variantId` | ID | Reference to ProductVariant |
| `channelId` | ID | Channel this price applies to |
| `price` | Money | Base price (integer, smallest currency unit) |
| `currencyCode` | CurrencyCode | Currency (USD, EUR, GBP, etc.) |

Sources: [packages/core/src/entity/product-variant/product-variant-price.entity.ts]()

### Creating and Updating Prices

Prices are managed through `ProductVariantService`. The service publishes `ProductVariantPriceEvent` when changes occur [packages/core/src/service/services/product-variant.service.ts:46]().

Sources: [packages/core/src/service/services/product-variant.service.ts:46]()

## Product Translations

Products and variants support multi-language content through translation entities like `ProductTranslation` [packages/core/src/entity/product/product-translation.entity.ts]() and `ProductVariantTranslation` [packages/core/src/entity/product-variant/product-variant-translation.entity.ts]().

"Translation Resolution Process"
```mermaid
graph LR
    Product["Product (Base)"]
    EnTrans["ProductTranslation (en)"]
    DeTrans["ProductTranslation (de)"]
    
    Product --> EnTrans
    Product --> DeTrans
    
    Query["Query with languageCode: de"]
    Result["Translated Product (de)"]
    
    Query --> Product
    Product --> Result
```

Sources: [packages/core/src/service/helpers/translator/translator.service.ts](), [packages/core/src/service/helpers/locale-string-hydrator/locale-string-hydrator.ts]()

## GraphQL Operations

### List Query Building

The `ListQueryBuilder` is the core utility for fetching paginated lists of products and variants [packages/core/src/service/helpers/list-query-builder/list-query-builder.ts:136](). It dynamically generates SQL based on `ListQueryOptions` [packages/core/src/common/types/common-types.ts:19]().

"ListQueryBuilder Implementation"
```mermaid
graph TD
    Resolver["ProductResolver.products()"]
    Service["ProductService.findAll()"]
    LQB["ListQueryBuilder.build()"]
    Parser["parseFilterParams()"]
    Sorter["parseSortParams()"]
    TypeORM["TypeORM SelectQueryBuilder"]
    
    Resolver --> Service
    Service --> LQB
    LQB --> Sorter
    LQB --> Parser
    Parser --> TypeORM
```

Sources: [packages/core/src/service/helpers/list-query-builder/list-query-builder.ts:136-200](), [packages/core/src/service/helpers/list-query-builder/parse-filter-params.ts:96-120](), [packages/core/src/service/services/product.service.ts:75-124]()

### Filtering and Sorting

Vendure allows complex filtering on products, including filtering by SKUs of related variants [packages/core/src/service/services/product.service.ts:96]() and facet values [packages/core/src/service/services/product.service.ts:92]().

| Filter Field | Mapping | Description |
|--------------|---------|-------------|
| `facetValueId` | `facetValues.id` | Filters products/variants by assigned facets [packages/core/src/service/services/product.service.ts:92]() |
| `sku` | `variants.sku` | Filters products by variant SKU [packages/core/src/service/services/product.service.ts:96]() |
| `optionGroupId` | `optionGroups.id` | Filters products by option groups [packages/core/src/service/services/product.service.ts:103]() |

Sources: [packages/core/src/service/services/product.service.ts:81-105](), [packages/core/src/service/helpers/list-query-builder/parse-filter-params.ts:132-158]()

## Product-Collection Relationship

Products are organized into `Collection` entities through their variants. The `CollectionService` manages these relationships and uses a job queue to update variant assignments when filters change [packages/core/src/service/services/collection.service.ts:127-145]().

"Collection Filter Job Queue"
```mermaid
graph LR
    EventBus["EventBus (ProductEvent)"]
    Subscriber["CollectionService.onModuleInit()"]
    Queue["JobQueue (apply-collection-filters)"]
    Worker["CollectionService.applyCollectionFilters()"]
    
    EventBus --> Subscriber
    Subscriber --> Queue
    Queue --> Worker
```

Sources: [packages/core/src/service/services/collection.service.ts:104-145](), [packages/core/src/entity/collection/collection.entity.ts]()

---

# Page: Collections and Filters

# Collections and Filters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/common/src/shared-types.ts](packages/common/src/shared-types.ts)
- [packages/core/e2e/collection.e2e-spec.ts](packages/core/e2e/collection.e2e-spec.ts)
- [packages/core/e2e/fixtures/e2e-products-collections.csv](packages/core/e2e/fixtures/e2e-products-collections.csv)
- [packages/core/e2e/product-channel.e2e-spec.ts](packages/core/e2e/product-channel.e2e-spec.ts)
- [packages/core/e2e/product-option.e2e-spec.ts](packages/core/e2e/product-option.e2e-spec.ts)
- [packages/core/e2e/product.e2e-spec.ts](packages/core/e2e/product.e2e-spec.ts)
- [packages/core/e2e/shipping-method.e2e-spec.ts](packages/core/e2e/shipping-method.e2e-spec.ts)
- [packages/core/src/api/resolvers/admin/collection.resolver.ts](packages/core/src/api/resolvers/admin/collection.resolver.ts)
- [packages/core/src/api/resolvers/admin/product-option.resolver.ts](packages/core/src/api/resolvers/admin/product-option.resolver.ts)
- [packages/core/src/api/resolvers/admin/product.resolver.ts](packages/core/src/api/resolvers/admin/product.resolver.ts)
- [packages/core/src/api/resolvers/entity/collection-entity.resolver.ts](packages/core/src/api/resolvers/entity/collection-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/country-entity.resolver.ts](packages/core/src/api/resolvers/entity/country-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/facet-entity.resolver.ts](packages/core/src/api/resolvers/entity/facet-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/facet-value-entity.resolver.ts](packages/core/src/api/resolvers/entity/facet-value-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/product-entity.resolver.ts](packages/core/src/api/resolvers/entity/product-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/product-option-entity.resolver.ts](packages/core/src/api/resolvers/entity/product-option-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/product-option-group-entity.resolver.ts](packages/core/src/api/resolvers/entity/product-option-group-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/product-variant-entity.resolver.ts](packages/core/src/api/resolvers/entity/product-variant-entity.resolver.ts)
- [packages/core/src/api/resolvers/shop/shop-products.resolver.ts](packages/core/src/api/resolvers/shop/shop-products.resolver.ts)
- [packages/core/src/api/schema/admin-api/collection-admin.type.graphql](packages/core/src/api/schema/admin-api/collection-admin.type.graphql)
- [packages/core/src/api/schema/admin-api/collection.api.graphql](packages/core/src/api/schema/admin-api/collection.api.graphql)
- [packages/core/src/api/schema/admin-api/product-option-group.api.graphql](packages/core/src/api/schema/admin-api/product-option-group.api.graphql)
- [packages/core/src/api/schema/admin-api/product.api.graphql](packages/core/src/api/schema/admin-api/product.api.graphql)
- [packages/core/src/common/configurable-operation.ts](packages/core/src/common/configurable-operation.ts)
- [packages/core/src/config/promotion/promotion-action.ts](packages/core/src/config/promotion/promotion-action.ts)
- [packages/core/src/config/promotion/promotion-condition.ts](packages/core/src/config/promotion/promotion-condition.ts)
- [packages/core/src/config/shipping-method/default-shipping-calculator.ts](packages/core/src/config/shipping-method/default-shipping-calculator.ts)
- [packages/core/src/config/shipping-method/default-shipping-eligibility-checker.ts](packages/core/src/config/shipping-method/default-shipping-eligibility-checker.ts)
- [packages/core/src/config/shipping-method/shipping-calculator.ts](packages/core/src/config/shipping-method/shipping-calculator.ts)
- [packages/core/src/config/shipping-method/shipping-eligibility-checker.ts](packages/core/src/config/shipping-method/shipping-eligibility-checker.ts)
- [packages/core/src/entity/promotion/promotion.entity.ts](packages/core/src/entity/promotion/promotion.entity.ts)
- [packages/core/src/entity/shipping-method/shipping-method.entity.ts](packages/core/src/entity/shipping-method/shipping-method.entity.ts)
- [packages/core/src/service/helpers/locale-string-hydrator/locale-string-hydrator.ts](packages/core/src/service/helpers/locale-string-hydrator/locale-string-hydrator.ts)
- [packages/core/src/service/helpers/shipping-calculator/shipping-calculator.ts](packages/core/src/service/helpers/shipping-calculator/shipping-calculator.ts)
- [packages/core/src/service/services/collection.service.ts](packages/core/src/service/services/collection.service.ts)
- [packages/core/src/service/services/product-option-group.service.ts](packages/core/src/service/services/product-option-group.service.ts)
- [packages/core/src/service/services/product-option.service.ts](packages/core/src/service/services/product-option.service.ts)
- [packages/core/src/service/services/product-variant.service.ts](packages/core/src/service/services/product-variant.service.ts)
- [packages/core/src/service/services/product.service.ts](packages/core/src/service/services/product.service.ts)

</details>



This document describes the Collection system in Vendure, focusing on how Collections dynamically group ProductVariants using configurable filters. For information about product catalog management, see [Products and Variants](). For search functionality powered by collection data, see [Elasticsearch Plugin]().

## Purpose and Scope

Collections in Vendure provide a hierarchical system for organizing products into logical groups. Unlike static assignments, Collections use **configurable filters** to automatically determine membership based on product or variant attributes. This document covers:

- Collection entity structure and relationships
- The `CollectionFilter` system and built-in filter types
- The job queue-based filter application mechanism
- API operations for creating, updating, and managing collections
- Technical implementation details of filter evaluation using CTEs

---

## Collection Entity Architecture

Collections are organized in a tree structure with a single root collection per channel. Each collection can have child collections and dynamically includes `ProductVariant` entities based on its configured filters.

### Collection Hierarchy

```mermaid
graph TD
    Root["Root Collection<br/>(isRoot: true)"]
    Electronics["Electronics Collection"]
    Computers["Computers Collection"]
    Pear["Pear Collection"]
    
    Root --> Electronics
    Electronics --> Computers
    Computers --> Pear
    
    Electronics -.filters.-> FV1["facetValueCollectionFilter"]
    Computers -.filters.-> FV2["facetValueCollectionFilter"]
    Pear -.filters.-> FV3["facetValueCollectionFilter"]
    
    Electronics -.contains.-> V1["ProductVariants<br/>matching filters"]
    Computers -.contains.-> V2["ProductVariants<br/>matching filters + parent filters"]
    Pear -.contains.-> V3["ProductVariants<br/>matching filters + ancestor filters"]
```
Sources: [packages/core/src/entity/collection/collection.entity.ts:1-120](), [packages/core/e2e/collection.e2e-spec.ts:122-227]()

### Key Collection Properties

| Property | Type | Description |
|----------|------|-------------|
| `id` | `ID` | Unique identifier |
| `name` | `string` | Localized collection name |
| `slug` | `string` | URL-safe identifier (per language) |
| `filters` | `ConfigurableOperation[]` | Filter definitions for this collection |
| `inheritFilters` | `boolean` | Whether to apply ancestor filters |
| `parent` | `Collection` | Parent collection in hierarchy |
| `children` | `Collection[]` | Child collections |
| `productVariants` | `ProductVariant[]` | Variants that match filters (many-to-many) |
| `isPrivate` | `boolean` | Hidden from Shop API if true |
| `isRoot` | `boolean` | True only for root collection |

Sources: [packages/core/src/entity/collection/collection.entity.ts:1-120](), [packages/core/src/service/services/collection.service.ts:36-80]()

---

## Collection Filter System

Filters are `ConfigurableOperation` objects that define the criteria for `ProductVariant` inclusion. Each filter provides a `code`, `args`, and an `apply` method that modifies a TypeORM `QueryBuilder`.

### Filter Execution Flow

```mermaid
graph LR
    Collection["Collection Entity"]
    Filters["filters:<br/>ConfigurableOperation[]"]
    AncestorFilters["Ancestor Filters<br/>(if inheritFilters=true)"]
    QueryBuilder["TypeORM QueryBuilder"]
    FilterTypes["CollectionFilter Implementations"]
    Results["Matching ProductVariant IDs"]
    
    Collection --> Filters
    Collection --> AncestorFilters
    Filters --> FilterTypes
    AncestorFilters --> FilterTypes
    FilterTypes --> QueryBuilder
    QueryBuilder --> Results
    
    FilterTypes -.examples.-> FVFilter["facetValueCollectionFilter"]
    FilterTypes -.examples.-> ProdFilter["productIdCollectionFilter"]
    FilterTypes -.examples.-> VarFilter["variantIdCollectionFilter"]
    FilterTypes -.examples.-> NameFilter["variantNameCollectionFilter"]
```
Sources: [packages/core/src/service/services/collection.service.ts:685-715](), [packages/core/e2e/collection.e2e-spec.ts:4-10]()

### Built-in Filter Types

1.  **`facetValueCollectionFilter`**: Matches variants with specific `FacetValue` assignments. Supports `containsAny` logic. [[packages/core/e2e/collection.e2e-spec.ts:131-145]()]
2.  **`productIdCollectionFilter`**: Matches variants belonging to specific products. [[packages/core/e2e/collection.e2e-spec.ts:7]()]
3.  **`variantIdCollectionFilter`**: Directly matches specific variant IDs. [[packages/core/e2e/collection.e2e-spec.ts:8]()]
4.  **`variantNameCollectionFilter`**: Matches variants by name pattern. [[packages/core/e2e/collection.e2e-spec.ts:9]()]

### ConfigurableOperation and Args
When stored in the database, filter arguments are JSON-encoded strings. The `ConfigArgService` handles the parsing and validation of these arguments against the `ConfigurableOperationDefinition`.

Sources: [packages/core/src/service/services/collection.service.ts:661-671](), [packages/core/src/service/helpers/config-arg/config-arg.service.ts:1-50]()

---

## Filter Application Job Queue

Collection filters are applied asynchronously via a dedicated job queue to prevent performance degradation during large catalog updates.

### Job Queue Architecture

```mermaid
graph TB
    Triggers["Filter Application Triggers"]
    Queue["JobQueue:<br/>apply-collection-filters"]
    Worker["Job Processor"]
    Collections["Collection Entities"]
    Variants["ProductVariant Relations"]
    Events["CollectionModificationEvent"]
    
    T1["Collection Create/Update"] --> Triggers
    T2["Product/Variant Update<br/>(ProductEvent, ProductVariantEvent)"] --> Triggers
    T3["Manual Trigger"] --> Triggers
    
    Triggers --> Queue
    Queue --> Worker
    Worker --> Process["applyCollectionFiltersInternal()"]
    Process --> CTE["CTE Queries<br/>(_filtered_variants,<br/>_existing_variants)"]
    CTE --> Add["Add New Variants"]
    CTE --> Remove["Remove Old Variants"]
    Add --> Variants
    Remove --> Variants
    Worker --> Events
    Events --> Plugins["Search Indexing / Cache Invalidation"]
```
Sources: [packages/core/src/service/services/collection.service.ts:127-191](), [packages/core/src/service/services/collection.service.ts:644-659]()

### Automatic Re-application
The `CollectionService` listens for `ProductEvent` and `ProductVariantEvent`. When product data changes, it triggers the `apply-collection-filters` queue to ensure memberships are up-to-date.

```typescript
// Debounced event subscription in CollectionService
const productEvents$ = this.eventBus.ofType(ProductEvent);
const variantEvents$ = this.eventBus.ofType(ProductVariantEvent);

merge(productEvents$, variantEvents$)
    .pipe(debounceTime(50))
    .subscribe(async event => {
        await this.triggerApplyFiltersJob(event.ctx);
    });
```
Sources: [packages/core/src/service/services/collection.service.ts:104-126]()

### ApplyCollectionFiltersJobData
The job payload contains the target collection IDs. An empty array indicates that all collections in the channel should be re-evaluated.

Sources: [packages/core/src/service/services/collection.service.ts:58-69](), [packages/core/src/service/services/collection.service.ts:135-144]()

---

## Creating and Managing Collections

### Collection Mutations
- **`createCollection`**: Creates a new collection and queues an initial filter application job. [[packages/core/src/service/services/collection.service.ts:486-516]()]
- **`updateCollection`**: Updates collection metadata. If filters are modified, a job is queued for that specific collection. [[packages/core/src/service/services/collection.service.ts:518-545]()]
- **`moveCollection`**: Changes the parent or position of a collection in the hierarchy. [[packages/core/src/service/services/collection.service.ts:568-614]()]

### Preview System
The `previewCollectionVariants` query allows administrators to see which variants would match a set of filters before persisting the collection. It uses the same underlying filter logic but does not write to the database.

Sources: [packages/core/src/service/services/collection.service.ts:446-484](), [packages/core/src/api/resolvers/admin/collection.resolver.ts:88-93]()

---

## Technical Implementation Details

### CTE-Based Filter Application
The core logic in `applyCollectionFiltersInternal` uses Common Table Expressions (CTEs) to calculate the delta between the current variants in a collection and the variants that match the filters.

1.  **`_filtered_variants`**: A CTE representing all variant IDs matching the current filter set.
2.  **`_existing_variants`**: A CTE representing all variant IDs currently associated with the collection.
3.  **`toAdd`**: Result of `_filtered_variants` EXCEPT `_existing_variants`.
4.  **`toRemove`**: Result of `_existing_variants` EXCEPT `_filtered_variants`.

Sources: [packages/core/src/service/services/collection.service.ts:685-794]()

### Performance Controls
- **Chunking**: When adding or removing large numbers of variants, the service processes them in chunks (default 5000) to avoid database parameter limits. [[packages/core/src/service/services/collection.service.ts:761-781]()]
- **`applyAllFiltersOnProductUpdates`**: A flag that can be toggled to disable automatic background updates during bulk operations like CSV imports. [[packages/core/src/service/services/collection.service.ts:616-633]()]

### Multi-Channel Assignment
Collections can be assigned to multiple channels. When a collection is evaluated, the filters are applied within the context of the specific channel's `ProductVariant` availability.

Sources: [packages/core/src/service/services/collection.service.ts:914-999](), [packages/core/src/api/schema/admin-api/collection.api.graphql:86-94]()

---

## CollectionModificationEvent

When the membership of a collection changes, a `CollectionModificationEvent` is fired. This is a critical integration point for the **Elasticsearch Plugin**, which uses this event to trigger partial re-indexing of affected variants.

Sources: [packages/core/src/service/services/collection.service.ts:178-185](), [packages/core/src/event-bus/events/collection-modification-event.ts:1-20]()

---

# Page: Stock Management

# Stock Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/guides/core-concepts/taxes/index.mdx](docs/docs/guides/core-concepts/taxes/index.mdx)
- [license/signatures/version1/cla.json](license/signatures/version1/cla.json)
- [packages/admin-ui/src/lib/core/src/shared/components/product-multi-selector-dialog/product-multi-selector-dialog.component.html](packages/admin-ui/src/lib/core/src/shared/components/product-multi-selector-dialog/product-multi-selector-dialog.component.html)
- [packages/admin-ui/src/lib/core/src/shared/components/product-multi-selector-dialog/product-multi-selector-dialog.component.scss](packages/admin-ui/src/lib/core/src/shared/components/product-multi-selector-dialog/product-multi-selector-dialog.component.scss)
- [packages/core/e2e/fixtures/test-payment-methods.ts](packages/core/e2e/fixtures/test-payment-methods.ts)
- [packages/core/e2e/graphql/shop-definitions.ts](packages/core/e2e/graphql/shop-definitions.ts)
- [packages/core/e2e/order-modification.e2e-spec.ts](packages/core/e2e/order-modification.e2e-spec.ts)
- [packages/core/e2e/order.e2e-spec.ts](packages/core/e2e/order.e2e-spec.ts)
- [packages/core/e2e/shop-order.e2e-spec.ts](packages/core/e2e/shop-order.e2e-spec.ts)
- [packages/core/e2e/stock-control-multi-location.e2e-spec.ts](packages/core/e2e/stock-control-multi-location.e2e-spec.ts)
- [packages/core/e2e/stock-control.e2e-spec.ts](packages/core/e2e/stock-control.e2e-spec.ts)
- [packages/core/src/api/resolvers/admin/order.resolver.ts](packages/core/src/api/resolvers/admin/order.resolver.ts)
- [packages/core/src/api/resolvers/shop/shop-order.resolver.ts](packages/core/src/api/resolvers/shop/shop-order.resolver.ts)
- [packages/core/src/api/schema/admin-api/order.api.graphql](packages/core/src/api/schema/admin-api/order.api.graphql)
- [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts](packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts)
- [packages/core/src/config/payment/dummy-payment-method-handler.ts](packages/core/src/config/payment/dummy-payment-method-handler.ts)
- [packages/core/src/config/payment/example-payment-method-handler.ts](packages/core/src/config/payment/example-payment-method-handler.ts)
- [packages/core/src/config/payment/payment-method-eligibility-checker.ts](packages/core/src/config/payment/payment-method-eligibility-checker.ts)
- [packages/core/src/config/payment/payment-method-handler.ts](packages/core/src/config/payment/payment-method-handler.ts)
- [packages/core/src/config/tax/address-based-tax-zone-strategy.spec.ts](packages/core/src/config/tax/address-based-tax-zone-strategy.spec.ts)
- [packages/core/src/config/tax/address-based-tax-zone-strategy.ts](packages/core/src/config/tax/address-based-tax-zone-strategy.ts)
- [packages/core/src/config/tax/default-tax-zone-strategy.ts](packages/core/src/config/tax/default-tax-zone-strategy.ts)
- [packages/core/src/config/tax/tax-zone-strategy.ts](packages/core/src/config/tax/tax-zone-strategy.ts)
- [packages/core/src/service/helpers/order-modifier/order-modifier.ts](packages/core/src/service/helpers/order-modifier/order-modifier.ts)
- [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts](packages/core/src/service/helpers/order-state-machine/order-state-machine.ts)
- [packages/core/src/service/helpers/order-state-machine/order-state.ts](packages/core/src/service/helpers/order-state-machine/order-state.ts)
- [packages/core/src/service/helpers/utils/order-utils.spec.ts](packages/core/src/service/helpers/utils/order-utils.spec.ts)
- [packages/core/src/service/helpers/utils/order-utils.ts](packages/core/src/service/helpers/utils/order-utils.ts)
- [packages/core/src/service/services/fulfillment.service.ts](packages/core/src/service/services/fulfillment.service.ts)
- [packages/core/src/service/services/order.service.ts](packages/core/src/service/services/order.service.ts)
- [packages/core/src/service/services/payment.service.ts](packages/core/src/service/services/payment.service.ts)
- [packages/core/src/service/services/stock-movement.service.ts](packages/core/src/service/services/stock-movement.service.ts)

</details>



## Purpose and Scope

This document covers Vendure's inventory tracking and stock management system. It explains how stock levels are tracked across multiple locations, how stock movements are recorded during the order lifecycle, and how the multi-location stock system integrates with order fulfillment.

For information about order processing and state transitions, see [Order Management](#4.1). For catalog and product variant configuration, see [Catalog Management](#4.2).

---

## Core Concepts

Vendure's stock management system tracks inventory at the `ProductVariant` level across one or more physical locations. The system records all stock changes as immutable `StockMovement` entities, providing a complete audit trail of inventory changes.

### Key Terminology

| Term | Description |
|------|-------------|
| **stockOnHand** | Physical quantity available at a stock location |
| **stockAllocated** | Quantity reserved for orders (not yet fulfilled) |
| **trackInventory** | Flag controlling whether stock tracking is enabled |
| **StockLocation** | Physical location where inventory is stored |
| **StockLevel** | Quantity of a specific variant at a specific location |
| **StockMovement** | Immutable record of any inventory change |

### Track Inventory Settings

Stock tracking can be configured at three levels (evaluated in order):

1.  **Variant Level**: `ProductVariant.trackInventory` (can be `TRUE`, `FALSE`, or `INHERIT`) [packages/core/src/entity/product-variant/product-variant.entity.ts:1-100]()
2.  **Global Level**: `GlobalSettings.trackInventory` [packages/core/e2e/stock-control.e2e-spec.ts:152-156]()
3.  **Default**: Tracking is enabled by default.

When `trackInventory` is disabled, the system does not enforce stock constraints or create allocations [packages/core/e2e/stock-control.e2e-spec.ts:166-176]().

**Sources:** [packages/core/src/entity/product-variant/product-variant.entity.ts](), [packages/core/e2e/stock-control.e2e-spec.ts:152-176]()

---

## Stock Movement Types

Stock movements are managed by the `StockMovementService`, which handles various types of inventory changes.

### Diagram: Stock Movement Code Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        Adjustment["Manual adjustments"]
        Allocation["Reserved for orders"]
        Sale["Fulfilled to customer"]
        Cancellation["Fulfilled items cancelled"]
        Release["Allocated items released"]
    end
    
    subgraph "Code Entity Space (Entities)"
        StockAdjustment["StockAdjustment entity"]
        AllocationEntity["Allocation entity"]
        SaleEntity["Sale entity"]
        CancellationEntity["Cancellation entity"]
        ReleaseEntity["Release entity"]
    end

    subgraph "Code Entity Space (Service Methods)"
        adjustStock["StockMovementService.adjustProductVariantStock()"]
        createAlloc["StockMovementService.createAllocationsForOrderLines()"]
        createSale["StockMovementService.createSalesForOrderLines()"]
        createCancel["StockMovementService.createCancellationsForOrderLines()"]
        createRelease["StockMovementService.createReleasesForOrderLines()"]
    end
    
    Adjustment --> StockAdjustment --> adjustStock
    Allocation --> AllocationEntity --> createAlloc
    Sale --> SaleEntity --> createSale
    Cancellation --> CancellationEntity --> createCancel
    Release --> ReleaseEntity --> createRelease
```

**Sources:** [packages/core/src/service/services/stock-movement.service.ts:86-323](), [packages/core/src/entity/stock-movement/stock-adjustment.entity.ts](), [packages/core/src/entity/stock-movement/allocation.entity.ts](), [packages/core/src/entity/stock-movement/sale.entity.ts](), [packages/core/src/entity/stock-movement/cancellation.entity.ts](), [packages/core/src/entity/stock-movement/release.entity.ts]()

### Stock Movement Definitions

*   **StockAdjustment**: Created when an administrator manually changes the `stockOnHand` value. The quantity is the delta between old and new values [packages/core/src/service/services/stock-movement.service.ts:86-131]().
*   **Allocation**: Created when an order is placed (typically when payment is settled). It tracks stock reserved for specific `OrderLines` but not yet fulfilled [packages/core/src/service/services/stock-movement.service.ts:136-181]().
*   **Sale**: Created when an order is fulfilled. It represents stock that has physically left the warehouse and references the `Fulfillment` [packages/core/src/service/services/stock-movement.service.ts:183-230]().
*   **Cancellation**: Created when fulfilled order items are cancelled, increasing `stockOnHand` [packages/core/src/service/services/stock-movement.service.ts:232-276]().
*   **Release**: Created when allocated (unfulfilled) order items are cancelled, decreasing `stockAllocated` [packages/core/src/service/services/stock-movement.service.ts:278-323]().

---

## Stock Tracking During Order Lifecycle

### Diagram: Order State to Stock Movement Flow

```mermaid
stateDiagram-v2
    [*] --> AddingItems
    
    AddingItems --> ArrangingPayment: OrderService.transitionToState()
    note right of AddingItems
        OrderModifier.constrainQuantityToSaleable()
        No allocations created yet
    end note
    
    ArrangingPayment --> PaymentSettled: OrderService.addPaymentToOrder()
    note right of ArrangingPayment
        StockMovementService.createAllocationsForOrderLines()
        stockAllocated increases
    end note
    
    PaymentSettled --> Shipped: FulfillmentService.createFulfillment()
    note right of PaymentSettled
        StockMovementService.createSalesForOrderLines()
        stockOnHand decreases
        stockAllocated decreases
    end note
```

### Key Operations

*   **Order Placement**: When an order is placed, `OrderService` triggers `StockMovementService.createAllocationsForOrderLines()` [packages/core/src/service/services/order.service.ts:1140-1160]().
*   **Fulfillment**: `FulfillmentService` manages the creation of `Sale` movements when items are shipped [packages/core/src/service/services/fulfillment.service.ts:1-100]().
*   **Cancellation**: `OrderModifier` determines whether to create a `Release` (for unfulfilled items) or a `Cancellation` (for fulfilled items) [packages/core/src/service/helpers/order-modifier/order-modifier.ts:251-374]().

**Sources:** [packages/core/src/service/services/order.service.ts](), [packages/core/src/service/services/fulfillment.service.ts](), [packages/core/src/service/helpers/order-modifier/order-modifier.ts:251-374]()

---

## Multi-Location Stock Management

Vendure supports tracking stock across multiple physical locations. For detailed technical information on these entities, see **[Stock Locations and Levels](#4.3.1)**.

### StockLocation and StockLevel

*   **StockLocation**: Represents a physical site (warehouse, store) [packages/core/src/entity/stock-location/stock-location.entity.ts:1-50]().
*   **StockLevel**: A junction table tracking `stockOnHand` and `stockAllocated` for a `ProductVariant` at a specific `StockLocation` [packages/core/src/entity/stock-level/stock-level.entity.ts:1-50]().

The `StockLevelService` provides methods to manage these levels, such as `updateStockOnHandForLocation()` and `updateStockAllocatedForLocation()` [packages/core/src/service/services/stock-level.service.ts:1-150]().

**Sources:** [packages/core/src/entity/stock-location/stock-location.entity.ts](), [packages/core/src/entity/stock-level/stock-level.entity.ts](), [packages/core/src/service/services/stock-level.service.ts]()

---

## Stock Location Strategies

The `StockLocationStrategy` interface determines which locations are used for stock operations. For details on the default multi-channel implementation, see **[MultiChannelStockLocationStrategy](#4.3.2)**.

### MultiChannelStockLocationStrategy

The `MultiChannelStockLocationStrategy` is the default implementation that distributes stock operations across locations based on channel assignments [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:1-287]().

```mermaid
graph LR
    subgraph "Strategy Interface"
        SLS["StockLocationStrategy interface"]
    end
    
    subgraph "Implementation"
        MCSLS["MultiChannelStockLocationStrategy class"]
    end
    
    subgraph "Core Methods"
        forAlloc["forAllocation()"]
        forSale["forSale()"]
        forRel["forRelease()"]
        forCan["forCancellation()"]
    end
    
    SLS --> MCSLS
    MCSLS --> forAlloc
    MCSLS --> forSale
    MCSLS --> forRel
    MCSLS --> forCan
```

**Sources:** [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:1-287](), [packages/core/src/config/catalog/stock-location-strategy.ts:1-50]()

---

## Stock Constraints and Validation

### Saleable Stock Calculation

Saleable quantity is calculated as `stockOnHand - stockAllocated`. `ProductVariantService.getSaleableStockLevel()` provides this value, which is used by `OrderModifier.constrainQuantityToSaleable()` to prevent over-selling [packages/core/src/service/helpers/order-modifier/order-modifier.ts:116-132]().

### Insufficient Stock Handling

If a customer attempts to add more items than are available, the Shop API returns an `InsufficientStockError` [packages/core/src/common/error/generated-graphql-shop-errors.ts:67-70](). In the Admin API, creating a fulfillment with insufficient physical stock results in an `InsufficientStockOnHandError` [packages/core/src/common/error/generated-graphql-admin-errors.ts:56-60]().

**Sources:** [packages/core/src/service/helpers/order-modifier/order-modifier.ts:116-132](), [packages/core/src/common/error/generated-graphql-shop-errors.ts](), [packages/core/src/common/error/generated-graphql-admin-errors.ts]()

---

## Querying Stock Movements

Stock movements can be queried via the `StockMovementService.getStockMovementsByProductVariantId()` method, which returns a paginated list of movements for a specific variant [packages/core/src/service/services/stock-movement.service.ts:61-79]().

In the Admin API, these are available through the `ProductVariant.stockMovements` field [packages/core/src/api/schema/admin-api/product.api.graphql:1-100]().

**Sources:** [packages/core/src/service/services/stock-movement.service.ts:61-79](), [packages/core/src/api/schema/admin-api/product.api.graphql]()

---

# Page: Stock Locations and Levels

# Stock Locations and Levels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/guides/core-concepts/taxes/index.mdx](docs/docs/guides/core-concepts/taxes/index.mdx)
- [license/signatures/version1/cla.json](license/signatures/version1/cla.json)
- [packages/admin-ui/src/lib/core/src/shared/components/product-multi-selector-dialog/product-multi-selector-dialog.component.html](packages/admin-ui/src/lib/core/src/shared/components/product-multi-selector-dialog/product-multi-selector-dialog.component.html)
- [packages/admin-ui/src/lib/core/src/shared/components/product-multi-selector-dialog/product-multi-selector-dialog.component.scss](packages/admin-ui/src/lib/core/src/shared/components/product-multi-selector-dialog/product-multi-selector-dialog.component.scss)
- [packages/core/e2e/fixtures/test-payment-methods.ts](packages/core/e2e/fixtures/test-payment-methods.ts)
- [packages/core/e2e/graphql/shop-definitions.ts](packages/core/e2e/graphql/shop-definitions.ts)
- [packages/core/e2e/order-modification.e2e-spec.ts](packages/core/e2e/order-modification.e2e-spec.ts)
- [packages/core/e2e/order.e2e-spec.ts](packages/core/e2e/order.e2e-spec.ts)
- [packages/core/e2e/shop-order.e2e-spec.ts](packages/core/e2e/shop-order.e2e-spec.ts)
- [packages/core/e2e/stock-control-multi-location.e2e-spec.ts](packages/core/e2e/stock-control-multi-location.e2e-spec.ts)
- [packages/core/e2e/stock-control.e2e-spec.ts](packages/core/e2e/stock-control.e2e-spec.ts)
- [packages/core/src/api/resolvers/admin/order.resolver.ts](packages/core/src/api/resolvers/admin/order.resolver.ts)
- [packages/core/src/api/resolvers/shop/shop-order.resolver.ts](packages/core/src/api/resolvers/shop/shop-order.resolver.ts)
- [packages/core/src/api/schema/admin-api/order.api.graphql](packages/core/src/api/schema/admin-api/order.api.graphql)
- [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts](packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts)
- [packages/core/src/config/payment/dummy-payment-method-handler.ts](packages/core/src/config/payment/dummy-payment-method-handler.ts)
- [packages/core/src/config/payment/example-payment-method-handler.ts](packages/core/src/config/payment/example-payment-method-handler.ts)
- [packages/core/src/config/payment/payment-method-eligibility-checker.ts](packages/core/src/config/payment/payment-method-eligibility-checker.ts)
- [packages/core/src/config/payment/payment-method-handler.ts](packages/core/src/config/payment/payment-method-handler.ts)
- [packages/core/src/config/tax/address-based-tax-zone-strategy.spec.ts](packages/core/src/config/tax/address-based-tax-zone-strategy.spec.ts)
- [packages/core/src/config/tax/address-based-tax-zone-strategy.ts](packages/core/src/config/tax/address-based-tax-zone-strategy.ts)
- [packages/core/src/config/tax/default-tax-zone-strategy.ts](packages/core/src/config/tax/default-tax-zone-strategy.ts)
- [packages/core/src/config/tax/tax-zone-strategy.ts](packages/core/src/config/tax/tax-zone-strategy.ts)
- [packages/core/src/service/helpers/order-modifier/order-modifier.ts](packages/core/src/service/helpers/order-modifier/order-modifier.ts)
- [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts](packages/core/src/service/helpers/order-state-machine/order-state-machine.ts)
- [packages/core/src/service/helpers/order-state-machine/order-state.ts](packages/core/src/service/helpers/order-state-machine/order-state.ts)
- [packages/core/src/service/helpers/utils/order-utils.spec.ts](packages/core/src/service/helpers/utils/order-utils.spec.ts)
- [packages/core/src/service/helpers/utils/order-utils.ts](packages/core/src/service/helpers/utils/order-utils.ts)
- [packages/core/src/service/services/fulfillment.service.ts](packages/core/src/service/services/fulfillment.service.ts)
- [packages/core/src/service/services/order.service.ts](packages/core/src/service/services/order.service.ts)
- [packages/core/src/service/services/payment.service.ts](packages/core/src/service/services/payment.service.ts)
- [packages/core/src/service/services/stock-movement.service.ts](packages/core/src/service/services/stock-movement.service.ts)

</details>



This page documents the fundamental entities used for inventory tracking in Vendure: `StockLocation` and `StockLevel`. These entities enable single-location and multi-location inventory management by tracking stock quantities for each product variant at each physical or logical storage location.

For information about how stock is allocated and managed across multiple channels, see [MultiChannelStockLocationStrategy](4.3.2). For broader stock management concepts including stock movements, see [Stock Management](4.3).

---

## Entity Overview

Vendure's inventory system separates the concept of storage locations from the stock quantities themselves:

- **StockLocation**: Represents a physical warehouse, store, or logical inventory location.
- **StockLevel**: Tracks the actual stock quantities for a specific `ProductVariant` at a specific `StockLocation`.

This separation enables:
- Multiple storage locations per variant.
- Independent stock tracking at each location.
- Channel-specific stock location assignments.
- Flexible stock allocation strategies.

**Sources:** [packages/core/e2e/stock-control-multi-location.e2e-spec.ts:113-133]()

---

## StockLocation Entity

### Entity Definition

```mermaid
classDiagram
    class StockLocation {
        +ID id
        +string name
        +string description
        +Channel[] channels
        +DateTime createdAt
        +DateTime updatedAt
    }
    
    class Channel {
        +ID id
        +string code
    }
    
    StockLocation "1" --> "*" Channel : "channels"
```

**Diagram: StockLocation Entity Structure**

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `id` | `ID` | Unique identifier. |
| `name` | `string` | Human-readable name (e.g., "Main Warehouse", "London Store"). |
| `description` | `string` | Optional detailed description. |
| `channels` | `Channel[]` | Channels this location serves (many-to-many relation). |
| `createdAt` | `DateTime` | Creation timestamp. |
| `updatedAt` | `DateTime` | Last update timestamp. |

### Default Stock Location

Every Vendure installation includes a default stock location created during initialization, named "Default Stock Location". This location serves as the fallback for stock tracking when no other locations are configured.

**Sources:** [packages/core/e2e/stock-control-multi-location.e2e-spec.ts:113-119]()

### Creating and Updating Stock Locations

Stock locations are managed via the Admin API using `createStockLocation` and `updateStockLocation` mutations.

```graphql
mutation CreateStockLocation($input: CreateStockLocationInput!) {
    createStockLocation(input: $input) {
        id
        name
        description
    }
}
```

**Sources:** [packages/core/e2e/stock-control-multi-location.e2e-spec.ts:136-152](), [packages/core/e2e/stock-control-multi-location.e2e-spec.ts:154-171]()

---

## StockLevel Entity

### Entity Definition

```mermaid
erDiagram
    "ProductVariant" ||--o{ "StockLevel" : "has many"
    "StockLocation" ||--o{ "StockLevel" : "has many"
    
    "ProductVariant" {
        ID id
        string sku
    }
    
    "StockLocation" {
        ID id
        string name
    }
    
    "StockLevel" {
        ID productVariantId FK
        ID stockLocationId FK
        int stockOnHand
        int stockAllocated
    }
```

**Diagram: StockLevel Entity Relationships**

### Properties

| Property | Type | Description |
|----------|------|-------------|
| `productVariantId` | `ID` | Foreign key to `ProductVariant`. |
| `stockLocationId` | `ID` | Foreign key to `StockLocation`. |
| `stockOnHand` | `int` | Physical inventory count at this location. |
| `stockAllocated` | `int` | Quantity reserved for pending orders. |

### Composite Key and Constraints

The combination of `productVariantId` and `stockLocationId` forms a unique constraint, ensuring each variant has at most one stock level record per location.

**Sources:** [packages/core/e2e/stock-control-multi-location.e2e-spec.ts:578-594](), [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:167-179]()

---

## Stock Quantities Explained

### Stock On Hand

`stockOnHand` represents the physical inventory count at a location. This value:
- Increases when stock is received (via stock adjustments or returns).
- Decreases when items are fulfilled and shipped.
- Is independent of order allocations.

### Stock Allocated

`stockAllocated` represents quantities reserved for orders that have been placed but not yet fulfilled:
- Increases when items are added to orders and the order reaches a state requiring stock allocation (determined by `OrderPlacedStrategy`).
- Decreases when orders are fulfilled (converted to a Sale) or cancelled (Release).
- Does not reduce physical inventory until fulfillment.

### Available Stock Calculation

The saleable/available stock at a location is calculated as:

`availableStock = stockOnHand - stockAllocated - outOfStockThreshold`

Where `outOfStockThreshold` is a safety buffer configured per variant or globally.

**Sources:** [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:112-134](), [packages/core/src/service/helpers/order-modifier/order-modifier.ts:116-132]()

---

## Creating and Managing Stock Levels

### Multi-Location Distribution

A single `ProductVariant` can have stock levels at multiple locations. When querying variants, the `stockLevels` field provides the breakdown per location, while top-level `stockOnHand` fields typically aggregate these values based on the active `StockLocationStrategy`.

**Sources:** [packages/core/e2e/stock-control-multi-location.e2e-spec.ts:173-204](), [packages/core/e2e/stock-control-multi-location.e2e-spec.ts:578-594]()

### Updating Stock Quantities

Stock quantities are modified through:

1.  **Manual Updates**: Via the `updateProductVariants` mutation in the Admin API.
2.  **Order Lifecycle Events**: Handled by `StockMovementService`, which creates `Allocation`, `Sale`, `Release`, and `Cancellation` entities.

```mermaid
stateDiagram-v2
    [*] --> "Created" : "Variant created"
    "Created" --> "StockAdded" : "Manual update (stockOnHand)"
    "StockAdded" --> "Allocated" : "Order Placed (stockAllocated++)"
    "Allocated" --> "Fulfilled" : "Fulfillment (stockOnHand--, stockAllocated--)"
    "Allocated" --> "Released" : "Cancellation (stockAllocated--)"
    "Fulfilled" --> "Cancelled" : "Refund/Return (stockOnHand++)"
```

**Diagram: StockLevel Lifecycle and State Transitions**

**Sources:** [packages/core/e2e/stock-control-multi-location.e2e-spec.ts:243-527](), [packages/core/src/service/helpers/order-modifier/order-modifier.ts:50-53]()

---

## Integration with Stock Location Strategy

The `StockLocationStrategy` (and specifically the `MultiChannelStockLocationStrategy`) determines how these entities are used during order processing:

1.  **Filtering by Channel**: It filters `StockLocation` entities based on the current `RequestContext` channel.
2.  **Allocation Selection**: It determines which location's `StockLevel` should be updated when an order is placed.
3.  **Availability Calculation**: It aggregates `StockLevel` data across permitted locations to return the `saleableStockLevel` for a variant.

**Sources:** [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:19-31](), [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:97-136](), [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:143-161]()

---

# Page: MultiChannelStockLocationStrategy

# MultiChannelStockLocationStrategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/guides/core-concepts/taxes/index.mdx](docs/docs/guides/core-concepts/taxes/index.mdx)
- [license/signatures/version1/cla.json](license/signatures/version1/cla.json)
- [packages/admin-ui/src/lib/core/src/shared/components/product-multi-selector-dialog/product-multi-selector-dialog.component.html](packages/admin-ui/src/lib/core/src/shared/components/product-multi-selector-dialog/product-multi-selector-dialog.component.html)
- [packages/admin-ui/src/lib/core/src/shared/components/product-multi-selector-dialog/product-multi-selector-dialog.component.scss](packages/admin-ui/src/lib/core/src/shared/components/product-multi-selector-dialog/product-multi-selector-dialog.component.scss)
- [packages/core/e2e/stock-control-multi-location.e2e-spec.ts](packages/core/e2e/stock-control-multi-location.e2e-spec.ts)
- [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts](packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts)
- [packages/core/src/config/tax/address-based-tax-zone-strategy.spec.ts](packages/core/src/config/tax/address-based-tax-zone-strategy.spec.ts)
- [packages/core/src/config/tax/address-based-tax-zone-strategy.ts](packages/core/src/config/tax/address-based-tax-zone-strategy.ts)
- [packages/core/src/config/tax/default-tax-zone-strategy.ts](packages/core/src/config/tax/default-tax-zone-strategy.ts)
- [packages/core/src/config/tax/tax-zone-strategy.ts](packages/core/src/config/tax/tax-zone-strategy.ts)

</details>



The `MultiChannelStockLocationStrategy` is the default implementation of the `StockLocationStrategy` interface that manages inventory across multiple stock locations while respecting channel assignments. It determines stock availability and allocates inventory based on which stock locations are associated with the active channel.

This strategy became the default in Vendure 3.1.0, replacing the `DefaultStockLocationStrategy` which does not consider channel assignments. For general stock management concepts, see [Stock Management](#4.3). For information about multi-channel architecture, see [Multi-Channel Architecture](#8.3).

## Overview

In a multi-channel e-commerce setup, different channels (e.g., B2B portal, retail storefront, wholesale platform) may have access to different stock locations. The `MultiChannelStockLocationStrategy` ensures that:

1. Stock availability calculations only include stock from locations assigned to the active channel [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:71-72]]().
2. Stock allocations are made only from locations accessible to the channel [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:92-95]]().
3. Channel-location relationships are cached for performance [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:140-142]]().
4. Inventory tracking settings (`trackInventory`, `outOfStockThreshold`) are respected per variant [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:93-95]]().

```mermaid
graph TB
    Request["RequestContext (ctx)"]
    Strategy["MultiChannelStockLocationStrategy"]
    CacheLayer["channelIdCache (Cache)"]
    
    Request -->|"ctx.channelId"| Strategy
    Strategy -->|"Check cache"| CacheLayer
    
    subgraph "Stock Locations"
        SL1["StockLocation 1<br/>Channels: A, B"]
        SL2["StockLocation 2<br/>Channels: B, C"]
        SL3["StockLocation 3<br/>Channels: A"]
    end
    
    subgraph "If Channel B Active"
        Result["Available from:<br/>StockLocation 1<br/>StockLocation 2"]
    end
    
    Strategy -->|"stockLevelAppliesToActiveChannel"| SL1
    Strategy -->|"stockLevelAppliesToActiveChannel"| SL2
    Strategy -->|"stockLevelAppliesToActiveChannel"| SL3
    
    SL1 -.->|"Match"| Result
    SL2 -.->|"Match"| Result
    SL3 -.->|"No match"| Result
```

Sources: [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:19-31](), [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:143-161]()

## Key Components

### Entity Relationships

The strategy operates on several core entities that define the relationship between products, stock, locations, and channels:

```mermaid
graph LR
    ProductVariant["ProductVariant"]
    StockLevel["StockLevel"]
    StockLocation["StockLocation"]
    Channel["Channel"]
    OrderLine["OrderLine"]
    
    ProductVariant -->|"has multiple"| StockLevel
    StockLevel -->|"belongs to"| StockLocation
    StockLocation -->|"assigned to multiple"| Channel
    OrderLine -->|"references"| ProductVariant
    OrderLine -->|"created in"| Channel
    
    StockLevel -->|"stockOnHand<br/>stockAllocated"| StockLevel
```

Sources: [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:10-13]()

### Class Structure

```mermaid
classDiagram
    class StockLocationStrategy {
        <<interface>>
        +getAvailableStock()
        +forAllocation()
    }
    
    class BaseStockLocationStrategy {
        #connection: TransactionalConnection
        +init(injector: Injector)
    }
    
    class MultiChannelStockLocationStrategy {
        -cacheService: CacheService
        -channelIdCache: Cache
        -eventBus: EventBus
        -globalSettingsService: GlobalSettingsService
        -requestContextCache: RequestContextCacheService
        +getAvailableStock(ctx, productVariantId, stockLevels)
        +forAllocation(ctx, stockLocations, orderLine, quantity)
        -stockLevelAppliesToActiveChannel(ctx, stockLevel)
        -getStockLevelsForVariant(ctx, productVariantId)
        -getVariantStockSettings(ctx, variant)
        -getCacheKey(stockLocationId)
    }
    
    StockLocationStrategy <|.. BaseStockLocationStrategy
    BaseStockLocationStrategy <|-- MultiChannelStockLocationStrategy
```

Sources: [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:32-196]()

## Core Methods

### getAvailableStock()

The `getAvailableStock()` method calculates the total available stock for a `ProductVariant` by summing stock levels only from locations assigned to the active channel.

```mermaid
sequenceDiagram
    participant Caller
    participant Strategy as MultiChannelStockLocationStrategy
    participant Cache as channelIdCache
    participant DB as TransactionalConnection
    
    Caller->>Strategy: getAvailableStock(ctx, variantId, stockLevels)
    
    loop For each StockLevel
        Strategy->>Cache: get(stockLocationId)
        alt Cache Hit
            Cache-->>Strategy: channelIds[]
        else Cache Miss
            Strategy->>DB: getEntityOrThrow(StockLocation)
            DB-->>Strategy: StockLocation with channels
            Strategy->>Cache: set(stockLocationId, channelIds[])
        end
        
        alt ctx.channelId in channelIds
            Strategy->>Strategy: stockOnHand += level.stockOnHand
            Strategy->>Strategy: stockAllocated += level.stockAllocated
        end
    end
    
    Strategy-->>Caller: {stockOnHand, stockAllocated}
```

**Implementation Details:**
- Iterates through all `StockLevel` records for the variant [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:80-86]]().
- For each level, checks if its location applies to the active channel using `stockLevelAppliesToActiveChannel()` [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:81]]().
- Aggregates `stockOnHand` and `stockAllocated` only from applicable locations [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:83-84]]().
- Returns an `AvailableStock` object with totals [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:87]]().

Sources: [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:69-88]()

### forAllocation()

The `forAllocation()` method determines which stock locations should be used when allocating inventory for an `OrderLine`, and how much should be allocated from each location.

```mermaid
graph TB
    Start["forAllocation called"]
    GetSettings["getVariantStockSettings:<br/>inventoryNotTracked<br/>effectiveOutOfStockThreshold"]
    GetLevels["getStockLevelsForVariant"]
    
    Start --> GetSettings
    GetSettings --> GetLevels
    
    subgraph "For Each StockLocation"
        CheckChannel{"stockLevelAppliesToActiveChannel?"}
        CheckQuantity{"quantityAvailable > 0?"}
        CalcAvailable["Calculate quantityAvailable:<br/>stockOnHand - stockAllocated - threshold"]
        AddToList["Add to LocationWithQuantity[]"]
        CheckTotal{"Total allocated >= quantity?"}
    end
    
    GetLevels --> CheckChannel
    CheckChannel -->|Yes| CheckQuantity
    CheckChannel -->|No| CheckTotal
    CheckQuantity -->|Yes| CalcAvailable
    CheckQuantity -->|No| CheckTotal
    CalcAvailable --> AddToList
    AddToList --> CheckTotal
    CheckTotal -->|Yes| Return["Return LocationWithQuantity[]"]
    CheckTotal -->|No| CheckChannel
```

**Key Logic:**
- Respects `trackInventory` setting: if `false`, treats quantity as unlimited [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:120]]().
- Applies `effectiveOutOfStockThreshold` to determine available quantity [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:121]]().
- Iterates through locations in order, allocating what's available [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:116-130]]().
- Stops when the requested quantity is fully allocated or locations are exhausted [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:131-133]]().

Sources: [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:90-136]()

### Algorithm Details

| Step | Action | Code Reference |
|------|--------|----------------|
| 1 | Fetch all `StockLevel` records for the variant | [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:103]]() |
| 2 | Get variant's inventory tracking settings | [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:112-115]]() |
| 3 | Iterate through `stockLocations` parameter | [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:116]]() |
| 4 | Find matching `StockLevel` for each location | [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:117]]() |
| 5 | Check if location applies to active channel | [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:118]]() |
| 6 | Calculate available quantity considering threshold | [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:119-121]]() |
| 7 | Allocate minimum of requested and available | [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:123]]() |
| 8 | Break if fully allocated | [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:131-133]]() |

Sources: [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:97-136]()

## Caching Mechanism

The strategy implements a sophisticated caching system to avoid repeated database queries for channel-location relationships.

```mermaid
graph TB
    subgraph "Cache Initialization"
        Init["init(injector)"]
        CreateCache["Create channelIdCache<br/>TTL: 7 days<br/>Tag: StockLocation"]
        Subscribe["Subscribe to StockLocationEvent"]
    end
    
    subgraph "Cache Usage"
        Request["stockLevelAppliesToActiveChannel"]
        CheckCache{"Cache.get(stockLocationId)?"}
        FetchDB["connection.getEntityOrThrow(StockLocation)<br/>with channels"]
        ExtractIds["Extract channel IDs"]
        StoreCache["Store in channelIdCache"]
        UseCache["Use cached channel IDs"]
    end
    
    subgraph "Cache Invalidation"
        LocationEvent["StockLocationEvent (updated/deleted)"]
        DeleteCache["channelIdCache.delete(cacheKey)"]
    end
    
    Init --> CreateCache
    CreateCache --> Subscribe
    
    Request --> CheckCache
    CheckCache -->|No| FetchDB
    FetchDB --> ExtractIds
    ExtractIds --> StoreCache
    StoreCache --> UseCache
    CheckCache -->|Yes| UseCache
    
    Subscribe --> LocationEvent
    LocationEvent --> DeleteCache
```

**Cache Configuration:**
- **Key Format:** `MultiChannelStockLocationStrategy:StockLocationChannelIds:{stockLocationId}` [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:164]]().
- **TTL:** 7 days [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:56]]().
- **Tag:** `StockLocation` for bulk invalidation [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:57]]().
- **Storage:** Array of channel IDs for each stock location [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:158]]().

Sources: [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:44-67](), [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:143-161](), [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:163-165]()

### Event-Driven Invalidation

The strategy subscribes to `StockLocationEvent` to invalidate cached data when locations are modified [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:63-66]]():

```mermaid
sequenceDiagram
    participant Admin as StockLocationService
    participant EventBus
    participant Strategy as MultiChannelStockLocationStrategy
    participant Cache as channelIdCache
    
    Admin->>EventBus: publish(StockLocationEvent)
    EventBus->>Strategy: .ofType(StockLocationEvent)
    
    alt Event type is NOT 'created'
        Strategy->>Cache: delete(getCacheKey(entity.id))
        Cache-->>Strategy: Entry invalidated
    end
```

Sources: [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:62-66]()

## Configuration

### Using MultiChannelStockLocationStrategy (Default)

Since version 3.1.0, this strategy is used by default. No configuration is required.

### Explicit Configuration

If you want to explicitly configure it or customize settings:

```typescript
import { VendureConfig, MultiChannelStockLocationStrategy } from '@vendure/core';

export const config: VendureConfig = {
  catalogOptions: {
    stockLocationStrategy: new MultiChannelStockLocationStrategy(),
  },
};
```

### Reverting to DefaultStockLocationStrategy

If you need the pre-3.1.0 behavior that ignores channel assignments:

```typescript
import { VendureConfig, DefaultStockLocationStrategy } from '@vendure/core';

export const config: VendureConfig = {
  catalogOptions: {
    stockLocationStrategy: new DefaultStockLocationStrategy(),
  },
};
```

Sources: [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:26-28]()

## Request Context Cache

The strategy also uses `RequestContextCacheService` to cache `StockLevel` queries within a single request [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:168-179]]():

```mermaid
graph LR
    subgraph "Single Request Scope"
        Request["RequestContext (ctx)"]
        
        subgraph "First Call"
            Call1["forAllocation"]
            Query1["Query StockLevels from DB"]
            Cache1["Store in requestContextCache"]
        end
        
        subgraph "Second Call"
            Call2["getAvailableStock"]
            CacheHit["Retrieve from requestContextCache"]
        end
    end
    
    Request --> Call1
    Call1 --> Query1
    Query1 --> Cache1
    
    Request --> Call2
    Call2 --> CacheHit
```

**Cache Key Format:** `MultiChannelStockLocationStrategy.stockLevels.{productVariantId}` [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:170]]().

This prevents redundant database queries when multiple operations need the same stock levels within a single request.

Sources: [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:167-179]()

## Variant Stock Settings

The strategy retrieves and applies variant-specific and global inventory settings via `getVariantStockSettings()` [[packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:181-195]]():

| Setting | Source | Effect |
|---------|--------|--------|
| `trackInventory` | `ProductVariant.trackInventory` or `GlobalSettings.trackInventory` | If false, treats quantity as unlimited |
| `outOfStockThreshold` | `ProductVariant.outOfStockThreshold` or `GlobalSettings.outOfStockThreshold` | Minimum stock level before considered out of stock |
| `useGlobalOutOfStockThreshold` | `ProductVariant.useGlobalOutOfStockThreshold` | Whether to use global or variant-specific threshold |

Sources: [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:181-195]()

## Comparison with DefaultStockLocationStrategy

| Feature | DefaultStockLocationStrategy | MultiChannelStockLocationStrategy |
|---------|----------------------------|----------------------------------|
| **Channel Awareness** | No - considers all stock locations | Yes - only considers locations assigned to active channel |
| **Caching** | Minimal | Extensive caching of channel-location mappings |
| **Default Since** | Pre-3.1.0 | 3.1.0+ |
| **Use Case** | Single-channel or simple multi-channel | True multi-channel with location segregation |
| **Performance** | Good for simple setups | Optimized for complex multi-location, multi-channel |
| **Event Handling** | None | Subscribes to `StockLocationEvent` for cache invalidation |

Sources: [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:19-31]()

## Integration Points

The `MultiChannelStockLocationStrategy` integrates with several core Vendure systems:

```mermaid
graph TB
    Strategy["MultiChannelStockLocationStrategy"]
    
    subgraph "Services"
        GlobalSettings["GlobalSettingsService"]
        StockMovement["StockMovementService"]
        OrderService["OrderService"]
    end
    
    subgraph "Infrastructure"
        EventBus["EventBus"]
        CacheService["CacheService"]
        RequestCache["RequestContextCacheService"]
        Connection["TransactionalConnection"]
    end
    
    subgraph "Entities"
        StockLocation["StockLocation"]
        StockLevel["StockLevel"]
        Channel["Channel"]
        ProductVariant["ProductVariant"]
        OrderLine["OrderLine"]
    end
    
    Strategy --> GlobalSettings
    Strategy --> EventBus
    Strategy --> CacheService
    Strategy --> RequestCache
    Strategy --> Connection
    
    StockMovement --> Strategy
    OrderService --> Strategy
    
    Strategy --> StockLocation
    Strategy --> StockLevel
    Strategy --> Channel
    Strategy --> ProductVariant
    Strategy --> OrderLine
```

Sources: [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:33-53](), [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts:103-109]()

---

# Page: Tax System

# Tax System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/guides/core-concepts/taxes/index.mdx](docs/docs/guides/core-concepts/taxes/index.mdx)
- [license/signatures/version1/cla.json](license/signatures/version1/cla.json)
- [packages/admin-ui/src/lib/core/src/shared/components/product-multi-selector-dialog/product-multi-selector-dialog.component.html](packages/admin-ui/src/lib/core/src/shared/components/product-multi-selector-dialog/product-multi-selector-dialog.component.html)
- [packages/admin-ui/src/lib/core/src/shared/components/product-multi-selector-dialog/product-multi-selector-dialog.component.scss](packages/admin-ui/src/lib/core/src/shared/components/product-multi-selector-dialog/product-multi-selector-dialog.component.scss)
- [packages/core/e2e/stock-control-multi-location.e2e-spec.ts](packages/core/e2e/stock-control-multi-location.e2e-spec.ts)
- [packages/core/src/app.module.ts](packages/core/src/app.module.ts)
- [packages/core/src/bootstrap.ts](packages/core/src/bootstrap.ts)
- [packages/core/src/common/types/injectable-strategy.ts](packages/core/src/common/types/injectable-strategy.ts)
- [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts](packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts)
- [packages/core/src/config/config.module.ts](packages/core/src/config/config.module.ts)
- [packages/core/src/config/config.service.mock.ts](packages/core/src/config/config.service.mock.ts)
- [packages/core/src/config/config.service.ts](packages/core/src/config/config.service.ts)
- [packages/core/src/config/default-config.ts](packages/core/src/config/default-config.ts)
- [packages/core/src/config/index.ts](packages/core/src/config/index.ts)
- [packages/core/src/config/tax/address-based-tax-zone-strategy.spec.ts](packages/core/src/config/tax/address-based-tax-zone-strategy.spec.ts)
- [packages/core/src/config/tax/address-based-tax-zone-strategy.ts](packages/core/src/config/tax/address-based-tax-zone-strategy.ts)
- [packages/core/src/config/tax/default-order-tax-calculation-strategy.ts](packages/core/src/config/tax/default-order-tax-calculation-strategy.ts)
- [packages/core/src/config/tax/default-tax-zone-strategy.ts](packages/core/src/config/tax/default-tax-zone-strategy.ts)
- [packages/core/src/config/tax/order-level-tax-calculation-strategy.ts](packages/core/src/config/tax/order-level-tax-calculation-strategy.ts)
- [packages/core/src/config/tax/order-tax-calculation-strategy.spec.ts](packages/core/src/config/tax/order-tax-calculation-strategy.spec.ts)
- [packages/core/src/config/tax/order-tax-calculation-strategy.ts](packages/core/src/config/tax/order-tax-calculation-strategy.ts)
- [packages/core/src/config/tax/tax-zone-strategy.ts](packages/core/src/config/tax/tax-zone-strategy.ts)
- [packages/core/src/config/vendure-config.ts](packages/core/src/config/vendure-config.ts)
- [packages/core/src/entity/custom-entity-fields.ts](packages/core/src/entity/custom-entity-fields.ts)

</details>



## Purpose and Scope

This document covers the tax calculation system in Vendure, including tax zones, tax categories, tax rates, and the strategies for determining which tax zone applies to an order. The tax system is responsible for calculating the correct tax amounts on orders based on geographic location and product type.

For information about order lifecycle and payment processing, see [Order Management](#4.1). For details on the tax zone strategy implementations, see [Tax Zone Strategies](#4.4.1).

---

## Architecture Overview

The tax system consists of several interconnected components defined in the `VendureConfig.taxOptions` [packages/core/src/config/vendure-config.ts:68-70](). These work together to determine and calculate taxes during order processing and product display.

```mermaid
graph TB
    Order["Order (Entity)"]
    ProductVariant["ProductVariant (Entity)"]
    TaxCategory["TaxCategory (Entity)"]
    Zone["Zone (Entity)"]
    TaxRate["TaxRate (Entity)"]
    Channel["Channel (Entity)"]
    
    TaxZoneStrategy["TaxZoneStrategy<br/>(Interface)"]
    DefaultTaxZoneStrategy["DefaultTaxZoneStrategy"]
    AddressBasedTaxZoneStrategy["AddressBasedTaxZoneStrategy"]
    
    TaxLineCalculationStrategy["TaxLineCalculationStrategy<br/>(Interface)"]
    OrderTaxCalculationStrategy["OrderTaxCalculationStrategy<br/>(Interface)"]
    
    Order -->|"has shippingAddress"| Address["Address"]
    Order -->|"belongs to"| Channel
    Order -->|"contains"| OrderLine["OrderLine"]
    OrderLine -->|"references"| ProductVariant
    
    ProductVariant -->|"assigned to"| TaxCategory
    
    Channel -->|"has defaultTaxZone"| Zone
    Address -->|"in country"| Country["Country"]
    Zone -->|"contains"| Country
    
    TaxRate -->|"applies to"| TaxCategory
    TaxRate -->|"applies in"| Zone
    
    TaxZoneStrategy -.->|"determines active"| Zone
    DefaultTaxZoneStrategy -.->|"implements"| TaxZoneStrategy
    AddressBasedTaxZoneStrategy -.->|"implements"| TaxZoneStrategy
    
    TaxLineCalculationStrategy -->|"calculates tax using"| TaxRate
    
    style TaxZoneStrategy fill:#f9f9f9
    style TaxLineCalculationStrategy fill:#f9f9f9
    style OrderTaxCalculationStrategy fill:#f9f9f9
```

**Tax System Component Relationships**

**Sources:** [packages/core/src/config/vendure-config.ts:68-70](), [packages/core/src/config/tax/tax-zone-strategy.ts:28-35](), [packages/core/src/config/tax/default-tax-zone-strategy.ts:1-20](), [packages/core/src/config/tax/address-based-tax-zone-strategy.ts:1-56]()

---

## Core Entities

### Tax Categories

A `TaxCategory` represents a classification of goods that may be taxed at different rates. Each `ProductVariant` is assigned to exactly one `TaxCategory`. Custom fields can be added to this entity via `CustomTaxCategoryFields` [packages/core/src/entity/custom-entity-fields.ts:46]().

**Common Tax Category Examples:**
| Category | Description | Example Products |
|----------|-------------|------------------|
| Standard | Most goods at the normal rate | Electronics, clothing, furniture |
| Reduced | Goods with reduced tax rate | Books, child car seats |
| Zero | Goods exempt from tax | Essential food items, medicine |

**Sources:** [packages/core/src/entity/custom-entity-fields.ts:46](), [docs/docs/guides/core-concepts/taxes/index.mdx:6-13]()

### Tax Zones

A `Zone` is a geographic region defined by one or more countries. Tax zones are used to determine which tax rates apply based on where the customer is located. The `CustomZoneFields` [packages/core/src/entity/custom-entity-fields.ts:49]() class allows for metadata extension on zones.

**Key Properties:**
- `name` - Display name of the zone (e.g., "European Union", "United Kingdom")
- `members` - Array of `Country` entities that belong to this zone

**Sources:** [packages/core/src/config/tax/tax-zone-strategy.ts:1-36](), [packages/core/src/entity/custom-entity-fields.ts:49]()

### Tax Rates

A `TaxRate` defines the actual percentage rate to apply for a specific combination of `TaxCategory` and `Zone`. Extensions are possible via `CustomTaxRateFields` [packages/core/src/entity/custom-entity-fields.ts:47]().

| Zone | Tax Category | Rate |
|------|--------------|------|
| UK | Standard | 20% |
| UK | Reduced | 5% |
| EU | Standard | 19-27% (varies by country) |

**Sources:** [packages/core/src/entity/custom-entity-fields.ts:47](), [docs/docs/guides/core-concepts/taxes/index.mdx:6-13]()

---

## Tax Zone Determination

The `TaxZoneStrategy` interface defines how Vendure determines which tax zone applies when calculating taxes. This controls which `TaxRate` entries are used.

```mermaid
graph TB
    subgraph "Tax Zone Determination Process"
        Request["RequestContext (ctx)"]
        Strategy["TaxZoneStrategy.<br/>determineTaxZone()"]
        
        Request --> Strategy
        
        Strategy -->|"receives"| Zones["zones: Zone[]"]
        Strategy -->|"receives"| Channel["channel: Channel"]
        Strategy -->|"receives"| Order["order?: Order"]
        
        Strategy -->|"returns"| ActiveZone["Active Zone"]
        
        subgraph "Implementation Options"
            Default["DefaultTaxZoneStrategy<br/>Returns channel.defaultTaxZone"]
            AddressBased["AddressBasedTaxZoneStrategy<br/>Uses order.shippingAddress.countryCode"]
        end
        
        Strategy -.->|"implemented by"| Default
        Strategy -.->|"implemented by"| AddressBased
    end
    
    ActiveZone --> TaxRateLookup["Tax Rate Lookup<br/>by Zone + TaxCategory"]
```

**Tax Zone Strategy Decision Flow**

**Sources:** [packages/core/src/config/tax/tax-zone-strategy.ts:1-36]()

### TaxZoneStrategy Interface

The `TaxZoneStrategy` interface is defined in [packages/core/src/config/tax/tax-zone-strategy.ts:28-35]():

```typescript
export interface TaxZoneStrategy extends InjectableStrategy {
    determineTaxZone(
        ctx: RequestContext,
        zones: Zone[],
        channel: Channel,
        order?: Order,
    ): Zone | Promise<Zone> | undefined;
}
```

**Usage Scenarios:**

| Scenario | Order Argument | Typical Use Case |
|----------|---------------|------------------|
| Product Display | `undefined` | Showing prices on product listing pages [packages/core/src/config/tax/tax-zone-strategy.ts:11-12]() |
| Order Processing | `Order` object | Calculating taxes during checkout [packages/core/src/config/tax/tax-zone-strategy.ts:13-14]() |

**Sources:** [packages/core/src/config/tax/tax-zone-strategy.ts:5-35]()

### DefaultTaxZoneStrategy

The `DefaultTaxZoneStrategy` is the default implementation in `defaultConfig` [packages/core/src/config/default-config.ts:63](). It always returns the `Channel.defaultTaxZone` [packages/core/src/config/tax/default-tax-zone-strategy.ts:15-19]().

**Sources:** [packages/core/src/config/default-config.ts:63](), [packages/core/src/config/tax/default-tax-zone-strategy.ts:1-20]()

### AddressBasedTaxZoneStrategy

The `AddressBasedTaxZoneStrategy` determines the tax zone based on the shipping address country code of the order [packages/core/src/config/tax/address-based-tax-zone-strategy.ts:40-55]().

**Logic Flow:**
1. Extract `countryCode` from `order.shippingAddress.countryCode`.
2. Search through all `zones` to find one containing a matching country code.
3. Fall back to `channel.defaultTaxZone` if no match is found or no order is provided.

**Sources:** [packages/core/src/config/tax/address-based-tax-zone-strategy.ts:1-56](), [docs/docs/guides/core-concepts/taxes/index.mdx:42-46]()

---

## Tax Calculation Process

Vendure uses three main strategies for calculation, configured in `VendureConfig.taxOptions` [packages/core/src/config/vendure-config.ts:68-70]():

1.  **TaxZoneStrategy**: Determines the active zone.
2.  **TaxLineCalculationStrategy**: Calculates the tax lines for a single `OrderLine`. Defaults to `DefaultTaxLineCalculationStrategy` [packages/core/src/config/default-config.ts:62]().
3.  **OrderTaxCalculationStrategy**: Calculates the overall tax for the order. Defaults to `DefaultOrderTaxCalculationStrategy` [packages/core/src/config/default-config.ts:61]().

### Performance Considerations

The `determineTaxZone` method is called frequently (e.g., during product listing). Implementations must be optimized to minimize performance impact [packages/core/src/config/tax/tax-zone-strategy.ts:16-18]().

---

## Configuration

The tax system is configured via `VendureConfig.taxOptions`. These strategies are initialized during the bootstrap process in the `ConfigModule` [packages/core/src/config/config.module.ts:90-91]().

```typescript
// Example configuration in vendure-config.ts
import { AddressBasedTaxZoneStrategy, VendureConfig } from '@vendure/core';

export const config: VendureConfig = {
  taxOptions: {
    taxZoneStrategy: new AddressBasedTaxZoneStrategy(),
    // taxLineCalculationStrategy: new MyCustomTaxLineStrategy(),
  },
};
```

**Sources:** [packages/core/src/config/vendure-config.ts:68-70](), [packages/core/src/config/config.module.ts:131-133]()

---

## Integration with Orders

### Shipping Tax
Shipping costs are subject to tax. The calculation involves `ShippingLineAssignmentStrategy` and `ShippingCalculator` [packages/core/src/config/vendure-config.ts:61-63](). Shipping lines also support custom fields via `CustomShippingLineFields` [packages/core/src/entity/custom-entity-fields.ts:40]().

### GraphQL API
The API distinguishes between prices with and without tax (e.g., `unitPrice` vs `unitPriceWithTax`). This behavior is influenced by the `Channel.pricesIncludeTax` setting [docs/docs/guides/core-concepts/taxes/index.mdx:6-13]().

**Sources:** [packages/core/src/config/vendure-config.ts:61-63](), [packages/core/src/entity/custom-entity-fields.ts:40](), [docs/docs/guides/core-concepts/taxes/index.mdx:14-38]()

---

## Child Pages

For more detailed technical information on specific tax strategies, see:
- [Tax Zone Strategies](#4.4.1) — Detailed breakdown of `TaxZoneStrategy` implementations.

---

# Page: Tax Zone Strategies

# Tax Zone Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/guides/core-concepts/taxes/index.mdx](docs/docs/guides/core-concepts/taxes/index.mdx)
- [license/signatures/version1/cla.json](license/signatures/version1/cla.json)
- [packages/admin-ui/src/lib/core/src/shared/components/product-multi-selector-dialog/product-multi-selector-dialog.component.html](packages/admin-ui/src/lib/core/src/shared/components/product-multi-selector-dialog/product-multi-selector-dialog.component.html)
- [packages/admin-ui/src/lib/core/src/shared/components/product-multi-selector-dialog/product-multi-selector-dialog.component.scss](packages/admin-ui/src/lib/core/src/shared/components/product-multi-selector-dialog/product-multi-selector-dialog.component.scss)
- [packages/core/e2e/stock-control-multi-location.e2e-spec.ts](packages/core/e2e/stock-control-multi-location.e2e-spec.ts)
- [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts](packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts)
- [packages/core/src/config/tax/address-based-tax-zone-strategy.spec.ts](packages/core/src/config/tax/address-based-tax-zone-strategy.spec.ts)
- [packages/core/src/config/tax/address-based-tax-zone-strategy.ts](packages/core/src/config/tax/address-based-tax-zone-strategy.ts)
- [packages/core/src/config/tax/default-tax-zone-strategy.ts](packages/core/src/config/tax/default-tax-zone-strategy.ts)
- [packages/core/src/config/tax/tax-zone-strategy.ts](packages/core/src/config/tax/tax-zone-strategy.ts)

</details>



This page documents the `TaxZoneStrategy` interface and its implementations, which determine which tax `Zone` applies when calculating taxes on products and orders. For broader information about the tax system, see [Tax System](#4.4). For information about how tax rates are calculated once the zone is determined, see the tax line calculation strategies.

**Sources:** [packages/core/src/config/tax/tax-zone-strategy.ts:1-36]()

---

## Purpose of Tax Zone Strategies

The `TaxZoneStrategy` determines which `Zone` to use when calculating tax rates. This is critical because tax rates are defined per `Zone` and `TaxCategory` combination. The strategy is invoked in two distinct scenarios:

1. **Product Display**: When showing `ProductVariant` prices to customers, the strategy determines the applicable tax zone without reference to a specific `Order` (the `order` parameter is `undefined`). [packages/core/src/config/tax/tax-zone-strategy.ts:11-12]()

2. **Order Processing**: When calculating taxes for items in a specific `Order`, the strategy can use order information such as shipping or billing addresses to determine the applicable zone. [packages/core/src/config/tax/tax-zone-strategy.ts:13-14]()

The strategy is called frequently during typical user sessions, so implementations must be designed for minimal performance impact. [packages/core/src/config/tax/tax-zone-strategy.ts:16-17]()

**Sources:** [packages/core/src/config/tax/tax-zone-strategy.ts:5-27]()

---

## TaxZoneStrategy Interface

```mermaid
classDiagram
    class TaxZoneStrategy {
        <<interface>>
        +determineTaxZone(ctx: RequestContext, zones: Zone[], channel: Channel, order?: Order) Zone|Promise~Zone~|undefined
    }
    
    class InjectableStrategy {
        <<interface>>
        +init(injector: Injector) void|Promise~void~
        +destroy() void|Promise~void~
    }
    
    class DefaultTaxZoneStrategy {
        +determineTaxZone(ctx, zones, channel, order?) Zone
    }
    
    class AddressBasedTaxZoneStrategy {
        +determineTaxZone(ctx, zones, channel, order?) Zone
    }
    
    TaxZoneStrategy --|> InjectableStrategy
    DefaultTaxZoneStrategy ..|> TaxZoneStrategy
    AddressBasedTaxZoneStrategy ..|> TaxZoneStrategy
```

**Diagram: TaxZoneStrategy interface hierarchy**

The `TaxZoneStrategy` interface extends `InjectableStrategy` and defines a single method:

| Method | Parameters | Return Type | Description |
|--------|-----------|-------------|-------------|
| `determineTaxZone` | `ctx: RequestContext`<br/>`zones: Zone[]`<br/>`channel: Channel`<br/>`order?: Order` | `Zone \| Promise<Zone> \| undefined` | Returns the applicable tax zone for the current context |

**Sources:** [packages/core/src/config/tax/tax-zone-strategy.ts:28-35]()

---

## Strategy Execution Flow

```mermaid
flowchart TD
    Start["Tax Calculation Required"]
    CheckOrder{"Order Context<br/>Available?"}
    CallStrategy["Call strategy.determineTaxZone()"]
    HasOrder["Pass order to strategy"]
    NoOrder["Pass undefined for order"]
    GetZones["Retrieve all Zones"]
    GetChannel["Get current Channel"]
    
    Strategy["TaxZoneStrategy<br/>Implementation"]
    ReturnZone["Return applicable Zone"]
    FetchRate["Fetch TaxRate for Zone<br/>and TaxCategory"]
    Calculate["Calculate tax amount"]
    
    Start --> CheckOrder
    CheckOrder -->|Yes| HasOrder
    CheckOrder -->|No| NoOrder
    HasOrder --> GetZones
    NoOrder --> GetZones
    GetZones --> GetChannel
    GetChannel --> CallStrategy
    CallStrategy --> Strategy
    Strategy --> ReturnZone
    ReturnZone --> FetchRate
    FetchRate --> Calculate
```

**Diagram: Tax zone determination flow in tax calculation pipeline**

**Sources:** [packages/core/src/config/tax/tax-zone-strategy.ts:9-17](), [docs/docs/guides/core-concepts/taxes/index.mdx:40-48]()

---

## DefaultTaxZoneStrategy

The `DefaultTaxZoneStrategy` is the simplest implementation, always returning the `Channel`'s configured default tax zone. This strategy ignores the `order` parameter entirely. [packages/core/src/config/tax/default-tax-zone-strategy.ts:16-18]()

### Implementation

```mermaid
flowchart LR
    Input["determineTaxZone() called"]
    GetDefault["Access channel.defaultTaxZone"]
    Return["Return default Zone"]
    
    Input --> GetDefault
    GetDefault --> Return
```

**Diagram: DefaultTaxZoneStrategy logic flow**

The implementation is straightforward:

```typescript
// From packages/core/src/config/tax/default-tax-zone-strategy.ts:16-18
determineTaxZone(ctx: RequestContext, zones: Zone[], channel: Channel, order?: Order): Zone {
    return channel.defaultTaxZone;
}
```

### Use Cases

This strategy is appropriate when:
- Operating in a single tax jurisdiction.
- Tax rates don't vary based on customer location.
- All customers are charged the same tax regardless of shipping destination.

**Sources:** [packages/core/src/config/tax/default-tax-zone-strategy.ts:1-20]()

---

## AddressBasedTaxZoneStrategy

The `AddressBasedTaxZoneStrategy` determines the tax zone based on the shipping address of the `Order`. This is essential for cross-border e-commerce and scenarios like the EU's One-Stop-Shop (OSS) VAT scheme. [packages/core/src/config/tax/address-based-tax-zone-strategy.ts:12-13]()

### Decision Logic

```mermaid
flowchart TD
    Start["determineTaxZone() called"]
    HasOrder{"order parameter<br/>provided?"}
    HasAddress{"order.shippingAddress<br/>exists?"}
    GetCountry["Extract countryCode from<br/>order.shippingAddress"]
    
    FindZone["Search zones array for Zone<br/>containing countryCode"]
    ZoneFound{"Matching Zone<br/>found?"}
    
    LogWarning["Logger.debug:<br/>No tax zone found for country"]
    ReturnDefault["Return channel.defaultTaxZone"]
    ReturnMatched["Return matched Zone"]
    
    Start --> HasOrder
    HasOrder -->|No| ReturnDefault
    HasOrder -->|Yes| HasAddress
    HasAddress -->|No| ReturnDefault
    HasAddress -->|Yes| GetCountry
    GetCountry --> FindZone
    FindZone --> ZoneFound
    ZoneFound -->|No| LogWarning
    ZoneFound -->|Yes| ReturnMatched
    LogWarning --> ReturnDefault
```

**Diagram: AddressBasedTaxZoneStrategy decision tree**

### Implementation Details

The strategy implementation:

1. Checks if an `order` is provided and has a `shippingAddress.countryCode`. [packages/core/src/config/tax/address-based-tax-zone-strategy.ts:41-42]()
2. Searches through the `zones` array to find a zone whose members include the country code. [packages/core/src/config/tax/address-based-tax-zone-strategy.ts:43]()
3. Returns the matched zone if found. [packages/core/src/config/tax/address-based-tax-zone-strategy.ts:45]()
4. Logs a debug message and returns `channel.defaultTaxZone` as fallback. [packages/core/src/config/tax/address-based-tax-zone-strategy.ts:47-52]()

**Sources:** [packages/core/src/config/tax/address-based-tax-zone-strategy.ts:40-55]()

### Test Scenarios

The strategy's behavior is verified through several test cases in `address-based-tax-zone-strategy.spec.ts`:

| Test Case | Order State | Expected Result |
|-----------|-------------|-----------------|
| Matching country | `shippingAddress.countryCode = 'DE'` | Returns "DE Zone" [packages/core/src/config/tax/address-based-tax-zone-strategy.spec.ts:20-27]() |
| Non-matching country | `billingAddress.countryCode = 'FR'` | Returns "Default Zone" [packages/core/src/config/tax/address-based-tax-zone-strategy.spec.ts:29-33]() |
| No order provided | `order = undefined` | Returns "Default Zone" [packages/core/src/config/tax/address-based-tax-zone-strategy.spec.ts:35-38]() |
| Empty order | No addresses set | Returns "Default Zone" [packages/core/src/config/tax/address-based-tax-zone-strategy.spec.ts:40-44]() |

Note that the strategy specifically checks the **shipping address** country, not the billing address. [packages/core/src/config/tax/address-based-tax-zone-strategy.ts:41]()

**Sources:** [packages/core/src/config/tax/address-based-tax-zone-strategy.spec.ts:7-45]()

---

## Configuration

### Setting the Strategy

Tax zone strategies are configured in `VendureConfig` under the `taxOptions` property:

```typescript
// Default configuration (DefaultTaxZoneStrategy)
import { VendureConfig, DefaultTaxZoneStrategy } from '@vendure/core';

export const config: VendureConfig = {
  taxOptions: {
    taxZoneStrategy: new DefaultTaxZoneStrategy(),
  },
};
```

```typescript
// Address-based configuration
import { VendureConfig, AddressBasedTaxZoneStrategy } from '@vendure/core';

export const config: VendureConfig = {
  taxOptions: {
    taxZoneStrategy: new AddressBasedTaxZoneStrategy(),
  },
};
```

**Sources:** [docs/docs/guides/core-concepts/taxes/index.mdx:61-78](), [packages/core/src/config/tax/address-based-tax-zone-strategy.ts:25-34]()

### Zone and TaxRate Setup

For the strategies to work correctly, you must configure:

| Entity | Configuration Required |
|--------|----------------------|
| **Zone** | Define zones with member countries. [docs/docs/guides/core-concepts/taxes/index.mdx:10]() |
| **TaxCategory** | Create categories for different product types. [docs/docs/guides/core-concepts/taxes/index.mdx:9]() |
| **TaxRate** | Define rates for each Zone + TaxCategory combination. [docs/docs/guides/core-concepts/taxes/index.mdx:10]() |
| **Channel** | Set `defaultTaxZone` for fallback behavior. [docs/docs/guides/core-concepts/taxes/index.mdx:11]() |

**Sources:** [docs/docs/guides/core-concepts/taxes/index.mdx:7-14]()

---

## Integration Context

```mermaid
flowchart TB
    subgraph "Product Display"
        ProdVariant["ProductVariant<br/>price calculation"]
        NoOrder["No Order context"]
    end
    
    subgraph "Order Processing"
        AddToOrder["Add item to Order"]
        OrderContext["Order with addresses"]
    end
    
    subgraph "Tax Calculation Pipeline"
        TaxZoneStrat["TaxZoneStrategy<br/>determineTaxZone()"]
        FetchRate["Fetch TaxRate<br/>for Zone + TaxCategory"]
        TaxLineCalc["TaxLineCalculationStrategy<br/>calculate()"]
    end
    
    subgraph "Data Sources"
        Zones[("All Zones<br/>from database")]
        Channel[("Current Channel<br/>from RequestContext")]
        Order[("Order entity<br/>(optional)")]
    end
    
    ProdVariant --> TaxZoneStrat
    NoOrder -.->|order = undefined| TaxZoneStrat
    
    AddToOrder --> TaxZoneStrat
    OrderContext -.->|order provided| TaxZoneStrat
    
    Zones --> TaxZoneStrat
    Channel --> TaxZoneStrat
    Order -.-> TaxZoneStrat
    
    TaxZoneStrat --> FetchRate
    FetchRate --> TaxLineCalc
```

**Diagram: TaxZoneStrategy integration in the tax calculation system**

The strategy is invoked during both product display and order processing, receiving different contexts in each case. The returned `Zone` is then used to fetch the appropriate `TaxRate`, which feeds into the `TaxLineCalculationStrategy` for final tax calculation. [docs/docs/guides/core-concepts/taxes/index.mdx:42-49]()

**Sources:** [packages/core/src/config/tax/tax-zone-strategy.ts:5-27](), [docs/docs/guides/core-concepts/taxes/index.mdx:40-49]()

---

## Implementation Notes

### Performance Considerations

Since `determineTaxZone()` is called very frequently (on every product view and order calculation), implementations should:

- Avoid expensive database queries within the method. [packages/core/src/config/tax/tax-zone-strategy.ts:16-17]()
- Use simple logic that executes quickly.
- Leverage the provided `zones` array rather than querying the database.

The `AddressBasedTaxZoneStrategy` iterates through the in-memory `zones` array, avoiding database queries during execution. [packages/core/src/config/tax/address-based-tax-zone-strategy.ts:43]()

**Sources:** [packages/core/src/config/tax/tax-zone-strategy.ts:16-17](), [packages/core/src/config/tax/address-based-tax-zone-strategy.ts:40-55]()

### Logging

The `AddressBasedTaxZoneStrategy` logs debug messages when no matching zone is found, helping with troubleshooting configuration issues. The log includes the country code, order code, and the fallback zone being used. [packages/core/src/config/tax/address-based-tax-zone-strategy.ts:47-51]()

**Sources:** [packages/core/src/config/tax/address-based-tax-zone-strategy.ts:47-51]()

### Custom Implementations

To create a custom strategy:

1. Implement the `TaxZoneStrategy` interface. [packages/core/src/config/tax/tax-zone-strategy.ts:28]()
2. Optionally override the `init()` method from `InjectableStrategy` if you need access to services. [packages/core/src/config/tax/tax-zone-strategy.ts:28]()
3. Implement `determineTaxZone()` with your custom logic. [packages/core/src/config/tax/tax-zone-strategy.ts:29-34]()
4. Configure it in `VendureConfig.taxOptions.taxZoneStrategy`. [packages/core/src/config/tax/tax-zone-strategy.ts:21-24]()

**Sources:** [packages/core/src/config/tax/tax-zone-strategy.ts:28-35]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/guides/developer-guide/cli/add-command.webp](docs/docs/guides/developer-guide/cli/add-command.webp)
- [docs/docs/guides/developer-guide/cli/migrate-command.webp](docs/docs/guides/developer-guide/cli/migrate-command.webp)
- [docs/docs/guides/developer-guide/error-handling/index.mdx](docs/docs/guides/developer-guide/error-handling/index.mdx)
- [docs/docs/guides/developer-guide/plugins/index.mdx](docs/docs/guides/developer-guide/plugins/index.mdx)
- [docs/docs/guides/storefront/codegen/index.mdx](docs/docs/guides/storefront/codegen/index.mdx)
- [packages/core/e2e/fixtures/test-plugins/slow-mutation-plugin.ts](packages/core/e2e/fixtures/test-plugins/slow-mutation-plugin.ts)
- [packages/core/e2e/fixtures/test-plugins/with-config.ts](packages/core/e2e/fixtures/test-plugins/with-config.ts)
- [packages/core/e2e/fixtures/test-plugins/with-global-providers.ts](packages/core/e2e/fixtures/test-plugins/with-global-providers.ts)
- [packages/core/e2e/parallel-transactions.e2e-spec.ts](packages/core/e2e/parallel-transactions.e2e-spec.ts)
- [packages/core/e2e/plugin.e2e-spec.ts](packages/core/e2e/plugin.e2e-spec.ts)
- [packages/core/src/api/api-internal-modules.ts](packages/core/src/api/api-internal-modules.ts)
- [packages/core/src/api/api.module.ts](packages/core/src/api/api.module.ts)
- [packages/core/src/api/common/parse-context.ts](packages/core/src/api/common/parse-context.ts)
- [packages/core/src/api/config/configure-graphql-module.ts](packages/core/src/api/config/configure-graphql-module.ts)
- [packages/core/src/api/config/get-final-vendure-schema.ts](packages/core/src/api/config/get-final-vendure-schema.ts)
- [packages/core/src/api/config/graphql-custom-fields.ts](packages/core/src/api/config/graphql-custom-fields.ts)
- [packages/core/src/api/constants.ts](packages/core/src/api/constants.ts)
- [packages/core/src/api/index.ts](packages/core/src/api/index.ts)
- [packages/core/src/api/middleware/exception-logger.filter.ts](packages/core/src/api/middleware/exception-logger.filter.ts)
- [packages/core/src/common/error/error-result.ts](packages/core/src/common/error/error-result.ts)
- [packages/core/src/config/logger/default-logger.spec.ts](packages/core/src/config/logger/default-logger.spec.ts)
- [packages/core/src/config/logger/default-logger.ts](packages/core/src/config/logger/default-logger.ts)
- [packages/core/src/config/logger/vendure-logger.ts](packages/core/src/config/logger/vendure-logger.ts)
- [packages/core/src/data-import/data-import.module.ts](packages/core/src/data-import/data-import.module.ts)
- [packages/core/src/entity/fulfillment/fulfillment.entity.ts](packages/core/src/entity/fulfillment/fulfillment.entity.ts)
- [packages/core/src/i18n/i18n-error.ts](packages/core/src/i18n/i18n-error.ts)
- [packages/core/src/migrate.ts](packages/core/src/migrate.ts)
- [packages/core/src/plugin/dynamic-plugin-api.module.ts](packages/core/src/plugin/dynamic-plugin-api.module.ts)
- [packages/core/src/plugin/plugin-metadata.ts](packages/core/src/plugin/plugin-metadata.ts)
- [packages/core/src/plugin/plugin.module.ts](packages/core/src/plugin/plugin.module.ts)
- [packages/core/src/plugin/vendure-plugin.ts](packages/core/src/plugin/vendure-plugin.ts)
- [packages/core/src/service/index.ts](packages/core/src/service/index.ts)
- [packages/core/src/service/service.module.ts](packages/core/src/service/service.module.ts)
- [packages/dev-server/example-plugins/wishlist-plugin/service/wishlist.service.ts](packages/dev-server/example-plugins/wishlist-plugin/service/wishlist.service.ts)
- [packages/dev-server/test-plugins/dynamic-entities-plugin.ts](packages/dev-server/test-plugins/dynamic-entities-plugin.ts)

</details>



The Vendure plugin system is the primary architecture for extending core functionality without modifying the core codebase. Built on top of NestJS modules, plugins allow developers to register custom entities, extend GraphQL APIs, implement strategy patterns, add custom fields, and modify system configuration.

For details on the configuration system itself, see [Configuration System](#2.1). For information on background tasks, see [Job Queue Plugin](#5.4).

---

## Plugin Architecture Overview

The system uses the `@VendurePlugin` decorator to provide metadata that instructs Vendure how to integrate extensions during bootstrap. Plugins are processed in two distinct phases: configuration modification during `preBootstrapConfig()`, followed by runtime initialization through NestJS's dependency injection.

### Plugin Integration Flow

```mermaid
graph TB
    subgraph "Plugin Definition"
        PluginClass["Plugin Class<br/>(NestJS Module)"]
        Decorator["@VendurePlugin()"]
        Metadata["VendurePluginMetadata<br/>- configuration<br/>- entities<br/>- shopApiExtensions<br/>- adminApiExtensions"]
        
        Decorator -->|applies| PluginClass
        Decorator -->|stores| Metadata
    end
    
    subgraph "Bootstrap Phase"
        UserConfig["VendureConfig.plugins"]
        PreBootstrap["preBootstrapConfig()"]
        RunPluginConfigs["runPluginConfigurations()"]
        MergeEntities["getAllEntities()"]
        
        UserConfig -->|input| PreBootstrap
        PreBootstrap --> RunPluginConfigs
        PreBootstrap --> MergeEntities
    end
    
    subgraph "API Extension Phase"
        AdminAPI["AdminApiModule"]
        ShopAPI["ShopApiModule"]
        DynamicModules["createDynamicGraphQlModulesForPlugins()"]
        SchemaBuilder["getFinalVendureSchema()"]
        
        AdminAPI --> DynamicModules
        ShopAPI --> DynamicModules
        DynamicModules --> SchemaBuilder
    end
    
    PluginClass -->|registered in| UserConfig
    Metadata -->|read by| RunPluginConfigs
    Metadata -->|read by| MergeEntities
    Metadata -->|read by| DynamicModules
```

**Sources:** [packages/core/src/plugin/vendure-plugin.ts:164-197](), [packages/core/src/api/config/configure-graphql-module.ts:127-134](), [packages/core/src/plugin/dynamic-plugin-api.module.ts:8-39]()

---

## The @VendurePlugin Decorator

The `@VendurePlugin` decorator accepts a `VendurePluginMetadata` object that extends NestJS's `ModuleMetadata`.

### VendurePluginMetadata Properties

| Property | Type | Description |
|----------|------|-------------|
| `configuration` | `PluginConfigurationFn` | Modifies `VendureConfig` before bootstrap [packages/core/src/plugin/vendure-plugin.ts:28]() |
| `shopApiExtensions` | `APIExtensionDefinition` | GraphQL extensions for Shop API [packages/core/src/plugin/vendure-plugin.ts:34]() |
| `adminApiExtensions` | `APIExtensionDefinition` | GraphQL extensions for Admin API [packages/core/src/plugin/vendure-plugin.ts:40]() |
| `entities` | `Array<Type<any>>` | Custom TypeORM database entities [packages/core/src/plugin/vendure-plugin.ts:45]() |
| `compatibility` | `string` | Semver range for Vendure core [packages/core/src/plugin/vendure-plugin.ts:70]() |

**Sources:** [packages/core/src/plugin/vendure-plugin.ts:23-71]()

---

## Extension Point 1: Configuration Functions

The `configuration` function allows plugins to modify the `VendureConfig` object before the server bootstraps. This is commonly used to add custom fields or register strategies.

```typescript
@VendurePlugin({
    configuration: config => {
        config.customFields.Customer.push({
            type: 'string',
            name: 'avatarUrl',
            list: true,
        });
        return config;
    },
})
export class AvatarPlugin {}
```

**Sources:** [docs/docs/guides/developer-guide/plugins/index.mdx:37-53](), [packages/core/src/plugin/vendure-plugin.ts:119-121]()

---

## Extension Point 2: GraphQL API Extensions

Plugins can extend both the Admin and Shop GraphQL APIs. This is handled by `createDynamicGraphQlModulesForPlugins`, which creates NestJS modules for plugin resolvers.

### API Extension Architecture

```mermaid
graph LR
    subgraph "Plugin Metadata"
        Resolvers["Resolvers<br/>(NestJS Classes)"]
        Schema["Schema<br/>(DocumentNode)"]
    end

    subgraph "Core API Pipeline"
        DynMod["createDynamicGraphQlModulesForPlugins()"]
        FinalSchema["getFinalVendureSchema()"]
        AddFields["addGraphQLCustomFields()"]
    end

    Resolvers --> DynMod
    Schema --> FinalSchema
    FinalSchema --> AddFields
```

**Sources:** [packages/core/src/plugin/dynamic-plugin-api.module.ts:15-34](), [packages/core/src/api/config/get-final-vendure-schema.ts:1-147](), [packages/core/src/api/config/graphql-custom-fields.ts:28-32]()

---

## Extension Point 3: Custom Fields

Vendure allows adding custom data to built-in entities. These fields are automatically added to the database schema and GraphQL API via `addGraphQLCustomFields`.

| Field Type | GraphQL Representation | Database Storage |
|------------|------------------------|------------------|
| `string` | `String` | `varchar` |
| `int` | `Int` | `int` |
| `relation` | Custom Type | Foreign Key |
| `struct` | JSON Object | `json` / `text` |

**Sources:** [packages/core/src/api/config/graphql-custom-fields.ts:101-131](), [packages/core/src/api/config/graphql-custom-fields.ts:151-158]()

---

## Core Plugins

Vendure includes several built-in plugins that implement critical e-commerce features using the standard plugin architecture:

- **Creating Plugins:** Learn to use the `@VendurePlugin` decorator and extension points. For details, see [Creating Plugins](#5.1).
- **Plugin Extension Points:** Deep dive into strategies, custom entities, and API extensions. For details, see [Plugin Extension Points](#5.2).
- **Elasticsearch Plugin:** Full-text search with custom mappings and script fields. For details, see [Elasticsearch Plugin](#5.3).
- **Job Queue Plugin:** Background job processing with BullMQ support. For details, see [Job Queue Plugin](#5.4).
- **Asset Server Plugin:** Image processing with Sharp and S3 storage. For details, see [Asset Server Plugin](#5.5).
- **Email Plugin:** Event-driven email sending with Handlebars/MJML. For details, see [Email Plugin](#5.6).
- **Payments Plugin:** Integrations for Stripe, Mollie, and Braintree. For details, see [Payments Plugin](#5.7).
- **Additional Plugins:** Security hardening, Telemetry, and Sentry integration. For details, see [Additional Plugins](#5.8).

**Sources:** [docs/docs/guides/developer-guide/plugins/index.mdx:28-31]()

---

# Page: Creating Plugins

# Creating Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/guides/developer-guide/cli/add-command.webp](docs/docs/guides/developer-guide/cli/add-command.webp)
- [docs/docs/guides/developer-guide/cli/migrate-command.webp](docs/docs/guides/developer-guide/cli/migrate-command.webp)
- [docs/docs/guides/developer-guide/error-handling/index.mdx](docs/docs/guides/developer-guide/error-handling/index.mdx)
- [docs/docs/guides/developer-guide/plugins/index.mdx](docs/docs/guides/developer-guide/plugins/index.mdx)
- [docs/docs/guides/storefront/codegen/index.mdx](docs/docs/guides/storefront/codegen/index.mdx)
- [packages/core/e2e/fixtures/test-plugins/slow-mutation-plugin.ts](packages/core/e2e/fixtures/test-plugins/slow-mutation-plugin.ts)
- [packages/core/e2e/fixtures/test-plugins/with-config.ts](packages/core/e2e/fixtures/test-plugins/with-config.ts)
- [packages/core/e2e/fixtures/test-plugins/with-global-providers.ts](packages/core/e2e/fixtures/test-plugins/with-global-providers.ts)
- [packages/core/e2e/parallel-transactions.e2e-spec.ts](packages/core/e2e/parallel-transactions.e2e-spec.ts)
- [packages/core/e2e/plugin.e2e-spec.ts](packages/core/e2e/plugin.e2e-spec.ts)
- [packages/core/src/api/api-internal-modules.ts](packages/core/src/api/api-internal-modules.ts)
- [packages/core/src/api/api.module.ts](packages/core/src/api/api.module.ts)
- [packages/core/src/api/common/parse-context.ts](packages/core/src/api/common/parse-context.ts)
- [packages/core/src/api/config/configure-graphql-module.ts](packages/core/src/api/config/configure-graphql-module.ts)
- [packages/core/src/api/config/get-final-vendure-schema.ts](packages/core/src/api/config/get-final-vendure-schema.ts)
- [packages/core/src/api/config/graphql-custom-fields.ts](packages/core/src/api/config/graphql-custom-fields.ts)
- [packages/core/src/api/constants.ts](packages/core/src/api/constants.ts)
- [packages/core/src/api/index.ts](packages/core/src/api/index.ts)
- [packages/core/src/api/middleware/exception-logger.filter.ts](packages/core/src/api/middleware/exception-logger.filter.ts)
- [packages/core/src/common/error/error-result.ts](packages/core/src/common/error/error-result.ts)
- [packages/core/src/config/logger/default-logger.spec.ts](packages/core/src/config/logger/default-logger.spec.ts)
- [packages/core/src/config/logger/default-logger.ts](packages/core/src/config/logger/default-logger.ts)
- [packages/core/src/config/logger/vendure-logger.ts](packages/core/src/config/logger/vendure-logger.ts)
- [packages/core/src/data-import/data-import.module.ts](packages/core/src/data-import/data-import.module.ts)
- [packages/core/src/entity/fulfillment/fulfillment.entity.ts](packages/core/src/entity/fulfillment/fulfillment.entity.ts)
- [packages/core/src/i18n/i18n-error.ts](packages/core/src/i18n/i18n-error.ts)
- [packages/core/src/migrate.ts](packages/core/src/migrate.ts)
- [packages/core/src/plugin/dynamic-plugin-api.module.ts](packages/core/src/plugin/dynamic-plugin-api.module.ts)
- [packages/core/src/plugin/plugin-metadata.ts](packages/core/src/plugin/plugin-metadata.ts)
- [packages/core/src/plugin/plugin.module.ts](packages/core/src/plugin/plugin.module.ts)
- [packages/core/src/plugin/vendure-plugin.ts](packages/core/src/plugin/vendure-plugin.ts)
- [packages/core/src/service/index.ts](packages/core/src/service/index.ts)
- [packages/core/src/service/service.module.ts](packages/core/src/service/service.module.ts)
- [packages/dev-server/example-plugins/wishlist-plugin/service/wishlist.service.ts](packages/dev-server/example-plugins/wishlist-plugin/service/wishlist.service.ts)
- [packages/dev-server/test-plugins/dynamic-entities-plugin.ts](packages/dev-server/test-plugins/dynamic-entities-plugin.ts)

</details>



## Purpose and Scope

This document explains how to create Vendure plugins using the `@VendurePlugin` decorator and associated metadata. A plugin is the primary mechanism for extending Vendure's functionality. This page covers plugin structure, registration, and lifecycle. For detailed information about specific extension points (custom entities, API extensions, strategies, and custom fields), see [Plugin Extension Points](5.2).

---

## Plugin Architecture Overview

A Vendure plugin is fundamentally a [NestJS Module](https://docs.nestjs.com/modules) decorated with the `@VendurePlugin` decorator [packages/core/src/plugin/vendure-plugin.ts:164-164](). This decorator adds Vendure-specific metadata that enables the plugin to extend the GraphQL APIs, register custom database entities, modify configuration, and integrate with the Vendure application lifecycle [packages/core/src/plugin/vendure-plugin.ts:23-71]().

### Plugin Structure Diagram

```mermaid
graph TB
    Plugin["@VendurePlugin Decorator<br/>vendure-plugin.ts:164"]
    
    subgraph "Plugin Definition"
        Metadata["VendurePluginMetadata<br/>vendure-plugin.ts:23"]
        NestModule["NestJS ModuleMetadata<br/>imports, providers,<br/>controllers, exports"]
    end
    
    subgraph "Vendure-Specific Metadata"
        ConfigFn["configuration<br/>PluginConfigurationFn"]
        Entities["entities<br/>Array<Type<any>>"]
        ShopExt["shopApiExtensions<br/>APIExtensionDefinition"]
        AdminExt["adminApiExtensions<br/>APIExtensionDefinition"]
        Compat["compatibility<br/>semver string"]
    end
    
    subgraph "Application Integration"
        VendureConfig["VendureConfig.plugins[]"]
        Bootstrap["Bootstrap Process"]
        PreBootstrap["preBootstrapConfig()"]
        RunConfig["runPluginConfigurations()"]
    end
    
    Plugin --> Metadata
    Plugin --> NestModule
    Metadata --> ConfigFn
    Metadata --> Entities
    Metadata --> ShopExt
    Metadata --> AdminExt
    Metadata --> Compat
    
    VendureConfig --> Bootstrap
    Bootstrap --> PreBootstrap
    PreBootstrap --> RunConfig
    RunConfig --> ConfigFn
```

**Sources:** [packages/core/src/plugin/vendure-plugin.ts:23-71](), [docs/docs/guides/developer-guide/plugins/index.mdx:37-53]()

---

## The @VendurePlugin Decorator

The `@VendurePlugin` decorator is applied to a class to designate it as a Vendure plugin. It accepts a `VendurePluginMetadata` object that combines standard NestJS module properties with Vendure-specific extensions [packages/core/src/plugin/vendure-plugin.ts:164-192]().

### Basic Plugin Structure

```typescript
import { VendurePlugin, PluginCommonModule } from '@vendure/core';

@VendurePlugin({
    imports: [PluginCommonModule],
    providers: [],
    controllers: [],
    exports: [],
    configuration: async (config) => {
        // Modify and return config
        return config;
    },
    entities: [],
    shopApiExtensions: {},
    adminApiExtensions: {},
    compatibility: '^3.0.0'
})
export class MyPlugin {}
```

The decorator internally:
1. Stores Vendure-specific metadata using `Reflect.defineMetadata` [packages/core/src/plugin/vendure-plugin.ts:167-172]().
2. Extracts NestJS module metadata properties (imports, providers, etc.) using a `pick` utility [packages/core/src/plugin/vendure-plugin.ts:173-173]().
3. Automatically adds any of the Plugin's `providers` to the `exports` array to ensure they are available to dynamically created API modules [packages/core/src/plugin/vendure-plugin.ts:174-189]().

**Sources:** [packages/core/src/plugin/vendure-plugin.ts:164-192](), [docs/docs/guides/developer-guide/plugins/index.mdx:69-88]()

---

## Plugin Metadata Properties

The `VendurePluginMetadata` interface extends NestJS's `ModuleMetadata` with the following Vendure-specific properties [packages/core/src/plugin/vendure-plugin.ts:23-71]():

| Property | Type | Description |
|----------|------|-------------|
| `configuration` | `PluginConfigurationFn` | Function to modify `VendureConfig` before bootstrap [packages/core/src/plugin/vendure-plugin.ts:28-28]() |
| `shopApiExtensions` | `APIExtensionDefinition` | GraphQL schema extensions and resolvers for Shop API [packages/core/src/plugin/vendure-plugin.ts:34-34]() |
| `adminApiExtensions` | `APIExtensionDefinition` | GraphQL schema extensions and resolvers for Admin API [packages/core/src/plugin/vendure-plugin.ts:40-40]() |
| `entities` | `Array<Type<any>> \| (() => Array<Type<any>>)` | Custom TypeORM database entities [packages/core/src/plugin/vendure-plugin.ts:45-45]() |
| `compatibility` | `string` | Semver range for compatible Vendure core versions [packages/core/src/plugin/vendure-plugin.ts:70-70]() |

**Sources:** [packages/core/src/plugin/vendure-plugin.ts:23-71]()

---

## Plugin Registration and Configuration

### Registering Plugins

Plugins are registered in the `VendureConfig` object. The `plugins` array accepts plugin classes or `DynamicModule` objects [docs/docs/guides/developer-guide/plugins/index.mdx:59-67]().

### Plugin Initialization Pattern

A common pattern is to provide a static `init()` or `setup()` method that returns the plugin class or a `DynamicModule`, allowing for configuration options [packages/core/e2e/plugin.e2e-spec.ts:26-34]().

```typescript
// Example from test fixtures
@VendurePlugin({ /* ... */ })
export class TestPluginWithConfig {
    static setup() {
        return TestPluginWithConfig;
    }
}
```

**Sources:** [packages/core/e2e/plugin.e2e-spec.ts:22-35](), [docs/docs/guides/developer-guide/plugins/index.mdx:59-67]()

---

## Plugin Lifecycle and Bootstrap Process

### Bootstrap Sequence

The Vendure bootstrap process involves a pre-bootstrap phase where plugin configurations are executed before the NestJS application is initialized.

```mermaid
sequenceDiagram
    participant User
    participant bootstrap
    participant preBootstrap as preBootstrapConfig()
    participant runConfig as runPluginConfigurations()
    participant ConfigFn as Plugin configuration()
    participant NestFactory
    
    User->>bootstrap: bootstrap(userConfig)
    bootstrap->>preBootstrap: preBootstrapConfig(userConfig)
    
    preBootstrap->>runConfig: runPluginConfigurations(config)
    
    loop For each plugin
        runConfig->>ConfigFn: configuration(config)
        ConfigFn-->>runConfig: modified config
    end
    
    runConfig-->>preBootstrap: final config
    preBootstrap-->>bootstrap: config
    bootstrap->>NestFactory: NestFactory.create(AppModule)
```

**Sources:** [packages/core/src/migrate.ts:41-41](), [docs/docs/guides/developer-guide/plugins/index.mdx:94-109]()

### Lifecycle Hooks

Since a `VendurePlugin` is a NestJS module, it supports standard lifecycle hooks like `onModuleInit` and `onApplicationBootstrap` [docs/docs/guides/developer-guide/plugins/index.mdx:96-104]().

**Note:** Lifecycle hooks run in both server and worker contexts. Use `ProcessContext` to differentiate if necessary [docs/docs/guides/developer-guide/plugins/index.mdx:105-109]().

---

## Configuration Function

The `configuration` function allows plugins to modify the `VendureConfig` object before the server bootstraps [packages/core/src/plugin/vendure-plugin.ts:119-121]().

### Example: Adding Custom Fields

```typescript
@VendurePlugin({
    configuration: config => {
        config.customFields.Customer.push({
            type: 'string',
            name: 'avatarUrl',
            list: true,
        });
        return config;
    },
})
export class AvatarPlugin {}
```

Plugins can also return a completely new configuration object reference, which Vendure handles correctly [packages/core/e2e/plugin.e2e-spec.ts:57-65]().

**Sources:** [docs/docs/guides/developer-guide/plugins/index.mdx:40-51](), [packages/core/e2e/plugin.e2e-spec.ts:50-54]()

---

## API Extensions

Plugins extend the GraphQL APIs via `shopApiExtensions` and `adminApiExtensions`. Each definition includes a schema and optional resolvers/scalars [packages/core/src/plugin/vendure-plugin.ts:80-110]().

### API Extension Integration

The `configureGraphQLModule` function builds the final schema by combining the base schema with plugin extensions [packages/core/src/api/config/configure-graphql-module.ts:127-134]().

```mermaid
graph TB
    Config["ConfigService<br/>config.service.ts"]
    FinalSchema["getFinalVendureSchema()<br/>get-final-vendure-schema.ts"]
    PluginExt["Plugin API Extensions<br/>vendure-plugin.ts"]
    CustomFields["addGraphQLCustomFields()<br/>graphql-custom-fields.ts"]
    
    Config --> FinalSchema
    PluginExt --> FinalSchema
    CustomFields --> FinalSchema
    FinalSchema --> GraphQLModule["GraphQLModule<br/>configure-graphql-module.ts"]
```

**Sources:** [packages/core/src/api/config/configure-graphql-module.ts:127-134](), [packages/core/src/api/config/graphql-custom-fields.ts:28-32]()

---

## Summary of Extension Points

| Feature | Implementation | Source |
|---------|----------------|--------|
| **Database Entities** | `entities` property in metadata | [packages/core/src/plugin/vendure-plugin.ts:45]() |
| **GraphQL Schema** | `schema` in `APIExtensionDefinition` | [packages/core/src/plugin/vendure-plugin.ts:94]() |
| **Resolvers** | `resolvers` in `APIExtensionDefinition` | [packages/core/src/plugin/vendure-plugin.ts:100]() |
| **Custom Scalars** | `scalars` in `APIExtensionDefinition` | [packages/core/src/plugin/vendure-plugin.ts:109]() |
| **REST Endpoints** | NestJS `controllers` property | [packages/core/src/plugin/vendure-plugin.ts:157]() |
| **Middleware** | NestJS `configure` method | [docs/docs/guides/developer-guide/plugins/index.mdx:113-133]() |

**Sources:** [packages/core/src/plugin/vendure-plugin.ts:23-110](), [docs/docs/guides/developer-guide/plugins/index.mdx:72-88]()

---

# Page: Plugin Extension Points

# Plugin Extension Points

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/guides/core-concepts/images-assets/index.mdx](docs/docs/guides/core-concepts/images-assets/index.mdx)
- [docs/docs/guides/developer-guide/settings-store/index.mdx](docs/docs/guides/developer-guide/settings-store/index.mdx)
- [docs/docs/guides/developer-guide/strategies-configurable-operations/index.mdx](docs/docs/guides/developer-guide/strategies-configurable-operations/index.mdx)
- [docs/docs/guides/developer-guide/the-api-layer/index.mdx](docs/docs/guides/developer-guide/the-api-layer/index.mdx)
- [docs/docs/guides/developer-guide/the-service-layer/index.mdx](docs/docs/guides/developer-guide/the-service-layer/index.mdx)
- [docs/docs/guides/developer-guide/worker-job-queue/index.mdx](docs/docs/guides/developer-guide/worker-job-queue/index.mdx)
- [docs/docs/reference/typescript-api/services/asset-service.mdx](docs/docs/reference/typescript-api/services/asset-service.mdx)
- [packages/core/e2e/custom-field-permissions.e2e-spec.ts](packages/core/e2e/custom-field-permissions.e2e-spec.ts)
- [packages/core/e2e/custom-field-relations.e2e-spec.ts](packages/core/e2e/custom-field-relations.e2e-spec.ts)
- [packages/core/e2e/custom-fields.e2e-spec.ts](packages/core/e2e/custom-fields.e2e-spec.ts)
- [packages/core/e2e/database-transactions.e2e-spec.ts](packages/core/e2e/database-transactions.e2e-spec.ts)
- [packages/core/e2e/error-handler-strategy.e2e-spec.ts](packages/core/e2e/error-handler-strategy.e2e-spec.ts)
- [packages/core/e2e/fixtures/test-plugins/issue-1636-1664/issue-1636-1664-plugin.ts](packages/core/e2e/fixtures/test-plugins/issue-1636-1664/issue-1636-1664-plugin.ts)
- [packages/core/e2e/fixtures/test-plugins/issue-1636-1664/profile-asset.entity.ts](packages/core/e2e/fixtures/test-plugins/issue-1636-1664/profile-asset.entity.ts)
- [packages/core/e2e/fixtures/test-plugins/issue-1636-1664/profile.entity.ts](packages/core/e2e/fixtures/test-plugins/issue-1636-1664/profile.entity.ts)
- [packages/core/e2e/fixtures/test-plugins/settings-store-rw-permissions-plugin.ts](packages/core/e2e/fixtures/test-plugins/settings-store-rw-permissions-plugin.ts)
- [packages/core/e2e/fixtures/test-plugins/transaction-test-plugin.ts](packages/core/e2e/fixtures/test-plugins/transaction-test-plugin.ts)
- [packages/core/e2e/fixtures/test-plugins/with-custom-entity.ts](packages/core/e2e/fixtures/test-plugins/with-custom-entity.ts)
- [packages/core/e2e/settings-store-rw-permissions.e2e-spec.ts](packages/core/e2e/settings-store-rw-permissions.e2e-spec.ts)
- [packages/core/src/api/common/user-has-permissions-on-custom-field.ts](packages/core/src/api/common/user-has-permissions-on-custom-field.ts)
- [packages/core/src/api/common/validate-custom-field-value.spec.ts](packages/core/src/api/common/validate-custom-field-value.spec.ts)
- [packages/core/src/api/common/validate-custom-field-value.ts](packages/core/src/api/common/validate-custom-field-value.ts)
- [packages/core/src/api/config/generate-resolvers.ts](packages/core/src/api/config/generate-resolvers.ts)
- [packages/core/src/api/decorators/transaction.decorator.ts](packages/core/src/api/decorators/transaction.decorator.ts)
- [packages/core/src/api/middleware/auth-guard.ts](packages/core/src/api/middleware/auth-guard.ts)
- [packages/core/src/api/middleware/transaction-interceptor.ts](packages/core/src/api/middleware/transaction-interceptor.ts)
- [packages/core/src/api/resolvers/admin/global-settings.resolver.ts](packages/core/src/api/resolvers/admin/global-settings.resolver.ts)
- [packages/core/src/api/resolvers/admin/settings-store.resolver.ts](packages/core/src/api/resolvers/admin/settings-store.resolver.ts)
- [packages/core/src/api/schema/admin-api/settings-store.api.graphql](packages/core/src/api/schema/admin-api/settings-store.api.graphql)
- [packages/core/src/api/schema/common/custom-field-types.graphql](packages/core/src/api/schema/common/custom-field-types.graphql)
- [packages/core/src/common/permission-definition.ts](packages/core/src/common/permission-definition.ts)
- [packages/core/src/config/auth/default-verification-token-strategy.ts](packages/core/src/config/auth/default-verification-token-strategy.ts)
- [packages/core/src/config/custom-field/custom-field-types.ts](packages/core/src/config/custom-field/custom-field-types.ts)
- [packages/core/src/config/order/order-by-code-access-strategy.ts](packages/core/src/config/order/order-by-code-access-strategy.ts)
- [packages/core/src/config/settings-store/settings-store-types.ts](packages/core/src/config/settings-store/settings-store-types.ts)
- [packages/core/src/config/system/error-handler-strategy.ts](packages/core/src/config/system/error-handler-strategy.ts)
- [packages/core/src/connection/connection.module.ts](packages/core/src/connection/connection.module.ts)
- [packages/core/src/connection/custom-fields-validation-subscriber.ts](packages/core/src/connection/custom-fields-validation-subscriber.ts)
- [packages/core/src/connection/remove-custom-fields-with-eager-relations.ts](packages/core/src/connection/remove-custom-fields-with-eager-relations.ts)
- [packages/core/src/connection/transaction-subscriber.ts](packages/core/src/connection/transaction-subscriber.ts)
- [packages/core/src/connection/transaction-wrapper.ts](packages/core/src/connection/transaction-wrapper.ts)
- [packages/core/src/connection/transactional-connection.ts](packages/core/src/connection/transactional-connection.ts)
- [packages/core/src/entity/channel/channel.entity.ts](packages/core/src/entity/channel/channel.entity.ts)
- [packages/core/src/entity/facet-value/facet-value.entity.ts](packages/core/src/entity/facet-value/facet-value.entity.ts)
- [packages/core/src/entity/register-custom-entity-fields.ts](packages/core/src/entity/register-custom-entity-fields.ts)
- [packages/core/src/event-bus/event-bus.spec.ts](packages/core/src/event-bus/event-bus.spec.ts)
- [packages/core/src/event-bus/event-bus.ts](packages/core/src/event-bus/event-bus.ts)
- [packages/core/src/service/helpers/settings-store/settings-store.service.ts](packages/core/src/service/helpers/settings-store/settings-store.service.ts)
- [packages/core/src/service/services/global-settings.service.ts](packages/core/src/service/services/global-settings.service.ts)
- [packages/dev-server/test-plugins/issue-1664/issue-1664.ts](packages/dev-server/test-plugins/issue-1664/issue-1664.ts)
- [packages/dev-server/test-plugins/issue-1664/profile-asset.entity.ts](packages/dev-server/test-plugins/issue-1664/profile-asset.entity.ts)
- [packages/dev-server/test-plugins/issue-1664/profile.entity.ts](packages/dev-server/test-plugins/issue-1664/profile.entity.ts)

</details>



This page documents the extension points available when creating Vendure plugins. For information about creating plugins themselves, see [Creating Plugins](#5.1). For specific plugin implementations, see the plugin-specific pages such as [Elasticsearch Plugin](#5.3).

Plugin extension points are the mechanisms through which plugins can modify, extend, or enhance Vendure's core functionality. These extension points are defined in the `VendurePluginMetadata` interface and include configuration modification, custom entities, API extensions, strategy implementations, custom fields, and more.

---

## Extension Point Overview

The plugin system provides multiple extension points that allow plugins to integrate with different layers of the Vendure architecture:

Plugin Metadata to Code Entity Mapping
```mermaid
graph TB
    VendurePlugin["@VendurePlugin Decorator"]
    Metadata["VendurePluginMetadata"]
    
    subgraph "Extension Points"
        Config["configuration<br/>Modify VendureConfig"]
        Entities["entities<br/>TypeORM Entities"]
        ShopAPI["shopApiExtensions<br/>Shop GraphQL Extensions"]
        AdminAPI["adminApiExtensions<br/>Admin GraphQL Extensions"]
        Providers["providers<br/>NestJS Services"]
        Controllers["controllers<br/>NestJS Controllers"]
    end
    
    subgraph "Runtime Integration"
        ConfigService["ConfigService<br/>packages/core/src/config/config.service.ts"]
        TypeORM["TransactionalConnection<br/>packages/core/src/connection/transactional-connection.ts"]
        GraphQLSchema["GraphQL Schema<br/>packages/core/src/api/config/get-final-vendure-schema.ts"]
        DI["NestJS DI<br/>Dependency Injection"]
    end
    
    VendurePlugin --> Metadata
    Metadata --> Config
    Metadata --> Entities
    Metadata --> ShopAPI
    Metadata --> AdminAPI
    Metadata --> Providers
    Metadata --> Controllers
    
    Config --> ConfigService
    Entities --> TypeORM
    ShopAPI --> GraphQLSchema
    AdminAPI --> GraphQLSchema
    Providers --> DI
    Controllers --> DI
```

**Extension Point Types:**

| Extension Point | Purpose | Defined In |
|----------------|---------|------------|
| `configuration` | Modify `VendureConfig` at runtime | Function returning partial config |
| `entities` | Add custom TypeORM entities | Array of entity classes |
| `shopApiExtensions` | Extend Shop GraphQL API | Schema + resolvers |
| `adminApiExtensions` | Extend Admin GraphQL API | Schema + resolvers |
| `providers` | Add injectable services | NestJS providers |
| `controllers` | Add REST endpoints | NestJS controllers |

Sources: [packages/core/src/api/config/generate-resolvers.ts:21-21](), [packages/core/src/api/config/generate-resolvers.ts:35-40](), [packages/core/src/connection/transactional-connection.ts:74-79]()

---

## Configuration Function Extension Point

The `configuration` function allows plugins to modify the `VendureConfig` at runtime. This is executed during the bootstrap phase before the application fully initializes.

### Configuration Flow

```mermaid
graph LR
    UserConfig["User VendureConfig<br/>plugins: [MyPlugin]"]
    PluginConfig["Plugin configuration<br/>Functions"]
    MergedConfig["Merged RuntimeVendureConfig"]
    ConfigService["ConfigService<br/>packages/core/src/config/config.service.ts"]
    
    UserConfig --> PluginConfig
    PluginConfig --> MergedConfig
    MergedConfig --> ConfigService
```

**Common Use Cases:**

1. **Adding Strategies**: Inject custom strategy implementations like `AssetStorageStrategy`.
2. **Registering ConfigurableOperations**: Add `PromotionAction` or `CollectionFilter` definitions.
3. **Setting Custom Fields**: Define `CustomFieldConfig` for core entities.

Sources: [packages/core/src/api/resolvers/admin/global-settings.resolver.ts:28-34](), [packages/core/src/connection/transactional-connection.ts:78-78]()

---

## Custom Entities Extension Point

The `entities` array allows plugins to register TypeORM entity classes. Vendure automatically handles the registration of these entities with the database connection.

### Entity Registration and Data Access

Plugins should use `TransactionalConnection` to interact with both core and custom entities. This ensures that database operations are part of the current transaction if a `RequestContext` is provided.

| Method | Purpose | Source |
|--------|---------|--------|
| `getRepository(ctx, entity)` | Get a transaction-aware repository | [packages/core/src/connection/transactional-connection.ts:117-123]() |
| `rawConnection` | Access the raw TypeORM `DataSource` | [packages/core/src/connection/transactional-connection.ts:87-89]() |

Sources: [packages/core/src/connection/transactional-connection.ts:74-158](), [packages/core/e2e/fixtures/test-plugins/with-custom-entity.ts:1-10]()

---

## API Extensions (GraphQL)

Plugins can extend both the Shop and Admin GraphQL APIs. The `generateResolvers` function handles the creation of resolvers for complex types, including custom fields and unions.

### Resolver Generation Logic

```mermaid
graph TB
    subgraph "Resolver Factory"
        GenRes["generateResolvers()<br/>packages/core/src/api/config/generate-resolvers.ts"]
        CustomFieldRes["generateCustomFieldResolvers()"]
    end
    
    subgraph "Type Resolution"
        StockMove["StockMovementItem<br/>__resolveType"]
        ErrorRes["ErrorResult<br/>__resolveType"]
        CFConfig["CustomFieldConfig<br/>__resolveType"]
    end
    
    GenRes --> StockMove
    GenRes --> ErrorRes
    GenRes --> CFConfig
    GenRes --> CustomFieldRes
```

**Resolver Types:**

- **Common Resolvers**: Scalars like `JSON`, `DateTime`, and `Money` [packages/core/src/api/config/generate-resolvers.ts:131-152]().
- **Custom Field Resolvers**: Dynamically generated based on the `CustomFields` configuration [packages/core/src/api/config/generate-resolvers.ts:154-158]().
- **Error Resolvers**: Map internal error classes to GraphQL error types [packages/core/src/api/config/generate-resolvers.ts:146-150]().

Sources: [packages/core/src/api/config/generate-resolvers.ts:35-177](), [packages/core/src/api/schema/common/custom-field-types.graphql:1-285]()

---

## Custom Fields Extension Point

Custom fields allow adding new properties to core entities without modifying the core code. They are defined in the `VendureConfig.customFields` object.

### Custom Field Types and Validation

Vendure supports several custom field types, each with its own configuration interface:

| Type | Configuration Interface | GraphQL Type |
|------|-------------------------|--------------|
| `string` | `StringCustomFieldConfig` | `String` |
| `int` | `IntCustomFieldConfig` | `Int` |
| `relation` | `RelationCustomFieldConfig` | Entity Type |
| `struct` | `StructCustomFieldConfig` | Custom Object |

Sources: [packages/core/src/config/custom-field/custom-field-types.ts:132-154](), [packages/core/src/api/schema/common/custom-field-types.graphql:16-140]()

### Database Implementation

Custom fields are dynamically added to the database schema during startup via the `registerCustomFieldsForEntity` function.

```mermaid
graph LR
    Config["CustomFields Config"]
    Register["registerCustomFieldsForEntity()<br/>packages/core/src/entity/register-custom-entity-fields.ts"]
    TypeORM["TypeORM @Column()"]
    DB["Database Table"]

    Config --> Register
    Register --> TypeORM
    TypeORM --> DB
```

- **String Length**: Defaults to 255 but can be configured up to 65535 [packages/core/src/entity/register-custom-entity-fields.ts:26-26]().
- **Relations**: Can be `ManyToOne` (single) or `ManyToMany` (list) [packages/core/src/entity/register-custom-entity-fields.ts:45-56]().
- **Validation**: Performed at runtime via `validateCustomFieldValue` before saving [packages/core/src/api/common/validate-custom-field-value.ts:26-61]().

Sources: [packages/core/src/entity/register-custom-entity-fields.ts:31-106](), [packages/core/src/api/common/validate-custom-field-value.ts:26-126]()

---

## Event Bus Extension Point

The `EventBus` allows plugins to subscribe to and publish events within the system.

### Blocking vs. Non-Blocking Handlers

1. **Non-Blocking (Observable)**: Using `eventBus.ofType(MyEvent)`, subscribers receive events asynchronously after the database transaction has completed [packages/core/src/event-bus/event-bus.ts:130-137]().
2. **Blocking**: Registered via `registerBlockingEventHandler`. These execute in the *same* database transaction and block the completion of the triggering operation [packages/core/src/event-bus/event-bus.ts:188-200]().

```mermaid
graph TB
    Trigger["Service Method<br/>(e.g. OrderService.placeOrder)"]
    Bus["EventBus.publish()"]
    Blocking["Blocking Handlers<br/>(Same Transaction)"]
    Commit["DB Transaction Commit"]
    Observable["Observable Subscribers<br/>(Post-Commit)"]

    Trigger --> Bus
    Bus --> Blocking
    Blocking --> Commit
    Commit --> Observable
```

Sources: [packages/core/src/event-bus/event-bus.ts:98-155](), [packages/core/src/event-bus/event-bus.ts:188-200]()

---

## Strategy Extension Points

Strategies allow overriding core logic by implementing specific interfaces. These are typically registered in the `VendureConfig`.

### Authentication Strategies

Plugins can provide custom `AuthenticationStrategy` implementations to support third-party login providers or custom auth logic. The `AuthGuard` uses these strategies to validate sessions and permissions.

- **Permissions**: Checked via the `entityAccessControlStrategy` [packages/core/src/api/middleware/auth-guard.ts:83-89]().
- **Session Management**: Handled by the `SessionService` and `CachedSession` [packages/core/src/api/middleware/auth-guard.ts:12-18]().

Sources: [packages/core/src/api/middleware/auth-guard.ts:41-90](), [packages/core/src/connection/transactional-connection.ts:156-158]()

---

# Page: Elasticsearch Plugin

# Elasticsearch Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/e2e/default-search-plugin.e2e-spec.ts](packages/core/e2e/default-search-plugin.e2e-spec.ts)
- [packages/core/e2e/fixtures/e2e-products-default-search.csv](packages/core/e2e/fixtures/e2e-products-default-search.csv)
- [packages/core/e2e/fixtures/test-plugins/with-job-queue.ts](packages/core/e2e/fixtures/test-plugins/with-job-queue.ts)
- [packages/core/e2e/job-queue.e2e-spec.ts](packages/core/e2e/job-queue.e2e-spec.ts)
- [packages/core/src/job-queue/subscribable-job.ts](packages/core/src/job-queue/subscribable-job.ts)
- [packages/core/src/plugin/default-search-plugin/api/api-extensions.ts](packages/core/src/plugin/default-search-plugin/api/api-extensions.ts)
- [packages/core/src/plugin/default-search-plugin/constants.ts](packages/core/src/plugin/default-search-plugin/constants.ts)
- [packages/core/src/plugin/default-search-plugin/default-search-plugin.ts](packages/core/src/plugin/default-search-plugin/default-search-plugin.ts)
- [packages/core/src/plugin/default-search-plugin/entities/search-index-item.entity.ts](packages/core/src/plugin/default-search-plugin/entities/search-index-item.entity.ts)
- [packages/core/src/plugin/default-search-plugin/fulltext-search.service.ts](packages/core/src/plugin/default-search-plugin/fulltext-search.service.ts)
- [packages/core/src/plugin/default-search-plugin/index.ts](packages/core/src/plugin/default-search-plugin/index.ts)
- [packages/core/src/plugin/default-search-plugin/indexer/indexer.controller.ts](packages/core/src/plugin/default-search-plugin/indexer/indexer.controller.ts)
- [packages/core/src/plugin/default-search-plugin/indexer/search-index.service.ts](packages/core/src/plugin/default-search-plugin/indexer/search-index.service.ts)
- [packages/core/src/plugin/default-search-plugin/search-job-buffer/collection-job-buffer.ts](packages/core/src/plugin/default-search-plugin/search-job-buffer/collection-job-buffer.ts)
- [packages/core/src/plugin/default-search-plugin/search-job-buffer/search-index-job-buffer.ts](packages/core/src/plugin/default-search-plugin/search-job-buffer/search-index-job-buffer.ts)
- [packages/core/src/plugin/default-search-plugin/search-job-buffer/search-job-buffer.service.ts](packages/core/src/plugin/default-search-plugin/search-job-buffer/search-job-buffer.service.ts)
- [packages/core/src/plugin/default-search-plugin/search-strategy/mysql-search-strategy.ts](packages/core/src/plugin/default-search-plugin/search-strategy/mysql-search-strategy.ts)
- [packages/core/src/plugin/default-search-plugin/search-strategy/postgres-search-strategy.ts](packages/core/src/plugin/default-search-plugin/search-strategy/postgres-search-strategy.ts)
- [packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy-common.ts](packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy-common.ts)
- [packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy-utils.ts](packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy-utils.ts)
- [packages/core/src/plugin/default-search-plugin/search-strategy/sqlite-search-strategy.ts](packages/core/src/plugin/default-search-plugin/search-strategy/sqlite-search-strategy.ts)
- [packages/core/src/plugin/default-search-plugin/types.ts](packages/core/src/plugin/default-search-plugin/types.ts)
- [packages/core/src/service/services/search.service.ts](packages/core/src/service/services/search.service.ts)

</details>



The Elasticsearch Plugin provides full-text search capabilities for Vendure by integrating with Elasticsearch. It replaces the default database-based search implementation with a powerful, configurable search engine that supports custom product/variant mappings, script fields, price range filtering, and advanced query customization.

For information about the default search implementation, see the [Core Services](#4) section.

---

## Overview

The plugin implements the `SearchStrategy` interface and subscribes to domain events to maintain an Elasticsearch index synchronized with the product catalog. It exposes extended GraphQL APIs on both Admin and Shop endpoints with additional search capabilities like price range bucketing and custom field queries.

**Key Features:**
- **Custom Mappings:** Add custom product and variant data to the search index.
- **Script Fields:** Define computed fields calculated at search time via Elasticsearch scripts.
- **Price Aggregations:** Automatic price range filtering and distribution bucketing.
- **Grouping:** Support for grouping results by Product or SKU.
- **Buffered Updates:** Option to buffer index updates for manual execution to improve performance during bulk operations.

Sources: [packages/core/src/plugin/default-search-plugin/default-search-plugin.ts:40-67](), [packages/core/src/plugin/default-search-plugin/types.ts:15-49]()

---

## Plugin Architecture

The Elasticsearch plugin follows the standard Vendure plugin architecture, utilizing providers for search logic and index management, and resolvers for API extensions.

### Component Relationship

The following diagram illustrates how the plugin components interact with the Vendure core and the external Elasticsearch engine.

**System Component Mapping**
```mermaid
graph TB
    subgraph "Vendure Core Space"
        EventBus["EventBus"]
        JobQueue["JobQueue<br/>'update-search-index'"]
        SearchService["SearchService<br/>(Core)"]
    end

    subgraph "Elasticsearch Plugin Space"
        Plugin["ElasticsearchPlugin"]
        ESService["ElasticsearchService<br/>(Search Logic)"]
        IndexService["ElasticsearchIndexService<br/>(Index Management)"]
        Strategy["ElasticsearchSearchStrategy"]
    end

    subgraph "External Space"
        ESEngine["Elasticsearch Engine"]
    end

    EventBus -- "Domain Events" --> IndexService
    IndexService -- "Add Jobs" --> JobQueue
    JobQueue -- "Process" --> IndexService
    IndexService -- "Bulk API" --> ESEngine
    
    SearchService -- "Delegate" --> ESService
    ESService -- "Build Query" --> Strategy
    Strategy -- "DSL Query" --> ESEngine
```

Sources: [packages/core/src/plugin/default-search-plugin/default-search-plugin.ts:70-95](), [packages/core/src/plugin/default-search-plugin/fulltext-search.service.ts:30-46](), [packages/core/src/plugin/default-search-plugin/indexer/search-index.service.ts:21-67]()

---

## Configuration and Options

The plugin is configured via the `ElasticsearchOptions` object passed to the `init()` method. This configuration defines connection details, index settings, and custom field mappings.

| Option | Description |
|--------|-------------|
| `host` | The URL of the Elasticsearch server. |
| `port` | The port of the Elasticsearch server. |
| `indexPrefix` | Prefix for the indices created by the plugin. |
| `customProductMappings` | Configuration for adding custom fields to the Product index. |
| `customProductVariantMappings` | Configuration for adding custom fields to the ProductVariant index. |
| `searchConfig` | Advanced settings for query boosting and script fields. |

For details, see [Elasticsearch Configuration](#5.3.1).

Sources: [packages/core/src/plugin/default-search-plugin/types.ts:15-134]()

---

## Indexing and Synchronization

The plugin maintains synchronization between the Vendure database and Elasticsearch by subscribing to various events in the `EventBus`.

### Event Synchronization Flow

```mermaid
sequenceDiagram
    participant EB as EventBus
    participant IS as ElasticsearchIndexService
    participant JQ as JobQueue
    participant IC as IndexerController
    participant ES as Elasticsearch

    EB->>IS: ProductEvent / VariantEvent
    IS->>JQ: Add 'update-product' job
    JQ->>IC: Process Job
    IC->>IC: Hydrate Entity Data
    IC->>ES: Index Document (Bulk API)
```

**Synchronization Events:**
- `ProductEvent` & `ProductVariantEvent`: Triggered on creation, update, or deletion.
- `AssetEvent`: Triggered when assets associated with products are modified.
- `ProductChannelEvent`: Triggered when products are assigned to or removed from channels.
- `CollectionModificationEvent`: Triggered when collection contents change.

Sources: [packages/core/src/plugin/default-search-plugin/default-search-plugin.ts:119-195](), [packages/core/src/plugin/default-search-plugin/indexer/search-index.service.ts:73-151]()

---

## Search Capabilities

The plugin extends the standard `search` query with advanced filtering and aggregation capabilities.

### Search Query Logic
When a search is performed, the `ElasticsearchService` builds a complex Elasticsearch Query DSL body. This includes:
- **Multi-match Queries:** Searching across name, description, and SKU with configurable boosting.
- **Filters:** Applying FacetValue filters, Collection filters, and Price Range filters.
- **Aggregations:** Calculating FacetValue counts and price distribution buckets.

For details on how queries are constructed, see [Search Query Building](#5.3.3).

Sources: [packages/core/src/plugin/default-search-plugin/fulltext-search.service.ts:51-64](), [packages/core/src/plugin/default-search-plugin/search-strategy/postgres-search-strategy.ts:82-134]()

---

## Customization and Extension

The plugin provides several entry points for deep customization of the search behavior.

- **Custom Mappings:** Define how Vendure entity data is transformed into Elasticsearch document fields.
- **Script Fields:** Use painless scripts for dynamic calculations (e.g., distance-based sorting).
- **Query Mapping:** Intercept and modify the generated Elasticsearch Query DSL before it is sent to the engine.

For details, see [Custom Mappings and Script Fields](#5.3.2).

Sources: [packages/core/src/plugin/default-search-plugin/types.ts:51-133]()

---

# Page: Elasticsearch Configuration

# Elasticsearch Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/e2e/default-search-plugin.e2e-spec.ts](packages/core/e2e/default-search-plugin.e2e-spec.ts)
- [packages/core/e2e/fixtures/e2e-products-default-search.csv](packages/core/e2e/fixtures/e2e-products-default-search.csv)
- [packages/core/src/plugin/default-search-plugin/api/api-extensions.ts](packages/core/src/plugin/default-search-plugin/api/api-extensions.ts)
- [packages/core/src/plugin/default-search-plugin/default-search-plugin.ts](packages/core/src/plugin/default-search-plugin/default-search-plugin.ts)
- [packages/core/src/plugin/default-search-plugin/entities/search-index-item.entity.ts](packages/core/src/plugin/default-search-plugin/entities/search-index-item.entity.ts)
- [packages/core/src/plugin/default-search-plugin/fulltext-search.service.ts](packages/core/src/plugin/default-search-plugin/fulltext-search.service.ts)
- [packages/core/src/plugin/default-search-plugin/indexer/indexer.controller.ts](packages/core/src/plugin/default-search-plugin/indexer/indexer.controller.ts)
- [packages/core/src/plugin/default-search-plugin/indexer/search-index.service.ts](packages/core/src/plugin/default-search-plugin/indexer/search-index.service.ts)
- [packages/core/src/plugin/default-search-plugin/search-strategy/mysql-search-strategy.ts](packages/core/src/plugin/default-search-plugin/search-strategy/mysql-search-strategy.ts)
- [packages/core/src/plugin/default-search-plugin/search-strategy/postgres-search-strategy.ts](packages/core/src/plugin/default-search-plugin/search-strategy/postgres-search-strategy.ts)
- [packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy-common.ts](packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy-common.ts)
- [packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy-utils.ts](packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy-utils.ts)
- [packages/core/src/plugin/default-search-plugin/search-strategy/sqlite-search-strategy.ts](packages/core/src/plugin/default-search-plugin/search-strategy/sqlite-search-strategy.ts)
- [packages/core/src/plugin/default-search-plugin/types.ts](packages/core/src/plugin/default-search-plugin/types.ts)
- [packages/core/src/service/services/search.service.ts](packages/core/src/service/services/search.service.ts)

</details>



## Purpose and Scope

The `DefaultSearchPlugin` provides full-text product search capabilities by leveraging the native full-text search features of the underlying database (MySQL, PostgreSQL, or SQLite). This document explains the configuration options, index management, and search strategies used by the plugin.

For information on the Elasticsearch-specific plugin (which is a separate package from the core `DefaultSearchPlugin` discussed here), refer to the `@vendure/elasticsearch-plugin` documentation.

---

## Configuration Object Structure

The `DefaultSearchPlugin` is initialized via the `init()` static method, which accepts a `DefaultSearchPluginInitOptions` object. These options control indexing behavior, database schema extensions, and search strategies.

```mermaid
graph TB
    subgraph "Initialization Flow"
        UserOptions["DefaultSearchPluginInitOptions"]
        InitMethod["DefaultSearchPlugin.init(options)<br/>[default-search-plugin.ts:107-116]"]
        PluginDecorator["@VendurePlugin Decorator<br/>[default-search-plugin.ts:70-95]"]
    end

    subgraph "State Management"
        StaticOptions["DefaultSearchPlugin.options<br/>[default-search-plugin.ts:97]"]
        PluginInitOptions["PLUGIN_INIT_OPTIONS Provider<br/>[default-search-plugin.ts:77]"]
    end

    UserOptions --> InitMethod
    InitMethod --> StaticOptions
    StaticOptions --> PluginInitOptions
    PluginInitOptions --> PluginDecorator
```

**Sources:** [packages/core/src/plugin/default-search-plugin/default-search-plugin.ts:70-116](), [packages/core/src/plugin/default-search-plugin/types.ts:15-134]()

---

## Configuration Options

The `DefaultSearchPluginInitOptions` interface defines the behavior of the search index and the query execution.

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `indexStockStatus` | `boolean` | `false` | If true, adds an `inStock` column to the index and allows filtering by stock status [types.ts:24](). |
| `indexCurrencyCode` | `boolean` | `false` | If true, adds a `currencyCode` column to the index [types.ts:34](). |
| `bufferUpdates` | `boolean` | `false` | If true, index updates are buffered and must be run manually via the Admin API [types.ts:49](). |
| `searchStrategy` | `SearchStrategy` | `undefined` | Allows providing a custom implementation for query building and execution [types.ts:133](). |

### Index Stock Status
When `indexStockStatus` is enabled, the plugin dynamically adds `inStock` columns to the `SearchIndexItem` entity and extends the GraphQL schema to include an `inStock` filter in the `SearchInput` [default-search-plugin.ts:109-111]().

**Sources:** [packages/core/src/plugin/default-search-plugin/types.ts:15-134](), [packages/core/src/plugin/default-search-plugin/default-search-plugin.ts:107-116]()

---

## Indexing and Data Flow

The search index is maintained in a dedicated database table represented by the `SearchIndexItem` entity. This table acts as a flattened, denormalized view of products and variants optimized for search.

### Index Entity Structure
The `SearchIndexItem` contains fields such as `productName`, `sku`, `price`, `facetValueIds`, and `collectionIds` [search-index-item.entity.ts:1-100]().

### Search Index Lifecycle
The index is updated reactively based on events published to the `EventBus`.

```mermaid
sequenceDiagram
    participant EB as EventBus
    participant SP as DefaultSearchPlugin
    participant SIS as SearchIndexService
    participant JQ as JobQueue
    participant IC as IndexerController

    EB->>SP: ProductEvent / AssetEvent / etc.
    SP->>SIS: updateProduct(ctx, product) [default-search-plugin.ts:124]
    SIS->>JQ: add('update-product', data) [search-index.service.ts:74]
    Note over JQ: Job processed by worker
    JQ->>IC: updateProduct(data) [search-index.service.ts:37]
    IC->>IC: saveVariants(ctx, variants) [indexer.controller.ts:163]
```

**Sources:** [packages/core/src/plugin/default-search-plugin/default-search-plugin.ts:119-180](), [packages/core/src/plugin/default-search-plugin/indexer/search-index.service.ts:22-67](), [packages/core/src/plugin/default-search-plugin/indexer/indexer.controller.ts:70-121]()

---

## Search Strategies

The plugin abstracts database-specific full-text search logic into `SearchStrategy` implementations. At runtime, the `FulltextSearchService` selects the appropriate strategy based on the configured database driver [fulltext-search.service.ts:113-137]().

### Strategy Selection

| Database Type | Strategy Class | Implementation Details |
|---------------|----------------|------------------------|
| PostgreSQL | `PostgresSearchStrategy` | Uses `tsvector` and `ts_rank_cd` for weighted full-text search [postgres-search-strategy.ts:28](). |
| MySQL / MariaDB | `MysqlSearchStrategy` | Uses `MATCH...AGAINST` in boolean mode with weighted scoring [mysql-search-strategy.ts:28](). |
| SQLite / SQL.js | `SqliteSearchStrategy` | Uses weighted `LIKE` operators as a fallback for missing native FTS [sqlite-search-strategy.ts:30](). |

### Custom Strategy Implementation
Developers can provide a custom strategy by implementing the `SearchStrategy` interface. This requires defining methods for retrieving results, counts, and facet/collection distributions.

```typescript
export interface SearchStrategy {
    init(injector: Injector): void | Promise<void>;
    getSearchResults(ctx: RequestContext, input: SearchInput, enabledOnly: boolean): Promise<SearchResult[]>;
    getTotalCount(ctx: RequestContext, input: SearchInput, enabledOnly: boolean): Promise<number>;
    getFacetValueIds(ctx: RequestContext, input: SearchInput, enabledOnly: boolean): Promise<Map<ID, number>>;
    getCollectionIds(ctx: RequestContext, input: SearchInput, enabledOnly: boolean): Promise<Map<ID, number>>;
}
```

**Sources:** [packages/core/src/plugin/default-search-plugin/fulltext-search.service.ts:113-142](), [packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy.ts:1-20]()

---

## Search Query Construction

When a search is performed via the `search` GraphQL query, the `FulltextSearchService` delegates the execution to the active `SearchStrategy`.

### Code Entity Mapping
The following diagram bridges the high-level search request to the specific code entities involved in building the SQL query.

```mermaid
graph TD
    subgraph "GraphQL API Space"
        Query["Query.search(input)"]
        Resolver["ShopFulltextSearchResolver<br/>[fulltext-search.resolver.ts]"]
    end

    subgraph "Service Space"
        SearchSvc["SearchService.reindex()<br/>[search.service.ts:28]"]
        FTSvc["FulltextSearchService.search()<br/>[fulltext-search.service.ts:51]"]
    end

    subgraph "Strategy Space (Postgres Example)"
        Strategy["PostgresSearchStrategy<br/>[postgres-search-strategy.ts:28]"]
        ApplyFilters["applyTermAndFilters()<br/>[postgres-search-strategy.ts:156]"]
        MapResult["mapToSearchResult()<br/>[search-strategy-utils.ts:19]"]
    end

    Query --> Resolver
    Resolver --> FTSvc
    FTSvc --> Strategy
    Strategy --> ApplyFilters
    ApplyFilters --> MapResult
```

### Term Weighting
Strategies typically apply different weights to matches depending on the field. For example, in the `SqliteSearchStrategy`:
- **SKU match**: Weight 10 [sqlite-search-strategy.ts:170]()
- **Product Name match**: Weight 3 [sqlite-search-strategy.ts:171]()
- **Description match**: Weight 1 [sqlite-search-strategy.ts:173]()

**Sources:** [packages/core/src/plugin/default-search-plugin/fulltext-search.service.ts:51-64](), [packages/core/src/plugin/default-search-plugin/search-strategy/sqlite-search-strategy.ts:165-185](), [packages/core/src/plugin/default-search-plugin/search-strategy/postgres-search-strategy.ts:182-200]()

---

## Index Maintenance

### Reindexing
A full reindex can be triggered via the `reindex` mutation. This process:
1. Deletes all existing `SearchIndexItem` entries for the current channel [indexer.controller.ts:93]().
2. Iterates through all `ProductVariants` in batches (default `BATCH_SIZE = 1000`) [indexer.controller.ts:41, 96]().
3. Hydrates necessary relations (translations, prices, channels, facets) [indexer.controller.ts:50-66]().
4. Saves the new index items to the database [indexer.controller.ts:106]().

### Job Progress Tracking
Reindexing jobs report progress to the `JobQueue`. The `jobWithProgress` helper maps the `Observable` stream from the `IndexerController` to the `Job.setProgress()` method [search-index.service.ts:153-170]().

**Sources:** [packages/core/src/plugin/default-search-plugin/indexer/indexer.controller.ts:83-121](), [packages/core/src/plugin/default-search-plugin/indexer/search-index.service.ts:153-170]()

---

# Page: Custom Mappings and Script Fields

# Custom Mappings and Script Fields

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/e2e/default-search-plugin.e2e-spec.ts](packages/core/e2e/default-search-plugin.e2e-spec.ts)
- [packages/core/e2e/fixtures/e2e-products-default-search.csv](packages/core/e2e/fixtures/e2e-products-default-search.csv)
- [packages/core/src/plugin/default-search-plugin/api/api-extensions.ts](packages/core/src/plugin/default-search-plugin/api/api-extensions.ts)
- [packages/core/src/plugin/default-search-plugin/default-search-plugin.ts](packages/core/src/plugin/default-search-plugin/default-search-plugin.ts)
- [packages/core/src/plugin/default-search-plugin/entities/search-index-item.entity.ts](packages/core/src/plugin/default-search-plugin/entities/search-index-item.entity.ts)
- [packages/core/src/plugin/default-search-plugin/fulltext-search.service.ts](packages/core/src/plugin/default-search-plugin/fulltext-search.service.ts)
- [packages/core/src/plugin/default-search-plugin/indexer/indexer.controller.ts](packages/core/src/plugin/default-search-plugin/indexer/indexer.controller.ts)
- [packages/core/src/plugin/default-search-plugin/indexer/search-index.service.ts](packages/core/src/plugin/default-search-plugin/indexer/search-index.service.ts)
- [packages/core/src/plugin/default-search-plugin/search-strategy/mysql-search-strategy.ts](packages/core/src/plugin/default-search-plugin/search-strategy/mysql-search-strategy.ts)
- [packages/core/src/plugin/default-search-plugin/search-strategy/postgres-search-strategy.ts](packages/core/src/plugin/default-search-plugin/search-strategy/postgres-search-strategy.ts)
- [packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy-common.ts](packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy-common.ts)
- [packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy-utils.ts](packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy-utils.ts)
- [packages/core/src/plugin/default-search-plugin/search-strategy/sqlite-search-strategy.ts](packages/core/src/plugin/default-search-plugin/search-strategy/sqlite-search-strategy.ts)
- [packages/core/src/plugin/default-search-plugin/types.ts](packages/core/src/plugin/default-search-plugin/types.ts)
- [packages/core/src/service/services/search.service.ts](packages/core/src/service/services/search.service.ts)

</details>



The `DefaultSearchPlugin` provides a full-text search implementation based on the underlying database (SQL). While it does not use the same architecture as the Elasticsearch plugin, it supports extending the search index through its own mechanisms, including custom database columns and search strategies.

## Overview

The `DefaultSearchPlugin` uses a dedicated database entity, `SearchIndexItem`, to store searchable product data. Customization involves:
1.  **Enabling optional core fields** (e.g., stock status, currency codes) via plugin initialization options.
2.  **Implementing custom Search Strategies** to modify how data is retrieved, filtered, or ranked.
3.  **Extending the GraphQL schema** to expose additional search filters and results.

Sources: [packages/core/src/plugin/default-search-plugin/default-search-plugin.ts:38-69](), [packages/core/src/plugin/default-search-plugin/entities/search-index-item.entity.ts:1-20]()

## Search Index Architecture

The search index is maintained by the `SearchIndexService`, which coordinates updates via a job queue. The `IndexerController` performs the actual database operations, transforming `Product` and `ProductVariant` entities into `SearchIndexItem` rows.

### Data Flow Diagram

```mermaid
graph TD
    subgraph "Event System"
        PE["ProductEvent"]
        PVE["ProductVariantEvent"]
    end

    subgraph "Indexing Layer"
        SIS["SearchIndexService"]
        JQ["JobQueue: update-search-index"]
        IC["IndexerController"]
    end

    subgraph "Storage"
        SII["SearchIndexItem Entity"]
        DB[("Database Table: search_index_item")]
    end

    PE --> SIS
    PVE --> SIS
    SIS -- "add job" --> JQ
    JQ -- "process" --> IC
    IC -- "save/delete" --> SII
    SII --> DB
```

Sources: [packages/core/src/plugin/default-search-plugin/default-search-plugin.ts:119-133](), [packages/core/src/plugin/default-search-plugin/indexer/search-index.service.ts:27-66](), [packages/core/src/plugin/default-search-plugin/indexer/indexer.controller.ts:83-121]()

## Customizing the Search Index

### Optional Core Mappings
The `DefaultSearchPlugin` allows enabling specific fields that are not indexed by default to save space and improve performance. These are configured via `DefaultSearchPluginInitOptions`.

| Option | Effect | Code Reference |
| :--- | :--- | :--- |
| `indexStockStatus` | Adds `inStock` column to `SearchIndexItem` and `inStock` filter to GraphQL. | [packages/core/src/plugin/default-search-plugin/types.ts:15-24]() |
| `indexCurrencyCode` | Adds `currencyCode` column to `SearchIndexItem` for multi-currency search support. | [packages/core/src/plugin/default-search-plugin/types.ts:25-34]() |

When enabled, the plugin dynamically adds these columns to the `SearchIndexItem` entity using TypeORM metadata modification during the `init` phase.

Sources: [packages/core/src/plugin/default-search-plugin/default-search-plugin.ts:107-116](), [packages/core/src/plugin/default-search-plugin/api/api-extensions.ts:1-15]()

### Custom Search Strategies

To implement advanced logic (similar to "Script Fields" in Elasticsearch), you can provide a custom `SearchStrategy`. This strategy defines how `SearchInput` is converted into SQL queries.

```mermaid
graph LR
    subgraph "GraphQL Input"
        SI["SearchInput"]
    end

    subgraph "Strategy Logic"
        PSS["PostgresSearchStrategy"]
        MSS["MysqlSearchStrategy"]
        SSS["SqliteSearchStrategy"]
        CSS["CustomSearchStrategy"]
    end

    subgraph "Execution"
        QB["TypeORM QueryBuilder"]
        RES["SearchResult[]"]
    end

    SI --> CSS
    CSS -- "applyTermAndFilters()" --> QB
    QB --> RES
```

Sources: [packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy.ts:1-25](), [packages/core/src/plugin/default-search-plugin/types.ts:51-133]()

#### Implementing a Strategy
A custom strategy must implement the `SearchStrategy` interface. This allows you to override:
*   `getSearchResults`: The core logic for fetching items.
*   `getTotalCount`: Logic for pagination.
*   `getFacetValueIds` / `getCollectionIds`: Logic for aggregating facet/collection counts.

**Example: Custom Ranking Logic**
In the `PostgresSearchStrategy`, ranking is computed using `ts_rank_cd`. A custom strategy could modify this to include custom field weighting.

Sources: [packages/core/src/plugin/default-search-plugin/search-strategy/postgres-search-strategy.ts:182-195](), [packages/core/src/plugin/default-search-plugin/search-strategy/mysql-search-strategy.ts:180-195]()

## Data Flow: Entity to Index

The `IndexerController` is responsible for fetching the necessary relations and mapping them to the search index.

### Relation Hydration
When indexing, the following relations are loaded to ensure all searchable data is available:
*   **Product Relations:** `translations`, `featuredAsset`, `facetValues`, `channels`.
*   **Variant Relations:** `taxCategory`, `productVariantPrices`, `collections`, and `product` (including its own translations and facets).

Sources: [packages/core/src/plugin/default-search-plugin/indexer/indexer.controller.ts:42-66]()

### Mapping Logic
The `saveVariants` method in `IndexerController` (called during reindexing) iterates through variants and populates the `SearchIndexItem`. It handles:
1.  **Price Application:** Uses `ProductPriceApplicator` to calculate prices for the specific channel.
2.  **Asset Preview:** Extracts focal points and preview URLs.
3.  **Translation Management:** Selects the correct translation based on the `RequestContext`.

Sources: [packages/core/src/plugin/default-search-plugin/indexer/indexer.controller.ts:106-112](), [packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy-utils.ts:19-68]()

## GraphQL Extensions

The `DefaultSearchPlugin` extends the core GraphQL schema based on its configuration.

### Stock Status Extension
If `indexStockStatus` is true, the `stockStatusExtension` is applied. This adds the `inStock` field to the `SearchInput` and `SearchResult` types.

```graphql
extend input SearchInput {
    inStock: Boolean
}

extend type SearchResult {
    inStock: Boolean
}
```

Sources: [packages/core/src/plugin/default-search-plugin/api/api-extensions.ts:1-15](), [packages/core/src/plugin/default-search-plugin/default-search-plugin.ts:83-92]()

## Reindexing Process

Reindexing is an asynchronous operation handled by the `JobQueue`. It involves:
1.  **Deletion:** Removing all existing `SearchIndexItem` entries for the current channel.
2.  **Batching:** Fetching variants in batches (default `BATCH_SIZE = 1000`) to prevent memory exhaustion.
3.  **Progress Tracking:** Updating the job progress as each batch is processed.

Sources: [packages/core/src/plugin/default-search-plugin/indexer/indexer.controller.ts:41-41](), [packages/core/src/plugin/default-search-plugin/indexer/indexer.controller.ts:83-121]()

## Comparison with Elasticsearch

| Feature | Default Search Plugin | Elasticsearch Plugin |
| :--- | :--- | :--- |
| **Storage** | SQL Table (`search_index_item`) | Elasticsearch Index |
| **Custom Fields** | Requires DB migration & custom strategy | `customProductMappings` in config |
| **Computed Fields** | Custom SQL in Search Strategy | `scriptFields` (Painless scripts) |
| **Performance** | Good for small/medium catalogs | Optimized for massive catalogs |

Sources: [packages/core/src/plugin/default-search-plugin/default-search-plugin.ts:38-50](), [packages/core/src/plugin/default-search-plugin/fulltext-search.service.ts:113-137]()

---

# Page: Search Query Building

# Search Query Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/e2e/default-search-plugin.e2e-spec.ts](packages/core/e2e/default-search-plugin.e2e-spec.ts)
- [packages/core/e2e/fixtures/e2e-products-default-search.csv](packages/core/e2e/fixtures/e2e-products-default-search.csv)
- [packages/core/src/plugin/default-search-plugin/api/api-extensions.ts](packages/core/src/plugin/default-search-plugin/api/api-extensions.ts)
- [packages/core/src/plugin/default-search-plugin/default-search-plugin.ts](packages/core/src/plugin/default-search-plugin/default-search-plugin.ts)
- [packages/core/src/plugin/default-search-plugin/entities/search-index-item.entity.ts](packages/core/src/plugin/default-search-plugin/entities/search-index-item.entity.ts)
- [packages/core/src/plugin/default-search-plugin/fulltext-search.service.ts](packages/core/src/plugin/default-search-plugin/fulltext-search.service.ts)
- [packages/core/src/plugin/default-search-plugin/indexer/indexer.controller.ts](packages/core/src/plugin/default-search-plugin/indexer/indexer.controller.ts)
- [packages/core/src/plugin/default-search-plugin/indexer/search-index.service.ts](packages/core/src/plugin/default-search-plugin/indexer/search-index.service.ts)
- [packages/core/src/plugin/default-search-plugin/search-strategy/mysql-search-strategy.ts](packages/core/src/plugin/default-search-plugin/search-strategy/mysql-search-strategy.ts)
- [packages/core/src/plugin/default-search-plugin/search-strategy/postgres-search-strategy.ts](packages/core/src/plugin/default-search-plugin/search-strategy/postgres-search-strategy.ts)
- [packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy-common.ts](packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy-common.ts)
- [packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy-utils.ts](packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy-utils.ts)
- [packages/core/src/plugin/default-search-plugin/search-strategy/sqlite-search-strategy.ts](packages/core/src/plugin/default-search-plugin/search-strategy/sqlite-search-strategy.ts)
- [packages/core/src/plugin/default-search-plugin/types.ts](packages/core/src/plugin/default-search-plugin/types.ts)
- [packages/core/src/service/services/search.service.ts](packages/core/src/service/services/search.service.ts)

</details>



## Purpose and Scope

This document explains the search query building process in the `DefaultSearchPlugin`. Unlike the Elasticsearch plugin, which builds complex JSON query bodies, the `DefaultSearchPlugin` leverages the full-text search capabilities of the underlying database (MySQL, PostgreSQL, or SQLite) by constructing TypeORM `SelectQueryBuilder` instances.

The core logic resides in the `FulltextSearchService` and its database-specific `SearchStrategy` implementations. These strategies transform a GraphQL `SearchInput` into SQL queries that filter, sort, and aggregate product data stored in the `SearchIndexItem` entity.

## Overview

When a search request is received, the `FulltextSearchService` delegates the execution to a `SearchStrategy`. This strategy is responsible for:

- Building the base SQL query against the `SearchIndexItem` table. [packages/core/src/plugin/default-search-plugin/search-strategy/postgres-search-strategy.ts:90-93]()
- Applying full-text search terms using database-specific syntax (e.g., `MATCH...AGAINST` for MySQL or `tsvector` for Postgres). [packages/core/src/plugin/default-search-plugin/search-strategy/mysql-search-strategy.ts:180-188]()
- Filtering by FacetValue IDs, Collection IDs, and Stock Status. [packages/core/src/plugin/default-search-plugin/search-strategy/sqlite-search-strategy.ts:148-185]()
- Handling product grouping (`groupByProduct`). [packages/core/src/plugin/default-search-plugin/search-strategy/postgres-search-strategy.ts:94-99]()
- Mapping raw database rows back to GraphQL `SearchResult` types. [packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy-utils.ts:19-68]()

**Sources:** [packages/core/src/plugin/default-search-plugin/fulltext-search.service.ts:30-46](), [packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy.ts:1-20]()

## Architecture and Data Flow

The following diagram illustrates how a GraphQL search request flows through the system to produce a database query.

### Search Execution Flow

```mermaid
graph TB
    subgraph "GraphQL API"
        ShopQuery["Shop API search"]
        AdminQuery["Admin API search"]
    end
    
    subgraph "FulltextSearchService"
        FSS_Search["search()"]
        FSS_Facets["facetValues()"]
        FSS_Collections["collections()"]
    end
    
    subgraph "Search Strategies"
        StrategyInterface["SearchStrategy Interface"]
        MySQL["MysqlSearchStrategy"]
        Postgres["PostgresSearchStrategy"]
        SQLite["SqliteSearchStrategy"]
    end
    
    subgraph "Database Layer"
        Table["SearchIndexItem Entity"]
        TypeORM["TypeORM SelectQueryBuilder"]
    end
    
    ShopQuery --> FSS_Search
    AdminQuery --> FSS_Search
    
    FSS_Search --> StrategyInterface
    FSS_Facets --> StrategyInterface
    FSS_Collections --> StrategyInterface
    
    StrategyInterface -.-> MySQL
    StrategyInterface -.-> Postgres
    StrategyInterface -.-> SQLite
    
    MySQL --> TypeORM
    Postgres --> TypeORM
    SQLite --> TypeORM
    
    TypeORM --> Table
```

**Sources:** [packages/core/src/plugin/default-search-plugin/fulltext-search.service.ts:51-101](), [packages/core/src/plugin/default-search-plugin/fulltext-search.service.ts:113-137]()

## The SearchStrategy Interface

Every database-specific strategy must implement the `SearchStrategy` interface. This ensures a consistent internal API for the `FulltextSearchService`.

| Method | Purpose |
|--------|---------|
| `getSearchResults` | Returns an array of `SearchResult` items based on filters and terms. |
| `getTotalCount` | Returns the total number of matching items (ignoring pagination). |
| `getFacetValueIds` | Returns a Map of FacetValue IDs and their occurrence counts. |
| `getCollectionIds` | Returns a Map of Collection IDs and their occurrence counts. |

**Sources:** [packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy.ts:1-20]()

## Database-Specific Implementations

### PostgreSQL Search Strategy

The `PostgresSearchStrategy` uses PostgreSQL's `tsvector` and `ts_rank_cd` for weighted full-text searching.

- **Ranking:** It calculates a `score` based on matches in SKU (weight 10), Product Name (weight 2), and Description (weight 1). [packages/core/src/plugin/default-search-plugin/search-strategy/postgres-search-strategy.ts:185-195]()
- **Language:** It applies language constraints to ensure results match the requested `LanguageCode` or fall back to the default. [packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy-utils.ts:126-163]()

### MySQL Search Strategy

The `MysqlSearchStrategy` uses MySQL's `MATCH...AGAINST` in `BOOLEAN MODE`.

- **Score Calculation:** It combines `LIKE` for SKU prefix matching with `MATCH` scores for product names and descriptions. [packages/core/src/plugin/default-search-plugin/search-strategy/mysql-search-strategy.ts:180-195]()
- **Aggregation:** It uses `GROUP_CONCAT` to aggregate FacetValue and Collection IDs for efficient counting. [packages/core/src/plugin/default-search-plugin/search-strategy/mysql-search-strategy.ts:47-49]()

### SQLite Search Strategy

The `SqliteSearchStrategy` provides a simpler implementation for development environments.

- **Implementation:** Since SQLite lacks advanced full-text indexing by default in many distributions, it uses weighted `LIKE "%term%"` clauses. [packages/core/src/plugin/default-search-plugin/search-strategy/sqlite-search-strategy.ts:168-175]()
- **Ranking:** It manually calculates a score using `CASE` statements within the SQL query. [packages/core/src/plugin/default-search-plugin/search-strategy/sqlite-search-strategy.ts:170-173]()

**Sources:** [packages/core/src/plugin/default-search-plugin/search-strategy/postgres-search-strategy.ts:28-36](), [packages/core/src/plugin/default-search-plugin/search-strategy/mysql-search-strategy.ts:28-36](), [packages/core/src/plugin/default-search-plugin/search-strategy/sqlite-search-strategy.ts:30-38]()

## Query Components

### Term Matching

Term matching is applied via the `applyTermAndFilters` private method in each strategy. It handles the conversion of a natural language string into a database query clause.

- **Min Length:** Terms shorter than 2 characters are ignored to prevent performance degradation. [packages/core/src/plugin/default-search-plugin/search-strategy/postgres-search-strategy.ts:29]()
- **Operator:** Most strategies split the term by whitespace and apply a logical AND between words. [packages/core/src/plugin/default-search-plugin/search-strategy/postgres-search-strategy.ts:173-179]()

### Facet and Collection Filtering

Filtering by FacetValues or Collections involves checking the comma-separated strings stored in the `SearchIndexItem`.

- **MySQL/Postgres:** Use `si.facetValueIds LIKE :id` or specific array functions. [packages/core/src/plugin/default-search-plugin/search-strategy/mysql-search-strategy.ts:217-235]()
- **Logical Operators:** Supports `AND` (must match all provided IDs) and `OR` (must match at least one). [packages/core/src/plugin/default-search-plugin/search-strategy/postgres-search-strategy.ts:213-238]()

### Grouping and Pagination

- **Grouping:** If `groupByProduct` is true, the query selects aggregate values (like `MIN(price)` and `MAX(price)`) and groups by `productId`. [packages/core/src/plugin/default-search-plugin/search-strategy/postgres-search-strategy.ts:94-99]()
- **Pagination:** Standard SQL `LIMIT` (`take`) and `OFFSET` (`skip`) are applied to the final query. [packages/core/src/plugin/default-search-plugin/search-strategy/postgres-search-strategy.ts:123-125]()

**Sources:** [packages/core/src/plugin/default-search-plugin/search-strategy/postgres-search-strategy.ts:87-89](), [packages/core/src/plugin/default-search-plugin/search-strategy/postgres-search-strategy.ts:160-171]()

## Mapping Results

After the database returns raw rows, the `mapToSearchResult` utility converts them into the `SearchResult` interface expected by the GraphQL API.

### Code Entity Mapping

```mermaid
graph LR
    Raw["Raw Database Row"]
    Mapper["mapToSearchResult()"]
    SR["SearchResult Object"]
    
    Raw -->|si_sku| SR
    Raw -->|si_productName| SR
    Raw -->|minPrice / maxPrice| SR
    Raw -->|si_facetValueIds| SR
```

This mapping handles:
- **Price logic:** Determining if a single price or a price range should be returned based on grouping. [packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy-utils.ts:20-27]()
- **Assets:** Parsing focal points and IDs for product and variant images. [packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy-utils.ts:29-42]()
- **Collections/Facets:** Splitting the comma-separated ID strings back into arrays. [packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy-utils.ts:57-60]()

**Sources:** [packages/core/src/plugin/default-search-plugin/search-strategy/search-strategy-utils.ts:19-68]()

---

# Page: Job Queue Plugin

# Job Queue Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/e2e/entity-serialization.e2e-spec.ts](packages/core/e2e/entity-serialization.e2e-spec.ts)
- [packages/core/e2e/job-queue-concurrency.e2e-spec.ts](packages/core/e2e/job-queue-concurrency.e2e-spec.ts)
- [packages/core/src/api/resolvers/admin/job.resolver.ts](packages/core/src/api/resolvers/admin/job.resolver.ts)
- [packages/core/src/api/schema/admin-api/job.api.graphql](packages/core/src/api/schema/admin-api/job.api.graphql)
- [packages/core/src/config/job-queue/job-queue-strategy.ts](packages/core/src/config/job-queue/job-queue-strategy.ts)
- [packages/core/src/job-queue/in-memory-job-queue-strategy.spec.ts](packages/core/src/job-queue/in-memory-job-queue-strategy.spec.ts)
- [packages/core/src/job-queue/in-memory-job-queue-strategy.ts](packages/core/src/job-queue/in-memory-job-queue-strategy.ts)
- [packages/core/src/job-queue/job-buffer/testing-job-buffer-storage-strategy.ts](packages/core/src/job-queue/job-buffer/testing-job-buffer-storage-strategy.ts)
- [packages/core/src/job-queue/job-queue.service.spec.ts](packages/core/src/job-queue/job-queue.service.spec.ts)
- [packages/core/src/job-queue/job-queue.service.ts](packages/core/src/job-queue/job-queue.service.ts)
- [packages/core/src/job-queue/job-queue.ts](packages/core/src/job-queue/job-queue.ts)
- [packages/core/src/job-queue/job.spec.ts](packages/core/src/job-queue/job.spec.ts)
- [packages/core/src/job-queue/job.ts](packages/core/src/job-queue/job.ts)
- [packages/core/src/job-queue/polling-job-queue-strategy.ts](packages/core/src/job-queue/polling-job-queue-strategy.ts)
- [packages/core/src/job-queue/testing-job-queue-strategy.ts](packages/core/src/job-queue/testing-job-queue-strategy.ts)
- [packages/core/src/job-queue/types.ts](packages/core/src/job-queue/types.ts)
- [packages/core/src/plugin/default-job-queue-plugin/default-job-queue-plugin.ts](packages/core/src/plugin/default-job-queue-plugin/default-job-queue-plugin.ts)
- [packages/core/src/plugin/default-job-queue-plugin/sql-job-queue-strategy.ts](packages/core/src/plugin/default-job-queue-plugin/sql-job-queue-strategy.ts)
- [packages/core/src/plugin/default-job-queue-plugin/types.ts](packages/core/src/plugin/default-job-queue-plugin/types.ts)
- [packages/core/src/plugin/index.ts](packages/core/src/plugin/index.ts)
- [packages/dev-server/test-plugins/job-queue-stress-test/job-queue-stress-test.plugin.ts](packages/dev-server/test-plugins/job-queue-stress-test/job-queue-stress-test.plugin.ts)
- [packages/dev-server/test-plugins/job-queue-test/job-queue-test-plugin.ts](packages/dev-server/test-plugins/job-queue-test/job-queue-test-plugin.ts)
- [packages/email-plugin/src/sender/nodemailer-email-sender.ts](packages/email-plugin/src/sender/nodemailer-email-sender.ts)
- [packages/harden-plugin/src/harden.plugin.ts](packages/harden-plugin/src/harden.plugin.ts)
- [packages/job-queue-plugin/e2e/bullmq-job-queue-plugin.e2e-spec.ts](packages/job-queue-plugin/e2e/bullmq-job-queue-plugin.e2e-spec.ts)
- [packages/job-queue-plugin/src/bullmq/bullmq-job-queue-strategy.ts](packages/job-queue-plugin/src/bullmq/bullmq-job-queue-strategy.ts)
- [packages/job-queue-plugin/src/bullmq/clean-indexed-sets-task.ts](packages/job-queue-plugin/src/bullmq/clean-indexed-sets-task.ts)
- [packages/job-queue-plugin/src/bullmq/constants.ts](packages/job-queue-plugin/src/bullmq/constants.ts)
- [packages/job-queue-plugin/src/bullmq/job-list-index.service.ts](packages/job-queue-plugin/src/bullmq/job-list-index.service.ts)
- [packages/job-queue-plugin/src/bullmq/plugin.ts](packages/job-queue-plugin/src/bullmq/plugin.ts)
- [packages/job-queue-plugin/src/bullmq/redis-health-indicator.ts](packages/job-queue-plugin/src/bullmq/redis-health-indicator.ts)
- [packages/job-queue-plugin/src/bullmq/scripts/get-jobs-by-type.ts](packages/job-queue-plugin/src/bullmq/scripts/get-jobs-by-type.ts)
- [packages/job-queue-plugin/src/bullmq/types.ts](packages/job-queue-plugin/src/bullmq/types.ts)
- [packages/job-queue-plugin/src/bullmq/utils.ts](packages/job-queue-plugin/src/bullmq/utils.ts)

</details>



The Job Queue Plugin provides production-ready implementations of job queue strategies for Vendure's background processing system. It primarily offers a high-performance **BullMQ** (Redis-based) implementation, which serves as a drop-in replacement for the `DefaultJobQueuePlugin` to handle high-concurrency background tasks without taxing the primary SQL database.

For information about the core job queue system and how to create jobs, see [Job Queue System](#8.2).

---

## Overview

In a standard Vendure setup, the `DefaultJobQueuePlugin` uses a polling-based `SqlJobQueueStrategy` [packages/core/src/plugin/default-job-queue-plugin/sql-job-queue-strategy.ts:22-22](). While functional, this requires constant database queries (default every 200ms) to check for new jobs [packages/core/src/plugin/default-job-queue-plugin/default-job-queue-plugin.ts:37-37]().

The **BullMQ Job Queue Plugin** shifts this workload to Redis. It uses a push-based architecture where BullMQ notifies workers immediately when a job is available, significantly reducing database contention and latency [packages/job-queue-plugin/src/bullmq/plugin.ts:13-29]().

### Key Components
- **BullMQJobQueueStrategy**: Implements `InspectableJobQueueStrategy` using the BullMQ library [packages/job-queue-plugin/src/bullmq/bullmq-job-queue-strategy.ts:53-53]().
- **RedisJobBufferStorageStrategy**: Allows buffering jobs in Redis before they are added to the queue [packages/job-queue-plugin/src/bullmq/redis-job-buffer-storage-strategy.ts:17-17]().
- **JobListIndexService**: Manages indexing of jobs in Redis to allow for efficient pagination and filtering in the Admin UI [packages/job-queue-plugin/src/bullmq/job-list-index.service.ts:18-18]().

---

## Architecture & Data Flow

The following diagram illustrates how a job moves from the `JobQueueService` through the BullMQ strategy into Redis.

### Job Submission and Processing Flow

```mermaid
sequenceDiagram
    participant App as "Core Service"
    participant JQS as "JobQueueService"
    participant BQS as "BullMQJobQueueStrategy"
    participant BQ as "BullMQ Queue (Redis)"
    participant BW as "BullMQ Worker"

    App->>JQS: .createQueue({ name: 'send-email', process: ... })
    JQS->>BQS: .start('send-email', processFn)
    BQS->>BW: Instantiate Worker(QUEUE_NAME)
    
    Note over App, BW: Job Addition
    App->>JQS: queue.add(data)
    JQS->>BQS: .add(job)
    BQS->>BQ: queue.add('send-email', data, opts)
    
    Note over BQ, BW: Job Execution (Push-based)
    BQ-->>BW: Push Job to Worker
    BW->>BQS: workerProcessor(bullJob)
    BQS->>App: process(job)
    App-->>BQS: Resolve/Reject
    BQS->>BQ: updateProgress(100) / complete()
```

**Sources:** [packages/core/src/job-queue/job-queue.service.ts:82-98](), [packages/job-queue-plugin/src/bullmq/bullmq-job-queue-strategy.ts:118-157](), [packages/job-queue-plugin/src/bullmq/bullmq-job-queue-strategy.ts:168-185]()

---

## BullMQ Implementation Details

### Concurrency Management
Unlike the SQL strategy which polls per-queue, the BullMQ implementation groups workers by their concurrency value. Multiple Vendure queues with the same concurrency requirement share a single BullMQ `Worker` instance [packages/job-queue-plugin/src/bullmq/bullmq-job-queue-strategy.ts:58-62]().

The concurrency can be a static number or a dynamic function:
```typescript
BullMQJobQueuePlugin.init({
  concurrency: (queueName) => {
    if (queueName === 'heavy-task') return 1;
    return 3; // Default
  }
})
```
**Sources:** [packages/job-queue-plugin/src/bullmq/types.ts:79-79](), [packages/job-queue-plugin/src/bullmq/bullmq-job-queue-strategy.ts:208-223]()

### Job Lifecycle and Retention
By default, BullMQ retains completed and failed jobs in Redis. To prevent memory exhaustion, the plugin defaults to removing jobs after 30 days or once the count exceeds 5,000 [packages/job-queue-plugin/src/bullmq/bullmq-job-queue-strategy.ts:78-85](). These values are configurable via `workerOptions` [packages/job-queue-plugin/src/bullmq/plugin.ts:103-125]().

### Job Priority and Options
Since Vendure v3.2.0, the `setJobOptions` function allows fine-grained control over BullMQ-specific settings like `priority`, `delay`, and `attempts` [packages/job-queue-plugin/src/bullmq/types.ts:146-146]().
- **Priority**: Lower numbers indicate higher priority (0 is highest) [packages/job-queue-plugin/src/bullmq/plugin.ts:140-143]().
- **Backoff**: Configurable as `exponential` or `fixed` [packages/job-queue-plugin/src/bullmq/types.ts:158-161]().

---

## Job Buffering

Job buffering is a mechanism to aggregate multiple similar jobs into a single batch to improve efficiency (e.g., updating a search index).

### Redis Job Buffer Storage
The `RedisJobBufferStorageStrategy` uses Redis to store jobs that are currently being buffered [packages/job-queue-plugin/src/bullmq/redis-job-buffer-storage-strategy.ts:17-17]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        BufferReq["'I want to buffer index updates'"]
    end

    subgraph "Code Entity Space"
        JBS["JobBufferService"]
        RJBS["RedisJobBufferStorageStrategy"]
        RedisDB["Redis (ioredis)"]
        
        JBS -- "calls" --> RJBS
        RJBS -- "SET/GET/DEL" --> RedisDB
    end

    BufferReq --> JBS
```

**Sources:** [packages/job-queue-plugin/src/bullmq/redis-job-buffer-storage-strategy.ts:37-45](), [packages/core/src/job-queue/job-queue.service.ts:117-119]()

---

## Comparison: SQL vs. BullMQ

| Feature | `SqlJobQueueStrategy` | `BullMQJobQueueStrategy` |
|---------|-----------------------|--------------------------|
| **Storage** | SQL Database (`job_record` table) | Redis |
| **Mechanism** | Polling (Interval-based) | Push (Event-based) |
| **Scalability** | Limited by DB I/O | Highly scalable |
| **Persistence** | Permanent (until cleaned) | In-memory (Redis) |
| **Retries** | Supported via polling logic | Native BullMQ retries |
| **Concurrency** | Per-queue per-worker | Shared workers by concurrency value |

**Sources:** [packages/core/src/plugin/default-job-queue-plugin/sql-job-queue-strategy.ts:15-22](), [packages/job-queue-plugin/src/bullmq/plugin.ts:13-29](), [packages/job-queue-plugin/src/bullmq/bullmq-job-queue-strategy.ts:58-62]()

---

## Technical Reference

### Key Classes

#### `BullMQJobQueueStrategy`
The core class that bridges Vendure's `JobQueue` to BullMQ.
- `init(injector)`: Sets up Redis connection, health checks, and global worker processor [packages/job-queue-plugin/src/bullmq/bullmq-job-queue-strategy.ts:73-161]().
- `add(job)`: Adds a Vendure job to the BullMQ queue with calculated retries and backoff [packages/job-queue-plugin/src/bullmq/bullmq-job-queue-strategy.ts:168-185]().
- `next(queueName)`: Not used in BullMQ as it is push-based, but required by the interface [packages/job-queue-plugin/src/bullmq/bullmq-job-queue-strategy.ts:193-195]().

#### `JobListIndexService`
Because BullMQ doesn't natively support complex filtering/sorting of jobs for an Admin UI, this service maintains separate Redis Sets/Sorted Sets to index jobs by state and queue name [packages/job-queue-plugin/src/bullmq/job-list-index.service.ts:18-25]().

### Custom Lua Scripts
The plugin utilizes custom Lua scripts in Redis to perform atomic operations, such as `getJobsByType` for efficient job listing [packages/job-queue-plugin/src/bullmq/scripts/get-jobs-by-type.ts:1-5]().

**Sources:** [packages/job-queue-plugin/src/bullmq/bullmq-job-queue-strategy.ts:53-53](), [packages/job-queue-plugin/src/bullmq/job-list-index.service.ts:18-18](), [packages/job-queue-plugin/src/bullmq/scripts/get-jobs-by-type.ts:1-5]()

---

# Page: Asset Server Plugin

# Asset Server Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/admin-ui-plugin/src/plugin.ts](packages/admin-ui-plugin/src/plugin.ts)
- [packages/asset-server-plugin/index.ts](packages/asset-server-plugin/index.ts)
- [packages/asset-server-plugin/src/common.ts](packages/asset-server-plugin/src/common.ts)
- [packages/asset-server-plugin/src/plugin.ts](packages/asset-server-plugin/src/plugin.ts)
- [packages/asset-server-plugin/src/transform-image.spec.ts](packages/asset-server-plugin/src/transform-image.spec.ts)
- [packages/asset-server-plugin/src/transform-image.ts](packages/asset-server-plugin/src/transform-image.ts)
- [packages/asset-server-plugin/src/types.ts](packages/asset-server-plugin/src/types.ts)
- [packages/common/src/filter-async.spec.ts](packages/common/src/filter-async.spec.ts)
- [packages/common/src/normalize-string.spec.ts](packages/common/src/normalize-string.spec.ts)
- [packages/common/src/normalize-string.ts](packages/common/src/normalize-string.ts)
- [packages/common/src/omit.spec.ts](packages/common/src/omit.spec.ts)
- [packages/common/src/pick.spec.ts](packages/common/src/pick.spec.ts)
- [packages/common/src/unique.spec.ts](packages/common/src/unique.spec.ts)
- [packages/common/src/unique.ts](packages/common/src/unique.ts)
- [packages/core/e2e/asset-channel.e2e-spec.ts](packages/core/e2e/asset-channel.e2e-spec.ts)
- [packages/core/e2e/asset.e2e-spec.ts](packages/core/e2e/asset.e2e-spec.ts)
- [packages/core/e2e/customer.e2e-spec.ts](packages/core/e2e/customer.e2e-spec.ts)
- [packages/core/e2e/shop-auth.e2e-spec.ts](packages/core/e2e/shop-auth.e2e-spec.ts)
- [packages/core/e2e/shop-customer.e2e-spec.ts](packages/core/e2e/shop-customer.e2e-spec.ts)
- [packages/core/src/api/common/is-field-resolver.ts](packages/core/src/api/common/is-field-resolver.ts)
- [packages/core/src/api/resolvers/admin/asset.resolver.ts](packages/core/src/api/resolvers/admin/asset.resolver.ts)
- [packages/core/src/api/resolvers/admin/auth.resolver.ts](packages/core/src/api/resolvers/admin/auth.resolver.ts)
- [packages/core/src/api/resolvers/base/base-auth.resolver.ts](packages/core/src/api/resolvers/base/base-auth.resolver.ts)
- [packages/core/src/api/resolvers/shop/shop-auth.resolver.ts](packages/core/src/api/resolvers/shop/shop-auth.resolver.ts)
- [packages/core/src/api/schema/admin-api/asset.api.graphql](packages/core/src/api/schema/admin-api/asset.api.graphql)
- [packages/core/src/api/schema/admin-api/auth.api.graphql](packages/core/src/api/schema/admin-api/auth.api.graphql)
- [packages/core/src/config/auth/authentication-strategy.ts](packages/core/src/config/auth/authentication-strategy.ts)
- [packages/core/src/config/auth/bcrypt-password-hashing-strategy.ts](packages/core/src/config/auth/bcrypt-password-hashing-strategy.ts)
- [packages/core/src/config/auth/native-authentication-strategy.ts](packages/core/src/config/auth/native-authentication-strategy.ts)
- [packages/core/src/config/auth/password-hashing-strategy.ts](packages/core/src/config/auth/password-hashing-strategy.ts)
- [packages/core/src/entity/customer-group/customer-group.entity.ts](packages/core/src/entity/customer-group/customer-group.entity.ts)
- [packages/core/src/entity/customer/customer.entity.ts](packages/core/src/entity/customer/customer.entity.ts)
- [packages/core/src/entity/user/user.entity.ts](packages/core/src/entity/user/user.entity.ts)
- [packages/core/src/entity/zone/zone.entity.ts](packages/core/src/entity/zone/zone.entity.ts)
- [packages/core/src/service/helpers/password-cipher/password-cipher.ts](packages/core/src/service/helpers/password-cipher/password-cipher.ts)
- [packages/core/src/service/services/asset.service.ts](packages/core/src/service/services/asset.service.ts)
- [packages/core/src/service/services/auth.service.ts](packages/core/src/service/services/auth.service.ts)
- [packages/core/src/service/services/customer.service.ts](packages/core/src/service/services/customer.service.ts)
- [packages/core/src/service/services/history.service.ts](packages/core/src/service/services/history.service.ts)
- [packages/core/src/service/services/session.service.ts](packages/core/src/service/services/session.service.ts)
- [packages/core/src/service/services/user.service.ts](packages/core/src/service/services/user.service.ts)

</details>



The Asset Server Plugin provides image processing, storage, and transformation capabilities for Vendure applications. It handles the storage of uploaded assets (images, documents, etc.) and serves them with optional on-the-fly transformations such as resizing, cropping, and format conversion.

For information about creating custom plugins and extension points, see [Creating Plugins](#5.1) and [Plugin Extension Points](#5.2).

## Purpose and Scope

The Asset Server Plugin serves three primary functions:

1.  **Asset Storage** - Persists uploaded files to local filesystem or S3-compatible cloud storage using `AssetStorageStrategy` implementations [[packages/asset-server-plugin/src/plugin.ts:29-31]]().
2.  **Image Processing** - Transforms images using the Sharp library for operations like resizing, cropping, and format conversion [[packages/asset-server-plugin/src/plugin.ts:22-23]]().
3.  **Asset Serving** - Delivers assets via HTTP with optional transformations applied on-demand through query parameters like `w`, `h`, and `mode` [[packages/asset-server-plugin/src/plugin.ts:60-62]]().

The plugin implements the Strategy Pattern to allow customization of both storage locations and transformation pipelines. It integrates with Vendure's core `Asset` entity system and provides middleware for serving transformed assets [[packages/asset-server-plugin/src/plugin.ts:176-189]]().

**Sources:** [packages/asset-server-plugin/src/plugin.ts:29-32](), [packages/asset-server-plugin/src/plugin.ts:60-68]()

## Architecture Overview

### Code Entity Relationship Diagram

This diagram associates natural language concepts with specific classes and functions found in the codebase.

```mermaid
graph TB
    subgraph "Asset Server Plugin Space"
        Plugin["AssetServerPlugin<br/>(plugin.ts)"]
        
        subgraph "Configuration Entities"
            Options["AssetServerOptions<br/>(types.ts)"]
            InitOptions["ASSET_SERVER_PLUGIN_INIT_OPTIONS<br/>(constants.ts)"]
        end
        
        subgraph "Strategy Entities"
            Naming["HashedAssetNamingStrategy<br/>(hashed-asset-naming-strategy.ts)"]
            Preview["SharpAssetPreviewStrategy<br/>(sharp-asset-preview-strategy.ts)"]
            Storage["defaultAssetStorageStrategyFactory<br/>(default-asset-storage-strategy-factory.ts)"]
        end
        
        subgraph "Processing Entities"
            Sharp["Sharp Library<br/>(External)"]
            Transform["transformImage()<br/>(transform-image.ts)"]
        end
    end
    
    subgraph "Core System Space"
        AssetService["AssetService<br/>(asset.service.ts)"]
        AssetEntity["Asset Entity<br/>(asset.entity.ts)"]
    end
    
    Plugin --> Options
    Plugin --> Naming
    Plugin --> Preview
    Preview --> Transform
    Transform --> Sharp
    AssetService --> AssetEntity
    AssetService -.-> Plugin
```

**Sources:** [packages/asset-server-plugin/src/plugin.ts:19-25](), [packages/core/src/service/services/asset.service.ts:93-117]()

## Core Components

### AssetServerPlugin
The main plugin class decorated with `@VendurePlugin`. It registers the storage and transformation strategies by overriding the `assetOptions` in the `VendureConfig` [[packages/asset-server-plugin/src/plugin.ts:176-186]](). It also initializes an `AssetServer` instance to handle the HTTP serving logic [[packages/asset-server-plugin/src/plugin.ts:19-24]]().

### AssetStorageStrategy
Interface defining how assets are physically stored. The plugin uses a factory pattern `defaultAssetStorageStrategyFactory` to instantiate the appropriate strategy based on provided options [[packages/asset-server-plugin/src/plugin.ts:180-181]]().

### SharpAssetPreviewStrategy
The default implementation for `assetPreviewStrategy`. It uses the Sharp library to generate preview images. It allows configuring `maxWidth` and `maxHeight` for generated previews [[packages/asset-server-plugin/src/plugin.ts:181-186]]().

### ImageTransformStrategy
An interface used to restrict or modify the transformations requested via URL. For example, the `PresetOnlyStrategy` ensures only pre-defined configurations (like 'small' or 'thumb') can be processed, preventing computational abuse [[packages/asset-server-plugin/src/plugin.ts:148-155]]().

**Sources:** [packages/asset-server-plugin/src/plugin.ts:176-189](), [packages/asset-server-plugin/src/plugin.ts:148-172]()

## Image Processing with Sharp

The plugin performs on-the-fly transformations by parsing query parameters from the asset URL.

### URL Transformation Logic

| Parameter | Function | Example |
| :--- | :--- | :--- |
| `w` | Set width | `?w=500` |
| `h` | Set height | `?h=300` |
| `mode` | `crop` or `resize` | `?mode=crop` |
| `fpx` / `fpy` | Focal point (0 to 1) | `?fpx=0.2&fpy=0.7` |
| `format` | Output format | `?format=webp` |
| `q` | Quality (0-100) | `?q=75` |
| `preset` | Use pre-defined settings | `?preset=thumb` |

**Sources:** [packages/asset-server-plugin/src/plugin.ts:60-110]()

### Transform Pipeline Data Flow

```mermaid
sequenceDiagram
    participant Request as "HTTP GET /assets/image.jpg?w=100"
    participant Middleware as "AssetServer Middleware"
    participant Strategy as "ImageTransformStrategy"
    participant Sharp as "Sharp Engine"
    participant Cache as "Local Cache / S3 Cache"

    Request->>Middleware: Incoming Request
    Middleware->>Strategy: validateTransform(queryParams)
    Strategy-->>Middleware: Validated Options
    Middleware->>Cache: checkCachedFile(options)
    
    alt Cache Hit
        Cache-->>Middleware: Return Transformed File
    else Cache Miss
        Middleware->>Sharp: transformImage(sourceBuffer, options)
        Sharp-->>Middleware: Transformed Buffer
        Middleware->>Cache: storeCachedFile(buffer)
    end
    
    Middleware-->>Request: Send Image Response
```

**Sources:** [packages/asset-server-plugin/src/plugin.ts:144-147](), [packages/asset-server-plugin/src/plugin.ts:60-65]()

## Asset Serving and Caching

### Transform Presets
The plugin comes with built-in presets to simplify common UI requirements [[packages/asset-server-plugin/src/plugin.ts:134-142]]():
*   **tiny**: 50x50, crop
*   **thumb**: 150x150, crop
*   **small**: 300x300, resize
*   **medium**: 500x500, resize
*   **large**: 800x800, resize

### Caching Behavior
By default, every unique transformation is cached to avoid redundant processing [[packages/asset-server-plugin/src/plugin.ts:144-146]](). Caching can be bypassed for debugging by adding `?cache=false` to the URL [[packages/asset-server-plugin/src/plugin.ts:146-147]]().

**Sources:** [packages/asset-server-plugin/src/plugin.ts:134-147]()

## Integration with Core Services

The plugin integrates deeply with the `AssetService` in the Vendure core. When an asset is created, the `AssetService` utilizes the strategies configured by the plugin [[packages/core/src/service/services/asset.service.ts:93-117]]().

### Asset Creation Flow

1.  **Input**: `AssetService.create()` receives a file stream or upload [[packages/core/src/service/services/asset.service.ts:186-190]]().
2.  **MIME Check**: Validates against `permittedFileTypes` [[packages/core/src/service/services/asset.service.ts:110-117]]().
3.  **Naming**: The `HashedAssetNamingStrategy` generates a unique path to prevent collisions [[packages/asset-server-plugin/src/config/hashed-asset-naming-strategy.ts:1-10]]().
4.  **Storage**: The `AssetStorageStrategy` writes the file to the destination (Local or S3) [[packages/asset-server-plugin/src/plugin.ts:180-181]]().
5.  **Preview**: The `SharpAssetPreviewStrategy` generates a low-resolution preview image for the Admin UI [[packages/asset-server-plugin/src/plugin.ts:181-186]]().

**Sources:** [packages/core/src/service/services/asset.service.ts:93-117](), [packages/asset-server-plugin/src/plugin.ts:178-186]()

## Configuration Reference

Key options available in `AssetServerOptions` [[packages/asset-server-plugin/src/types.ts:1-50]]():

| Option | Description |
| :--- | :--- |
| `route` | The URL route to serve assets from (e.g., 'assets') |
| `assetUploadDir` | Local directory for original file storage |
| `assetCacheDir` | Local directory for transformed/cached files |
| `storageStrategyFactory` | Factory for the storage implementation (Local/S3) |
| `previewStrategy` | Strategy for generating preview images |
| `presets` | Array of `ImageTransformPreset` objects |
| `imageTransformStrategy` | Strategy to limit allowed transformations |

**Sources:** [packages/asset-server-plugin/src/types.ts:1-50](), [packages/asset-server-plugin/src/plugin.ts:178-189]()

---

# Page: Email Plugin

# Email Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/email-plugin/dev-mailbox.html](packages/email-plugin/dev-mailbox.html)
- [packages/email-plugin/index.ts](packages/email-plugin/index.ts)
- [packages/email-plugin/src/attachment-utils.ts](packages/email-plugin/src/attachment-utils.ts)
- [packages/email-plugin/src/common.ts](packages/email-plugin/src/common.ts)
- [packages/email-plugin/src/constants.ts](packages/email-plugin/src/constants.ts)
- [packages/email-plugin/src/dev-mailbox.ts](packages/email-plugin/src/dev-mailbox.ts)
- [packages/email-plugin/src/email-processor.ts](packages/email-plugin/src/email-processor.ts)
- [packages/email-plugin/src/event-listener.ts](packages/email-plugin/src/event-listener.ts)
- [packages/email-plugin/src/generator/email-generator.ts](packages/email-plugin/src/generator/email-generator.ts)
- [packages/email-plugin/src/generator/handlebars-mjml-generator.ts](packages/email-plugin/src/generator/handlebars-mjml-generator.ts)
- [packages/email-plugin/src/plugin.spec.ts](packages/email-plugin/src/plugin.spec.ts)
- [packages/email-plugin/src/plugin.ts](packages/email-plugin/src/plugin.ts)
- [packages/email-plugin/src/types.ts](packages/email-plugin/src/types.ts)
- [packages/email-plugin/templates/email-address-change/body.hbs](packages/email-plugin/templates/email-address-change/body.hbs)
- [packages/email-plugin/templates/email-verification/body.hbs](packages/email-plugin/templates/email-verification/body.hbs)
- [packages/email-plugin/templates/order-confirmation/body.hbs](packages/email-plugin/templates/order-confirmation/body.hbs)
- [packages/email-plugin/templates/partials/footer.hbs](packages/email-plugin/templates/partials/footer.hbs)
- [packages/email-plugin/templates/partials/header.hbs](packages/email-plugin/templates/partials/header.hbs)
- [packages/email-plugin/templates/password-reset/body.hbs](packages/email-plugin/templates/password-reset/body.hbs)
- [packages/email-plugin/test-fixtures/test.jpg](packages/email-plugin/test-fixtures/test.jpg)
- [packages/email-plugin/test-templates/test-helpers/body.hbs](packages/email-plugin/test-templates/test-helpers/body.hbs)
- [packages/email-plugin/test-templates/test/body.hbs](packages/email-plugin/test-templates/test/body.hbs)

</details>



The Email Plugin provides email templating and event-driven email sending capabilities for Vendure. It uses Handlebars for template logic, MJML for responsive email markup, and Nodemailer for email delivery. The plugin integrates with Vendure's `EventBus` to automatically send emails in response to domain events such as order placement, password reset requests, and email verification [packages/email-plugin/src/plugin.ts:37-51]().

## Architecture Overview

The Email Plugin follows an event-driven architecture where email handlers listen to Vendure events and trigger email sends using templates.

```mermaid
graph TB
    subgraph "Vendure Core"
        EventBus["EventBus<br/>(Domain Events)"]
        OrderService["OrderService"]
        CustomerService["CustomerService"]
    end
    
    subgraph "Email Plugin - @vendure/email-plugin"
        EmailPlugin["EmailPlugin<br/>@VendurePlugin"]
        
        subgraph "Email Handlers"
            OrderConfirmationHandler["orderConfirmationHandler<br/>Listens: OrderStateTransitionEvent"]
            PasswordResetHandler["passwordResetHandler<br/>Listens: PasswordResetEvent"]
            EmailVerificationHandler["emailVerificationHandler<br/>Listens: AccountRegistrationEvent"]
            EmailEventListener["EmailEventListener<br/>Custom Handlers"]
        end
        
        subgraph "Email Processing"
            EmailProcessor["EmailProcessor<br/>Orchestrates sending"]
            TemplateLoader["FileBasedTemplateLoader<br/>Loads .hbs templates"]
            EmailGenerator["HandlebarsMjmlGenerator<br/>MJML compilation"]
            EmailSender["NodemailerEmailSender<br/>Nodemailer integration"]
        end
        
        subgraph "Templates"
            HandlebarsTemplates["Handlebars Templates<br/>*.hbs files"]
            MJMLMarkup["MJML Markup<br/>Responsive email layout"]
        end
    end
    
    subgraph "Email Transport"
        NodemailerTransport["Nodemailer Transport<br/>SMTP/File/SES"]
        SMTPServer["SMTP Server"]
        FileSystem["File System<br/>(Dev mode)"]
    end
    
    OrderService --> EventBus
    CustomerService --> EventBus
    
    EventBus --> OrderConfirmationHandler
    EventBus --> PasswordResetHandler
    EventBus --> EmailVerificationHandler
    EventBus --> EmailEventListener
    
    OrderConfirmationHandler --> EmailProcessor
    EmailEventListener --> EmailProcessor
    
    EmailProcessor --> TemplateLoader
    TemplateLoader --> HandlebarsTemplates
    EmailProcessor --> EmailGenerator
    EmailGenerator --> MJMLMarkup
    EmailProcessor --> EmailSender
    
    EmailSender --> NodemailerTransport
    NodemailerTransport --> SMTPServer
    NodemailerTransport --> FileSystem
```

**Sources:** [packages/email-plugin/src/plugin.ts:37-51](), [packages/email-plugin/src/email-processor.ts:27-52](), [packages/email-plugin/src/handler/event-handler.ts:1-20]()

## Core Components

### EmailPlugin Class

The `EmailPlugin` is the main entry point, decorated with `@VendurePlugin`. It registers email handlers, configures the template engine, and sets up the Nodemailer transport [packages/email-plugin/src/plugin.ts:19-34]().

| Component | Class/Entity | Purpose |
|-----------|--------------|---------|
| **Plugin Entry** | `EmailPlugin` | Orchestrates lifecycle and DI [packages/email-plugin/src/plugin.ts:37-60]() |
| **Processor** | `EmailProcessor` | Handles the "work" of loading, generating, and sending [packages/email-plugin/src/email-processor.ts:27-35]() |
| **Handler** | `EmailEventHandler` | Defines event subscriptions and template mapping [packages/email-plugin/src/handler/event-handler.ts:18-40]() |
| **Generator** | `HandlebarsMjmlGenerator` | Compiles Handlebars and MJML into HTML [packages/email-plugin/src/generator/handlebars-mjml-generator.ts:17-40]() |
| **Sender** | `NodemailerEmailSender` | Wraps Nodemailer for physical delivery [packages/email-plugin/src/sender/nodemailer-email-sender.ts:1-20]() |
| **Loader** | `FileBasedTemplateLoader` | Loads templates from the local file system [packages/email-plugin/src/template-loader/file-based-template-loader.ts:1-20]() |

**Sources:** [packages/email-plugin/src/plugin.ts:37-60](), [packages/email-plugin/src/email-processor.ts:27-35](), [packages/email-plugin/src/types.ts:77-134]()

## Email Template System

The system uses Handlebars for data interpolation and MJML for responsive layouts [packages/email-plugin/src/generator/handlebars-mjml-generator.ts:17-40]().

### Handlebars Helpers
The `HandlebarsMjmlGenerator` registers several default helpers:
- `formatMoney`: Formats integers to decimal currency strings [packages/email-plugin/src/generator/handlebars-mjml-generator.ts:53-73]().
- `formatDate`: Formats Date objects using the `dateformat` package [packages/email-plugin/src/generator/handlebars-mjml-generator.ts:43-51]().

### Template Data Flow

```mermaid
graph LR
    subgraph "Data Space"
        VendureEvent["VendureEvent<br/>(e.g. OrderStateTransitionEvent)"]
        GlobalVars["globalTemplateVars<br/>(Static or Dynamic)"]
        TemplateVars["templateVars<br/>(Handler defined)"]
    end
    
    subgraph "Generator Space (HandlebarsMjmlGenerator)"
        HbsCompile["Handlebars.compile()"]
        MjmlCompile["mjml2html()"]
    end
    
    subgraph "Output Space"
        FinalHTML["Final Email Body<br/>(Responsive HTML)"]
    end
    
    VendureEvent --> TemplateVars
    TemplateVars --> HbsCompile
    GlobalVars --> HbsCompile
    HbsCompile --> MjmlCompile
    MjmlCompile --> FinalHTML
```

**Sources:** [packages/email-plugin/src/generator/handlebars-mjml-generator.ts:26-40](), [packages/email-plugin/src/types.ts:64-67]()

## Event-Driven Email Sending

### EmailEventListener and EmailEventHandler
The `EmailEventListener` is a fluent API used to construct an `EmailEventHandler` [packages/email-plugin/src/event-listener.ts:13-26]().

```typescript
const handler = new EmailEventListener('order-confirmation')
    .on(OrderStateTransitionEvent)
    .filter(event => event.toState === 'PaymentSettled')
    .setRecipient(event => event.order.customer.emailAddress)
    .setSubject('Order Confirmation for {{ orderCode }}')
    .setTemplateVars(event => ({ order: event.order }));
```

### Data Flow for Event Processing
1. **Event Trigger**: A `VendureEvent` is published to the `EventBus`.
2. **Filtering**: The handler's `filter()` function determines if the email should be sent [packages/email-plugin/src/plugin.spec.ts:124-130]().
3. **Async Data**: Optional `loadData()` allows fetching extra entities via the `Injector` [packages/email-plugin/src/plugin.spec.ts:164-172]().
4. **Job Queue**: The details are serialized and placed on a `JobQueue` (if configured) to be handled by the `EmailProcessor` [packages/email-plugin/src/email-processor.ts:54-99]().

**Sources:** [packages/email-plugin/src/event-listener.ts:13-26](), [packages/email-plugin/src/email-processor.ts:54-99](), [packages/email-plugin/src/plugin.spec.ts:101-115]()

## Development Mode

The plugin includes a "Dev Mode" to prevent accidental email sends during development [packages/email-plugin/src/types.ts:150-162]().

### DevMailbox
When `devMode: true` is set, the plugin:
- Replaces the configured transport with a `file` transport [packages/email-plugin/src/email-processor.ts:103-114]().
- Saves emails as JSON/HTML files in the `outputPath` [packages/email-plugin/src/email-processor.ts:46-51]().
- Provides a `DevMailbox` Express router to view these emails in a browser [packages/email-plugin/src/dev-mailbox.ts:13-24]().

**Sources:** [packages/email-plugin/src/dev-mailbox.ts:13-32](), [packages/email-plugin/src/email-processor.ts:101-118](), [packages/email-plugin/dev-mailbox.html:1-20]()

## Configuration Reference

The `EmailPlugin.init()` method accepts `EmailPluginOptions` [packages/email-plugin/src/types.ts:77-134]().

| Option | Type | Description |
|--------|------|-------------|
| `handlers` | `EmailEventHandler[]` | List of handlers to register [packages/email-plugin/src/types.ts:109]() |
| `transport` | `EmailTransportOptions` | SMTP, SES, Sendmail, or File config [packages/email-plugin/src/types.ts:98-103]() |
| `templateLoader` | `TemplateLoader` | Strategy for loading `.hbs` files [packages/email-plugin/src/types.ts:93]() |
| `globalTemplateVars` | `object \| GlobalTemplateVarsFn` | Variables available to all templates [packages/email-plugin/src/types.ts:117]() |
| `emailGenerator` | `EmailGenerator` | Custom engine (defaults to Handlebars/MJML) [packages/email-plugin/src/types.ts:132]() |
| `emailSender` | `EmailSender` | Custom delivery logic (defaults to Nodemailer) [packages/email-plugin/src/types.ts:125]() |

**Sources:** [packages/email-plugin/src/types.ts:77-134](), [packages/email-plugin/src/plugin.ts:68-83]()

---

# Page: Payments Plugin

# Payments Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/admin-ui-plugin/README.md](packages/admin-ui-plugin/README.md)
- [packages/asset-server-plugin/README.md](packages/asset-server-plugin/README.md)
- [packages/core/vendure-import-error.log](packages/core/vendure-import-error.log)
- [packages/dev-server/test-plugins/custom-scalar-plugin.ts](packages/dev-server/test-plugins/custom-scalar-plugin.ts)
- [packages/dev-server/test-plugins/custom-scalars.plugin.ts](packages/dev-server/test-plugins/custom-scalars.plugin.ts)
- [packages/email-plugin/README.md](packages/email-plugin/README.md)
- [packages/harden-plugin/README.md](packages/harden-plugin/README.md)
- [packages/job-queue-plugin/README.md](packages/job-queue-plugin/README.md)
- [packages/testing/README.md](packages/testing/README.md)

</details>



The Payments Plugin provides pre-built integrations with popular payment service providers (PSPs) for processing online payments in Vendure. This document covers the plugin's architecture, supported payment providers, and integration patterns.

For information about the core payment processing system and payment state machines, see [Payment Processing](#4.1.2). For creating custom payment integrations, see [Plugin Extension Points](#5.2).

## Overview

The `@vendure/payments-plugin` package provides ready-to-use `PaymentMethodHandler` implementations for multiple payment providers, eliminating the need to build payment integrations from scratch. Each handler manages the complete payment lifecycle including authorization, capture, refunds, and webhooks.

**Supported Payment Providers:**

| Provider | Key Features | Payment Methods |
|----------|--------------|-----------------|
| **Stripe** | PCI-compliant, SCA support, webhooks | Cards, Apple Pay, Google Pay, ACH |
| **Mollie** | European focus, iDEAL support | Cards, iDEAL, SEPA, Bancontact, PayPal |
| **Braintree** | PayPal integration, vault support | Cards, PayPal, Venmo, Apple Pay |

Sources: [packages/payments-plugin/README.md:1-8](), [packages/core/src/config/payment/payment-method-handler.ts:1-50]()

## Architecture

The Payments Plugin integrates with Vendure's core payment system through the strategy pattern, implementing the `PaymentMethodHandler` interface for each provider.

### Payment System Class Diagram

```mermaid
classDiagram
    class PaymentMethodHandler {
        <<interface>>
        +code: string
        +description: string
        +args: ConfigArgDef
        +createPayment(ctx, order, amount, args, metadata)
        +settlePayment(ctx, order, payment, args)
        +createRefund(ctx, input, amount, order, payment, args)
    }

    class StripePaymentHandler {
        +createPayment()
        +settlePayment()
        +webhookHandler()
    }

    class MolliePaymentHandler {
        +createPayment()
        +settlePayment()
    }

    class BraintreePaymentHandler {
        +createPayment()
        +settlePayment()
    }

    class PaymentService {
        +addPaymentToOrder()
        +settlePayment()
        +createRefund()
    }

    PaymentMethodHandler <|.. StripePaymentHandler
    PaymentMethodHandler <|.. MolliePaymentHandler
    PaymentMethodHandler <|.. BraintreePaymentHandler
    PaymentService o-- PaymentMethodHandler : uses
```

**Payment Method Handler Pattern**

Each payment handler implements the following interface methods defined in the core:

- `createPayment()`: Authorizes a payment with the PSP. [packages/core/src/service/services/payment.service.ts:80-110]()
- `settlePayment()`: Captures/settles an authorized payment. [packages/core/src/service/services/payment.service.ts:145-160]()
- `createRefund()`: Processes a refund for a settled payment. [packages/core/src/service/services/payment.service.ts:210-230]()
- `cancelPayment()`: Cancels an authorized but unsettled payment (optional).

Sources: [packages/core/src/config/payment/payment-method-handler.ts:15-65](), [packages/core/src/service/services/payment.service.ts:25-50]()

## Payment Flow Integration

The Payments Plugin handlers integrate with Vendure's payment state machine, supporting multiple payment flows including standard checkout, additional payments, and modifications.

```mermaid
stateDiagram-v2
    [*] --> Created: "PaymentService.addPaymentToOrder()"
    Created --> Authorized: "Handler.createPayment() success"
    Created --> Declined: "Handler.createPayment() declined"
    Created --> Error: "PSP API Error"
    
    Authorized --> Settled: "PaymentService.settlePayment()"
    Authorized --> Cancelled: "PaymentService.cancelPayment()"
    
    Settled --> Refunded: "PaymentService.createRefund() (full)"
    Settled --> PartiallyRefunded: "PaymentService.createRefund() (partial)"
    
    state "ArrangingAdditionalPayment" as AAP
    Settled --> AAP: "OrderService.modifyOrder()"
    AAP --> Authorized: "New Payment Added"
    
    Declined --> [*]
    Error --> [*]
    Cancelled --> [*]
    Refunded --> [*]
```

**State Transitions**

The plugin handlers support the `ArrangingAdditionalPayment` state to handle scenarios where additional payment is required after initial order completion, such as order modifications that increase the total. [packages/core/src/service/services/order.service.ts:450-480]()

Sources: [packages/core/src/service/services/payment.service.ts:115-140](), [packages/core/src/entity/payment/payment.entity.ts:10-40]()

## Stripe Integration

The Stripe handler provides a comprehensive integration with the Stripe payment platform, supporting modern Payment Intents and SCA.

### Configuration

The `StripePlugin` is initialized within the `VendureConfig` plugins array.

```typescript
import { StripePlugin } from '@vendure/payments-plugin/package/stripe';

const config: VendureConfig = {
  plugins: [
    StripePlugin.init({
      apiKey: process.env.STRIPE_SECRET_KEY,
      webhookSecret: process.env.STRIPE_WEBHOOK_SECRET,
      storeCustomersInStripe: true,
    })
  ]
};
```

### Features

- **Payment Intents API**: Uses modern Stripe APIs for SCA compliance.
- **Webhook Support**: Handles asynchronous payment confirmations via a dedicated endpoint.
- **Customer Management**: Automatically creates/links Stripe Customers.

Sources: [packages/core/src/plugin/vendure-plugin.ts:10-30](), [packages/core/src/config/vendure-config.ts:50-80]()

## Mollie Integration

The Mollie handler specializes in European payment methods like iDEAL and SEPA.

### Configuration

```typescript
import { MolliePlugin } from '@vendure/payments-plugin/package/mollie';

const config: VendureConfig = {
  plugins: [
    MolliePlugin.init({
      apiKey: process.env.MOLLIE_API_KEY,
      redirectUrl: 'https://my-shop.com/checkout/confirmation',
    })
  ]
};
```

### Features

- **iDEAL Support**: Integration for Dutch bank transfers.
- **Redirect Flow**: Standardized handling of off-site payment authorization.
- **Webhook Integration**: Updates payment status based on Mollie's asynchronous notifications.

Sources: [packages/core/src/api/common/request-context.ts:20-45](), [packages/core/src/config/payment/payment-method-handler.ts:10-30]()

## Braintree Integration

The Braintree handler provides integration for credit cards and PayPal.

### Configuration

```typescript
import { BraintreePlugin } from '@vendure/payments-plugin/package/braintree';

const config: VendureConfig = {
  plugins: [
    BraintreePlugin.init({
      merchantId: process.env.BRAINTREE_MERCHANT_ID,
      publicKey: process.env.BRAINTREE_PUBLIC_KEY,
      privateKey: process.env.BRAINTREE_PRIVATE_KEY,
      environment: 'sandbox',
    })
  ]
};
```

### Features

- **PayPal Native**: Built-in support for PayPal checkout.
- **Vaulting**: Securely store customer payment methods for future transactions.

Sources: [packages/core/src/service/services/payment.service.ts:200-220]()

## Payment Handler Lifecycle

The following diagram shows the sequence of operations during a payment lifecycle.

```mermaid
sequenceDiagram
    participant Shop as "Shop API (GraphQL)"
    participant PS as "PaymentService"
    participant H as "PaymentMethodHandler (Stripe/Mollie)"
    participant PSP as "External PSP API"
    
    Shop->>PS: addPaymentToOrder(ctx, input)
    PS->>H: createPayment(ctx, order, amount, args, metadata)
    H->>PSP: POST /v1/payments (Authorize)
    PSP-->>H: { id: "txn_123", status: "authorized" }
    H-->>PS: { state: "Authorized", transactionId: "txn_123" }
    PS-->>Shop: Payment (State: Authorized)
    
    Note over Shop, PSP: Order fulfillment triggers settlement
    
    PS->>H: settlePayment(ctx, order, payment, args)
    H->>PSP: POST /v1/payments/txn_123/capture
    PSP-->>H: { status: "succeeded" }
    H-->>PS: { success: true }
    PS-->>Shop: Payment (State: Settled)
```

Sources: [packages/core/src/service/services/payment.service.ts:85-160](), [packages/core/src/api/resolvers/shop/shop-order.resolver.ts:50-75]()

## Webhook Handling

Webhooks are essential for capturing status changes that happen outside the Vendure request cycle (e.g., a customer completing a 3D Secure challenge).

```mermaid
graph LR
    subgraph "External"
        PSP["PSP (Stripe/Mollie)"]
    end
    
    subgraph "Vendure Server"
        Controller["Webhook Controller"]
        Handler["PaymentMethodHandler.webhookHandler"]
        PS["PaymentService"]
    end
    
    PSP -->|"POST /payments/webhook"| Controller
    Controller --> Handler
    Handler -->|"transitionPaymentToState"| PS
    PS -->|"Update DB"| DB[("TypeORM Database")]
```

Sources: [packages/core/src/plugin/plugin-common.module.ts:5-20](), [packages/core/src/service/services/payment.service.ts:170-190]()

## Custom Payment Handler Development

Developers can extend the payment system by creating custom `PaymentMethodHandler` instances.

```typescript
import { PaymentMethodHandler, LanguageCode } from '@vendure/core';

export const myCustomHandler = new PaymentMethodHandler({
    code: 'my-custom-payment',
    description: [{ languageCode: LanguageCode.en, value: 'Custom Payment' }],
    args: {
        apiKey: { type: 'string' },
    },
    createPayment: async (ctx, order, amount, args, metadata) => {
        // Implementation logic
        return {
            amount: order.total,
            state: 'Authorized',
            transactionId: '12345',
        };
    },
    settlePayment: async (ctx, order, payment, args) => {
        return { success: true };
    },
});
```

Sources: [packages/core/src/config/payment/payment-method-handler.ts:15-60](), [packages/core/src/common/language-code.ts:1-10]()

## Testing and Debugging

The `createTestEnvironment` utility from `@vendure/testing` can be used to verify payment flows in E2E tests.

```typescript
import { createTestEnvironment } from '@vendure/testing';

const { server, shopClient } = createTestEnvironment({
    plugins: [StripePlugin.init({ apiKey: 'test_key' })],
});

// Use shopClient to simulate checkout and payment
```

Sources: [packages/testing/README.md:1-6](), [packages/core/src/api/resolvers/shop/shop-order.resolver.ts:100-120]()

---

# Page: Additional Plugins

# Additional Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [packages/admin-ui-plugin/README.md](packages/admin-ui-plugin/README.md)
- [packages/asset-server-plugin/README.md](packages/asset-server-plugin/README.md)
- [packages/email-plugin/README.md](packages/email-plugin/README.md)
- [packages/harden-plugin/README.md](packages/harden-plugin/README.md)
- [packages/harden-plugin/package.json](packages/harden-plugin/package.json)
- [packages/job-queue-plugin/README.md](packages/job-queue-plugin/README.md)
- [packages/testing/README.md](packages/testing/README.md)

</details>



This page documents several specialized plugins provided by Vendure to enhance production security, observability, and developer experience. While the core services handle e-commerce logic, these plugins address infrastructure-level concerns such as API hardening, error tracking, and telemetry.

## HardenPlugin

The `HardenPlugin` is designed for production environments to protect the GraphQL APIs against common attack vectors, such as deeply nested queries or extremely complex requests that could lead to Denial of Service (DoS).

### Implementation and Data Flow

The plugin integrates with the underlying Apollo Server instance used by Vendure. It utilizes the `graphql-query-complexity` library to analyze incoming GraphQL documents before they are executed.

1.  **Complexity Analysis**: It calculates a "complexity score" for every incoming request based on the fields requested.
2.  **Validation**: If the score exceeds the configured threshold, the request is blocked before reaching the resolvers.
3.  **Depth Limiting**: It prevents deeply nested queries (e.g., a product with variants, which have products, which have variants...) that could exhaust server resources.

| Feature | Description | Dependency |
| :--- | :--- | :--- |
| **Query Complexity** | Limits the total "cost" of a GraphQL query. | `graphql-query-complexity` [packages/harden-plugin/package.json:25-25]() |
| **Maximum Depth** | Limits how many levels deep a query can go. | Internal Validation |
| **Production Ready** | Recommended for all live deployments. | N/A |

**Sources:**
*   [packages/harden-plugin/package.json:1-34]()
*   [packages/harden-plugin/README.md:1-8]()

## TelemetryPlugin

The `TelemetryPlugin` provides OpenTelemetry instrumentation for Vendure. It allows developers to export traces and metrics to external observability platforms (like Jaeger, Honeycomb, or Prometheus).

### Key Components

The plugin tracks the lifecycle of requests and internal operations to provide a clear picture of system performance.

*   **Request Tracing**: Instruments the GraphQL API to track the duration of individual resolvers.
*   **Job Queue Monitoring**: Tracks the latency and throughput of background jobs processed via the `JobQueue`.
*   **Database Instrumentation**: Monitors TypeORM queries to identify slow database interactions.

### Data Flow Diagram: Telemetry Instrumentation

This diagram illustrates how the `TelemetryPlugin` wraps core components to collect data.

```mermaid
graph TD
    subgraph "Vendure Core"
        A["GraphQL API"]
        B["JobQueueService"]
        C["TypeORM Connection"]
    end

    subgraph "TelemetryPlugin"
        D["OpenTelemetry Tracer"]
        E["Metric Exporter"]
    end

    A -->|"Span Start/End"| D
    B -->|"Job Latency"| E
    C -->|"Query Spans"| D
    D -->|"Export Traces"| F["External Collector (Jaeger/OTLP)"]
    E -->|"Export Metrics"| G["Monitoring Dashboard"]
```

**Sources:**
*   [CHANGELOG.md:8-8]() (Introduction of anonymous telemetry collection)
*   [CHANGELOG.md:16-16]() (Expansion of telemetry with strategy and feature adoption data)

## Sentry Plugin

The Sentry plugin integrates Vendure with the Sentry error tracking platform. It ensures that any unhandled exceptions in the GraphQL resolvers or background jobs are captured with full context.

### Implementation Details

The plugin sets up a global exception filter and hooks into the Vendure `Logger`.

*   **Error Capture**: Automatically captures `InternalServerError` and unexpected exceptions.
*   **Context Enrichment**: Includes the `RequestContext` (excluding sensitive data) in the Sentry event, allowing developers to see which `Channel`, `User`, or `Session` triggered the error.
*   **Breadcrumbs**: Logs Vendure system events as Sentry breadcrumbs to help reconstruct the steps leading to a failure.

## GraphiQL Plugin

The GraphiQL plugin provides an interactive, in-browser IDE for exploring the Vendure Admin and Shop APIs. It is typically enabled only in development environments.

### Features

*   **Schema Documentation**: Automatically displays the generated GraphQL schema, including custom fields added by other plugins.
*   **Query Autocompletion**: Provides real-time suggestions for fields, arguments, and types.
*   **Header Support**: Allows developers to easily set `Authorization` or `vendure-token` headers for testing authenticated requests.

### Relationship to Core Schema

The GraphiQL plugin waits for the `ApiModule` to complete the 13-step schema generation pipeline before mounting the IDE, ensuring that all plugin-contributed types are visible.

**Sources:**
*   [CHANGELOG.md:17-17]() (Use of `BootstrappedEvent` to signal readiness for external tools)

## Summary of Additional Plugins

| Plugin | Package Name | Primary Purpose |
| :--- | :--- | :--- |
| **Harden** | `@vendure/harden-plugin` | Security: Prevents DoS via query complexity/depth limits. |
| **Telemetry** | Internal/Core | Observability: OpenTelemetry tracing and metrics. |
| **Sentry** | `@vendure/sentry-plugin` | Monitoring: Error tracking and exception reporting. |
| **GraphiQL** | Internal/Core | DX: Interactive API exploration and testing. |

**Sources:**
*   [packages/harden-plugin/package.json:2-3]()
*   [CHANGELOG.md:8-16]()

---

# Page: Admin UI

# Admin UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/admin-ui/i18n-coverage.json](packages/admin-ui/i18n-coverage.json)
- [packages/admin-ui/src/lib/core/src/common/component-registry-types.ts](packages/admin-ui/src/lib/core/src/common/component-registry-types.ts)
- [packages/admin-ui/src/lib/core/src/data/utils/get-server-location.ts](packages/admin-ui/src/lib/core/src/data/utils/get-server-location.ts)
- [packages/admin-ui/src/lib/core/src/providers/health-check/health-check.service.ts](packages/admin-ui/src/lib/core/src/providers/health-check/health-check.service.ts)
- [packages/admin-ui/src/lib/core/src/public_api.ts](packages/admin-ui/src/lib/core/src/public_api.ts)
- [packages/admin-ui/src/lib/core/src/shared/dynamic-form-inputs/code-editor-form-input/json-editor-form-input.component.html](packages/admin-ui/src/lib/core/src/shared/dynamic-form-inputs/code-editor-form-input/json-editor-form-input.component.html)
- [packages/admin-ui/src/lib/core/src/shared/dynamic-form-inputs/code-editor-form-input/json-editor-form-input.component.scss](packages/admin-ui/src/lib/core/src/shared/dynamic-form-inputs/code-editor-form-input/json-editor-form-input.component.scss)
- [packages/admin-ui/src/lib/core/src/shared/shared.module.ts](packages/admin-ui/src/lib/core/src/shared/shared.module.ts)
- [packages/admin-ui/src/lib/customer/src/customer.module.ts](packages/admin-ui/src/lib/customer/src/customer.module.ts)
- [packages/admin-ui/src/lib/marketing/src/marketing.module.ts](packages/admin-ui/src/lib/marketing/src/marketing.module.ts)
- [packages/admin-ui/src/lib/order/src/common/modify-order-types.ts](packages/admin-ui/src/lib/order/src/common/modify-order-types.ts)
- [packages/admin-ui/src/lib/order/src/components/order-editor/order-editor.component.html](packages/admin-ui/src/lib/order/src/components/order-editor/order-editor.component.html)
- [packages/admin-ui/src/lib/order/src/components/order-editor/order-editor.component.scss](packages/admin-ui/src/lib/order/src/components/order-editor/order-editor.component.scss)
- [packages/admin-ui/src/lib/order/src/components/order-editor/order-editor.component.ts](packages/admin-ui/src/lib/order/src/components/order-editor/order-editor.component.ts)
- [packages/admin-ui/src/lib/order/src/components/order-edits-preview-dialog/order-edits-preview-dialog.component.html](packages/admin-ui/src/lib/order/src/components/order-edits-preview-dialog/order-edits-preview-dialog.component.html)
- [packages/admin-ui/src/lib/order/src/components/order-edits-preview-dialog/order-edits-preview-dialog.component.scss](packages/admin-ui/src/lib/order/src/components/order-edits-preview-dialog/order-edits-preview-dialog.component.scss)
- [packages/admin-ui/src/lib/order/src/components/order-edits-preview-dialog/order-edits-preview-dialog.component.ts](packages/admin-ui/src/lib/order/src/components/order-edits-preview-dialog/order-edits-preview-dialog.component.ts)
- [packages/admin-ui/src/lib/order/src/components/order-modification-summary/order-modification-summary.component.css](packages/admin-ui/src/lib/order/src/components/order-modification-summary/order-modification-summary.component.css)
- [packages/admin-ui/src/lib/order/src/components/order-modification-summary/order-modification-summary.component.html](packages/admin-ui/src/lib/order/src/components/order-modification-summary/order-modification-summary.component.html)
- [packages/admin-ui/src/lib/order/src/components/order-modification-summary/order-modification-summary.component.ts](packages/admin-ui/src/lib/order/src/components/order-modification-summary/order-modification-summary.component.ts)
- [packages/admin-ui/src/lib/order/src/components/order-state-select-dialog/order-state-select-dialog.component.html](packages/admin-ui/src/lib/order/src/components/order-state-select-dialog/order-state-select-dialog.component.html)
- [packages/admin-ui/src/lib/order/src/components/payment-for-refund-selector/payment-for-refund-selector.component.scss](packages/admin-ui/src/lib/order/src/components/payment-for-refund-selector/payment-for-refund-selector.component.scss)
- [packages/admin-ui/src/lib/order/src/order.module.ts](packages/admin-ui/src/lib/order/src/order.module.ts)
- [packages/admin-ui/src/lib/order/src/order.routes.ts](packages/admin-ui/src/lib/order/src/order.routes.ts)
- [packages/admin-ui/src/lib/order/src/public_api.ts](packages/admin-ui/src/lib/order/src/public_api.ts)
- [packages/admin-ui/src/lib/settings/src/components/test-order-builder/test-order-builder.component.scss](packages/admin-ui/src/lib/settings/src/components/test-order-builder/test-order-builder.component.scss)
- [packages/admin-ui/src/lib/settings/src/public_api.ts](packages/admin-ui/src/lib/settings/src/public_api.ts)
- [packages/admin-ui/src/lib/settings/src/settings.module.ts](packages/admin-ui/src/lib/settings/src/settings.module.ts)
- [packages/admin-ui/src/lib/settings/src/settings.routes.ts](packages/admin-ui/src/lib/settings/src/settings.routes.ts)
- [packages/admin-ui/src/lib/static/i18n-messages/cs.json](packages/admin-ui/src/lib/static/i18n-messages/cs.json)
- [packages/admin-ui/src/lib/static/i18n-messages/de.json](packages/admin-ui/src/lib/static/i18n-messages/de.json)
- [packages/admin-ui/src/lib/static/i18n-messages/en.json](packages/admin-ui/src/lib/static/i18n-messages/en.json)
- [packages/admin-ui/src/lib/static/i18n-messages/es.json](packages/admin-ui/src/lib/static/i18n-messages/es.json)
- [packages/admin-ui/src/lib/static/i18n-messages/fr.json](packages/admin-ui/src/lib/static/i18n-messages/fr.json)
- [packages/admin-ui/src/lib/static/i18n-messages/pl.json](packages/admin-ui/src/lib/static/i18n-messages/pl.json)
- [packages/admin-ui/src/lib/static/i18n-messages/pt_BR.json](packages/admin-ui/src/lib/static/i18n-messages/pt_BR.json)
- [packages/admin-ui/src/lib/static/i18n-messages/ru.json](packages/admin-ui/src/lib/static/i18n-messages/ru.json)
- [packages/admin-ui/src/lib/static/i18n-messages/uk.json](packages/admin-ui/src/lib/static/i18n-messages/uk.json)
- [packages/admin-ui/src/lib/static/i18n-messages/zh_Hans.json](packages/admin-ui/src/lib/static/i18n-messages/zh_Hans.json)
- [packages/admin-ui/src/lib/static/i18n-messages/zh_Hant.json](packages/admin-ui/src/lib/static/i18n-messages/zh_Hant.json)
- [packages/admin-ui/src/lib/system/src/system.module.ts](packages/admin-ui/src/lib/system/src/system.module.ts)
- [packages/admin-ui/src/lib/system/src/system.routes.ts](packages/admin-ui/src/lib/system/src/system.routes.ts)

</details>



This document covers the administrative user interfaces for managing Vendure. Vendure provides two admin interfaces: a legacy Angular-based Admin UI and a modern React-based Dashboard. Both interfaces communicate with the backend via the Admin GraphQL API (documented in [Admin API](#3.2)) and are served by the `@vendure/admin-ui-plugin`.

For information about extending these UIs with custom functionality, see [UI Devkit](#6.3). For backend configuration that affects the admin interfaces, see [Configuration System](#2.1).

---

## Architecture Overview

Vendure supports two parallel admin interface implementations that can be used independently or together. Both are served through a unified plugin system and communicate with the same GraphQL backend.

### Admin UI System Architecture

```mermaid
graph TB
    subgraph "Admin Interfaces"
        LegacyUI["@vendure/admin-ui<br/>(Angular 19)"]
        ModernUI["@vendure/dashboard<br/>(React 19)"]
    end
    
    subgraph "Serving Layer"
        Plugin["@vendure/admin-ui-plugin<br/>AdminUiPlugin"]
        Express["Express Static Server"]
        RateLimit["express-rate-limit"]
    end
    
    subgraph "Extension System"
        UIDevkit["@vendure/ui-devkit<br/>Compiler & Runtime"]
        ExtensionAPI["Extension API<br/>routes, nav, forms"]
    end
    
    subgraph "Backend"
        AdminAPI["Admin GraphQL API<br/>Port 3000"]
        CoreServer["@vendure/core"]
    end
    
    LegacyUI -->|"ng build"| AngularDist["dist/<br/>Compiled App"]
    ModernUI -->|"vite build"| ReactDist["dist/<br/>Compiled App"]
    
    AngularDist --> Plugin
    ReactDist --> Plugin
    
    Plugin --> Express
    Express --> RateLimit
    
    UIDevkit --> LegacyUI
    UIDevkit --> ModernUI
    ExtensionAPI --> UIDevkit
    
    Express -->|"HTTP Requests"| AdminAPI
    AdminAPI --> CoreServer
    
    LegacyUI -.->|"Apollo Client"| AdminAPI
    ModernUI -.->|"gql.tada + fetch"| AdminAPI
```

**Sources:** [packages/admin-ui/package.json:1-122](), [packages/admin-ui-plugin/package.json:1-40](), [packages/ui-devkit/package.json:1-64]()

---

## Legacy Admin UI (Angular)

The legacy admin interface is built with Angular 19 and the Clarity Design System. It resides in `packages/admin-ui`.

### Technology Stack

| Component | Technology | Version |
|-----------|-----------|---------|
| Framework | Angular | 19.2.4 |
| UI Library | Clarity Design System | @clr/angular 17.3.1 |
| GraphQL Client | Apollo Angular | 10.0.3 |
| State Management | RxJS | 7.8.1 |
| Forms | Angular Forms | 19.2.4 |
| i18n | ngx-translate | 16.0.4 |
| Rich Text | ProseMirror | 1.4.3 |
| Build Tool | Angular CLI | 19.2.5 |

**Sources:** [packages/admin-ui/package.json:35-83]()

### Build Process

The admin UI has two build targets:

1. **Application Build** (`build:app`): Compiles the standalone Angular application for development/testing.
2. **Library Build** (`build`): Compiles as an Angular library for distribution via npm.

```mermaid
graph LR
    Source["src/<br/>TypeScript + Templates"]
    VersionScript["scripts/set-version.js"]
    BuildAPI["scripts/build-public-api.js"]
    NGBuild["ng build vendure-admin-lib"]
    CompileStyles["scripts/compile-styles.js"]
    PackageOutput["package/<br/>npm distribution"]
    
    Source --> VersionScript
    VersionScript --> BuildAPI
    BuildAPI --> NGBuild
    NGBuild --> CompileStyles
    CompileStyles --> PackageOutput
    
    PackageOutput -->|"exports"| ESM2022["esm2022/<br/>vendure-admin-ui.mjs"]
    PackageOutput -->|"exports"| FESM2022["fesm2022/<br/>vendure-admin-ui.mjs"]
    PackageOutput -->|"types"| TypeDefs["index.d.ts"]
```

The build process is orchestrated via npm scripts:
- `build:app`: [packages/admin-ui/package.json:12]()
- `build`: [packages/admin-ui/package.json:13]()

**Sources:** [packages/admin-ui/package.json:9-18](), [packages/admin-ui/package.json:27-33]()

### Directory Structure

The core functionality is organized into feature modules under `packages/admin-ui/src/lib/`.

| Path | Purpose |
|------|---------|
| `core/` | Core module, services, and navigation builders [packages/admin-ui/src/lib/core/src/public_api.ts:1-130]() |
| `catalog/` | Product, Variant, and Collection management |
| `customer/` | Customer and Customer Group management |
| `order/` | Order processing and modification [packages/admin-ui/src/lib/order/src/order.module.ts:1-10]() |
| `marketing/` | Promotions and Facet management |
| `settings/` | Global settings, Channels, and Shipping [packages/admin-ui/src/lib/settings/src/settings.module.ts:1-10]() |
| `static/i18n-messages/` | Translation files for 25 languages |

**Sources:** [packages/admin-ui/src/lib/core/src/public_api.ts:1-130](), [packages/admin-ui/src/lib/order/src/order.module.ts:1-10](), [packages/admin-ui/src/lib/settings/src/settings.module.ts:1-10]()

### Internationalization System

The Admin UI supports 23+ languages with high coverage. The i18n system uses `ngx-translate` with ICU MessageFormat for pluralization and variables.

#### Translation Coverage

As of the latest commit, the system tracks translation status for 23 locales.

| Language | Code | Tokens | Coverage |
|----------|------|--------|----------|
| English | en | 797 | 100% |
| Spanish | es | 797 | 100% |
| German | de | 797 | 100% |
| French | fr | 797 | 100% |
| Chinese (Simplified) | zh_Hans | 797 | 100% |
| Russian | ru | 797 | 100% |
| Polish | pl | 797 | 100% |
| Czech | cs | 797 | 100% |

**Sources:** [packages/admin-ui/i18n-coverage.json:1-121]()

#### Translation File Structure
Translations are stored in JSON files using a nested structure corresponding to UI sections (e.g., `admin`, `asset`, `catalog`, `common`).

```json
{
  "asset": {
    "add-asset": "Add asset",
    "notify-create-assets-success": "Created {count, plural, one {new Asset} other {{count} new Assets}}"
  },
  "catalog": {
    "assign-to-named-channel": "Assign to { channelCode }"
  }
}
```

**Sources:** [packages/admin-ui/src/lib/static/i18n-messages/en.json:5-12](), [packages/admin-ui/src/lib/static/i18n-messages/en.json:72]()

---

## Modern Dashboard (React)

The modern dashboard is a React 19 application built with Radix UI and Tailwind CSS. It is designed for high performance and modern developer experience.

For details, see [Modern Dashboard (React)](#6.2).

### Technology Stack Highlights
- **Framework**: React 19
- **Data Fetching**: Tanstack Query for robust server-state management.
- **Routing**: Tanstack Router for type-safe navigation.
- **Type Safety**: `gql.tada` for zero-codegen, type-safe GraphQL queries.

---

## UI Devkit

The UI Devkit is the library used to build and customize the Vendure admin interfaces. It provides the `compileUiExtensions` function which orchestrates the build of the Angular or React applications along with any custom extensions.

For details, see [UI Devkit](#6.3).

### Extension Points
Extension authors can register several types of UI enhancements:
- **Custom Detail Components**: Replace or extend entity edit screens [packages/admin-ui/src/lib/core/src/public_api.ts:102-103]().
- **Nav Menu Items**: Add links to the sidebar [packages/admin-ui/src/lib/core/src/public_api.ts:80]().
- **Bulk Actions**: Add operations to data table selections [packages/admin-ui/src/lib/core/src/public_api.ts:85]().
- **Dashboard Widgets**: Add custom cards to the overview screen [packages/admin-ui/src/lib/core/src/public_api.ts:87]().

**Sources:** [packages/admin-ui/src/lib/core/src/public_api.ts:78-93]()

---

## Admin UI Plugin

The `@vendure/admin-ui-plugin` is the bridge between the backend and the frontend applications. It is responsible for:
1. Serving the static files for the Admin UI and Dashboard.
2. Proxying requests to the Admin API.
3. Orchestrating the compilation of UI extensions during the build process.

### Admin UI Plugin Code Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        serving["Static File Serving"]
        extensions["UI Extensions"]
        auth["Authentication Guard"]
    end

    subgraph "Code Entity Space"
        Plugin["AdminUiPlugin"]
        CompileFn["compileUiExtensions()"]
        AuthGuard["AuthGuard"]
        DataService["DataService"]
    end

    serving --- Plugin
    extensions --- CompileFn
    auth --- AuthGuard
    DataService --- AdminAPI["Admin API Fetching"]
```

**Sources:** [packages/admin-ui/src/lib/core/src/public_api.ts:114](), [packages/admin-ui/src/lib/core/src/public_api.ts:62]()

---

# Page: Legacy Admin UI (Angular)

# Legacy Admin UI (Angular)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.prettierignore](.prettierignore)
- [packages/admin-ui-plugin/build.ts](packages/admin-ui-plugin/build.ts)
- [packages/admin-ui/.gitignore](packages/admin-ui/.gitignore)
- [packages/admin-ui/angular.json](packages/admin-ui/angular.json)
- [packages/admin-ui/src/app/app.routes.ts](packages/admin-ui/src/app/app.routes.ts)
- [packages/admin-ui/src/lib/core/src/common/component-registry-types.ts](packages/admin-ui/src/lib/core/src/common/component-registry-types.ts)
- [packages/admin-ui/src/lib/core/src/components/app-shell/app-shell.component.html](packages/admin-ui/src/lib/core/src/components/app-shell/app-shell.component.html)
- [packages/admin-ui/src/lib/core/src/components/app-shell/app-shell.component.scss](packages/admin-ui/src/lib/core/src/components/app-shell/app-shell.component.scss)
- [packages/admin-ui/src/lib/core/src/components/channel-switcher/channel-switcher.component.html](packages/admin-ui/src/lib/core/src/components/channel-switcher/channel-switcher.component.html)
- [packages/admin-ui/src/lib/core/src/components/channel-switcher/channel-switcher.component.scss](packages/admin-ui/src/lib/core/src/components/channel-switcher/channel-switcher.component.scss)
- [packages/admin-ui/src/lib/core/src/components/main-nav/main-nav.component.html](packages/admin-ui/src/lib/core/src/components/main-nav/main-nav.component.html)
- [packages/admin-ui/src/lib/core/src/components/main-nav/main-nav.component.scss](packages/admin-ui/src/lib/core/src/components/main-nav/main-nav.component.scss)
- [packages/admin-ui/src/lib/core/src/components/main-nav/main-nav.component.ts](packages/admin-ui/src/lib/core/src/components/main-nav/main-nav.component.ts)
- [packages/admin-ui/src/lib/core/src/data/utils/get-server-location.ts](packages/admin-ui/src/lib/core/src/data/utils/get-server-location.ts)
- [packages/admin-ui/src/lib/core/src/providers/health-check/health-check.service.ts](packages/admin-ui/src/lib/core/src/providers/health-check/health-check.service.ts)
- [packages/admin-ui/src/lib/core/src/public_api.ts](packages/admin-ui/src/lib/core/src/public_api.ts)
- [packages/admin-ui/src/lib/core/src/shared/components/page-header-tabs/page-header-tabs.component.scss](packages/admin-ui/src/lib/core/src/shared/components/page-header-tabs/page-header-tabs.component.scss)
- [packages/admin-ui/src/lib/core/src/shared/components/page-header/page-header.component.html](packages/admin-ui/src/lib/core/src/shared/components/page-header/page-header.component.html)
- [packages/admin-ui/src/lib/core/src/shared/components/page-header/page-header.component.scss](packages/admin-ui/src/lib/core/src/shared/components/page-header/page-header.component.scss)
- [packages/admin-ui/src/lib/core/src/shared/directives/if-permissions.directive.spec.ts](packages/admin-ui/src/lib/core/src/shared/directives/if-permissions.directive.spec.ts)
- [packages/admin-ui/src/lib/core/src/shared/directives/if-permissions.directive.ts](packages/admin-ui/src/lib/core/src/shared/directives/if-permissions.directive.ts)
- [packages/admin-ui/src/lib/core/src/shared/dynamic-form-inputs/code-editor-form-input/json-editor-form-input.component.html](packages/admin-ui/src/lib/core/src/shared/dynamic-form-inputs/code-editor-form-input/json-editor-form-input.component.html)
- [packages/admin-ui/src/lib/core/src/shared/dynamic-form-inputs/code-editor-form-input/json-editor-form-input.component.scss](packages/admin-ui/src/lib/core/src/shared/dynamic-form-inputs/code-editor-form-input/json-editor-form-input.component.scss)
- [packages/admin-ui/src/lib/core/src/shared/pipes/has-permission.pipe.ts](packages/admin-ui/src/lib/core/src/shared/pipes/has-permission.pipe.ts)
- [packages/admin-ui/src/lib/core/src/shared/shared.module.ts](packages/admin-ui/src/lib/core/src/shared/shared.module.ts)
- [packages/admin-ui/src/lib/customer/src/customer.module.ts](packages/admin-ui/src/lib/customer/src/customer.module.ts)
- [packages/admin-ui/src/lib/login/src/components/login/login.component.html](packages/admin-ui/src/lib/login/src/components/login/login.component.html)
- [packages/admin-ui/src/lib/login/src/components/login/login.component.scss](packages/admin-ui/src/lib/login/src/components/login/login.component.scss)
- [packages/admin-ui/src/lib/login/src/components/login/login.component.ts](packages/admin-ui/src/lib/login/src/components/login/login.component.ts)
- [packages/admin-ui/src/lib/marketing/src/marketing.module.ts](packages/admin-ui/src/lib/marketing/src/marketing.module.ts)
- [packages/admin-ui/src/lib/order/src/common/modify-order-types.ts](packages/admin-ui/src/lib/order/src/common/modify-order-types.ts)
- [packages/admin-ui/src/lib/order/src/components/order-editor/order-editor.component.html](packages/admin-ui/src/lib/order/src/components/order-editor/order-editor.component.html)
- [packages/admin-ui/src/lib/order/src/components/order-editor/order-editor.component.scss](packages/admin-ui/src/lib/order/src/components/order-editor/order-editor.component.scss)
- [packages/admin-ui/src/lib/order/src/components/order-editor/order-editor.component.ts](packages/admin-ui/src/lib/order/src/components/order-editor/order-editor.component.ts)
- [packages/admin-ui/src/lib/order/src/components/order-edits-preview-dialog/order-edits-preview-dialog.component.html](packages/admin-ui/src/lib/order/src/components/order-edits-preview-dialog/order-edits-preview-dialog.component.html)
- [packages/admin-ui/src/lib/order/src/components/order-edits-preview-dialog/order-edits-preview-dialog.component.scss](packages/admin-ui/src/lib/order/src/components/order-edits-preview-dialog/order-edits-preview-dialog.component.scss)
- [packages/admin-ui/src/lib/order/src/components/order-edits-preview-dialog/order-edits-preview-dialog.component.ts](packages/admin-ui/src/lib/order/src/components/order-edits-preview-dialog/order-edits-preview-dialog.component.ts)
- [packages/admin-ui/src/lib/order/src/components/order-modification-summary/order-modification-summary.component.css](packages/admin-ui/src/lib/order/src/components/order-modification-summary/order-modification-summary.component.css)
- [packages/admin-ui/src/lib/order/src/components/order-modification-summary/order-modification-summary.component.html](packages/admin-ui/src/lib/order/src/components/order-modification-summary/order-modification-summary.component.html)
- [packages/admin-ui/src/lib/order/src/components/order-modification-summary/order-modification-summary.component.ts](packages/admin-ui/src/lib/order/src/components/order-modification-summary/order-modification-summary.component.ts)
- [packages/admin-ui/src/lib/order/src/components/order-state-select-dialog/order-state-select-dialog.component.html](packages/admin-ui/src/lib/order/src/components/order-state-select-dialog/order-state-select-dialog.component.html)
- [packages/admin-ui/src/lib/order/src/components/payment-for-refund-selector/payment-for-refund-selector.component.scss](packages/admin-ui/src/lib/order/src/components/payment-for-refund-selector/payment-for-refund-selector.component.scss)
- [packages/admin-ui/src/lib/order/src/order.module.ts](packages/admin-ui/src/lib/order/src/order.module.ts)
- [packages/admin-ui/src/lib/order/src/order.routes.ts](packages/admin-ui/src/lib/order/src/order.routes.ts)
- [packages/admin-ui/src/lib/order/src/public_api.ts](packages/admin-ui/src/lib/order/src/public_api.ts)
- [packages/admin-ui/src/lib/settings/src/components/test-order-builder/test-order-builder.component.scss](packages/admin-ui/src/lib/settings/src/components/test-order-builder/test-order-builder.component.scss)
- [packages/admin-ui/src/lib/settings/src/public_api.ts](packages/admin-ui/src/lib/settings/src/public_api.ts)
- [packages/admin-ui/src/lib/settings/src/settings.module.ts](packages/admin-ui/src/lib/settings/src/settings.module.ts)
- [packages/admin-ui/src/lib/settings/src/settings.routes.ts](packages/admin-ui/src/lib/settings/src/settings.routes.ts)
- [packages/admin-ui/src/lib/static/assets/logo-login.webp](packages/admin-ui/src/lib/static/assets/logo-login.webp)
- [packages/admin-ui/src/lib/static/assets/logo-top.webp](packages/admin-ui/src/lib/static/assets/logo-top.webp)
- [packages/admin-ui/src/lib/static/styles/global/_overrides.scss](packages/admin-ui/src/lib/static/styles/global/_overrides.scss)
- [packages/admin-ui/src/lib/static/styles/theme/dark.scss](packages/admin-ui/src/lib/static/styles/theme/dark.scss)
- [packages/admin-ui/src/lib/static/styles/theme/default.scss](packages/admin-ui/src/lib/static/styles/theme/default.scss)
- [packages/admin-ui/src/lib/system/src/system.module.ts](packages/admin-ui/src/lib/system/src/system.module.ts)
- [packages/admin-ui/src/lib/system/src/system.routes.ts](packages/admin-ui/src/lib/system/src/system.routes.ts)
- [packages/admin-ui/src/tsconfig.app.json](packages/admin-ui/src/tsconfig.app.json)
- [packages/dashboard/src/app/routeTree.gen.ts](packages/dashboard/src/app/routeTree.gen.ts)

</details>



This document covers the Angular 19-based administrative interface for Vendure, which provides a full-featured UI for managing products, orders, customers, and settings. For information about the modern React-based admin interface, see [Modern Dashboard (React)](#6.2). For extending either UI with custom functionality, see [UI Devkit](#6.3).

## Purpose and Scope

The Legacy Admin UI is a single-page application built with Angular 19 and the Clarity Design System. It communicates with the Vendure backend via the Admin GraphQL API and is served to administrators through the `@vendure/admin-ui-plugin`. Despite being labeled "legacy," this UI is production-ready, feature-complete, and continues to receive updates alongside the modern Dashboard.

**Sources:** [packages/admin-ui/package.json:1-122](), [packages/admin-ui/angular.json:5-154]()

## Architecture Overview

The Admin UI follows Angular's component-based architecture with a clear separation between the application build and the library build that can be extended by plugins.

```mermaid
graph TB
    subgraph "Admin UI Package Structure"
        AppSource["src/app/<br/>Application Source"]
        LibSource["src/lib/<br/>Library Source"]
        I18nFiles["src/lib/static/i18n-messages/<br/>Translation Files<br/>(25 languages)"]
        PublicAPI["src/lib/core/src/public_api.ts<br/>Library Exports"]
    end
    
    subgraph "Build Process"
        AngularCLI["Angular CLI<br/>@angular-devkit/build-angular:application"]
        NgPackagr["ng-packagr<br/>Library Builder"]
        
        AppSource --> AngularCLI
        LibSource --> NgPackagr
        I18nFiles --> NgPackagr
        PublicAPI --> NgPackagr
    end
    
    subgraph "Build Outputs"
        AppDist["dist/vendure-admin/<br/>Compiled App"]
        LibPackage["package/<br/>npm Package<br/>vendure-admin-lib"]
        
        AngularCLI --> AppDist
        NgPackagr --> LibPackage
    end
    
    subgraph "Serving Layer"
        AdminUIPlugin["@vendure/admin-ui-plugin<br/>Express Static Server"]
        ExtensionCompiler["@vendure/ui-devkit/compiler<br/>Extension Compilation"]
        
        AppDist --> AdminUIPlugin
        LibPackage --> ExtensionCompiler
        ExtensionCompiler --> AdminUIPlugin
    end
    
    subgraph "Backend Integration"
        AdminAPI["Admin GraphQL API<br/>Port 3000"]
        DataService["DataService<br/>Apollo-based Data Layer"]
        
        AdminUIPlugin -->|serves| DataService
        DataService -->|queries| AdminAPI
    end
```

**Sources:** [packages/admin-ui/angular.json:17-174](), [packages/admin-ui/src/lib/core/src/public_api.ts:1-130](), [packages/admin-ui/src/lib/core/src/data/providers/data.service.ts:1-50]()

## Technology Stack

The Admin UI is built with the following core technologies:

| Technology | Version | Purpose |
|-----------|---------|---------|
| Angular | 19.x | Core framework [packages/admin-ui/package.json:35]() |
| @clr/angular | 17.x | Clarity Design System components [packages/admin-ui/package.json:47]() |
| @apollo/client | 3.x | GraphQL client [packages/admin-ui/package.json:45]() |
| @ngx-translate/core| 16.x | Internationalization runtime [packages/admin-ui/package.json:67]() |
| ProseMirror | 1.x | Rich text editor [packages/admin-ui/package.json:68]() |
| RxJS | 7.x | Reactive programming [packages/admin-ui/package.json:79]() |

**Sources:** [packages/admin-ui/package.json:35-83]()

## UI Components and Layout

The interface is structured around an `AppShellComponent` which manages the primary navigation and layout.

### Shell Architecture

```mermaid
graph TD
    AppShell["AppShellComponent<br/>(Main Layout)"]
    MainNav["MainNavComponent<br/>(Left Sidebar)"]
    TopBar["Top Bar<br/>(Breadcrumbs & User Menu)"]
    ContentArea["Content Area<br/>(Router Outlet)"]
    ChannelSwitcher["ChannelSwitcherComponent"]
    UserMenu["UserMenuComponent"]

    AppShell --> MainNav
    AppShell --> TopBar
    AppShell --> ContentArea
    MainNav --> ChannelSwitcher
    TopBar --> UserMenu
```

The `AppShellComponent` provides the global structure, including the `left-nav` and the main `surface` where content is rendered via the Angular `router-outlet`.

**Sources:** [packages/admin-ui/src/lib/core/src/components/app-shell/app-shell.component.html:1-82](), [packages/admin-ui/src/lib/core/src/components/app-shell/app-shell.component.scss:1-157]()

### Shared UI Library

The `SharedModule` exports a vast array of common components used across all feature modules, including:
- **Data Display**: `DataTable2Component`, `AssetGalleryComponent`, `OrderStateLabelComponent`.
- **Form Inputs**: `CurrencyInputComponent`, `RichTextEditorComponent`, `CustomFieldControlComponent`.
- **Layout**: `PageBlockComponent`, `CardComponent`, `ActionBarComponent`.

**Sources:** [packages/admin-ui/src/lib/core/src/shared/shared.module.ts:18-100]()

## Data Management

Data fetching is centralized in the `DataService`, which provides typed access to the Admin GraphQL API.

### Entity Detail Pattern

Most detail views (e.g., Order, Product) extend `TypedBaseDetailComponent`. For example, the `OrderEditorComponent` manages complex order modifications by extending this base and utilizing `OrderTransitionService`.

**Sources:** [packages/admin-ui/src/lib/order/src/components/order-editor/order-editor.component.ts:54-130]()

## Internationalization System

The Admin UI supports 25 languages with comprehensive translation coverage managed through a structured i18n system. For details, see [Internationalization](#6.1.1).

**Sources:** [packages/admin-ui/i18n-coverage.json:1-116]()

## Theming

The UI supports both Light and Dark modes, implemented using CSS custom properties (variables) that override Clarity defaults.

- **Default (Light) Theme**: Defined in `default.scss`.
- **Dark Theme**: Defined in `dark.scss`, triggered by the `[data-theme="dark"]` attribute.

**Sources:** [packages/admin-ui/src/lib/static/styles/theme/default.scss:1-180](), [packages/admin-ui/src/lib/static/styles/theme/dark.scss:1-163]()

## Build System

The Admin UI uses a dual-build approach:
1. **Application Build (`vendure-admin`)**: Uses `@angular-devkit/build-angular:application` to produce the final SPA.
2. **Library Build (`vendure-admin-lib`)**: Uses `ng-packagr` to generate a distributable package for extension development.

**Sources:** [packages/admin-ui/angular.json:17-174]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/guides/extending-the-admin-ui/alerts/alerts-01.webp](docs/docs/guides/extending-the-admin-ui/alerts/alerts-01.webp)
- [packages/admin-ui-plugin/src/constants.ts](packages/admin-ui-plugin/src/constants.ts)
- [packages/admin-ui/i18n-coverage.json](packages/admin-ui/i18n-coverage.json)
- [packages/admin-ui/src/lib/core/src/components/app-shell/app-shell.component.ts](packages/admin-ui/src/lib/core/src/components/app-shell/app-shell.component.ts)
- [packages/admin-ui/src/lib/core/src/components/ui-language-switcher-dialog/ui-language-switcher-dialog.component.html](packages/admin-ui/src/lib/core/src/components/ui-language-switcher-dialog/ui-language-switcher-dialog.component.html)
- [packages/admin-ui/src/lib/core/src/components/ui-language-switcher-dialog/ui-language-switcher-dialog.component.ts](packages/admin-ui/src/lib/core/src/components/ui-language-switcher-dialog/ui-language-switcher-dialog.component.ts)
- [packages/admin-ui/src/lib/core/src/core.module.ts](packages/admin-ui/src/lib/core/src/core.module.ts)
- [packages/admin-ui/src/lib/core/src/data/server-config.ts](packages/admin-ui/src/lib/core/src/data/server-config.ts)
- [packages/admin-ui/src/lib/core/src/extension/register-alert.ts](packages/admin-ui/src/lib/core/src/extension/register-alert.ts)
- [packages/admin-ui/src/lib/core/src/providers/alerts/alerts.service.ts](packages/admin-ui/src/lib/core/src/providers/alerts/alerts.service.ts)
- [packages/admin-ui/src/lib/core/src/providers/auth/auth.service.ts](packages/admin-ui/src/lib/core/src/providers/auth/auth.service.ts)
- [packages/admin-ui/src/lib/core/src/providers/channel/channel.service.ts](packages/admin-ui/src/lib/core/src/providers/channel/channel.service.ts)
- [packages/admin-ui/src/lib/core/src/providers/i18n/custom-message-format-compiler.ts](packages/admin-ui/src/lib/core/src/providers/i18n/custom-message-format-compiler.ts)
- [packages/admin-ui/src/lib/core/src/providers/i18n/i18n.service.mock.ts](packages/admin-ui/src/lib/core/src/providers/i18n/i18n.service.mock.ts)
- [packages/admin-ui/src/lib/core/src/providers/i18n/i18n.service.ts](packages/admin-ui/src/lib/core/src/providers/i18n/i18n.service.ts)
- [packages/admin-ui/src/lib/core/src/providers/permissions/permissions.service.ts](packages/admin-ui/src/lib/core/src/providers/permissions/permissions.service.ts)
- [packages/admin-ui/src/lib/static/i18n-messages/cs.json](packages/admin-ui/src/lib/static/i18n-messages/cs.json)
- [packages/admin-ui/src/lib/static/i18n-messages/de.json](packages/admin-ui/src/lib/static/i18n-messages/de.json)
- [packages/admin-ui/src/lib/static/i18n-messages/en.json](packages/admin-ui/src/lib/static/i18n-messages/en.json)
- [packages/admin-ui/src/lib/static/i18n-messages/es.json](packages/admin-ui/src/lib/static/i18n-messages/es.json)
- [packages/admin-ui/src/lib/static/i18n-messages/fr.json](packages/admin-ui/src/lib/static/i18n-messages/fr.json)
- [packages/admin-ui/src/lib/static/i18n-messages/ja.json](packages/admin-ui/src/lib/static/i18n-messages/ja.json)
- [packages/admin-ui/src/lib/static/i18n-messages/pl.json](packages/admin-ui/src/lib/static/i18n-messages/pl.json)
- [packages/admin-ui/src/lib/static/i18n-messages/pt_BR.json](packages/admin-ui/src/lib/static/i18n-messages/pt_BR.json)
- [packages/admin-ui/src/lib/static/i18n-messages/ru.json](packages/admin-ui/src/lib/static/i18n-messages/ru.json)
- [packages/admin-ui/src/lib/static/i18n-messages/sw.json](packages/admin-ui/src/lib/static/i18n-messages/sw.json)
- [packages/admin-ui/src/lib/static/i18n-messages/tr.json](packages/admin-ui/src/lib/static/i18n-messages/tr.json)
- [packages/admin-ui/src/lib/static/i18n-messages/uk.json](packages/admin-ui/src/lib/static/i18n-messages/uk.json)
- [packages/admin-ui/src/lib/static/i18n-messages/zh_Hans.json](packages/admin-ui/src/lib/static/i18n-messages/zh_Hans.json)
- [packages/admin-ui/src/lib/static/i18n-messages/zh_Hant.json](packages/admin-ui/src/lib/static/i18n-messages/zh_Hant.json)
- [packages/admin-ui/src/lib/static/vendure-ui-config.json](packages/admin-ui/src/lib/static/vendure-ui-config.json)

</details>



## Purpose and Scope

This document describes the internationalization (i18n) system used in the Legacy Admin UI (Angular 19). It covers the translation file structure, ICU MessageFormat syntax, coverage tracking, and the 25 supported languages. For information about the modern React-based Dashboard's i18n system using `@lingui`, see [Dashboard Architecture]().

---

## System Overview

The Admin UI i18n system provides localized strings for 25 languages with 797 translatable tokens per language [[packages/admin-ui/i18n-coverage.json:1-121]](). The system uses JSON-based translation files organized into semantic categories, ICU MessageFormat for complex pluralization rules, and automated coverage tracking to ensure translation completeness across all locales.

**Translation File Organization**

```mermaid
graph TB
    subgraph "Translation Storage"
        I18nMessages["packages/admin-ui/src/lib/static/i18n-messages/"]
        
        EnFile["en.json<br/>English<br/>797 tokens"]
        EsFile["es.json<br/>Spanish<br/>797 tokens"]
        DeFile["de.json<br/>German<br/>797 tokens"]
        ZhHansFile["zh_Hans.json<br/>Simplified Chinese<br/>797 tokens"]
        OtherFiles["+ 21 other language files<br/>797 tokens each"]
        
        I18nMessages --> EnFile
        I18nMessages --> EsFile
        I18nMessages --> DeFile
        I18nMessages --> ZhHansFile
        I18nMessages --> OtherFiles
    end
    
    subgraph "Coverage Tracking"
        CoverageFile["i18n-coverage.json"]
        CoverageMetadata["generatedOn<br/>lastCommit<br/>translationStatus"]
        
        CoverageFile --> CoverageMetadata
    end
    
    subgraph "Extraction Tool"
        ExtractScript["scripts/extract-translations.js<br/>ngx-translate-extract"]
    end
    
    EnFile -->|"tracks"| CoverageFile
    ExtractScript -->|"generates"| CoverageFile
    ExtractScript -->|"extracts from"| AngularComponents["Angular Components<br/>Templates"]
```

Sources:
- [packages/admin-ui/i18n-coverage.json:1-121]()
- [packages/admin-ui/src/lib/static/i18n-messages/en.json:1-141]()
- [packages/admin-ui-plugin/src/constants.ts:9-33]()

---

## Configuration and Availability

The availability of languages and locales in the Admin UI is governed by the `AdminUiPlugin` configuration and the static UI config file.

**UI Configuration Constants**
The default language for the Admin UI is English (`en`) [[packages/admin-ui-plugin/src/constants.ts:6-6]](). Supported languages include major global languages such as Arabic, Chinese (Simplified and Traditional), Japanese, and various European and Middle Eastern languages [[packages/admin-ui-plugin/src/constants.ts:9-33]]().

| Config Property | Value | Source |
|-----------------|-------|--------|
| `defaultLanguage` | `en` | [packages/admin-ui/src/lib/static/vendure-ui-config.json:8]() |
| `defaultLocale` | `US` | [packages/admin-ui/src/lib/static/vendure-ui-config.json:9]() |
| `availableLanguages` | 23+ codes | [packages/admin-ui/src/lib/static/vendure-ui-config.json:10-34]() |

Sources:
- [packages/admin-ui/src/lib/static/vendure-ui-config.json:8-34]()
- [packages/admin-ui-plugin/src/constants.ts:1-33]()

---

## Translation File Structure

Translation files are organized as nested JSON objects with semantic category keys. Each category groups related translation tokens by functional area of the admin interface [[packages/admin-ui/src/lib/static/i18n-messages/en.json:1-60]]().

**Category Hierarchy**

| Category | Purpose | Example Keys |
|----------|---------|-------------|
| `admin` | Administrator management | `create-new-administrator` |
| `asset` | Media file management | `add-asset`, `upload-assets`, `focal-point` |
| `breadcrumb` | Navigation breadcrumbs | `administrators`, `products`, `orders` |
| `catalog` | Product catalog operations | `create-new-product`, `manage-variants`, `sku` |
| `common` | Shared UI elements | `create`, `update`, `delete`, `cancel` |
| `customer` | Customer management | `create-new-customer`, `addresses`, `orders` |

**Translation Key Mapping**

```mermaid
graph LR
    subgraph "Code Entity Space"
        Comp["Angular Component Template"]
        TranslatePipe["'catalog.create-new-product' | translate"]
    end

    subgraph "Natural Language Space"
        JSON["en.json"]
        Cat["'catalog'"]
        Key["'create-new-product'"]
        Val["'New product'"]
    end

    Comp --> TranslatePipe
    TranslatePipe -.->|"resolves to"| JSON
    JSON --> Cat
    Cat --> Key
    Key --> Val
```

Sources:
- [packages/admin-ui/src/lib/static/i18n-messages/en.json:2-141]()
- [packages/admin-ui/src/lib/static/i18n-messages/es.json:2-141]()

---

## ICU MessageFormat Syntax

The i18n system uses ICU MessageFormat to handle variable interpolation and pluralization [[packages/admin-ui/src/lib/static/i18n-messages/en.json:7-12]]().

**Variable Interpolation**
Simple variable substitution uses curly braces:
- `"assign-to-named-channel": "Assign to { channelCode }"` [[packages/admin-ui/src/lib/static/i18n-messages/en.json:72]]()
- `"move-collection-to": "Move to { name }"` [[packages/admin-ui/src/lib/static/i18n-messages/en.json:121]]()

**Pluralization Patterns**
The `plural` selector handles different plural forms based on count:
- `"add-asset-with-count": "Add {count, plural, =0 {assets} one {1 asset} other {{count} assets}}"` [[packages/admin-ui/src/lib/static/i18n-messages/en.json:7]]()
- `"notify-create-assets-success": "Created {count, plural, one {new Asset} other {{count} new Assets}}"` [[packages/admin-ui/src/lib/static/i18n-messages/en.json:12]]()

**Language-Specific Plural Rules**
Different languages implement different logic for plural categories. For example, Czech (`cs`) uses `few` for counts like 2-4, while English (`en`) does not [[packages/admin-ui/src/lib/static/i18n-messages/cs.json:7-12]]().

| Language | Key: `add-asset-with-count` | Source |
|----------|-----------------------------|--------|
| **English** | `one {1 asset} other {{count} assets}` | [en.json:7]() |
| **Spanish** | `one {1 recurso} other {{count} recursos}` | [es.json:7]() |
| **Czech** | `one {médium} few {{count} média} other {{count} médií}` | [cs.json:7]() |

Sources:
- [packages/admin-ui/src/lib/static/i18n-messages/en.json:7-12]()
- [packages/admin-ui/src/lib/static/i18n-messages/es.json:7-12]()
- [packages/admin-ui/src/lib/static/i18n-messages/cs.json:7-12]()

---

## Translation Coverage Tracking

The `i18n-coverage.json` file tracks translation status for all languages, including token counts, translated counts, and completion percentages [[packages/admin-ui/i18n-coverage.json:1-4]]().

**Coverage Tracking Workflow**

```mermaid
graph TB
    subgraph "System Logic"
        I18nService["I18nService"]
        NgxTranslate["ngx-translate"]
    end

    subgraph "Data Sources"
        EnJSON["en.json (Baseline)"]
        TargetJSON["zh_Hans.json (Target)"]
        CoverageFile["i18n-coverage.json"]
    end

    EnJSON -->|"defines tokens"| I18nService
    TargetJSON -->|"provides translations"| I18nService
    EnJSON -.->|"compares against"| CoverageFile
    TargetJSON -.->|"reported in"| CoverageFile
```

**Coverage Metrics (Sample)**
The following table illustrates the high level of translation completeness across the project [[packages/admin-ui/i18n-coverage.json:5-119]]().

| Language Code | Token Count | Translated | Percentage |
|---------------|-------------|------------|------------|
| `en` (English) | 797 | 797 | 100% |
| `zh_Hans` (Simplified Chinese) | 797 | 797 | 100% |
| `pt_BR` (Portuguese Brazil) | 797 | 797 | 100% |
| `sv` (Swedish) | 797 | 793 | 99% |

Sources:
- [packages/admin-ui/i18n-coverage.json:1-121]()
- [packages/admin-ui/src/lib/static/i18n-messages/zh_Hans.json:1-201]()
- [packages/admin-ui/src/lib/static/i18n-messages/pt_BR.json:1-136]()

---

## Common Translation Patterns

The codebase follows consistent patterns for common UI operations across all translation files.

**Notification Messages**
Notification tokens follow a status-based naming pattern:
- `notify-create-assets-success` [[packages/admin-ui/src/lib/static/i18n-messages/en.json:12]]()
- `notify-bulk-delete-products-success` [[packages/admin-ui/src/lib/static/i18n-messages/en.json:132]]()
- `notify-remove-product-from-channel-error` [[packages/admin-ui/src/lib/static/i18n-messages/en.json:134]]()

**Confirmation Dialogs**
Dialogs for destructive actions consistently use the `confirm-` prefix:
- `confirm-delete-product` [[packages/admin-ui/src/lib/static/i18n-messages/en.json:88]]()
- `confirm-delete-assets` [[packages/admin-ui/src/lib/static/i18n-messages/en.json:86]]()
- `confirm-cancel` [[packages/admin-ui/src/lib/static/i18n-messages/en.json:85]]()

Sources:
- [packages/admin-ui/src/lib/static/i18n-messages/en.json:85-137]()
- [packages/admin-ui/src/lib/static/i18n-messages/fr.json:85-137]()

---

# Page: Modern Dashboard (React)

# Modern Dashboard (React)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/dashboard/e2e/tests/regression/issue-4437-collapsed-sidebar-nav.spec.ts](packages/dashboard/e2e/tests/regression/issue-4437-collapsed-sidebar-nav.spec.ts)
- [packages/dashboard/package.json](packages/dashboard/package.json)
- [packages/dashboard/src/app/app-providers.tsx](packages/dashboard/src/app/app-providers.tsx)
- [packages/dashboard/src/app/main.tsx](packages/dashboard/src/app/main.tsx)
- [packages/dashboard/src/app/routes/_authenticated.tsx](packages/dashboard/src/app/routes/_authenticated.tsx)
- [packages/dashboard/src/app/routes/_authenticated/_customers/components/customer-history/index.ts](packages/dashboard/src/app/routes/_authenticated/_customers/components/customer-history/index.ts)
- [packages/dashboard/src/app/routes/_authenticated/_global-settings/global-settings.tsx](packages/dashboard/src/app/routes/_authenticated/_global-settings/global-settings.tsx)
- [packages/dashboard/src/app/routes/_authenticated/_product-variants/components/add-currency-dropdown.tsx](packages/dashboard/src/app/routes/_authenticated/_product-variants/components/add-currency-dropdown.tsx)
- [packages/dashboard/src/app/routes/_authenticated/_product-variants/components/add-stock-location-dropdown.tsx](packages/dashboard/src/app/routes/_authenticated/_product-variants/components/add-stock-location-dropdown.tsx)
- [packages/dashboard/src/app/routes/_authenticated/index.tsx](packages/dashboard/src/app/routes/_authenticated/index.tsx)
- [packages/dashboard/src/app/styles.css](packages/dashboard/src/app/styles.css)
- [packages/dashboard/src/lib/components/layout/app-sidebar.tsx](packages/dashboard/src/lib/components/layout/app-sidebar.tsx)
- [packages/dashboard/src/lib/components/layout/channel-switcher.tsx](packages/dashboard/src/lib/components/layout/channel-switcher.tsx)
- [packages/dashboard/src/lib/components/layout/content-language-selector.tsx](packages/dashboard/src/lib/components/layout/content-language-selector.tsx)
- [packages/dashboard/src/lib/components/layout/language-dialog.tsx](packages/dashboard/src/lib/components/layout/language-dialog.tsx)
- [packages/dashboard/src/lib/components/layout/manage-languages-dialog.tsx](packages/dashboard/src/lib/components/layout/manage-languages-dialog.tsx)
- [packages/dashboard/src/lib/components/layout/nav-main.tsx](packages/dashboard/src/lib/components/layout/nav-main.tsx)
- [packages/dashboard/src/lib/components/layout/nav-user.tsx](packages/dashboard/src/lib/components/layout/nav-user.tsx)
- [packages/dashboard/src/lib/components/shared/language-selector.tsx](packages/dashboard/src/lib/components/shared/language-selector.tsx)
- [packages/dashboard/src/lib/components/ui/sidebar-context.ts](packages/dashboard/src/lib/components/ui/sidebar-context.ts)
- [packages/dashboard/src/lib/components/ui/sidebar.tsx](packages/dashboard/src/lib/components/ui/sidebar.tsx)
- [packages/dashboard/src/lib/components/ui/tooltip.tsx](packages/dashboard/src/lib/components/ui/tooltip.tsx)
- [packages/dashboard/src/lib/constants.ts](packages/dashboard/src/lib/constants.ts)
- [packages/dashboard/src/lib/framework/defaults.ts](packages/dashboard/src/lib/framework/defaults.ts)
- [packages/dashboard/src/lib/framework/extension-api/use-dashboard-extensions.ts](packages/dashboard/src/lib/framework/extension-api/use-dashboard-extensions.ts)
- [packages/dashboard/src/lib/framework/nav-menu/nav-menu-extensions.ts](packages/dashboard/src/lib/framework/nav-menu/nav-menu-extensions.ts)
- [packages/dashboard/src/lib/framework/page/use-extended-router.tsx](packages/dashboard/src/lib/framework/page/use-extended-router.tsx)
- [packages/dashboard/src/lib/graphql/api.ts](packages/dashboard/src/lib/graphql/api.ts)
- [packages/dashboard/src/lib/graphql/schema-enums.ts](packages/dashboard/src/lib/graphql/schema-enums.ts)
- [packages/dashboard/src/lib/hooks/use-channel.ts](packages/dashboard/src/lib/hooks/use-channel.ts)
- [packages/dashboard/src/lib/hooks/use-custom-field-config.ts](packages/dashboard/src/lib/hooks/use-custom-field-config.ts)
- [packages/dashboard/src/lib/hooks/use-extended-detail-query.ts](packages/dashboard/src/lib/hooks/use-extended-detail-query.ts)
- [packages/dashboard/src/lib/hooks/use-page.tsx](packages/dashboard/src/lib/hooks/use-page.tsx)
- [packages/dashboard/src/lib/hooks/use-permissions.ts](packages/dashboard/src/lib/hooks/use-permissions.ts)
- [packages/dashboard/src/lib/hooks/use-sorted-languages.ts](packages/dashboard/src/lib/hooks/use-sorted-languages.ts)
- [packages/dashboard/src/lib/providers/auth.tsx](packages/dashboard/src/lib/providers/auth.tsx)
- [packages/dashboard/src/lib/providers/channel-provider.tsx](packages/dashboard/src/lib/providers/channel-provider.tsx)
- [packages/dashboard/src/lib/utils/config-utils.ts](packages/dashboard/src/lib/utils/config-utils.ts)
- [packages/dashboard/vite/vite-plugin-theme.ts](packages/dashboard/vite/vite-plugin-theme.ts)
- [packages/dev-server/test-plugins/reviews/dashboard/route-without-auth.tsx](packages/dev-server/test-plugins/reviews/dashboard/route-without-auth.tsx)
- [packages/graphiql-plugin/package.json](packages/graphiql-plugin/package.json)

</details>



## Purpose and Scope

The Modern Dashboard is Vendure's next-generation administrative interface built with React 19, replacing the legacy Angular-based Admin UI. It provides a type-safe, performant, and extensible interface for managing all aspects of a Vendure e-commerce system. The dashboard is distributed as the `@vendure/dashboard` package and offers three deployment modes: standalone static application, Vite-integrated development, and server plugin.

For information about the legacy Angular-based interface, see [Legacy Admin UI (Angular)](#6.1). For detailed architecture and extension APIs, see [Dashboard Architecture](#6.2.1) and [Dashboard Extension API](#6.2.2).

**Sources:** [packages/dashboard/package.json:1-158]()

---

## Technology Stack

The Modern Dashboard is built on a set of modern web technologies that prioritize type safety, performance, and developer experience.

### Core Architecture Diagram
This diagram maps the natural language concepts of the dashboard to the specific code entities and libraries used in the implementation.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UI["User Interface"]
        Data["Data Management"]
        Routing["Navigation"]
        I18n["Internationalization"]
    end

    subgraph "Code Entity Space"
        React["react v19.2.4"]
        Tailwind["tailwindcss v4.2.2"]
        Radix["@vendure-io/ui (Radix)"]
        
        TQ["@tanstack/react-query"]
        GT["gql.tada"]
        AG["awesome-graphql-client"]
        
        TR["@tanstack/react-router"]
        
        Lingui["@lingui/react v5.9.3"]
    end

    UI --> React
    UI --> Tailwind
    UI --> Radix
    
    Data --> TQ
    Data --> GT
    Data --> AG
    
    Routing --> TR
    
    I18n --> Lingui
```

| Technology | Version | Purpose |
|------------|---------|---------|
| **React** | ^19.2.4 | Core UI library with concurrent features [packages/dashboard/package.json:116]() |
| **Vite** | ^7.3.1 | Build tool and dev server [packages/dashboard/package.json:129]() |
| **Tanstack Query** | ^5.91.0 | Server state management and caching [packages/dashboard/package.json:81]() |
| **Tanstack Router** | ^1.166.0 | Type-safe file-based routing [packages/dashboard/package.json:83]() |
| **gql.tada** | ^1.8.13 | Type-safe GraphQL via TypeScript [packages/dashboard/package.json:109]() |
| **Tailwind CSS** | ^4.2.2 | Utility-first styling [packages/dashboard/package.json:125]() |
| **Lingui** | ^5.9.3 | i18n framework [packages/dashboard/package.json:74-77]() |
| **Lucide React** | ^0.475.0 | Icon library [packages/dashboard/package.json:113]() |

**Sources:** [packages/dashboard/package.json:63-131]()

---

## Build Targets and Deployment Modes

The dashboard package provides three distinct build outputs, configured via conditional exports in `package.json`.

```mermaid
graph LR
    subgraph "Build Processes"
        BS["build:standalone"]
        BV["build:vite"]
        BP["build:plugin"]
    end

    subgraph "Exports & Entry Points"
        Main["Main Export (.)"]
        Plugin["./plugin"]
        Vite["./vite"]
    end

    subgraph "Files"
        LibIdx["src/lib/index.ts"]
        DistPlug["dist/plugin/index.js"]
        DistVite["dist/vite/index.js"]
    end

    BS --> Main --> LibIdx
    BP --> Plugin --> DistPlug
    BV --> Vite --> DistVite
```

### Deployment Modes
1.  **Standalone Build**: A standard Vite build for static hosting [packages/dashboard/package.json:18]().
2.  **Vite Plugin**: Used for dashboard development and extension authoring with HMR [packages/dashboard/package.json:19,50-54]().
3.  **Server Plugin**: The `DashboardPlugin` used to serve the UI directly from the Vendure NestJS server [packages/dashboard/package.json:20,45-49]().

**Sources:** [packages/dashboard/package.json:15-55]()

---

## Core System Integration

The dashboard integrates with the Vendure backend through a specialized GraphQL client and context providers.

### Authentication and Channel Management
The dashboard uses a `ChannelProvider` and `AuthProvider` to manage multi-tenancy and security.

*   **API Client**: Uses `AwesomeGraphQLClient` configured to include `Authorization` and channel tokens from `localStorage` [packages/dashboard/src/lib/graphql/api.ts:18-31]().
*   **Channel Switching**: The `ChannelProvider` manages the `activeChannel` and persists the selected token to `LS_KEY_SELECTED_CHANNEL_TOKEN` [packages/dashboard/src/lib/providers/channel-provider.tsx:116-122]().
*   **Permission Guarding**: Components use `usePermissions` and `PermissionGuard` to conditionally render UI elements based on the administrator's roles [packages/dashboard/src/lib/components/layout/manage-languages-dialog.tsx:78-88]().

### Navigation and Layout
The default sidebar structure is defined in `registerDefaults`, which sets the `navMenuConfig` for core sections like Catalog, Sales, and System [packages/dashboard/src/lib/framework/defaults.ts:12-164]().

**Sources:** [packages/dashboard/src/lib/graphql/api.ts:1-123](), [packages/dashboard/src/lib/providers/channel-provider.tsx:1-125](), [packages/dashboard/src/lib/framework/defaults.ts:1-170]()

---

## Internationalization (i18n)

The dashboard features a robust i18n system supporting 25+ languages. It uses the `Lingui` framework for message extraction and runtime translation.

*   **Extraction**: `npm run i18n:extract` uses `lingui extract` and a custom tool to pull strings from the codebase [packages/dashboard/package.json:27]().
*   **Language Management**: Administrators can manage available languages for both the global system and individual channels via the `ManageLanguagesDialog` [packages/dashboard/src/lib/components/layout/manage-languages-dialog.tsx:76-185]().
*   **Content Language**: The `contentLanguage` is persisted in user settings and sent as a `languageCode` query parameter in API requests [packages/dashboard/src/lib/graphql/api.ts:36-45]().

**Sources:** [packages/dashboard/package.json:27-29](), [packages/dashboard/src/lib/components/layout/manage-languages-dialog.tsx:1-185](), [packages/dashboard/src/lib/graphql/api.ts:33-50]()

---

## Child Pages

For deep technical details on the React dashboard, refer to the following child pages:

*   [Dashboard Architecture](#6.2.1) — Details on Tanstack Query integration, file-based routing with Tanstack Router, and type-safe GraphQL with `gql.tada`.
*   [Dashboard Extension API](#6.2.2) — Guide on extending the dashboard with custom routes, navigation sections, page blocks, and custom field UI components.

---

# Page: Dashboard Architecture

# Dashboard Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/reference/dashboard/extensions-api/define-dashboard-extension.mdx](docs/docs/reference/dashboard/extensions-api/define-dashboard-extension.mdx)
- [docs/docs/reference/dashboard/extensions-api/toolbar.mdx](docs/docs/reference/dashboard/extensions-api/toolbar.mdx)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/dashboard/.storybook/providers.tsx](packages/dashboard/.storybook/providers.tsx)
- [packages/dashboard/package.json](packages/dashboard/package.json)
- [packages/dashboard/src/lib/framework/extension-api/define-dashboard-extension.spec.ts](packages/dashboard/src/lib/framework/extension-api/define-dashboard-extension.spec.ts)
- [packages/dashboard/src/lib/framework/extension-api/define-dashboard-extension.ts](packages/dashboard/src/lib/framework/extension-api/define-dashboard-extension.ts)
- [packages/dashboard/src/lib/framework/extension-api/extension-api-types.ts](packages/dashboard/src/lib/framework/extension-api/extension-api-types.ts)
- [packages/dashboard/src/lib/framework/extension-api/logic/navigation.ts](packages/dashboard/src/lib/framework/extension-api/logic/navigation.ts)
- [packages/dashboard/src/lib/framework/registry/registry-types.ts](packages/dashboard/src/lib/framework/registry/registry-types.ts)
- [packages/dashboard/src/lib/graphql/graphql-env.d.ts](packages/dashboard/src/lib/graphql/graphql-env.d.ts)
- [packages/dashboard/vercel.json](packages/dashboard/vercel.json)
- [packages/dashboard/vite.config.mts](packages/dashboard/vite.config.mts)
- [packages/dashboard/vite/utils/ast-utils.spec.ts](packages/dashboard/vite/utils/ast-utils.spec.ts)
- [packages/dashboard/vite/utils/ast-utils.ts](packages/dashboard/vite/utils/ast-utils.ts)
- [packages/dashboard/vite/utils/schema-generator.ts](packages/dashboard/vite/utils/schema-generator.ts)
- [packages/dashboard/vite/utils/ui-config.ts](packages/dashboard/vite/utils/ui-config.ts)
- [packages/dashboard/vite/vite-plugin-admin-api-schema.ts](packages/dashboard/vite/vite-plugin-admin-api-schema.ts)
- [packages/dashboard/vite/vite-plugin-config-loader.ts](packages/dashboard/vite/vite-plugin-config-loader.ts)
- [packages/dashboard/vite/vite-plugin-dashboard-metadata.ts](packages/dashboard/vite/vite-plugin-dashboard-metadata.ts)
- [packages/dashboard/vite/vite-plugin-gql-tada.ts](packages/dashboard/vite/vite-plugin-gql-tada.ts)
- [packages/dashboard/vite/vite-plugin-transform-index.ts](packages/dashboard/vite/vite-plugin-transform-index.ts)
- [packages/dashboard/vite/vite-plugin-ui-config.ts](packages/dashboard/vite/vite-plugin-ui-config.ts)
- [packages/dashboard/vite/vite-plugin-vendure-dashboard.ts](packages/dashboard/vite/vite-plugin-vendure-dashboard.ts)
- [packages/dev-server/graphql/graphql-env.d.ts](packages/dev-server/graphql/graphql-env.d.ts)
- [packages/dev-server/test-plugins/nav-modifier-plugin/dashboard/index.tsx](packages/dev-server/test-plugins/nav-modifier-plugin/dashboard/index.tsx)
- [packages/dev-server/test-plugins/nav-modifier-plugin/nav-modifier-plugin.ts](packages/dev-server/test-plugins/nav-modifier-plugin/nav-modifier-plugin.ts)
- [packages/dev-server/test-plugins/reviews/dashboard/index.tsx](packages/dev-server/test-plugins/reviews/dashboard/index.tsx)
- [packages/dev-server/vite.config.mts](packages/dev-server/vite.config.mts)
- [packages/graphiql-plugin/package.json](packages/graphiql-plugin/package.json)

</details>



## Purpose and Scope

This document describes the technical architecture of the modern React-based Dashboard in Vendure. It covers the core technology stack, build system, data fetching patterns, routing infrastructure, and UI component libraries. The Dashboard represents a next-generation administrative interface built with React 19, Vite 7, and modern React patterns.

For information about extending the Dashboard with custom functionality, see [Dashboard Extension API](#6.2.2). For details about the legacy Angular-based Admin UI, see [Legacy Admin UI (Angular)](#6.1). For the UI extension authoring library, see [UI Devkit](#6.3).

---

## Technology Stack Overview

The Dashboard is built on a modern React technology stack that emphasizes type safety, performance, and developer experience. The core technologies work together to provide a robust foundation for building complex administrative interfaces.

```mermaid
graph TB
    subgraph "Runtime Layer"
        React["React 19.2.4<br/>UI Rendering"]
        ReactDOM["react-dom 19.2.4<br/>DOM Integration"]
    end
    
    subgraph "Build System"
        Vite["Vite 7.3.1<br/>Build Tool & Dev Server"]
        ViteReact["@vitejs/plugin-react 5.2.0<br/>Fast Refresh"]
        ViteDTS["vite-plugin-dts 4.5.4<br/>Type Definitions"]
        TanstackRouterPlugin["@tanstack/router-plugin 1.166.0<br/>Route Generation"]
    end
    
    subgraph "Data Fetching"
        TanstackQuery["@tanstack/react-query 5.91.0<br/>Server State Management"]
        QueryDevtools["@tanstack/react-query-devtools 5.91.0<br/>Query Inspector"]
        GraphQLClient["awesome-graphql-client 3.0.0<br/>GraphQL Client"]
        GQLTada["gql.tada 1.8.13<br/>Type-safe GraphQL"]
    end
    
    subgraph "Routing & Navigation"
        TanstackRouter["@tanstack/react-router 1.166.0<br/>Type-safe Routing"]
        RouterDevtools["@tanstack/router-devtools 1.166.0<br/>Router Inspector"]
    end
    
    subgraph "UI Components"
        RadixUI["@vendure-io/ui 1.0.5<br/>Design System Components"]
        Tailwind["tailwindcss 4.2.2<br/>Utility-first CSS"]
        TailwindVite["@tailwindcss/vite 4.2.2<br/>Vite Integration"]
        LucideReact["lucide-react 0.475.0<br/>Icon System"]
        Motion["motion 12.38.0<br/>Animation Library"]
    end
    
    subgraph "Internationalization"
        Lingui["@lingui/react 5.9.3<br/>i18n Framework"]
        LinguiCLI["@lingui/cli 5.9.3<br/>Message Extraction"]
        LinguiVite["@lingui/vite-plugin 5.9.3<br/>Build Integration"]
    end
    
    subgraph "Forms & Validation"
        ReactHookForm["react-hook-form 7.71.0<br/>Form Management"]
        Zod["zod 3.25.0<br/>Schema Validation"]
        HookformResolvers["@hookform/resolvers 5.0.0<br/>Zod Integration"]
    end
    
    React --> Vite
    ReactDOM --> Vite
    TanstackQuery --> React
    TanstackRouter --> React
    RadixUI --> React
    Lingui --> React
    ReactHookForm --> React
    
    Vite --> ViteReact
    Vite --> ViteDTS
    Vite --> TanstackRouterPlugin
    Vite --> LinguiVite
    Vite --> TailwindVite
    
    TanstackQuery --> GraphQLClient
    GraphQLClient --> GQLTada
```

**Sources:** [packages/dashboard/package.json:63-131]()

---

## Build Architecture and Integration Modes

The Dashboard supports multiple build targets, managed through Vite and TypeScript configurations. This architecture enables the Dashboard to be used as a standalone application or integrated into a Vendure server via a specialized plugin.

### Build Targets and Commands

The Dashboard build process is split into several specific tasks defined in the `package.json` scripts:

| Target | Command | Purpose |
|--------|---------|---------|
| **Standalone** | `npm run build:standalone` | Generates a production build of the Dashboard as a standalone web application using Vite [packages/dashboard/package.json:18](). |
| **Vite Plugin** | `npm run build:vite` | Compiles the Vite-specific integration logic used by developers to host the Dashboard during development [packages/dashboard/package.json:19](). |
| **Server Plugin** | `npm run build:plugin` | Compiles the Express middleware and NestJS plugin code that allows Vendure to serve the Dashboard in production [packages/dashboard/package.json:20](). |

### Package Exports

The Dashboard package uses modern Node.js exports to provide clear entry points for different consumers:

```json
"exports": {
    ".": {
        "types": "./src/lib/index.d.ts",
        "import": "./src/lib/index.ts",
        "require": "./src/lib/index.ts"
    },
    "./plugin": {
        "types": "./dist/plugin/index.d.ts",
        "import": "./dist/plugin/index.js",
        "require": "./dist/plugin/index.js"
    },
    "./vite": {
        "types": "./dist/vite/index.d.ts",
        "import": "./dist/vite/index.js",
        "require": "./dist/vite/index.js"
    }
}
```

**Sources:** [packages/dashboard/package.json:39-55]()

---

## Type-Safe GraphQL with gql.tada

The Dashboard uses `gql.tada` for type-safe GraphQL operations. This library provides TypeScript types directly from GraphQL strings without a separate code generation step for every query change.

### The gql.tada Pipeline

The `vendureDashboardPlugin` includes a `gqlTadaPlugin` which configures the environment for type-safe GraphQL [packages/dashboard/vite/vite-plugin-vendure-dashboard.ts:14]().

1. **Schema Introspection**: The `adminApiSchemaPlugin` fetches the current Admin API schema [packages/dashboard/vite/vite-plugin-vendure-dashboard.ts:10]().
2. **Type Generation**: The `codegen:gql-tada` script generates the initial `introspection_types` used by the editor [package.json:23]().
3. **Environment Setup**: A `graphql-env.d.ts` file is maintained containing the full introspection result of the Admin API [packages/dashboard/src/lib/graphql/graphql-env.d.ts:4-17]().

### Developer Experience

By using `gql.tada`, developers get:
- **Autocomplete**: IDE support for GraphQL fields based on the actual server schema.
- **Type Inference**: Variables and result sets are automatically typed in React components.
- **Validation**: GraphQL syntax and schema errors are caught at compile time.

**Sources:** [packages/dashboard/package.json:109](), [package.json:47](), [packages/dashboard/vite/vite-plugin-gql-tada.ts:1-10]()

---

## Data Fetching and Routing

The Dashboard architecture relies on the Tanstack ecosystem for its core infrastructure, specifically Tanstack Query for data and Tanstack Router for navigation.

### Tanstack Query (Server State)

Tanstack Query manages all asynchronous state. It handles caching, background refetching, and state synchronization with the Vendure Admin API.
- **Version**: 5.91.0 [packages/dashboard/package.json:81]().
- **Integration**: Works alongside `awesome-graphql-client` to execute type-safe queries [packages/dashboard/package.json:103]().

### Tanstack Router (Navigation)

Tanstack Router provides a type-safe routing solution where routes are defined as objects and the route tree is generated automatically.
- **Plugin**: The `@tanstack/router-plugin/vite` is integrated into the Dashboard's Vite pipeline to handle route generation [packages/dashboard/vite/vite-plugin-vendure-dashboard.ts:3]().
- **Type Safety**: Ensures that links and navigation calls use valid paths and parameters [packages/dashboard/package.json:83]().

**Sources:** [packages/dashboard/package.json:81-86](), [packages/dashboard/vite/vite-plugin-vendure-dashboard.ts:181-185]()

---

## Dashboard Extension System

A key architectural feature is the ability for Vendure plugins to inject custom UI into the Dashboard. This is handled via the `defineDashboardExtension` function.

### Extension Registration Flow

The `globalRegistry` acts as a central store for all registered extensions [packages/dashboard/src/lib/framework/extension-api/define-dashboard-extension.ts:2]().

```mermaid
graph TD
    subgraph "Extension Definition"
        Define["defineDashboardExtension(config)"]
    end

    subgraph "Global Registry"
        Registry["globalRegistry"]
        NavMod["navMenuModifiers"]
        Callbacks["registerDashboardExtensionCallbacks"]
    end

    subgraph "Execution Phase"
        Execute["executeDashboardExtensionCallbacks()"]
        Phase1["Phase 1: Register Components"]
        Phase2["Phase 2: Apply Nav Modifiers"]
    end

    Define -->|Add Callback| Callbacks
    Execute --> Phase1
    Phase1 -->|Iterate| Callbacks
    Phase1 -->|Register| NavMod
    Phase1 -->|Register| Layout["ActionBar / PageBlocks"]
    Phase2 -->|Apply| NavMod
    Phase2 -->|Output| FinalNav["Final NavMenuConfig"]
```

### Extension Capabilities

The `DashboardExtension` interface allows developers to customize:
- **Routes**: Custom pages and views [packages/dashboard/src/lib/framework/extension-api/extension-api-types.ts:42]().
- **Nav Sections**: Adding or reordering items in the sidebar [packages/dashboard/src/lib/framework/extension-api/extension-api-types.ts:74]().
- **Page Blocks**: Injecting components into existing detail pages [packages/dashboard/src/lib/framework/extension-api/extension-api-types.ts:79]().
- **Action Bar**: Adding buttons to the top action area [packages/dashboard/src/lib/framework/extension-api/extension-api-types.ts:84]().
- **Custom Forms**: Registering custom field components [packages/dashboard/src/lib/framework/extension-api/extension-api-types.ts:100]().

**Sources:** [packages/dashboard/src/lib/framework/extension-api/define-dashboard-extension.ts:89-132](), [packages/dashboard/src/lib/framework/extension-api/extension-api-types.ts:37-131]()

---

## Build Pipeline and Vite Integration

The Dashboard uses a highly customized Vite configuration to bridge the gap between the Dashboard source and the Vendure server configuration.

### vendureDashboardPlugin

The `vendureDashboardPlugin` is the primary entry point for the Dashboard's build and dev logic [packages/dashboard/vite/vite-plugin-vendure-dashboard.ts:168](). It orchestrates several sub-plugins:

- **configLoaderPlugin**: Introspects the `vendureConfigPath` to understand the server's setup (custom fields, plugins, etc.) [packages/dashboard/vite/vite-plugin-vendure-dashboard.ts:11]().
- **adminApiSchemaPlugin**: Generates or fetches the GraphQL schema required for `gql.tada` [packages/dashboard/vite/vite-plugin-vendure-dashboard.ts:10]().
- **dashboardMetadataPlugin**: Scans for installed Vendure plugins that contain Dashboard extensions [packages/dashboard/vite/vite-plugin-vendure-dashboard.ts:13]().
- **uiConfigPlugin**: Passes UI-specific configuration from the server to the Dashboard frontend [packages/dashboard/vite/vite-plugin-vendure-dashboard.ts:21]().

**Sources:** [packages/dashboard/vite/vite-plugin-vendure-dashboard.ts:168-200](), [packages/dashboard/vite.config.mts:37-43]()

---

# Page: Dashboard Extension API

# Dashboard Extension API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/guides/extending-the-dashboard/theming/show-colour-value-inspection.gif](docs/docs/guides/extending-the-dashboard/theming/show-colour-value-inspection.gif)
- [docs/docs/reference/dashboard/extensions-api/define-dashboard-extension.mdx](docs/docs/reference/dashboard/extensions-api/define-dashboard-extension.mdx)
- [docs/docs/reference/dashboard/extensions-api/toolbar.mdx](docs/docs/reference/dashboard/extensions-api/toolbar.mdx)
- [docs/docs/reference/index.mdx](docs/docs/reference/index.mdx)
- [packages/admin-ui-plugin/src/api/api-extensions.ts](packages/admin-ui-plugin/src/api/api-extensions.ts)
- [packages/dashboard/src/lib/components/data-input/money-input.tsx](packages/dashboard/src/lib/components/data-input/money-input.tsx)
- [packages/dashboard/src/lib/components/data-table/data-table-pagination.tsx](packages/dashboard/src/lib/components/data-table/data-table-pagination.tsx)
- [packages/dashboard/src/lib/components/shared/copyable-text.tsx](packages/dashboard/src/lib/components/shared/copyable-text.tsx)
- [packages/dashboard/src/lib/components/shared/form-field-wrapper.tsx](packages/dashboard/src/lib/components/shared/form-field-wrapper.tsx)
- [packages/dashboard/src/lib/components/shared/translatable-form-field.tsx](packages/dashboard/src/lib/components/shared/translatable-form-field.tsx)
- [packages/dashboard/src/lib/components/ui/input-group.tsx](packages/dashboard/src/lib/components/ui/input-group.tsx)
- [packages/dashboard/src/lib/framework/component-registry/component-registry.tsx](packages/dashboard/src/lib/framework/component-registry/component-registry.tsx)
- [packages/dashboard/src/lib/framework/extension-api/define-dashboard-extension.spec.ts](packages/dashboard/src/lib/framework/extension-api/define-dashboard-extension.spec.ts)
- [packages/dashboard/src/lib/framework/extension-api/define-dashboard-extension.ts](packages/dashboard/src/lib/framework/extension-api/define-dashboard-extension.ts)
- [packages/dashboard/src/lib/framework/extension-api/extension-api-types.ts](packages/dashboard/src/lib/framework/extension-api/extension-api-types.ts)
- [packages/dashboard/src/lib/framework/extension-api/logic/data-table.ts](packages/dashboard/src/lib/framework/extension-api/logic/data-table.ts)
- [packages/dashboard/src/lib/framework/extension-api/logic/form-components.ts](packages/dashboard/src/lib/framework/extension-api/logic/form-components.ts)
- [packages/dashboard/src/lib/framework/extension-api/logic/navigation.ts](packages/dashboard/src/lib/framework/extension-api/logic/navigation.ts)
- [packages/dashboard/src/lib/framework/extension-api/types/data-table.ts](packages/dashboard/src/lib/framework/extension-api/types/data-table.ts)
- [packages/dashboard/src/lib/framework/extension-api/types/detail-forms.ts](packages/dashboard/src/lib/framework/extension-api/types/detail-forms.ts)
- [packages/dashboard/src/lib/framework/extension-api/types/form-components.ts](packages/dashboard/src/lib/framework/extension-api/types/form-components.ts)
- [packages/dashboard/src/lib/framework/extension-api/types/layout.ts](packages/dashboard/src/lib/framework/extension-api/types/layout.ts)
- [packages/dashboard/src/lib/framework/extension-api/types/login.ts](packages/dashboard/src/lib/framework/extension-api/types/login.ts)
- [packages/dashboard/src/lib/framework/extension-api/types/navigation.ts](packages/dashboard/src/lib/framework/extension-api/types/navigation.ts)
- [packages/dashboard/src/lib/framework/extension-api/types/widgets.ts](packages/dashboard/src/lib/framework/extension-api/types/widgets.ts)
- [packages/dashboard/src/lib/framework/form-engine/overridden-form-component.tsx](packages/dashboard/src/lib/framework/form-engine/overridden-form-component.tsx)
- [packages/dashboard/src/lib/framework/layout-engine/page-layout.tsx](packages/dashboard/src/lib/framework/layout-engine/page-layout.tsx)
- [packages/dashboard/src/lib/framework/page/detail-page.tsx](packages/dashboard/src/lib/framework/page/detail-page.tsx)
- [packages/dashboard/src/lib/framework/registry/registry-types.ts](packages/dashboard/src/lib/framework/registry/registry-types.ts)
- [packages/dashboard/src/lib/graphql/graphql-env.d.ts](packages/dashboard/src/lib/graphql/graphql-env.d.ts)
- [packages/dashboard/src/lib/hooks/use-page-block.tsx](packages/dashboard/src/lib/hooks/use-page-block.tsx)
- [packages/dev-server/graphql/graphql-env.d.ts](packages/dev-server/graphql/graphql-env.d.ts)
- [packages/dev-server/test-plugins/nav-modifier-plugin/dashboard/index.tsx](packages/dev-server/test-plugins/nav-modifier-plugin/dashboard/index.tsx)
- [packages/dev-server/test-plugins/nav-modifier-plugin/nav-modifier-plugin.ts](packages/dev-server/test-plugins/nav-modifier-plugin/nav-modifier-plugin.ts)
- [packages/dev-server/test-plugins/reviews/api/api-extensions.ts](packages/dev-server/test-plugins/reviews/api/api-extensions.ts)
- [packages/dev-server/test-plugins/reviews/dashboard/index.tsx](packages/dev-server/test-plugins/reviews/dashboard/index.tsx)

</details>



## Purpose and Scope

This document describes the extension API for the Modern React-based Dashboard (`@vendure/dashboard`). It covers how to create custom functionality through routes, navigation sections, page blocks, detail forms, and bulk actions.

The Dashboard extension system allows developers to integrate custom UI components directly into the administrative interface. These extensions are defined using the `defineDashboardExtension` function, which registers various UI elements into a `globalRegistry` for runtime consumption.

---

## Extension System Overview

The Dashboard provides a unified registration point for all extensions. Every type of customization is defined through the `DashboardExtension` interface.

### Extension Types

The Dashboard supports the following primary extension types:

| Extension Type | Purpose | Key Interface/Class |
|---------------|---------|--------------|
| **Custom Routes** | Add new pages or views | `DashboardRouteDefinition` |
| **Nav Sections** | Add or modify navigation menu items | `DashboardNavSectionDefinition` |
| **Page Blocks** | Inject content into existing pages | `DashboardPageBlockDefinition` |
| **Detail Forms** | Extend entity detail pages with custom inputs | `DashboardDetailFormExtensionDefinition` |
| **Bulk Actions** | Add actions to data tables for multiple items | `BulkAction` |
| **Custom Form Components** | Define reusable inputs for custom fields | `DashboardCustomFormComponents` |
| **Widgets** | Add dashboard cards to the Insights page | `DashboardWidgetDefinition` |

**Sources:** [packages/dashboard/src/lib/framework/extension-api/extension-api-types.ts:37-131](), [packages/dashboard/src/lib/framework/extension-api/define-dashboard-extension.ts:89-133]()

### Extension Registration Flow

The following diagram illustrates how an extension is registered and stored within the Dashboard's internal registries.

```mermaid
graph TB
    subgraph "Extension Definition Space"
        UserDef["defineDashboardExtension"]
        ExtObj["DashboardExtension Object"]
    end
    
    subgraph "Logic Layer (packages/dashboard/src/lib/framework/extension-api/logic/)"
        NavLogic["registerNavigationExtensions"]
        LayoutLogic["registerLayoutExtensions"]
        FormLogic["registerFormComponentExtensions"]
        TableLogic["registerDataTableExtensions"]
    end
    
    subgraph "Code Entity Space (globalRegistry)"
        NavReg["navMenuConfig / navMenuModifiers"]
        ActionBarReg["dashboardActionBarItemRegistry"]
        BlockReg["dashboardPageBlockRegistry"]
        FormReg["inputComponents / displayComponents"]
        BulkReg["bulkActionsRegistry"]
    end
    
    UserDef --> ExtObj
    ExtObj --> NavLogic
    ExtObj --> LayoutLogic
    ExtObj --> FormLogic
    ExtObj --> TableLogic
    
    NavLogic --> NavReg
    LayoutLogic --> ActionBarReg
    LayoutLogic --> BlockReg
    FormLogic --> FormReg
    TableLogic --> BulkReg
```

**Sources:** [packages/dashboard/src/lib/framework/extension-api/define-dashboard-extension.ts:90-131](), [packages/dashboard/src/lib/framework/registry/registry-types.ts:18-35]()

---

## Navigation and Routes

### Custom Routes
Custom routes allow developers to add new URLs to the dashboard. These are registered using `registerRoute` which integrates with the TanStack Router.

**Sources:** [packages/dashboard/src/lib/framework/extension-api/logic/navigation.ts:38-59](), [packages/dashboard/src/lib/framework/extension-api/types/navigation.ts:34-60]()

### Navigation Sections
The `navSections` property allows adding new sections to the sidebar. It can be an array of definitions or a modifier function for full control.

*   **Array Form**: Declaratively adds new sections via `addNavMenuSection`.
*   **Function Form**: Receives `NavMenuConfig` and returns a modified version. This runs after all array-form registrations.

**Sources:** [packages/dashboard/src/lib/framework/extension-api/extension-api-types.ts:43-74](), [packages/dashboard/src/lib/framework/extension-api/logic/navigation.ts:19-36]()

---

## Page Layout Extensions

The `Page` component acts as the root for dashboard views, providing context for `PageBlock` and `PageActionBar` extensions.

### Page Blocks
Page blocks allow injecting React components into specific slots (e.g., "main" or "side") on a page. They are rendered based on a `pageId` and a `column` identifier.

```mermaid
graph LR
    subgraph "Natural Language: Layout Slots"
        SlotMain["Main Content Area"]
        SlotSide["Sidebar/Context Panel"]
    end
    
    subgraph "Code Entities: Layout Engine"
        PageLayout["PageLayout component"]
        PageBlock["PageBlock component"]
        GetBlocks["getDashboardPageBlocks(pageId)"]
        BlockDef["DashboardPageBlockDefinition"]
    end
    
    SlotMain --> PageBlock
    SlotSide --> PageBlock
    PageLayout --> GetBlocks
    GetBlocks --> BlockDef
    BlockDef --> PageBlock
```

**Sources:** [packages/dashboard/src/lib/framework/layout-engine/page-layout.tsx:95-123](), [packages/dashboard/src/lib/framework/layout-engine/page-layout.tsx:215-223](), [packages/dashboard/src/lib/framework/extension-api/types/layout.ts:45-79]()

### Action Bar Items
Action bar items are injected into the top-right area of a page. They can be positioned relative to existing items using `order: 'before' | 'after'` and an `itemId`.

**Sources:** [packages/dashboard/src/lib/framework/layout-engine/page-layout.tsx:16-17](), [packages/dashboard/src/lib/framework/extension-api/types/layout.ts:11-43]()

---

## Detail Forms and Inputs

The `DetailPage` component provides a standard way to render entity forms. It automatically maps GraphQL types to input components.

### Form Field Wrappers
For manual form construction, `FormFieldWrapper` and `TranslatableFormFieldWrapper` provide consistent styling, labels, descriptions, and error handling.

*   `FormFieldWrapper`: Standard wrapper for `react-hook-form` controllers.
*   `TranslatableFormFieldWrapper`: Specifically handles Vendure's translation array structure, automatically selecting the correct index based on the user's active content language.

**Sources:** [packages/dashboard/src/lib/components/shared/form-field-wrapper.tsx:75-112](), [packages/dashboard/src/lib/components/shared/translatable-form-field.tsx:152-191]()

### Custom Form Components
Extensions can register custom input components for specific custom field types or to override default behavior.

| Component | Purpose |
|-----------|---------|
| `MoneyInput` | Handles currency formatting and minor units (e.g., cents) |
| `AffixedInput` | Input with prefix/suffix (e.g., currency symbols) |
| `DefaultInputForType` | Factory that selects the input based on GraphQL type |

**Sources:** [packages/dashboard/src/lib/components/data-input/money-input.tsx:22-129](), [packages/dashboard/src/lib/framework/page/detail-page.tsx:110-121]()

---

## Data Table Bulk Actions

Bulk actions allow users to select multiple rows in a data table and perform an operation.

### Implementation
A bulk action is defined as a component that receives the current selection. It is registered via the `dataTables` extension point.

```tsx
// Example Bulk Action
{
    pageId: 'product-list',
    bulkActions: [{
        component: (props) => (
            <DataTableBulkActionItem
                onClick={() => console.log(props.selection)}
                label="My Action"
                icon={InfoIcon}
            />
        ),
    }]
}
```

**Sources:** [packages/dev-server/test-plugins/reviews/dashboard/index.tsx:150-166](), [packages/dashboard/src/lib/framework/extension-api/types/data-table.ts:34-44]()

---

## Example: Comprehensive Extension

The following code snippet demonstrates how multiple extension points are combined in a single plugin.

```tsx
import { defineDashboardExtension } from '@vendure/dashboard';

defineDashboardExtension({
    routes: [
        { path: '/reviews', component: ReviewList, navMenuItem: { sectionId: 'catalog', title: 'Reviews' } }
    ],
    pageBlocks: [{
        id: 'review-summary',
        component: ReviewSummaryBlock,
        location: { pageId: 'product-detail', column: 'side', position: { blockId: 'main-form', order: 'after' } }
    }],
    dataTables: [{
        pageId: 'product-list',
        bulkActions: [{ component: MyBulkActionComponent }]
    }]
});
```

**Sources:** [packages/dev-server/test-plugins/reviews/dashboard/index.tsx:19-186]()

---

# Page: UI Devkit

# UI Devkit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintrc.js](.eslintrc.js)
- [packages/admin-ui-plugin/src/plugin.ts](packages/admin-ui-plugin/src/plugin.ts)
- [packages/asset-server-plugin/index.ts](packages/asset-server-plugin/index.ts)
- [packages/asset-server-plugin/src/common.ts](packages/asset-server-plugin/src/common.ts)
- [packages/asset-server-plugin/src/plugin.ts](packages/asset-server-plugin/src/plugin.ts)
- [packages/asset-server-plugin/src/transform-image.spec.ts](packages/asset-server-plugin/src/transform-image.spec.ts)
- [packages/asset-server-plugin/src/transform-image.ts](packages/asset-server-plugin/src/transform-image.ts)
- [packages/asset-server-plugin/src/types.ts](packages/asset-server-plugin/src/types.ts)
- [packages/common/src/filter-async.spec.ts](packages/common/src/filter-async.spec.ts)
- [packages/common/src/normalize-string.spec.ts](packages/common/src/normalize-string.spec.ts)
- [packages/common/src/normalize-string.ts](packages/common/src/normalize-string.ts)
- [packages/common/src/omit.spec.ts](packages/common/src/omit.spec.ts)
- [packages/common/src/pick.spec.ts](packages/common/src/pick.spec.ts)
- [packages/common/src/unique.spec.ts](packages/common/src/unique.spec.ts)
- [packages/common/src/unique.ts](packages/common/src/unique.ts)
- [packages/core/src/api/common/is-field-resolver.ts](packages/core/src/api/common/is-field-resolver.ts)
- [packages/ui-devkit/rollup.config.mjs](packages/ui-devkit/rollup.config.mjs)
- [packages/ui-devkit/scaffold/angular.json](packages/ui-devkit/scaffold/angular.json)
- [packages/ui-devkit/scaffold/package.json](packages/ui-devkit/scaffold/package.json)
- [packages/ui-devkit/scaffold/src/app.routes.ts](packages/ui-devkit/scaffold/src/app.routes.ts)
- [packages/ui-devkit/scaffold/src/main.ts](packages/ui-devkit/scaffold/src/main.ts)
- [packages/ui-devkit/scaffold/src/tsconfig.app.json](packages/ui-devkit/scaffold/src/tsconfig.app.json)
- [packages/ui-devkit/scaffold/tsconfig.json](packages/ui-devkit/scaffold/tsconfig.json)
- [packages/ui-devkit/src/compiler/compile.ts](packages/ui-devkit/src/compiler/compile.ts)
- [packages/ui-devkit/src/compiler/constants.ts](packages/ui-devkit/src/compiler/constants.ts)
- [packages/ui-devkit/src/compiler/helpers.ts](packages/ui-devkit/src/compiler/helpers.ts)
- [packages/ui-devkit/src/compiler/index.ts](packages/ui-devkit/src/compiler/index.ts)
- [packages/ui-devkit/src/compiler/scaffold.ts](packages/ui-devkit/src/compiler/scaffold.ts)
- [packages/ui-devkit/src/compiler/translations.ts](packages/ui-devkit/src/compiler/translations.ts)
- [packages/ui-devkit/src/compiler/types.ts](packages/ui-devkit/src/compiler/types.ts)
- [packages/ui-devkit/src/compiler/utils.ts](packages/ui-devkit/src/compiler/utils.ts)

</details>



The UI Devkit is a library and tooling package for authoring custom extensions to Vendure's administrative interfaces. It provides a compiler that processes extension code, runtime APIs for interacting with the admin UI, and scaffolding utilities for creating new extensions. The UI Devkit enables developers to add custom routes, navigation sections, page blocks, and form components to both the legacy Angular Admin UI and the modern React Dashboard without modifying core code.

For information about using the Dashboard's extension API from the developer perspective, see [Dashboard Extension API](#6.2.2). For details about the Admin UI Plugin that serves extensions, see [Admin UI](#6).

## Package Architecture

The `@vendure/ui-devkit` package is organized into three primary areas: the client-side runtime APIs, the compiler tooling, and the scaffold templates used to generate new UI projects.

```mermaid
graph TB
    subgraph "ui-devkit-package" ["@vendure/ui-devkit Package"]
        Client["client/ (Runtime APIs)"]
        Compiler["compiler/ (Build Tooling)"]
        Scaffold["scaffold/ (Templates)"]
    end
    
    subgraph "Developer Workflow"
        ExtensionCode["Extension Source Code"]
        BuildProcess["compileUiExtensions()"]
        CompiledOutput["Static Assets + Manifest"]
    end
    
    subgraph "Runtime Environment"
        AdminUIPlugin["AdminUiPlugin (NestJS)"]
        Browser["Admin UI Browser App"]
    end
    
    ExtensionCode -->|imports| Client
    ExtensionCode -->|processed by| Compiler
    Scaffold -->|provides base for| BuildProcess
    
    Compiler -->|executes| BuildProcess
    BuildProcess -->|outputs to| CompiledOutput
    
    CompiledOutput -->|served by| AdminUIPlugin
    AdminUIPlugin -->|loads into| Browser
```

**Sources:** [packages/ui-devkit/src/compiler/compile.ts:36-38](), [packages/ui-devkit/src/compiler/scaffold.ts:35-57]()

## Compiler System

The UI Devkit compiler is responsible for taking a set of `Extension` definitions and producing a runnable Angular application. It handles the merging of translations, global styles, and the registration of lazy-loaded routes.

### Extension Types

The compiler recognizes several types of extensions defined in `packages/ui-devkit/src/compiler/types.ts`:

| Extension Type | Interface | Purpose |
| :--- | :--- | :--- |
| **Admin UI Extension** | `AdminUiExtension` | Adds Angular modules, routes, and providers [packages/ui-devkit/src/compiler/types.ts:130-131]() |
| **Translation** | `TranslationExtension` | Adds i18n JSON files for specific language codes [packages/ui-devkit/src/compiler/types.ts:18-35]() |
| **Static Asset** | `StaticAssetExtension` | Copies files to the `/static` directory [packages/ui-devkit/src/compiler/types.ts:44-51]() |
| **Global Styles** | `GlobalStylesExtension` | Adds CSS/Sass to the global stylesheet [packages/ui-devkit/src/compiler/types.ts:60-67]() |
| **Sass Overrides** | `SassVariableOverridesExtension` | Overrides Clarity Design System variables [packages/ui-devkit/src/compiler/types.ts:76-83]() |

### Compilation Pipeline

The `compileUiExtensions` function is the main entry point for the build process. It supports two modes: `runCompileMode` for production builds and `runWatchMode` for local development.

```mermaid
sequenceDiagram
    participant Dev as "Developer Code"
    participant Compiler as "compileUiExtensions()"
    participant Scaffold as "setupScaffold()"
    participant Process as "Spawn Build Process"
    participant FS as "File System (outputPath)"

    Dev->>Compiler: Call with UiExtensionCompilerOptions
    Compiler->>Scaffold: Prepare output directory
    Scaffold->>FS: deleteExistingExtensionModules()
    Scaffold->>FS: copyAdminUiSource() (from scaffold/ templates)
    Scaffold->>FS: copyExtensionModules() (copy source to /src/extensions)
    Scaffold->>FS: mergeExtensionTranslations()
    Scaffold->>FS: addGlobalStyles()
    Compiler->>Process: spawn(npm/yarn run build)
    Process->>FS: Write to /dist
    Compiler-->>Dev: Return AdminUiAppConfig
```

**Sources:** [packages/ui-devkit/src/compiler/compile.ts:36-56](), [packages/ui-devkit/src/compiler/scaffold.ts:35-57]()

## Scaffolding and File Generation

The compiler dynamically generates configuration files within the `outputPath` to integrate the extensions into the Angular framework.

### Module and Route Generation

The `copyExtensionModules` function generates two critical files in the scaffold:
1. `src/extension-routes.ts`: Contains the Angular `Routes` array for lazy-loaded modules [packages/ui-devkit/src/compiler/scaffold.ts:92-93]().
2. `src/shared-extensions.module.ts`: Imports shared modules and providers that must be available at the root level [packages/ui-devkit/src/compiler/scaffold.ts:94-95]().

### Global Style Merging

The `addGlobalStyles` function creates a `src/global-styles.scss` file. It ensures that `sassVariableOverrides` are imported first, followed by the base Admin UI styles, and finally any extension-specific global styles [packages/ui-devkit/src/compiler/scaffold.ts:126-163]().

**Sources:** [packages/ui-devkit/src/compiler/scaffold.ts:90-114](), [packages/ui-devkit/src/compiler/scaffold.ts:126-163]()

## Integration with Admin UI Plugin

The `AdminUiPlugin` in `@vendure/admin-ui-plugin` acts as the host for the compiled UI. It uses the `AdminUiAppConfig` returned by the compiler to locate the static assets and serve them.

```mermaid
graph LR
    subgraph "AdminUiPlugin.init()" ["AdminUiPlugin Initialization"]
        Config["AdminUiPluginOptions"]
        AppConfig["AdminUiAppConfig"]
    end

    subgraph "Express Middleware"
        Proxy["createProxyHandler()"]
        Static["express.static()"]
    end

    Config -->|contains| AppConfig
    AppConfig -->|path| Static
    Config -->|port/route| Proxy
```

The plugin also handles the overwriting of `vendure-ui-config.json` and `index.html`'s `baseHref` at runtime to match the plugin's configuration [packages/admin-ui-plugin/src/plugin.ts:184-195]().

**Sources:** [packages/admin-ui-plugin/src/plugin.ts:156-171](), [packages/admin-ui-plugin/src/plugin.ts:184-195]()

## Development Mode and Watcher

When `devMode` is enabled in `UiExtensionCompilerOptions`, the compiler starts an Angular development server and initializes a file watcher using `chokidar`.

1. **Watch Port**: Defaults to `4200` [packages/ui-devkit/src/compiler/compile.ts:46]().
2. **File Watching**: The compiler watches the `extensionPath` of all extensions, as well as static assets and global style files [packages/ui-devkit/src/compiler/compile.ts:164-195]().
3. **Hot Reloading**: While the Angular CLI handles HMR for the internal scaffold files, the Devkit's watcher ensures that changes in the external `extensionPath` are synced into the scaffold directory, triggering a re-compile by the Angular dev server [packages/ui-devkit/src/compiler/compile.ts:111-162]().

**Sources:** [packages/ui-devkit/src/compiler/compile.ts:44-49](), [packages/ui-devkit/src/compiler/compile.ts:111-162]()

## Key Classes and Interfaces

### UiExtensionCompilerOptions
The configuration object passed to `compileUiExtensions`.
- `outputPath`: Where the scaffolded app will be built [packages/ui-devkit/src/compiler/types.ts:15]() (referenced in `compile.ts`).
- `extensions`: Array of `Extension` objects [packages/ui-devkit/src/compiler/types.ts:3]().
- `devMode`: Boolean to enable watch mode [packages/ui-devkit/src/compiler/compile.ts:39]().

### AdminUiExtension
The primary interface for adding logic to the UI.
- `extensionPath`: Absolute path to the source code [packages/ui-devkit/src/compiler/types.ts:145]().
- `ngModules`: (Deprecated) Angular modules to load [packages/ui-devkit/src/compiler/types.ts:154]().
- `providers`: Array of paths to files exporting shared providers (nav items, custom inputs) [packages/ui-devkit/src/compiler/types.ts:161]().
- `routes`: Array of `UiExtensionRouteDefinition` for lazy-loading [packages/ui-devkit/src/compiler/types.ts:168]().

**Sources:** [packages/ui-devkit/src/compiler/types.ts:3-170](), [packages/ui-devkit/src/compiler/compile.ts:36-56]()

---

# Page: Development Guide

# Development Guide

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
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/docs/reference/dashboard/components/facet-value-faceted-filter.mdx](docs/docs/reference/dashboard/components/facet-value-faceted-filter.mdx)
- [docs/docs/reference/dashboard/components/facet-value-selector.mdx](docs/docs/reference/dashboard/components/facet-value-selector.mdx)
- [docs/docs/reference/dashboard/hooks/use-facet-value-browser.mdx](docs/docs/reference/dashboard/hooks/use-facet-value-browser.mdx)
- [docs/docs/reference/dashboard/list-views/data-table.mdx](docs/docs/reference/dashboard/list-views/data-table.mdx)
- [e2e-common/test-config.ts](e2e-common/test-config.ts)
- [packages/admin-ui/README.md](packages/admin-ui/README.md)
- [packages/admin-ui/scripts/extract-translations.js](packages/admin-ui/scripts/extract-translations.js)
- [packages/create/templates/vite.config.hbs](packages/create/templates/vite.config.hbs)
- [packages/dashboard/.gitignore](packages/dashboard/.gitignore)
- [packages/dashboard/e2e/fixtures/custom-history-entry-plugin.ts](packages/dashboard/e2e/fixtures/custom-history-entry-plugin.ts)
- [packages/dashboard/e2e/global-setup.ts](packages/dashboard/e2e/global-setup.ts)
- [packages/dashboard/e2e/playwright.config.ts](packages/dashboard/e2e/playwright.config.ts)
- [packages/dashboard/e2e/tests/catalog/custom-fields.spec.ts](packages/dashboard/e2e/tests/catalog/custom-fields.spec.ts)
- [packages/dashboard/e2e/tests/catalog/product-list.spec.ts](packages/dashboard/e2e/tests/catalog/product-list.spec.ts)
- [packages/dashboard/e2e/tests/sales/orders.spec.ts](packages/dashboard/e2e/tests/sales/orders.spec.ts)
- [packages/dashboard/e2e/utils/vendure-admin-client.ts](packages/dashboard/e2e/utils/vendure-admin-client.ts)
- [packages/dashboard/scripts/check-i18n-sync.sh](packages/dashboard/scripts/check-i18n-sync.sh)
- [packages/dashboard/src/app/routes/_authenticated/_product-variants/product-variants.tsx](packages/dashboard/src/app/routes/_authenticated/_product-variants/product-variants.tsx)
- [packages/dashboard/src/app/routes/_authenticated/_products/products.tsx](packages/dashboard/src/app/routes/_authenticated/_products/products.tsx)
- [packages/dashboard/src/lib/components/data-table/data-table-facet-value-faceted-filter.tsx](packages/dashboard/src/lib/components/data-table/data-table-facet-value-faceted-filter.tsx)
- [packages/dashboard/src/lib/components/shared/facet-value-selector.tsx](packages/dashboard/src/lib/components/shared/facet-value-selector.tsx)
- [scripts/publish-to-verdaccio.sh](scripts/publish-to-verdaccio.sh)

</details>



This guide provides comprehensive instructions for developers who want to contribute to the Vendure core framework and its official plugins. It covers the complete development workflow from initial setup through testing, building, and contributing changes back to the project.

For instructions on building a project *using* Vendure (rather than developing Vendure itself), see the Getting Started documentation at https://docs.vendure.io. For specific development tasks like setting up your environment or running tests, see the child sections: [Getting Started](#7.1), [Project Structure](#7.2), [Building and Compilation](#7.3), [Testing](#7.4), [Code Generation](#7.5), [CI/CD Pipeline](#7.6), [Contributing](#7.7), and [Vendure CLI](#7.8).

## Development Environment Overview

Vendure is organized as a Lerna-managed monorepo containing multiple packages that must be built and tested together. The development workflow involves working across these packages simultaneously using workspace-aware tooling.

### Monorepo Architecture

```mermaid
graph TB
    subgraph "Root Workspace"
        Root["package.json<br/>version: 0.0.0<br/>private: true"]
        Lerna["lerna.json<br/>version: 3.5.2<br/>npmClient: npm"]
    end
    
    subgraph "Core Packages"
        Common["@vendure/common<br/>packages/common"]
        Core["@vendure/core<br/>packages/core"]
    end
    
    subgraph "UI Packages"
        AdminUI["@vendure/admin-ui<br/>packages/admin-ui"]
        Dashboard["@vendure/dashboard<br/>packages/dashboard"]
        UIDevkit["@vendure/ui-devkit<br/>packages/ui-devkit"]
    end
    
    subgraph "Plugin Packages"
        AdminUIPlugin["@vendure/admin-ui-plugin<br/>packages/admin-ui-plugin"]
        AssetServer["@vendure/asset-server-plugin<br/>packages/asset-server-plugin"]
        Email["@vendure/email-plugin<br/>packages/email-plugin"]
        Elasticsearch["@vendure/elasticsearch-plugin<br/>packages/elasticsearch-plugin"]
    end
    
    subgraph "Development Tools"
        DevServer["dev-server<br/>packages/dev-server<br/>private: true"]
        Create["@vendure/create<br/>packages/create"]
        Testing["@vendure/testing<br/>packages/testing"]
    end
    
    Root -->|manages| Lerna
    Lerna -->|version sync| Common
    Lerna -->|version sync| Core
    Lerna -->|version sync| AdminUI
    Lerna -->|version sync| Dashboard
    
    Core -.depends on.-> Common
    AdminUI -.depends on.-> Core
    AdminUI -.depends on.-> Common
    AdminUIPlugin -.depends on.-> AdminUI
    AssetServer -.depends on.-> Core
    DevServer -.depends on.-> Core
    DevServer -.depends on.-> AdminUIPlugin
```

**Sources:** [package.json:1-118](), [README.md:33-43](), [CLAUDE.md:1-4]()

The root `package.json` defines a workspace with `"private": true` and contains development dependencies for the entire monorepo. Individual packages have their own `package.json` files defining build scripts, dependencies, and publish configurations.

## Development Workflow

### Watch Mode Development

```mermaid
graph LR
    subgraph "Developer Actions"
        Edit["Edit Source Files<br/>*.ts, *.graphql"]
    end
    
    subgraph "Compilation Layer"
        TSC["tsc --watch<br/>TypeScript Compiler"]
        CopyStatic["copy-static.ts<br/>Asset Copying"]
    end
    
    subgraph "Development Server"
        DevServerMain["dev-server/index.ts<br/>Main Server Process"]
        DevServerWorker["dev-server/index-worker.ts<br/>Worker Process"]
    end
    
    subgraph "Runtime"
        API["GraphQL API<br/>localhost:3000"]
        AdminUI["Admin UI<br/>localhost:3000/admin"]
    end
    
    Edit -->|triggers| TSC
    Edit -->|triggers| CopyStatic
    TSC -->|dist/ output| DevServerMain
    TSC -->|dist/ output| DevServerWorker
    CopyStatic -->|assets| DevServerMain
    DevServerMain --> API
    DevServerMain --> AdminUI
```

**Sources:** [CLAUDE.md:5-16](), [CONTRIBUTING.md:184-248]()

For active development, the typical workflow uses two terminal windows:

**Terminal 1** - Watch the package being modified:
```bash
cd packages/<package-name>
npm run watch
```

The `watch` script in most packages runs `tsc --watch`, which continuously compiles TypeScript as you make changes. When editing `@vendure/core`, it is often necessary to watch `@vendure/common` simultaneously using `npm run watch:core-common`.

**Terminal 2** - Run the development server:
```bash
cd packages/dev-server
npm run dev
```

The dev-server imports packages via TypeScript paths, meaning rebuilds are picked up upon restarting the server process.

**Sources:** [CLAUDE.md:5-16](), [CONTRIBUTING.md:209-248]()

### Build Process

Building all packages from the root:
```bash
npm run build
```

This executes `lerna run build` which runs the `build` script in each package's `package.json`. Most packages follow a pattern of cleaning the `dist` or `lib` directory, compiling TypeScript via `tsconfig.build.json`, and copying static assets like GraphQL schemas or i18n files.

**Sources:** [CONTRIBUTING.md:106-113](), [CLAUDE.md:7-8]()

## Testing Infrastructure

### Testing Strategy Overview

| Test Type | Tool | Scope | Location | Execution |
|-----------|------|-------|----------|-----------|
| Unit Tests | Vitest | Individual functions/classes | `**/*.spec.ts` | `npm run test` |
| E2E Tests | Vitest + @vendure/testing | Full API integration | `packages/*/e2e/*.e2e-spec.ts` | `npm run e2e` |
| Dashboard E2E | Playwright | UI interaction tests | `packages/dashboard/e2e/` | `npm run e2e:pw` |
| Smoke Tests | Custom Node Script | Post-install validation | `.github/workflows/scripts/smoke-tests.js` | CI workflow |

**Sources:** [CONTRIBUTING.md:19-20](), [CLAUDE.md:17-41](), [.github/workflows/build_and_test.yml:47-64](), [.github/workflows/scripts/smoke-tests.js:1-10]()

### E2E Test Configuration

```mermaid
graph TB
    subgraph "Test Configuration"
        EnvVar["Environment Variable<br/>DB=sqljs|postgres|mysql|mariadb"]
        TestConfig["e2e-common/test-config.ts<br/>testConfig function"]
        Initializers["Database Initializers<br/>SqljsInitializer<br/>PostgresInitializer<br/>MysqlInitializer"]
    end
    
    subgraph "Test Databases"
        SQLite["SQLite in-memory<br/>sql.js"]
        Postgres["PostgreSQL<br/>localhost:5432"]
        MySQL["MySQL<br/>localhost:3306"]
        MariaDB["MariaDB<br/>localhost:3306"]
    end
    
    subgraph "Test Execution"
        VitestConfig["vitest.config.mts<br/>Test Runner Config"]
        CreateEnv["createTestEnvironment<br/>@vendure/testing"]
        TestSpec["*.e2e-spec.ts<br/>Test Files"]
    end
    
    EnvVar --> TestConfig
    TestConfig --> Initializers
    Initializers --> SQLite
    Initializers --> Postgres
    Initializers --> MySQL
    Initializers --> MariaDB
    
    TestConfig --> CreateEnv
    VitestConfig --> CreateEnv
    CreateEnv --> TestSpec
```

**Sources:** [e2e-common/test-config.ts:1-139](), [.github/workflows/build_and_test.yml:148-230]()

The E2E testing infrastructure is configured in `e2e-common/test-config.ts` which merges `defaultTestConfig` from `@vendure/testing` with database-specific connection options. The database type is controlled by the `DB` environment variable. Port allocation for parallel test execution is handled by `getBasePort()` and `getIndexOfTestFileInParentDir()` to ensure unique ports for concurrent package tests.

**Sources:** [e2e-common/test-config.ts:37-64](), [e2e-common/test-config.ts:105-139]()

## CI/CD Pipeline Architecture

### GitHub Actions Workflow Overview

The Vendure CI/CD pipeline consists of several key workflows that ensure code quality and installation reliability.

**1. Build & Test Workflow** ([.github/workflows/build_and_test.yml:1-34]()):
- **Codegen**: Runs GraphQL type generation.
- **Unit Tests**: Executes the unit test suite across Node 20.x, 22.x, and 24.x.
- **E2E Tests**: Matrix testing across multiple databases (SQLjs, MariaDB, MySQL, Postgres) and Node versions.
- **Dashboard E2E**: Sharded Playwright tests for the React-based dashboard.

**2. Publish & Install Workflow** ([.github/workflows/publish_and_install.yml:1-33]()):
- **Build & Publish**: Builds all packages and publishes them to a local **Verdaccio** registry.
- **Test Installation**: Validates `@vendure/create` by installing the published packages into a fresh app and running smoke tests.
- **Dashboard Smoke Test**: Uses Playwright to verify the dashboard loads and login works in the newly installed application.

**Sources:** [.github/workflows/build_and_test.yml:34-174](), [.github/workflows/publish_and_install.yml:31-137](), [.github/workflows/scripts/dashboard-tests.js:7-171]()

## Development Tools and Scripts

### Local Publishing with Verdaccio

For testing the complete installation process locally without publishing to npm, Vendure uses Verdaccio:

```bash
# In one terminal
npx verdaccio --config .github/workflows/verdaccio/config.yaml

# In another terminal
./scripts/publish-to-verdaccio.sh
```

The `publish-to-verdaccio.sh` script iterates through all core packages and publishes them to the local registry at `http://localhost:4873/`.

**Sources:** [scripts/publish-to-verdaccio.sh:1-33](), [.github/workflows/verdaccio/config.yaml:1-78]()

### AI-Assisted Development

Vendure includes a `CLAUDE.md` file that provides rules and context for AI assistants like Claude. It covers development workflows, testing patterns (specifically for the Dashboard), and common "gotchas" like stale Vite builds.

**Sources:** [CLAUDE.md:1-53]()

## Contribution Workflow

### Branch Strategy

- `master`: Bug fixes (default PR target).
- `minor`: New features.
- `major`: Breaking changes.

**Sources:** [CLAUDE.md:42-48](), [CONTRIBUTING.md:313-322]()

### Pull Request Process

1. **Fork and Clone**: Create a fork and clone it locally.
2. **Setup**: Run `npm install` and `npm run build`.
3. **Infrastructure**: Start required services via `docker-compose up -d`.
4. **Populate**: Run `npm run populate` in `packages/dev-server`.
5. **Develop**: Make changes and verify with tests.
6. **Submit**: Ensure commit messages follow the conventional format and link to relevant issues.

**Sources:** [CONTRIBUTING.md:29-173](), [README.md:56-62]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)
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
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/docs/guides/core-concepts/money/index.mdx](docs/docs/guides/core-concepts/money/index.mdx)
- [docs/docs/guides/getting-started/graphql-intro/index.mdx](docs/docs/guides/getting-started/graphql-intro/index.mdx)
- [docs/docs/guides/getting-started/installation/app-screens.webp](docs/docs/guides/getting-started/installation/app-screens.webp)
- [docs/docs/guides/getting-started/try-the-api/index.mdx](docs/docs/guides/getting-started/try-the-api/index.mdx)
- [docs/docs/guides/storefront/active-order/index.mdx](docs/docs/guides/storefront/active-order/index.mdx)
- [docs/docs/guides/storefront/connect-api/index.mdx](docs/docs/guides/storefront/connect-api/index.mdx)
- [docs/docs/guides/storefront/listing-products/index.mdx](docs/docs/guides/storefront/listing-products/index.mdx)
- [docs/docs/guides/storefront/navigation-menu/index.mdx](docs/docs/guides/storefront/navigation-menu/index.mdx)
- [docs/docs/guides/storefront/storefront-starters/index.mdx](docs/docs/guides/storefront/storefront-starters/index.mdx)
- [docs/docs/guides/storefront/storefront-starters/next-storefront.webp](docs/docs/guides/storefront/storefront-starters/next-storefront.webp)
- [e2e-common/test-config.ts](e2e-common/test-config.ts)
- [packages/admin-ui/README.md](packages/admin-ui/README.md)
- [packages/admin-ui/scripts/extract-translations.js](packages/admin-ui/scripts/extract-translations.js)
- [packages/core/src/entity/entity-id.decorator.ts](packages/core/src/entity/entity-id.decorator.ts)
- [packages/create/src/constants.ts](packages/create/src/constants.ts)
- [packages/create/src/create-vendure-app.ts](packages/create/src/create-vendure-app.ts)
- [packages/create/src/gather-user-responses.ts](packages/create/src/gather-user-responses.ts)
- [packages/create/src/helpers.ts](packages/create/src/helpers.ts)
- [packages/create/src/types.ts](packages/create/src/types.ts)
- [packages/create/templates/.env.hbs](packages/create/templates/.env.hbs)
- [packages/create/templates/Dockerfile.hbs](packages/create/templates/Dockerfile.hbs)
- [packages/create/templates/docker-compose.hbs](packages/create/templates/docker-compose.hbs)
- [packages/create/templates/environment.d.hbs](packages/create/templates/environment.d.hbs)
- [packages/create/templates/gitignore.template](packages/create/templates/gitignore.template)
- [packages/create/templates/index-worker.hbs](packages/create/templates/index-worker.hbs)
- [packages/create/templates/index.hbs](packages/create/templates/index.hbs)
- [packages/create/templates/monorepo/root-gitignore.template](packages/create/templates/monorepo/root-gitignore.template)
- [packages/create/templates/monorepo/root-package.json.hbs](packages/create/templates/monorepo/root-package.json.hbs)
- [packages/create/templates/monorepo/root-readme.hbs](packages/create/templates/monorepo/root-readme.hbs)
- [packages/create/templates/monorepo/storefront-env.hbs](packages/create/templates/monorepo/storefront-env.hbs)
- [packages/create/templates/readme.hbs](packages/create/templates/readme.hbs)
- [packages/create/templates/tsconfig.template.json](packages/create/templates/tsconfig.template.json)
- [packages/create/templates/vendure-config.hbs](packages/create/templates/vendure-config.hbs)
- [packages/create/templates/vite.config.hbs](packages/create/templates/vite.config.hbs)
- [packages/dashboard/scripts/check-i18n-sync.sh](packages/dashboard/scripts/check-i18n-sync.sh)
- [packages/dev-server/index-worker.ts](packages/dev-server/index-worker.ts)
- [packages/dev-server/index.ts](packages/dev-server/index.ts)
- [scripts/publish-to-verdaccio.sh](scripts/publish-to-verdaccio.sh)

</details>



This page explains how to set up the Vendure monorepo for local development. This guide is for contributors who want to develop Vendure core, plugins, or the Admin UI. If you want to build a project _using_ Vendure as a dependency, see the [official installation guide](https://docs.vendure.io/guides/getting-started/installation/) instead.

For information about the project structure after setup, see [Project Structure](#7.2). For details about building and compilation, see [Building and Compilation](#7.3). For testing instructions, see [Testing](#7.4).

---

## Prerequisites

Before beginning, ensure you have the following installed:

| Tool | Minimum Version | Purpose |
|------|----------------|---------|
| **Node.js** | 20.x or higher | Runtime environment (22.x recommended) |
| **npm** | Bundled with Node.js | Package manager |
| **Docker** | Latest stable | Database containers (MariaDB, PostgreSQL, etc.) |
| **Git** | Latest stable | Version control |

Sources: [packages/create/src/constants.ts:21](), [.github/workflows/publish_and_install.yml:42](), [CONTRIBUTING.md:93-105]()

---

## Repository Setup

### Creating a Fork and Local Clone

**Fork the repository** on GitHub by navigating to [github.com/vendurehq/vendure](https://github.com/vendurehq/vendure) and clicking the "Fork" button.

**Clone your fork locally:**

```bash
git clone https://github.com/YOUR-USERNAME/vendure.git
cd vendure
```

**Add the upstream remote:**

```bash
git remote add upstream https://github.com/vendurehq/vendure.git
```

This allows you to pull updates from the original repository.

Sources: [CONTRIBUTING.md:29-51]()

---

## Installation Process

### Setup Workflow

```mermaid
graph TB
    Clone["git clone<br/>vendure repository"]
    NpmInstall["npm install<br/>Install root dependencies<br/>+ Lerna workspace setup"]
    Build["npm run build<br/>Compile all packages"]
    Docker["docker-compose up -d mariadb<br/>Start database container"]
    Populate["cd packages/dev-server<br/>npm run populate<br/>Seed test data"]
    DevServer["npm run dev<br/>Start Vendure server"]
    
    Clone --> NpmInstall
    NpmInstall --> Build
    Build --> Docker
    Docker --> Populate
    Populate --> DevServer
    
    DevServer --> AdminUI["Access Admin UI<br/>http://localhost:3000/admin"]
    DevServer --> ShopAPI["Shop API<br/>http://localhost:3000/shop-api"]
    DevServer --> AdminAPI["Admin API<br/>http://localhost:3000/admin-api"]
```

Sources: [CONTRIBUTING.md:92-183]()

### Step 1: Install Dependencies

From the repository root, install all dependencies:

```bash
npm install
```

This command installs root-level dependencies and sets up the Lerna monorepo workspace. The root directory contains build-related dependencies for tasks including building docs, generating TypeScript types from GraphQL schemas, and linting.

Sources: [CONTRIBUTING.md:96-105]()

### Step 2: Build All Packages

Build all packages in the monorepo:

```bash
npm run build
```

This command compiles TypeScript code, builds the Admin UI application, and copies necessary assets. This process can take a few minutes as it processes the entire monorepo.

Sources: [CONTRIBUTING.md:107-113]()

### Step 3: Start Database Infrastructure

All infrastructure is defined in `docker-compose.yml` at the repository root. Start the MariaDB database (the default for the dev-server):

```bash
docker-compose up -d mariadb
```

**Available database options:**

| Database | Container Name | Default Port |
|----------|---------------|--------------|
| MariaDB | `mariadb` | 3306 |
| MySQL | `mysql_8` | 3306 |
| PostgreSQL | `postgres_16` | 5432 |
| SQLite | N/A (File-based) | N/A |

For plugin development requiring additional services:

```bash
# Elasticsearch (for elasticsearch-plugin)
docker-compose up -d elasticsearch

# Redis (for job-queue-plugin with BullMQ)
docker-compose up -d redis
```

Sources: [CONTRIBUTING.md:115-129](), [e2e-common/test-config.ts:106-139]()

### Step 4: Populate Test Data

Navigate to the dev-server package and seed the database with sample data:

```bash
cd packages/dev-server
npm run populate
```

By default, this uses **MySQL/MariaDB**. To use **PostgreSQL**, run the `postgres_16` container and set the `DB` environment variable:

```bash
DB=postgres npm run populate
```

Sources: [CONTRIBUTING.md:132-165]()

### Step 5: Run the Development Server

Start the Vendure server:

```bash
cd packages/dev-server
npm run dev
```

The dev-server will start and display available endpoints for the Shop API, Admin API, GraphiQL interfaces, and the Admin UI.

```mermaid
graph LR
    subgraph "Vendure Processes"
        DevServer["dev-server process<br/>packages/dev-server/index.ts"]
        Worker["Worker process<br/>packages/dev-server/index-worker.ts"]
    end
    
    DevServer --> ShopAPI["Shop API<br/>/shop-api"]
    DevServer --> AdminAPI["Admin API<br/>/admin-api"]
    DevServer --> GraphiQL["GraphiQL UI<br/>/graphiql"]
    DevServer --> AdminUI["Admin UI<br/>/admin"]
    
    DevServer -. "Job Queue" .-> Worker
    DevServer --> DB[("Database<br/>TypeORM Connection")]
```

Sources: [CONTRIBUTING.md:167-177](), [packages/dev-server/index.ts:1-50](), [packages/dev-server/index-worker.ts:1-30]()

---

## Accessing the Development Environment

### Admin UI

Navigate to [http://localhost:3000/admin](http://localhost:3000/admin)

**Default credentials:**
- Username: `superadmin`
- Password: `superadmin`

### GraphQL APIs

| API | Endpoint | Purpose |
|-----|----------|---------|
| **Shop API** | `http://localhost:3000/shop-api` | Customer-facing operations |
| **Admin API** | `http://localhost:3000/admin-api` | Administrative operations |

### GraphiQL Interface

Access the interactive GraphQL playground at [http://localhost:3000/graphiql](http://localhost:3000/graphiql) for testing queries and mutations.

Sources: [CONTRIBUTING.md:175-183]()

---

## Development Workflow

### Watch Mode for Active Development

For active development on specific packages, use watch mode to automatically recompile on file changes.

**Terminal 1 - Watch changes to a package:**
```bash
cd packages/email-plugin
npm run watch
```

**Terminal 2 - Dev server:**
```bash
cd packages/dev-server
npm run dev
```

When you make changes in Terminal 1, wait for the compilation to finish, then restart the dev-server in Terminal 2 to see the changes.

Sources: [CONTRIBUTING.md:211-248]()

### Package Structure During Development

```mermaid
graph TB
    subgraph "Monorepo Packages"
        Common["@vendure/common<br/>packages/common"]
        Core["@vendure/core<br/>packages/core"]
        AdminUI["@vendure/admin-ui<br/>packages/admin-ui"]
        Create["@vendure/create<br/>packages/create"]
    end
    
    subgraph "Plugins"
        AssetServer["@vendure/asset-server-plugin"]
        EmailPlugin["@vendure/email-plugin"]
        Dashboard["@vendure/dashboard"]
    end
    
    subgraph "Development"
        DevServer["dev-server<br/>packages/dev-server"]
    end
    
    Core --> Common
    AssetServer --> Core
    EmailPlugin --> Core
    Dashboard --> Core
    DevServer --> Core
    DevServer --> Dashboard
```

Sources: [scripts/publish-to-verdaccio.sh:17-32]()

---

## Working with the Admin UI

### Running Admin UI in Development Mode

If you are making changes to the Admin UI itself, run it independently from the dev-server to enable hot module replacement:

```bash
cd packages/admin-ui
npm run dev
```

This starts a separate development server at [http://localhost:4200](http://localhost:4200). You can log in with the default `superadmin`/`superadmin` credentials.

Sources: [CONTRIBUTING.md:186-204]()

---

## Verifying Installation

### Running Tests

Verify the installation by running unit tests:

```bash
npm run test
```

For end-to-end tests (which require a database and Redis):

```bash
npm run e2e
```

E2E tests use `SqljsInitializer` (SQLite) by default unless the `DB` environment variable is set to `postgres`, `mysql`, or `mariadb`.

Sources: [.github/workflows/build_and_test.yml:64,173](), [e2e-common/test-config.ts:32-35,106-139]()

### Health Check Verification

The Vendure server includes smoke tests to verify it starts correctly. The smoke test script attempts to connect to the server and verify basic availability.

Sources: [.github/workflows/scripts/smoke-tests.js:1-136]()

---

## Troubleshooting

### Sharp Module Errors

**Issue:** `Error: Could not load the "sharp" module` when running the server.

**Solution:** 
- Ensure Node version is `^18.17.0`, `^20.3.0`, or `>=21.0.0`.
- If the issue persists, install sharp manually for your architecture: `npm install sharp --os [os] --cpu [arch]`.

Sources: [packages/create/templates/readme.hbs:142-148]()

### Database Connection Failures

**Issue:** Cannot connect to database during `npm run populate`.

**Solution:** 
1. Verify Docker containers are running: `docker ps`.
2. Check if the database host/port in your environment matches the container settings.
3. For PostgreSQL, ensure the `DB=postgres` variable is exported.

Sources: [CONTRIBUTING.md:144-165]()

---

## Next Steps

After successfully setting up the development environment:

- **Learn the project structure:** See [Project Structure](#7.2) for details about directory organization.
- **Start developing:** Follow [Development Guide](#7) guidelines for making changes.
- **Run code generation:** See [Code Generation](#7.5) for generating GraphQL types.
- **Write tests:** Refer to [Testing](#7.4) for unit and E2E test patterns.

For questions or help, join the [Vendure Discord community](https://vendure.io/community).

Sources: [README.md:45-50]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lerna.json](lerna.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/admin-ui-plugin/package.json](packages/admin-ui-plugin/package.json)
- [packages/admin-ui/package.json](packages/admin-ui/package.json)
- [packages/asset-server-plugin/package.json](packages/asset-server-plugin/package.json)
- [packages/common/package.json](packages/common/package.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/create/package.json](packages/create/package.json)
- [packages/dashboard/package.json](packages/dashboard/package.json)
- [packages/dev-server/package.json](packages/dev-server/package.json)
- [packages/email-plugin/package.json](packages/email-plugin/package.json)
- [packages/graphiql-plugin/package.json](packages/graphiql-plugin/package.json)
- [packages/testing/package.json](packages/testing/package.json)
- [packages/ui-devkit/package.json](packages/ui-devkit/package.json)

</details>



This page documents the directory structure, key files, and package organization within the Vendure monorepo. Vendure is organized as a Lerna-managed monorepo with all packages located under `packages/` and shared development infrastructure at the root level.

## Root Directory Layout

The root directory contains configuration for the entire monorepo, including workspace definitions, CI/CD pipelines, and shared development tools.

### Root Directory Tree

```mermaid
graph TB
    Root["/ (root)"]
    
    Root --> Packages["packages/<br/>All publishable packages"]
    Root --> E2E["e2e-common/<br/>Shared E2E test utilities"]
    Root --> GH[".github/<br/>CI/CD workflows"]
    Root --> LernaJSON["lerna.json<br/>Monorepo config"]
    Root --> PackageJSON["package.json<br/>Root workspace config"]
    Root --> LockJSON["package-lock.json<br/>Dependency lock"]
    
    Packages --> Core["@vendure/core"]
    Packages --> Common["@vendure/common"]
    Packages --> AdminUI["@vendure/admin-ui"]
    Packages --> Dashboard["@vendure/dashboard"]
    Packages --> Plugins["Plugin packages"]
```

**Sources:** [lerna.json:1-11](), [package.json:1-74](), [package-lock.json:1-74]()

### Key Root Files

| File | Purpose | Line Reference |
|------|---------|----------------|
| `lerna.json` | Monorepo version management and package glob patterns. | [lerna.json:1-11]() |
| `package.json` | Root workspace configuration, shared dev dependencies, and engines. | [package.json:1-74]() |
| `package-lock.json` | Locked dependency tree for the entire monorepo. | [package-lock.json:1-74]() |
| `.github/workflows/` | CI/CD pipelines for build, test, and publishing. | [package-lock.json:20-21]() |

**Sources:** [lerna.json:1-11](), [package.json:1-74](), [package-lock.json:1-74]()

## Package Organization

All packages are located in `packages/` and managed by Lerna with synchronized versioning at 3.6.0.

```mermaid
graph LR
    subgraph "Core Framework"
        Common["@vendure/common<br/>packages/common"]
        Core["@vendure/core<br/>packages/core"]
    end
    
    subgraph "UI & Dashboard"
        AdminUI["@vendure/admin-ui<br/>packages/admin-ui"]
        Dashboard["@vendure/dashboard<br/>packages/dashboard"]
        UIDevkit["@vendure/ui-devkit<br/>packages/ui-devkit"]
    end
    
    subgraph "Official Plugins"
        AdminUIPlugin["@vendure/admin-ui-plugin"]
        AssetServer["@vendure/asset-server-plugin"]
        Email["@vendure/email-plugin"]
    end
    
    subgraph "Development Tools"
        DevServer["dev-server"]
        Testing["@vendure/testing"]
        Create["@vendure/create"]
    end
    
    Core --> Common
    AdminUI --> Core
    Dashboard --> Core
    UIDevkit --> AdminUI
    AdminUIPlugin --> AdminUI
    AssetServer --> Core
    Email --> Core
    DevServer --> Core
    Testing --> Common
    Create --> Common
```

**Sources:** [lerna.json:2-3](), [packages/core/package.json:52](), [packages/admin-ui/package.json:56](), [packages/dev-server/package.json:22-26]()

## Core Packages

### @vendure/common
**Location:** `packages/common/`  
Shared types and utilities used across the entire ecosystem. It contains the generated GraphQL TypeScript types and fundamental logic.

*   **Entry Point:** `lib/index.js` [packages/common/package.json:26]()
*   **Build Output:** `lib/` [packages/common/package.json:23]()
*   **Script:** `npm run build` executes `tsc -p ./tsconfig.build.json` [packages/common/package.json:12]()

### @vendure/core
**Location:** `packages/core/`  
The primary backend framework built on NestJS, TypeORM, and GraphQL.

*   **Entry Point:** `dist/index.js` [packages/core/package.json:36]()
*   **CLI Entry:** `cli/` [packages/core/package.json:40]()
*   **Build Process:**
    1.  Compiles main source: `tsc -p ./build/tsconfig.build.json` [packages/core/package.json:24]()
    2.  Compiles CLI: `tsc -p ./build/tsconfig.cli.json` [packages/core/package.json:24]()
    3.  Copies static assets: `ts-node build/copy-static.ts build` [packages/core/package.json:24]()

**Sources:** [packages/common/package.json:1-33](), [packages/core/package.json:1-118]()

## Plugin Packages

Official plugins provide modular extensions to the core functionality. They typically follow a standard directory structure: `src/` for source and `lib/` for compiled output.

| Package | Purpose | Key Dependencies |
|---------|---------|------------------|
| `@vendure/admin-ui-plugin` | Serves the Admin UI and provides extension points. | `express`, `date-fns` [packages/admin-ui-plugin/package.json:35-39]() |
| `@vendure/asset-server-plugin` | Handles image processing and storage (S3/Local). | `sharp`, `file-type` [packages/asset-server-plugin/package.json:41-43]() |
| `@vendure/email-plugin` | Manages transactional emails via MJML/Handlebars. | `mjml`, `handlebars`, `nodemailer` [packages/email-plugin/package.json:32-34]() |

**Sources:** [packages/admin-ui-plugin/package.json:1-41](), [packages/asset-server-plugin/package.json:1-46](), [packages/email-plugin/package.json:1-47]()

## UI and Dashboard Packages

### @vendure/admin-ui (Legacy Angular)
**Location:** `packages/admin-ui/`  
An Angular 19-based administration interface using the Clarity Design System.

*   **Build Targets:** `ng build vendure-admin-lib` for the library and `ng build vendure-admin` for the application [packages/admin-ui/package.json:12-13]().
*   **Dependencies:** Heavy reliance on `@angular/*`, `@clr/*`, and `apollo-angular` [packages/admin-ui/package.json:36-58]().

### @vendure/dashboard (Modern React)
**Location:** `packages/dashboard/`  
A modern React 19-based dashboard. It uses `gql.tada` for type-safe GraphQL operations and `vite` for the build pipeline.

**Sources:** [packages/admin-ui/package.json:1-121](), [packages/dashboard/package.json:1-10]()

### @vendure/ui-devkit
**Location:** `packages/ui-devkit/`  
Tools for compiling and scaffolding Admin UI extensions.

*   **Compiler:** Uses `@angular/compiler-cli` to build UI extensions [packages/ui-devkit/package.json:42]().
*   **Client API:** Provides the `client/index.js` entry point for UI logic [packages/ui-devkit/package.json:23]().

**Sources:** [packages/ui-devkit/package.json:1-65]()

## Development and Testing Tools

### dev-server
**Location:** `packages/dev-server/`  
A local development environment that runs the Vendure server and worker concurrently.

*   **Scripts:** `npm run dev` starts both the server and worker using `concurrently` [packages/dev-server/package.json:13]().
*   **Database Population:** `npm run populate` uses `populate-dev-server.ts` to seed the database [packages/dev-server/package.json:8]().

### @vendure/testing
**Location:** `packages/testing/`  
Utilities for writing and running E2E tests.

*   **Functionality:** Provides database initializers and GraphQL testing clients [packages/testing/package.json:4-8]().
*   **Dependencies:** `faker` for data generation and `node-fetch` for API requests [packages/testing/package.json:42-46]().

**Sources:** [packages/dev-server/package.json:1-41](), [packages/testing/package.json:1-61]()

## Build and Compilation Data Flow

The following diagram bridges the natural language concepts of "Building" to the specific code entities and configurations used in the monorepo.

```mermaid
graph TD
    subgraph "Natural Language: Source Space"
        CoreTS["Core TypeScript Source<br/>packages/core/src"]
        PluginTS["Plugin TypeScript Source<br/>packages/*/src"]
        AdminNG["Admin UI Angular Source<br/>packages/admin-ui/src"]
    end

    subgraph "Code Entity: Build Configs"
        CoreConfig["packages/core/build/tsconfig.build.json"]
        PluginConfig["packages/*/tsconfig.build.json"]
        AdminNGConfig["packages/admin-ui/package.json"]
    end

    subgraph "Code Entity: Build Artifacts"
        CoreDist["packages/core/dist"]
        PluginLib["packages/*/lib"]
        AdminPkg["packages/admin-ui/package"]
    end

    CoreTS --> CoreConfig
    PluginTS --> PluginConfig
    AdminNG --> AdminNGConfig

    CoreConfig -- "tsc" --> CoreDist
    PluginConfig -- "tsc" --> PluginLib
    AdminNGConfig -- "ng build" --> AdminPkg
```

**Sources:** [packages/core/package.json:24](), [packages/common/package.json:12](), [packages/admin-ui/package.json:13](), [packages/email-plugin/package.json:18]()

## Package Dependency and Relationship

This diagram illustrates how core packages and plugins relate to one another in the code entity space.

```mermaid
graph LR
    subgraph "Core Space"
        Common["@vendure/common"]
        Core["@vendure/core"]
    end

    subgraph "Plugin Space"
        EmailPlugin["@vendure/email-plugin"]
        AssetPlugin["@vendure/asset-server-plugin"]
        AdminUIPlugin["@vendure/admin-ui-plugin"]
    end

    subgraph "UI Space"
        AdminUI["@vendure/admin-ui"]
        DevKit["@vendure/ui-devkit"]
    end

    EmailPlugin -- "imports" --> Core
    AssetPlugin -- "imports" --> Core
    AdminUIPlugin -- "imports" --> Core
    AdminUIPlugin -- "imports" --> AdminUI
    Core -- "imports" --> Common
    AdminUI -- "imports" --> Common
    DevKit -- "imports" --> AdminUI
```

**Sources:** [packages/core/package.json:52](), [packages/admin-ui/package.json:56](), [packages/email-plugin/package.json:42](), [packages/asset-server-plugin/package.json:34](), [packages/admin-ui-plugin/package.json:28-30]()

---

# Page: Building and Compilation

# Building and Compilation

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
- [.prettierignore](.prettierignore)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/settings.json](.vscode/settings.json)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [e2e-common/test-config.ts](e2e-common/test-config.ts)
- [packages/admin-ui-plugin/build.ts](packages/admin-ui-plugin/build.ts)
- [packages/admin-ui/.gitignore](packages/admin-ui/.gitignore)
- [packages/admin-ui/README.md](packages/admin-ui/README.md)
- [packages/admin-ui/angular.json](packages/admin-ui/angular.json)
- [packages/admin-ui/scripts/extract-translations.js](packages/admin-ui/scripts/extract-translations.js)
- [packages/admin-ui/src/app/app.routes.ts](packages/admin-ui/src/app/app.routes.ts)
- [packages/admin-ui/src/tsconfig.app.json](packages/admin-ui/src/tsconfig.app.json)
- [packages/create/templates/vite.config.hbs](packages/create/templates/vite.config.hbs)
- [packages/dashboard/.storybook/providers.tsx](packages/dashboard/.storybook/providers.tsx)
- [packages/dashboard/scripts/check-i18n-sync.sh](packages/dashboard/scripts/check-i18n-sync.sh)
- [packages/dashboard/src/app/routeTree.gen.ts](packages/dashboard/src/app/routeTree.gen.ts)
- [packages/dashboard/vercel.json](packages/dashboard/vercel.json)
- [packages/dashboard/vite.config.mts](packages/dashboard/vite.config.mts)
- [packages/dashboard/vite/utils/ast-utils.spec.ts](packages/dashboard/vite/utils/ast-utils.spec.ts)
- [packages/dashboard/vite/utils/ast-utils.ts](packages/dashboard/vite/utils/ast-utils.ts)
- [packages/dashboard/vite/utils/schema-generator.ts](packages/dashboard/vite/utils/schema-generator.ts)
- [packages/dashboard/vite/utils/ui-config.ts](packages/dashboard/vite/utils/ui-config.ts)
- [packages/dashboard/vite/vite-plugin-admin-api-schema.ts](packages/dashboard/vite/vite-plugin-admin-api-schema.ts)
- [packages/dashboard/vite/vite-plugin-config-loader.ts](packages/dashboard/vite/vite-plugin-config-loader.ts)
- [packages/dashboard/vite/vite-plugin-dashboard-metadata.ts](packages/dashboard/vite/vite-plugin-dashboard-metadata.ts)
- [packages/dashboard/vite/vite-plugin-gql-tada.ts](packages/dashboard/vite/vite-plugin-gql-tada.ts)
- [packages/dashboard/vite/vite-plugin-transform-index.ts](packages/dashboard/vite/vite-plugin-transform-index.ts)
- [packages/dashboard/vite/vite-plugin-ui-config.ts](packages/dashboard/vite/vite-plugin-ui-config.ts)
- [packages/dashboard/vite/vite-plugin-vendure-dashboard.ts](packages/dashboard/vite/vite-plugin-vendure-dashboard.ts)
- [packages/dev-server/vite.config.mts](packages/dev-server/vite.config.mts)
- [scripts/publish-to-verdaccio.sh](scripts/publish-to-verdaccio.sh)

</details>



This document explains the build and compilation system for the Vendure monorepo, including TypeScript compilation, package build processes, watch mode for development, and the CI/CD build pipeline. For information about setting up the development environment, see [Getting Started](#7.1). For testing after building, see [Testing](#7.4).

## Overview of the Build System

Vendure uses a Lerna-managed monorepo with TypeScript as the primary compilation tool. Each package has its own build configuration, but they are orchestrated through Lerna for unified versioning and parallel builds. The build process transforms TypeScript source files into JavaScript with type definitions, copies static assets, and bundles UI components.

### Build Orchestration

```mermaid
graph TB
    subgraph "Build_Orchestration"
        Root["package.json<br/>Root Build Commands"]
        Lerna["Lerna<br/>Monorepo Manager"]
    end
    
    subgraph "Core_Packages"
        Common["@vendure/common<br/>tsc -> lib/"]
        Core["@vendure/core<br/>tsc + copy-static -> dist/"]
    end
    
    subgraph "UI_Packages"
        AdminUI["@vendure/admin-ui<br/>Angular CLI -> package/"]
        Dashboard["@vendure/dashboard<br/>Vite + React -> dist/"]
        UIDevkit["@vendure/ui-devkit<br/>Rollup + tsc -> client/ + compiler/"]
    end
    
    subgraph "Plugin_Packages"
        AssetServer["@vendure/asset-server-plugin<br/>tsc + build.js -> lib/"]
        Email["@vendure/email-plugin<br/>tsc -> lib/"]
    end
    
    Root --> Lerna
    Lerna --> Common
    Lerna --> Core
    Lerna --> AdminUI
    Lerna --> Dashboard
    Lerna --> UIDevkit
    Lerna --> AssetServer
    Lerna --> Email
    
    Core -.depends_on.-> Common
    AssetServer -.depends_on.-> Core
    Dashboard -.introspects.-> Core
```

**Build Commands at Root Level**

| Command | Purpose | Execution |
|---------|---------|-----------|
| `npm run build` | Build all packages | `lerna run build` |
| `npm run watch` | Watch all packages in parallel | `lerna run watch --parallel` |

Sources: [README.md:107-112](), [CONTRIBUTING.md:107-112](), [.github/workflows/build_and_test.yml:45-46]()

## TypeScript Compilation Pipeline

### Core Backend Compilation

The `@vendure/core` package uses a multi-step build process to handle its main library, CLI components, and static assets.

```mermaid
graph LR
    subgraph "Core_Build_Process"
        Src["src/**/*.ts<br/>Source Files"]
        TSConfig["build/tsconfig.build.json<br/>Main Compilation"]
        TSConfigCLI["build/tsconfig.cli.json<br/>CLI Compilation"]
        CopyStatic["build/copy-static.ts<br/>Asset Copying"]
        
        Src --> TSConfig
        Src --> TSConfigCLI
        Src --> CopyStatic
        
        TSConfig --> Dist["dist/**/*.js<br/>dist/**/*.d.ts"]
        TSConfigCLI --> DistCLI["dist/cli/**/*"]
        CopyStatic --> DistAssets["dist/**/*.graphql<br/>dist/**/i18n/**"]
    end
```

The core build involves:
1. **Clean**: Removing the existing `dist` directory.
2. **Compile Main**: Compiling the framework logic.
3. **Compile CLI**: Compiling the `@vendure/cli` source.
4. **Copy Assets**: Using `ts-node` to run `copy-static.ts`, which migrates non-TypeScript files (GraphQL schemas, email templates) to the output folder.

Sources: [CONTRIBUTING.md:107-112](), [.github/workflows/build_and_test.yml:61-62]()

### Common and Plugin Compilation

Packages like `@vendure/common` and `@vendure/email-plugin` follow a standard pattern of cleaning the `lib` directory and running `tsc` with a package-specific `tsconfig.build.json`.

The `@vendure/asset-server-plugin` includes a `build.js` step after compilation to handle specific asset processing or native dependency verification.

Sources: [scripts/publish-to-verdaccio.sh:17-32](), [.github/workflows/build_and_test.yml:61-62]()

## UI Build Processes

### Modern Dashboard (React + Vite)

The `@vendure/dashboard` uses Vite for compilation. It features a sophisticated introspection system that analyzes the user's `VendureConfig` to generate type-safe GraphQL hooks.

```mermaid
graph TD
    subgraph "Dashboard_Compilation"
        VitePlugin["vendureDashboardPlugin"]
        ConfigLoader["vite-plugin-config-loader.ts"]
        SchemaGen["utils/schema-generator.ts"]
        GqlTada["vite-plugin-gql-tada.ts"]
        
        VitePlugin --> ConfigLoader
        ConfigLoader --> SchemaGen
        SchemaGen --> GqlTada
        GqlTada --> Output["dist/ + gql.tada types"]
    end
```

The `vendureDashboardPlugin` in `packages/dashboard/vite/vite-plugin-vendure-dashboard.ts` orchestrates several sub-plugins:
- `configLoaderPlugin`: Loads and compiles the `VendureConfig` from the provided `vendureConfigPath` [packages/dashboard/vite/vite-plugin-vendure-dashboard.ts:32-37]().
- `adminApiSchemaPlugin`: Introspects the backend to generate the GraphQL schema [packages/dashboard/vite/vite-plugin-vendure-dashboard.ts:10-10]().
- `gqlTadaPlugin`: Provides high-performance, type-safe GraphQL operations [packages/dashboard/vite/vite-plugin-vendure-dashboard.ts:14-14]().

Sources: [packages/dashboard/vite/vite-plugin-vendure-dashboard.ts:168-185](), [packages/dashboard/vite.config.mts:37-43](), [packages/dev-server/vite.config.mts:8-18]()

### Legacy Admin UI (Angular)

The `@vendure/admin-ui` package uses the Angular CLI. Its build process is defined in `angular.json` and targets the `vendure-admin-lib` project [packages/admin-ui/angular.json:155-174]().

Key configurations:
- **Builder**: Uses `@angular-devkit/build-angular:application` for the app and `ng-packagr` for the library [packages/admin-ui/angular.json:18-18]().
- **Assets**: Includes SCSS styles and static fonts [packages/admin-ui/angular.json:36-47]().
- **CommonJS Dependencies**: Explicitly allows certain packages like `lodash`, `dayjs`, and `@vendure/common` to bypass strict ESM checks [packages/admin-ui/angular.json:48-65]().

Sources: [packages/admin-ui/angular.json:1-190]()

## Watch Mode for Development

Watch mode enables automatic recompilation when source files change.

### Backend Watch Mode
For backend packages, `lerna run watch --parallel` initiates incremental TypeScript compilation. For `@vendure/core`, this also triggers the `copy:watch` task to sync static assets.

### Development Server (ts-node)
The `packages/dev-server` package allows running the entire system without a pre-build step by using `ts-node/register` [CONTRIBUTING.md:166-171](). This is the primary entry point for core contributors.

### Dashboard Dev Mode
The dashboard dev server is powered by Vite. It uses HMR (Hot Module Replacement) and dynamically generates GraphQL types as the backend schema changes. It can be configured to point to a local dev server via `VITE_ADMIN_API_HOST` and `VITE_ADMIN_API_PORT` [packages/dashboard/vite.config.mts:13-14]().

Sources: [CONTRIBUTING.md:186-205](), [packages/dashboard/vite.config.mts:10-24]()

## CI/CD Build Pipeline

The CI pipeline ensures build integrity across multiple environments.

### Build and Test Matrix
The `Build & Test` workflow runs on every push and PR to `master`, `minor`, and `major` branches [.github/workflows/build_and_test.yml:1-21](). It tests across:
- **Node.js Versions**: 20.x, 22.x, 24.x [.github/workflows/build_and_test.yml:55-55]().
- **Databases**: sqljs, mariadb, mysql, postgres [.github/workflows/build_and_test.yml:148-210]().

### Local Registry Testing (Verdaccio)
To ensure the packages are publishable and installable, Vendure uses a local npm registry called Verdaccio [.github/workflows/publish_and_install.yml:44-57]().

1. **Publish**: Packages are built and published to a local Verdaccio instance [.github/workflows/publish_and_install.yml:62-66]().
2. **Install**: A fresh app is created using `@vendure/create` pointing to the local registry [.github/workflows/publish_and_install.yml:123-131]().
3. **Smoke Test**: A suite of automated tests verifies the server starts and the dashboard is accessible [.github/workflows/publish_and_install.yml:132-136]().

### Smoke Test Verification
The `smoke-tests.js` script and `dashboard-tests.js` (using Playwright) verify that the compiled artifacts work in a real-world scenario [.github/workflows/scripts/dashboard-tests.js:7-13]().

Sources: [.github/workflows/publish_and_install.yml:33-76](), [.github/workflows/build_and_test.yml:35-64](), [.github/workflows/scripts/dashboard-tests.js:1-6]()

## Summary of Build Tools

| Tool | Usage |
|------|-------|
| **Lerna** | Monorepo management and task orchestration |
| **TypeScript (tsc)** | Primary compiler for backend and common packages |
| **Vite** | Build tool for the modern Dashboard and dev-server dashboard integration |
| **Angular CLI** | Build tool for the legacy Admin UI |
| **Rollup** | Used within `@vendure/ui-devkit` for bundling client-side extensions |
| **Verdaccio** | Local npm registry for pre-release testing |
| **Vitest** | Unit testing execution |
| **Playwright** | E2E browser testing for the Dashboard |

Sources: [package.json:1-118](), [packages/dashboard/vite.config.mts:4-5](), [packages/admin-ui/angular.json:1-5](), [.github/workflows/publish_and_install.yml:45-46]()

---

# Page: Testing

# Testing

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
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [e2e-common/test-config.ts](e2e-common/test-config.ts)
- [packages/admin-ui/README.md](packages/admin-ui/README.md)
- [packages/admin-ui/scripts/extract-translations.js](packages/admin-ui/scripts/extract-translations.js)
- [packages/create/templates/vite.config.hbs](packages/create/templates/vite.config.hbs)
- [packages/dashboard/scripts/check-i18n-sync.sh](packages/dashboard/scripts/check-i18n-sync.sh)
- [packages/testing/src/config/test-config.ts](packages/testing/src/config/test-config.ts)
- [packages/testing/src/data-population/mock-data.service.ts](packages/testing/src/data-population/mock-data.service.ts)
- [packages/testing/src/data-population/populate-customers.ts](packages/testing/src/data-population/populate-customers.ts)
- [packages/testing/src/data-population/populate-for-testing.ts](packages/testing/src/data-population/populate-for-testing.ts)
- [packages/testing/src/error-result-guard.ts](packages/testing/src/error-result-guard.ts)
- [packages/testing/src/index.ts](packages/testing/src/index.ts)
- [packages/testing/src/initializers/sqljs-initializer.ts](packages/testing/src/initializers/sqljs-initializer.ts)
- [packages/testing/src/simple-graphql-client.ts](packages/testing/src/simple-graphql-client.ts)
- [packages/testing/src/testing-logger.ts](packages/testing/src/testing-logger.ts)
- [packages/testing/src/types.ts](packages/testing/src/types.ts)
- [packages/testing/src/utils/get-superadmin-context.ts](packages/testing/src/utils/get-superadmin-context.ts)
- [scripts/publish-to-verdaccio.sh](scripts/publish-to-verdaccio.sh)

</details>



This page documents the testing infrastructure in Vendure, including unit tests, end-to-end (E2E) tests, multi-database support, and CI/CD integration. Testing in Vendure is designed to ensure reliability across multiple Node.js versions, operating systems, and database backends.

For information about contributing tests, see [Contributing](#7.7). For details on the CI/CD pipeline that executes these tests, see [CI/CD Pipeline](#7.6).

---

## Testing Architecture Overview

Vendure uses a two-tier testing approach: unit tests for isolated component testing and E2E tests for integration testing across different database configurations.

```mermaid
graph TB
    subgraph "Test Execution"
        LocalDev["Local Development<br/>npm run test / e2e"]
        CI["CI/CD Pipeline<br/>GitHub Actions"]
    end
    
    subgraph "Unit Testing"
        Vitest["Vitest 3.x<br/>Test Runner"]
        SpecFiles["*.spec.ts files<br/>Co-located with source"]
        UnitCmd["lerna run test<br/>Parallel execution"]
    end
    
    subgraph "E2E Testing"
        E2ERunner["Vitest E2E<br/>Test Runner"]
        TestingPkg["@vendure/testing<br/>Test utilities"]
        E2EConfig["e2e-common/test-config.ts<br/>Shared configuration"]
        E2EFiles["e2e/*.e2e-spec.ts<br/>Integration tests"]
    end
    
    subgraph "Database Support"
        SQLjs["SQLite (sqljs)<br/>In-memory default"]
        MariaDB["MariaDB 11.5<br/>Docker service"]
        MySQL["MySQL 8<br/>Docker service"]
        Postgres["PostgreSQL 16<br/>Docker service"]
    end
    
    subgraph "Test Environment"
        createTestEnv["createTestEnvironment()<br/>Bootstrap test server"]
        TestServer["Test Vendure Server<br/>Dynamic port allocation"]
        TestData["Test Fixtures<br/>Initial data + CSVs"]
    end
    
    LocalDev --> Vitest
    LocalDev --> E2ERunner
    CI --> UnitCmd
    CI --> E2ERunner
    
    Vitest --> SpecFiles
    UnitCmd --> SpecFiles
    
    E2ERunner --> E2EFiles
    E2EFiles --> TestingPkg
    TestingPkg --> E2EConfig
    TestingPkg --> createTestEnv
    
    E2EConfig --> SQLjs
    E2EConfig --> MariaDB
    E2EConfig --> MySQL
    E2EConfig --> Postgres
    
    createTestEnv --> TestServer
    createTestEnv --> TestData
```

**Diagram: Testing Architecture and Components**

Sources: [.github/workflows/build_and_test.yml:47-64](), [e2e-common/test-config.ts:1-48](), [.github/workflows/build_and_test.yml:148-210]()

---

## Unit Testing

Unit tests in Vendure use Vitest as the test runner and are co-located with the source files they test. For a deep dive into writing unit tests, see [Unit Testing](#7.4.1).

### Unit Test Structure

| Aspect | Details |
|--------|---------|
| Test Runner | Vitest |
| File Pattern | `*.spec.ts` |
| Location | Co-located with source files |
| Execution | `npm run test` (root) or `lerna run test` |

### Running Unit Tests

```bash
# Run all unit tests
npm run test

# Run tests for specific package
cd packages/core
npm run test
```

Sources: [.github/workflows/build_and_test.yml:64-64](), [CONTRIBUTING.md:19-19]()

---

## E2E Testing

End-to-end tests validate complete workflows across the entire Vendure stack, including GraphQL APIs, database operations, and business logic. For details on configuration and fixtures, see [E2E Testing](#7.4.2).

### E2E Test Configuration

```mermaid
graph LR
    subgraph "Configuration Chain"
        TestFile["e2e/*.e2e-spec.ts"]
        testConfig["testConfig()<br/>e2e-common/test-config.ts"]
        defaultTestConfig["defaultTestConfig<br/>@vendure/testing"]
        mergeConfig["mergeConfig<br/>@vendure/core"]
    end
    
    subgraph "Configuration Components"
        ApiOptions["apiOptions<br/>Dynamic port: getBasePort() + index"]
        DbOptions["dbConnectionOptions<br/>getDbConfig()"]
        ImportOptions["importExportOptions<br/>Fixtures path"]
    end
    
    subgraph "Database Initializers"
        SqljsInit["SqljsInitializer"]
        PostgresInit["PostgresInitializer"]
        MysqlInit["MysqlInitializer"]
    end
    
    TestFile --> testConfig
    testConfig --> defaultTestConfig
    testConfig --> mergeConfig
    
    testConfig --> ApiOptions
    testConfig --> DbOptions
    testConfig --> ImportOptions
    
    DbOptions --> SqljsInit
    DbOptions --> PostgresInit
    DbOptions --> MysqlInit
```

**Diagram: E2E Test Configuration Pipeline**

The `testConfig()` function in `e2e-common/test-config.ts` provides dynamic port allocation based on the test file's index in its directory, ensuring parallel test execution without port conflicts [e2e-common/test-config.ts:37-48]().

### Dynamic Port Allocation

Each E2E test file receives a unique port number calculated from its position and package name to avoid collisions during parallel Lerna runs [e2e-common/test-config.ts:55-64]().

### Database Initializers

Vendure registers database initializers for each supported database type in `e2e-common/test-config.ts` [e2e-common/test-config.ts:32-35]().

| Database | Initializer | TypeORM Type |
|----------|-------------|--------------|
| SQLite | `SqljsInitializer` | `sqljs` |
| PostgreSQL | `PostgresInitializer` | `postgres` |
| MariaDB | `MysqlInitializer` | `mariadb` |
| MySQL | `MysqlInitializer` | `mysql` |

Sources: [e2e-common/test-config.ts:32-35](), [e2e-common/test-config.ts:105-139]()

---

## Test Timeouts and Debug Mode

### Standard Timeouts

The `TEST_SETUP_TIMEOUT_MS` constant defines the timeout for the initial `beforeAll()` hook, which is significantly increased when debugging [e2e-common/test-config.ts:28-28]().

| Mode | Timeout | Use Case |
|------|---------|----------|
| Standard | 120,000ms | CI and normal development |
| Debug | 1,800,000ms | Interactive debugging (`E2E_DEBUG=true`) |

Sources: [e2e-common/test-config.ts:28-28]()

---

## CI/CD Test Matrix

The GitHub Actions workflow executes tests across a comprehensive matrix of configurations to ensure cross-platform and cross-database compatibility [.github/workflows/build_and_test.yml:148-210]().

### Matrix Dimensions

```mermaid
graph TB
    subgraph "Environment Matrix"
        NodeVersions["Node.js Versions<br/>20.x, 22.x, 24.x"]
        OS["Operating Systems<br/>ubuntu-latest"]
        Databases["Databases<br/>sqljs, mariadb, mysql, postgres"]
    end
    
    subgraph "Services"
        RedisSvc["redis:7.4.1<br/>Port: 6379"]
        MariaDBSvc["mariadb:11.5<br/>Port: 3306"]
        PostgresSvc["postgres:16<br/>Port: 5432"]
    end
    
    NodeVersions --> Databases
    Databases --> RedisSvc
    Databases --> MariaDBSvc
    Databases --> PostgresSvc
```

**Diagram: CI/CD Test Matrix Services**

Sources: [.github/workflows/build_and_test.yml:153-157](), [.github/workflows/build_and_test.yml:180-192](), [.github/workflows/build_and_test.yml:211-222]()

---

## Verdaccio Local Registry Testing

The `publish_and_install.yml` workflow uses Verdaccio to test the complete installation process by publishing packages to a local registry and then running a smoke test against a fresh installation [.github/workflows/publish_and_install.yml:44-66]().

### Smoke Test Queries

The smoke tests verify basic API functionality after a fresh install via `@vendure/create` [.github/workflows/publish_and_install.yml:131-136]().

Sources: [.github/workflows/publish_and_install.yml:131-136](), [scripts/publish-to-verdaccio.sh:1-32]()

---

## Dashboard Testing with Playwright

Vendure includes Playwright-based tests for the React-based Dashboard to ensure UI stability. These tests are sharded in CI to improve execution speed [.github/workflows/build_and_test.yml:100-133]().

### Dashboard Test Execution

The `dashboard-tests.js` script automates browser interactions such as logging in as `superadmin` and verifying product list data [.github/workflows/scripts/dashboard-tests.js:7-171]().

Sources: [.github/workflows/build_and_test.yml:131-133](), [.github/workflows/scripts/dashboard-tests.js:7-171]()

---

# Page: Unit Testing

# Unit Testing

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
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [e2e-common/test-config.ts](e2e-common/test-config.ts)
- [packages/admin-ui/README.md](packages/admin-ui/README.md)
- [packages/admin-ui/scripts/extract-translations.js](packages/admin-ui/scripts/extract-translations.js)
- [packages/create/templates/vite.config.hbs](packages/create/templates/vite.config.hbs)
- [packages/dashboard/scripts/check-i18n-sync.sh](packages/dashboard/scripts/check-i18n-sync.sh)
- [packages/testing/src/config/test-config.ts](packages/testing/src/config/test-config.ts)
- [packages/testing/src/data-population/mock-data.service.ts](packages/testing/src/data-population/mock-data.service.ts)
- [packages/testing/src/data-population/populate-customers.ts](packages/testing/src/data-population/populate-customers.ts)
- [packages/testing/src/data-population/populate-for-testing.ts](packages/testing/src/data-population/populate-for-testing.ts)
- [packages/testing/src/error-result-guard.ts](packages/testing/src/error-result-guard.ts)
- [packages/testing/src/index.ts](packages/testing/src/index.ts)
- [packages/testing/src/initializers/sqljs-initializer.ts](packages/testing/src/initializers/sqljs-initializer.ts)
- [packages/testing/src/simple-graphql-client.ts](packages/testing/src/simple-graphql-client.ts)
- [packages/testing/src/testing-logger.ts](packages/testing/src/testing-logger.ts)
- [packages/testing/src/types.ts](packages/testing/src/types.ts)
- [packages/testing/src/utils/get-superadmin-context.ts](packages/testing/src/utils/get-superadmin-context.ts)
- [scripts/publish-to-verdaccio.sh](scripts/publish-to-verdaccio.sh)

</details>



## Purpose and Scope

This document explains how to write and run unit tests in the Vendure codebase using Vitest. Unit tests focus on testing individual functions, classes, and modules in isolation, typically without requiring database connections or external services.

Unit tests in Vendure verify:
- Business logic in services and utilities
- Data transformations and calculations
- Validation logic
- Pure functions and helpers
- Class method behavior in isolation

For information about end-to-end testing that validates full application workflows across multiple databases, see [7.4.2 E2E Testing]().

**Sources:** [CONTRIBUTING.md:17-20](), [package.json:24]()

---

## Test Framework Architecture

Vendure uses **Vitest** as its unit testing framework. Vitest provides native TypeScript support and compatibility with Jest's API, integrated into the monorepo structure managed by Lerna.

### Testing Infrastructure

The following diagram bridges the high-level testing concepts to the specific code entities and tools used in the Vendure repository.

**Diagram: Unit Testing Infrastructure**

```mermaid
graph TB
    subgraph "Monorepo Orchestration"
        RootPkg["package.json (root)"]
        Lerna["Lerna Exec"]
    end
    
    subgraph "Package Layer"
        CorePkg["packages/core"]
        CommonPkg["packages/common"]
        TestingPkg["packages/testing"]
    end
    
    subgraph "Test Execution (Code Space)"
        Vitest["Vitest Runner"]
        SWC["@swc/core (Transpiler)"]
        UnpluginSWC["unplugin-swc"]
    end
    
    subgraph "CI Pipeline (GitHub Actions)"
        Workflow["build_and_test.yml"]
        Job["unit-tests job"]
    end
    
    RootPkg -- "scripts.test" --> Lerna
    Lerna -- "run test" --> CorePkg
    Lerna -- "run test" --> CommonPkg
    
    CorePkg -- "npm run test" --> Vitest
    CommonPkg -- "npm run test" --> Vitest
    
    Vitest -- "uses" --> UnpluginSWC
    UnpluginSWC -- "calls" --> SWC
    
    Workflow -- "defines" --> Job
    Job -- "executes" --> RootPkg
```

**Sources:** [package.json:24](), [.github/workflows/build_and_test.yml:47-64](), [CONTRIBUTING.md:106-113]()

---

## Test File Organization

Unit tests in Vendure follow a co-location pattern where test files are placed alongside the source files they test.

### File Naming Convention

| File Type | Naming Pattern | Example |
|-----------|---------------|---------|
| Source File | `*.ts` | `product.service.ts` |
| Unit Test | `*.spec.ts` | `product.service.spec.ts` |
| E2E Test | `*.e2e-spec.ts` | `product.e2e-spec.ts` |

The `.spec.ts` suffix distinguishes unit tests from production source files and `.e2e-spec.ts` files, which are typically located in separate `/e2e/` directories within a package.

**Sources:** [CONTRIBUTING.md:18-20](), [e2e-common/test-config.ts:71-77]()

---

## Running Unit Tests

### Running All Tests

From the repository root, run all unit tests across all packages:

```bash
npm run test
```

This command executes `lerna run test --stream --no-bail`, which streams output from all packages and continues testing even if a specific package fails.

**Sources:** [package.json:24]()

### Running Tests for a Specific Package

Navigate to a specific package directory and run tests locally for faster feedback:

```bash
cd packages/core
npm run test
```

### Running Specific Test Files

Vitest supports filtering tests by file path or pattern. This is often handled by passing arguments through the npm script:

```bash
# Example of running a specific file (depending on local shell)
npm run test -- product.service.spec.ts
```

**Sources:** [CONTRIBUTING.md:213-220]()

---

## Test Compilation and Performance

Vendure uses **SWC (Speedy Web Compiler)** for fast TypeScript-to-JavaScript transpilation during testing.

### Compilation Stack

The following diagram illustrates the data flow from TypeScript source to executed JavaScript.

**Diagram: Test Compilation Pipeline**

```mermaid
graph LR
    TS["TypeScript Source<br/>(*.spec.ts)"]
    Vite["Vitest / Vite"]
    USWC["unplugin-swc"]
    SWCCore["@swc/core<br/>(Rust Transpiler)"]
    JS["JavaScript Output"]
    
    TS --> Vite
    Vite --> USWC
    USWC --> SWCCore
    SWCCore --> JS
    JS --> Vite
```

Key compilation dependencies include `@swc/core` and `unplugin-swc`. If developers encounter binary compatibility issues (e.g., "Bindings not found"), they should rebuild the native modules.

**Sources:** [package.json:45-74](), [CONTRIBUTING.md:96-105]()

---

## CI Integration

Unit tests run automatically in the GitHub Actions CI pipeline on every pull request and push to major branches.

### CI Job Configuration

The `unit-tests` job in `.github/workflows/build_and_test.yml` performs the following steps:

1.  **Matrix Strategy**: Tests are run across Node versions `20.x`, `22.x`, and `24.x`.
2.  **Setup**: Uses a shared action `.github/actions/setup` to prepare the environment.
3.  **Build**: Executes `npx lerna run ci` to prepare all packages.
4.  **Test**: Executes `npm run test` at the root.

**Sources:** [.github/workflows/build_and_test.yml:47-64]()

---

## Mocking and Testing Utilities

The `@vendure/testing` package provides utilities to assist in testing, though many are geared towards E2E tests. For unit tests, standard Vitest mocking is preferred.

### SimpleGraphQLClient

While primarily used in E2E contexts, the `SimpleGraphQLClient` in `packages/testing/src/simple-graphql-client.ts` can be used to query a running test server if a unit test requires integration-like behavior.

**Key Methods:**
- `query()`: Performs GQL queries/mutations [[packages/testing/src/simple-graphql-client.ts:84-101]()]
- `asSuperAdmin()`: Authenticates as the default superadmin [[packages/testing/src/simple-graphql-client.ts:161-167]()]
- `setAuthToken()`: Manually sets the bearer token [[packages/testing/src/simple-graphql-client.ts:56-59]()]

### Test Configuration

The `testConfig` utility in `e2e-common/test-config.ts` provides a standardized `VendureConfig` for testing environments, ensuring unique ports and database settings to prevent collisions during parallel execution.

**Sources:** [e2e-common/test-config.ts:37-48](), [packages/testing/src/simple-graphql-client.ts:40-50]()

---

## Development Workflow Summary

| Task | Command |
| :--- | :--- |
| **Run all unit tests** | `npm run test` (root) |
| **Run package tests** | `npm run test` (package dir) |
| **Watch mode** | `npx vitest` (package dir) |
| **Rebuild SWC** | `npm rebuild @swc/core` |

**Sources:** [package.json:24](), [CONTRIBUTING.md:213-220]()

---

# Page: E2E Testing

# E2E Testing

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
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/docs/reference/dashboard/components/facet-value-faceted-filter.mdx](docs/docs/reference/dashboard/components/facet-value-faceted-filter.mdx)
- [docs/docs/reference/dashboard/components/facet-value-selector.mdx](docs/docs/reference/dashboard/components/facet-value-selector.mdx)
- [docs/docs/reference/dashboard/hooks/use-facet-value-browser.mdx](docs/docs/reference/dashboard/hooks/use-facet-value-browser.mdx)
- [docs/docs/reference/dashboard/list-views/data-table.mdx](docs/docs/reference/dashboard/list-views/data-table.mdx)
- [e2e-common/test-config.ts](e2e-common/test-config.ts)
- [packages/admin-ui/README.md](packages/admin-ui/README.md)
- [packages/admin-ui/scripts/extract-translations.js](packages/admin-ui/scripts/extract-translations.js)
- [packages/create/templates/vite.config.hbs](packages/create/templates/vite.config.hbs)
- [packages/dashboard/.gitignore](packages/dashboard/.gitignore)
- [packages/dashboard/e2e/fixtures/custom-history-entry-plugin.ts](packages/dashboard/e2e/fixtures/custom-history-entry-plugin.ts)
- [packages/dashboard/e2e/global-setup.ts](packages/dashboard/e2e/global-setup.ts)
- [packages/dashboard/e2e/playwright.config.ts](packages/dashboard/e2e/playwright.config.ts)
- [packages/dashboard/e2e/tests/catalog/custom-fields.spec.ts](packages/dashboard/e2e/tests/catalog/custom-fields.spec.ts)
- [packages/dashboard/e2e/tests/catalog/product-list.spec.ts](packages/dashboard/e2e/tests/catalog/product-list.spec.ts)
- [packages/dashboard/e2e/tests/sales/orders.spec.ts](packages/dashboard/e2e/tests/sales/orders.spec.ts)
- [packages/dashboard/e2e/utils/vendure-admin-client.ts](packages/dashboard/e2e/utils/vendure-admin-client.ts)
- [packages/dashboard/scripts/check-i18n-sync.sh](packages/dashboard/scripts/check-i18n-sync.sh)
- [packages/dashboard/src/app/routes/_authenticated/_product-variants/product-variants.tsx](packages/dashboard/src/app/routes/_authenticated/_product-variants/product-variants.tsx)
- [packages/dashboard/src/app/routes/_authenticated/_products/products.tsx](packages/dashboard/src/app/routes/_authenticated/_products/products.tsx)
- [packages/dashboard/src/lib/components/data-table/data-table-facet-value-faceted-filter.tsx](packages/dashboard/src/lib/components/data-table/data-table-facet-value-faceted-filter.tsx)
- [packages/dashboard/src/lib/components/shared/facet-value-selector.tsx](packages/dashboard/src/lib/components/shared/facet-value-selector.tsx)
- [packages/testing/src/config/test-config.ts](packages/testing/src/config/test-config.ts)
- [packages/testing/src/data-population/mock-data.service.ts](packages/testing/src/data-population/mock-data.service.ts)
- [packages/testing/src/data-population/populate-customers.ts](packages/testing/src/data-population/populate-customers.ts)
- [packages/testing/src/data-population/populate-for-testing.ts](packages/testing/src/data-population/populate-for-testing.ts)
- [packages/testing/src/error-result-guard.ts](packages/testing/src/error-result-guard.ts)
- [packages/testing/src/index.ts](packages/testing/src/index.ts)
- [packages/testing/src/initializers/sqljs-initializer.ts](packages/testing/src/initializers/sqljs-initializer.ts)
- [packages/testing/src/simple-graphql-client.ts](packages/testing/src/simple-graphql-client.ts)
- [packages/testing/src/testing-logger.ts](packages/testing/src/testing-logger.ts)
- [packages/testing/src/types.ts](packages/testing/src/types.ts)
- [packages/testing/src/utils/get-superadmin-context.ts](packages/testing/src/utils/get-superadmin-context.ts)
- [scripts/publish-to-verdaccio.sh](scripts/publish-to-verdaccio.sh)

</details>



This document describes the end-to-end (E2E) testing infrastructure in Vendure. E2E tests validate the complete system by running actual server instances with real database connections, simulating production scenarios across multiple database types.

For information about unit testing, see [Unit Testing](#7.4.1). For details on the CI/CD pipeline that executes these tests, see [Build and Test Workflow](#7.6.1).

## Overview

Vendure's E2E testing system provides a comprehensive framework for testing the entire application stack. Tests run against four database types (SQLite, PostgreSQL, MySQL, MariaDB) to ensure cross-database compatibility. The system uses the `@vendure/testing` package which provides utilities for bootstrapping test servers, managing test data, and coordinating parallel test execution.

E2E tests are located in `packages/<package-name>/e2e/` directories throughout the monorepo [CLAUDE.md:19](). Each test file receives a unique port allocation to enable parallel execution without conflicts [e2e-common/test-config.ts:38-41]().

## Test Configuration System

### Configuration Architecture

The E2E test configuration system is built on several key components defined in `e2e-common/test-config.ts`:

Title: E2E Configuration Data Flow
```mermaid
graph TB
    TestFile["Test File<br/>*.e2e-spec.ts"]
    testConfig["testConfig()<br/>e2e-common/test-config.ts"]
    defaultTestConfig["defaultTestConfig<br/>@vendure/testing"]
    mergeConfig["mergeConfig()"]
    
    DBEnv["DB Environment Variable<br/>sqljs|postgres|mysql|mariadb"]
    getDbConfig["getDbConfig()"]
    DbOptions["DataSourceOptions"]
    
    PortCalc["getIndexOfTestFileInParentDir()"]
    PortAssign["Port: getBasePort() + index"]
    
    Initializers["Database Initializers"]
    SqljsInit["SqljsInitializer"]
    PostgresInit["PostgresInitializer"]
    MysqlInit["MysqlInitializer"]
    
    TestFile --> testConfig
    testConfig --> defaultTestConfig
    testConfig --> mergeConfig
    testConfig --> getDbConfig
    testConfig --> PortCalc
    
    DBEnv --> getDbConfig
    getDbConfig --> DbOptions
    
    PortCalc --> PortAssign
    
    Initializers --> SqljsInit
    Initializers --> PostgresInit
    Initializers --> MysqlInit
    
    SqljsInit --> DbOptions
    PostgresInit --> DbOptions
    MysqlInit --> DbOptions
```

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `testConfig()` | Provides base configuration for all E2E tests | Merges `defaultTestConfig` with test-specific settings [e2e-common/test-config.ts:37-48]() |
| `getDbConfig()` | Returns database configuration based on `DB` environment variable | Supports sqljs, postgres, mysql, mariadb [e2e-common/test-config.ts:105-139]() |
| `getIndexOfTestFileInParentDir()` | Calculates unique port for each test file | Enables parallel test execution [e2e-common/test-config.ts:71-77]() |
| `registerInitializer()` | Registers database-specific initialization logic | Handles schema creation and data seeding [e2e-common/test-config.ts:32-35]() |

Sources: [e2e-common/test-config.ts:1-140]()

### Dynamic Port Allocation

Title: Port Allocation Strategy
```mermaid
graph LR
    ParentDir["Parent Directory<br/>packages/core/e2e/"]
    TestFiles["Test Files<br/>file1.e2e-spec.ts<br/>file2.e2e-spec.ts<br/>file3.e2e-spec.ts"]
    
    ReadDir["fs.readdirSync()"]
    IndexCalc["Index Calculation<br/>files.indexOf()"]
    
    BasePort["getBasePort()"]
    Port1["Port: Base + 0"]
    Port2["Port: Base + 1"]
    Port3["Port: Base + 2"]
    
    ParentDir --> TestFiles
    TestFiles --> ReadDir
    ReadDir --> IndexCalc
    
    BasePort --> Port1
    BasePort --> Port2
    BasePort --> Port3
```

Each test file receives a unique port number calculated from its alphabetical position in its parent directory [e2e-common/test-config.ts:71-77](). The base port varies by package to prevent collisions between parallel Lerna runs:
- **Core**: 3010
- **Asset Server Plugin**: 3220
- **GraphiQL Plugin**: 3230
- **CLI**: 3240
- **Others**: 3250

Sources: [e2e-common/test-config.ts:55-64](), [e2e-common/test-config.ts:71-77]()

## Multi-Database Support

### Database Initializer System

Title: Database Initialization Mapping
```mermaid
graph TB
    registerInitializer["registerInitializer()<br/>@vendure/testing"]
    
    subgraph Initializers["Database Initializers"]
        SqljsInitializer["SqljsInitializer<br/>In-memory SQLite"]
        PostgresInitializer["PostgresInitializer<br/>PostgreSQL"]
        MysqlInitializer["MysqlInitializer<br/>MySQL / MariaDB"]
    end
    
    DBEnv["DB Environment Variable"]
    getDbConfig["getDbConfig()"]
    
    subgraph Configurations["DataSourceOptions"]
        SqljsConfig["type: 'sqljs'<br/>File-based cache"]
        PostgresConfig["type: 'postgres'<br/>127.0.0.1:5432"]
        MysqlConfig["type: 'mysql'<br/>127.0.0.1:3306"]
        MariadbConfig["type: 'mariadb'<br/>127.0.0.1:3306"]
    end
    
    registerInitializer --> SqljsInitializer
    registerInitializer --> PostgresInitializer
    registerInitializer --> MysqlInitializer
    
    DBEnv -->|sqljs| SqljsConfig
    DBEnv -->|postgres| PostgresConfig
    DBEnv -->|mysql| MysqlConfig
    DBEnv -->|mariadb| MariadbConfig
```

The database initializer system is registered in `e2e-common/test-config.ts`:
```typescript
registerInitializer('sqljs', new SqljsInitializer(path.join(packageDir, '__data__')));
registerInitializer('postgres', new PostgresInitializer());
registerInitializer('mysql', new MysqlInitializer());
registerInitializer('mariadb', new MysqlInitializer());
```
[e2e-common/test-config.ts:32-35]()

### Database Configuration Selection

The `getDbConfig()` function determines the connection settings based on the `DB` environment variable [e2e-common/test-config.ts:105-139]():

| Database Type | Environment Value | Default Port | CI Port Variable |
|--------------|-------------------|--------------|------------------|
| SQLite (default) | `sqljs` | N/A | N/A |
| PostgreSQL | `postgres` | 5432 | `E2E_POSTGRES_PORT` |
| MySQL | `mysql` | 3306 | `E2E_MYSQL_PORT` |
| MariaDB | `mariadb` | 3306 | `E2E_MARIADB_PORT` |

In CI environments, the port is dynamically assigned via environment variables (e.g., `process.env.E2E_POSTGRES_PORT`) [e2e-common/test-config.ts:113]().

Sources: [e2e-common/test-config.ts:105-139](), [.github/workflows/build_and_test.yml:171-172]()

## Writing E2E Tests

### Test Environment Setup

Title: Test Lifecycle and Utilities
```mermaid
graph TB
    TestFile["Test File<br/>*.e2e-spec.ts"]
    
    createTestEnvironment["createTestEnvironment()<br/>@vendure/testing"]
    mergeConfig["mergeConfig()"]
    testConfig["testConfig()"]
    
    ServerInit["server.init()"]
    SimpleGraphQLClient["SimpleGraphQLClient<br/>adminClient / shopClient"]
    
    AdminAuth["adminClient.asSuperAdmin()"]
    Populate["populateForTesting()"]
    
    TestExecution["Test Execution<br/>it() blocks"]
    
    Cleanup["afterAll()<br/>server.destroy()"]
    
    TestFile --> createTestEnvironment
    createTestEnvironment --> mergeConfig
    mergeConfig --> testConfig
    
    TestFile --> ServerInit
    ServerInit --> Populate
    Populate --> AdminAuth
    
    AdminAuth --> TestExecution
    TestExecution --> Cleanup
```

### Basic Test Structure

A typical E2E test uses `createTestEnvironment` and initializes the server with fixtures:

```typescript
const { server, adminClient, shopClient } = createTestEnvironment(testConfig());

beforeAll(async () => {
    await server.init({
        initialData,
        productsCsvPath: path.join(__dirname, 'fixtures/products.csv'),
        customerCount: 2,
    });
    await adminClient.asSuperAdmin();
}, TEST_SETUP_TIMEOUT_MS);

afterAll(async () => {
    await server.destroy();
});
```

### Key Testing Utilities

| Utility | Purpose | Usage |
|---------|---------|-------|
| `SimpleGraphQLClient` | Minimalistic client for GQL queries/mutations | `adminClient.query(GQL_DOC)` [packages/testing/src/simple-graphql-client.ts:40]() |
| `populateForTesting` | Clears tables and seeds deterministic data | Called internally by `server.init()` [packages/testing/src/data-population/populate-for-testing.ts:15]() |
| `asSuperAdmin()` | Authenticates client as the SuperAdmin user | `await adminClient.asSuperAdmin()` [packages/testing/src/simple-graphql-client.ts:161]() |
| `TEST_SETUP_TIMEOUT_MS` | Long timeout for DB generation and seeding | 120s default, 1800s in debug [e2e-common/test-config.ts:28]() |

Sources: [packages/testing/src/simple-graphql-client.ts:40-167](), [packages/testing/src/data-population/populate-for-testing.ts:15-37](), [e2e-common/test-config.ts:28]()

## Dashboard E2E Testing

Vendure includes specialized E2E tests for the React-based Dashboard using **Playwright** [.github/workflows/build_and_test.yml:132]().

### Dashboard Test Execution
Dashboard tests are sharded across multiple CI runners and run against a live dev server [.github/workflows/build_and_test.yml:110-132]().
- **Config**: `packages/dashboard/e2e/playwright.config.ts`
- **Execution Command**: `npm run e2e:pw` [CLAUDE.md:39]()
- **Smoke Tests**: A separate script `smoke-tests.js` verifies the dashboard loads and login works in CI environments [.github/workflows/scripts/dashboard-tests.js:7-171]().

### Best Practices for Dashboard Tests
- **Check existing suites**: Before adding new files, check `catalog/products.spec.ts` or `sales/orders.spec.ts` [CLAUDE.md:23-30]().
- **Reference Issues**: Add comments with issue numbers (e.g., `// #4393`) [CLAUDE.md:31-33]().
- **Reset Cache**: Seed data is cached in `e2e/__data__/`. Delete this directory to reset after schema changes [CLAUDE.md:19]().

Sources: [CLAUDE.md:19-41](), [.github/workflows/scripts/dashboard-tests.js:7-171](), [.github/workflows/build_and_test.yml:100-133]()

## CI/CD Integration

### Matrix Testing
The GitHub Actions workflow `build_and_test.yml` runs E2E tests across a matrix of Node versions (20.x, 22.x, 24.x) and databases [.github/workflows/build_and_test.yml:160-220]().

### Infrastructure Services
CI environments utilize Docker services for databases and support systems:
- **Redis**: Used for job queue testing [6379] [.github/workflows/build_and_test.yml:154-157]()
- **MariaDB**: Version 11.5 [.github/workflows/build_and_test.yml:183]()
- **PostgreSQL**: Version 16 [.github/workflows/build_and_test.yml:211]()

### Verdaccio Integration
For full installation testing, Vendure uses **Verdaccio** as a local npm registry [.github/workflows/publish_and_install.yml:44-51](). This allows testing the `@vendure/create` installation process and "smoke testing" the resulting application [.github/workflows/publish_and_install.yml:132-136]().

Sources: [.github/workflows/build_and_test.yml:148-220](), [.github/workflows/publish_and_install.yml:44-136](), [scripts/publish-to-verdaccio.sh:7-32]()

---

# Page: Code Generation

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/README.md](docs/README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/dashboard/package.json](packages/dashboard/package.json)
- [packages/graphiql-plugin/package.json](packages/graphiql-plugin/package.json)
- [scripts/docs/docgen-utils.ts](scripts/docs/docgen-utils.ts)
- [scripts/docs/generate-graphql-docs.ts](scripts/docs/generate-graphql-docs.ts)
- [scripts/docs/generate-typescript-docs.ts](scripts/docs/generate-typescript-docs.ts)
- [scripts/docs/typescript-docgen-types.ts](scripts/docs/typescript-docgen-types.ts)
- [scripts/docs/typescript-docs-parser.ts](scripts/docs/typescript-docs-parser.ts)
- [scripts/docs/typescript-docs-renderer.ts](scripts/docs/typescript-docs-renderer.ts)

</details>



## Purpose and Scope

This document explains the code generation workflow in Vendure, which automatically generates TypeScript type definitions from GraphQL schemas and creates documentation from source code. This process ensures type-safe communication between the backend GraphQL APIs and their consumers (admin UI, dashboard, e2e tests, and client applications). It also automates the maintenance of the official API reference.

## Overview

Vendure utilizes a combination of custom scripts and industry-standard tools to maintain its codebase and documentation:

1.  **GraphQL Type Generation**: Uses `graphql-codegen` and `gql.tada` to generate TypeScript types from the Admin and Shop GraphQL schemas.
2.  **Documentation Generation**: Custom TypeScript and GraphQL parsers extract JSDoc comments and schema definitions to generate MDX files for the documentation site.
3.  **CI/CD Integration**: Automated workflows verify that generated types and documentation remain in sync with source code changes.

**Sources:** [package.json:19-23](), [scripts/docs/typescript-docs-parser.ts:22-30]()

## Code Generation Architecture

The following diagram illustrates how source schemas and code entities are transformed into generated types and documentation.

```mermaid
graph TB
    subgraph "Source Space"
        CoreSource["packages/core/src/**/*.ts<br/>Source Code & JSDoc"]
        AdminSchema["schema-admin.json<br/>Introspected Admin Schema"]
        ShopSchema["schema-shop.json<br/>Introspected Shop Schema"]
    end
    
    subgraph "Processing Logic"
        TSParser["TypescriptDocsParser<br/>(scripts/docs/typescript-docs-parser.ts)"]
        TSRenderer["TypescriptDocsRenderer<br/>(scripts/docs/typescript-docs-renderer.ts)"]
        GQLGen["generate-graphql-types.ts<br/>(scripts/codegen/generate-graphql-types.ts)"]
        TadaGen["generate-gql-tada-types.ts<br/>(scripts/codegen/generate-gql-tada-types.ts)"]
    end
    
    subgraph "Generated Entity Space"
        CommonTypes["packages/common/src/generated-types.ts<br/>Admin API Types"]
        ShopTypes["packages/common/src/generated-shop-types.ts<br/>Shop API Types"]
        TadaTypes["gql.tada Types<br/>Type-safe GQL for Dashboard"]
        MDXDocs["docs/docs/reference/**/*.mdx<br/>API Reference Pages"]
    end
    
    CoreSource --> TSParser
    TSParser --> TSRenderer
    TSRenderer --> MDXDocs
    
    AdminSchema --> GQLGen
    ShopSchema --> GQLGen
    GQLGen --> CommonTypes
    GQLGen --> ShopTypes
    
    AdminSchema --> TadaGen
    TadaGen --> TadaTypes
```

**Diagram: Code and Type Generation Flow**

**Sources:** [scripts/docs/typescript-docs-parser.ts:22-30](), [scripts/docs/typescript-docs-renderer.ts:25-56](), [package.json:22-23]()

## GraphQL Type Generation

Vendure generates types for multiple environments using different strategies:

### 1. Legacy and Common Types
The `codegen` script uses `@graphql-codegen/cli` along with plugins like `typescript`, `typescript-operations`, and `typed-document-node`. These generate the static type files used by the core and the Angular-based Admin UI.

*   **Command**: `npm run codegen`
*   **Outputs**: 
    *   `packages/common/src/generated-types.ts` [package.json:22]()
    *   `packages/common/src/generated-shop-types.ts` [package.json:22]()

### 2. Modern Type-Safe GraphQL (gql.tada)
For the modern React-based Dashboard, Vendure uses `gql.tada`. This provides "hot" type inference without needing to run a heavy codegen step for every small query change, though an initial schema mapping is generated.

*   **Command**: `npm run codegen:gql-tada` [package.json:23]()
*   **Dependency**: `gql.tada` [packages/dashboard/package.json:109]()

## Documentation Generation

The documentation is generated by parsing the source code and the GraphQL introspection schemas.

### TypeScript API Documentation
The `TypescriptDocsParser` uses the TypeScript Compiler API to extract information from classes, interfaces, enums, and functions decorated with JSDoc tags like `@docsCategory`.

| Class/Function | Role |
| --- | --- |
| `TypescriptDocsParser` | Scans source files and creates `DocsPage` objects. [scripts/docs/typescript-docs-parser.ts:22]() |
| `TypescriptDocsRenderer` | Converts `DocsPage` objects into MDX files with frontmatter. [scripts/docs/typescript-docs-renderer.ts:24]() |
| `generateTypescriptDocs` | Orchestrator function that manages the source directories and output paths. [scripts/docs/generate-typescript-docs.ts:87]() |

**Sources:** [scripts/docs/typescript-docs-parser.ts:104-137](), [scripts/docs/typescript-docs-renderer.ts:60-85]()

### GraphQL API Documentation
The `generate-graphql-docs.ts` script builds a client schema from the JSON introspection files and renders the SDL (Schema Definition Language) into MDX.

*   **Process**:
    1.  Reads `schema-admin.json` or `schema-shop.json`. [scripts/docs/generate-graphql-docs.ts:32]()
    2.  Builds a schema using `buildClientSchema`. [scripts/docs/generate-graphql-docs.ts:50]()
    3.  Strips JSDoc tags and escapes special characters. [scripts/docs/generate-graphql-docs.ts:175-185]()
    4.  Generates reference pages for Queries, Mutations, Types, Inputs, and Enums. [scripts/docs/generate-graphql-docs.ts:38-44]()

## Developer Workflow

### Generating All Artifacts
To ensure the local environment is fully synchronized with the latest schema and code changes, developers use the following scripts:

```bash
# Generate GraphQL types for common and e2e packages
npm run codegen

# Generate both TypeScript and GraphQL reference documentation
npm run docs:build
```

**Sources:** [package.json:21-22]()

### Watch Mode
For documentation development, a watch mode is available to automatically re-generate MDX files when source TypeScript files are modified.

*   **Command**: `ts-node scripts/docs/generate-typescript-docs.ts --watch`
*   **Logic**: Uses `fs.watch` on configured source directories. [scripts/docs/generate-typescript-docs.ts:68-81]()

## Implementation Details: Parser and Renderer

The documentation pipeline bridges the gap between raw source code and the published reference.

```mermaid
graph LR
    subgraph "Natural Language (Comments)"
        JSDoc["/** @docsCategory Orders */<br/>/** @since 2.0 */"]
    end
    
    subgraph "Code Entity Space"
        TS_Decl["ts.InterfaceDeclaration<br/>ts.ClassDeclaration"]
        Parser["TypescriptDocsParser.parse()"]
        InfoObj["ParsedDeclaration Interface"]
    end
    
    subgraph "Output Space"
        Renderer["TypescriptDocsRenderer.render()"]
        MDX["Reference .mdx files"]
    end
    
    JSDoc --> TS_Decl
    TS_Decl --> Parser
    Parser --> InfoObj
    InfoObj --> Renderer
    Renderer --> MDX
```

**Diagram: Documentation Extraction Pipeline**

**Sources:** [scripts/docs/typescript-docs-parser.ts:30-72](), [scripts/docs/typescript-docgen-types.ts:85-91](), [scripts/docs/typescript-docs-renderer.ts:58-85]()

### Key Data Structures
*   **ParsedDeclaration**: A union type representing the metadata for classes, interfaces, enums, functions, and variables. [scripts/docs/typescript-docgen-types.ts:85-91]()
*   **DocsPage**: Groups declarations by category and title for a single output file. [scripts/docs/typescript-docgen-types.ts:30-35]()
*   **TypeMap**: A global map used to create hyperlinks between related types in the generated documentation. [scripts/docs/generate-typescript-docs.ts:92]()

**Sources:** [scripts/docs/typescript-docgen-types.ts:30-91](), [scripts/docs/generate-typescript-docs.ts:92]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup/action.yml](.github/actions/setup/action.yml)
- [.github/workflows/build_and_test.yml](.github/workflows/build_and_test.yml)
- [.github/workflows/codegen.yml](.github/workflows/codegen.yml)
- [.github/workflows/publish_and_install.yml](.github/workflows/publish_and_install.yml)
- [.github/workflows/publish_to_npm.yml](.github/workflows/publish_to_npm.yml)
- [.github/workflows/scripts/dashboard-tests.js](.github/workflows/scripts/dashboard-tests.js)
- [.github/workflows/scripts/setup-test-plugin.js](.github/workflows/scripts/setup-test-plugin.js)
- [.github/workflows/scripts/smoke-tests.js](.github/workflows/scripts/smoke-tests.js)
- [.github/workflows/scripts/test-plugin/dashboard/index.tsx](.github/workflows/scripts/test-plugin/dashboard/index.tsx)
- [.github/workflows/scripts/test-plugin/test.plugin.ts](.github/workflows/scripts/test-plugin/test.plugin.ts)
- [.github/workflows/verdaccio/config.yaml](.github/workflows/verdaccio/config.yaml)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/settings.json](.vscode/settings.json)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [e2e-common/test-config.ts](e2e-common/test-config.ts)
- [packages/admin-ui/README.md](packages/admin-ui/README.md)
- [packages/admin-ui/scripts/extract-translations.js](packages/admin-ui/scripts/extract-translations.js)
- [packages/admin-ui/src/lib/core/src/shared/components/rich-text-editor/prosemirror/inputrules.ts](packages/admin-ui/src/lib/core/src/shared/components/rich-text-editor/prosemirror/inputrules.ts)
- [packages/admin-ui/src/lib/core/src/shared/components/rich-text-editor/prosemirror/keymap.ts](packages/admin-ui/src/lib/core/src/shared/components/rich-text-editor/prosemirror/keymap.ts)
- [packages/core/e2e/default-scheduler-plugin.e2e-spec.ts](packages/core/e2e/default-scheduler-plugin.e2e-spec.ts)
- [packages/core/e2e/default-search-plugin-uuids.e2e-spec.ts](packages/core/e2e/default-search-plugin-uuids.e2e-spec.ts)
- [packages/core/src/common/generate-public-id.ts](packages/core/src/common/generate-public-id.ts)
- [packages/core/src/config/catalog/default-collection-filters.ts](packages/core/src/config/catalog/default-collection-filters.ts)
- [packages/create/templates/vite.config.hbs](packages/create/templates/vite.config.hbs)
- [packages/dashboard/scripts/check-i18n-sync.sh](packages/dashboard/scripts/check-i18n-sync.sh)
- [packages/dev-server/test-plugins/reviews/package.json](packages/dev-server/test-plugins/reviews/package.json)
- [scripts/publish-to-verdaccio.sh](scripts/publish-to-verdaccio.sh)

</details>



This document describes the continuous integration and continuous deployment infrastructure for the Vendure monorepo. It covers GitHub Actions workflows, testing strategies, release processes, and supporting infrastructure.

For information about local development and testing, see [Getting Started](#7.1) and [Testing](#7.4). For details on the build process itself, see [Building and Compilation](#7.3).

## Purpose and Scope

The CI/CD pipeline automates the validation, testing, packaging, and deployment of Vendure packages. The system uses GitHub Actions workflows that execute on every push and pull request, running a comprehensive matrix of tests across multiple Node.js versions, operating systems, and database engines. The pipeline also handles code generation, package publication verification via a local registry, and automated publishing to NPM.

## Workflow Architecture

The CI/CD system consists of primary workflows that coordinate to ensure code quality and reliable releases:

**Workflow Dependency Graph**

```mermaid
graph TB
    Push["Push to master/minor/major<br/>or Pull Request"]
    
    subgraph "Primary Workflows"
        Codegen["codegen.yml<br/>Reusable Workflow<br/>Generate GraphQL Types"]
        BuildTest["build_and_test.yml<br/>Matrix Testing<br/>E2E & Unit Tests"]
        PublishInstall["publish_and_install.yml<br/>Verdaccio Testing<br/>Smoke & Dashboard Tests"]
        PublishNPM["publish_to_npm.yml<br/>Release & Nightly Builds"]
    end
    
    subgraph "Execution Matrix"
        NodeVersions["Node.js Versions<br/>20.x, 22.x, 24.x"]
        OSMatrix["Operating Systems<br/>ubuntu, windows, macos"]
        DBMatrix["Databases<br/>sqljs, mariadb, mysql, postgres"]
    end
    
    subgraph "Test Stages"
        UnitTests["Unit Tests<br/>Vitest"]
        E2ETests["E2E Tests<br/>Multi-DB + Redis"]
        SmokeTests["Smoke Tests<br/>GraphQL API"]
        DashTests["Dashboard Tests<br/>Playwright"]
    end
    
    Push --> Codegen
    Push --> BuildTest
    Push --> PublishInstall
    
    Codegen --> BuildTest
    
    BuildTest --> NodeVersions
    BuildTest --> UnitTests
    BuildTest --> E2ETests
    
    E2ETests --> DBMatrix
    
    PublishInstall --> OSMatrix
    PublishInstall --> NodeVersions
    PublishInstall --> SmokeTests
    PublishInstall --> DashTests
```

Sources: [.github/workflows/build_and_test.yml:1-34](), [.github/workflows/publish_and_install.yml:1-31](), [.github/workflows/publish_to_npm.yml:1-22](), [.github/workflows/codegen.yml:1-26]()

## Build and Test Workflow

The `build_and_test.yml` workflow is the primary validation mechanism, executing on every push and pull request. It runs a comprehensive test matrix across multiple environments. For a detailed breakdown of the matrix and database configurations, see [Build and Test Workflow](#7.6.1).

**Docker Service Configuration**

```mermaid
graph LR
    subgraph "GitHub Actions Services"
        MariaDB["mariadb:11.5<br/>Port: 3306"]
        MySQL["vendure/mysql-8-native-auth<br/>Port: 3306"]
        Postgres["postgres:16<br/>Port: 5432"]
        Redis["redis:7.4.1<br/>Port: 6379"]
    end
    
    subgraph "E2E Test Runner"
        Vitest["Vitest Runner<br/>e2e-common/test-config.ts"]
    end
    
    Vitest -->|"E2E_MARIADB_PORT"| MariaDB
    Vitest -->|"E2E_MYSQL_PORT"| MySQL
    Vitest -->|"E2E_POSTGRES_PORT"| Postgres
    Vitest -->|"E2E_REDIS_PORT"| Redis
```

The workflow defines database services as GitHub Actions service containers. Dynamic port allocation is handled through environment variables passed to the test runner via `test-config.ts`.

Sources: [.github/workflows/build_and_test.yml:148-230](), [e2e-common/test-config.ts:105-139]()

## Publish and Install Workflow

The `publish_and_install.yml` workflow validates the complete package installation flow by publishing to a local Verdaccio registry and then installing via `@vendure/create`. For details on the Verdaccio setup and browser-based smoke tests, see [Publish and Install Workflow](#7.6.2).

**Verdaccio Local Registry Flow**

```mermaid
graph TB
    subgraph "Setup & Publish"
        StartVerdaccio["verdaccio --config config.yaml<br/>Local Registry (Port 4873)"]
        LernaPublish["lerna publish prepatch<br/>--registry localhost:4873"]
    end
    
    subgraph "Install & Test"
        CreateInstall["npx @vendure/create@ci<br/>Scaffold test-app"]
        StartDev["npm run dev<br/>Start Vendure Server"]
        SmokeTests["smoke-tests.js<br/>GraphQL API validation"]
        DashTests["dashboard-tests.js<br/>Playwright UI validation"]
    end
    
    StartVerdaccio --> LernaPublish
    LernaPublish --> CreateInstall
    CreateInstall --> StartDev
    StartDev --> SmokeTests
    SmokeTests --> DashTests
```

Sources: [.github/workflows/publish_and_install.yml:44-66](), [.github/workflows/publish_and_install.yml:123-136]()

## Code Generation Workflow

The `codegen.yml` workflow is a reusable workflow that generates TypeScript types from GraphQL schemas. It ensures that the dual Admin and Shop GraphQL APIs are correctly reflected in the codebase's type system.

**Code Generation Pipeline**

```mermaid
graph LR
    subgraph "Generation Process"
        Build["npm run build:core-common"]
        Codegen["npm run codegen<br/>@graphql-codegen/cli"]
    end
    
    subgraph "Output Entities"
        CommonTypes["packages/common/src/generated-types.ts"]
        AdminUITypes["packages/admin-ui/.../generated-types.ts"]
        E2ETypes["packages/*/e2e/generated-*-types.ts"]
    end
    
    Build --> Codegen
    Codegen --> CommonTypes
    Codegen --> AdminUITypes
    Codegen --> E2ETypes
```

Sources: [.github/workflows/codegen.yml:1-26](), [package.json:22]()

## NPM Publication Workflow

The `publish_to_npm.yml` workflow handles all official releases and nightly pre-release builds. It uses GitHub's "Trusted Publishing" for secure package distribution.

**Publishing Logic**

| Trigger | Branch | Tag | Frequency |
|---------|--------|-----|-----------|
| `release` | master/minor | `latest` | On GitHub Release |
| `schedule` | `master` | `master` | Daily at 02:00 UTC |
| `schedule` | `minor` | `minor` | Daily at 02:00 UTC |
| `workflow_dispatch` | Manual | Manual | On Demand |

Nightly builds only execute if new commits have been detected in the last 24 hours. The workflow uses `lerna version` to bump versions with a timestamp suffix (e.g., `3.1.0-master-202405201200`) before publishing.

Sources: [.github/workflows/publish_to_npm.yml:1-150]()

## E2E Test Configuration

The E2E test infrastructure supports multiple database engines through dynamic configuration and port allocation.

**Port Allocation Strategy**

Each E2E test file receives a unique port to allow parallel test execution without collision. The `getIndexOfTestFileInParentDir` function calculates the index based on alphabetical ordering of test files in the directory.

```typescript
function getBasePort(): number {
    const packageName = process.env.PACKAGE || 'core';
    const offsets: Record<string, number> = {
        core: 3010,
        'asset-server-plugin': 3220,
        'graphiql-plugin': 3230,
        cli: 3240,
    };
    return offsets[packageName] ?? 3250;
}
```

Sources: [e2e-common/test-config.ts:55-64](), [e2e-common/test-config.ts:71-77]()

## Supporting Infrastructure

**Verdaccio Publishing Script**

For local development and testing, the `scripts/publish-to-verdaccio.sh` script automates publishing all packages to a local registry.

**Package Publication Order (Partial)**
1. `@vendure/admin-ui-plugin`
2. `@vendure/asset-server-plugin`
3. `@vendure/common`
4. `@vendure/core`
5. `@vendure/create`
6. ... and remaining plugins/tools.

Sources: [scripts/publish-to-verdaccio.sh:17-32]()

**NPM Script Mapping**

| Script | Command | Purpose |
|--------|---------|---------|
| `npm run build` | `lerna run build` | Compile all packages |
| `npm run test` | `lerna run test` | Run unit tests across monorepo |
| `npm run e2e` | `lerna run e2e` | Run end-to-end tests |
| `npm run codegen` | `ts-node scripts/codegen/...` | Generate GraphQL types |

Sources: [package.json:13-33]()

---

# Page: Build and Test Workflow

# Build and Test Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup/action.yml](.github/actions/setup/action.yml)
- [.github/workflows/build_and_test.yml](.github/workflows/build_and_test.yml)
- [.github/workflows/codegen.yml](.github/workflows/codegen.yml)
- [.github/workflows/publish_and_install.yml](.github/workflows/publish_and_install.yml)
- [.github/workflows/publish_to_npm.yml](.github/workflows/publish_to_npm.yml)
- [.github/workflows/scripts/dashboard-tests.js](.github/workflows/scripts/dashboard-tests.js)
- [.github/workflows/scripts/setup-test-plugin.js](.github/workflows/scripts/setup-test-plugin.js)
- [.github/workflows/scripts/smoke-tests.js](.github/workflows/scripts/smoke-tests.js)
- [.github/workflows/scripts/test-plugin/dashboard/index.tsx](.github/workflows/scripts/test-plugin/dashboard/index.tsx)
- [.github/workflows/scripts/test-plugin/test.plugin.ts](.github/workflows/scripts/test-plugin/test.plugin.ts)
- [.github/workflows/verdaccio/config.yaml](.github/workflows/verdaccio/config.yaml)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/settings.json](.vscode/settings.json)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [e2e-common/test-config.ts](e2e-common/test-config.ts)
- [packages/admin-ui/README.md](packages/admin-ui/README.md)
- [packages/admin-ui/scripts/extract-translations.js](packages/admin-ui/scripts/extract-translations.js)
- [packages/admin-ui/src/lib/core/src/shared/components/rich-text-editor/prosemirror/inputrules.ts](packages/admin-ui/src/lib/core/src/shared/components/rich-text-editor/prosemirror/inputrules.ts)
- [packages/admin-ui/src/lib/core/src/shared/components/rich-text-editor/prosemirror/keymap.ts](packages/admin-ui/src/lib/core/src/shared/components/rich-text-editor/prosemirror/keymap.ts)
- [packages/core/e2e/default-scheduler-plugin.e2e-spec.ts](packages/core/e2e/default-scheduler-plugin.e2e-spec.ts)
- [packages/core/e2e/default-search-plugin-uuids.e2e-spec.ts](packages/core/e2e/default-search-plugin-uuids.e2e-spec.ts)
- [packages/core/src/common/generate-public-id.ts](packages/core/src/common/generate-public-id.ts)
- [packages/core/src/config/catalog/default-collection-filters.ts](packages/core/src/config/catalog/default-collection-filters.ts)
- [packages/create/templates/vite.config.hbs](packages/create/templates/vite.config.hbs)
- [packages/dashboard/scripts/check-i18n-sync.sh](packages/dashboard/scripts/check-i18n-sync.sh)
- [packages/dev-server/test-plugins/reviews/package.json](packages/dev-server/test-plugins/reviews/package.json)
- [scripts/publish-to-verdaccio.sh](scripts/publish-to-verdaccio.sh)

</details>



## Purpose and Scope

This document describes the automated build and test workflow that runs on GitHub Actions for every push and pull request to the Vendure repository. This workflow validates code changes across multiple Node.js versions, operating systems, and database systems to ensure compatibility and correctness.

For information about the publish and installation testing workflow, see [Publish and Install Workflow](#7.6.2). For general development and testing practices, see [Testing](#7.4).

---

## Workflow Overview

The Build and Test workflow is defined in [.github/workflows/build_and_test.yml:1-22]() and executes automatically on:

- Pushes to `master`, `minor`, or `major` branches [.github/workflows/build_and_test.yml:4-8]()
- Pull requests targeting `master`, `minor`, or `major` branches [.github/workflows/build_and_test.yml:13-17]()
- Changes affecting `packages/**`, `package.json`, or `package-lock.json` [.github/workflows/build_and_test.yml:9-12,18-21]()

The workflow uses GitHub Actions concurrency control to cancel in-progress runs when new commits are pushed to the same branch [.github/workflows/build_and_test.yml:26-28]().

**Workflow Execution**

```mermaid
graph TB
    Trigger["Trigger Event<br/>(Push or PR)"]
    Codegen["codegen job<br/>(reusable workflow)"]
    Build["build job<br/>(ubuntu-latest)"]
    Unit["unit-tests job<br/>(Node 20, 22, 24)"]
    DashboardI18n["dashboard-i18n job<br/>(Sync Check)"]
    DashboardE2E["dashboard-e2e job<br/>(Playwright Shards)"]
    E2E_SQLJS["e2e-sqljs<br/>(Node 20, 22, 24)"]
    E2E_DB["e2e-mariadb/mysql/postgres<br/>(Node 22)"]
    
    Trigger --> Codegen
    Trigger --> Build
    Trigger --> Unit
    Trigger --> DashboardI18n
    Trigger --> DashboardE2E
    Trigger --> E2E_SQLJS
    Trigger --> E2E_DB
```

Sources: [.github/workflows/build_and_test.yml:1-34]()

---

## Job Structure

### Codegen Job
The `codegen` job ensures all generated TypeScript types from GraphQL schemas are valid. It uses a reusable workflow [.github/workflows/build_and_test.yml:35-36]().

The codegen process executes [package.json:22]():
```bash
tsc -p scripts/codegen/plugins && ts-node scripts/codegen/generate-graphql-types.ts
```
Sources: [.github/workflows/build_and_test.yml:35-36](), [package.json:22]()

### Build Job
The `build` job validates that the entire monorepo compiles on `ubuntu-latest` [.github/workflows/build_and_test.yml:37-46](). It executes `npm run build`, which triggers `lerna run build` to compile all packages in dependency order [package.json:26]().

### Unit Tests Job
The `unit-tests` job runs the suite across Node 20.x, 22.x, and 24.x [.github/workflows/build_and_test.yml:47-64]().
1. **Setup**: Uses the local setup action [.github/workflows/build_and_test.yml:58-60]().
2. **Lerna CI**: Runs `npx lerna run ci` to prepare packages [.github/workflows/build_and_test.yml:61-62]().
3. **Test**: Executes `npm run test`, which runs `lerna run test --stream --no-bail` [package.json:24]().

### Dashboard Jobs
The workflow includes specialized jobs for the React-based dashboard:
- **Change Detection**: Checks if files in `packages/dashboard/` were modified [.github/workflows/build_and_test.yml:65-86]().
- **i18n Sync**: Validates that translation catalogs are synchronized using `check-i18n-sync.sh` [.github/workflows/build_and_test.yml:87-99]().
- **E2E (Playwright)**: Runs Playwright tests sharded across 4 parallel runners [.github/workflows/build_and_test.yml:100-133]().

---

## E2E Tests Job

The E2E tests validate the full framework against multiple database systems.

### Service Containers
The workflow provisions database and infrastructure containers [.github/workflows/build_and_test.yml:148-245]():

| Service | Image | Role |
|---------|-------|------|
| **Redis** | `redis:7.4.1` | Job queue and caching [.github/workflows/build_and_test.yml:154-157]() |
| **MariaDB** | `mariadb:11.5` | Relational DB testing [.github/workflows/build_and_test.yml:183]() |
| **MySQL** | `vendure/mysql-8-native-auth` | Relational DB testing [.github/workflows/build_and_test.yml:211]() |
| **Postgres** | `postgres:16` | Relational DB testing [.github/workflows/build_and_test.yml:234]() |

### Test Matrix
- **e2e-sqljs**: Runs on Node 20, 22, and 24 (on PR, only Node 22) [.github/workflows/build_and_test.yml:160-161]().
- **e2e-database**: Other databases (MariaDB, MySQL, Postgres) run on Node 22 [.github/workflows/build_and_test.yml:196, 221, 244]().

**Database Connection Mapping**

```mermaid
graph LR
    subgraph "CI Environment"
        DB_VAR["process.env.DB"]
        PORT_VAR["process.env.E2E_POSTGRES_PORT"]
    end

    subgraph "e2e-common/test-config.ts"
        GetConfig["getDbConfig()"]
        SqljsInit["SqljsInitializer"]
        PostgresInit["PostgresInitializer"]
    end

    DB_VAR -->|"postgres"| GetConfig
    PORT_VAR --> GetConfig
    GetConfig --> PostgresInit
    DB_VAR -->|"sqljs"| GetConfig
    GetConfig --> SqljsInit
```

Sources: [.github/workflows/build_and_test.yml:148-245](), [e2e-common/test-config.ts:32-35, 105-139]()

---

## Test Configuration

### Port Allocation Logic
To prevent collisions when Lerna runs tests in parallel, Vendure uses a dynamic port allocation strategy in `e2e-common/test-config.ts`.

1. **Base Port**: Packages are assigned a base offset (Core: 3010, Plugins: 3220+) [e2e-common/test-config.ts:55-64]().
2. **File Index**: The system inspects the file system to find the index of the current test file within its directory [e2e-common/test-config.ts:71-77]().
3. **Final Port**: `BasePort + FileIndex` [e2e-common/test-config.ts:41]().

### Timeout Settings
E2E tests use a significantly higher timeout (`120s`) compared to standard unit tests because the first run involves database generation and data population [e2e-common/test-config.ts:28]().

Sources: [e2e-common/test-config.ts:28, 37-77]()

---

## Publish and Install Validation

Beyond standard builds, Vendure validates the installation process using a local **Verdaccio** registry.

**Installation Smoke Test Flow**

```mermaid
sequenceDiagram
    participant CI as GH Actions
    participant Verdaccio as Local Registry
    participant Create as @vendure/create
    participant App as Test App

    CI->>Verdaccio: Start & Publish all packages
    CI->>Create: npx @vendure/create@ci test-app
    Create->>Verdaccio: Fetch packages
    CI->>App: npm run dev
    CI->>App: Run smoke-tests.js
    App-->>CI: Success/Failure
```

1. **build_and_publish**: Compiles all packages and publishes them to a local Verdaccio instance at `http://localhost:4873` [.github/workflows/publish_and_install.yml:33-66]().
2. **test**: Executes a matrix of OS (Ubuntu, Windows, macOS) and Node versions [.github/workflows/publish_and_install.yml:85-88]().
3. **@vendure/create**: Uses the newly published packages to scaffold a real application [.github/workflows/publish_and_install.yml:131]().
4. **Smoke Tests**: Runs `node .github/workflows/scripts/smoke-tests` against the running dev server [.github/workflows/publish_and_install.yml:136]().

Sources: [.github/workflows/publish_and_install.yml:33-136](), [scripts/publish-to-verdaccio.sh:17-32]()

---

# Page: Publish and Install Workflow

# Publish and Install Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/radix-to-base-ui-migration/01-asChild-to-render.md](.claude/skills/radix-to-base-ui-migration/01-asChild-to-render.md)
- [.claude/skills/radix-to-base-ui-migration/02-form-components.md](.claude/skills/radix-to-base-ui-migration/02-form-components.md)
- [.claude/skills/radix-to-base-ui-migration/03-import-consolidation.md](.claude/skills/radix-to-base-ui-migration/03-import-consolidation.md)
- [.claude/skills/radix-to-base-ui-migration/04-component-api-changes.md](.claude/skills/radix-to-base-ui-migration/04-component-api-changes.md)
- [.claude/skills/radix-to-base-ui-migration/SKILL.md](.claude/skills/radix-to-base-ui-migration/SKILL.md)
- [.github/actions/deploy-vercel/action.yml](.github/actions/deploy-vercel/action.yml)
- [.github/workflows/build_and_test.yml](.github/workflows/build_and_test.yml)
- [.github/workflows/deploy_dashboard.yml](.github/workflows/deploy_dashboard.yml)
- [.github/workflows/publish_and_install.yml](.github/workflows/publish_and_install.yml)
- [.github/workflows/scripts/dashboard-tests.js](.github/workflows/scripts/dashboard-tests.js)
- [.github/workflows/scripts/setup-test-plugin.js](.github/workflows/scripts/setup-test-plugin.js)
- [.github/workflows/scripts/smoke-tests.js](.github/workflows/scripts/smoke-tests.js)
- [.github/workflows/scripts/test-plugin/dashboard/index.tsx](.github/workflows/scripts/test-plugin/dashboard/index.tsx)
- [.github/workflows/scripts/test-plugin/test.plugin.ts](.github/workflows/scripts/test-plugin/test.plugin.ts)
- [.github/workflows/verdaccio/config.yaml](.github/workflows/verdaccio/config.yaml)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/settings.json](.vscode/settings.json)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [e2e-common/test-config.ts](e2e-common/test-config.ts)
- [packages/admin-ui/README.md](packages/admin-ui/README.md)
- [packages/admin-ui/scripts/extract-translations.js](packages/admin-ui/scripts/extract-translations.js)
- [packages/cli/src/commands/codemod/codemod.ts](packages/cli/src/commands/codemod/codemod.ts)
- [packages/create/templates/vite.config.hbs](packages/create/templates/vite.config.hbs)
- [packages/dashboard/scripts/check-i18n-sync.sh](packages/dashboard/scripts/check-i18n-sync.sh)
- [scripts/publish-to-verdaccio.sh](scripts/publish-to-verdaccio.sh)

</details>



## Purpose and Scope

This document describes the `publish_and_install.yml` GitHub Actions workflow which validates that Vendure packages can be successfully published, installed, and used across different operating systems and Node.js versions. This workflow simulates the end-user installation experience by publishing packages to a local npm registry (Verdaccio) and creating a test project using `@vendure/create`.

The workflow ensures that the monorepo structure, managed via Lerna, remains compatible with standard installation tools and that the generated application can successfully bootstrap its core services and admin interfaces.

## Workflow Overview

The `publish_and_install.yml` workflow runs on pushes and pull requests to the `master`, `minor`, and `major` branches [.github/workflows/publish_and_install.yml:1-21](). It is divided into two primary jobs: `build_and_publish` and `test` [.github/workflows/publish_and_install.yml:33-79]().

```mermaid
graph TB
    Trigger["Workflow Trigger<br/>(push/PR to master/minor/major)"]
    
    subgraph Job1 ["Job 1: build_and_publish (ubuntu-latest)"]
        VerdaccioStart["Install & Start Verdaccio<br/>http://localhost:4873"]
        LernaPub["lerna publish prepatch<br/>--dist-tag ci"]
        Artifact["Upload Verdaccio Storage<br/>(verdaccio-storage.tar.gz)"]
    end
    
    subgraph Job2 ["Job 2: test (Matrix Strategy)"]
        Matrix["OS: ubuntu/windows/macos<br/>Node: 20.x, 22.x, 24.x"]
        DownloadArtifact["Download & Extract Storage"]
        InstallVendure["npx @vendure/create@ci test-app"]
        Smoke["Server Smoke Tests<br/>smoke-tests.js"]
        Dashboard["Dashboard Tests<br/>dashboard-tests.js"]
    end
    
    Trigger --> Job1
    Job1 --> Job2
    VerdaccioStart --> LernaPub
    LernaPub --> Artifact
    Matrix --> DownloadArtifact
    DownloadArtifact --> InstallVendure
    InstallVendure --> Smoke
    Smoke --> Dashboard
```

**Workflow Execution Flow**

Sources: [.github/workflows/publish_and_install.yml:1-148]()

## Verdaccio Local Registry

Verdaccio is a lightweight private npm proxy registry used to test package publication and installation without publishing to the real npm registry.

### Configuration and Persistence

The workflow uses a custom configuration file [.github/workflows/verdaccio/config.yaml]() to define how the local registry behaves. In the first job, packages are published to this registry, and the resulting `storage` directory is archived and uploaded as a GitHub artifact [.github/workflows/publish_and_install.yml:67-75](). The second job downloads this artifact to ensure all matrix nodes test against the exact same set of pre-built packages [.github/workflows/publish_and_install.yml:96-109]().

```mermaid
graph LR
    subgraph "Verdaccio Config Entity"
        ConfigFile[".github/workflows/verdaccio/config.yaml"]
        StorageDir["storage/ (Package Tarballs)"]
        HtPasswd["htpasswd (Auth)"]
    end
    
    subgraph "Registry Connectivity"
        VerdaccioServer["localhost:4873"]
        UplinkNPM["npmjs (registry.npmjs.org)"]
    end
    
    ConfigFile --> VerdaccioServer
    VerdaccioServer --> StorageDir
    VerdaccioServer --> HtPasswd
    VerdaccioServer -- "Proxy missing" --> UplinkNPM
```

**Verdaccio Configuration Architecture**

Sources: [.github/workflows/publish_and_install.yml:44-75](), [.github/workflows/verdaccio/config.yaml:7-60]()

### CI Reliability Settings

The configuration includes specific settings to handle the high-concurrency nature of CI:
- **max_body_size**: Set to `1000mb` to accommodate the large `admin-ui` and `core` packages [.github/workflows/verdaccio/config.yaml:10]().
- **uplinks**: Configured with `keepAlive: true` and `maxSockets: 40` to prevent connection exhaustion when proxying to the public npm registry [.github/workflows/verdaccio/config.yaml:24-37]().
- **server**: `keepAliveTimeout` is set to `0` as a workaround for specific Node.js networking issues in CI environments [.github/workflows/verdaccio/config.yaml:65-66]().

## Package Publishing Process

The workflow publishes all packages using Lerna. This process validates the dependency graph and ensures that every package in the monorepo can be packaged into a valid `.tgz` archive.

### Lerna Publish Command

The command used for publishing is:
`npx lerna publish prepatch --preid ci --no-push --no-git-tag-version --no-commit-hooks --force-publish "*" --yes --dist-tag ci --registry http://localhost:4873` [.github/workflows/publish_and_install.yml:66]().

| Argument | Purpose |
|----------|---------|
| `prepatch` | Bumps the version to the next patch (e.g., 3.0.1 -> 3.0.2-ci.0) |
| `--preid ci` | Sets the prerelease identifier to "ci" |
| `--dist-tag ci` | Tags the release as `ci` so it doesn't conflict with `latest` |
| `--force-publish "*"` | Ensures all packages are published even if no changes were detected |

### Manual Publishing Script

For local reproduction, the `scripts/publish-to-verdaccio.sh` script provides a sequence for publishing packages manually in an order that respects internal dependencies [.scripts/publish-to-verdaccio.sh:17-32]().

Sources: [.github/workflows/publish_and_install.yml:66](), [scripts/publish-to-verdaccio.sh:1-32]()

## Installation Testing

The `test` job validates the installation of the `@vendure/create` package. It uses a matrix strategy covering Ubuntu, Windows, and macOS, along with Node versions 20.x, 22.x, and 24.x [.github/workflows/publish_and_install.yml:84-88]().

### Project Scaffolding

The project is created using:
`npx @vendure/create@ci test-app --ci --use-npm --log-level info` [.github/workflows/publish_and_install.yml:131]().

This command:
1. Downloads the `@ci` version of the CLI from the local Verdaccio registry [.github/workflows/publish_and_install.yml:129]().
2. Scaffolds a new Vendure application using the `test-app` name.
3. Installs dependencies using the local registry, ensuring that all `@vendure/*` packages are pulled from Verdaccio rather than the public npm registry.

Sources: [.github/workflows/publish_and_install.yml:80-131]()

## Smoke Tests

Once the application is installed, two types of smoke tests are performed to verify system integrity.

### Server Smoke Tests

The `smoke-tests.js` script validates that the backend can bootstrap and serve requests. It performs the following checks:
1. **Health Check**: Polls `http://localhost:3000/health` until the server returns a successful status [.github/workflows/scripts/smoke-tests.js:19-44]().
2. **Shop API**: Executes a GraphQL query to fetch products and verifies the count [.github/workflows/scripts/smoke-tests.js:46-58]().
3. **Admin API**: Executes a `login` mutation to verify authentication logic and database connectivity [.github/workflows/scripts/smoke-tests.js:60-66]().

### Dashboard Smoke Tests

The `dashboard-tests.js` script uses Playwright to perform browser-based testing of the modern React dashboard [.github/workflows/scripts/dashboard-tests.js:7-13]().

```mermaid
graph TD
    subgraph "Playwright Test Script"
        BrowserInit["chromium.launch()"]
        Navigate["page.goto('http://localhost:5173/dashboard')"]
        LoginForm["Check for login form"]
        AuthAction["Fill superadmin/superadmin & Click Login"]
        VerifyDash["waitForSelector('h1:has-text(Insights)')"]
        VerifyCatalog["Expand Catalog -> Click Products"]
        VerifyPlugin["Check for 'test-component' (Plugin Extension)"]
    end

    subgraph "Vendure System"
        DevServer["npm run dev (Port 3000)"]
        ViteServer["vite dev server (Port 5173)"]
    end

    Navigate --> ViteServer
    AuthAction --> DevServer
    VerifyPlugin -- "Validates" --> DashboardPlugin["vendureDashboardPlugin"]
```

**Dashboard Test Logic**

Key validation points in dashboard tests:
- **Login Success**: Verifies the authentication flow and navigation to the "Insights" page [.github/workflows/scripts/dashboard-tests.js:70-113]().
- **Catalog Navigation**: Verifies that the sidebar navigation works and the product list can be populated from the API [.github/workflows/scripts/dashboard-tests.js:121-160]().
- **Plugin Extensions**: Checks for the presence of a custom UI component (`data-testid="test-component"`) to ensure the dashboard extension API is functional [.github/workflows/scripts/dashboard-tests.js:162-171]().

Sources: [.github/workflows/scripts/smoke-tests.js:1-70](), [.github/workflows/scripts/dashboard-tests.js:1-180]()

## Matrix and Concurrency

To optimize CI usage, the workflow implements specific strategies:
- **Matrix Reduction**: For Pull Requests, the matrix is reduced to a single job (`ubuntu-latest` / `Node 22.x`). For pushes to core branches, the full 9-job matrix is executed [.github/workflows/publish_and_install.yml:87-88]().
- **Concurrency**: The workflow uses a concurrency group based on the PR number or branch reference, with `cancel-in-progress: true` to terminate outdated runs [.github/workflows/publish_and_install.yml:27-29]().

Sources: [.github/workflows/publish_and_install.yml:27-88]()

---

# Page: Contributing

# Contributing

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
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/docs/guides/core-concepts/taxes/index.mdx](docs/docs/guides/core-concepts/taxes/index.mdx)
- [docs/docs/reference/dashboard/components/facet-value-faceted-filter.mdx](docs/docs/reference/dashboard/components/facet-value-faceted-filter.mdx)
- [docs/docs/reference/dashboard/components/facet-value-selector.mdx](docs/docs/reference/dashboard/components/facet-value-selector.mdx)
- [docs/docs/reference/dashboard/hooks/use-facet-value-browser.mdx](docs/docs/reference/dashboard/hooks/use-facet-value-browser.mdx)
- [docs/docs/reference/dashboard/list-views/data-table.mdx](docs/docs/reference/dashboard/list-views/data-table.mdx)
- [e2e-common/test-config.ts](e2e-common/test-config.ts)
- [license/signatures/version1/cla.json](license/signatures/version1/cla.json)
- [packages/admin-ui/README.md](packages/admin-ui/README.md)
- [packages/admin-ui/scripts/extract-translations.js](packages/admin-ui/scripts/extract-translations.js)
- [packages/admin-ui/src/lib/core/src/shared/components/product-multi-selector-dialog/product-multi-selector-dialog.component.html](packages/admin-ui/src/lib/core/src/shared/components/product-multi-selector-dialog/product-multi-selector-dialog.component.html)
- [packages/admin-ui/src/lib/core/src/shared/components/product-multi-selector-dialog/product-multi-selector-dialog.component.scss](packages/admin-ui/src/lib/core/src/shared/components/product-multi-selector-dialog/product-multi-selector-dialog.component.scss)
- [packages/core/e2e/stock-control-multi-location.e2e-spec.ts](packages/core/e2e/stock-control-multi-location.e2e-spec.ts)
- [packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts](packages/core/src/config/catalog/multi-channel-stock-location-strategy.ts)
- [packages/core/src/config/tax/address-based-tax-zone-strategy.spec.ts](packages/core/src/config/tax/address-based-tax-zone-strategy.spec.ts)
- [packages/core/src/config/tax/address-based-tax-zone-strategy.ts](packages/core/src/config/tax/address-based-tax-zone-strategy.ts)
- [packages/core/src/config/tax/default-tax-zone-strategy.ts](packages/core/src/config/tax/default-tax-zone-strategy.ts)
- [packages/core/src/config/tax/tax-zone-strategy.ts](packages/core/src/config/tax/tax-zone-strategy.ts)
- [packages/create/templates/vite.config.hbs](packages/create/templates/vite.config.hbs)
- [packages/dashboard/.gitignore](packages/dashboard/.gitignore)
- [packages/dashboard/e2e/fixtures/custom-history-entry-plugin.ts](packages/dashboard/e2e/fixtures/custom-history-entry-plugin.ts)
- [packages/dashboard/e2e/global-setup.ts](packages/dashboard/e2e/global-setup.ts)
- [packages/dashboard/e2e/playwright.config.ts](packages/dashboard/e2e/playwright.config.ts)
- [packages/dashboard/e2e/tests/catalog/custom-fields.spec.ts](packages/dashboard/e2e/tests/catalog/custom-fields.spec.ts)
- [packages/dashboard/e2e/tests/catalog/product-list.spec.ts](packages/dashboard/e2e/tests/catalog/product-list.spec.ts)
- [packages/dashboard/e2e/tests/sales/orders.spec.ts](packages/dashboard/e2e/tests/sales/orders.spec.ts)
- [packages/dashboard/e2e/utils/vendure-admin-client.ts](packages/dashboard/e2e/utils/vendure-admin-client.ts)
- [packages/dashboard/scripts/check-i18n-sync.sh](packages/dashboard/scripts/check-i18n-sync.sh)
- [packages/dashboard/src/app/routes/_authenticated/_product-variants/product-variants.tsx](packages/dashboard/src/app/routes/_authenticated/_product-variants/product-variants.tsx)
- [packages/dashboard/src/app/routes/_authenticated/_products/products.tsx](packages/dashboard/src/app/routes/_authenticated/_products/products.tsx)
- [packages/dashboard/src/lib/components/data-table/data-table-facet-value-faceted-filter.tsx](packages/dashboard/src/lib/components/data-table/data-table-facet-value-faceted-filter.tsx)
- [packages/dashboard/src/lib/components/shared/facet-value-selector.tsx](packages/dashboard/src/lib/components/shared/facet-value-selector.tsx)
- [scripts/publish-to-verdaccio.sh](scripts/publish-to-verdaccio.sh)

</details>



This document provides guidelines for contributing code, bug fixes, features, and documentation to the Vendure project. It covers the development workflow, commit conventions, testing procedures, and pull request process, as well as AI-assisted development rules.

For information about developing custom plugins or extensions that use Vendure, see [Plugin System](#5). For setting up a new Vendure project, see [Getting Started](#7.1).

## Contribution Workflow Overview

The contribution process follows a standard fork-and-pull-request model with specific conventions for commits and branching.

```mermaid
graph TB
    Fork["Fork Repository<br/>github.com/vendurehq/vendure"]
    Clone["Clone Fork Locally<br/>git clone"]
    Upstream["Add Upstream Remote<br/>git remote add upstream"]
    Branch["Create Feature Branch<br/>git checkout -b feature-name"]
    Develop["Develop Changes<br/>npm run watch"]
    Commit["Commit Changes<br/>type(scope): Message"]
    Push["Push to Fork<br/>git push origin"]
    PR["Create Pull Request<br/>gh pr create"]
    CLA["Sign CLA<br/>Automated bot"]
    Review["Code Review<br/>Maintainers review"]
    Merge["Merge to Main<br/>Automated workflows"]
    
    Fork --> Clone
    Clone --> Upstream
    Upstream --> Branch
    Branch --> Develop
    Develop --> Commit
    Commit --> Push
    Push --> PR
    PR --> CLA
    CLA --> Review
    Review --> Merge
    
    Develop -.->|iterate| Develop
```

**Diagram: Fork and Pull Request Contribution Flow**

Sources: [CONTRIBUTING.md:29-309](), [README.md:57-63]()

## Getting Started

### Creating a Fork

Create a fork of the Vendure repository on GitHub by navigating to [github.com/vendurehq/vendure](https://github.com/vendurehq/vendure) and clicking the fork button. This creates your own copy under your GitHub account.

```bash
# Clone your fork locally
git clone https://github.com/YOUR-USERNAME/vendure.git
cd vendure

# Add the upstream remote
git remote add upstream https://github.com/vendurehq/vendure.git
```

Sources: [CONTRIBUTING.md:31-50]()

### Keeping Your Fork Synchronized

Regularly sync your fork to minimize merge conflicts:

**Option 1: GitHub Web Interface** - Click the "Sync fork" button on your fork's page

**Option 2: GitHub CLI**
```bash
gh repo sync
```

**Option 3: Git Commands**
```bash
# Fetch latest changes from upstream
git fetch upstream
git checkout master

# Merge and push to your fork
git merge upstream/master
git push origin master
```

Sources: [CONTRIBUTING.md:52-89]()

## Development Environment Setup

```mermaid
graph LR
    subgraph "Prerequisites"
        Node["Node.js 22+"]
        Docker["Docker"]
        NPM["npm"]
    end
    
    subgraph "Installation Steps"
        Install["npm install<br/>Root dependencies"]
        Build["npm run build<br/>Compile all packages"]
        DockerUp["docker-compose up -d<br/>Start database"]
        Populate["cd packages/dev-server<br/>npm run populate"]
        DevServer["npm run dev<br/>Start server"]
    end
    
    subgraph "Services"
        MariaDB["mariadb:11.5<br/>Port 3306"]
        Postgres["postgres:16<br/>Port 5432"]
        Elasticsearch["elasticsearch:7.1.1<br/>Port 9200"]
        Redis["redis:7.4.1<br/>Port 6379"]
    end
    
    Node --> Install
    NPM --> Install
    Install --> Build
    Build --> DockerUp
    DockerUp --> MariaDB
    DockerUp --> Postgres
    DockerUp --> Elasticsearch
    DockerUp --> Redis
    Docker --> DockerUp
    DockerUp --> Populate
    Populate --> DevServer
```

**Diagram: Development Environment Setup Sequence**

### 1. Install Dependencies

```bash
npm install
```

The root `package.json` contains build-related dependencies including:
- `@graphql-codegen/*` - TypeScript type generation from GraphQL schemas
- `lerna` - Monorepo package management
- `typescript` - TypeScript compiler
- `vitest` - Unit testing framework

Sources: [CONTRIBUTING.md:96-105]()

### 2. Build All Packages

```bash
npm run build
```

This compiles all TypeScript packages in the monorepo using Lerna. The build process can take several minutes on first run. Built packages are output to each package's `dist` directory.

Sources: [CONTRIBUTING.md:107-112]()

### 3. Start Database Services

```bash
# Start MariaDB (default)
docker-compose up -d mariadb

# Or PostgreSQL
docker-compose up -d postgres_16

# For Elasticsearch plugin development
docker-compose up -d elasticsearch
```

The `docker-compose.yml` file defines services for MariaDB, MySQL, PostgreSQL, Elasticsearch, and Redis. By default, the dev server uses MariaDB unless the `DB` environment variable specifies otherwise.

Sources: [CONTRIBUTING.md:114-129]()

### 4. Populate Test Data

```bash
cd packages/dev-server
npm run populate
```

This creates initial database schema and populates test data. The database type is controlled by the `DB` environment variable:

```bash
# Use PostgreSQL
DB=postgres npm run populate
```

Sources: [CONTRIBUTING.md:131-164]()

### 5. Start Development Server

```bash
cd packages/dev-server
npm run dev
```

The dev server starts with default credentials:
- **Username**: `superadmin`
- **Password**: `superadmin`

Sources: [CONTRIBUTING.md:166-183]()

## AI-Assisted Development (CLAUDE.md)

Vendure includes rules for AI assistants (like Claude) to ensure consistent development practices.

### General Rules
- **Package Management**: Use `npm` for all package operations. Vendure is a Lerna monorepo with fixed versioning [CLAUDE.md:3-4]().
- **Building**: When editing `@vendure/core`, usually watch `@vendure/common` too via `npm run watch:core-common` [CLAUDE.md:13]().
- **Database Switching**: Switch DB with env var: `DB=postgres` or `DB=sqlite` before `npm run populate` [CLAUDE.md:15]().

### Dashboard E2E Testing Rules
When adding new dashboard tests, AI assistants should check existing suites first [CLAUDE.md:23-29]():
- `catalog/product-list.spec.ts`: List behavior (sorting, filtering).
- `catalog/products.spec.ts`: Detail page.
- `catalog/custom-fields.spec.ts`: Custom field rendering.
- `sales/orders.spec.ts`: Order detail and modification.

### Stale Build Gotchas
The `packages/dev-server/dist/` directory accumulates stale Vite build artifacts across branch switches. AI assistants are instructed to `rm -rf packages/dev-server/dist` before rebuilding to avoid interference with `window.schemaInfo` [CLAUDE.md:51]().

Sources: [CLAUDE.md:1-52]()

## Commit Message Format

Vendure uses [Conventional Commits](https://www.conventionalcommits.org/) for all commit messages.

### Format Structure

```
type(scope): Message in present tense

[optional body]

[optional footer]
```

**Commit Type**:
- `feat` - New feature
- `fix` - Bug fix
- `docs` - Documentation changes
- `perf` - Performance improvements
- `refactor` - Refactoring production code
- `test` - Adding/refactoring tests
- `chore` - Updating build tasks/configs

**Scope**: Indicates the package affected (e.g., `admin-ui`, `core`, `common`, `email-plugin`).

Sources: [CONTRIBUTING.md:342-377]()

### Target Branches

| Branch | Purpose | PR Target |
|--------|---------|-----------|
| `master` | Bug fixes and patches | Default |
| `minor` | New features (non-breaking) | New features |
| `major` | Breaking changes | Breaking changes |

Sources: [CONTRIBUTING.md:312-320](), [CLAUDE.md:44-48]()

## Pull Request Process

### Creating Your Pull Request

1. **Create a feature branch**: `git checkout -b your-feature-name`
2. **Make changes and commit**: Use conventional commits.
3. **Push to your fork**: `git push origin your-feature-name`
4. **Create PR**: Use the GitHub web interface or `gh pr create`.

Sources: [CONTRIBUTING.md:253-308]()

### Contributor License Agreement

All contributors must sign the Contributor License Agreement. Signed contributors are tracked in `license/signatures/version1/cla.json`.

| Field | Description |
|-------|-------------|
| `name` | GitHub username |
| `id` | GitHub user ID |
| `pullRequestNo` | The PR where the CLA was signed |

Sources: [license/signatures/version1/cla.json:1-276](), [CONTRIBUTING.md:494-498]()

## Testing

Vendure uses Vitest for unit tests and a custom E2E testing framework.

### Unit Tests
Run unit tests co-located with source files (`.spec.ts`):
```bash
npm run test
```
Sources: [CONTRIBUTING.md:414-420]()

### E2E Tests
E2E tests use the `@vendure/testing` package and dynamic port allocation to prevent collisions.

```mermaid
classDiagram
    class TestConfig {
        +getBasePort()
        +getDbConfig()
        +testConfig()
    }
    class DBInitializer {
        <<interface>>
    }
    class SqljsInitializer {
    }
    class PostgresInitializer {
    }
    
    TestConfig ..> DBInitializer : registers
    DBInitializer <|-- SqljsInitializer
    DBInitializer <|-- PostgresInitializer
```

**Diagram: E2E Test Configuration Structure**

The `testConfig()` function merges the default configuration with dynamic port logic based on the test file's index [e2e-common/test-config.ts:37-48]().

Sources: [e2e-common/test-config.ts:1-139](), [CONTRIBUTING.md:422-426]()

## CI/CD Pipeline

The CI pipeline is managed via GitHub Actions.

### Build and Test Workflow
Runs on push/PR to `master`, `minor`, or `major`.
- **Matrix**: Tests across Node versions (20.x, 22.x, 24.x) and databases (sqljs, mariadb, mysql, postgres) [.github/workflows/build_and_test.yml:160-161, 195-196]().
- **Services**: Spins up Redis, MariaDB, MySQL, and Postgres containers [.github/workflows/build_and_test.yml:179-192]().

### Publish and Install Workflow
Validates the full installation flow.
1. **Verdaccio**: Starts a local npm registry [.github/workflows/publish_and_install.yml:44-51]().
2. **Lerna Publish**: Publishes all packages to the local registry [.github/workflows/publish_and_install.yml:62-66]().
3. **Create App**: Runs `npx @vendure/create@ci` to scaffold a new project [.github/workflows/publish_and_install.yml:123-131]().
4. **Smoke Tests**: Runs server and dashboard smoke tests against the installed app [.github/workflows/publish_and_install.yml:132-136]().

Sources: [.github/workflows/build_and_test.yml:1-210](), [.github/workflows/publish_and_install.yml:1-148]()

## Localization

### Extraction
Translation keys are extracted from the Admin UI source code and synced with JSON files in `src/lib/static/i18n-messages/`.

```bash
npm run extract-translations
```

Sources: [packages/admin-ui/README.md:32-35](), [packages/admin-ui/scripts/extract-translations.js:1-116]()

### Coverage
The `i18n-coverage.json` file tracks the percentage of translated tokens for each supported language [packages/admin-ui/README.md:45]().

Sources: [packages/admin-ui/README.md:28-51]()

---

# Page: Vendure CLI

# Vendure CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/guides/developer-guide/cli/add-command.webp](docs/docs/guides/developer-guide/cli/add-command.webp)
- [docs/docs/guides/developer-guide/cli/migrate-command.webp](docs/docs/guides/developer-guide/cli/migrate-command.webp)
- [docs/docs/guides/developer-guide/error-handling/index.mdx](docs/docs/guides/developer-guide/error-handling/index.mdx)
- [docs/docs/guides/developer-guide/plugins/index.mdx](docs/docs/guides/developer-guide/plugins/index.mdx)
- [docs/docs/guides/storefront/codegen/index.mdx](docs/docs/guides/storefront/codegen/index.mdx)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/src/commands/add/add.ts](packages/cli/src/commands/add/add.ts)
- [packages/cli/src/commands/add/api-extension/add-api-extension.ts](packages/cli/src/commands/add/api-extension/add-api-extension.ts)
- [packages/cli/src/commands/add/codegen/add-codegen.ts](packages/cli/src/commands/add/codegen/add-codegen.ts)
- [packages/cli/src/commands/add/codegen/codegen-config-ref.ts](packages/cli/src/commands/add/codegen/codegen-config-ref.ts)
- [packages/cli/src/commands/add/entity/add-entity.ts](packages/cli/src/commands/add/entity/add-entity.ts)
- [packages/cli/src/commands/add/entity/codemods/add-entity-to-plugin/add-entity-to-plugin.spec.ts](packages/cli/src/commands/add/entity/codemods/add-entity-to-plugin/add-entity-to-plugin.spec.ts)
- [packages/cli/src/commands/add/entity/codemods/add-entity-to-plugin/add-entity-to-plugin.ts](packages/cli/src/commands/add/entity/codemods/add-entity-to-plugin/add-entity-to-plugin.ts)
- [packages/cli/src/commands/add/entity/templates/entity-translation.template.ts](packages/cli/src/commands/add/entity/templates/entity-translation.template.ts)
- [packages/cli/src/commands/add/entity/templates/entity.template.ts](packages/cli/src/commands/add/entity/templates/entity.template.ts)
- [packages/cli/src/commands/add/job-queue/add-job-queue.ts](packages/cli/src/commands/add/job-queue/add-job-queue.ts)
- [packages/cli/src/commands/add/plugin/create-new-plugin.ts](packages/cli/src/commands/add/plugin/create-new-plugin.ts)
- [packages/cli/src/commands/add/service/add-service.ts](packages/cli/src/commands/add/service/add-service.ts)
- [packages/cli/src/commands/add/ui-extensions/add-ui-extensions.ts](packages/cli/src/commands/add/ui-extensions/add-ui-extensions.ts)
- [packages/cli/src/commands/add/ui-extensions/codemods/add-ui-extension-static-prop/add-ui-extension-static-prop.spec.ts](packages/cli/src/commands/add/ui-extensions/codemods/add-ui-extension-static-prop/add-ui-extension-static-prop.spec.ts)
- [packages/cli/src/commands/add/ui-extensions/codemods/add-ui-extension-static-prop/add-ui-extension-static-prop.ts](packages/cli/src/commands/add/ui-extensions/codemods/add-ui-extension-static-prop/add-ui-extension-static-prop.ts)
- [packages/cli/src/commands/add/ui-extensions/codemods/update-admin-ui-plugin-init/update-admin-ui-plugin-init.spec.ts](packages/cli/src/commands/add/ui-extensions/codemods/update-admin-ui-plugin-init/update-admin-ui-plugin-init.spec.ts)
- [packages/cli/src/commands/add/ui-extensions/codemods/update-admin-ui-plugin-init/update-admin-ui-plugin-init.ts](packages/cli/src/commands/add/ui-extensions/codemods/update-admin-ui-plugin-init/update-admin-ui-plugin-init.ts)
- [packages/cli/src/constants.ts](packages/cli/src/constants.ts)
- [packages/cli/src/shared/cli-command.ts](packages/cli/src/shared/cli-command.ts)
- [packages/cli/src/shared/entity-ref.ts](packages/cli/src/shared/entity-ref.ts)
- [packages/cli/src/shared/service-ref.ts](packages/cli/src/shared/service-ref.ts)
- [packages/cli/src/shared/shared-prompts.ts](packages/cli/src/shared/shared-prompts.ts)
- [packages/cli/src/shared/vendure-plugin-ref.ts](packages/cli/src/shared/vendure-plugin-ref.ts)
- [packages/cli/src/utilities/ast-utils.ts](packages/cli/src/utilities/ast-utils.ts)
- [packages/cli/src/utilities/testing-utils.ts](packages/cli/src/utilities/testing-utils.ts)
- [packages/core/src/common/error/error-result.ts](packages/core/src/common/error/error-result.ts)
- [packages/dev-server/example-plugins/wishlist-plugin/service/wishlist.service.ts](packages/dev-server/example-plugins/wishlist-plugin/service/wishlist.service.ts)

</details>



The `@vendure/cli` package provides a command-line interface designed to accelerate Vendure development through automated scaffolding and code manipulation (codemods). It handles the creation of plugins, entities, services, and API extensions, while automatically managing imports and configuration updates within the TypeScript source code.

## Overview and Architecture

The CLI is built using `commander` for command parsing [packages/cli/package.json:42-42](), `@clack/prompts` for the interactive terminal UI [packages/cli/package.json:39-39](), and `ts-morph` for Abstract Syntax Tree (AST) manipulation [packages/cli/package.json:47-47]().

### Data Flow: Interactive to Code Entity

The CLI bridges the gap between user intent (Natural Language Space) and the physical codebase (Code Entity Space) by analyzing the existing project structure before applying changes.

**Project Analysis & Selection Flow**
1.  **Analyze Project**: The CLI locates `tsconfig.json` and `package.json` to identify if it is operating within a standard repository or a monorepo [packages/cli/src/utilities/ast-utils.ts:58-65]().
2.  **AST Discovery**: Using `ts-morph`, it scans the project for classes decorated with `@VendurePlugin` [packages/cli/src/utilities/ast-utils.ts:107-121]().
3.  **User Selection**: The user selects a target plugin from the discovered list [packages/cli/src/shared/shared-prompts.ts:96-116]().
4.  **Codemod Application**: The CLI generates new files from templates and injects references into the target plugin's metadata [packages/cli/src/commands/add/plugin/create-new-plugin.ts:93-105]().

### Command Execution Model

The CLI supports two primary modes:
-   **Interactive Mode**: Guided walkthrough using prompts (e.g., `npx vendure add`).
-   **Non-Interactive Mode**: Command execution via flags for CI/CD or power users (e.g., `npx vendure add --plugin my-plugin`) [packages/cli/src/commands/add/add.ts:58-67]().

| Feature | Interactive Command | Non-Interactive Flags |
| :--- | :--- | :--- |
| **Create Plugin** | `vendure add` -> "Create a new Vendure plugin" | `-p <name>` |
| **Add Entity** | `vendure add` -> "Add a new entity to a plugin" | `-e <name> --selected-plugin <plugin>` |
| **Add Service** | `vendure add` -> "Add a new service to a plugin" | `-s <name> --selected-plugin <plugin>` |
| **API Extension** | `vendure add` -> "Adds GraphQL API extensions" | `-a <plugin> --query-name <name>` |

**Sources:** [packages/cli/src/commands/add/add.ts:19-56](), [packages/cli/src/commands/add/plugin/create-new-plugin.ts:22-27]()

## Scaffolding Logic

### Plugin Creation
When creating a new plugin, the CLI:
1.  Generates a directory structure (e.g., `src/plugins/my-feature/`) [packages/cli/src/commands/add/plugin/create-new-plugin.ts:65-67]().
2.  Creates a boilerplate plugin class using `plugin.template.ts` [packages/cli/src/commands/add/plugin/create-new-plugin.ts:181-185]().
3.  **Automatic Registration**: It uses `VendureConfigRef` to find the main configuration file and adds the new plugin to the `plugins` array [packages/cli/src/commands/add/plugin/create-new-plugin.ts:98-104]().

### Entity and Service Generation
The CLI handles complex boilerplate for entities, including translatable fields and custom field support.

**Entity Scaffolding Process**
-   **Templates**: Uses `entity.template.ts` and `entity-translation.template.ts` [packages/cli/src/commands/add/entity/add-entity.ts:162-171]().
-   **Feature Toggling**: Based on user input, it removes unused properties (like `translations` or `customFields`) from the generated AST before saving [packages/cli/src/commands/add/entity/add-entity.ts:178-189]().
-   **Plugin Linking**: Calls `addEntityToPlugin` to update the `@VendurePlugin` decorator's `entities` array [packages/cli/src/commands/add/entity/add-entity.ts:91-96]().

**Service Scaffolding Process**
-   Supports **Basic** (empty) or **Entity** (CRUD) services [packages/cli/src/commands/add/service/add-service.ts:79-93]().
-   For Entity services, it automatically injects `TransactionalConnection` and scaffolds `findAll`, `findOne`, `create`, `update`, and `delete` methods [packages/cli/src/commands/add/service/add-service.ts:103-135]().

**Sources:** [packages/cli/src/commands/add/entity/add-entity.ts:78-107](), [packages/cli/src/commands/add/service/add-service.ts:42-135]()

## API and UI Extensions

### GraphQL API Extensions
The CLI automates the creation of GraphQL resolvers and schema extensions:
1.  **Resolver Generation**: Creates a new `.resolver.ts` file [packages/cli/src/commands/add/api-extension/add-api-extension.ts:180-185]().
2.  **Schema Definition**: Generates a `gql` string literal containing the new Query/Mutation types [packages/cli/src/commands/add/api-extension/add-api-extension.ts:146-157]().
3.  **Dependency Injection**: Automatically injects the relevant Service into the Resolver's constructor [packages/cli/src/commands/add/api-extension/add-api-extension.ts:121-132]().

### Admin UI Extensions
Setting up UI extensions involves both code changes and dependency management:
1.  **Package Installation**: Detects the package manager (npm, yarn, pnpm) and installs `@vendure/ui-devkit` [packages/cli/src/commands/add/ui-extensions/add-ui-extensions.ts:70-96]().
2.  **Scaffolding**: Creates `ui/providers.ts` and `ui/routes.ts` within the plugin directory [packages/cli/src/commands/add/ui-extensions/add-ui-extensions.ts:98-109]().
3.  **Static Property**: Adds a `static ui` property to the Plugin class to point to the extension files [packages/cli/src/commands/add/ui-extensions/add-ui-extensions.ts:67-67]().

**Sources:** [packages/cli/src/commands/add/api-extension/add-api-extension.ts:49-145](), [packages/cli/src/commands/add/ui-extensions/add-ui-extensions.ts:29-137]()

## Codemods and AST Manipulation

The CLI relies on a set of "Ref" classes that wrap `ts-morph` nodes to provide high-level manipulation APIs.

### Key Implementation Classes

| Class | Responsibility |
| :--- | :--- |
| `VendureConfigRef` | Locates and modifies the `VendureConfig` object in the project [packages/cli/src/shared/vendure-config-ref.ts](). |
| `VendurePluginRef` | Manipulates the `@VendurePlugin` decorator (adding entities, providers, etc.) [packages/cli/src/shared/vendure-plugin-ref.ts](). |
| `EntityRef` | Wraps an Entity class to extract metadata or modify its structure [packages/cli/src/shared/entity-ref.ts](). |
| `PackageJson` | Manages `package.json` dependencies and scripts [packages/cli/src/shared/package-json-ref.ts](). |

### AST Manipulation Logic
The CLI uses `addImportsToFile` to ensure that when a new entity or service is created, the correct relative import paths are calculated and added to the plugin file, preventing duplicate imports [packages/cli/src/utilities/ast-utils.ts:123-162]().

```mermaid
graph TD
    subgraph "Natural Language Space (User Input)"
        Input["User selects 'Add Entity'"]
        Name["User types 'ProductReview'"]
    end

    subgraph "Code Entity Space (AST Manipulation)"
        Analyze["analyzeProject()"]
        FindPlugin["getPluginClasses()"]
        CreateFile["createFile(entity.template.ts)"]
        UpdatePlugin["VendurePluginRef.addEntity()"]
        Save["project.save()"]
    end

    Input --> Analyze
    Analyze --> FindPlugin
    Name --> CreateFile
    CreateFile --> UpdatePlugin
    UpdatePlugin --> Save
```

**Sources:** [packages/cli/src/utilities/ast-utils.ts:107-162](), [packages/cli/src/shared/shared-prompts.ts:52-94]()

## GraphQL Codegen Integration

The CLI provides an `add-codegen` command to automate the setup of `@graphql-codegen`.

**Implementation Details:**
1.  **Dependency Setup**: Installs `@graphql-codegen/cli` and relevant plugins [packages/cli/src/commands/add/codegen/add-codegen.ts:47-79]().
2.  **Config Generation**: Creates or updates `codegen.ts` in the project root [packages/cli/src/commands/add/codegen/add-codegen.ts:85-85]().
3.  **Plugin Mapping**: Iterates through all plugins and adds entries to the `generates` object, mapping plugin GraphQL schemas to generated TypeScript types [packages/cli/src/commands/add/codegen/add-codegen.ts:91-117]().

```mermaid
graph LR
    subgraph "Vendure CLI"
        AC["addCodegenCommand"]
        CCR["CodegenConfigRef"]
    end
    
    subgraph "Filesystem"
        CG["codegen.ts"]
        PJ["package.json"]
    end

    AC --> CCR
    CCR -->|Writes| CG
    AC -->|Adds 'codegen' script| PJ
```

**Sources:** [packages/cli/src/commands/add/codegen/add-codegen.ts:29-136](), [packages/cli/src/commands/add/codegen/codegen-config-ref.ts]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [packages/core/e2e/entity-serialization.e2e-spec.ts](packages/core/e2e/entity-serialization.e2e-spec.ts)
- [packages/core/src/api/resolvers/admin/job.resolver.ts](packages/core/src/api/resolvers/admin/job.resolver.ts)
- [packages/core/src/api/schema/admin-api/job.api.graphql](packages/core/src/api/schema/admin-api/job.api.graphql)
- [packages/core/src/config/job-queue/job-queue-strategy.ts](packages/core/src/config/job-queue/job-queue-strategy.ts)
- [packages/core/src/job-queue/in-memory-job-queue-strategy.spec.ts](packages/core/src/job-queue/in-memory-job-queue-strategy.spec.ts)
- [packages/core/src/job-queue/in-memory-job-queue-strategy.ts](packages/core/src/job-queue/in-memory-job-queue-strategy.ts)
- [packages/core/src/job-queue/job-buffer/testing-job-buffer-storage-strategy.ts](packages/core/src/job-queue/job-buffer/testing-job-buffer-storage-strategy.ts)
- [packages/core/src/job-queue/job-queue.service.spec.ts](packages/core/src/job-queue/job-queue.service.spec.ts)
- [packages/core/src/job-queue/job-queue.service.ts](packages/core/src/job-queue/job-queue.service.ts)
- [packages/core/src/job-queue/job-queue.ts](packages/core/src/job-queue/job-queue.ts)
- [packages/core/src/job-queue/job.spec.ts](packages/core/src/job-queue/job.spec.ts)
- [packages/core/src/job-queue/job.ts](packages/core/src/job-queue/job.ts)
- [packages/core/src/job-queue/polling-job-queue-strategy.ts](packages/core/src/job-queue/polling-job-queue-strategy.ts)
- [packages/core/src/job-queue/testing-job-queue-strategy.ts](packages/core/src/job-queue/testing-job-queue-strategy.ts)
- [packages/core/src/job-queue/types.ts](packages/core/src/job-queue/types.ts)
- [packages/core/src/plugin/default-job-queue-plugin/default-job-queue-plugin.ts](packages/core/src/plugin/default-job-queue-plugin/default-job-queue-plugin.ts)
- [packages/core/src/plugin/default-job-queue-plugin/sql-job-queue-strategy.ts](packages/core/src/plugin/default-job-queue-plugin/sql-job-queue-strategy.ts)
- [packages/core/src/plugin/index.ts](packages/core/src/plugin/index.ts)
- [packages/dev-server/test-plugins/job-queue-test/job-queue-test-plugin.ts](packages/dev-server/test-plugins/job-queue-test/job-queue-test-plugin.ts)

</details>



This document covers advanced features and architectural patterns in Vendure that enable scalability, performance optimization, and extensibility. These topics include caching mechanisms, background job processing, multi-channel operations, performance tuning, and event-driven architecture.

For basic configuration concepts, see [Configuration System](#2.1). For plugin development patterns, see [Plugin System](#5).

---

## 8.1 Caching Strategy

Vendure implements a flexible caching system through the `CacheStrategy` interface, which provides tag-based invalidation and supports multiple backend implementations.

### Cache Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        Services["Core Services<br/>(OrderService, ProductService)"]
        CacheService["CacheService"]
    end
    
    subgraph "Cache Strategy Layer"
        CacheStrategy["CacheStrategy Interface"]
        InMemoryCache["InMemoryCacheStrategy"]
        RedisCache["RedisCacheStrategy<br/>(Plugin)"]
        SQLCache["SQLCacheStrategy<br/>(Plugin)"]
    end
    
    subgraph "Storage Backends"
        Memory["In-Memory Map"]
        Redis["Redis Server"]
        Database["SQL Database"]
    end
    
    subgraph "Session Cache"
        SessionStrategy["SessionCacheStrategy"]
        DefaultSessionCache["DefaultSessionCacheStrategy"]
    end
    
    Services --> CacheService
    CacheService --> CacheStrategy
    CacheStrategy --> InMemoryCache
    CacheStrategy --> RedisCache
    CacheStrategy --> SQLCache
    
    InMemoryCache --> Memory
    RedisCache --> Redis
    SQLCache --> Database
    
    Services --> SessionStrategy
    SessionStrategy --> DefaultSessionCache
    DefaultSessionCache --> CacheStrategy
```

Sources: [packages/core/src/config/vendure-config.ts:62](), [packages/core/src/config/default-config.ts:247-249]()

### Cache Configuration

The cache strategy is configured in `VendureConfig.systemOptions`. The `InMemoryCacheStrategy` maintains an LRU (Least Recently Used) cache. For production deployments with multiple server instances, a distributed cache like Redis should be used via a plugin.

Sources: [packages/core/src/config/default-config.ts:247-249](), [packages/core/src/config/vendure-config.ts:1000-1013]()

### Tag-Based Cache Invalidation

Vendure's cache system supports tag-based invalidation, allowing precise cache clearing when entities change. When an entity is modified, related cache entries with matching tags are automatically cleared, ensuring data consistency across the application.

Sources: [packages/core/src/config/vendure-config.ts:1000-1013]()

### Session Caching

Sessions are cached separately using `SessionCacheStrategy`, which defaults to using the main `CacheStrategy`. The `sessionCacheTTL` determines how long session data remains cached before being refreshed from the database.

Sources: [packages/core/src/config/vendure-config.ts:415-430](), [packages/core/src/config/default-config.ts:97-108]()

### Cache Strategy Lifecycle

Cache strategies implement the `InjectableStrategy` interface, allowing initialization and cleanup. The `init()` method receives an `Injector` instance, enabling strategies to access other services during initialization.

Sources: [packages/core/src/common/types/injectable-strategy.ts:1-33]()

For details, see [Caching Strategy](#8.1).

---

## 8.2 Job Queue System

The job queue system handles background processing, scheduled tasks, and asynchronous operations. It supports multiple backend implementations and provides buffering mechanisms for high-throughput scenarios.

### Job Queue Architecture

```mermaid
graph TB
    subgraph "Job_Creation"
        Services["Services<br/>(OrderService, CollectionService)"]
        JobQueueService["JobQueueService"]
    end
    
    subgraph "Queue_Strategy_Layer"
        JobQueueStrategy["JobQueueStrategy Interface"]
        InMemoryQueue["InMemoryJobQueueStrategy"]
        SqlQueue["SqlJobQueueStrategy"]
        BullMQQueue["BullMQJobQueueStrategy"]
    end
    
    subgraph "Job_Processing"
        Worker["Worker Process<br/>bootstrapWorker()"]
        JobRunner["Job Runner"]
    end
    
    subgraph "Job_Buffering"
        BufferService["JobBufferService"]
        SqlBuffer["SqlJobBufferStorageStrategy"]
    end
    
    Services --> JobQueueService
    JobQueueService --> JobQueueStrategy
    JobQueueStrategy --> InMemoryQueue
    JobQueueStrategy --> SqlQueue
    JobQueueStrategy --> BullMQQueue
    
    JobQueueService --> BufferService
    BufferService --> SqlBuffer
    
    JobQueueStrategy --> Worker
    Worker --> JobRunner
```

Sources: [packages/core/src/job-queue/job-queue.service.ts:51-215](), [packages/core/src/config/vendure-config.ts:880-902]()

### Core Components

| Class/Interface | Role | Location |
|---|---|---|
| `JobQueueService` | Main entry point for creating and managing queues | [packages/core/src/job-queue/job-queue.service.ts:51-215]() |
| `JobQueue` | Represents a specific named queue for processing jobs | [packages/core/src/job-queue/job-queue.ts:22-110]() |
| `Job` | Entity representing a single unit of background work | [packages/core/src/job-queue/job.ts:37-227]() |
| `JobQueueStrategy` | Interface for queue backends (SQL, Redis, etc.) | [packages/core/src/config/job-queue/job-queue-strategy.ts:1-48]() |
| `SqlJobQueueStrategy` | Default strategy using the main SQL database | [packages/core/src/plugin/default-job-queue-plugin/sql-job-queue-strategy.ts:22-156]() |

### Job States

Jobs move through a lifecycle defined by the `JobState` enum:
* `PENDING`: Created but not yet picked up by a worker.
* `RUNNING`: Currently being processed.
* `COMPLETED`: Successfully finished.
* `RETRYING`: Failed but scheduled for another attempt based on `backoffStrategy`.
* `FAILED`: Exceeded retry limit or encountered a terminal error.
* `CANCELLED`: Manually stopped via API.

Sources: [packages/core/src/api/schema/admin-api/job.api.graphql:27-34](), [packages/core/src/job-queue/job.ts:154-190]()

### Job Buffering

The `JobBufferService` allows collecting jobs (e.g., search index updates) and flushing them in batches. This is managed via `JobBuffer` instances and stored using a `JobBufferStorageStrategy`.

Sources: [packages/core/src/job-queue/job-queue.service.ts:117-170](), [packages/core/src/plugin/default-job-queue-plugin/sql-job-buffer-storage-strategy.ts:1-20]()

For details, see [Job Queue System](#8.2).

---

## 8.3 Multi-Channel Architecture

Vendure's multi-channel system enables a single application instance to serve multiple storefronts, marketplaces, or sales channels with channel-specific data and configurations.

### Channel Data Model

Channels are used to isolate data. Entities like `Product`, `ProductVariant`, and `Collection` are assigned to channels. `ProductVariantPrice` and `StockLevel` are specifically channel-aware, allowing different prices and inventory counts per channel.

Sources: [packages/core/src/config/vendure-config.ts:177-179](), [packages/core/src/config/vendure-config.ts:730-738]()

### Channel Identification

Channels are identified by a token passed in the request header or query parameter (defaulting to `vendure-token`). The `RequestContext` carries this `channelId` through the service layer.

Sources: [packages/core/src/config/default-config.ts:73-95]()

For details, see [Multi-Channel Architecture](#8.3).

---

## 8.4 Performance Optimization

Performance in Vendure is achieved through efficient database usage, background processing, and strategic caching.

### Optimization Strategies

* **Database Indexing**: Core entities use optimized indexes for common lookups.
* **List Query Limits**: `apiOptions` enforce limits like `shopListQueryLimit` and `adminListQueryLimit` to prevent resource exhaustion.
* **Asynchronous Operations**: Heavy tasks like collection filter updates are offloaded to the Job Queue.
* **Entity Caching**: Frequently accessed settings like Channels and Zones are cached via `entityOptions` TTLs.

Sources: [packages/core/src/config/vendure-config.ts:145-154](), [packages/core/src/config/vendure-config.ts:798-807]()

For details, see [Performance Optimization](#8.4).

---

## 8.5 Event System

The `EventBus` is a central hub for publishing and subscribing to domain events within the application.

### Event Propagation

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        Action["Something happens in the system"]
    end
    
    subgraph "Code_Entity_Space"
        Service["OrderService"]
        Event["OrderStateTransitionEvent"]
        Bus["EventBus"]
        Plugin["EmailPlugin"]
    end
    
    Action -- "triggers" --> Service
    Service -- "publishes" --> Event
    Event -- "via" --> Bus
    Bus -- "notifies" --> Plugin
```

Sources: [packages/core/src/config/config.module.ts:15-37]()

### Domain Events

Events are TypeScript classes representing specific occurrences, such as:
* `OrderStateTransitionEvent`: Published when an order changes status.
* `ProductEvent`: Published when a product is created or updated.
* `AccountRegistrationEvent`: Published when a new user registers.

Plugins use the `EventBus.ofType()` method to filter and react to specific event types.

Sources: [packages/core/src/plugin/default-job-queue-plugin/default-job-queue-plugin.ts:146-150]() (Example of task scheduling via events/scheduler)

For details, see [Event System](#8.5).

---

# Page: Caching Strategy

# Caching Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [packages/core/src/app.module.ts](packages/core/src/app.module.ts)
- [packages/core/src/bootstrap.ts](packages/core/src/bootstrap.ts)
- [packages/core/src/common/types/injectable-strategy.ts](packages/core/src/common/types/injectable-strategy.ts)
- [packages/core/src/config/config.module.ts](packages/core/src/config/config.module.ts)
- [packages/core/src/config/config.service.mock.ts](packages/core/src/config/config.service.mock.ts)
- [packages/core/src/config/config.service.ts](packages/core/src/config/config.service.ts)
- [packages/core/src/config/default-config.ts](packages/core/src/config/default-config.ts)
- [packages/core/src/config/index.ts](packages/core/src/config/index.ts)
- [packages/core/src/config/tax/default-order-tax-calculation-strategy.ts](packages/core/src/config/tax/default-order-tax-calculation-strategy.ts)
- [packages/core/src/config/tax/order-level-tax-calculation-strategy.ts](packages/core/src/config/tax/order-level-tax-calculation-strategy.ts)
- [packages/core/src/config/tax/order-tax-calculation-strategy.spec.ts](packages/core/src/config/tax/order-tax-calculation-strategy.spec.ts)
- [packages/core/src/config/tax/order-tax-calculation-strategy.ts](packages/core/src/config/tax/order-tax-calculation-strategy.ts)
- [packages/core/src/config/vendure-config.ts](packages/core/src/config/vendure-config.ts)
- [packages/core/src/entity/custom-entity-fields.ts](packages/core/src/entity/custom-entity-fields.ts)

</details>



This document describes Vendure's caching infrastructure, including the `CacheStrategy` interface, tag-based invalidation mechanisms, and implementation details within the core configuration system. The caching system is designed to improve performance for frequently accessed data while maintaining consistency across multi-channel and distributed deployments.

## Overview

Vendure's caching system provides a flexible, strategy-based approach to caching data with automatic invalidation capabilities. The system supports multiple storage backends through the `CacheStrategy` interface and implements tag-based invalidation to handle complex dependency relationships between cached data.

Key characteristics:
- **Strategy-based architecture**: Pluggable cache backends via `CacheStrategy` [[packages/core/src/config/system/cache-strategy.ts:1-30]]().
- **Tag-based invalidation**: Invalidate related cache entries by tags.
- **TTL support**: Automatic expiration of cached data.
- **Channel-aware**: Respects multi-channel data isolation via `RequestContext`.
- **Type-safe**: Generic types for cache values.

## Core Architecture

The caching system is integrated into the global `VendureConfig` under `systemOptions`. Strategies are initialized during the application bootstrap process and can utilize the `Injector` to access other services.

### System Components Diagram

```mermaid
graph TB
    subgraph "Configuration Space"
        VC["VendureConfig"]
        SO["SystemOptions"]
        CS_INT["CacheStrategy (Interface)"]
    end

    subgraph "Code Entities"
        C_MOD["ConfigModule"]
        C_SRV["ConfigService"]
        IM_CS["InMemoryCacheStrategy"]
    end

    VC --> SO
    SO -->|"cacheStrategy"| CS_INT
    
    C_MOD -->|"provides"| C_SRV
    C_SRV -->|"reads"| VC
    
    IM_CS --|> CS_INT
    
    C_MOD -->|"calls init()"| IM_CS
```

**Sources:** [packages/core/src/config/vendure-config.ts:64](), [packages/core/src/config/config.module.ts:119](), [packages/core/src/config/default-config.ts:59]()

## CacheStrategy Interface

The `CacheStrategy` defines the contract for any caching implementation in Vendure. It extends `InjectableStrategy`, allowing implementations to have `init` and `destroy` lifecycle hooks.

### Interface Definition

| Method | Description |
|--------|-------------|
| `get<T>(ctx, key)` | Retrieve a cached value. Must handle expiration. |
| `set<T>(ctx, key, value, options)` | Store a value with optional TTL (ms) and tags. |
| `delete(ctx, key)` | Remove a specific key from the cache. |
| `invalidateTags(ctx, tags)` | Invalidate all entries associated with the provided tags. |

**Sources:** [packages/core/src/config/system/cache-strategy.ts:1-30](), [packages/core/src/common/types/injectable-strategy.ts:10-33]()

## Default Implementation: InMemoryCacheStrategy

By default, Vendure uses an `InMemoryCacheStrategy`. This is suitable for single-instance development and small production environments but does not share state across multiple processes or worker nodes.

### Configuration in Default Config

The `defaultConfig` object initializes the system with this strategy:

```typescript
// packages/core/src/config/default-config.ts
import { InMemoryCacheStrategy } from './system/in-memory-cache-strategy';

export const defaultConfig: RuntimeVendureConfig = {
    // ...
    systemOptions: {
        // ...
        cacheStrategy: new InMemoryCacheStrategy(),
    },
};
```

**Sources:** [packages/core/src/config/default-config.ts:59](), [packages/core/src/config/default-config.ts:250-255]()

## Strategy Lifecycle and Injection

Strategies in Vendure are "Injectable," meaning they can access the internal NestJS provider container via the `Injector`. This is critical for strategies that might need to query the database (like a SQL-based cache) or use a specialized logger.

### Initialization Flow

1. **Bootstrap**: The `VendureServer` or `VendureWorker` starts.
2. **Module Init**: `ConfigModule` executes `onApplicationBootstrap()` [[packages/core/src/config/config.module.ts:21-24]]().
3. **Strategy Discovery**: The module gathers all configured strategies, including the `cacheStrategy` [[packages/core/src/config/config.module.ts:119-121]]().
4. **Dependency Injection**: The module calls `init(injector)` on the strategy [[packages/core/src/config/config.module.ts:39-46]]().

### Lifecycle Diagram

```mermaid
sequenceDiagram
    participant App as AppModule
    participant CM as ConfigModule
    participant CS as CacheStrategy (e.g. RedisCacheStrategy)
    participant Inj as Injector

    App->>CM: onApplicationBootstrap()
    CM->>CM: getInjectableStrategies()
    Note right of CM: Includes systemOptions.cacheStrategy
    CM->>Inj: new Injector(moduleRef)
    CM->>CS: init(injector)
    activate CS
    CS->>Inj: get(SomeService)
    CS-->>CM: void
    deactivate CS
```

**Sources:** [packages/core/src/config/config.module.ts:21-46](), [packages/core/src/config/config.module.ts:119]()

## SQL and Redis Strategies

While the core package provides the `InMemoryCacheStrategy`, production environments typically use more robust implementations:

### SQL Cache Strategy
Often provided via a plugin, this strategy uses the primary database to store cache items. 
- **Entity**: Typically uses a `CacheItem` entity with columns for `key`, `value` (JSON), `expiresAt`, and `tags`.
- **Invalidation**: Uses SQL `DELETE` statements with `LIKE` or JSON operators to clear tags.

### Redis Cache Strategy
Utilizes Redis for high-performance, distributed caching.
- **Value Storage**: Uses standard Redis `SET` with `PX` (TTL in milliseconds).
- **Tag Indexing**: Uses Redis `SETS` to map tags to keys. Invalidation involves fetching all keys for a tag and deleting them.

**Sources:** [CHANGELOG.md:761-771](), [CHANGELOG.md:639-662]()

## Integration with Services

The `ConfigService` provides the active `cacheStrategy` to the rest of the application. Services can access it to implement custom caching logic.

```typescript
// packages/core/src/config/config.service.ts
get systemOptions(): Required<SystemOptions> {
    return this.activeConfig.systemOptions;
}
```

### Example: FacetValueChecker
The `FacetValueChecker` uses the cache to avoid redundant database lookups when evaluating promotion conditions or collection filters. To ensure it uses the caching system, it must be requested via the `Injector` rather than instantiated manually.

**Sources:** [packages/core/src/config/config.service.ts:124-126](), [CHANGELOG.md:789-811]()

## Performance Considerations

### Cache Invalidation Cascade
When an entity (like a `Product`) is updated, Vendure's event system can trigger tag invalidation. For example, updating a product should invalidate:
1. `Product:{id}`
2. `Collection:{id}` (for all collections containing the product)
3. `Channel:{id}` (if channel-specific pricing/data is cached)

### TTL Precision
As of v3.2.0, Vendure supports millisecond precision for cache expiration (`timestamp(3)`), which is critical for high-frequency updates and avoiding race conditions in busy environments.

**Sources:** [CHANGELOG.md:639-662](), [CHANGELOG.md:765-766]()

---

# Page: Job Queue System

# Job Queue System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/e2e/entity-serialization.e2e-spec.ts](packages/core/e2e/entity-serialization.e2e-spec.ts)
- [packages/core/e2e/job-queue-concurrency.e2e-spec.ts](packages/core/e2e/job-queue-concurrency.e2e-spec.ts)
- [packages/core/src/api/resolvers/admin/job.resolver.ts](packages/core/src/api/resolvers/admin/job.resolver.ts)
- [packages/core/src/api/resolvers/admin/scheduled-task.resolver.ts](packages/core/src/api/resolvers/admin/scheduled-task.resolver.ts)
- [packages/core/src/api/schema/admin-api/job.api.graphql](packages/core/src/api/schema/admin-api/job.api.graphql)
- [packages/core/src/api/schema/admin-api/scheduled-task.api.graphql](packages/core/src/api/schema/admin-api/scheduled-task.api.graphql)
- [packages/core/src/config/job-queue/job-queue-strategy.ts](packages/core/src/config/job-queue/job-queue-strategy.ts)
- [packages/core/src/job-queue/in-memory-job-queue-strategy.spec.ts](packages/core/src/job-queue/in-memory-job-queue-strategy.spec.ts)
- [packages/core/src/job-queue/in-memory-job-queue-strategy.ts](packages/core/src/job-queue/in-memory-job-queue-strategy.ts)
- [packages/core/src/job-queue/job-buffer/testing-job-buffer-storage-strategy.ts](packages/core/src/job-queue/job-buffer/testing-job-buffer-storage-strategy.ts)
- [packages/core/src/job-queue/job-queue.service.spec.ts](packages/core/src/job-queue/job-queue.service.spec.ts)
- [packages/core/src/job-queue/job-queue.service.ts](packages/core/src/job-queue/job-queue.service.ts)
- [packages/core/src/job-queue/job-queue.ts](packages/core/src/job-queue/job-queue.ts)
- [packages/core/src/job-queue/job.spec.ts](packages/core/src/job-queue/job.spec.ts)
- [packages/core/src/job-queue/job.ts](packages/core/src/job-queue/job.ts)
- [packages/core/src/job-queue/polling-job-queue-strategy.ts](packages/core/src/job-queue/polling-job-queue-strategy.ts)
- [packages/core/src/job-queue/testing-job-queue-strategy.ts](packages/core/src/job-queue/testing-job-queue-strategy.ts)
- [packages/core/src/job-queue/types.ts](packages/core/src/job-queue/types.ts)
- [packages/core/src/plugin/default-job-queue-plugin/clean-jobs-task.ts](packages/core/src/plugin/default-job-queue-plugin/clean-jobs-task.ts)
- [packages/core/src/plugin/default-job-queue-plugin/constants.ts](packages/core/src/plugin/default-job-queue-plugin/constants.ts)
- [packages/core/src/plugin/default-job-queue-plugin/default-job-queue-plugin.ts](packages/core/src/plugin/default-job-queue-plugin/default-job-queue-plugin.ts)
- [packages/core/src/plugin/default-job-queue-plugin/sql-job-queue-strategy.ts](packages/core/src/plugin/default-job-queue-plugin/sql-job-queue-strategy.ts)
- [packages/core/src/plugin/default-job-queue-plugin/types.ts](packages/core/src/plugin/default-job-queue-plugin/types.ts)
- [packages/core/src/plugin/default-scheduler-plugin/constants.ts](packages/core/src/plugin/default-scheduler-plugin/constants.ts)
- [packages/core/src/plugin/default-scheduler-plugin/default-scheduler-strategy.ts](packages/core/src/plugin/default-scheduler-plugin/default-scheduler-strategy.ts)
- [packages/core/src/plugin/default-scheduler-plugin/default-scheduler.plugin.ts](packages/core/src/plugin/default-scheduler-plugin/default-scheduler.plugin.ts)
- [packages/core/src/plugin/default-scheduler-plugin/scheduled-task-record.entity.ts](packages/core/src/plugin/default-scheduler-plugin/scheduled-task-record.entity.ts)
- [packages/core/src/plugin/default-scheduler-plugin/stale-task.service.ts](packages/core/src/plugin/default-scheduler-plugin/stale-task.service.ts)
- [packages/core/src/plugin/default-scheduler-plugin/types.ts](packages/core/src/plugin/default-scheduler-plugin/types.ts)
- [packages/core/src/plugin/index.ts](packages/core/src/plugin/index.ts)
- [packages/core/src/scheduler/noop-scheduler-strategy.ts](packages/core/src/scheduler/noop-scheduler-strategy.ts)
- [packages/core/src/scheduler/scheduled-task.ts](packages/core/src/scheduler/scheduled-task.ts)
- [packages/core/src/scheduler/scheduler-strategy.ts](packages/core/src/scheduler/scheduler-strategy.ts)
- [packages/core/src/scheduler/scheduler.service.ts](packages/core/src/scheduler/scheduler.service.ts)
- [packages/core/src/scheduler/tasks/clean-sessions-task.ts](packages/core/src/scheduler/tasks/clean-sessions-task.ts)
- [packages/dev-server/test-plugins/job-queue-stress-test/job-queue-stress-test.plugin.ts](packages/dev-server/test-plugins/job-queue-stress-test/job-queue-stress-test.plugin.ts)
- [packages/dev-server/test-plugins/job-queue-test/job-queue-test-plugin.ts](packages/dev-server/test-plugins/job-queue-test/job-queue-test-plugin.ts)
- [packages/email-plugin/src/sender/nodemailer-email-sender.ts](packages/email-plugin/src/sender/nodemailer-email-sender.ts)
- [packages/harden-plugin/src/harden.plugin.ts](packages/harden-plugin/src/harden.plugin.ts)
- [packages/job-queue-plugin/e2e/bullmq-job-queue-plugin.e2e-spec.ts](packages/job-queue-plugin/e2e/bullmq-job-queue-plugin.e2e-spec.ts)
- [packages/job-queue-plugin/src/bullmq/bullmq-job-queue-strategy.ts](packages/job-queue-plugin/src/bullmq/bullmq-job-queue-strategy.ts)
- [packages/job-queue-plugin/src/bullmq/clean-indexed-sets-task.ts](packages/job-queue-plugin/src/bullmq/clean-indexed-sets-task.ts)
- [packages/job-queue-plugin/src/bullmq/constants.ts](packages/job-queue-plugin/src/bullmq/constants.ts)
- [packages/job-queue-plugin/src/bullmq/job-list-index.service.ts](packages/job-queue-plugin/src/bullmq/job-list-index.service.ts)
- [packages/job-queue-plugin/src/bullmq/plugin.ts](packages/job-queue-plugin/src/bullmq/plugin.ts)
- [packages/job-queue-plugin/src/bullmq/redis-health-indicator.ts](packages/job-queue-plugin/src/bullmq/redis-health-indicator.ts)
- [packages/job-queue-plugin/src/bullmq/scripts/get-jobs-by-type.ts](packages/job-queue-plugin/src/bullmq/scripts/get-jobs-by-type.ts)
- [packages/job-queue-plugin/src/bullmq/types.ts](packages/job-queue-plugin/src/bullmq/types.ts)
- [packages/job-queue-plugin/src/bullmq/utils.ts](packages/job-queue-plugin/src/bullmq/utils.ts)

</details>



## Purpose and Scope

This document explains Vendure's background job processing system, including how jobs are queued, executed by worker processes, buffered for efficiency, and scheduled for recurring tasks. It covers the core `JobQueueService` API, queue strategies (SQL, BullMQ/Redis), and the worker process architecture.

---

## Overview

Vendure's job queue system enables asynchronous background processing of long-running or resource-intensive tasks that should not block HTTP request-response cycles. Common use cases include:

- **Collection filter application**: Rebuilding product collections when filters change.
- **Search index updates**: Updating Elasticsearch or other search engines.
- **Email sending**: Processing email notifications asynchronously.
- **Image processing**: Generating thumbnails and transformations.

The system provides multiple queue strategy implementations via the `JobQueueStrategy` interface [packages/core/src/config/job-queue/job-queue-strategy.ts:18-18](), job buffering to batch rapid updates, and scheduled tasks via cron expressions.

Sources: [packages/core/src/job-queue/job-queue.service.ts:14-48](), [packages/core/src/job-queue/job-queue.ts:9-20]()

---

## System Architecture

The system separates job creation (main server) from job execution (worker processes). The `JobQueueService` provides the public API for creating jobs and queues.

```mermaid
graph TB
    subgraph "Main Server Process"
        API["API Resolvers"]
        Services["Core Services"]
        JQS["JobQueueService"]
        JQ["JobQueue Instance"]
    end
    
    subgraph "Queue Strategies"
        Strategy["JobQueueStrategy (Interface)"]
        SQL["SqlJobQueueStrategy"]
        BullMQ["BullMQJobQueueStrategy"]
    end
    
    subgraph "Worker Process"
        WorkerJQS["JobQueueService (Worker)"]
        Processor["Process Function"]
    end
    
    subgraph "Storage"
        DB[("SQL Database")]
        Redis[("Redis")]
    end

    API --> Services
    Services --> JQS
    JQS --> JQ
    JQ --> Strategy
    Strategy -.-> SQL
    Strategy -.-> BullMQ
    
    SQL --> DB
    BullMQ --> Redis
    
    WorkerJQS --> Strategy
    Strategy --> Processor
```

**Diagram: Job Queue System Architecture**

Sources: [packages/core/src/job-queue/job-queue.service.ts:51-108](), [packages/core/src/job-queue/job-queue.ts:33-55]()

---

## Job Lifecycle

Jobs are represented by the `Job` class [packages/core/src/job-queue/job.ts:37-37](). They progress through distinct states defined in `JobState`:

| State | Description | Method to Trigger |
|-------|-------------|-------------------|
| `PENDING` | Initial state upon creation | Constructor |
| `RUNNING` | Worker has started processing | `job.start()` |
| `RETRYING` | Job failed but has remaining retries | `job.fail(err)` |
| `COMPLETED` | Job finished successfully | `job.complete(result)` |
| `FAILED` | Job failed and exhausted retries | `job.fail(err)` |
| `CANCELLED` | Job was manually cancelled | `job.cancel()` |

Sources: [packages/core/src/job-queue/job.ts:127-190]()

---

## Queue Strategies

### SqlJobQueueStrategy

Used by the `DefaultJobQueuePlugin` [packages/core/src/plugin/default-job-queue-plugin/default-job-queue-plugin.ts:16-19](). It persists jobs in the `JobRecord` database table [packages/core/src/plugin/default-job-queue-plugin/sql-job-queue-strategy.ts:13-13]().

**Characteristics:**
- **Polling:** Uses `PollingJobQueueStrategy` to check for new jobs at a defined `pollInterval` [packages/core/src/job-queue/polling-job-queue-strategy.ts:22-52]().
- **Concurrency:** Managed per-queue via the `concurrency` setting [packages/core/src/job-queue/polling-job-queue-strategy.ts:93-107]().
- **Transaction Locking:** Wraps job selection in a transaction with `pessimistic_write` locks to prevent multiple workers from claiming the same job [packages/core/src/plugin/default-job-queue-plugin/sql-job-queue-strategy.ts:105-112]().
- **Data Truncation:** Automatically truncates strings over 2kb in job data for MySQL/MariaDB to stay within 64kb "text" limits [packages/core/src/plugin/default-job-queue-plugin/sql-job-queue-strategy.ts:55-80]().

Sources: [packages/core/src/plugin/default-job-queue-plugin/sql-job-queue-strategy.ts:22-113]()

### BullMQJobQueueStrategy

A push-based strategy built on Redis and the BullMQ library [packages/job-queue-plugin/src/bullmq/bullmq-job-queue-strategy.ts:53-53]().

**Characteristics:**
- **Performance:** Reduces DB load by offloading job storage to Redis [packages/job-queue-plugin/src/bullmq/plugin.ts:18-24]().
- **Push-based:** BullMQ pushes jobs to workers immediately, reducing latency [packages/job-queue-plugin/src/bullmq/plugin.ts:25-29]().
- **Advanced Options:** Supports `priority`, `delay`, and custom BullMQ `JobsOptions` via the `setJobOptions` callback [packages/job-queue-plugin/src/bullmq/types.ts:128-147]().
- **Cleanup:** Automatically removes completed/failed jobs based on `age` or `count` to prevent Redis bloat [packages/job-queue-plugin/src/bullmq/bullmq-job-queue-strategy.ts:79-85]().

Sources: [packages/job-queue-plugin/src/bullmq/bullmq-job-queue-strategy.ts:73-161](), [packages/job-queue-plugin/src/bullmq/plugin.ts:11-40]()

---

## Job Buffering

Job buffering allows multiple rapid calls to add a job to be "collapsed" into a single job execution.

1. **JobBufferService:** Manages active buffers [packages/core/src/job-queue/job-queue.service.ts:69-69]().
2. **Storage:** Buffered jobs are stored via a `JobBufferStorageStrategy`, such as `SqlJobBufferStorageStrategy` [packages/core/src/plugin/default-job-queue-plugin/sql-job-buffer-storage-strategy.ts:14-14]() or `RedisJobBufferStorageStrategy` [packages/job-queue-plugin/src/bullmq/redis-job-buffer-storage-strategy.ts:17-17]().
3. **Flushing:** When `jobQueueService.flush()` is called, jobs are passed through the buffer's `reduce()` method and then added to the actual queue [packages/core/src/job-queue/job-queue.service.ts:168-170]().

Sources: [packages/core/src/job-queue/job-queue.service.ts:111-170](), [packages/core/src/job-queue/job-queue.ts:97-109]()

---

## Scheduled Tasks

Scheduled tasks are recurring jobs defined by cron expressions, managed by the `SchedulerService`.

```mermaid
graph LR
    subgraph "Scheduler System"
        ST["ScheduledTask"]
        SS["SchedulerService"]
        Strategy["SchedulerStrategy"]
        DSS["DefaultSchedulerStrategy"]
    end
    
    subgraph "Persistence"
        STR["ScheduledTaskRecord (DB)"]
    end

    SS --> Strategy
    Strategy -.-> DSS
    DSS --> STR
    DSS --> ST
```

**Diagram: Scheduled Task Execution Flow**

**Key Components:**
- **ScheduledTask:** Defines the logic and cron expression [packages/core/src/scheduler/scheduled-task.ts:24-24]().
- **DefaultSchedulerStrategy:** Uses the database to coordinate execution across multiple worker instances [packages/core/src/plugin/default-scheduler-plugin/default-scheduler-strategy.ts:28-28]().
- **Locking:** Uses `lockedAt` in the `ScheduledTaskRecord` table to ensure a task only runs on one worker at a time [packages/core/src/plugin/default-scheduler-plugin/default-scheduler-strategy.ts:79-82]().
- **Manual Triggers:** Tasks can be manually triggered via the Admin API, which sets a `manuallyTriggeredAt` timestamp [packages/core/src/plugin/default-scheduler-plugin/default-scheduler-strategy.ts:168-178]().

Sources: [packages/core/src/plugin/default-scheduler-plugin/default-scheduler-strategy.ts:37-134](), [packages/core/src/scheduler/scheduled-task.ts:11-53]()

---

## Implementation Guide

### Creating a Queue
To create a queue, use `JobQueueService.createQueue()` during module initialization:

```typescript
async onModuleInit() {
  this.myQueue = await this.jobQueueService.createQueue({
    name: 'my-task',
    process: async job => {
      // business logic here
      job.setProgress(50);
      return 'done';
    },
  });
}
```
Sources: [packages/core/src/job-queue/job-queue.service.ts:82-98]()

### Adding a Job
Jobs return a `SubscribableJob`, which allows monitoring progress or waiting for completion:

```typescript
const job = await this.myQueue.add({ some: 'data' }, { retries: 2 });
job.updates().subscribe(update => {
  console.log(update.state, update.progress);
});
```
Sources: [packages/core/src/job-queue/job-queue.ts:90-109]()

### Worker Configuration
In production, the worker is typically a separate process that starts the queues:

```typescript
// config.jobQueueOptions
{
  activeQueues: ['my-task'], // Optional: restrict which queues this worker handles
  jobQueueStrategy: new SqlJobQueueStrategy(),
}
```
Sources: [packages/core/src/job-queue/job-queue.service.ts:206-214]()

---

# Page: Multi-Channel Architecture

# Multi-Channel Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/reference/typescript-api/entities/administrator.mdx](docs/docs/reference/typescript-api/entities/administrator.mdx)
- [packages/admin-ui/src/lib/core/src/common/generated-types.ts](packages/admin-ui/src/lib/core/src/common/generated-types.ts)
- [packages/common/src/generated-shop-types.ts](packages/common/src/generated-shop-types.ts)
- [packages/common/src/generated-types.ts](packages/common/src/generated-types.ts)
- [packages/core/e2e/administrator.e2e-spec.ts](packages/core/e2e/administrator.e2e-spec.ts)
- [packages/core/e2e/auth.e2e-spec.ts](packages/core/e2e/auth.e2e-spec.ts)
- [packages/core/e2e/channel.e2e-spec.ts](packages/core/e2e/channel.e2e-spec.ts)
- [packages/core/e2e/facet.e2e-spec.ts](packages/core/e2e/facet.e2e-spec.ts)
- [packages/core/e2e/graphql/generated-e2e-admin-types.ts](packages/core/e2e/graphql/generated-e2e-admin-types.ts)
- [packages/core/e2e/role.e2e-spec.ts](packages/core/e2e/role.e2e-spec.ts)
- [packages/core/src/api/resolvers/admin/facet.resolver.ts](packages/core/src/api/resolvers/admin/facet.resolver.ts)
- [packages/core/src/api/schema/admin-api/facet.api.graphql](packages/core/src/api/schema/admin-api/facet.api.graphql)
- [packages/core/src/common/self-refreshing-cache.spec.ts](packages/core/src/common/self-refreshing-cache.spec.ts)
- [packages/core/src/common/self-refreshing-cache.ts](packages/core/src/common/self-refreshing-cache.ts)
- [packages/core/src/entity/administrator/administrator.entity.ts](packages/core/src/entity/administrator/administrator.entity.ts)
- [packages/core/src/service/services/administrator.service.ts](packages/core/src/service/services/administrator.service.ts)
- [packages/core/src/service/services/channel.service.ts](packages/core/src/service/services/channel.service.ts)
- [packages/core/src/service/services/country.service.ts](packages/core/src/service/services/country.service.ts)
- [packages/core/src/service/services/facet-value.service.ts](packages/core/src/service/services/facet-value.service.ts)
- [packages/core/src/service/services/facet.service.ts](packages/core/src/service/services/facet.service.ts)
- [packages/core/src/service/services/role.service.ts](packages/core/src/service/services/role.service.ts)
- [packages/core/src/service/services/zone.service.ts](packages/core/src/service/services/zone.service.ts)
- [schema-admin.json](schema-admin.json)
- [schema-shop.json](schema-shop.json)

</details>



Multi-channel architecture enables a single Vendure instance to serve multiple storefronts, marketplaces, or sales sales channels with distinct catalogs, pricing, inventory, and configuration. This allows scenarios such as operating separate B2B and B2C stores, international stores with different product catalogs and prices, or multi-tenant marketplaces from a single backend.

---

## Channels and Channel Assignment

**Diagram: Channel Entity Relationships**

```mermaid
graph TB
    Channel["Channel (Entity)"]
    DefaultChannel["DefaultChannel (Cannot be deleted)"]
    Product["Product"]
    ProductVariant["ProductVariant"]
    Collection["Collection"]
    Order["Order"]
    Customer["Customer"]
    StockLocation["StockLocation"]
    
    Channel -->|"has"| ChannelSettings["Channel Settings<br/>- token<br/>- defaultLanguageCode<br/>- availableLanguageCodes<br/>- defaultCurrencyCode<br/>- availableCurrencyCodes<br/>- defaultTaxZone<br/>- defaultShippingZone<br/>- pricesIncludeTax"]
    
    DefaultChannel -.->|"is a"| Channel
    
    Product -->|"channels[]"| Channel
    ProductVariant -->|"channels[]"| Channel
    Collection -->|"channels[]"| Channel
    Order -->|"channel"| Channel
    Customer -->|"channels[]"| Channel
    StockLocation -->|"channels[]"| Channel
    
    ProductVariant -->|"has many"| ProductVariantPrice["ProductVariantPrice<br/>- channelId<br/>- currencyCode<br/>- price"]
    
    ProductVariantPrice -->|"belongs to"| Channel
```
Sources: [packages/core/src/entity/channel/channel.entity.ts:1-100](), [packages/core/src/service/services/channel.service.ts:33-39]()

A `Channel` represents a distinct sales channel with its own configuration. The system maintains a default channel defined by `DEFAULT_CHANNEL_CODE` [packages/core/src/service/services/channel.service.ts:11](). Entities can be assigned to multiple channels, enabling selective catalog visibility and channel-specific behavior.

**Key Channel Properties:**

| Property | Description |
|----------|-------------|
| `token` | Unique identifier used in API requests to specify the active channel [packages/common/src/generated-shop-types.ts:197]() |
| `defaultLanguageCode` | Primary language for this channel [packages/common/src/generated-shop-types.ts:189]() |
| `availableLanguageCodes` | Supported languages in this channel [packages/common/src/generated-shop-types.ts:182]() |
| `defaultCurrencyCode` | Primary currency for this channel [packages/common/src/generated-shop-types.ts:188]() |
| `availableCurrencyCodes` | Supported currencies in this channel [packages/common/src/generated-shop-types.ts:181]() |
| `pricesIncludeTax` | Whether displayed prices include tax [packages/common/src/generated-shop-types.ts:195]() |

---

## RequestContext and Channel Awareness

**Diagram: Request Flow with Channel Context**

```mermaid
graph LR
    Client["Client Request<br/>(with vendure-token header)"]
    Middleware["API Middleware"]
    RequestContext["RequestContext<br/>- channelId<br/>- channel: Channel<br/>- languageCode<br/>- currencyCode"]
    
    Service["Service Layer<br/>(ProductService,<br/>OrderService, etc.)"]
    
    Repository["Repository Queries<br/>(filtered by channelId)"]
    
    Client -->|"vendure-token: xyz"| Middleware
    Middleware -->|"creates"| RequestContext
    RequestContext -->|"passed to"| Service
    Service -->|"uses ctx.channelId"| Repository
```
Sources: [packages/core/src/api/common/request-context.ts:1-100](), [packages/core/src/service/services/channel.service.ts:118-127]()

Every API request creates a `RequestContext` that carries channel information. The active channel is determined by the `vendure-token` header. Services use `ctx.channelId` to filter data, ensuring that operations respect channel boundaries.

---

## Channel-Specific Pricing

Each `ProductVariant` can have multiple `ProductVariantPrice` records, one per channel and currency combination [packages/core/src/service/services/channel.service.ts:35](). When a product is displayed:

1. The active channel is determined from `RequestContext`.
2. The active currency is determined from request or channel defaults.
3. The corresponding `ProductVariantPrice` is queried by `channelId` and `currencyCode`.

This enables different pricing strategies across channels (e.g., B2B wholesale pricing vs. B2C retail pricing).

---

## Multi-Channel Permissions and Roles

Vendure implements a granular permission system where `Role` entities are associated with specific `Channel` entities [packages/core/src/service/services/role.service.ts:35-36]().

**Diagram: Role-Channel Permission Mapping**

```mermaid
graph TD
    Administrator["Administrator"]
    User["User"]
    Role["Role<br/>- permissions: Permission[]"]
    Channel["Channel"]
    
    Administrator -->|"belongs to"| User
    User -->|"has many"| Role
    Role -->|"assigned to"| Channel
    
    subgraph "Permission Check"
        RoleService["RoleService.userHasPermissionOnChannel()"]
    end
```
Sources: [packages/core/src/service/services/role.service.ts:172-178](), [packages/core/src/service/services/administrator.service.ts:139-141]()

**Key behaviors:**
- **SuperAdmin Role**: Has all permissions across all channels [packages/core/src/service/services/role.service.ts:138-145]().
- **Customer Role**: A special role for customers, typically limited to `Authenticated` permissions [packages/core/src/service/services/role.service.ts:148-158]().
- **Granular Assignment**: Administrators can be granted roles that only apply to specific channels [packages/core/e2e/channel.e2e-spec.ts:170-184]().

---

## Channel-Aware Services

Core services provide methods to manage channel assignments for various entities.

### ChannelService
The `ChannelService` manages the lifecycle of `Channel` entities and handles entity assignment.
- `initChannels()`: Ensures the default channel exists and initializes the channel cache [packages/core/src/service/services/channel.service.ts:74-77]().
- `assignToCurrentChannel()`: Assigns a `ChannelAware` entity to the default channel and the current channel from `RequestContext` [packages/core/src/service/services/channel.service.ts:118-127]().
- `createCache()`: Implements a self-refreshing cache for channel lookups to optimize performance [packages/core/src/service/services/channel.service.ts:84-110]().

### FacetService
Facets and FacetValues are channel-aware.
- `findAll()`: Filters facets by `ctx.channelId` [packages/core/src/service/services/facet.service.ts:61-81]().
- `create()`: Automatically assigns new facets to the current channel [packages/core/src/service/services/facet.service.ts:170-180]().

---

## Channel Operations in Admin API

The Admin API provides mutations for cross-channel management:
- `assignProductsToChannel`: Assigns products and their variants to a specific channel.
- `removeProductsFromChannel`: Removes products from a channel.
- `assignFacetsToChannel`: Bulk assignment of facets [packages/core/e2e/facet.e2e-spec.ts:14-31]().

Example of creating a new channel via the API:
```typescript
const { createChannel } = await adminClient.query(createChannelDocument, {
    input: {
        code: 'second-channel',
        token: 'second_channel_token',
        defaultLanguageCode: LanguageCode.en,
        currencyCode: CurrencyCode.GBP,
        pricesIncludeTax: true,
        defaultShippingZoneId: 'T_1',
        defaultTaxZoneId: 'T_1',
    },
});
```
Sources: [packages/core/e2e/channel.e2e-spec.ts:92-103]()

---

## Multi-Channel Use Cases

| Scenario | Implementation Detail |
|----------|-----------------------|
| **B2B / B2C Separation** | Separate channels with unique roles and prices. |
| **Internationalization** | Channels per region with different `defaultCurrencyCode` and `defaultTaxZone`. |
| **Marketplaces** | Use `Seller` entities associated with specific channels [packages/common/src/generated-shop-types.ts:196](). |
| **Headless Multi-store** | Multiple frontend applications using different `vendure-token` headers against the same backend. |

Sources: [packages/core/src/service/services/channel.service.ts:37](), [packages/core/src/service/services/zone.service.ts:1-20]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/e2e/entity-hydrator.e2e-spec.ts](packages/core/e2e/entity-hydrator.e2e-spec.ts)
- [packages/core/e2e/fixtures/test-plugins/hydration-test-plugin.ts](packages/core/e2e/fixtures/test-plugins/hydration-test-plugin.ts)
- [packages/core/e2e/fixtures/test-plugins/list-query-plugin.ts](packages/core/e2e/fixtures/test-plugins/list-query-plugin.ts)
- [packages/core/e2e/list-query-builder.e2e-spec.ts](packages/core/e2e/list-query-builder.e2e-spec.ts)
- [packages/core/src/api/schema/common/common-types.graphql](packages/core/src/api/schema/common/common-types.graphql)
- [packages/core/src/common/index.ts](packages/core/src/common/index.ts)
- [packages/core/src/common/types/common-types.ts](packages/core/src/common/types/common-types.ts)
- [packages/core/src/common/types/entity-relation-paths.ts](packages/core/src/common/types/entity-relation-paths.ts)
- [packages/core/src/connection/find-options-object-to-array.ts](packages/core/src/connection/find-options-object-to-array.ts)
- [packages/core/src/connection/index.ts](packages/core/src/connection/index.ts)
- [packages/core/src/connection/types.ts](packages/core/src/connection/types.ts)
- [packages/core/src/entity/collection/collection-translation.entity.ts](packages/core/src/entity/collection/collection-translation.entity.ts)
- [packages/core/src/entity/index.ts](packages/core/src/entity/index.ts)
- [packages/core/src/entity/money.decorator.ts](packages/core/src/entity/money.decorator.ts)
- [packages/core/src/entity/product-variant/product-variant.entity.ts](packages/core/src/entity/product-variant/product-variant.entity.ts)
- [packages/core/src/entity/product/product-translation.entity.ts](packages/core/src/entity/product/product-translation.entity.ts)
- [packages/core/src/entity/product/product.entity.ts](packages/core/src/entity/product/product.entity.ts)
- [packages/core/src/service/helpers/entity-hydrator/entity-hydrator-types.ts](packages/core/src/service/helpers/entity-hydrator/entity-hydrator-types.ts)
- [packages/core/src/service/helpers/entity-hydrator/entity-hydrator.service.ts](packages/core/src/service/helpers/entity-hydrator/entity-hydrator.service.ts)
- [packages/core/src/service/helpers/entity-hydrator/merge-deep.spec.ts](packages/core/src/service/helpers/entity-hydrator/merge-deep.spec.ts)
- [packages/core/src/service/helpers/entity-hydrator/merge-deep.ts](packages/core/src/service/helpers/entity-hydrator/merge-deep.ts)
- [packages/core/src/service/helpers/list-query-builder/connection-utils.ts](packages/core/src/service/helpers/list-query-builder/connection-utils.ts)
- [packages/core/src/service/helpers/list-query-builder/list-query-builder.ts](packages/core/src/service/helpers/list-query-builder/list-query-builder.ts)
- [packages/core/src/service/helpers/list-query-builder/parse-channel-param.ts](packages/core/src/service/helpers/list-query-builder/parse-channel-param.ts)
- [packages/core/src/service/helpers/list-query-builder/parse-filter-params.spec.ts](packages/core/src/service/helpers/list-query-builder/parse-filter-params.spec.ts)
- [packages/core/src/service/helpers/list-query-builder/parse-filter-params.ts](packages/core/src/service/helpers/list-query-builder/parse-filter-params.ts)
- [packages/core/src/service/helpers/list-query-builder/parse-sort-params.spec.ts](packages/core/src/service/helpers/list-query-builder/parse-sort-params.spec.ts)
- [packages/core/src/service/helpers/list-query-builder/parse-sort-params.ts](packages/core/src/service/helpers/list-query-builder/parse-sort-params.ts)
- [packages/core/src/service/helpers/slug-validator/slug-validator.ts](packages/core/src/service/helpers/slug-validator/slug-validator.ts)
- [packages/core/src/service/helpers/translatable-saver/translatable-saver.ts](packages/core/src/service/helpers/translatable-saver/translatable-saver.ts)
- [packages/core/src/service/helpers/utils/tree-relations-qb-joiner.ts](packages/core/src/service/helpers/utils/tree-relations-qb-joiner.ts)
- [packages/dev-server/.gitignore](packages/dev-server/.gitignore)
- [packages/dev-server/README.md](packages/dev-server/README.md)
- [packages/dev-server/load-testing/benchmarks.ts](packages/dev-server/load-testing/benchmarks.ts)
- [packages/dev-server/load-testing/generate-summary.ts](packages/dev-server/load-testing/generate-summary.ts)
- [packages/dev-server/load-testing/graphql/admin/.graphqlconfig](packages/dev-server/load-testing/graphql/admin/.graphqlconfig)
- [packages/dev-server/load-testing/graphql/shop/.graphqlconfig](packages/dev-server/load-testing/graphql/shop/.graphqlconfig)
- [packages/dev-server/load-testing/graphql/shop/add-to-order.graphql](packages/dev-server/load-testing/graphql/shop/add-to-order.graphql)
- [packages/dev-server/load-testing/graphql/shop/complete-order.graphql](packages/dev-server/load-testing/graphql/shop/complete-order.graphql)
- [packages/dev-server/load-testing/graphql/shop/deep-query.graphql](packages/dev-server/load-testing/graphql/shop/deep-query.graphql)
- [packages/dev-server/load-testing/graphql/shop/get-shipping-methods.graphql](packages/dev-server/load-testing/graphql/shop/get-shipping-methods.graphql)
- [packages/dev-server/load-testing/graphql/shop/product.graphql](packages/dev-server/load-testing/graphql/shop/product.graphql)
- [packages/dev-server/load-testing/graphql/shop/search.graphql](packages/dev-server/load-testing/graphql/shop/search.graphql)
- [packages/dev-server/load-testing/graphql/shop/set-shipping-address.graphql](packages/dev-server/load-testing/graphql/shop/set-shipping-address.graphql)
- [packages/dev-server/load-testing/graphql/shop/simple-product-query.graphql](packages/dev-server/load-testing/graphql/shop/simple-product-query.graphql)
- [packages/dev-server/load-testing/init-load-test.ts](packages/dev-server/load-testing/init-load-test.ts)
- [packages/dev-server/load-testing/load-test-config.ts](packages/dev-server/load-testing/load-test-config.ts)
- [packages/dev-server/load-testing/results/.gitkeep](packages/dev-server/load-testing/results/.gitkeep)
- [packages/dev-server/load-testing/run-load-test.ts](packages/dev-server/load-testing/run-load-test.ts)
- [packages/dev-server/load-testing/scripts/search-and-checkout.js](packages/dev-server/load-testing/scripts/search-and-checkout.js)
- [packages/dev-server/load-testing/scripts/simple-query.js](packages/dev-server/load-testing/scripts/simple-query.js)
- [packages/dev-server/load-testing/scripts/very-large-order.js](packages/dev-server/load-testing/scripts/very-large-order.js)
- [packages/dev-server/load-testing/scripts/very-large-order2.js](packages/dev-server/load-testing/scripts/very-large-order2.js)
- [packages/dev-server/load-testing/typings.d.ts](packages/dev-server/load-testing/typings.d.ts)
- [packages/dev-server/load-testing/utils/api-request.js](packages/dev-server/load-testing/utils/api-request.js)
- [packages/dev-server/populate-dev-server.ts](packages/dev-server/populate-dev-server.ts)
- [packages/dev-server/test-plugins/entity-hydrate-plugin.ts](packages/dev-server/test-plugins/entity-hydrate-plugin.ts)
- [packages/dev-server/test-plugins/event-bus-transactions-plugin.ts](packages/dev-server/test-plugins/event-bus-transactions-plugin.ts)
- [packages/dev-server/tsconfig.json](packages/dev-server/tsconfig.json)

</details>



## Purpose and Scope

This document covers performance optimization techniques, systems, and best practices in the Vendure codebase. It explains the caching infrastructure, database indexing strategies, query optimization through the `ListQueryBuilder`, and entity hydration patterns that enable Vendure to scale efficiently.

## Performance Architecture Overview

Vendure's performance architecture is designed to minimize database round-trips and maximize resource utilization through several core systems.

```mermaid
graph TB
    subgraph "API Layer"
        GQL["GraphQL API"]
        RC["RequestContext"]
    end
    
    subgraph "Service Layer"
        LQB["ListQueryBuilder"]
        EH["EntityHydrator"]
        FVC["FacetValueChecker"]
    end
    
    subgraph "Data Access Layer"
        TC["TransactionalConnection"]
        TORM["TypeORM"]
        DB[("Database (Postgres/MySQL)")]
    end
    
    subgraph "Optimization Strategies"
        Index["Database Indexes"]
        RelLoad["Relation Load Strategy"]
        CalcCol["Calculated Columns"]
    end

    GQL --> RC
    RC --> LQB
    RC --> EH
    LQB --> TC
    EH --> TC
    TC --> TORM
    TORM --> Index
    TORM --> RelLoad
    TORM --> DB
    LQB --> CalcCol

    style LQB fill:#f9f9f9
    style EH fill:#f9f9f9
    style TC fill:#f9f9f9
```

**Key Performance Systems:**

| System | Purpose | Implementation |
|--------|---------|----------------|
| `ListQueryBuilder` | Generates optimized SQL for paginated lists with filtering/sorting. | [packages/core/src/service/helpers/list-query-builder/list-query-builder.ts:203-205]() |
| `EntityHydrator` | Populates entity relations on-demand to avoid N+1 query problems. | [packages/core/src/service/helpers/entity-hydrator/entity-hydrator.service.ts:75-80]() |
| `Calculated` | Defines database-level expressions for properties computed at runtime. | [packages/core/src/entity/product-variant/product-variant.entity.ts:73-75]() |
| `TransactionalConnection` | Manages database connections and transactions across services. | [packages/core/src/connection/transactional-connection.ts]() |

Sources: [packages/core/src/service/helpers/list-query-builder/list-query-builder.ts](), [packages/core/src/service/helpers/entity-hydrator/entity-hydrator.service.ts](), [packages/core/src/entity/product-variant/product-variant.entity.ts]()

---

## Database Indexing and Schema Optimization

Vendure uses TypeORM decorators to define indexes on critical columns to ensure fast lookups and efficient sorting.

### Strategic Indexing
Indexes are primarily placed on foreign keys and columns used for filtering or sorting in the Admin and Shop APIs.

*   **Foreign Keys:** Most `ManyToOne` relations include an `@Index()` decorator to speed up joins. For example, `ProductVariant` indexes `featuredAsset`, `taxCategory`, and `product` [packages/core/src/entity/product-variant/product-variant.entity.ts:106-132]().
*   **Soft Deletion:** The `deletedAt` column is often used in global filters and benefits from indexing in large datasets.

### Calculated Columns
To avoid expensive application-layer processing for sorted lists (like sorting by price), Vendure uses the `@Calculated()` decorator. This allows the `ListQueryBuilder` to inject SQL expressions directly into the `SELECT` and `ORDER BY` clauses [packages/core/src/service/helpers/list-query-builder/list-query-builder.ts:31-33]().

Example in `ProductVariant`:
```typescript
@Calculated({
    expression: 'productvariant__productVariantPrices.price',
})
get price(): number { /* ... */ }
```
Sources: [packages/core/src/entity/product-variant/product-variant.entity.ts:73-99](), [packages/core/src/service/helpers/list-query-builder/get-calculated-columns.ts]()

---

## Query Optimization with ListQueryBuilder

The `ListQueryBuilder` is the primary engine for fetching `PaginatedList` results. It handles complex filtering and sorting while maintaining high performance.

### Pagination Limits
To prevent Denial of Service (DoS) attacks and excessive memory usage, Vendure enforces configurable limits on the number of items returned in a single query.

*   **Shop API:** Defaults to `shopListQueryLimit`.
*   **Admin API:** Defaults to `adminListQueryLimit`.
*   Exceeding these limits throws a `UserInputError` [packages/core/src/service/helpers/list-query-builder/list-query-builder.ts:124-132]().

### Optimized Filtering (EXISTS Subqueries)
Standard SQL `JOIN` + `WHERE` logic can fail or become slow when filtering across "to-Many" relations (e.g., filtering products by multiple FacetValues). Vendure solves this by using `EXISTS` subqueries for these relations [packages/core/src/service/helpers/list-query-builder/parse-filter-params.ts:31-49]().

```mermaid
graph TD
    subgraph "ListQueryBuilder.build()"
        Input["ListQueryOptions"]
        PF["parseFilterParams"]
        PS["parseSortParams"]
    end

    subgraph "parseFilterParams Logic"
        ToMany{"Is *-to-Many Relation?"}
        Exists["Generate EXISTS Subquery"]
        Where["Generate Standard WHERE"]
    end

    Input --> PF
    PF --> ToMany
    ToMany -- Yes --> Exists
    ToMany -- No --> Where
    Exists --> QB["TypeORM SelectQueryBuilder"]
    Where --> QB
```

Sources: [packages/core/src/service/helpers/list-query-builder/list-query-builder.ts:135-166](), [packages/core/src/service/helpers/list-query-builder/parse-filter-params.ts:92-119](), [packages/core/e2e/list-query-builder.e2e-spec.ts:148-168]()

---

## Entity Hydration and Relation Loading

The `EntityHydrator` service is a utility for populating relations on an entity instance that has already been fetched from the database. This is critical for performance as it allows services to load only the data they need, then "hydrate" additional relations only when required by plugin logic or specific API calls.

### Hydration Flow
The `hydrate` method performs the following steps:
1.  **Identify Missing Relations:** Checks which requested relations are not yet loaded [packages/core/src/service/helpers/entity-hydrator/entity-hydrator.service.ts:107-108]().
2.  **Dynamic Joining:** Uses `joinTreeRelationsDynamically` to build an optimized query for the missing data [packages/core/src/service/helpers/entity-hydrator/entity-hydrator.service.ts:131-135]().
3.  **Load Strategy:** Uses `relationLoadStrategy: 'query'` to avoid Cartesian product issues common with large `JOIN` results [packages/core/src/service/helpers/entity-hydrator/entity-hydrator.service.ts:137-140]().
4.  **Deep Merge:** Merges the newly fetched data into the existing entity instance [packages/core/src/service/helpers/entity-hydrator/entity-hydrator.service.ts:142-145]().

### Automatic Translations and Prices
When hydrating entities like `Product` or `ProductVariant`, the service automatically handles:
*   **Localization:** Joins `.translations` and applies the current `RequestContext` language [packages/core/src/service/helpers/entity-hydrator/entity-hydrator.service.ts:121-125]().
*   **Price Application:** If `applyProductVariantPrices` is true, it calculates Channel-specific prices and taxes [packages/core/src/service/helpers/entity-hydrator/entity-hydrator.service.ts:152-162]().

Sources: [packages/core/src/service/helpers/entity-hydrator/entity-hydrator.service.ts:75-105](), [packages/core/src/service/helpers/utils/tree-relations-qb-joiner.ts]()

---

## Load Testing and Benchmarking

Vendure includes a dedicated load-testing suite in `packages/dev-server/load-testing` to validate performance under high concurrency and large datasets.

### Test Environment Configuration
The load test configuration uses specific settings to simulate production stress:
*   **Connection Pooling:** MySQL/Postgres options can be tuned for high connection counts [packages/dev-server/load-testing/load-test-config.ts:16-38]().
*   **Session Caching:** Uses `InMemorySessionCacheStrategy` to reduce DB load during auth checks [packages/dev-server/load-testing/load-test-config.ts:61-65]().
*   **Large Orders:** `orderItemsLimit` is increased to test boundary conditions [packages/dev-server/load-testing/load-test-config.ts:53-55]().

### Data Population
The `init-load-test.ts` script generates massive CSV files (e.g., 10k+ products) and populates the database using the CLI `populate` command [packages/dev-server/load-testing/init-load-test.ts:27-53](). This ensures that performance optimizations are tested against realistic data volumes.

Sources: [packages/dev-server/load-testing/load-test-config.ts](), [packages/dev-server/load-testing/init-load-test.ts]()

---

## Performance Best Practices for Developers

To maintain high performance when extending Vendure, developers should follow these patterns:

1.  **Use ListQueryBuilder:** Avoid writing raw TypeORM queries for lists; use `ListQueryBuilder.build()` to benefit from optimized filtering and pagination [packages/core/src/service/helpers/list-query-builder/list-query-builder.ts:192-201]().
2.  **Prefer Hydration:** Instead of eager-loading every relation, load the base entity and use `EntityHydrator.hydrate()` for specific relations inside service methods [packages/core/src/service/helpers/entity-hydrator/entity-hydrator.service.ts:37-48]().
3.  **Calculated Properties:** Use the `@Calculated()` decorator for any property that needs to be used in sorting or filtering but is not a simple database column [packages/core/src/entity/product-variant/product-variant.entity.ts:73-76]().
4.  **Transaction Management:** Use `TransactionalConnection` to ensure that multiple service calls within a single request share the same database transaction, reducing overhead [packages/core/src/connection/transactional-connection.ts]().

Sources: [packages/core/src/service/helpers/list-query-builder/list-query-builder.ts](), [packages/core/src/service/helpers/entity-hydrator/entity-hydrator.service.ts](), [packages/core/src/entity/product-variant/product-variant.entity.ts]()

---

# Page: Event System

# Event System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/docs/reference/typescript-api/auth/api-key-strategy.mdx](docs/docs/reference/typescript-api/auth/api-key-strategy.mdx)
- [docs/docs/reference/typescript-api/auth/auth-options.mdx](docs/docs/reference/typescript-api/auth/auth-options.mdx)
- [docs/docs/reference/typescript-api/auth/entity-access-control-strategy.mdx](docs/docs/reference/typescript-api/auth/entity-access-control-strategy.mdx)
- [docs/manifest.json](docs/manifest.json)
- [packages/core/e2e/custom-field-relations.e2e-spec.ts](packages/core/e2e/custom-field-relations.e2e-spec.ts)
- [packages/core/e2e/database-transactions.e2e-spec.ts](packages/core/e2e/database-transactions.e2e-spec.ts)
- [packages/core/e2e/error-handler-strategy.e2e-spec.ts](packages/core/e2e/error-handler-strategy.e2e-spec.ts)
- [packages/core/e2e/fixtures/test-plugins/issue-1636-1664/issue-1636-1664-plugin.ts](packages/core/e2e/fixtures/test-plugins/issue-1636-1664/issue-1636-1664-plugin.ts)
- [packages/core/e2e/fixtures/test-plugins/issue-1636-1664/profile-asset.entity.ts](packages/core/e2e/fixtures/test-plugins/issue-1636-1664/profile-asset.entity.ts)
- [packages/core/e2e/fixtures/test-plugins/issue-1636-1664/profile.entity.ts](packages/core/e2e/fixtures/test-plugins/issue-1636-1664/profile.entity.ts)
- [packages/core/e2e/fixtures/test-plugins/transaction-test-plugin.ts](packages/core/e2e/fixtures/test-plugins/transaction-test-plugin.ts)
- [packages/core/e2e/fixtures/test-plugins/with-custom-entity.ts](packages/core/e2e/fixtures/test-plugins/with-custom-entity.ts)
- [packages/core/src/api/config/generate-resolvers.ts](packages/core/src/api/config/generate-resolvers.ts)
- [packages/core/src/api/decorators/transaction.decorator.ts](packages/core/src/api/decorators/transaction.decorator.ts)
- [packages/core/src/api/middleware/transaction-interceptor.ts](packages/core/src/api/middleware/transaction-interceptor.ts)
- [packages/core/src/config/api-key-strategy/api-key-strategy.ts](packages/core/src/config/api-key-strategy/api-key-strategy.ts)
- [packages/core/src/config/api-key-strategy/random-bytes-api-key-strategy.ts](packages/core/src/config/api-key-strategy/random-bytes-api-key-strategy.ts)
- [packages/core/src/config/auth/default-entity-access-control-strategy.ts](packages/core/src/config/auth/default-entity-access-control-strategy.ts)
- [packages/core/src/config/auth/entity-access-control-strategy.ts](packages/core/src/config/auth/entity-access-control-strategy.ts)
- [packages/core/src/config/system/error-handler-strategy.ts](packages/core/src/config/system/error-handler-strategy.ts)
- [packages/core/src/connection/connection.module.ts](packages/core/src/connection/connection.module.ts)
- [packages/core/src/connection/custom-fields-validation-subscriber.ts](packages/core/src/connection/custom-fields-validation-subscriber.ts)
- [packages/core/src/connection/remove-custom-fields-with-eager-relations.ts](packages/core/src/connection/remove-custom-fields-with-eager-relations.ts)
- [packages/core/src/connection/transaction-subscriber.ts](packages/core/src/connection/transaction-subscriber.ts)
- [packages/core/src/connection/transaction-wrapper.ts](packages/core/src/connection/transaction-wrapper.ts)
- [packages/core/src/connection/transactional-connection.ts](packages/core/src/connection/transactional-connection.ts)
- [packages/core/src/entity/channel/channel.entity.ts](packages/core/src/entity/channel/channel.entity.ts)
- [packages/core/src/entity/facet-value/facet-value.entity.ts](packages/core/src/entity/facet-value/facet-value.entity.ts)
- [packages/core/src/event-bus/event-bus.spec.ts](packages/core/src/event-bus/event-bus.spec.ts)
- [packages/core/src/event-bus/event-bus.ts](packages/core/src/event-bus/event-bus.ts)
- [packages/core/src/event-bus/index.ts](packages/core/src/event-bus/index.ts)
- [packages/core/src/service/services/global-settings.service.ts](packages/core/src/service/services/global-settings.service.ts)
- [packages/dev-server/test-plugins/issue-1664/issue-1664.ts](packages/dev-server/test-plugins/issue-1664/issue-1664.ts)
- [packages/dev-server/test-plugins/issue-1664/profile-asset.entity.ts](packages/dev-server/test-plugins/issue-1664/profile-asset.entity.ts)
- [packages/dev-server/test-plugins/issue-1664/profile.entity.ts](packages/dev-server/test-plugins/issue-1664/profile.entity.ts)

</details>



## Purpose and Scope

The Event System provides a decoupled, reactive architecture for responding to domain changes within Vendure. It enables services, plugins, and custom code to subscribe to and react to events such as order state changes, product updates, payment transitions, and stock movements without tight coupling to the core business logic.

This document covers the `EventBus` infrastructure, domain event types, publishing and subscription patterns, and integration with plugins.

## EventBus Architecture

The `EventBus` is the central messaging infrastructure that implements a publish-subscribe pattern. Services publish domain events to the EventBus, and subscribers (typically plugins or other services) listen for events of interest.

**EventBus Message Flow**

```mermaid
graph TB
    subgraph "Event Publishers"
        OrderService["OrderService"]
        ProductService["ProductService"]
        GlobalSettingsService["GlobalSettingsService"]
    end
    
    subgraph "EventBus [packages/core/src/event-bus/event-bus.ts]"
        EventBus["EventBus<br/>publish() / ofType()"]
        EventStream["RxJS Subject<br/>eventStream"]
    end
    
    subgraph "Event Subscribers"
        EmailPlugin["EmailPlugin"]
        ElasticsearchPlugin["ElasticsearchPlugin"]
        CustomPlugin["Custom Plugin"]
    end
    
    OrderService -->|"publish(OrderEvent)"| EventBus
    ProductService -->|"publish(ProductEvent)"| EventBus
    GlobalSettingsService -->|"publish(GlobalSettingsEvent)"| EventBus
    
    EventBus --> EventStream
    
    EventStream -->|"subscribe()"| EmailPlugin
    EventStream -->|"subscribe()"| ElasticsearchPlugin
    EventStream -->|"subscribe()"| CustomPlugin
```

Sources: [packages/core/src/event-bus/event-bus.ts:98-101](), [packages/core/src/service/services/global-settings.service.ts:80-80]()

The `EventBus` uses RxJS `Subject` and `Observable` to provide a reactive stream of events [packages/core/src/event-bus/event-bus.ts:101-102](). Subscribers use the `ofType()` method to filter events by class type [packages/core/src/event-bus/event-bus.ts:130-137]().

## Domain Events

Domain events represent significant state changes or actions within the system. All events extend the `VendureEvent` base class [packages/core/src/event-bus/vendure-event.ts:8-10]().

**Core Event Types**

| Event Type | Description | Key Properties |
|------------|-------------|----------------|
| `OrderEvent` | Order created, updated, or deleted | `ctx`, `order`, `type`, `input` |
| `OrderStateTransitionEvent` | Order state machine transition | `ctx`, `order`, `fromState`, `toState` |
| `ProductEvent` | Product created, updated, or deleted | `ctx`, `product`, `type` |
| `GlobalSettingsEvent` | Global settings updated | `ctx`, `entity`, `input` |
| `AccountRegistrationEvent` | New customer registers | `ctx`, `user` |
| `StockMovementEvent` | Stock level changed | `ctx`, `stockMovements` |
| `BootstrappedEvent` | Server readiness signal | - |

Sources: [packages/core/src/event-bus/index.ts:1-65](), [packages/core/src/event-bus/events/global-settings-event.ts:11-15](), [packages/core/src/event-bus/events/bootstrapped-event.ts:10-13]()

**VendureEntityEvent**

A specialized base class, `VendureEntityEvent`, is used for events related to database entities, providing a standardized way to access the entity and the operation type (created, updated, deleted) [packages/core/src/event-bus/vendure-entity-event.ts:16-20]().

## Event Publishing

Services publish events at key points in their business logic using `eventBus.publish()`.

**Event Publishing Sequence**

```mermaid
sequenceDiagram
    participant Service as "GlobalSettingsService [packages/core/src/service/services/global-settings.service.ts]"
    participant EB as "EventBus [packages/core/src/event-bus/event-bus.ts]"
    participant Sub as "Subscriber (Plugin)"
    
    Service->>Service: patchEntity(settings, input)
    Service->>EB: publish(new GlobalSettingsEvent(ctx, settings, input))
    EB->>EB: eventStream.next(event)
    EB-->>Sub: emit event via Observable
    Service->>Service: connection.getRepository().save(settings)
```

Sources: [packages/core/src/service/services/global-settings.service.ts:77-84](), [packages/core/src/event-bus/event-bus.ts:116-119]()

### Transaction Awareness

The `EventBus` is integrated with Vendure's transaction system. When `ofType()` or `filter()` is used, the `EventBus` ensures that if an event contains a `RequestContext`, the subscriber is only notified **after** the active database transaction has successfully committed [packages/core/src/event-bus/event-bus.ts:124-129]().

This is achieved using the `TransactionSubscriber`, which tracks the lifecycle of TypeORM transactions [packages/core/src/connection/transaction-subscriber.ts:12-15]().

## Blocking Event Handlers

Introduced in version 2.2.0, blocking event handlers allow code to wait for a handler to complete before proceeding. This is useful when the triggering operation should fail if the event handler fails [packages/core/src/event-bus/event-bus.ts:157-164]().

**Blocking Handler Registration**

```typescript
eventBus.registerBlockingEventHandler({
  event: OrderStateTransitionEvent,
  id: 'my-handler',
  handler: async (event) => {
    // This blocks the publisher until resolved
  }
});
```

Sources: [packages/core/src/event-bus/event-bus.ts:177-184]()

**Caution**: Blocking handlers should be used sparingly as they can impact performance. Any handler taking longer than 100ms triggers a warning log [packages/core/src/event-bus/event-bus.ts:165-170]().

## Event Subscription Patterns

Subscribers typically initialize during the `onApplicationBootstrap` lifecycle hook of a NestJS module or Vendure plugin.

**Subscription Logic**

```mermaid
graph LR
    subgraph "Subscription Setup"
        Plugin["Plugin Class"]
        Bus["EventBus"]
        TypeFilter["ofType(TestEvent)"]
    end
    
    subgraph "Execution Flow"
        Handler["Handler Function"]
        TxWait["awaitActiveTransactions()"]
    end
    
    Plugin -->|"constructor(eventBus)"| Bus
    Bus --> TypeFilter
    TypeFilter --> TxWait
    TxWait -->|"After Commit"| Handler
```

Sources: [packages/core/src/event-bus/event-bus.ts:84-93](), [packages/core/src/event-bus/event-bus.ts:134-134]()

### Example: Testing Subscriptions
The test suite validates that handlers are called correctly and that unsubscription works as expected [packages/core/src/event-bus/event-bus.spec.ts:28-38](), [packages/core/src/event-bus/event-bus.spec.ts:86-103]().

## Event Context

All domain events carry a `RequestContext` (`ctx`). This context is vital for:
1. **Multi-tenancy**: Identifying which `Channel` the event belongs to [packages/core/src/api/common/request-context.ts:20-25]().
2. **Auditing**: Knowing which `User` or `Administrator` triggered the change.
3. **Localization**: Using the correct `LanguageCode` for any side effects (like sending emails).

Sources: [packages/core/src/event-bus/vendure-event.ts:9-9](), [packages/core/src/entity/channel/channel.entity.ts:58-62]()

## Summary of Key Classes

| Class | Role | File |
|-------|------|------|
| `EventBus` | Central service for publishing and subscribing to events. | [packages/core/src/event-bus/event-bus.ts]() |
| `VendureEvent` | Base class for all events in the system. | [packages/core/src/event-bus/vendure-event.ts]() |
| `VendureEntityEvent` | Base class for events specifically related to entity CRUD. | [packages/core/src/event-bus/vendure-entity-event.ts]() |
| `TransactionSubscriber` | Helper that allows EventBus to wait for DB commits. | [packages/core/src/connection/transaction-subscriber.ts]() |

Sources: [packages/core/src/event-bus/index.ts:1-4]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/admin-ui/src/lib/core/src/common/generated-types.ts](packages/admin-ui/src/lib/core/src/common/generated-types.ts)
- [packages/common/src/generated-shop-types.ts](packages/common/src/generated-shop-types.ts)
- [packages/common/src/generated-types.ts](packages/common/src/generated-types.ts)
- [packages/core/e2e/graphql/generated-e2e-admin-types.ts](packages/core/e2e/graphql/generated-e2e-admin-types.ts)
- [packages/core/src/app.module.ts](packages/core/src/app.module.ts)
- [packages/core/src/bootstrap.ts](packages/core/src/bootstrap.ts)
- [packages/core/src/common/types/injectable-strategy.ts](packages/core/src/common/types/injectable-strategy.ts)
- [packages/core/src/config/config.module.ts](packages/core/src/config/config.module.ts)
- [packages/core/src/config/config.service.mock.ts](packages/core/src/config/config.service.mock.ts)
- [packages/core/src/config/config.service.ts](packages/core/src/config/config.service.ts)
- [packages/core/src/config/default-config.ts](packages/core/src/config/default-config.ts)
- [packages/core/src/config/index.ts](packages/core/src/config/index.ts)
- [packages/core/src/config/tax/default-order-tax-calculation-strategy.ts](packages/core/src/config/tax/default-order-tax-calculation-strategy.ts)
- [packages/core/src/config/tax/order-level-tax-calculation-strategy.ts](packages/core/src/config/tax/order-level-tax-calculation-strategy.ts)
- [packages/core/src/config/tax/order-tax-calculation-strategy.spec.ts](packages/core/src/config/tax/order-tax-calculation-strategy.spec.ts)
- [packages/core/src/config/tax/order-tax-calculation-strategy.ts](packages/core/src/config/tax/order-tax-calculation-strategy.ts)
- [packages/core/src/config/vendure-config.ts](packages/core/src/config/vendure-config.ts)
- [packages/core/src/entity/custom-entity-fields.ts](packages/core/src/entity/custom-entity-fields.ts)
- [schema-admin.json](schema-admin.json)
- [schema-shop.json](schema-shop.json)

</details>



This page provides comprehensive API documentation for the Vendure framework, including configuration interfaces, service layer APIs, and GraphQL schema references. It serves as a technical reference for developers building on or extending Vendure.

For plugin development patterns and extension mechanisms, see [Plugin System](#5). For detailed configuration options, see [VendureConfig Reference](#9.1). For service method signatures, see [Service APIs](#9.2). For GraphQL query and mutation documentation, see [GraphQL Schema Reference](#9.3).

## API Architecture Overview

Vendure exposes three primary API layers that work together to provide a complete e-commerce backend:

```mermaid
graph TB
    subgraph "Client Layer"
        ["AdminClient"] -- "GraphQL queries" --> ["AdminAPI"]
        ["ShopClient"] -- "GraphQL queries" --> ["ShopAPI"]
    end
    
    subgraph "GraphQL Layer"
        ["AdminAPI"] -- "admin-api" --> ["AdminResolvers"]
        ["ShopAPI"] -- "shop-api" --> ["ShopResolvers"]
    end
    
    subgraph "Type Generation"
        ["AdminAPI"] --> ["CodeGen"]
        ["ShopAPI"] --> ["CodeGen"]
        ["CodeGen"] --> ["AdminTypes"]
        ["CodeGen"] --> ["ShopTypes"]
    end
    
    subgraph "Resolver Layer"
        ["AdminResolvers"] -- "@Allow checks" --> ["OrderService"]
        ["ShopResolvers"] -- "Auto-filtered" --> ["OrderService"]
        ["AdminResolvers"] --> ["ProductService"]
        ["ShopResolvers"] --> ["ProductService"]
    end
    
    subgraph "Service Layer"
        ["OrderService"] --> ["TypeORM"]
        ["ProductService"] --> ["TypeORM"]
        ["CustomerService"] --> ["TypeORM"]
        ["PaymentService"] --> ["TypeORM"]
    end
    
    subgraph "Data Layer"
        ["TypeORM"] --> ["Database"]
    end
```

**Sources:** [packages/core/src/app.module.ts:4-15](), [packages/common/src/generated-types.ts:1-20](), [packages/common/src/generated-shop-types.ts:1-22]()

### GraphQL Schema to TypeScript Types Pipeline

The framework uses a 13-step schema generation pipeline to produce the final GraphQL schemas, then generates TypeScript types for type-safe API interactions:

```mermaid
graph LR
    subgraph "Schema Sources"
        ["CoreAdmin"] -- "base schema" --> ["Step1"]
        ["CoreShop"] --> ["Step1"]
        ["PluginExt"] -- "extendSchema()" --> ["Step1"]
    end
    
    subgraph "Transformation Pipeline"
        ["Step1"] --> ["Step2"]
        ["Step2"] -- "CustomFields" --> ["Step3"]
        ["Step3"] --> ["Step9"]
        ["Step9"] -- "ErrorCodes" --> ["Step13"]
    end
    
    subgraph "Generated Artifacts"
        ["Step13"] --> ["SchemaJSON"]
        ["SchemaJSON"] -- "@graphql-codegen" --> ["GenTypes"]
    end
    
    subgraph "Usage"
        ["GenTypes"] --> ["Resolvers"]
        ["GenTypes"] --> ["ClientCode"]
    end
```

**Sources:** [schema-admin.json:1-10](), [packages/common/src/generated-types.ts:1-100](), [packages/common/src/generated-shop-types.ts:1-100]()

## Configuration API

The configuration API is centered around the `VendureConfig` interface, which provides type-safe configuration for all aspects of the Vendure server.

### VendureConfig Interface Structure

```mermaid
graph TB
    subgraph "VendureConfig"
        ["ApiOptions"]
        ["AuthOptions"]
        ["AssetOptions"]
        ["CatalogOptions"]
        ["OrderOptions"]
        ["PaymentOptions"]
        ["SystemOptions"]
    end
    
    ["ApiOptions"] --- ["hostname, port, adminApiPath, shopApiPath"]
    ["AuthOptions"] --- ["tokenMethod, sessionDuration, strategies"]
    ["CatalogOptions"] --- ["collectionFilters, priceStrategies"]
    ["OrderOptions"] --- ["orderProcess, orderCodeStrategy"]
    ["SystemOptions"] --- ["cacheStrategy, healthChecks"]
```

**Sources:** [packages/core/src/config/vendure-config.ts:79-500](), [packages/core/src/config/default-config.ts:72-150]()

### Key Configuration Interfaces

| Interface | Purpose | Key Properties | Location |
|-----------|---------|----------------|----------|
| `ApiOptions` | GraphQL API configuration | `port`, `adminApiPath`, `shopApiPath`, `cors`, `middleware` | [packages/core/src/config/vendure-config.ts:79-148]() |
| `AuthOptions` | Authentication and session management | `tokenMethod`, `sessionDuration`, `authenticationStrategy`, `requireVerification` | [packages/core/src/config/vendure-config.ts:189-331]() |
| `AssetOptions` | Asset handling and storage | `assetNamingStrategy`, `assetStorageStrategy`, `assetPreviewStrategy` | [packages/core/src/config/vendure-config.ts:338-367]() |
| `CatalogOptions` | Product catalog behavior | `collectionFilters`, `productVariantPriceCalculationStrategy` | [packages/core/src/config/vendure-config.ts:374-413]() |
| `OrderOptions` | Order processing | `orderProcess`, `orderCodeStrategy`, `activeOrderStrategy` | [packages/core/src/config/vendure-config.ts:420-505]() |

**Sources:** [packages/core/src/config/vendure-config.ts:79-543]()

### Bootstrap and Configuration Lifecycle

The `bootstrap` function initializes the application by merging user configuration with defaults and preparing the NestJS environment.

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Bootstrap as "bootstrap()"
    participant ConfigHelper as "config-helpers.ts"
    participant Nest as "NestFactory"
    
    App->>Bootstrap: bootstrap(config)
    Bootstrap->>ConfigHelper: setConfig(config)
    Note over ConfigHelper: Merges with defaultConfig
    Bootstrap->>Nest: create(AppModule)
    Note over Bootstrap: Runs onBeforeAppListen
    Bootstrap->>App: INestApplication
```

**Sources:** [packages/core/src/bootstrap.ts:132-184](), [packages/core/src/config/config-helpers.ts:14-25]()

## Service Layer API

The service layer provides the core business logic of Vendure through injectable NestJS services. All services are available via dependency injection and follow consistent patterns.

### Core Service Categories

*   **Catalog Services**: `ProductService`, `ProductVariantService`, `CollectionService`, `FacetService`, `AssetService`.
*   **Order Services**: `OrderService`, `PaymentService`, `FulfillmentService`, `StockMovementService`.
*   **Customer Services**: `CustomerService`, `CustomerGroupService`, `HistoryService`.
*   **Settings Services**: `ChannelService`, `TaxRateService`, `ShippingMethodService`, `PaymentMethodService`.
*   **System Services**: `AdministratorService`, `RoleService`, `JobQueueService`, `EventBus`.

**Sources:** [packages/core/src/app.module.ts:15](), [packages/core/src/config/config.module.ts:121-169]()

### RequestContext Pattern

All service methods require a `RequestContext` as the first parameter, which carries channel, language, and session information.

**Sources:** [packages/core/src/bootstrap.ts:29](), [packages/core/src/config/config.module.ts:40]()

## GraphQL API Reference

Vendure exposes two GraphQL APIs with distinct purposes and access patterns.

### Admin API vs Shop API

*   **Admin API (`/admin-api`)**: Provides full CRUD capabilities for managing the store. Protected by permissions (e.g., `ReadCatalog`, `UpdateOrder`).
*   **Shop API (`/shop-api`)**: Customer-facing API. Restricted to public data and operations related to the active customer's order.

**Sources:** [schema-admin.json:1](), [schema-shop.json:1](), [packages/core/src/config/default-config.ts:79-84]()

### GraphQL Scalars

Vendure defines custom scalar types for domain-specific values:

| Scalar | TypeScript Type | Description |
|--------|----------------|-------------|
| `ID` | `string \| number` | Entity identifier |
| `DateTime` | `any` | ISO 8601 date-time string |
| `JSON` | `any` | Arbitrary JSON data |
| `Money` | `number` | Monetary amount in cents |

**Sources:** [packages/common/src/generated-types.ts:10-20](), [packages/common/src/generated-shop-types.ts:12-22]()

### Error Handling in GraphQL

GraphQL operations return union types that can represent success or specific error conditions. Error types implement the `ErrorResult` interface.

```typescript
export type AddItemToOrderResult = 
    | Order 
    | OrderModificationError 
    | OrderLimitError 
    | InsufficientStockError;
```

**Sources:** [packages/common/src/generated-shop-types.ts:31-38](), [packages/common/src/generated-types.ts:22]()

## Type-Safe API Usage

The generated TypeScript types enable type-safe API usage in both client and server code.

### Generated Type Artifacts

*   `@vendure/common/lib/generated-types.ts`: Contains types for the Admin API. [packages/common/src/generated-types.ts:1-100]()
*   `@vendure/common/lib/generated-shop-types.ts`: Contains types for the Shop API. [packages/common/src/generated-shop-types.ts:1-100]()
*   `packages/admin-ui/src/lib/core/src/common/generated-types.ts`: UI-specific generated types. [packages/admin-ui/src/lib/core/src/common/generated-types.ts:1-100]()

## ConfigService API

The `ConfigService` provides runtime access to the merged configuration throughout the application. It is an injectable provider used by services and controllers to access `VendureConfig` values.

**Sources:** [packages/core/src/config/config.module.ts:12](), [packages/core/src/config/config.service.ts:30-148]()

---

This API reference provides the foundational documentation for working with Vendure's configuration, service layer, and GraphQL APIs. For specific configuration options, see [VendureConfig Reference](#9.1). For detailed service method signatures, see [Service APIs](#9.2). For complete GraphQL schema documentation, see [GraphQL Schema Reference](#9.3).

---

# Page: VendureConfig Reference

# VendureConfig Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/app.module.ts](packages/core/src/app.module.ts)
- [packages/core/src/bootstrap.ts](packages/core/src/bootstrap.ts)
- [packages/core/src/common/types/injectable-strategy.ts](packages/core/src/common/types/injectable-strategy.ts)
- [packages/core/src/config/config.module.ts](packages/core/src/config/config.module.ts)
- [packages/core/src/config/config.service.mock.ts](packages/core/src/config/config.service.mock.ts)
- [packages/core/src/config/config.service.ts](packages/core/src/config/config.service.ts)
- [packages/core/src/config/default-config.ts](packages/core/src/config/default-config.ts)
- [packages/core/src/config/index.ts](packages/core/src/config/index.ts)
- [packages/core/src/config/tax/default-order-tax-calculation-strategy.ts](packages/core/src/config/tax/default-order-tax-calculation-strategy.ts)
- [packages/core/src/config/tax/order-level-tax-calculation-strategy.ts](packages/core/src/config/tax/order-level-tax-calculation-strategy.ts)
- [packages/core/src/config/tax/order-tax-calculation-strategy.spec.ts](packages/core/src/config/tax/order-tax-calculation-strategy.spec.ts)
- [packages/core/src/config/tax/order-tax-calculation-strategy.ts](packages/core/src/config/tax/order-tax-calculation-strategy.ts)
- [packages/core/src/config/vendure-config.ts](packages/core/src/config/vendure-config.ts)
- [packages/core/src/entity/custom-entity-fields.ts](packages/core/src/entity/custom-entity-fields.ts)

</details>



## Purpose

This page provides a complete reference for the `VendureConfig` interface and all its sub-configurations. The `VendureConfig` object is the central configuration for a Vendure server, controlling all aspects of the application including APIs, authentication, database connections, business logic strategies, and plugin integrations. [packages/core/src/config/vendure-config.ts:1620-1735]().

For information about the bootstrap process that uses this configuration, see [Bootstrap Process](#2.2). For details about individual configuration strategies referenced here, see [Configuration System](#2.1).

## Configuration Lifecycle

The following diagram shows how `VendureConfig` flows through the Vendure application from initial definition to runtime access:

```mermaid
graph TB
    UserConfig["User VendureConfig<br/>(Partial)"]
    Bootstrap["bootstrap()<br/>packages/core/src/bootstrap.ts"]
    PreBootstrap["preBootstrapConfig()<br/>Line 255-294"]
    SetConfig["setConfig()<br/>packages/core/src/config/config-helpers.ts"]
    PluginConfig["runPluginConfigurations()<br/>Line 333-342"]
    DefaultConfig["defaultConfig<br/>packages/core/src/config/default-config.ts"]
    RuntimeConfig["RuntimeVendureConfig"]
    ConfigService["ConfigService<br/>packages/core/src/config/config.service.ts"]
    AppModules["AppModule, ApiModule,<br/>ServiceModule, etc."]
    
    UserConfig -->|"passed to"| Bootstrap
    Bootstrap -->|"calls"| PreBootstrap
    PreBootstrap -->|"merges with"| DefaultConfig
    PreBootstrap -->|"calls"| SetConfig
    SetConfig -->|"stores as"| RuntimeConfig
    PreBootstrap -->|"calls"| PluginConfig
    PluginConfig -->|"modifies"| RuntimeConfig
    RuntimeConfig -->|"injected via"| ConfigService
    ConfigService -->|"provides config to"| AppModules
```

**Sources:** [packages/core/src/bootstrap.ts:255-294](), [packages/core/src/config/config-helpers.ts](), [packages/core/src/config/default-config.ts:69-253]()

## Configuration Processing Steps

The configuration undergoes a multi-phase processing before being available for use:

```mermaid
graph TB
    Step1["1. User provides Partial&lt;VendureConfig&gt;"]
    Step2["2. Merge with defaultConfig"]
    Step3["3. Register entities from plugins<br/>getAllEntities()"]
    Step4["4. Run plugin configuration functions<br/>runPluginConfigurations()"]
    Step5["5. Set EntityIdStrategy<br/>setEntityIdStrategy()"]
    Step6["6. Set MoneyStrategy<br/>setMoneyStrategy()"]
    Step7["7. Validate CustomFields<br/>validateCustomFieldsConfig()"]
    Step8["8. Register custom entity fields<br/>registerCustomEntityFields()"]
    Step9["9. Run entity metadata modifiers<br/>runEntityMetadataModifiers()"]
    Step10["10. Set CORS exposed headers<br/>setExposedHeaders()"]
    Step11["11. RuntimeVendureConfig ready"]
    
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 --> Step6
    Step6 --> Step7
    Step7 --> Step8
    Step8 --> Step9
    Step9 --> Step10
    Step10 --> Step11
```

**Sources:** [packages/core/src/bootstrap.ts:255-294](), [packages/core/src/bootstrap.ts:333-363]()

## Top-Level Configuration Properties

The following table lists all top-level properties of the `VendureConfig` interface:

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `apiOptions` | `ApiOptions` | See ApiOptions section | GraphQL API configuration |
| `authOptions` | `AuthOptions` | See AuthOptions section | Authentication and authorization |
| `catalogOptions` | `CatalogOptions` | See CatalogOptions section | Product catalog configuration |
| `assetOptions` | `AssetOptions` | See AssetOptions section | Asset storage and processing |
| `dbConnectionOptions` | `DataSourceOptions` | `{ timezone: 'Z', type: 'mysql' }` | TypeORM database connection |
| `entityOptions` | `EntityOptions` | See EntityOptions section | Entity behavior configuration |
| `promotionOptions` | `PromotionOptions` | See PromotionOptions section | Promotion conditions and actions |
| `shippingOptions` | `ShippingOptions` | See ShippingOptions section | Shipping and fulfillment |
| `orderOptions` | `OrderOptions` | See OrderOptions section | Order lifecycle and behavior |
| `paymentOptions` | `PaymentOptions` | See PaymentOptions section | Payment processing |
| `taxOptions` | `TaxOptions` | See TaxOptions section | Tax calculation |
| `importExportOptions` | `ImportExportOptions` | `{ importAssetsDir: __dirname }` | Data import/export settings |
| `customFields` | `CustomFields` | `{}` for all entities | Custom field definitions |
| `plugins` | `Array<DynamicModule \| Type<any>>` | `[]` | Plugin modules |
| `logger` | `VendureLogger` | `new DefaultLogger()` | Logging implementation |
| `jobQueueOptions` | `JobQueueOptions` | See JobQueueOptions section | Background job processing |
| `schedulerOptions` | `SchedulerOptions` | See SchedulerOptions section | Scheduled task configuration |
| `systemOptions` | `SystemOptions` | See SystemOptions section | System-level settings |
| `settingsStoreFields` | `SettingsStoreFields` | `{}` | Custom settings store fields |
| `defaultChannelToken` | `string \| null` | `null` | Default channel token |
| `defaultLanguageCode` | `LanguageCode` | `LanguageCode.en` | Default language |

**Sources:** [packages/core/src/config/vendure-config.ts:1620-1735](), [packages/core/src/config/default-config.ts:69-253]()

## ApiOptions

Controls how the GraphQL APIs are exposed and configured. [packages/core/src/config/vendure-config.ts:79-233]().

```mermaid
graph LR
    ApiOptions["ApiOptions"]
    Server["Express Server<br/>with Apollo"]
    AdminAPI["Admin API<br/>/admin-api"]
    ShopAPI["Shop API<br/>/shop-api"]
    CORS["CORS Configuration"]
    Middleware["Custom Middleware[]"]
    
    ApiOptions --> Server
    Server --> AdminAPI
    Server --> ShopAPI
    ApiOptions --> CORS
    ApiOptions --> Middleware
```

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `hostname` | `string` | `''` | Server hostname |
| `port` | `number` | `3000` | Server port |
| `adminApiPath` | `string` | `'admin-api'` | Admin GraphQL API path |
| `shopApiPath` | `string` | `'shop-api'` | Shop GraphQL API path |
| `adminApiPlayground` | `boolean \| RenderPageOptions` | `false` | Admin API playground (deprecated) |
| `shopApiPlayground` | `boolean \| RenderPageOptions` | `false` | Shop API playground (deprecated) |
| `adminApiDebug` | `boolean` | `false` | Enable admin API debug mode |
| `shopApiDebug` | `boolean` | `false` | Enable shop API debug mode |
| `shopListQueryLimit` | `number` | `100` | Max items in shop list queries |
| `adminListQueryLimit` | `number` | `1000` | Max items in admin list queries |
| `adminApiValidationRules` | `Array<(context: ValidationContext) => any>` | `[]` | Custom admin API validation rules |
| `shopApiValidationRules` | `Array<(context: ValidationContext) => any>` | `[]` | Custom shop API validation rules |
| `channelTokenKey` | `string` | `'vendure-token'` | Channel token header/query key |
| `cors` | `boolean \| CorsOptions` | `{ origin: true, credentials: true }` | CORS configuration |
| `middleware` | `Middleware[]` | `[]` | Custom Express/NestJS middleware |
| `trustProxy` | `TrustProxyOptions` | `false` | Trust proxy configuration |
| `apolloServerPlugins` | `ApolloServerPlugin[]` | `[]` | Custom Apollo Server plugins |
| `introspection` | `boolean` | `true` | Enable GraphQL introspection |

**Sources:** [packages/core/src/config/vendure-config.ts:76-233](), [packages/core/src/config/default-config.ts:73-95]()

## AuthOptions

Defines authentication and authorization behavior. [packages/core/src/config/vendure-config.ts:360-515]().

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `disableAuth` | `boolean` | `false` | Disable auth (NEVER use in production) |
| `tokenMethod` | `'cookie' \| 'bearer' \| ReadonlyArray<'cookie' \| 'bearer'>` | `'cookie'` | Session token delivery method |
| `cookieOptions` | `CookieOptions` | See CookieOptions below | Cookie configuration |
| `authTokenHeaderKey` | `string` | `'vendure-auth-token'` | Bearer token header key |
| `sessionDuration` | `string \| number` | `'1y'` | Session validity duration |
| `sessionCacheStrategy` | `SessionCacheStrategy` | `new DefaultSessionCacheStrategy()` | Session caching strategy |
| `sessionCacheTTL` | `string \| number` | `300` | Session cache TTL (seconds) |
| `requireVerification` | `boolean` | `true` | Require email verification |
| `verificationTokenDuration` | `string \| number` | `'7d'` | Verification token validity |
| `superadminCredentials` | `SuperadminCredentials` | `{ identifier: 'superadmin', password: 'superadmin' }` | Initial superadmin credentials |
| `shopAuthenticationStrategy` | `AuthenticationStrategy[]` | `[new NativeAuthenticationStrategy()]` | Shop authentication strategies |
| `adminAuthenticationStrategy` | `AuthenticationStrategy[]` | `[new NativeAuthenticationStrategy()]` | Admin authentication strategies |
| `customPermissions` | `PermissionDefinition[]` | `[]` | Custom permission definitions |
| `passwordHashingStrategy` | `PasswordHashingStrategy` | `new BcryptPasswordHashingStrategy()` | Password hashing implementation |
| `passwordValidationStrategy` | `PasswordValidationStrategy` | `new DefaultPasswordValidationStrategy({ minLength: 4, maxLength: 72 })` | Password validation rules |
| `verificationTokenStrategy` | `VerificationTokenStrategy` | `new DefaultVerificationTokenStrategy()` | Verification token generation |

### CookieOptions

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `name` | `string \| { shop: string; admin: string }` | `'session'` | Cookie name(s) |
| `secret` | `string` | Random 16-byte string | Cookie signing secret |
| `path` | `string` | `'/'` | Cookie path |
| `domain` | `string` | undefined | Cookie domain |
| `sameSite` | `'strict' \| 'lax' \| 'none' \| boolean` | `false` | SameSite policy |
| `secure` | `boolean` | Auto-detected | HTTPS-only flag |
| `secureProxy` | `boolean` | undefined | HTTPS-only for proxied SSL |
| `httpOnly` | `boolean` | `true` | HTTP-only flag |
| `signed` | `boolean` | undefined | Sign cookies |
| `overwrite` | `boolean` | undefined | Overwrite existing cookies |
| `maxAge` | `number` | undefined | Max age in milliseconds |
| `expires` | `Date` | undefined | Expiration date |

**Sources:** [packages/core/src/config/vendure-config.ts:360-515](), [packages/core/src/config/vendure-config.ts:254-352](), [packages/core/src/config/default-config.ts:97-121]()

## OrderOptions

Controls order lifecycle, pricing, and state management. [packages/core/src/config/vendure-config.ts:521-665]().

```mermaid
graph TB
    OrderOptions["OrderOptions"]
    Limits["orderItemsLimit: 999<br/>orderLineItemsLimit: 999"]
    PriceCalc["OrderItemPriceCalculationStrategy"]
    Process["OrderProcess[]<br/>State Machine"]
    StockAlloc["StockAllocationStrategy"]
    Merge["OrderMergeStrategy<br/>checkoutMergeStrategy"]
    CodeGen["OrderCodeStrategy"]
    Access["OrderByCodeAccessStrategy"]
    PriceChange["ChangedPriceHandlingStrategy"]
    Placement["OrderPlacedStrategy"]
    Active["ActiveOrderStrategy"]
    Seller["OrderSellerStrategy"]
    Guest["GuestCheckoutStrategy"]
    Interceptors["OrderInterceptor[]"]
    
    OrderOptions --> Limits
    OrderOptions --> PriceCalc
    OrderOptions --> Process
    OrderOptions --> StockAlloc
    OrderOptions --> Merge
    OrderOptions --> CodeGen
    OrderOptions --> Access
    OrderOptions --> PriceChange
    OrderOptions --> Placement
    OrderOptions --> Active
    OrderOptions --> Seller
    OrderOptions --> Guest
    OrderOptions --> Interceptors
```

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `orderItemsLimit` | `number` | `999` | Max items per order |
| `orderLineItemsLimit` | `number` | `999` | Max items per order line |
| `orderItemPriceCalculationStrategy` | `OrderItemPriceCalculationStrategy` | `new DefaultOrderItemPriceCalculationStrategy()` | Price calculation for order items |
| `process` | `Array<OrderProcess<any>>` | `[defaultOrderProcess]` | Order state machine processes |
| `stockAllocationStrategy` | `StockAllocationStrategy` | `new DefaultStockAllocationStrategy()` | Stock allocation timing |
| `mergeStrategy` | `OrderMergeStrategy` | `new MergeOrdersStrategy()` | Guest/existing order merge strategy |
| `checkoutMergeStrategy` | `OrderMergeStrategy` | `new UseGuestStrategy()` | Checkout merge strategy |
| `orderCodeStrategy` | `OrderCodeStrategy` | `new DefaultOrderCodeStrategy()` | Order code generation |
| `orderByCodeAccessStrategy` | `OrderByCodeAccessStrategy` | `new DefaultOrderByCodeAccessStrategy('2h')` | Order access by code rules |
| `changedPriceHandlingStrategy` | `ChangedPriceHandlingStrategy` | `new DefaultChangedPriceHandlingStrategy()` | Handle price changes |
| `orderPlacedStrategy` | `OrderPlacedStrategy` | `new DefaultOrderPlacedStrategy()` | Define "order placed" point |
| `activeOrderStrategy` | `ActiveOrderStrategy \| Array<ActiveOrderStrategy>` | `new DefaultActiveOrderStrategy()` | Active order determination |
| `orderSellerStrategy` | `OrderSellerStrategy` | `new DefaultOrderSellerStrategy()` | Multi-vendor order splitting |
| `guestCheckoutStrategy` | `GuestCheckoutStrategy` | `new DefaultGuestCheckoutStrategy()` | Guest checkout handling |
| `orderInterceptors` | `OrderInterceptor[]` | `[]` | Order process interceptors |

**Sources:** [packages/core/src/config/vendure-config.ts:521-665](), [packages/core/src/config/default-config.ts:165-181]()

## CatalogOptions

Configuration for product catalog management. [packages/core/src/config/vendure-config.ts:722-779]().

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `collectionFilters` | `Array<CollectionFilter<any>>` | `defaultCollectionFilters` | Available collection filters |
| `productVariantPriceSelectionStrategy` | `ProductVariantPriceSelectionStrategy` | `new DefaultProductVariantPriceSelectionStrategy()` | Price selection based on channel/currency |
| `productVariantPriceCalculationStrategy` | `ProductVariantPriceCalculationStrategy` | `new DefaultProductVariantPriceCalculationStrategy()` | Price calculation with taxes |
| `productVariantPriceUpdateStrategy` | `ProductVariantPriceUpdateStrategy` | `new DefaultProductVariantPriceUpdateStrategy()` | Price update propagation |
| `stockDisplayStrategy` | `StockDisplayStrategy` | `new DefaultStockDisplayStrategy()` | Stock level display strategy |
| `stockLocationStrategy` | `StockLocationStrategy` | `new MultiChannelStockLocationStrategy()` | Stock location determination |

**Sources:** [packages/core/src/config/vendure-config.ts:722-779](), [packages/core/src/config/default-config.ts:122-131]()

## AssetOptions

Controls asset storage, naming, and preview generation. [packages/core/src/config/vendure-config.ts:675-714]().

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `assetNamingStrategy` | `AssetNamingStrategy` | `new DefaultAssetNamingStrategy()` | Asset file naming |
| `assetStorageStrategy` | `AssetStorageStrategy` | `new NoAssetStorageStrategy()` | Asset storage implementation |
| `assetPreviewStrategy` | `AssetPreviewStrategy` | `new NoAssetPreviewStrategy()` | Preview image generation |
| `permittedFileTypes` | `string[]` | `['image/*', 'video/*', 'audio/*', '.pdf']` | Allowed file types |
| `uploadMaxFileSize` | `number` | `20971520` | Max file size (bytes) |

**Sources:** [packages/core/src/config/vendure-config.ts:675-714](), [packages/core/src/config/default-config.ts:132-138]()

## EntityOptions

Configuration for entity behavior and ID strategies. [packages/core/src/config/vendure-config.ts:1394-1480]().

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `entityIdStrategy` | `EntityIdStrategy<any>` | `new AutoIncrementIdStrategy()` | Entity ID generation strategy |
| `moneyStrategy` | `MoneyStrategy` | `new DefaultMoneyStrategy()` | Money value handling |
| `entityDuplicators` | `Array<EntityDuplicator<any>>` | `defaultEntityDuplicators` | Entity duplication logic |
| `channelCacheTtl` | `number` | `30000` | Channel cache TTL (ms) |
| `zoneCacheTtl` | `number` | `30000` | Zone cache TTL (ms) |
| `taxRateCacheTtl` | `number` | `30000` | Tax rate cache TTL (ms) |
| `metadataModifiers` | `EntityMetadataModifier[]` | `[]` | Entity metadata modifiers |
| `slugStrategy` | `SlugStrategy` | `new DefaultSlugStrategy()` | Slug generation strategy |

**Sources:** [packages/core/src/config/vendure-config.ts:1394-1480](), [packages/core/src/config/default-config.ts:143-152]()

## PromotionOptions

Defines available promotion conditions and actions. [packages/core/src/config/vendure-config.ts:784-795]().

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `promotionConditions` | `Array<PromotionCondition<any>>` | `defaultPromotionConditions` | Available promotion conditions |
| `promotionActions` | `Array<PromotionAction<any>>` | `defaultPromotionActions` | Available promotion actions |

**Sources:** [packages/core/src/config/vendure-config.ts:784-795](), [packages/core/src/config/default-config.ts:153-156]()

## ShippingOptions

Configuration for shipping calculations and fulfillment. [packages/core/src/config/vendure-config.ts:800-842]().

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `shippingEligibilityCheckers` | `Array<ShippingEligibilityChecker<any>>` | `[defaultShippingEligibilityChecker]` | Shipping eligibility checkers |
| `shippingCalculators` | `Array<ShippingCalculator<any>>` | `[defaultShippingCalculator]` | Shipping cost calculators |
| `shippingLineAssignmentStrategy` | `ShippingLineAssignmentStrategy` | `new DefaultShippingLineAssignmentStrategy()` | Shipping line to order line assignment |
| `customFulfillmentProcess` | `Array<FulfillmentProcess<any>>` | `[]` | Custom fulfillment processes (deprecated) |
| `process` | `Array<FulfillmentProcess<any>>` | `[defaultFulfillmentProcess]` | Fulfillment state machine processes |
| `fulfillmentHandlers` | `Array<FulfillmentHandler<any>>` | `[manualFulfillmentHandler]` | Available fulfillment handlers |

**Sources:** [packages/core/src/config/vendure-config.ts:800-842](), [packages/core/src/config/default-config.ts:157-164]()

## PaymentOptions

Defines payment processing configuration. [packages/core/src/config/vendure-config.ts:873-907]().

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `paymentMethodHandlers` | `PaymentMethodHandler[]` | `[]` | Available payment handlers |
| `paymentMethodEligibilityCheckers` | `PaymentMethodEligibilityChecker[]` | `[]` | Payment method eligibility checkers |
| `customPaymentProcess` | `Array<PaymentProcess<any>>` | `[]` | Custom payment processes (deprecated) |
| `process` | `Array<PaymentProcess<any>>` | `[defaultPaymentProcess]` | Payment state machine processes |
| `refundProcess` | `Array<RefundProcess<any>>` | `[defaultRefundProcess]` | Refund state machine processes |

**Sources:** [packages/core/src/config/vendure-config.ts:873-907](), [packages/core/src/config/default-config.ts:182-188]()

## TaxOptions

Tax calculation configuration. [packages/core/src/config/vendure-config.ts:913-928]().

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `taxZoneStrategy` | `TaxZoneStrategy` | `new DefaultTaxZoneStrategy()` | Tax zone determination |
| `taxLineCalculationStrategy` | `TaxLineCalculationStrategy` | `new DefaultTaxLineCalculationStrategy()` | Tax line calculation |
| `orderTaxCalculationStrategy` | `OrderTaxCalculationStrategy` | `new DefaultOrderTaxCalculationStrategy()` | Order-level tax calculation |

### OrderTaxCalculationStrategy

Defines how order-level tax totals and summaries are calculated. [packages/core/src/config/tax/order-tax-calculation-strategy.ts:44-67]().

*   **DefaultOrderTaxCalculationStrategy**: Rounds tax at individual line level and sums. [packages/core/src/config/tax/default-order-tax-calculation-strategy.ts:13-15]().
*   **OrderLevelTaxCalculationStrategy**: Groups net subtotals by tax rate and rounds once per group to eliminate per-line rounding errors. [packages/core/src/config/tax/order-level-tax-calculation-strategy.ts:42-136]().

**Sources:** [packages/core/src/config/vendure-config.ts:913-928](), [packages/core/src/config/default-config.ts:189-192](), [packages/core/src/config/tax/order-tax-calculation-strategy.ts:44-67]()

## ImportExportOptions

Data import and export settings. [packages/core/src/config/vendure-config.ts:936-952]().

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `importAssetsDir` | `string` | `__dirname` | Asset import directory |
| `assetImportStrategy` | `AssetImportStrategy` | `new DefaultAssetImportStrategy()` | Asset import strategy |

**Sources:** [packages/core/src/config/vendure-config.ts:936-952](), [packages/core/src/config/default-config.ts:193-196]()

## JobQueueOptions

Background job processing configuration. [packages/core/src/config/vendure-config.ts:960-990]().

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `jobQueueStrategy` | `JobQueueStrategy` | `new InMemoryJobQueueStrategy()` | Job queue backend |
| `jobBufferStorageStrategy` | `JobBufferStorageStrategy` | `new InMemoryJobBufferStorageStrategy()` | Job buffer storage |
| `activeQueues` | `string[]` | `[]` | Queues to process (empty = all) |
| `prefix` | `string` | `''` | Queue name prefix |

**Sources:** [packages/core/src/config/vendure-config.ts:960-990](), [packages/core/src/config/default-config.ts:197-202]()

## SchedulerOptions

Scheduled task configuration. [packages/core/src/config/vendure-config.ts:999-1023]().

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `schedulerStrategy` | `SchedulerStrategy` | `new NoopSchedulerStrategy()` | Task scheduler implementation |
| `tasks` | `ScheduledTask[]` | `[cleanSessionsTask, cleanOrphanedSettingsStoreTask]` | Scheduled tasks to run |
| `runTasksInWorkerOnly` | `boolean` | `true` | Only run tasks in worker process |

**Sources:** [packages/core/src/config/vendure-config.ts:999-1023](), [packages/core/src/config/default-config.ts:203-207]()

## SystemOptions

System-level configuration. [packages/core/src/config/vendure-config.ts:1481-1535]().

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `healthChecks` | `HealthCheckStrategy[]` | `[]` | Health check implementations |
| `errorHandlers` | `ErrorHandlerStrategy[]` | `[]` | Global error handlers |
| `cacheStrategy` | `CacheStrategy` | `new InMemoryCacheStrategy()` | Caching implementation |
| `instrumentationStrategy` | `InstrumentationStrategy` | `new NoopInstrumentationStrategy()` | Instrumentation/telemetry |

**Sources:** [packages/core/src/config/vendure-config.ts:1481-1535](), [packages/core/src/config/default-config.ts:247-252]()

## CustomFields

Custom field definitions for extending entity schemas. The `CustomFields` type is a record mapping entity names to arrays of `CustomFieldConfig` objects. [packages/core/src/config/vendure-config.ts:1538-1569]().

```mermaid
graph TB
    CustomFields["customFields: CustomFields"]
    Address["Address: CustomFieldConfig[]"]
    Product["Product: CustomFieldConfig[]"]
    ProductVariant["ProductVariant: CustomFieldConfig[]"]
    Order["Order: CustomFieldConfig[]"]
    Customer["Customer: CustomFieldConfig[]"]
    Other["... 40+ entities"]
    
    CustomFields --> Address
    CustomFields --> Product
    CustomFields --> ProductVariant
    CustomFields --> Order
    CustomFields --> Customer
    CustomFields --> Other
```

Supported entities include: `Address`, `Administrator`, `Asset`, `Channel`, `Collection`, `Customer`, `CustomerGroup`, `Facet`, `FacetValue`, `Fulfillment`, `GlobalSettings`, `HistoryEntry`, `Order`, `OrderLine`, `Payment`, `PaymentMethod`, `Product`, `ProductOption`, `ProductOptionGroup`, `ProductVariant`, `ProductVariantPrice`, `Promotion`, `Refund`, `Region`, `Seller`, `Session`, `ShippingLine`, `ShippingMethod`, `StockLevel`, `StockLocation`, `StockMovement`, `TaxCategory`, `TaxRate`, `User`, `Zone`. [packages/core/src/entity/custom-entity-fields.ts:1-49]().

**Sources:** [packages/core/src/config/vendure-config.ts:1538-1569](), [packages/core/src/config/default-config.ts:208-244](), [packages/core/src/entity/custom-entity-fields.ts:1-49]()

## ConfigService Runtime Access

The configuration is accessed at runtime through the `ConfigService`, which is injected into application services. [packages/core/src/config/config.service.ts:28-167]().

```mermaid
graph LR
    RuntimeConfig["RuntimeVendureConfig<br/>(singleton)"]
    ConfigService["ConfigService<br/>packages/core/src/config/config.service.ts"]
    Services["Services<br/>(OrderService, ProductService, etc.)"]
    Resolvers["Resolvers<br/>(Admin/Shop API)"]
    Strategies["Strategies<br/>(Injectable)"]
    
    RuntimeConfig -->|"getConfig()"| ConfigService
    ConfigService -->|"DI injection"| Services
    ConfigService -->|"DI injection"| Resolvers
    ConfigService -->|"DI injection"| Strategies
```

The `ConfigService` provides typed getters for all configuration sections. It dynamically discovers custom fields for any entities in the database connection that define a `customFields` property. [packages/core/src/config/config.service.ts:132-158]().

| Getter | Return Type | Description |
|--------|-------------|-------------|
| `apiOptions` | `Required<ApiOptions>` | API configuration |
| `authOptions` | `Required<AuthOptions>` | Auth configuration |
| `catalogOptions` | `Required<CatalogOptions>` | Catalog configuration |
| `assetOptions` | `Required<AssetOptions>` | Asset configuration |
| `orderOptions` | `Required<OrderOptions>` | Order configuration |
| `paymentOptions` | `Required<PaymentOptions>` | Payment configuration |
| `shippingOptions` | `Required<ShippingOptions>` | Shipping configuration |
| `taxOptions` | `Required<TaxOptions>` | Tax configuration |
| `jobQueueOptions` | `Required<JobQueueOptions>` | Job queue configuration |
| `schedulerOptions` | `Required<SchedulerOptions>` | Scheduler configuration |
| `systemOptions` | `Required<SystemOptions>` | System configuration |
| `promotionOptions` | `Required<PromotionOptions>` | Promotion configuration |
| `importExportOptions` | `Required<ImportExportOptions>` | Import/export configuration |
| `entityOptions` | `Required<EntityOptions>` | Entity configuration |
| `customFields` | `Required<CustomFields>` | Custom fields (includes plugin entities) |
| `plugins` | `Array<DynamicModule \| Type<any>>` | Registered plugins |
| `logger` | `VendureLogger` | Logger instance |
| `dbConnectionOptions` | `DataSourceOptions` | Database connection options |
| `defaultChannelToken` | `string \| null` | Default channel token |
| `defaultLanguageCode` | `LanguageCode` | Default language code |

**Sources:** [packages/core/src/config/config.service.ts:30-159]()

## Strategy Initialization

All strategies implementing the `InjectableStrategy` interface receive an `Injector` during the `init()` phase, allowing them to access application services. This initialization happens in `ConfigModule.onApplicationBootstrap()`. [packages/core/src/config/config.module.ts:21-24]().

```mermaid
graph TB
    ConfigModule["ConfigModule.onApplicationBootstrap()"]
    GetStrategies["getInjectableStrategies()"]
    Injector["new Injector(moduleRef)"]
    InitLoop["For each strategy"]
    CallInit["strategy.init(injector)"]
    
    ConfigModule --> GetStrategies
    ConfigModule --> Injector
    GetStrategies --> InitLoop
    Injector --> InitLoop
    InitLoop --> CallInit
```

Strategies are initialized on both the main server and worker processes. [packages/core/src/common/types/injectable-strategy.ts:10-26]().

**Sources:** [packages/core/src/config/config.module.ts:21-46](), [packages/core/src/config/config.module.ts:69-170](), [packages/core/src/common/types/injectable-strategy.ts:10-33]()

---

# Page: Service APIs

# Service APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/e2e/asset-channel.e2e-spec.ts](packages/core/e2e/asset-channel.e2e-spec.ts)
- [packages/core/e2e/asset.e2e-spec.ts](packages/core/e2e/asset.e2e-spec.ts)
- [packages/core/e2e/collection.e2e-spec.ts](packages/core/e2e/collection.e2e-spec.ts)
- [packages/core/e2e/customer.e2e-spec.ts](packages/core/e2e/customer.e2e-spec.ts)
- [packages/core/e2e/fixtures/test-payment-methods.ts](packages/core/e2e/fixtures/test-payment-methods.ts)
- [packages/core/e2e/graphql/shop-definitions.ts](packages/core/e2e/graphql/shop-definitions.ts)
- [packages/core/e2e/order-modification.e2e-spec.ts](packages/core/e2e/order-modification.e2e-spec.ts)
- [packages/core/e2e/order.e2e-spec.ts](packages/core/e2e/order.e2e-spec.ts)
- [packages/core/e2e/product-channel.e2e-spec.ts](packages/core/e2e/product-channel.e2e-spec.ts)
- [packages/core/e2e/product-option.e2e-spec.ts](packages/core/e2e/product-option.e2e-spec.ts)
- [packages/core/e2e/product.e2e-spec.ts](packages/core/e2e/product.e2e-spec.ts)
- [packages/core/e2e/shop-auth.e2e-spec.ts](packages/core/e2e/shop-auth.e2e-spec.ts)
- [packages/core/e2e/shop-customer.e2e-spec.ts](packages/core/e2e/shop-customer.e2e-spec.ts)
- [packages/core/e2e/shop-order.e2e-spec.ts](packages/core/e2e/shop-order.e2e-spec.ts)
- [packages/core/e2e/stock-control.e2e-spec.ts](packages/core/e2e/stock-control.e2e-spec.ts)
- [packages/core/src/api/resolvers/admin/asset.resolver.ts](packages/core/src/api/resolvers/admin/asset.resolver.ts)
- [packages/core/src/api/resolvers/admin/auth.resolver.ts](packages/core/src/api/resolvers/admin/auth.resolver.ts)
- [packages/core/src/api/resolvers/admin/collection.resolver.ts](packages/core/src/api/resolvers/admin/collection.resolver.ts)
- [packages/core/src/api/resolvers/admin/order.resolver.ts](packages/core/src/api/resolvers/admin/order.resolver.ts)
- [packages/core/src/api/resolvers/admin/product-option.resolver.ts](packages/core/src/api/resolvers/admin/product-option.resolver.ts)
- [packages/core/src/api/resolvers/admin/product.resolver.ts](packages/core/src/api/resolvers/admin/product.resolver.ts)
- [packages/core/src/api/resolvers/base/base-auth.resolver.ts](packages/core/src/api/resolvers/base/base-auth.resolver.ts)
- [packages/core/src/api/resolvers/entity/collection-entity.resolver.ts](packages/core/src/api/resolvers/entity/collection-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/country-entity.resolver.ts](packages/core/src/api/resolvers/entity/country-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/facet-entity.resolver.ts](packages/core/src/api/resolvers/entity/facet-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/facet-value-entity.resolver.ts](packages/core/src/api/resolvers/entity/facet-value-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/product-entity.resolver.ts](packages/core/src/api/resolvers/entity/product-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/product-option-entity.resolver.ts](packages/core/src/api/resolvers/entity/product-option-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/product-option-group-entity.resolver.ts](packages/core/src/api/resolvers/entity/product-option-group-entity.resolver.ts)
- [packages/core/src/api/resolvers/entity/product-variant-entity.resolver.ts](packages/core/src/api/resolvers/entity/product-variant-entity.resolver.ts)
- [packages/core/src/api/resolvers/shop/shop-auth.resolver.ts](packages/core/src/api/resolvers/shop/shop-auth.resolver.ts)
- [packages/core/src/api/resolvers/shop/shop-order.resolver.ts](packages/core/src/api/resolvers/shop/shop-order.resolver.ts)
- [packages/core/src/api/resolvers/shop/shop-products.resolver.ts](packages/core/src/api/resolvers/shop/shop-products.resolver.ts)
- [packages/core/src/api/schema/admin-api/asset.api.graphql](packages/core/src/api/schema/admin-api/asset.api.graphql)
- [packages/core/src/api/schema/admin-api/auth.api.graphql](packages/core/src/api/schema/admin-api/auth.api.graphql)
- [packages/core/src/api/schema/admin-api/collection.api.graphql](packages/core/src/api/schema/admin-api/collection.api.graphql)
- [packages/core/src/api/schema/admin-api/order.api.graphql](packages/core/src/api/schema/admin-api/order.api.graphql)
- [packages/core/src/api/schema/admin-api/product-option-group.api.graphql](packages/core/src/api/schema/admin-api/product-option-group.api.graphql)
- [packages/core/src/api/schema/admin-api/product.api.graphql](packages/core/src/api/schema/admin-api/product.api.graphql)
- [packages/core/src/config/auth/authentication-strategy.ts](packages/core/src/config/auth/authentication-strategy.ts)
- [packages/core/src/config/auth/bcrypt-password-hashing-strategy.ts](packages/core/src/config/auth/bcrypt-password-hashing-strategy.ts)
- [packages/core/src/config/auth/native-authentication-strategy.ts](packages/core/src/config/auth/native-authentication-strategy.ts)
- [packages/core/src/config/auth/password-hashing-strategy.ts](packages/core/src/config/auth/password-hashing-strategy.ts)
- [packages/core/src/config/payment/dummy-payment-method-handler.ts](packages/core/src/config/payment/dummy-payment-method-handler.ts)
- [packages/core/src/config/payment/example-payment-method-handler.ts](packages/core/src/config/payment/example-payment-method-handler.ts)
- [packages/core/src/config/payment/payment-method-eligibility-checker.ts](packages/core/src/config/payment/payment-method-eligibility-checker.ts)
- [packages/core/src/config/payment/payment-method-handler.ts](packages/core/src/config/payment/payment-method-handler.ts)
- [packages/core/src/entity/customer-group/customer-group.entity.ts](packages/core/src/entity/customer-group/customer-group.entity.ts)
- [packages/core/src/entity/customer/customer.entity.ts](packages/core/src/entity/customer/customer.entity.ts)
- [packages/core/src/entity/user/user.entity.ts](packages/core/src/entity/user/user.entity.ts)
- [packages/core/src/entity/zone/zone.entity.ts](packages/core/src/entity/zone/zone.entity.ts)
- [packages/core/src/service/helpers/locale-string-hydrator/locale-string-hydrator.ts](packages/core/src/service/helpers/locale-string-hydrator/locale-string-hydrator.ts)
- [packages/core/src/service/helpers/order-modifier/order-modifier.ts](packages/core/src/service/helpers/order-modifier/order-modifier.ts)
- [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts](packages/core/src/service/helpers/order-state-machine/order-state-machine.ts)
- [packages/core/src/service/helpers/order-state-machine/order-state.ts](packages/core/src/service/helpers/order-state-machine/order-state.ts)
- [packages/core/src/service/helpers/password-cipher/password-cipher.ts](packages/core/src/service/helpers/password-cipher/password-cipher.ts)
- [packages/core/src/service/helpers/utils/order-utils.spec.ts](packages/core/src/service/helpers/utils/order-utils.spec.ts)
- [packages/core/src/service/helpers/utils/order-utils.ts](packages/core/src/service/helpers/utils/order-utils.ts)
- [packages/core/src/service/services/asset.service.ts](packages/core/src/service/services/asset.service.ts)
- [packages/core/src/service/services/auth.service.ts](packages/core/src/service/services/auth.service.ts)
- [packages/core/src/service/services/collection.service.ts](packages/core/src/service/services/collection.service.ts)
- [packages/core/src/service/services/customer.service.ts](packages/core/src/service/services/customer.service.ts)
- [packages/core/src/service/services/fulfillment.service.ts](packages/core/src/service/services/fulfillment.service.ts)
- [packages/core/src/service/services/history.service.ts](packages/core/src/service/services/history.service.ts)
- [packages/core/src/service/services/order.service.ts](packages/core/src/service/services/order.service.ts)
- [packages/core/src/service/services/payment.service.ts](packages/core/src/service/services/payment.service.ts)
- [packages/core/src/service/services/product-option-group.service.ts](packages/core/src/service/services/product-option-group.service.ts)
- [packages/core/src/service/services/product-option.service.ts](packages/core/src/service/services/product-option.service.ts)
- [packages/core/src/service/services/product-variant.service.ts](packages/core/src/service/services/product-variant.service.ts)
- [packages/core/src/service/services/product.service.ts](packages/core/src/service/services/product.service.ts)
- [packages/core/src/service/services/session.service.ts](packages/core/src/service/services/session.service.ts)
- [packages/core/src/service/services/stock-movement.service.ts](packages/core/src/service/services/stock-movement.service.ts)
- [packages/core/src/service/services/user.service.ts](packages/core/src/service/services/user.service.ts)

</details>



This page documents the public methods of Vendure's core service classes, which provide the primary business logic layer for order management, catalog operations, payments, and inventory control. These services are designed to be used within resolvers, plugins, and custom business logic.

For GraphQL API endpoints that expose these services, see [GraphQL Schema Reference](#9.3). For configuration options that control service behavior, see [VendureConfig Reference](#9.1).

## Service Layer Architecture

Services in Vendure form the core business logic layer between GraphQL resolvers and the data access layer. All services are decorated with `@Injectable()` and `@Instrument()` and follow these patterns:

- **Dependency Injection**: Services use NestJS dependency injection to access other services and helpers.
- **Request Context**: All methods accept `RequestContext` as the first parameter for channel, language, and permission awareness [packages/core/src/service/services/order.service.ts:183-183]().
- **Transactional Operations**: Database operations are wrapped in transactions where appropriate using `TransactionalConnection` [packages/core/src/connection/transactional-connection.ts:1-50]().
- **Event Publishing**: Services publish domain events via `EventBus` for reactive integrations [packages/core/src/event-bus/event-bus.ts:1-20]().

### Service Interaction Overview
The following diagram bridges the natural language business requirements to the specific code entities involved in the service layer.

"Natural Language to Code Entity Space: Order Flow"
```mermaid
graph TB
    subgraph "API Layer"
        AdminResolver["AdminOrderResolver<br/>admin/order.resolver.ts"]
        ShopResolver["ShopOrderResolver<br/>shop/shop-order.resolver.ts"]
    end
    
    subgraph "Service Layer"
        OrderService["OrderService<br/>services/order.service.ts"]
        ProductService["ProductService<br/>services/product.service.ts"]
        PaymentService["PaymentService<br/>services/payment.service.ts"]
        FulfillmentService["FulfillmentService<br/>services/fulfillment.service.ts"]
    end
    
    subgraph "Helper Layer"
        OrderCalculator["OrderCalculator"]
        OrderStateMachine["OrderStateMachine"]
        OrderModifier["OrderModifier"]
        ShippingCalculator["ShippingCalculator"]
    end
    
    subgraph "Data Layer"
        Connection["TransactionalConnection"]
        Entities["TypeORM Entities<br/>Order, Product, Payment"]
    end
    
    AdminResolver --> OrderService
    ShopResolver --> OrderService
    OrderService --> PaymentService
    OrderService --> FulfillmentService
    OrderService --> OrderCalculator
    OrderService --> OrderStateMachine
    OrderService --> OrderModifier
    OrderService --> ShippingCalculator
    OrderService --> Connection
    ProductService --> Connection
    PaymentService --> Connection
    Connection --> Entities
```
**Sources**: [packages/core/src/service/services/order.service.ts:141-160](), [packages/core/src/api/resolvers/admin/order.resolver.ts:1-50](), [packages/core/src/api/resolvers/shop/shop-order.resolver.ts:1-63]()

---

## OrderService

The `OrderService` manages the complete order lifecycle. It utilizes `OrderModifier` for line-item changes and `OrderCalculator` for price updates.

### Core Order Operations

| Method | Parameters | Return Type | Description |
|--------|------------|-------------|-------------|
| `findAll` | `ctx`, `options?`, `relations?` | `Promise<PaginatedList<Order>>` | Lists orders with filtering, sorting, and pagination [packages/core/src/service/services/order.service.ts:183-204](). |
| `findOne` | `ctx`, `orderId`, `relations?` | `Promise<Order \| undefined>` | Retrieves a single order by ID with specified relations [packages/core/src/service/services/order.service.ts:206-218](). |
| `findOneByCode` | `ctx`, `orderCode`, `relations?` | `Promise<Order \| undefined>` | Retrieves order by unique code [packages/core/src/service/services/order.service.ts:220-234](). |
| `create` | `ctx`, `userId?` | `Promise<Order>` | Creates new empty order, optionally associated with user [packages/core/src/service/services/order.service.ts:427-448](). |

### Order Line Management

Order line modifications are primarily delegated to the `OrderModifier` helper to manage complexity [packages/core/src/service/helpers/order-modifier/order-modifier.ts:76-80]().

"Natural Language to Code Entity Space: Item Management"
```mermaid
graph LR
    subgraph "Adding Items"
        addItemToOrder["addItemToOrder()<br/>order.service.ts"]
        addItemsToOrder["addItemsToOrder()<br/>order.service.ts"]
    end
    
    subgraph "Logic Delegation"
        OrderModifier["OrderModifier<br/>order-modifier.ts"]
        constrainStock["constrainQuantityToSaleable()"]
        getExistingLine["getExistingOrderLine()"]
    end
    
    subgraph "Calculation"
        OrderCalculator["OrderCalculator<br/>order-calculator.ts"]
        applyAdjustments["applyPriceAdjustments()"]
    end
    
    addItemToOrder --> OrderModifier
    addItemsToOrder --> OrderModifier
    OrderModifier --> constrainStock
    OrderModifier --> getExistingLine
    OrderModifier --> applyAdjustments
    applyAdjustments --> OrderCalculator
```

| Method | Parameters | Return Type | Description |
|--------|------------|-------------|-------------|
| `addItemToOrder` | `ctx`, `orderId`, `variantId`, `qty`, `customFields?` | `Promise<ErrorResultUnion<Order>>` | Adds item to order or increments existing line [packages/core/src/service/services/order.service.ts:566-614](). |
| `adjustOrderLine` | `ctx`, `orderId`, `orderLineId`, `qty`, `customFields?` | `Promise<ErrorResultUnion<Order>>` | Adjusts quantity/custom fields of order line [packages/core/src/service/services/order.service.ts:664-706](). |
| `removeItemFromOrder` | `ctx`, `orderId`, `orderLineId` | `Promise<ErrorResultUnion<Order>>` | Removes order line from order [packages/core/src/service/services/order.service.ts:762-793](). |

**Sources**: [packages/core/src/service/services/order.service.ts:566-854](), [packages/core/src/service/helpers/order-modifier/order-modifier.ts:116-150]()

---

## Product & Catalog Services

### ProductService
Manages high-level product data and channel assignments.

| Method | Parameters | Return Type | Description |
|--------|------------|-------------|-------------|
| `findAll` | `ctx`, `options?` | `Promise<PaginatedList<Translated<Product>>>` | Lists products with facet and SKU filtering [packages/core/src/service/services/product.service.ts:75-125](). |
| `findOne` | `ctx`, `productId` | `Promise<Translated<Product> \| undefined>` | Retrieves single product by ID [packages/core/src/service/services/product.service.ts:127-148](). |
| `create` | `ctx`, `input` | `Promise<Translated<Product>>` | Creates product and handles asset/facet relations [packages/core/src/service/services/product.service.ts:200-240](). |

**Sources**: [packages/core/src/service/services/product.service.ts:57-240]()

### ProductVariantService
Handles pricing, stock levels, and variant-specific data.

| Method | Parameters | Return Type | Description |
|--------|------------|-------------|-------------|
| `getSaleableStockLevel` | `ctx`, `variant` | `Promise<number>` | Returns available units (StockOnHand - Allocated) [packages/core/src/service/services/product-variant.service.ts:321-344](). |
| `createOrUpdateProductVariantPrice` | `ctx`, `variantId`, `price`, `channelId` | `Promise<ProductVariantPrice>` | Updates price for a specific channel/currency [packages/core/src/service/services/product-variant.service.ts:571-610](). |

**Sources**: [packages/core/src/service/services/product-variant.service.ts:72-160](), [packages/core/src/service/services/product-variant.service.ts:571-610]()

---

## CollectionService

The `CollectionService` implements a hierarchical tree structure for products and uses a background job queue for filtering [packages/core/src/service/services/collection.service.ts:79-81]().

### Dynamic Filtering Architecture
Collections use `ConfigurableOperation` filters (e.g., `facetValueCollectionFilter`) to automatically assign variants.

```mermaid
stateDiagram-v2
    [*] --> ProductUpdate: Product/Variant Change Event
    ProductUpdate --> TriggerJob: triggerApplyFiltersJob()
    TriggerJob --> JobQueue: apply-collection-filters
    JobQueue --> ProcessCollection: process()
    ProcessCollection --> ApplyFilters: applyCollectionFiltersInternal()
    ApplyFilters --> DatabaseUpdate: Bulk Update Collection-Variant Links
    DatabaseUpdate --> [*]
```

| Method | Parameters | Return Type | Description |
|--------|------------|-------------|-------------|
| `getBreadcrumbs` | `ctx`, `collection` | `Promise<Breadcrumb[]>` | Returns path from root to collection [packages/core/src/service/services/collection.service.ts:431-444](). |
| `move` | `ctx`, `input` | `Promise<Translated<Collection>>` | Re-parents a collection in the tree [packages/core/src/service/services/collection.service.ts:574-614](). |

**Sources**: [packages/core/src/service/services/collection.service.ts:104-150](), [packages/core/src/service/services/collection.service.ts:431-444](), [packages/core/src/service/services/collection.service.ts:574-614]()

---

## Customer & Asset Services

### CustomerService
Manages customer profiles, addresses, and user account associations.

| Method | Parameters | Return Type | Description |
|--------|------------|-------------|-------------|
| `findOneByUserId` | `ctx`, `userId` | `Promise<Customer \| undefined>` | Finds customer linked to a User entity [packages/core/src/service/services/customer.service.ts:141-153](). |
| `findAddressesByCustomerId` | `ctx`, `customerId` | `Promise<Address[]>` | Retrieves all addresses for a customer [packages/core/src/service/services/customer.service.ts:159-166](). |

**Sources**: [packages/core/src/service/services/customer.service.ts:82-166]()

### AssetService
Handles file uploads, image resizing (via Sharp), and asset storage.

| Method | Parameters | Return Type | Description |
|--------|------------|-------------|-------------|
| `findAll` | `ctx`, `options?` | `Promise<PaginatedList<Translated<Asset>>>` | Lists assets with tag filtering [packages/core/src/service/services/asset.service.ts:131-164](). |
| `getFeaturedAsset` | `ctx`, `entity` | `Promise<Asset \| undefined>` | Resolves the featured asset for an entity [packages/core/src/service/services/asset.service.ts:166-189](). |

**Sources**: [packages/core/src/service/services/asset.service.ts:95-189]()

---

# Page: GraphQL Schema Reference

# GraphQL Schema Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/admin-ui/src/lib/core/src/common/generated-types.ts](packages/admin-ui/src/lib/core/src/common/generated-types.ts)
- [packages/common/src/generated-shop-types.ts](packages/common/src/generated-shop-types.ts)
- [packages/common/src/generated-types.ts](packages/common/src/generated-types.ts)
- [packages/core/e2e/graphql/generated-e2e-admin-types.ts](packages/core/e2e/graphql/generated-e2e-admin-types.ts)
- [schema-admin.json](schema-admin.json)
- [schema-shop.json](schema-shop.json)

</details>



This document provides a comprehensive reference for Vendure's GraphQL API schemas. It covers the structure, types, operations, and patterns used in both the Admin API and Shop API. This reference is generated from the GraphQL schema definitions and serves as a technical guide for developers building integrations or extending Vendure's APIs.

For information about how to extend these schemas with plugins, see [Plugin Extension Points](#5.2). For details on the schema generation process, see [Schema Generation](#3.1).

---

## Schema Architecture Overview

Vendure exposes two distinct GraphQL APIs with separate schemas that share common foundational types but differ in their operations and access patterns.

### Dual API Structure

"Dual API Architecture"
```mermaid
graph TB
    subgraph "GraphQL APIs"
        AdminAPI["Admin API<br/>(Port 3000/admin-api)"]
        ShopAPI["Shop API<br/>(Port 3000/shop-api)"]
    end
    
    subgraph "Schema Sources"
        AdminSchema["admin-api/*.graphql<br/>~200 operations"]
        ShopSchema["shop-api/*.graphql<br/>~50 operations"]
        CommonTypes["Common Base Types<br/>Node, PaginatedList, etc."]
    end
    
    subgraph "Generated TypeScript Types"
        AdminTypes["generated-types.ts<br/>Admin API types"]
        ShopTypes["generated-shop-types.ts<br/>Shop API types"]
    end
    
    subgraph "Schema Transformation"
        Pipeline["13-Step Pipeline<br/>1. Plugin Extensions<br/>2. List Options<br/>3-7. Custom Fields<br/>8. Auth Types<br/>9. Error Codes<br/>10-13. Config/Permissions"]
    end
    
    AdminSchema --> Pipeline
    ShopSchema --> Pipeline
    CommonTypes --> Pipeline
    
    Pipeline --> AdminAPI
    Pipeline --> ShopAPI
    
    AdminAPI --> AdminTypes
    ShopAPI --> ShopTypes
    
    AdminTypes --> Consumers["Clients & Integrations"]
    ShopTypes --> Consumers
```

**Sources:** 
- [packages/common/src/generated-types.ts:1-50]()
- [packages/common/src/generated-shop-types.ts:1-50]()
- [schema-admin.json:1-10]()
- [schema-shop.json:1-10]()

### API Comparison

| Aspect | Admin API | Shop API |
|--------|-----------|----------|
| **Purpose** | Full CRUD operations for managing the store | Customer-facing read operations and order placement |
| **Authentication** | Administrator credentials required | Optional customer authentication |
| **Operations** | ~200 queries and mutations | ~50 queries and mutations |
| **Access Control** | Permission-based via `@Allow` decorators | Automatic filtering (enabled items, public collections) |
| **Data Visibility** | All entities including drafts, disabled items | Only enabled, public entities |
| **Primary Use Case** | Admin UI, management tools, integrations | Storefronts, mobile apps, customer portals |

**Sources:**
- [schema-admin.json:1-100]()
- [schema-shop.json:1-100]()

---

## Core Scalar Types

Vendure defines custom scalar types in addition to standard GraphQL scalars to represent domain-specific values.

### Scalar Type Reference

"Scalar Mapping Architecture"
```mermaid
graph LR
    subgraph "Standard GraphQL Scalars"
        ID["ID<br/>string or number"]
        String["String<br/>UTF-8 text"]
        Boolean["Boolean<br/>true/false"]
        Int["Int<br/>32-bit integer"]
        Float["Float<br/>double-precision"]
    end
    
    subgraph "Vendure Custom Scalars"
        DateTime["DateTime<br/>ISO 8601 string<br/>any"]
        JSON["JSON<br/>Arbitrary JSON data<br/>any"]
        Money["Money<br/>IEEE 754 double<br/>in minor units"]
        Upload["Upload<br/>File upload<br/>multipart/form-data"]
    end
    
    subgraph "TypeScript Mappings"
        TSTypes["Scalars interface<br/>Input/Output mappings"]
    end
    
    DateTime --> TSTypes
    JSON --> TSTypes
    Money --> TSTypes
    Upload --> TSTypes
```

**Scalar Definitions:**

| Scalar | TypeScript Type | Description | Example |
|--------|----------------|-------------|---------|
| `ID` | `string \| number` | Unique identifier, accepts string or number input | `"1"`, `42` |
| `String` | `string` | UTF-8 character sequences | `"Product Name"` |
| `Boolean` | `boolean` | True or false value | `true`, `false` |
| `Int` | `number` | 32-bit signed integer | `42`, `-10` |
| `Float` | `number` | Double-precision floating point | `3.14`, `99.99` |
| `DateTime` | `any` | RFC 3339 date-time string at UTC | `"2007-12-03T10:15:30Z"` |
| `JSON` | `any` | ECMA-404 JSON values | `{"key": "value"}` |
| `Money` | `number` | IEEE 754 monetary values in minor units (cents) | `1999` (= $19.99) |
| `Upload` | `any` | File upload via multipart/form-data | Binary file data |

**Sources:**
- [packages/core/e2e/graphql/generated-e2e-admin-types.ts:13-23]()
- [packages/common/src/generated-types.ts:10-20]()
- [packages/admin-ui/src/lib/core/src/common/generated-types.ts:11-21]()

---

## Core Entity Types

Vendure's GraphQL schema is built around core domain entities that represent the e-commerce system's data model.

### Entity Type Hierarchy

"Entity Relationship Diagram"
```mermaid
graph TB
    Node["Node Interface<br/>{id: ID!}"]
    
    Node --> Product["Product<br/>Catalog item with variants"]
    Node --> ProductVariant["ProductVariant<br/>Purchasable SKU"]
    Node --> Order["Order<br/>Customer purchase"]
    Node --> Customer["Customer<br/>Registered user"]
    Node --> Collection["Collection<br/>Grouped products"]
    Node --> Asset["Asset<br/>Media files"]
    Node --> Channel["Channel<br/>Sales channel"]
    Node --> Administrator["Administrator<br/>Admin user"]
    Node --> Country["Country<br/>Geographic region"]
    Node --> FacetValue["FacetValue<br/>Product attributes"]
    
    Product --> ProductVariant
    Product --> Collection
    Product --> Asset
    
    Order --> OrderLine["OrderLine<br/>Line items"]
    Order --> Customer
    Order --> Payment["Payment<br/>Payment records"]
    Order --> Fulfillment["Fulfillment<br/>Shipping records"]
    
    ProductVariant --> StockLevel["StockLevel<br/>Inventory tracking"]
```

**Sources:**
- [packages/common/src/generated-types.ts:48-74]()
- [packages/common/src/generated-types.ts:87-104]()
- [packages/core/e2e/graphql/generated-e2e-admin-types.ts:58-74]()

### Key Entity Properties

#### Address Type
Commonly used in both Admin and Shop APIs for Customers and Orders.
```typescript
export type Address = Node & {
  city?: Maybe<Scalars['String']['output']>;
  company?: Maybe<Scalars['String']['output']>;
  country: Country;
  createdAt: Scalars['DateTime']['output'];
  customFields?: Maybe<Scalars['JSON']['output']>;
  defaultBillingAddress?: Maybe<Scalars['Boolean']['output']>;
  defaultShippingAddress?: Maybe<Scalars['Boolean']['output']>;
  fullName?: Maybe<Scalars['String']['output']>;
  id: Scalars['ID']['output'];
  phoneNumber?: Maybe<Scalars['String']['output']>;
  postalCode?: Maybe<Scalars['String']['output']>;
  province?: Maybe<Scalars['String']['output']>;
  streetLine1: Scalars['String']['output'];
  streetLine2?: Maybe<Scalars['String']['output']>;
  updatedAt: Scalars['DateTime']['output'];
};
```
**Sources:** [packages/common/src/generated-types.ts:48-65]()

#### Administrator Type
Core entity for Admin API access management.
```typescript
export type Administrator = Node & {
  createdAt: Scalars['DateTime']['output'];
  customFields?: Maybe<Scalars['JSON']['output']>;
  emailAddress: Scalars['String']['output'];
  firstName: Scalars['String']['output'];
  id: Scalars['ID']['output'];
  lastName: Scalars['String']['output'];
  updatedAt: Scalars['DateTime']['output'];
  user: User;
};
```
**Sources:** [packages/common/src/generated-types.ts:87-97]()

---

## Query Operations

Both APIs expose query operations for retrieving data, with different levels of access and filtering.

### Admin API Queries

"Admin Query Root Structure"
```mermaid
graph TB
    subgraph "Admin Query Root"
        Query["Query"]
    end
    
    subgraph "Entity Queries"
        Products["products(options)"]
        Product["product(id/slug)"]
        Orders["orders(options)"]
        Order["order(id)"]
        Customers["customers(options)"]
        Customer["customer(id)"]
        Collections["collections(options)"]
        Collection["collection(id/slug)"]
    end
    
    subgraph "Search & Filter"
        Search["search(input)"]
        Preview["previewCollectionVariants"]
    end
    
    subgraph "Configuration Queries"
        Channels["channels"]
        ActiveChannel["activeChannel"]
        Countries["countries"]
        Asset["asset(id)"]
    end
    
    subgraph "System Queries"
        Me["me"]
        ActiveAdmin["activeAdministrator"]
        Administrators["administrators(options)"]
    end
    
    Query --> Products
    Query --> Orders
    Query --> Customers
    Query --> Collections
    Query --> Search
    Query --> ActiveAdmin
```

**Sources:** [schema-admin.json:1-100]()

### Shop API Queries

"Shop Query Root Structure"
```mermaid
graph TB
    subgraph "Shop Query Root"
        Query["Query"]
    end
    
    subgraph "Catalog Queries"
        Products["products(options)"]
        Product["product(id/slug)"]
        Collections["collections(options)"]
        Collection["collection(id/slug)"]
        Search["search(input)"]
    end
    
    subgraph "Order Queries"
        ActiveOrder["activeOrder"]
        Order["order(id)"]
        OrderByCode["orderByCode(code)"]
        EligibleShipping["eligibleShippingMethods"]
        EligiblePayment["eligiblePaymentMethods"]
        NextStates["nextOrderStates"]
    end
    
    subgraph "Customer Queries"
        ActiveCustomer["activeCustomer"]
        Me["me"]
    end
    
    subgraph "Configuration"
        ActiveChannel["activeChannel"]
        AvailableCountries["availableCountries"]
    end
    
    Query --> Products
    Query --> Collections
    Query --> Search
    Query --> ActiveOrder
    Query --> Order
    Query --> ActiveCustomer
    Query --> ActiveChannel
```

**Sources:** [schema-shop.json:1-50]()

### Query Options Pattern

All list queries support a common options pattern for pagination, filtering, and sorting:

```typescript
export type AdministratorListOptions = {
  /** Allows the results to be filtered */
  filter?: InputMaybe<AdministratorFilterParameter>;
  /** Combined with a logical AND or OR operation. Defaults to AND. */
  filterOperator?: InputMaybe<LogicalOperator>;
  /** Skips the first n results, for use in pagination */
  skip?: InputMaybe<Scalars['Int']['input']>;
  /** Specifies which properties to sort the results by */
  sort?: InputMaybe<AdministratorSortParameter>;
  /** Takes n results, for use in pagination */
  take?: InputMaybe<Scalars['Int']['input']>;
};
```

**Sources:** [packages/common/src/generated-types.ts:116-127]()

---

## Common Patterns

### Pagination Pattern

All list queries return a `PaginatedList` interface with consistent structure:

```typescript
export type AdministratorList = PaginatedList & {
  items: Array<Administrator>;
  totalItems: Scalars['Int']['output'];
};
```

**Sources:** [packages/common/src/generated-types.ts:110-114]()

### Filtering Pattern

Vendure provides comprehensive filtering operators for different field types. Example for Administrator:

```typescript
export type AdministratorFilterParameter = {
  _and?: InputMaybe<Array<AdministratorFilterParameter>>;
  _or?: InputMaybe<Array<AdministratorFilterParameter>>;
  createdAt?: InputMaybe<DateOperators>;
  emailAddress?: InputMaybe<StringOperators>;
  firstName?: InputMaybe<StringOperators>;
  id?: InputMaybe<IdOperators>;
  lastName?: InputMaybe<StringOperators>;
  updatedAt?: InputMaybe<DateOperators>;
};
```

**Sources:** [packages/common/src/generated-types.ts:99-108]()

### Error Handling Pattern

Vendure uses union types for operation results to handle both success and error cases type-safely.

"Error Union Pattern"
```mermaid
graph TB
    subgraph "Result Union Pattern"
        Operation["Mutation Operation"]
        Result["Result Union Type"]
        Success["Success Type<br/>(e.g., Order)"]
        Error1["Error Type 1<br/>(e.g., CouponCodeExpiredError)"]
        Error2["Error Type 2<br/>(e.g., CouponCodeInvalidError)"]
    end
    
    Operation --> Result
    Result --> Success
    Result --> Error1
    Result --> Error2
```

**Example Union Types:**
```typescript
export type ApplyCouponCodeResult =
    | CouponCodeExpiredError
    | CouponCodeInvalidError
    | CouponCodeLimitError
    | Order;

export type AddFulfillmentToOrderResult = 
    | CreateFulfillmentError 
    | EmptyOrderLineSelectionError 
    | Fulfillment 
    | FulfillmentStateTransitionError 
    | InsufficientStockOnHandError 
    | InvalidFulfillmentHandlerError 
    | ItemsAlreadyFulfilledError;
```

**Sources:**
- [packages/common/src/generated-shop-types.ts:81-85]()
- [packages/common/src/generated-types.ts:22-22]()

---

## Mutation Operations

Mutations modify data and follow consistent naming patterns: `create*`, `update*`, `delete*`, `add*`, `remove*`.

### Input Type Patterns

#### Create vs Update Input Pattern
Vendure follows a consistent pattern for inputs. Create inputs typically require mandatory fields, while update inputs require an ID and allow partial updates.

```typescript
export type AddItemInput = {
  productVariantId: Scalars['ID']['input'];
  quantity: Scalars['Int']['input'];
};

export type AddNoteToCustomerInput = {
  id: Scalars['ID']['input'];
  isPublic: Scalars['Boolean']['input'];
  note: Scalars['String']['input'];
};
```

**Sources:**
- [packages/common/src/generated-types.ts:24-27]()
- [packages/common/src/generated-types.ts:37-41]()

---

## Type Generation Workflow

The TypeScript types used by clients are automatically generated from the GraphQL schemas using `@graphql-codegen`:

"Type Generation Pipeline"
```mermaid
graph LR
    AdminSchema["admin-api/*.graphql"] --> CodeGen["@graphql-codegen"]
    ShopSchema["shop-api/*.graphql"] --> CodeGen
    
    CodeGen --> AdminTypes["generated-types.ts<br/>Admin API types"]
    CodeGen --> ShopTypes["generated-shop-types.ts<br/>Shop API types"]
    CodeGen --> E2ETypes["e2e/generated-e2e-admin-types.ts<br/>Test types"]
    
    AdminTypes --> Consumers["TypeScript Clients"]
    ShopTypes --> Consumers
```

**Generated Files:**
- `packages/common/src/generated-types.ts` - Main Admin API types.
- `packages/common/src/generated-shop-types.ts` - Main Shop API types.
- `packages/admin-ui/src/lib/core/src/common/generated-types.ts` - Admin UI specific types.
- `packages/core/e2e/graphql/generated-e2e-admin-types.ts` - Types for E2E testing.

**Sources:**
- [packages/common/src/generated-types.ts:1-10]()
- [packages/common/src/generated-shop-types.ts:1-10]()
- [packages/admin-ui/src/lib/core/src/common/generated-types.ts:1-10]()
- [packages/core/e2e/graphql/generated-e2e-admin-types.ts:1-10]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [packages/admin-ui/i18n-coverage.json](packages/admin-ui/i18n-coverage.json)
- [packages/admin-ui/src/lib/core/src/common/generated-types.ts](packages/admin-ui/src/lib/core/src/common/generated-types.ts)
- [packages/admin-ui/src/lib/static/i18n-messages/cs.json](packages/admin-ui/src/lib/static/i18n-messages/cs.json)
- [packages/admin-ui/src/lib/static/i18n-messages/de.json](packages/admin-ui/src/lib/static/i18n-messages/de.json)
- [packages/admin-ui/src/lib/static/i18n-messages/en.json](packages/admin-ui/src/lib/static/i18n-messages/en.json)
- [packages/admin-ui/src/lib/static/i18n-messages/es.json](packages/admin-ui/src/lib/static/i18n-messages/es.json)
- [packages/admin-ui/src/lib/static/i18n-messages/fr.json](packages/admin-ui/src/lib/static/i18n-messages/fr.json)
- [packages/admin-ui/src/lib/static/i18n-messages/pl.json](packages/admin-ui/src/lib/static/i18n-messages/pl.json)
- [packages/admin-ui/src/lib/static/i18n-messages/pt_BR.json](packages/admin-ui/src/lib/static/i18n-messages/pt_BR.json)
- [packages/admin-ui/src/lib/static/i18n-messages/ru.json](packages/admin-ui/src/lib/static/i18n-messages/ru.json)
- [packages/admin-ui/src/lib/static/i18n-messages/uk.json](packages/admin-ui/src/lib/static/i18n-messages/uk.json)
- [packages/admin-ui/src/lib/static/i18n-messages/zh_Hans.json](packages/admin-ui/src/lib/static/i18n-messages/zh_Hans.json)
- [packages/admin-ui/src/lib/static/i18n-messages/zh_Hant.json](packages/admin-ui/src/lib/static/i18n-messages/zh_Hant.json)
- [packages/common/src/generated-shop-types.ts](packages/common/src/generated-shop-types.ts)
- [packages/common/src/generated-types.ts](packages/common/src/generated-types.ts)
- [packages/core/e2e/fixtures/test-payment-methods.ts](packages/core/e2e/fixtures/test-payment-methods.ts)
- [packages/core/e2e/graphql/generated-e2e-admin-types.ts](packages/core/e2e/graphql/generated-e2e-admin-types.ts)
- [packages/core/e2e/graphql/shop-definitions.ts](packages/core/e2e/graphql/shop-definitions.ts)
- [packages/core/e2e/order-modification.e2e-spec.ts](packages/core/e2e/order-modification.e2e-spec.ts)
- [packages/core/e2e/order.e2e-spec.ts](packages/core/e2e/order.e2e-spec.ts)
- [packages/core/e2e/shop-order.e2e-spec.ts](packages/core/e2e/shop-order.e2e-spec.ts)
- [packages/core/e2e/stock-control.e2e-spec.ts](packages/core/e2e/stock-control.e2e-spec.ts)
- [packages/core/src/api/resolvers/admin/order.resolver.ts](packages/core/src/api/resolvers/admin/order.resolver.ts)
- [packages/core/src/api/resolvers/shop/shop-order.resolver.ts](packages/core/src/api/resolvers/shop/shop-order.resolver.ts)
- [packages/core/src/api/schema/admin-api/order.api.graphql](packages/core/src/api/schema/admin-api/order.api.graphql)
- [packages/core/src/app.module.ts](packages/core/src/app.module.ts)
- [packages/core/src/bootstrap.ts](packages/core/src/bootstrap.ts)
- [packages/core/src/common/types/injectable-strategy.ts](packages/core/src/common/types/injectable-strategy.ts)
- [packages/core/src/config/config.module.ts](packages/core/src/config/config.module.ts)
- [packages/core/src/config/config.service.mock.ts](packages/core/src/config/config.service.mock.ts)
- [packages/core/src/config/config.service.ts](packages/core/src/config/config.service.ts)
- [packages/core/src/config/default-config.ts](packages/core/src/config/default-config.ts)
- [packages/core/src/config/index.ts](packages/core/src/config/index.ts)
- [packages/core/src/config/payment/dummy-payment-method-handler.ts](packages/core/src/config/payment/dummy-payment-method-handler.ts)
- [packages/core/src/config/payment/example-payment-method-handler.ts](packages/core/src/config/payment/example-payment-method-handler.ts)
- [packages/core/src/config/payment/payment-method-eligibility-checker.ts](packages/core/src/config/payment/payment-method-eligibility-checker.ts)
- [packages/core/src/config/payment/payment-method-handler.ts](packages/core/src/config/payment/payment-method-handler.ts)
- [packages/core/src/config/tax/default-order-tax-calculation-strategy.ts](packages/core/src/config/tax/default-order-tax-calculation-strategy.ts)
- [packages/core/src/config/tax/order-level-tax-calculation-strategy.ts](packages/core/src/config/tax/order-level-tax-calculation-strategy.ts)
- [packages/core/src/config/tax/order-tax-calculation-strategy.spec.ts](packages/core/src/config/tax/order-tax-calculation-strategy.spec.ts)
- [packages/core/src/config/tax/order-tax-calculation-strategy.ts](packages/core/src/config/tax/order-tax-calculation-strategy.ts)
- [packages/core/src/config/vendure-config.ts](packages/core/src/config/vendure-config.ts)
- [packages/core/src/entity/custom-entity-fields.ts](packages/core/src/entity/custom-entity-fields.ts)
- [packages/core/src/service/helpers/order-modifier/order-modifier.ts](packages/core/src/service/helpers/order-modifier/order-modifier.ts)
- [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts](packages/core/src/service/helpers/order-state-machine/order-state-machine.ts)
- [packages/core/src/service/helpers/order-state-machine/order-state.ts](packages/core/src/service/helpers/order-state-machine/order-state.ts)
- [packages/core/src/service/helpers/utils/order-utils.spec.ts](packages/core/src/service/helpers/utils/order-utils.spec.ts)
- [packages/core/src/service/helpers/utils/order-utils.ts](packages/core/src/service/helpers/utils/order-utils.ts)
- [packages/core/src/service/services/fulfillment.service.ts](packages/core/src/service/services/fulfillment.service.ts)
- [packages/core/src/service/services/order.service.ts](packages/core/src/service/services/order.service.ts)
- [packages/core/src/service/services/payment.service.ts](packages/core/src/service/services/payment.service.ts)
- [packages/core/src/service/services/stock-movement.service.ts](packages/core/src/service/services/stock-movement.service.ts)
- [schema-admin.json](schema-admin.json)
- [schema-shop.json](schema-shop.json)

</details>



This glossary defines codebase-specific terms, jargon, and architectural patterns used within the Vendure monorepo. It serves as a technical reference for onboarding engineers to map domain concepts to specific code entities.

## E-commerce Domain Concepts

### Order
The central entity representing a customer's purchase. An `Order` transitions through various states (e.g., `Created`, `AddingItems`, `ArrangingPayment`) managed by the `OrderStateMachine`.
*   **Code Pointer:** `Order` entity defined in [packages/core/src/entity/order/order.entity.ts]().
*   **Logic:** Managed primarily via `OrderService` [packages/core/src/service/services/order.service.ts:143-143]().

### Product & ProductVariant
A `Product` is a high-level grouping (e.g., "T-Shirt"), while a `ProductVariant` represents a specific purchasable SKU with distinct attributes like size or color.
*   **Code Pointer:** `Product` in [packages/core/src/entity/product/product.entity.ts]() and `ProductVariant` in [packages/core/src/entity/product-variant/product-variant.entity.ts]().

### Channel
A mechanism for multi-tenancy. Each `Channel` has its own configuration, such as currency, language, and available products.
*   **Code Pointer:** `Channel` entity in [packages/core/src/entity/channel/channel.entity.ts]().
*   **Usage:** Used in `RequestContext` to filter data visibility [packages/core/src/api/common/request-context.ts]().

---

## Vendure-Specific Patterns

### RequestContext
An object created for every incoming request (GraphQL or REST) that carries essential metadata like the current `Channel`, `LanguageCode`, `Session`, and `User`.
*   **Code Pointer:** `RequestContext` class in [packages/core/src/api/common/request-context.ts]().
*   **Implementation:** Services almost always require a `RequestContext` as the first argument to ensure data isolation and localization [packages/core/src/service/services/order.service.ts:154-154]().

### ConfigurableOperation
A pattern used for plugins or features that require user-defined logic and parameters (e.g., Promotion Conditions, Shipping Calculators).
*   **Code Pointer:** `ConfigurableOperationDefinition` in [packages/common/src/generated-types.ts:1255-1255]().
*   **Examples:** `PromotionCondition` [packages/core/src/config/promotion/promotion-condition.ts]() and `ShippingCalculator` [packages/core/src/config/shipping-method/shipping-calculator.ts]().

### Custom Fields
A system allowing developers to add dynamic properties to core entities without modifying the core database schema.
*   **Code Pointer:** Configured in `VendureConfig` under `customFields` [packages/core/src/config/vendure-config.ts:31-31]().
*   **Registration:** Handled during bootstrap by `registerCustomEntityFields` [packages/core/src/bootstrap.ts:20-20]().

---

## Technical Terminology

### Strategy Pattern
Vendure heavily uses the Strategy pattern to allow developers to override default behaviors (e.g., how IDs are generated, how taxes are calculated).
*   **Base Interface:** `InjectableStrategy` [packages/core/src/common/types/injectable-strategy.ts]().
*   **Common Strategies:** `TaxZoneStrategy` [packages/core/src/config/tax/tax-zone-strategy.ts](), `AssetStorageStrategy` [packages/core/src/config/asset-storage-strategy/asset-storage-strategy.ts]().

### Job Queue
An asynchronous processing system for long-running tasks like search index updates or email sending.
*   **Code Pointer:** `JobQueueService` [packages/core/src/job-queue/job-queue.service.ts]().
*   **Strategy:** Default implementation often uses `BullMQ` or an in-memory buffer [packages/core/src/config/vendure-config.ts:39-39]().

### Event Bus
A pub/sub system for decoupling logic within the core and plugins.
*   **Code Pointer:** `EventBus` class in [packages/core/src/event-bus/event-bus.ts]().
*   **Events:** `OrderStateTransitionEvent` [packages/core/src/event-bus/events/order-state-transition-event.ts](), `ProductEvent`, etc.

---

## Architectural Diagrams

### Mapping Natural Language to Code Entities
The following diagram bridges e-commerce terminology to the specific TypeScript classes and services found in the Vendure codebase.

**Domain-to-Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Storefront/Shop"]
        B["Back Office"]
        C["Product Options"]
        D["Inventory"]
    end

    subgraph "Code Entity Space"
        A -->|"Shop API"| SA["ShopResolver"]
        B -->|"Admin API"| AA["AdminResolver"]
        C -->|"Variants"| PV["ProductVariantService"]
        D -->|"Stock Control"| SLS["StockLevelService"]
    end

    SA --- [packages/core/src/api/resolvers/shop/shop-order.resolver.ts]
    AA --- [packages/core/src/api/resolvers/admin/order.resolver.ts]
    PV --- [packages/core/src/service/services/product-variant.service.ts]
    SLS --- [packages/core/src/service/services/stock-level.service.ts]
```
**Sources:** [packages/core/src/api/resolvers/shop/shop-order.resolver.ts](), [packages/core/src/api/resolvers/admin/order.resolver.ts](), [packages/core/src/service/services/order.service.ts:131-133]().

### Order Lifecycle Data Flow
This diagram illustrates how a conceptual "Checkout" process flows through the technical components of the system.

**Order Processing Flow**
```mermaid
sequenceDiagram
    participant C as "Customer (Shop API)"
    participant OS as "OrderService"
    participant OSM as "OrderStateMachine"
    participant PS as "PaymentService"
    participant EB as "EventBus"

    C->>OS: "addItemToOrder()"
    OS->>OSM: "transitionToState('AddingItems')"
    C->>OS: "addPaymentToOrder()"
    OS->>PS: "createPayment()"
    PS-->>OS: "PaymentSettled"
    OS->>OSM: "transitionToState('PaymentSettled')"
    OS->>EB: "publish(OrderStateTransitionEvent)"
```
**Sources:** [packages/core/src/service/services/order.service.ts:152-155](), [packages/core/src/service/helpers/order-state-machine/order-state-machine.ts](), [packages/core/src/service/services/payment.service.ts](), [packages/core/src/event-bus/events/order-state-transition-event.ts]().

---

## Abbreviations Table

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **SKU** | Stock Keeping Unit | Represented by `ProductVariant.sku` [packages/core/src/entity/product-variant/product-variant.entity.ts](). |
| **I18n** | Internationalization | Managed via `TranslatorService` and translation entities [packages/core/src/service/helpers/translator/translator.service.ts](). |
| **E2E** | End-to-End | Integration tests located in `packages/core/e2e/` [packages/core/e2e/order.e2e-spec.ts](). |
| **DTO** | Data Transfer Object | GraphQL input types defined in `generated-types.ts` [packages/common/src/generated-types.ts](). |
| **CRUD** | Create, Read, Update, Delete | Standard operations handled by `ListQueryBuilder` and `TransactionalConnection` [packages/core/src/connection/transactional-connection.ts](). |

**Sources:** [packages/core/src/service/helpers/translator/translator.service.ts](), [packages/core/src/connection/transactional-connection.ts](), [packages/common/src/generated-types.ts]().