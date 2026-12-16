<!-- source: DeepWiki mcp.deepwiki.com · repo medusajs/medusa · page 3 Application Development · fetched 2026-11-17 -->

# Application Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [www/apps/book/app/learn/customization/customize-admin/route/page.mdx](www/apps/book/app/learn/customization/customize-admin/route/page.mdx)
- [www/apps/book/app/learn/customization/customize-admin/widget/page.mdx](www/apps/book/app/learn/customization/customize-admin/widget/page.mdx)
- [www/apps/book/app/learn/customization/extend-features/define-link/page.mdx](www/apps/book/app/learn/customization/extend-features/define-link/page.mdx)
- [www/apps/book/app/learn/customization/extend-features/extend-create-product/page.mdx](www/apps/book/app/learn/customization/extend-features/extend-create-product/page.mdx)
- [www/apps/book/app/learn/customization/extend-features/query-linked-records/page.mdx](www/apps/book/app/learn/customization/extend-features/query-linked-records/page.mdx)
- [www/apps/book/app/learn/fundamentals/admin/environment-variables/page.mdx](www/apps/book/app/learn/fundamentals/admin/environment-variables/page.mdx)
- [www/apps/book/app/learn/fundamentals/admin/tips/page.mdx](www/apps/book/app/learn/fundamentals/admin/tips/page.mdx)
- [www/apps/book/app/learn/fundamentals/api-routes/override/page.mdx](www/apps/book/app/learn/fundamentals/api-routes/override/page.mdx)
- [www/apps/book/app/learn/fundamentals/environment-variables/page.mdx](www/apps/book/app/learn/fundamentals/environment-variables/page.mdx)
- [www/apps/book/app/learn/fundamentals/workflows/workflow-hooks/page.mdx](www/apps/book/app/learn/fundamentals/workflows/workflow-hooks/page.mdx)
- [www/apps/book/app/learn/storefront-development/page.mdx](www/apps/book/app/learn/storefront-development/page.mdx)
- [www/apps/resources/app/commerce-modules/auth/create-actor-type/page.mdx](www/apps/resources/app/commerce-modules/auth/create-actor-type/page.mdx)
- [www/apps/resources/app/commerce-modules/cart/extend/page.mdx](www/apps/resources/app/commerce-modules/cart/extend/page.mdx)
- [www/apps/resources/app/commerce-modules/customer/extend/page.mdx](www/apps/resources/app/commerce-modules/customer/extend/page.mdx)
- [www/apps/resources/app/commerce-modules/inventory/concepts/page.mdx](www/apps/resources/app/commerce-modules/inventory/concepts/page.mdx)
- [www/apps/resources/app/commerce-modules/product/extend/page.mdx](www/apps/resources/app/commerce-modules/product/extend/page.mdx)
- [www/apps/resources/app/commerce-modules/product/selling-products/page.mdx](www/apps/resources/app/commerce-modules/product/selling-products/page.mdx)
- [www/apps/resources/app/commerce-modules/promotion/extend/page.mdx](www/apps/resources/app/commerce-modules/promotion/extend/page.mdx)
- [www/apps/resources/app/examples/page.mdx](www/apps/resources/app/examples/page.mdx)
- [www/apps/resources/app/integrations/guides/resend/page.mdx](www/apps/resources/app/integrations/guides/resend/page.mdx)
- [www/apps/resources/app/integrations/guides/sanity/page.mdx](www/apps/resources/app/integrations/guides/sanity/page.mdx)
- [www/apps/resources/app/integrations/guides/shipstation/page.mdx](www/apps/resources/app/integrations/guides/shipstation/page.mdx)
- [www/apps/resources/app/js-sdk/page.mdx](www/apps/resources/app/js-sdk/page.mdx)
- [www/apps/resources/app/plugins/guides/wishlist/page.mdx](www/apps/resources/app/plugins/guides/wishlist/page.mdx)
- [www/apps/resources/app/recipes/commerce-automation/restock-notification/page.mdx](www/apps/resources/app/recipes/commerce-automation/restock-notification/page.mdx)
- [www/apps/resources/app/recipes/digital-products/examples/standard/page.mdx](www/apps/resources/app/recipes/digital-products/examples/standard/page.mdx)
- [www/apps/resources/app/recipes/marketplace/examples/restaurant-delivery/page.mdx](www/apps/resources/app/recipes/marketplace/examples/restaurant-delivery/page.mdx)
- [www/apps/resources/app/recipes/marketplace/examples/vendors/page.mdx](www/apps/resources/app/recipes/marketplace/examples/vendors/page.mdx)
- [www/apps/resources/app/recipes/subscriptions/examples/standard/page.mdx](www/apps/resources/app/recipes/subscriptions/examples/standard/page.mdx)

</details>



This section provides a high-level overview of building Medusa applications through extensible customizations and integrations. Medusa offers a Node.js framework tailored for commerce applications, emphasizing modularity, orchestrated workflows, rich API capabilities, and integration with third-party systems.

The foundational extension points for customizing a Medusa application include:

- **Configuration:** Project-wide settings and module/plugin registration via `medusa-config.ts` using `defineConfig()`.
- **Modules:** Self-contained units with business logic and data models, typically located in `src/modules/`.
- **Workflows:** Composable multi-step processes supporting failure compensation, defined under `src/workflows/`.
- **API Routes:** Custom HTTP route handlers under `src/api/` to expose new REST endpoints.
- **Event Subscribers:** Handlers for internal events defined in `src/subscribers/`.
- **Scheduled Jobs:** Background and periodic tasks setup in `src/jobs/`.
- **Module Links:** Cross-module relational definitions housed in `src/links/`.

For foundational architecture and concepts, refer to the [Core Framework](#2) and [Module System and Architecture](#2.1) sections. For UI and admin panel customizations, see [Admin Dashboard](#5).

| Child Section | Purpose |
|---------------|---------|
| [Project Setup and Configuration](#3.1) | Delve into project initialization, environment management, configuration via `medusa-config.ts`, CLI scaffolding, Docker support, and development commands. |
| [Creating Custom Modules](#3.2) | Step-by-step guidance to build custom modules with data models, services extending `MedusaService`, migrations, and registration patterns. |
| [Building Workflows and Steps](#3.3) | Detailed instructions for defining workflows and workflow steps with compensation logic, hooks, async handling, conditions, and variable manipulation. |
| [API Routes and Middlewares](#3.4) | Instructions on creating API routes, using middlewares, validating requests with Zod, authentication, error handling, and route structuring. |
| [Third-Party Integrations](#3.5) | Patterns for integrating external APIs with examples like sync jobs using streaming, batching, and retry logic; includes JS SDK usage in storefront and admin. |
| [Event Subscribers and Scheduled Jobs](#3.6) | Event-driven architecture details including event bus implementations, subscribers, cron-based jobs, and how to load and manage them. |
| [API Specifications and OpenAPI](#3.7) | Overview of Admin/Store API specifications, versioning, schema definitions, and tools for spec generation and documentation. |

---

## Application Structure

Medusa applications follow a conventional directory layout where the framework automatically discovers and loads code from prescribed folders during bootstrap using various loaders.

### Project Directory Layout and Core Loaders

```mermaid
graph TB
    ProjectRoot["Project Root"]
    ProjectRoot --> src["src/"]
    ProjectRoot --> medusaConfig["medusa-config.ts"]
    ProjectRoot --> envFile[".env"]
    ProjectRoot --> medusaDir[".medusa/"]

    src --> modulesDir["modules/"]
    src --> workflowsDir["workflows/"]
    src --> apiDir["api/"]
    src --> subscribersDir["subscribers/"]
    src --> jobsDir["jobs/"]
    src --> linksDir["links/"]

    modulesDir --> exampleModule["my-module/"]
    exampleModule --> modelsDir["models/"]
    exampleModule --> serviceFile["service.ts"]
    exampleModule --> indexFile["index.ts"]

    apiDir --> adminDir["admin/"]
    apiDir --> storeDir["store/"]
    
    medusaDir --> serverDir["server/"]
    serverDir --> compiledSrc["src/ (compiled JS)"]
```

**Loader Responsibilities:**

| Directory           | Purpose                                            | Loader Name / Location                                     |
|---------------------|----------------------------------------------------|-----------------------------------------------------------|
| `src/modules/`       | Business logic modules with services and models   | `MedusaAppLoader` [packages/medusa/src/loaders/index.ts:201-203]() |
| `src/workflows/`     | Workflow and step definitions                      | `WorkflowLoader` [packages/medusa/src/loaders/index.ts:205-207]() |
| `src/api/`           | HTTP REST routes                                   | `apiLoader` [packages/medusa/src/loaders/index.ts:123-127]()        |
| `src/subscribers/`   | Event subscriber handlers                          | `SubscriberLoader` [packages/medusa/src/loaders/index.ts:50-67]()   |
| `src/jobs/`          | Scheduled and recurring jobs                       | `JobLoader` [packages/medusa/src/loaders/index.ts:69-82]()          |
| `src/links/`         | Module relational links                            | `LinkLoader` [packages/medusa/src/loaders/index.ts:187-190]()       |

This layout enables modular and clean development by isolating concerns into logical directories loaded and resolved at runtime.

**Sources:** [packages/medusa/src/loaders/index.ts:50-207]()

---

## Build and Configuration

Medusa applications are configured through a `medusa-config.ts` file exported from the project root. This file uses `defineConfig()` from `@medusajs/framework/utils` to declare the application’s modules, plugins, environment settings, and admin options.

### Configuration Dependency Flow

```mermaid
graph LR
    "dotenv"["env vars (.env)"]
    "dotenv" --> "defineConfig()"["defineConfig()"]
    "defineConfig()" --> "resolveModules()"["resolveModules()"]
    "defineConfig()" --> "resolvePlugins()"["resolvePlugins()"]
    "resolveModules()" --> "ConfigModule"["ConfigModule type"]
    "resolvePlugins()" --> "ConfigModule"
    "ConfigModule" --> "MedusaAppLoader"
    "MedusaAppLoader" --> "MedusaContainer"
```

- `.env` supplies environment variables.
- `defineConfig()` resolves modules and plugins.
- `ConfigModule` describes configurations: project settings, modules, and admin options.
- `MedusaAppLoader` bootstraps the app, registering services in `MedusaContainer`.

### Key Configuration Concepts

| Config Property | Description                                                     |
|-----------------|-----------------------------------------------------------------|
| `projectConfig` | Core settings - database connection, HTTP server, Redis, etc.  |
| `modules`       | Registered modules and their override configurations            |
| `admin`         | Admin dashboard settings, such as UI path, auth, etc.           |
| `plugins`       | Plugins registered with the application                          |

### Default Modules Registered via `defineConfig()`

By default, `defineConfig()` auto-registers core commerce modules for a ready-to-use backend:

| Module Key  | Package Path                      |
|-------------|----------------------------------|
| `product`   | `@medusajs/medusa/product`       |
| `cart`      | `@medusajs/medusa/cart`          |
| `order`     | `@medusajs/medusa/order`         |
| `payment`   | `@medusajs/medusa/payment`       |
| `auth`      | `@medusajs/medusa/auth`          |
| `event_bus` | `@medusajs/medusa/event-bus-local` |
| `workflows` | `@medusajs/medusa/workflow-engine-inmemory` |

**Sources:** [packages/core/utils/src/common/define-config.ts:69-95](), [packages/medusa/src/loaders/index.ts:174-205]()

---

## Custom Modules

Custom modules form the backbone of your business logic extensions. They encapsulate domain-specific data models, services, and functionality.

### Custom Module Structure and Integration

```mermaid
graph TB
    "ModuleDir"["src/modules/my-module/"]
    "ModuleDir" --> "index.ts"["index.ts\nModule('MyModuleService', ...)"]
    "ModuleDir" --> "service.ts"["service.ts\nclass MyModuleService extends MedusaService(...)"]
    "ModuleDir" --> "models/"["models/"]

    "medusa-config.ts"["medusa-config.ts\ndefineConfig({ modules: [ { resolve: './modules/my-module' } ] })"]
    "medusa-config.ts" --> "index.ts"
```

- Each module exports a `Module()` definition, registering its main service.
- Services typically extend the `MedusaService` factory to gain standard CRUD and database features.
- DML (Data Model Language) is used to define data entities as models.
- Modules are registered via `medusa-config.ts` through the modules array.

For a full technical walkthrough of custom module creation, see the [Creating Custom Modules](#3.2) child page.

**Sources:** [packages/core/utils/src/common/define-config.ts:101-150](), [packages/medusa/src/loaders/index.ts:201-203]()

---

## API Routes and Middlewares

Medusa allows definition of additional REST API routes in the `src/api/` directory. These routes provide extensible HTTP endpoints accessible by storefronts, admin customizations, or third-party integrations.

### API Routes Structure and Loader Interaction

```mermaid
graph TB
    "APIDir"["src/api/"]
    "APIDir" --> "AdminRoutes"["admin/"]
    "APIDir" --> "StoreRoutes"["store/"]
    "APIDir" --> "Middlewares"["middlewares.ts"]

    "AdminRoutes" --> "CustomRoute"["custom/route.ts\nexport const GET = ..."]
    "StoreRoutes" --> "StoreRoute"["route.ts"]

    "apiLoader"["apiLoader()\npackages/medusa/src/loaders/api.ts"] --> "APIDir"
    "expressLoader"["expressLoader()\npackages/core/framework/src/http/express-loader.ts"] --> "MedusaContainer"
```

- The `apiLoader` loads and registers API route handlers into the Express.js HTTP server.
- Middlewares can be defined globally or scoped to specific routes via `middlewares.ts`.
- Request validation with libraries like Zod and authentication can be enforced via middlewares.
- API route handlers receive typed request and response objects (`MedusaRequest`, `MedusaResponse`).

Routes can use path parameters, query parameters, and body data, and can execute workflows within handlers for complex operations.

For implementation details and best practices, see the [API Routes and Middlewares](#3.4) child page.

**Sources:** [packages/medusa/src/loaders/index.ts:117-131](), [packages/medusa/src/instrumentation/index.ts:29-129]()

---

## Build and Deployment

Medusa applications written in TypeScript are transpiled to JavaScript and bundled for deployment using the `medusa build` CLI command.

### Build Pipeline Overview

```mermaid
graph TB
    srcDir["src/ (TypeScript)"]
    buildCmd["medusa build\npackages/medusa/src/commands/build.ts"]
    buildCmd --> generateTypes["generateTypes()"]
    buildCmd --> compiler["Compiler.buildAppBackend()"]
    buildCmd --> adminBuild["Compiler.buildAppFrontend()"]

    compiler --> serverOut[".medusa/server/"]
```

### Production Deployment Checklist

1. **Set Environment Variables:** Including `DATABASE_URL`, `REDIS_URL`, `JWT_SECRET`, etc.
2. **Run Database Migrations:** Using `npx medusa db:migrate` to update database schemas.
3. **Optional Instrumentation:** Configure OpenTelemetry via instrumentation modules.
4. **Start the Backend Server:** Execute `npx medusa start` in production mode.

For containerized deployments, Docker-based workflows and configuration through `medusa develop` during development are available.

For production-ready cloud deployment architectures, see the Medusa Cloud section [Cloud Platform Architecture](#8.1).

**Sources:** [packages/medusa/src/commands/build.ts:6-55](), [packages/medusa/src/commands/start.ts:202-234](), [packages/cli/create-medusa-app/src/utils/prepare-project.ts:213-224]()

---

# Diagrams Linking Natural Language Space to Code Entities

### Diagram 1: Medusa Application Development Key Concepts to Code Entities

```mermaid
graph TB
  subgraph NaturalLanguageSpace
    Config["Configuration\n(medusa-config.ts)"]
    Modules["Custom Modules\n(src/modules/)"]
    Workflows["Workflows\n(src/workflows/)"]
    APIRoutes["API Routes\n(src/api/)"]
    Subscribers["Event Subscribers\n(src/subscribers/)"]
    Jobs["Scheduled Jobs\n(src/jobs/)"]
    Links["Module Links\n(src/links/)"]
  end

  subgraph CodeEntitySpace
    DefineConfig["defineConfig() function\npackages/core/utils/src/common/define-config.ts"]
    MedusaAppLoader["MedusaAppLoader\npackages/medusa/src/loaders/index.ts"]
    ModuleDef["Module() definition\nsrc/modules/*/index.ts"]
    MedusaService["MedusaService factory\nservice.ts"]
    WorkflowLoader["WorkflowLoader\npackages/medusa/src/loaders/index.ts"]
    ApiLoader["apiLoader\npackages/medusa/src/loaders/api.ts"]
    SubscriberLoader["SubscriberLoader\npackages/medusa/src/loaders/index.ts"]
    JobLoader["JobLoader\npackages/medusa/src/loaders/index.ts"]
    LinkLoader["LinkLoader\npackages/medusa/src/loaders/index.ts"]
  end

  Config --> DefineConfig
  DefineConfig --> MedusaAppLoader
  Modules --> ModuleDef
  ModuleDef --> MedusaService
  Workflows --> WorkflowLoader
  APIRoutes --> ApiLoader
  Subscribers --> SubscriberLoader
  Jobs --> JobLoader
  Links --> LinkLoader
  MedusaAppLoader --> MedusaService
```

---

### Diagram 2: Project Directory Structure to Loaders and Concepts

```mermaid
graph TB
  ProjectRoot["Project Root"]
  ProjectRoot --> medusaConfig["medusa-config.ts"]
  ProjectRoot --> src["src/"]

  subgraph SourceFolders
    src --> modules["modules/"]
    src --> workflows["workflows/"]
    src --> api["api/"]
    src --> subscribers["subscribers/"]
    src --> jobs["jobs/"]
    src --> links["links/"]
  end

  MedusaAppLoader["MedusaAppLoader\n(packages/medusa/src/loaders/index.ts)"]
  WorkflowLoader["WorkflowLoader\n(packages/medusa/src/loaders/index.ts)"]
  ApiLoader["apiLoader\n(packages/medusa/src/loaders/api.ts)"]
  SubscriberLoader["SubscriberLoader\n(packages/medusa/src/loaders/index.ts)"]
  JobLoader["JobLoader\n(packages/medusa/src/loaders/index.ts)"]
  LinkLoader["LinkLoader\n(packages/medusa/src/loaders/index.ts)"]

  medusaConfig --> MedusaAppLoader
  modules --> MedusaAppLoader
  workflows --> WorkflowLoader
  api --> ApiLoader
  subscribers --> SubscriberLoader
  jobs --> JobLoader
  links --> LinkLoader
```

---

In summary, Medusa application development relies on modular building blocks that are discovered and wired together using configuration and convention-driven loaders. You can start from a fully featured baseline with core modules and extend with custom modules, workflows, API routes, integrations, and event-driven components to tailor the platform to your business needs.

For detailed instructions and examples, explore the child pages linked above.

**Sources:**  
- [packages/core/utils/src/common/define-config.ts:69-95, 101-150]()  
- [packages/medusa/src/loaders/index.ts:50-207]()  
- [packages/medusa/src/loaders/api.ts:79]()  
- [packages/medusa/src/instrumentation/index.ts:29-129]()  
- [packages/medusa/src/commands/build.ts:6-55]()  
- [packages/medusa/src/commands/start.ts:202-234]()  
- [packages/cli/create-medusa-app/src/utils/prepare-project.ts:213-224]()

---

