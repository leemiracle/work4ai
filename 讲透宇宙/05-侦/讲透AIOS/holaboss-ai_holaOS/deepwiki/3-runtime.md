<!-- source: DeepWiki mcp.deepwiki.com · repo holaboss-ai/holaOS · page 3 Runtime · fetched 2026-11-16 -->

# Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/api-server/src/app.test.ts](runtime/api-server/src/app.test.ts)
- [runtime/api-server/src/app.ts](runtime/api-server/src/app.ts)
- [runtime/api-server/src/index.ts](runtime/api-server/src/index.ts)
- [runtime/api-server/src/runtime-sentry.ts](runtime/api-server/src/runtime-sentry.ts)
- [runtime/api-server/tsup.config.ts](runtime/api-server/tsup.config.ts)
- [runtime/harness-host/package.json](runtime/harness-host/package.json)
- [runtime/harness-host/src/index.test.ts](runtime/harness-host/src/index.test.ts)
- [runtime/harness-host/src/index.ts](runtime/harness-host/src/index.ts)
- [runtime/state-store/src/store.test.ts](runtime/state-store/src/store.test.ts)
- [runtime/state-store/src/store.ts](runtime/state-store/src/store.ts)

</details>



The **holaOS Runtime** is a portable, headless execution engine responsible for managing workspaces, orchestrating agent runs, and maintaining the system's state. It is designed to be environment-agnostic, allowing it to run embedded within the [Desktop Application](#2) via Electron or as a standalone service in a server environment.

The runtime is composed of three primary sub-packages:
1.  **`api-server`**: A Fastify-based HTTP interface for external control and worker orchestration [runtime/api-server/src/app.ts:10-185]().
2.  **`state-store`**: A persistence layer backed by SQLite [runtime/state-store/src/store.ts:1-22]().
3.  **`harness-host`**: The execution boundary where agent logic actually runs, wrapping core agent libraries like `@mariozechner/pi-coding-agent` [runtime/harness-host/package.json:23-28]().

### System Architecture & Code Mapping

The following diagram illustrates how high-level runtime concepts map to specific classes and files within the codebase.

**Runtime Entity Map**
```mermaid
graph TD
    subgraph "API Space [runtime/api-server]"
        [FastifyInstance] --> [RuntimeQueueWorker]
        [FastifyInstance] --> [RuntimeAppLifecycleExecutor]
        [FastifyInstance] --> [NativeRunnerExecutor]
        [FastifyInstance] --> [RuntimeCronWorker]
    end

    subgraph "Persistence [runtime/state-store]"
        [RuntimeStateStore] --> ["runtime.db (SQLite)"]
        [RuntimeStateStore] --> ["host-state.db (SQLite)"]
        [RuntimeStateStore] --> ["control-plane.db (SQLite)"]
    end

    subgraph "Execution [runtime/harness-host]"
        [NativeRunnerExecutor] -- "spawns" --> [ts-runner.ts]
        [ts-runner.ts] -- "executes" --> [holaboss-harness-host]
        [holaboss-harness-host] -- "runs" --> ["pi-coding-agent"]
    end

    [FastifyInstance] -- "reads/writes" --> [RuntimeStateStore]
    [RuntimeQueueWorker] -- "triggers" --> [NativeRunnerExecutor]

    style [FastifyInstance] stroke-dasharray: 5 5
```
Sources: [runtime/api-server/src/app.ts:10-185](), [runtime/api-server/src/runner-worker.ts:188-191](), [runtime/state-store/src/store.ts:15-22](), [runtime/harness-host/src/index.ts:68-97]()

---

### Core Subsystems

#### 3.1 Runtime API Server
The `api-server` is the entry point for all runtime operations. It uses **Fastify** to expose REST endpoints for workspace management, session control, and application lifecycle. It initializes background workers such as `RuntimeQueueWorker`, `RuntimeCronWorker`, and `RuntimeEvolveWorker` to handle asynchronous logic [runtime/api-server/src/app.ts:42-77]().
*   **Key File**: [runtime/api-server/src/app.ts:10-185]()
*   **For details, see [Runtime API Server](#3.1)**

#### 3.2 State Store
The `state-store` provides a unified interface for interacting with SQLite databases. It manages `host-state.db` (for global settings), `control-plane.db` (for user profiles and catalog), and workspace-specific `runtime.db` files (located in `.holaboss/state/`) [runtime/state-store/src/store.ts:15-22](). It handles schema migrations via `MigrationRunner` [runtime/state-store/src/store.ts:9-13]().
*   **Key Class**: `RuntimeStateStore` in [runtime/state-store/src/store.ts:37-40]()
*   **For details, see [State Store](#3.2)**

#### 3.3 Agent Execution & Run Compilation
When an agent "run" is triggered, the runtime compiles a **Workspace Runtime Plan**. This involves resolving environment variables, staging Model Context Protocol (MCP) servers, and preparing the harness environment for execution using the `NativeRunnerExecutor` [runtime/api-server/src/runner-worker.ts:188-191]().
*   **Key File**: [runtime/api-server/src/ts-runner.ts:1-21]()
*   **For details, see [Agent Execution & Run Compilation](#3.3)**

#### 3.4 Memory, Continuity & Evolve
holaOS implements a multi-layer memory model. The `RuntimeEvolveWorker` proactively processes session history to promote relevant information into durable memory, ensuring continuity across agent sessions [runtime/api-server/src/app.ts:49-51]().
*   **Key Class**: `RuntimeEvolveWorker` in [runtime/api-server/src/evolve-worker.ts:1-10]()
*   **For details, see [Memory, Continuity & Evolve](#3.4)**

#### 3.5 App Lifecycle & MCP Integration
Workspaces can host local applications defined in `app.runtime.yaml`. The `RuntimeAppLifecycleExecutor` manages the setup, health-checking, and execution of these apps [runtime/api-server/src/app-lifecycle-worker.ts:97-99](), including the orchestration of MCP hosts to expose app tools [runtime/api-server/src/workspace-mcp-host.ts:1-20]().
*   **Key File**: [runtime/api-server/src/app-lifecycle-worker.ts:93-99]()
*   **For details, see [App Lifecycle & MCP Integration](#3.5)**

---

### Deployment Modes

The runtime is designed to be portable and can be launched in different modes depending on the environment.

| Mode | Port (Default) | Context |
| :--- | :--- | :--- |
| **Embedded** | `3060` (or dynamic) | Launched by Electron; `HOLABOSS_EMBEDDED_RUNTIME` is set to `1` [runtime/api-server/src/index.ts:54-55](). |
| **Standalone** | `3060` | Launched via `node dist/index.mjs` or binary [runtime/api-server/src/index.ts:93-105](). |

Sources: [runtime/api-server/src/index.ts:52-59](), [runtime/api-server/src/index.ts:92-105]()

### Execution Flow

The following diagram bridges the gap between a user request and the code entities that execute it.

**Run Execution Lifecycle**
```mermaid
sequenceDiagram
    participant API as "app.ts (Fastify)"
    participant QW as "RuntimeQueueWorker"
    participant RE as "NativeRunnerExecutor"
    participant TS as "ts-runner.ts"
    participant HH as "harness-host"

    Note over API: POST /api/v1/workspaces/:id/sessions/:id/runs
    API->>QW: push(input_id)
    QW->>RE: execute(run_id)
    Note over RE: Compiles Workspace Plan
    RE->>TS: spawnChildProcess(ts-runner.mjs)
    TS->>HH: runHarnessHostCli(command)
    HH-->>TS: stream(RunnerEvent)
    TS-->>RE: stream(RunnerEvent)
    RE-->>API: WebSocket/SSE Stream
```
Sources: [runtime/api-server/src/app.ts:187-191](), [runtime/api-server/src/runner-worker.ts:188-191](), [runtime/harness-host/src/index.ts:68-97]()

---
**Sources:**
- [runtime/api-server/src/app.ts:10-211]()
- [runtime/api-server/src/index.ts:52-105]()
- [runtime/api-server/src/runner-worker.ts:188-191]()
- [runtime/state-store/src/store.ts:1-125]()
- [runtime/harness-host/src/index.ts:68-97]()
- [runtime/harness-host/package.json:23-28]()

---

