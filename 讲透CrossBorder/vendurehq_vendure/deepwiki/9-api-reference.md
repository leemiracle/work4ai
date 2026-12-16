<!-- source: DeepWiki mcp.deepwiki.com · repo vendurehq/vendure · page 9 API Reference · fetched 2026-11-17 -->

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

