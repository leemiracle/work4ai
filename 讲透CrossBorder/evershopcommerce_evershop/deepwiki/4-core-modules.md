<!-- source: DeepWiki mcp.deepwiki.com · repo evershopcommerce/evershop · page 4 Core Modules · fetched 2026-11-17 -->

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

