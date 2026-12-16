<!-- source: DeepWiki mcp.deepwiki.com · repo vendurehq/vendure · page 3 GraphQL APIs · fetched 2026-11-17 -->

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

