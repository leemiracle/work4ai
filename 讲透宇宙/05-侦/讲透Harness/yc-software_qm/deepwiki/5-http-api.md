<!-- source: DeepWiki mcp.deepwiki.com · repo yc-software/qm · page 5 HTTP API · fetched 2026-11-13 -->

# HTTP API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/routes/projects.ts](src/api/routes/projects.ts)
- [src/api/server.ts](src/api/server.ts)
- [test/agent-api-discovery.test.ts](test/agent-api-discovery.test.ts)
- [test/agent-conversations-route.test.ts](test/agent-conversations-route.test.ts)
- [test/agent-deployment-fetch.test.ts](test/agent-deployment-fetch.test.ts)
- [test/session-store.test.ts](test/session-store.test.ts)

</details>



This page provides an overview of the Fastify HTTP server and the API surface exposed by the QM core (`src/api/server.ts`) [src/api/server.ts:1-10](). The core HTTP API serves as the backbone for communication across QM plugins (Web UI, Admin, Portal) and agent-authored apps. 

As a parent page, this document outlines the high-level architecture and subsystem organization. For specific implementation details, refer to the following child pages:
- [API Server & Route Structure](#5.1) — Fastify server creation, route tables, user vs. admin separation, and shared middleware.
- [Key API Route Groups](#5.2) — Major route modules including turns, sessions, projects, skills, deployments, and connectors.
- [Agent-Facing App API & Surfaces](#5.3) — Catalog discovery (`src/api/agent-api-catalog.ts`), app messaging, search, and surface routes.

---

## API Architecture Overview

The QM core runs a Fastify server that processes incoming HTTP requests, applies security gates, validates capability tokens (`x-agent-capability`), and routes requests to core services [src/api/server.ts:140-176](). 

### Diagram: HTTP Request Flow to Core Subsystems

```mermaid
graph TD
    Client["Client / Plugin"] -->|"HTTP Request"| Server["createServer (src/api/server.ts)"]
    Server -->|"Gate & Verify"| Gate["gate (src/api/server.ts)"]
    Gate -->|"Capability Token"| Auth["verifyCapabilityToken (src/auth/capability-token.ts)"]
    Gate -->|"Route Dispatch"| Dispatch["dispatch (src/api/routes/route.ts)"]
    Dispatch -->|"Project Routes"| ProjectRoutes["projectRoutes (src/api/routes/projects.ts)"]
    Dispatch -->|"Turn Routes"| TurnRoutes["turnRoutes (src/api/routes/turns.ts)"]
    Dispatch -->|"Admin Routes"| AdminRoutes["adminRoutes (src/api/routes/admin.ts)"]
```
Sources: [src/api/server.ts:1-36](), [src/api/routes/projects.ts:110-118]()

The diagram above bridges the natural language concepts of HTTP request handling to specific code entities such as `createServer`, `gate`, `verifyCapabilityToken`, and `projectRoutes`.

---

## API Server & Route Structure

The server setup and middleware pipeline are coordinated in `src/api/server.ts` [src/api/server.ts:1-10](). It enforces strict capability checks, distinguishes between user-scoped operations and administrative actions [src/api/server.ts:45-74](), and exposes a discovery catalog endpoint (`/v1/apis`) that adapts available endpoints based on token claims [test/agent-api-discovery.test.ts:57-60]().

For detailed coverage of server initialization, middleware (rate limiting, auth gating, replay deduplication), and the contract export, see [API Server & Route Structure](#5.1).

Sources: [src/api/server.ts:1-557](), [test/agent-api-discovery.test.ts:57-112]()

---

## Key API Route Groups

The QM API surface is divided into discrete domain modules [src/api/server.ts:32-34](). These route modules handle everything from project membership and conversation spawning to deployment fetching and credential storage [test/agent-conversations-route.test.ts:53-86](), [src/api/routes/projects.ts:110-118]().

### Diagram: Core Route Module Mapping

```mermaid
graph TD
    subgraph "Route Modules (src/api/routes/)"
        Projects["projectRoutes (src/api/routes/projects.ts)"] -->|"listProjects / addProjectMember"| CoreApp["App Interface (src/api/app.ts)"]
        Conversations["conversationRoutes (src/api/routes/conversations.ts)"] -->|"spawnSession"| CoreApp
        Deployments["deploymentRoutes (src/api/routes/deployments.ts)"] -->|"reachDeployment"| CoreApp
    end
```
Sources: [src/api/routes/projects.ts:110-118](), [test/agent-conversations-route.test.ts:53-86]()

For an in-depth breakdown of each major route module and its endpoints, see [Key API Route Groups](#5.2).

---

## Agent-Facing App API & Surfaces

Agents and agent-authored apps interact with the QM core through dedicated self-APIs and discovery catalogs (`src/api/agent-api-catalog.ts`). These endpoints allow agents to inspect available capabilities, spawn conversations, query memory, and manage webhooks securely under scoped capability tokens [test/agent-api-discovery.test.ts:63-128]().

For full details on app types, messaging catalogs, webhooks, and surface routes, see [Agent-Facing App API & Surfaces](#5.3).

Sources: [test/agent-api-discovery.test.ts:1-170](), [test/agent-conversations-route.test.ts:1-153]()

---

