<!-- source: DeepWiki mcp.deepwiki.com · repo midday-ai/midday · extra page Architecture and Configuration · fetched 2026-11-12 -->

# Architecture and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup/action.yml](.github/actions/setup/action.yml)
- [.github/workflows/desktop.yml](.github/workflows/desktop.yml)
- [apps/api/.env-template](apps/api/.env-template)
- [apps/api/Dockerfile](apps/api/Dockerfile)
- [apps/api/src/schemas/bank-connections.ts](apps/api/src/schemas/bank-connections.ts)
- [apps/api/src/trpc/routers/bank-connections.ts](apps/api/src/trpc/routers/bank-connections.ts)
- [apps/dashboard/.env-example](apps/dashboard/.env-example)
- [apps/dashboard/Dockerfile](apps/dashboard/Dockerfile)
- [apps/dashboard/next.config.ts](apps/dashboard/next.config.ts)
- [apps/dashboard/sentry.edge.config.ts](apps/dashboard/sentry.edge.config.ts)
- [apps/dashboard/sentry.server.config.ts](apps/dashboard/sentry.server.config.ts)
- [apps/dashboard/src/app/[locale]/(app)/(sidebar)/error.tsx](apps/dashboard/src/app/[locale]/(app)/(sidebar)/error.tsx)
- [apps/dashboard/src/app/[locale]/(public)/oauth-callback/event-emitter.tsx](apps/dashboard/src/app/[locale]/(public)/oauth-callback/event-emitter.tsx)
- [apps/dashboard/src/app/[locale]/(public)/oauth-callback/page.tsx](apps/dashboard/src/app/[locale]/(public)/oauth-callback/page.tsx)
- [apps/dashboard/src/app/global-error.tsx](apps/dashboard/src/app/global-error.tsx)
- [apps/dashboard/src/components/add-account-button.tsx](apps/dashboard/src/components/add-account-button.tsx)
- [apps/dashboard/src/components/sheets/global-sheets-provider.tsx](apps/dashboard/src/components/sheets/global-sheets-provider.tsx)
- [apps/dashboard/src/hooks/use-app-oauth.ts](apps/dashboard/src/hooks/use-app-oauth.ts)
- [apps/dashboard/src/instrumentation-client.ts](apps/dashboard/src/instrumentation-client.ts)
- [apps/dashboard/src/instrumentation.ts](apps/dashboard/src/instrumentation.ts)
- [apps/dashboard/src/utils/oauth-message.ts](apps/dashboard/src/utils/oauth-message.ts)
- [apps/worker/Dockerfile](apps/worker/Dockerfile)
- [apps/worker/src/config.ts](apps/worker/src/config.ts)
- [packages/app-store/src/oauth-errors.ts](packages/app-store/src/oauth-errors.ts)
- [packages/cache/package.json](packages/cache/package.json)
- [packages/cache/src/redis-client.ts](packages/cache/src/redis-client.ts)
- [packages/cache/src/shared-redis.ts](packages/cache/src/shared-redis.ts)
- [packages/db/src/queries/bank-connections.ts](packages/db/src/queries/bank-connections.ts)
- [packages/logger/package.json](packages/logger/package.json)

</details>



This document describes the architectural setup and configuration of the **Dashboard Application** (running on port 3001), including Next.js configuration, runtime environments, error monitoring, environment variables, and deployment pipeline. The Dashboard is the primary user-facing Next.js application in the Midday monorepo.

For information about the API backend configuration, see [API Service](#2.3). For database configuration and connection management, see [Database Architecture](#3.2). For deployment infrastructure details, see [CI/CD and Deployment](#5.1).

## Next.js Application Architecture

The Dashboard application is built on Next.js 15 using the App Router architecture with multiple runtime targets. The application supports three execution contexts: Node.js server runtime, Edge runtime (for middleware), and client-side browser execution.

### Runtime Distribution

```mermaid
graph TB
    subgraph "Browser Runtime"
        ClientPages["Client Components<br/>page.tsx with 'use client'"]
        ClientSentry["Sentry Client SDK<br/>instrumentation-client.ts"]
        ReactQuery["TanStack Query<br/>Client-side data fetching"]
    end
    
    subgraph "Node.js Server Runtime"
        ServerComponents["Server Components<br/>page.tsx (default)"]
        ServerSentry["Sentry Server SDK<br/>sentry.server.config.ts"]
        ServerActions["Server Actions<br/>Encrypted with NEXT_SERVER_ACTIONS_ENCRYPTION_KEY"]
        TRPC["tRPC Client<br/>Server-side queries"]
    end
    
    subgraph "Edge Runtime"
        Middleware["middleware.ts<br/>Session validation"]
        EdgeSentry["Sentry Edge SDK<br/>sentry.edge.config.ts"]
        JWTValidation["Supabase JWT validation<br/>Session refresh"]
    end
    
    subgraph "Instrumentation Layer"
        InstrumentationTS["instrumentation.ts<br/>Runtime detector"]
    end
    
    InstrumentationTS -->|"NEXT_RUNTIME === 'nodejs'"| ServerSentry
    InstrumentationTS -->|"NEXT_RUNTIME === 'edge'"| EdgeSentry
    
    ClientPages --> ClientSentry
    ServerComponents --> ServerSentry
    Middleware --> EdgeSentry
    
    ServerComponents --> TRPC
    ClientPages --> ReactQuery
    
    Middleware --> JWTValidation
    ServerActions -.requires identical key across replicas.-> ServerActions
```

**Sources:** [apps/dashboard/src/instrumentation.ts:1-14](), [apps/dashboard/sentry.server.config.ts:1-21](), [apps/dashboard/sentry.edge.config.ts:1-22](), [apps/dashboard/src/instrumentation-client.ts:1-26]()

The Next.js instrumentation system detects the runtime environment and initializes the appropriate Sentry SDK. The `instrumentation.ts` file conditionally imports server or edge configuration based on the `NEXT_RUNTIME` environment variable [apps/dashboard/src/instrumentation.ts:4-10]().

### Critical Configuration: Server Actions Encryption

The Dashboard application uses Next.js Server Actions extensively for mutations. A critical requirement for multi-region deployments is that the `NEXT_SERVER_ACTIONS_ENCRYPTION_KEY` environment variable must be **identical across all replicas and regions**. This prevents "Failed to find Server Action" errors when a request is handled by a different replica than the one that rendered the page [apps/dashboard/.env-example:84-87]().

In the Docker build process, this key is passed as a build argument and exported as an environment variable to ensure consistency [apps/dashboard/Dockerfile:57-59]().

## Next.js Build Configuration

The `next.config.ts` file defines several critical optimizations for the Dashboard application:

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| **Build ID** | `generateBuildId: () => process.env.GIT_COMMIT_SHA` | Ensures all multi-region replicas share the same ID to prevent Server Action errors. |
| **Output Mode** | `output: "standalone"` | Produces a minimal production build containing only necessary files [apps/dashboard/Dockerfile:87](). |
| **Package Optimization** | `optimizePackageImports` | Reduces bundle size for libraries like `lucide-react`, `recharts`, and `framer-motion`. |
| **Transpilation** | `transpilePackages` | Transpiles shared monorepo packages like `@midday/ui` and `@midday/api`. |
| **Security Headers** | `X-Frame-Options: DENY` | Prevents clickjacking attacks by blocking iframe embedding. |

### Image Optimization
The application uses a custom image loader which interfaces with a dedicated `image-loader.ts`. Remote patterns are configured to allow images from various hostnames, specifically supporting banking institution logos via R2 and Logo.dev [apps/api/.env-template:34-41]().

**Sources:** [apps/dashboard/Dockerfile:87-89](), [apps/api/.env-template:34-41]()

## Sentry Integration Architecture

The Dashboard implements a sophisticated error tracking system with Sentry SDKs for three runtime environments: client, server, and edge. Each runtime has distinct configuration optimized for its execution context.

### Multi-Runtime Sentry Configuration

```mermaid
graph LR
    subgraph "Initialization Flow"
        NextStart["Next.js Starts"]
        Instrumentation["instrumentation.ts<br/>Runtime detection"]
    end
    
    subgraph "Server Runtime"
        ServerConfig["sentry.server.config.ts<br/>dsn: NEXT_PUBLIC_SENTRY_DSN<br/>tracesSampleRate: 0.1<br/>enableLogs: true"]
        ServerCapture["captureException()<br/>captureRequestError()"]
    end
    
    subgraph "Edge Runtime"
        EdgeConfig["sentry.edge.config.ts<br/>dsn: NEXT_PUBLIC_SENTRY_DSN<br/>tracesSampleRate: 0.1<br/>enableLogs: true"]
        EdgeCapture["Middleware errors"]
    end
    
    subgraph "Client Runtime"
        ClientConfig["instrumentation-client.ts<br/>dsn: NEXT_PUBLIC_SENTRY_DSN<br/>tracesSampleRate: 0.1<br/>replaysSessionSampleRate: 0.1<br/>replaysOnErrorSampleRate: 1.0"]
        ClientCapture["captureException()"]
    end
    
    NextStart --> Instrumentation
    
    Instrumentation -->|"process.env.NEXT_RUNTIME === 'nodejs'"| ServerConfig
    Instrumentation -->|"process.env.NEXT_RUNTIME === 'edge'"| EdgeConfig
    Instrumentation -->|"Browser bundle"| ClientConfig
    
    ServerConfig --> ServerCapture
    EdgeConfig --> EdgeCapture
    ClientConfig --> ClientCapture
```

**Sources:** [apps/dashboard/src/instrumentation.ts:1-14](), [apps/dashboard/sentry.server.config.ts:1-21](), [apps/dashboard/sentry.edge.config.ts:1-22](), [apps/dashboard/src/instrumentation-client.ts:1-26]()

### Sentry Configuration Parameters

All three Sentry configurations share common settings but with runtime-specific optimizations:

**Common Configuration:**
- `dsn`: `process.env.NEXT_PUBLIC_SENTRY_DSN` - Project identifier [apps/dashboard/sentry.server.config.ts:8]().
- `environment`: `process.env.NODE_ENV` - Typically "production" or "development" [apps/dashboard/sentry.server.config.ts:9]().
- `enabled`: Only active in production (`process.env.NODE_ENV === "production"`) [apps/dashboard/sentry.server.config.ts:10]().
- `tracesSampleRate`: `0.1` (10% of transactions) - Reduces quota consumption [apps/dashboard/sentry.server.config.ts:13]().
- `enableLogs`: `true` - Captures console logs [apps/dashboard/sentry.server.config.ts:16]().

**Sources:** [apps/dashboard/sentry.server.config.ts:7-20](), [apps/dashboard/sentry.edge.config.ts:8-21](), [apps/dashboard/src/instrumentation-client.ts:7-23]()

## Error Handling Hierarchy

The Dashboard implements a two-tier error boundary system: a global error boundary for catastrophic failures and scoped error boundaries for layout-specific errors.

### Error Boundary Architecture

```mermaid
graph TB
    subgraph "Application Root"
        RootLayout["app/layout.tsx<br/>Root layout wrapper"]
    end
    
    subgraph "Global Error Boundary"
        GlobalError["app/global-error.tsx<br/>Catches unhandled errors<br/>Full-page replacement"]
        GlobalSentry["Sentry.captureException()<br/>Production only"]
        GlobalUI["Error UI:<br/>- Error message<br/>- Support email<br/>- Error ID<br/>- Reload button"]
    end
    
    subgraph "Scoped Error Boundary"
        ScopedError["app/[locale]/(app)/(sidebar)/error.tsx<br/>Catches layout-scoped errors<br/>Preserves sidebar/header"]
        ScopedSentry["Sentry.captureException()<br/>Production only"]
        ScopedUI["Error UI:<br/>- Error message<br/>- Support email<br/>- Error ID<br/>- Reset button"]
    end
    
    RootLayout -->|"Unhandled error"| GlobalError
    GlobalError --> GlobalSentry
    GlobalError --> GlobalUI
    
    RootLayout -->|"Layout-scoped error"| ScopedError
    ScopedError --> ScopedSentry
    ScopedError --> ScopedUI
```

**Sources:** [apps/dashboard/src/app/global-error.tsx:1-55](), [apps/dashboard/src/app/[locale]/(app)/(sidebar)/error.tsx:1-55]()

### Global Error Boundary

The global error boundary at `app/global-error.tsx` is a special Next.js file that catches errors not handled by other error boundaries. It **replaces the entire application**, including the root layout [apps/dashboard/src/app/global-error.tsx:9-54]().

**Key Characteristics:**
- Receives `error: Error & { digest?: string }` prop [apps/dashboard/src/app/global-error.tsx:12]().
- Manually sets `<html>` and `<body>` tags with theme (`className="dark"`) [apps/dashboard/src/app/global-error.tsx:23-24]().
- Calls `Sentry.captureException(error)` in production via dynamic import [apps/dashboard/src/app/global-error.tsx:15-19]().
- Displays `error.digest` (Next.js-generated error ID) for debugging [apps/dashboard/src/app/global-error.tsx:38]().
- Provides reload button (`window.location.reload()`) [apps/dashboard/src/app/global-error.tsx:43]().

**Sources:** [apps/dashboard/src/app/global-error.tsx:1-55]()

## Caching and Redis Configuration

Midday uses a centralized Redis-based caching strategy via the `@midday/cache` package. This is used for session data, team permissions, and bank connection metadata.

### Redis Client Architecture

```mermaid
graph TD
    subgraph "Shared Redis Layer"
        SRC["shared-redis.ts<br/>getSharedRedisClient()"]
        Client["Bun RedisClient<br/>autoReconnect: true"]
        KeepAlive["startKeepalive()<br/>PING every 5s"]
    end

    subgraph "Cache Implementation"
        RC["redis-client.ts<br/>class RedisCache"]
        Methods["get(), set(), delete()"]
        Timeouts["withTimeout()<br/>1500ms limit"]
    end

    SRC --> Client
    RC --> SRC
    Methods --> Timeouts
    Timeouts --> Client
```

**Sources:** [packages/cache/src/shared-redis.ts:165-202](), [packages/cache/src/redis-client.ts:30-38]()

The Redis implementation uses the Bun `RedisClient` with self-healing capabilities. If a connection is lost for more than 15 seconds (`MAX_DISCONNECT_MS`), the client is automatically destroyed and recreated [packages/cache/src/shared-redis.ts:174-195](). The `RedisCache` class wraps these operations with a 1500ms timeout to ensure application responsiveness even during Redis latency spikes [packages/cache/src/redis-client.ts:6-28]().

## Build Pipeline and Optimization

The Dashboard build is optimized for performance and resource efficiency using TurboRepo and multi-stage Docker builds.

### Docker Build Pipeline

The Dashboard uses a 4-stage Dockerfile to produce a minimal production image [apps/dashboard/Dockerfile:1-103]():

1.  **Base**: Uses `oven/bun:1.3.10` [apps/dashboard/Dockerfile:2]().
2.  **Builder**: Runs `turbo prune @midday/dashboard --docker` to create a subset of the monorepo containing only the dashboard's dependencies [apps/dashboard/Dockerfile:14]().
3.  **Installer**: Installs CA certificates for Sentry CLI [apps/dashboard/Dockerfile:21](), runs `bun install` [apps/dashboard/Dockerfile:28](), and executes `turbo run build` [apps/dashboard/Dockerfile:73]().
4.  **Runner**: Copies the Next.js standalone output and static assets [apps/dashboard/Dockerfile:87-89](). It uses a custom `entrypoint.sh` to handle Git SHA and Sentry release stamping [apps/dashboard/Dockerfile:94-101]().

### Build-Time Optimizations
- **Sentry Source Maps**: Source maps are uploaded during build time using `SENTRY_AUTH_TOKEN`, `SENTRY_ORG`, and `SENTRY_PROJECT` build arguments [apps/dashboard/Dockerfile:52-54]().
- **Git SHA Stamping**: The build process captures the `GIT_COMMIT_SHA` and uses it as the `SENTRY_RELEASE` identifier [apps/dashboard/Dockerfile:70-72]().
- **Standalone Mode**: Next.js is built in standalone mode to minimize the final image size [apps/dashboard/Dockerfile:87]().

**Sources:** [apps/dashboard/Dockerfile:1-103]()

## Environment Variables and Build Args

The Dashboard requires several build-time arguments (prefixed with `NEXT_PUBLIC_`) to be baked into the client bundle during the Docker build [apps/dashboard/Dockerfile:34-50]():

| Argument | Description |
|----------|-------------|
| `NEXT_PUBLIC_SUPABASE_URL` | Supabase project endpoint [apps/dashboard/.env-example:2]() |
| `NEXT_PUBLIC_API_URL` | Backend Hono API endpoint [apps/dashboard/.env-example:6]() |
| `NEXT_PUBLIC_SENTRY_DSN` | Sentry DSN for error tracking [apps/dashboard/.env-example:63]() |
| `NEXT_PUBLIC_PLAID_ENVIRONMENT` | Plaid environment (sandbox/production) [apps/dashboard/.env-example:27]() |
| `NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY` | Stripe key for client-side payments [apps/dashboard/.env-example:79]() |

**Sources:** [apps/dashboard/Dockerfile:34-50](), [apps/dashboard/.env-example:1-92]()

---

