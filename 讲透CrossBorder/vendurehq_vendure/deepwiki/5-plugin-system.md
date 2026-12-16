<!-- source: DeepWiki mcp.deepwiki.com · repo vendurehq/vendure · page 5 Plugin System · fetched 2026-11-17 -->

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

