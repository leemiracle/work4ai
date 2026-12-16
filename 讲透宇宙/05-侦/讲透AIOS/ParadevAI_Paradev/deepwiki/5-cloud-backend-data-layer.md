<!-- source: DeepWiki mcp.deepwiki.com · repo ParadevAI/Paradev · page 5 Cloud Backend & Data Layer · fetched 2026-11-16 -->

# Cloud Backend & Data Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/templates/cleanup-comment.md](.github/templates/cleanup-comment.md)
- [apps/api/src/trpc/context.ts](apps/api/src/trpc/context.ts)
- [apps/desktop/src/renderer/lib/api-trpc-client.test.ts](apps/desktop/src/renderer/lib/api-trpc-client.test.ts)
- [apps/desktop/src/renderer/lib/api-trpc-client.ts](apps/desktop/src/renderer/lib/api-trpc-client.ts)
- [apps/desktop/src/renderer/lib/cloudRequestContext/cloudRequestContext.ts](apps/desktop/src/renderer/lib/cloudRequestContext/cloudRequestContext.ts)
- [apps/desktop/src/renderer/lib/cloudRequestContext/index.ts](apps/desktop/src/renderer/lib/cloudRequestContext/index.ts)
- [apps/mobile/screens/(authenticated)/pages/[slug]/hooks/usePageSharing/usePageSharing.ts](apps/mobile/screens/(authenticated)/pages/[slug]/hooks/usePageSharing/usePageSharing.ts)
- [apps/web/src/trpc/react.tsx](apps/web/src/trpc/react.tsx)
- [packages/db/drizzle/0018_sandbox_and_slack_users.sql](packages/db/drizzle/0018_sandbox_and_slack_users.sql)
- [packages/db/drizzle/0019_device_presence_timestamptz.sql](packages/db/drizzle/0019_device_presence_timestamptz.sql)
- [packages/db/drizzle/0176_agent_session_task.sql](packages/db/drizzle/0176_agent_session_task.sql)
- [packages/db/drizzle/0177_drop_agent_session_task_columns.sql](packages/db/drizzle/0177_drop_agent_session_task_columns.sql)
- [packages/db/drizzle/0186_agent_turn_queue.sql](packages/db/drizzle/0186_agent_turn_queue.sql)
- [packages/db/drizzle/0187_page_share_role_edit.sql](packages/db/drizzle/0187_page_share_role_edit.sql)
- [packages/db/drizzle/0189_automation_reuse_workspace.sql](packages/db/drizzle/0189_automation_reuse_workspace.sql)
- [packages/db/drizzle/0190_v2_hosts_allow_cloud_workspaces.sql](packages/db/drizzle/0190_v2_hosts_allow_cloud_workspaces.sql)
- [packages/db/drizzle/meta/0018_snapshot.json](packages/db/drizzle/meta/0018_snapshot.json)
- [packages/db/drizzle/meta/0019_snapshot.json](packages/db/drizzle/meta/0019_snapshot.json)
- [packages/db/drizzle/meta/0176_snapshot.json](packages/db/drizzle/meta/0176_snapshot.json)
- [packages/db/drizzle/meta/0177_snapshot.json](packages/db/drizzle/meta/0177_snapshot.json)
- [packages/db/drizzle/meta/0186_snapshot.json](packages/db/drizzle/meta/0186_snapshot.json)
- [packages/db/drizzle/meta/0187_snapshot.json](packages/db/drizzle/meta/0187_snapshot.json)
- [packages/db/drizzle/meta/0189_snapshot.json](packages/db/drizzle/meta/0189_snapshot.json)
- [packages/db/drizzle/meta/0190_snapshot.json](packages/db/drizzle/meta/0190_snapshot.json)
- [packages/db/drizzle/meta/_journal.json](packages/db/drizzle/meta/_journal.json)
- [packages/db/src/schema/agents.ts](packages/db/src/schema/agents.ts)
- [packages/db/src/schema/enums.ts](packages/db/src/schema/enums.ts)
- [packages/db/src/schema/relations.ts](packages/db/src/schema/relations.ts)
- [packages/db/src/schema/schema.ts](packages/db/src/schema/schema.ts)
- [packages/mcp/src/caller.ts](packages/mcp/src/caller.ts)
- [packages/trpc/src/root.ts](packages/trpc/src/root.ts)
- [packages/trpc/src/router/agent/index.ts](packages/trpc/src/router/agent/index.ts)
- [packages/trpc/src/router/user/user.test.ts](packages/trpc/src/router/user/user.test.ts)
- [packages/trpc/src/trpc.test.ts](packages/trpc/src/trpc.test.ts)
- [packages/trpc/src/trpc.ts](packages/trpc/src/trpc.ts)

</details>



This page provides a high-level overview of Paradev's cloud backend and data layer infrastructure. This stack spans persistent storage, type-safe API routing, authentication, multi-tenant organization management, cloud workspace sandboxes, and third-party integrations. 

For deep technical details, implementation specifics, and migration routines, consult the child pages linked throughout this document.

---

## 5.1. Database Schema & Migrations

The data layer is built on PostgreSQL, using Drizzle ORM to define table schemas, relations, and enums [packages/db/src/schema/schema.ts:1-124](). Schema definitions are organized across multiple modules covering core task tracking (`tasks`, `taskStatuses`), agent orchestration (`agents`, `agentSessions`, `agentRoutines`), authorization, and integrations. Migrations are managed via Drizzle migration journals [packages/db/drizzle/meta/_journal.json:1-50]().

For details on table columns, foreign keys, local databases, and host-service SQLite/Postgres instances, see [Database Schema & Migrations](#5.1).

Sources: `packages/db/src/schema/schema.ts:1-124`, `packages/db/drizzle/meta/_journal.json:1-50`

---

## 5.2. tRPC API Layer

The API layer utilizes `packages/trpc` [packages/trpc/src/trpc.ts:1-115]() to power type-safe remote procedure calls between clients (desktop, mobile, CLI, SDK) and the cloud backend (`apps/api`). The root router aggregates domain-specific sub-routers like `adminRouter`, `agentRouter`, `cloudWorkspaceRouter`, `hostRouter`, and `v2WorkspaceRouter` [packages/trpc/src/root.ts:1-110](). Middleware functions such as `sandboxScope` and `clientTelemetry` enforce security constraints and telemetry logging [packages/trpc/src/trpc.ts:126-170]().

For details on context creation, request handlers, proxy routing, and CORS configuration, see [tRPC API Layer](#5.2).

### Diagram: tRPC Request Context & Middleware Routing

```mermaid
graph TD
    Client["Client Request Headers"] -->|Incoming HTTP/ws| Context["createContext(apps/api/src/trpc/context.ts:122-159)"]
    Context -->|OAuth Bearer / JWT| OAuth["sessionFromOAuthBearer"]
    Context -->|Sandbox Header| Sandbox["sessionFromSandboxCredential"]
    OAuth --> TRPCContext["TRPCContext (packages/trpc/src/trpc.ts:77-95)"]
    Sandbox --> TRPCContext
    TRPCContext --> Middleware["sandboxScope (packages/trpc/src/trpc.ts:126-136)"]
    Middleware --> AppRouter["appRouter (packages/trpc/src/root.ts:54-110)"]
```
Sources: `apps/api/src/trpc/context.ts:122-159`, `packages/trpc/src/trpc.ts:77-170`, `packages/trpc/src/root.ts:54-110`

For details on API routes and context handling, see [tRPC API Layer](#5.2).

---

## 5.3. Authentication, Organizations & Billing

Authentication and tenant management rely on `packages/auth` (powered by `better-auth`) to handle user accounts, sessions, multi-tenant organization memberships, JWKS issuance, and API keys. Billing events and subscription plans integrate with Stripe, exposing paywall controls and usage restrictions through dedicated tRPC routers.

For details on session resolution, invitation flows, and Stripe webhook handling, see [Authentication, Organizations & Billing](#5.3).

Sources: `apps/api/src/trpc/context.ts:25-83`, `packages/db/src/schema/relations.ts:39-116`

---

## 5.4. Cloud Workspaces & Sandboxes

Paradev provisions isolated remote execution environments via `packages/sandbox`. These cloud sandboxes manage rootfs images, environment release pipelines, secure credential injection, and automated wake/provisioning flows. Cloud sandboxes communicate with the backend API via restricted credentials (`sandboxCaller`) [packages/trpc/src/trpc.ts:87-95]().

For details on bundle rootfs specifications, provisioning lifecycles, and self-seed routines, see [Cloud Workspaces & Sandboxes](#5.4).

### Diagram: Sandbox Request Validation & Caller Resolution

```mermaid
graph TD
    BoxRequest["Sandbox HTTP Request"] -->|x-superset-sandbox-api-credential| HeaderCheck["resolveSandboxCaller"]
    HeaderCheck -->|Valid Token| SandboxSession["sessionFromSandboxCredential (apps/api/src/trpc/context.ts:91-120)"]
    SandboxSession --> Ctx["createTRPCContext"]
    Ctx --> SandboxMiddleware["sandboxScope (packages/trpc/src/trpc.ts:126-136)"]
    SandboxMiddleware -->|Allowed Procedure Check| Allowed{"Is Procedure Allowed?"}
    Allowed -->|Yes| Success["Execute Procedure"]
    Allowed -->|No| Forbidden["Throw FORBIDDEN Error"]
```
Sources: `apps/api/src/trpc/context.ts:91-120`, `packages/trpc/src/trpc.ts:126-136`

For details on container execution and lifecycle management, see [Cloud Workspaces & Sandboxes](#5.4).

---

## 5.5. Integrations, Connectors & Plugins

External system connectors ingest webhooks and events from Slack, GitHub, Linear, and Notion. The connector framework manages OAuth token exchanges, plugin manifests, repository installations, and automated agent routing triggered by external interactions.

For details on webhook event verification, OAuth token storage, and plugin installation procedures, see [Integrations, Connectors & Plugins](#5.5).

Sources: `packages/db/src/schema/schema.ts:160-176`, `packages/db/src/schema/relations.ts:175-220`

---

