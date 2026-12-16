<!-- source: DeepWiki mcp.deepwiki.com · repo ParadevAI/Paradev · page 3 Host Service & Local Runtime · fetched 2026-11-19 -->

# Host Service & Local Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/src/lib/trpc/routers/host-service-coordinator/index.ts](apps/desktop/src/lib/trpc/routers/host-service-coordinator/index.ts)
- [apps/desktop/src/main/host-service/env.ts](apps/desktop/src/main/host-service/env.ts)
- [apps/desktop/src/main/host-service/index.ts](apps/desktop/src/main/host-service/index.ts)
- [apps/desktop/src/main/lib/host-service-coordinator.test.ts](apps/desktop/src/main/lib/host-service-coordinator.test.ts)
- [apps/desktop/src/main/lib/host-service-coordinator.ts](apps/desktop/src/main/lib/host-service-coordinator.ts)
- [apps/desktop/src/main/lib/host-service-manifest.ts](apps/desktop/src/main/lib/host-service-manifest.ts)
- [apps/desktop/src/main/lib/host-service-utils.test.ts](apps/desktop/src/main/lib/host-service-utils.test.ts)
- [apps/desktop/src/main/lib/host-service-utils.ts](apps/desktop/src/main/lib/host-service-utils.ts)
- [apps/desktop/src/renderer/lib/host-service-auth.ts](apps/desktop/src/renderer/lib/host-service-auth.ts)
- [apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/AddRepositoryModals/hooks/useFolderFirstImport/useFolderFirstImport.ts](apps/desktop/src/renderer/routes/_authenticated/_dashboard/components/AddRepositoryModals/hooks/useFolderFirstImport/useFolderFirstImport.ts)
- [apps/desktop/src/renderer/routes/_authenticated/providers/LocalHostServiceProvider/LocalHostServiceProvider.tsx](apps/desktop/src/renderer/routes/_authenticated/providers/LocalHostServiceProvider/LocalHostServiceProvider.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/settings/projects/$projectId/page.tsx](apps/desktop/src/renderer/routes/_authenticated/settings/projects/$projectId/page.tsx)
- [apps/desktop/src/renderer/routes/_authenticated/settings/v2-project/$projectId/components/V2ProjectSettings/V2ProjectSettings.tsx](apps/desktop/src/renderer/routes/_authenticated/settings/v2-project/$projectId/components/V2ProjectSettings/V2ProjectSettings.tsx)
- [packages/cli/src/commands/automations/resolveAutomationTarget.test.ts](packages/cli/src/commands/automations/resolveAutomationTarget.test.ts)
- [packages/cli/src/commands/automations/resolveAutomationTarget.ts](packages/cli/src/commands/automations/resolveAutomationTarget.ts)
- [packages/cli/src/lib/host-target/resolveHostTarget.test.ts](packages/cli/src/lib/host-target/resolveHostTarget.test.ts)
- [packages/cli/src/lib/host-target/resolveHostTarget.ts](packages/cli/src/lib/host-target/resolveHostTarget.ts)
- [packages/host-service/drizzle/meta/_journal.json](packages/host-service/drizzle/meta/_journal.json)
- [packages/host-service/src/app.ts](packages/host-service/src/app.ts)
- [packages/host-service/src/db/db.ts](packages/host-service/src/db/db.ts)
- [packages/host-service/src/db/schema.ts](packages/host-service/src/db/schema.ts)
- [packages/host-service/src/index.ts](packages/host-service/src/index.ts)
- [packages/host-service/src/providers/auth/JwtAuthProvider/index.ts](packages/host-service/src/providers/auth/JwtAuthProvider/index.ts)
- [packages/host-service/src/runtime/pull-requests/pull-requests.test.ts](packages/host-service/src/runtime/pull-requests/pull-requests.test.ts)
- [packages/host-service/src/runtime/pull-requests/pull-requests.ts](packages/host-service/src/runtime/pull-requests/pull-requests.ts)
- [packages/host-service/src/runtime/pull-requests/utils/github-query/github-query.test.ts](packages/host-service/src/runtime/pull-requests/utils/github-query/github-query.test.ts)
- [packages/host-service/src/runtime/pull-requests/utils/github-query/github-query.ts](packages/host-service/src/runtime/pull-requests/utils/github-query/github-query.ts)
- [packages/host-service/src/runtime/pull-requests/utils/github-query/index.ts](packages/host-service/src/runtime/pull-requests/utils/github-query/index.ts)
- [packages/host-service/src/runtime/pull-requests/utils/github-query/types.ts](packages/host-service/src/runtime/pull-requests/utils/github-query/types.ts)
- [packages/host-service/src/safety.ts](packages/host-service/src/safety.ts)
- [packages/host-service/src/serve.ts](packages/host-service/src/serve.ts)
- [packages/host-service/src/trpc/router/host/cloud-api-error.test.ts](packages/host-service/src/trpc/router/host/cloud-api-error.test.ts)
- [packages/host-service/src/trpc/router/host/cloud-api-error.ts](packages/host-service/src/trpc/router/host/cloud-api-error.ts)
- [packages/host-service/src/trpc/router/host/host.ts](packages/host-service/src/trpc/router/host/host.ts)
- [packages/host-service/src/trpc/router/pull-requests/procedures/get-diff.ts](packages/host-service/src/trpc/router/pull-requests/procedures/get-diff.ts)
- [packages/host-service/src/trpc/router/pull-requests/procedures/get-linked-workspace.ts](packages/host-service/src/trpc/router/pull-requests/procedures/get-linked-workspace.ts)
- [packages/host-service/src/trpc/router/pull-requests/procedures/get-threads.ts](packages/host-service/src/trpc/router/pull-requests/procedures/get-threads.ts)
- [packages/host-service/src/trpc/router/pull-requests/pull-requests.ts](packages/host-service/src/trpc/router/pull-requests/pull-requests.ts)
- [packages/host-service/src/trpc/router/router.ts](packages/host-service/src/trpc/router/router.ts)
- [packages/host-service/src/tunnel/registration-state.ts](packages/host-service/src/tunnel/registration-state.ts)
- [packages/host-service/src/types.ts](packages/host-service/src/types.ts)
- [packages/host-service/test/pull-requests-scaling.test.ts](packages/host-service/test/pull-requests-scaling.test.ts)
- [packages/host-service/test/pull-requests.test.ts](packages/host-service/test/pull-requests.test.ts)

</details>



## Purpose & Scope
This page provides a high-level overview of `packages/host-service`, the core local daemon that powers Paradev. Operating as an independent Hono and tRPC server instance per organization, the host service runs locally on the user's machine (or inside a cloud sandbox) to own local system resources: git repositories, isolated worktrees, terminal sessions, filesystem watchers, and AI agent execution runtimes [packages/host-service/src/serve.ts:31-42](), [packages/host-service/src/app.ts:149-162]().

As a parent page, this document outlines the architecture of the local runtime and connects to detailed child pages covering lifecycle management, terminal multiplexing, workspace/git automation, filesystem operations, and remote relay connectivity.

Sources: `packages/host-service/src/serve.ts:31-42](), [packages/host-service/src/app.ts:149-162]()`

---

## Architecture Overview

The local runtime bridges the Electron desktop application (or CLI) with system-level operations. The desktop main process uses `HostServiceCoordinator` to spawn, monitor, and connect to host service daemon processes [apps/desktop/src/main/lib/host-service-coordinator.ts:46-97](). Inside `packages/host-service`, `createApp()` initializes the Hono application router, tRPC endpoint handlers, SQLite database layer (`HostDb`), and background subsystems [packages/host-service/src/app.ts:149-181]().

```mermaid
graph TD
    subgraph "Desktop Main Process"
        HSC["HostServiceCoordinator"] -->|Spawns & Monitors| HSProc["Host Service Process"]
    end
    subgraph "Host Service Daemon (packages/host-service)"
        HSProc -->|Bootstrap| App["createApp (app.ts)"]
        App --> Router["tRPC appRouter"]
        App --> DB["HostDb (SQLite)"]
        App --> EventBus["EventBus & GitWatcher"]
        App --> PTY["pty-daemon Supervisor"]
    end
    
    Sources: [apps/desktop/src/main/lib/host-service-coordinator.ts:46-97](), [packages/host-service/src/app.ts:149-181]()
```

---

## 3.1 Host Service Lifecycle & Coordinator

The host service lifecycle is co-managed by the Electron desktop application and the daemon entrypoint (`serve.ts`) [apps/desktop/src/main/lib/host-service-coordinator.ts:46-97](), [packages/host-service/src/serve.ts:31-42](). The `HostServiceCoordinator` in the desktop main process handles port allocation, environment variable injection, health checks, rotating log capture, and automatic respawning upon unexpected crashes. 

For complete details on bootstrap routines, manifest probing, IPC coordination, and self-update hooks, see [Host Service Lifecycle & Coordinator](#3.1).

```mermaid
graph TD
    subgraph "Lifecycle & Coordination"
        DesktopMain["apps/desktop main"] -->|HostServiceCoordinator| Coord["spawn() / adopt()"]
        Coord -->|Health Poll| Manifest["Host Manifest File"]
        DaemonMain["packages/host-service serve.ts"] -->|Boot & Migrate| AppBoot["createApp()"]
    end
    
    Sources: [apps/desktop/src/main/lib/host-service-coordinator.ts:46-97](), [packages/host-service/src/serve.ts:31-42]()
```

Sources: `[apps/desktop/src/main/lib/host-service-coordinator.ts:46-97](), [packages/host-service/src/serve.ts:31-42]()`

---

## 3.2 Terminal Subsystem

Terminal management is delegated to a dedicated pseudo-terminal (PTY) daemon and managed sessions inside `packages/host-service`. The terminal stack handles high-throughput stream capture, workspace terminal bindings, flow control, and ANSI sequence parsing to support embedded `xterm.js` renderers across desktop mosaic panes and mobile webviews.

For detailed documentation on the PTY supervisor, write coalescers, catch-up rings, and terminal agent integration, see [Terminal Subsystem](#3.2).

Sources: `[packages/host-service/src/app.ts:55-58]()`

---

## 3.3 Workspaces, Projects & Git

The host service manages project configurations and isolated git worktrees through `packages/host-service` data models and background synchronization routines [packages/host-service/src/db/schema.ts:86-129](). It executes git commands, coordinates worktree creation and adoption [packages/host-service/src/trpc/router/workspace-creation/utils/exec-gh.ts](), tracks pull request states via GitHub API integrations, and maintains durable history records.

For deeper coverage of workspace adoption, teardown scripts, git status stores, and PR polling workers, see [Workspaces, Projects & Git](#3.3).

Sources: `[packages/host-service/src/db/schema.ts:86-129](), [packages/host-service/src/runtime/pull-requests/pull-requests.ts:1-62]()`

---

## 3.4 Filesystem, Watching & Event Bus

Local filesystem operations—including directory traversal, text search, file reading/writing, and debounced file watching—are handled by `packages/workspace-fs` and exposed via the host service filesystem router. Concurrently, the internal `EventBus` and `GitWatcher` broadcast real-time change events to connected workspace clients [packages/host-service/src/app.ts:29-30]().

For details on event coalescing, git change polling, and workspace-client subscriptions, see [Filesystem, Watching & Event Bus](#3.4).

Sources: `[packages/host-service/src/app.ts:29-30]()`

---

## 3.5 Remote Access: Relay & Tunnels

To support remote collaboration, cloud sandboxes, and mobile access, the host service includes a tunnel client that connects securely to `apps/relay`. This integration authenticates incoming connections using JSON Web Tokens (JWT) and pre-shared keys (PSK), establishing encrypted proxy routing for workspace clients without exposing raw ports to the public internet [packages/host-service/src/serve.ts:29]().

For specifications on the relay service protocol, authentication providers, and remote tunnel management, see [Remote Access: Relay & Tunnels](#3.5).

Sources: `[packages/host-service/src/serve.ts:29]()`

---

