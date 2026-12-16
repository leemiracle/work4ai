<!-- source: DeepWiki mcp.deepwiki.com · repo multica-ai/multica · page 2 Go Backend · fetched 2026-11-19 -->

# Go Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [SELF_HOSTING.md](SELF_HOSTING.md)
- [SELF_HOSTING_ADVANCED.md](SELF_HOSTING_ADVANCED.md)
- [apps/docs/content/docs/environment-variables.fr.mdx](apps/docs/content/docs/environment-variables.fr.mdx)
- [apps/docs/content/docs/environment-variables.ja.mdx](apps/docs/content/docs/environment-variables.ja.mdx)
- [apps/docs/content/docs/environment-variables.ko.mdx](apps/docs/content/docs/environment-variables.ko.mdx)
- [apps/docs/content/docs/environment-variables.mdx](apps/docs/content/docs/environment-variables.mdx)
- [apps/docs/content/docs/environment-variables.zh.mdx](apps/docs/content/docs/environment-variables.zh.mdx)
- [apps/web/app/[workspaceSlug]/(dashboard)/runtimes/page.tsx](apps/web/app/[workspaceSlug]/(dashboard)/runtimes/page.tsx)
- [deploy/helm/multica/Chart.yaml](deploy/helm/multica/Chart.yaml)
- [deploy/helm/multica/templates/_helpers.tpl](deploy/helm/multica/templates/_helpers.tpl)
- [deploy/helm/multica/templates/backend.yaml](deploy/helm/multica/templates/backend.yaml)
- [deploy/helm/multica/templates/configmap.yaml](deploy/helm/multica/templates/configmap.yaml)
- [deploy/helm/multica/templates/ingress.yaml](deploy/helm/multica/templates/ingress.yaml)
- [deploy/helm/multica/templates/postgres.yaml](deploy/helm/multica/templates/postgres.yaml)
- [deploy/helm/multica/values.yaml](deploy/helm/multica/values.yaml)
- [docker-compose.selfhost.yml](docker-compose.selfhost.yml)
- [packages/core/api/client.test.ts](packages/core/api/client.test.ts)
- [packages/core/api/client.ts](packages/core/api/client.ts)
- [packages/core/api/schemas.test.ts](packages/core/api/schemas.test.ts)
- [packages/core/api/schemas.ts](packages/core/api/schemas.ts)
- [packages/core/realtime/use-realtime-sync-ws-instance.test.tsx](packages/core/realtime/use-realtime-sync-ws-instance.test.tsx)
- [packages/core/realtime/use-realtime-sync.test.ts](packages/core/realtime/use-realtime-sync.test.ts)
- [packages/core/realtime/use-realtime-sync.ts](packages/core/realtime/use-realtime-sync.ts)
- [packages/core/runtimes/cloud-runtime.ts](packages/core/runtimes/cloud-runtime.ts)
- [packages/core/types/agent.ts](packages/core/types/agent.ts)
- [packages/core/types/events.ts](packages/core/types/events.ts)
- [packages/core/types/index.ts](packages/core/types/index.ts)
- [packages/views/runtimes/components/cloud-runtime-dialog.tsx](packages/views/runtimes/components/cloud-runtime-dialog.tsx)
- [scripts/helm-config.test.sh](scripts/helm-config.test.sh)
- [scripts/selfhost-config.test.sh](scripts/selfhost-config.test.sh)
- [server/cmd/migrate/migrate_agent_runtime_last_seen_at_index_retirement_test.go](server/cmd/migrate/migrate_agent_runtime_last_seen_at_index_retirement_test.go)
- [server/cmd/server/main.go](server/cmd/server/main.go)
- [server/cmd/server/main_test.go](server/cmd/server/main_test.go)
- [server/cmd/server/router.go](server/cmd/server/router.go)
- [server/cmd/server/runtime_sweeper.go](server/cmd/server/runtime_sweeper.go)
- [server/cmd/server/runtime_sweeper_test.go](server/cmd/server/runtime_sweeper_test.go)
- [server/internal/handler/handler.go](server/internal/handler/handler.go)
- [server/internal/service/task_cancel_finalize_test.go](server/internal/service/task_cancel_finalize_test.go)
- [server/migrations/438_agent_runtime_online_last_seen_index.down.sql](server/migrations/438_agent_runtime_online_last_seen_index.down.sql)
- [server/pkg/protocol/events.go](server/pkg/protocol/events.go)
- [server/pkg/protocol/messages.go](server/pkg/protocol/messages.go)

</details>



The Multica Go backend is the core server responsible for API delivery, AI agent task orchestration, and real-time synchronization with clients. It employs a modular architecture that cleanly separates HTTP routing and middleware, handler logic, business services, real-time event dispatch, and the database persistence layer.

---

## Server Entrypoint and Router

Server startup begins in `server/cmd/server/main.go`, which initializes the PostgreSQL connection pool (`pgxpool`) and sets up core runtime components including the real-time `Hub` and internal event `Bus` [server/cmd/server/main.go:20-38](). The HTTP router is constructed using `NewRouterWithOptions` from `server/cmd/server/router.go` [server/cmd/server/router.go:1-62]().

A background goroutine runs the runtime sweeper loop that monitors registered agent runtimes for staleness, marks offline runtimes, and fails stuck tasks to maintain system health [server/cmd/server/runtime_sweeper.go:1-50]().

### Router Configuration and Middleware Stack

The backend’s HTTP API uses the `chi/v5` router with a layered middleware stack and well-defined route groups:

- **Public Auth Routes**: Endpoints such as code requests and verification provide passwordless magic-link authentication. These routes are open to unauthenticated users [server/cmd/server/router.go:106-116]().
- **Daemon API Routes**: Used by local AI agent runtimes, secured via daemon token authentication middleware (`daemon_auth`). Support task claiming and runtime status updates [server/cmd/server/router.go:106-116]().
- **Protected Workspace API Routes**: Require JWT-based authentication and workspace membership validation middleware. Encompass workspace-scoped app features including issues, projects, agents, etc. [server/cmd/server/router.go:106-116]().

Key middlewares include:

1. **Request ID and Logging**: Standard `chi` middleware with enhanced structured logging.
2. **CORS Policy Enforcement**: Allowed origins configured by `CORS_ALLOWED_ORIGINS` or fallback to `FRONTEND_ORIGIN` [server/cmd/server/router.go:118-139]().
3. **Authentication Validation**: JWT and Personal Access Token (PAT) verification [server/cmd/server/router.go:69-87]().
4. **Workspace Membership Enforcement**: Ensures user is a member of the workspace targeted by the request.

For full route and middleware details, see the child page [API Handlers and Routing](#2.1).

Sources: [server/cmd/server/main.go:15-38](), [server/cmd/server/router.go:69-139](), [server/cmd/server/runtime_sweeper.go:1-50]().

---

## Architecture Overview

The backend follows a layered architecture separating concerns clearly:

| Layer | Description | Relevant Packages / Files |
|---|---|---|
| **HTTP Entry Points** | Parse HTTP requests, validate input and auth, invoke business services, respond | `internal/handler` <br> e.g. `handler.go` [server/internal/handler/handler.go:1-48]() |
| **Business Logic Services** | Business workflows spanning database and external calls (e.g. TaskService) | `internal/service` <br> e.g. `server/internal/service/` |
| **Real-time Hub and Event Bus** | Handle WebSocket clients and broadcast internal events to connected users | `internal/realtime` <br> e.g. `server/internal/realtime/` |
| **Database Layer** | Type-safe Go bindings generated by `sqlc` for PostgreSQL queries | `pkg/db/generated` <br> SQL queries in `pkg/db/queries/` |

---

### Request Flow: Natural Language to Code Entities

This diagram shows the flow of an incoming HTTP API request through router, handlers, services, and database:

```mermaid
graph TD
    subgraph "HTTP Router and Middleware"
        A["main\n(server/cmd/server/router.go)"] --> B["Handler struct\n(internal/handler.Handler)"]
    end

    subgraph "Handler Layer"
        B --> C["TaskService, IssueService, etc.\n(internal/service)"]
    end

    subgraph "Database Layer (sqlc)"
        C --> D["db.Queries (generated by sqlc)"]
        D --> E[("PostgreSQL Database")]
    end
```

Sources: [server/cmd/server/router.go:1-62](), [server/internal/handler/handler.go:1-48](), [server/cmd/server/main.go:15-38]().

---

## Core Subsystems

### Authentication and Authorization

Multica backend supports passwordless authentication with magic-link codes sent by email. Clients request codes and exchange them for JWT tokens. Personal Access Tokens (PATs) enable CLI and API automation, while local agent runtimes authenticate with special daemon tokens (`mdt_` prefix) [server/cmd/server/router.go:69-87]().

Role-based access control and workspace membership validations enforce multi-tenant isolation. Workspace scope is identified via custom headers and protected by middleware [server/internal/handler/handler.go:68-135](), [server/cmd/server/router.go:69-87]().

For comprehensive implementation details, see [Authentication and Authorization](#2.2).

Sources: [server/cmd/server/router.go:69-87](), [server/internal/handler/handler.go:68-135]().

---

### Real-time Synchronization and WebSocket Hub

Real-time updates are handled by the `realtime.Hub` which manages WebSocket clients grouped by workspace and user. The hub listens to the internal event `Bus` and broadcasts messages to subscribed clients, enabling instant sync of issues, comments, tasks, and more [server/cmd/server/main.go:15-38]().

Agent runtimes use a dedicated `daemonws.Hub` to obtain tasks and deliver task execution status and events over WebSockets, supporting a responsive agent runtime lifecycle [server/cmd/server/main.go:15-38](), [server/internal/handler/handler.go:1-48]().

See [Real-time Hub and WebSocket](#2.3) for full details on rooms, client lifecycle, broadcast, and event protocol.

Sources: [server/cmd/server/main.go:15-38](), [server/internal/handler/handler.go:1-48]().

---

### Agent Task Orchestration and Runtime Management

AI agent task execution is orchestrated through:

- The task queue tracking task lifecycle states (queued, dispatched, running, completed, failed) [server/cmd/server/runtime_sweeper.go:1-50]().
- The runtime management monitoring heartbeat and statuses [server/cmd/server/runtime_sweeper.go:1-50]().

The task service manages enqueueing, claiming, updating, and cancellation workflows. Agent daemons poll task endpoints and update task state via API calls or WebSocket [server/cmd/server/router.go:1-62]().

```mermaid
graph LR
    subgraph "API Server"
        TS["internal/service.TaskService"] --> DB[("PostgreSQL Database")]
        TS --> DH["daemonws.Hub"]
    end

    subgraph "Agent Runtime (Daemon)"
        D["Agent Daemon Process"] --> TS
        D --> DH
    end
```

Sources: [server/internal/handler/handler.go:1-48](), [server/cmd/server/runtime_sweeper.go:1-50](), [server/cmd/server/router.go:1-62]().

---

### Database Layer

PostgreSQL serves as the persistent store with a schema covering:

- Workspaces and memberships for multi-tenant isolation
- Issues, comments, properties, and labels
- AI agents, runtimes, and tasks
- Projects, notifications, and more

The database layer uses `sqlc` to auto-generate type-safe Go code from SQL queries, located in `server/pkg/db/queries/`. This approach ensures robust, performant database interaction [server/internal/handler/handler.go:40-50]().

For migration history, query organization, and sqlc workflows, see [Database Layer (sqlc and Migrations)](#2.4).

Sources: [server/internal/handler/handler.go:40-50]().

---

## Associations: Natural Language to Code Entities

### System Concepts to Code Structure

```mermaid
graph TD
  User["User Request (HTTP API)"]
  Router["Chi Router\n(server/cmd/server/router.go)"]
  Middleware["Middleware Stack\n(RequestID, Logging, CORS, Auth, Membership)"]
  Handler["Handler Struct\n(internal/handler/handler.go)"]
  Services["Business Logic Services\n(internal/service/)"]
  RealTime["Real-time Hub\n(internal/realtime)"]
  DaemonWS["Daemon WebSocket Hub\n(internal/daemonws)"]
  DB["SQLC Queries\n(server/pkg/db/generated)"]
  PGDB["PostgreSQL Database"]

  User --> Router
  Router --> Middleware
  Middleware --> Handler
  Handler --> Services
  Services --> DB
  DB --> PGDB
  Services -->|Broadcast Events| RealTime
  Services -->|Task Notifications| DaemonWS
```

This diagram maps the external user request traversing router and middlewares into backend handlers that utilize services. Services read/write to the database via generated SQLC queries and emit events consumed by real-time and daemon websockets.

Sources: [server/cmd/server/router.go:1-139](), [server/internal/handler/handler.go:1-48](), [server/cmd/server/main.go:15-38]().

---

## Related Child Pages

This overview links to child pages with detailed documentation for Go backend subsystems:

- [API Handlers and Routing](#2.1)
- [Authentication and Authorization](#2.2)
- [Real-time Hub and WebSocket](#2.3)
- [Database Layer (sqlc and Migrations)](#2.4)

---

Sources:  
[server/cmd/server/main.go:15-38](),  
[server/cmd/server/router.go:1-139](),  
[server/internal/handler/handler.go:1-48](),  
[server/cmd/server/runtime_sweeper.go:1-50]()

---

