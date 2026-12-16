<!-- source: DeepWiki mcp.deepwiki.com · repo OpenCTI-Platform/opencti · page 2 Backend Core Architecture · fetched 2026-11-19 -->

# Backend Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/administration/cookies.md](docs/docs/administration/cookies.md)
- [docs/docs/deployment/advanced/ai-import-document.md](docs/docs/deployment/advanced/ai-import-document.md)
- [docs/docs/deployment/advanced/liveness-probe.md](docs/docs/deployment/advanced/liveness-probe.md)
- [docs/docs/deployment/advanced/rate-limiting.md](docs/docs/deployment/advanced/rate-limiting.md)
- [docs/docs/deployment/advanced/rollover.md](docs/docs/deployment/advanced/rollover.md)
- [opencti-platform/opencti-front/src/private/components/cases/tasks/TaskPopover.tsx](opencti-platform/opencti-front/src/private/components/cases/tasks/TaskPopover.tsx)
- [opencti-platform/opencti-graphql/patch/graphql-17.patch](opencti-platform/opencti-graphql/patch/graphql-17.patch)
- [opencti-platform/opencti-graphql/src/boot.ts](opencti-platform/opencti-graphql/src/boot.ts)
- [opencti-platform/opencti-graphql/src/config/tracing.ts](opencti-platform/opencti-graphql/src/config/tracing.ts)
- [opencti-platform/opencti-graphql/src/database/migration-metrics.ts](opencti-platform/opencti-graphql/src/database/migration-metrics.ts)
- [opencti-platform/opencti-graphql/src/database/migration.js](opencti-platform/opencti-graphql/src/database/migration.js)
- [opencti-platform/opencti-graphql/src/graphql/featureFlagDirective.ts](opencti-platform/opencti-graphql/src/graphql/featureFlagDirective.ts)
- [opencti-platform/opencti-graphql/src/graphql/graphql.js](opencti-platform/opencti-graphql/src/graphql/graphql.js)
- [opencti-platform/opencti-graphql/src/graphql/loggerPlugin.js](opencti-platform/opencti-graphql/src/graphql/loggerPlugin.js)
- [opencti-platform/opencti-graphql/src/graphql/telemetryPlugin.js](opencti-platform/opencti-graphql/src/graphql/telemetryPlugin.js)
- [opencti-platform/opencti-graphql/src/http/httpConfig.ts](opencti-platform/opencti-graphql/src/http/httpConfig.ts)
- [opencti-platform/opencti-graphql/src/http/httpLiveness.ts](opencti-platform/opencti-graphql/src/http/httpLiveness.ts)
- [opencti-platform/opencti-graphql/src/http/httpServer.js](opencti-platform/opencti-graphql/src/http/httpServer.js)
- [opencti-platform/opencti-graphql/src/http/httpUtils.ts](opencti-platform/opencti-graphql/src/http/httpUtils.ts)
- [opencti-platform/opencti-graphql/src/initialization.ts](opencti-platform/opencti-graphql/src/initialization.ts)
- [opencti-platform/opencti-graphql/src/lock/child-lock.manager.ts](opencti-platform/opencti-graphql/src/lock/child-lock.manager.ts)
- [opencti-platform/opencti-graphql/src/lock/master-lock.js](opencti-platform/opencti-graphql/src/lock/master-lock.js)
- [opencti-platform/opencti-graphql/tests/01-unit/database/migration-metrics-test.ts](opencti-platform/opencti-graphql/tests/01-unit/database/migration-metrics-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/graphql/featureFlagDirective-test.ts](opencti-platform/opencti-graphql/tests/01-unit/graphql/featureFlagDirective-test.ts)
- [opencti-platform/opencti-graphql/tests/01-unit/http/httpUtils-test.ts](opencti-platform/opencti-graphql/tests/01-unit/http/httpUtils-test.ts)
- [opencti-platform/opencti-graphql/tests/21-integration/malformed-request-test.ts](opencti-platform/opencti-graphql/tests/21-integration/malformed-request-test.ts)
- [opencti-platform/opencti-graphql/tests/21-integration/stream-resolution-test.ts](opencti-platform/opencti-graphql/tests/21-integration/stream-resolution-test.ts)
- [opencti-platform/opencti-graphql/vitest.config.ci-integration-sync.ts](opencti-platform/opencti-graphql/vitest.config.ci-integration-sync.ts)
- [opencti-platform/opencti-graphql/vitest.config.ci-integration.ts](opencti-platform/opencti-graphql/vitest.config.ci-integration.ts)
- [opencti-platform/opencti-graphql/vitest.config.ci-rules-and-others.ts](opencti-platform/opencti-graphql/vitest.config.ci-rules-and-others.ts)
- [opencti-platform/opencti-graphql/vitest.config.ci-unit.ts](opencti-platform/opencti-graphql/vitest.config.ci-unit.ts)
- [opencti-platform/opencti-graphql/vitest.config.dev.ts](opencti-platform/opencti-graphql/vitest.config.dev.ts)
- [opencti-platform/opencti-graphql/vitest.config.integration.ts](opencti-platform/opencti-graphql/vitest.config.integration.ts)
- [opencti-platform/opencti-graphql/vitest.config.ts](opencti-platform/opencti-graphql/vitest.config.ts)

</details>



## Purpose and Scope

This document presents a high-level overview of the OpenCTI backend GraphQL server internals (`opencti-graphql`). It outlines the core HTTP server layer, middleware abstractions, event-streaming mechanisms, and the main service infrastructure that supports platform functionalities. This page acts as a parent, linking to detailed child pages covering each major subsystem in depth.

For focused documentation, please refer to these child pages:
- [GraphQL API Server](#2.1) — Detailed GraphQL schema, Apollo Server setup, HTTP endpoints, authentication middleware, and API request lifecycle.
- [Database Middleware and Search Engine](#2.2) — Middleware abstraction, Elasticsearch/OpenSearch integration, query building, indexing, and data access.
- [Redis Event Streaming](#2.3) — Redis Streams as event bus, event publishing/consumption, pub/sub, distributed locking, and cache synchronization.
- [Manager Services](#2.4) — Background manager services like History, Rule, Activity, Sync, Connector, and others.
- [File Storage System](#2.5) — MinIO/S3 file storage, upload handling, artifact processing, metadata, indexing, and access control.

---

## High-Level Architecture

The OpenCTI backend is a Node.js application based on Express and Apollo Server. It orchestrates platform operations through a GraphQL API for synchronous queries/mutations, Server-Sent Events (SSE) for real-time streaming, and additional REST endpoints for specialized protocols (e.g., TAXII 2.1, CSV feeds).

### Core Components Diagram

Title: "Backend Subsystem Interaction Overview"

```mermaid
graph TB
    subgraph "HTTP Layer"
        EXPRESS["ExpressApp"]
        APOLLO["ApolloServer"]
    end
    
    subgraph "GraphQL API Layer"
        SCHEMA["GraphQLSchema"]
        ARMOR["ApolloArmor"]
    end
    
    subgraph "Database Layer"
        ENGINE["SearchEngine"]
        REDIS["RedisClient"]
    end
    
    EXPRESS --> APOLLO
    APOLLO --> SCHEMA
    APOLLO --> ARMOR
    SCHEMA --> ENGINE
    SCHEMA --> REDIS
```

Sources:
- [opencti-platform/opencti-graphql/src/http/httpServer.js:86-160]()
- [opencti-platform/opencti-graphql/src/graphql/graphql.js:16-132]()

---

## Core Server Infrastructure

### HTTP Server Layer

The HTTP backend is configured in `httpServer.js` and built on Express.js [opencti-platform/opencti-graphql/src/http/httpServer.js:86-117](). It exposes HTTP/HTTPS endpoints, rate-limiting (`express-rate-limit`), session management (`express-session`), and security middleware via `helmet` [opencti-platform/opencti-graphql/src/http/httpUtils.ts:152-183]().

Key mechanisms include:
- Rate limiting applied before session creation to prevent resource exhaustion [opencti-platform/opencti-graphql/src/http/httpServer.js:91-93]().
- Passport integration for authentication strategy handling [opencti-platform/opencti-graphql/src/http/httpServer.js:94-95]().
- WebSocket server integration (`graphql-ws`) for real-time GraphQL subscriptions sharing session context [opencti-platform/opencti-graphql/src/http/httpServer.js:122-132]().

Sources:
- [opencti-platform/opencti-graphql/src/http/httpServer.js:86-168]()
- [opencti-platform/opencti-graphql/src/http/httpUtils.ts:152-183]()

### GraphQL API Server

The GraphQL layer uses Apollo Server configured in `graphql.js`, with integrated protection mechanisms managed by `ApolloArmor`, query validation plugins (`graphql-constraint-directive`), and alias batching controls (`graphql-no-alias`) [opencti-platform/opencti-graphql/src/graphql/graphql.js:1-68]().

Additional plugins include:
- `loggerPlugin` for API call logging, redaction of sensitive input fields, and performance metrics [opencti-platform/opencti-graphql/src/graphql/loggerPlugin.js:36-128]().
- `telemetryPlugin` for request duration histograms and error counters via `meterManager` [opencti-platform/opencti-graphql/src/graphql/telemetryPlugin.js:23-52]().
- Tracing and performance monitoring hooks [opencti-platform/opencti-graphql/src/config/tracing.ts:14-129]().

Sources:
- [opencti-platform/opencti-graphql/src/graphql/graphql.js:1-134]()
- [opencti-platform/opencti-graphql/src/graphql/loggerPlugin.js:36-128]()
- [opencti-platform/opencti-graphql/src/graphql/telemetryPlugin.js:23-52]()

---

## Subsystem Overviews and Child Page Links

### 2.1 GraphQL API Server
Covers the complete GraphQL schema definition, Apollo Server setup, HTTP endpoints, authentication middleware, error handling, and directives like `@auth` and `@constraint`.
For details, see [GraphQL API Server](#2.1).

### 2.2 Database Middleware and Search Engine
Explains the middleware abstraction layer, Elasticsearch/OpenSearch integration, dynamic query building, document indexing, and upsert logic.
For details, see [Database Middleware and Search Engine](#2.2).

### 2.3 Redis Event Streaming
Documents Redis Streams acting as the core platform event bus, event publishing and stream consumption patterns, pub/sub, distributed locking via `master-lock.js`, and cache synchronization across API nodes.
For details, see [Redis Event Streaming](#2.3).

### 2.4 Manager Services
Covers background manager services (History, Rule, Publisher, Activity, Sync, Connector, Expired, Indicator Decay, Telemetry, File Index, Data Sanity, Hub Registration, PIR) and the manager module lifecycle.
For details, see [Manager Services](#2.4).

### 2.5 File Storage System
Explains file storage architecture using MinIO/S3, upload handling, artifact processing, metadata management, file indexing for search, and access control policies.
For details, see [File Storage System](#2.5).

---

## Summary Diagram Bridging Natural Language to Key Code Entities

Title: "Mapping Core Architecture Concepts to Code Entities"

```mermaid
graph TD
    HTTP_Layer["HTTPServerLayer"]
    GraphQL_Server["GraphQLServer"]
    Lock_System["DistributedLocking"]
    Tracing_Metrics["MetricsAndTelemetry"]

    HttpServerFile["httpServer.js"]
    GraphqlFile["graphql.js"]
    MasterLockFile["master-lock.js"]
    TracingFile["tracing.ts"]

    HTTP_Layer --> HttpServerFile
    GraphQL_Server --> GraphqlFile
    Lock_System --> MasterLockFile
    Tracing_Metrics --> TracingFile
```

Sources:
- [opencti-platform/opencti-graphql/src/http/httpServer.js:86-117]()
- [opencti-platform/opencti-graphql/src/graphql/graphql.js:16-132]()
- [opencti-platform/opencti-graphql/src/lock/master-lock.js:35-72]()
- [opencti-platform/opencti-graphql/src/config/tracing.ts:14-129]()

---

## Next Steps

Navigate to the specialized child pages for granular technical details:
- [GraphQL API Server](#2.1)
- [Database Middleware and Search Engine](#2.2)
- [Redis Event Streaming](#2.3)
- [Manager Services](#2.4)
- [File Storage System](#2.5)

---

