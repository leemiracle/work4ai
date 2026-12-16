<!-- source: DeepWiki mcp.deepwiki.com · repo medusajs/medusa · page 2 Core Framework · fetched 2026-11-17 -->

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/medusa-payments-accounts.md](.changeset/medusa-payments-accounts.md)
- [integration-tests/modules/__tests__/payment/payment-providers.spec.ts](integration-tests/modules/__tests__/payment/payment-providers.spec.ts)
- [packages/cli/medusa-cli/src/create-cli.ts](packages/cli/medusa-cli/src/create-cli.ts)
- [packages/core/framework/src/config/types.ts](packages/core/framework/src/config/types.ts)
- [packages/core/framework/src/http/__fixtures__/mocks/index.ts](packages/core/framework/src/http/__fixtures__/mocks/index.ts)
- [packages/core/framework/src/http/__fixtures__/routers-middleware/middlewares.ts](packages/core/framework/src/http/__fixtures__/routers-middleware/middlewares.ts)
- [packages/core/framework/src/http/__fixtures__/routers/store/custom/route.ts](packages/core/framework/src/http/__fixtures__/routers/store/custom/route.ts)
- [packages/core/framework/src/http/__tests__/index.spec.ts](packages/core/framework/src/http/__tests__/index.spec.ts)
- [packages/core/framework/src/http/__tests__/middleware-file-loader.spec.ts](packages/core/framework/src/http/__tests__/middleware-file-loader.spec.ts)
- [packages/core/framework/src/http/__tests__/routes-loader.spec.ts](packages/core/framework/src/http/__tests__/routes-loader.spec.ts)
- [packages/core/framework/src/http/__tests__/routes-sorter.spec.ts](packages/core/framework/src/http/__tests__/routes-sorter.spec.ts)
- [packages/core/framework/src/http/__tests__/validate-body.spec.ts](packages/core/framework/src/http/__tests__/validate-body.spec.ts)
- [packages/core/framework/src/http/__tests__/validate-query.spec.ts](packages/core/framework/src/http/__tests__/validate-query.spec.ts)
- [packages/core/framework/src/http/index.ts](packages/core/framework/src/http/index.ts)
- [packages/core/framework/src/http/middleware-file-loader.ts](packages/core/framework/src/http/middleware-file-loader.ts)
- [packages/core/framework/src/http/middlewares/ensure-publishable-api-key.ts](packages/core/framework/src/http/middlewares/ensure-publishable-api-key.ts)
- [packages/core/framework/src/http/router.ts](packages/core/framework/src/http/router.ts)
- [packages/core/framework/src/http/routes-finder.ts](packages/core/framework/src/http/routes-finder.ts)
- [packages/core/framework/src/http/routes-loader.ts](packages/core/framework/src/http/routes-loader.ts)
- [packages/core/framework/src/http/routes-sorter.ts](packages/core/framework/src/http/routes-sorter.ts)
- [packages/core/framework/src/http/types.ts](packages/core/framework/src/http/types.ts)
- [packages/core/framework/src/http/utils/__tests__/get-query-config.spec.ts](packages/core/framework/src/http/utils/__tests__/get-query-config.spec.ts)
- [packages/core/framework/src/http/utils/__tests__/validate-query.spec.ts](packages/core/framework/src/http/utils/__tests__/validate-query.spec.ts)
- [packages/core/framework/src/http/utils/define-middlewares.ts](packages/core/framework/src/http/utils/define-middlewares.ts)
- [packages/core/framework/src/http/utils/field-filtering/index.ts](packages/core/framework/src/http/utils/field-filtering/index.ts)
- [packages/core/framework/src/http/utils/get-query-config.ts](packages/core/framework/src/http/utils/get-query-config.ts)
- [packages/core/framework/src/http/utils/refetch-entities.ts](packages/core/framework/src/http/utils/refetch-entities.ts)
- [packages/core/framework/src/http/utils/validate-body.ts](packages/core/framework/src/http/utils/validate-body.ts)
- [packages/core/framework/src/http/utils/validate-query.ts](packages/core/framework/src/http/utils/validate-query.ts)
- [packages/core/framework/src/types/container.ts](packages/core/framework/src/types/container.ts)
- [packages/core/types/src/common/common.ts](packages/core/types/src/common/common.ts)
- [packages/core/types/src/common/config-module.ts](packages/core/types/src/common/config-module.ts)
- [packages/core/utils/src/common/__tests__/define-config.spec.ts](packages/core/utils/src/common/__tests__/define-config.spec.ts)
- [packages/core/utils/src/common/container.ts](packages/core/utils/src/common/container.ts)
- [packages/core/utils/src/common/define-config.ts](packages/core/utils/src/common/define-config.ts)
- [packages/core/utils/src/common/index.ts](packages/core/utils/src/common/index.ts)
- [packages/core/utils/src/dal/mikro-orm/integration-tests/__fixtures__/database.ts](packages/core/utils/src/dal/mikro-orm/integration-tests/__fixtures__/database.ts)
- [packages/core/utils/src/modules-sdk/__tests__/build-query.spec.ts](packages/core/utils/src/modules-sdk/__tests__/build-query.spec.ts)
- [packages/core/utils/src/modules-sdk/build-query.ts](packages/core/utils/src/modules-sdk/build-query.ts)
- [packages/medusa/src/api/store/customers/query-config.ts](packages/medusa/src/api/store/customers/query-config.ts)
- [packages/medusa/src/api/store/return-reasons/query-config.ts](packages/medusa/src/api/store/return-reasons/query-config.ts)
- [packages/medusa/src/api/utils/validators.ts](packages/medusa/src/api/utils/validators.ts)
- [packages/medusa/src/commands/__tests__/run-scripts.spec.ts](packages/medusa/src/commands/__tests__/run-scripts.spec.ts)
- [packages/medusa/src/commands/db/generate.ts](packages/medusa/src/commands/db/generate.ts)
- [packages/medusa/src/commands/db/migrate.ts](packages/medusa/src/commands/db/migrate.ts)
- [packages/medusa/src/commands/db/rollback.ts](packages/medusa/src/commands/db/rollback.ts)
- [packages/medusa/src/commands/db/run-scripts.ts](packages/medusa/src/commands/db/run-scripts.ts)
- [packages/medusa/src/commands/db/sync-links.ts](packages/medusa/src/commands/db/sync-links.ts)
- [packages/medusa/src/commands/utils/index.ts](packages/medusa/src/commands/utils/index.ts)
- [packages/medusa/src/loaders/api.ts](packages/medusa/src/loaders/api.ts)
- [packages/medusa/src/loaders/index.ts](packages/medusa/src/loaders/index.ts)
- [packages/medusa/src/utils/__tests__/define-routes-config.spec.ts](packages/medusa/src/utils/__tests__/define-routes-config.spec.ts)
- [packages/medusa/src/utils/index.ts](packages/medusa/src/utils/index.ts)
- [packages/modules/payment/integration-tests/__tests__/loaders/providers.spec.ts](packages/modules/payment/integration-tests/__tests__/loaders/providers.spec.ts)
- [packages/modules/payment/src/loaders/providers.ts](packages/modules/payment/src/loaders/providers.ts)
- [packages/modules/payment/src/providers/payment-medusa/services/medusa-payments.ts](packages/modules/payment/src/providers/payment-medusa/services/medusa-payments.ts)
- [packages/modules/payment/src/providers/payment-medusa/types/index.ts](packages/modules/payment/src/providers/payment-medusa/types/index.ts)

</details>



The `@medusajs/framework` package forms the foundational layer of Medusa, providing the core infrastructure that enables Medusa's modular, composable commerce platform. It offers the runtime environment, Http server setup, dependency injection container, module system, workflow orchestration engine, and data access abstractions essential for building scalable, maintainable commerce applications.

For practical guides on building Medusa applications with this framework, see [Application Development](#3). For domain-specific commerce modules, refer to [Commerce Modules](#4).

---

## Purpose and Architecture

The Core Framework serves as the backbone composition layer in Medusa. It manages app startup, module loading, dependency injection, HTTP routing, workflow execution, data querying, and integration of cross-cutting infrastructure. Key responsibilities include:

- Loading and initializing modules using the `MedusaAppLoader` [packages/medusa/src/loaders/index.ts:1-25]().
- Managing dependency injection with `MedusaContainer` [packages/medusa/src/loaders/index.ts:11-16]().
- Hosting the HTTP Express server with middleware and route registration [packages/medusa/src/loaders/index.ts:117-131]().
- Orchestrating workflows via a pluggable workflow engine.
- Abstracting data access with MikroORM and cross-module Remote Query capabilities.
- Handling common infrastructure modules like logging, events, caching, authentication, and locking.

### High-Level Framework Component Diagram

```mermaid
graph TB
  subgraph "@medusajs/framework Foundation"
    Loader["MedusaAppLoader<br/>Application Bootstrapper"]
    Container["MedusaContainer<br/>Dependency Injection Container"]
    
    subgraph "Core Loaders"
      ConfigL["configLoader<br/>medusa-config.ts"]
      DbL["pgConnectionLoader<br/>PostgreSQL Connection"]
      HttpL["expressLoader<br/>Express HTTP Server"]
      WorkL["WorkflowLoader<br/>Workflow Registration"]
    end
    
    subgraph "Infrastructure Modules"
      Logger["Logger<br/>Winston-based or Standard"]
      Events["EventBus<br/>Local and Redis Implementations"]
      Cache["Caching Modules<br/>InMemory/Redis"]
      Auth["Authentication<br/>JWT, MFA, etc."]
    end
  end
  
  Loader --> ConfigL & DbL & HttpL & WorkL
  ConfigL --> Container
  HttpL --> Container
  WorkL --> Container
  Container --> Logger & Events & Cache & Auth
```

**Sources:** [packages/medusa/src/loaders/index.ts:1-131]()

---

## Application Lifecycle

The framework follows a systematic initialization sequence when starting a Medusa app:

1. **Configuration resolution** with `defineConfig()` loads and normalizes settings from `medusa-config.ts` [packages/core/utils/src/common/define-config.ts:76-95]().

2. **Feature flags** and policies load early to influence runtime behavior [packages/medusa/src/loaders/index.ts:133-137]().

3. **Database connection** is established with PostgreSQL via MikroORM layers [packages/medusa/src/loaders/index.ts:157-159]().

4. **Modules** are resolved and merged from plugins and project modules [packages/medusa/src/loaders/index.ts:180-203]().

5. **Links** (cross-module relations) are loaded to prepare the query system [packages/medusa/src/loaders/index.ts:187-191]().

6. **Search indexes** are seeded or migrated if enabled [packages/medusa/src/loaders/index.ts:193-196]().

7. **Workflows** and steps are registered dynamically [packages/medusa/src/loaders/index.ts:210-213]().

8. **Event subscribers and jobs** are loaded to handle asynchronous event processing and scheduled tasks [packages/medusa/src/loaders/index.ts:51-83]().

9. **HTTP Express server** is bootstrapped, middleware and API routes are mounted [packages/medusa/src/loaders/index.ts:102-131]().

10. **Application readiness hooks** run for final initialization and startup logic.

### Bootstrapping Sequence Diagram

```mermaid
graph TB
  Start["medusa develop / medusa start"] --> Init["initializeContainer()<br/>featureFlagsLoader()"]
  Init --> LoadConfig["configLoader()<br/>defineConfig()"]
  LoadConfig --> DbConn["pgConnectionLoader()<br/>PostgreSQL Connection"]
  
  DbConn --> AppLoad["MedusaAppLoader.load()<br/>Modules & Links"]
  AppLoad --> WorkLoad["WorkflowLoader.load()<br/>Workflows & Steps"]
  WorkLoad --> SubLoad["SubscriberLoader.load()<br/>Event Handlers"]
  
  SubLoad --> JobLoad["JobLoader.load()<br/>Scheduled Tasks"]
  JobLoad --> Entry["loadEntrypoints()<br/>expressLoader() & apiLoader()"]
  Entry --> Ready["Application Start<br/>onApplicationStart()"]
```

**Sources:** [packages/medusa/src/loaders/index.ts:133-234](), [packages/core/utils/src/common/define-config.ts:76-95]()

---

## Core Subsystems Overview

### Module System

Medusa's Module System enables encapsulated domain logic within isolated, composable modules. Each module includes data models, services, and APIs scoped to that domain area.

- **Modules** are defined with unique keys and loaded as plugins [packages/medusa/src/loaders/index.ts:180-203]().
- The configuration layer merges modules from the project and plugins via `defineConfig` [packages/core/utils/src/common/define-config.ts:76-95]() to build the module registry.
- Modules can declare data models, service providers, and expose API routes.
- Dedicated infrastructure modules provide fundamental services like caching, locking, event bus, and notifications.
  
See [Module System and Architecture](#2.1) for an in-depth explanation.

**Sources:** [packages/medusa/src/loaders/index.ts:180-203](), [packages/core/utils/src/common/define-config.ts:76-95]()

---

### Workflow Engine

Medusa's Workflow Engine provides orchestration of multi-step business logic with transactional behavior and compensation.

- Workflows are declared with `createWorkflow` and steps with `createStep` APIs, supporting invoke/compensate semantics.
- The `TransactionOrchestrator` manages execution lifecycle, rollback, and concurrency control.
- The framework comes with in-memory (default) and Redis-based engines for distributed production setups.
- `WorkflowLoader` scans and registers user or plugin-defined workflows [packages/medusa/src/loaders/index.ts:210-213]().
  
For comprehensive details, see [Workflow Engine and Orchestration](#2.2).

**Sources:** [packages/medusa/src/loaders/index.ts:210-213](), [packages/core/utils/src/common/__tests__/define-config.spec.ts:176-178]()

---

### Data Access Layer

The Core Framework abstracts data access primarily through:

- **MikroORM** as the ORM layer managing PostgreSQL connections [packages/medusa/src/loaders/index.ts:157-158]().
- **Data Model Language (DML)** for declarative entity definitions and migration generation (covered in [Data Modeling with DML](#2.3)).
- **Module Links and Cross-Module Queries** using the Remote Joiner pattern and `defineLink()` to declaratively express relationships across modules.
- `LinkLoader` scans and loads link definitions at startup to prepare cross-module joining capabilities [packages/medusa/src/loaders/index.ts:187-191]().
- Remote querying services enable seamless querying across module boundaries using the `REMOTE_QUERY` container registration [packages/medusa/src/loaders/index.ts:152-155]().
  
This layered data abstraction provides flexibility and separation of concerns between modules and data stores.

See [Data Modeling with DML](#2.3) and [Module Links and Query System](#2.4) for details.

**Sources:** [packages/medusa/src/loaders/index.ts:152-191](), [packages/medusa/src/loaders/index.ts:4-5]()

---

## HTTP Layer and Request Routing

Medusa hosts an Express-based HTTP server configured by the framework's `expressLoader` [packages/medusa/src/loaders/index.ts:118-121]().

- Each incoming request receives a scoped dependency injection container and a unique request id [packages/medusa/src/loaders/index.ts:102-106]().
- Request context data such as IP address is automatically attached for logging and policy enforcement [packages/medusa/src/loaders/index.ts:109-115]().
- CORS policies for the admin, store, and auth APIs are configured using project configuration [packages/core/utils/src/common/__tests__/define-config.spec.ts:188-201]().
- Routes are organized by prefixes for separation:
  
| Route Prefix | Purpose                    | Default Port |
|--------------|----------------------------|--------------|
| `/admin/*`   | Admin dashboard API         | 9000 [packages/medusa/src/commands/start.ts:215]() |
| `/store/*`   | Storefront public API       | 9000 [packages/medusa/src/commands/start.ts:215]() |
| `/auth/*`    | Authentication and identity | 9000 [packages/medusa/src/commands/start.ts:215]() |

- Middleware stacks include authentication, authorization policies, error handlers, and body parsing.
- The HTTP router wraps handlers for telemetry and permission checks dynamically [packages/core/framework/src/http/router.ts]().

**Sources:** [packages/medusa/src/loaders/index.ts:102-131](), [packages/medusa/src/commands/start.ts:214-216](), [packages/core/utils/src/common/__tests__/define-config.spec.ts:188-201]()

---

## Dependency Injection Container

The framework uses the `MedusaContainer` for inversion of control and service resolution across modules and infrastructure [packages/medusa/src/loaders/index.ts:11-16](). Key container registrations include:

- `ContainerRegistrationKeys.LOGGER`: Central logger instance [packages/medusa/src/loaders/index.ts:152-154]().
- `ContainerRegistrationKeys.CONFIG_MODULE`: The loaded project + modules configuration [packages/medusa/src/loaders/index.ts:175-178]().
- `ContainerRegistrationKeys.PG_CONNECTION`: Shared PostgreSQL database connection [packages/medusa/src/loaders/index.ts:226-230]().
- `ContainerRegistrationKeys.REMOTE_QUERY`: Service providing cross-module remote query capabilities [packages/medusa/src/loaders/index.ts:152-155]().

Modules and plugins register services and repositories in this container during bootstrapping to enable dependency injection throughout the framework.

**Sources:** [packages/medusa/src/loaders/index.ts:151-178]()

---

## Configuration System

Medusa applications are configured via a `medusa-config.ts` file parsed using the `defineConfig` utility function [packages/core/utils/src/common/define-config.ts:76-95]().

The configuration object includes:

| Configuration Property | Type | Purpose |
|-----------------------|------|---------|
| `projectConfig`        | `ProjectConfig` | Database connection, HTTP, and worker parameters |
| `admin`                | `AdminOptions`  | Admin dashboard URL path and upload limits [packages/core/types/src/common/config-module.ts:41-141]() |
| `modules`              | `InputConfigModules` | Module registration and resolution details |
| `featureFlags`         | `Record<string, boolean>` | Toggles for experimental or optional features |
| `plugins`              | `Array<PluginDeclaration>` | Additional plugin registrations |

The `defineConfig` function merges user configuration with sensible defaults and resolves imports to absolute paths or modules [packages/core/utils/src/common/define-config.ts:76-95]().

**Sources:** [packages/core/utils/src/common/define-config.ts:76-95](), [packages/core/types/src/common/config-module.ts:41-141]()

---

# Linking Natural Language Concepts to Code Entities

## Medusa Core Components and Corresponding Code Entities

```mermaid
flowchart TB
  Config["Application Configuration"] -->|Processed by| defineConfig["defineConfig() - packages/core/utils/src/common/define-config.ts"]

  defineConfig --> ConfigModule["ConfigModule Object"]

  ConfigModule --> ModuleReg["Module Registry"]
  ModuleReg -->|Loaded/merged by| MedusaAppLoader["MedusaAppLoader - packages/medusa/src/loaders/index.ts:180-203"]
  MedusaAppLoader --> Container["MedusaContainer - DI Container"]
  Container --> Logger["Logger Service - ContainerRegistrationKeys.LOGGER"]
  Container --> PGConn["PG Connection - ContainerRegistrationKeys.PG_CONNECTION"]
  Container --> RemoteQuery["RemoteQuery Service - ContainerRegistrationKeys.REMOTE_QUERY"]

  ModuleReg --> Links["Module Links (cross-module relations) - LinkLoader - packages/medusa/src/loaders/index.ts:187-191"]

  Container --> WorkflowLoader["WorkflowLoader - packages/medusa/src/loaders/index.ts:210-213"]
  WorkflowLoader --> Workflows["Workflow Definitions & Steps"]

  Container --> HttpLoader["expressLoader - packages/medusa/src/loaders/index.ts:118-121"]
  HttpLoader --> ExpressApp["Express HTTP Server Instance"]

  MedusaAppLoader --> SubLoader["SubscriberLoader - Event Handlers"]
  MedusaAppLoader --> JobLoader["JobLoader - Background Jobs"]
```

## Conceptual Entities to Runtime Components

```mermaid
flowchart TB
  ModSys["Module System"] --> MedusaService["MedusaService (service classes)"]
  MedusaService --> Container

  WorkflowSys["Workflow Engine"] --> createWorkflow["createWorkflow()/createStep()"]
  WorkflowSys --> TransactionOrchestrator["TransactionOrchestrator"]

  DataModel["Data Modeling (DML)"] --> modelDefine["model.define()"]
  DataModel --> MigrationTool["Migration Pipeline"]

  QuerySys["Query & Links System"] --> defineLink["defineLink()"]
  QuerySys --> RemoteJoiner["Remote Joiner Pattern"]

  SearchSys["Search Module & Index Engine"] --> ISearchModuleService["ISearchModuleService Interface"]
  SearchSys --> SearchProviders["Medusa/Postgres Search Providers"]

  ConfigSys["Configuration System"] --> defineConfig["defineConfig()"]
```

---

## Summary

The Core Framework is the essential infrastructure layer enabling Medusa’s:

- Modular architecture through its Module System.
- Complex business process handling with Workflow Engine.
- Declarative data modeling using DML and migration tooling.
- Cross-module, composable query system via Links and Remote Joiner.
- Built-in Search and Indexing platform for optimized querying.
- HTTP server and middleware ecosystem supporting APIs and admin interface.
- Dependency injection container centralizing services and resource management.
- Configuration system unifying app and module setup.

This high-level overview summarizes `@medusajs/framework` and directs to child pages for detailed explorations of each subsystem:

- [Module System and Architecture](#2.1)
- [Workflow Engine and Orchestration](#2.2)
- [Data Modeling with DML](#2.3)
- [Module Links and Query System](#2.4)
- [Search Module and Index Engine](#2.5)

---

**Sources:**  
- [packages/medusa/src/loaders/index.ts:1-215]()  
- [packages/core/utils/src/common/define-config.ts:71-103]()  
- [packages/core/framework/src/http/router.ts:1-225]()  
- [packages/core/types/src/common/config-module.ts:37-141]()

---

