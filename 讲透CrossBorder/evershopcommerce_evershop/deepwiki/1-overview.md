<!-- source: DeepWiki mcp.deepwiki.com · repo evershopcommerce/evershop · page 1 Overview · fetched 2026-11-17 -->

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

