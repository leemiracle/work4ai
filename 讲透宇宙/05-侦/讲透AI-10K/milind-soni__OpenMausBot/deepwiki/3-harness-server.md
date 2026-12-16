<!-- source: DeepWiki mcp.deepwiki.com · repo milind-soni/OpenMausBot · page 3 Harness Server · fetched 2026-11-19 -->

# Harness Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [server/config.test.ts](server/config.test.ts)
- [server/config.ts](server/config.ts)
- [server/index.test.ts](server/index.test.ts)
- [server/index.ts](server/index.ts)
- [server/store.test.ts](server/store.test.ts)
- [server/store.ts](server/store.ts)
- [shared/wire.ts](shared/wire.ts)
- [src/components/ChatView.controls.test.ts](src/components/ChatView.controls.test.ts)
- [src/components/ChatView.tsx](src/components/ChatView.tsx)
- [src/components/Composer.tsx](src/components/Composer.tsx)
- [src/components/GroupView.tsx](src/components/GroupView.tsx)
- [src/components/SettingsModal.tsx](src/components/SettingsModal.tsx)
- [src/components/Sidebar.tsx](src/components/Sidebar.tsx)
- [src/state/store.test.ts](src/state/store.test.ts)
- [src/state/store.tsx](src/state/store.tsx)
- [src/styles.css](src/styles.css)

</details>



The **Harness Server** (`server/index.ts`) acts as the central orchestrator for OpenMausBot [server/index.ts:1-3](). Clients hold no direct transport connections; instead, the React frontend (`src/state/store.tsx`) dispatches typed commands over HTTP and consumes a single Server-Sent Events (SSE) stream [server/index.ts:1-3](). All provider processes, automation runners, and persistence layers reside within this Node.js host.

### System Architecture

This diagram bridges natural language system roles to underlying code entities in the repository (`server/index.ts`, `server/store.ts`, `server/harness/bus.ts`, etc.).

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        Server["server/index.ts"]
        Registry["server/harness/registry.ts"]
        Bus["server/harness/bus.ts"]
        Store["server/store.ts"]
        Config["server/config.ts"]
        Routines["server/routines.ts"]
    end

    subgraph "DriverLayer"
        Claude["server/drivers/claude.ts"]
        Codex["server/drivers/codex.ts"]
        ACP["server/drivers/acp/core.ts"]
    end

    subgraph "NativeAndClient"
        Electron["electron/main.mjs"]
        Frontend["src/state/store.tsx"]
    end

    Server --> Registry
    Server --> Store
    Server --> Config
    Server --> Routines
    Registry --> Claude
    Registry --> Codex
    Registry --> ACP
    Bus --> Server
    Claude -- "RuntimeEvent" --> Bus
    ACP -- "RuntimeEvent" --> Bus
    Frontend -- "HTTP/SSE" --> Server
    Electron --> Server
```
Sources: [server/index.ts:1-10](), [server/store.ts:1-15](), [server/harness/bus.ts:1-10](), [server/harness/registry.ts:1-10](), [server/config.ts:1-10]()

---

### Core Subsystems & Orchestration

The harness server coordinates several specialized subsystems to manage persistence, provider communication, automation, data analytics, and security policies. Because this is a parent overview, refer to the individual child pages for deep technical details.

#### 1. HTTP API & SSE Event Stream
Exposes REST endpoints under `server/routes/` for control operations and fans out real-time updates through `/api/events` [server/index.ts:1-3](). Handles internal capability tokens and wire projections (`shared/wire.ts`) [server/index.ts:10-24]().
For details, see [HTTP API & SSE Event Stream](#3.1).
Sources: [server/index.ts:1-24]()

#### 2. State Persistence (Store & Message DB)
Manages bot and group records in `bots.json`/`groups.json`, SQLite-backed message logs (`message-db.ts`), workspace bindings, checkpoints, and resume cursors [server/store.ts:1-15]().
For details, see [State Persistence (Store & Message DB)](#3.2).
Sources: [server/store.ts:1-15]()

#### 3. Configuration & Secrets Management
Parses and validates configuration via `server/config.ts`, handling schema migrations, credential narrowing, feature flags, and UI integration settings [server/config.ts:1-10]().
For details, see [Configuration & Secrets Management](#3.3).
Sources: [server/config.ts:1-10]()

#### 4. EventBus, ProviderRegistry & Redaction
Implements fan-in logging via `server/harness/bus.ts`, dynamic provider loading via `registry.ts`, secret scrubbing via `redact.ts`, and process supervision via `procs.ts` [server/harness/bus.ts:1-10]().
For details, see [EventBus, ProviderRegistry & Redaction](#3.4).
Sources: [server/harness/bus.ts:1-10]()

#### 5. Multi-Agent Groups & Room Orchestration
Orchestrates shared team rooms (`GroupRecord`), turn selection, chief-of-staff system prompts, and task coordination views [server/store.ts:40-52]().
For details, see [Multi-Agent Groups & Room Orchestration](#3.5).
Sources: [server/store.ts:40-52]()

#### 6. Routines, Webhooks & Automation
Manages scheduled routines via `server/routines.ts`, routine checks/recovery, webhook ingress handling, and incident notifications [server/index.ts:150-160]().
For details, see [Routines, Webhooks & Automation](#3.6).
Sources: [server/index.ts:150-160]()

#### 7. Turn Lifecycle: Steering, Queues & Delta Context
Coordinates turn execution via `steer-queue.ts` and `channel-queue.ts`, task timelines, resume recovery, and unseen-message injection via delta context [server/index.ts:160-170]().
For details, see [Turn Lifecycle: Steering, Queues & Delta Context](#3.7).
Sources: [server/index.ts:160-170]()

#### 8. Approvals, Auto-Approve & Tool Policy
Evaluates automated permission policies (`server/auto-approve.ts`), approval modes (`shared/approval-mode.ts`), and agent tool boundaries [server/index.ts:30-40]().
For details, see [Approvals, Auto-Approve & Tool Policy](#3.8).
Sources: [server/index.ts:30-40]()

#### 9. Skills, Team Manifests & Backups
Manages skill authoring (`server/skills.ts`), team libraries, package exports, backups, and bot import/export flows [server/index.ts:1-10]().
For details, see [Skills, Team Manifests & Backups](#3.9).
Sources: [server/index.ts:1-10]()

#### 10. Data Engine, Dashboards & Decider
Provides a DuckDB-backed engine under `server/data/`, chart-compilation with Vega-Lite validation, rpc/routes/tools, frontend dashboards under `src/components/data`, decider routing, and sentinel scanning [server/config.ts:26-27]().
For details, see [Data Engine, Dashboards & Decider](#3.10).
Sources: [server/config.ts:26-27]()

---

### Event Lifecycle: From Driver to UI

This second bridge diagram connects natural language operations (event dispatching and request/response cycles) directly to code entities (`server/drivers/claude.ts`, `server/harness/bus.ts`, `server/store.ts`, `server/index.ts`, `src/state/store.tsx`).

```mermaid
sequenceDiagram
    participant ClaudeDriver as "server/drivers/claude.ts"
    participant EventBus as "server/harness/bus.ts"
    participant Store as "server/store.ts"
    participant HarnessServer as "server/index.ts"
    participant ReactFrontend as "src/state/store.tsx"

    ClaudeDriver->>EventBus: "publish(RuntimeEvent)"
    EventBus->>HarnessServer: "subscriptionCallback()"
    HarnessServer->>Store: "appendMessage()"
    Store-->>HarnessServer: "WireMessage"
    HarnessServer->>ReactFrontend: "SSE /api/events fan-out"
    
    Note over ClaudeDriver,ReactFrontend: "User Interaction Flow"
    ReactFrontend->>HarnessServer: "POST /api/bots/:id/respond"
    HarnessServer->>ClaudeDriver: "respondToRequest()"
```
Sources: [server/index.ts:1-10](), [server/harness/bus.ts:1-10](), [server/store.ts:1-15](), [src/state/store.tsx:1-20]()

---

### Driver and Provider Entity Reference

| Code Entity | Responsibility | Implementation Source |
| :--- | :--- | :--- |
| `ProviderDriver` | Driver factory and configuration binding | `server/harness/registry.ts` |
| `ProviderInstance` | Configured target agent instance | `server/config.ts` |
| `ProviderAdapter` | Active runtime channel session handle | `server/contracts.ts` |
| `RuntimeEvent` | Normalized event stream payload | `server/contracts.ts` |
| `Store` | Durable local-first filesystem database | `server/store.ts` |

Sources: [server/harness/registry.ts:1-10](), [server/config.ts:1-10](), [server/contracts.ts:1-50](), [server/store.ts:1-15]()

---

