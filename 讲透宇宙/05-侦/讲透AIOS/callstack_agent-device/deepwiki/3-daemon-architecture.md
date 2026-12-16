<!-- source: DeepWiki mcp.deepwiki.com · repo callstack/agent-device · page 3 Daemon Architecture · fetched 2026-11-16 -->

# Daemon Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/daemon-contracts/src/daemon-registration-owner.ts](packages/daemon-contracts/src/daemon-registration-owner.ts)
- [packages/daemon-contracts/src/daemon-registration.ts](packages/daemon-contracts/src/daemon-registration.ts)
- [packages/daemon-contracts/src/daemon-resolution-quiesce.test.ts](packages/daemon-contracts/src/daemon-resolution-quiesce.test.ts)
- [packages/daemon-contracts/src/daemon-resolution.ts](packages/daemon-contracts/src/daemon-resolution.ts)
- [packages/daemon-contracts/src/daemon-stop.ts](packages/daemon-contracts/src/daemon-stop.ts)
- [packages/daemon/package.json](packages/daemon/package.json)
- [packages/daemon/src/core/__tests__/session-store-lifetime.test.ts](packages/daemon/src/core/__tests__/session-store-lifetime.test.ts)
- [packages/daemon/src/server/__tests__/request-router-screenshot.test.ts](packages/daemon/src/server/__tests__/request-router-screenshot.test.ts)
- [packages/daemon/src/server/http/daemon-runtime-quiesce.test.ts](packages/daemon/src/server/http/daemon-runtime-quiesce.test.ts)
- [packages/daemon/src/server/http/daemon-runtime.ts](packages/daemon/src/server/http/daemon-runtime.ts)
- [packages/daemon/src/sessions/server/daemon-idle-reap.test.ts](packages/daemon/src/sessions/server/daemon-idle-reap.test.ts)
- [packages/daemon/src/sessions/server/daemon-idle-reap.ts](packages/daemon/src/sessions/server/daemon-idle-reap.ts)
- [src/__tests__/daemon-registration-embedded-owner.test.ts](src/__tests__/daemon-registration-embedded-owner.test.ts)
- [src/cli/commands/__tests__/daemon.test.ts](src/cli/commands/__tests__/daemon.test.ts)
- [src/cli/commands/daemon.ts](src/cli/commands/daemon.ts)
- [src/commands/capture/runtime/screenshot.test.ts](src/commands/capture/runtime/screenshot.test.ts)
- [src/daemon-client/__tests__/daemon-client-embedded-lifecycle.test.ts](src/daemon-client/__tests__/daemon-client-embedded-lifecycle.test.ts)
- [src/daemon-client/__tests__/daemon-client-metadata.test.ts](src/daemon-client/__tests__/daemon-client-metadata.test.ts)
- [src/daemon-client/daemon-client-metadata.ts](src/daemon-client/daemon-client-metadata.ts)
- [test/integration/provider-scenarios/harness-proxy.ts](test/integration/provider-scenarios/harness-proxy.ts)
- [test/integration/provider-scenarios/harness-rpc.ts](test/integration/provider-scenarios/harness-rpc.ts)
- [test/integration/provider-scenarios/harness.ts](test/integration/provider-scenarios/harness.ts)

</details>



The `agent-device` daemon is a background process that acts as the central orchestrator for device automation. It manages the lifecycle of device sessions, routes commands to platform-specific providers, and provides a unified HTTP and JSON-RPC interface for clients (CLI, SDK, or MCP) [packages/daemon/package.json:6]().

## System Overview

The daemon is designed around a request-response pipeline that transforms high-level intent into platform-specific actions. It maintains persistent state for active sessions, allowing it to keep devices booted, apps running, and performance monitors active across multiple independent client requests [packages/daemon/src/server/http/daemon-runtime.ts:10-31]().

### Core Responsibilities
- **HTTP/RPC Server & Transport**: Exposes endpoints and manages the `daemon.json` and `daemon.lock` lifecycle via registration owners [packages/daemon-contracts/src/daemon-registration-owner.ts:78-151]().
- **Session Management**: Tracks `SessionState` via `SessionStore` across lifecycle transitions [packages/daemon/src/server/http/daemon-runtime.ts:10-10](), [packages/daemon/src/sessions/server/daemon-idle-reap.ts:84-93]().
- **Request Routing**: Dispatches requests through handler chains and execution scopes [packages/daemon/src/server/http/daemon-runtime.ts:33-37]().
- **Lease Registry**: Manages exclusive access and cleanup for physical or virtual hardware resources [packages/daemon/src/server/http/daemon-runtime.ts:31-31]().

### Code-to-Entity Mapping
The following diagram illustrates how high-level architectural components map to specific code entities within the daemon.

**Daemon Component Mapping**
```mermaid
graph TD
    subgraph "Transport Layer"
        HTTP["startDaemonRuntime"]
        Metadata["tryAcquireDaemonRegistration"]
    end

    subgraph "Orchestration Layer"
        Router["createRequestHandler"]
        Store["SessionStore"]
        Lease["LeaseRegistry"]
    end

    subgraph "Lifecycle Layer"
        Idle["createDaemonIdleReap"]
        Reap["hasReapBlockingOpenSessions"]
    end

    HTTP --> Metadata
    Metadata --> Router
    Router --> Store
    Router --> Lease
    Store --> Idle
    Idle --> Reap
```
**Sources:** [packages/daemon/src/server/http/daemon-runtime.ts:10-61](), [packages/daemon-contracts/src/daemon-registration-owner.ts:78-91](), [packages/daemon/src/sessions/server/daemon-idle-reap.ts:68-93]()

---

## 3.1 Daemon HTTP Server and Client Transport
The daemon communicates via HTTP endpoints, handling startup registration through `tryAcquireDaemonRegistration` [packages/daemon-contracts/src/daemon-registration-owner.ts:78-91]() and maintaining state synchronization via `daemon.json` and `daemon.lock` files. Idle reaps and resource cleanup are managed by controllers such as `createDaemonIdleReap` [packages/daemon/src/sessions/server/daemon-idle-reap.ts:106-124]().

For details, see [Daemon HTTP Server and Client Transport](#3.1).

**Sources:** [packages/daemon-contracts/src/daemon-registration-owner.ts:78-151](), [packages/daemon/src/sessions/server/daemon-idle-reap.ts:106-124]()

---

## 3.2 Request Router and Handler Chain
Incoming requests are dispatched through `createRequestHandler` [packages/daemon/src/server/http/daemon-runtime.ts:33-37](), which coordinates diagnostic scopes [packages/daemon/src/server/http/daemon-runtime.ts:60-60](), execution locking, and handler chains to enrich responses and manage wire compatibility.

For details, see [Request Router and Handler Chain](#3.2).

**Sources:** [packages/daemon/src/server/http/daemon-runtime.ts:33-37](), [packages/daemon/src/server/http/daemon-runtime.ts:60-60]()

---

## 3.3 Command Descriptor Registry
The command registry serves as the single source of truth for command declarations, parameter validation, batch policies, and timeout configurations used across the CLI, MCP server, and TypeScript client SDK [packages/daemon/package.json:11]().

For details, see [Command Descriptor Registry](#3.3).

**Sources:** [packages/daemon/package.json:7-25]()

---

## 3.4 Session Management and State
The `SessionStore` tracks active sessions, their lifecycles (open, close, boot, shutdown), device selections, and runtime hints [packages/daemon/src/server/http/daemon-runtime.ts:10-10](), [packages/daemon/src/sessions/server/daemon-idle-reap.ts:68-93](). Idle detection logic prevents inactive sessions from leaking background resources [packages/daemon/src/sessions/server/daemon-idle-reap.ts:84-93]().

For details, see [Session Management and State](#3.4).

**Sources:** [packages/daemon/src/server/http/daemon-runtime.ts:10-10](), [packages/daemon/src/sessions/server/daemon-idle-reap.ts:68-93]()

---

## 3.5 Selectors, Find, and Snapshot Capture
The selector system parses and resolves UI element queries, powering the find pipeline and `captureSnapshot` routines with freshness evaluation, settling logic, and stabilization checks [packages/daemon/package.json:23]().

For details, see [Selectors, Find, and Snapshot Capture](#3.5).

**Sources:** [packages/daemon/package.json:23-23]()

---

## 3.6 Interaction Handlers and Gestures
Daemon-side interaction handling coordinates touch inputs, unified gesture plans, targeting, and reference frame calculations, ensuring interaction guarantees and accurate dispatch execution [packages/daemon/package.json:10]().

For details, see [Interaction Handlers and Gestures](#3.6).

**Sources:** [packages/daemon/package.json:10-25]()

---

## 3.7 Lease Registry and Device Leasing
The `LeaseRegistry` governs the lifecycle of device leases—including allocation, heartbeats, and release [packages/daemon/src/server/http/daemon-runtime.ts:31-31]()—providing multi-tenant isolation and support for remote proxy leasing.

For details, see [Lease Registry and Device Leasing](#3.7).

**Sources:** [packages/daemon/src/server/http/daemon-runtime.ts:31-31]()

---

## Execution Flow Diagram

The following diagram bridges the gap between the high-level request flow and the internal code entities that manage the daemon's lifecycle.

**Request Execution Flow**
```mermaid
sequenceDiagram
    participant C as Client
    participant R as tryAcquireDaemonRegistration
    participant D as startDaemonRuntime
    participant S as SessionStore
    participant I as createDaemonIdleReap

    C->>D: HTTP Request
    D->>R: Verify daemon.json / lock
    R-->>D: Registration Active
    D->>S: get(sessionId)
    S->>I: noteActivity()
    I-->>D: Reset Idle Timer
    D-->>C: DaemonResponse
```
**Sources:** [packages/daemon/src/server/http/daemon-runtime.ts:10-61](), [packages/daemon-contracts/src/daemon-registration-owner.ts:78-91](), [packages/daemon/src/sessions/server/daemon-idle-reap.ts:95-104]()

---

