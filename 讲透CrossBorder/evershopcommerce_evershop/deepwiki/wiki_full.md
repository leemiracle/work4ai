# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/images/banner.png](.github/images/banner.png)
- [.github/images/evershop-demo-back.png](.github/images/evershop-demo-back.png)
- [.github/images/evershop-demo-front.png](.github/images/evershop-demo-front.png)
- [.github/images/logo-green.png](.github/images/logo-green.png)
- [.github/images/sponsors/bountyhub.png](.github/images/sponsors/bountyhub.png)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/create-evershop-app/README.md](packages/create-evershop-app/README.md)
- [packages/create-evershop-app/createEverShopApp.js](packages/create-evershop-app/createEverShopApp.js)
- [packages/create-evershop-app/package.json](packages/create-evershop-app/package.json)
- [packages/evershop/package.json](packages/evershop/package.json)
- [packages/evershop/src/modules/auth/migration/Version-1.0.1.js](packages/evershop/src/modules/auth/migration/Version-1.0.1.js)

</details>



## Purpose and Scope

This document provides a high-level introduction to the Evershop e-commerce platform. It covers the platform's purpose, architecture philosophy, technology stack, and system organization. For detailed information about specific subsystems, refer to the following pages:

- For installation and setup instructions, see [Getting Started](#1.2)
- For detailed architecture patterns, see [Architecture](#2)
- For information about individual modules, see [Core Modules](#4)
- For building and extending the platform, see [Extension System](#6)

**Sources:** [README.md:1-108](), [packages/evershop/package.json:1-247](), [package.json:1-60]()

## What is Evershop

Evershop is an open-source, TypeScript-first e-commerce platform built on Node.js, React, PostgreSQL, and GraphQL. It provides a complete commerce foundation for developers to build custom shopping experiences. The platform is distributed under the GNU GPL 3.0 license and currently at version 2.1.0.

The project is organized as a monorepo containing:
- **Core platform** (`@evershop/evershop`) - The main e-commerce engine
- **Scaffolding tool** (`create-evershop-app`) - CLI for project initialization
- **Database utilities** (`@evershop/postgres-query-builder`) - Custom query builder
- **Extensions** - Modular add-ons (payment gateways, storage providers, email services)
- **Themes** - Frontend presentation layers

```mermaid
graph TB
    subgraph "Evershop Platform v2.1.0"
        CORE["@evershop/evershop<br/>(Core Platform)"]
        CREATE["create-evershop-app<br/>(Project Scaffolding)"]
        QB["@evershop/postgres-query-builder<br/>(Database Layer)"]
    end
    
    subgraph "Extensibility Layer"
        EXT_PAYMENT["Payment Extensions<br/>(stripe, paypal, cod)"]
        EXT_STORAGE["Storage Extensions<br/>(s3, azure)"]
        EXT_EMAIL["Email Extensions<br/>(sendgrid, resend)"]
        THEMES["Themes<br/>(Frontend UI)"]
    end
    
    subgraph "Technology Stack"
        NODE["Node.js 18+"]
        PG["PostgreSQL 16"]
        REACT["React 17"]
        GRAPHQL["GraphQL 16"]
        EXPRESS["Express 4"]
        TS["TypeScript 5"]
    end
    
    CORE --> QB
    CORE --> NODE
    CORE --> PG
    CORE --> REACT
    CORE --> GRAPHQL
    CORE --> EXPRESS
    CORE --> TS
    
    EXT_PAYMENT --> CORE
    EXT_STORAGE --> CORE
    EXT_EMAIL --> CORE
    THEMES --> CORE
    
    CREATE -.->|generates| CORE
```

**Sources:** [README.md:21-23](), [packages/evershop/package.json:2-5](), [package.json:1-10]()

## Architecture Philosophy

Evershop follows a modular, extensible architecture designed to enable customization without modifying core code. The platform implements several key architectural patterns:

### Modular Design

The platform is divided into self-contained modules, each responsible for a specific domain (catalog, checkout, order management, etc.). Modules declare their dependencies and extension points through bootstrap files located at `src/modules/*/bootstrap.js`.

### Extension-Based Customization

Rather than forking or modifying core code, developers extend functionality through:
- **Processors** - Transform data at specific points in the request lifecycle
- **Hooks** - Execute code before/after operations (e.g., cart modifications)
- **Events** - Asynchronous decoupling via event emission and subscribers
- **Widgets** - Reusable UI components registered in the CMS system

### API-First Design

All data operations are exposed through a GraphQL API (`src/modules/graphql`), with select REST endpoints for mutations requiring side effects (cart operations, checkout). The GraphQL schema is automatically composed from type definitions in each module.

**Sources:** [packages/evershop/package.json:78-105](), [Diagram 2 analysis from context]()

## Core Technology Stack

The following table summarizes Evershop's core dependencies and their roles:

| Technology | Version | Purpose |
|------------|---------|---------|
| Node.js | 18-alpine | Runtime environment |
| TypeScript | ^5.8.3 | Type-safe development |
| Express | ^4.21.2 | HTTP server framework |
| React | ^17.0.1 | Frontend UI library |
| GraphQL | ^16.6.0 | API query language |
| PostgreSQL | 16 | Relational database |
| @swc/core | ^1.11.29 | Fast TypeScript compilation |
| Webpack | ^5.72.1 | Client-side bundling |
| Tailwind CSS | ^3.4.14 | Utility-first styling |

**Build and Development Tools:**
- `@swc/core` for fast TypeScript compilation ([packages/evershop/package.json:153-154]())
- `webpack` with `webpack-dev-middleware` for hot module replacement ([packages/evershop/package.json:226-228]())
- `jest` for unit testing ([package.json:45]())
- `eslint` and `prettier` for code quality ([package.json:39-47]())

**Sources:** [packages/evershop/package.json:133-246](), [package.json:29-53]()

## System Organization

### Monorepo Structure

```mermaid
graph LR
    subgraph "Root Workspace"
        ROOT["package.json<br/>workspaces: packages/*, extensions/*"]
    end
    
    subgraph "packages/"
        EVERSHOP["evershop/<br/>Main platform code"]
        CREATE["create-evershop-app/<br/>CLI scaffolding tool"]
        QB["postgres-query-builder/<br/>Database utilities"]
    end
    
    subgraph "extensions/"
        STRIPE["stripe/<br/>Payment gateway"]
        PAYPAL["paypal/<br/>Payment gateway"]
        COD["cod/<br/>Cash on delivery"]
        S3["s3_file_storage/<br/>AWS S3 integration"]
        AZURE["azure_file_storage/<br/>Azure Blob integration"]
        SENDGRID["sendgrid/<br/>Email service"]
    end
    
    subgraph "themes/"
        THEME["sample/<br/>Default storefront theme"]
    end
    
    ROOT --> EVERSHOP
    ROOT --> CREATE
    ROOT --> QB
    ROOT --> STRIPE
    ROOT --> PAYPAL
    ROOT --> COD
    ROOT --> S3
    ROOT --> AZURE
    ROOT --> SENDGRID
    ROOT --> THEME
```

The workspace is configured at the root level, allowing npm/yarn to manage dependencies across all packages. Each workspace package can import from others using package names (e.g., `@evershop/evershop`).

**Sources:** [package.json:1-10](), [package-lock.json:7-127]()

### Module Organization

The core platform at `packages/evershop/src/modules/` contains domain-specific modules:

```mermaid
graph TB
    subgraph "Foundation Modules"
        BASE["base<br/>src/modules/base/<br/>Core services, routing, middleware"]
        AUTH["auth<br/>src/modules/auth/<br/>Authentication & sessions"]
        GRAPHQL["graphql<br/>src/modules/graphql/<br/>GraphQL API composition"]
    end
    
    subgraph "E-commerce Modules"
        CATALOG["catalog<br/>src/modules/catalog/<br/>Products, categories, attributes"]
        CHECKOUT["checkout<br/>src/modules/checkout/<br/>Cart, shipping, payment"]
        OMS["oms<br/>src/modules/oms/<br/>Order management & fulfillment"]
        CUSTOMER["customer<br/>src/modules/customer/<br/>Accounts & addresses"]
        PROMOTION["promotion<br/>src/modules/promotion/<br/>Coupons & discounts"]
        TAX["tax<br/>src/modules/tax/<br/>Tax calculation"]
    end
    
    subgraph "Content & Integrations"
        CMS["cms<br/>src/modules/cms/<br/>Pages & widgets"]
        STRIPE_MOD["stripe<br/>src/modules/stripe/<br/>Stripe payment integration"]
        PAYPAL_MOD["paypal<br/>src/modules/paypal/<br/>PayPal payment integration"]
        COD_MOD["cod<br/>src/modules/cod/<br/>Cash on delivery"]
    end
    
    BASE --> AUTH
    BASE --> GRAPHQL
    BASE --> CATALOG
    BASE --> CHECKOUT
    BASE --> CMS
    
    GRAPHQL --> CATALOG
    GRAPHQL --> CHECKOUT
    GRAPHQL --> OMS
    GRAPHQL --> CUSTOMER
    
    CHECKOUT --> PROMOTION
    CHECKOUT --> TAX
    CHECKOUT --> STRIPE_MOD
    CHECKOUT --> PAYPAL_MOD
    CHECKOUT --> COD_MOD
    
    CATALOG --> CHECKOUT
    CUSTOMER --> CHECKOUT
    CUSTOMER --> OMS
```

Each module follows a standard directory structure:
- `bootstrap.js` - Module initialization and registration
- `services/` - Business logic and data access
- `graphql/` - Type definitions and resolvers
- `pages/` - Admin and frontend page components
- `api/` - REST endpoints
- `migration/` - Database schema changes

**Sources:** [packages/evershop/package.json:78-105](), [Diagram 2 from context]()

### Request Flow Architecture

```mermaid
sequenceDiagram
    participant Browser
    participant Express["Express Server<br/>src/lib/router/"]
    participant GraphQL["GraphQL API<br/>src/modules/graphql/"]
    participant Service["Module Services<br/>src/modules/*/services/"]
    participant QB["Query Builder<br/>@evershop/postgres-query-builder"]
    participant DB["PostgreSQL Database"]
    
    Browser->>Express: HTTP Request<br/>(GET /products or POST /api/cart)
    Express->>Express: Route matching<br/>Middleware execution
    
    alt GraphQL Query
        Express->>GraphQL: Execute GraphQL query
        GraphQL->>Service: Resolve field
        Service->>QB: Build SQL query
        QB->>DB: Execute query
        DB-->>QB: Result set
        QB-->>Service: Mapped objects
        Service-->>GraphQL: Field value
        GraphQL-->>Express: JSON response
    else REST API
        Express->>Service: Call service method
        Service->>QB: Build SQL query
        QB->>DB: Execute query
        DB-->>QB: Result set
        QB-->>Service: Mapped objects
        Service-->>Express: JSON response
    end
    
    Express-->>Browser: HTTP Response
```

The platform separates read operations (GraphQL queries) from write operations that require complex side effects (REST mutations). For example:
- Product browsing uses GraphQL: `/api/graphql`
- Cart operations use REST: `POST /api/cart/mine/items`
- Checkout uses REST: `POST /api/checkout`

**Sources:** [packages/evershop/package.json:50-52](), [packages/evershop/package.json:78-80](), [Diagram 4 from context]()

## Key Features

### E-commerce Capabilities

| Feature | Module | Description |
|---------|--------|-------------|
| Product Management | `catalog` | Products with variants, attributes, categories, collections |
| Shopping Cart | `checkout` | Session-based carts with item management, pricing, taxes |
| Order Processing | `oms` | Order lifecycle, fulfillment, shipments, status tracking |
| Customer Accounts | `customer` | Registration, authentication, addresses, order history |
| Promotions | `promotion` | Coupon codes, percentage/fixed discounts, cart rules |
| Tax Calculation | `tax` | Address-based tax rates, product tax classes |
| Payment Methods | `stripe`, `paypal`, `cod` | Multiple payment gateway integrations |
| Content Management | `cms` | Pages, widgets, dynamic content placement |

### Developer Features

**TypeScript-First Development:**
The entire codebase is written in TypeScript with strict type checking enabled. Type definitions are exported for extension development ([packages/evershop/package.json:14-106]()).

**Fast Build System:**
- Development mode with hot module replacement: `npm run dev`
- Production build with optimization: `npm run build`
- SWC-based compilation for 10-20x faster builds than Babel

**GraphQL API:**
Auto-generated schema from module definitions, with built-in GraphiQL interface for API exploration.

**Docker Support:**
Single-command deployment via Docker Compose ([docker-compose.yml:1-42]()):
```bash
docker compose up -d
```

### Extensibility Features

**Extension System:**
Developers can create extensions without modifying core code. Extensions can:
- Add new GraphQL types and fields
- Register hooks for cart/order operations
- Add custom payment methods
- Implement storage providers (S3, Azure, local)
- Add email service integrations

**Theme System:**
Complete control over storefront presentation through themes located in `themes/`. Themes can override any frontend component.

**Event System:**
Asynchronous event-driven architecture for URL rewrites, cache invalidation, and custom workflows.

**Sources:** [README.md:21-43](), [packages/evershop/package.json:108-117](), [Diagram 6 from context]()

## Build and Deployment Pipeline

```mermaid
graph LR
    subgraph "Development"
        SRC["TypeScript Source<br/>src/**/*.ts"]
        ASSETS["Assets<br/>*.graphql, *.scss"]
    end
    
    subgraph "Build Process"
        SWC["SWC Compiler<br/>Fast TypeScript transpilation"]
        TSC["TypeScript Compiler<br/>Type checking + .d.ts"]
        WEBPACK["Webpack<br/>Client bundling"]
        TAILWIND["Tailwind CSS<br/>Utility generation"]
    end
    
    subgraph "Output"
        DIST["dist/<br/>Server code + types"]
        BUNDLES["public/bundles/<br/>Client assets"]
    end
    
    subgraph "Deployment"
        DOCKER["Docker Image<br/>node:18-alpine"]
        COMPOSE["docker-compose.yml<br/>app + postgres"]
    end
    
    SRC --> SWC
    SRC --> TSC
    SRC --> WEBPACK
    ASSETS --> WEBPACK
    
    SWC --> DIST
    TSC --> DIST
    WEBPACK --> BUNDLES
    TAILWIND --> BUNDLES
    
    DIST --> DOCKER
    BUNDLES --> DOCKER
    DOCKER --> COMPOSE
```

**Build Commands:**
- `npm run compile` - Compile TypeScript with SWC ([package.json:19]())
- `npm run compile:tsc` - Full TypeScript compilation with types ([package.json:21]())
- `npm run build` - Production build with minification ([package.json:13]())
- `npm run dev` - Development server with hot reload ([package.json:11]())
- `npm run start` - Start production server ([package.json:12]())

**Docker Deployment:**
The `Dockerfile` creates a lightweight Alpine Linux image containing the compiled application. The `docker-compose.yml` orchestrates the app container and PostgreSQL database with persistent storage.

**Sources:** [Dockerfile:1-16](), [docker-compose.yml:1-42](), [package.json:11-25](), [Diagram 3 from context]()

## Getting Started

To create a new Evershop application, use the scaffolding tool:

```bash
npx create-evershop-app my-store
cd my-store
npm run setup  # Interactive database setup
npm run dev    # Start development server
```

The `create-evershop-app` tool:
1. Creates a new project directory
2. Installs `@evershop/evershop` and development dependencies
3. Generates configuration files (`config/default.json`)
4. Creates sample extension and theme
5. Runs the interactive setup wizard

For detailed installation instructions and configuration options, see [Getting Started](#1.2).

**Sources:** [packages/create-evershop-app/createEverShopApp.js:1-685](), [packages/create-evershop-app/package.json:1-36](), [README.md:25-35]()

---

# Page: Project Structure and Packages

# Project Structure and Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/create-evershop-app/README.md](packages/create-evershop-app/README.md)
- [packages/create-evershop-app/createEverShopApp.js](packages/create-evershop-app/createEverShopApp.js)
- [packages/create-evershop-app/package.json](packages/create-evershop-app/package.json)
- [packages/evershop/package.json](packages/evershop/package.json)
- [packages/evershop/src/modules/auth/migration/Version-1.0.1.js](packages/evershop/src/modules/auth/migration/Version-1.0.1.js)

</details>



This document describes the monorepo structure of the Evershop codebase, including the organization of core packages, extensions, and themes. It explains the workspace configuration, the purpose of each package, and how they relate to each other within the repository.

For information about module organization within the main platform package, see [Module System](#2.1). For details on creating and developing extensions, see [Extension System](#6).

---

## Overview

Evershop uses a **monorepo architecture** managed by npm/yarn workspaces. The repository contains three primary workspace categories: core packages, extensions, and themes. This structure enables independent versioning while maintaining a unified development environment.

**Workspace Configuration**

The root [package.json:6-8]() defines the workspace pattern:

```json
"workspaces": [
  "packages/*",
  "extensions/*"
]
```

This configuration allows the package manager to link local packages, resolve cross-dependencies, and hoist shared dependencies to the root `node_modules`.

**Sources:** [package.json:1-60]()

---

## Monorepo Directory Structure

```mermaid
graph TB
    ROOT["/ (Root)<br/>package.json<br/>package-lock.json"]
    
    subgraph "Core Packages"
        PKG_EVERSHOP["packages/evershop/<br/>@evershop/evershop<br/>Main Platform"]
        PKG_CREATE["packages/create-evershop-app/<br/>create-evershop-app<br/>Scaffolding CLI"]
        PKG_QB["packages/postgres-query-builder/<br/>@evershop/postgres-query-builder<br/>Database Utility"]
    end
    
    subgraph "Extensions Workspace"
        EXT_SAMPLE["extensions/sample/<br/>Sample Extension"]
        EXT_S3["extensions/s3_file_storage/<br/>@evershop/s3_file_storage"]
        EXT_AZURE["extensions/azure_file_storage/<br/>@evershop/azure_file_storage"]
        EXT_SENDGRID["extensions/sendgrid/<br/>@evershop/sendgrid"]
        EXT_PAYPAL["extensions/paypal/<br/>PayPal Integration"]
        EXT_STRIPE["extensions/stripe/<br/>Stripe Integration"]
        EXT_MORE["extensions/.../"]
    end
    
    subgraph "Themes"
        THEME_SAMPLE["themes/sample/<br/>Default Theme"]
    end
    
    ROOT -->|manages| PKG_EVERSHOP
    ROOT -->|manages| PKG_CREATE
    ROOT -->|manages| PKG_QB
    ROOT -->|manages| EXT_SAMPLE
    ROOT -->|manages| EXT_S3
    ROOT -->|manages| EXT_AZURE
    ROOT -->|manages| EXT_SENDGRID
    ROOT -->|manages| EXT_MORE
    ROOT -.->|references| THEME_SAMPLE
    
    PKG_EVERSHOP -->|uses| PKG_QB
    EXT_S3 -.->|depends on| PKG_EVERSHOP
    EXT_AZURE -.->|depends on| PKG_EVERSHOP
    EXT_SENDGRID -.->|depends on| PKG_EVERSHOP
```

**Sources:** [package.json:6-8](), [package-lock.json:11-14]()

---

## Core Packages

### packages/evershop - Main Platform Package

The `@evershop/evershop` package is the core e-commerce platform containing all base modules, services, and infrastructure.

| Property | Value |
|----------|-------|
| **Package Name** | `@evershop/evershop` |
| **Version** | 2.1.0 |
| **Location** | [packages/evershop/]() |
| **Entry Point** | [packages/evershop/dist/bin/evershop.js]() |
| **Type** | ES Module (`"type": "module"`) |

**Key Exports**

The package uses conditional exports ([packages/evershop/package.json:14-106]()) to expose specific modules:

| Export Path | Target | Purpose |
|------------|--------|---------|
| `.` | `dist/types/index.js` | Main entry point with type definitions |
| `./lib/helpers` | `dist/lib/helpers.js` | Utility helper functions |
| `./lib/event` | `dist/lib/event/emitter.js` | Event emitter system |
| `./lib/postgres` | `dist/lib/postgres/connection.js` | Database connection utilities |
| `./lib/router` | `dist/lib/router/index.js` | Routing infrastructure |
| `./lib/widget` | `dist/lib/widget/widgetManager.js` | Widget registry and management |
| `./graphql/services` | `dist/modules/graphql/services/index.js` | GraphQL service layer |
| `./catalog/services` | `dist/modules/catalog/services/index.js` | Catalog domain services |
| `./checkout/services` | `dist/modules/checkout/services/index.js` | Checkout domain services |
| `./oms/services` | `dist/modules/oms/services/index.js` | Order management services |
| `./cms/services` | `dist/modules/cms/services/index.js` | CMS services |

**CLI Commands**

The package provides a binary (`evershop`) with several commands ([packages/evershop/package.json:108-116]()):

```bash
evershop dev              # Start development server
evershop build            # Build for production
evershop start            # Start production server
evershop user:create      # Create admin user
evershop user:changePassword  # Change user password
```

**Directory Structure**

```
packages/evershop/
├── src/                    # TypeScript source code
│   ├── bin/               # CLI entry points
│   ├── lib/               # Core libraries (router, event, logger, etc.)
│   ├── modules/           # Domain modules (catalog, checkout, cms, etc.)
│   └── components/        # React components (admin & frontend)
├── dist/                  # Compiled JavaScript + type definitions
├── package.json           # Package manifest
└── .swcrc                # SWC compiler configuration
```

**Build Process**

The package uses a prepack script ([packages/evershop/package.json:109]()) to compile TypeScript and copy assets:

```bash
rimraf dist && tsc && copyfiles -u 1 "src/**/*.{graphql,scss,json}" dist
```

**Sources:** [packages/evershop/package.json:1-247]()

---

### packages/create-evershop-app - Scaffolding Tool

The `create-evershop-app` package is a CLI tool for bootstrapping new Evershop applications.

| Property | Value |
|----------|-------|
| **Package Name** | `create-evershop-app` |
| **Version** | 2.3.0 |
| **Location** | [packages/create-evershop-app/]() |
| **Binary** | `create-evershop-app` |
| **Entry Point** | [packages/create-evershop-app/index.js]() |

**Usage**

```bash
npx create-evershop-app my-store
```

**Scaffold Process**

```mermaid
sequenceDiagram
    participant User
    participant CLI as create-evershop-app
    participant NPM as npm/yarn
    participant FS as File System
    
    User->>CLI: create-evershop-app my-store
    CLI->>CLI: checkAppName()
    CLI->>CLI: checkForLatestVersion()
    CLI->>FS: Create project directory
    CLI->>FS: Write package.json
    CLI->>NPM: Install @evershop/evershop
    CLI->>NPM: Install dev dependencies
    CLI->>FS: createConfigFile() - config/default.json
    CLI->>FS: createSampleExtension() - extensions/sample
    CLI->>FS: createSampleTheme() - themes/sample
    CLI->>NPM: Run 'npm run setup'
    CLI->>User: Project ready
```

**Generated Project Structure**

The tool creates the following structure ([packages/create-evershop-app/createEverShopApp.js:301-304]()):

```
my-store/
├── package.json              # Project manifest with scripts
├── config/
│   └── default.json         # System configuration
├── extensions/
│   └── sample/              # Sample extension
└── themes/
    └── sample/              # Sample theme
```

**Generated package.json**

The scaffolding tool creates a minimal [packages/create-evershop-app/createEverShopApp.js:120-131]() with essential scripts:

```json
{
  "name": "my-store",
  "version": "0.1.0",
  "type": "module",
  "private": true,
  "scripts": {
    "setup": "evershop install",
    "start": "evershop start",
    "build": "evershop build",
    "dev": "evershop dev"
  }
}
```

**Configuration File**

The tool generates [packages/create-evershop-app/createEverShopApp.js:616-631]() with default system configuration:

```json
{
  "shop": {
    "language": "en",
    "currency": "USD"
  },
  "system": {
    "extensions": [
      {
        "name": "sample",
        "resolve": "extensions/sample",
        "enabled": true
      }
    ],
    "theme": "sample"
  }
}
```

**Dependencies Installation**

The tool installs ([packages/create-evershop-app/createEverShopApp.js:282-300]()):

**Production:** `@evershop/evershop`

**Development:**
- `@parcel/watcher` - File watching for hot reload
- `@types/config`, `@types/express`, `@types/node`, `@types/pg`, `@types/react` - TypeScript definitions
- `execa` - Process execution utility
- `typescript` - TypeScript compiler

**Sources:** [packages/create-evershop-app/package.json:1-36](), [packages/create-evershop-app/createEverShopApp.js:1-685]()

---

### packages/postgres-query-builder - Database Utility

The `@evershop/postgres-query-builder` package provides a fluent query builder for PostgreSQL operations.

| Property | Value |
|----------|-------|
| **Package Name** | `@evershop/postgres-query-builder` |
| **Version** | 2.0.1 |
| **Location** | [packages/postgres-query-builder/]() |
| **Used By** | All modules requiring database access |

**Dependency in Core Package**

The main platform declares it as a dependency ([packages/evershop/package.json:144]()):

```json
"@evershop/postgres-query-builder": "^2.0.1"
```

**Usage Pattern**

Modules import the query builder to construct database queries:

```typescript
import { select, insert, update, del } from '@evershop/postgres-query-builder';

const products = await select()
  .from('product')
  .where('status', '=', 1)
  .execute(pool);
```

This package is detailed further in [Database and Query Builder](#2.3).

**Sources:** [packages/evershop/package.json:144]()

---

## Extensions Ecosystem

Extensions are independent modules that enhance platform functionality. They reside in the `extensions/*` workspace and follow a standardized structure.

### Extension Discovery

Extensions are registered in the system configuration and discovered at application startup. Each extension can:

- Add new routes and middleware
- Register event subscribers
- Extend GraphQL schema
- Add database migrations
- Contribute React components
- Register payment methods
- Add custom processors and hooks

### Available Extensions

The following extensions are included in the repository ([package-lock.json:47-128]()):

| Extension | Package Name | Purpose |
|-----------|--------------|---------|
| **azure_file_storage** | `@evershop/azure_file_storage` | Azure Blob Storage integration for file uploads |
| **s3_file_storage** | `@evershop/s3_file_storage` | AWS S3 integration for file storage |
| **sendgrid** | `@evershop/sendgrid` | SendGrid email service integration |
| **resend** | `@evershop/resend` | Resend email service integration |
| **google_login** | `@evershop/google_login` | Google OAuth authentication |
| **product_review** | `@evershop/product_review` | Product review and rating functionality |
| **paypal** | (in packages/evershop) | PayPal payment gateway |
| **stripe** | (in packages/evershop) | Stripe payment gateway |
| **cod** | (in packages/evershop) | Cash on Delivery payment method |
| **sample** | - | Sample extension template |

### Extension Dependencies

```mermaid
graph LR
    CORE["@evershop/evershop<br/>Core Platform"]
    
    subgraph "File Storage Extensions"
        S3["@evershop/s3_file_storage<br/>@aws-sdk/client-s3"]
        AZURE["@evershop/azure_file_storage<br/>@azure/storage-blob"]
    end
    
    subgraph "Email Extensions"
        SENDGRID["@evershop/sendgrid<br/>@sendgrid/mail"]
        RESEND["@evershop/resend<br/>resend<br/>handlebars"]
    end
    
    subgraph "Authentication Extensions"
        GOOGLE["@evershop/google_login"]
    end
    
    subgraph "Feature Extensions"
        REVIEW["@evershop/product_review"]
    end
    
    S3 -.->|depends on| CORE
    AZURE -.->|depends on| CORE
    SENDGRID -.->|depends on| CORE
    RESEND -.->|depends on| CORE
    GOOGLE -.->|depends on| CORE
    REVIEW -.->|depends on| CORE
```

### Extension Package Structure

Each extension follows this structure:

```
extensions/<extension-name>/
├── package.json           # Extension manifest
├── bootstrap.js          # Registration and initialization (optional)
├── migration/            # Database migrations
├── services/             # Business logic services
├── api/                  # API endpoints and GraphQL
├── pages/                # React components
└── README.md             # Documentation
```

### Extension Registration

Extensions are enabled in `config/default.json` ([packages/create-evershop-app/createEverShopApp.js:622-628]()):

```json
{
  "system": {
    "extensions": [
      {
        "name": "sample",
        "resolve": "extensions/sample",
        "enabled": true
      }
    ]
  }
}
```

For details on creating and developing extensions, see [Creating Extensions](#6.1).

**Sources:** [package-lock.json:47-128](), [packages/create-evershop-app/createEverShopApp.js:639-647]()

---

## Themes System

Themes control the visual presentation of the storefront. They are not managed as workspace packages but are referenced by the system configuration.

### Theme Location

Themes reside in the `themes/` directory at the project root:

```
themes/
└── sample/              # Default theme
    ├── pages/           # Theme-specific React components
    ├── assets/          # CSS, images, fonts
    └── README.md        # Theme documentation
```

### Theme Activation

The active theme is specified in `config/default.json` ([packages/create-evershop-app/createEverShopApp.js:629]()):

```json
{
  "system": {
    "theme": "sample"
  }
}
```

### Theme Creation

The scaffolding tool copies a sample theme ([packages/create-evershop-app/createEverShopApp.js:649-657]()):

```javascript
async function createSampleTheme(projectDir) {
  const sourceDir = path.resolve(__dirname, 'sample/themes');
  const targetDir = path.resolve(projectDir, 'themes');
  await fs.copy(sourceDir, targetDir);
}
```

### Theme CLI Commands

The root package provides theme management commands ([package.json:16-18]()):

```bash
npm run theme:active     # List active theme
npm run theme:twizz      # Switch to Twizz theme
npm run theme:create     # Create new theme
```

**Sources:** [packages/create-evershop-app/createEverShopApp.js:649-657](), [package.json:16-18]()

---

## Dependency Management

### Root Dependencies

The root [package.json:55-59]() contains shared dependencies:

```json
{
  "dependencies": {
    "@types/react-slick": "^0.23.13",
    "@types/uuid": "^10.0.0",
    "uuid": "^13.0.0"
  }
}
```

These are hoisted to the root `node_modules` and shared across all workspace packages.

### Development Dependencies

The root also declares development tools ([package.json:29-53]()) used across the monorepo:

| Category | Packages |
|----------|----------|
| **Build Tools** | `@swc/cli`, `@swc/core`, `typescript`, `webpack-bundle-analyzer` |
| **Testing** | `jest`, `@types/jest`, `cypress` |
| **Linting** | `eslint`, `@typescript-eslint/*`, `eslint-plugin-*` |
| **Utilities** | `rimraf`, `copyfiles`, `minimatch`, `execa` |
| **File Watching** | `@parcel/watcher` |
| **Code Quality** | `prettier`, `husky` |

### Workspace Linking

When a package references another workspace package, the package manager creates a symlink:

```
node_modules/
├── @evershop/
│   ├── evershop -> ../../packages/evershop
│   └── postgres-query-builder -> ../../packages/postgres-query-builder
```

This enables live updates during development without requiring republishing.

**Sources:** [package.json:29-59]()

---

## Build and Compilation

### TypeScript Compilation

The main package compiles TypeScript to JavaScript using two methods:

**Method 1: TypeScript Compiler (tsc)**

Used for type checking and declaration file generation ([package.json:21]()):

```bash
npm run compile:tsc
# Executes: rimraf ./packages/evershop/dist && cd ./packages/evershop && tsc && copyfiles
```

**Method 2: SWC (Speedy Web Compiler)**

Used for fast compilation during development ([package.json:19]()):

```bash
npm run compile
# Executes: cd ./packages/evershop && swc ./src/ -d dist/ --config-file .swcrc --copy-files
```

### Output Structure

Compilation produces ([packages/evershop/package.json:6-9]()):

```
packages/evershop/
├── dist/                # Build output
│   ├── bin/            # CLI executables
│   ├── lib/            # Core libraries (compiled JS)
│   ├── modules/        # Domain modules (compiled JS)
│   ├── components/     # React components (compiled JS)
│   └── **/*.d.ts       # TypeScript declarations
└── src/                # Source files
```

**Sources:** [package.json:19-21](), [packages/evershop/package.json:6-9]()

---

## Version Management

### Package Versions

All core packages follow semantic versioning:

| Package | Current Version |
|---------|----------------|
| `evershop` (root) | 2.1.0 |
| `@evershop/evershop` | 2.1.0 |
| `create-evershop-app` | 2.3.0 |
| `@evershop/postgres-query-builder` | 2.0.1 |

**Version Synchronization**

The root package and main platform package share the same version ([package.json:3](), [packages/evershop/package.json:3]()), ensuring consistent releases.

### Extension Versions

Extensions maintain independent versions:

- `@evershop/azure_file_storage`: 2.0.0
- `@evershop/s3_file_storage`: 2.0.0
- `@evershop/sendgrid`: 2.0.0
- `@evershop/resend`: 2.0.0
- `@evershop/google_login`: 2.0.0
- `@evershop/product_review`: 2.0.0

**Sources:** [package.json:3](), [packages/evershop/package.json:3](), [package-lock.json:47-128]()

---

## Package Relationships

```mermaid
graph TB
    ROOT["Root Workspace<br/>evershop:2.1.0"]
    
    CORE["@evershop/evershop:2.1.0<br/>Main Platform"]
    CREATE["create-evershop-app:2.3.0<br/>Scaffolding"]
    QB["@evershop/postgres-query-builder:2.0.1<br/>Query Builder"]
    
    EXT_S3["@evershop/s3_file_storage:2.0.0"]
    EXT_AZURE["@evershop/azure_file_storage:2.0.0"]
    EXT_SEND["@evershop/sendgrid:2.0.0"]
    EXT_RESEND["@evershop/resend:2.0.0"]
    
    AWS["@aws-sdk/client-s3"]
    AZURE["@azure/storage-blob"]
    MAIL["@sendgrid/mail"]
    RESEND_PKG["resend"]
    
    ROOT -->|workspace| CORE
    ROOT -->|workspace| CREATE
    ROOT -->|workspace| QB
    ROOT -->|workspace| EXT_S3
    ROOT -->|workspace| EXT_AZURE
    ROOT -->|workspace| EXT_SEND
    ROOT -->|workspace| EXT_RESEND
    
    CORE -->|depends| QB
    
    EXT_S3 -.->|peerDep| CORE
    EXT_S3 -->|depends| AWS
    
    EXT_AZURE -.->|peerDep| CORE
    EXT_AZURE -->|depends| AZURE
    
    EXT_SEND -.->|peerDep| CORE
    EXT_SEND -->|depends| MAIL
    
    EXT_RESEND -.->|peerDep| CORE
    EXT_RESEND -->|depends| RESEND_PKG
    
    CREATE -.->|scaffolds projects using| CORE
```

**Sources:** [package.json:6-8](), [packages/evershop/package.json:144](), [package-lock.json:101-124]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/images/banner.png](.github/images/banner.png)
- [.github/images/evershop-demo-back.png](.github/images/evershop-demo-back.png)
- [.github/images/evershop-demo-front.png](.github/images/evershop-demo-front.png)
- [.github/images/logo-green.png](.github/images/logo-green.png)
- [.github/images/sponsors/bountyhub.png](.github/images/sponsors/bountyhub.png)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/create-evershop-app/README.md](packages/create-evershop-app/README.md)
- [packages/create-evershop-app/createEverShopApp.js](packages/create-evershop-app/createEverShopApp.js)
- [packages/create-evershop-app/package.json](packages/create-evershop-app/package.json)
- [packages/evershop/package.json](packages/evershop/package.json)
- [packages/evershop/src/modules/auth/migration/Version-1.0.1.js](packages/evershop/src/modules/auth/migration/Version-1.0.1.js)

</details>



This guide covers the installation and initial setup of Evershop. It explains how to create a new Evershop application using Docker or the scaffolding tool, configure the database, and run the development server. For detailed information about the project structure and packages, see [Project Structure and Packages](#1.1). For deployment strategies, see [Docker Deployment](#3.1).

## Prerequisites

Evershop requires the following environment:

| Requirement | Version | Purpose |
|------------|---------|---------|
| Node.js | ≥ 18.0 | Runtime environment |
| npm | ≥ 7.0 | Package manager (workspaces support) |
| PostgreSQL | ≥ 16.0 | Database |
| Docker (optional) | Latest | Containerized deployment |

The platform uses ES modules (`"type": "module"`) and requires npm 7+ for workspace functionality [package.json:4]().

Sources: [package.json:1-60](), [packages/evershop/package.json:1-247](), [README.md:25-35]()

## Installation Methods

Evershop provides three installation approaches, each suited for different use cases:

```mermaid
graph TB
    START["Installation Decision"]
    
    DOCKER["Docker Installation<br/>(Fastest)"]
    CREATE["create-evershop-app<br/>(Recommended)"]
    MANUAL["Manual Installation<br/>(Advanced)"]
    
    DOCKER_PULL["Pull evershop/evershop:latest"]
    DOCKER_COMPOSE["docker-compose up -d"]
    DOCKER_READY["Application Ready<br/>Port 3000"]
    
    CREATE_CMD["npx create-evershop-app@latest"]
    CREATE_PROMPT["Enter project name"]
    CREATE_INSTALL["Install @evershop/evershop"]
    CREATE_SCAFFOLD["Scaffold extensions/<br/>themes/<br/>config/"]
    CREATE_SETUP["Run 'npm run setup'"]
    CREATE_READY["Application Ready"]
    
    MANUAL_CLONE["Clone Repository"]
    MANUAL_NPM["npm install"]
    MANUAL_BUILD["npm run build"]
    MANUAL_CONFIG["Configure Database"]
    MANUAL_READY["Application Ready"]
    
    START --> DOCKER
    START --> CREATE
    START --> MANUAL
    
    DOCKER --> DOCKER_PULL
    DOCKER_PULL --> DOCKER_COMPOSE
    DOCKER_COMPOSE --> DOCKER_READY
    
    CREATE --> CREATE_CMD
    CREATE_CMD --> CREATE_PROMPT
    CREATE_PROMPT --> CREATE_INSTALL
    CREATE_INSTALL --> CREATE_SCAFFOLD
    CREATE_SCAFFOLD --> CREATE_SETUP
    CREATE_SETUP --> CREATE_READY
    
    MANUAL --> MANUAL_CLONE
    MANUAL_CLONE --> MANUAL_NPM
    MANUAL_NPM --> MANUAL_BUILD
    MANUAL_BUILD --> MANUAL_CONFIG
    MANUAL_CONFIG --> MANUAL_READY
```

Sources: [README.md:25-35](), [packages/create-evershop-app/createEverShopApp.js:106-157]()

## Docker Installation (Quick Start)

Docker provides the fastest path to a running Evershop instance. The official image includes the compiled application, all dependencies, and automatic database setup.

### Step 1: Download Docker Compose Configuration

```bash
curl -sSL https://raw.githubusercontent.com/evershopcommerce/evershop/main/docker-compose.yml > docker-compose.yml
docker compose up -d
```

Sources: [README.md:30-33]()

### Step 2: Docker Compose Architecture

```mermaid
graph TB
    subgraph "Docker Compose Services"
        APP["app<br/>Image: evershop/evershop:latest<br/>Port: 3000:3000"]
        DB["database<br/>Image: postgres:16<br/>Port: 5432:5432"]
    end
    
    subgraph "Volumes"
        PGDATA["postgres-data<br/>Persistent Storage"]
    end
    
    subgraph "Networks"
        NET["MyEverShop<br/>Bridge Driver"]
    end
    
    subgraph "Environment Variables"
        ENV_APP["DB_HOST=database<br/>DB_PORT=5432<br/>DB_USER=postgres<br/>DB_PASSWORD=postgres<br/>DB_NAME=postgres"]
        ENV_DB["POSTGRES_USER=postgres<br/>POSTGRES_PASSWORD=postgres<br/>POSTGRES_DB=postgres"]
    end
    
    APP --> NET
    DB --> NET
    APP -.->|depends_on| DB
    DB --> PGDATA
    ENV_APP --> APP
    ENV_DB --> DB
```

The `docker-compose.yml` defines a two-service architecture: the `app` service runs the Evershop application (exposed on port 3000), while the `database` service provides PostgreSQL 16 with persistent storage [docker-compose.yml:4-18](). Services communicate over the `MyEverShop` bridge network [docker-compose.yml:35-38]().

Sources: [docker-compose.yml:1-42]()

### Step 3: Dockerfile Build Process

The Docker image build follows this process:

```mermaid
graph LR
    BASE["node:18-alpine<br/>Base Image"]
    WORKDIR["WORKDIR /app"]
    NPM["npm install -g npm@9"]
    COPY["Copy Source Files<br/>packages/<br/>themes/<br/>extensions/<br/>config/"]
    INSTALL["npm install"]
    BUILD["npm run build"]
    EXPOSE["EXPOSE 80"]
    CMD["CMD: npm run start"]
    
    BASE --> WORKDIR
    WORKDIR --> NPM
    NPM --> COPY
    COPY --> INSTALL
    INSTALL --> BUILD
    BUILD --> EXPOSE
    EXPOSE --> CMD
```

The build copies all workspace packages, installs dependencies, and runs the production build command [Dockerfile:1-16](). The application starts on port 80 in the container, mapped to port 3000 on the host.

Sources: [Dockerfile:1-16](), [docker-compose.yml:17-18]()

## Using create-evershop-app

The `create-evershop-app` package provides a CLI tool to scaffold new Evershop projects with sample extensions and themes.

### Step 1: Create Project

```bash
npx create-evershop-app@latest my-shop
cd my-shop
```

The tool validates the project name, checks for npm version ≥ 7.0, and creates the project directory [packages/create-evershop-app/createEverShopApp.js:106-157]().

Sources: [packages/create-evershop-app/createEverShopApp.js:22-104]()

### Step 2: Package Installation Flow

```mermaid
graph TB
    INIT["init Function"]
    VALIDATE["Validate Project Name"]
    CHECK_VERSION["Check npm Version<br/>checkNpmVersion"]
    CREATE["createApp"]
    
    INSTALL["install<br/>@evershop/evershop"]
    DEV_DEPS["installDevDependencies<br/>@parcel/watcher<br/>@types/config<br/>@types/express<br/>@types/node<br/>@types/pg<br/>@types/react<br/>execa<br/>typescript"]
    
    CONFIG["createConfigFile<br/>config/default.json"]
    EXT["createSampleExtension<br/>extensions/sample"]
    THEME["createSampleTheme<br/>themes/sample"]
    SETUP["setUpEverShop<br/>npm run setup"]
    
    DONE["Project Ready"]
    
    INIT --> VALIDATE
    VALIDATE --> CHECK_VERSION
    CHECK_VERSION --> CREATE
    CREATE --> INSTALL
    INSTALL --> DEV_DEPS
    DEV_DEPS --> CONFIG
    CONFIG --> EXT
    EXT --> THEME
    THEME --> SETUP
    SETUP --> DONE
```

The `createApp` function orchestrates the setup sequence [packages/create-evershop-app/createEverShopApp.js:106-157](). It installs `@evershop/evershop` as the core dependency [packages/create-evershop-app/createEverShopApp.js:282](), then adds TypeScript types and development tools [packages/create-evershop-app/createEverShopApp.js:285-300]().

Sources: [packages/create-evershop-app/createEverShopApp.js:275-349]()

### Step 3: Project Scaffolding

The tool creates a complete project structure with the following generated files:

| File/Directory | Purpose | Created By |
|---------------|---------|------------|
| `package.json` | Project manifest with scripts | `createApp` function [createEverShopApp.js:120-135]() |
| `config/default.json` | System configuration | `createConfigFile` [createEverShopApp.js:610-637]() |
| `extensions/sample/` | Sample extension | `createSampleExtension` [createEverShopApp.js:639-647]() |
| `themes/sample/` | Sample theme | `createSampleTheme` [createEverShopApp.js:649-657]() |

The generated `package.json` includes these scripts:

```json
{
  "scripts": {
    "setup": "evershop install",
    "start": "evershop start",
    "build": "evershop build",
    "dev": "evershop dev"
  }
}
```

Sources: [packages/create-evershop-app/createEverShopApp.js:120-135](), [packages/create-evershop-app/createEverShopApp.js:610-657]()

### Step 4: Initial Configuration

The `createConfigFile` function generates `config/default.json`:

```json
{
  "shop": {
    "language": "en",
    "currency": "USD"
  },
  "system": {
    "extensions": [
      {
        "name": "sample",
        "resolve": "extensions/sample",
        "enabled": true
      }
    ],
    "theme": "sample"
  }
}
```

This configuration enables the sample extension and theme [packages/create-evershop-app/createEverShopApp.js:616-630]().

Sources: [packages/create-evershop-app/createEverShopApp.js:610-637]()

### Step 5: Database Setup

The `setUpEverShop` function runs `npm run setup`, which executes the `evershop install` command [packages/create-evershop-app/createEverShopApp.js:591-608](). This command:

1. Prompts for database connection details
2. Creates database schema
3. Runs migrations from all modules
4. Seeds initial data
5. Creates an admin user

Sources: [packages/create-evershop-app/createEverShopApp.js:591-608]()

## Development Workflow

Once installed, Evershop provides several npm scripts for development and production operations.

### Available Commands

```mermaid
graph TB
    subgraph "Development Commands"
        DEV["npm run dev<br/>node ./dist/bin/dev/index.js"]
        BUILD_FAST["npm run build-fast<br/>evershop build --skip-minify"]
        COMPILE["npm run compile<br/>swc ./src/ -d dist/"]
    end
    
    subgraph "Production Commands"
        BUILD["npm run build<br/>node ./dist/bin/build/index.js"]
        START["npm run start<br/>node ./dist/bin/start/index.js"]
    end
    
    subgraph "Setup Commands"
        SETUP["npm run setup<br/>evershop install"]
        USER_CREATE["npm run user:create<br/>evershop user:create"]
        USER_PW["npm run user:changePassword<br/>evershop user:changePassword"]
    end
    
    subgraph "Evershop CLI<br/>dist/bin/evershop.js"
        CLI_DEV["dev command"]
        CLI_BUILD["build command"]
        CLI_START["start command"]
        CLI_INSTALL["install command"]
        CLI_USER["user:* commands"]
    end
    
    DEV --> CLI_DEV
    BUILD --> CLI_BUILD
    START --> CLI_START
    SETUP --> CLI_INSTALL
    USER_CREATE --> CLI_USER
    USER_PW --> CLI_USER
```

All commands are defined in the root `package.json` [package.json:10-25]() and delegate to the `evershop` CLI binary [packages/evershop/package.json:12]().

Sources: [package.json:10-25](), [packages/evershop/package.json:11-117]()

### Development Server

Start the development server with hot reloading:

```bash
npm run dev
```

This executes `node ./packages/evershop/dist/bin/dev/index.js` [package.json:11](), which:

1. Watches TypeScript source files for changes
2. Compiles modified files using SWC
3. Rebuilds affected client bundles via Webpack
4. Reloads the Express server

The development server runs on port 3000 by default.

Sources: [package.json:11](), [packages/evershop/package.json:110]()

### Production Build

Build the application for production:

```bash
npm run build
```

This command [package.json:13]():

1. Compiles TypeScript with SWC [packages/evershop/package.json:109]()
2. Copies asset files (`.graphql`, `.scss`, `.json`) [packages/evershop/package.json:109]()
3. Bundles client-side code with Webpack
4. Generates optimized production assets in `dist/`

For faster development builds without minification:

```bash
npm run build-fast
```

Sources: [package.json:13-14](), [packages/evershop/package.json:108-113]()

### Production Server

Start the production server:

```bash
npm run start
```

This runs `node ./packages/evershop/dist/bin/start/index.js` [package.json:12](), which loads the compiled application from `dist/` and starts the Express server.

Sources: [package.json:12](), [packages/evershop/package.json:111]()

## Database Setup and Migrations

Evershop uses PostgreSQL with a custom migration system. The initial setup is handled by the `evershop install` command.

### Migration System

```mermaid
graph LR
    MODULES["Core Modules<br/>auth, catalog,<br/>checkout, cms,<br/>customer, oms"]
    
    MIGRATION_FILES["Migration Files<br/>Version-X.Y.Z.js"]
    
    EXECUTE["execute Function<br/>@evershop/postgres-query-builder"]
    
    SCHEMA["Database Schema<br/>Tables Created"]
    
    SESSION["Session Table<br/>connect-pg-simple"]
    
    MODULES --> MIGRATION_FILES
    MIGRATION_FILES --> EXECUTE
    EXECUTE --> SCHEMA
    EXECUTE --> SESSION
```

Each module contains migration files that define schema changes. For example, the `auth` module creates the `session` table for Express sessions [packages/evershop/src/modules/auth/migration/Version-1.0.1.js:8-17]():

```javascript
await execute(
  connection,
  `CREATE TABLE IF NOT EXISTS session (
    sid varchar NOT NULL COLLATE "default",
    sess json NOT NULL,
    expire timestamp(6) NOT NULL
  )
  WITH (OIDS=FALSE);
  ALTER TABLE session ADD CONSTRAINT "SESSION_PKEY" PRIMARY KEY ("sid") NOT DEFERRABLE INITIALLY IMMEDIATE;`
);
```

Sources: [packages/evershop/src/modules/auth/migration/Version-1.0.1.js:1-24]()

### Database Connection Configuration

Connection details are configured via environment variables or `config/default.json`:

| Variable | Default | Description |
|----------|---------|-------------|
| `DB_HOST` | `localhost` | PostgreSQL host |
| `DB_PORT` | `5432` | PostgreSQL port |
| `DB_USER` | `postgres` | Database user |
| `DB_PASSWORD` | - | Database password |
| `DB_NAME` | `postgres` | Database name |

In Docker deployments, these are set automatically [docker-compose.yml:7-12]().

Sources: [docker-compose.yml:7-12](), [docker-compose.yml:27-29]()

## TypeScript Compilation

Evershop uses a dual compilation strategy for development speed and type safety.

### Compilation Tools

```mermaid
graph TB
    SOURCE["TypeScript Source<br/>src/**/*.ts"]
    
    subgraph "Development Compilation"
        SWC["@swc/core<br/>Fast Transpilation"]
        SWC_CONFIG[".swcrc<br/>Configuration"]
    end
    
    subgraph "Type Checking"
        TSC["tsc<br/>TypeScript Compiler"]
        TSCONFIG["tsconfig.json"]
    end
    
    DIST["Compiled Output<br/>dist/**/*.js"]
    TYPES["Type Declarations<br/>dist/**/*.d.ts"]
    
    SOURCE --> SWC
    SWC_CONFIG --> SWC
    SWC --> DIST
    
    SOURCE --> TSC
    TSCONFIG --> TSC
    TSC --> TYPES
```

The `compile` script uses SWC for fast transpilation [package.json:19]():

```bash
swc ./src/ -d dist/ --config-file .swcrc --copy-files --strip-leading-paths
```

The `compile:tsc` script generates type declarations [package.json:21]():

```bash
tsc && copyfiles -u 1 "src/**/*.{graphql,scss,json}" dist
```

Sources: [package.json:19-21](), [packages/evershop/package.json:109]()

## First Run Checklist

After installation, verify the setup:

| Step | Command | Expected Result |
|------|---------|-----------------|
| 1. Check compilation | `npm run compile` | No errors, `dist/` directory created |
| 2. Verify database | `psql -h localhost -U postgres` | Can connect to PostgreSQL |
| 3. Run setup | `npm run setup` | Migrations applied, admin user created |
| 4. Start development | `npm run dev` | Server runs on port 3000 |
| 5. Access admin | Navigate to `http://localhost:3000/admin` | Login page displays |
| 6. Access storefront | Navigate to `http://localhost:3000/` | Store homepage displays |

Default admin credentials are created during setup (prompted during `npm run setup`).

Sources: [README.md:58-61]()

## Troubleshooting

### Common Issues

**Issue: `npm ERR! workspaces` error**

Cause: npm version < 7.0 doesn't support workspaces [packages/create-evershop-app/createEverShopApp.js:144-153]().

Solution: Upgrade npm:
```bash
npm install -g npm@latest
```

**Issue: Database connection fails**

Cause: PostgreSQL not running or incorrect credentials.

Solution: Verify PostgreSQL is running and credentials match environment variables [docker-compose.yml:7-12]().

**Issue: Port 3000 already in use**

Cause: Another application is using port 3000.

Solution: Stop the conflicting application or change the port in configuration.

Sources: [packages/create-evershop-app/createEverShopApp.js:144-153](), [docker-compose.yml:7-12]()

## Next Steps

After completing the installation:

- Review the [Project Structure and Packages](#1.1) to understand the codebase organization
- Explore the [Module System](#2.1) to learn how Evershop's modular architecture works
- Read the [Build System](#2.2) documentation for details on Webpack configuration
- Study the [Extension System](#6) to create custom functionality
- Consult the [CLI Tools](#9) reference for available commands

Sources: [README.md:37-44]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/create-evershop-app/README.md](packages/create-evershop-app/README.md)
- [packages/create-evershop-app/createEverShopApp.js](packages/create-evershop-app/createEverShopApp.js)
- [packages/create-evershop-app/package.json](packages/create-evershop-app/package.json)
- [packages/evershop/package.json](packages/evershop/package.json)
- [packages/evershop/src/lib/webpack/util/parseGraphqlByFile.js](packages/evershop/src/lib/webpack/util/parseGraphqlByFile.js)
- [packages/evershop/src/lib/widget/tests/unit/widgetManager.test.js](packages/evershop/src/lib/widget/tests/unit/widgetManager.test.js)
- [packages/evershop/src/lib/widget/widgetManager.ts](packages/evershop/src/lib/widget/widgetManager.ts)
- [packages/evershop/src/modules/auth/migration/Version-1.0.1.js](packages/evershop/src/modules/auth/migration/Version-1.0.1.js)
- [packages/evershop/src/modules/catalog/bootstrap.js](packages/evershop/src/modules/catalog/bootstrap.js)
- [packages/evershop/src/modules/cms/bootstrap.js](packages/evershop/src/modules/cms/bootstrap.js)
- [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js](packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js)
- [packages/evershop/src/modules/cms/pages/admin/widgetGrid/NewWidgetButton.tsx](packages/evershop/src/modules/cms/pages/admin/widgetGrid/NewWidgetButton.tsx)
- [packages/evershop/src/modules/cms/pages/admin/widgetNew/typeValidate.js](packages/evershop/src/modules/cms/pages/admin/widgetNew/typeValidate.js)
- [packages/evershop/src/modules/cms/services/widget/loadWidgetInstances.js](packages/evershop/src/modules/cms/services/widget/loadWidgetInstances.js)

</details>



This document provides a comprehensive overview of the EverShop e-commerce platform architecture, explaining its core components, how they interact, and the underlying design principles. EverShop is built as a modular, GraphQL-based e-commerce platform with React frontend, PostgreSQL database, and a TypeScript/JavaScript codebase organized in a monorepo structure.

## Monorepo Structure

EverShop uses an npm/yarn workspaces-based monorepo architecture. The repository is organized into packages and extensions that can be independently versioned while sharing a unified development environment.

| Package/Directory | Purpose |
|-------------------|---------|
| `packages/evershop` | Main platform package containing core modules and services |
| `packages/create-evershop-app` | Scaffolding tool for creating new EverShop applications |
| `packages/postgres-query-builder` | Custom PostgreSQL query builder utility used across packages |
| `extensions/*` | Independent extension modules (payment gateways, file storage, email services, etc.) |
| `themes/*` | Theme packages for customizing storefront appearance |

Sources:
- [package.json:1-60]()
- [packages/evershop/package.json:1-247]()
- [packages/create-evershop-app/package.json:1-36]()

## High-Level Architecture Overview

EverShop follows a client-server architecture with a clear separation between server-side (Node.js/Express) and client-side (React) code. The system uses a build process that compiles TypeScript to JavaScript and bundles client code with Webpack.

**System Architecture Diagram**

```mermaid
flowchart TD
    subgraph Client["Client Layer"]
        Browser["Browser/React SPA"]
        AdminUI["Admin Panel/React"]
    end

    subgraph Server["Server Layer - Express"]
        Router["lib/router"]
        Middleware["Middleware Pipeline"]
        
        subgraph API["API Layer"]
            GraphQLServer["GraphQL Server<br/>modules/graphql"]
            RESTEndpoints["REST APIs<br/>modules/*/api"]
        end
        
        subgraph Modules["Core Modules"]
            Base["base"]
            Auth["auth"]
            GraphQLModule["graphql"]
            Catalog["catalog"]
            Checkout["checkout"]
            OMS["oms"]
            Customer["customer"]
            CMS["cms"]
            Promotion["promotion"]
            Tax["tax"]
        end
        
        subgraph Services["Data Services"]
            QB["@evershop/postgres-query-builder"]
            EventEmitter["lib/event/emitter"]
            EventManager["lib/event/event-manager"]
        end
    end
    
    DB[("PostgreSQL<br/>Database")]
    EventTable[("event table")]
    
    Browser <-->|"HTTP/GraphQL"| Router
    AdminUI <-->|"HTTP/GraphQL"| Router
    Router --> Middleware
    Middleware --> GraphQLServer
    Middleware --> RESTEndpoints
    GraphQLServer --> Modules
    RESTEndpoints --> Modules
    Modules --> QB
    Modules --> EventEmitter
    QB --> DB
    EventEmitter --> EventTable
    EventManager -.->|"Poll & Process"| EventTable
```

Sources: 
- [packages/evershop/package.json:1-247]()
- [packages/evershop/src/lib/router/index.js:1-100]()
- [packages/evershop/src/lib/event/emitter.js:1-11]()
- [packages/evershop/src/lib/event/event-manager.js:1-113]()

## Module System Architecture

EverShop is built with a modular architecture where functionality is organized into discrete modules located in `packages/evershop/src/modules/`. Each module encapsulates a specific business domain. The following modules are the core of the platform:

| Module | Path | Primary Responsibility |
|--------|------|------------------------|
| `base` | `src/modules/base` | Foundation services (routing, middleware, configuration) |
| `auth` | `src/modules/auth` | Authentication and session management |
| `graphql` | `src/modules/graphql` | Unified GraphQL API layer |
| `catalog` | `src/modules/catalog` | Products, categories, collections, attributes |
| `checkout` | `src/modules/checkout` | Shopping cart, cart items, checkout flow |
| `oms` | `src/modules/oms` | Order management, shipments, fulfillment |
| `customer` | `src/modules/customer` | Customer accounts, addresses |
| `promotion` | `src/modules/promotion` | Coupons, discounts, promotions |
| `tax` | `src/modules/tax` | Tax calculation |
| `cms` | `src/modules/cms` | Content management, pages, widgets |

**Module Dependencies and Data Flow**

```mermaid
flowchart LR
    Base["base<br/>(Foundation)"] --> Auth["auth"]
    Base --> GraphQL["graphql<br/>(API Layer)"]
    Base --> Catalog["catalog"]
    Base --> Checkout["checkout"]
    Base --> CMS["cms"]
    
    GraphQL --> Catalog
    GraphQL --> Checkout
    GraphQL --> OMS["oms"]
    GraphQL --> Customer["customer"]
    GraphQL --> CMS
    
    Catalog --> Checkout
    Customer --> Checkout
    Customer --> OMS
    
    Checkout --> Promotion["promotion"]
    Checkout --> Tax["tax"]
    Checkout --> OMS
    Checkout --> PaymentGateways["Payment<br/>Gateways"]
    
    subgraph Extensions["Extension Modules"]
        Stripe["stripe"]
        PayPal["paypal"]
        COD["cod"]
    end
    
    PaymentGateways --> Stripe
    PaymentGateways --> PayPal
    PaymentGateways --> COD
```

Sources:
- [packages/evershop/src/modules/cms/bootstrap.js:1-240]()
- [packages/evershop/src/modules/catalog/bootstrap.js:1-158]()

### Module Structure

Each module follows a consistent directory structure:

1. **bootstrap.js** - Entry point that registers configuration schemas, hooks, processors, and widgets
2. **pages/** - UI components organized by area (admin/frontStore/storeFront) and route
3. **graphql/** - GraphQL schema definitions (`.graphql`) and resolvers (`.resolvers.js`)
4. **services/** - Business logic services and helper functions
5. **api/** - REST API endpoint handlers
6. **migration/** - Database migration scripts
7. **subscribers/** - Event subscriber functions

Sources:
- [packages/evershop/src/modules/cms/bootstrap.js:1-240]()
- [packages/evershop/src/modules/catalog/bootstrap.js:1-158]()

## Request Processing Flow

The following diagram illustrates how a request flows through the EverShop system:

```mermaid
sequenceDiagram
    participant Client as "Browser Client"
    participant Server as "Express Server"
    participant Router as "Router"
    participant Middleware as "Middleware Pipeline"
    participant GraphQL as "GraphQL Layer"
    participant ModuleServices as "Module Services"
    participant DB as "PostgreSQL Database"
    
    Client->>Server: HTTP Request
    Server->>Router: Route Request
    Router->>Middleware: Process Through Middleware
    
    Note over Middleware: Middleware examples:<br/>publicStatic<br/>bodyParser<br/>sessionMiddleware

    alt GraphQL Request
        Middleware->>GraphQL: Parse and Execute Query
        GraphQL->>ModuleServices: Call Resolvers
        ModuleServices->>DB: Query Data
        DB->>ModuleServices: Return Data
        ModuleServices->>GraphQL: Return Results
        GraphQL->>Middleware: Return Response
    else REST API Request
        Middleware->>ModuleServices: Process Request
        ModuleServices->>DB: Query/Update Data
        DB->>ModuleServices: Return Data
        ModuleServices->>Middleware: Return Response
    end
    
    Middleware->>Client: Send Response
```

Sources:
- [packages/evershop/bin/lib/addDefaultMiddlewareFuncs.js:38-341]()
- [packages/evershop/src/modules/graphql/pages/global/[bodyParser]buildQuery[graphql].js:1-352]()

## Middleware System

EverShop implements a sophisticated middleware system that processes HTTP requests in a pipeline. Middleware functions are named using a special convention that indicates their execution order.

```mermaid
flowchart TD
    Request["HTTP Request"] --> MW1["publicStatic Middleware"]
    MW1 --> MW2["themePublicStatic Middleware"]
    MW2 --> MW3["Cookie Parser"]
    MW3 --> MW4["Session Middleware"]
    MW4 --> MW5["Body Parser"]
    MW5 --> MW6["[bodyParser]buildQuery[graphql]"]
    MW6 --> MW7["Route-specific Middleware"]
    MW7 --> MW8["[response]errorHandler"]
    MW8 --> Response["HTTP Response"]
    
    subgraph "Middleware Execution Flow"
        MW1
        MW2
        MW3
        MW4
        MW5
        MW6
        MW7
        MW8
    end
```

Middleware functions in EverShop can be either synchronous or asynchronous and are wrapped by helper functions to ensure consistent execution:

- **Synchronous middleware** - Wrapped by `syncMiddlewareWrapper` function
- **Asynchronous middleware** - Wrapped by `asyncMiddlewareWrapper` function

The naming convention `[before]name[after]` indicates that a middleware executes after `before` and before `after`.

Sources:
- [packages/evershop/bin/lib/addDefaultMiddlewareFuncs.js:64-340]()
- [packages/evershop/src/lib/middleware/sync.js:1-42]()
- [packages/evershop/src/lib/middleware/async.js:1-43]()

## Event System

EverShop employs an event-driven architecture to handle asynchronous processes and allow for loose coupling between components. Events are stored in the database, which ensures reliability even if the server is restarted.

```mermaid
flowchart LR
    subgraph "Event Publishing"
        EmitEvent["emit() Function"] --> InsertEvent["Insert to DB"]
        InsertEvent --> EventTable["event Table in PostgreSQL"]
    end
    
    subgraph "Event Loading and Processing"
        EventManager["Event Manager"] --> LoadEvents["Load Pending Events"]
        LoadEvents --> EventTable
        LoadEvents --> EventQueue["In-Memory Event Queue"]
        EventQueue --> ProcessEvent["Process Each Event"]
        ProcessEvent --> FindSubscribers["Find Matching Subscribers"]
        FindSubscribers --> ExecuteSubscribers["Execute Subscriber Functions"]
        ExecuteSubscribers --> MarkComplete["Mark Event as Done"]
        MarkComplete --> CleanupEvents["Remove Completed Events"]
    end
```

Key components of the event system:

1. **Event Table** - Stores events in PostgreSQL with name, data payload, and status
2. **Event Manager** - Loads and processes events at regular intervals
3. **Event Subscribers** - Functions that are registered to respond to specific events
4. **Event Emission** - Functions that publish events to the event table

Sources:
- [packages/evershop/src/lib/event/event-manager.js:1-113]()
- [packages/evershop/src/lib/event/emitter.js:1-11]()
- [packages/evershop/src/lib/event/loadSubscribers.js:1-54]()
- [packages/evershop/src/lib/event/callSubscibers.js:1-22]()
- [packages/evershop/src/modules/base/migration/Version-1.0.1.js:1-16]()

## GraphQL API System

EverShop uses GraphQL as its primary API layer, providing a flexible and efficient way for the frontend to request data.

```mermaid
flowchart TD
    subgraph "GraphQL Request Flow"
        Query["GraphQL Query"] --> BuildQuery["buildQuery Middleware"]
        BuildQuery --> ParseQuery["Parse Query"]
        ParseQuery --> ProcessContextValues["Process Context Values"]
        ProcessContextValues --> ExecuteQuery["Execute GraphQL Query"]
        ExecuteQuery --> ResolverFunctions["Call Resolver Functions"]
        ResolverFunctions --> QueryBuilder["Query Builder"]
        QueryBuilder --> Database["PostgreSQL"]
        Database --> Response["GraphQL Response"]
    end
    
    subgraph "GraphQL Schema Components"
        TypeDefinitions["Type Definitions (.graphql files)"]
        Resolvers["Resolver Functions (.resolvers.js files)"]
        TypeDefinitions --- Resolvers
    end
```

GraphQL implementation details:

1. Each module defines its own GraphQL types in `.graphql` files
2. Resolvers are defined in corresponding `.resolvers.js` files
3. The `[bodyParser]buildQuery[graphql].js` middleware processes GraphQL queries
4. Context values can be injected into queries using `getContextValue` function
5. Widget-specific data can be loaded using `getWidgetSetting` function

Sources:
- [packages/evershop/src/modules/graphql/pages/global/[bodyParser]buildQuery[graphql].js:1-352]()
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.graphql:1-105]()
- [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.graphql:1-91]()
- [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js:1-142]()

## Widget System

EverShop implements a widget system managed by the `WidgetManager` class that allows for flexible content management and UI customization. Widgets are modular UI components that can be placed in different areas (zones) of the site.

**Widget System Architecture**

```mermaid
flowchart TD
    subgraph Registration["Widget Registration (Bootstrap Phase)"]
        Bootstrap["Module bootstrap.js"] --> RegisterWidget["registerWidget()"]
        RegisterWidget --> WidgetManager["WidgetManager<br/>(lib/widget/widgetManager.ts)"]
    end
    
    subgraph Storage["Widget Storage"]
        WidgetManager --> WidgetMap["Internal Map<br/>widgets: Map<string, Widget>"]
        Database[("widget table<br/>in PostgreSQL")] -.->|"Widget instances"| LoadInstances["loadWidgetInstances()"]
    end
    
    subgraph Retrieval["Widget Retrieval"]
        GetEnabled["getEnabledWidgets()"] --> WidgetManager
        LoadInstances --> WidgetInstances["Widget Instances<br/>(with settings)"]
    end
    
    subgraph Rendering["Widget Rendering"]
        WidgetInstances --> Area["Area Component<br/>(Dynamic Loading)"]
        Area --> Display["Render Widget<br/>Components"]
    end
```

Sources:
- [packages/evershop/src/lib/widget/widgetManager.ts:1-384]()
- [packages/evershop/src/modules/cms/services/widget/loadWidgetInstances.js:1-50]()

### Widget Manager API

The `WidgetManager` class provides methods for widget lifecycle management:

| Method | Purpose | When to Use |
|--------|---------|-------------|
| `registerWidget(widget)` | Register a new widget type | During module bootstrap |
| `updateWidget(type, updates)` | Update existing widget properties | Extension overriding core widgets |
| `removeWidget(type)` | Remove a widget type | Disabling widgets |
| `getWidget(type)` | Retrieve a specific widget | Querying widget details |
| `getAllWidgets()` | Get all registered widgets | Build/compile time (freezes manager) |
| `getEnabledWidgets()` | Get only enabled widgets | Runtime widget loading |

**Important**: The `WidgetManager` becomes frozen (read-only) after calling `getAllWidgets()` or `getEnabledWidgets()`. All widget registration must occur during the bootstrap phase.

Sources:
- [packages/evershop/src/lib/widget/widgetManager.ts:66-384]()

### Widget Registration Example

Widgets are registered in module bootstrap files using `registerWidget()`:

```javascript
// In cms/bootstrap.js
registerWidget({
  type: 'text_block',
  name: 'Text block',
  description: 'Add rich text content',
  settingComponent: path.resolve(CONSTANTS.MODULESPATH, 'cms/components/TextBlockSetting.js'),
  component: path.resolve(CONSTANTS.MODULESPATH, 'cms/components/TextBlock.js'),
  defaultSettings: { className: 'page-width' },
  enabled: true
});
```

Sources:
- [packages/evershop/src/modules/cms/bootstrap.js:157-173]()
- [packages/evershop/src/modules/catalog/bootstrap.js:139-157]()

### Built-in Widget Types

| Widget Type | Module | Purpose |
|-------------|--------|---------|
| `text_block` | cms | Rich text content blocks |
| `basic_menu` | cms | Navigation menus |
| `banner` | cms | Image banners with call-to-action |
| `simple_slider` | cms | Image carousels/slideshows |
| `collection_products` | catalog | Product listings from collections |

Sources:
- [packages/evershop/src/modules/cms/bootstrap.js:157-215]()
- [packages/evershop/src/modules/catalog/bootstrap.js:139-157]()

## Build System and Compilation Pipeline

EverShop uses a multi-tool build pipeline that handles TypeScript compilation and client-side bundling. The build process is managed through npm scripts defined in `package.json`.

| Build Tool | Purpose | Configuration |
|------------|---------|---------------|
| TypeScript Compiler (`tsc`) | Type checking and declaration file generation | `tsconfig.json` |
| SWC (`@swc/core`) | Fast TypeScript/JavaScript compilation | `.swcrc` |
| Webpack | Client-side code bundling and optimization | Webpack config in source |
| Tailwind CSS | CSS framework compilation | `tailwind.config.js` |

**Build and Compilation Flow**

```mermaid
flowchart TD
    subgraph Source["Source Code"]
        TS["TypeScript Files<br/>src/**/*.ts"]
        TSX["React Components<br/>src/**/*.tsx"]
        Assets["Assets<br/>*.graphql, *.scss, *.json"]
    end
    
    subgraph Compilation["Compilation Tools"]
        TSC["tsc<br/>(Type Checking)"]
        SWC["@swc/core<br/>(Fast Compilation)"]
        Webpack["Webpack<br/>(Client Bundling)"]
    end
    
    subgraph Output["Build Output"]
        Dist["dist/<br/>Compiled JS + Types"]
        ClientBundles["Client Bundles:<br/>admin-vendor.js<br/>frontstore-vendor.js<br/>route-*.js"]
    end
    
    subgraph Runtime["Runtime Modes"]
        Dev["Development<br/>(webpack-dev-middleware)"]
        Prod["Production<br/>(Static bundles)"]
    end
    
    TS --> TSC
    TS --> SWC
    TSX --> SWC
    TSX --> Webpack
    Assets --> Webpack
    
    TSC --> Dist
    SWC --> Dist
    Webpack --> ClientBundles
    
    Dist --> Dev
    Dist --> Prod
    ClientBundles --> Dev
    ClientBundles --> Prod
```

Sources:
- [packages/evershop/package.json:108-116]()
- [package.json:10-25]()

### GraphQL Query Extraction

The build system includes a GraphQL query extraction mechanism that processes React components to extract and optimize GraphQL queries at build time.

**GraphQL Processing Pipeline**

```mermaid
flowchart LR
    Component["React Component<br/>with query export"] --> Parse["parseGraphqlByFile"]
    Parse --> Extract["Extract:<br/>- query<br/>- fragments<br/>- variables"]
    Extract --> Transform["Transform:<br/>- Alias generation<br/>- Variable renaming<br/>- Fragment merging"]
    Transform --> Generate["Generate<br/>Query Files"]
    Generate --> Bundle["Include in<br/>Webpack Bundle"]
```

Key functions involved:
- `parseGraphqlByFile()` - Parses GraphQL queries, fragments, and variables from component files
- `getContextValue()` - Injects context values into queries at build time
- `getWidgetSetting()` - Injects widget-specific settings into queries

Sources:
- [packages/evershop/src/lib/webpack/util/parseGraphqlByFile.js:1-224]()

### Build Commands

```bash
# Compile TypeScript to JavaScript
npm run compile          # Uses SWC for fast compilation
npm run compile:tsc      # Uses TypeScript compiler with type checking

# Development mode with hot reloading
npm run dev

# Production build
npm run build

# Start production server
npm run start
```

Sources:
- [package.json:10-25]()
- [packages/evershop/package.json:108-116]()

## Error Handling

EverShop implements a centralized error handling system that processes errors consistently across both API and UI requests.

```mermaid
flowchart TD
    Error["Error Occurs"] --> ErrorMiddleware["Error Handler Middleware"]
    
    ErrorMiddleware --> IsAPI{"Is API Request?"}
    
    IsAPI -- Yes --> APIResponse["Send JSON Error Response"]
    IsAPI -- No --> UIResponse["Send HTML Error Response"]
    
    subgraph "Error Handler Components"
        GlobalErrorHandler["Base Module Error Handler"]
        APIErrorHandler["API Error Handler"]
        LoggingSystem["Logging System"]
    end
    
    ErrorMiddleware --> LoggingSystem
```

The error handling system features:

1. **Middleware-based error handling** - Catches errors from any middleware
2. **Content-type specific responses** - Returns appropriate error formats
3. **Centralized logging** - Logs all errors with winston logger
4. **Error state tracking** - Prevents multiple error handlers from executing

Sources:
- [packages/evershop/src/modules/base/pages/global/[response]errorHandler.js:1-35]()
- [packages/evershop/src/modules/base/api/global/[apiResponse]apiErrorHandler.js:1-38]()
- [packages/evershop/src/lib/log/logger.js:1-158]()

## Database Schema and Relationships

EverShop uses PostgreSQL as its database with a well-defined schema that represents the e-commerce domain model.

```mermaid
erDiagram
    PRODUCT ||--o{ PRODUCT_ATTRIBUTE : has
    PRODUCT ||--o{ PRODUCT_IMAGE : has
    PRODUCT ||--o{ VARIANT : has
    PRODUCT }o--|| CATEGORY : belongs_to
    PRODUCT }o--o{ COLLECTION : belongs_to
    
    CATEGORY ||--o{ CATEGORY : has_children
    
    CART ||--o{ CART_ITEM : contains
    CART_ITEM }o--|| PRODUCT : references
    
    ORDER ||--o{ ORDER_ITEM : contains
    ORDER ||--o{ ORDER_ACTIVITY : logs
    ORDER ||--|| PAYMENT_STATUS : has
    ORDER ||--|| SHIPMENT_STATUS : has
    ORDER ||--|| ORDER_STATUS : has
    
    CUSTOMER ||--o{ ORDER : places
    CUSTOMER ||--o{ CUSTOMER_ADDRESS : has
    
    CMS_PAGE ||--o{ WIDGET : displays
    
    EVENT ||--o{ EVENT_SUBSCRIBER : processed_by
```

Key tables in the database schema:

| Entity | Purpose | Key Fields |
|--------|---------|------------|
| Product | Stores product information | sku, price, status, type |
| Category | Organizes products | name, description, status |
| Collection | Groups products for promotions | name, description |
| Cart | Represents shopping cart | customer_id, items, status |
| Order | Stores customer orders | order_number, status, total |
| Customer | Stores customer information | email, name, status |
| Widget | UI components for CMS | type, area, settings |
| Event | Asynchronous events | name, data, status |

Sources:
- [packages/evershop/src/modules/catalog/migration/Version-1.0.4.js:1-211]()

## Extension and Plugin System

EverShop supports extensions that add new functionality without modifying core code. Extensions are separate packages in the `extensions/` directory that integrate through a registry-based plugin system.

**Extension Integration Architecture**

```mermaid
flowchart TD
    subgraph Bootstrap["Bootstrap Phase"]
        AppStart["Application Start"] --> LoadModules["Load Core Modules"]
        LoadModules --> LoadExt["Load Enabled Extensions<br/>(from config)"]
    end
    
    subgraph Registries["Registry System"]
        ProcessorReg["Processor Registry<br/>addProcessor/getValue"]
        HookReg["Hook Registry<br/>hookBefore/hookAfter"]
        WidgetReg["Widget Registry<br/>registerWidget"]
        PaymentReg["Payment Method Registry<br/>registerPaymentMethod"]
    end
    
    subgraph ExtensionPoints["Extension Points"]
        ConfigSchema["Configuration Schema<br/>Extensions"]
        CollectionFilters["Collection Filters<br/>Custom Queries"]
        CartFields["Cart Fields<br/>Custom Calculations"]
        GraphQLTypes["GraphQL Type<br/>Extensions"]
    end
    
    LoadExt --> ProcessorReg
    LoadExt --> HookReg
    LoadExt --> WidgetReg
    LoadExt --> PaymentReg
    
    ProcessorReg --> ConfigSchema
    ProcessorReg --> CollectionFilters
    ProcessorReg --> CartFields
    ProcessorReg --> GraphQLTypes
    
    HookReg --> CartFields
```

Sources:
- [packages/evershop/src/lib/util/registry.js:1-150]()
- [packages/evershop/src/modules/cms/bootstrap.js:1-240]()
- [packages/evershop/src/modules/catalog/bootstrap.js:1-158]()

### Available Extensions

Sample extensions included in the repository:

| Extension | Purpose | Key Integration |
|-----------|---------|-----------------|
| `stripe` | Stripe payment gateway | Payment method registry, webhooks |
| `paypal` | PayPal payment gateway | Payment method registry, webhooks |
| `cod` | Cash on delivery payment | Payment method registry |
| `s3_file_storage` | AWS S3 file storage | File storage configuration |
| `azure_file_storage` | Azure Blob storage | File storage configuration |
| `sendgrid` | Email via SendGrid | Email service provider |

Sources:
- [package.json:6-8]()

### Extension Capabilities

Extensions can:

1. **Register configuration schemas** using `addProcessor('configurationSchema', ...)`
2. **Add GraphQL types and resolvers** by defining `.graphql` and `.resolvers.js` files
3. **Register widgets** using `registerWidget()`
4. **Hook into cart operations** using `hookBefore()` and `hookAfter()` on cart methods
5. **Subscribe to events** by defining subscriber functions
6. **Add custom fields to cart/items** using processors
7. **Register payment methods** using payment method registry
8. **Extend collection filters** for custom product queries

Sources:
- [packages/evershop/src/modules/cms/bootstrap.js:12-133]()
- [packages/evershop/src/modules/catalog/bootstrap.js:16-17]()

## Summary

EverShop's architecture follows modern web development principles with a clear separation of concerns, modular design, and extension capabilities. The key architectural components - middleware system, GraphQL API, event system, widget system, and build system - work together to create a flexible and maintainable e-commerce platform.

The platform uses React for the frontend, Express for the backend, GraphQL for API communication, and PostgreSQL for data storage. This combination provides a solid foundation for building scalable e-commerce applications.

---

# Page: Module System

# Module System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/evershop/src/lib/webpack/util/parseGraphqlByFile.js](packages/evershop/src/lib/webpack/util/parseGraphqlByFile.js)
- [packages/evershop/src/lib/widget/tests/unit/widgetManager.test.js](packages/evershop/src/lib/widget/tests/unit/widgetManager.test.js)
- [packages/evershop/src/lib/widget/widgetManager.ts](packages/evershop/src/lib/widget/widgetManager.ts)
- [packages/evershop/src/modules/catalog/bootstrap.js](packages/evershop/src/modules/catalog/bootstrap.js)
- [packages/evershop/src/modules/cms/bootstrap.js](packages/evershop/src/modules/cms/bootstrap.js)
- [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js](packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js)
- [packages/evershop/src/modules/cms/pages/admin/widgetGrid/NewWidgetButton.tsx](packages/evershop/src/modules/cms/pages/admin/widgetGrid/NewWidgetButton.tsx)
- [packages/evershop/src/modules/cms/pages/admin/widgetNew/typeValidate.js](packages/evershop/src/modules/cms/pages/admin/widgetNew/typeValidate.js)
- [packages/evershop/src/modules/cms/services/widget/loadWidgetInstances.js](packages/evershop/src/modules/cms/services/widget/loadWidgetInstances.js)

</details>



This document explains how modules are organized, loaded, and interact with each other in Evershop. A module is a self-contained unit of functionality that registers services, components, and configuration during the bootstrap phase. For information about specific module implementations like the catalog or checkout modules, see [Core Modules](#4). For details on creating custom modules as extensions, see [Creating Extensions](#6.1).

## Module Organization

Evershop organizes functionality into discrete modules, each with a defined directory structure and responsibility. Core modules reside in `packages/evershop/src/modules/`, while extensions are located in the `extensions/` directory at the project root.

### Module Directory Structure

Each module follows a standard directory layout:

```
module-name/
├── bootstrap.js              # Module initialization
├── services/                 # Business logic
├── pages/                    # Route handlers and UI components
│   ├── admin/               # Admin panel routes
│   └── frontStore/          # Storefront routes
├── graphql/                  # GraphQL types and resolvers
│   ├── types/
│   └── resolvers/
├── api/                      # REST API endpoints
├── migration/                # Database migrations
└── components/               # React components
```

**Module Discovery and Loading Diagram**

```mermaid
graph TB
    subgraph "Core Modules Directory"
        MODULES_DIR["packages/evershop/src/modules/"]
        BASE["base/"]
        AUTH["auth/"]
        CATALOG["catalog/"]
        CHECKOUT["checkout/"]
        CMS["cms/"]
        CUSTOMER["customer/"]
        OMS["oms/"]
    end
    
    subgraph "Extensions Directory"
        EXT_DIR["extensions/"]
        STRIPE["stripe/"]
        PAYPAL["paypal/"]
        CUSTOM["custom-extension/"]
    end
    
    subgraph "Module Loader"
        DISCOVER["Module Discovery"]
        ENABLE_CHECK["Check Enabled Status"]
        BOOTSTRAP_EXEC["Execute bootstrap.js"]
    end
    
    MODULES_DIR --> DISCOVER
    EXT_DIR --> DISCOVER
    DISCOVER --> ENABLE_CHECK
    ENABLE_CHECK --> BOOTSTRAP_EXEC
    
    BASE -.-> BOOTSTRAP_EXEC
    CATALOG -.-> BOOTSTRAP_EXEC
    CMS -.-> BOOTSTRAP_EXEC
    STRIPE -.-> BOOTSTRAP_EXEC
```

Sources: High-level system diagrams (Diagram 2), [packages/evershop/src/modules/cms/bootstrap.js:1-12](), [packages/evershop/src/modules/catalog/bootstrap.js:1-15]()

## Bootstrap Pattern

The bootstrap file (`bootstrap.js`) is the entry point for module initialization. It exports a default function that executes during application startup to register services, configuration, and components.

### Bootstrap File Structure

A typical bootstrap file follows this pattern:

| Phase | Action | Registry Method |
|-------|--------|----------------|
| 1. Import Dependencies | Load required modules and utilities | N/A |
| 2. Configuration Schema Extension | Define configuration structure | `addProcessor('configurationSchema', ...)` |
| 3. Default Configuration | Set module defaults | `config.util.setModuleDefaults(...)` |
| 4. Service Registration | Register widgets, payment methods, etc. | `registerWidget(...)`, etc. |
| 5. Collection Filters | Register data filters | `addProcessor('*CollectionFilters', ...)` |

**Bootstrap Execution Flow Diagram**

```mermaid
graph LR
    subgraph "Application Start"
        APP_START["Application Bootstrap"]
    end
    
    subgraph "Module Bootstrap Execution"
        LOAD["Load bootstrap.js"]
        EXEC_FN["Execute Default Export Function"]
    end
    
    subgraph "Registration Actions"
        CONFIG_SCHEMA["addProcessor('configurationSchema')"]
        SET_DEFAULTS["config.util.setModuleDefaults()"]
        REGISTER_WIDGET["registerWidget()"]
        REGISTER_FILTERS["addProcessor('*CollectionFilters')"]
        REGISTER_CART["addProcessor('cartItemFields')"]
    end
    
    APP_START --> LOAD
    LOAD --> EXEC_FN
    EXEC_FN --> CONFIG_SCHEMA
    EXEC_FN --> SET_DEFAULTS
    EXEC_FN --> REGISTER_WIDGET
    EXEC_FN --> REGISTER_FILTERS
    EXEC_FN --> REGISTER_CART
```

Sources: [packages/evershop/src/modules/cms/bootstrap.js:11-240](), [packages/evershop/src/modules/catalog/bootstrap.js:15-158]()

### Example: CMS Module Bootstrap

The CMS module bootstrap demonstrates the complete pattern:

```javascript
export default () => {
  // 1. Extend configuration schema
  addProcessor('configurationSchema', (schema) => {
    merge(schema, { /* schema definition */ });
    return schema;
  });

  // 2. Set default configuration
  config.util.setModuleDefaults('themeConfig', defaultThemeConfig);

  // 3. Register widgets
  registerWidget({
    type: 'text_block',
    settingComponent: path.resolve(CONSTANTS.MODULESPATH, 'cms/components/TextBlockSetting.js'),
    component: path.resolve(CONSTANTS.MODULESPATH, 'cms/components/TextBlock.js'),
    name: 'Text block',
    enabled: true
  });

  // 4. Register collection filters
  addProcessor('cmsPageCollectionFilters', registerDefaultPageCollectionFilters, 1);
}
```

Sources: [packages/evershop/src/modules/cms/bootstrap.js:11-240]()

## Registry System

Evershop uses a registry pattern to allow modules to register and extend functionality. The core registry is accessed via `addProcessor` and `getValue` functions.

### Processor Registry

The processor registry enables modules to register functions that process or transform data at specific extension points.

**Processor Registry Pattern**

```mermaid
graph TB
    subgraph "Module Registration"
        MODULE_A["Module A bootstrap.js"]
        MODULE_B["Module B bootstrap.js"]
        MODULE_C["Extension bootstrap.js"]
    end
    
    subgraph "Processor Registry"
        ADD_PROC["addProcessor(key, fn, priority)"]
        PROC_MAP["{ 'configurationSchema': [...], 'cartItemFields': [...], ... }"]
    end
    
    subgraph "Processor Execution"
        GET_VALUE["getValue(key, initialValue)"]
        EXEC_CHAIN["Execute processors by priority"]
        RESULT["Final processed value"]
    end
    
    MODULE_A --> ADD_PROC
    MODULE_B --> ADD_PROC
    MODULE_C --> ADD_PROC
    
    ADD_PROC --> PROC_MAP
    
    PROC_MAP --> GET_VALUE
    GET_VALUE --> EXEC_CHAIN
    EXEC_CHAIN --> RESULT
```

Sources: [packages/evershop/src/modules/cms/bootstrap.js:6-6](), [packages/evershop/src/modules/catalog/bootstrap.js:6-6]()

### Common Processor Keys

| Processor Key | Purpose | Return Type |
|--------------|---------|-------------|
| `configurationSchema` | Extend application configuration JSON schema | Object |
| `cartItemFields` | Define cart item field resolvers | Array |
| `productCollectionFilters` | Register product query filters | Array |
| `categoryCollectionFilters` | Register category query filters | Array |
| `cmsPageCollectionFilters` | Register CMS page query filters | Array |
| `widgetCollectionFilters` | Register widget query filters | Array |
| `attributeCollectionFilters` | Register attribute query filters | Array |

Sources: [packages/evershop/src/modules/cms/bootstrap.js:12-239](), [packages/evershop/src/modules/catalog/bootstrap.js:16-137]()

### Widget Registry

The widget registry manages CMS widget types. Widgets are reusable content components that can be placed in different areas of the site.

**Widget Registration and Usage Flow**

```mermaid
graph TB
    subgraph "Bootstrap Phase"
        REGISTER["registerWidget(widgetConfig)"]
        WIDGET_MGR["WidgetManager.registerWidget()"]
        VALIDATION["Validate widget config"]
        STORE["Store in widgets Map"]
    end
    
    subgraph "Widget Configuration"
        TYPE["type: 'text_block'"]
        NAME["name: 'Text block'"]
        SETTING_COMP["settingComponent: path"]
        COMP["component: path"]
        ENABLED["enabled: true"]
    end
    
    subgraph "Runtime Usage"
        GET_ENABLED["getEnabledWidgets()"]
        FREEZE["Freeze WidgetManager"]
        LOAD_INSTANCES["loadWidgetInstances(request)"]
        RENDER["Render widget components"]
    end
    
    TYPE --> REGISTER
    NAME --> REGISTER
    SETTING_COMP --> REGISTER
    COMP --> REGISTER
    ENABLED --> REGISTER
    
    REGISTER --> WIDGET_MGR
    WIDGET_MGR --> VALIDATION
    VALIDATION --> STORE
    
    STORE --> GET_ENABLED
    GET_ENABLED --> FREEZE
    FREEZE --> LOAD_INSTANCES
    LOAD_INSTANCES --> RENDER
```

Sources: [packages/evershop/src/lib/widget/widgetManager.ts:66-385](), [packages/evershop/src/modules/cms/bootstrap.js:157-215]()

### Widget Manager Implementation

The `WidgetManager` class enforces immutability after the first read operation:

| Method | Purpose | Mutates State | Available After Freeze |
|--------|---------|---------------|----------------------|
| `registerWidget(widget)` | Register new widget type | Yes | No |
| `updateWidget(type, updates)` | Update existing widget | Yes | No |
| `removeWidget(type)` | Remove widget type | Yes | No |
| `getWidget(type)` | Retrieve widget by type | No | Yes |
| `getAllWidgets()` | Get all widgets (freezes manager) | No (freezes) | Yes |
| `getEnabledWidgets()` | Get enabled widgets (freezes manager) | No (freezes) | Yes |

The freeze mechanism prevents runtime modifications after the build system has processed widget registrations. This ensures consistency between build-time code generation and runtime widget availability.

Sources: [packages/evershop/src/lib/widget/widgetManager.ts:66-385](), [packages/evershop/src/lib/widget/tests/unit/widgetManager.test.js:44-166]()

## Configuration Extension

Modules extend the application's configuration schema to add module-specific settings validated at runtime.

### Configuration Schema Extension Pattern

Each module can extend the global configuration schema using the `configurationSchema` processor:

**Configuration Schema Extension Flow**

```mermaid
graph LR
    subgraph "Module Bootstrap"
        CMS_BOOT["cms/bootstrap.js"]
        CAT_BOOT["catalog/bootstrap.js"]
        OTHER_BOOT["other modules..."]
    end
    
    subgraph "Schema Extension"
        BASE_SCHEMA["Base Schema: {}"]
        PROC_CMS["addProcessor('configurationSchema', mergeCmsSchema)"]
        PROC_CAT["addProcessor('configurationSchema', mergeCatalogSchema)"]
        MERGED["Merged Schema with all module properties"]
    end
    
    subgraph "Configuration Loading"
        CONFIG_FILES["config/default.json, production.json"]
        VALIDATE["Validate against merged schema"]
        FINAL_CONFIG["Final validated config object"]
    end
    
    CMS_BOOT --> PROC_CMS
    CAT_BOOT --> PROC_CAT
    OTHER_BOOT --> PROC_CAT
    
    BASE_SCHEMA --> PROC_CMS
    PROC_CMS --> PROC_CAT
    PROC_CAT --> MERGED
    
    MERGED --> VALIDATE
    CONFIG_FILES --> VALIDATE
    VALIDATE --> FINAL_CONFIG
```

Sources: [packages/evershop/src/modules/cms/bootstrap.js:12-133](), [packages/evershop/src/modules/catalog/bootstrap.js:18-64]()

### CMS Configuration Schema Example

The CMS module defines theme configuration structure:

```javascript
addProcessor('configurationSchema', (schema) => {
  merge(schema, {
    properties: {
      themeConfig: {
        type: 'object',
        properties: {
          logo: {
            type: 'object',
            properties: {
              alt: { type: 'string' },
              src: { type: 'string', format: 'uri-reference' },
              width: { type: 'integer' },
              height: { type: 'integer' }
            }
          },
          headTags: { /* ... */ }
        }
      },
      system: {
        type: 'object',
        properties: {
          file_storage: {
            type: 'string',
            enum: ['local']
          }
        }
      }
    }
  });
  return schema;
});
```

Sources: [packages/evershop/src/modules/cms/bootstrap.js:12-133]()

### Default Configuration

Modules set default values using the `config` module:

```javascript
config.util.setModuleDefaults('themeConfig', {
  logo: {
    alt: undefined,
    src: undefined,
    width: undefined,
    height: undefined
  },
  headTags: {
    links: [],
    metas: [],
    scripts: [],
    bases: []
  },
  copyRight: `© 2022 Evershop. All Rights Reserved.`
});
```

Sources: [packages/evershop/src/modules/cms/bootstrap.js:135-150]()

## Collection Filters

Modules register collection filters to enable querying and filtering of data collections. Filters are processors that build query constraints for database collections.

### Collection Filter Registration Pattern

**Collection Filter System**

```mermaid
graph TB
    subgraph "Filter Registration"
        DEFAULT_FILTERS["registerDefaultProductCollectionFilters"]
        PAGINATION["defaultPaginationFilters"]
        ADD_PROC_1["addProcessor('productCollectionFilters', ..., priority: 1)"]
        ADD_PROC_2["addProcessor('productCollectionFilters', ..., priority: 2)"]
    end
    
    subgraph "Filter Array Build"
        EMPTY["filters = []"]
        APPLY_DEFAULT["Apply default filters"]
        APPLY_PAGINATION["Apply pagination filters"]
        FINAL_FILTERS["Final filter array"]
    end
    
    subgraph "Query Execution"
        QUERY["ProductCollection.init(filters)"]
        APPLY_FILTERS["Apply each filter to query builder"]
        EXECUTE["Execute SQL query"]
        RESULTS["Paginated results"]
    end
    
    DEFAULT_FILTERS --> ADD_PROC_1
    PAGINATION --> ADD_PROC_2
    
    ADD_PROC_1 --> EMPTY
    ADD_PROC_2 --> EMPTY
    
    EMPTY --> APPLY_DEFAULT
    APPLY_DEFAULT --> APPLY_PAGINATION
    APPLY_PAGINATION --> FINAL_FILTERS
    
    FINAL_FILTERS --> QUERY
    QUERY --> APPLY_FILTERS
    APPLY_FILTERS --> EXECUTE
    EXECUTE --> RESULTS
```

Sources: [packages/evershop/src/modules/catalog/bootstrap.js:84-130](), [packages/evershop/src/modules/cms/bootstrap.js:218-239]()

### Filter Types by Collection

| Collection Type | Processor Key | Default Filters | Pagination |
|----------------|---------------|-----------------|------------|
| Products | `productCollectionFilters` | `registerDefaultProductCollectionFilters` | Yes |
| Categories | `categoryCollectionFilters` | `registerDefaultCategoryCollectionFilters` | Yes |
| Collections | `collectionCollectionFilters` | `registerDefaultCollectionCollectionFilters` | Yes |
| Attributes | `attributeCollectionFilters` | `registerDefaultAttributeCollectionFilters` | Yes |
| Attribute Groups | `attributeGroupCollectionFilters` | None | Yes |
| CMS Pages | `cmsPageCollectionFilters` | `registerDefaultPageCollectionFilters` | Yes |
| Widgets | `widgetCollectionFilters` | `registerDefaultWidgetCollectionFilters` | Yes |

Sources: [packages/evershop/src/modules/catalog/bootstrap.js:84-137](), [packages/evershop/src/modules/cms/bootstrap.js:218-239]()

## Module Interaction Patterns

Modules interact through well-defined extension points rather than direct dependencies.

### Cart Item Field Extension

The catalog module extends cart functionality by registering custom fields:

```javascript
// In catalog/bootstrap.js
addProcessor('cartItemFields', registerCartItemProductUrlField, 0);
addProcessor('cartItemFields', registerCartItemVariantOptionsField, 0);
```

This allows the catalog module to add product-specific data to cart items without modifying the cart module's code.

Sources: [packages/evershop/src/modules/catalog/bootstrap.js:16-17]()

### GraphQL Type Extension

Modules extend GraphQL types through widget resolvers and custom queries:

**GraphQL Widget Query Resolution**

```mermaid
graph TB
    subgraph "GraphQL Query"
        QUERY["query { widgetTypes { code, name, description } }"]
    end
    
    subgraph "Widget Resolver"
        RESOLVER["Widget.resolvers.js"]
        GET_ENABLED["getEnabledWidgets()"]
        MAP_TYPES["Map to GraphQL type structure"]
    end
    
    subgraph "Widget Manager"
        MGR["WidgetManager"]
        REGISTERED["Registered widgets from all modules"]
        FILTER_ENABLED["Filter enabled=true"]
    end
    
    subgraph "Response"
        TYPES["[{ code: 'text_block', name: 'Text block', ... }, ...]"]
    end
    
    QUERY --> RESOLVER
    RESOLVER --> GET_ENABLED
    GET_ENABLED --> MGR
    MGR --> REGISTERED
    REGISTERED --> FILTER_ENABLED
    FILTER_ENABLED --> MAP_TYPES
    MAP_TYPES --> TYPES
```

Sources: [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js:24-50](), [packages/evershop/src/lib/widget/widgetManager.ts:321-332]()

## Widget Instance Loading

Widget instances are dynamically loaded based on the current route and widget placement configuration.

### Widget Loading Process

The `loadWidgetInstances` service determines which widget instances to load based on context:

| Context | Widget Selection Criteria |
|---------|--------------------------|
| Admin Widget Edit | Load single widget by UUID from request params |
| Admin Widget New | Load widget type defaults for the specified type |
| Admin Other Routes | Load no widgets |
| Storefront Routes | Load all enabled widgets where `status=true` and route matches |

**Widget Instance Loading Decision Tree**

```mermaid
graph TB
    START["loadWidgetInstances(request)"]
    
    CHECK_ROUTE{"Is Admin Route?"}
    CHECK_EDIT{"route.id === 'widgetEdit'?"}
    CHECK_NEW{"route.id === 'widgetNew'?"}
    
    LOAD_SINGLE["Load widget by UUID"]
    LOAD_DEFAULT["Load widget type defaults"]
    LOAD_NONE["Return empty array"]
    LOAD_ENABLED["Query: status=true AND (route='all' OR route=currentRoute)"]
    
    START --> CHECK_ROUTE
    CHECK_ROUTE -->|Yes| CHECK_EDIT
    CHECK_ROUTE -->|No| LOAD_ENABLED
    
    CHECK_EDIT -->|Yes| LOAD_SINGLE
    CHECK_EDIT -->|No| CHECK_NEW
    
    CHECK_NEW -->|Yes| LOAD_DEFAULT
    CHECK_NEW -->|No| LOAD_NONE
    
    LOAD_SINGLE --> RESULT["Return widget instances"]
    LOAD_DEFAULT --> RESULT
    LOAD_ENABLED --> RESULT
    LOAD_NONE --> RESULT
```

Sources: [packages/evershop/src/modules/cms/services/widget/loadWidgetInstances.js:7-50]()

### Widget Route Matching

Widgets use a JSON array field to specify which routes they appear on:

```javascript
// Query for widgets on specific route
query.addRaw('AND', `(route @> '["all"]' OR route @> '["${route.id}"]')`);
```

This allows widgets to be displayed on all routes (`["all"]`) or specific routes (`["productView", "categoryView"]`).

Sources: [packages/evershop/src/modules/cms/services/widget/loadWidgetInstances.js:39-39]()

## Module Code Organization

### GraphQL Integration

Modules define GraphQL queries and fragments that are processed during the build phase:

**GraphQL File Processing**

```mermaid
graph LR
    subgraph "Component Files"
        COMP["Component.jsx"]
        QUERY_EXPORT["export const query = `...`"]
        FRAG_EXPORT["export const fragments = `...`"]
        VAR_EXPORT["export const variables = `...`"]
    end
    
    subgraph "Build Phase"
        PARSE["parseGraphqlByFile(module)"]
        EXTRACT["Extract query, fragments, variables"]
        ALIAS["Generate unique aliases"]
        TRANSFORM["Transform to JSON"]
    end
    
    subgraph "Runtime"
        MERGED_QUERY["Merged query with all fragments"]
        EXECUTE["Execute GraphQL query"]
        HYDRATE["Hydrate component props"]
    end
    
    COMP --> PARSE
    QUERY_EXPORT --> PARSE
    FRAG_EXPORT --> PARSE
    VAR_EXPORT --> PARSE
    
    PARSE --> EXTRACT
    EXTRACT --> ALIAS
    ALIAS --> TRANSFORM
    
    TRANSFORM --> MERGED_QUERY
    MERGED_QUERY --> EXECUTE
    EXECUTE --> HYDRATE
```

Sources: [packages/evershop/src/lib/webpack/util/parseGraphqlByFile.js:8-224](), [packages/evershop/src/modules/cms/pages/admin/widgetGrid/NewWidgetButton.tsx:66-75]()

### Component Query Example

Components export GraphQL queries that are processed by the build system:

```javascript
export const query = `
  query Query {
    widgetTypes {
      code
      name
      description
      createWidgetUrl
    }
  }
`;
```

The build system:
1. Parses the query string
2. Generates unique aliases for fields to prevent collisions
3. Extracts variable definitions and fragments
4. Merges queries from all components in the same route
5. Generates a single optimized GraphQL query

Sources: [packages/evershop/src/modules/cms/pages/admin/widgetGrid/NewWidgetButton.tsx:66-75](), [packages/evershop/src/lib/webpack/util/parseGraphqlByFile.js:18-104]()

## Module Loading Lifecycle

The complete module loading and initialization lifecycle follows this sequence:

| Phase | Action | Description |
|-------|--------|-------------|
| 1. Discovery | Scan directories | Load all `bootstrap.js` files from `modules/` and `extensions/` |
| 2. Dependency Order | Sort modules | Determine execution order based on dependencies (e.g., base before others) |
| 3. Bootstrap Execution | Execute functions | Call each module's default export function |
| 4. Registry Population | Store registrations | Add processors, widgets, hooks to registries |
| 5. Configuration Merge | Build config schema | Merge all configuration extensions into final schema |
| 6. Default Application | Set defaults | Apply module defaults to configuration |
| 7. Validation | Validate config | Ensure configuration matches merged schema |
| 8. Freeze | Lock registries | Prevent further mutations to widget and other managers |
| 9. Route Building | Generate routes | Build route table from page components |
| 10. GraphQL Schema | Build schema | Generate GraphQL schema from type definitions |

This lifecycle ensures that all modules have the opportunity to register their capabilities before the application starts serving requests.

Sources: High-level system diagrams (Diagram 6), [packages/evershop/src/modules/cms/bootstrap.js:11-240](), [packages/evershop/src/modules/catalog/bootstrap.js:15-158]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/evershop/src/components/common/Editor.scss](packages/evershop/src/components/common/Editor.scss)
- [packages/evershop/src/lib/util/filterOperationMap.ts](packages/evershop/src/lib/util/filterOperationMap.ts)
- [packages/evershop/src/lib/webpack/createBaseConfig.js](packages/evershop/src/lib/webpack/createBaseConfig.js)
- [packages/evershop/src/lib/webpack/dev/createConfigClient.js](packages/evershop/src/lib/webpack/dev/createConfigClient.js)
- [packages/evershop/src/lib/webpack/loaders/AreaLoader.js](packages/evershop/src/lib/webpack/loaders/AreaLoader.js)
- [packages/evershop/src/lib/webpack/plugins/Tailwindcss.ts](packages/evershop/src/lib/webpack/plugins/Tailwindcss.ts)
- [packages/evershop/src/lib/webpack/prod/createConfigClient.js](packages/evershop/src/lib/webpack/prod/createConfigClient.js)
- [packages/evershop/src/modules/auth/pages/admin/adminLogin/LoginForm.scss](packages/evershop/src/modules/auth/pages/admin/adminLogin/LoginForm.scss)
- [packages/evershop/src/modules/base/pages/admin/all/global.scss](packages/evershop/src/modules/base/pages/admin/all/global.scss)
- [packages/evershop/src/modules/base/pages/frontStore/all/global.scss](packages/evershop/src/modules/base/pages/frontStore/all/global.scss)
- [packages/evershop/src/modules/catalog/services/AttributeGroupCollection.js](packages/evershop/src/modules/catalog/services/AttributeGroupCollection.js)
- [packages/evershop/src/modules/catalog/services/registerDefaultAttributeCollectionFilters.js](packages/evershop/src/modules/catalog/services/registerDefaultAttributeCollectionFilters.js)
- [packages/evershop/src/modules/catalog/services/registerDefaultCategoryCollectionFilters.js](packages/evershop/src/modules/catalog/services/registerDefaultCategoryCollectionFilters.js)
- [packages/evershop/src/modules/catalog/services/registerDefaultCollectionCollectionFilters.js](packages/evershop/src/modules/catalog/services/registerDefaultCollectionCollectionFilters.js)
- [packages/evershop/src/modules/cms/services/registerDefaultPageCollectionFilters.js](packages/evershop/src/modules/cms/services/registerDefaultPageCollectionFilters.js)
- [packages/evershop/src/modules/cms/services/registerDefaultWidgetCollectionFilters.js](packages/evershop/src/modules/cms/services/registerDefaultWidgetCollectionFilters.js)
- [packages/evershop/src/modules/cms/services/tailwind.frontStore.config.js](packages/evershop/src/modules/cms/services/tailwind.frontStore.config.js)
- [packages/evershop/src/modules/customer/services/registerDefaultCustomerCollectionFilters.js](packages/evershop/src/modules/customer/services/registerDefaultCustomerCollectionFilters.js)
- [packages/evershop/src/modules/oms/services/registerDefaultOrderCollectionFilters.js](packages/evershop/src/modules/oms/services/registerDefaultOrderCollectionFilters.js)
- [packages/evershop/src/modules/promotion/services/registerDefaultCouponCollectionFilters.js](packages/evershop/src/modules/promotion/services/registerDefaultCouponCollectionFilters.js)

</details>



The EverShop build system transforms source code into optimized client-side and server-side bundles for both the admin interface and front store. It uses Webpack for module bundling, SWC for fast minification, and provides specialized loaders for React components, GraphQL queries, SCSS/Tailwind CSS processing, and translations.

## Overview

The build system bridges development code and the runtime environment through two distinct pipelines: a development mode with hot module replacement (HMR) and fast rebuilds, and a production mode with aggressive optimization and code splitting.

```mermaid
flowchart TD
    subgraph "Build Process"
        Source["Source Code"] --> ModuleLoader["Module Loader"]
        ModuleLoader --> RouteLoader["Route Loader"]
        ModuleLoader --> ExtensionLoader["Extension Loader"]
        
        RouteLoader --> EntryGenerator["Entry Generator"]
        ExtensionLoader --> EntryGenerator
        
        EntryGenerator --> ClientBuild["Webpack Client Build"]
        EntryGenerator --> ServerBuild["Webpack Server Build"]
        
        ClientBuild --> ClientBundle["Client Bundle"]
        ServerBuild --> ServerBundle["Server Bundle"]
    end
    
    subgraph "Runtime"
        ServerBundle --> ExpressApp["Express Application"]
        ClientBundle --> StaticServing["Static File Serving"]
    end
```

Sources: [packages/evershop/bin/build/index.js](), [packages/evershop/bin/lib/buildEntry.js]()

## Build Modes

### Development Mode

The development build configuration (`createConfigClient` in dev mode) provides:

- **Hot Module Replacement**: Uses `webpack.HotModuleReplacementPlugin` and `ReactRefreshWebpackPlugin` for instant updates
- **Fast Source Maps**: `eval-cheap-module-source-map` for quick rebuilds
- **In-Memory Bundling**: Assets served via `webpack-dev-middleware`
- **Watch Mode**: Monitors file changes with `aggregateTimeout: 300ms`
- **Style Processing**: Injects CSS via `style-loader` for instant updates

Sources: [packages/evershop/src/lib/webpack/dev/createConfigClient.js:137-166]()

### Production Mode

The production build configuration generates optimized assets:

- **SWC Minification**: Uses `SwcMinifyWebpackPlugin` for fast JavaScript minification with compression and mangling
- **Code Splitting**: Separates vendor chunks, common components, and route-specific code
- **CSS Extraction**: Extracts CSS to separate files via `MiniCssExtractPlugin` with content hashing
- **Tailwind Optimization**: Processes Tailwind directives and purges unused styles per route
- **Asset Hashing**: Uses `[contenthash]` and `[fullhash]` for cache busting

Sources: [packages/evershop/src/lib/webpack/prod/createConfigClient.js:98-103](), [packages/evershop/src/lib/webpack/createBaseConfig.js:188-204]()

## Core Components

### Entry Point Generation

The entry generation process is a critical part of the build system that creates the necessary client and server entry points for each route.

```mermaid
flowchart TD
    Routes["Routes Configuration"] --> RouteFilter["Filter Routes for Build"]
    RouteFilter --> BuildEntry["buildEntry Function"]
    
    BuildEntry --> |"For Each Route"| EntryPoints
    
    subgraph "EntryPoints"
        direction TB
        ClientEntry["Client Entry (React Hydration)"] 
        ServerEntry["Server Entry (SSR Rendering)"]
        GraphQLQuery["GraphQL Query Definition"]
    end
    
    EntryPoints --> WebpackConfig["Webpack Configuration"]
    WebpackConfig --> |"Client Config"| ClientBuild["Client Build Process"]
    WebpackConfig --> |"Server Config"| ServerBuild["Server Build Process"]
```

Sources: [packages/evershop/bin/lib/buildEntry.js](), [packages/evershop/bin/build/complie.js]()

The build entry process:

1. Collects components by route
2. Extracts component layouts to build the area structure
3. Generates client-side entry with React hydration
4. Creates server-side entry for server-side rendering
5. Processes GraphQL queries for data fetching

Here's how the entry generation creates both client and server entries:

```mermaid
flowchart LR
    subgraph "Client Entry"
        direction TB
        ReactDOM["ReactDOM.hydrate()"]
        HydrateComponent["Hydrate Component"]
        AreaComponents["Area Components"]
    end
    
    subgraph "Server Entry"
        direction TB
        ReactDOM2["React Server Rendering"]
        AreaComponents2["Area Components"]
        QueryFile["GraphQL Query File"]
    end
    
    Components["Route Components"] --> |"Layout Extraction"| AreaComponents
    Components --> |"Layout Extraction"| AreaComponents2
    Components --> |"GraphQL Parsing"| QueryFile
```

Sources: [packages/evershop/bin/lib/buildEntry.js:26-140](), [packages/evershop/src/lib/webpack/util/parseGraphql.js]()

### Webpack Configuration Structure

The build system uses a layered configuration approach:

```mermaid
flowchart TD
    createBaseConfig["createBaseConfig(isServer)"] --> BaseLoaders["Base Loaders"]
    createBaseConfig --> BasePlugins["Base Plugins"]
    createBaseConfig --> ResolveAliases["Resolve Aliases"]
    
    BaseLoaders --> LayoutLoader["LayoutLoader"]
    BaseLoaders --> GraphqlLoader["GraphqlLoader"]
    BaseLoaders --> TranslationLoader["TranslationLoader"]
    
    createBaseConfig --> |"isServer=false"| DevConfig["createConfigClient (dev)"]
    createBaseConfig --> |"isServer=false"| ProdClientConfig["createConfigClient (prod)"]
    createBaseConfig --> |"isServer=true"| ProdServerConfig["createConfigServer (prod)"]
    
    DevConfig --> StyleLoader["style-loader"]
    DevConfig --> ReactRefresh["ReactRefreshWebpackPlugin"]
    DevConfig --> HMR["HotModuleReplacementPlugin"]
    
    ProdClientConfig --> MiniCss["MiniCssExtractPlugin"]
    ProdClientConfig --> TailwindPlugin["Tailwindcss Plugin"]
    ProdClientConfig --> SplitChunks["Code Splitting"]
    
    ProdServerConfig --> ServerOutput["ES Module Output"]
```

Sources: [packages/evershop/src/lib/webpack/createBaseConfig.js:31-208](), [packages/evershop/src/lib/webpack/dev/createConfigClient.js:12-192](), [packages/evershop/src/lib/webpack/prod/createConfigClient.js:13-250]()

## Custom Loaders

EverShop implements specialized webpack loaders to process different aspects of the codebase:

### AreaLoader

The `AreaLoader` processes the client entry point (`common/react/client/Index.js`) to dynamically inject component mappings for each route's areas. It:

1. Parses component files to extract `export const layout = { areaId, sortOrder }` declarations using regex
2. Generates unique component keys via `generateComponentKey(modulePath)`
3. Builds a nested structure: `{ [routeId]: { [areaId]: { [componentId]: { sortOrder, component } } } }`
4. Injects widget components into a special `'*'` area for each route
5. Replaces the `/** render */` placeholder with import statements and the components object

Sources: [packages/evershop/src/lib/webpack/loaders/AreaLoader.js:84-116]()

### LayoutLoader

The `LayoutLoader` processes component files to extract layout metadata without executing the code. It uses regex to parse `export const layout = { ... }` declarations.

Sources: [packages/evershop/src/lib/webpack/createBaseConfig.js:59-62]()

### GraphqlLoader

The `GraphqlLoader` extracts GraphQL queries from component files. It parses GraphQL query strings embedded in components and makes them available for compilation.

Sources: [packages/evershop/src/lib/webpack/createBaseConfig.js:64-68]()

### TranslationLoader

The `TranslationLoader` loads CSV translation files and injects translation data into components. It uses the `loadCsvTranslationFiles()` helper to aggregate translations from all modules and extensions.

Sources: [packages/evershop/src/lib/webpack/createBaseConfig.js:70-81]()

## CSS and SCSS Processing

### Development CSS Pipeline

The development configuration processes stylesheets with context-aware Tailwind compilation:

```mermaid
flowchart LR
    SCSS["*.scss / *.css"] --> postcssLoader["postcss-loader"]
    postcssLoader --> ContextDetection["Context Detection"]
    ContextDetection --> |"admin/all/global.scss"| AdminTailwind["tailwindcss + postcss-prefix-selector (.admin)"]
    ContextDetection --> |"frontStore/all/global.scss"| FrontTailwind["tailwindcss + postcss-prefix-selector (.frontStore)"]
    ContextDetection --> |"Other Files"| Autoprefixer["autoprefixer only"]
    AdminTailwind --> sassLoader["sass-loader"]
    FrontTailwind --> sassLoader
    Autoprefixer --> sassLoader
    sassLoader --> cssLoader["css-loader"]
    cssLoader --> styleLoader["style-loader"]
    styleLoader --> InlinedCSS["Injected <style> tags"]
```

The dev configuration uses dynamic postcss options based on file path to apply Tailwind only to global stylesheets, with prefixing to scope admin and frontstore styles separately.

Sources: [packages/evershop/src/lib/webpack/dev/createConfigClient.js:30-135]()

### Production CSS Pipeline

In production, CSS is extracted to separate files and optimized:

```mermaid
flowchart TD
    SCSS["*.scss / *.css"] --> sassLoader["sass-loader"]
    sassLoader --> cssLoader["css-loader (url: false)"]
    cssLoader --> MiniCssExtract["MiniCssExtractPlugin.loader"]
    MiniCssExtract --> ExtractedCSS["Separate CSS Files"]
    
    ExtractedCSS --> TailwindPlugin["Tailwindcss Plugin"]
    JSBundle["Route JS Bundle"] --> TailwindPlugin
    TailwindPlugin --> TailwindProcess["postcss + tailwindcss"]
    TailwindProcess --> CleanCSS["CleanCSS (level: 2)"]
    CleanCSS --> OptimizedCSS["Minified CSS with Purged Tailwind"]
```

The `Tailwindcss` plugin post-processes extracted CSS by:
1. Prepending Tailwind directives (`@tailwind base/components/utilities`)
2. Analyzing route JS bundles to determine used classes
3. Running postcss with tailwindcss using JS content as the source
4. Minifying with CleanCSS level 2 optimizations

Sources: [packages/evershop/src/lib/webpack/prod/createConfigClient.js:76-95](), [packages/evershop/src/lib/webpack/plugins/Tailwindcss.ts:96-135]()

## Code Splitting Strategy

The production build implements a sophisticated code splitting strategy to optimize caching and reduce bundle sizes:

### Chunk Configuration

```mermaid
flowchart TD
    RouteEntry["Route Entry Point"] --> SplitChunks["splitChunks.cacheGroups"]
    
    SplitChunks --> AdminVendor["adminVendor (priority: 20)"]
    SplitChunks --> FrontVendor["frontstoreVendor (priority: 20)"]
    SplitChunks --> Common["common (priority: 15)"]
    SplitChunks --> AdminComp["adminComponents (priority: 10)"]
    SplitChunks --> FrontComp["frontstoreComponents (priority: 10)"]
    
    AdminVendor --> |"node_modules (admin routes only)"| AdminVendorChunk["admin-vendor chunk"]
    FrontVendor --> |"node_modules (frontstore routes)"| FrontVendorChunk["frontstore-vendor chunk"]
    Common --> |"@components/common"| CommonChunk["common chunk"]
    AdminComp --> |"@components/admin"| AdminCompChunk["admin-components chunk"]
    FrontComp --> |"@components/frontStore"| FrontCompChunk["frontstore-components chunk"]
    
    RouteEntry --> RouteChunk["route-specific chunk"]
```

### Vendor Chunk Strategy

The vendor chunks exclude `@evershop/evershop` core and extension packages to ensure they're always fresh. The test function normalizes paths and checks:

1. Must be from `node_modules`
2. Must not be CSS (`module.type !== 'css/mini-extract'`)
3. Must not be `@evershop/evershop` core package
4. Must not be any enabled extension package

Sources: [packages/evershop/src/lib/webpack/prod/createConfigClient.js:109-246]()

### HTML Generation

For each route, `HtmlWebpackPlugin` generates an `index.json` manifest with filtered chunk arrays:

```json
{
  "js": ["admin-vendor/...", "common/...", "admin-components/...", "routeId/..."],
  "css": ["routeId/...css"]
}
```

Admin routes exclude `frontstore-vendor` chunks and vice versa via the `templateContent` filter function.

Sources: [packages/evershop/src/lib/webpack/prod/createConfigClient.js:26-72]()

## Build Commands

EverShop provides several CLI commands for the build process:

| Command | Description | Configuration File |
|---------|-------------|-------------------|
| `evershop dev` | Development mode with HMR | [webpack/dev/*.js]() |
| `evershop build` | Production build | [webpack/prod/*.js]() |
| `evershop start` | Run built application | N/A |

Sources: [packages/evershop/package.json:12-22]()

## Module Resolution and Aliases

The base configuration establishes module resolution rules:

### Alias Configuration

```mermaid
flowchart LR
    Aliases["config.resolve.alias"] --> EvershopCore["@evershop/evershop/components"]
    Aliases --> ComponentsAlias["@components"]
    Aliases --> ReactAlias["react / react-dom"]
    
    ComponentsAlias --> ThemeDist["theme/dist/components"]
    ComponentsAlias --> ExtDist["extensions/*/dist/components"]
    ComponentsAlias --> CoreDist["packages/evershop/components"]
    
    ReactAlias --> SingleReact["Deduplicated React instances"]
```

The `@components` alias is an array of paths searched in order:
1. Enabled theme's `dist/components` (if theme exists)
2. Each enabled extension's `dist/components` directory
3. Core `packages/evershop/components` directory

This ensures extension and theme components can override core components when imported via `@components`.

Sources: [packages/evershop/src/lib/webpack/createBaseConfig.js:139-183]()

### Extension Watching

The development configuration uses snapshot management to watch extensions in `node_modules`:

```javascript
config.snapshot = {
  managedPaths: [new RegExp(managedPathsPattern)]
};
```

The pattern excludes `@evershop/evershop` and extension packages from managed paths, forcing webpack to watch for changes in these locations even though they're in `node_modules`.

Sources: [packages/evershop/src/lib/webpack/dev/createConfigClient.js:171-189]()

## SWC Minification

In production mode, the build uses `SwcMinifyWebpackPlugin` for fast JavaScript minification:

```javascript
new SwcMinifyWebpackPlugin({
  compress: true,
  mangle: true,
  module: true,
  sourceMap: true,
  keep_classnames: false,
  keep_fnames: false,
  safari10: true
})
```

This provides significantly faster minification than Terser while maintaining compatibility. The `--skip-minify` flag can disable minification for debugging.

Sources: [packages/evershop/src/lib/webpack/createBaseConfig.js:188-204]()

## Production Build Process

The production build process creates optimized assets for deployment:

```mermaid
flowchart TD
    Build["npm run build"] --> CleanBuild["Clean Build Directory"]
    CleanBuild --> BuildEntry["Build Entry Files"]
    BuildEntry --> WebpackCompile["Webpack Compile"]
    
    WebpackCompile --> |"Client"| ClientBundle["Client Bundle"]
    WebpackCompile --> |"Server"| ServerBundle["Server Bundle"]
    
    ClientBundle --> AssetManifest["Asset Manifest"]
    ServerBundle --> SSR["Server-Side Rendering"]
```

Sources: [packages/evershop/bin/build/index.js:40-46](), [packages/evershop/bin/build/complie.js]()

## Tailwind Configuration Handling

Tailwind CSS is configured separately for admin and frontstore contexts:

### Configuration Loading

The `getTailwindConfig()` function loads context-specific Tailwind configurations:
- **Admin**: Loads `tailwind.admin.config.js` from the CMS module
- **Frontstore**: Loads `tailwind.frontStore.config.js` from the CMS module

These configurations define color schemes, typography, and plugin settings specific to each context.

Sources: [packages/evershop/src/modules/cms/services/tailwind.frontStore.config.js:3-37]()

### Prefix Scoping

In development, postcss applies prefix selectors to scope Tailwind utilities:
- Admin styles are prefixed with `.admin`
- Frontstore styles are prefixed with `.frontStore`

The transformer excludes `:root`, `html`, `body`, and `*` selectors from prefixing, and skips selectors already containing the prefix.

Sources: [packages/evershop/src/lib/webpack/dev/createConfigClient.js:46-117]()

### Production Optimization

The `Tailwindcss` plugin optimizes Tailwind in production by:
1. Collecting all JS files for a route via `getRouteJSContent()`
2. Extracting CSS files for the route via `getRouteCSSAssets()`
3. Processing each CSS file with Tailwind directives prepended
4. Using route JS content as the PurgeCSS source: `{ raw: jsContent, extension: 'js' }`
5. Minifying the result with CleanCSS level 2

Sources: [packages/evershop/src/lib/webpack/plugins/Tailwindcss.ts:44-135]()

## File Structure

The build system generates output files in a specific structure:

```
.evershop/build/
├── admin/
│   └── [routeId]/
│       ├── client/
│       │   ├── [hash].js
│       │   ├── [hash].css
│       │   └── index.json
│       └── server/
│           └── index.js
└── frontStore/
    └── [routeId]/
        ├── client/
        │   ├── [hash].js
        │   ├── [hash].css
        │   └── index.json
        └── server/
            └── index.js
```

Sources: [packages/evershop/src/lib/webpack/prod/createConfigClient.js:34-38]()

## Conclusion

The EverShop build system provides a robust foundation for transforming the application's source code into optimized bundles for both client and server environments. The system is designed to support both rapid development with instant feedback and efficient production deployments with optimized assets.

---

# Page: Database and Query Builder

# Database and Query Builder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/create-evershop-app/README.md](packages/create-evershop-app/README.md)
- [packages/create-evershop-app/createEverShopApp.js](packages/create-evershop-app/createEverShopApp.js)
- [packages/create-evershop-app/package.json](packages/create-evershop-app/package.json)
- [packages/evershop/package.json](packages/evershop/package.json)
- [packages/evershop/src/modules/auth/migration/Version-1.0.1.js](packages/evershop/src/modules/auth/migration/Version-1.0.1.js)
- [packages/evershop/src/modules/catalog/api/addProductToCategory/[context]bodyParser[auth].js](packages/evershop/src/modules/catalog/api/addProductToCategory/[context]bodyParser[auth].js)
- [packages/evershop/src/modules/catalog/api/addProductToCategory/addProducts.js](packages/evershop/src/modules/catalog/api/addProductToCategory/addProducts.js)
- [packages/evershop/src/modules/catalog/api/addProductToCategory/payloadSchema.json](packages/evershop/src/modules/catalog/api/addProductToCategory/payloadSchema.json)
- [packages/evershop/src/modules/catalog/api/addProductToCategory/route.json](packages/evershop/src/modules/catalog/api/addProductToCategory/route.json)
- [packages/evershop/src/modules/catalog/api/addProductToCollection/addProducts.js](packages/evershop/src/modules/catalog/api/addProductToCollection/addProducts.js)
- [packages/evershop/src/modules/catalog/api/removeProductFromCategory/[context]bodyParser[auth].js](packages/evershop/src/modules/catalog/api/removeProductFromCategory/[context]bodyParser[auth].js)
- [packages/evershop/src/modules/catalog/api/removeProductFromCategory/removeProducts.js](packages/evershop/src/modules/catalog/api/removeProductFromCategory/removeProducts.js)
- [packages/evershop/src/modules/catalog/api/removeProductFromCategory/route.json](packages/evershop/src/modules/catalog/api/removeProductFromCategory/route.json)
- [packages/evershop/src/modules/catalog/api/removeProductFromCollection/removeProducts.js](packages/evershop/src/modules/catalog/api/removeProductFromCollection/removeProducts.js)
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.graphql](packages/evershop/src/modules/catalog/graphql/types/Category/Category.graphql)
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js](packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js)
- [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.graphql](packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.graphql)
- [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.resolvers.js](packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.resolvers.js)
- [packages/evershop/src/modules/catalog/pages/admin/collectionGrid/Grid.jsx](packages/evershop/src/modules/catalog/pages/admin/collectionGrid/Grid.jsx)

</details>



## Overview

EverShop uses PostgreSQL as its database and provides a custom query builder package (`@evershop/postgres-query-builder`) for database operations. The query builder offers a fluent API for constructing SQL queries with parameter binding, transaction management, and connection pooling.

Sources: [packages/evershop/package.json:144]()

## Database Stack

| Component | Package | Version | Purpose |
|-----------|---------|---------|---------|
| Database | PostgreSQL | 8.x+ | Primary data store |
| Driver | `pg` | ^8.16.3 | Node.js PostgreSQL client |
| Query Builder | `@evershop/postgres-query-builder` | ^2.0.1 | SQL query construction |
| Connection | `lib/postgres/connection.js` | - | Connection pool management |

### Database Layer Architecture

```mermaid
flowchart TD
    Modules["Module Services<br/>(catalog, checkout, oms)"] --> QB["@evershop/postgres-query-builder<br/>select(), insert(), update(), del()"]
    Modules --> Conn["lib/postgres/connection.js<br/>getConnection(), pool"]
    
    QB --> PG["pg driver<br/>Pool, Client"]
    Conn --> PG
    
    PG --> DB[("PostgreSQL<br/>Database")]
    
    subgraph "Query Types"
        Select["SelectQuery"]
        Insert["InsertQuery"]
        Update["UpdateQuery"]
        Delete["DeleteQuery"]
        Txn["Transaction Functions<br/>startTransaction()<br/>commit()<br/>rollback()"]
    end
    
    QB --> Select
    QB --> Insert
    QB --> Update
    QB --> Delete
    QB --> Txn
```

Sources: [packages/evershop/package.json:144,196](), [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:1](), [packages/evershop/src/modules/catalog/api/addProductToCollection/addProducts.js:1-8]()

## Query Builder API

### Top-Level Functions

The query builder exports factory functions for creating query objects:

| Function | Returns | Purpose |
|----------|---------|---------|
| `select()` | `SelectQuery` | Create SELECT query |
| `insert(table)` | `InsertQuery` | Create INSERT query |
| `update(table)` | `UpdateQuery` | Create UPDATE query |
| `del(table)` | `DeleteQuery` | Create DELETE query |
| `insertOnUpdate(table, conflictKeys)` | `InsertOnUpdateQuery` | Create UPSERT query |
| `execute(pool, sql, bindings)` | `Promise` | Execute raw SQL |
| `sql(rawSql)` | `RawSQL` | Create raw SQL fragment |

### Query Builder Function Usage Pattern

```mermaid
flowchart LR
    Import["import { select, insert, update, del }<br/>from '@evershop/postgres-query-builder'"]
    
    Import --> SelectCall["select()<br/>.from('table')"]
    Import --> InsertCall["insert('table')<br/>.given(data)"]
    Import --> UpdateCall["update('table')<br/>.given(data)"]
    Import --> DelCall["del('table')<br/>.where(...)"]
    
    SelectCall --> Chain["Chain Methods:<br/>.select()<br/>.leftJoin()<br/>.where()<br/>.orderBy()"]
    InsertCall --> Exec1[".execute(pool)"]
    UpdateCall --> Exec2[".execute(pool)"]
    DelCall --> Exec3[".execute(pool)"]
    Chain --> Load[".load(pool)<br/>or<br/>.execute(pool)"]
```

Sources: [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:1](), [packages/evershop/src/modules/catalog/api/addProductToCollection/addProducts.js:1-7]()

### SelectQuery Methods

| Method | Parameters | Purpose | Example |
|--------|-----------|---------|---------|
| `from(table)` | `table: string` | Specify table | `.from('category')` |
| `select(column, alias?)` | `column: string, alias?: string` | Add column to SELECT | `.select('category_id', 'id')` |
| `leftJoin(table, alias?)` | `table: string, alias?: string` | Add LEFT JOIN | `.leftJoin('category_description', 'des')` |
| `innerJoin(table, alias?)` | `table: string, alias?: string` | Add INNER JOIN | `.innerJoin('product')` |
| `on(left, op, right)` | `left: string, op: string, right: string` | Join condition | `.on('category.id', '=', 'des.category_id')` |
| `where(col, op, val)` | `col: string, op: string, val: any` | Add WHERE clause | `.where('status', '=', 1)` |
| `and(col, op, val)` | `col: string, op: string, val: any` | Add AND condition | `.and('parent_id', '=', null)` |
| `orderBy(col, dir)` | `col: string, dir: 'ASC'\|'DESC'` | Add ORDER BY | `.orderBy('position', 'ASC')` |
| `limit(offset, limit)` | `offset: number, limit: number` | Add LIMIT | `.limit(0, 20)` |
| `load(pool)` | `pool: Pool` | Execute and return single row | `await query.load(pool)` |
| `execute(pool)` | `pool: Pool` | Execute and return all rows | `await query.execute(pool)` |

Sources: [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:15-20,93-102,116-132]()

### InsertQuery and UpdateQuery Methods

| Method | Parameters | Purpose |
|--------|-----------|---------|
| `given(data)` | `data: object` | Provide data to insert/update |
| `prime(key, value)` | `key: string, value: any` | Set individual field |
| `where(col, op, val)` | `col: string, op: string, val: any` | Add WHERE (UPDATE only) |
| `execute(connection)` | `connection: Connection` | Execute query and return result |

Sources: [packages/evershop/src/modules/catalog/api/addProductToCollection/addProducts.js:57-78]()

## Connection Management

EverShop manages database connections through a connection pool provided by the `pg` package. The `lib/postgres/connection.js` module exports `pool` and `getConnection()`.

### Connection Pattern

```mermaid
sequenceDiagram
    participant S as Service/Resolver
    participant C as connection.js
    participant P as pg.Pool
    participant D as PostgreSQL
    
    S->>C: import { pool }
    S->>P: query.execute(pool)
    P->>D: Execute query
    D->>P: Results
    P->>S: Return data
    
    Note over S,C: For transactions:
    S->>C: getConnection()
    C->>P: pool.connect()
    P->>S: connection
    S->>S: startTransaction(connection)
    S->>D: BEGIN
    S->>D: query1, query2, ...
    alt Success
        S->>D: COMMIT
    else Error
        S->>D: ROLLBACK
    end
    S->>P: connection.release()
```

Sources: [packages/evershop/src/modules/catalog/api/addProductToCollection/addProducts.js:8-20](), [packages/evershop/src/modules/catalog/api/removeProductFromCollection/removeProducts.js:8-18]()

## Transaction Management

### Transaction Functions

| Function | Import | Purpose |
|----------|--------|---------|
| `startTransaction(connection)` | `@evershop/postgres-query-builder` | Begin transaction (executes `BEGIN`) |
| `commit(connection)` | `@evershop/postgres-query-builder` | Commit transaction |
| `rollback(connection)` | `@evershop/postgres-query-builder` | Rollback transaction |

### Transaction Usage Example

Typical transaction pattern from `addProductToCollection`:

```javascript
import { commit, insertOnUpdate, rollback, select, startTransaction } 
  from '@evershop/postgres-query-builder';
import { getConnection } from '../../../../lib/postgres/connection.js';

const connection = await getConnection();
await startTransaction(connection);
try {
  // Check collection exists
  const collection = await select()
    .from('collection')
    .where('uuid', '=', collection_id)
    .load(connection);
  
  // Insert product-collection relationship
  await insertOnUpdate('product_collection', ['collection_id', 'product_id'])
    .given({
      collection_id: collection.collection_id,
      product_id: product.product_id
    })
    .execute(connection);
  
  await commit(connection);
  response.json({ success: true });
} catch (e) {
  await rollback(connection);
  response.json({ success: false, message: e.message });
}
```

Sources: [packages/evershop/src/modules/catalog/api/addProductToCollection/addProducts.js:1-99]()

## Query Examples from Codebase

### SELECT with JOIN Example

From `Category.resolvers.js`, querying categories with descriptions:

```javascript
const query = select().from('category');
query
  .leftJoin('category_description', 'des')
  .on('des.category_description_category_id', '=', 'category.category_id');
query.where('category.parent_id', '=', category.categoryId);
const results = await query.execute(pool);
```

Sources: [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:122-132]()

### SELECT with WHERE and Load

From `Category.resolvers.js`, loading a single category by UUID:

```javascript
const query = getCategoriesBaseQuery();
query.where('category.category_id', '=', id);
const result = await query.load(pool);  // Returns single row or null
return result ? camelCase(result) : null;
```

Sources: [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:15-19]()

### INSERT ON UPDATE (Upsert)

From `addProducts.js`, adding product to collection with conflict handling:

```javascript
await insertOnUpdate('product_collection', ['collection_id', 'product_id'])
  .given({
    collection_id: collection.collection_id,
    product_id: variant.product_id
  })
  .execute(connection);
```

Sources: [packages/evershop/src/modules/catalog/api/addProductToCollection/addProducts.js:57-65]()

### DELETE Query

From `removeProducts.js`, removing product from collection:

```javascript
await del('product_collection')
  .where('collection_id', '=', collection.collection_id)
  .and('product_id', '=', variant.product_id)
  .execute(connection);
```

Sources: [packages/evershop/src/modules/catalog/api/removeProductFromCollection/removeProducts.js:56-59]()

### Raw SQL Execution

From `Category.resolvers.js`, executing a recursive CTE query:

```javascript
const query = await execute(
  pool,
  `WITH RECURSIVE category_path AS (
    SELECT category_id, parent_id, 1 AS level
    FROM category
    WHERE category_id = ${category.categoryId}
    UNION ALL
    SELECT c.category_id, c.parent_id, cp.level + 1
    FROM category c
    INNER JOIN category_path cp ON cp.parent_id = c.category_id
  )
  SELECT category_id FROM category_path ORDER BY level DESC`
);
const categories = query.rows;
```

Sources: [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:135-147]()

## Query Parameter Binding

The query builder automatically handles parameter binding to prevent SQL injection:

1. Query parameters are stored in a binding object
2. Placeholders are used in the SQL string
3. When executing the query, the placeholders are replaced with PostgreSQL's parameter style (`$1`, `$2`, etc.)
4. Values are passed separately to the database driver

Sources: [packages/postgres-query-builder/index.js:518-536](), [packages/postgres-query-builder/index.js:640-684]()

## Integration with GraphQL

The query builder integrates with EverShop's GraphQL API layer, allowing GraphQL resolvers to efficiently query the database. This is demonstrated in the BestSeller resolver and component:

1. GraphQL query defines the data structure needed
2. Resolver uses the query builder to fetch data
3. Results are transformed and returned to the client

Sources: [packages/evershop/src/modules/oms/graphql/types/BestSeller/BestSeller.admin.resolvers.js:8-38](), [packages/evershop/src/modules/oms/graphql/types/BestSeller/BestSeller.admin.graphql:1-7](), [packages/evershop/src/modules/oms/pages/admin/dashboard/Bestsellers.jsx:113-131]()

## Conclusion

The PostgreSQL query builder in EverShop provides a powerful abstraction layer over the database, enabling developers to build complex queries with a fluent, readable API. The object-oriented design, with specialized classes for different query types and components, offers a flexible and extensible foundation for database operations throughout the application.

---

# Page: Event System

# Event System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [packages/evershop/src/lib/event/emitter.ts](packages/evershop/src/lib/event/emitter.ts)
- [packages/evershop/src/modules/catalog/subscribers/category_created/buildUrlRewrite.ts](packages/evershop/src/modules/catalog/subscribers/category_created/buildUrlRewrite.ts)
- [packages/evershop/src/modules/catalog/subscribers/category_deleted/deleteUrlRewrite.ts](packages/evershop/src/modules/catalog/subscribers/category_deleted/deleteUrlRewrite.ts)
- [packages/evershop/src/modules/catalog/subscribers/category_updated/builUrlRewrite.ts](packages/evershop/src/modules/catalog/subscribers/category_updated/builUrlRewrite.ts)
- [packages/evershop/src/modules/catalog/subscribers/product_created/buildUrlRewrite.ts](packages/evershop/src/modules/catalog/subscribers/product_created/buildUrlRewrite.ts)
- [packages/evershop/src/modules/catalog/subscribers/product_deleted/deleteUrlRewrite.ts](packages/evershop/src/modules/catalog/subscribers/product_deleted/deleteUrlRewrite.ts)
- [packages/evershop/src/modules/catalog/subscribers/product_updated/buildUrlRewrite.ts](packages/evershop/src/modules/catalog/subscribers/product_updated/buildUrlRewrite.ts)

</details>



## Purpose and Scope

The Event System provides asynchronous, decoupled communication between modules in Evershop. Events are emitted during operations (e.g., product creation, order updates) and persisted to a database table. Subscribers asynchronously process these events to trigger side effects such as URL rewriting, cache invalidation, or external API notifications. This architecture follows the publish-subscribe pattern, enabling modules to react to changes without tight coupling.

For synchronous extension points within operations, see [Hooks and Processors](#6.3). For webhook handling from external payment systems, see [Stripe Integration](#5.2) and [PayPal Integration](#5.3).

---

## Architecture Overview

The Event System consists of three components: an event emitter that persists events to the database, a database table that stores event records, and subscribers that process events asynchronously.

```mermaid
graph TB
    subgraph "Event Emission"
        MODULE["Module Code<br/>(e.g., Product Service)"]
        EMIT["emit()<br/>function"]
    end
    
    subgraph "Event Storage"
        EVENT_TABLE[("event table<br/>(PostgreSQL)")]
    end
    
    subgraph "Event Processing"
        SUBSCRIBER1["buildUrlRewrite<br/>subscriber"]
        SUBSCRIBER2["deleteUrlRewrite<br/>subscriber"]
        SUBSCRIBER3["Custom<br/>subscribers"]
    end
    
    MODULE -->|"emit('product_created', data)"| EMIT
    EMIT -->|"INSERT INTO event"| EVENT_TABLE
    EVENT_TABLE -.->|"async processing"| SUBSCRIBER1
    EVENT_TABLE -.->|"async processing"| SUBSCRIBER2
    EVENT_TABLE -.->|"async processing"| SUBSCRIBER3
    
    SUBSCRIBER1 -->|"UPDATE url_rewrite"| URL_TABLE[("url_rewrite table")]
    SUBSCRIBER2 -->|"DELETE FROM url_rewrite"| URL_TABLE
```

**Event Flow:**
1. Module code calls `emit()` with an event name and data
2. The emitter inserts a record into the `event` table
3. Subscribers asynchronously process events from the table
4. Subscribers perform side effects (database updates, API calls, etc.)

Sources: [packages/evershop/src/lib/event/emitter.ts:1-34]()

---

## Event Emitter

The event emitter provides a type-safe `emit()` function that persists events to the database. It supports both typed events (registered in `EventDataRegistry`) and untyped dynamic events.

### Type-Safe Event Emission

```mermaid
graph LR
    subgraph "Type System"
        REGISTRY["EventDataRegistry<br/>interface"]
        EVENT_NAME["EventName<br/>type"]
    end
    
    subgraph "Emitter Function"
        EMIT_TYPED["emit&lt;T&gt;(name: T, data)<br/>typed overload"]
        EMIT_UNTYPED["emit(name: string, data)<br/>untyped overload"]
    end
    
    subgraph "Database"
        INSERT["insert('event')<br/>.given({name, data})"]
        POOL["pool<br/>PostgreSQL connection"]
    end
    
    REGISTRY --> EMIT_TYPED
    EVENT_NAME --> EMIT_TYPED
    EMIT_TYPED --> INSERT
    EMIT_UNTYPED --> INSERT
    INSERT --> POOL
```

**Function Signature:**

The `emit()` function has two overloads:

1. **Typed Overload** [packages/evershop/src/lib/event/emitter.ts:10-13](): For events registered in `EventDataRegistry`, providing type inference for event data
2. **Untyped Overload** [packages/evershop/src/lib/event/emitter.ts:20-23](): For dynamic events with arbitrary data

**Implementation:**

The implementation [packages/evershop/src/lib/event/emitter.ts:26-33]() inserts event records into the `event` table using the query builder:

```typescript
await insert('event')
  .given({
    name,
    data
  })
  .execute(pool);
```

### Event Table Schema

| Column | Type | Description |
|--------|------|-------------|
| `event_id` | INTEGER | Primary key, auto-increment |
| `name` | VARCHAR | Event name (e.g., `'product_created'`) |
| `data` | JSONB | Event payload as JSON |
| `created_at` | TIMESTAMP | Event creation timestamp |

Sources: [packages/evershop/src/lib/event/emitter.ts:1-34]()

---

## Event Subscribers

Event subscribers are functions that process specific event types. They are registered during module bootstrap and execute asynchronously after events are emitted.

### Subscriber Function Type

```mermaid
graph TB
    subgraph "Type Definition"
        EVENT_SUBSCRIBER["EventSubscriber&lt;T&gt;<br/>type alias"]
        EVENT_NAME["T extends EventName"]
        EVENT_DATA["EventDataRegistry[T]"]
    end
    
    subgraph "Subscriber Implementation"
        SUBSCRIBER_FN["async (data: EventDataRegistry[T]) =&gt; void"]
    end
    
    subgraph "Registration"
        BOOTSTRAP["bootstrap.ts<br/>module file"]
        REGISTER["registerSubscriber()<br/>function"]
    end
    
    EVENT_NAME --> EVENT_SUBSCRIBER
    EVENT_DATA --> EVENT_SUBSCRIBER
    EVENT_SUBSCRIBER --> SUBSCRIBER_FN
    SUBSCRIBER_FN --> BOOTSTRAP
    BOOTSTRAP --> REGISTER
```

**Subscriber Pattern:**

Each subscriber is a typed function that receives event data matching the event name:

```typescript
EventSubscriber<'event_name'> = async (data: EventDataRegistry['event_name']) => {
  // Process event
}
```

**Subscriber Location Convention:**

Subscribers are organized by event name in directory structure:
- `modules/{module}/subscribers/{event_name}/{subscriberName}.ts`

Examples:
- [packages/evershop/src/modules/catalog/subscribers/product_created/buildUrlRewrite.ts:1-65]()
- [packages/evershop/src/modules/catalog/subscribers/product_updated/buildUrlRewrite.ts:1-59]()
- [packages/evershop/src/modules/catalog/subscribers/product_deleted/deleteUrlRewrite.ts:1-16]()

Sources: [packages/evershop/src/modules/catalog/subscribers/product_created/buildUrlRewrite.ts:1-65](), [packages/evershop/src/modules/catalog/subscribers/product_updated/buildUrlRewrite.ts:1-59]()

---

## URL Rewriting Use Case

The catalog module uses event subscribers to maintain URL rewrites for SEO-friendly URLs. When products or categories are created, updated, or deleted, events trigger URL rewrite table updates.

### Catalog Event Types

| Event Name | Emitted When | Data Fields |
|------------|--------------|-------------|
| `product_created` | New product saved | `product_id`, `uuid`, `category_id` |
| `product_updated` | Product modified | `product_id`, `uuid`, `category_id` |
| `product_deleted` | Product removed | `uuid` |
| `category_created` | New category saved | `category_id`, `uuid` |
| `category_updated` | Category modified | `category_id`, `uuid` |
| `category_deleted` | Category removed | `uuid` |

### Product URL Rewrite Flow

```mermaid
graph TB
    subgraph "Event Emission"
        SAVE_PRODUCT["Product Save<br/>Operation"]
        EMIT_EVENT["emit('product_created',<br/>{product_id, uuid, category_id})"]
    end
    
    subgraph "Event Processing"
        SUBSCRIBER["buildUrlRewrite<br/>subscriber"]
        LOAD_DESC["Load product_description<br/>table for url_key"]
        LOAD_CAT["Load category<br/>and parent path"]
        LOAD_CAT_REWRITE["Load category<br/>url_rewrite"]
    end
    
    subgraph "URL Rewrite Rules"
        PRODUCT_ONLY["Insert:<br/>/url_key → /product/uuid"]
        PRODUCT_CAT["Insert:<br/>/cat-path/url_key → /product/uuid"]
    end
    
    subgraph "url_rewrite Table"
        URL_TABLE[("entity_type: 'product'<br/>entity_uuid: product uuid<br/>request_path: SEO URL<br/>target_path: canonical path")]
    end
    
    SAVE_PRODUCT --> EMIT_EVENT
    EMIT_EVENT -.->|"async"| SUBSCRIBER
    SUBSCRIBER --> LOAD_DESC
    LOAD_DESC --> LOAD_CAT
    LOAD_CAT --> LOAD_CAT_REWRITE
    LOAD_CAT_REWRITE --> PRODUCT_ONLY
    LOAD_CAT_REWRITE --> PRODUCT_CAT
    PRODUCT_ONLY --> URL_TABLE
    PRODUCT_CAT --> URL_TABLE
```

**Product Creation Subscriber Logic:**

The `buildUrlRewrite` subscriber [packages/evershop/src/modules/catalog/subscribers/product_created/buildUrlRewrite.ts:6-62]() performs the following steps:

1. **Load Product Description** [packages/evershop/src/modules/catalog/subscribers/product_created/buildUrlRewrite.ts:11-18](): Retrieve `url_key` from `product_description` table
2. **Insert Product-Only URL** [packages/evershop/src/modules/catalog/subscribers/product_created/buildUrlRewrite.ts:20-27](): Create rewrite for `/{url_key}` → `/product/{uuid}`
3. **Load Category** [packages/evershop/src/modules/catalog/subscribers/product_created/buildUrlRewrite.ts:30-37](): Fetch category by `category_id`
4. **Load Category URL Rewrite** [packages/evershop/src/modules/catalog/subscribers/product_created/buildUrlRewrite.ts:40-44](): Get category's `request_path`
5. **Insert Category-Scoped URL** [packages/evershop/src/modules/catalog/subscribers/product_created/buildUrlRewrite.ts:50-57](): Create rewrite for `{category_path}/{url_key}` → `/product/{uuid}`

The `insertOnUpdate` query builder method ensures idempotent upserts based on `entity_uuid` and `language`.

Sources: [packages/evershop/src/modules/catalog/subscribers/product_created/buildUrlRewrite.ts:1-65]()

### Category URL Rewrite Flow

Categories require recursive parent traversal to build full URL paths.

```mermaid
graph TB
    subgraph "Event Processing"
        SUBSCRIBER["buildUrlRewrite<br/>subscriber"]
        LOAD_CAT["Load category<br/>by category_id"]
        RECURSIVE_QUERY["Recursive CTE:<br/>WITH RECURSIVE parent_categories"]
    end
    
    subgraph "Path Construction"
        BUILD_PATH["Build path by joining<br/>parent url_keys:<br/>/parent/child/grandchild"]
    end
    
    subgraph "URL Rewrite"
        INSERT_REWRITE["insertOnUpdate:<br/>category path → /category/uuid"]
        CASCADE_UPDATE["UPDATE all sub-categories<br/>and products with<br/>REPLACE(request_path)"]
    end
    
    subgraph "url_rewrite Table"
        URL_TABLE[("entity_type: 'category'<br/>entity_uuid: category uuid<br/>request_path: /parent/child<br/>target_path: /category/uuid")]
    end
    
    SUBSCRIBER --> LOAD_CAT
    LOAD_CAT --> RECURSIVE_QUERY
    RECURSIVE_QUERY --> BUILD_PATH
    BUILD_PATH --> INSERT_REWRITE
    INSERT_REWRITE --> CASCADE_UPDATE
    CASCADE_UPDATE --> URL_TABLE
```

**Category Creation Subscriber Logic:**

The `buildUrlRewrite` subscriber [packages/evershop/src/modules/catalog/subscribers/category_created/buildUrlRewrite.ts:10-59]() uses a PostgreSQL recursive CTE:

1. **Recursive Parent Query** [packages/evershop/src/modules/catalog/subscribers/category_created/buildUrlRewrite.ts:25-33]():
   ```sql
   WITH RECURSIVE parent_categories AS (
     SELECT * FROM category WHERE category_id = {id}
     UNION
     SELECT c.* FROM category c
     INNER JOIN parent_categories pc ON c.category_id = pc.parent_id
   ) SELECT * FROM parent_categories
   ```

2. **Build Path** [packages/evershop/src/modules/catalog/subscribers/category_created/buildUrlRewrite.ts:38-46](): Iterate through parent categories, prepending each `url_key`

3. **Insert Rewrite** [packages/evershop/src/modules/catalog/subscribers/category_created/buildUrlRewrite.ts:48-55](): Upsert into `url_rewrite` table

**Category Update Cascade:**

When a category is updated [packages/evershop/src/modules/catalog/subscribers/category_updated/builUrlRewrite.ts:10-72](), the subscriber:

1. Rebuilds the category's URL rewrite with the new path
2. **Cascades Updates** [packages/evershop/src/modules/catalog/subscribers/category_updated/builUrlRewrite.ts:63-68](): Updates all sub-categories and products using `REPLACE(request_path)` to replace the old path prefix with the new one

Sources: [packages/evershop/src/modules/catalog/subscribers/category_created/buildUrlRewrite.ts:1-62](), [packages/evershop/src/modules/catalog/subscribers/category_updated/builUrlRewrite.ts:1-75]()

### Deletion Cleanup

Deletion events trigger URL rewrite cleanup to prevent orphaned records.

**Product Deletion** [packages/evershop/src/modules/catalog/subscribers/product_deleted/deleteUrlRewrite.ts:5-13]():
- Deletes all `url_rewrite` records where `entity_uuid` matches the product UUID and `entity_type` is `'product'`

**Category Deletion** [packages/evershop/src/modules/catalog/subscribers/category_deleted/deleteUrlRewrite.ts:6-33]():
1. Deletes the category's own URL rewrite
2. **Cascade Deletes** [packages/evershop/src/modules/catalog/subscribers/category_deleted/deleteUrlRewrite.ts:24-29](): Removes all sub-category and product rewrites that start with the category's path using `LIKE` pattern matching

Sources: [packages/evershop/src/modules/catalog/subscribers/product_deleted/deleteUrlRewrite.ts:1-16](), [packages/evershop/src/modules/catalog/subscribers/category_deleted/deleteUrlRewrite.ts:1-36]()

---

## Event Data Type Registry

Evershop uses TypeScript interface augmentation for type-safe event emission and subscription.

### Type System Structure

```mermaid
graph TB
    subgraph "Type Registry"
        REGISTRY["EventDataRegistry<br/>interface"]
        EVENT_NAMES["EventName<br/>= keyof EventDataRegistry"]
    end
    
    subgraph "Module Augmentation"
        MODULE1["catalog/types/event.ts<br/>declare module augmentation"]
        MODULE2["oms/types/event.ts<br/>declare module augmentation"]
        MODULE3["custom/types/event.ts<br/>declare module augmentation"]
    end
    
    subgraph "Type Usage"
        EMIT_FN["emit&lt;T extends EventName&gt;()<br/>infers data type"]
        SUBSCRIBER_FN["EventSubscriber&lt;T&gt;<br/>infers data type"]
    end
    
    MODULE1 -->|"augments"| REGISTRY
    MODULE2 -->|"augments"| REGISTRY
    MODULE3 -->|"augments"| REGISTRY
    REGISTRY --> EVENT_NAMES
    EVENT_NAMES --> EMIT_FN
    EVENT_NAMES --> SUBSCRIBER_FN
```

**Interface Augmentation Pattern:**

Each module augments the global `EventDataRegistry` interface in its types file:

```typescript
// packages/evershop/src/types/event.ts
export interface EventDataRegistry {
  // Core events
}

// catalog module augmentation
declare module '@evershop/evershop/src/types/event.js' {
  interface EventDataRegistry {
    product_created: {
      product_id: number;
      uuid: string;
      category_id: number;
    };
    product_updated: {
      product_id: number;
      uuid: string;
      category_id: number;
    };
    // ... more catalog events
  }
}
```

**Benefits:**
- **Type Inference**: `emit('product_created', data)` enforces correct data shape
- **Autocomplete**: IDEs suggest available event names
- **Subscriber Safety**: Subscriber functions receive correctly typed data
- **Compile-Time Validation**: TypeScript catches mismatched event names or data

Sources: [packages/evershop/src/lib/event/emitter.ts:2-3]()

---

## Integration with Module System

Event subscribers are discovered and registered during module bootstrap, following the same pattern as other module components.

### Discovery and Registration

```mermaid
graph TB
    subgraph "Bootstrap Process"
        APP_START["Application<br/>Startup"]
        SCAN_MODULES["Scan modules<br/>for bootstrap files"]
        LOAD_SUBSCRIBERS["Load subscribers/<br/>directories"]
    end
    
    subgraph "Subscriber Discovery"
        SUBSCRIBER_DIR["subscribers/<br/>{event_name}/"]
        SUBSCRIBER_FILES["{subscriberName}.ts<br/>files"]
    end
    
    subgraph "Registration"
        REGISTER_FN["registerEventSubscriber()<br/>function"]
        SUBSCRIBER_REGISTRY["Event Subscriber<br/>Registry"]
    end
    
    subgraph "Processing"
        EVENT_PROCESSOR["Event Processor<br/>(cron/worker)"]
        EXECUTE_SUBSCRIBERS["Execute registered<br/>subscribers for event"]
    end
    
    APP_START --> SCAN_MODULES
    SCAN_MODULES --> LOAD_SUBSCRIBERS
    LOAD_SUBSCRIBERS --> SUBSCRIBER_DIR
    SUBSCRIBER_DIR --> SUBSCRIBER_FILES
    SUBSCRIBER_FILES --> REGISTER_FN
    REGISTER_FN --> SUBSCRIBER_REGISTRY
    SUBSCRIBER_REGISTRY -.->|"runtime"| EVENT_PROCESSOR
    EVENT_PROCESSOR --> EXECUTE_SUBSCRIBERS
```

**Module Organization:**

Subscribers follow this directory structure:
```
modules/
  {module_name}/
    subscribers/
      {event_name}/
        {subscriberName}.ts
        {anotherSubscriber}.ts
```

Example:
```
modules/catalog/subscribers/
  product_created/
    buildUrlRewrite.ts
  product_updated/
    buildUrlRewrite.ts
  product_deleted/
    deleteUrlRewrite.ts
  category_created/
    buildUrlRewrite.ts
  category_updated/
    builUrlRewrite.ts
  category_deleted/
    deleteUrlRewrite.ts
```

**Event Processing:**

Events are processed asynchronously by a background worker or cron job that:
1. Queries unprocessed events from the `event` table
2. Looks up registered subscribers for each event name
3. Executes subscribers sequentially or in parallel
4. Marks events as processed or logs failures

Sources: [packages/evershop/src/modules/catalog/subscribers/product_created/buildUrlRewrite.ts:1-65](), [packages/evershop/src/modules/catalog/subscribers/category_created/buildUrlRewrite.ts:1-62]()

---

## Error Handling

Event subscribers should handle errors gracefully to prevent event processing failures from affecting core operations.

**Error Handling Pattern:**

Subscribers use try-catch blocks to log errors without throwing [packages/evershop/src/modules/catalog/subscribers/product_created/buildUrlRewrite.ts:7-61]():

```typescript
const buildUrlRewrite: EventSubscriber<'product_created'> = async (data) => {
  try {
    // Subscriber logic
  } catch (e) {
    error(e); // Log error but don't throw
  }
};
```

**Benefits:**
- Failed subscribers don't block other subscribers
- Events remain in the table for retry or manual inspection
- Core operations (product creation) succeed even if side effects fail

**Logging:**

The `error()` function [packages/evershop/src/modules/catalog/subscribers/product_created/buildUrlRewrite.ts:3]() from the logger module records exceptions with context for debugging.

Sources: [packages/evershop/src/modules/catalog/subscribers/product_created/buildUrlRewrite.ts:1-65](), [packages/evershop/src/modules/catalog/subscribers/category_created/buildUrlRewrite.ts:1-62]()

---

## Best Practices

### Event Naming

| Convention | Example | Purpose |
|------------|---------|---------|
| Entity + Action | `product_created` | Clearly identifies what happened |
| Past Tense | `order_placed` | Indicates completed action |
| Specific | `payment_authorized` | Avoids ambiguity |

### Event Data

**Include Essential Identifiers:**
- Primary keys (`product_id`, `category_id`)
- UUIDs for external references
- Contextual IDs (e.g., `category_id` for product events)

**Avoid Large Payloads:**
- Store identifiers, not full entities
- Subscribers query additional data as needed
- Keeps event table size manageable

### Subscriber Design

**Idempotent Operations:**
- Use `insertOnUpdate` instead of `insert` [packages/evershop/src/modules/catalog/subscribers/product_created/buildUrlRewrite.ts:20-27]()
- Check existence before deletion
- Handle duplicate event processing gracefully

**Minimal Dependencies:**
- Subscribers should be self-contained
- Load required data within the subscriber
- Avoid relying on external state or caches

**Error Resilience:**
- Always wrap subscriber logic in try-catch
- Log errors but don't throw exceptions
- Design for eventual consistency

Sources: [packages/evershop/src/modules/catalog/subscribers/product_created/buildUrlRewrite.ts:1-65](), [packages/evershop/src/lib/event/emitter.ts:1-34]()

---

# Page: Deployment and Operations

# Deployment and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/images/banner.png](.github/images/banner.png)
- [.github/images/evershop-demo-back.png](.github/images/evershop-demo-back.png)
- [.github/images/evershop-demo-front.png](.github/images/evershop-demo-front.png)
- [.github/images/logo-green.png](.github/images/logo-green.png)
- [.github/images/sponsors/bountyhub.png](.github/images/sponsors/bountyhub.png)
- [.github/workflows/build_test.yml](.github/workflows/build_test.yml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [jest.config.js](jest.config.js)
- [packages/evershop/src/lib/util/getEnv.ts](packages/evershop/src/lib/util/getEnv.ts)
- [packages/evershop/src/modules/checkout/tests/unit/addItemSideEffect.test.js](packages/evershop/src/modules/checkout/tests/unit/addItemSideEffect.test.js)
- [packages/evershop/src/modules/checkout/tests/unit/removeItemSideEffect.test.js](packages/evershop/src/modules/checkout/tests/unit/removeItemSideEffect.test.js)
- [packages/evershop/src/modules/checkout/tests/unit/updateCartItemQtySideEffect.test.js](packages/evershop/src/modules/checkout/tests/unit/updateCartItemQtySideEffect.test.js)
- [packages/postgres-query-builder/.swcrc](packages/postgres-query-builder/.swcrc)
- [tsconfig.json](tsconfig.json)

</details>



This document covers the deployment strategies, containerization, continuous integration, and operational aspects of running Evershop in production. It explains Docker-based deployment, the build pipeline, environment configuration, and testing infrastructure.

For development setup and local installation, see [Getting Started](#1.2). For details on the build system's internal workings (Webpack, TypeScript compilation), see [Build System](#2.2). For testing individual modules and creating tests, see [Testing and CI/CD](#3.2).

---

## Docker-Based Deployment

Evershop provides a containerized deployment strategy using Docker and Docker Compose. This is the recommended approach for production deployments as it encapsulates all dependencies and ensures consistent runtime behavior.

### Docker Compose Architecture

The application uses a multi-service Docker Compose configuration that orchestrates the Node.js application and PostgreSQL database:

```mermaid
graph TB
    subgraph "Docker Host"
        subgraph "MyEverShop Bridge Network"
            APP["app service<br/>evershop/evershop:latest<br/>Port 3000"]
            DB["database service<br/>postgres:16<br/>Port 5432"]
        end
        VOLUME["postgres-data volume<br/>/var/lib/postgresql/data"]
    end
    
    CLIENT["External Clients<br/>Port 3000"] --> APP
    APP -->|"DB_HOST=database<br/>DB_PORT=5432"| DB
    DB --> VOLUME
    
    style APP fill:#f9f9f9
    style DB fill:#f9f9f9
    style VOLUME fill:#f9f9f9
```

**Sources:** [docker-compose.yml:1-42]()

The Docker Compose configuration defines:

| Service | Image | Purpose | Exposed Port |
|---------|-------|---------|--------------|
| `app` | `evershop/evershop:latest` | Main application server | 3000 |
| `database` | `postgres:16` | PostgreSQL database | 5432 |

**Key Configuration Details:**

- **Network:** `MyEverShop` bridge network enables service-to-service communication using service names as hostnames
- **Volume:** `postgres-data` provides persistent storage for database files
- **Restart Policy:** `app` service uses `always`, `database` uses `unless-stopped` for automatic recovery
- **Dependencies:** `app` service explicitly depends on `database` to ensure proper startup order

**Sources:** [docker-compose.yml:3-42]()

### Environment Variables

The application container receives database connection parameters through environment variables:

```mermaid
graph LR
    ENV["Environment Variables"] --> APP["app Container"]
    
    ENV -->|DB_HOST=database| APP
    ENV -->|DB_PORT=5432| APP
    ENV -->|DB_USER=postgres| APP
    ENV -->|DB_PASSWORD=postgres| APP
    ENV -->|DB_NAME=postgres| APP
    
    APP -->|"Reads via process.env"| CODE["Application Code<br/>getEnv()"]
```

**Sources:** [docker-compose.yml:7-12](), [packages/evershop/src/lib/util/getEnv.ts:1-12]()

The `getEnv()` utility function [packages/evershop/src/lib/util/getEnv.ts:8-11]() provides a type-safe way to read environment variables with optional default values. This pattern is used throughout the codebase to access configuration:

```typescript
export function getEnv(name: string, defaultValue?: string): string
```

### Docker Image Build Process

The Dockerfile defines a multi-stage build process that compiles TypeScript, bundles client assets, and prepares the runtime environment:

```mermaid
graph TB
    BASE["Base: node:18-alpine"] --> WORKDIR["WORKDIR /app"]
    WORKDIR --> NPM["npm install -g npm@9"]
    NPM --> COPY1["COPY package*.json"]
    COPY1 --> COPY2["COPY packages, themes,<br/>extensions, public,<br/>media, config, translations"]
    COPY2 --> INSTALL["npm install<br/>Install dependencies"]
    INSTALL --> BUILD["npm run build<br/>Compile TypeScript<br/>Bundle client assets"]
    BUILD --> EXPOSE["EXPOSE 80"]
    EXPOSE --> CMD["CMD npm run start"]
    
    style BUILD fill:#f9f9f9
    style INSTALL fill:#f9f9f9
```

**Sources:** [Dockerfile:1-16]()

**Build Steps:**

1. **Base Image:** Uses `node:18-alpine` for a lightweight runtime (line 1)
2. **Package Manager:** Upgrades to npm@9 for consistency (line 3)
3. **Dependencies:** Copies `package.json` and installs all dependencies including devDependencies needed for build (lines 4-12)
4. **Build:** Executes `npm run build` which triggers TypeScript compilation and Webpack bundling (line 13)
5. **Runtime:** Exposes port 80 and runs `npm run start` (lines 15-16)

**Important:** The Dockerfile copies the entire monorepo structure (`packages`, `themes`, `extensions`) to ensure all modules are available during build and runtime.

### Quick Start Deployment

The recommended deployment method uses a single Docker Compose command:

```bash
curl -sSL https://raw.githubusercontent.com/evershopcommerce/evershop/main/docker-compose.yml > docker-compose.yml
docker compose up -d
```

**Sources:** [README.md:25-33]()

This command:
1. Downloads the production-ready `docker-compose.yml` configuration
2. Pulls the pre-built `evershop/evershop:latest` image from Docker Hub
3. Starts both `app` and `database` services in detached mode
4. Creates the persistent `postgres-data` volume
5. Establishes the `MyEverShop` network

The application becomes available at `http://localhost:3000` once both services are healthy.

**Sources:** [README.md:25-35](), [docker-compose.yml:1-42]()

---

## Continuous Integration Pipeline

Evershop uses GitHub Actions for automated testing on every pull request. The CI pipeline validates code across multiple Node.js versions.

### GitHub Actions Workflow

```mermaid
graph TB
    PR["Pull Request Trigger"] --> MATRIX["Matrix Strategy<br/>Node 20, 22"]
    
    subgraph "Build Job (ubuntu-latest)"
        MATRIX --> CHECKOUT["actions/checkout@v2"]
        CHECKOUT --> SETUP["actions/setup-node@v2<br/>Set Node version"]
        SETUP --> NPM["npm install -g npm@9"]
        NPM --> INSTALL["npm install"]
        INSTALL --> COMPILE["npm run compile<br/>TypeScript Compilation"]
        COMPILE --> COMPILEDB["npm run compile:db<br/>Database Schema"]
        COMPILEDB --> TEST["npm run test<br/>Jest Test Suite"]
    end
    
    TEST --> SUCCESS["CI Passes"]
    
    style COMPILE fill:#f9f9f9
    style TEST fill:#f9f9f9
```

**Sources:** [.github/workflows/build_test.yml:1-23]()

### Workflow Configuration

The workflow is defined in `.github/workflows/build_test.yml` with the following characteristics:

| Property | Value | Purpose |
|----------|-------|---------|
| **Trigger** | `on: [pull_request]` | Runs on every PR |
| **Runner** | `ubuntu-latest` | GitHub-hosted Ubuntu VM |
| **Strategy** | Matrix with Node 20, 22 | Tests across Node versions |
| **Steps** | 7 sequential steps | Checkout → Setup → Build → Test |

**Sources:** [.github/workflows/build_test.yml:1-23]()

**Key Steps:**

1. **Checkout:** `actions/checkout@v2` clones the repository (line 14)
2. **Node Setup:** `actions/setup-node@v2` installs the matrix Node version (lines 15-18)
3. **NPM Upgrade:** Ensures npm@9 is used consistently (line 19)
4. **Dependencies:** `npm install` installs all workspace packages (line 20)
5. **TypeScript Compilation:** `npm run compile` builds the codebase (line 21)
6. **Database Compilation:** `npm run compile:db` compiles database-specific code (line 22)
7. **Testing:** `npm run test` executes the Jest test suite (line 23)

The CI pipeline fails if any step returns a non-zero exit code, preventing broken code from being merged.

**Sources:** [.github/workflows/build_test.yml:13-23]()

---

## Build and Compilation Process

The build process transforms TypeScript source code and React components into executable JavaScript and optimized client bundles.

### Build Tool Chain

```mermaid
graph TB
    SRC["TypeScript Source<br/>src/**/*.ts<br/>src/**/*.tsx"] --> TSC["TypeScript Compiler<br/>tsc"]
    SRC --> SWC["@swc/core<br/>Fast Compilation"]
    
    TSC --> TYPES["Type Declarations<br/>dist/types/**/*.d.ts"]
    SWC --> DIST["Compiled JavaScript<br/>dist/**/*.js"]
    
    REACT["React Components<br/>*.jsx"] --> WEBPACK["Webpack Bundler"]
    GQL["GraphQL Schemas<br/>*.graphql"] --> WEBPACK
    STYLES["SCSS Files<br/>*.scss"] --> WEBPACK
    
    WEBPACK --> BUNDLES["Client Bundles<br/>admin-vendor.js<br/>frontstore-vendor.js<br/>route-specific.js"]
    
    CONFIG1["tsconfig.json"] -.-> TSC
    CONFIG2[".swcrc"] -.-> SWC
    
    style TSC fill:#f9f9f9
    style SWC fill:#f9f9f9
    style WEBPACK fill:#f9f9f9
```

**Sources:** [tsconfig.json:1-27](), [packages/postgres-query-builder/.swcrc:1-27](), High-level Diagram 3

### TypeScript Configuration

The `tsconfig.json` configures compilation for Node.js ES modules:

**Key Compiler Options:**

| Option | Value | Purpose |
|--------|-------|---------|
| `module` | `NodeNext` | ES module support with Node.js resolution |
| `target` | `ES2018` | Output compatible with Node.js 18+ |
| `outDir` | `./dist` | Compiled output directory |
| `declaration` | `true` | Generate `.d.ts` type declaration files |
| `declarationDir` | `./dist/types` | Type declarations location |
| `sourceMap` | `true` | Generate source maps for debugging |

**Sources:** [tsconfig.json:2-10]()

**Path Mappings:**

The configuration defines module path aliases for cleaner imports:

- `@components/*` → `packages/evershop/src/components/*`
- `@evershop/postgres-query-builder` → `packages/postgres-query-builder/src/index.ts`

These aliases are resolved during compilation to enable clean import statements like:

```typescript
import { Select } from '@evershop/postgres-query-builder';
```

**Sources:** [tsconfig.json:19-24]()

### SWC Compilation

SWC (`@swc/core`) provides fast TypeScript and JSX compilation with configuration in `.swcrc`:

**Parser Configuration:**

- Syntax: TypeScript with JSX support
- Features: Dynamic imports, decorators, top-level await, import assertions
- Target: ES2022 for modern JavaScript features
- Module: ES6 for import/export statements

**Sources:** [packages/postgres-query-builder/.swcrc:1-27]()

The SWC compiler is significantly faster than the TypeScript compiler (`tsc`) but does not perform type checking. The build process uses both: `tsc` for type validation and declaration generation, and SWC for fast compilation.

### Build Commands

The build process is orchestrated through npm scripts:

| Command | Purpose | Used By |
|---------|---------|---------|
| `npm run compile` | Compile all TypeScript code | CI, Docker build |
| `npm run compile:db` | Compile database-specific modules | CI |
| `npm run build` | Full production build (compile + bundle) | Docker build |
| `npm run start` | Start production server | Docker runtime |

**Sources:** [.github/workflows/build_test.yml:21-22](), [Dockerfile:13-16]()

---

## Testing Infrastructure

Evershop uses Jest as the primary testing framework with configuration optimized for ES modules and TypeScript.

### Jest Configuration

```mermaid
graph TB
    JEST["Jest Test Runner"] --> CONFIG["jest.config.js"]
    
    CONFIG --> ENV["testEnvironment: node"]
    CONFIG --> MAPPER["moduleNameMapper<br/>Path alias resolution"]
    CONFIG --> TRANSFORM["transformIgnorePatterns<br/>Handle ES modules"]
    CONFIG --> MATCH["testMatch<br/>Pattern: dist/**/tests/**/unit/**/*.test.js"]
    
    MATCH --> TESTS["Test Files<br/>*.test.js in dist/"]
    
    MAPPER -.-> QUERY["@evershop/postgres-query-builder<br/>→ dist/index.js"]
    
    style CONFIG fill:#f9f9f9
    style TESTS fill:#f9f9f9
```

**Sources:** [jest.config.js:1-13]()

### Jest Configuration Details

**Module Name Mapping:**

The configuration maps module aliases to their compiled locations:

```javascript
moduleNameMapper: {
  '^@evershop/postgres-query-builder$': '<rootDir>/packages/postgres-query-builder/dist/index.js',
  '^@evershop/postgres-query-builder/(.*)$': '<rootDir>/packages/postgres-query-builder/dist/$1',
  '^(\\.{1,2}/.*)\\.js$': '$1'
}
```

This ensures import statements in tests resolve to the compiled JavaScript in `dist/` directories rather than TypeScript source in `src/`.

**Sources:** [jest.config.js:3-7]()

**Transform Configuration:**

```javascript
transformIgnorePatterns: [
  "/node_modules/(?!(@evershop)/)"
]
```

This pattern allows Jest to transform ES modules from `@evershop` scoped packages while ignoring other node_modules.

**Sources:** [jest.config.js:8-10]()

**Test File Pattern:**

```javascript
testMatch: ["**/dist/**/tests/**/unit/**/*.test.[jt]s"]
```

Tests must be located in `dist/` (compiled output) under `tests/unit/` directories. The source TypeScript tests are in `src/` but Jest executes the compiled versions.

**Sources:** [jest.config.js:11]()

### Test Execution Pattern

```mermaid
graph LR
    SOURCE["TypeScript Test<br/>src/**/tests/unit/*.test.js"] -->|"npm run compile"| COMPILED["Compiled Test<br/>dist/**/tests/unit/*.test.js"]
    
    COMPILED -->|"npm run test"| JEST["Jest Executor"]
    
    JEST --> SETUP["Test Setup<br/>basicSetup.js<br/>Mock dependencies"]
    SETUP --> RUN["Run Test Suites"]
    RUN --> REPORT["Test Results"]
    
    style COMPILED fill:#f9f9f9
    style JEST fill:#f9f9f9
```

**Sources:** [jest.config.js:11-12](), [packages/evershop/src/modules/checkout/tests/unit/addItemSideEffect.test.js:1-9]()

### Example Test Structure

Tests import setup files and use Jest's describe/it/expect API:

```javascript
import '../basicSetup.js';
import { Cart } from '../../services/cart/Cart.js';
import { hookAfter, hookBefore } from '../../../../lib/util/hookable.js';

describe('Test addCartItem side effects', () => {
  it('Auto adding another item based on SKU', async () => {
    // Test implementation
  });
});
```

**Key Testing Patterns:**

1. **Setup Files:** `basicSetup.js` initializes test environment and mocks
2. **Hooks Testing:** Tests extensively use `hookBefore` and `hookAfter` to verify extensibility
3. **Async Testing:** All cart operations are async and use `async/await`
4. **Service Testing:** Tests focus on service classes like `Cart` rather than HTTP endpoints

**Sources:** [packages/evershop/src/modules/checkout/tests/unit/addItemSideEffect.test.js:1-84](), [packages/evershop/src/modules/checkout/tests/unit/updateCartItemQtySideEffect.test.js:1-83](), [packages/evershop/src/modules/checkout/tests/unit/removeItemSideEffect.test.js:1-80]()

### Environment Configuration for Tests

Tests can mutate configuration using the `config` module:

```javascript
process.env.ALLOW_CONFIG_MUTATIONS = 'true';
import config from 'config';

config.util.setModuleDefaults('pricing', {
  tax: {
    price_including_tax: false
  }
});
```

This pattern allows tests to set up specific configuration scenarios without affecting other tests or the global configuration.

**Sources:** [packages/evershop/src/modules/checkout/tests/unit/addItemSideEffect.test.js:1-15]()

---

## Production Deployment Checklist

When deploying Evershop to production, ensure the following:

### Environment Configuration

| Variable | Required | Purpose | Example |
|----------|----------|---------|---------|
| `DB_HOST` | Yes | Database hostname | `database` or IP address |
| `DB_PORT` | Yes | Database port | `5432` |
| `DB_USER` | Yes | Database username | `postgres` |
| `DB_PASSWORD` | Yes | Database password | Secure password |
| `DB_NAME` | Yes | Database name | `evershop_prod` |
| `NODE_ENV` | Recommended | Runtime environment | `production` |

**Sources:** [docker-compose.yml:7-12](), [packages/evershop/src/lib/util/getEnv.ts:8-11]()

### Pre-Deployment Steps

1. **Build Verification:** Run `npm run compile` locally to verify TypeScript compilation
2. **Test Execution:** Run `npm run test` to ensure all tests pass
3. **Database Preparation:** Ensure PostgreSQL 16 is available with appropriate configuration
4. **Volume Setup:** Create or identify persistent storage location for `postgres-data`
5. **Network Planning:** Configure firewall rules for port 3000 (or 80 in container)
6. **Secrets Management:** Store database credentials securely (avoid committing to version control)

**Sources:** [.github/workflows/build_test.yml:21-23](), [docker-compose.yml:24-31]()

### Post-Deployment Verification

```bash
# Verify services are running
docker compose ps

# Check application logs
docker compose logs app

# Check database logs
docker compose logs database

# Verify database connectivity
docker compose exec app node -e "console.log(process.env.DB_HOST)"

# Health check endpoint (if available)
curl http://localhost:3000/health
```

**Sources:** [docker-compose.yml:1-42]()

### Scaling Considerations

For production scaling:

- **Database:** Use external PostgreSQL with replication instead of containerized database
- **Application:** Scale horizontally by running multiple `app` service replicas behind a load balancer
- **Static Assets:** Configure CDN for `/public` and `/media` directories
- **Session Storage:** Use Redis or external session store instead of in-memory sessions
- **Monitoring:** Add health check endpoints and integrate with monitoring tools

The Docker Compose configuration provided is suitable for single-server deployments. For high-availability scenarios, consider orchestration platforms like Kubernetes or Docker Swarm.

**Sources:** [docker-compose.yml:1-42](), [Dockerfile:1-16]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/images/banner.png](.github/images/banner.png)
- [.github/images/evershop-demo-back.png](.github/images/evershop-demo-back.png)
- [.github/images/evershop-demo-front.png](.github/images/evershop-demo-front.png)
- [.github/images/logo-green.png](.github/images/logo-green.png)
- [.github/images/sponsors/bountyhub.png](.github/images/sponsors/bountyhub.png)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)

</details>



## Purpose and Scope

This document explains the Docker-based deployment strategy for EverShop, including the container architecture, build process, and orchestration setup. It covers the production-ready Docker image, the multi-container docker-compose configuration, and deployment procedures.

For information about the build pipeline and asset compilation, see [Build System](#2.2). For CI/CD integration and testing, see [Testing and CI/CD](#3.2).

---

## Container Architecture Overview

EverShop uses a multi-container architecture orchestrated by Docker Compose. The system consists of two primary services that communicate over a dedicated Docker network.

**Title: Multi-Container Architecture**

```mermaid
graph TB
    subgraph "Docker Host"
        subgraph "MyEverShop Network (bridge)"
            APP["app service<br/>evershop/evershop:latest<br/>Port 3000:3000"]
            DB["database service<br/>postgres:16<br/>Port 5432:5432"]
        end
        
        VOLUME["postgres-data<br/>Volume Mount<br/>/var/lib/postgresql/data"]
    end
    
    HOST_3000["Host Port 3000"]
    HOST_5432["Host Port 5432"]
    
    HOST_3000 --> APP
    HOST_5432 --> DB
    APP -->|"DB_HOST=database<br/>DB_PORT=5432"| DB
    DB --> VOLUME
    
    APP -.->|"depends_on"| DB
```

Sources: [docker-compose.yml:1-42]()

---

## Docker Image Build Process

The EverShop Docker image is built using a Node.js Alpine Linux base image. The Dockerfile defines a multi-stage build process that installs dependencies, compiles assets, and prepares the application for production deployment.

**Title: Dockerfile Build Stages**

```mermaid
graph LR
    BASE["node:18-alpine<br/>Base Image"]
    WORKDIR["WORKDIR /app"]
    NPM["npm install -g npm@9<br/>Upgrade npm"]
    
    subgraph "Copy Application Files"
        PKG["package*.json"]
        PACKAGES["packages/"]
        THEMES["themes/"]
        EXTS["extensions/"]
        PUBLIC["public/"]
        MEDIA["media/"]
        CONFIG["config/"]
        TRANS["translations/"]
    end
    
    INSTALL["npm install<br/>Install Dependencies"]
    BUILD["npm run build<br/>Compile Assets"]
    EXPOSE["EXPOSE 80"]
    CMD["CMD npm run start"]
    
    BASE --> WORKDIR
    WORKDIR --> NPM
    NPM --> PKG
    PKG --> PACKAGES
    PACKAGES --> THEMES
    THEMES --> EXTS
    EXTS --> PUBLIC
    PUBLIC --> MEDIA
    MEDIA --> CONFIG
    CONFIG --> TRANS
    TRANS --> INSTALL
    INSTALL --> BUILD
    BUILD --> EXPOSE
    EXPOSE --> CMD
```

Sources: [Dockerfile:1-16]()

### Build Steps

The image build follows this sequence:

1. **Base Image**: Starts from `node:18-alpine` for a lightweight container
2. **Working Directory**: Sets `/app` as the application root
3. **NPM Upgrade**: Installs npm version 9 globally
4. **File Copy**: Copies all application files in order:
   - `package*.json` for dependency definitions
   - `packages/` containing core platform code
   - `themes/` for storefront themes
   - `extensions/` for optional modules
   - `public/` for static assets
   - `media/` for uploaded files
   - `config/` for configuration files
   - `translations/` for i18n resources
5. **Dependency Installation**: Runs `npm install` to install all packages
6. **Build**: Executes `npm run build` to compile TypeScript and bundle assets
7. **Port Exposure**: Exposes port 80 (though the app runs on 3000)
8. **Startup Command**: Defines `npm run start` as the container entrypoint

Sources: [Dockerfile:1-16]()

---

## Docker Compose Configuration

The `docker-compose.yml` file defines a production-ready multi-container setup with two services: the EverShop application and a PostgreSQL database.

**Title: Service Dependencies and Configuration**

```mermaid
graph TB
    subgraph "docker-compose.yml"
        subgraph "app Service"
            APP_IMAGE["image: evershop/evershop:latest"]
            APP_RESTART["restart: always"]
            APP_ENV["environment:<br/>DB_HOST=database<br/>DB_PORT=5432<br/>DB_PASSWORD=postgres<br/>DB_USER=postgres<br/>DB_NAME=postgres"]
            APP_PORTS["ports: 3000:3000"]
            APP_DEPENDS["depends_on: database"]
        end
        
        subgraph "database Service"
            DB_IMAGE["image: postgres:16"]
            DB_RESTART["restart: unless-stopped"]
            DB_VOLUME["volumes:<br/>postgres-data:/var/lib/postgresql/data"]
            DB_ENV["environment:<br/>POSTGRES_PASSWORD=postgres<br/>POSTGRES_USER=postgres<br/>POSTGRES_DB=postgres"]
            DB_PORTS["ports: 5432:5432"]
        end
        
        NETWORK["networks:<br/>myevershop (bridge)"]
        VOLUME_DEF["volumes:<br/>postgres-data"]
    end
    
    APP_DEPENDS --> DB_IMAGE
    APP_ENV -.->|"connects to"| DB_IMAGE
    DB_VOLUME --> VOLUME_DEF
```

Sources: [docker-compose.yml:1-42]()

### Service: app

The `app` service runs the EverShop application container.

| Configuration | Value | Description |
|--------------|-------|-------------|
| **image** | `evershop/evershop:latest` | Pre-built Docker image from Docker Hub |
| **restart** | `always` | Automatically restart on failure or host reboot |
| **ports** | `3000:3000` | Maps host port 3000 to container port 3000 |
| **depends_on** | `database` | Ensures database starts before app |
| **networks** | `myevershop` | Attached to custom bridge network |

#### Environment Variables

The app service requires database connection parameters passed as environment variables:

- `DB_HOST`: Set to `database` (the service name for internal DNS resolution)
- `DB_PORT`: Set to `5432` (PostgreSQL default port)
- `DB_USER`: Database username (`postgres`)
- `DB_PASSWORD`: Database password (`postgres`)
- `DB_NAME`: Database name (`postgres`)

Sources: [docker-compose.yml:4-18]()

### Service: database

The `database` service runs a PostgreSQL 16 container with persistent storage.

| Configuration | Value | Description |
|--------------|-------|-------------|
| **image** | `postgres:16` | Official PostgreSQL 16 image |
| **restart** | `unless-stopped` | Restart unless manually stopped |
| **ports** | `5432:5432` | Maps host port 5432 to container port 5432 |
| **volumes** | `postgres-data:/var/lib/postgresql/data` | Persists database data |
| **networks** | `myevershop` | Attached to custom bridge network |

#### Environment Variables

PostgreSQL container configuration:

- `POSTGRES_USER`: Database superuser (`postgres`)
- `POSTGRES_PASSWORD`: Superuser password (`postgres`)
- `POSTGRES_DB`: Initial database name (`postgres`)

Sources: [docker-compose.yml:20-33]()

### Network Configuration

The compose file defines a custom bridge network named `MyEverShop`:

```yaml
networks:
  myevershop:
    name: MyEverShop
    driver: bridge
```

This isolated network enables service-to-service communication using service names as hostnames. The app service connects to the database using `DB_HOST=database`, which resolves to the database container's IP address within the network.

Sources: [docker-compose.yml:35-38]()

### Volume Configuration

A named volume `postgres-data` provides persistent storage for the PostgreSQL database:

```yaml
volumes:
  postgres-data:
```

This volume persists data across container restarts and ensures database content is not lost when containers are stopped or recreated. The volume is mounted at `/var/lib/postgresql/data` inside the database container.

Sources: [docker-compose.yml:40-41]()

---

## Deployment Procedures

### Quick Start Deployment

EverShop provides a one-command deployment using Docker Compose:

```bash
curl -sSL https://raw.githubusercontent.com/evershopcommerce/evershop/main/docker-compose.yml > docker-compose.yml
docker compose up -d
```

This command:
1. Downloads the `docker-compose.yml` file from the repository
2. Starts both services in detached mode (`-d`)
3. Pulls the `evershop/evershop:latest` and `postgres:16` images if not present
4. Creates the `MyEverShop` network
5. Creates the `postgres-data` volume
6. Starts the database service first (due to `depends_on`)
7. Starts the app service and connects it to the database

Sources: [README.md:25-35]()

### Service Management Commands

**Start Services**
```bash
docker compose up -d
```

**Stop Services**
```bash
docker compose down
```

**View Logs**
```bash
docker compose logs -f app
docker compose logs -f database
```

**Restart Services**
```bash
docker compose restart app
docker compose restart database
```

**Remove All Data (including volumes)**
```bash
docker compose down -v
```

### Accessing the Application

After deployment, the EverShop application is accessible at:

- **Storefront**: `http://localhost:3000`
- **Admin Panel**: `http://localhost:3000/admin`

The PostgreSQL database is accessible at:

- **Host**: `localhost`
- **Port**: `5432`
- **Database**: `postgres`
- **Username**: `postgres`
- **Password**: `postgres`

---

## Production Deployment Considerations

### Environment Variable Overrides

For production deployments, override the default environment variables using a `.env` file or environment-specific compose files:

```yaml
# docker-compose.prod.yml
services:
  app:
    environment:
      DB_PASSWORD: ${DB_PASSWORD}  # Use secrets management
      NODE_ENV: production
  database:
    environment:
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
```

### Port Configuration

The Dockerfile exposes port 80, but the docker-compose configuration maps port 3000. In production:

- Use a reverse proxy (nginx, Traefik) in front of the app service
- Update the port mapping to `80:3000` to run on standard HTTP port
- Configure SSL/TLS termination at the reverse proxy layer

### Volume Backup Strategy

The `postgres-data` volume contains all database content. Implement regular backups:

```bash
# Backup database
docker compose exec database pg_dump -U postgres postgres > backup.sql

# Restore database
docker compose exec -T database psql -U postgres postgres < backup.sql
```

### Container Health Checks

Add health checks to the compose file for production reliability:

```yaml
services:
  app:
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:3000"]
      interval: 30s
      timeout: 10s
      retries: 3
  
  database:
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 10s
      timeout: 5s
      retries: 5
```

### Resource Limits

Define resource constraints for production deployments:

```yaml
services:
  app:
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 2G
        reservations:
          cpus: '1'
          memory: 1G
  
  database:
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 4G
        reservations:
          cpus: '1'
          memory: 2G
```

---

## Image Build and Publishing

### Building Custom Images

To build a custom EverShop Docker image from the Dockerfile:

```bash
docker build -t my-evershop:latest .
```

Update the docker-compose.yml to use the custom image:

```yaml
services:
  app:
    image: my-evershop:latest
    build: .
```

### Multi-Stage Build Optimization

For production, the Dockerfile uses a single-stage build. The build process:

1. Copies all source files into the container
2. Installs production and development dependencies
3. Compiles TypeScript to JavaScript in `dist/` directories
4. Bundles client-side code with Webpack
5. Retains all source files in the final image

The image size can be optimized using multi-stage builds to exclude development dependencies and source files, keeping only:
- Compiled JavaScript in `dist/` directories
- Client bundles in `public/` directories
- Production dependencies from `node_modules/`

Sources: [Dockerfile:1-16]()

---

## Network Architecture and Service Discovery

**Title: Docker Network Communication**

```mermaid
graph TB
    subgraph "Host Machine"
        PORT_3000["localhost:3000"]
        PORT_5432["localhost:5432"]
    end
    
    subgraph "MyEverShop Bridge Network (172.x.x.x)"
        APP_CONTAINER["app container<br/>hostname: app<br/>IP: 172.x.x.2"]
        DB_CONTAINER["database container<br/>hostname: database<br/>IP: 172.x.x.3"]
    end
    
    PORT_3000 -.->|"Port Mapping"| APP_CONTAINER
    PORT_5432 -.->|"Port Mapping"| DB_CONTAINER
    
    APP_CONTAINER -->|"DB_HOST='database'<br/>DNS Resolution"| DB_CONTAINER
    APP_CONTAINER -->|"PostgreSQL Protocol<br/>Port 5432"| DB_CONTAINER
```

### Service Discovery

Docker Compose automatically configures DNS for service-to-service communication:

- The `app` service resolves `database` to the database container's internal IP
- No external IP addresses or hostnames needed for inter-service communication
- Services communicate over the internal bridge network without exposing ports to the host (except for mapped ports)

### Network Isolation

The `MyEverShop` bridge network provides:

- Isolation from other Docker networks
- Automatic DNS resolution between services
- Firewall rules managed by Docker
- Support for multiple containers per service (for scaling)

Sources: [docker-compose.yml:35-38]()

---

## Troubleshooting

### Container Fails to Start

Check container logs:
```bash
docker compose logs app
```

Common issues:
- Database not ready: The `depends_on` directive ensures startup order but doesn't wait for PostgreSQL to accept connections
- Port conflicts: Another service using port 3000 or 5432
- Missing environment variables: Verify all `DB_*` variables are set correctly

### Database Connection Errors

Verify database connectivity from the app container:
```bash
docker compose exec app sh
nc -zv database 5432
```

Check database logs:
```bash
docker compose logs database
```

### Volume Permission Issues

If the database fails to initialize due to permission errors:
```bash
docker compose down -v  # Remove volumes
docker volume rm $(docker volume ls -q -f name=postgres-data)
docker compose up -d  # Recreate with correct permissions
```

### Build Failures

When building custom images, common failures include:
- Missing files: Ensure all directories referenced in Dockerfile exist
- npm install errors: Check network connectivity and package.json validity
- Build process fails: Verify TypeScript compilation succeeds locally first

Sources: [Dockerfile:1-16](), [docker-compose.yml:1-42]()

---

# Page: Testing and CI/CD

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_test.yml](.github/workflows/build_test.yml)
- [jest.config.js](jest.config.js)
- [packages/evershop/src/lib/util/getEnv.ts](packages/evershop/src/lib/util/getEnv.ts)
- [packages/evershop/src/modules/checkout/tests/unit/addItemSideEffect.test.js](packages/evershop/src/modules/checkout/tests/unit/addItemSideEffect.test.js)
- [packages/evershop/src/modules/checkout/tests/unit/removeItemSideEffect.test.js](packages/evershop/src/modules/checkout/tests/unit/removeItemSideEffect.test.js)
- [packages/evershop/src/modules/checkout/tests/unit/updateCartItemQtySideEffect.test.js](packages/evershop/src/modules/checkout/tests/unit/updateCartItemQtySideEffect.test.js)
- [packages/postgres-query-builder/.swcrc](packages/postgres-query-builder/.swcrc)
- [tsconfig.json](tsconfig.json)

</details>



## Purpose and Scope

This page documents the testing framework and continuous integration/continuous deployment (CI/CD) pipeline in Evershop. It covers the Jest test configuration, unit testing patterns, and the GitHub Actions workflow that validates code changes. For information about the build system that compiles TypeScript and bundles assets, see [Build System](#2.2). For details on Docker-based deployment, see [Docker Deployment](#3.1).

---

## Testing Framework Overview

Evershop uses Jest as its primary testing framework for unit tests. The test suite focuses on business logic validation, particularly around critical e-commerce operations like cart management, item manipulation, and the hook system that enables extensibility.

### Jest Configuration

The Jest configuration is defined in [jest.config.js:1-13]() and establishes the test environment settings:

| Configuration Key | Value | Purpose |
|------------------|-------|---------|
| `testEnvironment` | `"node"` | Run tests in Node.js environment (not browser) |
| `testMatch` | `**/dist/**/tests/**/unit/**/*.test.[jt]s` | Locate unit tests in compiled `dist` directory |
| `modulePathIgnorePatterns` | `<rootDir>/packages/evershop/src/` | Ignore source files, test compiled output only |
| `transformIgnorePatterns` | `/node_modules/(?!(@evershop)/)` | Transform `@evershop` scoped packages |

The configuration includes module name mapping to resolve the custom query builder package and handle ES module imports:

```
moduleNameMapper: {
  '^@evershop/postgres-query-builder$': '<rootDir>/packages/postgres-query-builder/dist/index.js',
  '^@evershop/postgres-query-builder/(.*)$': '<rootDir>/packages/postgres-query-builder/dist/$1',
  '^(\\.{1,2}/.*)\\.js$': '$1'
}
```

**Sources:** [jest.config.js:1-13]()

---

## Test Organization and Patterns

### Test Location Strategy

```mermaid
graph TB
    SRC["Source Files<br/>packages/evershop/src/modules/*/"]
    COMPILE["Compilation Step<br/>tsc / swc"]
    DIST["Compiled Output<br/>packages/evershop/dist/modules/*/"]
    TEST_DIR["Test Directory<br/>.../tests/unit/*.test.js"]
    JEST["Jest Test Runner<br/>jest.config.js"]
    
    SRC -->|"npm run compile"| COMPILE
    COMPILE --> DIST
    DIST --> TEST_DIR
    TEST_DIR -->|"matches testMatch pattern"| JEST
    JEST -->|"executes"| TEST_DIR
    
    note1["testMatch:<br/>**/dist/**/tests/**/unit/**/*.test.[jt]s"]
    note2["modulePathIgnorePatterns:<br/>src/ directory"]
    
    JEST -.-> note1
    JEST -.-> note2
```

Tests are located alongside module code in `tests/unit/` subdirectories. The Jest configuration targets compiled files in the `dist` directory, ensuring tests run against the transpiled JavaScript output rather than TypeScript source. This approach validates that the compilation process produces correct output.

**Sources:** [jest.config.js:11-12]()

---

### Unit Test Patterns

The test suite demonstrates several important testing patterns, particularly for validating the hook and processor system used throughout Evershop. The following diagram shows the test flow for cart operations:

```mermaid
graph TB
    subgraph "Test Setup"
        TEST_FILE["addItemSideEffect.test.js"]
        CONFIG["Config Mutations<br/>ALLOW_CONFIG_MUTATIONS"]
        BASIC["basicSetup.js<br/>Test Initialization"]
    end
    
    subgraph "Test Execution Flow"
        HOOK_REG["Hook Registration<br/>hookBefore() / hookAfter()"]
        PROC_REG["Processor Registration<br/>addProcessor()"]
        CART_INST["Cart Instance<br/>new Cart({status: 1})"]
        CART_OP["Cart Operations<br/>cart.addItem()<br/>cart.updateItemQty()<br/>cart.removeItem()"]
    end
    
    subgraph "Assertions"
        ITEMS["cart.getItems()"]
        EXPECT["Jest Expectations<br/>expect().toEqual()"]
    end
    
    TEST_FILE --> CONFIG
    TEST_FILE --> BASIC
    TEST_FILE --> HOOK_REG
    TEST_FILE --> PROC_REG
    HOOK_REG --> CART_INST
    PROC_REG --> CART_INST
    CART_INST --> CART_OP
    CART_OP --> ITEMS
    ITEMS --> EXPECT
```

**Sources:** [packages/evershop/src/modules/checkout/tests/unit/addItemSideEffect.test.js:1-84]()

---

### Hook Testing Pattern

The test suite validates the three extension points in the cart system: `hookBefore`, `addProcessor`, and `hookAfter`. The following table summarizes the test categories:

| Test Category | Hook Type | Purpose | Example Test |
|--------------|-----------|---------|--------------|
| Validation | `hookBefore` | Prevent operations based on business rules | [addItemSideEffect.test.js:38-61]() - Block adding items by SKU |
| Transformation | `addProcessor` | Modify data before operation | [addItemSideEffect.test.js:63-83]() - Adjust quantity before adding |
| Side Effects | `hookAfter` | Trigger additional operations | [addItemSideEffect.test.js:18-36]() - Auto-add related items |

#### Example: Testing hookBefore Validation

```mermaid
sequenceDiagram
    participant Test as "Test Code"
    participant Hook as "hookBefore('addCartItem')"
    participant Cart as "Cart.addItem()"
    participant Assert as "Jest Assertions"
    
    Test->>Hook: "Register validation function"
    Note over Hook: "Check if SKU === 'SKU1'"
    Test->>Cart: "cart.addItem(1, 1, {})"
    Cart->>Hook: "Execute registered hooks"
    Hook-->>Cart: "throw Error('not saleable')"
    Cart-->>Test: "Operation blocked"
    Test->>Assert: "expect(error.message)"
    Test->>Cart: "cart.getItems()"
    Cart-->>Test: "items.length === 0"
    Test->>Assert: "expect(items.length).toEqual(0)"
```

The test at [addItemSideEffect.test.js:38-61]() demonstrates validation hooks:

- Registers a `hookBefore` callback that checks product SKU
- Attempts to add a blocked item
- Catches the thrown error and validates the message
- Confirms the cart remains empty (operation was prevented)

**Sources:** [packages/evershop/src/modules/checkout/tests/unit/addItemSideEffect.test.js:38-61](), [packages/evershop/src/modules/checkout/tests/unit/updateCartItemQtySideEffect.test.js:55-81](), [packages/evershop/src/modules/checkout/tests/unit/removeItemSideEffect.test.js:53-78]()

---

#### Example: Testing hookAfter Side Effects

The test at [addItemSideEffect.test.js:18-36]() validates post-operation side effects:

- Registers a `hookAfter` callback that auto-adds a second item
- Adds the triggering item to the cart
- Validates that both items exist in the cart with correct product IDs

This pattern is repeated for `updateCartItemQty` [updateCartItemQtySideEffect.test.js:29-53]() and `removeCartItem` [removeItemSideEffect.test.js:28-51]() operations.

**Sources:** [packages/evershop/src/modules/checkout/tests/unit/addItemSideEffect.test.js:18-36](), [packages/evershop/src/modules/checkout/tests/unit/updateCartItemQtySideEffect.test.js:29-53](), [packages/evershop/src/modules/checkout/tests/unit/removeItemSideEffect.test.js:28-51]()

---

#### Example: Testing Processor Transformation

The test at [addItemSideEffect.test.js:63-83]() demonstrates data transformation:

- Registers a `cartItemBeforeAdd` processor
- The processor accesses request context to find desired quantity
- Modifies item quantity before it's added to cart
- Validates final quantities reflect both direct and modified values

**Sources:** [packages/evershop/src/modules/checkout/tests/unit/addItemSideEffect.test.js:63-83]()

---

### Test Environment Configuration

Tests use environment variables and configuration mutations to control behavior:

```
process.env.ALLOW_CONFIG_MUTATIONS = 'true';
config.util.setModuleDefaults('pricing', {
  tax: { price_including_tax: false }
});
```

This pattern appears in all test files [addItemSideEffect.test.js:1-15](), [updateCartItemQtySideEffect.test.js:1-11](), [removeItemSideEffect.test.js:1-11]() to ensure consistent pricing calculations during tests.

**Sources:** [packages/evershop/src/modules/checkout/tests/unit/addItemSideEffect.test.js:1-15](), [packages/evershop/src/modules/checkout/tests/unit/updateCartItemQtySideEffect.test.js:1-11](), [packages/evershop/src/modules/checkout/tests/unit/removeItemSideEffect.test.js:1-11]()

---

## CI/CD Pipeline

### GitHub Actions Workflow

The CI/CD pipeline is defined in [.github/workflows/build_test.yml:1-23]() and runs on every pull request to validate code changes before merging.

```mermaid
graph TB
    subgraph "Trigger"
        PR["Pull Request<br/>Event"]
    end
    
    subgraph "GitHub Actions Workflow<br/>build_test.yml"
        MATRIX["Matrix Strategy<br/>Node 20, Node 22"]
        UBUNTU["Runner<br/>ubuntu-latest"]
    end
    
    subgraph "Build Steps"
        CHECKOUT["actions/checkout@v2<br/>Clone repository"]
        SETUP["actions/setup-node@v2<br/>Install Node.js"]
        NPM_UP["npm install -g npm@9<br/>Update npm"]
        INSTALL["npm install<br/>Install dependencies"]
        COMPILE["npm run compile<br/>Compile TypeScript"]
        COMPILE_DB["npm run compile:db<br/>Compile database types"]
        TEST["npm run test<br/>Run Jest tests"]
    end
    
    subgraph "Validation"
        SUCCESS["All tests pass<br/>PR approved for merge"]
        FAILURE["Test failures<br/>PR blocked"]
    end
    
    PR --> MATRIX
    MATRIX --> UBUNTU
    UBUNTU --> CHECKOUT
    CHECKOUT --> SETUP
    SETUP --> NPM_UP
    NPM_UP --> INSTALL
    INSTALL --> COMPILE
    COMPILE --> COMPILE_DB
    COMPILE_DB --> TEST
    TEST --> SUCCESS
    TEST --> FAILURE
```

**Sources:** [.github/workflows/build_test.yml:1-23]()

---

### Workflow Configuration

The GitHub Actions workflow uses a matrix strategy to test across multiple Node.js versions:

| Workflow Attribute | Configuration |
|-------------------|---------------|
| **Trigger** | `on: [pull_request]` |
| **Runner** | `ubuntu-latest` |
| **Node.js Versions** | `['20', '22']` |
| **npm Version** | `9` (explicitly upgraded) |

The workflow executes the following steps in sequence:

1. **Checkout** (`actions/checkout@v2`): Clones the repository at the PR commit
2. **Setup Node** (`actions/setup-node@v2`): Installs the matrix Node.js version
3. **Update npm**: Ensures npm version 9 is used (`npm install -g npm@9`)
4. **Install Dependencies**: Runs `npm install` to resolve workspace dependencies
5. **Compile TypeScript**: Executes `npm run compile` to transpile source code
6. **Compile Database**: Runs `npm run compile:db` for database type generation
7. **Run Tests**: Executes `npm run test` to run the Jest test suite

**Sources:** [.github/workflows/build_test.yml:5-23]()

---

### Matrix Testing Strategy

```mermaid
graph LR
    subgraph "Matrix Definition"
        MATRIX_DEF["matrix:<br/>node: ['20', '22']"]
    end
    
    subgraph "Job Instances"
        JOB_20["Job: Node 20<br/>ubuntu-latest"]
        JOB_22["Job: Node 22<br/>ubuntu-latest"]
    end
    
    subgraph "Parallel Execution"
        STEPS_20["Build & Test<br/>Node 20"]
        STEPS_22["Build & Test<br/>Node 22"]
    end
    
    subgraph "Results"
        RESULT_20["Pass/Fail<br/>Node 20"]
        RESULT_22["Pass/Fail<br/>Node 22"]
        COMBINED["Both must pass<br/>for PR approval"]
    end
    
    MATRIX_DEF --> JOB_20
    MATRIX_DEF --> JOB_22
    JOB_20 --> STEPS_20
    JOB_22 --> STEPS_22
    STEPS_20 --> RESULT_20
    STEPS_22 --> RESULT_22
    RESULT_20 --> COMBINED
    RESULT_22 --> COMBINED
```

The matrix strategy defined at [build_test.yml:8-10]() runs two parallel jobs, one for each Node.js version. Both jobs must pass for the pull request to be approved. This ensures compatibility across supported Node.js LTS versions.

**Sources:** [.github/workflows/build_test.yml:8-10]()

---

## Running Tests Locally

### Command Execution Flow

```mermaid
graph TB
    subgraph "Development Commands"
        DEV["Developer"]
        CMD_COMPILE["npm run compile"]
        CMD_DB["npm run compile:db"]
        CMD_TEST["npm run test"]
    end
    
    subgraph "Compilation Phase"
        TSC["TypeScript Compiler<br/>tsconfig.json"]
        SWC["SWC Compiler<br/>.swcrc"]
        DIST["dist/ directory<br/>Compiled output"]
    end
    
    subgraph "Test Execution"
        JEST_CLI["Jest CLI"]
        JEST_CONFIG["jest.config.js"]
        TEST_FILES["Test files<br/>dist/**/tests/unit/*.test.js"]
        RESULTS["Test Results<br/>Pass/Fail summary"]
    end
    
    DEV --> CMD_COMPILE
    DEV --> CMD_DB
    DEV --> CMD_TEST
    
    CMD_COMPILE --> TSC
    CMD_COMPILE --> SWC
    TSC --> DIST
    SWC --> DIST
    
    CMD_DB --> DIST
    
    CMD_TEST --> JEST_CLI
    JEST_CLI --> JEST_CONFIG
    JEST_CONFIG --> TEST_FILES
    TEST_FILES --> RESULTS
```

Developers run tests locally using the same commands executed in CI:

```bash
npm install           # Install dependencies
npm run compile       # Compile TypeScript source
npm run compile:db    # Generate database types
npm run test          # Run Jest test suite
```

The `npm run test` command invokes Jest, which reads [jest.config.js:1-13]() and executes tests matching the pattern `**/dist/**/tests/**/unit/**/*.test.[jt]s`.

**Sources:** [.github/workflows/build_test.yml:20-23](), [jest.config.js:1-13]()

---

## TypeScript and Build Configuration

### TypeScript Compiler Options

The TypeScript configuration in [tsconfig.json:2-25]() controls the compilation process that produces the output tested by Jest:

| Option | Value | Impact on Testing |
|--------|-------|-------------------|
| `module` | `NodeNext` | Generates ES modules with proper imports |
| `target` | `ES2018` | Ensures compatibility with Node.js test environment |
| `outDir` | `./dist` | Places compiled files where Jest expects them |
| `declaration` | `true` | Generates `.d.ts` files for type checking |
| `sourceMap` | `true` | Enables debugging with original source locations |

**Sources:** [tsconfig.json:2-25]()

---

### SWC Fast Compilation

For rapid iteration during development, the project uses SWC as an alternative compiler. The configuration in [packages/postgres-query-builder/.swcrc:1-27]() specifies:

- **Parser**: TypeScript with JSX support (`tsx: true`)
- **Target**: ES2022 for modern Node.js features
- **Module**: ES6 module format
- **Features**: Top-level await, dynamic imports, decorators

The SWC compiler produces functionally equivalent output to TypeScript while offering faster compilation speeds during development cycles.

**Sources:** [packages/postgres-query-builder/.swcrc:1-27]()

---

## Integration with Build and Deployment

The testing and CI/CD pipeline integrates with other system components:

```mermaid
graph TB
    subgraph "Development Workflow"
        CODE["Code Changes<br/>src/"]
        PR["Create Pull Request"]
    end
    
    subgraph "CI Pipeline<br/>build_test.yml"
        CI_BUILD["Compile<br/>TypeScript/SWC"]
        CI_TEST["Run Tests<br/>Jest"]
        CI_RESULT["CI Status<br/>Pass/Fail"]
    end
    
    subgraph "Post-Merge"
        MERGE["Merge to main"]
        BUILD["Production Build<br/>See: Build System"]
        DOCKER["Docker Image<br/>See: Docker Deployment"]
        DEPLOY["Deployment"]
    end
    
    CODE --> PR
    PR --> CI_BUILD
    CI_BUILD --> CI_TEST
    CI_TEST --> CI_RESULT
    CI_RESULT -->|"Pass"| MERGE
    MERGE --> BUILD
    BUILD --> DOCKER
    DOCKER --> DEPLOY
    
    note1["Build System details:<br/>See page 2.2"]
    note2["Docker Deployment:<br/>See page 3.1"]
    
    BUILD -.-> note1
    DOCKER -.-> note2
```

The CI/CD pipeline acts as a quality gate:

1. **Before Merge**: Pull requests must pass all tests in the CI pipeline
2. **Build System** (see [Build System](#2.2)): The production build process uses the same compilation commands
3. **Docker Deployment** (see [Docker Deployment](#3.1)): Validated code is packaged into containers
4. **Deployment**: Only tested and validated code reaches production

**Sources:** [.github/workflows/build_test.yml:1-23]()

---

## Environment Variable Configuration

Tests and CI jobs use environment variables for configuration. The `getEnv` utility function at [packages/evershop/src/lib/util/getEnv.ts:8-11]() provides a type-safe way to access environment variables with defaults:

```typescript
export function getEnv(name: string, defaultValue?: string): string {
  const value = process.env[name];
  return value !== undefined ? (value as string) : (defaultValue as string);
}
```

This pattern allows tests to override configuration values as seen in [addItemSideEffect.test.js:1]() where `ALLOW_CONFIG_MUTATIONS` is set to enable test-specific configuration changes.

**Sources:** [packages/evershop/src/lib/util/getEnv.ts:8-11](), [packages/evershop/src/modules/checkout/tests/unit/addItemSideEffect.test.js:1]()

---

# Page: Core Modules

# Core Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/create-evershop-app/README.md](packages/create-evershop-app/README.md)
- [packages/create-evershop-app/createEverShopApp.js](packages/create-evershop-app/createEverShopApp.js)
- [packages/create-evershop-app/package.json](packages/create-evershop-app/package.json)
- [packages/evershop/package.json](packages/evershop/package.json)
- [packages/evershop/src/modules/auth/migration/Version-1.0.1.js](packages/evershop/src/modules/auth/migration/Version-1.0.1.js)

</details>



This document provides an overview of the core e-commerce modules in Evershop and their responsibilities. Each module encapsulates a specific domain of functionality within the platform, implementing the business logic, database interactions, GraphQL APIs, and frontend components for that domain.

For detailed information about specific modules, see:
- **Catalog**: Products, categories, collections, and attributes - [Catalog Module](#4.1)
- **Checkout and Cart**: Shopping cart and checkout flow - [Checkout and Cart System](#4.2)
- **Order Management**: Order lifecycle and fulfillment - [Order Management System](#4.3)
- **CMS**: Content management and widgets - [CMS and Widget System](#4.4)
- **Customer**: Customer accounts and authentication - [Customer Management](#4.5)

For information about how modules are loaded and bootstrapped, see [Module System](#2.1). For payment integrations, see [Payment System](#5).

## Module Organization

Evershop organizes functionality into domain-specific modules located at `packages/evershop/src/modules/`. Each module is a self-contained package with its own:

- **Services**: Business logic and data access layer
- **GraphQL**: Type definitions and resolvers
- **API Routes**: REST endpoints for specific operations
- **Migration**: Database schema definitions
- **Pages**: Admin and frontend components
- **Bootstrap**: Module initialization and registry configuration

Modules export their services through package.json exports, making them available for consumption by other modules and extensions [packages/evershop/package.json:82-105]().

**Sources:** [packages/evershop/package.json:1-247]()

## Module Structure

```mermaid
graph TB
    subgraph "Module Directory Structure"
        MODULE["module_name/"]
        MODULE --> SERVICES["services/<br/>Business Logic"]
        MODULE --> GRAPHQL["graphql/<br/>Type Defs & Resolvers"]
        MODULE --> API["api/<br/>REST Endpoints"]
        MODULE --> MIGRATION["migration/<br/>Database Schema"]
        MODULE --> PAGES_ADMIN["pages/admin/<br/>Admin Components"]
        MODULE --> PAGES_FRONTEND["pages/frontStore/<br/>Frontend Components"]
        MODULE --> BOOTSTRAP["bootstrap.js<br/>Initialization"]
    end
    
    subgraph "Service Layer"
        SERVICES --> SERVICE_EXPORTS["Exported Functions"]
        SERVICE_EXPORTS --> DATA_ACCESS["Database Queries"]
        SERVICE_EXPORTS --> BUSINESS_LOGIC["Business Rules"]
        SERVICE_EXPORTS --> VALIDATION["Data Validation"]
    end
    
    subgraph "GraphQL Layer"
        GRAPHQL --> TYPES["types/*.graphql"]
        GRAPHQL --> RESOLVERS["services/resolvers/*.js"]
        TYPES --> SCHEMA["GraphQL Schema"]
        RESOLVERS --> SCHEMA
    end
    
    subgraph "Package Exports"
        SERVICE_EXPORTS --> PKG_EXPORT["@evershop/evershop<br/>module/services"]
    end
```

**Sources:** [packages/evershop/package.json:82-105]()

## Core Platform Modules

These modules provide foundational services and infrastructure that other modules depend on.

### Base Module

The `base` module provides core platform functionality:

| Component | Responsibility |
|-----------|---------------|
| **Routing** | Request handling and middleware pipeline |
| **Configuration** | System settings and environment variables |
| **Utilities** | Shared helper functions and utilities |
| **File Management** | Upload and file storage abstractions |
| **Localization** | Translation and internationalization |

The base module has no dependencies on other e-commerce modules and serves as the foundation layer.

**Sources:** High-level architecture diagrams

### Auth Module

The `auth` module handles authentication and authorization:

| Component | Responsibility |
|-----------|---------------|
| **Admin Users** | Backend user accounts and permissions |
| **Session Management** | User sessions using `connect-pg-simple` |
| **Authentication** | Login/logout functionality |
| **Password Management** | Password hashing and reset flows |

Sessions are stored in a PostgreSQL `session` table following the `connect-pg-simple` schema [packages/evershop/src/modules/auth/migration/Version-1.0.1.js:8-23]().

**Sources:** [packages/evershop/src/modules/auth/migration/Version-1.0.1.js:1-24]()

### GraphQL Module

The `graphql` module provides a unified API layer:

| Component | Responsibility |
|-----------|---------------|
| **Schema Builder** | Aggregates GraphQL types from all modules |
| **Query Execution** | Processes GraphQL queries and mutations |
| **Type Extensions** | Allows modules to extend the schema |
| **Resolvers** | Delegates to module-specific resolvers |

The GraphQL server serves as the primary API interface for frontend applications, consolidating data access from multiple modules into a single endpoint. Services are exported via `@evershop/evershop/graphql/services` [packages/evershop/package.json:78-81]().

**Sources:** [packages/evershop/package.json:78-81](), High-level architecture diagrams

## E-commerce Domain Modules

These modules implement core e-commerce functionality.

### Catalog Module

The `catalog` module manages products, categories, and product attributes:

| Component | Responsibility |
|-----------|---------------|
| **Products** | Product data, variants, pricing, inventory |
| **Categories** | Hierarchical category tree |
| **Collections** | Product groupings and featured collections |
| **Attributes** | Product attribute definitions and values |

Services are exported via `@evershop/evershop/catalog/services` [packages/evershop/package.json:82-85](). The catalog module is one of the highest-importance modules (importance: 31.91).

**Sources:** [packages/evershop/package.json:82-85](), High-level architecture diagrams

### Checkout Module

The `checkout` module orchestrates the shopping cart and checkout process:

| Component | Responsibility |
|-----------|---------------|
| **Cart Management** | Cart creation, item management, calculations |
| **DataObject Pattern** | Field resolution engine for cart/item data |
| **Checkout Flow** | Multi-step checkout coordination |
| **Integration** | Coordinates with promotion, tax, and payment modules |

Services are exported via `@evershop/evershop/checkout/services` [packages/evershop/package.json:94-97](). The checkout module has high importance (27.38) and uses a sophisticated DataObject pattern for extensibility.

**Sources:** [packages/evershop/package.json:94-97](), High-level architecture diagrams

### Order Management System (OMS)

The `oms` module handles order lifecycle:

| Component | Responsibility |
|-----------|---------------|
| **Order Processing** | Order creation from cart data |
| **Status Management** | Order and payment status transitions |
| **Shipments** | Shipment tracking and fulfillment |
| **Order Activities** | Audit trail of order changes |

Services are exported via `@evershop/evershop/oms/services` [packages/evershop/package.json:98-101](). The OMS module has importance of 20.48.

**Sources:** [packages/evershop/package.json:98-101](), High-level architecture diagrams

### Customer Module

The `customer` module manages customer accounts:

| Component | Responsibility |
|-----------|---------------|
| **Customer Accounts** | Customer registration and profiles |
| **Addresses** | Shipping and billing address management |
| **Customer Groups** | Customer segmentation for pricing/promotions |
| **Authentication** | Frontend customer login/logout |

Services are exported via `@evershop/evershop/customer/services` [packages/evershop/package.json:86-89]().

**Sources:** [packages/evershop/package.json:86-89](), High-level architecture diagrams

### Promotion Module

The `promotion` module implements discount logic:

| Component | Responsibility |
|-----------|---------------|
| **Coupons** | Coupon code management |
| **Validators** | Eligibility rules (date, usage, customer, subtotal) |
| **Calculators** | Discount calculation (percentage, fixed, buy X get Y) |
| **Integration** | Hooks into cart field resolution |

The promotion module integrates tightly with the checkout module to apply discounts during cart calculations.

**Sources:** High-level architecture diagrams

### Tax Module

The `tax` module calculates taxes:

| Component | Responsibility |
|-----------|---------------|
| **Tax Rates** | Tax rate configuration by location and product class |
| **Tax Calculation** | Item and shipping tax computation |
| **Address-based Logic** | Tax determination by shipping address |
| **Integration** | Provides tax fields to cart field resolution |

**Sources:** High-level architecture diagrams

## Content and Integration Modules

### CMS Module

The `cms` module provides content management:

| Component | Responsibility |
|-----------|---------------|
| **Pages** | CMS page creation and management |
| **Widgets** | Reusable content blocks |
| **Widget Registry** | Widget type registration and settings |
| **Widget Manager** | Widget lifecycle and rendering |

Services are exported via `@evershop/evershop/cms/services` [packages/evershop/package.json:102-105](). The CMS module has importance of 26.91.

**Sources:** [packages/evershop/package.json:102-105](), High-level architecture diagrams

### Payment Modules

Payment integration modules (Stripe, PayPal, COD) provide payment processing:

| Module | Responsibility |
|--------|---------------|
| **stripe** | Stripe payment gateway integration |
| **paypal** | PayPal payment gateway integration |
| **cod** | Cash on delivery payment method |

Each payment module registers itself via the payment method registry and integrates with the checkout flow. See [Payment System](#5) for detailed information.

**Sources:** High-level architecture diagrams

## Module Dependencies and Data Flow

```mermaid
graph LR
    subgraph "Foundation Layer"
        BASE["base"]
        AUTH["auth"]
        GRAPHQL["graphql"]
    end
    
    subgraph "Domain Layer"
        CATALOG["catalog"]
        CUSTOMER["customer"]
        PROMOTION["promotion"]
        TAX["tax"]
    end
    
    subgraph "Process Layer"
        CHECKOUT["checkout"]
        OMS["oms"]
    end
    
    subgraph "Content Layer"
        CMS["cms"]
    end
    
    subgraph "Integration Layer"
        STRIPE["stripe"]
        PAYPAL["paypal"]
        COD["cod"]
    end
    
    BASE --> AUTH
    BASE --> GRAPHQL
    BASE --> CATALOG
    BASE --> CMS
    
    GRAPHQL --> CATALOG
    GRAPHQL --> CUSTOMER
    GRAPHQL --> CHECKOUT
    GRAPHQL --> OMS
    GRAPHQL --> CMS
    
    CUSTOMER --> CHECKOUT
    CATALOG --> CHECKOUT
    PROMOTION --> CHECKOUT
    TAX --> CHECKOUT
    
    CHECKOUT --> OMS
    CUSTOMER --> OMS
    
    CHECKOUT --> STRIPE
    CHECKOUT --> PAYPAL
    CHECKOUT --> COD
```

This diagram shows the primary dependencies between modules. The foundation layer (base, auth, graphql) provides services to all other modules. The domain layer (catalog, customer, promotion, tax) encapsulates business entities. The process layer (checkout, oms) orchestrates multi-step workflows. The content layer (cms) manages editorial content. The integration layer (payment modules) connects to external services.

**Sources:** High-level architecture diagrams

## Service Layer Architecture

```mermaid
graph TB
    subgraph "Module Service Export"
        PKG["@evershop/evershop"]
        PKG --> CATALOG_SVC["catalog/services"]
        PKG --> CUSTOMER_SVC["customer/services"]
        PKG --> CHECKOUT_SVC["checkout/services"]
        PKG --> OMS_SVC["oms/services"]
        PKG --> CMS_SVC["cms/services"]
        PKG --> GRAPHQL_SVC["graphql/services"]
        PKG --> SETTING_SVC["setting/services"]
    end
    
    subgraph "Service Implementation"
        CATALOG_SVC --> CATALOG_FUNCS["Product Functions<br/>Category Functions<br/>Collection Functions"]
        CUSTOMER_SVC --> CUSTOMER_FUNCS["Customer Functions<br/>Address Functions<br/>Group Functions"]
        CHECKOUT_SVC --> CHECKOUT_FUNCS["Cart Functions<br/>Item Functions<br/>Checkout Functions"]
        OMS_SVC --> OMS_FUNCS["Order Functions<br/>Shipment Functions<br/>Activity Functions"]
        CMS_SVC --> CMS_FUNCS["Page Functions<br/>Widget Functions"]
    end
    
    subgraph "Data Access"
        CATALOG_FUNCS --> QB["Query Builder"]
        CUSTOMER_FUNCS --> QB
        CHECKOUT_FUNCS --> QB
        OMS_FUNCS --> QB
        CMS_FUNCS --> QB
        QB --> PG["PostgreSQL"]
    end
```

Each module exports its services through the main package.json exports field [packages/evershop/package.json:82-105](). These services provide typed functions for data access and business logic, using the `@evershop/postgres-query-builder` for database operations.

**Sources:** [packages/evershop/package.json:82-105]()

## Setting Module

The `setting` module manages system configuration:

| Component | Responsibility |
|-----------|---------------|
| **System Settings** | Store configuration (name, address, contact) |
| **Payment Settings** | Payment method configuration |
| **Shipping Settings** | Shipping method configuration |
| **Email Settings** | Email service configuration |

Services are exported via `@evershop/evershop/setting/services` [packages/evershop/package.json:90-93]().

**Sources:** [packages/evershop/package.json:90-93]()

## Module Initialization

```mermaid
graph LR
    subgraph "Bootstrap Phase"
        START["Application Start"]
        LOAD_CORE["Load Core Modules"]
        LOAD_EXT["Load Extensions"]
    end
    
    subgraph "Module Bootstrap"
        BOOTSTRAP["bootstrap.js"]
        BOOTSTRAP --> PROCESSORS["Register Processors"]
        BOOTSTRAP --> HOOKS["Register Hooks"]
        BOOTSTRAP --> WIDGETS["Register Widgets"]
        BOOTSTRAP --> PAYMENT["Register Payment Methods"]
    end
    
    subgraph "Registries"
        PROCESSORS --> PROC_REG["Processor Registry"]
        HOOKS --> HOOK_REG["Hook Registry"]
        WIDGETS --> WIDGET_REG["Widget Registry"]
        PAYMENT --> PAYMENT_REG["Payment Registry"]
    end
    
    START --> LOAD_CORE
    LOAD_CORE --> LOAD_EXT
    LOAD_CORE --> BOOTSTRAP
    LOAD_EXT --> BOOTSTRAP
```

During application bootstrap, each module's `bootstrap.js` file executes to register its capabilities with various system registries. This allows modules to extend and customize platform behavior. See [Module System](#2.1) for detailed information about the bootstrap process.

**Sources:** High-level architecture diagrams

## Summary

The core modules of Evershop implement a clean separation of concerns with each module responsible for a specific domain. Modules are:

- **Self-contained**: Each module includes its own services, GraphQL types, migrations, and UI components
- **Loosely coupled**: Modules interact through well-defined service interfaces and registries
- **Extensible**: Extension modules can enhance or override module functionality through hooks and processors
- **Export-based**: Services are explicitly exported through package.json for type-safe consumption

The modular architecture enables independent development and testing of features while maintaining clear boundaries between different areas of functionality.

**Sources:** [packages/evershop/package.json:1-247](), High-level architecture diagrams

---

# Page: Catalog Module

# Catalog Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/evershop/src/lib/util/filterOperationMap.ts](packages/evershop/src/lib/util/filterOperationMap.ts)
- [packages/evershop/src/lib/webpack/createBaseConfig.js](packages/evershop/src/lib/webpack/createBaseConfig.js)
- [packages/evershop/src/modules/catalog/api/addProductToCategory/[context]bodyParser[auth].js](packages/evershop/src/modules/catalog/api/addProductToCategory/[context]bodyParser[auth].js)
- [packages/evershop/src/modules/catalog/api/addProductToCategory/addProducts.js](packages/evershop/src/modules/catalog/api/addProductToCategory/addProducts.js)
- [packages/evershop/src/modules/catalog/api/addProductToCategory/payloadSchema.json](packages/evershop/src/modules/catalog/api/addProductToCategory/payloadSchema.json)
- [packages/evershop/src/modules/catalog/api/addProductToCategory/route.json](packages/evershop/src/modules/catalog/api/addProductToCategory/route.json)
- [packages/evershop/src/modules/catalog/api/addProductToCollection/addProducts.js](packages/evershop/src/modules/catalog/api/addProductToCollection/addProducts.js)
- [packages/evershop/src/modules/catalog/api/removeProductFromCategory/[context]bodyParser[auth].js](packages/evershop/src/modules/catalog/api/removeProductFromCategory/[context]bodyParser[auth].js)
- [packages/evershop/src/modules/catalog/api/removeProductFromCategory/removeProducts.js](packages/evershop/src/modules/catalog/api/removeProductFromCategory/removeProducts.js)
- [packages/evershop/src/modules/catalog/api/removeProductFromCategory/route.json](packages/evershop/src/modules/catalog/api/removeProductFromCategory/route.json)
- [packages/evershop/src/modules/catalog/api/removeProductFromCollection/removeProducts.js](packages/evershop/src/modules/catalog/api/removeProductFromCollection/removeProducts.js)
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.graphql](packages/evershop/src/modules/catalog/graphql/types/Category/Category.graphql)
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js](packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js)
- [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.graphql](packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.graphql)
- [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.resolvers.js](packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.resolvers.js)
- [packages/evershop/src/modules/catalog/pages/admin/collectionGrid/Grid.jsx](packages/evershop/src/modules/catalog/pages/admin/collectionGrid/Grid.jsx)
- [packages/evershop/src/modules/catalog/services/AttributeGroupCollection.js](packages/evershop/src/modules/catalog/services/AttributeGroupCollection.js)
- [packages/evershop/src/modules/catalog/services/registerDefaultAttributeCollectionFilters.js](packages/evershop/src/modules/catalog/services/registerDefaultAttributeCollectionFilters.js)
- [packages/evershop/src/modules/catalog/services/registerDefaultCategoryCollectionFilters.js](packages/evershop/src/modules/catalog/services/registerDefaultCategoryCollectionFilters.js)
- [packages/evershop/src/modules/catalog/services/registerDefaultCollectionCollectionFilters.js](packages/evershop/src/modules/catalog/services/registerDefaultCollectionCollectionFilters.js)
- [packages/evershop/src/modules/cms/services/registerDefaultPageCollectionFilters.js](packages/evershop/src/modules/cms/services/registerDefaultPageCollectionFilters.js)
- [packages/evershop/src/modules/cms/services/registerDefaultWidgetCollectionFilters.js](packages/evershop/src/modules/cms/services/registerDefaultWidgetCollectionFilters.js)
- [packages/evershop/src/modules/customer/services/registerDefaultCustomerCollectionFilters.js](packages/evershop/src/modules/customer/services/registerDefaultCustomerCollectionFilters.js)
- [packages/evershop/src/modules/oms/services/registerDefaultOrderCollectionFilters.js](packages/evershop/src/modules/oms/services/registerDefaultOrderCollectionFilters.js)
- [packages/evershop/src/modules/promotion/services/registerDefaultCouponCollectionFilters.js](packages/evershop/src/modules/promotion/services/registerDefaultCouponCollectionFilters.js)

</details>



## Purpose and Scope

The Catalog Module manages the core e-commerce product catalog, including products, categories, collections, and product attributes. This module provides the data layer and business logic for organizing, filtering, and querying product information through a GraphQL API.

For information about the cart and checkout process, see [Checkout and Cart System](#4.2). For order management after purchase, see [Order Management System](#4.3). For GraphQL API reference across all modules, see [GraphQL API Reference](#8).

## Architecture Overview

The Catalog Module implements a layered architecture with GraphQL resolvers, service classes that use the Collection pattern for querying, and REST APIs for administrative operations.

```mermaid
graph TB
    subgraph "GraphQL Layer"
        CategoryResolvers["Category.resolvers.js"]
        CollectionResolvers["Collection.resolvers.js"]
        ProductResolvers["Product.resolvers.js"]
    end
    
    subgraph "Service Layer - Collection Pattern"
        CategoryCollection["CategoryCollection"]
        CollectionCollection["CollectionCollection"]
        ProductCollection["ProductCollection"]
        AttributeGroupCollection["AttributeGroupCollection"]
    end
    
    subgraph "Base Query Services"
        getCategoriesBaseQuery["getCategoriesBaseQuery()"]
        getCollectionsBaseQuery["getCollectionsBaseQuery()"]
        getProductsByCategoryBaseQuery["getProductsByCategoryBaseQuery()"]
        getProductsByCollectionBaseQuery["getProductsByCollectionBaseQuery()"]
    end
    
    subgraph "Filter Registration"
        registerDefaultCategoryCollectionFilters["registerDefaultCategoryCollectionFilters()"]
        registerDefaultCollectionCollectionFilters["registerDefaultCollectionCollectionFilters()"]
        registerDefaultAttributeCollectionFilters["registerDefaultAttributeCollectionFilters()"]
    end
    
    subgraph "REST APIs"
        addProductToCategory["/categories/:category_id/products POST"]
        removeProductFromCategory["/categories/:category_id/products/:product_id DELETE"]
        addProductToCollection["/collections/:collection_id/products POST"]
        removeProductFromCollection["/collections/:collection_id/products/:product_id DELETE"]
    end
    
    subgraph "Database"
        category_table["category table"]
        product_table["product table"]
        collection_table["collection table"]
        product_collection_table["product_collection table"]
        attribute_table["attribute table"]
    end
    
    CategoryResolvers --> CategoryCollection
    CategoryResolvers --> getCategoriesBaseQuery
    CollectionResolvers --> CollectionCollection
    CollectionResolvers --> getCollectionsBaseQuery
    ProductResolvers --> ProductCollection
    
    CategoryCollection --> getCategoriesBaseQuery
    CollectionCollection --> getCollectionsBaseQuery
    ProductCollection --> getProductsByCategoryBaseQuery
    ProductCollection --> getProductsByCollectionBaseQuery
    
    CategoryCollection --> registerDefaultCategoryCollectionFilters
    CollectionCollection --> registerDefaultCollectionCollectionFilters
    AttributeGroupCollection --> registerDefaultAttributeCollectionFilters
    
    getCategoriesBaseQuery --> category_table
    getCollectionsBaseQuery --> collection_table
    getProductsByCategoryBaseQuery --> product_table
    getProductsByCollectionBaseQuery --> product_collection_table
    
    addProductToCategory --> product_table
    removeProductFromCategory --> product_table
    addProductToCollection --> product_collection_table
    removeProductFromCollection --> product_collection_table
```

**Sources:** [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:1-227](), [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.resolvers.js:1-80](), [packages/evershop/src/modules/catalog/services/registerDefaultCategoryCollectionFilters.js:1-100](), [packages/evershop/src/modules/catalog/services/registerDefaultCollectionCollectionFilters.js:1-63]()

## Core Entities

The Catalog Module manages four primary entity types:

| Entity | Description | Database Table | Key Attributes |
|--------|-------------|---------------|----------------|
| **Category** | Hierarchical product organization | `category`, `category_description` | `category_id`, `parent_id`, `name`, `status`, `include_in_nav` |
| **Product** | Individual items for sale | `product`, `product_description` | `product_id`, `category_id`, `variant_group_id`, `price`, `status` |
| **Collection** | Flexible product groupings | `collection`, `product_collection` | `collection_id`, `code`, `name`, many-to-many with products |
| **Attribute** | Product characteristics | `attribute`, `attribute_group` | `attribute_id`, `attribute_code`, `type`, `is_filterable` |

**Sources:** [packages/evershop/src/modules/catalog/graphql/types/Category/Category.graphql:1-110](), [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.graphql:1-31]()

## Collection Pattern Architecture

The module uses a `Collection` pattern for querying and filtering entities. Each collection class wraps a base query and applies filters dynamically.

```mermaid
graph LR
    subgraph "Collection Interface"
        init["init(filters)"]
        items["items()"]
        total["total()"]
        currentFilters["currentFilters()"]
    end
    
    subgraph "CategoryCollection Implementation"
        CategoryCollection_init["init() - applies category filters"]
        CategoryCollection_items["items() - executes query with pool"]
        CategoryCollection_total["total() - clones query for count"]
        baseQuery["baseQuery from getCategoriesBaseQuery()"]
    end
    
    subgraph "Filter Processing"
        defaultFilters["Default Filters Array"]
        filterRegistry["getValue('categoryCollectionFilters')"]
        OPERATION_MAP["OPERATION_MAP - maps filter ops to SQL"]
    end
    
    subgraph "Filter Types"
        nameFilter["name filter - LIKE operation"]
        statusFilter["status filter - EQ operation"]
        parentFilter["parent filter - EQ or IS NULL"]
        obFilter["ob filter - ORDER BY"]
    end
    
    init --> CategoryCollection_init
    items --> CategoryCollection_items
    total --> CategoryCollection_total
    
    CategoryCollection_init --> filterRegistry
    filterRegistry --> defaultFilters
    defaultFilters --> nameFilter
    defaultFilters --> statusFilter
    defaultFilters --> parentFilter
    defaultFilters --> obFilter
    
    nameFilter --> OPERATION_MAP
    statusFilter --> OPERATION_MAP
    obFilter --> baseQuery
    
    CategoryCollection_items --> baseQuery
    CategoryCollection_total --> baseQuery
```

**Sources:** [packages/evershop/src/modules/catalog/services/AttributeGroupCollection.js:1-94](), [packages/evershop/src/modules/catalog/services/registerDefaultCategoryCollectionFilters.js:1-100]()

### Filter Operations

All collection classes support a standard set of filter operations defined in `OPERATION_MAP`:

| Operation | SQL Operator | Description |
|-----------|--------------|-------------|
| `eq` | `=` | Equals |
| `neq` | `<>` | Not equals |
| `gt` | `>` | Greater than |
| `gteq` | `>=` | Greater than or equal |
| `lt` | `<` | Less than |
| `lteq` | `<=` | Less than or equal |
| `like` | `ILIKE` | Case-insensitive pattern match |
| `nlike` | `NOT ILIKE` | Case-insensitive negative match |
| `in` | `IN` | Value in list |
| `nin` | `NOT IN` | Value not in list |

**Sources:** [packages/evershop/src/lib/util/filterOperationMap.ts:1-26]()

## GraphQL API Structure

The Catalog Module exposes GraphQL queries and types for accessing catalog data.

### Category GraphQL Schema

The `Category` type provides hierarchical category data with lazy-loaded relationships:

```mermaid
graph TB
    Category["Category Type"]
    CategoryFields["categoryId, uuid, name<br/>status, includeInNav<br/>description, urlKey<br/>metaTitle, metaDescription"]
    
    products["products(filters): ProductCollection"]
    children["children: [Category]"]
    parent["parent: Category"]
    path["path: [Category]"]
    url["url: String"]
    availableAttributes["availableAttributes: [FilterAttribute]"]
    priceRange["priceRange: PriceRange"]
    image["image: CategoryImage"]
    
    Query_category["category(id: Int)"]
    Query_currentCategory["currentCategory"]
    Query_categories["categories(filters: [FilterInput])"]
    
    Category --> CategoryFields
    Category --> products
    Category --> children
    Category --> parent
    Category --> path
    Category --> url
    Category --> availableAttributes
    Category --> priceRange
    Category --> image
    
    Query_category --> Category
    Query_currentCategory --> Category
    Query_categories --> CategoryCollection["CategoryCollection"]
    
    CategoryCollection --> Category
```

**Sources:** [packages/evershop/src/modules/catalog/graphql/types/Category/Category.graphql:1-110]()

### Category Resolvers Implementation

The category resolvers implement lazy loading and recursive queries:

**Key Resolver Functions:**

1. **`category(id)`** - Loads single category by ID using `getCategoriesBaseQuery()` [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:15-20]()

2. **`currentCategory`** - Returns category for current route if `routeId === 'categoryView'`, merges URL filters with GraphQL filters [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:21-49]()

3. **`categories(filters)`** - Returns `CategoryCollection` with pagination and filtering [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:50-55]()

4. **`Category.products`** - Resolves products for a category using `getProductsByCategoryBaseQuery()` and `ProductCollection` [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:58-70]()

5. **`Category.path`** - Uses recursive CTE query to build category path from root to current [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:134-164]()

6. **`Category.url`** - Resolves SEO-friendly URL from `url_rewrite` table [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:91-103]()

**Sources:** [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:1-227]()

## Collection System

Collections provide flexible product grouping independent of category hierarchy. A product can belong to multiple collections through a many-to-many relationship.

### Collection GraphQL Schema

```mermaid
graph TB
    Collection["Collection Type"]
    CollectionFields["collectionId, uuid<br/>name, code<br/>description"]
    
    products["products(filters): ProductCollection"]
    
    Query_collection["collection(code: String)"]
    Query_collections["collections(filters: [FilterInput])"]
    
    Collection --> CollectionFields
    Collection --> products
    
    Query_collection --> Collection
    Query_collections --> CollectionCollection["CollectionCollection"]
    
    CollectionCollection --> Collection
    
    Product_collections["Product.collections: [Collection]"]
    Product_collections --> Collection
```

**Sources:** [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.graphql:1-31]()

### Collection Resolvers

**Key Resolver Functions:**

1. **`collection(code)`** - Loads collection by unique code [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.resolvers.js:11-16]()

2. **`collections(filters)`** - Returns `CollectionCollection` with filtering [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.resolvers.js:17-22]()

3. **`Collection.products`** - Resolves products using `getProductsByCollectionBaseQuery()` [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.resolvers.js:25-30]()

4. **`Product.collections`** - Reverse relationship, loads all collections for a product [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.resolvers.js:66-78]()

**Sources:** [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.resolvers.js:1-80]()

## Product-Category Relationship Management

The module provides REST APIs for managing product assignments to categories and collections.

### Category Assignment REST APIs

```mermaid
sequenceDiagram
    participant Admin
    participant POST_API["POST /categories/:category_id/products"]
    participant DELETE_API["DELETE /categories/:category_id/products/:product_id"]
    participant updateProduct["updateProduct()"]
    participant product_table["product table"]
    
    Admin->>POST_API: Add product to category<br/>{product_id: uuid}
    POST_API->>product_table: Validate category exists
    POST_API->>product_table: Validate product exists
    POST_API->>updateProduct: updateProduct(product_id, {category_id})
    updateProduct->>product_table: UPDATE product SET category_id
    POST_API-->>Admin: {success: true, data}
    
    Admin->>DELETE_API: Remove product from category
    DELETE_API->>product_table: Validate category & product
    DELETE_API->>updateProduct: updateProduct(product_id, {category_id: null})
    updateProduct->>product_table: UPDATE product SET category_id = NULL
    DELETE_API-->>Admin: {success: true, data}
```

**API Endpoints:**

1. **`POST /categories/:category_id/products`** - Assigns product to category by updating `product.category_id` [packages/evershop/src/modules/catalog/api/addProductToCategory/addProducts.js:1-80]()

2. **`DELETE /categories/:category_id/products/:product_id`** - Removes assignment by setting `product.category_id = NULL` [packages/evershop/src/modules/catalog/api/removeProductFromCategory/removeProducts.js:1-59]()

**Sources:** [packages/evershop/src/modules/catalog/api/addProductToCategory/route.json:1-6](), [packages/evershop/src/modules/catalog/api/removeProductFromCategory/route.json:1-6]()

### Collection Assignment REST APIs

```mermaid
sequenceDiagram
    participant Admin
    participant POST_API["POST /collections/:collection_id/products"]
    participant DELETE_API["DELETE /collections/:collection_id/products/:product_id"]
    participant product_collection["product_collection table"]
    participant product_table["product table"]
    
    Admin->>POST_API: Add product to collection<br/>{product_id: uuid}
    POST_API->>product_table: Check if product has variant_group_id
    
    alt Has variant group
        POST_API->>product_table: SELECT all variants
        loop For each variant
            POST_API->>product_collection: INSERT product_collection
        end
    else Single product
        POST_API->>product_collection: INSERT product_collection
    end
    
    POST_API-->>Admin: {success: true}
    
    Admin->>DELETE_API: Remove product from collection
    DELETE_API->>product_table: Check variant_group_id
    
    alt Has variant group
        DELETE_API->>product_collection: DELETE all variants from collection
    else Single product
        DELETE_API->>product_collection: DELETE single product
    end
    
    DELETE_API-->>Admin: {success: true}
```

**Key Implementation Details:**

1. **Variant Group Handling** - When adding/removing a product with `variant_group_id`, the API automatically includes all variant products in the operation [packages/evershop/src/modules/catalog/api/addProductToCollection/addProducts.js:48-67]()

2. **insertOnUpdate Strategy** - Uses `insertOnUpdate('product_collection', ['collection_id', 'product_id'])` to handle duplicate inserts gracefully [packages/evershop/src/modules/catalog/api/addProductToCollection/addProducts.js:70-78]()

3. **Transaction Management** - Collection operations use `startTransaction()`, `commit()`, and `rollback()` for atomicity [packages/evershop/src/modules/catalog/api/addProductToCollection/addProducts.js:20-91]()

**Sources:** [packages/evershop/src/modules/catalog/api/addProductToCollection/addProducts.js:1-100](), [packages/evershop/src/modules/catalog/api/removeProductFromCollection/removeProducts.js:1-86]()

## Attribute System

Product attributes define filterable and searchable product characteristics. Attributes are organized into attribute groups.

### AttributeGroupCollection

The `AttributeGroupCollection` class follows the same collection pattern:

**Filter Support:**

| Filter Key | Operations | Purpose |
|------------|-----------|---------|
| `name` | `eq`, `like`, `nlike` | Filter by attribute group name |
| `ob` | `eq` | Order by `name` field |

**Methods:**

- `init(filters)` - Applies filters to base query [packages/evershop/src/modules/catalog/services/AttributeGroupCollection.js:11-77]()
- `items()` - Returns camelCased attribute group rows [packages/evershop/src/modules/catalog/services/AttributeGroupCollection.js:79-82]()
- `total()` - Returns count from cloned query [packages/evershop/src/modules/catalog/services/AttributeGroupCollection.js:84-88]()

**Sources:** [packages/evershop/src/modules/catalog/services/AttributeGroupCollection.js:1-94]()

### Attribute Collection Filters

The attribute collection supports extensive filtering:

| Filter Key | Operations | Description |
|------------|-----------|-------------|
| `name` | `like`, `nlike` | Filter by attribute name |
| `code` | `eq`, `like`, `nlike`, `in` | Filter by attribute code |
| `group` | `in`, `eq` | Filter by attribute group (joins `attribute_group_link`) |
| `type` | `eq`, `neq` | Filter by attribute type |
| `is_required` | `eq` | Filter required attributes |
| `is_filterable` | `eq` | Filter attributes usable in product filtering |
| `ob` | `eq` | Sort by `name`, `type`, `is_required`, or `is_filterable` |

**Sources:** [packages/evershop/src/modules/catalog/services/registerDefaultAttributeCollectionFilters.js:1-148]()

## Category Collection Filters

Categories support hierarchical filtering and sorting:

### Filter Implementation

```mermaid
graph TB
    CategoryCollection["CategoryCollection.init(filters)"]
    
    filterRegistry["getValue('categoryCollectionFilters')"]
    defaultFilters["registerDefaultCategoryCollectionFilters()"]
    
    nameFilter["name filter<br/>LIKE on category_description.name"]
    statusFilter["status filter<br/>EQ on category.status"]
    includeInNavFilter["include_in_nav filter<br/>EQ on category.include_in_nav"]
    parentFilter["parent filter<br/>EQ on parent_id or IS NULL"]
    obFilter["ob filter<br/>ORDER BY with custom sort registry"]
    
    categorySortBy["categoryCollectionSortBy registry<br/>- name<br/>- include_in_nav<br/>- status"]
    
    baseQuery["baseQuery.andWhere()"]
    
    CategoryCollection --> filterRegistry
    filterRegistry --> defaultFilters
    
    defaultFilters --> nameFilter
    defaultFilters --> statusFilter
    defaultFilters --> includeInNavFilter
    defaultFilters --> parentFilter
    defaultFilters --> obFilter
    
    obFilter --> categorySortBy
    
    nameFilter --> baseQuery
    statusFilter --> baseQuery
    includeInNavFilter --> baseQuery
    parentFilter --> baseQuery
    categorySortBy --> baseQuery
```

**Filter Details:**

1. **Name Filter** - Pattern match on `category_description.name` with `LIKE` [packages/evershop/src/modules/catalog/services/registerDefaultCategoryCollectionFilters.js:9-22]()

2. **Status Filter** - Exact match for active/inactive categories [packages/evershop/src/modules/catalog/services/registerDefaultCategoryCollectionFilters.js:24-35]()

3. **Parent Filter** - Filters by parent category ID or `IS NULL` for root categories [packages/evershop/src/modules/catalog/services/registerDefaultCategoryCollectionFilters.js:52-67]()

4. **Order By Filter** - Uses extensible `categoryCollectionSortBy` registry allowing custom sort options [packages/evershop/src/modules/catalog/services/registerDefaultCategoryCollectionFilters.js:69-95]()

**Sources:** [packages/evershop/src/modules/catalog/services/registerDefaultCategoryCollectionFilters.js:1-100]()

## Collection Collection Filters

Product collections support simpler filtering than categories:

| Filter Key | Operations | Description |
|------------|-----------|-------------|
| `name` | `like` | Pattern match on collection name |
| `code` | `like`, `eq` | Filter by unique collection code |
| `ob` | `eq` | Sort by `name` or `code` |

**Default Sort Behavior:** If no valid `ob` value provided, defaults to `ORDER BY collection.collection_id DESC` [packages/evershop/src/modules/catalog/services/registerDefaultCollectionCollectionFilters.js:56-57]()

**Sources:** [packages/evershop/src/modules/catalog/services/registerDefaultCollectionCollectionFilters.js:1-63]()

## Admin UI Integration

The Catalog Module provides admin grid components for managing collections:

### CollectionGrid Component

The `CollectionGrid` component demonstrates the integration pattern:

**Features:**

1. **GraphQL Query** - Fetches collection data with filters from URL [packages/evershop/src/modules/catalog/pages/admin/collectionGrid/Grid.jsx:310-335]()

2. **Filter UI** - Provides search input that sets URL parameters `name[operation]=like` and `name[value]` [packages/evershop/src/modules/catalog/pages/admin/collectionGrid/Grid.jsx:111-134]()

3. **Pagination** - Uses `Pagination` component with `total`, `limit`, and `page` from `currentFilters` [packages/evershop/src/modules/catalog/pages/admin/collectionGrid/Grid.jsx:95-103]()

4. **Bulk Actions** - Supports multi-select with delete action using REST API [packages/evershop/src/modules/catalog/pages/admin/collectionGrid/Grid.jsx:14-81]()

5. **Area Component Pattern** - Uses `Area` for extensible headers and rows [packages/evershop/src/modules/catalog/pages/admin/collectionGrid/Grid.jsx:166-208]()

**Sources:** [packages/evershop/src/modules/catalog/pages/admin/collectionGrid/Grid.jsx:1-335]()

## Extension Points

The Catalog Module provides several extension points through the registry system:

### Collection Filter Extension

Extensions can register custom filters by adding to filter registries:

- `categoryCollectionFilters` - Add custom category filters
- `collectionCollectionFilters` - Add custom collection filters  
- `attributeCollectionFilters` - Add custom attribute filters

### Sort Order Extension

Custom sort options via registries:

- `categoryCollectionSortBy` - Custom category sorting logic
- `collectionCollectionSortBy` - Custom collection sorting logic
- `attributeCollectionSortBy` - Custom attribute sorting logic

### Base Query Customization

Extensions can modify base queries through processor pattern before collection initialization, allowing joins, custom fields, or additional filters.

**Sources:** [packages/evershop/src/modules/catalog/services/registerDefaultCategoryCollectionFilters.js:72-82](), [packages/evershop/src/modules/catalog/services/AttributeGroupCollection.js:50-53]()

---

# Page: Products and Categories

# Products and Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/evershop/src/modules/catalog/api/addProductToCategory/[context]bodyParser[auth].js](packages/evershop/src/modules/catalog/api/addProductToCategory/[context]bodyParser[auth].js)
- [packages/evershop/src/modules/catalog/api/addProductToCategory/addProducts.js](packages/evershop/src/modules/catalog/api/addProductToCategory/addProducts.js)
- [packages/evershop/src/modules/catalog/api/addProductToCategory/payloadSchema.json](packages/evershop/src/modules/catalog/api/addProductToCategory/payloadSchema.json)
- [packages/evershop/src/modules/catalog/api/addProductToCategory/route.json](packages/evershop/src/modules/catalog/api/addProductToCategory/route.json)
- [packages/evershop/src/modules/catalog/api/addProductToCollection/addProducts.js](packages/evershop/src/modules/catalog/api/addProductToCollection/addProducts.js)
- [packages/evershop/src/modules/catalog/api/removeProductFromCategory/[context]bodyParser[auth].js](packages/evershop/src/modules/catalog/api/removeProductFromCategory/[context]bodyParser[auth].js)
- [packages/evershop/src/modules/catalog/api/removeProductFromCategory/removeProducts.js](packages/evershop/src/modules/catalog/api/removeProductFromCategory/removeProducts.js)
- [packages/evershop/src/modules/catalog/api/removeProductFromCategory/route.json](packages/evershop/src/modules/catalog/api/removeProductFromCategory/route.json)
- [packages/evershop/src/modules/catalog/api/removeProductFromCollection/removeProducts.js](packages/evershop/src/modules/catalog/api/removeProductFromCollection/removeProducts.js)
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.graphql](packages/evershop/src/modules/catalog/graphql/types/Category/Category.graphql)
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js](packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js)
- [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.graphql](packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.graphql)
- [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.resolvers.js](packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.resolvers.js)
- [packages/evershop/src/modules/catalog/pages/admin/collectionGrid/Grid.jsx](packages/evershop/src/modules/catalog/pages/admin/collectionGrid/Grid.jsx)

</details>



## Overview

Products and categories form the core data models of the EverShop catalog system. Products represent items available for purchase, while categories organize products into a hierarchical structure for navigation and filtering. This document details the data models, database relationships, and hierarchical category structure that power the catalog module.

## Product Data Model

Products in EverShop are stored in the `product` table with the following key fields:

| Field | Type | Description |
|-------|------|-------------|
| `product_id` | Integer | Primary key |
| `uuid` | String | Unique identifier for API operations |
| `type` | String | Product type (simple, configurable) |
| `variant_group_id` | Integer | Links product variants together |
| `visibility` | Integer | Product visibility status |
| `group_id` | Integer | Attribute group ID |
| `sku` | String | Stock Keeping Unit |
| `price` | Decimal | Product price |
| `weight` | Decimal | Product weight |
| `status` | Integer | Product status (enabled/disabled) |
| `category_id` | Integer | Foreign key to category table |
| `tax_class` | Integer | Tax class for calculations |

The product model uses a UUID for external references and integrations, while the integer `product_id` serves as the internal primary key.

```mermaid
erDiagram
    product {
        int product_id PK
        string uuid UK
        string type
        int variant_group_id FK
        int visibility
        int group_id FK
        string sku
        decimal price
        decimal weight
        int status
        int category_id FK
        int tax_class
    }
    
    product_description {
        int product_description_id PK
        int product_description_product_id FK
        string name
        text description
        string short_description
        string url_key
        string meta_title
        text meta_description
        text meta_keywords
    }
    
    category {
        int category_id PK
        string uuid UK
        int parent_id FK
        int include_in_nav
        int position
        int status
        int show_products
    }
    
    product ||--o| category : "belongs to"
    product ||--|| product_description : "has"
```

Sources:
- [packages/evershop/src/modules/catalog/api/addProductToCategory/addProducts.js:28-39]()
- [packages/evershop/src/modules/catalog/api/removeProductFromCategory/removeProducts.js:28-39]()
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:215-224]()

## Category Data Model

Categories provide hierarchical organization for products. The `category` table structure:

| Field | Type | Description |
|-------|------|-------------|
| `category_id` | Integer | Primary key |
| `uuid` | String | Unique identifier for URL operations |
| `parent_id` | Integer | Foreign key to parent category (self-referencing) |
| `include_in_nav` | Integer | Whether to show in navigation |
| `position` | Integer | Sort order within parent |
| `status` | Integer | Category status (enabled/disabled) |
| `show_products` | Integer | Whether to display products on category page |

Category descriptions are stored separately in the `category_description` table:

| Field | Type | Description |
|-------|------|-------------|
| `category_description_category_id` | Integer | Foreign key to category |
| `name` | String | Category name |
| `description` | JSON | Rich content description |
| `short_description` | String | Brief description |
| `url_key` | String | URL path segment |
| `meta_title` | String | SEO title |
| `meta_description` | Text | SEO description |
| `meta_keywords` | Text | SEO keywords |

```mermaid
erDiagram
    category {
        int category_id PK
        string uuid UK
        int parent_id FK
        int include_in_nav
        int position
        int status
        int show_products
    }
    
    category_description {
        int category_description_id PK
        int category_description_category_id FK
        string name
        json description
        string short_description
        string url_key
        string meta_title
        text meta_description
        text meta_keywords
    }
    
    url_rewrite {
        string entity_uuid FK
        string entity_type
        string request_path
    }
    
    category ||--|| category_description : "has"
    category ||--o| category : "parent_id"
    category ||--o{ url_rewrite : "has"
```

Sources:
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:15-19]()
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:116-133]()
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:91-103]()

## Hierarchical Category Structure

Categories form a tree structure using the self-referencing `parent_id` field. The system supports unlimited nesting depth.

### Category Tree Navigation

The `path` resolver in the GraphQL API computes the full path from root to a given category using a recursive Common Table Expression (CTE):

```mermaid
graph TD
    Root1["Root Category 1<br>parent_id: NULL"] --> Child1A["Child 1A<br>parent_id: Root1"]
    Root1 --> Child1B["Child 1B<br>parent_id: Root1"]
    Child1A --> GrandChild1A1["GrandChild 1A1<br>parent_id: Child1A"]
    Child1A --> GrandChild1A2["GrandChild 1A2<br>parent_id: Child1A"]
    Child1B --> GrandChild1B1["GrandChild 1B1<br>parent_id: Child1B"]
    
    Root2["Root Category 2<br>parent_id: NULL"] --> Child2A["Child 2A<br>parent_id: Root2"]
```

The `getCategoriesBaseQuery()` function constructs the base query for category retrieval:

```mermaid
flowchart LR
    getCategoriesBaseQuery["getCategoriesBaseQuery()"] --> query["select()<br>.from('category')"]
    query --> join1[".leftJoin('category_description')"]
    join1 --> where["WHERE conditions"]
    where --> result["CategoryCollection"]
```

Category relationships are resolved through several GraphQL resolvers:

| Resolver | Purpose | Implementation |
|----------|---------|----------------|
| `children` | Returns direct child categories | Queries where `parent_id` = current category ID |
| `parent` | Returns parent category | Queries by `parent_id` field |
| `path` | Returns full path from root | Uses recursive CTE to traverse hierarchy |
| `hasChildren` | Checks if category has children | Count query on child categories |

Sources:
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:134-164]()
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:115-120]()
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:121-133]()
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:165-179]()

## Product-Category Relationships

### One-to-One Relationship

Products have a **one-to-one** relationship with categories through the `category_id` foreign key in the `product` table. Each product can belong to only one primary category.

```mermaid
erDiagram
    product ||--o| category : "category_id"
    
    product {
        int product_id PK
        int category_id FK
    }
    
    category {
        int category_id PK
    }
```

### Assignment and Removal APIs

The catalog module provides REST APIs for managing product-category assignments:

**Add Product to Category:**
- Endpoint: `POST /categories/:category_id/products`
- Validates category and product existence
- Updates the product's `category_id` field
- Implementation: [packages/evershop/src/modules/catalog/api/addProductToCategory/addProducts.js:11-79]()

**Remove Product from Category:**
- Endpoint: `DELETE /categories/:category_id/products/:product_id`
- Sets product's `category_id` to `null`
- Implementation: [packages/evershop/src/modules/catalog/api/removeProductFromCategory/removeProducts.js:10-58]()

Both operations use the `updateProduct` service function to modify the product record.

```mermaid
sequenceDiagram
    participant API as REST API
    participant Service as updateProduct
    participant DB as PostgreSQL
    
    API->>DB: SELECT category WHERE uuid = :id
    API->>DB: SELECT product WHERE uuid = :id
    API->>Service: updateProduct(product_id, {category_id})
    Service->>DB: UPDATE product SET category_id
    DB->>Service: Confirm update
    Service->>API: Return success
```

Sources:
- [packages/evershop/src/modules/catalog/api/addProductToCategory/route.json:1-5]()
- [packages/evershop/src/modules/catalog/api/removeProductFromCategory/route.json:1-5]()
- [packages/evershop/src/modules/catalog/api/addProductToCategory/addProducts.js:11-79]()
- [packages/evershop/src/modules/catalog/api/removeProductFromCategory/removeProducts.js:10-58]()

## Collections

Collections provide an alternative organizational structure for products, implementing a **many-to-many** relationship through the `product_collection` junction table.

```mermaid
erDiagram
    product }o--o{ collection : "product_collection"
    
    product {
        int product_id PK
    }
    
    collection {
        int collection_id PK
        string uuid UK
        string name
        string code UK
        json description
    }
    
    product_collection {
        int collection_id FK
        int product_id FK
    }
```

### Collection Data Model

Collections are stored in the `collection` table:

| Field | Type | Description |
|-------|------|-------------|
| `collection_id` | Integer | Primary key |
| `uuid` | String | Unique identifier |
| `name` | String | Collection name |
| `code` | String | Unique code for programmatic access |
| `description` | JSON | Rich content description |

The `code` field allows collections to be referenced programmatically, making them useful for features like "Featured Products" or "New Arrivals".

Sources:
- [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.graphql:1-31]()
- [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.resolvers.js:10-16]()

## Product-Collection Relationships

### Many-to-Many Assignment

Products can belong to multiple collections simultaneously through the `product_collection` junction table. This relationship has special handling for variant products:

**Variant Group Behavior:**
When a product with a `variant_group_id` is added to or removed from a collection, all products in that variant group are automatically included or excluded.

```mermaid
flowchart TD
    P1["Product 1<br>variant_group_id: 100"] --> VG["Variant Group 100"]
    P2["Product 2<br>variant_group_id: 100"] --> VG
    P3["Product 3<br>variant_group_id: 100"] --> VG
    
    Action["Add Product 1<br>to Collection A"] --> Check{Has variant_group_id?}
    Check -->|Yes| AllVariants["Add all products<br>with variant_group_id = 100"]
    Check -->|No| SingleProduct["Add only Product 1"]
    
    AllVariants --> C1["Collection A"]
    SingleProduct --> C1
```

### Collection Assignment APIs

**Add Product to Collection:**
- Endpoint: `POST /collections/:collection_id/products`
- Uses `insertOnUpdate` to handle duplicate entries
- Auto-assigns all variants if product is part of variant group
- Implementation: [packages/evershop/src/modules/catalog/api/addProductToCollection/addProducts.js:16-99]()

**Remove Product from Collection:**
- Endpoint: `DELETE /collections/:collection_id/products/:product_id`
- Removes all variants if product is part of variant group
- Uses `del()` query builder method
- Implementation: [packages/evershop/src/modules/catalog/api/removeProductFromCollection/removeProducts.js:15-85]()

```mermaid
sequenceDiagram
    participant API as REST API
    participant DB as PostgreSQL
    
    API->>DB: SELECT collection WHERE uuid
    API->>DB: SELECT product WHERE uuid
    alt Product has variant_group_id
        API->>DB: SELECT all variants
        loop Each variant
            API->>DB: INSERT INTO product_collection
        end
    else Simple product
        API->>DB: INSERT INTO product_collection
    end
    API->>DB: COMMIT
```

Sources:
- [packages/evershop/src/modules/catalog/api/addProductToCollection/addProducts.js:48-79]()
- [packages/evershop/src/modules/catalog/api/removeProductFromCollection/removeProducts.js:48-67]()

## GraphQL API

### Category Queries

The GraphQL API exposes category data through several query types:

**Single Category Query:**
```graphql
query {
  category(id: Int) {
    categoryId
    uuid
    name
    status
    products(filters: [FilterInput]) { ... }
    children
    parent
    path
    url
    availableAttributes
    priceRange
    hasChildren
  }
}
```

**Current Category Query:**
Returns the category being viewed on the storefront, only available on `categoryView` route:

```graphql
query {
  currentCategory {
    categoryId
    name
    products(filters: [FilterInput]) { ... }
  }
}
```

**Category Collection Query:**
Returns a paginated collection of categories with filtering:

```graphql
query {
  categories(filters: [FilterInput]) {
    items { ... }
    currentPage
    total
    currentFilters
  }
}
```

Sources:
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.graphql:105-109]()
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:14-56]()

### Product-Category Resolvers

The `Product` type is extended with a `category` field that resolves the product's primary category:

```mermaid
flowchart LR
    Product["Product GraphQL Type"] --> category["category field"]
    category --> resolver["Category.resolvers.js<br>Product.category"]
    resolver --> query["getCategoriesBaseQuery()"]
    query --> db[(PostgreSQL)]
    db --> result["Category object"]
```

Sources:
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:214-225]()
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.graphql:101-103]()

### Collection Queries

Collections are queried through similar patterns:

```graphql
query {
  collection(code: String) {
    collectionId
    uuid
    name
    description
    code
    products(filters: [FilterInput]) { ... }
  }
}

query {
  collections(filters: [FilterInput]) {
    items { ... }
    currentPage
    total
  }
}
```

The `Product` type includes a `collections` field that returns all collections containing the product:

```graphql
extend type Product {
  collections: [Collection]
}
```

This resolver performs a join on the `product_collection` table to fetch all associated collections.

Sources:
- [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.graphql:27-30]()
- [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.graphql:23-25]()
- [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.resolvers.js:65-78]()

## Data Flow in Product Management

The product management interface uses GraphQL for data retrieval and mutations. Here's how data flows through the system:

```mermaid
sequenceDiagram
    participant A as Admin User
    participant UI as Product Form
    participant GQL as GraphQL Layer
    participant DB as PostgreSQL Database
    
    A->>UI: Navigate to Product Edit
    UI->>GQL: Query Product Data
    GQL->>DB: Execute Query
    DB->>GQL: Return Product Data
    GQL->>UI: Populate Form
    A->>UI: Edit Product Fields
    A->>UI: Submit Form
    UI->>GQL: Execute Mutation
    GQL->>DB: Update Product Data
    DB->>GQL: Confirm Update
    GQL->>UI: Show Success Message
```

Sources:
- [packages/evershop/src/modules/catalog/pages/admin/productEdit+productNew/General.jsx:381-421]()
- [packages/evershop/src/modules/catalog/pages/admin/productEdit+productNew/Attributes.jsx:256-292]()

## Form Components and Architecture

The product form uses several reusable components:

1. **Field Component**:
   - Generic form field with validation
   - Supports various input types
   - Handles error states and messages

2. **Card Component**:
   - Visual container for form sections
   - Supports titles and sessions

3. **Area Component**:
   - Extensible layout component
   - Allows for dynamic addition of form fields through plugins

```mermaid
classDiagram
    class Area {
        +id: String
        +coreComponents: Array
    }
    
    class Card {
        +title: String
        +subdued: Boolean
    }
    
    class CardSession {
        +title: String
        +subdued: Boolean
    }
    
    class Field {
        +id: String
        +name: String
        +label: String
        +value: Any
        +type: String
        +validationRules: Array
        +options: Array
    }
    
    Card --> CardSession: contains
    Area --> Field: can contain
    Area --> Card: can contain
```

Sources:
- [packages/evershop/src/modules/catalog/pages/admin/productEdit+productNew/General.jsx:235-314]()

## Implementation Details

The product management interface is implemented using React components with GraphQL for data fetching. Key implementation features include:

1. **GraphQL Queries**:
   - Each component defines its own GraphQL query for data fetching
   - Queries are co-located with their respective components

2. **Layout Configuration**:
   - Components specify their position in the layout using `layout` export
   - The `areaId` determines which section the component appears in
   - The `sortOrder` determines the order within that section

3. **Form Validation**:
   - Individual fields specify validation rules
   - Client-side validation is performed before submission

Sources:
- [packages/evershop/src/modules/catalog/pages/admin/productEdit+productNew/General.jsx:376-421]()
- [packages/evershop/src/modules/catalog/pages/admin/productEdit+productNew/Attributes.jsx:251-292]()

## Conclusion

The Admin Product Management interface provides a comprehensive set of tools for creating and managing products in the EverShop platform. It integrates with other catalog components like categories, attributes, and collections to offer a complete product management solution.

The modular architecture allows for extensions and customizations while maintaining a coherent user experience. The use of modern technologies like React and GraphQL enables a responsive and efficient interface for administrators.

---

# Page: Catalog GraphQL API

# Catalog GraphQL API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/evershop/src/modules/catalog/api/addProductToCategory/[context]bodyParser[auth].js](packages/evershop/src/modules/catalog/api/addProductToCategory/[context]bodyParser[auth].js)
- [packages/evershop/src/modules/catalog/api/addProductToCategory/addProducts.js](packages/evershop/src/modules/catalog/api/addProductToCategory/addProducts.js)
- [packages/evershop/src/modules/catalog/api/addProductToCategory/payloadSchema.json](packages/evershop/src/modules/catalog/api/addProductToCategory/payloadSchema.json)
- [packages/evershop/src/modules/catalog/api/addProductToCategory/route.json](packages/evershop/src/modules/catalog/api/addProductToCategory/route.json)
- [packages/evershop/src/modules/catalog/api/addProductToCollection/addProducts.js](packages/evershop/src/modules/catalog/api/addProductToCollection/addProducts.js)
- [packages/evershop/src/modules/catalog/api/removeProductFromCategory/[context]bodyParser[auth].js](packages/evershop/src/modules/catalog/api/removeProductFromCategory/[context]bodyParser[auth].js)
- [packages/evershop/src/modules/catalog/api/removeProductFromCategory/removeProducts.js](packages/evershop/src/modules/catalog/api/removeProductFromCategory/removeProducts.js)
- [packages/evershop/src/modules/catalog/api/removeProductFromCategory/route.json](packages/evershop/src/modules/catalog/api/removeProductFromCategory/route.json)
- [packages/evershop/src/modules/catalog/api/removeProductFromCollection/removeProducts.js](packages/evershop/src/modules/catalog/api/removeProductFromCollection/removeProducts.js)
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.graphql](packages/evershop/src/modules/catalog/graphql/types/Category/Category.graphql)
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js](packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js)
- [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.graphql](packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.graphql)
- [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.resolvers.js](packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.resolvers.js)
- [packages/evershop/src/modules/catalog/pages/admin/collectionGrid/Grid.jsx](packages/evershop/src/modules/catalog/pages/admin/collectionGrid/Grid.jsx)

</details>



The Catalog module exposes a GraphQL API for querying products, categories, and collections. The API is defined through `.graphql` schema files and implemented in resolver files located in [packages/evershop/src/modules/catalog/graphql/types]().

## Overview

The Catalog GraphQL API consists of three main entity types: `Product`, `Category`, and `Collection`. Each entity has corresponding Query resolvers for fetching data and Type resolvers for computing derived fields.

**API Architecture Diagram**

```mermaid
graph TB
    Client["GraphQL Client"]
    
    subgraph "Query Resolvers"
        CategoryQuery["Query.category<br/>Query.categories<br/>Query.currentCategory"]
        ProductQuery["Query.product<br/>Query.products"]
        CollectionQuery["Query.collection<br/>Query.collections"]
    end
    
    subgraph "Collection Classes"
        CategoryCollection["CategoryCollection"]
        ProductCollection["ProductCollection"]
        CollectionCollection["CollectionCollection"]
    end
    
    subgraph "Base Query Builders"
        GetCategoriesBaseQuery["getCategoriesBaseQuery()"]
        GetProductsBaseQuery["getProductsBaseQuery()"]
        GetCollectionsBaseQuery["getCollectionsBaseQuery()"]
        GetProductsByCategoryBaseQuery["getProductsByCategoryBaseQuery()"]
        GetProductsByCollectionBaseQuery["getProductsByCollectionBaseQuery()"]
    end
    
    Client --> CategoryQuery
    Client --> ProductQuery
    Client --> CollectionQuery
    
    CategoryQuery --> CategoryCollection
    ProductQuery --> ProductCollection
    CollectionQuery --> CollectionCollection
    
    CategoryCollection --> GetCategoriesBaseQuery
    ProductCollection --> GetProductsBaseQuery
    ProductCollection --> GetProductsByCategoryBaseQuery
    ProductCollection --> GetProductsByCollectionBaseQuery
    CollectionCollection --> GetCollectionsBaseQuery
    
    GetCategoriesBaseQuery --> DB[("PostgreSQL<br/>category table")]
    GetProductsBaseQuery --> DB2[("PostgreSQL<br/>product table")]
    GetCollectionsBaseQuery --> DB3[("PostgreSQL<br/>collection table")]
```

Sources:
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:14-55]()
- [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.resolvers.js:10-22]()
- [packages/evershop/src/modules/catalog/services/CategoryCollection.js]()
- [packages/evershop/src/modules/catalog/services/ProductCollection.js]()
- [packages/evershop/src/modules/catalog/services/CollectionCollection.js]()

## GraphQL Schema Definitions

The GraphQL schema is defined across three files:

| Schema File | Defines |
|-------------|---------|
| [Category.graphql]() | `Category` type, `CategoryCollection` type, `CategoryImage` type, `FilterInput` input, `FilterAttribute` type, `PriceRange` type |
| [Product.graphql]() | `Product` type, `ProductCollection` type (see page 4.1.1) |
| [Collection.graphql]() | `Collection` type, `CollectionCollection` type |

**Entity Relationships**

```mermaid
erDiagram
    Product }o--|| Category : "belongs to (category_id)"
    Product }o--o{ Collection : "product_collection join table"
    Category ||--o{ Category : "hierarchical (parent_id)"
    
    Product {
        int product_id PK
        int category_id FK
        string uuid
        string name
        string sku
    }
    
    Category {
        int category_id PK
        int parent_id FK
        string uuid
        string name
    }
    
    Collection {
        int collection_id PK
        string uuid
        string code
        string name
    }
    
    product_collection {
        int product_id FK
        int collection_id FK
    }
```

Sources:
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.graphql:1-109]()
- [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.graphql:1-31]()

## Category Type and Queries

### Category Schema

The `Category` type represents a product category with hierarchical structure support.

| Field | Type | Description |
|-------|------|-------------|
| `categoryId` | `Int!` | Primary key |
| `uuid` | `String!` | UUID identifier |
| `name` | `String!` | Category name |
| `status` | `Int!` | Status flag (0=disabled, 1=enabled) |
| `includeInNav` | `Int!` | Whether to include in navigation |
| `showProducts` | `Int!` | Whether to show products directly |
| `description` | `JSON` | Rich text description |
| `urlKey` | `String` | URL-friendly key |
| `metaTitle` | `String` | SEO meta title |
| `metaDescription` | `String` | SEO meta description |
| `metaKeywords` | `String` | SEO keywords |
| `image` | `CategoryImage` | Category image |
| `products(filters)` | `ProductCollection` | Products in category |
| `children` | `[Category]` | Immediate child categories |
| `parent` | `Category` | Parent category |
| `path` | `[Category]` | Full path from root to current |
| `url` | `String` | Resolved URL with rewrite |
| `availableAttributes` | `[FilterAttribute]` | Filterable attributes |
| `priceRange` | `PriceRange` | Min/max price range |
| `hasChildren` | `Boolean!` | Whether category has children |

Sources:
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.graphql:4-25]()

### Category Query Resolvers

The Category resolvers are defined in [Category.resolvers.js:14-55]().

**Query.category**

```javascript
category: async (_, { id }, { pool }) => {
  const query = getCategoriesBaseQuery();
  query.where('category.category_id', '=', id);
  const result = await query.load(pool);
  return result ? camelCase(result) : null;
}
```

Fetches a single category by `category_id`.

**Query.categories**

```javascript
categories: async (_, { filters = [] }, { user }) => {
  const query = getCategoriesBaseQuery();
  const root = new CategoryCollection(query);
  await root.init(filters, !!user);
  return root;
}
```

Returns a `CategoryCollection` with filtering and pagination support. Uses `CategoryCollection` class to handle filter application.

**Query.currentCategory**

```javascript
currentCategory: async (_, args, { currentUrl, currentRoute, pool }) => {
  if (currentRoute?.id !== 'categoryView') {
    return null;
  }
  const { params } = currentRoute;
  if (!params || !params.uuid) {
    return null;
  }
  const query = getCategoriesBaseQuery();
  query.where('uuid', '=', params.uuid);
  // ...
}
```

Returns the category being viewed on the current route. Only resolves when `currentRoute.id === 'categoryView'`. Extracts filters from URL query parameters via `buildFilterFromUrl()`.

Sources:
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:14-55]()
- [packages/evershop/src/modules/catalog/services/getCategoriesBaseQuery.js]()
- [packages/evershop/src/modules/catalog/services/CategoryCollection.js]()

### Category Type Resolvers

The `Category` type has multiple field resolvers defined in [Category.resolvers.js:57-213]().

**Category Field Resolver Flow**

```mermaid
graph TD
    CategoryType["Category Type"]
    
    ProductsResolver["products(filters)<br/>Line 58-69"]
    AvailableAttributesResolver["availableAttributes()<br/>Line 71-73"]
    PriceRangeResolver["priceRange()<br/>Line 75-89"]
    UrlResolver["url()<br/>Line 91-102"]
    ImageResolver["image()<br/>Line 104-113"]
    HasChildrenResolver["hasChildren()<br/>Line 115-119"]
    ChildrenResolver["children()<br/>Line 121-132"]
    PathResolver["path()<br/>Line 134-163"]
    ParentResolver["parent()<br/>Line 165-178"]
    DescriptionResolver["description()<br/>Line 180-211"]
    
    CategoryType --> ProductsResolver
    CategoryType --> AvailableAttributesResolver
    CategoryType --> PriceRangeResolver
    CategoryType --> UrlResolver
    CategoryType --> ImageResolver
    CategoryType --> HasChildrenResolver
    CategoryType --> ChildrenResolver
    CategoryType --> PathResolver
    CategoryType --> ParentResolver
    CategoryType --> DescriptionResolver
    
    ProductsResolver --> GetProductsByCategoryBaseQuery["getProductsByCategoryBaseQuery()"]
    ProductsResolver --> ProductCollection["ProductCollection.init()"]
    
    AvailableAttributesResolver --> GetFilterableAttributes["getFilterableAttributes()"]
    
    PriceRangeResolver --> MinMaxQuery["MIN/MAX price query"]
    
    UrlResolver --> UrlRewriteTable[("url_rewrite table")]
    
    PathResolver --> RecursiveCTE["Recursive CTE query"]
```

**Key Field Resolvers:**

| Field | Implementation | Description |
|-------|----------------|-------------|
| `products` | [Line 58-69]() | Calls `getProductsByCategoryBaseQuery()` and returns `ProductCollection` |
| `availableAttributes` | [Line 71-73]() | Calls `getFilterableAttributes(category.categoryId)` |
| `priceRange` | [Line 75-89]() | Executes MIN/MAX query on product prices, returns `{min, minText, max, maxText}` |
| `url` | [Line 91-102]() | Checks `url_rewrite` table for SEO-friendly URL, falls back to `buildUrl('categoryView')` |
| `image` | [Line 104-113]() | Returns `{alt, url}` object if image exists |
| `hasChildren` | [Line 115-119]() | Queries for categories where `parent_id = category.categoryId` |
| `children` | [Line 121-132]() | Returns array of child categories |
| `path` | [Line 134-163]() | Uses recursive CTE to build full category path from root to current |
| `parent` | [Line 165-178]() | Fetches parent category by `parentId` |
| `description` | [Line 180-211]() | Parses JSON description, converts legacy HTML to JSON format |

Sources:
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:57-213]()
- [packages/evershop/src/modules/catalog/services/getProductsByCategoryBaseQuery.js]()
- [packages/evershop/src/modules/catalog/services/getFilterableAttributes.js]()

## Collection Type and Queries

### Collection Schema

The `Collection` type represents a curated group of products.

| Field | Type | Description |
|-------|------|-------------|
| `collectionId` | `Int!` | Primary key |
| `uuid` | `String!` | UUID identifier |
| `name` | `String!` | Collection name |
| `description` | `JSON` | Rich text description |
| `code` | `String!` | Unique code identifier |
| `products(filters)` | `ProductCollection` | Products in collection |

Sources:
- [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.graphql:4-11]()

### Collection Query Resolvers

**Query.collection**

```javascript
collection: async (_, { code }, { pool }) => {
  const query = select().from('collection');
  query.where('code', '=', code);
  const result = await query.load(pool);
  return result ? camelCase(result) : null;
}
```

Fetches a single collection by its unique `code` field.

**Query.collections**

```javascript
collections: async (_, { filters = [] }) => {
  const query = getCollectionsBaseQuery();
  const root = new CollectionCollection(query);
  await root.init(filters);
  return root;
}
```

Returns a `CollectionCollection` with filtering and pagination.

Sources:
- [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.resolvers.js:10-22]()

### Collection Type Resolvers

**Collection.products**

```javascript
products: async (collection, { filters = [] }, { user }) => {
  const query = getProductsByCollectionBaseQuery(collection.collectionId);
  const root = new ProductCollection(query);
  await root.init(filters, !!user);
  return root;
}
```

Returns products belonging to the collection via the `product_collection` join table. Uses `getProductsByCollectionBaseQuery()` which joins `product`, `product_collection`, and `product_description` tables.

**Collection.description**

Parses JSON description or converts legacy HTML to JSON format (same logic as Category.description).

Sources:
- [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.resolvers.js:24-63]()
- [packages/evershop/src/modules/catalog/services/getProductsByCollectionBaseQuery.js]()

### Product.collections Resolver

The `Product` type is extended with a `collections` field:

```javascript
Product: {
  collections: async (product, _, { pool }) => {
    const query = getCollectionsBaseQuery();
    query
      .leftJoin('product_collection')
      .on('collection.collection_id', '=', 'product_collection.collection_id');
    query.where('product_id', '=', product.productId);
    return (await query.execute(pool)).map((row) => camelCase(row));
  }
}
```

Returns all collections that contain the product.

Sources:
- [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.resolvers.js:65-78]()

## Product Type Extension

The Catalog module extends the `Product` type with a `category` field resolver:

```javascript
Product: {
  category: async (product, _, { pool }) => {
    if (!product.categoryId) {
      return null;
    } else {
      const categoryQuery = getCategoriesBaseQuery();
      categoryQuery.where('category_id', '=', product.categoryId);
      const category = await categoryQuery.load(pool);
      return camelCase(category);
    }
  }
}
```

Returns the category that the product belongs to, or `null` if not assigned to a category.

Sources:
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:214-225]()

## Filtering System

All collection queries accept a `filters` parameter of type `[FilterInput]`:

```graphql
input FilterInput {
  key: String!
  operation: FilterOperation!
  value: ID
}

enum FilterOperation {
  eq
  neq
  gt
  gteq
  lt
  lteq
  like
  nlike
  in
  nin
}
```

### Filter Processing Flow

**Filter Application Architecture**

```mermaid
graph TB
    QueryWithFilters["GraphQL Query<br/>filters: [{key, operation, value}]"]
    
    CollectionClass["Collection Class<br/>(ProductCollection/<br/>CategoryCollection/<br/>CollectionCollection)"]
    
    InitMethod["init(filters, isAdmin)"]
    
    ApplyFilters["Apply each filter to<br/>base query"]
    
    ExecuteQuery["Execute query<br/>with WHERE clauses"]
    
    BuildResponse["Build response:<br/>{items, total, currentPage,<br/>currentFilters}"]
    
    QueryWithFilters --> CollectionClass
    CollectionClass --> InitMethod
    InitMethod --> ApplyFilters
    ApplyFilters --> ExecuteQuery
    ExecuteQuery --> BuildResponse
```

### Collection Class Pattern

Each collection type (`ProductCollection`, `CategoryCollection`, `CollectionCollection`) follows the same pattern:

1. Constructor receives a base query object
2. `init(filters, isAdmin)` method:
   - Applies each filter to the query
   - Handles pagination (`page`, `limit` filters)
   - Executes query to get total count
   - Executes query to get items
   - Returns collection object with `items`, `total`, `currentFilters`

**Example from CategoryCollection:**

```javascript
async init(filters, isAdmin = false) {
  // Apply filters to this.query
  filters.forEach(filter => {
    // Apply WHERE conditions based on filter.key and filter.operation
  });
  
  // Get total count
  const totalQuery = this.query.clone();
  this.total = await totalQuery.count();
  
  // Apply pagination and get items
  const items = await this.query.execute(pool);
  
  return {
    items: items.map(row => camelCase(row)),
    total: this.total,
    currentPage: this.page,
    currentFilters: this.currentFilters
  };
}
```

Sources:
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.graphql:36-64]()
- [packages/evershop/src/modules/catalog/services/CategoryCollection.js]()
- [packages/evershop/src/modules/catalog/services/ProductCollection.js]()
- [packages/evershop/src/modules/catalog/services/CollectionCollection.js]()

### FilterAttribute Type

Categories expose available filter attributes through the `availableAttributes` field:

```graphql
type FilterAttribute {
  attributeName: String!
  attributeCode: String!
  attributeId: Int!
  options: [FilterOption]
}

type FilterOption {
  optionId: Int!
  optionText: String!
}
```

This is resolved by `getFilterableAttributes(categoryId)` which queries product attributes that are marked as filterable for products in the category.

Sources:
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.graphql:74-82]()
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:71-73]()
- [packages/evershop/src/modules/catalog/services/getFilterableAttributes.js]()

### PriceRange Type

Categories provide price range information:

```graphql
type PriceRange {
  min: Float!
  minText: String!
  max: Float!
  maxText: String!
}
```

Resolved by executing a MIN/MAX aggregation query on product prices in the category.

Sources:
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.graphql:94-99]()
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:75-89]()

## Common Use Cases

### Retrieving Products for a Category

```graphql
query {
  category(id: 123) {
    name
    products(filters: [
      {key: "status", operation: "=", value: "1"}
    ]) {
      items {
        productId
        name
        price
        url
      }
      total
      currentPage
    }
  }
}
```

### Getting Product Details with Related Products

```graphql
query {
  product(id: 456) {
    name
    sku
    price
    description
    category {
      name
      url
      products(filters: [{key: "status", operation: "=", value: "1"}]) {
        items {
          productId
          name
        }
      }
    }
    collections {
      collectionId
      name
    }
  }
}
```

### Retrieving Collection Products

```graphql
query {
  collection(code: "new-arrivals") {
    name
    products(filters: [
      {key: "status", operation: "=", value: "1"},
      {key: "price", operation: "BETWEEN", value: ["10", "100"]}
    ]) {
      items {
        productId
        name
        price
      }
      total
    }
  }
}
```

## Integration with Frontend Components

The Catalog API is used by various frontend components to display product information. Key components include:

1. **Product Description**: Renders rich product descriptions using the Editor component
2. **Product Variants**: Allows selection of product variations (size, color, etc.)
3. **Product Options**: Provides custom product options (checkboxes, selects, etc.)

Sources:
- [packages/evershop/src/modules/catalog/pages/frontStore/productView/Description.jsx:1-43]()
- [packages/evershop/src/modules/catalog/pages/frontStore/productView/Variants.jsx:1-272]()
- [packages/evershop/src/modules/catalog/pages/frontStore/productView/Options.jsx:1-110]()

---

# Page: Checkout and Cart System

# Checkout and Cart System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/evershop/src/components/frontStore/Coupon.tsx](packages/evershop/src/components/frontStore/Coupon.tsx)
- [packages/evershop/src/components/frontStore/cart/AddToCart.tsx](packages/evershop/src/components/frontStore/cart/AddToCart.tsx)
- [packages/evershop/src/components/frontStore/cart/CartContext.tsx](packages/evershop/src/components/frontStore/cart/CartContext.tsx)
- [packages/evershop/src/components/frontStore/cart/ItemQuantity.tsx](packages/evershop/src/components/frontStore/cart/ItemQuantity.tsx)
- [packages/evershop/src/components/frontStore/cart/MiniCart.tsx](packages/evershop/src/components/frontStore/cart/MiniCart.tsx)
- [packages/evershop/src/components/frontStore/cart/ShoppingCartEmpty.tsx](packages/evershop/src/components/frontStore/cart/ShoppingCartEmpty.tsx)
- [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx](packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx)
- [packages/evershop/src/components/frontStore/checkout/payment/BillingAddress.tsx](packages/evershop/src/components/frontStore/checkout/payment/BillingAddress.tsx)
- [packages/evershop/src/components/frontStore/checkout/shipment/ShippingMethods.tsx](packages/evershop/src/components/frontStore/checkout/shipment/ShippingMethods.tsx)
- [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx](packages/evershop/src/components/frontStore/customer/CustomerContext.tsx)
- [packages/evershop/src/components/frontStore/customer/LoginForm.tsx](packages/evershop/src/components/frontStore/customer/LoginForm.tsx)
- [packages/evershop/src/components/frontStore/customer/RegistrationForm.tsx](packages/evershop/src/components/frontStore/customer/RegistrationForm.tsx)
- [packages/evershop/src/components/frontStore/customer/address/addressForm/AddressForm.tsx](packages/evershop/src/components/frontStore/customer/address/addressForm/AddressForm.tsx)
- [packages/evershop/src/components/frontStore/customer/address/addressForm/Index.tsx](packages/evershop/src/components/frontStore/customer/address/addressForm/Index.tsx)
- [packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx](packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx)
- [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.graphql](packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.graphql)
- [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.resolvers.ts](packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.resolvers.ts)
- [packages/evershop/src/modules/checkout/pages/frontStore/checkout/Checkout.tsx](packages/evershop/src/modules/checkout/pages/frontStore/checkout/Checkout.tsx)
- [packages/evershop/src/modules/checkout/services/cart/Cart.js](packages/evershop/src/modules/checkout/services/cart/Cart.js)
- [packages/evershop/src/modules/checkout/services/cart/DataObject.js](packages/evershop/src/modules/checkout/services/cart/DataObject.js)
- [packages/evershop/src/modules/checkout/services/cart/registerCartItemBaseFields.js](packages/evershop/src/modules/checkout/services/cart/registerCartItemBaseFields.js)
- [packages/evershop/src/modules/customer/api/createCustomer/[bodyParser]createCustomer.ts](packages/evershop/src/modules/customer/api/createCustomer/[bodyParser]createCustomer.ts)
- [packages/evershop/src/modules/customer/api/createCustomer/[context]bodyParser[auth].ts](packages/evershop/src/modules/customer/api/createCustomer/[context]bodyParser[auth].ts)
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.graphql](packages/evershop/src/modules/oms/graphql/types/Order/Order.graphql)
- [packages/evershop/src/modules/paypal/pages/frontStore/checkout/Paypal.tsx](packages/evershop/src/modules/paypal/pages/frontStore/checkout/Paypal.tsx)
- [packages/evershop/src/modules/promotion/bootstrap.js](packages/evershop/src/modules/promotion/bootstrap.js)
- [packages/evershop/src/modules/promotion/services/couponValidator.js](packages/evershop/src/modules/promotion/services/couponValidator.js)
- [packages/evershop/src/modules/promotion/services/discountCalculator.js](packages/evershop/src/modules/promotion/services/discountCalculator.js)
- [packages/evershop/src/modules/promotion/services/registerDefaultCalculators.js](packages/evershop/src/modules/promotion/services/registerDefaultCalculators.js)
- [packages/evershop/src/modules/promotion/services/registerDefaultValidators.js](packages/evershop/src/modules/promotion/services/registerDefaultValidators.js)
- [packages/evershop/src/modules/tax/services/calculateTaxAmount.js](packages/evershop/src/modules/tax/services/calculateTaxAmount.js)
- [packages/evershop/src/modules/tax/services/registerCartItemTaxPercentField.js](packages/evershop/src/modules/tax/services/registerCartItemTaxPercentField.js)
- [packages/evershop/src/types/customerAddress.ts](packages/evershop/src/types/customerAddress.ts)

</details>



The Checkout and Cart System manages the shopping cart lifecycle, from product selection through order creation. This page provides an overview of the cart architecture, checkout flow, and integration with promotions and tax. For detailed information on specific components, see the child pages:

- **[Cart Service and DataObject Pattern](#4.2.1)**: In-depth explanation of the Cart and Item classes and the DataObject field resolution engine
- **[Cart Field Resolution](#4.2.2)**: Details on cart field definitions, dependencies, and calculation of totals
- **[Checkout Flow and GraphQL API](#4.2.3)**: Complete checkout process and GraphQL schema
- **[Promotion System](#4.2.4)**: Coupon validation and discount calculation

## Overview

The Checkout and Cart System consists of two main layers:

1. **Server-Side Cart Service**: The `Cart` and `Item` classes that implement the DataObject pattern for flexible field resolution and data validation
2. **Client-Side State Management**: React contexts (`CartContext`, `CheckoutContext`) that provide cart state and operations to frontend components

The system is responsible for:

1. Cart creation and item management
2. Dynamic price calculation with field dependencies
3. Promotion and tax integration
4. Checkout process coordination
5. Order generation

### High-Level Architecture

The Checkout and Cart System spans both server and client layers:

**System Architecture Overview**

```mermaid
flowchart TB
    subgraph "Frontend Layer"
        Base["Base.tsx<br/>CustomerProvider + CartProvider"]
        CartCtx["CartContext<br/>State & Dispatch"]
        CheckoutCtx["CheckoutContext<br/>Checkout Flow"]
        Components["React Components<br/>Cart, Checkout, MiniCart"]
        
        Base --> CartCtx
        CartCtx --> CheckoutCtx
        CartCtx --> Components
        CheckoutCtx --> Components
    end
    
    subgraph "API Layer"
        GraphQL["GraphQL API<br/>myCart Query"]
        REST["REST APIs<br/>addCartItem, updateCartItemQty, etc."]
    end
    
    subgraph "Service Layer"
        Cart["Cart Class"]
        Item["Item Class"]
        DataObject["DataObject<br/>Field Resolution Engine"]
        Operations["Cart Operations<br/>addCartItem, removeCartItem"]
        
        Cart --> Item
        Cart --> DataObject
        Item --> DataObject
        Cart --> Operations
    end
    
    subgraph "Integration Modules"
        Promotion["Promotion Module<br/>couponValidator, discountCalculator"]
        Tax["Tax Module<br/>calculateTaxAmount"]
    end
    
    Components --> GraphQL
    Components --> REST
    GraphQL --> Cart
    REST --> Operations
    Operations --> Cart
    Cart --> Promotion
    Cart --> Tax
```

Sources:
- [packages/evershop/src/components/frontStore/cart/CartContext.tsx:1-1247]()
- [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:1-423]()
- [packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx:1-348]()
- [packages/evershop/src/modules/checkout/services/cart/Cart.js:1-214]()
- [packages/evershop/src/modules/checkout/services/cart/DataObject.js:1-130]()
- [packages/evershop/src/modules/promotion/bootstrap.js:1-40]()
- [packages/evershop/src/modules/tax/services/calculateTaxAmount.js:1-58]()

## Server-Side Cart Architecture

### DataObject Pattern

The Cart system implements a sophisticated DataObject pattern for flexible field management. Both `Cart` and `Item` classes extend `DataObject`, which provides:

1. **Field Registry**: Fields are registered with dependencies and resolvers
2. **Build Process**: When data changes, all fields are recalculated in dependency order
3. **Validation**: Errors are collected during the build process
4. **Rollback**: Invalid changes are rolled back to maintain data consistency

**DataObject Class Hierarchy**

```mermaid
classDiagram
    DataObject <|-- Cart
    DataObject <|-- Item
    Cart "1" *-- "many" Item
    
    class DataObject {
        #fields: Array~Field~
        #data: Object
        #errors: Object
        +build() Promise
        +getData(key) any
        +setData(key, value) Promise
        +hasError() boolean
        +export() Object
    }
    
    class Cart {
        +getId() string
        +getItems() Array~Item~
        +addItem(productID, qty, context) Promise~Item~
        +removeItem(uuid) Promise~Item~
        +updateItemQty(uuid, qty, action) Promise~Item~
        +exportData() Object
    }
    
    class Item {
        #cart: Cart
        #product: Object
        +getProduct() Promise~Object~
        +getId() string
        +getCart() Cart
    }
```

For detailed information on the DataObject pattern and field resolution, see **[Cart Service and DataObject Pattern](#4.2.1)** and **[Cart Field Resolution](#4.2.2)**.

Sources:
- [packages/evershop/src/modules/checkout/services/cart/DataObject.js:4-130]()
- [packages/evershop/src/modules/checkout/services/cart/Cart.js:11-38]() (Item class)
- [packages/evershop/src/modules/checkout/services/cart/Cart.js:40-176]() (Cart class)

### Cart Field Categories

Cart and item fields are organized into several categories:

| Category | Examples | Purpose |
|----------|----------|---------|
| **Base Fields** | `product_id`, `qty`, `product_price` | Product information and quantity |
| **Tax Fields** | `tax_percent`, `tax_amount`, `tax_amount_before_discount` | Tax calculations |
| **Promotion Fields** | `discount_amount`, `coupon` | Discount and coupon handling |
| **Total Fields** | `line_total`, `line_total_incl_tax`, `sub_total` | Price totals at item and cart level |
| **Address Fields** | `shipping_address_id`, `billing_address_id` | Customer address information |

Each field has:
- **Resolvers**: Functions that calculate the field value
- **Dependencies**: Other fields that must be calculated first

See **[Cart Field Resolution](#4.2.2)** for complete field definitions and dependency graphs.

Sources:
- [packages/evershop/src/modules/checkout/services/cart/registerCartItemBaseFields.js:7-330]()
- [packages/evershop/src/modules/promotion/services/registerCartItemPromotionFields.js:1-34]()
- [packages/evershop/src/modules/tax/services/registerCartItemTaxPercentField.js:7-76]()

## Client-Side State Management

### React Context Architecture

The frontend uses a hierarchical React Context pattern to manage cart and checkout state:

**Frontend Context Hierarchy**

```mermaid
flowchart TB
    Base["Base.tsx<br/>Application Root"]
    
    subgraph "Context Providers"
        CustomerProvider["CustomerProvider<br/>Authentication & Orders"]
        CartProvider["CartProvider<br/>Cart State & Operations"]
        CheckoutProvider["CheckoutContext<br/>Checkout Flow"]
    end
    
    subgraph "Context State"
        CartState["CartState<br/>data, loading, loadingStates, syncStatus"]
        CartDispatch["CartDispatch<br/>addItem, removeItem, updateItem,<br/>addPaymentMethod, addShippingMethod"]
        CheckoutState["CheckoutState<br/>orderPlaced, checkoutData"]
        CheckoutDispatch["CheckoutDispatch<br/>placeOrder, checkout,<br/>getPaymentMethods, getShippingMethods"]
    end
    
    subgraph "Components"
        MiniCart["MiniCart"]
        CartPage["Cart Page"]
        CheckoutPage["Checkout Page"]
    end
    
    Base --> CustomerProvider
    CustomerProvider --> CartProvider
    CartProvider --> CheckoutProvider
    
    CartProvider --> CartState
    CartProvider --> CartDispatch
    CheckoutProvider --> CheckoutState
    CheckoutProvider --> CheckoutDispatch
    
    CartState --> MiniCart
    CartState --> CartPage
    CartDispatch --> MiniCart
    CartDispatch --> CartPage
    
    CheckoutState --> CheckoutPage
    CheckoutDispatch --> CheckoutPage
```

Sources:
- [packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx:26-56]()
- [packages/evershop/src/components/frontStore/cart/CartContext.tsx:326-400]() (cartReducer)
- [packages/evershop/src/components/frontStore/cart/CartContext.tsx:470-587]() (CartProvider)
- [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:85-114]() (checkoutReducer)
- [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:181-397]() (CheckoutProvider)

### CartContext

The `CartContext` provides cart state and operations to all frontend components:

**Cart State**:
- `data`: Complete cart data including items, totals, addresses
- `loading`: Overall loading state
- `loadingStates`: Granular loading states (e.g., `addingItem`, `removingItem`)
- `syncStatus`: Tracks synchronization with server

**Cart Dispatch**:
- `addItem(sku, qty)`: Add product to cart
- `removeItem(itemId)`: Remove item from cart
- `updateItem(itemId, qty, action)`: Update item quantity
- `addPaymentMethod(code, name)`: Set payment method
- `addShippingMethod(code, name)`: Set shipping method
- `addShippingAddress(address)`: Set shipping address
- `addBillingAddress(address)`: Set billing address
- `applyCoupon(code)`: Apply coupon code
- `removeCoupon()`: Remove applied coupon

Sources:
- [packages/evershop/src/components/frontStore/cart/CartContext.tsx:258-280]() (CartState interface)
- [packages/evershop/src/components/frontStore/cart/CartContext.tsx:300-324]() (CartDispatch interface)
- [packages/evershop/src/components/frontStore/cart/CartContext.tsx:589-1043]() (dispatch methods implementation)

### CheckoutContext

The `CheckoutContext` manages the checkout flow:

**Checkout State**:
- `orderPlaced`: Whether order has been successfully placed
- `orderId`: ID of the created order
- `checkoutData`: Collected checkout information
- `registeredPaymentComponents`: Payment method UI components

**Checkout Dispatch**:
- `checkout()`: Submit all checkout data and create order
- `getPaymentMethods()`: Get available payment methods
- `getShippingMethods(params)`: Get shipping methods for address
- `updateCheckoutData(data)`: Update checkout information
- `registerPaymentComponent(code, component)`: Register payment UI

Sources:
- [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:50-82]() (CheckoutState interface)
- [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:117-143]() (CheckoutContextValue interface)
- [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:277-325]() (checkout method)

## Checkout Flow

The checkout process consists of multiple stages with data collection and validation:

**Checkout State Flow**

```mermaid
stateDiagram-v2
    [*] --> EmptyCart
    EmptyCart --> ActiveCart: addItem()
    ActiveCart --> ActiveCart: updateItem()<br/>removeItem()<br/>applyCoupon()
    ActiveCart --> ContactInfo: Navigate to Checkout
    ContactInfo --> ShippingAddress: addContactInfo()
    ShippingAddress --> ShippingMethod: addShippingAddress()
    ShippingMethod --> BillingAddress: addShippingMethod()
    BillingAddress --> PaymentMethod: addBillingAddress()
    PaymentMethod --> OrderReview: addPaymentMethod()
    OrderReview --> OrderPlaced: checkout()
    OrderPlaced --> [*]
```

The checkout page uses a multi-step form managed by `CheckoutContext`:

1. **Contact Information**: Email for order updates
2. **Shipping Address**: Delivery address (if required)
3. **Shipping Method**: Selection from available methods
4. **Billing Address**: Payment address (can be same as shipping)
5. **Payment Method**: Payment gateway selection
6. **Order Review**: Final confirmation before submission

Each step updates the `checkoutData` in the context, which is submitted together via the `checkout()` method.

For complete details on the checkout flow, GraphQL API, and UI components, see **[Checkout Flow and GraphQL API](#4.2.3)**.

Sources:
- [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:277-325]() (checkout method)
- [packages/evershop/src/modules/checkout/pages/frontStore/checkout/Checkout.tsx:23-82]()
- [packages/evershop/src/components/frontStore/checkout/ContactInformation.tsx:1-90]()
- [packages/evershop/src/components/frontStore/checkout/Shipment.tsx:1-100]()
- [packages/evershop/src/components/frontStore/checkout/Payment.tsx:1-150]()

## Integration with Promotions

The Cart system integrates with the Promotion module to apply discounts. The integration occurs during the cart field resolution process:

**Promotion Integration Flow**

```mermaid
flowchart LR
    subgraph "Cart Build Process"
        CartBuild["cart.build()"]
        ItemBuild["item.build()"]
    end
    
    subgraph "Promotion Module"
        CouponLoader["couponLoaderFunction"]
        Validators["couponValidatorFunctions<br/>- generalValidator<br/>- timeUsedValidator<br/>- customerGroupValidator<br/>- subTotalValidator<br/>- requiredProductValidator"]
        Calculators["discountCalculatorFunctions<br/>- percentageDiscountToEntireOrder<br/>- fixedDiscountToEntireOrder<br/>- discountToSpecificProducts<br/>- buyXGetY"]
    end
    
    subgraph "Cart Fields"
        CouponField["coupon field"]
        DiscountField["discount_amount field"]
    end
    
    CartBuild --> CouponField
    CouponField --> CouponLoader
    CouponLoader --> Validators
    Validators -->|"Valid"| Calculators
    Calculators --> DiscountField
    DiscountField --> ItemBuild
```

The promotion system works in two phases:

1. **Validation Phase**: When a coupon is applied, validators check:
   - Coupon status and date range
   - Usage limits (total and per customer)
   - Cart requirements (subtotal, quantity)
   - Product requirements (category, collection, SKU, price)

2. **Calculation Phase**: Valid coupons trigger discount calculators:
   - **Percentage/Fixed to Entire Order**: Discount distributed across all items
   - **Product-Specific Discount**: Applied only to matching products
   - **Buy X Get Y**: Free or discounted items added/adjusted

See **[Promotion System](#4.2.4)** for detailed information on validators and calculators.

Sources:
- [packages/evershop/src/modules/promotion/bootstrap.js:12-39]()
- [packages/evershop/src/modules/promotion/services/couponValidator.js:10-33]()
- [packages/evershop/src/modules/promotion/services/discountCalculator.js:3-11]()
- [packages/evershop/src/modules/promotion/services/registerDefaultValidators.js:7-372]()
- [packages/evershop/src/modules/promotion/services/registerDefaultCalculators.js:7-371]()

## Integration with Tax

Tax calculation is integrated through the tax module, which registers tax-related fields in the cart:

**Tax Calculation Flow**

```mermaid
flowchart LR
    subgraph "Item Fields"
        TaxClassField["tax_class_id"]
        TaxPercentField["tax_percent"]
        TaxAmountField["tax_amount"]
        TaxAmountBeforeField["tax_amount_before_discount"]
    end
    
    subgraph "Tax Module"
        TaxRates["getTaxRates()<br/>by address & tax class"]
        TaxPercent["getTaxPercent()"]
        CalcTaxAmount["calculateTaxAmount()<br/>with rounding rules"]
    end
    
    subgraph "Configuration"
        Config["Tax Settings<br/>- baseCalculationAddress<br/>- price_including_tax<br/>- rounding<br/>- precision"]
    end
    
    TaxClassField --> TaxRates
    TaxRates --> TaxPercent
    TaxPercent --> TaxPercentField
    TaxPercentField --> CalcTaxAmount
    CalcTaxAmount --> TaxAmountField
    CalcTaxAmount --> TaxAmountBeforeField
    Config --> CalcTaxAmount
```

Tax calculation considers:
- **Product tax class**: Different products may have different tax rates
- **Customer address**: Tax rates vary by country, province, and postal code
- **Price type**: Whether catalog prices include or exclude tax
- **Rounding rules**: Unit-level, line-level, or total-level rounding

Sources:
- [packages/evershop/src/modules/tax/services/registerCartItemTaxPercentField.js:7-76]()
- [packages/evershop/src/modules/tax/services/getTaxRates.js:1-30]()
- [packages/evershop/src/modules/tax/services/calculateTaxAmount.js:3-58]()

## GraphQL API

The cart data is exposed through GraphQL queries, allowing clients to fetch complete cart information:

**GraphQL Cart Schema**

```mermaid
flowchart TB
    subgraph "GraphQL Types"
        Cart["Cart<br/>implements ShoppingCart"]
        CartItem["CartItem<br/>implements ShoppingCartItem"]
        CartAddress["CartAddress<br/>implements Address"]
    end
    
    subgraph "Cart Fields"
        CartCore["uuid, currency, customerId,<br/>customerEmail, coupon"]
        CartTotals["subTotal, subTotalInclTax,<br/>taxAmount, discountAmount,<br/>grandTotal"]
        CartShipping["shippingMethod, shippingFeeExclTax,<br/>shippingAddress, noShippingRequired"]
        CartPayment["paymentMethod, billingAddress"]
        CartAPIs["addItemApi, addPaymentMethodApi,<br/>addShippingMethodApi, checkoutApi"]
    end
    
    subgraph "Item Fields"
        ItemCore["uuid, productId, productSku,<br/>productName, qty"]
        ItemPrices["productPrice, finalPrice,<br/>taxAmount, discountAmount,<br/>lineTotal, lineTotalInclTax"]
        ItemAPIs["removeApi, updateQtyApi"]
    end
    
    Cart --> CartItem
    Cart --> CartAddress
    Cart --> CartCore
    Cart --> CartTotals
    Cart --> CartShipping
    Cart --> CartPayment
    Cart --> CartAPIs
    
    CartItem --> ItemCore
    CartItem --> ItemPrices
    CartItem --> ItemAPIs
```

The GraphQL API provides two main queries:
- `cart(id: String!)`: Fetch cart by UUID
- `myCart`: Fetch the current user's cart

Each cart and item includes API URLs for mutations, allowing RESTful operations on cart items.

See **[Checkout Flow and GraphQL API](#4.2.3)** for complete schema documentation.

Sources:
- [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.graphql:1-199]()
- [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.resolvers.ts:9-95]()
- [packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx:63-161]() (GraphQL query in Base component)

## Extensibility

The Checkout System is designed for extensibility through several mechanisms:

1. **Hookable Functions**: Core operations are wrapped in hookable functions
2. **Field Registry**: Cart and item fields can be extended by other modules
3. **Event System**: Events are triggered during checkout for other modules to react
4. **Validation and Calculation Plugins**: Custom validators and calculators can be registered

This architecture allows for customization without modifying core code, supporting payment gateways, shipping methods, and other extensions.

Sources:
- [packages/evershop/src/modules/checkout/services/addCartItem.js:41-44]() (Hookable pattern)
- [packages/evershop/src/modules/promotion/bootstrap.js:32-48]() (Registry pattern for promotion)

## Configuration Options

The checkout system behavior can be modified through several configuration options:

| Option | Default | Description |
|--------|---------|-------------|
| `pricing.tax.price_including_tax` | `false` | Whether product prices include tax |
| `pricing.tax.rounding` | `round` | Tax rounding method (round, up, down) |
| `pricing.precision` | `2` | Decimal precision for price calculations |
| `pricing.tax.round_level` | `unit` | Level at which to apply rounding (unit, line) |

These configurations affect how prices, taxes, and discounts are calculated and displayed throughout the checkout process.

Sources:
- [packages/evershop/src/modules/checkout/services/toPrice.js:1-38]()
- [packages/evershop/src/modules/tax/services/calculateTaxAmount.js:9-12]()
- [packages/evershop/src/modules/promotion/services/registerDefaultCalculators.js:11-15]()

## Common Patterns and Best Practices

When working with the Checkout System, follow these patterns:

1. **Use the Cart API**: Don't manipulate cart data directly; use the provided API methods
2. **Hook into Operations**: Extend functionality by registering hooks for cart operations
3. **Registry for Extensions**: Register fields, validators, and calculators through the registry
4. **Data Objects**: When handling cart or item data, use the DataObject pattern for validation

This approach ensures consistent behavior and compatibility with future updates.

Sources:
- [packages/evershop/src/modules/checkout/services/cart/Cart.js:1-227]()
- [packages/evershop/src/modules/checkout/services/cart/DataObject.js:1-131]()
- [packages/evershop/src/modules/promotion/bootstrap.js:22-48]()

---

# Page: Cart Service and DataObject Pattern

# Cart Service and DataObject Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/evershop/src/components/frontStore/Coupon.tsx](packages/evershop/src/components/frontStore/Coupon.tsx)
- [packages/evershop/src/components/frontStore/cart/AddToCart.tsx](packages/evershop/src/components/frontStore/cart/AddToCart.tsx)
- [packages/evershop/src/components/frontStore/cart/ItemQuantity.tsx](packages/evershop/src/components/frontStore/cart/ItemQuantity.tsx)
- [packages/evershop/src/components/frontStore/cart/MiniCart.tsx](packages/evershop/src/components/frontStore/cart/MiniCart.tsx)
- [packages/evershop/src/components/frontStore/cart/ShoppingCartEmpty.tsx](packages/evershop/src/components/frontStore/cart/ShoppingCartEmpty.tsx)
- [packages/evershop/src/modules/checkout/services/cart/Cart.js](packages/evershop/src/modules/checkout/services/cart/Cart.js)
- [packages/evershop/src/modules/checkout/services/cart/DataObject.js](packages/evershop/src/modules/checkout/services/cart/DataObject.js)
- [packages/evershop/src/modules/checkout/services/cart/registerCartItemBaseFields.js](packages/evershop/src/modules/checkout/services/cart/registerCartItemBaseFields.js)
- [packages/evershop/src/modules/promotion/bootstrap.js](packages/evershop/src/modules/promotion/bootstrap.js)
- [packages/evershop/src/modules/promotion/services/couponValidator.js](packages/evershop/src/modules/promotion/services/couponValidator.js)
- [packages/evershop/src/modules/promotion/services/discountCalculator.js](packages/evershop/src/modules/promotion/services/discountCalculator.js)
- [packages/evershop/src/modules/promotion/services/registerDefaultCalculators.js](packages/evershop/src/modules/promotion/services/registerDefaultCalculators.js)
- [packages/evershop/src/modules/promotion/services/registerDefaultValidators.js](packages/evershop/src/modules/promotion/services/registerDefaultValidators.js)
- [packages/evershop/src/modules/tax/services/calculateTaxAmount.js](packages/evershop/src/modules/tax/services/calculateTaxAmount.js)
- [packages/evershop/src/modules/tax/services/registerCartItemTaxPercentField.js](packages/evershop/src/modules/tax/services/registerCartItemTaxPercentField.js)

</details>



## Purpose and Scope

This document explains the Cart Service architecture and the DataObject pattern used for cart and cart item management in Evershop. The DataObject pattern provides a sophisticated field resolution engine that automatically calculates dependent fields, validates data, and manages state consistency across cart operations.

This page focuses on the core `Cart` and `Item` classes and their underlying DataObject mechanism. For information about specific field definitions and their resolution logic, see [Cart Field Resolution](#4.2.2). For the checkout flow and GraphQL API, see [Checkout Flow and GraphQL API](#4.2.3). For promotion-specific discount calculations, see [Promotion System](#4.2.4).

## DataObject Pattern Overview

The DataObject pattern is a field resolution engine that manages complex interdependent calculations. Classes extending `DataObject` define fields with resolver functions and dependencies, then execute a build process that recalculates all fields in dependency order whenever data changes.

### DataObject Class Structure

```mermaid
classDiagram
    class DataObject {
        -fields: Array
        -data: Object
        -errors: Object
        -triggeredField: string
        -requestedValue: any
        -isBuilding: boolean
        +build() Promise
        +getData(key) any
        +setData(key, value, force) Promise
        +setError(key, message) void
        +hasError() boolean
        +getErrors() Object
        +export() Object
    }
    
    class Item {
        -cart: Cart
        -product: Object
        +constructor(cart, initialData)
        +getProduct() Promise
        +getId() string
        +getCart() Cart
    }
    
    class Cart {
        +constructor(initialData)
        +getId() string
        +getItems() Array~Item~
        +addItem(productID, qty, context) Promise~Item~
        +removeItem(uuid, context) Promise~Item~
        +updateItemQty(uuid, qty, action, context) Promise~Item~
        +createItem(productId, qty) Promise~Item~
        +getItem(uuid) Item
        +hasItemError() boolean
        +exportData() Object
    }
    
    DataObject <|-- Item
    DataObject <|-- Cart
    Cart "1" *-- "*" Item
```

**Sources:** [packages/evershop/src/modules/checkout/services/cart/DataObject.js:1-130](), [packages/evershop/src/modules/checkout/services/cart/Cart.js:1-214]()

### Field Definition Structure

Each field in a DataObject is defined with the following structure:

| Property | Type | Description |
|----------|------|-------------|
| `key` | `string` | Unique identifier for the field |
| `resolvers` | `Array<Function>` | Array of resolver functions executed in sequence |
| `dependencies` | `Array<string>` | Optional array of field keys that must be resolved first |

The resolver functions receive the current field value and return the resolved value. They have access to `this.getData()` to read other field values and `this.setError()` to set validation errors.

**Sources:** [packages/evershop/src/modules/checkout/services/cart/DataObject.js:4-19]()

## Cart and Item Class Architecture

### Item Class

The `Item` class represents a single product in the cart. It extends `DataObject` and maintains a reference to its parent `Cart` instance.

```mermaid
graph TB
    Item["Item (extends DataObject)"]
    ItemFields["Item Fields Registry"]
    ProductLoader["Product Loader Function"]
    Product["Product Data"]
    
    Item -->|"getValueSync('cartItemFields')"| ItemFields
    Item -->|"getProduct()"| ProductLoader
    ProductLoader -->|"loads"| Product
    
    ItemFields -->|"includes"| BaseFields["Base Fields<br/>registerCartItemBaseFields"]
    ItemFields -->|"includes"| PromotionFields["Promotion Fields<br/>registerCartItemPromotionFields"]
    ItemFields -->|"includes"| TaxFields["Tax Fields<br/>registerCartItemTaxPercentField"]
    
    style Item fill:#f9f9f9
    style ItemFields fill:#f0f0f0
```

**Key Responsibilities:**
- Load and cache product data via `getProduct()`
- Resolve item-specific fields (SKU, price, quantity, taxes, discounts)
- Validate stock availability and quantity constraints
- Calculate line totals and tax amounts

**Sources:** [packages/evershop/src/modules/checkout/services/cart/Cart.js:11-38]()

### Cart Class

The `Cart` class represents the shopping cart and manages a collection of `Item` instances. It extends `DataObject` to handle cart-level calculations.

```mermaid
graph TB
    Cart["Cart (extends DataObject)"]
    CartFields["Cart Fields Registry"]
    Items["Array&lt;Item&gt;"]
    
    Cart -->|"getValueSync('cartFields')"| CartFields
    Cart -->|"manages"| Items
    
    CartFields -->|"includes"| BaseCartFields["Base Cart Fields<br/>registerCartBaseFields"]
    CartFields -->|"includes"| PromotionCartFields["Promotion Cart Fields<br/>registerCartPromotionFields"]
    CartFields -->|"includes"| ShippingFields["Shipping Fields<br/>registerCartShippingFields"]
    
    Cart -.->|"addItem()"| AddCartItem["addCartItem service"]
    Cart -.->|"removeItem()"| RemoveCartItem["removeCartItem service"]
    Cart -.->|"updateItemQty()"| UpdateCartItemQty["updateCartItemQty service"]
    
    style Cart fill:#f9f9f9
    style CartFields fill:#f0f0f0
```

**Key Responsibilities:**
- Manage cart items collection
- Delegate item operations to service functions (`addCartItem`, `removeCartItem`, `updateCartItemQty`)
- Resolve cart-level fields (subtotals, taxes, shipping, grand total)
- Handle coupon application and discount calculations
- Maintain customer and address information

**Sources:** [packages/evershop/src/modules/checkout/services/cart/Cart.js:40-176]()

## Field Registry System

Fields are registered to the `Cart` and `Item` classes through the processor registry pattern. Modules can add fields by calling `addProcessor` with the appropriate registry key.

### Field Registration Pattern

```mermaid
sequenceDiagram
    participant Module as "Module Bootstrap"
    participant Registry as "Processor Registry"
    participant CartClass as "Cart/Item Constructor"
    participant DataObject as "DataObject Build"
    
    Module->>Registry: addProcessor('cartItemFields', registerFunction)
    Module->>Registry: addProcessor('cartFields', registerFunction)
    
    Note over Module,Registry: Registration Phase (Bootstrap)
    
    CartClass->>Registry: getValueSync('cartItemFields')
    Registry->>CartClass: return merged field definitions
    CartClass->>DataObject: new DataObject(fields, initialData)
    
    Note over CartClass,DataObject: Construction Phase
    
    DataObject->>DataObject: build()
    
    Note over DataObject: Field Resolution Phase
```

**Sources:** [packages/evershop/src/modules/promotion/bootstrap.js:1-39](), [packages/evershop/src/modules/checkout/services/cart/Cart.js:16-18,42-43]()

### Example Field Registrations

The promotion module registers additional fields for cart items:

```javascript
// From promotion/bootstrap.js
addProcessor('cartFields', registerCartPromotionFields, 0);
addProcessor('cartItemFields', registerCartItemPromotionFields, 11);
```

The base checkout module registers fundamental item fields:

```javascript
// From registerCartItemBaseFields.js
{
  key: 'product_price',
  resolvers: [
    async function resolver() {
      const product = await this.getProduct();
      const catalogPriceInclTax = getConfig('pricing.tax.price_including_tax', false);
      if (catalogPriceInclTax) {
        const taxAmount = calculateTaxAmount(
          this.getData('tax_percent'),
          product.price,
          1,
          true
        );
        return toPrice(product.price - taxAmount);
      } else {
        return toPrice(product.price);
      }
    }
  ],
  dependencies: ['product_id', 'tax_percent']
}
```

**Sources:** [packages/evershop/src/modules/checkout/services/cart/registerCartItemBaseFields.js:140-163](), [packages/evershop/src/modules/promotion/bootstrap.js:23-24]()

## Build Process and Field Resolution

The build process is the core of the DataObject pattern. When `build()` is called, it executes all field resolvers in order, respecting field dependencies.

### Build Process Flow

```mermaid
flowchart TD
    Start["setData(key, value) called"]
    CheckBuilding{"isBuilding?"}
    SetTrigger["Set triggeredField and requestedValue"]
    CheckEqual{"Current value equals new value?"}
    SaveState["Save current data state"]
    Build["build() process"]
    IterateFields["Iterate through all fields"]
    CheckTrigger{"Field key === triggeredField?"}
    UseRequested["Use requestedValue"]
    UseCurrent["Use current data value"]
    ExecuteResolvers["Execute resolvers sequentially"]
    UpdateData["Update field in data"]
    Complete["Build complete"]
    Rollback["Rollback to saved state"]
    ThrowError["Throw error"]
    Return["Return resolved value"]
    
    Start --> CheckBuilding
    CheckBuilding -->|Yes| ThrowError
    CheckBuilding -->|No| SetTrigger
    SetTrigger --> CheckEqual
    CheckEqual -->|Yes| Return
    CheckEqual -->|No| SaveState
    SaveState --> Build
    Build --> IterateFields
    IterateFields --> CheckTrigger
    CheckTrigger -->|Yes| UseRequested
    CheckTrigger -->|No| UseCurrent
    UseRequested --> ExecuteResolvers
    UseCurrent --> ExecuteResolvers
    ExecuteResolvers -->|Success| UpdateData
    ExecuteResolvers -->|Error| Rollback
    UpdateData -->|More fields| IterateFields
    UpdateData -->|Done| Complete
    Rollback --> ThrowError
    Complete --> Return
    
    style Build fill:#e3f2fd
    style SaveState fill:#fff3e0
    style Rollback fill:#ffebee
```

**Sources:** [packages/evershop/src/modules/checkout/services/cart/DataObject.js:23-55](), [packages/evershop/src/modules/checkout/services/cart/DataObject.js:82-107]()

### Build Process Implementation Details

The `build()` method in DataObject:

1. **State Preservation:** Saves current data state for potential rollback [packages/evershop/src/modules/checkout/services/cart/DataObject.js:27]()
2. **Error Clearing:** Resets error state before building [packages/evershop/src/modules/checkout/services/cart/DataObject.js:31]()
3. **Field Iteration:** Processes each field in registration order [packages/evershop/src/modules/checkout/services/cart/DataObject.js:33-46]()
4. **Triggered Field Detection:** Uses `requestedValue` for the triggered field, current data for others [packages/evershop/src/modules/checkout/services/cart/DataObject.js:35-38]()
5. **Resolver Execution:** Executes resolver functions sequentially, passing value through pipeline [packages/evershop/src/modules/checkout/services/cart/DataObject.js:40-44]()
6. **Rollback on Error:** Reverts to saved state if any resolver throws [packages/evershop/src/modules/checkout/services/cart/DataObject.js:48-54]()

**Sources:** [packages/evershop/src/modules/checkout/services/cart/DataObject.js:23-55]()

### Field Dependencies

Fields can declare dependencies on other fields using the `dependencies` array. While the build process doesn't enforce execution order based on dependencies, they serve as documentation and can be used by extensions to understand field relationships.

Example from cart item base fields:

| Field | Dependencies | Purpose |
|-------|--------------|---------|
| `product_price` | `['product_id', 'tax_percent']` | Price depends on product data and tax configuration |
| `line_total` | `['final_price', 'qty']` | Line total depends on resolved price and quantity |
| `tax_amount` | `['discount_amount', 'tax_percent', 'final_price', 'qty']` | Tax depends on price, quantity, and discounts |

**Sources:** [packages/evershop/src/modules/checkout/services/cart/registerCartItemBaseFields.js:162-163,274,216-222]()

## Error Handling

The DataObject pattern provides structured error handling through the `setError()` method. Resolvers can set field-specific errors without throwing exceptions.

### Error Management Flow

```mermaid
flowchart LR
    Resolver["Field Resolver"]
    CheckCondition{"Validation Failed?"}
    SetError["setError(key, message)"]
    ErrorsObject["errors Object"]
    HasError["hasError() returns true"]
    Export["export() includes errors"]
    
    Resolver --> CheckCondition
    CheckCondition -->|Yes| SetError
    CheckCondition -->|No| Continue["Continue Processing"]
    SetError --> ErrorsObject
    ErrorsObject --> HasError
    ErrorsObject --> Export
    
    style SetError fill:#ffebee
    style HasError fill:#ffebee
```

**Sources:** [packages/evershop/src/modules/checkout/services/cart/DataObject.js:74-80,109-115]()

### Error Examples

Cart item quantity validation:

```javascript
// From registerCartItemBaseFields.js:249-265
{
  key: 'qty',
  resolvers: [
    async function resolver() {
      const product = await this.getProduct();
      if (product.manage_stock === true && product.qty < 1) {
        this.setError('qty', 'This item is out of stock');
      } else if (product.manage_stock === true && product.qty < qty) {
        this.setError('qty', 'We do not have enough stock');
      }
      return parseInt(qty, 10) ?? null;
    }
  ]
}
```

Product availability validation:

```javascript
// From registerCartItemBaseFields.js:36-45
{
  key: 'product_id',
  resolvers: [
    async function resolver() {
      const product = await this.getProduct();
      if (product.status === false) {
        this.setError('product_id', 'This product is not available');
      }
      return product.product_id;
    }
  ]
}
```

**Sources:** [packages/evershop/src/modules/checkout/services/cart/registerCartItemBaseFields.js:36-45,249-265]()

### Hierarchical Error Checking

The `Cart` class overrides `hasError()` to check both cart-level and item-level errors:

```mermaid
graph TD
    CartHasError["Cart.hasError()"]
    SuperHasError["super.hasError()"]
    HasItemError["hasItemError()"]
    IterateItems["Iterate through items"]
    ItemHasError["item.hasError()"]
    
    CartHasError --> SuperHasError
    CartHasError --> HasItemError
    HasItemError --> IterateItems
    IterateItems --> ItemHasError
    
    SuperHasError -->|"Cart errors"| Return["Return true if any"]
    ItemHasError -->|"Item errors"| Return
    
    style Return fill:#ffebee
```

**Sources:** [packages/evershop/src/modules/checkout/services/cart/Cart.js:148-163]()

## Cart Operations

The `Cart` class provides high-level operations that delegate to service functions. These operations trigger hooks and update the cart state.

### Cart Item Operations

| Method | Service Function | Description |
|--------|-----------------|-------------|
| `addItem(productID, qty, context)` | `addCartItem` | Adds a new item or increases quantity of existing item |
| `removeItem(uuid, context)` | `removeCartItem` | Removes an item from the cart |
| `updateItemQty(uuid, qty, action, context)` | `updateCartItemQty` | Updates item quantity (increase/decrease) |
| `createItem(productId, qty)` | N/A | Creates and builds an Item instance without persistence |

**Sources:** [packages/evershop/src/modules/checkout/services/cart/Cart.js:64-141]()

### Cart Operation Flow

```mermaid
sequenceDiagram
    participant Client
    participant Cart as "Cart Instance"
    participant Service as "Service Function"
    participant Hooks as "Hook System"
    participant DB as "Database"
    participant Item as "Item Instance"
    
    Client->>Cart: addItem(productID, qty, context)
    Cart->>Service: addCartItem(this, productID, qty, context)
    Service->>Hooks: hookBefore('addCartItem')
    Hooks-->>Service: allow/block
    Service->>Service: Create or find existing item
    Service->>Item: new Item(cart, data)
    Service->>Item: build()
    Item-->>Service: built item
    Service->>DB: Insert/update cart_item
    DB-->>Service: saved
    Service->>Hooks: hookAfter('addCartItem')
    Service->>Cart: setData('items', updatedItems)
    Cart->>Cart: build()
    Service-->>Cart: return Item
    Cart-->>Client: return Item
```

**Sources:** [packages/evershop/src/modules/checkout/services/cart/Cart.js:64-67]()

## Cart Loading and Persistence

### Loading a Cart

The `getCart(uuid)` function loads a cart from the database and constructs the full object graph:

```mermaid
flowchart TD
    Start["getCart(uuid)"]
    LoadCart["Load cart from database"]
    CheckStatus{"Cart exists and active?"}
    CreateCart["new Cart(cartData)"]
    LoadItems["Load cart_item records"]
    CreateItems["Create Item instances"]
    BuildItems["Build each Item"]
    InitialItems["getValue('cartInitialItems')"]
    SetItems["cart.setData('items')"]
    Return["Return Cart"]
    Error["Throw 'Cart not found'"]
    
    Start --> LoadCart
    LoadCart --> CheckStatus
    CheckStatus -->|No| Error
    CheckStatus -->|Yes| CreateCart
    CreateCart --> LoadItems
    LoadItems --> CreateItems
    CreateItems --> BuildItems
    BuildItems --> InitialItems
    InitialItems --> SetItems
    SetItems --> Return
    
    style CreateCart fill:#e3f2fd
    style BuildItems fill:#e3f2fd
```

**Implementation Details:**

1. **Cart Loading:** Query `cart` table by UUID [packages/evershop/src/modules/checkout/services/cart/Cart.js:185-188]()
2. **Item Loading:** Query `cart_item` table filtered by `cart_id`, ordered by `cart_item_id DESC` [packages/evershop/src/modules/checkout/services/cart/Cart.js:191-194]()
3. **Item Construction:** Create `Item` instances for each record [packages/evershop/src/modules/checkout/services/cart/Cart.js:196-204]()
4. **Item Building:** Execute `build()` on each item to resolve all fields [packages/evershop/src/modules/checkout/services/cart/Cart.js:201]()
5. **Extension Point:** Apply `cartInitialItems` processor for extensions to modify items [packages/evershop/src/modules/checkout/services/cart/Cart.js:206-209]()

**Sources:** [packages/evershop/src/modules/checkout/services/cart/Cart.js:184-212]()

### Creating a New Cart

The `createNewCart(initialData)` function creates a cart without database persistence:

```javascript
async function createNewCart(initialData) {
  const cart = new Cart(initialData);
  await cart.build();
  return cart;
}
```

This is useful for guest carts or temporary cart calculations.

**Sources:** [packages/evershop/src/modules/checkout/services/cart/Cart.js:178-182]()

## Data Export

The DataObject pattern provides `export()` and `exportData()` methods for serializing cart data, typically for API responses or frontend consumption.

### Export Methods

| Method | Scope | Includes Errors | Special Handling |
|--------|-------|----------------|------------------|
| `export()` | Current object fields | As `errors` object | Uses `structuredClone` for deep copy |
| `exportData()` | Cart with items | Flattened array | Transforms item errors to array format |

**Sources:** [packages/evershop/src/modules/checkout/services/cart/DataObject.js:117-128](), [packages/evershop/src/modules/checkout/services/cart/Cart.js:165-175]()

### Export Data Structure

```mermaid
graph LR
    Cart["Cart Object"]
    Export["exportData()"]
    CartData["Cart Fields"]
    Errors["errors: Array"]
    Items["items: Array"]
    ItemData["Item Fields"]
    ItemErrors["item.errors: Array"]
    
    Cart --> Export
    Export --> CartData
    Export --> Errors
    Export --> Items
    Items --> ItemData
    Items --> ItemErrors
    
    style Export fill:#f0f0f0
    style CartData fill:#e3f2fd
    style Items fill:#e3f2fd
```

Example exported structure:

```javascript
{
  uuid: "cart-uuid",
  customer_id: 123,
  sub_total: 100.00,
  grand_total: 110.00,
  errors: ["Coupon expired"],
  items: [
    {
      uuid: "item-uuid",
      product_sku: "PROD-001",
      qty: 2,
      product_price: 50.00,
      line_total: 100.00,
      errors: []
    }
  ]
}
```

**Sources:** [packages/evershop/src/modules/checkout/services/cart/Cart.js:165-175]()

## Extension Points

The Cart Service provides multiple extension points for modules to customize behavior:

### Field Registration Extension Points

| Registry Key | Purpose | Priority Pattern |
|-------------|---------|------------------|
| `cartFields` | Register cart-level fields | Numeric priority (lower executes first) |
| `cartItemFields` | Register item-level fields | Numeric priority (lower executes first) |
| `cartItemProductLoaderFunction` | Override product loading logic | Typically priority 1 |
| `cartInitialItems` | Transform items after loading | Numeric priority |

**Example Extension:**

```javascript
// From promotion/bootstrap.js
addProcessor('cartFields', registerCartPromotionFields, 0);
addProcessor('cartItemFields', registerCartItemPromotionFields, 11);
addProcessor('couponLoaderFunction', () => async (couponCode) => {
  const coupon = await select()
    .from('coupon')
    .where('coupon', '=', couponCode)
    .load(pool);
  return coupon;
}, 0);
```

**Sources:** [packages/evershop/src/modules/promotion/bootstrap.js:12-26]()

### Hook-Based Extension Points

Cart operations trigger hooks that allow extensions to:
- Validate operations before execution (`hookBefore`)
- Perform side effects after operations (`hookAfter`)
- Block operations by throwing errors
- Modify cart state

For detailed information about hook-based extensibility, see [Hooks and Processors](#6.3).

**Sources:** Referenced in high-level architecture diagrams

## Integration with Promotion System

The Cart Service integrates with the promotion system through field registration and calculation hooks. Discount calculations are executed during the field resolution process.

### Promotion Integration Flow

```mermaid
sequenceDiagram
    participant Cart
    participant ItemBuild as "Item.build()"
    participant DiscountField as "discount_amount Field"
    participant Validator as "couponValidator"
    participant Calculator as "discountCalculator"
    participant Coupon as "Coupon Data"
    
    Cart->>Cart: setData('coupon', couponCode)
    Cart->>ItemBuild: Rebuild items
    ItemBuild->>DiscountField: Resolve discount_amount
    DiscountField->>Validator: validateCoupon(cart, couponCode)
    Validator->>Coupon: Load coupon data
    Validator->>Validator: Run validator functions
    Validator-->>DiscountField: Valid/Invalid
    DiscountField->>Calculator: calculateDiscount(cart, coupon)
    Calculator->>Calculator: Run calculator functions
    Calculator->>Cart: Set discount on items
    Calculator-->>DiscountField: Complete
    DiscountField-->>ItemBuild: Resolved value
    ItemBuild-->>Cart: Items rebuilt
```

**Key Components:**

- **Coupon Validation:** Multiple validators check coupon eligibility (time, usage limits, customer groups, subtotal requirements, required products) [packages/evershop/src/modules/promotion/services/registerDefaultValidators.js:6-418]()
- **Discount Calculation:** Calculator functions apply discounts based on coupon type (percentage, fixed amount, product-specific, buy X get Y) [packages/evershop/src/modules/promotion/services/registerDefaultCalculators.js:6-357]()
- **Field Dependencies:** Discount fields depend on price and quantity fields, ensuring correct calculation order

For detailed promotion logic, see [Promotion System](#4.2.4).

**Sources:** [packages/evershop/src/modules/promotion/services/couponValidator.js:1-34](), [packages/evershop/src/modules/promotion/services/discountCalculator.js:1-12]()

## Integration with Tax System

Tax calculations are integrated through the `tax_percent` and `tax_amount` fields on cart items.

### Tax Calculation Integration

```mermaid
graph TB
    TaxPercentField["tax_percent Field"]
    TaxClassId["tax_class_id Field"]
    Address["Cart Address"]
    TaxRates["getTaxRates()"]
    CalculateTax["calculateTaxAmount()"]
    TaxAmountField["tax_amount Field"]
    
    TaxPercentField -->|"depends on"| TaxClassId
    TaxPercentField -->|"reads"| Address
    TaxPercentField --> TaxRates
    TaxRates -->|"returns percentage"| TaxPercentField
    
    TaxAmountField -->|"depends on"| TaxPercentField
    TaxAmountField -->|"depends on"| PriceFields["Price & Quantity Fields"]
    TaxAmountField --> CalculateTax
    CalculateTax -->|"applies tax"| TaxAmountField
    
    style TaxPercentField fill:#e3f2fd
    style TaxAmountField fill:#e3f2fd
```

**Tax Resolution Process:**

1. **Tax Percent Resolution:** Loads tax class, determines calculation address (billing/shipping/store), queries tax rates for that location [packages/evershop/src/modules/tax/services/registerCartItemTaxPercentField.js:12-69]()
2. **Tax Amount Calculation:** Applies tax percentage to price considering discounts and configuration (price including/excluding tax) [packages/evershop/src/modules/checkout/services/cart/registerCartItemBaseFields.js:196-223]()
3. **Configuration Awareness:** Respects `pricing.tax.price_including_tax` setting for proper tax extraction/addition [packages/evershop/src/modules/checkout/services/cart/registerCartItemBaseFields.js:145-159]()

**Sources:** [packages/evershop/src/modules/tax/services/registerCartItemTaxPercentField.js:7-75](), [packages/evershop/src/modules/checkout/services/cart/registerCartItemBaseFields.js:196-223]()

## Frontend Integration

The Cart Service is consumed by React components through the CartContext, which provides state management and operations.

### Frontend Cart Flow

```mermaid
graph LR
    CartContext["CartContext"]
    API["Cart REST API"]
    CartService["Cart Service"]
    DataObject["Cart DataObject"]
    
    Components["React Components"]
    MiniCart["MiniCart"]
    AddToCart["AddToCart"]
    ItemQuantity["ItemQuantity"]
    Coupon["Coupon"]
    
    Components --> CartContext
    MiniCart --> CartContext
    AddToCart --> CartContext
    ItemQuantity --> CartContext
    Coupon --> CartContext
    
    CartContext -->|"HTTP calls"| API
    API --> CartService
    CartService --> DataObject
    DataObject -->|"exportData()"| API
    API -->|"JSON response"| CartContext
    
    style CartContext fill:#e3f2fd
    style DataObject fill:#f0f0f0
```

**Frontend Components:**

- **MiniCart:** Displays cart icon with item count, dropdown with cart summary [packages/evershop/src/components/frontStore/cart/MiniCart.tsx:35-107]()
- **AddToCart:** Manages adding items to cart with validation [packages/evershop/src/components/frontStore/cart/AddToCart.tsx:36-108]()
- **ItemQuantity:** Provides quantity controls with debounced updates [packages/evershop/src/components/frontStore/cart/ItemQuantity.tsx:41-163]()
- **Coupon:** Handles coupon application and removal [packages/evershop/src/components/frontStore/Coupon.tsx:30-131]()

For detailed frontend architecture, see [React Context System](#7.1).

**Sources:** [packages/evershop/src/components/frontStore/cart/MiniCart.tsx:1-108](), [packages/evershop/src/components/frontStore/cart/AddToCart.tsx:1-109](), [packages/evershop/src/components/frontStore/cart/ItemQuantity.tsx:1-181](), [packages/evershop/src/components/frontStore/Coupon.tsx:1-132]()

---

# Page: Cart Field Resolution

# Cart Field Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js](packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js)
- [packages/evershop/src/modules/checkout/services/getAvailablePaymentMethods.ts](packages/evershop/src/modules/checkout/services/getAvailablePaymentMethods.ts)
- [packages/evershop/src/modules/checkout/services/index.ts](packages/evershop/src/modules/checkout/services/index.ts)
- [packages/evershop/src/modules/paypal/bootstrap.js](packages/evershop/src/modules/paypal/bootstrap.js)
- [packages/evershop/src/modules/stripe/bootstrap.js](packages/evershop/src/modules/stripe/bootstrap.js)
- [packages/evershop/tsconfig.json](packages/evershop/tsconfig.json)

</details>



## Purpose and Scope

This document details the cart field resolution system in Evershop, which defines and calculates all cart-level properties through a declarative field registration pattern. Field resolution handles the computation of cart totals, taxes, shipping fees, and address validation by executing resolver functions based on field dependencies.

For information about the underlying DataObject pattern and Cart/Item class architecture, see [Cart Service and DataObject Pattern](#4.2.1). For checkout-specific GraphQL operations, see [Checkout Flow and GraphQL API](#4.2.3). For coupon-specific discount calculations, see [Promotion System](#4.2.4).

## Field Definition Structure

Each cart field is registered with a structured definition containing three key components:

| Component | Type | Purpose |
|-----------|------|---------|
| `key` | string | Unique identifier for the field |
| `resolvers` | function[] | Array of async functions that compute the field value |
| `dependencies` | string[] (optional) | Array of field keys that must be resolved first |

Field definitions are registered through the `registerCartBaseFields` function, which concatenates new field definitions to the existing field array.

**Field Registration Pattern:**

```javascript
{
  key: 'field_name',
  resolvers: [
    async function resolver(inputValue) {
      // Access cart data via this.getData('other_field')
      // Access items via this.getItems()
      // Set errors via this.setError('field_name', 'message')
      return computedValue;
    }
  ],
  dependencies: ['dependency_field_1', 'dependency_field_2']
}
```

Sources: [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:16-745]()

## Field Categories

Cart fields are organized into functional categories that represent different aspects of cart computation:

```mermaid
graph TB
    subgraph "Identity_Fields"
        CART_ID["cart_id"]
        UUID["uuid"]
        CURRENCY["currency"]
        TIMESTAMPS["created_at<br/>updated_at"]
    end
    
    subgraph "Item_Aggregation"
        ITEMS["items"]
        TOTAL_QTY["total_qty"]
        TOTAL_WEIGHT["total_weight"]
        SUB_TOTAL["sub_total"]
        SUB_TOTAL_INCL["sub_total_incl_tax"]
    end
    
    subgraph "Tax_Fields"
        TAX_AMOUNT["tax_amount"]
        TAX_BEFORE_DISC["tax_amount_before_discount"]
        SHIPPING_TAX_PCT["shipping_fee_tax_percent"]
        SHIPPING_TAX_AMT["shipping_tax_amount"]
        TOTAL_TAX["total_tax_amount"]
    end
    
    subgraph "Shipping_Fields"
        NO_SHIP["no_shipping_required"]
        SHIP_ADDR["shipping_address"]
        SHIP_ZONE["shipping_zone_id"]
        SHIP_METHOD["shipping_method"]
        SHIP_METHOD_NAME["shipping_method_name"]
        SHIP_FEE_DRAFT["shipping_fee_draft"]
        SHIP_FEE_EXCL["shipping_fee_excl_tax"]
        SHIP_FEE_INCL["shipping_fee_incl_tax"]
    end
    
    subgraph "Payment_Fields"
        BILL_ADDR["billing_address"]
        PAY_METHOD["payment_method"]
        PAY_METHOD_NAME["payment_method_name"]
    end
    
    ITEMS --> TOTAL_QTY
    ITEMS --> TOTAL_WEIGHT
    ITEMS --> SUB_TOTAL
    ITEMS --> TAX_AMOUNT
    
    NO_SHIP --> SHIP_ADDR
    SHIP_ADDR --> SHIP_ZONE
    SHIP_ZONE --> SHIP_METHOD
    SHIP_METHOD --> SHIP_FEE_DRAFT
    SHIP_FEE_DRAFT --> SHIP_TAX_PCT
    SHIP_TAX_PCT --> SHIP_TAX_AMT
    SHIP_FEE_DRAFT --> SHIP_FEE_EXCL
    SHIP_FEE_EXCL --> SHIP_FEE_INCL
    
    TAX_AMOUNT --> TOTAL_TAX
    SHIP_TAX_AMT --> TOTAL_TAX
```

Sources: [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:17-743]()

## Dependency-Based Resolution Order

Field dependencies define a directed acyclic graph (DAG) that determines resolution order. The DataObject `build()` process topologically sorts fields and executes resolvers in dependency order.

### Key Dependency Chains

**Shipping Calculation Chain:**
```
items → total_weight → shipping_method → shipping_fee_draft → 
  shipping_fee_tax_percent → shipping_tax_amount → 
  shipping_fee_excl_tax → shipping_fee_incl_tax
```

**Tax Calculation Chain:**
```
items → tax_amount → total_tax_amount
shipping_tax_amount → total_tax_amount
```

**Total Calculation Chain:**
```
items → sub_total → shipping_method (validation)
items → sub_total_incl_tax
```

Sources: [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:103-148](), [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:338-345](), [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:648]()

## Identity and Metadata Fields

```mermaid
graph LR
    subgraph "registerCartBaseFields"
        CART_ID_DEF["cart_id resolver<br/>line 19-24"]
        UUID_DEF["uuid resolver<br/>line 27-36<br/>dependencies: cart_id"]
        CURRENCY_DEF["currency resolver<br/>line 39-45<br/>from config"]
        CREATED_DEF["created_at resolver<br/>line 48-55<br/>dependencies: cart_id"]
        UPDATED_DEF["updated_at resolver<br/>line 58-65<br/>dependencies: cart_id"]
        USER_IP_DEF["user_ip resolver<br/>line 68-73"]
        SID_DEF["sid resolver<br/>line 76-81"]
        STATUS_DEF["status resolver<br/>line 84-89<br/>returns: 1"]
    end
    
    CART_ID_DEF -->|"generates if null"| UUID_DEF
    CART_ID_DEF -->|"loads from DB"| CREATED_DEF
    CART_ID_DEF -->|"loads from DB"| UPDATED_DEF
```

**Identity Field Implementations:**

- **`cart_id`**: Returns the stored cart ID from the database [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:19-24]()
- **`uuid`**: Generates a UUID v4 without hyphens if not present, used for public cart identification [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:27-36]()
- **`currency`**: Retrieves the shop currency from configuration (default: 'USD') [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:39-45]()
- **`user_ip`** and **`sid`**: Pass through values for session tracking [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:68-81]()

Sources: [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:18-90]()

## Item Aggregation Fields

Item aggregation fields compute cart-level summaries by iterating over cart items:

```mermaid
graph TB
    ITEMS["items field<br/>line 720-742"]
    
    TOTAL_QTY["total_qty<br/>line 92-103<br/>Sum of item quantities"]
    TOTAL_WEIGHT["total_weight<br/>line 106-117<br/>Sum of (weight × qty)"]
    SUB_TOTAL["sub_total<br/>line 151-162<br/>Sum of line_total"]
    SUB_TOTAL_INCL["sub_total_incl_tax<br/>line 165-176<br/>Sum of line_total_incl_tax"]
    NO_SHIPPING["no_shipping_required<br/>line 179-187<br/>All items virtual?"]
    
    ITEMS -->|"this.getItems()"| TOTAL_QTY
    ITEMS -->|"this.getItems()"| TOTAL_WEIGHT
    ITEMS -->|"this.getItems()"| SUB_TOTAL
    ITEMS -->|"this.getItems()"| SUB_TOTAL_INCL
    ITEMS -->|"items.every()"| NO_SHIPPING
```

**Implementation Details:**

- **`total_qty`**: Iterates items and sums `parseInt(item.getData('qty'), 10)` [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:92-103]()
- **`total_weight`**: Calculates `weight * qty` for each item [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:106-117]()
- **`sub_total`**: Sums `item.getData('line_total')` and applies `toPrice()` for precision [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:151-162]()
- **`no_shipping_required`**: Returns `true` if all items have `no_shipping_required === true` [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:179-187]()

Sources: [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:92-187]()

## Shipping Field Resolution

Shipping fields implement a complex validation and calculation pipeline:

```mermaid
graph TB
    NO_SHIP["no_shipping_required"]
    SHIP_ADDR_ID["shipping_address_id<br/>line 231-240"]
    SHIP_ADDR["shipping_address<br/>line 243-267<br/>validateAddress()"]
    SHIP_ZONE["shipping_zone_id<br/>line 190-228<br/>Query shipping_zone"]
    
    SHIP_METHOD["shipping_method<br/>line 270-345<br/>Validate conditions"]
    SHIP_METHOD_NAME["shipping_method_name<br/>line 348-365"]
    
    SHIP_FEE_DRAFT["shipping_fee_draft<br/>line 368-467<br/>Calculate base fee"]
    SHIP_TAX_PCT["shipping_fee_tax_percent<br/>line 471-536<br/>Tax rate calculation"]
    SHIP_TAX_AMT["shipping_tax_amount<br/>line 539-565<br/>calculateTaxAmount()"]
    
    SHIP_FEE_EXCL["shipping_fee_excl_tax<br/>line 568-598"]
    SHIP_FEE_INCL["shipping_fee_incl_tax<br/>line 601-629"]
    
    NO_SHIP -->|"returns null if true"| SHIP_ADDR_ID
    SHIP_ADDR_ID -->|"load from cart_address"| SHIP_ADDR
    SHIP_ADDR -->|"query by country/province"| SHIP_ZONE
    SHIP_ZONE -->|"validate method"| SHIP_METHOD
    SHIP_METHOD -->|"load method name"| SHIP_METHOD_NAME
    SHIP_METHOD -->|"calculate cost"| SHIP_FEE_DRAFT
    SHIP_FEE_DRAFT -->|"get tax rates"| SHIP_TAX_PCT
    SHIP_TAX_PCT -->|"apply percentage"| SHIP_TAX_AMT
    SHIP_FEE_DRAFT -->|"split tax"| SHIP_FEE_EXCL
    SHIP_FEE_EXCL --> SHIP_FEE_INCL
    SHIP_TAX_AMT --> SHIP_FEE_INCL
```

### Shipping Zone Resolution

The `shipping_zone_id` resolver queries the `shipping_zone` and `shipping_zone_province` tables to find applicable zones based on the shipping address country and province [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:200-224](). If no zone is found, it sets an error: `this.setError('shipping_address', 'We do not ship to this address')` [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:220]().

### Shipping Method Validation

The `shipping_method` resolver performs multi-stage validation [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:270-345]():

1. Verifies shipping address and zone exist
2. Queries `shipping_method` and `shipping_zone_method` tables
3. Validates weight or price conditions:
   - **Weight-based**: `total_weight >= min && total_weight <= max`
   - **Price-based**: `sub_total >= min && sub_total <= max`
4. Returns `method.uuid` if valid, `null` with error otherwise

### Shipping Fee Calculation

The `shipping_fee_draft` resolver supports multiple calculation strategies [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:368-467]():

| Strategy | Implementation |
|----------|---------------|
| **Flat Rate** | Returns `shippingMethod.cost` directly |
| **API-based** | Calls `shippingMethod.calculate_api` endpoint with axios |
| **Weight-based** | Iterates `weight_based_cost` array sorted by `min_weight` |
| **Price-based** | Iterates `price_based_cost` array sorted by `min_price` |
| **Free Shipping Coupon** | Checks `coupon.free_shipping` flag, returns 0 |

### Shipping Tax Calculation

The `shipping_fee_tax_percent` resolver implements three tax strategies based on `defaultShippingTaxClassId` setting [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:471-536]():

1. **Tax Class ID > 0**: Looks up specific tax class rates
2. **Tax Class ID = 0**: Uses highest tax rate from cart items
3. **Tax Class ID = -1**: Uses proportional allocation based on item totals

Sources: [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:190-629]()

## Tax Field Resolution

```mermaid
graph TB
    ITEMS_TAX["Item tax_amount<br/>from items"]
    CART_TAX["tax_amount<br/>line 120-133<br/>Sum item taxes"]
    TAX_BEFORE_DISC["tax_amount_before_discount<br/>line 136-148"]
    
    SHIP_TAX_PCT["shipping_fee_tax_percent<br/>line 471-536"]
    SHIP_TAX_AMT["shipping_tax_amount<br/>line 539-565"]
    
    TOTAL_TAX["total_tax_amount<br/>line 640-648<br/>cart + shipping"]
    
    ITEMS_TAX -->|"sum"| CART_TAX
    ITEMS_TAX -->|"sum"| TAX_BEFORE_DISC
    SHIP_TAX_PCT -->|"calculateTaxAmount()"| SHIP_TAX_AMT
    
    CART_TAX --> TOTAL_TAX
    SHIP_TAX_AMT --> TOTAL_TAX
```

**Tax Field Implementations:**

- **`tax_amount`**: Aggregates `item.getData('tax_amount')` from all items [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:120-133]()
- **`tax_amount_before_discount`**: Aggregates pre-discount tax amounts for reporting [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:136-148]()
- **`shipping_tax_amount`**: Calls `calculateTaxAmount()` with percentage and base fee, respecting `pricing.tax.price_including_tax` config [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:539-565]()
- **`total_tax_amount`**: Sums cart and shipping tax amounts [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:640-648]()

Sources: [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:120-148](), [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:539-648]()

## Address Field Resolution

Address fields handle both guest checkout (transient addresses) and customer addresses (stored in `cart_address` table):

```mermaid
graph LR
    subgraph "Shipping_Address"
        SHIP_ADDR_ID["shipping_address_id<br/>line 231-240"]
        SHIP_ADDR["shipping_address<br/>line 243-267"]
        VALIDATE_SHIP["validateAddress()"]
        LOAD_SHIP["SELECT from cart_address"]
    end
    
    subgraph "Billing_Address"
        BILL_ADDR_ID["billing_address_id<br/>line 651-657"]
        BILL_ADDR["billing_address<br/>line 660-677"]
        VALIDATE_BILL["validateAddress()"]
        LOAD_BILL["SELECT from cart_address"]
    end
    
    SHIP_ADDR_ID -->|"if null"| VALIDATE_SHIP
    SHIP_ADDR_ID -->|"if exists"| LOAD_SHIP
    VALIDATE_SHIP --> SHIP_ADDR
    LOAD_SHIP --> SHIP_ADDR
    
    BILL_ADDR_ID -->|"if null"| VALIDATE_BILL
    BILL_ADDR_ID -->|"if exists"| LOAD_BILL
    VALIDATE_BILL --> BILL_ADDR
    LOAD_BILL --> BILL_ADDR
```

**Resolution Logic:**

Both `shipping_address` and `billing_address` follow the same pattern [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:243-267](), [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:660-677]():

1. If no address ID exists, validate the passed address object using `validateAddress(address)`
2. If address ID exists, load from `cart_address` table using `select().from('cart_address').where('cart_address_id', '=', id).load(pool)`
3. Shipping address returns `null` if `no_shipping_required` is true

Sources: [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:231-267](), [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:651-677]()

## Payment Method Field Resolution

Payment method fields integrate with the payment method registry system:

```mermaid
graph TB
    PAY_METHODS["getAvailablePaymentMethods()<br/>from registry"]
    
    PAY_METHOD["payment_method<br/>line 680-703<br/>Validate code"]
    PAY_METHOD_NAME["payment_method_name<br/>line 707-717<br/>Resolve name"]
    
    PAY_METHODS -->|"validate code"| PAY_METHOD
    PAY_METHODS -->|"find method"| PAY_METHOD_NAME
    
    PAY_METHOD -->|"dependency"| PAY_METHOD_NAME
```

**Payment Method Resolver Logic:**

The `payment_method` resolver [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:680-703]():

1. Calls `getAvailablePaymentMethods()` to retrieve registered payment methods
2. Checks if the provided `paymentMethod` code exists in available methods
3. Sets appropriate errors:
   - Method not available: `Payment method ${paymentMethod} is not available`
   - Method missing: `Payment method is required`
4. Returns the validated payment method code or `null`

**Payment Method Name Resolution:**

The `payment_method_name` resolver finds the method in the registry and returns its display name, falling back to the code if not found [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:707-717]().

Sources: [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:680-717](), [packages/evershop/src/modules/checkout/services/getAvailablePaymentMethods.ts:17-48]()

## Items Field Resolution

The `items` field implements special handling to manage cart item updates:

```mermaid
graph TB
    ITEMS_FIELD["items field resolver<br/>line 720-742"]
    
    TRIGGERED["this.getTriggeredField()"]
    REQUESTED["this.getRequestedValue()"]
    
    CHECK_TRIGGER{"triggeredField<br/>=== 'items'?"}
    CHECK_NEW{"!item.getId() &&<br/>!item.hasError()"}
    
    ITEMS_FIELD --> TRIGGERED
    ITEMS_FIELD --> REQUESTED
    TRIGGERED --> CHECK_TRIGGER
    
    CHECK_TRIGGER -->|"yes"| REQUESTED
    REQUESTED -->|"forEach item"| CHECK_NEW
    CHECK_NEW -->|"true: new item"| ADD_ITEM["Add to items array"]
    CHECK_NEW -->|"false: existing"| ADD_EXISTING["Add to items array"]
    
    CHECK_TRIGGER -->|"no"| RETURN_CURRENT["return this.getData('items')"]
```

**Item Resolution Logic:**

The items field has dependencies on `cart_id` and `currency` [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:741]() and implements conditional logic [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:722-738]():

1. Checks if the triggered field is `items` using `this.getTriggeredField()`
2. If triggered, processes `this.getRequestedValue()` to filter items:
   - New items without errors are added
   - Existing items are added regardless of error state
3. If not triggered, returns the current items array

This pattern allows the cart to handle item additions while preserving existing items during field recalculation.

Sources: [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:720-742]()

## Error Handling in Field Resolvers

Field resolvers use `this.setError(fieldKey, message)` to register validation errors:

| Field | Error Condition | Error Message |
|-------|----------------|---------------|
| `shipping_address` | No shipping zone found | "We do not ship to this address" |
| `shipping_method` | Invalid method conditions | "Shipping method is invalid" |
| `shipping_fee_excl_tax` | API calculation failed | Response message from API |
| `shipping_fee_excl_tax` | No calculation method | "Could not calculate shipping fee" |
| `payment_method` | Method not available | "Payment method {code} is not available" |
| `payment_method` | Method required | "Payment method is required" |

**Error Clearing:**

Resolvers clear errors by setting them to `undefined`:
```javascript
this.setError('shipping_address', undefined); // Clear error
this.setError('payment_method', undefined);   // Clear error
```

Errors are stored in the DataObject and accessible via `hasError()` and `getErrors()` methods, preventing order creation when present.

Sources: [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:220-223](), [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:330](), [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:424](), [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:459-461](), [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:688-701]()

## Extension Points for Custom Fields

Extensions can register additional cart fields by importing and extending the field registry. The system processes fields in the order they are registered, respecting the dependency graph.

**Extension Pattern:**

```javascript
// In extension bootstrap.js
import { addProcessor } from '@evershop/evershop/lib/util/registry.js';

addProcessor('cartFields', (fields) => {
  return fields.concat([
    {
      key: 'custom_fee',
      resolvers: [
        async function resolver() {
          // Custom calculation logic
          const subTotal = this.getData('sub_total');
          return subTotal * 0.05; // 5% custom fee
        }
      ],
      dependencies: ['sub_total']
    }
  ]);
});
```

**Payment Method Registration Example:**

The Stripe and PayPal modules demonstrate extension integration through payment method registration [packages/evershop/src/modules/stripe/bootstrap.js:55-74](), [packages/evershop/src/modules/paypal/bootstrap.js:19-38]():

```javascript
registerPaymentMethod({
  init: async () => ({
    code: 'stripe',
    name: await getSetting('stripeDisplayName', 'Stripe')
  }),
  validator: async () => {
    const stripeStatus = await getSetting('stripePaymentStatus', 0);
    return parseInt(stripeStatus, 10) === 1;
  }
});
```

This enables the `payment_method` field resolver to validate and accept extension-registered payment methods.

Sources: [packages/evershop/src/modules/stripe/bootstrap.js:55-74](), [packages/evershop/src/modules/paypal/bootstrap.js:19-38](), [packages/evershop/src/modules/checkout/services/getAvailablePaymentMethods.ts:55-59]()

## Field Resolution Flow Summary

```mermaid
graph TB
    START["Cart.build() triggered"]
    
    TOPO["Topological sort of fields<br/>based on dependencies"]
    
    RESOLVE_LOOP["For each field in sorted order"]
    
    CHECK_DEPS{"All dependencies<br/>resolved?"}
    
    EXEC_RESOLVER["Execute resolver function<br/>await resolver.call(cart, value)"]
    
    STORE_VALUE["Store resolved value<br/>in DataObject"]
    
    CHECK_ERROR{"Resolver set<br/>an error?"}
    
    NEXT_FIELD["Process next field"]
    
    COMPLETE["Resolution complete<br/>Cart data ready"]
    
    START --> TOPO
    TOPO --> RESOLVE_LOOP
    RESOLVE_LOOP --> CHECK_DEPS
    CHECK_DEPS -->|"yes"| EXEC_RESOLVER
    CHECK_DEPS -->|"no"| NEXT_FIELD
    EXEC_RESOLVER --> STORE_VALUE
    STORE_VALUE --> CHECK_ERROR
    CHECK_ERROR -->|"yes"| NEXT_FIELD
    CHECK_ERROR -->|"no"| NEXT_FIELD
    NEXT_FIELD -->|"more fields"| RESOLVE_LOOP
    NEXT_FIELD -->|"done"| COMPLETE
```

The field resolution system ensures that all cart properties are calculated consistently and in the correct order, with validation errors preventing invalid cart states from progressing to order creation. The dependency graph ensures that fields like `shipping_fee_incl_tax` are never calculated before their dependencies (`shipping_fee_draft`, `shipping_tax_amount`) are resolved.

Sources: [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:16-745]()

---

# Page: Checkout Flow and GraphQL API

# Checkout Flow and GraphQL API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/evershop/src/components/frontStore/cart/CartContext.tsx](packages/evershop/src/components/frontStore/cart/CartContext.tsx)
- [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx](packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx)
- [packages/evershop/src/components/frontStore/checkout/payment/BillingAddress.tsx](packages/evershop/src/components/frontStore/checkout/payment/BillingAddress.tsx)
- [packages/evershop/src/components/frontStore/checkout/shipment/ShippingMethods.tsx](packages/evershop/src/components/frontStore/checkout/shipment/ShippingMethods.tsx)
- [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx](packages/evershop/src/components/frontStore/customer/CustomerContext.tsx)
- [packages/evershop/src/components/frontStore/customer/LoginForm.tsx](packages/evershop/src/components/frontStore/customer/LoginForm.tsx)
- [packages/evershop/src/components/frontStore/customer/RegistrationForm.tsx](packages/evershop/src/components/frontStore/customer/RegistrationForm.tsx)
- [packages/evershop/src/components/frontStore/customer/address/addressForm/AddressForm.tsx](packages/evershop/src/components/frontStore/customer/address/addressForm/AddressForm.tsx)
- [packages/evershop/src/components/frontStore/customer/address/addressForm/Index.tsx](packages/evershop/src/components/frontStore/customer/address/addressForm/Index.tsx)
- [packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx](packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx)
- [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.graphql](packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.graphql)
- [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.resolvers.ts](packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.resolvers.ts)
- [packages/evershop/src/modules/checkout/pages/frontStore/checkout/Checkout.tsx](packages/evershop/src/modules/checkout/pages/frontStore/checkout/Checkout.tsx)
- [packages/evershop/src/modules/customer/api/createCustomer/[bodyParser]createCustomer.ts](packages/evershop/src/modules/customer/api/createCustomer/[bodyParser]createCustomer.ts)
- [packages/evershop/src/modules/customer/api/createCustomer/[context]bodyParser[auth].ts](packages/evershop/src/modules/customer/api/createCustomer/[context]bodyParser[auth].ts)
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.graphql](packages/evershop/src/modules/oms/graphql/types/Order/Order.graphql)
- [packages/evershop/src/modules/paypal/pages/frontStore/checkout/Paypal.tsx](packages/evershop/src/modules/paypal/pages/frontStore/checkout/Paypal.tsx)
- [packages/evershop/src/types/customerAddress.ts](packages/evershop/src/types/customerAddress.ts)

</details>



## Purpose and Scope

This document describes the checkout flow architecture and GraphQL API in Evershop. It covers the cart and checkout GraphQL schema, the React Context-based state management, the multi-step checkout process, and how payment methods integrate with the checkout flow.

For information about the Cart DataObject pattern and field resolution engine, see [Cart Service and DataObject Pattern](#4.2.1). For details on cart field calculations including taxes and discounts, see [Cart Field Resolution](#4.2.2). For coupon validation and discount calculators, see [Promotion System](#4.2.4).

---

## GraphQL Schema Overview

The checkout system exposes cart data through a GraphQL API defined in the `Cart.graphql` schema. The schema uses interfaces to allow both `Cart` and `Order` types to implement the same `ShoppingCart` interface.

### Core Types

| Type | Purpose | Key Fields |
|------|---------|------------|
| `ShoppingCart` (interface) | Common cart/order structure | `uuid`, `currency`, `items`, `grandTotal`, `taxAmount`, `discountAmount` |
| `Cart` (implements `ShoppingCart`) | Active shopping cart | `cartId`, `addItemApi`, `checkoutApi`, `availablePaymentMethods`, `availableShippingMethods` |
| `CartItem` (implements `ShoppingCartItem`) | Cart line item | `cartItemId`, `productId`, `qty`, `finalPrice`, `taxAmount`, `removeApi`, `updateQtyApi` |
| `CartAddress` (implements `Address`) | Cart shipping/billing address | `fullName`, `country`, `province`, `city`, `postcode` |

**Sources:** [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.graphql:1-199]()

### GraphQL Queries

The schema defines two primary queries:

```graphql
extend type Query {
  cart(id: String!): Cart
  myCart: Cart
}
```

- **`cart(id: String!)`** - Fetch a cart by UUID (typically for order confirmation pages)
- **`myCart`** - Fetch the current user's active cart based on session cookie

**Sources:** [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.graphql:195-198]()

---

## Cart GraphQL Query Structure

The following diagram shows the complete GraphQL query structure used by the frontend to fetch cart data:

```mermaid
graph TB
    Query["Query.myCart"]
    Cart["Cart Object"]
    
    subgraph "Cart Scalar Fields"
        ScalarFields["uuid<br/>currency<br/>customerId<br/>customerEmail<br/>coupon<br/>status<br/>noShippingRequired<br/>shippingMethod<br/>paymentMethod<br/>shippingNote"]
    end
    
    subgraph "Cart Price Fields"
        PriceFields["subTotal<br/>subTotalInclTax<br/>subTotalWithDiscount<br/>grandTotal<br/>taxAmount<br/>discountAmount<br/>shippingFeeExclTax<br/>shippingFeeInclTax"]
    end
    
    subgraph "Cart Items"
        Items["items[]"]
        ItemFields["cartItemId<br/>uuid<br/>productId<br/>productSku<br/>productName<br/>qty<br/>finalPrice<br/>taxAmount<br/>discountAmount<br/>lineTotal<br/>removeApi<br/>updateQtyApi<br/>errors[]"]
    end
    
    subgraph "Addresses"
        ShippingAddr["shippingAddress"]
        BillingAddr["billingAddress"]
        AddrFields["fullName<br/>telephone<br/>address1<br/>city<br/>country{code,name}<br/>province{code,name}<br/>postcode"]
    end
    
    subgraph "API Endpoints"
        APIs["addItemApi<br/>addPaymentMethodApi<br/>addShippingMethodApi<br/>addContactInfoApi<br/>addAddressApi<br/>checkoutApi<br/>applyCouponApi<br/>removeCouponApi"]
    end
    
    subgraph "Available Methods"
        AvailMethods["availablePaymentMethods[]<br/>availableShippingMethods[]"]
    end
    
    Query --> Cart
    Cart --> ScalarFields
    Cart --> PriceFields
    Cart --> Items
    Cart --> ShippingAddr
    Cart --> BillingAddr
    Cart --> APIs
    Cart --> AvailMethods
    Items --> ItemFields
    ShippingAddr --> AddrFields
    BillingAddr --> AddrFields
```

**Sources:** [packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx:63-161](), [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.graphql:149-193]()

---

## GraphQL Resolvers

The cart resolvers implement the GraphQL queries and field resolvers for cart data.

### Query Resolvers

| Resolver | Implementation | Description |
|----------|---------------|-------------|
| `Query.cart` | [getCartByUUID](#) | Fetches cart by UUID parameter |
| `Query.myCart` | [getMyCart](#) | Fetches cart by session cookie and customer ID |

### Field Resolvers

The `Cart` type includes computed field resolvers that inject API URLs:

| Field | Resolver | Returns |
|-------|----------|---------|
| `items` | [Cart.items]() | Array of cart items with `removeApi` and `updateQtyApi` injected |
| `shippingAddress` | [Cart.shippingAddress]() | Loads cart_address record by `shippingAddressId` |
| `billingAddress` | [Cart.billingAddress]() | Loads cart_address record by `billingAddressId` |
| `addItemApi` | [buildUrl](#)`('addCartItem')` | URL for adding items to cart |
| `addPaymentMethodApi` | [buildUrl](#)`('addCartPaymentMethod')` | URL for setting payment method |
| `addShippingMethodApi` | [buildUrl](#)`('addCartShippingMethod')` | URL for setting shipping method |
| `checkoutApi` | [buildUrl](#)`('cartCheckout')` | URL for placing order |

**Sources:** [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.resolvers.ts:9-95]()

---

## Frontend Context Architecture

The checkout system uses a hierarchical React Context pattern to manage state across the checkout flow.

```mermaid
graph TB
    Base["Base.tsx<br/>Application Root"]
    
    CustomerProvider["CustomerProvider<br/>packages/evershop/src/components/frontStore/customer/CustomerContext.tsx"]
    CartProvider["CartProvider<br/>packages/evershop/src/components/frontStore/cart/CartContext.tsx"]
    CheckoutProvider["CheckoutProvider<br/>packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx"]
    
    CheckoutPage["Checkout.tsx<br/>Checkout Page"]
    
    subgraph "Customer Context State"
        CustomerState["customer: Customer<br/>isLoading: boolean"]
    end
    
    subgraph "Customer Context Methods"
        CustomerMethods["login()<br/>logout()<br/>register()<br/>addAddress()<br/>updateAddress()<br/>deleteAddress()"]
    end
    
    subgraph "Cart Context State"
        CartState["data: CartData<br/>loading: boolean<br/>loadingStates: {...}<br/>syncStatus: {...}"]
    end
    
    subgraph "Cart Context Methods"
        CartMethods["addItem()<br/>removeItem()<br/>updateItem()<br/>addPaymentMethod()<br/>addShippingMethod()<br/>addShippingAddress()<br/>addBillingAddress()<br/>addContactInfo()<br/>applyCoupon()<br/>removeCoupon()"]
    end
    
    subgraph "Checkout Context State"
        CheckoutState["orderPlaced: boolean<br/>orderId: string<br/>checkoutData: CheckoutData<br/>registeredPaymentComponents"]
    end
    
    subgraph "Checkout Context Methods"
        CheckoutMethods["checkout()<br/>placeOrder()<br/>getPaymentMethods()<br/>getShippingMethods()<br/>registerPaymentComponent()"]
    end
    
    Base --> CustomerProvider
    CustomerProvider --> CartProvider
    CartProvider --> CheckoutPage
    CheckoutPage --> CheckoutProvider
    
    CustomerProvider --> CustomerState
    CustomerProvider --> CustomerMethods
    CartProvider --> CartState
    CartProvider --> CartMethods
    CheckoutProvider --> CheckoutState
    CheckoutProvider --> CheckoutMethods
```

**Sources:** [packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx:26-56](), [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx:278-610](), [packages/evershop/src/components/frontStore/cart/CartContext.tsx:402-1308](), [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:145-397]()

### Context Provider Hierarchy

The contexts are nested to provide cascading state access:

1. **CustomerProvider** - Outermost provider, manages authentication and customer data
2. **CartProvider** - Nested in CustomerProvider, manages cart state and operations
3. **CheckoutProvider** - Nested in checkout page, manages checkout-specific state

This hierarchy ensures customer data is available to cart operations, and cart data is available to checkout operations.

**Sources:** [packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx:36-55]()

---

## Cart Context API

The `CartContext` provides state and operations for managing the shopping cart.

### State Structure

```typescript
interface CartState {
  data: CartData;
  loading: boolean;
  loadingStates: {
    addingItem: boolean;
    removingItem: string | null;
    updatingItem: string | null;
    addingPaymentMethod: boolean;
    addingShippingMethod: boolean;
    addingShippingAddress: boolean;
    addingBillingAddress: boolean;
    addingContactInfo: boolean;
    applyingCoupon: boolean;
    removingCoupon: boolean;
    fetchingShippingMethods: boolean;
  };
  syncStatus: {
    syncing: boolean;
    synced: boolean;
    trigger?: string;
  };
}
```

**Sources:** [packages/evershop/src/components/frontStore/cart/CartContext.tsx:259-280]()

### Cart Operations

All cart operations follow the same pattern:

1. Set specific loading state
2. Make REST API call with retry logic
3. Call `syncCartWithServer()` to refetch cart via GraphQL
4. Clear loading state

| Method | REST Endpoint | Triggers GraphQL Sync |
|--------|--------------|----------------------|
| `addItem(sku, qty)` | `cart.addItemApi` | Yes, with trigger `CartSyncTrigger.ADD_ITEM` |
| `removeItem(itemId)` | `item.removeApi` | Yes, with trigger `CartSyncTrigger.REMOVE_ITEM` |
| `updateItem(itemId, qty)` | `item.updateQtyApi` | Yes, with trigger `CartSyncTrigger.UPDATE_ITEM` |
| `addPaymentMethod(code, name)` | `cart.addPaymentMethodApi` | Yes, with trigger `CartSyncTrigger.ADD_PAYMENT_METHOD` |
| `addShippingMethod(code, name)` | `cart.addShippingMethodApi` | Yes, with trigger `CartSyncTrigger.ADD_SHIPPING_METHOD` |
| `addShippingAddress(address)` | `cart.addAddressApi` | Yes, with trigger `CartSyncTrigger.ADD_SHIPPING_ADDRESS` |
| `addBillingAddress(address)` | `cart.addAddressApi` | Yes, with trigger `CartSyncTrigger.ADD_BILLING_ADDRESS` |
| `addContactInfo(email)` | `cart.addContactInfoApi` | Yes, with trigger `CartSyncTrigger.ADD_CONTACT_INFO` |
| `applyCoupon(code)` | `cart.applyCouponApi` | Yes, with trigger `CartSyncTrigger.APPLY_COUPON` |
| `removeCoupon()` | `cart.removeCouponApi` | Yes, with trigger `CartSyncTrigger.REMOVE_COUPON` |

**Sources:** [packages/evershop/src/components/frontStore/cart/CartContext.tsx:301-324](), [packages/evershop/src/components/frontStore/cart/CartContext.tsx:589-1105]()

### Cart Synchronization

The `syncCartWithServer()` method refetches the cart via GraphQL using the urql client:

```typescript
const syncCartWithServer = useCallback(
  async (trigger?: string): Promise<void> => {
    dispatch({
      type: 'SET_SYNC_STATUS',
      payload: { syncing: true, synced: false, trigger }
    });

    await refetchCart({ requestPolicy: 'network-only' });

    dispatch({
      type: 'SET_SYNC_STATUS',
      payload: { syncing: false, synced: true, trigger }
    });
  },
  [refetchCart]
);
```

**Sources:** [packages/evershop/src/components/frontStore/cart/CartContext.tsx:516-547]()

---

## Checkout Flow

The checkout flow is a multi-step process managed by the `CheckoutProvider` and `CheckoutContext`.

### Checkout Page Structure

```mermaid
graph TB
    CheckoutPage["Checkout.tsx<br/>Main Checkout Page"]
    CheckoutProvider["CheckoutProvider"]
    Form["React Hook Form"]
    
    ContactInfo["ContactInformation<br/>Email for guest checkout"]
    Shipment["Shipment<br/>Shipping address + method"]
    Payment["Payment<br/>Billing address + method"]
    CheckoutButton["CheckoutButton<br/>Submit order"]
    
    CartItems["CartItems<br/>Order summary"]
    CartTotalSummary["CartTotalSummary<br/>Price breakdown"]
    
    CheckoutPage --> CheckoutProvider
    CheckoutProvider --> Form
    Form --> ContactInfo
    Form --> Shipment
    Form --> Payment
    Form --> CheckoutButton
    CheckoutPage --> CartItems
    CheckoutPage --> CartTotalSummary
```

**Sources:** [packages/evershop/src/modules/checkout/pages/frontStore/checkout/Checkout.tsx:23-82]()

### Checkout Steps

The checkout process follows this sequence:

1. **Contact Information** - Guest users enter email; logged-in users see their email
2. **Shipment** - Select shipping address and shipping method
3. **Payment** - Select billing address and payment method
4. **Place Order** - Submit order via payment method's custom checkout button

Each step validates its data before proceeding to the next step.

**Sources:** [packages/evershop/src/modules/checkout/pages/frontStore/checkout/Checkout.tsx:44-52]()

### Checkout Context State

```typescript
interface CheckoutState {
  orderPlaced: boolean;
  orderId?: string;
  loadingStates: {
    placingOrder: boolean;
  };
  allowGuestCheckout: boolean;
  checkoutData: CheckoutData;
  registeredPaymentComponents: Record<string, PaymentMethodComponent>;
}
```

**Sources:** [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:50-82]()

### Checkout Methods

| Method | Description | Parameters |
|--------|-------------|------------|
| `checkout()` | Submit entire checkout in single API call | None - uses `checkoutData` from context |
| `placeOrder()` | Legacy method - expects cart data already saved | None - uses `cartId` |
| `getPaymentMethods()` | Get available payment methods from cart | None |
| `getShippingMethods(params?)` | Get shipping methods, optionally by address | `ShippingAddressParams` |
| `updateCheckoutData(data)` | Update checkout data in context | `Partial<CheckoutData>` |
| `registerPaymentComponent(code, component)` | Register payment UI components | `code: string, component: PaymentMethodComponent` |

**Sources:** [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:125-143](), [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:247-349]()

---

## Checkout Process Flow

The following diagram illustrates the complete checkout flow from cart to order:

```mermaid
sequenceDiagram
    participant User
    participant CheckoutPage as "Checkout.tsx"
    participant CheckoutContext as "CheckoutContext"
    participant CartContext as "CartContext"
    participant PaymentComponent as "Payment Component<br/>(Stripe/PayPal/etc)"
    participant REST as "REST API"
    participant GraphQL as "GraphQL API"
    
    User->>CheckoutPage: Navigate to checkout
    CheckoutPage->>GraphQL: Query myCart
    GraphQL-->>CheckoutPage: Cart with items, addresses, methods
    
    User->>CheckoutPage: Enter shipping address
    CheckoutPage->>CartContext: addShippingAddress(address)
    CartContext->>REST: POST addAddressApi
    REST-->>CartContext: Success
    CartContext->>GraphQL: Refetch myCart
    GraphQL-->>CartContext: Updated cart
    
    User->>CheckoutPage: Select shipping method
    CheckoutPage->>CartContext: addShippingMethod(code)
    CartContext->>REST: POST addShippingMethodApi
    REST-->>CartContext: Success
    CartContext->>GraphQL: Refetch myCart
    GraphQL-->>CartContext: Updated cart with shipping cost
    
    User->>CheckoutPage: Enter billing address
    CheckoutPage->>CartContext: addBillingAddress(address)
    CartContext->>REST: POST addAddressApi (type: billing)
    REST-->>CartContext: Success
    CartContext->>GraphQL: Refetch myCart
    GraphQL-->>CartContext: Updated cart
    
    User->>CheckoutPage: Select payment method
    CheckoutPage->>CheckoutContext: updateCheckoutData({paymentMethod})
    
    User->>CheckoutPage: Click checkout button
    CheckoutPage->>CheckoutContext: checkout()
    CheckoutContext->>REST: POST checkoutApi<br/>(all checkout data)
    REST-->>CheckoutContext: Order created {orderId}
    CheckoutContext->>CheckoutContext: SET_ORDER_PLACED
    
    CheckoutContext->>PaymentComponent: Render with orderPlaced=true
    PaymentComponent->>PaymentComponent: Handle payment flow<br/>(redirect, iframe, etc)
```

**Sources:** [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:277-325](), [packages/evershop/src/components/frontStore/cart/CartContext.tsx:589-1105]()

---

## Payment Method Integration

Payment methods integrate with the checkout flow through a component registry pattern.

### Payment Component Interface

```typescript
interface PaymentMethodComponent {
  nameRenderer: React.ComponentType<PaymentMethodRendererProps>;
  formRenderer: React.ComponentType<PaymentMethodRendererProps>;
  checkoutButtonRenderer: React.ComponentType<PaymentMethodRendererProps>;
}
```

Each payment method registers three React components:

1. **nameRenderer** - Displays payment method name and logo
2. **formRenderer** - Displays payment-specific form fields or instructions
3. **checkoutButtonRenderer** - Custom checkout button with payment branding

**Sources:** [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:24-32]()

### Payment Component Registration

Payment extensions register their components using `registerPaymentComponent()`:

```typescript
useEffect(() => {
  registerPaymentComponent('paypal', {
    nameRenderer: () => (
      <div className="flex items-center justify-between">
        <span>{paypalDisplayName}</span>
        <PaypalLogo />
      </div>
    ),
    formRenderer: () => (
      <div className="text-center">
        You will be redirected to PayPal...
      </div>
    ),
    checkoutButtonRenderer: () => {
      const { checkout } = useCheckoutDispatch();
      return (
        <button onClick={() => checkout()}>
          Pay with PayPal
        </button>
      );
    }
  });
}, [registerPaymentComponent]);
```

**Sources:** [packages/evershop/src/modules/paypal/pages/frontStore/checkout/Paypal.tsx:79-192]()

### Payment Flow After Order Creation

After `checkout()` creates an order, the payment component takes over:

```mermaid
graph TB
    CheckoutButton["CheckoutButton<br/>User clicks submit"]
    CheckoutMethod["checkout() method<br/>POST checkoutApi"]
    OrderCreated["Order Created<br/>orderPlaced = true<br/>orderId set"]
    
    PaymentComponent["Payment Component<br/>useEffect watches orderPlaced"]
    
    subgraph "Payment-Specific Flow"
        StripeFlow["Stripe:<br/>Show Stripe Elements<br/>Create payment intent"]
        PayPalFlow["PayPal:<br/>Create PayPal order<br/>Redirect to PayPal"]
        CODFlow["COD:<br/>Redirect to success"]
    end
    
    SuccessPage["Checkout Success Page"]
    
    CheckoutButton --> CheckoutMethod
    CheckoutMethod --> OrderCreated
    OrderCreated --> PaymentComponent
    
    PaymentComponent --> StripeFlow
    PaymentComponent --> PayPalFlow
    PaymentComponent --> CODFlow
    
    StripeFlow --> SuccessPage
    PayPalFlow --> SuccessPage
    CODFlow --> SuccessPage
```

**Sources:** [packages/evershop/src/modules/paypal/pages/frontStore/checkout/Paypal.tsx:46-77](), [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:277-325]()

---

## API Endpoints Summary

The checkout system uses these REST API endpoints:

| Route ID | HTTP Method | Purpose | Request Body |
|----------|-------------|---------|--------------|
| `addCartItem` | POST | Add item to cart | `{sku, qty}` |
| `removeCartItem` | DELETE | Remove item from cart | None |
| `updateCartItemQty` | PATCH | Update item quantity | `{qty, action}` |
| `addCartPaymentMethod` | POST | Set payment method | `{method_code, method_name}` |
| `addCartShippingMethod` | POST | Set shipping method | `{method_code, method_name}` |
| `addCartAddress` | POST | Add shipping/billing address | `{address, type}` |
| `addCartContactInfo` | POST | Set customer email | `{email}` |
| `cartCheckout` | POST | Place order | `{cart_id, ...checkoutData}` |

All endpoints return updated cart data, which triggers a GraphQL refetch via `syncCartWithServer()`.

**Sources:** [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.resolvers.ts:62-71](), [packages/evershop/src/components/frontStore/cart/CartContext.tsx:589-1105]()

---

## Guest vs. Authenticated Checkout

The checkout flow supports both guest and authenticated users:

### Guest Checkout

- User provides email via `ContactInformation` component
- Email saved to cart via `addContactInfo()` API
- Shipping/billing addresses saved to `cart_address` table
- Order created without `customer_id`

### Authenticated Checkout

- `CustomerContext` provides logged-in customer data
- Customer's saved addresses available in `customer.addresses`
- Email pre-filled from customer account
- Order created with `customer_id` linking to customer record

The `allowGuestCheckout` flag controls whether unauthenticated users can complete checkout.

**Sources:** [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:73-82](), [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:181-197]()

---

## Address Management

The checkout flow includes address forms for shipping and billing addresses.

### Address Form Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `CustomerAddressForm` | [packages/evershop/.../AddressForm.tsx]() | Main address form with all fields |
| `NameAndTelephone` | [packages/evershop/.../NameAndTelephone.tsx]() | Name and phone inputs |
| `ProvinceAndPostcode` | [packages/evershop/.../ProvinceAndPostcode.tsx]() | Province/state and postal code |

The form supports a `fieldNamePrefix` parameter to namespace fields (e.g., `shippingAddress.country` vs `billingAddress.country`).

**Sources:** [packages/evershop/src/components/frontStore/customer/address/addressForm/AddressForm.tsx:11-139](), [packages/evershop/src/components/frontStore/customer/address/addressForm/Index.tsx:20-50]()

### Billing Address Logic

The `BillingAddress` component provides a toggle to use shipping address as billing address:

```typescript
const [useSameAddress, setUseSameAddress] = useState(!noShippingRequired);

useEffect(() => {
  if (useSameAddress && shippingAddress) {
    updateCheckoutData({ billingAddress: shippingAddress });
  } else if (!useSameAddress) {
    setValue('billingAddress', billingAddress);
  }
}, [useSameAddress, checkoutData.shippingAddress]);
```

**Sources:** [packages/evershop/src/components/frontStore/checkout/payment/BillingAddress.tsx:48-66]()

---

## Shipping Methods

The `ShippingMethods` component displays available shipping methods and handles selection.

### Shipping Method Selection Flow

```mermaid
sequenceDiagram
    participant User
    participant ShippingMethods as "ShippingMethods Component"
    participant CheckoutContext as "CheckoutContext"
    participant CartContext as "CartContext"
    participant API as "REST API"
    
    User->>ShippingMethods: Enter shipping address
    ShippingMethods->>CheckoutContext: getShippingMethods({country, province})
    CheckoutContext->>CartContext: fetchAvailableShippingMethods()
    CartContext->>API: Query availableShippingMethods(country, province)
    API-->>CartContext: [methods with costs]
    CartContext-->>CheckoutContext: Updated methods
    CheckoutContext-->>ShippingMethods: Render methods
    
    User->>ShippingMethods: Select method
    ShippingMethods->>ShippingMethods: onSelect(method) callback
    ShippingMethods->>CartContext: addShippingMethod(code, name)
    CartContext->>API: POST addShippingMethodApi
    API-->>CartContext: Success
    CartContext-->>ShippingMethods: Cart updated with shipping cost
```

**Sources:** [packages/evershop/src/components/frontStore/checkout/shipment/ShippingMethods.tsx:45-210](), [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:209-238]()

### Shipping Method Display

The component shows:
- Method name and description
- Cost (with "FREE" badge if cost is 0)
- Loading skeleton while fetching
- Validation message if no method selected

**Sources:** [packages/evershop/src/components/frontStore/checkout/shipment/ShippingMethods.tsx:88-209]()

---

## Form State Management

The checkout uses `react-hook-form` for form state management.

### Form Setup

```typescript
const form = useForm({
  disabled: disabled,
  mode: 'onBlur',
  reValidateMode: 'onBlur',
  defaultValues: {}
});
```

The form is passed to `CheckoutProvider` and shared across all checkout steps.

**Sources:** [packages/evershop/src/modules/checkout/pages/frontStore/checkout/Checkout.tsx:27-33]()

### Form Field Registration

Checkout components register fields with prefixes:

- Shipping address: `shippingAddress.country`, `shippingAddress.city`, etc.
- Billing address: `billingAddress.country`, `billingAddress.city`, etc.
- Shipping method: `shippingMethod`
- Payment method: `paymentMethod`

**Sources:** [packages/evershop/src/components/frontStore/customer/address/addressForm/AddressForm.tsx:24-139]()

### Form Validation

The `checkout()` method triggers validation before submission:

```typescript
const isValid = await form.trigger(undefined, {
  shouldFocus: true
});
if (!isValid) {
  return;
}
```

**Sources:** [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:283-288]()

---

## Error Handling

The cart and checkout contexts provide comprehensive error handling.

### Cart Error State

```typescript
interface CartData {
  // ... other fields
  errors: CartError[];
  error: string | null;
}

interface CartError {
  field?: string;
  message: string;
  code?: string;
}
```

**Sources:** [packages/evershop/src/components/frontStore/cart/CartContext.tsx:144-256]()

### Error Display

Cart items can have validation errors displayed inline:

```typescript
interface CartItem {
  // ... other fields
  errors?: any[];
}
```

These errors are populated by cart field validators and displayed in the cart UI.

**Sources:** [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.graphql:143](), [packages/evershop/src/components/frontStore/cart/CartContext.tsx:45-123]()

---

## Loading States

The cart context tracks granular loading states for each operation:

| Loading State | Type | Purpose |
|--------------|------|---------|
| `addingItem` | `boolean` | Adding item to cart |
| `removingItem` | `string \| null` | Item ID being removed |
| `updatingItem` | `string \| null` | Item ID being updated |
| `addingPaymentMethod` | `boolean` | Setting payment method |
| `addingShippingMethod` | `boolean` | Setting shipping method |
| `addingShippingAddress` | `boolean` | Setting shipping address |
| `addingBillingAddress` | `boolean` | Setting billing address |
| `addingContactInfo` | `boolean` | Setting email |
| `applyingCoupon` | `boolean` | Applying coupon code |
| `removingCoupon` | `boolean` | Removing coupon |
| `fetchingShippingMethods` | `boolean` | Fetching shipping methods by address |

The overall `loading` state is computed as true if any specific loading state is active.

**Sources:** [packages/evershop/src/components/frontStore/cart/CartContext.tsx:262-274](), [packages/evershop/src/components/frontStore/cart/CartContext.tsx:353-365]()

---

# Page: Promotion System

# Promotion System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/evershop/src/components/frontStore/Coupon.tsx](packages/evershop/src/components/frontStore/Coupon.tsx)
- [packages/evershop/src/components/frontStore/cart/AddToCart.tsx](packages/evershop/src/components/frontStore/cart/AddToCart.tsx)
- [packages/evershop/src/components/frontStore/cart/ItemQuantity.tsx](packages/evershop/src/components/frontStore/cart/ItemQuantity.tsx)
- [packages/evershop/src/components/frontStore/cart/MiniCart.tsx](packages/evershop/src/components/frontStore/cart/MiniCart.tsx)
- [packages/evershop/src/components/frontStore/cart/ShoppingCartEmpty.tsx](packages/evershop/src/components/frontStore/cart/ShoppingCartEmpty.tsx)
- [packages/evershop/src/modules/checkout/services/cart/Cart.js](packages/evershop/src/modules/checkout/services/cart/Cart.js)
- [packages/evershop/src/modules/checkout/services/cart/DataObject.js](packages/evershop/src/modules/checkout/services/cart/DataObject.js)
- [packages/evershop/src/modules/checkout/services/cart/registerCartItemBaseFields.js](packages/evershop/src/modules/checkout/services/cart/registerCartItemBaseFields.js)
- [packages/evershop/src/modules/promotion/bootstrap.js](packages/evershop/src/modules/promotion/bootstrap.js)
- [packages/evershop/src/modules/promotion/services/couponValidator.js](packages/evershop/src/modules/promotion/services/couponValidator.js)
- [packages/evershop/src/modules/promotion/services/discountCalculator.js](packages/evershop/src/modules/promotion/services/discountCalculator.js)
- [packages/evershop/src/modules/promotion/services/registerDefaultCalculators.js](packages/evershop/src/modules/promotion/services/registerDefaultCalculators.js)
- [packages/evershop/src/modules/promotion/services/registerDefaultValidators.js](packages/evershop/src/modules/promotion/services/registerDefaultValidators.js)
- [packages/evershop/src/modules/tax/services/calculateTaxAmount.js](packages/evershop/src/modules/tax/services/calculateTaxAmount.js)
- [packages/evershop/src/modules/tax/services/registerCartItemTaxPercentField.js](packages/evershop/src/modules/tax/services/registerCartItemTaxPercentField.js)

</details>



## Purpose and Scope

The Promotion System provides coupon-based discount functionality for the Evershop e-commerce platform. It validates coupon eligibility based on configurable rules (date ranges, usage limits, customer criteria, cart requirements) and applies various discount types (percentage, fixed amount, product-specific, buy-X-get-Y) to cart items. The system integrates with the Cart Field Resolution engine (see [Cart Field Resolution](#4.2.2)) to recalculate cart totals when coupons are applied or removed.

For information about the broader cart architecture and DataObject pattern, see [Cart Service and DataObject Pattern](#4.2.1). For checkout flow integration, see [Checkout Flow and GraphQL API](#4.2.3).

---

## Architecture Overview

The Promotion System operates through two primary registries: `couponValidatorFunctions` and `discountCalculatorFunctions`. During module bootstrap, the promotion module registers cart fields for coupon data, default validators for eligibility checks, and default calculators for discount computation. Extensions can add custom validators and calculators by appending to these registries.

```mermaid
graph TB
    subgraph "Bootstrap Phase"
        BOOT["promotion/bootstrap.js"]
        LOADER["couponLoaderFunction"]
        VALIDATORS["couponValidatorFunctions"]
        CALCULATORS["discountCalculatorFunctions"]
    end
    
    subgraph "Cart Field Registration"
        CART_PROMO_FIELDS["registerCartPromotionFields"]
        ITEM_PROMO_FIELDS["registerCartItemPromotionFields"]
        CART["Cart DataObject"]
        ITEM["Item DataObject"]
    end
    
    subgraph "Validation Flow"
        VALIDATE["validateCoupon(cart, couponCode)"]
        LOAD_COUPON["Load coupon from DB"]
        RUN_VALIDATORS["Execute validator functions"]
        VALIDATOR_1["generalValidator"]
        VALIDATOR_2["timeUsedValidator"]
        VALIDATOR_3["customerGroupValidator"]
        VALIDATOR_N["..."]
    end
    
    subgraph "Calculation Flow"
        CALCULATE["calculateDiscount(cart, coupon)"]
        RUN_CALCS["Execute calculator functions"]
        CALC_1["percentageDiscountToEntireOrderCalculator"]
        CALC_2["fixedDiscountToEntireOrderCalculator"]
        CALC_3["discountToSpecificProductsCalculator"]
        CALC_4["buyXGetYCalculator"]
    end
    
    BOOT --> LOADER
    BOOT --> VALIDATORS
    BOOT --> CALCULATORS
    BOOT --> CART_PROMO_FIELDS
    BOOT --> ITEM_PROMO_FIELDS
    
    CART_PROMO_FIELDS --> CART
    ITEM_PROMO_FIELDS --> ITEM
    
    VALIDATE --> LOAD_COUPON
    LOAD_COUPON --> RUN_VALIDATORS
    RUN_VALIDATORS --> VALIDATOR_1
    RUN_VALIDATORS --> VALIDATOR_2
    RUN_VALIDATORS --> VALIDATOR_3
    RUN_VALIDATORS --> VALIDATOR_N
    
    CALCULATE --> RUN_CALCS
    RUN_CALCS --> CALC_1
    RUN_CALCS --> CALC_2
    RUN_CALCS --> CALC_3
    RUN_CALCS --> CALC_4
    
    CALC_1 --> ITEM
    CALC_2 --> ITEM
    CALC_3 --> ITEM
    CALC_4 --> ITEM
```

**Sources:** [packages/evershop/src/modules/promotion/bootstrap.js:1-39](), [packages/evershop/src/modules/promotion/services/couponValidator.js:1-34](), [packages/evershop/src/modules/promotion/services/discountCalculator.js:1-12]()

---

## Module Bootstrap and Registry Configuration

The promotion module's bootstrap file registers core processors and field definitions using the `addProcessor` API. The `couponLoaderFunction` processor loads coupon data from the database, while `couponValidatorFunctions` and `discountCalculatorFunctions` hold arrays of validation and calculation functions.

| Processor Key | Function | Priority | Purpose |
|---------------|----------|----------|---------|
| `couponLoaderFunction` | Anonymous function | 0 | Loads coupon from `coupon` table by code |
| `cartFields` | `registerCartPromotionFields` | 0 | Adds `coupon` and `discount_amount` fields to Cart |
| `cartItemFields` | `registerCartItemPromotionFields` | 11 | Adds `discount_amount` field to Item |
| `couponValidatorFunctions` | `registerDefaultValidators` | Default | Registers validation functions |
| `discountCalculatorFunctions` | `registerDefaultCalculators` | Default | Registers calculator functions |
| `couponCollectionFilters` | `registerDefaultCouponCollectionFilters` | 1 | Adds filters for coupon admin grid |

```mermaid
graph LR
    subgraph "bootstrap.js"
        AP1["addProcessor('couponLoaderFunction', ...)"]
        AP2["addProcessor('cartFields', registerCartPromotionFields)"]
        AP3["addProcessor('cartItemFields', registerCartItemPromotionFields)"]
        AP4["addProcessor('couponValidatorFunctions', registerDefaultValidators)"]
        AP5["addProcessor('discountCalculatorFunctions', registerDefaultCalculators)"]
    end
    
    subgraph "Registry Storage"
        REG["Global Processor Registry"]
    end
    
    subgraph "Field Definitions"
        CART_FIELDS["Cart Fields Array"]
        ITEM_FIELDS["Item Fields Array"]
    end
    
    AP1 --> REG
    AP2 --> REG
    AP3 --> REG
    AP4 --> REG
    AP5 --> REG
    
    REG --> CART_FIELDS
    REG --> ITEM_FIELDS
```

The `couponLoaderFunction` executes a simple query against the `coupon` table:

```javascript
// From bootstrap.js:14-19
async (couponCode) => {
  const coupon = await select()
    .from('coupon')
    .where('coupon', '=', couponCode)
    .load(pool);
  return coupon;
}
```

**Sources:** [packages/evershop/src/modules/promotion/bootstrap.js:11-39]()

---

## Coupon Validation System

The `validateCoupon` function orchestrates multiple validator functions to determine coupon eligibility. Each validator receives the `Cart` instance and coupon object, returning `true` if the condition is satisfied. All validators must pass for the coupon to be considered valid.

```mermaid
graph TD
    START["validateCoupon(cart, couponCode)"]
    GET_VALIDATORS["getValueSync('couponValidatorFunctions', [])"]
    LOAD["couponLoader(couponCode)"]
    CHECK_EXISTS{"coupon exists?"}
    LOOP["Loop through validators"]
    RUN_VALIDATOR["await validator(cart, coupon)"]
    CHECK_RESULT{"validator returns true?"}
    SET_FLAG_FALSE["flag = false"]
    ALL_PASS{"all validators passed?"}
    RETURN_TRUE["return true"]
    RETURN_FALSE["return false"]
    
    START --> GET_VALIDATORS
    GET_VALIDATORS --> LOAD
    LOAD --> CHECK_EXISTS
    CHECK_EXISTS -->|No| RETURN_FALSE
    CHECK_EXISTS -->|Yes| LOOP
    LOOP --> RUN_VALIDATOR
    RUN_VALIDATOR --> CHECK_RESULT
    CHECK_RESULT -->|No| SET_FLAG_FALSE
    CHECK_RESULT -->|Yes| LOOP
    SET_FLAG_FALSE --> LOOP
    LOOP --> ALL_PASS
    ALL_PASS -->|Yes| RETURN_TRUE
    ALL_PASS -->|No| RETURN_FALSE
```

**Sources:** [packages/evershop/src/modules/promotion/services/couponValidator.js:10-33]()

### Default Validators

The promotion module provides comprehensive default validators covering common e-commerce scenarios:

| Validator | Purpose | Key Logic |
|-----------|---------|-----------|
| `generalValidator` | Status, amount, date range | Checks `status === true`, `discount_amount > 0`, and date within `start_date` to `end_date` |
| `timeUsedValidator` | Usage limits | Verifies `used_time < max_uses_time_per_coupon` and per-customer usage via `customer_coupon_use` table |
| `customerGroupValidator` | Customer group restrictions | Compares `cart.getData('customer_group_id')` against `coupon.user_condition.customer_group` array |
| `subTotalValidator` | Minimum order value | Compares cart subtotal against `coupon.condition.order_total` |
| `minimumQtyValidator` | Minimum item quantity | Checks `cart.getData('total_qty') >= coupon.condition.order_qty` |
| `requiredProductByCategoryValidator` | Category requirements | Validates cart contains required category IDs with minimum quantities |
| `requiredProductByCollectionValidator` | Collection requirements | Queries `product_collection` table to verify collection membership |
| `requiredProductByAttributeGroupValidator` | Attribute group requirements | Checks item `group_id` fields against required attribute groups |
| `requiredProductByPriceValidator` | Price range requirements | Uses `eval()` to apply comparison operators (`>`, `>=`, `<`, `<=`, `=`, `!=`) |
| `requiredProductBySkuValidator` | SKU requirements | Validates presence or absence of specific SKUs |
| `customerEmailValidator` | Email whitelist | Checks `cart.getData('customer_email')` against `coupon.user_condition.emails` array |
| `customerPurchasesAmountValidator` | Previous purchase amount | Queries `order` table for customer's total `grand_total` with `payment_status = 'paid'` |

```mermaid
graph TB
    subgraph "General Validators"
        GEN["generalValidator"]
        TIME["timeUsedValidator"]
        CUST_GROUP["customerGroupValidator"]
    end
    
    subgraph "Cart Value Validators"
        SUBTOTAL["subTotalValidator"]
        MIN_QTY["minimumQtyValidator"]
    end
    
    subgraph "Product Requirement Validators"
        CAT["requiredProductByCategoryValidator"]
        COLL["requiredProductByCollectionValidator"]
        ATTR["requiredProductByAttributeGroupValidator"]
        PRICE["requiredProductByPriceValidator"]
        SKU["requiredProductBySkuValidator"]
    end
    
    subgraph "Customer Validators"
        EMAIL["customerEmailValidator"]
        PURCHASES["customerPurchasesAmountValidator"]
    end
    
    GEN -->|"checks status, amount, dates"| COUPON_DB[("coupon table")]
    TIME -->|"queries usage"| USAGE_DB[("customer_coupon_use table")]
    PURCHASES -->|"queries orders"| ORDER_DB[("order table")]
    COLL -->|"queries collections"| PC_DB[("product_collection table")]
```

**Sources:** [packages/evershop/src/modules/promotion/services/registerDefaultValidators.js:6-418]()

#### Validator Implementation Example

The `requiredProductByCategoryValidator` demonstrates the pattern for complex validation logic:

```javascript
// From registerDefaultValidators.js:103-149
async function requiredProductByCategoryValidator(cart, coupon) {
  let flag = true;
  const items = cart.getItems();
  const conditions = coupon.condition;
  const requiredProducts = conditions.required_products || [];
  
  for (let index = 0; index < requiredProducts.length; index += 1) {
    const condition = requiredProducts[index];
    const { operator } = condition;
    const { value } = condition;
    const minQty = parseInt(condition.qty, 10) || 1;
    let qty = 0;
    
    if (condition.key !== 'category') {
      continue;
    } else if (['IN', 'NOT IN'].includes(operator) && Array.isArray(value)) {
      const requiredCategoryIds = value.map((v) => parseInt(v.trim(), 10));
      if (operator === 'IN') {
        items.forEach((item) => {
          const categoryId = item.getData('category_id');
          if (requiredCategoryIds.includes(categoryId)) {
            qty += item.getData('qty');
          }
        });
      }
      // ... NOT IN logic
    }
    if (qty < minQty) {
      flag = false;
    }
  }
  return flag;
}
```

**Sources:** [packages/evershop/src/modules/promotion/services/registerDefaultValidators.js:103-149]()

---

## Discount Calculation System

The `calculateDiscount` function executes registered calculator functions in sequence. Each calculator examines the coupon's `discount_type` field, applies the appropriate discount logic, and calls `item.setData('discount_amount', value)` on matching cart items. The DataObject's `build()` process then recalculates dependent fields like `tax_amount` and `final_price`.

```mermaid
sequenceDiagram
    participant Client
    participant calculateDiscount
    participant Registry
    participant Calculator
    participant Item
    participant DataObject
    
    Client->>calculateDiscount: calculateDiscount(cart, couponCode)
    calculateDiscount->>Registry: getValueSync('discountCalculatorFunctions')
    calculateDiscount->>Registry: getValueSync('couponLoaderFunction')
    calculateDiscount->>Registry: couponLoader(couponCode)
    Registry-->>calculateDiscount: coupon object
    
    loop For each calculator
        calculateDiscount->>Calculator: calculator(cart, coupon)
        Calculator->>Calculator: Check discount_type
        alt Matches this calculator
            Calculator->>Item: setData('discount_amount', amount)
            Item->>DataObject: build()
            DataObject-->>Item: Recalculate all fields
        else Does not match
            Calculator-->>calculateDiscount: return false
        end
    end
    
    calculateDiscount-->>Client: Discounts applied
```

**Sources:** [packages/evershop/src/modules/promotion/services/discountCalculator.js:3-11]()

### Discount Types and Calculators

| Discount Type | Calculator Function | Application Logic |
|---------------|---------------------|-------------------|
| `percentage_discount_to_entire_order` | `percentageDiscountToEntireOrderCalculator` | Distributes percentage discount proportionally across all items based on line totals |
| `fixed_discount_to_entire_order` | `fixedDiscountToEntireOrderCalculator` | Distributes fixed amount proportionally across all items, capped at cart subtotal |
| `fixed_discount_to_specific_products` | `discountToSpecificProductsCalculator` | Applies fixed per-unit discount to matching products up to `maxQty` |
| `percentage_discount_to_specific_products` | `discountToSpecificProductsCalculator` | Applies percentage discount to matching products up to `maxQty` |
| `buy_x_get_y` | `buyXGetYCalculator` | Applies discount to Y units when X+Y units are purchased |

```mermaid
graph TB
    subgraph "Entire Order Calculators"
        PERC_ORDER["percentageDiscountToEntireOrderCalculator"]
        FIXED_ORDER["fixedDiscountToEntireOrderCalculator"]
        DISTRIBUTE["Distribute discount proportionally<br/>by line_total / sub_total"]
        LAST_ITEM["Last item gets remainder<br/>to fix rounding errors"]
    end
    
    subgraph "Specific Product Calculator"
        SPEC_PROD["discountToSpecificProductsCalculator"]
        FILTER["Filter items by target_products config"]
        FILTER_CAT["category IN/NOT IN"]
        FILTER_COLL["collection IN/NOT IN"]
        FILTER_ATTR["attribute_group IN/NOT IN"]
        FILTER_PRICE["price >, <, =, !="]
        FILTER_SKU["sku IN/NOT IN"]
        APPLY_DISCOUNT["Apply discount up to maxQty"]
    end
    
    subgraph "Buy X Get Y Calculator"
        BUY_X["buyXGetYCalculator"]
        MATCH_SKU["Match items by SKU"]
        CHECK_QTY["Check qty >= buy_qty + get_qty"]
        CALC_UNITS["discountableUnits = floor(qty / buy_qty) * get_qty"]
        APPLY_MAX_Y["Apply discount capped at max_y"]
    end
    
    PERC_ORDER --> DISTRIBUTE
    FIXED_ORDER --> DISTRIBUTE
    DISTRIBUTE --> LAST_ITEM
    
    SPEC_PROD --> FILTER
    FILTER --> FILTER_CAT
    FILTER --> FILTER_COLL
    FILTER --> FILTER_ATTR
    FILTER --> FILTER_PRICE
    FILTER --> FILTER_SKU
    FILTER --> APPLY_DISCOUNT
    
    BUY_X --> MATCH_SKU
    MATCH_SKU --> CHECK_QTY
    CHECK_QTY --> CALC_UNITS
    CALC_UNITS --> APPLY_MAX_Y
```

**Sources:** [packages/evershop/src/modules/promotion/services/registerDefaultCalculators.js:6-357]()

#### Proportional Distribution Algorithm

The order-wide discount calculators distribute the total discount amount proportionally to avoid rounding errors. The last item receives the remainder to ensure the sum equals the intended discount:

```javascript
// From registerDefaultCalculators.js:29-56
items.forEach((item, index) => {
  let sharedDiscount = 0;
  if (index === items.length - 1) {
    const precision = getConfig('pricing.precision', '2');
    const precisionFix = 10 ** precision;
    sharedDiscount =
      (cartDiscountAmount * precisionFix - distributedAmount * precisionFix) /
      precisionFix;
    sharedDiscount = parseFloat(sharedDiscount.toFixed(precision));
  } else {
    const lineTotal = priceIncludingTax
      ? item.getData('line_total_incl_tax')
      : item.getData('line_total');
    sharedDiscount = toPrice(
      (lineTotal * cartDiscountAmount) / cartSubTotal,
      0
    );
  }
  discounts[item.getId()] = sharedDiscount;
  distributedAmount += sharedDiscount;
});
```

**Sources:** [packages/evershop/src/modules/promotion/services/registerDefaultCalculators.js:29-56]()

#### Buy X Get Y Logic

The `buyXGetYCalculator` implements tiered discounts based on quantity thresholds:

```javascript
// From registerDefaultCalculators.js:295-355
configs.forEach((row) => {
  const sku = row.sku ?? null;
  const buyQty = parseInt(row.buy_qty, 10) || null;
  const getQty = parseInt(row.get_qty, 10) || null;
  const maxY = row.max_y.trim() ? Math.max(parseInt(row.max_y, 10), 0) : 10000000;
  const discount = row.discount ? parseFloat(row.discount) || 0 : 100;
  
  for (let i = 0; i < items.length; i += 1) {
    const item = items[i];
    if (item.getData('product_sku') === sku.trim() && 
        item.getData('qty') >= buyQty + getQty) {
      const discountPerUnit = toPrice(
        (discount * item.getData('final_price_incl_tax')) / 100
      );
      const discountAbleUnits = Math.floor(item.getData('qty') / buyQty) * getQty;
      let discountAmount;
      if (discountAbleUnits < maxY) {
        discountAmount = toPrice(discountAbleUnits * discountPerUnit);
      } else {
        discountAmount = toPrice(discountPerUnit * maxY);
      }
      discounts[item.getId()] = discountAmount;
    }
  }
});
```

**Sources:** [packages/evershop/src/modules/promotion/services/registerDefaultCalculators.js:295-355]()

---

## Integration with Cart Field Resolution

The promotion system integrates seamlessly with the cart field resolution engine by registering `discount_amount` fields on both `Cart` and `Item` DataObjects. When a calculator calls `item.setData('discount_amount', value)`, the DataObject's `build()` process recalculates dependent fields based on registered dependencies.

```mermaid
graph LR
    subgraph "Promotion Fields"
        COUPON["coupon field (Cart)"]
        DISCOUNT_CART["discount_amount field (Cart)"]
        DISCOUNT_ITEM["discount_amount field (Item)"]
    end
    
    subgraph "Dependent Fields"
        TAX_AMT["tax_amount field (Item)"]
        FINAL_PRICE["final_price field (Item)"]
        SUBTOTAL["sub_total field (Cart)"]
        GRAND_TOTAL["grand_total field (Cart)"]
    end
    
    subgraph "Calculation Flow"
        CALC["calculateDiscount()"]
        SET_DATA["item.setData('discount_amount', value)"]
        BUILD["item.build()"]
        RESOLVE["Resolve dependencies"]
    end
    
    CALC --> SET_DATA
    SET_DATA --> DISCOUNT_ITEM
    SET_DATA --> BUILD
    BUILD --> RESOLVE
    
    DISCOUNT_ITEM -->|dependency| TAX_AMT
    DISCOUNT_ITEM -->|dependency| FINAL_PRICE
    TAX_AMT -->|dependency| SUBTOTAL
    FINAL_PRICE -->|dependency| SUBTOTAL
    SUBTOTAL -->|dependency| GRAND_TOTAL
```

**Sources:** [packages/evershop/src/modules/checkout/services/cart/DataObject.js:22-55](), [packages/evershop/src/modules/checkout/services/cart/registerCartItemBaseFields.js:196-223]()

### Tax Recalculation After Discount

The `tax_amount` field resolver in `registerCartItemBaseFields.js` accounts for discounts when calculating tax:

```javascript
// From registerCartItemBaseFields.js:196-223
{
  key: 'tax_amount',
  resolvers: [
    async function resolver() {
      const priceIncludingTax = getConfig('pricing.tax.price_including_tax', false);
      const discountAmount = this.getData('discount_amount');
      const discountAmountPerUnit = discountAmount / this.getData('qty');
      const finalPricePerUnit = priceIncludingTax
        ? this.getData('final_price_incl_tax') - discountAmountPerUnit
        : this.getData('final_price') - discountAmountPerUnit;
      return calculateTaxAmount(
        this.getData('tax_percent'),
        finalPricePerUnit,
        this.getData('qty'),
        priceIncludingTax
      );
    }
  ],
  dependencies: ['discount_amount', 'tax_percent', 'final_price', 'final_price_incl_tax', 'qty']
}
```

**Sources:** [packages/evershop/src/modules/checkout/services/cart/registerCartItemBaseFields.js:196-223]()

---

## Coupon Data Model

The `coupon` table stores coupon configuration with the following key columns:

| Column | Type | Purpose |
|--------|------|---------|
| `coupon` | string | Unique coupon code |
| `status` | boolean | Active/inactive status |
| `discount_type` | string | One of: `percentage_discount_to_entire_order`, `fixed_discount_to_entire_order`, `fixed_discount_to_specific_products`, `percentage_discount_to_specific_products`, `buy_x_get_y` |
| `discount_amount` | decimal | Amount or percentage value |
| `start_date` | timestamp | Coupon validity start |
| `end_date` | timestamp | Coupon validity end |
| `max_uses_time_per_coupon` | integer | Global usage limit |
| `max_uses_time_per_customer` | integer | Per-customer usage limit |
| `used_time` | integer | Current usage count |
| `condition` | JSON | Cart requirements: `order_total`, `order_qty`, `required_products`, `customer_group` |
| `user_condition` | JSON | Customer requirements: `emails`, `purchased`, `customer_group` |
| `target_products` | JSON | Product targeting for specific discount types: `maxQty`, `products` array |
| `buyx_gety` | JSON | Buy X Get Y configuration array |

The `customer_coupon_use` table tracks per-customer usage:

| Column | Type | Purpose |
|--------|------|---------|
| `customer_id` | integer | Foreign key to customer |
| `coupon` | string | Coupon code |
| `used_time` | integer | Number of times used |

**Sources:** [packages/evershop/src/modules/promotion/services/registerDefaultValidators.js:44-53](), [packages/evershop/src/modules/promotion/services/registerDefaultCalculators.js:134-140]()

---

## Frontend Integration

The frontend provides a `Coupon` render prop component that handles coupon application and removal through the `CartContext`.

```mermaid
graph TB
    subgraph "Frontend Components"
        COUPON_COMP["Coupon.tsx<br/>Render Prop Component"]
        CART_CTX["CartContext"]
        DISPATCH["CartDispatch"]
    end
    
    subgraph "Component State"
        LOCAL_ERROR["localError"]
        APPLIED["appliedCoupon from cart.data"]
        CAN_APPLY["canApplyCoupon"]
        CAN_REMOVE["canRemoveCoupon"]
    end
    
    subgraph "Actions"
        APPLY_ACTION["applyCoupon(code)"]
        REMOVE_ACTION["removeCoupon()"]
        CLEAR_ERROR["clearError()"]
    end
    
    subgraph "Backend API"
        APPLY_ENDPOINT["POST /api/cart/apply-coupon"]
        REMOVE_ENDPOINT["POST /api/cart/remove-coupon"]
        VALIDATE["validateCoupon()"]
        CALCULATE["calculateDiscount()"]
    end
    
    COUPON_COMP --> CART_CTX
    CART_CTX --> DISPATCH
    CART_CTX --> APPLIED
    
    APPLIED --> CAN_APPLY
    APPLIED --> CAN_REMOVE
    
    APPLY_ACTION --> DISPATCH
    REMOVE_ACTION --> DISPATCH
    CLEAR_ERROR --> DISPATCH
    
    DISPATCH --> APPLY_ENDPOINT
    DISPATCH --> REMOVE_ENDPOINT
    
    APPLY_ENDPOINT --> VALIDATE
    VALIDATE --> CALCULATE
```

**Sources:** [packages/evershop/src/components/frontStore/Coupon.tsx:1-132]()

### Coupon Component Usage

The `Coupon` component exposes state and actions through a render prop pattern:

```typescript
// From Coupon.tsx:8-28
export interface CouponState {
  isLoading: boolean;
  error: string | null;
  appliedCoupon: string | null;
  canApplyCoupon: boolean;
  canRemoveCoupon: boolean;
  hasActiveCoupon: boolean;
}

export interface CouponActions {
  applyCoupon: (code: string) => Promise<void>;
  removeCoupon: () => Promise<void>;
  clearError: () => void;
}

export interface CouponProps {
  onApplySuccess?: (couponCode: string) => void;
  onRemoveSuccess?: () => void;
  onError?: (error: string) => void;
  children: (state: CouponState, actions: CouponActions) => React.ReactNode;
}
```

The component validates state before dispatching actions:

```typescript
// From Coupon.tsx:54-88
const applyCoupon = useCallback(
  async (code: string) => {
    if (!canApplyCoupon || !code.trim()) {
      const errorMsg = !cartState.data
        ? _('Cart is not initialized')
        : hasActiveCoupon
        ? _('A coupon is already applied')
        : _('Please enter a coupon code');
      
      setLocalError(errorMsg);
      onError?.(errorMsg);
      return;
    }
    
    try {
      setLocalError(null);
      cartDispatch.clearError();
      await cartDispatch.applyCoupon(code.trim());
      onApplySuccess?.(code.trim());
    } catch (error) {
      const errorMessage =
        error instanceof Error ? error.message : _('Failed to apply coupon');
      setLocalError(errorMessage);
      onError?.(errorMessage);
    }
  },
  [canApplyCoupon, cartState.data, hasActiveCoupon, cartDispatch, onApplySuccess, onError]
);
```

**Sources:** [packages/evershop/src/components/frontStore/Coupon.tsx:54-88]()

---

## Extensibility

The promotion system supports extension through processor registration. Custom validators and calculators can be added by appending to the respective registries in an extension's bootstrap file.

### Adding a Custom Validator

```javascript
// In extension bootstrap.js
addProcessor('couponValidatorFunctions', (validators) => {
  return validators.concat([
    async function customMinimumMarginValidator(cart, coupon) {
      // Custom validation logic
      const items = cart.getItems();
      let totalMargin = 0;
      items.forEach(item => {
        const cost = item.getData('product_cost'); // Assuming field exists
        const price = item.getData('final_price');
        totalMargin += (price - cost) * item.getData('qty');
      });
      const requiredMargin = coupon.custom_condition?.minimum_margin || 0;
      return totalMargin >= requiredMargin;
    }
  ]);
});
```

### Adding a Custom Calculator

```javascript
// In extension bootstrap.js
addProcessor('discountCalculatorFunctions', (calculators) => {
  return calculators.concat([
    async function customTieredDiscountCalculator(cart, coupon) {
      if (coupon.discount_type !== 'custom_tiered_discount') {
        return false;
      }
      
      const items = cart.getItems();
      const tiers = coupon.custom_tiers || []; // [{min_qty: 5, discount: 10}, ...]
      
      await Promise.all(
        items.map(async (item) => {
          const qty = item.getData('qty');
          const applicableTier = tiers
            .filter(t => qty >= t.min_qty)
            .sort((a, b) => b.min_qty - a.min_qty)[0];
          
          if (applicableTier) {
            const discount = toPrice(
              (applicableTier.discount * item.getData('final_price') * qty) / 100
            );
            await item.setData('discount_amount', discount);
          }
        })
      );
      
      return true;
    }
  ]);
});
```

**Sources:** [packages/evershop/src/modules/promotion/bootstrap.js:25-26]()

---

## Summary

The Promotion System implements a flexible, registry-based architecture for coupon validation and discount calculation. Validators enforce business rules through composable functions, while calculators apply discount logic and trigger cart field recalculation through the DataObject pattern. The system integrates with tax calculation, respects pricing configuration (`pricing.tax.price_including_tax`), and provides frontend components for user interaction. Extensions can add custom validators and calculators without modifying core code, maintaining the open-closed principle.

---

# Page: Order Management System

# Order Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/evershop/src/modules/catalog/graphql/types/Attribute/Attribute.admin.graphql](packages/evershop/src/modules/catalog/graphql/types/Attribute/Attribute.admin.graphql)
- [packages/evershop/src/modules/customer/graphql/types/Customer/Customer.admin.resolvers.js](packages/evershop/src/modules/customer/graphql/types/Customer/Customer.admin.resolvers.js)
- [packages/evershop/src/modules/graphql/services/graphqlMiddleware.js](packages/evershop/src/modules/graphql/services/graphqlMiddleware.js)
- [packages/evershop/src/modules/oms/api/cancelOrder/[context]borderParser[auth].js](packages/evershop/src/modules/oms/api/cancelOrder/[context]borderParser[auth].js)
- [packages/evershop/src/modules/oms/api/cancelOrder/cancelOrder.js](packages/evershop/src/modules/oms/api/cancelOrder/cancelOrder.js)
- [packages/evershop/src/modules/oms/api/cancelOrder/payloadSchema.json](packages/evershop/src/modules/oms/api/cancelOrder/payloadSchema.json)
- [packages/evershop/src/modules/oms/api/cancelOrder/route.json](packages/evershop/src/modules/oms/api/cancelOrder/route.json)
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.graphql](packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.graphql)
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js](packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js)
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js](packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js)
- [packages/evershop/src/modules/oms/graphql/types/Status/Status.graphql](packages/evershop/src/modules/oms/graphql/types/Status/Status.graphql)
- [packages/evershop/src/modules/oms/graphql/types/Status/Status.resolvers.js](packages/evershop/src/modules/oms/graphql/types/Status/Status.resolvers.js)
- [packages/evershop/src/modules/oms/migration/Version-1.0.1.js](packages/evershop/src/modules/oms/migration/Version-1.0.1.js)
- [packages/evershop/src/modules/oms/pages/admin/orderEdit/Activities.jsx](packages/evershop/src/modules/oms/pages/admin/orderEdit/Activities.jsx)
- [packages/evershop/src/modules/oms/pages/admin/orderEdit/Items.jsx](packages/evershop/src/modules/oms/pages/admin/orderEdit/Items.jsx)
- [packages/evershop/src/modules/oms/pages/admin/orderEdit/Payment.jsx](packages/evershop/src/modules/oms/pages/admin/orderEdit/Payment.jsx)
- [packages/evershop/src/modules/oms/pages/admin/orderEdit/TrackingButton.jsx](packages/evershop/src/modules/oms/pages/admin/orderEdit/TrackingButton.jsx)
- [packages/evershop/src/modules/promotion/graphql/types/Coupon/Coupon.admin.resolvers.js](packages/evershop/src/modules/promotion/graphql/types/Coupon/Coupon.admin.resolvers.js)
- [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js](packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js)

</details>



The Order Management System (OMS) in EverShop handles the entire lifecycle of customer orders, from creation to fulfillment and closure. This module manages order statuses, payment processing, shipment tracking, and related administrative functions that enable store owners to efficiently process customer orders.

For information about the checkout process that creates orders, see [Checkout System](#3.2).

## Table of Contents

1. [Order Lifecycle](#order-lifecycle)
2. [Order Status Management](#order-status-management)
3. [Data Model](#data-model)
4. [Administrative Functions](#administrative-functions)
5. [Order Activities and Logging](#order-activities-and-logging)
6. [Configuration](#configuration)
7. [API and GraphQL Integration](#api-and-graphql-integration)

## Order Lifecycle

Orders in EverShop follow a well-defined lifecycle, transitioning through multiple statuses based on payment processing and shipment fulfillment.

```mermaid
flowchart TB
    subgraph "Order Creation"
        Checkout["Checkout Process"] --> NewOrder["New Order Created"]
    end

    subgraph "Order Processing"
        NewOrder --> Processing["Processing"]
        Processing --> |"Payment Completed\nShipment Created"| Completed["Completed"]
        Processing --> |"User Cancels\nSystem Cancels"| Canceled["Canceled"]
    end

    subgraph "Order Finalization"
        Completed --> Closed["Closed"]
    end

    style NewOrder stroke-width:2px
    style Processing stroke-width:2px
    style Completed stroke-width:2px
    style Canceled stroke-width:2px
    style Closed stroke-width:2px
```

Sources: [packages/evershop/src/modules/oms/bootstrap.js:285-316](), [packages/evershop/src/modules/checkout/services/orderCreator.js:144-147]()

### Order Creation Process

Orders are created after the checkout process is completed:

```mermaid
sequenceDiagram
    participant Cart as "Cart System"
    participant Creator as "orderCreator"
    participant Validator as "Validation Services"
    participant DB as "Database Tables"
    participant Events as "Event System"
    
    Cart->>Creator: createOrder(cart)
    Creator->>Validator: Validate Cart
    Note over Validator: Check cart errors<br>Check if cart is empty<br>Validate shipping address<br>Validate shipping method
    
    Creator->>DB: Save Order
    Creator->>DB: Save Order Items
    Creator->>DB: Save Order Activity
    Creator->>DB: Disable Cart
    
    Creator->>Events: Emit Order Created Events
    
    Note over DB: Order status set to default<br>Payment status set to 'pending'<br>Shipment status set to 'pending'
```

Sources: [packages/evershop/src/modules/checkout/services/orderCreator.js:195-237]()

## Order Status Management

The OMS manages three interconnected status types:

1. **Order Status** - Overall order state
2. **Payment Status** - Payment processing state
3. **Shipment Status** - Fulfillment/delivery state

These three status types work together to determine the overall state of an order:

```mermaid
graph TD
    subgraph "Order Status Management"
        OrderStatus["Order Status"]
        PaymentStatus["Payment Status"]
        ShipmentStatus["Shipment Status"]
        
        PaymentStatus -->|"Affects"| OrderStatus
        ShipmentStatus -->|"Affects"| OrderStatus
    end
    
    subgraph "Order Status Values"
        New["New"]
        Processing["Processing"]
        Completed["Completed"]
        Canceled["Canceled"]
        Closed["Closed"]
    end
    
    subgraph "Payment Status Values"
        PendingPayment["Pending"]
        Paid["Paid"]
        PaymentCanceled["Canceled"]
    end
    
    subgraph "Shipment Status Values"
        PendingShipment["Pending"]
        Processing["Processing"]
        Shipped["Shipped"]
        Delivered["Delivered"]
        ShipmentCanceled["Canceled"]
    end
    
    OrderStatus --- New
    OrderStatus --- Processing
    OrderStatus --- Completed
    OrderStatus --- Canceled
    OrderStatus --- Closed
    
    PaymentStatus --- PendingPayment
    PaymentStatus --- Paid
    PaymentStatus --- PaymentCanceled
    
    ShipmentStatus --- PendingShipment
    ShipmentStatus --- Processing
    ShipmentStatus --- Shipped
    ShipmentStatus --- Delivered
    ShipmentStatus --- ShipmentCanceled
```

Sources: [packages/evershop/src/modules/oms/bootstrap.js:232-346](), [packages/evershop/src/modules/oms/services/updateOrderStatus.js:37-61]()

The mapping between payment/shipment statuses and order status is configured through the `psoMapping` configuration:

```
'pending:pending': 'new',
'pending:*': 'processing',
'paid:*': 'processing',
'paid:delivered': 'completed',
'canceled:*': 'processing',
'canceled:canceled': 'canceled'
```

Sources: [packages/evershop/src/modules/oms/bootstrap.js:318-325](), [packages/evershop/src/modules/oms/services/updateOrderStatus.js:37-61]()

### Status Update Process

When either payment or shipment status changes, the system automatically resolves the appropriate order status:

```mermaid
flowchart TD
    subgraph "Status Update Flow"
        UpdatePayment["Update Payment Status"] -->|"Hook"| ResolveOrder["Resolve Order Status"]
        UpdateShipment["Update Shipment Status"] -->|"Hook"| ResolveOrder
        ResolveOrder -->|"Use PSO Mapping"| ChangeOrderStatus["Change Order Status"]
        ChangeOrderStatus --> LogActivity["Log Activity"]
    end
```

Sources: [packages/evershop/src/modules/oms/bootstrap.js:362-387](), [packages/evershop/src/modules/oms/services/updateOrderStatus.js:93-125]()

## Data Model

The order data model consists of several interrelated tables:

```mermaid
erDiagram
    order ||--o{ order_item : contains
    order ||--o{ order_activity : logs
    order ||--o| shipment : has
    order ||--|| order_address : "shipping address"
    order ||--|| order_address : "billing address"
    
    order {
        int order_id
        string uuid
        string order_number
        string status
        string payment_status
        string shipment_status
        decimal grand_total
        string customer_email
        string shipping_method
        string payment_method
        timestamp created_at
    }
    
    order_item {
        int order_item_id
        int order_item_order_id
        int product_id
        string product_sku
        string product_name
        decimal qty
        decimal product_price
        decimal tax_amount
        decimal discount_amount
        decimal total
    }
    
    shipment {
        int shipment_id
        int shipment_order_id
        string carrier
        string tracking_number
        timestamp created_at
    }
    
    order_activity {
        int order_activity_id
        int order_activity_order_id
        string comment
        boolean customer_notified
        timestamp created_at
    }
    
    order_address {
        int order_address_id
        string full_name
        string telephone
        string country
        string province
        string city
        string address_1
    }
```

Sources: [packages/evershop/src/modules/checkout/migration/Version-1.0.0.js:109-268](), [packages/evershop/src/modules/oms/graphql/types/Order/Order.graphql:1-94]()

## Administrative Functions

### Order Cancellation

The OMS provides functionality to cancel orders, which includes:

1. Updating the payment status to "canceled"
2. Updating the shipment status to "canceled"
3. Adding a cancellation activity to the order log
4. Restocking products (if configured)

```mermaid
flowchart TD
    CancelButton["Cancel Button Component"] -->|"POST to cancelApi"| CancelEndpoint["Cancel Order Endpoint"]
    CancelEndpoint --> ValidateStatus["Validate Status"]
    ValidateStatus --> UpdateStatuses["Update Payment & Shipment Status"]
    UpdateStatuses --> LogCancellation["Log Cancellation"]
    UpdateStatuses --> RestockProducts["Restock Products"]
```

Sources: [packages/evershop/src/modules/oms/pages/admin/orderEdit/CancelButton.jsx:1-132](), [packages/evershop/src/modules/oms/services/cancelOrder.js:67-112]()

### Shipment Management

The system allows for creating shipments with carrier information and tracking numbers:

```mermaid
flowchart TD
    ShipButton["Ship Button Component"] -->|"POST to createShipmentApi"| CreateShipmentEndpoint["Create Shipment Endpoint"]
    CreateShipmentEndpoint --> CreateShipmentRecord["Create Shipment Record"]
    CreateShipmentRecord --> UpdateShipmentStatus["Update Shipment Status to 'shipped'"]
    UpdateShipmentStatus --> LogShipment["Log Shipment Activity"]
```

Sources: [packages/evershop/src/modules/oms/pages/admin/orderEdit/ShipButton.jsx:1-152](), [packages/evershop/src/modules/oms/api/createShipment/createShipment.js:21-100]()

## Order Activities and Logging

The system maintains a comprehensive log of all activities related to an order, including:

- Order creation
- Status changes
- Shipment creation
- Order cancellation

Each activity entry includes:
- A comment describing the activity
- Timestamp
- Whether the customer was notified

```mermaid
flowchart TD
    OrderEvent["Order Event"] -->|"Triggers"| ActivityLogger["Order Activity Logger"]
    ActivityLogger -->|"Inserts"| ActivityRecord["Activity Record"]
    ActivityRecord -->|"Displayed in"| ActivityTimeline["Order Activity Timeline"]
```

Sources: [packages/evershop/src/modules/oms/services/cancelOrder.js:57-65](), [packages/evershop/src/modules/oms/pages/admin/orderEdit/Activities.jsx:1-114]()

## Configuration

The OMS is highly configurable through the system configuration. Key configurations include:

1. **Order Statuses**: Define available order statuses, their visual representation, and allowed transitions
2. **Payment Statuses**: Configure payment status options and behaviors
3. **Shipment Statuses**: Define shipment status options and progression
4. **Status Mapping**: Configure how payment and shipment statuses combine to determine order status
5. **Shipping Carriers**: Define supported carriers and tracking URL formats

This configuration is initialized during the bootstrap process:

```javascript
const defaultOrderConfig = {
  order: {
    shipmentStatus: {
      pending: { name: 'Pending', badge: 'default', progress: 'incomplete', isDefault: true },
      // Additional shipment statuses...
    },
    paymentStatus: {
      pending: { name: 'Pending', badge: 'default', progress: 'incomplete', isDefault: true, isCancelable: true },
      // Additional payment statuses...
    },
    status: {
      new: { name: 'New', badge: 'default', progress: 'incomplete', isDefault: true, next: ['processing', 'canceled'] },
      // Additional order statuses...
    },
    psoMapping: {
      'pending:pending': 'new',
      // Additional mappings...
    },
    reStockAfterCancellation: true
  },
  carriers: {
    // Carrier configurations...
  }
}
```

Sources: [packages/evershop/src/modules/oms/bootstrap.js:14-348]()

## API and GraphQL Integration

The OMS exposes functionality through both RESTful APIs and GraphQL:

### REST APIs

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/orders/:id/cancel` | POST | Cancel an order |
| `/orders/:id/shipment` | POST | Create a shipment |
| `/orders/shipment/:id` | PUT | Update a shipment |
| `/orders/shipment/:id/delivered` | POST | Mark a shipment as delivered |

Sources: [packages/evershop/src/modules/oms/api/cancelOrder/route.json:1-5](), [packages/evershop/src/modules/oms/api/createShipment/createShipment.js:1-101]()

### GraphQL Schema

The OMS provides a rich GraphQL schema for querying order information:

```graphql
type Order implements ShoppingCart {
  orderId: ID!
  uuid: String!
  orderNumber: String!
  status: Status
  items: [OrderItem]
  shippingAddress: OrderAddress
  billingAddress: OrderAddress
  paymentStatus: PaymentStatus
  shipmentStatus: ShipmentStatus
  shipment: Shipment
  activities: [Activity]
  # Additional fields...
}

type Activity {
  orderActivityId: Int!
  comment: String
  customerNotified: Int!
  createdAt: DateTime
  updatedAt: DateTime
}

type Shipment {
  shipmentId: Int!
  uuid: String!
  carrier: String
  trackingNumber: String
  createdAt: DateTime!
  updatedAt: DateTime
}
```

Sources: [packages/evershop/src/modules/oms/graphql/types/Order/Order.graphql:1-134](), [packages/evershop/src/modules/oms/graphql/types/Status/Status.graphql:1-39]()

The GraphQL resolvers provide the necessary data access logic:

```javascript
module.exports = {
  Query: {
    order: async (_, { uuid }, { pool }) => {
      // Order fetching logic
    },
    shipmentStatusList: () => getConfig('oms.order.shipmentStatus', {}),
    paymentStatusList: () => getConfig('oms.order.paymentStatus', {})
  },
  Order: {
    items: async ({ orderId }, _, { pool }) => {
      // Items fetching logic
    },
    // Additional resolvers...
  }
}
```

Sources: [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:1-127](), [packages/evershop/src/modules/oms/graphql/types/Status/Status.resolvers.js:1-28]()

For admin-specific operations, additional GraphQL queries and mutations are provided:

```graphql
extend type Order {
  customerUrl: String
  editUrl: String!
  createShipmentApi: String!
  cancelApi: String!
}

extend type Query {
  orders(filters: [FilterInput]): OrderCollection
}
```

Sources: [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.graphql:1-15](), [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js:1-32]()

---

# Page: Order Lifecycle and Status

# Order Lifecycle and Status

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/evershop/src/modules/catalog/graphql/types/Attribute/Attribute.admin.graphql](packages/evershop/src/modules/catalog/graphql/types/Attribute/Attribute.admin.graphql)
- [packages/evershop/src/modules/customer/graphql/types/Customer/Customer.admin.resolvers.js](packages/evershop/src/modules/customer/graphql/types/Customer/Customer.admin.resolvers.js)
- [packages/evershop/src/modules/graphql/services/graphqlMiddleware.js](packages/evershop/src/modules/graphql/services/graphqlMiddleware.js)
- [packages/evershop/src/modules/oms/api/cancelOrder/[context]borderParser[auth].js](packages/evershop/src/modules/oms/api/cancelOrder/[context]borderParser[auth].js)
- [packages/evershop/src/modules/oms/api/cancelOrder/cancelOrder.js](packages/evershop/src/modules/oms/api/cancelOrder/cancelOrder.js)
- [packages/evershop/src/modules/oms/api/cancelOrder/payloadSchema.json](packages/evershop/src/modules/oms/api/cancelOrder/payloadSchema.json)
- [packages/evershop/src/modules/oms/api/cancelOrder/route.json](packages/evershop/src/modules/oms/api/cancelOrder/route.json)
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.graphql](packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.graphql)
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js](packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js)
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js](packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js)
- [packages/evershop/src/modules/oms/graphql/types/Status/Status.graphql](packages/evershop/src/modules/oms/graphql/types/Status/Status.graphql)
- [packages/evershop/src/modules/oms/graphql/types/Status/Status.resolvers.js](packages/evershop/src/modules/oms/graphql/types/Status/Status.resolvers.js)
- [packages/evershop/src/modules/oms/migration/Version-1.0.1.js](packages/evershop/src/modules/oms/migration/Version-1.0.1.js)
- [packages/evershop/src/modules/oms/pages/admin/orderEdit/Activities.jsx](packages/evershop/src/modules/oms/pages/admin/orderEdit/Activities.jsx)
- [packages/evershop/src/modules/oms/pages/admin/orderEdit/Items.jsx](packages/evershop/src/modules/oms/pages/admin/orderEdit/Items.jsx)
- [packages/evershop/src/modules/oms/pages/admin/orderEdit/Payment.jsx](packages/evershop/src/modules/oms/pages/admin/orderEdit/Payment.jsx)
- [packages/evershop/src/modules/oms/pages/admin/orderEdit/TrackingButton.jsx](packages/evershop/src/modules/oms/pages/admin/orderEdit/TrackingButton.jsx)
- [packages/evershop/src/modules/promotion/graphql/types/Coupon/Coupon.admin.resolvers.js](packages/evershop/src/modules/promotion/graphql/types/Coupon/Coupon.admin.resolvers.js)
- [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js](packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js)

</details>



## Purpose and Scope

This document explains the order lifecycle management system in Evershop's OMS (Order Management System) module. It covers the three-tier status tracking system (payment status, shipment status, and overall order status), status transitions triggered by payment webhooks and shipment updates, order activity logging, and order cancellation workflows.

For information about order creation from the checkout flow, see [Checkout Flow and GraphQL API](#4.2.3). For payment method integration details, see [Payment Method Registration](#5.1), [Stripe Integration](#5.2), and [PayPal Integration](#5.3).

---

## Order Status Architecture

Evershop implements a three-tier status system for comprehensive order tracking:

1. **Payment Status** - Tracks payment state (pending, authorized, paid, canceled)
2. **Shipment Status** - Tracks fulfillment state (unshipped, processing, shipped, delivered)
3. **Overall Order Status** - Derived status combining payment and shipment states

Each status type is configured in `oms.order` configuration with properties including display name, badge style, progress indicator, and operational flags.

### Status Configuration Structure

```mermaid
graph TB
    subgraph "Configuration System"
        CONFIG["oms.order config"]
        PAYMENT_CONF["paymentStatus config"]
        SHIPMENT_CONF["shipmentStatus config"]
        STATUS_CONF["status config"]
    end
    
    subgraph "Status Objects"
        PAYMENT_STATUS["PaymentStatus<br/>{name, code, badge,<br/>progress, isDefault,<br/>isCancelable}"]
        SHIPMENT_STATUS["ShipmentStatus<br/>{name, code, badge,<br/>progress, isDefault,<br/>isCancelable}"]
        ORDER_STATUS["Status<br/>{name, code, badge,<br/>progress}"]
    end
    
    subgraph "Database Tables"
        ORDER_TABLE["order table<br/>columns: payment_status,<br/>shipment_status, status"]
        SHIPMENT_TABLE["shipment table<br/>columns: tracking_number,<br/>carrier"]
        PAYMENT_TXN["payment_transaction table<br/>columns: transaction_id,<br/>amount, payment_action"]
    end
    
    CONFIG --> PAYMENT_CONF
    CONFIG --> SHIPMENT_CONF
    CONFIG --> STATUS_CONF
    
    PAYMENT_CONF --> PAYMENT_STATUS
    SHIPMENT_CONF --> SHIPMENT_STATUS
    STATUS_CONF --> ORDER_STATUS
    
    PAYMENT_STATUS --> ORDER_TABLE
    SHIPMENT_STATUS --> ORDER_TABLE
    SHIPMENT_STATUS --> SHIPMENT_TABLE
    PAYMENT_STATUS --> PAYMENT_TXN
    ORDER_STATUS --> ORDER_TABLE
```

**Sources:** [packages/evershop/src/modules/oms/graphql/types/Status/Status.graphql:1-40](), [packages/evershop/src/modules/oms/graphql/types/Status/Status.resolvers.js:1-28](), [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:58-99]()

---

## Payment Status Lifecycle

Payment status tracks the financial state of an order through its lifecycle. Status transitions are primarily driven by payment gateway webhooks.

### Payment Status States

| Status Code | Name | Description | Typical Trigger |
|-------------|------|-------------|-----------------|
| `pending` | Pending | Payment not yet processed | Order creation |
| `authorized` | Authorized | Payment authorized but not captured | Manual capture webhooks |
| `paid` | Paid | Payment completed | Payment success webhooks |
| `canceled` | Canceled | Payment canceled | Payment cancellation |
| `refunded` | Refunded | Payment refunded | Refund processing |

### Payment Status Transition Flow

```mermaid
stateDiagram-v2
    [*] --> pending: "Order created"
    pending --> authorized: "payment_intent.amount_capturable_updated<br/>(manual capture)"
    pending --> paid: "payment_intent.succeeded<br/>(auto capture)"
    pending --> canceled: "payment_intent.canceled"
    authorized --> paid: "Manual capture executed"
    authorized --> canceled: "Authorization expired"
    paid --> refunded: "Refund processed"
    canceled --> [*]
    refunded --> [*]
```

**Sources:** [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js:59-139]()

### Payment Status Updates via Webhooks

Payment status updates are triggered by payment gateway webhooks. The Stripe webhook handler demonstrates the pattern:

```mermaid
sequenceDiagram
    participant Stripe as "Stripe Gateway"
    participant Webhook as "stripeWebHook endpoint"
    participant UpdateService as "updatePaymentStatus()"
    participant DB as "PostgreSQL"
    participant ActivityLog as "addOrderActivityLog()"
    participant EventEmitter as "emit('order_placed')"
    
    Stripe->>Webhook: "POST webhook event<br/>(payment_intent.succeeded)"
    Webhook->>Webhook: "Verify signature"
    Webhook->>DB: "startTransaction()"
    Webhook->>DB: "SELECT order WHERE uuid"
    Webhook->>DB: "insertOnUpdate payment_transaction"
    Webhook->>UpdateService: "updatePaymentStatus(order_id, 'paid')"
    UpdateService->>DB: "UPDATE order SET payment_status"
    Webhook->>ActivityLog: "addOrderActivityLog(transaction_id)"
    Webhook->>EventEmitter: "emit('order_placed', order)"
    Webhook->>DB: "commit()"
    Webhook->>Stripe: "200 OK {received: true}"
```

The webhook handler in [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js:59-148]() processes three payment intent events:

1. **`payment_intent.succeeded`** - Sets status to `paid`, creates payment transaction, logs activity, emits `order_placed` event
2. **`payment_intent.amount_capturable_updated`** - Sets status to `authorized` for manual capture flows
3. **`payment_intent.canceled`** - Sets status to `canceled`

**Sources:** [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js:19-148](), [packages/evershop/src/modules/oms/services/updatePaymentStatus.js]()

---

## Shipment Status Lifecycle

Shipment status tracks the physical fulfillment state of an order from warehouse to customer delivery.

### Shipment Status States

Typical shipment status codes include:

| Status Code | Name | Description | Typical Trigger |
|-------------|------|-------------|-----------------|
| `unshipped` | Not Shipped | Order not yet shipped | Order creation |
| `processing` | Processing | Order being prepared | Warehouse pickup |
| `shipped` | Shipped | Order dispatched | Shipment creation |
| `delivered` | Delivered | Order received by customer | Carrier confirmation |

### Shipment Data Model

```mermaid
erDiagram
    order ||--o| shipment : "has"
    
    order {
        int order_id PK
        varchar shipment_status
        varchar status
    }
    
    shipment {
        int shipment_id PK
        int shipment_order_id FK
        varchar carrier
        varchar tracking_number
        varchar uuid
    }
```

**Sources:** [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:51-57](), [packages/evershop/src/modules/oms/pages/admin/orderEdit/TrackingButton.jsx:5-47]()

### Shipment Creation and Tracking

The system provides APIs for creating and updating shipments:

- **`createShipmentApi`** - Creates a new shipment record with carrier and tracking number
- **`updateShipmentApi`** - Updates existing shipment details
- **Carrier Tracking URLs** - Dynamically generated tracking links based on carrier configuration

The `TrackingButton` component in [packages/evershop/src/modules/oms/pages/admin/orderEdit/TrackingButton.jsx:5-31]() demonstrates carrier integration, replacing `{trackingNumber}` placeholders in carrier tracking URLs.

**Sources:** [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js:17-30](), [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.graphql:1-11]()

---

## Overall Order Status

The overall order status is derived from the combination of payment status and shipment status, providing a high-level view of order state.

### Status Resolution Logic

The `resolveOrderStatus()` function in the migration script demonstrates the resolution pattern:

```mermaid
graph TD
    INPUT["Input: payment_status,<br/>shipment_status"]
    RESOLVE["resolveOrderStatus()"]
    OUTPUT["Output: status code"]
    
    PAID{"payment_status<br/>== 'paid'?"}
    SHIPPED{"shipment_status<br/>== 'shipped'?"}
    DELIVERED{"shipment_status<br/>== 'delivered'?"}
    
    INPUT --> RESOLVE
    RESOLVE --> PAID
    PAID -->|"Yes"| SHIPPED
    PAID -->|"No"| PENDING["'pending'"]
    SHIPPED -->|"Yes"| COMPLETE["'complete'"]
    SHIPPED -->|"No"| DELIVERED
    DELIVERED -->|"Yes"| COMPLETE
    DELIVERED -->|"No"| PROCESSING["'processing'"]
    
    COMPLETE --> OUTPUT
    PROCESSING --> OUTPUT
    PENDING --> OUTPUT
```

**Sources:** [packages/evershop/src/modules/oms/migration/Version-1.0.1.js:1-32]()

### Status Display in UI

The admin order edit page displays all three status types with visual indicators:

```mermaid
graph LR
    subgraph "Order Edit Page Components"
        ITEMS["Items.jsx<br/>Shows shipment status"]
        PAYMENT["Payment.jsx<br/>Shows payment status"]
        ACTIVITIES["Activities.jsx<br/>Shows status history"]
    end
    
    subgraph "Status Resolution"
        STATUS_RESOLVER["Order.resolvers.js"]
        GET_CONFIG["getConfig('oms.order.*')"]
    end
    
    subgraph "Status Objects"
        STATUS_OBJ["{name, code,<br/>badge, progress}"]
        CIRCLE["Circle component<br/>badge variant"]
    end
    
    ITEMS --> STATUS_RESOLVER
    PAYMENT --> STATUS_RESOLVER
    STATUS_RESOLVER --> GET_CONFIG
    GET_CONFIG --> STATUS_OBJ
    STATUS_OBJ --> CIRCLE
```

The `Payment.jsx` component in [packages/evershop/src/modules/oms/pages/admin/orderEdit/Payment.jsx:13-41]() displays payment status with a colored `Circle` badge component, using the `badge` property from the status object (e.g., "success", "warning", "danger").

The `Items.jsx` component in [packages/evershop/src/modules/oms/pages/admin/orderEdit/Items.jsx:11-22]() displays shipment status similarly.

**Sources:** [packages/evershop/src/modules/oms/pages/admin/orderEdit/Payment.jsx:13-41](), [packages/evershop/src/modules/oms/pages/admin/orderEdit/Items.jsx:11-22](), [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:58-99]()

---

## Order Activities and Audit Trail

The order activity system maintains a complete audit trail of all order status changes, payment events, and administrative actions.

### Activity Data Structure

```mermaid
erDiagram
    order ||--o{ order_activity : "has"
    
    order {
        int order_id PK
    }
    
    order_activity {
        int order_activity_id PK
        int order_activity_order_id FK
        text comment
        int customer_notified
        timestamp created_at
    }
```

### Activity Creation Pattern

Activities are created through the `addOrderActivityLog()` service function, which is called during:

- **Payment status changes** - e.g., "Customer paid by using Stripe. Transaction ID: pi_xxx"
- **Shipment creation** - e.g., "Shipment created with tracking number xxx"
- **Order cancellation** - e.g., "Order canceled: [reason]"
- **Manual admin actions** - Any administrative updates to the order

Example from Stripe webhook in [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js:84-89]():

```
await addOrderActivityLog(
  order.order_id,
  `Customer paid by using Stripe. Transaction ID: ${paymentIntent.id}`,
  false,  // customer_notified flag
  connection
);
```

### Activity Display

The `Activities` component groups activities by date and displays them in reverse chronological order:

```mermaid
graph TD
    QUERY["GraphQL Query<br/>order.activities"]
    FETCH["Fetch activities<br/>ORDER BY order_activity_id DESC"]
    GROUP["Group by date<br/>DateTime.fromSQL().startOf('day')"]
    DISPLAY["Display grouped list<br/>with timestamps"]
    
    QUERY --> FETCH
    FETCH --> GROUP
    GROUP --> DISPLAY
```

**Sources:** [packages/evershop/src/modules/oms/pages/admin/orderEdit/Activities.jsx:7-73](), [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:42-50](), [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js:84-89]()

---

## Order Cancellation

The order cancellation system provides an API for administratively canceling orders with reason tracking.

### Cancellation API Flow

```mermaid
sequenceDiagram
    participant Admin as "Admin User"
    participant API as "POST /orders/:id/cancel"
    participant Service as "cancelOrder()"
    participant DB as "PostgreSQL"
    participant ActivityLog as "addOrderActivityLog()"
    
    Admin->>API: "POST {reason: 'Customer request'}"
    API->>API: "Validate payload schema"
    API->>Service: "cancelOrder(orderId, reason)"
    Service->>DB: "UPDATE order SET status"
    Service->>DB: "UPDATE order SET payment_status"
    Service->>ActivityLog: "Log cancellation with reason"
    ActivityLog->>DB: "INSERT order_activity"
    Service->>API: "Success"
    API->>Admin: "200 OK {data: {}}"
```

### Cancellation Endpoint

The cancellation API is defined in [packages/evershop/src/modules/oms/api/cancelOrder/route.json:1-6]():

- **Method:** POST
- **Path:** `/orders/:id/cancel`
- **Access:** private (admin only)
- **Payload:** `{reason: string}` (required)

The handler in [packages/evershop/src/modules/oms/api/cancelOrder/cancelOrder.js:4-21]() validates the reason parameter and delegates to the `cancelOrder()` service function.

### Cancellation Status Transitions

When an order is canceled:

1. **Payment status** may transition to `canceled` (if payment was pending or authorized)
2. **Shipment status** remains unchanged (orders cannot be canceled after shipping)
3. **Overall order status** transitions to `canceled`
4. **Activity log** records the cancellation reason and timestamp

**Sources:** [packages/evershop/src/modules/oms/api/cancelOrder/cancelOrder.js:1-21](), [packages/evershop/src/modules/oms/api/cancelOrder/route.json:1-6](), [packages/evershop/src/modules/oms/api/cancelOrder/payloadSchema.json:1-15]()

---

## GraphQL Status Queries

The GraphQL API exposes status information through multiple query types:

### Status List Queries

```graphql
query StatusQueries {
  # Get all payment statuses
  paymentStatusList {
    name
    code
    badge
    progress
    isDefault
    isCancelable
  }
  
  # Get all shipment statuses
  shipmentStatusList {
    name
    code
    badge
    progress
    isDefault
    isCancelable
  }
  
  # Get all overall order statuses
  statusList {
    name
    code
    badge
    progress
  }
}
```

### Order Status Fields

```graphql
query OrderWithStatus($uuid: String!) {
  order(uuid: $uuid) {
    orderId
    uuid
    
    # Payment status object
    paymentStatus {
      name
      code
      badge
      progress
    }
    
    # Shipment status object
    shipmentStatus {
      name
      code
      badge
      progress
    }
    
    # Overall order status object
    status {
      name
      code
      badge
      progress
    }
    
    # Related entities
    shipment {
      carrier
      trackingNumber
    }
    
    activities {
      comment
      customerNotified
      createdAt {
        value
        date
        time
      }
    }
  }
}
```

The status resolvers in [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:58-99]() fetch status configuration using `getConfig('oms.order.*')` and merge it with the status code from the database.

**Sources:** [packages/evershop/src/modules/oms/graphql/types/Status/Status.graphql:1-40](), [packages/evershop/src/modules/oms/graphql/types/Status/Status.resolvers.js:1-28](), [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:58-99]()

---

## Integration with Payment Gateways

Payment gateway integrations must implement webhook handlers that update order payment status appropriately.

### Required Webhook Events

Payment integrations should handle:

| Event | Action | Status Transition |
|-------|--------|-------------------|
| Payment success | Create transaction, update status to `paid` | `pending` → `paid` |
| Authorization | Create transaction, update status to `authorized` | `pending` → `authorized` |
| Capture | Update status to `paid` | `authorized` → `paid` |
| Cancellation | Update status to `canceled` | `pending/authorized` → `canceled` |
| Refund | Create refund transaction, update status | `paid` → `refunded` |

### Webhook Implementation Pattern

```mermaid
graph TB
    WEBHOOK["Webhook Handler<br/>[bodyJson]webhook.js"]
    VERIFY["Verify webhook signature"]
    TRANSACTION["START TRANSACTION"]
    LOAD_ORDER["SELECT order WHERE uuid"]
    CHECK_TXN["SELECT payment_transaction<br/>WHERE transaction_id"]
    UPDATE_STATUS["updatePaymentStatus()"]
    INSERT_TXN["insertOnUpdate payment_transaction"]
    ADD_LOG["addOrderActivityLog()"]
    EMIT_EVENT["emit('order_placed')"]
    COMMIT["COMMIT TRANSACTION"]
    
    WEBHOOK --> VERIFY
    VERIFY --> TRANSACTION
    TRANSACTION --> LOAD_ORDER
    LOAD_ORDER --> CHECK_TXN
    CHECK_TXN -->|"New transaction"| INSERT_TXN
    CHECK_TXN -->|"Existing transaction"| COMMIT
    INSERT_TXN --> UPDATE_STATUS
    UPDATE_STATUS --> ADD_LOG
    ADD_LOG --> EMIT_EVENT
    EMIT_EVENT --> COMMIT
```

The Stripe webhook handler in [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js:19-148]() demonstrates this pattern with proper transaction handling, duplicate detection, and event emission.

**Sources:** [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js:19-148]()

---

## Summary

The Evershop order lifecycle system provides comprehensive tracking through three independent status dimensions:

1. **Payment Status** - Tracks financial state, updated primarily via payment gateway webhooks
2. **Shipment Status** - Tracks fulfillment state, updated via shipment creation/update APIs
3. **Overall Order Status** - Derived status combining payment and shipment information

All status changes are logged in the order activity table, creating a complete audit trail. The configuration-based status system allows customization of status definitions, display properties, and operational flags without code changes.

**Sources:** [packages/evershop/src/modules/oms/graphql/types/Status/Status.graphql:1-40](), [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:1-136](), [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js:1-148]()

---

# Page: Order GraphQL API

# Order GraphQL API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/evershop/src/modules/catalog/graphql/types/Attribute/Attribute.admin.graphql](packages/evershop/src/modules/catalog/graphql/types/Attribute/Attribute.admin.graphql)
- [packages/evershop/src/modules/customer/graphql/types/Customer/Customer.admin.resolvers.js](packages/evershop/src/modules/customer/graphql/types/Customer/Customer.admin.resolvers.js)
- [packages/evershop/src/modules/graphql/services/graphqlMiddleware.js](packages/evershop/src/modules/graphql/services/graphqlMiddleware.js)
- [packages/evershop/src/modules/oms/api/cancelOrder/[context]borderParser[auth].js](packages/evershop/src/modules/oms/api/cancelOrder/[context]borderParser[auth].js)
- [packages/evershop/src/modules/oms/api/cancelOrder/cancelOrder.js](packages/evershop/src/modules/oms/api/cancelOrder/cancelOrder.js)
- [packages/evershop/src/modules/oms/api/cancelOrder/payloadSchema.json](packages/evershop/src/modules/oms/api/cancelOrder/payloadSchema.json)
- [packages/evershop/src/modules/oms/api/cancelOrder/route.json](packages/evershop/src/modules/oms/api/cancelOrder/route.json)
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.graphql](packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.graphql)
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js](packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js)
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js](packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js)
- [packages/evershop/src/modules/oms/graphql/types/Status/Status.graphql](packages/evershop/src/modules/oms/graphql/types/Status/Status.graphql)
- [packages/evershop/src/modules/oms/graphql/types/Status/Status.resolvers.js](packages/evershop/src/modules/oms/graphql/types/Status/Status.resolvers.js)
- [packages/evershop/src/modules/oms/migration/Version-1.0.1.js](packages/evershop/src/modules/oms/migration/Version-1.0.1.js)
- [packages/evershop/src/modules/oms/pages/admin/orderEdit/Activities.jsx](packages/evershop/src/modules/oms/pages/admin/orderEdit/Activities.jsx)
- [packages/evershop/src/modules/oms/pages/admin/orderEdit/Items.jsx](packages/evershop/src/modules/oms/pages/admin/orderEdit/Items.jsx)
- [packages/evershop/src/modules/oms/pages/admin/orderEdit/Payment.jsx](packages/evershop/src/modules/oms/pages/admin/orderEdit/Payment.jsx)
- [packages/evershop/src/modules/oms/pages/admin/orderEdit/TrackingButton.jsx](packages/evershop/src/modules/oms/pages/admin/orderEdit/TrackingButton.jsx)
- [packages/evershop/src/modules/promotion/graphql/types/Coupon/Coupon.admin.resolvers.js](packages/evershop/src/modules/promotion/graphql/types/Coupon/Coupon.admin.resolvers.js)
- [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js](packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js)

</details>



This document describes the GraphQL API for order management in Evershop, including queries, resolvers, and admin-specific extensions. The Order GraphQL API provides read access to order data, including order details, items, addresses, shipment information, and activity logs.

## Overview

The Order GraphQL API is the primary interface for querying order data in Evershop. It exposes order information through a structured GraphQL schema with resolvers that fetch data from the PostgreSQL database. The API includes:

- Public queries for fetching individual orders
- Admin-only queries for order collections and management URLs
- Status queries for payment, shipment, and order statuses
- Field resolvers for nested data (items, addresses, activities, shipments)

The GraphQL API is read-only for orders. Order creation happens through the checkout flow (see page 4.2.3), and order modifications (cancellation, shipments) use REST endpoints (see page 4.3.1).

**GraphQL API Request Flow**

```mermaid
flowchart LR
    Client["Client (Browser/Admin)"] --> Middleware["graphqlMiddleware"]
    Middleware --> Parse["parse(query)"]
    Parse --> Validate["validateSchema"]
    Validate --> Execute["execute()"]
    Execute --> Resolvers["Query/Field Resolvers"]
    Resolvers --> QueryBuilder["@evershop/postgres-query-builder"]
    QueryBuilder --> Database[("PostgreSQL")]
    Database --> Resolvers
    Resolvers --> Response["JSON Response"]
    Response --> Client
```

Sources:
- [packages/evershop/src/modules/graphql/services/graphqlMiddleware.js:1-41]()
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:1-136]()

## GraphQL Schema Types

The Order GraphQL API defines several types that structure order data:

**Core Order Types**

```mermaid
graph TB
    subgraph "Query Root"
        QueryOrder["Query.order(uuid)"]
        QueryOrders["Query.orders(filters)"]
        QueryStatusList["Query.statusList()"]
        QueryPaymentStatusList["Query.paymentStatusList()"]
        QueryShipmentStatusList["Query.shipmentStatusList()"]
    end
    
    subgraph "Order Type"
        Order["Order"]
        OrderFields["orderId, uuid, orderNumber<br/>status, paymentStatus, shipmentStatus<br/>grandTotal, subTotal, currency<br/>customerEmail, customerFullName"]
    end
    
    subgraph "Related Types"
        OrderItem["OrderItem[]<br/>productName, qty, finalPrice"]
        OrderAddress["OrderAddress<br/>fullName, country, city"]
        Activity["Activity[]<br/>comment, customerNotified"]
        Shipment["Shipment<br/>carrier, trackingNumber"]
        Status["Status<br/>name, code, badge, progress"]
    end
    
    QueryOrder --> Order
    QueryOrders --> OrderCollection["OrderCollection"]
    OrderCollection --> Order
    QueryStatusList --> Status
    QueryPaymentStatusList --> Status
    QueryShipmentStatusList --> Status
    
    Order --> OrderFields
    Order --> OrderItem
    Order --> OrderAddress
    Order --> Activity
    Order --> Shipment
    Order --> Status
```

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.graphql]()
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.graphql:1-15]()
- [packages/evershop/src/modules/oms/graphql/types/Status/Status.graphql:1-39]()

### Order Type

The `Order` type extends the `ShoppingCart` interface and represents a placed order with all its details:

| Field | Type | Description |
|-------|------|-------------|
| `orderId` | `ID!` | Internal order ID |
| `uuid` | `String!` | Public order UUID |
| `orderNumber` | `String!` | Human-readable order number |
| `status` | `Status` | Overall order status |
| `paymentStatus` | `PaymentStatus` | Payment-specific status |
| `shipmentStatus` | `ShipmentStatus` | Shipment-specific status |
| `items` | `[OrderItem]` | Order line items |
| `shippingAddress` | `OrderAddress` | Shipping address |
| `billingAddress` | `OrderAddress` | Billing address |
| `activities` | `[Activity]` | Order activity logs |
| `shipment` | `Shipment` | Shipment information |
| `grandTotal` | `Price!` | Total order amount |
| `subTotal` | `Price!` | Subtotal before tax/shipping |
| `currency` | `String!` | Order currency code |

Admin-specific fields (see [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.graphql:1-7]()):

| Field | Type | Description |
|-------|------|-------------|
| `editUrl` | `String!` | URL to order edit page |
| `createShipmentApi` | `String!` | API endpoint for shipment creation |
| `cancelApi` | `String!` | API endpoint for order cancellation |
| `customerUrl` | `String` | URL to customer edit page |

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.graphql]()
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.graphql:1-11]()

### OrderItem Type

The `OrderItem` type represents a single line item in an order:

| Field | Type | Description |
|-------|------|-------------|
| `orderItemId` | `ID!` | Line item ID |
| `productId` | `ID!` | Product ID |
| `productSku` | `String!` | Product SKU |
| `productName` | `String` | Product name |
| `productUrl` | `String` | Link to product edit page (admin) |
| `qty` | `Int!` | Quantity ordered |
| `productPrice` | `Price!` | Unit price |
| `finalPrice` | `Price!` | Final unit price after discounts |
| `discountAmount` | `Price!` | Per-item discount |
| `lineTotal` | `Price!` | Line total excluding tax |
| `lineTotalInclTax` | `Price!` | Line total including tax |
| `variantOptions` | `[VariantOption]` | Product variant selections |

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.graphql]()
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:110-134]()

### Status Types

Three status types provide status information with display metadata:

**Status (Order Status)**
```graphql
type Status {
  name: String
  code: String
  badge: String      # Color badge: success, warning, danger, default
  progress: String   # Progress state: complete, incomplete
}
```

**PaymentStatus**
```graphql
type PaymentStatus {
  name: String
  code: String
  badge: String
  progress: String
  isDefault: Boolean
  isCancelable: Boolean
}
```

**ShipmentStatus**
```graphql
type ShipmentStatus {
  name: String
  code: String
  badge: String
  progress: String
  isDefault: Boolean
  isCancelable: Boolean
}
```

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Status/Status.graphql:1-33]()

## Queries

The Order GraphQL API provides several root queries for fetching order data:

### Query.order

Fetches a single order by UUID. Available to both public users (with order access) and admin users.

**Schema:**
```graphql
order(uuid: String!): Order
```

**Example Query:**
```graphql
query {
  order(uuid: "550e8400-e29b-41d4-a716-446655440000") {
    orderId
    orderNumber
    status {
      name
      code
      badge
    }
    paymentStatus {
      name
      code
    }
    grandTotal {
      value
      text
    }
    items {
      productName
      qty
      finalPrice {
        value
        text
      }
    }
  }
}
```

**Resolver Implementation:**

The `Query.order` resolver uses `getOrdersBaseQuery()` to build a base query and filters by UUID:

```
Query.order: async (_, { uuid }, { pool }) => {
  const query = getOrdersBaseQuery();
  query.where('uuid', '=', uuid);
  const order = await query.load(pool);
  return order ? camelCase(order) : null;
}
```

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:8-18]()
- [packages/evershop/src/modules/oms/services/getOrdersBaseQuery.js]()

### Query.orders (Admin Only)

Fetches a collection of orders with filtering. This query is admin-only and returns an `OrderCollection` with pagination.

**Schema:**
```graphql
orders(filters: [FilterInput]): OrderCollection
```

**Example Query:**
```graphql
query {
  orders(filters: [
    {key: "order_number", operation: "like", value: "%10001%"}
  ]) {
    items {
      orderId
      orderNumber
      customerEmail
      grandTotal {
        value
        text
      }
      status {
        name
        badge
      }
      editUrl
    }
    total
    currentPage
  }
}
```

**Resolver Implementation:**

The `Query.orders` resolver uses the `OrderCollection` service to handle filtering and pagination:

```
Query.orders: async (_, { filters = [] }) => {
  const query = getOrdersBaseQuery();
  const root = new OrderCollection(query);
  await root.init(filters);
  return root;
}
```

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js:7-13]()
- [packages/evershop/src/modules/oms/services/OrderCollection.js]()

### Status List Queries

Three queries provide lists of available statuses with their configurations:

**Query.statusList**
```graphql
statusList: [Status]
```

Returns all order status configurations (new, processing, completed, canceled, closed).

**Query.paymentStatusList**
```graphql
paymentStatusList: [PaymentStatus]
```

Returns all payment status configurations (pending, paid, canceled).

**Query.shipmentStatusList**
```graphql
shipmentStatusList: [ShipmentStatus]
```

Returns all shipment status configurations (pending, processing, shipped, delivered, canceled).

**Example Query:**
```graphql
query {
  statusList {
    code
    name
    badge
    progress
  }
  paymentStatusList {
    code
    name
    badge
    isDefault
    isCancelable
  }
  shipmentStatusList {
    code
    name
    badge
    isDefault
    isCancelable
  }
}
```

**Resolver Implementation:**

Status list resolvers fetch configurations from `getConfig()`:

```
Query.statusList: () => {
  const statusList = getConfig('oms.order.status', {});
  return Object.keys(statusList).map((key) => ({
    ...statusList[key],
    code: key
  }));
}
```

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Status/Status.graphql:35-39]()
- [packages/evershop/src/modules/oms/graphql/types/Status/Status.resolvers.js:3-27]()

## Field Resolvers

The Order API uses field resolvers to fetch nested data and compute derived fields. These resolvers are executed when specific fields are requested in a query.

**Order Field Resolver Flow**

```mermaid
flowchart LR
    OrderQuery["order(uuid)"] --> OrderResolver["Query.order"]
    OrderResolver --> OrderData["Order base data"]
    OrderData --> FieldResolvers["Field Resolvers"]
    
    subgraph "Field Resolution"
        FieldResolvers --> Items["Order.items"]
        FieldResolvers --> ShipAddr["Order.shippingAddress"]
        FieldResolvers --> BillAddr["Order.billingAddress"]
        FieldResolvers --> Activities["Order.activities"]
        FieldResolvers --> ShipmentField["Order.shipment"]
        FieldResolvers --> StatusFields["Order.status<br/>Order.paymentStatus<br/>Order.shipmentStatus"]
    end
    
    Items --> ItemQuery["SELECT * FROM order_item"]
    ShipAddr --> AddrQuery1["SELECT * FROM order_address"]
    BillAddr --> AddrQuery2["SELECT * FROM order_address"]
    Activities --> ActQuery["SELECT * FROM order_activity"]
    ShipmentField --> ShipQuery["SELECT * FROM shipment"]
    StatusFields --> ConfigLookup["getConfig('oms.order.status')"]
```

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:20-99]()

### Order.items

Fetches all order items for the order:

```
items: async ({ orderId }, _, { pool }) => {
  const items = await select()
    .from('order_item')
    .where('order_item_order_id', '=', orderId)
    .execute(pool);
  return items.map((item) => camelCase(item));
}
```

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:21-27]()

### Order.shippingAddress and Order.billingAddress

Fetch shipping and billing addresses from the `order_address` table:

```
shippingAddress: async ({ shippingAddressId }, _, { pool }) => {
  const address = await select()
    .from('order_address')
    .where('order_address_id', '=', shippingAddressId)
    .load(pool);
  return address ? camelCase(address) : null;
}
```

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:28-40]()

### Order.activities

Fetches order activity logs sorted by most recent first:

```
activities: async ({ orderId }, _, { pool }) => {
  const query = select().from('order_activity');
  query.where('order_activity_order_id', '=', orderId);
  query.orderBy('order_activity_id', 'DESC');
  const activities = await query.execute(pool);
  return activities
    ? activities.map((activity) => camelCase(activity))
    : null;
}
```

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:42-50]()

### Order.shipment

Fetches shipment data if it exists:

```
shipment: async ({ orderId, uuid }, _, { pool }) => {
  const shipment = await select()
    .from('shipment')
    .where('shipment_order_id', '=', orderId)
    .load(pool);
  return shipment ? { ...camelCase(shipment), orderUuid: uuid } : null;
}
```

The `orderUuid` is added to enable the admin resolver to build the `updateShipmentApi` URL.

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:51-57]()

### Order.shipmentStatus, Order.paymentStatus, Order.status

These resolvers transform status codes into status objects with display metadata:

```
shipmentStatus: ({ shipmentStatus }) => {
  const statusList = getConfig('oms.order.shipmentStatus', {});
  const status = statusList[shipmentStatus] || {
    name: 'Unknown',
    code: shipmentStatus,
    badge: 'default',
    progress: 'incomplete'
  };

  return {
    ...status,
    code: shipmentStatus
  };
}
```

The status configuration is loaded from `config/default.json` and includes:
- `name`: Display name
- `badge`: Color variant (success, warning, danger, default)
- `progress`: Progress state (complete, incomplete)
- `isDefault`: Whether this is the default status
- `isCancelable`: Whether orders with this status can be canceled

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:58-99]()

### OrderItem.productUrl

Admin resolver that generates a link to the product edit page:

```
productUrl: async ({ productId }, _, { pool }) => {
  const product = await select()
    .from('product')
    .where('product_id', '=', productId)
    .load(pool);
  return product ? buildUrl('productEdit', { id: product.uuid }) : null;
}
```

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:111-117]()

### OrderItem.variantOptions

Parses the JSON-encoded variant options:

```
variantOptions: ({ variantOptions }) => {
  try {
    return JSON.parse(variantOptions || '[]').map((option) => ({
      ...camelCase(option),
      attributeId: parseInt(option.attribute_id, 10),
      optionId: parseInt(option.option_id, 10)
    }));
  } catch (error) {
    return [];
  }
}
```

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:124-134]()

### Customer.orders

Resolver for fetching orders belonging to a customer:

```
Customer: {
  orders: async ({ customerId }, _, { pool }) => {
    const orders = await select()
      .from('order')
      .where('order.customer_id', '=', customerId)
      .execute(pool);
    return orders.map((row) => camelCase(row));
  }
}
```

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:101-109]()

## Admin Extensions

The admin module extends the Order GraphQL schema with additional fields and resolvers for administrative operations. These extensions provide URLs for editing, creating shipments, and canceling orders.

**Admin-Specific Resolvers**

```mermaid
graph TB
    AdminQuery["Admin Client"] --> OrderQuery["order(uuid)"]
    OrderQuery --> BaseResolver["Order.resolvers.js"]
    BaseResolver --> AdminResolver["Order.admin.resolvers.js"]
    
    subgraph "Admin Field Resolvers"
        AdminResolver --> EditUrl["Order.editUrl"]
        AdminResolver --> ShipmentApi["Order.createShipmentApi"]
        AdminResolver --> CancelApi["Order.cancelApi"]
        AdminResolver --> CustomerUrl["Order.customerUrl"]
        AdminResolver --> ProductUrl["OrderItem.productUrl"]
        AdminResolver --> UpdateShipmentApi["Shipment.updateShipmentApi"]
    end
    
    EditUrl --> BuildUrl1["buildUrl('orderEdit')"]
    ShipmentApi --> BuildUrl2["buildUrl('createShipment')"]
    CancelApi --> BuildUrl3["buildUrl('cancelOrder')"]
    CustomerUrl --> CustomerLookup["SELECT * FROM customer"]
    ProductUrl --> ProductLookup["SELECT * FROM product"]
    UpdateShipmentApi --> BuildUrl4["buildUrl('updateShipment')"]
```

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js:1-31]()

### Order.editUrl

Generates the URL for editing an order in the admin panel:

```
editUrl: ({ uuid }) => buildUrl('orderEdit', { id: uuid })
```

Returns a URL like `/admin/orders/550e8400-e29b-41d4-a716-446655440000`.

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js:16]()

### Order.createShipmentApi

Generates the API endpoint URL for creating a shipment:

```
createShipmentApi: ({ uuid }) => buildUrl('createShipment', { id: uuid })
```

Returns a URL like `/api/orders/550e8400-e29b-41d4-a716-446655440000/shipment`.

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js:17]()

### Order.cancelApi

Generates the API endpoint URL for canceling an order:

```
cancelApi: ({ uuid }) => buildUrl('cancelOrder', { id: uuid })
```

Returns a URL like `/api/orders/550e8400-e29b-41d4-a716-446655440000/cancel`.

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js:18]()

### Order.customerUrl

Generates the URL to the customer edit page if the order has an associated customer:

```
customerUrl: async ({ customerId }, _, { pool }) => {
  const customer = await select()
    .from('customer')
    .where('customer_id', '=', customerId)
    .load(pool);
  return customer ? buildUrl('customerEdit', { id: customer.uuid }) : null;
}
```

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js:19-25]()

### Shipment.updateShipmentApi

Generates the API endpoint URL for updating a shipment:

```
updateShipmentApi: ({ orderUuid, uuid }) =>
  buildUrl('updateShipment', { order_id: orderUuid, shipment_id: uuid })
```

Returns a URL like `/api/orders/550e8400.../shipment/660e8400...`.

Sources:
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js:28-30]()

## Order Operations

### Order Creation

Orders are created from carts through the `createOrder` service:

```mermaid
flowchart TD
    Cart["Shopping Cart"] --> Validate["Validate Cart"]
    Validate --> SaveOrder["Save Order"]
    SaveOrder --> SaveItems["Save Order Items"]
    SaveItems --> SaveActivity["Create Activity Log"]
    SaveActivity --> DisableCart["Disable Cart"]
    
    subgraph "Order Creation Flow"
        Validate
        SaveOrder
        SaveItems
        SaveActivity
        DisableCart
    end
```

The service:
1. Validates the cart (items, shipping address, shipping method)
2. Creates the order record with initial payment and shipment statuses
3. Saves order items from cart items
4. Creates an initial activity log entry
5. Disables the cart to prevent further modifications

Sources:
- [packages/evershop/src/modules/checkout/services/orderCreator.js]()

### Order Cancellation

Order cancellation is handled by the `cancelOrder` service:

```mermaid
flowchart TD
    Request["Cancel Request"] --> Validate["Validate Cancellability"]
    Validate --> UpdatePayment["Update Payment Status"]
    UpdatePayment --> UpdateShipment["Update Shipment Status"]
    UpdateShipment --> ReStock["Restock Products"]
    ReStock --> LogActivity["Log Cancellation"]
    
    subgraph "Cancellation Flow"
        Validate
        UpdatePayment
        UpdateShipment
        ReStock
        LogActivity
    end
```

An order is cancelable only if both its payment status and shipment status are configured to allow cancellation.

Sources:
- [packages/evershop/src/modules/oms/services/cancelOrder.js]()
- [packages/evershop/src/modules/oms/pages/admin/orderEdit/CancelButton.jsx]()

### Status Management

The system provides three services for status management:

1. **updateOrderStatus**: Updates the overall order status based on payment and shipment statuses
2. **updatePaymentStatus**: Updates the payment status and triggers order status update
3. **updateShipmentStatus**: Updates the shipment status and triggers order status update

These services ensure that status changes are properly tracked and order status is always consistent with payment and shipment status.

Sources:
- [packages/evershop/src/modules/oms/services/updateOrderStatus.js]()
- [packages/evershop/src/modules/oms/services/updatePaymentStatus.js]()
- [packages/evershop/src/modules/oms/services/updateShipmentStatus.js]()
- [packages/evershop/src/modules/oms/bootstrap.js:361-387]()

## Order Activities

The system tracks all significant events in an order's lifecycle through the `order_activity` table. Each activity includes:

- A comment describing the action
- A flag indicating whether the customer was notified
- Timestamp information

Activities are displayed in the admin interface grouped by date:

```mermaid
flowchart TD
    subgraph "Activities Display"
        GroupByDate["Group by Date"]
        SortByTime["Sort by Time"]
        Display["Display with Notification Status"]
    end
    
    OrderEvent["Order Event"] --> CreateActivity["Create Activity Record"]
    CreateActivity --> ActivityTable["order_activity Table"]
    ActivityTable --> GroupByDate
    GroupByDate --> SortByTime
    SortByTime --> Display
```

Sources:
- [packages/evershop/src/modules/oms/pages/admin/orderEdit/Activities.jsx]()
- [packages/evershop/src/modules/checkout/migration/Version-1.0.0.js:154-171]()

## Configuration

The Order Management System is highly configurable through the `oms` configuration section:

### Status Configuration

```javascript
// Default order configuration example
const defaultOrderConfig = {
  order: {
    shipmentStatus: {
      pending: {
        name: 'Pending',
        badge: 'default',
        progress: 'incomplete',
        isDefault: true
      },
      // ... more statuses
    },
    paymentStatus: {
      pending: {
        name: 'Pending',
        badge: 'default',
        progress: 'incomplete',
        isDefault: true,
        isCancelable: true
      },
      // ... more statuses
    },
    status: {
      new: {
        name: 'New',
        badge: 'default',
        progress: 'incomplete',
        isDefault: true,
        next: ['processing', 'canceled']
      },
      // ... more statuses
    },
    psoMapping: {
      'pending:pending': 'new',
      // ... more mappings
    }
  }
};
```

Sources:
- [packages/evershop/src/modules/oms/bootstrap.js:14-348]()

## Conclusion

The Order API in EverShop provides a comprehensive set of tools for managing orders throughout their lifecycle. It offers both GraphQL and REST interfaces for different operations, a sophisticated status management system, and detailed activity tracking for audit purposes. The system is highly configurable and designed to handle the complexities of e-commerce order processing.

---

# Page: CMS and Widget System

# CMS and Widget System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/evershop/src/lib/webpack/util/parseGraphqlByFile.js](packages/evershop/src/lib/webpack/util/parseGraphqlByFile.js)
- [packages/evershop/src/lib/widget/tests/unit/widgetManager.test.js](packages/evershop/src/lib/widget/tests/unit/widgetManager.test.js)
- [packages/evershop/src/lib/widget/widgetManager.ts](packages/evershop/src/lib/widget/widgetManager.ts)
- [packages/evershop/src/modules/catalog/bootstrap.js](packages/evershop/src/modules/catalog/bootstrap.js)
- [packages/evershop/src/modules/cms/bootstrap.js](packages/evershop/src/modules/cms/bootstrap.js)
- [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js](packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js)
- [packages/evershop/src/modules/cms/pages/admin/widgetGrid/NewWidgetButton.tsx](packages/evershop/src/modules/cms/pages/admin/widgetGrid/NewWidgetButton.tsx)
- [packages/evershop/src/modules/cms/pages/admin/widgetNew/typeValidate.js](packages/evershop/src/modules/cms/pages/admin/widgetNew/typeValidate.js)
- [packages/evershop/src/modules/cms/services/widget/loadWidgetInstances.js](packages/evershop/src/modules/cms/services/widget/loadWidgetInstances.js)

</details>



## Purpose and Scope

The CMS and Widget System provides content management capabilities and a flexible widget framework for Evershop. Widgets are reusable, configurable content blocks that can be placed throughout the application in designated areas. The CMS module manages pages, widgets, and theme configuration.

This document covers widget registration, lifecycle, and management. For information about the Area component system and dynamic component loading, see [Component System and Areas](#7.2). For GraphQL schema details, see [GraphQL API Reference](#8).

**Sources:** [packages/evershop/src/modules/cms/bootstrap.js:1-240]()

---

## Widget Architecture Overview

```mermaid
graph TB
    subgraph "Bootstrap Phase"
        BOOTSTRAP["cms/bootstrap.js<br/>catalog/bootstrap.js"]
        REGISTER["registerWidget()"]
    end
    
    subgraph "Widget Manager"
        WM["WidgetManager class"]
        REGISTRY["widgets: Map<string, Widget>"]
        FROZEN["_isFrozen: boolean"]
    end
    
    subgraph "Widget Definition"
        WIDGET["Widget Interface"]
        TYPE["type: string"]
        NAME["name: string"]
        DESC["description: string"]
        SETTING["settingComponent: path"]
        COMP["component: path"]
        DEFAULTS["defaultSettings: object"]
        ENABLED["enabled: boolean"]
    end
    
    subgraph "Runtime"
        LOAD["loadWidgetInstances()"]
        DB[("widget table")]
        RENDER["Widget Components"]
    end
    
    BOOTSTRAP --> REGISTER
    REGISTER --> WM
    WM --> REGISTRY
    REGISTRY --> WIDGET
    WIDGET --> TYPE
    WIDGET --> NAME
    WIDGET --> DESC
    WIDGET --> SETTING
    WIDGET --> COMP
    WIDGET --> DEFAULTS
    WIDGET --> ENABLED
    
    LOAD --> DB
    DB --> RENDER
    REGISTRY --> LOAD
    
    WM --> FROZEN
```

**Diagram: Widget System Architecture**

The widget system consists of three main phases:

1. **Bootstrap Phase**: Modules register widgets during application startup
2. **Widget Manager**: Maintains a registry of widget definitions with validation
3. **Runtime Phase**: Loads widget instances from the database and renders them

**Sources:** [packages/evershop/src/lib/widget/widgetManager.ts:66-384](), [packages/evershop/src/modules/cms/bootstrap.js:157-215]()

---

## Widget Manager

The `WidgetManager` class maintains a central registry of all widget types. It enforces strict validation rules and prevents mutations after the first read operation.

### WidgetManager Class Structure

| Method | Purpose | Throws After Freeze |
|--------|---------|---------------------|
| `registerWidget(widget)` | Register a new widget type | Yes |
| `updateWidget(type, updates)` | Update properties of existing widget | Yes |
| `removeWidget(type)` | Remove a widget type | Yes |
| `getWidget(type)` | Retrieve a specific widget | No |
| `getAllWidgets()` | Get all widgets (freezes manager) | No |
| `hasWidget(type)` | Check if widget exists | No |

The manager becomes **frozen** (read-only) after calling `getAllWidgets()` or `getEnabledWidgets()`. This ensures widgets are registered only during the bootstrap phase.

**Sources:** [packages/evershop/src/lib/widget/widgetManager.ts:66-293]()

### Widget Definition Interface

```mermaid
classDiagram
    class Widget {
        +string type
        +string name
        +string description
        +string settingComponent
        +string component
        +object defaultSettings
        +boolean enabled
        +string settingComponentKey
        +string componentKey
    }
    
    class WidgetManager {
        -Map widgets
        -boolean _isFrozen
        +registerWidget(widget) boolean
        +updateWidget(type, updates) boolean
        +removeWidget(type) boolean
        +getWidget(type) Widget
        +getAllWidgets() Widget[]
        +hasWidget(type) boolean
        -_ensureMutable() void
    }
    
    WidgetManager "1" --> "*" Widget : manages
```

**Diagram: Widget Manager Class Structure**

Each widget must have:
- **type**: Unique identifier (alphanumeric and underscores only)
- **name**: Human-readable display name
- **description**: Brief description of widget purpose
- **settingComponent**: Path to React component for widget settings form
- **component**: Path to React component for rendering the widget
- **defaultSettings**: Default configuration object
- **enabled**: Boolean flag to enable/disable widget

**Sources:** [packages/evershop/src/lib/widget/widgetManager.ts:66-154]()

### Validation Rules

The widget manager enforces strict validation:

1. **Type Validation**: Must match `/^[a-zA-Z_][a-zA-Z0-9_]*$/` pattern
2. **Path Validation**: Both `component` and `settingComponent` must be:
   - Valid file paths to existing `.js` files
   - Base filename must start with uppercase letter
3. **Uniqueness**: Widget types must be unique
4. **Immutability**: No mutations allowed after first read

**Sources:** [packages/evershop/src/lib/widget/widgetManager.ts:15-64](), [packages/evershop/src/lib/widget/widgetManager.ts:108-154]()

---

## Widget Registration

Widgets are registered during the bootstrap phase using the `registerWidget()` function exported from the widget manager.

### Core CMS Widgets

```mermaid
graph LR
    subgraph "Core Widgets"
        TEXT["text_block<br/>Rich text content"]
        MENU["basic_menu<br/>Navigation links"]
        BANNER["banner<br/>Image with CTA"]
        SLIDER["simple_slider<br/>Image carousel"]
    end
    
    subgraph "Catalog Widget"
        PRODUCTS["collection_products<br/>Product list"]
    end
    
    subgraph "Components"
        TEXT_COMP["TextBlock.js<br/>TextBlockSetting.js"]
        MENU_COMP["BasicMenu.js<br/>BasicMenuSetting.js"]
        BANNER_COMP["Banner.js<br/>BannerSetting.js"]
        SLIDER_COMP["Slideshow.js<br/>SlideshowSetting.js"]
        PRODUCTS_COMP["CollectionProducts.js<br/>CollectionProductsSetting.js"]
    end
    
    TEXT --> TEXT_COMP
    MENU --> MENU_COMP
    BANNER --> BANNER_COMP
    SLIDER --> SLIDER_COMP
    PRODUCTS --> PRODUCTS_COMP
```

**Diagram: Built-in Widget Types**

**Sources:** [packages/evershop/src/modules/cms/bootstrap.js:157-215](), [packages/evershop/src/modules/catalog/bootstrap.js:139-157]()

### Registration Example

The CMS module registers widgets in its bootstrap file:

```javascript
registerWidget({
  type: 'text_block',
  settingComponent: path.resolve(
    CONSTANTS.MODULESPATH,
    'cms/components/TextBlockSetting.js'
  ),
  component: path.resolve(
    CONSTANTS.MODULESPATH,
    'cms/components/TextBlock.js'
  ),
  name: 'Text block',
  description: 'Add rich text content',
  defaultSettings: {
    className: 'page-width'
  },
  enabled: true
});
```

**Sources:** [packages/evershop/src/modules/cms/bootstrap.js:157-173]()

### Widget Types Summary

| Widget Type | Module | Purpose | Default Settings |
|-------------|--------|---------|------------------|
| `text_block` | cms | Rich text content editor | `{ className: 'page-width' }` |
| `basic_menu` | cms | Navigation menu with links | None |
| `banner` | cms | Image with call-to-action | None |
| `simple_slider` | cms | Rotating image carousel | None |
| `collection_products` | catalog | Display products from collection | `{ collection: null, count: 4, countPerRow: 4 }` |

**Sources:** [packages/evershop/src/modules/cms/bootstrap.js:157-215](), [packages/evershop/src/modules/catalog/bootstrap.js:139-157]()

---

## Widget Lifecycle

```mermaid
sequenceDiagram
    participant Bootstrap as "Bootstrap Phase"
    participant WM as "WidgetManager"
    participant DB as "widget table"
    participant Loader as "loadWidgetInstances()"
    participant GraphQL as "GraphQL Resolvers"
    participant UI as "React Components"
    
    Bootstrap->>WM: registerWidget(widget)
    WM->>WM: Validate & Store
    
    Note over WM: Manager becomes frozen<br/>after first read
    
    Loader->>WM: getEnabledWidgets()
    WM->>Loader: Return enabled widgets
    
    Loader->>DB: SELECT * FROM widget<br/>WHERE status='t'<br/>AND type IN (...)
    DB->>Loader: Widget instances
    
    GraphQL->>Loader: widgetTypes query
    Loader->>GraphQL: Widget type definitions
    
    GraphQL->>UI: Widget data with settings
    UI->>UI: Render widget components
```

**Diagram: Widget Lifecycle Flow**

**Sources:** [packages/evershop/src/modules/cms/services/widget/loadWidgetInstances.js:1-50](), [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js:24-49]()

### Loading Widget Instances

The `loadWidgetInstances()` function retrieves widget instances from the database based on the current route:

**Route-based filtering:**
- **Storefront routes**: Only loads widgets with `status = 't'` (active) that match the route
- **Admin routes**: Special handling for widget edit/new pages
- **widgetEdit**: Loads single widget by UUID
- **widgetNew**: Returns default settings for new widget creation

**Sources:** [packages/evershop/src/modules/cms/services/widget/loadWidgetInstances.js:7-50]()

### Widget Instance Structure

Widget instances stored in the database include:

| Field | Type | Purpose |
|-------|------|---------|
| `uuid` | UUID | Unique identifier |
| `type` | string | Widget type (references registered widget) |
| `area` | string | Target area ID for placement |
| `status` | boolean | Active/inactive status |
| `settings` | JSONB | Widget-specific configuration |
| `sort_order` | integer | Display order within area |
| `route` | JSONB | Array of route IDs where widget appears |

**Sources:** [packages/evershop/src/modules/cms/services/widget/loadWidgetInstances.js:42-49]()

---

## Widget Settings and GraphQL Integration

Widgets can access dynamic data through GraphQL queries using special helper functions that are processed during the build phase.

### getWidgetSetting() Function

The `getWidgetSetting()` function allows widget components to reference their own settings:

```javascript
// Example usage in a widget component
export const query = `
  query Query {
    collection: collection(id: getWidgetSetting("collection")) {
      collectionId
      name
      products {
        items {
          productId
          name
        }
      }
    }
  }
`;
```

During the webpack build process, `parseGraphqlByFile()` transforms these calls:

1. Extracts the function call with its parameter
2. Encodes the parameter as base64
3. Replaces with a placeholder: `"getWidgetSetting_<base64>"`
4. At runtime, the placeholder is replaced with the actual widget setting value

**Sources:** [packages/evershop/src/lib/webpack/util/parseGraphqlByFile.js:37-42](), [packages/evershop/src/lib/webpack/util/parseGraphqlByFile.js:197-201]()

### GraphQL Query Processing

```mermaid
graph TB
    subgraph "Build Time"
        SOURCE["Widget Component<br/>with query export"]
        PARSER["parseGraphqlByFile()"]
        TRANSFORM["Transform getWidgetSetting()<br/>to placeholder"]
        BUNDLE["Webpack Bundle"]
    end
    
    subgraph "Runtime"
        INSTANCE["Widget Instance<br/>with settings"]
        RESOLVE["Replace placeholders<br/>with actual values"]
        EXECUTE["Execute GraphQL query"]
        DATA["Widget data"]
    end
    
    SOURCE --> PARSER
    PARSER --> TRANSFORM
    TRANSFORM --> BUNDLE
    
    BUNDLE --> RESOLVE
    INSTANCE --> RESOLVE
    RESOLVE --> EXECUTE
    EXECUTE --> DATA
```

**Diagram: Widget GraphQL Query Processing**

**Sources:** [packages/evershop/src/lib/webpack/util/parseGraphqlByFile.js:8-224]()

---

## CMS Pages

The CMS module manages content pages alongside widgets. Pages are stored in the `cms_page` table and integrate with the URL rewriting system.

### Page Collection Filters

CMS pages support filtering through registered processors:

```javascript
// Register default page collection filters
addProcessor(
  'cmsPageCollectionFilters',
  registerDefaultPageCollectionFilters,
  1
);

// Add pagination filters
addProcessor(
  'cmsPageCollectionFilters',
  (filters) => [...filters, ...defaultPaginationFilters],
  2
);
```

The `cmsPageCollectionFilters` processor provides extensible filtering for:
- Search by name/URL key
- Status filtering (active/inactive)
- Pagination (limit, offset)
- Sorting

**Sources:** [packages/evershop/src/modules/cms/bootstrap.js:217-227]()

### Configuration Schema

The CMS bootstrap extends the configuration schema with theme settings:

```javascript
addProcessor('configurationSchema', (schema) => {
  merge(schema, {
    properties: {
      themeConfig: {
        type: 'object',
        properties: {
          logo: {
            type: 'object',
            properties: {
              alt: { type: 'string' },
              src: { type: 'string', format: 'uri-reference' },
              width: { type: 'integer' },
              height: { type: 'integer' }
            }
          },
          headTags: {
            // Links, metas, scripts, bases
          }
        }
      }
    }
  });
  return schema;
});
```

**Sources:** [packages/evershop/src/modules/cms/bootstrap.js:12-133]()

---

## GraphQL API

The widget system exposes a comprehensive GraphQL API for querying widget types and instances.

### Widget Queries

```mermaid
graph TB
    subgraph "Widget Queries"
        TYPES["widgetTypes<br/>List all enabled types"]
        TYPE["widgetType(code)<br/>Get specific type"]
        WIDGETS["widgets(filters)<br/>Widget instances collection"]
        WIDGET["widget(id)<br/>Single instance"]
    end
    
    subgraph "Special Widget Resolvers"
        TEXT_W["textWidget(text, className)<br/>Text block resolver"]
        BANNER_W["bannerWidget(...)<br/>Banner resolver"]
        SLIDER_W["slideshowWidget(...)<br/>Slideshow resolver"]
        MENU_W["basicMenuWidget(settings)<br/>Menu resolver"]
    end
    
    subgraph "Data Sources"
        WM_DATA["getEnabledWidgets()"]
        DB_DATA["widget table"]
        URL_DATA["url_rewrite table"]
        PAGE_DATA["cms_page table"]
    end
    
    TYPES --> WM_DATA
    TYPE --> WM_DATA
    WIDGETS --> DB_DATA
    WIDGET --> DB_DATA
    
    MENU_W --> URL_DATA
    MENU_W --> PAGE_DATA
```

**Diagram: Widget GraphQL API Structure**

**Sources:** [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js:10-165]()

### Widget Type Query

Returns metadata about available widget types:

```graphql
query {
  widgetTypes {
    code
    name
    description
    settingComponent
    component
    defaultSettings
    createWidgetUrl
  }
}
```

The resolver fetches enabled widgets from the widget manager and augments them with admin URLs:

**Sources:** [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js:24-34]()

### Widget Instance Query

```graphql
query {
  widget(id: "uuid-here") {
    uuid
    type
    name
    status
    settings
    editUrl
    updateApi
    deleteApi
  }
}
```

**Sources:** [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js:12-16](), [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js:160-164]()

### Special Widget Resolvers

Some widget types have dedicated GraphQL resolvers that process their settings:

#### basicMenuWidget Resolver

The menu widget resolver processes menu items and resolves their URLs:

1. Extracts category and page UUIDs from menu settings
2. Queries `url_rewrite` table for category URLs
3. Queries `cms_page` table for page URLs
4. Maps UUIDs to resolved URLs
5. Supports nested menu items (children)

**Sources:** [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js:90-158]()

#### slideshowWidget Resolver

Provides default values for slideshow settings:

```javascript
slideshowWidget(_, {
  slides,
  autoplay,
  autoplaySpeed,
  arrows,
  dots,
  fullWidth,
  widthValue,
  heightValue,
  heightType
}) {
  return {
    slides: slides || [],
    autoplay: autoplay !== undefined ? autoplay : true,
    autoplaySpeed: autoplaySpeed || 3000,
    arrows: arrows !== undefined ? arrows : true,
    dots: dots !== undefined ? dots : true,
    fullWidth: fullWidth !== undefined ? fullWidth : true,
    widthValue: widthValue || 1920,
    heightValue: heightValue || 800,
    heightType: heightType || 'auto'
  };
}
```

**Sources:** [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js:64-89]()

---

## Admin Interface

The admin interface provides tools for managing widgets through a grid view and creation workflow.

### Widget Grid

The widget grid displays all widget instances with filtering and management capabilities. The `NewWidgetButton` component allows administrators to select a widget type:

```mermaid
graph TB
    GRID["Widget Grid Page"]
    BUTTON["NewWidgetButton"]
    ALERT["Alert Modal"]
    TYPES["WidgetTypes Component"]
    SELECT["Widget Type Selection"]
    CREATE["widgetNew route"]
    
    GRID --> BUTTON
    BUTTON --> ALERT
    ALERT --> TYPES
    TYPES --> SELECT
    SELECT --> CREATE
    
    BUTTON -.->|query| GRAPHQL["widgetTypes query"]
    GRAPHQL -.-> BUTTON
```

**Diagram: Widget Creation Flow**

**Sources:** [packages/evershop/src/modules/cms/pages/admin/widgetGrid/NewWidgetButton.tsx:1-76]()

### Widget Type Validation

When creating a new widget, the `typeValidate` middleware ensures the requested widget type exists:

```javascript
export default (request, response, next) => {
  const { type } = request.params;
  const enabledWidgets = getEnabledWidgets();

  if (!enabledWidgets.find((widget) => widget.type === type)) {
    // Redirect to the widget grid if the widget type is not found
    response.redirect(buildUrl('widgetGrid'));
  } else {
    setContextValue(request, 'type', type);
    next();
  }
};
```

This middleware:
1. Extracts widget type from route parameters
2. Validates against enabled widgets
3. Redirects to widget grid if invalid
4. Sets context value for valid types

**Sources:** [packages/evershop/src/modules/cms/pages/admin/widgetNew/typeValidate.js:5-16]()

### Widget Component Keys

The widget manager generates unique component keys for webpack module loading:

```typescript
export function getAllWidgets(): Widget[] {
  const allWidgets = widgetManager.getAllWidgets();
  return allWidgets.map((widget) => {
    return {
      ...widget,
      settingComponentKey: generateComponentKey(widget.settingComponent),
      componentKey: generateComponentKey(widget.component)
    };
  });
}
```

These keys enable dynamic component imports in the webpack bundle.

**Sources:** [packages/evershop/src/lib/widget/widgetManager.ts:304-313]()

---

## Widget Collection Filters

Similar to CMS pages, widgets support collection filtering through processors:

```javascript
// Register default filters for widget collection
addProcessor(
  'widgetCollectionFilters',
  registerDefaultWidgetCollectionFilters,
  1
);

addProcessor(
  'widgetCollectionFilters',
  (filters) => [...filters, ...defaultPaginationFilters],
  2
);
```

The `WidgetCollection` class uses these filters to construct database queries with support for:
- Filtering by widget type
- Filtering by area
- Status filtering
- Route-based filtering
- Pagination

**Sources:** [packages/evershop/src/modules/cms/bootstrap.js:229-239](), [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js:18-22]()

---

## Extension Points

The widget system provides several extension points for custom functionality:

### Registering Custom Widgets

Extensions can register custom widgets in their bootstrap files:

```javascript
// In extension bootstrap.js
import { registerWidget } from '@evershop/evershop/src/lib/widget/widgetManager.js';

registerWidget({
  type: 'custom_widget',
  name: 'Custom Widget',
  description: 'Custom functionality',
  settingComponent: path.resolve(__dirname, 'components/CustomWidgetSetting.js'),
  component: path.resolve(__dirname, 'components/CustomWidget.js'),
  defaultSettings: {},
  enabled: true
});
```

### Updating Core Widgets

Extensions can modify existing widgets:

```javascript
import { updateWidget } from '@evershop/evershop/src/lib/widget/widgetManager.js';

updateWidget('text_block', {
  settingComponent: path.resolve(__dirname, 'components/EnhancedTextBlockSetting.js')
});
```

This allows replacing the settings component while keeping the core widget functionality.

**Sources:** [packages/evershop/src/lib/widget/widgetManager.ts:352-357]()

### Removing Widgets

Extensions can disable unwanted widgets:

```javascript
import { removeWidget } from '@evershop/evershop/src/lib/widget/widgetManager.js';

removeWidget('banner');
```

**Sources:** [packages/evershop/src/lib/widget/widgetManager.ts:365-366]()

---

## Database Schema

The widget system uses the following database table structure:

| Table | Key Columns | Purpose |
|-------|-------------|---------|
| `widget` | `uuid`, `type`, `area`, `status`, `settings`, `sort_order`, `route` | Stores widget instances |
| `cms_page` | `cms_page_id`, `uuid`, `url_key`, `name`, `content`, `status` | CMS page content |
| `url_rewrite` | `url_rewrite_id`, `entity_uuid`, `request_path` | URL mappings for pages |

The `widget.route` column stores a JSONB array of route IDs, enabling widgets to appear on specific pages:
- `["all"]` - Appears on all routes
- `["homepage", "productView"]` - Appears only on specified routes

**Sources:** [packages/evershop/src/modules/cms/services/widget/loadWidgetInstances.js:32-42]()

---

# Page: Widget Management

# Widget Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/evershop/src/lib/webpack/util/parseGraphqlByFile.js](packages/evershop/src/lib/webpack/util/parseGraphqlByFile.js)
- [packages/evershop/src/lib/widget/tests/unit/widgetManager.test.js](packages/evershop/src/lib/widget/tests/unit/widgetManager.test.js)
- [packages/evershop/src/lib/widget/widgetManager.ts](packages/evershop/src/lib/widget/widgetManager.ts)
- [packages/evershop/src/modules/catalog/bootstrap.js](packages/evershop/src/modules/catalog/bootstrap.js)
- [packages/evershop/src/modules/cms/bootstrap.js](packages/evershop/src/modules/cms/bootstrap.js)
- [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js](packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js)
- [packages/evershop/src/modules/cms/pages/admin/widgetGrid/NewWidgetButton.tsx](packages/evershop/src/modules/cms/pages/admin/widgetGrid/NewWidgetButton.tsx)
- [packages/evershop/src/modules/cms/pages/admin/widgetNew/typeValidate.js](packages/evershop/src/modules/cms/pages/admin/widgetNew/typeValidate.js)
- [packages/evershop/src/modules/cms/services/widget/loadWidgetInstances.js](packages/evershop/src/modules/cms/services/widget/loadWidgetInstances.js)

</details>



This document covers the widget registration system, widget lifecycle, and widget instance management in EverShop. Widgets are reusable content blocks that can be placed in designated areas across pages. The widget system provides a registry-based architecture where widget types are registered during application bootstrap and widget instances are stored in the database.

For information about CMS pages and content editing, see [CMS Pages and Content](#4.4.2). For details on the Area component system that renders widgets, see [Component System and Areas](#7.2).

---

## Widget Architecture Overview

The widget system consists of three main layers: widget type registration, widget instance storage, and widget rendering.

```mermaid
graph TB
    subgraph "Bootstrap Phase"
        BOOTSTRAP["Module Bootstrap Files"]
        REG_FUNC["registerWidget()"]
        MANAGER["WidgetManager Class"]
    end
    
    subgraph "Widget Type Registry"
        TYPE_MAP["Widget Type Map<br/>(type -> Widget)"]
        TEXT["text_block"]
        MENU["basic_menu"]
        BANNER["banner"]
        SLIDER["simple_slider"]
        COLLECTION["collection_products"]
    end
    
    subgraph "Database Storage"
        WIDGET_TABLE[("widget table")]
        INSTANCE_DATA["Widget Instances<br/>- uuid<br/>- type<br/>- area<br/>- route<br/>- settings<br/>- sort_order<br/>- status"]
    end
    
    subgraph "Runtime Loading"
        LOAD_FUNC["loadWidgetInstances()"]
        QUERY_FILTER["Filter by:<br/>- route<br/>- enabled types<br/>- status"]
        INSTANCES["Widget Instance Array"]
    end
    
    subgraph "Rendering"
        GRAPHQL_API["GraphQL Widget Resolvers"]
        SETTINGS_COMP["SettingComponent.js"]
        DISPLAY_COMP["Component.js"]
    end
    
    BOOTSTRAP --> REG_FUNC
    REG_FUNC --> MANAGER
    MANAGER --> TYPE_MAP
    TYPE_MAP --> TEXT
    TYPE_MAP --> MENU
    TYPE_MAP --> BANNER
    TYPE_MAP --> SLIDER
    TYPE_MAP --> COLLECTION
    
    WIDGET_TABLE --> LOAD_FUNC
    LOAD_FUNC --> QUERY_FILTER
    QUERY_FILTER --> INSTANCES
    
    TYPE_MAP --> LOAD_FUNC
    INSTANCES --> GRAPHQL_API
    TYPE_MAP --> SETTINGS_COMP
    TYPE_MAP --> DISPLAY_COMP
```

**Sources:** [packages/evershop/src/lib/widget/widgetManager.ts:66-293](), [packages/evershop/src/modules/cms/services/widget/loadWidgetInstances.js:1-50]()

---

## Widget Type Structure

A widget type definition specifies the widget's metadata, component paths, and default settings. All widget types must conform to the `Widget` interface.

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `type` | `string` | Yes | Unique identifier for the widget type (alphanumeric and underscores only) |
| `name` | `string` | Yes | Human-readable display name |
| `description` | `string` | No | Brief description of the widget's purpose |
| `settingComponent` | `string` | Yes | Absolute path to the settings component (.js file, uppercase filename) |
| `component` | `string` | Yes | Absolute path to the display component (.js file, uppercase filename) |
| `defaultSettings` | `object` | No | Default configuration values for new widget instances |
| `enabled` | `boolean` | Yes | Whether the widget type is available for use |

**Validation Rules:**

The WidgetManager enforces strict validation on widget registration:

- **Type validation:** Must match pattern `/^[a-zA-Z_][a-zA-Z0-9_]*$/` (no spaces or special characters)
- **Component path validation:** Must be a valid, resolvable path to an existing `.js` file
- **Component naming:** Filename must start with an uppercase letter (React component convention)
- **Uniqueness:** Widget type must not already be registered

**Sources:** [packages/evershop/src/lib/widget/widgetManager.ts:54-64](), [packages/evershop/src/lib/widget/widgetManager.ts:108-154]()

---

## WidgetManager Class

The `WidgetManager` class maintains the registry of all widget types and provides methods for registration, updates, and retrieval. It implements a freeze mechanism to prevent mutations after the registry is first accessed for rendering.

```mermaid
graph LR
    subgraph "WidgetManager State Machine"
        MUTABLE["Mutable State<br/>_isFrozen = false"]
        FROZEN["Frozen State<br/>_isFrozen = true"]
    end
    
    subgraph "Allowed Operations"
        REG["registerWidget()"]
        UPDATE["updateWidget()"]
        REMOVE["removeWidget()"]
        GET["getWidget()"]
        HAS["hasWidget()"]
        GET_ALL["getAllWidgets()"]
        GET_ENABLED["getEnabledWidgets()"]
    end
    
    MUTABLE -->|"First call to<br/>getAllWidgets() or<br/>getEnabledWidgets()"| FROZEN
    
    REG -.->|"Allowed"| MUTABLE
    UPDATE -.->|"Allowed"| MUTABLE
    REMOVE -.->|"Allowed"| MUTABLE
    
    REG -.->|"Throws Error"| FROZEN
    UPDATE -.->|"Throws Error"| FROZEN
    REMOVE -.->|"Throws Error"| FROZEN
    
    GET -.->|"Allowed"| MUTABLE
    GET -.->|"Allowed"| FROZEN
    HAS -.->|"Allowed"| MUTABLE
    HAS -.->|"Allowed"| FROZEN
    GET_ALL -.->|"Triggers freeze"| MUTABLE
    GET_ENABLED -.->|"Triggers freeze"| MUTABLE
```

### Core Methods

#### `registerWidget(widget: Widget): boolean`

Registers a new widget type with the manager. Called during module bootstrap phase.

```typescript
// Example registration from cms/bootstrap.js
registerWidget({
  type: 'text_block',
  settingComponent: path.resolve(CONSTANTS.MODULESPATH, 'cms/components/TextBlockSetting.js'),
  component: path.resolve(CONSTANTS.MODULESPATH, 'cms/components/TextBlock.js'),
  name: 'Text block',
  description: 'Add rich text content',
  defaultSettings: { className: 'page-width' },
  enabled: true
});
```

**Throws:**
- Error if called after manager is frozen
- Error if widget type is invalid or already registered
- Error if component paths are invalid or non-existent

**Sources:** [packages/evershop/src/lib/widget/widgetManager.ts:108-154](), [packages/evershop/src/modules/cms/bootstrap.js:157-173]()

#### `updateWidget(widgetType: string, updates: Partial<Widget>): boolean`

Updates properties of an existing widget. Useful for extensions to override core widget components.

**Example Use Case:** An extension wants to replace the default banner component with a custom implementation:

```typescript
updateWidget('banner', {
  component: path.resolve(__dirname, 'components/CustomBanner.js')
});
```

**Sources:** [packages/evershop/src/lib/widget/widgetManager.ts:165-229]()

#### `removeWidget(widgetType: string): boolean`

Removes a widget type from the registry. Used when an extension wants to disable a core widget.

**Sources:** [packages/evershop/src/lib/widget/widgetManager.ts:238-250]()

#### `getWidget(widgetType: string): Widget | undefined`

Retrieves a specific widget by type. Does not trigger freeze.

**Sources:** [packages/evershop/src/lib/widget/widgetManager.ts:258-265]()

#### `getAllWidgets(): Widget[]`

Returns all registered widgets with frozen copies. **First call freezes the manager**, preventing further mutations. Each widget includes computed properties `settingComponentKey` and `componentKey` generated by webpack's component key generator.

**Sources:** [packages/evershop/src/lib/widget/widgetManager.ts:275-313]()

#### `getEnabledWidgets(): Widget[]`

Returns only widgets with `enabled: true`. Also freezes the manager on first call. Used by GraphQL resolvers and widget instance loaders.

**Sources:** [packages/evershop/src/lib/widget/widgetManager.ts:321-332](), [packages/evershop/src/modules/cms/services/widget/loadWidgetInstances.js:12]()

---

## Widget Registration in Bootstrap Files

Widgets are registered during the module bootstrap phase, before the application starts handling requests. Each module can register its own widget types.

```mermaid
graph TB
    subgraph "Application Startup"
        START["Application Start"]
        LOAD_MODULES["Load Core Modules"]
        LOAD_EXT["Load Extensions"]
    end
    
    subgraph "CMS Module Bootstrap"
        CMS_BOOT["cms/bootstrap.js"]
        TEXT_REG["registerWidget<br/>(text_block)"]
        MENU_REG["registerWidget<br/>(basic_menu)"]
        BANNER_REG["registerWidget<br/>(banner)"]
        SLIDER_REG["registerWidget<br/>(simple_slider)"]
    end
    
    subgraph "Catalog Module Bootstrap"
        CAT_BOOT["catalog/bootstrap.js"]
        COLL_REG["registerWidget<br/>(collection_products)"]
    end
    
    subgraph "Extension Bootstrap"
        EXT_BOOT["extension/bootstrap.js"]
        CUSTOM_REG["registerWidget<br/>(custom_widget)"]
    end
    
    subgraph "Widget Manager"
        MANAGER["WidgetManager"]
        REGISTRY["Widget Registry<br/>(Mutable)"]
    end
    
    START --> LOAD_MODULES
    LOAD_MODULES --> CMS_BOOT
    LOAD_MODULES --> CAT_BOOT
    LOAD_MODULES --> LOAD_EXT
    LOAD_EXT --> EXT_BOOT
    
    CMS_BOOT --> TEXT_REG
    CMS_BOOT --> MENU_REG
    CMS_BOOT --> BANNER_REG
    CMS_BOOT --> SLIDER_REG
    
    CAT_BOOT --> COLL_REG
    EXT_BOOT --> CUSTOM_REG
    
    TEXT_REG --> MANAGER
    MENU_REG --> MANAGER
    BANNER_REG --> MANAGER
    SLIDER_REG --> MANAGER
    COLL_REG --> MANAGER
    CUSTOM_REG --> MANAGER
    
    MANAGER --> REGISTRY
```

### Core Widget Types

EverShop registers five core widget types by default:

| Widget Type | Module | Purpose | Settings Component | Display Component |
|-------------|--------|---------|-------------------|-------------------|
| `text_block` | cms | Rich text content | `cms/components/TextBlockSetting.js` | `cms/components/TextBlock.js` |
| `basic_menu` | cms | Navigation links | `cms/components/BasicMenuSetting.js` | `cms/components/BasicMenu.js` |
| `banner` | cms | Image with CTA | `cms/components/BannerSetting.js` | `cms/components/Banner.js` |
| `simple_slider` | cms | Image carousel | `cms/components/SlideshowSetting.js` | `cms/components/Slideshow.js` |
| `collection_products` | catalog | Product listing | `catalog/components/CollectionProductsSetting.js` | `catalog/components/CollectionProducts.js` |

**Sources:** [packages/evershop/src/modules/cms/bootstrap.js:157-215](), [packages/evershop/src/modules/catalog/bootstrap.js:139-157]()

---

## Widget Instances and Database Storage

Widget instances are stored in the `widget` database table. Each instance represents a specific placement of a widget type with custom settings.

### Widget Instance Schema

```mermaid
erDiagram
    widget {
        uuid uuid PK
        varchar type
        varchar area
        jsonb route
        jsonb settings
        int sort_order
        boolean status
    }
```

| Column | Type | Description |
|--------|------|-------------|
| `uuid` | `uuid` | Unique identifier for the widget instance |
| `type` | `varchar` | Widget type identifier (must match a registered type) |
| `area` | `varchar` | Area ID where widget should render (e.g., `content`, `sidebar`) |
| `route` | `jsonb` | Array of route IDs where widget appears (e.g., `["all"]`, `["homepage"]`) |
| `settings` | `jsonb` | Custom settings object for this instance |
| `sort_order` | `int` | Display order within the area |
| `status` | `boolean` | Whether the instance is active |

### Loading Widget Instances

The `loadWidgetInstances` function queries the database and filters widget instances based on the current route and enabled widget types.

```mermaid
graph TB
    subgraph "Request Context"
        REQUEST["Request Object"]
        ROUTE["currentRoute<br/>- id<br/>- isAdmin"]
    end
    
    subgraph "Load Process"
        LOAD["loadWidgetInstances()"]
        CHECK_ROUTE{"Admin<br/>Route?"}
        CHECK_EDIT{"Route ID =<br/>widgetEdit?"}
        CHECK_NEW{"Route ID =<br/>widgetNew?"}
    end
    
    subgraph "Query Construction"
        BASE_QUERY["SELECT * FROM widget"]
        FILTER_TYPE["WHERE type IN<br/>(enabled types)"]
        FILTER_STATUS["AND status = true"]
        FILTER_ROUTE["AND (route @> '[\"all\"]'<br/>OR route @> '[\"route_id\"]')"]
        FILTER_UUID["WHERE uuid = :id"]
        CREATE_NEW["Return default<br/>instance for type"]
    end
    
    subgraph "Result"
        INSTANCES["Array of Widget Instances"]
    end
    
    REQUEST --> LOAD
    ROUTE --> LOAD
    LOAD --> CHECK_ROUTE
    
    CHECK_ROUTE -->|"Yes"| CHECK_EDIT
    CHECK_ROUTE -->|"No"| BASE_QUERY
    
    CHECK_EDIT -->|"Yes"| FILTER_UUID
    CHECK_EDIT -->|"No"| CHECK_NEW
    CHECK_NEW -->|"Yes"| CREATE_NEW
    CHECK_NEW -->|"No"| BASE_QUERY
    
    BASE_QUERY --> FILTER_TYPE
    FILTER_TYPE --> FILTER_STATUS
    FILTER_STATUS --> FILTER_ROUTE
    
    FILTER_ROUTE --> INSTANCES
    FILTER_UUID --> INSTANCES
    CREATE_NEW --> INSTANCES
```

### Special Cases

**Admin Routes:** Widget instances are not loaded on admin routes except for `widgetEdit` and `widgetNew`.

**Widget Edit:** When editing a widget (`route.id === 'widgetEdit'`), only the specific widget instance matching the UUID parameter is loaded.

**Widget Creation:** When creating a new widget (`route.id === 'widgetNew'`), a temporary instance is created with the widget type's default settings, placed in the `widget_setting_form` area.

**Sources:** [packages/evershop/src/modules/cms/services/widget/loadWidgetInstances.js:7-50]()

---

## Widget Components

Each widget type has two React components: a settings component for admin configuration and a display component for rendering on the storefront.

### Settings Component

The settings component renders the configuration UI in the admin panel. It receives the current settings and provides callbacks to update them.

**Example:** Text Block Settings Component Structure
```
cms/components/TextBlockSetting.js
├── Receives props: { settings, updateSettings }
├── Renders form fields for widget configuration
└── Calls updateSettings() on field changes
```

### Display Component

The display component renders the widget on the storefront using the configured settings.

**Example:** Text Block Display Component Structure
```
cms/components/TextBlock.js
├── Receives props from GraphQL query
├── Uses widget settings to render content
└── Applies className and styling
```

### Component Path Resolution

Both component paths must be:
- Absolute file system paths (typically resolved using `path.resolve()` and `CONSTANTS.MODULESPATH`)
- Point to existing `.js` files
- Have uppercase first letter in filename (React component convention)

**Sources:** [packages/evershop/src/lib/widget/widgetManager.ts:126-150](), [packages/evershop/src/modules/cms/bootstrap.js:159-165]()

---

## GraphQL Integration

Widgets are exposed through GraphQL queries and resolvers, enabling dynamic data loading for widget rendering.

### Widget Type Queries

```mermaid
graph LR
    subgraph "GraphQL Queries"
        TYPES["widgetTypes"]
        TYPE["widgetType(code)"]
        WIDGET["widget(id)"]
        WIDGETS["widgets(filters)"]
    end
    
    subgraph "Resolvers"
        TYPES_RESOLVER["getEnabledWidgets()"]
        TYPE_RESOLVER["Find by type"]
        WIDGET_RESOLVER["Load from DB<br/>by uuid"]
        WIDGETS_RESOLVER["WidgetCollection"]
    end
    
    subgraph "Response"
        TYPE_LIST["Array of Widget Types"]
        SINGLE_TYPE["Widget Type"]
        WIDGET_INSTANCE["Widget Instance"]
        WIDGET_COLLECTION["Paginated Widgets"]
    end
    
    TYPES --> TYPES_RESOLVER
    TYPE --> TYPE_RESOLVER
    WIDGET --> WIDGET_RESOLVER
    WIDGETS --> WIDGETS_RESOLVER
    
    TYPES_RESOLVER --> TYPE_LIST
    TYPE_RESOLVER --> SINGLE_TYPE
    WIDGET_RESOLVER --> WIDGET_INSTANCE
    WIDGETS_RESOLVER --> WIDGET_COLLECTION
```

### Widget Type Response Structure

The GraphQL resolver transforms widget types for API responses:

```typescript
{
  code: widget.type,
  name: widget.name,
  description: widget.description,
  settingComponent: widget.settingComponent,
  component: widget.component,
  defaultSettings: widget.defaultSettings,
  createWidgetUrl: buildUrl('widgetNew', { type: widget.type })
}
```

**Sources:** [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js:24-34]()

### Widget-Specific Queries

The GraphQL API provides specialized queries for different widget types:

| Query | Purpose | Parameters |
|-------|---------|------------|
| `textWidget` | Decode text block content | `text`, `className` |
| `bannerWidget` | Resolve banner settings | `src`, `alignment`, `width`, `height`, `alt` |
| `slideshowWidget` | Resolve slideshow settings | `slides`, `autoplay`, `autoplaySpeed`, `arrows`, `dots`, etc. |
| `basicMenuWidget` | Resolve menu with URLs | `settings` (fetches category/page URLs from DB) |

**Basic Menu Widget Resolution:** The `basicMenuWidget` resolver performs complex URL resolution by:
1. Extracting category and page UUIDs from menu settings
2. Querying `url_rewrite` table for category URLs
3. Querying `cms_page` table for page URLs
4. Building full URLs using `buildUrl()` helper
5. Returning menu structure with resolved URLs

**Sources:** [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js:51-158]()

---

## getWidgetSetting() Function in GraphQL Queries

Widget components can use the `getWidgetSetting()` function in their GraphQL queries to access widget settings dynamically. This function is processed during webpack compilation.

### Compilation Process

```mermaid
graph TB
    subgraph "Component Source"
        COMPONENT["Widget Component.js"]
        QUERY["export const query =<br/>collection: getWidgetSetting('collection')"]
    end
    
    subgraph "Webpack Processing"
        PARSER["parseGraphqlByFile()"]
        REGEX["Match getWidgetSetting() calls"]
        BASE64["Encode to base64"]
        REPLACE["Replace with placeholder"]
    end
    
    subgraph "Compiled Output"
        ENCODED["collection: \"getWidgetSetting_base64...\""]
        VARIABLE["Variable definition stored"]
    end
    
    subgraph "Runtime Resolution"
        DECODE["Decode base64"]
        RESOLVE["Extract from widget.settings"]
        VALUE["Actual setting value"]
    end
    
    COMPONENT --> PARSER
    QUERY --> PARSER
    PARSER --> REGEX
    REGEX --> BASE64
    BASE64 --> REPLACE
    REPLACE --> ENCODED
    ENCODED --> VARIABLE
    
    VARIABLE --> DECODE
    DECODE --> RESOLVE
    RESOLVE --> VALUE
```

**Example Usage:**

```javascript
// Collection products widget GraphQL query
export const query = `
  query Query {
    collection(code: getWidgetSetting("collection")) {
      products(filters: [{key: "limit", operation: eq, value: getWidgetSetting("count")}]) {
        items {
          name
          price
        }
      }
    }
  }
`;
```

During webpack compilation, `getWidgetSetting("collection")` is replaced with a base64-encoded placeholder. At runtime, the placeholder is decoded and the actual value is retrieved from the widget instance's settings object.

**Sources:** [packages/evershop/src/lib/webpack/util/parseGraphqlByFile.js:36-42](), [packages/evershop/src/lib/webpack/util/parseGraphqlByFile.js:196-201]()

---

## Admin Widget Management Interface

The admin interface provides UI for creating, editing, and managing widget instances.

### Widget Grid

The widget grid displays all widget instances with filtering and pagination capabilities. The `NewWidgetButton` component queries available widget types and displays them in a modal for selection.

```mermaid
graph TB
    subgraph "Widget Grid Page"
        GRID["widgetGrid route"]
        BUTTON["NewWidgetButton Component"]
        TABLE["Widget List Table"]
    end
    
    subgraph "Widget Type Selection"
        QUERY["GraphQL: widgetTypes"]
        TYPES["Array of Widget Types"]
        MODAL["Alert Modal"]
        TYPE_GRID["Grid of Widget Types"]
    end
    
    subgraph "Widget Creation Flow"
        CLICK["Click Widget Type"]
        NAVIGATE["Navigate to widgetNew"]
        TYPE_PARAM["URL param: type=..."]
        VALIDATE["typeValidate middleware"]
        FORM["Widget Settings Form"]
    end
    
    GRID --> BUTTON
    GRID --> TABLE
    
    BUTTON --> QUERY
    QUERY --> TYPES
    TYPES --> MODAL
    MODAL --> TYPE_GRID
    
    TYPE_GRID --> CLICK
    CLICK --> NAVIGATE
    NAVIGATE --> TYPE_PARAM
    TYPE_PARAM --> VALIDATE
    VALIDATE --> FORM
```

**Widget Type Validation:** The `typeValidate` middleware verifies that the requested widget type exists in the registry. If not found, it redirects to the widget grid.

**Sources:** [packages/evershop/src/modules/cms/pages/admin/widgetGrid/NewWidgetButton.tsx:1-76](), [packages/evershop/src/modules/cms/pages/admin/widgetNew/typeValidate.js:5-16]()

---

## Widget Lifecycle Summary

```mermaid
stateDiagram-v2
    [*] --> Bootstrap
    Bootstrap --> Registered: registerWidget()
    Registered --> Modified: updateWidget()
    Modified --> Registered
    Registered --> Removed: removeWidget()
    Removed --> [*]
    
    Registered --> Frozen: getAllWidgets()<br/>or getEnabledWidgets()
    Modified --> Frozen: getAllWidgets()<br/>or getEnabledWidgets()
    Frozen --> [*]
    
    note right of Bootstrap
        Module bootstrap phase
        Widgets registered during
        application startup
    end note
    
    note right of Frozen
        Read-only state
        No mutations allowed
        Used for rendering
    end note
```

### Lifecycle Phases

1. **Bootstrap Phase:** Modules register widget types via `registerWidget()` in their bootstrap files
2. **Mutable Phase:** Widget types can be updated or removed by extensions
3. **Freeze Trigger:** First call to `getAllWidgets()` or `getEnabledWidgets()` freezes the manager
4. **Runtime Phase:** Widget instances loaded from database, filtered by route and enabled types
5. **Rendering Phase:** Widget components rendered with settings from database

**Sources:** [packages/evershop/src/lib/widget/widgetManager.ts:80-94](), [packages/evershop/src/lib/widget/widgetManager.ts:275-282]()

---

# Page: CMS Pages and Content

# CMS Pages and Content

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/evershop/src/lib/webpack/util/parseGraphqlByFile.js](packages/evershop/src/lib/webpack/util/parseGraphqlByFile.js)
- [packages/evershop/src/lib/widget/tests/unit/widgetManager.test.js](packages/evershop/src/lib/widget/tests/unit/widgetManager.test.js)
- [packages/evershop/src/lib/widget/widgetManager.ts](packages/evershop/src/lib/widget/widgetManager.ts)
- [packages/evershop/src/modules/catalog/bootstrap.js](packages/evershop/src/modules/catalog/bootstrap.js)
- [packages/evershop/src/modules/cms/bootstrap.js](packages/evershop/src/modules/cms/bootstrap.js)
- [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js](packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js)
- [packages/evershop/src/modules/cms/pages/admin/widgetGrid/NewWidgetButton.tsx](packages/evershop/src/modules/cms/pages/admin/widgetGrid/NewWidgetButton.tsx)
- [packages/evershop/src/modules/cms/pages/admin/widgetNew/typeValidate.js](packages/evershop/src/modules/cms/pages/admin/widgetNew/typeValidate.js)
- [packages/evershop/src/modules/cms/services/widget/loadWidgetInstances.js](packages/evershop/src/modules/cms/services/widget/loadWidgetInstances.js)

</details>



## Purpose and Scope

This page describes CMS page creation, content management, URL routing, and theme configuration within the Evershop platform. CMS pages provide static content areas for informational pages like About Us, Privacy Policy, and custom landing pages. For information about widget types, registration, and the widget lifecycle, see [Widget Management](#4.4.1).

---

## CMS Page Architecture

### Page Data Model and Storage

CMS pages are stored in the `cms_page` database table and managed through GraphQL queries. Each page includes:

- **UUID**: Unique identifier
- **URL Key**: Used for routing (e.g., `about-us`)
- **Status**: Enabled/disabled flag
- **Layout**: Page layout configuration
- **Content**: Page content (typically managed through widgets)
- **Metadata**: SEO fields (title, description, keywords)

Pages are retrieved using `getCmsPagesBaseQuery()`, which constructs the base query for filtering and loading CMS pages [packages/evershop/src/modules/cms/services/getCmsPagesBaseQuery.js]().

### URL Routing for CMS Pages

CMS pages use a URL key-based routing system. The route is built using:

```
buildUrl('cmsPageView', { url_key: 'page-slug' })
```

This generates URLs like `/page/about-us`. The routing system integrates with the URL rewrite mechanism to support custom paths.

**CMS Page Routing Flow**

```mermaid
graph TB
    Request["HTTP Request<br/>/page/about-us"]
    Router["Router<br/>cmsPageView route"]
    Query["getCmsPagesBaseQuery()"]
    DB[("cms_page table")]
    Widgets["loadWidgetInstances()"]
    Render["Render Page<br/>with Widgets"]
    
    Request --> Router
    Router --> Query
    Query --> DB
    DB --> Widgets
    Widgets --> Render
```

**Sources:** [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js:129-137]()

---

## Content Management System

### Collection Filters

CMS pages support filtering through a processor-based collection system. Default filters are registered during bootstrap:

```javascript
addProcessor('cmsPageCollectionFilters', registerDefaultPageCollectionFilters, 1);
addProcessor('cmsPageCollectionFilters', (filters) => [...filters, ...defaultPaginationFilters], 2);
```

This enables filtering by status, search queries, and pagination [packages/evershop/src/modules/cms/bootstrap.js:218-227]().

### Widget Placement on Pages

Widgets are dynamically loaded and placed on CMS pages based on area assignments. The `loadWidgetInstances()` function determines which widgets appear on a given route:

```mermaid
graph LR
    Route["Current Route<br/>route.id"]
    Query["SELECT from widget table"]
    FilterType["Filter by<br/>enabled widget types"]
    FilterRoute["Filter by route<br/>route @> '[all]' OR<br/>route @> '[route.id]']"]
    Instances["Widget Instances<br/>{ type, uuid, areaId,<br/>settings, sortOrder }"]
    
    Route --> Query
    Query --> FilterType
    FilterType --> FilterRoute
    FilterRoute --> Instances
```

The loading logic:
- Filters widgets by enabled status for frontend routes
- Matches widgets assigned to 'all' routes or specific route IDs
- Orders by `sort_order` ascending
- Returns instances with type, UUID, area, settings, and sort order

**Sources:** [packages/evershop/src/modules/cms/services/widget/loadWidgetInstances.js:7-50]()

---

## Built-in Widget Types

The CMS module registers four core widget types during bootstrap:

| Widget Type | Name | Description | Settings Component | Render Component |
|-------------|------|-------------|-------------------|------------------|
| `text_block` | Text block | Rich text content | `TextBlockSetting.js` | `TextBlock.js` |
| `basic_menu` | Menu | Navigation links | `BasicMenuSetting.js` | `BasicMenu.js` |
| `banner` | Banner | Image with call-to-action | `BannerSetting.js` | `Banner.js` |
| `simple_slider` | Simple Slideshow | Rotating image carousel | `SlideshowSetting.js` | `Slideshow.js` |

Each widget is registered with:
- **type**: Unique identifier
- **name**: Display name
- **description**: Purpose description
- **settingComponent**: Admin configuration component path
- **component**: Frontend render component path
- **defaultSettings**: Default configuration values
- **enabled**: Activation flag

**Sources:** [packages/evershop/src/modules/cms/bootstrap.js:157-215]()

---

## Theme Configuration

### Configuration Schema

The CMS module extends the global configuration schema to support theme settings. The configuration object structure:

```
themeConfig: {
  logo: {
    alt: string
    src: string (uri-reference)
    width: integer
    height: integer
  }
  headTags: {
    links: Array<{ rel: string, href: string }>
    metas: Array<{ name: string, content: string }>
    scripts: Array<{ src: string, type?: string, async?: boolean, ... }>
    bases: Array<{ href: string }>
  }
  copyRight: string
}
```

**Default Theme Configuration**

```javascript
{
  logo: { alt: undefined, src: undefined, width: undefined, height: undefined },
  headTags: { links: [], metas: [], scripts: [], bases: [] },
  copyRight: "© 2022 Evershop. All Rights Reserved."
}
```

**Sources:** [packages/evershop/src/modules/cms/bootstrap.js:12-150]()

### File Storage Configuration

The CMS module sets the default file storage system:

```javascript
system: {
  file_storage: 'local' // enum: ['local']
}
```

Extensions can override this to support alternative storage backends like S3 or Azure [packages/evershop/src/modules/cms/bootstrap.js:153-155]().

---

## GraphQL API for CMS

### Page Queries

**Query: `widget(id: ID!)`**

Retrieves a single widget by UUID:

```javascript
query {
  widget(id: "uuid-here") {
    uuid
    type
    status
    area
    settings
    sortOrder
  }
}
```

**Query: `widgets(filters: [FilterInput])`**

Retrieves a collection of widgets with filtering support:

```javascript
query {
  widgets(filters: [{ key: "status", operation: "eq", value: "1" }]) {
    items {
      uuid
      type
      editUrl
      updateApi
      deleteApi
    }
    total
    currentFilters
  }
}
```

The query uses `WidgetCollection` to process filters and pagination [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js:18-23]().

**Sources:** [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js:10-23]()

### Widget Type Queries

**Query: `widgetTypes`**

Returns all available widget types with metadata:

```javascript
query {
  widgetTypes {
    code
    name
    description
    settingComponent
    component
    defaultSettings
    createWidgetUrl
  }
}
```

This calls `getEnabledWidgets()` from the widget manager and transforms the results [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js:24-34]().

**Query: `widgetType(code: String!)`**

Retrieves a specific widget type by code:

```javascript
query {
  widgetType(code: "text_block") {
    code
    name
    description
    createWidgetUrl
  }
}
```

**Sources:** [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js:36-50]()

---

## Widget-Specific Resolvers

### Text Block Widget

**Query: `textWidget(text: String, className: String)`**

Processes rich text content with HTML entity decoding:

```javascript
query {
  textWidget(text: "[{\"type\":\"paragraph\",\"children\":[{\"text\":\"Hello\"}]}]", className: "page-width") {
    text
    className
  }
}
```

The resolver decodes `&lt;` and `&gt;` entities before parsing as JSON [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js:51-60]().

### Banner Widget

**Query: `bannerWidget(src, alignment, width, height, alt)`**

Returns banner configuration:

```javascript
query {
  bannerWidget(src: "/media/banner.jpg", alignment: "center", width: 1920, height: 600, alt: "Hero Banner") {
    src
    alignment
    width
    height
    alt
  }
}
```

**Sources:** [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js:61-63]()

### Slideshow Widget

**Query: `slideshowWidget(slides, autoplay, autoplaySpeed, arrows, dots, fullWidth, widthValue, heightValue, heightType)`**

Configures slideshow behavior with defaults:

```javascript
query {
  slideshowWidget(slides: [], autoplay: true, autoplaySpeed: 3000) {
    slides
    autoplay
    autoplaySpeed
    arrows
    dots
    fullWidth
    widthValue
    heightValue
    heightType
  }
}
```

Default values:
- `autoplay`: true
- `autoplaySpeed`: 3000ms
- `arrows`: true
- `dots`: true
- `fullWidth`: true
- `widthValue`: 1920
- `heightValue`: 800
- `heightType`: 'auto'

**Sources:** [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js:64-89]()

### Basic Menu Widget

**Query: `basicMenuWidget(settings: JSON)`**

Generates navigation menus with URL resolution for categories and CMS pages:

```mermaid
graph TB
    Settings["Menu Settings<br/>{ menus: [...], isMain: bool }"]
    Extract["Extract UUIDs<br/>categories[], pages[]"]
    QueryCat["Query url_rewrite<br/>for category UUIDs"]
    QueryPages["getCmsPagesBaseQuery()<br/>for page UUIDs"]
    BuildURLs["Build URL Map<br/>{ uuid: uuid, url: path }"]
    Transform["Transform Menu Items<br/>with resolved URLs"]
    
    Settings --> Extract
    Extract --> QueryCat
    Extract --> QueryPages
    QueryCat --> BuildURLs
    QueryPages --> BuildURLs
    BuildURLs --> Transform
```

The resolver:
1. Extracts category and page UUIDs from menu settings
2. Queries `url_rewrite` table for category URLs
3. Queries CMS pages for page URLs using `getCmsPagesBaseQuery()`
4. Builds URL map associating UUIDs with paths
5. Transforms menu items with resolved URLs
6. Supports nested children menus
7. Handles custom menu items with direct URL values

Menu item types:
- **category**: References a catalog category (resolved via `url_rewrite`)
- **page**: References a CMS page (resolved via `buildUrl('cmsPageView', { url_key })`)
- **custom**: Direct URL input

**Sources:** [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js:90-158]()

---

## Widget Administration

### Widget Mutation APIs

Each widget instance exposes mutation endpoints through computed fields:

```javascript
Widget: {
  editUrl: ({ uuid }) => buildUrl('widgetEdit', { id: uuid }),
  updateApi: (widget) => buildUrl('updateWidget', { id: widget.uuid }),
  deleteApi: (widget) => buildUrl('deleteWidget', { id: widget.uuid })
}
```

These URLs enable:
- **editUrl**: Navigate to widget edit page
- **updateApi**: POST endpoint for updating widget settings
- **deleteApi**: DELETE endpoint for removing widget

**Sources:** [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js:160-164]()

### Creating New Widgets

The admin interface displays available widget types in a modal:

**New Widget Button Component Flow**

```mermaid
graph LR
    Button["New Widget Button"]
    Modal["Alert Modal"]
    Grid["WidgetTypes Grid<br/>2-column layout"]
    Type1["text_block<br/>Text block"]
    Type2["basic_menu<br/>Menu"]
    Type3["banner<br/>Banner"]
    Type4["simple_slider<br/>Simple Slideshow"]
    NavEdit["Navigate to<br/>widgetNew route"]
    
    Button --> Modal
    Modal --> Grid
    Grid --> Type1
    Grid --> Type2
    Grid --> Type3
    Grid --> Type4
    Type1 --> NavEdit
    Type2 --> NavEdit
    Type3 --> NavEdit
    Type4 --> NavEdit
```

The component queries `widgetTypes` to fetch available types and their metadata, displaying them in a 2-column grid with hover effects [packages/evershop/src/modules/cms/pages/admin/widgetGrid/NewWidgetButton.tsx:1-76]().

### Widget Type Validation

When creating a new widget, the route validates the widget type exists:

```javascript
const { type } = request.params;
const enabledWidgets = getEnabledWidgets();

if (!enabledWidgets.find((widget) => widget.type === type)) {
  response.redirect(buildUrl('widgetGrid'));
} else {
  setContextValue(request, 'type', type);
  next();
}
```

Invalid types redirect to the widget grid [packages/evershop/src/modules/cms/pages/admin/widgetNew/typeValidate.js:5-16]().

**Sources:** [packages/evershop/src/modules/cms/pages/admin/widgetGrid/NewWidgetButton.tsx:66-75](), [packages/evershop/src/modules/cms/pages/admin/widgetNew/typeValidate.js:1-17]()

---

## GraphQL Query Processing

### parseGraphqlByFile Utility

CMS components use GraphQL queries defined in component files. The build system parses these using `parseGraphqlByFile()`:

**Processing Steps:**

1. **Query Extraction**: Regex matches `export const query = \`...\``
2. **Context Value Substitution**: Converts `getContextValue(...)` calls to base64 placeholders
3. **Widget Setting Substitution**: Converts `getWidgetSetting(...)` calls to base64 placeholders
4. **AST Parsing**: Uses GraphQL parser to generate AST
5. **Alias Generation**: Creates unique aliases for query fields using `uniqid()`
6. **Variable Extraction**: Identifies GraphQL variables with regex `$([a-zA-Z0-9]+)\s*:\s*([a-zA-Z0-9\[\]!]+)`
7. **Variable Aliasing**: Generates unique variable aliases
8. **Fragment Processing**: Extracts and aliases fragment definitions
9. **Variable JSON Parsing**: Parses `export const variables` as JSON5

The result includes:
- `query.source`: Query body with aliased fields
- `query.props`: Original to alias mapping
- `fragments.source`: Fragment definitions
- `fragments.pairs`: Fragment name to alias mapping
- `variables.source`: Variable values
- `variables.definitions`: Variable type definitions

**Sources:** [packages/evershop/src/lib/webpack/util/parseGraphqlByFile.js:1-224]()

---

## Summary

The CMS Pages and Content system provides:

1. **Page Management**: Database-backed CMS pages with URL routing
2. **Widget Integration**: Dynamic widget placement on pages by area and route
3. **Built-in Widgets**: Four core widget types (text, menu, banner, slideshow)
4. **Theme Configuration**: Logo, head tags, and global settings
5. **GraphQL API**: Comprehensive queries for pages, widgets, and widget types
6. **Admin Interface**: Type selection, validation, and mutation endpoints
7. **Content Flexibility**: Menu widgets with automatic URL resolution for categories and pages

The system follows Evershop's processor-based extensibility pattern, allowing extensions to register custom widget types and modify CMS behavior through bootstrap files.

---

# Page: Customer Management

# Customer Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/evershop/src/components/frontStore/cart/CartContext.tsx](packages/evershop/src/components/frontStore/cart/CartContext.tsx)
- [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx](packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx)
- [packages/evershop/src/components/frontStore/checkout/payment/BillingAddress.tsx](packages/evershop/src/components/frontStore/checkout/payment/BillingAddress.tsx)
- [packages/evershop/src/components/frontStore/checkout/shipment/ShippingMethods.tsx](packages/evershop/src/components/frontStore/checkout/shipment/ShippingMethods.tsx)
- [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx](packages/evershop/src/components/frontStore/customer/CustomerContext.tsx)
- [packages/evershop/src/components/frontStore/customer/LoginForm.tsx](packages/evershop/src/components/frontStore/customer/LoginForm.tsx)
- [packages/evershop/src/components/frontStore/customer/RegistrationForm.tsx](packages/evershop/src/components/frontStore/customer/RegistrationForm.tsx)
- [packages/evershop/src/components/frontStore/customer/address/addressForm/AddressForm.tsx](packages/evershop/src/components/frontStore/customer/address/addressForm/AddressForm.tsx)
- [packages/evershop/src/components/frontStore/customer/address/addressForm/Index.tsx](packages/evershop/src/components/frontStore/customer/address/addressForm/Index.tsx)
- [packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx](packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx)
- [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.graphql](packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.graphql)
- [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.resolvers.ts](packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.resolvers.ts)
- [packages/evershop/src/modules/checkout/pages/frontStore/checkout/Checkout.tsx](packages/evershop/src/modules/checkout/pages/frontStore/checkout/Checkout.tsx)
- [packages/evershop/src/modules/customer/api/createCustomer/[bodyParser]createCustomer.ts](packages/evershop/src/modules/customer/api/createCustomer/[bodyParser]createCustomer.ts)
- [packages/evershop/src/modules/customer/api/createCustomer/[context]bodyParser[auth].ts](packages/evershop/src/modules/customer/api/createCustomer/[context]bodyParser[auth].ts)
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.graphql](packages/evershop/src/modules/oms/graphql/types/Order/Order.graphql)
- [packages/evershop/src/modules/paypal/pages/frontStore/checkout/Paypal.tsx](packages/evershop/src/modules/paypal/pages/frontStore/checkout/Paypal.tsx)
- [packages/evershop/src/types/customerAddress.ts](packages/evershop/src/types/customerAddress.ts)

</details>



This document details the customer management system in EverShop, covering customer accounts, authentication, address management, and the frontend CustomerContext that provides customer state throughout the application.

## 1. Overview

The Customer Management module provides functionality for:
- Customer account creation and authentication (login, registration, logout)
- Customer address management (shipping and billing addresses)
- Customer order history
- Frontend state management through CustomerContext
- Integration with cart and checkout systems

Guest checkout is supported, allowing customers to place orders without creating an account.

## 2. Customer Data Model

The customer data model stores identity information, authentication credentials, and customer group membership. Customer addresses are stored separately, allowing multiple addresses per customer.

**Customer Interface (Frontend)**

```mermaid
erDiagram
    Customer {
        string uuid "Unique identifier"
        string email "Email address"
        string fullName "Customer name"
        string groupId "Customer group ID"
        string addAddressApi "API to add address"
        object createdAt "Creation timestamp"
        array addresses "Customer addresses"
        array orders "Order history"
    }
    
    CustomerAddress {
        string_or_number addressId "Address ID"
        string uuid "Address UUID"
        string fullName "Recipient name"
        string telephone "Phone number"
        string address1 "Address line 1"
        string address2 "Address line 2"
        string city "City"
        string postcode "Postal code"
        object province "Province/state"
        object country "Country"
        bool isDefault "Default address flag"
        string updateApi "API to update"
        string deleteApi "API to delete"
    }
    
    Order {
        number orderId "Order ID"
        string uuid "Order UUID"
        string orderNumber "Order number"
        object status "Order status"
        object paymentStatus "Payment status"
        object shipmentStatus "Shipment status"
        array items "Order items"
        object grandTotal "Total amount"
    }
    
    Customer ||--o{ CustomerAddress : "has"
    Customer ||--o{ Order : "places"
```

Sources: [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx:194-207](), [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx:15-20](), [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx:98-192]()

**GraphQL Types**

The Cart and Order GraphQL types include customer-related fields:

| Field | Type | Description |
|-------|------|-------------|
| `customerId` | `Int` | Database customer ID |
| `customerGroupId` | `Int` | Customer group membership |
| `customerEmail` | `String` | Customer email |
| `customerFullName` | `String` | Customer full name |

Sources: [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.graphql:7-10](), [packages/evershop/src/modules/oms/graphql/types/Order/Order.graphql:64-67]()

## 3. CustomerContext and State Management

The frontend uses React Context to manage customer state globally. The `CustomerContext` provides customer data and authentication methods to all components.

**CustomerContext Architecture**

```mermaid
graph TB
    subgraph "CustomerProvider Hierarchy"
        Base["Base.tsx"] --> CustomerProvider
        CustomerProvider["CustomerProvider"] --> CartProvider["CartProvider"]
        CartProvider --> AppComponents["App Components"]
    end
    
    subgraph "CustomerContext State"
        CustomerState["customer: Customer | undefined<br/>isLoading: boolean"]
    end
    
    subgraph "CustomerDispatchContext Methods"
        login["login(email, password, redirectUrl)"]
        register["register(data, loginIfSuccess, redirectUrl)"]
        logout["logout()"]
        setCustomer["setCustomer(customer)"]
        addAddress["addAddress(addressData)"]
        updateAddress["updateAddress(id, data)"]
        deleteAddress["deleteAddress(id)"]
    end
    
    CustomerProvider --> CustomerState
    CustomerProvider --> CustomerDispatchContext
    CustomerDispatchContext --> login
    CustomerDispatchContext --> register
    CustomerDispatchContext --> logout
    CustomerDispatchContext --> setCustomer
    CustomerDispatchContext --> addAddress
    CustomerDispatchContext --> updateAddress
    CustomerDispatchContext --> deleteAddress
```

Sources: [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx:278-283](), [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx:245-276](), [packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx:36-54]()

**CustomerProvider Initialization**

The `CustomerProvider` is initialized at the application root level with initial customer data from the server and API endpoints for authentication operations:

```typescript
<CustomerProvider
  initialCustomer={customer}
  loginAPI={loginApi}
  logoutAPI={logoutApi}
  registerAPI={registerApi}
>
  <CartProvider>
    {/* App content */}
  </CartProvider>
</CustomerProvider>
```

The initial customer data is fetched via GraphQL query `currentCustomer` which includes customer details, addresses, and order history.

Sources: [packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx:36-54](), [packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx:96-152]()

**Hooks for Components**

Components access customer state and methods using two hooks:

```typescript
// Read customer state
const { customer, isLoading } = useCustomer();

// Access customer actions
const { login, logout, register, addAddress, updateAddress, deleteAddress } = useCustomerDispatch();
```

Sources: [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx:612-628]()

## 4. Authentication

### 4.1 Customer Registration

**Registration Flow**

```mermaid
sequenceDiagram
    participant Form as "CustomerRegistrationForm"
    participant Dispatch as "useCustomerDispatch"
    participant API as "registerAPI"
    participant Server as "Server"
    participant AppDispatch as "appDispatch"
    
    Form->>Dispatch: register(data, loginIfSuccess, redirectUrl)
    Dispatch->>API: POST {full_name, email, password}
    API->>Server: Create customer
    Server-->>API: Success/Error
    
    alt Success
        API-->>Dispatch: Customer created
        Dispatch->>AppDispatch: fetchPageData() - refresh customer
        
        alt loginIfSuccess = true
            Dispatch->>Dispatch: login(email, password)
            Dispatch->>AppDispatch: fetchPageData() - set session
            Dispatch->>Form: Redirect to redirectUrl
        end
    else Error
        API-->>Dispatch: Error response
        Dispatch-->>Form: Throw error
    end
```

Sources: [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx:382-429](), [packages/evershop/src/components/frontStore/customer/RegistrationForm.tsx:39-58]()

**Registration Form Component**

The `CustomerRegistrationForm` component provides the registration UI:

| Field | Validation | Purpose |
|-------|-----------|---------|
| `full_name` | Required | Customer's full name |
| `email` | Required, email format | Account email/username |
| `password` | Required | Account password |

After successful registration, the customer is automatically logged in (if `loginIfSuccess=true`) and redirected.

Sources: [packages/evershop/src/components/frontStore/customer/RegistrationForm.tsx:39-112]()

**Registration API Endpoint**

The customer creation endpoint at `createCustomer` accepts customer data and returns the created customer record with links to related resources.

Sources: [packages/evershop/src/modules/customer/api/createCustomer/[bodyParser]createCustomer.ts:9-51](), [packages/evershop/src/modules/customer/api/createCustomer/[context]bodyParser[auth].ts:3-5]()

### 4.2 Customer Login

**Login Flow**

```mermaid
sequenceDiagram
    participant Form as "CustomerLoginForm"
    participant Dispatch as "useCustomerDispatch"
    participant API as "loginAPI"
    participant Server as "Server"
    participant AppDispatch as "appDispatch"
    
    Form->>Dispatch: login({email, password}, redirectUrl)
    Dispatch->>API: POST {email, password}
    API->>Server: Validate credentials
    
    alt Valid Credentials
        Server->>Server: Create session
        Server-->>API: Success
        API-->>Dispatch: Success response
        Dispatch->>AppDispatch: fetchPageData() - refresh with session
        AppDispatch-->>Dispatch: Customer data updated
        
        alt redirectUrl provided
            Dispatch->>Form: window.location.href = redirectUrl
        end
    else Invalid Credentials
        Server-->>API: Error response
        API-->>Dispatch: Error
        Dispatch-->>Form: Throw error
    end
```

Sources: [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx:342-380]()

**Login Form Component**

The `CustomerLoginForm` component renders the login UI with email and password fields. The form uses `useFormContext` for form state management and calls `login()` from `useCustomerDispatch()` on submission.

Sources: [packages/evershop/src/components/frontStore/customer/LoginForm.tsx:30-125]()

**Session Management**

After successful login:
1. Server creates a session and sets session cookie
2. CustomerContext calls `appDispatch.fetchPageData()` to refresh page data with authenticated session
3. Customer data is updated in CustomerContext state via `useEffect` that watches for `initialCustomer` changes
4. User is redirected to the specified `redirectUrl`

Sources: [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx:324-332](), [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx:369-372]()

### 4.3 Customer Logout

**Logout Flow**

```mermaid
sequenceDiagram
    participant Component
    participant Dispatch as "useCustomerDispatch"
    participant API as "logoutAPI"
    participant Server as "Server"
    
    Component->>Dispatch: logout()
    Dispatch->>API: POST request
    API->>Server: Clear session
    Server-->>API: Success/Error
    
    alt Success or Error
        Dispatch->>Dispatch: Clear local customer state
        Dispatch->>Component: Customer cleared
    end
```

The logout method clears the customer state locally even if the API call fails, ensuring the UI reflects a logged-out state.

Sources: [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx:432-452]()

## 5. Customer Addresses

### 5.1 Address Data Structure

Customer addresses support multiple addresses per customer with fields for complete address information:

| Field | Type | Description |
|-------|------|-------------|
| `addressId` | `string \| number` | Address identifier |
| `uuid` | `string` | Address UUID |
| `fullName` | `string` | Recipient name |
| `telephone` | `string` | Phone number |
| `address1` | `string` | Address line 1 |
| `address2` | `string` | Address line 2 (optional) |
| `city` | `string` | City |
| `postcode` | `string` | Postal/ZIP code |
| `province` | `object` | Province/state (code and name) |
| `country` | `object` | Country (code and name) |
| `isDefault` | `boolean` | Whether this is the default address |

Sources: [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx:15-20](), [packages/evershop/src/types/customerAddress.ts:1-17]()

### 5.2 Address Management Operations

**Add Address**

```mermaid
sequenceDiagram
    participant Component
    participant Dispatch as "useCustomerDispatch"
    participant API as "customer.addAddressApi"
    participant Server
    participant AppDispatch as "appDispatch"
    
    Component->>Dispatch: addAddress(addressData)
    Dispatch->>API: POST addressData
    API->>Server: Create address record
    Server-->>API: New address data
    API-->>Dispatch: Success response
    Dispatch->>AppDispatch: fetchPageData() - refresh customer
    AppDispatch-->>Component: Updated addresses in state
```

Sources: [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx:460-500]()

**Update Address**

```mermaid
sequenceDiagram
    participant Component
    participant Dispatch as "useCustomerDispatch"
    participant API as "address.updateApi"
    participant Server
    participant AppDispatch as "appDispatch"
    
    Component->>Dispatch: updateAddress(addressId, addressData)
    Dispatch->>Dispatch: Find address by addressId
    Dispatch->>API: PATCH addressData
    API->>Server: Update address record
    Server-->>API: Updated address data
    API-->>Dispatch: Success response
    Dispatch->>AppDispatch: fetchPageData() - refresh customer
    AppDispatch-->>Component: Updated addresses in state
```

Sources: [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx:503-547]()

**Delete Address**

```mermaid
sequenceDiagram
    participant Component
    participant Dispatch as "useCustomerDispatch"
    participant API as "address.deleteApi"
    participant Server
    participant AppDispatch as "appDispatch"
    
    Component->>Dispatch: deleteAddress(addressId)
    Dispatch->>Dispatch: Find address by addressId
    Dispatch->>API: DELETE request
    API->>Server: Delete address record
    Server-->>API: Success
    API-->>Dispatch: Success response
    Dispatch->>AppDispatch: fetchPageData() - refresh customer
    AppDispatch-->>Component: Updated addresses in state
```

Sources: [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx:550-581]()

### 5.3 Address Form Component

The `CustomerAddressForm` component provides a reusable form for collecting address information. It supports dynamic country and province selection.

**Address Form Fields**

```mermaid
graph TB
    AddressForm["CustomerAddressForm"]
    
    AddressForm --> NameAndTelephone["NameAndTelephone<br/>fullName, telephone"]
    AddressForm --> Address1["address_1<br/>Required"]
    AddressForm --> Address2["address_2<br/>Optional"]
    AddressForm --> City["city"]
    AddressForm --> Country["country<br/>SelectField, Required"]
    AddressForm --> ProvinceAndPostcode["ProvinceAndPostcode<br/>province, postcode"]
    
    Country -.->|"onChange"| ProvinceAndPostcode
```

The form uses `fieldNamePrefix` to support nested form fields (e.g., `shippingAddress.fullName` or `billingAddress.fullName` in checkout).

Sources: [packages/evershop/src/components/frontStore/customer/address/addressForm/AddressForm.tsx:24-139](), [packages/evershop/src/components/frontStore/customer/address/addressForm/Index.tsx:26-50]()

**Usage in Checkout**

The address form is used in checkout for both shipping and billing addresses:

```typescript
<CustomerAddressForm
  areaId="checkoutBillingAddressForm"
  fieldNamePrefix="billingAddress"
  address={undefined}
/>
```

Sources: [packages/evershop/src/components/frontStore/checkout/payment/BillingAddress.tsx:169-173]()

## 6. Customer GraphQL API

### 6.1 Current Customer Query

The `currentCustomer` query returns the authenticated customer's data, including addresses and order history:

```graphql
query {
  currentCustomer {
    customerId
    uuid
    email
    fullName
    groupId
    createdAt {
      value
      text
    }
    addAddressApi
    addresses {
      addressId
      uuid
      fullName
      telephone
      address1
      address2
      city
      province {
        code
        name
      }
      country {
        code
        name
      }
      postcode
      isDefault
      updateApi
      deleteApi
    }
    orders {
      orderId
      uuid
      orderNumber
      status {
        name
        code
        badge
      }
      paymentStatus {
        name
        code
        badge
      }
      shipmentStatus {
        name
        code
        badge
      }
      grandTotal {
        value
        text
      }
      createdAt {
        value
        text
      }
    }
  }
}
```

Sources: [packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx:96-152]()

### 6.2 Customer Fields in Cart and Order

Both `Cart` and `Order` types include customer information fields:

| Field | Type | Description |
|-------|------|-------------|
| `customerId` | `Int` | Customer database ID (null for guest) |
| `customerGroupId` | `Int` | Customer group ID |
| `customerEmail` | `String` | Customer email |
| `customerFullName` | `String` | Customer full name |

**Cart Type with Customer Fields**

```graphql
type Cart implements ShoppingCart {
  customerId: Int
  customerGroupId: Int
  customerEmail: String
  customerFullName: String
  # ... other cart fields
}
```

Sources: [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.graphql:149-163]()

**Order Type with Customer Fields**

```graphql
type Order implements ShoppingCart {
  customerId: Int
  customerGroupId: Int
  customerEmail: String
  customerFullName: String
  # ... other order fields
}
```

Sources: [packages/evershop/src/modules/oms/graphql/types/Order/Order.graphql:54-70]()

### 6.3 Address Interfaces

The `Address` interface is implemented by both `CartAddress` and `OrderAddress` types:

```graphql
interface Address {
  fullName: String
  postcode: String
  telephone: String
  country: Country
  province: Province
  city: String
  address1: String
  address2: String
}
```

Sources: [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.graphql:73-84]()

### 6.4 Customer Orders Extension

The GraphQL schema extends the `Customer` type to include the customer's orders:

```graphql
extend type Customer {
  orders: [Order]
}
```

Sources: [packages/evershop/src/modules/oms/graphql/types/Order/Order.graphql:131-133]()

## 7. Extension and Customization

The customer management system is designed to be extensible through several mechanisms:

```mermaid
flowchart LR
    subgraph "Core Customer System"
        customerServices["Customer Services"]
        validation["Data Validation"]
        authentication["Authentication"]
    end
    
    subgraph "Extension Points"
        direction TB
        hooks["Hookable Service Methods"]
        events["Customer Events"]
        registry["Registry Override"]
        schema["JSON Schema Extension"]
    end
    
    customerServices --> hooks
    customerServices --> events
    validation --> schema
    validation --> registry
    
    hooks --> External["External Extensions"]
    events --> External
    registry --> External
    schema --> External
    
    External --> GoogleLogin["Google Login Extension"]
```

Key extension points:
1. Hookable service methods through the `hookable()` wrapper
2. Event system (e.g., `customer_registered` event)
3. Registry for customizing validation rules
4. Schema extension for additional customer fields

Sources: [packages/evershop/src/modules/customer/services/customer/createCustomer.js:110-112](), [packages/google_login/migration/Version-1.0.0.js](), [packages/google_login/pages/frontStore/gcallback/gCallback.js]()

## 8. Integration with Other Modules

The Customer Management module integrates with several other parts of the EverShop system:

| Module | Integration Points |
|--------|-------------------|
| Checkout | Customer data used during checkout process |
| Order Management | Orders linked to customer accounts |
| Content Management | Customer-specific content display |
| GraphQL API | Customer data exposed through GraphQL |
| Form System | Form components for login/registration |
| Event System | Events for customer lifecycle actions |

Sources: Architecture diagrams in the provided context

## 9. Google Login Extension

The Google Login extension provides social authentication capabilities:

1. Configuration through environment variables:
   - `GOOGLE_LOGIN_CLIENT_ID`
   - `GOOGLE_LOGIN_CLIENT_SECRET`
   - `GOOGLE_LOGIN_SUCCESS_REDIRECT_URL`
   - `GOOGLE_LOGIN_FAILURE_REDIRECT_URL`

2. Key components:
   - Authentication flow (`/auth/google` and `/auth/google/callback` routes)
   - Database extension (`is_google_login` field in customer table)
   - UI integration (Google login button in login form)

Sources: [packages/google_login/README.md](), [packages/google_login/pages/frontStore/gauth/route.json](), [packages/google_login/pages/frontStore/gcallback/route.json]()

---

# Page: Payment System

# Payment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/evershop/src/modules/catalog/graphql/types/Attribute/Attribute.admin.graphql](packages/evershop/src/modules/catalog/graphql/types/Attribute/Attribute.admin.graphql)
- [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js](packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js)
- [packages/evershop/src/modules/checkout/services/getAvailablePaymentMethods.ts](packages/evershop/src/modules/checkout/services/getAvailablePaymentMethods.ts)
- [packages/evershop/src/modules/checkout/services/index.ts](packages/evershop/src/modules/checkout/services/index.ts)
- [packages/evershop/src/modules/customer/graphql/types/Customer/Customer.admin.resolvers.js](packages/evershop/src/modules/customer/graphql/types/Customer/Customer.admin.resolvers.js)
- [packages/evershop/src/modules/graphql/services/graphqlMiddleware.js](packages/evershop/src/modules/graphql/services/graphqlMiddleware.js)
- [packages/evershop/src/modules/oms/api/cancelOrder/[context]borderParser[auth].js](packages/evershop/src/modules/oms/api/cancelOrder/[context]borderParser[auth].js)
- [packages/evershop/src/modules/oms/api/cancelOrder/cancelOrder.js](packages/evershop/src/modules/oms/api/cancelOrder/cancelOrder.js)
- [packages/evershop/src/modules/oms/api/cancelOrder/payloadSchema.json](packages/evershop/src/modules/oms/api/cancelOrder/payloadSchema.json)
- [packages/evershop/src/modules/oms/api/cancelOrder/route.json](packages/evershop/src/modules/oms/api/cancelOrder/route.json)
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.graphql](packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.graphql)
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js](packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js)
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js](packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js)
- [packages/evershop/src/modules/oms/graphql/types/Status/Status.graphql](packages/evershop/src/modules/oms/graphql/types/Status/Status.graphql)
- [packages/evershop/src/modules/oms/graphql/types/Status/Status.resolvers.js](packages/evershop/src/modules/oms/graphql/types/Status/Status.resolvers.js)
- [packages/evershop/src/modules/oms/migration/Version-1.0.1.js](packages/evershop/src/modules/oms/migration/Version-1.0.1.js)
- [packages/evershop/src/modules/oms/pages/admin/orderEdit/Activities.jsx](packages/evershop/src/modules/oms/pages/admin/orderEdit/Activities.jsx)
- [packages/evershop/src/modules/oms/pages/admin/orderEdit/Items.jsx](packages/evershop/src/modules/oms/pages/admin/orderEdit/Items.jsx)
- [packages/evershop/src/modules/oms/pages/admin/orderEdit/Payment.jsx](packages/evershop/src/modules/oms/pages/admin/orderEdit/Payment.jsx)
- [packages/evershop/src/modules/oms/pages/admin/orderEdit/TrackingButton.jsx](packages/evershop/src/modules/oms/pages/admin/orderEdit/TrackingButton.jsx)
- [packages/evershop/src/modules/paypal/bootstrap.js](packages/evershop/src/modules/paypal/bootstrap.js)
- [packages/evershop/src/modules/promotion/graphql/types/Coupon/Coupon.admin.resolvers.js](packages/evershop/src/modules/promotion/graphql/types/Coupon/Coupon.admin.resolvers.js)
- [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js](packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js)
- [packages/evershop/src/modules/stripe/bootstrap.js](packages/evershop/src/modules/stripe/bootstrap.js)
- [packages/evershop/tsconfig.json](packages/evershop/tsconfig.json)

</details>



This document provides an overview of the payment system architecture in Evershop, including payment method registration, validation, and integration with the checkout flow. The payment system is designed to support multiple payment gateways through a consistent registration and validation pattern.

## Overview

Evershop's payment system follows a modular, extensible architecture where payment methods register themselves during application bootstrap. Each payment method provides an initialization function and an optional validator function. The system integrates with the cart field resolution system to validate payment method selection during checkout and manages payment status transitions throughout the order lifecycle.

## Payment Method Registration

### Registration Pattern

Payment methods register themselves using the `registerPaymentMethod` function provided by the `checkout` module. Each payment method must provide a factory object with two key functions:

| Function | Type | Required | Description |
|----------|------|----------|-------------|
| `init` | `() => PaymentMethodInfo \| Promise<PaymentMethodInfo>` | Yes | Returns payment method code and display name |
| `validator` | `() => boolean \| Promise<boolean>` | No | Determines if payment method is available |

**Registration Flow Diagram**

```mermaid
graph TB
    subgraph "Bootstrap Phase"
        ModuleLoad["Module Bootstrap"]
        ModuleLoad --> RegisterCall["registerPaymentMethod(factory)"]
    end
    
    subgraph "Payment Method Factory"
        RegisterCall --> InitFunc["init() function"]
        RegisterCall --> ValidatorFunc["validator() function"]
        InitFunc --> MethodInfo["Return {code, name}"]
        ValidatorFunc --> IsEnabled["Return enabled status"]
    end
    
    subgraph "Processor Registry"
        MethodInfo --> AddToRegistry["addProcessor('checkoutPaymentMethods')"]
        IsEnabled --> AddToRegistry
        AddToRegistry --> MethodsArray["Payment Methods Array"]
    end
    
    subgraph "Runtime Resolution"
        CartBuild["Cart.build()"]
        CartBuild --> GetMethods["getAvailablePaymentMethods()"]
        GetMethods --> CheckValidator["For each method: await validator()"]
        CheckValidator --> FilterMethods["Filter enabled methods"]
        FilterMethods --> ReturnMethods["Return PaymentMethodInfo[]"]
    end
```

Sources: [packages/evershop/src/modules/checkout/services/getAvailablePaymentMethods.ts:1-60](), [packages/evershop/src/modules/stripe/bootstrap.js:55-74](), [packages/evershop/src/modules/paypal/bootstrap.js:19-38]()

### Example Registration

The following code demonstrates how the Stripe payment method registers itself in its bootstrap file:

```javascript
// From stripe/bootstrap.js
registerPaymentMethod({
  init: async () => ({
    code: 'stripe',
    name: await getSetting('stripeDisplayName', 'Stripe')
  }),
  validator: async () => {
    const stripeConfig = getConfig('system.stripe', {});
    let stripeStatus;
    if (stripeConfig.status) {
      stripeStatus = stripeConfig.status;
    } else {
      stripeStatus = await getSetting('stripePaymentStatus', 0);
    }
    if (parseInt(stripeStatus, 10) === 1) {
      return true;
    } else {
      return false;
    }
  }
});
```

Sources: [packages/evershop/src/modules/stripe/bootstrap.js:55-74](), [packages/evershop/src/modules/paypal/bootstrap.js:19-38]()

## Cart Integration

### Payment Method Field

The payment system integrates with the cart through the `payment_method` field defined in the cart base fields registry. This field validates that the selected payment method is available before allowing checkout to proceed.

**Payment Method Field Definition**

| Field Key | Dependencies | Validation Behavior |
|-----------|--------------|---------------------|
| `payment_method` | None | Validates method code against available methods from `getAvailablePaymentMethods()` |
| `payment_method_name` | `payment_method` | Resolves human-readable name from method code |

**Cart Payment Field Resolution Diagram**

```mermaid
graph LR
    subgraph "Cart Field Resolution"
        SetPaymentMethod["cart.setData('payment_method', code)"]
        SetPaymentMethod --> TriggerBuild["cart.build()"]
        TriggerBuild --> ResolveField["Resolve 'payment_method' field"]
    end
    
    subgraph "Field Resolver Logic"
        ResolveField --> GetAvailable["getAvailablePaymentMethods()"]
        GetAvailable --> CheckCode["Check if code in available methods"]
        CheckCode -->|Valid| SetValue["Return code"]
        CheckCode -->|Invalid| SetError["setError('payment_method', 'not available')"]
        CheckCode -->|Null| SetRequiredError["setError('payment_method', 'required')"]
    end
    
    subgraph "Dependent Fields"
        SetValue --> ResolveMethodName["Resolve 'payment_method_name'"]
        ResolveMethodName --> FindMethod["Find method by code"]
        FindMethod --> ReturnName["Return method.name"]
    end
```

Sources: [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:679-718]()

### Validation Logic

The payment method field resolver performs the following validation:

1. Retrieves all available payment methods by calling `getAvailablePaymentMethods()`
2. Checks if the provided payment method code exists in the available methods
3. Sets an error if the method is not available or if no method is provided
4. Returns the validated payment method code or `null`

Sources: [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:680-705]()

## Payment Status Lifecycle

### Status Transitions

Payment status is managed at the order level and transitions through various states based on payment gateway responses and administrative actions. The core payment statuses are defined in the system configuration and can be extended by payment modules.

**Core Payment Status States**

| Status Code | Name | Badge | Progress | Description |
|-------------|------|-------|----------|-------------|
| `pending` | Pending | attention | incomplete | Payment initiated but not completed |
| `paid` | Paid | success | complete | Payment successfully captured |
| `authorized` | Authorized | attention | incomplete | Payment authorized but not captured |
| `failed` | Failed | critical | failed | Payment attempt failed |
| `refunded` | Refunded | critical | complete | Payment fully refunded |
| `partial_refunded` | Partial Refunded | critical | incomplete | Payment partially refunded |
| `canceled` | Canceled | default | failed | Payment canceled |

**Payment Status Transition Diagram**

```mermaid
stateDiagram-v2
    [*] --> pending: Order created
    pending --> authorized: Authorization webhook
    pending --> paid: Capture webhook
    pending --> failed: Payment failed
    pending --> canceled: Order canceled
    
    authorized --> paid: Manual/auto capture
    authorized --> canceled: Cancel order
    
    paid --> partial_refunded: Partial refund
    paid --> refunded: Full refund
    
    partial_refunded --> refunded: Refund remaining amount
    
    failed --> [*]
    canceled --> [*]
    refunded --> [*]
```

Sources: [packages/evershop/src/modules/stripe/bootstrap.js:10-42](), [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:72-85](), [packages/evershop/src/modules/oms/graphql/types/Status/Status.resolvers.js:19-26]()

### Payment Status Configuration

Payment modules can extend the default payment status configuration by modifying the system configuration during bootstrap. For example, the Stripe module adds support for `authorized`, `failed`, `refunded`, and `partial_refunded` statuses:

```javascript
// From stripe/bootstrap.js
const authorizedPaymentStatus = {
  order: {
    paymentStatus: {
      authorized: {
        name: 'Authorized',
        badge: 'attention',
        progress: 'incomplete'
      },
      // ... other statuses
    }
  }
};
config.util.setModuleDefaults('oms', authorizedPaymentStatus);
```

Sources: [packages/evershop/src/modules/stripe/bootstrap.js:10-42]()

## Payment Transaction Recording

### Transaction Table

Payment transactions are recorded in the `payment_transaction` table, which maintains a log of all payment operations including authorizations, captures, and refunds.

**Payment Transaction Fields**

| Field | Type | Description |
|-------|------|-------------|
| `payment_transaction_id` | Integer | Primary key |
| `payment_transaction_order_id` | Integer | Foreign key to order |
| `transaction_id` | String | External payment gateway transaction ID |
| `amount` | Decimal | Transaction amount |
| `transaction_type` | String | Type: 'online', 'offline' |
| `payment_action` | String | Action: 'authorize', 'capture', 'refund' |

**Transaction Recording Flow**

```mermaid
graph TB
    subgraph "Webhook Event"
        WebhookReceived["Webhook received"]
        WebhookReceived --> ParseEvent["Parse event data"]
        ParseEvent --> ExtractPaymentIntent["Extract payment intent/order"]
    end
    
    subgraph "Transaction Recording"
        ExtractPaymentIntent --> FindOrder["Find order by UUID"]
        FindOrder --> CheckExisting["Check existing transaction"]
        CheckExisting -->|Not exists| CreateTxn["insertOnUpdate payment_transaction"]
        CheckExisting -->|Exists| SkipCreate["Skip duplicate"]
    end
    
    subgraph "Order Update"
        CreateTxn --> UpdateStatus["updatePaymentStatus(order_id, status)"]
        UpdateStatus --> AddActivity["addOrderActivityLog()"]
        AddActivity --> EmitEvent["emit('order_placed')"]
    end
```

Sources: [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js:46-93]()

### Webhook Handling

Payment gateways communicate payment status changes through webhooks. The webhook handlers parse events, verify signatures, record transactions, and update order payment status.

**Common Webhook Processing Steps:**

1. Verify webhook signature using gateway-specific secrets
2. Parse event type and payment data
3. Locate corresponding order using metadata
4. Check for duplicate transactions
5. Record transaction in `payment_transaction` table
6. Update order payment status
7. Add activity log entry
8. Emit `order_placed` event if first successful transaction

Sources: [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js:19-148]()

## Supported Payment Methods

Evershop includes two payment gateway integrations out of the box:

### Stripe

Stripe provides credit card payment processing through the Stripe Elements UI and Payment Intents API. It supports both immediate capture and deferred authorization/capture workflows.

**Key Features:**
- Secure client-side payment form using Stripe Elements
- Webhook-based status updates
- Authorization and capture separation
- Refund support

See page **5.2 Stripe Integration** for detailed implementation.

Sources: [packages/evershop/src/modules/stripe/bootstrap.js:55-74]()

### PayPal

PayPal enables customers to pay using their PayPal accounts through redirect-based authentication and payment approval.

**Key Features:**
- Redirect to PayPal for payment approval
- Authorization and capture workflows
- Webhook support for status updates
- Void and refund operations

See page **5.3 PayPal Integration** for detailed implementation.

Sources: [packages/evershop/src/modules/paypal/bootstrap.js:19-38]()

## Cash on Delivery

Evershop also includes a built-in cash on delivery (COD) payment method that does not require external gateway integration. This method allows orders to be placed without immediate payment, typically used for pay-on-delivery scenarios.

Sources: [packages/evershop/src/modules/cod/]()

## Order Payment Information

### Payment Data Storage

Order payment information is stored in multiple tables to track both the current state and historical transactions.

**Order Payment Fields**

| Field | Type | Description |
|-------|------|-------------|
| `payment_method` | String | Payment method code (e.g., 'stripe', 'paypal') |
| `payment_method_name` | String | Display name of payment method |
| `payment_status` | String | Current payment status code |
| `integration_order_id` | String | External gateway order/payment ID |
| `grand_total` | Decimal | Total order amount |
| `currency` | String | ISO currency code |

**Database Relationship Diagram**

```mermaid
erDiagram
    order ||--o{ payment_transaction : "has"
    order ||--o{ order_activity : "has"
    
    order {
        int order_id PK
        string uuid
        string payment_method
        string payment_method_name
        string payment_status
        string integration_order_id
        decimal grand_total
        string currency
    }
    
    payment_transaction {
        int payment_transaction_id PK
        int payment_transaction_order_id FK
        string transaction_id
        decimal amount
        string transaction_type
        string payment_action
    }
    
    order_activity {
        int order_activity_id PK
        int order_activity_order_id FK
        string comment
        boolean customer_notified
        timestamp created_at
    }
```

Sources: [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:7-99](), [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js:46-78]()

## 4. Payment Processing Workflow

### 4.1 Checkout Process

The checkout process is managed through the checkout context, which handles payment method selection and order placement.

1. Payment methods are loaded from the server via the `getPaymentMethods` function
2. The customer selects a payment method, which is stored in the checkout context
3. When all checkout steps are completed, the order is placed via the `placeOrder` function
4. After order placement, payment processing begins based on the selected payment method

Sources: [packages/evershop/src/components/common/context/checkout.jsx]()

### 4.2 Stripe Payment Processing

Stripe payments use Elements for secure payment form rendering and client-side processing:

1. The `CheckoutForm` component renders Stripe Elements after order placement
2. A payment intent is created through the `createPaymentIntentApi`
3. Payment is confirmed with customer billing details
4. Payment status updates are handled through webhooks
   - `payment_intent.succeeded` for captured payments
   - `payment_intent.amount_capturable_updated` for authorized payments

The authorization/capture flow is controlled by the `stripePaymentMode` setting, which can be configured as either "capture" (automatic capture) or "authorize" (manual capture).

Sources: [packages/evershop/src/components/frontStore/stripe/checkout/CheckoutForm.jsx](), [packages/evershop/src/modules/stripe/api/createPaymentIntent/createPaymentIntent.js](), [packages/evershop/src/modules/stripe/pages/frontStore/checkout/Stripe.jsx]()

### 4.3 PayPal Payment Processing

PayPal payments involve redirecting the customer to PayPal to approve the payment:

1. A PayPal order is created with the order details through `paypalCreateOrder`
2. The customer is redirected to PayPal to approve the payment
3. Upon return, the payment is either authorized or captured based on the `paypalPaymentIntent` setting
4. Payment transactions are recorded in the database

The authorization/capture flow is controlled by the `paypalPaymentIntent` setting, which can be set to "CAPTURE" or "AUTHORIZE".

Sources: [packages/evershop/src/modules/paypal/api/paypalCreateOrder/[bodyParser]createOrder.js](), [packages/evershop/src/modules/paypal/api/paypalAuthorizePayment/[bodyParser]authorize.js](), [packages/evershop/src/modules/paypal/api/paypalCapturePayment/[bodyParser]capture.js]()

## 5. Admin Payment Management

### 5.1 Capturing Authorized Payments

For payments that were initially authorized but not captured, administrators can capture them later:

1. **PayPal**: The `PaypalCaptureButton` component allows capturing previously authorized PayPal payments
2. **Stripe**: Authorized Stripe payments can be captured through the admin interface

Sources: [packages/evershop/src/modules/paypal/pages/admin/orderEdit/PaypalCaptureButton.jsx](), [packages/evershop/src/modules/stripe/api/capturePaymentIntent/capturePaymentIntent.js]()

### 5.2 Refunding Payments

For completed payments, administrators can process refunds:

1. **Stripe**: The `StripeRefundButton` component provides a refund interface for processing refunds

Sources: [packages/evershop/src/modules/paypal/pages/admin/orderEdit/StripeRefundButton.jsx]()

## 6. Webhook Handling

Payment webhooks are crucial for asynchronous payment status updates:

### 6.1 Stripe Webhooks

The Stripe webhook handler ([packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js]()) processes several event types:

- `payment_intent.succeeded`: Updates the order status to "paid" and records the transaction
- `payment_intent.amount_capturable_updated`: Updates the order status to "authorized"
- `payment_intent.canceled`: Updates the order status to "canceled"

The webhook endpoint is secured using the `stripe-signature` header and the endpoint secret.

Sources: [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js]()

## 7. Configuration

Payment gateways require proper configuration to function:

### 7.1 Stripe Configuration

- `stripePublishableKey`: The publishable API key from Stripe
- `stripeSecretKey`: The secret API key for server-side operations
- `stripeEndpointSecret`: Secret for validating webhook signatures
- `stripePaymentMode`: Payment mode ("capture" or "authorize")

### 7.2 PayPal Configuration

- `paypalPaymentStatus`: Enabled status (1 for enabled)
- `paypalPaymentIntent`: Payment intent ("CAPTURE" or "AUTHORIZE")
- Paypal API credentials (managed through the PayPal service)

## 8. Extending Payment System

The payment system can be extended to add new payment gateways or customize existing ones:

1. Create a new module in the `packages/evershop/src/modules/` directory
2. Implement the necessary APIs for payment processing
3. Create frontend components for payment method selection and form rendering
4. Register the payment method through the module bootstrap process

The PayPal module's bootstrap ([packages/evershop/src/modules/paypal/bootstrap.js]()) demonstrates how to register and validate a payment method.

Sources: [packages/evershop/src/modules/paypal/bootstrap.js]()

## 9. Error Handling

Payment integrations include robust error handling:

1. API responses follow consistent error status codes:
   - `INVALID_PAYLOAD` (400) for invalid requests
   - `INTERNAL_SERVER_ERROR` (500) for server errors
   
2. Frontend components display errors to customers using toast notifications

3. Transaction recording includes error states to maintain an audit trail

Sources: [packages/evershop/src/modules/paypal/api/paypalCreateOrder/[bodyParser]createOrder.js](), [packages/evershop/src/components/frontStore/stripe/checkout/CheckoutForm.jsx]()

## Related Pages

- For information about the overall checkout process, see [Checkout System](#3.2)
- For order management details, see [Order Management System](#3.3)

---

# Page: Payment Method Registration

# Payment Method Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js](packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js)
- [packages/evershop/src/modules/checkout/services/getAvailablePaymentMethods.ts](packages/evershop/src/modules/checkout/services/getAvailablePaymentMethods.ts)
- [packages/evershop/src/modules/checkout/services/index.ts](packages/evershop/src/modules/checkout/services/index.ts)
- [packages/evershop/src/modules/paypal/bootstrap.js](packages/evershop/src/modules/paypal/bootstrap.js)
- [packages/evershop/src/modules/stripe/bootstrap.js](packages/evershop/src/modules/stripe/bootstrap.js)
- [packages/evershop/tsconfig.json](packages/evershop/tsconfig.json)

</details>



## Purpose and Scope

This document explains how payment methods are registered and integrated into the Evershop checkout system. It covers the payment method registration API, validation mechanisms, and integration with the cart field resolution engine. For details on specific payment gateway implementations, see [Stripe Integration](#5.2) and [PayPal Integration](#5.3). For information on the broader checkout flow, see [Checkout Flow and GraphQL API](#4.2.3).

## Payment Method Architecture

Evershop implements a registry-based payment method system that allows extensions to register payment methods dynamically during the bootstrap phase. Payment methods register themselves with a factory pattern that provides initialization logic and validation rules. The system validates available payment methods at runtime based on configuration settings and business rules.

**Payment Method Registration Flow**

```mermaid
graph TB
    BOOT["Bootstrap Phase"]
    EXT_STRIPE["Stripe Extension<br/>bootstrap.js"]
    EXT_PAYPAL["PayPal Extension<br/>bootstrap.js"]
    EXT_COD["COD Extension<br/>bootstrap.js"]
    
    REG["registerPaymentMethod()"]
    PROC_REG["Processor Registry<br/>checkoutPaymentMethods"]
    
    CART["Cart DataObject"]
    GET_METHODS["getAvailablePaymentMethods()"]
    VALIDATE["Validate Methods<br/>call validator()"]
    METHODS_LIST["Available Methods List"]
    
    BOOT --> EXT_STRIPE
    BOOT --> EXT_PAYPAL
    BOOT --> EXT_COD
    
    EXT_STRIPE --> REG
    EXT_PAYPAL --> REG
    EXT_COD --> REG
    
    REG --> PROC_REG
    
    CART --> GET_METHODS
    GET_METHODS --> PROC_REG
    PROC_REG --> VALIDATE
    VALIDATE --> METHODS_LIST
    CART --> METHODS_LIST
```

**Sources:** [packages/evershop/src/modules/checkout/services/getAvailablePaymentMethods.ts:1-60](), [packages/evershop/src/modules/stripe/bootstrap.js:1-76](), [packages/evershop/src/modules/paypal/bootstrap.js:1-40]()

## PaymentMethodFactory Interface

The payment method registration system uses the `PaymentMethodFactory` type, which defines two core functions: `init` and `validator`.

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `init` | `() => PaymentMethodInfo \| Promise<PaymentMethodInfo>` | Yes | Returns the payment method's code and display name |
| `validator` | `() => boolean \| Promise<boolean>` | No | Determines if the method is currently available |

The `PaymentMethodInfo` type returned by `init` contains:

| Property | Type | Description |
|----------|------|-------------|
| `code` | `string` | Unique identifier for the payment method (e.g., "stripe", "paypal") |
| `name` | `string` | Display name shown to customers during checkout |

**Type Definitions**

```mermaid
classDiagram
    class PaymentMethodFactory {
        +init() PaymentMethodInfo|Promise
        +validator() boolean|Promise
    }
    
    class PaymentMethodInfo {
        +string code
        +string name
    }
    
    class registerPaymentMethod {
        +registerPaymentMethod(factory)
    }
    
    class getAvailablePaymentMethods {
        +getAvailablePaymentMethods() Promise
    }
    
    PaymentMethodFactory --> PaymentMethodInfo : returns
    registerPaymentMethod --> PaymentMethodFactory : accepts
    getAvailablePaymentMethods --> PaymentMethodInfo : returns array
```

**Sources:** [packages/evershop/src/modules/checkout/services/getAvailablePaymentMethods.ts:3-11]()

## Registration Function

The `registerPaymentMethod` function adds a payment method to the system by registering it with the `checkoutPaymentMethods` processor.

**Function Signature**

```typescript
function registerPaymentMethod(factory: PaymentMethodFactory): void
```

The function uses `addProcessor` to append the factory to the array of registered payment methods. Each extension calls this function during its bootstrap phase.

**Registration Implementation**

```mermaid
sequenceDiagram
    participant Extension
    participant registerPaymentMethod
    participant addProcessor
    participant ProcessorRegistry
    
    Extension->>registerPaymentMethod: registerPaymentMethod(factory)
    registerPaymentMethod->>addProcessor: addProcessor('checkoutPaymentMethods', callback)
    addProcessor->>ProcessorRegistry: Register callback
    Note over ProcessorRegistry: Callback appends factory<br/>to methods array
```

**Sources:** [packages/evershop/src/modules/checkout/services/getAvailablePaymentMethods.ts:55-59]()

## Payment Method Validation

The `getAvailablePaymentMethods` function retrieves all registered payment methods and filters them based on their validator functions. This function is called during cart field resolution to determine which payment methods are available for the current checkout session.

**Validation Process**

1. Retrieve all registered factories from the `checkoutPaymentMethods` processor
2. Validate that each factory has the required `init` and `validator` functions
3. Call `init()` on each factory to get method information
4. Check for duplicate method codes and throw an error if found
5. Call `validator()` (if provided) to determine availability
6. Return array of available payment methods

**Validation Flow**

```mermaid
graph TB
    START["getAvailablePaymentMethods()"]
    GET_PROC["getValue('checkoutPaymentMethods')"]
    VALIDATE_STRUCT["Validate Factory Structure<br/>init & validator functions"]
    LOOP_START["For Each Factory"]
    CALL_INIT["Call factory.init()"]
    CHECK_DUP["Check for Duplicate Code"]
    ERROR["Throw Error:<br/>Duplicate payment method code"]
    CALL_VAL["Call factory.validator()"]
    CHECK_RESULT["validator() returns true?"]
    ADD_METHOD["Add to applicableMethods"]
    SKIP["Skip Method"]
    RETURN["Return applicableMethods[]"]
    
    START --> GET_PROC
    GET_PROC --> VALIDATE_STRUCT
    VALIDATE_STRUCT --> LOOP_START
    LOOP_START --> CALL_INIT
    CALL_INIT --> CHECK_DUP
    CHECK_DUP -->|Duplicate Found| ERROR
    CHECK_DUP -->|Unique| CALL_VAL
    CALL_VAL --> CHECK_RESULT
    CHECK_RESULT -->|Yes| ADD_METHOD
    CHECK_RESULT -->|No| SKIP
    ADD_METHOD --> LOOP_START
    SKIP --> LOOP_START
    LOOP_START -->|All Processed| RETURN
```

**Sources:** [packages/evershop/src/modules/checkout/services/getAvailablePaymentMethods.ts:17-48]()

## Integration with Cart Field Resolution

The payment method system integrates with the cart's DataObject field resolution engine. The `payment_method` field is registered in the cart's base fields with a resolver that validates the selected payment method against the list of available methods.

**Payment Method Field Resolution**

The `payment_method` field resolver performs the following steps:

1. Retrieve available payment methods by calling `getAvailablePaymentMethods()`
2. Check if the provided payment method code exists in the available methods
3. Set appropriate error messages if the method is unavailable or missing
4. Return the validated payment method code or null

**Cart Field Resolution for Payment Method**

```mermaid
graph TB
    RESOLVER["payment_method resolver"]
    GET_METHODS["getAvailablePaymentMethods()"]
    CHECK_EXISTS["Check if paymentMethod<br/>in available methods"]
    VALID["Valid Method"]
    SET_ERROR_UNAVAIL["setError('payment_method',<br/>'Payment method X not available')"]
    SET_ERROR_REQ["setError('payment_method',<br/>'Payment method is required')"]
    CLEAR_ERROR["setError('payment_method', undefined)"]
    RETURN_CODE["Return paymentMethod code"]
    RETURN_NULL["Return null"]
    
    RESOLVER --> GET_METHODS
    GET_METHODS --> CHECK_EXISTS
    CHECK_EXISTS -->|Method exists| VALID
    CHECK_EXISTS -->|Method not in list| SET_ERROR_UNAVAIL
    CHECK_EXISTS -->|paymentMethod is null| SET_ERROR_REQ
    VALID --> CLEAR_ERROR
    CLEAR_ERROR --> RETURN_CODE
    SET_ERROR_UNAVAIL --> RETURN_NULL
    SET_ERROR_REQ --> RETURN_NULL
```

The `payment_method_name` field depends on `payment_method` and looks up the display name from the available methods list.

**Sources:** [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:680-718]()

## Stripe Payment Method Example

The Stripe extension demonstrates a complete payment method registration in its bootstrap file. It registers the payment method with configuration-based and database-based validation logic.

**Stripe Registration Structure**

```mermaid
graph TB
    BOOT["Stripe bootstrap.js"]
    REGISTER["registerPaymentMethod()"]
    INIT["init function"]
    VALIDATOR["validator function"]
    
    GET_SETTING["getSetting('stripeDisplayName')"]
    CHECK_CONFIG["getConfig('system.stripe')"]
    CHECK_STATUS["Check stripeStatus == 1"]
    
    HOOK["hookAfter('changePaymentStatus')"]
    CANCEL["cancelPaymentIntent()"]
    
    BOOT --> REGISTER
    BOOT --> HOOK
    
    REGISTER --> INIT
    REGISTER --> VALIDATOR
    
    INIT --> GET_SETTING
    GET_SETTING --> INIT
    
    VALIDATOR --> CHECK_CONFIG
    CHECK_CONFIG --> CHECK_STATUS
    CHECK_STATUS -->|Status = 1| RETURN_TRUE["Return true"]
    CHECK_STATUS -->|Status != 1| RETURN_FALSE["Return false"]
    
    HOOK -->|status = 'canceled'<br/>method = 'stripe'| CANCEL
```

**Stripe Factory Implementation Details**

The `init` function returns:
- `code`: `'stripe'`
- `name`: Retrieved from `getSetting('stripeDisplayName', 'Stripe')`

The `validator` function:
- Checks configuration at `system.stripe.status`
- Falls back to database setting `stripePaymentStatus`
- Returns `true` only if status equals `1`

**Sources:** [packages/evershop/src/modules/stripe/bootstrap.js:55-74]()

## PayPal Payment Method Example

The PayPal extension follows the same registration pattern as Stripe, with its own configuration keys and validator logic.

**PayPal Registration Structure**

| Component | Implementation |
|-----------|----------------|
| Method Code | `'paypal'` |
| Display Name | Retrieved from `getSetting('paypalDisplayName', 'PayPal')` |
| Configuration Path | `system.paypal.status` or database setting `paypalPaymentStatus` |
| Validation Logic | Returns `true` if status equals `1` |
| Cancellation Hook | Calls `voidPaymentTransaction()` when payment status changes to `'canceled'` |

**Sources:** [packages/evershop/src/modules/paypal/bootstrap.js:19-38]()

## Creating a Custom Payment Method

To implement a custom payment method, create a bootstrap file in your extension that calls `registerPaymentMethod` with appropriate factory functions:

**Required Steps**

1. Import `registerPaymentMethod` from the checkout services module
2. Import `getSetting` or `getConfig` for configuration retrieval
3. Define an `init` function that returns method code and display name
4. Define a `validator` function that checks if the method should be enabled
5. Call `registerPaymentMethod` with the factory object
6. Optionally register hooks for payment lifecycle events

**Factory Pattern Structure**

```mermaid
graph LR
    FACTORY["PaymentMethodFactory Object"]
    INIT["init: async () => ({...})"]
    VALIDATOR["validator: async () => {...}"]
    CODE["code: 'custom_method'"]
    NAME["name: Display Name"]
    CHECK_CONFIG["Check Configuration"]
    RETURN_BOOL["Return boolean"]
    
    FACTORY --> INIT
    FACTORY --> VALIDATOR
    INIT --> CODE
    INIT --> NAME
    VALIDATOR --> CHECK_CONFIG
    CHECK_CONFIG --> RETURN_BOOL
```

**Sources:** [packages/evershop/src/modules/checkout/services/getAvailablePaymentMethods.ts:8-11](), [packages/evershop/src/modules/stripe/bootstrap.js:55-74](), [packages/evershop/src/modules/paypal/bootstrap.js:19-38]()

## Payment Method Registry Internals

The payment method registry uses the processor pattern from Evershop's extension system. The `checkoutPaymentMethods` processor key stores an array of `PaymentMethodFactory` objects that accumulate as extensions register their methods.

**Registry Data Flow**

```mermaid
graph TB
    PROCESSOR_KEY["Processor Key:<br/>'checkoutPaymentMethods'"]
    INITIAL["Initial Value: []"]
    
    STRIPE_REG["Stripe calls<br/>registerPaymentMethod()"]
    PAYPAL_REG["PayPal calls<br/>registerPaymentMethod()"]
    CUSTOM_REG["Custom Extension calls<br/>registerPaymentMethod()"]
    
    ADD_PROC_1["addProcessor callback:<br/>[...methods, stripeFactory]"]
    ADD_PROC_2["addProcessor callback:<br/>[...methods, paypalFactory]"]
    ADD_PROC_3["addProcessor callback:<br/>[...methods, customFactory]"]
    
    GET_VALUE["getValue('checkoutPaymentMethods')"]
    EXECUTE["Execute all processors"]
    FINAL_ARRAY["Final Array:<br/>[stripeFactory, paypalFactory, customFactory]"]
    
    PROCESSOR_KEY --> INITIAL
    INITIAL --> STRIPE_REG
    STRIPE_REG --> ADD_PROC_1
    ADD_PROC_1 --> PAYPAL_REG
    PAYPAL_REG --> ADD_PROC_2
    ADD_PROC_2 --> CUSTOM_REG
    CUSTOM_REG --> ADD_PROC_3
    
    GET_VALUE --> EXECUTE
    EXECUTE --> ADD_PROC_1
    EXECUTE --> ADD_PROC_2
    EXECUTE --> ADD_PROC_3
    EXECUTE --> FINAL_ARRAY
```

The `getValue` function in `getAvailablePaymentMethods` includes a validator callback that ensures all registered factories conform to the expected structure with `init` and `validator` functions.

**Sources:** [packages/evershop/src/modules/checkout/services/getAvailablePaymentMethods.ts:21-35](), [packages/evershop/src/modules/checkout/services/getAvailablePaymentMethods.ts:56-58]()

## Error Handling and Validation

The payment method system implements several layers of validation to ensure data integrity and provide clear error messages.

**Validation Layers**

| Layer | Location | Purpose |
|-------|----------|---------|
| Structure Validation | `getAvailablePaymentMethods` | Ensures factories have required `init` and `validator` functions |
| Duplicate Detection | `getAvailablePaymentMethods` | Prevents multiple methods with the same code |
| Availability Validation | Payment method `validator` | Determines if method is enabled based on configuration |
| Cart Field Validation | `payment_method` field resolver | Validates selected method against available methods |

**Error Scenarios**

1. **Duplicate Method Code**: If two factories return the same `code` from their `init` function, `getAvailablePaymentMethods` throws an error with message: `"Duplicate payment method code: {code}"`

2. **Unavailable Method Selected**: If a customer selects a payment method that is not in the available methods list, the cart resolver sets an error: `"Payment method {paymentMethod} is not available"`

3. **No Method Selected**: If `payment_method` is null during checkout validation, the resolver sets an error: `"Payment method is required"`

**Sources:** [packages/evershop/src/modules/checkout/services/getAvailablePaymentMethods.ts:40-42](), [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:690-702]()

## Payment Method Lifecycle Integration

Payment methods can integrate with order lifecycle events using the hook system. Both Stripe and PayPal register `hookAfter` callbacks for the `changePaymentStatus` event to handle payment cancellation.

**Payment Cancellation Hook Pattern**

```mermaid
sequenceDiagram
    participant System
    participant changePaymentStatus
    participant hookAfter
    participant StripeHook
    participant PayPalHook
    participant PaymentGateway
    
    System->>changePaymentStatus: Change payment status to 'canceled'
    changePaymentStatus->>hookAfter: Trigger 'changePaymentStatus' hooks
    hookAfter->>StripeHook: Call if payment_method = 'stripe'
    hookAfter->>PayPalHook: Call if payment_method = 'paypal'
    
    StripeHook->>PaymentGateway: cancelPaymentIntent()
    PayPalHook->>PaymentGateway: voidPaymentTransaction()
```

**Hook Registration Pattern**

Both extensions use the same pattern:
1. Check if the status is `'canceled'`
2. Check if the order's `payment_method` matches the extension's method code
3. Call the appropriate gateway API to cancel/void the payment

**Sources:** [packages/evershop/src/modules/stripe/bootstrap.js:45-53](), [packages/evershop/src/modules/paypal/bootstrap.js:9-17]()

---

# Page: Stripe Integration

# Stripe Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/evershop/src/modules/catalog/graphql/types/Attribute/Attribute.admin.graphql](packages/evershop/src/modules/catalog/graphql/types/Attribute/Attribute.admin.graphql)
- [packages/evershop/src/modules/customer/graphql/types/Customer/Customer.admin.resolvers.js](packages/evershop/src/modules/customer/graphql/types/Customer/Customer.admin.resolvers.js)
- [packages/evershop/src/modules/graphql/services/graphqlMiddleware.js](packages/evershop/src/modules/graphql/services/graphqlMiddleware.js)
- [packages/evershop/src/modules/oms/api/cancelOrder/[context]borderParser[auth].js](packages/evershop/src/modules/oms/api/cancelOrder/[context]borderParser[auth].js)
- [packages/evershop/src/modules/oms/api/cancelOrder/cancelOrder.js](packages/evershop/src/modules/oms/api/cancelOrder/cancelOrder.js)
- [packages/evershop/src/modules/oms/api/cancelOrder/payloadSchema.json](packages/evershop/src/modules/oms/api/cancelOrder/payloadSchema.json)
- [packages/evershop/src/modules/oms/api/cancelOrder/route.json](packages/evershop/src/modules/oms/api/cancelOrder/route.json)
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.graphql](packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.graphql)
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js](packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js)
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js](packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js)
- [packages/evershop/src/modules/oms/graphql/types/Status/Status.graphql](packages/evershop/src/modules/oms/graphql/types/Status/Status.graphql)
- [packages/evershop/src/modules/oms/graphql/types/Status/Status.resolvers.js](packages/evershop/src/modules/oms/graphql/types/Status/Status.resolvers.js)
- [packages/evershop/src/modules/oms/migration/Version-1.0.1.js](packages/evershop/src/modules/oms/migration/Version-1.0.1.js)
- [packages/evershop/src/modules/oms/pages/admin/orderEdit/Activities.jsx](packages/evershop/src/modules/oms/pages/admin/orderEdit/Activities.jsx)
- [packages/evershop/src/modules/oms/pages/admin/orderEdit/Items.jsx](packages/evershop/src/modules/oms/pages/admin/orderEdit/Items.jsx)
- [packages/evershop/src/modules/oms/pages/admin/orderEdit/Payment.jsx](packages/evershop/src/modules/oms/pages/admin/orderEdit/Payment.jsx)
- [packages/evershop/src/modules/oms/pages/admin/orderEdit/TrackingButton.jsx](packages/evershop/src/modules/oms/pages/admin/orderEdit/TrackingButton.jsx)
- [packages/evershop/src/modules/promotion/graphql/types/Coupon/Coupon.admin.resolvers.js](packages/evershop/src/modules/promotion/graphql/types/Coupon/Coupon.admin.resolvers.js)
- [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js](packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js)

</details>



## Overview

The Stripe payment method integration enables credit card payment processing through the Stripe API. The integration consists of frontend components for payment form rendering, backend APIs for payment intent management, and webhook handlers for asynchronous payment status updates.

This page documents the Stripe payment flow, webhook event processing, payment intent creation and capture, and database integration patterns.

For information about the payment method registration system, see page 5.1. For PayPal integration, see page 5.3.

## Architecture Components

### API Endpoints

| Endpoint | Method | Route | Purpose |
|----------|--------|-------|---------|
| `createPaymentIntent` | POST | `/api/stripe/paymentIntents` | Creates Stripe PaymentIntent with order metadata |
| `capturePaymentIntent` | POST | `/orders/:id/stripeCapture` | Manually captures authorized PaymentIntent |
| `stripeWebHook` | POST | `/stripe/webhook` | Processes Stripe webhook events |

### Frontend Components

| Component | File Path | Purpose |
|-----------|-----------|---------|
| StripeMethod | `stripe/pages/frontStore/checkout/Stripe.jsx` | Renders Stripe payment option in checkout |
| CheckoutForm | `stripe/pages/frontStore/checkout/CheckoutForm.jsx` | Implements Stripe Elements form and payment confirmation |

### Key Backend Modules

| Module | File Path | Purpose |
|--------|-----------|---------|
| Webhook Handler | `stripe/api/stripeWebHook/[bodyJson]webhook.js` | Processes webhook events, updates order payment status |
| Payment Intent API | `stripe/api/createPaymentIntent/createPaymentIntent.js` | Creates PaymentIntent with cart/order data |
| Capture API | `stripe/api/capturePaymentIntent/capturePaymentIntent.js` | Captures authorized payment |

Sources: [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js:1-149](), [packages/evershop/src/modules/stripe/api/createPaymentIntent/createPaymentIntent.js:1-66](), [packages/evershop/src/modules/stripe/api/capturePaymentIntent/capturePaymentIntent.js:1-105]()

## System Architecture

The following diagram maps Stripe integration components to EverShop modules and external services:

```mermaid
graph TB
    subgraph Frontend["Frontend Components"]
        CheckoutPage["Checkout Page"]
        StripeMethod["StripeMethod<br/>stripe/pages/frontStore/checkout/Stripe.jsx"]
        CheckoutForm["CheckoutForm<br/>stripe/pages/frontStore/checkout/CheckoutForm.jsx"]
        StripeElements["Stripe Elements SDK"]
    end

    subgraph APIs["API Endpoints"]
        CreateIntent["POST /api/stripe/paymentIntents<br/>createPaymentIntent.js"]
        CaptureIntent["POST /orders/:id/stripeCapture<br/>capturePaymentIntent.js"]
        WebhookEndpoint["POST /stripe/webhook<br/>webhook.js"]
    end

    subgraph StripeServices["Stripe Cloud"]
        StripeAPI["Stripe API<br/>stripe.paymentIntents"]
        StripeWebhooks["Stripe Webhooks"]
    end

    subgraph CoreServices["Core Services"]
        UpdatePaymentStatus["updatePaymentStatus()<br/>oms/services/updatePaymentStatus.js"]
        AddActivityLog["addOrderActivityLog()<br/>oms/services/addOrderActivityLog.js"]
        EventEmitter["emit('order_placed')<br/>lib/event/emitter.js"]
    end

    subgraph Database["PostgreSQL"]
        OrderTable[("order table")]
        PaymentTxnTable[("payment_transaction table")]
        OrderActivityTable[("order_activity table")]
    end

    CheckoutPage --> StripeMethod
    StripeMethod --> CheckoutForm
    CheckoutForm --> StripeElements
    CheckoutForm --> CreateIntent
    
    CreateIntent --> StripeAPI
    CaptureIntent --> StripeAPI
    StripeWebhooks --> WebhookEndpoint
    
    WebhookEndpoint --> UpdatePaymentStatus
    WebhookEndpoint --> AddActivityLog
    WebhookEndpoint --> EventEmitter
    CaptureIntent --> UpdatePaymentStatus
    
    UpdatePaymentStatus --> OrderTable
    AddActivityLog --> OrderActivityTable
    WebhookEndpoint --> PaymentTxnTable
```

Sources: [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js:1-149](), [packages/evershop/src/modules/stripe/api/createPaymentIntent/createPaymentIntent.js:1-66](), [packages/evershop/src/modules/stripe/api/capturePaymentIntent/capturePaymentIntent.js:1-105](), [packages/evershop/src/modules/oms/services/updatePaymentStatus.js]()

## Payment Flow

The following sequence diagram illustrates the complete payment lifecycle with automatic and manual capture modes:

```mermaid
sequenceDiagram
    participant Customer
    participant CheckoutForm["CheckoutForm.jsx"]
    participant CreateIntent["createPaymentIntent.js"]
    participant StripeAPI["stripe.paymentIntents"]
    participant Webhook["webhook.js"]
    participant UpdateStatus["updatePaymentStatus()"]
    participant DB["PostgreSQL"]
    
    Customer->>CheckoutForm: Submit payment
    CheckoutForm->>CreateIntent: POST /api/stripe/paymentIntents<br/>{cart_id, order_id}
    
    CreateIntent->>StripeAPI: stripe.paymentIntents.create()<br/>metadata: {order_id}<br/>capture_method: automatic_async|manual
    StripeAPI-->>CreateIntent: {id, client_secret}
    CreateIntent-->>CheckoutForm: {clientSecret}
    
    CheckoutForm->>StripeAPI: stripe.confirmCardPayment(clientSecret)
    StripeAPI-->>CheckoutForm: {paymentIntent}
    
    alt Automatic Capture Mode
        StripeAPI->>Webhook: payment_intent.succeeded
        Webhook->>DB: insertOnUpdate('payment_transaction')<br/>{transaction_id, amount}
        Webhook->>UpdateStatus: updatePaymentStatus(order_id, 'paid')
        Webhook->>DB: INSERT INTO order_activity<br/>"Customer paid by using Stripe"
        Webhook->>Webhook: emit('order_placed', order)
    else Manual Capture Mode
        StripeAPI->>Webhook: payment_intent.amount_capturable_updated
        Webhook->>DB: insertOnUpdate('payment_transaction')<br/>{payment_action: 'authorize'}
        Webhook->>UpdateStatus: updatePaymentStatus(order_id, 'authorized')
        Webhook->>DB: INSERT INTO order_activity<br/>"Customer authorized by using Stripe"
        Webhook->>Webhook: emit('order_placed', order)
        
        Note over Webhook: Admin manually captures later
        Webhook->>StripeAPI: stripe.paymentIntents.capture(transaction_id)
        Webhook->>UpdateStatus: updatePaymentStatus(order_id, 'paid')
    else Payment Canceled
        StripeAPI->>Webhook: payment_intent.canceled
        Webhook->>UpdateStatus: updatePaymentStatus(order_id, 'canceled')
    end
```

Sources: [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js:19-149](), [packages/evershop/src/modules/stripe/api/createPaymentIntent/createPaymentIntent.js:13-66](), [packages/evershop/src/modules/stripe/api/capturePaymentIntent/capturePaymentIntent.js:1-105]()

## Payment Intent Creation

### API Endpoint

The `createPaymentIntent` API creates a Stripe PaymentIntent with order metadata.

**Endpoint:** `POST /api/stripe/paymentIntents`

**Request Body:**
```json
{
  "cart_id": "string",
  "order_id": "string"
}
```

**Response:**
```json
{
  "data": {
    "clientSecret": "pi_xxx_secret_xxx"
  }
}
```

### Implementation Flow

The API handler executes the following operations:

1. **Load Cart and Order:** Queries `cart` and `order` tables using cart UUID and order UUID [stripe/api/createPaymentIntent/createPaymentIntent.js:13-30]()

2. **Retrieve Configuration:** Loads Stripe credentials from `getConfig('system.stripe')` or `getSetting()` for `stripeSecretKey` and `stripePaymentMode` [stripe/api/createPaymentIntent/createPaymentIntent.js:31-39]()

3. **Calculate Amount:** Uses `zero-decimal-currencies` package to handle currency-specific decimal places [stripe/api/createPaymentIntent/createPaymentIntent.js:42-44]()

4. **Create PaymentIntent:** Calls `stripe.paymentIntents.create()` with:
   - `amount`: Cart grand total in currency's smallest unit
   - `currency`: Cart currency code
   - `capture_method`: `'automatic_async'` or `'manual'` based on configuration
   - `metadata`: `{order_id: order.uuid}` for webhook correlation
   [stripe/api/createPaymentIntent/createPaymentIntent.js:45-61]()

5. **Return Client Secret:** Sends `paymentIntent.client_secret` to frontend for payment confirmation [stripe/api/createPaymentIntent/createPaymentIntent.js:62-65]()

### Capture Mode Configuration

| `stripePaymentMode` | `capture_method` | Behavior |
|---------------------|------------------|----------|
| `'capture'` | `'automatic_async'` | Payment captured immediately after authorization |
| `'authorize'` | `'manual'` | Payment authorized but requires manual capture via API |

Sources: [packages/evershop/src/modules/stripe/api/createPaymentIntent/createPaymentIntent.js:1-66]()

## Payment Capture

### Manual Capture API

The `capturePaymentIntent` endpoint captures a previously authorized payment.

**Endpoint:** `POST /orders/:id/stripeCapture`

**Implementation:**

1. Loads order by UUID [stripe/api/capturePaymentIntent/capturePaymentIntent.js:22-28]()
2. Queries `payment_transaction` table for transaction with `payment_action = 'authorize'` [stripe/api/capturePaymentIntent/capturePaymentIntent.js:30-39]()
3. Calls `stripe.paymentIntents.capture(transaction_id)` [stripe/api/capturePaymentIntent/capturePaymentIntent.js:86]()
4. Updates order payment status to `'paid'` via `updatePaymentStatus()` [stripe/api/capturePaymentIntent/capturePaymentIntent.js:88]()
5. Adds activity log entry [stripe/api/capturePaymentIntent/capturePaymentIntent.js:90-96]()

Sources: [packages/evershop/src/modules/stripe/api/capturePaymentIntent/capturePaymentIntent.js:1-105]()

## Webhook Event Processing

### Webhook Endpoint

The webhook handler processes asynchronous Stripe events and updates order payment status.

**Endpoint:** `POST /stripe/webhook`

**Authentication:** Stripe signature verification using `stripe.webhooks.constructEvent()` [stripe/api/stripeWebHook/[bodyJson]webhook.js:42]()

### Event Processing Flow

The webhook handler [stripe/api/stripeWebHook/[bodyJson]webhook.js:19-149]() executes the following:

1. **Signature Verification:**
   - Retrieves `stripe-signature` header
   - Loads `stripeEndpointSecret` from config or settings
   - Verifies event authenticity via `stripe.webhooks.constructEvent()`

2. **Transaction Management:**
   - Starts database transaction via `startTransaction(connection)` [stripe/api/stripeWebHook/[bodyJson]webhook.js:43]()
   - Extracts `order_id` from `paymentIntent.metadata` [stripe/api/stripeWebHook/[bodyJson]webhook.js:45]()
   - Queries existing transaction record [stripe/api/stripeWebHook/[bodyJson]webhook.js:46-49]()
   - Loads order by UUID [stripe/api/stripeWebHook/[bodyJson]webhook.js:51-54]()

3. **Event Type Handling:**

### Supported Event Types

| Event Type | Payment Status Update | Database Operations |
|------------|----------------------|---------------------|
| `payment_intent.succeeded` | `'paid'` | `insertOnUpdate('payment_transaction')` with `payment_action: 'Manual'/'Automatic'`<br/>`updatePaymentStatus(order_id, 'paid')`<br/>`addOrderActivityLog()`<br/>`emit('order_placed')` |
| `payment_intent.amount_capturable_updated` | `'authorized'` | `insertOnUpdate('payment_transaction')` with `payment_action: 'authorize'`<br/>`updatePaymentStatus(order_id, 'authorized')`<br/>`addOrderActivityLog()`<br/>`emit('order_placed')` |
| `payment_intent.canceled` | `'canceled'` | `updatePaymentStatus(order_id, 'canceled')` |

### Event: payment_intent.succeeded

Triggered when payment is successfully captured (automatic capture mode).

**Processing Steps:**

1. **Insert/Update Transaction Record:**
   ```javascript
   insertOnUpdate('payment_transaction', ['transaction_id', 'payment_transaction_order_id'])
     .given({
       amount: parseFloat(display(paymentIntent.amount, paymentIntent.currency)),
       payment_transaction_order_id: order.order_id,
       transaction_id: paymentIntent.id,
       transaction_type: 'online',
       payment_action: paymentIntent.capture_method === 'manual' ? 'Manual' : 'Automatic'
     })
   ```
   [stripe/api/stripeWebHook/[bodyJson]webhook.js:64-78]()

2. **Update Payment Status:** Calls `updatePaymentStatus(order.order_id, 'paid', connection)` [stripe/api/stripeWebHook/[bodyJson]webhook.js:81]()

3. **Add Activity Log:** Logs "Customer paid by using Stripe. Transaction ID: {id}" [stripe/api/stripeWebHook/[bodyJson]webhook.js:84-89]()

4. **Emit Event:** Fires `order_placed` event for post-processing [stripe/api/stripeWebHook/[bodyJson]webhook.js:92]()

### Event: payment_intent.amount_capturable_updated

Triggered when payment is authorized but not yet captured (manual capture mode).

**Processing Steps:**

1. **Insert/Update Transaction Record:** Same as `succeeded` but with `payment_action: 'authorize'` [stripe/api/stripeWebHook/[bodyJson]webhook.js:99-115]()

2. **Update Payment Status:** Calls `updatePaymentStatus(order.order_id, 'authorized', connection)` [stripe/api/stripeWebHook/[bodyJson]webhook.js:118]()

3. **Add Activity Log:** Logs "Customer authorized by using Stripe. Transaction ID: {id}" [stripe/api/stripeWebHook/[bodyJson]webhook.js:120-125]()

4. **Emit Event:** Fires `order_placed` event [stripe/api/stripeWebHook/[bodyJson]webhook.js:127]()

### Event: payment_intent.canceled

Triggered when payment is canceled or fails.

**Processing:** Calls `updatePaymentStatus(order.order_id, 'canceled', connection)` [stripe/api/stripeWebHook/[bodyJson]webhook.js:133]()

### Transaction Safety

All webhook operations execute within a database transaction:
- `startTransaction(connection)` begins transaction [stripe/api/stripeWebHook/[bodyJson]webhook.js:43]()
- `commit(connection)` commits on success [stripe/api/stripeWebHook/[bodyJson]webhook.js:140]()
- `rollback(connection)` reverts on error [stripe/api/stripeWebHook/[bodyJson]webhook.js:145]()

Sources: [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js:1-149]()

## Configuration

### Required Settings

The Stripe integration requires the following configuration values, loaded via `getConfig('system.stripe')` or `getSetting()`:

| Setting Key | Type | Purpose | Used In |
|------------|------|---------|---------|
| `stripePublishableKey` | string | Client-side Stripe API key | Frontend initialization |
| `stripeSecretKey` | string | Server-side Stripe API key | Payment intent creation, capture, webhooks |
| `stripeEndpointSecret` | string | Webhook signature verification secret | `webhook.js` signature validation |
| `stripePaymentMode` | enum | Payment capture mode: `'capture'` or `'authorize'` | Determines `capture_method` in PaymentIntent |
| `stripeDislayName` | string | Payment method display name | Checkout UI |

### Configuration Loading Pattern

APIs load configuration with fallback logic:

```javascript
// From createPaymentIntent.js
const stripeConfig = getConfig('system.stripe', {});
let stripeSecretKey;
if (stripeConfig.secretKey) {
  stripeSecretKey = stripeConfig.secretKey;
} else {
  stripeSecretKey = await getSetting('stripeSecretKey', '');
}
```

This pattern allows configuration via:
1. Configuration files: `config/*.json` with `system.stripe.*` keys
2. Admin settings: Stored in `setting` table

Sources: [packages/evershop/src/modules/stripe/api/createPaymentIntent/createPaymentIntent.js:31-39](), [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js:25-40]()

## Database Schema Integration

### payment_transaction Table

Stores Stripe payment transaction records with the following schema:

| Column | Type | Purpose |
|--------|------|---------|
| `payment_transaction_id` | int | Primary key |
| `payment_transaction_order_id` | int | Foreign key to `order.order_id` |
| `transaction_id` | string | Stripe PaymentIntent ID (e.g., `pi_xxx`) |
| `transaction_type` | string | Always `'online'` for Stripe |
| `amount` | decimal | Payment amount in decimal format |
| `payment_action` | string | `'Automatic'`, `'Manual'`, or `'authorize'` |

### Database Operations

The webhook handler uses `insertOnUpdate()` for upsert operations:

```javascript
insertOnUpdate('payment_transaction', ['transaction_id', 'payment_transaction_order_id'])
  .given({
    amount: parseFloat(display(paymentIntent.amount, paymentIntent.currency)),
    payment_transaction_order_id: order.order_id,
    transaction_id: paymentIntent.id,
    transaction_type: 'online',
    payment_action: paymentIntent.capture_method === 'manual' ? 'Manual' : 'Automatic'
  })
  .execute(connection);
```

This ensures idempotent webhook processing - duplicate events update the same record.

Sources: [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js:64-78](), [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js:99-115]()

### order Table Updates

Payment status updates modify the `order` table via `updatePaymentStatus()`:

| Status | Triggered By |
|--------|--------------|
| `'paid'` | `payment_intent.succeeded` event |
| `'authorized'` | `payment_intent.amount_capturable_updated` event |
| `'canceled'` | `payment_intent.canceled` event |

Sources: [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js:81](), [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js:118](), [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js:133]()

### order_activity Table

Activity logs are created via `addOrderActivityLog()` for audit trail:

```javascript
await addOrderActivityLog(
  order.order_id,
  `Customer paid by using Stripe. Transaction ID: ${paymentIntent.id}`,
  false, // customer_notified
  connection
);
```

Sources: [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js:84-89](), [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js:120-125]()

## Order Status Resolution

### Payment Status Mapping

The OMS module resolves order status based on payment and shipment status. Stripe payment status values integrate with this system:

| Payment Status | Description | Set By |
|----------------|-------------|--------|
| `pending` | Order created, payment not yet processed | Order creation |
| `authorized` | Payment authorized, awaiting capture | `payment_intent.amount_capturable_updated` |
| `paid` | Payment successfully captured | `payment_intent.succeeded` |
| `canceled` | Payment failed or canceled | `payment_intent.canceled` |

### Status Object Structure

GraphQL resolvers return status objects with metadata:

```javascript
{
  code: 'paid',
  name: 'Paid',
  badge: 'success',
  progress: 'complete'
}
```

This structure is defined in `oms.order.paymentStatus` configuration and resolved by `Order.paymentStatus` GraphQL resolver.

Sources: [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js:72-85](), [packages/evershop/src/modules/oms/graphql/types/Status/Status.graphql:1-40]()

## Event System Integration

### order_placed Event

Both successful payment events emit the `order_placed` event for downstream processing:

```javascript
await emit('order_placed', { ...order });
```

This event fires after:
- `payment_intent.succeeded` → payment status updated to `'paid'`
- `payment_intent.amount_capturable_updated` → payment status updated to `'authorized'`

### Event Subscribers

Event subscribers can register to handle `order_placed` for operations such as:
- Email notifications (order confirmation, payment receipt)
- Inventory deduction
- Third-party system synchronization
- Analytics tracking

The event system is documented in page 2.4.

Sources: [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js:92](), [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js:127]()

## Error Handling

The Stripe integration includes comprehensive error handling to manage payment failures gracefully:

1. **Front-end Error Handling** - Displays user-friendly error messages for card declines and other payment issues
2. **API Error Handling** - Returns appropriate HTTP status codes and error messages for API issues
3. **Webhook Error Handling** - Logs errors and returns appropriate responses to Stripe

This ensures that payment failures do not disrupt the customer experience and provides clear information for troubleshooting.

Sources: [packages/evershop/src/components/frontStore/stripe/checkout/CheckoutForm.jsx:144-148](), [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js:145-149]()

---

# Page: PayPal Integration

# PayPal Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js](packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js)
- [packages/evershop/src/modules/checkout/services/getAvailablePaymentMethods.ts](packages/evershop/src/modules/checkout/services/getAvailablePaymentMethods.ts)
- [packages/evershop/src/modules/checkout/services/index.ts](packages/evershop/src/modules/checkout/services/index.ts)
- [packages/evershop/src/modules/paypal/bootstrap.js](packages/evershop/src/modules/paypal/bootstrap.js)
- [packages/evershop/src/modules/stripe/bootstrap.js](packages/evershop/src/modules/stripe/bootstrap.js)
- [packages/evershop/tsconfig.json](packages/evershop/tsconfig.json)

</details>



## Purpose and Scope

This document describes the PayPal payment gateway integration in Evershop. It covers the payment method registration system, order lifecycle hooks, transaction management, and configuration. For the general payment method registration architecture, see [Payment Method Registration](#5.1). For the Stripe payment integration, see [Stripe Integration](#5.2).

## Architecture Overview

The PayPal integration follows the extension pattern, registering itself as a payment method through the bootstrap system and hooking into order lifecycle events to manage payment transactions.

```mermaid
graph TB
    subgraph "PayPal Module"
        BOOTSTRAP["bootstrap.js"]
        VOID_SERVICE["voidPaymentTransaction()"]
    end
    
    subgraph "Payment Registry System"
        REGISTER["registerPaymentMethod()"]
        GET_METHODS["getAvailablePaymentMethods()"]
        REGISTRY["checkoutPaymentMethods processor"]
    end
    
    subgraph "Configuration"
        CONFIG["system.paypal.status"]
        SETTING_STATUS["paypalPaymentStatus setting"]
        SETTING_NAME["paypalDisplayName setting"]
    end
    
    subgraph "Order Lifecycle"
        HOOK_AFTER["hookAfter('changePaymentStatus')"]
        ORDER_STATUS["Order Status Changes"]
    end
    
    subgraph "Cart System"
        CART["Cart DataObject"]
        PAYMENT_METHOD_FIELD["payment_method field"]
        PAYMENT_NAME_FIELD["payment_method_name field"]
    end
    
    BOOTSTRAP --> REGISTER
    BOOTSTRAP --> HOOK_AFTER
    
    REGISTER --> REGISTRY
    REGISTRY --> GET_METHODS
    
    GET_METHODS --> CART
    CART --> PAYMENT_METHOD_FIELD
    PAYMENT_METHOD_FIELD --> PAYMENT_NAME_FIELD
    
    CONFIG --> BOOTSTRAP
    SETTING_STATUS --> BOOTSTRAP
    SETTING_NAME --> BOOTSTRAP
    
    HOOK_AFTER --> ORDER_STATUS
    ORDER_STATUS --> VOID_SERVICE
```

**Sources:** [packages/evershop/src/modules/paypal/bootstrap.js:1-40](), [packages/evershop/src/modules/checkout/services/getAvailablePaymentMethods.ts:1-60]()

## Payment Method Registration

PayPal registers itself as a payment method during the bootstrap phase using the `registerPaymentMethod()` function. This registration includes two key components: initialization and validation.

### Registration Structure

The PayPal module calls `registerPaymentMethod()` with a factory object containing:

| Property | Type | Purpose |
|----------|------|---------|
| `init` | `async () => PaymentMethodInfo` | Returns payment method code and display name |
| `validator` | `async () => boolean` | Validates whether PayPal is enabled |

The `init` function returns:
- `code`: `'paypal'` - Unique identifier for the payment method
- `name`: Display name from `paypalDisplayName` setting (defaults to `'PayPal'`)

The `validator` function checks:
1. Configuration object `system.paypal.status` 
2. If not present, falls back to `paypalPaymentStatus` setting
3. Returns `true` if status equals `1`, otherwise `false`

```mermaid
sequenceDiagram
    participant Bootstrap as "paypal/bootstrap.js"
    participant Register as "registerPaymentMethod()"
    participant Processor as "checkoutPaymentMethods processor"
    participant GetMethods as "getAvailablePaymentMethods()"
    participant Cart as "Cart System"
    
    Bootstrap->>Register: factory object {init, validator}
    Register->>Processor: addProcessor('checkoutPaymentMethods')
    
    Note over Cart: During cart field resolution
    Cart->>GetMethods: Request available methods
    GetMethods->>Processor: getValue('checkoutPaymentMethods')
    
    loop For each registered method
        GetMethods->>GetMethods: await method.init()
        GetMethods->>GetMethods: await method.validator()
        alt validator returns true
            GetMethods->>GetMethods: Add to applicableMethods[]
        end
    end
    
    GetMethods->>Cart: Return PaymentMethodInfo[]
    Cart->>Cart: Validate payment_method field
```

**Sources:** [packages/evershop/src/modules/paypal/bootstrap.js:19-38](), [packages/evershop/src/modules/checkout/services/getAvailablePaymentMethods.ts:55-59](), [packages/evershop/src/modules/checkout/services/getAvailablePaymentMethods.ts:17-48]()

## Configuration System

PayPal configuration follows a two-tier priority system:

1. **Primary Source**: Configuration object at `system.paypal`
   - Accessed via `getConfig('system.paypal', {})`
   - If `status` property exists, it is used directly

2. **Fallback Source**: Database settings
   - `paypalPaymentStatus`: Enables/disables PayPal (0 = disabled, 1 = enabled)
   - `paypalDisplayName`: Customer-facing payment method name

### Configuration Resolution Flow

```mermaid
graph LR
    VALIDATOR["validator() function"]
    GET_CONFIG["getConfig('system.paypal')"]
    GET_SETTING["getSetting('paypalPaymentStatus')"]
    STATUS_CHECK["parseInt(status) === 1?"]
    RESULT["return boolean"]
    
    VALIDATOR --> GET_CONFIG
    GET_CONFIG --> |"has status property"| STATUS_CHECK
    GET_CONFIG --> |"no status property"| GET_SETTING
    GET_SETTING --> STATUS_CHECK
    STATUS_CHECK --> RESULT
```

**Sources:** [packages/evershop/src/modules/paypal/bootstrap.js:24-37]()

## Cart Integration

The cart system integrates PayPal through field resolution in the `Cart` DataObject. Two fields are relevant:

### `payment_method` Field

Located in the cart base fields registration, this field:
- Accepts a payment method code string
- Validates against available payment methods from `getAvailablePaymentMethods()`
- Sets validation errors if the method is invalid or unavailable

**Validation Logic:**
- If `paymentMethod` is provided and valid: Sets error to `undefined`, returns method code
- If `paymentMethod` is provided but invalid: Sets error message, returns `null`
- If `paymentMethod` is `null`: Sets "required" error, returns `null`

### `payment_method_name` Field

Depends on `payment_method` field and resolves the human-readable name:
- Fetches available methods via `getAvailablePaymentMethods()`
- Finds matching method by code
- Returns `method.name` if found, otherwise returns the code itself

**Sources:** [packages/evershop/src/modules/checkout/services/cart/registerCartBaseFields.js:680-718]()

## Order Lifecycle Integration

PayPal integrates with the order management system through the `hookAfter` mechanism, specifically listening to payment status changes.

### Payment Status Change Hook

The PayPal module registers a hook that executes after any payment status change:

```mermaid
graph TD
    TRIGGER["changePaymentStatus event"]
    HOOK["hookAfter handler"]
    STATUS_CHECK{"status === 'canceled'?"}
    METHOD_CHECK{"order.payment_method === 'paypal'?"}
    VOID["voidPaymentTransaction(orderID)"]
    RETURN_EARLY["return (no action)"]
    
    TRIGGER --> HOOK
    HOOK --> STATUS_CHECK
    STATUS_CHECK -->|"no"| RETURN_EARLY
    STATUS_CHECK -->|"yes"| METHOD_CHECK
    METHOD_CHECK -->|"no"| RETURN_EARLY
    METHOD_CHECK -->|"yes"| VOID
```

**Hook Parameters:**
- `order`: Complete order object
- `orderID`: Order identifier
- `status`: New payment status value

**Conditional Execution:**
1. Hook returns early if `status !== 'canceled'`
2. Hook returns early if `order.payment_method !== 'paypal'`
3. Only if both conditions pass, calls `voidPaymentTransaction(orderID)`

This ensures PayPal transactions are properly voided when orders are canceled, preventing charges for unfulfilled orders.

**Sources:** [packages/evershop/src/modules/paypal/bootstrap.js:9-17]()

## Transaction Void Service

The `voidPaymentTransaction()` service handles the cancellation of PayPal payment authorizations. This service is invoked when:
- An order's payment status changes to `'canceled'`
- The order was paid via PayPal

### Service Location

The void service is imported from:
```
packages/evershop/src/modules/paypal/services/voidPaymentTransaction.js
```

The service likely communicates with PayPal's API to void authorized transactions, preventing the capture of funds from the customer's PayPal account.

**Sources:** [packages/evershop/src/modules/paypal/bootstrap.js:6](), [packages/evershop/src/modules/paypal/bootstrap.js:16]()

## Webhook Processing

Based on the high-level architecture diagrams, PayPal integration includes webhook handling for asynchronous payment updates. The webhook system follows Evershop's pattern where:

- External payment systems communicate via webhooks
- Webhooks update payment statuses in the order service
- Events are processed asynchronously through the event system

PayPal webhooks likely handle events such as:
- Payment authorization complete
- Payment captured
- Payment failed
- Refund processed

The webhook endpoints would be registered in the PayPal module's route definitions and process incoming webhook payloads to update order payment statuses accordingly.

**Sources:** Inferred from architecture overview (Diagram 4: Data Flow Architecture)

## Module File Structure

The PayPal module follows Evershop's standard module structure:

```
packages/evershop/src/modules/paypal/
├── bootstrap.js                          # Module initialization and registration
├── services/
│   └── voidPaymentTransaction.js        # Transaction void service
└── [additional files]                    # Routes, GraphQL schemas, webhooks
```

### Bootstrap File Responsibilities

The `bootstrap.js` file serves as the module entry point and:
1. Imports required services and utilities
2. Registers the PayPal payment method
3. Hooks into order lifecycle events
4. Exports a default async function executed during application startup

**Sources:** [packages/evershop/src/modules/paypal/bootstrap.js:1-40]()

## Payment Method Comparison

The following table compares PayPal integration with Stripe, illustrating the consistent payment method pattern:

| Aspect | PayPal | Stripe |
|--------|--------|--------|
| **Method Code** | `'paypal'` | `'stripe'` |
| **Bootstrap File** | `modules/paypal/bootstrap.js` | `modules/stripe/bootstrap.js` |
| **Status Config Key** | `system.paypal.status` or `paypalPaymentStatus` | `system.stripe.status` or `stripePaymentStatus` |
| **Display Name Setting** | `paypalDisplayName` | `stripeDisplayName` |
| **Cancel Hook** | `voidPaymentTransaction()` | `cancelPaymentIntent()` |
| **Registration Pattern** | `registerPaymentMethod()` | `registerPaymentMethod()` |

Both integrations follow identical patterns, demonstrating the extensibility of Evershop's payment system architecture.

**Sources:** [packages/evershop/src/modules/paypal/bootstrap.js:1-40](), [packages/evershop/src/modules/stripe/bootstrap.js:1-76]()

---

# Page: Extension System

# Extension System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/create-evershop-app/README.md](packages/create-evershop-app/README.md)
- [packages/create-evershop-app/createEverShopApp.js](packages/create-evershop-app/createEverShopApp.js)
- [packages/create-evershop-app/package.json](packages/create-evershop-app/package.json)
- [packages/evershop/package.json](packages/evershop/package.json)
- [packages/evershop/src/lib/webpack/util/parseGraphqlByFile.js](packages/evershop/src/lib/webpack/util/parseGraphqlByFile.js)
- [packages/evershop/src/lib/widget/tests/unit/widgetManager.test.js](packages/evershop/src/lib/widget/tests/unit/widgetManager.test.js)
- [packages/evershop/src/lib/widget/widgetManager.ts](packages/evershop/src/lib/widget/widgetManager.ts)
- [packages/evershop/src/modules/auth/migration/Version-1.0.1.js](packages/evershop/src/modules/auth/migration/Version-1.0.1.js)
- [packages/evershop/src/modules/catalog/bootstrap.js](packages/evershop/src/modules/catalog/bootstrap.js)
- [packages/evershop/src/modules/cms/bootstrap.js](packages/evershop/src/modules/cms/bootstrap.js)
- [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js](packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js)
- [packages/evershop/src/modules/cms/pages/admin/widgetGrid/NewWidgetButton.tsx](packages/evershop/src/modules/cms/pages/admin/widgetGrid/NewWidgetButton.tsx)
- [packages/evershop/src/modules/cms/pages/admin/widgetNew/typeValidate.js](packages/evershop/src/modules/cms/pages/admin/widgetNew/typeValidate.js)
- [packages/evershop/src/modules/cms/services/widget/loadWidgetInstances.js](packages/evershop/src/modules/cms/services/widget/loadWidgetInstances.js)

</details>



## Purpose and Scope

This document describes the extension architecture in Evershop, including how extensions integrate with the core platform, the bootstrap pattern for registering extension capabilities, and the registry systems that enable extensibility. For information about creating custom extensions, see [Creating Extensions](#6.1). For details on hooks and processors, see [Hooks and Processors](#6.3). For the bootstrap pattern implementation details, see [Bootstrap Pattern](#6.2).

## Extension Architecture Overview

Evershop implements a modular extension system where extensions are independent packages that register capabilities during application bootstrap. Extensions can add functionality without modifying core code by utilizing various registry systems.

```mermaid
graph TB
    subgraph "Extension Package Structure"
        EXT_DIR["extensions/my-extension/"]
        EXT_PKG["package.json"]
        EXT_BOOT["bootstrap.js"]
        EXT_SERVICES["services/"]
        EXT_COMPONENTS["components/"]
    end
    
    subgraph "Core Application"
        APP_BOOT["Application Bootstrap"]
        REGISTRY["Registry Systems"]
        MODULES["Core Modules"]
    end
    
    subgraph "Registries"
        PROC_REG["Processor Registry<br/>addProcessor()"]
        HOOK_REG["Hook Registry<br/>hookBefore/hookAfter()"]
        WIDGET_REG["Widget Registry<br/>registerWidget()"]
        CONFIG_REG["Configuration Schema"]
    end
    
    EXT_DIR --> EXT_PKG
    EXT_DIR --> EXT_BOOT
    EXT_DIR --> EXT_SERVICES
    EXT_DIR --> EXT_COMPONENTS
    
    APP_BOOT --> EXT_BOOT
    EXT_BOOT --> PROC_REG
    EXT_BOOT --> HOOK_REG
    EXT_BOOT --> WIDGET_REG
    EXT_BOOT --> CONFIG_REG
    
    PROC_REG --> REGISTRY
    HOOK_REG --> REGISTRY
    WIDGET_REG --> REGISTRY
    CONFIG_REG --> REGISTRY
    
    REGISTRY --> MODULES
```

**Sources:** [packages/evershop/package.json:1-247](), [package.json:1-61](), High-level Diagram 6

## Extension Loading and Configuration

Extensions are enabled through the application configuration file. The `system.extensions` array declares which extensions to load and their file paths.

**Configuration Structure:**

| Property | Type | Description |
|----------|------|-------------|
| `name` | string | Unique identifier for the extension |
| `resolve` | string | Path to extension directory relative to project root |
| `enabled` | boolean | Whether the extension is active |

**Example configuration:**

```json
{
  "system": {
    "extensions": [
      {
        "name": "sample",
        "resolve": "extensions/sample",
        "enabled": true
      }
    ]
  }
}
```

Extensions are loaded during application bootstrap, after core modules but before the application starts processing requests. Each enabled extension's `bootstrap.js` file is executed to register capabilities.

**Sources:** [packages/create-evershop-app/createEverShopApp.js:616-631](), High-level Diagram 6

## Bootstrap Pattern

Extensions register their capabilities through a default export function in their `bootstrap.js` file. This function is executed once during application startup and provides access to all core services and registries.

```mermaid
graph LR
    subgraph "Bootstrap Execution Flow"
        START["Application Start"]
        LOAD_CORE["Load Core Modules"]
        LOAD_EXT["Load Extensions"]
        EXEC_BOOT["Execute bootstrap.js"]
        REGISTER["Register Capabilities"]
        APP_READY["Application Ready"]
    end
    
    START --> LOAD_CORE
    LOAD_CORE --> LOAD_EXT
    LOAD_EXT --> EXEC_BOOT
    EXEC_BOOT --> REGISTER
    REGISTER --> APP_READY
```

**Bootstrap file structure:**

```javascript
export default () => {
  // Register processors
  addProcessor('processorName', handlerFunction, priority);
  
  // Extend configuration schema
  addProcessor('configurationSchema', (schema) => {
    merge(schema, {...});
    return schema;
  });
  
  // Register widgets
  registerWidget({
    type: 'widget_type',
    name: 'Widget Name',
    // ...
  });
  
  // Set configuration defaults
  config.util.setModuleDefaults('moduleName', {...});
};
```

**Sources:** [packages/evershop/src/modules/cms/bootstrap.js:1-241](), [packages/evershop/src/modules/catalog/bootstrap.js:1-159](), High-level Diagram 6

## Processor Registry

The processor registry implements a chain-of-responsibility pattern where multiple handlers can process data sequentially. Processors are registered with a name (identifier), handler function, and priority value.

### Processor Registration

```javascript
addProcessor(name, handler, priority)
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | string | Unique identifier for the processor chain |
| `handler` | function | Function that processes and returns data |
| `priority` | number | Execution order (lower numbers execute first) |

**Common processor chains:**

| Processor Name | Purpose | Example Usage |
|----------------|---------|---------------|
| `configurationSchema` | Extend application configuration validation schema | Add new config sections |
| `cartItemFields` | Define cart item data fields and resolvers | Add custom pricing fields |
| `productCollectionFilters` | Register filters for product queries | Add search filters |
| `categoryCollectionFilters` | Register filters for category queries | Add sorting options |
| `attributeCollectionFilters` | Register filters for attribute queries | Add filtering criteria |
| `cmsPageCollectionFilters` | Register filters for CMS page queries | Add status filters |
| `widgetCollectionFilters` | Register filters for widget queries | Add type filters |

### Configuration Schema Extension

Extensions can extend the configuration schema by adding a processor to the `configurationSchema` chain. This enables validation and IntelliSense for extension-specific configuration.

```javascript
addProcessor('configurationSchema', (schema) => {
  merge(schema, {
    properties: {
      myExtension: {
        type: 'object',
        properties: {
          apiKey: {
            type: 'string'
          },
          enabled: {
            type: 'boolean'
          }
        }
      }
    }
  });
  return schema;
});
```

**Sources:** [packages/evershop/src/modules/cms/bootstrap.js:12-133](), [packages/evershop/src/modules/catalog/bootstrap.js:18-64](), [packages/evershop/src/lib/util/registry.js]()

## Widget Registry System

The widget registry manages CMS content blocks that can be placed in different areas of the storefront and admin panel. Widgets consist of two React components: a settings component (for configuration) and a display component (for rendering).

### Widget Registration API

```mermaid
graph TB
    subgraph "Widget Lifecycle"
        REGISTER["registerWidget(widget)"]
        VALIDATE["Validate Widget Properties"]
        STORE["Store in WidgetManager"]
        FREEZE["Freeze on First Read"]
        RENDER["Render in Areas"]
    end
    
    subgraph "Widget Properties"
        TYPE["type: string"]
        NAME["name: string"]
        DESC["description: string"]
        SETTING["settingComponent: path"]
        COMP["component: path"]
        ENABLED["enabled: boolean"]
        DEFAULTS["defaultSettings: object"]
    end
    
    REGISTER --> VALIDATE
    VALIDATE --> STORE
    STORE --> FREEZE
    FREEZE --> RENDER
    
    TYPE --> VALIDATE
    NAME --> VALIDATE
    DESC --> VALIDATE
    SETTING --> VALIDATE
    COMP --> VALIDATE
    ENABLED --> VALIDATE
    DEFAULTS --> VALIDATE
```

### Widget Interface

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `type` | string | Yes | Unique identifier (alphanumeric and underscores only) |
| `name` | string | Yes | Display name for admin UI |
| `description` | string | No | Brief description of widget purpose |
| `settingComponent` | string | Yes | Absolute path to settings React component (must start with uppercase) |
| `component` | string | Yes | Absolute path to display React component (must start with uppercase) |
| `enabled` | boolean | No | Whether widget is available (default: true) |
| `defaultSettings` | object | No | Default configuration values |

### Widget Manager Functions

```javascript
// Register new widget
registerWidget(widget: Widget): boolean

// Update existing widget properties
updateWidget(widgetType: string, updates: Partial<Widget>): boolean

// Remove widget
removeWidget(widgetType: string): boolean

// Retrieve widget by type
getWidget(widgetType: string): Widget | undefined

// Check if widget exists
hasWidget(widgetType: string): boolean

// Get all widgets (freezes manager)
getAllWidgets(): Widget[]

// Get enabled widgets only (freezes manager)
getEnabledWidgets(): Widget[]
```

### Widget Manager Immutability

The widget manager enforces immutability after the first read operation (`getAllWidgets()` or `getEnabledWidgets()`). Once frozen, attempting to call `registerWidget()`, `updateWidget()`, or `removeWidget()` throws an error. This ensures all widget registration happens during the bootstrap phase.

**Example widget registration:**

```javascript
import path from 'path';
import { CONSTANTS } from '../../lib/helpers.js';
import { registerWidget } from '../../lib/widget/widgetManager.js';

export default () => {
  registerWidget({
    type: 'text_block',
    settingComponent: path.resolve(
      CONSTANTS.MODULESPATH,
      'cms/components/TextBlockSetting.js'
    ),
    component: path.resolve(
      CONSTANTS.MODULESPATH,
      'cms/components/TextBlock.js'
    ),
    name: 'Text block',
    description: 'Add rich text content',
    defaultSettings: {
      className: 'page-width'
    },
    enabled: true
  });
};
```

**Sources:** [packages/evershop/src/lib/widget/widgetManager.ts:1-385](), [packages/evershop/src/modules/cms/bootstrap.js:157-215](), [packages/evershop/src/lib/widget/tests/unit/widgetManager.test.js:1-168]()

## Extension Points

Extensions can hook into various points in the application to extend functionality. These extension points are implemented through processor chains, hooks, and field registries.

### Collection Filters

Collection filters enable extensions to add query filters for data collections. Filters are registered via processor chains specific to each entity type.

**Available collection filter processors:**

- `productCollectionFilters` - Filters for product queries
- `categoryCollectionFilters` - Filters for category queries  
- `collectionCollectionFilters` - Filters for collection queries
- `attributeCollectionFilters` - Filters for attribute queries
- `attributeGroupCollectionFilters` - Filters for attribute group queries
- `cmsPageCollectionFilters` - Filters for CMS page queries
- `widgetCollectionFilters` - Filters for widget queries

**Example: Adding custom product filter:**

```javascript
addProcessor('productCollectionFilters', (filters) => {
  filters.push({
    key: 'onSale',
    operation: ['eq'],
    callback: (query, operation, value) => {
      if (value === true) {
        query.andWhere('sale_price', 'IS NOT', null);
      }
    }
  });
  return filters;
}, 10);
```

**Sources:** [packages/evershop/src/modules/catalog/bootstrap.js:84-138](), [packages/evershop/src/modules/cms/bootstrap.js:217-239]()

### Cart Field Registration

Extensions can add custom fields to cart items through the `cartItemFields` processor. This enables custom pricing calculations, discounts, or metadata.

**Example: Adding cart item field:**

```javascript
import { addProcessor } from '../../lib/util/registry.js';

export default () => {
  addProcessor('cartItemFields', (fields) => {
    fields.push({
      key: 'customField',
      resolver: async (item) => {
        // Calculate custom field value
        return computedValue;
      },
      dependencies: ['qty', 'finalPrice']
    });
    return fields;
  }, 0);
};
```

**Sources:** [packages/evershop/src/modules/catalog/bootstrap.js:16-17](), High-level Diagram 7

### GraphQL Type Extensions

Extensions can add GraphQL type extensions, queries, mutations, and resolvers by placing `.graphql` schema files and corresponding resolvers in their directory structure following the same conventions as core modules.

**Sources:** High-level Diagram 6

## Widget Instance Loading

Widget instances are loaded dynamically based on the current route and widget configuration. The loading logic determines which widgets to display and where.

```mermaid
graph TB
    subgraph "Widget Loading Flow"
        REQ["Request with currentRoute"]
        CHECK_ADMIN{"Is Admin Route?"}
        CHECK_EDIT{"Is widgetEdit or widgetNew?"}
        QUERY_DB["Query widget table"]
        FILTER_ENABLED["Filter by status=true"]
        FILTER_ROUTE["Filter by route match"]
        FILTER_TYPE["Filter by enabled types"]
        RETURN["Return widget instances"]
    end
    
    REQ --> CHECK_ADMIN
    CHECK_ADMIN -->|Yes| CHECK_EDIT
    CHECK_ADMIN -->|No| QUERY_DB
    CHECK_EDIT -->|widgetEdit| QUERY_DB
    CHECK_EDIT -->|widgetNew| FILTER_TYPE
    CHECK_EDIT -->|Other| RETURN
    QUERY_DB --> FILTER_ENABLED
    FILTER_ENABLED --> FILTER_ROUTE
    FILTER_ROUTE --> FILTER_TYPE
    FILTER_TYPE --> RETURN
```

Widget instances are stored in the `widget` database table with the following key fields:

| Field | Type | Description |
|-------|------|-------------|
| `uuid` | string | Unique identifier |
| `type` | string | Widget type (must be registered) |
| `area` | string | Area ID where widget appears |
| `sort_order` | integer | Display order within area |
| `status` | boolean | Whether widget is active |
| `route` | jsonb | Array of route IDs where widget displays |
| `settings` | jsonb | Widget-specific configuration |

**Route matching:** The `route` field supports wildcard matching - widgets with `["all"]` display on all routes, while specific route IDs target individual pages.

**Sources:** [packages/evershop/src/modules/cms/services/widget/loadWidgetInstances.js:1-51](), [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js:1-166]()

## GraphQL Integration

Extensions integrate with the GraphQL API through widget type resolvers and queries. The `widgetTypes` query retrieves all registered widget metadata for the admin UI.

**Available queries:**

- `widgetTypes` - Returns all registered widget types with metadata
- `widgetType(code: String!)` - Returns specific widget type by code
- `textWidget(...)` - Renders text widget with provided settings
- `bannerWidget(...)` - Renders banner widget with provided settings
- `slideshowWidget(...)` - Renders slideshow widget with provided settings
- `basicMenuWidget(...)` - Renders menu widget with provided settings

**Example GraphQL query:**

```graphql
query {
  widgetTypes {
    code
    name
    description
    settingComponent
    component
    defaultSettings
    createWidgetUrl
  }
}
```

**Sources:** [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js:24-50](), [packages/evershop/src/modules/cms/pages/admin/widgetGrid/NewWidgetButton.tsx:66-75]()

## Extension Package Structure

Extensions follow a standard directory structure within the `extensions/` folder. Each extension is a separate npm package with its own `package.json`.

**Standard structure:**

```
extensions/
└── my-extension/
    ├── package.json
    ├── bootstrap.js
    ├── services/
    │   └── customService.js
    ├── components/
    │   ├── admin/
    │   └── storefront/
    ├── graphql/
    │   ├── types/
    │   └── resolvers/
    └── migration/
        └── Version-1.0.0.js
```

**Package.json requirements:**

```json
{
  "name": "@evershop/my-extension",
  "version": "1.0.0",
  "dependencies": {
    "@evershop/evershop": "^2.0.0"
  }
}
```

Extensions are managed as workspace packages in the root `package.json`:

```json
{
  "workspaces": [
    "packages/*",
    "extensions/*"
  ]
}
```

**Sources:** [package.json:6-8](), [packages/create-evershop-app/createEverShopApp.js:639-647](), High-level Diagram 1

## Built-in Extensions

Evershop includes several built-in extensions in the monorepo:

| Extension | Purpose | Dependencies |
|-----------|---------|--------------|
| `s3_file_storage` | AWS S3 file storage integration | `@aws-sdk/client-s3` |
| `azure_file_storage` | Azure Blob storage integration | `@azure/storage-blob` |
| `sendgrid` | Email service via SendGrid | `@sendgrid/mail` |
| `resend` | Email service via Resend | `resend`, `handlebars` |
| `google_login` | Google OAuth authentication | - |
| `product_review` | Product reviews and ratings | - |
| `agegate` | Age verification gate | - |

These extensions demonstrate the extension patterns and serve as reference implementations.

**Sources:** [package-lock.json:47-128]()

## Widget Component Requirements

Widget components must follow specific naming and structure conventions to be registered successfully.

### File Naming Rules

1. Component filenames must start with an uppercase letter
2. Only `.js` file extension is supported  
3. Files must exist and be resolvable at registration time

### Component Structure

**Setting Component:** Receives widget settings as props and renders the configuration UI:

```javascript
export default function MyWidgetSetting({ setting, saveSettings }) {
  return (
    <div>
      {/* Configuration form */}
    </div>
  );
}
```

**Display Component:** Receives settings and renders the widget:

```javascript
export default function MyWidget({ settings }) {
  return (
    <div>
      {/* Widget content */}
    </div>
  );
}
```

### Component Validation

The widget manager validates components during registration:

- Checks if path resolves to an existing file
- Verifies file has `.js` extension
- Ensures filename starts with uppercase letter
- Throws descriptive errors if validation fails

**Sources:** [packages/evershop/src/lib/widget/widgetManager.ts:15-32](), [packages/evershop/src/lib/widget/widgetManager.ts:41-51](), [packages/evershop/src/lib/widget/widgetManager.ts:108-154]()

## GraphQL Query Parsing for Widgets

Extensions can use special helper functions in GraphQL queries within React components that are automatically processed during build time.

### Special Query Functions

**`getContextValue(path)`** - Retrieves values from the request context:

```javascript
export const query = `
  query {
    product(id: getContextValue("productId")) {
      name
    }
  }
`;
```

**`getWidgetSetting(key)`** - Retrieves widget settings:

```javascript
export const query = `
  query {
    collection(id: getWidgetSetting("collectionId")) {
      products {
        name
      }
    }
  }
`;
```

These functions are transformed during webpack compilation into base64-encoded placeholders that are resolved at runtime with actual values.

**Processing steps:**

1. Extract query string from component file
2. Replace `getContextValue(...)` with `"getContextValue_<base64>"`
3. Replace `getWidgetSetting(...)` with `"getWidgetSetting_<base64>"`
4. Parse and validate GraphQL syntax
5. Rename query fields with unique aliases to avoid conflicts
6. Extract and rename variables

**Sources:** [packages/evershop/src/lib/webpack/util/parseGraphqlByFile.js:1-225]()

---

# Page: Creating Extensions

# Creating Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/create-evershop-app/README.md](packages/create-evershop-app/README.md)
- [packages/create-evershop-app/createEverShopApp.js](packages/create-evershop-app/createEverShopApp.js)
- [packages/create-evershop-app/package.json](packages/create-evershop-app/package.json)
- [packages/evershop/package.json](packages/evershop/package.json)
- [packages/evershop/src/modules/auth/migration/Version-1.0.1.js](packages/evershop/src/modules/auth/migration/Version-1.0.1.js)

</details>



This document provides a practical guide for developing custom extensions in Evershop. Extensions are independent modules that add or modify functionality without changing the core platform code. They live in the `extensions/` directory and integrate through the extension system's registries and hooks.

For information about extension bootstrap files and processor registration, see [Bootstrap Pattern](#6.2). For details about the hook system and processor pattern, see [Hooks and Processors](#6.3).

---

## Extension System Overview

Extensions in Evershop are standalone npm packages that extend platform functionality. The monorepo uses npm/yarn workspaces to manage extensions alongside core packages, allowing each extension to maintain its own dependencies and versioning while integrating seamlessly with the core platform.

### Extension Architecture

```mermaid
graph TB
    subgraph "Workspace Root"
        ROOT["package.json<br/>workspaces: extensions/*"]
    end
    
    subgraph "Core Platform"
        EVERSHOP["@evershop/evershop<br/>Core Package"]
    end
    
    subgraph "Extensions Directory"
        EXT1["extensions/sample<br/>Sample Extension"]
        EXT2["extensions/s3_file_storage<br/>S3 Storage"]
        EXT3["extensions/stripe<br/>Payment Gateway"]
        EXT4["extensions/sendgrid<br/>Email Service"]
        EXT_CUSTOM["extensions/my-extension<br/>Custom Extension"]
    end
    
    subgraph "Configuration"
        CONFIG["config/default.json<br/>system.extensions[]"]
    end
    
    ROOT -->|manages| EXT1
    ROOT -->|manages| EXT2
    ROOT -->|manages| EXT3
    ROOT -->|manages| EXT4
    ROOT -->|manages| EXT_CUSTOM
    
    EXT1 -->|depends on| EVERSHOP
    EXT2 -->|depends on| EVERSHOP
    EXT3 -->|depends on| EVERSHOP
    EXT4 -->|depends on| EVERSHOP
    EXT_CUSTOM -->|depends on| EVERSHOP
    
    CONFIG -->|enables/disables| EXT1
    CONFIG -->|enables/disables| EXT2
    CONFIG -->|enables/disables| EXT3
    CONFIG -->|enables/disables| EXT4
    CONFIG -->|enables/disables| EXT_CUSTOM
```

**Sources:** [package.json:6-8](), [packages/create-evershop-app/createEverShopApp.js:621-630]()

---

## Extension Directory Structure

Extensions follow a standardized directory structure within the `extensions/` folder at the project root. Each extension is a self-contained package with its own `package.json` and module organization.

### Standard Extension Layout

```mermaid
graph TB
    subgraph "Project Root"
        WORKSPACE["package.json<br/>workspace root"]
    end
    
    subgraph "extensions/my-extension/"
        PKG["package.json<br/>extension metadata"]
        
        subgraph "Module Directories"
            PAGES["pages/<br/>route handlers"]
            SERVICES["services/<br/>business logic"]
            MIGRATION["migration/<br/>database migrations"]
            BOOTSTRAP["bootstrap.js<br/>initialization"]
        end
        
        subgraph "Frontend Assets"
            COMPONENTS["components/<br/>React components"]
            GRAPHQL["graphql/<br/>schema extensions"]
        end
        
        subgraph "Configuration"
            CONFIG_SCHEMA["config/<br/>schema definitions"]
        end
    end
    
    WORKSPACE -->|includes| PKG
    PKG --> PAGES
    PKG --> SERVICES
    PKG --> MIGRATION
    PKG --> BOOTSTRAP
    PKG --> COMPONENTS
    PKG --> GRAPHQL
    PKG --> CONFIG_SCHEMA
```

### Directory Breakdown

| Directory | Purpose | Required |
|-----------|---------|----------|
| `package.json` | Extension metadata, dependencies, and npm configuration | Yes |
| `bootstrap.js` | Entry point for registering processors, hooks, and configuration | No |
| `pages/` | Route handlers and middleware for HTTP endpoints | No |
| `services/` | Business logic, data operations, and service layer code | No |
| `migration/` | Database migration files for extension-specific schema changes | No |
| `components/` | React components for admin and storefront UI | No |
| `graphql/` | GraphQL schema extensions and resolvers | No |
| `config/` | Configuration schema definitions for admin settings | No |

**Sources:** [packages/create-evershop-app/createEverShopApp.js:639-647](), [package.json:6-8]()

---

## Extension Package Configuration

Each extension requires a `package.json` file to define its metadata, dependencies, and integration with the workspace system.

### Minimal package.json Structure

```json
{
  "name": "@evershop/my-extension",
  "version": "1.0.0",
  "description": "My custom Evershop extension",
  "main": "index.js",
  "license": "GNU GENERAL PUBLIC LICENSE 3.0",
  "dependencies": {},
  "engines": {
    "node": ">= 20.0.0"
  }
}
```

### Package Naming Conventions

| Pattern | Usage | Example |
|---------|-------|---------|
| `@evershop/extension-name` | Official or published extensions | `@evershop/s3_file_storage` |
| `extension-name` | Local/private extensions | `my-custom-extension` |
| Snake case | Multi-word names | `s3_file_storage`, `azure_file_storage` |

### Dependencies on Core Platform

Extensions typically depend on the core `@evershop/evershop` package to access platform services, utilities, and types:

```json
{
  "dependencies": {
    "@evershop/evershop": "^2.1.0"
  }
}
```

### Available Core Exports

The core platform exposes various modules through package exports that extensions can import:

| Export Path | Purpose | Typical Usage |
|-------------|---------|---------------|
| `@evershop/evershop/lib/event` | Event emitter | Emitting custom events |
| `@evershop/evershop/lib/router` | Routing utilities | Adding custom routes |
| `@evershop/evershop/lib/widget` | Widget manager | Registering widgets |
| `@evershop/evershop/lib/postgres` | Database connection | Querying database |
| `@evershop/evershop/lib/log` | Logger | Application logging |
| `@evershop/evershop/graphql/services` | GraphQL services | Extending GraphQL API |
| `@evershop/evershop/catalog/services` | Catalog services | Product/category operations |
| `@evershop/evershop/checkout/services` | Checkout services | Cart/order operations |

**Sources:** [packages/evershop/package.json:14-106](), [package-lock.json:101-124]()

---

## Creating a New Extension

There are two approaches to creating a new extension: manual creation or using the scaffolding tools provided by `create-evershop-app`.

### Extension Creation Flow

```mermaid
graph TB
    START["Start Extension Development"]
    
    subgraph "Approach 1: Manual Creation"
        MANUAL_DIR["Create extensions/my-extension/<br/>directory"]
        MANUAL_PKG["Create package.json<br/>with metadata"]
        MANUAL_FILES["Create bootstrap.js<br/>and module files"]
    end
    
    subgraph "Approach 2: Copy Sample"
        SAMPLE["Copy extensions/sample/<br/>as template"]
        CUSTOMIZE["Customize package.json<br/>and module structure"]
    end
    
    subgraph "Registration"
        CONFIG["Add extension to<br/>config/default.json"]
        INSTALL["Run npm install<br/>to link workspace"]
    end
    
    subgraph "Development"
        CODE["Implement extension logic<br/>in modules"]
        TEST["Test extension functionality"]
    end
    
    START --> MANUAL_DIR
    START --> SAMPLE
    
    MANUAL_DIR --> MANUAL_PKG
    MANUAL_PKG --> MANUAL_FILES
    MANUAL_FILES --> CONFIG
    
    SAMPLE --> CUSTOMIZE
    CUSTOMIZE --> CONFIG
    
    CONFIG --> INSTALL
    INSTALL --> CODE
    CODE --> TEST
```

### Manual Extension Creation Steps

1. **Create Extension Directory**
   ```bash
   mkdir -p extensions/my-extension
   cd extensions/my-extension
   ```

2. **Initialize package.json**
   ```bash
   npm init -y
   ```
   
   Edit the generated `package.json` to match the naming conventions and add core dependencies.

3. **Create Bootstrap File** (optional)
   
   Create `bootstrap.js` as the entry point for registering processors and hooks:
   ```javascript
   export default function bootstrap() {
     // Extension initialization logic
   }
   ```

4. **Create Module Structure**
   
   Add directories as needed:
   ```bash
   mkdir -p pages services migration components graphql config
   ```

### Using Sample Extension as Template

When using `create-evershop-app`, a sample extension is automatically created. You can copy this as a starting point:

```bash
cp -r extensions/sample extensions/my-extension
cd extensions/my-extension
# Edit package.json to change name and metadata
```

**Sources:** [packages/create-evershop-app/createEverShopApp.js:639-647](), [packages/create-evershop-app/createEverShopApp.js:275-306]()

---

## Extension Registration and Configuration

Extensions must be registered in the application configuration to be loaded by the platform. The extension system reads the configuration during bootstrap to determine which extensions to initialize.

### Configuration Structure

```mermaid
graph LR
    subgraph "config/default.json"
        CONFIG_ROOT["Configuration Root"]
        
        subgraph "system.extensions[]"
            EXT_ENTRY_1["Extension Entry<br/>name: sample<br/>resolve: extensions/sample<br/>enabled: true"]
            EXT_ENTRY_2["Extension Entry<br/>name: stripe<br/>resolve: extensions/stripe<br/>enabled: true"]
            EXT_ENTRY_3["Extension Entry<br/>name: my-extension<br/>resolve: extensions/my-extension<br/>enabled: false"]
        end
    end
    
    subgraph "Runtime Loading"
        LOADER["Extension Loader"]
        ENABLED["Load Enabled Extensions"]
        SKIP["Skip Disabled Extensions"]
    end
    
    CONFIG_ROOT --> EXT_ENTRY_1
    CONFIG_ROOT --> EXT_ENTRY_2
    CONFIG_ROOT --> EXT_ENTRY_3
    
    EXT_ENTRY_1 -->|enabled: true| LOADER
    EXT_ENTRY_2 -->|enabled: true| LOADER
    EXT_ENTRY_3 -->|enabled: false| SKIP
    
    LOADER --> ENABLED
```

### Extension Configuration Entry

Add your extension to `config/default.json`:

```json
{
  "system": {
    "extensions": [
      {
        "name": "my-extension",
        "resolve": "extensions/my-extension",
        "enabled": true
      }
    ]
  }
}
```

### Configuration Properties

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `name` | string | Yes | Unique identifier for the extension |
| `resolve` | string | Yes | Path to extension directory relative to project root |
| `enabled` | boolean | Yes | Whether the extension should be loaded at runtime |

### Enabling/Disabling Extensions

To temporarily disable an extension without removing it, set `enabled` to `false`:

```json
{
  "name": "my-extension",
  "resolve": "extensions/my-extension",
  "enabled": false
}
```

The platform will skip loading disabled extensions during the bootstrap phase.

**Sources:** [packages/create-evershop-app/createEverShopApp.js:616-636]()

---

## Extension Development Workflow

The typical workflow for developing an extension involves iterative development with hot reloading support in development mode.

### Development Lifecycle

```mermaid
graph TB
    subgraph "Initial Setup"
        CREATE["Create Extension<br/>Directory Structure"]
        REGISTER["Register in<br/>config/default.json"]
        INSTALL["npm install<br/>Link Workspace"]
    end
    
    subgraph "Development Cycle"
        DEV_MODE["npm run dev<br/>Start Development Server"]
        EDIT["Edit Extension<br/>Code"]
        RELOAD["Hot Reload<br/>Automatic Restart"]
        TEST_LOCAL["Test Functionality<br/>Locally"]
    end
    
    subgraph "Integration"
        BOOTSTRAP["Implement<br/>bootstrap.js"]
        PROCESSORS["Register Processors<br/>and Hooks"]
        ROUTES["Add Routes<br/>and Handlers"]
        COMPONENTS["Build UI<br/>Components"]
    end
    
    subgraph "Deployment"
        BUILD["npm run build<br/>Production Build"]
        DEPLOY["Deploy to<br/>Production"]
    end
    
    CREATE --> REGISTER
    REGISTER --> INSTALL
    INSTALL --> DEV_MODE
    
    DEV_MODE --> EDIT
    EDIT --> RELOAD
    RELOAD --> TEST_LOCAL
    TEST_LOCAL --> EDIT
    
    TEST_LOCAL --> BOOTSTRAP
    BOOTSTRAP --> PROCESSORS
    PROCESSORS --> ROUTES
    ROUTES --> COMPONENTS
    
    COMPONENTS --> BUILD
    BUILD --> DEPLOY
```

### Development Commands

| Command | Purpose | When to Use |
|---------|---------|-------------|
| `npm run dev` | Start development server with hot reload | During active development |
| `npm run build` | Build production bundles | Before deployment |
| `npm run start` | Start production server | In production environment |
| `npm install` | Install dependencies and link workspaces | After adding/updating extensions |

### Workspace Linking

The monorepo workspace system automatically links extensions when you run `npm install`:

1. Extensions are symlinked into `node_modules`
2. Core platform can resolve extension modules
3. Changes to extension code are immediately available

**Sources:** [package.json:10-25](), [packages/create-evershop-app/createEverShopApp.js:275-306]()

---

## Extension Types and Examples

Evershop supports various types of extensions based on the functionality they provide. Understanding these patterns helps in structuring new extensions effectively.

### Common Extension Categories

```mermaid
graph TB
    subgraph "Payment Extensions"
        PAY_STRIPE["extensions/stripe<br/>Stripe Integration"]
        PAY_PAYPAL["extensions/paypal<br/>PayPal Integration"]
        PAY_COD["extensions/cod<br/>Cash on Delivery"]
    end
    
    subgraph "Storage Extensions"
        STORE_S3["extensions/s3_file_storage<br/>AWS S3 Storage"]
        STORE_AZURE["extensions/azure_file_storage<br/>Azure Blob Storage"]
    end
    
    subgraph "Communication Extensions"
        COMM_SENDGRID["extensions/sendgrid<br/>SendGrid Email"]
        COMM_RESEND["extensions/resend<br/>Resend Email"]
    end
    
    subgraph "Feature Extensions"
        FEAT_REVIEW["extensions/product_review<br/>Product Reviews"]
        FEAT_LOGIN["extensions/google_login<br/>OAuth Login"]
        FEAT_GATE["extensions/agegate<br/>Age Verification"]
    end
    
    subgraph "Core Integration Points"
        PAYMENT_REG["Payment Method<br/>Registry"]
        FILE_SYSTEM["File Storage<br/>Abstraction"]
        EMAIL_SERVICE["Email<br/>Service"]
        HOOK_SYSTEM["Hook<br/>System"]
    end
    
    PAY_STRIPE --> PAYMENT_REG
    PAY_PAYPAL --> PAYMENT_REG
    PAY_COD --> PAYMENT_REG
    
    STORE_S3 --> FILE_SYSTEM
    STORE_AZURE --> FILE_SYSTEM
    
    COMM_SENDGRID --> EMAIL_SERVICE
    COMM_RESEND --> EMAIL_SERVICE
    
    FEAT_REVIEW --> HOOK_SYSTEM
    FEAT_LOGIN --> HOOK_SYSTEM
    FEAT_GATE --> HOOK_SYSTEM
```

### Extension Type Characteristics

| Type | Integration Point | Typical Structure | Dependencies |
|------|------------------|-------------------|--------------|
| **Payment Gateway** | Payment method registry | `bootstrap.js`, `pages/`, `services/` | Payment SDK (Stripe, PayPal) |
| **File Storage** | File system abstraction | `bootstrap.js`, `services/` | Cloud storage SDK (AWS, Azure) |
| **Email Service** | Email service hooks | `bootstrap.js`, `services/` | Email provider SDK |
| **Feature Add-on** | Hooks and processors | `bootstrap.js`, `pages/`, `components/`, `migration/` | Core only |

**Sources:** [package-lock.json:47-128]()

---

## Extension Best Practices

Following these best practices ensures extensions are maintainable, performant, and compatible with the core platform.

### Naming Conventions

1. **Package Names**: Use lowercase with hyphens or underscores
   - Good: `@evershop/s3_file_storage`, `my-custom-extension`
   - Avoid: `MyExtension`, `My Extension`

2. **Module Names**: Use descriptive names matching functionality
   - Good: `stripe`, `product_review`, `google_login`
   - Avoid: `ext1`, `plugin`, `custom`

3. **File Names**: Follow platform conventions
   - Bootstrap: `bootstrap.js`
   - Migrations: `Version-X.Y.Z.js`
   - Services: `serviceName.js`

### Dependency Management

1. **Core Dependencies**: Always specify version ranges
   ```json
   {
     "dependencies": {
       "@evershop/evershop": "^2.1.0"
     }
   }
   ```

2. **External Libraries**: Pin major versions for stability
   ```json
   {
     "dependencies": {
       "@aws-sdk/client-s3": "^3.438.0"
     }
   }
   ```

3. **Peer Dependencies**: Avoid when possible to reduce conflicts

### Module Organization

1. **Separate Concerns**: Keep different functionality in separate modules
   - Route handlers → `pages/`
   - Business logic → `services/`
   - UI components → `components/`

2. **Follow Core Patterns**: Match the core platform's module structure
   - Use the same directory names
   - Follow similar file organization
   - Adopt the same coding style

3. **Bootstrap File**: Keep initialization logic focused
   - Register processors and hooks
   - Load configuration
   - Initialize services
   - Avoid heavy computation

### Performance Considerations

1. **Lazy Loading**: Only load resources when needed
2. **Async Operations**: Use async/await for I/O operations
3. **Database Queries**: Optimize queries and use indexes
4. **Caching**: Cache expensive operations when appropriate

### Testing Strategy

1. **Unit Tests**: Test business logic in isolation
2. **Integration Tests**: Test extension with core platform
3. **Manual Testing**: Use development mode for rapid iteration
4. **Production Testing**: Test in staging before deploying

**Sources:** [package-lock.json:52-124](), [packages/evershop/package.json:14-106]()

---

## Extension Lifecycle Hooks

Understanding when and how extensions are loaded helps in designing proper initialization logic.

### Bootstrap Sequence

```mermaid
graph TB
    subgraph "Application Start"
        APP_START["Application<br/>Start"]
        LOAD_CONFIG["Load Configuration<br/>from config/default.json"]
    end
    
    subgraph "Extension Discovery"
        SCAN_EXT["Scan system.extensions[]<br/>Configuration"]
        FILTER_ENABLED["Filter Enabled<br/>Extensions"]
        RESOLVE_PATHS["Resolve Extension<br/>Paths"]
    end
    
    subgraph "Extension Loading"
        LOAD_PKG["Load Extension<br/>package.json"]
        IMPORT_BOOTSTRAP["Import bootstrap.js<br/>if exists"]
        EXEC_BOOTSTRAP["Execute Bootstrap<br/>Function"]
    end
    
    subgraph "Registration Phase"
        REG_PROCESSORS["Register Processors<br/>via addProcessor()"]
        REG_HOOKS["Register Hooks<br/>via hookBefore/After()"]
        REG_ROUTES["Register Routes<br/>via router"]
        REG_WIDGETS["Register Widgets<br/>via widgetManager"]
    end
    
    subgraph "Runtime"
        PLATFORM_READY["Platform Ready<br/>for Requests"]
    end
    
    APP_START --> LOAD_CONFIG
    LOAD_CONFIG --> SCAN_EXT
    SCAN_EXT --> FILTER_ENABLED
    FILTER_ENABLED --> RESOLVE_PATHS
    
    RESOLVE_PATHS --> LOAD_PKG
    LOAD_PKG --> IMPORT_BOOTSTRAP
    IMPORT_BOOTSTRAP --> EXEC_BOOTSTRAP
    
    EXEC_BOOTSTRAP --> REG_PROCESSORS
    EXEC_BOOTSTRAP --> REG_HOOKS
    EXEC_BOOTSTRAP --> REG_ROUTES
    EXEC_BOOTSTRAP --> REG_WIDGETS
    
    REG_PROCESSORS --> PLATFORM_READY
    REG_HOOKS --> PLATFORM_READY
    REG_ROUTES --> PLATFORM_READY
    REG_WIDGETS --> PLATFORM_READY
```

### Key Lifecycle Events

| Phase | Extension Action | Available APIs |
|-------|------------------|----------------|
| **Discovery** | System scans configuration | None (not loaded yet) |
| **Loading** | Bootstrap file is imported | Module imports |
| **Registration** | Extension registers capabilities | Processor registry, hook registry, router, widget manager |
| **Runtime** | Extension code executes | All platform APIs |

### Bootstrap Function Pattern

The `bootstrap.js` file exports a default function that receives no arguments and performs registration:

```javascript
// extensions/my-extension/bootstrap.js
export default function bootstrap() {
  // Registration logic here
}
```

For details on what to do inside the bootstrap function, see [Bootstrap Pattern](#6.2).

**Sources:** [packages/create-evershop-app/createEverShopApp.js:621-636]()

---

## Summary

Creating extensions in Evershop involves:

1. **Setting up the structure**: Create an extension directory under `extensions/` with a proper `package.json`
2. **Registering the extension**: Add an entry to `config/default.json` with name, resolve path, and enabled status
3. **Implementing functionality**: Create modules following the platform conventions (pages, services, components, etc.)
4. **Integrating with core**: Use the bootstrap pattern to register processors, hooks, routes, and widgets
5. **Testing and deployment**: Use development mode for rapid iteration, then build and deploy to production

The workspace-based architecture allows extensions to be developed and maintained independently while integrating seamlessly with the core platform through well-defined extension points.

For implementing the bootstrap logic and registration patterns, continue to [Bootstrap Pattern](#6.2). For details on the hook and processor system, see [Hooks and Processors](#6.3).

---

# Page: Bootstrap Pattern

# Bootstrap Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/evershop/src/lib/webpack/util/parseGraphqlByFile.js](packages/evershop/src/lib/webpack/util/parseGraphqlByFile.js)
- [packages/evershop/src/lib/widget/tests/unit/widgetManager.test.js](packages/evershop/src/lib/widget/tests/unit/widgetManager.test.js)
- [packages/evershop/src/lib/widget/widgetManager.ts](packages/evershop/src/lib/widget/widgetManager.ts)
- [packages/evershop/src/modules/catalog/bootstrap.js](packages/evershop/src/modules/catalog/bootstrap.js)
- [packages/evershop/src/modules/cms/bootstrap.js](packages/evershop/src/modules/cms/bootstrap.js)
- [packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js](packages/evershop/src/modules/cms/graphql/types/Widget/Widget.resolvers.js)
- [packages/evershop/src/modules/cms/pages/admin/widgetGrid/NewWidgetButton.tsx](packages/evershop/src/modules/cms/pages/admin/widgetGrid/NewWidgetButton.tsx)
- [packages/evershop/src/modules/cms/pages/admin/widgetNew/typeValidate.js](packages/evershop/src/modules/cms/pages/admin/widgetNew/typeValidate.js)
- [packages/evershop/src/modules/cms/services/widget/loadWidgetInstances.js](packages/evershop/src/modules/cms/services/widget/loadWidgetInstances.js)

</details>



## Purpose and Scope

This document explains the bootstrap pattern used in Evershop modules. Bootstrap files (`bootstrap.js`) are the initialization entry points for modules, executed during application startup to register capabilities, extend schemas, and configure module defaults. This pattern enables modules and extensions to integrate with the core platform without modifying core code.

For information about using processors and hooks after bootstrap, see [Hooks and Processors](#6.3). For creating extensions that use this pattern, see [Creating Extensions](#6.1).

---

## Bootstrap File Overview

Each module in Evershop can contain a `bootstrap.js` file at its root directory. These files export a default function that executes during the application bootstrap phase, before request handling begins.

**Purpose:**
- Register processors with the registry system
- Extend the application configuration schema
- Register widgets with the widget manager
- Register collection filters for database queries
- Set default module configurations

**Execution Timing:**
Bootstrap files execute once during application startup, after modules are loaded but before the server begins accepting requests. This ensures all capabilities are registered before they're needed.

**Sources:** [packages/evershop/src/modules/cms/bootstrap.js:1-241](), [packages/evershop/src/modules/catalog/bootstrap.js:1-159]()

---

## Bootstrap File Structure

### Basic Template

```javascript
export default () => {
  // Bootstrap operations go here
};
```

Bootstrap files must export a default function. This function receives no arguments and returns nothing. All operations are side effects that register capabilities or set configurations.

### Diagram: Bootstrap Execution Flow

```mermaid
graph TB
    START["Application Start"]
    LOAD["Load Core Modules"]
    LOAD_EXT["Load Enabled Extensions"]
    
    subgraph "Bootstrap Phase"
        EXEC_CORE["Execute Core Module bootstrap.js"]
        EXEC_EXT["Execute Extension bootstrap.js"]
    end
    
    FREEZE["Freeze Widget Manager"]
    COMPILE["Build Webpack Assets"]
    SERVER["Start HTTP Server"]
    
    START --> LOAD
    LOAD --> LOAD_EXT
    LOAD_EXT --> EXEC_CORE
    EXEC_CORE --> EXEC_EXT
    EXEC_EXT --> FREEZE
    FREEZE --> COMPILE
    COMPILE --> SERVER
```

**Sources:** [packages/evershop/src/modules/cms/bootstrap.js:1-12](), [packages/evershop/src/lib/widget/widgetManager.ts:275-282]()

---

## Processor Registration

Processors are functions that transform data at specific extension points. The `addProcessor` function registers a processor with a given ID.

### Function Signature

```javascript
addProcessor(processorId, processorFunction, priority)
```

- `processorId` (string): Extension point identifier
- `processorFunction` (function): Transformation function
- `priority` (number, optional): Execution order (lower runs first)

### Common Processor IDs

| Processor ID | Purpose | Expected Input/Output |
|-------------|---------|----------------------|
| `configurationSchema` | Extend application configuration schema | Takes schema object, returns modified schema |
| `cartItemFields` | Add custom fields to cart items | Takes field definitions, returns extended definitions |
| `productCollectionFilters` | Add filters for product queries | Takes filter array, returns extended filters |
| `categoryCollectionFilters` | Add filters for category queries | Takes filter array, returns extended filters |
| `cmsPageCollectionFilters` | Add filters for CMS page queries | Takes filter array, returns extended filters |
| `widgetCollectionFilters` | Add filters for widget queries | Takes filter array, returns extended filters |

### Example: Configuration Schema Extension

```javascript
addProcessor('configurationSchema', (schema) => {
  merge(schema, {
    properties: {
      catalog: {
        type: 'object',
        properties: {
          showOutOfStockProduct: {
            type: 'boolean'
          },
          collectionPageSize: {
            type: 'integer',
            minimum: 1
          }
        }
      }
    }
  });
  return schema;
});
```

This example from the catalog module extends the configuration schema with catalog-specific settings. The `merge` utility performs a deep merge to avoid overwriting existing schema properties.

**Sources:** [packages/evershop/src/modules/catalog/bootstrap.js:18-64](), [packages/evershop/src/modules/cms/bootstrap.js:12-133]()

### Example: Cart Item Fields Registration

```javascript
addProcessor('cartItemFields', registerCartItemProductUrlField, 0);
addProcessor('cartItemFields', registerCartItemVariantOptionsField, 0);
```

The catalog module registers custom cart item fields to add product URLs and variant options to cart items. Priority `0` ensures these run early.

**Sources:** [packages/evershop/src/modules/catalog/bootstrap.js:16-17]()

### Example: Collection Filter Registration

```javascript
addProcessor(
  'productCollectionFilters',
  registerDefaultProductCollectionFilters,
  1
);
addProcessor(
  'productCollectionFilters',
  (filters) => [...filters, ...defaultPaginationFilters],
  2
);
```

This registers default product collection filters at priority `1`, then adds pagination filters at priority `2`. The priority system ensures pagination filters run after domain-specific filters.

**Sources:** [packages/evershop/src/modules/catalog/bootstrap.js:85-94]()

---

## Configuration Schema Extension

### Schema Structure

Configuration schemas follow JSON Schema specification. They define the shape and validation rules for application configuration.

```javascript
{
  properties: {
    moduleName: {
      type: 'object',
      properties: {
        settingName: {
          type: 'string',
          enum: ['option1', 'option2']
        }
      }
    }
  }
}
```

### Diagram: Configuration Schema Extension Points

```mermaid
graph LR
    subgraph "Bootstrap Files"
        CMS["cms/bootstrap.js"]
        CATALOG["catalog/bootstrap.js"]
        CUSTOM["custom/bootstrap.js"]
    end
    
    subgraph "Registry System"
        PROC_REG["Processor Registry<br/>configurationSchema"]
    end
    
    subgraph "Configuration"
        SCHEMA["Configuration Schema<br/>JSON Schema Object"]
        CONFIG["Application Config<br/>config module"]
    end
    
    CMS -->|"addProcessor"| PROC_REG
    CATALOG -->|"addProcessor"| PROC_REG
    CUSTOM -->|"addProcessor"| PROC_REG
    
    PROC_REG -->|"extends"| SCHEMA
    SCHEMA -->|"validates"| CONFIG
```

**Sources:** [packages/evershop/src/modules/cms/bootstrap.js:12-133](), [packages/evershop/src/modules/catalog/bootstrap.js:18-64]()

### Example: CMS Module Schema Extension

```javascript
addProcessor('configurationSchema', (schema) => {
  merge(schema, {
    properties: {
      themeConfig: {
        type: 'object',
        properties: {
          logo: {
            type: 'object',
            properties: {
              alt: { type: 'string' },
              src: { type: 'string', format: 'uri-reference' },
              width: { type: 'integer' },
              height: { type: 'integer' }
            }
          },
          headTags: {
            type: 'object',
            properties: {
              links: { type: 'array', items: {...} },
              metas: { type: 'array', items: {...} },
              scripts: { type: 'array', items: {...} },
              bases: { type: 'array', items: {...} }
            }
          }
        }
      }
    }
  });
  return schema;
});
```

This extends the schema to accept theme configuration including logo settings and HTML head tags.

**Sources:** [packages/evershop/src/modules/cms/bootstrap.js:12-133]()

### Example: Catalog Module Schema Extension

```javascript
addProcessor('configurationSchema', (schema) => {
  merge(schema, {
    properties: {
      catalog: {
        type: 'object',
        properties: {
          product: {
            type: 'object',
            properties: {
              image: {
                type: 'object',
                properties: {
                  width: { type: 'integer' },
                  height: { type: 'integer' }
                }
              }
            }
          }
        }
      },
      pricing: {
        type: 'object',
        properties: {
          rounding: {
            type: 'string',
            enum: ['round', 'floor', 'ceil']
          },
          precision: { type: 'integer' }
        }
      }
    }
  });
  return schema;
});
```

**Sources:** [packages/evershop/src/modules/catalog/bootstrap.js:18-64]()

---

## Widget Registration

Widgets are reusable UI components that can be placed in different areas of the application. The `registerWidget` function registers widget types with the widget manager.

### Function Signature

```javascript
registerWidget({
  type: string,
  name: string,
  description: string,
  settingComponent: string,
  component: string,
  defaultSettings: object,
  enabled: boolean
})
```

### Widget Registration Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `type` | string | Unique identifier (alphanumeric + underscores only) |
| `name` | string | Display name for admin UI |
| `description` | string | Brief description of widget functionality |
| `settingComponent` | string | Absolute path to settings editor component (React) |
| `component` | string | Absolute path to display component (React) |
| `defaultSettings` | object | Default configuration values |
| `enabled` | boolean | Whether widget type is available |

### Validation Rules

- `settingComponent` and `component` must be absolute paths to existing `.js` files
- Component filenames must start with an uppercase letter
- `type` must be unique and contain only alphanumeric characters and underscores
- Registration must occur before `getAllWidgets()` or `getEnabledWidgets()` is called

**Sources:** [packages/evershop/src/lib/widget/widgetManager.ts:108-154]()

### Diagram: Widget Registration and Lifecycle

```mermaid
graph TB
    subgraph "Bootstrap Phase"
        BOOT["bootstrap.js"]
        REG["registerWidget()"]
    end
    
    subgraph "Widget Manager"
        MAP["Map<string, Widget>"]
        FROZEN["_isFrozen: false"]
    end
    
    subgraph "Build Phase"
        GET["getEnabledWidgets()"]
        FREEZE["Set _isFrozen = true"]
        WEBPACK["Webpack Component Loading"]
    end
    
    subgraph "Runtime"
        LOAD["loadWidgetInstances()"]
        RENDER["Widget Rendering"]
    end
    
    BOOT --> REG
    REG -->|"adds to"| MAP
    MAP --> GET
    GET --> FREEZE
    FREEZE --> WEBPACK
    WEBPACK --> LOAD
    LOAD --> RENDER
    
    FROZEN -.->|"prevents"| REG
```

**Sources:** [packages/evershop/src/lib/widget/widgetManager.ts:66-154](), [packages/evershop/src/modules/cms/services/widget/loadWidgetInstances.js:1-51]()

### Example: Text Block Widget

```javascript
registerWidget({
  type: 'text_block',
  settingComponent: path.resolve(
    CONSTANTS.MODULESPATH,
    'cms/components/TextBlockSetting.js'
  ),
  component: path.resolve(
    CONSTANTS.MODULESPATH,
    'cms/components/TextBlock.js'
  ),
  name: 'Text block',
  description: 'Add rich text content',
  defaultSettings: {
    className: 'page-width'
  },
  enabled: true
});
```

This registers a text block widget with paths to its settings editor (`TextBlockSetting.js`) and display component (`TextBlock.js`). The `CONSTANTS.MODULESPATH` ensures absolute paths are used.

**Sources:** [packages/evershop/src/modules/cms/bootstrap.js:157-173]()

### Example: Collection Products Widget

```javascript
registerWidget({
  type: 'collection_products',
  name: 'Collection products',
  description: 'A list of products from a collection',
  settingComponent: path.resolve(
    CONSTANTS.MODULESPATH,
    'catalog/components/CollectionProductsSetting.js'
  ),
  component: path.resolve(
    CONSTANTS.MODULESPATH,
    'catalog/components/CollectionProducts.js'
  ),
  defaultSettings: {
    collection: null,
    count: 4,
    countPerRow: 4
  },
  enabled: true
});
```

**Sources:** [packages/evershop/src/modules/catalog/bootstrap.js:139-157]()

### Widget Manager Frozen State

Once `getAllWidgets()` or `getEnabledWidgets()` is called (typically during the build phase), the widget manager enters a frozen state. Any subsequent attempts to register, update, or remove widgets will throw an error:

```
Widget manager is in a read-only state. No further mutations are allowed.
We suggest to register, update, or remove a widget from the bootstrap file.
```

This ensures widget registration happens only during bootstrap, preventing runtime modifications that could cause inconsistencies.

**Sources:** [packages/evershop/src/lib/widget/widgetManager.ts:80-94](), [packages/evershop/src/lib/widget/tests/unit/widgetManager.test.js:77-84]()

---

## Collection Filter Registration

Collection filters define how database queries can be filtered and sorted. They're registered as processors that extend filter arrays for specific collection types.

### Filter Structure

Each filter typically includes:
- `key`: Query parameter name
- `operation`: SQL operation (e.g., `=`, `LIKE`, `IN`)
- `value`: Value processing function
- `callback`: Function that applies the filter to the query builder

### Common Filter Patterns

#### Pagination Filters

```javascript
const defaultPaginationFilters = [
  {
    key: 'page',
    operation: '=',
    value: (val) => parseInt(val, 10) || 1
  },
  {
    key: 'limit',
    operation: '=',
    value: (val) => parseInt(val, 10) || 20
  }
];

addProcessor(
  'productCollectionFilters',
  (filters) => [...filters, ...defaultPaginationFilters],
  2
);
```

The priority `2` ensures pagination filters run after domain-specific filters (registered at priority `1`).

**Sources:** [packages/evershop/src/modules/catalog/bootstrap.js:90-94]()

#### Domain-Specific Filters

```javascript
addProcessor(
  'productCollectionFilters',
  registerDefaultProductCollectionFilters,
  1
);
```

This registers product-specific filters (e.g., by category, price range, availability) at priority `1`.

**Sources:** [packages/evershop/src/modules/catalog/bootstrap.js:85-89]()

### Diagram: Collection Filter Registration Flow

```mermaid
graph TB
    subgraph "Bootstrap Registration"
        BOOT["bootstrap.js"]
        REG1["addProcessor<br/>priority: 1"]
        REG2["addProcessor<br/>priority: 2"]
    end
    
    subgraph "Processor Registry"
        PROC_MAP["Map<processorId, Array<{fn, priority}>>"]
    end
    
    subgraph "Runtime Query Building"
        INIT["Collection.init(filters)"]
        GET["getValue(processorId)"]
        APPLY["Apply Filters to Query"]
    end
    
    subgraph "Query Execution"
        QB["Query Builder"]
        SQL["SQL Query"]
        DB["PostgreSQL"]
    end
    
    BOOT --> REG1
    BOOT --> REG2
    REG1 -->|"domain filters"| PROC_MAP
    REG2 -->|"pagination filters"| PROC_MAP
    
    INIT --> GET
    GET --> PROC_MAP
    PROC_MAP --> APPLY
    APPLY --> QB
    QB --> SQL
    SQL --> DB
```

**Sources:** [packages/evershop/src/modules/catalog/bootstrap.js:85-94](), [packages/evershop/src/modules/cms/bootstrap.js:218-239]()

### Multiple Collection Types

Modules register filters for multiple collection types to maintain separation of concerns:

```javascript
// Product collection filters
addProcessor('productCollectionFilters', registerDefaultProductCollectionFilters, 1);
addProcessor('productCollectionFilters', (filters) => [...filters, ...defaultPaginationFilters], 2);

// Category collection filters
addProcessor('categoryCollectionFilters', registerDefaultCategoryCollectionFilters, 1);
addProcessor('categoryCollectionFilters', (filters) => [...filters, ...defaultPaginationFilters], 2);

// Collection collection filters
addProcessor('collectionCollectionFilters', registerDefaultCollectionCollectionFilters, 1);
addProcessor('collectionCollectionFilters', (filters) => [...filters, ...defaultPaginationFilters], 2);

// Attribute collection filters
addProcessor('attributeCollectionFilters', registerDefaultAttributeCollectionFilters, 1);
addProcessor('attributeCollectionFilters', (filters) => [...filters, ...defaultPaginationFilters], 2);
```

**Sources:** [packages/evershop/src/modules/catalog/bootstrap.js:85-130]()

---

## Module Default Configuration

After extending the configuration schema, bootstrap files typically set default values using the `config` module's `setModuleDefaults` method.

### Setting Defaults

```javascript
const defaultCatalogConfig = {
  product: {
    image: {
      width: 1200,
      height: 1200
    }
  },
  showOutOfStockProduct: false,
  collectionPageSize: 20
};
config.util.setModuleDefaults('catalog', defaultCatalogConfig);
```

This sets default values for catalog configuration. If the user doesn't provide these values in their configuration file, these defaults are used.

**Sources:** [packages/evershop/src/modules/catalog/bootstrap.js:65-75]()

### Multiple Configuration Sections

```javascript
// Catalog configuration
config.util.setModuleDefaults('catalog', defaultCatalogConfig);

// Pricing configuration
const defaultPricingConfig = {
  rounding: 'round',
  precision: 2
};
config.util.setModuleDefaults('pricing', defaultPricingConfig);
```

Modules can set defaults for multiple configuration sections.

**Sources:** [packages/evershop/src/modules/catalog/bootstrap.js:65-82]()

### CMS Module Defaults

```javascript
const defaultThemeConfig = {
  logo: {
    alt: undefined,
    src: undefined,
    width: undefined,
    height: undefined
  },
  headTags: {
    links: [],
    metas: [],
    scripts: [],
    bases: []
  },
  copyRight: `© 2022 Evershop. All Rights Reserved.`
};
config.util.setModuleDefaults('themeConfig', defaultThemeConfig);

// File storage default
config.util.setModuleDefaults('system', {
  file_storage: 'local'
});
```

**Sources:** [packages/evershop/src/modules/cms/bootstrap.js:135-155]()

---

## Complete Bootstrap Examples

### CMS Module Bootstrap

This example shows a complete bootstrap file with all common operations:

```javascript
import path from 'path';
import config from 'config';
import { CONSTANTS } from '../../lib/helpers.js';
import { merge } from '../../lib/util/merge.js';
import { addProcessor } from '../../lib/util/registry.js';
import { registerWidget } from '../../lib/widget/widgetManager.js';

export default () => {
  // 1. Extend configuration schema
  addProcessor('configurationSchema', (schema) => {
    merge(schema, {
      properties: {
        themeConfig: { /* ... */ },
        system: { /* ... */ }
      }
    });
    return schema;
  });

  // 2. Set module defaults
  config.util.setModuleDefaults('themeConfig', defaultThemeConfig);
  config.util.setModuleDefaults('system', { file_storage: 'local' });

  // 3. Register widgets
  registerWidget({
    type: 'text_block',
    settingComponent: path.resolve(CONSTANTS.MODULESPATH, 'cms/components/TextBlockSetting.js'),
    component: path.resolve(CONSTANTS.MODULESPATH, 'cms/components/TextBlock.js'),
    name: 'Text block',
    description: 'Add rich text content',
    defaultSettings: { className: 'page-width' },
    enabled: true
  });

  // 4. Register collection filters
  addProcessor('cmsPageCollectionFilters', registerDefaultPageCollectionFilters, 1);
  addProcessor('cmsPageCollectionFilters', (filters) => [...filters, ...defaultPaginationFilters], 2);
};
```

**Sources:** [packages/evershop/src/modules/cms/bootstrap.js:1-241]()

### Catalog Module Bootstrap

```javascript
import path from 'path';
import config from 'config';
import { addProcessor } from '../../lib/util/registry.js';
import { registerWidget } from '../../lib/widget/widgetManager.js';

export default () => {
  // 1. Register cart item fields
  addProcessor('cartItemFields', registerCartItemProductUrlField, 0);
  addProcessor('cartItemFields', registerCartItemVariantOptionsField, 0);

  // 2. Extend configuration schema
  addProcessor('configurationSchema', (schema) => {
    merge(schema, {
      properties: {
        catalog: { /* ... */ },
        pricing: { /* ... */ }
      }
    });
    return schema;
  });

  // 3. Set module defaults
  config.util.setModuleDefaults('catalog', defaultCatalogConfig);
  config.util.setModuleDefaults('pricing', defaultPricingConfig);

  // 4. Register collection filters
  addProcessor('productCollectionFilters', registerDefaultProductCollectionFilters, 1);
  addProcessor('productCollectionFilters', (filters) => [...filters, ...defaultPaginationFilters], 2);
  
  addProcessor('categoryCollectionFilters', registerDefaultCategoryCollectionFilters, 1);
  addProcessor('categoryCollectionFilters', (filters) => [...filters, ...defaultPaginationFilters], 2);

  // 5. Register widgets
  registerWidget({
    type: 'collection_products',
    name: 'Collection products',
    description: 'A list of products from a collection',
    settingComponent: path.resolve(CONSTANTS.MODULESPATH, 'catalog/components/CollectionProductsSetting.js'),
    component: path.resolve(CONSTANTS.MODULESPATH, 'catalog/components/CollectionProducts.js'),
    defaultSettings: { collection: null, count: 4, countPerRow: 4 },
    enabled: true
  });
};
```

**Sources:** [packages/evershop/src/modules/catalog/bootstrap.js:1-159]()

---

## Bootstrap Pattern Summary

### Diagram: Bootstrap Pattern Operations

```mermaid
graph TB
    subgraph "bootstrap.js Exports"
        EXPORT["export default () => { ... }"]
    end
    
    subgraph "Registration Operations"
        PROC["addProcessor(id, fn, priority)"]
        WIDGET["registerWidget(config)"]
        CONFIG["config.util.setModuleDefaults(key, defaults)"]
    end
    
    subgraph "Target Systems"
        PROC_REG["Processor Registry"]
        WIDGET_MGR["Widget Manager"]
        CONFIG_SYS["Configuration System"]
    end
    
    subgraph "Extension Points"
        SCHEMA["configurationSchema"]
        CART["cartItemFields"]
        FILTERS["*CollectionFilters"]
    end
    
    EXPORT --> PROC
    EXPORT --> WIDGET
    EXPORT --> CONFIG
    
    PROC --> PROC_REG
    WIDGET --> WIDGET_MGR
    CONFIG --> CONFIG_SYS
    
    PROC_REG --> SCHEMA
    PROC_REG --> CART
    PROC_REG --> FILTERS
```

**Sources:** [packages/evershop/src/modules/cms/bootstrap.js:1-241](), [packages/evershop/src/modules/catalog/bootstrap.js:1-159](), [packages/evershop/src/lib/widget/widgetManager.ts:341-343]()

### Key Operations Table

| Operation | Function | Purpose | Timing |
|-----------|----------|---------|--------|
| Processor Registration | `addProcessor(id, fn, priority)` | Extend data transformation pipelines | Bootstrap phase only |
| Widget Registration | `registerWidget(config)` | Register UI component types | Before `getEnabledWidgets()` called |
| Configuration Schema | `addProcessor('configurationSchema', fn)` | Extend configuration validation | Bootstrap phase only |
| Collection Filters | `addProcessor('*CollectionFilters', fn, priority)` | Add query filtering capabilities | Bootstrap phase only |
| Module Defaults | `config.util.setModuleDefaults(key, defaults)` | Set default configuration values | Bootstrap phase only |

### Best Practices

1. **Use absolute paths for widget components**: Always use `path.resolve()` with `CONSTANTS.MODULESPATH` to ensure paths are correct regardless of execution context

2. **Set appropriate priorities**: Use lower priorities (1) for domain-specific logic and higher priorities (2) for cross-cutting concerns like pagination

3. **Return modified data**: Processor functions should return the modified data structure (e.g., modified schema object, extended filter array)

4. **Set defaults after schema extension**: Always extend the schema before setting defaults to ensure validation rules are in place

5. **Component filename conventions**: Widget components and settings components must have filenames starting with uppercase letters

6. **Validate widget types**: Use only alphanumeric characters and underscores in widget type identifiers

**Sources:** [packages/evershop/src/lib/widget/widgetManager.ts:108-154](), [packages/evershop/src/modules/cms/bootstrap.js:1-241]()

---

# Page: Hooks and Processors

# Hooks and Processors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_test.yml](.github/workflows/build_test.yml)
- [jest.config.js](jest.config.js)
- [packages/evershop/src/components/frontStore/Coupon.tsx](packages/evershop/src/components/frontStore/Coupon.tsx)
- [packages/evershop/src/components/frontStore/cart/AddToCart.tsx](packages/evershop/src/components/frontStore/cart/AddToCart.tsx)
- [packages/evershop/src/components/frontStore/cart/ItemQuantity.tsx](packages/evershop/src/components/frontStore/cart/ItemQuantity.tsx)
- [packages/evershop/src/components/frontStore/cart/MiniCart.tsx](packages/evershop/src/components/frontStore/cart/MiniCart.tsx)
- [packages/evershop/src/components/frontStore/cart/ShoppingCartEmpty.tsx](packages/evershop/src/components/frontStore/cart/ShoppingCartEmpty.tsx)
- [packages/evershop/src/lib/util/getEnv.ts](packages/evershop/src/lib/util/getEnv.ts)
- [packages/evershop/src/modules/checkout/services/cart/Cart.js](packages/evershop/src/modules/checkout/services/cart/Cart.js)
- [packages/evershop/src/modules/checkout/services/cart/DataObject.js](packages/evershop/src/modules/checkout/services/cart/DataObject.js)
- [packages/evershop/src/modules/checkout/services/cart/registerCartItemBaseFields.js](packages/evershop/src/modules/checkout/services/cart/registerCartItemBaseFields.js)
- [packages/evershop/src/modules/checkout/tests/unit/addItemSideEffect.test.js](packages/evershop/src/modules/checkout/tests/unit/addItemSideEffect.test.js)
- [packages/evershop/src/modules/checkout/tests/unit/removeItemSideEffect.test.js](packages/evershop/src/modules/checkout/tests/unit/removeItemSideEffect.test.js)
- [packages/evershop/src/modules/checkout/tests/unit/updateCartItemQtySideEffect.test.js](packages/evershop/src/modules/checkout/tests/unit/updateCartItemQtySideEffect.test.js)
- [packages/evershop/src/modules/promotion/bootstrap.js](packages/evershop/src/modules/promotion/bootstrap.js)
- [packages/evershop/src/modules/promotion/services/couponValidator.js](packages/evershop/src/modules/promotion/services/couponValidator.js)
- [packages/evershop/src/modules/promotion/services/discountCalculator.js](packages/evershop/src/modules/promotion/services/discountCalculator.js)
- [packages/evershop/src/modules/promotion/services/registerDefaultCalculators.js](packages/evershop/src/modules/promotion/services/registerDefaultCalculators.js)
- [packages/evershop/src/modules/promotion/services/registerDefaultValidators.js](packages/evershop/src/modules/promotion/services/registerDefaultValidators.js)
- [packages/evershop/src/modules/tax/services/calculateTaxAmount.js](packages/evershop/src/modules/tax/services/calculateTaxAmount.js)
- [packages/evershop/src/modules/tax/services/registerCartItemTaxPercentField.js](packages/evershop/src/modules/tax/services/registerCartItemTaxPercentField.js)
- [packages/postgres-query-builder/.swcrc](packages/postgres-query-builder/.swcrc)
- [tsconfig.json](tsconfig.json)

</details>



## Purpose and Scope

This document explains the hook and processor patterns used throughout Evershop to provide extensibility points for modules and extensions. Hooks enable before/after interception of operations, while processors provide a registry-based pattern for accumulating and retrieving configurable data. These patterns are fundamental to the extension system described in [Creating Extensions](#6.1) and [Bootstrap Pattern](#6.2).

For information about the event system (which provides asynchronous, database-backed event handling), see [Event System](#2.4).

## System Overview

Evershop provides two primary extension mechanisms:

| Pattern | Purpose | Execution | Use Cases |
|---------|---------|-----------|-----------|
| **Hooks** | Intercept operations before/after execution | Synchronous, sequential | Validate input, prevent actions, trigger side effects |
| **Processors** | Register and retrieve accumulated values | On-demand via registry | Field definitions, validators, calculators, filters |

Both patterns use the registry system for storage and retrieval, but serve different purposes in the extension architecture.

```mermaid
graph TB
    subgraph "Extension Points"
        HOOKS["Hook System<br/>(hookBefore/hookAfter)"]
        PROCESSORS["Processor System<br/>(addProcessor/getValue)"]
    end
    
    subgraph "Core Operations"
        ADD_ITEM["addCartItem()"]
        REMOVE_ITEM["removeCartItem()"]
        UPDATE_QTY["updateCartItemQty()"]
        BUILD["DataObject.build()"]
    end
    
    subgraph "Registry Storage"
        HOOK_REG["Hook Registry<br/>hookable.js"]
        PROC_REG["Processor Registry<br/>registry.js"]
    end
    
    subgraph "Extension Implementations"
        VALIDATORS["Validators"]
        CALCULATORS["Calculators"]
        FIELD_DEFS["Field Definitions"]
        SIDE_EFFECTS["Side Effects"]
    end
    
    HOOKS --> HOOK_REG
    PROCESSORS --> PROC_REG
    
    ADD_ITEM --> HOOKS
    REMOVE_ITEM --> HOOKS
    UPDATE_QTY --> HOOKS
    BUILD --> PROCESSORS
    
    HOOKS --> SIDE_EFFECTS
    PROCESSORS --> VALIDATORS
    PROCESSORS --> CALCULATORS
    PROCESSORS --> FIELD_DEFS
    
    style HOOKS fill:#e1f5ff
    style PROCESSORS fill:#fff9c4
```

**Diagram: Extension Point Architecture**

Sources: [packages/evershop/src/modules/checkout/services/cart/Cart.js:1-214](), [packages/evershop/src/modules/promotion/bootstrap.js:1-40]()

## Hook System

### Hook Registration and Execution

Hooks are registered using `hookBefore()` and `hookAfter()` functions and execute synchronously in registration order when specific operations are invoked.

```mermaid
sequenceDiagram
    participant Caller
    participant Operation as "addCartItem()"
    participant HookBefore as "hookBefore('addCartItem')"
    participant CoreLogic as "Core Logic"
    participant HookAfter as "hookAfter('addCartItem')"
    
    Caller->>Operation: addItem(productId, qty, context)
    Operation->>HookBefore: Execute registered hooks
    
    alt Hook throws error
        HookBefore-->>Caller: Error (operation cancelled)
    else Hooks pass
        HookBefore->>CoreLogic: Continue execution
        CoreLogic->>CoreLogic: Create item, validate, persist
        CoreLogic->>HookAfter: Execute registered hooks
        HookAfter->>HookAfter: Trigger side effects
        HookAfter-->>Caller: Return added item
    end
```

**Diagram: Hook Execution Flow**

Sources: [packages/evershop/src/modules/checkout/services/addCartItem.js](), [packages/evershop/src/modules/checkout/tests/unit/addItemSideEffect.test.js:1-84]()

### Hook Function Signatures

#### hookBefore

Hooks registered with `hookBefore()` receive the operation's input parameters and can prevent execution by throwing errors:

| Operation Hook | Parameters | Can Throw |
|----------------|------------|-----------|
| `addCartItem` | `(cart, productId, qty, context)` | Yes |
| `removeCartItem` | `(cart, uuid, context)` | Yes |
| `updateCartItemQty` | `(cart, uuid, qty, action, context)` | Yes |

**Example: Preventing Item Addition**

[packages/evershop/src/modules/checkout/tests/unit/addItemSideEffect.test.js:38-61]()

```javascript
hookBefore(
  'addCartItem',
  async function preventAddingItem(cart, productId, qty, context) {
    const product = products.find((p) => p.product_id === productId);
    if (product['sku'] === 'SKU1') {
      throw new Error('This item is not saleable');
    }
  }
);
```

Sources: [packages/evershop/src/modules/checkout/tests/unit/addItemSideEffect.test.js:38-61]()

#### hookAfter

Hooks registered with `hookAfter()` receive the operation's result and original parameters, enabling side effects:

| Operation Hook | Parameters | Purpose |
|----------------|------------|---------|
| `addCartItem` | `(addedItem, cart, productId, qty, context)` | Trigger post-add actions |
| `removeCartItem` | `(removedItem, cart, uuid, context)` | Trigger post-remove actions |
| `updateCartItemQty` | `(updatedItem, cart, uuid, qty, action, context)` | Trigger post-update actions |

**Example: Auto-Adding Related Item**

[packages/evershop/src/modules/checkout/tests/unit/addItemSideEffect.test.js:18-36]()

```javascript
hookAfter('addCartItem', async function addFreeItem(addedItem, cart) {
  const productId = addedItem.getData('product_id');
  if (productId === 1) {
    await cart.addItem(2, 1, {});
  }
});
```

Sources: [packages/evershop/src/modules/checkout/tests/unit/addItemSideEffect.test.js:18-36]()

### Hook Use Cases

```mermaid
graph LR
    subgraph "Before Hooks"
        V1["Validation"]
        P1["Prevention"]
        M1["Modification"]
    end
    
    subgraph "Cart Operations"
        ADD["addCartItem"]
        REMOVE["removeCartItem"]
        UPDATE["updateCartItemQty"]
    end
    
    subgraph "After Hooks"
        SE["Side Effects"]
        AA["Auto-Add Items"]
        AR["Auto-Remove Items"]
        N["Notifications"]
    end
    
    V1 --> ADD
    P1 --> ADD
    M1 --> ADD
    
    V1 --> REMOVE
    P1 --> REMOVE
    
    V1 --> UPDATE
    P1 --> UPDATE
    
    ADD --> SE
    ADD --> AA
    
    REMOVE --> SE
    REMOVE --> AR
    
    UPDATE --> SE
    UPDATE --> N
```

**Diagram: Hook Application Patterns**

Sources: [packages/evershop/src/modules/checkout/tests/unit/addItemSideEffect.test.js:1-84](), [packages/evershop/src/modules/checkout/tests/unit/removeItemSideEffect.test.js:1-80](), [packages/evershop/src/modules/checkout/tests/unit/updateCartItemQtySideEffect.test.js:1-83]()

## Processor System

### Processor Registration

Processors are registered using `addProcessor(key, function, priority)` and retrieved using `getValue(key, defaultValue, context)` or `getValueSync(key, defaultValue)`.

```mermaid
graph TB
    subgraph "Bootstrap Phase"
        B1["promotion/bootstrap.js"]
        B2["checkout/bootstrap.js"]
        B3["tax/bootstrap.js"]
    end
    
    subgraph "Processor Registration"
        ADD["addProcessor(key, fn, priority)"]
    end
    
    subgraph "Registry Storage"
        REG["Processor Registry<br/>{key: [(priority, fn), ...]}"]
    end
    
    subgraph "Runtime Retrieval"
        GET_SYNC["getValueSync(key, default)"]
        GET_ASYNC["getValue(key, default, ctx)"]
    end
    
    subgraph "Execution"
        REDUCE["Reduce processors<br/>by priority order"]
        RESULT["Final accumulated value"]
    end
    
    B1 --> ADD
    B2 --> ADD
    B3 --> ADD
    
    ADD --> REG
    
    REG --> GET_SYNC
    REG --> GET_ASYNC
    
    GET_SYNC --> REDUCE
    GET_ASYNC --> REDUCE
    
    REDUCE --> RESULT
    
    style REG fill:#fff9c4
    style RESULT fill:#c8e6c9
```

**Diagram: Processor Registration and Retrieval Flow**

Sources: [packages/evershop/src/modules/promotion/bootstrap.js:1-40]()

### Common Processor Keys

The following processor keys are used throughout the system:

| Processor Key | Value Type | Purpose | Registered By |
|---------------|------------|---------|---------------|
| `cartFields` | `Field[]` | Cart field definitions | checkout, promotion, tax modules |
| `cartItemFields` | `Field[]` | Cart item field definitions | checkout, promotion, tax modules |
| `couponLoaderFunction` | `(code: string) => Coupon` | Coupon loading logic | promotion module |
| `couponValidatorFunctions` | `Function[]` | Coupon validation rules | promotion module |
| `discountCalculatorFunctions` | `Function[]` | Discount calculation logic | promotion module |
| `cartItemProductLoaderFunction` | `(id: number) => Product` | Product loading for cart items | catalog module |
| `couponCollectionFilters` | `Filter[]` | Collection filters for coupons | promotion module |

Sources: [packages/evershop/src/modules/promotion/bootstrap.js:1-40](), [packages/evershop/src/modules/checkout/services/cart/Cart.js:16-29]()

### Processor Registration Example

[packages/evershop/src/modules/promotion/bootstrap.js:11-26]()

```javascript
// Register a coupon loader function
addProcessor(
  'couponLoaderFunction',
  () => async (couponCode) => {
    const coupon = await select()
      .from('coupon')
      .where('coupon', '=', couponCode)
      .load(pool);
    return coupon;
  },
  0 // Priority
);

// Register field definitions
addProcessor('cartFields', registerCartPromotionFields, 0);
addProcessor('cartItemFields', registerCartItemPromotionFields, 11);

// Register validators and calculators
addProcessor('couponValidatorFunctions', registerDefaultValidators);
addProcessor('discountCalculatorFunctions', registerDefaultCalculators);
```

Sources: [packages/evershop/src/modules/promotion/bootstrap.js:11-38]()

### Processor Retrieval

Processors are retrieved and executed in priority order (lower priority numbers execute first). The accumulated result is passed through each processor function.

**Synchronous Retrieval:**

[packages/evershop/src/modules/checkout/services/cart/Cart.js:16-18]()

```javascript
// Get cart item fields synchronously
const fields = getValueSync('cartItemFields', []);
```

**Asynchronous Retrieval with Context:**

[packages/evershop/src/modules/checkout/services/cart/Cart.js:206-211]()

```javascript
// Get cart items with context
const finalItems = await getValue('cartInitialItems', cartItems, {
  cart: cartObject,
  unique: uuidv4() // To prevent caching
});
```

Sources: [packages/evershop/src/modules/checkout/services/cart/Cart.js:16-18](), [packages/evershop/src/modules/checkout/services/cart/Cart.js:206-211]()

## Integration with DataObject and Field Resolution

### Field Definition Structure

Fields registered via processors define how cart and item data is computed. Each field has resolvers that execute during the `build()` process:

```mermaid
graph TB
    subgraph "Field Registration"
        PROC["addProcessor('cartItemFields', fn)"]
        FIELD_DEF["Field Definition<br/>{key, resolvers[], dependencies[]}"]
    end
    
    subgraph "DataObject"
        CONSTRUCTOR["DataObject constructor"]
        FIELDS["#fields = getValueSync('cartItemFields')"]
        BUILD["build() method"]
    end
    
    subgraph "Resolution Process"
        LOOP["For each field in order"]
        RESOLVE["Execute resolvers"]
        DEPS["Check dependencies"]
        VALUE["Compute value"]
    end
    
    PROC --> FIELD_DEF
    FIELD_DEF --> FIELDS
    
    CONSTRUCTOR --> FIELDS
    FIELDS --> BUILD
    
    BUILD --> LOOP
    LOOP --> DEPS
    DEPS --> RESOLVE
    RESOLVE --> VALUE
    VALUE --> LOOP
    
    style BUILD fill:#e1f5ff
    style FIELD_DEF fill:#fff9c4
```

**Diagram: Field Definition and Resolution**

Sources: [packages/evershop/src/modules/checkout/services/cart/DataObject.js:1-130](), [packages/evershop/src/modules/checkout/services/cart/registerCartItemBaseFields.js:1-331]()

### Field Definition Example

[packages/evershop/src/modules/checkout/services/cart/registerCartItemBaseFields.js:140-163]()

```javascript
{
  key: 'product_price',
  resolvers: [
    async function resolver() {
      const product = await this.getProduct();
      const catalogPriceInclTax = getConfig(
        'pricing.tax.price_including_tax',
        false
      );
      if (catalogPriceInclTax) {
        const taxAmount = calculateTaxAmount(
          this.getData('tax_percent'),
          product.price,
          1,
          true
        );
        return toPrice(product.price - taxAmount);
      } else {
        return toPrice(product.price);
      }
    }
  ],
  dependencies: ['product_id', 'tax_percent']
}
```

Sources: [packages/evershop/src/modules/checkout/services/cart/registerCartItemBaseFields.js:140-163]()

### Field Dependencies and Build Order

Dependencies ensure fields are resolved in the correct order. The `build()` method respects the field order from processors and executes resolvers sequentially:

[packages/evershop/src/modules/checkout/services/cart/DataObject.js:23-55]()

| Field | Dependencies | Resolution Logic |
|-------|--------------|------------------|
| `product_id` | None | Load product, validate status |
| `tax_percent` | `tax_class_id`, `cart_id` | Calculate based on address |
| `product_price` | `product_id`, `tax_percent` | Apply tax adjustments |
| `final_price` | `product_price` | Apply custom options (extensible) |
| `line_total` | `final_price`, `qty` | Multiply price × quantity |

Sources: [packages/evershop/src/modules/checkout/services/cart/DataObject.js:23-55](), [packages/evershop/src/modules/checkout/services/cart/registerCartItemBaseFields.js:1-331]()

## Validator and Calculator Patterns

### Coupon Validators

Validators are registered as processor functions that return boolean values or throw errors:

```mermaid
graph LR
    subgraph "Validator Registration"
        REG["addProcessor('couponValidatorFunctions',<br/>registerDefaultValidators)"]
    end
    
    subgraph "Validator Functions"
        V1["generalValidator"]
        V2["timeUsedValidator"]
        V3["customerGroupValidator"]
        V4["subTotalValidator"]
        V5["minimumQtyValidator"]
        V6["requiredProductValidator"]
    end
    
    subgraph "Validation Execution"
        LOAD["couponLoader(code)"]
        LOOP["Loop validators"]
        CHECK["validator(cart, coupon)"]
        RESULT["Valid: true/false"]
    end
    
    REG --> V1
    REG --> V2
    REG --> V3
    REG --> V4
    REG --> V5
    REG --> V6
    
    V1 --> LOOP
    V2 --> LOOP
    V3 --> LOOP
    V4 --> LOOP
    V5 --> LOOP
    V6 --> LOOP
    
    LOAD --> LOOP
    LOOP --> CHECK
    CHECK --> RESULT
    
    style REG fill:#fff9c4
    style RESULT fill:#c8e6c9
```

**Diagram: Coupon Validator Pattern**

Sources: [packages/evershop/src/modules/promotion/services/couponValidator.js:1-34](), [packages/evershop/src/modules/promotion/services/registerDefaultValidators.js:1-419]()

**Validator Execution:**

[packages/evershop/src/modules/promotion/services/couponValidator.js:10-33]()

```javascript
export async function validateCoupon(cart, couponCode) {
  const validatorFunctions = getValueSync('couponValidatorFunctions', []);
  const couponLoader = getValueSync('couponLoaderFunction');
  let flag = true;
  const coupon = await couponLoader(couponCode);
  if (!coupon) {
    return false;
  }
  // Loop through validators
  await Promise.all(
    validatorFunctions.map(async (func) => {
      try {
        const check = await func(cart, coupon);
        if (!check) {
          flag = false;
        }
      } catch (e) {
        info(e);
        flag = false;
      }
    })
  );
  return flag;
}
```

Sources: [packages/evershop/src/modules/promotion/services/couponValidator.js:10-33]()

### Discount Calculators

Calculators modify cart item discount amounts based on coupon configuration:

[packages/evershop/src/modules/promotion/services/discountCalculator.js:1-12]()

```javascript
export async function calculateDiscount(cart, couponCode = null) {
  const calculatorFunctions = getValueSync('discountCalculatorFunctions', []);
  const couponLoader = getValueSync('couponLoaderFunction');
  const coupon = await couponLoader(couponCode);
  // Calling calculator functions
  for (let i = 0; i < calculatorFunctions.length; i += 1) {
    await calculatorFunctions[i](cart, coupon);
  }
}
```

**Calculator Types:**

| Calculator | Coupon Type | Logic |
|------------|-------------|-------|
| `percentageDiscountToEntireOrderCalculator` | `percentage_discount_to_entire_order` | Distribute percentage discount across items |
| `fixedDiscountToEntireOrderCalculator` | `fixed_discount_to_entire_order` | Distribute fixed amount across items |
| `discountToSpecificProductsCalculator` | `fixed_discount_to_specific_products`, `percentage_discount_to_specific_products` | Apply discount to matching products only |
| `buyXGetYCalculator` | `buy_x_get_y` | Apply discount to Y items when X purchased |

Sources: [packages/evershop/src/modules/promotion/services/discountCalculator.js:1-12](), [packages/evershop/src/modules/promotion/services/registerDefaultCalculators.js:1-357]()

## Processor Execution with Context

### Context Object Usage

The `context` parameter in hook functions and processor retrieval provides request-specific data:

```mermaid
graph TB
    subgraph "Context Sources"
        HTTP["HTTP Request"]
        GRAPHQL["GraphQL Resolver"]
        CLI["CLI Command"]
    end
    
    subgraph "Context Object"
        CTX["{<br/>request: {body, params},<br/>response,<br/>user,<br/>custom_data<br/>}"]
    end
    
    subgraph "Hook/Processor Usage"
        HOOK["hookBefore('addCartItem',<br/>fn(cart, id, qty, context))"]
        PROC["addProcessor('cartItemBeforeAdd',<br/>fn(item) { this.context })"]
    end
    
    subgraph "Access Patterns"
        A1["context.request.body.qty"]
        A2["context.user.customer_id"]
        A3["context.custom_data"]
    end
    
    HTTP --> CTX
    GRAPHQL --> CTX
    CLI --> CTX
    
    CTX --> HOOK
    CTX --> PROC
    
    HOOK --> A1
    PROC --> A2
    PROC --> A3
    
    style CTX fill:#fff9c4
```

**Diagram: Context Object Flow**

Sources: [packages/evershop/src/modules/checkout/tests/unit/addItemSideEffect.test.js:63-84]()

**Example: Using Context in Processor**

[packages/evershop/src/modules/checkout/tests/unit/addItemSideEffect.test.js:63-84]()

```javascript
addProcessor('cartItemBeforeAdd', async function modifyQty(item) {
  const qty = this.request.body.qty; // Access context
  if (item.getData('qty') < qty) {
    await item.setData('qty', qty);
  }
  return item;
});

// Usage with context
await cart.addItem(2, 1, { request: { body: { qty: 8 } } });
```

Sources: [packages/evershop/src/modules/checkout/tests/unit/addItemSideEffect.test.js:63-84]()

## Priority and Execution Order

### Priority Mechanism

Processors with lower priority values execute first, allowing extensions to control execution order:

```mermaid
graph LR
    subgraph "Registration with Priority"
        R1["addProcessor(key, fn1, 0)"]
        R2["addProcessor(key, fn2, 10)"]
        R3["addProcessor(key, fn3, 20)"]
    end
    
    subgraph "Execution Order"
        E1["fn1(default_value)"]
        E2["fn2(result_from_fn1)"]
        E3["fn3(result_from_fn2)"]
        FINAL["Final Result"]
    end
    
    R1 --> E1
    R2 --> E2
    R3 --> E3
    
    E1 --> E2
    E2 --> E3
    E3 --> FINAL
    
    style FINAL fill:#c8e6c9
```

**Diagram: Processor Priority Execution**

[packages/evershop/src/modules/promotion/bootstrap.js:23-24]()

**Example Priority Usage:**

```javascript
// Base fields registered first (priority 0)
addProcessor('cartItemFields', registerCartItemBaseFields, 0);

// Promotion fields registered later (priority 11)
addProcessor('cartItemFields', registerCartItemPromotionFields, 11);

// Tax fields registered after promotion (priority 12)
addProcessor('cartItemFields', registerCartItemTaxFields, 12);
```

Sources: [packages/evershop/src/modules/promotion/bootstrap.js:23-24]()

## Testing Hooks and Processors

### Testing Hook Side Effects

[packages/evershop/src/modules/checkout/tests/unit/addItemSideEffect.test.js:1-84]()

```javascript
describe('Test addCartItem side effects', () => {
  it('Auto adding another item based on SKU', async () => {
    hookAfter('addCartItem', async function addFreeItem(addedItem, cart) {
      const productId = addedItem.getData('product_id');
      if (productId === 1) {
        await cart.addItem(2, 1, {});
      }
    });

    const cart = new Cart({ status: 1 });
    await cart.addItem(1, 1, {});

    const items = cart.getItems();
    expect(items.length).toEqual(2);
  });

  it('Prevent adding an item based on SKU', async () => {
    hookBefore('addCartItem', async function preventAddingItem(cart, productId) {
      const product = products.find((p) => p.product_id === productId);
      if (product['sku'] === 'SKU1') {
        throw new Error('This item is not saleable');
      }
    });

    const cart = new Cart({ status: 1 });
    
    try {
      await cart.addItem(1, 1, {});
    } catch (e) {
      expect(e.message).toEqual('This item is not saleable');
    }
  });
});
```

Sources: [packages/evershop/src/modules/checkout/tests/unit/addItemSideEffect.test.js:17-61]()

### Testing Processors

[packages/evershop/src/modules/checkout/tests/unit/addItemSideEffect.test.js:63-84]()

```javascript
it('Modify the item qty before adding it to the cart', async () => {
  addProcessor('cartItemBeforeAdd', async function modifyQty(item) {
    const qty = this.request.body.qty;
    if (item.getData('qty') < qty) {
      await item.setData('qty', qty);
    }
    return item;
  });

  const cart = new Cart({ status: 1 });
  
  await cart.addItem(2, 1, { request: { body: { qty: 8 } } });
  
  const items = cart.getItems();
  expect(items[0].getData('qty')).toEqual(8);
});
```

Sources: [packages/evershop/src/modules/checkout/tests/unit/addItemSideEffect.test.js:63-84]()

## Best Practices

### Hook Usage Guidelines

1. **Before Hooks for Validation**: Use `hookBefore` to validate input and prevent operations by throwing errors
2. **After Hooks for Side Effects**: Use `hookAfter` to trigger related actions without blocking the operation
3. **Error Handling**: Always throw descriptive errors in before hooks to communicate why an operation was prevented
4. **Avoid Heavy Operations**: Keep hooks lightweight; defer expensive operations to event subscribers
5. **Order Independence**: Design hooks to work regardless of registration order when possible

### Processor Usage Guidelines

1. **Field Registration Priority**: Register base fields at priority 0, module-specific fields at higher priorities
2. **Accumulative Pattern**: Design processors to accumulate values (arrays, objects) rather than replace them
3. **Return Values**: Always return the accumulated value from processor functions
4. **Synchronous vs Asynchronous**: Use `getValueSync` for simple lookups, `getValue` when async processing is needed
5. **Context Passing**: Pass relevant context data when retrieving processor values to enable request-specific behavior

### Integration Patterns

**Pattern 1: Field Extension**
```javascript
// In module bootstrap
export default () => {
  addProcessor('cartItemFields', (fields) => {
    return fields.concat([
      {
        key: 'custom_field',
        resolvers: [
          async function resolver() {
            return this.getData('product_id') * 2;
          }
        ],
        dependencies: ['product_id']
      }
    ]);
  }, 20); // Higher priority to run after base fields
};
```

**Pattern 2: Validator Registration**
```javascript
// In module bootstrap
export default () => {
  addProcessor('couponValidatorFunctions', (validators) => {
    return validators.concat([
      async function customValidator(cart, coupon) {
        // Validation logic
        return true;
      }
    ]);
  });
};
```

**Pattern 3: Hook with Side Effects**
```javascript
// In module bootstrap
export default () => {
  hookAfter('addCartItem', async function customSideEffect(addedItem, cart) {
    if (addedItem.getData('product_sku') === 'SPECIAL') {
      // Trigger custom action
      await customService.notifyPromotion(cart.getId());
    }
  });
};
```

Sources: [packages/evershop/src/modules/promotion/bootstrap.js:1-40](), [packages/evershop/src/modules/checkout/tests/unit/addItemSideEffect.test.js:1-84]()

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/evershop/src/components/common/Editor.scss](packages/evershop/src/components/common/Editor.scss)
- [packages/evershop/src/components/frontStore/cart/CartContext.tsx](packages/evershop/src/components/frontStore/cart/CartContext.tsx)
- [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx](packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx)
- [packages/evershop/src/components/frontStore/checkout/payment/BillingAddress.tsx](packages/evershop/src/components/frontStore/checkout/payment/BillingAddress.tsx)
- [packages/evershop/src/components/frontStore/checkout/shipment/ShippingMethods.tsx](packages/evershop/src/components/frontStore/checkout/shipment/ShippingMethods.tsx)
- [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx](packages/evershop/src/components/frontStore/customer/CustomerContext.tsx)
- [packages/evershop/src/components/frontStore/customer/LoginForm.tsx](packages/evershop/src/components/frontStore/customer/LoginForm.tsx)
- [packages/evershop/src/components/frontStore/customer/RegistrationForm.tsx](packages/evershop/src/components/frontStore/customer/RegistrationForm.tsx)
- [packages/evershop/src/components/frontStore/customer/address/addressForm/AddressForm.tsx](packages/evershop/src/components/frontStore/customer/address/addressForm/AddressForm.tsx)
- [packages/evershop/src/components/frontStore/customer/address/addressForm/Index.tsx](packages/evershop/src/components/frontStore/customer/address/addressForm/Index.tsx)
- [packages/evershop/src/lib/webpack/dev/createConfigClient.js](packages/evershop/src/lib/webpack/dev/createConfigClient.js)
- [packages/evershop/src/lib/webpack/loaders/AreaLoader.js](packages/evershop/src/lib/webpack/loaders/AreaLoader.js)
- [packages/evershop/src/lib/webpack/plugins/Tailwindcss.ts](packages/evershop/src/lib/webpack/plugins/Tailwindcss.ts)
- [packages/evershop/src/lib/webpack/prod/createConfigClient.js](packages/evershop/src/lib/webpack/prod/createConfigClient.js)
- [packages/evershop/src/modules/auth/pages/admin/adminLogin/LoginForm.scss](packages/evershop/src/modules/auth/pages/admin/adminLogin/LoginForm.scss)
- [packages/evershop/src/modules/base/pages/admin/all/global.scss](packages/evershop/src/modules/base/pages/admin/all/global.scss)
- [packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx](packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx)
- [packages/evershop/src/modules/base/pages/frontStore/all/global.scss](packages/evershop/src/modules/base/pages/frontStore/all/global.scss)
- [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.graphql](packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.graphql)
- [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.resolvers.ts](packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.resolvers.ts)
- [packages/evershop/src/modules/checkout/pages/frontStore/checkout/Checkout.tsx](packages/evershop/src/modules/checkout/pages/frontStore/checkout/Checkout.tsx)
- [packages/evershop/src/modules/cms/services/tailwind.frontStore.config.js](packages/evershop/src/modules/cms/services/tailwind.frontStore.config.js)
- [packages/evershop/src/modules/customer/api/createCustomer/[bodyParser]createCustomer.ts](packages/evershop/src/modules/customer/api/createCustomer/[bodyParser]createCustomer.ts)
- [packages/evershop/src/modules/customer/api/createCustomer/[context]bodyParser[auth].ts](packages/evershop/src/modules/customer/api/createCustomer/[context]bodyParser[auth].ts)
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.graphql](packages/evershop/src/modules/oms/graphql/types/Order/Order.graphql)
- [packages/evershop/src/modules/paypal/pages/frontStore/checkout/Paypal.tsx](packages/evershop/src/modules/paypal/pages/frontStore/checkout/Paypal.tsx)
- [packages/evershop/src/types/customerAddress.ts](packages/evershop/src/types/customerAddress.ts)

</details>



## Purpose and Scope

This page documents the React-based frontend architecture of Evershop, covering the component rendering system, state management via React Context providers, the dynamic Area-based component loading system, and the Webpack build pipeline. The frontend supports both **admin** and **frontstore** contexts with separate styling and component hierarchies.

For backend module architecture and data flow, see [Architecture](#2). For GraphQL API schemas and resolvers, see [GraphQL API Reference](#8). For specific UI components in individual modules, see [Core Modules](#4).

---

## Application Entry Points and Rendering

Evershop uses server-side rendering with React to deliver fully hydrated HTML. Each route has a designated entry component that establishes the provider hierarchy and renders the initial page structure.

### Frontstore Base Component

The frontstore entry point is [`Base.tsx`](packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx:1-348)() which sets up the provider hierarchy and renders the main layout:

```mermaid
graph TB
    subgraph "Base Component Hierarchy"
        Base["Base.tsx<br/>Entry Point"]
        CustomerProvider["CustomerProvider<br/>Auth & Addresses"]
        CartProvider["CartProvider<br/>Cart State"]
        LoadingBar["LoadingBar"]
        Header["Header"]
        Content["Area id='content'<br/>Page Content"]
        Footer["Footer"]
    end
    
    Base --> CustomerProvider
    CustomerProvider --> CartProvider
    CartProvider --> LoadingBar
    CartProvider --> Header
    CartProvider --> Content
    CartProvider --> Footer
    
    style Base fill:#e1f5ff
    style CustomerProvider fill:#c8e6c9
    style CartProvider fill:#ffccbc
```

**Diagram: Frontstore Component Hierarchy**

The `Base` component establishes the nested provider pattern:

1. **CustomerProvider** wraps the entire application, providing authentication state and customer data
2. **CartProvider** is nested within, providing cart operations and state
3. **LoadingBar**, **Header**, **Content** (via `Area`), and **Footer** consume these contexts

**Key characteristics:**
- GraphQL query fetches initial `myCart` and `customer` data server-side ([Base.tsx:63-347]())
- Context providers receive hydration data via props ([Base.tsx:26-56]())
- The `Area` component with `id="content"` serves as the dynamic content placeholder ([Base.tsx:50]())

**Sources:** `packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx`

### Layout Export Pattern

Components declare their placement in the page hierarchy using a `layout` export:

```javascript
export const layout = {
  areaId: 'body',
  sortOrder: 1
};
```

This pattern is processed by the build system to generate the component tree ([Base.tsx:58-61]()).

**Sources:** `packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx`

---

## Build System and Code Splitting

The build pipeline uses Webpack with separate configurations for development and production, implementing a sophisticated code-splitting strategy to optimize bundle sizes.

### Webpack Configuration Architecture

```mermaid
graph TB
    subgraph "Build Pipeline"
        RouteDiscovery["Route Discovery<br/>getRoutes()"]
        ComponentScan["Component Scanning<br/>getAllRouteComponents()"]
        AreaLoader["AreaLoader.js<br/>Webpack Loader"]
        ClientConfig["createConfigClient.js<br/>Webpack Config"]
    end
    
    subgraph "Output Bundles"
        AdminVendor["admin-vendor.js<br/>Third-party libs"]
        FrontstoreVendor["frontstore-vendor.js<br/>Third-party libs"]
        AdminComponents["admin-components.js<br/>@components/admin"]
        FrontstoreComponents["frontstore-components.js<br/>@components/frontStore"]
        Common["common.js<br/>@components/common"]
        RouteSpecific["Route Bundles<br/>routeId/client/*.js"]
    end
    
    RouteDiscovery --> ComponentScan
    ComponentScan --> AreaLoader
    AreaLoader --> ClientConfig
    ClientConfig --> AdminVendor
    ClientConfig --> FrontstoreVendor
    ClientConfig --> AdminComponents
    ClientConfig --> FrontstoreComponents
    ClientConfig --> Common
    ClientConfig --> RouteSpecific
    
    style AreaLoader fill:#ff9800
    style ClientConfig fill:#e1f5ff
```

**Diagram: Build Pipeline and Bundle Generation**

### Code Splitting Strategy

The production build ([createConfigClient.js:109-247]()) implements five cache groups:

| Bundle Type | Test Pattern | Priority | Purpose |
|------------|--------------|----------|---------|
| `admin-vendor` | `node_modules` (admin routes) | 20 | Third-party dependencies for admin |
| `frontstore-vendor` | `node_modules` (frontstore routes) | 20 | Third-party dependencies for frontstore |
| `common` | `@components/common` | 15 | Shared components across all routes |
| `admin-components` | `@components/admin` | 10 | Admin-specific components |
| `frontstore-components` | `@components/frontStore` | 10 | Frontstore-specific components |

**Key exclusions:** The `@evershop/evershop` core package and extensions are excluded from vendor bundles to enable hot reloading during development ([createConfigClient.js:136-150]()).

**Sources:** `packages/evershop/src/lib/webpack/prod/createConfigClient.js`

### AreaLoader: Dynamic Component Registry

The `AreaLoader` ([AreaLoader.js:1-117]()) is a custom Webpack loader that generates a component registry by scanning all React components for `layout` exports:

```mermaid
graph LR
    subgraph "AreaLoader Process"
        ScanFiles["Scan Component Files"]
        ParseLayout["Parse 'layout' Export<br/>Regex Match"]
        GenerateImports["Generate Import Statements"]
        BuildRegistry["Build Component Registry"]
        InjectCode["Inject into Index.js"]
    end
    
    ScanFiles --> ParseLayout
    ParseLayout --> GenerateImports
    GenerateImports --> BuildRegistry
    BuildRegistry --> InjectCode
    
    style AreaLoader fill:#ff9800
```

**Diagram: AreaLoader Processing Flow**

The loader ([AreaLoader.js:11-54]()):
1. Reads each component file and extracts `layout` metadata via regex ([AreaLoader.js:19-21]())
2. Parses `areaId` and `sortOrder` from the layout object ([AreaLoader.js:28-29]())
3. Generates import statements with unique component keys ([AreaLoader.js:36]())
4. Builds a nested registry structure organized by route and area ([AreaLoader.js:38-45]())
5. Injects the registry into the client entry point ([AreaLoader.js:104-116]())

**Output structure:**
```javascript
const components = {
  [routeId]: {
    [areaId]: {
      [componentKey]: {
        id: 'componentKey',
        sortOrder: 10,
        component: { default: ComponentReference }
      }
    }
  }
};
```

**Sources:** `packages/evershop/src/lib/webpack/loaders/AreaLoader.js`

### Tailwind CSS Processing

The build system processes Tailwind CSS differently for admin and frontstore contexts using the `Tailwindcss` plugin ([Tailwindcss.ts:15-136]()):

```mermaid
graph TB
    subgraph "Tailwind Processing"
        RouteAssets["Route CSS Assets"]
        JSContent["Collect Route JS<br/>for content scanning"]
        TailwindProcess["postcss + tailwindcss"]
        PrefixSelector["postcss-prefix-selector<br/>.admin or .frontStore"]
        CleanCSS["CleanCSS Minification"]
        Output["Optimized CSS Bundle"]
    end
    
    RouteAssets --> JSContent
    JSContent --> TailwindProcess
    TailwindProcess --> PrefixSelector
    PrefixSelector --> CleanCSS
    CleanCSS --> Output
    
    style TailwindProcess fill:#e1f5ff
```

**Diagram: Tailwind CSS Processing Pipeline**

**Key features:**
- **Context-aware configs:** Admin uses `tailwind.admin.config.js`, frontstore uses `tailwind.frontStore.config.js`
- **Prefix scoping:** CSS classes are prefixed with `.admin` or `.frontStore` to prevent conflicts ([createConfigClient.js:60-80]())
- **Content scanning:** Tailwind scans route-specific JavaScript bundles to include only used classes ([Tailwindcss.ts:116-124]())

**Sources:** 
- `packages/evershop/src/lib/webpack/plugins/Tailwindcss.ts`
- `packages/evershop/src/lib/webpack/dev/createConfigClient.js`

---

## React Context State Management

Evershop uses React Context API for global state management, implementing three primary context providers that form a nested hierarchy.

### Provider Hierarchy and Data Flow

```mermaid
graph TB
    subgraph "Context Provider Hierarchy"
        AppContext["AppContext<br/>(implicit)"]
        CustomerProvider["CustomerProvider<br/>CustomerContext + CustomerDispatchContext"]
        CartProvider["CartProvider<br/>CartStateContext + CartDispatchContext"]
        CheckoutProvider["CheckoutProvider<br/>CheckoutContext + CheckoutDispatchContext<br/>(conditional)"]
    end
    
    subgraph "State Dependencies"
        CustomerState["Customer State<br/>- customer: Customer<br/>- isLoading: boolean"]
        CartState["Cart State<br/>- data: CartData<br/>- loading: boolean<br/>- loadingStates<br/>- syncStatus"]
        CheckoutState["Checkout State<br/>- orderPlaced: boolean<br/>- orderId: string<br/>- checkoutData<br/>- registeredPaymentComponents"]
    end
    
    AppContext --> CustomerProvider
    CustomerProvider --> CartProvider
    CartProvider -.->|optional| CheckoutProvider
    
    CustomerProvider --> CustomerState
    CartProvider --> CartState
    CheckoutProvider --> CheckoutState
    
    CartState -.->|reads| CustomerState
    CheckoutState -.->|reads| CartState
    
    style CustomerProvider fill:#c8e6c9
    style CartProvider fill:#ffccbc
    style CheckoutProvider fill:#e1bee7
```

**Diagram: Context Provider Hierarchy and Dependencies**

**Sources:** `packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx`

### CustomerContext: Authentication and Profile

The `CustomerContext` ([CustomerContext.tsx:1-631]()) manages authentication state and customer profile data.

**State shape:**
```typescript
interface CustomerState {
  customer: Customer | undefined;  // undefined for guest users
  isLoading: boolean;
}

interface Customer {
  uuid: string;
  email: string;
  fullName: string;
  addresses: ExtendedCustomerAddress[];
  orders: Order[];
  addAddressApi: string;
}
```

**Dispatch methods:**
| Method | Purpose | API Endpoint |
|--------|---------|--------------|
| `login(data, redirectUrl)` | Authenticate customer | `loginAPI` prop |
| `register(data, loginIfSuccess, redirectUrl)` | Create account | `registerAPI` prop |
| `logout()` | End session | `logoutAPI` prop |
| `addAddress(addressData)` | Add customer address | `customer.addAddressApi` |
| `updateAddress(addressId, addressData)` | Modify address | `address.updateApi` |
| `deleteAddress(addressId)` | Remove address | `address.deleteApi` |

**Key features:**
- **Automatic sync:** After mutations, calls `appDispatch.fetchPageData()` to refresh customer data ([CustomerContext.tsx:369, 414, 489, 536, 578]())
- **Retry logic:** All API calls use exponential backoff retry ([CustomerContext.tsx:293-307]())
- **Effect-based updates:** `useEffect` syncs state when `initialCustomer` prop changes ([CustomerContext.tsx:324-332]())

**Usage example:**
```typescript
const { customer, isLoading } = useCustomer();
const { login, logout } = useCustomerDispatch();

// In a login form
await login({ email, password }, '/account');
```

**Sources:** `packages/evershop/src/components/frontStore/customer/CustomerContext.tsx`

### CartContext: Shopping Cart State

The `CartContext` ([CartContext.tsx:1-1312]()) provides comprehensive cart state management with granular loading states.

**State shape:**
```typescript
interface CartState {
  data: CartData;
  loading: boolean;  // Computed from loadingStates
  loadingStates: {
    addingItem: boolean;
    removingItem: string | null;  // Item ID being removed
    updatingItem: string | null;  // Item ID being updated
    addingPaymentMethod: boolean;
    addingShippingMethod: boolean;
    addingShippingAddress: boolean;
    addingBillingAddress: boolean;
    addingContactInfo: boolean;
    applyingCoupon: boolean;
    removingCoupon: boolean;
    fetchingShippingMethods: boolean;
  };
  syncStatus: {
    syncing: boolean;
    synced: boolean;
    trigger?: string;  // Reason for sync (CartSyncTrigger enum)
  };
}
```

**CartData structure** (extensible by third-party modules):
```typescript
interface CartData {
  uuid?: string;
  currency: string;
  items: CartItem[];
  totalQty: number;
  totalWeight: { value: number; unit: string };
  // Price breakdowns
  subTotal: Price;
  taxAmount: Price;
  discountAmount: Price;
  shippingFeeExclTax: Price;
  grandTotal: Price;
  // Methods and addresses
  shippingMethod?: string;
  paymentMethod?: string;
  shippingAddress?: CustomerAddressGraphql;
  billingAddress?: CustomerAddressGraphql;
  // API endpoints
  addItemApi: string;
  addPaymentMethodApi: string;
  addShippingMethodApi: string;
  checkoutApi: string;
  // Available methods
  availablePaymentMethods: { code: string; name: string }[];
  availableShippingMethods: { code: string; name: string; cost?: Price }[];
  // Extension point
  [extendedFields: string]: any;
}
```

**Dispatch methods:**
| Method | State Key | Sync Trigger |
|--------|-----------|--------------|
| `addItem(payload)` | `addingItem` | `CartSyncTrigger.ADD_ITEM` |
| `removeItem(itemId)` | `removingItem: itemId` | `CartSyncTrigger.REMOVE_ITEM` |
| `updateItem(itemId, payload)` | `updatingItem: itemId` | `CartSyncTrigger.UPDATE_ITEM` |
| `addPaymentMethod(code, name)` | `addingPaymentMethod` | `CartSyncTrigger.ADD_PAYMENT_METHOD` |
| `addShippingMethod(code, name)` | `addingShippingMethod` | `CartSyncTrigger.ADD_SHIPPING_METHOD` |
| `addShippingAddress(address)` | `addingShippingAddress` | `CartSyncTrigger.ADD_SHIPPING_ADDRESS` |
| `addBillingAddress(address)` | `addingBillingAddress` | `CartSyncTrigger.ADD_BILLING_ADDRESS` |
| `applyCoupon(code)` | `applyingCoupon` | `CartSyncTrigger.APPLY_COUPON` |
| `removeCoupon()` | `removingCoupon` | `CartSyncTrigger.REMOVE_COUPON` |
| `fetchAvailableShippingMethods(params)` | `fetchingShippingMethods` | N/A |

**Server sync mechanism:**
All mutation methods follow a consistent pattern ([CartContext.tsx:589-633]()):
1. Set specific loading state
2. Execute REST API call with retry logic
3. Call `syncCartWithServer(trigger)` to refetch via GraphQL
4. Clear loading state

**GraphQL integration:**
The context uses `urql` for GraphQL queries ([CartContext.tsx:476-498]()). The `myCart` query is defined in [`Base.tsx:63-161`]() and fetches comprehensive cart data including items, addresses, totals, and available methods.

**Sources:** `packages/evershop/src/components/frontStore/cart/CartContext.tsx`

### CheckoutContext: Order Placement

The `CheckoutContext` ([CheckoutContext.tsx:1-423]()) orchestrates the checkout flow and manages payment method rendering.

**State shape:**
```typescript
interface CheckoutState {
  orderPlaced: boolean;
  orderId?: string;
  loadingStates: {
    placingOrder: boolean;
  };
  allowGuestCheckout: boolean;
  checkoutData: CheckoutData;  // Accumulated form data
  registeredPaymentComponents: Record<string, PaymentMethodComponent>;
}
```

**CheckoutData accumulation:**
The context maintains a `checkoutData` object that components update as the user progresses through checkout:
```typescript
interface CheckoutData {
  shippingAddress?: Address;
  billingAddress?: Address;
  shippingMethod?: string;
  paymentMethod?: string;
  contactInfo?: { email: string };
  [customFields: string]: any;  // Extensions can add fields
}
```

**Dispatch methods:**
| Method | Purpose |
|--------|---------|
| `checkout()` | Submit all checkout data to `cart.checkoutApi` |
| `placeOrder()` | Legacy method for pre-filled cart data |
| `getPaymentMethods()` | Return available payment methods from cart |
| `getShippingMethods(params?)` | Fetch shipping methods (optionally by address) |
| `updateCheckoutData(data)` | Merge partial data into `checkoutData` |
| `registerPaymentComponent(code, component)` | Register payment UI components |

**Payment component registry:**
Payment methods (e.g., Stripe, PayPal) register custom UI components ([CheckoutContext.tsx:341-349]()):
```typescript
interface PaymentMethodComponent {
  nameRenderer: React.ComponentType<{ isSelected: boolean }>;
  formRenderer: React.ComponentType<{ isSelected: boolean }>;
  checkoutButtonRenderer: React.ComponentType<{ isSelected: boolean }>;
}
```

Example registration from PayPal integration ([Paypal.tsx:79-161]()):
```typescript
registerPaymentComponent('paypal', {
  nameRenderer: () => <div><span>PayPal</span><PaypalLogo /></div>,
  formRenderer: () => <div>You will be redirected to PayPal...</div>,
  checkoutButtonRenderer: () => <button onClick={checkout}>Pay with PayPal</button>
});
```

**React Hook Form integration:**
The context accepts an external `form` instance ([CheckoutContext.tsx:159]()) created with `react-hook-form`, enabling:
- Centralized validation across checkout steps
- Form state control via `enableForm()` / `disableForm()`
- Trigger validation before order placement ([CheckoutContext.tsx:283-288]())

**Sources:** 
- `packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx`
- `packages/evershop/src/modules/paypal/pages/frontStore/checkout/Paypal.tsx`

---

## Area-Based Component System

The Area system enables dynamic, extensible component placement throughout the application. Components self-register with areas via `layout` exports, and the build system generates a component registry.

### Area Component and Registration

```mermaid
graph TB
    subgraph "Component Registration Flow"
        ComponentFile["Component File<br/>export const layout = {...}"]
        AreaLoader["AreaLoader Webpack Plugin"]
        Registry["Component Registry<br/>window.eContext.components"]
        AreaComponent["Area Component<br/>Renders registered components"]
    end
    
    subgraph "Runtime Rendering"
        RouteMatch["Route Match"]
        LookupComponents["Lookup components[routeId][areaId]"]
        SortComponents["Sort by sortOrder"]
        RenderComponents["Render Components"]
    end
    
    ComponentFile --> AreaLoader
    AreaLoader --> Registry
    Registry --> AreaComponent
    
    RouteMatch --> LookupComponents
    LookupComponents --> SortComponents
    SortComponents --> RenderComponents
    
    style AreaLoader fill:#ff9800
    style AreaComponent fill:#e1f5ff
```

**Diagram: Area Component Registration and Rendering**

**Component registration pattern:**
```typescript
// In any component file
export default function MyComponent() {
  return <div>Content</div>;
}

export const layout = {
  areaId: 'content',    // Target area
  sortOrder: 20         // Rendering order
};
```

**Build-time processing:**
The `AreaLoader` ([AreaLoader.js:84-116]()):
1. Scans all component files for `layout` exports
2. Generates a global `components` registry keyed by route and area
3. Injects the registry into the client bundle
4. Assigns to `Area.defaultProps.components`

**Runtime rendering:**
The `Area` component (from `@components/common/Area.js`) looks up registered components for the current route and area, sorts by `sortOrder`, and renders them in sequence.

**Sources:** `packages/evershop/src/lib/webpack/loaders/AreaLoader.js`

### Widget Integration

Widgets are CMS-managed components that integrate with the Area system. The `WidgetManager` maintains a registry of widget types with their display components ([AreaLoader.js:56-82]()):

```typescript
interface Widget {
  type: string;                    // e.g., 'text_block', 'product_slider'
  component: string;               // Frontstore display component path
  settingComponent: string;        // Admin settings component path
  sortOrder?: number;
}
```

**Build integration:**
During the build, the AreaLoader includes widgets in the component registry under a special `'*'` area key ([AreaLoader.js:102]()), making them available for dynamic injection based on CMS configuration.

**Sources:** `packages/evershop/src/lib/webpack/loaders/AreaLoader.js`

---

## Styling Architecture

Evershop implements context-scoped styling with Tailwind CSS and SCSS, ensuring admin and frontstore styles don't conflict.

### CSS Scoping Strategy

```mermaid
graph TB
    subgraph "Admin Styles"
        AdminGlobal["global.scss<br/>body.admin wrapper"]
        AdminTailwind["@tailwind directives<br/>prefixed with .admin"]
        AdminVars["CSS Variables<br/>--primary, --surface, etc."]
    end
    
    subgraph "Frontstore Styles"
        FrontstoreGlobal["global.scss<br/>body.frontStore wrapper"]
        FrontstoreTailwind["@tailwind directives<br/>prefixed with .frontStore"]
        FrontstoreVars["CSS Variables<br/>--primary, --interactive, etc."]
    end
    
    subgraph "PostCSS Processing"
        TailwindPlugin["tailwindcss plugin"]
        PrefixPlugin["postcss-prefix-selector"]
        Autoprefixer["autoprefixer"]
    end
    
    AdminGlobal --> TailwindPlugin
    FrontstoreGlobal --> TailwindPlugin
    TailwindPlugin --> PrefixPlugin
    PrefixPlugin --> Autoprefixer
    
    style PrefixPlugin fill:#ff9800
```

**Diagram: CSS Scoping and Processing**

**Global style files:**
- Admin: [`packages/evershop/src/modules/base/pages/admin/all/global.scss`](packages/evershop/src/modules/base/pages/admin/all/global.scss:1-451)()
- Frontstore: [`packages/evershop/src/modules/base/pages/frontStore/all/global.scss`](packages/evershop/src/modules/base/pages/frontStore/all/global.scss:1-586)()

**Context identification:**
Both files define `body.admin` and `body.frontStore` selectors with context-specific CSS variables ([global.scss:5-24]()).

**Tailwind prefix scoping:**
The `postcss-prefix-selector` plugin adds `.admin` or `.frontStore` prefixes to all Tailwind classes ([createConfigClient.js:60-80]()), except for `:root`, `html`, `body`, and `*` selectors.

**Form styling:**
Both contexts define extensive form field styles within `@layer base` ([global.scss:93-437]() for admin, [global.scss:231-573]() for frontstore), including:
- Input, select, textarea styling
- Checkbox and radio button styles
- react-select integration
- Error states and validation styling

**Sources:**
- `packages/evershop/src/modules/base/pages/admin/all/global.scss`
- `packages/evershop/src/modules/base/pages/frontStore/all/global.scss`
- `packages/evershop/src/lib/webpack/dev/createConfigClient.js`

### Tailwind Configuration

Separate Tailwind configs define theme tokens for each context:

**Frontstore theme** ([tailwind.frontStore.config.js:3-37]()):
```javascript
{
  colors: {
    primary: '#008060',
    interactive: '#2c6ecb',
    critical: '#fa4545',
    button: '#008060'
  }
}
```

**Admin theme:** Similar structure with potentially different values for admin-specific UI.

**Sources:** `packages/evershop/src/modules/cms/services/tailwind.frontStore.config.js`

---

## Form Components and Validation

Evershop uses `react-hook-form` for form state management, with custom field components that integrate validation and styling.

### Form Architecture

```mermaid
graph TB
    subgraph "Form Component Hierarchy"
        FormComponent["Form Component<br/>useForm() hook"]
        FormContext["FormContext<br/>via FormProvider"]
        FieldComponents["Field Components<br/>InputField, SelectField, etc."]
        ValidationRules["Validation Rules<br/>required, pattern, custom"]
    end
    
    subgraph "Usage Example"
        LoginForm["LoginForm.tsx"]
        CustomerDispatch["useCustomerDispatch()"]
        SubmitHandler["onSubmit handler"]
    end
    
    FormComponent --> FormContext
    FormContext --> FieldComponents
    FieldComponents --> ValidationRules
    
    LoginForm --> FormComponent
    LoginForm --> CustomerDispatch
    LoginForm --> SubmitHandler
    
    style FormComponent fill:#e1f5ff
    style FieldComponents fill:#c8e6c9
```

**Diagram: Form Component Architecture**

### Custom Form Component

The `Form` component ([imported in LoginForm.tsx:3]()) wraps `react-hook-form`:
```typescript
<Form
  id="loginForm"
  method="POST"
  onSubmit={async (data) => {
    await login({ email: data.email, password: data.password }, redirectUrl);
  }}
  submitBtn={false}  // Optionally disable default submit button
>
  {/* Field components */}
</Form>
```

### Field Components with Validation

**InputField example** ([LoginForm.tsx:80-89]()):
```typescript
<InputField
  prefixIcon={<EnvelopeIcon className="h-5 w-5" />}
  name="email"
  label={_('Email')}
  placeholder={_('Email')}
  required
  validation={{
    required: _('Email is required')
  }}
/>
```

**PasswordField with toggle** ([LoginForm.tsx:97-107]()):
```typescript
<PasswordField
  prefixIcon={<LockClosedIcon className="h-5 w-5" />}
  name="password"
  label={_('Password')}
  placeholder={_('Password')}
  required
  showToggle  // Show/hide password button
  validation={{
    required: _('Password is required')
  }}
/>
```

### Address Form with Dynamic Fields

The `CustomerAddressForm` ([AddressForm.tsx:24-139]()) demonstrates field name prefixing for nested forms:

```typescript
<CustomerAddressForm
  areaId="checkoutBillingAddressForm"
  fieldNamePrefix="billingAddress"  // Generates fields like 'billingAddress.country'
  address={initialAddress}
/>
```

**Dynamic province selection** ([AddressForm.tsx:36-39, 122-127]()):
```typescript
const selectedCountry = watch('billingAddress.country');
const provinces = allowCountries.find(c => c.value === selectedCountry)?.provinces || [];

<ProvinceAndPostcode provinces={provinces} />
```

**Sources:**
- `packages/evershop/src/components/frontStore/customer/LoginForm.tsx`
- `packages/evershop/src/components/frontStore/customer/RegistrationForm.tsx`
- `packages/evershop/src/components/frontStore/customer/address/addressForm/AddressForm.tsx`

---

## GraphQL Integration

The frontend uses `urql` for GraphQL queries and mutations, with query definitions co-located with components.

### Query Export Pattern

Components export GraphQL queries alongside their default export:

**Base.tsx query** ([Base.tsx:63-161]()):
```typescript
export const query = `
  query Query {
    myCart {
      ...ShoppingCart
      addItemApi
      items {
        ...ShoppingCartItem
        removeApi
        updateQtyApi
      }
    }
    customer: currentCustomer {
      email
      fullName
      addresses { ... }
      orders { ... }
    }
  }
`;

export const fragments = `
  fragment ShoppingCart on ShoppingCart { ... }
  fragment ShoppingCartItem on ShoppingCartItem { ... }
`;
```

**Query execution:**
Queries are executed server-side during SSR, and results are passed as props to components.

### urql Client Usage

For client-side queries, components use the `useQuery` hook ([Index.tsx:31-35]()):
```typescript
const [result] = useQuery({ query: CountriesQuery });
const { data, fetching, error } = result;
```

**Sources:**
- `packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx`
- `packages/evershop/src/components/frontStore/customer/address/addressForm/Index.tsx`

---

## Key Frontend Patterns

### 1. Hydration from Server Props

Components receive initial data from GraphQL queries executed during SSR:
```typescript
export default function Base({ myCart, customer }: BaseProps) {
  return (
    <CustomerProvider initialCustomer={customer}>
      <CartProvider cart={myCart}>
        {/* ... */}
      </CartProvider>
    </CustomerProvider>
  );
}
```

### 2. Optimistic UI Updates

Cart operations update immediately while syncing with server:
```typescript
// Set loading state
dispatch({ type: 'SET_SPECIFIC_LOADING', payload: { operation: 'addingItem', loading: true } });
// API call
await fetch(addItemApi, { ... });
// Sync with GraphQL
await syncCartWithServer(CartSyncTrigger.ADD_ITEM);
```

### 3. Retry Logic

All API calls use exponential backoff ([CustomerContext.tsx:293-307]()):
```typescript
const retry = async (fn, retries = 3, delay = 1000) => {
  try {
    return await fn();
  } catch (error) {
    if (retries > 0) {
      await new Promise(resolve => setTimeout(resolve, delay));
      return retry(fn, retries - 1, delay * 2);
    }
    throw error;
  }
};
```

### 4. Extension Points

- **CartData extensibility:** `[extendedFields: string]: any` allows third-party fields
- **CheckoutData accumulation:** Custom checkout fields via `updateCheckoutData()`
- **Payment component registry:** `registerPaymentComponent()` for custom payment UIs
- **Area system:** Components register with any area ID via `layout` exports

**Sources:**
- `packages/evershop/src/components/frontStore/cart/CartContext.tsx`
- `packages/evershop/src/components/frontStore/customer/CustomerContext.tsx`
- `packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx`

---

# Page: React Context System

# React Context System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/evershop/src/components/frontStore/cart/CartContext.tsx](packages/evershop/src/components/frontStore/cart/CartContext.tsx)
- [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx](packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx)
- [packages/evershop/src/components/frontStore/checkout/payment/BillingAddress.tsx](packages/evershop/src/components/frontStore/checkout/payment/BillingAddress.tsx)
- [packages/evershop/src/components/frontStore/checkout/shipment/ShippingMethods.tsx](packages/evershop/src/components/frontStore/checkout/shipment/ShippingMethods.tsx)
- [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx](packages/evershop/src/components/frontStore/customer/CustomerContext.tsx)
- [packages/evershop/src/components/frontStore/customer/LoginForm.tsx](packages/evershop/src/components/frontStore/customer/LoginForm.tsx)
- [packages/evershop/src/components/frontStore/customer/RegistrationForm.tsx](packages/evershop/src/components/frontStore/customer/RegistrationForm.tsx)
- [packages/evershop/src/components/frontStore/customer/address/addressForm/AddressForm.tsx](packages/evershop/src/components/frontStore/customer/address/addressForm/AddressForm.tsx)
- [packages/evershop/src/components/frontStore/customer/address/addressForm/Index.tsx](packages/evershop/src/components/frontStore/customer/address/addressForm/Index.tsx)
- [packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx](packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx)
- [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.graphql](packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.graphql)
- [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.resolvers.ts](packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.resolvers.ts)
- [packages/evershop/src/modules/checkout/pages/frontStore/checkout/Checkout.tsx](packages/evershop/src/modules/checkout/pages/frontStore/checkout/Checkout.tsx)
- [packages/evershop/src/modules/customer/api/createCustomer/[bodyParser]createCustomer.ts](packages/evershop/src/modules/customer/api/createCustomer/[bodyParser]createCustomer.ts)
- [packages/evershop/src/modules/customer/api/createCustomer/[context]bodyParser[auth].ts](packages/evershop/src/modules/customer/api/createCustomer/[context]bodyParser[auth].ts)
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.graphql](packages/evershop/src/modules/oms/graphql/types/Order/Order.graphql)
- [packages/evershop/src/modules/paypal/pages/frontStore/checkout/Paypal.tsx](packages/evershop/src/modules/paypal/pages/frontStore/checkout/Paypal.tsx)
- [packages/evershop/src/types/customerAddress.ts](packages/evershop/src/types/customerAddress.ts)

</details>



## Purpose and Scope

This document describes the React Context-based state management system used in Evershop's frontend. The context system manages authentication, shopping cart operations, and checkout flow through three primary contexts: `CustomerContext`, `CartContext`, and `CheckoutContext`. These contexts provide global state accessible to components throughout the application without prop drilling.

For information about the Area component system and dynamic component loading, see [Component System and Areas](#7.2). For details about admin UI components, see [Admin UI Components](#7.3).

## Context Architecture Overview

The frontend state management uses a hierarchical provider structure where contexts are nested to establish dependencies and data flow patterns.

```mermaid
graph TB
    subgraph "Provider Hierarchy"
        Base["Base.tsx<br/>Application Root"]
        CustomerProv["CustomerProvider<br/>Auth & Profile"]
        CartProv["CartProvider<br/>Cart Operations"]
        CheckoutProv["CheckoutProvider<br/>Checkout Flow<br/>(Checkout Page Only)"]
    end
    
    subgraph "Context Hooks"
        useCustomer["useCustomer()<br/>State Access"]
        useCustomerDispatch["useCustomerDispatch()<br/>Actions"]
        useCartState["useCartState()<br/>State Access"]
        useCartDispatch["useCartDispatch()<br/>Actions"]
        useCheckout["useCheckout()<br/>State Access"]
        useCheckoutDispatch["useCheckoutDispatch()<br/>Actions"]
    end
    
    subgraph "State Interfaces"
        CustomerState["CustomerState<br/>customer, isLoading"]
        CartState["CartState<br/>data, loading, loadingStates, syncStatus"]
        CheckoutState["CheckoutState<br/>orderPlaced, orderId, checkoutData"]
    end
    
    Base --> CustomerProv
    CustomerProv --> CartProv
    CartProv -.->|checkout page| CheckoutProv
    
    CustomerProv --> useCustomer
    CustomerProv --> useCustomerDispatch
    CartProv --> useCartState
    CartProv --> useCartDispatch
    CheckoutProv --> useCheckout
    CheckoutProv --> useCheckoutDispatch
    
    useCustomer --> CustomerState
    useCartState --> CartState
    useCheckout --> CheckoutState
```

**Sources:** [packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx:1-62](), [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx:278-283](), [packages/evershop/src/components/frontStore/cart/CartContext.tsx:402-403](), [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:146-151]()

## CustomerContext

### Purpose and Structure

`CustomerContext` manages customer authentication state, user profile data, addresses, and order history. It provides methods for login, registration, logout, and address management.

```mermaid
graph LR
    subgraph "CustomerContext Components"
        Provider["CustomerProvider"]
        StateCtx["CustomerContext<br/>(State)"]
        DispatchCtx["CustomerDispatchContext<br/>(Dispatch)"]
    end
    
    subgraph "State Structure"
        State["CustomerState"]
        Customer["customer?: Customer"]
        Loading["isLoading: boolean"]
    end
    
    subgraph "Dispatch Methods"
        Login["login(data, redirectUrl)"]
        Register["register(data, loginIfSuccess, redirectUrl)"]
        Logout["logout()"]
        SetCustomer["setCustomer(customer)"]
        AddAddress["addAddress(addressData)"]
        UpdateAddress["updateAddress(addressId, data)"]
        DeleteAddress["deleteAddress(addressId)"]
    end
    
    Provider --> StateCtx
    Provider --> DispatchCtx
    StateCtx --> State
    State --> Customer
    State --> Loading
    DispatchCtx --> Login
    DispatchCtx --> Register
    DispatchCtx --> Logout
    DispatchCtx --> SetCustomer
    DispatchCtx --> AddAddress
    DispatchCtx --> UpdateAddress
    DispatchCtx --> DeleteAddress
```

**Sources:** [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx:194-276](), [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx:309-610]()

### Customer Data Model

The `Customer` interface represents the authenticated user and includes nested data for addresses and orders:

| Field | Type | Description |
|-------|------|-------------|
| `uuid` | `string` | Unique customer identifier |
| `email` | `string` | Customer email address |
| `fullName` | `string` | Customer full name |
| `groupId` | `string` | Customer group identifier |
| `addresses` | `ExtendedCustomerAddress[]` | List of saved addresses |
| `orders` | `Order[]` | Customer order history |
| `addAddressApi` | `string` | API endpoint for adding addresses |
| `createdAt` | `{ value: string, text: string }` | Account creation timestamp |

**Sources:** [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx:194-207]()

### Authentication Flow

The authentication methods integrate with the application's page data refresh mechanism to update customer state after successful operations:

```mermaid
sequenceDiagram
    participant Component
    participant CustomerDispatch
    participant API
    participant AppDispatch
    
    Component->>CustomerDispatch: login(email, password, redirectUrl)
    CustomerDispatch->>CustomerDispatch: SET_LOADING(true)
    CustomerDispatch->>API: POST loginAPI
    API-->>CustomerDispatch: Response
    CustomerDispatch->>AppDispatch: fetchPageData(getCurrentAjaxUrl())
    AppDispatch-->>CustomerDispatch: Updated page data
    CustomerDispatch->>CustomerDispatch: SET_CUSTOMER(customer)
    CustomerDispatch->>Component: Redirect to redirectUrl
```

**Sources:** [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx:342-380](), [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx:382-429](), [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx:432-452]()

### Reducer Actions

The `customerReducer` handles three action types:

| Action Type | Payload | Description |
|------------|---------|-------------|
| `SET_LOADING` | `boolean` | Updates loading state |
| `SET_CUSTOMER` | `Customer \| undefined` | Sets customer data and clears loading |
| `LOGOUT` | none | Clears customer data |

**Sources:** [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx:224-243]()

### Address Management

Address operations follow a consistent pattern: execute API call, then refresh page data to sync with server state:

```typescript
// Pattern used in addAddress, updateAddress, deleteAddress
const addAddress = async (addressData) => {
  // 1. Call API endpoint
  await fetch(customer.addAddressApi, { method: 'POST', body: JSON.stringify(addressData) });
  
  // 2. Refresh page data to get updated customer with new address
  await appDispatch.fetchPageData(getCurrentAjaxUrl());
  
  // 3. Return the new address from response
  return newAddress;
};
```

**Sources:** [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx:459-501](), [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx:503-547](), [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx:550-581]()

### Usage Example

Components consume the context through two hooks:

```typescript
// Access state
const { customer, isLoading } = useCustomer();

// Access dispatch methods
const { login, register, logout, addAddress } = useCustomerDispatch();
```

**Sources:** [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx:612-628](), [packages/evershop/src/components/frontStore/customer/LoginForm.tsx:6](), [packages/evershop/src/components/frontStore/customer/LoginForm.tsx:37]()

## CartContext

### Purpose and Structure

`CartContext` manages shopping cart state with granular loading indicators, GraphQL integration via urql, and optimistic updates synchronized with the server. It provides comprehensive cart operations including item management, address handling, payment/shipping method selection, and coupon application.

```mermaid
graph TB
    subgraph "CartContext Structure"
        CartProvider["CartProvider"]
        StateCtx["CartStateContext"]
        DispatchCtx["CartDispatchContext"]
    end
    
    subgraph "State Management"
        State["CartState"]
        Data["data: CartData"]
        Loading["loading: boolean"]
        LoadingStates["loadingStates: {...}"]
        SyncStatus["syncStatus: {...}"]
    end
    
    subgraph "Core Operations"
        AddItem["addItem(sku, qty)"]
        RemoveItem["removeItem(itemId)"]
        UpdateItem["updateItem(itemId, qty, action)"]
        SyncCart["syncCartWithServer(trigger)"]
    end
    
    subgraph "Checkout Operations"
        AddPayment["addPaymentMethod(code, name)"]
        AddShipping["addShippingMethod(code, name)"]
        AddShipAddr["addShippingAddress(address)"]
        AddBillAddr["addBillingAddress(address)"]
        AddContact["addContactInfo(email)"]
        ApplyCoupon["applyCoupon(code)"]
        RemoveCoupon["removeCoupon()"]
    end
    
    subgraph "GraphQL Integration"
        UrqlClient["urql Client"]
        RefetchCart["refetchCart()"]
        Query["CartQuery"]
    end
    
    CartProvider --> StateCtx
    CartProvider --> DispatchCtx
    CartProvider --> UrqlClient
    
    StateCtx --> State
    State --> Data
    State --> Loading
    State --> LoadingStates
    State --> SyncStatus
    
    DispatchCtx --> AddItem
    DispatchCtx --> RemoveItem
    DispatchCtx --> UpdateItem
    DispatchCtx --> SyncCart
    DispatchCtx --> AddPayment
    DispatchCtx --> AddShipping
    DispatchCtx --> AddShipAddr
    DispatchCtx --> AddBillAddr
    DispatchCtx --> AddContact
    DispatchCtx --> ApplyCoupon
    DispatchCtx --> RemoveCoupon
    
    UrqlClient --> RefetchCart
    RefetchCart --> Query
    SyncCart --> RefetchCart
```

**Sources:** [packages/evershop/src/components/frontStore/cart/CartContext.tsx:258-324](), [packages/evershop/src/components/frontStore/cart/CartContext.tsx:402-403](), [packages/evershop/src/components/frontStore/cart/CartContext.tsx:470-498]()

### CartState Structure

The cart state includes detailed loading states for each operation type:

| Field | Type | Description |
|-------|------|-------------|
| `data` | `CartData` | Complete cart data including items, totals, addresses |
| `loading` | `boolean` | Overall loading state (derived from loadingStates) |
| `loadingStates` | `object` | Granular loading indicators for each operation |
| `loadingStates.addingItem` | `boolean` | Adding item to cart |
| `loadingStates.removingItem` | `string \| null` | Item ID being removed |
| `loadingStates.updatingItem` | `string \| null` | Item ID being updated |
| `loadingStates.addingPaymentMethod` | `boolean` | Adding payment method |
| `loadingStates.addingShippingMethod` | `boolean` | Adding shipping method |
| `loadingStates.addingShippingAddress` | `boolean` | Adding shipping address |
| `loadingStates.addingBillingAddress` | `boolean` | Adding billing address |
| `loadingStates.addingContactInfo` | `boolean` | Adding contact information |
| `loadingStates.applyingCoupon` | `boolean` | Applying coupon code |
| `loadingStates.removingCoupon` | `boolean` | Removing coupon code |
| `loadingStates.fetchingShippingMethods` | `boolean` | Fetching shipping methods |
| `syncStatus` | `object` | Server synchronization status |
| `syncStatus.syncing` | `boolean` | Whether sync is in progress |
| `syncStatus.synced` | `boolean` | Whether last sync succeeded |
| `syncStatus.trigger` | `string \| undefined` | What triggered the sync |

**Sources:** [packages/evershop/src/components/frontStore/cart/CartContext.tsx:258-280]()

### CartData Interface

`CartData` is extensible to allow third-party extensions to add custom fields:

```typescript
interface CartData {
  // Core fields
  uuid?: string;
  currency: string;
  totalQty: number;
  totalWeight: { value: number; unit: string };
  items: CartItem[];
  
  // Totals and calculations
  subTotal: Price;
  subTotalInclTax: Price;
  taxAmount: Price;
  discountAmount: Price;
  grandTotal: Price;
  
  // API endpoints
  addItemApi: string;
  addPaymentMethodApi: string;
  addShippingMethodApi: string;
  checkoutApi: string;
  // ... other API endpoints
  
  // Available methods
  availablePaymentMethods: { code: string; name: string }[];
  availableShippingMethods: { code: string; name: string; cost?: Price }[];
  
  // Extensibility
  [extendedFields: string]: any;
}
```

**Sources:** [packages/evershop/src/components/frontStore/cart/CartContext.tsx:150-256]()

### Cart Synchronization Pattern

All cart operations follow a consistent pattern with sync triggers:

```mermaid
sequenceDiagram
    participant Component
    participant CartDispatch
    participant API
    participant SyncCart
    participant GraphQL
    
    Component->>CartDispatch: addItem(sku, qty)
    CartDispatch->>CartDispatch: SET_SPECIFIC_LOADING(addingItem, true)
    CartDispatch->>API: POST addItemApi
    API-->>CartDispatch: Success response
    CartDispatch->>SyncCart: syncCartWithServer('addItem')
    SyncCart->>SyncCart: SET_SYNC_STATUS(syncing: true)
    SyncCart->>GraphQL: refetchCart()
    GraphQL-->>SyncCart: Updated cart data
    SyncCart->>SyncCart: SET_CART(updated data)
    SyncCart->>SyncCart: SET_SYNC_STATUS(synced: true)
    CartDispatch->>CartDispatch: SET_SPECIFIC_LOADING(addingItem, false)
```

**Sources:** [packages/evershop/src/components/frontStore/cart/CartContext.tsx:589-633](), [packages/evershop/src/components/frontStore/cart/CartContext.tsx:516-547]()

### Sync Triggers Enumeration

The `CartSyncTrigger` enum identifies what operation triggered a cart sync:

```typescript
enum CartSyncTrigger {
  ADD_ITEM = 'addItem',
  REMOVE_ITEM = 'removeItem',
  UPDATE_ITEM = 'updateItem',
  ADD_PAYMENT_METHOD = 'addPaymentMethod',
  ADD_SHIPPING_METHOD = 'addShippingMethod',
  ADD_SHIPPING_ADDRESS = 'addShippingAddress',
  ADD_BILLING_ADDRESS = 'addBillingAddress',
  ADD_CONTACT_INFO = 'addContactInfo',
  APPLY_COUPON = 'applyCoupon',
  REMOVE_COUPON = 'removeCoupon'
}
```

**Sources:** [packages/evershop/src/components/frontStore/cart/CartContext.tsx:32-43]()

### Reducer Actions

The `cartReducer` handles these action types:

| Action Type | Payload | Description |
|------------|---------|-------------|
| `SET_CART` | `Partial<CartData>` | Updates cart data, clears loading states |
| `SET_SPECIFIC_LOADING` | `{ operation, loading, itemId? }` | Sets specific loading state |
| `SET_ERROR` | `string \| null` | Sets error message, clears loading |
| `CLEAR_ERROR` | none | Clears error and errors array |
| `SET_SYNC_STATUS` | `{ syncing?, synced?, trigger? }` | Updates sync status |

**Sources:** [packages/evershop/src/components/frontStore/cart/CartContext.tsx:326-400]()

### GraphQL Integration

Cart data is fetched via urql with the query defined in `Base.tsx`:

```mermaid
graph LR
    subgraph "GraphQL Query Flow"
        BaseQuery["Base.tsx query<br/>myCart fragment"]
        UrqlClient["urql Client"]
        CartResolver["Cart.resolvers.ts"]
        CartService["getMyCart(sessionID, customerId)"]
    end
    
    subgraph "Cart Data"
        CartClass["Cart DataObject"]
        Items["items: CartItem[]"]
        Totals["Calculated Totals"]
        APIs["API URLs"]
    end
    
    BaseQuery --> UrqlClient
    UrqlClient --> CartResolver
    CartResolver --> CartService
    CartService --> CartClass
    CartClass --> Items
    CartClass --> Totals
    CartClass --> APIs
```

**Sources:** [packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx:63-161](), [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.resolvers.ts:9-72](), [packages/evershop/src/components/frontStore/cart/CartContext.tsx:494-498]()

### Retry Logic

All API operations implement exponential backoff retry:

```typescript
const retry = async <T>(fn: () => Promise<T>, retries = 2, delay = 1000): Promise<T> => {
  try {
    return await fn();
  } catch (error) {
    if (retries > 0) {
      await new Promise((resolve) => setTimeout(resolve, delay));
      return retry(fn, retries - 1, delay * 2);
    }
    throw error;
  }
};
```

**Sources:** [packages/evershop/src/components/frontStore/cart/CartContext.tsx:500-514]()

### Usage Example

Components access cart state and operations through two hooks:

```typescript
// Access cart state
const { data, loading, loadingStates, syncStatus } = useCartState();

// Access cart operations
const { addItem, removeItem, updateItem, applyCoupon, syncCartWithServer } = useCartDispatch();

// Example: Add item to cart
await addItem({ sku: 'PRODUCT-SKU', qty: 1 });

// Check specific loading state
if (loadingStates.addingItem) {
  // Show loading indicator
}
```

**Sources:** [packages/evershop/src/components/frontStore/cart/CartContext.tsx:1161-1180]()

## CheckoutContext

### Purpose and Structure

`CheckoutContext` manages the checkout flow, payment method selection, and order placement. It integrates with `CartContext` and provides a payment component registry system for extensible payment methods.

```mermaid
graph TB
    subgraph "CheckoutContext Structure"
        Provider["CheckoutProvider"]
        StateCtx["CheckoutContext"]
        DispatchCtx["CheckoutDispatchContext"]
    end
    
    subgraph "State Components"
        State["CheckoutState"]
        OrderPlaced["orderPlaced: boolean"]
        OrderId["orderId?: string"]
        LoadingStates["loadingStates"]
        CheckoutData["checkoutData: CheckoutData"]
        PaymentRegistry["registeredPaymentComponents"]
    end
    
    subgraph "Core Operations"
        PlaceOrder["placeOrder()"]
        Checkout["checkout()"]
        GetPayments["getPaymentMethods()"]
        GetShipping["getShippingMethods(params?)"]
    end
    
    subgraph "Data Management"
        SetCheckout["setCheckoutData(data)"]
        UpdateCheckout["updateCheckoutData(data)"]
        ClearCheckout["clearCheckoutData()"]
    end
    
    subgraph "Payment Registry"
        Register["registerPaymentComponent(code, component)"]
        Components["PaymentMethodComponent"]
        NameRenderer["nameRenderer"]
        FormRenderer["formRenderer"]
        ButtonRenderer["checkoutButtonRenderer"]
    end
    
    subgraph "Form Integration"
        RHForm["react-hook-form<br/>UseFormReturn"]
        EnableForm["enableForm()"]
        DisableForm["disableForm()"]
    end
    
    Provider --> StateCtx
    Provider --> DispatchCtx
    Provider --> RHForm
    
    StateCtx --> State
    State --> OrderPlaced
    State --> OrderId
    State --> LoadingStates
    State --> CheckoutData
    State --> PaymentRegistry
    StateCtx --> RHForm
    
    DispatchCtx --> PlaceOrder
    DispatchCtx --> Checkout
    DispatchCtx --> GetPayments
    DispatchCtx --> GetShipping
    DispatchCtx --> SetCheckout
    DispatchCtx --> UpdateCheckout
    DispatchCtx --> ClearCheckout
    DispatchCtx --> Register
    DispatchCtx --> EnableForm
    DispatchCtx --> DisableForm
    
    Register --> Components
    Components --> NameRenderer
    Components --> FormRenderer
    Components --> ButtonRenderer
```

**Sources:** [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:50-82](), [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:116-143](), [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:181-397]()

### CheckoutState Interface

| Field | Type | Description |
|-------|------|-------------|
| `orderPlaced` | `boolean` | Whether order has been placed |
| `orderId` | `string \| undefined` | Placed order UUID |
| `loadingStates.placingOrder` | `boolean` | Order placement in progress |
| `allowGuestCheckout` | `boolean` | Whether guests can checkout |
| `checkoutData` | `CheckoutData` | Collected checkout form data |
| `registeredPaymentComponents` | `Record<string, PaymentMethodComponent>` | Payment method UI components |
| `cartId` | `string \| undefined` | Current cart UUID (computed) |
| `checkoutSuccessUrl` | `string` | URL to redirect after success |
| `loading` | `boolean` | Overall loading state (computed) |
| `requiresShipment` | `boolean` | Whether cart requires shipping (computed) |
| `form` | `UseFormReturn<any>` | react-hook-form instance |

**Sources:** [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:50-82](), [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:116-123]()

### CheckoutData Management

The `checkoutData` object accumulates form data as the user progresses through checkout steps:

```typescript
interface CheckoutData {
  shippingAddress?: Address;
  billingAddress?: Address;
  shippingMethod?: string;
  paymentMethod?: string;
  contactInfo?: { email: string };
  // Extensible for payment-specific data
  [key: string]: any;
}
```

Components update checkout data via `updateCheckoutData`:

```typescript
const { updateCheckoutData } = useCheckoutDispatch();

// Update shipping address
updateCheckoutData({ shippingAddress: addressData });

// Update payment method
updateCheckoutData({ paymentMethod: 'stripe' });
```

**Sources:** [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:57](), [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:328-338]()

### Payment Method Registry

The payment component registry allows payment extensions to provide custom UI components:

```mermaid
graph LR
    subgraph "Payment Extension"
        PaypalComponent["Paypal.tsx"]
        RegisterCall["registerPaymentComponent('paypal', {...})"]
    end
    
    subgraph "PaymentMethodComponent"
        NameRenderer["nameRenderer:<br/>Display name & logo"]
        FormRenderer["formRenderer:<br/>Payment form fields"]
        ButtonRenderer["checkoutButtonRenderer:<br/>Custom checkout button"]
    end
    
    subgraph "CheckoutContext"
        Registry["registeredPaymentComponents"]
        PaypalEntry["paypal: PaymentMethodComponent"]
        StripeEntry["stripe: PaymentMethodComponent"]
    end
    
    subgraph "Payment Component"
        PaymentComp["Payment.tsx"]
        RenderName["Render payment name"]
        RenderForm["Render payment form"]
        RenderButton["Render checkout button"]
    end
    
    PaypalComponent --> RegisterCall
    RegisterCall --> NameRenderer
    RegisterCall --> FormRenderer
    RegisterCall --> ButtonRenderer
    
    NameRenderer --> Registry
    FormRenderer --> Registry
    ButtonRenderer --> Registry
    
    Registry --> PaypalEntry
    Registry --> StripeEntry
    
    PaymentComp --> RenderName
    PaymentComp --> RenderForm
    PaymentComp --> RenderButton
    
    RenderName --> PaypalEntry
    RenderForm --> PaypalEntry
    RenderButton --> PaypalEntry
```

**Sources:** [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:24-32](), [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:341-349](), [packages/evershop/src/modules/paypal/pages/frontStore/checkout/Paypal.tsx:79-192]()

### Checkout vs PlaceOrder

The context provides two order placement methods:

| Method | Purpose | API Endpoint | Prerequisites |
|--------|---------|--------------|---------------|
| `placeOrder()` | Legacy API - assumes cart data already set | `placeOrderApi` | Cart must have payment method, shipping method, addresses |
| `checkout()` | Single-step checkout - submits all data at once | `cart.checkoutApi` | Collects all data from `checkoutData` |

The `checkout()` method triggers form validation before submission:

```typescript
const checkout = async () => {
  // Validate entire form
  const isValid = await form.trigger(undefined, { shouldFocus: true });
  if (!isValid) return;
  
  // Disable form during submission
  disableForm();
  
  // Submit all checkout data
  const response = await fetch(cartState.data?.checkoutApi, {
    method: 'POST',
    body: JSON.stringify({
      cart_id: cartId,
      ...state.checkoutData
    })
  });
  
  // Handle response...
};
```

**Sources:** [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:247-274](), [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:277-325]()

### Reducer Actions

| Action Type | Payload | Description |
|------------|---------|-------------|
| `SET_PLACING_ORDER` | `boolean` | Updates placing order loading state |
| `SET_ORDER_PLACED` | `{ orderId: string }` | Marks order as placed with ID |
| `SET_CHECKOUT_DATA` | `CheckoutData` | Replaces entire checkout data |
| `UPDATE_CHECKOUT_DATA` | `Partial<CheckoutData>` | Merges partial checkout data |
| `CLEAR_CHECKOUT_DATA` | none | Clears all checkout data |
| `REGISTER_PAYMENT_COMPONENT` | `{ code, component }` | Registers payment UI component |

**Sources:** [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:61-71](), [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:85-114]()

### Integration with CartContext

`CheckoutContext` depends on `CartContext` for payment and shipping method lists:

```typescript
const getPaymentMethods = useCallback((): PaymentMethod[] => {
  return (cartState.data?.availablePaymentMethods || []).map(method => ({
    code: method.code,
    name: method.name
  }));
}, [cartState.data?.availablePaymentMethods]);

const getShippingMethods = useCallback(async (params?: ShippingAddressParams) => {
  if (params) {
    // Dynamically fetch based on address
    await cartDispatch.fetchAvailableShippingMethods(params);
  }
  return cartState.data?.availableShippingMethods || [];
}, [cartDispatch, cartState.data?.availableShippingMethods]);
```

**Sources:** [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:201-238]()

### Usage Example

```typescript
// Access checkout state
const { orderPlaced, orderId, loading, checkoutData, form } = useCheckout();

// Access checkout operations
const { 
  checkout, 
  updateCheckoutData, 
  registerPaymentComponent 
} = useCheckoutDispatch();

// Update checkout data as user fills form
updateCheckoutData({ 
  shippingAddress: addressData,
  shippingMethod: 'standard_shipping'
});

// Submit checkout
await checkout();

// Register custom payment component
registerPaymentComponent('custom_payment', {
  nameRenderer: ({ isSelected }) => <div>Custom Payment</div>,
  formRenderer: ({ isSelected }) => <CustomPaymentForm />,
  checkoutButtonRenderer: ({ isSelected }) => <CustomCheckoutButton />
});
```

**Sources:** [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:399-415](), [packages/evershop/src/modules/paypal/pages/frontStore/checkout/Paypal.tsx:79-192]()

## Provider Hierarchy and Initialization

### Base Component Structure

The `Base.tsx` component establishes the provider hierarchy for the entire storefront:

```mermaid
graph TB
    subgraph "Base.tsx Component Tree"
        Base["Base Component"]
        CustomerProv["<CustomerProvider<br/>initialCustomer={customer}<br/>loginAPI={loginApi}<br/>logoutAPI={logoutApi}<br/>registerAPI={registerApi}>"]
        CartProv["<CartProvider<br/>cart={myCart}<br/>query={query + fragments}<br/>addMineCartItemApi={addMineCartItemApi}>"]
        LoadingBar["<LoadingBar />"]
        Header["<Header />"]
        Content["<main className='content'>"]
        ContentArea["<Area id='content' noOuter />"]
        Footer["<Footer />"]
    end
    
    subgraph "GraphQL Query"
        Query["Base.query"]
        MyCartQuery["myCart { ... }"]
        CustomerQuery["customer: currentCustomer { ... }"]
        ThemeConfig["themeConfig { ... }"]
        APIUrls["API URL resolvers"]
    end
    
    Base --> CustomerProv
    CustomerProv --> CartProv
    CartProv --> LoadingBar
    CartProv --> Header
    CartProv --> Content
    Content --> ContentArea
    CartProv --> Footer
    
    Query --> MyCartQuery
    Query --> CustomerQuery
    Query --> ThemeConfig
    Query --> APIUrls
    
    MyCartQuery --> CartProv
    CustomerQuery --> CustomerProv
    APIUrls --> CustomerProv
```

**Sources:** [packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx:26-56](), [packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx:63-161]()

### GraphQL Data Flow

The `Base` component's GraphQL query provides initial data for both contexts:

| Query Field | Type | Used By | Description |
|------------|------|---------|-------------|
| `myCart` | `Cart` | `CartProvider` | Current cart data with items, totals, API endpoints |
| `customer: currentCustomer` | `Customer` | `CustomerProvider` | Authenticated customer or null for guests |
| `themeConfig` | `ThemeConfig` | `Base` | Theme configuration (copyRight, etc.) |
| `addMineCartItemApi` | `string` | `CartProvider` | API endpoint to add items to customer's cart |
| `loginApi` | `string` | `CustomerProvider` | Login endpoint |
| `logoutApi` | `string` | `CustomerProvider` | Logout endpoint |
| `registerApi` | `string` | `CustomerProvider` | Registration endpoint |

**Sources:** [packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx:63-161]()

### Fragments and Reusability

The query defines reusable fragments for `ShoppingCart` and `ShoppingCartItem` interfaces:

```typescript
export const fragments = `
  fragment ShoppingCart on ShoppingCart {
    uuid
    currency
    customerId
    // ... all cart fields
  }
  
  fragment ShoppingCartItem on ShoppingCartItem {
    uuid
    productId
    productSku
    // ... all item fields
  }
`;
```

These fragments are used by both `Cart` and `Order` types since they implement the same interfaces:

**Sources:** [packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx:163-347](), [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.graphql:1-38](), [packages/evershop/src/modules/oms/graphql/types/Order/Order.graphql:1-49]()

### Checkout Page Provider Addition

On the checkout page, `CheckoutProvider` wraps the checkout form:

```mermaid
graph TB
    subgraph "Checkout Page Structure"
        CheckoutPage["CheckoutPage Component"]
        RHForm["useForm()<br/>react-hook-form"]
        CheckoutProv["<CheckoutProvider<br/>form={form}<br/>placeOrderApi={placeOrderApi}<br/>checkoutSuccessUrl={checkoutSuccessUrl}<br/>allowGuestCheckout={true}>"]
        FormComponent["<Form form={form}>"]
        ContactInfo["<ContactInformation />"]
        Shipment["<Shipment />"]
        Payment["<Payment />"]
        CheckoutButton["<CheckoutButton />"]
        CartSummary["<CartItems /><br/><CartTotalSummary />"]
    end
    
    CheckoutPage --> RHForm
    CheckoutPage --> CheckoutProv
    CheckoutProv --> FormComponent
    FormComponent --> ContactInfo
    FormComponent --> Shipment
    FormComponent --> Payment
    FormComponent --> CheckoutButton
    CheckoutProv --> CartSummary
```

**Sources:** [packages/evershop/src/modules/checkout/pages/frontStore/checkout/Checkout.tsx:23-69]()

### Provider Props and Configuration

Each provider accepts configuration and initial data:

**CustomerProvider Props:**
- `initialCustomer?: Customer` - Pre-loaded customer data
- `loginAPI: string` - Login endpoint URL
- `logoutAPI: string` - Logout endpoint URL
- `registerAPI: string` - Registration endpoint URL

**CartProvider Props:**
- `cart?: CartData` - Pre-loaded cart data
- `query: string` - GraphQL query for fetching cart
- `addMineCartItemApi: string` - Fallback add item endpoint for guests

**CheckoutProvider Props:**
- `form: UseFormReturn<any>` - react-hook-form instance
- `enableForm: () => void` - Function to enable form inputs
- `disableForm: () => void` - Function to disable form inputs
- `placeOrderApi: string` - Legacy order placement endpoint
- `checkoutSuccessUrl: string` - Success redirect URL
- `allowGuestCheckout?: boolean` - Whether guests can checkout (default: false)

**Sources:** [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx:285-291](), [packages/evershop/src/components/frontStore/cart/CartContext.tsx:405-410](), [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:154-162]()

## Usage Patterns

### Login Flow with Multiple Contexts

A complete login operation demonstrates interaction between contexts:

```mermaid
sequenceDiagram
    participant LoginForm
    participant CustomerDispatch
    participant LoginAPI
    participant AppDispatch
    participant BaseQuery
    participant CustomerProvider
    participant CartProvider
    
    LoginForm->>CustomerDispatch: login(email, password, redirectUrl)
    CustomerDispatch->>LoginAPI: POST /api/customer/login
    LoginAPI-->>CustomerDispatch: { success: true }
    CustomerDispatch->>AppDispatch: fetchPageData(currentUrl + '?ajax=true')
    AppDispatch->>BaseQuery: Execute Base.query
    BaseQuery-->>AppDispatch: { customer, myCart }
    AppDispatch->>CustomerProvider: Update via useEffect
    CustomerProvider->>CustomerProvider: SET_CUSTOMER(customer)
    AppDispatch->>CartProvider: Update via useEffect
    CartProvider->>CartProvider: SET_CART(myCart)
    CustomerDispatch->>LoginForm: Redirect to redirectUrl
```

**Sources:** [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx:342-380](), [packages/evershop/src/components/frontStore/customer/LoginForm.tsx:54-70]()

### Checkout Form Integration

The checkout form uses `react-hook-form` integrated with CheckoutContext:

```typescript
// Checkout page creates form instance
const form = useForm({
  disabled: disabled,
  mode: 'onBlur',
  reValidateMode: 'onBlur',
  defaultValues: {}
});

// Pass to CheckoutProvider
<CheckoutProvider form={form} ...>
  <Form form={form} submitBtn={false}>
    {/* Checkout steps */}
  </Form>
</CheckoutProvider>

// Checkout components access form
const { form } = useCheckout();
const { register, setValue, watch } = form;

// Update checkout data as form changes
const billingAddress = watch('billingAddress');
useEffect(() => {
  updateCheckoutData({ billingAddress });
}, [billingAddress]);
```

**Sources:** [packages/evershop/src/modules/checkout/pages/frontStore/checkout/Checkout.tsx:28-43](), [packages/evershop/src/components/frontStore/checkout/payment/BillingAddress.tsx:26-66]()

### Cart Item Operations with Loading States

Components can display granular loading indicators:

```typescript
const CartItemComponent = ({ item }) => {
  const { loadingStates } = useCartState();
  const { updateItem, removeItem } = useCartDispatch();
  
  const isUpdating = loadingStates.updatingItem === item.cartItemId;
  const isRemoving = loadingStates.removingItem === item.cartItemId;
  
  return (
    <div>
      <button 
        onClick={() => updateItem(item.cartItemId, { qty: item.qty + 1, action: 'increase' })}
        disabled={isUpdating || isRemoving}
      >
        {isUpdating ? 'Updating...' : '+'}
      </button>
      
      <button
        onClick={() => removeItem(item.cartItemId)}
        disabled={isRemoving || isUpdating}
      >
        {isRemoving ? 'Removing...' : 'Remove'}
      </button>
    </div>
  );
};
```

**Sources:** [packages/evershop/src/components/frontStore/cart/CartContext.tsx:635-683](), [packages/evershop/src/components/frontStore/cart/CartContext.tsx:685-738]()

### Address Form with Nested Field Names

The address form component supports field name prefixes for nested form structures:

```typescript
// Checkout billing address uses prefix
<CustomerAddressForm
  areaId="checkoutBillingAddressForm"
  fieldNamePrefix="billingAddress"
  address={undefined}
/>

// Generates field names like:
// billingAddress.full_name
// billingAddress.address_1
// billingAddress.country
```

**Sources:** [packages/evershop/src/components/frontStore/customer/address/addressForm/Index.tsx:26-49](), [packages/evershop/src/components/frontStore/customer/address/addressForm/AddressForm.tsx:32-34]()

### Payment Component Registration Pattern

Payment extensions register UI components during component mount:

```typescript
// In PayPal payment extension component
export default function PaypalMethod({ createOrderAPI, setting }) {
  const { registerPaymentComponent } = useCheckoutDispatch();
  
  useEffect(() => {
    registerPaymentComponent('paypal', {
      nameRenderer: ({ isSelected }) => (
        <div className="flex items-center justify-between">
          <span>{setting.paypalDisplayName}</span>
          <PaypalLogo />
        </div>
      ),
      formRenderer: ({ isSelected }) => (
        <div>You will be redirected to PayPal for payment processing.</div>
      ),
      checkoutButtonRenderer: ({ isSelected }) => {
        const { checkout } = useCheckoutDispatch();
        return (
          <button onClick={() => checkout()}>
            Pay with PayPal
          </button>
        );
      }
    });
  }, [registerPaymentComponent]);
  
  return null;
}
```

**Sources:** [packages/evershop/src/modules/paypal/pages/frontStore/checkout/Paypal.tsx:79-192]()

### Sync Status Tracking

Components can track specific cart sync operations:

```typescript
const { syncStatus } = useCartState();

useEffect(() => {
  if (syncStatus.synced && syncStatus.trigger === 'applyCoupon') {
    // Show success message after coupon applied
    toast.success('Coupon applied successfully');
  }
}, [syncStatus]);
```

**Sources:** [packages/evershop/src/components/frontStore/cart/CartContext.tsx:275-279](), [packages/evershop/src/components/frontStore/cart/CartContext.tsx:516-547]()

## Integration with Components

### Component Access Patterns

Components access context data through dedicated hooks:

| Hook | Returns | Usage |
|------|---------|-------|
| `useCustomer()` | `CustomerContextValue` | Access customer state (read-only) |
| `useCustomerDispatch()` | `CustomerDispatchContextValue` | Access customer actions |
| `useCartState()` | `CartState` | Access cart state (read-only) |
| `useCartDispatch()` | `CartDispatch` | Access cart operations |
| `useCheckout()` | `CheckoutContextValue` | Access checkout state and form |
| `useCheckoutDispatch()` | `CheckoutDispatchContextValue` | Access checkout operations |

**Sources:** [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx:612-628](), [packages/evershop/src/components/frontStore/cart/CartContext.tsx:1161-1180](), [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx:399-415]()

### Error Handling Pattern

All contexts follow a consistent error handling pattern with try-catch and error state:

```typescript
// Example from CartContext.addItem
try {
  dispatch({ type: 'SET_SPECIFIC_LOADING', payload: { operation: 'addingItem', loading: true } });
  
  const response = await retry(() => fetch(state.data!.addItemApi, { ... }));
  const json = await response.json();
  
  if (!response.ok) {
    throw new Error(json.error?.message || 'Failed to add item.');
  }
  
  await syncCartWithServer(CartSyncTrigger.ADD_ITEM);
} catch (error) {
  dispatch({
    type: 'SET_ERROR',
    payload: error instanceof Error ? error.message : 'Failed to add item'
  });
  throw error; // Re-throw for component to handle
} finally {
  dispatch({ type: 'SET_SPECIFIC_LOADING', payload: { operation: 'addingItem', loading: false } });
}
```

**Sources:** [packages/evershop/src/components/frontStore/cart/CartContext.tsx:589-633]()

### Component Examples Using Contexts

**Login Form:**
```typescript
const { login } = useCustomerDispatch();

const onSubmit = async (data) => {
  try {
    await login({ email: data.email, password: data.password }, redirectUrl);
  } catch (error) {
    onError?.(error);
  }
};
```

**Registration Form:**
```typescript
const { register } = useCustomerDispatch();

const onSubmit = async (data) => {
  await register(
    { full_name: data.full_name, email: data.email, password: data.password },
    true, // loginIfSuccess
    redirectUrl
  );
};
```

**Billing Address Selection:**
```typescript
const { form, checkoutData } = useCheckout();
const { updateCheckoutData } = useCheckoutDispatch();

const handleAddressChange = (useSameAddress: boolean) => {
  if (useSameAddress) {
    updateCheckoutData({ billingAddress: checkoutData.shippingAddress });
  } else {
    updateCheckoutData({ billingAddress: undefined });
  }
};
```

**Sources:** [packages/evershop/src/components/frontStore/customer/LoginForm.tsx:30-125](), [packages/evershop/src/components/frontStore/customer/RegistrationForm.tsx:15-116](), [packages/evershop/src/components/frontStore/checkout/payment/BillingAddress.tsx:15-187]()

---

# Page: Component System and Areas

# Component System and Areas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/evershop/src/components/common/Editor.scss](packages/evershop/src/components/common/Editor.scss)
- [packages/evershop/src/lib/webpack/dev/createConfigClient.js](packages/evershop/src/lib/webpack/dev/createConfigClient.js)
- [packages/evershop/src/lib/webpack/loaders/AreaLoader.js](packages/evershop/src/lib/webpack/loaders/AreaLoader.js)
- [packages/evershop/src/lib/webpack/plugins/Tailwindcss.ts](packages/evershop/src/lib/webpack/plugins/Tailwindcss.ts)
- [packages/evershop/src/lib/webpack/prod/createConfigClient.js](packages/evershop/src/lib/webpack/prod/createConfigClient.js)
- [packages/evershop/src/modules/auth/pages/admin/adminLogin/LoginForm.scss](packages/evershop/src/modules/auth/pages/admin/adminLogin/LoginForm.scss)
- [packages/evershop/src/modules/base/pages/admin/all/global.scss](packages/evershop/src/modules/base/pages/admin/all/global.scss)
- [packages/evershop/src/modules/base/pages/frontStore/all/global.scss](packages/evershop/src/modules/base/pages/frontStore/all/global.scss)
- [packages/evershop/src/modules/cms/services/tailwind.frontStore.config.js](packages/evershop/src/modules/cms/services/tailwind.frontStore.config.js)

</details>



## Purpose and Scope

This document describes Evershop's Area-based component system, which enables dynamic loading and placement of React components across different routes. The Area system allows components and widgets to self-register for specific page locations (areas) with defined sort orders, enabling flexible composition of UI without hard-coded dependencies.

For information about the React Context system used for state management, see [React Context System](#7.1). For details about admin UI components specifically, see [Admin UI Components](#7.3). For widget registration and management, see [Widget Management](#4.4.1).

---

## Area System Overview

The Area system is a dynamic component loading mechanism that:

1. Allows components to declare their placement location (`areaId`) and render order (`sortOrder`)
2. Automatically discovers and registers components during the webpack build process
3. Loads components on a per-route basis, ensuring only relevant components are bundled
4. Supports both static components and dynamic widget instances
5. Maintains separation between admin and frontStore contexts

**Diagram: Area System Architecture**

```mermaid
graph TB
    subgraph "Component Definition"
        COMP["React Component<br/>ProductView.jsx"]
        LAYOUT["layout export<br/>{areaId, sortOrder}"]
    end
    
    subgraph "Build Time"
        LOADER["AreaLoader<br/>Webpack Loader"]
        SCANNER["Component Scanner<br/>getAllRouteComponents()"]
        KEYGEN["generateComponentKey()"]
    end
    
    subgraph "Generated Output"
        IMPORTS["Component Imports<br/>import C1 from 'url'"]
        MAPPING["components Object<br/>{routeId: {areaId: {...}}}"]
    end
    
    subgraph "Runtime"
        AREA["Area Component<br/>Area.defaultProps.components"]
        RENDER["Sorted Component<br/>Rendering"]
    end
    
    COMP --> LAYOUT
    LAYOUT --> SCANNER
    SCANNER --> LOADER
    LOADER --> KEYGEN
    KEYGEN --> IMPORTS
    KEYGEN --> MAPPING
    IMPORTS --> AREA
    MAPPING --> AREA
    AREA --> RENDER
```

Sources: [packages/evershop/src/lib/webpack/loaders/AreaLoader.js:1-117]()

---

## Component Registration Pattern

Components register themselves to areas by exporting a `layout` constant with two properties:

| Property | Type | Description |
|----------|------|-------------|
| `areaId` | string | Unique identifier for the area/placement location |
| `sortOrder` | number | Determines render order (lower numbers render first) |

**Example Component Registration:**

```javascript
export const layout = {
  areaId: 'content',
  sortOrder: 10
};
```

The `layout` export is parsed by the AreaLoader using a regex pattern that matches the specific format:

```javascript
const layoutRegex = /export\s+const\s+layout\s*=\s*{\s*areaId\s*:\s*['"]([^'"]+)['"],\s*sortOrder\s*:\s*(\d+)\s*,*\s*}/;
```

**Diagram: Component Registration Flow**

```mermaid
graph LR
    subgraph "Component File"
        EXPORT["export const layout = {<br/>areaId: 'content',<br/>sortOrder: 10<br/>}"]
        COMPONENT["export default function MyComponent()"]
    end
    
    subgraph "AreaLoader Processing"
        REGEX["Layout Regex Match"]
        PARSE["JSON5 Parse"]
        VALIDATE["Extract areaId & sortOrder"]
    end
    
    subgraph "Registration Result"
        ID["Component ID Generation"]
        IMPORT["Import Statement Created"]
        AREA_MAP["Area Mapping Entry:<br/>areas[areaId][id] = {<br/>  id, sortOrder,<br/>  component: {default: id}<br/>}"]
    end
    
    EXPORT --> REGEX
    REGEX --> PARSE
    PARSE --> VALIDATE
    VALIDATE --> ID
    ID --> IMPORT
    ID --> AREA_MAP
```

Sources: [packages/evershop/src/lib/webpack/loaders/AreaLoader.js:18-53]()

---

## AreaLoader Webpack Loader

The `AreaLoader` is a custom webpack loader that processes component files at build time to generate a mapping of areas to components for each route.

### Build Process Steps

**Diagram: AreaLoader Build Pipeline**

```mermaid
graph TB
    subgraph "Input"
        INDEX["Index.js<br/>Entry Point"]
        ROUTES["getRoutes()"]
        COMPS["getAllRouteComponents()"]
        WIDGETS["getEnabledWidgets()"]
    end
    
    subgraph "Processing"
        ITERATE["Iterate Each Route"]
        BUILD["buildComponentsPerRoute()"]
        WIDGET_BUILD["buildWidgetComponentsPerRoute()"]
        MERGE["Merge Components + Widgets"]
    end
    
    subgraph "Output"
        IMPORTS_MAP["Imports Map<br/>{id, url}"]
        COMPONENTS_OBJ["components = {<br/>  routeId: {<br/>    areaId: {...},<br/>    '*': {...}<br/>  }<br/>}"]
        ASSIGN["Area.defaultProps.components<br/>= components[routeId]"]
    end
    
    INDEX --> ROUTES
    ROUTES --> ITERATE
    COMPS --> BUILD
    BUILD --> MERGE
    WIDGETS --> WIDGET_BUILD
    WIDGET_BUILD --> MERGE
    MERGE --> IMPORTS_MAP
    MERGE --> COMPONENTS_OBJ
    IMPORTS_MAP --> ASSIGN
    COMPONENTS_OBJ --> ASSIGN
```

Sources: [packages/evershop/src/lib/webpack/loaders/AreaLoader.js:84-116]()

### Component Processing

The `buildComponentsPerRoute` function performs the following operations:

1. **File Reading**: Reads each component file and searches for the `layout` export using regex
2. **Layout Parsing**: Extracts `areaId` and `sortOrder` using JSON5 parser for flexibility
3. **Key Generation**: Creates unique component IDs using `generateComponentKey()`
4. **Import Management**: Maintains a `Map` with `{id, url}` keys to prevent duplicate imports
5. **Area Mapping**: Organizes components by `areaId` with their metadata

**Component Structure:**

```javascript
areas[layout.areaId][id] = {
  id: generatedId,
  sortOrder: layout.sortOrder,
  component: {
    default: `---${id}---`  // Placeholder replaced during stringification
  }
};
```

The triple-dash markers (`---id---`) are replaced during the `inspect()` output processing to convert the string back to actual code references.

Sources: [packages/evershop/src/lib/webpack/loaders/AreaLoader.js:11-54]()

### Widget Processing

Widgets are processed separately and added to a special `*` area for each route:

```javascript
const buildWidgetComponentsPerRoute = (route, widgets, imports) => {
  const components = {};
  widgets.forEach((widget) => {
    const componentPath = route.isAdmin
      ? widget.settingComponent
      : widget.component;
    // ... import generation and registration
  });
  return components;
};
```

The widget components are then merged with route components:

```javascript
Object.assign(allRootComponents[routeId], { '*': widgetComponents });
```

Sources: [packages/evershop/src/lib/webpack/loaders/AreaLoader.js:56-82](), [packages/evershop/src/lib/webpack/loaders/AreaLoader.js:92-103]()

---

## Webpack Configuration Integration

The AreaLoader is integrated into the webpack configuration for both development and production builds.

### Development Configuration

In development mode, the AreaLoader is applied to the client entry point:

```javascript
loaders.unshift({
  test: /common[\\/]react[\\/]client[\\/]Index\.js$/i,
  use: [
    {
      loader: path.resolve(CONSTANTS.LIBPATH, 'webpack/loaders/AreaLoader.js')
    }
  ]
});
```

**Entry Point Configuration:**

```javascript
config.entry = () => {
  const entry = [
    path.resolve(
      CONSTANTS.MODULESPATH,
      '../components/common/react/client/Index.js'
    ),
    `webpack-hot-middleware/client?path=/eHot&reload=true&overlay=true`
  ];
  return entry;
};
```

Sources: [packages/evershop/src/lib/webpack/dev/createConfigClient.js:20-28](), [packages/evershop/src/lib/webpack/dev/createConfigClient.js:148-158]()

### Production Configuration

In production, the build process creates separate entry points for each route but still uses the AreaLoader pattern through the generated entry files.

**Route-Specific Entry Points:**

```javascript
routes.forEach((route) => {
  if (!isBuildRequired(route)) {
    return;
  }
  const subPath = getRouteBuildSubPath(route);
  entry[subPath] = [
    path.resolve(CONSTANTS.BUILDPATH, subPath, 'client', 'entry.js')
  ];
});
```

Sources: [packages/evershop/src/lib/webpack/prod/createConfigClient.js:17-25]()

---

## Code Splitting and Chunk Strategy

The webpack configuration splits code into context-specific chunks to optimize loading:

**Diagram: Chunk Organization**

```mermaid
graph TB
    subgraph "Admin Routes"
        A_VENDOR["admin-vendor<br/>Third-party Libraries"]
        A_COMMON["common<br/>Shared Components"]
        A_COMP["admin-components<br/>Admin-specific"]
        A_ROUTE["Route Chunk<br/>Page Components"]
    end
    
    subgraph "FrontStore Routes"
        F_VENDOR["frontstore-vendor<br/>Third-party Libraries"]
        F_COMMON["common<br/>Shared Components"]
        F_COMP["frontstore-components<br/>Store-specific"]
        F_ROUTE["Route Chunk<br/>Page Components"]
    end
    
    A_VENDOR --> A_COMMON
    A_COMMON --> A_COMP
    A_COMP --> A_ROUTE
    
    F_VENDOR --> F_COMMON
    F_COMMON --> F_COMP
    F_COMP --> F_ROUTE
```

### Chunk Definition Table

| Chunk Name | Priority | Test Pattern | Purpose |
|------------|----------|--------------|---------|
| `admin-vendor` | 20 | node_modules (admin routes only) | Third-party dependencies for admin |
| `frontstore-vendor` | 20 | node_modules (frontStore routes only) | Third-party dependencies for storefront |
| `common` | 15 | `@components/common/` | Shared components across all routes |
| `admin-components` | 10 | `@components/admin/` | Admin-specific components |
| `frontstore-components` | 10 | `@components/frontStore/` | Storefront-specific components |

**Vendor Chunk Exclusions:**

Both vendor chunks exclude:
- `@evershop/evershop` core package (included in route-specific chunks)
- Extension packages (may be in node_modules but need to be watched for changes)
- CSS assets (`css/mini-extract` modules)

Sources: [packages/evershop/src/lib/webpack/prod/createConfigClient.js:109-247]()

---

## Runtime Area Component Behavior

At runtime, the `Area` component receives the pre-computed component mapping through `defaultProps`:

```javascript
Area.defaultProps.components = components[window.eContext.config.pageMeta.route.id];
```

The `Area` component:

1. **Receives** an `areaId` prop indicating which area to render
2. **Looks up** the components registered for that `areaId` in the current route
3. **Sorts** components by their `sortOrder` value
4. **Renders** each component in order, passing through any additional props

**Diagram: Runtime Component Resolution**

```mermaid
graph LR
    subgraph "Page Load"
        ROUTE["window.eContext.config<br/>.pageMeta.route.id"]
        LOOKUP["components[routeId]"]
    end
    
    subgraph "Area Component"
        AREAID["Area areaId='content'"]
        FILTER["Filter components<br/>for 'content'"]
        SORT["Sort by sortOrder"]
    end
    
    subgraph "Rendering"
        LOOP["Map over components"]
        RENDER["Render each component"]
        OUTPUT["DOM Output"]
    end
    
    ROUTE --> LOOKUP
    LOOKUP --> AREAID
    AREAID --> FILTER
    FILTER --> SORT
    SORT --> LOOP
    LOOP --> RENDER
    RENDER --> OUTPUT
```

Sources: [packages/evershop/src/lib/webpack/loaders/AreaLoader.js:113]()

---

## Admin vs FrontStore Separation

The Area system maintains strict separation between admin and frontStore contexts at multiple levels:

### Component Path Separation

| Context | Component Path Pattern | Widget Component Path |
|---------|------------------------|---------------------|
| Admin | `@components/admin/*` | `widget.settingComponent` |
| FrontStore | `@components/frontStore/*` | `widget.component` |

### Widget Component Selection

```javascript
const componentPath = route.isAdmin
  ? widget.settingComponent
  : widget.component;
```

This ensures widgets render their configuration UI in admin context and their display UI in frontStore context.

Sources: [packages/evershop/src/lib/webpack/loaders/AreaLoader.js:59-61]()

### Chunk Loading Strategy

The HTML webpack plugin filters chunks based on route type:

```javascript
const filteredJsFiles = jsFiles.filter((file) => {
  if (route.isAdmin) {
    // For admin routes, exclude frontstore-vendor
    return !file.includes('/frontstore-vendor/');
  } else {
    // For frontStore routes, exclude admin-vendor
    return !file.includes('/admin-vendor/');
  }
});
```

This prevents loading unnecessary code for the wrong context.

Sources: [packages/evershop/src/lib/webpack/prod/createConfigClient.js:33-41]()

---

## Tailwind CSS Processing

The Area system integrates with Tailwind CSS processing to scope styles to their respective contexts.

**Diagram: CSS Scoping Strategy**

```mermaid
graph TB
    subgraph "Global SCSS Files"
        ADMIN_SCSS["admin/all/global.scss<br/>@tailwind directives"]
        FRONT_SCSS["frontStore/all/global.scss<br/>@tailwind directives"]
    end
    
    subgraph "PostCSS Processing"
        ADMIN_TW["Tailwind Config<br/>Admin"]
        FRONT_TW["Tailwind Config<br/>FrontStore"]
        PREFIX["postcss-prefix-selector<br/>.admin or .frontStore"]
    end
    
    subgraph "Output"
        ADMIN_CSS[".admin .button { ... }"]
        FRONT_CSS[".frontStore .button { ... }"]
    end
    
    ADMIN_SCSS --> ADMIN_TW
    ADMIN_TW --> PREFIX
    PREFIX --> ADMIN_CSS
    
    FRONT_SCSS --> FRONT_TW
    FRONT_TW --> PREFIX
    PREFIX --> FRONT_CSS
```

### CSS Prefix Transform

Both admin and frontStore stylesheets are prefixed with their context class to prevent style collisions:

```javascript
transform: function (prefix, selector, prefixedSelector) {
  // Don't prefix :root, html, body, or * selectors
  if (
    selector === ':root' ||
    selector === 'html' ||
    selector === 'body' ||
    selector === '*'
  ) {
    return selector;
  }
  // Don't prefix selectors that already contain the prefix
  if (selector.includes(prefix)) {
    return selector;
  }
  return prefixedSelector;
}
```

This ensures:
- Body element gets the context class (`body.admin` or `body.frontStore`)
- All descendant selectors automatically inherit the scoping
- Global selectors like `:root` remain unprefixed

Sources: [packages/evershop/src/lib/webpack/dev/createConfigClient.js:46-124](), [packages/evershop/src/modules/base/pages/admin/all/global.scss:1-4](), [packages/evershop/src/modules/base/pages/frontStore/all/global.scss:1-3]()

---

## Performance Optimizations

### Snapshot Management for Hot Reloading

The development configuration excludes core packages and extensions from webpack's managed paths to ensure they are watched for changes:

```javascript
const managedPathsPattern = nodeModuleExtensions
  ? `^(.+?[\\\\/]node_modules[\\\\/](?!(@evershop[\\\\/]evershop|${nodeModuleExtensions}))(@.+?[\\\\/])?.+?)[\\\\/]`
  : `^(.+?[\\\\/]node_modules[\\\\/](?!(@evershop[\\\\/]evershop))(@.+?[\\\\/])?.+?)[\\\\/]`;

config.snapshot = {
  managedPaths: [new RegExp(managedPathsPattern)]
};
```

This allows hot module replacement to work correctly for:
- `@evershop/evershop` core package
- Extension packages installed in `node_modules`

Sources: [packages/evershop/src/lib/webpack/dev/createConfigClient.js:171-189]()

### Import Deduplication

The AreaLoader maintains a Map with `{id, url}` keys to prevent duplicate imports:

```javascript
const imports = new Map();

// Check if this import already exists by url
const keys = Array.from(imports.keys());
const exists = keys.find((key) => key.url === url);
if (!exists) {
  imports.set({ id, url }, `import ${id} from '${url}';`);
}
```

This ensures each component file is only imported once, even if it appears in multiple areas or routes.

Sources: [packages/evershop/src/lib/webpack/loaders/AreaLoader.js:90](), [packages/evershop/src/lib/webpack/loaders/AreaLoader.js:31-37](), [packages/evershop/src/lib/webpack/loaders/AreaLoader.js:63-72]()

### Tailwind JIT Optimization

The Tailwind plugin only processes CSS for route-specific chunks to minimize processing overhead:

```javascript
const routeJSContent = this.getRouteJSContent(assets, this.route);
const routeCSSAssets = this.getRouteCSSAssets(assets, this.route);

for (const cssAsset of routeCSSAssets) {
  processingPromises.push(
    this.processCSSWithTailwind(
      cssAsset,
      routeJSContent,
      this.route,
      assets
    )
  );
}
```

The Tailwind configuration receives the actual JavaScript content to enable JIT (Just-In-Time) compilation:

```javascript
Object.assign(tailwindConfig, {
  content: [{ raw: jsContent, extension: 'js' }]
});
```

This ensures only the CSS classes actually used in the route's JavaScript are generated.

Sources: [packages/evershop/src/lib/webpack/plugins/Tailwindcss.ts:44-61](), [packages/evershop/src/lib/webpack/plugins/Tailwindcss.ts:116-118]()

---

## Extension Points

The Area system provides several extension points for modules and extensions:

### 1. Component Registration

Any module or extension can add components to areas by:
- Creating a React component with the `layout` export
- Placing it in a location that matches the component scanning patterns
- Following the naming conventions for admin vs frontStore

### 2. Widget Integration

Widgets automatically integrate with the Area system through the special `*` area:

```javascript
Object.assign(allRootComponents[routeId], { '*': widgetComponents });
```

This allows CMS widgets to be placed dynamically without modifying component registration.

### 3. Custom Area Definitions

Modules can define their own area IDs, creating new placement locations for components. Common area IDs include:

- `content` - Main content area
- `header` - Header region
- `footer` - Footer region
- `sidebar` - Sidebar regions
- `admin-navigation` - Admin menu items

Sources: [packages/evershop/src/lib/webpack/loaders/AreaLoader.js:102]()

---

# Page: Admin UI Components

# Admin UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/evershop/src/modules/catalog/api/addProductToCategory/[context]bodyParser[auth].js](packages/evershop/src/modules/catalog/api/addProductToCategory/[context]bodyParser[auth].js)
- [packages/evershop/src/modules/catalog/api/addProductToCategory/addProducts.js](packages/evershop/src/modules/catalog/api/addProductToCategory/addProducts.js)
- [packages/evershop/src/modules/catalog/api/addProductToCategory/payloadSchema.json](packages/evershop/src/modules/catalog/api/addProductToCategory/payloadSchema.json)
- [packages/evershop/src/modules/catalog/api/addProductToCategory/route.json](packages/evershop/src/modules/catalog/api/addProductToCategory/route.json)
- [packages/evershop/src/modules/catalog/api/addProductToCollection/addProducts.js](packages/evershop/src/modules/catalog/api/addProductToCollection/addProducts.js)
- [packages/evershop/src/modules/catalog/api/removeProductFromCategory/[context]bodyParser[auth].js](packages/evershop/src/modules/catalog/api/removeProductFromCategory/[context]bodyParser[auth].js)
- [packages/evershop/src/modules/catalog/api/removeProductFromCategory/removeProducts.js](packages/evershop/src/modules/catalog/api/removeProductFromCategory/removeProducts.js)
- [packages/evershop/src/modules/catalog/api/removeProductFromCategory/route.json](packages/evershop/src/modules/catalog/api/removeProductFromCategory/route.json)
- [packages/evershop/src/modules/catalog/api/removeProductFromCollection/removeProducts.js](packages/evershop/src/modules/catalog/api/removeProductFromCollection/removeProducts.js)
- [packages/evershop/src/modules/catalog/graphql/types/Attribute/Attribute.admin.graphql](packages/evershop/src/modules/catalog/graphql/types/Attribute/Attribute.admin.graphql)
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.graphql](packages/evershop/src/modules/catalog/graphql/types/Category/Category.graphql)
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js](packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js)
- [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.graphql](packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.graphql)
- [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.resolvers.js](packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.resolvers.js)
- [packages/evershop/src/modules/catalog/pages/admin/collectionGrid/Grid.jsx](packages/evershop/src/modules/catalog/pages/admin/collectionGrid/Grid.jsx)
- [packages/evershop/src/modules/customer/graphql/types/Customer/Customer.admin.resolvers.js](packages/evershop/src/modules/customer/graphql/types/Customer/Customer.admin.resolvers.js)
- [packages/evershop/src/modules/graphql/services/graphqlMiddleware.js](packages/evershop/src/modules/graphql/services/graphqlMiddleware.js)
- [packages/evershop/src/modules/oms/api/cancelOrder/[context]borderParser[auth].js](packages/evershop/src/modules/oms/api/cancelOrder/[context]borderParser[auth].js)
- [packages/evershop/src/modules/oms/api/cancelOrder/cancelOrder.js](packages/evershop/src/modules/oms/api/cancelOrder/cancelOrder.js)
- [packages/evershop/src/modules/oms/api/cancelOrder/payloadSchema.json](packages/evershop/src/modules/oms/api/cancelOrder/payloadSchema.json)
- [packages/evershop/src/modules/oms/api/cancelOrder/route.json](packages/evershop/src/modules/oms/api/cancelOrder/route.json)
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.graphql](packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.graphql)
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js](packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js)
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js](packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js)
- [packages/evershop/src/modules/oms/graphql/types/Status/Status.graphql](packages/evershop/src/modules/oms/graphql/types/Status/Status.graphql)
- [packages/evershop/src/modules/oms/graphql/types/Status/Status.resolvers.js](packages/evershop/src/modules/oms/graphql/types/Status/Status.resolvers.js)
- [packages/evershop/src/modules/oms/migration/Version-1.0.1.js](packages/evershop/src/modules/oms/migration/Version-1.0.1.js)
- [packages/evershop/src/modules/oms/pages/admin/orderEdit/Activities.jsx](packages/evershop/src/modules/oms/pages/admin/orderEdit/Activities.jsx)
- [packages/evershop/src/modules/oms/pages/admin/orderEdit/Items.jsx](packages/evershop/src/modules/oms/pages/admin/orderEdit/Items.jsx)
- [packages/evershop/src/modules/oms/pages/admin/orderEdit/Payment.jsx](packages/evershop/src/modules/oms/pages/admin/orderEdit/Payment.jsx)
- [packages/evershop/src/modules/oms/pages/admin/orderEdit/TrackingButton.jsx](packages/evershop/src/modules/oms/pages/admin/orderEdit/TrackingButton.jsx)
- [packages/evershop/src/modules/promotion/graphql/types/Coupon/Coupon.admin.resolvers.js](packages/evershop/src/modules/promotion/graphql/types/Coupon/Coupon.admin.resolvers.js)
- [packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js](packages/evershop/src/modules/stripe/api/stripeWebHook/[bodyJson]webhook.js)

</details>



## Purpose and Scope

This document describes the admin UI components used in Evershop's administrative interface. These components provide the interface for managing products, orders, customers, and content. For information about the general component system and dynamic component loading, see [Component System and Areas](#7.2). For state management patterns, see [React Context System](#7.1).

Admin UI components in Evershop are React components that:
- Reside in `pages/admin/` directories within each module
- Use GraphQL queries to fetch data
- Integrate with the Area component system for extensibility
- Follow a declarative pattern with exported `layout` and `query` definitions

---

## Admin Page Architecture

Admin pages in Evershop follow a consistent architectural pattern where each component exports three key elements: the React component itself, a `layout` object, and a `query` string.

### Component Export Pattern

```
Component Function (JSX)
    ↓
export const layout = { areaId, sortOrder }
    ↓
export const query = `GraphQL query string`
```

The `layout` object determines where the component appears on the page and its rendering order. The `query` string defines the GraphQL data requirements. These exports enable the build system to automatically register components and pre-fetch their data.

**Sources:** [packages/evershop/src/modules/oms/pages/admin/orderEdit/Payment.jsx:123-161](), [packages/evershop/src/modules/oms/pages/admin/orderEdit/Items.jsx:127-186]()

---

## Order Management Components

### Order Edit Page Structure

The order edit page is composed of multiple components arranged in layout areas. Each component handles a specific aspect of order information.

```mermaid
graph TB
    subgraph "Order Edit Page"
        LeftSide["leftSide Area"]
        RightSide["rightSide Area"]
    end
    
    subgraph "Left Side Components"
        Items["Items Component<br/>sortOrder: 10<br/>Shows order items table"]
        Payment["Payment Component<br/>sortOrder: 20<br/>Shows payment summary"]
        Activities["Activities Component<br/>sortOrder: 30<br/>Shows activity log"]
    end
    
    subgraph "Right Side Components"
        CustomerInfo["Customer Info<br/>Contact details"]
        Addresses["Shipping/Billing Addresses"]
    end
    
    subgraph "Action Areas"
        OrderActions["order_actions Area<br/>Tracking, Cancel buttons"]
        PaymentActions["orderPaymentActions Area<br/>Payment operations"]
    end
    
    LeftSide --> Items
    LeftSide --> Payment
    LeftSide --> Activities
    
    Items --> OrderActions
    Payment --> PaymentActions
    
    RightSide --> CustomerInfo
    RightSide --> Addresses
```

**Sources:** [packages/evershop/src/modules/oms/pages/admin/orderEdit/Items.jsx:127-130](), [packages/evershop/src/modules/oms/pages/admin/orderEdit/Payment.jsx:123-126](), [packages/evershop/src/modules/oms/pages/admin/orderEdit/Activities.jsx:93-96]()

---

### Payment Summary Component

The `Payment` component displays order totals, payment status, and line-item breakdowns.

```mermaid
graph LR
    Payment["Payment Component"]
    Card["Card with Badge"]
    Area["Area: orderSummaryBlock"]
    
    subgraph "Core Components"
        SubTotal["SubTotal<br/>sortOrder: 5"]
        Shipping["Shipping<br/>sortOrder: 10"]
        Discount["Discount<br/>sortOrder: 15"]
        Tax["Tax<br/>sortOrder: 20"]
        Total["Total<br/>sortOrder: 30"]
    end
    
    Payment --> Card
    Card --> Area
    Area --> SubTotal
    Area --> Shipping
    Area --> Discount
    Area --> Tax
    Area --> Total
```

The component uses the Area pattern with `coreComponents` to define default sub-components, allowing extensions to inject additional summary items.

**Key Implementation Details:**

| Element | Description |
|---------|-------------|
| Payment Status Badge | `Circle` component with variant from `paymentStatus.badge` |
| Area ID | `orderSummaryBlock` for extensibility |
| Currency Formatting | Uses `text(currency: getContextValue("orderCurrency"))` in GraphQL |
| Action Area | `orderPaymentActions` for payment-related buttons |

**Sources:** [packages/evershop/src/modules/oms/pages/admin/orderEdit/Payment.jsx:1-162]()

---

### Items Component

The `Items` component renders a table of order items with shipment status.

```mermaid
graph TB
    Items["Items Component"]
    Card["Card with Shipment Status"]
    Table["table.listing.order-items"]
    
    subgraph "Item Row Areas"
        RowArea["Area: order_item_row_{id}"]
        Thumbnail["Thumbnail<br/>sortOrder: 10"]
        Name["Name<br/>sortOrder: 20"]
        Price["Price<br/>sortOrder: 30"]
        LineTotal["td: lineTotal<br/>sortOrder: 40"]
    end
    
    Items --> Card
    Card --> Table
    Table --> RowArea
    RowArea --> Thumbnail
    RowArea --> Name
    RowArea --> Price
    RowArea --> LineTotal
```

Each item row is wrapped in its own Area (`order_item_row_{id}`) with `noOuter` set to true, allowing extensions to add custom columns to the table.

**Sources:** [packages/evershop/src/modules/oms/pages/admin/orderEdit/Items.jsx:1-187]()

---

### Activities Component

The `Activities` component displays a chronological log of order events, grouped by date.

**Data Transformation:**
1. Fetches activities with `createdAt.value`, `createdAt.date`, `createdAt.time`
2. Groups activities by day using Luxon's `startOf('day')`
3. Renders as nested list structure

**GraphQL Query Pattern:**
```graphql
activities {
  comment
  customerNotified
  createdAt {
    value
    timezone
    date: text(format: "LLL dd")
    time: text(format: "t")
  }
}
```

The `text()` field resolver with custom formats enables server-side date formatting without client-side date libraries.

**Sources:** [packages/evershop/src/modules/oms/pages/admin/orderEdit/Activities.jsx:1-114]()

---

### Action Buttons

Action buttons like `TrackingButton` conditionally render based on shipment data and carrier configuration.

**Conditional Rendering Logic:**
1. Check if `shipment` exists
2. Check if `trackingNumber` and `carrier` are present
3. Find carrier in `carriers` array
4. Check if carrier has `trackingUrl`
5. Replace `{trackingNumber}` placeholder in URL template

**Sources:** [packages/evershop/src/modules/oms/pages/admin/orderEdit/TrackingButton.jsx:1-72]()

---

## Catalog Management Components

### Collection Grid

The `CollectionGrid` component demonstrates common admin grid patterns: filtering, sorting, pagination, and bulk actions.

```mermaid
graph TB
    Grid["CollectionGrid Component"]
    Card["Card Component"]
    FilterForm["Form: collectionGridFilter"]
    Table["table.listing.sticky"]
    
    subgraph "Header"
        HeaderArea["Area: collectionGridHeader"]
        IDColumn["DummyColumnHeader: ID"]
        NameColumn["SortableHeader: name"]
        CodeColumn["SortableHeader: code"]
    end
    
    subgraph "Body"
        Actions["Actions Row<br/>Bulk operations"]
        RowArea["Area: collectionGridRow"]
        CollectionName["CollectionNameRow"]
    end
    
    Pagination["Pagination Component"]
    
    Grid --> Card
    Card --> FilterForm
    Card --> Table
    Table --> HeaderArea
    HeaderArea --> IDColumn
    HeaderArea --> NameColumn
    HeaderArea --> CodeColumn
    Table --> Actions
    Table --> RowArea
    RowArea --> CollectionName
    Card --> Pagination
```

**Key Patterns:**

| Pattern | Implementation |
|---------|----------------|
| Filtering | `InputField` with `onKeyPress` to submit on Enter |
| Current Filters | Extracted from `currentFilters` array in GraphQL response |
| Selection | Local state with `selectedRows` array of UUIDs |
| Bulk Actions | `Actions` component receives `selectedIds` prop |
| Sorting | `SortableHeader` components modify URL query params |

**GraphQL Variables:**
The grid uses `variables` export to inject filters from URL:
```javascript
export const variables = `{
  filters: getContextValue('filtersFromUrl')
}`;
```

**Sources:** [packages/evershop/src/modules/catalog/pages/admin/collectionGrid/Grid.jsx:1-335]()

---

## Admin GraphQL Extensions

### Admin-Specific Resolvers

Admin GraphQL resolvers extend base types with additional fields for admin operations. These resolvers are in separate `.admin.resolvers.js` files.

```mermaid
graph LR
    BaseType["Base Type<br/>e.g., Order"]
    AdminResolver["Order.admin.resolvers.js"]
    ExtendedType["Extended Admin Type"]
    
    subgraph "Additional Fields"
        EditURL["editUrl: String!"]
        CreateAPI["createShipmentApi: String!"]
        CancelAPI["cancelApi: String!"]
        CustomerURL["customerUrl: String"]
    end
    
    BaseType --> AdminResolver
    AdminResolver --> ExtendedType
    ExtendedType --> EditURL
    ExtendedType --> CreateAPI
    ExtendedType --> CancelAPI
    ExtendedType --> CustomerURL
```

**Example: Order Admin Extensions**

The `Order.admin.resolvers.js` file adds URL builders for admin operations:

| Field | Purpose | Implementation |
|-------|---------|----------------|
| `editUrl` | Link to order edit page | `buildUrl('orderEdit', { id: uuid })` |
| `createShipmentApi` | API endpoint for creating shipment | `buildUrl('createShipment', { id: uuid })` |
| `cancelApi` | API endpoint for canceling order | `buildUrl('cancelOrder', { id: uuid })` |
| `customerUrl` | Link to customer edit page | Queries customer table, builds URL |

**Sources:** [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js:1-32](), [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.graphql:1-16]()

---

### Admin Query Extensions

Admin-specific queries provide collection endpoints for grid views.

```mermaid
graph TB
    Query["extend type Query"]
    
    subgraph "Admin Collections"
        Orders["orders(filters: [FilterInput])<br/>OrderCollection"]
        Customers["customers(filters: [FilterInput])<br/>CustomerCollection"]
        Coupons["coupons(filters: [FilterInput])<br/>CouponCollection"]
        Attributes["attributes(filters: [FilterInput])<br/>AttributeCollection"]
    end
    
    Query --> Orders
    Query --> Customers
    Query --> Coupons
    Query --> Attributes
    
    Orders --> OrderCollection["OrderCollection<br/>items, total, currentFilters"]
    Customers --> CustomerCollection["CustomerCollection<br/>items, total, currentFilters"]
```

All collection resolvers follow the same pattern:
1. Get base query for the entity
2. Create collection instance with query
3. Call `init(filters)` with filter array
4. Return collection object

**Sources:** [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js:7-13](), [packages/evershop/src/modules/customer/graphql/types/Customer/Customer.admin.resolvers.js:14-19]()

---

### Status Enumeration Pattern

Status types (`PaymentStatus`, `ShipmentStatus`, `Status`) provide structured status information with metadata for UI rendering.

**Status Object Structure:**
| Field | Type | Purpose |
|-------|------|---------|
| `name` | String | Display name |
| `code` | String | Status code identifier |
| `badge` | String | Badge variant (success, warning, critical, etc.) |
| `progress` | String | Progress state (complete, incomplete) |
| `isDefault` | Boolean | Whether this is the default status |
| `isCancelable` | Boolean | Whether orders with this status can be canceled |

**Implementation:**
Status resolvers read from configuration and map to GraphQL types:

```javascript
statusList: () => {
  const statusList = getConfig('oms.order.status', {});
  return Object.keys(statusList).map((key) => ({
    ...statusList[key],
    code: key
  }));
}
```

**Sources:** [packages/evershop/src/modules/oms/graphql/types/Status/Status.graphql:1-40](), [packages/evershop/src/modules/oms/graphql/types/Status/Status.resolvers.js:1-28]()

---

## Admin REST APIs

Admin REST APIs handle mutations that require complex validation or multi-step operations.

### Product-Category Management

```mermaid
graph LR
    subgraph "Add Product to Category"
        AddRoute["POST /categories/:category_id/products"]
        AddPayload["{ product_id: string }"]
        UpdateProduct["updateProduct(product_id, { category_id })"]
    end
    
    subgraph "Remove Product from Category"
        RemoveRoute["DELETE /categories/:category_id/products/:product_id"]
        RemoveUpdate["updateProduct(product_id, { category_id: null })"]
    end
    
    AddRoute --> AddPayload
    AddPayload --> UpdateProduct
    RemoveRoute --> RemoveUpdate
```

**Validation Steps:**
1. Verify category exists by UUID
2. Verify product exists by UUID
3. For add: check if already assigned
4. Execute update operation

**Sources:** [packages/evershop/src/modules/catalog/api/addProductToCategory/addProducts.js:1-80](), [packages/evershop/src/modules/catalog/api/removeProductFromCategory/removeProducts.js:1-59]()

---

### Product-Collection Management

Collection assignment handles variant groups specially - all variants are assigned together.

```mermaid
graph TB
    AddAPI["POST /collections/:collection_id/products"]
    CheckProduct["Check if product exists"]
    VariantGroup{"Has variant_group_id?"}
    GetVariants["Get all variants in group"]
    InsertAll["Insert all variants"]
    InsertOne["Insert single product"]
    Commit["Commit transaction"]
    
    AddAPI --> CheckProduct
    CheckProduct --> VariantGroup
    VariantGroup -->|Yes| GetVariants
    VariantGroup -->|No| InsertOne
    GetVariants --> InsertAll
    InsertAll --> Commit
    InsertOne --> Commit
```

**Transaction Handling:**
- Uses `startTransaction()` / `commit()` / `rollback()`
- Uses `insertOnUpdate()` for idempotent inserts
- Constraint: `['collection_id', 'product_id']`

**Sources:** [packages/evershop/src/modules/catalog/api/addProductToCollection/addProducts.js:1-100](), [packages/evershop/src/modules/catalog/api/removeProductFromCollection/removeProducts.js:1-86]()

---

### Order Cancellation API

The cancel order API demonstrates a simple mutation endpoint with validation.

**Route Configuration:**
```json
{
  "methods": ["POST"],
  "path": "/orders/:id/cancel",
  "access": "private"
}
```

**Request Flow:**
1. Body parser middleware extracts JSON payload
2. Payload schema validates presence of `reason` field
3. `cancelOrder()` service function executes cancellation
4. Returns success or error response

**Sources:** [packages/evershop/src/modules/oms/api/cancelOrder/cancelOrder.js:1-22](), [packages/evershop/src/modules/oms/api/cancelOrder/route.json:1-6](), [packages/evershop/src/modules/oms/api/cancelOrder/payloadSchema.json:1-16]()

---

## Common Admin UI Components

### Card Component

The `Card` component is the primary container for admin content sections. It provides:
- Title area with optional actions
- `Card.Session` sub-component for content blocks
- Consistent spacing and borders

**Usage Pattern:**
```jsx
<Card title={<div>Title with Badge</div>}>
  <Card.Session>
    {/* Content */}
  </Card.Session>
  <Card.Session>
    {/* Additional section */}
  </Card.Session>
</Card>
```

**Sources:** [packages/evershop/src/modules/oms/pages/admin/orderEdit/Payment.jsx:30-87](), [packages/evershop/src/modules/oms/pages/admin/orderEdit/Items.jsx:13-78]()

---

### Circle Component (Status Badges)

The `Circle` component renders color-coded status indicators.

**Variant Mapping:**
- Status configuration provides `badge` field
- Badge value maps to Circle variant
- Common variants: `success`, `attention`, `critical`, `new`, `default`

**Usage:**
```jsx
<Circle variant={paymentStatus.badge} />
```

**Sources:** [packages/evershop/src/modules/oms/pages/admin/orderEdit/Payment.jsx:32-34](), [packages/evershop/src/modules/oms/pages/admin/orderEdit/Items.jsx:16]()

---

### Grid Components

#### SortableHeader

Renders column headers with sort controls. Modifies URL query parameters to trigger re-fetch with new sort order.

**Props:**
- `title`: Column display name
- `name`: Field name for sorting
- `currentFilters`: Array of active filters

#### DummyColumnHeader

Renders non-sortable column headers.

**Sources:** [packages/evershop/src/modules/catalog/pages/admin/collectionGrid/Grid.jsx:166-209]()

---

### Form Components

Admin forms use the `Form` component from the common library with:
- `InputField` for text inputs
- `onKeyPress` handlers for submit-on-enter
- URL manipulation for filter submission

**Example: Search Filter**
```jsx
<Form submitBtn={false} id="collectionGridFilter">
  <InputField
    name="name"
    placeholder="Search"
    onKeyPress={(e) => {
      if (e.key === 'Enter') {
        const url = new URL(document.location);
        url.searchParams.set('name[operation]', 'like');
        url.searchParams.set('name[value]', e.target.value);
        window.location.href = url;
      }
    }}
  />
</Form>
```

**Sources:** [packages/evershop/src/modules/catalog/pages/admin/collectionGrid/Grid.jsx:111-134]()

---

## Data Fetching Patterns

### GraphQL Context Values

Admin queries use `getContextValue()` to access route parameters and request context.

**Common Context Values:**
| Context Key | Source | Usage |
|-------------|--------|-------|
| `orderId` | Route param | Order detail queries |
| `orderCurrency` | Derived from order | Currency formatting |
| `filtersFromUrl` | URL query params | Grid filtering |

**Example:**
```graphql
query Query {
  order(uuid: getContextValue("orderId")) {
    grandTotal {
      text(currency: getContextValue("orderCurrency"))
    }
  }
}
```

**Sources:** [packages/evershop/src/modules/oms/pages/admin/orderEdit/Payment.jsx:128-161]()

---

### Filter Array Pattern

Grid components receive filters as an array of objects with `key`, `operation`, and `value` fields.

**Filter Processing:**
1. GraphQL query accepts `filters: [FilterInput]`
2. Collection class `init(filters)` method applies filters to query
3. `currentFilters` returned in response for UI state

**FilterInput Type:**
```graphql
input FilterInput {
  key: String!
  operation: FilterOperation!
  value: ID
}
```

**Sources:** [packages/evershop/src/modules/catalog/graphql/types/Category/Category.graphql:36-55]()

---

## Extension Points

Admin components provide multiple extension points for customization:

**Area-Based Extension:**
- `orderSummaryBlock` - Add custom order summary items
- `orderPaymentActions` - Add payment action buttons
- `order_actions` - Add order-level action buttons
- `collectionGridHeader` - Add custom grid columns
- `collectionGridRow` - Add custom row cells

**GraphQL Extension:**
- Admin resolver files can be extended in custom modules
- Additional fields can be added to existing types
- New queries can be added to Query type

**Component Override:**
- Components can be replaced by registering with same area ID and higher sort order
- Core components can be filtered out by extensions

**Sources:** [packages/evershop/src/modules/oms/pages/admin/orderEdit/Payment.jsx:43-83](), [packages/evershop/src/modules/oms/pages/admin/orderEdit/Items.jsx:28-67](), [packages/evershop/src/modules/catalog/pages/admin/collectionGrid/Grid.jsx:166-208]()

---

# Page: GraphQL API Reference

# GraphQL API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/evershop/src/components/frontStore/cart/CartContext.tsx](packages/evershop/src/components/frontStore/cart/CartContext.tsx)
- [packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx](packages/evershop/src/components/frontStore/checkout/CheckoutContext.tsx)
- [packages/evershop/src/components/frontStore/checkout/payment/BillingAddress.tsx](packages/evershop/src/components/frontStore/checkout/payment/BillingAddress.tsx)
- [packages/evershop/src/components/frontStore/checkout/shipment/ShippingMethods.tsx](packages/evershop/src/components/frontStore/checkout/shipment/ShippingMethods.tsx)
- [packages/evershop/src/components/frontStore/customer/CustomerContext.tsx](packages/evershop/src/components/frontStore/customer/CustomerContext.tsx)
- [packages/evershop/src/components/frontStore/customer/LoginForm.tsx](packages/evershop/src/components/frontStore/customer/LoginForm.tsx)
- [packages/evershop/src/components/frontStore/customer/RegistrationForm.tsx](packages/evershop/src/components/frontStore/customer/RegistrationForm.tsx)
- [packages/evershop/src/components/frontStore/customer/address/addressForm/AddressForm.tsx](packages/evershop/src/components/frontStore/customer/address/addressForm/AddressForm.tsx)
- [packages/evershop/src/components/frontStore/customer/address/addressForm/Index.tsx](packages/evershop/src/components/frontStore/customer/address/addressForm/Index.tsx)
- [packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx](packages/evershop/src/modules/base/pages/frontStore/all/Base.tsx)
- [packages/evershop/src/modules/catalog/api/addProductToCategory/[context]bodyParser[auth].js](packages/evershop/src/modules/catalog/api/addProductToCategory/[context]bodyParser[auth].js)
- [packages/evershop/src/modules/catalog/api/addProductToCategory/addProducts.js](packages/evershop/src/modules/catalog/api/addProductToCategory/addProducts.js)
- [packages/evershop/src/modules/catalog/api/addProductToCategory/payloadSchema.json](packages/evershop/src/modules/catalog/api/addProductToCategory/payloadSchema.json)
- [packages/evershop/src/modules/catalog/api/addProductToCategory/route.json](packages/evershop/src/modules/catalog/api/addProductToCategory/route.json)
- [packages/evershop/src/modules/catalog/api/addProductToCollection/addProducts.js](packages/evershop/src/modules/catalog/api/addProductToCollection/addProducts.js)
- [packages/evershop/src/modules/catalog/api/removeProductFromCategory/[context]bodyParser[auth].js](packages/evershop/src/modules/catalog/api/removeProductFromCategory/[context]bodyParser[auth].js)
- [packages/evershop/src/modules/catalog/api/removeProductFromCategory/removeProducts.js](packages/evershop/src/modules/catalog/api/removeProductFromCategory/removeProducts.js)
- [packages/evershop/src/modules/catalog/api/removeProductFromCategory/route.json](packages/evershop/src/modules/catalog/api/removeProductFromCategory/route.json)
- [packages/evershop/src/modules/catalog/api/removeProductFromCollection/removeProducts.js](packages/evershop/src/modules/catalog/api/removeProductFromCollection/removeProducts.js)
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.graphql](packages/evershop/src/modules/catalog/graphql/types/Category/Category.graphql)
- [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js](packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js)
- [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.graphql](packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.graphql)
- [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.resolvers.js](packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.resolvers.js)
- [packages/evershop/src/modules/catalog/pages/admin/collectionGrid/Grid.jsx](packages/evershop/src/modules/catalog/pages/admin/collectionGrid/Grid.jsx)
- [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.graphql](packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.graphql)
- [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.resolvers.ts](packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.resolvers.ts)
- [packages/evershop/src/modules/checkout/pages/frontStore/checkout/Checkout.tsx](packages/evershop/src/modules/checkout/pages/frontStore/checkout/Checkout.tsx)
- [packages/evershop/src/modules/customer/api/createCustomer/[bodyParser]createCustomer.ts](packages/evershop/src/modules/customer/api/createCustomer/[bodyParser]createCustomer.ts)
- [packages/evershop/src/modules/customer/api/createCustomer/[context]bodyParser[auth].ts](packages/evershop/src/modules/customer/api/createCustomer/[context]bodyParser[auth].ts)
- [packages/evershop/src/modules/oms/graphql/types/Order/Order.graphql](packages/evershop/src/modules/oms/graphql/types/Order/Order.graphql)
- [packages/evershop/src/modules/paypal/pages/frontStore/checkout/Paypal.tsx](packages/evershop/src/modules/paypal/pages/frontStore/checkout/Paypal.tsx)
- [packages/evershop/src/types/customerAddress.ts](packages/evershop/src/types/customerAddress.ts)

</details>



The GraphQL API is the primary data access layer for EverShop, providing a flexible interface for both frontend and admin applications to interact with the e-commerce platform's data and services. This document explains the GraphQL schema structure, core types, resolvers, and common operations in EverShop's GraphQL API.

For information about implementing specific GraphQL queries in modules like the catalog or order management systems, see the [Catalog API](#7.1) and [Order API](#7.2) documentation pages.

## Architecture Overview

EverShop implements GraphQL as the primary interface for data access throughout the application. The GraphQL API sits between the frontend/admin interfaces and the backend services, providing a unified entry point for data operations.

```mermaid
flowchart TD
    subgraph "Clients"
        FrontStore["Front Store UI"]
        AdminUI["Admin UI"]
    end

    subgraph "GraphQL API Layer"
        Schema["GraphQL Schema"]
        Resolvers["GraphQL Resolvers"]
        Middleware["API Middleware"]
    end

    subgraph "Core Services"
        CatalogService["Catalog Service"]
        OrderService["Order Service"]
        CustomerService["Customer Service"]
        CMSService["CMS Service"]
    end

    subgraph "Database Layer"
        QueryBuilder["Postgres Query Builder"]
        PostgreSQL[(PostgreSQL Database)]
    end

    FrontStore -->|GraphQL Queries| Schema
    AdminUI -->|GraphQL Queries| Schema
    
    Schema --> Resolvers
    Resolvers --> Middleware
    
    Middleware --> CatalogService
    Middleware --> OrderService
    Middleware --> CustomerService
    Middleware --> CMSService
    
    CatalogService --> QueryBuilder
    OrderService --> QueryBuilder
    CustomerService --> QueryBuilder
    CMSService --> QueryBuilder
    
    QueryBuilder --> PostgreSQL
```

Sources: [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js](), [packages/evershop/src/modules/catalog/graphql/types/Collection/Collection.resolvers.js](), [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js]()

## Schema Structure

The GraphQL schema in EverShop is modular, with each domain (catalog, checkout, order management, CMS) providing its own types and resolvers. These are combined to form the complete API schema.

```mermaid
classDiagram
    class Product {
        +Int productId
        +String uuid
        +String name
        +String sku
        +Float price
        +String description
        +String url
        +Category category
        +Collection[] collections
    }

    class Category {
        +Int categoryId
        +String uuid
        +String name
        +String description
        +String url
        +Product[] products
        +Category[] children
        +Category parent
    }

    class Collection {
        +Int collectionId
        +String uuid
        +String name
        +String description
        +Product[] products
    }

    class Cart {
        +Int cartId
        +String uuid
        +CartItem[] items
        +CartAddress shippingAddress
        +CartAddress billingAddress
        +String shippingMethod
        +String paymentMethod
        +Float grandTotal
    }

    class Order {
        +Int orderId
        +String uuid
        +String orderNumber
        +Status status
        +ShipmentStatus shipmentStatus
        +PaymentStatus paymentStatus
        +OrderItem[] items
        +OrderAddress shippingAddress
        +OrderAddress billingAddress
        +Float grandTotal
        +Activity[] activities
    }

    class Query {
        +Product product(id)
        +ProductCollection products(filters)
        +Category category(id)
        +CategoryCollection categories(filters)
        +Collection collection(code)
        +CollectionCollection collections(filters)
        +Cart cart(id)
        +Order order(uuid)
        +OrderCollection orders(filters)
    }

    Product --> Category : belongs to
    Product --> Collection : belongs to many
    Category --> Product : has many
    Category --> Category : has children
    Collection --> Product : has many
    Cart --> CartItem : has many
    Order --> OrderItem : has many
    Order --> Activity : has many
```

Sources: [packages/evershop/src/modules/catalog/graphql/types/Product/Product.graphql](), [packages/evershop/src/modules/oms/graphql/types/Order/Order.graphql](), [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.graphql]()

## Core Types

EverShop's GraphQL API includes these core type categories:

### Entity Types

These represent the main business entities in the e-commerce platform:

| Type | Description | Key Fields |
|------|-------------|------------|
| Product | Represents a product in the catalog | productId, name, sku, price, description |
| Category | Represents a product category | categoryId, name, products |
| Collection | Represents a product collection | collectionId, name, products |
| Order | Represents a customer order | orderId, orderNumber, status, items |
| Cart | Represents a shopping cart | cartId, items, totals |
| Customer | Represents a registered customer | customerId, email, orders |
| CmsPage | Represents a content management page | cmsPageId, content |

Sources: [packages/evershop/src/modules/catalog/graphql/types/Product/Product.resolvers.js](), [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js](), [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js]()

### Collection Types

These types represent collections of entities and include pagination and filtering information:

| Type | Description | Key Fields |
|------|-------------|------------|
| ProductCollection | Collection of products | items, currentPage, total, currentFilters |
| CategoryCollection | Collection of categories | items, currentPage, total, currentFilters |
| OrderCollection | Collection of orders | items, currentPage, total, currentFilters |
| CollectionCollection | Collection of product collections | items, currentPage, total, currentFilters |

Sources: [packages/evershop/src/modules/catalog/graphql/types/Product/Product.resolvers.js:70-76](), [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js:7-14]()

### Interface Types

EverShop uses interfaces to establish common patterns across similar types:

| Interface | Description | Implementing Types |
|-----------|-------------|-------------------|
| ShoppingCart | Common interface for shopping carts | Cart, Order |
| ShoppingCartItem | Common interface for cart items | CartItem, OrderItem |
| Address | Common interface for addresses | CartAddress, OrderAddress |

Sources: [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.graphql:1-31](), [packages/evershop/src/modules/oms/graphql/types/Order/Order.graphql:1-69]()

## Resolvers

Resolvers connect GraphQL queries with data sources. EverShop uses a pattern where resolvers interact with service layers that handle business logic.

### Resolver Structure

EverShop separates resolvers into multiple files by domain:

```mermaid
flowchart TD
    subgraph "GraphQL Types & Resolvers"
        Product["Product.resolvers.js"]
        Category["Category.resolvers.js"]
        Collection["Collection.resolvers.js"]
        Cart["Cart.resolvers.js"]
        Order["Order.resolvers.js"]
        OrderAdmin["Order.admin.resolvers.js"]
        Status["Status.resolvers.js"]
    end

    subgraph "Services"
        ProductService["ProductCollection.js
        getProductsBaseQuery.js"]
        CategoryService["CategoryCollection.js
        getCategoriesBaseQuery.js"]
        CollectionService["CollectionCollection.js
        getCollectionsBaseQuery.js"]
        OrderService["OrderCollection.js
        getOrdersBaseQuery.js"]
    end

    subgraph "Database Access"
        PostgresQueryBuilder["Postgres Query Builder"]
    end

    Product --> ProductService
    Category --> CategoryService
    Category --> ProductService
    Collection --> CollectionService
    Collection --> ProductService
    Order --> OrderService
    OrderAdmin --> OrderService
    
    ProductService --> PostgresQueryBuilder
    CategoryService --> PostgresQueryBuilder
    CollectionService --> PostgresQueryBuilder
    OrderService --> PostgresQueryBuilder
```

Sources: [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js](), [packages/evershop/src/modules/catalog/graphql/types/Product/Product.resolvers.js](), [packages/evershop/src/modules/oms/graphql/types/Order/Order.resolvers.js]()

### Example Resolver

Here's an example of a product resolver that retrieves a product by ID:

```javascript
// From Product.resolvers.js
module.exports = {
  Query: {
    product: async (_, { id }, { pool }) => {
      const query = getProductsBaseQuery();
      query.where('product.product_id', '=', id);
      const result = await query.load(pool);
      if (!result) {
        return null;
      } else {
        return camelCase(result);
      }
    },
    // ...
  }
  // ...
}
```

The resolver follows a pattern of:
1. Using a base query builder function
2. Adding filters (like where conditions)
3. Executing the query
4. Transforming the result (camelCasing keys)
5. Returning the data

Sources: [packages/evershop/src/modules/catalog/graphql/types/Product/Product.resolvers.js:59-76]()

## Query Collections and Filtering

EverShop implements collection patterns for querying lists of entities with filtering and pagination.

### Collection Classes

Collection classes provide a consistent interface for working with lists of entities:

```mermaid
classDiagram
    class BaseCollection {
        -query
        -currentFilters
        -currentPage
        -itemsPerPage
        -total
        -items
        +init(filters, withDisabled)
        +getData()
    }

    class ProductCollection {
        +init(filters, withDisabled)
    }

    class CategoryCollection {
        +init(filters, withDisabled)
    }

    class OrderCollection {
        +init(filters)
    }

    class CollectionCollection {
        +init(filters)
    }

    BaseCollection <|-- ProductCollection
    BaseCollection <|-- CategoryCollection
    BaseCollection <|-- OrderCollection
    BaseCollection <|-- CollectionCollection
```

The collection pattern allows for consistent filtering and pagination across different entity types.

Sources: [packages/evershop/src/modules/catalog/graphql/types/Product/Product.resolvers.js:70-76](), [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:32-37](), [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js:7-14]()

## Cart and Checkout GraphQL

The Cart GraphQL API enables shopping cart operations for the store frontend.

### Cart Types

The Cart schema defines several important types:

```mermaid
classDiagram
    class ShoppingCart {
        <<interface>>
        +String currency
        +Int customerId
        +String customerEmail
        +Price shippingFeeExclTax
        +Price discountAmount
        +Price subTotal
        +Price grandTotal
        +Int totalQty
        +String shippingMethod
        +String paymentMethod
        +Address shippingAddress
        +Address billingAddress
    }

    class Cart {
        +ID cartId
        +String uuid
        +CartItem[] items
        +CartAddress shippingAddress
        +CartAddress billingAddress
        +String addItemApi
        +String addPaymentMethodApi
        +String addShippingMethodApi
    }

    class ShoppingCartItem {
        <<interface>>
        +ID productId
        +String productSku
        +String productName
        +Price productPrice
        +Int qty
        +Price finalPrice
        +Price discountAmount
        +Price lineTotal
    }

    class CartItem {
        +ID cartItemId
        +String uuid
        +ID cartId
        +String removeApi
        +String updateQtyApi
    }

    class Address {
        <<interface>>
        +String fullName
        +String postcode
        +String telephone
        +Country country
        +String city
        +String address1
    }

    class CartAddress {
        +Int cartAddressId
        +String uuid
    }

    ShoppingCart <|.. Cart
    ShoppingCartItem <|.. CartItem
    Address <|.. CartAddress
    Cart "1" *-- "many" CartItem
    Cart "1" *-- "0..2" CartAddress
```

Sources: [packages/evershop/src/modules/checkout/graphql/types/Cart/Cart.graphql]()

## Order Management GraphQL

The Order Management GraphQL API provides functionality for viewing and managing orders.

### Order Types

```mermaid
classDiagram
    class Order {
        +ID orderId
        +String uuid
        +String orderNumber
        +Status status
        +OrderItem[] items
        +OrderAddress shippingAddress
        +OrderAddress billingAddress
        +String currency
        +Price grandTotal
        +ShipmentStatus shipmentStatus
        +PaymentStatus paymentStatus
        +Activity[] activities
        +Shipment shipment
    }

    class Status {
        +String name
        +String code
        +String badge
        +String progress
    }

    class ShipmentStatus {
        +String name
        +String code
        +String badge
        +String progress
        +Boolean isDefault
        +Boolean isCancelable
    }

    class PaymentStatus {
        +String name
        +String code
        +String badge
        +String progress
        +Boolean isDefault
        +Boolean isCancelable
    }

    class OrderItem {
        +ID orderItemId
        +String uuid
        +ID orderId
        +ID productId
        +String productSku
        +String productName
        +Price productPrice
        +Int qty
        +Price finalPrice
        +Price discountAmount
        +Price lineTotal
    }

    class Activity {
        +Int orderActivityId
        +String comment
        +Int customerNotified
        +DateTime createdAt
    }

    class Shipment {
        +Int shipmentId
        +String uuid
        +String carrier
        +String trackingNumber
    }

    Order "1" *-- "many" OrderItem
    Order "1" *-- "many" Activity
    Order "1" *-- "0..1" Shipment
    Order "1" *-- "1" Status
    Order "1" *-- "1" ShipmentStatus
    Order "1" *-- "1" PaymentStatus
```

Sources: [packages/evershop/src/modules/oms/graphql/types/Order/Order.graphql](), [packages/evershop/src/modules/oms/graphql/types/Status/Status.graphql]()

## Admin-specific GraphQL Extensions

The Admin interface extends the base GraphQL API with additional functionality:

### Admin Order Extensions

```javascript
// From Order.admin.resolvers.js
module.exports = {
  Query: {
    orders: async (_, { filters = [] }) => {
      const query = getOrdersBaseQuery();
      const root = new OrderCollection(query);
      await root.init(filters);
      return root;
    }
  },
  Order: {
    editUrl: ({ uuid }) => buildUrl('orderEdit', { id: uuid }),
    createShipmentApi: ({ uuid }) => buildUrl('createShipment', { id: uuid }),
    cancelApi: ({ uuid }) => buildUrl('cancelOrder', { id: uuid }),
    // ...
  }
  // ...
}
```

These extensions provide admin-specific URLs, often corresponding to API endpoints for CRUD operations.

Sources: [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.resolvers.js](), [packages/evershop/src/modules/oms/graphql/types/Order/Order.admin.graphql]()

## Using GraphQL in React Components

The GraphQL API is used extensively in React components through a special export pattern. Components can define their data requirements using the `query` export:

```jsx
export const query = `
  query Query {
    order(uuid: getContextValue("orderId")) {
      shipmentStatus {
        code
        isCancelable
      }
      createShipmentApi
    },
    carriers {
      text: name
      value: code
    }
  }
`;
```

This query is processed by EverShop's build system and injected as props into the component.

Sources: [packages/evershop/src/modules/oms/pages/admin/orderEdit/ShipButton.jsx:133-152](), [packages/evershop/src/modules/catalog/pages/frontStore/productView/Variants.jsx:246-272]()

## Extending the GraphQL API

To extend the GraphQL API, you need to:

1. Create GraphQL type definitions (`.graphql` files)
2. Implement resolvers for those types
3. Export the resolvers module

For example, to add a new product-related type:

```graphql
# YourModule.graphql
type ProductAttribute {
  attributeId: ID!
  name: String!
  value: String!
}

extend type Product {
  attributes: [ProductAttribute]
}
```

```javascript
// YourModule.resolvers.js
module.exports = {
  Product: {
    attributes: async (product, _, { pool }) => {
      // Query implementation
      // ...
      return attributes;
    }
  }
};
```

## Working with Rich Text Content

EverShop uses a structured content format for rich text stored in the database. The GraphQL resolvers handle parsing this content:

```javascript
description: ({ description }) => {
  try {
    return JSON.parse(description);
  } catch (e) {
    // For backward compatibility, handle raw HTML
    const rowId = `r__${uuidv4()}`;
    return [
      {
        size: 1,
        id: rowId,
        columns: [
          {
            id: 'c__c5d90067-c786-4324-8e24-8e30520ac3d7',
            size: 1,
            data: {
              time: 1723347125344,
              blocks: [
                {
                  id: 'AU89ItzUa7',
                  type: 'raw',
                  data: {
                    html: description
                  }
                }
              ],
              version: '2.30.2'
            }
          }
        ]
      }
    ];
  }
}
```

This pattern is used consistently across product, category, collection, and CMS page descriptions.

Sources: [packages/evershop/src/modules/catalog/graphql/types/Product/Product.resolvers.js:25-57](), [packages/evershop/src/modules/catalog/graphql/types/Category/Category.resolvers.js:150-182](), [packages/evershop/src/modules/cms/graphql/types/CmsPage/CmsPage.resolvers.js:29-61]()

## Error Handling

GraphQL errors are handled at multiple levels in the EverShop architecture:

1. **Resolver Level**: Resolvers catch and format errors
2. **API Middleware**: Middleware processes errors from resolvers
3. **Frontend Components**: React components handle error states

For example, the order cancellation API handles errors like this:

```javascript
// From cancelOrder.js
try {
  const { reason } = request.body;
  await cancelOrder(request.params.id, reason);
  response.status(OK);
  response.json({
    data: {}
  });
} catch (err) {
  response.status(INTERNAL_SERVER_ERROR);
  response.json({
    error: {
      status: INTERNAL_SERVER_ERROR,
      message: err.message
    }
  });
}
```

Sources: [packages/evershop/src/modules/oms/api/cancelOrder/cancelOrder.js]()

## Conclusion

The GraphQL API is a core component of EverShop's architecture, providing a flexible, efficient, and standardized way to access data across the application. It powers both the frontend store and admin interfaces, handling everything from product listings to order management.

By understanding the structure and patterns of the GraphQL API, developers can effectively work with existing functionality and extend the platform to meet custom requirements.

---

# Page: CLI Tools

# CLI Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/create-evershop-app/README.md](packages/create-evershop-app/README.md)
- [packages/create-evershop-app/createEverShopApp.js](packages/create-evershop-app/createEverShopApp.js)
- [packages/create-evershop-app/package.json](packages/create-evershop-app/package.json)
- [packages/evershop/package.json](packages/evershop/package.json)
- [packages/evershop/src/modules/auth/migration/Version-1.0.1.js](packages/evershop/src/modules/auth/migration/Version-1.0.1.js)

</details>



This page provides an overview of the command-line interface (CLI) tools available in Evershop for development, deployment, and administrative tasks. These tools enable developers to scaffold new projects, start development servers, build production bundles, and manage users through terminal commands.

For detailed information about the scaffolding tool, see [create-evershop-app](#9.1). For comprehensive documentation of the evershop CLI commands, see [evershop CLI Commands](#9.2).

---

## CLI Tool Architecture

Evershop provides two main CLI binaries: `create-evershop-app` for project initialization and `evershop` for application lifecycle management.

```mermaid
graph TB
    subgraph "CLI Binaries"
        CREATE["create-evershop-app<br/>./packages/create-evershop-app/index.js"]
        EVERSHOP["evershop<br/>./packages/evershop/dist/bin/evershop.js"]
    end
    
    subgraph "create-evershop-app Operations"
        SCAFFOLD["Project Scaffolding<br/>createEverShopApp.js"]
        INSTALL["Dependency Installation<br/>npm/yarn"]
        SETUP["Initial Setup<br/>npm run setup"]
    end
    
    subgraph "evershop Command Modules"
        DEV["dev<br/>./dist/bin/dev/index.js"]
        START["start<br/>./dist/bin/start/index.js"]
        BUILD["build<br/>./dist/bin/build/index.js"]
        ADMIN["Admin Commands<br/>user:create, user:changePassword"]
    end
    
    CREATE --> SCAFFOLD
    SCAFFOLD --> INSTALL
    INSTALL --> SETUP
    
    EVERSHOP --> DEV
    EVERSHOP --> START
    EVERSHOP --> BUILD
    EVERSHOP --> ADMIN
    
    DEV -.->|"Hot reload"| APP["Application"]
    START -.->|"Production"| APP
    BUILD -.->|"Webpack bundles"| DIST["./dist"]
```

**Sources:** [packages/evershop/package.json:11-12](), [packages/create-evershop-app/package.json:14-16](), [packages/create-evershop-app/createEverShopApp.js:22-104]()

---

## Binary Entry Points

The Evershop ecosystem provides two npm binaries that are installed globally or locally depending on usage.

| Binary | Package | Entry Point | Installation Scope | Purpose |
|--------|---------|-------------|-------------------|---------|
| `create-evershop-app` | `create-evershop-app` | `./index.js` | Global (via `npx`) | Project scaffolding |
| `evershop` | `@evershop/evershop` | `./dist/bin/evershop.js` | Local (project dependency) | Application management |

The `evershop` binary is defined in [packages/evershop/package.json:11-12]() and points to the compiled JavaScript at `./dist/bin/evershop.js`. The `create-evershop-app` binary is defined in [packages/create-evershop-app/package.json:14-16]().

**Sources:** [packages/evershop/package.json:11-12](), [packages/create-evershop-app/package.json:14-16]()

---

## Command Categories

Evershop CLI commands are organized into functional categories based on their purpose in the development lifecycle.

```mermaid
graph LR
    subgraph "Development Commands"
        DEV_CMD["evershop dev"]
        COMPILE["npm run compile"]
        COMPILE_TSC["npm run compile:tsc"]
    end
    
    subgraph "Build Commands"
        BUILD_CMD["evershop build"]
        BUILD_FAST["evershop build -- --skip-minify"]
    end
    
    subgraph "Production Commands"
        START_CMD["evershop start"]
        START_DEBUG["evershop start --debug"]
    end
    
    subgraph "Administrative Commands"
        SETUP["evershop install"]
        USER_CREATE["evershop user:create"]
        USER_PASS["evershop user:changePassword"]
        THEME_ACTIVE["evershop theme:active"]
        THEME_CREATE["evershop theme:create"]
    end
    
    subgraph "Build Outputs"
        SRC["TypeScript Source<br/>./src/**/*.ts"]
        DIST_JS["Compiled JavaScript<br/>./dist/**/*.js"]
        BUNDLES["Webpack Bundles<br/>client bundles"]
    end
    
    DEV_CMD -.->|"Watch & compile"| DIST_JS
    COMPILE -.->|"@swc/core"| DIST_JS
    COMPILE_TSC -.->|"tsc"| DIST_JS
    BUILD_CMD -.->|"Webpack"| BUNDLES
    BUILD_FAST -.->|"Skip minification"| BUNDLES
    START_CMD -.->|"Runs from"| DIST_JS
```

**Sources:** [packages/evershop/package.json:108-116](), [package.json:10-25]()

---

## npm Script Aliases

The root `package.json` and the `@evershop/evershop` package define convenient npm script aliases that invoke the `evershop` CLI commands.

### Root Package Scripts

These scripts are available at the project root level:

```json
{
  "scripts": {
    "dev": "node ./packages/evershop/dist/bin/dev/index.js",
    "start": "node ./packages/evershop/dist/bin/start/index.js",
    "build": "node ./packages/evershop/dist/bin/build/index.js",
    "setup": "evershop install",
    "theme:active": "evershop theme:active",
    "theme:create": "evershop theme:create"
  }
}
```

### Package-Level Scripts

The `@evershop/evershop` package also defines scripts that use the local binary:

```json
{
  "scripts": {
    "dev": "node ./dist/bin/dev/index.js",
    "start": "node ./dist/bin/start/index.js",
    "build": "node ./dist/bin/build/index.js",
    "user:create": "evershop user:create",
    "user:changePassword": "evershop user:changePassword"
  }
}
```

These scripts can be invoked using `npm run <script>` or `yarn <script>`.

**Sources:** [package.json:10-25](), [packages/evershop/package.json:108-116]()

---

## CLI Argument Parsing

The CLI commands use the `yargs` library for parsing command-line arguments and options.

```mermaid
graph TB
    subgraph "CLI Invocation"
        USER["User Terminal"]
        ARGV["process.argv"]
    end
    
    subgraph "Argument Processing"
        YARGS["yargs v17.7.2<br/>Argument Parser"]
        OPTIONS["Parsed Options<br/>--debug, --skip-minify, etc."]
        COMMANDS["Commands<br/>dev, build, start, user:create"]
    end
    
    subgraph "Command Handlers"
        DEV_HANDLER["dev/index.js<br/>Development Server"]
        BUILD_HANDLER["build/index.js<br/>Webpack Build"]
        START_HANDLER["start/index.js<br/>Production Server"]
        USER_HANDLER["user:create, user:changePassword"]
    end
    
    USER -->|"evershop dev --debug"| ARGV
    ARGV --> YARGS
    YARGS --> OPTIONS
    YARGS --> COMMANDS
    
    COMMANDS -->|"dev"| DEV_HANDLER
    COMMANDS -->|"build"| BUILD_HANDLER
    COMMANDS -->|"start"| START_HANDLER
    COMMANDS -->|"user:*"| USER_HANDLER
    
    OPTIONS -.->|"Flags"| DEV_HANDLER
    OPTIONS -.->|"Flags"| BUILD_HANDLER
    OPTIONS -.->|"Flags"| START_HANDLER
```

The `yargs` dependency is declared in [packages/evershop/package.json:231]() as version `^17.7.2`. This library provides features like command routing, option validation, and help text generation.

**Sources:** [packages/evershop/package.json:231]()

---

## Development Workflow CLI Commands

The typical development workflow involves using multiple CLI commands in sequence.

### Initial Setup Workflow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant CLI as CLI Tools
    participant NPM as npm/yarn
    participant FS as File System
    participant DB as PostgreSQL
    
    Dev->>CLI: npx create-evershop-app my-app
    CLI->>NPM: Install @evershop/evershop
    NPM-->>CLI: Dependencies installed
    CLI->>FS: Create config/default.json
    CLI->>FS: Copy extensions/sample
    CLI->>FS: Copy themes/sample
    CLI->>NPM: npm run setup
    NPM->>CLI: evershop install
    CLI->>DB: Run migrations
    CLI->>DB: Create admin user
    DB-->>CLI: Setup complete
    CLI-->>Dev: Project ready
```

**Sources:** [packages/create-evershop-app/createEverShopApp.js:275-350](), [packages/create-evershop-app/createEverShopApp.js:591-608]()

### Development Server Workflow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant CLI as evershop dev
    participant Compiler as SWC/TypeScript
    participant Webpack as Webpack Dev
    participant Server as Express Server
    
    Dev->>CLI: npm run dev
    CLI->>Compiler: Compile ./src to ./dist
    Compiler-->>CLI: JavaScript generated
    CLI->>Webpack: Start dev middleware
    CLI->>Server: Start on port 3000
    Server-->>CLI: Server listening
    CLI-->>Dev: Ready for development
    
    Dev->>FS: Edit source file
    FS-->>CLI: File change detected
    CLI->>Compiler: Recompile changed files
    CLI->>Webpack: Hot reload
    Webpack-->>Server: Update bundles
    Server-->>Dev: Browser refreshed
```

The `dev` command provides hot module replacement (HMR) using `webpack-hot-middleware` and `webpack-dev-middleware`, which are dependencies listed in [packages/evershop/package.json:227-228]().

**Sources:** [packages/evershop/package.json:110](), [packages/evershop/package.json:227-228]()

---

## Build and Compilation Commands

Evershop provides multiple compilation strategies for different use cases.

### Compilation Options

| Command | Compiler | Speed | Output | Use Case |
|---------|----------|-------|--------|----------|
| `npm run compile` | `@swc/core` | Fast | JavaScript only | Development, quick iteration |
| `npm run compile:tsc` | `tsc` | Slow | JavaScript + type definitions | Package publishing |
| `npm run build` | Webpack | Slow | Client bundles | Production deployment |
| `npm run build-fast` | Webpack (no minify) | Medium | Client bundles | Testing builds |

The SWC compilation command is defined as:
```bash
swc ./src/ -d dist/ --config-file .swcrc --copy-files --strip-leading-paths
```

The TypeScript compilation command is defined as:
```bash
tsc && copyfiles -u 1 "src/**/*.{graphql,scss,json}" dist
```

**Sources:** [package.json:19-21](), [packages/evershop/package.json:109]()

---

## Administrative Commands

Administrative commands are used for one-time setup and user management tasks.

```mermaid
graph TB
    subgraph "Setup Commands"
        INSTALL["evershop install<br/>Run migrations & setup"]
    end
    
    subgraph "User Management"
        USER_CREATE["evershop user:create<br/>Create admin user"]
        USER_PASS["evershop user:changePassword<br/>Change password"]
    end
    
    subgraph "Theme Management"
        THEME_ACTIVE["evershop theme:active<br/>Activate theme"]
        THEME_TWIZZ["evershop theme:twizz<br/>Twizz theme setup"]
        THEME_CREATE["evershop theme:create<br/>Create new theme"]
    end
    
    subgraph "Database Operations"
        MIGRATIONS["Run Migrations<br/>./modules/*/migration/*.js"]
        SEED["Seed Data<br/>Initial configuration"]
    end
    
    INSTALL --> MIGRATIONS
    INSTALL --> SEED
    USER_CREATE -.-> DB[(PostgreSQL)]
    USER_PASS -.-> DB
```

**Sources:** [package.json:15-18](), [packages/evershop/package.json:114-115]()

---

## Compilation Configuration

The compilation process is configured through `.swcrc` and `tsconfig.json` files.

### SWC Configuration

The `@swc/core` compiler is configured via `.swcrc` file in the package root. Key features:
- Fast compilation using Rust-based tooling
- ES module output (`"type": "module"`)
- Strips TypeScript types
- Preserves decorators for metadata

### TypeScript Configuration

The `tsc` compiler uses standard TypeScript configuration for:
- Type checking
- Declaration file generation (`.d.ts`)
- Source map generation
- ES module interop

The compilation outputs are placed in `./dist` directory while preserving the source directory structure with the `--strip-leading-paths` flag for SWC and `-u 1` flag for copyfiles.

**Sources:** [packages/evershop/package.json:9](), [package.json:19-21]()

---

## Package Manager Support

Evershop CLI commands work with both npm and Yarn package managers.

### Package Manager Detection

The `create-evershop-app` tool detects which package manager is being used:

```javascript
function isUsingYarn() {
  return (process.env.npm_config_user_agent || '').indexOf('yarn') === 0;
}
```

This detection influences:
- Installation command arguments
- Working directory handling
- Offline mode support

The tool also validates npm version compatibility, requiring npm 7+ for workspace features as checked in [packages/create-evershop-app/createEverShopApp.js:352-365]().

**Sources:** [packages/create-evershop-app/createEverShopApp.js:16-18](), [packages/create-evershop-app/createEverShopApp.js:352-365]()

---

## CLI Dependencies

The CLI tools depend on several npm packages for functionality.

### Core CLI Dependencies

| Dependency | Version | Purpose |
|------------|---------|---------|
| `yargs` | ^17.7.2 | Command parsing and routing |
| `cross-spawn` | ^7.0.6 | Cross-platform process spawning |
| `execa` | ^9.6.0 | Process execution utilities |
| `enquirer` | ^2.3.6 | Interactive prompts |
| `boxen` | ^5.1.2 | Terminal box formatting |
| `ora` | ^5.4.1 | Terminal spinners |
| `kleur` | 3.0.3 | Terminal colors |

### create-evershop-app Dependencies

The scaffolding tool has its own set of dependencies:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `commander` | ^9.4.1 | Command-line interface framework |
| `chalk` | ^4.1.2 | Terminal styling |
| `semver` | ^7.6.3 | Version comparison |
| `validate-npm-package-name` | ^4.0.0 | Package name validation |
| `fs-extra` | ^10.0.0 | Enhanced file system operations |

**Sources:** [packages/evershop/package.json:168](), [packages/evershop/package.json:175](), [packages/evershop/package.json:189](), [packages/evershop/package.json:174](), [packages/evershop/package.json:163](), [packages/evershop/package.json:195](), [packages/create-evershop-app/package.json:28-34]()

---

## Error Handling and Validation

The CLI tools implement validation and error handling for common issues.

### Project Name Validation

The `create-evershop-app` tool validates project names using `validate-npm-package-name`:
- Checks for npm naming restrictions
- Prevents conflicts with reserved names (`dist`, `react`, `react-dom`, `react-scripts`)
- Ensures compatibility with npm package naming conventions

This validation is performed in [packages/create-evershop-app/createEverShopApp.js:367-413]().

### npm Environment Validation

The tool also validates:
- npm version (requires npm 7+ for workspaces)
- Current working directory access
- Network connectivity (for package installation)

**Sources:** [packages/create-evershop-app/createEverShopApp.js:367-413](), [packages/create-evershop-app/createEverShopApp.js:352-365](), [packages/create-evershop-app/createEverShopApp.js:506-566](), [packages/create-evershop-app/createEverShopApp.js:568-589]()

---

# Page: create-evershop-app

# create-evershop-app

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/create-evershop-app/README.md](packages/create-evershop-app/README.md)
- [packages/create-evershop-app/createEverShopApp.js](packages/create-evershop-app/createEverShopApp.js)
- [packages/create-evershop-app/package.json](packages/create-evershop-app/package.json)
- [packages/evershop/package.json](packages/evershop/package.json)
- [packages/evershop/src/modules/auth/migration/Version-1.0.1.js](packages/evershop/src/modules/auth/migration/Version-1.0.1.js)

</details>



## Purpose and Scope

The `create-evershop-app` package is a command-line scaffolding tool that generates pre-configured Evershop e-commerce projects. This document covers the CLI interface, project initialization workflow, dependency installation, and the default project structure created by the tool.

For information about running the generated application's CLI commands (dev, build, start), see [evershop CLI Commands](#9.2). For general project structure and package organization, see [Project Structure and Packages](#1.1).

## Overview

`create-evershop-app` is an npm package that provides a global CLI command for bootstrapping new Evershop applications. It handles:

- Project name validation and directory creation
- Installation of `@evershop/evershop` core package
- Installation of TypeScript and development dependencies
- Generation of initial configuration files
- Creation of sample extension and theme
- Execution of the Evershop installation setup

The tool is published as `create-evershop-app` on npm and can be invoked using `npx` or installed globally.

**Sources:** [packages/create-evershop-app/package.json:1-36](), [packages/create-evershop-app/README.md:1-6]()

## Package Entry Points

```mermaid
graph LR
    NPX["npx create-evershop-app"]
    BIN["index.js"]
    MAIN["createEverShopApp.js"]
    INIT["init()"]
    
    NPX --> BIN
    BIN --> MAIN
    MAIN --> INIT
    
    style BIN fill:#e3f2fd
    style MAIN fill:#fff3e0
```

**Package Configuration**

| Property | Value | Description |
|----------|-------|-------------|
| `name` | `create-evershop-app` | Package name on npm registry |
| `version` | `2.3.0` | Current package version |
| `bin` | `./index.js` | Binary entry point |
| `files` | `index.js`, `createEverShopApp.js`, `sample` | Published files |

**Sources:** [packages/create-evershop-app/package.json:2-16]()

## Command-Line Interface

The tool uses the `commander` package to provide a CLI interface with the following signature:

```
create-evershop-app <project-directory> [options]
```

### CLI Arguments and Options

```mermaid
graph TB
    subgraph "CLI Parsing"
        ARGS["commander.Command"]
        PROJ["<project-directory>"]
        VERBOSE["--verbose"]
        INFO["--info"]
    end
    
    subgraph "Validation"
        CHECK_NAME["checkAppName()"]
        VALIDATE["validateProjectName()"]
    end
    
    subgraph "Execution"
        CREATE["createApp()"]
    end
    
    ARGS --> PROJ
    ARGS --> VERBOSE
    ARGS --> INFO
    PROJ --> CHECK_NAME
    CHECK_NAME --> VALIDATE
    VALIDATE --> CREATE
    
    style ARGS fill:#e3f2fd
    style CREATE fill:#c8e6c9
```

| Option | Type | Description |
|--------|------|-------------|
| `<project-directory>` | Required argument | Name of the directory to create |
| `--verbose` | Flag | Print additional installation logs |
| `--info` | Flag | Print environment debug information |

**Sources:** [packages/create-evershop-app/createEverShopApp.js:22-48]()

### Project Name Validation

The `checkAppName()` function validates project names against npm package naming restrictions:

```mermaid
graph TD
    INPUT["Project Name Input"]
    VALIDATE["validateProjectName()"]
    CHECK_DIST{"name === 'dist'?"}
    CHECK_NPM{"validForNewPackages?"}
    CHECK_DEPS{"In dependency list?"}
    ERROR["Error: Invalid name"]
    PROCEED["Proceed with creation"]
    
    INPUT --> VALIDATE
    VALIDATE --> CHECK_DIST
    CHECK_DIST -->|Yes| ERROR
    CHECK_DIST -->|No| CHECK_NPM
    CHECK_NPM -->|No| ERROR
    CHECK_NPM -->|Yes| CHECK_DEPS
    CHECK_DEPS -->|Yes| ERROR
    CHECK_DEPS -->|No| PROCEED
    
    style ERROR fill:#ffcdd2
    style PROCEED fill:#c8e6c9
```

**Validation Rules:**
- Cannot be named `dist` (reserved for distribution files)
- Must satisfy npm package naming restrictions (via `validate-npm-package-name`)
- Cannot conflict with React dependencies: `react`, `react-dom`, `react-scripts`

**Sources:** [packages/create-evershop-app/createEverShopApp.js:367-413]()

## Project Initialization Workflow

### High-Level Execution Flow

```mermaid
graph TB
    START["init()"]
    VERSION["checkForLatestVersion()"]
    CREATE["createApp()"]
    INSTALL["install() - Core Dependencies"]
    DEV_DEPS["installDevDependencies()"]
    CONFIG["createConfigFile()"]
    EXTENSION["createSampleExtension()"]
    THEME["createSampleTheme()"]
    SETUP["setUpEverShop()"]
    COMPLETE["Project Ready"]
    
    START --> VERSION
    VERSION --> CREATE
    CREATE --> INSTALL
    INSTALL --> DEV_DEPS
    DEV_DEPS --> CONFIG
    CONFIG --> EXTENSION
    EXTENSION --> THEME
    THEME --> SETUP
    SETUP --> COMPLETE
    
    style START fill:#e3f2fd
    style INSTALL fill:#fff3e0
    style COMPLETE fill:#c8e6c9
```

**Sources:** [packages/create-evershop-app/createEverShopApp.js:22-104](), [packages/create-evershop-app/createEverShopApp.js:275-350]()

### Version Check and Update Warning

The initialization process checks if the user is running the latest version of `create-evershop-app`:

1. **Primary check**: HTTPS GET request to `https://registry.npmjs.org/-/package/create-evershop-app/dist-tags`
2. **Fallback check**: Execute `npm view create-evershop-app version` command
3. **Comparison**: Use `semver.lt()` to compare current version with latest
4. **Warning**: Display yellow warning if running outdated version

**Sources:** [packages/create-evershop-app/createEverShopApp.js:73-103](), [packages/create-evershop-app/createEverShopApp.js:659-680]()

## Directory and File Creation

### Initial Directory Setup

The `createApp()` function establishes the project directory structure:

```mermaid
graph TB
    subgraph "createApp() Steps"
        ROOT["path.resolve(name)"]
        ENSURE["fs.ensureDirSync(name)"]
        SAFE["isSafeToCreateProjectIn()"]
        PKG["Write package.json"]
        CHDIR["process.chdir(root)"]
    end
    
    ROOT --> ENSURE
    ENSURE --> SAFE
    SAFE --> PKG
    PKG --> CHDIR
    
    style PKG fill:#fff3e0
```

**Safety Check (isSafeToCreateProjectIn):**

The function ensures the target directory is safe for project creation by:
- Allowing only specific files (`.git`, `README.md`, `.gitignore`, etc.)
- Filtering out `.iml` IntelliJ IDEA module files
- Filtering out log files (`npm-debug.log`, `yarn-error.log`, `yarn-debug.log`)
- Rejecting creation if conflicts exist
- Removing error log files from previous installations

**Allowed Files:**

| File Pattern | Purpose |
|--------------|---------|
| `.DS_Store` | macOS system file |
| `.git` | Git repository |
| `.gitignore`, `.gitattributes` | Git configuration |
| `.hg`, `.hgcheck`, `.hgignore` | Mercurial VCS |
| `.idea` | JetBrains IDE configuration |
| `README.md`, `LICENSE` | Documentation |
| `docs` | Documentation directory |
| `.travis.yml`, `.gitlab-ci.yml` | CI configuration |

**Sources:** [packages/create-evershop-app/createEverShopApp.js:106-157](), [packages/create-evershop-app/createEverShopApp.js:420-489]()

### Generated package.json

The initial `package.json` created by the tool:

```json
{
  "name": "<appName>",
  "version": "0.1.0",
  "type": "module",
  "private": true,
  "scripts": {
    "setup": "evershop install",
    "start": "evershop start",
    "build": "evershop build",
    "dev": "evershop dev"
  }
}
```

**Key Properties:**
- `type: "module"` - Enables ES module syntax
- `private: true` - Prevents accidental npm publication
- Scripts delegate to the `evershop` CLI binary

**Sources:** [packages/create-evershop-app/createEverShopApp.js:120-135]()

## Dependency Installation

### Package Manager Detection

The tool supports both npm and Yarn package managers:

```mermaid
graph LR
    CHECK["isUsingYarn()"]
    ENV["process.env.npm_config_user_agent"]
    YARN["Use yarnpkg commands"]
    NPM["Use npm commands"]
    
    CHECK --> ENV
    ENV -->|Contains 'yarn'| YARN
    ENV -->|Otherwise| NPM
    
    style YARN fill:#2196f3
    style NPM fill:#ff9800
```

**Detection Logic:**
- Checks `process.env.npm_config_user_agent` for the string `'yarn'`
- Returns `true` if Yarn is detected, `false` for npm

**Sources:** [packages/create-evershop-app/createEverShopApp.js:16-18]()

### Core Dependencies Installation

The `install()` function handles production dependency installation:

```mermaid
graph TB
    subgraph "install() Function"
        ONLINE["checkIfOnline()"]
        PKG_MGR{"useYarn?"}
        YARN_CMD["yarnpkg add --exact"]
        NPM_CMD["npm install --save --save-exact"]
        SPAWN["spawn(command, args)"]
    end
    
    ONLINE --> PKG_MGR
    PKG_MGR -->|Yes| YARN_CMD
    PKG_MGR -->|No| NPM_CMD
    YARN_CMD --> SPAWN
    NPM_CMD --> SPAWN
    
    style YARN_CMD fill:#2196f3
    style NPM_CMD fill:#ff9800
```

**Installed Core Dependency:**

| Package | Version | Purpose |
|---------|---------|---------|
| `@evershop/evershop` | Latest | Core e-commerce platform |

**npm Installation Arguments:**
- `install` - Installation command
- `--no-audit` - Skip security audit (performance)
- `--save` - Save to dependencies
- `--save-exact` - Pin exact versions
- `--loglevel error` - Minimal output

**Yarn Installation Arguments:**
- `add` - Installation command
- `--exact` - Pin exact versions
- `--cwd <root>` - Specify working directory
- `--offline` (if offline) - Use local cache

**Sources:** [packages/create-evershop-app/createEverShopApp.js:159-211](), [packages/create-evershop-app/createEverShopApp.js:275-306]()

### Development Dependencies Installation

The `installDevDependencies()` function installs TypeScript tooling:

```mermaid
graph LR
    subgraph "Dev Dependencies"
        WATCHER["@parcel/watcher"]
        CONFIG["@types/config"]
        EXPRESS["@types/express"]
        NODE["@types/node"]
        PG["@types/pg"]
        REACT["@types/react"]
        EXECA["execa"]
        TS["typescript"]
    end
    
    style WATCHER fill:#fff3e0
    style TS fill:#fff3e0
```

**Development Dependencies Table:**

| Package | Purpose |
|---------|---------|
| `@parcel/watcher` | File system watching for hot reload |
| `@types/config` | TypeScript definitions for config package |
| `@types/express` | TypeScript definitions for Express.js |
| `@types/node` | TypeScript definitions for Node.js |
| `@types/pg` | TypeScript definitions for PostgreSQL client |
| `@types/react` | TypeScript definitions for React |
| `execa` | Process execution utility |
| `typescript` | TypeScript compiler |

**Sources:** [packages/create-evershop-app/createEverShopApp.js:213-273](), [packages/create-evershop-app/createEverShopApp.js:285-300]()

### Online Connectivity Check

The `checkIfOnline()` function determines internet connectivity:

```mermaid
graph TD
    YARN{"useYarn?"}
    SKIP["Return Promise.resolve(true)"]
    DNS["dns.lookup('registry.yarnpkg.com')"]
    SUCCESS{"Error?"}
    PROXY{"Has proxy?"}
    PROXY_DNS["dns.lookup(proxy.hostname)"]
    ONLINE["Online"]
    OFFLINE["Offline"]
    
    YARN -->|No| SKIP
    YARN -->|Yes| DNS
    DNS --> SUCCESS
    SUCCESS -->|No| ONLINE
    SUCCESS -->|Yes| PROXY
    PROXY -->|No| OFFLINE
    PROXY -->|Yes| PROXY_DNS
    PROXY_DNS --> ONLINE
    
    style ONLINE fill:#c8e6c9
    style OFFLINE fill:#ffcdd2
```

**Logic:**
- For npm: Always assumes online (returns `true`)
- For Yarn: Attempts DNS lookup of `registry.yarnpkg.com`
- If DNS fails and proxy is configured: Attempts DNS lookup of proxy hostname
- Returns `true` if connectivity confirmed, `false` otherwise

**Sources:** [packages/create-evershop-app/createEverShopApp.js:568-589]()

## Configuration File Generation

### config/default.json Structure

The `createConfigFile()` function generates the initial configuration:

```mermaid
graph TB
    subgraph "Configuration Schema"
        ROOT["config/default.json"]
        SHOP["shop"]
        SYSTEM["system"]
        
        LANG["language: 'en'"]
        CURR["currency: 'USD'"]
        
        EXT["extensions[]"]
        THEME["theme: 'sample'"]
        
        SAMPLE["Extension: sample"]
        ENABLED["enabled: true"]
        RESOLVE["resolve: 'extensions/sample'"]
    end
    
    ROOT --> SHOP
    ROOT --> SYSTEM
    SHOP --> LANG
    SHOP --> CURR
    SYSTEM --> EXT
    SYSTEM --> THEME
    EXT --> SAMPLE
    SAMPLE --> ENABLED
    SAMPLE --> RESOLVE
    
    style ROOT fill:#fff3e0
    style SYSTEM fill:#e3f2fd
```

**Generated Configuration:**

```json
{
  "shop": {
    "language": "en",
    "currency": "USD"
  },
  "system": {
    "extensions": [
      {
        "name": "sample",
        "resolve": "extensions/sample",
        "enabled": true
      }
    ],
    "theme": "sample"
  }
}
```

**Configuration Sections:**

| Section | Properties | Description |
|---------|-----------|-------------|
| `shop` | `language`, `currency` | Shop locale and currency settings |
| `system.extensions` | Array of extension objects | Enabled extensions configuration |
| `system.theme` | String | Active theme identifier |

**Sources:** [packages/create-evershop-app/createEverShopApp.js:610-637]()

## Sample Content Scaffolding

### Sample Extension Creation

The `createSampleExtension()` function copies the sample extension template:

```mermaid
graph LR
    SOURCE["__dirname/sample/extensions"]
    TARGET["<projectDir>/extensions"]
    COPY["fs.copy()"]
    
    SOURCE --> COPY
    COPY --> TARGET
    
    style SOURCE fill:#e3f2fd
    style TARGET fill:#c8e6c9
```

**Process:**
1. Resolves source directory: `path.resolve(__dirname, 'sample/extensions')`
2. Resolves target directory: `path.resolve(projectDir, 'extensions')`
3. Copies recursively using `fs.copy()` from `fs-extra`

**Sources:** [packages/create-evershop-app/createEverShopApp.js:639-647]()

### Sample Theme Creation

The `createSampleTheme()` function copies the sample theme template:

```mermaid
graph LR
    SOURCE["__dirname/sample/themes"]
    TARGET["<projectDir>/themes"]
    COPY["fs.copy()"]
    
    SOURCE --> COPY
    COPY --> TARGET
    
    style SOURCE fill:#e3f2fd
    style TARGET fill:#c8e6c9
```

**Process:**
1. Resolves source directory: `path.resolve(__dirname, 'sample/themes')`
2. Resolves target directory: `path.resolve(projectDir, 'themes')`
3. Copies recursively using `fs.copy()` from `fs-extra`

**Sources:** [packages/create-evershop-app/createEverShopApp.js:649-657]()

### Final Project Structure

After all scaffolding operations complete, the generated project has this structure:

```
<project-directory>/
├── config/
│   └── default.json          # Shop and system configuration
├── extensions/
│   └── sample/               # Sample extension from template
├── themes/
│   └── sample/               # Sample theme from template
├── node_modules/             # Installed dependencies
├── package.json              # Project manifest with scripts
└── package-lock.json         # Dependency lock file (if using npm)
```

## Evershop Setup Execution

### Running the Installation Setup

The `setUpEverShop()` function executes the initial Evershop installation:

```mermaid
graph TB
    SPAWN["spawn('npm', ['run', 'setup'])"]
    SCRIPT["Executes package.json script"]
    EVERSHOP["evershop install command"]
    DB["Database initialization"]
    SCHEMA["Schema migration"]
    ADMIN["Admin user creation"]
    COMPLETE["Setup complete"]
    
    SPAWN --> SCRIPT
    SCRIPT --> EVERSHOP
    EVERSHOP --> DB
    DB --> SCHEMA
    SCHEMA --> ADMIN
    ADMIN --> COMPLETE
    
    style SPAWN fill:#fff3e0
    style COMPLETE fill:#c8e6c9
```

**Execution Details:**
- Command: `npm run setup`
- Working directory: `<projectDir>`
- Stdio: `inherit` (shows output in terminal)
- Spawns child process using `cross-spawn`
- Returns Promise that resolves on exit code 0

**What `evershop install` Does:**
- Prompts for database connection details
- Creates PostgreSQL database schema
- Runs migration files to create tables
- Creates initial admin user account
- Initializes system settings

**Sources:** [packages/create-evershop-app/createEverShopApp.js:591-608]()

## Error Handling and Cleanup

### Installation Failure Recovery

```mermaid
graph TB
    ERROR["Installation Error"]
    LOG["Log error message"]
    KNOWN["knownGeneratedFiles list"]
    SCAN["fs.readdirSync(root)"]
    MATCH["Match against known files"]
    REMOVE["fs.removeSync()"]
    CHECK_EMPTY{"Directory empty?"}
    DELETE_DIR["Remove project directory"]
    ROLLBACK["Rollback complete"]
    
    ERROR --> LOG
    LOG --> KNOWN
    KNOWN --> SCAN
    SCAN --> MATCH
    MATCH --> REMOVE
    REMOVE --> CHECK_EMPTY
    CHECK_EMPTY -->|Yes| DELETE_DIR
    CHECK_EMPTY -->|No| ROLLBACK
    DELETE_DIR --> ROLLBACK
    
    style ERROR fill:#ffcdd2
    style ROLLBACK fill:#fff3e0
```

**Cleanup Process:**

When installation fails (caught in `run()` function's catch block):

1. **Log error**: Display error message and command that failed
2. **Remove known files**: Delete generated files from the list:
   - `package.json`
   - `node_modules`
   - `package-lock.json`
3. **Check remaining files**: Scan directory after cleanup
4. **Remove directory**: If empty after cleanup, remove the project directory
5. **Exit**: Terminate process with exit code 1

**Sources:** [packages/create-evershop-app/createEverShopApp.js:308-349]()

## Package Manager Utilities

### npm Version Validation

The `checkNpmVersion()` function ensures npm version compatibility:

```mermaid
graph TD
    EXEC["execSync('npm --version')"]
    PARSE["Parse version string"]
    COMPARE["semver.gte(version, '7.0.0')"]
    RESULT{"hasMinNpm?"}
    WARNING["Display update warning"]
    PROCEED["Continue installation"]
    
    EXEC --> PARSE
    PARSE --> COMPARE
    COMPARE --> RESULT
    RESULT -->|false| WARNING
    RESULT -->|true| PROCEED
    WARNING --> PROCEED
    
    style WARNING fill:#fff3e0
    style PROCEED fill:#c8e6c9
```

**Minimum Required Version:**
- npm >= 7.0.0 (required for workspaces feature)

**Behavior:**
- Executes `npm --version` command
- Trims output and compares using `semver.gte()`
- Displays yellow warning if version < 7.0.0
- Does not block installation on version mismatch

**Sources:** [packages/create-evershop-app/createEverShopApp.js:352-365]()

### npm Current Working Directory Check

The `checkThatNpmCanReadCwd()` function validates npm's working directory:

```mermaid
graph TD
    CWD["process.cwd()"]
    SPAWN["spawn.sync('npm', ['config', 'list'])"]
    PARSE["Parse output lines"]
    FIND["Find '; cwd = ' line"]
    EXTRACT["Extract npm's cwd"]
    COMPARE{"cwd === npmCWD?"}
    SUCCESS["Return true"]
    ERROR["Display error message"]
    
    CWD --> SPAWN
    SPAWN --> PARSE
    PARSE --> FIND
    FIND --> EXTRACT
    EXTRACT --> COMPARE
    COMPARE -->|Yes| SUCCESS
    COMPARE -->|No| ERROR
    
    style SUCCESS fill:#c8e6c9
    style ERROR fill:#ffcdd2
```

**Purpose:**
- Verifies npm process runs in the correct directory
- Detects Windows terminal shell misconfigurations
- Prevents cryptic installation failures

**Windows-Specific Fix:**
If mismatch detected on Windows, the tool suggests running registry commands to fix AutoRun configuration.

**Sources:** [packages/create-evershop-app/createEverShopApp.js:506-566]()

## Dependencies

### Runtime Dependencies

```mermaid
graph TB
    subgraph "Core Dependencies"
        BOXEN["boxen@^5.1.2"]
        CHALK["chalk@^4.1.2"]
        COMMANDER["commander@^9.4.1"]
        SPAWN["cross-spawn@^7.0.3"]
        FS["fs-extra@^10.0.0"]
        SEMVER["semver@^7.6.3"]
        VALIDATE["validate-npm-package-name@^4.0.0"]
    end
    
    subgraph "Usage"
        BOXEN --> UI["Terminal UI boxes"]
        CHALK --> COLOR["Colored console output"]
        COMMANDER --> CLI["Command-line parsing"]
        SPAWN --> PROC["Cross-platform process spawning"]
        FS --> FILE["Enhanced file operations"]
        SEMVER --> VER["Version comparison"]
        VALIDATE --> NAME["Package name validation"]
    end
    
    style BOXEN fill:#e3f2fd
    style CHALK fill:#e3f2fd
    style COMMANDER fill:#e3f2fd
```

**Dependency Table:**

| Package | Version | Purpose |
|---------|---------|---------|
| `boxen` | ^5.1.2 | Display styled boxes in terminal |
| `chalk` | ^4.1.2 | Terminal text colorization |
| `commander` | ^9.4.1 | CLI argument parsing |
| `cross-spawn` | ^7.0.3 | Cross-platform child process spawning |
| `fs-extra` | ^10.0.0 | Enhanced file system methods |
| `semver` | ^7.6.3 | Semantic version parsing and comparison |
| `validate-npm-package-name` | ^4.0.0 | npm package name validation |

**Sources:** [packages/create-evershop-app/package.json:27-35]()

## Usage Examples

### Basic Project Creation

```bash
# Using npx (recommended)
npx create-evershop-app my-store

# Using yarn
yarn create evershop-app my-store

# With verbose output
npx create-evershop-app my-store --verbose
```

### Expected Output Flow

1. **Version Check**: Validates running latest version
2. **Directory Creation**: Creates `my-store/` directory
3. **package.json Generation**: Writes initial project manifest
4. **Core Installation**: Installs `@evershop/evershop`
5. **Dev Dependencies**: Installs TypeScript and type definitions
6. **Config Generation**: Creates `config/default.json`
7. **Sample Content**: Copies sample extension and theme
8. **Setup Execution**: Runs `npm run setup` for database initialization

**Sources:** [packages/create-evershop-app/createEverShopApp.js:22-104]()

---

# Page: evershop CLI Commands

# evershop CLI Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [packages/create-evershop-app/README.md](packages/create-evershop-app/README.md)
- [packages/create-evershop-app/createEverShopApp.js](packages/create-evershop-app/createEverShopApp.js)
- [packages/create-evershop-app/package.json](packages/create-evershop-app/package.json)
- [packages/evershop/package.json](packages/evershop/package.json)
- [packages/evershop/src/modules/auth/migration/Version-1.0.1.js](packages/evershop/src/modules/auth/migration/Version-1.0.1.js)

</details>



This document provides a comprehensive reference for the `evershop` command-line interface (CLI) tool. The CLI provides commands for development, building, deployment, user management, and theme management operations.

For information about creating new Evershop applications, see [create-evershop-app](#9.1).

## Overview

The `evershop` CLI is the primary tool for managing Evershop applications. It is installed as a binary executable when the `@evershop/evershop` package is installed and provides commands for common development and administrative tasks.

The CLI binary is defined at [packages/evershop/package.json:11-13]() and resolves to the compiled JavaScript entry point at `dist/bin/evershop.js`.

**Sources:** [packages/evershop/package.json:11-13]()

## CLI Architecture

```mermaid
graph TB
    CLI["evershop CLI Binary<br/>(dist/bin/evershop.js)"]
    
    subgraph "Development Commands"
        DEV["dev<br/>(dist/bin/dev/index.js)"]
        BUILD["build<br/>(dist/bin/build/index.js)"]
        START["start<br/>(dist/bin/start/index.js)"]
    end
    
    subgraph "Admin Commands"
        USER_CREATE["user:create"]
        USER_PASS["user:changePassword"]
    end
    
    subgraph "Theme Commands"
        THEME_ACTIVE["theme:active"]
        THEME_CREATE["theme:create"]
        THEME_TWIZZ["theme:twizz"]
    end
    
    subgraph "Setup Command"
        INSTALL["install"]
    end
    
    CLI --> DEV
    CLI --> BUILD
    CLI --> START
    CLI --> USER_CREATE
    CLI --> USER_PASS
    CLI --> THEME_ACTIVE
    CLI --> THEME_CREATE
    CLI --> THEME_TWIZZ
    CLI --> INSTALL
    
    DEV --> APP["Application<br/>Development Server"]
    BUILD --> DIST["dist/<br/>Compiled Assets"]
    START --> PROD["Production<br/>Server"]
    INSTALL --> DB["PostgreSQL<br/>Database Setup"]
```

**Sources:** [packages/evershop/package.json:108-116](), [package.json:10-25]()

## Command Reference

### Development Commands

#### `evershop dev`

Starts the Evershop application in development mode with hot module reloading and automatic compilation.

**Usage:**
```bash
evershop dev
```

**Execution Path:**
- Entry point: [packages/evershop/package.json:110]()
- Resolves to: `node ./dist/bin/dev/index.js`

**Features:**
- Webpack dev middleware for client-side hot reloading
- Automatic TypeScript/JavaScript compilation with SWC
- Live reload on file changes
- Development-optimized builds (unminified)

**Sources:** [packages/evershop/package.json:110](), [package.json:11]()

---

#### `evershop build`

Compiles and bundles the Evershop application for production deployment.

**Usage:**
```bash
evershop build [options]
```

**Options:**

| Flag | Description |
|------|-------------|
| `--skip-minify` | Skip minification step for faster builds |

**Execution Path:**
- Entry point: [packages/evershop/package.json:112]()
- Resolves to: `node ./dist/bin/build/index.js`

**Build Process:**
1. Compiles TypeScript/JavaScript source files with SWC
2. Bundles client-side assets with Webpack
3. Processes SCSS files with PostCSS and Tailwind
4. Generates optimized production bundles
5. Creates separate chunks for admin and storefront

**Examples:**
```bash
# Standard production build
evershop build

# Fast build without minification
evershop build -- --skip-minify
```

**Sources:** [packages/evershop/package.json:112-113](), [package.json:13-14]()

---

#### `evershop start`

Starts the Evershop application in production mode using pre-built assets.

**Usage:**
```bash
evershop start [options]
```

**Options:**

| Flag | Description |
|------|-------------|
| `--debug` | Enable debug mode with additional logging |

**Execution Path:**
- Entry point: [packages/evershop/package.json:111]()
- Resolves to: `node ./dist/bin/start/index.js`

**Behavior:**
- Serves compiled assets from `dist/` directory
- Runs the Express application server
- Default port: 3000
- Requires PostgreSQL connection

**Examples:**
```bash
# Standard production start
evershop start

# Start with debug logging
evershop start --debug
```

**Sources:** [packages/evershop/package.json:111](), [package.json:12](), [package.json:22]()

---

### Setup and Installation

#### `evershop install`

Initializes the Evershop application by creating database schema, migrating tables, and seeding initial data.

**Usage:**
```bash
evershop install
```

**Execution Path:**
- Entry point: [package.json:15]()
- Called during project setup: [packages/create-evershop-app/createEverShopApp.js:591-608]()

**Installation Process:**
1. Connects to PostgreSQL database
2. Creates schema tables
3. Runs migration scripts from all modules
4. Seeds default configuration data
5. Creates initial admin user

**Sources:** [package.json:15](), [packages/create-evershop-app/createEverShopApp.js:591-608](), [packages/create-evershop-app/createEverShopApp.js:126-130]()

---

### User Management Commands

#### `evershop user:create`

Creates a new administrative user for accessing the Evershop admin panel.

**Usage:**
```bash
evershop user:create
```

**Interactive Prompts:**
- Email address
- Full name
- Password (with confirmation)

**Script Definition:**
[packages/evershop/package.json:114]()

**Sources:** [packages/evershop/package.json:114]()

---

#### `evershop user:changePassword`

Changes the password for an existing administrative user.

**Usage:**
```bash
evershop user:changePassword
```

**Interactive Prompts:**
- User email
- New password (with confirmation)

**Script Definition:**
[packages/evershop/package.json:115]()

**Sources:** [packages/evershop/package.json:115]()

---

### Theme Management Commands

#### `evershop theme:active`

Activates a theme by updating the system configuration.

**Usage:**
```bash
evershop theme:active [theme-name]
```

**Behavior:**
- Updates configuration to set active theme
- Theme must exist in `themes/` directory
- Requires application restart to take effect

**Sources:** [package.json:16]()

---

#### `evershop theme:create`

Scaffolds a new theme with the standard directory structure and template files.

**Usage:**
```bash
evershop theme:create [theme-name]
```

**Generated Structure:**
- Component templates
- SCSS stylesheets
- Configuration files
- Layout templates

**Sources:** [package.json:18]()

---

#### `evershop theme:twizz`

Manages the Twizz theme system (specific theme-related operations).

**Usage:**
```bash
evershop theme:twizz
```

**Sources:** [package.json:17]()

---

## Command Execution Flow

```mermaid
graph TB
    USER["User Terminal"]
    BIN["evershop Binary<br/>(packages/evershop/dist/bin/evershop.js)"]
    YARGS["Command Parser<br/>(yargs)"]
    
    subgraph "Command Handlers"
        DEV_HANDLER["dev Handler<br/>(dist/bin/dev/index.js)"]
        BUILD_HANDLER["build Handler<br/>(dist/bin/build/index.js)"]
        START_HANDLER["start Handler<br/>(dist/bin/start/index.js)"]
        INSTALL_HANDLER["install Handler"]
        USER_HANDLER["user Commands Handler"]
        THEME_HANDLER["theme Commands Handler"]
    end
    
    subgraph "Application Bootstrap"
        CONFIG["Load Configuration<br/>(config/default.json)"]
        MODULES["Load Modules"]
        DB["Connect PostgreSQL"]
        EXPRESS["Start Express Server"]
    end
    
    USER -->|"$ evershop [command]"| BIN
    BIN --> YARGS
    
    YARGS -->|"dev"| DEV_HANDLER
    YARGS -->|"build"| BUILD_HANDLER
    YARGS -->|"start"| START_HANDLER
    YARGS -->|"install"| INSTALL_HANDLER
    YARGS -->|"user:*"| USER_HANDLER
    YARGS -->|"theme:*"| THEME_HANDLER
    
    DEV_HANDLER --> CONFIG
    START_HANDLER --> CONFIG
    BUILD_HANDLER --> CONFIG
    
    CONFIG --> MODULES
    MODULES --> DB
    DB --> EXPRESS
```

**Sources:** [packages/evershop/package.json:11-13](), [packages/evershop/package.json:108-116]()

---

## Command Options and Flags

### Global Options

While not explicitly shown in the package.json files, the CLI commands support common options based on the script definitions:

| Option | Description | Applicable Commands |
|--------|-------------|---------------------|
| `--verbose` | Enable verbose output | All commands |
| `--debug` | Enable debug mode | `start` |
| `--skip-minify` | Skip asset minification | `build` |

**Sources:** [packages/create-evershop-app/createEverShopApp.js:30](), [package.json:14](), [package.json:22]()

---

## Package Scripts vs. CLI Commands

The Evershop CLI can be invoked in two ways:

### Via npm/yarn Scripts

From the project root, using package.json scripts:

```bash
npm run dev
npm run build
npm run start
npm run setup
npm run user:create
```

**Script Definitions:** [package.json:10-25]()

### Direct CLI Invocation

After installing `@evershop/evershop`, using the binary directly:

```bash
evershop dev
evershop build
evershop start
evershop install
evershop user:create
```

**Binary Entry Point:** [packages/evershop/package.json:11-13]()

```mermaid
graph LR
    subgraph "Package Scripts Method"
        NPM["npm run dev"]
        SCRIPT["package.json<br/>scripts.dev"]
        NODE1["node dist/bin/dev/index.js"]
    end
    
    subgraph "Direct CLI Method"
        CLI["evershop dev"]
        BIN["bin entry<br/>(package.json)"]
        NODE2["dist/bin/evershop.js"]
    end
    
    NPM --> SCRIPT
    SCRIPT --> NODE1
    
    CLI --> BIN
    BIN --> NODE2
    
    NODE1 -.->|"executes"| APP["Application Runtime"]
    NODE2 -.->|"delegates to"| NODE1
```

**Sources:** [package.json:10-25](), [packages/evershop/package.json:11-13](), [packages/evershop/package.json:108-116]()

---

## Compilation and Build Tooling

The CLI build command uses multiple tools for compilation:

### TypeScript Compilation

```mermaid
graph LR
    SRC["src/**/*.ts"]
    TSC["TypeScript Compiler<br/>(tsc)"]
    SWC["SWC Compiler<br/>(@swc/core)"]
    DIST["dist/**/*.js"]
    
    SRC --> TSC
    SRC --> SWC
    TSC --> DIST
    SWC --> DIST
    
    TSC -->|"generates"| TYPES["dist/**/*.d.ts<br/>(Type Definitions)"]
```

**Compilation Scripts:**

| Script | Tool | Purpose |
|--------|------|---------|
| `compile` | SWC | Fast compilation without type checking |
| `compile:tsc` | TypeScript | Full compilation with type definitions |

**Script Definitions:** [package.json:19-21]()

**SWC Configuration:** [packages/evershop/package.json:9]() (`.swcrc` file reference)

**Sources:** [package.json:19-21](), [packages/evershop/package.json:9](), [packages/evershop/package.json:109]()

---

## Database Migration Integration

The `evershop install` command executes migration scripts from all modules. Example migration structure:

**Migration File Example:**
[packages/evershop/src/modules/auth/migration/Version-1.0.1.js:1-24]()

This migration:
1. Drops legacy `user_token_secret` table
2. Creates `session` table for express-session
3. Adds indexes for performance

**Migration Pattern:**
- Located in `modules/*/migration/` directories
- Named with version pattern: `Version-X.Y.Z.js`
- Executed sequentially during installation
- Use `@evershop/postgres-query-builder` for queries

**Sources:** [packages/evershop/src/modules/auth/migration/Version-1.0.1.js:1-24]()

---

## CLI in Project Scaffolding

The `create-evershop-app` tool generates projects with CLI commands pre-configured:

**Generated package.json Scripts:**
[packages/create-evershop-app/createEverShopApp.js:125-130]()

```json
{
  "scripts": {
    "setup": "evershop install",
    "start": "evershop start",
    "build": "evershop build",
    "dev": "evershop dev"
  }
}
```

**Installation Flow:**
1. Create project directory
2. Generate package.json with scripts
3. Install `@evershop/evershop` dependency
4. Run `npm run setup` to initialize database
5. Developer can use `npm run dev` to start

**Sources:** [packages/create-evershop-app/createEverShopApp.js:125-130](), [packages/create-evershop-app/createEverShopApp.js:591-608]()

---

## Dependencies and Requirements

The CLI commands require:

### Runtime Dependencies

| Package | Purpose | Version |
|---------|---------|---------|
| `yargs` | CLI argument parsing | ^17.7.2 |
| `cross-spawn` | Cross-platform process spawning | ^7.0.6 |
| `execa` | Process execution utility | ^9.6.0 |
| `boxen` | Terminal box rendering | ^5.1.2 |
| `kleur` | Terminal coloring | 3.0.3 |

**Dependency List:** [packages/evershop/package.json:231](), [packages/evershop/package.json:168](), [packages/evershop/package.json:175](), [packages/evershop/package.json:163](), [packages/evershop/package.json:189]()

### Build Dependencies

| Package | Purpose | Version |
|---------|---------|---------|
| `@swc/cli` | SWC command-line interface | ^0.7.7 |
| `@swc/core` | SWC compiler core | ^1.11.29 |
| `webpack` | Module bundler | ^5.72.1 |
| `typescript` | TypeScript compiler | ^5.8.3 |

**Dependency List:** [packages/evershop/package.json:153-154](), [packages/evershop/package.json:226](), [packages/evershop/package.json:245]()

**Sources:** [packages/evershop/package.json:133-233]()