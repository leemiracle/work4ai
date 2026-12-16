# Page: TrueForge Overview

# TrueForge Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/fern/openapi/openapi.json](.github/fern/openapi/openapi.json)
- [README.md](README.md)
- [docs/assets/architecture-dark.svg](docs/assets/architecture-dark.svg)
- [docs/assets/architecture-light.svg](docs/assets/architecture-light.svg)
- [docs/authentication/overview.mdx](docs/authentication/overview.mdx)
- [docs/chat-ui.mdx](docs/chat-ui.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/introduction.mdx](docs/introduction.mdx)
- [docs/key-features/code-mode.mdx](docs/key-features/code-mode.mdx)
- [docs/openapi.json](docs/openapi.json)
- [docs/quickstart.mdx](docs/quickstart.mdx)
- [packages/trueforge-sdk/reference.md](packages/trueforge-sdk/reference.md)

</details>



TrueForge is an open-source agent harness designed to bridge the gap between Large Language Models (LLMs) and production-ready autonomous agents [README.md:1-10](). It provides the runtime layer necessary to manage the agent execution loop, including model orchestration, tool routing, session persistence, and human-in-the-loop approvals [README.md:32-35]().

TrueForge is distributed as a set of npm packages and container images, offering three primary interfaces:
1. **Chat UI**: A bundled web application for interacting with and managing agents [introduction.mdx:69-76]().
2. **HTTP API**: A Hono-based REST API for programmatic control [introduction.mdx:60-67]().
3. **TypeScript SDK**: The `@truefoundry/trueforge-sdk` package for integrating agents into external applications [README.md:23-26]().

Sources: [README.md:1-35](), [introduction.mdx:60-76]()

### System Architecture

TrueForge follows a client-server architecture where the server orchestrates external "Bring Your Own" (BYO) resources like Model Providers (`ILLM`), MCP Servers (`RemoteMCP`), and Sandboxes (`DaytonaProvider`).

Title: TrueForge Component Architecture (Natural Language to Code Entity Space)
```mermaid
graph TD
    subgraph "Client Space"
        UI["@truefoundry/trueforge-ui"]
        SDK["@truefoundry/trueforge-sdk"]
    end

    subgraph "Server Space (@truefoundry/trueforge)"
        API["Hono API Routes"]
        Orchestrator["AgentThreadOrchestrator"]
        Loop["Agent Execution Loop"]
    end

    subgraph "Resource Space (BYO)"
        Models["Model Providers ILLM / VercelAILLM"]
        MCP["MCP Servers RemoteMCP / LocalToolMCP"]
        Sandbox["Sandbox Providers DaytonaProvider"]
    end

    UI -- "SSE / REST" --> API
    SDK -- "SSE / REST" --> API
    API --> Orchestrator
    Orchestrator --> Loop
    Loop --> Models
    Loop --> MCP
    Loop --> Sandbox
```
Sources: [introduction.mdx:28-41](), [README.md:65-73](), [docs/assets/architecture-light.svg:1-72]()

### Deployment Modes

TrueForge supports two primary deployment topologies depending on the use case [README.md:75-79]():

| Mode | Best For | Storage | Infrastructure | Entrypoint |
| :--- | :--- | :--- | :--- | :--- |
| **Local** | Personal use, rapid prototyping | SQLite | None | `npx @truefoundry/trueforge` |
| **Hosted** | Team collaboration, production | Postgres | Postgres + Redis | Docker / Helm |

* **Local Mode**: Runs as a single process. Data is persisted in a local SQLite file [quickstart.mdx:12-19]().
* **Hosted Mode**: Designed for horizontal scalability. Redis is used for cross-replica peering to handle turn cancellations and stream handoffs across multiple server instances [docs/quickstart.mdx:29-46]().

For step-by-step instructions on running TrueForge locally or in hosted mode, see [Getting Started & Quickstart](#1.1).

Sources: [README.md:75-80](), [quickstart.mdx:7-46](), [introduction.mdx:77-88]()

### Key Concepts & Capabilities

TrueForge implements several advanced patterns for agentic workflows:

* **Sandbox-as-a-Tool**: Unlike harnesses that run the agent inside a container, TrueForge treats the sandbox as a tool. A sandbox (e.g., via `DaytonaProvider`) is only provisioned when the agent actually needs to execute code [introduction.mdx:54-58]().
* **MCP Integration**: TrueForge acts as a Model Context Protocol (MCP) host, allowing agents to connect to standardized tool servers for web searching, database access, or filesystem operations [README.md:44-44]().
* **Human Checkpoints**: The runtime supports `ask-user-questions` and explicit tool approval gates, pausing the execution loop until a user provides input via the UI or SDK [README.md:47-47]().
* **Context Engineering**: Built-in support for context compaction, sub-agents for task delegation, and large-result offloading to keep LLM context windows efficient [README.md:48-48]().

Sources: [README.md:38-52](), [introduction.mdx:7-16](), [introduction.mdx:43-58]()

### Monorepo Structure & Packages

TrueForge is managed as a pnpm workspace containing four published packages (`trueforge-core`, `trueforge`, `trueforge-sdk`, `trueforge-ui`), a private frontend app, and various supporting services [README.md:23-27]().

For a complete breakdown of the pnpm workspace layout, dependency graph, and build pipeline, see [Monorepo Structure & Package Dependency Graph](#1.2).

Sources: [README.md:23-27]()

### Detailed Architecture: Turn Execution Flow

This diagram maps the natural language runtime steps to specific classes and interfaces in the codebase.

Title: Turn Execution Sequence
```mermaid
sequenceDiagram
    participant U as "User / SDK"
    participant R as "Hono API Routes (packages/trueforge)"
    participant O as "AgentThreadOrchestrator"
    participant L as "Agent Execution Loop (trueforge-core)"
    participant S as "ISessionStore (SQLite/Postgres)"

    U->>R: "POST /v1/turns"
    R->>S: "Load SessionState"
    R->>O: "startTurn(turnRequest)"
    O->>L: "runIteration()"
    L->>L: "Assemble Context"
    L->>L: "Call LLM (ILLM Interface)"
    L->>L: "Handle Tool Calls (RemoteMCP)"
    L->>S: "Persist Events"
    L-->>U: "Stream SSE Events"
    L->>O: "Turn Complete"
```
Sources: [introduction.mdx:43-51](), [README.md:32-35]()

---

# Page: Getting Started & Quickstart

# Getting Started & Quickstart

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/authentication/overview.mdx](docs/authentication/overview.mdx)
- [docs/chat-ui.mdx](docs/chat-ui.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/images/quickstart-agents-library.png](docs/images/quickstart-agents-library.png)
- [docs/images/quickstart-chat-result.png](docs/images/quickstart-chat-result.png)
- [docs/images/quickstart-compose-capabilities.png](docs/images/quickstart-compose-capabilities.png)
- [docs/images/quickstart-compose-connectors.png](docs/images/quickstart-compose-connectors.png)
- [docs/images/quickstart-compose-skills.png](docs/images/quickstart-compose-skills.png)
- [docs/images/quickstart-connectors.png](docs/images/quickstart-connectors.png)
- [docs/images/quickstart-model-configure.png](docs/images/quickstart-model-configure.png)
- [docs/images/quickstart-models.png](docs/images/quickstart-models.png)
- [docs/images/quickstart-sandbox-configure.png](docs/images/quickstart-sandbox-configure.png)
- [docs/images/quickstart-sandbox-connected.png](docs/images/quickstart-sandbox-connected.png)
- [docs/introduction.mdx](docs/introduction.mdx)
- [docs/key-features/code-mode.mdx](docs/key-features/code-mode.mdx)
- [docs/quickstart.mdx](docs/quickstart.mdx)
- [packages/trueforge/.env.example](packages/trueforge/.env.example)
- [packages/trueforge/src/config.ts](packages/trueforge/src/config.ts)
- [packages/trueforge/src/controller-main.ts](packages/trueforge/src/controller-main.ts)
- [packages/trueforge/src/controller.ts](packages/trueforge/src/controller.ts)
- [packages/trueforge/src/controller/scheduleDispatch.ts](packages/trueforge/src/controller/scheduleDispatch.ts)
- [packages/trueforge/tests/unit/controller/scheduleDispatch.test.ts](packages/trueforge/tests/unit/controller/scheduleDispatch.test.ts)

</details>



This page provides a technical guide for setting up TrueForge in its two primary deployment modes: **Local (Standalone)** for personal development and **Hosted** for team-based, multi-replica production environments [README.md:75-80](), [docs/quickstart.mdx:7-10](). It covers environment setup, storage persistence layers, the boot sequence, and configuration references.

## Deployment Modes Overview

TrueForge architecture supports two distinct operating modes governed by the `STANDALONE` environment variable [packages/trueforge/src/config.ts:9-13]().

| Feature | Local (Standalone) | Hosted (Distributed) |
| :--- | :--- | :--- |
| **Best For** | Personal use, local development | Teams, production, multi-replica |
| **Storage** | SQLite | Postgres |
| **Peering** | Disabled (Single process) | Redis (Cross-replica coordination) |
| **Auth** | No login (Shared local admin) | OIDC (Admin vs User roles) |
| **Run Command** | `npx @truefoundry/trueforge` | Docker Compose / Helm / Railway |

Sources: [README.md:75-80](), [docs/quickstart.mdx:7-10](), [packages/trueforge/src/config.ts:9-13]()

---

## Local Mode (Standalone)

Local mode is designed for zero-infrastructure execution. It runs as a single Node.js process and persists all application state into a local SQLite file [docs/quickstart.mdx:12-19]().

### Environment Setup
1. **Node.js**: Requires version `22.14` or newer [README.md:18]().
2. **Execution**:
   ```bash
   npx @truefoundry/trueforge@latest
   ```
3. **Data Location**: SQLite data defaults to the OS-standard data directory resolved via `env-paths` (e.g., `~/Library/Application Support/trueforge/db/db.sqlite` on macOS) [packages/trueforge/src/config.ts:33-34](). This location can be explicitly configured using the `SQLITE_PATH` environment variable [packages/trueforge/.env.example:87-92]().

### Standalone Boot Data Flow

```mermaid
graph TD
  subgraph "StandaloneRuntimeSpace"
    TF_MAIN["main.ts"] -- "STANDALONE=true" --> CSP["createStandalonePersistence()"]
    CSP --> SQLITE_DB[("SqliteDatabase")]
    CSP --> STORES["SQLite Implementation Classes"]
    
    subgraph "SQLite Implementation Classes"
      SSS["SqliteSessionStore"]
      SAS["SqliteAgentStore"]
      SMS["SqliteModelProviderStore"]
      SKS["SqliteSkillStore"]
      SSCH["SqliteScheduleStore"]
    end
  end

  TF_MAIN -- "mounts" --> HONO["createServerApp()"]
  HONO --> UI["mountFrontend()"]
  HONO --> API["HTTP API Routes"]
```

Sources: [packages/trueforge/src/config.ts:33-34](), [docs/quickstart.mdx:12-28](), [packages/trueforge/.env.example:87-92]()

---

## Hosted Mode (Postgres + Redis)

Hosted mode is intended for shared team deployments and multi-replica environments. It utilizes PostgreSQL for durable transactional storage and Redis for active cross-replica peering (e.g., handling cross-replica turn cancellations and Server-Sent Events stream handoffs) [docs/quickstart.mdx:29-46]().

### Docker Compose Setup
For a local containerized production stack, use the provided compose configuration:
```bash
git clone https://github.com/truefoundry/trueforge && cd trueforge
cp packages/trueforge/.env.example packages/trueforge/.env
docker compose up --build
```
This boots the server on port `8791`, PostgreSQL on port `5433`, and Redis on port `6380` [docs/quickstart.mdx:32-44]().

### Distributed Topology Data Flow

```mermaid
graph LR
  subgraph "ClientInterfaceSpace"
    SDK["TrueForgeSDK"]
    UI["TrueForgeUI"]
  end

  subgraph "ServerReplicaSpace"
    R1["ReplicaA:main.ts"]
    R2["ReplicaB:main.ts"]
  end

  subgraph "SharedInfrastructureSpace"
    PG[("PostgresDatabase")]
    RD{{"RedisClientType"}}
  end

  SDK & UI --> R1 & R2
  R1 & R2 --> PG
  R1 -- "RequestReplyRouter" --> RD
  RD -- "ActiveTurnRegistry" --> R2
```

Sources: [docs/quickstart.mdx:29-46](), [packages/trueforge/.env.example:94-107]()

---

## First Session & CLI Entrypoint

The primary server entrypoint for execution is located at `dist/main.js` (compiled from `packages/trueforge/src/main.ts`). Upon initialization, the server executes the following sequence:

1. **Configuration Validation**: Loads environment variables into a validated configuration object using `config.ts` [packages/trueforge/src/config.ts:1-7]().
2. **Database Migration**: Automatically executes Kysely database migrations for either SQLite or Postgres storage adapters.
3. **Catalog Initialization**: Populates initial resource configurations for models, MCP servers, skills, and sandboxes from default YAML catalogs.
4. **HTTP Server Boot**: Starts the Hono server listening on the designated `PORT` [packages/trueforge/src/config.ts:21]().

### Configuration Reference
Key environment variables parsed by `config.ts`:

| Variable | Default | Description |
| :--- | :--- | :--- |
| `PORT` | `8790` | HTTP port for the API server and bundled UI [packages/trueforge/src/config.ts:21](). |
| `STANDALONE` | `true` | Selects between standalone SQLite storage and hosted Postgres+Redis [packages/trueforge/src/config.ts:9-13](). |
| `PUBLIC_BASE_URL` | `undefined` | Public origin required for MCP OAuth and OIDC callbacks in hosted setups [packages/trueforge/.env.example:121-125](). |
| `SQLITE_PATH` | OS Dependent | File system path for the SQLite database when running in standalone mode [packages/trueforge/.env.example:87-92](). |
| `REDIS_URL` | `redis://localhost:6379` | Connection URI for Redis replica peering [packages/trueforge/.env.example:94-97](). |

Sources: [packages/trueforge/src/config.ts:1-46](), [packages/trueforge/.env.example:1-127](), [docs/quickstart.mdx:40-45]()

---

# Page: Monorepo Structure & Package Dependency Graph

# Monorepo Structure & Package Dependency Graph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [RELEASING.md](RELEASING.md)
- [package.json](package.json)
- [packages/frontend/index.html](packages/frontend/index.html)
- [packages/frontend/package.json](packages/frontend/package.json)
- [packages/frontend/src/App.tsx](packages/frontend/src/App.tsx)
- [packages/frontend/src/index.css](packages/frontend/src/index.css)
- [packages/trueforge-core/CHANGELOG.md](packages/trueforge-core/CHANGELOG.md)
- [packages/trueforge-core/package.json](packages/trueforge-core/package.json)
- [packages/trueforge-sdk/CHANGELOG.md](packages/trueforge-sdk/CHANGELOG.md)
- [packages/trueforge-sdk/package.json](packages/trueforge-sdk/package.json)
- [packages/trueforge-sdk/src/BaseClient.ts](packages/trueforge-sdk/src/BaseClient.ts)
- [packages/trueforge-sdk/src/version.ts](packages/trueforge-sdk/src/version.ts)
- [packages/trueforge-ui/CHANGELOG.md](packages/trueforge-ui/CHANGELOG.md)
- [packages/trueforge-ui/package.json](packages/trueforge-ui/package.json)
- [packages/trueforge-ui/src/plugins/trueforge-agent-server-adapter/agentSessionsServer.ts](packages/trueforge-ui/src/plugins/trueforge-agent-server-adapter/agentSessionsServer.ts)
- [packages/trueforge-ui/test/plugins/trueforge-agent-server-adapter/agentSessionsServer.test.ts](packages/trueforge-ui/test/plugins/trueforge-agent-server-adapter/agentSessionsServer.test.ts)
- [packages/trueforge/CHANGELOG.md](packages/trueforge/CHANGELOG.md)
- [packages/trueforge/package.json](packages/trueforge/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/check-migration-order.sh](scripts/check-migration-order.sh)

</details>



This page documents the TrueForge monorepo architecture, managed via `pnpm` workspaces. It outlines the distribution of responsibilities across the core runtime library, the server implementation, the generated client SDK, the UI package, and the private frontend application [RELEASING.md:34-45]().

## Purpose and Scope

The scope of this page covers the structural organization of the `trueforge` repository, detailing how packages are declared in the workspace, their dependency hierarchy, the sequential build pipeline, the OpenAPI-to-SDK generation workflow, and the shared technical standards enforced across all packages [package.json:1-56](), [RELEASING.md:34-45]().

Sources:
- [package.json:1-56]()
- [RELEASING.md:34-45]()

---

## Workspace Layout

TrueForge is organized as a pnpm workspace containing four published public packages and one private frontend web application [package.json:2-4](), [RELEASING.md:34-45]().

| Package | Directory | Role | Published |
| :--- | :--- | :--- | :--- |
| `@truefoundry/trueforge-core` | `packages/trueforge-core` | Core agent runtime, LLM adapters, session management, and tool execution. | Yes [RELEASING.md:38-38]() |
| `@truefoundry/trueforge` | `packages/trueforge` | Hono server, CLI entrypoint (`dist/cli.js`), database persistence layer, and scheduler controller. | Yes [RELEASING.md:39-39]() |
| `@truefoundry/trueforge-sdk` | `packages/trueforge-sdk` | Autogenerated TypeScript client via Fern, providing typed access to all API routes. | Yes [RELEASING.md:40-40]() |
| `@truefoundry/trueforge-ui` | `packages/trueforge-ui` | React component library (atoms + containers) built on `assistant-ui` with themed slots. | Yes [RELEASING.md:41-41]() |
| `frontend` | `packages/frontend` | The hosted web application shell (`App.tsx`), bundled directly into the server package. | No [packages/frontend/package.json:4-7](), [RELEASING.md:43-43]() |

Sources:
- [package.json:2-4]()
- [packages/frontend/package.json:4-7]()
- [RELEASING.md:34-45]()

---

## Package Dependency Graph & Code Entity Mapping

The workspace packages follow a strict hierarchical dependency structure to enforce clean separation of concerns. `@truefoundry/trueforge-core` sits at the base providing execution logic, while `@truefoundry/trueforge` provides network and storage infrastructure.

### Package Interaction & Code Entity Diagram
This diagram bridges natural language workspace concepts to specific code entities, entrypoints, and file modules across the repository.

```mermaid
graph TD
  subgraph "UI Layer"
    FE["frontend (packages/frontend/src/App.tsx)"]
    UI["@truefoundry/trueforge-ui (packages/trueforge-ui/src/containers/TrueForgeUI.tsx)"]
  end

  subgraph "Client Layer"
    SDK["@truefoundry/trueforge-sdk (packages/trueforge-sdk/src/BaseClient.ts)"]
  end

  subgraph "Server Layer"
    SRV["@truefoundry/trueforge (packages/trueforge/src/main.ts)"]
  end

  subgraph "Core Logic"
    CORE["@truefoundry/trueforge-core (packages/trueforge-core/src/index.ts)"]
  end

  FE --> UI
  FE --> SDK
  UI --> SDK
  SRV --> CORE
  SDK -.-> SRV
  UI -.-> SRV
  
  style FE stroke-dasharray: 5 5
```

Sources:
- [packages/frontend/package.json:25-37]()
- [packages/trueforge-ui/package.json:92-113]()
- [packages/trueforge/package.json:62-85]()

---

## Build Pipeline & Scripts

The monorepo coordinates its build sequence via root `package.json` scripts [package.json:8-56](). Because `@truefoundry/trueforge-sdk` is generated from the OpenAPI spec produced by `@truefoundry/trueforge`, and `@truefoundry/trueforge` bundles `frontend` assets [packages/trueforge/package.json:31-36](), dependency order is strictly enforced.

### Build Sequence
1. **`trueforge-core`**: Compiles runtime libraries, validates type definitions, and generates sandbox scripts via `pnpm --filter @truefoundry/trueforge-core build` [package.json:9-9]().
2. **`trueforge-sdk`**: Regenerated via Fern when API routes or schemas change [package.json:31-32]().
3. **`trueforge-ui`**: Builds React components, depending on the SDK for type signatures [package.json:9-9](), [packages/trueforge-ui/package.json:60-61]().
4. **`frontend`**: Compiles the Vite-based SPA consuming `trueforge-ui` and the SDK [package.json:9-9](), [packages/frontend/package.json:18-18]().
5. **`trueforge`**: Executes server compilation, copies frontend assets via `build:frontend-assets` (`scripts/copy-frontend.mjs`), and marks `dist/cli.js` as executable [package.json:9-9](), [packages/trueforge/package.json:31-36]().

### Development Modes
- **Standalone Mode**: Runs the server with a local SQLite database and in-process frontend assets using `STANDALONE=true` [package.json:36-38]().
- **Hosted Mode**: Runs with external Postgres and Redis, orchestrated via `docker-compose.dev.yml` [package.json:18-21]().

Sources:
- [package.json:8-56]()
- [packages/trueforge/package.json:30-61]()
- [packages/frontend/package.json:12-24]()
- [packages/trueforge-ui/package.json:59-67]()

---

## SDK Generation Pipeline

The `trueforge-sdk` relies on an OpenAPI-first generation workflow. Changes to Hono routes or Zod schemas in `trueforge` require regenerating the client code.

### SDK Generation Sequence & Code Mapping

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Server as "@truefoundry/trueforge (src/main.ts)"
    participant Fern as "Fern Generator (scripts/generate-sdk.sh)"
    participant SDK as "@truefoundry/trueforge-sdk (src/BaseClient.ts)"

    Dev->>Server: Update Hono Routes / Zod Schemas
    Dev->>Server: Run "pnpm openapi:write"
    Server-->>Fern: docs/openapi.json
    Fern->>SDK: Generate TS Client
    SDK-->>Dev: Updated SDK Exports
```

Sources:
- [package.json:27-32]()
- [packages/trueforge/package.json:47-47]()
- [packages/trueforge-sdk/package.json:6-14]()

---

## Technical Standards

To maintain consistency across packages, several workspace rules are enforced:
- **Discriminated Unions**: Zod schemas must use `z.discriminatedUnion` on literal discriminator fields to guarantee SDK type safety.
- **Snake Case**: All wire formats (OpenAPI JSON specs) and database schemas must use `snake_case`.
- **Error Preservation**: Wrapped errors must retain the original failure context via the `cause` property.
- **Type Safety**: Type escapes (`as T` or non-null assertions `!`) are forbidden in core runtime paths.
- **Single Ownership**: Each schema and type definition has a single canonical source of truth within its package.

Sources:
- [package.json:1-56]()
- [packages/trueforge/package.json:1-99]()
- [packages/trueforge-core/package.json:1-100]()

---

# Page: Core Agent Runtime (`trueforge-core`)

# Core Agent Runtime (`trueforge-core`)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/trueforge-core/src/agent-session/ITurnResourceResolver.ts](packages/trueforge-core/src/agent-session/ITurnResourceResolver.ts)
- [packages/trueforge-core/src/agent-session/SessionHandle.ts](packages/trueforge-core/src/agent-session/SessionHandle.ts)
- [packages/trueforge-core/src/agent-session/TurnResourceResolver.ts](packages/trueforge-core/src/agent-session/TurnResourceResolver.ts)
- [packages/trueforge-core/src/core/index.ts](packages/trueforge-core/src/core/index.ts)
- [packages/trueforge-core/src/core/redisKeys.ts](packages/trueforge-core/src/core/redisKeys.ts)
- [packages/trueforge-core/src/core/runtime/AgentThread.ts](packages/trueforge-core/src/core/runtime/AgentThread.ts)
- [packages/trueforge-core/src/request-reply/executor.ts](packages/trueforge-core/src/request-reply/executor.ts)
- [packages/trueforge-core/src/request-reply/utils.ts](packages/trueforge-core/src/request-reply/utils.ts)
- [packages/trueforge-core/tests/agent-session/capabilityState.test.ts](packages/trueforge-core/tests/agent-session/capabilityState.test.ts)
- [packages/trueforge-core/tests/agent-session/resolveAgentSpec.test.ts](packages/trueforge-core/tests/agent-session/resolveAgentSpec.test.ts)
- [packages/trueforge-core/tests/agent-session/sessions.test.ts](packages/trueforge-core/tests/agent-session/sessions.test.ts)
- [packages/trueforge-core/tests/agent-session/turnStream.test.ts](packages/trueforge-core/tests/agent-session/turnStream.test.ts)
- [packages/trueforge-core/tests/core/redisKeys.test.ts](packages/trueforge-core/tests/core/redisKeys.test.ts)

</details>



The purpose of this page is to provide a high-level overview of `packages/trueforge-core`, the core execution library that implements the agent loop, session management, Model Context Protocol (MCP) integration, secure code execution sandboxes, and LLM provider abstractions. For detailed technical specifications, refer to the child pages linked below.

Sources: `[packages/trueforge-core/package.json:1-139]()`, `[packages/trueforge-core/src/core/runtime/AgentThread.ts:1-50]()`

## System Architecture Overview

The runtime operates as a state machine where `AgentThread` instances process turns by iterating through LLM calls and tool executions until a terminal state (completion, user input required, or error) is reached `[packages/trueforge-core/src/core/runtime/AgentThread.ts:102-113]()`.

### Natural Language to Code Entity Data Flow
This diagram illustrates how a user's natural language input is transformed into structured tool calls and code execution within the runtime, bridging natural language space to code entity space.

```mermaid
graph TD
  User["UserInput"] -->|"[UserInputMessage.ts]"| AT["AgentThread"]
  AT -->|"[AgentThread.ts]"| LLM["ILLM"]
  LLM -->|AssistantMessage| TC["executeToolCalls"]
  TC -->|"[executeToolCalls.ts]"| MCP["RemoteMCP"]
  MCP -->|"[RemoteMCP.ts]"| Sandbox["Sandbox"]
  Sandbox -->|ExecutionResult| AT

  subgraph "Code Entity Space"
    AT["AgentThread"]
    LLM["ILLM"]
    TC["executeToolCalls"]
    MCP["RemoteMCP"]
    Sandbox["Sandbox"]
  end
```
Sources: `[packages/trueforge-core/src/core/runtime/AgentThread.ts:443-467]`, `[packages/trueforge-core/src/core/runtime/UserInputMessage.ts:98-98]`

### Core Components

The runtime is organized into several subsystems that manage the lifecycle of an agent's thought process and its interaction with external tools and code execution environments.

| Component | Responsibility | Primary Code Entrypoint |
| :--- | :--- | :--- |
| **Agent Thread** | The core execution loop for a single conversation branch. | `AgentThread` `[packages/trueforge-core/src/core/runtime/AgentThread.ts:122-136]()` |
| **Orchestrator** | Manages multiple threads (e.g., main thread + sub-agents). | `AgentThreadOrchestrator` `[packages/trueforge-core/src/agent-session/SessionHandle.ts:12-12]()` |
| **Resource Resolver** | Factories for LLMs, MCP servers, and Sandboxes per turn. | `ITurnResourceResolver` `[packages/trueforge-core/src/agent-session/ITurnResourceResolver.ts:20-69]()` |
| **Session Handle** | High-level API for creating and managing turns within a session. | `SessionHandle` `[packages/trueforge-core/src/agent-session/SessionHandle.ts:122-170]()` |

Sources: `[packages/trueforge-core/src/core/runtime/AgentThread.ts:122-136]()`, `[packages/trueforge-core/src/agent-session/ITurnResourceResolver.ts:20-69]()`, `[packages/trueforge-core/src/agent-session/SessionHandle.ts:122-170]()`

### Runtime Execution State Machine
The `AgentThread` transitions through specific states based on the content of the conversation context `[packages/trueforge-core/src/core/runtime/AgentThread.ts:102-113]()`.

```mermaid
stateDiagram-v2
    [*] --> llm_call_required
    llm_call_required --> tool_response_required : "Assistant_issues_Tool_Calls"
    llm_call_required --> user_input_required : "Assistant_asks_question"
    tool_response_required --> llm_call_required : "Tool_results_appended"
    user_input_required --> llm_call_required : "User_responds"
    llm_call_required --> [*] : "Finish_Reason_stop"

    note right of llm_call_required
      deriveAgentThreadState()
    end note
```
Sources: `[packages/trueforge-core/src/core/runtime/AgentThread.ts:102-136]()`

---

## Subsystems and Child Pages

### Agent Execution Loop & Turn Lifecycle (#2.1)
The execution loop is managed by the `AgentThread`. It handles the iteration limit (default 25), context assembly via `InstructionBuilder`, and the transition between LLM generation and tool execution `[packages/trueforge-core/src/core/runtime/AgentThread.ts:100-113]()`. It also manages pause/resume states for human-in-the-loop approvals.
*   **Key Entities:** `AgentThread`, `AgentThreadOrchestrator`, `StepOutcome`.
*   **Details:** For details, see [Agent Execution Loop & Turn Lifecycle](#2.1).
*   Sources: `[packages/trueforge-core/src/core/runtime/AgentThread.ts:100-136]()`

### Session & Turn Storage (#2.2)
Persistence is abstracted behind the `ISessionStore` interface. The runtime supports `InMemorySessionStore` for testing, as well as SQLite and Postgres for production `[packages/trueforge-core/src/agent-session/SessionHandle.ts:126-132]()`. It ensures that every event (LLM chunks, tool logs, state changes) is durably recorded.
*   **Key Entities:** `ISessionStore`, `SessionRecord`, `TurnRecord`.
*   **Details:** For details, see [Session & Turn Storage](#2.2).
*   Sources: `[packages/trueforge-core/src/agent-session/SessionHandle.ts:122-170]()`

### MCP (Model Context Protocol) Integration (#2.3)
TrueForge acts as an MCP Host. It can connect to `RemoteMCP` servers via transport protocols or run `LocalToolMCP` for internal capabilities `[packages/trueforge-core/src/agent-session/TurnResourceResolver.ts:171-180]()`. The `ToolSet` class provides a filtered view of available tools based on agent configuration.
*   **Key Entities:** `RemoteMCP`, `ToolSet`, `convertMCPServersToTools`.
*   **Details:** For details, see [MCP (Model Context Protocol) Integration](#2.3).
*   Sources: `[packages/trueforge-core/src/agent-session/TurnResourceResolver.ts:156-185]()`, `[packages/trueforge-core/src/core/runtime/AgentThread.ts:52-52]()`

### Sandbox Subsystem (#2.4)
The sandbox provides a secure environment for the agent to execute code. It follows a sandbox-as-tool pattern where the agent interacts with the `Sandbox` interface to run commands or manage files `[packages/trueforge-core/src/agent-session/TurnResourceResolver.ts:114-131]()`.
*   **Key Entities:** `Sandbox`, `SandboxProvider`, `DaytonaProvider`.
*   **Details:** For details, see [Sandbox Subsystem](#2.4).
*   Sources: `[packages/trueforge-core/src/agent-session/TurnResourceResolver.ts:22-27]()`, `[packages/trueforge-core/src/agent-session/TurnResourceResolver.ts:114-131]()`

### Context Engineering & Capabilities (#2.5)
Capabilities are modular plugins that extend the agent's logic. Built-in capabilities include context compaction for managing token limits and dynamic sub-agents for spawning specialized workers.
*   **Key Entities:** `AgentCapability`, `PreLLMAgentContextProcessor`, `ContextCompaction`.
*   **Details:** For details, see [Context Engineering & Capabilities](#2.5).
*   Sources: `[packages/trueforge-core/src/agent-session/ITurnResourceResolver.ts:10-14]()`

### LLM Provider Abstraction (#2.6)
The `ILLM` interface provides a provider-agnostic way to call models. While it uses OpenAI-compatible types internally, the runtime maps `AgentSpec` parameters to `ModelParams` during resolution `[packages/trueforge-core/src/agent-session/TurnResourceResolver.ts:61-65]()`.
*   **Key Entities:** `ILLM`, `ModelParams`, `toOpenAIChatMessage`.
*   **Details:** For details, see [LLM Provider Abstraction](#2.6).
*   Sources: `[packages/trueforge-core/src/core/runtime/AgentDefinition.ts:6-15]()`, `[packages/trueforge-core/src/agent-session/TurnResourceResolver.ts:61-65]()`

---

# Page: Agent Execution Loop & Turn Lifecycle

# Agent Execution Loop & Turn Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/trueforge-core/src/agent-session/ITurnResourceResolver.ts](packages/trueforge-core/src/agent-session/ITurnResourceResolver.ts)
- [packages/trueforge-core/src/agent-session/SessionHandle.ts](packages/trueforge-core/src/agent-session/SessionHandle.ts)
- [packages/trueforge-core/src/agent-session/TurnResourceResolver.ts](packages/trueforge-core/src/agent-session/TurnResourceResolver.ts)
- [packages/trueforge-core/src/core/runtime/AgentThread.ts](packages/trueforge-core/src/core/runtime/AgentThread.ts)
- [packages/trueforge-core/tests/agent-session/capabilityState.test.ts](packages/trueforge-core/tests/agent-session/capabilityState.test.ts)
- [packages/trueforge-core/tests/agent-session/resolveAgentSpec.test.ts](packages/trueforge-core/tests/agent-session/resolveAgentSpec.test.ts)
- [packages/trueforge-core/tests/agent-session/sessions.test.ts](packages/trueforge-core/tests/agent-session/sessions.test.ts)
- [packages/trueforge-core/tests/agent-session/turnStream.test.ts](packages/trueforge-core/tests/agent-session/turnStream.test.ts)
- [packages/trueforge-core/tests/orchestration/helpers/helpers.ts](packages/trueforge-core/tests/orchestration/helpers/helpers.ts)
- [packages/trueforge-core/tests/orchestration/orchestration.test.ts](packages/trueforge-core/tests/orchestration/orchestration.test.ts)
- [packages/trueforge-core/tests/orchestration/orchestrationApproval.test.ts](packages/trueforge-core/tests/orchestration/orchestrationApproval.test.ts)
- [packages/trueforge-core/tests/orchestration/orchestrationWithTools.test.ts](packages/trueforge-core/tests/orchestration/orchestrationWithTools.test.ts)

</details>



This page provides a deep dive into the `trueforge-core` execution engine [packages/trueforge-core/src/core/runtime/AgentThread.ts:1-175](). It covers how a turn is initialized via resource resolvers [packages/trueforge-core/src/agent-session/TurnResourceResolver.ts:52-85](), the iterative state machine loop within `AgentThread` [packages/trueforge-core/src/core/runtime/AgentThread.ts:100-136](), context assembly, capability state persistence [packages/trueforge-core/tests/agent-session/capabilityState.test.ts:24-131](), pause/resume states, and turn completion [packages/trueforge-core/tests/agent-session/turnStream.test.ts:40-80]().

## Purpose and Scope

The agent execution engine manages conversation flows, state machines, tool routing, sandboxing, and LLM orchestration across single-turn and multi-turn interactions. This document details the internal mechanics of `AgentThread` [packages/trueforge-core/src/core/runtime/AgentThread.ts:1-175]() and `TurnResourceResolver` [packages/trueforge-core/src/agent-session/TurnResourceResolver.ts:58-88]().

---

## Execution Hierarchy & Resource Resolution

TrueForge maintains a rigid hierarchy across agent definitions, sessions, turns, and transient events. A session binds state and context history, while individual turns represent discrete back-and-forth execution cycles [packages/trueforge-core/src/agent-session/SessionHandle.ts:122-181]().

Turn execution is governed by `SessionHandle.createTurn` [packages/trueforge-core/src/agent-session/SessionHandle.ts:175-181]() working in conjunction with an `ITurnResourceResolver` implementation [packages/trueforge-core/src/agent-session/ITurnResourceResolver.ts:20-69]().

### Natural Language Space to Code Entity Space

```mermaid
flowchart TD
    title "Execution Architecture Mapping"
    subgraph "NaturalLanguageSpace"
        UserMsg["User Message"]
        AgentReply["Agent Output / Completion"]
        ToolExec["Tool Execution / Approval"]
    end

    subgraph "CodeEntitySpace"
        SH["SessionHandle.createTurn"]
        TRR["TurnResourceResolver.resolveAgentDefinition"]
        ATH["AgentThread.run"]
        ILLM["ILLM.createStream"]
        MCP["RemoteMCP / ToolSet"]

        SH --> TRR
        TRR --> ATH
        ATH --> ILLM
        ILLM --> MCP
        MCP --> ATH
    end

    UserMsg -.-> SH
    ILLM -.-> AgentReply
    MCP -.-> ToolExec
```
Sources: [packages/trueforge-core/src/agent-session/SessionHandle.ts:122-181](), [packages/trueforge-core/src/agent-session/TurnResourceResolver.ts:52-85](), [packages/trueforge-core/src/core/runtime/AgentThread.ts:1-175]().

---

## The Iteration Loop & State Machine

The core execution logic is implemented inside `AgentThread.run()` [packages/trueforge-core/src/core/runtime/AgentThread.ts:1-175](). It operates as a finite state machine bounded by `DEFAULT_ITERATION_LIMIT` (default 25 iterations) [packages/trueforge-core/src/core/runtime/AgentThread.ts:100-100]().

### Thread States & Valid Transitions

The thread can occupy one of three states [packages/trueforge-core/src/core/runtime/AgentThread.ts:102-102]`:
*   `llm-call-required`: The model needs to be invoked with the current context.
*   `tool-response-required`: Tool calls requested by the assistant must be executed.
*   `user-input-required`: A tool requires human approval or client-side input.

State transitions are strictly validated through `assertValidTransition` [packages/trueforge-core/src/core/runtime/AgentThread.ts:115-119]() using `VALID_TRANSITIONS` [packages/trueforge-core/src/core/runtime/AgentThread.ts:106-113]():

```mermaid
flowchart TD
    title "AgentThread State Machine"
    LLMCall["llm-call-required"]
    ToolReq["tool-response-required"]
    UserReq["user-input-required"]

    LLMCall -->|"Tool calls or approvals needed"| ToolReq
    LLMCall -->|"Approval / Client tool required"| UserReq
    ToolReq -->|"Tool results appended"| LLMCall
    UserReq -->|"Approval decision / Client response"| ToolReq
    UserReq -->|"Direct resolution"| LLMCall
```
Sources: [packages/trueforge-core/src/core/runtime/AgentThread.ts:100-136]().

---

## Context Assembly & Capability State Hydration

Before every LLM generation step, `AgentThread` performs context assembly:
1.  **Instruction Building**: The `InstructionBuilder` merges base instructions with capability prompts [packages/trueforge-core/src/core/runtime/AgentThread.ts:37-37]().
2.  **Capability State Hydration**: Capabilities such as `tfy.plan` load persistent state from previous turn snapshots during thread initialization [packages/trueforge-core/tests/agent-session/capabilityState.test.ts:59-130]().
3.  **Tool Disclosure & Deferred Loading**: Tool definitions are bound via `ToolSet` and `RemoteMCP` adapters [packages/trueforge-core/src/agent-session/TurnResourceResolver.ts:156-169]().

### Capability Persistence Flow

```mermaid
sequenceDiagram
    title "Capability State Lifecycle"
    participant S as ISessionStore
    participant SH as SessionHandle
    participant TR as TurnResourceResolver
    participant AT as AgentThread

    S->>SH: getTurnSnapshot()
    SH->>TR: resolveAgentDefinition(previousTurn)
    TR->>AT: Construct thread with capability_state
    Note over AT: Capabilities load persisted state (e.g. load())
    AT->>AT: Run iteration loop
    AT-->>SH: Emit CAPABILITY_STATE delta / updates
    SH->>S: Persist Turn Snapshot (threads map)
```
Sources: [packages/trueforge-core/src/agent-session/SessionHandle.ts:60-68](), [packages/trueforge-core/src/agent-session/TurnResourceResolver.ts:162-169](), [packages/trueforge-core/tests/agent-session/capabilityState.test.ts:59-130]().

---

## Pause, Resume & Approval Flows

Turns can pause execution when encountering gates requiring external interaction:
*   **Tool Approvals**: Sensitive tools tagged with `is_approval_required` emit `tool.approval_required` events and pause the thread in `user-input-required` until a `UserToolApprovalMessage` is received [packages/trueforge-core/src/core/runtime/AgentThread.ts:121-136]().
*   **Ask User Questions**: Handled via client-side tools where the agent halts execution to request clarification through the user interface.
*   **MCP Authentication**: Unauthenticated remote MCP connections trigger `mcp.auth_required` events to initiate OAuth flows.

Sources: [packages/trueforge-core/src/core/runtime/AgentThread.ts:121-136]().

---

## Turn Completion, Metrics, & Result Routing

A turn terminates when the orchestrator reaches a terminal condition:
*   **Success**: The model finishes with a standard stop reason (`stop`) [packages/trueforge-core/src/core/runtime/AgentThread.ts:42-42]() and no open tool calls remain.
*   **Iteration Limit Exceeded**: Stops when hitting `DEFAULT_ITERATION_LIMIT` [packages/trueforge-core/src/core/runtime/AgentThread.ts:100-100]().
*   **Cancellation**: Aborted via `AbortSignal`.

Upon completion, aggregated token usage and cost metrics (`AgentThreadMetrics`) are persisted into the session store via `TurnHandle.stream()` [packages/trueforge-core/tests/agent-session/turnStream.test.ts:82-114]().

Sources: [packages/trueforge-core/src/core/runtime/AgentThread.ts:42-100](), [packages/trueforge-core/tests/agent-session/turnStream.test.ts:82-114]().

---

# Page: Session & Turn Storage

# Session & Turn Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/trueforge-core/src/agent-session/index.ts](packages/trueforge-core/src/agent-session/index.ts)
- [packages/trueforge-core/src/agent-session/models/SessionRecord.ts](packages/trueforge-core/src/agent-session/models/SessionRecord.ts)
- [packages/trueforge-core/src/agent-session/schemas/session.ts](packages/trueforge-core/src/agent-session/schemas/session.ts)
- [packages/trueforge-core/src/agent-session/store/ISessionStore.ts](packages/trueforge-core/src/agent-session/store/ISessionStore.ts)
- [packages/trueforge-core/src/agent-session/store/InMemorySessionStore.ts](packages/trueforge-core/src/agent-session/store/InMemorySessionStore.ts)
- [packages/trueforge-core/tests/agent-session/store/storeContractSuite.ts](packages/trueforge-core/tests/agent-session/store/storeContractSuite.ts)
- [packages/trueforge-sdk/src/api/types/SessionMetrics.ts](packages/trueforge-sdk/src/api/types/SessionMetrics.ts)
- [packages/trueforge-sdk/src/serialization/types/SessionMetrics.ts](packages/trueforge-sdk/src/serialization/types/SessionMetrics.ts)
- [packages/trueforge-sdk/tests/wire/sessions.test.ts](packages/trueforge-sdk/tests/wire/sessions.test.ts)
- [packages/trueforge/src/db/postgres/session-store/queries/sessions.ts](packages/trueforge/src/db/postgres/session-store/queries/sessions.ts)
- [packages/trueforge/src/db/postgres/session-store/queries/turns.ts](packages/trueforge/src/db/postgres/session-store/queries/turns.ts)
- [packages/trueforge/src/db/sqlite/client.ts](packages/trueforge/src/db/sqlite/client.ts)
- [packages/trueforge/src/db/sqlite/session-store/queries/sessions.ts](packages/trueforge/src/db/sqlite/session-store/queries/sessions.ts)
- [packages/trueforge/src/db/sqlite/session-store/queries/turns.ts](packages/trueforge/src/db/sqlite/session-store/queries/turns.ts)

</details>



The Session & Turn Storage subsystem provides durable persistence for agentic workflows. It manages the lifecycle of **Sessions** (long-lived conversations) and **Turns** (individual execution steps), including the full state of agent threads, context history, and Model Context Protocol (MCP) server configurations.

## Overview

The storage layer is built around the `ISessionStore` interface, which defines a strict contract for data durability without concern for streaming or real-time event delivery [packages/trueforge-core/src/agent-session/store/ISessionStore.ts:17-210](). The system supports three primary implementations:
1.  **InMemorySessionStore**: A reference implementation for testing and ephemeral workloads [packages/trueforge-core/src/agent-session/store/InMemorySessionStore.ts:163-170]().
2.  **SqliteSessionStore**: Used for standalone/local development modes.
3.  **PostgresSessionStore**: Used for production hosted environments.

### Data Model to Code Mapping

The following diagram maps high-level storage concepts to the specific TypeScript interfaces and classes used in the runtime.

**Concept to Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        S["Session"]
        T["Turn"]
        TH["Thread"]
        EV["Event"]
    end

    subgraph "Code Entity Space"
        SR["SessionRecord"]
        TR["TurnRecord"]
        TS["TurnSnapshot"]
        ATS["AgentThreadSnapshot"]
        PTE["PersistedTurnEvent"]
    end

    S --> SR
    T --> TR
    T --> TS
    TH --> ATS
    EV --> PTE

    SR -- "contains" --> TR
    TR -- "holds state at" --> TS
    TS -- "maps thread_id to" --> ATS
```
Sources: [packages/trueforge-core/src/agent-session/models/SessionRecord.ts:9-46](), [packages/trueforge-core/src/agent-session/models/TurnRecord.ts:1-39](), [packages/trueforge-core/src/core/runtime/AgentThread.types.ts:1-50]()

---

## ISessionStore Interface & Core Operations

The `ISessionStore` interface enforces "First Terminal Write Wins" semantics. Once a turn enters a terminal state (`done`, `cancelled`, `error`), subsequent attempts to modify that turn's context or state will fail with a `TurnNotRunningError` [packages/trueforge-core/src/agent-session/store/SessionStoreErrors.ts:45-53]().

### Key Operations

| Function | Purpose |
| :--- | :--- |
| `createSession` | Initializes a new session with an `agent` binding (inline spec or reference) [packages/trueforge-core/src/agent-session/store/ISessionStore.ts:21-26](). |
| `createTurn` | Atomically creates a turn row and snapshots the current thread state [packages/trueforge-core/src/agent-session/store/ISessionStore.ts:118-137](). |
| `updateTurnState` | Moves a turn to a terminal state and persists the final `turn.done` event [packages/trueforge-core/src/agent-session/store/ISessionStore.ts:159-165](). |
| `appendToThreadContext` | Appends messages to a specific thread during an active turn [packages/trueforge-core/src/agent-session/store/ISessionStore.ts:185-190](). |
| `freezeAndGetTurn` | Force-cancels a running turn (e.g., on timeout or manual abort) [packages/trueforge-core/src/agent-session/store/ISessionStore.ts:139-146](). |

Sources: [packages/trueforge-core/src/agent-session/store/ISessionStore.ts:1-210]()

---

## Implementation Architecture

### SQLite and Postgres Implementations
Both SQL implementations use **Kysely** for type-safe query building. A critical difference lies in how they handle "fenced" writes—ensuring a write only happens if the turn is still in the `running` state.

*   **Postgres**: Uses Common Table Expressions (CTEs) with `FOR SHARE` locks via `turnRunningFence` to perform a "fence + write" in a single network round-trip [packages/trueforge/src/db/postgres/session-store/queries/turns.ts:170-178]().
*   **SQLite**: Uses `ImmediateSqliteDriver` which issues `BEGIN IMMEDIATE` transactions to acquire reserved write locks and prevent concurrent terminal state folds [packages/trueforge/src/db/sqlite/client.ts:26-44]().

### Turn State to Code Mapping

The following diagram maps high-level turn states to their corresponding Zod schemas and runtime representations.

**Turn State to Schema Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        RS["Running Turn"]
        DS["Completed Turn"]
        CS["Cancelled Turn"]
        ES["Errored Turn"]
    end

    subgraph "Code Entity Space"
        TRS["TurnStateRunningSchema"]
        TDS["TurnStateDoneSchema"]
        TCS["TurnStateCancelledSchema"]
        TES["TurnStateErrorSchema"]
    end

    RS --> TRS
    DS --> TDS
    CS --> TCS
    ES --> TES
```
Sources: [packages/trueforge-core/src/agent-session/schemas/turn.ts:15-21]()

### Data Flow: Turn Creation
When the orchestrator starts a new turn, it follows a specific sequence to ensure the store and in-memory state remain synchronized.

**Turn Persistence Flow**
```mermaid
sequenceDiagram
    participant O as "AgentThreadOrchestrator"
    participant S as "ISessionStore"
    participant DB as "Database (SQL)"

    O->>O: "Drain in-memory appends"
    O->>S: "createTurn(CreateTurnInput)"
    Note over S,DB: "Atomically insert turn row + context"
    S->>DB: "INSERT INTO turn ..."
    S->>DB: "INSERT INTO turn_thread_context ..."
    DB-->>S: "Success"
    S-->>O: "TurnRecord"
    Note over O: "Execution loop begins"
```
Sources: [packages/trueforge-core/src/agent-session/store/ISessionStore.ts:118-137](), [packages/trueforge/src/db/sqlite/session-store/queries/turns.ts:1-190]()

---

## Multi-Replica Turn Cancellation

In multi-replica deployments, a turn may be running on a different server than the one receiving a `CANCEL` request. TrueForge uses a Redis-backed peering system to route cancellation signals.

1.  **Identity Resolution**: The `turn_id` encodes the executor or replica context.
2.  **Peer Request**: If the turn is not local, the replica sends a cancellation request to the owning peer.
3.  **Store Fallback**: If the peer is unreachable or the request times out, the replica calls `freezeAndGetTurn` directly on the store to transition the turn to `cancelled` and write the cancellation event atomically [packages/trueforge-core/src/agent-session/store/ISessionStore.ts:139-146]().

Sources: [packages/trueforge-core/src/agent-session/store/ISessionStore.ts:139-146]()

---

## Store Contract Test Suite

To ensure parity between `InMemory`, `SQLite`, and `Postgres` implementations, the codebase includes a shared `runStoreContractSuite`. This suite validates:
*   **Persistence**: Sessions and turns are correctly saved and retrieved [packages/trueforge-core/tests/agent-session/store/storeContractSuite.ts:167-187]().
*   **Invariants**: Turns cannot be modified after they are terminal [packages/trueforge-core/tests/agent-session/store/storeContractSuite.ts:91-165]().
*   **Thread Management**: Adding/removing threads mid-turn updates the snapshot correctly [packages/trueforge-core/tests/agent-session/store/storeContractSuite.ts:114-128]().

Sources: [packages/trueforge-core/tests/agent-session/store/storeContractSuite.ts:65-165]()

---

# Page: MCP (Model Context Protocol) Integration

# MCP (Model Context Protocol) Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/trueforge-sdk/src/api/resources/mcpServers/client/Client.ts](packages/trueforge-sdk/src/api/resources/mcpServers/client/Client.ts)
- [packages/trueforge-sdk/src/api/types/GetAvailableMcpServerResponse.ts](packages/trueforge-sdk/src/api/types/GetAvailableMcpServerResponse.ts)
- [packages/trueforge-sdk/src/api/types/index.ts](packages/trueforge-sdk/src/api/types/index.ts)
- [packages/trueforge-sdk/src/serialization/types/GetAvailableMcpServerResponse.ts](packages/trueforge-sdk/src/serialization/types/GetAvailableMcpServerResponse.ts)
- [packages/trueforge-sdk/src/serialization/types/index.ts](packages/trueforge-sdk/src/serialization/types/index.ts)
- [packages/trueforge-sdk/tests/wire/mcpServers.test.ts](packages/trueforge-sdk/tests/wire/mcpServers.test.ts)
- [packages/trueforge/src/apis/mcpServers.ts](packages/trueforge/src/apis/mcpServers.ts)
- [packages/trueforge/src/db/McpServerWithAuthStore.ts](packages/trueforge/src/db/McpServerWithAuthStore.ts)
- [packages/trueforge/src/db/mcpServerStore.ts](packages/trueforge/src/db/mcpServerStore.ts)
- [packages/trueforge/src/db/postgres/mcp-server-store/PostgresMcpServerStore.ts](packages/trueforge/src/db/postgres/mcp-server-store/PostgresMcpServerStore.ts)
- [packages/trueforge/src/db/postgres/token-store/PostgresOAuthTokenStore.ts](packages/trueforge/src/db/postgres/token-store/PostgresOAuthTokenStore.ts)
- [packages/trueforge/src/db/postgres/token-store/queries/pendingAuthorization.ts](packages/trueforge/src/db/postgres/token-store/queries/pendingAuthorization.ts)
- [packages/trueforge/src/db/postgres/token-store/queries/token.ts](packages/trueforge/src/db/postgres/token-store/queries/token.ts)
- [packages/trueforge/src/db/sqlite/mcp-server-store/SqliteMcpServerStore.ts](packages/trueforge/src/db/sqlite/mcp-server-store/SqliteMcpServerStore.ts)
- [packages/trueforge/src/db/sqlite/token-store/SqliteOAuthTokenStore.ts](packages/trueforge/src/db/sqlite/token-store/SqliteOAuthTokenStore.ts)
- [packages/trueforge/src/db/sqlite/token-store/queries/pendingAuthorization.ts](packages/trueforge/src/db/sqlite/token-store/queries/pendingAuthorization.ts)
- [packages/trueforge/src/db/sqlite/token-store/queries/token.ts](packages/trueforge/src/db/sqlite/token-store/queries/token.ts)
- [packages/trueforge/src/mcp/auth/inMemoryStores.ts](packages/trueforge/src/mcp/auth/inMemoryStores.ts)
- [packages/trueforge/src/mcp/auth/types.ts](packages/trueforge/src/mcp/auth/types.ts)
- [packages/trueforge/src/routes/mcpServerRoutes.ts](packages/trueforge/src/routes/mcpServerRoutes.ts)
- [packages/trueforge/src/runtime/sessionResources.ts](packages/trueforge/src/runtime/sessionResources.ts)
- [packages/trueforge/src/schemas/mcpServer.ts](packages/trueforge/src/schemas/mcpServer.ts)
- [packages/trueforge/tests/db/mcpServerStoreContractSuite.ts](packages/trueforge/tests/db/mcpServerStoreContractSuite.ts)
- [packages/trueforge/tests/db/oauthTokenStoreContractSuite.ts](packages/trueforge/tests/db/oauthTokenStoreContractSuite.ts)
- [packages/trueforge/tests/unit/apis/mcpServers.test.ts](packages/trueforge/tests/unit/apis/mcpServers.test.ts)
- [packages/trueforge/tests/unit/runtime/getMcpConnection.test.ts](packages/trueforge/tests/unit/runtime/getMcpConnection.test.ts)

</details>



TrueForge acts as a robust **MCP Host**, allowing agents to dynamically discover and execute tools provided by remote or local Model Context Protocol (MCP) servers. The integration manages the complete lifecycle of tool discovery, runtime transport connection, authentication (including static headers and OAuth/DCR), tool selection policies, and execution within the agent loop.

## Architecture Overview

TrueForge connects to MCP servers to extend agent capabilities at runtime. It supports both **Remote MCP** servers (communicating via Server-Sent Events or Streamable HTTP transports) and **Local Tool MCP** definitions (`LocalToolMCP`), grouped together inside a `ToolSet` [packages/trueforge/src/runtime/sessionResources.ts:22-22]().

### MCP Integration Data Flow
The following diagram illustrates how the `trueforge-core` runtime interacts with MCP servers, session resources, and the storage layer to manage tool execution, connection headers, and authentication.

**MCP Tool Execution & Auth Flow**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        User["UserPrompt"]
        Agent["AgentStrategy"]
    end

    subgraph "Code_Entity_Space_trueforge_core"
        AgentThread["AgentThread"]
        ToolSet["ToolSet"]
        RemoteMCP["RemoteMCP"]
        LocalToolMCP["LocalToolMCP"]
    end

    subgraph "Persistence_and_External"
        McpServerStore["IMcpServerWithAuthStore"]
        OAuthTokenStore["IOAuthTokenStore"]
        ExternalMCP["ExternalMCPserver_SSE_HTTP"]
    end

    User --> AgentThread
    AgentThread --> ToolSet
    ToolSet --> RemoteMCP
    ToolSet --> LocalToolMCP
    
    RemoteMCP -- "getMcpConnection" --> McpServerStore
    RemoteMCP -- "resolveInvokeHeaders" --> McpServerStore
    McpServerStore -- "getTokens" --> OAuthTokenStore
    RemoteMCP -- "JSONRPC_tools_call" --> ExternalMCP
    
    AgentThread -- "ToolResult" --> Agent
```
**Sources:** [packages/trueforge/src/db/mcpServerStore.ts:85-117](), [packages/trueforge/src/db/McpServerWithAuthStore.ts:54-79](), [packages/trueforge/src/runtime/sessionResources.ts:107-126]()

---

## MCP Server Management & Storage

TrueForge provides a dedicated persistence layer and administrative API for managing MCP servers, split into settings management and available chat runtime projections.

### Server Manifests and Authentication Types
MCP servers are defined by a `McpServerManifest` schema [packages/trueforge/src/db/mcpServerStore.ts:16-16](), [packages/trueforge/src/schemas/mcpServer.ts:65-65](). TrueForge supports three primary authentication mechanisms:
1. **None**: Public servers requiring no credentials (`not_required`) [packages/trueforge/src/schemas/mcpServer.ts:181-182]().
2. **Header**: Static API keys or tokens passed via HTTP request headers (`header`) [packages/trueforge/src/schemas/mcpServer.ts:20-33]().
3. **DCR (Dynamic Client Registration)**: Automated OAuth client registration and token negotiation for servers supporting MCP Auth extensions (`dcr`) [packages/trueforge/src/schemas/mcpServer.ts:36-41](), [packages/trueforge/src/db/McpServerWithAuthStore.ts:56-77]().

### Key Interfaces & Classes
| Class / Interface | Role | Code Entity |
| :--- | :--- | :--- |
| `IMcpServerStore` | Base persistence interface for server manifests and DCR client metadata. | `IMcpServerStore` [packages/trueforge/src/db/mcpServerStore.ts:86-102]() |
| `IMcpServerWithAuthStore` | Extended store providing auth status resolution, authorize triggers, and header invocation resolvers. | `IMcpServerWithAuthStore` [packages/trueforge/src/db/mcpServerStore.ts:105-117]() |
| `McpServerWithAuthStore` | Composite middleware wrapper binding token storage and DCR execution. | `McpServerWithAuthStore` [packages/trueforge/src/db/McpServerWithAuthStore.ts:19-142]() |
| `SqliteMcpServerStore` / `PostgresMcpServerStore` | Backend-specific storage implementations using Kysely queries. | `PostgresMcpServerStore` [packages/trueforge/src/db/postgres/mcp-server-store/PostgresMcpServerStore.ts:30-166]() |

**Sources:** [packages/trueforge/src/db/mcpServerStore.ts:86-117](), [packages/trueforge/src/db/McpServerWithAuthStore.ts:19-142](), [packages/trueforge/src/db/postgres/mcp-server-store/PostgresMcpServerStore.ts:30-166]()

---

## MCP OAuth & DCR Flow

For servers configured with `auth.type: dcr`, TrueForge automates the OAuth 2.0 handshake and dynamic client registration through dedicated token and pending authorization stores.

### Authorization Lifecycle & Token Store Contract
1. **Status Resolution**: `resolveAuthStatuses` queries token records across users using `IOAuthTokenStore` [packages/trueforge/src/db/McpServerWithAuthStore.ts:93-108]().
2. **Authorization Trigger**: `authorize` initiates the OAuth/DCR workflow, returning either an `auth_required` status with an authorization URL or an `authenticated` status [packages/trueforge/src/db/McpServerWithAuthStore.ts:110-131]().
3. **Token Persistence**: Access and refresh tokens are stored via `IOAuthTokenStore` backed by SQLite or PostgreSQL, satisfying the backend-agnostic contract suite [packages/trueforge/src/db/McpServerWithAuthStore.ts:21-31](), [packages/trueforge/tests/db/oauthTokenStoreContractSuite.ts:44-163]().

**Sources:** [packages/trueforge/src/db/McpServerWithAuthStore.ts:93-142](), [packages/trueforge/src/mcp/auth/types.ts:1-57](), [packages/trueforge/tests/db/oauthTokenStoreContractSuite.ts:44-163]()

---

## Tool Selection & Loading Policies

TrueForge implements granular policies to govern tool presentation, execution authorization, and context management.

### Tool Selector Policies
* **McpServerToolSelector**: Allows filtering or scoping which tools from an MCP server are made available to an agent turn [packages/trueforge-sdk/src/serialization/types/McpServerToolSelector.ts:1-1]().
* **McpServerApprovalToolSelector**: Configures automatic vs. interactive approval workflows for sensitive MCP tool invocations [packages/trueforge-sdk/src/serialization/types/McpServerApprovalToolSelector.ts:1-1]().

### Deferred Tool Loading & Transport Connection
* **Transport Probing**: `getMcpConnection` retrieves connection URLs and dynamic headers (`RemoteMcpHeaders`), resolving static header maps or async OAuth token lookups per invocation [packages/trueforge/src/runtime/sessionResources.ts:107-126]().
* **Deferred Tool Loading**: Large tool catalogs and tool suites can be lazily loaded or evaluated on demand to prevent context window exhaustion, ensuring only relevant tool schemas are injected into model turns.

**Sources:** [packages/trueforge/src/runtime/sessionResources.ts:107-126](), [packages/trueforge-sdk/src/serialization/types/McpServerToolSelector.ts:1-1](), [packages/trueforge-sdk/src/serialization/types/McpServerApprovalToolSelector.ts:1-1]()

---

## Implementation Details

### Data Entities & Persistence Mapping
The MCP subsystem maps server configurations, OAuth clients, and tokens onto relational tables with JSONB manifest storage.

**MCP Persistence Mapping**
```mermaid
classDiagram
    class McpServerRecord {
        +string id
        +string tenant_id
        +string name
        +McpServerManifest manifest
        +OAuthServer oauth_server
        +OAuthClient oauth_client
    }
    class OAuthClientRecord {
        +OAuthServer server
        +OAuthClient client
    }
    class OAuthToken {
        +string accessToken
        +string refreshToken
        +string expiresAt
    }
    class OAuthPendingAuthorization {
        +string state
        +string id
        +string userRef
        +string codeVerifier
    }
    
    McpServerRecord "1" -- "0..1" OAuthClientRecord : has credentials
    McpServerRecord "1" -- "n" OAuthToken : user tokens
    McpServerRecord "1" -- "n" OAuthPendingAuthorization : pending states
```
**Sources:** [packages/trueforge/src/db/mcpServerStore.ts:11-160](), [packages/trueforge/src/mcp/auth/types.ts:1-57]()

### Storage Contract Suite
Both the MCP server store implementations and the OAuth token store implementations are validated against comprehensive backend-agnostic test suites (`runMcpServerStoreContractSuite` and `runOAuthTokenStoreContractSuite`) to guarantee behavioral parity across SQLite and Postgres backends [packages/trueforge/tests/db/mcpServerStoreContractSuite.ts:36-184](), [packages/trueforge/tests/db/oauthTokenStoreContractSuite.ts:44-224]().

**Sources:** [packages/trueforge/tests/db/mcpServerStoreContractSuite.ts:36-184](), [packages/trueforge/tests/db/oauthTokenStoreContractSuite.ts:44-224]()

---

# Page: Sandbox Subsystem

# Sandbox Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/trueforge-core/scripts/sandbox/sandbox.Dockerfile](packages/trueforge-core/scripts/sandbox/sandbox.Dockerfile)
- [packages/trueforge-core/src/core/sandbox/Sandbox.ts](packages/trueforge-core/src/core/sandbox/Sandbox.ts)
- [packages/trueforge-core/src/core/sandbox/provider/DaytonaProvider.ts](packages/trueforge-core/src/core/sandbox/provider/DaytonaProvider.ts)
- [packages/trueforge-core/src/core/sandbox/provider/Provider.ts](packages/trueforge-core/src/core/sandbox/provider/Provider.ts)
- [packages/trueforge-core/src/core/sandbox/provider/TFYSandboxProvider.ts](packages/trueforge-core/src/core/sandbox/provider/TFYSandboxProvider.ts)
- [packages/trueforge-core/src/core/sandbox/scripts/mcp_client.py](packages/trueforge-core/src/core/sandbox/scripts/mcp_client.py)
- [packages/trueforge-core/src/core/sandbox/skills/ISkillMounter.ts](packages/trueforge-core/src/core/sandbox/skills/ISkillMounter.ts)
- [packages/trueforge-core/src/core/sandbox/skills/SkillMounter.ts](packages/trueforge-core/src/core/sandbox/skills/SkillMounter.ts)
- [packages/trueforge-core/src/core/sandbox/skills/index.ts](packages/trueforge-core/src/core/sandbox/skills/index.ts)
- [packages/trueforge-core/tests/core/harnessMocks.ts](packages/trueforge-core/tests/core/harnessMocks.ts)
- [packages/trueforge-core/tests/core/sandbox/Sandbox.ids.test.ts](packages/trueforge-core/tests/core/sandbox/Sandbox.ids.test.ts)
- [packages/trueforge-core/tests/core/sandbox/Sandbox.paths.test.ts](packages/trueforge-core/tests/core/sandbox/Sandbox.paths.test.ts)
- [packages/trueforge-core/tests/core/sandbox/daytonaSnapshotRegistration.test.ts](packages/trueforge-core/tests/core/sandbox/daytonaSnapshotRegistration.test.ts)
- [packages/trueforge-core/tests/core/sandbox/sandboxBridgeTimeout.test.ts](packages/trueforge-core/tests/core/sandbox/sandboxBridgeTimeout.test.ts)
- [packages/trueforge/src/apis/sandboxProviders.ts](packages/trueforge/src/apis/sandboxProviders.ts)
- [packages/trueforge/src/sandbox/local/scripts/mcp_client_local.py](packages/trueforge/src/sandbox/local/scripts/mcp_client_local.py)
- [packages/trueforge/src/sandbox/providerUtils.ts](packages/trueforge/src/sandbox/providerUtils.ts)
- [packages/trueforge/src/truefoundry/TrueFoundrySandboxProviderStore.ts](packages/trueforge/src/truefoundry/TrueFoundrySandboxProviderStore.ts)
- [packages/trueforge/src/truefoundry/resolveTrueFoundrySandboxProviderConfig.ts](packages/trueforge/src/truefoundry/resolveTrueFoundrySandboxProviderConfig.ts)
- [packages/trueforge/tests/unit/apis/sandboxProviders.test.ts](packages/trueforge/tests/unit/apis/sandboxProviders.test.ts)
- [packages/trueforge/tests/unit/sandbox/local/provider/missingRoot.test.ts](packages/trueforge/tests/unit/sandbox/local/provider/missingRoot.test.ts)
- [packages/trueforge/tests/unit/truefoundry/TrueFoundrySandboxProviderStore.test.ts](packages/trueforge/tests/unit/truefoundry/TrueFoundrySandboxProviderStore.test.ts)

</details>



## Purpose and Scope

The Sandbox Subsystem provides a secure, isolated execution environment for agents to run shell commands, manage files, and proxy Model Context Protocol (MCP) tool requests via "Code Mode". This page documents the sandbox-as-tool pattern, the `SandboxProvider` interface and its implementations (`DaytonaProvider`, `LocalSandboxProvider`, and `TFYSandboxProvider`), snapshot lifecycle management, Code Mode implementation with `mcp_client.py` and `mcp_client_local.py`, skill mounting, and the sandbox Docker image configuration.

Sources: [packages/trueforge-core/src/core/sandbox/Sandbox.ts:1-26](), [packages/trueforge/src/sandbox/providerUtils.ts:1-58]()

---

## Architecture Overview & Sandbox-as-Tool Pattern

The core execution wrapper is anchored by the `Sandbox` class [packages/trueforge-core/src/core/sandbox/Sandbox.ts:75-104](), which exposes the environment to the LLM via the `exec` tool (`SANDBOX_EXEC_TOOL_NAME = 'exec'`) [packages/trueforge-core/src/core/sandbox/Sandbox.ts:106-106](). When an agent needs to evaluate code or run scripts, it delegates execution through the active `SandboxProvider` implementation.

### Logic Flow: Natural Language to Code Execution

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Prompt: 'Calculate Fibonacci'"]
        LLM["LLM decides to use 'exec'"]
    end

    subgraph "Code Entity Space (trueforge-core)"
        AgentLoop["AgentThreadOrchestrator"]
        SandboxClass["Sandbox [Sandbox.ts]"]
        ExecTool["SANDBOX_EXEC_TOOL_NAME = 'exec'"]
        Provider["SandboxProvider [Provider.ts]"]
        
        AgentLoop -- "calls" --> SandboxClass
        SandboxClass -- "defines" --> ExecTool
        SandboxClass -- "delegates to" --> Provider
    end

    subgraph "Execution Space"
        RemoteEnv["Remote Sandbox (Docker/Daytona)"]
        PythonExec["python3 mcp_client.py"]
    end

    User --> AgentLoop
    LLM --> ExecTool
    Provider -- "exec()" --> RemoteEnv
    RemoteEnv -- "runs" --> PythonExec
```
*Figure 1: Natural Language Space to Code Entity Space mapping for sandbox execution.*

Sources: [packages/trueforge-core/src/core/sandbox/Sandbox.ts:106-106](), [packages/trueforge-core/src/core/sandbox/provider/Provider.ts:25-34]()

---

## SandboxProvider Interface & Management

The `SandboxProvider` interface defines the abstraction layer for container and workspace provisioning [packages/trueforge-core/src/core/sandbox/provider/Provider.ts:40-66]().

| Method / Property | Description |
| :--- | :--- |
| `buildImage()` | Triggers a build of the sandbox Docker image on the remote provider. |
| `getImageBuildStatus()` | Polls the build status (e.g., `ready`, `failed`). |
| `createSandbox()` | Provisions an isolated workspace instance. |
| `exec(params)` | Executes a command inside the container/workspace. |
| `uploadFile() / downloadFile()` | Transfers files between host and sandbox. |
| `createCodeModeTransport()` | Instantiates the communication transport for Code Mode. |

### Implementations
1. **`DaytonaProvider`**: Uses the Daytona SDK to manage ephemeral workspaces [packages/trueforge-core/src/core/sandbox/provider/DaytonaProvider.ts:104-104](). Configured via `toDaytonaSandboxProvider` [packages/trueforge/src/sandbox/providerUtils.ts:36-58]().
2. **`TFYSandboxProvider`**: A specialized TrueFoundry infrastructure provider.
3. **`LocalSandboxProvider`**: Fallback implementation for standalone mode executing directly on the host using local child processes.

### Snapshot Lifecycle and API Routing
Daytona-backed sandboxes require periodic snapshot revalidation (idle revalidation interval is 13 days) [packages/trueforge/src/sandbox/providerUtils.ts:77-78](). The `checkSnapshotStatus` function handles status refresh with a 60-second timeout to prevent blocked requests [packages/trueforge/src/sandbox/providerUtils.ts:83-121]().

The settings router (`createSandboxProvidersRouter`) exposes endpoints at `/api/v1/settings/sandbox-providers` with specialized error handling mapping Daytona-specific errors (such as 401 unauthorized or 403 missing permissions) to standard API responses [packages/trueforge/src/apis/sandboxProviders.ts:35-135](), [packages/trueforge/src/sandbox/providerUtils.ts:19-26]().

Sources: [packages/trueforge-core/src/core/sandbox/provider/Provider.ts:40-66](), [packages/trueforge/src/sandbox/providerUtils.ts:36-121](), [packages/trueforge/src/apis/sandboxProviders.ts:35-135]()

---

## Code Mode (PTC) & `mcp_client.py`

Code Mode enables agents to interact with MCP servers directly from inside the sandbox environment.

### Communication Flow & Code Entities

```mermaid
sequenceDiagram
    participant Host as AgentThreadOrchestrator [AgentThread.ts]
    participant NATS as CodeModeNatsTransport [CodeModeNatsTransport.ts]
    participant Bridge as mcp_client.py [mcp_client.py]
    participant Tool as MCP Server / ToolSet

    Host->>NATS: Dispatch Tool Request
    NATS->>Bridge: Publish NATS Request (TFY_NATS_URL)
    Bridge->>Tool: Execute Tool / List Tools
    Tool-->>Bridge: Return Payload
    Bridge-->>NATS: Publish Reply Envelope (_BridgeReply)
    NATS-->>Host: Resolve Promise
```
*Figure 2: Code Mode communication flow linking host orchestration classes to the sandbox-side python client.*

### Key Components
* **`mcp_client.py`**: The Python entrypoint inside the sandbox image responsible for tool discovery, caching, and dispatching requests over NATS (`nats-py`) [packages/trueforge-core/src/core/sandbox/scripts/mcp_client.py:1-124]().
* **`mcp_client_local.py`**: A standard-library-only equivalent used by the local sandbox fallback, communicating over Unix Domain Sockets (`TFY_MCP_SOCK`) [packages/trueforge/src/sandbox/local/scripts/mcp_client_local.py:1-49]().
* **Timeout & Trace Context**: Request timeouts include a buffer (`NATS_REQUEST_TIMEOUT_BUFFER_SECONDS = 30`) to ensure host error handling takes precedence [packages/trueforge-core/src/core/sandbox/Sandbox.ts:43-43](). W3C trace context (`TFY_TRACEPARENT`) is injected into the environment so sandbox spans nest properly [packages/trueforge-core/src/core/sandbox/Sandbox.ts:121-132]().

Sources: [packages/trueforge-core/src/core/sandbox/scripts/mcp_client.py:1-182](), [packages/trueforge/src/sandbox/local/scripts/mcp_client_local.py:1-137](), [packages/trueforge-core/src/core/sandbox/Sandbox.ts:41-132]()

---

## Skill Mounting

Skills are external git repositories mounted into the sandbox environment to provide reusable code snippets and instructions.

* **`ISkillMounter` & `SkillMounter`**: Interface and implementation that generate shell scripts to clone repositories into the target skills directory (`getSkillsDir()`) [packages/trueforge-core/src/core/sandbox/skills/ISkillMounter.ts:7-7](), [packages/trueforge-core/src/core/sandbox/skills/SkillMounter.ts:16-16]().
* **Git Credentials Management**: Git authentication is handled securely by writing temporary credential files and setting `GIT_CONFIG_VALUE_0` process-scoped environment variables [packages/trueforge-core/src/core/sandbox/Sandbox.ts:59-80]().

Sources: [packages/trueforge-core/src/core/sandbox/Sandbox.ts:39-80](), [packages/trueforge-core/src/core/sandbox/skills/SkillMounter.ts:1-30]()

---

## Sandbox Docker Image

The sandbox container image packages the runtime dependencies required for code execution and tool proxying.

* **Base Image**: `python:3.13-slim-bookworm` [packages/trueforge-core/scripts/sandbox/sandbox.Dockerfile:1-1]().
* **System Utilities**: `curl`, `git`, `jq`, `ripgrep`, `helm`, and `nats-server` [packages/trueforge-core/scripts/sandbox/sandbox.Dockerfile:7-28]().
* **Python Dependencies**: `pandas`, `pydantic`, `mcp`, `nats-py`, and `aiohttp` [packages/trueforge-core/scripts/sandbox/sandbox.Dockerfile:32-40]().
* **Versioning**: Image URIs are pinned via `sandboxImage.json` and updated via CI scripts [packages/trueforge-core/src/core/sandbox/sandboxImage.json:1-3](), [scripts/changeset-sandbox-image.sh:1-16]().

Sources: [packages/trueforge-core/scripts/sandbox/sandbox.Dockerfile:1-46](), [packages/trueforge-core/src/core/sandbox/sandboxImage.json:1-3]()

---

# Page: Context Engineering & Capabilities

# Context Engineering & Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/overview.mdx](docs/api/overview.mdx)
- [docs/api/use-agent.mdx](docs/api/use-agent.mdx)
- [docs/create-agent/overview.mdx](docs/create-agent/overview.mdx)
- [docs/images/add-custom-model-provider.png](docs/images/add-custom-model-provider.png)
- [docs/images/agents-library.png](docs/images/agents-library.png)
- [docs/images/chat-ui.png](docs/images/chat-ui.png)
- [docs/images/mcp-connectors.png](docs/images/mcp-connectors.png)
- [docs/images/mcp-in-chat-auth.png](docs/images/mcp-in-chat-auth.png)
- [docs/key-features/large-tool-responses.mdx](docs/key-features/large-tool-responses.mdx)
- [docs/key-features/overview.mdx](docs/key-features/overview.mdx)
- [docs/key-features/subagents.mdx](docs/key-features/subagents.mdx)
- [docs/mcp-servers.mdx](docs/mcp-servers.mdx)
- [docs/models.mdx](docs/models.mdx)
- [docs/roadmap.mdx](docs/roadmap.mdx)
- [docs/sandbox.mdx](docs/sandbox.mdx)
- [docs/skills.mdx](docs/skills.mdx)
- [packages/trueforge/src/auth/claims.ts](packages/trueforge/src/auth/claims.ts)
- [packages/trueforge/tests/unit/apis/capabilities.test.ts](packages/trueforge/tests/unit/apis/capabilities.test.ts)
- [packages/trueforge/tests/unit/auth/claims.test.ts](packages/trueforge/tests/unit/auth/claims.test.ts)
- [packages/trueforge/tests/unit/auth/emailAllowlist.test.ts](packages/trueforge/tests/unit/auth/emailAllowlist.test.ts)

</details>



This page documents the built-in capabilities implemented within `trueforge-core` and exposed across the TrueForge runtime to address the "Context Bloat Problem." As agents execute long-running sessions with complex tool outputs, LLM context windows can saturate with noise, leading to degraded reasoning and increased latency. The harness provides automated context engineering subsystems—including context compaction, large tool response offloading, dynamic sub-agents, generative UI, ask-user-questions, and deferred tool loading—to maintain high reliability and performance.

## Architectural Overview

The core agent runtime coordinates these capabilities by intercepting turns, offloading heavy payloads to isolated sandboxes, and managing token budgets dynamically.

**Diagram: Context Lifecycle & Code Mapping**
```mermaid
flowchart TD
    subgraph "Natural Language Space (User/LLM)"
        UserMsg["UserMessage"]
        LLMReasoning["LLMReasoningAndToolCalls"]
        LLMOutput["FinalAssistantResponse"]
    end

    subgraph "Code Entity Space (trueforge-core)"
        AgentThread["AgentThread"]
        Orchestrator["AgentThreadOrchestrator"]
        
        subgraph "Context Management Logic"
            Compaction["ContextCompactionLogic"]
            Offloading["LargeToolResponseOffloading"]
            SubAgentTool["create_sub_agent"]
        end
    end

    subgraph "Storage & Execution"
        SessionStore["ISessionStore"]
        Sandbox["SandboxProvider"]
    end

    UserMsg --> Orchestrator
    Orchestrator --> AgentThread
    AgentThread --> LLMReasoning
    
    LLMReasoning --> Offloading
    Offloading -.->|"Write > threshold"| Sandbox
    
    AgentThread --> Compaction
    Compaction -.->|"Summarize Turn History"| SessionStore
    
    LLMReasoning --> SubAgentTool
    SubAgentTool -->|"Spawn Child"| AgentThread
    
    AgentThread --> LLMOutput
```
Sources: [docs/key-features/overview.mdx:22-49](), [docs/key-features/overview.mdx:93-112](), [docs/api/overview.mdx:15-26]()

---

## 1. Context Compaction & Management

Context compaction keeps long runs efficient by summarizing older history once the context crosses a token threshold [docs/create-agent/overview.mdx:115-117]().

| Capability | Implementation Strategy | Code Reference |
| :--- | :--- | :--- |
| **Compaction** | Summarizes older history into a structured in-context summary. | `CompactionConfig` [docs/key-features/overview.mdx:108-111]() |
| **Offloading** | Replaces large tool outputs (> threshold) with a file path and preview. | `LargeToolResponseConfig` [docs/key-features/overview.mdx:100-103]() |

### Context Compaction Triggers
Compaction is triggered based on estimated input token counts. By default, it uses 80% of the model context length or 50,000 tokens if the limit is unknown. The harness compacts historical turns into a compressed state summary, preserving core factual data while reclaiming context window space.

### Large Tool Response Offloading
When a tool returns more data than fits comfortably in context, the harness:
1. Writes the full output to a file in the agent's `SandboxProvider` [docs/key-features/overview.mdx:101-102]().
2. Replaces the message content in the LLM context with a short preview and the path to the file [docs/key-features/overview.mdx:102-103]().
3. This allows the agent to use code (via **Code Mode**) to process the data without saturating the context window [docs/key-features/overview.mdx:104-107]().

Sources: [docs/key-features/overview.mdx:93-112](), [docs/key-features/large-tool-responses.mdx:23-30]()

---

## 2. Dynamic Sub-agents

Subagents solve the context bloat problem by delegating focused subtasks to parallel, isolated agent runs [docs/key-features/subagents.mdx:7-9]().

### Subagent Execution Model
- **Isolation:** Each subagent gets its own fresh `AgentThread` context window [docs/key-features/subagents.mdx:38-38]().
- **Parallelism:** The root agent can spawn multiple subagents (e.g., one per team member in a research task) that run concurrently [docs/key-features/subagents.mdx:36-36]().
- **Result Merging:** Only the final `assistant` message from the subagent is returned to the root agent; the intermediate tool calls never touch the main context [docs/key-features/subagents.mdx:29-30]().

**Diagram: Subagent Delegation Flow & Code Mapping**
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        UserRequest["UserResearchRequest"]
    end

    subgraph "Code Entity Space (trueforge-core)"
        Root["AgentThread (Root)"]
        ToolCall["create_sub_agent Tool Execution"]
        
        subgraph "Subagent Isolation Scope"
            ChildThread["AgentThread (Child)"]
            ChildTools["MCP Tools & SandboxProvider"]
        end
    end

    UserRequest --> Root
    Root -->|"Invoke Tool"| ToolCall
    ToolCall -->|"Spawn Thread"| ChildThread
    ChildThread -->|"Execute Steps"| ChildTools
    ChildThread -->|"Return Final Result"| Root
```
Sources: [docs/key-features/subagents.mdx:44-63](), [docs/key-features/subagents.mdx:7-39]()

---

## 3. Human-in-the-Loop (HITL) Capabilities

TrueForge includes built-in tools that pause the execution loop to wait for user input or approval.

### Ask User Question
The ask-user-question capability allows agents to pause at decisions requiring clarification—such as selecting an environment, picking among ambiguous matches, or filling required fields [docs/create-agent/overview.mdx:93-100]().

- **Tool Name:** `ask_user_question` [docs/create-agent/overview.mdx:93-95]()
- **Input Schema:** Accepts a prompt and a set of discrete options [docs/create-agent/overview.mdx:96-98]().
- **Behavior:** The agent pauses execution, and the UI renders a selectable card. The turn resumes only after the user submits an answer [docs/create-agent/overview.mdx:93-98]().

### Tool Approval
The harness automatically gates tools marked as write or destructive in their MCP metadata [docs/create-agent/overview.mdx:44-48]().
- **Event:** Emits an approval required event [docs/create-agent/overview.mdx:44-46]().
- **Decision:** Resumes execution only after an explicit allow or deny choice is received [docs/create-agent/overview.mdx:46-46]().

Sources: [docs/create-agent/overview.mdx:44-56](), [docs/create-agent/overview.mdx:93-103]()

---

## 4. Generative UI (OpenUI)

Generative UI allows agents to stream interactive components (charts, tables, forms) that are rendered as React components in the frontend [docs/create-agent/overview.mdx:74-76]().

- **Implementation:** The agent embeds structured snippets in its response stream [docs/create-agent/overview.mdx:74-76]().
- **Safety:** The client renders only registered, pre-defined components; there is no arbitrary code execution [docs/create-agent/overview.mdx:75-76]().
- **Data Flow:** The LLM streams JSON data for the component, and the UI layer maps these to specific UI atoms (e.g., Bar Charts, Data Tables) [docs/create-agent/overview.mdx:81-88]().

Sources: [docs/create-agent/overview.mdx:74-91]()

---

## 5. Deferred Tool Loading

To keep the initial system prompt lean, TrueForge implements **Deferred Tool Loading** (also known as Progressive Disclosure) [docs/key-features/overview.mdx:65-76]().

- **Default Behavior:** When `preload: false`, an MCP server contributes only its name and description to the context [docs/key-features/overview.mdx:71-74]().
- **Discovery:** Individual tool schemas (parameters, descriptions) are fetched from the MCP server only when the agent expresses intent to use that specific server [docs/key-features/overview.mdx:74-75]().
- **Skills:** Similarly, the full `SKILL.md` body is read from the sandbox only when the agent decides the skill is relevant based on its name and metadata [docs/key-features/overview.mdx:65-68]().

Sources: [docs/key-features/overview.mdx:65-76](), [docs/create-agent/overview.mdx:32-39]()

---

# Page: LLM Provider Abstraction

# LLM Provider Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/trueforge-core/src/core/llm/VercelAILLM.ts](packages/trueforge-core/src/core/llm/VercelAILLM.ts)
- [packages/trueforge-core/tests/core/llm/VercelAILLM.model.test.ts](packages/trueforge-core/tests/core/llm/VercelAILLM.model.test.ts)
- [packages/trueforge-core/tests/core/llm/VercelAILLM.output.test.ts](packages/trueforge-core/tests/core/llm/VercelAILLM.output.test.ts)
- [packages/trueforge-sdk/src/api/types/ModelProviderManifest.ts](packages/trueforge-sdk/src/api/types/ModelProviderManifest.ts)
- [packages/trueforge-sdk/src/api/types/TrueFoundryModelProvider.ts](packages/trueforge-sdk/src/api/types/TrueFoundryModelProvider.ts)
- [packages/trueforge/src/apis/settings.ts](packages/trueforge/src/apis/settings.ts)
- [packages/trueforge/src/db/modelProviderStore.ts](packages/trueforge/src/db/modelProviderStore.ts)
- [packages/trueforge/src/db/postgres/model-provider-store/PostgresModelProviderStore.ts](packages/trueforge/src/db/postgres/model-provider-store/PostgresModelProviderStore.ts)
- [packages/trueforge/src/db/sqlite/model-provider-store/SqliteModelProviderStore.ts](packages/trueforge/src/db/sqlite/model-provider-store/SqliteModelProviderStore.ts)
- [packages/trueforge/tests/db/modelProviderStoreContractSuite.ts](packages/trueforge/tests/db/modelProviderStoreContractSuite.ts)
- [packages/trueforge/tests/unit/apis/mcpOAuth.test.ts](packages/trueforge/tests/unit/apis/mcpOAuth.test.ts)
- [packages/trueforge/tests/unit/apis/modelProviders.test.ts](packages/trueforge/tests/unit/apis/modelProviders.test.ts)

</details>



## Purpose and Scope
This page details the implementation of the `ILLM` interface, the `VercelAILLM` adapter leveraging the Vercel AI SDK, supported model providers, parameter mapping, structured outputs, reasoning effort controls, and persistence via `IModelProviderStore`.

Sources: [packages/trueforge-core/src/core/llm/VercelAILLM.ts:1-98](), [packages/trueforge/src/db/modelProviderStore.ts:1-57]()

---

## The `ILLM` Interface & Request Pipeline

The `ILLM` interface is the central contract for LLM operations within `trueforge-core`. Provider adapters implement this interface to integrate with the agent execution loop (`AgentThread`).

### Key Responsibilities
*   **Chat Completion**: Translating message parameters into provider-native payloads.
*   **Streaming**: Providing a consistent `AsyncIterable` stream of completion chunks.
*   **Tool Calling**: Interfacing tool definitions with model tool-calling schemas.
*   **Token Usage Tracking**: Normalizing usage statistics (input, output, cache tokens) for telemetry and budgeting.

### Data Flow: Agent Loop to Provider Adapter
The core agent loop invokes `ILLM.call` or streaming methods, which are handled by `VercelAILLM` utilizing the Vercel AI SDK providers.

Title: "LLM Request Pipeline Data Flow"
```mermaid
graph TD
    subgraph "Core Runtime (trueforge-core)"
        AgentThread["AgentThread"] -->|"call(messages, tools, params)"| ILLM["ILLM Interface"]
    end

    subgraph "Adapters & SDK"
        ILLM --> VercelAILLM["VercelAILLM"]
        VercelAILLM --> buildLanguageModel["buildLanguageModel()"]
        buildLanguageModel --> VercelAISDK["@ai-sdk/* Client"]
    end

    subgraph "Upstream Providers"
        VercelAISDK --> OpenAI["@ai-sdk/openai"]
        VercelAISDK --> Anthropic["@ai-sdk/anthropic"]
        VercelAISDK --> Google["@ai-sdk/google"]
        VercelAISDK --> Compatible["@ai-sdk/openai-compatible"]
    end

    OpenAI -->|"Stream/Completion"| VercelAILLM
    Anthropic -->|"Stream/Completion"| VercelAILLM
    VercelAILLM -->|"CompletionUsage"| AgentThread
```
Sources: [packages/trueforge-core/src/core/llm/VercelAILLM.ts:38-159](), [packages/trueforge-core/tests/core/llm/VercelAILLM.model.test.ts:34-78]()

---

## Vercel AI SDK Adapter & Supported Providers

TrueForge uses the Vercel AI SDK to abstract diverse provider APIs. Supported providers are enumerated in `VERCEL_AI_PROVIDER_NAMES`.

### Supported Providers
| Provider Type | Code Identifier | Description & Adapter |
| :--- | :--- | :--- |
| OpenAI | `"openai"` | Uses `@ai-sdk/openai` [packages/trueforge-core/src/core/llm/VercelAILLM.ts:6-7](), supports responses API. |
| Anthropic | `"anthropic"` | Uses `@ai-sdk/anthropic` [packages/trueforge-core/src/core/llm/VercelAILLM.ts:2-2]() Claude models. |
| Google Gemini | `"google-gemini"` | Uses `@ai-sdk/google` [packages/trueforge-core/src/core/llm/VercelAILLM.ts:3-3](). |
| Moonshot AI | `"moonshot"` | Uses `@ai-sdk/moonshotai` [packages/trueforge-core/src/core/llm/VercelAILLM.ts:4-5](). |
| Alibaba Qwen | `"alibaba"` | Workspace-scoped endpoint via `@ai-sdk/alibaba` [packages/trueforge-core/src/core/llm/VercelAILLM.ts:1-1](). |
| Compatible Endpoints | `"fireworks"`, `"zai"`, `"together"`, `"custom"`, `"truefoundry"` | Uses `@ai-sdk/openai-compatible` [packages/trueforge-core/src/core/llm/VercelAILLM.ts:8-9]() with configurable `baseURL`. |

Sources: [packages/trueforge-core/src/core/llm/VercelAILLM.ts:56-67](), [packages/trueforge-core/tests/core/llm/VercelAILLM.model.test.ts:34-58]()

---

## ModelParams, Reasoning & Structured Outputs

The adapter maps parameters such as maximum output tokens, temperature, reasoning effort, and structured output specifications (`toStructuredOutputSpec`) to provider options (`buildProviderOptions`).

### Parameter Mapping Helpers
*   `resolveMaxOutputTokens`: Resolves token ceiling from `max_completion_tokens` or falls back to `max_tokens` [packages/trueforge-core/tests/core/llm/VercelAILLM.model.test.ts:80-105]().
*   `toReasoningLevel`: Normalizes reasoning effort levels (`'provider-default'`, `'none'`, `'minimal'`, `'low'`, `'medium'`, `'high'`, `'xhigh'`, mapping `'max'` to `'xhigh'`) [packages/trueforge-core/tests/core/llm/VercelAILLM.output.test.ts:101-120]().
*   `toStructuredOutputSpec`: Converts OpenAI `response_format` specifications (including `json_schema` with strict mode) into Vercel AI SDK output specifications [packages/trueforge-core/tests/core/llm/VercelAILLM.output.test.ts:30-100]().

Sources: [packages/trueforge-core/tests/core/llm/VercelAILLM.output.test.ts:1-198](), [packages/trueforge-core/tests/core/llm/VercelAILLM.model.test.ts:80-175]()

---

## Token Usage Tracking & Persistence

Model providers and credentials are stored and managed via `IModelProviderStore` implementations (`SqliteModelProviderStore`, `PostgresModelProviderStore`), persisting `ModelProviderManifest` documents.

### Entity Relationships
Title: "Model Provider and Token Usage Entity Space"
```mermaid
classDiagram
    class IModelProviderStore {
        +listProviders(input)
        +getProvider(input)
        +upsertProvider(input)
        +listModels(input)
    }
    class ModelProviderRecord {
        +string tenant_id
        +ResourceName name
        +ModelProviderManifest manifest
        +string created_at
        +string updated_at
    }
    class ModelProviderManifest {
        +string type
        +string base_url
        +ModelProviderAuth auth
        +ConfiguredModel[] models
    }
    class AvailableModel {
        +string name
        +string model_id
        +ModelProperties properties
    }

    IModelProviderStore --> ModelProviderRecord : "Manages"
    ModelProviderRecord *-- ModelProviderManifest
    ModelProviderManifest o-- AvailableModel : "Flattens via listModels"
```
Sources: [packages/trueforge/src/db/modelProviderStore.ts:9-87](), [packages/trueforge/src/db/sqlite/model-provider-store/SqliteModelProviderStore.ts:29-133](), [packages/trueforge/src/db/postgres/model-provider-store/PostgresModelProviderStore.ts:28-132]()

---

# Page: Server Package (`trueforge`)

# Server Package (`trueforge`)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/trueforge/scripts/write-openapi.ts](packages/trueforge/scripts/write-openapi.ts)
- [packages/trueforge/src/apis/agentImport.ts](packages/trueforge/src/apis/agentImport.ts)
- [packages/trueforge/src/app.ts](packages/trueforge/src/app.ts)
- [packages/trueforge/src/auth/middleware.ts](packages/trueforge/src/auth/middleware.ts)
- [packages/trueforge/src/controller/Controller.ts](packages/trueforge/src/controller/Controller.ts)
- [packages/trueforge/src/db/postgres/migrations/20260831_000001_session_external_id.ts](packages/trueforge/src/db/postgres/migrations/20260831_000001_session_external_id.ts)
- [packages/trueforge/src/db/postgres/session-store/PostgresSessionStore.ts](packages/trueforge/src/db/postgres/session-store/PostgresSessionStore.ts)
- [packages/trueforge/src/db/postgres/sqlExpressions.ts](packages/trueforge/src/db/postgres/sqlExpressions.ts)
- [packages/trueforge/src/db/sqlite/migrations/20260831_000001_session_external_id.ts](packages/trueforge/src/db/sqlite/migrations/20260831_000001_session_external_id.ts)
- [packages/trueforge/src/main.ts](packages/trueforge/src/main.ts)
- [packages/trueforge/src/truefoundry/TrueFoundryAgentStore.ts](packages/trueforge/src/truefoundry/TrueFoundryAgentStore.ts)
- [packages/trueforge/src/truefoundry/TrueFoundryServiceFoundryServerClient.ts](packages/trueforge/src/truefoundry/TrueFoundryServiceFoundryServerClient.ts)
- [packages/trueforge/tests/unit/truefoundry/TrueFoundryAgentStore.test.ts](packages/trueforge/tests/unit/truefoundry/TrueFoundryAgentStore.test.ts)
- [packages/trueforge/tsup.config.ts](packages/trueforge/tsup.config.ts)

</details>



The `trueforge` package implements the production HTTP server and CLI for the TrueFoundry platform. Built on the [Hono](https://hono.dev/) framework, it provides a high-performance, OpenAPI-compliant API that bridges the core agent runtime (`trueforge-core`) with persistent storage and external clients [packages/trueforge/src/main.ts:2-11](). The server operates in two primary modes: a single-process **Standalone** mode (`STANDALONE=true`) using SQLite and no Redis, and a multi-replica **Distributed** mode (`STANDALONE=false`) using Postgres and Redis [packages/trueforge/src/main.ts:6-11]().

### System Architecture Overview

The server acts as the orchestration layer, managing the lifecycle of agent sessions, turns, and provider configurations. It integrates authentication, database migrations, and a YAML-based catalog system to provide a ready-to-use agentic infrastructure.

#### Code Entity Map: Server Bootstrapping
The following diagram maps the high-level boot process to the specific code entities responsible for initialization.

```mermaid
graph TD
  subgraph "Entry Points"
    Main["main.ts"]
    CLI["cli.ts"]
    ControllerEntry["controller-main.ts"]
  end

  subgraph "Configuration & Validation"
    Config["config.ts"]
  end

  subgraph "Runtime Infrastructure"
    App["app.ts:createServerApp()"]
    Logger["logger.ts:createServerLogger()"]
    Registry["ActiveTurnRegistry"]
    Ctrl["Controller.ts:Controller"]
  end

  Main --> Config
  Main --> Logger
  Main --> App
  ControllerEntry --> Ctrl
  App --> Registry
```
Sources: [packages/trueforge/src/main.ts:1-33](), [packages/trueforge/src/app.ts:149-167](), [packages/trueforge/tsup.config.ts:38-39]()

---

### Core Concerns & Subsystems

#### 3.1. HTTP API Routes & OpenAPI
The server exposes a structured API under `/api/v1`, documented via `@hono/zod-openapi` [packages/trueforge/src/app.ts:1-3](). This ensures that the implementation stays in sync with the OpenAPI specification used to generate the SDKs [packages/trueforge/scripts/write-openapi.ts:1-9]().
*   **Route Groups:** Agents, Sessions, Turns, MCP Servers, Model Providers, Sandbox Providers, Skills, Catalogs, Auth, Capabilities, and Schedules [packages/trueforge/src/app.ts:13-25]().
*   **Documentation:** Interactive Swagger UI is served at `/api/v1/docs` [packages/trueforge/src/app.ts:1-3]().
*   **Scheduling:** Includes a cron-based schedule subsystem driven by the `Controller` process and `startScheduleRun` [packages/trueforge/src/controller/Controller.ts:35-51]().
*   **Details:** For details, see [HTTP API Routes & OpenAPI](#3.1).

Sources: [packages/trueforge/src/app.ts:1-51](), [packages/trueforge/scripts/write-openapi.ts:1-9]()

#### 3.2. Authentication & Authorization
TrueForge supports OIDC-based authentication and custom authorizers. When `STANDALONE=true`, the server defaults to local admin identities; in distributed or secure modes, it enforces JWT validation, role-based access control, and API key verification [packages/trueforge/src/app.ts:26-29](), [packages/trueforge/src/auth/middleware.ts:14-64]().
*   **Authorizers:** Supports `TrueForgeAuthorizer` and `TrueFoundryAuthorizer` for validating tenant or external agent permissions [packages/trueforge/src/auth/authorizer.ts:14-25]().
*   **Details:** For details, see [Authentication & Authorization](#3.2).

Sources: [packages/trueforge/src/app.ts:26-29](), [packages/trueforge/src/auth/middleware.ts:14-64]()

#### 3.3. Database Layer & Migrations
Persistence is handled via [Kysely](https://kysely.dev/), providing a type-safe SQL query builder. The server supports both SQLite (standalone) and Postgres (distributed) with explicit engine isolation [packages/trueforge/src/main.ts:6-11]().
*   **Migrations:** Schema changes are version-controlled via migration files for both SQLite and Postgres engines [packages/trueforge/src/db/postgres/migrations/20260831_000001_session_external_id.ts:1-22]().
*   **Details:** For details, see [Database Layer & Migrations](#3.3).

Sources: [packages/trueforge/src/main.ts:6-11](), [packages/trueforge/src/db/postgres/migrations/20260831_000001_session_external_id.ts:1-22]()

#### 3.4. Catalog System
The catalog system provides default configurations for models (`ModelCatalog`), MCP servers (`McpCatalog`), skills (`SkillCatalog`), and sandboxes (`SandboxCatalog`), loaded from YAML definitions at build and boot time [packages/trueforge/src/main.ts:63-67]().
*   **Presets:** Users can discover presets via catalogs and promote them to active settings.
*   **Details:** For details, see [Catalog System](#3.4).

Sources: [packages/trueforge/src/main.ts:63-67]()

#### 3.5. Redis Peering & Multi-Replica Runtime
In distributed mode, Redis coordinates cross-replica operations such as turn cancellation, SSE stream handoff, active turn tracking, and event subscription distribution [packages/trueforge/src/main.ts:86-88]().
*   **Details:** For details, see [Redis Peering & Multi-Replica Runtime](#3.5).

Sources: [packages/trueforge/src/main.ts:86-88]()

#### 3.6. TrueFoundry Mode & Internal mTLS
The server integrates with TrueFoundry ServiceFoundry via `TrueFoundryServiceFoundryServerClient`, implementing mTLS transport, remote agent sync stores (`TrueFoundryAgentStore`), and proxied providers [packages/trueforge/src/truefoundry/TrueFoundryServiceFoundryServerClient.ts:143-165](), [packages/trueforge/src/truefoundry/TrueFoundryAgentStore.ts:71-87]().
*   **Details:** For details, see [TrueFoundry Mode & Internal mTLS](#3.6).

Sources: [packages/trueforge/src/truefoundry/TrueFoundryServiceFoundryServerClient.ts:143-165](), [packages/trueforge/src/truefoundry/TrueFoundryAgentStore.ts:71-87]()

---

### Request Handling Lifecycle

The server implements middleware layers for request body limiting, access logging, error handling, and authentication before dispatching to Hono routers [packages/trueforge/src/app.ts:75-121]().

```mermaid
sequenceDiagram
  participant C as "Client"
  participant M as "createAccessLogMiddleware"
  participant R as "OpenAPIHono"
  participant S as "SqliteAgentStore"
  participant E as "Sessions"

  C->>M: "HTTP Request"
  M->>M: "bodyLimit & authMiddleware"
  M->>R: "Route Match (/api/v1)"
  R->>S: "getAgent() / Database Query"
  R->>E: "getOrCreateByExternalId()"
  E-->>C: "SSE Stream / JSON Response"
```
Sources: [packages/trueforge/src/app.ts:75-121](), [packages/trueforge/src/controller/scheduleDispatch.ts:57-74]()

---

# Page: HTTP API Routes & OpenAPI

# HTTP API Routes & OpenAPI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/agent-snippet-token.md](.changeset/agent-snippet-token.md)
- [packages/trueforge-sdk/src/api/resources/internal/resources/agents/client/Client.ts](packages/trueforge-sdk/src/api/resources/internal/resources/agents/client/Client.ts)
- [packages/trueforge-sdk/src/api/resources/internal/resources/agents/client/index.ts](packages/trueforge-sdk/src/api/resources/internal/resources/agents/client/index.ts)
- [packages/trueforge-sdk/src/api/resources/internal/resources/agents/client/requests/GetCodeSnippetsAgentsRequest.ts](packages/trueforge-sdk/src/api/resources/internal/resources/agents/client/requests/GetCodeSnippetsAgentsRequest.ts)
- [packages/trueforge-sdk/src/api/resources/internal/resources/agents/client/requests/index.ts](packages/trueforge-sdk/src/api/resources/internal/resources/agents/client/requests/index.ts)
- [packages/trueforge-sdk/src/api/resources/internal/resources/index.ts](packages/trueforge-sdk/src/api/resources/internal/resources/index.ts)
- [packages/trueforge-sdk/src/api/resources/sessions/client/Client.ts](packages/trueforge-sdk/src/api/resources/sessions/client/Client.ts)
- [packages/trueforge-sdk/src/api/resources/sessions/client/requests/ListSessionsRequest.ts](packages/trueforge-sdk/src/api/resources/sessions/client/requests/ListSessionsRequest.ts)
- [packages/trueforge-sdk/src/api/types/AgentCodeSnippets.ts](packages/trueforge-sdk/src/api/types/AgentCodeSnippets.ts)
- [packages/trueforge/src/apis/agentCodeSnippets.ts](packages/trueforge/src/apis/agentCodeSnippets.ts)
- [packages/trueforge/src/apis/agents.ts](packages/trueforge/src/apis/agents.ts)
- [packages/trueforge/src/apis/codesnippet-templates/typescript.ts](packages/trueforge/src/apis/codesnippet-templates/typescript.ts)
- [packages/trueforge/src/apis/sessions.ts](packages/trueforge/src/apis/sessions.ts)
- [packages/trueforge/src/apis/skills.ts](packages/trueforge/src/apis/skills.ts)
- [packages/trueforge/src/apis/turns.ts](packages/trueforge/src/apis/turns.ts)
- [packages/trueforge/src/routes/agentImportRoutes.ts](packages/trueforge/src/routes/agentImportRoutes.ts)
- [packages/trueforge/src/routes/agentRoutes.ts](packages/trueforge/src/routes/agentRoutes.ts)
- [packages/trueforge/src/routes/catalogRoutes.ts](packages/trueforge/src/routes/catalogRoutes.ts)
- [packages/trueforge/src/routes/modelProviderRoutes.ts](packages/trueforge/src/routes/modelProviderRoutes.ts)
- [packages/trueforge/src/routes/modelRoutes.ts](packages/trueforge/src/routes/modelRoutes.ts)
- [packages/trueforge/src/routes/sandboxProviderRoutes.ts](packages/trueforge/src/routes/sandboxProviderRoutes.ts)
- [packages/trueforge/src/routes/sessionRoutes.ts](packages/trueforge/src/routes/sessionRoutes.ts)
- [packages/trueforge/src/routes/skillRoutes.ts](packages/trueforge/src/routes/skillRoutes.ts)
- [packages/trueforge/src/routes/turnRoutes.ts](packages/trueforge/src/routes/turnRoutes.ts)
- [packages/trueforge/src/schemas/agent.ts](packages/trueforge/src/schemas/agent.ts)
- [packages/trueforge/src/schemas/agentImport.ts](packages/trueforge/src/schemas/agentImport.ts)
- [packages/trueforge/src/schemas/session.ts](packages/trueforge/src/schemas/session.ts)
- [packages/trueforge/src/truefoundry/TrueFoundrySkillStore.ts](packages/trueforge/src/truefoundry/TrueFoundrySkillStore.ts)
- [packages/trueforge/tests/unit/apis/agents.test.ts](packages/trueforge/tests/unit/apis/agents.test.ts)
- [packages/trueforge/tests/unit/apis/deletedSessionCrud.test.ts](packages/trueforge/tests/unit/apis/deletedSessionCrud.test.ts)
- [packages/trueforge/tests/unit/apis/sandboxFileDownload.test.ts](packages/trueforge/tests/unit/apis/sandboxFileDownload.test.ts)
- [packages/trueforge/tests/unit/apis/sessionHttp.test.ts](packages/trueforge/tests/unit/apis/sessionHttp.test.ts)
- [packages/trueforge/tests/unit/apis/turnHarnessErrorStatus.test.ts](packages/trueforge/tests/unit/apis/turnHarnessErrorStatus.test.ts)
- [packages/trueforge/tests/unit/apis/turns.test.ts](packages/trueforge/tests/unit/apis/turns.test.ts)
- [packages/trueforge/tests/unit/truefoundry/TrueFoundrySkillStore.test.ts](packages/trueforge/tests/unit/truefoundry/TrueFoundrySkillStore.test.ts)

</details>



The TrueForge HTTP API is built using [Hono](https://hono.dev/) and the `@hono/zod-openapi` extension [packages/trueforge/tests/unit/apis/sessionHttp.test.ts:1](). It provides a strictly typed, schema-first interface for interacting with the agent runtime, managing persistent resources (agents, sessions, turns), and configuring infrastructure providers.

The server hosts an interactive Swagger UI and the raw OpenAPI 3.1.0 specification at `/api/v1/openapi.json` [packages/trueforge/src/app.ts:80-95]().

## Route Architecture & Grouping

The API is organized into logical groups using `OpenApiTag` [packages/trueforge/src/routes/openapiTags.ts:2-12](). Routes are defined using Zod schemas to ensure strict parity between runtime validation and generated documentation.

*   **Agents**: CRUD operations for named agent manifests [packages/trueforge/src/routes/agentRoutes.ts:21-39](), including SDK code snippet generation [packages/trueforge/src/routes/agentRoutes.ts:77-85]().
*   **Sessions**: Management of agent session records and lifetimes [packages/trueforge/src/routes/sessionRoutes.ts:24-30]().
*   **Turns**: Execution units within sessions supporting Server-Sent Events (SSE) streaming [packages/trueforge/src/routes/turnRoutes.ts:171-189]().
*   **MCP Servers**: Configuration and token management for Model Context Protocol hosts [packages/trueforge/src/routes/mcpServerRoutes.ts:39-62]().
*   **Model Providers**: LLM backend definitions and API key configurations [packages/trueforge/src/routes/modelProviderRoutes.ts:40-47]().
*   **Sandbox & Skills Providers**: Secure execution environments and pre-defined toolsets [packages/trueforge/src/routes/sandboxProviderRoutes.ts:31-38](), [packages/trueforge/src/routes/skillRoutes.ts:63-68]().
*   **Catalogs**: Publicly readable presets serving as configuration templates (`/api/v1/catalogs/...`) [packages/trueforge/src/routes/catalogRoutes.ts:2-4]().
*   **Auth & Capabilities**: Identity resolution endpoints (`/api/v1/auth/me`) [packages/trueforge-sdk/reference.md:332-335]() and runtime feature flags (`/api/v1/server/capabilities`) [packages/trueforge-sdk/reference.md:388-402]().
*   **Schedules**: Cron-based agent trigger management [packages/trueforge/src/routes/openapiTags.ts:10-10]().
*   **Session Metrics**: Internal aggregation and chart data endpoints (`/api/internal/metrics`) [packages/trueforge/tests/unit/apis/sessionHttp.test.ts:102-108](), [packages/trueforge/src/apis/sessionMetrics.ts]().
*   **Agent Import**: Internal APIs supporting bulk or structured agent imports (`/api/internal/agents/...`) [packages/trueforge/src/routes/agentImportRoutes.ts:1-25]().

Sources: [packages/trueforge/src/routes/openapiTags.ts:2-25](), [packages/trueforge/src/app.ts:80-95](), [packages/trueforge/src/routes/agentImportRoutes.ts:1-25]()

---

## Data Flow & Code Entity Mapping

The following diagram illustrates how incoming requests map to specific code entities and route handlers within the codebase.

### Data Flow Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ClientReq["Client API Request"]
        TurnExec["Execute Agent Turn"]
        AgentReg["Manage Agent Registry"]
    end

    subgraph "CodeEntitySpace"
        HonoApp["OpenAPIHono App\npackages/trueforge/src/app.ts"]
        TurnRouter["createTurnsRouter()\npackages/trueforge/src/apis/turns.ts"]
        AgentRouter["createAgentsRouter()\npackages/trueforge/src/apis/agents.ts"]
        SessionStore["ISessionStore\npackages/trueforge/src/db/sqlite/session-store/SqliteSessionStore.ts"]
    end

    ClientReq --> HonoApp
    HonoApp --> TurnRouter
    HonoApp --> AgentRouter
    TurnRouter --> TurnExec
    AgentRouter --> AgentReg
    TurnRouter --> SessionStore
```
Sources: [packages/trueforge/src/app.ts:80-142](), [packages/trueforge/src/apis/turns.ts:103-117](), [packages/trueforge/src/apis/agents.ts:78-88]()

---

## OpenAPI & SDK Generation

TrueForge follows a "Spec-as-Source" philosophy where the OpenAPI document serves as the foundation for the TypeScript SDK.

### Code-to-Spec Association

| System Concept | Code Entity (Route Definition) | File Path |
| :--- | :--- | :--- |
| **Agent Execution** | `createAndExecuteTurnRoute` | [packages/trueforge/src/routes/turnRoutes.ts:171]() |
| **Session Persistence** | `createSessionRoute` | [packages/trueforge/src/routes/sessionRoutes.ts:24]() |
| **Model Config** | `putModelProviderRoute` | [packages/trueforge/src/routes/modelProviderRoutes.ts:72]() |
| **Agent Snippets** | `getAgentCodeSnippetsRoute` | [packages/trueforge/src/routes/agentRoutes.ts:77]() |
| **Sandbox Files** | `downloadSandboxFileRoute` | [packages/trueforge/src/routes/turnRoutes.ts:88]() |

Sources: [packages/trueforge/src/routes/turnRoutes.ts:88-189](), [packages/trueforge/src/routes/sessionRoutes.ts:24-30](), [packages/trueforge/src/routes/agentRoutes.ts:77-85]()

---

## Security & Authentication

The API supports two primary authentication modes managed through middleware:
1.  **Standalone**: Disables OIDC and assigns a default local admin identity to all requests [packages/trueforge/src/app.ts:87-91]().
2.  **OIDC Enabled**: Validates bearer tokens or ID cookies against configured identity providers [packages/trueforge/src/app.ts:98-107]().

### Authentication Flow Mapping
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Incoming["Incoming HTTP Request"]
        AuthCheck["Verify OIDC Token"]
    end

    subgraph "CodeEntitySpace"
        Middleware["authMiddleware\npackages/trueforge/src/auth/"]
        ResolveIdentity["resolveUserContext\npackages/trueforge/src/auth/identity.ts"]
        AdminGuard["adminAuthMiddleware\npackages/trueforge/src/auth/"]
    end

    Incoming --> Middleware
    Middleware --> ResolveIdentity
    ResolveIdentity --> AuthCheck
    AuthCheck --> AdminGuard
```
Sources: [packages/trueforge/src/app.ts:87-107](), [packages/trueforge/src/auth/identity.ts:1-30]()

---

## Schedule Subsystem & Controller

The schedule subsystem manages periodic background executions of agents using cron expressions. 

For details on the cron schedule subsystem, `ScheduleStore` implementations (SQLite/Postgres), the schedule dispatch loop, and the Controller process, see [Schedules & the Controller Process](#3.1.1).

### Schedule Routing Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CronTimer["Cron Schedule Timer"]
        TriggerRun["Trigger Manual Run"]
    end

    subgraph "CodeEntitySpace"
        ScheduleStore["SqliteScheduleStore\npackages/trueforge/src/db/sqlite/schedule-store/SqliteScheduleStore.ts"]
        DispatchLoop["scheduleDispatch\npackages/trueforge/src/controller/scheduleDispatch.ts"]
        SchedulesRouter["createSchedulesRouter\npackages/trueforge/src/apis/schedules.ts"]
    end

    CronTimer --> DispatchLoop
    TriggerRun --> SchedulesRouter
    DispatchLoop --> ScheduleStore
    SchedulesRouter --> ScheduleStore
```
Sources: [packages/trueforge/src/apis/schedules.ts:1-96](), [packages/trueforge/src/controller/scheduleDispatch.ts:1-30](), [packages/trueforge/src/db/sqlite/schedule-store/SqliteScheduleStore.ts]()

---

# Page: Schedules & the Controller Process

# Schedules & the Controller Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/trueforge-sdk/src/api/resources/schedules/client/Client.ts](packages/trueforge-sdk/src/api/resources/schedules/client/Client.ts)
- [packages/trueforge-sdk/tests/wire/schedules.test.ts](packages/trueforge-sdk/tests/wire/schedules.test.ts)
- [packages/trueforge/.env.example](packages/trueforge/.env.example)
- [packages/trueforge/src/apis/schedules.ts](packages/trueforge/src/apis/schedules.ts)
- [packages/trueforge/src/config.ts](packages/trueforge/src/config.ts)
- [packages/trueforge/src/controller-main.ts](packages/trueforge/src/controller-main.ts)
- [packages/trueforge/src/controller.ts](packages/trueforge/src/controller.ts)
- [packages/trueforge/src/controller/scheduleDispatch.ts](packages/trueforge/src/controller/scheduleDispatch.ts)
- [packages/trueforge/src/db/postgres/schedule-store/PostgresScheduleStore.ts](packages/trueforge/src/db/postgres/schedule-store/PostgresScheduleStore.ts)
- [packages/trueforge/src/db/scheduleStore.ts](packages/trueforge/src/db/scheduleStore.ts)
- [packages/trueforge/src/db/sqlite/schedule-store/SqliteScheduleStore.ts](packages/trueforge/src/db/sqlite/schedule-store/SqliteScheduleStore.ts)
- [packages/trueforge/src/routes/scheduleRoutes.ts](packages/trueforge/src/routes/scheduleRoutes.ts)
- [packages/trueforge/src/schemas/schedule.ts](packages/trueforge/src/schemas/schedule.ts)
- [packages/trueforge/tests/db/scheduleStoreContractSuite.ts](packages/trueforge/tests/db/scheduleStoreContractSuite.ts)
- [packages/trueforge/tests/unit/apis/schedules.test.ts](packages/trueforge/tests/unit/apis/schedules.test.ts)
- [packages/trueforge/tests/unit/controller/scheduleDispatch.test.ts](packages/trueforge/tests/unit/controller/scheduleDispatch.test.ts)

</details>



This page provides a deep technical dive into the cron schedule subsystem within TrueForge (`packages/trueforge`). It covers schedule schemas, manifest validation, the unified `IScheduleStore` interface across SQLite and Postgres implementations, the background schedule dispatch loop, the Controller process entrypoint (`controller-main`), and manual immediate execution flows.

---

## 1. Schedule Schemas & Manifest Validation

Schedules bind a cron cadence and a task definition to a specific agent [packages/trueforge/src/db/scheduleStore.ts:38-47](). Every schedule is governed by a `ScheduleManifest` validated via Zod schemas [packages/trueforge/src/schemas/schedule.ts:80-90]().

When a schedule is created or updated, validation ensures that the cron expression is both syntactically and semantically valid [packages/trueforge/src/apis/schedules.ts:151-179](). Specifically, `validateManifest` rejects:
- Cron expressions that fail to produce any future trigger times using `nextTriggerAfter` [packages/trueforge/src/apis/schedules.ts:154-160]().
- Expressions where the minimum interval between ticks falls below `SCHEDULE_MIN_INTERVAL_SECONDS` (`minIntervalSeconds`) [packages/trueforge/src/apis/schedules.ts:163-178](), [packages/trueforge/src/schemas/schedule.ts:8]().

```mermaid
graph TD
  ClientRequest["Client Request"] --> validateManifest["validateManifest()"]
  validateManifest --> nextTriggerAfter["nextTriggerAfter()"]
  validateManifest --> minIntervalSeconds["minIntervalSeconds()"]
  nextTriggerAfter --> CheckTrigger{"Valid Future Trigger?"}
  minIntervalSeconds --> CheckInterval{"Interval >= Min Seconds?"}
  CheckTrigger -->|No| InvalidCronError["InvalidCronError"]
  CheckInterval -->|No| InvalidCronError
  CheckTrigger -->|Yes| Stored["Schedule Stored Successfully"]
  CheckInterval -->|Yes| Stored

  subgraph "Code Entity Space"
    validateManifest["validateManifest() in apis/schedules.ts"]
    nextTriggerAfter["nextTriggerAfter() in runtime/cron.ts"]
    minIntervalSeconds["minIntervalSeconds() in runtime/cron.ts"]
    InvalidCronError["InvalidCronError in schemas/schedule.ts"]
  end
```
*Figure 1: Schedule manifest validation flow connecting API router checks to cron utility functions.*

Sources: `[packages/trueforge/src/apis/schedules.ts:151-179]`, `[packages/trueforge/src/schemas/schedule.ts:1-194]`, `[packages/trueforge/src/db/scheduleStore.ts:38-47]`

---

## 2. ScheduleStore Interface & Implementations

The schedule subsystem persists records using `IScheduleStore`, which manages two tightly coupled tables: `schedule` (one row per cron binding) and `schedule_run` (rows for pending or historical execution runs) [packages/trueforge/src/db/scheduleStore.ts:1-15]().

### Store Architecture & Contract
- **Unified Store**: Because schedule mutations (create, pause, resume, cron update) must atomically reconcile pending runs, both tables share a single store contract (`IScheduleStore`) [packages/trueforge/src/db/scheduleStore.ts:5-10]().
- **Pending Run Synchronization**: When a schedule is active, exactly one `scheduled` run exists at a time, keyed by a unique run name generated via `cronRunName()` [packages/trueforge/src/db/scheduleStore.ts:29-31](). The helper `shouldSyncPendingRun()` determines whether status, cron, or timezone changes require dropping and regenerating the pending run [packages/trueforge/src/db/scheduleStore.ts:222-230]().
- **Database Backends**: Implemented by `SqliteScheduleStore` and `PostgresScheduleStore` [packages/trueforge/src/db/sqlite/schedule-store/SqliteScheduleStore.ts:116](), `[packages/trueforge/src/db/postgres/schedule-store/PostgresScheduleStore.ts:68]`. Postgres utilizes `SELECT … FOR UPDATE` locking via `getScheduleForUpdate()` to prevent concurrent updates during dispatch [packages/trueforge/src/db/postgres/schedule-store/PostgresScheduleStore.ts:120-132]().

```mermaid
graph TD
  IScheduleStore["IScheduleStore"] --> SqliteScheduleStore["SqliteScheduleStore"]
  IScheduleStore --> PostgresScheduleStore["PostgresScheduleStore"]
  SqliteScheduleStore --> SqliteTable["Sqlite schedule & schedule_run tables"]
  PostgresScheduleStore --> PostgresTable["Postgres schedule & schedule_run tables"]
  SqliteScheduleStore --> SyncPending["_syncPendingRun()"]
  PostgresScheduleStore --> SyncPending
  SyncPending --> CronRunName["cronRunName()"]

  subgraph "Code Entity Space"
    IScheduleStore["IScheduleStore in db/scheduleStore.ts"]
    SqliteScheduleStore["SqliteScheduleStore in db/sqlite/schedule-store/SqliteScheduleStore.ts"]
    PostgresScheduleStore["PostgresScheduleStore in db/postgres/schedule-store/PostgresScheduleStore.ts"]
    SyncPending["#syncPendingRun()"]
    CronRunName["cronRunName() in db/scheduleStore.ts"]
  end
```
*Figure 2: IScheduleStore interface inheritance and persistence engine structure.*

Sources: `[packages/trueforge/src/db/scheduleStore.ts:1-297]`, `[packages/trueforge/src/db/sqlite/schedule-store/SqliteScheduleStore.ts:1-436]`, `[packages/trueforge/src/db/postgres/schedule-store/PostgresScheduleStore.ts:1-382]`, `[packages/trueforge/tests/db/scheduleStoreContractSuite.ts:1-903]`

---

## 3. Schedule Dispatch Loop & Controller Process

Scheduled runs are dispatched autonomously by a background polling worker orchestrated by the Controller process.

### Dispatch Flow & Execution
1. **Polling & Listing**: `scheduleDispatchLoop` periodically queries `store.listScheduledRuns({ until: new Date(), limit })` to find runs whose `scheduled_for` instant has arrived [packages/trueforge/tests/unit/controller/scheduleDispatch.test.ts:75-86]().
2. **Transaction Locking**: For each eligible run, the dispatcher opens a transaction using `withTransaction` and locks the schedule record [packages/trueforge/src/apis/schedules.ts:80-84]().
3. **Session & Turn Hand-off**: `startScheduleRun` ensures an agent session exists for the run (getting or creating via an external ID matching the run ID) and initiates a new turn containing the schedule's `task` string [packages/trueforge/src/apis/schedules.ts:92-122](), [packages/trueforge/tests/unit/controller/scheduleDispatch.test.ts:137-164]().
4. **Next Run Generation**: Upon successful dispatch, the run status updates to `triggered`, and a new pending run is computed for the subsequent cron cycle [packages/trueforge/src/db/sqlite/schedule-store/SqliteScheduleStore.ts:1-435]().

### Controller Entrypoint
The background worker compiles into a standalone binary entrypoint (`src/controller-main.ts`) bundled alongside the main HTTP server `src/main.ts` [packages/trueforge/src/config.ts:1-13]().

```mermaid
graph TD
  MainEntry["controller-main.ts"] --> DispatchLoop["scheduleDispatchLoop()"]
  DispatchLoop --> ListRuns["listScheduledRuns()"]
  ListRuns --> DispatchRuns["dispatchScheduledRuns()"]
  DispatchRuns --> Transact["withTransaction()"]
  Transact --> StartRun["startScheduleRun()"]
  StartRun --> GetSession["sessions.getOrCreateByExternalId()"]
  StartRun --> StartTurn["startTurnInProcess()"]

  subgraph "Code Entity Space"
    MainEntry["src/controller-main.ts"]
    DispatchLoop["scheduleDispatchLoop in controller/scheduleDispatch.ts"]
    ListRuns["listScheduledRuns in db/scheduleStore.ts"]
    DispatchRuns["dispatchScheduledRuns in controller/scheduleDispatch.ts"]
    StartRun["startScheduleRun in controller/scheduleDispatch.ts"]
  end
```
*Figure 3: Controller background dispatch loop execution architecture.*

Sources: `[packages/trueforge/src/config.ts:1-13]`, `[packages/trueforge/src/apis/schedules.ts:65-122]`, `[packages/trueforge/tests/unit/controller/scheduleDispatch.test.ts:1-225]`

---

## 4. Manual Runs & API Endpoints

In addition to autonomous cron cadence execution, users with appropriate permissions can trigger schedules immediately outside of their normal timeline [packages/trueforge/src/routes/scheduleRoutes.ts:131-172]().

- **Endpoint**: `POST /api/v1/schedules/runs` [packages/trueforge/src/routes/scheduleRoutes.ts:133]()
- **Behavior**: Uses `manualRunName()` to generate a unique run identifier (`manual-<uuid>`), which bypasses cron slot uniqueness constraints while executing the schedule's task payload immediately [packages/trueforge/src/db/scheduleStore.ts:33-36](), [packages/trueforge/src/routes/scheduleRoutes.ts:135-137]().
- **Authorization**: Handled by creator-only and agent access checks, verifying that the requesting subject created the schedule or holds sufficient permissions [packages/trueforge/src/apis/schedules.ts:181-186]().

Sources: `[packages/trueforge/src/apis/schedules.ts:1-529]`, `[packages/trueforge/src/routes/scheduleRoutes.ts:1-331]`, `[packages/trueforge/src/db/scheduleStore.ts:33-36]`

---

# Page: Authentication & Authorization

# Authentication & Authorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/frontend/src/AuthErrorScreen.tsx](packages/frontend/src/AuthErrorScreen.tsx)
- [packages/frontend/src/authFetch.ts](packages/frontend/src/authFetch.ts)
- [packages/trueforge/src/apis/auth.ts](packages/trueforge/src/apis/auth.ts)
- [packages/trueforge/src/auth/authorizer.ts](packages/trueforge/src/auth/authorizer.ts)
- [packages/trueforge/src/auth/identity.ts](packages/trueforge/src/auth/identity.ts)
- [packages/trueforge/src/frontend.ts](packages/trueforge/src/frontend.ts)
- [packages/trueforge/src/routes/authRoutes.ts](packages/trueforge/src/routes/authRoutes.ts)
- [packages/trueforge/src/schemas/auth.ts](packages/trueforge/src/schemas/auth.ts)
- [packages/trueforge/src/truefoundry/TrueFoundryAuthorizer.ts](packages/trueforge/src/truefoundry/TrueFoundryAuthorizer.ts)
- [packages/trueforge/src/truefoundry/externalLogin.ts](packages/trueforge/src/truefoundry/externalLogin.ts)
- [packages/trueforge/tests/unit/apis/auth.test.ts](packages/trueforge/tests/unit/apis/auth.test.ts)
- [packages/trueforge/tests/unit/auth/identity.test.ts](packages/trueforge/tests/unit/auth/identity.test.ts)
- [packages/trueforge/tests/unit/auth/middleware.test.ts](packages/trueforge/tests/unit/auth/middleware.test.ts)
- [packages/trueforge/tests/unit/frontend.test.ts](packages/trueforge/tests/unit/frontend.test.ts)

</details>



## Purpose & Scope
This page covers the authentication and authorization architecture of TrueForge. It details the OIDC Authorization Code + PKCE flow, identity resolution, role mapping (`admin` vs `user`), JWT claim configuration, the email allowlist subsystem, the agent authorizer framework (`TrueForgeAuthorizer` vs `TrueFoundryAuthorizer`), and Hono-based auth middleware.

---

## Authentication Overview & Modes

TrueForge supports three operational auth modes governed by process configuration (`getTrueForgeAuthMode()`):
1. **Standalone**: Default local mode where no external IdP is required. All requests map to a default administrator context (`STANDALONE_REQUEST_CONTEXT`) with `admin` privileges (`[packages/trueforge/src/auth/identity.ts:29-38]`).
2. **Oidc**: Hosted team mode where users authenticate via an external OpenID Connect provider using cookies and JWT verification.
3. **TrueFoundry**: Enterprise platform integration mode where identity is delegated to the host platform environment (`[packages/trueforge/src/truefoundry/TrueFoundryAuthorizer.ts:46-120]()`).

### Request Context & Identity Resolution

Authenticated requests populate a Hono context variable named `request_context` containing a `RequestContext` object (`[packages/trueforge/src/auth/identity.ts:15-27]()`). The `resolveRequestContext` function retrieves this context or throws an error if authentication middleware failed to execute (`[packages/trueforge/src/auth/identity.ts:48-54]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        Caller["HTTP Request"]
        AuthMiddleware["Auth Middleware"]
        IdentityStore["Identity & Roles Resolver"]
    end

    subgraph "Code Entity Space"
        Req["Request"] --> MW["createAuthMiddleware(authenticator)"]
        MW --> Authenticate["authenticator.authenticate(c)"]
        Authenticate --> Resolve["resolveRequestContext(c)"]
        Resolve --> RC["RequestContext"]
    end

    Caller --> Req
    MW --> IdentityStore
```
**Sources:** [packages/trueforge/src/auth/identity.ts:9-54](), [packages/trueforge/src/auth/middleware.ts:13-18]()

---

## OIDC Authorization Code + PKCE Flow & Routes

TrueForge exposes authentication endpoints mounted under `/api/v1/auth` (`[packages/trueforge/src/apis/auth.ts:45-154]()`). These include `authLoginRoute`, `oAuthCallbackRoute`, `authLogoutRoute`, and `meRoute` (`[packages/trueforge/src/routes/authRoutes.ts:13-81]()`). When OIDC is configured, TrueForge acts as an OIDC relying party using `openid-client`.

### Login & Callback Data Flow

```mermaid
sequenceDiagram
    participant Browser as "Browser"
    participant AuthRouter as "createAuthRouter (packages/trueforge/src/apis/auth.ts)"
    participant OidcModule as "oidc.ts (packages/trueforge/src/auth/oidc.ts)"
    participant IdP as "OIDC Provider"

    Browser->>AuthRouter: "GET /api/v1/auth/login"
    AuthRouter->>OidcModule: "buildLoginAuthorization()"
    Note over OidcModule: "Generates PKCE code_verifier & state"
    OidcModule-->>Browser: "302 Redirect to /authorize"
    
    Browser->>IdP: "User authenticates"
    IdP-->>Browser: "302 Redirect to /api/v1/auth/callback?code=..."
    
    Browser->>AuthRouter: "GET /api/v1/auth/callback"
    AuthRouter->>OidcModule: "exchangeAuthorizationCode()"
    Note over OidcModule: "Validates state, PKCE & exchanges code"
    OidcModule-->>Browser: "302 Redirect to safeReturnTo()"
```
**Sources:** [packages/trueforge/src/apis/auth.ts:52-128](), [packages/trueforge/src/routes/authRoutes.ts:13-57]()

---

## Identity & Role Mapping

Identity claims extracted from verified ID tokens are mapped into application roles via claim parsing (`[packages/trueforge/src/auth/identity.ts:64-78]()`).

* **Roles & Admin Status**: `hasAdminRole` determines if the caller possesses administrator privileges based on the active authentication mode (`[packages/trueforge/src/auth/identity.ts:64-78]()`). In standalone mode, `roles` must include `admin` (`[packages/trueforge/src/auth/identity.ts:13-36]()`).

```mermaid
graph TD
    subgraph "Natural Language Space"
        Token["Verified ID Token"]
        RoleParser["Role Extractor"]
        AdminEvaluator["Admin Check"]
    end

    subgraph "Code Entity Space"
        Claims["IdTokenClaims"] --> RoleCheck["requestContext.roles"]
        RoleCheck --> AdminCheck["hasAdminRole(requestContext)"]
        AdminCheck --> ModeSwitch["getTrueForgeAuthMode()"]
    end

    Token --> Claims
    RoleParser --> RoleCheck
    AdminEvaluator --> AdminCheck
```
**Sources:** [packages/trueforge/src/auth/identity.ts:13-78](), [packages/trueforge/src/schemas/auth.ts:28-52]()

---

## Email Allowlist Subsystem

To restrict logins to approved addresses or domains, TrueForge provides an email allowlist check via configured parameters (`OIDC_ALLOWED_EMAILS`).
* **Enforcement**: Unapproved email addresses throw an authentication or allowlist error resulting in a failed login redirection (`packages/trueforge/src/apis/auth.ts:99-105`).

**Sources:** [packages/trueforge/src/apis/auth.ts:99-105]()

---

## Authorization & Agent Authorizers

TrueForge provides an `Authorizer` interface (`[packages/trueforge/src/auth/authorizer.ts:28-32]`) implemented differently depending on deployment mode:
1. **`TrueForgeAuthorizer`**: Used in Standalone and OIDC modes where agents are tenant-local. Read and use actions are unconstrained, while manage and delete actions are restricted to the creator (`[packages/trueforge/src/auth/authorizer.ts:35-45]()`).
2. **`TrueFoundryAuthorizer`**: Delegates permission checks to the TrueFoundry host platform via `TrueFoundryServiceFoundryServerClient` (`[packages/trueforge/src/truefoundry/TrueFoundryAuthorizer.ts:46-120]()`).

**Sources:** [packages/trueforge/src/auth/authorizer.ts:28-85](), [packages/trueforge/src/truefoundry/TrueFoundryAuthorizer.ts:46-120]()

---

## Auth Middleware & Browser Integration

The Hono application secures backend routes using middleware factories. On HTTP `401 Unauthorized` responses, client-side wrappers such as `createAuthAwareFetch` handle automatic redirection to the login entrypoint (`[packages/frontend/src/authFetch.ts:23-43]()`).

**Sources:** [packages/frontend/src/authFetch.ts:23-43](), [packages/trueforge/src/apis/auth.ts:136-151]()

---

# Page: Database Layer & Migrations

# Database Layer & Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/trueforge/src/db/agentStore.ts](packages/trueforge/src/db/agentStore.ts)
- [packages/trueforge/src/db/gitSkillMounts.ts](packages/trueforge/src/db/gitSkillMounts.ts)
- [packages/trueforge/src/db/indexes.ts](packages/trueforge/src/db/indexes.ts)
- [packages/trueforge/src/db/migratePostgres.ts](packages/trueforge/src/db/migratePostgres.ts)
- [packages/trueforge/src/db/postgres/AGENTS.md](packages/trueforge/src/db/postgres/AGENTS.md)
- [packages/trueforge/src/db/postgres/agent-store/PostgresAgentStore.ts](packages/trueforge/src/db/postgres/agent-store/PostgresAgentStore.ts)
- [packages/trueforge/src/db/postgres/client.ts](packages/trueforge/src/db/postgres/client.ts)
- [packages/trueforge/src/db/postgres/schema.ts](packages/trueforge/src/db/postgres/schema.ts)
- [packages/trueforge/src/db/postgres/skill-store/PostgresSkillStore.ts](packages/trueforge/src/db/postgres/skill-store/PostgresSkillStore.ts)
- [packages/trueforge/src/db/postgres/types.ts](packages/trueforge/src/db/postgres/types.ts)
- [packages/trueforge/src/db/skillStore.ts](packages/trueforge/src/db/skillStore.ts)
- [packages/trueforge/src/db/sqlite/agent-store/SqliteAgentStore.ts](packages/trueforge/src/db/sqlite/agent-store/SqliteAgentStore.ts)
- [packages/trueforge/src/db/sqlite/skill-store/SqliteSkillStore.ts](packages/trueforge/src/db/sqlite/skill-store/SqliteSkillStore.ts)
- [packages/trueforge/src/db/sqlite/types.ts](packages/trueforge/src/db/sqlite/types.ts)
- [packages/trueforge/src/truefoundry/mapSfyAgentSkills.ts](packages/trueforge/src/truefoundry/mapSfyAgentSkills.ts)
- [packages/trueforge/tests/db/agentStoreContractSuite.ts](packages/trueforge/tests/db/agentStoreContractSuite.ts)
- [packages/trueforge/tests/db/postgres/client.test.ts](packages/trueforge/tests/db/postgres/client.test.ts)
- [packages/trueforge/tests/db/scheduleDispatchContractSuite.ts](packages/trueforge/tests/db/scheduleDispatchContractSuite.ts)
- [packages/trueforge/tests/db/skillStoreContractSuite.ts](packages/trueforge/tests/db/skillStoreContractSuite.ts)
- [packages/trueforge/tests/unit/apis/skills.test.ts](packages/trueforge/tests/unit/apis/skills.test.ts)
- [packages/trueforge/tests/unit/runtime/sessionResources.test.ts](packages/trueforge/tests/unit/runtime/sessionResources.test.ts)

</details>



This page explains the Kysely-based database abstraction layer in TrueForge (`packages/trueforge/src/db/`), covering both SQLite and Postgres store implementations, migration strategies, database indexes, and data schemas for agents, sessions, tokens, and schedules.

Sources: `[packages/trueforge/src/db/sqlite/types.ts:1-7]()`, `[packages/trueforge/src/db/postgres/types.ts:1-4]()`

## Architecture & Store Abstraction

TrueForge decouples the core agent runtime from the underlying database through a set of TypeScript interfaces. This allows `trueforge-core` to remain agnostic of the specific SQL dialect or connection pooling logic.

### Persistence Topology
The persistence layer is initialized based on the `STANDALONE` environment variable:
* **Standalone Mode (`STANDALONE=true`)**: Uses **SQLite** for zero-config local storage, defaulting to an OS-standard data directory `[packages/trueforge/src/config.ts:162-169]()`.
* **Distributed Mode (`STANDALONE=false`)**: Uses **Postgres** for multi-replica scalability, requiring a `REDIS_URL` for cross-process coordination `[packages/trueforge/src/config.ts:182-188]()`.

### Code Entity Space to Persistence Layer

**Diagram: Store Implementation Mapping**
```mermaid
graph TD
    subgraph "Core Interface Space"
        ISessionStore["ISessionStore"]
        IAgentStore["IAgentStore"]
        ISkillStore["ISkillStore"]
        IScheduleStore["IScheduleStore"]
    end

    subgraph "SQLite Implementation Space"
        SqliteSS["SqliteSessionStore"]
        SqliteAS["SqliteAgentStore"]
        SqliteSkS["SqliteSkillStore"]
        SqliteSchS["SqliteScheduleStore"]
    end

    subgraph "Postgres Implementation Space"
        PostgresSS["PostgresSessionStore"]
        PostgresAS["PostgresAgentStore"]
        PostgresSkS["PostgresSkillStore"]
        PostgresSchS["PostgresScheduleStore"]
    end

    ISessionStore --> SqliteSS
    ISessionStore --> PostgresSS
    IAgentStore --> SqliteAS
    IAgentStore --> PostgresAS
    ISkillStore --> SqliteSkS
    ISkillStore --> PostgresSkS
    IScheduleStore --> SqliteSchS
    IScheduleStore --> PostgresSchS

    SqliteSS -.-> |"Uses"| SqliteDB["Kysely<Database>"]
    PostgresSS -.-> |"Uses"| PostgresDB["Kysely<Database>"]
```
Sources: `[packages/trueforge/src/db/sqlite/types.ts:55-207]()`, `[packages/trueforge/src/db/sqlite/agent-store/SqliteAgentStore.ts:58-63]()`, `[packages/trueforge/src/db/postgres/agent-store/PostgresAgentStore.ts:55-60]()`, `[packages/trueforge/src/db/sqlite/skill-store/SqliteSkillStore.ts:29-34]()`

## Migration Strategy

TrueForge manages schema evolution differently depending on the deployment mode to balance developer ergonomics with production safety. Migrations are written as Kysely migration scripts, such as adding the optional agent `external_id` column with a tenant-scoped partial unique index `[packages/trueforge/src/db/postgres/migrations/20260902_000002_agent_external_id.ts:8-16]()`, `[packages/trueforge/src/db/sqlite/migrations/20260902_000002_agent_external_id.ts:8-17]()`.

| Feature | SQLite (Standalone) | Postgres (Distributed) |
| :--- | :--- | :--- |
| **Trigger** | Automatic on server boot | CLI command (`trueforge migrate`) |
| **Mechanism** | `migrateSqliteToLatest` | `migrateToLatest` (Postgres) |
| **Implementation** | Kysely Migrator | Kysely Migrator |
| **Safety** | Optimized for single-process | Supports concurrent replica boots |

In standalone mode, the server calls `migrateSqliteToLatest(db)` during the startup sequence before the HTTP listener starts `[packages/trueforge/src/main.ts:115-116]()`. For Postgres, migrations are handled as a pre-deployment step in CI/CD or via a Kubernetes `Job` `[packages/trueforge/src/main.ts:148-151]()`.

Sources: `[packages/trueforge/src/main.ts:85-131]()`, `[packages/trueforge/src/db/postgres/migrations/20260902_000002_agent_external_id.ts:8-16]()`, `[packages/trueforge/src/db/sqlite/migrations/20260902_000002_agent_external_id.ts:8-17]()`

## Data Flow: Session & Turn Persistence

The `ISessionStore` handles the complex lifecycle of an agent session, including branching threads and incremental context updates.

### Turn Lifecycle Logic
1. **Fencing**: The store checks if the `last_turn_id` in the `session` table is terminal. If the previous turn is still `running`, it throws a `PreviousTurnRunningError` `[packages/trueforge/src/db/sqlite/session-store/queries/turns.ts:134-140]()`. In Postgres, this is enforced using a `FOR SHARE` lock in a `turnRunningFence` CTE `[packages/trueforge/src/db/postgres/session-store/queries/turns.ts:131-139]()`.
2. **Snapshotting**: Every turn includes a `TurnSnapshot` which represents the complete state of all threads, MCP server configurations, and sandbox metadata `[packages/trueforge-core/src/agent-session/store/ISessionStore.ts:1-10]()`.
3. **Context Appends**: The store supports `appendToThreadContext` to efficiently persist new messages to the `turn_thread_context` table `[packages/trueforge/src/db/sqlite/session-store/queries/turns.ts:63-67]()`.

**Diagram: Turn Persistence Data Flow**
```mermaid
sequenceDiagram
    participant A as AgentThreadOrchestrator
    participant S as ISessionStore
    participant DB as SQL Database

    A->>S: createTurn(session_id, input)
    S->>DB: SELECT state FROM turn WHERE turn_id = last_turn_id
    alt Previous Turn Running
        DB-->>S: status: "running"
        S-->>A: throw PreviousTurnRunningError
    else Previous Turn Terminal
        S->>DB: INSERT INTO turn (session_id, state: "running")
        S->>DB: UPDATE session SET last_turn_id = new_id
        S-->>A: Success
    end

    loop During Execution
        A->>S: appendToThreadContext(messages)
        S->>DB: INSERT INTO turn_thread_context (pos, content)
    end

    A->>S: updateTurnState(status: "done")
    S->>DB: UPDATE turn SET state = "done", checkpoint = snapshot
```
Sources: `[packages/trueforge/src/db/sqlite/session-store/queries/turns.ts:112-164]()`, `[packages/trueforge/src/db/postgres/session-store/queries/turns.ts:131-154]()`

## Schema Overviews & Store Implementations

### Agent Store (`IAgentStore`)
Configured agents are managed via `SqliteAgentStore` and `PostgresAgentStore` implementing `IAgentStore` `[packages/trueforge/src/db/agentStore.ts:106-122]`, `[packages/trueforge/src/db/sqlite/agent-store/SqliteAgentStore.ts:58-63]`, `[packages/trueforge/src/db/postgres/agent-store/PostgresAgentStore.ts:55-60]()`. They enforce unique constraints on agent name and `external_id` (using partial unique index `AGENT_EXTERNAL_ID_UQ`) `[packages/trueforge/src/db/indexes.ts:13-14]()`, throwing `AgentNameConflictError` or `AgentExternalIdConflictError` on collision `[packages/trueforge/src/db/agentStore.ts:81-104]()`.

### Skill Store (`ISkillStore`)
Configured skills are managed via `SqliteSkillStore` and `PostgresSkillStore` implementing `ISkillStore` `[packages/trueforge/src/db/skillStore.ts]`, `[packages/trueforge/src/db/sqlite/skill-store/SqliteSkillStore.ts:29-35]()`. They handle Git skill validation (`validateGitAgentSkills`, `resolveGitTurnSkills`) and throw `SkillNameConflictError` on unique name collisions within a tenant `[packages/trueforge/src/db/gitSkillMounts.ts:7-37]`, `[packages/trueforge/src/db/sqlite/skill-store/SqliteSkillStore.ts:64-66]()`.

### Core Database Tables & Indexes
The persistence layer defines structured schemas across both backends:
* **`session`**: Primary key `session_id`, with index `SESSION_EXTERNAL_ID_UQ`, `SESSION_CREATED_BY_SUBJECT_ID_IDX`, and `SESSION_SOURCE_IDX` `[packages/trueforge/src/db/indexes.ts:1-12]()`.
* **`turn`**: Primary key `(session_id, turn_id)`, with `turn_list_idx` `[packages/trueforge/src/db/sqlite/types.ts:92-107]()`.
* **`turn_thread` & `turn_thread_context`**: Manages thread states and ordered message append logs `[packages/trueforge/src/db/sqlite/types.ts:114-135]()`.
* **`agent`**: Primary key `id`, unique `(tenant_id, name)` and partial unique `AGENT_EXTERNAL_ID_UQ` `[packages/trueforge/src/db/indexes.ts:13-14]()`.
* **`skill`**: Primary key `(tenant_id, name)` storing `SkillManifest` documents `[packages/trueforge/src/db/sqlite/types.ts:192-200]()`.
* **`schedule` & `schedule_run`**: Backs cron execution and schedule management with indexes like `SCHEDULE_AGENT_ID_IDX` and `SCHEDULE_CREATED_BY_SUBJECT_ID_IDX` `[packages/trueforge/src/db/indexes.ts:22-29]()`.

Sources: `[packages/trueforge/src/db/agentStore.ts:1-122]`, `[packages/trueforge/src/db/gitSkillMounts.ts:1-37]`, `[packages/trueforge/src/db/indexes.ts:1-30]`, `[packages/trueforge/src/db/sqlite/types.ts:55-207]`

## Contract Testing

Parity between SQLite and Postgres store implementations is verified via backend-agnostic test suites such as `runAgentStoreContractSuite` and `runScheduleDispatchContractSuite` `[packages/trueforge/tests/db/agentStoreContractSuite.ts:26-51]`, `[packages/trueforge/tests/db/scheduleDispatchContractSuite.ts:60-64]()`. These test suites execute identical assertions against fresh store instances for each backend, ensuring uniform exception handling (e.g. conflict errors), unique constraints, and transactional isolation.

Sources: `[packages/trueforge/tests/db/agentStoreContractSuite.ts:1-51]`, `[packages/trueforge/tests/db/scheduleDispatchContractSuite.ts:60-134]()`

---

# Page: Catalog System

# Catalog System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/add-sandbox.png](docs/images/add-sandbox.png)
- [docs/images/add-skill.png](docs/images/add-skill.png)
- [docs/images/subagents.png](docs/images/subagents.png)
- [docs/ui-sdk/reference/catalog.mdx](docs/ui-sdk/reference/catalog.mdx)
- [packages/trueforge/src/routes/catalogRoutes.ts](packages/trueforge/src/routes/catalogRoutes.ts)
- [packages/trueforge/src/routes/modelProviderRoutes.ts](packages/trueforge/src/routes/modelProviderRoutes.ts)
- [packages/trueforge/src/routes/modelRoutes.ts](packages/trueforge/src/routes/modelRoutes.ts)
- [packages/trueforge/src/routes/sandboxProviderRoutes.ts](packages/trueforge/src/routes/sandboxProviderRoutes.ts)
- [packages/trueforge/src/routes/skillRoutes.ts](packages/trueforge/src/routes/skillRoutes.ts)
- [packages/trueforge/src/routes/turnRoutes.ts](packages/trueforge/src/routes/turnRoutes.ts)

</details>



The Catalog System provides a discovery layer for the various components that power TrueForge agents: Models, MCP Servers, Skills, and Sandbox Providers. These catalogs serve as a curated set of presets that administrators can use to configure platform operational capabilities [packages/trueforge/src/routes/catalogRoutes.ts:1-4]().

## Overview and Purpose

TrueForge distinguishes between **Catalogs** (read-only discovery presets) and **Settings** (tenant-configured instances). The catalog system provides:
- **Discovery**: Users can browse supported model providers, MCP tools, and skill templates [packages/trueforge/src/routes/catalogRoutes.ts:18-20]().
- **Default Configurations**: Providing structured presets for complex components like context window sizes, reasoning effort parameters [packages/trueforge/tests/unit/apis/modelProviders.test.ts:137-148](), and authentication manifests.
- **Ease of Setup**: Administrators can inspect a catalog entry and provision active database stores via `PUT /settings` routes [packages/trueforge/src/routes/catalogRoutes.ts:39-40]().

### Catalog Types

| Catalog Type | Description | Key Code Entity |
| :--- | :--- | :--- |
| **Model Catalog** | Presets for OpenAI, Anthropic, Gemini, etc., including custom provider sentinels | `ModelCatalog` [packages/trueforge/tests/unit/apis/mcpServers.test.ts:118-118]() |
| **MCP Catalog** | Pre-defined Model Context Protocol server connectors | `McpCatalog` [packages/trueforge/tests/unit/apis/mcpServers.test.ts:119-119]() |
| **Skill Catalog** | Git-backed instruction packs (`SKILL.md`) and templates | `SkillCatalog` [packages/trueforge/tests/unit/apis/mcpServers.test.ts:120-120]() |
| **Sandbox Catalog** | Available code execution environments (e.g., Daytona) | `SandboxCatalog` [packages/trueforge/tests/unit/apis/mcpServers.test.ts:121-121]() |

Sources: `packages/trueforge/src/routes/catalogRoutes.ts:13-94](), [packages/trueforge/tests/unit/apis/mcpServers.test.ts:118-121]()

---

## Architecture and Data Flow

Catalogs load static YAML definitions at server startup, embedding them into the Hono server runtime [packages/trueforge/tests/unit/apis/mcpServers.test.ts:118-121](). This ensures that the platform always provides base capabilities without requiring external database population.

### Discovery to Configuration Flow

The following diagram bridges the Natural Language Space (UI / discovery requests) to the Code Entity Space (server routes and catalog classes).

**Catalog Discovery Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace[UI/Discovery]"
        A["BrowseModelPresets"]
        B["BrowseSkillLibrary"]
    end

    subgraph "CodeEntitySpace[ServerRuntime]"
        C["listModelProviderCatalogRoute"]
        D["listSkillCatalogRoute"]
        E["ModelCatalog"]
        F["SkillCatalog"]
        G["SqliteModelProviderStore"]
        H["SqliteSkillStore"]
    end

    A -->|"GET /api/v1/catalogs/model-providers"| C
    B -->|"GET /api/v1/catalogs/skills"| D
    
    C -.-> E
    D -.-> F

    subgraph "ConfigurationAction"
        I["AdminActionAddToSettings"]
    end

    I -->|"PUT /api/v1/settings/model-providers"| G
    I -->|"POST /api/v1/settings/skills"| H
```
Sources: `packages/trueforge/src/routes/catalogRoutes.ts:13-73](), [packages/trueforge/src/routes/modelProviderRoutes.ts:41-72](), [packages/trueforge/src/routes/skillRoutes.ts:63-91]()

---

## Implementation Details

### Server Dependency Injection
The Hono application initializes catalog instances at boot and passes them to `createCatalogRouter` [packages/trueforge/tests/unit/apis/mcpServers.test.ts:118-121](). These routers expose read-only endpoints accessible to any authenticated session [packages/trueforge/src/routes/catalogRoutes.ts:1-4]().

### API Route Structure
Catalogs are mounted under the `/api/v1/catalogs` prefix, separating public discovery views from admin-restricted `/settings` modifications [packages/trueforge/src/routes/catalogRoutes.ts:1-4]().

| Route | Handler Function | Purpose |
| :--- | :--- | :--- |
| `GET /model-providers` | `listModelProviderCatalogRoute` | Returns presets like `openai`, `anthropic`, and custom sentinels [packages/trueforge/src/routes/catalogRoutes.ts:13-33]() |
| `GET /mcp-servers` | `listMcpServerCatalogRoute` | Returns MCP server presets [packages/trueforge/src/routes/catalogRoutes.ts:35-53]() |
| `GET /skills` | `listSkillCatalogRoute` | Returns git-backed skill templates [packages/trueforge/src/routes/catalogRoutes.ts:55-73]() |
| `GET /sandbox-providers` | `listSandboxProviderCatalogRoute` | Returns execution environment presets [packages/trueforge/src/routes/sandboxProviderRoutes.ts:1-29]() |

Sources: `packages/trueforge/src/routes/catalogRoutes.ts:13-94](), [packages/trueforge/src/routes/sandboxProviderRoutes.ts:1-29]()

---

## Catalog Components

### Model Catalog
The Model Catalog defines provider presets (e.g., Anthropic, OpenAI) along with reasoning effort metadata (`supported_reasoning_efforts`) and context windows [packages/trueforge/tests/unit/apis/modelProviders.test.ts:137-149](). When fetched via `GET /catalogs/model-providers`, it appends a `custom` sentinel to allow arbitrary endpoints [packages/trueforge/tests/unit/apis/modelProviders.test.ts:145-148]().

### Skill Catalog
The Skill Catalog lists predefined git-backed skill packages [packages/trueforge/src/routes/catalogRoutes.ts:55-73](). Users can select a catalog skill (`SelectRegistrySkillRequest`) which preserves a `catalogId`, or import a repository directly (`ImportGithubSkillRequest`) [docs/ui-sdk/reference/catalog.mdx:139-172]().

### MCP Catalog
The MCP Catalog facilitates discovery of Model Context Protocol server connectors [packages/trueforge/src/routes/catalogRoutes.ts:35-53](). Configured entries may utilize dynamic client registration (`dcr`), header authentication, or no authentication [docs/ui-sdk/reference/catalog.mdx:77-137]().

### Component Relationship Diagram
This diagram links the catalog system to active database stores and agent execution modules within the Code Entity Space.

**Runtime Entity Mapping**
```mermaid
graph LR
    subgraph "CatalogSystem[Presets]"
        MC["ModelCatalog"]
        SKC["SkillCatalog"]
        SCPC["SandboxCatalog"]
    end

    subgraph "RuntimeStores[ActiveConfig]"
        MPS["SqliteModelProviderStore"]
        SS["SqliteSkillStore"]
        SPS["SqliteSandboxProviderStore"]
    end

    subgraph "AgentExecutionRuntime"
        AT["AgentThread"]
        SB["SandboxProvider"]
        LLM["ILLM"]
    end

    MC -->|"Configured in"| MPS
    SKC -->|"Configured in"| SS
    SCPC -->|"Configured in"| SPS

    MPS -->|"Instantiates"| LLM
    SS -->|"Mounted in"| SB
    SPS -->|"Provides"| SB
    LLM -->|"Used by"| AT
    SB -->|"Used by"| AT
```
Sources: `packages/trueforge/tests/unit/apis/mcpServers.test.ts:118-121](), [packages/trueforge/tests/unit/apis/modelProviders.test.ts:93-112]()

---

## SDK Integration
The `trueforge-sdk` exposes generated Fern-based clients to consume catalog endpoints programmatically [packages/trueforge/src/routes/catalogRoutes.ts:21-83]().

- `client.catalogs.modelProviders.list()` [packages/trueforge/src/routes/catalogRoutes.ts:21-22]()
- `client.catalogs.mcpServers.list()` [packages/trueforge/src/routes/catalogRoutes.ts:41-42]()
- `client.catalogs.skills.list()` [packages/trueforge/src/routes/catalogRoutes.ts:61-62]()
- `client.catalogs.sandboxProviders.list()` [packages/trueforge/src/routes/catalogRoutes.ts:82-83]()

Sources: `packages/trueforge/src/routes/catalogRoutes.ts:21-94]()

---

# Page: Redis Peering & Multi-Replica Runtime

# Redis Peering & Multi-Replica Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/trueforge-core/src/core/index.ts](packages/trueforge-core/src/core/index.ts)
- [packages/trueforge-core/src/core/redisKeys.ts](packages/trueforge-core/src/core/redisKeys.ts)
- [packages/trueforge-core/src/request-reply/executor.ts](packages/trueforge-core/src/request-reply/executor.ts)
- [packages/trueforge-core/src/request-reply/utils.ts](packages/trueforge-core/src/request-reply/utils.ts)
- [packages/trueforge-core/tests/core/redisKeys.test.ts](packages/trueforge-core/tests/core/redisKeys.test.ts)
- [packages/trueforge/scripts/write-openapi.ts](packages/trueforge/scripts/write-openapi.ts)
- [packages/trueforge/src/apis/agentImport.ts](packages/trueforge/src/apis/agentImport.ts)
- [packages/trueforge/src/app.ts](packages/trueforge/src/app.ts)
- [packages/trueforge/src/auth/middleware.ts](packages/trueforge/src/auth/middleware.ts)
- [packages/trueforge/src/db/postgres/session-store/PostgresSessionStore.ts](packages/trueforge/src/db/postgres/session-store/PostgresSessionStore.ts)
- [packages/trueforge/src/db/postgres/sqlExpressions.ts](packages/trueforge/src/db/postgres/sqlExpressions.ts)
- [packages/trueforge/src/main.ts](packages/trueforge/src/main.ts)
- [packages/trueforge/src/truefoundry/TrueFoundryAgentStore.ts](packages/trueforge/src/truefoundry/TrueFoundryAgentStore.ts)
- [packages/trueforge/src/truefoundry/TrueFoundryServiceFoundryServerClient.ts](packages/trueforge/src/truefoundry/TrueFoundryServiceFoundryServerClient.ts)
- [packages/trueforge/tests/unit/truefoundry/TrueFoundryAgentStore.test.ts](packages/trueforge/tests/unit/truefoundry/TrueFoundryAgentStore.test.ts)

</details>



TrueForge supports two primary deployment topologies: **Local Mode** (`STANDALONE=true`, single process, SQLite) and **Hosted Mode** (`STANDALONE=false`, multi-replica, Postgres + Redis) [packages/trueforge/src/main.ts:6-10](). In Hosted Mode, Redis acts as the communication backbone enabling multiple server replicas to coordinate agent execution, manage cross-replica turn cancellations, and handle real-time event streaming.

Sources: [packages/trueforge/src/main.ts:6-10]()

## Overview of Peering Infrastructure

When deployed in hosted mode, the server initializes a Redis client (`RedisClientType`) to coordinate distributed state [packages/trueforge/src/main.ts:56](). This infrastructure is utilized for:
1.  **Cross-Replica Turn Cancellation**: Aborting an agent execution loop running on Replica A via an RPC request routed from Replica B.
2.  **SSE Stream Handoff**: Forwarding streaming turn events across replicas so clients can receive Server-Sent Events regardless of which node executes the turn.
3.  **Active Turn Registry**: Tracking which executor process holds the active lock for a session's execution loop via `ActiveTurnRegistry` [packages/trueforge/src/main.ts:87]().
4.  **Event Subscription Registry**: Managing event listeners and pub/sub distribution via `EventSubscriptionRegistry` [packages/trueforge/src/main.ts:88]().

### System Topology & Code Entity Mapping

The following diagram maps high-level multi-replica operations directly to the concrete TypeScript classes and functions handling distributed coordination.

```mermaid
graph TD
    subgraph "ReplicaAExecutor"
        A1["ActiveTurnRegistry"]
        A2["EventSubscriptionRegistry"]
        A3["cancelSessionTurnPeerHandler"]
    end

    subgraph "ReplicaBGateway"
        B1["createSessionsRouter"]
        B2["RequestReplyRouter"]
        B3["cancelSessionTurn"]
    end

    subgraph "RedisBackplane"
        R1["RedisClientType"]
        R2["PubSubChannel"]
        R3["RequestReplyRPC"]
    end

    B1 -->|"POST /cancel"| B3
    B3 -->|"redisRequest"| R3
    R3 -->|"Deliver RPC"| A3
    A3 -->|"cancelIfRunning"| A1
    A1 -->|"State Abort"| AgentLoop["AgentThreadOrchestrator"]
    AgentLoop -->|"emit"| A2
    A2 -->|"PUBLISH"| R2
    R2 -->|"SUBSCRIBE"| B2
    B2 -->|"streamSSE"| Client["ClientSDK"]
```
Sources: [packages/trueforge/src/main.ts:56](), [packages/trueforge/src/main.ts:87-88]()

## Peering ID Scheme & Executor Routing

Each TrueForge replica generates or is assigned a unique `EXECUTOR_ID` upon startup. In standalone mode, this defaults to local execution. 

*   **Turn ID Minting**: When a new turn is created, `mintPeeredTurnId()` embeds the `EXECUTOR_ID` directly into the turn identifier.
*   **Targeted Routing**: `executorFromTurnId()` parses the turn identifier to extract the owning executor's ID. If a cancellation or status check arrives at a different replica, the router inspects the turn ID and forwards the signal to the exact node currently running the `AgentThread` execution loop.

Sources: [packages/trueforge/src/main.ts:6-10]()

## Active Turn Registry & Heartbeats

To prevent race conditions where multiple replicas attempt to execute turns against the same session concurrently, TrueForge relies on `ActiveTurnRegistry` [packages/trueforge/src/main.ts:87]().

*   **Registration**: When a turn begins execution, it registers its execution context locally and registers state in Redis.
*   **Barge-in Handling**: If a new turn request arrives for a session that already has an active execution context, the system locates the owning replica and invokes cancellation routines.
*   **Expiration**: Keys and active locks utilize TTL-based expiration to prevent orphaned execution locks if an executor crashes abruptly.

Sources: [packages/trueforge/src/main.ts:87]()

## Cross-Replica Cancellation & RPC

When an API request targets a turn owned by a peer replica, TrueForge uses a request-reply RPC pattern over Redis, managed via `RequestReplyRouter` and `RequestReplyExecutor` [packages/trueforge/src/main.ts:54]().

```yaml
# Summary of Redis RPC Configuration Properties
REDIS_REQUEST_REPLY_TIMEOUT_MS: Maximum time to wait for a peer replica's reply
REDIS_REQUEST_REPLY_POLL_INTERVAL_MS: Polling interval when awaiting distributed RPC responses
SESSIONS_CANCEL_PATH: 'sessions/cancel' # Route handled by cancelSessionTurnPeerHandler
```

*   `cancelSessionTurn()` checks if the target turn is local or remote.
*   If remote, it executes `redisRequest()` targeting the owning executor ID over the cancellation path.
*   The receiving peer invokes the peer handler which calls `activeTurns.cancelIfRunning()`.

Sources: [packages/trueforge/src/main.ts:54]()

## SSE Stream Handoff & Event Subscription

Real-time streaming to clients is coordinated across distributed replicas via `EventSubscriptionRegistry` [packages/trueforge/src/main.ts:88]().

### Event Distribution Flow

```mermaid
graph LR
    subgraph "ExecutionReplica"
        A["AgentThread"] -->|"Emits TurnStreamingEvent"| B["EventSubscriptionRegistry"]
    end

    subgraph "RedisBackplane"
        B -->|"PUBLISH"| C["RedisPubSubChannel"]
    end

    subgraph "GatewayReplica"
        C -->|"SUBSCRIBE"| D["EventSubscriptionRegistry"]
        D -->|"streamSSE"| E["HTTPResponseStream"]
    end
```
Sources: [packages/trueforge/src/main.ts:88]()

---

# Page: TrueFoundry Mode & Internal mTLS

# TrueFoundry Mode & Internal mTLS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/trueforge/scripts/write-openapi.ts](packages/trueforge/scripts/write-openapi.ts)
- [packages/trueforge/src/apis/agentImport.ts](packages/trueforge/src/apis/agentImport.ts)
- [packages/trueforge/src/app.ts](packages/trueforge/src/app.ts)
- [packages/trueforge/src/auth/middleware.ts](packages/trueforge/src/auth/middleware.ts)
- [packages/trueforge/src/db/postgres/session-store/PostgresSessionStore.ts](packages/trueforge/src/db/postgres/session-store/PostgresSessionStore.ts)
- [packages/trueforge/src/db/postgres/sqlExpressions.ts](packages/trueforge/src/db/postgres/sqlExpressions.ts)
- [packages/trueforge/src/main.ts](packages/trueforge/src/main.ts)
- [packages/trueforge/src/truefoundry/TrueFoundryAgentStore.ts](packages/trueforge/src/truefoundry/TrueFoundryAgentStore.ts)
- [packages/trueforge/src/truefoundry/TrueFoundryMcpServerStore.ts](packages/trueforge/src/truefoundry/TrueFoundryMcpServerStore.ts)
- [packages/trueforge/src/truefoundry/TrueFoundryModelProviderStore.ts](packages/trueforge/src/truefoundry/TrueFoundryModelProviderStore.ts)
- [packages/trueforge/src/truefoundry/TrueFoundryServiceFoundryServerClient.ts](packages/trueforge/src/truefoundry/TrueFoundryServiceFoundryServerClient.ts)
- [packages/trueforge/src/truefoundry/accessToken.ts](packages/trueforge/src/truefoundry/accessToken.ts)
- [packages/trueforge/tests/unit/truefoundry/TrueFoundryAgentStore.test.ts](packages/trueforge/tests/unit/truefoundry/TrueFoundryAgentStore.test.ts)
- [packages/trueforge/tests/unit/truefoundry/TrueFoundryMcpServerStore.test.ts](packages/trueforge/tests/unit/truefoundry/TrueFoundryMcpServerStore.test.ts)
- [packages/trueforge/tests/unit/truefoundry/accessToken.test.ts](packages/trueforge/tests/unit/truefoundry/accessToken.test.ts)
- [packages/trueforge/tests/unit/truefoundry/externalLogin.test.ts](packages/trueforge/tests/unit/truefoundry/externalLogin.test.ts)
- [packages/trueforge/tests/unit/truefoundry/perServerMcpHeaders.test.ts](packages/trueforge/tests/unit/truefoundry/perServerMcpHeaders.test.ts)

</details>



## Purpose and Scope

This page documents the TrueFoundry ServiceFoundry integration mode of the TrueForge server. When TrueFoundry mode is enabled, TrueForge delegates identity resolution, agent registration, model catalog routing, and MCP server management to an upstream ServiceFoundry control plane. This subsystem comprises `TrueFoundryServiceFoundryServerClient`, `TrueFoundryAuthorizer`, `TrueFoundryAgentStore`, `TrueFoundryMcpServerStore`, per-server MCP header injections, external token vending, and an internal mTLS transport layer.

Sources: `packages/trueforge/src/main.ts:125-136` [], `packages/trueforge/src/truefoundry/TrueFoundryServiceFoundryServerClient.ts:114-137` []

---

## ServiceFoundry Client Architecture

The `TrueFoundryServiceFoundryServerClient` class acts as the centralized HTTP client communicating with the upstream ServiceFoundry server [packages/trueforge/src/truefoundry/TrueFoundryServiceFoundryServerClient.ts:134-165](). It initializes endpoints for model provider integrations, LLM gateway installations, MCP servers, internal TrueForge agents (`/internal/tfg/agents`), session validation (`/v1/session`), permissions authorization (`/v1/authorize/permissions`), and token vending (`/internal/vend-token`) [packages/trueforge/src/truefoundry/TrueFoundryServiceFoundryServerClient.ts:12-21]().

### Key Functions and Methods

| Method | Upstream Route | Description |
| :--- | :--- | :--- |
| `listProviderIntegrations` | `GET v1/provider-integrations` | Paginated listing of model integrations [packages/trueGroup/src/truefoundry/TrueFoundryServiceFoundryServerClient.ts:176-189]() |
| `listMcpServers` | `GET v1/mcp` | Lists and filters upstream MCP servers by name [packages/trueforge/src/truefoundry/TrueFoundryServiceFoundryServerClient.ts:11-30]() |
| `getAgentPermissions` | `GET v1/authorize/permissions` | Retrieves user permissions (`READ_AGENT`, `MANAGE_AGENT`) for external agents [packages/trueforge/src/truefoundry/TrueFoundryServiceFoundryServerClient.ts:20-20]() |
| `putRemoteAgent` | `PUT internal/tfg/agents` | Synchronizes local agent changes to the remote ServiceFoundry agent registry [packages/trueforge/src/truefoundry/TrueFoundryServiceFoundryServerClient.ts:15-15]() |
| `vendToken` | `INTERNAL internal/vend-token` | Vends short-lived execution tokens for agents acting on behalf of users [packages/trueforge/src/truefoundry/TrueFoundryServiceFoundryServerClient.ts:21-21]() |

```mermaid
graph TD
    sub0["Server Startup Main Entrypoint: packages/trueforge/src/main.ts"] -->|"createServiceFoundryServerClient"| sfClient["TrueFoundryServiceFoundryServerClient"]
    sfClient -->|"getSession"| sfServer["ServiceFoundry Control Plane"]
    sfClient -->|"listMcpServers"| sfServer
    sfClient -->|"putRemoteAgent"| sfServer
    sfClient -->|"vendToken"| sfServer

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 1: `TrueFoundryServiceFoundryServerClient` code entity space binding to ServiceFoundry endpoints.*

Sources: `packages/trueforge/src/main.ts:133-142` [], `packages/trueforge/src/truefoundry/TrueFoundryServiceFoundryServerClient.ts:12-22` []

---

## State Synchronization: Agent & MCP Server Stores

TrueFoundry mode replaces local database-centric stores with proxy stores that synchronize persistence with remote ServiceFoundry APIs.

### `TrueFoundryAgentStore`

`TrueFoundryAgentStore` implements `IAgentStore` using a Postgres backend (`PostgresAgentStore`) while maintaining parity with remote ServiceFoundry agents [packages/trueforge/src/truefoundry/TrueFoundryAgentStore.ts:71-87](). 
- **Creation (`createAgent`)**: Inserts a local row with `external_id = null`, invokes `putRemoteAgent`, and updates the local row with the returned `externalId` [packages/trueforge/src/truefoundry/TrueFoundryAgentStore.ts:125-144](). If remote creation fails, rollback/cleanup logic attempts to purge the local entry and remote record [packages/trueforge/src/truefoundry/TrueFoundryAgentStore.ts:145-165]().
- **Updates (`updateAgent`)**: Acquires an advisory lock (`pg_advisory_xact_lock`) via `#withUpdateLock` to prevent concurrent manifest/grant desynchronization before updating the remote agent [packages/trueforge/src/truefoundry/TrueFoundryAgentStore.ts:108-123]().

### `TrueFoundryMcpServerStore`

`TrueFoundryMcpServerStore` implements `IMcpServerWithAuthStore` as a read-only registry proxying upstream MCP servers [packages/trueforge/src/truefoundry/TrueFoundryMcpServerStore.ts:64-87](). Mutating operations (`createServer`, `upsertServer`, `saveClient`) throw managed errors because writes are strictly controlled upstream [packages/trueforge/src/truefoundry/TrueFoundryMcpServerStore.ts:150-182]().

Sources: `packages/trueforge/src/truefoundry/TrueFoundryAgentStore.ts:71-165` [], `packages/trueforge/src/truefoundry/TrueFoundryMcpServerStore.ts:64-182` []

---

## Authorization with `TrueFoundryAuthorizer`

`TrueFoundryAuthorizer` implements the `Authorizer` interface by querying upstream permission checks against ServiceFoundry.

- `listAgentAccess`: Resolves user credentials from `RequestContext`, fetches permissions from `TrueFoundryServiceFoundryServerClient`, and returns an authorized subset filter containing granted IDs.
- `canAccessAgent`: Validates that an agent has a non-null `external_id` and checks whether the permission array includes `READ_AGENT` or `MANAGE_AGENT` depending on the requested `AgentAction`.

```mermaid
graph TD
    req["HTTP RequestContext"] -->|"callerAccessToken"| auth["TrueFoundryAuthorizer"]
    auth -->|"getAgentPermissions"| client["TrueFoundryServiceFoundryServerClient"]
    client -->|"GET v1/authorize/permissions"| sf["ServiceFoundry Control Plane"]
    sf -->|"AgentPermissions"| auth
    auth -->|"allowsAction"| decision["Access Granted / Denied"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Figure 2: `TrueFoundryAuthorizer` permission validation data flow.*

Sources: `packages/trueforge/src/truefoundry/TrueFoundryServiceFoundryServerClient.ts:20-21` []

---

## Per-Server MCP Headers

TrueForge supports attaching specific authentication headers per MCP server using `parsePerServerMcpHeaders` and `resolveInvokeHeaders` [packages/trueforge/src/truefoundry/perServerMcpHeaders.ts]() [packages/trueforge/src/truefoundry/TrueFoundryMcpServerStore.ts:89-117]().

### Implementation Details
- `parsePerServerMcpHeaders`: Parses incoming JSON header configurations mapping server names to custom header objects, ensuring type safety and throwing an `HTTPException` on malformed inputs [packages/trueforge/tests/unit/truefoundry/perServerMcpHeaders.test.ts:71-95]().
- `resolveInvokeHeaders`: Merges static Bearer tokens with server-specific overrides while explicitly stripping any smuggled `Authorization` keys from individual overrides to protect credential boundaries [packages/trueforge/src/truefoundry/TrueFoundryMcpServerStore.ts:89-117]() [packages/trueforge/tests/unit/truefoundry/perServerMcpHeaders.test.ts:97-153]().

Sources: `packages/trueforge/src/truefoundry/perServerMcpHeaders.ts:1-94` [], `packages/trueforge/src/truefoundry/TrueFoundryMcpServerStore.ts:89-117` []

---

## External Login & Token Vending

In TrueFoundry mode, user sessions and token exchanges are managed externally. TrueForge utilizes utility functions in `accessToken.ts` to cache and resolve caller or agent tokens on a per-request basis [packages/trueforge/src/truefoundry/accessToken.ts:1-110]().

- **`agentAccessToken`**: Exchanges user context and agent IDs for a scoped execution token via `vendToken` [packages/trueforge/src/truefoundry/accessToken.ts:46-70]().
- **`accessTokenForRequest`**: Caches vends per request context (`TrueFoundryRequestContext`) so model, MCP, and skill stores share a single token lookup operation during execution turns [packages/trueforge/src/truefoundry/accessToken.ts:87-110]().

Sources: `packages/trueforge/src/truefoundry/accessToken.ts:1-110` []

---

## Internal mTLS Transport

Communication between the TrueForge controller/server and the ServiceFoundry backend is secured via mutual TLS (mTLS) configured via `internalTls.ts`.

- **URL Normalization**: `normalizeInternalTlsUrl` upgrades internal endpoints from `http://` to `https://` when `TRUEFOUNDRY_MTLS_ENABLED` is active.
- **Dispatcher Creation**: `createInternalTlsDispatcher` instantiates an `undici` `Dispatcher` loaded with client certificates from `TRUEFOUNDRY_MTLS_CERTS_DIR`.

Sources: `packages/trueforge/src/truefoundry/TrueFoundryServiceFoundryServerClient.ts:8-8` []

---

# Page: TypeScript SDK (`trueforge-sdk`)

# TypeScript SDK (`trueforge-sdk`)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/fern/openapi/openapi.json](.github/fern/openapi/openapi.json)
- [docs/openapi.json](docs/openapi.json)
- [packages/trueforge-core/CHANGELOG.md](packages/trueforge-core/CHANGELOG.md)
- [packages/trueforge-core/package.json](packages/trueforge-core/package.json)
- [packages/trueforge-sdk/CHANGELOG.md](packages/trueforge-sdk/CHANGELOG.md)
- [packages/trueforge-sdk/package.json](packages/trueforge-sdk/package.json)
- [packages/trueforge-sdk/reference.md](packages/trueforge-sdk/reference.md)
- [packages/trueforge-sdk/src/BaseClient.ts](packages/trueforge-sdk/src/BaseClient.ts)
- [packages/trueforge-sdk/src/version.ts](packages/trueforge-sdk/src/version.ts)
- [packages/trueforge-ui/CHANGELOG.md](packages/trueforge-ui/CHANGELOG.md)
- [packages/trueforge-ui/package.json](packages/trueforge-ui/package.json)
- [packages/trueforge/CHANGELOG.md](packages/trueforge/CHANGELOG.md)
- [packages/trueforge/package.json](packages/trueforge/package.json)

</details>



The `trueforge-sdk` package (`@truefoundry/trueforge-sdk`) provides a type-safe, auto-generated TypeScript client for interacting with the TrueForge server. It serves as the primary client interface for both the frontend applications and external integrations to manage agents, sessions, turns, and real-time streaming execution. The package exports multiple subpath entry points supporting both CommonJS and ES Modules [packages/trueforge-sdk/package.json:1-159]().

As a parent page, this section provides a high-level overview of the SDK architecture, client structure, wire tests, and synchronization pipeline. For deep technical details, refer to the child pages:
- [SDK Client API Reference](#4.1)
- [SDK Generation Pipeline (Fern)](#4.2)

---

## SDK Architecture & Client Structure

The SDK is organized around a central client configuration defined by `BaseClientOptions` and normalized via `normalizeClientOptionsWithAuth` [packages/trueforge-sdk/src/BaseClient.ts:13-107](). It exposes modular resource namespaces mirroring the server's API route groups [packages/trueforge-sdk/package.json:9-134](). These namespaces include `agents`, `sessions`, `auth`, `server`, `mcpServers`, `models`, `schedules`, `skills`, `catalogs`, and `internal` [packages/trueforge-sdk/package.json:47-156](). Each namespace encapsulates client methods that return strongly typed responses backed by auto-generated Zod and TypeScript type definitions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Sess["Session Management"]
        NL_Int["Internal Namespace"]
        NL_Agnt["Agent Configuration"]
    end

    subgraph "Code Entity Space"
        Client["TrueForgeClient"]
        Internal["internal"]
        Sessions["sessions"]
        Agents["agents"]

        Client --> Internal
        Client --> Sessions
        Client --> Agents
    end

    NL_Sess --> Sessions
    NL_Int --> Internal
    NL_Agnt --> Agents
```
**Sources:** [packages/trueforge-sdk/package.json:9-156](), [packages/trueforge-sdk/src/BaseClient.ts:13-107]()

---

## SSE Streaming & Wire Testing

The SDK supports real-time Server-Sent Events (SSE) streaming for agent turns, tool calls, and execution progress. To guarantee robustness against API contracts, the SDK includes automated wire tests utilizing mock server utilities that validate request serialization, query parameter formatting, status code handling, and error mapping (such as `BadRequestError`, `ForbiddenError`, and `NotFoundError`) across all resource clients [packages/trueforge-sdk/src/BaseClient.ts:34-49]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Test["API Wire Verification"]
        NL_Auth["Authentication Headers"]
    end

    subgraph "Code Entity Space"
        BaseClient["BaseClientOptions"]
        NormalizeAuth["normalizeClientOptionsWithAuth"]
        BearerAuth["BearerAuthProvider"]

        BaseClient --> NormalizeAuth
        NormalizeAuth --> BearerAuth
    end

    NL_Test --> BaseClient
    NL_Auth --> BearerAuth
```
**Sources:** [packages/trueforge-sdk/src/BaseClient.ts:3-116]()

---

## Synchronization Pipeline & Versioning

The `trueforge-sdk` package is strictly derived from the server's OpenAPI specifications (`openapi.json`) using Fern. Because the SDK is entirely auto-generated, manual edits to files under the source directories are strictly prohibited. Updates to the server routes or core Zod schemas require regenerating the OpenAPI spec and running the SDK generation pipeline to maintain schema alignment. The current package version is tracked via `SDK_VERSION` [packages/trueforge-sdk/src/version.ts:1-1]().

For details on the automation scripts and CI triggers, see [SDK Generation Pipeline (Fern)](#4.2).

**Sources:** [.github/fern/openapi/openapi.json:1-10](), [packages/trueforge-sdk/src/version.ts:1-1]()

---

## Child Pages

*   **[SDK Client API Reference](#4.1)** — Detailed documentation of the client class, all resource namespaces, streaming helpers, and event types.
*   **[SDK Generation Pipeline (Fern)](#4.2)** — Explanation of the OpenAPI-first workflow, generation scripts, Fern configuration, and CI automation.

---

# Page: SDK Client API Reference

# SDK Client API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/fern/openapi/openapi.json](.github/fern/openapi/openapi.json)
- [docs/openapi.json](docs/openapi.json)
- [packages/trueforge-sdk/reference.md](packages/trueforge-sdk/reference.md)
- [packages/trueforge-sdk/src/api/resources/internal/client/Client.ts](packages/trueforge-sdk/src/api/resources/internal/client/Client.ts)
- [packages/trueforge-sdk/src/api/resources/internal/resources/metrics/client/Client.ts](packages/trueforge-sdk/src/api/resources/internal/resources/metrics/client/Client.ts)
- [packages/trueforge-sdk/src/api/resources/internal/resources/sessions/client/Client.ts](packages/trueforge-sdk/src/api/resources/internal/resources/sessions/client/Client.ts)
- [packages/trueforge-sdk/src/api/types/ListScheduleRunsResponse.ts](packages/trueforge-sdk/src/api/types/ListScheduleRunsResponse.ts)
- [packages/trueforge-sdk/src/serialization/types/ListScheduleRunsResponse.ts](packages/trueforge-sdk/src/serialization/types/ListScheduleRunsResponse.ts)
- [packages/trueforge-sdk/tests/wire/internal/metrics.test.ts](packages/trueforge-sdk/tests/wire/internal/metrics.test.ts)
- [packages/trueforge-sdk/tests/wire/internal/sessions.test.ts](packages/trueforge-sdk/tests/wire/internal/sessions.test.ts)

</details>



This document covers the TrueForge TypeScript SDK (`@truefoundry/trueforge-sdk`), a type-safe client generated via Fern that communicates with the TrueForge server. It details the `TrueForge` client class, all resource namespaces (`sessions`, `agents`, `turns`, `mcpServers`, `auth`, `catalogs`, `schedules`, `internal`), Server-Sent Events (SSE) streaming helpers, and event types.

---

## Client Initialization

The primary entry point is the `TrueForge` class (`packages/trueforge-sdk/src/Client.ts`), which aggregates resource namespaces, manages authentication providers, and configures fetch options, retries, and timeouts.

```typescript
import { TrueForge } from '@truefoundry/trueforge-sdk';

const client = new TrueForge({
  baseUrl: 'http://localhost:8790',
  timeoutInSeconds: 600, // Recommended for long-running agent turns
  token: process.env.TRUEFORGE_TOKEN, // Required if OIDC is enabled
});
```

| Option | Type | Description |
| :--- | :--- | :--- |
| `baseUrl` | `string` | The root URL of the TrueForge server. |
| `token` | `string` | Bearer token for OIDC authenticated environments. |
| `timeoutInSeconds` | `number` | Maximum wait time for a response; defaults to 60s. |

Sources: `[packages/trueforge-sdk/src/Client.ts:1-78]()`, `[packages/trueforge-sdk/package.json:1-24]()`

---

## Resource Namespaces

The SDK organizes API endpoints into logical namespaces (`[packages/trueforge-sdk/src/api/resources/internal/client/Client.ts:1-49]()`), mapping directly to the underlying Hono server routes.

### Agents (`client.agents`)
Manages the lifecycle of **Agent Definitions**, reusable specifications containing model configurations, system prompts, and tool attachments.
* `agents.list()`: Returns all configured agents for the tenant `[packages/trueforge-sdk/reference.md:70-123]()`.
* `agents.create(request)`: Creates an agent and allocates an immutable ID `[packages/trueforge-sdk/reference.md:125-193]()`.
* `agents.get(agentId)`: Fetches a configured agent by immutable ID `[packages/trueforge-sdk/reference.md:195-256]()`.
* `agents.update(agentId, request)`: Replaces the manifest for an existing agent `[packages/trueforge-sdk/reference.md:258-333]()`.
* `agents.delete(agentId)`: Deletes a configured agent `[packages/trueforge-sdk/reference.md:335-396]()`.

Sources: `[packages/trueforge-sdk/reference.md:69-396]()`, `[packages/trueforge-sdk/package.json:36-46]()`

### Sessions (`client.sessions`)
Manages **Conversation Context** and turn interactions.
* `sessions.list(request)`: Token-paginated list of sessions scoped to the authenticated subject `[packages/trueforge-sdk/src/api/resources/sessions/client/Client.ts:39-42]()`.
* `sessions.create(request)`: Initializes a new session bound to a named agent `[packages/trueforge-sdk/tests/wire/sessions.test.ts:127-131]()`.
* `sessions.createTurnStream(...)`: Streams the execution of an agent turn via SSE.

Sources: `[packages/trueforge-sdk/package.json:102-112]`, `[packages/trueforge-sdk/src/api/resources/sessions/client/Client.ts:19-131]()`

### Schedules (`client.schedules`)
Manages **Cron Schedules** for background or recurring agent runs.
* `schedules.list(request)`: Lists schedules with optional agent name filters `[packages/trueforge-sdk/src/api/resources/schedules/client/requests/ListSchedulesRequest.ts:7-14]()`.

Sources: `[packages/trueforge-sdk/package.json:91-101]`, `[packages/trueforge-sdk/src/serialization/types/ListScheduleRunsResponse.ts:1-22]()`

### MCP Servers (`client.mcpServers`)
Handles Model Context Protocol connectors and OAuth authorization flows.
* `mcpServers.authorize(name, request)`: Initiates authorization with an optional `returnTo` redirect path `[packages/trueforge-sdk/src/api/resources/mcpServers/client/requests/AuthorizeMcpServersRequest.ts:7-10]()`.

Sources: `[packages/trueforge-sdk/package.json:69-79]()`

### Auth (`client.auth`), Models (`client.models`), Skills (`client.skills`), Catalogs (`client.catalogs`)
Provide utility and metadata fetching for authentication states (e.g., `client.auth.me()` returning caller identity `[packages/trueforge-sdk/reference.md:398-431]()`), available LLM models, mounted skills, and system catalogs (`catalogs/mcpServers`, `catalogs/modelProviders`, `catalogs/sandboxProviders`).

Sources: `[packages/trueforge-sdk/package.json:47-159]`, `[packages/trueforge-sdk/reference.md:398-431]()`

### Internal (`client.internal`)
Provides access to backend administrative and dashboard telemetry endpoints via `InternalClient` `[packages/trueforge-sdk/src/api/resources/internal/client/Client.ts:23-49]()`.
* `internal.metrics.listCharts()`: Lists available session metric charts `[packages/trueforge-sdk/src/api/resources/internal/resources/metrics/client/Client.ts:36-40]()`.
* `internal.metrics.getChartData(request)`: Fetches time-series graph data for charts like `sessions_over_time` `[packages/trueforge-sdk/src/api/resources/internal/resources/metrics/client/Client.ts:108-113]()`.
* `internal.sessions.getOrCreateByExternalId(request)`: Idempotent session lookup or creation by external identifiers `[packages/trueforge-sdk/src/api/resources/internal/resources/sessions/client/Client.ts:47-52]()`.

Sources: `[packages/trueforge-sdk/src/api/resources/internal/client/Client.ts:1-152]`, `[packages/trueforge-sdk/src/api/resources/internal/resources/metrics/client/Client.ts:18-151]`, `[packages/trueforge-sdk/src/api/resources/internal/resources/sessions/client/Client.ts:19-143]()`

---

## Streaming and Event Lifecycle

TrueForge relies on Server-Sent Events (SSE) via methods like `sessions.createTurnStream` to stream incremental agent execution payloads (`TrueForge.TurnStreamingEvent`).

### Natural Language to Code Entity Space Mapping (Events)
The following diagram bridges user intent and agent execution steps with the corresponding TypeScript event types emitted through `sessions.createTurnStream`.

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        UserReq[""User Prompt: What is my order status?""]
        AgentThought[""Agent Decision: Call tool get_order""]
        AgentAction[""Tool Execution: Fetching API data""]
        AgentReply[""Final Answer: Your order shipped""]
    end

    subgraph "CodeEntitySpace [TrueForge.TurnStreamingEvent]"
        T_Start[""type: turn.created""]
        M_Msg[""type: model.message""]
        T_Req[""type: tool.call""]
        T_Res[""type: tool.response""]
        M_Delta[""type: model.message.delta""]
        T_End[""type: turn.done""]
    end

    UserReq -.-> T_Start
    AgentThought -.-> M_Msg
    AgentAction -.-> T_Req
    AgentAction -.-> T_Res
    AgentReply -.-> M_Delta
    AgentReply -.-> T_End
```

Sources: `[packages/trueforge-sdk/src/api/resources/sessions/client/Client.ts:19-131]()`, `[packages/trueforge-sdk/tests/wire/sessions.test.ts:1-188]()`

---

## Client Namespace Routing to Server Endpoints

### Natural Language to Code Entity Space Mapping (Routing)
This diagram maps high-level SDK client resource invocations to their corresponding server route entities and internal method implementations.

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        ReqSession[""Client requests session initialization or external lookup""]
        ReqMetrics[""Client requests dashboard telemetry charts and meters""]
    end

    subgraph "CodeEntitySpace [InternalClient & SessionsClient]"
        ClientCallSession[""client.internal.sessions.getOrCreateByExternalId()""]
        ClientCallMetrics[""client.internal.metrics.getChartData()""]
        RouteSession[""POST /api/internal/sessions/get-or-create-by-external-id""]
        RouteMetrics[""GET /api/internal/metrics/charts-data""]
    end

    ReqSession -.-> ClientCallSession
    ClientCallSession --> RouteSession
    ReqMetrics -.-> ClientCallMetrics
    ClientCallMetrics --> RouteMetrics
```

Sources: `[packages/trueforge-sdk/src/api/resources/internal/client/Client.ts:34-49]()`, `[packages/trueforge-sdk/src/api/resources/internal/resources/metrics/client/Client.ts:108-113]()`, `[packages/trueforge-sdk/src/api/resources/internal/resources/sessions/client/Client.ts:47-52]()`

---

## The Turn Lifecycle

A "Turn" represents an execution cycle driven by `AgentThread` on the server. The state machine below details event sequencing and human-in-the-loop (HITL) pause gates.

### Turn Execution State Machine

```mermaid
stateDiagram-v2
    [*] --> turn_created: "sessions.createTurnStream"
    turn_created --> mcp_initialize
    mcp_initialize --> model_message
    
    model_message --> tool_call
    tool_call --> tool_response
    tool_response --> model_message : "Iteration"
    
    model_message --> tool_approval_required : "HITL Gate"
    model_message --> mcp_auth_required : "OAuth Needed"
    
    tool_approval_required --> [*] : "Stream Paused"
    mcp_auth_required --> [*] : "Stream Paused"
    
    model_message --> model_message_delta : "Streaming Output"
    model_message_delta --> turn_done
    turn_done --> [*]
```

### Pause Types & Error Handling
When execution pauses or throws, the SDK throws domain-specific errors mapped from status codes, such as `TrueForge.BadRequestError`, `TrueForge.ForbiddenError`, `TrueForge.NotFoundError`, and `TrueForge.UnprocessableEntityError` `[packages/trueforge-sdk/src/api/resources/internal/resources/sessions/client/Client.ts:103-143]()`.

Sources: `[packages/trueforge-sdk/src/api/resources/internal/resources/sessions/client/Client.ts:103-143]()`, `[packages/trueforge-sdk/tests/wire/internal/sessions.test.ts:75-174]()`

---

# Page: SDK Generation Pipeline (Fern)

# SDK Generation Pipeline (Fern)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/fern/fern.config.json](.github/fern/fern.config.json)
- [.github/fern/generators.yml](.github/fern/generators.yml)
- [.github/workflows/generate-sdk.yaml](.github/workflows/generate-sdk.yaml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docker-compose.dev.yml](docker-compose.dev.yml)
- [docker-compose.yml](docker-compose.yml)
- [scripts/generate-sdk.sh](scripts/generate-sdk.sh)

</details>



The TrueForge SDK generation pipeline implements an **OpenAPI-first** workflow where the TypeScript client (`@truefoundry/trueforge-sdk`) is strictly derived from the Hono server's API route definitions [packages/trueforge]() via Fern. This guarantees that client DTOs, request builders, and SSE streaming types remain synchronized with the server without requiring manual intervention or hand-written client code.

## Pipeline Architecture & Data Flow

The generation process proceeds through spec extraction from the server codebase, validation via Fern configuration, and local or CI-driven code generation into the workspace SDK package.

### Diagram: SDK Generation Data Flow (Natural Language to Code Entity Space)

"SDK Generation Data Flow"
```mermaid
graph TD
    subgraph "Server Source Space"
        A["Hono Routes & Schemas<br/>packages/trueforge/src/"] -- "pnpm openapi:write" --> B["OpenAPI JSON Spec<br/>.github/fern/openapi/openapi.json"]
        B -- "Mirror Copy" --> C["Docs Spec<br/>docs/openapi.json"]
    end

    subgraph "Fern Configuration Space"
        D["Generator Config<br/>.github/fern/generators.yml"]
        E["CLI Version Pin<br/>.github/fern/fern.config.json"]
        B & D & E --> F["Fern CLI Execution<br/>scripts/generate-sdk.sh"]
    end

    subgraph "Generated SDK Space"
        F -- "fern generate --local" --> G["Generated TS Source<br/>packages/trueforge-sdk/src/"]
        G --> H["Build Artifacts<br/>packages/trueforge-sdk/dist/"]
    end

    H -- "Release Automation<br/>.github/workflows/release.yml" --> J["Published Package<br/>npm:@truefoundry/trueforge-sdk"]
```
Sources: [.github/fern/generators.yml:37-43](), [.github/workflows/generate-sdk.yaml:95-97](), [scripts/generate-sdk.sh:20-29]()

## Core Pipeline Components

### 1. OpenAPI Specification Extraction
The source of truth for all API contracts is the Hono server implementation. The extraction script writes out a unified OpenAPI 3 specification document [.github/fern/openapi/openapi.json]().
*   **Execution:** Triggered via `pnpm openapi:write`, which imports route definitions and Zod schemas from `packages/trueforge-core` and `packages/trueforge` [.github/workflows/generate-sdk.yaml:95-97]().
*   **Dual Storage:** The generated JSON is saved to `.github/fern/openapi/openapi.json` for compilation and mirrored to `docs/openapi.json` for documentation consumers [.github/workflows/generate-sdk.yaml:108-109]().
*   **Constraint:** These files are autogenerated during CI or manual regen and must never be edited manually [AGENTS.md:15]().

Sources: [.github/fern/openapi/openapi.json](), [.github/workflows/generate-sdk.yaml:95-97](), [AGENTS.md:15]()

### 2. Fern Configuration & Settings
Fern reads the extracted OpenAPI document according to the rules defined in `.github/fern/generators.yml` and `.github/fern/fern.config.json`.
*   **`generators.yml`**: Configures the `fernapi/fern-typescript-node-sdk` generator targeting output path `packages/trueforge-sdk` [.github/fern/generators.yml:37-43](). It enables options such as native fetch support, web-standard streaming (`streamType: web`), and strict discriminated union handling [.github/fern/generators.yml:24-98]().
*   **`fern.config.json`**: Pins the exact `fern-api` CLI version (e.g., `5.106.1`) to ensure reproducible builds across environments [.github/fern/fern.config.json:1-4]().

Sources: [.github/fern/generators.yml:24-98](), [.github/fern/fern.config.json:1-4]()

### 3. Local Generation Script (`generate-sdk.sh`)
Developers or maintainers with Docker installed can regenerate the SDK locally using `scripts/generate-sdk.sh` [scripts/generate-sdk.sh:1-4]().
*   Reads the pinned Fern version from `.github/fern/fern.config.json` [scripts/generate-sdk.sh:8]() and invokes the CLI via `pnpm dlx` [scripts/generate-sdk.sh:12]().
*   Builds `packages/trueforge-core` first [scripts/generate-sdk.sh:20](), writes the OpenAPI spec [scripts/generate-sdk.sh:21](), runs `fern check` [scripts/generate-sdk.sh:22](), and executes `fern generate --group ts-sdk --local` [scripts/generate-sdk.sh:24]().
*   Refreshes the workspace lockfile and executes the verification script generated by Fern (`packages/trueforge-sdk/.fern/verify.sh`) [scripts/generate-sdk.sh:28-29]().

Sources: [scripts/generate-sdk.sh:1-29]()

## CI Automation & Workflow

The SDK is continuously maintained and verified through GitHub Actions workflows.

### Diagram: CI Regeneration Workflow (Natural Language to Code Entity Space)

"CI Regeneration Workflow"
```mermaid
sequenceDiagram
    participant Git as "Git Event<br/>.github/workflows/generate-sdk.yaml"
    participant CI as "GitHub Actions Job<br/>generate"
    participant Bot as "GitHub App Token<br/>TRUEFORGE_GENERATE_SDK_APP_ID"
    
    Git->>CI: Trigger on path change (packages/trueforge/src/**)
    CI->>CI: Build core & run pnpm openapi:write
    CI->>CI: Evaluate git diff against BASE_SHA
    alt Spec or Config Modified
        CI->>CI: Execute pnpm sdk:generate
        CI->>CI: Run pnpm changeset:sdk-regen
        CI->>Bot: Mint app token & configure git user
        Bot->>Git: Commit updated openapi.json, sdk, and changeset
    else Unchanged
        CI->>CI: Skip generation and exit successfully
    end
```
Sources: [.github/workflows/generate-sdk.yaml:8-25](), [.github/workflows/generate-sdk.yaml:95-123](), [.github/workflows/generate-sdk.yaml:152-160]()

### Version & Changeset Automation
When the SDK is regenerated in CI, any modifications to `packages/trueforge-sdk` require a corresponding changeset entry so the release pipeline (`release.yml`) detects the package update [AGENTS.md:4]().
*   **`changeset:sdk-regen`**: Automatically adds a patch changeset for `@truefoundry/trueforge-sdk` if uncommitted changes exist in the SDK directory [.github/workflows/generate-sdk.yaml:155-156]().
*   **App Token Authentication**: The workflow uses a dedicated GitHub App credential (`TRUEFORGE_GENERATE_SDK_APP_ID` and `TRUEFORGE_GENERATE_SDK_APP_PRIVATE_KEY`) to push regeneration commits back to the pull request branch [.github/workflows/generate-sdk.yaml:53-56](), [.github/workflows/generate-sdk.yaml:159-160]().

Sources: [.github/workflows/generate-sdk.yaml:53-56](), [.github/workflows/generate-sdk.yaml:152-160](), [AGENTS.md:4]()

## Development Rules & Constraints

*   **No Manual Edits:** Code under `packages/trueforge-sdk` is entirely autogenerated. Direct edits to generated files will be overwritten or rejected by CI checks [AGENTS.md:16]().
*   **Wire Format Consistency:** All route parameters, query strings, and payload DTOs enforce `snake_case` naming conventions [AGENTS.md:20]() to align with server-side Kysely schemas and Zod definitions.
*   **Union Handling:** The generator configuration sets `prefer-undiscriminated-unions-with-literals: true` to accurately map server-side `z.discriminatedUnion` definitions into corresponding TypeScript union types [.github/fern/generators.yml:24](), [AGENTS.md:19]().

Sources: [AGENTS.md:16-20](), [.github/fern/generators.yml:21-34]()

---

# Page: UI SDK (`trueforge-ui`) & Frontend

# UI SDK (`trueforge-ui`) & Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ui-sdk/concepts/agent-modes.mdx](docs/ui-sdk/concepts/agent-modes.mdx)
- [docs/ui-sdk/concepts/architecture.mdx](docs/ui-sdk/concepts/architecture.mdx)
- [docs/ui-sdk/get-started/quickstart.mdx](docs/ui-sdk/get-started/quickstart.mdx)
- [docs/ui-sdk/guides/layouts.mdx](docs/ui-sdk/guides/layouts.mdx)
- [docs/ui-sdk/guides/troubleshooting.mdx](docs/ui-sdk/guides/troubleshooting.mdx)
- [docs/ui-sdk/reference/atoms.mdx](docs/ui-sdk/reference/atoms.mdx)
- [docs/ui-sdk/reference/hooks.mdx](docs/ui-sdk/reference/hooks.mdx)
- [docs/ui-sdk/reference/server.mdx](docs/ui-sdk/reference/server.mdx)
- [docs/ui-sdk/reference/trueforge-ui.mdx](docs/ui-sdk/reference/trueforge-ui.mdx)
- [docs/ui-sdk/setup-custom-ui/custom-theme.mdx](docs/ui-sdk/setup-custom-ui/custom-theme.mdx)
- [packages/trueforge-ui/README.md](packages/trueforge-ui/README.md)
- [packages/trueforge-ui/src/index.ts](packages/trueforge-ui/src/index.ts)
- [packages/trueforge-ui/src/theme/defaultSlots.ts](packages/trueforge-ui/src/theme/defaultSlots.ts)
- [packages/trueforge-ui/test/publicUiExports.test.ts](packages/trueforge-ui/test/publicUiExports.test.ts)

</details>



The TrueForge UI layer consists of a themeable, composable React SDK (`packages/trueforge-ui`) built on top of `assistant-ui`, along with a lightweight reference frontend application (`packages/frontend`) [packages/trueforge-ui/README.md:1-20](). The SDK provides a complete suite of atoms, containers, and agent-specific logic designed to interface seamlessly with TrueForge backend servers or TrueFoundry control planes [packages/trueforge-ui/README.md:8-16]().

### Architecture & Component Hierarchy

The UI is structured into several layers: the **Server Adapter** (bridging the SDK to the API), the **Container/Component Layer** (managing state and layout), and the **Theme Layer** (handling visual presentation and design tokens) [packages/trueforge-ui/README.md:8-17]().

Title: "UI SDK Initialization & Context Stack bridging natural language to code entities"
```mermaid
graph TD
  subgraph "Code Entity Space: packages/trueforge-ui"
    TrueForgeUI["TrueForgeUI"] --> ShellModeProvider["ShellModeProvider"]
    ShellModeProvider --> ServerProvider["ServerProvider"]
    ServerProvider --> ThemeProvider["ThemeProvider"]
    ThemeProvider --> SlotsProvider["SlotsProvider"]
  end

  subgraph "Code Entity Space: packages/frontend"
    App["App.tsx"] --> TrueForgeUI
  end
```
Sources: [packages/trueforge-ui/src/index.ts:1-32](), [docs/ui-sdk/concepts/architecture.mdx:30-45]()

---

## 5.1 TrueForgeUI Component Architecture

The `<TrueForgeUI />` component serves as the primary entry point for the SDK [docs/ui-sdk/reference/trueforge-ui.mdx:1-8](). It manages the lifecycle of confidential chat interfaces, supporting layout modes such as `sidebar`, `drawer`, `dock`, and `widget` [docs/ui-sdk/guides/layouts.mdx:1-8](). Internally, it relies on the `ShellModeProvider` state machine and `SlotsProvider` to control navigation between chats, agent settings, and the library [packages/trueforge-ui/test/publicUiExports.test.ts:109-122]().

For full architectural details, component hierarchies, slot overrides, and session/schedule views, see [TrueForgeUI Component Architecture](#5.1).

Sources: [docs/ui-sdk/reference/trueforge-ui.mdx:49-71](), [packages/trueforge-ui/test/publicUiExports.test.ts:109-122]()

---

## 5.2 Theming & Styling

TrueForge uses a token-based theming system integrated with Tailwind CSS [packages/trueforge-ui/README.md:53-56](). The `ThemeProvider` manages semantic CSS tokens, brand presets (`trueforge`, `claude`, `chatgpt`, `gemini`), and dark/light/system color modes [docs/ui-sdk/reference/trueforge-ui.mdx:95-106](). Hosts can override individual design tokens via the `tokens` prop to customize surfaces, buttons, and typography [docs/ui-sdk/setup-custom-ui/custom-theme.mdx:1-32]().

| Feature | Description |
| :--- | :--- |
| **Theme Presets** | Built-in color schemes matching popular AI interfaces (`PRESETS`). |
| **Semantic Tokens** | Variables mapped to CSS custom properties (e.g., `primaryButtonBg` maps to `--primary-button-bg`) [docs/ui-sdk/setup-custom-ui/custom-theme.mdx:108-111](). |
| **Color Modes** | Supports light, dark, and system-default tracking via `localStorage` [docs/ui-sdk/reference/trueforge-ui.mdx:102-106](). |
| **Tailwind Pipeline** | Built on Tailwind CSS with zero-config default styling via `styles.css` [packages/trueforge-ui/README.md:53-70](). |

For implementation guides and token tables, see [Theming & Styling](#5.2).

Sources: [docs/ui-sdk/setup-custom-ui/custom-theme.mdx:1-132](), [docs/ui-sdk/reference/trueforge-ui.mdx:95-133]()

---

## 5.3 Agent Modes, Composer & Agent Library

The SDK supports four operational modes governed by the `agentConfig.mode` property [docs/ui-sdk/concepts/agent-modes.mdx:1-14](). These modes determine whether users are restricted to a single agent, can browse saved agents from a library via `AgentsLibrary`, or can author ad-hoc agents using the composer [docs/ui-sdk/concepts/agent-modes.mdx:18-24]().

*   `SingleAgent`: Pins the UI to a single named agent with selection controls hidden [docs/ui-sdk/concepts/agent-modes.mdx:26-28]().
*   `AgentLibrary`: Allows users to pick from saved agents returned by the catalog [docs/ui-sdk/concepts/agent-modes.mdx:30-32]().
*   `AgentComposer`: Enables users to assemble ad-hoc agent specifications [docs/ui-sdk/concepts/agent-modes.mdx:38-40]().
*   `AgentLibraryWithComposer`: The default hybrid mode supporting both library browsing and draft composition [docs/ui-sdk/concepts/agent-modes.mdx:48-51]().

For detailed configuration guides, drafting flows, and `SaveAgentButton` mechanics, see [Agent Modes, Composer & Agent Library](#5.3).

Sources: [docs/ui-sdk/concepts/agent-modes.mdx:1-52](), [docs/ui-sdk/reference/trueforge-ui.mdx:73-93]()

---

## 5.4 TrueForge Agent Server Adapter

The `trueforge-agent-server-adapter` plugin provides the bridge between the UI components and backend execution engines [packages/trueforge-ui/README.md:103-110](). It defines server contracts like `chatServer`, `builderServer`, and `agentSessionsServer`, handling session persistence, turn execution, streaming, and catalog management for models, skills, and MCP connectors [packages/trueforge-ui/test/publicUiExports.test.ts:168-226]().

Title: "Server Adapter & SDK Client Flow bridging natural language to code entities"
```mermaid
graph LR
  subgraph "Code Entity Space: packages/trueforge-ui"
    AgentStepsCard["AgentStepsCard"] --> chatServer["chatServer"]
    AgentConfigPanel["AgentConfigPanel"] --> builderServer["builderServer"]
  end

  subgraph "Code Entity Space: packages/trueforge-sdk"
    chatServer --> TrueForgeClient["TrueForgeClient"]
    builderServer --> TrueForgeClient
  end

  subgraph "Code Entity Space: packages/trueforge"
    TrueForgeClient --> HonoAPI["Hono HTTP Router"]
  end
```
Sources: [packages/trueforge-ui/README.md:103-110](), [packages/trueforge-ui/test/publicUiExports.test.ts:168-226]()

For complete interface definitions and custom adapter contracts, see [TrueForge Agent Server Adapter](#5.4).

---

## 5.5 Frontend Application (`packages/frontend`)

The `packages/frontend` workspace contains the thin host application that boots the UI SDK [packages/trueforge-ui/README.md:1-20](). It handles authentication gating via `authFetch`, session bootstrapping, public base path resolution, and Vite proxy configuration to serve the complete dashboard.

For details on the host app entrypoint and build configuration, see [Frontend Application (`packages/frontend`)](#5.5).

Sources: [packages/trueforge-ui/README.md:1-20]()

---

# Page: TrueForgeUI Component Architecture

# TrueForgeUI Component Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/preserve-agent-builder-draft.md](.changeset/preserve-agent-builder-draft.md)
- [packages/trueforge-ui/docs/customization.md](packages/trueforge-ui/docs/customization.md)
- [packages/trueforge-ui/src/atoms/AgentHistoryFilterButton.tsx](packages/trueforge-ui/src/atoms/AgentHistoryFilterButton.tsx)
- [packages/trueforge-ui/src/atoms/lib/useSearchAgentsList.ts](packages/trueforge-ui/src/atoms/lib/useSearchAgentsList.ts)
- [packages/trueforge-ui/src/containers/ComposerContainer.tsx](packages/trueforge-ui/src/containers/ComposerContainer.tsx)
- [packages/trueforge-ui/src/containers/CustomActionContainer.tsx](packages/trueforge-ui/src/containers/CustomActionContainer.tsx)
- [packages/trueforge-ui/src/containers/ThreadListContainer.tsx](packages/trueforge-ui/src/containers/ThreadListContainer.tsx)
- [packages/trueforge-ui/src/containers/TrueForgeUIShell.tsx](packages/trueforge-ui/src/containers/TrueForgeUIShell.tsx)
- [packages/trueforge-ui/src/hooks/useComposerPauseView.ts](packages/trueforge-ui/src/hooks/useComposerPauseView.ts)
- [packages/trueforge-ui/src/layouts/DrawerLayout.tsx](packages/trueforge-ui/src/layouts/DrawerLayout.tsx)
- [packages/trueforge-ui/src/layouts/SidebarLayout.tsx](packages/trueforge-ui/src/layouts/SidebarLayout.tsx)
- [packages/trueforge-ui/src/layouts/StackChatPanel.tsx](packages/trueforge-ui/src/layouts/StackChatPanel.tsx)
- [packages/trueforge-ui/src/routing/ShellRouteSync.tsx](packages/trueforge-ui/src/routing/ShellRouteSync.tsx)
- [packages/trueforge-ui/src/routing/derivePlace.ts](packages/trueforge-ui/src/routing/derivePlace.ts)
- [packages/trueforge-ui/src/routing/paths.ts](packages/trueforge-ui/src/routing/paths.ts)
- [packages/trueforge-ui/src/routing/types.ts](packages/trueforge-ui/src/routing/types.ts)
- [packages/trueforge-ui/src/server/CustomActionRenderersContext.tsx](packages/trueforge-ui/src/server/CustomActionRenderersContext.tsx)
- [packages/trueforge-ui/src/server/ShellModeContext.tsx](packages/trueforge-ui/src/server/ShellModeContext.tsx)
- [packages/trueforge-ui/src/server/serverChrome.ts](packages/trueforge-ui/src/server/serverChrome.ts)
- [packages/trueforge-ui/test/containers/ComposerContainer.test.tsx](packages/trueforge-ui/test/containers/ComposerContainer.test.tsx)
- [packages/trueforge-ui/test/containers/CustomActionContainer.test.tsx](packages/trueforge-ui/test/containers/CustomActionContainer.test.tsx)
- [packages/trueforge-ui/test/containers/ThreadListContainer.pagination.test.tsx](packages/trueforge-ui/test/containers/ThreadListContainer.pagination.test.tsx)
- [packages/trueforge-ui/test/containers/ThreadListContainer.test.tsx](packages/trueforge-ui/test/containers/ThreadListContainer.test.tsx)
- [packages/trueforge-ui/test/containers/TrueForgeUI.test.tsx](packages/trueforge-ui/test/containers/TrueForgeUI.test.tsx)
- [packages/trueforge-ui/test/hooks/useComposerPauseView.test.tsx](packages/trueforge-ui/test/hooks/useComposerPauseView.test.tsx)
- [packages/trueforge-ui/test/routing/ShellRouteSync.test.tsx](packages/trueforge-ui/test/routing/ShellRouteSync.test.tsx)
- [packages/trueforge-ui/test/routing/derivePlace.test.ts](packages/trueforge-ui/test/routing/derivePlace.test.ts)
- [packages/trueforge-ui/test/routing/paths.test.ts](packages/trueforge-ui/test/routing/paths.test.ts)
- [packages/trueforge-ui/test/server/ShellModeContext.test.tsx](packages/trueforge-ui/test/server/ShellModeContext.test.tsx)
- [packages/trueforge-ui/test/server/mockServer.ts](packages/trueforge-ui/test/server/mockServer.ts)
- [packages/trueforge-ui/test/server/serverChrome.test.ts](packages/trueforge-ui/test/server/serverChrome.test.ts)
- [packages/trueforge-ui/test/server/settingsChrome.test.ts](packages/trueforge-ui/test/server/settingsChrome.test.ts)

</details>



The `TrueForgeUI` component is the primary entry point for the TrueForge frontend SDK (`trueforge-ui`). It provides a high-level, themeable, and configurable chat interface that abstracts session management, agent composition, and library browsing. 

For detailed coverage of specific views such as the sessions browser, agent details tabs, timeline/metrics charts, schedules page and cadence editor, and tool approval/tool call containers, see [Sessions, Schedules & Agent Details Views](#5.1.1).

---

## Component Hierarchy

The architecture follows a provider-heavy pattern where global state (server connection, routing, shell mode) is injected at the top level, allowing leaf atoms to remain decoupled from the specific layout or backend implementation.

### Top-Level Entry Points
The entry component `TrueForgeUI` handles the resolution of the server adapter and theme application before mounting the core shell [packages/trueforge-ui/src/containers/TrueForgeUIShell.tsx:38-68]().

1.  **`TrueForgeUI`**: Resolves the `server` configuration and wraps the application in the `ThemeProvider` and `SlotsProvider` [packages/trueforge-ui/src/containers/TrueForgeUIShell.tsx:38-68]().
2.  **`ServerProvider`**: Supplies the `AgentUIServer` instance to all child components via context [packages/trueforge-ui/src/server/ShellModeContext.tsx:14-18]().
3.  **`ShellModeProvider`**: Manages the `ShellMode` state machine, determining if the UI is in "Single Agent", "Composer", or "Library" mode [packages/trueforge-ui/src/server/ShellModeContext.tsx:37-54]().
4.  **`TrueForgeUIShell`**: The internal container that orchestrates the layout (sidebar, drawer, dock, widget) and mounts the `assistant-ui` runtime [packages/trueforge-ui/src/containers/TrueForgeUIShell.tsx:70-137]().

### Natural Language to Code Entity Mapping

This diagram bridges conceptual UI elements to their corresponding code entities within the package.

**UI to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A[""Chat Sidebar""]
        B[""Agent Composer""]
        C[""Agent Library""]
        D[""Settings Panel""]
        E[""Layout System""]
    end

    subgraph "Code Entity Space"
        A1[""SidebarLayout: SidebarNav""]
        B1[""ShellModeProvider: isComposerEnabled""]
        C1[""ShellModeContext: ShellMode""]
        D1[""TruefoundrySettingsBuilder""]
        E1[""ChatLayout: sidebar | drawer | dock | widget""]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    E --- E1
```
**Sources:** [packages/trueforge-ui/src/containers/TrueForgeUIShell.tsx:34-68](), [packages/trueforge-ui/src/server/ShellModeContext.tsx:37-80](), [packages/trueforge-ui/src/layouts/SidebarLayout.tsx:49-128]()

---

## Layout Modes

TrueForgeUI supports four built-in layout modes via the `layout` prop, along with custom layout component overrides. These are code-split using `lazy` to minimize bundle size [packages/trueforge-ui/src/containers/TrueForgeUIShell.tsx:28-32]().

| Layout | Description | Implementation Detail |
| :--- | :--- | :--- |
| `sidebar` | Full-page chat with persistent left icon rail and navigation actions. | `SidebarLayout` component [packages/trueforge-ui/src/layouts/SidebarLayout.tsx:174-184]() |
| `drawer` | Collapsible history and configuration drawer layout. | `DrawerLayout` component [packages/trueforge-ui/src/layouts/DrawerLayout.tsx:24-43]() |
| `dock` | Right-pinned stack chat panel. | `StackChatPanel` component [packages/trueforge-ui/src/layouts/StackChatPanel.tsx:33-47]() |
| `widget` | Floating launcher button expanding into a chat dialog. | `WidgetLayout` component via `StackChatPanel` [packages/trueforge-ui/src/layouts/StackChatPanel.tsx:33-47]() |

**Sources:** [packages/trueforge-ui/src/containers/TrueForgeUIShell.tsx:28-34](), [packages/trueforge-ui/src/layouts/SidebarLayout.tsx:174-184](), [packages/trueforge-ui/src/layouts/DrawerLayout.tsx:24-43](), [packages/trueforge-ui/src/layouts/StackChatPanel.tsx:33-47]()

---

## ShellMode State Machine

The `ShellMode` is the core state governing the UI's behavior. It is defined in `ShellModeContext.tsx` and driven by the `agentConfig` prop [packages/trueforge-ui/src/server/ShellModeContext.tsx:23-54]().

### State Definitions
*   **`idle`**: The user is at a landing page (e.g., the Agents Library) with no active chat [packages/trueforge-ui/src/server/ShellModeContext.tsx:38]().
*   **`active`**: A chat session is currently loaded.
    *   **`isMutable: true`**: The user is in "Composer" mode, working on a draft agent spec [packages/trueforge-ui/src/server/ShellModeContext.tsx:39-46]().
    *   **`isMutable: false`**: The user is chatting with a fixed, named agent from the library [packages/trueforge-ui/src/server/ShellModeContext.tsx:39-46]().

### State Transition Logic
```mermaid
stateDiagram-v2
    [*] --> idle: "mode = AgentLibrary"
    [*] --> active_mutable: "mode = AgentComposer"
    [*] --> active_immutable: "mode = SingleAgent"

    idle --> active_immutable: "selectLibraryAgent(immutable)"
    idle --> active_mutable: "openDraft()"
    
    active_mutable --> active_immutable: "bindMutableAgent(id)"
    active_immutable --> active_mutable: "openDraft()"
    
    active_mutable --> idle: "openLibraryHome()"
    active_immutable --> idle: "openLibraryHome()"
    
    state active_mutable {
        direction LR
        Draft --> Saved
    }
```
**Sources:** [packages/trueforge-ui/src/server/ShellModeContext.tsx:97-147](), [packages/trueforge-ui/src/server/ShellModeContext.tsx:158-185]()

---

## Slot Overrides and Customization

The UI provides a slot system via the `SlotsProvider` and `useSlot` hook, enabling developers to replace specific sub-components while keeping the surrounding business logic intact [packages/trueforge-ui/src/theme/SlotsProvider.js](). 

Commonly overridden slots include:
*   **`BrandLogo`**: For rendering custom enterprise logos [packages/trueforge-ui/src/layouts/SidebarLayout.tsx:143-143]().
*   **`DraftComposerLeftSection` / `DraftComposerRightSection`**: To customize composer controls [packages/trueforge-ui/src/containers/ComposerContainer.tsx:152-153]().
*   **`AgentConfigPanel`**: For tailoring agent parameter editing options [packages/trueforge-ui/src/containers/AgentConfigDrawerContainer.tsx:74-74]().

For deeper architectural details regarding session management, scheduling, and metrics views, consult the child page [Sessions, Schedules & Agent Details Views](#5.1.1).

**Sources:** [packages/trueforge-ui/src/theme/SlotsProvider.js](), [packages/trueforge-ui/src/layouts/SidebarLayout.tsx:143-143](), [packages/trueforge-ui/src/containers/ComposerContainer.tsx:152-153](), [packages/trueforge-ui/src/containers/AgentConfigDrawerContainer.tsx:74-74]()

---

# Page: Sessions, Schedules & Agent Details Views

# Sessions, Schedules & Agent Details Views

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/move-metrics-filter.md](.changeset/move-metrics-filter.md)
- [packages/trueforge-ui/src/atoms/MessageTimestamp.tsx](packages/trueforge-ui/src/atoms/MessageTimestamp.tsx)
- [packages/trueforge-ui/src/atoms/agent-details/AgentDetailsPage.tsx](packages/trueforge-ui/src/atoms/agent-details/AgentDetailsPage.tsx)
- [packages/trueforge-ui/src/atoms/agent-details/AgentDetailsTabs.tsx](packages/trueforge-ui/src/atoms/agent-details/AgentDetailsTabs.tsx)
- [packages/trueforge-ui/src/atoms/agent-details/AgentMetricCard.tsx](packages/trueforge-ui/src/atoms/agent-details/AgentMetricCard.tsx)
- [packages/trueforge-ui/src/atoms/agent-details/AgentMetricsView.tsx](packages/trueforge-ui/src/atoms/agent-details/AgentMetricsView.tsx)
- [packages/trueforge-ui/src/atoms/agent-details/AgentSessionEventTimeline.tsx](packages/trueforge-ui/src/atoms/agent-details/AgentSessionEventTimeline.tsx)
- [packages/trueforge-ui/src/atoms/agent-details/AgentSessionEventTimelineChart.tsx](packages/trueforge-ui/src/atoms/agent-details/AgentSessionEventTimelineChart.tsx)
- [packages/trueforge-ui/src/atoms/agent-details/AgentSessionMetricsStrip.tsx](packages/trueforge-ui/src/atoms/agent-details/AgentSessionMetricsStrip.tsx)
- [packages/trueforge-ui/src/atoms/agent-details/AgentSessionTimelineTooltip.tsx](packages/trueforge-ui/src/atoms/agent-details/AgentSessionTimelineTooltip.tsx)
- [packages/trueforge-ui/src/atoms/agent-details/AgentSessions.tsx](packages/trueforge-ui/src/atoms/agent-details/AgentSessions.tsx)
- [packages/trueforge-ui/src/atoms/agent-details/AgentSessionsFilters.tsx](packages/trueforge-ui/src/atoms/agent-details/AgentSessionsFilters.tsx)
- [packages/trueforge-ui/src/atoms/agent-details/types.ts](packages/trueforge-ui/src/atoms/agent-details/types.ts)
- [packages/trueforge-ui/src/atoms/draft/AgentCustomParametersEditor.tsx](packages/trueforge-ui/src/atoms/draft/AgentCustomParametersEditor.tsx)
- [packages/trueforge-ui/src/atoms/draft/AgentModelConfigModal.tsx](packages/trueforge-ui/src/atoms/draft/AgentModelConfigModal.tsx)
- [packages/trueforge-ui/src/atoms/draft/AgentModelEditorContent.tsx](packages/trueforge-ui/src/atoms/draft/AgentModelEditorContent.tsx)
- [packages/trueforge-ui/src/atoms/draft/AgentModelSettingsContent.tsx](packages/trueforge-ui/src/atoms/draft/AgentModelSettingsContent.tsx)
- [packages/trueforge-ui/src/atoms/draft/DraftComposerSections.tsx](packages/trueforge-ui/src/atoms/draft/DraftComposerSections.tsx)
- [packages/trueforge-ui/src/atoms/draft/DraftModelCatalogPanel.tsx](packages/trueforge-ui/src/atoms/draft/DraftModelCatalogPanel.tsx)
- [packages/trueforge-ui/src/atoms/draft/modelSearch.ts](packages/trueforge-ui/src/atoms/draft/modelSearch.ts)
- [packages/trueforge-ui/src/atoms/lib/selectClasses.ts](packages/trueforge-ui/src/atoms/lib/selectClasses.ts)
- [packages/trueforge-ui/src/atoms/primitives/DropdownMenu.tsx](packages/trueforge-ui/src/atoms/primitives/DropdownMenu.tsx)
- [packages/trueforge-ui/src/atoms/primitives/IconButton.tsx](packages/trueforge-ui/src/atoms/primitives/IconButton.tsx)
- [packages/trueforge-ui/src/containers/AgentMetricsContainer.tsx](packages/trueforge-ui/src/containers/AgentMetricsContainer.tsx)
- [packages/trueforge-ui/src/containers/ToolApprovalContainer.tsx](packages/trueforge-ui/src/containers/ToolApprovalContainer.tsx)
- [packages/trueforge-ui/src/containers/ToolCallContainer.tsx](packages/trueforge-ui/src/containers/ToolCallContainer.tsx)
- [packages/trueforge-ui/src/icons/IconRegistry.tsx](packages/trueforge-ui/src/icons/IconRegistry.tsx)
- [packages/trueforge-ui/src/plugins/trueforge-agent-server-adapter/schedules/scheduleServer.ts](packages/trueforge-ui/src/plugins/trueforge-agent-server-adapter/schedules/scheduleServer.ts)
- [packages/trueforge-ui/src/server/types.ts](packages/trueforge-ui/src/server/types.ts)
- [packages/trueforge-ui/src/utils/buildSessionTimelineSegments.ts](packages/trueforge-ui/src/utils/buildSessionTimelineSegments.ts)
- [packages/trueforge-ui/src/utils/sessionDisplayFormat.ts](packages/trueforge-ui/src/utils/sessionDisplayFormat.ts)
- [packages/trueforge-ui/src/utils/sessionEventTimeline.ts](packages/trueforge-ui/src/utils/sessionEventTimeline.ts)
- [packages/trueforge-ui/src/utils/sessionEventTimelineChart.ts](packages/trueforge-ui/src/utils/sessionEventTimelineChart.ts)
- [packages/trueforge-ui/src/utils/sessionShareUrl.ts](packages/trueforge-ui/src/utils/sessionShareUrl.ts)
- [packages/trueforge-ui/test/atoms/AgentDetailsPage.test.tsx](packages/trueforge-ui/test/atoms/AgentDetailsPage.test.tsx)
- [packages/trueforge-ui/test/atoms/AgentMetricsContainer.test.tsx](packages/trueforge-ui/test/atoms/AgentMetricsContainer.test.tsx)
- [packages/trueforge-ui/test/atoms/AgentSessionEventTimelineChart.test.tsx](packages/trueforge-ui/test/atoms/AgentSessionEventTimelineChart.test.tsx)
- [packages/trueforge-ui/test/atoms/AgentSessionMetricsStrip.test.tsx](packages/trueforge-ui/test/atoms/AgentSessionMetricsStrip.test.tsx)
- [packages/trueforge-ui/test/atoms/draft/AgentModelEditorContent.test.tsx](packages/trueforge-ui/test/atoms/draft/AgentModelEditorContent.test.tsx)
- [packages/trueforge-ui/test/atoms/draft/DraftComposerSections.test.tsx](packages/trueforge-ui/test/atoms/draft/DraftComposerSections.test.tsx)
- [packages/trueforge-ui/test/atoms/primitives/DropdownMenu.test.tsx](packages/trueforge-ui/test/atoms/primitives/DropdownMenu.test.tsx)
- [packages/trueforge-ui/test/containers/ToolApprovalContainer.test.tsx](packages/trueforge-ui/test/containers/ToolApprovalContainer.test.tsx)
- [packages/trueforge-ui/test/plugins/trueforge-agent-server-adapter/scheduleServer.test.ts](packages/trueforge-ui/test/plugins/trueforge-agent-server-adapter/scheduleServer.test.ts)
- [packages/trueforge-ui/test/utils/sessionAgentDetails.test.ts](packages/trueforge-ui/test/utils/sessionAgentDetails.test.ts)
- [packages/trueforge-ui/test/utils/sessionEventTimeline.test.ts](packages/trueforge-ui/test/utils/sessionEventTimeline.test.ts)

</details>



This page covers the implementation and architecture of the sessions browser, agent details views, schedule management systems, tool approval and tool call containers, and shared UI primitives within the `trueforge-ui` package.

---

## 1. Sessions Browser & Timeline Subsystem

The sessions browser provides a dual-pane or single-pane list view of agent sessions and historical executions. It interacts with the session server endpoints via `useAgentSessionsServer()` to list, paginate, and inspect session event timelines `[packages/trueforge-ui/src/atoms/agent-details/AgentSessions.tsx:34-36]()`.

### Session State Synchronization & Routing

The component relies on URL state synchronization via `useSessionShareSearch()` and `writeSessionShareSearch()` to preserve active session IDs, filters, and timestamps across page reloads `[packages/trueforge-ui/src/utils/sessionShareUrl.ts:93-112]()`. When an agent ID constraint is provided (`agentId?: string`), the session list locks to that specific agent; otherwise, it operates as a global session browser `[packages/trueforge-ui/src/atoms/agent-details/types.ts:14-21]()`.

```mermaid
graph TD
  subgraph "Natural Language Space"
    A["GlobalSessionsBrowser"] --> B["SelectSessionEntry"]
    C["AgentSpecificSessions"] --> B
  end

  subgraph "Code Entity Space"
    B --> D["updateShareSearch() packages/trueforge-ui/src/atoms/agent-details/AgentSessions.tsx:156"]
    D --> E["sessionsServer.listSessions() packages/trueforge-ui/src/atoms/agent-details/AgentSessions.tsx:74"]
    E --> F["drainListPages() packages/trueforge-ui/src/atoms/agent-details/AgentSessions.tsx:127"]
    F --> G["setDetailEvents() packages/trueforge-ui/src/atoms/agent-details/AgentSessions.tsx:139"]
  end
```

Sources:
- `packages/trueforge-ui/src/atoms/agent-details/AgentSessions.tsx`: [34-168]()
- `packages/trueforge-ui/src/utils/sessionShareUrl.ts`: [93-144]()
- `packages/trueforge-ui/src/atoms/agent-details/types.ts`: [14-21]()

---

## 2. Agent Details Tabs, Overview & Metrics Views

An agent's detail view aggregates configurations, performance metrics, code snippets, and execution histories into tabbed navigation via `AgentDetailsTabs` `[packages/trueforge-ui/src/atoms/agent-details/AgentDetailsTabs.tsx:15-50]()`.

### Key Components & Data Flow

- **`AgentDetailsHeader`**: Renders breadcrumbs, the active agent name, and quick actions including session resumption and spec editing `[packages/trueforge-ui/src/atoms/agent-details/types.ts:37-55]()`.
- **`AgentMetricsView`**: Renders feature metric cards (`AgentMetricCard`), aggregate statistics (`AgentMetricStatistics`), and performance charts filtered by configurable time ranges (`SessionTimeRange`) `[packages/trueforge-ui/src/atoms/agent-details/AgentMetricsView.tsx:34-138]()`.

| Component / Type | Role | Key File Pointer |
| :--- | :--- | :--- |
| `AgentDetailsPageProps` | Defines top-level props binding the view to an `agentId`. | `packages/trueforge-ui/src/atoms/agent-details/types.ts:86-88` |
| `AgentMetricsViewProps` | Manages meters, error states, and time range selection for metrics. | `packages/trueforge-ui/src/atoms/agent-details/types.ts:124-133` |
| `AgentDetailsTabsProps` | Controls tab activation (`overview`, `sessions`, `schedules`, `code`, `metrics`). | `packages/trueforge-ui/src/atoms/agent-details/types.ts:96-102` |

```mermaid
graph TD
  subgraph "Natural Language Space"
    A["AgentDetailsPageContainer"] --> B["SelectMetricsTab"]
    B --> C["AgentMetricsContainer"]
  end

  subgraph "Code Entity Space"
    C --> D["AgentMetricsView packages/trueforge-ui/src/atoms/agent-details/AgentMetricsView.tsx:110"]
    D --> E["AgentMetricStatistics packages/trueforge-ui/src/atoms/agent-details/AgentMetricsView.tsx:34"]
    D --> F["AgentMetricCard packages/trueforge-ui/src/atoms/agent-details/AgentMetricsView.tsx:167"]
    D --> G["AgentMetricsTimeRangeFilter packages/trueforge-ui/src/atoms/agent-details/AgentMetricsView.tsx:137"]
  end
```

Sources:
- `packages/trueforge-ui/src/atoms/agent-details/AgentMetricsView.tsx`: [34-173]()
- `packages/trueforge-ui/src/atoms/agent-details/AgentDetailsTabs.tsx`: [15-50]()
- `packages/trueforge-ui/src/atoms/agent-details/types.ts`: [86-157]()

---

## 3. Schedules & Cadence Editor

The schedules subsystem permits recurring execution of agents based on cron expressions or calendar cadences. 

### Cadence & Form Validation

The schedule form fields and cadence utilities parse user inputs into valid server-consumable schedule objects. When rendered within the agent details page via `SchedulesPage`, schedule management binds directly to the active `agentId` `[packages/trueforge-ui/src/atoms/agent-details/AgentDetailsPage.tsx:130-130]()`.

Sources:
- `packages/trueforge-ui/src/atoms/agent-details/AgentDetailsPage.tsx`: [129-131]()

---

## 4. Tool Approval & Tool Call Containers

When agents invoke sensitive tools (e.g., shell execution, filesystem writes, or MCP tools), the UI halts execution and presents an interactive prompt via `ToolApprovalContainer` and `ToolCallContainer`.

### Tool Call Processing Pipeline

`ToolApprovalContainer` and `ToolCallContainer` handle validating user selections, parsing arguments, and submitting asynchronous user decisions back to the agent session thread.

```typescript
const onReasonSubmit = useCallback(() => {
  const reason = denialReason.trim();
  if (!reason) {
    setShowReasonError(true);
    return;
  }
  if (selectedDenyOptionId) {
    onSelectOption(selectedDenyOptionId, reason);
    onDenyOptionChange(null);
  }
}, [denialReason, onDenyOptionChange, onSelectOption, selectedDenyOptionId]);
```
*(Cited from `packages/trueforge-ui/src/containers/ToolApprovalContainer.tsx:73-83`)*

Sources:
- `packages/trueforge-ui/src/containers/ToolApprovalContainer.tsx`: [28-99]()
- `packages/trueforge-ui/src/containers/ToolCallContainer.tsx`: [61-110]()
- `packages/trueforge-ui/test/containers/ToolApprovalContainer.test.tsx`: [101-161]()

---

## 5. Shared UI Primitives & Renderers

The UI package includes robust primitives for dropdown menus, icons, and structural scaffolding.

### Dropdown Menu Primitive (`DropdownMenu.tsx`)
`DropdownMenu` implements portals (`themePortalRoot`), keyboard navigation (`ArrowDown`, `ArrowUp`, `Escape`, `Home`, `End`), and outside-click dismissal for popover menus `[packages/trueforge-ui/src/atoms/primitives/DropdownMenu.tsx:21-185]()`.

### Icon Registry (`IconRegistry.tsx`)
Icons are dynamically resolved through a centralized registry supporting Lucide icons alongside custom SVG registrations `[packages/trueforge-ui/src/icons/IconRegistry.tsx:100-212]()`.

Sources:
- `packages/trueforge-ui/src/atoms/primitives/DropdownMenu.tsx`: [21-185]()
- `packages/trueforge-ui/src/icons/IconRegistry.tsx`: [100-212]()

---

# Page: Theming & Styling

# Theming & Styling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/agent-composer-1.png](docs/images/agent-composer-1.png)
- [docs/images/agent-library-1.png](docs/images/agent-library-1.png)
- [docs/images/agent-library-with-composer-1.png](docs/images/agent-library-with-composer-1.png)
- [docs/images/single-agent-1.png](docs/images/single-agent-1.png)
- [docs/ui-sdk/guides/agent-modes.mdx](docs/ui-sdk/guides/agent-modes.mdx)
- [docs/ui-sdk/guides/layouts-and-theme.mdx](docs/ui-sdk/guides/layouts-and-theme.mdx)
- [packages/trueforge-ui/README.md](packages/trueforge-ui/README.md)
- [packages/trueforge-ui/src/atoms/Markdown.tsx](packages/trueforge-ui/src/atoms/Markdown.tsx)
- [packages/trueforge-ui/src/atoms/ToolApprovalBar.tsx](packages/trueforge-ui/src/atoms/ToolApprovalBar.tsx)
- [packages/trueforge-ui/src/atoms/lib/buttonClasses.ts](packages/trueforge-ui/src/atoms/lib/buttonClasses.ts)
- [packages/trueforge-ui/src/index.ts](packages/trueforge-ui/src/index.ts)
- [packages/trueforge-ui/src/theme/defaultSlots.ts](packages/trueforge-ui/src/theme/defaultSlots.ts)
- [packages/trueforge-ui/test/atoms/Markdown.test.tsx](packages/trueforge-ui/test/atoms/Markdown.test.tsx)
- [packages/trueforge-ui/test/publicUiExports.test.ts](packages/trueforge-ui/test/publicUiExports.test.ts)

</details>



This page covers the architectural design and technical implementation of TrueForge's styling system, including the `ThemeProvider`, semantic CSS design tokens, built-in brand presets, dark/light/system mode resolution, `brand.mode` configurations, button class helpers, and the Tailwind build pipeline.

---

## Theme Architecture & Semantic CSS Tokens

TrueForge uses a token-based theming engine where semantic configuration keys defined in TypeScript are transformed into kebab-cased CSS variables. These variables are injected onto a wrapper root container (`.aui-theme-root`), allowing for global modifications of colors, typography, spacing, and geometric radii without compiling custom CSS.

```mermaid
graph TD
    subgraph "TypeScript Space"
        A["ThemeConfig.tokens"]
        B["BrandConfig"]
    end

    subgraph "CSS Variable Space"
        C["--primary-button-bg"]
        D["--user-message-text"]
        E["--font-agent-ui"]
    end

    A -->|"Mapping Engine"| C
    A -->|"Mapping Engine"| D
    A -->|"Mapping Engine"| E
```
Sources: [docs/ui-sdk/guides/layouts-and-theme.mdx:63-81]()

Tokens are categorized functionally by their role in the UI component tree:
* **Surfaces:** `primaryBg`, `secondaryBg`, `sidebarBg`, `cardBg`, `topbarBg`
* **Inputs:** `inputBoxBg`, `inputBorder`, `focusRing`
* **Typography:** `textPrimary`, `textSecondary`, `fontFamily` (maps to `--font-agent-ui`)
* **Messages:** `userMessageBg`, `userMessageText`, `assistantMessageBg`
* **Actions:** `primaryButtonBg`, `secondaryButtonBg`, `ghostButtonHover`
* **Status:** `successBg`, `failureBg`, `warningBg`
* **Geometry:** `radius`, `composerRadius`, `scrollbarThumb`

Sources: [docs/ui-sdk/guides/layouts-and-theme.mdx:63-81]()

---

## Brand Presets & Modes (`brand.mode`)

TrueForge ships with four built-in brand presets that emulate popular AI assistant interfaces: `trueforge`, `claude`, `chatgpt`, and `gemini` [docs/ui-sdk/guides/layouts-and-theme.mdx:59-61](). 

Product chrome branding is governed by the `BrandConfig` type, which requires developers to select a `brand.mode` (`"icon-title"`, `"icon-only"`, or `"logo"`) before supplying the corresponding assets [docs/ui-sdk/guides/layouts-and-theme.mdx:68-84]().

```mermaid
graph LR
    subgraph "Natural Language & TS Space"
        BM["brand.mode: 'logo'"]
        BN["brand.name: 'Acme'"]
        BI["brand.icon"]
        BL["brand.logo"]
    end

    subgraph "Code Entity Space"
        RC["resolveBrandChrome()"]
        BLSlot["BrandLogo Slot"]
        WS["WelcomeScreen"]
        TLS["ThreadListShell"]
    end

    BM --> RC
    BN --> RC
    BI --> RC
    BL --> RC
    RC --> BLSlot
    BLSlot --> WS
    BLSlot --> TLS
```
Sources: [docs/ui-sdk/guides/layouts-and-theme.mdx:65-91]()

The required fields per `brand.mode` are summarized below:

| Look | `BrandMode` | Required Properties | Expanded Behavior | Collapsed Behavior |
| :--- | :--- | :--- | :--- | :--- |
| **Default** | *Omit `brand`* | — | TrueForge wordmark | TrueForge square mark |
| **Icon + Title** | `"icon-title"` | `name` (optional `icon`) | Square mark + title | Square mark |
| **Icon Only** | `"icon-only"` | `name`, `icon` | Square mark | Square mark |
| **Wide Logo** | `"logo"` | `name`, `icon`, `logo` | Wide logo asset | Square mark fallback |

Assets can also be defined with mode-independent `src` values or objects specifying distinct light and dark variants (`light` / `dark`) [docs/ui-sdk/guides/layouts-and-theme.mdx:66-69](), [docs/ui-sdk/guides/layouts-and-theme.mdx:143-169]().

Sources: [docs/ui-sdk/guides/layouts-and-theme.mdx:65-173]()

---

## Dark, Light, & System Modes

The `theme.mode` property controls whether the UI operates in `"light"`, `"dark"`, or `"system"` mode [docs/ui-sdk/guides/layouts-and-theme.mdx:77-77]().

* **System Mode (Default):** If omitted, the SDK detects the operating system preference and stores user toggles in `localStorage` under the key `aui-theme-preference`. Users retain the ability to switch themes dynamically via the UI chrome.
* **Locked Mode:** When explicitly configured to `"light"` or `"dark"`, the SDK forces synchronization with the host application's theme, and runtime manual toggles are disabled in the user interface [docs/ui-sdk/guides/layouts-and-theme.mdx:129-138]().

Sources: [docs/ui-sdk/guides/layouts-and-theme.mdx:129-138]()

---

## Button Class Helpers (`auiButtonClass`)

To maintain design consistency across native HTML buttons and internal SDK primitives without hardcoding atomic utility strings, `trueforge-ui` provides the `auiButtonClass` helper function [packages/trueforge-ui/src/atoms/lib/buttonClasses.ts:33-37]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        ABC["auiButtonClass()"]
        BC["baseClasses"]
        VC["variantClasses"]
        SC["sizeClasses"]
        CN["cn() utility"]
    end

    ABC --> BC
    ABC --> VC
    ABC --> SC
    BC --> CN
    VC --> CN
    SC --> CN
```
Sources: [packages/trueforge-ui/src/atoms/lib/buttonClasses.ts:1-37]()

The helper accepts variants (`AuiButtonVariant`: `'primary'`, `'secondary'`, `'ghost'`, `'destructive'`) and sizes (`AuiButtonSize`: `'large'`, `'small'`, `'icon'`) [packages/trueforge-ui/src/atoms/lib/buttonClasses.ts:3-4](). It merges base interactive states (focus rings, cursor pointers, opacity transitions) with semantic token background classes [packages/trueforge-ui/src/atoms/lib/buttonClasses.ts:6-24]().

Sources: [packages/trueforge-ui/src/atoms/lib/buttonClasses.ts:1-37]()

---

## Tailwind Build Pipeline & Stable CSS Classes

`trueforge-ui` is built on top of `assistant-ui` and relies on Tailwind CSS variable conventions and shadcn/ui primitives [packages/trueforge-ui/README.md:9-9](). Host applications integrating the SDK must include Tailwind CSS in their build pipeline to compile utility classes correctly [packages/trueforge-ui/README.md:53-55]().

For automated testing and custom CSS scoping, stable class names are preserved across components:
* `.aui-root`: The top-level container boundary.
* `.aui-markdown`: Encapsulates rendered markdown output blocks.
* `.aui-syntax-highlighter`: Targets code snippet containers.
* `.aui-openui`: Scopes generative UI components.
* `.aui-tool-approval-bar`: Identifies tool execution confirmation bars [packages/trueforge-ui/src/atoms/ToolApprovalBar.tsx:82-82]().

Sources: [packages/trueforge-ui/README.md:53-62](), [packages/trueforge-ui/src/atoms/ToolApprovalBar.tsx:82-82]()

---

# Page: Agent Modes, Composer & Agent Library

# Agent Modes, Composer & Agent Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/pre/agent-config-clickable-sections.md](.changeset/pre/agent-config-clickable-sections.md)
- [.changeset/pre/agent-model-settings-dropdown.md](.changeset/pre/agent-model-settings-dropdown.md)
- [packages/trueforge-ui/src/atoms/AgentsLibrary.tsx](packages/trueforge-ui/src/atoms/AgentsLibrary.tsx)
- [packages/trueforge-ui/src/atoms/SaveAgentButton.tsx](packages/trueforge-ui/src/atoms/SaveAgentButton.tsx)
- [packages/trueforge-ui/src/atoms/SaveAgentForm.tsx](packages/trueforge-ui/src/atoms/SaveAgentForm.tsx)
- [packages/trueforge-ui/src/atoms/agent-details/AgentSessionListRow.tsx](packages/trueforge-ui/src/atoms/agent-details/AgentSessionListRow.tsx)
- [packages/trueforge-ui/src/atoms/draft/AgentConfigEditors.tsx](packages/trueforge-ui/src/atoms/draft/AgentConfigEditors.tsx)
- [packages/trueforge-ui/src/atoms/draft/AgentConfigPanel.tsx](packages/trueforge-ui/src/atoms/draft/AgentConfigPanel.tsx)
- [packages/trueforge-ui/src/atoms/draft/AgentMcpEditorContent.tsx](packages/trueforge-ui/src/atoms/draft/AgentMcpEditorContent.tsx)
- [packages/trueforge-ui/src/atoms/draft/AgentResourceConfigModal.tsx](packages/trueforge-ui/src/atoms/draft/AgentResourceConfigModal.tsx)
- [packages/trueforge-ui/src/atoms/draft/AgentResourceEditorContent.tsx](packages/trueforge-ui/src/atoms/draft/AgentResourceEditorContent.tsx)
- [packages/trueforge-ui/src/atoms/draft/AgentRuntimeConfigDrawer.tsx](packages/trueforge-ui/src/atoms/draft/AgentRuntimeConfigDrawer.tsx)
- [packages/trueforge-ui/src/atoms/draft/AgentRuntimeConfigFields.tsx](packages/trueforge-ui/src/atoms/draft/AgentRuntimeConfigFields.tsx)
- [packages/trueforge-ui/src/atoms/draft/AgentRuntimeEditorContent.tsx](packages/trueforge-ui/src/atoms/draft/AgentRuntimeEditorContent.tsx)
- [packages/trueforge-ui/src/atoms/draft/AgentSkillsEditorContent.tsx](packages/trueforge-ui/src/atoms/draft/AgentSkillsEditorContent.tsx)
- [packages/trueforge-ui/src/atoms/draft/DraftCompositeSelector.tsx](packages/trueforge-ui/src/atoms/draft/DraftCompositeSelector.tsx)
- [packages/trueforge-ui/src/atoms/draft/DraftSpecPreferenceBridge.tsx](packages/trueforge-ui/src/atoms/draft/DraftSpecPreferenceBridge.tsx)
- [packages/trueforge-ui/src/atoms/draft/SkillVersionSelector.tsx](packages/trueforge-ui/src/atoms/draft/SkillVersionSelector.tsx)
- [packages/trueforge-ui/src/atoms/primitives/PopoverSelect.tsx](packages/trueforge-ui/src/atoms/primitives/PopoverSelect.tsx)
- [packages/trueforge-ui/src/atoms/schedules/ScheduleFormDrawer.tsx](packages/trueforge-ui/src/atoms/schedules/ScheduleFormDrawer.tsx)
- [packages/trueforge-ui/src/atoms/schedules/ScheduleFormFields.tsx](packages/trueforge-ui/src/atoms/schedules/ScheduleFormFields.tsx)
- [packages/trueforge-ui/src/atoms/schedules/ScheduleStatusBadge.tsx](packages/trueforge-ui/src/atoms/schedules/ScheduleStatusBadge.tsx)
- [packages/trueforge-ui/src/atoms/schedules/SchedulesPage.tsx](packages/trueforge-ui/src/atoms/schedules/SchedulesPage.tsx)
- [packages/trueforge-ui/src/atoms/schedules/TestScheduleScreen.tsx](packages/trueforge-ui/src/atoms/schedules/TestScheduleScreen.tsx)
- [packages/trueforge-ui/src/containers/AgentConfigDrawerContainer.tsx](packages/trueforge-ui/src/containers/AgentConfigDrawerContainer.tsx)
- [packages/trueforge-ui/src/containers/SettingsBuilder/AddMcpServerForm.tsx](packages/trueforge-ui/src/containers/SettingsBuilder/AddMcpServerForm.tsx)
- [packages/trueforge-ui/src/containers/SettingsBuilder/ConnectorDetails.tsx](packages/trueforge-ui/src/containers/SettingsBuilder/ConnectorDetails.tsx)
- [packages/trueforge-ui/src/containers/SettingsBuilder/ConnectorSettings.tsx](packages/trueforge-ui/src/containers/SettingsBuilder/ConnectorSettings.tsx)
- [packages/trueforge-ui/src/containers/SettingsBuilder/ModelSettings.tsx](packages/trueforge-ui/src/containers/SettingsBuilder/ModelSettings.tsx)
- [packages/trueforge-ui/src/containers/SettingsBuilder/SkillSettings.tsx](packages/trueforge-ui/src/containers/SettingsBuilder/SkillSettings.tsx)
- [packages/trueforge-ui/src/plugins/trueforge-agent-server-adapter/builderServer.ts](packages/trueforge-ui/src/plugins/trueforge-agent-server-adapter/builderServer.ts)
- [packages/trueforge-ui/src/server/createTrueFoundryServer.ts](packages/trueforge-ui/src/server/createTrueFoundryServer.ts)
- [packages/trueforge-ui/src/server/draftSpecPreferences.ts](packages/trueforge-ui/src/server/draftSpecPreferences.ts)
- [packages/trueforge-ui/test/atoms/AgentsLibrary.test.tsx](packages/trueforge-ui/test/atoms/AgentsLibrary.test.tsx)
- [packages/trueforge-ui/test/atoms/SaveAgentButton.test.tsx](packages/trueforge-ui/test/atoms/SaveAgentButton.test.tsx)
- [packages/trueforge-ui/test/atoms/SessionsPage.test.tsx](packages/trueforge-ui/test/atoms/SessionsPage.test.tsx)
- [packages/trueforge-ui/test/atoms/draft/AgentConfigEditors.test.tsx](packages/trueforge-ui/test/atoms/draft/AgentConfigEditors.test.tsx)
- [packages/trueforge-ui/test/atoms/draft/AgentConfigPanel.test.tsx](packages/trueforge-ui/test/atoms/draft/AgentConfigPanel.test.tsx)
- [packages/trueforge-ui/test/atoms/draft/AgentMcpEditorContent.search.test.tsx](packages/trueforge-ui/test/atoms/draft/AgentMcpEditorContent.search.test.tsx)
- [packages/trueforge-ui/test/atoms/draft/DraftCatalogProvider.test.tsx](packages/trueforge-ui/test/atoms/draft/DraftCatalogProvider.test.tsx)
- [packages/trueforge-ui/test/atoms/draft/DraftCompositeSelector.test.tsx](packages/trueforge-ui/test/atoms/draft/DraftCompositeSelector.test.tsx)
- [packages/trueforge-ui/test/atoms/schedules/ScheduleFormDrawer.test.tsx](packages/trueforge-ui/test/atoms/schedules/ScheduleFormDrawer.test.tsx)
- [packages/trueforge-ui/test/atoms/schedules/SchedulesPage.test.tsx](packages/trueforge-ui/test/atoms/schedules/SchedulesPage.test.tsx)
- [packages/trueforge-ui/test/containers/AgentConfigDrawerContainer.test.tsx](packages/trueforge-ui/test/containers/AgentConfigDrawerContainer.test.tsx)
- [packages/trueforge-ui/test/containers/SettingsBuilder/AddMcpServerForm.test.tsx](packages/trueforge-ui/test/containers/SettingsBuilder/AddMcpServerForm.test.tsx)
- [packages/trueforge-ui/test/containers/SettingsBuilder/ConnectorDetails.test.tsx](packages/trueforge-ui/test/containers/SettingsBuilder/ConnectorDetails.test.tsx)
- [packages/trueforge-ui/test/containers/SettingsBuilder/ConnectorSettings.test.tsx](packages/trueforge-ui/test/containers/SettingsBuilder/ConnectorSettings.test.tsx)
- [packages/trueforge-ui/test/plugins/trueforge-agent-server-adapter/harnessBuilderServer.test.ts](packages/trueforge-ui/test/plugins/trueforge-agent-server-adapter/harnessBuilderServer.test.ts)
- [packages/trueforge-ui/test/server/createTrueFoundryServer.test.ts](packages/trueforge-ui/test/server/createTrueFoundryServer.test.ts)
- [packages/trueforge-ui/test/server/draftSpecPreferences.test.ts](packages/trueforge-ui/test/server/draftSpecPreferences.test.ts)

</details>



This page documents the agent selection, configuration, and composition architecture within `trueforge-ui`. It covers the four operational agent modes for the UI shell, draft specification preferences, the agents library and composer components, agent configuration editors, and the `SaveAgentButton` workflow.

## Agent Modes (`AgentConfig`)

The `AgentConfig` type determines which agent-selection and composition affordances the UI shell exposes to the user. This configuration is passed to `ShellModeProvider` and dictates whether users can browse a library, compose new agents, or are locked to a single named identity [docs/ui-sdk/guides/agent-modes.mdx:6-14](), [packages/trueforge-ui/src/server/ShellModeContext.tsx:15-19]().

| Mode | Library Access | Composer Access | New Chat Support |
| :--- | :--- | :--- | :--- |
| `SingleAgent` | No | No | Yes |
| `AgentLibrary` | Yes | No | No |
| `AgentComposer` | No | Yes | Yes |
| `AgentLibraryWithComposer` (Default) | Yes | Yes | Yes |

*Source: [docs/ui-sdk/guides/agent-modes.mdx:16-21]()*

### Mode Implementation Details
- **`SingleAgent`**: Pins the UI to a specific named agent configured through the `name` parameter [docs/ui-sdk/guides/agent-modes.mdx:9](). All selection controls are hidden, preventing users from switching agents or opening the agent composer [docs/ui-sdk/guides/agent-modes.mdx:23-25](), [packages/trueforge-ui/src/server/ShellModeContext.tsx:127-135]().
- **`AgentLibrary`**: Users can chat with agents already saved in the library but cannot create new agents. The "New Chat" option is disabled, making it ideal for restricted deployment environments [docs/ui-sdk/guides/agent-modes.mdx:41-43]().
- **`AgentComposer`**: Users can create a new agent by selecting a model, skills, and MCP servers, then save the configured agent to the library for future use [docs/ui-sdk/guides/agent-modes.mdx:31-33]().
- **`AgentLibraryWithComposer`**: The default mode. Users can choose an existing agent from the library or create a fresh agent using the composer [docs/ui-sdk/guides/agent-modes.mdx:49-51]().

### Shell Mode State Machine
The `ShellMode` state tracks the active chat binding, distinguishing between immutable (library-bound) and mutable (draft/composer) states [packages/trueforge-ui/src/server/ShellModeContext.tsx:29-41]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        Idle["IdleLanding"]
        Drafting["ComposingDraftAgent"]
        LibraryChat["ChattingLibraryAgent"]
    end

    subgraph "Code Entity Space"
        ShellModeContext["ShellModeContext.tsx"]
        initialMode["initialMode()"]
        selectLibraryAgent["selectLibraryAgent()"]
        bindMutableAgent["bindMutableAgent()"]
        
        Idle -- "selectLibraryAgent({isMutable:true})" --> Drafting
        Idle -- "selectLibraryAgent({isMutable:false})" --> LibraryChat
        Drafting -- "bindMutableAgent()" --> LibraryChat
    end

    ShellModeContext -.->|manages| initialMode
    initialMode -.->|returns| ShellMode["ShellMode { status: 'active', isMutable: boolean }"]
```
Sources: [packages/trueforge-ui/src/server/ShellModeContext.tsx:29-41](), [packages/trueforge-ui/src/server/ShellModeContext.tsx:126-147]()

---

## Draft Spec Preferences & Persistence Flow

When operating in composer modes, user choices (such as model selection, enabled skills, and MCP connectors) are persisted to `localStorage` so they can seed future "New Chat" sessions.

### Persistence Flow
1. **Selection**: `selectDraftSpecPreferences` filters an `AgentSpec` to keep only the choices relevant for seeding (model, skills, `mcpServers`, config) [packages/trueforge-ui/src/server/draftSpecPreferences.ts:41-48]().
2. **Storage**: `writeDraftSpecPreferences` serializes the spec to the `localStorage` key `tfy-aui-draft-spec-preferences` [packages/trueforge-ui/src/server/draftSpecPreferences.ts:3-83]().
3. **Reconciliation**: The `DraftSpecPreferenceBridge` component ensures stored preferences remain valid against the current server catalog. If a previously selected model or skill is no longer available, it is filtered out [packages/trueforge-ui/src/atoms/draft/DraftSpecPreferenceBridge.tsx:27-72]().

Sources: [packages/trueforge-ui/src/server/draftSpecPreferences.ts:1-94](), [packages/trueforge-ui/src/atoms/draft/DraftSpecPreferenceBridge.tsx:89-141]()

---

## Agents Library & Composer Components

The UI SDK provides dedicated components for browsing saved agents and composing interactions.

### Agents Library & Button
- **`AgentsLibraryButton`**: Renders a sidebar or rail button displaying the total count badge (via `searchAgents`) and opens the library dialog when clicked [packages/trueforge-ui/src/atoms/AgentsLibraryButton.js:17-78]().
- **`AgentsLibrary`**: Provides a searchable modal interface listing all saved agents [packages/trueforge-ui/src/atoms/AgentsLibrary.tsx:159-160](). Each row displays model badges, connector counts, skill counts, and actions for **Try** (immutable binding) or **Edit** (mutable composer mode) [packages/trueforge-ui/src/atoms/AgentsLibrary.tsx:111-174](), [packages/trueforge-ui/test/atoms/AgentsLibrary.test.tsx:138-182]().

### Composer Components
- **`ComposerShell`**: The core structural container for the chat input box, dropzones, action buttons, model indicators, and gradient hairpins [packages/trueforge-ui/src/atoms/ComposerShell.tsx:24-83]().
- **`ComposerContainer`**: Wraps assistant-ui primitives with TrueFoundry runtime hooks, handling busy states, cancellation, pause views (e.g., `McpAuthContainer`, `AskUserContainer`), and injecting draft catalog providers when spec mutation is enabled [packages/trueforge-ui/src/containers/ComposerContainer.tsx:21-137]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserComposer["Composer Container"]
        ShellUI["Composer Shell UI"]
        LibraryView["Agents Library Modal"]
    end

    subgraph "Code Entity Space"
        ComposerContainer["ComposerContainer.tsx"]
        ComposerShell["ComposerShell.tsx"]
        AgentsLibrary["AgentsLibrary.tsx"]
        AgentsLibraryButton["AgentsLibraryButton.tsx"]
        
        UserComposer --> ComposerContainer
        ShellUI --> ComposerShell
        LibraryView --> AgentsLibrary
        AgentsLibraryButton --> AgentsLibrary
    end

    ComposerContainer -.->|renders| ComposerShell
    AgentsLibraryButton -.->|triggers| AgentsLibrary
```
Sources: [packages/trueforge-ui/src/atoms/AgentsLibrary.tsx:1-200](), [packages/trueforge-ui/src/atoms/AgentsLibraryButton.js:12-80](), [packages/trueforge-ui/src/atoms/ComposerShell.tsx:24-83](), [packages/trueforge-ui/src/containers/ComposerContainer.tsx:21-137]()

---

## Agent Config Editors & Modals

When creating or modifying agents in the composer, specialized editors and selectors allow fine-tuning of model parameters, instructions, and tools.

### Key Configuration Components
- **`AgentConfigPanel`**: This component serves as the primary display for an agent's configuration summary. It shows the selected model, its parameters, enabled MCP servers, and skills. It also provides buttons to open more detailed editors for each section [packages/trueforge-ui/src/atoms/draft/AgentConfigPanel.tsx:29-42]().
- **`AgentConfigEditors`**: This component acts as a router for different configuration editors, rendering the appropriate modal or drawer based on the `editor` prop. It manages the state for loading MCP tools and connectors [packages/trueforge-ui/src/atoms/draft/AgentConfigEditors.tsx:15-32]().
    - **`AgentModelConfigModal`**: Used for selecting models and configuring model-specific parameters like `maxTokens`, `temperature`, `topP`, `topK`, and `reasoningEffort` [packages/trueforge-ui/src/atoms/draft/AgentConfigEditors.tsx:173-179]().
    - **`AgentRuntimeConfigDrawer`**: Allows configuration of runtime settings such as sandbox enablement, large tool response handling, dynamic sub-agents, generative UI, and asking user questions [packages/trueforge-ui/src/atoms/draft/AgentConfigPanel.tsx:23-24](), [packages/trueforge-ui/src/atoms/draft/AgentRuntimeConfigFields.tsx:1-100]().
    - **`AgentInstructionsDrawer`**: Provides an interface to edit the agent's instructions and initial user messages [packages/trueforge-ui/src/atoms/draft/AgentConfigEditors.tsx:163-171]().
    - **`AgentResourceConfigModal`**: A generic modal for managing resources, specifically used for MCP servers and skills.
        - **`AgentMcpEditorContent`**: Manages attached connectors (MCP servers) with search filtering, checkbox toggling, and inline OAuth connection flows for unauthenticated DCR connectors (`ConnectorConnectButton`, `isUnauthenticatedDcrConnector`) [packages/trueforge-ui/src/atoms/draft/AgentMcpEditorContent.tsx:66-182](). It also handles tool selection for the active connector [packages/trueforge-ui/src/atoms/draft/AgentMcpEditorContent.tsx:106-176]().
        - **`AgentSkillsEditorContent`**: Manages attached skills, allowing users to select and configure them [packages/trueforge-ui/src/atoms/draft/AgentSkillsEditorContent.tsx:1-100]().
- **`DraftModelCatalogPanel`**: Integrates model catalogs to select model identifiers, view model pricing, and configure context limits.

```mermaid
graph TD
    subgraph "Natural Language Space"
        AgentConfigSummary["Agent Configuration Summary"]
        ModelEditor["Model Editor"]
        RuntimeEditor["Runtime Editor"]
        InstructionsEditor["Instructions Editor"]
        McpEditor["MCP Server Editor"]
        SkillsEditor["Skills Editor"]
    end

    subgraph "Code Entity Space"
        AgentConfigPanel["AgentConfigPanel.tsx"]
        AgentConfigEditors["AgentConfigEditors.tsx"]
        AgentModelConfigModal["AgentModelConfigModal.tsx"]
        AgentRuntimeConfigDrawer["AgentRuntimeConfigDrawer.tsx"]
        AgentInstructionsDrawer["AgentInstructionsDrawer.tsx"]
        AgentResourceConfigModal["AgentResourceConfigModal.tsx"]
        AgentMcpEditorContent["AgentMcpEditorContent.tsx"]
        AgentSkillsEditorContent["AgentSkillsEditorContent.tsx"]
    end

    AgentConfigSummary --> AgentConfigPanel
    AgentConfigPanel -- "onOpenEditor('model')" --> AgentConfigEditors
    AgentConfigPanel -- "onOpenEditor('runtime')" --> AgentConfigEditors
    AgentConfigPanel -- "onOpenEditor('instructions')" --> AgentConfigEditors
    AgentConfigPanel -- "onOpenEditor('mcp')" --> AgentConfigEditors
    AgentConfigPanel -- "onOpenEditor('skills')" --> AgentConfigEditors

    AgentConfigEditors -- "editor='model' or 'model-settings'" --> AgentModelConfigModal
    AgentConfigEditors -- "editor='runtime'" --> AgentRuntimeConfigDrawer
    AgentConfigEditors -- "editor='instructions'" --> AgentInstructionsDrawer
    AgentConfigEditors -- "editor='mcp' or 'skills'" --> AgentResourceConfigModal

    AgentResourceConfigModal -- "editor='mcp'" --> AgentMcpEditorContent
    AgentResourceConfigModal -- "editor='skills'" --> AgentSkillsEditorContent
```
Sources:
- [packages/trueforge-ui/src/atoms/draft/AgentConfigPanel.tsx:29-42]()
- [packages/trueforge-ui/src/atoms/draft/AgentConfigEditors.tsx:15-32]()
- [packages/trueforge-ui/src/atoms/draft/AgentConfigEditors.tsx:173-179]()
- [packages/trueforge-ui/src/atoms/draft/AgentConfigPanel.tsx:23-24]()
- [packages/trueforge-ui/src/atoms/draft/AgentRuntimeConfigFields.tsx:1-100]()
- [packages/trueforge-ui/src/atoms/draft/AgentConfigEditors.tsx:163-171]()
- [packages/trueforge-ui/src/atoms/draft/AgentMcpEditorContent.tsx:66-182]()
- [packages/trueforge-ui/src/atoms/draft/AgentMcpEditorContent.tsx:106-176]()
- [packages/trueforge-ui/src/atoms/draft/AgentSkillsEditorContent.tsx:1-100]()

---

## SaveAgentButton Flow

The `SaveAgentButton` facilitates the transition from a draft (mutable) agent session to a saved library (immutable) agent.

### Save Lifecycle
1. **Validation**: The button is hidden if the shell is locked (`SingleAgent`) or if the draft lacks a valid selected model [packages/trueforge-ui/src/atoms/SaveAgentButton.tsx:134-151]().
2. **Spec Flushing**: Before saving, the UI calls `useTrueFoundryFlushAgentSpec` to synchronize any pending edits (such as instructions or parameters) with the runtime state [packages/trueforge-ui/src/atoms/SaveAgentButton.tsx:180-200]().
3. **Server Submission**: Invokes `builder.saveAgent(request)` with the finalized `AgentSpec` [packages/trueforge-ui/src/atoms/SaveAgentButton.tsx:201](). The `createHarnessBuilderServer` function in `builderServer.ts` implements the `saveAgent` method, which calls the `client.agents.create` or `client.agents.update` SDK methods based on the `intent` [packages/trueforge-ui/src/plugins/trueforge-agent-server-adapter/builderServer.ts:132-146]().
4. **Binding**: Upon success, `bindMutableAgent` updates the active chat identity to the newly created agent ID without remounting the entire UI component hierarchy [packages/trueforge-ui/src/server/ShellModeContext.tsx:75]().

```mermaid
sequenceDiagram
    participant User as User
    participant SaveBtn as SaveAgentButton.tsx
    participant Runtime as @truefoundry/assistant-ui-runtime
    participant BuilderServer as builderServer.ts
    participant TrueForgeSDK as @truefoundry/trueforge-sdk
    participant Shell as ShellModeContext.tsx

    User->>SaveBtn: Click "Save Agent"
    SaveBtn->>Runtime: useTrueFoundryFlushAgentSpec()
    Runtime-->>SaveBtn: Flushed AgentSpec
    SaveBtn->>BuilderServer: saveAgent(AgentSpec, intent)
    BuilderServer->>TrueForgeSDK: client.agents.create() or client.agents.update()
    TrueForgeSDK-->>BuilderServer: { data: { id, name } }
    BuilderServer-->>SaveBtn: { agentId, name }
    SaveBtn->>Shell: bindMutableAgent(agentId, spec)
    Note over Shell: Session continues as <br/>named immutable agent
```
Sources: [packages/trueforge-ui/src/atoms/SaveAgentButton.tsx:177-201](), [packages/trueforge-ui/src/server/ShellModeContext.tsx:71-75](), [packages/trueforge-ui/src/plugins/trueforge-agent-server-adapter/builderServer.ts:132-146]()

---

# Page: TrueForge Agent Server Adapter

# TrueForge Agent Server Adapter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/theme-chatgpt.png](docs/images/theme-chatgpt.png)
- [docs/images/theme-claude.png](docs/images/theme-claude.png)
- [docs/images/theme-gemini.png](docs/images/theme-gemini.png)
- [docs/ui-sdk/setup-custom-servers/connect-with-truefoundry.mdx](docs/ui-sdk/setup-custom-servers/connect-with-truefoundry.mdx)
- [docs/ui-sdk/setup-custom-servers/custom-server.mdx](docs/ui-sdk/setup-custom-servers/custom-server.mdx)
- [docs/ui-sdk/setup-custom-servers/server-contract.mdx](docs/ui-sdk/setup-custom-servers/server-contract.mdx)
- [docs/ui-sdk/setup-custom-ui/mcp-oauth.mdx](docs/ui-sdk/setup-custom-ui/mcp-oauth.mdx)
- [docs/ui-sdk/setup-custom-ui/slot-overrides.mdx](docs/ui-sdk/setup-custom-ui/slot-overrides.mdx)
- [packages/frontend/index.html](packages/frontend/index.html)
- [packages/frontend/package.json](packages/frontend/package.json)
- [packages/frontend/src/App.tsx](packages/frontend/src/App.tsx)
- [packages/frontend/src/index.css](packages/frontend/src/index.css)
- [packages/trueforge-core/AGENTS.md](packages/trueforge-core/AGENTS.md)
- [packages/trueforge-core/README.md](packages/trueforge-core/README.md)
- [packages/trueforge-core/scripts/check-dist.mjs](packages/trueforge-core/scripts/check-dist.mjs)
- [packages/trueforge-sdk/README.md](packages/trueforge-sdk/README.md)
- [packages/trueforge-ui/src/containers/TrueForgeUI.tsx](packages/trueforge-ui/src/containers/TrueForgeUI.tsx)
- [packages/trueforge-ui/src/containers/TrueFoundryChatProvider.tsx](packages/trueforge-ui/src/containers/TrueFoundryChatProvider.tsx)
- [packages/trueforge-ui/src/plugins/trueforge-agent-server-adapter/agentSessionsServer.ts](packages/trueforge-ui/src/plugins/trueforge-agent-server-adapter/agentSessionsServer.ts)
- [packages/trueforge-ui/src/plugins/trueforge-agent-server-adapter/chatServer.ts](packages/trueforge-ui/src/plugins/trueforge-agent-server-adapter/chatServer.ts)
- [packages/trueforge-ui/src/server/TrueForgeServerConfig.ts](packages/trueforge-ui/src/server/TrueForgeServerConfig.ts)
- [packages/trueforge-ui/test/containers/TrueFoundryChatProvider.test.tsx](packages/trueforge-ui/test/containers/TrueFoundryChatProvider.test.tsx)
- [packages/trueforge-ui/test/plugins/trueforge-agent-server-adapter/agentSessionsServer.test.ts](packages/trueforge-ui/test/plugins/trueforge-agent-server-adapter/agentSessionsServer.test.ts)
- [packages/trueforge-ui/test/plugins/trueforge-agent-server-adapter/harnessServer.test.ts](packages/trueforge-ui/test/plugins/trueforge-agent-server-adapter/harnessServer.test.ts)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



The `trueforge-agent-server-adapter` is a specialized plugin within the `trueforge-ui` package that bridges the React-based User Interface to the TrueForge Hono API. It implements the `AgentUIServer` contract, allowing the UI to interact with sessions, agents, and catalogs via the `trueforge-sdk` [docs/ui-sdk/setup-custom-servers/server-contract.mdx:6-31]().

## Architecture Overview

The adapter serves as a translation layer. It converts the UI's generic types (e.g., `HarnessAgentSpec`) into the specific API structures expected by the TrueForge backend (e.g., `TrueForgeApi.AgentSpec`). It also handles the normalization of null values and flat pagination results [packages/trueforge-ui/src/plugins/trueforge-agent-server-adapter/chatServer.ts:1-13]().

### Data Flow Diagram
The following diagram illustrates how a UI action flows through the adapter and SDK to the server, bridging the natural language space to code entity space.

"UI-to-Server Translation Flow"
```mermaid
graph TD
    subgraph "Natural Language Space (UI)"
        UI_Comp["ThreadListContainer"]
        UI_Req["createSession(request)"]
    end

    subgraph "Code Entity Space (Adapter & SDK)"
        Adapter["chatServer.ts"]
        ToHarness["toHarnessAgentSpec()"]
        SDK["client.sessions.create()"]
    end

    subgraph "Server Space (Hono API)"
        Route["POST /api/v1/sessions"]
        API["sessions.ts"]
        Store["ISessionStore"]
    end

    UI_Comp -->|invokes| Adapter
    Adapter -->|transforms| ToHarness
    ToHarness -->|calls| SDK
    SDK -->|POST request| Route
    Route -->|handles| API
    API -->|persists| Store
```
**Sources:** [packages/trueforge-ui/src/plugins/trueforge-agent-server-adapter/chatServer.ts:161-173](), [packages/trueforge-ui/test/plugins/trueforge-agent-server-adapter/harnessServer.test.ts:39-44]()

## Key Components

### 1. Chat and Builder Servers
The adapter decomposes the server interaction into two primary roles:
*   **ChatServer**: Handles runtime operations like `createSession`, `listTurns`, and `createTurn` (streaming). It translates `TurnInputItem` types (messages, tool approvals, responses) into the wire format [packages/trueforge-ui/src/plugins/trueforge-agent-server-adapter/chatServer.ts:166-297]().
*   **BuilderServer**: Manages the configuration of agents, including searching for existing agents and saving new ones [docs/ui-sdk/setup-custom-servers/server-contract.mdx:39-43]().

**Sources:** [packages/trueforge-ui/src/plugins/trueforge-agent-server-adapter/chatServer.ts:166-297](), [docs/ui-sdk/setup-custom-servers/server-contract.mdx:39-43]()

### 2. Agent Sessions Server
The `agentSessionsServer` provides methods for managing agent-related sessions, including listing sessions, retrieving agent details, and fetching code snippets for agents. It maps the TrueForge SDK's `sessions` and `agents` APIs to the UI's `AgentSessionsServer` contract.

The `createHarnessAgentSessionsServer` function [packages/trueforge-ui/src/plugins/trueforge-agent-server-adapter/agentSessionsServer.ts:44-90]() is responsible for creating an instance of this server. It uses the `TrueForge` SDK client to interact with the backend.

Key functionalities include:
*   `getAgent({ agentId })`: Retrieves details for a specific agent [packages/trueforge-ui/src/plugins/trueforge-agent-server-adapter/agentSessionsServer.ts:50-56]().
*   `getCodeSnippets({ agentId })`: Fetches code snippets for integrating with a given agent [packages/trueforge-ui/src/plugins/trueforge-agent-server-adapter/agentSessionsServer.ts:57-66]().
*   `listSessions(requestParams)`: Lists sessions, applying filters like `agentId`, `startTimestamp`, and `endTimestamp` [packages/trueforge-ui/src/plugins/trueforge-agent-server-adapter/agentSessionsServer.ts:67-81]().
*   `listSessionEvents({ sessionId, pageToken, limit })`: Retrieves events for a specific session [packages/trueforge-ui/src/plugins/trueforge-agent-server-adapter/agentSessionsServer.ts:82-88]().

The `toSessionListEntry` function [packages/trueforge-ui/src/plugins/trueforge-agent-server-adapter/agentSessionsServer.ts:24-41]() transforms the raw `TrueForgeApi.Session` object into a `HarnessSessionListEntry`, which includes UI-specific flags like `isCreateAgent` and `isMutable`.

**Sources:** [packages/trueforge-ui/src/plugins/trueforge-agent-server-adapter/agentSessionsServer.ts:1-90](), [packages/trueforge-ui/test/plugins/trueforge-agent-server-adapter/agentSessionsServer.test.ts:9-125]()

### 3. Custom Action Renderers
The UI utilizes specialized containers and context providers to render custom tool interactions and pause states. These bridge the "Code Entity Space" of tool results to the "Natural Language Space" of user interface elements using `CustomActionRenderersProvider` and `CustomActionContainer` [docs/ui-sdk/setup-custom-ui/slot-overrides.mdx]().

| UI Component / Provider | Purpose | Code Reference |
| :--- | :--- | :--- |
| `CustomActionRenderersProvider` | Context provider injecting custom component renderers for client-side tools keyed by name. | [docs/ui-sdk/setup-custom-ui/slot-overrides.mdx]() |
| `CustomActionContainer` | Orchestrates the mounting of registered custom action renderers when a pending tool response matches. | [docs/ui-sdk/setup-custom-ui/slot-overrides.mdx]() |
| `ToolApprovalContainer` | Renders approval options, denies, and reasons for server-mediated tools. | [docs/ui-sdk/setup-custom-ui/slot-overrides.mdx]() |

**Sources:** [docs/ui-sdk/setup-custom-ui/slot-overrides.mdx]()

### 4. Catalog Adapters
The adapter includes modules to map UI-side "Connectors," "Skills," and "Models" to their respective SDK calls. For example, `toUiAgentSpec` strips UI-only IDs from MCP mounts before they are sent to the backend, as the Harness/TrueForge backend keys MCP mounts by name [packages/trueforge-ui/src/plugins/trueforge-agent-server-adapter/chatServer.ts:42-61]().

**Sources:** [packages/trueforge-ui/src/plugins/trueforge-agent-server-adapter/chatServer.ts:42-79]()

## Implementation Detail: Custom Action & Tool Pause Flow

The custom action renderer mechanism handles tools that pause execution and prompt the user for input (such as `secret_select` or `ask_user_question`).

### Code-to-Code Entity Mapping
This diagram maps the internal React components and providers within the adapter to the underlying tool response hooks.

"Custom Action Rendering and Resume Flow"
```mermaid
sequenceDiagram
    participant UI as CustomActionContainer
    participant Ctxt as CustomActionRenderersContext
    participant Renderer as SecretSelectProbe
    participant Hook as useTrueFoundryToolResponses
    participant Server as AgentChatServer

    UI->>Ctxt: useOptionalCustomActionRenderers()
    Ctxt-->>UI: renderers map
    UI->>Hook: useTrueFoundryToolResponses()
    Hook-->>UI: pending tool calls list
    UI->>Renderer: render component with (args, disabled, onSubmit)
    Renderer->>UI: onSubmit(content)
    UI->>Hook: respond({ toolCallId, content })
    Hook->>Server: createTurn({ type: "user.tool_response", ... })
```
**Sources:** [docs/ui-sdk/setup-custom-ui/slot-overrides.mdx]()

## Custom Server Contracts

While the adapter provides a default implementation for TrueForge, developers can implement their own `AgentUIServer` to target different backends [docs/ui-sdk/setup-custom-servers/custom-server.mdx:6-9]().

### Minimal Implementation Requirements
A custom server must implement:
*   **Session Management**: `createSession`, `getSession`, `listSessions` [docs/ui-sdk/setup-custom-servers/server-contract.mdx:52-56]().
*   **Turn Management**: `createTurn` (must return an `AsyncIterable<TurnStreamData>`) [docs/ui-sdk/setup-custom-servers/server-contract.mdx:58-64]().
*   **Capabilities**: `getCapabilities` to inform the UI which features (e.g., sandbox, skills) are active [docs/ui-sdk/setup-custom-servers/custom-server.mdx:69-71]().

### Streaming Protocol
The `createTurn` method yields envelopes of the form `{ sequenceNumber, event }`. The `sequenceNumber` must increase monotonically within the turn. This allows a reconnecting client to resume a stream via `subscribeToTurn({ afterSequenceNumber })` [docs/ui-sdk/setup-custom-servers/custom-server.mdx:99-101]().

**Sources:** [docs/ui-sdk/setup-custom-servers/server-contract.mdx:39-108](), [docs/ui-sdk/setup-custom-servers/custom-server.mdx:20-90](), [packages/trueforge-ui/src/plugins/trueforge-agent-server-adapter/chatServer.ts:125-129]()

---

# Page: Frontend Application (`packages/frontend`)

# Frontend Application (`packages/frontend`)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/pre/user-avatar-slot.md](.changeset/pre/user-avatar-slot.md)
- [packages/frontend/README.md](packages/frontend/README.md)
- [packages/frontend/src/GetStartedScreen.tsx](packages/frontend/src/GetStartedScreen.tsx)
- [packages/frontend/src/LogoutButton.css](packages/frontend/src/LogoutButton.css)
- [packages/frontend/src/LogoutButton.tsx](packages/frontend/src/LogoutButton.tsx)
- [packages/frontend/src/authScreens.css](packages/frontend/src/authScreens.css)
- [packages/frontend/src/authSession.ts](packages/frontend/src/authSession.ts)
- [packages/frontend/src/authStatusSearch.ts](packages/frontend/src/authStatusSearch.ts)
- [packages/frontend/src/publicPath.ts](packages/frontend/src/publicPath.ts)
- [packages/frontend/tests/authFetch.test.ts](packages/frontend/tests/authFetch.test.ts)
- [packages/frontend/tests/authSession.test.ts](packages/frontend/tests/authSession.test.ts)
- [packages/frontend/tests/authStatusSearch.test.ts](packages/frontend/tests/authStatusSearch.test.ts)
- [packages/frontend/tests/publicPath.test.ts](packages/frontend/tests/publicPath.test.ts)
- [packages/frontend/vite.config.ts](packages/frontend/vite.config.ts)
- [packages/trueforge-ui/src/atoms/UserAvatar.tsx](packages/trueforge-ui/src/atoms/UserAvatar.tsx)
- [packages/trueforge-ui/src/contexts/CurrentUserContext.tsx](packages/trueforge-ui/src/contexts/CurrentUserContext.tsx)
- [packages/trueforge-ui/test/plugins/trueforge-agent-server-adapter/agentMetricsServer.test.ts](packages/trueforge-ui/test/plugins/trueforge-agent-server-adapter/agentMetricsServer.test.ts)
- [packages/trueforge/.cursor/BUGBOT.md](packages/trueforge/.cursor/BUGBOT.md)
- [packages/trueforge/AGENTS.md](packages/trueforge/AGENTS.md)
- [packages/trueforge/src/apis/sessionMetrics.ts](packages/trueforge/src/apis/sessionMetrics.ts)
- [packages/trueforge/src/routes/sessionMetricsRoutes.ts](packages/trueforge/src/routes/sessionMetricsRoutes.ts)

</details>



The `packages/frontend` package is a thin React host application that serves as the primary chat interface and administrative UI wrapper for TrueForge. It is a private package (`"private": true`) not published to npm; its built assets are bundled and served directly by the backend server [packages/frontend/src/App.tsx:1-185](), [packages/frontend/vite.config.ts:1-86]().

The application acts as a consumer of `@truefoundry/trueforge-ui` and `@truefoundry/trueforge-sdk`, managing product-level concerns such as OIDC authentication gating, application bootstrapping, public base path resolution, and Vite proxy configuration [packages/frontend/src/App.tsx:1-23](), [packages/frontend/src/publicPath.ts:1-29]().

Sources: [packages/frontend/src/App.tsx:1-185](), [packages/frontend/vite.config.ts:1-86](), [packages/frontend/src/publicPath.ts:1-29]()

---

## Application Entry and Bootstrapping

The application boots from `src/main.tsx` which mounts the `App` component into the root element defined in `index.html` [packages/frontend/index.html:1-12]().

The `App` component (`App.tsx`) controls the initialization lifecycle through distinct states (`loading`, `error`, and `ready`) [packages/frontend/src/App.tsx:24-28]().

### Boot Flow
1. **Session Probing**: `useEffect` invokes `probeSession()` on mount to inspect whether an active user session exists without triggering an automatic redirect loop [packages/frontend/src/App.tsx:38-48](), [packages/frontend/src/authSession.ts:58-70]().
2. **Configuration Loading**: Once authenticated, `App` queries `listModels(bootClient)` and `getCapabilities(bootClient)` in parallel [packages/frontend/src/App.tsx:73-75]().
3. **Default Agent Spec Setup**: It extracts the primary model from the catalog, selects default reasoning efforts where available, and builds the `defaultAgentSpec` configuration containing sandbox parameters [packages/frontend/src/App.tsx:79-105]().
4. **UI Render**: The `<TrueForgeUI />` component is rendered with sidebar layout, router configuration, and slot overrides [packages/frontend/src/App.tsx:168-184]().

### Component Architecture Diagram

"Frontend Application Entity Space"
```mermaid
graph TD
    subgraph "packages/frontend"
        App["App.tsx"]
        AuthFetch["authFetch.ts"]
        AuthSession["authSession.ts"]
        LogoutBtn["LogoutButton.tsx"]
        GetStarted["GetStartedScreen.tsx"]
        PublicPath["publicPath.ts"]
        AuthStatusSearch["authStatusSearch.ts"]
    end

    subgraph "@truefoundry/trueforge-ui"
        TFUI["TrueForgeUI"]
        Adapter["trueforge-agent-server-adapter"]
        ThemeProvider["ThemeProvider"]
        UserAvatar["UserAvatar.tsx"]
        CurrentUserContext["CurrentUserContext.tsx"]
    end

    subgraph "@truefoundry/trueforge-sdk"
        Client["TrueForgeClient"]
    end

    App --> ThemeProvider
    App --> TFUI
    App --> AuthFetch
    App --> AuthSession
    App --> GetStarted
    App --> LogoutBtn
    App --> PublicPath
    App --> AuthStatusSearch
    TFUI --> Adapter
    TFUI --> UserAvatar
    UserAvatar --> CurrentUserContext
    Adapter --> Client
    App -- "SlotOverrides" --> LogoutBtn
    App -- "SlotOverrides" --> UserAvatar
```

Sources: [packages/frontend/src/App.tsx:1-185](), [packages/frontend/src/publicPath.ts:1-29](), [packages/frontend/src/authStatusSearch.ts:1-40](), [packages/trueforge-ui/src/atoms/UserAvatar.tsx:1-62](), [packages/trueforge-ui/src/contexts/CurrentUserContext.tsx:1-21]()

---

## Authentication and Session Management

TrueForge uses cookie-based OIDC authentication managed across `authFetch.ts`, `authSession.ts`, and `authStatusSearch.ts`.

### Auth Gating Modules
*   **`createAuthAwareFetch`**: Wraps the global `fetch` API. When any HTTP request returns a `401 Unauthorized` status in a browser context, it catches the response, marks `redirecting = true`, and navigates the browser to `buildLoginHref()` [packages/frontend/src/authFetch.ts:23-43]().
*   **`probeSession`**: Executes a non-redirecting check against `/me` via `probeClient`. If unauthenticated, it returns `'unauthenticated'`, allowing `App` to render the `GetStartedScreen` rather than forcing an immediate redirect [packages/frontend/src/authSession.ts:58-70](), [packages/frontend/src/GetStartedScreen.tsx:1-27]().
*   **`isOidcConnectedSession`**: Determines if the session type equals `"oidc-connected"` and caches the evaluation [packages/frontend/src/authSession.ts:43-48]().
*   **`logout`**: Sends a `POST` request to `AUTH_LOGOUT_HREF` with credentials included to terminate the cookie session [packages/frontend/src/authSession.ts:50-55]().
*   **`parseAuthErrorReason`**: Reads the `error` query parameter from the URL, typically after an OIDC login failure, to display a relevant message [packages/frontend/src/authStatusSearch.ts:4-10]().
*   **`shouldShowAuthErrorScreen`**: Determines if the authentication error screen should be displayed based on the presence of an `authError` and an `unauthenticated` session status [packages/frontend/src/authStatusSearch.ts:13-24]().
*   **`stripAuthErrorSearch`**: Removes the `error` query parameter from the URL to clean up the browser history after an error has been handled [packages/frontend/src/authStatusSearch.ts:27-39]().

### Session State Transitions

"Authentication Data Flow"
```mermaid
sequenceDiagram
    participant Browser
    participant App as "App.tsx"
    participant Probe as "probeSession()"
    participant Client as "probeClient"
    participant Server as "TrueForge Server (/api/v1/auth)"
    participant AuthAwareFetch as "createAuthAwareFetch()"

    App->>Probe: "probeSession()"
    Probe->>Client: "auth.me()"
    Client->>Server: "GET /me"
    alt Unauthenticated (401)
        Server-->>Client: "401 Unauthorized"
        Client-->>Probe: "Throws Error"
        Probe-->>App: "SessionState: unauthenticated"
        App->>Browser: "Render GetStartedScreen"
        Browser->>App: "User clicks Login"
        App->>AuthAwareFetch: "buildLoginHref(currentPath)"
        AuthAwareFetch->>Browser: "Redirect to OIDC Login"
        Browser->>Server: "OIDC Login Flow"
        alt OIDC Login Failure
            Server-->>Browser: "Redirect to /?error=reason"
            Browser->>App: "App loads with error param"
            App->>AuthStatusSearch: "parseAuthErrorReason(location.search)"
            AuthStatusSearch-->>App: "errorReason"
            App->>AuthStatusSearch: "shouldShowAuthErrorScreen({errorReason, session})"
            AuthStatusSearch-->>App: "true"
            App->>Browser: "Render Auth Error Screen"
        end
    else Authenticated
        Server-->>Client: "200 OK (Session Info)"
        Client-->>Probe: "Resolve OK"
        Probe-->>App: "SessionState: authenticated"
        App->>Server: "GET /models & GET /capabilities"
        App->>Browser: "Render TrueForgeUI"
        Browser->>App: "User clicks Logout"
        App->>AuthSession: "logout()"
        AuthSession->>Server: "POST /api/v1/auth/logout"
        Server-->>AuthSession: "204 No Content"
        AuthSession-->>App: "Logout successful"
        App->>Browser: "Reload or redirect to GetStartedScreen"
    end
```

Sources: [packages/frontend/src/App.tsx:38-48](), [packages/frontend/src/authSession.ts:43-70](), [packages/frontend/src/authFetch.ts:23-43](), [packages/frontend/src/authStatusSearch.ts:4-39](), [packages/frontend/tests/authStatusSearch.test.ts:1-39]()

---

## Public Base Path and Vite Proxy Configuration

The application handles custom deployment prefixes via `VITE_BASE_PATH` injected into Vite's `base` configuration [packages/frontend/vite.config.ts:20-30]().

### Public Path Utilities
*   **`UI_BASE_PATH`**: Resolves `window.__TRUEFORGE_BASE_PATH__` (substituted by the server) or defaults to `/` [packages/frontend/src/publicPath.ts:17-20]().
*   **`uiRouterBasename()`**: Strips trailing slashes to provide React Router with a clean basename [packages/frontend/src/publicPath.ts:35-37]().
*   **`apiPath(suffix)`**: Resolves absolute app paths under the given base path prefix [packages/frontend/src/publicPath.ts:40-46]().
*   **`installMonacoWorkerPublicPath()`**: Rewrites Monaco editor worker URLs to include the public UI prefix, ensuring they load correctly even when the app is served from a subpath [packages/frontend/src/publicPath.ts:65-79]().

### Vite Development Proxy
In development, `vite.config.ts` sets up a proxy targeting `VITE_SERVER_URL` (defaulting to `http://localhost:8790`). It configures SSE streaming headers (`cache-control: no-cache`, `x-accel-buffering: no`) to prevent buffering on live event streams [packages/frontend/vite.config.ts:13-43]().

Sources: [packages/frontend/src/publicPath.ts:1-79](), [packages/frontend/vite.config.ts:1-86](), [packages/frontend/tests/publicPath.test.ts:1-16]()

---

## Styling and Asset Serving

*   **Styling (`index.css`)**: Combines Tailwind CSS (`@import 'tailwindcss'`) with host-level layout rules for viewport heights, polka-dot canvas styling on empty thread viewports (`[data-slot='aui_thread-viewport']:has(.new-agent-welcome)`), and boot screen styling [packages/frontend/src/index.css:1-70]().
*   **Auth Screens Styling (`authScreens.css`)**: Provides specific styling for the full-viewport pre-authentication screens (welcome and error) to ensure a consistent look and feel before the main application loads [packages/frontend/src/authScreens.css:1-76]().
*   **Compression**: Uses `vite-plugin-compression2` during production builds to generate pre-compressed Brotli (`.br`) and Gzip (`.gz`) asset files for optimal distribution [packages/frontend/vite.config.ts:6-78]().

Sources: [packages/frontend/src/index.css:1-70](), [packages/frontend/src/authScreens.css:1-76](), [packages/frontend/vite.config.ts:6-78]()

---

# Page: Deployment & Infrastructure

# Deployment & Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.railway/README.md](.railway/README.md)
- [.railway/railway.ts](.railway/railway.ts)
- [Dockerfile](Dockerfile)
- [Dockerfile.dev](Dockerfile.dev)
- [charts/trueforge/Chart.yaml](charts/trueforge/Chart.yaml)
- [charts/trueforge/README.md](charts/trueforge/README.md)
- [charts/trueforge/templates/NOTES.txt](charts/trueforge/templates/NOTES.txt)
- [charts/trueforge/templates/_helpers.tpl](charts/trueforge/templates/_helpers.tpl)
- [charts/trueforge/templates/controller-deployment.yaml](charts/trueforge/templates/controller-deployment.yaml)
- [charts/trueforge/templates/custom-ca-configmap.yaml](charts/trueforge/templates/custom-ca-configmap.yaml)
- [charts/trueforge/templates/deployment.yaml](charts/trueforge/templates/deployment.yaml)
- [charts/trueforge/templates/hpa.yaml](charts/trueforge/templates/hpa.yaml)
- [charts/trueforge/templates/pdb.yaml](charts/trueforge/templates/pdb.yaml)
- [charts/trueforge/templates/service.yaml](charts/trueforge/templates/service.yaml)
- [charts/trueforge/templates/serviceaccount.yaml](charts/trueforge/templates/serviceaccount.yaml)
- [charts/trueforge/values.yaml](charts/trueforge/values.yaml)

</details>



TrueForge is designed to scale from a single-process local development tool to a multi-replica, production-grade agent harness. The deployment strategy is governed by the `STANDALONE` environment variable, which selects between two primary runtime topologies: **Local Mode** (SQLite) and **Hosted Mode** (Postgres + Redis) [packages/trueforge/src/config.ts:9-13]().

## Deployment Topologies

The system architecture supports different infrastructure requirements based on the intended use case.

| Mode | Best For | Storage | Peering | How to Run |
| :--- | :--- | :--- | :--- | :--- |
| **Local** | Personal use, local dev | SQLite | Disabled | `npx @truefoundry/trueforge` |
| **Hosted** | Teams, Production | Postgres | Redis | Docker Compose / Helm / Railway |

### Local Mode (Standalone)
In local mode, TrueForge runs as a single process. It uses **SQLite** for all persistence (sessions, agents, turns) and disables the Redis peering layer [packages/trueforge/src/config.ts:9-13](). This mode is intended for localhost use only and does not include authentication by default.
- For details, see [Environment Configuration Reference](#6.3).

### Hosted Mode (Distributed)
Hosted mode is required for multi-replica deployments. It replaces SQLite with **Postgres** and uses **Redis** to peer replicas. Peering allows features like turn cancellation and SSE stream handoff to work correctly even if the request lands on a different replica than the one executing the agent loop. In this mode, `STANDALONE` is set to `false` [Dockerfile:16]().
- For details, see [Kubernetes Helm Chart](#6.2).

### Infrastructure Component Mapping

The following diagram bridges the high-level infrastructure components to the specific code entities responsible for their management.

**Infrastructure to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Local Mode"]
        B["Hosted Mode"]
        C["Peering Layer"]
    end

    subgraph "Code Entity Space"
        A --> D["STANDALONE=true"]
        B --> E["STANDALONE=false"]
        
        D --> F["SqliteSessionStore"]
        E --> G["PostgresSessionStore"]
        
        E --> H["RequestReplyExecutor"]
        H --> I["ActiveTurnRegistry"]
        I --> J["RedisClientType"]
    end

    classDef code font-family:monospace;
    class D,E,F,G,H,I,J code;
```
**Sources:**
- `STANDALONE` logic: [packages/trueforge/src/config.ts:9-13]()
- Docker production defaults: [Dockerfile:15-17]()
- Helm distributed mode: [charts/trueforge/README.md:9-10]()

---

## Deployment Targets

### Docker & Container Images
TrueForge provides a production-ready `Dockerfile` that installs the harness directly from npm using the `APP_VERSION` build argument [Dockerfile:7-23](). For development and source builds, `Dockerfile.dev` provides a multi-stage build that compiles from the local pnpm workspace source [Dockerfile.dev:3-7]().
- For details, see [Docker & Container Images](#6.1).

**Sources:**
- Production Dockerfile: [Dockerfile:1-33]()
- Development Dockerfile: [Dockerfile.dev:1-114]()

### Kubernetes & Helm
The official TrueForge Helm chart facilitates deployment into Kubernetes clusters. It supports both bundled infrastructure (using Bitnami subcharts for Postgres and Redis) and external infrastructure providers [charts/trueforge/README.md:36-40](). The chart deploys a separate controller Deployment for periodic control loops such as schedule dispatches [charts/trueforge/values.yaml:74-78]() and handles OIDC authentication configurations, and manages probes and termination grace periods [charts/trueforge/templates/deployment.yaml:43-73]().
- For details, see [Kubernetes Helm Chart](#6.2).

**Sources:**
- Helm chart values: [charts/trueforge/values.yaml:1-172]()
- Deployment template: [charts/trueforge/templates/deployment.yaml:1-125]()
- Controller deployment: [charts/trueforge/templates/controller-deployment.yaml:1-107]()

### Railway Infrastructure as Code
TrueForge includes a Railway infrastructure definition (`.railway/railway.ts`) that provisions an all-in-one project consisting of the TrueForge server service, a dedicated controller service (`dist/controller-main.js`), Postgres, and Redis [.railway/railway.ts:20-91](). It configures environment variables, private networking bindings, and health checks [.railway/railway.ts:32-84]().

**Sources:**
- Railway IaC definition: [.railway/railway.ts:1-98]()

### Local Development Workflow
Developers can run TrueForge from source using `pnpm`. The repository supports a standalone mode for zero-infra SQLite development and a distributed setup backed by local Postgres and Redis containers [packages/trueforge/src/config.ts:9-13]().
- For details, see [Environment Configuration Reference](#6.3).

**Sources:**
- Configuration setup: [packages/trueforge/src/config.ts:1-200]()
- Example environment: [packages/trueforge/.env.example:1-132]()

---

## Configuration Management

The server validates its entire configuration at boot time. If any required environment variables are missing or malformed (such as an invalid `PORT` or a broken `REDIS_URL`), the process fails fast [packages/trueforge/src/config.ts:4-7]().

**Configuration Validation & Persistence Mapping**
```mermaid
graph LR
    subgraph "Environment Sources"
        ENV[".env / Shell / Helm Env"]
    end

    subgraph "Validation Logic (config.ts)"
        V["parseBoolean"]
        P["parsePort"]
        O["parseOidcScopes"]
    end

    subgraph "Storage Providers"
        PG["Postgres (externalPostgres)"]
        RD["Redis (externalRedis)"]
        SL["SQLite (SQLITE_PATH)"]
    end

    ENV --> V & P & O
    V --> SL
    P --> PG
    O --> RD
```
**Sources:**
- Configuration validation: [packages/trueforge/src/config.ts:78-127]()
- Helm environment wiring: [charts/trueforge/templates/deployment.yaml:70-71]()
- External infrastructure values: [charts/trueforge/values.yaml:169-180]()

### Key Environment Variables
A subset of critical variables controls the harness behavior:
- `PORT`: The HTTP port, default `8790` [packages/trueforge/src/config.ts:21]().
- `PUBLIC_BASE_URL`: The public origin, required for OIDC and MCP OAuth callbacks [charts/trueforge/values.yaml:61-63]().
- `GRACEFUL_TIMEOUT_SECONDS`: Time allowed to drain active turns on `SIGTERM`, typically `30`s [charts/trueforge/values.yaml:64-65]().
- `STANDALONE`: Toggles between single-process SQLite and multi-replica Postgres/Redis modes [packages/trueforge/src/config.ts:9-13]().

For a complete list of variables and their validation rules, see [Environment Configuration Reference](#6.3).

**Sources:**
- Configuration loader: [packages/trueforge/src/config.ts:1-200]()
- Environment example: [packages/trueforge/.env.example:1-132]()

---

# Page: Docker & Container Images

# Docker & Container Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/generate-sdk.yaml](.github/workflows/generate-sdk.yaml)
- [.prettierignore](.prettierignore)
- [.railway/README.md](.railway/README.md)
- [.railway/railway.ts](.railway/railway.ts)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [Dockerfile.dev](Dockerfile.dev)
- [charts/trueforge/templates/NOTES.txt](charts/trueforge/templates/NOTES.txt)
- [docker-compose.dev.yml](docker-compose.dev.yml)
- [docker-compose.yml](docker-compose.yml)
- [packages/trueforge-core/src/core/sandbox/sandboxImage.json](packages/trueforge-core/src/core/sandbox/sandboxImage.json)
- [packages/trueforge-core/src/core/sandbox/sandboxImage.ts](packages/trueforge-core/src/core/sandbox/sandboxImage.ts)
- [packages/trueforge-core/tsup.config.ts](packages/trueforge-core/tsup.config.ts)
- [scripts/changeset-sandbox-image.sh](scripts/changeset-sandbox-image.sh)
- [scripts/generate-sdk.sh](scripts/generate-sdk.sh)

</details>



TrueForge utilizes containerization to provide reproducible, isolated runtime environments for the server application, auxiliary controller processes, and sandboxed agent execution units. The repository contains multiple Dockerfiles and orchestration configurations tailored for production deployment, local development, full-stack stacks, and the agent sandbox subsystem.

## Production Server Image

The production `Dockerfile` is optimized for size and security by installing the published `@truefoundry/trueforge` package directly from the npm registry rather than building from monorepo source. This ensures that the container exactly matches distributed npm artifacts.

### Implementation Details
*   **Base Image**: Uses `node:24-slim` as the clean runner base [Dockerfile:12]().
*   **Installation Strategy**: Enforces the presence of an `APP_VERSION` build-arg and installs production-only dependencies via `npm install --omit=dev "@truefoundry/trueforge@${APP_VERSION}"` [Dockerfile:19-24]().
*   **Entrypoint**: Executes the bundled distribution entry point at `node_modules/@truefoundry/trueforge/dist/main.js` [Dockerfile:33]().
*   **User & Security**: Drops privileges by running as a non-root user `trueforge` (UID/GID 10001) with a disabled shell [Dockerfile:26-32]().
*   **Environment Defaults**: Sets `HOST=0.0.0.0` to bind all interfaces and `STANDALONE=false` by default to encourage distributed topologies in production [Dockerfile:15-17]().

Sources: [Dockerfile:1-33]()

---

## Development & Sandbox Images

### Dockerfile.dev (From-Source Multi-Stage Build)
For testing unreleased changes, floating-main images, or local development stacks, `Dockerfile.dev` builds the container directly from the monorepo source workspace [Dockerfile.dev:1-8]().

*   **Stage `base`**: Sets up `pnpm` via corepack on `node:24-slim` [Dockerfile.dev:14-18]().
*   **Stage `store`**: Copies `pnpm-lock.yaml` and `pnpm-workspace.yaml` to fetch packages offline using `pnpm fetch` [Dockerfile.dev:27-29]().
*   **Stage `workspace`**: Assembles manifests and root workspace files for downstream consumers [Dockerfile.dev:35-43]().
*   **Stage `builder`**: Installs dependencies with `pnpm install --frozen-lockfile --offline` and compiles `@truefoundry/trueforge-sdk`, `@truefoundry/trueforge-core`, and the `trueforge` server [Dockerfile.dev:50-56]().
*   **Stage `frontend-builder`**: Compiles the React UI and frontend assets in parallel [Dockerfile.dev:63-72]().
*   **Stage `runner`**: Assembles production `node_modules` (`prod-deps`), built core/SDK packages, compiled server JavaScript, and bundled frontend assets at `packages/trueforge/dist/_frontend` [Dockerfile.dev:77-105]().

### Sandbox Image (trueforge-sandbox)
The sandbox image provides a secure, isolated execution container where agents execute Python scripts or shell commands via the sandbox-as-a-tool architecture. It is defined in `packages/trueforge-core/scripts/sandbox/sandbox.Dockerfile`.
*   **Runtime**: Based on lightweight Python images [packages/trueforge-core/scripts/sandbox/sandbox.Dockerfile:1]().
*   **Pinning Mechanism**: Successful builds on `main` automatically trigger a workflow that updates `packages/trueforge-core/src/core/sandbox/sandboxImage.json`, pinning the hash used by core provider implementations [scripts/changeset-sandbox-image.sh:1-16]().

Sources: [Dockerfile.dev:1-114](), [packages/trueforge-core/scripts/sandbox/sandbox.Dockerfile:1-39](), [scripts/changeset-sandbox-image.sh:1-16]()

---

## Docker Compose & Railway Deployment Topologies

TrueForge provides orchestrated local and hosted stacks using Docker Compose and Railway Infrastructure as Code (IaC).

### Docker Compose Stack (`docker-compose.yml`)
The full-stack compose stack sets up three interacting services: `postgres`, `redis`, and `server`, alongside a dedicated `controller` for cron schedule execution [docker-compose.yml:1-110]().
*   **Postgres (`postgres:17`)**: Uses healthchecks with `pg_isready` and mounts `./data/postgres` for state persistence [docker-compose.yml:7-22]().
*   **Redis (`redis:7-alpine`)**: Powers cross-replica messaging, stream handoffs, and turn cancellations [docker-compose.yml:26-36]().
*   **Server (`server`)**: Builds from `Dockerfile.dev`, mapping container port `8790` to host port `8791` [docker-compose.yml:39-47]().
*   **Controller (`controller`)**: Runs `node dist/controller-main.js` as a separate background worker for scheduled job dispatches [docker-compose.yml:91-110]().

### Docker Compose Development Stack (`docker-compose.dev.yml`)
The `docker-compose.dev.yml` file provides a development-specific stack for local infrastructure.
*   **Project Name**: Uses `trueforge-dev` to keep containers separate from the main `docker-compose.yml` stack [docker-compose.dev.yml:3]().
*   **Host Ports**: Maps Postgres to `127.0.0.1:5432:5432` and Redis to `127.0.0.1:6379:6379` to match `packages/trueforge/.env` defaults and ensure loopback-only access [docker-compose.dev.yml:12-13](), [docker-compose.dev.yml:28-29]().
*   **Data Volumes**: Mounts `./data/dev/postgres` for Postgres data persistence [docker-compose.dev.yml:15]().

### Railway Infrastructure as Code (`.railway/railway.ts`)
The Railway configuration defines a hosted multi-service topology containing a persistent `Postgres` database, a `Redis` cache, the main `trueforge` application service, and the `trueforge-controller` worker [/.railway/railway.ts:20-90]().
*   **App Service**: Points to the GitHub repository, selects `Dockerfile.dev` via `RAILWAY_DOCKERFILE_PATH`, and exposes dynamic `PUBLIC_BASE_URL` bindings [/.railway/railway.ts:24-60]().
*   **Controller Service**: Runs with a fixed replica count of `1` using `node dist/controller-main.js` and communicates with the app over private networking via `SERVER_URL` [/.railway/railway.ts:67-86]().

Sources: [docker-compose.yml:1-110](), [docker-compose.dev.yml:1-35](), [/.railway/railway.ts:1-98](), [AGENTS.md:5]()

---

## Build Architecture & Code Entity Mapping

The following diagram maps high-level image build processes and orchestration targets to their corresponding code entities and configuration files.

```mermaid
graph TD
    subgraph "Code Entity Space"
        DF["Dockerfile"]
        DFD["Dockerfile.dev"]
        SDF["packages/trueforge-core/scripts/sandbox/sandbox.Dockerfile"]
        DC["docker-compose.yml"]
        DCD["docker-compose.dev.yml"]
        RAIL["railway.ts"]
    end

    subgraph "Workflow & Pipeline Space"
        BCR["build-and-prepare-chart-release.yml"]
        PSI["push-sandbox-image.yml"]
    end

    subgraph "Container Artifact Space"
        PROD_IMG["trueforge:{version}-{sha}"]
        DEV_IMG["truefoundry-server:latest"]
        SBX_IMG["trueforge-sandbox:{sha}"]
    end

    DF -->|build arg APP_VERSION| BCR
    BCR --> PROD_IMG

    DFD -->|multi-stage build| DEV_IMG
    DC -->|builds context| DEV_IMG
    DCD -->|builds context| DEV_IMG
    RAIL -->|references repo| DEV_IMG

    SDF -->|path triggers| PSI
    PSI --> SBX_IMG
```
*Figure 1: Mapping container build definitions and orchestration specifications to resulting image artifacts.*

Sources: [Dockerfile:1-33](), [Dockerfile.dev:1-114](), [packages/trueforge-core/scripts/sandbox/sandbox.Dockerfile:1-39](), [docker-compose.yml:1-110](), [docker-compose.dev.yml:1-35](), [/.railway/railway.ts:1-98]()

---

## Image Promotion & Release Automation

Container images are pushed and promoted through automated GitHub Actions workflows.

```mermaid
sequenceDiagram
    participant GH as "GitHub Actions"
    participant RelWorkflow as "build-and-prepare-chart-release.yml"
    participant Registry as "Artifactory / OCI Registry"
    participant ChartRepo as "charts/trueforge/values.yaml"

    GH->>RelWorkflow: Trigger on release / workflow_call
    RelWorkflow->>RelWorkflow: Resolve APP_VERSION and short SHA
    RelWorkflow->>Registry: Build & push trueforge:{app_version}-{short_sha}
    Registry-->>RelWorkflow: Image push confirmed
    RelWorkflow->>ChartRepo: Open PR updating image.tag
```
*Figure 2: Sequence flow for production server image building, pushing, and Helm chart tag synchronization.*

Sources: [.github/workflows/build-and-prepare-chart-release.yml:1-183](), [.github/workflows/push-sandbox-image.yml:1-108]()

---

# Page: Kubernetes Helm Chart

# Kubernetes Helm Chart

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-and-prepare-chart-release.yml](.github/workflows/build-and-prepare-chart-release.yml)
- [.github/workflows/build-dev-image.yml](.github/workflows/build-dev-image.yml)
- [.github/workflows/push-sandbox-image.yml](.github/workflows/push-sandbox-image.yml)
- [.github/workflows/release-chart.yml](.github/workflows/release-chart.yml)
- [charts/trueforge/Chart.yaml](charts/trueforge/Chart.yaml)
- [charts/trueforge/README.md](charts/trueforge/README.md)
- [charts/trueforge/templates/_helpers.tpl](charts/trueforge/templates/_helpers.tpl)
- [charts/trueforge/templates/controller-deployment.yaml](charts/trueforge/templates/controller-deployment.yaml)
- [charts/trueforge/templates/custom-ca-configmap.yaml](charts/trueforge/templates/custom-ca-configmap.yaml)
- [charts/trueforge/templates/deployment.yaml](charts/trueforge/templates/deployment.yaml)
- [charts/trueforge/templates/hpa.yaml](charts/trueforge/templates/hpa.yaml)
- [charts/trueforge/templates/pdb.yaml](charts/trueforge/templates/pdb.yaml)
- [charts/trueforge/templates/service.yaml](charts/trueforge/templates/service.yaml)
- [charts/trueforge/templates/serviceaccount.yaml](charts/trueforge/templates/serviceaccount.yaml)
- [charts/trueforge/values.yaml](charts/trueforge/values.yaml)
- [scripts/resolve-chart-version.sh](scripts/resolve-chart-version.sh)
- [tests/scripts/resolve-chart-version.test.sh](tests/scripts/resolve-chart-version.test.sh)

</details>



## Purpose and Scope
Covers the `trueforge` Helm chart: `values.yaml` options, bundled versus external PostgreSQL and Redis services, the dedicated schedule controller deployment, OIDC and internal mTLS configurations, health probes, termination behavior, and chart release automation workflows [charts/trueforge/Chart.yaml:1-30](), [charts/trueforge/values.yaml:1-172]().

## Deployment Architecture
TrueForge runs in a distributed topology (`STANDALONE=false`) requiring PostgreSQL for state and Redis for cross-replica coordination [charts/trueforge/Chart.yaml:2-3](), [charts/trueforge/README.md:9-10](). The Helm chart provisions two primary Kubernetes workloads:
1. **Server Deployment**: A multi-replica or autoscaled `Deployment` (`trueforge`) that serves the Hono-based API and the Vite-built frontend [charts/trueforge/templates/deployment.yaml:4-10](), [charts/trueforge/templates/deployment.yaml:48-50]().
2. **Controller Deployment**: A dedicated, single-replica `Deployment` (`trueforge-controller`) executing background periodic control loops (such as schedule dispatches) [charts/trueforge/templates/controller-deployment.yaml:1-13](), [charts/trueforge/templates/_helpers.tpl:78-86](). It uses a `Recreate` strategy to prevent overlap during rollouts and communicates with the server via HTTP over `SERVER_URL` [charts/trueforge/templates/controller-deployment.yaml:10-13](), [charts/trueforge/templates/_helpers.tpl:101-109]().

### Component Interaction and Controller Map

```mermaid
graph TD
    subgraph "Kubernetes Namespace"
        TF_DEP["Deployment: trueforge"]
        TF_CTRL["Deployment: trueforge-controller"]
        TF_SVC["Service: trueforge"]
        
        subgraph "Bundled Dependencies"
            PG_DEP["postgresql (Bitnami Subchart)"]
            RD_DEP["redis (Bitnami Subchart)"]
        end
    end

    subgraph "Code Entity Space"
        CONTROLLER_MAIN["controller-main.js"]
        SCHEDULE_DISPATCH["scheduleDispatchLoop"]
        SERVER_ENV["trueforge.server.env"]
    end

    TF_CTRL -- "runs command" --> CONTROLLER_MAIN
    CONTROLLER_MAIN -- "invokes" --> SCHEDULE_DISPATCH
    SCHEDULE_DISPATCH -- "HTTP API Call over SERVER_URL" --> TF_SVC
    TF_SVC -- "routes to" --> TF_DEP
    TF_DEP -- "injects" --> SERVER_ENV
    PG_DEP -. "provides connection" .-> SERVER_ENV
    RD_DEP -. "provides connection" .-> SERVER_ENV
```
Sources: [charts/trueforge/templates/deployment.yaml:4-5](), [charts/trueforge/templates/controller-deployment.yaml:1-11](), [charts/trueforge/templates/_helpers.tpl:78-86](), [charts/trueforge/templates/_helpers.tpl:101-109]()

## Configuration Strategy & `values.yaml`

The chart configures container images, resource limits, security policies, and feature toggles through `values.yaml` [charts/trueforge/values.yaml:1-172]().
- **Image Mirroring**: Overrides upstream Bitnami OCI subchart image registries with `tfy.jfrog.io` mirrors to ensure reproducibility and bypass public image rate limits [charts/trueforge/Chart.yaml:22-30](), [charts/trueforge/values.yaml:138-140]().
- **Security Context**: Enforces running as a non-root user (`runAsUser: 10001`), dropping all Linux capabilities, and mounting a read-only root filesystem [charts/trueforge/values.yaml:26-36]().

### Bundled vs External Dependencies
Connection resolution logic inside `_helpers.tpl` dynamically selects between bundled subcharts or external endpoints:
- **PostgreSQL**: When `postgresql.enabled` is true, the server connects to the bundled Bitnami Postgres service (`<release>-postgresql`). Otherwise, it resolves connection params via `externalPostgres` [charts/trueforge/templates/_helpers.tpl:159-177]().
- **Redis**: When `redis.enabled` is true, it connects to `redis://<release>-redis-master:6379`. Otherwise, it reads `externalRedis.url` [charts/trueforge/templates/_helpers.tpl:187-189](), [charts/trueforge/README.md:101-109]().

Sources: [charts/trueforge/values.yaml:138-140](), [charts/trueforge/values.yaml:26-36](), [charts/trueforge/templates/_helpers.tpl:159-177](), [charts/trueforge/templates/_helpers.tpl:187-189](), [charts/trueforge/README.md:101-109]()

## Secret Handling

Sensitive attributes such as database passwords, Redis URLs, and OIDC client secrets support either raw string literals or Kubernetes Secret references via `valueFrom.secretKeyRef` [charts/trueforge/values.yaml:108-124](), [charts/trueforge/README.md:87-92]().
The helper templates `trueforge.isLiteralString` and `trueforge.requireStringOrValueFrom` validate input structures and project them into the container environment specification [charts/trueforge/templates/_helpers.tpl:134-153]().

```mermaid
flowchart TD
    Val["Values.yaml Field"] --> IsMap{Is valueFrom set?}
    IsMap -- "No (Literal string)" --> EnvLit["env: { name: KEY, value: 'literal' }"]
    IsMap -- "Yes (Secret Ref)" --> EnvSec["env: { name: KEY, valueFrom: { secretKeyRef: ... } }"]
    EnvLit --> PodSpec["Container Environment Spec"]
    EnvSec --> PodSpec
```
Sources: [charts/trueforge/values.yaml:108-124](), [charts/trueforge/README.md:87-92](), [charts/trueforge/templates/_helpers.tpl:134-153]()

## OIDC & Internal mTLS Configuration

- **OIDC Authentication**: Controlled via `configs.oidc` [charts/trueforge/values.yaml:111-132](). When `enabled: true`, requires `issuerUrl`, `clientId`, and `clientSecret`, binding authentication callbacks to `{publicBaseUrl}/api/v1/auth/callback` [charts/trueforge/README.md:60-63]().
- **Internal mTLS**: The chart supports mounting custom CA certificates via `global.customCA` which can be an inline certificate or an existing ConfigMap [charts/trueforge/values.yaml:145-150](). This is used to configure `NODE_EXTRA_CA_CERTS` for Node.js applications [charts/trueforge/README.md:131-132]().

Sources: [charts/trueforge/values.yaml:111-132](), [charts/trueforge/README.md:60-63](), [charts/trueforge/values.yaml:145-150](), [charts/trueforge/README.md:131-132]()

## Health Probes, HPA, and PDB

- **Startup & Liveness Probes**: The startup probe provides an extended window for database migrations and Redis connection initialization [charts/trueforge/templates/deployment.yaml:72-74](). Liveness and readiness probes monitor the `/healthz` endpoint [charts/trueforge/templates/deployment.yaml:75-82]().
- **Termination Grace Period**: Set to `gracefulTimeoutSeconds + 5` to allow active agent execution loops and event streams to drain before `SIGKILL` is issued [charts/trueforge/templates/deployment.yaml:46-47]().
- **Autoscaling**: Server replicas can be scaled via Horizontal Pod Autoscaled workloads where Redis peering ensures cross-replica event stream handoffs [charts/trueforge/README.md:9-10](). The HPA is enabled when `autoscaling.enabled` is true and targets CPU utilization [charts/trueforge/templates/hpa.yaml:1-26](). A Pod Disruption Budget (`pdb.yaml`) can be configured to maintain minimum available replicas during voluntary disruptions.

Sources: [charts/trueforge/templates/deployment.yaml:46-47](), [charts/trueforge/templates/deployment.yaml:72-82](), [charts/trueforge/values.yaml:64-66](), [charts/trueforge/README.md:9-10](), [charts/trueforge/templates/hpa.yaml:1-26]()

## Chart Release Automation

Chart releases and container image tagging are managed automatically through GitHub Actions workflows like `build-and-prepare-chart-release.yml` [.github/workflows/build-and-prepare-chart-release.yml:1-21](). This workflow builds the Docker image, pushes it to the registry, and then opens or updates a pull request to modify `Chart.yaml` and `values.yaml` with the new `appVersion` and `image.tag` [charts/trueforge/values.yaml:5-7](), [.github/workflows/build-and-prepare-chart-release.yml:144-171](). The `release-chart.yml` workflow then publishes the Helm chart upon merging this PR or a manual tag push [.github/workflows/release-chart.yml:1-18]().

```mermaid
sequenceDiagram
    participant CI as GitHub Workflow (build-and-prepare-chart-release.yml)
    participant RS as scripts/resolve-chart-version.sh
    participant HV as Chart.yaml and values.yaml
    participant GH_PR as GitHub Pull Request
    participant CI_Release as GitHub Workflow (release-chart.yml)
    participant Helm_Registry as Helm OCI Registry

    CI->>CI: Triggered by release.yml or workflow_dispatch
    CI->>RS: Resolve versions (app_version, image_tag)
    RS-->>CI: Resolved versions
    CI->>CI: Build and push Docker image (tfy.jfrog.io/tfy-images/trueforge:{appVersion}-{shortSha})
    CI->>HV: Update Chart.yaml (appVersion) and values.yaml (image.tag)
    CI->>GH_PR: Open/Update "release-chart/trueforge" PR
    GH_PR->>CI_Release: PR Merged or Tag Pushed
    CI_Release->>CI_Release: Create Git Tag (charts/trueforge@<version>)
    CI_Release->>CI_Release: Helm Registry Login
    CI_Release->>CI_Release: Build Chart Dependencies
    CI_Release->>Helm_Registry: Package and Push Chart (oci://tfy.jfrog.io/tfy-helm/trueforge)
```
Sources: [.github/workflows/build-and-prepare-chart-release.yml:1-21](), [.github/workflows/build-and-prepare-chart-release.yml:40-176](), [scripts/resolve-chart-version.sh](), [charts/trueforge/values.yaml:5-7](), [.github/workflows/release-chart.yml:1-18](), [.github/workflows/release-chart.yml:60-156]()

---

# Page: Environment Configuration Reference

# Environment Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [charts/trueforge/Chart.yaml](charts/trueforge/Chart.yaml)
- [charts/trueforge/README.md](charts/trueforge/README.md)
- [charts/trueforge/templates/_helpers.tpl](charts/trueforge/templates/_helpers.tpl)
- [charts/trueforge/templates/controller-deployment.yaml](charts/trueforge/templates/controller-deployment.yaml)
- [charts/trueforge/templates/custom-ca-configmap.yaml](charts/trueforge/templates/custom-ca-configmap.yaml)
- [charts/trueforge/templates/deployment.yaml](charts/trueforge/templates/deployment.yaml)
- [charts/trueforge/templates/hpa.yaml](charts/trueforge/templates/hpa.yaml)
- [charts/trueforge/templates/pdb.yaml](charts/trueforge/templates/pdb.yaml)
- [charts/trueforge/templates/service.yaml](charts/trueforge/templates/service.yaml)
- [charts/trueforge/templates/serviceaccount.yaml](charts/trueforge/templates/serviceaccount.yaml)
- [charts/trueforge/values.yaml](charts/trueforge/values.yaml)
- [packages/trueforge/.env.example](packages/trueforge/.env.example)
- [packages/trueforge/src/config.ts](packages/trueforge/src/config.ts)
- [packages/trueforge/src/controller-main.ts](packages/trueforge/src/controller-main.ts)
- [packages/trueforge/src/controller.ts](packages/trueforge/src/controller.ts)
- [packages/trueforge/src/controller/scheduleDispatch.ts](packages/trueforge/src/controller/scheduleDispatch.ts)
- [packages/trueforge/tests/unit/controller/scheduleDispatch.test.ts](packages/trueforge/tests/unit/controller/scheduleDispatch.test.ts)

</details>



This page provides a comprehensive reference for all environment variables read by `packages/trueforge/src/config.ts`. TrueForge uses these configuration values to establish its deployment topology, connect to database engines, set up authentication providers, initialize internal mTLS transports, and enforce runtime execution boundaries.

All environment variables are validated at module import time. Any misconfiguration—such as an invalid integer port, a malformed URL, or an unrecognized boolean value—causes the server to throw an error and abort startup immediately [packages/trueforge/src/config.ts:4-7]().

Sources: [packages/trueforge/src/config.ts:4-7]()

---

## Topology Selection (`STANDALONE`)

The `STANDALONE` variable acts as the primary runtime mode discriminator, determining whether the application boots with an embedded SQLite instance or connects to a distributed PostgreSQL and Redis cluster [packages/trueforge/src/config.ts:9-13]().

| Variable | Type | Default | Validation / Parsing Rule | Description |
| :--- | :--- | :--- | :--- | :--- |
| `STANDALONE` | `boolean` | `true` | Must be `"true"` or `"false"` (case-insensitive) [packages/trueforge/src/config.ts:129-142]() | When `true`, uses local SQLite storage. When `false`, requires PostgreSQL and Redis [packages/trueforge/src/config.ts:9-13](). |

### Mode Comparison Matrix

| Feature | Standalone (`STANDALONE=true`) | Distributed (`STANDALONE=false`) |
| :--- | :--- | :--- |
| **Database Engine** | SQLite (`SQLITE_PATH`) | PostgreSQL (`POSTGRES_*`) |
| **Peering / Inter-Replica** | Disabled (`LOCAL_EXECUTOR_ID`) | Redis (`REDIS_URL`, Request/Reply router) |
| **Authentication** | Fixed local admin (`StandaloneAuthenticator`) | OIDC or TrueFoundry identity resolution |
| **Target Environment** | Local development, CI smoke tests | Production, high-availability multi-replica |

Sources: [packages/trueforge/src/config.ts:9-13](), [packages/trueforge/src/config.ts:129-142](), [packages/trueforge/src/main.ts:6-11]()

---

## Core Server Settings

These variables configure the base network listeners, request ceilings, and lifecycle termination timers for the Hono HTTP server [packages/trueforge/src/app.ts:1-127]().

| Variable | Default | Validation Rule | Description |
| :--- | :--- | :--- | :--- |
| `PORT` | `8790` | Integer between `1` and `65535` [packages/trueforge/src/config.ts:21](), [packages/trueforge/src/config.ts:79-88]() | TCP port the server listens on. |
| `HOST` | `localhost` | String bind address [packages/trueforge/src/config.ts:23]() | Bind address (`0.0.0.0` in container images for probe/Service routing). |
| `PUBLIC_BASE_URL` | Unset | Valid HTTP/HTTPS origin URL | Public origin required for OIDC and MCP OAuth callback routing [packages/trueforge/src/config.ts:456-462](). |
| `MAX_REQUEST_BODY_BYTES` | `31457280` (30 MB) | Positive integer [packages/trueforge/src/config.ts:25]() | Maximum allowable size for incoming HTTP request bodies. |
| `GRACEFUL_TIMEOUT_SECONDS` | `30` | Positive integer [packages/trueforge/src/config.ts:48]() | Time window granted for turn drainage and socket closure upon receiving `SIGTERM`. |

Sources: [packages/trueforge/src/config.ts:21-25](), [packages/trueforge/src/config.ts:79-88](), [packages/trueforge/src/config.ts:456-462]()

---

## Database Configuration

TrueForge supports dual persistence backends. The active backend is selected entirely by the `STANDALONE` configuration flag [packages/trueforge/src/config.ts:9-13]().

### SQLite (Standalone Mode)
| Variable | Default | Description |
| :--- | :--- | :--- |
| `SQLITE_PATH` | OS-standard data dir (`env-paths`) [packages/trueforge/src/config.ts:33-34](), [packages/trueforge/src/config.ts:199-201]() | Absolute path to the SQLite database file (`db.sqlite`). |

### PostgreSQL (Distributed Mode)
Active when `STANDALONE=false`. These parameters configure the Kysely connection pool [packages/trueforge/src/config.ts:191-213]().

| Variable | Default | Validation Rule | Description |
| :--- | :--- | :--- | :--- |
| `POSTGRES_USER` | `trueforge` [packages/trueforge/src/config.ts:35]() | String | Database authentication username. |
| `POSTGRES_PASSWORD` | `trueforge` [packages/trueforge/src/config.ts:36]() | String | Database authentication password. |
| `POSTGRES_DB` | `trueforge` [packages/trueforge/src/config.ts:37]() | String | Database catalog name. |
| `POSTGRES_HOST` | `localhost` [packages/trueforge/src/config.ts:38]() | String | Database server hostname or IP. |
| `POSTGRES_PORT` | `5432` [packages/trueforge/src/config.ts:39]() | Integer | Database TCP port. |
| `POSTGRES_SSL_MODE` | `''` (Unset) [packages/trueforge/src/config.ts:145-148]() | `disable`, `prefer`, `require`, `verify-ca`, `verify-full`, `no-verify` [packages/trueforge/src/config.ts:153-160]() | PostgreSQL TLS connection mode. |
| `DATABASE_POOL_MAX` | `10` [packages/trueforge/src/config.ts:210]() | Positive integer | Maximum client connections in the Kysely pool. |
| `POSTGRES_STATEMENT_TIMEOUT_MS` | `60000` [packages/trueforge/src/config.ts:205]() | Positive integer | Statement execution timeout in milliseconds. |

Sources: [packages/trueforge/src/config.ts:33-39](), [packages/trueforge/src/config.ts:145-166](), [packages/trueforge/src/config.ts:199-213]()

---

## Redis & Peering Configuration

Required in distributed topology (`STANDALONE=false`) to coordinate cross-replica turn cancellation, SSE stream routing, and active turn registries [packages/trueforge/src/main.ts:86-112]().

| Variable | Default | Validation Rule | Description |
| :--- | :--- | :--- | :--- |
| `REDIS_URL` | `redis://localhost:6379` [packages/trueforge/src/config.ts:40]() | Valid `redis://` connection URL | Redis cluster or standalone connection string. |
| `REDIS_REQUEST_REPLY_TIMEOUT_MS` | `60000` [packages/trueforge/src/config.ts:424]() | Positive integer | Maximum time to wait for a peer replica's request-reply response. |
| `EXECUTOR_ID` | Random Alphanumeric String [packages/trueforge/src/config.ts:413-418]() | String | Unique peer identifier for this server instance in multi-replica deployments. |

Sources: [packages/trueforge/src/config.ts:40](), [packages/trueforge/src/config.ts:413-424](), [packages/trueforge/src/main.ts:86-112]()

---

## OIDC Authentication Configuration

OIDC authentication is active only when `STANDALONE=false`. If `OIDC_ISSUER_URL`, `OIDC_CLIENT_ID`, and `OIDC_CLIENT_SECRET` are omitted, the server operates in an unauthenticated local mode where all requests map to a default administrative identity [packages/trueforge/src/config.ts:488-500]().

| Variable | Default | Description |
| :--- | :--- | :--- |
| `OIDC_ISSUER_URL` | Unset | OpenID Connect discovery issuer URL. |
| `OIDC_CLIENT_ID` | Unset | OAuth 2.0 client identifier. |
| `OIDC_CLIENT_SECRET` | Unset | OAuth 2.0 client secret. |
| `OIDC_USER_REFERENCE_CLAIM` | `sub` [packages/trueforge/src/config.ts:42]() | JWT claim mapped to the internal user reference ID. |
| `OIDC_USER_DISPLAY_NAME_CLAIM` | `name` [packages/trueforge/src/config.ts:43]() | JWT claim mapped to the user's display name. |
| `OIDC_USER_ROLE_CLAIM` | `groups` [packages/trueforge/src/config.ts:44]() | JWT claim containing user role memberships. |
| `OIDC_ADMIN_ROLE_VALUE` | `admin` [packages/trueforge/src/config.ts:45]() | Exact role claim value granting administrative permissions. |
| `OIDC_SCOPES` | `openid,profile,email` [packages/trueforge/src/config.ts:46]() | Comma-separated list of OIDC authorization scopes. |
| `OIDC_ALLOWED_EMAILS` | Unset (All allowed) [packages/trueforge/src/config.ts:105-108]() | Comma-separated list of exact email addresses or wildcard globs (`*@company.com`) [packages/trueforge/src/config.ts:105-113](). |

Sources: [packages/trueforge/src/config.ts:42-46](), [packages/trueforge/src/config.ts:105-113](), [packages/trueforge/src/config.ts:488-500]()

---

## TrueFoundry Mode Configuration

TrueFoundry integration mode is enabled when `TRUEFOUNDRY_SERVICEFOUNDRY_SERVER_URL` is set alongside `STANDALONE=false`. This routes model and MCP resolution through the TrueFoundry control plane [packages/trueforge/src/main.ts:125-136]().

| Variable | Default | Validation Rule | Description |
| :--- | :--- | :--- | :--- |
| `TRUEFOUNDRY_SERVICEFOUNDRY_SERVER_URL` | Unset | URL string | Base URL pointing to the ServiceFoundry control plane server. |
| `TRUEFOUNDRY_API_KEY` | Unset | String | API key used to vend agent tokens for saved-agent turns. Required when `TRUEFOUNDRY_SERVICEFOUNDRY_SERVER_URL` is set [packages/trueforge/.env.example:32](). |
| `TRUEFOUNDRY_SERVICEFOUNDRY_HTTP_TIMEOUT_MS` | `10000` | Positive integer | Maximum milliseconds for general ServiceFoundry HTTP requests [packages/trueforge/src/config.ts:130]() |
| `TRUEFOUNDRY_SERVICEFOUNDRY_HTTP_AGENT_TIMEOUT_MS` | `3000` | Positive integer | Maximum milliseconds for ServiceFoundry agent creation/update/deletion calls [packages/trueforge/src/config.ts:133]() |
| `TRUEFOUNDRY_SANDBOX_ENABLED` | `false` [packages/trueforge/.env.example:52]() | Boolean (`true`/`false`) | When `true`, enables a shared sandbox for all tenants in TrueFoundry mode. Disables PUT settings [packages/trueforge/.env.example:52](). |
| `TRUEFOUNDRY_SANDBOX_PROVIDER` | Unset | `daytona` or `truefoundry` [packages/trueforge/src/config.ts:174-185]() | Specifies the sandbox provider to use when `TRUEFOUNDRY_SANDBOX_ENABLED` is `true` [packages/trueforge/.env.example:53](). |
| `TRUEFOUNDRY_SANDBOX_API_KEY` | Unset | String | API key for the sandbox provider. Required for `daytona` provider [packages/trueforge/.env.example:55](). |
| `TRUEFOUNDRY_SANDBOX_SERVER_URL` | Unset | URL string | Server URL for the sandbox provider. Required for `truefoundry` provider [packages/trueforge/.env.example:57](). |
| `TRUEFOUNDRY_SANDBOX_SETTINGS` | Unset | JSON string | Provider-specific JSON settings for the sandbox [packages/trueforge/.env.example:59-60](). |

Sources: [packages/trueforge/src/config.ts:125-135](), [packages/trueforge/src/config.ts:174-185](), [packages/trueforge/.env.example:32](), [packages/trueforge/.env.example:52-60](), [packages/trueforge/src/main.ts:125-136]()

---

## Mutual TLS (mTLS) Configuration

Enables internal and external mutual TLS enforcement for secure transport between the API server, the background controller process, and upstream ServiceFoundry components [packages/trueforge/src/main.ts:134]() [packages/trueforge/src/http/tls.ts]().

| Variable | Default | Validation Rule | Description |
| :--- | :--- | :--- | :--- |
| `TRUEFORGE_MTLS_ENABLED` | `false` [packages/trueforge/.env.example:39]() | Boolean (`true`/`false`) | Enables HTTPS listener with client certificate verification (excluding `/healthz`) and controller-to-server mTLS certificates [packages/trueforge/.env.example:36-40](). |
| `TRUEFORGE_MTLS_CERTS_DIR` | Unset | Absolute filesystem path | Directory containing the mTLS certificate triple (`tls.crt`, `tls.key`, `ca.crt`) [packages/trueforge/.env.example:40](), [packages/trueforge/.env.example:46-47](). |
| `TRUEFOUNDRY_MTLS_ENABLED` | `false` [packages/trueforge/.env.example:44]() | Boolean (`true`/`false`) | Enables internal mTLS for calls to the ServiceFoundry server. Presents client certificate and upgrades `http://` peer URL to `https://` [packages/trueforge/.env.example:43-45](). |
| `TRUEFOUNDRY_MTLS_CERTS_DIR` | Unset | Absolute filesystem path | Directory holding the mTLS cert triple (`tls.crt`, `tls.key`, `ca.crt`) when `TRUEFOUNDRY_MTLS_ENABLED=true` [packages/trueforge/.env.example:48-49](). |

Sources: [packages/trueforge/.env.example:36-49](), [packages/trueforge/src/main.ts:134]()

---

## Catalog Configuration

These variables allow overriding the default inlined YAML catalogs for models, MCP servers, skills, and sandbox providers.

| Variable | Default | Description |
| :--- | :--- | :--- |
| `MODEL_CATALOG_PATH` | Unset | Absolute path to a YAML file for model providers. Overrides the build-time inlined catalog [packages/trueforge/.env.example:24](). |
| `MCP_CATALOG_PATH` | Unset | Absolute path to a YAML file for MCP servers. Overrides the build-time inlined catalog [packages/trueforge/.env.example:65](). |
| `SKILL_CATALOG_PATH` | Unset | Absolute path to a YAML file for skills. Overrides the build-time inlined catalog [packages/trueforge/.env.example:69](). |
| `SANDBOX_CATALOG_PATH` | Unset | Absolute path to a YAML file for sandbox providers. Overrides the build-time inlined catalog [packages/trueforge/.env.example:73](). |

Sources: [packages/trueforge/.env.example:24](), [packages/trueforge/.env.example:65](), [packages/trueforge/.env.example:69](), [packages/trueforge/.env.example:73]()

---

## Frontend Configuration

| Variable | Default | Description |
| :--- | :--- | :--- |
| `FRONTEND_DIR` | `packages/trueforge/dist/_frontend` or `packages/frontend/dist` | Absolute path to the directory containing the frontend build assets. If unset or no build is found, the server serves only the API [packages/trueforge/.env.example:77](). |

Sources: [packages/trueforge/.env.example:77]()

---

## Controller Configuration

The controller is a dedicated process for managing scheduled tasks. It communicates with the main server API.

| Variable | Default | Description |
| :--- | :--- | :--- |
| `TRUEFORGE_API_KEY` | `trueforge-standalone` (standalone) or `placeholder-value-please-generate-your-own` (distributed) [packages/trueforge/src/config.ts:45](), [charts/trueforge/values.yaml:102]() | API key used by the controller to authenticate with the server API for schedule dispatch [packages/trueforge/tests/unit/controller/scheduleDispatch.test.ts:103](). |
| `SERVER_URL` | `http(s)://<fullname>:<service.port>` (in-cluster) [charts/trueforge/templates/_helpers.tpl:108]() | Base URL the controller uses to reach the server API. Defaults to the in-cluster service when empty [charts/trueforge/templates/_helpers.tpl:108](). |

Sources: [packages/trueforge/src/config.ts:45](), [packages/trueforge/tests/unit/controller/scheduleDispatch.test.ts:103](), [charts/trueforge/values.yaml:102](), [charts/trueforge/templates/_helpers.tpl:108]()

---

## Turn Execution and Streaming Settings

These variables control the lifecycle and streaming behavior of agent turns.

| Variable | Default | Validation Rule | Description |
| :--- | :--- | :--- | :--- |
| `SERVER_EXECUTION_TIMEOUT_SECONDS` | `600` (10 minutes) | Positive integer | Maximum seconds a single turn may run before cancellation [packages/trueforge/.env.example:111](). |
| `TURN_STREAM_TTL_SECONDS` | `SERVER_EXECUTION_TIMEOUT_SECONDS + 300` | Positive integer | Time-to-live for active turn streams [packages/trueforge/.env.example:113](). |
| `TURN_STREAM_POST_COMPLETION_TTL_SECONDS` | `300` (5 minutes) | Positive integer | Time completed streams remain available after completion [packages/trueforge/.env.example:115](). |
| `TURN_SUBSCRIBE_TIMEOUT_MS` | `600000` (10 minutes) | Positive integer | Maximum milliseconds a subscribe request stays open [packages/trueforge/.env.example:117](). |

Sources: [packages/trueforge/.env.example:111-117]()

---

## Configuration Data Flow

The following diagram bridges the natural language environment space to the underlying code entities in `packages/trueforge/src/config.ts` and `packages/trueforge/src/main.ts`.

```mermaid
graph TD
    subgraph "Environment Space"
        ENV["process.env"]
    end

    subgraph "Code Entity Space: packages/trueforge/src/config.ts"
        parseBoolean["parseBoolean()"]
        parsePort["parsePort()"]
        parsePublicBaseUrl["parsePublicBaseUrl()"]
        parsePositiveInt["parsePositiveInt()"]
        parseOidcScopes["parseOidcScopes()"]
        parseOidcAllowedEmails["parseOidcAllowedEmails()"]
        parsePostgresSslMode["parsePostgresSslMode()"]
        parseTrueFoundrySandboxProvider["parseTrueFoundrySandboxProvider()"]
        getEnv["getEnv()"]
        configObj["configuration object (Exported Default)"]
    end

    subgraph "Code Entity Space: packages/trueforge/src/main.ts"
        main["main.ts Entry Point"]
        standalone["Sqlite Persistence & Standalone Runtime"]
        distributed["Postgres + Redis Persistence & Cluster Runtime"]
    end

    ENV -- "PORT" --> parsePort
    ENV -- "PUBLIC_BASE_URL" --> parsePublicBaseUrl
    ENV -- "STANDALONE" --> parseBoolean
    ENV -- "POSTGRES_*" --> getEnv
    ENV -- "REDIS_URL" --> getEnv
    ENV -- "OIDC_*" --> getEnv
    ENV -- "SQLITE_PATH" --> getEnv
    ENV -- "TRUEFOUNDRY_*" --> getEnv
    ENV -- "TRUEFORGE_MTLS_*" --> parseBoolean
    ENV -- "TRUEFORGE_MTLS_CERTS_DIR" --> getEnv
    ENV -- "OIDC_SCOPES" --> parseOidcScopes
    ENV -- "OIDC_ALLOWED_EMAILS" --> parseOidcAllowedEmails
    ENV -- "POSTGRES_SSL_MODE" --> parsePostgresSslMode
    ENV -- "TRUEFOUNDRY_SANDBOX_PROVIDER" --> parseTrueFoundrySandboxProvider
    ENV -- "SERVER_EXECUTION_TIMEOUT_SECONDS" --> parsePositiveInt
    ENV -- "GRACEFUL_TIMEOUT_SECONDS" --> parsePositiveInt
    ENV -- "REDIS_REQUEST_REPLY_TIMEOUT_MS" --> parsePositiveInt
    ENV -- "TRUEFOUNDRY_SERVICEFOUNDRY_HTTP_TIMEOUT_MS" --> parsePositiveInt
    ENV -- "TRUEFOUNDRY_SERVICEFOUNDRY_HTTP_AGENT_TIMEOUT_MS" --> parsePositiveInt


    parsePort --> configObj
    parsePublicBaseUrl --> configObj
    parseBoolean --> configObj
    getEnv --> configObj
    parseOidcScopes --> configObj
    parseOidcAllowedEmails --> configObj
    parsePostgresSslMode --> configObj
    parseTrueFoundrySandboxProvider --> configObj
    parsePositiveInt --> configObj

    configObj -- "STANDALONE == true" --> standalone
    configObj -- "STANDALONE == false" --> distributed
    standalone --> main
    distributed --> main
```

Sources: [packages/trueforge/src/config.ts:48-191](), [packages/trueforge/src/main.ts:6-44]()

---

## Database Selection Logic

Depending on the evaluated `STANDALONE` configuration flag, the server dynamically loads the appropriate persistence modules and migration scripts [packages/trueforge/src/main.ts:85-112]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        ConfigState["Configuration State (STANDALONE)"]
    end

    subgraph "Code Entity Space: packages/trueforge/src/main.ts"
        SFlag["configuration.STANDALONE"]
        SqliteStores["SqliteSessionStore, SqliteAgentStore, SqliteScheduleStore"]
        PostgresStores["PostgresAgentStore, PostgresSessionStore, etc."]
        MigrateSqlite["createSqliteDb() & migrateSqliteToLatest()"]
        MigratePg["Kysely Postgres Pool & migrateToLatest()"]
    end

    ConfigState --> SFlag
    SFlag -- "true" --> SqliteStores
    SFlag -- "true" --> MigrateSqlite
    SFlag -- "false" --> PostgresStores
    SFlag -- "false" --> MigratePg
```

Sources: [packages/trueforge/src/config.ts:9-13](), [packages/trueforge/src/main.ts:76-112]()

---

## Helm Chart Mappings

When deploying TrueForge via the Kubernetes Helm chart (`charts/trueforge`), values configured in `values.yaml` map directly to the corresponding environment variables [charts/trueforge/values.yaml:42-43]().

| Helm Chart Key | Environment Variable | Default Value |
| :--- | :--- | :--- |
| `server.port` | `PORT` | `8790` [charts/trueforge/values.yaml:59]() |
| `server.publicBaseUrl` | `PUBLIC_BASE_URL` | `''` [charts/trueforge/values.yaml:63]() |
| `server.gracefulTimeoutSeconds` | `GRACEFUL_TIMEOUT_SECONDS` | `30` [charts/trueforge/values.yaml:66]() |
| `configs.oidc.enabled` | `OIDC_ENABLED` | `false` [charts/trueforge/values.yaml:115]() |
| `configs.oidc.issuerUrl` | `OIDC_ISSUER_URL` | `''` [charts/trueforge/values.yaml:116]() |
| `configs.oidc.clientId` | `OIDC_CLIENT_ID` | `''` [charts/trueforge/values.yaml:117]() |
| `configs.oidc.clientSecret` | `OIDC_CLIENT_SECRET` | `''` [charts/trueforge/values.yaml:118]() |
| `configs.oidc.userReferenceClaim` | `OIDC_USER_REFERENCE_CLAIM` | `sub` [charts/trueforge/values.yaml:125]() |
| `configs.oidc.userDisplayNameClaim` | `OIDC_USER_DISPLAY_NAME_CLAIM` | `name` [charts/trueforge/values.yaml:126]() |
| `configs.oidc.userRoleClaim` | `OIDC_USER_ROLE_CLAIM` | `groups` [charts/trueforge/values.yaml:127]() |
| `configs.oidc.adminRoleValue` | `OIDC_ADMIN_ROLE_VALUE` | `admin` [charts/trueforge/values.yaml:128]() |
| `configs.oidc.scopes` | `OIDC_SCOPES` | `openid,profile,email` [charts/trueforge/values.yaml:129]() |
| `configs.oidc.allowedEmails` | `OIDC_ALLOWED_EMAILS` | `''` [charts/trueforge/values.yaml:132]() |
| `apiKey` | `TRUEFORGE_API_KEY` | `placeholder-value-please-generate-your-own` [charts/trueforge/values.yaml:102]() |
| `postgresql.enabled` | `STANDALONE` | `false` (implicitly, when enabled) [charts/trueforge/Chart.yaml:26]() |
| `postgresql.auth.username` | `POSTGRES_USER` | `trueforge` [charts/trueforge/README.md:25]() |
| `postgresql.auth.password` | `POSTGRES_PASSWORD` | `trueforge` [charts/trueforge/README.md:25]() |
| `postgresql.auth.database` | `POSTGRES_DB` | `trueforge` [charts/trueforge/templates/_helpers.tpl:176]() |
| `trueforge.postgres.host` (helper) | `POSTGRES_HOST` | `{{ .Release.Name }}-postgresql` [charts/trueforge/templates/_helpers.tpl:161]() |
| `trueforge.postgres.port` (helper) | `POSTGRES_PORT` | `5432` [charts/trueforge/templates/_helpers.tpl:168]() |
| `redis.enabled` | `STANDALONE` | `false` (implicitly, when enabled) [charts/trueforge/Chart.yaml:29]() |
| `trueforge.redis.bundledUrl` (helper) | `REDIS_URL` | `redis://{{ .Release.Name }}-redis-master:6379` [charts/trueforge/templates/_helpers.tpl:188]() |
| `controller.serverUrl` | `SERVER_URL` | `http(s)://<fullname>:<service.port>` [charts/trueforge/templates/_helpers.tpl:108]() |

Sources: [charts/trueforge/values.yaml:42-162](), [charts/trueforge/templates/_helpers.tpl:108](), [charts/trueforge/templates/_helpers.tpl:161](), [charts/trueforge/templates/_helpers.tpl:168](), [charts/trueforge/templates/_helpers.tpl:176](), [charts/trueforge/templates/_helpers.tpl:188](), [charts/trueforge/Chart.yaml:26](), [charts/trueforge/Chart.yaml:29](), [charts/trueforge/README.md:25]()

---

# Page: Release & CI/CD Pipeline

# Release & CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/pre.json](.changeset/pre.json)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [RELEASING.md](RELEASING.md)
- [package.json](package.json)
- [scripts/check-migration-order.sh](scripts/check-migration-order.sh)

</details>



This section provides a high-level overview of the automated processes that ensure code quality and handle the distribution of TrueForge artifacts. The pipeline manages everything from pull request validation in `ci.yml` to the multi-stage release of npm packages, Docker images, and Helm charts via `release.yml` [.github/workflows/ci.yml:1-15](), [.github/workflows/release.yml:1-16]().

For full details on versioning and release mechanisms, see [Release Workflow & Changesets](#7.1). For details on PR validation and quality checks, see [CI Pipeline & Code Quality](#7.2).

---

## CI Pipeline & Code Quality

The Continuous Integration pipeline validates monorepo code health using path-based change detection and strict execution order checks [.github/workflows/ci.yml:17-91]().

*   **Change Detection**: `dorny/paths-filter` evaluates modified paths to selectively trigger checks for `packages/trueforge-core`, `packages/trueforge`, `packages/frontend`, `packages/trueforge-ui`, or database stores [.github/workflows/ci.yml:33-90]().
*   **Pipeline Stages**: Executes formatting (`pnpm format:check`), type-checking (`pnpm typecheck`), type-aware linting (`pnpm lint:ci`), and building (`pnpm build`) in a deterministic sequence [.github/workflows/ci.yml:112-174]().
*   **Store Contracts**: Tests database compatibility across both SQLite and Postgres backends. The `store` filter in `ci.yml` specifically targets changes in `packages/trueforge/src/db/**`, `packages/trueforge/tests/db/**`, and related core models and schemas to trigger these tests [.github/workflows/ci.yml:69-84]().
*   **Migration Ordering**: Scripts such as `scripts/check-migration-order.sh` guarantee that new database migrations strictly sort after existing ones on `origin/main` [scripts/check-migration-order.sh:1-49]().

For comprehensive documentation, refer to [CI Pipeline & Code Quality](#7.2).

### CI Workflow to Code Entity Mapping
The following diagram bridges natural language CI phases to their underlying workflow definitions and package scripts.

**CI Workflow Mapping**
```mermaid
graph TD
    subgraph "GitHub Actions"
        CI_WORKFLOW[".github/workflows/ci.yml"]
        MIG_CHECK["migration-order job"]
        TYPECHECK_BUILD["typecheck-and-build job"]
    end

    subgraph "Root package.json Scripts"
        FORMAT_CHECK["pnpm format:check"]
        TYPECHECK["pnpm typecheck"]
        LINT_CI["pnpm lint:ci"]
        BUILD["pnpm build"]
        CHECK_MIGRATION_ORDER["scripts/check-migration-order.sh"]
    end

    subgraph "Code Entities"
        TRUEFORGE_CORE["packages/trueforge-core"]
        TRUEFORGE["packages/trueforge"]
        FRONTEND["packages/frontend"]
        TRUEFORGE_UI["packages/trueforge-ui"]
        TRUEFORGE_SDK["packages/trueforge-sdk"]
        DB_MIGRATIONS["packages/trueforge/src/db/*/migrations"]
    end

    CI_WORKFLOW --> TYPECHECK_BUILD
    TYPECHECK_BUILD --> FORMAT_CHECK
    TYPECHECK_BUILD --> TYPECHECK
    TYPECHECK_BUILD --> LINT_CI
    TYPECHECK_BUILD --> BUILD

    CI_WORKFLOW --> MIG_CHECK
    MIG_CHECK --> CHECK_MIGRATION_ORDER

    TYPECHECK --> TRUEFORGE_CORE & TRUEFORGE_UI & TRUEFORGE & FRONTEND
    LINT_CI --> TRUEFORGE_CORE & TRUEFORGE_UI & TRUEFORGE & FRONTEND
    BUILD --> TRUEFORGE_CORE & TRUEFORGE_SDK & TRUEFORGE_UI & FRONTEND & TRUEFORGE

    CHECK_MIGRATION_ORDER --> DB_MIGRATIONS
```
Sources: [.github/workflows/ci.yml:1-196](), [package.json:22-26](), [package.json:54](), [package.json:9](), [scripts/check-migration-order.sh:1-49]()

---

## Release Workflow & Changesets

TrueForge implements a changesets-based release flow for version control and publishing across four public packages: `@truefoundry/trueforge-core`, `@truefoundry/trueforge`, `@truefoundry/trueforge-sdk`, and `@truefoundry/trueforge-ui` [RELEASING.md:36-41]().

*   **Versioning**: Changesets collect intent-driven version intents via `.changeset/*.md` files [RELEASING.md:51-53](). The `release.yml` workflow automates the version bumping and changelog generation process, creating a "Version Packages" PR when changesets are pending [.github/workflows/release.yml:60-97]().
*   **Trusted Publishing**: Public packages utilize GitHub OIDC token exchange (`id-token: write`) for secure publishing to npm without stored long-lived tokens [RELEASING.md:78-88](). The `publish` job in `release.yml` is configured with `id-token: write` permissions [.github/workflows/release.yml:175-176]().
*   **Promotion Chain**: Successful npm publication of `@truefoundry/trueforge` triggers downstream container image builds via `Dockerfile` and Helm chart release preparation [RELEASING.md:3-12](). This is handled by a reusable workflow `build-and-prepare-chart-release.yml` called after `@truefoundry/trueforge` is published [RELEASING.md:8-9]().
*   **Prerelease Mode**: The repository supports a prerelease mode, managed by the presence of `.changeset/pre.json`. This file, when present, configures versions to include a `rc` dist-tag, allowing for release candidate builds [RELEASING.md:67-74](), [.changeset/pre.json:1-4]().

For details on the publishing pipeline, RC modes, and OIDC setup, see [Release Workflow & Changesets](#7.1).

### Artifact Release Chain Mapping
This diagram maps the release pipeline stages to the physical configuration files and package directories.

**Artifact Release Chain**
```mermaid
graph LR
    subgraph "Source Control"
        CHANGESETS_DIR[".changeset/"]
        PRE_JSON[".changeset/pre.json"]
        DOCKERFILE["Dockerfile"]
        HELM_CHART_DIR["charts/trueforge/"]
    end

    subgraph "GitHub Actions Workflows"
        RELEASE_WFLOW[".github/workflows/release.yml"]
        BUILD_CHART_WFLOW["build-and-prepare-chart-release.yml"]
        RELEASE_CHART_WFLOW["release-chart.yml"]
    end

    subgraph "Published Artifacts"
        NPM_CORE["@truefoundry/trueforge-core (npm)"]
        NPM_TRUEFORGE["@truefoundry/trueforge (npm)"]
        NPM_SDK["@truefoundry/trueforge-sdk (npm)"]
        NPM_UI["@truefoundry/trueforge-ui (npm)"]
        PROD_IMAGE["trueforge:prod (Docker Image)"]
        HELM_CHART["trueforge (Helm Chart)"]
    end

    CHANGESETS_DIR -- "Version Packages PR" --> RELEASE_WFLOW
    PRE_JSON -- "Controls RC/latest" --> RELEASE_WFLOW
    RELEASE_WFLOW -- "pack job" --> NPM_CORE & NPM_TRUEFORGE & NPM_SDK & NPM_UI
    RELEASE_WFLOW -- "publish job (OIDC)" --> NPM_CORE & NPM_TRUEFORGE & NPM_SDK & NPM_UI
    NPM_TRUEFORGE -- "Published event" --> BUILD_CHART_WFLOW
    BUILD_CHART_WFLOW -- "Builds image" --> DOCKERFILE
    DOCKERFILE -- "Tagged with appVersion" --> PROD_IMAGE
    BUILD_CHART_WFLOW -- "Prepares chart release PR" --> HELM_CHART_DIR
    HELM_CHART_DIR -- "Merge PR / Push tag" --> RELEASE_CHART_WFLOW
    RELEASE_CHART_WFLOW -- "Packages & Pushes" --> HELM_CHART
```
Sources: [RELEASING.md:1-12](), [RELEASING.md:46-58](), [RELEASING.md:67-74](), [.github/workflows/release.yml:30-216](), [.changeset/pre.json:1-4]()

---

## SDK & Sandbox Automation

In addition to core application packages, dedicated pipelines maintain specialized components:

*   **SDK Generation**: The `sdk:generate` script, typically triggered by changes in the OpenAPI specification, uses Fern to generate the TypeScript SDK. This ensures `packages/trueforge-sdk` remains synchronized with the server's API [package.json:31](). The `changeset:sdk-regen` script also adds a changeset for the SDK when it's regenerated [package.json:15]().
*   **Sandbox Images**: Isolated execution runtimes are built using `packages/trueforge-core/scripts/sandbox/sandbox.Dockerfile` and pushed via automated maintenance workflows [RELEASING.md:23](). The `push-sandbox-image.yml` workflow handles this process [RELEASING.md:11]().

For more information on client generation, see [SDK Generation Pipeline (Fern)](./4.2.md).

### Release & CI Summary Table

| Stage | Trigger | Tooling | Primary Artifacts |
| :--- | :--- | :--- | :--- |
| **Validation** | PR Push | `pnpm`, `jest`, `eslint` | Test reports, Lint results [.github/workflows/ci.yml:1-196]() |
| **SDK Regen** | Code Change | `Fern`, `openapi:write` | `packages/trueforge-sdk` [package.json:27](), [package.json:31]() |
| **Versioning** | Merge to Main | `Changesets` | `CHANGELOG.md`, `package.json` updates [RELEASING.md:51-55]() |
| **Publishing** | Merge Version PR | GitHub OIDC, `npm` | npm packages [.github/workflows/release.yml:167-216]() |
| **Promotion** | Post-npm Publish | `Docker`, `Helm` | Docker Image, Helm Chart [RELEASING.md:8-10]() |

Sources: [.github/workflows/ci.yml:1-196](), [RELEASING.md:1-25](), [package.json:27](), [package.json:31]()

---

# Page: Release Workflow & Changesets

# Release Workflow & Changesets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/boot-loader-status-text.md](.changeset/boot-loader-status-text.md)
- [.changeset/pre.json](.changeset/pre.json)
- [.changeset/pre/20260907200000-sandbox-desired-skills.md](.changeset/pre/20260907200000-sandbox-desired-skills.md)
- [.changeset/pre/20260908014909-tfy-skills-catalog-proxy.md](.changeset/pre/20260908014909-tfy-skills-catalog-proxy.md)
- [.changeset/pre/20260908071001-regenerate-sdk-from-openapi.md](.changeset/pre/20260908071001-regenerate-sdk-from-openapi.md)
- [.changeset/pre/20260908121652-regenerate-sdk-from-openapi.md](.changeset/pre/20260908121652-regenerate-sdk-from-openapi.md)
- [.changeset/pre/20260908173000-age-2128-fqn-skills.md](.changeset/pre/20260908173000-age-2128-fqn-skills.md)
- [.changeset/pre/20260908212006-regenerate-sdk-from-openapi.md](.changeset/pre/20260908212006-regenerate-sdk-from-openapi.md)
- [.changeset/pre/20260909054805-regenerate-sdk-from-openapi.md](.changeset/pre/20260909054805-regenerate-sdk-from-openapi.md)
- [.changeset/pre/add-agent-schedules-tab.md](.changeset/pre/add-agent-schedules-tab.md)
- [.changeset/pre/add-documentation-links.md](.changeset/pre/add-documentation-links.md)
- [.changeset/pre/agent-chat-navigation.md](.changeset/pre/agent-chat-navigation.md)
- [.changeset/pre/agent-sessions-infinite-scroll.md](.changeset/pre/agent-sessions-infinite-scroll.md)
- [.changeset/pre/agents-library-table-scroll.md](.changeset/pre/agents-library-table-scroll.md)
- [.changeset/pre/created-by-column.md](.changeset/pre/created-by-column.md)
- [.changeset/pre/popover-select-portal.md](.changeset/pre/popover-select-portal.md)
- [.changeset/pre/quiet-chats-reset.md](.changeset/pre/quiet-chats-reset.md)
- [.changeset/pre/scheduled-turn-agent-token.md](.changeset/pre/scheduled-turn-agent-token.md)
- [.changeset/pre/show-agent-metric-statistics.md](.changeset/pre/show-agent-metric-statistics.md)
- [.changeset/thinking-orb-loader.md](.changeset/thinking-orb-loader.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [RELEASING.md](RELEASING.md)
- [package.json](package.json)
- [scripts/check-migration-order.sh](scripts/check-migration-order.sh)

</details>



## Purpose & Scope

This page documents the multi-stage release pipeline and versioning infrastructure for TrueForge. It covers changesets-based monorepo versioning, the automated GitHub Actions publishing workflow (`release.yml`), npm trusted publishing via OIDC and provenance, the promotion chain from npm packages to production Docker containers and Helm charts, and prerelease (`rc`) mode management.

---

## Release Pipeline Overview

The release workflow automates the transition from monorepo source code to published npm packages, container images, and Helm charts. The promotion chain flows sequentially across artifacts:

1. **npm Packages**: Source of truth for core libraries, the application, SDK, and UI components [RELEASING.md:18]().
2. **Production Docker Image**: Installs a specific published npm version of `@truefoundry/trueforge` [RELEASING.md:20]().
3. **Helm Chart**: References a specific container image tag and updates the `appVersion` [RELEASING.md:19]().

### Promotion Chain Diagram

This diagram bridges natural language concepts with the underlying GitHub Actions workflow files and target registries.

"Promotion Flow: Source to Helm"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Developer adds Changeset"]
        B["Version Packages PR"]
        C["npm Release"]
        D["Docker Build"]
        E["Helm Chart Release"]
    end

    subgraph "Code Entity Space"
        A -->|pnpm changeset| B
        B -->|".github/workflows/release.yml"| C
        C -->|".github/workflows/build-and-prepare-chart-release.yml"| D
        D -->|".github/workflows/release-chart.yml"| E
        
        C -- "npm publish" --> NPM["npmjs.com"]
        D -- "docker push" --> JFROG["tfy.jfrog.io"]
        E -- "helm push" --> OCI["OCI Registry"]
    end
```
**Sources:** [RELEASING.md:6-12](), [.github/workflows/release.yml:1-16]()

---

## Changesets & Versioning

TrueForge uses `@changesets/cli` to manage semantic versioning and changelogs across monorepo packages [RELEASING.md:46-55]().

### Release Modes
* **Latest (Stable)**: Default mode when `.changeset/pre.json` is absent [RELEASING.md:68](). Merging the automated "Version Packages" PR publishes packages to the `latest` dist-tag on npm [RELEASING.md:54]().
* **Prerelease (RC)**: Entered via `pnpm changeset pre enter rc` [RELEASING.md:72](). This initializes `.changeset/pre.json` [RELEASING.md:72](), [RELEASING.md:73](), [RELEASING.md:74](), [RELEASING.md:75](), [RELEASING.md:76](), [RELEASING.md:77](), [RELEASING.md:78](), [RELEASING.md:79](), [RELEASING.md:80](), [RELEASING.md:81](), [RELEASING.md:82](), [RELEASING.md:83](), [RELEASING.md:84](), [RELEASING.md:85](), [RELEASING.md:86](), [RELEASING.md:87](), [RELEASING.md:88](), [RELEASING.md:89](), [RELEASING.md:90](), [RELEASING.md:91](), [RELEASING.md:92](), [RELEASING.md:93](), [RELEASING.md:94](), [RELEASING.md:95](), [RELEASING.md:96](), [RELEASING.md:97](), [RELEASING.md:98](), [RELEASING.md:99](), [RELEASING.md:100](), [RELEASING.md:101](), [RELEASING.md:102](), [RELEASING.md:103](), [RELEASING.md:104](), [RELEASING.md:105](), [RELEASING.md:106](), [RELEASING.md:107](), [RELEASING.md:108](), [RELEASING.md:109](), [RELEASING.md:110](), [RELEASING.md:111](), [RELEASING.md:112](), [RELEASING.md:113](), [RELEASING.md:114](), [RELEASING.md:115](), [RELEASING.md:116](), [RELEASING.md:117](), [RELEASING.md:118](), [RELEASING.md:119](), [RELEASING.md:120](), [RELEASING.md:121](), [RELEASING.md:122](), [RELEASING.md:123](), [RELEASING.md:124](), [RELEASING.md:125](), [RELEASING.md:126](), [RELEASING.md:127](), [RELEASING.md:128](), [RELEASING.md:129](), [RELEASING.md:130](), [RELEASING.md:131](), [RELEASING.md:132](), [RELEASING.md:133](), [RELEASING.md:134](), [RELEASING.md:135](), [RELEASING.md:136](), [RELEASING.md:137](), [RELEASING.md:138](), [RELEASING.md:139](), [RELEASING.md:140](), [RELEASING.md:141](), [RELEASING.md:142](), [RELEASING.md:143](), [RELEASING.md:144](), [RELEASING.md:145](), [RELEASING.md:146](), [RELEASING.md:147](), [RELEASING.md:148](), [RELEASING.md:149](), [RELEASING.md:150](), [RELEASING.md:151](), [RELEASING.md:152](), [RELEASING.md:153](), [RELEASING.md:154](), [RELEASING.md:155](), [RELEASING.md:156](), [RELEASING.md:157](), [RELEASING.md:158](), [RELEASING.md:159](), [RELEASING.md:160](), [RELEASING.md:161](), [RELEASING.md:162](), [RELEASING.md:163](), [RELEASING.md:164](), [RELEASING.md:165](), [RELEASING.md:166](), [RELEASING.md:167](), [RELEASING.md:168](), [RELEASING.md:169](), [RELEASING.md:170](), [RELEASING.md:171](), [RELEASING.md:172](), [RELEASING.md:173](), [RELEASING.md:174](), [RELEASING.md:175](), [RELEASING.md:176](), [RELEASING.md:177](), [RELEASING.md:178](), [RELEASING.md:179](), [RELEASING.md:180](), [RELEASING.md:181](), [RELEASING.md:182](), [RELEASING.md:183](), [RELEASING.md:184](), [RELEASING.md:185](), [RELEASING.md:186](), [RELEASING.md:187](), [RELEASING.md:188](), [RELEASING.md:189](), [RELEASING.md:190](), [RELEASING.md:191](), [RELEASING.md:192](), [RELEASING.md:193](), [RELEASING.md:194](), [RELEASING.md:195](), [RELEASING.md:196](), [RELEASING.md:197](), [RELEASING.md:198](), [RELEASING.md:199](), [RELEASING.md:200](), [RELEASING.md:201](), [RELEASING.md:202](), [RELEASING.md:203](), [RELEASING.md:204](), [RELEASING.md:205](), [RELEASING.md:206](), [RELEASING.md:207](), [RELEASING.md:208](), [RELEASING.md:209](), [RELEASING.md:210](), [RELEASING.md:211](), [RELEASING.md:212](), [RELEASING.md:213](), [RELEASING.md:214](), [RELEASING.md:215](), [RELEASING.md:216](), [RELEASING.md:217](), [RELEASING.md:218](), [RELEASING.md:219](), [RELEASING.md:220](), [RELEASING.md:221](), [RELEASING.md:222](), [RELEASING.md:223](), [RELEASING.md:224](), [RELEASING.md:225](), [RELEASING.md:226](), [RELEASING.md:227](), [RELEASING.md:227](), [.changeset/pre.json:1-4](), causing versions to be bumped as `x.y.z-rc.N` and published with the `rc` dist-tag [RELEASING.md:72](). Exiting RC mode is done via `pnpm changeset pre exit` [RELEASING.md:73]().

### Automated SDK Changesets
The SDK regeneration process is integrated into the workflow. When `@truefoundry/trueforge-sdk` changes via OpenAPI updates, `scripts/version.mjs` and `pnpm changeset:sdk-regen` [package.json:15]() ensure version synchronization [RELEASING.md:51-53]().

**Sources:** [RELEASING.md:46-77](), [.github/workflows/release.yml:31-97](), [package.json:15](), [.changeset/pre.json:1-4]()

---

## npm Trusted Publishing (OIDC)

The publishing pipeline (`release.yml`) implements **npm Trusted Publishing** using GitHub's OIDC provider, eliminating the need for long-lived `NPM_TOKEN` secrets [.github/workflows/release.yml:13-15]().

*   **Permissions**: The `publish` job explicitly requests `contents: write` and `id-token: write` [.github/workflows/release.yml:175-177]().
*   **Provenance**: Every public package configures `publishConfig.provenance: true`, and the `publish` job sets `NPM_CONFIG_PROVENANCE: 'true'` to publicly attest the source repository and commit on npmjs.com [.github/workflows/release.yml:201-205]().

**Sources:** [.github/workflows/release.yml:166-205](), [RELEASING.md:78-92]()

---

## Docker & Image Strategy

TrueForge maintains specialized container definitions for different execution tiers:

| Image Type | Dockerfile Reference | Purpose |
| :--- | :--- | :--- |
| **Production** | `Dockerfile` | Minimal runner that installs `@truefoundry/trueforge@$APP_VERSION` [RELEASING.md:20]() |
| **Sandbox** | `packages/trueforge-core/scripts/sandbox/sandbox.Dockerfile` | Isolated code execution environment for agent tools [RELEASING.md:23]() |
| **Dev (Source)** | `Dockerfile.dev` | Multi-stage build from monorepo root for unreleased testing [RELEASING.md:24]() |

### Sandbox Image Pinning
Changes to `scripts/sandbox/**` trigger `push-sandbox-image.yml`, which builds and pushes the sandbox image and automatically opens a pull request to update the image reference [RELEASING.md:11]().

**Sources:** [RELEASING.md:16-24]()

---

## Helm Chart Release Flow

Helm chart publications are coordinated downstream of npm releases via reusable workflows.

### Release Coordination Diagram

This diagram maps the natural language release phases to the execution jobs in `.github/workflows/release.yml` and related build configurations.

"Release Coordination and Version Pinning"
```mermaid
graph LR
    subgraph "Natural Language Space"
        N1["Select Release Mode"]
        N2["Version Packages"]
        N3["Publish npm Packages"]
        N4["Prepare Chart Release"]
    end

    subgraph "Code Entity Space"
        N1 --> J1["select-mode (.github/workflows/release.yml)"]
        N2 --> J2["version (.github/workflows/release.yml)"]
        N3 --> J3["publish (.github/workflows/release.yml)"]
        J3 --> J4["build-and-prepare-chart-release.yml"]
        J4 --> F1["charts/trueforge/values.yaml"]
        J4 --> F2["charts/trueforge/Chart.yaml"]
    end
```
**Sources:** [.github/workflows/release.yml:31-150](), [RELEASING.md:8-12](), [RELEASING.md:68-73]()

---

## Troubleshooting & Constraints

*   **No Version Packages PR**: Occurs when there are no pending `.changeset/*.md` files on `main` [RELEASING.md:102]().
*   **Publish Dist-Tag Mismatches**: Prerelease versions need the `rc` dist-tag, which is set automatically while `pre.json` exists [RELEASING.md:103]().
*   **OIDC Authentication Failures**: Ensure `pnpm >= 11.0.7` is used and that local registry configurations do not inject conflicting `_authToken` settings that bypass token exchange [RELEASING.md:105]().
*   **Missing Frontend Asset Verification**: The `pack` job in `release.yml` verifies the presence of `packages/trueforge/dist/_frontend/index.html` to prevent publishing API-only tarballs [.github/workflows/release.yml:128-131]().

**Sources:** [RELEASING.md:100-111](), [.github/workflows/release.yml:128-131]()

---

# Page: CI Pipeline & Code Quality

# CI Pipeline & Code Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LICENSE](LICENSE)
- [RELEASING.md](RELEASING.md)
- [eslint.config.mjs](eslint.config.mjs)
- [package.json](package.json)
- [scripts/check-migration-order.sh](scripts/check-migration-order.sh)

</details>



The TrueForge CI pipeline ensures codebase integrity across its TypeScript monorepo through automated change detection, multi-stage validation, and cross-provider store contract testing. The workflow is designed to provide fast feedback while maintaining strict quality gates for published packages and generated SDKs.

## Purpose and Scope
This page covers the implementation details of `.github/workflows/ci.yml`, change detection strategies, typechecking, linting, per-package tests, store contract tests, migration ordering checks via `scripts/check-migration-order.sh`, CODEOWNERS governance, and repository issue templates.

Sources: [[.github/workflows/ci.yml:1-15]](), [[scripts/check-migration-order.sh:1-10]]()

---

## Workflow Overview: `ci.yml`

The primary CI workflow is defined in `.github/workflows/ci.yml`. It utilizes a directed acyclic graph (DAG) of jobs to optimize execution time and resource usage [[.github/workflows/ci.yml:1-15]]().

### Change Detection and Matrix Generation
The pipeline begins with the `detect-changes` job, which uses `dorny/paths-filter` to determine which packages require testing based on the files modified in a Pull Request [[.github/workflows/ci.yml:17-35]]().

*   **Shared Roots**: Files such as `package.json`, `pnpm-workspace.yaml`, and `tsconfig.base.json` trigger tests for all packages to ensure workspace-wide configuration changes are validated [[.github/workflows/ci.yml:37-41]]().
*   **Package Matrix**: A dynamic list of changed packages is generated (e.g., `trueforge-core`, `trueforge`, `frontend`, `trueforge-ui`) to drive parallel test execution [[.github/workflows/ci.yml:92-107]]().
*   **Infrastructure Gating**: Changes to Helm charts in `charts/trueforge/**` or container definitions trigger specific chart checks [[.github/workflows/ci.yml:85-90]]().

Sources: [[.github/workflows/ci.yml:17-107]]()

### CI Execution Flow & Code Entity Mapping

The following diagram maps the logical CI stages to their underlying workflow jobs and script execution entities.

**CI Job Dependency & Code Entity Graph**
```mermaid
graph TD
    Start["PR / Merge Group Event"] --> Detect["detect-changes job (.github/workflows/ci.yml)"]
    
    Detect -->|"Always Runs"| GlobalChecks["typecheck-and-build job"]
    Detect -->|"If package changed"| PkgChecks["package-checks matrix job"]
    Detect -->|"If migration paths changed"| MigrationJob["migration-order job"]
    
    subgraph "typecheck-and-build"
        Format["pnpm format:check"]
        Typecheck["pnpm typecheck"]
        Lint["pnpm lint:ci"]
        Build["pnpm build"]
        
        Format --> Typecheck
        Typecheck --> Lint
        Lint --> Build
    end
    
    subgraph "migration-order"
        Script["scripts/check-migration-order.sh"]
    end

    subgraph "package-checks"
        PkgTest["pnpm test:{package}"]
    end

    GlobalChecks --> Result["CI Success/Failure"]
    PkgChecks --> Result
    MigrationJob --> Result
```
Sources: [[.github/workflows/ci.yml:109-191]](), [[scripts/check-migration-order.sh:1-10]]()

---

## Migration Ordering Enforcement

To prevent schema conflicts and ensure historical migration integrity, the CI runs a dedicated `migration-order` validation step prior to merging [[.github/workflows/ci.yml:117-133]]().

### Implementation: `check-migration-order.sh`
The script `scripts/check-migration-order.sh` compares newly added migration files in Postgres and SQLite migration directories against the `origin/main` branch reference [[scripts/check-migration-order.sh:1-50]]().

1.  **Extract Base Reference**: Reads migrations from `packages/trueforge/src/db/postgres/migrations` and `packages/trueforge/src/db/sqlite/migrations` [[scripts/check-migration-order.sh:6-9]]().
2.  **Evaluate Latest Main Migration**: Determines the alphabetically latest migration filename present on `origin/main` [[scripts/check-migration-order.sh:11-16]]().
3.  **Validate Added Files**: Asserts that all newly added migration files sort strictly after the latest migration on `origin/main` [[scripts/check-migration-order.sh:18-49]]().

Sources: [[.github/workflows/ci.yml:117-133]](), [[scripts/check-migration-order.sh:1-50]]()

---

## Code Quality Standards & Linting

TrueForge enforces strict TypeScript compilation and formatting rules across the monorepo [[.github/workflows/ci.yml:134-174]]().

### Validation Sequence
*   **Formatting**: Verified via `pnpm format:check`, caching results in `.prettiercache` [[.github/workflows/ci.yml:152-164]]().
*   **Typechecking**: Runs `pnpm typecheck` to emit workspace declarations (`.d.ts`), which are required for type-aware linting [[.github/workflows/ci.yml:165-168]]().
*   **Linting**: Executes `pnpm lint:ci` utilizing ESLint rules [[.github/workflows/ci.yml:169-171]]().
*   **Build**: Finalizes the pipeline with `pnpm build` [[.github/workflows/ci.yml:172-174]]().

Sources: [[.github/workflows/ci.yml:134-174]]()

---

## Store Contract Testing

The pipeline validates storage implementations against both SQLite and Postgres backends to guarantee parity across data stores [[.github/workflows/ci.yml:69-84]]().

| Store Type | Scope / Target Path | Configuration / Service |
| :--- | :--- | :--- |
| **SQLite** | `packages/trueforge/src/db/**` | Uses `jest.store.sqlite.config.cjs` [[.github/workflows/ci.yml:73]]() |
| **Postgres** | `packages/trueforge/src/db/**` | Uses `jest.store.postgres.config.cjs` and a `postgres:17-alpine` service container [[.github/workflows/ci.yml:72]]() |

Sources: [[.github/workflows/ci.yml:69-84]]()

---

## Governance, CODEOWNERS & Issue Templates

### CODEOWNERS
Review requirements are enforced via `.github/CODEOWNERS`, delegating review authority across specific package boundaries:
*   **General Repository**: Falls through to root maintainers [[.github/CODEOWNERS:6]]().
*   **UI & Frontend Subpackages**: Handled by UI engineering owners for `/packages/trueforge-ui/` and `/packages/frontend/` [[.github/CODEOWNERS:8-9]]().
*   **Changesets**: Tracks versioning updates [[.github/CODEOWNERS:11]]().

Sources: [[.github/CODEOWNERS:1-12]]()

### Issue Templates & Security Reporting
*   **Bug Reports**: Configured via `.github/ISSUE_TEMPLATE/bug_report.yml`, capturing environment details, deployment mode (Standalone/Docker/Helm), and logs [[.github/ISSUE_TEMPLATE/bug_report.yml:1-59]]().
*   **Feature Requests**: Configured via `.github/ISSUE_TEMPLATE/feature_request.yml` [[.github/ISSUE_TEMPLATE/feature_request.yml:1-29]]().
*   **Security Policy**: Directs vulnerability reporting to `security@truefoundry.com` or private GitHub advisories rather than public issues [[.github/ISSUE_TEMPLATE/config.yml:7-8]]().

Sources: [[.github/ISSUE_TEMPLATE/bug_report.yml:1-59]](), [[.github/ISSUE_TEMPLATE/feature_request.yml:1-29]](), [[.github/ISSUE_TEMPLATE/config.yml:7-8]]()

---

# Page: Benchmark Harness

# Benchmark Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/.env.example](benchmark/.env.example)
- [benchmark/.gitignore](benchmark/.gitignore)
- [benchmark/Dockerfile](benchmark/Dockerfile)
- [benchmark/README.md](benchmark/README.md)
- [benchmark/aggregate.py](benchmark/aggregate.py)
- [benchmark/bench_matrix.py](benchmark/bench_matrix.py)
- [benchmark/judge.py](benchmark/judge.py)
- [benchmark/mcp_config.example.json](benchmark/mcp_config.example.json)
- [benchmark/prompts/system.md](benchmark/prompts/system.md)
- [benchmark/requirements-deepagents.txt](benchmark/requirements-deepagents.txt)
- [benchmark/requirements.txt](benchmark/requirements.txt)
- [benchmark/setup.py](benchmark/setup.py)

</details>



The **Benchmark Harness** is a self-contained evaluation toolset designed to measure agent performance on complex, cross-system enterprise tasks [benchmark/README.md:1-12](). It provides a standardized framework to compare **TrueForge** against **Claude Managed Agents (CMA)** and **deepagents (LangGraph)** using a blind LLM judge to evaluate accuracy, cost, and latency side-by-side [benchmark/README.md:1-12]().

For detailed instructions on configuration and execution, see [Running the Benchmark](#8.1). For details on the underlying runner design and cost normalization models, see [Benchmark Architecture & Cost Model](#8.2).

## Overview of the Benchmark Suite

The benchmark measures an agent's ability to discover schemas, construct cross-system data joins, and synthesize grounded answers across three backend services exposed as MCP servers [benchmark/README.md:16-29]():
* **`pm`**: A Jira-style project management server [benchmark/README.md:21]()
* **`crm`**: A Salesforce-style CRM server [benchmark/README.md:22]()
* **`file-server`**: A Drive-style document store [benchmark/README.md:23]()

The suite utilizes the **L1-L2 tasks from DevRev's Enterprise-Bench** dataset [benchmark/README.md:32-34](). Each task consists of a prompt and strict grading criteria (`criteria.yaml`) [benchmark/README.md:38-43]().

### The Three Arms
The harness implements three execution arms, all sharing the same system prompt (`prompts/system.md`) [benchmark/README.md:49-59]():
* **`tfy` (TrueForge)**: Executes via TrueForge's native HTTP API (`/api/v1`) [benchmark/bench_matrix.py:42-96]() with an inline agent specification [benchmark/bench_matrix.py:48-77]().
* **`cma` (Claude Managed Agents)**: Executes via Anthropic-hosted cloud environments and agent sessions [benchmark/setup.py:30-59]().
* **`deepagents`**: Executes locally using LangGraph's `create_deep_agent` loop [benchmark/README.md:9-9]() and requires separate installation due to conflicting dependencies [benchmark/requirements-deepagents.txt:1-5]().

Sources: [benchmark/README.md:1-62](), [benchmark/bench_matrix.py:41-77](), [benchmark/setup.py:30-60](), [benchmark/requirements-deepagents.txt:1-5]()

## System Component Mapping

The following diagrams map the benchmark's conceptual processes to the underlying python modules and script entrypoints.

### Execution & Runner Architecture
This diagram illustrates how `setup.py` and `bench_matrix.py` drive the respective agent harnesses (`run_tfy`, `run_cma`).

```mermaid
graph TD
    subgraph "Setup & Orchestration"
        Setup["setup.py:setup_cma()"]
        Runner["bench_matrix.py:run_all()"]
    end

    subgraph "Harness Adapters"
        TFY["bench_matrix.py:run_tfy()"]
        CMA["bench_matrix.py (CMA Session)"]
        DA["bench_matrix.py (DeepAgents)"]
    end

    subgraph "TrueForge Server API"
        Sessions["/api/v1/sessions"]
        Turns["/api/v1/sessions/:id/turns"]
    end

    Setup --> CMA
    Runner --> TFY
    Runner --> CMA
    Runner --> DA
    TFY -- "POST /api/v1/sessions" --> Sessions
    TFY -- "GET /api/v1/sessions/:id/turns" --> Turns
```
Sources: [benchmark/bench_matrix.py:42-138](), [benchmark/setup.py:30-60]()

### Grading & Aggregation Pipeline
This diagram shows how raw outputs from `matrix.jsonl` are evaluated by `judge.py` and consolidated by `aggregate.py`.

```mermaid
graph LR
    subgraph "Execution Output"
        Matrix["results/matrix.jsonl"]
        Artifacts["results/<arm>/t<trial>/<task>.md"]
    end

    subgraph "Evaluation Scripts"
        Judge["judge.py:grade()"]
        Aggregator["aggregate.py:main()"]
    end

    subgraph "Final Summary"
        Grades["results/grades.jsonl"]
        Summary["results/summary.csv"]
    end

    Artifacts --> Judge
    Matrix --> Aggregator
    Judge -- "VERDICT: PASS/FAIL" --> Grades
    Grades --> Aggregator
    Aggregator --> Summary
```
Sources: [benchmark/judge.py:35-48](), [benchmark/aggregate.py:57-106]()

## Core Benchmark Modules

*   **`bench_matrix.py`**: The core resumable runner executing the `{arm × task × trial}` matrix with wall-clock timeouts and automated retries [benchmark/bench_matrix.py:1-15](). It includes the `run_tfy()` function for interacting with the TrueForge API [benchmark/bench_matrix.py:42-138]().
*   **`setup.py`**: Initializes the cloud environment, agents, and credential vaults for the `cma` arm [benchmark/setup.py:30-60](). It also provides guidance for TrueForge setup [benchmark/setup.py:68-74]().
*   **`judge.py`**: A blind LLM judge that evaluates answers strictly against `criteria.yaml` without access to reference values or harness identities [benchmark/judge.py:23-48](). It uses the `ANTHROPIC_API_KEY` and `JUDGE_MODEL` environment variables [benchmark/judge.py:21]().
*   **`aggregate.py`**: Normalizes token usage, computes costs via `cell_cost()` based on configured rates, and generates `summary.csv` [benchmark/aggregate.py:41-106]().

Sources: [benchmark/bench_matrix.py:1-15](), [benchmark/bench_matrix.py:42-138](), [benchmark/setup.py:30-60](), [benchmark/setup.py:68-74](), [benchmark/judge.py:21](), [benchmark/judge.py:23-48](), [benchmark/aggregate.py:41-106]()

## Child Pages

*   [Running the Benchmark](#8.1) — Step-by-step configuration guide, TrueForge prerequisites, executing arms, and running the judge pipeline.
*   [Benchmark Architecture & Cost Model](#8.2) — Internal runner implementation, polling strategies for long-running turns, cost normalization math, and Docker packaging.

---

# Page: Running the Benchmark

# Running the Benchmark

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/.env.example](benchmark/.env.example)
- [benchmark/.gitignore](benchmark/.gitignore)
- [benchmark/Dockerfile](benchmark/Dockerfile)
- [benchmark/README.md](benchmark/README.md)
- [benchmark/aggregate.py](benchmark/aggregate.py)
- [benchmark/bench_matrix.py](benchmark/bench_matrix.py)
- [benchmark/judge.py](benchmark/judge.py)
- [benchmark/mcp_config.example.json](benchmark/mcp_config.example.json)
- [benchmark/prompts/system.md](benchmark/prompts/system.md)
- [benchmark/requirements-deepagents.txt](benchmark/requirements-deepagents.txt)
- [benchmark/requirements.txt](benchmark/requirements.txt)
- [benchmark/setup.py](benchmark/setup.py)

</details>





This section provides step-by-step instructions for configuring and executing the TrueForge agent benchmark. The benchmark evaluates agent frameworks on cross-system enterprise tasks, measuring **accuracy, cost, and latency** using a blind LLM judge [benchmark/README.md:1-12]().

## Overview and Execution Pipeline

The benchmark harness compares three distinct arms:
1.  **`tfy`**: TrueForge (TrueFoundry Agent Harness) using the native HTTP API [benchmark/bench_matrix.py:42-101]().
2.  **`cma`**: Claude Managed Agents (Anthropic-hosted) [benchmark/setup.py:30-59]().
3.  **`deepagents`**: LangGraph-based implementation [benchmark/requirements-deepagents.txt:1-5]().

The suite utilizes **DevRev Enterprise-Bench** tasks, which require joining data across three MCP servers: a project management system (`pm`), a CRM (`crm`), and a file server (`file-server`) [benchmark/README.md:16-28]().

### Benchmark Execution Pipeline

**Benchmark Execution Pipeline**
```mermaid
graph TD
    subgraph "Setup Phase"
        A["setup.py"] -->|"Create CMA Agent/Env"| B[("cma_ids.json")]
        A -->|"Verify TFY Prerequisites"| C["TrueForge Server"]
    end

    subgraph "Execution Phase (bench_matrix.py)"
        D["Dataset (DATASET_DIR)"] --> E["Runner Loop"]
        E -->|"Task x Trial"| F{"Harness Adapter"}
        F -->|"run_tfy()"| G["TrueForge API"]
        F -->|"run_cma()"| H["Anthropic API"]
        F -->|"run_deepagents()"| I["LangGraph Loop"]
        G & H & I --> J[("results/matrix.jsonl")]
        G & H & I --> K[("results/<arm>/t<trial>/<task>.md")]
    end

    subgraph "Grading & Analysis"
        K --> L["judge.py (Blind Judge)"]
        L --> M[("results/grades.jsonl")]
        J & M --> N["aggregate.py"]
        N --> O[("results/summary.csv")]
    end
```
Sources: [benchmark/bench_matrix.py:8-15](), [benchmark/README.md:63-79](), [benchmark/setup.py:2-14]()

---

## Environment Configuration

Configuration is managed via environment variables. Copy `benchmark/.env.example` to `.env` before starting [benchmark/.env.example:1-4]().

### Required Variables
| Variable | Description | Source |
| :--- | :--- | :--- |
| `DATASET_DIR` | Path to DevRev Enterprise-Bench L1-L2 tasks. | [benchmark/.env.example:10]() |
| `MCP_CONFIG` | Path to JSON mapping names to MCP server URLs. | [benchmark/.env.example:15-16]() |
| `ANTHROPIC_API_KEY` | Key for the Blind Judge and CMA arm. | [benchmark/.env.example:29]() |
| `TFY_BASE_URL` | HTTP endpoint for the TrueForge server. | [benchmark/.env.example:42]() |
| `MODEL_TFY` | Model string configured in TrueForge (e.g., `anthropic/claude-opus-4-8`). | [benchmark/.env.example:43]() |

Sources: [benchmark/.env.example:1-46]()

---

## TrueForge Prerequisites & Agent Configuration

Before running the `tfy` arm, three components must be configured within the TrueForge platform. Failure to configure these will result in benchmark failures, particularly for data-heavy tasks [benchmark/README.md:81-93]().

1.  **Model Provider**: A provider matching `MODEL_TFY` must be active [benchmark/README.md:86]().
2.  **MCP Connectors**: The servers defined in `mcp_config.json` must be registered as Connectors using the **exact same names** (`pm`, `crm`, `file-server`) [benchmark/README.md:87-88]().
3.  **Sandbox Provider**: A provider (e.g., Daytona) is **mandatory**. The benchmark uses `large_tool_response` to offload oversized query results to the sandbox. Without it, turns will exceed token limits and abort [benchmark/README.md:89-93]().

### TrueForge Agent Configuration
The benchmark adapter `run_tfy` sends an inline agent specification to ensure a controlled environment [benchmark/bench_matrix.py:48-77]():

| Feature | Setting | Purpose |
| :--- | :--- | :--- |
| `iteration_limit` | `500` | Allows deep multi-step tool usage for complex joins. |
| `dynamic_sub_agents` | `Enabled` | Decomposes big sub-tasks to sub-agents with fresh context. |
| `compaction` | `Threshold: 60k` | Summarizes history to stay within context windows. |
| `large_tool_response` | `Enabled` | Offloads data to sandbox files to prevent token breach. |
| `ask_user_questions` | `Disabled` | Ensures fully autonomous execution (no pauses). |

Sources: [benchmark/bench_matrix.py:63-76](), [benchmark/README.md:98-107]()

---

## Step-by-Step Execution Guide

### 1. Setup
Run the setup script to initialize the Claude Managed Agents environment and verify TrueForge connectivity [benchmark/setup.py:62-75]().
```bash
python benchmark/setup.py
```
Sources: [benchmark/setup.py:16]()

### 2. Run the Matrix
Execute the benchmark trials. This process is resumable; if a task times out or the process is interrupted, re-running will skip completed cells [benchmark/bench_matrix.py:6-9]().
```bash
python benchmark/bench_matrix.py run-all
```
The adapter `run_tfy` handles long-running turns by polling the `/api/v1/sessions/{sid}/turns/{tid}` endpoint if the SSE stream disconnects before the `turn.done` event [benchmark/bench_matrix.py:134-142]().

Sources: [benchmark/bench_matrix.py:6-15]()

### 3. Grading
Grade the captured answers using the blind LLM judge. The judge only sees the `criteria.yaml` and the agent's response, ensuring no bias toward specific frameworks [benchmark/judge.py:4-8]().
```bash
python benchmark/judge.py
```
Sources: [benchmark/judge.py:25-30]()

### 4. Aggregation
Generate the final report [benchmark/aggregate.py:8-11]().
```bash
python benchmark/aggregate.py
```
This script calculates the cost based on token usage. Note that `tfy` and `deepagents` treat `input` tokens as a total including cache, whereas `cma` treats them as separate [benchmark/aggregate.py:24-26]().

Sources: [benchmark/aggregate.py:8-17]()

---

## Code-to-System Mapping & Results Interpretation

The results are stored in the `results/` directory:
*   `matrix.jsonl`: Raw metrics (tokens, latency, tool calls) per cell [benchmark/aggregate.py:58-59]().
*   `grades.jsonl`: PASS/FAIL verdicts from the judge [benchmark/judge.py:71]().
*   `summary.csv`: Aggregated accuracy and cost per arm [benchmark/aggregate.py:89-95]().

### TrueForge Benchmark Integration Map

**TrueForge Benchmark Integration Map**
```mermaid
graph LR
    subgraph "BenchmarkHarnessPython"
        A["run_tfy"]
        B["_post_api_v1_sessions"]
        C["_post_api_v1_turns"]
        D["_get_api_v1_turns_tid"]
    end

    subgraph "TrueForgeServerHonoTypeScript"
        E["SessionRoutes"]
        F["TurnRoutes"]
        G["AgentThreadOrchestrator"]
    end

    subgraph "CoreComponents"
        H["SandboxProviderDaytona"]
        I["MCPConnectorRegistry"]
    end

    A --> B --> E
    A --> C --> F
    F --> G
    G -->|"large_tool_response"| H
    G -->|"tool_call"| I
```
Sources: [benchmark/bench_matrix.py:96-141](), [benchmark/README.md:81-93]()

---

# Page: Benchmark Architecture & Cost Model

# Benchmark Architecture & Cost Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark/.env.example](benchmark/.env.example)
- [benchmark/.gitignore](benchmark/.gitignore)
- [benchmark/Dockerfile](benchmark/Dockerfile)
- [benchmark/README.md](benchmark/README.md)
- [benchmark/aggregate.py](benchmark/aggregate.py)
- [benchmark/bench_matrix.py](benchmark/bench_matrix.py)
- [benchmark/judge.py](benchmark/judge.py)
- [benchmark/mcp_config.example.json](benchmark/mcp_config.example.json)
- [benchmark/prompts/system.md](benchmark/prompts/system.md)
- [benchmark/setup.py](benchmark/setup.py)

</details>



The TrueForge benchmark harness is a robust, resumable evaluation suite designed to measure agent frameworks—specifically **TrueForge (tfy)**, **Claude Managed Agents (cma)**, and **deepagents**—across complex, multi-system data tasks. It focuses on objective metrics: accuracy (via blind LLM grading), normalized token cost, and wall-clock latency [benchmark/README.md:1-12]().

## Execution Pipeline & Runner

The benchmark is orchestrated by `bench_matrix.py`, which executes a cross-product of `{harness × task × trial}` [benchmark/bench_matrix.py:2-15](). Each individual cell in this matrix is executed as an isolated subprocess to ensure that crashes, memory leaks, or hangs in one arm do not corrupt the results of another [benchmark/bench_matrix.py:13-15]().

### Resumable Runner Logic
The runner is designed for long-running evaluations (some tasks take >20 minutes). It maintains state in `results/matrix.jsonl` and `results/<arm>/t<trial>/<task>.md`. If interrupted, rerunning `bench_matrix.py run-all` will skip already completed cells by checking for existing output files [benchmark/bench_matrix.py:6-9]().

### Timeout and Retry Policy
To handle the stochastic nature of LLMs and network flakes, the harness implements a two-tier failure recovery:
1. **Wall-clock Timeout**: Each task has a hard limit (`TASK_TIMEOUT`, default 1500s) enforced at the subprocess level [benchmark/bench_matrix.py:25]().
2. **Retries**: If a task times out, crashes, or returns an empty answer, the runner will retry up to `MAX_ATTEMPTS` (default 3) before marking the cell as failed [benchmark/bench_matrix.py:13-15]().

### Data Flow: Runner to Agent
The diagram below illustrates how `bench_matrix.py` interacts with the TrueForge API to execute a benchmark task, bridging natural language configuration to code entities.

**TrueForge Benchmark Data Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["TaskPrompt"]
        NL2["SystemPrompt"]
    end

    subgraph "RunnerSpacePython"
        A["bench_matrix.py"] -- "1. POST /api/v1/sessions" --> B["run_tfy()"]
        B -- "2. POST /api/v1/sessions/{id}/turns" --> C["SSESecretHandler"]
        C -- "3. Poll if stream breaks" --> D["TerminalStateCheck"]
    end

    subgraph "CodeEntitySpaceTrueForgeServer"
        E["AgentThreadOrchestrator"] -- "Executes" --> F["AgentThread"]
        F -- "Tool Call" --> G["MCPConnector"]
        F -- "Context Breach?" --> H["compaction / large_tool_response"]
    end

    NL1 --> B
    NL2 --> B
    B -- "Inline Spec" --> E
    C -- "Events" --> B
    D -- "GET /turns/{id}" --> E
```
Sources: [benchmark/bench_matrix.py:42-130](), [benchmark/README.md:108-113]()

---

## TrueForge Adapter Implementation

The `tfy` arm uses a native adapter implemented in `bench_matrix.py` that communicates directly with the TrueForge `/api/v1` HTTP API [benchmark/bench_matrix.py:42](). Unlike other arms that might require pre-configured cloud agents, the `tfy` arm sends a full **Inline Agent Spec** for every session [benchmark/bench_matrix.py:48-74]().

### Key Configuration Parameters
The adapter enforces validated settings to ensure performance on data-heavy tasks [benchmark/bench_matrix.py:63-76]():
* `iteration_limit`: Set to `500` to allow sufficient tool-use steps for complex cross-system joins [benchmark/README.md:100]().
* `dynamic_sub_agents`: Enabled to allow task decomposition into sub-agents with fresh context [benchmark/bench_matrix.py:66]().
* `context_management`: Enables both `compaction` (trigger threshold at `60,000` input tokens) and `large_tool_response` offloading [benchmark/bench_matrix.py:68-74]().

### The Polling Fallback
On data-heavy tasks, Server-Sent Event (SSE) connections may drop due to network timeouts while the TrueForge server continues processing the turn. The `run_tfy()` function handles this by checking if the turn reached a terminal state; if the stream ends prematurely, it enters a polling loop using `GET /api/v1/sessions/{sid}/turns` until the status is terminal [benchmark/bench_matrix.py:129-141]().

Sources: [benchmark/bench_matrix.py:42-141](), [benchmark/README.md:81-113]()

---

## Blind LLM Judge Design

Grading is performed by `judge.py` using a **Blind Judge** pattern [benchmark/judge.py:2-7](). The judge model (typically `claude-opus-4-8`) is provided with the task's required criteria but **no reference answer** and **no metadata** about which framework produced the response [benchmark/judge.py:2-7]().

### Grading Rubric
The judge follows a strict binary rubric implemented via `grade()` [benchmark/judge.py:35-47]():
* **System Prompt**: Instructs the judge to be strict and award no partial credit [benchmark/judge.py:25-30]().
* **Requirement**: ALL criteria in the task's `criteria.yaml` must be satisfied for a `PASS` [benchmark/judge.py:26-29]().
* **Output**: The judge must end its reasoning with exactly `VERDICT: PASS` or `VERDICT: FAIL` [benchmark/judge.py:28-29]().

### Code Entity Mapping
The diagram below maps the judge's logical flow to the implementation in `judge.py`.

**Blind Judge Implementation**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        CR["criteria.yaml"]
        ANS["task.md (Answer)"]
        VER["PASS / FAIL Verdict"]
    end

    subgraph "CodeEntitySpacejudgepy"
        F1["criteria_for()"]
        F2["grade()"]
        M["main()"]
        L["GRADES (grades.jsonl)"]
    end

    CR --> F1
    ANS --> M
    F1 --> F2
    M --> F2
    F2 -- "anthropic.messages.create" --> VER
    VER --> L
```
Sources: [benchmark/judge.py:14-74](), [benchmark/README.md:74-77]()

---

## Cost Normalization Model

Token accounting varies significantly between providers (e.g., how they report cached tokens). `aggregate.py` normalizes these into a single USD cost metric [benchmark/aggregate.py:13-16]().

### Token Accounting Logic
The model uses the `INPUT_IS_TOTAL` dictionary mapping to differentiate between framework accounting behaviors [benchmark/aggregate.py:24-26]():
* **True (`tfy`, `deepagents`)**: `input` tokens reported by the API include cached tokens. The uncached count is calculated as `input - cache_read - cache_write` [benchmark/aggregate.py:24-27]().
* **False (`cma`)**: `input` tokens reported already exclude cached tokens; cache counts are separate [benchmark/aggregate.py:25-27]().

### Cost Calculation Formula
The cost is calculated per cell using per-arm rates defined in `$/1M tokens` via `cell_cost()` [benchmark/aggregate.py:41-47]():

| Rate Key | Default Value (Opus 4.8) | Description |
| :--- | :--- | :--- |
| `in` | `$5.00` | Cost per 1M uncached input tokens [benchmark/aggregate.py:28]() |
| `out` | `$25.00` | Cost per 1M output tokens [benchmark/aggregate.py:28]() |
| `cache_read` | `$0.50` | Cost per 1M tokens read from cache [benchmark/aggregate.py:28]() |
| `cache_write` | `$6.25` | Cost per 1M tokens written to cache [benchmark/aggregate.py:28]() |

**Formula:**
$$\text{Cost} = \frac{(\text{UncachedIn} \times R_{\text{in}}) + (\text{Out} \times R_{\text{out}}) + (\text{CacheRead} \times R_{\text{cache\_read}}) + (\text{CacheWrite} \times R_{\text{cache\_write}})}{1,000,000}$$ [benchmark/aggregate.py:41-47]()

Sources: [benchmark/aggregate.py:24-47](), [benchmark/.env.example:59-63]()

---

## Docker Packaging

The benchmark is packaged in a `python:3.11-slim` container to ensure environment parity [benchmark/Dockerfile:4]().

### Image Structure
* **Requirements**: Installs dependencies from `requirements.txt`. The `deepagents` arm is excluded from the default Docker build due to conflicting dependency graphs and should be run in a separate virtual environment [benchmark/Dockerfile:1-8]().
* **Entrypoint**: The container executes the complete evaluation pipeline sequentially [benchmark/Dockerfile:13]():
  ```dockerfile
  CMD ["bash", "-lc", "python setup.py && python bench_matrix.py run-all && python judge.py && python aggregate.py"]
  ```

Sources: [benchmark/Dockerfile:1-13](), [benchmark/setup.py:1-20]()

---

# Page: Contributing & Development Standards

# Contributing & Development Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/generate-sdk.yaml](.github/workflows/generate-sdk.yaml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docker-compose.dev.yml](docker-compose.dev.yml)
- [docker-compose.yml](docker-compose.yml)
- [packages/frontend/README.md](packages/frontend/README.md)
- [packages/frontend/src/publicPath.ts](packages/frontend/src/publicPath.ts)
- [packages/frontend/tests/publicPath.test.ts](packages/frontend/tests/publicPath.test.ts)
- [packages/frontend/vite.config.ts](packages/frontend/vite.config.ts)
- [packages/trueforge-ui/test/plugins/trueforge-agent-server-adapter/agentMetricsServer.test.ts](packages/trueforge-ui/test/plugins/trueforge-agent-server-adapter/agentMetricsServer.test.ts)
- [packages/trueforge/.cursor/BUGBOT.md](packages/trueforge/.cursor/BUGBOT.md)
- [packages/trueforge/AGENTS.md](packages/trueforge/AGENTS.md)
- [packages/trueforge/src/apis/sessionMetrics.ts](packages/trueforge/src/apis/sessionMetrics.ts)
- [packages/trueforge/src/routes/sessionMetricsRoutes.ts](packages/trueforge/src/routes/sessionMetricsRoutes.ts)
- [scripts/generate-sdk.sh](scripts/generate-sdk.sh)

</details>



This page outlines the engineering principles, coding standards, and synchronization rules required for contributing to the TrueForge monorepo. TrueForge is a high-integrity agent harness where consistency between the core execution loop, the HTTP server, and the generated SDKs is strictly enforced through automated checks, strict TypeScript patterns, and rigorous workspace validation rules [CONTRIBUTING.md:1-4](), [AGENTS.md:1-22]().

## Core Coding & TypeScript Standards

TrueForge enforces strict architectural rules codified in `AGENTS.md` and repository review rules to ensure that the agent runtime remains predictable and maintainable. Codebases rely heavily on sound TypeScript types, Zod validation, and robust error handling [AGENTS.md:7-12]().

*   **No Type Assertions:** The use of `as T`, `as unknown`, non-null assertions (`!`), or `as never` to bypass type errors is strictly prohibited [AGENTS.md:7-7]().
*   **Zod-First Types:** All runtime types must be derived using named `z.infer<typeof Schema>` aliases. Hand-written interfaces or duplicate schemas are not allowed [AGENTS.md:11-11]().
*   **Discriminated Unions:** `z.discriminatedUnion` must be used whenever every member carries a shared literal discriminator field [AGENTS.md:19-19]().
*   **Options Objects:** Functions with more than one parameter of the same type must take a single options object instead of positional parameters [AGENTS.md:18-18]().
*   **Error Preservation:** When catching an error and throwing another, the new error must preserve the original failure via `{ cause: caught }` [AGENTS.md:8-8]().
*   **Wire Format & Environment:** All HTTP parameters, JSON request/response fields, and database identifiers must use `snake_case` [AGENTS.md:20-20](). Server code must read environment variables via `packages/trueforge/src/config.ts` rather than `process.env` directly [AGENTS.md:21-21]().

For detailed implementation patterns, options-object requirements, and schema design, see **[TypeScript & Schema Conventions](#9.1)**.

**Development Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        API["API Definition"]
        ENV["Environment Config"]
        LOG["Error Logging"]
        UI_STYLES["UI Styling"]
    end

    subgraph "Code Entity Space"
        API --> ZOD["z.infer<typeof Schema>"]
        API --> OPENAPI[".github/fern/openapi/openapi.json"]
        ENV --> CONFIG["packages/trueforge/src/config.ts"]
        ENV --> DOTENV["packages/trueforge/.env.example"]
        LOG --> CAUSE["{ cause: caught }"]
        UI_STYLES --> REM["rem units"]
        UI_STYLES --> TAILWIND["Tailwind utilities"]
    end

    ZOD -- "derives types from" --> SCHEMA_DEFS["Zod Schemas"]
    OPENAPI -- "generates" --> SDK["packages/trueforge-sdk"]
    CONFIG -- "reads from" --> PROCESS_ENV["process.env"]
    CAUSE -- "used in" --> ERROR_HANDLING["Error constructors"]
    REM -- "used for" --> CSS_LENGTHS["CSS lengths"]
    TAILWIND -- "used for" --> STYLING_SYSTEM["Styling system"]
```
Sources: [AGENTS.md:6-22](), [CONTRIBUTING.md:64-73](), [.github/workflows/generate-sdk.yaml:11-24](), [AGENTS.md:22-22]()

Sources: [AGENTS.md:7-21](), [packages/trueforge/.cursor/BUGBOT.md:1-66]()

## Workspace Synchronization & Pipelines

TrueForge is a `pnpm` workspace (`packages/trueforge`, `packages/trueforge-core`, `packages/trueforge-ui`, `packages/trueforge-sdk`, `packages/frontend`) where changes in shared packages or route definitions necessitate automatic synchronization across OpenAPI specs, SDKs, and environment configurations [CONTRIBUTING.md:64-73](), [AGENTS.md:2-16]().

*   **OpenAPI & SDK Generation:** OpenAPI specs under `.github/fern/openapi/openapi.json` and `docs/openapi.json` are autogenerated in CI via scripts like `openapi:write` and must not be edited manually [AGENTS.md:15-15](). Similarly, SDK code under `packages/trueforge-sdk` is autogenerated via Fern and must remain unedited by hand [AGENTS.md:16-16](), [scripts/generate-sdk.sh:1-29]().
*   **Infrastructure Settings:** Shared Postgres and Redis settings across `docker-compose.yml` and `docker-compose.dev.yml` (image versions, health checks, environment files) must stay synchronized [AGENTS.md:5-5]().
*   **Changesets:** Any modifications to published package code or the bundled frontend app require a new `.changeset/*.md` file generated via `pnpm changeset` [AGENTS.md:4-4]().

**Infrastructure & Pipeline Mapping**
```mermaid
graph LR
    subgraph "Source Changes"
        ROUTES["packages/trueforge/src/routes/*.ts"]
        CORE["packages/trueforge-core/src/**"]
        FERN_CONFIG[".github/fern/generators.yml"]
    end

    subgraph "Generation Pipelines"
        OPENAPI_WRITE["pnpm openapi:write"]
        SDK_GENERATE["pnpm sdk:generate"]
    end

    subgraph "Synchronized Outputs"
        SPEC[".github/fern/openapi/openapi.json"]
        DOCSPEC["docs/openapi.json"]
        SDK_PACKAGE["packages/trueforge-sdk"]
        PNPM_LOCK["pnpm-lock.yaml"]
        CHANGESET[".changeset/*.md"]
    end

    ROUTES -- "defines API" --> OPENAPI_WRITE
    CORE -- "defines types" --> OPENAPI_WRITE
    OPENAPI_WRITE --> SPEC
    OPENAPI_WRITE --> DOCSPEC
    SPEC -- "input to" --> SDK_GENERATE
    FERN_CONFIG -- "configures" --> SDK_GENERATE
    SDK_GENERATE --> SDK_PACKAGE
    SDK_GENERATE --> PNPM_LOCK
    SDK_GENERATE --> CHANGESET
```
Sources: [AGENTS.md:2-16](), [.github/workflows/generate-sdk.yaml:8-97](), [scripts/generate-sdk.sh:20-29](), [.github/workflows/generate-sdk.yaml:100-115](), [.github/workflows/generate-sdk.yaml:155-157]()

Sources: [CONTRIBUTING.md:64-73](), [AGENTS.md:2-16](), [.github/workflows/generate-sdk.yaml:1-160]()

## Pull Request Lifecycle & Local Workflow

Contributions follow a structured lifecycle from issue discussion to pull request review, testing, and merging [CONTRIBUTING.md:9-15]().

*   **PR Approvals:** Pull requests for non-trivial changes or new features require prior maintainer approval on an associated issue [CONTRIBUTING.md:9-11]().
*   **PR Checklist & Testing:** PRs must include passing local checks (`pnpm build`, `pnpm test`, `pnpm typecheck`, `pnpm lint:ci`, `pnpm format:check`) and mirror test layouts under package-top-level directories [.github/PULL_REQUEST_TEMPLATE.md:15-21](), [AGENTS.md:17-17]().
*   **Development Topologies:** Local execution supports zero-infra Standalone SQLite mode (`pnpm standalone:dev`) and multi-replica Postgres + Redis mode (`pnpm dev:infra` and `pnpm dev`) [CONTRIBUTING.md:85-107]().

For a step-by-step setup guide, script reference, and lint/prettier configuration, see **[Local Development Workflow](#9.2)**.

Sources: [CONTRIBUTING.md:9-107](), [.github/PULL_REQUEST_TEMPLATE.md:1-21](), [AGENTS.md:17-17]()

## Security Policy

Security vulnerabilities must never be reported via public GitHub issues. All security disclosures and vulnerability reports should be directed through private communication channels or GitHub's private vulnerability reporting mechanism [CONTRIBUTING.md:17-17]().

Sources: [CONTRIBUTING.md:17-17]()

***

### Child Pages
*   **[TypeScript & Schema Conventions](#9.1)** — Detailed guide on Zod patterns, discriminated unions, cause-preserving errors, options-object parameters, and snake_case wire shapes.
*   **[Local Development Workflow](#9.2)** — Environment setup, `pnpm` script reference, dev modes, and Docker infrastructure configurations.

---

# Page: TypeScript & Schema Conventions

# TypeScript & Schema Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/generate-sdk.yaml](.github/workflows/generate-sdk.yaml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docker-compose.dev.yml](docker-compose.dev.yml)
- [docker-compose.yml](docker-compose.yml)
- [eslint.config.mjs](eslint.config.mjs)
- [packages/trueforge-ui/README.md](packages/trueforge-ui/README.md)
- [packages/trueforge-ui/src/index.ts](packages/trueforge-ui/src/index.ts)
- [packages/trueforge-ui/src/theme/defaultSlots.ts](packages/trueforge-ui/src/theme/defaultSlots.ts)
- [packages/trueforge-ui/test/publicUiExports.test.ts](packages/trueforge-ui/test/publicUiExports.test.ts)
- [scripts/generate-sdk.sh](scripts/generate-sdk.sh)

</details>



This page documents the mandatory coding patterns and architectural constraints for TypeScript development in the TrueForge monorepo. These conventions ensure type safety, runtime reliability, and a consistent wire format across the core runtime, server, and generated SDKs.

## Purpose & Scope

The TrueForge codebase enforces strict TypeScript and schema conventions to maintain a sound architecture across all packages (`@truefoundry/trueforge-core`, `@truefoundry/trueforge`, `@truefoundry/trueforge-ui`, and `@truefoundry/trueforge-sdk`) [CONTRIBUTING.md:66-73](). This page serves as the reference guide for contributors implementing new features, schemas, or API routes.

Sources: [CONTRIBUTING.md:66-73]()

---

## Core Principles & Type Safety

The TrueForge codebase follows a strict "Sound Types" philosophy. TypeScript is treated not just as a linting tool, but as a verifiable contract of system behavior.

### 1. No Type Assertions
TypeScript code must not use assertion escapes to silence type errors. Implementations must use sound contracts, type guards, or corrected type definitions [AGENTS.md:7-7]().

| Prohibited Pattern | Required Alternative |
| :--- | :--- |
| `as T` or `as unknown as T` | Type guards (`isType`), Zod validation, or fixing the source type. |
| Non-null assertion `!` | Explicit null checks or `Error` throwing. |
| `as never` | Exhaustive `switch` checks or proper union handling. |

### 2. Canonical Type Ownership
Every type, schema, helper, and contract must have exactly one canonical owner. Code must not introduce duplicate definitions or forwarding shims that obscure ownership [AGENTS.md:9-9]().

*   **UI/Server Bridge**: Types for the `AgentUIServer` (e.g., `AgentChatServer`, `AgentBuilderServer`, session/turn DTOs) are defined only in `@truefoundry/assistant-ui-runtime`. The `@truefoundry/trueforge-ui` package re-exports these as pass-through aliases and is prohibited from adding parallel definitions [AGENTS.md:10-10]().
*   **SDK Generation**: Code under `packages/trueforge-sdk` is autogenerated via Fern and must never be edited manually [AGENTS.md:16-16]().

### 3. Zod Schema Derivation
Runtime types backed by Zod schemas must be derived with named `z.infer<typeof Schema>` aliases. Code must not duplicate those schemas as hand-written interfaces or indirect utility-type chains [AGENTS.md:11-11](). For instance, shared resource names are derived directly from `NameSchema` in `packages/trueforge/src/schemas/common.ts` [packages/trueforge/src/schemas/common.ts:10-21]().

Sources: [AGENTS.md:7-11](), [AGENTS.md:16-16](), [packages/trueforge/src/schemas/common.ts:10-21]()

---

## Data Flow & Schema Mapping

TrueForge uses a "Schema-First" approach where Zod definitions in `trueforge-core` and `trueforge` drive the OpenAPI specification, which in turn generates the TypeScript SDK.

### From Zod to SDK
The following diagram illustrates how a schema definition flows through system entities from natural language requirements to generated client types.

**Schema Transformation Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        req["Requirement: Define Resource Name Schema"]
    end

    subgraph "Code Entity Space (trueforge)"
        Zod["NameSchema (Zod)"]
        Infer["type ResourceName = z.infer<typeof NameSchema>"]
    end

    subgraph "Code Entity Space (API Server)"
        Route["Hono API Route"]
        Spec["openapi:write script"]
    end

    subgraph "Code Entity Space (trueforge-sdk)"
        Fern["Fern Generator"]
        SDKType["ResourceName (TS Interface/Type)"]
    end

    req --> Zod
    Zod --> Infer
    Infer --> Route
    Route --> Spec
    Spec --> Fern
    Fern --> SDKType
```
Sources: [packages/trueforge/src/schemas/common.ts:10-21](), [AGENTS.md:11-11]()

---

## Wire Format & Naming Conventions

To maintain compatibility with various database engines and external API consumers, TrueForge enforces strict naming and structural conventions.

*   **Snake Case**: All HTTP/OpenAPI wire shapes (path params, query params, request/response JSON fields) and database identifiers (table/column names, persisted JSONB document keys) MUST use `snake_case` [AGENTS.md:20-20]().
*   **Options Objects**: Functions with more than one parameter of the same type must take a single options object (e.g., `f({ a, b }: { a: string; b: string })`) rather than multiple positional parameters of that repeated type [AGENTS.md:18-18]().
*   **Discriminated Unions**: Zod unions must use `z.discriminatedUnion` whenever every member carries a shared literal discriminator field; `z.union` is only permitted when no such common discriminator exists [AGENTS.md:19-19]().

Sources: [AGENTS.md:18-20]()

---

## Error Handling & Configuration Access

### Cause-Preserving Errors
When catching an error and throwing another, the new error must set `{ cause: caught }` so the original failure is preserved for logs and debugging [AGENTS.md:8-8]().

```typescript
try {
  // ... operation
} catch (caught) {
  throw new Error("Failed to process turn", { cause: caught });
}
```

### Configuration Access
Server code must not read environment variables via `process.env` directly; all environment variable reads must go through `packages/trueforge/src/config.ts`, unless there is a documented special requirement [AGENTS.md:21-21]().

Sources: [AGENTS.md:8-8](), [AGENTS.md:21-21]()

---

## SDK Generation & Automation Pipeline

The SDK is the bridge between the Server and the UI. It is kept in sync via a Fern-based generation pipeline.

**SDK Sync Process**
```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Core as trueforge-core
    participant Srv as trueforge
    participant Fern as Fern CLI
    participant SDK as trueforge-sdk

    Dev->>Core: Update Zod Schema
    Dev->>Srv: Update API Route / openapi:write
    Srv->>Fern: Provide openapi.json
    Dev->>Fern: Run pnpm sdk:generate
    Fern->>SDK: Generate TS Client
    Note over SDK: packages/trueforge-sdk is autogenerated
```

### Automation Rules & Scripts
1.  **CI Enforcement**: The `generate-sdk.yaml` workflow automatically detects changes to schemas or routes and regenerates the OpenAPI document and SDK [.github/workflows/generate-sdk.yaml:8-25]().
2.  **Changesets**: Bot-authored SDK diffs automatically receive a changeset via `pnpm changeset:sdk-regen` [.github/workflows/generate-sdk.yaml:155-157]().
3.  **Local Generation**: The `scripts/generate-sdk.sh` script runs `fern check` and `fern generate` to keep local environments in sync with server definitions [scripts/generate-sdk.sh:22-29]().

Sources: [scripts/generate-sdk.sh:1-29](), [.github/workflows/generate-sdk.yaml:1-161](), [AGENTS.md:4-4]()

---

# Page: Local Development Workflow

# Local Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/generate-sdk.yaml](.github/workflows/generate-sdk.yaml)
- [.prettierignore](.prettierignore)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docker-compose.dev.yml](docker-compose.dev.yml)
- [docker-compose.yml](docker-compose.yml)
- [packages/trueforge-core/src/core/sandbox/sandboxImage.json](packages/trueforge-core/src/core/sandbox/sandboxImage.json)
- [packages/trueforge-core/src/core/sandbox/sandboxImage.ts](packages/trueforge-core/src/core/sandbox/sandboxImage.ts)
- [packages/trueforge-core/tsup.config.ts](packages/trueforge-core/tsup.config.ts)
- [packages/trueforge/src/controller/Controller.ts](packages/trueforge/src/controller/Controller.ts)
- [packages/trueforge/src/db/postgres/migrations/20260831_000001_session_external_id.ts](packages/trueforge/src/db/postgres/migrations/20260831_000001_session_external_id.ts)
- [packages/trueforge/src/db/sqlite/migrations/20260831_000001_session_external_id.ts](packages/trueforge/src/db/sqlite/migrations/20260831_000001_session_external_id.ts)
- [packages/trueforge/tsup.config.ts](packages/trueforge/tsup.config.ts)
- [scripts/changeset-sandbox-image.sh](scripts/changeset-sandbox-image.sh)
- [scripts/generate-sdk.sh](scripts/generate-sdk.sh)

</details>



The purpose and scope of this page cover the local development workflow for TrueForge. This includes workspace `pnpm` scripts for execution modes, infrastructure orchestration via `docker-compose.dev.yml`, the containerized smoke-test stack, environment configuration, code quality enforcement through ESLint and Prettier, and pre-commit hooks.

## Development Topologies

The TrueForge local environment supports two primary execution topologies managed via the `STANDALONE` environment variable in `package.json` [package.json:18-21, 35-38]() and `packages/trueforge/package.json` [packages/trueforge/package.json:40-42]():

| Topology | Storage Backend | Peering / Scaling | Command | Primary Use Case |
| :--- | :--- | :--- | :--- | :--- |
| **Standalone** | SQLite (`better-sqlite3`) | None (Single process) | `pnpm standalone:dev` | Day-to-day feature work and local debugging. |
| **Multi-Replica** | PostgreSQL (`pg`) | Redis (Pub/Sub & Registry) | `pnpm dev` | Testing cross-replica turn cancellation, SSE handoff, and OIDC auth. |

### Standalone Mode (SQLite)
In standalone mode (`STANDALONE=true`), the Hono server boots utilizing `better-sqlite3` for session persistence [packages/trueforge/src/main.ts](). No external container infrastructure is mandatory for basic API and UI development.

### Multi-Replica Mode (Postgres + Redis)
In distributed mode (`STANDALONE=false`), developers must provision local infrastructure via Docker Compose before booting the server application [package.json:18]().

**Local Development Topology & Process Routing**
```mermaid
graph TD
    subgraph "BrowserClient"
        UI["ReactFrontend packages/frontend"]
    end

    subgraph "ViteProxyProcess"
        Vite["ViteDevServer packages/frontend/vite.config.ts"]
    end

    subgraph "HonoServerProcess"
        API["HonoApp packages/trueforge/src/main.ts"]
        Core["AgentRuntime packages/trueforge-core"]
    end

    subgraph "InfrastructureContainers"
        PG["PostgreSQLContainer docker-compose.dev.yml"]
        RD["RedisContainer docker-compose.dev.yml"]
    end

    UI -->|"GET /"| Vite
    UI -->|"/api/*"| Vite
    Vite -->|"Proxy Request"| API
    API --> Core
    API -.->|"SQL Queries"| PG
    API -.->|"Pub/Sub & Registry"| RD
```
Sources: [package.json:18-21](), [packages/trueforge/package.json:40-42]()

---

## Key Development Scripts

Workspace-level operations are defined in the repository root `package.json` [package.json:8-54]() and delegated to individual package scripts [packages/trueforge/package.json:30-61]():

*   **`pnpm dev`**: Boots the full multi-replica stack in development mode with hot-reloading (`STANDALONE=false`) [package.json:21]().
*   **`pnpm standalone:dev`**: Boots the server and UI in standalone SQLite mode (`STANDALONE=true`) [package.json:36]().
*   **`pnpm dev:infra`**: Launches local infrastructure (PostgreSQL and Redis) via `docker-compose.dev.yml` [package.json:18]().
*   **`pnpm build`**: Executes a topological monorepo build across `trueforge-core`, `trueforge-sdk`, `trueforge-ui`, `frontend`, and the main server package [package.json:9]().
*   **`pnpm smoke`**: Brings up the Docker smoke-test stack (`docker-compose.yml`) and verifies the health endpoint `/healthz` and UI shell response [package.json:34]().
*   **`pnpm sdk:generate`**: Invokes the OpenAPI generation and Fern SDK compilation pipeline [package.json:31]().

Sources: [package.json:8-54](), [packages/trueforge/package.json:30-61]()

---

## Infrastructure and Environment Setup

### Environment Configuration
Developers must configure local environment variables by supplying a `.env` file within the server package. 

The server validates all loaded environment variables upon startup via configuration utilities, ensuring required parameters are present before accepting traffic.

### Containerization & Smoke Testing
The repository supplies multi-stage Docker builds:
*   `Dockerfile.dev`: Performs a source-based multi-stage build optimized for local development and containerized runners like Railway [.railway/railway.ts:40-42](), caching `pnpm fetch` layers without relying on mutable BuildKit cache mounts [Dockerfile.dev:1-114]().
*   `Dockerfile`: Consumes published npm packages for production deployments [Dockerfile:1-33]().

The smoke test command (`pnpm smoke`) automates container spin-up, health check validation against port `8791`, and UI root element verification [package.json:34]().

**Workspace Script Execution & Code Entities**
```mermaid
graph LR
    subgraph "RootScripts"
        ScriptDev["pnpm dev package.json"]
        ScriptStandalone["pnpm standalone:dev package.json"]
        ScriptSmoke["pnpm smoke package.json"]
    end

    subgraph "CodeEntities"
        MainServer["MainEntry packages/trueforge/src/main.ts"]
        DockerDev["ContainerConfig Dockerfile.dev"]
        SmokeCheck["HealthCheck script"]
    end

    ScriptDev -->|"Spawns"| MainServer
    ScriptStandalone -->|"Spawns"| MainServer
    ScriptSmoke -->|"Builds & Runs"| DockerDev
    ScriptSmoke -->|"Validates"| SmokeCheck
```
Sources: [package.json:18-38](), [Dockerfile.dev:1-114](), [packages/trueforge/package.json:40-42]()

---

## Code Quality, Linting, & Formatting

TrueForge enforces rigorous static analysis and style rules across the monorepo workspace.

### ESLint & TypeScript Standards
Linting is controlled via an ESLint flat configuration file (`eslint.config.mjs`) supporting strict type-checked rulesets for TypeScript and React (`packages/frontend`) [eslint.config.mjs:1-132](). 

Key code standards enforced in the codebase include:
*   **Strict Type-Checking**: Disallows raw type assertions where sound contracts or guards can be used [AGENTS.md:7]().
*   **Error Handling**: Requires caught errors to preserve their trace via `{ cause: caught }` [AGENTS.md:8]().
*   **Schema Derivation**: Runtime types must derive directly from Zod schemas using `z.infer` [AGENTS.md:11]().
*   **Naming Conventions**: HTTP wire shapes and database entities mandate `snake_case` [AGENTS.md:20]().

### Prettier & Git Hooks
Formatting is managed by Prettier with support for organized imports [package.json:22-24, 70-72](). Pre-commit hooks are wired using **Husky** and **lint-staged** to automatically format staged files [package.json:30, 70-72](). The `.prettierignore` file specifies paths that should not be formatted, including generated SDK code and OpenAPI specifications [.prettierignore:1-16]().

*   `pnpm lint`: Runs ESLint across workspace packages with auto-fix enabled [package.json:26]().
*   `pnpm format`: Formats all matching files via Prettier [package.json:24]().
*   `pnpm typecheck`: Executes type-checking across all package tsconfigs [package.json:53]().

Sources: [package.json:22-54, 70-72](), [eslint.config.mjs:1-132](), [AGENTS.md:7-8, 11, 20](), [.prettierignore:1-16]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/fern/openapi/openapi.json](.github/fern/openapi/openapi.json)
- [README.md](README.md)
- [docs/authentication/overview.mdx](docs/authentication/overview.mdx)
- [docs/chat-ui.mdx](docs/chat-ui.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/introduction.mdx](docs/introduction.mdx)
- [docs/key-features/code-mode.mdx](docs/key-features/code-mode.mdx)
- [docs/openapi.json](docs/openapi.json)
- [docs/quickstart.mdx](docs/quickstart.mdx)
- [packages/trueforge-sdk/reference.md](packages/trueforge-sdk/reference.md)
- [packages/trueforge-ui/README.md](packages/trueforge-ui/README.md)
- [packages/trueforge-ui/src/index.ts](packages/trueforge-ui/src/index.ts)
- [packages/trueforge-ui/src/theme/defaultSlots.ts](packages/trueforge-ui/src/theme/defaultSlots.ts)
- [packages/trueforge-ui/test/publicUiExports.test.ts](packages/trueforge-ui/test/publicUiExports.test.ts)
- [packages/trueforge/scripts/write-openapi.ts](packages/trueforge/scripts/write-openapi.ts)
- [packages/trueforge/src/apis/agentImport.ts](packages/trueforge/src/apis/agentImport.ts)
- [packages/trueforge/src/app.ts](packages/trueforge/src/app.ts)
- [packages/trueforge/src/auth/middleware.ts](packages/trueforge/src/auth/middleware.ts)
- [packages/trueforge/src/db/postgres/session-store/PostgresSessionStore.ts](packages/trueforge/src/db/postgres/session-store/PostgresSessionStore.ts)
- [packages/trueforge/src/db/postgres/sqlExpressions.ts](packages/trueforge/src/db/postgres/sqlExpressions.ts)
- [packages/trueforge/src/main.ts](packages/trueforge/src/main.ts)
- [packages/trueforge/src/truefoundry/TrueFoundryAgentStore.ts](packages/trueforge/src/truefoundry/TrueFoundryAgentStore.ts)
- [packages/trueforge/src/truefoundry/TrueFoundryServiceFoundryServerClient.ts](packages/trueforge/src/truefoundry/TrueFoundryServiceFoundryServerClient.ts)
- [packages/trueforge/tests/unit/truefoundry/TrueFoundryAgentStore.test.ts](packages/trueforge/tests/unit/truefoundry/TrueFoundryAgentStore.test.ts)

</details>



## Purpose and Scope
This page defines codebase-specific terms, abbreviations, and domain concepts used throughout the TrueForge monorepo. It connects high-level agentic architecture to their concrete implementations in the TypeScript, Hono, and React codebase, providing exact file pointers for each entity.

## Core Hierarchy
TrueForge organizes agent communication into a strict execution hierarchy: **Agent → Session → Turn → Event → Delta**.

### Agent
An **Agent** is a static, reusable definition of a runtime configuration template. It is not a running process but defines models, instructions, skills, and MCP servers.
*   **Code Entity:** `Agent` [docs/openapi.json:26-47](), `AgentSpec` [docs/openapi.json:165-207]().
*   **Key Fields:** Includes model specs, system instructions, attached MCP servers, and optional skills.

### Session
A **Session** represents a single persistent conversation thread or task instance maintaining long-term context memory.
*   **Code Entity:** Managed via `ISessionStore` implementations [packages/trueforge/src/main.ts:106-106]().
*   **Persistence:** Stored in SQLite (standalone) or Postgres (hosted mode) [README.md:75-78]().

### Turn
A **Turn** is a single request-response execution cycle within a session, representing the unit of work for the agent loop.
*   **Code Entity:** Managed via `ActiveTurnRegistry` [packages/trueforge/src/main.ts:87-87]().
*   **Behavior:** Only one turn can execute concurrently per session. Submitting a new turn cancels any active turn in that session.

### Event / Delta
**Events** are discrete messages emitted during a turn's lifecycle (e.g., `turn.created`, `tool.call`, `turn.done`). **Deltas** are incremental updates streamed during model execution.
*   **Code Entity:** `ActionRequiredEvent` [docs/openapi.json:5-25](), `TurnStreamingEvent` [packages/trueforge/src/app.ts:4-4]().

Sources: [docs/openapi.json:26-207](), [packages/trueforge/src/app.ts:4-4](), [packages/trueforge/src/main.ts:87-106](), [README.md:75-78]()

---

## Technical Domain Concepts

### Agent Harness
The runtime layer wrapping an LLM that orchestrates planning, tool routing, sandboxing, and security approvals [README.md:34-34]().

### MCP (Model Context Protocol)
An open protocol for connecting LLMs to external tools and data sources. TrueForge operates as an MCP host, supporting remote servers with header auth or OAuth [README.md:44-44]().

### Sandbox & Sandbox-as-a-Tool
TrueForge treats the **Sandbox** as an on-demand tool rather than hosting the agent inside a container permanently. A sandbox provider (such as Daytona) provisions an isolated environment only when code execution or file operations are required [README.md:46-46]().

### Skill
A git-backed `SKILL.md` instruction package providing specialized procedures to the agent. Skills require sandbox execution capabilities to be enabled [README.md:45-45]().

### Code Mode (Python Tool Controller - PTC)
An advanced capability where the agent writes and executes Python code snippets containing tool calls or data processing scripts inside the sandbox, rather than issuing discrete sequential tool calls [docs/docs.json:59-61]().

### Compaction
Context compaction is a harness capability that condenses long conversation histories or trims old tool output to fit within model context limits [README.md:48-48]().

### Subagent (Dynamic Sub-agents)
A feature where the harness spawns a child agent thread to execute independent sub-tasks in parallel, protecting the parent context window [docs/openapi.json:118-147]().

Sources: [docs/docs.json:59-61](), [docs/openapi.json:118-147](), [README.md:34-48]()

---

## Server & Runtime Infrastructure

### Schedule & CronExpression
A **Schedule** defines automated, recurring execution of agent turns governed by a standard **CronExpression** string and timezone.

### Controller & ControlLoop
The **Controller** is a dedicated background service running control loops that poll the database for due schedules and dispatch background tasks.

### scheduleDispatch
`scheduleDispatch` is the core function invoked by the controller loop to validate a schedule, load its associated agent, and instantiate a new execution turn.

### ActiveTurnRegistry
An in-memory registry tracking currently executing turns across the server process, used for streaming management and cancellation handling [packages/trueforge/src/main.ts:87-87]().

### RequestReplyExecutor
An inter-process communication pattern and execution router used in multi-replica deployments to route turn cancellation signals and messages across cluster instances via Redis [packages/trueforge/src/main.ts:54-54]().

### Standalone vs. Distributed (Hosted) Mode
*   **Standalone Mode (`STANDALONE=true`):** Runs a single process using SQLite storage without requiring Redis [packages/trueforge/src/main.ts:6-10]().
*   **Distributed Mode (`STANDALONE=false`):** Runs hosted across multiple replicas backed by Postgres storage and Redis peering for cross-replica stream handoffs and cancellations [packages/trueforge/src/main.ts:6-10](), [docs/quickstart.mdx:9-10]().

### TrueFoundry Mode & Internal mTLS
*   **TrueFoundry Mode:** An enterprise integration mode activated via configuration that swaps local store implementations for centralized service clients (`TrueFoundryServiceFoundryServerClient`, `TrueFoundryAgentStore`) [packages/trueforge/src/main.ts:95-101]().
*   **Internal mTLS:** Mutual TLS transport security enforced between the controller and server components using certificates loaded from disk [packages/trueforge/src/truefoundry/TrueFoundryServiceFoundryServerClient.ts:8-8]().

Sources: [docs/quickstart.mdx:9-10](), [packages/trueforge/src/main.ts:6-101](), [packages/trueforge/src/truefoundry/TrueFoundryServiceFoundryServerClient.ts:8-8]()

---

## UI & SDK Concepts

### ShellMode
A state machine within the UI SDK governing layout transitions, sidebar visibility, active views, and container embedding modes.
*   **Code Entity:** `ShellModeProvider` [packages/trueforge-ui/test/publicUiExports.test.ts:120-120](), `useShellMode` [packages/trueforge-ui/test/publicUiExports.test.ts:213-213]().

### customActionRenderers
A plugin extension mechanism in `trueforge-agent-server-adapter` allowing developers to supply custom React components for rendering domain-specific tool outputs or custom actions in the chat UI.
*   **Code Entity:** `CustomActionRenderersProvider` [packages/trueforge-ui/test/publicUiExports.test.ts:66-66](), `useOptionalCustomActionRenderers` [packages/trueforge-ui/test/publicUiExports.test.ts:204-204]().

### brand.mode
A UI configuration property controlling brand presentation modes (e.g., `icon-title`, `icon-only`, or `logo`) across the TrueForge UI components.
*   **Code Entity:** `BrandMode` [packages/trueforge-ui/src/index.ts:23-23]().

### Changeset
A tool and workflow used in the monorepo (`.changeset/`) for managing package versioning, changelogs, and release PR automation.

### Fern
An OpenAPI-first SDK generation framework used to produce the TypeScript SDK (`@truefoundry/trueforge-sdk`) from the server's OpenAPI specification [.github/fern/openapi/openapi.json:1-1]().

Sources: [.github/fern/openapi/openapi.json:1-1](), [packages/trueforge-ui/src/index.ts:23-23](), [packages/trueforge-ui/test/publicUiExports.test.ts:66-213]()

---

## Code Entity Mappings

### Natural Language to Code Entity Space: Execution & Scheduling
This diagram associates natural language concepts with their exact code entities for agent execution and scheduling.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Loop["Agent Execution Loop"]
        NL_Schedule["Recurring Schedule"]
        NL_Dispatch["Dispatch Logic"]
    end

    subgraph "Code Entity Space"
        NL_Loop -->|Managed by| CE_Registry["ActiveTurnRegistry"]
        NL_Schedule -->|Stored in| CE_Store["IScheduleStore"]
        NL_Schedule -->|Validated by| CE_Manifest["ScheduleManifest"]
        NL_Dispatch -->|Executed by| CE_Dispatch["scheduleDispatch"]
        NL_Dispatch -->|Driven by| CE_Controller["createController"]
    end
```
Sources: [packages/trueforge/src/main.ts:69-69](), [packages/trueforge/src/main.ts:87-87](), [packages/trueforge/src/main.ts:109-109]()

### Natural Language to Code Entity Space: Infrastructure & Modes
This diagram links high-level deployment configurations to their underlying runtime and store classes.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Standalone["Standalone Mode"]
        NL_Distributed["Distributed Mode"]
        NL_TF["TrueFoundry Mode"]
    end

    subgraph "Code Entity Space"
        NL_Standalone -->|Engine| CE_Sqlite["SqliteSessionStore"]
        NL_Distributed -->|Engine| CE_Postgres["PostgresSessionStore"]
        NL_Distributed -->|Peering| CE_Redis["RedisClientType"]
        NL_Distributed -->|Messaging| CE_Executor["RequestReplyExecutor"]
        NL_TF -->|Client| CE_TfClient["TrueFoundryServiceFoundryServerClient"]
        NL_TF -->|Store| CE_TfAgentStore["TrueFoundryAgentStore"]
        NL_TF -->|Store| CE_TfMcpStore["TrueFoundryMcpServerStore"]
    end
```
Sources: [packages/trueforge/src/main.ts:54-112](), [packages/trueforge/src/db/postgres/session-store/PostgresSessionStore.ts:1-1](), [packages/trueforge/src/truefoundry/TrueFoundryAgentStore.ts:1-1](), [packages/trueforge/src/truefoundry/TrueFoundryMcpServerStore.ts:1-1]()

---

## Abbreviations

| Abbreviation | Full Name | Definition |
| :--- | :--- | :--- |
| **MCP** | Model Context Protocol | Standard for agent-to-tool connectivity [README.md:44-44](). |
| **OIDC** | OpenID Connect | Protocol used for user authentication in hosted mode [docs/authentication/overview.mdx:7-14](). |
| **SSE** | Server-Sent Events | HTTP protocol used for streaming turn and event deltas. |
| **PTC** | Python Tool Controller | Internal architecture for Code Mode execution [docs/key-features/code-mode.mdx:1-1](). |
| **mTLS** | Mutual Transport Layer Security | Secure transport protocol between internal services [packages/trueforge/src/truefoundry/TrueFoundryServiceFoundryServerClient.ts:8-8](). |

Sources: [docs/authentication/overview.mdx:7-14](), [docs/key-features/code-mode.mdx:1-1](), [README.md:44-44](), [packages/trueforge/src/truefoundry/TrueFoundryServiceFoundryServerClient.ts:8-8]()

---

## Package Roles

TrueForge is structured as a pnpm workspace containing the following core packages:

1.  **`@truefoundry/trueforge`**: The primary Hono HTTP server, API routes, controller, and CLI entrypoint [README.md:24-28]().
2.  **`@truefoundry/trueforge-core`**: The core runtime library executing agent loops, MCP integration, and session management [README.md:27-27]().
3.  **`@truefoundry/trueforge-sdk`**: The Fern-generated TypeScript client SDK for programmatic API access [README.md:25-25]().
4.  **`@truefoundry/trueforge-ui`**: The embeddable React component library and chat interface SDK [README.md:26-26]().

Sources: [README.md:24-28]()