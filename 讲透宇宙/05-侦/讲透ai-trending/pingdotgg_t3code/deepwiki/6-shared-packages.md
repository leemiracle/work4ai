<!-- source: DeepWiki mcp.deepwiki.com · repo pingdotgg/t3code · page 6 Shared Packages · fetched 2026-11-19 -->

# Shared Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/package.json](apps/desktop/package.json)
- [apps/mobile/package.json](apps/mobile/package.json)
- [apps/server/package.json](apps/server/package.json)
- [apps/web/package.json](apps/web/package.json)
- [apps/web/src/vite-env.d.ts](apps/web/src/vite-env.d.ts)
- [apps/web/vite.config.ts](apps/web/vite.config.ts)
- [knip.jsonc](knip.jsonc)
- [oxlint-plugin-t3code/package.json](oxlint-plugin-t3code/package.json)
- [package.json](package.json)
- [packages/contracts/package.json](packages/contracts/package.json)
- [packages/effect-acp/package.json](packages/effect-acp/package.json)
- [packages/effect-codex-app-server/package.json](packages/effect-codex-app-server/package.json)
- [packages/shared/package.json](packages/shared/package.json)
- [packages/ssh/package.json](packages/ssh/package.json)
- [packages/tailscale/package.json](packages/tailscale/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/package.json](scripts/package.json)

</details>



The `t3code` monorepo contains shared packages providing common type definitions, schema validations, and utilities used consistently across the web, server, desktop, and mobile applications [packages/contracts/src/index.ts:1-74](), [apps/desktop/src/shell/DesktopShellEnvironment.ts:76-84](). These packages serve as the contract boundary and utility base between frontend, backend, and external AI providers, assuring type safety and coherent data structures throughout the ecosystem [packages/contracts/src/server.ts:31-74](), [packages/shared/src/shell.ts:1-125]().

For detailed documentation about specific contracts, see [Contracts Package](#6.1). For shared utilities and client-side runtime, see [Shared Utilities & Client Runtime](#6.2). For AI agent protocol bridges, see [Effect-ACP & Codex App Server Packages](#6.3).

---

## Purpose and Scope

The shared packages support three core goals:

1. **Type Safety and Validation**: They define TypeScript types and robust `effect/Schema` validators for domain entities, commands, events, and APIs [packages/contracts/src/server.ts:31-74]().
2. **Contract Enforcement**: They act as a shared protocol layer ensuring consistent communication formats between clients, servers, and third-party providers [packages/contracts/src/index.ts:65-74]().
3. **Cross-Platform Utility & Code Reuse**: They provide common logic such as connection supervision, shell/process utilities [packages/shared/src/shell.ts:79-124](), configuration schema parsing, and observability wrappers.

Sources: [packages/contracts/src/server.ts:31-74](), [packages/shared/src/shell.ts:79-124](), [packages/contracts/src/index.ts:65-74]()

---

## Package Architecture

The monorepo organizes shared packages hierarchically, each serving distinct roles while building on the Effect ecosystem for functional programming, schema validation, and dependency management [packages/contracts/src/index.ts:1-5](), [packages/shared/src/shell.ts:6-16]().

Title: Shared Package Dependency Flow
```mermaid
graph TD
    subgraph "External"
      Effect["effect"]
    end

    subgraph "Shared Packages"
      Contracts["@t3tools/contracts"]
      Shared["@t3tools/shared"]
      ClientRuntime["@t3tools/client-runtime"]
      ACP["effect-acp"]
      CodexAppServer["effect-codex-app-server"]
    end

    subgraph "Applications"
      Web["apps/web"]
      Server["apps/server"]
      Desktop["apps/desktop"]
      Mobile["apps/mobile"]
    end
    
    Effect --> Contracts
    Effect --> ACP
    Effect --> CodexAppServer

    Contracts --> Shared
    Shared --> ClientRuntime
    
    ClientRuntime --> Web
    ClientRuntime --> Desktop
    ClientRuntime --> Mobile
    
    Shared --> Server
    Shared --> Web
    Shared --> Desktop
    
    ACP --> Server
    CodexAppServer --> Server
```
Sources: [packages/contracts/src/index.ts:1-74](), [packages/shared/src/shell.ts:1-125](), [apps/desktop/src/shell/DesktopShellEnvironment.ts:76-84]()

---

## Workspace Configuration

All shared packages use `pnpm` workspace protocol for local inter-package dependencies.

| Package Name | Primary Purpose | Core Technologies |
|---|---|---|
| `@t3tools/contracts` | Source of truth for schemas and API boundaries | `effect/Schema` [packages/contracts/src/index.ts:1-74]() |
| `@t3tools/shared` | Cross-layer utilities (Git integration, shell, logging) | `effect/Context`, `effect/Layer` [packages/shared/src/shell.ts:119-124]() |
| `@t3tools/client-runtime` | Client-side state synchronization, connection supervision, and RPC session management | State atoms, RPC client [apps/desktop/src/shell/DesktopShellEnvironment.ts:76-84]() |
| `effect-acp` | Agent Control Protocol implementation | JSON-RPC, `effect/Schema` [packages/contracts/src/index.ts:6-6]() |
| `effect-codex-app-server` | Codex App Server protocol bridging | JSON-RPC, `effect/Schema` [packages/contracts/src/index.ts:55-55]() |

Sources: [packages/contracts/src/index.ts:1-74](), [packages/shared/src/shell.ts:119-124](), [apps/desktop/src/shell/DesktopShellEnvironment.ts:76-84]()

---

## Package Content Overview

### Contracts Package (`@t3tools/contracts`)

This package defines the canonical system validation boundary using `effect/Schema` [packages/contracts/src/server.ts:31-74](). Highlights include strongly-typed identifiers, runtime/settings models (`ServerSettings`, `ServerProvider`), orchestration command/event types, VCS types, and terminal/IPC schemas [packages/contracts/src/index.ts:15-32]().

Sources: [packages/contracts/src/index.ts:15-32](), [packages/contracts/src/server.ts:31-74]()

### Shared Utilities & Client Runtime (`@t3tools/shared` and `@t3tools/client-runtime`)

The `@t3tools/shared` package provides cross-platform logic and utilities such as process spawning resolvers (`SpawnExecutableResolution`) and login shell environment capture (`readEnvironmentFromLoginShell`) [packages/shared/src/shell.ts:73-124](). The `@t3tools/client-runtime` package builds upon these to handle connection lifecycle management, WebSocket RPC sessions, and environment shell/thread state synchronization [apps/desktop/src/shell/DesktopShellEnvironment.ts:76-84]().

Sources: [packages/shared/src/shell.ts:73-124](), [apps/desktop/src/shell/DesktopShellEnvironment.ts:76-84]()

### Effect-ACP & Codex App Server Packages (`effect-acp`, `effect-codex-app-server`)

These packages implement AI agent communication protocols:
- `effect-acp`: Implements the Agent Control Protocol (ACP), a JSON-RPC-over-stdio schema-first protocol for standardized agent communication layers [packages/contracts/src/index.ts:6-6]().
- `effect-codex-app-server`: Provides schema-first API generation and client/server interfaces to bridge the T3 backend server to the external Codex AI agent stack [packages/contracts/src/index.ts:55-55]().

Sources: [packages/contracts/src/index.ts:6-6](), [packages/contracts/src/index.ts:55-55]()

---

## Integration with Consumer Applications

### Code Entity Associations

Title: Contracts and Shared Utilities Code Mapping
```mermaid
graph LR
    subgraph "Contracts [@t3tools/contracts]"
        ServerProvider["ServerProvider"]
        ServerSettings["ServerSettings"]
    end

    subgraph "Shared Utilities [@t3tools/shared]"
        SpawnResolution["SpawnExecutableResolution"]
        ShellEnv["readEnvironmentFromLoginShell"]
    end

    subgraph "Client Runtime [@t3tools/client-runtime]"
        DesktopShellEnv["DesktopShellEnvironment"]
    end

    ServerProvider --> DesktopShellEnv
    ServerSettings --> DesktopShellEnv
    SpawnResolution --> ShellEnv
```
Sources: [packages/contracts/src/server.ts:31-74](), [packages/shared/src/shell.ts:73-124](), [apps/desktop/src/shell/DesktopShellEnvironment.ts:76-84]()

---

## Child Pages for Details

- **Contracts Package (#6.1)** — Detailed schema definitions for IPC, WebSocket Effect RPC, orchestration commands/events, Git/VCS types, keybindings, provider runtime states, terminal contracts, settings, environment and auth models [packages/contracts/src/index.ts:1-74](), [packages/contracts/src/server.ts:31-74]().
- **Shared Utilities & Client Runtime (#6.2)** — In-depth coverage of cross-application utilities such as Git helper functions, shell/process utilities (`SpawnExecutableResolution`), settings parsing helpers, JSON/YAML schema utilities, observability mechanisms, and client-runtime state atoms [packages/shared/src/shell.ts:73-124](), [apps/desktop/src/shell/DesktopShellEnvironment.ts:76-84]().
- **Effect-ACP & Codex App Server Packages (#6.3)** — Documentation on `effect-acp` and `effect-codex-app-server` integration, schema-first API generation, JSON-RPC communication over stdio, and runtime bridging [packages/contracts/src/index.ts:6-55]().

Sources: [packages/contracts/src/index.ts:1-74](), [packages/contracts/src/server.ts:31-74](), [packages/shared/src/shell.ts:73-124](), [apps/desktop/src/shell/DesktopShellEnvironment.ts:76-84]()

---

