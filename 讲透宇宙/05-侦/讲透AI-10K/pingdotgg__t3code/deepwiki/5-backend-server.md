<!-- source: DeepWiki mcp.deepwiki.com · repo pingdotgg/t3code · page 5 Backend Server · fetched 2026-11-19 -->

# Backend Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/server/src/auth/RpcAuthorization.test.ts](apps/server/src/auth/RpcAuthorization.test.ts)
- [apps/server/src/auth/RpcAuthorization.ts](apps/server/src/auth/RpcAuthorization.ts)
- [apps/server/src/environment/ServerEnvironment.ts](apps/server/src/environment/ServerEnvironment.ts)
- [apps/server/src/observability/RpcInstrumentation.ts](apps/server/src/observability/RpcInstrumentation.ts)
- [apps/server/src/orchestration-v2/DelegatedCompletionDelivery.test.ts](apps/server/src/orchestration-v2/DelegatedCompletionDelivery.test.ts)
- [apps/server/src/orchestration-v2/Orchestrator.control-reads.test.ts](apps/server/src/orchestration-v2/Orchestrator.control-reads.test.ts)
- [apps/server/src/orchestration-v2/Orchestrator.ts](apps/server/src/orchestration-v2/Orchestrator.ts)
- [apps/server/src/orchestration-v2/ProjectionStore.test.ts](apps/server/src/orchestration-v2/ProjectionStore.test.ts)
- [apps/server/src/orchestration-v2/ProjectionStore.ts](apps/server/src/orchestration-v2/ProjectionStore.ts)
- [apps/server/src/orchestration-v2/ProviderTurnControlService.test.ts](apps/server/src/orchestration-v2/ProviderTurnControlService.test.ts)
- [apps/server/src/orchestration-v2/PullRequestWatchReactor.ts](apps/server/src/orchestration-v2/PullRequestWatchReactor.ts)
- [apps/server/src/orchestration-v2/RestartBackgroundNote.test.ts](apps/server/src/orchestration-v2/RestartBackgroundNote.test.ts)
- [apps/server/src/orchestration-v2/RestartBackgroundNote.ts](apps/server/src/orchestration-v2/RestartBackgroundNote.ts)
- [apps/server/src/orchestration-v2/ThreadManagementService.test.ts](apps/server/src/orchestration-v2/ThreadManagementService.test.ts)
- [apps/server/src/orchestration-v2/ThreadManagementService.ts](apps/server/src/orchestration-v2/ThreadManagementService.ts)
- [apps/server/src/orchestration-v2/ThreadStop.test.ts](apps/server/src/orchestration-v2/ThreadStop.test.ts)
- [apps/server/src/orchestration-v2/pullRequestWatch.test.ts](apps/server/src/orchestration-v2/pullRequestWatch.test.ts)
- [apps/server/src/orchestration-v2/pullRequestWatch.ts](apps/server/src/orchestration-v2/pullRequestWatch.ts)
- [apps/server/src/orchestration-v2/runtimeLayer.test.ts](apps/server/src/orchestration-v2/runtimeLayer.test.ts)
- [apps/server/src/orchestration-v2/threadHistoryPaging.test.ts](apps/server/src/orchestration-v2/threadHistoryPaging.test.ts)
- [apps/server/src/orchestration-v2/threadHistoryPaging.ts](apps/server/src/orchestration-v2/threadHistoryPaging.ts)
- [apps/server/src/persistence/Migrations.ts](apps/server/src/persistence/Migrations.ts)
- [apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.test.ts](apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.test.ts)
- [apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.ts](apps/server/src/persistence/Migrations/094_TurnItemMessageOrdinalIndex.ts)
- [apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.test.ts](apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.test.ts)
- [apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.ts](apps/server/src/persistence/Migrations/095_TurnItemInlineWorkOutput.ts)
- [apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.test.ts](apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.test.ts)
- [apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.ts](apps/server/src/persistence/Migrations/096_RepairStaleTitleRegeneration.ts)
- [apps/server/src/persistence/reconcileV2PreviewMigration.test.ts](apps/server/src/persistence/reconcileV2PreviewMigration.test.ts)
- [apps/server/src/server.ts](apps/server/src/server.ts)
- [apps/server/src/ws.test.ts](apps/server/src/ws.test.ts)
- [apps/server/src/ws.ts](apps/server/src/ws.ts)
- [packages/client-runtime/src/state/commandPermissions.test.ts](packages/client-runtime/src/state/commandPermissions.test.ts)
- [packages/client-runtime/src/state/server.test.ts](packages/client-runtime/src/state/server.test.ts)
- [packages/client-runtime/src/state/server.ts](packages/client-runtime/src/state/server.ts)
- [packages/client-runtime/src/state/serverConfigProjection.test.ts](packages/client-runtime/src/state/serverConfigProjection.test.ts)
- [packages/client-runtime/src/state/serverConfigProjection.ts](packages/client-runtime/src/state/serverConfigProjection.ts)
- [packages/client-runtime/src/state/threadHistoryMerge.test.ts](packages/client-runtime/src/state/threadHistoryMerge.test.ts)
- [packages/client-runtime/src/state/threadHistoryMerge.ts](packages/client-runtime/src/state/threadHistoryMerge.ts)
- [packages/contracts/src/clientRpcPermissions.ts](packages/contracts/src/clientRpcPermissions.ts)
- [packages/contracts/src/environment.ts](packages/contracts/src/environment.ts)
- [packages/contracts/src/orchestrationV2.ts](packages/contracts/src/orchestrationV2.ts)
- [packages/contracts/src/rpc.ts](packages/contracts/src/rpc.ts)
- [packages/contracts/src/threadPullRequest.ts](packages/contracts/src/threadPullRequest.ts)

</details>



## Purpose and Scope

The backend server is a Node.js and Bun application that acts as the central runtime for T3Code [apps/server/src/server.ts:1-40](). It exposes HTTP and WebSocket endpoints to client applications, managing the core orchestration of AI-assisted coding workflows, Git version control operations, terminal sessions with PTY integration, keybindings management, multi-provider AI integrations, observability telemetry, and preview automation.

The backend is architected using **Effect.js**, enabling functional reactive programming patterns with effectful dependency injection, composable layers of services, robust error handling, and asynchronous resource lifecycle management [apps/server/src/server.ts:19-21]().

This wiki page provides a high-level overview of the backend server's architecture, responsibilities, and core service layers. For detailed technical information, see the dedicated child pages:

- [Server Bootstrap & Lifecycle](#5.1) — Server startup, Effect layer composition, readiness gates, runtime state, graceful shutdown, CLI entrypoints [apps/server/src/server.ts:108-113]()
- [WebSocket & HTTP Server](#5.2) — HTTP and WebSocket server setup, routing, authentication, static asset serving, attachment handling, RPC method authorization [apps/server/src/ws.ts:1-176](), [apps/server/src/server.ts:44]()
- [Orchestration Engine](#5.3) — AI orchestration system overview (`Orchestrator`), session lifecycle, turn execution, command/event processing, read model projection (`ProjectionStore`), reactors [apps/server/src/orchestration-v2/Orchestrator.ts:1-188](), [apps/server/src/orchestration-v2/ProjectionStore.ts:1-191]()
- [Git Integration Backend](#5.4) — Git VCS backend services, `GitManager`, workflow services, status broadcasting, checkpointing system [apps/server/src/server.ts:105]()
- [Terminal Backend](#5.5) — `TerminalManager`, PTY adapters for Node and Bun, session lifecycle, IO streaming over RPC [apps/server/src/server.ts:86]()
- [Keybindings System](#5.6) — Server-side keybinding config lifecycle, client matching, when-clause evaluation, project script bindings [apps/server/src/server.ts:107]()
- [AI Provider Adapters](#5.7) — Multi-provider architecture with adapter and driver layers, provider instance registry, text generation and review services [apps/server/src/server.ts:65-72](), [apps/server/src/server.ts:81]()
- [Observability & Telemetry](#5.8) — Server-side tracing, metrics, logging sinks, analytics pipeline, host resource monitoring via native Rust binary [apps/server/src/server.ts:62-64]()
- [MCP, Devices & Preview Automation](#5.9) — Model Context Protocol HTTP server, preview automation broker, port scanning, session registry, device bridging [apps/server/src/server.ts:87-103]()
- [Usage Accounting & Storage Maintenance](#5.10) — Transcript scanning, aggregation, usage limit sources, scheduled tasks, and storage cleanup [apps/server/src/storageCleanup.ts:1-15]()

Sources: [apps/server/src/server.ts:1-113](), [apps/server/src/ws.ts:1-176](), [apps/server/src/orchestration-v2/Orchestrator.ts:1-188](), [apps/server/src/orchestration-v2/ProjectionStore.ts:1-191]()

---

## Architecture Overview

### Effect-Based Architecture

The backend server employs the Effect.js library as a foundational framework:

- **Dependency Injection & Modular Layers**: Services and resources are composed into dependency layers allowing sandboxed scoped environments using `Layer` and service contexts [apps/server/src/server.ts:25-27]().

- **Typed Error Handling**: Domain-specific errors are modeled as tagged classes derived from `Schema.TaggedError` for fine-grained error transport across asynchronous boundaries [apps/server/src/ws.ts:54-94]().

- **Asynchronous Resource Management**: The server uses `Effect.Scope` to automatically manage lifecycles and finalizers of resources such as database connections, threads, and network sockets [apps/server/src/server.ts:23-26]().

### Server Service Composition Diagram

```mermaid
graph TB
  subgraph "ServerBootstrapLayer"
    ServerEntry["server.ts"] --> NodeHttpServer["NodeHttpServer"]
    NodeHttpServer --> HttpRouter["HttpRouter"]
    NodeHttpServer --> WsRpcServer["ws.ts"]
  end

  subgraph "CoreServerServices"
    WsRpcServer --> Orchestrator["Orchestrator.ts"]
    WsRpcServer --> GitManager["GitManager.ts"]
    WsRpcServer --> TerminalManager["Manager.ts"]
    WsRpcServer --> ServerSettings["serverSettings.ts"]
  end

  subgraph "PersistenceAndStateLayers"
    ServerSettings --> SqlitePersistence["Sqlite.ts"]
    Orchestrator --> OrchestrationEventStore["OrchestrationEventStore.ts"]
  end
```

Diagram bridging natural language names to code entities (`server.ts`, `ws.ts`, `Orchestrator.ts`, `GitManager.ts`, `Manager.ts`, `serverSettings.ts`, `Sqlite.ts`, `OrchestrationEventStore.ts`).

Sources: [apps/server/src/server.ts:1-113](), [apps/server/src/ws.ts:1-176]()

---

## HTTP & WebSocket Server

The backend exposes a dual HTTP and WebSocket server on the same port leveraging the Effect platform's HTTP primitives. This supports standard REST APIs as well as effect-based JSON-RPC over WebSocket for real-time bidirectional communication [apps/server/src/server.ts:15-28](), [apps/server/src/ws.ts:104-113]().

### Routing and Middleware

The `HttpRouter` manages route composition with layered middleware for authentication, CORS handling, compression, and static asset serving [apps/server/src/server.ts:27-36](). The RPC routes for orchestration and provider interactions are defined in the WebSocket layer [apps/server/src/ws.ts:1-176]().

### WebSocket RPC Authorization

RPC methods are scoped with authorization requirements mapped to specific environment permission scopes ensuring that all RPC invocations verify correct user authorization before execution [apps/server/src/ws.ts:99-105]().

### HTTP & WebSocket Architecture Diagram

```mermaid
graph LR
  Client["Client"] -->|"HTTP or WS Upgrade"| NodeHttpServer["NodeHttpServer"]

  subgraph "EffectPlatformRouting"
    NodeHttpServer --> HttpRouter["HttpRouter"]
    HttpRouter --> PullRequestHttp["pullRequest/http.ts"]
    HttpRouter --> SpeechHttp["speech/http.ts"]
  end

  subgraph "WebSocketRpcSubsystem"
    NodeHttpServer --> WsRpcServer["ws.ts"]
    WsRpcServer --> OrchestrationV2WsMethods["ORCHESTRATION_V2_WS_METHODS"]
    WsRpcServer --> WsMethods["WS_METHODS"]
  end
```

Diagram bridging service/protocol concepts to code definitions (`pullRequest/http.ts`, `speech/http.ts`, `ws.ts`, `ORCHESTRATION_V2_WS_METHODS`, `WS_METHODS`).

Sources: [apps/server/src/server.ts:15-36](), [apps/server/src/ws.ts:1-176](), [packages/contracts/src/rpc.ts:103-105]()

---

## Core Subsystems Overview

The backend server is designed as a cohesive set of modular subsystems, each layered and integrated via Effect.js dependency injection. Their responsibilities and how they fit into the backend are briefly surveyed below:

### Server Bootstrap & Lifecycle

Handles the performant startup of the Node backend process, including composition of Effect layers, readiness gating for service availability, CLI entrypoints for server operations, runtime settings resolution, handling graceful shutdowns, and integration with self-update mechanisms.

For deep insights, see [Server Bootstrap & Lifecycle](#5.1) [apps/server/src/server.ts:108-113]()

---

### WebSocket & HTTP Server

Manages the shared HTTP/WebSocket runtime server instance, routing incoming requests according to path prefixes and RPC protocol, handling client authentication scopes, serving static and asset resources, and controlling attachment upload/download workflows.

See [WebSocket & HTTP Server](#5.2) for details [apps/server/src/ws.ts:1-176]()

---

### Orchestration Engine

Coordinates the central AI interaction orchestration: dispatches commands via `Orchestrator`, processes events via `EventSink`, maintains read model projections via `ProjectionStore`, and runs event reactors integrating provider runtime states.

See child pages under [Orchestration Engine](#5.3) [apps/server/src/orchestration-v2/Orchestrator.ts:1-188](), [apps/server/src/orchestration-v2/ProjectionStore.ts:1-191]()

---

### Git Integration Backend

Provides rich server-side Git and VCS services: manages repository configurations, enforces Git workflows, broadcasts status changes, integrates with Pull Request workflows, and supports a checkpoint system capturing historical snapshots for diffs, reverts, and archival.

Detailed info in [Git Integration Backend](#5.4) [apps/server/src/git/GitManager.ts:1-50]()

---

### Terminal Backend

Hosts the `TerminalManager` service which orchestrates PTY sessions (with Node and Bun adapters), manages lifecycle attached to threads/environments, streams terminal IO over RPC, and integrates terminal state into the orchestration.

See [Terminal Backend](#5.5) [apps/server/src/terminal/Manager.ts:1-50]()

---

### Keybindings System

Manages server-side keybinding configurations, watches for changes, evaluates client-side "when" clause conditions, and propagates binding updates. Supports project-local and global bindings as well as integration with project scripts.

See [Keybindings System](#5.6) [apps/server/src/keybindings.ts:1-50]()

---

### AI Provider Adapters

Supports a multi-provider architecture where AI providers are represented by driver and adapter layers. Manages provider instance lifecycles, routing requests through `ProviderRegistry`, cataloging models, usage limits, and providing text generation and review services utilized in threads and PR workflows.

See [AI Provider Adapters](#5.7) [apps/server/src/provider/ProviderRegistry.ts:1-50]()

---

### Observability & Telemetry

Implements server-side tracing, metrics collection, logs sinks, and an analytics pipeline for identifying users and usage events. Runs a native Rust binary for resource monitoring, and provides telemetry interfaces consumed by the frontend.

See [Observability & Telemetry](#5.8) [apps/server/src/telemetry/AnalyticsService.ts:1-50]()

---

### MCP & Preview Automation

Runs the Model Context Protocol HTTP server alongside a preview automation broker. Manages port scanning, automation sessions, and device service bridging enabling AI agents controlling the integrated browser preview UI.

See [MCP, Devices & Preview Automation](#5.9) [apps/server/src/mcp/McpHttpServer.ts:1-50](), [apps/server/src/mcp/PreviewAutomationBroker.ts:1-50]()

---

### Usage Accounting & Storage Maintenance

Scans provider transcripts, aggregates usage metrics, manages usage limit pricing sources, coordinates scheduled tasks and webhooks, and executes storage cleanup and database compaction routines.

See [Usage Accounting & Storage Maintenance](#5.10) [apps/server/src/storageCleanup.ts:1-15]()

---

## Summary

The backend server is the core node runtime for T3Code, composed of dependency-injected effect layers providing a highly modular and composable foundation. It integrates real-time RPC-based client communication, orchestration of AI-powered coding session lifecycles, tight Git integration with checkpointing, terminal management, multi-provider AI abstractions, and robust telemetry.

Detailed subsystem designs and implementation notes are covered in the child pages linked above.

---

Sources:
- [apps/server/src/server.ts:1-113]()
- [apps/server/src/ws.ts:1-176]()
- [apps/server/src/orchestration-v2/Orchestrator.ts:1-188]()
- [apps/server/src/orchestration-v2/ProjectionStore.ts:1-191]()
- [apps/server/src/storageCleanup.ts:1-15]()

---

