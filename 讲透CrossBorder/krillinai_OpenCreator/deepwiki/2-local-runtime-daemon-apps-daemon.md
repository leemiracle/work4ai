<!-- source: DeepWiki mcp.deepwiki.com · repo krillinai/OpenCreator · page 2 Local Runtime Daemon (apps/daemon) · fetched 2026-11-17 -->

# Local Runtime Daemon (apps/daemon)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/api/routes.creator.ts](apps/daemon/src/api/routes.creator.ts)
- [apps/daemon/src/api/server.ts](apps/daemon/src/api/server.ts)
- [apps/daemon/src/main.ts](apps/daemon/src/main.ts)
- [apps/web/e2e/fixtures/runtime.ts](apps/web/e2e/fixtures/runtime.ts)
- [apps/web/e2e/web-desktop-parity.spec.ts](apps/web/e2e/web-desktop-parity.spec.ts)

</details>



## Purpose and Scope

The `apps/daemon` package provides the local-first Fastify backend engine for OpenCreator [apps/daemon/src/api/server.ts:1-149](). It manages the local SQLite persistence layer, supervises the Codex CLI and app-server adapters, coordinates the creator execution pipeline, and exposes a secure loopback HTTP API and Server-Sent Events (SSE) stream for the web frontend and desktop host.

This is a parent page providing a high-level architectural overview of the daemon's bootstrap sequence, server assembly, and major subsystems. Detailed technical documentation is maintained in the child pages:
- For API routing details, see [HTTP API & Route Modules](#2.1).
- For data repositories, threads, and run lifecycles, see [Persistence, Threads & Runs](#2.2).
- For Codex CLI wrappers, app-server clients, and credential management, see [Codex Integration & Provider Configuration](#2.3).

---

## Daemon Bootstrap and Server Assembly

The daemon initialization sequence begins in `apps/daemon/src/main.ts`, which sets up runtime locks, verifies the Codex CLI environment, resolves capabilities, and assembles the Fastify application instance.

```mermaid
graph TD
    subgraph "Bootstrap Flow"
        A["main()"] --> B["createRuntimeToken()"]
        B --> C["acquireRuntimeLock()"]
        C --> D["probeCodexVersionAsync()"]
        D --> E["collectStartupCapabilityMatrixAsync()"]
        E --> F["buildServer()"]
        F --> G["server.listen()"]
    end
```
*Sources: [apps/daemon/src/main.ts:64-164]()*

The Fastify server is assembled via `buildServer()` in `apps/daemon/src/api/server.ts`, which injects authentication middleware, registers CORS policies, mounts domain-specific route modules, and wires up background background schedulers and event hubs.

```mermaid
graph TD
    subgraph "Code Entity Space: Server Assembly"
        BS["buildServer()"] --> AF["FastifyInstance"]
        AF --> AUTH["Runtime Token Middleware"]
        AF --> R_CREATOR["registerCreatorRoutes()"]
        AF --> R_AGENT["registerAgentToolRoutes()"]
        AF --> R_MCP["registerCreatorMcpRoute()"]
        AF --> APP_MGR["AppServerRuntimeManager"]
    end
```
*Sources: [apps/daemon/src/api/server.ts:1-149](), [apps/daemon/src/main.ts:139-163]()*

---

## Subsystem Architecture Overview

The daemon is structured around several tightly integrated subsystems communicating through event emitters, SQLite repositories, and service managers:

1. **HTTP Routing & API Layer**: Exposes REST endpoints and real-time SSE streams. For details, see [HTTP API & Route Modules](#2.1).
2. **Persistence & Thread Management**: Manages SQLite stores, conversation threads, background task runs, and garbage collection. For details, see [Persistence, Threads & Runs](#2.2).
3. **Codex & Provider Integrations**: Interfaces with Codex CLI/app-server instances, capability matrices, and API key credential stores. For details, see [Codex Integration & Provider Configuration](#2.3).

---

## Child Pages Reference

- **2.1 HTTP API & Route Modules**: Covers `buildServer`, authentication middleware, SSE broadcasting, and individual route domains (`creator`, `codex`, `settings`, `runs`, `schedules`, `skills`, `mcp`, `diagnostics`).
- **2.2 Persistence, Threads & Runs**: Covers SQLite storage repositories, thread managers, run lifecycles, schedulers, notifications, and memory cleanup.
- **2.3 Codex Integration & Provider Configuration**: Covers Codex CLI/app-server adapters, capability matrices, provider configurations, credential storage, and model catalogs.

*Sources: [apps/daemon/src/api/server.ts:1-149](), [apps/daemon/src/main.ts:1-217]()*

---

