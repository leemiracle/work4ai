<!-- source: DeepWiki mcp.deepwiki.com · repo calcom/cal.diy · page 6 Platform API (v2) · fetched 2026-11-19 -->

# Platform API (v2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/api/v2/.env.example](apps/api/v2/.env.example)
- [apps/api/v2/src/app.controller.ts](apps/api/v2/src/app.controller.ts)
- [apps/api/v2/src/app.module.ts](apps/api/v2/src/app.module.ts)
- [apps/api/v2/src/bootstrap.ts](apps/api/v2/src/bootstrap.ts)
- [apps/api/v2/src/config/app.ts](apps/api/v2/src/config/app.ts)
- [apps/api/v2/src/config/type.ts](apps/api/v2/src/config/type.ts)
- [apps/api/v2/src/env.ts](apps/api/v2/src/env.ts)
- [apps/api/v2/src/lib/logger.ts](apps/api/v2/src/lib/logger.ts)
- [apps/api/v2/src/lib/throttler-guard.ts](apps/api/v2/src/lib/throttler-guard.ts)
- [apps/api/v2/src/main.ts](apps/api/v2/src/main.ts)
- [apps/api/v2/src/middleware/app.logger.middleware.ts](apps/api/v2/src/middleware/app.logger.middleware.ts)
- [apps/api/v2/src/middleware/app.rewrites.middleware.ts](apps/api/v2/src/middleware/app.rewrites.middleware.ts)
- [apps/api/v2/src/modules/auth/guards/permissions/permissions.guard.spec.ts](apps/api/v2/src/modules/auth/guards/permissions/permissions.guard.spec.ts)
- [apps/api/v2/src/modules/auth/guards/permissions/permissions.guard.ts](apps/api/v2/src/modules/auth/guards/permissions/permissions.guard.ts)
- [apps/api/v2/src/modules/prisma/prisma-read.service.ts](apps/api/v2/src/modules/prisma/prisma-read.service.ts)
- [apps/api/v2/src/modules/prisma/prisma-worker.module.ts](apps/api/v2/src/modules/prisma/prisma-worker.module.ts)
- [apps/api/v2/src/modules/prisma/prisma-write.service.ts](apps/api/v2/src/modules/prisma/prisma-write.service.ts)
- [apps/api/v2/src/modules/prisma/prisma.module.ts](apps/api/v2/src/modules/prisma/prisma.module.ts)
- [apps/api/v2/src/swagger/generate-swagger-script.ts](apps/api/v2/src/swagger/generate-swagger-script.ts)
- [apps/api/v2/src/vercel-webhook.controller.e2e-spec.ts](apps/api/v2/src/vercel-webhook.controller.e2e-spec.ts)
- [apps/api/v2/src/vercel-webhook.controller.ts](apps/api/v2/src/vercel-webhook.controller.ts)
- [apps/api/v2/src/vercel-webhook.guard.ts](apps/api/v2/src/vercel-webhook.guard.ts)
- [apps/api/v2/test/setEnvVars.ts](apps/api/v2/test/setEnvVars.ts)
- [biome.json](biome.json)

</details>



The Platform API (v2) serves as a headless scheduling interface for Cal.diy, built on NestJS. It provides a robust and versioned set of REST endpoints, allowing developers to integrate scheduling capabilities into their own applications. This API is the primary programmatic interface for interacting with core features such as managing bookings, event types, and user availability.

This page provides a high-level overview of the API's architecture, versioning strategy, and module structure. Detailed information about specific API domains, including application bootstrap, endpoint specifics, and OAuth client management, can be found in the linked child pages.

## Architecture Overview

The Platform API (v2) is a NestJS application, leveraging its modular structure and dependency injection capabilities. It is designed to be deployed in a serverless environment, with specific adaptations for platforms like Vercel. The API handles various concerns including authentication, authorization, request validation, rate limiting, and logging.

### High-Level API v2 Architecture

```mermaid
graph TD
    A["Client Application"] -->|HTTP/HTTPS| B["NestExpressApplication"]
    B --> C{"CustomThrottlerGuard"}
    C --> D["AuthModule / PermissionsGuard"]
    D --> E["EndpointsModule"]
    E --> F["PrismaReadService / PrismaWriteService"]
    F --> G[("PostgreSQL")]
    E --> H["RedisService"]
    H --> I[("Redis")]

    subgraph "apps/api/v2/src"
        B
        C
        D
        E
        F
        H
    end

    subgraph "Data Layer"
        G
        I
    end
```
Sources: [apps/api/v2/src/app.module.ts:27-85](), [apps/api/v2/src/main.ts:109-122](), [apps/api/v2/src/lib/throttler-guard.ts:31-52]()

## Versioning Strategy

The API employs a strict versioning strategy to ensure backward compatibility. Versioning is primarily managed through URL prefixes (e.g., `/v2/`) and the `API_VERSIONS_VALUES` constant used in controllers [apps/api/v2/src/vercel-webhook.controller.ts:19-22](). This allows for independent evolution of different API resources.

## Application Bootstrap & Configuration

The NestJS application for API v2 is bootstrapped in `apps/api/v2/src/main.ts` and `apps/api/v2/src/bootstrap.ts`. This process involves setting up the `NestExpressApplication` instance, configuring global pipes, interceptors, and CORS. Environment variables are managed through `apps/api/v2/src/env.ts` and `apps/api/v2/src/config/app.ts`, providing a structured `AppConfig` type for application settings [apps/api/v2/src/config/type.ts:1-40]().

Swagger documentation is generated during development to provide an interactive API reference [apps/api/v2/src/main.ts:69-72](). The application includes a `CustomThrottlerGuard` that integrates with Redis via `ThrottlerStorageRedisService` to enforce rate limits based on API keys, OAuth clients, or IP addresses [apps/api/v2/src/lib/throttler-guard.ts:31-69](). For Vercel deployments, a specific serverless handler is exported to manage the Express instance within a serverless lifecycle [apps/api/v2/src/main.ts:84-104]().

For a detailed breakdown of the application bootstrap, configuration, and global handlers, see [API v2 Application Bootstrap & Configuration](#6.1).

Sources:
- [apps/api/v2/src/main.ts:26-50]()
- [apps/api/v2/src/bootstrap.ts]()
- [apps/api/v2/src/env.ts:1-46]()
- [apps/api/v2/src/config/app.ts:4-53]()
- [apps/api/v2/src/lib/throttler-guard.ts:31-139]()

## Module Structure

The API v2 is organized into various NestJS modules, each responsible for a specific domain. The `AppModule` [apps/api/v2/src/app.module.ts:27-62]() acts as the root module, importing and orchestrating feature modules:

- **AuthModule**: Handles authentication and authorization concerns.
- **EndpointsModule**: Contains the core API endpoints for various resources.
- **PrismaModule**: Integrates Prisma ORM, utilizing `PrismaReadService` and `PrismaWriteService` for database interactions with configurable connection pooling [apps/api/v2/src/modules/prisma/prisma-read.service.ts:10-15](), [apps/api/v2/src/modules/prisma/prisma-write.service.ts:18-21]().
- **RedisModule**: Provides Redis client services via `RedisService` for caching and rate limiting storage [apps/api/v2/src/app.module.ts:36-57]().

### Core API v2 Modules and Data Services

```mermaid
graph TD
    A["AppModule"] --> B["AuthModule"]
    A --> C["EndpointsModule"]
    A --> D["PrismaModule"]
    A --> E["RedisModule"]
    
    D --> F["PrismaReadService"]
    D --> G["PrismaWriteService"]
    
    F --> H["PrismaClient (Read)"]
    G --> I["PrismaClient (Write)"]
    
    E --> J["RedisService"]
    J --> K["ThrottlerStorageRedisService"]
```
Sources: [apps/api/v2/src/app.module.ts:27-62](), [apps/api/v2/src/modules/prisma/prisma-read.service.ts:10-15](), [apps/api/v2/src/modules/prisma/prisma-write.service.ts:18-21]()

## API Endpoints: Bookings, Event Types & Slots

The Platform API (v2) exposes a comprehensive set of REST endpoints for managing scheduling-related entities. These include operations for:

- **Bookings**: Creating, retrieving, rescheduling, and canceling bookings.
- **Event Types**: CRUD operations for event types, including support for team event types and customizable booking fields.
- **Slots**: Retrieving available time slots and reserving them.

The API uses `PrismaReadService` for fetching availability and `PrismaWriteService` for persisting new bookings and event type changes.

For detailed information on these endpoints, their request/response DTOs, and usage examples, refer to [API v2 Endpoints: Bookings, Event Types & Slots](#6.2).

Sources:
- [apps/api/v2/src/modules/prisma/prisma-read.service.ts:10-15]()
- [apps/api/v2/src/modules/prisma/prisma-write.service.ts:18-21]()

## Organizations & OAuth Client Management

The API v2 includes modules for managing organizations and OAuth clients, which are crucial for platform integrations:

- **OAuth Client CRUD**: Endpoints for managing OAuth clients.
- **Managed User Management**: Programmatic user creation and management.
- **OAuth Flow**: Support for the standard OAuth authorization code flow, managed by `AuthModule`.
- **Webhook Management**: Configuration of webhooks for real-time event notifications.

The `PermissionsGuard` ensures that requests are authorized based on the scope of the API key or OAuth token provided [apps/api/v2/src/modules/auth/guards/permissions/permissions.guard.ts]().

For an in-depth look at organization and OAuth client management, see [API v2 Organizations & OAuth Client Management](#6.3).

Sources:
- [apps/api/v2/src/app.module.ts:60]()
- [apps/api/v2/src/modules/auth/guards/permissions/permissions.guard.ts]()

---

