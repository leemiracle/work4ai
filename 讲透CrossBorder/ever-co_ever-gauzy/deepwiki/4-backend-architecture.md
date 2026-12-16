<!-- source: DeepWiki mcp.deepwiki.com · repo ever-co/ever-gauzy · page 4 Backend Architecture · fetched 2026-11-17 -->

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/gauzy/typings.d.ts](apps/gauzy/typings.d.ts)
- [packages/desktop-ui-lib/src/lib/electron/services/electron/electron.service.ts](packages/desktop-ui-lib/src/lib/electron/services/electron/electron.service.ts)

</details>



This document describes the internal structure of the Ever Gauzy NestJS backend, from its HTTP transport layer down to the database. It covers how the API application bootstraps, how feature modules are organized, how plugins extend the system, and how the major cross-cutting concerns (authentication, multi-tenancy, persistence) are implemented.

This page is a structural overview. Detailed treatment of individual sub-systems is found in the child sections:

- For NestJS module registration and CQRS patterns, see [NestJS Application Structure](#4.1)
- For the plugin decorator and lifecycle hooks, see [Plugin System and Extensions](#4.2)
- For the base `CrudService` and repository patterns, see [Service Layer and CRUD Operations](#4.3)
- For JWT, guards, and role-based access, see [Authentication and Authorization](#4.4)
- For TypeORM/MikroORM config and migrations, see [Database Layer and Migrations](#4.5)
- For seed data generation, see [Data Seeding System](#4.6)
- For entity inheritance and multi-tenancy scoping, see [Base Entity System and Multi-Tenancy](#4.7)

For how this backend is deployed, see [Deployment and Infrastructure](#10).

---

## Entry Point

The backend is started from `apps/api`, which is a thin entry-point application that depends on `@gauzy/core` for all runtime logic.

**`apps/api/src/main.ts`** is the Node.js entry point. It bootstraps the `AppModule` from `@gauzy/core`, configures the HTTP adapter (Express), mounts Swagger, enables CORS, and starts listening on port 3000.

The `apps/api/package.json` declares direct dependencies on `@gauzy/core` and all registered plugin packages. No business logic lives in `apps/api` itself — it acts purely as the composition root.

Sources: [apps/api/package.json:1-77]()

---

## Layered Architecture

The following diagram maps the major architectural layers to the concrete code structures that implement them.

**Diagram: Backend Layers and Code Entities**

```mermaid
graph TD
    subgraph "Transport Layer"
        REST["REST Controllers\n(/api/... routes)"]
        GQL["GraphQL Resolvers\n(*.resolver.ts)"]
    end

    subgraph "Application Layer"
        CMD["CQRS Command Handlers\n(e.g. TaskCreateHandler,\nTaskUpdateHandler)"]
        SVC["NestJS Services\n(e.g. TaskService,\nIncomeService,\nExpenseService)"]
    end

    subgraph "Domain Layer (@gauzy/core)"
        MOD["Feature Modules\n(e.g. TaskModule,\nOrganizationModule,\nTimeTrackingModule)"]
        APPMOD["AppModule\n(packages/core/src/app.module.ts)"]
    end

    subgraph "Plugin Layer (packages/plugins/...)"
        PLUG["@Plugin decorated modules\n(e.g. IntegrationAIPlugin,\nJobSearchPlugin,\nSentryPlugin)"]
    end

    subgraph "Persistence Layer"
        TYPEORM["TypeORM Repositories\n(getRepository / DataSource)"]
        MIKROORM["MikroORM (alternative)"]
        ENT["TypeORM Entities\n(*.entity.ts)"]
    end

    subgraph "Databases"
        PG["PostgreSQL"]
        SQLITE["SQLite"]
    end

    REST --> CMD
    REST --> SVC
    GQL --> CMD
    GQL --> SVC
    CMD --> SVC
    SVC --> TYPEORM
    SVC --> MIKROORM
    TYPEORM --> ENT
    MIKROORM --> ENT
    APPMOD --> MOD
    APPMOD --> PLUG
    MOD --> REST
    MOD --> GQL
    MOD --> SVC
    PLUG --> REST
    PLUG --> SVC
    ENT --> PG
    ENT --> SQLITE
```

Sources: [apps/api/package.json:44-64]()

---

## Application Module and Feature Registration

`AppModule` (in `packages/core/src/app.module.ts`) is the root NestJS module. At bootstrap it imports every feature module and every plugin module in a single declaration list.

Feature modules are grouped by business domain:

| Domain | Example Module |
|---|---|
| Users & Auth | `UserModule`, `AuthModule` |
| Organizations | `OrganizationModule`, `OrganizationTeamModule` |
| Employees | `EmployeeModule`, `EmployeeJobModule` |
| Time Tracking | `TimeTrackingModule`, `TimesheetModule`, `ScreenshotModule` |
| Finance | `InvoiceModule`, `ExpenseModule`, `IncomeModule`, `PaymentModule` |
| Tasks & Projects | `TaskModule`, `ProjectModule` |
| Candidates & Recruitment | `CandidateModule`, `CandidateInterviewModule` |
| Integrations | `IntegrationTenantModule`, `IntegrationEntitySettingModule` |

Each feature module follows a consistent internal structure: one or more `*.controller.ts` files, one or more `*.service.ts` files, a `*.module.ts` wiring them together, and one or more `*.entity.ts` files registered with TypeORM.

Sources: [apps/api/package.json:44-64]()

---

## Plugin System

Plugins are first-class extensions to the backend. Each plugin is an npm package under `packages/plugins/` and is listed as a direct dependency of `apps/api`.

**Registered Plugins** (from [apps/api/package.json:44-64]()):

| Package | Purpose |
|---|---|
| `@gauzy/plugin-integration-ai` | Gauzy AI job matching integration |
| `@gauzy/plugin-integration-github` | GitHub OAuth and activity sync |
| `@gauzy/plugin-integration-hubstaff` | Hubstaff time import |
| `@gauzy/plugin-integration-upwork` | Upwork contract import |
| `@gauzy/plugin-integration-activepieces` | Activepieces workflow automation |
| `@gauzy/plugin-integration-make-com` | Make.com automation |
| `@gauzy/plugin-integration-zapier` | Zapier automation |
| `@gauzy/plugin-integration-jira` | Jira project sync |
| `@gauzy/plugin-job-search` | Job board scraping and matching |
| `@gauzy/plugin-job-proposal` | Job proposal generation |
| `@gauzy/plugin-knowledge-base` | Knowledge base articles |
| `@gauzy/plugin-product-reviews` | Product review storage |
| `@gauzy/plugin-sentry` | Sentry error tracking |
| `@gauzy/plugin-posthog` | PostHog analytics |
| `@gauzy/plugin-jitsu-analytics` | Jitsu event analytics |
| `@gauzy/plugin-changelog` | Changelog entries |
| `@gauzy/plugin-videos` | Video capture |
| `@gauzy/plugin-camshot` | Webcam screenshot capture |
| `@gauzy/plugin-soundshot` | Audio activity capture |
| `@gauzy/plugin-registry` | Plugin registry and discovery |

Each plugin class is decorated with `@Plugin({...})` and implements `onPluginBootstrap()` and `onPluginDestroy()` lifecycle hooks. The plugin registers its own NestJS sub-module, which may add controllers, services, and TypeORM entities. `AppModule` collects plugin modules and imports them alongside core feature modules.

For detailed plugin mechanics, see [Plugin System and Extensions](#4.2).

---

## Request Lifecycle

The following diagram traces a typical REST request through the system, naming the actual code artifacts at each step.

**Diagram: Request Flow Through a Feature Module**

```mermaid
sequenceDiagram
    participant "HTTP Client"
    participant "NestJS Guards\n(TenantPermissionGuard,\nPermissionGuard)"
    participant "Feature Controller\n(e.g. TaskController)"
    participant "CommandBus / Service\n(e.g. TaskService)"
    participant "CQRS Handler\n(e.g. TaskCreateHandler)"
    participant "TypeORM Repository"
    participant "PostgreSQL / SQLite"

    "HTTP Client"->>>"NestJS Guards\n(TenantPermissionGuard,\nPermissionGuard)": POST /api/tasks
    "NestJS Guards\n(TenantPermissionGuard,\nPermissionGuard)"->>>"Feature Controller\n(e.g. TaskController)": validated JWT + tenant context
    "Feature Controller\n(e.g. TaskController)"->>>"CommandBus / Service\n(e.g. TaskService)": dispatch TaskCreateCommand
    "CommandBus / Service\n(e.g. TaskService)"->>>"CQRS Handler\n(e.g. TaskCreateHandler)": handle(command)
    "CQRS Handler\n(e.g. TaskCreateHandler)"->>>"TypeORM Repository": repository.save(entity)
    "TypeORM Repository"->>>"PostgreSQL / SQLite": INSERT
    "PostgreSQL / SQLite"-->>>"TypeORM Repository": saved row
    "TypeORM Repository"-->>>"CQRS Handler\n(e.g. TaskCreateHandler)": Task entity
    "CQRS Handler\n(e.g. TaskCreateHandler)"-->>>"Feature Controller\n(e.g. TaskController)": Task entity
    "Feature Controller\n(e.g. TaskController)"-->>>"HTTP Client": 201 JSON response
```

Sources: [apps/api/package.json:1-77]()

---

## Cross-Cutting Concerns

### Authentication and Authorization

All API routes are protected by NestJS guards. JWT tokens are validated by an `AuthGuard` strategy. After token validation, `TenantPermissionGuard` confirms the requesting user belongs to the target tenant, and `PermissionGuard` checks specific `PermissionsEnum` values against the user's role. See [Authentication and Authorization](#4.4) for full details.

### Multi-Tenancy

Every domain entity extends a base class that carries a `tenantId` and `organizationId`. Services automatically inject these identifiers from the request context so that no query can cross tenant boundaries. See [Base Entity System and Multi-Tenancy](#4.7).

### Database Abstraction

The backend supports both PostgreSQL (production) and SQLite (desktop/local). TypeORM handles both via a shared entity set. A separate MikroORM integration exists for certain read-heavy query paths. Database connection options are resolved from environment variables at startup. See [Database Layer and Migrations](#4.5).

### Data Seeding

A dedicated `SeedDataService` populates initial and demo data via CLI scripts (`seed`, `seed:all`, `seed:module`). See [Data Seeding System](#4.6).

---

## Module Dependency Overview

**Diagram: Core Package Relationships**

```mermaid
graph LR
    A["apps/api\n(entry point)"]
    B["@gauzy/core\n(AppModule, feature modules,\nentities, services)"]
    C["@gauzy/contracts\n(TypeScript interfaces,\nenums, IBaseEntityModel)"]
    D["@gauzy/config\n(IEnvironment, environment\nvariable loading)"]
    E["@gauzy/common\n(shared utilities,\ndecorators, helpers)"]
    F["packages/plugins/*\n(@Plugin modules)"]
    G["TypeORM / MikroORM\n(ORM adapters)"]
    H["PostgreSQL / SQLite\n(databases)"]

    A --> B
    A --> F
    B --> C
    B --> D
    B --> E
    B --> G
    F --> B
    F --> C
    G --> H
```

Sources: [apps/api/package.json:44-66]()

---

## Summary

| Layer | Location | Key Artifacts |
|---|---|---|
| Entry point | `apps/api/src/main.ts` | Bootstrap, HTTP adapter, Swagger |
| Root module | `packages/core/src/app.module.ts` | `AppModule` |
| Feature modules | `packages/core/src/*/` | `*.module.ts`, `*.controller.ts`, `*.service.ts` |
| Plugins | `packages/plugins/*/` | `@Plugin(...)` classes |
| CQRS handlers | `packages/core/src/*/commands/` | `*Handler` classes |
| Entities | `packages/core/src/*/` | `*.entity.ts` |
| ORM | TypeORM (primary), MikroORM (alt) | `DataSource`, repositories |
| Databases | PostgreSQL, SQLite | Resolved via `@gauzy/config` |

---

