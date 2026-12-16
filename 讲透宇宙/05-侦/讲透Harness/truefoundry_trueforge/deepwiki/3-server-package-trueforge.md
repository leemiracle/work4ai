<!-- source: DeepWiki mcp.deepwiki.com · repo truefoundry/trueforge · page 3 Server Package (`trueforge`) · fetched 2026-11-13 -->

# Server Package (`trueforge`)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/trueforge/scripts/write-openapi.ts](packages/trueforge/scripts/write-openapi.ts)
- [packages/trueforge/src/apis/agentImport.ts](packages/trueforge/src/apis/agentImport.ts)
- [packages/trueforge/src/app.ts](packages/trueforge/src/app.ts)
- [packages/trueforge/src/auth/middleware.ts](packages/trueforge/src/auth/middleware.ts)
- [packages/trueforge/src/controller/Controller.ts](packages/trueforge/src/controller/Controller.ts)
- [packages/trueforge/src/db/postgres/migrations/20260831_000001_session_external_id.ts](packages/trueforge/src/db/postgres/migrations/20260831_000001_session_external_id.ts)
- [packages/trueforge/src/db/postgres/session-store/PostgresSessionStore.ts](packages/trueforge/src/db/postgres/session-store/PostgresSessionStore.ts)
- [packages/trueforge/src/db/postgres/sqlExpressions.ts](packages/trueforge/src/db/postgres/sqlExpressions.ts)
- [packages/trueforge/src/db/sqlite/migrations/20260831_000001_session_external_id.ts](packages/trueforge/src/db/sqlite/migrations/20260831_000001_session_external_id.ts)
- [packages/trueforge/src/main.ts](packages/trueforge/src/main.ts)
- [packages/trueforge/src/truefoundry/TrueFoundryAgentStore.ts](packages/trueforge/src/truefoundry/TrueFoundryAgentStore.ts)
- [packages/trueforge/src/truefoundry/TrueFoundryServiceFoundryServerClient.ts](packages/trueforge/src/truefoundry/TrueFoundryServiceFoundryServerClient.ts)
- [packages/trueforge/tests/unit/truefoundry/TrueFoundryAgentStore.test.ts](packages/trueforge/tests/unit/truefoundry/TrueFoundryAgentStore.test.ts)
- [packages/trueforge/tsup.config.ts](packages/trueforge/tsup.config.ts)

</details>



The `trueforge` package implements the production HTTP server and CLI for the TrueFoundry platform. Built on the [Hono](https://hono.dev/) framework, it provides a high-performance, OpenAPI-compliant API that bridges the core agent runtime (`trueforge-core`) with persistent storage and external clients [packages/trueforge/src/main.ts:2-11](). The server operates in two primary modes: a single-process **Standalone** mode (`STANDALONE=true`) using SQLite and no Redis, and a multi-replica **Distributed** mode (`STANDALONE=false`) using Postgres and Redis [packages/trueforge/src/main.ts:6-11]().

### System Architecture Overview

The server acts as the orchestration layer, managing the lifecycle of agent sessions, turns, and provider configurations. It integrates authentication, database migrations, and a YAML-based catalog system to provide a ready-to-use agentic infrastructure.

#### Code Entity Map: Server Bootstrapping
The following diagram maps the high-level boot process to the specific code entities responsible for initialization.

```mermaid
graph TD
  subgraph "Entry Points"
    Main["main.ts"]
    CLI["cli.ts"]
    ControllerEntry["controller-main.ts"]
  end

  subgraph "Configuration & Validation"
    Config["config.ts"]
  end

  subgraph "Runtime Infrastructure"
    App["app.ts:createServerApp()"]
    Logger["logger.ts:createServerLogger()"]
    Registry["ActiveTurnRegistry"]
    Ctrl["Controller.ts:Controller"]
  end

  Main --> Config
  Main --> Logger
  Main --> App
  ControllerEntry --> Ctrl
  App --> Registry
```
Sources: [packages/trueforge/src/main.ts:1-33](), [packages/trueforge/src/app.ts:149-167](), [packages/trueforge/tsup.config.ts:38-39]()

---

### Core Concerns & Subsystems

#### 3.1. HTTP API Routes & OpenAPI
The server exposes a structured API under `/api/v1`, documented via `@hono/zod-openapi` [packages/trueforge/src/app.ts:1-3](). This ensures that the implementation stays in sync with the OpenAPI specification used to generate the SDKs [packages/trueforge/scripts/write-openapi.ts:1-9]().
*   **Route Groups:** Agents, Sessions, Turns, MCP Servers, Model Providers, Sandbox Providers, Skills, Catalogs, Auth, Capabilities, and Schedules [packages/trueforge/src/app.ts:13-25]().
*   **Documentation:** Interactive Swagger UI is served at `/api/v1/docs` [packages/trueforge/src/app.ts:1-3]().
*   **Scheduling:** Includes a cron-based schedule subsystem driven by the `Controller` process and `startScheduleRun` [packages/trueforge/src/controller/Controller.ts:35-51]().
*   **Details:** For details, see [HTTP API Routes & OpenAPI](#3.1).

Sources: [packages/trueforge/src/app.ts:1-51](), [packages/trueforge/scripts/write-openapi.ts:1-9]()

#### 3.2. Authentication & Authorization
TrueForge supports OIDC-based authentication and custom authorizers. When `STANDALONE=true`, the server defaults to local admin identities; in distributed or secure modes, it enforces JWT validation, role-based access control, and API key verification [packages/trueforge/src/app.ts:26-29](), [packages/trueforge/src/auth/middleware.ts:14-64]().
*   **Authorizers:** Supports `TrueForgeAuthorizer` and `TrueFoundryAuthorizer` for validating tenant or external agent permissions [packages/trueforge/src/auth/authorizer.ts:14-25]().
*   **Details:** For details, see [Authentication & Authorization](#3.2).

Sources: [packages/trueforge/src/app.ts:26-29](), [packages/trueforge/src/auth/middleware.ts:14-64]()

#### 3.3. Database Layer & Migrations
Persistence is handled via [Kysely](https://kysely.dev/), providing a type-safe SQL query builder. The server supports both SQLite (standalone) and Postgres (distributed) with explicit engine isolation [packages/trueforge/src/main.ts:6-11]().
*   **Migrations:** Schema changes are version-controlled via migration files for both SQLite and Postgres engines [packages/trueforge/src/db/postgres/migrations/20260831_000001_session_external_id.ts:1-22]().
*   **Details:** For details, see [Database Layer & Migrations](#3.3).

Sources: [packages/trueforge/src/main.ts:6-11](), [packages/trueforge/src/db/postgres/migrations/20260831_000001_session_external_id.ts:1-22]()

#### 3.4. Catalog System
The catalog system provides default configurations for models (`ModelCatalog`), MCP servers (`McpCatalog`), skills (`SkillCatalog`), and sandboxes (`SandboxCatalog`), loaded from YAML definitions at build and boot time [packages/trueforge/src/main.ts:63-67]().
*   **Presets:** Users can discover presets via catalogs and promote them to active settings.
*   **Details:** For details, see [Catalog System](#3.4).

Sources: [packages/trueforge/src/main.ts:63-67]()

#### 3.5. Redis Peering & Multi-Replica Runtime
In distributed mode, Redis coordinates cross-replica operations such as turn cancellation, SSE stream handoff, active turn tracking, and event subscription distribution [packages/trueforge/src/main.ts:86-88]().
*   **Details:** For details, see [Redis Peering & Multi-Replica Runtime](#3.5).

Sources: [packages/trueforge/src/main.ts:86-88]()

#### 3.6. TrueFoundry Mode & Internal mTLS
The server integrates with TrueFoundry ServiceFoundry via `TrueFoundryServiceFoundryServerClient`, implementing mTLS transport, remote agent sync stores (`TrueFoundryAgentStore`), and proxied providers [packages/trueforge/src/truefoundry/TrueFoundryServiceFoundryServerClient.ts:143-165](), [packages/trueforge/src/truefoundry/TrueFoundryAgentStore.ts:71-87]().
*   **Details:** For details, see [TrueFoundry Mode & Internal mTLS](#3.6).

Sources: [packages/trueforge/src/truefoundry/TrueFoundryServiceFoundryServerClient.ts:143-165](), [packages/trueforge/src/truefoundry/TrueFoundryAgentStore.ts:71-87]()

---

### Request Handling Lifecycle

The server implements middleware layers for request body limiting, access logging, error handling, and authentication before dispatching to Hono routers [packages/trueforge/src/app.ts:75-121]().

```mermaid
sequenceDiagram
  participant C as "Client"
  participant M as "createAccessLogMiddleware"
  participant R as "OpenAPIHono"
  participant S as "SqliteAgentStore"
  participant E as "Sessions"

  C->>M: "HTTP Request"
  M->>M: "bodyLimit & authMiddleware"
  M->>R: "Route Match (/api/v1)"
  R->>S: "getAgent() / Database Query"
  R->>E: "getOrCreateByExternalId()"
  E-->>C: "SSE Stream / JSON Response"
```
Sources: [packages/trueforge/src/app.ts:75-121](), [packages/trueforge/src/controller/scheduleDispatch.ts:57-74]()

---

