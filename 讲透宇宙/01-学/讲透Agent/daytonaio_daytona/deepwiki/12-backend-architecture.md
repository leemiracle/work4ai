<!-- source: DeepWiki mcp.deepwiki.com · repo daytonaio/daytona · page 12 Backend Architecture · fetched 2026-11-13 -->

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/.env](apps/api/.env)
- [apps/api/eslint.config.mjs](apps/api/eslint.config.mjs)
- [apps/api/src/app.module.ts](apps/api/src/app.module.ts)
- [apps/api/src/common/repositories/base.repository.ts](apps/api/src/common/repositories/base.repository.ts)
- [apps/api/src/config/configuration.ts](apps/api/src/config/configuration.ts)
- [apps/api/src/config/typed-config.service.ts](apps/api/src/config/typed-config.service.ts)
- [apps/api/src/main.ts](apps/api/src/main.ts)
- [apps/api/src/organization/organization.module.ts](apps/api/src/organization/organization.module.ts)
- [apps/api/src/sandbox/sandbox.module.ts](apps/api/src/sandbox/sandbox.module.ts)
- [apps/dashboard/src/components/SandboxTable/BulkActionAlertDialog.tsx](apps/dashboard/src/components/SandboxTable/BulkActionAlertDialog.tsx)
- [apps/dashboard/src/components/SandboxTable/useSandboxCommands.tsx](apps/dashboard/src/components/SandboxTable/useSandboxCommands.tsx)
- [apps/dashboard/src/components/ui/sonner.tsx](apps/dashboard/src/components/ui/sonner.tsx)
- [apps/dashboard/src/lib/bulk-action-toast.tsx](apps/dashboard/src/lib/bulk-action-toast.tsx)
- [apps/dashboard/src/lib/error-handling.tsx](apps/dashboard/src/lib/error-handling.tsx)
- [apps/dashboard/src/lib/utils/sandbox.ts](apps/dashboard/src/lib/utils/sandbox.ts)
- [apps/docs/src/content/docs/en/oss-deployment.mdx](apps/docs/src/content/docs/en/oss-deployment.mdx)
- [package.json](package.json)
- [yarn.lock](yarn.lock)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Daytona backend API service architecture, including its NestJS application structure, module organization, dependency injection system, and core architectural patterns. The backend is responsible for orchestrating sandbox lifecycles, managing resources, handling authentication, and coordinating with runners.

For detailed information about specific subsystems:
- API service implementation details: see [API Service Architecture](#12.1)
- Background job system and cron architecture: see [Background Jobs and Cron System](#12.2)
- State reconciliation and locking mechanisms: see [State Management and Reconciliation](#12.3)
- Event emitter patterns and event handling: see [Event-Driven Architecture](#12.4)
- Database schema and TypeORM entities: see [Data Model and Entities](#12.5)
- Environment variables and typed configuration: see [Configuration Management](#12.6)
- Multi-database storage patterns: see [Multi-Database Storage Strategy](#12.7)

For information about the runner infrastructure that executes sandboxes, see [Runner System](#13).

## Technology Stack

The Daytona backend is built using the following core technologies:

| Technology | Purpose | Configuration |
|------------|---------|---------------|
| NestJS | Application framework | TypeScript, Express.js |
| TypeORM | Database ORM | PostgreSQL |
| Redis | Caching, locking, session storage | IoRedis client |
| PostgreSQL | Primary database | Connection pooling enabled |
| @nestjs/schedule | Cron job scheduling | Cluster-aware execution |
| EventEmitter2 | Event-driven architecture | Max 100 listeners |
| Pino | Structured logging | OTEL integration |
| OpenTelemetry | Observability | Traces, metrics, logs |

**Sources:** [apps/api/src/main.ts:1-241](), [apps/api/src/app.module.ts:1-234](), [package.json:61-101]()

## Application Structure

### Bootstrap and Initialization

The application entry point is `main.ts`, which performs the following initialization sequence:

```mermaid
graph TB
    Start["Application Start"] --> OTEL["Initialize OpenTelemetry SDK"]
    OTEL --> CreateApp["NestFactory.create<NestExpressApplication>"]
    CreateApp --> ConfigLogger["Configure Pino Logger"]
    ConfigLogger --> EnableCORS["Enable CORS"]
    EnableCORS --> ConfigPipes["Configure ValidationPipe"]
    ConfigPipes --> SetupFilters["Setup AllExceptionsFilter"]
    SetupFilters --> SetupInterceptors["Setup Interceptors<br/>MetricsInterceptor<br/>AuditInterceptor<br/>LoggerErrorInterceptor"]
    SetupInterceptors --> CheckMigrations["Check Migration Flags<br/>--migration-run<br/>--migration-revert"]
    CheckMigrations --> SetupSwagger["Configure Swagger/OpenAPI"]
    SetupSwagger --> CreateAdminApiKey["Create Admin API Key<br/>if --create-admin-api-key flag"]
    CreateAdminApiKey --> ReplaceDashboard["Replace Dashboard API URLs<br/>in production"]
    ReplaceDashboard --> StartListening["app.listen(port, host)"]
    StartListening --> StartKafka["Connect Kafka Microservice<br/>if worker enabled"]
    StartKafka --> Ready["Application Ready"]
```

The bootstrap process includes:
- **Migration support**: Runtime flags for database migrations [apps/api/src/main.ts:72-89]()
- **Admin API key creation**: `--create-admin-api-key` flag [apps/api/src/main.ts:90-96]()
- **Dynamic configuration**: Dashboard base URL replacement in production [apps/api/src/main.ts:121-143]()

**Sources:** [apps/api/src/main.ts:39-241]()

### Module Architecture

The application follows NestJS modular architecture with dependency injection. For details on the module structure, see [API Service Architecture](#12.1).

```mermaid
graph TB
    AppModule["AppModule<br/>Root Module"] --> TypeOrmModule["TypeOrmModule<br/>PostgreSQL Connection"]
    AppModule --> RedisModule["RedisModule<br/>Caching & Locking"]
    AppModule --> ThrottlerModule["ThrottlerModule<br/>Rate Limiting"]
    AppModule --> ScheduleModule["ScheduleModule<br/>Cron Jobs"]
    AppModule --> EventEmitterModule["EventEmitterModule<br/>Event System"]
    AppModule --> OpenFeatureModule["OpenFeatureModule<br/>Feature Flags"]
    AppModule --> ServeStaticModule["ServeStaticModule<br/>Dashboard & Runner Binary"]
    
    AppModule --> SandboxModule["SandboxModule"]
    AppModule --> UserModule["UserModule"]
    AppModule --> AuthModule["AuthModule"]
    AppModule --> OrganizationModule["OrganizationModule"]
    
    SandboxModule --> SandboxController["SandboxController"]
    SandboxModule --> RunnerController["RunnerController"]
    SandboxModule --> SnapshotController["SnapshotController"]
    
    SandboxModule --> SandboxService["SandboxService"]
    SandboxModule --> SandboxManager["SandboxManager"]
    SandboxModule --> BackupManager["BackupManager"]
    SandboxModule --> SnapshotManager["SnapshotManager"]
    SandboxModule --> RunnerService["RunnerService"]
    SandboxModule --> RunnerAdapterFactory["RunnerAdapterFactory"]
    SandboxModule --> RedisLockProvider["RedisLockProvider"]
    
    SandboxModule --> SandboxStartAction["SandboxStartAction"]
    SandboxModule --> SandboxStopAction["SandboxStopAction"]
    SandboxModule --> SandboxDestroyAction["SandboxDestroyAction"]
    SandboxModule --> SandboxArchiveAction["SandboxArchiveAction"]
```

**Key Modules:**

- `AppModule`: Root module with global configurations [apps/api/src/app.module.ts:51-219]()
- `SandboxModule`: Core sandbox lifecycle management [apps/api/src/sandbox/sandbox.module.ts:66-162]()
- `OrganizationModule`: Multi-tenancy and RBAC [apps/api/src/organization/organization.module.ts:39-98]()
- `DockerRegistryModule`: Container image management

**Sources:** [apps/api/src/app.module.ts:43-234](), [apps/api/src/sandbox/sandbox.module.ts:66-162](), [apps/api/src/organization/organization.module.ts:39-98]()

## Dependency Injection System

NestJS uses constructor-based dependency injection. The `SandboxService` demonstrates the pattern by injecting repositories and internal services. For more details, see [API Service Architecture](#12.1).

```mermaid
graph LR
    SandboxModule["SandboxModule"] --> Providers["Providers"]
    Providers --> SandboxService["SandboxService"]
    Providers --> SandboxManager["SandboxManager"]
    Providers --> RunnerService["RunnerService"]
    Providers --> RedisLockProvider["RedisLockProvider"]
    Providers --> Actions["Action Classes"]
    
    SandboxService -.->|injects| SandboxRepository["SandboxRepository"]
    SandboxService -.->|injects| SnapshotRepository["SnapshotRepository"]
    SandboxService -.->|injects| RunnerService
    
    SandboxManager -.->|injects| SandboxRepository
    SandboxManager -.->|injects| RunnerService
    SandboxManager -.->|injects| RedisLockProvider
    SandboxManager -.->|injects| SandboxStartAction
    
    Actions -.->|injects| RunnerService
    Actions -.->|injects| RunnerAdapterFactory["RunnerAdapterFactory"]
```

**Sources:** [apps/api/src/sandbox/services/sandbox.service.ts:127-160](), [apps/api/src/sandbox/managers/sandbox.manager.ts:67-83]()

## State Management Architecture

The backend employs a robust state management system for sandboxes, utilizing an action pattern for state transitions and distributed locking. For a detailed explanation, see [State Management and Reconciliation](#12.3).

### Action Pattern for State Transitions

The backend uses an action pattern to handle sandbox state transitions. Each desired state has a corresponding action class orchestrated by the `SandboxManager`.

```mermaid
graph TB
    SandboxManager["SandboxManager<br/>Orchestrator"] --> SyncStates["syncStates()<br/>Every 10 seconds"]
    SyncStates --> CheckDesired["Check desiredState<br/>vs state"]
    CheckDesired --> SelectAction["Select Action"]
    
    SelectAction --> StartAction["SandboxStartAction"]
    SelectAction --> StopAction["SandboxStopAction"]
    
    StartAction --> LockAcquire["Acquire Redis Lock<br/>getStateChangeLockKey(sandboxId)"]
    LockAcquire --> RunAction["action.run(sandbox, lockCode)"]
    RunAction --> UpdateState["updateSandboxState()"]
```

**Concrete Implementations:**
- `SandboxStartAction` [apps/api/src/sandbox/managers/sandbox-actions/sandbox-start.action.ts:53-98](): Handles `UNKNOWN`, `PENDING_BUILD`, `BUILDING_SNAPSHOT`, `PULLING_SNAPSHOT`, `ARCHIVED`, `ARCHIVING`, `STOPPED`, `RESTORING`, `CREATING`, `STARTING` states to transition towards `STARTED`.
- `SandboxManager` [apps/api/src/sandbox/managers/sandbox.manager.ts:382-458](): Orchestrates the `syncInstanceState` loop.

**Sources:** [apps/api/src/sandbox/managers/sandbox-actions/sandbox-start.action.ts:53-98](), [apps/api/src/sandbox/managers/sandbox.manager.ts:62-87]()

### Distributed Locking with Redis

The `RedisLockProvider` provides distributed locking across multiple API instances to prevent race conditions during state changes.

**Lock Key Pattern:**
- `sandbox:${sandboxId}:state-change`: Per-sandbox state transition lock [apps/api/src/sandbox/managers/sandbox.manager.ts:135-135]()

**Sources:** [apps/api/src/sandbox/managers/sandbox.manager.ts:135-140](), [apps/api/src/sandbox/services/sandbox.service.ts:80-81]()

## Background Job System Overview

The backend leverages `@nestjs/schedule` for cron job management and Redis for distributed execution. For more details, see [Background Jobs and Cron System](#12.2).

### Cron Job Architecture

The backend runs multiple cron jobs using `@nestjs/schedule`:

| Job | Frequency | Purpose |
|-----|-----------|---------|
| `autostopCheck` | 10s | Stops sandboxes based on inactivity [apps/api/src/sandbox/managers/sandbox.manager.ts:97-102]() |
| `scaleDownRunnerSnapshots` | 1min | Cleans up unused snapshots on runners [apps/api/src/sandbox/managers/snapshot.manager.ts:102-106]() |
| `syncRunnerSnapshots` | 5s | Propagates snapshots to available runners [apps/api/src/sandbox/managers/snapshot.manager.ts:156-156]() |

**Sources:** [apps/api/src/sandbox/managers/sandbox.manager.ts:97-102](), [apps/api/src/sandbox/managers/snapshot.manager.ts:102-156]()

## Event-Driven Architecture Overview

The backend utilizes an event-driven architecture for internal communication. For a detailed explanation, see [Event-Driven Architecture](#12.4).

### Event Emitter Pattern

The backend uses `@nestjs/event-emitter` for internal event-driven communication:

**Event Constants:**
The codebase defines several event sets:
- `SandboxEvents`: `CREATED`, `STARTED`, `STOPPED`, `DESTROYED` [apps/api/src/sandbox/services/sandbox.service.ts:43-52]()
- `WarmPoolEvents`: `TOPUP_REQUESTED` [apps/api/src/sandbox/services/sandbox.service.ts:39-40]()

**Sources:** [apps/api/src/sandbox/services/sandbox.service.ts:38-55](), [apps/api/src/sandbox/managers/snapshot.manager.ts:35-38]()

## Database Access Patterns

The backend interacts with various databases using TypeORM and custom repository patterns. For more details, see [Data Model and Entities](#12.5) and [Multi-Database Storage Strategy](#12.7).

### Entities and Repositories

The core of the data model revolves around the `Sandbox` entity [apps/api/src/sandbox/entities/sandbox.entity.ts:56-233](), which tracks state, resource allocation, and metadata.

**Sources:** [apps/api/src/sandbox/entities/sandbox.entity.ts:56-233](), [apps/api/src/sandbox/services/sandbox.service.ts:16-19]()

## Configuration Management

The backend uses a typed configuration service to manage environment variables. For more details, see [Configuration Management](#12.6).

| Key | Environment Variable | Default |
|-----|----------------------|---------|
| `database.host` | `DB_HOST` | `db` [apps/api/.env:3-3]() |
| `redis.host` | `REDIS_HOST` | `redis` [apps/api/.env:9-9]() |
| `proxy.domain` | `PROXY_DOMAIN` | `proxy.localhost:4000` [apps/api/.env:63-63]() |
| `audit.publish.enabled` | `AUDIT_PUBLISH_ENABLED` | `false` [apps/api/src/config/configuration.ts:117-117]() |

**Sources:** [apps/api/src/config/configuration.ts:6-173](), [apps/api/.env:1-127]()

## Horizontal Scaling Considerations

The backend is designed for horizontal scaling:

- **APP_ROLE**: Can be configured as `api`, `worker`, or `all` to separate HTTP traffic from background processing [apps/api/src/config/configuration.ts:97-97]().
- **Distributed Locking**: Redis locks ensure that only one instance processes a specific sandbox state change [apps/api/src/sandbox/managers/sandbox.manager.ts:103-107]().

**Sources:** [apps/api/src/config/configuration.ts:97-97](), [apps/api/src/sandbox/managers/sandbox.manager.ts:103-107]()

---

