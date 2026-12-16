# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [packages/gatekeeper-email/README.md](packages/gatekeeper-email/README.md)
- [packages/gatekeeper-email/package.json](packages/gatekeeper-email/package.json)
- [packages/gatekeeper-email/worker-configuration.d.ts](packages/gatekeeper-email/worker-configuration.d.ts)
- [packages/gatekeeper-email/wrangler.jsonc](packages/gatekeeper-email/wrangler.jsonc)
- [packages/gatekeeper-github/package.json](packages/gatekeeper-github/package.json)
- [packages/gatekeeper-github/worker-configuration.d.ts](packages/gatekeeper-github/worker-configuration.d.ts)
- [packages/gatekeeper-github/wrangler.jsonc](packages/gatekeeper-github/wrangler.jsonc)
- [packages/gatekeeper-google/cloudflare.config.ts](packages/gatekeeper-google/cloudflare.config.ts)
- [packages/gatekeeper-google/package.json](packages/gatekeeper-google/package.json)
- [packages/gatekeeper-google/worker-configuration.d.ts](packages/gatekeeper-google/worker-configuration.d.ts)
- [packages/gatekeeper-google/wrangler.jsonc](packages/gatekeeper-google/wrangler.jsonc)
- [packages/typed-storage/package.json](packages/typed-storage/package.json)
- [packages/workshop-backend/package.json](packages/workshop-backend/package.json)
- [packages/workshop-backend/src/agent.ts](packages/workshop-backend/src/agent.ts)
- [packages/workshop-backend/src/analytics.ts](packages/workshop-backend/src/analytics.ts)
- [packages/workshop-backend/src/overseer.ts](packages/workshop-backend/src/overseer.ts)
- [packages/workshop-backend/src/server.ts](packages/workshop-backend/src/server.ts)
- [packages/workshop-backend/src/user.ts](packages/workshop-backend/src/user.ts)
- [packages/workshop-backend/worker-configuration.d.ts](packages/workshop-backend/worker-configuration.d.ts)
- [packages/workshop-backend/wrangler.jsonc](packages/workshop-backend/wrangler.jsonc)
- [packages/workshop-frontend/package.json](packages/workshop-frontend/package.json)
- [packages/workshop-frontend/src/ChatInterface.tsx](packages/workshop-frontend/src/ChatInterface.tsx)
- [packages/workshop-frontend/src/Connections.tsx](packages/workshop-frontend/src/Connections.tsx)
- [packages/workshop-frontend/src/GadgetEditor.tsx](packages/workshop-frontend/src/GadgetEditor.tsx)
- [packages/workshop-shared/package.json](packages/workshop-shared/package.json)
- [packages/workshop-shared/src/api.ts](packages/workshop-shared/src/api.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [scripts/release/testdata/golden-manifest.json](scripts/release/testdata/golden-manifest.json)
- [wrangler.jsonc](wrangler.jsonc)

</details>



Cloudflare OS (also referred to as the **Gadgets Workshop**) is an AI-native productivity environment designed to manage AI workloads, sandboxed user applications ("gadgets"), and secure capability integrations ("gatekeepers") [README.md:1-18](). Originally developed for internal use at Cloudflare, it provides a platform where users prompt AI agents to build and modify small, private applications while maintaining a strict security boundary [README.md:1-18]().

## Core Concepts

The system is structured around three primary pillars that isolate compute tasks and external interactions:

| Concept | Description | Code Entity / Package |
| :--- | :--- | :--- |
| **Gadgets** | Private, sandboxed application instances (e.g., slide decks, whiteboards, dashboards) where every user runs their own copy modifiable by AI [README.md:52-63]() | `packages/workshop-frontend` |
| **Gatekeepers** | A capability-based security layer managing access to external services with OAuth, resource scoping, and approval queues [README.md:64-79]() | `packages/gatekeeper-*` |
| **The Kernel** | The privileged backend supervisor that orchestrates workspaces, manages persistence via Yjs, and drives the AI agent loop [README.md:64-79]() | `packages/workshop-backend` (`OverseerDurableObject`) |

Sources: [README.md:1-79](), [packages/workshop-backend/wrangler.jsonc:44-59]()

## OS-Inspired Architecture

Cloudflare OS adopts a three-tier architecture modeled after traditional operating systems to enforce isolation, process separation, and capability governance:

1.  **The Kernel (`workshop-backend`)**: Acts as the system supervisor. It manages user sessions (`UserDurableObject`), workspace state (`OverseerDurableObject`), and execution loops for AI agents [packages/workshop-backend/wrangler.jsonc:44-59]().
2.  **The User-Space Apps (Gadgets)**: Executed within sandboxed iframes on the frontend (`packages/workshop-frontend`), communicating with the kernel via a typed RPC interface [README.md:52-63]().
3.  **The Capability Drivers (Gatekeepers)**: Standalone Workers (e.g., `gatekeeper-google`) that wrap external service APIs, providing controlled Cap'n Web RPC endpoints and auditing side effects [README.md:64-79](), [packages/gatekeeper-google/wrangler.jsonc:13-34]().

### System Entity Mapping

The following diagram bridges high-level system components to concrete code entities and package directories across the monorepo.

**System Concept to Code Entity Map**
```mermaid
graph TD
  subgraph "FrontendSpace [packages/workshop-frontend]"
    UI["AppShell / GadgetUI"]
    RPC_CLIENT["Cap'n Web Client"]
  end

  subgraph "KernelSpace [packages/workshop-backend]"
    OVERSEER["OverseerDurableObject"]
    USER_DO["UserDurableObject"]
    AGENT["runAgent Loop"]
  end

  subgraph "CapabilitySpace [packages/gatekeeper-*]"
    GK_GOOGLE["GmailGatekeeperImpl"]
    GK_GITHUB["GitHub Gatekeeper Worker"]
    GK_CONTEXT["Context Library Worker"]
  end

  UI --> RPC_CLIENT
  RPC_CLIENT -- "WebSocket RPC" --> OVERSEER
  OVERSEER -- "Service Bindings" --> GK_GOOGLE
  OVERSEER -- "Service Bindings" --> GK_GITHUB
  AGENT -- "RPC Call" --> GK_CONTEXT
```
Sources: [README.md:1-18](), [packages/workshop-backend/wrangler.jsonc:44-59](), [packages/gatekeeper-google/wrangler.jsonc:13-34]()

## Package Relationships & Communication

The repository is organized as a pnpm monorepo linking core packages, shared type definitions, and gatekeeper extensions [README.md:1-25](), [package.json:1-26](). Communication between the frontend, kernel, and gatekeepers relies on **Cap'n Web**, an RPC protocol tailored for web and worker environments [README.md:68-71]().

**RPC Communication Model**
```mermaid
sequenceDiagram
    participant Browser as "workshop-frontend SPA"
    participant Worker as "workshop-backend Worker"
    participant DO as "OverseerDurableObject"
    participant GK as "GmailGatekeeperImpl"

    Browser->>Worker: WebSocket Connection
    Worker->>DO: Forward RPC via Cap'n Web
    DO->>GK: call capability method
    GK-->>DO: return data response
    DO-->>Browser: Update Gadget State UI
```
Sources: [README.md:64-79](), [packages/workshop-backend/wrangler.jsonc:44-59](), [packages/gatekeeper-google/wrangler.jsonc:13-34]()

## Further Reading

This overview establishes high-level architecture and concepts. For deep technical implementation details, refer to the following child pages:

*   **[Getting Started & Local Development](#1.1)** — Covers environment setup, monorepo layout, and running the stack locally via `pnpm run-local` and `run-dev-server.ts`.
*   **[Architecture Overview](#1.2)** — Details the three-tier OS architecture, Cap'n Web RPC mechanics, Durable Objects, and Router worker configuration.

---
Sources: [README.md:1-95](), [packages/workshop-backend/wrangler.jsonc:1-81](), [packages/gatekeeper-google/wrangler.jsonc:1-41](), [package.json:1-35]()

---

# Page: Getting Started & Local Development

# Getting Started & Local Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [AGENTS.md](AGENTS.md)
- [packages/gatekeeper-cloudflare/package.json](packages/gatekeeper-cloudflare/package.json)
- [packages/gatekeeper-context/package.json](packages/gatekeeper-context/package.json)
- [packages/gatekeeper-google/tsconfig.json](packages/gatekeeper-google/tsconfig.json)
- [packages/gatekeeper-scheduler/package.json](packages/gatekeeper-scheduler/package.json)
- [packages/mcp-shared/package.json](packages/mcp-shared/package.json)
- [packages/typed-storage/vite.config.ts](packages/typed-storage/vite.config.ts)
- [packages/ui/package.json](packages/ui/package.json)
- [packages/workshop-backend/tsconfig.json](packages/workshop-backend/tsconfig.json)
- [packages/workshop-backend/vite.config.ts](packages/workshop-backend/vite.config.ts)
- [packages/workshop-evals/package.json](packages/workshop-evals/package.json)
- [packages/workshop-frontend/tsconfig.json](packages/workshop-frontend/tsconfig.json)
- [packages/workshop-frontend/vite.config.ts](packages/workshop-frontend/vite.config.ts)
- [packages/workshop-shared/tsconfig.json](packages/workshop-shared/tsconfig.json)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/env-passthrough.test.ts](scripts/env-passthrough.test.ts)
- [scripts/kill-process-tree.test.ts](scripts/kill-process-tree.test.ts)
- [scripts/kill-process-tree.ts](scripts/kill-process-tree.ts)
- [scripts/package.json](scripts/package.json)
- [scripts/relay-termination.test.ts](scripts/relay-termination.test.ts)
- [scripts/relay-termination.ts](scripts/relay-termination.ts)
- [scripts/release/build-release.ts](scripts/release/build-release.ts)
- [scripts/run-dev-server.ts](scripts/run-dev-server.ts)
- [scripts/run-local.ts](scripts/run-local.ts)
- [scripts/vitest-task-vite-config.ts](scripts/vitest-task-vite-config.ts)
- [scripts/vitest-task.test.ts](scripts/vitest-task.test.ts)
- [scripts/vp/concurrency.test.ts](scripts/vp/concurrency.test.ts)
- [scripts/vp/concurrency.ts](scripts/vp/concurrency.ts)
- [scripts/vp/run.ts](scripts/vp/run.ts)
- [scripts/with-timeout.ts](scripts/with-timeout.ts)

</details>



This page describes the development environment for Cloudflare OS, the monorepo structure, environment variable handling, local stack orchestration using `scripts/run-dev-server.ts`, the Vite+ (`vp`) task runner, and Wrangler configurations.

---

## Development Environment Setup & Monorepo Layout

Cloudflare OS is structured as a monorepo managed via `pnpm` workspace protocols [pnpm-workspace.yaml:1-6](). Toolchain versions (including TypeScript, Vite+, Vitest, and Wrangler) are centrally declared under the catalog in `pnpm-workspace.yaml` [pnpm-workspace.yaml:7-43]().

### Monorepo Layout
The project divides its capabilities into isolated packages under `packages/` and tooling under `scripts/`:

| Package / Directory | Role / Technical Scope | Key Code Entities |
| :--- | :--- | :--- |
| `packages/workshop-backend` | The Kernel: worker application logic, routing, and state containers [AGENTS.md:35-35](). | `OverseerDurableObject`, `UserDurableObject` [packages/workshop-backend/vite.config.ts:1-94]() |
| `packages/workshop-frontend` | The Shell: client-side Single Page Application handling UI and WebSocket RPC [AGENTS.md:34-34](). | React components, TanStack Router entries [packages/workshop-frontend/vite.config.ts:1-102]() |
| `packages/workshop-shared` | Shared API contracts and Cap'n Web RPC interface definitions [AGENTS.md:36-36](). | `packages/workshop-shared/src/api.ts` [AGENTS.md:6-6]() |
| `packages/gatekeeper-*` | Capability workers handling external service integrations and OAuth [AGENTS.md:40-40](). | `GatekeeperVendor`, `GatekeeperUser` [AGENTS.md:60-60]() |
| `scripts/` | Task runner wrappers, release generation, process trees, and dev orchestration [pnpm-workspace.yaml:5](). | `run-dev-server.ts`, `kill-process-tree.ts`, `with-timeout.ts` [scripts/run-dev-server.ts:1-63](), [scripts/kill-process-tree.ts:1-50](), [scripts/with-timeout.ts:1-50]() |

Sources: [pnpm-workspace.yaml:1-43](), [AGENTS.md:34-44](), [packages/workshop-backend/vite.config.ts:1-94]()

---

## Environment Variables & Build-Time Pass-Through

The root `.dev.vars` file contains local secrets and configuration [scripts/run-dev-server.ts:46-48](). The dev server loader (`loadDevVars()`) parses key-value pairs and injects them into `process.env` prior to launching Workers [scripts/run-dev-server.ts:46-64]().

### Env-Passthrough Policy
Cached `vp` tasks execute in a clean environment where ambient variables are filtered out unless explicitly declared [scripts/env-passthrough.test.ts:7-10](). Build-time reads are governed by `scripts/env-passthrough.test.ts`, which categorizes environment reads into:
* **`forwarded`**: Declared in task `env` arrays, creating verifiable cache fingerprints [scripts/env-passthrough.test.ts:21-22]().
* **`uncached`**: Used by `cache: false` tasks (such as blueprint generators) that require full ambient access because they reference external directories [scripts/env-passthrough.test.ts:23-25]().
* **`watch`**: Used by watch-mode file lists outside cached compilation pipelines [scripts/env-passthrough.test.ts:26-30]().
* **`injected`**: Explicitly set by build scripts (e.g., `GATEKEEPER_APP_UNMINIFIED`, `NODE_ENV`) [scripts/env-passthrough.test.ts:31-33]().

Sources: [scripts/run-dev-server.ts:46-64](), [scripts/env-passthrough.test.ts:7-48]()

---

## Local Development Orchestration

Local execution relies on `scripts/run-dev-server.ts`, which automates gatekeeper discovery via `findGatekeepers()`, dynamic service binding generation, and process monitoring [scripts/run-dev-server.ts:99-114]().

### Orchestration Mechanics
1. **Gatekeeper Discovery**: `findGatekeepers()` scans `packages/` for directories starting with `gatekeeper-` containing a valid `wrangler.jsonc` [scripts/run-dev-server.ts:99-114]().
2. **Watchers & UI Build**: Spawns compilation watchers for gatekeeper UIs via `spawnDevWatcher()` [scripts/run-dev-server.ts:133-166]().
3. **Wrangler Execution**: Generates temporary configurations and spawns `wrangler dev` alongside gatekeeper worker processes [scripts/run-dev-server.ts:1-30]().
4. **Process Tree Control**: `scripts/kill-process-tree.ts` implements robust process tree termination (`killProcessTree` and `killProcessTreeEscalating`) to ensure wrappers (`pnpm exec`, `vp run`) do not leak orphaned worker sub-processes [scripts/kill-process-tree.ts:1-50]().
5. **Timeouts**: `scripts/with-timeout.ts` applies idle and wall-clock watchdogs to prevent hung test runs [scripts/with-timeout.ts:1-50]().

Title: Local Development Architecture to Code Entities
```mermaid
graph TD
    subgraph "Natural Language: Dev Scripts"
        DEV_VARS[".dev.vars"]
        RUN_SERVER["scripts/run-dev-server.ts"]
        KILL_TREE["scripts/kill-process-tree.ts"]
    end

    subgraph "Code Entity Space: Workers & Processes"
        FIND_GK["findGatekeepers()"]
        SPAWN_W["wranglerChild: ChildProcess"]
        BACKEND["packages/workshop-backend"]
        GATEKEEPERS["packages/gatekeeper-*"]
    end

    DEV_VARS -->|"loadDevVars()"| RUN_SERVER
    RUN_SERVER -->|"findGatekeepers()"| FIND_GK
    FIND_GK -->|"wrangler.jsonc discovery"| GATEKEEPERS
    RUN_SERVER -->|"spawn()"| SPAWN_W
    SPAWN_W -->|"Service Binding"| BACKEND
    BACKEND -->|"RPC / fetch"| GATEKEEPERS
    KILL_TREE -->|"killProcessTreeEscalating()"| SPAWN_W
```
Sources: [scripts/run-dev-server.ts:46-166](), [scripts/kill-process-tree.ts:1-50](), [scripts/with-timeout.ts:1-50]()

---

## Task Runner (`vp`) and Build Pipelines

The monorepo uses Vite+ (`vp`) for task execution [pnpm-workspace.yaml:26](). Build tasks are structured in per-package `vite.config.ts` files using plain objects rather than complex registration wrappers [scripts/vitest-task-vite-config.ts:1-7]().

### Core Package Tasks (`packages/workshop-backend/vite.config.ts`)
* **`build:bundled-blueprints`**: Executes blueprint bundle compilation with `cache: false` [packages/workshop-backend/vite.config.ts:27-30]().
* **`build:integration-worker`**: Runs `capnweb-validate build --out .wrangler/validate` with workspace-wide input tracking exclusions to produce test worker bundles [packages/workshop-backend/vite.config.ts:56-66]().
* **`test`**: Invokes Vitest configurations under workerd pools via `@cloudflare/vitest-plugin` and shared task helpers [packages/workshop-backend/vite.config.ts:83-91](), [scripts/vitest-task-vite-config.ts:1-40]().

Title: Task Runner Architecture to Code Entities
```mermaid
graph LR
    subgraph "Natural Language: Task Pipeline"
        VP_RUN["vp run build:integration-worker"]
        VITEST_TASK["vitestTask() runner"]
    end

    subgraph "Code Entity Space: vite.config.ts Tasks"
        BUILD_BP["'build:bundled-blueprints'"]
        BUILD_INT["'build:integration-worker'"]
        TEST_TASK["'test' task definition"]
    end

    subgraph "Generated Artifacts & Engines"
        GEN_BP["src/generated/bundled-blueprints.ts"]
        VALIDATE_DIR[".wrangler/validate/**"]
        WORKERD["cloudflareTest() workerd pool"]
    end

    VP_RUN -->|"dependsOn"| BUILD_INT
    BUILD_INT -->|"invokes"| BUILD_BP
    BUILD_BP -->|"writes"| GEN_BP
    BUILD_INT -->|"writes"| VALIDATE_DIR
    VP_RUN -->|"vitestTask()"| TEST_TASK
    TEST_TASK -->|"spawns"| WORKERD
```
Sources: [packages/workshop-backend/vite.config.ts:10-94](), [scripts/vitest-task-vite-config.ts:1-40]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/gatekeeper-email/README.md](packages/gatekeeper-email/README.md)
- [packages/gatekeeper-email/src/email.ts](packages/gatekeeper-email/src/email.ts)
- [packages/gatekeeper-email/wrangler.jsonc](packages/gatekeeper-email/wrangler.jsonc)
- [packages/gatekeeper-github/src/github.ts](packages/gatekeeper-github/src/github.ts)
- [packages/gatekeeper-github/wrangler.jsonc](packages/gatekeeper-github/wrangler.jsonc)
- [packages/gatekeeper-google/cloudflare.config.ts](packages/gatekeeper-google/cloudflare.config.ts)
- [packages/gatekeeper-google/src/google.ts](packages/gatekeeper-google/src/google.ts)
- [packages/gatekeeper-google/wrangler.jsonc](packages/gatekeeper-google/wrangler.jsonc)
- [packages/workshop-backend/src/agent.ts](packages/workshop-backend/src/agent.ts)
- [packages/workshop-backend/src/analytics.ts](packages/workshop-backend/src/analytics.ts)
- [packages/workshop-backend/src/overseer.ts](packages/workshop-backend/src/overseer.ts)
- [packages/workshop-backend/src/server.ts](packages/workshop-backend/src/server.ts)
- [packages/workshop-backend/src/user.ts](packages/workshop-backend/src/user.ts)
- [packages/workshop-backend/wrangler.jsonc](packages/workshop-backend/wrangler.jsonc)
- [packages/workshop-frontend/src/ChatInterface.tsx](packages/workshop-frontend/src/ChatInterface.tsx)
- [packages/workshop-frontend/src/Connections.tsx](packages/workshop-frontend/src/Connections.tsx)
- [packages/workshop-frontend/src/GadgetEditor.tsx](packages/workshop-frontend/src/GadgetEditor.tsx)
- [packages/workshop-shared/src/api.ts](packages/workshop-shared/src/api.ts)
- [packages/workshop-shared/src/gatekeeper.ts](packages/workshop-shared/src/gatekeeper.ts)
- [scripts/release/testdata/golden-manifest.json](scripts/release/testdata/golden-manifest.json)
- [wrangler.jsonc](wrangler.jsonc)

</details>



This page provides a deep technical exploration of the Cloudflare OS (Gadgets Workshop) three-tier architecture, covering its core control plane (Kernel), sandboxed application runtimes (Gadgets), capability-driven integrations (Gatekeepers), communication mechanisms (Cap'n Web RPC), stateful Durable Objects, and the Router worker.

Sources: [packages/workshop-shared/src/api.ts:1-26](), [packages/workshop-backend/src/server.ts:1-35]()

## Three-Tier Architecture

The architecture enforces a strict separation of concerns and trust boundaries between the core control plane, user application runtimes, and external capability providers.

### Diagram: Three-Tier System Component Mapping
```mermaid
graph TD
subgraph "Tier1:Kernel"
Router["server.ts:Router"]
OverseerDO["overseer.ts:OverseerDurableObject"]
UserDO["user.ts:UserDurableObject"]
end

subgraph "Tier2:Gadgets"
GadgetClient["api.ts:GadgetClient"]
BlueprintEngine["blueprint-archive.ts:Blueprint"]
end

subgraph "Tier3:Gatekeepers"
GoogleGK["google.ts:GatekeeperVendor"]
SchedulerGK["gatekeeper-scheduler"]
McpGK["gatekeeper-mcp"]
end

Router -- "RPC Stub" --> OverseerDO
Router -- "RPC Stub" --> UserDO
OverseerDO -- "Service Binding RPC" --> GoogleGK
OverseerDO -- "Service Binding RPC" --> SchedulerGK
GadgetClient -.-> |"postMessage RPC"| OverseerDO
```
Sources: [packages/workshop-backend/src/server.ts:75-92](), [packages/workshop-backend/src/overseer.ts:1-15](), [packages/workshop-shared/src/api.ts:21-25]()

### 1. The Kernel (`workshop-backend`)
The Kernel is the trusted core responsible for user identity, workspace isolation, storage coordination, and agent execution. It executes entirely within Cloudflare Workers and Durable Objects:
*   **Router Worker (`server.ts`)**: Acts as the HTTP and WebSocket entry point, validating requests and instantiating appropriate RPC targets (`PublicApiImpl`, `AuthenticatedApiImpl`) [packages/workshop-backend/src/server.ts:1-94]().
*   **Overseer (`OverseerDurableObject`)**: Manages individual collaborative workspaces, hosting filesystem state, chat timelines, and code history [packages/workshop-backend/src/overseer.ts:1-15]().
*   **User Manager (`UserDurableObject`)**: Manages user profiles, credentials, connected account integrations, and gadget indices [packages/workshop-backend/src/user.ts:1-55]().

Sources: [packages/workshop-backend/src/server.ts:1-94](), [packages/workshop-backend/src/overseer.ts:1-15](), [packages/workshop-backend/src/user.ts:1-55]()

### 2. Gadgets (Sandboxed Apps)
Gadgets represent single-purpose, personal productivity applications (e.g., slide decks, documents, dashboards).
*   **Client-Side Sandboxing**: Gadgets run inside a restricted browser `<iframe>` with zero direct network privileges, communicating exclusively via structured `postMessage` RPC channels linked to the parent frame [packages/workshop-shared/src/api.ts:21-25]().
*   **Server-Side Isolation**: Each gadget instance maintains dedicated state within an `OverseerDurableObject` workspace, ensuring complete tenant isolation [README.md:54-60]().
*   **Blueprints**: Reusable code templates packaged as `.gadget` archives stored in R2 and cataloged in KV [packages/workshop-backend/wrangler.jsonc:29-44]().

Sources: [packages/workshop-shared/src/api.ts:21-25](), [README.md:54-60](), [packages/workshop-backend/wrangler.jsonc:29-44]()

### 3. Gatekeepers (Capability Drivers)
Gatekeepers are specialized service workers acting as security boundaries between the Workshop and external APIs (such as Google Workspace, GitHub, or Slack).
*   **Capability Security**: Instead of exposing raw API secrets, Gatekeepers issue scoped capability stubs (`GatekeeperUser`, `GatekeeperVendor`) to gadgets and agents [README.md:64-72](), [packages/workshop-shared/src/gatekeeper.ts:1-17]().
*   **Human-in-the-Loop Simulation**: Write operations with side effects are queued for asynchronous user review while the Gatekeeper simulates successful execution locally, unblocking the AI agent loop without sacrificing safety [README.md:73-80]().

Sources: [README.md:64-80](), [packages/workshop-shared/src/gatekeeper.ts:1-17]()

---

## Communication Model: Cap'n Web RPC

The entire system relies on **Cap'n Web**, an RPC library that maps natural TypeScript/JavaScript interfaces across network boundaries over persistent WebSocket connections [packages/workshop-shared/src/api.ts:14-20]().

### Diagram: System RPC Topology & Code Entity Mapping
```mermaid
graph TD
subgraph "Frontend Client"
SPA["ChatInterface.tsx:ChatInterface"]
Frame["GadgetEditor.tsx:GadgetUI"]
end

subgraph "Router Entrypoint"
Server["server.ts:fetch"]
PubAPI["api.ts:PublicApi"]
AuthAPI["server.ts:AuthenticatedApiImpl"]
end

subgraph "Kernel Durable Objects"
ODV["overseer.ts:OverseerDurableObject"]
UDV["user.ts:UserDurableObject"]
end

subgraph "Gatekeeper Workers"
GK["google.ts:GatekeeperVendor"]
end

SPA -- "WebSocket RPC" --> Server
Server --> PubAPI
Server --> AuthAPI
AuthAPI -- "DO Stub Get" --> ODV
AuthAPI -- "DO Stub Get" --> UDV
ODV -- "Service Binding RPC" --> GK
Frame -.-> |"postMessage"| SPA
```
Sources: [packages/workshop-shared/src/api.ts:14-26](), [packages/workshop-backend/src/server.ts:1-110](), [packages/workshop-backend/src/overseer.ts:1-15]()

---

## Workspace Lifecycle & Agent Execution

The `OverseerDurableObject` coordinates workspace events, streaming modifications, and agent loops (`runAgent` in `agent.ts`) [packages/workshop-backend/src/agent.ts:11-20]().

### Diagram: Agent Tool Execution Flow
```mermaid
sequenceDiagram
participant User as "ChatInterface.tsx:ChatInterface"
participant Overseer as "overseer.ts:OverseerDurableObject"
participant Agent as "agent.ts:runAgent"
participant GK as "google.ts:GatekeeperVendor"

User->>Overseer: submitMessage(text)
Overseer->>Agent: runAgent() execution loop
Agent->>Overseer: tool_call: writeFile()
Overseer->>Overseer: Update Workspace Filesystem
Agent->>GK: tool_call: searchEmails()
GK-->>Agent: Observation (Simulated Result)
Agent->>Overseer: Final Assistant Response
Overseer-->>User: AiChatStreamEvent broadcast
```
Sources: [packages/workshop-backend/src/overseer.ts:1-15](), [packages/workshop-backend/src/agent.ts:1-20](), [packages/workshop-frontend/src/ChatInterface.tsx:70-85]()

---

## Storage & Persistence Layer

Persistent state is segmented across SQLite engines embedded in Durable Objects, KV namespaces, and R2 object storage.

| Storage Mechanism | Target Class / Binding | Purpose |
| :--- | :--- | :--- |
| **Durable Object (SQLite)** | `UserDurableObject` | User profiles, connected account keys, gadget directory metadata [packages/workshop-backend/src/user.ts:1-60]() |
| **Durable Object (SQLite)** | `OverseerDurableObject` | Workspace state, Yjs document updates, commit graphs, and chat history [packages/workshop-backend/src/overseer.ts:1-20]() |
| **KV Namespace** | `BLUEPRINTS` | Blueprint metadata and listing indices [packages/workshop-backend/wrangler.jsonc:29-38]() |
| **R2 Bucket** | `BLUEPRINT_CONTENT` | Compiled `.gadget` archive files containing application code and assets [packages/workshop-backend/wrangler.jsonc:39-44]() |

Sources: [packages/workshop-backend/wrangler.jsonc:29-44](), [packages/workshop-backend/src/user.ts:1-60](), [packages/workshop-backend/src/overseer.ts:1-20]()

---

## The Router Worker (`server.ts`)

The router acts as the front-end entry point for all API traffic destined for `workshop-backend`. It handles protocol upgrades, authentication validation, and dynamic routing to stateful Durable Objects [packages/workshop-backend/src/server.ts:1-94]().

*   **`PublicApiImpl`**: Manages unauthenticated endpoints such as `getServerConfig()`, `startGatekeeperLogin()`, and password/token authentication [packages/workshop-shared/src/api.ts:67-125]().
*   **`AuthenticatedApiImpl`**: Exposes authorized workspace management methods and returns stubs targeting specific `OverseerDurableObject` and `UserDurableObject` instances [packages/workshop-backend/src/server.ts:93-110]().
*   **Service Bindings**: Connects the router to registered Gatekeeper Workers, permitting direct zero-overhead RPC invocations from the kernel [packages/workshop-backend/wrangler.jsonc:45-49]().

Sources: [packages/workshop-backend/src/server.ts:1-110](), [packages/workshop-shared/src/api.ts:67-125](), [packages/workshop-backend/wrangler.jsonc:45-49]()

---

# Page: Backend Kernel

# Backend Kernel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/gatekeeper-email/README.md](packages/gatekeeper-email/README.md)
- [packages/gatekeeper-email/wrangler.jsonc](packages/gatekeeper-email/wrangler.jsonc)
- [packages/gatekeeper-github/wrangler.jsonc](packages/gatekeeper-github/wrangler.jsonc)
- [packages/gatekeeper-google/cloudflare.config.ts](packages/gatekeeper-google/cloudflare.config.ts)
- [packages/gatekeeper-google/wrangler.jsonc](packages/gatekeeper-google/wrangler.jsonc)
- [packages/workshop-backend/src/agent.ts](packages/workshop-backend/src/agent.ts)
- [packages/workshop-backend/src/analytics.ts](packages/workshop-backend/src/analytics.ts)
- [packages/workshop-backend/src/overseer.ts](packages/workshop-backend/src/overseer.ts)
- [packages/workshop-backend/src/server.ts](packages/workshop-backend/src/server.ts)
- [packages/workshop-backend/src/user.ts](packages/workshop-backend/src/user.ts)
- [packages/workshop-backend/wrangler.jsonc](packages/workshop-backend/wrangler.jsonc)
- [packages/workshop-frontend/src/ChatInterface.tsx](packages/workshop-frontend/src/ChatInterface.tsx)
- [packages/workshop-frontend/src/Connections.tsx](packages/workshop-frontend/src/Connections.tsx)
- [packages/workshop-frontend/src/GadgetEditor.tsx](packages/workshop-frontend/src/GadgetEditor.tsx)
- [packages/workshop-shared/src/api.ts](packages/workshop-shared/src/api.ts)
- [scripts/release/testdata/golden-manifest.json](scripts/release/testdata/golden-manifest.json)
- [wrangler.jsonc](wrangler.jsonc)

</details>



The **Backend Kernel** is the core of Cloudflare OS, implemented within the `workshop-backend` package. It manages the lifecycle of workspaces, user accounts, and AI agent execution environments. Built on Cloudflare Workers and Durable Objects, it provides a persistent, stateful runtime where the operating system logic resides.

The backend exposes an RPC surface using [Cap'n Web](https://github.com/cloudflare/capnweb), allowing the frontend to interact with system services over WebSockets [packages/workshop-shared/src/api.ts:14-19]().

### Core Architecture

The backend coordinates workloads across specialized Durable Objects:

| Durable Object | Responsibility |
| :--- | :--- |
| `OverseerDurableObject` | Manages an individual workspace, its filesystem (Yjs), and AI chat sessions [packages/workshop-backend/src/overseer.ts:20-24](). |
| `UserDurableObject` | Manages user profiles, connected accounts, and global user states [packages/workshop-backend/src/user.ts:22-25](). |
| `AdminSettings` | Handles system-wide configuration parameters and blueprint deployments [packages/workshop-backend/src/server.ts:20-22](). |
| `PendingLogin` | Manages transient state for OAuth and password-based login handoffs [packages/workshop-backend/src/server.ts:11-16](). |

The main entry point for the backend is `server.ts`, which routes incoming RPC connections and HTTP requests to the correct Durable Object namespaces [packages/workshop-backend/src/server.ts:75-88]().

### Natural Language to Code Entity Mapping

The following diagrams map high-level system components to code-level entities.

#### System Services & RPC Stubs
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["WorkspaceService"]
        B["UserService"]
        C["AuthService"]
    end

    subgraph "CodeEntitySpace"
        A -->|"Implements"| D["Overseer"]
        B -->|"Implements"| E["AuthenticatedApi"]
        C -->|"Implements"| F["PublicApi"]
        
        D -.->|"ManagedBy"| G["OverseerDurableObject"]
        E -.->|"ManagedBy"| H["UserDurableObject"]
        F -.->|"RoutedIn"| I["server.ts"]
    end
```
**Sources:** [packages/workshop-shared/src/api.ts:44-105](), [packages/workshop-backend/src/server.ts:75-92](), [packages/workshop-backend/src/overseer.ts:1-11]()

#### Workspace Data Lifecycle
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Req["UserEditsCode"]
        AI["AgentProposesChange"]
    end

    subgraph "CodeEntitySpace"
        Req --> J["YDoc"]
        AI --> K["ChangeBatch"]
        
        J --> L["storagePut"]
        K --> M["foldProposedChanges"]
        
        L --> N["DurableObjectKV"]
        M --> N
    end
```
**Sources:** [packages/workshop-backend/src/overseer.ts:12-25](), [packages/workshop-backend/src/agent-compaction.ts:23-38]()

---

### Subsystem Overviews

#### Overseer & Workspace Management
The `OverseerDurableObject` acts as the primary coordinator for individual workspaces. It maintains a Yjs-backed virtual filesystem, interfaces with the git object store for version history, and streams `ChangeBatch` edits generated during AI agent runs.
* For details, see [Overseer & Workspace Management](#2.1)
* **Sources:** [packages/workshop-backend/src/overseer.ts:1-35](), [packages/workshop-backend/src/git-store.ts:1-15]()

#### User Management & Authentication
The `UserDurableObject` tracks user identities, preferences, and security credentials. It handles credential verification, OAuth vendor handoffs via `PendingLogin`, and administrative policies.
* For details, see [User Management & Authentication](#2.2)
* **Sources:** [packages/workshop-backend/src/user.ts:1-25](), [packages/workshop-backend/src/auth/login-flow.ts:1-15]()

#### AI Agent & Model Routing
The agent execution loop is orchestrated by `runAgent`, invoking tools such as file mutators, workspace search, and web fetchers. It manages model endpoint routing, cost tracking via AI Gateway integration, and chat compaction.
* For details, see [AI Agent & Model Routing](#2.3)
* **Sources:** [packages/workshop-backend/src/agent.ts:1-20](), [packages/workshop-backend/src/ai-gateway.ts:25-35]()

#### Blueprints & Output Formats
The Blueprint subsystem handles template instantiation, parsing `.gadget` archives and mapping output formats like Docs, Slides, and Sheets into usable workpieces.
* For details, see [Blueprints & Output Formats](#2.4)
* **Sources:** [packages/workshop-backend/src/blueprint-archive.ts:1-25](), [packages/workshop-backend/src/admin-config.ts:1-15]()

#### Sharing, Collaboration & Observer Verification
Collaboration permissions are managed via `SharingManager`, establishing role hierarchies (build vs. use) and enforcing Observer Verification protocols for safe external integrations.
* For details, see [Sharing, Collaboration & Observer Verification](#2.5)
* **Sources:** [packages/workshop-backend/src/sharing.ts:1-55]()

#### Supporting Backend Infrastructure
The kernel includes foundational modules for typed durable storage, telemetry logging, error reporting, feature flag resolution, and durable object retry helpers.
* For details, see [Supporting Backend Infrastructure](#2.6)
* **Sources:** [packages/workshop-backend/src/observability.ts:1-52](), [packages/workshop-backend/src/do-retry.ts:1-35]()

#### Notifications & Push Delivery
The notification subsystem handles device registration, browser push integration, and notification routing to user chats and workspace endpoints.
* For details, see [Notifications & Push Delivery](#2.7)
* **Sources:** [packages/workshop-backend/src/user.ts:23-25]()

---

# Page: Overseer & Workspace Management

# Overseer & Workspace Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/integration-tests/__tests__/workshop-agent-files.test.ts](packages/integration-tests/__tests__/workshop-agent-files.test.ts)
- [packages/integration-tests/__tests__/workshop-agent-revert-elision.test.ts](packages/integration-tests/__tests__/workshop-agent-revert-elision.test.ts)
- [packages/integration-tests/__tests__/workshop-prompt-cache.test.ts](packages/integration-tests/__tests__/workshop-prompt-cache.test.ts)
- [packages/workshop-backend/__tests__/agent-catalog.test.ts](packages/workshop-backend/__tests__/agent-catalog.test.ts)
- [packages/workshop-backend/__tests__/agent-tool-results.test.ts](packages/workshop-backend/__tests__/agent-tool-results.test.ts)
- [packages/workshop-backend/__tests__/git-cache-fixtures.ts](packages/workshop-backend/__tests__/git-cache-fixtures.ts)
- [packages/workshop-backend/__tests__/git-cache.test.ts](packages/workshop-backend/__tests__/git-cache.test.ts)
- [packages/workshop-backend/__tests__/git-codec.test.ts](packages/workshop-backend/__tests__/git-codec.test.ts)
- [packages/workshop-backend/__tests__/git-push-actions.test.ts](packages/workshop-backend/__tests__/git-push-actions.test.ts)
- [packages/workshop-backend/__tests__/git-store.test.ts](packages/workshop-backend/__tests__/git-store.test.ts)
- [packages/workshop-backend/__tests__/worktree-session.test.ts](packages/workshop-backend/__tests__/worktree-session.test.ts)
- [packages/workshop-backend/__tests__/worktrees.test.ts](packages/workshop-backend/__tests__/worktrees.test.ts)
- [packages/workshop-backend/src/agent-catalog.ts](packages/workshop-backend/src/agent-catalog.ts)
- [packages/workshop-backend/src/agent.ts](packages/workshop-backend/src/agent.ts)
- [packages/workshop-backend/src/git-cache.ts](packages/workshop-backend/src/git-cache.ts)
- [packages/workshop-backend/src/git-codec.ts](packages/workshop-backend/src/git-codec.ts)
- [packages/workshop-backend/src/git-store.ts](packages/workshop-backend/src/git-store.ts)
- [packages/workshop-backend/src/grep.ts](packages/workshop-backend/src/grep.ts)
- [packages/workshop-backend/src/overseer.ts](packages/workshop-backend/src/overseer.ts)
- [packages/workshop-backend/src/server.ts](packages/workshop-backend/src/server.ts)
- [packages/workshop-backend/src/storage-schema/overseer-storage.ts](packages/workshop-backend/src/storage-schema/overseer-storage.ts)
- [packages/workshop-backend/src/user.ts](packages/workshop-backend/src/user.ts)
- [packages/workshop-backend/src/worktree-session.ts](packages/workshop-backend/src/worktree-session.ts)
- [packages/workshop-frontend/src/ChatInterface.compaction.test.ts](packages/workshop-frontend/src/ChatInterface.compaction.test.ts)
- [packages/workshop-frontend/src/ChatInterface.tsx](packages/workshop-frontend/src/ChatInterface.tsx)
- [packages/workshop-frontend/src/Connections.tsx](packages/workshop-frontend/src/Connections.tsx)
- [packages/workshop-frontend/src/GadgetEditor.tsx](packages/workshop-frontend/src/GadgetEditor.tsx)
- [packages/workshop-frontend/src/features/code/FileBrowser.tsx](packages/workshop-frontend/src/features/code/FileBrowser.tsx)
- [packages/workshop-frontend/src/features/code/WorkpieceCodeInterface.tsx](packages/workshop-frontend/src/features/code/WorkpieceCodeInterface.tsx)
- [packages/workshop-frontend/src/features/code/otClient.test.ts](packages/workshop-frontend/src/features/code/otClient.test.ts)
- [packages/workshop-frontend/src/features/code/otClient.ts](packages/workshop-frontend/src/features/code/otClient.ts)
- [packages/workshop-frontend/src/features/code/workpieceTree.test.ts](packages/workshop-frontend/src/features/code/workpieceTree.test.ts)
- [packages/workshop-frontend/src/features/code/workpieceTree.ts](packages/workshop-frontend/src/features/code/workpieceTree.ts)
- [packages/workshop-shared/src/api.ts](packages/workshop-shared/src/api.ts)
- [packages/workshop-shared/src/code-change.ts](packages/workshop-shared/src/code-change.ts)
- [plans/step-transactionality.md](plans/step-transactionality.md)
- [plans/worktrees.md](plans/worktrees.md)

</details>



## Purpose and Scope
This page provides a deep technical dive into the **Overseer** (`OverseerDurableObject`) [packages/workshop-backend/src/overseer.ts:9-11](), which serves as the central kernel-level Durable Object governing individual workspace lifecycles, content-addressable git object stores, Yjs filesystems, agentic execution loops, chat change streams, ChangeBatch flows, worktrees, and the workpiece registry.

Sources: [packages/workshop-backend/src/overseer.ts:9-11]()

---

## OverseerDurableObject Lifecycle & Workspace Access

The lifecycle of a workspace is anchored by `OverseerDurableObject` [packages/workshop-backend/src/overseer.ts:9-11](). It acts as the authoritative host for gadget source code, metadata, active chat logs, and execution bindings.

### Authorization and Role Narrowing
Collaborator authorization and role checks are performed during workspace entry via `open()` [packages/workshop-backend/src/overseer.ts:2721-2723](). The system evaluates the caller's identity against the workspace sharing database using `SharingManager` [packages/workshop-backend/src/sharing.ts:9-16](). Depending on the assigned collaborator role (`owner`, `build`, or `use`) [packages/workshop-backend/src/sharing.ts:136-160](), the overseer narrows the exposed RPC surface, returning restricted interfaces such as `UseOverseerInterface` for read-only or restricted execution contexts [packages/workshop-backend/src/overseer.ts:2816-2818]().

### Natural Language to Code Entity Space: Workspace Lifecycle & RPC Flow

"Workspace Lifecycle & RPC Flow"
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Client Entry"]
        ClientAuthenticatedRequest["ClientAuthenticatedRequest"] --> AuthenticatedApiOpenGadget["AuthenticatedApi.openGadget(id)"]
    end

    subgraph CodeEntitySpace ["workshop-backend"]
        AuthenticatedApiOpenGadget -- "RPC: open(userId, profileId)" --> OverseerDurableObjectOpen["OverseerDurableObject.open()"]
        OverseerDurableObjectOpen --> SharingManagerGetEffectiveRole["SharingManager.getEffectiveRole()"]
        
        SharingManagerGetEffectiveRole -- "Role: owner | build" --> OverseerClientInterface["OverseerClientInterface"]
        SharingManagerGetEffectiveRole -- "Role: use" --> UseOverseerInterface["UseOverseerInterface"]
        
        OverseerClientInterface -- "Binds" --> GadgetMetadata["GadgetMetadata"]
        OverseerClientInterface -- "Binds" --> GitStore["GitStore"]
        OverseerClientInterface -- "Binds" --> AgentSpawnerConfig["AgentSpawnerConfig"]
    end

    subgraph StorageSpace ["SQLite & Typed Storage"]
        SharingManagerGetEffectiveRole -- "Queries" --> CollaboratorsCollection["collaboratorsCollection"]
        GadgetMetadata -- "Queries" --> WorkpiecesCollection["workpiecesCollection"]
    end
```
Sources: [packages/workshop-backend/src/overseer.ts:2721-2850](), [packages/workshop-backend/src/sharing.ts:136-160](), [packages/workshop-shared/src/api.ts:43-111]()

Sources: [packages/workshop-backend/src/overseer.ts:9-11](), [packages/workshop-backend/src/overseer.ts:2721-2850](), [packages/workshop-backend/src/sharing.ts:9-16](), [packages/workshop-backend/src/sharing.ts:136-160]()

---

## Git Object Store & Yjs Filesystem

Gadget source code and version history are managed through a dual-backed architecture combining a content-addressable `GitStore` and real-time collaborative state structures [packages/workshop-backend/src/git-store.ts:14-15]().

### Git Object Store (`git-store.ts`)
The `GitStore` class manages Git-compatible commits, trees, and blobs within the SQLite-backed storage layer of the Durable Object [packages/workshop-backend/src/git-store.ts:14-15](). It handles low-level object writes, 3-way merges via `threeWayMerge()`, and file equality checks via `filesEqual()` [packages/workshop-backend/src/git-store.ts:14-15](). 

### Virtual Filesystem & Workpieces
Files within a workspace are organized into workpieces (gadgets and components). The workpiece registry tracks metadata such as titles, formats, and commit pointers using typed collections [packages/workshop-backend/src/overseer.ts:316-320](). Concurrently, Yjs integration provides CRDT-backed real-time document editing capabilities across multiple connected client sessions [packages/workshop-backend/src/overseer.ts:20-21]().

Sources: [packages/workshop-backend/src/git-store.ts:14-15](), [packages/workshop-backend/src/overseer.ts:20-21](), [packages/workshop-backend/src/overseer.ts:316-320]()

---

## Code History, Chat Change Streams & ChangeBatch Flow

Modifications to code can originate from human users typing in the editor or AI agent tool executions (`writeFile`, `editFile`) [packages/workshop-shared/src/code-change.ts:1-16](). These updates flow through operational transformation (OT) and commit pipelines defined in `@gadgets/workshop-shared/code-change` [packages/workshop-shared/src/code-change.ts:1-16]().

### The ChangeBatch & Submission Flow
When a change is submitted via `submitCodeChange()`, it undergoes validation and transformation stages [packages/workshop-backend/src/overseer.ts:4-6]():
1. **Schema Validation**: `validateCodeChangeSchema()` verifies structural integrity, canonical decimal gadget IDs, and path safety [packages/workshop-shared/src/code-change.ts:25-35]().
2. **Operational Transformation**: `transformCodeChange()` ensures concurrent edits from different client sessions or agents compose cleanly against the server revision [packages/workshop-shared/src/code-change.ts:18-24]().
3. **Content Validation**: `validateCodeChangeContent()` checks sizes, line lengths, and boundary constraints against current file contents [packages/workshop-shared/src/code-change.ts:27-30]().
4. **Materialization**: Accumulated rows are materialized into atomic commit logs and broadcast to subscribers via `AiChatSubscriber` streams [packages/workshop-frontend/src/ChatInterface.tsx:127-132]().

### Natural Language to Code Entity Space: ChangeBatch & OT Flow

"ChangeBatch Flow and Operational Transformation"
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["User / Agent Edit"]
        ClientCodeSubmission["ClientCodeSubmission"] --> OverseerDurableObjectSubmitCodeChange["OverseerDurableObject.submitCodeChange()"]
    end

    subgraph CodeEntitySpace ["code-change.ts"]
        OverseerDurableObjectSubmitCodeChange --> ValidateCodeChangeSchema["validateCodeChangeSchema()"]
        ValidateCodeChangeSchema --> TransformCodeChange["transformCodeChange()"]
        TransformCodeChange --> ValidateCodeChangeContent["validateCodeChangeContent()"]
        ValidateCodeChangeContent --> ApplyCodeChange["applyCodeChange()"]
    end

    subgraph PersistenceSpace ["git-store.ts"]
        ApplyCodeChange --> GitStoreWriteFilesAsCommit["GitStore.writeFilesAsCommit()"]
        GitStoreWriteFilesAsCommit --> MaterializeChatChanges["materializeChatChanges()"]
    end
```
Sources: [packages/workshop-backend/src/overseer.ts:4-6](), [packages/workshop-shared/src/code-change.ts:1-40](), [packages/workshop-backend/src/git-store.ts:14-15](), [packages/workshop-frontend/src/ChatInterface.tsx:127-132]()

Sources: [packages/workshop-backend/src/overseer.ts:4-6](), [packages/workshop-shared/src/code-change.ts:1-40](), [packages/workshop-backend/src/git-store.ts:14-15](), [packages/workshop-frontend/src/ChatInterface.tsx:127-132]()

---

## Worktrees & Agent Step Execution

Worktrees provide isolated sandboxed views of the workspace filesystem during agent execution turns, ensuring that intermediate uncommitted modifications do not pollute mainline code until explicitly committed or merged [packages/workshop-backend/src/agent.ts:93-114]().

### Worktree Turn Access & Binding
The `WorktreeTurnAccess` interface manages session-content overlays, removal tombstones, and buffered head advancements for agent turns [packages/workshop-backend/src/agent.ts:93-114](). 
- **Step Isolation**: Agent file edits are buffered in memory during a model step and committed in a single transaction barrier at `turn_end` [plans/step-transactionality.md:31-46]().
- **Code Mode Harness**: Code execution environments receive isolated stubs via `CodeModeTailLoopback` and `AgentSpawnerGatekeeper`, linking agent capabilities securely back to the overseer kernel [packages/workshop-backend/src/overseer.ts:57-61]().

Sources: [packages/workshop-backend/src/agent.ts:93-114](), [packages/workshop-backend/src/overseer.ts:57-61](), [plans/step-transactionality.md:31-46]()

---

## Workpiece Registry & Supporting Subsystems

The workpiece registry within `OverseerDurableObject` coordinates all active assets in a workspace [packages/workshop-backend/src/overseer.ts:3-12]().

| Subsystem | Role | Key Code Reference |
| :--- | :--- | :--- |
| **Workpiece Registry** | Tracks metadata, titles, and binding configurations for all gadgets. | [packages/workshop-backend/src/overseer.ts:316-320]() |
| **Console Log Stream** | Broadcasts runtime and server logs to clients via `ConsoleLogSubscriber`. | [packages/workshop-frontend/src/GadgetEditor.tsx:74-92]() |
| **Sharing & Collaboration** | Manages collaborator roles, share keys, and permission graphs. | [packages/workshop-backend/src/sharing.ts:9-51]() |

Sources: [packages/workshop-backend/src/overseer.ts:3-12](), [packages/workshop-backend/src/overseer.ts:316-320](), [packages/workshop-backend/src/sharing.ts:9-51](), [packages/workshop-frontend/src/GadgetEditor.tsx:74-92]()

---

# Page: User Management & Authentication

# User Management & Authentication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/oauth-signin.md](docs/oauth-signin.md)
- [packages/workshop-backend/__tests__/admin-config.test.ts](packages/workshop-backend/__tests__/admin-config.test.ts)
- [packages/workshop-backend/__tests__/admin-settings-models.test.ts](packages/workshop-backend/__tests__/admin-settings-models.test.ts)
- [packages/workshop-backend/__tests__/device-session-callback.test.ts](packages/workshop-backend/__tests__/device-session-callback.test.ts)
- [packages/workshop-backend/__tests__/device-session-handoff.test.ts](packages/workshop-backend/__tests__/device-session-handoff.test.ts)
- [packages/workshop-backend/__tests__/device-session-lifecycle.test.ts](packages/workshop-backend/__tests__/device-session-lifecycle.test.ts)
- [packages/workshop-backend/__tests__/gatekeeper-user-picker.test.ts](packages/workshop-backend/__tests__/gatekeeper-user-picker.test.ts)
- [packages/workshop-backend/src/admin-config.ts](packages/workshop-backend/src/admin-config.ts)
- [packages/workshop-backend/src/admin-settings.ts](packages/workshop-backend/src/admin-settings.ts)
- [packages/workshop-backend/src/agent.ts](packages/workshop-backend/src/agent.ts)
- [packages/workshop-backend/src/auth/device-session-callback.ts](packages/workshop-backend/src/auth/device-session-callback.ts)
- [packages/workshop-backend/src/auth/device-session-handoff.ts](packages/workshop-backend/src/auth/device-session-handoff.ts)
- [packages/workshop-backend/src/overseer.ts](packages/workshop-backend/src/overseer.ts)
- [packages/workshop-backend/src/server.ts](packages/workshop-backend/src/server.ts)
- [packages/workshop-backend/src/storage-schema/user-storage.ts](packages/workshop-backend/src/storage-schema/user-storage.ts)
- [packages/workshop-backend/src/user.ts](packages/workshop-backend/src/user.ts)
- [packages/workshop-frontend/src/AdminPage.tsx](packages/workshop-frontend/src/AdminPage.tsx)
- [packages/workshop-frontend/src/AuthContext.test.tsx](packages/workshop-frontend/src/AuthContext.test.tsx)
- [packages/workshop-frontend/src/ChatInterface.tsx](packages/workshop-frontend/src/ChatInterface.tsx)
- [packages/workshop-frontend/src/Connections.tsx](packages/workshop-frontend/src/Connections.tsx)
- [packages/workshop-frontend/src/GadgetEditor.tsx](packages/workshop-frontend/src/GadgetEditor.tsx)
- [packages/workshop-shared/src/api.ts](packages/workshop-shared/src/api.ts)

</details>



## Purpose and Scope
This page covers the user management, session lifecycle, and authentication architecture within the Cloudflare OS backend kernel (`workshop-backend`). It details the implementation of `UserDurableObject`, session tokens, password and OAuth gatekeeper sign-in flows, the `PendingLogin` Durable Object, the secure connect handoff mechanism, device-session handoffs, and the global admin configuration system.

---

## Authentication & Login Flow

The authentication subsystem supports traditional username/password credentials, gatekeeper OAuth sign-ins, device-session handoffs, and Cloudflare Access JWT verification.

### Password Authentication
Client-side credential handling ensures raw passwords never transit the network or reach storage:
1. **Client-side hashing**: Passwords are hashed using `argon2id` with a fixed `SERVICE_SALT` and the username acting as a secondary salt [packages/workshop-shared/src/api.ts:73-82]().
2. **Server-side validation**: The `PublicApi.login` or `createAccount` RPC methods receive the derived hash, apply secondary server-side derivation, and verify or persist the credentials inside the user's durable state [packages/workshop-shared/src/api.ts:84-91]().

### Gatekeeper OAuth Flow & PendingLogin DO
OAuth sign-in is delegated to external gatekeepers (e.g., Google, GitHub) and coordinated by a short-lived `PendingLogin` Durable Object.
* **Initialization**: The client invokes `startGatekeeperLogin(vendorId)` on the public API, which provisions a `PendingLogin` instance and returns an auth URL along with an attempt stub [packages/workshop-shared/src/api.ts:56]().
* **State Holding**: The `PendingLogin` DO holds the temporary state of the OAuth handshake. The client polls or awaits its completion via `attempt.receive()` [packages/workshop-shared/src/api.ts:56-65]().
* **Completion**: Once the gatekeeper callback concludes the OAuth exchange, it updates the `PendingLogin` DO, which resolves the pending promise with a valid session token [packages/workshop-shared/src/api.ts:40-41]().

**Diagram: Authentication Flow (Code Entity Space)**
```mermaid
sequenceDiagram
    participant BrowserClient as "BrowserClient"
    participant PublicApiImpl as "PublicApiImpl"
    participant PendingLogin as "PendingLogin"
    participant UserDurableObject as "UserDurableObject"

    BrowserClient->>PublicApiImpl: "startGatekeeperLogin(vendorId)"
    PublicApiImpl->>PendingLogin: "create unique login ID"
    PublicApiImpl-->>BrowserClient: "return {url, attemptStub}"
    
    Note over BrowserClient, PendingLogin: User completes OAuth popup
    
    BrowserClient->>PendingLogin: "attempt.receive()"
    PendingLogin-->>BrowserClient: "return sessionToken"
    
    BrowserClient->>PublicApiImpl: "authenticate(token)"
    PublicApiImpl->>UserDurableObject: "verify session (LoginSessionRecord)"
    UserDurableObject-->>PublicApiImpl: "AuthenticatedApi"
    PublicApiImpl-->>BrowserClient: "AuthenticatedApi Stub"
```
**Sources:** [packages/workshop-shared/src/api.ts:43-66](), [packages/workshop-backend/src/server.ts:11-23](), [packages/workshop-backend/src/user.ts:9-12]()

---

## UserDurableObject & Session Management

The `UserDurableObject` (`packages/workshop-backend/src/user.ts`) serves as the authoritative persistence layer for an individual user account. It maintains:
* **User Profiles**: Display names, avatars, and onboarding state [packages/workshop-backend/src/user.ts:2-6]().
* **Active Sessions**: Validated login tokens stored as SHA-256 hashes (`LoginSessionRecord`) [packages/workshop-backend/src/storage-schema/user-storage.ts:77-84]().
* **Connected Accounts**: OAuth tokens and gatekeeper session stubs (`ConnectedAccountRecord`) mapped by vendor identifier [packages/workshop-backend/src/storage-schema/user-storage.ts:15-26]().
* **AI Model Preferences**: User-defined AI model configurations (`UserAiModelRecord`) and quick-model bindings [packages/workshop-backend/src/storage-schema/user-storage.ts:72-75]().
* **Workspace Output Index**: An index of gadget metadata outputs (`WorkspaceOutputEntry`) associated with the user [packages/workshop-backend/src/storage-schema/user-storage.ts:129-136]().

### Typed Storage Collections
User data is structured using the `@gadgets/typed-storage` collection framework [packages/workshop-backend/src/storage-schema/user-storage.ts:7-12]():

| Collection | Record Type | Purpose |
| :--- | :--- | :--- |
| `sessions` | `LoginSessionRecord` | Validates active session tokens via SHA-256 hashing [packages/workshop-backend/src/storage-schema/user-storage.ts:169-171]() |
| `connectedAccounts` | `ConnectedAccountRecord` | Tracks active gatekeeper connections and credentials [packages/workshop-backend/src/storage-schema/user-storage.ts:166-168]() |
| `aiModels` | `UserAiModelRecord` | Persists custom AI provider endpoints and model selections [packages/workshop-backend/src/storage-schema/user-storage.ts:160-162]() |
| `outputs` | `WorkspaceOutputEntry` | Indexes gadgets and workspaces created or joined by the user [packages/workshop-backend/src/storage-schema/user-storage.ts:180-182]() |

**Sources:** [packages/workshop-backend/src/user.ts:1-50](), [packages/workshop-backend/src/storage-schema/user-storage.ts:1-185]()

---

## Connect Handoff Mechanism

When a user completes an OAuth connection or resource restoration flow inside a popup window, the gatekeeper finishes the flow by issuing a hardened HTML response containing a single-use ticket [packages/workshop-backend/src/user.ts:39-45](). 

### Handoff Protocol Flow
1. **Popup Navigation**: The gatekeeper endpoint redirects the popup to the workshop's handoff route: `<targetOrigin>/connect/handoff#<ticket>` [packages/workshop-backend/src/user.ts:22-23]().
2. **Fragment Security**: The ticket travels exclusively in the URL fragment (never sent in HTTP headers or `Referer` fields). 
3. **Redemption**: The workshop SPA's handoff page redeems the ticket over the user's active session, staging or activating the `ConnectedAccountRecord` via `completeConnectHandoff` [packages/workshop-backend/src/user.ts:39-46]().

**Diagram: Connect Handoff Flow (Code Entity Space)**
```mermaid
sequenceDiagram
    participant PopupWindow as "Popup Window"
    participant GatekeeperWorker as "Gatekeeper Worker"
    participant UserDurableObject as "UserDurableObject"
    participant ConnectHandoffPage as "ConnectHandoffPage"

    PopupWindow->>GatekeeperWorker: "Complete OAuth / Grant"
    GatekeeperWorker-->>PopupWindow: "htmlResponse(connectHandoffPageHtml)"
    Note over PopupWindow: location.replace(target + #ticket)
    PopupWindow->>ConnectHandoffPage: "Load /connect/handoff#ticket"
    ConnectHandoffPage->>UserDurableObject: "completeConnectHandoff(ticketHash)"
    UserDurableObject-->>ConnectHandoffPage: "Activate ConnectedAccountRecord"
    ConnectHandoffPage-->>PopupWindow: "Close Popup Window"
```
**Sources:** [packages/workshop-backend/src/user.ts:21-50](), [packages/workshop-backend/src/storage-schema/user-storage.ts:33-46]()

---

## Admin Configuration System

The admin configuration system manages global deployment settings without requiring environment variable updates or service redeployments.

### AdminSettings Durable Object
The `AdminSettings` class is a singleton Durable Object (addressed via key `""`) that coordinates deployment configuration [packages/workshop-backend/src/admin-settings.ts:85-92]().
* **KV Mirroring**: To eliminate read contention on the singleton DO, all configuration state is mirrored to a reserved key (`ADMIN_CONFIG_KEY`) inside the deployment's `BLUEPRINTS` KV namespace [packages/workshop-backend/src/admin-settings.ts:88-91]().
* **Serialized Mutations**: Mutation methods queue updates through an `adminConfigMutationTail` promise chain to ensure strict serialization and prevent race conditions [packages/workshop-backend/src/admin-settings.ts:98-101]().

### AdminConfig Structure
Defined in `admin-config.ts` and `admin-settings-storage.ts`, the configuration object dictates runtime behavior across workers:

| Field | Type | Description |
| :--- | :--- | :--- |
| `signupsEnabled` | `boolean` | Global toggle controlling whether new user registration is permitted [packages/workshop-backend/src/admin-config.ts:1-12]() |
| `siteName` | `string` | Custom branding name rendered in the application header [packages/workshop-backend/src/admin-config.ts:1-12]() |
| `instanceInstructions` | `string` | Global system prompt instructions appended to AI agent turns [packages/workshop-backend/src/admin-config.ts:1-12]() |
| `disabledGatekeepers` | `string[]` | List of vendor IDs disabled deployment-wide [packages/workshop-backend/src/admin-config.ts:1-12]() |
| `formats` | `FormatCuration[]` | Curated list of template blueprints displayed in discovery views [packages/workshop-backend/src/admin-config.ts:26-45]() |

### Configuration Propagation Architecture

**Diagram: Admin Config Propagation**
```mermaid
graph TD
    subgraph Frontend["Frontend SPA"]
        AdminPage["AdminPage.tsx"]
    end

    subgraph BackendSingleton["Backend DO"]
        AdminSettings["AdminSettings (DO)"]
    end

    subgraph EdgeCache["Edge Storage"]
        KV["BLUEPRINTS KV"]
    end

    subgraph WorkerHotPath["Worker Isolate"]
        ServerConfig["getServerConfig()"]
        Overseer["Overseer (overseer.ts)"]
    end

    AdminPage -- "RPC: updateSettings()" --> AdminSettings
    AdminSettings -- "Serialize Mutation" --> AdminSettings
    AdminSettings -- "Mirror to ADMIN_CONFIG_KEY" --> KV
    KV -- "readAdminConfig()" --> ServerConfig
    KV -- "readAdminConfig()" --> Overseer
```
**Sources:** [packages/workshop-backend/src/admin-settings.ts:85-114](), [packages/workshop-backend/src/admin-config.ts:1-45]()

---

## Key Implementation Files

* **`packages/workshop-backend/src/user.ts`**: Implements `UserDurableObject`, handling session persistence, account connections, and user-specific metadata [packages/workshop-backend/src/user.ts:1-50]().
* **`packages/workshop-backend/src/auth/login-flow.ts`**: Manages the `PendingLogin` DO lifecycle and OAuth callback resolution [packages/workshop-backend/src/auth/login-flow.ts:1-25]().
* **`packages/workshop-backend/src/connect-handoff.ts`**: Verifies and commits connect/restore tickets during OAuth handoffs [packages/workshop-backend/src/connect-handoff.ts:1-40]().
* **`packages/workshop-backend/src/admin-config.ts`**: Defines the `AdminConfig` schema and provides `readAdminConfig()` for KV reads [packages/workshop-backend/src/admin-config.ts:1-50]().
* **`packages/workshop-backend/src/admin-settings.ts`**: Implements the `AdminSettings` singleton DO and the `AdminApi` RPC surface [packages/workshop-backend/src/admin-settings.ts:85-114]().

**Sources:** [packages/workshop-backend/src/user.ts](), [packages/workshop-backend/src/auth/login-flow.ts](), [packages/workshop-backend/src/connect-handoff.ts](), [packages/workshop-backend/src/admin-config.ts](), [packages/workshop-backend/src/admin-settings.ts]()

---

# Page: AI Agent & Model Routing

# AI Agent & Model Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ai-gateway-billing.md](docs/ai-gateway-billing.md)
- [docs/public-server.md](docs/public-server.md)
- [packages/integration-tests/__tests__/workshop-use-role.test.ts](packages/integration-tests/__tests__/workshop-use-role.test.ts)
- [packages/integration-tests/src/agent-session.ts](packages/integration-tests/src/agent-session.ts)
- [packages/workshop-backend/__integration__/open-gadget-rpc.test.ts](packages/workshop-backend/__integration__/open-gadget-rpc.test.ts)
- [packages/workshop-backend/__tests__/agent-compaction.test.ts](packages/workshop-backend/__tests__/agent-compaction.test.ts)
- [packages/workshop-backend/__tests__/agent-retry.test.ts](packages/workshop-backend/__tests__/agent-retry.test.ts)
- [packages/workshop-backend/__tests__/ai-gateway.test.ts](packages/workshop-backend/__tests__/ai-gateway.test.ts)
- [packages/workshop-backend/__tests__/ai-models.test.ts](packages/workshop-backend/__tests__/ai-models.test.ts)
- [packages/workshop-backend/__tests__/anthropic-compaction.test.ts](packages/workshop-backend/__tests__/anthropic-compaction.test.ts)
- [packages/workshop-backend/__tests__/chat-cache-warming.test.ts](packages/workshop-backend/__tests__/chat-cache-warming.test.ts)
- [packages/workshop-backend/__tests__/chat-changes.test.ts](packages/workshop-backend/__tests__/chat-changes.test.ts)
- [packages/workshop-backend/__tests__/loop-limit-restart.test.ts](packages/workshop-backend/__tests__/loop-limit-restart.test.ts)
- [packages/workshop-backend/__tests__/user-models.test.ts](packages/workshop-backend/__tests__/user-models.test.ts)
- [packages/workshop-backend/__tests__/web-fetch.test.ts](packages/workshop-backend/__tests__/web-fetch.test.ts)
- [packages/workshop-backend/src/agent-compaction.ts](packages/workshop-backend/src/agent-compaction.ts)
- [packages/workshop-backend/src/ai-gateway.ts](packages/workshop-backend/src/ai-gateway.ts)
- [packages/workshop-backend/src/ai-models.ts](packages/workshop-backend/src/ai-models.ts)
- [packages/workshop-backend/src/anthropic-compaction.ts](packages/workshop-backend/src/anthropic-compaction.ts)
- [packages/workshop-backend/src/chat-cache-warming.ts](packages/workshop-backend/src/chat-cache-warming.ts)
- [packages/workshop-backend/src/observability.ts](packages/workshop-backend/src/observability.ts)
- [packages/workshop-backend/src/system-prompt-blocks.ts](packages/workshop-backend/src/system-prompt-blocks.ts)
- [packages/workshop-backend/src/web-fetch.ts](packages/workshop-backend/src/web-fetch.ts)
- [packages/workshop-evals/evals/change-calendar.eval.ts](packages/workshop-evals/evals/change-calendar.eval.ts)
- [packages/workshop-evals/evals/compaction.eval.ts](packages/workshop-evals/evals/compaction.eval.ts)
- [packages/workshop-evals/src/harness.test.ts](packages/workshop-evals/src/harness.test.ts)
- [packages/workshop-evals/src/harness.ts](packages/workshop-evals/src/harness.ts)
- [packages/workshop-evals/src/target.ts](packages/workshop-evals/src/target.ts)
- [packages/workshop-evals/src/task.ts](packages/workshop-evals/src/task.ts)
- [packages/workshop-evals/src/verifier.ts](packages/workshop-evals/src/verifier.ts)
- [packages/workshop-frontend/src/AddModelModal.test.tsx](packages/workshop-frontend/src/AddModelModal.test.tsx)
- [packages/workshop-frontend/src/AddModelModal.tsx](packages/workshop-frontend/src/AddModelModal.tsx)
- [packages/workshop-frontend/src/ChatInterface.actions.test.tsx](packages/workshop-frontend/src/ChatInterface.actions.test.tsx)
- [packages/workshop-frontend/src/ChatInterface.blueprintProposal.test.tsx](packages/workshop-frontend/src/ChatInterface.blueprintProposal.test.tsx)
- [packages/workshop-frontend/src/features/chat/composer/ComposerModelSelector.tsx](packages/workshop-frontend/src/features/chat/composer/ComposerModelSelector.tsx)
- [packages/workshop-frontend/src/hookToggles.browser.test.tsx](packages/workshop-frontend/src/hookToggles.browser.test.tsx)
- [plans/decision-models.md](plans/decision-models.md)

</details>



## Purpose and Scope
This page details the AI Agent subsystem in Cloudflare OS (`workshop-backend`), covering the agent execution loop, built-in tool sets (specifically `webFetch`), multi-provider model routing (BYOK vs. platform gateway vs. direct access), AI Gateway integration, billing enforcement, auto-approval logic, and chat compaction.

Sources: `[packages/workshop-backend/src/ai-models.ts:73-134](), [packages/workshop-backend/src/ai-gateway.ts:79-141]()`

---

## 1. Agent Execution Loop & Tool Set

The agent execution engine coordinates the conversation loop, tool dispatch, and event streaming. It relies on `@earendil-works/pi-ai` and `pi-agent-core` to manage stateful model turns [packages/workshop-backend/src/ai-models.ts:3-16]().

### Execution Flow
1. **Context Preparation**: The agent builds the session environment, gathering accessible workpieces (gadgets and gatekeepers) for the current chat session.
2. **Loop Iteration**: The loop executes turn-by-turn, invoking `getModel()` and utilizing `ModelHandle.stream` to interface with providers [packages/workshop-backend/src/ai-models.ts:99-133]().
3. **Tool Dispatch**: When the model emits a tool call (e.g., file operations or web fetch), the backend executes the corresponding capability and injects the result back into the message stream.
4. **Event Streaming**: Text deltas, tool lifecycle events, and final statuses are streamed via `AssistantMessageEventStream` [packages/workshop-backend/src/ai-models.ts:4-10]().

### Built-in Tools
* **`readFile` / `writeFile`**: Direct manipulation of the filesystem inside `OverseerDurableObject` [packages/workshop-backend/__tests__/chat-changes.test.ts:44-53]().
* **`webFetch`**: Secure HTTP GET retrieval against public HTTPS URLs, featuring built-in document-to-Markdown conversion via `env.WORKERS_AI.toMarkdown()` [packages/workshop-backend/src/web-fetch.ts:1-10]().

Sources: `[packages/workshop-backend/src/ai-models.ts:73-134](), [packages/workshop-backend/src/web-fetch.ts:1-42]()`

---

## 2. Model Routing & AI Gateway

Cloudflare OS abstracts underlying AI inference providers (Anthropic, OpenAI, Google, Cloudflare Workers AI) via `ai-models.ts` and `ai-gateway.ts`.

### Routing Paths
1. **Platform Gateway (Free Tier / Managed)**: Routes provider requests through a centralized Cloudflare AI Gateway using server-managed credentials (`AiGatewayConfig`) [packages/workshop-backend/src/ai-gateway.ts:106-141]() [packages/workshop-backend/__tests__/ai-models.test.ts:95-125]().
2. **BYOK (Bring Your Own Key)**: Bypasses the platform gateway, using user-configured API tokens stored per-account (`UserAiModelRecord`) [packages/workshop-backend/src/ai-models.ts:50-53]() [packages/workshop-backend/src/storage-schema/user-storage.ts]().
3. **Direct Workers AI**: Interacts with Cloudflare Workers AI via direct bindings or REST endpoints [packages/workshop-backend/src/ai-gateway.ts:102-124]().

### Gateway Metadata & Attribution
All gateway-routed requests attach `GatewayMetadata` headers to attribute usage accurately [packages/workshop-backend/src/ai-models.ts:55-77]():
* `user`: Stable identifier for the acting user.
* `source`: Origin context (e.g., `"chat"`, `"thread-title"`, `"model-binding"`).
* `automated`: Boolean flag distinguishing automated tasks from direct user prompts.

Title: Model Resolution and Routing
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["UserConfiguration"]
        ModelChoice["SelectedModel"]
    end

    subgraph "Code Entity Space"
        Config["AiModelConfig"]
        Handle["ModelHandle"]
        GetModel["getModel()"]
        Gateway["AiGatewayConfig"]
        PiAI["@earendil-works/pi-ai"]
    end

    User --> Config
    ModelChoice --> Config
    Config -- "passed to" --> GetModel
    GetModel -- "uses" --> Gateway
    GetModel -- "returns" --> Handle
    Handle -- "wraps stream" --> PiAI
    
    style Handle stroke-width:2px
    style GetModel stroke-width:2px
```
Sources: `[packages/workshop-backend/src/ai-models.ts:55-134](), [packages/workshop-backend/src/ai-gateway.ts:79-141]()`

---

## 3. Web-Fetch Capability & Document Conversion

The `webFetch` tool permits agents to retrieve public web pages and documents safely [packages/workshop-backend/src/web-fetch.ts:1-10]().

### Security and Validation
* **URL Validation**: `validateWebFetchUrl()` ensures that only `https://` URLs are accessed and rejects embedded credentials [packages/workshop-backend/src/web-fetch.ts:66-86]().
* **SSRF Protection**: Relies on workerd's `global_fetch_strictly_public` compatibility flag (configured in `wrangler.jsonc`) to block private, loopback, and cloud-metadata IP ranges *after* DNS resolution [packages/workshop-backend/src/web-fetch.ts:12-19]().
* **Body Capping**: Enforces strict byte caps (`HARD_MAX_BYTES` at 5 MiB, `DEFAULT_MAX_BYTES` at 1 MiB) via `readBodyCapped()` [packages/workshop-backend/src/web-fetch.ts:52-55]() [packages/workshop-backend/src/web-fetch.ts:91-143]().

### Document-to-Markdown Conversion
Supported document MIME types are converted to Markdown via Cloudflare Workers AI's `env.ai.toMarkdown()` utility [packages/workshop-backend/src/web-fetch.ts:6-10]() [packages/workshop-backend/src/web-fetch.ts:162-178]().

Title: Web-Fetch Document Conversion Pipeline
```mermaid
graph TD
    subgraph "Natural Language Space"
        Prompt["AgentPrompt"]
        TargetUrl["TargetHttpsUrl"]
    end

    subgraph "Code Entity Space"
        Validate["validateWebFetchUrl()"]
        FetchCall["globalThis.fetch()"]
        ReadCapped["readBodyCapped()"]
        CheckMime["TO_MARKDOWN_MIME_TYPES"]
        ToMarkdown["env.ai.toMarkdown()"]
        Result["WebFetchResult"]
    end

    Prompt --> TargetUrl
    TargetUrl --> Validate
    Validate --> FetchCall
    FetchCall --> ReadCapped
    ReadCapped --> CheckMime
    CheckMime -- "if supported" --> ToMarkdown
    ToMarkdown --> Result
    CheckMime -- "else raw" --> Result
```
Sources: `[packages/workshop-backend/src/web-fetch.ts:1-180](), [packages/workshop-backend/__tests__/web-fetch.test.ts:1-110]()`

---

## 4. Billing, Limits & Top-Up Flow

When `ENABLE_CLOUDFLARE_LIMITS` is enabled in configuration, the backend enforces usage restrictions to manage platform costs [packages/workshop-backend/src/ai-gateway.ts:1-6]() [docs/public-server.md]().

* **Daily Free Tier**: Users receive a fixed allocation of daily LLM calls governed by system environment variables [packages/workshop-backend/src/ai-gateway.ts:1-6]() [docs/ai-gateway-billing.md]().
* **BYOK Top-Up Gate**: Once the free tier allowance is exhausted, requests are restricted unless the user links a Cloudflare account maintaining a minimum balance to cover direct inference costs [packages/workshop-backend/src/ai-models.ts:50-53]() [docs/ai-gateway-billing.md]().

Sources: `[packages/workshop-backend/src/ai-gateway.ts:1-6](), [docs/ai-gateway-billing.md:1-26]()`

---

## 5. Auto-Approval Mechanism

The auto-approval subsystem enables trusted agent workflows to execute actions or tool calls without requiring continuous manual confirmation from the user.

* **Configuration**: Scoped rules determine which tool categories or specific gatekeeper actions bypass manual verification prompts [packages/workshop-backend/src/ai-models.ts:25-26]().
* **UI Integration**: The frontend provides status chips and confirmation dialogs when auto-approval is toggled on or restricted by policy [packages/workshop-frontend/src/AddModelModal.tsx:115-146]().

Sources: `[packages/workshop-backend/src/ai-models.ts:25-26](), [packages/workshop-frontend/src/AddModelModal.tsx:115-146]()`

---

## 6. Chat Compaction

As long-running sessions accumulate message history, context windows fill up and token costs escalate. The chat compaction engine mitigates this [packages/workshop-backend/src/agent-compaction.ts:10-16]().

### Compaction Lifecycle
1. **Trigger**: Automatically evaluated via `shouldCompactChat()` when message tokens exceed ~85% of the model input budget (`COMPACTION_TRIGGER_RATIO`), or explicitly via `/compact` [packages/workshop-backend/src/agent-compaction.ts:66-79]().
2. **Boundary Selection**: Identifies a safe cut point ensuring the recent conversation tail fits within the target context window.
3. **Summarization**: Generates an interim summary of older turns using a specialized compaction system prompt (`COMPACTION_SYSTEM_PROMPT`) [packages/workshop-backend/src/agent-compaction.ts:51-63]().
4. **Checkpointing**: Produces a `CompactionCheckpoint` containing the summary text, merged filesystem states, and binding snapshots [packages/workshop-backend/src/agent-compaction.ts:6-7]().

### Compaction Data Flow
Title: Chat Compaction Data Flow
```mermaid
graph LR
    subgraph "Chat History"
        M1["AiChatMessage1"]
        M2["AiChatMessage2"]
        M3["AiChatMessage3"]
    end

    subgraph "Compaction Logic"
        Detector["shouldCompactChat()"]
        Finder["findCompactionBoundary()"]
        Summarizer["COMPACTION_SYSTEM_PROMPT"]
    end

    subgraph "Storage"
        Checkpoint["CompactionCheckpoint"]
    end

    M1 & M2 & M3 --> Detector
    Detector -- "if true" --> Finder
    Finder -- "selects boundary" --> Summarizer
    Summarizer -- "results in" --> Checkpoint
    Checkpoint -- "contains summary" --> Summary["summary: string"]
    Checkpoint -- "contains checkpoint" --> Accepted["checkpointState"]

    style Checkpoint stroke-width:2px
```
Sources: `[packages/workshop-backend/src/agent-compaction.ts:1-134](), [packages/workshop-backend/__tests__/agent-compaction.test.ts:84-115]()`

---

# Page: Blueprints & Output Formats

# Blueprints & Output Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/blueprints.md](docs/blueprints.md)
- [packages/bundled-blueprints/blueprints/workspace-docs/__tests__/markdown.server.test.ts](packages/bundled-blueprints/blueprints/workspace-docs/__tests__/markdown.server.test.ts)
- [packages/bundled-blueprints/blueprints/workspace-docs/files/README.md](packages/bundled-blueprints/blueprints/workspace-docs/files/README.md)
- [packages/bundled-blueprints/blueprints/workspace-docs/files/client.ts](packages/bundled-blueprints/blueprints/workspace-docs/files/client.ts)
- [packages/bundled-blueprints/blueprints/workspace-docs/files/lib/markdown.ts](packages/bundled-blueprints/blueprints/workspace-docs/files/lib/markdown.ts)
- [packages/bundled-blueprints/blueprints/workspace-docs/files/lib/protocol.ts](packages/bundled-blueprints/blueprints/workspace-docs/files/lib/protocol.ts)
- [packages/bundled-blueprints/blueprints/workspace-docs/files/server.ts](packages/bundled-blueprints/blueprints/workspace-docs/files/server.ts)
- [packages/bundled-blueprints/blueprints/workspace-sheets/__tests__/xlsx.server.test.ts](packages/bundled-blueprints/blueprints/workspace-sheets/__tests__/xlsx.server.test.ts)
- [packages/bundled-blueprints/blueprints/workspace-sheets/files/README.md](packages/bundled-blueprints/blueprints/workspace-sheets/files/README.md)
- [packages/bundled-blueprints/blueprints/workspace-sheets/files/lib/xlsx.ts](packages/bundled-blueprints/blueprints/workspace-sheets/files/lib/xlsx.ts)
- [packages/bundled-blueprints/blueprints/workspace-slides/__tests__/pptx.server.test.ts](packages/bundled-blueprints/blueprints/workspace-slides/__tests__/pptx.server.test.ts)
- [packages/bundled-blueprints/blueprints/workspace-slides/__tests__/server.test.ts](packages/bundled-blueprints/blueprints/workspace-slides/__tests__/server.test.ts)
- [packages/bundled-blueprints/blueprints/workspace-slides/files/README.md](packages/bundled-blueprints/blueprints/workspace-slides/files/README.md)
- [packages/bundled-blueprints/blueprints/workspace-slides/files/client.ts](packages/bundled-blueprints/blueprints/workspace-slides/files/client.ts)
- [packages/bundled-blueprints/blueprints/workspace-slides/files/server.ts](packages/bundled-blueprints/blueprints/workspace-slides/files/server.ts)
- [packages/bundled-blueprints/libraries/README.md](packages/bundled-blueprints/libraries/README.md)
- [packages/bundled-blueprints/libraries/pptx/server.ts](packages/bundled-blueprints/libraries/pptx/server.ts)
- [packages/bundled-blueprints/libraries/pptx/src/pptx.ts](packages/bundled-blueprints/libraries/pptx/src/pptx.ts)
- [packages/bundled-blueprints/libraries/ui/README.md](packages/bundled-blueprints/libraries/ui/README.md)
- [packages/bundled-blueprints/libraries/ui/__tests__/toolbar.test.ts](packages/bundled-blueprints/libraries/ui/__tests__/toolbar.test.ts)
- [packages/bundled-blueprints/libraries/ui/src/toolbar.ts](packages/bundled-blueprints/libraries/ui/src/toolbar.ts)
- [packages/bundled-blueprints/package.json](packages/bundled-blueprints/package.json)
- [packages/integration-tests/__tests__/workshop-connections.test.ts](packages/integration-tests/__tests__/workshop-connections.test.ts)
- [packages/workshop-backend/__tests__/agent-calls.test.ts](packages/workshop-backend/__tests__/agent-calls.test.ts)
- [packages/workshop-backend/__tests__/blueprints.test.ts](packages/workshop-backend/__tests__/blueprints.test.ts)
- [packages/workshop-backend/__tests__/browser-export.test.ts](packages/workshop-backend/__tests__/browser-export.test.ts)
- [packages/workshop-backend/__tests__/bundled-blueprints.test.ts](packages/workshop-backend/__tests__/bundled-blueprints.test.ts)
- [packages/workshop-backend/__tests__/gadget-export.test.ts](packages/workshop-backend/__tests__/gadget-export.test.ts)
- [packages/workshop-backend/__tests__/git-migration-do.test.ts](packages/workshop-backend/__tests__/git-migration-do.test.ts)
- [packages/workshop-backend/__tests__/observer-exclude-scope.test.ts](packages/workshop-backend/__tests__/observer-exclude-scope.test.ts)
- [packages/workshop-backend/__tests__/observer-scope-restart.test.ts](packages/workshop-backend/__tests__/observer-scope-restart.test.ts)
- [packages/workshop-backend/__tests__/spawned-agent-tools.test.ts](packages/workshop-backend/__tests__/spawned-agent-tools.test.ts)
- [packages/workshop-backend/browser/browser-export-page.ts](packages/workshop-backend/browser/browser-export-page.ts)
- [packages/workshop-backend/browser/browser-export-runtime.ts](packages/workshop-backend/browser/browser-export-runtime.ts)
- [packages/workshop-backend/browser/html-sanitizer-runtime.ts](packages/workshop-backend/browser/html-sanitizer-runtime.ts)
- [packages/workshop-backend/src/browser-export.ts](packages/workshop-backend/src/browser-export.ts)
- [packages/workshop-backend/src/exports-binding.d.ts](packages/workshop-backend/src/exports-binding.d.ts)
- [packages/workshop-backend/src/gadget-export.ts](packages/workshop-backend/src/gadget-export.ts)
- [packages/workshop-backend/src/storage-schema/overseer-migrations.ts](packages/workshop-backend/src/storage-schema/overseer-migrations.ts)
- [packages/workshop-frontend/src/GadgetExportMenu.test.tsx](packages/workshop-frontend/src/GadgetExportMenu.test.tsx)
- [packages/workshop-frontend/src/GadgetExportMenu.tsx](packages/workshop-frontend/src/GadgetExportMenu.tsx)
- [packages/workshop-frontend/src/components/vendorColors.ts](packages/workshop-frontend/src/components/vendorColors.ts)
- [packages/workshop-frontend/src/fileTransfers.test.ts](packages/workshop-frontend/src/fileTransfers.test.ts)
- [packages/workshop-frontend/src/fileTransfers.ts](packages/workshop-frontend/src/fileTransfers.ts)

</details>



This page details the technical implementation of the **Blueprint** system, the `.gadget` archive format, bundled output formats (Docs, Slides, Sheets), gadget export architectures (server and browser modes), and the build pipelines governing blueprint publishing, release packaging, and artifact distribution in `packages/workshop-backend` and `packages/bundled-blueprints`.

---

## 1. The Blueprint System & Release Lineage

Blueprints permit users to publish a gadget's source code and configuration as a reusable template. A blueprint captures code and binding specifications without including private instance data like SQLite storage, live credentials, or chat history [docs/blueprints.md:3-33]().

### Data Architecture & Storage Layers
Blueprint data is partitioned across four tiers to separate authoritative persistence from high-performance public metadata delivery:

| Store | Entity / Key | Purpose |
| :--- | :--- | :--- |
| **Gadget DO** | `BlueprintGadgetRecord` | Authoritative record tracking code version and distribution status. |
| **User DO** | `BlueprintUserRecord` | Denormalized index allowing authors to manage their published blueprints. |
| **Workers KV** | `BLUEPRINTS` | Public-facing lookup for instantiation metadata and version resolution. |
| **R2 Bucket** | `BLUEPRINT_CONTENT` (`<id>/<version>`) | Binary storage of Yjs-encoded source code snapshots and git packfiles. |

Sources: [docs/blueprints.md:12-16](), [packages/workshop-backend/__tests__/blueprints.test.ts:39-112]()

### Blueprint Instantiation & Publishing Flow (Natural Language to Code Entity Space)

This diagram bridges the abstract blueprint concept to concrete code entities across `OverseerDurableObject` [packages/workshop-backend/__tests__/blueprints.test.ts:27-28](), `blueprint-archive.ts` [packages/workshop-backend/__tests__/blueprints.test.ts:16-18](), and `blueprint-release.ts` [packages/workshop-backend/__tests__/blueprints.test.ts:19-22]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserReq[""Publish/Instantiate Blueprint URL""] --> PublicRoute[""/blueprint/:id Routing""]
    end

    subgraph "CodeEntitySpace"
        PublicRoute --> KVLookup["BLUEPRINTS (WorkersKV Namespace)"]
        KVLookup --> OverseerImpl["OverseerDurableObject (overseer.ts)"]
        OverseerImpl --> ArchiveParser["parseBlueprintArchive() (blueprint-archive.ts)"]
        OverseerImpl --> ReleaseBuilder["buildReleasePack() (blueprint-release.ts)"]
        ReleaseBuilder --> R2Storage["BLUEPRINT_CONTENT (R2Bucket)"]
        ArchiveParser --> GitStore["GitStore.writeFilesAsCommit()"]
        GitStore --> SQLiteStorage["DO SQLite Storage (gadgets & bindings)"]
    end
```
Sources: [docs/blueprints.md:12-42](), [packages/workshop-backend/__tests__/blueprints.test.ts:16-28]()

### Releases and Lineage
Gadget and blueprint code versions are stored as git commits. `blueprint-release.ts` defines release packfiles and merge semantics [docs/blueprints.md:54-56](). Every commit lineage follows two primary rules [docs/blueprints.md:60-64]():
1. **First Parent Rule:** A commit's first parent is its own previous state. Every other parent is a merged dependency.
2. **Root Fallback:** A commit with merged parents always has a first parent of its own lineage, using an empty-tree root commit (`4b825dc642cb6eb9a060e54bf8d69288fbee4904`) [packages/workshop-backend/__tests__/blueprints.test.ts:62-64]() when no prior lineage exists.

Sources: [docs/blueprints.md:54-75](), [packages/workshop-backend/__tests__/blueprints.test.ts:19-64]()

---

## 2. The `.gadget` Archive Format

Blueprints and gadgets can be exported and imported as `.gadget` archive files [docs/blueprints.md:18](), governed by `fileTransfers.ts` [packages/workshop-frontend/src/fileTransfers.ts:1-12]() and `blueprint-archive.ts` [packages/workshop-backend/__tests__/blueprints.test.ts:16-18]().

### Binary Layout Structure
The `.gadget` container format is structured with a fixed header followed by JSON metadata and a gzipped Yjs update:

| Offset | Size | Type | Description |
| :--- | :--- | :--- | :--- |
| `0` | `8` bytes | Magic | `0xec2e2d3a2300e317` |
| `8` | `4` bytes | UInt32BE | Format version (`1`) |
| `12` | `4` bytes | UInt32BE | JSON metadata length |
| `16` | `8` bytes | UInt64BE | Raw content length (Yjs snapshot) |
| `24` | Variable | JSON | `BlueprintMetadata` payload |
| Variable | Variable | Binary | Gzipped Yjs V2 Snapshot Update |

Sources: [packages/workshop-frontend/src/fileTransfers.ts:1-12](), [packages/workshop-backend/__tests__/blueprints.test.ts:16-18]()

---

## 3. Output Formats & Bundled Blueprints

"Output Formats" are specialized blueprints bundled into the platform distribution [docs/blueprints.md:12-15](), providing core workspace capabilities like Docs, Slides, and Sheets [packages/bundled-blueprints/package.json:1-11]().

### Build Pipeline (`format-blueprints`)
Bundled blueprints reside in `packages/bundled-blueprints/blueprints/` and are processed as follows:
1. **Definitions:** Each output format defines its metadata and routes via its blueprint manifest [packages/bundled-blueprints/package.json:5-11]().
2. **Compilation:** `esbuild` bundles client and server entrypoints [packages/bundled-blueprints/package.json:25]().
3. **Installation:** The backend installer registers bundled records into Workers KV (`BLUEPRINTS`) and uploads binary archives to R2 (`BLUEPRINT_CONTENT`) [docs/blueprints.md:12-16]().

Sources: [docs/blueprints.md:12-16](), [packages/bundled-blueprints/package.json:1-31]()

---

## 4. Gadget Export Architecture & Remote Rendering

Gadgets support data export through configurable server streams or headless browser rendering modes [packages/workshop-backend/src/gadget-export.ts:1-20]().

### Server vs. Browser Export Modes
Gadgets expose an optional Worker entrypoint named `ExportHandler` [packages/workshop-backend/src/gadget-export.ts:6-7]().
* **Server Mode:** The gadget implements direct stream generation (such as CSV or XLSX serialization) via `exportServerFormat()` [packages/workshop-backend/src/gadget-export.ts:140-153]().
* **Browser Mode:** The runtime spins up a Puppeteer headless browser instance to capture high-fidelity HTML, PNG, JPEG, or PDF documents [packages/workshop-backend/src/browser-export.ts:1-16]().

Sources: [packages/workshop-backend/src/gadget-export.ts:1-20](), [packages/workshop-backend/src/browser-export.ts:1-16]()

### Puppeteer Browser Export Pipeline (Natural Language to Code Entity Space)

This diagram maps user export requests through the frontend `GadgetExportMenu` [packages/workshop-frontend/src/GadgetExportMenu.tsx:16-80]() down to the backend browser export executor `renderGadgetInBrowser` [packages/workshop-backend/src/browser-export.ts:1-20]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ExportClick[""User Clicks Export Format Dropdown""] --> MenuComp["GadgetExportMenu.tsx (React UI)"]
        MenuComp --> ClientInvoke["GadgetClient.export(formatId, chatId)"]
    end

    subgraph "CodeEntitySpace"
        ClientInvoke --> ServerExport["exportServerFormat() (gadget-export.ts)"]
        ServerExport --> BrowserExport["renderGadgetInBrowser() (browser-export.ts)"]
        BrowserExport --> PuppeteerLaunch["puppeteer.launch() & newPage()"]
        PuppeteerLaunch --> Transport["BrowserRpcTransport (CDP Evaluation)"]
        Transport --> DomSettled["waitForDomSettled() MutationObserver"]
        DomSettled --> PDFStream["page.createPDFStream() / Stream Pipeline"]
        PDFStream --> StreamLimit["limitExportStream(MAX_EXPORT_BYTES)"]
    end
```
Sources: [packages/workshop-frontend/src/GadgetExportMenu.tsx:16-80](), [packages/workshop-backend/src/gadget-export.ts:140-153](), [packages/workshop-backend/src/browser-export.ts:1-172]()

---
**Sources:**
- [docs/blueprints.md:1-110]()
- [packages/workshop-backend/src/blueprint-archive.js:1-10]()
- [packages/workshop-backend/src/blueprint-release.ts:1-50]()
- [packages/workshop-backend/src/gadget-export.ts:1-153]()
- [packages/workshop-backend/src/browser-export.ts:1-172]()
- [packages/workshop-frontend/src/GadgetExportMenu.tsx:1-146]()
- [packages/workshop-frontend/src/fileTransfers.ts:1-100]()
- [packages/workshop-backend/__tests__/blueprints.test.ts:1-112]()
- [packages/bundled-blueprints/package.json:1-31]()

---

# Page: Sharing, Collaboration & Observer Verification

# Sharing, Collaboration & Observer Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/blueprints.md](docs/blueprints.md)
- [docs/observers.md](docs/observers.md)
- [docs/sharing.md](docs/sharing.md)
- [packages/integration-tests/__tests__/observer-role-scope.test.ts](packages/integration-tests/__tests__/observer-role-scope.test.ts)
- [packages/integration-tests/__tests__/workshop-connections.test.ts](packages/integration-tests/__tests__/workshop-connections.test.ts)
- [packages/workshop-backend/__tests__/agent-calls.test.ts](packages/workshop-backend/__tests__/agent-calls.test.ts)
- [packages/workshop-backend/__tests__/blueprints.test.ts](packages/workshop-backend/__tests__/blueprints.test.ts)
- [packages/workshop-backend/__tests__/fixtures.ts](packages/workshop-backend/__tests__/fixtures.ts)
- [packages/workshop-backend/__tests__/git-migration-do.test.ts](packages/workshop-backend/__tests__/git-migration-do.test.ts)
- [packages/workshop-backend/__tests__/observer-exclude-scope.test.ts](packages/workshop-backend/__tests__/observer-exclude-scope.test.ts)
- [packages/workshop-backend/__tests__/observer-scope-restart.test.ts](packages/workshop-backend/__tests__/observer-scope-restart.test.ts)
- [packages/workshop-backend/__tests__/sharing.test.ts](packages/workshop-backend/__tests__/sharing.test.ts)
- [packages/workshop-backend/__tests__/spawned-agent-tools.test.ts](packages/workshop-backend/__tests__/spawned-agent-tools.test.ts)
- [packages/workshop-backend/src/sharing.ts](packages/workshop-backend/src/sharing.ts)
- [packages/workshop-backend/src/storage-schema/overseer-migrations.ts](packages/workshop-backend/src/storage-schema/overseer-migrations.ts)
- [packages/workshop-frontend/src/Activity.tsx](packages/workshop-frontend/src/Activity.tsx)
- [packages/workshop-frontend/src/ActivityNotifications.tsx](packages/workshop-frontend/src/ActivityNotifications.tsx)
- [packages/workshop-frontend/src/GadgetUseView.tsx](packages/workshop-frontend/src/GadgetUseView.tsx)
- [packages/workshop-frontend/src/ObserverConfigModal.test.tsx](packages/workshop-frontend/src/ObserverConfigModal.test.tsx)
- [packages/workshop-frontend/src/ObserverConfigModal.tsx](packages/workshop-frontend/src/ObserverConfigModal.tsx)
- [packages/workshop-frontend/src/OnboardingWizard.tsx](packages/workshop-frontend/src/OnboardingWizard.tsx)
- [packages/workshop-frontend/src/ShareModal.test.tsx](packages/workshop-frontend/src/ShareModal.test.tsx)
- [packages/workshop-frontend/src/ShareModal.tsx](packages/workshop-frontend/src/ShareModal.tsx)
- [packages/workshop-frontend/src/components/ConnectionChips.tsx](packages/workshop-frontend/src/components/ConnectionChips.tsx)
- [packages/workshop-frontend/src/homePromptFlow.test.tsx](packages/workshop-frontend/src/homePromptFlow.test.tsx)
- [packages/workshop-frontend/src/routes/gatekeepers.tsx](packages/workshop-frontend/src/routes/gatekeepers.tsx)
- [packages/workshop-frontend/src/routes/index.tsx](packages/workshop-frontend/src/routes/index.tsx)
- [plans/restricted-data-sharing.md](plans/restricted-data-sharing.md)

</details>



This leaf page explains the implementation of Cloudflare OS's sharing and collaboration system, detailing the collaborator permission graph (`SharingManager`), share-key mechanics, downstream dependency tracking, the Observer Verification protocol (`ensureObserver`), the restricted-data latch (`containsRestrictedData`), and scope-based workspace restart (`#restartIfSessionsAffected`).

---

## 1. Collaborator Permission Graph & Share Links

Sharing is managed by `SharingManager` in `packages/workshop-backend/src/sharing.ts` [packages/workshop-backend/src/sharing.ts:1-8](). It maintains a directed graph of permission edges to compute a user's effective role dynamically at every access check [packages/workshop-backend/src/sharing.ts:9-16]().

### Roles and Hierarchy
Roles are totally ordered (`build` > `use`) [packages/workshop-backend/src/sharing.ts:30-32]():
*   **`build`**: Full access to edit code, use the AI chat, manage bindings, and interact with the gadget UI [docs/sharing.md:14-14]().
*   **`use`**: Restricted access; can only render and interact with the gadget's deployed UI via `UseOverseerInterface` [docs/sharing.md:15-15](), throwing `Unauthorized` for code/chat operations [docs/sharing.md:30-31]().

### Lazy Revocation Model
Access is recomputed live during every `open()` call by evaluating reachability from the owner in the permission graph (`getEffectiveRole`) [packages/workshop-backend/src/sharing.ts:9-16](). Revoking a link or removing a collaborator severs the edge without mutating downstream nodes; users who lose all valid paths become unreachable and are denied at open time [packages/workshop-backend/src/sharing.ts:9-16]().

### Share Keys and HMAC Hashing
Share links encode a secret key in the URL as a `#share=<key>` fragment [docs/sharing.md:38-38](). The raw key is never stored server-side; instead, an HMAC-SHA-256 hash using a domain-separation constant (`SHARE_KEY_HMAC_KEY`) is stored in the `shareKeys` collection (`SharingStorage`) [packages/workshop-backend/src/sharing.ts:48-66](). Redeeming a key and opening the gadget happen atomically in a single RPC call (`openGadget`) [docs/sharing.md:43-45]().

Diagram: Permission Graph & Share Link Architecture (Natural Language to Code Entity Space)
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        Owner["Gadget Owner"]
        Collaborator["Collaborator (Build/Use)"]
        ShareLink["Share Link (#share=key)"]
    end

    subgraph CodeSpace["Code Entity Space"]
        SM["SharingManager (sharing.ts)"]
        CollabTable["SharingStorage.collaborators"]
        KeyTable["SharingStorage.shareKeys"]
        HashFn["hashShareKey() (HMAC-SHA-256)"]
        OpenMethod["OverseerDurableObject.open()"]
    end

    Owner -->|addCollaborator| SM
    Owner -->|createShareLink| SM
    SM -->|puts record| CollabTable
    SM -->|puts hash| KeyTable
    ShareLink -->|redeemShareKey| OpenMethod
    OpenMethod -->|validates hash via| HashFn
    HashFn -->|reads| KeyTable
    OpenMethod -->|computes effective role| SM
```
Sources: [packages/workshop-backend/src/sharing.ts:58-66](), [packages/workshop-backend/src/sharing.ts:126-132](), [docs/sharing.md:38-44]().

---

## 2. Observer Verification Protocol

The Observer Verification protocol ensures that when a gadget is shared, collaborators cannot view data they lack direct access to [docs/observers.md:3-12]().

### Verification Flow
1.  **Scope Identification**: The overseer determines which gatekeepers fall into the collaborator's role scope via `#inScopeGatekeepers` [docs/observers.md:78-81]().
2.  **Verifier Minting**: The observer's `UserDurableObject` mints an opaque `GatekeeperUserVerifier` via `getVerifier()`, preventing the overseer from seeing raw vendor credentials [docs/observers.md:49-53]().
3.  **Gatekeeper Check**: The overseer invokes `Gatekeeper.addObserver(verifier, observations)` [docs/observers.md:43-47](). The gatekeeper unwraps the verifier and validates the user against its native ACLs [docs/observers.md:49-53]().
4.  **Re-verification on Open**: `ensureObserver` re-runs verification on every open [packages/workshop-backend/src/overseer.ts]() (see `packages/workshop-backend/__tests__/observer-verification-failure.test.ts`) [packages/workshop-backend/__tests__/observer-verification-failure.test.ts:1-92]().

Diagram: Observer Verification Sequence Flow
```mermaid
sequenceDiagram
    participant Client as Frontend (ObserverConfigModal.tsx)
    participant Overseer as OverseerDurableObject (overseer.ts)
    participant UserDO as UserDurableObject (User DO)
    participant Gatekeeper as GatekeeperFacet (gatekeeper.ts)

    Client->>Overseer: openGadget(id, shareKey, callback)
    Overseer->>Overseer: ensureObserver(profileId, clientUser)
    Overseer->>UserDO: getVerifier(accountId)
    UserDO-->>Overseer: GatekeeperUserVerifier (opaque)
    Overseer->>Gatekeeper: addObserver(verifier, historicalObservations)
    Gatekeeper->>Gatekeeper: Unwrap & check vendor ACLs
    alt Validation Passes
        Gatekeeper-->>Overseer: Success
        Overseer-->>Client: Open Successful
    else Validation Fails / Expired
        Gatekeeper-->>Overseer: Throws Error
        Overseer->>Client: ObserverConfigCallback.configure() [Re-prompt]
    end
```
Sources: [docs/observers.md:40-58](), [packages/workshop-frontend/src/ObserverConfigModal.tsx:21-25](), [packages/workshop-backend/__tests__/observer-verification-failure.test.ts:46-92]().

---

## 3. Restricted-Data Latch & Downstream Tracking

When a gadget reads sensitive information, gatekeepers emit an observation flagged with `containsRestrictedData` (`ObservationDescription.containsRestrictedData`) [docs/observers.md:35-39]().

### The Restricted Latch
*   **Latch Behavior**: Once an observation containing restricted data is authorized via `authorizeObservation()` in `overseer.ts`, a workspace latch is engaged [docs/observers.md:35-39]().
*   **Admission Enforcement**: Unlike an all-or-nothing sharing lockout, restricted data requires strict admission [plans/restricted-data-sharing.md:5-9](). Every collaborator must pass the producer gatekeeper's `addObserver()` check during `open()` [plans/restricted-data-sharing.md:39-43]().
*   **Storage Mapping**: Typed-storage maps `containsRestrictedData` using the legacy storage key `{storageKey: "prohibitAllSharing"}` to avoid unlatching existing databases [plans/restricted-data-sharing.md:34-38]().

Diagram: Restricted Data Latch Architecture (Natural Language to Code Entity Space)
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        SensitiveRead["Agent Reads Sensitive Resource"]
        CollaboratorOpen["Collaborator Opens Gadget"]
    end

    subgraph CodeSpace["Code Entity Space"]
        AuthObs["OverseerDurableObject.authorizeObservation()"]
        LatchStore["typed-storage (containsRestrictedData)"]
        EnsureObs["OverseerDurableObject.ensureObserver()"]
        GatekeeperCheck["Gatekeeper.addObserver()"]
    end

    SensitiveRead -->|invokes| AuthObs
    AuthObs -->|latches state| LatchStore
    CollaboratorOpen -->|triggers| EnsureObs
    EnsureObs -->|verifies against| GatekeeperCheck
    GatekeeperCheck -->|rejects unverified user| CollaboratorOpen
```
Sources: [docs/observers.md:33-39](), [plans/restricted-data-sharing.md:34-38](), [packages/workshop-backend/__tests__/restricted-observation-latch.test.ts]()

---

## 4. Session Scope Restart

Because authorization and observer verification run exclusively during `open()`, widening a collaborator's verification scope (e.g., binding a new connection or enabling a hook) would leave active sessions holding unverified access [plans/restricted-data-sharing.md:85-91]().

### Scope Widening and Abort Flow
When verification scope widens:
1.  The overseer invokes `#restartIfSessionsAffected()` [docs/observers.md:100-100]().
2.  If any collaborator sessions of the affected role are live, `scheduleAccessRestart()` schedules an abort of the Durable Object [packages/workshop-backend/__tests__/observer-scope-restart.test.ts:1-12]().
3.  The DO reset terminates all active WebSockets, forcing clients to re-connect, re-open, and re-verify against the expanded scope [packages/workshop-backend/__tests__/observer-scope-restart.test.ts:1-12](). If no collaborator sessions are live, the restart is bypassed [plans/restricted-data-sharing.md:85-91]().

Diagram: Session Scope Restart Flow
```mermaid
sequenceDiagram
    participant Owner as Gadget Owner / Builder
    participant Overseer as OverseerDurableObject (overseer.ts)
    participant ScopeChecker as #inScopeGatekeepers()
    participant SessionManager as #restartIfSessionsAffected()
    participant Client as Live Collaborator WebSocket

    Owner->>Overseer: addGatekeeper() or bindConnection()
    Overseer->>ScopeChecker: Evaluate role-scoped gatekeepers
    ScopeChecker-->>Overseer: Scope widened (new connection added)
    Overseer->>SessionManager: Check active collaborator sessions
    alt Live Sessions Exist
        SessionManager->>Overseer: scheduleAccessRestart(reason)
        Overseer->>Client: Abort WebSocket connection
        Client->>Overseer: Re-open & Re-verify against new scope
    else No Active Sessions
        Overseer->>Overseer: Skip abort (no sessions to sever)
    end
```
Sources: [packages/workshop-backend/__tests__/observer-scope-restart.test.ts:1-12](), [plans/restricted-data-sharing.md:85-91](), [docs/observers.md:100-100]().

---

## 5. Frontend UI Integration

The frontend exposes collaboration features across several React components:

*   **`ShareModal`**: Located in `packages/workshop-frontend/src/ShareModal.tsx`, manages collaborator lists, role adjustments (`build` vs `use`), and share-link minting/revocation [docs/sharing.md:36-39](), [docs/sharing.md:69-81]().
*   **`ObserverConfigModal`**: Located in `packages/workshop-frontend/src/ObserverConfigModal.tsx`, handles automatic prompting when an open() call encounters missing or expired observer accounts, integrating with `AuthenticatedApi.subscribeConnectedAccounts` [docs/observers.md:68-75](), [packages/workshop-frontend/src/ObserverConfigModal.tsx:111-112]().
*   **`GadgetUseView`**: Located in `packages/workshop-frontend/src/GadgetUseView.tsx`, renders a headless viewer for `use` collaborators, omitting the code editor and chat sidebar while rendering the UI bundle [docs/sharing.md:15-15](), [docs/sharing.md:30-31]().

Sources: [docs/sharing.md:36-81](), [docs/observers.md:68-75](), [packages/workshop-frontend/src/ShareModal.tsx:1-16](), [packages/workshop-frontend/src/ObserverConfigModal.tsx:15-25](), [packages/workshop-frontend/src/GadgetUseView.tsx:20-42]().

---

# Page: Supporting Backend Infrastructure

# Supporting Backend Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/gatekeeper-google/__tests__/drive-session.test.ts](packages/gatekeeper-google/__tests__/drive-session.test.ts)
- [packages/gatekeeper-kit/__tests__/observers.test.ts](packages/gatekeeper-kit/__tests__/observers.test.ts)
- [packages/integration-tests/__tests__/workshop-use-role.test.ts](packages/integration-tests/__tests__/workshop-use-role.test.ts)
- [packages/observability/__tests__/tracing.test.ts](packages/observability/__tests__/tracing.test.ts)
- [packages/observability/package.json](packages/observability/package.json)
- [packages/observability/src/tracing.ts](packages/observability/src/tracing.ts)
- [packages/observability/vitest.config.ts](packages/observability/vitest.config.ts)
- [packages/typed-storage/__tests__/index.test.ts](packages/typed-storage/__tests__/index.test.ts)
- [packages/typed-storage/src/index.ts](packages/typed-storage/src/index.ts)
- [packages/workshop-backend/__integration__/open-gadget-rpc.test.ts](packages/workshop-backend/__integration__/open-gadget-rpc.test.ts)
- [packages/workshop-backend/__tests__/agent-retry.test.ts](packages/workshop-backend/__tests__/agent-retry.test.ts)
- [packages/workshop-backend/__tests__/chat-cache-warming.test.ts](packages/workshop-backend/__tests__/chat-cache-warming.test.ts)
- [packages/workshop-backend/__tests__/chat-changes.test.ts](packages/workshop-backend/__tests__/chat-changes.test.ts)
- [packages/workshop-backend/__tests__/loop-limit-restart.test.ts](packages/workshop-backend/__tests__/loop-limit-restart.test.ts)
- [packages/workshop-backend/__tests__/response-target.ts](packages/workshop-backend/__tests__/response-target.ts)
- [packages/workshop-backend/src/chat-cache-warming.ts](packages/workshop-backend/src/chat-cache-warming.ts)
- [packages/workshop-backend/src/do-retry.ts](packages/workshop-backend/src/do-retry.ts)
- [packages/workshop-backend/src/observability.ts](packages/workshop-backend/src/observability.ts)
- [packages/workshop-frontend/src/ChatInterface.blueprintProposal.test.tsx](packages/workshop-frontend/src/ChatInterface.blueprintProposal.test.tsx)

</details>



## Purpose and Scope
This page covers the supporting backend infrastructure components of Cloudflare OS. These packages and modules provide type-safe durable storage (`typed-storage`), ambient logging and observability (`observability.ts`), cache warming (`chat-cache-warming.ts`), Durable Object retry and reset handling (`do-retry.ts`), client error reporting, external message gateway interfaces, and feature flag resolution.

---

## Typed Storage (`typed-storage`)

`typed-storage` provides a type-safe abstraction over the Cloudflare Durable Object Storage API (`DurableObjectStorage`). It defines strongly typed collections, unique/non-unique secondary indexes, singletons, and transactional wrappers.

### Key Classes and Interfaces
*   **`Collection<T>`**: Manages records of type `T` addressed by primary keys [packages/typed-storage/src/index.ts:134-152]().
*   **`UniqueIndex<T, Key>`**: Enforces that each derived key maps to exactly one record [packages/typed-storage/src/index.ts:60-72]().
*   **`NonUniqueIndex<T, Key, PK>`**: Allows multiple records to map to a single key, ordered by primary key [packages/typed-storage/src/index.ts:75-103]().
*   **`Singleton<T>`**: Manages a single persistent value at a fixed storage key [packages/typed-storage/src/index.ts:158-164]().
*   **`TypedStorage`**: Exposes transaction boundaries via `transaction()` [packages/typed-storage/src/index.ts:166-168]().

Title: Typed Storage Code Entity Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        TS["Typed Storage Layer"]
        Coll["Collections & Indexes"]
    end
    subgraph "Code Entity Space [packages/typed-storage]"
        CTS["createTypedStorage"]
        CDEF["collection()"]
        SDEF["singleton()"]
        TX["TypedStorage.transaction()"]
    end
    subgraph "Underlying Runtime"
        DOS["DurableObjectStorage"]
        KV["DurableObjectStorage.kv"]
    end
    TS --> CTS
    Coll --> CDEF
    Coll --> SDEF
    CTS --> TX
    TX --> DOS
    CDEF --> KV
    SDEF --> KV
```
Sources: [packages/typed-storage/src/index.ts:1-183](), [packages/typed-storage/__tests__/index.test.ts:1-82]()

---

## Observability, Logging, and Chat Cache Warming

The backend implements structured logging and telemetry atop `@gadgets/backend-utils`.

### Observability Fields & Loggers
*   **`WorkshopObservabilityFields`**: Defines strongly-typed logging attributes including `accountId`, `gadgetId`, `chatId`, `durationMs`, and `costUsd` [packages/workshop-backend/src/observability.ts:4-54]().
*   **`obsContext`**: Ambient context tracking execution scope across asynchronous boundaries [packages/workshop-backend/src/observability.ts:57]().
*   **`createWorkshopLogger(component)`**: Creates a component-scoped logger bound to the backend vocabulary [packages/workshop-backend/src/observability.ts:60-62]().

### Chat Cache Warmer
*   **`ChatCacheWarmer`**: Keeps model provider prompts warm in memory during active chat viewing sessions by sending low-cost resend pings before cache expiration [packages/workshop-backend/src/chat-cache-warming.ts:56-70]().
*   **`ChatCacheWarmer.view(chatId)`**: Registers an active viewer and returns a cleanup function invoked on disconnect [packages/workshop-backend/src/chat-cache-warming.ts:72-87]().
*   **`ChatCacheWarmer.start(chatId, request, modelId)`**: Schedules periodic ping intervals to prevent cache eviction [packages/workshop-backend/src/chat-cache-warming.ts:93-101]().

Sources: [packages/workshop-backend/src/observability.ts:1-62](), [packages/workshop-backend/src/chat-cache-warming.ts:1-165]()

---

## Durable Object Retry and Reset Recovery (`do-retry.ts`)

Durable Objects can experience incarnation resets due to storage timeouts or infrastructure reassignments. `do-retry.ts` provides predicates and wrappers to handle these failures gracefully.

### Key Functions
*   **`isDoResetError(e)`**: Checks if an error indicates a DO reset or lost connection (`durableObjectReset` or `retryable`) [packages/workshop-backend/src/do-retry.ts:27-31]().
*   **`isLoopLimitError(e)`**: Detects subrequest depth limit exhaustion ("Subrequest depth limit exceeded...") [packages/workshop-backend/src/do-retry.ts:44-47]().
*   **`wrapDoStubForTelemetry(stub, log, onRejection)`**: Proxies a DO stub to intercept rejections, emitting `user_do.reset.surfaced` telemetry logs [packages/workshop-backend/src/do-retry.ts:56-90]().
*   **`shouldRetryAfterReset(e)`**: Determines if a failed replay-safe call is eligible for retry [packages/workshop-backend/src/do-retry.ts:103-108]().
*   **`retryOnDoReset(callWithFreshStub, log)`**: Retries a pure read operation once with jitter after a DO reset [packages/workshop-backend/src/do-retry.ts:117-124]().

Title: DO Retry and Reset Recovery Code Entity Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        ResetDet["DO Reset Detection"]
        StubProxy["Telemetry Stub Wrapper"]
        RetryLogic["Safe Read Retrier"]
    end
    subgraph "Code Entity Space [packages/workshop-backend/src/do-retry.ts]"
        IDR["isDoResetError"]
        ILL["isLoopLimitError"]
        WST["wrapDoStubForTelemetry"]
        SRR["shouldRetryAfterReset"]
        ROR["retryOnDoReset"]
    end
    ResetDet --> IDR
    ResetDet --> ILL
    StubProxy --> WST
    RetryLogic --> SRR
    RetryLogic --> ROR
    ROR --> SRR
    WST --> IDR
```
Sources: [packages/workshop-backend/src/do-retry.ts:1-129]()

---

## Client Error Reporting

The client error reporting pipeline captures unhandled exceptions and React render errors in the SPA and forwards them securely to the backend diagnostic reporter.

### Architecture and Flow
1.  **Browser Capture**: `createBrowserErrorReporter` throttles duplicate errors per tab, extracts stack frames, attaches browser facts, and sends reports to `/api/client-errors` [packages/workshop-frontend/src/errorReporting.ts:67-133]().
2.  **Backend Ingestion**: `handleClientErrorRequest` verifies request method, origin, and JSON content-type, checks rate limits via `FRONTEND_ERROR_RATE_LIMITER`, normalizes the report, and dispatches it via `FRONTEND_ERROR_REPORTER` [packages/workshop-backend/src/client-errors.ts:92-154]().

Title: Client Error Reporting Pipeline Code Flow
```mermaid
graph TD
    subgraph "Frontend Space [packages/workshop-frontend]"
        BER["createBrowserErrorReporter"]
        TRS["reportSerialized"]
    end
    subgraph "Backend Space [packages/workshop-backend]"
        HCR["handleClientErrorRequest"]
        RL["FRONTEND_ERROR_RATE_LIMITER"]
        REP["FRONTEND_ERROR_REPORTER"]
    end
    BER -->|calls| TRS
    TRS -->|POST /api/client-errors| HCR
    HCR -->|limiter.limit| RL
    HCR -->|reporter.report| REP
```
Sources: [packages/workshop-backend/src/client-errors.ts:1-154](), [packages/workshop-frontend/src/errorReporting.ts:1-133](), [packages/workshop-backend/__tests__/client-errors.test.ts:1-176]()

---

## External Message Gateway

The `ExternalMessageGateway` interface allows external chat bots and message workers to submit prompts into the Workshop backend [packages/workshop-shared/src/external-message-gateway.ts:50-54]().

### Submission Contract
*   **`SubmitExternalMessageInput`**: Encapsulates `callerEmail`, `gadgetKey`, `chatKey`, `messageKey`, `gadgetTitle`, `prompt`, and a persistent `chatGatewayRpcTarget` [packages/workshop-shared/src/external-message-gateway.ts:18-36]().
*   **`ChatGatewayRpcTarget`**: An RPC target exposed by the gateway that receives completed responses via `onGadgetResponse` [packages/workshop-shared/src/external-message-gateway.ts:8-15]().

Sources: [packages/workshop-shared/src/external-message-gateway.ts:1-54]()

---

## Feature Flags

The feature flag subsystem dynamically toggles UI capabilities and backend features based on user identity and environment configuration.

### Resolution Logic
*   **Development Mode**: If `env.DEV` is active, development flag defaults are returned directly.
*   **Production Evaluation**: Flags are evaluated against the `FLAGS` service binding using user-specific contexts.
*   **Fallback Handling**: If bindings are missing or evaluation throws an error, the system safely reverts to `DEFAULT_UI_FEATURE_FLAGS`.

Sources: [packages/workshop-backend/src/observability.ts:1-52](), [packages/workshop-shared/src/external-message-gateway.ts:1-54]()

---

# Page: Notifications & Push Delivery

# Notifications & Push Delivery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/notifications.md](docs/notifications.md)
- [packages/workshop-backend/__tests__/notifications.test.ts](packages/workshop-backend/__tests__/notifications.test.ts)
- [packages/workshop-backend/src/deployment-config.ts](packages/workshop-backend/src/deployment-config.ts)
- [packages/workshop-backend/src/env.d.ts](packages/workshop-backend/src/env.d.ts)
- [packages/workshop-backend/src/notification-service.ts](packages/workshop-backend/src/notification-service.ts)
- [packages/workshop-frontend/public/sw.js](packages/workshop-frontend/public/sw.js)
- [packages/workshop-frontend/src/GadgetEditor.blueprintUpdate.test.tsx](packages/workshop-frontend/src/GadgetEditor.blueprintUpdate.test.tsx)
- [packages/workshop-frontend/src/SettingsPage.tsx](packages/workshop-frontend/src/SettingsPage.tsx)
- [packages/workshop-frontend/src/components/AppShell/CommandPalette.tsx](packages/workshop-frontend/src/components/AppShell/CommandPalette.tsx)
- [packages/workshop-frontend/src/components/AppShell/SidebarGadgetRow.tsx](packages/workshop-frontend/src/components/AppShell/SidebarGadgetRow.tsx)
- [packages/workshop-frontend/src/components/AppShell/SidebarWorkspaces.tsx](packages/workshop-frontend/src/components/AppShell/SidebarWorkspaces.tsx)
- [packages/workshop-frontend/src/components/GadgetList.tsx](packages/workshop-frontend/src/components/GadgetList.tsx)
- [packages/workshop-frontend/src/features/notifications/BrowserPushBridge.test.tsx](packages/workshop-frontend/src/features/notifications/BrowserPushBridge.test.tsx)
- [packages/workshop-frontend/src/features/notifications/BrowserPushBridge.tsx](packages/workshop-frontend/src/features/notifications/BrowserPushBridge.tsx)
- [packages/workshop-frontend/src/features/notifications/NotificationBridge.test.tsx](packages/workshop-frontend/src/features/notifications/NotificationBridge.test.tsx)
- [packages/workshop-frontend/src/features/notifications/NotificationBridge.tsx](packages/workshop-frontend/src/features/notifications/NotificationBridge.tsx)
- [packages/workshop-frontend/src/features/notifications/visibleChat.ts](packages/workshop-frontend/src/features/notifications/visibleChat.ts)
- [packages/workshop-frontend/src/routes/__root.tsx](packages/workshop-frontend/src/routes/__root.tsx)
- [packages/workshop-frontend/src/routes/outputs.tsx](packages/workshop-frontend/src/routes/outputs.tsx)
- [packages/workshop-frontend/src/useAuth.ts](packages/workshop-frontend/src/useAuth.ts)

</details>



## Purpose & Scope

The notifications and push delivery subsystem of Cloudflare OS provides a secure, platform-level notification channel bridging background agent milestones (`taskCompleted`) and interactive prompts (`permissionRequested`) to users across multiple devices—including native mobile applications via APNs and desktop/mobile web browsers via Web Push. 

As detailed in `docs/notifications.md`, the architecture maintains a strict security boundary: customer installations do not store raw push tokens or third-party OAuth provider credentials. Instead, communication with the Cloudflare-operated central notification service is cryptographically signed using an installation-specific ECDSA P-256 private key, operating solely on opaque subscription IDs and standardized, typed templates.

---

## 1. Core Architecture & Security Model

The backend notification pipeline relies on several environment variables injected into the workshop backend. These configuration bindings and cryptographic parameters are declared in `packages/workshop-backend/src/env.d.ts`:

- `NOTIFICATION_SERVICE_URL`: Origin URL of the Cloudflare notification service [`packages/workshop-backend/src/env.d.ts:41-41`]().
- `CFOS_INSTALL_ID`: Central installation identity [`packages/workshop-backend/src/env.d.ts:42-42`]().
- `CFOS_INSTALL_KEY_ID`: Active signing-key generation ID [`packages/workshop-backend/src/env.d.ts:43-43`]().
- `CFOS_INSTALL_PRIVATE_KEY`: Base64-encoded PKCS#8 P-256 private key used for signing outbound requests [`packages/workshop-backend/src/env.d.ts:44-44`]().
- `NOTIFICATION_WEB_PUSH_PUBLIC_KEY`: VAPID public key used by browsers to establish Web Push subscriptions [`packages/workshop-backend/src/env.d.ts:47-47`]().

### Diagram: Registration & Code Entity Mapping

The following diagram bridges natural language requirements to the concrete code entities handling device registration and cryptographic request signing.

```mermaid
flowchart TD
    subgraph Frontend["Workshop Frontend"]
        BrowserPushBridge["BrowserPushBridge.tsx"]
        NotificationBridge["NotificationBridge.tsx"]
    end

    subgraph Backend["Workshop Backend"]
        UserDO["UserDurableObject (user.ts)"]
        NotificationService["notification-service.ts"]
    end

    subgraph Central["Central Notification Service"]
        Endpoint["POST /v1/subscriptions"]
        Registry["Subscription Directory"]
    end

    BrowserPushBridge -->|"registerNotificationDevice()"| UserDO
    NotificationBridge -->|"registerNotificationDevice()"| UserDO
    UserDO -->|"registerDevice(env, registration)"| NotificationService
    NotificationService -->|"signedPost() with x-cfos-* headers"| Endpoint
    Endpoint -->|"Stores device key & subscription ID"| Registry
```

*Sources: [docs/notifications.md:13-48](), [packages/workshop-backend/src/notification-service.ts:72-94](), [packages/workshop-backend/src/env.d.ts:38-47]() *

---

## 2. Backend Notification Service Client

The backend client implementation in `packages/workshop-backend/src/notification-service.ts` encapsulates request signing and API communication with the central service.

### Key Functions and Protocol

1. **`signedPost`**: Constructs canonical signing strings using `CFOS1` protocol headers (`x-cfos-install-id`, `x-cfos-key-id`, `x-cfos-timestamp`, `x-cfos-nonce`, `x-cfos-content-digest`, and `x-cfos-signature`) computed over SHA-256 message digests and P-256 ECDSA signatures [`packages/workshop-backend/src/notification-service.ts:21-61`]().
2. **`registerDevice`**: Exchanges native app device registration IDs or browser `WebPushSubscription` objects for a canonical install-bound subscription ID and device key [`packages/workshop-backend/src/notification-service.ts:72-94`]().
3. **`deliver`**: Dispatches structured notification payloads (`task_completed`, `permission_requested`) containing thread titles bounded to 96 UTF-16 units and deep links (`/workspace/{workspaceId}?chat={chatId}&showChat=true`) [`packages/workshop-backend/src/notification-service.ts:100-119`]().

```typescript
// Example from packages/workshop-backend/src/notification-service.ts showing bounded thread titles
function threadTitle(title: string): string | undefined {
  let bounded = "";
  for (let character of title.replace(/\s+/gu, " ").trim()) {
    if (bounded.length + character.length > 96) break;
    bounded += character;
  }
  return bounded.trimEnd() || undefined;
}
```

*Sources: [packages/workshop-backend/src/notification-service.ts:1-119](), [docs/notifications.md:1-60]()*

---

## 3. Browser Push Bridge & Service Worker

The frontend runtime integrates push capabilities via React components mounted in the root application router (`packages/workshop-frontend/src/routes/__root.tsx`) [`packages/workshop-frontend/src/routes/__root.tsx:17-18`]().

### Diagram: Delivery & Client Fallback Flow

```mermaid
flowchart TD
    subgraph Agent["Backend Agent"]
        TaskComplete["Task Completed / Permission Requested"]
    end

    subgraph UserDO["User Durable Object"]
        CheckTabs["Check Visible Browser Tabs"]
    end

    subgraph Central["Central Notification Service"]
        DeliverAPI["POST /v1/deliveries"]
        Audit["Deduplication & Rate Limiting"]
    end

    subgraph ClientDevices["Client Devices"]
        VisibleTab["Visible Browser Client"]
        WebPushService["WebPush / Service Worker sw.js"]
        APNSDevice["APNs Native App"]
    end

    TaskComplete --> UserDO
    UserDO -->|"Visible client first (3s timeout)"| VisibleTab
    VisibleTab -.->|"Acknowledged"| UserDO
    UserDO -- "Fallback if unacknowledged" --> DeliverAPI
    DeliverAPI --> Audit
    Audit --> WebPushService
    Audit --> APNSDevice
```

*Sources: [docs/notifications.md:87-122](), [packages/workshop-frontend/src/routes/__root.tsx:17-18]() *

### Component Roles

- **`NotificationBridge`**: Synchronizes active connection states and manages user-level notification preferences.
- **`BrowserPushBridge`**: Handles browser push subscription lifecycle, interacting with the VAPID public key exposed via `ServerConfig.webPushPublicKey` [`packages/workshop-backend/src/deployment-config.ts:67-67`]().
- **`sw.js`**: Service worker script running in `packages/workshop-frontend/public/sw.js` that intercepts push events and presents system notifications to the user.

*Sources: [packages/workshop-frontend/src/routes/__root.tsx:131-132](), [packages/workshop-backend/src/deployment-config.ts:47-70](), [docs/notifications.md:61-86]() *

---

## 4. Notification Routing, Muting & Chat Integration

Users can configure notification behavior per workspace or globally. Muting rules (`NotificationMute`) control when alerts are suppressed.

### UI Integration Points

- **`NotificationSettings`**: Manages account-level notification preferences inside `packages/workshop-frontend/src/SettingsPage.tsx` [`packages/workshop-frontend/src/SettingsPage.tsx:11-11`]().
- **`WorkspaceNotificationsMenu`**: Renders per-workspace mute/unmute dropdown options across lists and sidebar rows (`packages/workshop-frontend/src/components/GadgetList.tsx`, `packages/workshop-frontend/src/components/AppShell/SidebarGadgetRow.tsx`) [`packages/workshop-frontend/src/components/GadgetList.tsx:164-165](), [packages/workshop-frontend/src/components/AppShell/SidebarGadgetRow.tsx:137-141`]().

| UI Component File | Role in Notifications |
| :--- | :--- |
| `packages/workshop-frontend/src/SettingsPage.tsx` | Hosts `NotificationSettings` for profile configuration. |
| `packages/workshop-frontend/src/components/GadgetList.tsx` | Integrates `WorkspaceNotificationsMenu` into workspace card dropdowns. |
| `packages/workshop-frontend/src/components/AppShell/SidebarGadgetRow.tsx` | Displays mute indicators (`BellSlash`) and configuration triggers in the app sidebar. |

*Sources: [packages/workshop-frontend/src/SettingsPage.tsx:1-12](), [packages/workshop-frontend/src/components/GadgetList.tsx:160-166](), [packages/workshop-frontend/src/components/AppShell/SidebarGadgetRow.tsx:98-100]()*

---

## 5. Testing Infrastructure

Notification signing and delivery error handling are covered by automated unit tests in `packages/workshop-backend/__tests__/notifications.test.ts`.

```typescript
// Example test validation pattern from packages/workshop-backend/__tests__/notifications.test.ts
it.each([
  ["taskCompleted", "task_completed"],
  ["permissionRequested", "permission_requested"],
] as const)("signs a %s delivery the service accepts", async (kind, type) => {
  let fetcher = stubService();
  await deliver(installEnv, SUBSCRIPTION_ID, { ...NOTIFICATION, kind });
  let [url, init] = fetcher.mock.calls[0];
  let headers = new Headers(init?.headers);
  expect(String(url)).toBe("https://notifications.example.test/v1/deliveries");
  expect(headers.get("x-cfos-install-id")).toBe(INSTALL.CFOS_INSTALL_ID);
  expect(headers.get("x-cfos-key-id")).toBe(INSTALL.CFOS_INSTALL_KEY_ID);
});
```

*Sources: [packages/workshop-backend/__tests__/notifications.test.ts:74-108]()*

---

# Page: Gatekeeper System

# Gatekeeper System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/gatekeeper-email/README.md](packages/gatekeeper-email/README.md)
- [packages/gatekeeper-email/src/email.ts](packages/gatekeeper-email/src/email.ts)
- [packages/gatekeeper-email/wrangler.jsonc](packages/gatekeeper-email/wrangler.jsonc)
- [packages/gatekeeper-github/src/github.ts](packages/gatekeeper-github/src/github.ts)
- [packages/gatekeeper-github/wrangler.jsonc](packages/gatekeeper-github/wrangler.jsonc)
- [packages/gatekeeper-google/cloudflare.config.ts](packages/gatekeeper-google/cloudflare.config.ts)
- [packages/gatekeeper-google/src/google.ts](packages/gatekeeper-google/src/google.ts)
- [packages/gatekeeper-google/wrangler.jsonc](packages/gatekeeper-google/wrangler.jsonc)
- [packages/workshop-backend/src/analytics.ts](packages/workshop-backend/src/analytics.ts)
- [packages/workshop-backend/wrangler.jsonc](packages/workshop-backend/wrangler.jsonc)
- [packages/workshop-shared/src/gatekeeper.ts](packages/workshop-shared/src/gatekeeper.ts)
- [scripts/release/testdata/golden-manifest.json](scripts/release/testdata/golden-manifest.json)
- [wrangler.jsonc](wrangler.jsonc)

</details>



The Gatekeeper system is the capability framework of Cloudflare OS. It provides a standardized interface for the Workshop to interact with external services (e.g., Google Workspace, GitHub, Slack) while maintaining a strict security boundary. Gatekeepers translate high-level agent intents into specific API actions, manage user credentials, and implement the human-in-the-loop approval pattern.

## High-Level Architecture

Gatekeepers are deployed as independent Workers applications that communicate with the Workshop via Cap'n Web RPC [packages/workshop-shared/src/gatekeeper.ts:14-17](). This isolation ensures that sensitive credentials (like OAuth tokens) never leave the Gatekeeper's environment.

The system follows a three-tier hierarchy of RPC interfaces:

| Tier | Interface | Responsibility |
| :--- | :--- | :--- |
| **Vendor** | `GatekeeperVendor` | Global metadata, account discovery, and starting the OAuth/connection flow [packages/workshop-shared/src/gatekeeper.ts:38-80](). |
| **User** | `GatekeeperUser` | Manages a specific user's identity and their granted resources for a service. |
| **Instance** | `Gatekeeper` | The active session used by an AI agent or Gadget to perform actions and read data. |

Sources: [packages/workshop-shared/src/gatekeeper.ts:14-80]()

### Entity Mapping: Logic to Code

The following diagram maps the conceptual "Natural Language" entities used by users to the specific "Code Space" entities and files that implement them.

**Diagram: Gatekeeper Entity Mapping**
```mermaid
graph TD
  subgraph "Natural Language Space"
    A["'The Google Connector'"]
    B["'My Connected Google Account'"]
    C["'The Agent's Access to my Gmail'"]
  end

  subgraph "Code Entity Space"
    A_C["GatekeeperVendor"]
    B_C["UserAccount"]
    C_C["GatekeeperSession"]

    A_F["google.ts"]
    B_F["UserAccount class"]
    C_F["GmailSession"]
  end

  A -- "Implemented by" --> A_C
  A_C -- "Defined in" --> A_F
  
  B -- "State managed by" --> B_C
  B_C -- "Defined in" --> A_F
  
  C -- "Capability via" --> C_C
  C_C -- "Logic in" --> C_F
```
Sources: [packages/workshop-shared/src/gatekeeper.ts:38-80](), [packages/gatekeeper-google/src/google.ts:1-40]()

## Core Concepts

### The Approval Queue Pattern
To prevent agents from performing unauthorized actions (like sending an email or deleting a repo), Gatekeepers use an **Approval Queue**.
1. **Submit**: The agent submits a proposed change.
2. **Review**: The action appears in the Workshop UI for the user to "Approve" or "Reject".
3. **Apply**: If approved, the Workshop executes the real API call.

Sources: [packages/workshop-shared/src/gatekeeper.ts:1-18]()

### Observer Strategies
Gatekeepers provide "Observations" to the agent to describe the state of external resources, using polling, webhook-driven updates (such as `EmailHook` in `packages/gatekeeper-email/src/email.ts:8-10]`), or snapshot sync protocols to keep agent context synchronized.

Sources: [packages/workshop-shared/src/gatekeeper.ts:1-18](), [packages/gatekeeper-email/src/email.ts:8-10]()

### Resource Configurator
When a user grants a Gadget access to a specific resource (e.g., a specific Google Doc or Email Mailbox like `EmailMailboxConfiguratorUI` in `packages/gatekeeper-email/src/email.ts:117-133]`), the Gatekeeper provides a configurator frame to browse and select resources directly within the service's own UI context.

Sources: [packages/workshop-shared/src/gatekeeper.ts:1-18](), [packages/gatekeeper-email/src/email.ts:117-133]()

## Integration Flow

The following diagram illustrates how a Gatekeeper integrates with the Workshop Backend and the Agent.

**Diagram: Gatekeeper Integration Flow**
```mermaid
sequenceDiagram
    participant A as "AIAgent"
    participant W as "OverseerDurableObject"
    participant G as "GatekeeperVendor"
    participant S as "ExternalAPI"

    A->>W: "executeTool(gmail.send_email, params)"
    W->>G: "submitAction(actionData)"
    G-->>W: "actionId (Pending)"
    W-->>A: "Action pending user approval"
    Note over W,G: "User clicks 'Approve' in UI"
    W->>G: "applyAction(actionId)"
    G->>S: "POST /messages/send"
    S-->>G: "200 OK"
    G-->>W: "Success"
```
Sources: [packages/workshop-shared/src/gatekeeper.ts:1-18](), [packages/gatekeeper-google/src/google.ts:1-12]()

## Sub-System Child Pages

For deeper technical information on specific parts of the Gatekeeper system, refer to the following child pages:

*   **[Gatekeeper Architecture & Interfaces](#3.1)** — Deep dive into the `GatekeeperVendor` / `GatekeeperUser` / `Gatekeeper` interfaces, the approval lifecycle, action simulation/overlays, observer strategies, resource configurator iframes, and the write-gatekeeper skill.
*   **[Gatekeeper Kit & Shared Libraries](#3.2)** — Covers the `gatekeeper-kit` library used by all gatekeepers: credentials/OAuth helpers, auth retry, connect pages and handshake, action journal, simulation, caching, cursors, observer storage, plus configurator-ui.
*   **[Google Gatekeeper](#3.3)** — Covers the Google gatekeeper implementation: OAuth credential lifecycle, GmailApi, BigQuery, Sheets, Calendar, Drive, Docs APIs, markdown conversion, and the Google-specific configurator UIs.
*   **[Other Service Gatekeepers](#3.4)** — Covers the remaining gatekeeper implementations: GitHub, Email, Slack, Notion, Linear, Supabase, Home Assistant, Spotify, ZoomInfo, Confluence, and Cloudflare — their OAuth patterns, resource scoping, and observer strategies.
*   **[MCP Gatekeepers](#3.5)** — Covers the Model Context Protocol gatekeeper and MCP portal gatekeeper, the `mcp-shared` library (client, session, connection, tool classification, scope grammar, OAuth/account endpoints, schema-to-TypeScript), and sharing policy.
*   **[Context Library & Scheduler Gatekeepers](#3.6)** — Covers the Context Library gatekeeper (document collections, artifact sync, agent skill integration, its embedded app UI) and the Scheduler gatekeeper (cron-driven gadget invocations, schedule driver state machine).

Sources: [packages/workshop-shared/src/gatekeeper.ts:1-18]()

---

# Page: Gatekeeper Architecture & Interfaces

# Gatekeeper Architecture & Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/write-gatekeeper/SKELETON.md](.agents/skills/write-gatekeeper/SKELETON.md)
- [.agents/skills/write-gatekeeper/SKILL.md](.agents/skills/write-gatekeeper/SKILL.md)
- [packages/configurator-ui/src/index.ts](packages/configurator-ui/src/index.ts)
- [packages/configurator-ui/src/runtime/HierarchyBreadcrumb.tsx](packages/configurator-ui/src/runtime/HierarchyBreadcrumb.tsx)
- [packages/configurator-ui/src/runtime/HierarchyPicker.browser.test.tsx](packages/configurator-ui/src/runtime/HierarchyPicker.browser.test.tsx)
- [packages/configurator-ui/src/runtime/HierarchyPicker.tsx](packages/configurator-ui/src/runtime/HierarchyPicker.tsx)
- [packages/configurator-ui/src/runtime/HierarchyRow.tsx](packages/configurator-ui/src/runtime/HierarchyRow.tsx)
- [packages/configurator-ui/src/runtime/RadioCards.tsx](packages/configurator-ui/src/runtime/RadioCards.tsx)
- [packages/configurator-ui/src/runtime/hierarchyNodes.test.ts](packages/configurator-ui/src/runtime/hierarchyNodes.test.ts)
- [packages/configurator-ui/src/runtime/hierarchyNodes.ts](packages/configurator-ui/src/runtime/hierarchyNodes.ts)
- [packages/configurator-ui/src/runtime/radioMark.ts](packages/configurator-ui/src/runtime/radioMark.ts)
- [packages/configurator-ui/src/runtime/session.test.ts](packages/configurator-ui/src/runtime/session.test.ts)
- [packages/gatekeeper-confluence/__tests__/configurator-frame.test.ts](packages/gatekeeper-confluence/__tests__/configurator-frame.test.ts)
- [packages/gatekeeper-email/src/email.ts](packages/gatekeeper-email/src/email.ts)
- [packages/gatekeeper-github/src/github.ts](packages/gatekeeper-github/src/github.ts)
- [packages/gatekeeper-google/src/google.ts](packages/gatekeeper-google/src/google.ts)
- [packages/workshop-shared/src/gatekeeper.ts](packages/workshop-shared/src/gatekeeper.ts)

</details>



The purpose of this page is to provide a comprehensive deep dive into the Cloudflare OS Gatekeeper capability framework. It covers the three-tier interface hierarchy (`GatekeeperVendor`, `GatekeeperUser`, and `Gatekeeper<Session>`), the approval lifecycle and action simulation overlays, observer verification strategies, resource configurator iframes (`ConfiguratorUISpec`, `HierarchyPicker`), and the `write-gatekeeper` AI agent development skill.

Sources: [.agents/skills/write-gatekeeper/SKILL.md:1-14](), [packages/workshop-shared/src/gatekeeper.ts:1-18]()

---

## 1. Three-Tier Gatekeeper Architecture & Interfaces

Gatekeepers mediate all interactions between AI Gadgets and external services (such as Google, GitHub, or Email). They are implemented as independent Cloudflare Workers communicating with the Workshop Kernel via Cap'n Web RPC.

The architecture follows a strict hierarchy of authority:

1. **`GatekeeperVendor`**: The top-level entrypoint [packages/workshop-shared/src/gatekeeper.ts:115-147]() exposed by the worker. It provides service discovery metadata (logos, descriptions, tags) via `describe()` and initiates OAuth or direct account connections via `connectAccount()`.
2. **`GatekeeperUser`**: Represents a specific human user's authenticated session with the vendor. It manages long-lived tokens and credential storage inside a `UserAccount` Durable Object [packages/gatekeeper-email/src/email.ts:153-179](), [ .agents/skills/write-gatekeeper/SKELETON.md:153-179]().
3. **`GatekeeperSession`**: A session facet or Durable Object instance that provides resource-scoped capability access to a specific Gadget [packages/workshop-shared/src/gatekeeper.ts:285-331]().

### Natural Language to Code Entity Space: Three-Tier Architecture

```mermaid
graph TD
    subgraph "Workshop Kernel"
        OverseerDO["OverseerDurableObject"] -->|"RPC Binding"| GatekeeperSession["GatekeeperSession"]
    end

    subgraph "Gatekeeper Worker Service"
        GatekeeperVendor["GatekeeperVendor"] -->|"connectAccount()"| UserAccount["UserAccount (DO)"]
        UserAccount -->|"getAuthenticatedUser()"| GatekeeperUser["GatekeeperUser"]
        GatekeeperUser -->|"getGatekeeperClassFor()"| GatekeeperSession
    end

    Sources: [packages/workshop-shared/src/gatekeeper.ts:1-17](), [packages/gatekeeper-google/src/google.ts:1-55](), [packages/gatekeeper-email/src/email.ts:153-179]()
```

Sources: [packages/workshop-shared/src/gatekeeper.ts:1-17](), [packages/gatekeeper-google/src/google.ts:1-55](), [packages/gatekeeper-email/src/email.ts:153-179]()

---

## 2. Approval Lifecycle & Action Simulation

Every action executed by an AI Gadget that produces an externally-visible side effect must pass through an `ApprovalQueue` [packages/workshop-shared/src/gatekeeper.ts:380-450](). This guarantees that the human user retains ultimate authority over external mutations.

### Action Lifecycle States

1. **`submitAction(description, action)`**: The agent proposes an operation. The Gatekeeper records a provisional action and returns a `provisionalId`. The action is marked as `pending` in the UI [packages/workshop-shared/src/gatekeeper.ts:402-408]().
2. **`applyAction(approvalId)`**: Invoked by the Workshop kernel once the user approves the action in the UI. The Gatekeeper executes the real upstream API mutation [packages/workshop-shared/src/gatekeeper.ts:425-428]().
3. **`rejectAction(approvalId)`**: Invoked if the user denies the action. The Gatekeeper discards the pending state or executes cleanup [packages/workshop-shared/src/gatekeeper.ts:430-432]().

### Observation Flow

Read-only data access calls `authorizeObservation(description)` before returning data payloads, ensuring that read patterns are audited and logged even when no state is mutated [packages/workshop-shared/src/gatekeeper.ts:413-423]().

### Action Simulation Overlays

Actions submitted but not yet applied are simulated as if they already occurred to the maximum extent reasonable. Read results incorporate pending state changes dynamically, allowing agents to continue working without waiting for synchronous approvals.

### Natural Language to Code Entity Space: Approvals & Simulation Sequence

```mermaid
sequenceDiagram
    participant Agent as "Agent (Gadget)"
    participant Session as "GatekeeperSession"
    participant Queue as "ApprovalQueue (Kernel)"
    participant API as "External API Service"

    Agent->>Session: "submitAction(description, action)"
    Session->>Queue: "Register provisional action"
    Queue-->>Session: "approvalId"
    Session-->>Agent: "provisionalId"
    
    Note over Queue: User clicks Approve in Workshop UI
    
    Queue->>Session: "applyAction(approvalId)"
    Session->>API: "Execute real mutation request"
    API-->>Session: "HTTP 200 Success"
    Session-->>Queue: "Complete approval"

    Sources: [packages/workshop-shared/src/gatekeeper.ts:380-450](), [packages/gatekeeper-github/src/github.ts:137-257]()
```

Sources: [packages/workshop-shared/src/gatekeeper.ts:380-450](), [packages/gatekeeper-github/src/github.ts:137-257]()

---

## 3. Observer Verification Strategies

When a Gadget is shared among collaborators, the Gatekeeper must verify that observing users possess the correct authorization to view the data accessed by the Gadget. Verification is managed through `GatekeeperUserVerifier` using four primary strategies:

* **Strategy A (Public)**: Data access is universally public; no validation required.
* **Strategy B (Shared Account)**: Verification passes if the observer has *any* connected account linked to this specific vendor.
* **Strategy C (Resource-Specific)**: The observer must hold a direct grant to the *exact* target resource (e.g., both users must be authorized on the same Google Doc URI).
* **Strategy D (Account-Specific)**: The observer must be an authenticated collaborator on the primary user's external service account structure (e.g., membership in a shared GitHub organization).

Sources: [packages/workshop-shared/src/gatekeeper.ts:214-278]()

---

## 4. Resource Configurator Iframes & Build Pipeline

Gatekeepers supply a `ResourceConfiguratorFrame` to allow users to select and scope resources visually via an embedded iframe [packages/workshop-shared/src/gatekeeper.ts:332-360]().

### Configurator Architecture

- **`ConfiguratorUISpec`**: Defines initial form values, `initialValuesFromResourceUrl`, `resourceUrl`, and `render` logic [packages/configurator-ui/src/index.ts:56-95]().
- **`HierarchyPicker`**: Provides tree drill-down capabilities (e.g., for file folders or repository trees) using `ConfiguratorUIHierarchyItem` and ancestor trails [packages/configurator-ui/src/runtime/HierarchyPicker.tsx:112-131]().
- **Build Tooling (`build-gatekeeper-configurator.ts`)**: Transpiles React-based configurator UIs (e.g., `GitHubRepoConfiguratorUI`, `DriveConfiguratorUI`) into self-contained HTML strings with embedded source maps and Cap'n Web RPC runtimes [scripts/build-gatekeeper-configurator.ts:1-157]().

```mermaid
graph TD
    ConfiguratorSource["configurator-ui (.tsx)"] -->|"scripts/build-gatekeeper-configurator.ts"| Transpiler["TypeScript Transpiler & Bundler"]
    Transpiler -->|"Generates base64 runtime"| OutputHTML["src/generated/*-configurator-ui.txt"]
    OutputHTML -->|"Injected by Gatekeeper"| SandboxedIframe["SandboxedResourceConfigurator (Frontend)"]
    SandboxedIframe -->|"CapnWeb RPC"| GatekeeperBackend["Gatekeeper Configurator RpcTarget"]

    Sources: [scripts/build-gatekeeper-configurator.ts:1-75](), [packages/gatekeeper-github/src/configurator/github-repo-configurator-ui.tsx:1-33]()
```

Sources: [scripts/build-gatekeeper-configurator.ts:1-157](), [packages/configurator-ui/src/index.ts:1-96](), [packages/configurator-ui/src/runtime/HierarchyPicker.tsx:1-131]()

---

## 5. The `write-gatekeeper` Skill

The monorepo includes an AI agent skill located under `.agents/skills/write-gatekeeper/` to guide developers through authoring new service connectors. The implementation workflow is split into two phases:

1. **Phase 1**: Core API design, OAuth handshake, nonces, `GatekeeperVendor` discovery declarations, and TypeScript schema definitions [ .agents/skills/write-gatekeeper/SKELETON.md:1-147]().
2. **Phase 2**: Approval queues, action simulation overlays, caching layers, and observer verification strategies [ .agents/skills/write-gatekeeper/SKELETON.md:148-179]().

Sources: [.agents/skills/write-gatekeeper/SKILL.md:1-179](), [.agents/skills/write-gatekeeper/SKELETON.md:1-179]()

---

# Page: Gatekeeper Kit & Shared Libraries

# Gatekeeper Kit & Shared Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/configurator-ui/build/frame.test.ts](packages/configurator-ui/build/frame.test.ts)
- [packages/configurator-ui/src/runtime/CheckboxList.tsx](packages/configurator-ui/src/runtime/CheckboxList.tsx)
- [packages/configurator-ui/src/runtime/ConfiguratorRoot.browser.test.tsx](packages/configurator-ui/src/runtime/ConfiguratorRoot.browser.test.tsx)
- [packages/configurator-ui/src/runtime/ConfiguratorRoot.tsx](packages/configurator-ui/src/runtime/ConfiguratorRoot.tsx)
- [packages/configurator-ui/src/runtime/main.tsx](packages/configurator-ui/src/runtime/main.tsx)
- [packages/configurator-ui/src/runtime/prefill.test.ts](packages/configurator-ui/src/runtime/prefill.test.ts)
- [packages/configurator-ui/src/runtime/prefill.ts](packages/configurator-ui/src/runtime/prefill.ts)
- [packages/configurator-ui/src/runtime/session.ts](packages/configurator-ui/src/runtime/session.ts)
- [packages/gatekeeper-kit/AGENTS.md](packages/gatekeeper-kit/AGENTS.md)
- [packages/gatekeeper-kit/README.md](packages/gatekeeper-kit/README.md)
- [packages/gatekeeper-kit/USAGE.md](packages/gatekeeper-kit/USAGE.md)
- [packages/gatekeeper-kit/__tests__/actions.test.ts](packages/gatekeeper-kit/__tests__/actions.test.ts)
- [packages/gatekeeper-kit/__tests__/credential-stage.test.ts](packages/gatekeeper-kit/__tests__/credential-stage.test.ts)
- [packages/gatekeeper-kit/__tests__/workerd/conformance.test.ts](packages/gatekeeper-kit/__tests__/workerd/conformance.test.ts)
- [packages/gatekeeper-kit/__tests__/workerd/conformance/gatekeeper.ts](packages/gatekeeper-kit/__tests__/workerd/conformance/gatekeeper.ts)
- [packages/gatekeeper-kit/__tests__/workerd/conformance/provider.ts](packages/gatekeeper-kit/__tests__/workerd/conformance/provider.ts)
- [packages/gatekeeper-kit/__tests__/workerd/connect-handshake.test.ts](packages/gatekeeper-kit/__tests__/workerd/connect-handshake.test.ts)
- [packages/gatekeeper-kit/package.json](packages/gatekeeper-kit/package.json)
- [packages/gatekeeper-kit/src/actions.ts](packages/gatekeeper-kit/src/actions.ts)
- [packages/gatekeeper-kit/src/connect-handshake.ts](packages/gatekeeper-kit/src/connect-handshake.ts)
- [packages/gatekeeper-kit/src/connect-pages.ts](packages/gatekeeper-kit/src/connect-pages.ts)
- [packages/gatekeeper-kit/src/credential-stage.ts](packages/gatekeeper-kit/src/credential-stage.ts)
- [packages/gatekeeper-kit/src/credentials.ts](packages/gatekeeper-kit/src/credentials.ts)
- [packages/gatekeeper-kit/src/response-body.ts](packages/gatekeeper-kit/src/response-body.ts)
- [packages/gatekeeper-mcp-portal/README.md](packages/gatekeeper-mcp-portal/README.md)
- [packages/gatekeeper-mcp/README.md](packages/gatekeeper-mcp/README.md)
- [plans/gatekeeper-kit.md](plans/gatekeeper-kit.md)
- [scripts/build-gatekeeper-configurator.test.ts](scripts/build-gatekeeper-configurator.test.ts)
- [scripts/build-gatekeeper-configurator.ts](scripts/build-gatekeeper-configurator.ts)

</details>



## Purpose & Scope

The Gatekeeper Kit (`@gadgets/gatekeeper-kit`) is a shared workspace library designed to eliminate boilerplate across Cloudflare OS gatekeepers [plans/gatekeeper-kit.md:1-6](). Rather than requiring every service integration to hand-write hundreds of lines of plumbing for OAuth flows, nonce validation, credential lifecycle management, action staging, response caching, and cursors, the kit provides standardized primitives [plans/gatekeeper-kit.md:3-37]().

The library is strictly non-deployable (it has no `wrangler.jsonc` and runs inside worker runtimes as a shared library) and separates provider-specific *policy* (such as scope definitions, token exchange endpoints, and error mappings) from shared *sequencing* (such as nonce transitions, callback handoff, token refresh coalescing, and rollback semantics) [plans/gatekeeper-kit.md:43-70](). In addition, the `@gadgets/configurator-ui` package and its build pipeline (`scripts/build-gatekeeper-configurator.ts`) provide the runtime shell and transpilation pipeline for resource configurator iframes [packages/configurator-ui/src/runtime/main.tsx:1-50](), [scripts/build-gatekeeper-configurator.ts:1-30]().

Sources: [plans/gatekeeper-kit.md:1-75](), [packages/gatekeeper-kit/package.json:1-43](), [scripts/build-gatekeeper-configurator.ts:1-30]()

---

## Architectural Layout & Leaf Modules

The package exposes functionality exclusively through granular per-file subpath exports rather than a monolithic entry point [packages/gatekeeper-kit/package.json:7-34](). This design allows gatekeepers such as Google, Confluence, GitHub, and Supabase to selectively consume individual primitives [plans/gatekeeper-kit.md:76-85]().

### Subpath Export Reference

| Subpath Export | Primary File | Role & Capabilities |
| -------------- | ------------ | ------------------- |
| `./action-files` | `src/action-files.ts` | Transactional chunked storage for binary payloads and attachments [packages/gatekeeper-kit/package.json:9-9]() |
| `./actions` | `src/actions.ts` | Base types and validation helpers for user-submitted actions [packages/gatekeeper-kit/package.json:10-10]() |
| `./auth-retry` | `src/auth-retry.ts` | Exponential backoff and jitter for rate-limited or dropped RPCs [packages/gatekeeper-kit/package.json:11-11]() |
| `./cache` | `src/cache.ts` | TTL-based object and query response caching inside Durable Objects [packages/gatekeeper-kit/package.json:12-12]() |
| `./connect-handshake` | `src/connect-handshake.ts` | Two-stage nonce and handshake machine for account binding [packages/gatekeeper-kit/package.json:13-13]() |
| `./connect-nonce` | `src/connect-nonce.ts` | Cryptographically secure nonce generation and validation [packages/gatekeeper-kit/package.json:14-14]() |
| `./connect-pages` | `src/connect-pages.ts` | HTML response templates for connection status, errors, and close pages [packages/gatekeeper-kit/package.json:15-15]() |
| `./credential-expiry` | `src/credential-expiry.ts` | Latches and listeners tracking token expiration and refresh status [packages/gatekeeper-kit/package.json:16-16]() |
| `./credential-stage` | `src/credential-stage.ts` | Staging transactions for OAuth credentials during reconnection [packages/gatekeeper-kit/package.json:17-17]() |
| `./credentials` | `src/credentials.ts` | Token storage with automatic refresh coalescing [packages/gatekeeper-kit/package.json:18-18]() |
| `./cursors` | `src/cursors.ts` | Paginated RPC cursor wrappers for streaming list APIs [packages/gatekeeper-kit/package.json:19-19]() |
| `./http-errors` | `src/http-errors.ts` | HTTP status code classification and retry determination [packages/gatekeeper-kit/package.json:26-26]() |
| `./observers` | `src/observers.ts` | Observer collection tracking, ACL enforcement, and scoping [packages/gatekeeper-kit/package.json:27-27]() |
| `./preview-oauth` | `src/preview-oauth.ts` | Worker Preview OAuth callback relaying using signed JWT state [packages/gatekeeper-kit/package.json:29-29]() |
| `./simulation` | `src/simulation.ts` | Pure overlay simulation helpers for read-your-own-writes consistency [packages/gatekeeper-kit/package.json:32-32]() |

Sources: [packages/gatekeeper-kit/package.json:7-34](), [plans/gatekeeper-kit.md:43-62]()

---

## Natural Language Space to Code Entity Space: Core Primitives

The following diagram maps high-level gatekeeper capabilities and conceptual workflows to their concrete implementations and exports within `@gadgets/gatekeeper-kit`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["OAuth Connection Flow"]
        B["Large File Attachment Staging"]
        C["Read-Your-Writes Simulation"]
        D["Paginated API Streaming"]
        E["Worker Preview OAuth Relay"]
    end

    subgraph "Code Entity Space"
        F["connect_handshake_ts[\"src/connect-handshake.ts & connect-nonce.ts\"]"]
        G["ActionFileStore[\"src/action-files.ts\"]"]
        H["createSimulationView[\"src/simulation.ts\"]"]
        I["Cursor[\"src/cursors.ts\"]"]
        J["PreviewOAuth[\"src/preview-oauth.ts\"]"]
    end

    A --> F
    B --> G
    C --> H
    D --> I
    E --> J
```
Sources: [plans/gatekeeper-kit.md:31-62](), [packages/gatekeeper-kit/package.json:7-25]()

---

## OAuth & Authentication Subsystems

### Preview OAuth & State Relay (`preview-oauth.ts`)
When testing gatekeepers inside Cloudflare Worker Preview environments, OAuth callback URIs registered with third-party providers point to the stable production deployment. The `PreviewOAuth` class manages secure callback redirection [packages/gatekeeper-kit/src/preview-oauth.ts:1-53]().

It supports two authorization modes [packages/gatekeeper-kit/src/preview-oauth.ts:6-8]():
1. **Direct Mode**: Encodes state using legacy plaintext formatting for stable production environments [packages/gatekeeper-kit/src/preview-oauth.ts:111-119]().
2. **Preview Mode**: Signs state using an HMAC-SHA256 JWT via the `jose` library, embedding a `returnUrl` claim pointing to the worker preview hostname [packages/gatekeeper-kit/src/preview-oauth.ts:1-34]().

Sources: [packages/gatekeeper-kit/src/preview-oauth.ts:1-53](), [packages/gatekeeper-kit/package.json:40-45]()

### Credential Staging & Expiry (`credential-stage.ts`, `credential-expiry.ts`, `credentials.ts`)
Gatekeeper accounts maintain tokens in Durable Object storage. When reconnecting an existing account, credentials are held in a staged state (`stageCredentials`, `commitStagedCredentials`) so an interrupted re-authentication flow does not overwrite active live tokens [packages/gatekeeper-kit/USAGE.md:110-151](). Concurrently, `credentials.ts` coordinates token refresh operations, ensuring that concurrent requests experiencing an expired token trigger exactly one upstream refresh call (refresh coalescing) rather than parallel token requests [packages/gatekeeper-kit/README.md:34-36]().

Sources: [packages/gatekeeper-kit/USAGE.md:110-151](), [packages/gatekeeper-kit/README.md:34-36]()

---

## Action Journals & Action File Store

Gatekeepers implement an approval-queue pattern where side effects are submitted as pending actions, reviewed, and later applied [plans/gatekeeper-kit.md:33-41](). Large payloads (such as email forward snapshots or document attachments exceeding typical Durable Object KV value limits) are offloaded to `ActionFileStore` [packages/gatekeeper-kit/README.md:37-38]().

### Action File Chunking & Storage Data Flow

```mermaid
graph TD
    subgraph "Action Submission & Storage"
        U["GadgetOrUserAction"] -->|SubmitPayload| S["ActionFileStore_capture[\"src/action-files.ts\"]"]
        S -->|EnforceLimits| L["Check maxFileBytes and maxTotalBytes"]
        L -->|SplitIntoChunks| C["Chunk Store KV"]
        C -->|ReturnReference| R["ActionFileReference[\"size and digest\"]"]
        R -->|PersistInActionRecord| A["StoredActionRecord"]
    end
```
Sources: [packages/gatekeeper-kit/README.md:37-38](), [packages/gatekeeper-kit/src/action-files.ts:1-50]()

---

## Caching, Cursors & Simulation

### TTL Caching (`cache.ts`)
To minimize upstream API latency and rate limit pressure, gatekeepers utilize the TTL cache module. It wraps Durable Object storage operations with sliding expiration timestamps, allowing rapid short-lived caching of metadata, spaces, and content structures [packages/gatekeeper-kit/README.md:41-43]().

### Cursors (`cursors.ts`)
Paginated API responses from external SaaS providers are wrapped in `Cursor` objects. Cursors authorize every individual page fetched during streaming traversal and support leasing handles that outlive the immediate RPC session [packages/gatekeeper-kit/README.md:40-42]().

### Simulation (`simulation.ts`)
The simulation module computes pure overlays combining base upstream resources with pending action state [packages/gatekeeper-kit/README.md:38-40](). This allows gadgets to immediately read their own modifications before an administrator explicitly approves and applies the underlying actions [plans/gatekeeper-kit.md:95-98]().

Sources: [packages/gatekeeper-kit/README.md:38-43](), [plans/gatekeeper-kit.md:95-98]()

---

## Configurator UI & Build Pipeline

Resource configurators render interactive forms inside sandboxed iframes during connection flows. The build pipeline (`scripts/build-gatekeeper-configurator.ts`) compiles Preact/React-based configurator modules, runs transpilation (`transpileConfiguratorModule`), bundles the shared runtime (`buildConfiguratorRuntime`), and generates self-contained HTML frame artifacts [scripts/build-gatekeeper-configurator.ts:1-106]().

The runtime (`packages/configurator-ui/src/runtime/main.tsx`) initializes a Cap'n Web RPC session across a `MessageChannel` port to communicate with the Workshop host [packages/configurator-ui/src/runtime/main.tsx:55-63](). It manages state stores, input validations, debounced readiness reports (`createSession`), and dynamic option loading (`CheckboxList.tsx`) [packages/configurator-ui/src/runtime/session.ts:40-58](), [packages/configurator-ui/src/runtime/CheckboxList.tsx:104-128]().

Sources: [scripts/build-gatekeeper-configurator.ts:1-106](), [packages/configurator-ui/src/runtime/main.tsx:55-92](), [packages/configurator-ui/src/runtime/session.ts:40-58](), [packages/configurator-ui/src/runtime/CheckboxList.tsx:104-128]()

---

## Natural Language Space to Code Entity Space: Configurator & Runtime Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Configurator Source Compilation"]
        B["Host-Frame RPC Handshake"]
        C["Readiness State Management"]
        D["Asynchronous Option Loading"]
    end

    subgraph "Code Entity Space"
        E["buildConfiguratorUIs[\"scripts/build-gatekeeper-configurator.ts\"]"]
        F["newMessagePortRpcSession[\"packages/configurator-ui/src/runtime/main.tsx\"]"]
        G["createSession[\"packages/configurator-ui/src/runtime/session.ts\"]"]
        H["NamedCheckboxList[\"packages/configurator-ui/src/runtime/CheckboxList.tsx\"]"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
```
Sources: [scripts/build-gatekeeper-configurator.ts:72-106](), [packages/configurator-ui/src/runtime/main.tsx:55-63](), [packages/configurator-ui/src/runtime/session.ts:40-58](), [packages/configurator-ui/src/runtime/CheckboxList.tsx:104-128]()

---

# Page: Google Gatekeeper

# Google Gatekeeper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/google-chat-capabilities.md](docs/google-chat-capabilities.md)
- [packages/gatekeeper-google/README.md](packages/gatekeeper-google/README.md)
- [packages/gatekeeper-google/__tests__/chat-api.test.ts](packages/gatekeeper-google/__tests__/chat-api.test.ts)
- [packages/gatekeeper-google/__tests__/chat-state.test.ts](packages/gatekeeper-google/__tests__/chat-state.test.ts)
- [packages/gatekeeper-google/__tests__/configurator-url.test.ts](packages/gatekeeper-google/__tests__/configurator-url.test.ts)
- [packages/gatekeeper-google/__tests__/doc-fixture.ts](packages/gatekeeper-google/__tests__/doc-fixture.ts)
- [packages/gatekeeper-google/__tests__/drive-configurator-office.test.ts](packages/gatekeeper-google/__tests__/drive-configurator-office.test.ts)
- [packages/gatekeeper-google/__tests__/drive-configurator.test.ts](packages/gatekeeper-google/__tests__/drive-configurator.test.ts)
- [packages/gatekeeper-google/__tests__/env.d.ts](packages/gatekeeper-google/__tests__/env.d.ts)
- [packages/gatekeeper-google/__tests__/gmail-api.test.ts](packages/gatekeeper-google/__tests__/gmail-api.test.ts)
- [packages/gatekeeper-google/__tests__/gmail-overlay.test.ts](packages/gatekeeper-google/__tests__/gmail-overlay.test.ts)
- [packages/gatekeeper-google/__tests__/gmail-scope.test.ts](packages/gatekeeper-google/__tests__/gmail-scope.test.ts)
- [packages/gatekeeper-google/__tests__/markdown-converter.test.ts](packages/gatekeeper-google/__tests__/markdown-converter.test.ts)
- [packages/gatekeeper-google/__tests__/native-api.test.ts](packages/gatekeeper-google/__tests__/native-api.test.ts)
- [packages/gatekeeper-google/__tests__/oauth-flow.test.ts](packages/gatekeeper-google/__tests__/oauth-flow.test.ts)
- [packages/gatekeeper-google/__tests__/office-conversion.test.ts](packages/gatekeeper-google/__tests__/office-conversion.test.ts)
- [packages/gatekeeper-google/__tests__/resources.test.ts](packages/gatekeeper-google/__tests__/resources.test.ts)
- [packages/gatekeeper-google/__tests__/slides-design.test.ts](packages/gatekeeper-google/__tests__/slides-design.test.ts)
- [packages/gatekeeper-google/__tests__/slides-simulation.test.ts](packages/gatekeeper-google/__tests__/slides-simulation.test.ts)
- [packages/gatekeeper-google/__tests__/types.test.ts](packages/gatekeeper-google/__tests__/types.test.ts)
- [packages/gatekeeper-google/__tests__/worker.ts](packages/gatekeeper-google/__tests__/worker.ts)
- [packages/gatekeeper-google/__tests__/workerd/chat-actions.test.ts](packages/gatekeeper-google/__tests__/workerd/chat-actions.test.ts)
- [packages/gatekeeper-google/__tests__/workerd/configurators.test.ts](packages/gatekeeper-google/__tests__/workerd/configurators.test.ts)
- [packages/gatekeeper-google/__tests__/workerd/gmail-actions.test.ts](packages/gatekeeper-google/__tests__/workerd/gmail-actions.test.ts)
- [packages/gatekeeper-google/__tests__/workerd/gmail-hooks.test.ts](packages/gatekeeper-google/__tests__/workerd/gmail-hooks.test.ts)
- [packages/gatekeeper-google/__tests__/workerd/google-doc-actions.test.ts](packages/gatekeeper-google/__tests__/workerd/google-doc-actions.test.ts)
- [packages/gatekeeper-google/__tests__/workerd/native-sessions.test.ts](packages/gatekeeper-google/__tests__/workerd/native-sessions.test.ts)
- [packages/gatekeeper-google/__tests__/workerd/slides-actions.test.ts](packages/gatekeeper-google/__tests__/workerd/slides-actions.test.ts)
- [packages/gatekeeper-google/__tests__/workerd/slides-session.test.ts](packages/gatekeeper-google/__tests__/workerd/slides-session.test.ts)
- [packages/gatekeeper-google/__tests__/workerd/worker.ts](packages/gatekeeper-google/__tests__/workerd/worker.ts)
- [packages/gatekeeper-google/deploy-inputs.json](packages/gatekeeper-google/deploy-inputs.json)
- [packages/gatekeeper-google/src/chat-api.ts](packages/gatekeeper-google/src/chat-api.ts)
- [packages/gatekeeper-google/src/chat-hooks.ts](packages/gatekeeper-google/src/chat-hooks.ts)
- [packages/gatekeeper-google/src/chat-names.ts](packages/gatekeeper-google/src/chat-names.ts)
- [packages/gatekeeper-google/src/chat-state.ts](packages/gatekeeper-google/src/chat-state.ts)
- [packages/gatekeeper-google/src/chat-types.d.ts](packages/gatekeeper-google/src/chat-types.d.ts)
- [packages/gatekeeper-google/src/chat.ts](packages/gatekeeper-google/src/chat.ts)
- [packages/gatekeeper-google/src/configurator/drive-configurator-types.d.ts](packages/gatekeeper-google/src/configurator/drive-configurator-types.d.ts)
- [packages/gatekeeper-google/src/configurator/drive-configurator-ui.tsx](packages/gatekeeper-google/src/configurator/drive-configurator-ui.tsx)
- [packages/gatekeeper-google/src/docs-api.ts](packages/gatekeeper-google/src/docs-api.ts)
- [packages/gatekeeper-google/src/docs-read-types.d.ts](packages/gatekeeper-google/src/docs-read-types.d.ts)
- [packages/gatekeeper-google/src/docs-types.d.ts](packages/gatekeeper-google/src/docs-types.d.ts)
- [packages/gatekeeper-google/src/drive-api.ts](packages/gatekeeper-google/src/drive-api.ts)
- [packages/gatekeeper-google/src/drive-session.ts](packages/gatekeeper-google/src/drive-session.ts)
- [packages/gatekeeper-google/src/drive-types.d.ts](packages/gatekeeper-google/src/drive-types.d.ts)
- [packages/gatekeeper-google/src/gmail-hooks.ts](packages/gatekeeper-google/src/gmail-hooks.ts)
- [packages/gatekeeper-google/src/gmail-overlay.ts](packages/gatekeeper-google/src/gmail-overlay.ts)
- [packages/gatekeeper-google/src/gmail-scope.ts](packages/gatekeeper-google/src/gmail-scope.ts)
- [packages/gatekeeper-google/src/gmail-state.ts](packages/gatekeeper-google/src/gmail-state.ts)
- [packages/gatekeeper-google/src/gmail.ts](packages/gatekeeper-google/src/gmail.ts)
- [packages/gatekeeper-google/src/google-api.ts](packages/gatekeeper-google/src/google-api.ts)
- [packages/gatekeeper-google/src/google-configurators.ts](packages/gatekeeper-google/src/google-configurators.ts)
- [packages/gatekeeper-google/src/google-response.ts](packages/gatekeeper-google/src/google-response.ts)
- [packages/gatekeeper-google/src/markdown-converter.ts](packages/gatekeeper-google/src/markdown-converter.ts)
- [packages/gatekeeper-google/src/observability.ts](packages/gatekeeper-google/src/observability.ts)
- [packages/gatekeeper-google/src/office-conversion.ts](packages/gatekeeper-google/src/office-conversion.ts)
- [packages/gatekeeper-google/src/pubsub-push.ts](packages/gatekeeper-google/src/pubsub-push.ts)
- [packages/gatekeeper-google/src/resources.ts](packages/gatekeeper-google/src/resources.ts)
- [packages/gatekeeper-google/src/sheets-api.ts](packages/gatekeeper-google/src/sheets-api.ts)
- [packages/gatekeeper-google/src/sheets-types.d.ts](packages/gatekeeper-google/src/sheets-types.d.ts)
- [packages/gatekeeper-google/src/sheets.ts](packages/gatekeeper-google/src/sheets.ts)
- [packages/gatekeeper-google/src/slides-actions.ts](packages/gatekeeper-google/src/slides-actions.ts)
- [packages/gatekeeper-google/src/slides-api.ts](packages/gatekeeper-google/src/slides-api.ts)
- [packages/gatekeeper-google/src/slides-design.ts](packages/gatekeeper-google/src/slides-design.ts)
- [packages/gatekeeper-google/src/slides-format.ts](packages/gatekeeper-google/src/slides-format.ts)
- [packages/gatekeeper-google/src/slides-model.ts](packages/gatekeeper-google/src/slides-model.ts)
- [packages/gatekeeper-google/src/slides-read-types.d.ts](packages/gatekeeper-google/src/slides-read-types.d.ts)
- [packages/gatekeeper-google/src/slides-simulation.ts](packages/gatekeeper-google/src/slides-simulation.ts)
- [packages/gatekeeper-google/src/slides-types.d.ts](packages/gatekeeper-google/src/slides-types.d.ts)
- [packages/gatekeeper-google/src/slides.ts](packages/gatekeeper-google/src/slides.ts)
- [packages/gatekeeper-google/src/type-bundle.ts](packages/gatekeeper-google/src/type-bundle.ts)
- [packages/gatekeeper-google/src/types.d.ts](packages/gatekeeper-google/src/types.d.ts)
- [packages/gatekeeper-google/vitest.docs-worker.config.ts](packages/gatekeeper-google/vitest.docs-worker.config.ts)
- [packages/gatekeeper-google/vitest.worker.config.ts](packages/gatekeeper-google/vitest.worker.config.ts)
- [packages/integration-tests/__tests__/google-fake.ts](packages/integration-tests/__tests__/google-fake.ts)
- [plans/gmail-simulation.md](plans/gmail-simulation.md)

</details>



### Purpose and Scope
The Google Gatekeeper provides comprehensive Google OAuth integration for Cloudflare OS gadgets. It serves two primary workflows: **Sign-in**, where a verified Google email becomes the user's identity via minimal identity scopes (`openid`, `userinfo.email`, `userinfo.profile`), and **Connections**, where resource-scoped capabilities (Gmail, Google Docs, Sheets, Slides, Drive, Calendar, Chat, and BigQuery) are granted to allow gadgets to interact with Google APIs on the user's behalf. This page details the OAuth credential lifecycle, API wrappers, markdown conversion engine, resource configurator RPC classes, and event hooks.

Sources: [packages/gatekeeper-google/README.md:3-13](), [packages/gatekeeper-google/src/google-configurators.ts:1-22]()

---

### OAuth Credential Lifecycle

The implementation uses a single Google OAuth client for both authentication and capability authorization.

#### Token Management and Verification
1. **Authorization Code Exchange**: The `exchangeAuthCode` function exchanges a one-time authorization code for a grant containing an access token, refresh token, and granted scopes [packages/gatekeeper-google/src/google-api.ts:107-151]().
2. **Access Token Refresh**: The `getAccessToken` function uses a refresh token to obtain new short-lived access tokens, specifically handling error conditions such as `invalid_grant` (revoked tokens) and `admin_policy_enforced` (policy blocks) [packages/gatekeeper-google/src/google-api.ts:159-210]().
3. **Identity Verification**: For sign-in and profile synchronization, the gatekeeper calls `getGoogleAccountProfile` against `https://www.googleapis.com/oauth2/v3/userinfo` [packages/gatekeeper-google/src/google-api.ts:220-221]().

Sources: [packages/gatekeeper-google/src/google-api.ts:107-221]()

---

### Resource Declarations & Scoping

Supported resource types are declared with permanent `urlPattern` identifiers in `resources.ts`, acting as keys for admin disable-sets, blueprint bindings, and recorded grants.

* **Gmail Mailbox**: `https://mail.google.com/*` requests `gmail.modify` scopes for thread reading, organizing, and sending [packages/gatekeeper-google/src/resources.ts:29-34](), [packages/gatekeeper-google/README.md:83]().
* **Google Docs, Sheets & Slides**: Individual native files under `https://docs.google.com/document/d/:docId/*`, `https://docs.google.com/spreadsheets/d/:spreadsheetId/*`, and `https://docs.google.com/presentation/d/:presentationId/*` share the Drive card grouping for UI selection [packages/gatekeeper-google/src/resources.ts:43-78]().
* **Google Calendar**: `https://calendar.google.com/calendar/:calendarId/*` supports individual calendar management and batched scheduling availability checks [packages/gatekeeper-google/src/resources.ts:80-90](), [packages/gatekeeper-google/__tests__/resources.test.ts:45-52]().
* **Google Drive & Folders**: Whole-account `https://drive.google.com/drive/my-drive` and targeted folder/file bindings [packages/gatekeeper-google/src/resources.ts:135-164]().
* **Google Chat**: Account-wide, space, and thread-level resources (`https://chat.google.com/`, `https://chat.google.com/:kind(room|dm)/:spaceId`, etc.) offering user-authenticated conversation access [packages/gatekeeper-google/src/resources.ts:99-134](), [packages/gatekeeper-google/__tests__/resources.test.ts:102-128]().
* **BigQuery**: `https://bigquery.googleapis.com/:projectId/*` for project, dataset, and table queries [packages/gatekeeper-google/src/resources.ts:135-142]().

Sources: [packages/gatekeeper-google/src/resources.ts:1-165](), [packages/gatekeeper-google/__tests__/resources.test.ts:25-136]()

---

### Gmail & Google Chat Implementations

The gatekeeper implements robust user-authenticated sessions for asynchronous messaging platforms.

#### Gmail Implementation
The Gmail subsystem uses `mimetext` for composing outbound mail and `postal-mime` for parsing inbound messages [packages/gatekeeper-google/src/google-api.ts:7-13](). Mutations are queued via an action journal (`GmailGatekeeperImpl`) supporting whole mailbox, search-scoped, or label-scoped access boundaries [packages/gatekeeper-google/src/gmail.ts:1-93]().

#### Google Chat Implementation
The `GoogleChatGatekeeperImpl` class manages user-authenticated access to Google Chat conversations across three granularities: whole account (`ChatSession`), single conversation (`ChatSpace`), and single thread (`ChatThread`) [packages/gatekeeper-google/src/chat.ts:1-74](). Writes are queued as `ChatAction` items in `ChatStore` and simulated locally prior to application [packages/gatekeeper-google/src/chat.ts:121-146]().

Sources: [packages/gatekeeper-google/src/google-api.ts:7-13](), [packages/gatekeeper-google/src/gmail.ts:1-93](), [packages/gatekeeper-google/src/chat.ts:1-74]()

---

### Google Docs, Sheets, Slides, Drive & BigQuery APIs

Gatekeeper resource sessions wrap native Google REST APIs with safety validations, action queues, and approval boundaries.

* **Google Docs & Drive Sessions**: Exposes document text replacement and Markdown translation via `GoogleDocSession` and manages Drive binding scopes (`account`, `sharedDrive`, `file`) via `DriveSessionImpl` [packages/gatekeeper-google/src/docs-api.ts:21-188](), [packages/gatekeeper-google/src/drive-session.ts:22-99]().
* **Google Slides**: `GoogleSlidesGatekeeperImpl` uses `ActionJournal` and `GoogleSlidesApi` to manage presentation presentations, layouts, slides, and themes with queued change simulation [packages/gatekeeper-google/src/slides.ts:90-115]().

Sources: [packages/gatekeeper-google/src/docs-api.ts:21-188](), [packages/gatekeeper-google/src/drive-session.ts:22-99](), [packages/gatekeeper-google/src/slides.ts:90-115]()

---

### Markdown Conversion & Source Mapping

The gatekeeper facilitates bidirectional conversion between Google Docs internal structure and Markdown to allow AI agents to edit documents using standard text tools.

* **DocSnapshot & Source Mapping**: The `DocTabSnapshot` caches document state per tab, incorporating a `SourceMap` to translate Markdown-level edits back to Google Docs `batchUpdate` operations [packages/gatekeeper-google/src/markdown-converter.ts:17-34]().
* **BlockMapping & Segments**: Maps structural elements (paragraphs, headings) between Markdown and Google Docs character index ranges `[docStart, docEnd)` while distinguishing content segments from syntax markers [packages/gatekeeper-google/src/markdown-converter.ts:36-60]().

Sources: [packages/gatekeeper-google/src/markdown-converter.ts:17-184]()

---

### Resource Configurator UIs & RPC Classes

Each Google resource type has a specialized configurator UI backed by RPC classes for selecting the scope of access.

* **`CalendarConfiguratorUI`**: Resolves primary calendar aliases via `getPrimaryCalendarId()` and caches list responses [packages/gatekeeper-google/src/google-configurators.ts:40-59](), [packages/gatekeeper-google/__tests__/workerd/configurators.test.ts:33-43]().
* **`BigQueryConfiguratorUI`**: Manages project, dataset, and table enumeration with cached query helpers and `auth-retry` integration (`AccessTokenProvider`) [packages/gatekeeper-google/src/google-configurators.ts:40-102]().
* **`DriveConfiguratorUI`**: Drives the folder and file tree picker, handling My Drive root resolution, shared drives, and shortcut expansions [packages/gatekeeper-google/src/google-configurators.ts:27-29](), [packages/gatekeeper-google/__tests__/workerd/configurators.test.ts:45-138]().

Sources: [packages/gatekeeper-google/src/google-configurators.ts:32-156](), [packages/gatekeeper-google/__tests__/workerd/configurators.test.ts:33-138]()

---

### Data Flow & Architecture

Title: "NaturalLanguageToCodeGoogleBridge"
```mermaid
graph TD
    UserUI["ConfiguratorUIFrame"] -->|"Calls RPC Method"| ConfigRpcTarget["GmailConfiguratorUI"]
    ConfigRpcTarget -->|"Requests Token"| UserAccountDO["UserAccount"]
    UserAccountDO -->|"Refreshes via"| GoogleAuthEndpoint["exchangeAuthCode / getAccessToken"]
    GoogleAuthEndpoint -->|"OAuth POST"| GoogleApiServer["Google OAuth2 Server"]
    ConfigRpcTarget -->|"Queries Resources"| DriveApiClient["DriveApi / BigQueryApi"]
    DriveApiClient -->|"REST fetch"| GoogleRestAPI["Google Workspace REST APIs"]
```
Sources: [packages/gatekeeper-google/src/google-api.ts:107-175](), [packages/gatekeeper-google/src/google-configurators.ts:50-77]()

Title: "GoogleDurableObjectAndRpcClasses"
```mermaid
classDiagram
    class UserAccount {
        +getAccessToken(opts)
        +revokeToken()
    }
    class GoogleSlidesGatekeeperImpl {
        +describe()
        +startSession()
    }
    class GmailConfiguratorUI {
        +listLabels()
    }
    class CalendarConfiguratorUI {
        +getPrimaryCalendarId()
    }
    class BigQueryConfiguratorUI {
        +listProjects()
    }

    UserAccount --> GoogleSlidesGatekeeperImpl : "Supplies Token via AccessTokenCache"
    UserAccount --> GmailConfiguratorUI : "Supplies Token via WeakMap"
    UserAccount --> CalendarConfiguratorUI : "Supplies Token via WeakMap"
    CalendarConfiguratorUI --> GoogleCalendarApi : "Instantiates"
    BigQueryConfiguratorUI --> BigQueryApi : "Instantiates"
```
Sources: [packages/gatekeeper-google/src/google-api.ts:52-105](), [packages/gatekeeper-google/src/google-configurators.ts:36-81](), [packages/gatekeeper-google/src/slides.ts:95-103]()

---

### Technical Summary Table

| Component | File Path | Primary Responsibility |
| :--- | :--- | :--- |
| **Auth Logic** | `src/google-api.ts` | OAuth code exchange, token refresh, and user info retrieval [packages/gatekeeper-google/src/google-api.ts:1-221]() |
| **Configurators** | `src/google-configurators.ts` | RPC targets for resource selection with caching and auth healing [packages/gatekeeper-google/src/google-configurators.ts:1-156]() |
| **Markdown Converter** | `src/markdown-converter.ts` | Bidirectional translation between Google Docs tabs and Markdown [packages/gatekeeper-google/src/markdown-converter.ts:1-184]() |
| **Docs API** | `src/docs-api.ts` | Google Docs REST API client and tab tree normalizer [packages/gatekeeper-google/src/docs-api.ts:21-188]() |
| **Drive Session** | `src/drive-session.ts` | Drive binding scopes, search validation, and file entry mapping [packages/gatekeeper-google/src/drive-session.ts:22-99]() |
| **Slides Gatekeeper** | `src/slides.ts` | Presentation Durable Object session and action queue implementation [packages/gatekeeper-google/src/slides.ts:90-115]() |

Sources: [packages/gatekeeper-google/src/google-api.ts:1-221](), [packages/gatekeeper-google/src/google-configurators.ts:1-156](), [packages/gatekeeper-google/src/markdown-converter.ts:1-184](), [packages/gatekeeper-google/src/docs-api.ts:21-188](), [packages/gatekeeper-google/src/drive-session.ts:22-99](), [packages/gatekeeper-google/src/slides.ts:90-115]()

---

# Page: Other Service Gatekeepers

# Other Service Gatekeepers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/web-search-flow.svg](docs/images/web-search-flow.svg)
- [docs/images/web-search-providers.svg](docs/images/web-search-providers.svg)
- [packages/gatekeeper-cloudflare/README.md](packages/gatekeeper-cloudflare/README.md)
- [packages/gatekeeper-cloudflare/__tests__/env.d.ts](packages/gatekeeper-cloudflare/__tests__/env.d.ts)
- [packages/gatekeeper-cloudflare/__tests__/oauth.test.ts](packages/gatekeeper-cloudflare/__tests__/oauth.test.ts)
- [packages/gatekeeper-cloudflare/__tests__/worker.ts](packages/gatekeeper-cloudflare/__tests__/worker.ts)
- [packages/gatekeeper-cloudflare/__tests__/workerd/access-token.test.ts](packages/gatekeeper-cloudflare/__tests__/workerd/access-token.test.ts)
- [packages/gatekeeper-cloudflare/src/cloudflare.ts](packages/gatekeeper-cloudflare/src/cloudflare.ts)
- [packages/gatekeeper-cloudflare/src/oauth.ts](packages/gatekeeper-cloudflare/src/oauth.ts)
- [packages/gatekeeper-cloudflare/src/types.d.ts](packages/gatekeeper-cloudflare/src/types.d.ts)
- [packages/gatekeeper-cloudflare/vitest.worker.config.ts](packages/gatekeeper-cloudflare/vitest.worker.config.ts)
- [packages/gatekeeper-cloudflare/wrangler.jsonc](packages/gatekeeper-cloudflare/wrangler.jsonc)
- [packages/gatekeeper-confluence/README.md](packages/gatekeeper-confluence/README.md)
- [packages/gatekeeper-confluence/package.json](packages/gatekeeper-confluence/package.json)
- [packages/gatekeeper-confluence/src/confluence-api.ts](packages/gatekeeper-confluence/src/confluence-api.ts)
- [packages/gatekeeper-confluence/src/confluence.ts](packages/gatekeeper-confluence/src/confluence.ts)
- [packages/gatekeeper-confluence/vite.config.ts](packages/gatekeeper-confluence/vite.config.ts)
- [packages/gatekeeper-confluence/wrangler.jsonc](packages/gatekeeper-confluence/wrangler.jsonc)
- [packages/gatekeeper-email/src/configurator/email-configurator-ui.tsx](packages/gatekeeper-email/src/configurator/email-configurator-ui.tsx)
- [packages/gatekeeper-github/README.md](packages/gatekeeper-github/README.md)
- [packages/gatekeeper-github/__tests__/github-api.test.ts](packages/gatekeeper-github/__tests__/github-api.test.ts)
- [packages/gatekeeper-github/__tests__/workerd/auto-approval.test.ts](packages/gatekeeper-github/__tests__/workerd/auto-approval.test.ts)
- [packages/gatekeeper-github/__tests__/workerd/credentials.test.ts](packages/gatekeeper-github/__tests__/workerd/credentials.test.ts)
- [packages/gatekeeper-github/__tests__/workerd/listings.test.ts](packages/gatekeeper-github/__tests__/workerd/listings.test.ts)
- [packages/gatekeeper-github/__tests__/workerd/redirects.test.ts](packages/gatekeeper-github/__tests__/workerd/redirects.test.ts)
- [packages/gatekeeper-github/__tests__/workerd/worker.ts](packages/gatekeeper-github/__tests__/workerd/worker.ts)
- [packages/gatekeeper-github/src/configurator/github-issue-configurator-ui.tsx](packages/gatekeeper-github/src/configurator/github-issue-configurator-ui.tsx)
- [packages/gatekeeper-github/src/configurator/github-pull-request-configurator-ui.tsx](packages/gatekeeper-github/src/configurator/github-pull-request-configurator-ui.tsx)
- [packages/gatekeeper-github/src/configurator/github-repo-configurator-ui.tsx](packages/gatekeeper-github/src/configurator/github-repo-configurator-ui.tsx)
- [packages/gatekeeper-github/src/github-api.ts](packages/gatekeeper-github/src/github-api.ts)
- [packages/gatekeeper-github/src/github-configurators.ts](packages/gatekeeper-github/src/github-configurators.ts)
- [packages/gatekeeper-github/src/github-search.ts](packages/gatekeeper-github/src/github-search.ts)
- [packages/gatekeeper-github/src/types.d.ts](packages/gatekeeper-github/src/types.d.ts)
- [packages/gatekeeper-github/storage-schema.md](packages/gatekeeper-github/storage-schema.md)
- [packages/gatekeeper-github/vitest.config.ts](packages/gatekeeper-github/vitest.config.ts)
- [packages/gatekeeper-github/vitest.worker.config.ts](packages/gatekeeper-github/vitest.worker.config.ts)
- [packages/gatekeeper-gitlab/README.md](packages/gatekeeper-gitlab/README.md)
- [packages/gatekeeper-gitlab/__tests__/gitlab-action-types.test.ts](packages/gatekeeper-gitlab/__tests__/gitlab-action-types.test.ts)
- [packages/gatekeeper-gitlab/__tests__/gitlab-api.test.ts](packages/gatekeeper-gitlab/__tests__/gitlab-api.test.ts)
- [packages/gatekeeper-gitlab/__tests__/workerd/actions.test.ts](packages/gatekeeper-gitlab/__tests__/workerd/actions.test.ts)
- [packages/gatekeeper-gitlab/src/gitlab-action-types.ts](packages/gatekeeper-gitlab/src/gitlab-action-types.ts)
- [packages/gatekeeper-gitlab/src/gitlab-api.ts](packages/gatekeeper-gitlab/src/gitlab-api.ts)
- [packages/gatekeeper-gitlab/src/gitlab-gatekeeper.ts](packages/gatekeeper-gitlab/src/gitlab-gatekeeper.ts)
- [packages/gatekeeper-gitlab/src/gitlab.ts](packages/gatekeeper-gitlab/src/gitlab.ts)
- [packages/gatekeeper-google/src/configurator/bigquery-configurator-ui.tsx](packages/gatekeeper-google/src/configurator/bigquery-configurator-ui.tsx)
- [packages/gatekeeper-google/src/configurator/gmail-configurator-ui.tsx](packages/gatekeeper-google/src/configurator/gmail-configurator-ui.tsx)
- [packages/gatekeeper-homeassistant/package.json](packages/gatekeeper-homeassistant/package.json)
- [packages/gatekeeper-homeassistant/src/homeassistant.ts](packages/gatekeeper-homeassistant/src/homeassistant.ts)
- [packages/gatekeeper-homeassistant/wrangler.jsonc](packages/gatekeeper-homeassistant/wrangler.jsonc)
- [packages/gatekeeper-kit/__tests__/oauth-client.test.ts](packages/gatekeeper-kit/__tests__/oauth-client.test.ts)
- [packages/gatekeeper-kit/__tests__/workerd/oauth-client.test.ts](packages/gatekeeper-kit/__tests__/workerd/oauth-client.test.ts)
- [packages/gatekeeper-linear/package.json](packages/gatekeeper-linear/package.json)
- [packages/gatekeeper-linear/src/linear.ts](packages/gatekeeper-linear/src/linear.ts)
- [packages/gatekeeper-linear/wrangler.jsonc](packages/gatekeeper-linear/wrangler.jsonc)
- [packages/gatekeeper-notion/package.json](packages/gatekeeper-notion/package.json)
- [packages/gatekeeper-notion/src/notion.ts](packages/gatekeeper-notion/src/notion.ts)
- [packages/gatekeeper-notion/wrangler.jsonc](packages/gatekeeper-notion/wrangler.jsonc)
- [packages/gatekeeper-slack/README.md](packages/gatekeeper-slack/README.md)
- [packages/gatekeeper-slack/package.json](packages/gatekeeper-slack/package.json)
- [packages/gatekeeper-slack/src/configurator/conversation-configurator-types.d.ts](packages/gatekeeper-slack/src/configurator/conversation-configurator-types.d.ts)
- [packages/gatekeeper-slack/src/configurator/conversation-configurator-ui.test.ts](packages/gatekeeper-slack/src/configurator/conversation-configurator-ui.test.ts)
- [packages/gatekeeper-slack/src/configurator/conversation-configurator-ui.tsx](packages/gatekeeper-slack/src/configurator/conversation-configurator-ui.tsx)
- [packages/gatekeeper-slack/src/configurator/workspace-configurator-types.d.ts](packages/gatekeeper-slack/src/configurator/workspace-configurator-types.d.ts)
- [packages/gatekeeper-slack/src/configurator/workspace-configurator-ui.tsx](packages/gatekeeper-slack/src/configurator/workspace-configurator-ui.tsx)
- [packages/gatekeeper-slack/src/slack-api.test.ts](packages/gatekeeper-slack/src/slack-api.test.ts)
- [packages/gatekeeper-slack/src/slack-api.ts](packages/gatekeeper-slack/src/slack-api.ts)
- [packages/gatekeeper-slack/src/slack-configurators.ts](packages/gatekeeper-slack/src/slack-configurators.ts)
- [packages/gatekeeper-slack/src/slack.test.ts](packages/gatekeeper-slack/src/slack.test.ts)
- [packages/gatekeeper-slack/src/slack.ts](packages/gatekeeper-slack/src/slack.ts)
- [packages/gatekeeper-slack/src/types.d.ts](packages/gatekeeper-slack/src/types.d.ts)
- [packages/gatekeeper-slack/vite.config.ts](packages/gatekeeper-slack/vite.config.ts)
- [packages/gatekeeper-spotify/package.json](packages/gatekeeper-spotify/package.json)
- [packages/gatekeeper-spotify/src/spotify.ts](packages/gatekeeper-spotify/src/spotify.ts)
- [packages/gatekeeper-supabase/package.json](packages/gatekeeper-supabase/package.json)
- [packages/gatekeeper-supabase/src/supabase.ts](packages/gatekeeper-supabase/src/supabase.ts)
- [packages/gatekeeper-supabase/wrangler.jsonc](packages/gatekeeper-supabase/wrangler.jsonc)
- [packages/gatekeeper-websearch/README.md](packages/gatekeeper-websearch/README.md)
- [packages/gatekeeper-websearch/__tests__/search.test.ts](packages/gatekeeper-websearch/__tests__/search.test.ts)
- [packages/gatekeeper-websearch/cloudflare.config.ts](packages/gatekeeper-websearch/cloudflare.config.ts)
- [packages/gatekeeper-websearch/package.json](packages/gatekeeper-websearch/package.json)
- [packages/gatekeeper-websearch/src/env.d.ts](packages/gatekeeper-websearch/src/env.d.ts)
- [packages/gatekeeper-websearch/src/search.ts](packages/gatekeeper-websearch/src/search.ts)
- [packages/gatekeeper-websearch/src/types.d.ts](packages/gatekeeper-websearch/src/types.d.ts)
- [packages/gatekeeper-websearch/src/types.txt](packages/gatekeeper-websearch/src/types.txt)
- [packages/gatekeeper-websearch/src/worker.ts](packages/gatekeeper-websearch/src/worker.ts)
- [packages/gatekeeper-x/README.md](packages/gatekeeper-x/README.md)
- [packages/gatekeeper-x/__tests__/workerd/actions.test.ts](packages/gatekeeper-x/__tests__/workerd/actions.test.ts)
- [packages/gatekeeper-x/__tests__/x-actions.test.ts](packages/gatekeeper-x/__tests__/x-actions.test.ts)
- [packages/gatekeeper-x/src/x-actions.ts](packages/gatekeeper-x/src/x-actions.ts)
- [packages/gatekeeper-x/src/x.ts](packages/gatekeeper-x/src/x.ts)
- [packages/gatekeeper-x/storage-schema.md](packages/gatekeeper-x/storage-schema.md)
- [packages/gatekeeper-zoominfo/package.json](packages/gatekeeper-zoominfo/package.json)
- [packages/gatekeeper-zoominfo/src/zoominfo.ts](packages/gatekeeper-zoominfo/src/zoominfo.ts)
- [plans/x-gatekeeper.md](plans/x-gatekeeper.md)

</details>



This page covers the implementation details of specialized capability gatekeepers within Cloudflare OS: GitHub, GitLab, Microsoft, X, Email, Slack, Notion, Linear, Supabase, Home Assistant, Spotify, ZoomInfo, Confluence, Web Search, and Cloudflare. These gatekeepers implement the three-tier capability model (Vendor, User, Instance) while incorporating service-specific OAuth patterns, resource scoping rules, simulation layers, and observer verification strategies.

---

## GitHub & GitLab Gatekeepers

The GitHub and GitLab gatekeepers provide repository, issue, and merge/pull request management. They utilize rotating token flows, credential coordinators, and streaming pagination.

### Implementation & Scoping
- **GitHub**: Scoped at repo, issue, and pull request levels `[packages/gatekeeper-github/src/github-api.ts:9-19]()`. It uses `CredentialCoordinator` patterns and streaming cursors for pagination.
- **GitLab**: Supports self-hosted or cloud GitLab instances `[packages/gatekeeper-gitlab/src/gitlab.ts:1-11]()`. It uses PKCE-enabled OAuth (`createPkce`) and delegates rotating refresh tokens via `CredentialCoordinator` `[packages/gatekeeper-gitlab/src/gitlab.ts:34-41]()`.

### Diagram: GitLab & GitHub Credential and Action Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL[""Create Pull Request / Merge Request""]
    end

    subgraph "CodeEntitySpace"
        UA[""UserAccount (DO)""]
        CC[""CredentialCoordinator""]
        API[""GitLabApi / GitHubApi""]
    end

    NL --> UA
    UA --> CC
    CC --> API
```
*Sources: `[packages/gatekeeper-github/src/github-api.ts:9-19]`, `[packages/gatekeeper-gitlab/src/gitlab.ts:1-41]()`.*

---

## Slack & Email Gatekeepers

### Slack Gatekeeper
The Slack gatekeeper connects workspaces, channels, and threads (`[packages/gatekeeper-slack/src/slack-api.ts:25-42]()`). 
- **User Tokens**: Exchanging auth codes yields user-scoped tokens nested under `authed_user` `[packages/gatekeeper-slack/src/slack-api.ts:152-186]()`.
- **Token Refresh**: Rotating refresh tokens are handled securely via `refreshAccessToken` `[packages/gatekeeper-slack/src/slack-api.ts:189-221]()`.

### Email Gatekeeper
Acts as a native Cloudflare Email Worker rather than an API client. It routes inbound MIME messages directly to gadget-defined `EmailHook` entrypoints using `postal-mime` parsing `[packages/gatekeeper-email/README.md:5-18]()`.

*Sources: `[packages/gatekeeper-slack/src/slack-api.ts:25-221]`, `[packages/gatekeeper-email/README.md:1-53]()`.*

---

## Notion & Linear Gatekeepers

### Notion Gatekeeper
- **Scopes**: Grants access to whole Workspaces, specific Pages, or Databases.
- **Markdown Conversion**: Translates Notion blocks to Markdown for AI agent comprehension and serializes mutations back to block trees `[packages/gatekeeper-notion/src/notion.ts:36-51]()`.

### Linear Gatekeeper
- **Scopes**: Supports `workspace`, `team`, and `issue` resource granularity `[packages/gatekeeper-linear/src/linear.ts:109-129]()`.
- **State Normalization**: Maps Linear workflow states, priorities, and cycles into simplified types for agent reasoning `[packages/gatekeeper-linear/src/linear.ts:27-52]()`.

*Sources: `[packages/gatekeeper-linear/src/linear.ts:27-129]`, `[packages/gatekeeper-notion/src/notion.ts:36-51]()`.*

---

## Supabase & Home Assistant Gatekeepers

### Supabase Gatekeeper
Enables Postgres database introspection and project management.
- **SQL Execution**: Queues mutating SQL statements as `StoredExecuteAction` for human review prior to execution `[packages/gatekeeper-supabase/src/supabase.ts:116-122]()`.
- **Caching**: Metadata cache TTL is 60s, while schema introspection is cached for 30s and invalidated immediately upon DDL application `[packages/gatekeeper-supabase/src/supabase.ts:132-133]()`.

### Home Assistant Gatekeeper
Bridges local smart home hardware via REST and WebSocket APIs `[packages/gatekeeper-homeassistant/src/homeassistant.ts:38-45]()`.
- **Resource Granularity**: Supports Instance, Area, Label, Device, and Entity levels `[packages/gatekeeper-homeassistant/src/homeassistant.ts:145-175]()`.
- **Simulation**: Uses `overlayEntityState` to simulate device state changes during approval windows `[packages/gatekeeper-homeassistant/src/homeassistant.ts:54-60]()`.

*Sources: `[packages/gatekeeper-supabase/src/supabase.ts:116-133]`, `[packages/gatekeeper-homeassistant/src/homeassistant.ts:38-60]`, `[packages/gatekeeper-homeassistant/src/homeassistant.ts:145-175]()`.*

---

## Spotify, ZoomInfo, Microsoft & X Gatekeepers

- **Spotify**: Manages playback control, library reads, and playlist modifications using comprehensive user scopes (`user-modify-playback-state`, `playlist-modify-public`) `[packages/gatekeeper-spotify/src/spotify.ts:112-130]()`.
- **ZoomInfo**: Provides read-only corporate and contact data enrichment with explicit credit tracking and static taxonomy lookups.
- **Microsoft & X**: Handle enterprise identity federation (Microsoft Graph) and social graph integration (X API) with token verification and rate-limiting hooks.

*Sources: `[packages/gatekeeper-spotify/src/spotify.ts:112-130]()`.*

---

## Confluence & Web Search Gatekeepers

### Confluence Gatekeeper
Provides access to Confluence sites, spaces, and pages using Atlassian OAuth 2.0 (3LO) `[packages/gatekeeper-confluence/src/confluence.ts:1-6]()`.
- **Markdown Conversion**: Uses `confluence-markdown` to serialize Confluence storage format XHTML into clean Markdown for LLM consumption and parse modifications back `[packages/gatekeeper-confluence/src/confluence.ts:1-12]()`.

### Web Search Gatekeeper
An ambient gatekeeper backed by Cloudflare's Web Search API and pinned to the Ceramic provider (`[packages/gatekeeper-websearch/README.md:3-4]`).
- **Zero Data Retention**: Utilizes Ceramic's zero data retention via AI Gateway credits to prevent leaking workspace text to search indexes `[packages/gatekeeper-websearch/README.md:85-88]()`.
- **Execution Flow**: Validates query length (1–1,024 chars), records queries in the `ApprovalQueue` as reads, and executes against the Workers AI binding `[packages/gatekeeper-websearch/README.md:51-58]()`.

*Sources: `[packages/gatekeeper-confluence/src/confluence.ts:1-12]`, `[packages/gatekeeper-websearch/README.md:3-88]()`.*

---

## Cloudflare Gatekeeper

Used for user identity sign-in and BYOK AI Gateway billing integration `[packages/gatekeeper-cloudflare/README.md:3-14]()`.
- **Authentication**: Requests minimal scopes (`user-details.read`) to verify identity via `/user` APIs `[packages/gatekeeper-cloudflare/src/oauth.ts:14-16]()`.
- **Billing**: Requests `aig.read` and `aig.run` scopes to route AI operations through the user's Cloudflare AI Gateway `[packages/gatekeeper-cloudflare/src/oauth.ts:14-20]()`.
- **PKCE Security**: Secures authorization handoffs within the `UserAccount` Durable Object using PKCE `[packages/gatekeeper-cloudflare/src/oauth.ts:13-15]()`.

*Sources: `[packages/gatekeeper-cloudflare/src/cloudflare.ts:125-140]`, `[packages/gatekeeper-cloudflare/src/oauth.ts:1-20]()`.*

---

## Observer Strategies & Scoping Summary

| Gatekeeper | Strategy | Resource Scoping | Primary Security Control |
| :--- | :--- | :--- | :--- |
| **GitHub / GitLab** | Strategy D | Repo, Issue, PR/MR | Approval Queue & Branch Validation |
| **Slack** | Strategy D | Workspace, Conversation, Thread | Concurrency Limits & Observer Checks |
| **Supabase** | Strategy D | Project, Organization | SQL Parsing & Stored Execute Actions |
| **Home Assistant** | Strategy D | Instance, Area, Label, Device | State Simulation & Revert Tracking |
| **Web Search** | Strategy A | Singleton Ambient Binding | Query Length Enforcement & ZDR |
| **Cloudflare** | Strategy A | Instance / Account | PKCE Verification & BYOK Scopes |

*Sources: `[packages/gatekeeper-github/src/github-api.ts:9-19]`, `[packages/gatekeeper-slack/src/slack-api.ts:25-42]`, `[packages/gatekeeper-websearch/README.md:51-58]`.*

---

# Page: MCP Gatekeepers

# MCP Gatekeepers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/gatekeeper-mcp-portal/__tests__/config.test.ts](packages/gatekeeper-mcp-portal/__tests__/config.test.ts)
- [packages/gatekeeper-mcp-portal/__tests__/configurator-ui.test.ts](packages/gatekeeper-mcp-portal/__tests__/configurator-ui.test.ts)
- [packages/gatekeeper-mcp-portal/__tests__/portal-boundaries.test.ts](packages/gatekeeper-mcp-portal/__tests__/portal-boundaries.test.ts)
- [packages/gatekeeper-mcp-portal/package.json](packages/gatekeeper-mcp-portal/package.json)
- [packages/gatekeeper-mcp-portal/src/config.ts](packages/gatekeeper-mcp-portal/src/config.ts)
- [packages/gatekeeper-mcp-portal/src/configurator/server-configurator-types.d.ts](packages/gatekeeper-mcp-portal/src/configurator/server-configurator-types.d.ts)
- [packages/gatekeeper-mcp-portal/src/configurator/server-configurator-ui.tsx](packages/gatekeeper-mcp-portal/src/configurator/server-configurator-ui.tsx)
- [packages/gatekeeper-mcp-portal/src/env.d.ts](packages/gatekeeper-mcp-portal/src/env.d.ts)
- [packages/gatekeeper-mcp-portal/src/portal.ts](packages/gatekeeper-mcp-portal/src/portal.ts)
- [packages/gatekeeper-mcp-portal/tsconfig.json](packages/gatekeeper-mcp-portal/tsconfig.json)
- [packages/gatekeeper-mcp-portal/vite.config.ts](packages/gatekeeper-mcp-portal/vite.config.ts)
- [packages/gatekeeper-mcp-portal/worker-configuration.d.ts](packages/gatekeeper-mcp-portal/worker-configuration.d.ts)
- [packages/gatekeeper-mcp-portal/wrangler.jsonc](packages/gatekeeper-mcp-portal/wrangler.jsonc)
- [packages/gatekeeper-mcp/package.json](packages/gatekeeper-mcp/package.json)
- [packages/gatekeeper-mcp/src/mcp.ts](packages/gatekeeper-mcp/src/mcp.ts)
- [packages/gatekeeper-mcp/tsconfig.json](packages/gatekeeper-mcp/tsconfig.json)
- [packages/gatekeeper-mcp/worker-configuration.d.ts](packages/gatekeeper-mcp/worker-configuration.d.ts)
- [packages/mcp-shared/README.md](packages/mcp-shared/README.md)
- [packages/mcp-shared/__tests__/action-store.test.ts](packages/mcp-shared/__tests__/action-store.test.ts)
- [packages/mcp-shared/__tests__/client-pagination.test.ts](packages/mcp-shared/__tests__/client-pagination.test.ts)
- [packages/mcp-shared/__tests__/http.test.ts](packages/mcp-shared/__tests__/http.test.ts)
- [packages/mcp-shared/__tests__/portal.test.ts](packages/mcp-shared/__tests__/portal.test.ts)
- [packages/mcp-shared/__tests__/scope.test.ts](packages/mcp-shared/__tests__/scope.test.ts)
- [packages/mcp-shared/__tests__/user.test.ts](packages/mcp-shared/__tests__/user.test.ts)
- [packages/mcp-shared/src/action-store.ts](packages/mcp-shared/src/action-store.ts)
- [packages/mcp-shared/src/client.ts](packages/mcp-shared/src/client.ts)
- [packages/mcp-shared/src/http.ts](packages/mcp-shared/src/http.ts)
- [packages/mcp-shared/src/portal.ts](packages/mcp-shared/src/portal.ts)
- [packages/mcp-shared/src/session.ts](packages/mcp-shared/src/session.ts)
- [packages/mcp-shared/src/user.ts](packages/mcp-shared/src/user.ts)

</details>



## Purpose and Scope
The Model Context Protocol (MCP) gatekeepers connect external MCP servers to Cloudflare OS as Gadget capabilities. These gatekeepers allow agents to discover and invoke tools defined by any standard-compliant MCP server. There are two primary implementations: the generic MCP Gatekeeper (`gatekeeper-mcp`) [packages/gatekeeper-mcp/src/mcp.ts:1-8]() which connects to a user-provided URL, and the MCP Portal Gatekeeper (`gatekeeper-mcp-portal`) [packages/gatekeeper-mcp-portal/src/portal.ts:1-8]() which connects to an organization-wide portal fronting multiple upstream servers. Both implementations rely on the `@gadgets/mcp-shared` library for protocol logic, security policies, and code generation.

Sources: [packages/gatekeeper-mcp/src/mcp.ts:1-8](), [packages/gatekeeper-mcp-portal/src/portal.ts:1-8]()

---

## Architecture & Data Flow

The MCP system follows the standard Gatekeeper three-tier architecture (Vendor, User, Instance/Session). A core aspect of MCP is the schema-to-TypeScript pipeline, which generates typed methods for the AI agent based on the server's tool catalog.

### System Overview Diagram

```mermaid
graph TD
    subgraph "Natural Language Space (Agent/User)"
        A["AgentCall: 'read_file'"]
        B["UserApprovalPrompt"]
    end

    subgraph "Code Entity Space (packages/gatekeeper-mcp)"
        direction TB
        C["McpSessionBase"]
        D["ActionStore"]
        E["McpClient"]
        F["SchemaToTs"]
        G["McpAccount"]
    end

    A --> C
    C -->|Classify| D
    D -->|Pending| B
    B -->|applyAction| D
    D -->|AuthorizedCall| E
    E -->|JSON-RPC| H["ExternalMCPServer"]
    H -->|ToolCatalog| F
    F -->|GeneratedTypes| A
```
Sources: [packages/gatekeeper-mcp/src/mcp.ts:1-8](), [packages/mcp-shared/src/client.ts:25-31](), [packages/mcp-shared/src/session.ts:1-35]()

---

## The `mcp-shared` Library

The `@gadgets/mcp-shared` library centralizes protocol logic, client communication, session management, tool classification, scope grammars, OAuth/account endpoints, and schema-to-TypeScript generation across modules such as `client`, `oauth`, `tools`, `schema-to-ts`, `session-methods`, `portal`, `scope`, `endpoint`, `fetch`, `account`, `facet`, `catalog`, `connection`, `action-store`, and `session` [packages/mcp-shared/README.md:17-44]().

### Tool Classification and Trust
MCP tools are classified into two modes:
*   **`read`**: Returns data immediately; every call is recorded as an observation.
*   **`action`**: Queued for approval before execution.

Classification is governed by trust tiers:
*   **`byo` (Bring Your Own)**: Used for user-supplied URLs. Only `readOnlyHint: true` is trusted for observations; all writes require approval [packages/gatekeeper-mcp/src/mcp.ts:76-80]().
*   **`vetted`**: Used for administrator-configured portals, allowing specific hints to drive auto-approval when explicitly enabled via configuration [packages/gatekeeper-mcp-portal/src/config.ts:39-41]().

### Scope Grammar & Endpoints
The system uses a resource URL scope grammar to restrict access. A grant can be scoped to the entire server or a specific subset of tools using fragment identifiers like `#server=id&tool=name` [packages/mcp-shared/README.md:6-10](). The library provides utility functions such as `endpointOfResourceUrl` and `parseToolScope` to validate scopes against fetched catalogs [packages/gatekeeper-mcp/src/mcp.ts:44-53]().

### Schema-to-TypeScript
The `schema-to-TypeScript` module (`schema-to-ts.ts`) converts server-advertised JSON Schemas into TypeScript definition files (`.d.ts`), providing strict type safety for agents interacting with tools [packages/gatekeeper-mcp-portal/src/portal.ts:31-31]().

Sources: [packages/mcp-shared/package.json:6-26](), [packages/gatekeeper-mcp/src/mcp.ts:44-53](), [packages/gatekeeper-mcp-portal/src/config.ts:39-41](), [packages/mcp-shared/README.md:17-44]()

---

## Implementation Details & Sharing Policy

### Account Lifecycle & Approval Queue
The `McpAccountBase` class manages the OAuth lifecycle, custom endpoints, and server connectivity [packages/gatekeeper-mcp/src/mcp.ts:37-38](). The `ActionStore` handles the at-most-once execution guarantee by claiming approvals in storage prior to JSON-RPC dispatch via `McpClient` [packages/mcp-shared/src/action-store.ts:49-73]().

Failures in `ActionStore` are split by what the server is known to have done (`callMayHaveTakenEffect`). Errors like `401` or `403` prove the tool was refused before dispatch and are retryable, whereas network drops or malformed responses leave the outcome unknown and are marked non-retryable to prevent duplicate writes [packages/mcp-shared/README.md:81-105]().

### Sharing Policy
MCP bindings are strictly **owner-only**. Session facets refuse observer additions (`addObserver`) unconditionally. Because Cloudflare OS cannot verify whether an observer has permission to access data fetched via another user's credentials, collaborators must connect their own independent MCP accounts or share immutable Blueprints instead [packages/mcp-shared/README.md:72-74]().

Sources: [packages/gatekeeper-mcp/src/mcp.ts:137-164](), [packages/mcp-shared/src/client.ts:1-15](), [packages/mcp-shared/src/action-store.ts:49-73](), [packages/mcp-shared/README.md:72-105]()

---

## MCP Portal Gatekeeper

The Portal Gatekeeper (`gatekeeper-mcp-portal`) is designed for enterprise environments where a single gateway worker fronts multiple internal MCP servers [packages/gatekeeper-mcp-portal/src/portal.ts:1-7]().

### Configuration
Portal behavior is governed by environment variables such as `MCP_PORTAL_URL`, `MCP_PORTAL_NAME`, `MCP_PORTAL_AUTH`, and `MCP_PORTAL_TRUST_ANNOTATIONS` [packages/gatekeeper-mcp-portal/src/config.ts:39-41]().

### Portal Discovery Flow

```mermaid
sequenceDiagram
    participant UI as ConfiguratorUI
    participant GK as PortalGatekeeper
    participant P as PortalServer
    UI->>GK: listServerOptions()
    GK->>P: callTool("list_servers")
    P-->>GK: ServerListing
    GK-->>UI: UpstreamServerOptions
    UI->>GK: SelectServerAndTools
    GK-->>UI: ResourceUrlWithFragment
```
Sources: [packages/gatekeeper-mcp-portal/src/portal.ts:114-123](), [packages/gatekeeper-mcp-portal/src/configurator/server-configurator-ui.tsx:13-19]()

---

## Security & SSRF Protection

For user-supplied custom endpoints, the gatekeeper enforces strict Server-Side Request Forgery (SSRF) protections. `validateCustomEndpoint` rejects loopback addresses, private IP ranges, and unauthorized schemes, while network fetches leverage strict public configuration boundaries in `workerd` [packages/gatekeeper-mcp/src/mcp.ts:54-55]().

Sources: [packages/gatekeeper-mcp/src/mcp.ts:54-55](), [packages/mcp-shared/src/client.ts:12-14]()

---

# Page: Context Library & Scheduler Gatekeepers

# Context Library & Scheduler Gatekeepers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/integration-testing.md](docs/integration-testing.md)
- [packages/gatekeeper-context/__tests__/agent-skill.test.ts](packages/gatekeeper-context/__tests__/agent-skill.test.ts)
- [packages/gatekeeper-context/__tests__/artifact-sync-fetch.test.ts](packages/gatekeeper-context/__tests__/artifact-sync-fetch.test.ts)
- [packages/gatekeeper-context/__tests__/context-observers.test.ts](packages/gatekeeper-context/__tests__/context-observers.test.ts)
- [packages/gatekeeper-context/__tests__/context-storage.worker.test.ts](packages/gatekeeper-context/__tests__/context-storage.worker.test.ts)
- [packages/gatekeeper-context/__tests__/library-read.test.ts](packages/gatekeeper-context/__tests__/library-read.test.ts)
- [packages/gatekeeper-context/__tests__/skill-manifest-errors.test.ts](packages/gatekeeper-context/__tests__/skill-manifest-errors.test.ts)
- [packages/gatekeeper-context/app/ContextLibraryPage.tsx](packages/gatekeeper-context/app/ContextLibraryPage.tsx)
- [packages/gatekeeper-context/app/skills/README.md](packages/gatekeeper-context/app/skills/README.md)
- [packages/gatekeeper-context/app/skills/SkillsNavigatorPage.tsx](packages/gatekeeper-context/app/skills/SkillsNavigatorPage.tsx)
- [packages/gatekeeper-context/app/skills/SkillsNavigatorTree.test.tsx](packages/gatekeeper-context/app/skills/SkillsNavigatorTree.test.tsx)
- [packages/gatekeeper-context/app/skills/SkillsNavigatorTree.tsx](packages/gatekeeper-context/app/skills/SkillsNavigatorTree.tsx)
- [packages/gatekeeper-context/app/skills/UploadSkillsDialog.tsx](packages/gatekeeper-context/app/skills/UploadSkillsDialog.tsx)
- [packages/gatekeeper-context/app/skills/addSkillNavigatorNode.test.ts](packages/gatekeeper-context/app/skills/addSkillNavigatorNode.test.ts)
- [packages/gatekeeper-context/app/skills/addSkillNavigatorNode.ts](packages/gatekeeper-context/app/skills/addSkillNavigatorNode.ts)
- [packages/gatekeeper-context/app/skills/skillNavigatorModel.test.ts](packages/gatekeeper-context/app/skills/skillNavigatorModel.test.ts)
- [packages/gatekeeper-context/app/skills/skillNavigatorModel.ts](packages/gatekeeper-context/app/skills/skillNavigatorModel.ts)
- [packages/gatekeeper-context/app/skills/skillUpload.test.ts](packages/gatekeeper-context/app/skills/skillUpload.test.ts)
- [packages/gatekeeper-context/app/skills/skillUpload.ts](packages/gatekeeper-context/app/skills/skillUpload.ts)
- [packages/gatekeeper-context/app/uploadFiles.test.ts](packages/gatekeeper-context/app/uploadFiles.test.ts)
- [packages/gatekeeper-context/src/agent-skill.ts](packages/gatekeeper-context/src/agent-skill.ts)
- [packages/gatekeeper-context/src/artifact-sync.ts](packages/gatekeeper-context/src/artifact-sync.ts)
- [packages/gatekeeper-context/src/context-api.ts](packages/gatekeeper-context/src/context-api.ts)
- [packages/gatekeeper-context/src/context-collection.ts](packages/gatekeeper-context/src/context-collection.ts)
- [packages/gatekeeper-context/src/context-observers.ts](packages/gatekeeper-context/src/context-observers.ts)
- [packages/gatekeeper-context/src/context-storage.ts](packages/gatekeeper-context/src/context-storage.ts)
- [packages/gatekeeper-context/src/context-types.ts](packages/gatekeeper-context/src/context-types.ts)
- [packages/gatekeeper-context/src/env.d.ts](packages/gatekeeper-context/src/env.d.ts)
- [packages/gatekeeper-context/src/library-gatekeeper.ts](packages/gatekeeper-context/src/library-gatekeeper.ts)
- [packages/gatekeeper-context/src/library-read.ts](packages/gatekeeper-context/src/library-read.ts)
- [packages/gatekeeper-context/src/observability.ts](packages/gatekeeper-context/src/observability.ts)
- [packages/gatekeeper-context/tsconfig.json](packages/gatekeeper-context/tsconfig.json)
- [packages/gatekeeper-context/vite.config.ts](packages/gatekeeper-context/vite.config.ts)
- [packages/gatekeeper-context/vitest.config.ts](packages/gatekeeper-context/vitest.config.ts)
- [packages/gatekeeper-context/vitest.node.config.ts](packages/gatekeeper-context/vitest.node.config.ts)
- [packages/gatekeeper-context/worker-configuration.d.ts](packages/gatekeeper-context/worker-configuration.d.ts)
- [packages/gatekeeper-context/wrangler.jsonc](packages/gatekeeper-context/wrangler.jsonc)
- [packages/gatekeeper-scheduler/README.md](packages/gatekeeper-scheduler/README.md)
- [packages/gatekeeper-scheduler/__tests__/driver-state.test.ts](packages/gatekeeper-scheduler/__tests__/driver-state.test.ts)
- [packages/gatekeeper-scheduler/__tests__/schedule-driver.test.ts](packages/gatekeeper-scheduler/__tests__/schedule-driver.test.ts)
- [packages/gatekeeper-scheduler/__tests__/scheduler-core.test.ts](packages/gatekeeper-scheduler/__tests__/scheduler-core.test.ts)
- [packages/gatekeeper-scheduler/__tests__/scheduler.test.ts](packages/gatekeeper-scheduler/__tests__/scheduler.test.ts)
- [packages/gatekeeper-scheduler/__tests__/verifier.test.ts](packages/gatekeeper-scheduler/__tests__/verifier.test.ts)
- [packages/gatekeeper-scheduler/__tests__/worker.ts](packages/gatekeeper-scheduler/__tests__/worker.ts)
- [packages/gatekeeper-scheduler/app/SchedulerPage.tsx](packages/gatekeeper-scheduler/app/SchedulerPage.tsx)
- [packages/gatekeeper-scheduler/app/format.test.ts](packages/gatekeeper-scheduler/app/format.test.ts)
- [packages/gatekeeper-scheduler/app/format.ts](packages/gatekeeper-scheduler/app/format.ts)
- [packages/gatekeeper-scheduler/src/driver-state.ts](packages/gatekeeper-scheduler/src/driver-state.ts)
- [packages/gatekeeper-scheduler/src/schedule-driver.ts](packages/gatekeeper-scheduler/src/schedule-driver.ts)
- [packages/gatekeeper-scheduler/src/scheduler-core.ts](packages/gatekeeper-scheduler/src/scheduler-core.ts)
- [packages/gatekeeper-scheduler/src/types.d.ts](packages/gatekeeper-scheduler/src/types.d.ts)
- [packages/mcp-shared/__tests__/schema-to-ts.test.ts](packages/mcp-shared/__tests__/schema-to-ts.test.ts)

</details>



This section covers the specialized Gatekeepers that provide systemic capabilities to the Cloudflare OS environment: the **Context Library**, which manages organizational knowledge, artifact sync, and agent skills via an embedded application UI, and the **Scheduler**, which enables time-driven and cron-driven gadget invocations through a robust schedule driver state machine.

---

## 1. Context Library Gatekeeper

The Context Library provides a structured repository for markdown, text, and binary documents that AI agents query to gain domain-specific knowledge. It also hosts **Agent Skills**, which are specialized manifests extending agent capabilities.

### 1.1 Architecture & Data Flow

The library partitions documents by sharing domains [packages/gatekeeper-context/src/library-gatekeeper.ts:2-3](). Each user is provisioned a `ContextAccount` entrypoint which manages their private collections and grants access to public collections within the same sharing domain [packages/gatekeeper-context/src/library-gatekeeper.ts:124-126]().

#### Natural Language to Code Entity Bridge: Context Library
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_ACC["User Account Context"]
        NL_COLL["Document Collection"]
        NL_REG["Public Library Registry"]
        NL_SESS["Agent Read Session"]
    end

    subgraph "Code_Entity_Space"
        NL_ACC --> CE_ACC["ContextAccount"]
        NL_COLL --> CE_COLL["ContextCollectionDurableObject"]
        NL_REG --> CE_REG["LibraryRegistryDurableObject"]
        NL_SESS --> CE_SESS["LibraryReadSession"]
        
        CE_ACC --> CE_API["ContextApiImpl"]
        CE_COLL --> CE_STORE["typed-storage"]
    end
```
Sources: [packages/gatekeeper-context/src/library-gatekeeper.ts:124-126](), [packages/gatekeeper-context/src/context-collection.ts:103-132](), [packages/gatekeeper-context/src/context-api.ts:58-58]()

#### Document Lifecycle
1. **Creation**: Users create collections via `ContextApiImpl` methods [packages/gatekeeper-context/src/context-api.ts:126-132]().
2. **Storage**: Metadata and individual file records are persisted inside `ContextCollectionDurableObject` using `typed-storage` [packages/gatekeeper-context/src/context-collection.ts:103-128]().
3. **Indexing**: Collections register in either `UserLibraryDurableObject` (private) or `LibraryRegistryDurableObject` (public) [packages/gatekeeper-context/src/context-api.ts:159-165]().
4. **Retrieval**: Agents access content via `ContextGatekeeper`, which yields a `LibraryReadSession` exposing `search()`, `list()`, and `read()` [packages/gatekeeper-context/src/library-gatekeeper.ts:74-82]().

Sources: [packages/gatekeeper-context/src/library-gatekeeper.ts:74-154](), [packages/gatekeeper-context/src/context-collection.ts:103-132]()

### 1.2 Git & Artifact Sync

The library supports Git-backed collections using the `ARTIFACTS` platform binding [packages/gatekeeper-context/src/context-collection.ts:160-163]().
* **Repository Provisioning**: `#createArtifactRepo()` initializes backing repositories and revokes default tokens [packages/gatekeeper-context/src/context-collection.ts:165-175]().
* **Sync Logic**: `readArtifactRepoDocuments` pulls content updates from the remote branch [packages/gatekeeper-context/src/context-collection.ts:16-17]().
* **Binary Handling**: Binary content types are stored as base64-encoded bytes without a data URI prefix in `ContextRecord` bodies [packages/gatekeeper-context/src/context-collection.ts:77-86]().

Sources: [packages/gatekeeper-context/src/context-collection.ts:16-17](), [packages/gatekeeper-context/src/context-collection.ts:77-175]()

### 1.3 Agent Skill Integration

Documents containing a valid YAML frontmatter manifest are parsed as skills via `parseSkillManifest()` [packages/gatekeeper-context/src/agent-skill.ts:130-159]().
* **Slash Commands**: `ContextSlashCommandProvider` implements `SlashCommandProvider` to expose discovered skills as interactive slash commands (e.g., `/help`) in the agent UI [packages/gatekeeper-context/src/library-gatekeeper.ts:41-66]().
* **Catalog Generation**: `buildContextCatalog()` compiles collections and skill entries into an `AgentCatalog` bound to the agent session [packages/gatekeeper-context/src/agent-skill.ts:79-96]().

Sources: [packages/gatekeeper-context/src/library-gatekeeper.ts:41-66](), [packages/gatekeeper-context/src/agent-skill.ts:38-96]()

### 1.4 Embedded App UI

`ContextAccount.startAppUi()` provisions the embedded management UI for the Context Library [packages/gatekeeper-context/src/library-gatekeeper.ts:147-154]().
* **App Shell**: Renders the bundled file manager SPA (`APP_HTML`) compiled from `ContextLibraryPage.tsx` [packages/gatekeeper-context/src/library-gatekeeper.ts:25-25](), [packages/gatekeeper-context/app/ContextLibraryPage.tsx:1-50]().
* **RPC Capability**: Exposes an `RpcStub` wrapping `ContextApiImpl` for direct file manipulation, collection creation, and git synchronization [packages/gatekeeper-context/src/library-gatekeeper.ts:149-152]().

Sources: [packages/gatekeeper-context/src/library-gatekeeper.ts:147-154](), [packages/gatekeeper-context/app/ContextLibraryPage.tsx:1-50]()

---

## 2. Scheduler Gatekeeper

The Scheduler Gatekeeper enables gadgets to register recurring or one-shot time-driven tasks. It coordinates cron expressions, interval timings, and timezone-aware calendar recurrences.

### 2.1 Schedule Driver & State Machine

The `ScheduleDriver` durable object manages the lifecycle state machine for all scheduled tasks within a workspace.

#### Driver State Machine
```mermaid
stateDiagram-v2
    [*] --> PENDING : "register"
    PENDING --> ACTIVE : "enable"
    ACTIVE --> RUNNING : "trigger"
    RUNNING --> ACTIVE : "success"
    RUNNING --> DEAD : "terminal failure"
    ACTIVE --> FINISHED : "max occurrences reached"
    ACTIVE --> DISABLED : "disable"
```
Sources: [packages/gatekeeper-scheduler/src/schedule-driver.ts](), [packages/gatekeeper-scheduler/src/driver-state.ts]()

#### Natural Language to Code Entity Bridge: Scheduler
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_SPEC["Schedule Spec"]
        NL_DRIVER["Schedule Driver"]
        NL_HOOK["Scheduled Task Hook"]
        NL_UI["Scheduler Management UI"]
    end

    subgraph "Code_Entity_Space"
        NL_SPEC --> CE_SPEC["ScheduleSpec"]
        NL_DRIVER --> CE_DRIVER["ScheduleDriver"]
        NL_HOOK --> CE_HOOK["ScheduledTaskHook"]
        NL_UI --> CE_UI["SchedulerPage"]
        
        CE_DRIVER --> CE_STORAGE["storage.setAlarm"]
        CE_HOOK --> CE_CTRL["ScheduleHookController"]
    end
```
Sources: [packages/gatekeeper-scheduler/src/schedule-types.ts](), [packages/gatekeeper-scheduler/src/schedule-driver.ts](), [packages/gatekeeper-scheduler/src/scheduler.ts]()

Sources: [packages/gatekeeper-scheduler/src/schedule-driver.ts](), [packages/gatekeeper-scheduler/src/schedule-types.ts]()

### 2.2 Key Functions & Classes

* **`ScheduleSessionImpl`**: Exposes the gadget-facing schedule registration API, providing methods such as `every()` for intervals, `calendarAt()` for calendar rules, and `runAt()` for one-shot timestamps [packages/gatekeeper-scheduler/src/scheduler.ts:112-141]().
* **`ScheduleHookController`**: Acts as a `WorkerEntrypoint` linking scheduler alarms to gadget callbacks [packages/gatekeeper-scheduler/src/scheduler.ts:209-214]().

Sources: [packages/gatekeeper-scheduler/src/scheduler.ts:112-214]()

### 2.3 Schedule Specifications (`ScheduleSpec`)

Schedules are typed via the `ScheduleSpec` union:
* `once`: Executes precisely once at `runAt`.
* `interval`: Recur every `everyMs` relative to an `anchorMs`.
* `calendar`: Recur based on `CalendarRule` definitions (timezone, days of week, time of day).

Sources: [packages/gatekeeper-scheduler/src/schedule-types.ts]()

### 2.4 Data Flow: Registration to Invocation

1. **Registration**: A gadget invokes `scheduler.every()` or `scheduler.calendarAt()` via Cap'n Web RPC.
2. **Controller Binding**: `ScheduleSessionImpl` instantiates a `ScheduleHookController` to establish capability bonds [packages/gatekeeper-scheduler/src/scheduler.ts:168-182]().
3. **Persistence**: `ScheduleDriver` writes the schedule state into Durable Object storage (`schedule:workspaceId:scheduleId`) [packages/gatekeeper-scheduler/__tests__/schedule-driver.test.ts:73-78]().
4. **Alarm Execution**: `ScheduleDriver` schedules execution via `storage.setAlarm()`. When triggered, it invokes the `ScheduledTaskHook` on the target gadget and updates execution metadata [packages/gatekeeper-scheduler/__tests__/schedule-driver.test.ts:187-199]().

Sources: [packages/gatekeeper-scheduler/src/scheduler.ts:168-182](), [packages/gatekeeper-scheduler/__tests__/schedule-driver.test.ts:73-199]()

### 2.5 Management UI

`SchedulerPage` provides the frontend interface for monitoring and debugging active, failed, and completed schedules, along with pre-configured prompt starters [packages/gatekeeper-scheduler/app/SchedulerPage.tsx:21-79]().

Sources: [packages/gatekeeper-scheduler/app/SchedulerPage.tsx:21-79]()

---

# Page: Frontend Application

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/workshop-frontend/index.html](packages/workshop-frontend/index.html)
- [packages/workshop-frontend/public/icons/app-192.png](packages/workshop-frontend/public/icons/app-192.png)
- [packages/workshop-frontend/public/icons/app-512.png](packages/workshop-frontend/public/icons/app-512.png)
- [packages/workshop-frontend/public/icons/app-maskable-512.png](packages/workshop-frontend/public/icons/app-maskable-512.png)
- [packages/workshop-frontend/public/icons/apple-touch-icon.png](packages/workshop-frontend/public/icons/apple-touch-icon.png)
- [packages/workshop-frontend/public/manifest.webmanifest](packages/workshop-frontend/public/manifest.webmanifest)
- [packages/workshop-frontend/src/App.tsx](packages/workshop-frontend/src/App.tsx)
- [packages/workshop-frontend/src/LoginPage.tsx](packages/workshop-frontend/src/LoginPage.tsx)
- [packages/workshop-frontend/src/ServerConfigContext.tsx](packages/workshop-frontend/src/ServerConfigContext.tsx)
- [packages/workshop-frontend/src/SignupPage.tsx](packages/workshop-frontend/src/SignupPage.tsx)
- [packages/workshop-frontend/src/components/AppShell/Sidebar.tsx](packages/workshop-frontend/src/components/AppShell/Sidebar.tsx)
- [packages/workshop-frontend/src/components/BlueprintList.tsx](packages/workshop-frontend/src/components/BlueprintList.tsx)
- [packages/workshop-frontend/src/components/Header.tsx](packages/workshop-frontend/src/components/Header.tsx)
- [packages/workshop-frontend/src/main.tsx](packages/workshop-frontend/src/main.tsx)
- [packages/workshop-frontend/src/routes/blueprints.tsx](packages/workshop-frontend/src/routes/blueprints.tsx)
- [packages/workshop-frontend/src/routes/context.tsx](packages/workshop-frontend/src/routes/context.tsx)
- [packages/workshop-frontend/src/routes/workspaces.tsx](packages/workshop-frontend/src/routes/workspaces.tsx)

</details>



The `workshop-frontend` is a Single Page Application (SPA) built with **React** and **TanStack Router** [packages/workshop-frontend/src/main.tsx:1-9](). It serves as the primary interface for Cloudflare OS, providing a unified shell for workspace collaboration, AI agent interaction, and capability management via Gatekeepers.

The frontend communicates with the backend kernel primarily through a long-lived **WebSocket RPC** connection using the `capnweb` library [packages/workshop-frontend/src/main.tsx:4-90]().

## Connection Lifecycle & RPC

The application establishes a persistent WebSocket connection to the backend immediately upon initialization [packages/workshop-frontend/src/main.tsx:86-93](). This connection carries all RPC traffic between the client and the Durable Objects in the kernel.

*   **Session Management**: Connections are managed as global state to prevent React's development-mode double-mounting from creating redundant WebSockets [packages/workshop-frontend/src/main.tsx:58-75]().
*   **Automatic Reconnection**: The system implements a jittered exponential backoff strategy and probe timeouts for broken connections [packages/workshop-frontend/src/main.tsx:99-128]().
*   **Public API**: The initial connection targets a `PublicApi` stub, which allows for unauthenticated actions like `login` and `createAccount` [packages/workshop-frontend/src/main.tsx:22-46]().
*   **Contextual RPC**: Once authenticated, contextual stubs are provided for all user-scoped operations [packages/workshop-frontend/src/main.tsx:5-9]()

Title: "WebSocket RPC Connection and Routing Architecture"
```mermaid
graph TD
    subgraph "Browser [workshop-frontend]"
        Main["main.tsx"]
        RpcCtx["RpcContext.tsx"]
        AuthCtx["AuthContext.tsx"]
        Router["router.ts"]
    end

    subgraph "Backend [workshop-backend]"
        RouterWorker["Router Worker"]
        UserDO["UserDurableObject"]
        OverseerDO["OverseerDurableObject"]
    end

    Main -->|"newWebSocketRpcSession()"| RouterWorker
    RpcCtx -->|"provides PublicApi stub"| Router
    AuthCtx -->|"upgrades to AuthenticatedApi"| UserDO
    RouterWorker -->|"routes by Auth Token"| UserDO
    UserDO -->|"proxies to"| OverseerDO
```
Sources: [packages/workshop-frontend/src/main.tsx:58-145](), [packages/workshop-frontend/src/main.tsx:5-9]()

## Authentication Flow

Authentication is handled via a combination of local credentials (password-based) and OAuth-mediated Gatekeeper logins.

1.  **Login Initialization**: The `LoginPage` queries the server for `ServerConfig` to determine which authentication methods (Password vs. OAuth Vendors) are enabled [packages/workshop-frontend/src/LoginPage.tsx:25-86]().
2.  **Credential Submission**: For password auth, the frontend hashes the password client-side using Argon2id (via `hashPassword`) before transmission [packages/workshop-frontend/src/LoginPage.tsx:38-39]().
3.  **Token Persistence**: Upon successful login, an `authToken` is stored in `localStorage` [packages/workshop-frontend/src/LoginPage.tsx:41-43](). Account creation is similarly handled via `SignupPage` [packages/workshop-frontend/src/SignupPage.tsx:61-86]().
4.  **Dev Auto-Login**: In development environments, the system can bypass the login screen by automatically creating/signing into a configured development account [packages/workshop-frontend/src/main.tsx:22-46]().

Title: "Authentication Flow and Credential Handling"
```mermaid
graph TD
    subgraph "Client [workshop-frontend]"
        Login["LoginPage.tsx"]
        Signup["SignupPage.tsx"]
        Hash["passwordHash.ts"]
        Storage["localStorage"]
    end

    subgraph "Server [workshop-backend]"
        PublicApi["PublicApi Stub"]
        UserDO["UserDurableObject"]
    end

    Login -->|"hashPassword()"| Hash
    Hash -->|"login()"| PublicApi
    Signup -->|"createAccount()"| PublicApi
    PublicApi -->|"returns token"| UserDO
    UserDO -->|"store authToken"| Storage
```
Sources: [packages/workshop-frontend/src/LoginPage.tsx:31-55](), [packages/workshop-frontend/src/SignupPage.tsx:61-86](), [packages/workshop-frontend/src/main.tsx:22-46]()

## UI Architecture & Styling

The UI is built using the **Kumo** design system, a set of React components tailored for Cloudflare's internal tools, supplemented by Tailwind CSS for layout [packages/workshop-frontend/src/LoginPage.tsx:6-6]().

*   **App Shell**: A persistent sidebar and header manage navigation across Workspaces, Blueprints, and Gatekeeper apps, driven by TanStack Router file-based routes [packages/workshop-frontend/src/main.tsx:3-9]().
*   **Theming**: Supports Light and Dark modes with semantic color overrides and custom CSS variables [packages/workshop-frontend/src/main.tsx:8-12]().
*   **Sandbox Security**: Specialized views like Gadget UI frames utilize strict Content Security Policies (`frame-src srcdoc:;`) to securely isolate sandboxed applications [packages/workshop-frontend/index.html:8-8]().

Title: "Frontend Router and Component Shell Structure"
```mermaid
graph TD
    subgraph "TanStack Router"
        Root["main.tsx"]
        Index["Header.tsx"]
        Blueprints["blueprints.tsx"]
    end

    subgraph "Subsystem UI"
        Shell["App Shell & Navigation"]
        WorkspaceUI["Workspace & Gadget UI"]
        Chat["Chat Interface & Composer"]
        GatekeeperUI["GatekeeperModal"]
        AuthSettings["LoginPage.tsx & SignupPage.tsx"]
    end

    Root --> Index
    Index --> Shell
    Blueprints --> WorkspaceUI
```
Sources: [packages/workshop-frontend/src/main.tsx:1-9](), [packages/workshop-frontend/index.html:1-17]()

## Subsystems

The frontend application is divided into several functional subsystems, detailed in their respective child pages:

*   **[App Shell & Navigation](#4.1)**: Covers the application shell (`AppShell`, `Sidebar`, `Header`), route structure, Command Palette, `SidebarGadgetRow`, `UserMenu`, `OnboardingWizard`, blueprint/output/explore routes, and dynamic injection of gatekeeper apps [packages/workshop-frontend/src/components/Header.tsx:1-203](), [packages/workshop-frontend/src/routes/blueprints.tsx:1-30]().
*   **[Workspace & Gadget UI](#4.2)**: Covers the Gadget editor interface: `GadgetUI` iframe sandbox, `WorkpieceCodeInterface` (CodeMirror editor, FileBrowser, diffs, otClient), file transfers, Activity/action history, workspace open errors, and the `GadgetUseView`.
*   **[Chat Interface & Composer](#4.3)**: Covers `ChatInterface` rendering (markdown, live edit previews, compaction display), the `ChatComposer` with inline items and slash commands, attachment handling, format menu, and the home prompt flow.
*   **[Gatekeeper & Connection Management UI](#4.4)**: Covers `GatekeeperModal` (account chooser, resource configurator iframe flow), `BlueprintLandingPage` binding resolution, `ConnectConnectorModal`, `ResourcePicker`, `ObserverConfigModal`, `SandboxedResourceConfigurator`, and connection chips/icons.
*   **[Authentication & Settings UI](#4.5)**: Covers `LoginPage` (password + OAuth vendor buttons), `SignupPage`, `ProtectedRoute`/`AuthContext`/`useAuth`, `SettingsPage` (profile, avatar, password change), `AddModelModal`, admin models panel, billing/usage settings, `AdminPage`, and `ServerConfig`/branding injection [packages/workshop-frontend/src/LoginPage.tsx:1-187](), [packages/workshop-frontend/src/SignupPage.tsx:1-245]().

Sources: [packages/workshop-frontend/src/components/Header.tsx:1-203](), [packages/workshop-frontend/src/routes/blueprints.tsx:1-30](), [packages/workshop-frontend/src/LoginPage.tsx:1-187](), [packages/workshop-frontend/src/SignupPage.tsx:1-245]()

---

# Page: App Shell & Navigation

# App Shell & Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/workshop-frontend/src/GadgetEditor.blueprintUpdate.test.tsx](packages/workshop-frontend/src/GadgetEditor.blueprintUpdate.test.tsx)
- [packages/workshop-frontend/src/ObserverConfigModal.test.tsx](packages/workshop-frontend/src/ObserverConfigModal.test.tsx)
- [packages/workshop-frontend/src/ObserverConfigModal.tsx](packages/workshop-frontend/src/ObserverConfigModal.tsx)
- [packages/workshop-frontend/src/OnboardingWizard.tsx](packages/workshop-frontend/src/OnboardingWizard.tsx)
- [packages/workshop-frontend/src/SandboxedGatekeeperApp.test.tsx](packages/workshop-frontend/src/SandboxedGatekeeperApp.test.tsx)
- [packages/workshop-frontend/src/SandboxedGatekeeperApp.tsx](packages/workshop-frontend/src/SandboxedGatekeeperApp.tsx)
- [packages/workshop-frontend/src/components/AppShell/AppShell.test.tsx](packages/workshop-frontend/src/components/AppShell/AppShell.test.tsx)
- [packages/workshop-frontend/src/components/AppShell/AppShell.tsx](packages/workshop-frontend/src/components/AppShell/AppShell.tsx)
- [packages/workshop-frontend/src/components/AppShell/CommandPalette.tsx](packages/workshop-frontend/src/components/AppShell/CommandPalette.tsx)
- [packages/workshop-frontend/src/components/AppShell/SidebarGadgetRow.tsx](packages/workshop-frontend/src/components/AppShell/SidebarGadgetRow.tsx)
- [packages/workshop-frontend/src/components/AppShell/SidebarWorkspaces.tsx](packages/workshop-frontend/src/components/AppShell/SidebarWorkspaces.tsx)
- [packages/workshop-frontend/src/components/ComingSoonPreview.tsx](packages/workshop-frontend/src/components/ComingSoonPreview.tsx)
- [packages/workshop-frontend/src/components/ConnectConnectorModal.tsx](packages/workshop-frontend/src/components/ConnectConnectorModal.tsx)
- [packages/workshop-frontend/src/components/ConnectionChips.tsx](packages/workshop-frontend/src/components/ConnectionChips.tsx)
- [packages/workshop-frontend/src/components/GadgetList.tsx](packages/workshop-frontend/src/components/GadgetList.tsx)
- [packages/workshop-frontend/src/components/ReconnectingChip.tsx](packages/workshop-frontend/src/components/ReconnectingChip.tsx)
- [packages/workshop-frontend/src/components/UserMenu.tsx](packages/workshop-frontend/src/components/UserMenu.tsx)
- [packages/workshop-frontend/src/components/menuStyles.ts](packages/workshop-frontend/src/components/menuStyles.ts)
- [packages/workshop-frontend/src/features/notifications/NotificationBridge.test.tsx](packages/workshop-frontend/src/features/notifications/NotificationBridge.test.tsx)
- [packages/workshop-frontend/src/features/notifications/NotificationBridge.tsx](packages/workshop-frontend/src/features/notifications/NotificationBridge.tsx)
- [packages/workshop-frontend/src/features/notifications/visibleChat.ts](packages/workshop-frontend/src/features/notifications/visibleChat.ts)
- [packages/workshop-frontend/src/homePromptFlow.test.tsx](packages/workshop-frontend/src/homePromptFlow.test.tsx)
- [packages/workshop-frontend/src/routes/gatekeepers.tsx](packages/workshop-frontend/src/routes/gatekeepers.tsx)
- [packages/workshop-frontend/src/routes/index.tsx](packages/workshop-frontend/src/routes/index.tsx)
- [packages/workshop-frontend/src/routes/outputs.tsx](packages/workshop-frontend/src/routes/outputs.tsx)
- [packages/workshop-frontend/src/styles.css](packages/workshop-frontend/src/styles.css)

</details>



This page covers the application shell (`AppShell`, `Sidebar`, `Header`), route structure, Command Palette (`CommandPalette`), `SidebarGadgetRow`, `UserMenu`, `OnboardingWizard`, blueprint/output/explore routes, and dynamic injection of gatekeeper apps via the frontend SPA architecture.

---

## 1. Application Layout (`AppShell` & `Header`)

The Cloudflare OS application shell provides a persistent interface for navigating workspaces, blueprints, and gatekeeper connections. It is built as a Single Page Application (SPA) using React and TanStack Router.

The `AppShell` component manages the persistent left-rail navigation (`Sidebar`), top notification header (`TopBarNotice`, connection lost chips), and routed content via TanStack Router outlets [packages/workshop-frontend/src/components/AppShell/AppShell.tsx:31-45]().

### Layout Structure & Persistence
- **Sidebar Collapse State**: The sidebar collapse state is persisted across sessions using `localStorage` with the key `gadgets:sidebar-collapsed` [packages/workshop-frontend/src/components/AppShell/AppShell.tsx:11-20]().
- **Mobile Navigation Drawer**: On viewports below the `md` breakpoint, the sidebar transitions into an overlay drawer. The drawer traps focus via a custom `keydown` listener and automatically closes upon navigation changes by watching `useRouterState` [packages/workshop-frontend/src/components/AppShell/AppShell.tsx:48-89]().
- **Fullscreen Routing**: Workspace editing routes (such as `GadgetUI`) render fullscreen without the standard shell chrome by branching in the root route [packages/workshop-frontend/src/routes/__root.tsx:180-187]().

Title: App Shell Component Hierarchy & Entity Mapping
```mermaid
graph TD
    subgraph "Code Entity Space"
        AS["AppShell.tsx (AppShell)"] --> SB["Sidebar.tsx (Sidebar)"]
        AS --> CP["CommandPalette.tsx (CommandPalette)"]
        SB --> SGR["SidebarGadgetRow.tsx (SidebarGadgetRow)"]
        SB --> GKA["useGatekeeperApps.ts (GatekeeperApps)"]
        TN["TopBarNotice.tsx (TopBarNotice)"] -.-> AS
        UM["UserMenu.tsx (UserMenu)"] -.-> SB
    end
    
    subgraph "Natural Language Space"
        AS -->|"Renders Chrome"| Layout["Persistent Rail & Top Bar"]
        SB -->|"Organizes Navigation"| Nav["Workspaces, Favorites & Utilities"]
        CP -->|"Global Search"| Palette["⌘K Command Palette Overlay"]
    end
```
Sources: [packages/workshop-frontend/src/components/AppShell/AppShell.tsx:1-114](), [packages/workshop-frontend/src/components/AppShell/SidebarGadgetRow.tsx:18-35]()

---

## 2. Sidebar & Navigation Elements

The sidebar organizes user workspaces, favorites, recent items, system utility pages, and dynamically injected gatekeeper applications.

### Workspace Rows (`SidebarGadgetRow`)
Each workspace in the sidebar is rendered via `SidebarGadgetRow`, providing:
- **Monogram Avatars**: Generated from workspace titles (`initials`) [packages/workshop-frontend/src/components/AppShell/SidebarGadgetRow.tsx:11-16]().
- **Inline Renaming**: An interactive input field activated via the overflow dropdown menu, supporting `Enter` commit, `Escape` cancellation, and IME composition guards [packages/workshop-frontend/src/components/AppShell/SidebarGadgetRow.tsx:40-57]().
- **Quick Actions**: Dropdown menu triggers for renaming, starring/favoriting, sharing, notifications, and deleting/dismissing workspaces [packages/workshop-frontend/src/components/AppShell/SidebarGadgetRow.tsx:104-152]().

### Dynamic Gatekeeper Apps Injection
The sidebar and header dynamically append custom gatekeeper applications (`useGatekeeperApps`) that expose vendor-specific iframe dashboards or tool portals [packages/workshop-frontend/src/routes/gatekeepers.tsx:1-31](). These apps register their routes dynamically into the TanStack Router tree at runtime.

### Command Palette (`CommandPalette`)
Triggered globally via `⌘K` or `Ctrl+K`, `CommandPalette` provides instant keyboard-driven navigation and action dispatching [packages/workshop-frontend/src/components/AppShell/CommandPalette.tsx:93-107]().
- **Caching**: Results from `listGadgets`, `listOwnBlueprints`, `listLibraryBlueprints`, and `listOutputFormats` are cached in a module-level variable (`paletteCache`) with a 30-second TTL to avoid redundant RPC round-trips while maintaining freshness [packages/workshop-frontend/src/components/AppShell/CommandPalette.tsx:36-40]().
- **Fuzzy Matching**: Implements a lightweight subsequence matching algorithm (`fuzzyMatch`) that calculates relevance scores, consecutive run bonuses, and word-boundary weightings, returning character indices for visual bolding (`highlight`) [packages/workshop-frontend/src/components/AppShell/CommandPalette.tsx:76-135]().

Sources: [packages/workshop-frontend/src/components/AppShell/SidebarGadgetRow.tsx:1-161](), [packages/workshop-frontend/src/components/AppShell/SidebarWorkspaces.tsx:41-170]()

---

## 3. Sandboxed Gatekeeper Apps Integration

The frontend hosts custom gatekeeper web applications inside sandboxed iframes managed by `SandboxedGatekeeperApp.tsx` and orchestrated via Cap'n Web RPC over `MessageChannel` message ports [packages/workshop-frontend/src/SandboxedGatekeeperApp.tsx:1-85]().

### Host Capability (`GatekeeperAppHostImpl`)
The host exposes an `RpcTarget` subclass (`GatekeeperAppHostImpl`) that wraps vendor capabilities with rate-limiting (`createRateLimitedCapability`) and provides secure bridge methods [packages/workshop-frontend/src/SandboxedGatekeeperApp.tsx:97-145]():
- `openWorkspace(workspaceId, gadgetId)`: Validates and navigates the host router to specific workspaces [packages/workshop-frontend/src/SandboxedGatekeeperApp.tsx:149-151]().
- `resolveWorkspaceTitles(ids)`: Batch-resolves live workspace titles with a bounded cache TTL to prevent information leakage while avoiding stale titles [packages/workshop-frontend/src/SandboxedGatekeeperApp.tsx:155-160]().
- `subscribeTheme(receiver)`: Registers theme receivers for dynamic light/dark mode and accent color propagation [packages/workshop-frontend/src/SandboxedGatekeeperApp.tsx:1-15]().
- `setPresenting(active)`: Resizes the sandboxed iframe into a full-viewport overlay for application-level modals [packages/workshop-frontend/src/SandboxedGatekeeperApp.tsx:33-36]().

Title: Gatekeeper App MessagePort RPC Data Flow
```mermaid
sequenceDiagram
    participant I as "SandboxedGatekeeperApp.tsx (Iframe)"
    participant H as "SandboxedGatekeeperApp (GatekeeperAppHostImpl)"
    participant R as "TanStack Router"
    participant A as "AuthContext (AuthenticatedApi)"

    I->>H: subscribeTheme(receiver)
    H-->>I: GatekeeperAppTheme (mode, accentColor)
    I->>H: openWorkspace(workspaceId, gadgetId)
    H->>H: parseGatekeeperAppWorkspaceTarget()
    H->>R: navigate({ to: "/workspace/$id" })
    I->>H: resolveWorkspaceTitles(ids)
    H->>A: listGadgets()
    A-->>H: GadgetMetadataWithTimestamps[]
    H-->>I: (string | null)[]
```
Sources: [packages/workshop-frontend/src/SandboxedGatekeeperApp.tsx:81-165](), [packages/workshop-frontend/src/components/ConnectConnectorModal.tsx:11-37]()

---

## 4. Blueprint, Output, and Explore Routes

TanStack Router handles type-safe application navigation across several primary functional routes:

| Route | Component File | Purpose |
| :--- | :--- | :--- |
| `/` | `packages/workshop-frontend/src/routes/index.tsx` | Home page launcher with prompt composer and recent workspaces. |
| `/workspace/$id` | `packages/workshop-frontend/src/routes/workspace/$id.tsx` | Fullscreen gadget editor (`GadgetUI`). |
| `/blueprints` | `packages/workshop-frontend/src/routes/blueprints.tsx` | Aggregated user and library blueprints list (`BlueprintList`). |
| `/blueprint/$id` | `packages/workshop-frontend/src/BlueprintLandingPage.tsx` | Detailed blueprint binding resolution and instantiation view. |
| `/outputs` | `packages/workshop-frontend/src/routes/outputs.tsx` | Aggregated artifact and output explorer across workspaces. |
| `/explore` | `packages/workshop-frontend/src/routes/explore.tsx` | Public blueprint and gadget discovery repository. |
| `/gatekeepers` | `packages/workshop-frontend/src/routes/gatekeepers.tsx` | Management UI for external service connections and credentials. |

### Blueprint Listing & Navigation
The router integrates with `SidebarWorkspaces` and search parameters to manage active context, loading states, and workspace switching via `useNavigate` [packages/workshop-frontend/src/routes/index.tsx:3-42]().

Sources: [packages/workshop-frontend/src/routes/index.tsx:1-42](), [packages/workshop-frontend/src/routes/gatekeepers.tsx:1-34]()

---

## 5. Onboarding & Setup

When a user initializes an unauthenticated or fresh session, the root application guard triggers the `OnboardingWizard` before granting access to the main `AppShell` [packages/workshop-frontend/src/OnboardingWizard.tsx:66-80]().

### Onboarding Steps
1. **Profile Setup**: Configuring display names and avatar images [packages/workshop-frontend/src/OnboardingWizard.tsx:82-89]().
2. **Model Selection**: Choosing default LLM routing tiers [packages/workshop-frontend/src/OnboardingWizard.tsx:91-98]().
3. **Connection Management**: Prompting initial service gatekeeper integrations [packages/workshop-frontend/src/OnboardingWizard.tsx:99-108]().

Title: Onboarding Flow Architecture
```mermaid
graph TD
    subgraph "Code Entity Space"
        RT["__root.tsx (Route Guard)"] --> OW["OnboardingWizard.tsx"]
        OW --> API["AuthenticatedApi (RPC)"]
        OW --> AS["UserDurableObject"]
    end

    subgraph "Natural Language Space"
        RT -->|"Check Completion"| Check["Is Onboarding Completed?"]
        Check -->|"False"| Wizard["Render Onboarding Steps"]
        Wizard -->|"Profile & Model Setup"| Complete["Mark Complete & Enter AppShell"]
    end
```
Sources: [packages/workshop-frontend/src/OnboardingWizard.tsx:66-114](), [packages/workshop-frontend/src/routes/index.tsx:51-88]()

---

## 6. User Menu & Profile

The `UserMenu` component provides access to account management utilities via a Kumo dropdown menu.
- **Avatar Resolution**: Fetches and compresses custom user avatars for display [packages/workshop-frontend/src/OnboardingWizard.tsx:31-33]().
- **Role Gating**: Conditionally renders administrative links based on user role authorization [packages/workshop-frontend/src/components/AppShell/SidebarWorkspaces.tsx:89-91]().
- **Session Termination**: Clears local session tokens and resets WebSocket RPC connections upon sign out.

Sources: [packages/workshop-frontend/src/OnboardingWizard.tsx:31-33](), [packages/workshop-frontend/src/components/AppShell/SidebarWorkspaces.tsx:89-91]()

---

# Page: Workspace & Gadget UI

# Workspace & Gadget UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/integration-tests/__tests__/workshop-agent-create-resource.test.ts](packages/integration-tests/__tests__/workshop-agent-create-resource.test.ts)
- [packages/workshop-backend/__tests__/gadget-export.test.ts](packages/workshop-backend/__tests__/gadget-export.test.ts)
- [packages/workshop-backend/__tests__/git-store.test.ts](packages/workshop-backend/__tests__/git-store.test.ts)
- [packages/workshop-backend/__tests__/open-gadget-errors.test.ts](packages/workshop-backend/__tests__/open-gadget-errors.test.ts)
- [packages/workshop-backend/__tests__/worktrees.test.ts](packages/workshop-backend/__tests__/worktrees.test.ts)
- [packages/workshop-backend/src/exports-binding.d.ts](packages/workshop-backend/src/exports-binding.d.ts)
- [packages/workshop-backend/src/gadget-export.ts](packages/workshop-backend/src/gadget-export.ts)
- [packages/workshop-backend/src/git-store.ts](packages/workshop-backend/src/git-store.ts)
- [packages/workshop-frontend/src/Activity.test.tsx](packages/workshop-frontend/src/Activity.test.tsx)
- [packages/workshop-frontend/src/GadgetExportMenu.test.tsx](packages/workshop-frontend/src/GadgetExportMenu.test.tsx)
- [packages/workshop-frontend/src/GadgetExportMenu.tsx](packages/workshop-frontend/src/GadgetExportMenu.tsx)
- [packages/workshop-frontend/src/GadgetUI.integration.test.tsx](packages/workshop-frontend/src/GadgetUI.integration.test.tsx)
- [packages/workshop-frontend/src/GadgetUI.tsx](packages/workshop-frontend/src/GadgetUI.tsx)
- [packages/workshop-frontend/src/components/WorkspaceOpenErrorPage.test.tsx](packages/workshop-frontend/src/components/WorkspaceOpenErrorPage.test.tsx)
- [packages/workshop-frontend/src/components/WorkspaceOpenErrorPage.tsx](packages/workshop-frontend/src/components/WorkspaceOpenErrorPage.tsx)
- [packages/workshop-frontend/src/components/vendorColors.ts](packages/workshop-frontend/src/components/vendorColors.ts)
- [packages/workshop-frontend/src/features/code/FileBrowser.tsx](packages/workshop-frontend/src/features/code/FileBrowser.tsx)
- [packages/workshop-frontend/src/features/code/WorkpieceCodeInterface.tsx](packages/workshop-frontend/src/features/code/WorkpieceCodeInterface.tsx)
- [packages/workshop-frontend/src/features/code/otClient.test.ts](packages/workshop-frontend/src/features/code/otClient.test.ts)
- [packages/workshop-frontend/src/features/code/otClient.ts](packages/workshop-frontend/src/features/code/otClient.ts)
- [packages/workshop-frontend/src/features/code/workpieceTree.test.ts](packages/workshop-frontend/src/features/code/workpieceTree.test.ts)
- [packages/workshop-frontend/src/features/code/workpieceTree.ts](packages/workshop-frontend/src/features/code/workpieceTree.ts)
- [packages/workshop-frontend/src/fileTransfers.test.ts](packages/workshop-frontend/src/fileTransfers.test.ts)
- [packages/workshop-frontend/src/fileTransfers.ts](packages/workshop-frontend/src/fileTransfers.ts)
- [packages/workshop-frontend/src/useResolveAction.tsx](packages/workshop-frontend/src/useResolveAction.tsx)
- [packages/workshop-frontend/src/useWorkspaceOpen.test.tsx](packages/workshop-frontend/src/useWorkspaceOpen.test.tsx)
- [packages/workshop-frontend/src/useWorkspaceOpen.ts](packages/workshop-frontend/src/useWorkspaceOpen.ts)
- [packages/workshop-shared/src/code-change.ts](packages/workshop-shared/src/code-change.ts)
- [plans/step-transactionality.md](plans/step-transactionality.md)

</details>



The Gadget Workshop frontend provides a high-fidelity development and execution environment for sandboxed AI-powered applications. This interface facilitates real-time collaboration, code editing via CodeMirror and OT-synchronized documents, file management, activity auditing, workspace loading/error management, and restricted "use" views.

---

## Gadget Execution & Sandboxing (`GadgetUI`)

Gadgets are executed within a strictly sandboxed `iframe` to isolate the host application from potentially untrusted gadget code. The `GadgetUI` component manages the lifecycle of this sandbox and the communication bridge between the frontend and the gadget's backend Durable Object.

### GadgetUI Implementation

The `GadgetUI` component handles the injection of a communication layer into the sandboxed frame. It uses a doubly-nested `data:` URL to inject the bundled Cap'n Web module (`CAPNWEB_BUNDLE`) and a client prefix that establishes a `MessageChannel` for RPC communication [packages/workshop-frontend/src/GadgetUI.tsx:7-33]().

Key features of the sandbox include:
* **RPC Handshake**: The iframe posts a `"handshake"` message to the parent frame, providing a `MessagePort` that initializes a `newMessagePortRpcSession` [packages/workshop-frontend/src/GadgetUI.tsx:28-33]().
* **Console Forwarding**: The `console` object inside the gadget is monkey-patched to forward logs (`debug`, `info`, `log`, `warn`, `error`) to the parent frame via `postMessage` [packages/workshop-frontend/src/GadgetUI.tsx:35-49]().
* **Security Headers**: The sandbox is protected by a strict Content Security Policy (CSP) that blocks all external network requests (`connect-src 'none'`), form actions, and base URIs [packages/workshop-frontend/src/GadgetUI.tsx:105-116]().
* **Input & Navigation Guardrails**: Programmatic popups via `window.open` are blocked [packages/workshop-frontend/src/GadgetUI.tsx:51-60](). The iframe explicitly forwards `Escape` key events to the parent to allow exiting fullscreen modes, as sandboxed iframes otherwise capture these events [packages/workshop-frontend/src/GadgetUI.tsx:62-69]().

Sources: `[packages/workshop-frontend/src/GadgetUI.tsx:1-116]()`, `[packages/workshop-frontend/src/GadgetUI.integration.test.tsx:179-202]()`

---

## Code Interface & Collaborative Editing (`WorkpieceCodeInterface`)

The `WorkpieceCodeInterface` provides the primary IDE experience, integrating a file system view (`FileBrowser`) with CodeMirror text editors and an OT client.

### Code Synchronization (`ChatOtClient`)

Uncommitted code changes within a chat are managed by a sparse client (`ChatOtClient` in `otClient.ts`) [packages/workshop-frontend/src/features/code/WorkpieceCodeInterface.tsx:57-75]().
* **Durable State & Epochs**: The client derives chat content from pin base trees, epoch changes, and accepted remote rows (`ChatCodeChanges`).
* **First-Keystroke Pin Flow**: Unpinned gadgets track mainline head live. The first local edit seeds the client's content and declares the pin on its next submission (`ensureFileEditable`).

### UI Subsystems
1. **FileBrowser**: Manages the file tree, file creation, deletion, renaming, and downloads [packages/workshop-frontend/src/features/code/FileBrowser.tsx:1-20]().
2. **CodeEditor**: A text editor supporting OT binding through an `EditSession` contract [packages/workshop-frontend/src/features/code/WorkpieceCodeInterface.tsx:10-12]().
3. **CodeDiffEditor**: Used for in-chat proposed edits, rendering side-by-side or stacked diff models [packages/workshop-frontend/src/features/code/WorkpieceCodeInterface.tsx:12-13]().

### Natural Language to Code Entity Space: Code Editing

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Editor[""The Code Editor""]
        NL_Files[""The File Browser""]
        NL_Sync[""Real-Time OT Code Sync""]
    end

    subgraph "Code Entity Space"
        NL_Editor --> CE[""CodeEditor.tsx""]
        NL_Files --> FB[""FileBrowser.tsx""]
        NL_Sync --> OC[""ChatOtClient (otClient.ts)""]
        CE --> WCI[""WorkpieceCodeInterface.tsx""]
        FB --> WCI
        OC --> WCI
    end
```

Sources: `[packages/workshop-frontend/src/features/code/WorkpieceCodeInterface.tsx:1-111]`, `[packages/workshop-frontend/src/features/code/FileBrowser.tsx:1-20]()`

---

## File Sidebar & Transfers (`fileTransfers.ts` & `GadgetExportMenu`)

The frontend supports robust file transfers, helper functions for downloads, and custom export generation from gadgets.

* **File Transfers (`fileTransfers.ts`)**: Implements safe filename sanitization (`makeExportFilename`, `makeBlueprintFilename`), browser stream downloads via `saveStreamToFile` using the File System Access API (`showSaveFilePicker`), and Blob-based fallback links [packages/workshop-frontend/src/fileTransfers.ts:1-100]().
* **Export Menu (`GadgetExportMenu.tsx`)**: Queries available custom export formats from the gadget worker entrypoint (`ExportHandler`) via `getExportFormats(chatId)` and streams results directly to the user [packages/workshop-frontend/src/GadgetExportMenu.tsx:16-80]().
* **Backend Export Validator (`gadget-export.ts`)**: Validates browser vs server export modes, MIME types, extension restrictions, and sets platform timeouts (`ExportHandler`) [packages/workshop-backend/src/gadget-export.ts:1-153]().

Sources: `[packages/workshop-frontend/src/fileTransfers.ts:1-101]`, `[packages/workshop-frontend/src/GadgetExportMenu.tsx:1-146]`, `[packages/workshop-backend/src/gadget-export.ts:1-153]()`

---

## Activity & Action History (`Activity.tsx`)

The `Activity` component provides auditing and review capabilities for gatekeeper actions, observations, and hooks [packages/workshop-frontend/src/Activity.test.tsx:23-74]().
* **View Modes**: Switches between `'review'` (pending requests), `'history'` (action logs with filters for actions, observations, and hooks), and `'auto'` (auto-approval configuration) [packages/workshop-frontend/src/Activity.test.tsx:23-47]().
* **Status Presentation**: Formats action states (`pending`, `rejected`, `approved`, `observed`) with dedicated indicator dots and type descriptions.

Sources: `[packages/workshop-frontend/src/Activity.test.tsx:23-74]()`

---

## Workspace Open Errors & Loading States (`useWorkspaceOpen.ts`)

Loading a workspace involves opening an RPC session to the `OverseerDurableObject` through `useWorkspaceOpen` [packages/workshop-frontend/src/useWorkspaceOpen.ts:39-180]().

* **Error Classification**: Distinguishes between network failures, missing shares, expired keys, and permission errors via `classifyWorkspaceOpenFailure` and renders appropriate views through `WorkspaceOpenErrorPage` [packages/workshop-frontend/src/useWorkspaceOpen.ts:140-167]().
* **Observer Handshake**: Implements the `ObserverConfigCallback` target to intercept missing service bindings when opening a workspace as a collaborator, prompting the user to select accounts via modal [packages/workshop-frontend/src/useWorkspaceOpen.ts:96-117]().

### Natural Language to Code Entity Space: Workspace Opening

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Open[""Open Workspace Request""]
        NL_Observer[""Observer Account Config""]
        NL_Err[""Workspace Load Error Handler""]
    end

    subgraph "Code Entity Space"
        NL_Open --> UWO[""useWorkspaceOpen.ts (openWorkspace)""]
        NL_Observer --> OCB[""ObserverConfigCallback (RpcTarget)""]
        NL_Err --> CWF[""classifyWorkspaceOpenFailure""]
        CWF --> WEP[""WorkspaceOpenErrorPage.tsx""]
    end
```

Sources: `[packages/workshop-frontend/src/useWorkspaceOpen.ts:39-180]()`

---

## Gadget Use View (`GadgetUseView`)

The `GadgetUseView` provides a minimal, "use"-only experience for collaborators holding the `use` role.
* **Restricted Layout**: Deliberately omits the chat sidebar, code editor, connection settings, and workspace activity logs [packages/workshop-frontend/src/GadgetUseView.tsx:20-27]().
* **Top Bar & Gadget Picker**: Renders a shared top bar with site branding, metadata title, an export menu (`GadgetExportMenu`), and a multi-gadget selector when a workspace contains more than one gadget [packages/workshop-frontend/src/GadgetUseView.tsx:60-125]().
* **Isolated Sandbox**: Embeds the selected gadget via `GadgetUI` [packages/workshop-frontend/src/GadgetUseView.tsx:148-161]().

### Role-Based Component Mapping

```mermaid
graph LR
    subgraph "Collaborator Roles"
        BuildRole["""Build" Role"]
        UseRole["""Use" Role"]
    end

    subgraph "UI Components"
        BuildRole --> WCI["WorkpieceCodeInterface"]
        BuildRole --> CI["ChatInterface"]
        UseRole --> GUV["GadgetUseView"]
        GUV --> GUI["GadgetUI"]
        GUV --> GEM["GadgetExportMenu"]
    end
```

Sources: `[packages/workshop-frontend/src/GadgetUseView.tsx:20-161]()`

---

# Page: Chat Interface & Composer

# Chat Interface & Composer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/gatekeeper-notion/src/notion-logo.svg](packages/gatekeeper-notion/src/notion-logo.svg)
- [packages/workshop-backend/__tests__/chat-attachment-validation.test.ts](packages/workshop-backend/__tests__/chat-attachment-validation.test.ts)
- [packages/workshop-backend/src/chat-attachment-validation.ts](packages/workshop-backend/src/chat-attachment-validation.ts)
- [packages/workshop-frontend/src/CapsuleOverlay.module.css](packages/workshop-frontend/src/CapsuleOverlay.module.css)
- [packages/workshop-frontend/src/CapsuleOverlay.tsx](packages/workshop-frontend/src/CapsuleOverlay.tsx)
- [packages/workshop-frontend/src/ChatInterface.markdown.test.ts](packages/workshop-frontend/src/ChatInterface.markdown.test.ts)
- [packages/workshop-frontend/src/ChatInterface.module.css](packages/workshop-frontend/src/ChatInterface.module.css)
- [packages/workshop-frontend/src/ResourcePicker.tsx](packages/workshop-frontend/src/ResourcePicker.tsx)
- [packages/workshop-frontend/src/components/chat/composer-tokens.test.ts](packages/workshop-frontend/src/components/chat/composer-tokens.test.ts)
- [packages/workshop-frontend/src/components/chat/slash-command-catalog.test.ts](packages/workshop-frontend/src/components/chat/slash-command-catalog.test.ts)
- [packages/workshop-frontend/src/components/chat/slash-command-catalog.ts](packages/workshop-frontend/src/components/chat/slash-command-catalog.ts)
- [packages/workshop-frontend/src/components/format/ComposerFormatMenuItems.tsx](packages/workshop-frontend/src/components/format/ComposerFormatMenuItems.tsx)
- [packages/workshop-frontend/src/components/pickerRows.tsx](packages/workshop-frontend/src/components/pickerRows.tsx)
- [packages/workshop-frontend/src/features/chat/composer/ChatComposer.module.css](packages/workshop-frontend/src/features/chat/composer/ChatComposer.module.css)
- [packages/workshop-frontend/src/features/chat/composer/ChatComposer.test.tsx](packages/workshop-frontend/src/features/chat/composer/ChatComposer.test.tsx)
- [packages/workshop-frontend/src/features/chat/composer/ChatComposer.tsx](packages/workshop-frontend/src/features/chat/composer/ChatComposer.tsx)
- [packages/workshop-frontend/src/features/chat/composer/ComposerAddMenu.test.tsx](packages/workshop-frontend/src/features/chat/composer/ComposerAddMenu.test.tsx)
- [packages/workshop-frontend/src/features/chat/composer/ComposerAddMenu.tsx](packages/workshop-frontend/src/features/chat/composer/ComposerAddMenu.tsx)
- [packages/workshop-frontend/src/features/chat/composer/attachments/ComposerAttachmentCard.tsx](packages/workshop-frontend/src/features/chat/composer/attachments/ComposerAttachmentCard.tsx)
- [packages/workshop-frontend/src/features/chat/composer/attachments/ComposerAttachmentTray.test.tsx](packages/workshop-frontend/src/features/chat/composer/attachments/ComposerAttachmentTray.test.tsx)
- [packages/workshop-frontend/src/features/chat/composer/attachments/ComposerAttachmentTray.tsx](packages/workshop-frontend/src/features/chat/composer/attachments/ComposerAttachmentTray.tsx)
- [packages/workshop-frontend/src/features/chat/composer/attachments/attachmentKind.test.ts](packages/workshop-frontend/src/features/chat/composer/attachments/attachmentKind.test.ts)
- [packages/workshop-frontend/src/features/chat/composer/attachments/attachmentKind.ts](packages/workshop-frontend/src/features/chat/composer/attachments/attachmentKind.ts)
- [packages/workshop-frontend/src/features/chat/composer/attachments/prepareChatAttachment.test.ts](packages/workshop-frontend/src/features/chat/composer/attachments/prepareChatAttachment.test.ts)
- [packages/workshop-frontend/src/features/chat/composer/attachments/prepareChatAttachment.ts](packages/workshop-frontend/src/features/chat/composer/attachments/prepareChatAttachment.ts)
- [packages/workshop-frontend/src/features/chat/composer/composerSubmission.ts](packages/workshop-frontend/src/features/chat/composer/composerSubmission.ts)
- [packages/workshop-frontend/src/features/chat/composer/inline-items/ComposerMirror.module.css](packages/workshop-frontend/src/features/chat/composer/inline-items/ComposerMirror.module.css)
- [packages/workshop-frontend/src/features/chat/composer/inline-items/ComposerMirror.test.tsx](packages/workshop-frontend/src/features/chat/composer/inline-items/ComposerMirror.test.tsx)
- [packages/workshop-frontend/src/features/chat/composer/inline-items/ComposerMirror.tsx](packages/workshop-frontend/src/features/chat/composer/inline-items/ComposerMirror.tsx)
- [packages/workshop-frontend/src/features/chat/composer/inline-items/SkillTooltipContent.tsx](packages/workshop-frontend/src/features/chat/composer/inline-items/SkillTooltipContent.tsx)
- [packages/workshop-frontend/src/features/chat/composer/slash-commands/SlashCommandPicker.tsx](packages/workshop-frontend/src/features/chat/composer/slash-commands/SlashCommandPicker.tsx)
- [packages/workshop-frontend/src/features/chat/composer/useComposerEditorLayout.browser.test.tsx](packages/workshop-frontend/src/features/chat/composer/useComposerEditorLayout.browser.test.tsx)
- [packages/workshop-frontend/src/features/chat/composer/useComposerEditorLayout.ts](packages/workshop-frontend/src/features/chat/composer/useComposerEditorLayout.ts)
- [packages/workshop-frontend/src/features/chat/composer/useComposerResources.test.tsx](packages/workshop-frontend/src/features/chat/composer/useComposerResources.test.tsx)
- [packages/workshop-frontend/src/features/chat/composer/useComposerResources.ts](packages/workshop-frontend/src/features/chat/composer/useComposerResources.ts)
- [packages/workshop-frontend/src/resourceMatching.ts](packages/workshop-frontend/src/resourceMatching.ts)
- [packages/workshop-frontend/vitest.browser.config.ts](packages/workshop-frontend/vitest.browser.config.ts)

</details>



## Purpose & Scope

This page covers the frontend chat architecture within the `workshop-frontend` package. It details how messages and transcripts are rendered via `ChatInterface` (including markdown parsing, live edit previews, and compaction display), how the `ChatComposer` handles advanced inline tokens (capsules and slash commands via `ComposerMirror`), attachment handling (`prepareChatAttachment`), resource selection via `CapsuleOverlay` and `ResourcePicker`, the format menu, and the home prompt bootstrapping flow.

---

## 1. Home Prompt Flow & Workspace Launcher

The application handles prompt initialization and provisional workspace pre-creation to optimize perceived performance when users start chats from the home screen.

```mermaid
graph TD
  A["UserTaskSubmission"] -->| "HomePromptInput" | B["HomePageContent [packages/workshop-frontend/src/routes/index.tsx:42]()"]
  B -->| "ensureProvisionalGadget" | C["OverseerStub [packages/workshop-frontend/src/routes/index.tsx:90]()"]
  C -->| "authenticatedApi.newGadget" | D["WorkshopBackendDO [packages/workshop-frontend/src/routes/index.tsx:92]()"]
  B -->| "handleSend" | E["Overseer.newChat [packages/workshop-frontend/src/routes/index.tsx:117]()"]
  E --> F["WorkspaceRouteNavigation [packages/workshop-frontend/src/routes/index.tsx:123]()"]

  style A fill:none,stroke:#333,stroke-width:2px
  style F fill:none,stroke:#333,stroke-width:2px
```
Sources: `[packages/workshop-frontend/src/routes/index.tsx:28-154]()`

---

## 2. ChatInterface Rendering & Live Previews

The chat transcript renders conversational turns, AI thoughts, live edit previews, and compaction events.

### Markdown & Streaming
Markdown messages are processed through `MarkdownMessage` (`[packages/workshop-frontend/src/ChatInterface.markdown.test.ts:6]()`), supporting GitHub Flavored Markdown (GFM), code block copy buttons, and custom styling rules defined in `ChatInterface.module.css` (`[packages/workshop-frontend/src/ChatInterface.module.css:2-142]()`). Active AI reasoning or generation states utilize a CSS keyframe animation (`thinkingShimmer`) to render a gradient shimmer across placeholder text (`[packages/workshop-frontend/src/ChatInterface.module.css:144-162]()`).

### Capsules and Mention Formatting
Inlined references to gatekeepers, resources, or files are rendered as capsules (`.capsuleMention`). These combine the vendor logo, brand color, and resource title into an inline element that maintains correct vertical alignment and aspect ratio against text baselines (`[packages/workshop-frontend/src/ChatInterface.module.css:187-206]()`).

```mermaid
graph TD
  A["ChatTranscriptStream"] --> B["MarkdownMessage [packages/workshop-frontend/src/ChatInterface.markdown.test.ts:6]()"]
  B --> C["markdownContent [packages/workshop-frontend/src/ChatInterface.module.css:2]()"]
  B --> D["thinkingShimmer [packages/workshop-frontend/src/ChatInterface.module.css:144]()"]
  B --> E["capsuleMention [packages/workshop-frontend/src/ChatInterface.module.css:187]()"]

  style A fill:none,stroke:#333,stroke-width:2px
  style E fill:none,stroke:#333,stroke-width:2px
```
Sources: `[packages/workshop-frontend/src/ChatInterface.module.css:1-206]()`, `[packages/workshop-frontend/src/ChatInterface.markdown.test.ts:1-97]()`

---

## 3. ChatComposer & Inline Items (Capsules & Commands)

The `ChatComposer` component (`[packages/workshop-frontend/src/features/chat/composer/ChatComposer.tsx:80]()`) manages multiline user input, drag-and-drop file attachments, model selection, slash commands, and resource capsules.

### The Mirror Architecture
To support custom inline UI components (such as styled mention capsules and highlighted slash commands) while maintaining native textarea behavior (caret placement, text selection, undo/redo, spelling check), the composer stacks a transparent textarea directly over a rendering mirror (`ComposerMirror`) (`[packages/workshop-frontend/src/features/chat/composer/inline-items/ComposerMirror.tsx:63-67]()`, `[packages/workshop-frontend/src/features/chat/composer/inline-items/ComposerMirror.module.css:25-39]()`).

```mermaid
graph TD
  A["UserInputAction"] -->| "TypePromptText" | B["ChatComposer [packages/workshop-frontend/src/features/chat/composer/ChatComposer.tsx:80]()"]
  B -->| "TransparentTextarea" | C["composerTextareaClass [packages/workshop-frontend/src/features/chat/composer/inline-items/ComposerMirror.module.css:25]()"]
  B -->| "SyncMetrics" | D["ComposerMirror [packages/workshop-frontend/src/features/chat/composer/inline-items/ComposerMirror.tsx:63]()"]
  D -->| "ParseTokens" | E["MirrorToken [packages/workshop-frontend/src/features/chat/composer/inline-items/ComposerMirror.tsx:29]()"]
  E -->| "RenderSpans" | F["CapsuleOverlay [packages/workshop-frontend/src/CapsuleOverlay.tsx:43]()"]

  style A fill:none,stroke:#333,stroke-width:2px
  style F fill:none,stroke:#333,stroke-width:2px
```
Sources: `[packages/workshop-frontend/src/features/chat/composer/ChatComposer.tsx:80-167]`, `[packages/workshop-frontend/src/features/chat/composer/inline-items/ComposerMirror.tsx:25-74]`, `[packages/workshop-frontend/src/features/chat/composer/inline-items/ComposerMirror.module.css:1-59]()`

### Resource Picker & Capsule Overlay
When typing a URL into the composer, `CapsuleOverlay` (`[packages/workshop-frontend/src/CapsuleOverlay.tsx:43]()`) monitors the cursor and positions a floating panel (`[packages/workshop-frontend/src/CapsuleOverlay.module.css:3-16]()`) containing `ResourcePicker` (`[packages/workshop-frontend/src/ResourcePicker.tsx:97]()`). The picker subscribes to connected accounts via `authenticatedApi.subscribeConnectedAccounts` (`[packages/workshop-frontend/src/ResourcePicker.tsx:148]()`) and lists gatekeeper vendors via `authenticatedApi.listGatekeeperVendors()` (`[packages/workshop-frontend/src/ResourcePicker.tsx:167]()`).

---

## 4. Attachment Handling

Attachments are handled via `useComposerAttachments` and validated with `prepareChatAttachment` (`[packages/workshop-frontend/src/features/chat/composer/attachments/prepareChatAttachment.ts:7]()`). Files are checked against a strict per-file size limit (`MAX_CHAT_ATTACHMENT_BYTES`, set to 4 MB) (`[packages/workshop-frontend/src/features/chat/composer/attachments/prepareChatAttachment.ts:4]()`), ensuring files are preserved without unexpected re-encoding or resizing (`[packages/workshop-frontend/src/features/chat/composer/attachments/prepareChatAttachment.ts:7-17]()`).

Sources: `[packages/workshop-frontend/src/features/chat/composer/attachments/prepareChatAttachment.ts:1-17]`, `[packages/workshop-frontend/src/features/chat/composer/attachments/prepareChatAttachment.test.ts:1-31]()`

---

## 5. Format Menu & Starter Integrations

When starting a new conversation (`offerFormats` is true), the composer integrates `ComposerFormatMenuItems` (`[packages/workshop-frontend/src/components/format/ComposerFormatMenuItems.tsx]()`). Users can attach structured output format instructions (such as Docs, Slides, or Sheets blueprints) directly to their initial prompt submission.

Sources: `[packages/workshop-frontend/src/features/chat/composer/ChatComposer.tsx:135-139]`

---

# Page: Gatekeeper & Connection Management UI

# Gatekeeper & Connection Management UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/gatekeeper-google/src/calendar-api.ts](packages/gatekeeper-google/src/calendar-api.ts)
- [packages/gatekeeper-google/src/calendar-types.d.ts](packages/gatekeeper-google/src/calendar-types.d.ts)
- [packages/gatekeeper-google/src/configurator/calendar-configurator-types.d.ts](packages/gatekeeper-google/src/configurator/calendar-configurator-types.d.ts)
- [packages/gatekeeper-google/src/configurator/calendar-configurator-ui.tsx](packages/gatekeeper-google/src/configurator/calendar-configurator-ui.tsx)
- [packages/gatekeeper-notion/src/notion-logo.svg](packages/gatekeeper-notion/src/notion-logo.svg)
- [packages/workshop-frontend/src/BlueprintLandingPage.test.tsx](packages/workshop-frontend/src/BlueprintLandingPage.test.tsx)
- [packages/workshop-frontend/src/BlueprintLandingPage.tsx](packages/workshop-frontend/src/BlueprintLandingPage.tsx)
- [packages/workshop-frontend/src/CapsuleOverlay.module.css](packages/workshop-frontend/src/CapsuleOverlay.module.css)
- [packages/workshop-frontend/src/CapsuleOverlay.tsx](packages/workshop-frontend/src/CapsuleOverlay.tsx)
- [packages/workshop-frontend/src/ChatInterface.module.css](packages/workshop-frontend/src/ChatInterface.module.css)
- [packages/workshop-frontend/src/GatekeeperModal.test.tsx](packages/workshop-frontend/src/GatekeeperModal.test.tsx)
- [packages/workshop-frontend/src/GatekeeperModal.tsx](packages/workshop-frontend/src/GatekeeperModal.tsx)
- [packages/workshop-frontend/src/ResourceConfiguratorHost.tsx](packages/workshop-frontend/src/ResourceConfiguratorHost.tsx)
- [packages/workshop-frontend/src/ResourcePicker.tsx](packages/workshop-frontend/src/ResourcePicker.tsx)
- [packages/workshop-frontend/src/SandboxedResourceConfigurator.test.tsx](packages/workshop-frontend/src/SandboxedResourceConfigurator.test.tsx)
- [packages/workshop-frontend/src/SandboxedResourceConfigurator.tsx](packages/workshop-frontend/src/SandboxedResourceConfigurator.tsx)
- [packages/workshop-frontend/src/components/CreationAccountModal.tsx](packages/workshop-frontend/src/components/CreationAccountModal.tsx)
- [packages/workshop-frontend/src/components/chat/composer-tokens.test.ts](packages/workshop-frontend/src/components/chat/composer-tokens.test.ts)
- [packages/workshop-frontend/src/components/pickerRows.tsx](packages/workshop-frontend/src/components/pickerRows.tsx)
- [packages/workshop-frontend/src/gatekeeper-modal/AccountChooser.tsx](packages/workshop-frontend/src/gatekeeper-modal/AccountChooser.tsx)
- [packages/workshop-frontend/src/resourceMatching.ts](packages/workshop-frontend/src/resourceMatching.ts)

</details>



This page covers the frontend infrastructure for managing capabilities and service connections within the Cloudflare OS workshop-frontend SPA. The system enables users to authenticate with third-party vendors, configure specific resource access (e.g., choosing a specific Google Sheet or Slack channel), resolve capability requirements defined in Blueprints via `BlueprintLandingPage` [packages/workshop-frontend/src/BlueprintLandingPage.tsx:35](), interact with the resource picker [packages/workshop-frontend/src/ResourcePicker.tsx:96](), configure observer bindings, and manage connections inside modal dialogs (`GatekeeperModal` [packages/workshop-frontend/src/GatekeeperModal.tsx:41](), `ConnectConnectorModal`, `CreationAccountModal` [packages/workshop-frontend/src/components/CreationAccountModal.tsx:32]()).

---

## 1. Gatekeeper Connection Lifecycle & Account Management

The connection flow is a multi-tier process involving account discovery, real-time subscription, authentication handling, and resource-level scoping.

### 1.1 Account Discovery and Subscription
Users manage their identities and vendor bindings via connected accounts subscription architecture.

*   **Discovery**: `listGatekeeperVendors()` retrieves the catalog of supported services and their associated resource URL patterns [packages/workshop-frontend/src/ResourcePicker.tsx:167]().
*   **Subscription**: The UI maintains a real-time view of connected accounts using an `AccountsSubscriberAdapter` over the authenticated RPC API (`subscribeConnectedAccounts`) [packages/workshop-frontend/src/ResourcePicker.tsx:122-160]().
*   **Account State & Validation**: The `AccountChooser` component checks credential validity (`credentialsValid`), missing resource grants (`grantedResourceUrlPatterns`), and handles expired credentials with explicit re-connection triggers [packages/workshop-frontend/src/gatekeeper-modal/AccountChooser.tsx:75-141]().

```mermaid
graph TD
    subgraph "Client RPC Layer"
        AA["AuthContext / AuthenticatedApi"] --> SCA["subscribeConnectedAccounts()"]
        AA --> LGV["listGatekeeperVendors()"]
    end

    subgraph "UI Subscriber Adapters"
        SCA --> ASA["AccountsSubscriberAdapter"]
        ASA --> ST["setState(allAccounts)"]
    end

    subgraph "Account Components"
        ST --> AC["AccountChooser"]
        AC --> CHK["Check credentialsValid & grantedResourceUrlPatterns"]
    end
```
Sources: [packages/workshop-frontend/src/ResourcePicker.tsx:122-167](), [packages/workshop-frontend/src/gatekeeper-modal/AccountChooser.tsx:33-141]()

---

## 2. GatekeeperModal & Platform Connections

`GatekeeperModal` is the primary interface for adding capsules and capabilities to a workspace [packages/workshop-frontend/src/GatekeeperModal.tsx:41](). It handles external third-party resources and internal platform connection types.

### 2.1 Connection Types and Categories
The modal categorizes connections into platform types and vendor-backed resources:
1.  **AI Model**: Exposes a selected language model configuration as a connection [packages/workshop-frontend/src/GatekeeperModal.tsx:135-145]().
2.  **Agent Spawner**: Allows the connection to start new AI agent conversations with selected tools and inherited environment variables [packages/workshop-frontend/src/GatekeeperModal.tsx:147-157]().
3.  **Resource Connections**: External services resolved through `connectionsForVendor()` and grouped by resource url patterns [packages/workshop-frontend/src/GatekeeperModal.tsx:164-172]().

```mermaid
graph TD
    subgraph "GatekeeperModal UI State"
        GM["GatekeeperModal"] --> PT["platformConnectionTypes()"]
        GM --> RC["connectionsForVendor()"]
    end

    subgraph "Connection Categories"
        PT --> AM["AI Model Connection"]
        PT --> AS["Agent Spawner Connection"]
        RC --> RS["Resource Connection (e.g. Google, Slack)"]
    end
```
Sources: [packages/workshop-frontend/src/GatekeeperModal.tsx:41-172](), [packages/workshop-frontend/src/gatekeeper-modal/AgentSpawnerConfigForm.tsx:27-35]()

---

## 3. Blueprint Binding Resolution

When a user opens a Blueprint, they must resolve its required capability bindings before the gadget can be instantiated. This workflow is centralized in `BlueprintLandingPage` [packages/workshop-frontend/src/BlueprintLandingPage.tsx:35]().

### 3.1 Resolution Steps
1.  **Metadata Retrieval**: Fetches public blueprint information via `rpcStub.getBlueprint(id)` [packages/workshop-frontend/src/BlueprintLandingPage.tsx:103-113]().
2.  **Account Filtering**: Filters connected accounts to match required vendors for each binding while pruning stale assignments using `removeUnavailableGatekeeperAssignments()` [packages/workshop-frontend/src/BlueprintLandingPage.tsx:119-123]().
3.  **Configurator Injection**: Renders sandboxed resource configurators inline for bindings requiring specific resource scopes [packages/workshop-frontend/src/BlueprintLandingPage.tsx:18]().
4.  **Collector Invocation**: Captures resource URLs at submit time via `collectorsRef` [packages/workshop-frontend/src/BlueprintLandingPage.tsx:93]().

```mermaid
sequenceDiagram
    participant U as User
    participant BLP as BlueprintLandingPage
    participant SRC as SandboxedResourceConfigurator
    participant IF as ConfiguratorIframe
    participant K as KernelRPC

    U->>BLP: OpenBlueprintLandingPage
    BLP->>K: getBlueprint(id)
    K-->>BLP: BlueprintPublicInfo
    U->>BLP: SelectAccountAndConfigureResource
    BLP->>SRC: MountConfiguratorIframe
    SRC->>IF: InitializeRpcSession
    IF->>SRC: setSelectionReady(true)
    U->>BLP: ClickSaveConnectionOrInstantiate
    BLP->>IF: collectorsRef.current.get(bindingName)()
    IF-->>BLP: ResolvedResourceUrl
    BLP->>K: instantiateBlueprint(assignments)
    K-->>BLP: GadgetCreated
```
Sources: [packages/workshop-frontend/src/BlueprintLandingPage.tsx:35-123](), [packages/workshop-frontend/src/BlueprintLandingPage.test.tsx:105-134]()

---

## 4. Interactive Pickers & Modals

The UI provides specialized pickers and validation modals for connecting resources on the fly or handling restricted data scopes.

### 4.1 ResourcePicker
`ResourcePicker` renders an inline or dropdown search-driven list of available accounts, connect triggers, and URL refinement options [packages/workshop-frontend/src/ResourcePicker.tsx:96-99](). It subscribes to connected accounts via `AccountsSubscriberAdapter` [packages/workshop-frontend/src/ResourcePicker.tsx:122-160]() and handles missing resource grants [packages/workshop-frontend/src/ResourcePicker.tsx:88-94]().

### 4.2 CreationAccountModal
`CreationAccountModal` handles selecting or connecting an account when approving a resource creation action (`CreationApproval`). It loads the creation specification from the overseer, filters matching accounts, and hosts the creation configurator if required [packages/workshop-frontend/src/components/CreationAccountModal.tsx:32-132]().

Sources: [packages/workshop-frontend/src/ResourcePicker.tsx:88-160](), [packages/workshop-frontend/src/components/CreationAccountModal.tsx:32-145]()

---

## 5. Sandboxed Resource Configurators & Iframe Runtime

Configurator UIs rendered by third-party gatekeepers run inside isolated iframes managed by `SandboxedResourceConfigurator` [packages/workshop-frontend/src/SandboxedResourceConfigurator.tsx:89-117]().

### 5.1 Host-Iframe RPC Architecture
The host component implements `ResourceConfiguratorHostImpl` as an `RpcTarget` extending Cap'n Web RPC sessions (`newMessagePortRpcSession`) [packages/workshop-frontend/src/SandboxedResourceConfigurator.tsx:3,26-63](). It incorporates strict rate-limiting via `createRateLimitedCapability()` [packages/workshop-frontend/src/SandboxedResourceConfigurator.tsx:42-48]().

```mermaid
graph TD
    subgraph "HostApplicationSpace"
        SRC["SandboxedResourceConfigurator"] --> RCH["ResourceConfiguratorHostImpl"]
        RCH --> RLC["createRateLimitedCapability()"]
    end

    subgraph "SandboxedIframeSpace"
        IFRAME["ResourceConfiguratorIframe"] --> CPW["CapnWebMessagePortSession"]
    end

    CPW -- "Rpccalls (resize, setSelectionReady, forwardScroll)" --> RCH
    RCH -- "InitialResourceAndConfiguratorStubs" --> IFRAME
```
Sources: [packages/workshop-frontend/src/SandboxedResourceConfigurator.tsx:22-87](), [packages/workshop-frontend/src/SandboxedResourceConfigurator.tsx:89-117]()

---

## 6. Connection Chips, Icons & Visual Elements

The UI utilizes specialized components and styling for displaying connected accounts and resource references across chat messages, code editors, and floating overlays.

*   **Account Avatar Fallback**: `AccountAvatar` handles short-lived signed CDN profile photo URLs with automatic fallback to vendor logos or generic user icons [packages/workshop-frontend/src/gatekeeper-modal/AccountChooser.tsx:24-31]().
*   **Capsules and Mentions**: In chat messages and markdown content, resource references are rendered as interactive capsule mentions combining vendor logos, brand-colored text accents, and hover behaviors (`.capsuleMention`, `.capsuleMentionLogo`) [packages/workshop-frontend/src/ChatInterface.module.css:184-206]().
*   **CapsuleOverlay**: Renders a floating search panel positioned relative to active URL text in chat inputs to drive inline resource selection via `ResourcePicker` [packages/workshop-frontend/src/CapsuleOverlay.tsx:43-112]().

Sources: [packages/workshop-frontend/src/gatekeeper-modal/AccountChooser.tsx:24-31](), [packages/workshop-frontend/src/ChatInterface.module.css:184-206](), [packages/workshop-frontend/src/CapsuleOverlay.tsx:43-112]()

---

# Page: Authentication & Settings UI

# Authentication & Settings UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/notifications.md](docs/notifications.md)
- [packages/workshop-backend/__tests__/admin-config.test.ts](packages/workshop-backend/__tests__/admin-config.test.ts)
- [packages/workshop-backend/__tests__/admin-settings-models.test.ts](packages/workshop-backend/__tests__/admin-settings-models.test.ts)
- [packages/workshop-backend/__tests__/notifications.test.ts](packages/workshop-backend/__tests__/notifications.test.ts)
- [packages/workshop-backend/src/admin-config.ts](packages/workshop-backend/src/admin-config.ts)
- [packages/workshop-backend/src/admin-settings.ts](packages/workshop-backend/src/admin-settings.ts)
- [packages/workshop-backend/src/deployment-config.ts](packages/workshop-backend/src/deployment-config.ts)
- [packages/workshop-backend/src/env.d.ts](packages/workshop-backend/src/env.d.ts)
- [packages/workshop-backend/src/notification-service.ts](packages/workshop-backend/src/notification-service.ts)
- [packages/workshop-frontend/public/sw.js](packages/workshop-frontend/public/sw.js)
- [packages/workshop-frontend/src/AdminPage.tsx](packages/workshop-frontend/src/AdminPage.tsx)
- [packages/workshop-frontend/src/AuthContext.tsx](packages/workshop-frontend/src/AuthContext.tsx)
- [packages/workshop-frontend/src/ProtectedRoute.tsx](packages/workshop-frontend/src/ProtectedRoute.tsx)
- [packages/workshop-frontend/src/SettingsPage.tsx](packages/workshop-frontend/src/SettingsPage.tsx)
- [packages/workshop-frontend/src/features/ai-models/AdminModelsPanel.test.tsx](packages/workshop-frontend/src/features/ai-models/AdminModelsPanel.test.tsx)
- [packages/workshop-frontend/src/features/ai-models/AdminModelsPanel.tsx](packages/workshop-frontend/src/features/ai-models/AdminModelsPanel.tsx)
- [packages/workshop-frontend/src/features/ai-models/GatewayModelRow.test.tsx](packages/workshop-frontend/src/features/ai-models/GatewayModelRow.test.tsx)
- [packages/workshop-frontend/src/features/ai-models/GatewayModelRow.tsx](packages/workshop-frontend/src/features/ai-models/GatewayModelRow.tsx)
- [packages/workshop-frontend/src/features/ai-models/modelForm.ts](packages/workshop-frontend/src/features/ai-models/modelForm.ts)
- [packages/workshop-frontend/src/features/notifications/BrowserPushBridge.test.tsx](packages/workshop-frontend/src/features/notifications/BrowserPushBridge.test.tsx)
- [packages/workshop-frontend/src/features/notifications/BrowserPushBridge.tsx](packages/workshop-frontend/src/features/notifications/BrowserPushBridge.tsx)
- [packages/workshop-frontend/src/routes/__root.tsx](packages/workshop-frontend/src/routes/__root.tsx)
- [packages/workshop-frontend/src/useAuth.ts](packages/workshop-frontend/src/useAuth.ts)

</details>



This page covers the implementation of the authentication lifecycle, user profile and settings management, AI model configuration modals, the admin models panel, and the server branding and administration system within the `workshop-frontend` and backend coordination packages.

---

## 1. Authentication Architecture & State Management

The frontend session lifecycle is managed by the `useAuth` hook `[packages/workshop-frontend/src/useAuth.ts:19-165]`, the root route component `[packages/workshop-frontend/src/routes/__root.tsx:30-144]`, and the `AuthProvider` context wrapper `[packages/workshop-frontend/src/AuthContext.tsx:5-12]`. 

### Implementation and Data Flow
1. **RPC Stub Initialization**: Upon booting, the application instantiates a WebSocket RPC session to the backend, yielding a `PublicApi` stub `[packages/workshop-frontend/src/routes/__root.tsx:31]()`.
2. **Session Verification**: The `useAuth` hook inspects authentication mechanisms (`VITE_CF_ACCESS_MODE` or stored `authToken` in `localStorage`) `[packages/workshop-frontend/src/useAuth.ts:8-15, 63-79]()`.
3. **Stub Transition**: Calling `publicApi.authenticate(token)` or `publicApi.authenticateFromCfAccess()` transitions the connection state from an anonymous `PublicApi` to an `AuthenticatedApi` stub `[packages/workshop-frontend/src/useAuth.ts:81-124]()`.
4. **Route Guarding**: Root component evaluates `isAuthenticated`. If false and Cloudflare Access mode is inactive, it renders `LoginPage` `[packages/workshop-frontend/src/routes/__root.tsx:95-97]()`. Otherwise, it injects the `AuthenticatedApi` stub into the React tree via `AuthProvider` `[packages/workshop-frontend/src/routes/__root.tsx:127-143]()`.
5. **Error Reporting Hook & Logout Cleanup**: `useAuth` automatically registers the signed-in user with `setReportedUserId` upon `whoami` resolution and handles teardown of browser push connections on `logout()` `[packages/workshop-frontend/src/useAuth.ts:50-61, 130-157]()`.

```mermaid
graph TD
    subgraph "Code Entity Space"
        Root["RootComponent (__root.tsx)"] -->|reads state| UseAuth["useAuth()"]
        UseAuth -->|token found| AuthWithToken["publicApi.authenticate(token)"]
        UseAuth -->|CF Access active| AuthWithAccess["publicApi.authenticateFromCfAccess()"]
        AuthWithToken --> AuthApi["AuthenticatedApi (RpcStub)"]
        AuthWithAccess --> AuthApi
        Root -->|authenticated| AuthProvider["AuthProvider (AuthContext.tsx)"]
        AuthProvider -->|provides| AuthApi
        Root -->|unauthenticated| LoginPage["LoginPage.tsx"]
    end
```
*Sources: `[packages/workshop-frontend/src/useAuth.ts:19-165](), [packages/workshop-frontend/src/routes/__root.tsx:30-144](), [packages/workshop-frontend/src/AuthContext.tsx:5-12]()`*

---

## 2. Login & Signup Flows

### `LoginPage` and `OAuthButtons`
The `LoginPage` component handles username/password credentials and federated OAuth vendor login buttons `[packages/workshop-frontend/src/LoginPage.tsx:20-176]()`.

* **Configuration Loading Check**: The component blocks rendering until `ServerConfig` is fetched to ensure disabled login methods or hidden OAuth options are not incorrectly displayed `[packages/workshop-frontend/src/LoginPage.tsx:61-83]()`.
* **Password Submission**: The user's password is encrypted and hashed via `hashPassword(username, password)` before submitting to `rpcStub.login(username, passwordHash)` `[packages/workshop-frontend/src/LoginPage.tsx:31-40]()`.
* **OAuth Integration**: `OAuthButtons` renders external authentication triggers configured in `ServerConfig.authVendors` `[packages/workshop-frontend/src/components/auth/OAuthButtons.tsx:35-60]()`. Clicking a vendor calls `rpcStub.startGatekeeperLogin(vendorId)` and opens a disowned popup window tracking an asynchronous attempt token receive loop `[packages/workshop-frontend/src/components/auth/OAuthButtons.tsx:62-134]()`.

### `SignupPage`
The `SignupPage` component manages new user registrations `[packages/workshop-frontend/src/SignupPage.tsx:18-78]()`.
* **Client Validation**: Enforces lowercase/numeric/underscore/hyphen constraints on usernames and an 8-character minimum on passwords `[packages/workshop-frontend/src/SignupPage.tsx:30-44]()`.
* **Account Creation**: Invokes `rpcStub.createAccount(username, username, passwordHash)`, persists the returned token in `localStorage`, and redirects to root `[packages/workshop-frontend/src/SignupPage.tsx:60-69]()`.

```mermaid
graph TD
    subgraph "Code Entity Space"
        LoginPage["LoginPage.tsx"] -->|calls| hashPassword["hashPassword()"]
        LoginPage -->|calls| rpcLogin["rpcStub.login()"]
        LoginPage -->|renders| OAuthButtons["OAuthButtons.tsx"]
        OAuthButtons -->|calls| startLogin["rpcStub.startGatekeeperLogin()"]
        SignupPage["SignupPage.tsx"] -->|calls| rpcCreate["rpcStub.createAccount()"]
    end
```
*Sources: `[packages/workshop-frontend/src/LoginPage.tsx:20-176](), [packages/workshop-frontend/src/SignupPage.tsx:18-78](), [packages/workshop-frontend/src/components/auth/OAuthButtons.tsx:35-134]()`*

---

## 3. Settings & Profile Management

The `SettingsPage` component provides interfaces for profile maintenance, credentials updates, commit identity configuration, and notifications `[packages/workshop-frontend/src/SettingsPage.tsx:88-174]()`.

* **Commit Email Row (`CommitEmailRow`)**: Allows users to configure their explicit commit email address used across git operations (`authenticatedApi.setOwnCommitEmail(email)`) with built-in validation (`validateCommitEmail`) `[packages/workshop-frontend/src/SettingsPage.tsx:89-127]()`.
* **Display Name & Password Fields (`PasswordField`)**: Encapsulates password updates with a secure inline show/hide toggle component (`PasswordField`) mirroring Kumo design patterns `[packages/workshop-frontend/src/SettingsPage.tsx:41-87]()`.
* **Avatar Pipeline**: Supports image file selection, client-side compression (`compressAvatar`), and avatar uploads via `authenticatedApi.uploadAvatar()` `[packages/workshop-frontend/src/SettingsPage.tsx:98-102]()`.
* **Usage & Billing Settings**: Embeds the `UsageSettings` component to display token consumption, AI Gateway usage tiers, and top-up status `[packages/workshop-frontend/src/SettingsPage.tsx:10-10]()`.
* **Notification Settings**: Integrates `NotificationSettings` to manage browser push and device registrations in coordination with the backend notification service (`docs/notifications.md`) `[packages/workshop-frontend/src/SettingsPage.tsx:11-11]()`.

*Sources: `[packages/workshop-frontend/src/SettingsPage.tsx:1-548](), [packages/workshop-frontend/src/useAvatar.ts:1-10](), [docs/notifications.md:1-86]()`*

---

## 4. AI Model Configuration & Admin Models Panel

The frontend includes configuration UIs for both individual user model setups (`AddModelModal`) and administrator-curated AI Gateway catalogs (`AdminModelsPanel`).

### `AdminModelsPanel`
The `AdminModelsPanel` manages models provided through AI Gateway across the entire deployment `[packages/workshop-frontend/src/features/ai-models/AdminModelsPanel.tsx:1-468]()`.
* **Model State Curation**: Displays provider model lists synchronized directly from the server, wrapping edits with state re-reads and busy indicators.
* **Default Reasoning Level (`DefaultReasoningSetting`)**: Configures deployment-wide default reasoning tiers (`ReasoningLevel`) across supported models using helper utilities in `modelForm.ts` (`[packages/workshop-frontend/src/features/ai-models/AdminModelsPanel.tsx:88-130](), [packages/workshop-frontend/src/features/ai-models/modelForm.ts:1-60]()`).
* **Gateway Testing**: Integrates `useGatewayTests` to execute live test invocations (`admin.testGatewayModel(modelId)`) against configured models `[packages/workshop-frontend/src/features/ai-models/AdminModelsPanel.tsx:145-146]()`.

```mermaid
graph TD
    subgraph "Code Entity Space"
        AdminPanel["AdminModelsPanel.tsx"] -->|renders| DefaultReasoningSetting["DefaultReasoningSetting"]
        AdminPanel -->|invokes tests| UseGatewayTests["useGatewayTests()"]
        UseGatewayTests -->|calls RPC| AdminApiStub["AdminApi.testGatewayModel()"]
        AdminPanel -->|parses limits| ModelForm["modelForm.ts (parseTokenLimit/parseAllowedModels)"]
    end
```
*Sources: `[packages/workshop-frontend/src/features/ai-models/AdminModelsPanel.tsx:1-468](), [packages/workshop-frontend/src/features/ai-models/modelForm.ts:1-60]()`*

---

## 5. ServerConfig, Branding, & Admin Interface

The frontend applies deployment-wide styling and behavior rules via a configuration payload fetched at startup.

### Configuration Injection and Theme Mapping
The backend aggregates server configuration via `getServerConfig()` in `deployment-config.ts` `[packages/workshop-backend/src/deployment-config.ts:47-70]()`:
* **Parallel Vendor Discovery**: `getAuthVendors()` queries all allowlisted auth gatekeepers concurrently using `Promise.all` while preserving original allowlist order (`[packages/workshop-backend/src/deployment-config.ts:20-40]()`).
* **Branding and Feature Flags**: Exposes `siteName`, `siteLogo`, `announcement`, `bannerColor`, and `webPushPublicKey` derived from `AdminConfig` and environment settings (`[packages/workshop-backend/src/deployment-config.ts:55-70]()`).

### Admin Interface Workflow
Admins execute modifications through the `AdminPage`, which retrieves an elevated `AdminApi` stub via `authenticatedApi.getAdminApi()` `[packages/workshop-frontend/src/AdminPage.tsx:33-144]()`.

```mermaid
sequenceDiagram
    participant AdminUI as AdminPage.tsx
    participant AuthStub as AuthenticatedApi (RpcStub)
    participant AdminStub as AdminApi (RpcStub)
    participant AdminDO as AdminSettings (Durable Object)

    AdminUI->>AuthStub: getAdminApi()
    AuthStub-->>AdminUI: Returns AdminApi stub
    AdminUI->>AdminStub: getSettings()
    AdminStub->>AdminDO: Read storage config
    AdminDO-->>AdminUI: AdminSettingsView Object
    AdminUI->>AdminStub: setAccentColor(hex)
    AdminStub->>AdminDO: Update KV & Mirror settings
```
*Sources: `[packages/workshop-frontend/src/AdminPage.tsx:33-144](), [packages/workshop-backend/src/deployment-config.ts:47-70](), [packages/workshop-backend/src/admin-settings.ts:85-111]()`*

---

# Page: Deployment & Operations

# Deployment & Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/bonk-pr.yml](.github/workflows/bonk-pr.yml)
- [.github/workflows/bonk.yml](.github/workflows/bonk.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/github-contract.yml](.github/workflows/github-contract.yml)
- [.github/workflows/preview.yml](.github/workflows/preview.yml)
- [.github/workflows/workshop-evals-pr.yml](.github/workflows/workshop-evals-pr.yml)
- [.github/workflows/workshop-evals.yml](.github/workflows/workshop-evals.yml)
- [README.md](README.md)
- [REVIEW.md](REVIEW.md)
- [packages/configurator-ui/AGENTS.md](packages/configurator-ui/AGENTS.md)
- [packages/error-reporting/AGENTS.md](packages/error-reporting/AGENTS.md)
- [packages/gatekeeper-email/README.md](packages/gatekeeper-email/README.md)
- [packages/gatekeeper-email/wrangler.jsonc](packages/gatekeeper-email/wrangler.jsonc)
- [packages/gatekeeper-github/wrangler.jsonc](packages/gatekeeper-github/wrangler.jsonc)
- [packages/gatekeeper-google/cloudflare.config.ts](packages/gatekeeper-google/cloudflare.config.ts)
- [packages/gatekeeper-google/wrangler.jsonc](packages/gatekeeper-google/wrangler.jsonc)
- [packages/workshop-backend/src/analytics.ts](packages/workshop-backend/src/analytics.ts)
- [packages/workshop-backend/wrangler.jsonc](packages/workshop-backend/wrangler.jsonc)
- [scripts/release/testdata/golden-manifest.json](scripts/release/testdata/golden-manifest.json)
- [wrangler.jsonc](wrangler.jsonc)

</details>



This page provides a high-level overview of the strategies, configuration options, testing harnesses, and tooling used to deploy, configure, and operate Cloudflare OS in a production environment. Cloudflare OS runs natively on the Cloudflare Workers platform, utilizing SQLite-backed Durable Objects for state, R2 buckets for content persistence, and service bindings for modular gatekeeper communication [packages/workshop-backend/wrangler.jsonc:1-81](). 

As a parent page, this overview outlines core operational domains and links to dedicated child pages for deep dives.

## Public Server & Multi-User Configuration

When deployed as a public service, Cloudflare OS shifts from local single-user defaults to a multi-user environment. Authentication is delegated to configured OAuth providers, and system limits can be enforced to manage inference costs.

*   **Authentication Gatekeepers**: Enabled via `AUTH_GATEKEEPERS`, authentication delegates to external providers like Google, GitHub, or Cloudflare [README.md:2-31](). Transient sign-in state is bridged through the short-lived `PendingLogin` Durable Object [packages/workshop-backend/wrangler.jsonc:70-74]().
*   **Billing & Limits**: The `ENABLE_CLOUDFLARE_LIMITS` configuration enforces daily allowances, letting users top up usage by connecting their own Cloudflare accounts.
*   **AI Gateway & BYOK**: Inference requests route through the Cloudflare AI Gateway, supporting both platform-managed billing tiers and Bring-Your-Own-Key (BYOK) strategies.

For details on configuring these options, see [Public Server Configuration](#5.1).

**Deployment Entity Mapping**
```mermaid
graph TD
  subgraph "Configuration Space"
    [WranglerConfig] --> [packages/workshop-backend/wrangler.jsonc]
    [EnvVars] --> [AUTH_GATEKEEPERS]
    [EnvVars] --> [ENABLE_CLOUDFLARE_LIMITS]
  end

  subgraph "Code Entity Space"
    [packages/workshop-backend/wrangler.jsonc] -- "defines" --> [UserDurableObject]
    [packages/workshop-backend/wrangler.jsonc] -- "defines" --> [PendingLogin]
    [packages/workshop-backend/wrangler.jsonc] -- "defines" --> [AdminSettings]
    [scripts/release/manifest-lib.ts] -- "generates" --> [BindingDecl]
  end

  [PendingLogin] -- "bridges" --> [GatekeeperVendor]
  [UserDurableObject] -- "manages" --> [AccountState]
```
Sources: [packages/workshop-backend/wrangler.jsonc:54-80](), [scripts/release/testdata/golden-manifest.json:20-50]().

## Testing Infrastructure

Cloudflare OS employs a two-tier testing strategy to validate worker logic, RPC contracts, and storage behavior across isolated sandboxes.

*   **Unit Tests**: Focused unit tests run via `vitest-pool-workers`, targeting individual utility modules and worker logic in a simulated Workers runtime.
*   **Integration Tests**: Integration suites execute against real Workers running in `workerd` via `createTestHarness`, exercising Cap'n Web RPC streams over WebSockets, the `NetworkInterceptor`, mock model routing, and fixture gatekeepers.

For a comprehensive guide on writing tests and configuring harnesses, see [Testing Infrastructure](#5.2).

Sources: [packages/workshop-backend/wrangler.jsonc:1-25](), [.github/workflows/ci.yml:66-101]().

## Agent Evals

The `workshop-evals` package provides automated evaluation harnesses to benchmark agent performance, accuracy, and adherence to resource budgets across standard workloads.

*   **Evaluation Harness**: Drives agent sessions programmatically against isolated workspaces.
*   **Config & Budgets**: Defines strict turn limits, cost constraints, and expected tool call sequences [.github/workflows/workshop-evals-pr.yml:57-64]().
*   **CI Integration**: Evals run via automated GitHub workflows (`workshop-evals-pr.yml`, `workshop-evals.yml`) to catch regressions in tool selection and reasoning loops [.github/workflows/workshop-evals.yml:1-52]().

For details on authoring and running evals, see [Agent Evals](#5.3).

Sources: [README.md:20-43](), [.github/workflows/workshop-evals-pr.yml:1-64](), [.github/workflows/workshop-evals.yml:1-52]().

## CI/CD, Previews & Release Tooling

Cloudflare OS uses specialized build scripts and GitHub Actions workflows to manage continuous integration, per-PR preview deployments, and production releases.

*   **Preview Deployments**: Automated workflows and scripts coordinate multi-tier deployments of preview instances (`wrangler preview`), deploying gatekeepers first, then the backend, and finally the router [.github/workflows/preview.yml:50-65]().
*   **Staging Configurations**: Dynamic configurations isolate KV namespaces, R2 buckets, and service bindings per pull request [.github/workflows/preview.yml:110-140]().
*   **Release Manifests**: Release manifest generators produce binding templates (`$ACCOUNT_ID`, `$KV_*_ID`, `$SECRET(*)`, `$WORKER_NAME(...)`) used by the deployment service [scripts/release/testdata/golden-manifest.json:20-55]().

**Preview Deployment Tier Architecture**
```mermaid
graph LR
  subgraph "Tier 1 - Gatekeepers"
    [gatekeeper-google] --> [GatekeeperVendor]
    [gatekeeper-github] --> [GatekeeperVendor]
  end

  subgraph "Tier 2 - Backend Kernel"
    [GatekeeperVendor] --> [workshop-backend]
    [workshop-backend] --> [OverseerDurableObject]
    [workshop-backend] --> [UserDurableObject]
  end

  subgraph "Tier 3 - Router"
    [workshop-backend] --> [router]
    [router] --> [BrowserClient]
  end
```
Sources: [.github/workflows/preview.yml:50-140](), [scripts/release/testdata/golden-manifest.json:20-55](), [wrangler.jsonc:1-13]().

For deep dives into workflows, preview automation, and task tooling, see [CI/CD, Previews & Release Tooling](#5.4).

***

**Child Pages:**
*   [Public Server Configuration](#5.1)
*   [Testing Infrastructure](#5.2)
*   [Agent Evals](#5.3)
*   [CI/CD, Previews & Release Tooling](#5.4)

---

# Page: Public Server Configuration

# Public Server Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/ai-gateway-billing.md](docs/ai-gateway-billing.md)
- [docs/oauth-signin.md](docs/oauth-signin.md)
- [docs/public-server.md](docs/public-server.md)
- [packages/gatekeeper-email/README.md](packages/gatekeeper-email/README.md)
- [packages/gatekeeper-email/wrangler.jsonc](packages/gatekeeper-email/wrangler.jsonc)
- [packages/gatekeeper-github/wrangler.jsonc](packages/gatekeeper-github/wrangler.jsonc)
- [packages/gatekeeper-google/cloudflare.config.ts](packages/gatekeeper-google/cloudflare.config.ts)
- [packages/gatekeeper-google/wrangler.jsonc](packages/gatekeeper-google/wrangler.jsonc)
- [packages/workshop-backend/__tests__/ai-gateway.test.ts](packages/workshop-backend/__tests__/ai-gateway.test.ts)
- [packages/workshop-backend/__tests__/ai-models.test.ts](packages/workshop-backend/__tests__/ai-models.test.ts)
- [packages/workshop-backend/__tests__/device-session-callback.test.ts](packages/workshop-backend/__tests__/device-session-callback.test.ts)
- [packages/workshop-backend/__tests__/device-session-handoff.test.ts](packages/workshop-backend/__tests__/device-session-handoff.test.ts)
- [packages/workshop-backend/__tests__/device-session-lifecycle.test.ts](packages/workshop-backend/__tests__/device-session-lifecycle.test.ts)
- [packages/workshop-backend/__tests__/user-models.test.ts](packages/workshop-backend/__tests__/user-models.test.ts)
- [packages/workshop-backend/__tests__/web-fetch.test.ts](packages/workshop-backend/__tests__/web-fetch.test.ts)
- [packages/workshop-backend/src/ai-gateway.ts](packages/workshop-backend/src/ai-gateway.ts)
- [packages/workshop-backend/src/ai-models.ts](packages/workshop-backend/src/ai-models.ts)
- [packages/workshop-backend/src/analytics.ts](packages/workshop-backend/src/analytics.ts)
- [packages/workshop-backend/src/auth/device-session-callback.ts](packages/workshop-backend/src/auth/device-session-callback.ts)
- [packages/workshop-backend/src/auth/device-session-handoff.ts](packages/workshop-backend/src/auth/device-session-handoff.ts)
- [packages/workshop-backend/src/system-prompt-blocks.ts](packages/workshop-backend/src/system-prompt-blocks.ts)
- [packages/workshop-backend/src/web-fetch.ts](packages/workshop-backend/src/web-fetch.ts)
- [packages/workshop-backend/wrangler.jsonc](packages/workshop-backend/wrangler.jsonc)
- [packages/workshop-frontend/src/AddModelModal.test.tsx](packages/workshop-frontend/src/AddModelModal.test.tsx)
- [packages/workshop-frontend/src/AddModelModal.tsx](packages/workshop-frontend/src/AddModelModal.tsx)
- [packages/workshop-frontend/src/AuthContext.test.tsx](packages/workshop-frontend/src/AuthContext.test.tsx)
- [packages/workshop-frontend/src/features/chat/composer/ComposerModelSelector.tsx](packages/workshop-frontend/src/features/chat/composer/ComposerModelSelector.tsx)
- [plans/decision-models.md](plans/decision-models.md)
- [scripts/release/testdata/golden-manifest.json](scripts/release/testdata/golden-manifest.json)
- [wrangler.jsonc](wrangler.jsonc)

</details>



This page covers running Cloudflare OS as a public, multi-user service. It details identity federation via authentication gatekeepers, server-managed AI Gateway inference routing, free-tier vs. BYOK (Bring Your Own Key) tiered billing, and Cloudflare account-linked top-up flows.

Sources: [docs/public-server.md:1-8]()

---

## Multi-User Service Architecture

When configured for multi-user production use, Cloudflare OS transitions from single-tenant self-hosting to an isolated multi-tenant architecture. Identity is federated across external OAuth providers, LLM routing is centralized through server-managed credentials, and usage is metered via daily allowances and connected Cloudflare billing.

Sources: [docs/public-server.md:1-11]()

---

## Authentication Configuration & Gatekeepers

Public sign-in relies on **Authentication Gatekeepers**. Each auth-capable gatekeeper uses its OAuth flow to verify the user via their verified email address (`user-details.read`), which serves as the primary account key across sessions.

### Key Environment Variables

| Variable | Description |
| :--- | :--- |
| `AUTH_GATEKEEPERS` | Comma-separated allowlist of vendor IDs (e.g., `google,github,cloudflare`) permitted to drive sign-in [docs/public-server.md:9-15](). |
| `DISABLE_PASSWORD_AUTH` | When set to `"true"`, hides username/password sign-in and signup fields, enforcing gatekeeper-only authentication [docs/public-server.md:18](). |
| `PUBLIC_BASE_URL` | Base URL used to construct exact OAuth redirect URIs (`${PUBLIC_BASE_URL}/gatekeeper/{vendor}/oauth`) [docs/public-server.md:28](). |

### Sign-in Data Flow

The following diagram maps natural language sign-in concepts to backend routing functions and Durable Objects:

**Authentication and Gatekeeper Handoff**
```mermaid
sequenceDiagram
    participant Browser as "LoginPage"
    participant Router as "workshop-backend (Router)"
    participant PendingLogin as "PendingLogin (DurableObject)"
    participant Gatekeeper as "GatekeeperVendor"

    Browser->>Router: "GET /api/auth/login/{vendor}"
    Router->>PendingLogin: "createSession()"
    Router->>Gatekeeper: "getAuthUrl(redirectUri)"
    Gatekeeper-->>Router: "OAuth Authorization URL"
    Router-->>Browser: "Redirect to OAuth Provider"
    Browser->>Gatekeeper: "Authenticate & Consent"
    Gatekeeper->>Router: "GET /gatekeeper/{vendor}/oauth?code=..."
    Router->>Gatekeeper: "handleOauthCode(code)"
    Gatekeeper-->>Router: "Verified Email Profile"
    Router->>PendingLogin: "fulfill(email)"
    Browser->>Router: "pollSession(sessionId)"
    Router->>PendingLogin: "getResult()"
    PendingLogin-->>Router: "Email Verified"
    Router-->>Browser: "Set Session Cookie"
```
Sources: [docs/public-server.md:9-22](), [packages/gatekeeper-cloudflare/src/oauth.ts:35-38]()

---

## AI Gateway & Inference Routing

In public server mode, models are accessed through server-managed credentials via Cloudflare AI Gateway rather than client keys.

### Configuration Variables (`CF_AI_GATEWAY_*`)

*   `CF_AI_GATEWAY`: Enables gateway mode and specifies the gateway name [packages/workshop-backend/src/ai-gateway.ts:107]().
*   `CF_AI_GATEWAY_ACCOUNT_ID`: Required gateway owner account ID [packages/workshop-backend/src/ai-gateway.ts:108-111]().
*   `CF_AI_GATEWAY_API_TOKEN`: Run and Read token required for HTTPS-routed providers (like Google) or cross-account gateway setups [packages/workshop-backend/src/ai-gateway.ts:112](), [docs/public-server.md:44-49]().
*   `CF_AI_GATEWAY_PROVIDERS`: Comma-separated list of enabled providers (e.g., `"anthropic,openai,google,cloudflare"`) [packages/workshop-backend/src/ai-gateway.ts:130-132]().
*   `CF_AI_GATEWAY_USE_BINDING`: Controls transport selection (`false` opts out of using the `WORKERS_AI` service binding for gateway transport) [packages/workshop-backend/src/ai-gateway.ts:115-118]().

### `AiGatewayConfig` Implementation

The `AiGatewayConfig` class instantiated by `getAiGatewayConfig(env)` validates gateway parameters, selects the appropriate transport (`WORKERS_AI` service binding vs. HTTPS REST with token), and resolves model definitions [packages/workshop-backend/src/ai-gateway.ts:79-142]().

**AI Gateway Resolution Data Flow**
```mermaid
graph TD
    subgraph "workshop-backend"
        A["getModel(env, config, initiator, options)"] --> B["getAiGatewayConfig(env)"]
        B --> C["AiGatewayConfig"]
        C -->|Valid| D["AiGatewayConfig.resolveModel(modelId)"]
        C -->|Has Binding| E["AiGatewayConfig.bindingFor(provider)"]
    end

    subgraph "Cloudflare Infrastructure"
        D --> F["Cloudflare AI Gateway"]
        E --> F
        F --> G["LLM Provider Endpoint"]
        F -.-> H["getAiGatewayLogCost()"]
    end
```
Sources: [packages/workshop-backend/src/ai-gateway.ts:79-142](), [packages/workshop-backend/src/ai-models.ts:99-133]()

---

## Free Tier vs. BYOK Billing & Cloudflare Top-Up Flow

When `ENABLE_CLOUDFLARE_LIMITS` is set to `"true"`, the system switches from unlimited usage to a tiered quota and funding model [docs/public-server.md:17]().

### Billing Logic (`checkUsageAndBalance`)

Before each user-initiated agent turn, the overseer invokes quota checks via `UserDurableObject`:
1.  **Connected & Balance $\ge \$2$**: Billed directly to the user's connected Cloudflare AI Gateway account. Daily free-tier counters remain untouched.
2.  **Within Free Daily Allowance**: Allowed up to a configured daily request limit, served via the platform's AI Gateway [docs/public-server.md:6-7]().
3.  **Exhausted & Unconnected / Balance $<\$2$**: Blocked with an interactive modal prompting the user to connect Cloudflare or top up credits.

### Cloudflare Gatekeeper Integration

The billing subsystem interacts with the Cloudflare gatekeeper connection via `getUsableAccessToken()` to read credit balances and query account details [docs/public-server.md:17](). Required OAuth scopes include `offline_access`, `aig.read`, `aig.run`, `user-details.read`, and `account-settings.read`.

Sources: [docs/public-server.md:1-81](), [docs/ai-gateway-billing.md:1-112]()

---

## Secure Web Fetch & SSRF Protection

In public deployments, tools like `webFetch` retrieve external URLs [packages/workshop-backend/src/web-fetch.ts:1-11](). Server-side security relies on workerd's post-DNS-lookup IP filtering enabled by the `global_fetch_strictly_public` compatibility flag in `wrangler.jsonc`, which blocks private network and reserved IP ranges (RFC1918, loopback) [packages/workshop-backend/src/web-fetch.ts:12-19](). Document conversion to Markdown is delegated to `env.WORKERS_AI.toMarkdown()` [packages/workshop-backend/src/web-fetch.ts:6-10, 162-178]().

Sources: [packages/workshop-backend/src/web-fetch.ts:1-180](), [packages/workshop-backend/__tests__/web-fetch.test.ts:35-67]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [docs/build-system.md](docs/build-system.md)
- [docs/testing.md](docs/testing.md)
- [packages/gatekeeper-github/vite.config.ts](packages/gatekeeper-github/vite.config.ts)
- [packages/gatekeeper-gitlab/package.json](packages/gatekeeper-gitlab/package.json)
- [packages/gatekeeper-gitlab/vite.config.ts](packages/gatekeeper-gitlab/vite.config.ts)
- [packages/gatekeeper-google/vitest.config.ts](packages/gatekeeper-google/vitest.config.ts)
- [packages/gatekeeper-kit/__tests__/endpoint.test.ts](packages/gatekeeper-kit/__tests__/endpoint.test.ts)
- [packages/gatekeeper-kit/__tests__/response-body.test.ts](packages/gatekeeper-kit/__tests__/response-body.test.ts)
- [packages/gatekeeper-kit/__tests__/workerd/cursors.test.ts](packages/gatekeeper-kit/__tests__/workerd/cursors.test.ts)
- [packages/gatekeeper-kit/src/cursors.ts](packages/gatekeeper-kit/src/cursors.ts)
- [packages/gatekeeper-kit/src/endpoint.ts](packages/gatekeeper-kit/src/endpoint.ts)
- [packages/gatekeeper-scheduler/vitest.config.ts](packages/gatekeeper-scheduler/vitest.config.ts)
- [packages/integration-tests/README.md](packages/integration-tests/README.md)
- [packages/integration-tests/__tests__/auto-approval-policy.test.ts](packages/integration-tests/__tests__/auto-approval-policy.test.ts)
- [packages/integration-tests/__tests__/connect-handoff.test.ts](packages/integration-tests/__tests__/connect-handoff.test.ts)
- [packages/integration-tests/__tests__/external-message-round-trip.test.ts](packages/integration-tests/__tests__/external-message-round-trip.test.ts)
- [packages/integration-tests/__tests__/external-message-verification.test.ts](packages/integration-tests/__tests__/external-message-verification.test.ts)
- [packages/integration-tests/__tests__/observer-exclusion.test.ts](packages/integration-tests/__tests__/observer-exclusion.test.ts)
- [packages/integration-tests/__tests__/observer-reverification.test.ts](packages/integration-tests/__tests__/observer-reverification.test.ts)
- [packages/integration-tests/__tests__/observer-scope-promotion.test.ts](packages/integration-tests/__tests__/observer-scope-promotion.test.ts)
- [packages/integration-tests/__tests__/sensitive-observations.test.ts](packages/integration-tests/__tests__/sensitive-observations.test.ts)
- [packages/integration-tests/__tests__/worker-inputs.test.ts](packages/integration-tests/__tests__/worker-inputs.test.ts)
- [packages/integration-tests/__tests__/workshop-action-history.test.ts](packages/integration-tests/__tests__/workshop-action-history.test.ts)
- [packages/integration-tests/__tests__/workshop-admin-policy.test.ts](packages/integration-tests/__tests__/workshop-admin-policy.test.ts)
- [packages/integration-tests/__tests__/workshop-agent-actions.test.ts](packages/integration-tests/__tests__/workshop-agent-actions.test.ts)
- [packages/integration-tests/__tests__/workshop-agent-context.test.ts](packages/integration-tests/__tests__/workshop-agent-context.test.ts)
- [packages/integration-tests/__tests__/workshop-agent.test.ts](packages/integration-tests/__tests__/workshop-agent.test.ts)
- [packages/integration-tests/__tests__/workshop-blueprints.test.ts](packages/integration-tests/__tests__/workshop-blueprints.test.ts)
- [packages/integration-tests/__tests__/workshop-changes.test.ts](packages/integration-tests/__tests__/workshop-changes.test.ts)
- [packages/integration-tests/__tests__/workshop-chat-recovery.test.ts](packages/integration-tests/__tests__/workshop-chat-recovery.test.ts)
- [packages/integration-tests/__tests__/workshop-console-logs.test.ts](packages/integration-tests/__tests__/workshop-console-logs.test.ts)
- [packages/integration-tests/__tests__/workshop-gadget-removal.test.ts](packages/integration-tests/__tests__/workshop-gadget-removal.test.ts)
- [packages/integration-tests/__tests__/workshop-hooks.test.ts](packages/integration-tests/__tests__/workshop-hooks.test.ts)
- [packages/integration-tests/__tests__/workshop-lifecycle.test.ts](packages/integration-tests/__tests__/workshop-lifecycle.test.ts)
- [packages/integration-tests/__tests__/workshop-presence.test.ts](packages/integration-tests/__tests__/workshop-presence.test.ts)
- [packages/integration-tests/__tests__/workshop-sharing.test.ts](packages/integration-tests/__tests__/workshop-sharing.test.ts)
- [packages/integration-tests/__tests__/workshop-steering.test.ts](packages/integration-tests/__tests__/workshop-steering.test.ts)
- [packages/integration-tests/fixtures/gatekeeper-test/src/env.d.ts](packages/integration-tests/fixtures/gatekeeper-test/src/env.d.ts)
- [packages/integration-tests/fixtures/gatekeeper-test/src/test-gatekeeper.ts](packages/integration-tests/fixtures/gatekeeper-test/src/test-gatekeeper.ts)
- [packages/integration-tests/fixtures/gatekeeper-test/wrangler.jsonc](packages/integration-tests/fixtures/gatekeeper-test/wrangler.jsonc)
- [packages/integration-tests/package.json](packages/integration-tests/package.json)
- [packages/integration-tests/src/global-setup.ts](packages/integration-tests/src/global-setup.ts)
- [packages/integration-tests/src/harness.ts](packages/integration-tests/src/harness.ts)
- [packages/integration-tests/src/mock-model.ts](packages/integration-tests/src/mock-model.ts)
- [packages/integration-tests/src/rpc-client.ts](packages/integration-tests/src/rpc-client.ts)
- [packages/integration-tests/src/worker-inputs.ts](packages/integration-tests/src/worker-inputs.ts)
- [packages/integration-tests/vite.config.ts](packages/integration-tests/vite.config.ts)
- [packages/integration-tests/vitest.config.ts](packages/integration-tests/vitest.config.ts)
- [packages/router/vitest.config.ts](packages/router/vitest.config.ts)
- [packages/typed-storage/vitest.config.ts](packages/typed-storage/vitest.config.ts)
- [packages/workshop-backend/__tests__/agent-progress.test.ts](packages/workshop-backend/__tests__/agent-progress.test.ts)
- [packages/workshop-backend/__tests__/durable-decision-resume.test.ts](packages/workshop-backend/__tests__/durable-decision-resume.test.ts)
- [packages/workshop-backend/__tests__/test-worker.ts](packages/workshop-backend/__tests__/test-worker.ts)
- [packages/workshop-backend/vitest.config.ts](packages/workshop-backend/vitest.config.ts)
- [packages/workshop-backend/vitest.integration.config.ts](packages/workshop-backend/vitest.integration.config.ts)
- [plans/spawner-with-persistence.md](plans/spawner-with-persistence.md)
- [scripts/assert-workerd.ts](scripts/assert-workerd.ts)

</details>



The testing infrastructure implements a two-tier strategy designed to balance execution speed with high-fidelity production simulation. The architecture distinguishes between **Unit Tests**, which run inside an isolated Workers runtime via `vitest-pool-workers`, and **Integration Tests**, which execute real Workers in `workerd` using Wrangler's `createTestHarness` and Cap'n Web over WebSockets.

---

## Two-Tier Test Strategy

The codebase utilizes distinct Vitest configurations depending on the required simulation depth:

| Tier | Tooling | Environment | Scope |
| :--- | :--- | :--- | :--- |
| **Unit** | `vitest-pool-workers` | In-isolate (Miniflare) | Logic validation, `typed-storage`, pure functions, isolated durable objects. |
| **Integration** | `createTestHarness` | Out-of-process (`workerd`) | End-to-end RPC flows, cross-Worker communication, network interception. |

### Unit Testing (In-Isolate)
Unit tests for packages like `workshop-backend` run inside the Workers runtime via the `vitest-pool-workers` pool `[packages/workshop-backend/vitest.config.ts:68-106]()`. Tests access runtime-specific APIs (such as `crypto.subtle` and `Uint8Array` serialization methods) and configure test-only Durable Object bindings like `TEST_OVERSEER`, `TEST_USER`, and `SPAN_RECORDER` with SQLite storage `[packages/workshop-backend/vitest.config.ts:79-104]()`.

### Integration Testing (Out-of-Process)
Integration tests drive the system as a black box using `@gadgets/integration-tests`. The `workshop-backend` and gatekeepers boot as real Workers in `workerd` using Wrangler's `createTestHarness()` `[packages/integration-tests/src/harness.ts:1-13]()`. Communication occurs over WebSockets via Cap'n Web RPC `[packages/integration-tests/src/rpc-client.ts:49-53]()`.

Sources: `[packages/workshop-backend/vitest.config.ts:68-106]()`, `[packages/integration-tests/src/harness.ts:1-13]`, `[packages/integration-tests/src/rpc-client.ts:49-53]()`

---

## Integration Test Toolkit

The `@gadgets/integration-tests` package provides core modules for test orchestration (`harness.ts`), RPC client interactions (`rpc-client.ts`), network isolation (`network-interceptor.ts`), and LLM simulation (`mock-model.ts`) `[packages/integration-tests/package.json:6-11]()`.

### 1. The Harness (`harness.ts`)
`startHarness()` orchestrates the test cluster lifecycle `[packages/integration-tests/src/harness.ts:128-141]()`. It reads `wrangler.jsonc` files, validates them against `WORKER_CONFIG`, injects service bindings for requested gatekeepers, and disables local-dev var leakage by requiring an empty secrets list `[packages/integration-tests/src/harness.ts:36-126]()`.

Diagram: Integration Test Cluster Architecture (Code Entity Space)
```mermaid
graph TD
    subgraph "Node.js Process"
        TEST["Vitest Test Case\n(__tests__/*.test.ts)"]
        HARNESS["startHarness()\nharness.ts"]
        CLIENT["connect()\nrpc-client.ts"]
    end

    subgraph "workerd Runtime"
        WORKSHOP["workshop-backend\n(Workshop Worker)"]
        GK_TEST["gatekeeper-test\n(Fixture Worker)"]
    end

    TEST --> HARNESS
    HARNESS -- "boots via createTestHarness" --> WORKSHOP
    HARNESS -- "boots via wrangler config" --> GK_TEST
    TEST --> CLIENT
    CLIENT -- "WebSocket /api (Cap'n Web)" --> WORKSHOP
    WORKSHOP -- "Service Binding GATEKEEPER_TEST" --> GK_TEST
```
Sources: `[packages/integration-tests/src/harness.ts:36-141]`, `[packages/integration-tests/src/rpc-client.ts:49-53]()`

### 2. Network Interceptor (`network-interceptor.ts`)
The `NetworkInterceptor` patches `globalThis.fetch` in the Node test process to intercept outbound HTTP requests from `workerd`, preventing real internet access. Handlers match URLs and return mock responses `[packages/integration-tests/src/mock-model.ts:125-165]()`. Unmatched external requests fail the test, and unmocked calls are verified in `afterAll` `[packages/integration-tests/__tests__/workshop-lifecycle.test.ts:15-26]()`.

Sources: `[packages/integration-tests/src/mock-model.ts:125-165]`, `[packages/integration-tests/__tests__/workshop-lifecycle.test.ts:15-26]()`

### 3. RPC Client (`rpc-client.ts`)
`rpc-client.ts` establishes a WebSocket connection to the Workshop's `/api` endpoint, returning an `RpcStub<PublicApi>` `[packages/integration-tests/src/rpc-client.ts:49-54]()`. It provides helpers for deterministic sign-up/login (bypassing slow argon2id hashing with a SHA-256 stand-in), active workspace polling (`waitFor`), and subscription wrappers like `listConnectedAccounts` `[packages/integration-tests/src/rpc-client.ts:22-30]()`, `[packages/integration-tests/src/rpc-client.ts:76-89]()`, `[packages/integration-tests/src/rpc-client.ts:109-135]()`.

Sources: `[packages/integration-tests/src/rpc-client.ts:22-135]()`

### 4. Mock Model (`mock-model.ts`)
The mock model layer provides `scriptedChatCompletions` and `mockChatCompletion` to simulate OpenAI-compatible streaming chat endpoints and AI agent steps `[packages/integration-tests/src/mock-model.ts:125-165]()`. It handles auxiliary requests (such as thread titles and tool binding names) and replays scripted text or tool-call responses in order `[packages/integration-tests/src/mock-model.ts:19-42]`, `[packages/integration-tests/src/mock-model.ts:125-165]()`.

Sources: `[packages/integration-tests/src/mock-model.ts:19-165]()`

---

## Fixture Gatekeeper Harness

To test complex observer verification mechanics without relying on external SaaS APIs, the suite uses the `gatekeeper-test` fixture `[packages/integration-tests/fixtures/gatekeeper-test/src/test-gatekeeper.ts:1-21]()`.

### Control Mechanism
The fixture utilizes a `TestControl` Durable Object alongside `TestGatekeeper` to record verification outcomes and inspect ambient verification counts `[packages/integration-tests/fixtures/gatekeeper-test/src/test-gatekeeper.ts:105-155]()`.

Diagram: Gatekeeper Fixture and Control Flow (Code Entity Space)
```mermaid
graph LR
    subgraph "gatekeeper-test Worker"
        V["GatekeeperVendor\n(WorkerEntrypoint)"]
        A["TestAccount\n(WorkerEntrypoint)"]
        G["TestGatekeeper\n(DurableObject)"]
        C["TestControl\n(DurableObject)"]
    end

    V -- "mints stubs" --> A
    A -- "returns instance" --> G
    G -- "queries outcome" --> C
    
    subgraph "Interface Contracts"
        V -- "implements" --> IV["GatekeeperVendor"]
        A -- "implements" --> IA["GatekeeperUser"]
        G -- "implements" --> IG["GatekeeperSession"]
    end
```
Sources: `[packages/integration-tests/fixtures/gatekeeper-test/src/test-gatekeeper.ts:22-155]()`

---

## Storage and Isolation Policies

Integration tests do not re-initialize storage between test cases because server resets disrupt active WebSocket connections `[packages/integration-tests/src/rpc-client.ts:33-35]()`. 

### Isolation by Convention
1. **Fresh Identities:** Each test allocates unique usernames via `nextUsernames()` to avoid state collisions `[packages/integration-tests/src/rpc-client.ts:36-47]()`.
2. **Concurrent Execution:** Tests run concurrently using `it.concurrent`, requiring teardown verification to occur in `afterAll` rather than `afterEach` `[packages/integration-tests/__tests__/workshop-lifecycle.test.ts:15-26]()`.
3. **Prebuilt Validation:** Global setup tasks ensure validated worker outputs are shared across test workers via `WORKSHOP_INTEGRATION_PREBUILT=1` `[packages/integration-tests/src/harness.ts:103-105]()`, `[packages/integration-tests/vite.config.ts:31-43]()`.

Sources: `[packages/integration-tests/src/rpc-client.ts:33-47]`, `[packages/integration-tests/src/harness.ts:103-105]`, `[packages/integration-tests/vite.config.ts:31-43]`, `[packages/integration-tests/__tests__/workshop-lifecycle.test.ts:15-26]()`

---

# Page: Agent Evals

# Agent Evals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/integration-tests/__tests__/network-interceptor.test.ts](packages/integration-tests/__tests__/network-interceptor.test.ts)
- [packages/integration-tests/src/agent-session.ts](packages/integration-tests/src/agent-session.ts)
- [packages/integration-tests/src/network-interceptor.ts](packages/integration-tests/src/network-interceptor.ts)
- [packages/workshop-backend/__tests__/agent-compaction.test.ts](packages/workshop-backend/__tests__/agent-compaction.test.ts)
- [packages/workshop-backend/src/agent-compaction.ts](packages/workshop-backend/src/agent-compaction.ts)
- [packages/workshop-evals/evals/change-calendar.eval.ts](packages/workshop-evals/evals/change-calendar.eval.ts)
- [packages/workshop-evals/evals/chess.eval.ts](packages/workshop-evals/evals/chess.eval.ts)
- [packages/workshop-evals/evals/compaction.eval.ts](packages/workshop-evals/evals/compaction.eval.ts)
- [packages/workshop-evals/evals/incident-desk.eval.ts](packages/workshop-evals/evals/incident-desk.eval.ts)
- [packages/workshop-evals/evals/worker-logs.eval.ts](packages/workshop-evals/evals/worker-logs.eval.ts)
- [packages/workshop-evals/src/budgets.ts](packages/workshop-evals/src/budgets.ts)
- [packages/workshop-evals/src/comparison.test.ts](packages/workshop-evals/src/comparison.test.ts)
- [packages/workshop-evals/src/comparison.ts](packages/workshop-evals/src/comparison.ts)
- [packages/workshop-evals/src/config.test.ts](packages/workshop-evals/src/config.test.ts)
- [packages/workshop-evals/src/config.ts](packages/workshop-evals/src/config.ts)
- [packages/workshop-evals/src/eval.ts](packages/workshop-evals/src/eval.ts)
- [packages/workshop-evals/src/global-setup.test.ts](packages/workshop-evals/src/global-setup.test.ts)
- [packages/workshop-evals/src/global-setup.ts](packages/workshop-evals/src/global-setup.ts)
- [packages/workshop-evals/src/harness.test.ts](packages/workshop-evals/src/harness.test.ts)
- [packages/workshop-evals/src/harness.ts](packages/workshop-evals/src/harness.ts)
- [packages/workshop-evals/src/results.ts](packages/workshop-evals/src/results.ts)
- [packages/workshop-evals/src/target-egress.test.ts](packages/workshop-evals/src/target-egress.test.ts)
- [packages/workshop-evals/src/target.ts](packages/workshop-evals/src/target.ts)
- [packages/workshop-evals/src/task.ts](packages/workshop-evals/src/task.ts)
- [packages/workshop-evals/src/trajectory-markdown.test.ts](packages/workshop-evals/src/trajectory-markdown.test.ts)
- [packages/workshop-evals/src/trajectory-markdown.ts](packages/workshop-evals/src/trajectory-markdown.ts)
- [packages/workshop-evals/src/verifier.ts](packages/workshop-evals/src/verifier.ts)
- [packages/workshop-evals/tsconfig.json](packages/workshop-evals/tsconfig.json)
- [packages/workshop-evals/vitest.eval.config.ts](packages/workshop-evals/vitest.eval.config.ts)
- [packages/workshop-frontend/src/ChatInterface.actions.test.tsx](packages/workshop-frontend/src/ChatInterface.actions.test.tsx)
- [packages/workshop-frontend/src/hookToggles.browser.test.tsx](packages/workshop-frontend/src/hookToggles.browser.test.tsx)
- [scripts/evals/compare-results.ts](scripts/evals/compare-results.ts)
- [scripts/evals/eval-keys.test.ts](scripts/evals/eval-keys.test.ts)
- [scripts/evals/eval-keys.ts](scripts/evals/eval-keys.ts)
- [scripts/evals/validate-results.ts](scripts/evals/validate-results.ts)

</details>



## Purpose and Scope
The `workshop-evals` package provides the evaluation harness, task definitions, configuration tooling, and automated execution pipelines for assessing AI agent performance across multi-turn tasks in Cloudflare OS. It combines the `vitest-evals` test harness framework with local test integrations (`@gadgets/integration-tests`) to drive agent sessions, verify programmatic correctness via robust invariants, and track execution budgets across model variants.

Sources: `packages/workshop-evals/src/harness.ts:50-54](), [packages/integration-tests/src/agent-session.ts:99-120]()`

---

## Eval Harness & Execution Flow
The eval harness is initialized via `createWorkshopHarness`, which wraps real Workshop runs into `vitest-evals` conformant tasks [packages/workshop-evals/src/harness.ts:50-54](). Each run executes a series of task turns with strict time budgets partitioned between agent generation and programmatic verification [packages/workshop-evals/src/harness.ts:65-79]().

```mermaid
graph TD
    PromptSpace["NaturalLanguagePrompt: EvalTask.turns.prompt"] --> HarnessFunc["createWorkshopHarness()"]
    HarnessFunc --> TargetFunc["openLocalEvalTarget()"]
    TargetFunc --> RunTurnMethod["WorkshopAgentSession.runTurn()"]
    RunTurnMethod --> VerifierClass["EvalVerifier.collect()"]
    VerifierClass --> CheckPass{{"EvalCheck pass === true"}}
    CheckPass -- "Yes" --> AcceptMethod["session.acceptChanges()"]
    CheckPass -- "No" --> FailRun["Record Failure & Terminate"]
    AcceptMethod --> NextTurn{{"More Turns in EvalTask?"}}
    NextTurn -- "Yes" --> RunTurnMethod
    NextTurn -- "No" --> CompleteRun["EvalRunOutput Success"]
```
*Sources: [packages/workshop-evals/src/harness.ts:50-162](), [packages/integration-tests/src/agent-session.ts:99-120]()*

The harness enforces strict time boundaries using `withTimeout` and `beforeDeadline` utilities [packages/workshop-evals/src/harness.ts:18-47](). If an agent turn or verification phase exceeds its allocated budget (`EVAL_AGENT_BUDGET_MS` or `EVAL_VERIFICATION_BUDGET_MS`), an `EvalDeadlineError` is raised, terminating the trial [packages/workshop-evals/src/harness.ts:65-79]().

Sources: `packages/workshop-evals/src/harness.ts:18-162](), [packages/workshop-evals/src/budgets.ts:1-4` [packages/workshop-evals/src/budgets.ts:1-3]()

---

## Configuration, Budgets & Task Schema
The eval environment is configured via `evalMatrix`, `resolveEvalCommit`, and `resolveEvalModel` in `config.ts` [packages/workshop-evals/src/config.ts:40-107](). 

```mermaid
graph TD
    EnvVars["ProcessEnv: WORKSHOP_EVAL_MODELS"] --> MatrixFunc["evalMatrix()"]
    MatrixFunc --> ModelFunc["resolveEvalModel()"]
    ModelFunc --> SuggestedDict["SUGGESTED_MODELS"]
    EnvCommit["WORKSHOP_EVAL_COMMIT / GITHUB_SHA"] --> CommitFunc["resolveEvalCommit()"]
    TaskSchema["EvalTask Definition"] --> VersionFunc["taskVersion()"]
```
*Sources: [packages/workshop-evals/src/config.ts:40-107](), [packages/workshop-evals/src/task.ts:32-43]()*

### Budgets and Timeouts
Timeouts are governed by constants defined in `packages/workshop-evals/src/budgets.ts`:
- `EVAL_AGENT_BUDGET_MS`: `28 * 60_000` (28 minutes allocated for model generation across turns) [packages/workshop-evals/src/budgets.ts:1-1]()
- `EVAL_VERIFICATION_BUDGET_MS`: `2 * 60_000` (2 minutes allocated for programmatic verification) [packages/workshop-evals/src/budgets.ts:2-2]()
- `EVAL_TEST_TIMEOUT_MS`: `40 * 60_000` (Overall test suite timeout margin) [packages/workshop-evals/src/budgets.ts:3-3]()

### Task Definition Schema
Tasks are validated using `defineEvalTask` and hashed for reproducibility via `taskVersion` [packages/workshop-evals/src/task.ts:32-43](). An `EvalTask` consists of an ID and an array of `EvalTurn` objects, each containing a natural language prompt and verification hooks [packages/workshop-evals/src/task.ts:24-27]().

Sources: `packages/workshop-evals/src/config.ts:1-115](), [packages/workshop-evals/src/task.ts:1-65` [packages/workshop-evals/src/budgets.ts:1-3]()

---

## Agent-Session Driving & Verification
Eval execution relies on the `WorkshopAgentSession` interface defined in `@gadgets/integration-tests/agent-session` [packages/integration-tests/src/agent-session.ts:99-120](). The session manages a fresh local Workshop account and workspace, driving agent turns via Cap'n Web RPC [packages/integration-tests/src/agent-session.ts:99-120]().

The `EvalVerifier` class (defined in `packages/workshop-evals/src/verifier.ts`) executes independent functional assertions against the agent's provisional `Workpiece` branch [packages/workshop-evals/src/verifier.ts:48-57](). It provides methods like `verifier.check()` and `verifier.connect()` to inspect UI stubs, tool output, and RPC state [packages/workshop-evals/src/verifier.ts:71-91]().

Sources: `packages/integration-tests/src/agent-session.ts:99-120](), [packages/workshop-evals/src/verifier.ts:48-113` [packages/workshop-evals/src/verifier.ts:48-113]()

---

## Comparison & Trajectory Reporting
Results from multiple eval runs can be aggregated, compared, and rendered into markdown summaries using utilities in `packages/workshop-evals/src/comparison.ts`.

| Function / Type | Description |
| --------------- | ----------- |
| `compareEvalResults()` | Compares baseline and candidate evaluation runs, performing Fisher's exact test on pass counts and Mann-Whitney U tests on cache hit rates [packages/workshop-evals/src/comparison.ts:50-54]() |
| `renderEvalComparison()` | Renders an `EvalComparison` report into Markdown format with statistical significance indicators [packages/workshop-evals/src/comparison.test.ts:91-93]() |
| `EvalStats` | Aggregated metrics per task/model cohort (pass rates, duration, tool errors, cache hit rates) [packages/workshop-evals/src/comparison.ts:5-40]() |

Sources: `packages/workshop-evals/src/comparison.ts:1-72](), [packages/workshop-evals/src/comparison.test.ts:1-169` [packages/workshop-evals/src/comparison.test.ts:1-169]()

---

## Task Definition & Execution (`eval.ts`)
Tasks are registered as Vitest test cases via `defineTaskEval` in `packages/workshop-evals/src/eval.ts` [packages/workshop-evals/src/eval.ts:39-41](). Trials run concurrently for each model in the matrix, leveraging `FunctionalJudge` to grade whether all checks passed (`score: 1` vs `score: 0`) [packages/workshop-evals/src/eval.ts:14-33]().

Sources: `packages/workshop-evals/src/eval.ts:1-70` [packages/workshop-evals/src/eval.ts:1-70]()

---

## Evals GitHub Workflow
Automated runs are executed via the GitHub Actions workflow defined in `.github/workflows/workshop-evals.yml` [.github/workflows/workshop-evals.yml:1-74]().

```mermaid
graph TD
    WorkflowDispatch["workflow_dispatch inputs: models, trials"] --> Checkout["actions/checkout@v7"]
    Checkout --> SetupVP["voidzero-dev/setup-vp@v1.17.0 Node 24.19.0"]
    SetupVP --> RunEvals["pnpm evals WORKSHOP_EVAL_MODELS"]
    RunEvals --> UploadArtifact["actions/upload-artifact results.json"]
    UploadArtifact --> PublishReport["getsentry/vitest-evals@v0 publish-check: true"]
```
*Sources: [.github/workflows/workshop-evals.yml:1-74]()*

The workflow supports `workflow_dispatch` triggers with customizable model strings, trial counts, and report-only boolean flags [.github/workflows/workshop-evals.yml:4-16](). Results are output to `.wrangler/evals/results.json` and published as a GitHub check via `getsentry/vitest-evals` [.github/workflows/workshop-evals.yml:53-74]().

Sources: `.github/workflows/workshop-evals.yml:1-74` [.github/workflows/workshop-evals.yml:1-74]()

---

# Page: CI/CD, Previews & Release Tooling

# CI/CD, Previews & Release Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/bonk-pr.yml](.github/workflows/bonk-pr.yml)
- [.github/workflows/bonk.yml](.github/workflows/bonk.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/contribution-policy.yml](.github/workflows/contribution-policy.yml)
- [.github/workflows/github-contract.yml](.github/workflows/github-contract.yml)
- [.github/workflows/preview.yml](.github/workflows/preview.yml)
- [.github/workflows/workshop-evals-pr.yml](.github/workflows/workshop-evals-pr.yml)
- [.github/workflows/workshop-evals.yml](.github/workflows/workshop-evals.yml)
- [.gitignore](.gitignore)
- [REVIEW.md](REVIEW.md)
- [packages/configurator-ui/AGENTS.md](packages/configurator-ui/AGENTS.md)
- [packages/error-reporting/AGENTS.md](packages/error-reporting/AGENTS.md)
- [packages/gatekeeper-google/__tests__/workerd/google-file-creation.test.ts](packages/gatekeeper-google/__tests__/workerd/google-file-creation.test.ts)
- [packages/gatekeeper-google/scripts/record-blank-presentation.ts](packages/gatekeeper-google/scripts/record-blank-presentation.ts)
- [packages/gatekeeper-google/src/blank-presentation.json](packages/gatekeeper-google/src/blank-presentation.json)
- [packages/gatekeeper-google/src/slides-fields.ts](packages/gatekeeper-google/src/slides-fields.ts)
- [scripts/oxlint-plugin.test.ts](scripts/oxlint-plugin.test.ts)
- [scripts/oxlint-plugin.ts](scripts/oxlint-plugin.ts)
- [scripts/preview/preview.ts](scripts/preview/preview.ts)
- [scripts/preview/staging-config.test.ts](scripts/preview/staging-config.test.ts)
- [scripts/preview/staging-config.ts](scripts/preview/staging-config.ts)
- [scripts/release/manifest-lib.test.ts](scripts/release/manifest-lib.test.ts)
- [scripts/release/manifest-lib.ts](scripts/release/manifest-lib.ts)
- [scripts/tsconfig.json](scripts/tsconfig.json)
- [vite.config.ts](vite.config.ts)

</details>



## Purpose and Scope

This page covers the continuous integration and deployment infrastructure, per-PR preview deployments, staging configurations, release manifests, package policies, and the `vp` (Vite+) task and build tooling used across the Cloudflare OS codebase. 

The build system relies heavily on Vite+ tasks (`vp`), strict environment variable passthrough guarantees, automated GitHub Actions workflows (including code review via Bonk, PR previews, contribution policies, and eval comparison), and manifest-driven multi-worker deployments.

---

## 1. GitHub Actions Workflows

The repository uses several specialized GitHub Actions workflows for continuous integration, automated reviews, PR labelling, contribution enforcement, and agent eval comparisons [.github/workflows/ci.yml:1-86](), [.github/workflows/bonk-pr.yml:1-160](), [.github/workflows/contribution-policy.yml:1-37](), [.github/workflows/workshop-evals-pr.yml:1-154]().

### Continuous Integration (`ci.yml`)
The main CI pipeline (`.github/workflows/ci.yml`) runs on pushes to `main` and all pull requests [.github/workflows/ci.yml:1-8](). It splits execution into parallel jobs:
1. **`lint`**: Sets up Node.js via Corepack and Vite+, runs code linting (`pnpm lint:check`), checks script types (`pnpm types:scripts`), validates worker configurations (`pnpm configs:check`), and builds the workspace (`pnpm build`) [.github/workflows/ci.yml:20-63]().
2. **`test`**: Executes test suites across matrix legs (`workshop-backend`, `workshop-frontend`, `integration-tests`, and `other packages`) with filter rules and optimized Vitest worker counts [.github/workflows/ci.yml:66-141](). A strict timeout (`timeout-minutes: 20`) guards against hung test processes [.github/workflows/ci.yml:72]().

### Automated Review & Policy Workflows
- **`bonk-pr.yml` & `bonk.yml`**: Handle automated PR code reviews via the `ask-bonk` GitHub action and on-demand `/bonk` comments [.github/workflows/bonk-pr.yml:1-160](), [.github/workflows/bonk.yml:1-95](). They feature a secure "break-glass" mechanism (`bonk break-glass`) that verifies repository collaborator permissions via the GitHub API before forging passing check runs [.github/workflows/bonk-pr.yml:24-108]().
- **`contribution-policy.yml`**: Runs on `pull_request_target` events using `scripts/contribution-policy.ts` to enforce contribution rules and validate pull request compliance [.github/workflows/contribution-policy.yml:1-37]().
- **`workshop-evals-pr.yml`**: Triggers agent eval comparison runs when changes touch core agent files, prompts, tool descriptions, compaction, or model routing logic (`packages/workshop-backend/src/agent*`, `scripts/evals/**`) [.github/workflows/workshop-evals-pr.yml:1-48]().

```mermaid
graph TD
    PR["Pull Request Event"] --> CI["ci.yml (Lint & Test)"]
    PR --> Bonk["bonk-pr.yml (Automated Review)"]
    PR --> Policy["contribution-policy.yml (Enforce Policy)"]
    PR --> Evals["workshop-evals-pr.yml (Agent Evals)"]

    subgraph "Code Entity Space"
        CI -->|Runs| LintCmd["pnpm lint:check"]
        CI -->|Runs| TestCmd["node scripts/vp/run.ts test"]
        Bonk -->|Executes| AskBonk["Cloudflare-Studio/ask-bonk"]
        Policy -->|Invokes| PolicyScript["scripts/contribution-policy.ts"]
        Evals -->|Invokes| EvalWorkflow["scripts/evals/workflow.ts"]
    end
```
*Sources: [.github/workflows/ci.yml:1-154](), [.github/workflows/bonk-pr.yml:1-164](), [.github/workflows/contribution-policy.yml:1-37](), [.github/workflows/workshop-evals-pr.yml:1-50]()*

---

## 2. Per-PR Preview Deployments & Staging Configuration

Cloudflare OS deploys isolated multi-worker previews for every pull request via `.github/workflows/preview.yml` [.github/workflows/preview.yml:1-133]().

### Security Model for Previews
Deploying previews requires Cloudflare API tokens capable of provisioning Workers, KV namespaces, and R2 buckets. Because the repository is public, GitHub structurally withholds repository secrets from `pull_request` runs originating from forks [.github/workflows/preview.yml:6-13](). Therefore:
- Triggers are restricted strictly to `pull_request`, nightly cleanup schedules, and `workflow_dispatch` [.github/workflows/preview.yml:34-42]().
- Jobs verify that the PR author has write/admin access via the GitHub API before any secret-bearing job starts [.github/workflows/preview.yml:72-84]().

### Staging Configuration & Multi-Tier Deployment (`staging-config.ts`, `preview.ts`)
The script `scripts/preview/staging-config.ts` generates `wrangler.staging.jsonc` files adjacent to each deployable package's `wrangler.jsonc` [scripts/preview/staging-config.ts:1-27](). It translates workspace manifest definitions into concrete preview bindings:
- **Binding-Only Resource Declaration**: Resources like KV namespaces and R2 buckets are declared binding-only in the `previews` block so Wrangler auto-provisions fresh, isolated resources per preview [scripts/preview/staging-config.ts:47-62]().
- **Service Binding Patching**: Service bindings are dynamically repointed to sibling previews rather than baseline workers via `preview_id` [scripts/preview/staging-config.ts:39-44]().
- **Three-Tier Deployment**: `scripts/preview/preview.ts` executes deployments in three sequential tiers: (1) all 16 gatekeepers concurrently, (2) `workshop-backend`, and (3) `router` (which serves the frontend and proxies `/api` and `/gatekeeper/<short>`) [scripts/preview/preview.ts:13-20]().

```mermaid
graph TD
    Workflow[".github/workflows/preview.yml"] --> PreviewScript["scripts/preview/preview.ts"]
    PreviewScript --> StagingGen["scripts/preview/staging-config.ts"]
    
    subgraph "Multi-Tier Deployment Flow"
        StagingGen -->|Tier 1| Gatekeepers["Deploy 16 Gatekeeper Workers"]
        Gatekeepers -->|Output IDs| Tier2["Deploy workshop-backend Worker"]
        Tier2 -->|Output ID| Tier3["Deploy router Worker"]
    end

    Tier3 --> PublicOrigin["Publish workers.dev Preview URL"]
```
*Sources: [.github/workflows/preview.yml:1-133](), [scripts/preview/staging-config.ts:1-110](), [scripts/preview/preview.ts:1-55]()*

---

## 3. Release Manifest & Build Scripts

Multi-worker releases are coordinated via scripts in `scripts/release/` and manifest libraries [scripts/release/manifest-lib.ts:1-18]().

### Manifest Library (`manifest-lib.ts`)
`scripts/release/manifest-lib.ts` parses each package's `wrangler.jsonc` and emits binding *templates* for the deployment service [scripts/release/manifest-lib.ts:1-16](). It exports types and helpers:
- **`ManifestVersion`**: Version `1` guards the closed placeholder list (`$ACCOUNT_ID`, `$KV_<BINDING>_ID`, `$R2_<BINDING>_NAME`, `$WORKER_NAME(<pkg>)`, `$SECRET(<name>)`, `$PUBLIC_BASE_URL`) [scripts/release/manifest-lib.ts:15-25]().
- **`WranglerConfig`**: Defines the strict schema subset parsed from worker manifests, rejecting unrecognized top-level keys via `HANDLED_CONFIG_KEYS` [scripts/release/manifest-lib.ts:94-145]().
- **Golden Testing**: Release manifests are verified against golden files (`UPDATE_GOLDEN=1 node --test scripts/release/manifest-lib.test.ts`) to guarantee structural stability [REVIEW.md:105-106]().

```mermaid
graph TD
    WranglerJSON["pkg/wrangler.jsonc"] --> ManifestLib["scripts/release/manifest-lib.ts"]
    ManifestLib --> ParseConfig["WranglerConfig Schema Parser"]
    ParseConfig --> EmitTemplates["Emit Binding Templates ($ACCOUNT_ID, $SECRET, etc.)"]
    EmitTemplates --> GoldenCheck["manifest-lib.test.ts (Golden File Comparison)"]
```
*Sources: [scripts/release/manifest-lib.ts:1-150](), [REVIEW.md:100-110]()*

---

## 4. `vp` Build System & Task Tooling

The repository uses Vite+ (`vp`) as its task runner and build coordinator [AGENTS.md:86]().

### Environment Variable Passthrough Guard (`env-passthrough.test.ts`)
To prevent cached tasks from silently consuming ambient environment variables or producing stale cache hits, `scripts/env-passthrough.test.ts` scans source files for `process.env`, `import.meta.env`, and `loadEnv()` reads [scripts/env-passthrough.test.ts:1-116](). Every discovered variable must be explicitly classified:
- **`forwarded`**: Matched by an `env` pattern on the task [scripts/env-passthrough.test.ts:21-22]().
- **`uncached`**: Read by a `cache: false` task running with full ambient environment [scripts/env-passthrough.test.ts:23-25]().
- **`watch`**, **`injected`**, or **`external`** [scripts/env-passthrough.test.ts:26-35]().

### Scratch Exclusions & Caching Rules
- Test tasks configured via `scripts/vitest-task-vite-config.ts` automatically exclude tool-managed scratch paths (`node_modules/.vite/**`, `.wrangler/tmp/**`) from task inputs and outputs [scripts/vitest-task-vite-config.ts:47-88]().
- A task that reads a path it also writes never caches; workspace exclusions must be properly defined so gatekeepers do not invalidate each other [REVIEW.md:94-97]().

```mermaid
graph TD
    SourceFiles["Source Files (.ts, .tsx)"] --> ScanEnv["scripts/env-passthrough.test.ts"]
    ScanEnv --> MatchPatterns["Detect process.env reads"]
    MatchPatterns --> CheckRegistry{Is Variable Accounted For?}
    
    CheckRegistry -->|Forwarded| TaskEnv["Declared in task `env` array"]
    CheckRegistry -->|Uncached| TaskNoCache["Task marked `cache: false`"]
    CheckRegistry -->|Valid| Pass["Passes Guard Assertion"]
    CheckRegistry -->|Missing| Fail["Test Fails: Undeclared Build-Time Env Read"]
```
*Sources: [scripts/env-passthrough.test.ts:1-100](), [scripts/vitest-task-vite-config.ts:40-90](), [REVIEW.md:86-110]()*

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/gatekeeper-email/README.md](packages/gatekeeper-email/README.md)
- [packages/gatekeeper-email/src/email.ts](packages/gatekeeper-email/src/email.ts)
- [packages/gatekeeper-email/wrangler.jsonc](packages/gatekeeper-email/wrangler.jsonc)
- [packages/gatekeeper-github/src/github.ts](packages/gatekeeper-github/src/github.ts)
- [packages/gatekeeper-github/wrangler.jsonc](packages/gatekeeper-github/wrangler.jsonc)
- [packages/gatekeeper-google/cloudflare.config.ts](packages/gatekeeper-google/cloudflare.config.ts)
- [packages/gatekeeper-google/src/google.ts](packages/gatekeeper-google/src/google.ts)
- [packages/gatekeeper-google/wrangler.jsonc](packages/gatekeeper-google/wrangler.jsonc)
- [packages/workshop-backend/src/agent.ts](packages/workshop-backend/src/agent.ts)
- [packages/workshop-backend/src/analytics.ts](packages/workshop-backend/src/analytics.ts)
- [packages/workshop-backend/src/overseer.ts](packages/workshop-backend/src/overseer.ts)
- [packages/workshop-backend/src/server.ts](packages/workshop-backend/src/server.ts)
- [packages/workshop-backend/src/user.ts](packages/workshop-backend/src/user.ts)
- [packages/workshop-backend/wrangler.jsonc](packages/workshop-backend/wrangler.jsonc)
- [packages/workshop-frontend/src/ChatInterface.tsx](packages/workshop-frontend/src/ChatInterface.tsx)
- [packages/workshop-frontend/src/Connections.tsx](packages/workshop-frontend/src/Connections.tsx)
- [packages/workshop-frontend/src/GadgetEditor.tsx](packages/workshop-frontend/src/GadgetEditor.tsx)
- [packages/workshop-shared/src/api.ts](packages/workshop-shared/src/api.ts)
- [packages/workshop-shared/src/gatekeeper.ts](packages/workshop-shared/src/gatekeeper.ts)
- [scripts/release/testdata/golden-manifest.json](scripts/release/testdata/golden-manifest.json)
- [wrangler.jsonc](wrangler.jsonc)

</details>



This page defines codebase-specific terminology, domain concepts, and abbreviations used throughout Cloudflare OS. It serves as a technical reference for onboarding engineers to map abstract concepts to specific implementation details in the code.

## Core System Concepts

### Workshop
The top-level application environment. It is a "fat client" SPA that manages the lifecycle of Gadgets, Agents, and Gatekeepers. It communicates with the backend via a stateful RPC-over-WebSocket connection [packages/workshop-shared/src/api.ts:1-24]().

### Gadget
A "Gadget" is a private, sandboxed application instance [README.md:54-57](). Technically, it is a **Workpiece** of type "gadget".
- **Frontend:** Runs in a null-origin `<iframe>` and communicates via `postMessage` RPC [packages/workshop-shared/src/api.ts:21-24]().
- **Backend:** Managed by the `OverseerDurableObject` [packages/workshop-backend/src/overseer.ts:9-24]().

### Workpiece
The generic internal term for any addressable entity managed by a workspace's Overseer. This includes Gadgets and Gatekeeper sessions [packages/workshop-backend/src/overseer.ts:3-3]().
- **WorkpieceId:** A unique identifier for a gadget or gatekeeper instance [packages/workshop-shared/src/api.ts:3-3]().

### Blueprint
A template for a Gadget. Unlike a simple document template, a Blueprint includes the application code, metadata, and required bindings [README.md:89-91]().
- **Archive:** Stored as `.gadget` files containing code and `BlueprintMetadata` [packages/workshop-shared/src/api.ts:3-3]().

### Gatekeeper
A capability-based security framework that moderates access to external services (e.g., Google, GitHub) [README.md:64-72]().
- **Vendor:** The service provider (e.g., `GatekeeperVendor` for Google) [packages/workshop-shared/src/gatekeeper.ts:38-71]().
- **User:** A specific account connection [packages/workshop-shared/src/gatekeeper.ts:1-161]().
- **Session:** A specific resource grant (e.g., access to one Google Doc) [packages/workshop-shared/src/gatekeeper.ts:1-17]().

Sources: [packages/workshop-shared/src/api.ts:1-24](), [packages/workshop-shared/src/gatekeeper.ts:1-161](), [README.md:54-91](), [packages/workshop-backend/src/overseer.ts:3-24]()

---

## Domain Specific Language (DSL)

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Overseer** | The Durable Object that owns a workspace's state, Yjs doc, and workpiece registry. | [packages/workshop-backend/src/overseer.ts:9-24]() |
| **Binding** | A named connection between a Gadget and a Workpiece (another Gadget or a Gatekeeper). | [packages/workshop-backend/src/agent.ts:1-92]() |
| **Capsule** | An instantiated resource or tool available to the AI agent. | [packages/workshop-backend/src/overseer.ts:3-3]() |
| **Compaction** | The process of summarizing old chat history to stay within LLM context limits. | [packages/workshop-backend/src/agent.ts:22-48]() |
| **Human-in-the-Loop** | The pattern where sensitive actions are queued for user approval. | [README.md:73-75]() |
| **Simulation** | Gatekeeper behavior where it "fakes" success of a pending action to let the agent continue. | [README.md:77-79]() |

Sources: [packages/workshop-backend/src/overseer.ts:3-24](), [packages/workshop-backend/src/agent.ts:1-92](), [README.md:73-79]()

---

## Technical Architecture Diagrams

### Workspace Lifecycle Mapping
This diagram bridges the conceptual "User Workspace" to the specific classes and interfaces that implement it.

"Workspace Lifecycle Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A[""My Workspace""]
        B[""The AI Agent""]
        C[""A Google Doc Connection""]
    end

    subgraph "CodeEntitySpace"
        A1["OverseerDurableObject"]
        B1["runAgent"]
        C1["GatekeeperSession"]
        D1["WorkpieceId"]
    end

    A -->|"Managed by"| A1
    B -->|"Executed via"| B1
    C -->|"Represented as"| C1
    A1 -->|"Tracks entities by"| D1
    C1 -->|"Is a type of"| D1
```
Sources: [packages/workshop-backend/src/overseer.ts:9-24](), [packages/workshop-backend/src/agent.ts:1-23](), [packages/workshop-shared/src/gatekeeper.ts:1-17]()

### Sandboxing and RPC Flow
This diagram shows how jargon like "RPC", "Stub", and "Sandbox" manifests in the code, bridging natural descriptions to entity names.

"Sandboxing and RPC Flow"
```mermaid
sequenceDiagram
    participant GUI as "Gadget UI (Iframe)"
    participant FW as "Frontend (AppShell)"
    participant BK as "Backend (OverseerDurableObject)"
    participant GK as "Gatekeeper Worker"

    Note over GUI, GK: Communication via Cap'n Web RPC

    GUI->>FW: postMessage(RpcRequest)
    Note right of GUI: [packages/workshop-shared/src/api.ts:21-24]
    FW->>BK: WebSocket RPC Call
    Note right of FW: [packages/workshop-shared/src/api.ts:14-19]
    BK->>GK: Service Binding RPC
    Note right of BK: [packages/workshop-shared/src/gatekeeper.ts:14-17]
    GK-->>BK: RpcStub<Gatekeeper>
    BK-->>FW: RpcStub<GadgetClient>
    FW-->>GUI: Proxy Stub
```
Sources: [packages/workshop-shared/src/api.ts:1-24](), [packages/workshop-shared/src/gatekeeper.ts:1-17](), [packages/workshop-backend/src/overseer.ts:9-24]()

---

## Jargon & Abbreviations

### Cap'n Web
The specific RPC protocol used in the project, built on top of Cloudflare Workers RPC. It allows passing "Stubs" (proxies) across the network [packages/workshop-shared/src/api.ts:14-16]().

### DO
**Durable Object.** The primary stateful primitive used for the `OverseerDurableObject` and `UserDurableObject` [packages/workshop-backend/wrangler.jsonc:54-61]().

### KV / R2
Cloudflare Storage primitives used for:
- **KV:** Blueprints and Avatars [packages/workshop-backend/wrangler.jsonc:29-38]().
- **R2:** Blueprint content archives [packages/workshop-backend/wrangler.jsonc:39-44]().

### MCP
**Model Context Protocol.** A standard used by Gatekeepers to expose tools and resources to LLMs.

### Yjs
The CRDT (Conflict-free Replicated Data Type) library used for real-time collaborative editing of Gadget code within the Overseer [packages/workshop-backend/src/overseer.ts:3-24]().

### SPA
**Single Page Application.** Refers to the React-based frontend in `packages/workshop-frontend` [packages/workshop-shared/src/api.ts:3-12]().

Sources: [packages/workshop-shared/src/api.ts:3-16](), [packages/workshop-backend/wrangler.jsonc:29-61](), [packages/workshop-backend/src/overseer.ts:3-24]()