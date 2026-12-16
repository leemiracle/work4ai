<!-- source: DeepWiki mcp.deepwiki.com · repo ToolJet/ToolJet · page 3 Backend System · fetched 2026-11-19 -->

# Backend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/package-lock.json](frontend/package-lock.json)
- [frontend/package.json](frontend/package.json)
- [frontend/src/App/App.jsx](frontend/src/App/App.jsx)
- [frontend/src/RootRouter.jsx](frontend/src/RootRouter.jsx)
- [frontend/src/ToolJetUI/DateRangepicker/index.jsx](frontend/src/ToolJetUI/DateRangepicker/index.jsx)
- [frontend/src/index.jsx](frontend/src/index.jsx)
- [frontend/webpack.config.js](frontend/webpack.config.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [server/package-lock.json](server/package-lock.json)
- [server/package.json](server/package.json)
- [server/src/helpers/bootstrap.helper.ts](server/src/helpers/bootstrap.helper.ts)
- [server/src/main.ts](server/src/main.ts)
- [server/src/modules/app/constants/module-info.ts](server/src/modules/app/constants/module-info.ts)
- [server/src/modules/app/constants/modules.ts](server/src/modules/app/constants/modules.ts)
- [server/src/modules/app/loader.ts](server/src/modules/app/loader.ts)
- [server/src/modules/app/module.ts](server/src/modules/app/module.ts)
- [server/src/modules/data-query-folders/ability/guard.ts](server/src/modules/data-query-folders/ability/guard.ts)
- [server/src/modules/data-query-folders/ability/index.ts](server/src/modules/data-query-folders/ability/index.ts)
- [server/src/modules/data-query-folders/constants/index.ts](server/src/modules/data-query-folders/constants/index.ts)
- [server/src/modules/data-query-folders/interfaces/IController.ts](server/src/modules/data-query-folders/interfaces/IController.ts)
- [server/src/modules/data-query-folders/interfaces/IService.ts](server/src/modules/data-query-folders/interfaces/IService.ts)
- [server/src/modules/data-query-folders/interfaces/IUtilService.ts](server/src/modules/data-query-folders/interfaces/IUtilService.ts)
- [server/src/modules/data-query-folders/types/index.ts](server/src/modules/data-query-folders/types/index.ts)
- [server/src/modules/logging/constant.ts](server/src/modules/logging/constant.ts)
- [server/src/modules/logging/module.ts](server/src/modules/logging/module.ts)
- [server/src/modules/logging/service.ts](server/src/modules/logging/service.ts)
- [server/src/modules/logging/services/typeorm-logger.service.ts](server/src/modules/logging/services/typeorm-logger.service.ts)
- [server/src/otel/tracing.ts](server/src/otel/tracing.ts)

</details>



The ToolJet backend is a [NestJS](https://nestjs.com/)-based application that serves as the core engine for the platform. It manages the application lifecycle, orchestrates data source connections, handles authentication and authorization, and provides a RESTful API for the frontend client.

For details on specific subsystems, see the child pages:
- [Data Sources and Plugins](#3.1)
- [Authentication and User Management](#3.2)
- [App Versioning and Environments](#3.3)
- [Git Sync and Workspace Branching](#3.4)

## Architecture and Core Technologies

The backend follows a modular architecture using the NestJS framework. It leverages [TypeORM](https://typeorm.io/) for database interactions and [PostgreSQL](https://www.postgresql.org/) for persistent storage.

### Technology Stack
- **Framework**: NestJS [server/package.json:67-69]()
- **ORM**: TypeORM [server/package.json:124]()
- **Database**: PostgreSQL (via `pg` driver) [server/package.json:149]()
- **Authorization**: CASL [server/package.json:59]()
- **Observability**: OpenTelemetry & Sentry [server/package.json:84-97]()
- **Task Queues**: BullMQ (Redis-backed) [server/package.json:109]()

### System Entry Point
The application bootstraps in `server/src/main.ts`. It initializes the NestJS application instance, configures global middleware (CORS, security headers via `helmet`, cookie parsing), and attaches the WebSocket adapter for real-time features like collaboration [server/src/main.ts:2-5](), [server/src/main.ts:183]().

Sources: [server/package.json:51-132](), [server/src/main.ts:1-156]()

## Server Configuration and Bootstrapping

ToolJet utilizes environment variables for configuration, defined in a `.env` file. Key configurations include database credentials, encryption keys, and edition settings [server/src/main.ts:11-17]().

### Initialization Flow
The `bootstrap` function in `main.ts` executes the following sequence:
1. **App Creation**: Initializes `NestFactory.create` with `AppModule` [server/src/main.ts:46-49]().
2. **Edition Check**: Determines if the instance is Community Edition (CE) or Enterprise Edition (EE) via `validateEdition` [server/src/main.ts:57]().
3. **Observability**: Initializes OpenTelemetry (OTEL) tracing before other modules load [server/src/main.ts:1](), [server/src/main.ts:85]().
4. **Static Assets**: Configures the server to serve the React frontend if `SERVE_CLIENT` is enabled, replacing subpath placeholders for production builds [server/src/main.ts:73-77]().

### Code-to-Entity Bridge: Bootstrap Sequence
```mermaid
flowchart TD
    Start["main.ts: bootstrap()"] --> Create["NestFactory.create(AppModule.register())"]
    Create --> Config["ConfigService: Load Env"]
    Config --> Edition["validateEdition(app)"]
    Edition --> Security["setSecurityHeaders(app)"]
    Security --> WS["app.useWebSocketAdapter(new WsAdapter(app))"]
    WS --> Listen["app.listen(port, listen_addr)"]
    
    subgraph "Middleware & Helpers"
        Security --> Helmet["helmet()"]
        Security --> Cookie["cookieParser()"]
        Security --> OTEL["initializeOtel(app)"]
        Security --> Sentry["initSentry(app)"]
    end
```
Sources: [server/src/main.ts:40-156](), [server/src/helpers/bootstrap.helper.ts:1-123](), [server/src/otel/tracing.ts:47-148]()

## Data Handling and Entities

ToolJet manages two distinct database contexts:
1. **Application DB**: Stores metadata for apps, versions, users, and organizations.
2. **ToolJet DB**: A managed internal database for users to store application data.

### Primary Entities
| Entity Name | Description |
| :--- | :--- |
| `App` | Root entity for a ToolJet application or module. |
| `AppVersion` | Stores the JSON definition of an app at a specific version. |
| `User` | Represents a platform user with profile and auth data. |
| `DataSource` | Configuration for external integrations (DBs, APIs). |
| `DataQuery` | The logic for fetching/mutating data from a `DataSource`. |

### Code-to-Entity Bridge: Observability & Tracing
```mermaid
flowchart LR
    Request["Incoming HTTP Request"] --> ExpressInstr["ExpressInstrumentation"]
    ExpressInstr --> NestInstr["NestInstrumentation"]
    NestInstr --> PGInstr["PgInstrumentation"]
    PGInstr --> DB["PostgreSQL: db.statement"]
    
    subgraph "Telemetry Export"
        NestInstr -- "BatchSpanProcessor" --> TraceExp["OTLPTraceExporter"]
        NestInstr -- "PeriodicMetricReader" --> MetricExp["OTLPMetricExporter"]
    end
```
Sources: [server/src/otel/tracing.ts:82-148](), [server/src/main.ts:1-9]()

## API and Controllers

The backend exposes a REST API organized by modules. The system uses a global prefix (typically `/api`) for all endpoints [server/src/main.ts:101]().

### Core Services
- **AppModule**: The root module that registers all sub-modules [server/src/main.ts:46]().
- **ConfigService**: Handles environment-based configuration across the backend [server/src/main.ts:51]().
- **GuardValidator**: Validates that controllers are properly protected by `AbilityGuard` [server/src/main.ts:132-133]().

### Database Migrations
ToolJet uses TypeORM for migrations, supporting both schema and data updates:
- **Schema Migrations**: Handled by `db:migrate` [server/package.json:28]().
- **Data Migrations**: Handled by `db:migrate:data` for content-specific updates [server/package.json:29]().

Sources: [server/package.json:25-37](), [server/src/main.ts:98-134]()

## Child Page Overviews

### [Data Sources and Plugins](#3.1)
Explains the interface for connecting to external systems. It details how the backend uses the `@tooljet/plugins` workspace to execute operations across diverse data sources like PostgreSQL, MySQL, and REST APIs [server/package.json:102]().

### [Authentication and User Management](#3.2)
Covers the multi-tenant architecture, SSO integrations (Google, GitHub, OIDC, SAML, LDAP), and the CASL-based permission system [server/package.json:59](), [server/package.json:146]().

### [App Versioning and Environments](#3.3)
Details the lifecycle of an application from `DRAFT` to `PUBLISHED`. It explains how ToolJet manages different configurations across Development, Staging, and Production environments.

### [Git Sync and Workspace Branching](#3.4)
Documents the integration with remote Git repositories using `simple-git`, allowing for version control of application definitions and collaborative development through workspace branching [server/package.json:120]().

---

