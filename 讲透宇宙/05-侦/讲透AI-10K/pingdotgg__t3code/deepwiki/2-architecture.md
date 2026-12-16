<!-- source: DeepWiki mcp.deepwiki.com · repo pingdotgg/t3code · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/desktop/package.json](apps/desktop/package.json)
- [apps/mobile/package.json](apps/mobile/package.json)
- [apps/server/package.json](apps/server/package.json)
- [apps/server/src/auth/RpcAuthorization.test.ts](apps/server/src/auth/RpcAuthorization.test.ts)
- [apps/server/src/auth/RpcAuthorization.ts](apps/server/src/auth/RpcAuthorization.ts)
- [apps/server/src/environment/ServerEnvironment.ts](apps/server/src/environment/ServerEnvironment.ts)
- [apps/server/src/observability/RpcInstrumentation.ts](apps/server/src/observability/RpcInstrumentation.ts)
- [apps/server/src/server.ts](apps/server/src/server.ts)
- [apps/server/src/ws.test.ts](apps/server/src/ws.test.ts)
- [apps/server/src/ws.ts](apps/server/src/ws.ts)
- [apps/web/package.json](apps/web/package.json)
- [apps/web/src/vite-env.d.ts](apps/web/src/vite-env.d.ts)
- [apps/web/vite.config.ts](apps/web/vite.config.ts)
- [knip.jsonc](knip.jsonc)
- [oxlint-plugin-t3code/package.json](oxlint-plugin-t3code/package.json)
- [package.json](package.json)
- [packages/client-runtime/src/state/commandPermissions.test.ts](packages/client-runtime/src/state/commandPermissions.test.ts)
- [packages/client-runtime/src/state/server.test.ts](packages/client-runtime/src/state/server.test.ts)
- [packages/client-runtime/src/state/server.ts](packages/client-runtime/src/state/server.ts)
- [packages/client-runtime/src/state/serverConfigProjection.test.ts](packages/client-runtime/src/state/serverConfigProjection.test.ts)
- [packages/client-runtime/src/state/serverConfigProjection.ts](packages/client-runtime/src/state/serverConfigProjection.ts)
- [packages/contracts/package.json](packages/contracts/package.json)
- [packages/contracts/src/clientRpcPermissions.ts](packages/contracts/src/clientRpcPermissions.ts)
- [packages/contracts/src/environment.ts](packages/contracts/src/environment.ts)
- [packages/contracts/src/rpc.ts](packages/contracts/src/rpc.ts)
- [packages/effect-acp/package.json](packages/effect-acp/package.json)
- [packages/effect-codex-app-server/package.json](packages/effect-codex-app-server/package.json)
- [packages/shared/package.json](packages/shared/package.json)
- [packages/ssh/package.json](packages/ssh/package.json)
- [packages/tailscale/package.json](packages/tailscale/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/package.json](scripts/package.json)

</details>



## Purpose and Scope

This document provides a high-level architectural overview of the T3Code system, covering the client-server design, multi-process model, and core architectural patterns. It establishes foundational concepts that are expanded in the following child pages:

- For monorepo organization and build tooling, see [Monorepo Structure](#2.1)  
- For deployment models (web SPA vs. Electron desktop), see [Application Deployment Models](#2.2)  
- For WebSocket and RPC communication patterns, see [Frontend-Backend Communication](#2.3)  
- For event sourcing and orchestration details, see [Event Sourcing Architecture](#2.4)  

Sources: [apps/web/package.json:1-12](), [apps/server/package.json:1-24](), [packages/contracts/package.json:9-22]()

## Client-Server Architecture

T3Code uses a **client-server architecture** where the frontend, implemented primarily as a React SPA (`apps/web`), communicates with a Node.js/Bun backend (`apps/server`) via WebSocket-based RPC and HTTP [apps/web/package.json:1-12](), [apps/server/package.json:10-24](). There are three main client surfaces:
- **Web application**: runs in standard browsers (`apps/web`) [apps/web/package.json:1-12]()  
- **Electron desktop application**: wraps the web interface in a native shell alongside a local backend sidecar (`apps/desktop`) [apps/desktop/package.json:1-13]()  
- **React Native mobile application**: shares core client runtime packages and contracts with web (`apps/mobile`) [apps/mobile/package.json:1-76]()  

All clients share common TypeScript contracts and runtime abstractions defined in `@t3tools/contracts` and `@t3tools/client-runtime` [packages/contracts/package.json:9-22](), [apps/mobile/package.json:75-76]().

### Topology and Code Entity Mapping
```mermaid
graph TB
    subgraph "Frontend Layer [@t3tools/web]"
        WebApp["AppRoot<br/>apps/web/package.json"]
        Router["Router<br/>@tanstack/react-router"]
        ClientRuntime["ClientRuntime<br/>@t3tools/client-runtime"]
    end
    
    subgraph "Backend Layer [t3 / apps/server]"
        WsServer["websocketRpcRouteLayer<br/>apps/server/src/ws.ts"]
        ServerEntry["ServerEntry<br/>apps/server/src/bin.ts"]
    end
    
    subgraph "Core Services [Backend]"
        OrchestrationEngine["Orchestrator<br/>apps/server/src/orchestration-v2/Orchestrator.ts"]
        GitManager["GitManager<br/>apps/server/src/git/GitManager.ts"]
        TerminalManager["TerminalManager<br/>apps/server/src/terminal/Manager.ts"]
    end
    
    subgraph "Persistence Layer"
        SqlitePersistence["SqlitePersistence<br/>apps/server/src/persistence/Sqlite.ts"]
    end

    WebApp --> Router
    Router -->|"WebSocket RPC (WS_METHODS)"| WsServer
    WsServer --> OrchestrationEngine
    WsServer --> GitManager
    WsServer --> TerminalManager

    OrchestrationEngine --> SqlitePersistence
    WebApp --> ClientRuntime
```
Sources: [apps/web/package.json:1-12](), [apps/server/src/ws.ts:1-58](), [apps/server/package.json:10-12]()

### Request Flow and Communication

Communication between frontend and backend predominantly uses a **WebSocket RPC system** built on Effect-based routing schemas defined under constants like `WS_METHODS` and `ORCHESTRATION_V2_WS_METHODS` in [apps/server/src/ws.ts:35-105](). 

### RPC Interaction Sequence
```mermaid
sequenceDiagram
    participant UI as "ReactUI"
    participant WS as "websocketRpcRouteLayer<br/>apps/server/src/ws.ts"
    participant Orchestrator as "Orchestrator<br/>apps/server/src/orchestration-v2/Orchestrator.ts"

    UI->>WS: "WS_METHODS.orchestration.dispatchCommand"
    WS->>Orchestrator: "dispatchCommand()"
    Orchestrator-->>WS: "Stream<OrchestrationEvent>"
    WS-->>UI: "RPC Stream Response"
```
Sources: [apps/server/src/ws.ts:20-58](), [apps/server/src/bin.ts:1-15]()

For detailed protocol implementation, see [Frontend-Backend Communication](#2.3).

## Multi-Process Architecture (Desktop)

The Electron desktop application embraces a **three-process architectural model** to isolate concerns across the main process, backend sidecar, and UI renderer [apps/desktop/package.json:1-13](), [apps/server/package.json:10-12]().

| Process             | Platform          | Responsibility                                            | Code Location/Package                           |
|---------------------|-------------------|-----------------------------------------------------------|------------------------------------------------|
| **Main Process**     | Electron Node.js  | Application lifecycle, window management, backend spawning  | `apps/desktop` [apps/desktop/package.json:1-13]() |
| **Backend Process**  | Node.js/Bun       | WebSocket server, orchestration engine, Git integration   | `apps/server` [apps/server/package.json:10-12]() |
| **Renderer Process** | Chromium          | React-based frontend UI                                    | `@t3tools/web` [apps/web/package.json:1-12]() |

For deployment configurations and service launchers, see [Application Deployment Models](#2.2).

Sources: [apps/desktop/package.json:1-13](), [apps/server/package.json:10-24]()

## Core Architectural Patterns

### Event Sourcing and Orchestration

At the heart of the server is an **event-sourcing orchestration engine** managing AI interactions, thread lifecycles, and turn executions:
- **Commands** representing user inputs or agent directives are validated and dispatched via `Orchestrator` [apps/server/src/ws.ts:8-45]().
- Processing yields domain **events** stored sequentially in SQLite via `OrchestrationEventStore` [apps/server/src/persistence/OrchestrationEventStore.ts:1-10]().
- A **projection store** read model assembles event history into queryable session/thread states.

### Event Sourcing Code Entity Mapping
```mermaid
graph TB
    subgraph "Command Dispatch"
        ClientReq["Client RPC Request<br/>apps/server/src/ws.ts"]
        CmdDispatcher["Orchestrator<br/>apps/server/src/orchestration-v2/Orchestrator.ts"]
    end

    subgraph "Event Sourcing Pipeline"
        EventStore["OrchestrationEventStore<br/>apps/server/src/persistence/OrchestrationEventStore.ts"]
        ProjectionStore["ProjectionStore<br/>apps/server/src/orchestration-v2/ProjectionStore.ts"]
    end

    ClientReq -->|"dispatchCommand"| CmdDispatcher
    CmdDispatcher -->|"Append Domain Events"| EventStore
    EventStore -->|"Project Read Models"| ProjectionStore
```
Sources: [apps/server/src/ws.ts:8-48](), [apps/server/src/persistence/OrchestrationEventStore.ts:1-15]()

For complete coverage of deciders, projectors, and reactors, see [Event Sourcing Architecture](#2.4).

### Effect-Based Service Architecture

The T3Code backend leverages the **Effect** library for structured effects, dependency injection, and fine-grained lifecycle control [apps/server/package.json:35-80](). Shared schemas defined in `@t3tools/contracts` enforce strict type safety across the client-server boundary [packages/contracts/package.json:9-22]().

Sources: [apps/server/package.json:35-80](), [packages/contracts/package.json:9-22]()

## System Boundaries and Workspace Organization

The project is structured as a **pnpm monorepo** with workspaces targeting modular package development and build orchestration [pnpm-workspace.yaml:1-8]().

| Workspace / Package           | Description                                        |
|------------------------------|---------------------------------------------------|
| `apps/web`                   | React SPA frontend [apps/web/package.json:1-12]() |
| `apps/server`                | Backend server [apps/server/package.json:1-12]()  |
| `apps/desktop`               | Electron desktop wrapper [apps/desktop/package.json:1-13]() |
| `packages/contracts`         | Shared schemas and RPC contracts [packages/contracts/package.json:9-22]() |

For monorepo details, see [Monorepo Structure](#2.1).

Sources: [pnpm-workspace.yaml:1-8](), [package.json:1-25]()

## Links to Child Pages
- [Monorepo Structure](#2.1)  
- [Application Deployment Models](#2.2)  
- [Frontend-Backend Communication](#2.3)  
- [Event Sourcing Architecture](#2.4)

---

