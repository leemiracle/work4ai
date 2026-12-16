<!-- source: DeepWiki mcp.deepwiki.com · repo medusajs/medusa · page 4 Commerce Modules · fetched 2026-11-17 -->

# Commerce Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/modules/api-key/package.json](packages/modules/api-key/package.json)
- [packages/modules/auth/package.json](packages/modules/auth/package.json)
- [packages/modules/cart/package.json](packages/modules/cart/package.json)
- [packages/modules/currency/package.json](packages/modules/currency/package.json)
- [packages/modules/fulfillment/package.json](packages/modules/fulfillment/package.json)
- [packages/modules/pricing/package.json](packages/modules/pricing/package.json)
- [packages/modules/product/package.json](packages/modules/product/package.json)
- [packages/modules/promotion/package.json](packages/modules/promotion/package.json)
- [packages/modules/region/package.json](packages/modules/region/package.json)
- [packages/modules/sales-channel/package.json](packages/modules/sales-channel/package.json)
- [packages/modules/store/package.json](packages/modules/store/package.json)
- [packages/modules/tax/package.json](packages/modules/tax/package.json)
- [packages/modules/user/package.json](packages/modules/user/package.json)
- [packages/modules/workflow-engine-inmemory/package.json](packages/modules/workflow-engine-inmemory/package.json)

</details>



Commerce Modules are the domain-specific packages in Medusa that implement core e-commerce business logic. Each module encapsulates a distinct area of commerce functionality—such as products, carts, orders, payments—and operates as an isolated unit with its own data models, services, and business rules.

This page provides a high-level overview of the built-in commerce modules that handle e-commerce domain logic, including the first-party plugins that extend Medusa’s core capabilities. For detailed technical information on the underlying module framework, see [Module System and Architecture](#2.1). Workflow coordination across modules is managed by the orchestration engine described in [Workflow Engine and Orchestration](#2.2).

---

## Purpose and Scope

Commerce Modules serve three primary functions:

1. **Domain Encapsulation:** Each commerce module owns a well-defined business domain. For example, the `Product` module owns product catalog logic, whereas the `Cart` module manages shopping cart workflows [packages/modules/product/package.json:2-48](), [packages/modules/cart/package.json:2-48]().

2. **Service Layer:** Modules expose encapsulated service APIs—based on the `MedusaService` factory—for CRUD operations and domain-specific business processes [packages/core/framework/package.json:38-39]().

3. **Cross-Module Integration:** Modules interact via framework primitives such as Module Links, Remote Queries, and Event Bus events, enabling loose coupling and extensibility [packages/medusa/package.json:74-112]().

These modules are implemented as separate npm packages inside the `packages/modules/` directory and are registered as dependencies in the main Medusa package [packages/medusa/package.json:62-112]().

---

## Architecture Overview

Medusa's commerce modules layer sits between the API and the data persistence layers and collaborates with the workflow engine and integration layers for a modular, scalable architecture.

### System Architecture Diagram

```mermaid
graph TB
    subgraph "API Layer"
        AdminAPI["Admin API<br/>/admin/*"]
        StoreAPI["Store API<br/>/store/*"]
    end

    subgraph "Workflow Orchestration"
        Workflows["Workflows<br/>@medusajs/core-flows"]
    end

    subgraph "Commerce Modules Layer"
        subgraph "Core Commerce"
            Cart["@medusajs/cart<br/>CartModuleService"]
            Order["@medusajs/order<br/>OrderModuleService"]
            Product["@medusajs/product<br/>ProductModuleService"]
            Store["@medusajs/store<br/>StoreModuleService"]
        end

        subgraph "Pricing & Promotions"
            Pricing["@medusajs/pricing<br/>PricingModuleService"]
            Promotion["@medusajs/promotion<br/>PromotionModuleService"]
            Tax["@medusajs/tax<br/>TaxModuleService"]
        end

        subgraph "Fulfillment & Logistics"
            Inventory["@medusajs/inventory<br/>InventoryModuleService"]
            Fulfillment["@medusajs/fulfillment<br/>FulfillmentModuleService"]
            StockLocation["@medusajs/stock-location<br/>StockLocationModuleService"]
        end

        subgraph "Utilities"
            Currency["@medusajs/currency<br/>CurrencyModuleService"]
            Region["@medusajs/region<br/>RegionModuleService"]
            User["@medusajs/user<br/>UserModuleService"]
            Auth["@medusajs/auth<br/>AuthModuleService"]
            ApiKey["@medusajs/api-key<br/>ApiKeyModuleService"]
        end
    end

    subgraph "Integration Layer"
        ModuleLinks["Module Links<br/>@medusajs/link-modules"]
        RemoteQuery["Remote Query<br/>@medusajs/index"]
        EventBus["Event Bus<br/>@medusajs/event-bus-local / redis"]
    end

    subgraph "Data Layer"
        DB[("PostgreSQL<br/>DML Entities")]
    end

    AdminAPI --> Workflows
    StoreAPI --> Workflows
    Workflows --> Cart & Order & Product & Store & Pricing & Promotion & Tax & Inventory & Fulfillment & StockLocation & Currency & Region & User & Auth & ApiKey

    Cart & Order & Product & Store & Pricing & Promotion & Tax & Inventory & Fulfillment & StockLocation & Currency & Region & User & Auth & ApiKey --> ModuleLinks
    RemoteQuery --> ModuleLinks

    Cart & Order --> EventBus
    Order & Fulfillment --> EventBus

    Cart & Order & Product & Pricing & Promotion & Tax & Inventory & Fulfillment & StockLocation & Currency & Region & User & Auth & ApiKey --> DB
```

**Sources:**  
[packages/medusa/package.json:62-112](),  
[packages/modules/cart/package.json:2-48](),  
[packages/modules/product/package.json:2-48](),  
[packages/modules/auth/package.json:2-57](),  
[packages/modules/promotion/package.json:2-49](),  
[packages/modules/pricing/package.json:2-48](),  
[packages/modules/tax/package.json:2-48](),  
[packages/modules/user/package.json:2-51](),  
[packages/modules/region/package.json:2-48](),  
[packages/modules/store/package.json:2-48](),  
[packages/modules/api-key/package.json:2-48](),  
[packages/modules/cart/package.json:2-48]()

---

## Commerce Module Catalog

Below is a high-level categorization of the key built-in commerce modules, organized by their area of responsibility.

### Core Commerce Modules

| Module | Package | Description |
|---|---|---|
| Cart | `@medusajs/cart` | Manages shopping cart creation, item additions, cart state updates, and checkout transitions [packages/modules/cart/package.json:2-48](). |
| Product | `@medusajs/product` | Handles product catalog management including variants, options, collections, and categories [packages/modules/product/package.json:2-48](). |
| Order | `@medusajs/order` | Manages order lifecycle events including order creation, returns, claims, and exchanges. | 
| Store | `@medusajs/store` | Stores global configuration for the e-commerce store environment [packages/modules/store/package.json:2-48](). |

### Pricing and Promotions

| Module | Package | Description |
|---|---|---|
| Pricing | `@medusajs/pricing` | Computes pricing contexts, applies price rules, manages price lists, and integrates pricing strategies [packages/modules/pricing/package.json:2-48](). |
| Promotion | `@medusajs/promotion` | Supports marketing promotions, discount rules (standard and buy-get), campaigns with budget tracking, and promotion application policies [packages/modules/promotion/package.json:2-49](). |
| Tax | `@medusajs/tax` | Integrates tax calculation providers and walks through tax calculation workflows [packages/modules/tax/package.json:2-48](). |

### Logistics and Fulfillment

| Module | Package | Description |
|---|---|---|
| Inventory | `@medusajs/inventory` | Tracks stock inventory across locations and manages allocations. |
| Fulfillment | `@medusajs/fulfillment` | Interfaces with shipping providers for fulfillment processes. |
| Stock Location | `@medusajs/stock-location` | Manages warehouses and physical inventory locations. |

### User and Access Control Modules

| Module | Package | Description |
|---|---|---|
| Auth | `@medusajs/auth` | Handles authentication identities, actor types, MFA factors, JWT/session management, and auth-related API routes [packages/modules/auth/package.json:2-57](). |
| User | `@medusajs/user` | Manages user entities including roles, profiles, and security. |
| API Key | `@medusajs/api-key` | Manages API keys for external access to the Medusa backend. |

### Regional and Currency Support

| Module | Package | Description |
|---|---|---|
| Region | `@medusajs/region` | Supports multi-region configurations including currency, tax, and shipping zones. |
| Currency | `@medusajs/currency` | Manages currencies, exchange rates, and formatting rules. |

---

## Cross-Module Communication

While commerce modules are implemented as isolated units, Medusa provides three key infrastructure mechanisms that enable them to compose a unified e-commerce system:

### 1. Module Links

Module Links define persistent relationships between entities across modules (e.g., linking a `ProductVariant` from the Product module to an `InventoryItem` in the Inventory module). This supports referential integrity at runtime and in the database schema and is handled by the `@medusajs/link-modules` package.

### 2. Remote Queries

The `@medusajs/index` package provides optimized query functions allowing retrieval of linked data across module boundaries in a single request, preventing excessive round trips or complex client aggregation logic.

### 3. Event Bus and Subscribers

Modules emit domain events on the Event Bus, to which other modules or custom subscribers can listen. This event-driven architecture supports side effects, async workflows, and reactive integrations. The Event Bus supports local and Redis-backed implementations for scalability.

---

## Module Structure and Data Modeling

Each Commerce Module follows a consistent code structure, defining data entities using Medusa's Data Model Language (DML) and exposing exposed domain logic via the standardized `MedusaService` factory.

### Code-to-System Mapping: Module Structure

```mermaid
graph LR
    subgraph "Module Code Structure"
        DML["DML Entity Definitions<br/>model.define()"]
        Service["MedusaService<br/>@medusajs/framework"]
    end

    subgraph "System Infrastructure"
        Container["MedusaContainer<br/>Dependency Injection"]
        Migration["DB Migration<br/>medusa db:migrate"]
    end

    DML --> Migration
    Service --> Container
```

This modular approach ensures each domain model and domain service is cleanly encapsulated, easier to maintain, and independently testable.

---

## First-Party Plugins and Extended Commerce Modules

Medusa supports plugin modules that extend or add commerce capabilities beyond core modules. Examples include:

- **Draft Orders plugin**: Allows creating draft orders in the admin interface.
- **Loyalty plugin**: Implements store credit and gift card functionality.

These plugins follow the same module conventions and are a natural extension to the core commerce modules. For details, see [Plugins: Draft Orders and Loyalty](#4.8).

---

## Detailed Module Guides (Child Pages)

For comprehensive technical details, refer to the following child pages focused on major commerce domains:

* **[Cart and Checkout System](#4.1)** — Detailed coverage of cart lifecycle workflows, payment collection, shipping methods, tax calculation, inventory checks, and cart-to-order conversion.
* **[Product Catalog and Variants](#4.2)** — Covers product management including variants, options, collections, categories, and CSV bulk import/export workflow.
* **[Promotions and Campaigns](#4.3)** — Explains promotion types, promotion rules, application methods, campaign management, and admin UI.
* **[Orders, Returns, and Fulfillment](#4.4)** — Details order lifecycle management, fulfillment processing, returns, claims, exchanges, and draft order handling.
* **[Payment Processing](#4.5)** — Covers payment collections, payment sessions, payment providers (e.g., Stripe), authorization/capture flows, refunds, and webhook handling.
* **[Pricing and Tax Calculation](#4.6)** — Explains price lists, pricing contexts, price rules, tax provider integration, and the pricing service.
* **[Authentication, Users, and Access Control](#4.7)** — Covers authentication mechanisms, user management, MFA, JWT/session, and RBAC.
* **[Plugins: Draft Orders and Loyalty](#4.8)** — Details first-party plugin architectures for draft orders and loyalty features.

---

# Summary

Medusa's Commerce Modules form the core domain logic implementing the different commerce areas in a modular, extensible manner. They are designed to be independent yet coordinated seamlessly through the framework's event bus, module links, and remote queries, enabling developers to compose and extend commerce workflows confidently while maintaining clear domain boundaries.

---

**Sources:**  
[packages/medusa/package.json:62-112](),  
[packages/modules/cart/package.json:2-48](),  
[packages/modules/product/package.json:2-48](),  
[packages/modules/auth/package.json:2-57](),  
[packages/modules/promotion/package.json:2-49](),  
[packages/modules/pricing/package.json:2-48](),  
[packages/modules/tax/package.json:2-48](),  
[packages/modules/user/package.json:2-51](),  
[packages/modules/region/package.json:2-48](),  
[packages/modules/store/package.json:2-48](),  
[packages/modules/api-key/package.json:2-48](),  
[packages/modules/cart/package.json:2-48]()

---

