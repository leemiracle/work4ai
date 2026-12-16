<!-- source: DeepWiki mcp.deepwiki.com · repo langfuse/langfuse · page 5 API Layer · fetched 2026-11-19 -->

# API Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fern/apis/client/definition/score.yml](fern/apis/client/definition/score.yml)
- [fern/apis/server/definition/api.yml](fern/apis/server/definition/api.yml)
- [fern/apis/server/definition/datasets.yml](fern/apis/server/definition/datasets.yml)
- [fern/apis/server/definition/opentelemetry.yml](fern/apis/server/definition/opentelemetry.yml)
- [fern/apis/server/generators.yml](fern/apis/server/generators.yml)
- [fern/fern.config.json](fern/fern.config.json)
- [packages/shared/src/domain/scores.ts](packages/shared/src/domain/scores.ts)
- [packages/shared/src/features/scores/interfaces/api/shared.ts](packages/shared/src/features/scores/interfaces/api/shared.ts)
- [packages/shared/src/features/scores/interfaces/api/v2/endpoints.ts](packages/shared/src/features/scores/interfaces/api/v2/endpoints.ts)
- [packages/shared/src/server/ingestion/validateAndInflateScore.ts](packages/shared/src/server/ingestion/validateAndInflateScore.ts)
- [packages/shared/src/server/repositories/scores-utils.ts](packages/shared/src/server/repositories/scores-utils.ts)
- [web/public/generated/api-client/openapi.yml](web/public/generated/api-client/openapi.yml)
- [web/src/__tests__/server/scores-api-v1.servertest.ts](web/src/__tests__/server/scores-api-v1.servertest.ts)
- [web/src/__tests__/server/scores-api-v2.servertest.ts](web/src/__tests__/server/scores-api-v2.servertest.ts)
- [web/src/__tests__/server/unit/buildObservationsFilter.servertest.ts](web/src/__tests__/server/unit/buildObservationsFilter.servertest.ts)
- [web/src/__tests__/server/unit/buildScoreFilters.servertest.ts](web/src/__tests__/server/unit/buildScoreFilters.servertest.ts)
- [web/src/features/public-api/server/dailyMetrics.ts](web/src/features/public-api/server/dailyMetrics.ts)
- [web/src/features/public-api/server/observations.ts](web/src/features/public-api/server/observations.ts)
- [web/src/features/public-api/server/scores-api-service.ts](web/src/features/public-api/server/scores-api-service.ts)
- [web/src/features/public-api/server/scores.ts](web/src/features/public-api/server/scores.ts)
- [web/src/features/public-api/server/traces.ts](web/src/features/public-api/server/traces.ts)
- [web/src/pages/api/public/scores/index.ts](web/src/pages/api/public/scores/index.ts)
- [web/src/pages/api/public/v2/scores/index.ts](web/src/pages/api/public/v2/scores/index.ts)

</details>



## Purpose and Scope

This document provides a high-level overview of Langfuse's dual API architecture. It describes how Langfuse exposes its core functionality both to external clients and its internal web UI via separate API surfaces: the **Public REST API** and the **tRPC Internal API**.

- The **Public REST API** caters primarily to SDK clients, external integrations, and automation tools using standardized OpenAPI contracts with Basic Auth security [fern/apis/server/definition/api.yml:21-22]().
- The **tRPC API** serves the internal Next.js web UI with fully type-safe procedures and session-based authentication handled via `web/src/pages/api/trpc/[trpc].ts` [web/src/pages/api/trpc/[trpc].ts:17-19]().

Additional details on authentication, rate limiting, ingestion, and Model Context Protocol (MCP) integration are covered in dedicated child pages.

Sources:
- [fern/apis/server/definition/api.yml:21-22]()
- [web/src/pages/api/trpc/[trpc].ts:17-19]()

---

## Dual API Architecture

Langfuse's API layer bridges clients with underlying data sources and services through parallel architectures, mapping external requests to internal domain routers and repository layers.

Title: "Dual API Architecture Code Entity Mapping"
```mermaid
graph TB
    subgraph "Client_Layer"
        SDK["Langfuse SDKs<br/>(Python, JS)"]
        Browser["Web Browser<br/>(React / Next.js)"]
        ThirdParty["Third-party Tools<br/>(curl, Postman)"]
        MCPClient["AI Assistants<br/>(Claude, etc.)"]
    end
    
    subgraph "API_Layer_Code_Entities"
        REST["Public REST API<br/>(/api/public/*)"]
        TRPC["tRPC API Handler<br/>web/src/pages/api/trpc/[trpc].ts"]
        MCP["MCP Server<br/>(/api/public/mcp/*)"]
        
        subgraph "tRPC_Routers_Code"
            AppRouter["appRouter<br/>web/src/server/api/root.ts"]
            TraceRouter["traceRouter<br/>(Traces Domain)"]
            ObsRouter["observationsRouter<br/>(Observations Domain)"]
        end
    end
    
    subgraph "Authentication_Services_Code"
        BasicAuth["ApiAuthService<br/>Basic Auth (API Keys)"]
        SessionAuth["createTRPCContext<br/>NextAuth.js Sessions"]
    end
    
    subgraph "Data_Access_Layer_Code"
        Repo["Repository Layer<br/>packages/shared/src/server/repositories/"]
        Prisma["PostgreSQL<br/>(prisma)"]
        CH["ClickHouse<br/>(ClickHouse Client)"]
        Redis["Redis<br/>(Rate Limiting)"]
    end
    
    SDK --> REST
    ThirdParty --> REST
    Browser --> TRPC
    MCPClient --> MCP
    
    REST --> BasicAuth
    MCP --> BasicAuth
    TRPC --> SessionAuth
    
    TRPC --> AppRouter
    AppRouter --> TraceRouter
    AppRouter --> ObsRouter
    
    BasicAuth --> Redis
    Repo --> Prisma
    Repo --> CH
```

Sources:
- [web/src/pages/api/trpc/[trpc].ts:1-37]()
- [web/src/utils/api.ts:30]()

### Architectural Summary

| Aspect | Public REST API | tRPC Internal API |
|---|---|---|
| **Primary Clients** | SDKs, CLI, external integrations | Web UI React frontend (`web/src/utils/api.ts`) [web/src/utils/api.ts:2-4]() |
| **Authentication** | Basic Auth with API keys (`ApiAuthService`) [fern/apis/server/definition/api.yml:21-22]() | NextAuth.js session-based auth [web/src/pages/api/trpc/[trpc].ts:19]() |
| **Type Safety** | OpenAPI (Fern) spec with Zod validation [fern/apis/server/definition/api.yml:1-33]() | Full TypeScript with Zod & `initTRPC` [web/src/utils/api.ts:20-22]() |
| **API Base Path** | `/api/public/*` | `/api/trpc/*` [web/src/pages/api/trpc/[trpc].ts:1-37]() |
| **Error Handling** | `BaseError`, HTTP status codes | Middleware with error handling (`TRPCError`, `reportTRPCError`) [web/src/pages/api/trpc/[trpc].ts:27]() |
| **Implementation** | Next.js API route handlers | `createNextApiHandler` wrapping `appRouter` [web/src/pages/api/trpc/[trpc].ts:1-37]() |

This architecture cleanly separates the responsibilities and security domains of external programmatic access and internal UI operation.

Sources:
- [fern/apis/server/definition/api.yml:1-33]()
- [web/src/pages/api/trpc/[trpc].ts:1-37]()
- [web/src/utils/api.ts:2-22]()

---

## 5.1 Public REST API

The Public REST API provides a comprehensive, language-agnostic interface for ingestion, data querying, and management operations. It is defined via Fern definitions and auto-generated to OpenAPI, supporting Basic Auth with API keys [fern/apis/server/definition/api.yml:21-22]().

Title: "Public REST API Entity and Route Mapping"
```mermaid
graph LR
    subgraph "FernDefinitions"
        IngestionYml["fern/apis/server/definition/opentelemetry.yml"]
        TraceYml["fern/apis/server/definition/trace.yml"]
        ObsYml["fern/apis/server/definition/observations.yml"]
        ScoresYml["fern/apis/server/definition/scores.yml"]
        DatasetsYml["fern/apis/server/definition/datasets.yml"]
        ApiYml["fern/apis/server/definition/api.yml"]
        MetricsYml["fern/apis/server/definition/metrics.yml"]
    end
    
    subgraph "NextApiRoutes"
        RouteIngestion["/api/public/otel/v1/traces"]
        RouteObsV2["/api/public/v2/observations"]
        RouteScores["/api/public/v2/scores"]
        RouteDatasets["/api/public/v2/datasets"]
        RouteAnnotationQueues["/api/public/annotation-queues"]
        RouteMetricsV2["/api/public/v2/metrics"]
    end
    
    IngestionYml --> RouteIngestion
    TraceYml --> RouteObsV2
    ObsYml --> RouteObsV2
    ScoresYml --> RouteScores
    DatasetsYml --> RouteDatasets
    ApiYml --> RouteAnnotationQueues
    MetricsYml --> RouteMetricsV2
```

Sources:
- [fern/apis/server/definition/opentelemetry.yml:1-10]()
- [fern/apis/server/definition/trace.yml:1-10]()
- [fern/apis/server/definition/observations.yml:1-42]()
- [fern/apis/server/definition/scores.yml:1-18]()
- [fern/apis/server/definition/datasets.yml:1-51]()
- [fern/apis/server/definition/api.yml:1-33]()
- [fern/apis/server/definition/metrics.yml:1-12]()

### Highlights

- **Ingestion Endpoint:** Supports OpenTelemetry traces via `/api/public/otel/v1/traces` [fern/apis/server/definition/opentelemetry.yml:9-10](). Other public API write and read endpoints may have a delay of about 10 minutes [fern/apis/server/definition/api.yml:5]().
- **CRUD Operations:** Provides endpoints for managing datasets [fern/apis/server/definition/datasets.yml:9-35](), observations [fern/apis/server/definition/observations.yml:5-42](), scores [fern/apis/server/definition/scores.yml:5-18](), and traces [fern/apis/server/definition/trace.yml:2-10]().
- **Metrics API:** The `/api/public/v2/metrics` endpoint provides optimized performance for querying metrics, supporting `observations`, `scores-numeric`, `scores-boolean`, and `scores-categorical` views [fern/apis/server/definition/metrics.yml:10-12]().
- **Filtering & Pagination:** Implements cursor-based pagination, flexible filtering, and selective field retrieval [web/src/features/public-api/server/traces.ts:20-42](), [web/src/features/public-api/server/observations.ts:35-45](), [web/src/features/public-api/server/dailyMetrics.ts:74-78]().

For details, see [Public REST API](#5.1).

Sources:
- [fern/apis/server/definition/opentelemetry.yml:9-10]()
- [fern/apis/server/definition/api.yml:5]()
- [fern/apis/server/definition/datasets.yml:9-35]()
- [fern/apis/server/definition/observations.yml:5-42]()
- [fern/apis/server/definition/scores.yml:5-18]()
- [fern/apis/server/definition/trace.yml:2-10]()
- [fern/apis/server/definition/metrics.yml:10-12]()
- [web/src/features/public-api/server/traces.ts:20-42]()
- [web/src/features/public-api/server/observations.ts:35-45]()
- [web/src/features/public-api/server/dailyMetrics.ts:74-78]()

---

## 5.2 tRPC Internal API

The tRPC API is designed exclusively for the Langfuse Next.js web application, enabling rich, type-safe communication between frontend components and backend routers via `web/src/pages/api/trpc/[trpc].ts` [web/src/pages/api/trpc/[trpc].ts:1-37]().

Title: "tRPC Internal API Router Structure"
```mermaid
graph TB
    subgraph "Frontend_Client"
        UI["React Frontend Components"]
        APIUtils["createTRPCNext client utilities<br/>(web/src/utils/api.ts)"]
    end
    
    subgraph "Backend_tRPC_Layer"
        Handler["Next API Handler<br/>web/src/pages/api/trpc/[trpc].ts"]
        AppRouter["appRouter<br/>(web/src/server/api/root.ts)"]
        TraceRouter["traceRouter<br/>(Traces Domain)"]
        ObsRouter["observationsRouter<br/>(Observations Domain)"]
        PromptRouter["promptsRouter<br/>(Prompts Domain)"]
    end
    
    UI --> APIUtils
    APIUtils --> Handler
    Handler --> AppRouter
    AppRouter --> TraceRouter
    AppRouter --> ObsRouter
    AppRouter --> PromptRouter
```

Sources:
- [web/src/pages/api/trpc/[trpc].ts:1-37]()
- [web/src/utils/api.ts:2-20]()

### Key Characteristics

- **Centralized Router:** Combines modular routers managed by `appRouter` inside Next.js API handlers [web/src/pages/api/trpc/[trpc].ts:17-19]().
- **Strong Typing & Error Handling:** Request parameters and responses are fully typed using TypeScript, with errors processed by `reportTRPCError` [web/src/pages/api/trpc/[trpc].ts:27]().
- **Client Utilities:** React frontend uses exported `api` utilities created by `@trpc/next` [web/src/utils/api.ts:20-21]().

For details, see [tRPC Internal API](#5.2).

Sources:
- [web/src/pages/api/trpc/[trpc].ts:1-37]()
- [web/src/utils/api.ts:20-21]()

---

## 5.3 API Authentication & Rate Limiting

Langfuse's API security applies uniformly across both API surfaces to protect access and ensure fair resource utilization.

- **Authentication Mechanisms:** Public REST API and MCP Server use API Key-based Basic Auth verified by `ApiAuthService`. tRPC API uses session-based authentication with NextAuth.js via `createTRPCContext` [web/src/pages/api/trpc/[trpc].ts:19]().
- **Rate Limiting:** Implemented using Redis to throttle incoming requests, with distinct limits for ingestion workloads versus general API operations.

For details, see [API Authentication & Rate Limiting](#5.3).

Sources:
- [fern/apis/server/definition/api.yml:21-22]()
- [web/src/pages/api/trpc/[trpc].ts:19]()

---

## 5.4 MCP Server

The Model Context Protocol (MCP) server is a specialized API surface enabling AI assistants and integrations to interface with Langfuse at a deeper level.

- **Stateless, Per-Request Architecture:** Each MCP request is processed independently, authenticating via standard API keys.
- **Tool and Prompt Management:** Exposes tools for interacting with prompt versions, datasets, evaluators, annotation queues, and score configurations.

For details, see [MCP Server](#5.4).

Sources:
- [fern/apis/server/definition/api.yml:21-22]()

---

# Summary

The API Layer in Langfuse exposes its core functionalities in a clean, robust, and secure manner through two tailored APIs:
- The **Public REST API** provides extensive ingestion, query, and management capabilities with broad SDK and integration support.
- The **tRPC API** powers the internal web UI with a fully type-safe, session-guarded communication mechanism (`web/src/pages/api/trpc/[trpc].ts`) [web/src/pages/api/trpc/[trpc].ts:1-37]().

For each area, see the linked child pages for comprehensive technical details and best practices.

Sources:
- [web/src/pages/api/trpc/[trpc].ts:1-37]()

---

