<!-- source: DeepWiki mcp.deepwiki.com · repo mvschwarz/openrig · page 2 Daemon Architecture · fetched 2026-11-13 -->

# Daemon Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/daemon/src/domain/rig-expansion-service.ts](packages/daemon/src/domain/rig-expansion-service.ts)
- [packages/daemon/src/domain/rig-repository.ts](packages/daemon/src/domain/rig-repository.ts)
- [packages/daemon/src/domain/rigspec-instantiator.ts](packages/daemon/src/domain/rigspec-instantiator.ts)
- [packages/daemon/src/domain/rigspec-preflight.ts](packages/daemon/src/domain/rigspec-preflight.ts)
- [packages/daemon/src/domain/types.ts](packages/daemon/src/domain/types.ts)
- [packages/daemon/src/server.ts](packages/daemon/src/server.ts)
- [packages/daemon/src/startup.ts](packages/daemon/src/startup.ts)
- [packages/daemon/test/helpers/test-app.ts](packages/daemon/test/helpers/test-app.ts)
- [packages/daemon/test/permission-policy-discovery.test.ts](packages/daemon/test/permission-policy-discovery.test.ts)
- [packages/daemon/test/pod-rigspec-instantiator.test.ts](packages/daemon/test/pod-rigspec-instantiator.test.ts)
- [packages/daemon/test/reconcile-warning-order.test.ts](packages/daemon/test/reconcile-warning-order.test.ts)
- [packages/daemon/test/rig-expansion-route.test.ts](packages/daemon/test/rig-expansion-route.test.ts)
- [packages/daemon/test/rig-repository.test.ts](packages/daemon/test/rig-repository.test.ts)

</details>



The OpenRig daemon functions as the local control plane for multi-agent coding topologies. Built around a high-performance Hono HTTP server [packages/daemon/src/server.ts:5], a Better-SQLite3 persistence layer [packages/daemon/src/startup.ts:12-15], and asynchronous background worker loops, the daemon process coordinates rigs, pods, seats, sessions, and asynchronous work queues [packages/daemon/src/domain/types.ts:3-104].

For deep technical details, implementation specifics, and reference material, consult the child pages linked below.

---

## 2.1. Bootstrap, Server Wiring and Bind Plan

The daemon process initializes through a structured bootstrap sequence that resolves network binding policies, instantiates domain repositories and adapters, constructs the dependency graph, and mounts the Hono application before listening for client requests [packages/daemon/src/startup.ts:1-51].

Bootstrapping begins in the daemon entry point, which reads configuration, sets up storage paths, and invokes `createDaemon` to assemble dependencies (`packages/daemon/src/startup.ts`). Network binding is governed by `resolveBindPlan` and bearer token authentication policies. Graceful shutdown guarantees bounded drain times for slow-operation instrumentation and database resources [packages/daemon/src/server.ts:35-114].

```mermaid
title "Daemon Bootstrap and Wiring Sequence (Code Entity Space)"
graph TD
    Entry["index.ts"] -->|calls| Startup["startup.ts: createDaemon()"]
    Startup -->|instantiates| Sqlite["connection.ts: createDb()"]
    Startup -->|applies| Migrations["all-migrations.ts: ALL_MIGRATIONS"]
    Startup -->|builds| Repos["RigRepository & SessionRegistry"]
    Startup -->|passes deps| Server["server.ts: createApp(deps)"]
    Server -->|mounts routes| HonoApp["Hono HTTP Router"]
    Entry -->|invokes| Bind["resolveBindPlan()"]
    Bind -->|listens| HTTPListener["Node HTTP Server"]

    style Entry fill:#fff,stroke:#333,stroke-width:1px
    style Startup fill:#fff,stroke:#333,stroke-width:1px
    style Sqlite fill:#fff,stroke:#333,stroke-width:1px
    style Server fill:#fff,stroke:#333,stroke-width:1px
    style HonoApp fill:#fff,stroke:#333,stroke-width:1px
```

Sources: `[packages/daemon/src/startup.ts:1-51]()`, `[packages/daemon/src/server.ts:35-114]()`

For details, see [Bootstrap, Server Wiring and Bind Plan](#2.1).

---

## 2.2. Database, Migrations and Retention

Persistence is backed by SQLite via `better-sqlite3`. Schema evolution is strictly managed through an ordered, canonical list of migrations (`ALL_MIGRATIONS`) that serves as the single source of truth for both daemon runtime startup and integration testing [packages/daemon/src/startup.ts:16-19].

To prevent unbounded disk usage, the daemon executes automated maintenance sweeps. Operations such as `RigRepository` actions and snapshot recovery ensure data integrity across re-launches [packages/daemon/src/domain/rig-repository.ts:66-95].

```mermaid
title "Database Migration and Retention Architecture (Code Entity Space)"
graph LR
    Connection["connection.ts: createDb()"] --> Migrator["migrate.ts: migrate()"]
    Migrator --> Canonical["all-migrations.ts: ALL_MIGRATIONS"]
    Canonical --> Schema["SQLite Storage Tables"]
    
    Repo["rig-repository.ts: RigRepository"] -->|queries| Snapshot["findLatestUsableSnapshot()"]
    Snapshot -->|parses| SnapshotData["SnapshotData"]

    style Connection fill:#fff,stroke:#333,stroke-width:1px
    style Migrator fill:#fff,stroke:#333,stroke-width:1px
    style Canonical fill:#fff,stroke:#333,stroke-width:1px
    style Repo fill:#fff,stroke:#333,stroke-width:1px
```

Sources: `[packages/daemon/src/startup.ts:15-19]`, `[packages/daemon/src/domain/rig-repository.ts:66-95]`

For details, see [Database, Migrations and Retention](#2.2).

---

## 2.3. HTTP Routes and Identity Middleware

The daemon's HTTP interface is structured around modular Hono sub-routers mounted in `server.ts` [packages/daemon/src/server.ts:35-114]. Endpoints cover rig lifecycle operations (`rigsRoutes`), session management (`sessionsRoutes`), node inspectors (`nodesRoutes`), expansion (`RigExpansionService`), and diagnostics.

Requests are subject to identity provenance validation and request phase observation, ensuring that actions taken on behalf of seats or human operators carry verifiable headers and follow strict permission policies (`RigSpecPreflight`, `PodRigInstantiator`) [packages/daemon/src/domain/rigspec-instantiator.ts:33-66, packages/daemon/src/domain/rigspec-preflight.ts:26-40].

Sources: `[packages/daemon/src/server.ts:35-114]`, `[packages/daemon/src/domain/rigspec-instantiator.ts:33-66]`, `[packages/daemon/src/domain/rigspec-preflight.ts:26-40]`

For details, see [HTTP Routes and Identity Middleware](#2.3).

---

## 2.4. Background Schedulers and Watchdogs

Beyond serving synchronous HTTP requests, the daemon runs concurrent background loops to maintain system health, execute queue policies, and capture operational state:
- **Periodic Snapshots**: Automatically captures fleet snapshots via `SnapshotCapture` and `SnapshotRepository` [packages/daemon/src/startup.ts:33-35].
- **Expansion & Instantiation Schedulers**: Coordinates dynamic rig growth through `RigExpansionService` and `PodRigInstantiator` [packages/daemon/src/domain/rig-expansion-service.ts:23-28].
- **Watchdog Policy and Preflight**: Evaluates context usage thresholds, permission policies (`RigSpecPreflight`), and drift rules [packages/daemon/src/domain/rigspec-preflight.ts:26-130].

Sources: `[packages/daemon/src/startup.ts:33-35]`, `[packages/daemon/src/domain/rig-expansion-service.ts:23-28]`, `[packages/daemon/src/domain/rigspec-preflight.ts:26-130]`

For details, see [Background Schedulers and Watchdogs](#2.4).

---

