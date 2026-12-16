<!-- source: DeepWiki mcp.deepwiki.com · repo vendurehq/vendure · page 2 Core Backend · fetched 2026-11-17 -->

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

