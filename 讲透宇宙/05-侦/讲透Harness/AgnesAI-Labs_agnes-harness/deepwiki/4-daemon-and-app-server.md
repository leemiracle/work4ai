<!-- source: DeepWiki mcp.deepwiki.com · repo AgnesAI-Labs/agnes-harness · page 4 Daemon and App Server · fetched 2026-11-13 -->

# Daemon and App Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/daemon/src/local/methods/acp.ts](packages/daemon/src/local/methods/acp.ts)
- [packages/daemon/src/local/methods/agnes.ts](packages/daemon/src/local/methods/agnes.ts)
- [packages/daemon/test/session-extras.test.ts](packages/daemon/test/session-extras.test.ts)
- [packages/daemon/test/unified-app-server.e2e.test.ts](packages/daemon/test/unified-app-server.e2e.test.ts)
- [packages/host/src/host.ts](packages/host/src/host.ts)

</details>



The Daemon and App Server component provides the unified runtime infrastructure for Agnes Harness (AGH). It coordinates client connections via JSON-RPC protocols (`agnes/acp`), manages process supervision, schedules session workers, hosts web serving endpoints, and maintains durable state synchronization across local and remote boundaries. 

For implementation details, refer to the child pages covering [RPC Methods and Session Projection](#4.1), [Supervisor, Worker Pool and Registry](#4.2), [Worker Runtime](#4.3), and [Storage, Persistence and IPC Robustness](#4.4).

```mermaid
graph TD
    Client["ClientSDK"] -->|WebSocket/IPC| Endpoint["LocalEndpoint\npackages/daemon/src/local/endpoint.ts"]
    Endpoint -->|JSON-RPC| AgnesMethods["AgnesMethods\npackages/daemon/src/local/methods/agnes.ts"]
    Endpoint -->|ACP Stream| Feed["Feed\npackages/daemon/src/local/methods/acp.ts"]
    Endpoint -->|Process Supervision| Supervisor["startProductionSupervisor\npackages/daemon/src/supervisor/supervisor.ts"]
    Supervisor -->|Spawns Worker| Worker["WorkerRuntime\npackages/daemon/src/worker/main.ts"]
    Supervisor -->|Manages State| Registry["SessionRegistry\npackages/daemon/src/local/sessions.ts"]
    
    subgraph "Host Boundary"
    Supervisor --> Host["Host\npackages/host/src/host.ts"]
    end
```
Sources: `packages/daemon/src/supervisor/supervisor.ts`, `packages/daemon/src/local/endpoint.ts`, `packages/daemon/src/local/methods/agnes.ts`, `packages/daemon/src/local/methods/acp.ts`, `packages/host/src/host.ts`

---

## 4.1 RPC Methods and Session Projection

The daemon implements a dual-protocol RPC routing layer supporting standard ACP and custom `_agnes/v1` extensions [packages/daemon/test/session-extras.test.ts:114-116](). It manages session prompters, validates prompt attachments [packages/daemon/test/session-extras.test.ts:74-88](), tracks cost ledgers [packages/daemon/test/session-extras.test.ts:169-173](), and projects UI timelines (`session.projectUI`) for browser and CLI clients.

For comprehensive details on method dispatch, stream management, and UI projection schemas, see [RPC Methods and Session Projection](#4.1).

Sources: `packages/daemon/src/local/methods/agnes.ts`, `packages/daemon/src/local/methods/acp.ts`, `packages/daemon/test/session-extras.test.ts`

---

## 4.2 Supervisor, Worker Pool and Registry

Process supervision is anchored by the production supervisor [packages/daemon/test/unified-app-server.e2e.test.ts:132-143](), which orchestrates single-resident worker lifecycles [packages/daemon/test/unified-app-server.e2e.test.ts:44-48](). The supervisor coordinates worker links, tracks session registries (`SessionRegistry`), monitors skill updates, and handles remote session bindings.

For details on failure recovery, process spawning, and registry synchronization, see [Supervisor, Worker Pool and Registry](#4.2).

Sources: `packages/daemon/test/unified-app-server.e2e.test.ts`, `packages/daemon/src/supervisor/supervisor.ts`, `packages/daemon/src/local/sessions.ts`

---

## 4.3 Worker Runtime

The worker runtime executes agent sessions, handles resource reloads, manages Model Context Protocol (MCP) server rows, and renders tool execution details. Workers communicate with the daemon over isolated IPC links while executing tools inside sandboxed environments.

For information on worker commands, runtime reloads, and tool detail pagination (`readToolDetailPage`), see [Worker Runtime](#4.3).

Sources: `packages/daemon/src/local/methods/agnes.ts`, `packages/worker-runtime`

---

## 4.4 Storage, Persistence and IPC Robustness

Production storage layers ensure durability for session state, artifact registries, and ownership credentials. The daemon enforces strict IPC transport validation, truncated scan bounds, process ownership locks, and session preference settings.

For details on storage backends, persistence guarantees, and ownership enforcement, see [Storage, Persistence and IPC Robustness](#4.4).

Sources: `packages/daemon/src/storage/session-ownership.js`, `packages/daemon/src/storage/workspaces.js`

---

## Daemon Execution and Coordination Flow

```mermaid
graph TD
    Incoming["IncomingRequest"] -->|IPC_or_WS| Router["LocalEndpoint\npackages/daemon/src/local/endpoint.ts"]
    Router -->|Queue Admission| Queue["CommandQueue\npackages/daemon/src/local/command-queue.ts"]
    Queue -->|Executes| MethodHandler["AgnesContext\npackages/daemon/src/local/methods/agnes.ts"]
    MethodHandler -->|Delegates Session| HostSession["HostSession\npackages/host/src/host.ts"]
    HostSession -->|Invokes Kernel| CoreKernel["Kernel\npackages/core"]
    CoreKernel -->|Returns Events| Feed["Feed\npackages/daemon/src/local/methods/acp.ts"]
    Feed -->|Projects UI| ClientUI["UIProjection\npackages/protocol"]
```
Sources: `packages/daemon/src/local/endpoint.ts`, `packages/daemon/src/local/command-queue.ts`, `packages/daemon/src/local/methods/agnes.ts`, `packages/host/src/host.ts`

---

