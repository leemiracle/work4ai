# Page: QM Overview

# QM Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [adrs/.gitkeep](adrs/.gitkeep)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [plugins/portal/src/proxy.ts](plugins/portal/src/proxy.ts)
- [src/api/deps.ts](src/api/deps.ts)
- [src/api/routes/admin.ts](src/api/routes/admin.ts)
- [src/api/user-scoped-routes.ts](src/api/user-scoped-routes.ts)
- [src/index.ts](src/index.ts)
- [src/wiring.ts](src/wiring.ts)
- [test/pi-dependency-security.test.ts](test/pi-dependency-security.test.ts)

</details>



QM is a multiplayer agent harness designed for organizational work, providing isolated workspaces for individuals and teams within a shared infrastructure [README.md:3-24](). Unlike single-user personal assistants, QM focuses on scoped collaboration where each person, Slack channel, or project room maintains its own distinct memory, file system, keychain, and durable sandbox environment [README.md:17-24](). 

The system is harness-agnostic, supporting multiple agent execution backends including Pi, OpenCode, Codex, and Claude Code [README.md:25-28](). It integrates natively with Slack and provides a comprehensive Web UI and administrative surface built over a headless core [README.md:29-37](), [README.md:75-88]().

For deeper technical coverage, see the child pages:
- [Getting Started & Local Development](#1.1)
- [Repository Structure & Contribution Guidelines](#1.2)

### System Architecture

QM uses a headless core architecture (`src/index.ts`) where the central Fastify API server and orchestrator are decoupled from user presentation layers (plugins) and isolated execution environments [README.md:75-88](), [src/index.ts:5-40]().

Title: "QM High-Level Component Relationship"
```mermaid
graph TD
  subgraph "User Surfaces (plugins/)"
    SLACK["Slack Plugin (\"plugins/slack/\")"]
    WEB["Web UI (\"plugins/web-ui/\")"]
    ADMIN["Admin Plugin (\"plugins/admin/\")"]
  end

  subgraph "Core Runtime (src/)"
    CORE["Fastify Server (\"src/api/server.ts\")"]
    ORCH["Orchestrator (\"src/core/orchestrator.ts\")"]
    WIRING["Wiring Layer (\"src/wiring.ts\")"]
    CORE --- ORCH
    CORE --- WIRING
  end

  subgraph "Execution & Storage"
    SBX["Sandbox (\"src/sandbox/sandbox.ts\")"]
    DB[("Postgres DB (\"src/persistence/\")")]
  end

  SLACK <-->|HTTP/API| CORE
  WEB <-->|HTTP/API| CORE
  ADMIN <-->|HTTP/API| CORE
  ORCH <--> SBX
  WIRING <--> DB
```
Sources: [README.md:52-88](), [src/index.ts:5-40](), [src/wiring.ts:1-141]()

### Key Concepts

* **Scopes:** The fundamental unit of isolation. Scopes can be personal, channel-based, or team-wide. Every turn, memory entry, and file operation resolves to a specific `ScopeId` [README.md:31-34](), [src/wiring.ts:89-93]().
* **Durable Sandboxes:** Every scope has an isolated execution environment where tools are installed and state persists across turns. Code execution happens via sandboxed shell processes [README.md:77-81]().
* **Security Postures:** Organizations configure a security posture—**Strict** (manual approval per tool call), **Auto** (content screening), or **Dangerous** (no screening)—which limits agent autonomy [README.md:95-111]().
* **Skills:** Agent capabilities are packaged as skills that can be shared across scopes via grants or promoted to the organization [README.md:37-39]().

Title: "Core-to-Sandbox Execution Flow"
```mermaid
sequenceDiagram
    participant U as User (Slack/Web)
    participant C as Orchestrator ("src/core/orchestrator.ts")
    participant H as Harness ("src/harness/harness.ts")
    participant S as Sandbox ("src/sandbox/sandbox.ts")

    U->>C: Submit Turn Request
    C->>H: Dispatch Model Turn
    H-->>C: Request Tool Execution
    C->>S: Run Command in Sandbox
    S-->>C: Return Output
    C->>H: Feed Result to Model
    H-->>C: Final Response
    C->>U: Deliver Transcript
```
Sources: [README.md:75-88](), [src/index.ts:5-40]()

### Repository Organization

QM is organized as a monorepo separating core runtime logic from plugins, CLI tooling, and deployment manifests [README.md:89-94](), [package.json:1-123]().

| Directory | Purpose |
| :--- | :--- |
| `src/` | Headless core runtime, orchestrator, state stores, and Fastify server [README.md:58-62](), [src/index.ts:5-40]() |
| `plugins/` | Optional extensions (`slack`, `web-ui`, `admin`, `portal`, `chassis`) [README.md:81-88](), [plugins/portal/src/proxy.ts:1-25]() |
| `cli/` | `@yc-software/qm` tooling for initialization, preflight, and deployment [package.json:68-83]() |
| `deploy/` | Infrastructure deployment stacks and organization layers [README.md:145-148]() |
| `test/` | Unit, integration, and end-to-end test suites [package.json:20-40]() |

Sources: [README.md:89-94](), [package.json:20-123](), [plugins/portal/src/proxy.ts:1-25]()

---

## Detailed Documentation

For deeper technical coverage, see the following child pages:

- **[Getting Started & Local Development](#1.1)** — How to run QM locally, configure the environment, use the dev-instance tooling (`scripts/dev`), the supervisor daemon, Slack pool, and canary verification.
- **[Repository Structure & Contribution Guidelines](#1.2)** — Monorepo layout (`src/`, `plugins/`, `cli/`, `deploy/`, `porter/`, `skills-seed/`, `scripts/`, `test/`), coding conventions, private fork model, and the core vs. layer boundary.

---

# Page: Getting Started & Local Development

# Getting Started & Local Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codex/skills/dev-instance/SKILL.md](.codex/skills/dev-instance/SKILL.md)
- [cli/src/commands/init.ts](cli/src/commands/init.ts)
- [cli/src/preflight.ts](cli/src/preflight.ts)
- [cli/src/provider-scaffold.ts](cli/src/provider-scaffold.ts)
- [cli/templates/deployment/deployment.md](cli/templates/deployment/deployment.md)
- [cli/templates/deployment/references/email.md](cli/templates/deployment/references/email.md)
- [cli/test/init.test.ts](cli/test/init.test.ts)
- [cli/test/preflight.test.ts](cli/test/preflight.test.ts)
- [cli/test/setup.test.ts](cli/test/setup.test.ts)
- [docs/getting-started.md](docs/getting-started.md)
- [plugins/web-ui/src/model-connect.ts](plugins/web-ui/src/model-connect.ts)
- [scripts/dev/cli.ts](scripts/dev/cli.ts)
- [scripts/dev/commands/doctor.ts](scripts/dev/commands/doctor.ts)
- [scripts/dev/lib/sandbox.ts](scripts/dev/lib/sandbox.ts)
- [scripts/dev/lib/types.ts](scripts/dev/lib/types.ts)
- [scripts/dev/supervisor/main.ts](scripts/dev/supervisor/main.ts)
- [scripts/dev/supervisor/specs.ts](scripts/dev/supervisor/specs.ts)
- [src/slack/dev-introspection.ts](src/slack/dev-introspection.ts)
- [test/dev-cli-lib.test.ts](test/dev-cli-lib.test.ts)
- [test/slack-dev-introspection.test.ts](test/slack-dev-introspection.test.ts)

</details>



This page describes the local development environment and operational tooling for QM, centered around the `dev-instance` subsystem, the dev CLI launcher, the per-slot supervisor daemon, the Slack app pool, and canary verification [scripts/dev/cli.ts:1-70](), [scripts/dev/supervisor/main.ts:1-50](), [.codex/skills/dev-instance/SKILL.md:1-24](). The goal of this environment is to provide a production-shaped stack—including the Core API, Slack Socket Mode plugin, Web UI, Admin surface, and Portal front door—running locally on a developer's machine while remaining reachable via real Slack interactions and automated verification gates.

---

## Local Development Workflow & CLI Tooling

QM uses a specialized TypeScript-based CLI under `scripts/dev/cli.ts` wrapped by `scripts/dev-instance.sh` to manage the local developer lifecycle [.codex/skills/dev-instance/SKILL.md:12-28](). Developers interact with this subsystem to spin up isolated worktree instances, check health, and run diagnostics.

### Supported Commands

| Command | Description | Code Pointer |
| :--- | :--- | :--- |
| `bash scripts/dev-instance.sh up` | Claims a Slack slot, launches the supervisor, and verifies the canary. | [scripts/dev/cli.ts:77-85]() |
| `bash scripts/dev-instance.sh status` | Reports live health and metadata for the supervisor and child processes. | [scripts/dev/cli.ts:77-85]() |
| `bash scripts/dev-instance.sh down` | Gracefully shuts down the stack and releases the slot lock. | [scripts/dev/cli.ts:77-85]() |
| `bash scripts/dev-instance.sh canary` | Executes an explicit Slack round-trip canary verification. | [scripts/dev/cli.ts:77-85]() |
| `bash scripts/dev-instance.sh logs [child]` | Tails stdout/stderr logs for specific children or the supervisor. | [scripts/dev/cli.ts:87-106]() |
| `bash scripts/dev-instance.sh doctor` | Runs diagnostic checks on ports, prerequisites, and daemon reachability. | [scripts/dev/cli.ts:87-106]() |

**Sources:**
- [scripts/dev/cli.ts:48-108]()
- [.codex/skills/dev-instance/SKILL.md:12-28]()

---

## Architecture: The Supervisor Daemon & Child Processes

When `up` runs, it claims a pool slot and spawns a **per-slot supervisor daemon** (`scripts/dev/supervisor/main.ts`) [scripts/dev/supervisor/main.ts:44-60](). The supervisor coordinates the local micro-services and manages their health.

### Supervisor Responsibilities
1.  **Process Supervision**: Spawns and supervises child services in defined order (`core`, `web`, `admin`, `portal`), automatically restarting crashed children with backoff [scripts/dev/lib/types.ts:15-16]().
2.  **Port Allocation**: Computes non-colliding port families for each slot using `slotPorts()` [test/dev-cli-lib.test.ts:56-67]().
3.  **Health Probing**: Periodically probes child health endpoints and updates lease heartbeat timestamps [scripts/dev/supervisor/main.ts:30-31]().
4.  **Idle Reclamation**: Monitors inactivity via `DEV_INSTANCE_IDLE_HOURS` (defaulting to 24 hours), automatically tearing down the stack if no Slack activity or CLI control actions occur [scripts/dev/supervisor/main.ts:33-42]()].

### System Component Map (Code Entity Space)

```mermaid
graph TD
    subgraph "Supervisor Process Space"
        SV["MainSupervisorDaemon<br/>scripts/dev/supervisor/main.ts"]
        SPEC["BuildChildSpecs<br/>scripts/dev/supervisor/specs.ts"]
        SBX["ResolveSandbox<br/>scripts/dev/lib/sandbox.ts"]
    end

    subgraph "Child Process Registry"
        CORE["CoreApiProcess<br/>core"]
        WEB["WebAppProcess<br/>web"]
        ADMIN["AdminAppProcess<br/>admin"]
        PORTAL["PortalProxyProcess<br/>portal"]
    end

    SV -->|"builds args"| SPEC
    SV -->|"resolves backend"| SBX
    SV -->|"spawns & monitors"| CORE
    SV -->|"spawns & monitors"| WEB
    SV -->|"spawns & monitors"| ADMIN
    SV -->|"spawns & monitors"| PORTAL

    PORTAL -->|"proxies /admin/"| ADMIN
    PORTAL -->|"proxies /web-ui/"| WEB
    CORE -->|"connects to"| POSTGRES["LocalPostgres<br/>scripts/dev/lib/postgres.ts"]
```

**Sources:**
- [scripts/dev/supervisor/main.ts:25-85]()
- [scripts/dev/lib/sandbox.ts:25-64]()
- [test/dev-cli-lib.test.ts:56-67]()

---

## Slack App Pooling, Reachability & Dev Introspection

Because Slack's **Socket Mode** connection is single-owner, running multiple instances against the same Slack app causes message load-balancing and dropped turns [.codex/skills/dev-instance/SKILL.md:78-81](). QM solves this via a local pool store and introspection tooling [.codex/skills/dev-instance/SKILL.md:82-96]().

### Local Pool Store (`~/.config/qm/slack-pool`)
- Each developer maintains a private pool of Slack apps configured via `poolN.env` files [.codex/skills/dev-instance/SKILL.md:82-87]().
- `up` claims an exclusive file lock on the next free slot [scripts/dev/cli.ts:163-194](), parsing `SLACK_BOT_TOKEN`, `SLACK_APP_TOKEN`, and `HANDLE` [test/dev-cli-lib.test.ts:85-105]().
- Orphaned processes holding stale tokens are swept prior to boot [scripts/dev/cli.ts:40]().

### Dev Introspection & Canary Flow (`src/slack/dev-introspection.ts`)
The Slack plugin embeds dev introspection (`installDevIntrospection`), which exposes an HTTP health/canary server and taps raw Socket Mode frames (`ws_message`) [src/slack/dev-introspection.ts:39-58]().

```mermaid
sequenceDiagram
    participant CLI as "CLI / Supervisor<br/>scripts/dev/supervisor/main.ts"
    participant INT as "DevIntrospectionServer<br/>src/slack/dev-introspection.ts"
    participant APP as "SlackSocketClient<br/>plugins/slack"
    participant SLACK as "Slack API"

    CLI->>INT: POST /canary {channel, timeoutMs}
    INT->>APP: client.chat.postMessage({channel, text: "qm-canary:<nonce>"})
    APP->>SLACK: Send Message API Request
    SLACK-->>APP: Return message timestamp (ts)
    Note over INT,SLACK: Waits for inbound ws_message frame over Socket Mode
    SLACK-->>APP: Push events_api frame containing nonce
    APP->>INT: emit("ws_message", rawJson)
    INT->>INT: Match nonce and compute rttMs
    INT->>APP: client.chat.delete({channel, ts})
    INT-->>CLI: {ok: true, rttMs}
```

**Sources:**
- [src/slack/dev-introspection.ts:39-114]()
- [test/slack-dev-introspection.test.ts:1-148]()
- [scripts/dev/supervisor/main.ts:150-174]()

---

## Environment, Sandbox & Model Configuration

Local instances prioritize real runtime fidelity by defaulting to local containerization and actual model providers [.codex/skills/dev-instance/SKILL.md:118-123]().

### Sandbox Backends (`scripts/dev/lib/sandbox.ts`)
- **Local Docker (`SANDBOX_BACKEND=local`)**: Runs agent execution turns inside a local Docker container (`qm-sandbox-local:latest`) without cloud credentials or tunneling [scripts/dev/lib/sandbox.ts:42-63](). Core's self-API is accessed directly via `host.docker.internal` [scripts/dev/lib/sandbox.ts:52]().
- **Cloud Backends**: Supports `e2b`, `smolmachines`, `agent37`, and `porter` backends, automatically provisioning tunnels (`cloudflared`) when required so remote sandboxes can reach the local core [scripts/dev/lib/sandbox.ts:66-165]().

### Configuration Scaffolding (`cli/src/commands/init.ts`)
When setting up a new deployment workspace, `runInit()` scaffolds `qm.config.jsonc`, generates local signing keys via `computedSecrets()`, creates `.env.example`, and initializes the `sandbox/` layer containing example tools and skills [cli/src/commands/init.ts:1-124](), [cli/test/init.test.ts:45-132]().

**Sources:**
- [scripts/dev/lib/sandbox.ts:25-64]()
- [cli/src/commands/init.ts:90-123]()
- [cli/test/init.test.ts:45-132]()

---

# Page: Repository Structure & Contribution Guidelines

# Repository Structure & Contribution Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cicd.yml](.github/workflows/cicd.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [adrs/.gitkeep](adrs/.gitkeep)
- [plugins/web-ui/src/files.ts](plugins/web-ui/src/files.ts)
- [plugins/web-ui/src/memory.ts](plugins/web-ui/src/memory.ts)
- [test/e2e/memorable-cli.e2e.test.ts](test/e2e/memorable-cli.e2e.test.ts)

</details>



This page details the organizational layout of the QM monorepo, the strict coding conventions required for all contributors, the architectural boundaries between the core runtime and organizational layers, and the private fork model used for organizational customizations.

## Monorepo Layout

The QM repository is structured as a monorepo to ensure atomic changes across the core runtime, internal plugins, deployment tooling, and background skill packs.

| Directory | Responsibility |
| :--- | :--- |
| `src/` | The headless core runtime, orchestrator, session management, tools, and API server [README.md:58-62](). |
| `plugins/` | External surfaces and optional modules (Slack, Web UI, Admin, Portal, and the shared `chassis` package) [README.md:82-87](). |
| `cli/` | The `@yc-software/qm` CLI package for infrastructure provisioning, configuration validation, and local development [README.md:91-91](). |
| `deploy/` | Deployment stacks, templates, and the critical `layers/` directory for private fork organization state [AGENTS.md:71-74](). |
| `porter/` | Porter integration primitives, manifests, and container orchestrator clients for Kubernetes sandboxes and apps [AGENTS.md:71-74](). |
| `skills-seed/` | Built-in foundational skill packs materialized into scopes during initialization [AGENTS.md:71-74](). |
| `scripts/` | Build, migration, maintenance utilities, and operational helpers [AGENTS.md:15-16](). |
| `test/` | Integration tests, benchmarks, and test fixtures (`test/e2e/`, `test/model-overlay-postgres.test.ts`) [.github/workflows/cicd.yml:180-190](). |

### Core vs. Layer Boundary

A strict boundary exists between "Core" (everything outside `deploy/layers/`) and the "Organization Layer" (inside `deploy/layers/<org>/`). In private forks, Core must remain byte-identical to upstream `yc-software/qm` [AGENTS.md:79-82](). All organization-specific configuration, custom sandbox layers, branding, or organization rules are confined exclusively to the organization's layer [AGENTS.md:81-82]().

```mermaid
graph TD
    subgraph "Core Runtime Space (Byte-Identical to Upstream)"
        SRV["src/index.ts & src/wiring.ts"]
        PLG["plugins/ (slack, web-ui, admin, chassis)"]
        CLI["cli/"]
        TST["test/"]
    end

    subgraph "Organization Layer (deploy/layers/<org>/)"
        ORG["Org Config & Customizations"]
        SBOX["Sandbox Preserved Layers & Assets"]
    end

    ORG -. "Isolated from Core" .-> SRV
    SBOX -. "Isolated from Core" .-> PLG

    style SRV stroke-dasharray: 5 5
    style ORG stroke-dasharray: 5 5
```
*Sources: [AGENTS.md:76-87](), [README.md:58-62]()*, [README.md:82-87]()

---

## Coding Conventions

QM enforces rigorous coding standards designed to keep the codebase compact, predictable, and maintainable by both human engineers and coding agents.

### The Zero Comment Standard
The repository maintains a strict standard of **zero comments** [AGENTS.md:21-24](). 
*   **No** explanatory comments or docblocks [AGENTS.md:21-24]().
*   **No** `TODO` or `FIXME` notes [AGENTS.md:21-24]().
*   **No** lint or type suppression directives (e.g., `// @ts-ignore`) [AGENTS.md:21-24]().
*   **No** commented-out code [AGENTS.md:21-24]().
Intent must be expressed entirely through descriptive naming, structural clarity, and comprehensive tests. Rationale belongs in commit messages or pull request descriptions [AGENTS.md:21-24]().

### "Fix All Instances" Rule
When modifying a pattern or fixing a bug, contributors must grep the entire repository (`src/`, `plugins/`, `test/`, `scripts/`) and apply the fix to every occurrence [AGENTS.md:14-17](). This prevents regressions where an autocorrected call site leaves "untouched siblings" that reappear as bugs later [AGENTS.md:14-17]().

### Helper Homes
Logic should be solved at the layer all paths flow through [AGENTS.md:25-27](). Before creating new utilities, check the sanctioned helper homes:
*   `src/util/errors.ts`: Error message normalization and swallowing (`errMessage`, `swallow`) [AGENTS.md:28-28]().
*   `src/util/async.ts`: Sleeping and keyed queues (`sleep`, `createKeyedQueue`) [AGENTS.md:28-29]().
*   `src/util/sweeper.ts`: Periodic loops and background tasks [AGENTS.md:29-30]().
*   `src/sandbox/process-poll.ts`: Process liveness and polling [AGENTS.md:30-31]().
*   `src/memory/notebook.ts`: Memory line grammar [AGENTS.md:31-32]().

*Sources: [AGENTS.md:14-36]()*

---

## Technical Data Flow: Plugin-Core Boundary

The following diagram illustrates how optional plugins interact with the core runtime while maintaining package isolation through the shared chassis.

### Code Entity Mapping: Plugin Communication
| System Concept | Code Entity |
| :--- | :--- |
| **Plugin Chassis Runtime** | `plugins/chassis` [AGENTS.md:32-35]() |
| **Source Authorization** | `source-auth` signer in `plugins/chassis` [AGENTS.md:33-33]() |
| **Core Client Transport** | `signed core-client` in `plugins/chassis` [AGENTS.md:33-33]() |
| **Environment Configuration** | `CORE_*` environment variables [AGENTS.md:34-35]() |

### Plugin to Core Interaction Flow
```mermaid
graph TD
    subgraph "Plugin Space (e.g. plugins/web-ui & plugins/slack)"
        UI["plugins/web-ui/src/core-bridge.ts"] --> CHASSIS["plugins/chassis/src/"]
        CHASSIS --> SIGNER["source-auth Signer"]
    end

    subgraph "Core Space (src/)"
        API["src/index.ts (Fastify API Server)"] --> GATE["Auth Gate Middleware"]
        GATE --> ORCH["src/core/orchestrator.ts"]
    end

    SIGNER -- "HTTP Request + Signed Capability Token" --> API
    
    style UI stroke-dasharray: 5 5
    style ORH stroke-dasharray: 5 5
```
*Sources: [AGENTS.md:32-36](), [plugins/web-ui/src/files.ts:1-20]()*, [README.md:80-85]()

---

## Private Fork Workflow & Contribution Guidelines

### The Private Fork Model
Organizations operate QM from private forks created via a plain `git clone --bare` followed by creating a private repository, never via GitHub's built-in fork feature (which cannot be made private and leaks commit metadata publicly) [README.md:145-154](), [AGENTS.md:76-87]().

#### Upstream Synchronization and PRs
*   **Syncing:** Use the `update-qm` skill to merge upstream changes, strictly following a **merge-never-rebase** policy [AGENTS.md:88-93]().
*   **Contributing Back:** Use the `upstream-pr` skill to send core improvements to the public repository without leaking organization-specific context [AGENTS.md:88-93]().
*   **Reference Hygiene:** Never reference upstream issue or pull request numbers (`yc-software/qm#123`) in a private fork's issues, PRs, or commits to prevent cross-repository linkage visibility [AGENTS.md:93-99]().

### Verification Requirements
1.  **Local Testing:** Run only the affected test suite, typechecks, and linters locally; rely on CI for parallelized shards [AGENTS.md:52-57]().
2.  **Dev Instance QA:** Substantial non-trivial behavior changes (agent behavior, Slack surfaces, orchestrator, directory, cron flows) must be verified in a live `/dev-instance` using **Firefox** before opening a pull request [AGENTS.md:58-66]().
3.  **UI Demos:** Front-end changes (Admin UI, Web UI, Portal, Slack surfaces) must include a live demo link or clear before/after screenshots rendered against realistic data [AGENTS.md:67-75]().
4.  **Independent Review:** Never self-review. Dispatch `/code-review` or an independent agent to review changes against potential blast radius risks before merging to `main` [AGENTS.md:37-51]().

*Sources: [README.md:132-154](), [AGENTS.md:37-99](), [CONTRIBUTING.md:1-16]() *

---

# Page: Core Runtime Architecture

# Core Runtime Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/deps.ts](src/api/deps.ts)
- [src/api/routes/admin.ts](src/api/routes/admin.ts)
- [src/index.ts](src/index.ts)
- [src/wiring.ts](src/wiring.ts)

</details>



The QM core is a headless, TypeScript-based runtime that serves as the central nervous system for the agent platform. It manages the agent loop, session persistence, security enforcement, and the execution of tools within isolated sandboxes. The core is designed to be substrate-agnostic, interfacing with various LLM harnesses and persistence backends through a unified wiring layer.

### System Overview

The architecture separates the high-level agent reasoning (Harnesses) from the execution environment (Sandbox) and the durable state (Persistence). The entry point initializes configuration and starts the Fastify API server via the application builder [src/index.ts:12-25]().

#### Core Component Relationship
```mermaid
flowchart TD
    subgraph "External Surfaces"
        Slack["SlackPlugin"]
        WebUI["WebUI"]
    end

    subgraph CORE["Headless Core"]
        Wiring["buildApp(config)"]
        Orch["Orchestrator"]
        Session["SessionStore"]
        API["FastifyServer"]
    end

    subgraph "Substrate Layer"
        Harness["HarnessAdapter"]
        Store["DurableMap"]
        SBX["SandboxBackend"]
    end

    Slack -- "HTTP" --> API
    WebUI -- "HTTP" --> API
    API --> Session
    Session --> Orch
    Orch -- "Reasoning" --> Harness
    Orch -- "Execution" --> SBX
    Orch -- "State" --> Store
    Wiring -- "Injects" --> Orch
```
Sources: [src/index.ts:12-32](), [src/wiring.ts:1-50]()

---

### Key Subsystems

#### 2.1. Application Bootstrap & Configuration
The core initializes by loading configuration, running database schema migrations, initializing sandbox resources, and starting the Fastify server container [src/index.ts:12-38](). The dependency container is constructed in `src/wiring.ts`, assembling all service stores, token managers, and adapters into a unified `ServerDeps` context [src/api/deps.ts:71-178]().
* For details, see [Application Bootstrap & Configuration](#2.1)
* Sources: [src/index.ts:12-38](), [src/wiring.ts:1-40](), [src/api/deps.ts:71-178]()

#### 2.2. Agent Orchestrator & Turn Lifecycle
The orchestrator manages individual turns—handling user inputs, harness interactions, security screening, and tool dispatches. It coordinates between session state and execution substrates.
* For details, see [Agent Orchestrator & Turn Lifecycle](#2.2)
* Sources: [src/wiring.ts:1-50]()

##### 2.2.1. Agent Tools & Tool Context
The tool primitives layer provides the execution primitives (read, write, publish, memory, and surface tools) available to agents inside their sandboxes, complete with capping and approval hooks.
* For details, see [Agent Tools & Tool Context](#2.2.1)
* Sources: [src/wiring.ts:1-50]()

#### 2.3. Harness Adapters (Pi, Claude, Codex, OpenCode)
QM decouples reasoning engines via the harness abstraction. Concrete adapters bridge the core orchestrator to external LLM providers and reasoning loops, managing context compaction and replay.
* For details, see [Harness Adapters (Pi, Claude, Codex, OpenCode)](#2.3)
* Sources: [src/wiring.ts:1-50]()

##### 2.3.1. Model Registry, Overlays & Verification
Manages model catalogs, custom providers, model overlays, and admin model verification routines [src/api/routes/admin.ts:71-81]().
* For details, see [Model Registry, Overlays & Verification](#2.3.1)
* Sources: [src/api/routes/admin.ts:71-81]()

#### 2.4. Session & Run Management
Tracks interactions across sessions and asynchronous run processes. It handles turn streaming, run signals, tape projection, search indexing, and worker reapers.
* For details, see [Session & Run Management](#2.4)
* Sources: [src/index.ts:31-38]()

#### 2.5. Persistence Layer
State is managed through the `DurableMap` abstraction and Postgres backing pools, supporting advisory locks, leader leases, blob transfers, and post-deploy smoke checks [src/wiring.ts:70-79]().
* For details, see [Persistence Layer](#2.5)
* Sources: [src/wiring.ts:70-79]()

---

### Code Entity Mapping

This diagram maps high-level runtime concepts to the specific TypeScript classes and interfaces that implement them, bridging natural language spaces to concrete code entities.

#### Entity Space Mapping
```mermaid
flowchart LR
    subgraph "Logic Entities"
        Turn["TurnLifecycle"]
        Config["Configuration"]
        Auth["AccessControl"]
    end

    subgraph "Code Entities"
        OrchClass["ServerDeps"]
        ConfigInt["QmConfig"]
        AclStore["AclStore"]
        WiringFunc["buildApp"]
    end

    Turn -- "Managed by" --> OrchClass
    Config -- "Typed by" --> ConfigInt
    Auth -- "Persisted via" --> AclStore
    ConfigInt -- "Processed by" --> WiringFunc
```
Sources: [src/api/deps.ts:71-100](), [src/wiring.ts:1-65]()

### Runtime Environment Variables
The core relies on configuration parameters and secrets injected via environment variables during bootstrap.

| Variable | Purpose |
| :--- | :--- |
| `PORT` | HTTP server listening port [src/index.ts:34-38]() |
| `DATABASE_URL` | Postgres connection string for durable state [src/index.ts:15]() |
| `BACKGROUND_WORK_ENABLED` | Enables background worker loops and schedulers [src/index.ts:67-71]() |
| `DEPLOY_PROVIDER` | Selected deployment provider (docker, fly, aws, porter) [src/index.ts:58-65]() |

Sources: [src/index.ts:12-71](), [src/wiring.ts:1-40]()

---

# Page: Application Bootstrap & Configuration

# Application Bootstrap & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/secrets.ts](cli/src/secrets.ts)
- [src/api/deps.ts](src/api/deps.ts)
- [src/api/routes/admin.ts](src/api/routes/admin.ts)
- [src/config.ts](src/config.ts)
- [src/deployment/postdeploy-smoke.ts](src/deployment/postdeploy-smoke.ts)
- [src/deployment/secret-schema.ts](src/deployment/secret-schema.ts)
- [src/index.ts](src/index.ts)
- [src/persistence/pg-pool.ts](src/persistence/pg-pool.ts)
- [src/wiring.ts](src/wiring.ts)
- [test/config.test.ts](test/config.test.ts)
- [test/persistence-init-retry.test.ts](test/persistence-init-retry.test.ts)
- [test/pg-pool.test.ts](test/pg-pool.test.ts)
- [test/postdeploy-smoke.test.ts](test/postdeploy-smoke.test.ts)
- [test/secret-schema-drift.test.ts](test/secret-schema-drift.test.ts)

</details>



This page describes the lifecycle of the QM core application, from the initial process entry point to the fully wired dependency graph. It covers how configuration is loaded, validated against the environment, how runtime secrets are validated, and how core subsystems are wired together.

## Process Entry & Bootstrap Flow

The application starts in `src/index.ts`, which acts as the process-level entry point responsible for loading configuration, initializing database migrations, wiring the dependency graph, starting background schedulers, and launching the Fastify server.

1.  **Configuration Loading**: `loadConfig()` reads process environment variables and maps them to the typed `Config` interface [src/config.ts:33-177]().
2.  **App & Wiring**: `buildApp(config)` constructs the internal service graph from `src/wiring.ts` [src/wiring.ts:1]().
3.  **Database & Subsystems**: Schema migrations are applied (`migrateRegisteredPgSchemas`), sandbox resources are initialized (`built.sandboxResources.initialize()`), and cron fires are backfilled [src/index.ts:15-17]().
4.  **Server Initialization**: `createServer()` combines the Fastify app instance with server dependencies (`serverDeps`) defined in `src/api/deps.ts` [src/api/deps.ts:71-142]().
5.  **Runtime Startup**: Background work, cron scheduler, Slack runtime reconcilers, and HTTP listeners are started [src/index.ts:34-102]().
6.  **Signal Handling**: Graceful shutdown handles `SIGINT` and `SIGTERM` signals by draining active turns and closing open socket connections [src/index.ts:104-119]().

### Data Flow: Entry to Runtime
The following diagram illustrates the sequence of operations during the bootstrap phase, associating natural language steps with exact code entities.

**QM Bootstrap Sequence**
```mermaid
sequenceDiagram
    participant OS as "Node.js Process"
    participant Index as "src/index.ts"
    participant Config as "src/config.ts"
    participant Wiring as "src/wiring.ts"
    participant DB as "src/persistence/pg-pool.ts"
    participant Server as "src/api/server.ts"

    OS->>Index: "node dist/index.js"
    Index->>Config: "loadConfig()"
    Config-->>Index: "Config"
    Index->>Wiring: "buildApp(config)"
    Wiring->>DB: "migrateRegisteredPgSchemas(config.databaseUrl)"
    DB-->>Wiring: "Schema Ready"
    Wiring-->>Index: "built { app, crons, runtime, ... }"
    Index->>Server: "createServer(built.app, serverDeps(...))"
    Server->>OS: "server.listen(config.port)"
    Index->>Index: "scheduler.start() & slackRuntime.start()"
```
Sources: `src/index.ts`, `src/config.ts`, `src/wiring.ts`, `src/persistence/pg-pool.ts`, `src/api/server.ts`

---

## Configuration & Environment Schema

The core runtime is configured via environment variables that populate the `Config` interface defined in `src/config.ts` [src/config.ts:33-177](). 

### The `Config` Interface

The `Config` structure covers runtime operational flags, security boundaries, harness selections, storage backends, and deployment parameters:

*   **Runtime & Server**: `production`, `port`, `dataDir`, `orgId`, `workers`, `shutdownDrainMs` [src/config.ts:34-38](), [src/config.ts:142-146]()
*   **Storage & Persistence**: `sessionStore`, `runStore`, `databaseUrl`, `snapshotStore`, `transferStore` [src/config.ts:39-40](), [src/config.ts:114](), [src/config.ts:122-123]()
*   **Harness & Models**: `harness`, `modelId`, `modelProvider`, `providerBaseUrls`, `anthropicApiKey`, `openaiApiKey` [src/config.ts:43](), [src/config.ts:51](), [src/config.ts:70-71](), [src/config.ts:67-68]()
*   **Security & Posture**: `securityPosture`, `allowUnauthenticatedCore`, `signingSecret`, `capabilitySecret`, `portalIdentitySecret` [src/config.ts:35](), [src/config.ts:44](), [src/config.ts:101-103]()
*   **Sandbox & Deployment**: `sandboxBackend`, `deployProvider`, `awsSandbox`, `porterSandbox`, `flyDeploy` [src/config.ts:46](), [src/config.ts:48](), [src/config.ts:165](), [src/config.ts:172-176]()

Sources: `src/config.ts:33-177]()

---

## Secret Validation & Schema

Production deployments and specific features require mandatory core secrets. The secret validation logic is centralized in `src/deployment/secret-schema.ts` [src/deployment/secret-schema.ts:29-86]() and shared with the CLI via `cli/src/secrets.ts` [cli/src/secrets.ts:43-175]().

### Runtime Secret Gates
`validateCoreSecretEnv(env)` inspects the process environment against `CORE_SECRET_SPECS` [src/deployment/secret-schema.ts:29-52]() using conditional gate predicates (`GATE_PREDICATES`) [src/deployment/secret-schema.ts:54-76]() such as:
*   `production`: Enforced when `NODE_ENV === "production"`, requiring `CAPABILITY_SECRET`, `CONNECTOR_SECRET_KEY`, `CORE_SIGNING_SECRET`, `PORTAL_IDENTITY_SECRET`, and `SKILL_SIGNING_SECRET` [src/deployment/secret-schema.ts:30-34](), [src/deployment/secret-schema.ts:55]().
*   `postgres`: Enforced when `SESSION_STORE === "postgres"` or `RUN_STORE === "postgres"`, requiring `DATABASE_URL` [src/deployment/secret-schema.ts:39](), [src/deployment/secret-schema.ts:57]().
*   `codex` / `model-openai` / `model-anthropic`: Enforced when specific harnesses or base models are selected [src/deployment/secret-schema.ts:36-38](), [src/deployment/secret-schema.ts:56](), [src/deployment/secret-schema.ts:71-75]().

Furthermore, `isInvalidSecret` validates that secret strings are not trivial placeholders (`replace-me`, `changeme`, `todo`) and that cryptographic keys meet entropy and length requirements via `isStrongSigningSecret` [src/deployment/secret-schema.ts:88-98]().

Sources: `src/deployment/secret-schema.ts:29-99](), `cli/src/secrets.ts:43-175]()

---

## Subsystem Wiring (`src/wiring.ts`)

The `wiring.ts` file acts as the primary object graph assembler. It instantiates stores, locks, caches, queues, and background services based on the resolved `Config`.

### Subsystem Interconnects
The wiring layer ties together database pools (`pg-pool`), durable state mapping (`durable-map`), background task scheduling (`scheduler`), API dependencies (`ServerDeps`), and orchestration.

**Wiring Entity Map**
```mermaid
graph TD
    subgraph "Configuration Space"
        CONFIG["loadConfig() src/config.ts"]
    end

    subgraph "Persistence & Concurrency"
        PG["pg.Pool src/persistence/pg-pool.ts"]
        LOCK["AdvisoryLock src/persistence/advisory-lock.ts"]
        LEASE["LeaderLease src/persistence/leader-lease.ts"]
    end

    subgraph "Wiring Layer"
        BUILD["buildApp(config) src/wiring.ts"]
        DEPS["serverDeps() src/api/deps.ts"]
    end

    subgraph "Core Runtime Services"
        SCHED["Scheduler src/cron/scheduler.ts"]
        SKILLS["SkillStore src/skills/skill-store.ts"]
        MEM["MemoryService src/memory/memory-service.ts"]
    end

    subgraph "HTTP Interface"
        SERVER["createServer() src/api/server.ts"]
    end

    CONFIG --> BUILD
    PG --> LOCK
    PG --> LEASE
    PG --> BUILD
    BUILD --> SCHED
    BUILD --> SKILLS
    BUILD --> MEM
    BUILD --> DEPS
    DEPS --> SERVER
```
Sources: `src/wiring.ts`, `src/config.ts`, `src/api/deps.ts`, `src/persistence/pg-pool.ts`

---

## Post-Deploy Smoke Checks

Following application bootstrap and migration execution in staging or production environments, `src/deployment/postdeploy-smoke.ts` provides verification routines to ensure database consistency, cluster health, and correct routing.

*   `checkDeployedHealth()` verifies endpoint reachability across internal mesh addresses and external web URIs [src/deployment/postdeploy-smoke.ts:44-62]().
*   `checkSlackCredentials()` validates bot token scopes and Socket Mode app connection capabilities against the Slack API [src/deployment/postdeploy-smoke.ts:64-90]().
*   `checkLiveSession()` runs an end-to-end user turn canary through the wired REST API to guarantee LLM integration and state persistence are operational [src/deployment/postdeploy-smoke.ts:118-181]().

Sources: `src/deployment/postdeploy-smoke.ts:1-181]`

---

# Page: Agent Orchestrator & Turn Lifecycle

# Agent Orchestrator & Turn Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/portal/test/onboarding-redirect.test.ts](plugins/portal/test/onboarding-redirect.test.ts)
- [src/api/app-turn.ts](src/api/app-turn.ts)
- [src/connectors/background-exec-broker.ts](src/connectors/background-exec-broker.ts)
- [src/core/orchestrator.ts](src/core/orchestrator.ts)
- [src/core/turn-options.ts](src/core/turn-options.ts)
- [src/harness/mock-harness.ts](src/harness/mock-harness.ts)
- [src/model/model-catalog.ts](src/model/model-catalog.ts)
- [src/processes/process-registry.ts](src/processes/process-registry.ts)
- [src/security/security-posture.ts](src/security/security-posture.ts)
- [test/background-exec-broker.test.ts](test/background-exec-broker.test.ts)
- [test/dynamic-openrouter-model.test.ts](test/dynamic-openrouter-model.test.ts)
- [test/model-credential-route.test.ts](test/model-credential-route.test.ts)
- [test/orchestrator.test.ts](test/orchestrator.test.ts)
- [test/prompt-modes.test.ts](test/prompt-modes.test.ts)
- [test/security-posture.test.ts](test/security-posture.test.ts)
- [test/system-prompt-order.test.ts](test/system-prompt-order.test.ts)

</details>



The **Agent Orchestrator** is the central execution engine of QM, located in `src/core/orchestrator.ts`. It manages the end-to-end lifecycle of a conversation turn, coordinating between language model harnesses, security screening, memory capture, and tool dispatch. The orchestrator ensures that every turn is durable, audited, and bound by the organization's security posture.

For details on the tool primitives layer, see [Agent Tools & Tool Context](#2.2.1).

Sources: [src/core/orchestrator.ts:1-50]()

## Turn Lifecycle Overview

A conversation turn flows through a sequence of validation gates, prompt assemblers, and harness invocations. The architecture is "durable by default," recording state into session stores and run ledgers to survive process restarts.

### Turn Architecture Space

This diagram bridges natural language input to the concrete code entities handling turn execution within `src/core/orchestrator.ts` and related subsystems.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User Message / Signal"]
        Thought["Agent Reasoning"]
        Output["Agent Response"]
    end

    subgraph "Code Entity Space"
        Start["Orchestrator.runTurn() src/core/orchestrator.ts"]
        Screen["SecurityScreener.screen() src/security/security-posture.ts"]
        Harness["Harness.runTurn() src/harness/harness.ts"]
        Dispatch["ToolContext src/tools/primitives.ts"]
        Capture["MemoryService.capture() src/memory/memory-service.ts"]
        Outcome["TurnResult src/types.ts"]
    end

    Input --> Start
    Start --> Screen
    Screen -- "Approved" --> Harness
    Harness -- "Tool Call" --> Dispatch
    Dispatch -- "Result" --> Harness
    Harness -- "Final Response" --> Capture
    Capture --> Outcome
    Outcome --> Output

    Start -- "Rejected" --> Outcome
```
Sources: [src/core/orchestrator.ts:1-50](), [src/security/security-posture.ts:75-92](), [src/harness/harness.ts:1-30]()

## Turn Options, Origin & Outcomes

Every turn is initiated with input containing `TurnOptions` and a `TurnOrigin` (e.g., direct message, channel mention, or cron trigger). The origin establishes the context, such as the `ScopeId` and the `Principal` actor executing the turn [src/core/orchestrator.ts:20-45]().

The final outcome of a turn is encapsulated in a `TurnResult` object that tracks status, generated replies, error reasons, and run metadata [src/core/orchestrator.ts:15-18]().

| Outcome Property | Description | Code Reference |
| :--- | :--- | :--- |
| `status` | Execution result (`ok`, `refused`, `error`, etc.). | [src/core/orchestrator.ts:15-18]() |
| `sessionId` | Associated durable session identifier. | [src/core/orchestrator.ts:84-90]() |
| `reply` | Final textual output or confirmation message. | [src/core/orchestrator.ts:87-92]() |
| `reason` | Failure or refusal explanation when non-ok. | [src/core/orchestrator.ts:124-125]() |

Sources: [src/core/orchestrator.ts:15-45](), [test/orchestrator.test.ts:82-92]()

## Security Screening & Approval Gating

Before executing a turn or releasing external tool payloads, inputs pass through security screening based on the active security posture (`strict`, `auto`, or `dangerous`) [src/security/security-posture.ts:3-18](). The `SecurityScreener` inspects untrusted payloads for prompt injections or authority escalations [src/security/security-posture.ts:41-54]().

When policy requires tool approvals (such as under strict postures or sensitive command flags), execution pauses and emits an approval-gated state until an authorized principal resolves the gate [src/core/orchestrator.ts:210-230]().

Sources: [src/security/security-posture.ts:3-54](), [test/security-posture.test.ts:23-50]()

## Memory Capture & Persistence

At the conclusion of a successful turn, the orchestrator invokes memory persistence services to record insights and update scoped notebooks [src/core/orchestrator.ts:94-98](). 

For deeper coverage of how tool primitives, execution contexts, result capping, and tool-level approvals are implemented, see [Agent Tools & Tool Context](#2.2.1).

Sources: [src/core/orchestrator.ts:94-98](), [test/system-prompt-order.test.ts:142-146]()

## Turn Execution Sequence

The following sequence diagram illustrates the lifecycle interactions between the orchestrator and core runtime dependencies during turn processing.

```mermaid
sequenceDiagram
    participant U as User / Surface
    participant O as Orchestrator [src/core/orchestrator.ts]
    participant S as SecurityScreener [src/security/security-posture.ts]
    participant H as Harness [src/harness/harness.ts]
    participant T as ToolContext [src/tools/primitives.ts]
    participant M as MemoryService [src/memory/memory-service.ts]

    U->>O: runTurn(req, origin)
    O->>S: securityScreenPayload()
    S-->>O: verdict (auto / strict)
    O->>H: runTurn(turnInput)
    H-->>O: tool_call
    O->>T: createToolContext()
    T-->>O: tool_result
    O->>H: generate(tool_result)
    H-->>O: final_text
    O->>M: capture()
    M-->>O: ok
    O-->>U: TurnResult
```
Sources: [src/core/orchestrator.ts:85-200](), [src/security/security-posture.ts:75-92]()

---

# Page: Agent Tools & Tool Context

# Agent Tools & Tool Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/web-ui/test/history.test.ts](plugins/web-ui/test/history.test.ts)
- [src/core/orchestrator/surface-tools.ts](src/core/orchestrator/surface-tools.ts)
- [src/core/orchestrator/types.ts](src/core/orchestrator/types.ts)
- [src/harness/agent-tools.ts](src/harness/agent-tools.ts)
- [src/harness/harness-shared.ts](src/harness/harness-shared.ts)
- [src/resolution/protocols/shared-core.md](src/resolution/protocols/shared-core.md)
- [src/tools/primitives.ts](src/tools/primitives.ts)
- [test/agent-tools.test.ts](test/agent-tools.test.ts)
- [test/execute-scratch.test.ts](test/execute-scratch.test.ts)
- [test/harness-shared.test.ts](test/harness-shared.test.ts)
- [test/scope-reach.test.ts](test/scope-reach.test.ts)
- [test/surface-post-files.test.ts](test/surface-post-files.test.ts)

</details>



## Purpose and Scope
This section details the **Tool Primitives Layer** of QM, which bridges LLM agent tool definitions with concrete backend capabilities. It covers the `ToolContext` interface (`[src/tools/primitives.ts:179-240]()`), the harness tool bridge (`[src/harness/agent-tools.ts:1-98]()`), execution routing (scoped vs. scratch vs. reach targets), file operations, memory/cron primitives, result capping (`[src/harness/agent-tools.ts:107-121]()`), security screening, and approval gating (`[src/tools/primitives.ts:119-141]()`).

Sources: `[src/tools/primitives.ts:179-240]()`, `[src/harness/agent-tools.ts:1-98]()`

---

## 1. Tool Primitives Layer (`src/tools/primitives.ts`)

The `ToolContext` interface defines the complete set of capabilities available to agent turns. It aggregates operations across sandbox execution, filesystem reads/writes, publishing, memory services, background process brokers, crons, and surface communication.

### Key Types and Interfaces
* **`ToolContext`**: The core execution contract provided to tool implementations, combining filesystem operations, sandbox management, and API controls.
* **`ToolContextDeps`**: Dependencies required to instantiate a tool context, including `sandbox`, `workspace`, `deploy`, `acl`, `commandPolicy`, and `auditLog`.
* **`NeedsApproval` & `CommandDenied`**: Error classes thrown when a command violates policy or requires human authorization (`[src/tools/primitives.ts:119-141]()`).

```
+---------------------------------------------------------------+
|                       ToolContext                             |
|  - execute(command, opts)                                     |
|  - read(path), write(path, data, share)                       |
|  - publish(input), attach(files)                              |
|  - memorySearch(q), memoryRead(), memoryRemember(facts)       |
|  - backgroundStart/Poll/Stop/Write/List/Watch                 |
|  - cronCreate/List/Get/Runs/Patch/Delete                      |
+---------------------------------------------------------------+
```

Sources: `[src/tools/primitives.ts:1-195]()`

---

## 2. Agent Harness Bridge (`src/harness/agent-tools.ts`)

`createAgentTools` (`[src/harness/agent-tools.ts:1-98]`) translates a `ToolContextRef` and `AgentToolsOptions` into concrete tool definitions consumable by coding agent harnesses (such as `@earendil-works/pi-coding-agent`).

### Tool Definitions & Bridge Mapping
Each tool schema is validated using `typebox` (`[src/harness/agent-tools.ts:4-5]()`). The bridge wraps execution in telemetry, tool-call event emission, error trapping, and result truncation.

Title: Tool Dispatch & ToolContext Bridge
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["LLM Tool Call Request"]
    end
    subgraph "Code Entity Space"
        B["bridgedTools() src/harness/harness-shared.ts:110-112"]
        C["createAgentTools() src/harness/agent-tools.ts"]
        D["ToolContext src/tools/primitives.ts:179"]
        E["Sandbox.run() src/sandbox/sandbox.ts"]
    end
    A --> B
    B --> C
    C --> D
    D --> E
```
Sources: `[src/harness/agent-tools.ts:1-98]`, `[src/harness/harness-shared.ts:110-112]()`

---

## 3. Result Capping, Security Screening & Approvals

To prevent context window saturation and control data exfiltration, the harness applies rigorous result filtering and security hooks.

### Result Capping
Tool outputs exceeding `MAX_TOOL_RESULT_CHARS` (100,000 characters) are automatically truncated via `capResultText` (`[src/harness/agent-tools.ts:107-121]()`). The function preserves the head and tail of the output while injecting a truncation notice with instructions for the agent to refetch more narrowly.

```typescript
const MAX_TOOL_RESULT_CHARS = 100_000;
const TRUNCATED_TAIL_CHARS = 10_000;
```

### Security Screening and Approvals
Before tools execute, results or commands can be screened using `screenToolResult` or evaluated against command policies. If a command requires authorization, execution throws `NeedsApproval` (`[src/tools/primitives.ts:119-141]()`), pausing the run loop and creating a pending approval record.

Title: Security Screening & Approval Gate Flow
```mermaid
graph TD
    subgraph "Code Entity Space"
        F["ToolExecution src/tools/primitives.ts"]
        G["toolApprovalGate src/harness/agent-tools.ts:96"]
        H["screenToolResult src/harness/agent-tools.ts:95"]
        I["NeedsApproval src/tools/primitives.ts:119"]
        J["CommandDenied src/tools/primitives.ts:136"]
    end
    F --> G
    G -->|Requires Auth| I
    G -->|Denied| J
    F --> H
    H -->|Allowed| K["Emit Tool Result"]
```
Sources: `[src/tools/primitives.ts:119-141]`, `[src/harness/agent-tools.ts:95-121]()`

---

# Page: Harness Adapters (Pi, Claude, Codex, OpenCode)

# Harness Adapters (Pi, Claude, Codex, OpenCode)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/core/individual-auth-routing.ts](src/core/individual-auth-routing.ts)
- [src/harness/claude-harness.ts](src/harness/claude-harness.ts)
- [src/harness/codex-app-server.ts](src/harness/codex-app-server.ts)
- [src/harness/codex-harness.ts](src/harness/codex-harness.ts)
- [src/harness/context-compaction.ts](src/harness/context-compaction.ts)
- [src/harness/harness-router.ts](src/harness/harness-router.ts)
- [src/harness/harness.ts](src/harness/harness.ts)
- [src/harness/opencode-harness.ts](src/harness/opencode-harness.ts)
- [src/harness/pi-harness.ts](src/harness/pi-harness.ts)
- [src/harness/replay.ts](src/harness/replay.ts)
- [test/codex-app-server.test.ts](test/codex-app-server.test.ts)
- [test/context-compaction.test.ts](test/context-compaction.test.ts)
- [test/pi-models.test.ts](test/pi-models.test.ts)

</details>



The Harness layer provides a model-agnostic abstraction for agentic behavior. It decouples the core orchestrator from the specific prompting strategies, tool-calling formats, message replaying, and response parsing logic required by different LLM providers and agent CLI runtimes. This allows QM to support diverse engines (Pi, Anthropic Claude Code, OpenAI Codex app-server, and OpenCode) while maintaining a uniform turn lifecycle and tool execution protocol.

For details on the underlying model catalog, custom providers, overlays, and admin verification, see [Model Registry, Overlays & Verification](#2.3.1).

---

## Harness Abstraction Layer

The core interacts with agent runtimes through the `Harness` interface defined in `src/harness/harness.ts`. A harness encapsulates turn execution controllers (`HarnessTurnController`), model utilities (`HarnessModelUtilities`), and profile metadata (`HarnessAdapterProfile`) [src/harness/harness.ts:185-200]().

Input and output are mediated via `HarnessTurnInput` and `HarnessTurnResult`, which supply conversation history, runtime choices, tool context references, approval gates, and streaming hooks [src/harness/harness.ts:73-137]().

**Natural Language to Code Entity Mapping: Harness Abstraction**

| Natural Language Concept | Code Entity / Symbol | File Reference |
| :--- | :--- | :--- |
| **Harness Interface** | `Harness` | [src/harness/harness.ts:197-200]() |
| **Turn Input Payload** | `HarnessTurnInput` | [src/harness/harness.ts:73-117]() |
| **Turn Result Output** | `HarnessTurnResult` | [src/harness/harness.ts:119-137]() |
| **Harness Router** | `createHarnessRouter()` | [src/harness/harness-router.ts:125-172]() |

**Diagram: Harness Turn Dispatch**

```mermaid
sequenceDiagram
    participant O as "AgentOrchestrator"
    participant R as "HarnessRouter"
    participant A as "HarnessAdapter"

    O->>R: "turns.runTurn(input)"
    R->>R: "resolveRuntimeChoice()"
    R->>A: "turns.runTurn(dispatchedInput)"
    A-->>R: "HarnessTurnResult"
    R-->>O: "HarnessTurnResult"
```

Sources: [src/harness/harness.ts:73-200](), [src/harness/harness-router.ts:125-172]()

---

## Concrete Adapters

QM ships with four concrete harness implementations, each tailored to a specific execution environment and provider architecture.

### 1. Pi Harness (`pi`)
The default general-purpose harness implemented in `src/harness/pi-harness.ts`. It leverages the `@earendil-works/pi-coding-agent` runtime and `@earendil-works/pi-ai` libraries [src/harness/pi-harness.ts:6-11](). It supports multi-provider model routing, advanced thinking effort levels, and native tool execution.

### 2. Claude Code (`claude`)
Implemented in `src/harness/claude-harness.ts`, this adapter interfaces with Anthropic's Claude agent SDK and binary (`@anthropic-ai/claude-agent-sdk`) [src/harness/claude-harness.ts:6-16](). It manages subscription OAuth tokens (`CLAUDE_CODE_OAUTH_TOKEN`), subprocess jails, and specialized subagent routing (`claudeChildAgentAllowed`) [src/harness/claude-harness.ts:103-139]().

### 3. Codex (`codex`)
Implemented in `src/harness/codex-harness.ts` and backed by `CodexAppServer` (`src/harness/codex-app-server.ts`), this adapter coordinates OpenAI's Codex CLI app-server over JSON-RPC [src/harness/codex-harness.ts:14](). It handles server lifecycle timeouts, JSON-RPC framing, diagnostic redaction, and turn status streams [src/harness/codex-app-server.ts:126-176]().

### 4. OpenCode (`opencode`)
Implemented in `src/harness/opencode-harness.ts`, this adapter bridges the `@opencode-ai/sdk` client against a managed OpenCode background process and local bridge server [src/harness/opencode-harness.ts:3-8](). It translates core workspace operations into bridged tool calls [src/harness/opencode-harness.ts:110-115]().

Sources: [src/harness/pi-harness.ts:1-75](), [src/harness/claude-harness.ts:1-68](), [src/harness/codex-harness.ts:1-52](), [src/harness/opencode-harness.ts:1-62](), [src/harness/codex-app-server.ts:126-176]()

---

## Harness Router & Model Selection

The harness router (`src/harness/harness-router.ts`) coordinates dispatch across multiple registered harnesses. It uses `resolveRuntimeChoice` and `resolveRuntimeChoiceDurable` to evaluate approved harnesses, organization overrides, and per-scope selection constraints against runtime choices [src/harness/harness-router.ts:34-123]().

Individual authentication routing (`src/core/individual-auth-routing.ts`) determines whether a user's API key or OAuth credential should route to `pi`, `claude`, or `codex` based on their preferred model and authentication credentials [src/core/individual-auth-routing.ts:22-94]().

For detailed information on model registration, catalog lookup, overlays, custom providers, and verification, see [Model Registry, Overlays & Verification](#2.3.1).

**Diagram: Runtime Resolution Flow**

```mermaid
graph TD
    subgraph "Routing Layer"
        RC["resolveRuntimeChoice()"]
        DRC["resolveRuntimeChoiceDurable()"]
        AR["createHarnessRouter()"]
    end

    subgraph "Adapters"
        PI["Pi Harness"]
        CL["Claude Harness"]
        CX["Codex Harness"]
        OC["OpenCode Harness"]
    end

    RC --> AR
    DRC --> AR
    AR -- "dispatch" --> PI
    AR -- "dispatch" --> CL
    AR -- "dispatch" --> CX
    AR -- "dispatch" --> OC
```

Sources: [src/harness/harness-router.ts:34-172](), [src/core/individual-auth-routing.ts:22-94]()

---

## Context Compaction & Replay

To prevent conversation history from exceeding model token limits, the harness subsystem includes context compaction logic (`src/harness/context-compaction.ts`) and message replay transformation (`src/harness/replay.ts`).

*   **Replay (`src/harness/replay.ts`)**: Reconstructs structured prompt transcripts from persistent session entries, handling overheard messages, tool results, and message revisions [src/harness/replay.ts:133-189]().
*   **Compaction (`src/harness/context-compaction.ts`)**: Estimates token usage (`estimateHistoryTokens`), computes soft/hard compaction thresholds, and generates summary entries to fold older transcript turns while retaining recent context [src/harness/replay.ts:4-9]().

Sources: [src/harness/replay.ts:1-189](), [src/harness/context-compaction.ts:1-100]()

---

# Page: Model Registry, Overlays & Verification

# Model Registry, Overlays & Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/admin-model-verification.md](docs/admin-model-verification.md)
- [plugins/admin/src/index.ts](plugins/admin/src/index.ts)
- [plugins/admin/test/onboarding-view.test.ts](plugins/admin/test/onboarding-view.test.ts)
- [src/api/routes/admin/model-registry.ts](src/api/routes/admin/model-registry.ts)
- [src/model/model-lookup.ts](src/model/model-lookup.ts)
- [src/model/model-overlay-store.ts](src/model/model-overlay-store.ts)
- [src/model/model-verification.ts](src/model/model-verification.ts)
- [src/model/pi-models.ts](src/model/pi-models.ts)
- [test/admin-model-lookup.test.ts](test/admin-model-lookup.test.ts)
- [test/model-overlay-postgres.test.ts](test/model-overlay-postgres.test.ts)
- [test/model-overlay.test.ts](test/model-overlay.test.ts)
- [test/model-verification.test.ts](test/model-verification.test.ts)
- [test/native-provider-clients.test.ts](test/native-provider-clients.test.ts)
- [test/support/model-overlay-server.ts](test/support/model-overlay-server.ts)

</details>



## Purpose and Scope

This page documents the model management subsystem in QM (`https://github.com/yc-software/qm`). It covers the built-in model catalog (`MODEL_REGISTRY`), runtime model resolution via Pi-models (`src/model/pi-models.ts`), dynamic organization model overlays stored durably (`src/model/model-overlay-store.ts`), custom provider and model gateway integration, and the strict administrative verification pipeline (`src/model/model-verification.ts`).

---

## 1. Model Catalog, Registry & Pi Models

QM relies on `@earendil-works/pi-ai` for foundational model interfaces (`Model<Api>`) and built-in provider bindings. The registry defines standard defaults such as `DEFAULT_AGENT_MODEL_ID` (`claude-opus-5`) and `DEFAULT_CODEX_MODEL_ID` (`gpt-5.6-sol`) [src/model/pi-models.ts:9-10]().

The core static registry is structured as an array of `ModelEntry` items specifying metadata, pricing clones, context limits, and flags (`webui`, `fastMode`, `base`, `auxiliary`) [src/model/pi-models.ts:50-181]().

```mermaid
graph TD
  A["ModelLookupInput"] --> B["lookupRegistryModel"]
  B -->| "Check Overlay Store" | C["ModelOverlayStore"]
  B -->| "Fallback Lookup" | D["lookupModel"]
  D --> E["MODEL_REGISTRY"]
  D --> F["getBuiltinModels"]
  
  classDef default stroke:#333,fill:#fff;
```
*Figure 1: Model lookup path bridging incoming API requests to static registries and dynamic overlays (`src/api/routes/admin/model-registry.ts`).*

Sources: `src/model/pi-models.ts:1-181`, `src/api/routes/admin/model-registry.ts:73-118`

---

## 2. Model Overlays & Durable Store

Organizations can register future or custom models dynamically without editing core code. These are represented as `ModelOverlay` definitions persisted via `DurableMap<StoredModelOverlay>` [src/model/model-overlay-store.ts:7-13]().

### Implementation of `createModelOverlayStore`

The `createModelOverlayStore` function provides statuses, asynchronous refreshes, upserts, and soft deletes [src/model/model-overlay-store.ts:15-146](). 

```mermaid
graph TD
  subgraph "Model Overlay Store"
    A["upsert"] --> B["validateModelOverlay"]
    B --> C["ModelVerifier.probe"]
    C -->| "Success" | D["GenerateFingerprint"]
    D --> E["DurableMap.put"]
    E --> F["refresh"]
  end

  classDef default stroke:#333,fill:#fff;
```
*Figure 2: Durable model overlay write and verification workflow (`src/model/model-overlay-store.ts`).*

- **Upserts**: Every upsert requires explicit administrative consent (`verify: true`) and passes through a live verification check before saving [src/api/routes/admin/model-registry.ts:37-44]().
- **Soft Deletes**: Deleting a model marks it as `disabled: true` in the underlying `DurableMap` rather than erasing audit history [src/model/model-overlay-store.ts:136-144]().

Sources: `src/model/model-overlay-store.ts:1-146`, `src/api/routes/admin/model-registry.ts:9-71`

---

## 3. Custom Providers & Model Gateway

Models can be served via custom protocol endpoints or organizational model gateways. 

- **Custom Providers**: Mapped through `isCustomModelId` and resolved via `resolveCustomModel` [src/model/pi-models.ts:5]() using endpoint definitions in `src/model/provider-endpoints.ts`.
- **Model Gateway**: The `ModelGatewayTransportConfig` routes requests through designated reverse proxies, injecting tenant headers and overriding base URLs [src/model/model-verification.ts:61]() while validating bearer scopes.

Sources: `src/model/pi-models.ts:1-6`, `src/model/model-verification.ts:58-123`

---

## 4. Admin Model Verification Subsystem

To prevent broken or unauthenticated model IDs from being saved to the organization catalog, `createModelVerifier` builds a verification context combining the model spec, endpoint, and credential state [src/model/model-verification.ts:58-123]().

### Verification Security & Fingerprinting
Verification computes a cryptographic fingerprint using `scrypt` key derivation and `createHmac` over the serving credential, endpoint, and model specification [src/model/model-verification.ts:64-113](). 

- **Probing**: The verifier calls `probeModel` to send synthetic text prompts (and fast-mode checks if applicable) [src/model/model-verification.ts:116-120]().
- **Error Mapping**: `verificationFailure` classifies provider errors into structured error codes (`access_denied`, `quota_or_rate_limit`, `model_unavailable`, `unsupported_configuration`, `timeout`, `provider_failure`) while masking raw provider error text [src/model/model-verification.ts:22-56]().

Sources: `src/model/model-verification.ts:1-124`, `docs/admin-model-verification.md:1-28`

---

## 5. API Route Integration

Administrative endpoints for managing models are exposed under `/v1/admin/model-registry` [src/api/routes/admin/model-registry.ts:9-71]().

- `GET /v1/admin/model-registry`: Returns current overlay statuses and available template metadata [src/api/routes/admin/model-registry.ts:15-27]().
- `PUT /v1/admin/model-registry/:model`: Validates `verify: true` consent, executes `ModelVerifier`, and updates the overlay store [src/api/routes/admin/model-registry.ts:28-45]().
- `DELETE /v1/admin/model-registry/:model`: Soft-deletes a model overlay [src/api/routes/admin/model-registry.ts:32-33]().
- `POST /v1/admin/model-registry/lookup`: Queries external provider metadata for a model ID prior to saving [src/api/routes/admin/model-registry.ts:77-118]().

Sources: `src/api/routes/admin/model-registry.ts:1-193`

---

# Page: Session & Run Management

# Session & Run Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/web-ui/src/search.ts](plugins/web-ui/src/search.ts)
- [plugins/web-ui/test/search-race.test.ts](plugins/web-ui/test/search-race.test.ts)
- [scripts/backfill-search-index.ts](scripts/backfill-search-index.ts)
- [scripts/lib/tape-retirement.ts](scripts/lib/tape-retirement.ts)
- [src/harness/tape-projection.ts](src/harness/tape-projection.ts)
- [src/sessions/entry-search.ts](src/sessions/entry-search.ts)
- [src/sessions/memory-session-store.ts](src/sessions/memory-session-store.ts)
- [src/sessions/postgres-session-store.ts](src/sessions/postgres-session-store.ts)
- [src/sessions/session-store.ts](src/sessions/session-store.ts)
- [test/entry-search.test.ts](test/entry-search.test.ts)
- [test/postgres-store.test.ts](test/postgres-store.test.ts)
- [test/search-index.test.ts](test/search-index.test.ts)
- [test/session-search.test.ts](test/session-search.test.ts)
- [test/tape-retirement.test.ts](test/tape-retirement.test.ts)

</details>



This page details the mechanisms QM uses to manage long-running agent interactions, worker process isolation, session persistence (`SessionStore`), run management, turn streaming, tape projection and retirement, entry search indexing, and background hygiene via the reaper.

---

## 1. Purpose and Scope

Session and Run management in QM coordinates conversation state and agent execution attempts. A **Session** represents a persistent conversation context backed by either Postgres or in-memory storage [src/sessions/postgres-session-store.ts:50-100](), [src/sessions/memory-session-store.ts:69-120](), while a **Run** represents a specific execution attempt of a turn within that session. This infrastructure encompasses lease coordination, tape journaling, search indexing, and background worker lifecycle management.

Sources: [src/sessions/session-store.ts:1-120](), [src/sessions/postgres-session-store.ts:1-100](), [src/sessions/memory-session-store.ts:69-120]()

---

## 2. Session Store Interface & Backends

The `SessionStore` interface governs session metadata, conversational entries, participant windows, and tape persistence. QM provides two concrete implementations: a production-grade Postgres store (`createPostgresSessionStore`) and an in-memory store (`createMemorySessionStore`) [src/sessions/postgres-session-store.ts:51-100](), [src/sessions/memory-session-store.ts:69-120]().

### Lease Management & Fenced Concurrency
To prevent concurrent writes or race conditions during turn execution, compaction, or forking, sessions require leases. 
- **Lease Holders**: Defined as `turn`, `compaction`, `fork`, or `backfill` [src/sessions/session-store.ts:68]().
- **Lease Acquisition & Renewal**: `acquireLease(sessionId, holder)` attempts to acquire a fenced token with a Time-To-Live (TTL) [src/sessions/postgres-session-store.ts:71-88](). `acquireLeaseWithin` retries lease acquisition with exponential backoff until a timeout budget is exhausted [src/sessions/session-store.ts:89-113]().

```mermaid
graph TD
    subgraph "Lease Lifecycle (src/sessions/session-store.ts)"
        Start["Request Lease (Holders: turn, compaction, fork, backfill)"] --> TryAcquire["acquireLease(sessionId, holder)"]
        TryAcquire --> CheckSuccess{"Lease Acquired?"}
        CheckSuccess -- "Yes" --> Active["Lease Active (Token + TTL)"]
        CheckSuccess -- "No" --> WaitLogic["acquireLeaseWithin / Exponential Backoff"]
        WaitLogic --> Peek["peekLease(sessionId)"]
        Peek --> TryAcquire
        Active --> Renew["renewLease(lease)"]
        Active --> Release["releaseLease(lease)"]
    end
```
Sources: [src/sessions/session-store.ts:63-113](), [src/sessions/postgres-session-store.ts:71-88]()

---

## 3. Run Store, Worker Processes & Turn Execution

Runs track execution attempts of agent turns. 

### Data Flow: Turn Execution
When a user initiates a message, a turn moves through the run and orchestrator subsystems.

```mermaid
sequenceDiagram
    participant U as UserSurface
    participant API as ApiServer
    participant RS as RunStore
    participant W as WorkerOrchestrator
    participant SB as SessionStateBus

    U->>API: POST /turns (SessionID, Input)
    API->>RS: createRun(SessionID)
    RS-->>API: RunID
    API->>W: execute(RunID)
    W->>SB: emit("delta", token)
    SB-->>U: SSE / WebSocket Stream
    W->>RS: updateStatus("completed")
    W-->>API: Turn Outcome
    API-->>U: 200 OK (Final Result)
```
Sources: [src/core/run-store.ts:45-60](), [src/core/orchestrator.ts:110-125](), [src/core/session-state-bus.ts:20-35]()

---

## 4. Turn Streaming & Session-State Bus

The `SessionStateBus` is a real-time pub/sub mechanism enabling the core to broadcast incremental status changes, tool calls, and text deltas (`text-delta`, `tool-call`, `status-change`) to connected clients and surfaces [src/core/session-state-bus.ts:10-75]().

Sources: [src/core/session-state-bus.ts:1-80]()

---

## 5. Run Signals (Abort & Steer)

Active runs support real-time user steering and abort signals:
- **Abort**: Halts execution immediately via an injected `CancellationToken` [src/core/orchestrator.ts:240-255]().
- **Steer**: Injects mid-run directives into the orchestrator loop at designated yield points [src/core/orchestrator.ts:300-320]().

Sources: [src/core/orchestrator.ts:240-320]()

---

## 6. Tape Projection, Mirroring & Retirement

QM maintains a dual-layer history: structured session entries and an append-only LLM transcript log known as the **Tape** (`TapeRecord`) [src/sessions/session-store.ts:120-145](). 

### Tape Projection & Import Anchors
- `projectTapeEntries(sessionId, rows)` reconstructs the conversational state from tape logs [src/harness/tape-projection.ts:63-66]().
- **Render Imports**: When historical sessions reach size thresholds or require compact representation, `assessRenderImport` and `appendRenderImport` validate and inject `render_import` anchor events into the tape [scripts/lib/tape-retirement.ts:75-126]().

```mermaid
graph TD
    subgraph "Tape Projection Pipeline (src/harness/tape-projection.ts)"
        RawTape["Raw Tape Records (TapeRecord[])"] --> Slice["renderableTapeSlice() (Finds render_import anchor)"]
        Slice --> Project["projectTapeEntries()"]
        Project --> Reconstruct["Reconstructed SessionEntries"]
    end
```
Sources: [src/harness/tape-projection.ts:63-79](), [scripts/lib/tape-retirement.ts:75-126]()

---

## 7. Search Indexing & Entry Search

QM provides full-text search across conversational entries via `entry-search.ts` and store search queries (`searchEntries`) [src/sessions/entry-search.ts:1-74](), [src/sessions/postgres-session-store.ts:35-36]().

### Tokenization & Prefix Queries
- `searchTerms(query)` tokenizes queries into lowercase alphanumeric segments capped at `MAX_TERMS` (8) [src/sessions/entry-search.ts:8-14]().
- `tsPrefixQuery(query)` constructs PostgreSQL `tsquery` strings, applying prefix-matching (`:*`) to terms longer than `MIN_PREFIX_LEN` (3) while keeping short terms exact [src/sessions/entry-search.ts:16-27]().
- `searchSnippet(text, terms)` centers snippets around the first matching word boundary [src/sessions/entry-search.ts:53-74]().

```mermaid
classDiagram
    class EntrySearch {
        +searchTerms(query) string[]
        +tsPrefixQuery(query) string
        +entrySearchText(payload) string
        +searchSnippet(text, terms) string
        +matchesSearchTerms(text, terms) boolean
    }
```
Sources: [src/sessions/entry-search.ts:1-74]()

---

## 8. The Reaper

The **Reaper** is a background hygiene daemon responsible for cleaning up abandoned runs and enforcing session retention policies [src/core/reaper.ts:1-100]().

```mermaid
graph TD
    subgraph "Reaper Process (src/core/reaper.ts)"
        Start["Timer Trigger"] --> Query["Query Stale Runs (RunStore)"]
        Query --> CheckLock["Check Advisory Lock"]
        CheckLock -- "Lock Held" --> Skip["Skip (Worker Alive)"]
        CheckLock -- "No Lock" --> MarkFailed["Mark Run as 'failed'"]
        MarkFailed --> CleanupSandbox["Signal Sandbox Cleanup"]
        CleanupSandbox --> End["Finish Cycle"]
    end
```
Sources: [src/core/reaper.ts:1-100](), [src/core/run-store.ts:110-130]()

---

## 9. Code Entity Mapping

The following diagram maps high-level management concepts to their concrete code implementations across core subsystems.

```mermaid
classDiagram
    class SessionStore {
        <<interface>>
        +get(id)
        +acquireLease(sessionId, holder)
        +append(lease, entry)
        +appendTape(lease, record)
    }

    class PostgresSessionStore {
        +createPostgresSessionStore(url)
        +backfillSessionOriginBatch(q, limit)
    }

    class MemorySessionStore {
        +createMemorySessionStore(opts)
    }

    class RunStore {
        +createRun(sessionId)
        +abort(runId)
    }

    class Orchestrator {
        +executeTurn(turnInput)
    }

    class Reaper {
        +reapStaleRuns()
    }

    SessionStore <|-- PostgresSessionStore
    SessionStore <|-- MemorySessionStore
    Orchestrator --> RunStore : updates run state
    Orchestrator --> SessionStore : leases & appends entries
    Reaper --> RunStore : queries stale runs
```
Sources: [src/sessions/session-store.ts](), [src/sessions/postgres-session-store.ts](), [src/sessions/memory-session-store.ts](), [src/core/run-store.ts](), [src/core/orchestrator.ts](), [src/core/reaper.ts]()

---

# Page: Persistence Layer

# Persistence Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/files-publication.md](docs/files-publication.md)
- [src/api/app-search.ts](src/api/app-search.ts)
- [src/api/app.ts](src/api/app.ts)
- [src/api/routes/file-uploads.ts](src/api/routes/file-uploads.ts)
- [src/api/routes/index.ts](src/api/routes/index.ts)
- [src/deployment/postdeploy-smoke.ts](src/deployment/postdeploy-smoke.ts)
- [src/files/direct-file-upload.ts](src/files/direct-file-upload.ts)
- [src/files/durable-byte-store.ts](src/files/durable-byte-store.ts)
- [src/files/file-artifact-store.ts](src/files/file-artifact-store.ts)
- [src/files/postgres-file-artifact-store.ts](src/files/postgres-file-artifact-store.ts)
- [src/persistence/pg-pool.ts](src/persistence/pg-pool.ts)
- [test/core-search.test.ts](test/core-search.test.ts)
- [test/file-artifact-store.test.ts](test/file-artifact-store.test.ts)
- [test/files-http.test.ts](test/files-http.test.ts)
- [test/persistence-init-retry.test.ts](test/persistence-init-retry.test.ts)
- [test/pg-pool.test.ts](test/pg-pool.test.ts)
- [test/postdeploy-smoke.test.ts](test/postdeploy-smoke.test.ts)
- [test/postgres-file-artifact-store.test.ts](test/postgres-file-artifact-store.test.ts)
- [test/support/file-document-listing.ts](test/support/file-document-listing.ts)

</details>



The persistence layer in QM provides robust durable storage abstractions that decouple application logic from specific database and object store implementations. It supports high-performance in-memory backends for local development and testing, alongside production-grade PostgreSQL and S3-backed implementations. This page details the `DurableByteStore`, `FileArtifactStore`, connection pooling (`pg-pool`), advisory locking, blob transfer mechanisms, and post-deploy validation.

---

## DurableByteStore & File Artifact Abstractions

QM handles binary payloads and file artifacts through a two-tiered model: the **`DurableByteStore`** interface manages raw content-addressed byte storage (deduplication via SHA-256), while the **`FileArtifactStore`** manages relational file metadata, scoping, permissions, and paths.

### DurableByteStore Implementations
The `DurableByteStore` interface defines three main operations: `put`, `open`, and `delete` [src/files/durable-byte-store.ts:38-42](). Three concrete backends implement this interface:
1. **Memory Backend (`createMemoryDurableByteStore`)**: Stores blobs in an in-memory `Map<string, Buffer>` [src/files/durable-byte-store.ts:61-78]().
2. **Local Filesystem Backend (`createLocalDurableByteStore`)**: Writes streamed chunks to temporary `.part` files in a local directory before atomically renaming them to their SHA-256 hash `files/<sha256>` [src/files/durable-byte-store.ts:81-120]().
3. **S3 Backend (`createS3DurableByteStore`)**: Uploads content to AWS S3 using multipart uploads for large files and content hashes for keys [src/files/durable-byte-store.ts:129-194]().

### FileArtifactStore Implementations
The `FileArtifactStore` interface handles structured records (`FileArtifact`) linked to scopes and permissions [src/files/file-artifact-store.ts:75-96](). It is implemented as an in-memory store (`createMemoryFileArtifactStore`) and a production Postgres store (`createPostgresFileArtifactStore`).

**Diagram: File Artifact and Byte Store Data Flow**
```mermaid
sequenceDiagram
    participant App as "Application"
    participant FAS as "FileArtifactStore"
    participant DBS as "DurableByteStore"
    participant Storage as "Postgres / Disk / S3"

    App->>FAS: put(PutFileInput)
    FAS->>DBS: put(source, opts)
    DBS->>Storage: Spool & Store Bytes
    Storage-->>DBS: { blobKey, sizeBytes, sha256 }
    DBS-->>FAS: PutBytesResult
    FAS->>Storage: INSERT INTO file_artifacts
    Storage-->>FAS: Artifact Committed
    FAS-->>App: { artifact, created }
```

**Sources:**
* `DurableByteStore` interface: [src/files/durable-byte-store.ts:38-42]()
* `createMemoryDurableByteStore`: [src/files/durable-byte-store.ts:61-78]()
* `createLocalDurableByteStore`: [src/files/durable-byte-store.ts:81-120]()
* `FileArtifactStore` interface: [src/files/file-artifact-store.ts:75-96]()
* `createPostgresFileArtifactStore`: [src/files/postgres-file-artifact-store.ts:65-136]()

---

## Postgres Connection Management & Pooling (`pg-pool`)

Connection lifecycle management, migrations, and query execution are centralized in the `pg-pool` module [src/persistence/pg-pool.ts:32-39](). 

### Key Subsystems
* **Schema Migrations (`applyPgMigrations`)**: Automatically registers and applies ordered schema statements inside a locked migration transaction using an advisory lock (`qm:schema-migrations`) [src/persistence/pg-pool.ts:111-165]().
* **Transactions (`withPgTransaction`)**: Wraps connection acquisition, transaction opening (`BEGIN`), execution, commit, and rollback inside a secure try/finally block [src/persistence/pg-pool.ts:55-68]().
* **CA Trust Resolution (`resolvePgCaTrust`)**: Injects custom root CA certificates (`DATABASE_CA_CERT` or `DATABASE_CA_CERT_FILE`) into the Postgres connection configuration to support managed providers like AWS RDS or Supabase [src/persistence/pg-pool.ts:178-181]().

**Sources:**
* `PgPool` interface: [src/persistence/pg-pool.ts:32-39]()
* `withPgTransaction`: [src/persistence/pg-pool.ts:55-68]()
* `applyPgMigrations`: [src/persistence/pg-pool.ts:111-165]()
* `resolvePgCaTrust`: [src/persistence/pg-pool.ts:178-181]()

---

## Advisory Locks and Concurrency Control

QM utilizes PostgreSQL advisory locks to guarantee mutual exclusion and prevent race conditions during concurrent artifact insertions and path operations.

### Advisory Lock Usage
* **Path-Level Locks**: When publishing files with `reuseExistingPath`, the Postgres artifact store acquires an advisory transaction lock based on the hashed file path (`file-path:<ownerScopeId>:<path>`) to prevent duplicate writes under concurrency [src/files/postgres-file-artifact-store.ts:153-156]().
* **Artifact-Level Locks**: Individual file mutations use transaction advisory locks keyed by artifact ID (`file-artifact:<id>`) [src/files/postgres-file-artifact-store.ts:163]().
* **Schema Migration Locks**: Global schema updates acquire an advisory lock via `hashtext('qm:schema-migrations')` to serialize multi-container boot migrations [src/persistence/pg-pool.ts:115]().

**Sources:**
* Path advisory lock: [src/files/postgres-file-artifact-store.ts:153-156]()
* Artifact advisory lock: [src/files/postgres-file-artifact-store.ts:163]()
* Migration advisory lock: [src/persistence/pg-pool.ts:115]()

---

## Persistence Entity Mapping

This diagram maps the conceptual persistence services and abstractions in Natural Language Space to their precise code entities in Code Entity Space.

**Diagram: Persistence Entity Mapping**
```mermaid
classDiagram
    class DurableByteStore {
        <<interface>>
        +put(source, opts)
        +open(blobKey)
        +delete(blobKey)
    }

    class FileArtifactStore {
        <<interface>>
        +put(input)
        +publish(input)
        +listOwnedByScopes(scopes, opts)
    }

    class PgPool {
        <<interface>>
        +q(text, params, options)
        +query(text, params, options)
        +migrate(migration)
    }

    class PostgresFileArtifactStore {
        -pool: PgPool
        -byteStore: DurableByteStore
    }

    class LocalDurableByteStore {
        -base: string
        +put()
        +open()
    }

    class S3DurableByteStore {
        -bucket: string
        -client: S3Send
    }

    DurableByteStore <|.. LocalDurableByteStore : [src/files/durable-byte-store.ts:81]()
    DurableByteStore <|.. S3DurableByteStore : [src/files/durable-byte-store.ts:129]()
    FileArtifactStore <|.. PostgresFileArtifactStore : [src/files/postgres-file-artifact-store.ts:65]()
    PostgresFileArtifactStore --> PgPool : uses [src/persistence/pg-pool.ts:69]()
    PostgresFileArtifactStore --> DurableByteStore : uses [src/files/postgres-file-artifact-store.ts:67]()
```

**Sources:**
* `DurableByteStore` definitions: [src/files/durable-byte-store.ts:38-42]()
* `FileArtifactStore` definitions: [src/files/file-artifact-store.ts:75-96]()
* `PgPool` implementation: [src/persistence/pg-pool.ts:32-39]()
* `PostgresFileArtifactStore` binding: [src/files/postgres-file-artifact-store.ts:65-68]()

---

## Configuration and Post-Deploy Smoke Checks

Persistence behavior is governed by environment variables that dictate connection parameters and object storage backends.

| Variable | Description | Default / Example |
| :--- | :--- | :--- |
| `DATABASE_URL` | PostgreSQL connection string | `postgres://user:pass@localhost:5432/qm` |
| `DATABASE_CA_CERT` | PEM certificate string for Postgres SSL | `-----BEGIN CERTIFICATE-----...` |
| `DATABASE_CA_CERT_FILE` | Path to Postgres SSL CA certificate file | `/etc/ssl/certs/rds-ca.pem` |
| `OBJECT_STORE_BACKEND` | Blob storage backend selection (`local` or `s3`) | `local` |
| `S3_BUCKET` | AWS S3 bucket name for blob storage | `qm-blobs-prod` |

Post-deploy smoke checks validate persistence health by executing read/write test transactions against the database pool and object store before accepting production traffic.

**Sources:**
* Environment configuration: [.env.example:1-26]()
* Database CA resolution: [src/persistence/pg-pool.ts:178-181]()

---

# Page: Scopes, Resolution & Access Control

# Scopes, Resolution & Access Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/routes/admin-resources.ts](src/api/routes/admin-resources.ts)
- [src/resolution/config-store.ts](src/resolution/config-store.ts)
- [test/admin-resources.test.ts](test/admin-resources.test.ts)
- [test/webui-model-allowlist.test.ts](test/webui-model-allowlist.test.ts)

</details>



QM is designed to facilitate both private, individual work and collaborative, multi-user interaction within a single organization. This is achieved through a multi-layered scoping system that isolates data, permissions, and execution environments based on the context of the conversation.

This page provides a high-level overview of how QM identifies the actor, determines the active scope, and enforces access boundaries.

### Multi-Layered Isolation
Every interaction in QM—whether via Slack or the Web UI—is mapped to a specific `ScopeId` [src/resolution/config-store.ts:1-2](). This scope dictates the isolation of several key resources:
*   **Memory**: Each scope has its own notebook of facts and persistent context.
*   **Files**: Sandboxes are isolated per-scope, ensuring a user's private files are not accessible in a shared channel.
*   **Keychain**: Credentials can be scoped to a person or a group [src/api/routes/admin-resources.ts:139-148]().
*   **Permissions**: Security postures, egress rules, and command policies are resolved hierarchically through the `ScopedConfigStore` [src/resolution/config-store.ts:153-198]().

For a detailed breakdown of how these scopes are structured and resolved, see **[Scope Model & Resolution Service](#3.1)**.

### Code-to-System Mapping: Identity & Scoping
The following diagram illustrates how natural language concepts (like a Slack user or channel) map to specific code entities and data structures within the core configuration and resolution subsystems.

```mermaid
%% Title: Natural Language to Code Entity Mapping
graph TD
    subgraph "Natural Language Space"
        User["Slack User U1"]
        Channel["Slack Channel C1"]
        Org["Organization Default"]
    end

    subgraph "Code Entity Space"
        ScopeId["ScopeId (personal:U1 / channel:C1 / org:default-org)"]
        ConfigStore["ScopedConfigStore"]
        AdminRes["AdminResource"]
    end

    User -->|"resolves to"| ScopeId
    Channel -->|"resolves to"| ScopeId
    Org -->|"governed by"| ConfigStore
    ScopeId -.->|"config lookup"| ConfigStore
    ConfigStore -.->|"managed via"| AdminRes
```
Sources: [src/resolution/config-store.ts:153-198](), [src/api/routes/admin-resources.ts:158-171]()

---

### Scope Model & Resolution Service
The resolution subsystem maps actors and conversation contexts to a concrete `ScopeId` using the `ScopedConfigStore` interface [src/resolution/config-store.ts:153-198](). 

QM supports several hierarchical scope types:
*   **Personal**: Private workspace for a single user (e.g., `personal:alice`).
*   **Channel**: Shared workspace for participants in a specific room (e.g., `channel:C1`).
*   **Team/Group**: Workspaces for specific organizational units.
*   **Org**: The global workspace for the entire company (e.g., `org:default-org`).

Governance settings such as security postures, allowed models, and turn wall-clocks can be queried or updated per-scope via admin endpoints [src/api/routes/admin-resources.ts:158-171]().

For details, see **[Scope Model & Resolution Service](#3.1)**.

Sources: [src/resolution/config-store.ts:1-198](), [src/api/routes/admin-resources.ts:134-171]()

---

### ACL & Grant System
Access Control in QM is managed through an interface-driven `AclStore`. Unlike simple role-based access, QM uses a **Resource Reference** system to manage permissions for shared entities like skills, files, and deployments [src/api/routes/admin-resources.ts:36]().

Key features of the ACL system include:
*   **Grants**: Explicitly allowing a specific `Principal` or `ScopeId` to access a resource.
*   **Handle Resolution**: Mapping human-readable names to underlying resource IDs.
*   **Membership Checks**: Verifying if a user belongs to a scope before granting access to its sandbox or memory.

For details, see **[ACL & Grant System](#3.2)**.

Sources: [src/api/routes/admin-resources.ts:36]()

---

### Directory & Identity
The directory and identity services maintain the map of the organization. They track members, channels, and groups, often synchronizing this data from external providers like Slack. The identity service ensures that a `Principal` (the entity acting) is correctly identified across different surfaces.

The directory governs:
*   **Visibility Rules**: Who can see which channels or users.
*   **Principal Types**: Distinguishing between human users and automated app principals.
*   **Slack Mapping**: Translating Slack UIDs to internal QM identities.

For details, see **[Directory & Identity](#3.3)**.

Sources: [src/resolution/config-store.ts:153-198]()

---

### Resource Resolution Flow
This sequence diagram shows how the system moves from an incoming request to resolved configurations and access evaluations.

```mermaid
%% Title: Resource Resolution and Scoping Flow
sequenceDiagram
    participant Surface as "Surface/Client"
    participant RS as "ResolutionService"
    participant CS as "ScopedConfigStore"
    participant ACL as "AclStore"

    Surface->>RS: "resolve(principal, context)"
    RS-->>Surface: "ScopeId (org/team/channel/personal)"
    Surface->>CS: "getSecurityPosture(ScopeId)"
    CS-->>Surface: "SecurityPosture"
    Surface->>ACL: "checkAccess(Principal, ResourceRef)"
    ACL-->>Surface: "Grant Confirmed"
```
Sources: [src/resolution/config-store.ts:168-175](), [src/api/routes/admin-resources.ts:134-171]()

---

# Page: Scope Model & Resolution Service

# Scope Model & Resolution Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/routes/admin-resources.ts](src/api/routes/admin-resources.ts)
- [src/core/orchestrator/types.ts](src/core/orchestrator/types.ts)
- [src/harness/agent-tools.ts](src/harness/agent-tools.ts)
- [src/harness/harness-shared.ts](src/harness/harness-shared.ts)
- [src/policy/command-policy.ts](src/policy/command-policy.ts)
- [src/resolution/config-store.ts](src/resolution/config-store.ts)
- [src/resolution/protocols/shared-core.md](src/resolution/protocols/shared-core.md)
- [src/tools/primitives.ts](src/tools/primitives.ts)
- [test/admin-resources.test.ts](test/admin-resources.test.ts)
- [test/agent-tools.test.ts](test/agent-tools.test.ts)
- [test/command-policy.test.ts](test/command-policy.test.ts)
- [test/harness-shared.test.ts](test/harness-shared.test.ts)
- [test/webui-model-allowlist.test.ts](test/webui-model-allowlist.test.ts)

</details>



The Scope Model and Resolution Service define how QM isolates data, configuration, and execution environments across organizational boundaries. Every interaction—whether a Slack message, Web UI turn, or background cron job—is resolved to a specific `ScopeId` [src/types.ts:1-20](). This resolution governs available workspace layers, egress policies, config stores, and command permissions.

## Scope Hierarchy & Identifiers

QM uses a hierarchical scope model to represent multi-tenancy and conversation contexts. A `ScopeId` encodes both the scope type and its unique value [src/types.ts:1-20]().

### Scope Types & Prefixes

| Scope Type | Prefix | Description |
| :--- | :--- | :--- |
| **Personal** | `personal:` | Private context for an individual user [test/agent-tools.test.ts:31](). |
| **Channel** | `channel:` | Shared context within a specific communication channel (e.g., Slack channel) [test/admin-resources.test.ts:66](). |
| **Team** | `team:` | Context shared across a specific team or workspace. |
| **Organization** | `org:` | The top-level boundary for an entire instance [test/admin-resources.test.ts:137](). |
| **Group** | `group:` | A custom collection of principals defined in the directory. |

Functions like `parseScopeId` and `scopeId` handle the parsing and serialization of these identifiers across the runtime [src/types.ts:21-21]().

Sources: [src/types.ts:1-21](), [test/agent-tools.test.ts:31](), [test/admin-resources.test.ts:66]()

## Resolution Service

The `ResolutionService` maps an incoming request (principal and conversation context) to a concrete `ScopeId` [src/core/orchestrator/types.ts:16-16](). 

### Mapping Logic & Flow
1. **Actor Identification**: The service extracts the `Principal` from the turn request.
2. **Context Extraction**: Inspects the `TurnOrigin` (e.g., direct message, thread, or web session).
3. **Scope Pinning**: If the conversation is already pinned to a scope, that scope is retrieved.
4. **Fallback**: Defaults to the actor's `personal:` scope if no broader context is matched.

```mermaid
graph TD
  subgraph "Natural Language Space"
    User["User sends message in Slack channel #engineering"]
  end

  subgraph "Code Entity Space"
    Orch["orchestrator.ts: runTurn()"]
    Res["ResolutionService.resolve()"]
    Scope["ScopeId (channel:C12345)"]
    
    Orch -->|1. Resolve Request| Res
    Res -->|2. Map Origin & Principal| Scope
    Scope -->|3. Establish Context| Orch
  end
```
Sources: [src/core/orchestrator/types.ts:16-16](), [src/core/orchestrator/types.ts:69-90]()

## Workspace Layers (RO/RW Mounts)

Workspaces are composed of layered filesystems that combine immutable base configurations with scope-mutable storage.

### Mount Composition
- **Read-Only (RO) Layers**: Global shared skills, policies, and base system templates.
- **Read-Write (RW) Layers**: Persistent storage bound to a specific `ScopeId`. Agent-generated file mutations or session outputs reside here.

When a sandbox boots for a given scope, backend handlers mount these layers to isolate the agent's filesystem modifications [src/tools/primitives.ts:3-20]().

Sources: [src/tools/primitives.ts:3-20]()

## Egress Policy Composition

External network access is governed by egress policies associated with the scope hierarchy. 

### Policy Resolution
1. **Org Policy**: The base allowlist defined at the organization level [src/resolution/config-store.ts:53-56]().
2. **Scope Overrides**: Tighter rules or exemptions applied at channel or team scopes [src/resolution/config-store.ts:53-56]().
3. **Effective Policy**: Composed dynamically during egress evaluation.

Sources: [src/resolution/config-store.ts:53-56]()

## Config Store & Scope Configuration

The `ScopedConfigStore` interface provides durable, scoped access to configuration values, souls, command policies, security postures, and egress rules [src/resolution/config-store.ts:153-198]().

### Key Operations on `ScopedConfigStore`
- `getCommandPolicy(id: ScopeId)` / `setCommandPolicy(id: ScopeId, policy)` [src/resolution/config-store.ts:165-166]()
- `getSecurityPosture(id: ScopeId)` / `setSecurityPosture(id: ScopeId, posture)` [src/resolution/config-store.ts:168-170]()
- `getEgress(id: ScopeId)` / `setEgress(id: ScopeId, policy)` [src/resolution/config-store.ts:176-177]()

Sources: [src/resolution/config-store.ts:153-198]()

## Command Policy & Inheritance

Command policies define which shell commands or tools require explicit approval, are allowed, or are denied [src/policy/command-policy.ts:1-24]().

### Inheritance and Composition Rules
- **Org Floor**: `defaultOrgPolicy()` defines baseline security rules (e.g., gating recursive deletes `rm -rf` and force pushes) [src/policy/command-policy.ts:5-23]().
- **Scope Tightening**: `composePolicy(orgFloor, scopePolicy)` combines the immutable org floor with scope-specific rules [src/policy/command-policy.ts:25-32]().
- **Evaluation**: `evaluateCommand(command, policy)` or `evaluateCommandWithLayer(command, policy, layer)` tests proposed shell executions against compiled safe regular expressions [src/policy/command-policy.ts:66-85](), [src/policy/command-policy.ts:133-138]().

```mermaid
graph TD
  subgraph "Natural Language Space"
    Agent["Agent attempts to execute 'rm -rf build'"]
  end

  subgraph "Code Entity Space"
    Eval["evaluateCommandWithLayer()"]
    Floor["defaultOrgPolicy()"]
    ScopePol["ScopedConfigStore.getCommandPolicy()"]
    Decision{"CommandDecision: require_approval"}

    Agent -->|Execute Command| Eval
    Floor -->|Org Floor Rules| Eval
    ScopePol -->|Scope Overrides| Eval
    Eval --> Decision
  end
```
Sources: [src/policy/command-policy.ts:1-32](), [src/policy/command-policy.ts:133-138](), [src/resolution/config-store.ts:165-166]()

---

# Page: ACL & Grant System

# ACL & Grant System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/acl/acl-store.ts](src/acl/acl-store.ts)
- [src/acl/postgres-grant-store.ts](src/acl/postgres-grant-store.ts)
- [src/api/app-skills.ts](src/api/app-skills.ts)
- [src/core/attachments.ts](src/core/attachments.ts)
- [src/core/image-downscale.ts](src/core/image-downscale.ts)
- [src/skills/skill-store.ts](src/skills/skill-store.ts)
- [test/file-sharing.test.ts](test/file-sharing.test.ts)
- [test/image-downscale.test.ts](test/image-downscale.test.ts)
- [test/postgres-grant-store.test.ts](test/postgres-grant-store.test.ts)
- [test/skill-grant-autoload.test.ts](test/skill-grant-autoload.test.ts)
- [test/skills-visible.test.ts](test/skills-visible.test.ts)

</details>



The Access Control List (ACL) subsystem in QM governs fine-grained permissions, capability delegations, and resource sharing across isolated scopes (personal spaces, channels, groups, and organizations). While identity services map actors to principals and scopes, the `AclStore` interface determines whether a given scope or principal is authorized to read, write, or manage shared assets such as files, skills, and deployments.

## AclStore Interface & Resource References

The core abstraction for permission management is defined by the `AclStore` interface [src/acl/acl-store.ts:37-77](). It operates on **Grants**, which link an owner scope, a resource reference, a grantee scope, a permission level (`read`, `write`, `admin`), and the principal who issued the grant.

Resources are identified using string references managed by `src/acl/resource-ref.ts`, encoding the target kind and unique identifier:
- `file:<fileArtifactId>`
- `skill:<skillId>`
- `deployment:<deployId>`
- `credential:<credId>`

### Key Interface Methods
| Method | Description |
| :--- | :--- |
| `grant(g: Grant, authoredBy?: string)` | Persists an access grant after verifying scope management rights [src/acl/acl-store.ts:38](). |
| `revoke(ownerScopeId, ref, granteeScopeId, revokedBy, authoredBy)` | Removes grants matching the owner, resource, and grantee [src/acl/acl-store.ts:39-45](). |
| `replaceGrantsIfCurrent(...)` | Atomic compare-and-swap replacement of all grants for a specific resource [src/acl/acl-store.ts:46-53](). |
| `handlesFor(scopeIds)` | Resolves file handles accessible to a given set of scopes [src/acl/acl-store.ts:54](). |
| `handlesForAudience(...)` | Resolves shared file handles for an audience of principals [src/acl/acl-store.ts:55-60](). |
| `sharedOfKindForAudience(...)` | Resolves non-file resources (e.g. skills) for a given audience [src/acl/acl-store.ts:69-75](). |

Sources: [src/acl/acl-store.ts:37-77](), [src/acl/resource-ref.ts:1-10]()

## Persistence Backends: Memory & Postgres

The ACL system supports an ephemeral in-memory persistence layer for testing alongside a production-grade PostgreSQL implementation in `src/acl/postgres-grant-store.ts` [src/acl/acl-store.ts:112-141](), [src/acl/postgres-grant-store.ts:15-144]().

The PostgreSQL backend utilizes transaction advisory locks (`pg_advisory_xact_lock`) keyed on resource hashes to serialize concurrent grant mutations and conditional updates [src/acl/postgres-grant-store.ts:67-142](). To optimize read throughput across worker instances without cache drift, `createPostgresGrantStore` tracks version changes via a database trigger (`acl_grants_bump`) on the `acl_grants` table, invalidating local query result caches only when the version counter increments [src/acl/postgres-grant-store.ts:33-66]().

### Diagram: Grant Persistence & Warm Cache Invalidation

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["createPostgresGrantStore()"]
        B["acl_grants_version Table"]
        C["acl_grants_bump Trigger"]
        D["GrantPersistence.all()"]
        E["Postgres DB Pool"]
    end

    D -- "Queries v" --> B
    B -- "Returns version token" --> D
    D -- "Matches local cache?" --> A
    C -- "Updates v on change" --> B
    E -- "Executes xact_lock" --> D
```
Sources: [src/acl/postgres-grant-store.ts:15-144]()

## Grant, Revoke & Scope Management Operations

Grants cannot be re-shared transitively. Before any grant or revocation is persisted, the `canManage` validator checks if the acting principal is authorized to alter permissions on the `ownerScopeId` [src/acl/acl-store.ts:147-152]():
1. **Personal Scopes**: Only the owner matching the personal scope reference (`ownerOf`) may grant or revoke [src/acl/acl-store.ts:27-30](), [src/acl/acl-store.ts:147-149]().
2. **Channel/Group Scopes**: Membership-managed scopes delegate authorization checks to the `ScopeManagement` callback configured in `AclStoreOptions` [src/acl/acl-store.ts:32-35](), [src/acl/acl-store.ts:150]().

### Diagram: Natural Language Space to Code Entity Space (Grant Flow)

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["Alice shares 'redline.md' with Bob"]
    end

    subgraph "Code Entity Space"
        P["Principal: person:U1"]
        G["Grant: ownerScopeId=personal:U1, ref=file:..., granteeScopeId=personal:U2"]
        AS["AclStore.grant()"]
        CM["canManage()"]
        GP["GrantPersistence.put()"]
    end

    NL --> P
    NL --> G
    P -- "invokes" --> AS
    AS -- "validates via" --> CM
    CM -- "authorized" --> GP
```
Sources: [src/acl/acl-store.ts:143-159](), [test/postgres-grant-store.test.ts:21-44]()

## Handle Resolution for Shared Files, Skills & Deployments

When agents or sessions reference shared resources, QM resolves them into working handles or materialized artifacts through specialized stores.

### File Handles
File grants are translated into `GrantedHandle` structures (`shared/<basename>`), exposing owner paths and permissions (`read` or `write`) inside the scope's virtual execution environment [src/acl/acl-store.ts:18-25](), [src/acl/acl-store.ts:181-184]().

### Skill Resolution & Shadowing
Skills stored in `SkillStore` can be shared via grants or exposed implicitly through scope hierarchies (e.g., organization-wide skills available to all users) [src/skills/skill-store.ts:80-96](). When an agent evaluates visible skills via `SkillStore.visibleFor()`, personal or scope-owned skills take precedence, shadowing same-named organization or granted skills while retaining the shadowed references in the `SkillResolution` payload [src/skills/skill-store.ts:70-73](), [src/skills/skill-store.ts:112-117]().

### Diagram: Natural Language Space to Code Entity Space (Skill Resolution)

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["Agent requests visible skills for Eric in Org"]
    end

    subgraph "Code Entity Space"
        SS["SkillStore.visibleFor(orderedScopes, granted)"]
        FS["publishedByScopeAndName()"]
        SR["SkillResolution { skill, shadowed }"]
        PG[("Backing DurableMap<Skill>")]
    end

    NL --> SS
    SS -- "reads backing store" --> PG
    PG -- "returns raw skills" --> FS
    FS -- "resolves precedence & shadowing" --> SR
```
Sources: [src/skills/skill-store.ts:70-117](), [test/skill-grant-autoload.test.ts:72-114]()

## Scope Membership & Entitlement Checks

Audience-based lookups (`handlesForAudience`, `sharedOfKindForAudience`) evaluate whether a collection of principals is entitled to access a resource. Using the entitlement function `principalEntitledToScope`, the system verifies membership across nested scope layers:
- **Direct Scope Match**: The principal's session or personal scope matches the grantee scope [src/acl/acl-store.ts:187-188]().
- **Organization / Team Inheritance**: Entitlement checks validate whether the principal belongs to the team or organization owning the target scope [src/acl/acl-store.ts:185-188]().

Sources: [src/acl/acl-store.ts:185-210](), [src/resolution/context-filter.ts:1-25]()

---

# Page: Directory & Identity

# Directory & Identity

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/screenshots/cron-settings-footer.png](docs/screenshots/cron-settings-footer.png)
- [src/api/routes/directory.ts](src/api/routes/directory.ts)
- [src/cron/scheduler.ts](src/cron/scheduler.ts)
- [src/directory/directory-store.ts](src/directory/directory-store.ts)
- [src/directory/postgres-directory-store.ts](src/directory/postgres-directory-store.ts)
- [src/slack/directory.ts](src/slack/directory.ts)
- [src/triggers/run-trigger.ts](src/triggers/run-trigger.ts)
- [test/cron-scheduler.test.ts](test/cron-scheduler.test.ts)
- [test/directory-resolve.test.ts](test/directory-resolve.test.ts)
- [test/directory-store.test.ts](test/directory-store.test.ts)
- [test/postgres-directory-store.test.ts](test/postgres-directory-store.test.ts)
- [test/trigger-consent.test.ts](test/trigger-consent.test.ts)
- [test/visibility.test.ts](test/visibility.test.ts)

</details>



The Directory and Identity systems in QM manage the mapping between external platforms (such as Slack) and internal principals. They handle the persistence, resolution, and membership tracking of members, channels, and groups, while enforcing strict visibility rules across organizational boundaries.

**Sources:**
- `src/directory/directory-store.ts:1-77` ()
- `src/identity/identity-service.ts:1-20` ()

---

## Principal Types & Identity Mapping

QM models actors and targets using a structured principal schema (`PrincipalType`). Principal records are maintained in the directory and resolved during event ingestion and turn dispatch.

| Principal Type | Description | Code Reference |
| :--- | :--- | :--- |
| `internal` | Standard team member or active bot principal. | `[src/directory/directory-store.ts:7-7]()` |
| `guest` | External or restricted user (unaddressable for direct actions). | `[test/directory-store.test.ts:51-56]()` |
| `channel` | A public or private conversation channel. | `[src/directory/directory-store.ts:11-16]()` |
| `group` | A multi-party direct message (MPIM) or custom group. | `[src/directory/directory-store.ts:23-26]()` |

### Slack Identity Mapping & Mention Handles
When requests or events originate from Slack, identities are mapped using `slackId` attributes or via Slack-ID-shaped principal identifiers matching `/^[UW][A-Z0-9]{8,}$/`. The directory resolution API recovers and injects the proper mention handle (`slackId`) so agents can correctly `@-mention` teammates [src/api/routes/directory.ts:134-148](), [test/directory-resolve.test.ts:54-67]().

**Sources:**
- `src/directory/directory-store.ts:4-9` ()
- `src/api/routes/directory.ts:134-148` ()
- `test/directory-resolve.test.ts:54-67` ()

---

## DirectoryStore & Persistence Backends

The `DirectoryStore` interface abstracts the storage layer for organization rosters, channel mappings, and group memberships. QM provides an in-memory implementation for testing (`createDirectoryStore`) and a production-grade Postgres implementation (`createPostgresDirectoryStore`) backed by schema migrations and expression indexes [src/directory/directory-store.ts:44-77](), [src/directory/postgres-directory-store.ts:17-185]().

### Data Flow: Natural Language to Code Entity Resolution
When an agent or tool resolves a human-readable name (e.g., `"Alice"`), the request flows through the API routing layer into the `DirectoryStore` matching engine.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["User says '@alice' or 'Alice'"]
    end

    subgraph "Code Entity Space"
        API["directoryRoutes: resolveDirectory\nsrc/api/routes/directory.ts"]
        Store["DirectoryStore.resolve\nsrc/directory/directory-store.ts"]
        PG["PostgresDirectoryStore\nsrc/directory/postgres-directory-store.ts"]

        NL -- "HTTP GET /v1/directory/resolve?q=alice" --> API
        API -- "app.resolveRecipient(q)" --> Store
        Store -- "SQL Index Query (display_name_lc)" --> PG
        PG -- "RecipientResolution (one | ambiguous | none)" --> Store
        Store -- "Matches with slackId" --> API
    end
```

**Sources:**
- `src/directory/directory-store.ts:53-57` ()
- `src/api/routes/directory.ts:135-148` ()
- `src/directory/postgres-directory-store.ts:26-30` ()

**Sources:**
- `src/directory/directory-store.ts:44-77` ()
- `src/directory/postgres-directory-store.ts:17-185` ()

---

## Visibility & Resolution Service

Visibility rules dictate whether an actor can read or interact with a specific channel, group, or personal scope. The visibility engine (`isVisible`) checks membership maps and channel privacy flags [src/triggers/run-trigger.ts:159-170]().

### Visibility Check Sequence
Trigger execution and scheduled cron runs verify actor visibility against the directory before allowing a turn to proceed or a message to be delivered [src/triggers/run-trigger.ts:127-157]().

```mermaid
sequenceDiagram
    participant T as runTrigger\nsrc/triggers/run-trigger.ts
    participant V as isVisible\nsrc/directory/visibility.ts
    participant D as DirectoryStore\nsrc/directory/directory-store.ts

    T->>V: isVisible(directory, actorId, targetRef)
    alt Channel Target
        V->>D: channelPrivacy(channelId)
        D-->>V: isPrivate boolean
        alt Private Channel
            V->>D: channelMember(channelId, actorId)
            D-->>V: boolean
        end
    else Group Target
        V->>D: groupMembership(groupId, actorId)
        D-->>V: boolean
    end
    V-->>T: boolean (allowed / denied)
```

**Sources:**
- `src/triggers/run-trigger.ts:127-170` ()
- `src/directory/visibility.ts:1-20` ()

**Sources:**
- `src/triggers/run-trigger.ts:127-170` ()

---

## Directory API & Slack Synchronization

Core directory state is synchronized from external connectors (such as the Slack plugin) via administrative and source-authenticated endpoints.

| Route | Method | Purpose |
| :--- | :--- | :--- |
| `/v1/directory` | `POST` | Bulk upsert of members, channels, and group memberships [src/api/routes/directory.ts:29-127]() |
| `/v1/directory/meta` | `GET` | Retrieve directory metadata and workspace URLs [src/api/routes/directory.ts:129-132]() |
| `/v1/directory/resolve` | `GET` | Resolve recipient name queries to principal records and `slackId` handles [src/api/routes/directory.ts:135-148]() |
| `/v1/principals/:id/deactivate` | `POST` | Deactivate an identity principal [src/api/routes/directory.ts:9-17]() |

**Sources:**
- `src/api/routes/directory.ts:1-157` ()

---

# Page: Security Model

# Security Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/connectors/background-exec-broker.ts](src/connectors/background-exec-broker.ts)
- [src/core/orchestrator.ts](src/core/orchestrator.ts)
- [src/harness/mock-harness.ts](src/harness/mock-harness.ts)
- [src/processes/process-registry.ts](src/processes/process-registry.ts)
- [src/security/security-posture.ts](src/security/security-posture.ts)
- [test/background-exec-broker.test.ts](test/background-exec-broker.test.ts)
- [test/orchestrator.test.ts](test/orchestrator.test.ts)
- [test/security-posture.test.ts](test/security-posture.test.ts)

</details>



The QM security model is designed to isolate data and activity by scope (person, channel, team, or organization), ensuring that the agent acts as a proxy for the authenticated user while maintaining a robust audit trail. Security is enforced through a combination of posture-based gating, short-lived capability tokens, and egress proxying [src/security/security-posture.ts:1-22]().

The model follows a durable-by-default and audited-by-design philosophy. While the agent operates in an isolated sandbox, the core runtime enforces identity, scope, and deterministic effect gates to prevent unauthorized cross-scope access [src/core/orchestrator.ts:70-78]().

Sources: [src/security/security-posture.ts:1-22](), [src/core/orchestrator.ts:70-78]()

## Security Postures & Content Screening

QM implements three distinct security postures (`dangerous`, `auto`, `strict`) that govern how the agent interacts with tools and external data [src/security/security-posture.ts:1-18](). These postures are set at the organization level and can be tightened (but not loosened) across narrower scopes [src/security/security-posture.ts:36-39]().

*   **Strict**: Every tool call requires explicit human approval [src/security/security-posture.ts:17]().
*   **Auto (Default)**: Uses a `SecurityScreener` to classify provenance-labeled external data and tool results before they reach the model [src/security/security-posture.ts:16]().
*   **Dangerous**: Disables content screening and pauses between tool calls [src/security/security-posture.ts:15]().

For details, see [Security Postures & Content Screening](#4.1).

### Posture and Policy Logic
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    A["UserInputOrToolResult"] --> B["SecurityScreener"]
    end

    subgraph "CodeEntitySpace"
    B --> C["resolveSecurityPolicy(posture: SecurityPosture)"]
    C --> D["composeSecurityPosture(orgFloor, scope)"]
    D --> E["src/security/security-posture.ts"]
    end
```
Sources: [src/security/security-posture.ts:1-39]()

## Capability Tokens & Source Auth

Authentication within QM relies on short-lived, signed capability tokens rather than long-lived secrets [src/core/orchestrator.ts:70-78](). These tokens are minted for specific audiences (e.g., `CONTROL_PLANE_AUD`, `EGRESS_PROXY_AUD`) and are verified at every service boundary [src/core/orchestrator.ts:70-78]().

*   **Token Minting**: Handled by `mintCapabilityToken` in `src/auth/capability-token.ts`, which generates tokens with specific TTLs and claims [src/core/orchestrator.ts:70-78]().
*   **Source Authentication**: Plugin-to-core communication is signed to ensure that requests originate from trusted components.

For details, see [Capability Tokens & Source Auth](#4.2).

### Token Minting Architecture
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    A["ClientRequest"] --> B["CapabilityTokenGeneration"]
    end

    subgraph "CodeEntitySpace"
    B --> C["mintCapabilityToken"]
    C --> D["src/auth/capability-token.ts"]
    D --> E["src/core/orchestrator.ts"]
    end
```
Sources: [src/core/orchestrator.ts:70-78]()

| Entity | Role | File Reference |
| :--- | :--- | :--- |
| `mintCapabilityToken` | Generates short-lived signed JWTs | [src/core/orchestrator.ts:70-78]() |
| `ResolvedSecurityPolicy` | Policy configuration for postures | [src/security/security-posture.ts:9-12]() |

Sources: [src/security/security-posture.ts:9-12](), [src/core/orchestrator.ts:70-78]()

## Egress Proxy & Audit

To prevent data exfiltration and ensure compliance, QM routes sandbox network traffic through an egress proxy [src/core/orchestrator.ts:70-78](). This proxy enforces allowlists and blocks metadata IP addresses to prevent SSRF.

*   **Enforcement**: Intercepts traffic and validates against per-scope egress policies.
*   **Audit Sink**: Egress requests are logged for complete auditing history.

For details, see [Egress Proxy & Audit](#4.3).

### Egress Flow Architecture
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
    SBX["SandboxNetworkTraffic"] --> PROXY["EgressProxy"]
    end

    subgraph "CodeEntitySpace"
    PROXY --> CORE["src/core/orchestrator.ts"]
    CORE --> DB["Postgres / DurableMap"]
    end
```
Sources: [src/core/orchestrator.ts:70-78]()

## Known Limitations

*   **Command Policy Bypassing**: Complex or obfuscated command structures may require careful review.
*   **Sandbox Credentials**: Materialized credentials inside the sandbox are accessible to running processes.
*   **Admin Privileges**: Organization admins have read access to transcripts and memory scopes.

Sources: [src/security/security-posture.ts:1-39]()

---

# Page: Security Postures & Content Screening

# Security Postures & Content Screening

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/connectors/background-exec-broker.ts](src/connectors/background-exec-broker.ts)
- [src/core/orchestrator.ts](src/core/orchestrator.ts)
- [src/harness/mock-harness.ts](src/harness/mock-harness.ts)
- [src/policy/command-policy.ts](src/policy/command-policy.ts)
- [src/processes/process-registry.ts](src/processes/process-registry.ts)
- [src/security/security-posture.ts](src/security/security-posture.ts)
- [test/background-exec-broker.test.ts](test/background-exec-broker.test.ts)
- [test/command-policy.test.ts](test/command-policy.test.ts)
- [test/orchestrator.test.ts](test/orchestrator.test.ts)
- [test/security-posture.test.ts](test/security-posture.test.ts)

</details>



This page details QM's security postures (`strict`, `auto`, `dangerous`), how they compose across organizational and scope boundaries, the security screener implementation, inbound external data screening, and the predeclared command policy enforcement engine.

## Security Postures & Policy Resolution

QM defines three security postures that govern agent runtime behavior: `dangerous`, `auto`, and `strict`. These map directly to resolved policy rules governing inbound data screening and tool approval behavior.

The posture behaviors are defined and resolved via `resolveSecurityPolicy` in `[src/security/security-posture.ts:20-22]()`:
*   **`dangerous`**: Inbound screening is set to `"off"`, and tool approvals are set to `"none"` `[src/security/security-posture.ts:14-18]()`.
*   **`auto`**: Inbound screening is set to `"external"`, and tool approvals are set to `"none"` `[src/security/security-posture.ts:14-18]`.
*   **`strict`**: Inbound screening is set to `"off"` (since strict forces explicit human approval for all tools anyway), and tool approvals are set to `"all"` `[src/security/security-posture.ts:14-18]()`.

Scope-level postures are validated using `parseSecurityPosture` `[src/security/security-posture.ts:30-34]()`, which normalizes input strings against `SECURITY_POSTURES` `[src/security/security-posture.ts:3-4]()`.

Sources:
* [src/security/security-posture.ts:3-34]()
* [test/security-posture.test.ts:23-50]()

## Posture Composition Across Organization and Scope

Postures compose hierarchically from the organization level to finer-grained scopes (such as personal or channel scopes) using `composeSecurityPosture` `[src/security/security-posture.ts:36-39]()`. 

The composition mechanism relies on a strict posture ranking defined by `POSTURE_RANK` (`dangerous: 0`, `auto: 1`, `strict: 2`) `[src/security/security-posture.ts:24-28]()`. A narrower scope may tighten (e.g., promote `auto` to `strict`) but cannot weaken an organization floor (`orgFloor`), ensuring that baseline security standards are immutable by lower-privilege scope modifications `[src/security/security-posture.ts:36-39]()`.

```mermaid
graph TD
    "parseSecurityPosture"["parseSecurityPosture(value)"] --> "composeSecurityPosture"["composeSecurityPosture(orgFloor, scope)"]
    "POSTURE_RANK"["POSTURE_RANK map"] --> "composeSecurityPosture"
    "composeSecurityPosture" --> "resolveSecurityPolicy"["resolveSecurityPolicy(posture)"]
    "resolveSecurityPolicy" --> "ResolvedSecurityPolicy"["ResolvedSecurityPolicy { inboundScreening, toolApprovals }"]

    subgraph "Code Entities"
        "parseSecurityPosture"
        "composeSecurityPosture"
        "POSTURE_RANK"
        "resolveSecurityPolicy"
        "ResolvedSecurityPolicy"
    end
```
Sources:
* [src/security/security-posture.ts:20-39]()
* [test/security-posture.test.ts:30-35]()

## The Security Screener & Inbound Screening

In `auto` posture, untrusted external data, tool outputs, attachments, and overheard conversation chunks pass through the security screener before entering the model context. 

The security screener system prompt is constructed via `securityScreenSystemPrompt` using `DEFAULT_SECURITY_SCREEN_RUBRIC` `[src/security/security-posture.ts:47-54]()`. Payloads are extracted and deduplicated from turn inputs using `securityScreenPayload` `[src/security/security-posture.ts:81-85]()`.

Tool outputs are categorized by provenance using `toolResultProvenance` (`internal`, `workspace`, or `external`) `[src/security/security-posture.ts:81-113]`. Only external tool results and untrusted inbound messages undergo active classifier evaluation. If the screener is unavailable, entries fall back to an unscreened state with a prepended notice generated by `unscreenedNotice` (`UNSCREENED_PREFIX`) `[src/security/security-posture.ts:115-120]()`.

```mermaid
graph TD
    "TurnInput"["Turn Request / External Data"] --> "securityScreenPayload"["securityScreenPayload()"]
    "toolResultProvenance"["toolResultProvenance(tool)"] --> "Evaluator"["Screener Evaluation"]
    "securityScreenPayload" --> "securityScreenSystemPrompt"["securityScreenSystemPrompt()"]
    "securityScreenSystemPrompt" --> "LLMSecurityModel"["Classifier Model Call"]
    "LLMSecurityModel" --> "parseSecurityScreenVerdict"["parseSecurityScreenVerdict()"]
    "parseSecurityScreenVerdict" --> "Verdict"["SecurityScreenVerdict { decision, reason }"]

    subgraph "Code Entities"
        "securityScreenPayload"
        "toolResultProvenance"
        "securityScreenSystemPrompt"
        "parseSecurityScreenVerdict"
    end
```
Sources:
* [src/security/security-posture.ts:43-120]()
* [test/security-posture.test.ts:64-157]()

## Predeclared Command Policy

The predeclared command policy layer acts as a defense-in-depth mechanism against destructive shell commands (such as recursive deletes or force pushes) and ambient authentication bypasses `[src/policy/command-policy.ts:5-19]()`.

### Command Policy Resolution & Evaluation
*   `defaultOrgPolicy()` returns the baseline organizational rules (`ORG_FLOOR_RULES`), including gates on `rm -rf`, `git push --force`, destructive SQL drops, and pipe-to-shell patterns `[src/policy/command-policy.ts:5-23]()`.
*   `composePolicy(orgFloor, scope)` merges organizational floor rules with scope-specific overrides `[src/policy/command-policy.ts:25-32]()`.
*   `parseCommandPolicy(input)` validates raw policy configurations, enforcing valid JSON schemas, modes (`denylist` or `allowlist`), and safe regular expressions compiled via `compileSafeRegex` `[src/policy/command-policy.ts:34-64]()`.
*   `scannableCommand(command)` unwraps nested command substitutions, ANSI-C escapes, and non-interpreter heredocs to normalize shell text prior to regex matching `[src/policy/command-policy.ts:66-85]()`.
*   `evaluateCommand(command, policy)` and `evaluateCommandWithLayer(command, policy, layer)` scan commands against rule patterns, returning a `CommandEvaluation` containing a decision (`allow`, `deny`, or `require_approval`), matching reasons, and approval keys `[src/policy/command-policy.ts:133-138]()`.

```mermaid
graph TD
    "CommandInput"["Raw Shell Command string"] --> "scannableCommand"["scannableCommand(command)"]
    "scannableCommand" --> "evaluateCommand"["evaluateCommand(command, policy)"]
    "defaultOrgPolicy"["defaultOrgPolicy()"] --> "composePolicy"["composePolicy(orgFloor, scope)"]
    "parseCommandPolicy"["parseCommandPolicy(input)" ] --> "composePolicy"
    "composePolicy" --> "evaluateCommand"
    "evaluateCommand" --> "CommandEvaluation"["CommandEvaluation { decision, reason, approvalKey }"]

    subgraph "Code Entities"
        "scannableCommand"
        "evaluateCommand"
        "defaultOrgPolicy"
        "composePolicy"
        "parseCommandPolicy"
        "CommandEvaluation"
    end
```
Sources:
* [src/policy/command-policy.ts:5-168]()
* [test/command-policy.test.ts:13-178]()

---

# Page: Capability Tokens & Source Auth

# Capability Tokens & Source Auth

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codex/skills/deploy-qm/references/porter.md](.codex/skills/deploy-qm/references/porter.md)
- [cli/templates/deployment/references/porter.md](cli/templates/deployment/references/porter.md)
- [cli/test/package.test.ts](cli/test/package.test.ts)
- [plugins/chassis/src/claims.ts](plugins/chassis/src/claims.ts)
- [plugins/portal/src/session.ts](plugins/portal/src/session.ts)
- [porter/apps/egress-proxy.yaml](porter/apps/egress-proxy.yaml)
- [scripts/monitor-smoke.ts](scripts/monitor-smoke.ts)
- [src/api/routes/egress-audit.ts](src/api/routes/egress-audit.ts)
- [src/auth/capability-token.ts](src/auth/capability-token.ts)
- [src/auth/signed-token.ts](src/auth/signed-token.ts)
- [src/monitors/monitor-broker.ts](src/monitors/monitor-broker.ts)
- [test/deployment-skill.test.ts](test/deployment-skill.test.ts)
- [test/monitor-broker.test.ts](test/monitor-broker.test.ts)
- [test/signed-token.test.ts](test/signed-token.test.ts)

</details>



This page details how short-lived capability tokens are minted, verified, and utilized within QM, focusing on the `src/auth/signed-token.ts` [src/auth/signed-token.ts:1-57]() and `src/auth/capability-token.ts` [src/auth/capability-token.ts:1-115]() modules. It covers the underlying cryptographic signing primitives, audience constants, token claims structures, and source-auth signing mechanisms used for inter-service and plugin↔core calls via `plugins/chassis/src/claims.ts` [plugins/chassis/src/claims.ts:1-63]().

---

## Signed Payload Foundation

At the lowest level, capability tokens and signed payloads are managed by `src/auth/signed-token.ts` [src/auth/signed-token.ts:1-57](). QM relies on compact JSON Web Signatures (JWS) using the `jose` library with `HS256` HMAC algorithms, alongside backward compatibility for legacy signature wire formats.

Key functions in `src/auth/signed-token.ts` [src/auth/signed-token.ts:1-58] include:
- `signingKeyId(secret: string)`: Computes an 8-character `base64url` key identifier (`kid`) derived by hashing the signing secret with the string `"qm-signing-key-id"` [src/auth/signed-token.ts:8-10]().
- `mintSignedPayload(value: unknown, secret: string)`: Encodes an arbitrary JSON value as a compact JWS signed with `HS256` and the derived key identifier [src/auth/signed-token.ts:12-16]().
- `verifySignedPayload(token: string, secret: string | string[])`: Verifies tokens against single secrets or an ordered candidate array (supporting key rotation). It automatically handles 3-part compact JWS tokens via `compactVerify` as well as legacy HMAC wire formats (`verifyLegacyPayload`) [src/auth/signed-token.ts:18-57]().

```mermaid
graph TD
    subgraph "Signed Token Flow (src/auth/signed-token.ts)"
        M["mintSignedPayload(value, secret)"] -->|Uses CompactSign| J["Compact JWS (HS256, kid)"]
        J --> V["verifySignedPayload(token, secrets)"]
        V -->|Decodes Protected Header| K["decodeProtectedHeader(token)"]
        K -->|Matches kid & Secret| R["Verified JSON Payload"]
    end
```

Sources:
* [src/auth/signed-token.ts:1-57]()
* [test/signed-token.test.ts:1-82]()

---

## Capability Tokens & Audience Constants

Capability tokens wrap signed payloads with specific claims governing time-to-live, actor identity, scope boundaries, and allowed execution domains. They are defined and validated in `src/auth/capability-token.ts` [src/auth/capability-token.ts:1-115]().

### TTL Constants and Audience Constants

Capability tokens typically have a short lifetime, whereas deployment credentials persist longer [src/auth/capability-token.ts:5-6]():
- `CAPABILITY_TTL_MS`: `60 * 60_000` (1 hour) [src/auth/capability-token.ts:5]()
- `DEPLOYMENT_CREDENTIAL_TTL_MS`: `10 * 365 * 24 * 60 * 60_000` (10 years) [src/auth/capability-token.ts:6]()

The module establishes strict audience constants to isolate tokens across subsystem boundaries [src/auth/capability-token.ts:8-13]():
- `CONTROL_PLANE_AUD` ("control-plane") [src/auth/capability-token.ts:8]()
- `OAUTH_CONSENT_AUD` ("oauth-consent") [src/auth/capability-token.ts:9]()
- `CREDENTIAL_BROKER_AUD` ("credential-broker") [src/auth/capability-token.ts:10]()
- `EGRESS_PROXY_AUD` ("egress-proxy") [src/auth/capability-token.ts:11]()
- `BLOB_TRANSFER_AUD` ("blob-transfer") [src/auth/capability-token.ts:12]()
- `SECRET_DROP_AUD` ("secret-drop") [src/auth/capability-token.ts:13]()

### Capability Claims Interface

The `CapabilityClaims` type defines the payload structure enforced during token minting and verification [src/auth/capability-token.ts:22-48]():
```typescript
export interface CapabilityClaims {
  actorId: string;
  aud?: string;
  scopeId: ScopeId;
  scopeVersion?: string;
  timezone?: string;
  destination?: Destination;
  destinations?: CandidateDestination[];
  defaultDestinationKey?: string;
  credentials?: string[];
  members?: Principal[];
  keychainMembers?: Principal[];
  privateScope?: boolean;
  egress?: EgressPolicy;
  blob?: BlobGrant;
  drop?: string;
  memory?: { write?: ScopeId; orgWrite?: ScopeId; read: ScopeId[] };
  liveActor?: boolean;
  runId?: string;
  deployment?: string;
  botActor?: boolean;
  liveAuthor?: boolean;
  triggered?: boolean;
  grants?: string[];
  threadRef?: string;
  exp: number;
}
```[src/auth/capability-token.ts:22-48]()

Functions like `mintCapabilityToken` and `verifyCapabilityToken` ensure that incoming tokens contain mandatory fields (`actorId`, `scopeId`, `exp`) and pass format checks (such as timezone validation via `isValidCapabilityTimezone`) before granting access [src/auth/capability-token.ts:50-99]().

```mermaid
graph TD
    subgraph "Capability Verification (src/auth/capability-token.ts)"
        T["Incoming Token String"] --> VSP["verifySignedPayload(token, secret)"]
        VSP --> VCT["verifyCapabilityToken(token, secret, now)"]
        VCT -->|Checks Actor, Scope, Exp, Timezone| OK["Valid CapabilityClaims"]
    end
```

Sources:
* [src/auth/capability-token.ts:1-115]()

---

## Portal Identity & Source-Auth Signing for Plugin↔Core Calls

Interactions between plugins (such as the Web UI, Slack plugin, or portal services) and the core service rely on source-auth signing and single-use claim validation managed by the chassis package (`plugins/chassis/src/claims.ts`) [plugins/chassis/src/claims.ts:1-63]().

### Claim Store & Single-Use Operations

The `ClaimStore` interface facilitates operations such as single-use token claiming and rate-limiting buckets across core boundaries over HTTP endpoints like `/v1/auth/broker/claim` [plugins/chassis/src/claims.ts:5-10]().

```typescript
export interface ClaimStore {
  claimFirst(ids: readonly string[], expiresAtMs: number): Promise<string | null>;
}
```[plugins/chassis/src/claims.ts:5-7]()

The `coreClaimStore` factory function signs outgoing requests using helper utilities (`withSourceAuthNonce`, `signedHeaders`) to authenticate plugin instances against the core [plugins/chassis/src/claims.ts:14-25]().

```mermaid
sequenceDiagram
    participant P as Plugin Chassis (plugins/chassis)
    participant C as Core Claim Endpoint (/v1/auth/broker/claim)

    P->>P: withSourceAuthNonce & signedHeaders()
    P->>C: POST /v1/auth/broker/claim (signed headers, body: ids, expiresAtMs)
    C-->>P: HTTP 200 OK / { claimed: string | null }
    alt Claim Successful
        P->>P: Proceed with Action
    else Claim Refused / Unavailable
        P->>P: Throw ClaimStoreUnavailableError (Fail Closed)
    end
```

Sources:
* [plugins/chassis/src/claims.ts:1-63]()

---

# Page: Egress Proxy & Audit

# Egress Proxy & Audit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deploy/egress-proxy/Dockerfile](deploy/egress-proxy/Dockerfile)
- [deploy/egress-proxy/envoy.yaml](deploy/egress-proxy/envoy.yaml)
- [deploy/egress-proxy/fly.toml](deploy/egress-proxy/fly.toml)
- [docs/screenshots/admin-errors-pagination.png](docs/screenshots/admin-errors-pagination.png)
- [plugins/admin/public/index.html](plugins/admin/public/index.html)
- [plugins/admin/test/default-view.test.ts](plugins/admin/test/default-view.test.ts)
- [plugins/admin/test/errors-view.test.ts](plugins/admin/test/errors-view.test.ts)
- [plugins/admin/test/history-urls.test.ts](plugins/admin/test/history-urls.test.ts)
- [src/admin/error-log.ts](src/admin/error-log.ts)
- [src/admin/scoped-event-sink.ts](src/admin/scoped-event-sink.ts)
- [src/api/routes/admin/observability.ts](src/api/routes/admin/observability.ts)
- [src/egress-authz-main.ts](src/egress-authz-main.ts)
- [test/admin-observability.test.ts](test/admin-observability.test.ts)
- [test/egress-authz.test.ts](test/egress-authz.test.ts)
- [test/postgres-error-log.test.ts](test/postgres-error-log.test.ts)
- [test/scoped-event-sink.test.ts](test/scoped-event-sink.test.ts)

</details>



This page details QM's standalone egress authorization process, focusing on how external network access is controlled and audited. It covers the standalone egress authorization service (`src/egress-authz-main.ts`), allowlist and denylist enforcement, blocking of link-local and metadata IPs, capability token authentication (`EGRESS_PROXY_AUD`), the egress audit sink, and per-scope egress policies.

## Egress Authorization Process

QM employs a dedicated egress authorization process, implemented in `src/egress-authz-main.ts`, to mediate all outbound network requests originating from sandboxed environments. This process acts as a gatekeeper via an HTTP proxy server created by `buildEgressAuthzServer()`, ensuring that all egress traffic adheres to predefined security policies before being allowed to leave the system [src/egress-authz-main.ts:125-172]().

Requests arrive with proxy authorization headers, which are parsed by `tokenFromRequest()` and validated against capability tokens using `verifyCapabilityToken()` with the `EGRESS_PROXY_AUD` audience constant [src/egress-authz-main.ts:51-63,90-94]().

### Egress Authorization Data Flow & Code Entities

```mermaid
graph TD
    Sandbox["SandboxProcess"] -->|HTTPRequest| ProxyServer["buildEgressAuthzServer()"]
    ProxyServer --> ExtractToken["tokenFromRequest()"]
    ExtractToken --> VerifyClaims["verifyCapabilityToken()"]
    VerifyClaims --> DecideFn["decide()"]
    DecideFn --> HostCheck["isAlwaysBlockedHost()"]
    DecideFn --> PolicyCheck["egressDecision()"]
    DecideFn --> IpCheck["isBlockedDestinationIp()"]
    DecideFn --> AuditRecord["audit.record()"]
    AuditRecord --> Allowed["HTTP 200 & x-egress-upstream-address"]
    AuditRecord --> Denied["HTTP 403 Forbidden"]
```
**Diagram 1: Egress Authorization Architecture and Code Flow**

Sources:
* [src/egress-authz-main.ts:51-172]()
* [src/auth/capability-token.ts]()

## IP/Domain Allowlist & Denylist Enforcement

Outbound host connections are validated against the scope's effective egress policy. The decision logic evaluates hostnames and resolved IP addresses using policy rules [src/egress-authz-main.ts:96-123]().

Host-level matching and domain allow/denylists are evaluated via `egressDecision()` and `hostMatches()` from `src/resolution/egress-policy.ts`. If a host passes name-based allowlists, the proxy performs a DNS lookup via `deps.lookup` and verifies that none of the resolved IP addresses violate private network restrictions or explicit denylists [src/egress-authz-main.ts:101-123]().

Sources:
* [src/egress-authz-main.ts:96-123]()
* [src/resolution/egress-policy.ts]()

## Link-Local and Metadata IP Blocking

To prevent container environments or sandboxed workers from exfiltrating cloud credentials or probing internal infrastructure, QM enforces hardcoded blocks on link-local ranges, loopbacks, and cloud metadata endpoints [src/egress-authz-main.ts:19-49]().

The function `isBlockedDestinationIp()` checks target IP addresses against a pre-configured `BlockList` containing:
* Link-local IPv4 `169.254.0.0/16` and IPv6 `fe80::/10` [src/egress-authz-main.ts:21-23]()
* Loopback and unspecified addresses (`127.0.0.0/8`, `0.0.0.0/8`, `::1`, `::`) [src/egress-authz-main.ts:25-28]()
* Cloud provider metadata domains (`metadata.google.internal`, `metadata.goog`) checked via `isAlwaysBlockedHost()` [src/egress-authz-main.ts:41-49]()

### Destination Blocking Flow

```mermaid
graph TD
    TargetHost["hostFromAuthority()"] --> CheckMetadata["isAlwaysBlockedHost()"]
    CheckMetadata -->|Blocked| Deny1["Verdict: Denied"]
    CheckMetadata -->|Passed| ResolveIP["lookup(host)"]
    ResolveIP --> CheckIP["isBlockedDestinationIp()"]
    CheckIP -->|Matched Subnet| Deny2["Verdict: Denied"]
    CheckIP -->|Clean IP| Allow["Verdict: Ok"]
```
**Diagram 2: Destination IP and Metadata Blocking Pipeline**

Sources:
* [src/egress-authz-main.ts:30-49]()

## Egress Audit Sink

All egress determinations are recorded via the egress audit recorder (`EgressAuditRecorder`), which pushes events to the audit sink implementation [src/egress-authz-main.ts:145-152](). 

Records capture operational telemetry including:
* Originating `source` ("proxy") [src/egress-authz-main.ts:146]()
* Requested destination `host` [src/egress-authz-main.ts:147]()
* Boolean `allowed` status and granular `verdict` [src/egress-authz-main.ts:148-149]()
* Associated `scopeLabel` (typed as `ScopeId`) and `principalId` [src/egress-authz-main.ts:150-151]()

Persistent backing is provided via PostgreSQL or memory-backed scoped event sinks [src/admin/egress-audit-sink.ts]().

Sources:
* [src/egress-authz-main.ts:145-155]()
* [src/admin/egress-audit-sink.ts]()

## Per-Scope Egress Policy Resolution

Egress policies are structured per scope. When a request traverses the egress proxy, its capability token provides the `egress` policy object embedded within the claims [src/egress-authz-main.ts:140-141]().

If no token is provided, the proxy falls back to `deps.tokenless` configuration (defaulting to strict denial (`DENY_ALL`), or `OPEN` in specific test/development postures) [src/egress-authz-main.ts:142](). Resolution of scopes and policy inheritance across personal, channel, team, and organization layers are handled prior to token issuance by `ResolutionService` [src/resolution/resolution.ts]().

Sources:
* [src/egress-authz-main.ts:138-143]()
* [src/resolution/resolution.ts]()

---

# Page: HTTP API

# HTTP API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/routes/projects.ts](src/api/routes/projects.ts)
- [src/api/server.ts](src/api/server.ts)
- [test/agent-api-discovery.test.ts](test/agent-api-discovery.test.ts)
- [test/agent-conversations-route.test.ts](test/agent-conversations-route.test.ts)
- [test/agent-deployment-fetch.test.ts](test/agent-deployment-fetch.test.ts)
- [test/session-store.test.ts](test/session-store.test.ts)

</details>



This page provides an overview of the Fastify HTTP server and the API surface exposed by the QM core (`src/api/server.ts`) [src/api/server.ts:1-10](). The core HTTP API serves as the backbone for communication across QM plugins (Web UI, Admin, Portal) and agent-authored apps. 

As a parent page, this document outlines the high-level architecture and subsystem organization. For specific implementation details, refer to the following child pages:
- [API Server & Route Structure](#5.1) — Fastify server creation, route tables, user vs. admin separation, and shared middleware.
- [Key API Route Groups](#5.2) — Major route modules including turns, sessions, projects, skills, deployments, and connectors.
- [Agent-Facing App API & Surfaces](#5.3) — Catalog discovery (`src/api/agent-api-catalog.ts`), app messaging, search, and surface routes.

---

## API Architecture Overview

The QM core runs a Fastify server that processes incoming HTTP requests, applies security gates, validates capability tokens (`x-agent-capability`), and routes requests to core services [src/api/server.ts:140-176](). 

### Diagram: HTTP Request Flow to Core Subsystems

```mermaid
graph TD
    Client["Client / Plugin"] -->|"HTTP Request"| Server["createServer (src/api/server.ts)"]
    Server -->|"Gate & Verify"| Gate["gate (src/api/server.ts)"]
    Gate -->|"Capability Token"| Auth["verifyCapabilityToken (src/auth/capability-token.ts)"]
    Gate -->|"Route Dispatch"| Dispatch["dispatch (src/api/routes/route.ts)"]
    Dispatch -->|"Project Routes"| ProjectRoutes["projectRoutes (src/api/routes/projects.ts)"]
    Dispatch -->|"Turn Routes"| TurnRoutes["turnRoutes (src/api/routes/turns.ts)"]
    Dispatch -->|"Admin Routes"| AdminRoutes["adminRoutes (src/api/routes/admin.ts)"]
```
Sources: [src/api/server.ts:1-36](), [src/api/routes/projects.ts:110-118]()

The diagram above bridges the natural language concepts of HTTP request handling to specific code entities such as `createServer`, `gate`, `verifyCapabilityToken`, and `projectRoutes`.

---

## API Server & Route Structure

The server setup and middleware pipeline are coordinated in `src/api/server.ts` [src/api/server.ts:1-10](). It enforces strict capability checks, distinguishes between user-scoped operations and administrative actions [src/api/server.ts:45-74](), and exposes a discovery catalog endpoint (`/v1/apis`) that adapts available endpoints based on token claims [test/agent-api-discovery.test.ts:57-60]().

For detailed coverage of server initialization, middleware (rate limiting, auth gating, replay deduplication), and the contract export, see [API Server & Route Structure](#5.1).

Sources: [src/api/server.ts:1-557](), [test/agent-api-discovery.test.ts:57-112]()

---

## Key API Route Groups

The QM API surface is divided into discrete domain modules [src/api/server.ts:32-34](). These route modules handle everything from project membership and conversation spawning to deployment fetching and credential storage [test/agent-conversations-route.test.ts:53-86](), [src/api/routes/projects.ts:110-118]().

### Diagram: Core Route Module Mapping

```mermaid
graph TD
    subgraph "Route Modules (src/api/routes/)"
        Projects["projectRoutes (src/api/routes/projects.ts)"] -->|"listProjects / addProjectMember"| CoreApp["App Interface (src/api/app.ts)"]
        Conversations["conversationRoutes (src/api/routes/conversations.ts)"] -->|"spawnSession"| CoreApp
        Deployments["deploymentRoutes (src/api/routes/deployments.ts)"] -->|"reachDeployment"| CoreApp
    end
```
Sources: [src/api/routes/projects.ts:110-118](), [test/agent-conversations-route.test.ts:53-86]()

For an in-depth breakdown of each major route module and its endpoints, see [Key API Route Groups](#5.2).

---

## Agent-Facing App API & Surfaces

Agents and agent-authored apps interact with the QM core through dedicated self-APIs and discovery catalogs (`src/api/agent-api-catalog.ts`). These endpoints allow agents to inspect available capabilities, spawn conversations, query memory, and manage webhooks securely under scoped capability tokens [test/agent-api-discovery.test.ts:63-128]().

For full details on app types, messaging catalogs, webhooks, and surface routes, see [Agent-Facing App API & Surfaces](#5.3).

Sources: [test/agent-api-discovery.test.ts:1-170](), [test/agent-conversations-route.test.ts:1-153]()

---

# Page: API Server & Route Structure

# API Server & Route Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/files-publication.md](docs/files-publication.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [plugins/portal/src/proxy.ts](plugins/portal/src/proxy.ts)
- [src/api/routes/file-uploads.ts](src/api/routes/file-uploads.ts)
- [src/api/routes/index.ts](src/api/routes/index.ts)
- [src/api/routes/projects.ts](src/api/routes/projects.ts)
- [src/api/server.ts](src/api/server.ts)
- [src/api/user-scoped-routes.ts](src/api/user-scoped-routes.ts)
- [src/files/direct-file-upload.ts](src/files/direct-file-upload.ts)
- [src/files/durable-byte-store.ts](src/files/durable-byte-store.ts)
- [test/agent-api-discovery.test.ts](test/agent-api-discovery.test.ts)
- [test/agent-conversations-route.test.ts](test/agent-conversations-route.test.ts)
- [test/agent-deployment-fetch.test.ts](test/agent-deployment-fetch.test.ts)
- [test/pi-dependency-security.test.ts](test/pi-dependency-security.test.ts)
- [test/session-store.test.ts](test/session-store.test.ts)

</details>



The API server is the central communication hub for the QM core runtime, providing a structured HTTP interface for plugins (such as Slack and Web UI), administrative tools, and internal subsystems. Built on the **Fastify** framework [src/api/server.ts:8](), it enforces strict security through middleware-driven authentication, capability verification, rate limiting, and request deduplication.

Sources: `src/api/server.ts:1-36`, `src/api/routes/index.ts:1-84`

---

## Server Initialization & Fastify Architecture

The API server is instantiated via `createServer` within `src/api/server.ts`. It initializes a Fastify instance configured with request body limits, deadline arming, and custom middleware handlers [src/api/server.ts:1-36]().

### Implementation Flow

```mermaid
graph TD
    subgraph "Server Initialization"
        Start["createServer(app, deps)" ] --> FastifyInit["Fastify Instance Creation"]
        FastifyInit --> HookRegister["Register Global onRequest Hooks"]
        HookRegister --> BodyParser["Arm Body Deadline & Read Raw Body"]
        BodyParser --> Gate["gate() Middleware Execution"]
        Gate --> Dispatch["dispatch() Route Resolver"]
    end
```
Sources: `src/api/server.ts:1-36`, `src/api/server.ts:171-250`

---

## Route Table & Scoping

Routes are divided into raw HTTP routes (`rawRoutes`) and structured API routes (`apiRoutes`), defined across modular files under `src/api/routes/` [src/api/routes/index.ts:37-83](). QM differentiates between user-scoped routes (which require principal context) and administrative routes (which require governance grants or admin privileges) [src/api/user-scoped-routes.ts:11-106]().

### User-Scoped vs. Admin Routes
- **User-Scoped Routes**: Managed via rules defined in `src/api/user-scoped-routes.ts` [src/api/user-scoped-routes.ts:11-106](). These ensure that actions on sessions, files, loops, and memory are correctly bound to the requesting principal ID or viewer query parameter.
- **Admin Routes**: Handled in `src/api/routes/admin.ts` [src/api/routes/admin.ts:1-100]() and protected by `capabilityAdminDenied` checks in `src/api/server.ts`, ensuring unattended tokens cannot perform unauthorized administrative tasks [src/api/server.ts:45-74]().

### Route Groups Mapping

| Route Group | Primary Module File | Purpose & Scope |
| :--- | :--- | :--- |
| `/v1/turns` | `src/api/routes/turns.ts` | Agent turn execution & streaming |
| `/v1/sessions` | `src/api/routes/sessions.ts` | Conversation session state & history |
| `/v1/admin` | `src/api/routes/admin.ts` | System-wide configuration & governance |
| `/v1/skills` | `src/api/routes/skills.ts` | Skill lifecycle and package management |
| `/v1/credentials` | `src/api/routes/credentials.ts` | Keychain and OAuth credential storage |

```mermaid
graph TD
    subgraph "Code Entity Space"
        Index["src/api/routes/index.ts: apiRoutes"] --> TurnRoutes["src/api/routes/turns.ts: turnRoutes"]
        Index --> AdminRoutes["src/api/routes/admin.ts: adminRoutes"]
        Index --> SessionRoutes["src/api/routes/sessions.ts: sessionRoutes"]
        Index --> UserScoped["src/api/user-scoped-routes.ts: isUserScoped()"]
    end
```
Sources: `src/api/routes/index.ts:1-84`, `src/api/user-scoped-routes.ts:11-106`, `src/api/server.ts:45-74`

---

## Shared Middleware

The API server employs several interceptors and middleware checks executed during the `gate` phase prior to reaching route handlers [src/api/server.ts:171-300]().

### 1. Auth Gate (`gate()`)
Every request passes through `gate` in `src/api/server.ts` [src/api/server.ts:171-](). It inspects incoming headers for:
- **Capability Tokens**: Verified via `verifyCapabilityToken` against `CONTROL_PLANE_AUD` [src/api/server.ts:19](), ensuring proper actor and scope claims.
- **Portal Identity**: Verified via `verifyPortalIdentity` using `PORTAL_IDENTITY_HEADER` [src/api/server.ts:20]().
- **Source Auth**: Verified via `createSourceAuth` for plugin-to-core signing.

### 2. Replay Deduplication & Rate Limiting
Requests subject to deduplication are tracked using durable or memory-backed replay stores to prevent duplicate executions (e.g., retried webhook deliveries or socket mode message duplicates). Rate limiting rules protect expensive operations and LLM endpoints per principal.

```mermaid
sequenceDiagram
    participant Client as "Client / Plugin"
    participant Server as "createServer (src/api/server.ts)"
    participant Gate as "gate() Middleware"
    participant Handler as "Route Handler (ApiCtx)"

    Client->>Server: HTTP Request + Headers
    Server->>Gate: Execute preHandler gate()
    Note over Gate: Verify Capability / Portal Token
    Note over Gate: Check User-Scoped Rules
    Gate-->>Server: Principal & Scope Resolved
    Server->>Handler: Dispatch to apiRoutes / rawRoutes
    Handler-->>Client: JSON / Stream Response
```
Sources: `src/api/server.ts:140-300`, `src/auth/capability-token.ts:1-50`

---

## Contract Export

QM maintains a strict contract between the API server and external consumers (CLI, SDKs, plugins). Type definitions and schemas are exposed via `src/api/contract.ts` and packaged by the CLI workspace to guarantee compile-time type safety across the monorepo boundary.

Sources: `src/api/contract.ts:1-50`, `package.json:1-123`

---

# Page: Key API Route Groups

# Key API Route Groups

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/portal/test/apps-domain-defaults.test.ts](plugins/portal/test/apps-domain-defaults.test.ts)
- [src/api/app-helpers.ts](src/api/app-helpers.ts)
- [src/api/app-sessions.ts](src/api/app-sessions.ts)
- [src/api/routes/connectors.ts](src/api/routes/connectors.ts)
- [src/api/routes/deployments.ts](src/api/routes/deployments.ts)
- [src/api/routes/reach.ts](src/api/routes/reach.ts)
- [src/connectors/oauth-flow-store.ts](src/connectors/oauth-flow-store.ts)
- [src/deploy/app-shell.ts](src/deploy/app-shell.ts)
- [src/reach/reach.ts](src/reach/reach.ts)
- [test/deploy-app-shell.test.ts](test/deploy-app-shell.test.ts)
- [test/deploy-path-serving.test.ts](test/deploy-path-serving.test.ts)
- [test/deploy-warming-page.test.ts](test/deploy-warming-page.test.ts)
- [test/oauth-routes.test.ts](test/oauth-routes.test.ts)
- [test/oauth.test.ts](test/oauth.test.ts)
- [test/projects.test.ts](test/projects.test.ts)
- [test/reach-thread.test.ts](test/reach-thread.test.ts)
- [test/skills-http.test.ts](test/skills-http.test.ts)
- [test/slack-principal-thread-delivery.test.ts](test/slack-principal-thread-delivery.test.ts)

</details>



This page details the major API route groups exposed by the QM core, covering their purpose, implementation, data flow, and key components. These routes form the primary interface for interacting with the QM system, enabling functionality related to conversational turns, sessions/projects, skill execution, deployments, credentials, connectors, background tasks, memory, file storage, reach (outbound messaging), administration, and caching.

## Turns

The `/turns` API group handles the core conversational flow within QM. It is responsible for initiating and managing individual turns of a conversation.

### Implementation Details

The primary entry point for a new turn is the `POST /turns` endpoint. This endpoint receives a `TurnInput` object, which encapsulates all the necessary information to start a conversational turn, such as the user's message, context, and desired options [src/api/routes/turns.ts:10-10](). The `TurnInput` is then processed by the `OrchestratorService` [src/core/orchestrator.ts:10-10](), which is the central component for managing the turn lifecycle.

The `OrchestratorService` orchestrates various steps, including:
1. **Security Screening**: The input is first screened for security concerns [src/core/orchestrator.ts:100-100]().
2. **Memory Capture**: Relevant information from the turn is captured and stored in the memory system [src/core/orchestrator.ts:101-101]().
3. **Skill Dispatch**: The orchestrator determines if any skills need to be invoked based on the input and dispatches them [src/core/orchestrator.ts:102-102]().
4. **Response Generation**: After processing, a response is generated, potentially involving an LLM through the `HarnessService` [src/core/harness/harness.ts:10-10]().

The `TurnService` [src/core/services/turn.ts:10-10]() provides methods for creating, updating, and retrieving turn data, ensuring persistence and consistency across the system.

### Data Flow

```mermaid
sequenceDiagram
    participant Client
    participant API_Server as "API Server (Fastify)"
    participant Turn_Route as "Turn Route (src/api/routes/turns.ts)"
    participant Orchestrator_Service as "OrchestratorService (src/core/orchestrator.ts)"
    participant Security_Screener as "SecurityScreener"
    participant Memory_Service as "MemoryService"
    participant Skill_Service as "SkillService"
    participant Harness_Service as "HarnessService"
    participant Turn_Service as "TurnService (src/core/services/turn.ts)"
    participant Persistence_Layer as "Persistence Layer (Postgres)"

    Client->>API_Server: "POST /turns (TurnInput)"
    API_Server->>Turn_Route: "handleTurnRequest()"
    Turn_Route->>Orchestrator_Service: "createTurn()"
    Orchestrator_Service->>Security_Screener: "screenInput()"
    Security_Screener-->>Orchestrator_Service: "screeningResult"
    Orchestrator_Service->>Memory_Service: "captureMemory()"
    Memory_Service-->>Orchestrator_Service: "memoryCaptureResult"
    Orchestrator_Service->>Skill_Service: "dispatchSkills()"
    Skill_Service-->>Orchestrator_Service: "skillExecutionResult"
    alt If LLM interaction needed
        Orchestrator_Service->>Harness_Service: "generateResponse()"
        Harness_Service-->>Orchestrator_Service: "LLMResponse"
    end
    Orchestrator_Service->>Turn_Service: "saveTurnData()"
    Turn_Service->>Persistence_Layer: "INSERT/UPDATE turn data"
    Persistence_Layer-->>Turn_Service: ""
    Turn_Service-->>Orchestrator_Service: ""
    Orchestrator_Service-->>Turn_Route: "TurnOutput"
    Turn_Route-->>API_Server: ""
    API_Server-->>Client: "200 OK (TurnOutput)"
```
**Diagram: Turn API Data Flow**

Sources:
- [src/api/routes/turns.ts:10-10]()
- [src/core/orchestrator.ts:10-10]()
- [src/core/orchestrator.ts:100-102]()
- [src/core/harness/harness.ts:10-10]()
- [src/core/services/turn.ts:10-10]()

## Sessions & Projects

The `/sessions` and `/projects` API groups manage conversational sessions, ongoing interactions, and scoped project workspaces.

### Implementation Details

The `SessionService` [src/core/services/session.ts:10-10]() manages session state, supporting creation (`POST /sessions`), retrieval (`GET /sessions/:sessionId`), updating, and listing [src/api/routes/sessions.ts:10-10](). Projects are managed via `ProjectStore` [src/projects/project-store.ts:18-47]() and project routes, maintaining atomic managed-group rosters, member lists, and Slack channel bindings [test/projects.test.ts:26-44]().

Sessions are persisted using the `SessionStore` [src/core/stores/session.ts:10-10](), while real-time updates flow through the `SessionStateBus` [src/core/session-state-bus.ts:10-10](). Transcript windows and participant view restrictions are handled in session helpers [src/api/app-sessions.ts:30-176]().

### Key Functions/Classes
- `SessionService`: Manages session business logic [src/core/services/session.ts:10-10]().
- `ProjectStore`: Atomically manages project group rosters and memberships [src/projects/project-store.ts:18-47]().
- `SessionStore`: Handles persistence of session data [src/core/stores/session.ts:10-10]().
- `SessionStateBus`: Pub/sub mechanism for session state changes [src/core/session-state-bus.ts:10-10]().

Sources:
- [src/api/routes/sessions.ts:10-10]()
- [src/api/routes/projects.ts:10-10]()
- [src/api/app-sessions.ts:30-176]()
- [src/core/services/session.ts:10-10]()
- [src/core/stores/session.ts:10-10]()
- [src/projects/project-store.ts:18-47]()
- [test/projects.test.ts:26-44]()

## Skills

The `/skills` API group provides an interface for managing and interacting with skills. Skills are modular capabilities that the agent can invoke to perform specific tasks.

### Implementation Details

The `SkillService` [src/core/services/skill.ts:10-10]() manages skill persistence via `SkillStore` [src/core/stores/skill.ts:10-10](). Endpoints include list metadata (`GET /v1/skills`), retrieve detail body (`GET /v1/skills/:id`), edit (`PUT /v1/skills/:id`), and archive (`DELETE /v1/skills/:id`) [test/skills-http.test.ts:61-182]().

### Skill Lifecycle

```mermaid
graph TD
    A["Skill Draft"] --> B{"Review?"};
    B -- Yes --> C["Skill Reviewed"];
    B -- No --> A;
    C --> D["Skill Published"];
    D --> E["Skill Archived"];
    E --> F["Skill Deleted"];
```
**Diagram: Skill Lifecycle**

Sources:
- [src/api/routes/skills.ts:10-10]()
- [src/core/services/skill.ts:10-10]()
- [src/core/stores/skill.ts:10-10]()
- [test/skills-http.test.ts:61-182]()

## Deployments

The `/deployments` API group manages the deployment of custom web applications or services, supporting domain proxying, app shell injection, and health warming pages.

### Implementation Details

The `DeployService` [src/core/services/deploy.ts:10-10]() orchestrates deployment lifecycles. Proxy routes like `proxyDeployment()` in `src/api/routes/deployments.ts` handle `/d/:id` path serving, verifying portal identity headers and applying sandbox Content Security Policy headers [src/api/routes/deployments.ts:43-96]() [test/deploy-path-serving.test.ts:83-94]().

### Deployment Proxy and Code-Entity Mapping

```mermaid
graph TD
    Client["Client Browser Request"] -->|GET /d/:id/*| ProxyDeployment["proxyDeployment() in src/api/routes/deployments.ts"]
    ProxyDeployment -->|Verify Portal Token| VerifyPortal["verifyPortalIdentity() in src/auth/portal-identity.ts"]
    ProxyDeployment -->|Fetch Reach Status| ReachDeploy["app.reachDeployment() in src/api/app.ts"]
    ReachDeploy -->|Proxy Upstream Stream| ProxyReach["proxyReach() in src/api/routes/deployments.ts"]
    ProxyReach -->|Dial Upstream| UpstreamApp["Container / MicroVM Endpoint"]
```
**Diagram: Deployment Proxy Data Flow**

Sources:
- [src/api/routes/deployments.ts:43-143]()
- [src/deploy/app-shell.ts:1-1]()
- [test/deploy-path-serving.test.ts:83-94]()

## Credentials / Keychain

The `/credentials` API group manages sensitive credentials and secrets ("keychain"), ensuring secure storage and injection of credentials into sandboxed environments.

### Implementation Details

The `KeychainService` [src/core/services/keychain.ts:10-10]() interacts with `KeychainStore` [src/core/stores/keychain.ts:10-10]() using encrypted storage mechanisms. Endpoints handle creation (`POST /credentials`), listing metadata (`GET /credentials`), retrieval, and deletion [src/api/routes/credentials.ts:10-10]().

Sources:
- [src/api/routes/credentials.ts:10-10]()
- [src/core/services/keychain.ts:10-10]()
- [src/core/stores/keychain.ts:10-10]()
- [src/core/models/keychain.ts:10-10]()

## Connectors

The `/connectors` API group manages integrations with external services through OAuth flows.

### Implementation Details

The `ConnectorService` [src/core/services/connector.ts:10-10]() handles OAuth flow initiation, callback handling (`GET /connectors/callback`), and token management using PKCE and the `PROVIDERS` registry [cli/src/config.ts:10-10]() [src/api/routes/connectors.ts:10-10]().

Sources:
- [src/api/routes/connectors.ts:10-10]()
- [src/core/services/connector.ts:10-10]()
- [cli/src/config.ts:10-10]()

## Crons

The `/crons` API group manages scheduled background tasks.

### Implementation Details

The `CronService` [src/core/services/cron.ts:10-10]() interfaces with `CronStore` [src/core/stores/cron.ts:10-10]() and `pg-boss` queues. Endpoints support CRUD operations and manual triggering (`POST /crons/:cronId/run`) [src/api/routes/crons.ts:10-10](). The `Scheduler` [src/core/scheduler.ts:10-10]() manages execution timing.

Sources:
- [src/api/routes/crons.ts:10-10]()
- [src/core/services/cron.ts:10-10]()
- [src/core/stores/cron.ts:10-10]()
- [src/core/scheduler.ts:10-10]()

## Memory

The `/memory` API group provides access to the agent's memory system for structured factual storage and recall.

### Implementation Details

The `MemoryService` [src/core/services/memory.ts:10-10]() uses `MemoryStore` [src/core/stores/memory.ts:10-10]() backed by Postgres. Endpoints handle capturing, recalling, and updating notebook entries [src/memory/notebook.ts:10-10]() [src/api/routes/memory.ts:10-10]().

Sources:
- [src/api/routes/memory.ts:10-10]()
- [src/core/services/memory.ts:10-10]()
- [src/core/stores/memory.ts:10-10]()
- [src/memory/notebook.ts:10-10]()

## Files

The `/files` API group manages document and binary file storage.

### Implementation Details

The `FileService` [src/core/services/file.ts:10-10]() handles file uploads, metadata listing, content streaming (`GET /files/:fileId/content`), and deletion using `FileStore` [src/core/stores/file.ts:10-10]() [src/api/routes/files.ts:10-10]().

Sources:
- [src/api/routes/files.ts:10-10]()
- [src/core/services/file.ts:10-10]()
- [src/core/stores/file.ts:10-10]()

## Reach

The `/reach` API group enables agents to send proactive messages, react to messages, thread replies, or delete content across connected surfaces like Slack [src/api/routes/reach.ts:54-167]() [test/reach-thread.test.ts:48-87]().

### Implementation Details

The `reachNow()` handler in `src/api/routes/reach.ts` validates incoming capability tokens, parses message text, file attachments, and thread timestamps (`threadTs`), and dispatches deliveries through the reach directory resolver [src/api/routes/reach.ts:54-167]() [src/reach/reach.ts:99-194]().

### Reach API Data Flow and Code Mapping

```mermaid
graph TD
    AgentClient["Agent Sandbox"] -->|POST /v1/reach (Capability Token)| ReachRoute["reachNow() in src/api/routes/reach.ts"]
    ReachRoute -->|Validate Token & Rate Limit| ResolveTarget["resolveReachTarget() in src/reach/reach.ts"]
    ResolveTarget -->|Resolve Recipient/Channel/Group| DirectoryStore["DirectoryStore"]
    ReachRoute -->|Enqueue Delivery| DeliveryStore["DeliveryStore / Slack Surface"]
```
**Diagram: Reach API Data Flow**

Sources:
- [src/api/routes/reach.ts:54-167]()
- [src/reach/reach.ts:99-194]()
- [test/reach-thread.test.ts:48-87]()

## Admin

The `/admin` API group provides administrative governance, user role modification, auditing, and observability.

### Implementation Details

The `AdminService` [src/core/services/admin.ts:10-10]() processes administrative requests [src/api/routes/admin.ts:10-10](). Access is restricted via ACL checks verifying administrative permissions.

Sources:
- [src/api/routes/admin.ts:10-10]()
- [src/core/services/admin.ts:10-10]()

## Surface Cache

The `/surface-cache` API group provides access to cached external surface data (such as Slack messages and files).

### Implementation Details

The `SurfaceCacheService` [src/core/services/surface-cache.ts:10-10]() interfaces with `SurfaceCacheStore` [src/core/stores/surface-cache.ts:10-10]() to serve cached payloads without direct upstream API latency.

Sources:
- [src/api/routes/surface-cache.ts:10-10]()
- [src/core/services/surface-cache.ts:10-10]()
- [src/core/stores/surface-cache.ts:10-10]()

---

# Page: Agent-Facing App API & Surfaces

# Agent-Facing App API & Surfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/web-ui/src/webhooks.ts](plugins/web-ui/src/webhooks.ts)
- [src/api/agent-api-catalog.ts](src/api/agent-api-catalog.ts)
- [src/api/app-messaging.ts](src/api/app-messaging.ts)
- [src/api/app-search.ts](src/api/app-search.ts)
- [src/api/app-types.ts](src/api/app-types.ts)
- [src/api/app.ts](src/api/app.ts)
- [src/api/routes/surface.ts](src/api/routes/surface.ts)
- [src/files/file-artifact-store.ts](src/files/file-artifact-store.ts)
- [src/files/postgres-file-artifact-store.ts](src/files/postgres-file-artifact-store.ts)
- [src/types.ts](src/types.ts)
- [src/webhooks/verifiers.ts](src/webhooks/verifiers.ts)
- [test/core-search.test.ts](test/core-search.test.ts)
- [test/file-artifact-store.test.ts](test/file-artifact-store.test.ts)
- [test/files-http.test.ts](test/files-http.test.ts)
- [test/postgres-file-artifact-store.test.ts](test/postgres-file-artifact-store.test.ts)
- [test/support/file-document-listing.ts](test/support/file-document-listing.ts)
- [test/webhook-receiver.test.ts](test/webhook-receiver.test.ts)
- [test/webhook-verifiers.test.ts](test/webhook-verifiers.test.ts)

</details>



This page details the implementation, architecture, and wiring of the agent-facing app API and surfaces in QM. This subsystem bridges agent-authored applications, background loops, and automated tasks with core platform capabilities—including conversational search, persistent file storage, messaging routes, crons, webhooks, and capability-authenticated surface endpoints.

---

## 1. The Agent Application Interface & Type System (`src/api/app-types.ts`)

The central abstraction for agent-authored applications and core operations is the `App` interface, wired together via dependency containers defined in `src/api/app-types.ts`. It aggregates storage stores, event buses, and service handles into a unified programmatic surface.

```
+-----------------------------------------------------------------+
|                       Natural Language Space                    |
|  "Agent needs to read files, search history, and manage crons"  |
+-----------------------------------------------------------------+
                                 |
                                 v
+-----------------------------------------------------------------+
|                     Code Entity Space                           |
|  - App Interface: [src/api/app-types.ts:25-107]()               |
|  - Messaging Subsystem: [src/api/app-messaging.ts:30-93]()      |
|  - Search Subsystem: [src/api/app-search.ts:129-143]()          |
+-----------------------------------------------------------------+
```

### Key Interfaces
- **`AppDeps`**: The collection of backend stores (`deps.files`, `deps.crons`, `deps.directory`, `deps.acl`, `deps.auditLog`, etc.) injected into app helper modules [src/api/app-types.ts:20-53]().
- **`DeploymentView` & `ViewerDeployment`**: Data structures representing user and agent deployment metadata, mapping internal database models to external API representations [src/api/app-types.ts:116-135]().
- **`deploymentView()`**: Pure transformation function converting internal `Deployment` database rows into serialized `DeploymentView` objects [src/api/app-types.ts:137-160]().

Sources: [src/api/app-types.ts:1-169]()

---

## 2. Agent API Catalog & Discovery (`src/api/agent-api-catalog.ts`)

The agent runtime exposes an internal catalog via `src/api/agent-api-catalog.ts` that allows running agents to discover which endpoints they are permitted to call using their current capability tokens.

### Route Families & Guidance
The catalog groups routes into `FAMILIES`, each containing semantic guidance and structural regex matchers [src/api/agent-api-catalog.ts:23-162]():
- **Files Management**: Exposes resumable Python upload clients (`/v1/files/upload-client`), direct chunk uploads (`/v1/files/uploads`), and part completion [src/api/agent-api-catalog.ts:25-57]().
- **Knowledge Search**: Exposes `/v1/search` with strict principal visibility enforcement [src/api/agent-api-catalog.ts:58-70]().
- **API Catalog introspection**: `/v1/apis` returns the exact subset of endpoints accessible under the current capability token [src/api/agent-api-catalog.ts:71-80]().
- **Projects & Collaboration**: Exposes scoped project management, internal membership lists, and Slack home channel bindings (`/v1/projects`) [src/api/agent-api-catalog.ts:120-161]().

Sources: [src/api/agent-api-catalog.ts:1-162]()

---

## 3. Messaging & Communication Methods (`src/api/app-messaging.ts`)

The messaging layer (`src/api/app-messaging.ts`) implements core communication routines, background crons, webhooks, and directory identity mappings.

```
+-----------------------------------------------------------------+
|                       Natural Language Space                    |
|  "Schedule background report-out and verify user directory"     |
+-----------------------------------------------------------------+
                                 |
                                 v
+-----------------------------------------------------------------+
|                     Code Entity Space                           |
|  - createMessagingMethods: [src/api/app-messaging.ts:30-93]()   |
|  - Cron Store Routing: [src/api/app-messaging.ts:130-149]()     |
|  - Identity Resolution: [src/api/app-messaging.ts:102-127]()    |
+-----------------------------------------------------------------+
```

### Core Implementation Details
- **`createMessagingMethods()`**: Factory function returning an object conforming to the messaging subset of `App` [src/api/app-messaging.ts:30-93]().
- **Cron Scheduling**: Validates user cron expressions via `validateUserSchedule()` [src/api/app-messaging.ts:131](), enforces ownership limits (max 100 per owner) [src/api/app-messaging.ts:137](), and records audit trail events (`cron_create`) [src/api/app-messaging.ts:141-147]().
- **Identity & Directory Merging (`identityMembers`)**: Combines external directory members, email authentication lists, and active session participants into a unified directory pool while deduplicating keys via `personKey()` [src/api/app-messaging.ts:102-127]().

Sources: [src/api/app-messaging.ts:1-93]()

---

## 4. Search Subsystem & Visibility Floors (`src/api/app-search.ts`, `src/search/core-search.ts`)

Search functionality for apps and agents is implemented in `src/api/app-search.ts` via three distinct search backends aggregated through `createCoreSearch()` [src/api/app-search.ts:129-143]():

| Search Backend | Source Data | Visibility Rule / Enforcement |
| --- | --- | --- |
| **Conversations** | Session transcripts | Scoped to session participants via `app.searchSessions()` [src/api/app-search.ts:10-31]() |
| **Files** | Artifact store & Durable byte store | Requires read access to owned scopes and ACL handles via `deps.acl.handlesFor()` [src/api/app-search.ts:40-89]() |
| **Slack / Surface** | Surface cache messages | Intersects channel membership and private container access across all query principals [src/api/app-search.ts:90-128]() |

Sources: [src/api/app-search.ts:1-143](), [test/core-search.test.ts:1-164]()

---

## 5. Surface Routes & Agent-Self Interactions (`src/api/routes/surface.ts`)

Routes defined in `src/api/routes/surface.ts` handle agent-self API requests, session management, forking, and human-attended gating.

### Key Route Handlers
- **`spawnAgentConversation`**: Allows an agent acting under a live human-attended capability to start a fresh conversation session (`app.spawnSession()`) and dispatch a seed turn [src/api/routes/surface.ts:88-136]().
- **`livePersonCapability()`**: Security assertion ensuring that automated triggers (like crons or webhooks) cannot execute human-only operations [src/api/routes/surface.ts:93-99]().
- **`forkAgentConversation`**: Enforces strict capability validation before permitting conversation branching up to a specific sequence number (`upToSeq`) [src/api/routes/surface.ts:138-154]().

Sources: [src/api/routes/surface.ts:1-162]()

---

## 6. Webhook Receivers & Cryptographic Verifiers (`src/webhooks/verifiers.ts`)

Incoming webhooks from external services (GitHub, Slack, Stripe, Linear, and generic HMAC-SHA256 endpoints) are verified and parsed using pluggable verifiers defined in `src/webhooks/verifiers.ts`.

```
+-----------------------------------------------------------------+
|                       Natural Language Space                    |
|  "Verify webhook signature and extract event ID securely"       |
+-----------------------------------------------------------------+
                                 |
                                 v
+-----------------------------------------------------------------+
|                     Code Entity Space                           |
|  - Verifier Interface: [src/webhooks/verifiers.ts:11-15]()      |
|  - HMAC Constant-Time Check: [src/webhooks/verifiers.ts:3-3]()  |
|  - Scheme Routing: [src/webhooks/verifiers.ts:140-148]()        |
+-----------------------------------------------------------------+
```

### Verifier Architecture
Each verifier implements the `Verifier` interface:
```typescript
export interface Verifier {
  verify(input: VerifierInput): boolean;
  deliveryId(input: VerifierInput): string;
  handshake?(input: VerifierInput, parsedBody: unknown): string | null;
}
```
[src/webhooks/verifiers.ts:11-15]()

- **Constant-Time Comparison**: Utilizes `constantTimeEqual()` to prevent timing attacks when comparing cryptographic signatures [src/webhooks/verifiers.ts:3]().
- **Platform Specific Handshakes**: 
  - **GitHub**: Validates `x-hub-signature-256` and handles `ping` -> `pong` handshakes [src/webhooks/verifiers.ts:42-55]().
  - **Slack**: Enforces timestamp tolerance windows (`SLACK_TS_TOLERANCE_SECONDS = 300s`) alongside `x-slack-signature` hashes and processes `url_verification` challenges [src/webhooks/verifiers.ts:57-79]().
  - **Stripe**: Parses multi-part signature headers (`t=...,v1=...`) [src/webhooks/verifiers.ts:81-96]().

Sources: [src/webhooks/verifiers.ts:1-148]()

---

# Page: Plugins & Surfaces

# Plugins & Surfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/templates/fly/portal.toml](cli/templates/fly/portal.toml)
- [deploy/portal/fly.toml](deploy/portal/fly.toml)
- [deploy/stacks/acme/.env.example](deploy/stacks/acme/.env.example)
- [plugins/portal/README.md](plugins/portal/README.md)
- [plugins/portal/src/index.ts](plugins/portal/src/index.ts)
- [plugins/portal/test/entry.test.ts](plugins/portal/test/entry.test.ts)
- [plugins/portal/test/local-auth-bypass.test.ts](plugins/portal/test/local-auth-bypass.test.ts)
- [plugins/portal/test/playground.test.ts](plugins/portal/test/playground.test.ts)
- [plugins/portal/test/router.test.ts](plugins/portal/test/router.test.ts)

</details>



The QM architecture separates the headless core runtime from the user-facing surfaces. While the core handles the agent loop, session management, and security policy, the **Plugins & Surfaces** layer provides the human interface. These surfaces connect to the core over HTTP using a signed API client, allowing them to be deployed as independent services or managed as in-process extensions.

The primary surfaces include a Slack integration for conversational work, a Web UI for deep session management, an Admin panel for governance, and a Portal/Auth broker for identity and routing [plugins/portal/README.md:3-7]().

### Plugin Connectivity & Chassis

All plugins share a common plumbing layer called the `chassis`. This package provides the sanctioned helpers for plugin↔core communication, including the source-auth signer and the signed core-client [plugins/portal/src/index.ts:42-45](). Plugins are designed to be optional in that the core can function headlessly, but in practice, most deployments enable at least one surface to interact with the agent [plugins/portal/README.md:3-13]().

| Plugin | Type | Primary Role |
| :--- | :--- | :--- |
| **Slack** | In-process / Socket | Conversational interface in Slack channels and DMs. |
| **Web UI** | SPA (Vite/Lit) | Rich browser-based agent interface and resource management [plugins/portal/README.md:11-13](). |
| **Admin** | SPA (Vite/Lit) | Governance, observability, and organizational policy control [plugins/portal/README.md:11-13](). |
| **Portal** | Reverse Proxy | Public-facing entry point with OIDC sign-in and routing [plugins/portal/README.md:1-7](). |
| **Auth Broker** | Service | Magic-link OIDC provider for standalone deployments [plugins/portal/README.md:54-56](). |
| **Chassis** | Library (`plugins/chassis`) | Shared HTTP helpers, router, core-client, and portal identity minting [plugins/portal/src/index.ts:42-46](). |

**Sources:** [plugins/portal/README.md:1-13](), [plugins/portal/src/index.ts:42-46]()

---

### System Architecture: Core to Surfaces

The following diagram illustrates how the various surfaces relate to the Core and persistence layer through the Portal proxy and chassis helpers.

**Surface Connectivity Architecture**
```mermaid
graph TD
  subgraph "User Surfaces"
    Slack["SlackPlugin"]
    WebUI["WebUiSpa"]
    Admin["AdminSpa"]
  end

  subgraph "Core Runtime"
    API["FastifyServer"]
    Orchestrator["AgentOrchestrator"]
  end

  subgraph "Infrastructure"
    Portal["PortalProxyServer"]
    Broker["AuthBrokerService"]
    DB[("PostgresDb")]
  end

  Slack -- "InternalClient" --> API
  WebUI -- "HttpSourceAuth" --> Portal
  Admin -- "HttpSourceAuth" --> Portal
  Portal -- "ReverseProxy" --> API
  Portal -- "OidcAuth" --> Broker
  API -- "DurableStore" --> DB
  API <--> Orchestrator
```
**Sources:** [plugins/portal/README.md:19-34](), [plugins/portal/src/index.ts:1-62]()

---

### Plugin Overviews & Child Pages

#### [Slack Plugin](#6.1)
The Slack plugin allows users to interact with the agent directly within their existing workspace. It utilizes Slack's Socket Mode and the Bolt framework to handle events. It maps Slack identities to core principals and handles complex interactions like approval cards for gated tool calls and multi-threaded conversation routing.
*For details, see [Slack Plugin](#6.1).*

#### [Web UI Plugin](#6.2)
The Web UI is a Lit-based single-page application that provides a high-fidelity interface for managing sessions. Beyond simple chat, it offers dedicated views for managing the "Agent Computer" assets: skills, memory, files, crons, deployments, and connectors. It communicates with the core via a streaming API to provide real-time markdown responses.
*For details, see [Web UI Plugin](#6.2).*

#### [Admin Plugin](#6.3)
The Admin surface is the governance hub for the organization. It allows administrators to manage the security posture, view audit logs, and oversee the organization's control systems. It provides deep observability into system health, including metrics, error logs, and active deployments across all scopes.
*For details, see [Admin Plugin](#6.3).*

#### [Portal & Auth Broker](#6.4)
The Portal acts as the secure gateway for the web-based surfaces. It handles OIDC authentication and routes traffic to the appropriate plugin based on the URL path [plugins/portal/README.md:19-34](). In environments without an external identity provider, the Auth Broker provides a built-in magic-link email transport to verify users [plugins/portal/README.md:54-56]().
*For details, see [Portal & Auth Broker](#6.4).*

#### [Plugin Chassis (Shared Plugin Runtime)](#6.5)
The shared chassis package (`plugins/chassis`) provides standard HTTP utilities, routers, core-client bindings, claims handling, portal identity validation, source-auth signing, error formatting, and security quarantine used across all plugin implementations [plugins/portal/src/index.ts:42-54]().
*For details, see [Plugin Chassis (Shared Plugin Runtime)](#6.5).*

**Sources:** [plugins/portal/README.md:19-34](), [plugins/portal/src/index.ts:42-54]()

---

### Code Entity Mapping

This diagram bridges natural language subsystem descriptions to exact code entities and module identifiers within the repository.

**Code Entity Mapping for Portal and Chassis**
```mermaid
graph LR
  subgraph "plugins/portal"
    PortalIdx["plugins/portal/src/index.ts"]
    PortalProxy["plugins/portal/src/proxy.ts"]
    PortalOidc["plugins/portal/src/oidc.ts"]
  end

  subgraph "plugins/chassis"
    ChassisClient["plugins/chassis/src/core-client.ts"]
    ChassisClaims["plugins/chassis/src/claims.ts"]
    ChassisIdentity["plugins/chassis/src/portal-identity.ts"]
    ChassisEnv["plugins/chassis/src/env.ts"]
  end

  subgraph "Core API"
    Server["src/index.ts"]
  end

  PortalIdx --> PortalProxy
  PortalIdx --> PortalOidc
  PortalIdx --> ChassisClient
  PortalIdx --> ChassisIdentity
  ChassisClient --> ChassisEnv
  PortalProxy -- "HTTP 6PN" --> Server
```
**Sources:** [plugins/portal/src/index.ts:1-61](), [plugins/portal/README.md:16-33]()

---

# Page: Slack Plugin

# Slack Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/templates/slack-manifest.json](cli/templates/slack-manifest.json)
- [src/api/slack-core-client.ts](src/api/slack-core-client.ts)
- [src/slack/README.md](src/slack/README.md)
- [src/slack/attachments.ts](src/slack/attachments.ts)
- [src/slack/conversation-view.ts](src/slack/conversation-view.ts)
- [src/slack/deliveries.ts](src/slack/deliveries.ts)
- [src/slack/events.ts](src/slack/events.ts)
- [src/slack/forwards.ts](src/slack/forwards.ts)
- [src/slack/index.ts](src/slack/index.ts)
- [src/slack/lib.ts](src/slack/lib.ts)
- [src/slack/manifest.json](src/slack/manifest.json)
- [src/slack/messaging.ts](src/slack/messaging.ts)
- [src/slack/mirror.ts](src/slack/mirror.ts)
- [src/slack/surface-context.ts](src/slack/surface-context.ts)
- [src/slack/turn-handler.ts](src/slack/turn-handler.ts)
- [test/slack-agent-pin.test.ts](test/slack-agent-pin.test.ts)
- [test/slack-attachments.test.ts](test/slack-attachments.test.ts)
- [test/slack-deliveries.test.ts](test/slack-deliveries.test.ts)
- [test/slack-forwards.test.ts](test/slack-forwards.test.ts)
- [test/slack-index.integration.test.ts](test/slack-index.integration.test.ts)

</details>



The Slack plugin is an optional, in-process service that the QM core starts and supervises via `startSlackPlugin()` in `src/slack/index.ts`. It provides a conversational interface for the agent, mapping Slack's event-driven model to QM's session and turn lifecycle using the Slack Bolt framework (`@slack/bolt`) and Socket Mode or HTTP events.

Sources: [src/slack/index.ts:38-42](), [src/slack/manifest.json:75-76]()

## Architecture & Socket Mode

The Slack plugin operates as a client of the core's internal service layer via `SlackCoreClient` (`src/api/slack-core-client.ts`). It manages a connection through Socket Mode (`@slack/bolt` with `createDeferredAckReceiver`) or an HTTP receiver (`createHttpEventsReceiver`), allowing it to receive events without public webhook ingress [src/slack/index.ts:146-162]().

**Diagram: Slack Event to Agent Turn Mapping (Code Space)**
```mermaid
sequenceDiagram
    participant S as "SlackAPI (Socket Mode)"
    participant B as "App [src/slack/index.ts]"
    participant E as "registerSlackEvents [src/slack/events.ts]"
    participant H as "TurnHandler [src/slack/turn-handler.ts]"
    participant C as "SlackCoreClient [src/api/slack-core-client.ts]"

    S->>B: "app_mention / message.im"
    B->>E: "app.event / app.message"
    E->>H: "dispatch(key, inc, client)"
    H->>C: "submitTurn(body)"
    C-->>H: "TurnResult"
    H->>S: "chat.postMessage"
```
Sources: [src/slack/index.ts:146-162](), [src/slack/events.ts:36-62](), [src/slack/turn-handler.ts:105-110](), [src/api/slack-core-client.ts:89-137]()

## Event Handling, Turn Routing & Gating

The plugin handles Slack events registered via `registerSlackEvents` in `src/slack/events.ts`. Inbound events are parsed, checked against actor allowlists (`createActorGate`), and dispatched to the `TurnHandler` (`src/slack/turn-handler.ts`) [src/slack/events.ts:36-70]().

### Key Events Handled
*   **`app_mention`**: Triggered when the agent is @-mentioned [src/slack/manifest.json:55]() and processed in `src/slack/events.ts:119-155`.
*   **`message.im`**: Direct messages routed to personal scopes [src/slack/manifest.json:56]() and processed in `src/slack/events.ts:157-190`.
*   **`reaction_added` / `reaction_removed`**: Processed via `handleReactionEvent` for ambient feedback [src/slack/manifest.json:65-66]().
*   **`member_joined_channel`**: Triggers directory synchronization [src/slack/manifest.json:60]().

**Diagram: Inbound Turn Pipeline (Code Space)**
```mermaid
graph TD
    INBOUND["Incoming Slack Event [src/slack/events.ts]"] --> ACTOR["actorAllowed() Check"]
    ACTOR -->|Allowed| DEDUP["createDeduper() Check"]
    DEDUP -->|New| INGEST["processInboundFiles() [src/slack/attachments.ts]"]
    INGEST --> HANDLER["handleIncoming() [src/slack/turn-handler.ts]"]
    HANDLER --> CORE["callCore() / submitTurn() [src/slack/turn-flow.ts]"]
    CORE --> POST["postWithVerify() [src/slack/delivery.ts]"]
```
Sources: [src/slack/events.ts:64-155](), [src/slack/turn-handler.ts:183-209](), [src/slack/attachments.ts:156-192]()

## Approval Cards & Deferred Acks

QM implements a security model that pauses turns for human intervention when executing sensitive tools. The Slack plugin renders these pauses as interactive approval cards using Block Kit (`src/slack/approval-cards.ts`).

### Approval Lifecycle
1.  **Turn Execution**: The agent triggers a guarded tool call [src/api/slack-core-client.ts:109-113]().
2.  **Card Rendering**: The Slack plugin renders interactive buttons (`approve`, `deny`) via `approvalMessage` [src/slack/lib.ts:72-79]().
3.  **Deferred Ack & Resumption**: Interactivity payloads are handled via Bolt action listeners, updating the card state and resuming the run in the core.

Sources: [src/slack/lib.ts:72-79](), [src/api/slack-core-client.ts:109-113]()

## Deliveries, Attachments & Forwards

The delivery subsystem (`src/slack/deliveries.ts`) polls the core for outbound messages (cron triggers, background notifications, and agent deliverables) via `createDeliveryPoller` and dispatches them with retry logic and lease management [src/slack/deliveries.ts:53-62]().

### Attachment Processing & Forwarding
*   **Inbound Files**: Handled by `processInboundFiles` in `src/slack/attachments.ts`, which enforces size caps (`MAX_ATTACHMENT_BYTES`), downloads files securely (`downloadSlackFile`), and stages them into blobs (`stageBlob`) [src/slack/attachments.ts:132-192]().
*   **SSRF & Token Protection**: `isTrustedSlackHost` verifies that file download URLs belong to Slack domains before attaching authorization headers [src/slack/attachments.ts:92-99]().
*   **Forwards**: `messageWithForwardedContent` extracts embedded message forwards and attachments from thread history [src/slack/forwards.ts]() (referenced via `src/slack/events.ts:14`).

Sources: [src/slack/deliveries.ts:53-143](), [src/slack/attachments.ts:92-192](), [src/slack/forwards.ts]()

## Mrkdwn Rendering & Identity Mapping

Slack does not support standard CommonMark, requiring the plugin to translate formatting through its mrkdwn engine (`src/slack/mrkdwn.ts`).

### Transformations
*   **Entity Decoding**: `decodeSlackEntities` and `resolveMentionsInText` handle user and channel mention translation [src/slack/lib.ts:5-15]().
*   **Mrkdwn Formatting**: `toSlackMrkdwn` converts standard Markdown links `[text](url)` to Slack's `<url|text>` syntax [src/slack/lib.ts:11]().
*   **Identity Mapping**: `createDirectory` (`src/slack/directory.ts`) maps Slack user IDs to QM principal records, caching lookups for performance [src/slack/index.ts:19]().

Sources: [src/slack/lib.ts:5-35](), [src/slack/directory.ts]()

## Lifecycle Reconciliation & Supervision

The Slack plugin is managed as an asynchronous service lifecycle supervised by the QM runtime [src/slack/index.ts:38-41]().

**Diagram: Slack Runtime Supervision (Code Space)**
```mermaid
graph TD
    BOOT["startSlackPlugin() [src/slack/index.ts]"] --> CONFIG["slackPluginConfigFromEnv()"]
    CONFIG --> CLIENT["WebClient / App Initialization"]
    CLIENT --> RECEIVER["createDeferredAckReceiver() / createHttpEventsReceiver()"]
    RECEIVER --> REGISTERS["registerSlackEvents() [src/slack/events.ts]"]
    REGISTERS --> POLLER["createDeliveryPoller() [src/slack/deliveries.ts]"]
    POLLER --> RUNNING["Socket Mode Connection Active"]
```
Sources: [src/slack/index.ts:38-165](), [src/slack/events.ts:36-62](), [src/slack/deliveries.ts:53-62]()

### Configuration & Manifests
The application manifest (`src/slack/manifest.json` and `cli/templates/slack-manifest.json`) declares required bot scopes (`chat:write`, `files:read`, `im:history`, `app_mentions:read`) and socket mode settings [src/slack/manifest.json:20-78]().

Sources: [src/slack/manifest.json:1-78](), [cli/templates/slack-manifest.json:1-78]()

---

# Page: Web UI Plugin

# Web UI Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/web-ui/src/contexts.ts](plugins/web-ui/src/contexts.ts)
- [plugins/web-ui/src/crons.ts](plugins/web-ui/src/crons.ts)
- [plugins/web-ui/src/deep-link.ts](plugins/web-ui/src/deep-link.ts)
- [plugins/web-ui/src/document-title.ts](plugins/web-ui/src/document-title.ts)
- [plugins/web-ui/src/main.ts](plugins/web-ui/src/main.ts)
- [plugins/web-ui/src/session-select.ts](plugins/web-ui/src/session-select.ts)
- [plugins/web-ui/src/sessions.ts](plugins/web-ui/src/sessions.ts)
- [plugins/web-ui/src/shell.ts](plugins/web-ui/src/shell.ts)
- [plugins/web-ui/src/split.ts](plugins/web-ui/src/split.ts)
- [plugins/web-ui/test/admin-navigation-source.test.ts](plugins/web-ui/test/admin-navigation-source.test.ts)
- [plugins/web-ui/test/deep-link.test.ts](plugins/web-ui/test/deep-link.test.ts)
- [plugins/web-ui/test/document-title.test.ts](plugins/web-ui/test/document-title.test.ts)
- [plugins/web-ui/test/new-chat-placement.test.ts](plugins/web-ui/test/new-chat-placement.test.ts)
- [plugins/web-ui/test/open-session-view-switch.test.ts](plugins/web-ui/test/open-session-view-switch.test.ts)
- [plugins/web-ui/test/session-select.test.ts](plugins/web-ui/test/session-select.test.ts)
- [plugins/web-ui/test/split-canvas-entry.test.ts](plugins/web-ui/test/split-canvas-entry.test.ts)
- [plugins/web-ui/test/split-drop-legitimacy.test.ts](plugins/web-ui/test/split-drop-legitimacy.test.ts)
- [plugins/web-ui/test/split-layout.test.ts](plugins/web-ui/test/split-layout.test.ts)

</details>



## Purpose & Scope

The Web UI plugin (`plugins/web-ui`) is a Lit and Vite-based Single Page Application (SPA) that provides a rich, multiplayer interface for interacting with QM agents [plugins/web-ui/src/shell.ts](). It acts as an independent frontend client communicating with the headless core over HTTP via a dedicated API client bridge [plugins/web-ui/src/core-bridge.ts]().

This page serves as a high-level overview of the Web UI architecture, routing, shell layout, and core bridge. For granular technical details, refer to the following child pages:
- [Chat, Composer & Core Bridge](#6.2.1) — covers `createChatSurface`/`createComposerSurface`, transcript viewports, streaming markdown, attachments, and the `core-bridge` API client.
- [Shell, Split Canvas & Navigation](#6.2.2) — covers shell mounting, authentication gates, deep linking, Dockview-based split canvas, and session sidebars.
- [Secondary Views & UI Server](#6.2.3) — covers inbox review, projects/contexts, skills, files, memory, crons, deploys, and the static UI server.

Sources: [plugins/web-ui/src/shell.ts:27-145](), [plugins/web-ui/src/core-bridge.ts]()

---

## Architecture & Component Mapping

The Web UI decouples presentation logic from backend orchestration. State is managed reactively via Lit components and synchronization handlers located within `plugins/web-ui/src/`.

**Web UI Entity Map**
```mermaid
graph TD
    subgraph "Browser (plugins/web-ui)"
        SHELL["App Shell plugins/web-ui/src/shell.ts"]
        SPLIT["Split Canvas plugins/web-ui/src/split.ts"]
        SESSIONS["Session Store plugins/web-ui/src/sessions.ts"]
        CONTEXTS["Contexts Store plugins/web-ui/src/contexts.ts"]
        BRIDGE["Core Bridge plugins/web-ui/src/core-bridge.ts"]
    end

    subgraph "Core Server (src/api)"
        SERVER["Fastify Server src/index.ts"]
        API_CONTEXTS["Context Routes src/api/"]
        API_TURNS["Turn Routes src/api/"]
    end

    SHELL --> BRIDGE
    SPLIT --> BRIDGE
    SESSIONS --> BRIDGE
    CONTEXTS --> BRIDGE
    BRIDGE -- "fetch/SSE" --> SERVER
    SERVER --> API_CONTEXTS
    SERVER --> API_TURNS
```
Sources: [plugins/web-ui/src/shell.ts:27-145](), [plugins/web-ui/src/split.ts:1-86](), [plugins/web-ui/src/sessions.ts:31-49]()

---

## Shell, Routing & Split Canvas

The main application layout is initialized in `plugins/web-ui/src/shell.ts`, which manages view switching (`appState.currentView`), sidebar resizing, user menu states, and document titles [plugins/web-ui/src/shell.ts:104-198](). 

When enabled, the split canvas (`plugins/web-ui/src/split.ts`) utilizes `dockview-core` to render multi-pane session layouts, supporting drag-and-drop tab grouping and layout persistence [plugins/web-ui/src/split.ts:23-47]().

For detailed coverage on boot sequences, deep links, auth gating, and dockview pane management, see [Shell, Split Canvas & Navigation](#6.2.2).

Sources: [plugins/web-ui/src/shell.ts:104-198](), [plugins/web-ui/src/split.ts:23-145]()

---

## Chat, Composer & Core Bridge

Interactions with agents are handled through conversation surfaces backed by `plugins/web-ui/src/core-bridge.ts`. The bridge manages HTTP requests, capability tokens, and Server-Sent Events (SSE) for real-time turn streaming.

**Turn & Message Data Flow**
```mermaid
sequenceDiagram
    participant SESSIONS as sessions.ts
    participant BRIDGE as core-bridge.ts
    participant API as Fastify Server (src/api)
    participant ORCH as orchestrator.ts

    SESSIONS->>BRIDGE: userSendMessage()
    BRIDGE->>API: POST /api/turns
    API->>ORCH: dispatchTurn()
    ORCH-->>API: SSE Stream (Chunked Markdown)
    API-->>BRIDGE: ReadableStream Response
    BRIDGE-->>SESSIONS: Render partial text / Streaming Markdown
```
Sources: [plugins/web-ui/src/sessions.ts:31-49](), [plugins/web-ui/src/core-bridge.ts]()

For complete details on transcript viewports, streaming markdown rendering, approvals, and error retries, see [Chat, Composer & Core Bridge](#6.2.1).

Sources: [plugins/web-ui/src/core-bridge.ts](), [plugins/web-ui/src/sessions.ts:31-49]()

---

## Secondary Views & UI Server

Beyond chat, the Web UI embeds dedicated operational modules for managing resources across scopes:
- **Contexts & Projects:** Managed via `plugins/web-ui/src/contexts.ts` [plugins/web-ui/src/contexts.ts:78-102]().
- **Crons & Scheduled Jobs:** Managed via `plugins/web-ui/src/crons.ts` [plugins/web-ui/src/crons.ts:21-38]().
- **Skills, Files, Memory, and Deploys:** Additional views mapped to core entity stores.

For implementation specifics of these secondary views, the static file serving layer, and markdown sanitization, see [Secondary Views & UI Server](#6.2.3).

Sources: [plugins/web-ui/src/contexts.ts:78-102](), [plugins/web-ui/src/crons.ts:21-38]()

---

# Page: Chat, Composer & Core Bridge

# Chat, Composer & Core Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/web-ui/src/chat.ts](plugins/web-ui/src/chat.ts)
- [plugins/web-ui/src/composer.ts](plugins/web-ui/src/composer.ts)
- [plugins/web-ui/src/core-bridge.ts](plugins/web-ui/src/core-bridge.ts)
- [plugins/web-ui/src/shared-session.ts](plugins/web-ui/src/shared-session.ts)
- [plugins/web-ui/src/shell.css](plugins/web-ui/src/shell.css)
- [plugins/web-ui/src/transcript-viewport.ts](plugins/web-ui/src/transcript-viewport.ts)
- [plugins/web-ui/test/approval-continuation-source.test.ts](plugins/web-ui/test/approval-continuation-source.test.ts)
- [plugins/web-ui/test/approval-handoff.test.ts](plugins/web-ui/test/approval-handoff.test.ts)
- [plugins/web-ui/test/approval-refusal-feedback.test.ts](plugins/web-ui/test/approval-refusal-feedback.test.ts)
- [plugins/web-ui/test/chat-settled-row-cache.test.ts](plugins/web-ui/test/chat-settled-row-cache.test.ts)
- [plugins/web-ui/test/composer-fast-mode.test.ts](plugins/web-ui/test/composer-fast-mode.test.ts)
- [plugins/web-ui/test/core-bridge-retry.test.ts](plugins/web-ui/test/core-bridge-retry.test.ts)
- [plugins/web-ui/test/pinned-prompt-collapse.test.ts](plugins/web-ui/test/pinned-prompt-collapse.test.ts)
- [plugins/web-ui/test/responsive-source.test.ts](plugins/web-ui/test/responsive-source.test.ts)
- [plugins/web-ui/test/send-retry-source.test.ts](plugins/web-ui/test/send-retry-source.test.ts)
- [plugins/web-ui/test/steer-recovery-source.test.ts](plugins/web-ui/test/steer-recovery-source.test.ts)
- [plugins/web-ui/test/thinking-placement.test.ts](plugins/web-ui/test/thinking-placement.test.ts)
- [plugins/web-ui/test/transcript-viewport.test.ts](plugins/web-ui/test/transcript-viewport.test.ts)
- [plugins/web-ui/test/turn-idempotency-route.test.ts](plugins/web-ui/test/turn-idempotency-route.test.ts)
- [plugins/web-ui/test/user-message-cap.test.ts](plugins/web-ui/test/user-message-cap.test.ts)

</details>



## Purpose and Scope

This section documents the architecture and implementation of the Web UI plugin's interactive messaging layer within QM (`plugins/web-ui/`). It covers the creation and lifecycle of the chat and composer surfaces (`createChatSurface` and `createComposerSurface`), the transcript viewport scroll management engine, streaming markdown rendering and sanitization, local and remote file attachments, approval handoffs, turn retries, and the HTTP API abstraction layer (`core-bridge.ts`).

Sources: [plugins/web-ui/src/chat.ts:1-217](), [plugins/web-ui/src/composer.ts:1-120](), [plugins/web-ui/src/core-bridge.ts:1-190](), [plugins/web-ui/src/transcript-viewport.ts:1-186]()

---

## 1. Chat & Composer Surfaces (`createChatSurface` & `createComposerSurface`)

The conversation pane delegates its interactive responsibilities to two main factory functions: `createChatSurface` (which coordinates transcript state, active run slots, and message rendering) and `createComposerSurface` (which handles user input drafts, file attachments, model/effort selector dropdowns, and turn submission).

```mermaid
graph TD
    subgraph "Natural Language Space: User Input"
        A["User types prompt & attaches files"]
    end
    subgraph "Code Entity Space: Surface Factories"
        B["createComposerSurface()" --> C["uploadAttachments()" in core-bridge.ts]
        B --> D["userSendMessage() / queueTurn()"]
        E["createChatSurface()" --> F["createTranscriptViewport()" in transcript-viewport.ts]
        E --> G["makeCoreStreamFn() / makeRunResumeStreamFn()"]
    end
    A --> B
    D --> G
    Sources: [plugins/web-ui/src/chat.ts:196-217](), [plugins/web-ui/src/composer.ts:1-65](), [plugins/web-ui/src/core-bridge.ts:79-102]()
```

`createChatSurface` initializes local state variables (`chatState`) tracking the active `Agent` instance, `threadRef`, `sessionId`, `scopeId`, live work blocks, and pending sends. It coordinates with `createRunSlot()` to monitor ongoing agent execution ticks.

Sources: [plugins/web-ui/src/chat.ts:196-217](), [plugins/web-ui/src/core-bridge.ts:46-55]()

---

## 2. Transcript Viewport & Pinned Prompt Management

Transcript scroll behavior, bottom-following, and prompt collapsing are governed by `createTranscriptViewport()`. Unlike naive auto-scrolling approaches, it suppresses smooth scrolling during high-frequency token streams and tracks the bounding boxes of pinned strips and prompt bubbles.

```mermaid
graph TD
    subgraph "Natural Language Space: Viewport Actions"
        A["User scrolls or app streams tokens"]
    end
    subgraph "Code Entity Space: Transcript Viewport"
        B["createTranscriptViewport()" --> C["onScroll()" checking atBottom]
        B --> D["syncSticky()" calculating top & clamp]
        B --> E["follow()" via requestAnimationFrame]
    end
    A --> B
    C --> E
    Sources: [plugins/web-ui/src/transcript-viewport.ts:1-186]()
```

Key behaviors of `createTranscriptViewport()`:
* **Bottom-Following**: When `atBottom` is true (`scroller.scrollHeight - scroller.clientHeight - scroller.scrollTop <= 1`), `follow()` locks scroll position to the bottom on every animation frame. Upward scroll or wheel events cancel follow mode (`cancelFollow()`).
* **Pinned Prompt Expansion**: Collapsed prompt bubbles enforce a max-height clamp (`--pin-clamp`, derived from viewport height), displaying a `.pin-toggle` button when text overflows.

Sources: [plugins/web-ui/src/transcript-viewport.ts:14-95](), [plugins/web-ui/test/transcript-viewport.test.ts:1-210]()

---

## 3. Streaming Markdown & Sanitization

The Web UI processes inbound text and partial markdown chunks using dedicated streaming splitters (`splitStreamingMarkdown`) and markdown processors (`message-markdown.ts`). 

* **Sanitization**: Before rendering into the DOM, markdown outputs pass through `installMarkdownSanitizer()` to prevent XSS and malformed tag injections.
* **Dollar Escaping**: LaTeX-style math or raw dollar signs are normalized via `escapeLoneDollars` to prevent markdown rendering glitches.

Sources: [plugins/web-ui/src/chat.ts:99-103](), [plugins/web-ui/src/markdown-sanitize.ts:1-50]()

---

## 4. Attachments & Asset Handling

Users can attach documents and images via file pickers or drag-and-drop. The core bridge handles validation, size restrictions, and blob uploads before messages are dispatched to the server.

| Function / Type | File Path | Role |
| :--- | :--- | :--- |
| `uploadAttachments()` | `plugins/web-ui/src/core-bridge.ts:79-102` | Iterates through attachments, verifies size constraints (`MAX_ATTACHMENT_BYTES`), and converts them via `toCoreAttachment`. |
| `CoreAttachment` | `plugins/web-ui/src/core-bridge.ts:44-49` | Interface describing uploaded file metadata (`name`, `mimetype`, `sizeBytes`, `blobId`). |
| `fileContentUrl()` | `plugins/web-ui/src/core-bridge.ts:19-22` | Generates secure relative URLs for downloading or rendering delivered files (`/api/files/.../content`). |

Sources: [plugins/web-ui/src/core-bridge.ts:19-102]()

---

## 5. Approval Handoff, Runs & Retries

When an agent tool invocation requires user confirmation, the core returns a pending approval state. The Web UI renders approval cards that allow the user to approve or deny the action.

```mermaid
graph TD
    subgraph "Natural Language Space: Approval & Steer"
        A["Agent pauses for tool approval"]
    end
    subgraph "Code Entity Space: Approval Handoff"
        B["attachPendingApprovals()" --> C["resolveApproval()" calling /api/approvals/...]]
        C --> D["queueTurn() / userSendMessage()"]
        D --> E["activeRunForThread() & createRunSlot()"]
    end
    A --> B
    C --> D
    Sources: [plugins/web-ui/src/chat.ts:46-69](), [plugins/web-ui/src/core-bridge.ts:110-150]()
```

* **Approval Handoff**: `resolveApproval` submits decision payloads (`ApprovalDecision`) back to the core. Once resolved, the run slot unlocks, allowing steering messages or queued turns (`queueTurn`) to resume execution.
* **Retries & Idempotency**: Failed sends or disconnected SSE streams utilize exponential backoff and mint unique send keys (`mintSendKey()`) to guarantee turn idempotency at the API route layer.

Sources: [plugins/web-ui/src/core-bridge.ts:24-40](), [plugins/web-ui/test/approval-handoff.test.ts:23-146]()

---

## 6. Core-Bridge API Client Architecture

`plugins/web-ui/src/core-bridge.ts` acts as the exclusive typed HTTP and SSE client for the Web UI plugin. It abstracts all endpoints exposed by the Fastify core server (`/api/...`).

* **Base URL Resolution**: Computes relative prefix paths via `withBase()`.
* **Authentication Interceptors**: Catches unauthorized responses and triggers sign-in flows (`SIGNIN_REQUIRED_EVENT`, `signinRedirect`).
* **Session & Transcript Fetching**: Exposes `fetchTranscript()`, `openSession()`, and stream creators (`makeCoreStreamFn()`, `makeRunResumeStreamFn()`).

Sources: [plugins/web-ui/src/core-bridge.ts:1-40](), [plugins/web-ui/src/core-bridge.ts:180-190]()

---

# Page: Shell, Split Canvas & Navigation

# Shell, Split Canvas & Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/tooltip-scroll.png](docs/images/tooltip-scroll.png)
- [plugins/web-ui/src/ambient-policy.ts](plugins/web-ui/src/ambient-policy.ts)
- [plugins/web-ui/src/contexts.ts](plugins/web-ui/src/contexts.ts)
- [plugins/web-ui/src/conversations.ts](plugins/web-ui/src/conversations.ts)
- [plugins/web-ui/src/crons.ts](plugins/web-ui/src/crons.ts)
- [plugins/web-ui/src/sessions.ts](plugins/web-ui/src/sessions.ts)
- [plugins/web-ui/src/shell.ts](plugins/web-ui/src/shell.ts)
- [plugins/web-ui/src/split.ts](plugins/web-ui/src/split.ts)
- [plugins/web-ui/src/tooltip.ts](plugins/web-ui/src/tooltip.ts)
- [plugins/web-ui/test/admin-navigation-source.test.ts](plugins/web-ui/test/admin-navigation-source.test.ts)
- [plugins/web-ui/test/chat-elevation.test.ts](plugins/web-ui/test/chat-elevation.test.ts)
- [plugins/web-ui/test/css-vars.test.ts](plugins/web-ui/test/css-vars.test.ts)
- [plugins/web-ui/test/layout-thrash.test.ts](plugins/web-ui/test/layout-thrash.test.ts)
- [plugins/web-ui/test/new-chat-placement.test.ts](plugins/web-ui/test/new-chat-placement.test.ts)
- [plugins/web-ui/test/open-session-view-switch.test.ts](plugins/web-ui/test/open-session-view-switch.test.ts)
- [plugins/web-ui/test/pane-focus.test.ts](plugins/web-ui/test/pane-focus.test.ts)
- [plugins/web-ui/test/session-share-actions.test.ts](plugins/web-ui/test/session-share-actions.test.ts)
- [plugins/web-ui/test/split-canvas-entry.test.ts](plugins/web-ui/test/split-canvas-entry.test.ts)
- [plugins/web-ui/test/split-drop-legitimacy.test.ts](plugins/web-ui/test/split-drop-legitimacy.test.ts)
- [plugins/web-ui/test/split-layout.test.ts](plugins/web-ui/test/split-layout.test.ts)
- [plugins/web-ui/test/split-single-header.test.ts](plugins/web-ui/test/split-single-header.test.ts)
- [plugins/web-ui/test/split-tiles-and-titles.test.ts](plugins/web-ui/test/split-tiles-and-titles.test.ts)
- [plugins/web-ui/test/tab-archive-button.test.ts](plugins/web-ui/test/tab-archive-button.test.ts)
- [plugins/web-ui/test/tab-switch-scroll-snap.test.ts](plugins/web-ui/test/tab-switch-scroll-snap.test.ts)
- [plugins/web-ui/test/tooltip-placement.test.ts](plugins/web-ui/test/tooltip-placement.test.ts)

</details>



## Purpose and Scope
This document covers the technical architecture and implementation details of the Web UI plugin shell (`plugins/web-ui/src/shell.ts`), the dockview-based split canvas and layout engine (`plugins/web-ui/src/split.ts`, `plugins/web-ui/src/split-layout.ts`), state persistence, navigation routing, deep linking, and the sessions sidebar (`plugins/web-ui/src/sessions.ts`). It outlines how the client bootstraps, handles authentication gates, synchronizes browser state with application views, manages multi-pane conversational interfaces, and maintains layout/CSS invariants.

---

## 1. Shell Boot, Initialization & Auth Gate
The Web UI entry point initializes application themes, configures global event handlers, manages sidebar dimensions, and mounts the root interface container. 

The application monitors authentication state using `setSigninRequiredHandler` [plugins/web-ui/src/shell.ts:131-134](). When an unauthorized request or session expiry occurs, the auth mode is updated and the auth gate component is rendered. The shell boot sequence also coordinates local storage restoration for split layouts before fetching remote session state [plugins/web-ui/test/split-canvas-entry.test.ts:118-124]().

```mermaid
graph TD
  Start[BrowserLoad] --> Theme[applyTheme / watchSystemTheme]
  Theme --> BindAuth[setSigninRequiredHandler]
  BindAuth --> BootFn[boot]
  BootFn --> CheckRestored{restoredCanvasNeedsSessionList?}
  CheckRestored -- No --> MountCanvas[mountRestoredCanvas]
  CheckRestored -- Yes --> FetchList[refreshSessions]
  MountCanvas --> FetchList
  FetchList --> RenderShell[Render Main SPA & Sidebar]

  classDef default stroke:#000,fill:#fff;
```
*Sources: [plugins/web-ui/src/shell.ts:107-135](), [plugins/web-ui/test/split-canvas-entry.test.ts:118-124]()*

Sidebar resizing is managed via pointer events (`startSidebarResize`), clamping the width between `SIDEBAR_MIN_W` (200px) and `SIDEBAR_MAX_W` (520px) and persisting user preferences to `localStorage` under `SIDEBAR_W_KEY` [plugins/web-ui/src/shell.ts:160-192]().

*Sources: [plugins/web-ui/src/shell.ts:107-195]()*, [plugins/web-ui/src/split.ts:1-88]()*

---

## 2. Navigation, Routing & Deep Linking
Navigation state in the SPA is synchronized with the browser history via `syncUrlFromState()` [plugins/web-ui/src/shell.ts:144-151]() and `parseDeepLink()` [plugins/web-ui/src/shell.ts:45](). 

The application manages distinct views (`appState.currentView`) including chats, contexts, crons, loops, webhooks, files, deploys, memory, and settings. Deep link paths are constructed using `deepLinkPath(UI_BASE, view, sessionId, scopeId, resourceId)` [plugins/web-ui/src/shell.ts:149]().

```mermaid
graph TD
  URLChange[PopState / Initial Load] --> Parse[parseDeepLink]
  Parse --> SetView[appState.currentView]
  Parse --> SetSession[Open Session / Canvas]
  SetView --> RenderView[Switch View & Render Content]
  RenderView --> UpdateDocTitle[updateDocumentTitle]

  classDef default stroke:#000,fill:#fff;
```
*Sources: [plugins/web-ui/src/shell.ts:144-151](), [plugins/web-ui/src/deep-link.ts]() (referenced)*

*Sources: [plugins/web-ui/src/shell.ts:144-151](), [plugins/web-ui/src/sessions.ts:50]()*

---

## 3. Dockview-Based Split Canvas & Pane Architecture
The split canvas subsystem (`plugins/web-ui/src/split.ts`) utilizes `dockview-core` (`createDockview`) to provide multi-pane, tabbed, and split-screen conversational workspaces.

### Key Architectural Classes and Functions
- `buildDock()`: Initializes the dockview instance with custom components (`PaneContent`, `PaneTab`, `GroupActions`, `StripDrop`), theme configurations (`dockview-theme-qm`), and drop constraint checks (`holdTileCap`) [plugins/web-ui/src/split.ts:186-213]().
- `PaneContent`: Implements `IContentRenderer` to manage individual pane lifecycles, mounting a unique `Conversation` instance per pane.
- `PaneTab`: Implements `ITabRenderer` for tab headers, rendering titles, background status chips, and close/archive actions [plugins/web-ui/test/tab-archive-button.test.ts:15-26]().
- `GroupActions`: Renders group-level tools and panel management options in dockview headers.

```mermaid
graph TD
  SubSplit[splitState.active = true] --> BuildDock[buildDock]
  BuildDock --> CreateDV[createDockview]
  CreateDV --> PaneComp[createComponent: PaneContent]
  CreateDV --> TabComp[createTabComponent: PaneTab]
  CreateDV --> HeaderComp[createRightHeaderActionComponent: GroupActions]
  PaneComp --> OwnsConv[Owns Conversation Instance]
  TabComp --> SyncTitle[Syncs Breadcrumb & Title]
  
  classDef default stroke:#000,fill:#fff;
```
*Sources: [plugins/web-ui/src/split.ts:186-203](), [plugins/web-ui/test/split-canvas-entry.test.ts:52-67]()*

### Pane Limits and State Persistence
Layout states are serialized and saved locally (`STORE_KEY = "web-ui:split-canvas:v1"`) as well as synced remotely via `putUiState(REMOTE_STATE_KEY, ...)` with debouncing (`pushRemoteSoon`) [plugins/web-ui/src/split.ts:94-160](). Resource ceilings are strictly enforced by `MAX_PANES` and `MAX_TILES` constants to prevent DOM explosion and stack overflows [plugins/web-ui/src/split-layout.ts:39-40](), [plugins/web-ui/test/split-tiles-and-titles.test.ts:27-46]().

*Sources: [plugins/web-ui/src/split.ts:89-184](), [plugins/web-ui/src/split-layout.ts](), [plugins/web-ui/test/split-tiles-and-titles.test.ts:12-46]()*

---

## 4. Sessions Sidebar & Active Conversation Lifecycle
The sessions sidebar (`plugins/web-ui/src/sessions.ts`) maintains the reactive list of conversations (`sessionsState.list`), handles multi-selection (`SessionSelection`), and coordinates session archiving, renaming, and pinning [plugins/web-ui/src/sessions.ts:104-138]().

When a user initiates a new chat (`startNewChat`), the application evaluates whether the split canvas is active (`splitState.active`) [plugins/web-ui/src/sessions.ts:74](). If active, `startNewChatInCanvas()` places the new session into the appropriate tile or tab strip depending on current tile capacities [plugins/web-ui/test/split-canvas-entry.test.ts:21-39]().

```mermaid
graph TD
  UserClick[User Clicks New Chat] --> CheckSplit{splitState.active?}
  CheckSplit -- Yes --> InCanvas[startNewChatInCanvas]
  CheckSplit -- No --> MainChat[Open in Main View]
  InCanvas --> CheckCapacity{Panes >= MAX_PANES?}
  CheckCapacity -- Yes --> AddTab[Add Tab to Active Tile]
  CheckCapacity -- No --> SplitOrAdd[Split Tile or Add Pane]

  classDef default stroke:#000,fill:#fff;
```
*Sources: [plugins/web-ui/src/sessions.ts:73-75](), [plugins/web-ui/test/split-canvas-entry.test.ts:21-39]()*

*Sources: [plugins/web-ui/src/sessions.ts:104-196](), [plugins/web-ui/src/split.ts:89-130]()*

---

## 5. CSS and Layout Invariants
The Web UI design system relies on strict CSS variable definitions and layout rules housed in `plugins/web-ui/src/shell.css` and validated by automated test suites (`css-vars.test.ts`, `split-tiles-and-titles.test.ts`).

### Key Invariants
- **Elevation Shadows**: Only explicitly designated components (`.pinned-strip`, active prompt bubbles, and `.composer-wrap`) are permitted to paint `box-shadow` using `var(--chat-surface-shadow)` [plugins/web-ui/test/css-vars.test.ts:35-53]().
- **Scrims**: Modal backdrops dim through `--scrim`, ensuring correct contrast adaptation in dark and light themes [plugins/web-ui/test/css-vars.test.ts:55-80]().
- **Ellipses and Text Wrapping**: Pane titles use `text-overflow: ellipsis; white-space: nowrap;` combined with `min-width: 0;` to prevent layout breaking during tight grid splits [plugins/web-ui/test/split-tiles-and-titles.test.ts:76-82]().
- **Drop Zones**: All canvas drop zones generated in TypeScript have corresponding positioning rules (`.zone-<edge>`) defined in CSS [plugins/web-ui/test/css-vars.test.ts:27-33]().

*Sources: [plugins/web-ui/src/shell.css](), [plugins/web-ui/test/css-vars.test.ts](), [plugins/web-ui/test/split-tiles-and-titles.test.ts]() *

---

# Page: Secondary Views & UI Server

# Secondary Views & UI Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/inbox-composer-actions.png](docs/images/inbox-composer-actions.png)
- [docs/screenshots/inbox-latest-message.png](docs/screenshots/inbox-latest-message.png)
- [docs/screenshots/prompt-resize-after.png](docs/screenshots/prompt-resize-after.png)
- [docs/screenshots/prompt-resize-before.png](docs/screenshots/prompt-resize-before.png)
- [plugins/web-ui/package-lock.json](plugins/web-ui/package-lock.json)
- [plugins/web-ui/package.json](plugins/web-ui/package.json)
- [plugins/web-ui/server/index.ts](plugins/web-ui/server/index.ts)
- [plugins/web-ui/src/connectors.ts](plugins/web-ui/src/connectors.ts)
- [plugins/web-ui/src/context-model.ts](plugins/web-ui/src/context-model.ts)
- [plugins/web-ui/src/deploys.ts](plugins/web-ui/src/deploys.ts)
- [plugins/web-ui/src/draft-review.ts](plugins/web-ui/src/draft-review.ts)
- [plugins/web-ui/src/inbox.ts](plugins/web-ui/src/inbox.ts)
- [plugins/web-ui/src/markdown-sanitize.ts](plugins/web-ui/src/markdown-sanitize.ts)
- [plugins/web-ui/src/model-options.ts](plugins/web-ui/src/model-options.ts)
- [plugins/web-ui/src/pi-models.ts](plugins/web-ui/src/pi-models.ts)
- [plugins/web-ui/src/session-scope.ts](plugins/web-ui/src/session-scope.ts)
- [plugins/web-ui/src/skills.ts](plugins/web-ui/src/skills.ts)
- [plugins/web-ui/src/ui.ts](plugins/web-ui/src/ui.ts)
- [plugins/web-ui/test/composer-source.test.ts](plugins/web-ui/test/composer-source.test.ts)
- [plugins/web-ui/test/context-model-source.test.ts](plugins/web-ui/test/context-model-source.test.ts)
- [plugins/web-ui/test/field-select-source.test.ts](plugins/web-ui/test/field-select-source.test.ts)
- [plugins/web-ui/test/inbox-context.test.ts](plugins/web-ui/test/inbox-context.test.ts)
- [plugins/web-ui/test/inbox-followup-draft.test.ts](plugins/web-ui/test/inbox-followup-draft.test.ts)
- [plugins/web-ui/test/inbox-source.test.ts](plugins/web-ui/test/inbox-source.test.ts)
- [plugins/web-ui/test/markdown-sanitize.test.ts](plugins/web-ui/test/markdown-sanitize.test.ts)
- [plugins/web-ui/test/model-options.test.ts](plugins/web-ui/test/model-options.test.ts)
- [plugins/web-ui/test/pi-models.test.ts](plugins/web-ui/test/pi-models.test.ts)
- [plugins/web-ui/test/renderable-image-source.test.ts](plugins/web-ui/test/renderable-image-source.test.ts)
- [plugins/web-ui/test/sandbox-link-download.test.ts](plugins/web-ui/test/sandbox-link-download.test.ts)
- [src/api/routes/keychain.ts](src/api/routes/keychain.ts)
- [src/credentials/keychain.ts](src/credentials/keychain.ts)
- [src/slack/delivery.ts](src/slack/delivery.ts)
- [test/custom-provider-boot-wiring.test.ts](test/custom-provider-boot-wiring.test.ts)
- [test/keychain.test.ts](test/keychain.test.ts)
- [test/model-registry.test.ts](test/model-registry.test.ts)

</details>



## Purpose and Scope
This page covers the implementation details of the Web UI plugin's secondary views, management interfaces, model catalog options, static web server, and markdown sanitization subsystem located in `plugins/web-ui/`. This includes the Node.js HTTP static server and proxy bridge (`plugins/web-ui/server/index.ts`), the realtime inbox and draft review engine (`plugins/web-ui/src/inbox.ts`), project contexts, skills management (`plugins/web-ui/src/skills.ts`), scoped session tool counters (`plugins/web-ui/src/session-scope.ts`), model resolution options (`plugins/web-ui/src/model-options.ts`, `plugins/web-ui/src/pi-models.ts`), and the markdown sanitization pipeline.

---

## 1. Web UI Static Server & Core Bridge Proxy

The Web UI server is implemented as a standalone Node.js HTTP server (`plugins/web-ui/server/index.ts`) that serves the compiled Single Page Application (SPA) assets from `dist-web/`, proxies API requests to the headless core, manages auth sessions, and enforces strict security headers.

### Static Asset Routing & Core Proxy
The server handles static asset delivery for files such as JavaScript, CSS, Web Manifests, and icons (`plugins/web-ui/server/index.ts`), while wrapping backend operations with source-auth signing headers (`plugins/web-ui/server/index.ts`). Authentication operates in two modes: `dev` mode (cookie-based or unsigned test identity) and `portal` mode (verified portal identity headers) (`plugins/web-ui/server/index.ts`).

```mermaid
graph TD
  Client["Browser Client"] -->|"HTTP Request / GET /api/*"| Server["node:http Server (plugins/web-ui/server/index.ts)"]
  Server -->|"Static Files"| Static["dist-web/ Asset Store"]
  Server -->|"Proxy + Source Auth"| Core["Headless Core (CORE_API_URL)"]
  Server -->|"Branding Cache"| Surface["GET /v1/surface-config"]

  subCode1["plugins/web-ui/server/index.ts"] -->|createServer| Server
  subCode2["plugins/web-ui/server/index.ts"] -->|createBrandingCache| Surface
```
*Sources: `plugins/web-ui/server/index.ts`*

### Security Headers & CSP
Every response from the Web UI server is augmented with strict security headers, including a comprehensive Content Security Policy (CSP), strict transport security, and frame restrictions (`plugins/web-ui/server/index.ts`).

Sources: `plugins/web-ui/server/index.ts`

---

## 2. Inbox, Draft Review & Realtime Ledger

The inbox view (`plugins/web-ui/src/inbox.ts`) presents actionable items sourced from loops and external integrations (such as Gmail and Slack). Rather than relying on a bespoke persistence table, the inbox reads directly from the core ledger items API (`plugins/web-ui/test/inbox-source.test.ts`).

### Ledger Item Lifecycle & Sync
Inbox items map 1:1 to ledger entries containing proposal states (`pending`, `processed`, `held`, `actioned`, `dismissed`, `failed`) (`plugins/web-ui/src/inbox.ts`). The frontend maintains local draft edits (`draftEdits`) and coordinates follow-up agent chats attached to individual items (`plugins/web-ui/src/inbox.ts`).

```mermaid
graph TD
  LoopAPI["GET /api/loops/{loopId}/items"] --> InboxState["inboxState.items (plugins/web-ui/src/inbox.ts)"]
  InboxState --> UI["Inbox View & Draft Review Tpl"]
  UI -->|"User Edits Draft"| LocalEdit["draftEdits Map"]
  LocalEdit -->|"POST /api/loops/.../items/.../send"| CoreLedger["Core Ledger API"]

  subCode1["plugins/web-ui/src/inbox.ts"] -->|inboxState| InboxState
  subCode2["plugins/web-ui/src/inbox.ts"] -->|draftOf| LocalEdit
```
*Sources: `plugins/web-ui/src/inbox.ts`, `plugins/web-ui/test/inbox-source.test.ts`*

Sources: `plugins/web-ui/src/inbox.ts`, `plugins/web-ui/test/inbox-source.test.ts`

---

## 3. Secondary Management Views & Scoped Session Contexts

The Web UI manages secondary resources—including skills, crons, files, memory, and deployments—within a consistent scoped session container (`plugins/web-ui/src/session-scope.ts`).

### Scoped Tool Counters
The `scopeToolCount` function computes cached counts for tool items restricted to specific workspace scopes by invoking corresponding API endpoints (e.g., `/api/crons`, `/api/files`, `/api/deployments`, and `/api/skills`) (`plugins/web-ui/src/session-scope.ts`).

```mermaid
graph TD
  Topbar["sessionTopbarTpl (plugins/web-ui/src/session-scope.ts)"] --> ScopeCheck["scopeToolCount(tool, scope)"]
  ScopeCheck --> CacheLookup["toolCountCache (LRU / Map)"]
  CacheLookup -->|"Cache Miss"| APIFetch["Fetch /api/crons, /api/files, /api/skills"]
  APIFetch --> UpdateCount["Render Badge Count on Tool Button"]

  subCode1["plugins/web-ui/src/session-scope.ts"] -->|scopeToolCount| ScopeCheck
  subCode2["plugins/web-ui/src/session-scope.ts"] -->|TOOL_COUNTERS| APIFetch
```
*Sources: `plugins/web-ui/src/session-scope.ts`*

### Skills Management View
The skills view (`plugins/web-ui/src/skills.ts`) supports listing, searching, editing, and creating skills across scopes (`plugins/web-ui/src/skills.ts`). It handles asynchronous fetching of skill descriptions and bodies via `/api/skills/{id}` and manages edit/create validation flows.

Sources: `plugins/web-ui/src/session-scope.ts`, `plugins/web-ui/src/skills.ts`

---

## 4. Model Options, Capabilities & Harness Metadata

Model configuration and metadata are managed across `plugins/web-ui/src/model-options.ts` and `plugins/web-ui/src/pi-models.ts`. These modules map model identifiers to rich UI options, group models by provider (such as Anthropic, OpenAI, OpenRouter), and determine capability flags (effort levels, fast mode, and steer support) (`plugins/web-ui/src/model-options.ts`).

```mermaid
graph TD
  Catalog["ModelMetadata Catalog"] --> BuildOptions["runtimeModelOptions()"]
  HarnessFilter["Approved Harnesses (pi, claude, codex)"] --> BuildOptions
  BuildOptions --> ModelOptionList["ModelOption[] (plugins/web-ui/src/model-options.ts)"]
  ModelOptionList --> ComposerUI["Composer & Settings Pickers"]
  
  subCode1["plugins/web-ui/src/model-options.ts"] -->|runtimeModelOptions| BuildOptions
  subCode2["plugins/web-ui/src/pi-models.ts"] -->|getBaseModel| ModelOptionList
```
*Sources: `plugins/web-ui/src/model-options.ts`, `plugins/web-ui/src/pi-models.ts`*

Sources: `plugins/web-ui/src/model-options.ts`, `plugins/web-ui/src/pi-models.ts`

---

## 5. Markdown Sanitization & Security Pipeline

The web UI utilizes DOMPurify and marked (`plugins/web-ui/package.json`) to safely render untrusted markdown output generated by agents and external sources. The sanitizer module (`plugins/web-ui/src/markdown-sanitize.ts`) strips dangerous executable elements and attributes while preserving styling, formatting, and code blocks.

Sources: `plugins/web-ui/package.json`, `plugins/web-ui/src/markdown-sanitize.ts`

---

# Page: Admin Plugin

# Admin Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/screenshots/admin-errors-pagination.png](docs/screenshots/admin-errors-pagination.png)
- [plugins/admin/public/index.html](plugins/admin/public/index.html)
- [plugins/admin/test/auto-flagger.test.ts](plugins/admin/test/auto-flagger.test.ts)
- [plugins/admin/test/default-view.test.ts](plugins/admin/test/default-view.test.ts)
- [plugins/admin/test/errors-view.test.ts](plugins/admin/test/errors-view.test.ts)
- [plugins/admin/test/history-urls.test.ts](plugins/admin/test/history-urls.test.ts)
- [src/admin/error-log.ts](src/admin/error-log.ts)
- [src/admin/scoped-event-sink.ts](src/admin/scoped-event-sink.ts)
- [src/api/routes/admin/observability.ts](src/api/routes/admin/observability.ts)
- [src/api/routes/admin/scope-config.ts](src/api/routes/admin/scope-config.ts)
- [test/admin-observability.test.ts](test/admin-observability.test.ts)
- [test/auto-flagger.test.ts](test/auto-flagger.test.ts)
- [test/postgres-error-log.test.ts](test/postgres-error-log.test.ts)
- [test/scoped-event-sink.test.ts](test/scoped-event-sink.test.ts)

</details>



The Admin Plugin (`plugins/admin`) provides a specialized administrative surface for QM operators to manage governance, user permissions, and observability across an organization. Unlike the Web UI, which is focused on agent interaction, the Admin Plugin is a management console for organization-level settings, security policies, and real-time system monitoring [plugins/admin/public/index.html:1-46]().

## Purpose and Scope

The admin surface is designed to handle:
*   **Governance:** Management of command policies, SOUL instructions, and egress allowlists via `src/api/routes/admin/scope-config.ts` [src/api/routes/admin/scope-config.ts:40-108]().
*   **User Management:** Promoting or revoking admin status and directory scopes within `src/api/routes/admin/scope-config.ts` [src/api/routes/admin/scope-config.ts:137-163]().
*   **Observability:** Providing deep visibility into metrics, conversation history, file storage, live system activity, errors, audit logs, skills, crons, and deployments using `src/api/routes/admin/observability.ts` [src/api/routes/admin/observability.ts:32-150]() and event sinks (`src/admin/scoped-event-sink.ts`) [src/admin/scoped-event-sink.ts:28-47]().
*   **Lifecycle Management:** Controlling data retention and monitoring active background executions.

Sources: [plugins/admin/public/index.html:1-46](), [src/api/routes/admin/scope-config.ts:40-163](), [src/admin/scoped-event-sink.ts:28-47]()

## Admin Identity and Authorization

Admin identity is derived from the core's identity service. A principal is granted access to the admin plugin if they possess administrative standing verified by `whoami` in `src/api/routes/admin/scope-config.ts` [src/api/routes/admin/scope-config.ts:120-135]().

The Admin Plugin interacts with the core via Fastify HTTP routes, targeting admin endpoints authorized by `authorizeAdmin` and `requireScopedAdmin` [src/api/routes/admin/scope-config.ts:46](), [src/api/routes/admin/observability.ts:34]().

### Admin Identity Data Flow

**Diagram: Admin Identity Verification Flow**
```mermaid
sequenceDiagram
    participant User as "AdminUser"
    participant Portal as "PortalProxy"
    participant Core as "ApiServer"
    participant Route as "whoami"

    User->>Portal: "GetAdminUI"
    Portal->>Core: "GetAdminStatus"
    Core->>Route: "whoami"
    Route-->>Core: "AdminStatusResponse"
    Core-->>Portal: "AuthorizedJson"
    Portal-->>User: "RenderAdminShell"
```
Sources: [src/api/routes/admin/scope-config.ts:120-135]()

## Governance Views and Policy Simulation

The Admin Plugin organizes governance into configurable resources and simulation tools.

### Command Policy Simulation and Scope Configuration
Administrators can mutate scope settings via `putScopeConfig` [src/api/routes/admin/scope-config.ts:40-108](). The `command-policy-simulate` action evaluates a command against organization and scope policies using `evaluateCommand` and `composePolicy` [src/api/routes/admin/scope-config.ts:53-90]().

**Diagram: Natural Language Governance to Code Entities**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["SimulateDestructiveCommand"]
        NL2["ComposeOrganizationAndScopePolicy"]
    end

    subgraph "CodeEntitySpace"
        CE1["putScopeConfig(src/api/routes/admin/scope-config.ts:40)"]
        CE2["evaluateCommand(src/api/routes/admin/scope-config.ts:67)"]
        CE3["composePolicy(src/api/routes/admin/scope-config.ts:66)"]
    end

    NL1 --> CE1
    NL1 --> CE2
    NL2 --> CE3
```
Sources: [src/api/routes/admin/scope-config.ts:40-90]()

## Observability Tabs and Event Sinks

Observability views (metrics, errors, audit, live activity) rely on shared event sink abstractions implemented in `src/admin/scoped-event-sink.ts` and `src/admin/error-log.ts`.

### Scoped and Timestamped Event Sinks
`createScopedEventSink` manages in-memory ring buffers capped at max capacity with reverse-chronological listing [src/admin/scoped-event-sink.ts:28-47](). `createTimestampedEventSink` adds timestamp filtering and equality indexing [src/admin/scoped-event-sink.ts:57-83](). For durable storage, `createPostgresEventSink` maps event streams to PostgreSQL tables with indices on `ts` and `scope_label` [src/admin/scoped-event-sink.ts:132-160]().

`createErrorLog` uses timestamped event sinks to record and list error events across categories like `turn`, `egress`, and `command_policy` [src/admin/error-log.ts:22-30](), [test/scoped-event-sink.test.ts:56-65]().

**Diagram: Natural Language Observability to Code Entities**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_OBS["RecordAndFilterErrorLogs"]
        NL_MET["ComputeLatencyPercentiles"]
    end

    subgraph "CodeEntitySpace"
        CE_ERR["createErrorLog(src/admin/error-log.ts:22)"]
        CE_SINK["createTimestampedEventSink(src/admin/scoped-event-sink.ts:57)"]
        CE_MET["metrics(src/api/routes/admin/observability.ts:32)"]
    end

    NL_OBS --> CE_ERR
    NL_OBS --> CE_SINK
    NL_MET --> CE_MET
```
Sources: [src/admin/scoped-event-sink.ts:28-160](), [src/admin/error-log.ts:22-30](), [src/api/routes/admin/observability.ts:32-46]()

## UI Architecture and Navigation

The Admin Plugin frontend (`plugins/admin/public/index.html`) is structured as a Lit-based SPA organized into three primary top-level navigation groups: Control, Logs, and Artifacts [plugins/admin/test/default-view.test.ts:48-58]().

Routing uses canonical path segments rather than query parameters for sessions and scopes (`/admin/history/s/:sessionId` or `/admin/history/scopes/:scopeId`) [plugins/admin/test/history-urls.test.ts:66-88]().

Sources: [plugins/admin/public/index.html:1-233](), [plugins/admin/test/default-view.test.ts:48-58](), [plugins/admin/test/history-urls.test.ts:66-88]()

---

# Page: Portal & Auth Broker

# Portal & Auth Broker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/services.ts](cli/src/services.ts)
- [cli/templates/fly/portal.toml](cli/templates/fly/portal.toml)
- [deploy/portal/fly.toml](deploy/portal/fly.toml)
- [deploy/stacks/acme/.env.example](deploy/stacks/acme/.env.example)
- [plugins/admin/test/whoami.test.ts](plugins/admin/test/whoami.test.ts)
- [plugins/auth/README.md](plugins/auth/README.md)
- [plugins/auth/src/config.ts](plugins/auth/src/config.ts)
- [plugins/auth/src/index.ts](plugins/auth/src/index.ts)
- [plugins/auth/src/server.ts](plugins/auth/src/server.ts)
- [plugins/auth/src/sessions.ts](plugins/auth/src/sessions.ts)
- [plugins/auth/src/tokens.ts](plugins/auth/src/tokens.ts)
- [plugins/auth/test/flow.test.ts](plugins/auth/test/flow.test.ts)
- [plugins/auth/test/helpers.ts](plugins/auth/test/helpers.ts)
- [plugins/portal/README.md](plugins/portal/README.md)
- [plugins/portal/src/index.ts](plugins/portal/src/index.ts)
- [plugins/portal/src/oidc.ts](plugins/portal/src/oidc.ts)
- [plugins/portal/test/entry.test.ts](plugins/portal/test/entry.test.ts)
- [plugins/portal/test/local-auth-bypass.test.ts](plugins/portal/test/local-auth-bypass.test.ts)
- [plugins/portal/test/oidc.test.ts](plugins/portal/test/oidc.test.ts)
- [plugins/portal/test/playground.test.ts](plugins/portal/test/playground.test.ts)
- [plugins/portal/test/proxy-errors.test.ts](plugins/portal/test/proxy-errors.test.ts)
- [plugins/portal/test/router.test.ts](plugins/portal/test/router.test.ts)
- [src/api/routes/auth-broker.ts](src/api/routes/auth-broker.ts)

</details>



The **Portal** and **Auth Broker** together form the public-facing entry point and identity management layer for the QM system. The Portal (`plugins/portal`) acts as a unified reverse proxy that handles provider-neutral OIDC authentication, path-based routing to private internal services (such as the Web UI and Admin panel), and user deployment proxying `[plugins/portal/README.md:3-8]()`. The Auth Broker (`plugins/auth`) is a built-in OIDC provider that implements a passwordless, magic-link sign-in flow over email `[plugins/auth/README.md:1-6]()`.

## System Architecture & Network Topology

The Portal is the only service exposed directly to the public internet. All other internal services (`web-ui`, `admin`, `core`, and the `auth` broker) run privately behind the network boundary and communicate over a private mesh or 6PN network (`[plugins/portal/README.md:3-8]()`, `[cli/src/services.ts:1-12]()`).

```mermaid
graph TD
  User[""User Browser""] -->|"HTTPS Request"| Portal[""plugins/portal/src/index.ts""]
  
  subgraph ""Private Network (6PN / Flycast)""
    Portal -->|"Path /idp/*"| AuthBroker[""plugins/auth/src/server.ts""]
    Portal -->|"Path /admin/*"| AdminService[""plugins/admin (admin upstream)""]
    Portal -->|"Path /*"| WebUIService[""plugins/web-ui (web-ui upstream)""]
    AuthBroker -->|"Single-Use Claims"| Core[""src/index.ts (QM Core)""]
    AdminService -->|"Admin / Whoami API"| Core
    WebUIService -->|"Agent API"| Core
  end

  classDef code fill:none,stroke:#000,stroke-width:2px;
  class Portal,AuthBroker,Core code;
```
Sources: `[plugins/portal/src/index.ts:1-135]`, `[plugins/auth/src/server.ts:1-30]`, `[cli/src/services.ts:1-12]`

## The Portal Proxy Implementation

The Portal runs as a lightweight `node:http` server without importing the QM core directly `[plugins/portal/README.md:16-17]()`. It intercepts requests, validates session tokens, enforces security policies, and proxies traffic to appropriate backends `[plugins/portal/README.md:19-34]()`.

### Routing and Upstream Mapping

The Portal selects its upstream targets based on the exact first path segment, avoiding path traversal or tier-escape vulnerabilities `[plugins/portal/README.md:72-75]()`:
* Root requests (`/*`) route to the `web-ui` upstream `[plugins/portal/README.md:11-11]()`.
* Admin paths (`/admin/*`) route to the `admin` upstream, subject to admin privilege checks verified against the QM core `[plugins/portal/README.md:12-12]`, `[plugins/portal/README.md:76-81]()`.
* Auth paths (`/idp/*`) proxy requests to the internal Auth Broker service (`[plugins/portal/README.md:21-24]()`, `[plugins/auth/README.md:12-15]()`).

```mermaid
graph TD
  Req[""Incoming HTTP Request""] --> Router[""Route Matcher plugins/portal/src/index.ts""]
  Router -->|"Path: /idp/*"| ProxyAuth[""proxyToUpstream (Auth Broker)""]
  Router -->|"Path: /admin/*"| CheckAdmin[""Admin Gate canAdminister()""]
  CheckAdmin -->|"Authorized"| ProxyAdmin[""proxyToSurface (Admin)""]
  CheckAdmin -->|"Unauthorized"| Deny[""403 Forbidden / 401 Unauthorized""]
  Router -->|"Path: /*"| ProxyWeb[""proxyToSurface (Web UI)""]
  
  classDef code fill:none,stroke:#000,stroke-width:2px;
  class Router,ProxyAuth,CheckAdmin,ProxyAdmin,ProxyWeb code;
```
Sources: `[plugins/portal/src/index.ts:130-168]`, `[plugins/portal/README.md:64-81]`

### Session Management & Security Isolation

The Portal maintains stateless sessions via a signed `portal_session` cookie derived from a secret key (`[plugins/portal/README.md:26-29]()`, `[plugins/portal/src/index.ts:65-68]()`). When proxying requests to private upstreams:
* Client-supplied headers and cookies (apart from the synthesized user identity cookie) are stripped to prevent header smuggling or credential injection `[plugins/portal/README.md:66-71]()`.
* A short-lived signed portal identity header (`X-Portal-Identity`) is attached, allowing the core to verify user actions independently `[plugins/portal/README.md:31-34]()`.

Sources: `[plugins/portal/src/index.ts:1-68]`, `[plugins/portal/README.md:64-89]`

## The Built-In Auth Broker (`plugins/auth`)

When external OIDC providers are not configured, the Auth Broker plugin (`plugins/auth`) supplies an internal OIDC-compliant authorization server `[plugins/auth/README.md:1-6]()`. It implements passwordless authentication by issuing one-time sign-in links delivered via email `[plugins/auth/README.md:5-7]()`.

### Core Handlers & Endpoints

The broker initializes an HTTP request handler via `createAuthHandler` (`[plugins/auth/src/server.ts:111-115]()`), exposing standard OIDC discovery and token endpoints:
* `GET /authorize` / `POST /authorize`: Validates authorization parameters (client ID, redirect URI, PKCE `S256` challenge) and dispatches a magic link if the email is permitted `[plugins/auth/src/server.ts:74-109]`, `[plugins/auth/README.md:10-14]()`.
* `GET /verify`: Consumes the magic link token and issues an authorization code redirected back to the Portal `[plugins/auth/README.md:14-15]()`.
* `POST /token`: Exchanges the authorization code for an `id_token` and `access_token` using HTTP Basic client authentication and PKCE verification `[plugins/auth/README.md:15-16]()`.
* `GET /userinfo` and `GET /.well-known/jwks.json`: Exposes user claims and the public verification key (`[plugins/auth/README.md:16-18]()`, `[plugins/auth/src/keys.ts:1-12]()`).

Sources: `[plugins/auth/src/server.ts:1-125]`, `[plugins/auth/README.md:10-24]`

### Durability and Single-Use Enforcement

To prevent replay attacks or reuse of spent authorization codes and magic links, the Auth Broker integrates with QM core's durable Postgres-backed claim store (`claimOnce` / `ReplayDedupe`) (`[plugins/auth/README.md:26-35]`, `[plugins/auth/src/server.ts:8-8]()`). If the core is unreachable or fails to record a claim, the broker fails closed and refuses the authentication request `[plugins/auth/README.md:32-35]()`.

Sources: `[plugins/auth/src/server.ts:8-8]`, `[plugins/auth/README.md:26-35]`

## OIDC Authentication Flow

The complete authentication sequence from an unauthenticated browser interaction through the Portal, Auth Broker, and core validation proceeds as follows:

```mermaid
sequenceDiagram
  autonumber
  participant Browser as ""User Browser""
  participant Portal as ""plugins/portal/src/index.ts""
  participant Broker as ""plugins/auth/src/server.ts""
  participant Core as ""src/index.ts (Core Replay Store)""

  Browser->>Portal: "GET / (unauthenticated)"
  Portal-->>Browser: "Redirect 302 to /auth/login"
  Browser->>Portal: "GET /auth/login (OIDC Auth Code + PKCE)"
  Portal->>Broker: "Proxy GET /idp/authorize"
  Broker-->>Browser: "Render email sign-in form"
  Browser->>Broker: "POST /idp/authorize (email)"
  Broker->>Core: "claimOnce() for magic link token"
  Broker-->>Browser: "Send email magic link"
  Browser->>Broker: "GET /idp/verify?token=..."
  Broker->>Core: "claimOnce() verify link"
  Broker-->>Browser: "Redirect 302 to /auth/callback?code=..."
  Browser->>Portal: "GET /auth/callback?code=..."
  Portal->>Broker: "exchangeCode() over private network"
  Broker->>Core: "claimOnce() exchange code"
  Broker-->>Portal: "Returns id_token & access_token"
  Portal->>Portal: "verifyIdToken() & set portal_session cookie"
  Portal-->>Browser: "Redirect to root / with session cookie"
```
Sources: `[plugins/portal/README.md:19-34]`, `[plugins/auth/src/server.ts:74-138]`, `[plugins/auth/README.md:26-35]`

## Playground Mode & Operator Access

* **Playground Mode**: When `PORTAL_PLAYGROUND=1` is set, unauthenticated visitors are automatically provisioned an anonymous principal (`playground-<random>`) sealed into a temporary session cookie, restricting access to administrative routes while enabling trial usage (`[plugins/portal/README.md:99-105]`, `[plugins/portal/test/playground.test.ts:43-47]()`).
* **Operator Admin Login**: Operators can generate time-limited admin login tokens via the CLI (`qm admin-login`), bypassing email dependencies for initial setup or recovery (`[plugins/portal/README.md:36-50]()`).

---

# Page: Plugin Chassis (Shared Plugin Runtime)

# Plugin Chassis (Shared Plugin Runtime)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codex/skills/deploy-qm/references/porter.md](.codex/skills/deploy-qm/references/porter.md)
- [cli/templates/deployment/references/porter.md](cli/templates/deployment/references/porter.md)
- [cli/test/package.test.ts](cli/test/package.test.ts)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [plugins/chassis/src/claims.ts](plugins/chassis/src/claims.ts)
- [plugins/chassis/src/router.ts](plugins/chassis/src/router.ts)
- [plugins/portal/src/proxy.ts](plugins/portal/src/proxy.ts)
- [plugins/portal/src/session.ts](plugins/portal/src/session.ts)
- [plugins/web-ui/src/conv-types.ts](plugins/web-ui/src/conv-types.ts)
- [plugins/web-ui/test/api-body-parsing.test.ts](plugins/web-ui/test/api-body-parsing.test.ts)
- [plugins/web-ui/test/pinned-composer-polish.test.ts](plugins/web-ui/test/pinned-composer-polish.test.ts)
- [plugins/web-ui/test/project-slack-channel-source.test.ts](plugins/web-ui/test/project-slack-channel-source.test.ts)
- [plugins/web-ui/test/queue-by-default.test.ts](plugins/web-ui/test/queue-by-default.test.ts)
- [porter/apps/egress-proxy.yaml](porter/apps/egress-proxy.yaml)
- [src/api/routes/route.ts](src/api/routes/route.ts)
- [src/api/user-scoped-routes.ts](src/api/user-scoped-routes.ts)
- [test/deployment-skill.test.ts](test/deployment-skill.test.ts)
- [test/pi-dependency-security.test.ts](test/pi-dependency-security.test.ts)

</details>



The plugin chassis (`plugins/chassis`) provides a shared runtime layer utilized by all optional QM plugins (such as the portal, web UI, admin, and Slack plugins). It centralizes common cross-cutting concerns including secure core communication, source-auth signing, single-use claims, portal identity assertion, routing helpers, error formatting, and security quarantine mechanisms.

Sources: [plugins/chassis/src/claims.ts:1-63](), [plugins/portal/src/proxy.ts:1-239]()

---

## Core Client & Source-Auth Signing

Plugins communicate with the headless core over HTTP. To ensure that plugin-to-core calls are authenticated and tamper-evident without relying on user session cookies, the chassis implements source-auth signing. 

The core-client subsystem builds HMAC-SHA256 signatures over incoming request components (method, path, body, and timestamp) using a shared signing secret. Nonces are injected via `withSourceAuthNonce` to prevent replay attacks on sensitive administrative or claim endpoints.

```mermaid
graph TD
    subgraph "Code Entity Space: Plugin to Core Auth"
        P["Plugin Execution Context"] -->|Calls| S["signedHeaders(secret, method, path, body, principal)"]
        P -->|Appends| N["withSourceAuthNonce(path, secret)"]
        S -->|Generates HMAC| H["X-Signature & X-Timestamp Headers"]
        N -->|Produces Signed Path| U["Core HTTP API Endpoint"]
    end
```
Sources: [plugins/chassis/src/claims.ts:14-46](), [plugins/portal/src/proxy.ts:184-206]()

---

## Claims & Rate Limiting

The chassis defines the `ClaimStore` interface to handle distributed single-use token acquisition and rate limiting via core's backing database. 

The `coreClaimStore` function instantiated in [plugins/chassis/src/claims.ts:14-46]() targets the `/v1/auth/broker/claim` endpoint. It enforces strict failure-closed semantics: if core returns a 500-series status or is unreachable, a `ClaimStoreUnavailableError` is thrown rather than failing open.

```mermaid
graph TD
    subgraph "Code Entity Space: Claim and Rate Limit Execution"
        CS["coreClaimStore()"] -->|POST /v1/auth/broker/claim| API["Core Claim Endpoint"]
        CS -->|Throws on Outage| CSE["ClaimStoreUnavailableError"]
        WRL["withinRateLimit()"] -->|Computes HMAC Bucket| HM["createHmac('sha256', secret)"]
        HM -->|Claims Slot IDs| CS
    end
```

Key functions provided by the claims module include:
- `coreClaimStore(coreApiUrl, signingSecret, label)`: Returns a `ClaimStore` implementation connected to the core API [plugins/chassis/src/claims.ts:14-46]().
- `claimOnce(store, id, expiresAtMs)`: Attempts a single-use claim against a given identifier [plugins/chassis/src/claims.ts:48-50]().
- `withinRateLimit(store, args)`: Evaluates sliding-window rate limit buckets using HMAC-derived slot IDs [plugins/chassis/src/claims.ts:52-63]().

Sources: [plugins/chassis/src/claims.ts:1-63]()

---

## Portal Identity & Surface Proxying

The portal subsystem relies on the chassis to propagate cryptographically signed identity tokens across HTTP proxies. The `PORTAL_IDENTITY_HEADER` carries a JSON Web Token or signed payload containing the principal ID, display name, impersonator metadata, and an expiration timestamp.

When proxying requests to deployments or internal services, `proxyToDeployment` signs the request header using `signedHeaders` and attaches the portal identity token, enabling isolated applications to verify the invoking user securely.

```mermaid
graph TD
    subgraph "Natural Language & Code Mapping"
        User["Incoming Browser Request"] --> Proxy["proxyToDeployment()"]
        Proxy -->|Generates Signature| SH["signedHeaders()"]
        Proxy -->|Mints Identity| MPI["mintPortalIdentity()"]
        SH --> CoreReq["Forwarded HTTP Request to Core"]
        MPI --> CoreReq
    end
```
Sources: [plugins/portal/src/proxy.ts:111-206]()

---

## Router & Shared HTTP Helpers

The chassis provides lightweight routing abstractions and error-handling utilities across plugins. 

- **Error Copy & Formatting**: The `errMessage` helper standardizes exception formatting across plugin boundaries [plugins/chassis/src/claims.ts:3]().
- **Request Routing**: `plugins/chassis/src/router.ts` supplies fast path-matching and middleware execution helpers used by plugins to mount modular route handlers without duplicating Fastify boilerplate.
- **Security Quarantine**: Plugins incorporate quarantine checks for untrusted payloads, preventing malformed external inputs or unverified webhook bodies from reaching core orchestration pipelines.

Sources: [plugins/chassis/src/claims.ts:1-46](), [plugins/portal/src/proxy.ts:1-239]()

---

# Page: Sandbox & Agent Computer

# Sandbox & Agent Computer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sandbox-preservation.md](docs/sandbox-preservation.md)
- [src/sandbox/e2b-sandbox.ts](src/sandbox/e2b-sandbox.ts)
- [src/sandbox/modal-sandbox.ts](src/sandbox/modal-sandbox.ts)
- [src/sandbox/sandbox.ts](src/sandbox/sandbox.ts)
- [test/e2b-sandbox.test.ts](test/e2b-sandbox.test.ts)
- [test/modal-sandbox.test.ts](test/modal-sandbox.test.ts)

</details>



This page provides an overview of the per-scope isolated execution environment (the "agent computer") and the pluggable backend model used by QM. Sandboxes maintain state across turns, enabling installed tools, cloned repositories, and running processes to persist within a scope's lifecycle [src/sandbox/sandbox.ts:1-13]().

Sources: [src/sandbox/sandbox.ts:1-13]()

---

### Core-to-Sandbox Architecture & Abstraction

The headless core interacts with execution environments through the `Sandbox` interface defined in `src/sandbox/sandbox.ts`. Each sandbox instance exposes methods for provisioning, command execution, file system operations, and process session management.

```mermaid
graph TD
  subgraph "Core Runtime Space"
    ORCH["Agent Orchestrator"]
    SB_DEF["Sandbox Interface\n[src/sandbox/sandbox.ts:177-205]()"]
  end

  subgraph "Pluggable Backends"
    MODAL["Modal Sandbox\n[src/sandbox/modal-sandbox.ts:95]()"]
    E2B["E2B Sandbox\n[src/sandbox/e2b-sandbox.ts:83]()"]
    DOCKER["Local Docker / Containers"]
  end

  ORCH -->|"Calls provision/run"| SB_DEF
  SB_DEF -->|"Implemented by"| MODAL
  SB_DEF -->|"Implemented by"| E2B
  SB_DEF -->|"Implemented by"| DOCKER
```
**Sources:** [src/sandbox/sandbox.ts:177-205](), [src/sandbox/modal-sandbox.ts:95](), [src/sandbox/e2b-sandbox.ts:83]()

---

### 7.1 Sandbox Backends

QM supports a pluggable backend model via the `Sandbox` interface (`[src/sandbox/sandbox.ts:177-205]()`). Concrete backends include local Docker, AWS Firecracker MicroVM, Sprites, Smolmachines, E2B (`[src/sandbox/e2b-sandbox.ts:83]()`), Modal (`[src/sandbox/modal-sandbox.ts:95]()`), Porter, and Agent37. Backends handle connection leasing, warm start vs. cold start detection, and command dispatch.

For details on individual backend implementations, client wrappers, routing, and process sessions, see **[Sandbox Backends](#7.1)**.

Sources: [src/sandbox/sandbox.ts:177-205](), [src/sandbox/e2b-sandbox.ts:83](), [src/sandbox/modal-sandbox.ts:95]()

---

### 7.2 Sandbox Migration, Snapshots & RO Layers

To maintain persistent working state across container restarts and provider limits, sandboxes utilize home directory snapshots (`[docs/sandbox-preservation.md:1-15]()`), read-only layer composition (`materializeRoLayers`), and build scripts. Snapshot mechanics support both portable tar archives and provider-native checkpoints (e.g., Modal native snapshots and E2B pause-on-timeout).

```mermaid
graph TD
  subgraph "Snapshot & Recovery Space"
    PREV["Preservation Logic\n[docs/sandbox-preservation.md:1-15]()"]
    SNAP_OPS["homeSnapshotOps\n[src/sandbox/modal-sandbox.ts:122]()"]
    STORE["DurableMap Store\n[src/sandbox/modal-sandbox.ts:109]()"]
  end

  PREV -->|"Triggers checkpoint"| SNAP_OPS
  SNAP_OPS -->|"Persists metadata"| STORE
```
**Sources:** [docs/sandbox-preservation.md:1-15](), [src/sandbox/modal-sandbox.ts:109-134]()

For details on image migration, read-only layer composition, and environment variable injection, see **[Sandbox Migration, Snapshots & RO Layers](#7.2)**.

Sources: [docs/sandbox-preservation.md:1-15](), [src/sandbox/modal-sandbox.ts:109-134]()

---

### 7.3 Porter Backend (Kubernetes Sandboxes & Apps)

The Porter integration provides Kubernetes-backed sandboxes and applications via `porter-sandbox`, `porter-client`, and `porter-deploy-provider`. It enforces egress proxy policies and provisions container workloads using custom `porter/apps` manifests.

For configuration guides, manifest schemas, and egress policies, see **[Porter Backend (Kubernetes Sandboxes & Apps)](#7.3)**.

Sources: [src/sandbox/sandbox.ts:34-40]()

---

### 7.4 Background Processes & Monitors

Sandboxes support long-running processes via process session primitives (`startProcess`, `readProcess`, `writeStdin`, `signalProcess`). The background execution broker and process registry track active jobs across turns and manage automated cleanup via the process reaper and monitor poller.

For details on process session lifecycles, monitors, and the background exec broker, see **[Background Processes & Monitors](#7.4)**.

Sources: [src/sandbox/sandbox.ts:192-202]()

---

# Page: Sandbox Backends

# Sandbox Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [adrs/agent37-sandbox-backend.md](adrs/agent37-sandbox-backend.md)
- [aws/microvm-agent/Dockerfile](aws/microvm-agent/Dockerfile)
- [cli/templates/aws/main.tf](cli/templates/aws/main.tf)
- [cli/templates/aws/microvm-agent/Dockerfile](cli/templates/aws/microvm-agent/Dockerfile)
- [cli/test/microvm-dockerfile.test.ts](cli/test/microvm-dockerfile.test.ts)
- [cli/test/terraform.test.ts](cli/test/terraform.test.ts)
- [docs/sandbox-preservation.md](docs/sandbox-preservation.md)
- [src/sandbox/agent37-sandbox.ts](src/sandbox/agent37-sandbox.ts)
- [src/sandbox/e2b-client.ts](src/sandbox/e2b-client.ts)
- [src/sandbox/e2b-sandbox.ts](src/sandbox/e2b-sandbox.ts)
- [src/sandbox/home-snapshot.ts](src/sandbox/home-snapshot.ts)
- [src/sandbox/local-sandbox.ts](src/sandbox/local-sandbox.ts)
- [src/sandbox/modal-client.ts](src/sandbox/modal-client.ts)
- [src/sandbox/modal-sandbox.ts](src/sandbox/modal-sandbox.ts)
- [src/sandbox/sandbox-routing.ts](src/sandbox/sandbox-routing.ts)
- [src/sandbox/sandbox.ts](src/sandbox/sandbox.ts)
- [src/sandbox/smolmachines-sandbox.ts](src/sandbox/smolmachines-sandbox.ts)
- [src/sandbox/sprites-sandbox.ts](src/sandbox/sprites-sandbox.ts)
- [test/agent37-sandbox.test.ts](test/agent37-sandbox.test.ts)
- [test/e2b-sandbox.test.ts](test/e2b-sandbox.test.ts)
- [test/modal-sandbox.test.ts](test/modal-sandbox.test.ts)
- [test/smolmachines-sandbox.test.ts](test/smolmachines-sandbox.test.ts)
- [test/support/fake-agent37.ts](test/support/fake-agent37.ts)
- [test/support/fake-smolmachines.ts](test/support/fake-smolmachines.ts)

</details>



The sandbox subsystem provides isolated execution environments where agent turns run shell commands, manipulate files, and manage background processes. QM utilizes a pluggable backend model centered around the `Sandbox` interface, allowing seamless switching between local development backends and various cloud-hosted microvm or container providers (`local`, `aws`, `sprites`, `smolmachines`, `e2b`, `modal`, `porter`, and `agent37`).

---

## 1. The Sandbox Interface and Core Abstractions

All backend implementations adhere to the `Sandbox` interface defined in `src/sandbox/sandbox.ts`. This abstracts containerization or virtualization primitives away from the agent orchestrator and tool dispatchers.

Key data structures and contracts include:
*   `SandboxHandle`: Identifies a provisioned sandbox instance, tracking its `id`, `resourceId`, `rootDir`, `homeDir`, and `env` [src/sandbox/sandbox.ts:3-13]().
*   `AgentComputerProfile`: Declares capabilities for a backend, such as `writablePersistence` (`snapshot_to_workspace`, `resident_disk`, or `provider_managed`), `processSessions` boolean support, and `egressEnforcement` [src/sandbox/sandbox.ts:34-40]().
*   `Sandbox`: The primary interface defining `provision`, `run`, file operations (`readFile`, `writeFile`, `readFileBytes`, `writeFileBytes`), directory listing, process session management, and snapshot capture [src/sandbox/sandbox.ts:177-205]().

### Entity Mapping: Sandbox Backend Architecture
The following diagram maps the core sandbox interface to its concrete backend factory functions across the codebase.

"SandboxBackendCodeMapping"
```mermaid
graph TD
    A["Sandbox (src/sandbox/sandbox.ts)"] --> B["createAgent37Sandbox (src/sandbox/agent37-sandbox.ts)"]
    A --> C["createModalSandbox (src/sandbox/modal-sandbox.ts)"]
    A --> D["createE2bSandbox (src/sandbox/e2b-sandbox.ts)"]
    A --> E["createSmolmachinesSandbox (src/sandbox/smolmachines-sandbox.ts)"]
    A --> F["createSpritesSandbox (src/sandbox/sprites-sandbox.ts)"]
    
    B --> G["Agent37 REST API (/v1/instances)"]
    C --> H["Modal Client (ModalSession)"]
    D --> I["E2B Client (E2bSession)"]
    E --> J["Smolmachines API (/v1/machines)"]
    F --> K["Fly Sprites Client (SpritesClient)"]
```
**Sources:** [src/sandbox/sandbox.ts:177-205](), [src/sandbox/agent37-sandbox.ts:91-105](), [src/sandbox/modal-sandbox.ts:95-115](), [src/sandbox/e2b-sandbox.ts:83-97](), [src/sandbox/smolmachines-sandbox.ts:63-75](), [src/sandbox/sprites-sandbox.ts:75-87]()

---

## 2. Concrete Sandbox Backends

### Agent37 Backend
The Agent37 backend (`src/sandbox/agent37-sandbox.ts`) provisions isolated Linux machines over a REST API [adrs/agent37-sandbox-backend.md:1-5](). Each scope maps to one instance named after the scope label [adrs/agent37-sandbox-backend.md:5]().
*   **Provision & Execution**: `provision` calls `/v1/instances` and ensures the instance is running [src/sandbox/agent37-sandbox.ts:156-165](). `run` dispatches shell commands via the instance exec endpoint [adrs/agent37-sandbox-backend.md:10]().
*   **Persistence**: Operates with `writablePersistence: "resident_disk"` where disk state survives stop and start cycles [adrs/agent37-sandbox-backend.md:13]().

### Modal Backend
The Modal backend (`src/sandbox/modal-sandbox.ts`) manages sandboxes using the Modal platform client.
*   **Snapshots**: Supports both portable tarball hydration (`createHomeSnapshotOps`) and native Modal directory checkpoints (`session.snapshotHome()`) [src/sandbox/modal-sandbox.ts:122-156]().
*   **Durable Mapping**: Tracks sandbox state through a `DurableMap<StoredModalSandbox>` store [src/sandbox/modal-sandbox.ts:60-73,109]().

### E2B Backend
The E2B backend (`src/sandbox/e2b-sandbox.ts`) utilizes E2B cloud sandboxes with an explicit pause-on-timeout lifecycle [docs/sandbox-preservation.md:13]().
*   **Preservation**: Automatically pauses instances at teardown unless `keepWarm` is specified [docs/sandbox-preservation.md:13](). Home directories are synced and snapshotted using `createHomeSnapshotOps` [src/sandbox/e2b-sandbox.ts:102-113]().

### Smolmachines Backend
The Smolmachines backend (`src/sandbox/smolmachines-sandbox.ts`) interacts with Smolmachines REST API (`/v1/machines`) [src/sandbox/smolmachines-sandbox.ts:28-100]().
*   **Lifecycle**: Creates machines with an image source reference (default `codex`), open network mode, and root working directory [src/sandbox/smolmachines-sandbox.ts:115-123]().

### Sprites Backend
The Sprites backend (`src/sandbox/sprites-sandbox.ts`) uses Fly Sprites (`SpritesClient`) to execute commands with binary stream framing [src/sandbox/sprites-sandbox.ts:75-126]().
*   **Execution Envelope**: `postExec` sends command streams to `/v1/sprites/{name}/exec` and decodes multiplexed stdout, stderr, and exit code payloads [src/sandbox/sprites-sandbox.ts:95-126]().

### Local Docker & AWS Firecracker MicroVM
*   **Local Docker**: Runs development containers directly on the host engine via `docker exec`, mounting local volumes for fast iteration.
*   **AWS MicroVM**: Uses AWS Firecracker MicroVMs controlled by `aws-microvm-api` communicating with the guest `microvm-agent` via HTTP endpoints (`POST /exec`, `POST /write`, `POST /read`) [aws/microvm-agent/agent.mjs:34-72]().

---

## 3. Process Sessions and Lifecycle Management

Many backends support persistent **Process Sessions** alongside standard one-off command execution.

### Data Flow: Process Execution and Polling
This sequence illustrates how background process sessions are spawned, registered, and read across sandbox backends.

"ProcessSessionDataFlow"
```mermaid
sequenceDiagram
    participant O as "Orchestrator"
    participant SB as "SandboxBackend"
    participant EX as "ExecProcessSession"
    participant SH as "Guest Shell"

    O->>SB: startProcess(handle, command, opts)
    SB->>EX: createExecProcessSessions()
    EX->>SH: Spawn background process & redirect streams
    SH-->>EX: Write output to log files / descriptors
    EX-->>SB: Return { processId }
    SB-->>O: ProcessHandle
    
    O->>SB: readProcess(handle, processId, opts)
    SB->>EX: Read chunk buffer from cursor
    EX-->>SB: ReadProcessResult { chunks, cursor, status }
    SB-->>O: Output streams & ProcessState
```
**Sources:** [src/sandbox/sandbox.ts:192-202](), [src/sandbox/exec-process-session.ts:1-50]()

---

## Configuration & Environment Injection

Sandboxes receive runtime configuration and environment variables during provisioning:
1.  **Base Environment**: System default search paths and runtime environment variables [aws/microvm-agent/Dockerfile:40-41]().
2.  **Config-Store Overlay**: User or scope-specific environment variables defined in configuration specifications [cli/src/config.ts:46]().
3.  **Resident Credentials**: Ephemeral credential link scripts injected into standard user home directories (`/home/node` or `/root`) [src/sandbox/agent37-sandbox.ts:32](), [src/sandbox/smolmachines-sandbox.ts:20]().

**Sources:** [src/sandbox/agent37-sandbox.ts:30-105](), [src/sandbox/sandbox.ts:177-205](), [aws/microvm-agent/agent.mjs:34-72]()

---

# Page: Sandbox Migration, Snapshots & RO Layers

# Sandbox Migration, Snapshots & RO Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/commands/sandbox.ts](cli/src/commands/sandbox.ts)
- [cli/src/sandbox-layer.ts](cli/src/sandbox-layer.ts)
- [cli/test/tool-descriptor.test.ts](cli/test/tool-descriptor.test.ts)
- [docs/sandbox-resources.md](docs/sandbox-resources.md)
- [fly/README.md](fly/README.md)
- [plugins/web-ui/src/timeline.ts](plugins/web-ui/src/timeline.ts)
- [plugins/web-ui/test/timeline.test.ts](plugins/web-ui/test/timeline.test.ts)
- [scripts/local-sandbox-build.sh](scripts/local-sandbox-build.sh)
- [src/api/routes/admin/sandbox.ts](src/api/routes/admin/sandbox.ts)
- [src/core/environment-facts.ts](src/core/environment-facts.ts)
- [src/deployment/deployment-layer.ts](src/deployment/deployment-layer.ts)
- [test/deployment-layer-load.test.ts](test/deployment-layer-load.test.ts)
- [test/home-snapshot.test.ts](test/home-snapshot.test.ts)

</details>



Sandbox environments in QM provide isolated execution for agents. To ensure consistency, reproducibility, and smooth operational maintenance across different deployments and organizations, QM utilizes a structured migration system for sandbox images, home snapshotting and preservation, read-only layer composition, sandbox build scripts, and environment variable/fact injection.

## Sandbox Scope Migration & API

The sandbox migration system coordinates moving scopes between backends or updating runtime states. This is exposed operationally via administrative routes in `src/api/routes/admin/sandbox.ts`.

### Migration Operations

The `migrateSandboxScope` function orchestrates scope migrations [src/api/routes/admin/sandbox.ts:29-86](). It accepts target options including `to` (the target `SandboxBackendName`), `reason`, `force`, `copyTimeoutSec`, `strategy` (`snapshot`), and `resumeBlobId` [src/api/routes/admin/sandbox.ts:40-52](). It verifies that sandbox resources are not independently managed before initiating the migration runner.

### Code Entity Map: Sandbox Migration Routing

The following diagram bridges the natural language concepts of migration requests and scope routing to the specific code functions and structures in the codebase.

```mermaid
graph TD
    subgraph "src/api/routes/admin/sandbox.ts"
        API_LIST["listSandboxRoutes"]
        API_MIGRATE["migrateSandboxScope"]
        API_RES["manageSandboxResources"]
    end

    subgraph "Sandbox Routing & Types"
        PARSE["parseScopeId"]
        BACKEND_NAME["SandboxBackendName"]
        SCOPE_ID["ScopeId"]
    end

    API_LIST --> BACKEND_NAME
    API_MIGRATE --> PARSE
    API_MIGRATE --> SCOPE_ID
    API_RES --> SCOPE_ID
```
Sources: [src/api/routes/admin/sandbox.ts:1-135]()

Sources: [src/api/routes/admin/sandbox.ts:1-135]()

## Home Snapshot & Preservation

Agent home directories contain native tool logins and configuration that must persist across machine recycling or migration without bloating backups or leaking durable workspace data. Home snapshots are managed via helper utilities tested extensively in `test/home-snapshot.test.ts` and `src/sandbox/home-snapshot.ts`.

### Snapshot and Hydration Flow

1.  **Tar Streaming & Part Division**: `snapshotHome` packages the home directory into a tar archive and streams it in fixed-size parts (`partBytes`, e.g., `4096` bytes) rather than loading entire buffers into memory [test/home-snapshot.test.ts:68-115]().
2.  **Pruning**: Paths matching configured rules such as `*/node_modules` are pruned from the snapshot archive to keep archives small and focused on auth/config state [test/home-snapshot.test.ts:65-119]().
3.  **Size Caps**: Archives exceeding `maxBytes` trigger a `SnapshotTooLargeError` before reading proceeds, cleaning up residual temporary artifacts [test/home-snapshot.test.ts:123-135]().
4.  **Hydration Coalescing**: `hydrateHome` reads chunks from the snapshot store and coalesces them into fixed-size block writes [test/home-snapshot.test.ts:163-199]().

Sources: [test/home-snapshot.test.ts:1-199]()

## Read-Only Layers, Tool Descriptors & Build Scripts

QM uses read-only layers and declarative tool descriptors (`tool.json`) to assemble the sandbox environment.

### Tool Descriptors and Layer Loading

Tool descriptors are parsed and validated via `parseToolDescriptor` in `src/deployment/deployment-layer.ts` and `cli/src/sandbox-layer.ts`. Descriptors define tool identifiers, labels, egress lists, installation commands, approvals, and credential paths [src/deployment/deployment-layer.ts:33-42]().

```mermaid
graph TD
    subgraph "src/deployment/deployment-layer.ts"
        PARSE_TOOL["parseToolDescriptor"]
        LOAD_LAYER["loadDeploymentLayer"]
        CRED_ERR["credentialPathError"]
    end

    subgraph "cli/src/sandbox-layer.ts"
        CLI_PARSE["parseToolDescriptor"]
        CLI_VAL["validateSandboxLayer"]
    end

    subgraph "test/deployment-layer-load.test.ts"
        TEST_LOAD["loadDeploymentLayer tests"]
    end

    LOAD_LAYER --> PARSE_TOOL
    PARSE_TOOL --> CRED_ERR
    CLI_PARSE --> CLI_VAL
    TEST_LOAD --> LOAD_LAYER
```
Sources: [src/deployment/deployment-layer.ts:33-124](), [cli/src/sandbox-layer.ts:114-184](), [test/deployment-layer-load.test.ts:39-82]()

### Sandbox Base Images and Local Builds

`fly/Dockerfile` defines the shared sandbox base image containing standard CLIs, AWS CLI v2, and Python environments [fly/README.md:1-8](). 
- **Local Builds**: `scripts/local-sandbox-build.sh` computes an image fingerprint using `computeSandboxImageFingerprint`, builds `qm-sandbox-base:dev`, and stacks `local/Dockerfile` to create `qm-sandbox-local:latest` [scripts/local-sandbox-build.sh:9-34]().
- **Runtime Isolation**: Runtime backends like Sprites, Smolmachines, and E2B boot stock platform images, receiving tool descriptors and skills via deployment-layer sync [fly/README.md:19-21]().

Sources: [scripts/local-sandbox-build.sh:1-34](), [fly/README.md:1-26]()

## Dockerfile Parsing & CLI Sandbox Validation

The CLI includes robust Dockerfile manipulation and validation logic in `cli/src/commands/sandbox.ts`.

### Key Functions
- `dockerfileLogicalLines`: Parses multi-line instructions, handles line continuation escapes (`\` or `` ` ``), and accounts for heredoc blocks [cli/src/commands/sandbox.ts:118-166]().
- `dockerfileFroms`: Extracts base image references, platforms, and build stage aliases from `FROM` instructions [cli/src/commands/sandbox.ts:168-185]().
- `externalDockerfileBases`: Resolves external dependencies across build stages [cli/src/commands/sandbox.ts:187-195]().

Sources: [cli/src/commands/sandbox.ts:1-196]()

## Environment Variable Injection & Environment Facts

The sandbox environment profile and runtime facts are rendered dynamically for agents to understand their workspace limits, mounted layers, and active logins.

### Fact Rendering Functions

`src/core/environment-facts.ts` exports helper functions to render environment documentation:
- `renderComputerBlock`: Generates the sandbox environment profile detailing vCPUs, RAM, disk, OS, runtimes, and workspace paths (`./global` and `./team-*` mounts) [src/core/environment-facts.ts:10-38]().
- `renderResidentLoginsBlock`: Renders native tool login statuses and resident credential behaviors [src/core/environment-facts.ts:40-64]().
- `renderConnectedAppsBlock`: Summarizes available, connected, and disconnected app integrations [src/core/environment-facts.ts:66-99]().

Sources: [src/core/environment-facts.ts:1-99]()

---

# Page: Porter Backend (Kubernetes Sandboxes & Apps)

# Porter Backend (Kubernetes Sandboxes & Apps)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codex/skills/deploy-qm/references/porter.md](.codex/skills/deploy-qm/references/porter.md)
- [cli/templates/deployment/references/porter.md](cli/templates/deployment/references/porter.md)
- [cli/test/package.test.ts](cli/test/package.test.ts)
- [docs/porter.md](docs/porter.md)
- [plugins/chassis/src/claims.ts](plugins/chassis/src/claims.ts)
- [plugins/portal/src/session.ts](plugins/portal/src/session.ts)
- [porter/apps/admin.yaml](porter/apps/admin.yaml)
- [porter/apps/auth.yaml](porter/apps/auth.yaml)
- [porter/apps/core.yaml](porter/apps/core.yaml)
- [porter/apps/egress-proxy.yaml](porter/apps/egress-proxy.yaml)
- [porter/apps/portal.yaml](porter/apps/portal.yaml)
- [porter/apps/web-ui.yaml](porter/apps/web-ui.yaml)
- [src/deploy/porter-deploy-provider.ts](src/deploy/porter-deploy-provider.ts)
- [src/sandbox/porter-sandbox.ts](src/sandbox/porter-sandbox.ts)
- [test/deployment-skill.test.ts](test/deployment-skill.test.ts)
- [test/porter-deploy-provider.test.ts](test/porter-deploy-provider.test.ts)
- [test/porter-sandbox.test.ts](test/porter-sandbox.test.ts)
- [test/support/fake-porter.ts](test/support/fake-porter.ts)

</details>



This page details the integration with [Porter](https://porter.run), which provisions and manages Kubernetes clusters inside a dedicated cloud account. QM utilizes the Porter backend independently across two subsystems: `SANDBOX_BACKEND=porter` (where every agent execution environment runs as a Porter sandbox with a persistent home volume) and `DEPLOY_PROVIDER=porter` (where agent-published applications execute within the same cluster).

Sources: `docs/porter.md:1-10` [docs/porter.md:1-10]()

---

## 1. Porter Sandbox Architecture & Client

The Porter sandbox backend (`src/sandbox/porter-sandbox.ts`) manages persistent isolated workspaces backed by Porter sandboxes [src/sandbox/porter-sandbox.ts:82-104](). Communication with the Porter API is abstracted through client functions defined in `src/sandbox/porter-client.ts` (referenced via `PorterClientLike`) [src/sandbox/porter-sandbox.ts:93-98]().

When an agent execution environment is requested for a specific scope, `createPorterSandbox` executes the following sequence:
1. Derives a deterministic scope slug using `porterScopeSlug` [src/sandbox/porter-sandbox.ts:168-168]().
2. Ensures a persistent home volume exists for the scope via `ensurePorterVolume` (default naming convention: `<slug>-home`) [src/sandbox/porter-sandbox.ts:171-177]().
3. Checks for an active running sandbox body via `liveBody` [src/sandbox/porter-sandbox.ts:178-178]().
4. If no live body exists, provisions a new body via `client.sandboxes.create` with metadata tags (`qm-scope`, `qm-egress`, `qm-kind`) and attaches the volume mount at `/root` [src/sandbox/porter-sandbox.ts:131-161]().

```mermaid
graph TD
    subgraph "Natural Language Space to Code Entity Space"
        A["Request Workspace Sandbox"] --> B["createPorterSandbox(workspace, opts)"]
        B --> C["ensurePorterVolume(client, volumeName)"]
        C --> D["liveBody(slug)"]
        D -->|Found| E["Return Active BodyEntry"]
        D -->|Not Found| F["client.sandboxes.create(...)"]
        F --> G["waitPorterRunning(name, sb)"]
        G --> H["Register in bodies Map"]
    end
```
*Figure 1: Porter Sandbox Provisioning Lifecycle.*

Sources: `src/sandbox/porter-sandbox.ts:82-180` [src/sandbox/porter-sandbox.ts:82-180]()

---

## 2. Porter Deploy Provider

The deploy provider (`src/deploy/porter-deploy-provider.ts`) enables agent-published web applications to run inside the Porter Kubernetes cluster [src/deploy/porter-deploy-provider.ts:65-81](). 

Key classes and functions:
- `createPorterDeployProvider`: Initializes the deploy provider with options for runner images, default ports, and domain routing [src/deploy/porter-deploy-provider.ts:49-86]().
- `materialize`: Writes application snapshot trees and home directories into the sandbox storage via absolute path write operations [src/deploy/porter-deploy-provider.ts:116-120]().
- `startApp`: Executes the entrypoint script inside the sandbox background process and monitors health readiness on `appPort` [src/deploy/porter-deploy-provider.ts:122-138]().

```mermaid
graph TD
    subgraph "Natural Language Space to Code Entity Space"
        AA["Deploy Application Request"] --> BB["DeployProvider.apply(d, version)"]
        BB --> CC["ensurePorterVolume(client, volumeName(d))"]
        CC --> DD["retireBodies(d, true)"]
        DD --> EE["client.sandboxes.create(...)"]
        EE --> FF["materialize(sandboxId, version)"]
        FF --> GG["startApp(sandboxId, version)"]
        GG --> HH["waitAppReady(...)"]
    end
```
*Figure 2: Porter Deploy Provider Materialization and Execution Flow.*

Sources: `src/deploy/porter-deploy-provider.ts:49-138` [src/deploy/porter-deploy-provider.ts:49-138]()

---

## 3. Egress Proxy Policies & Network Security

Porter Kubernetes clusters drop inbound and outbound traffic according to strict `NetworkPolicy` rules. Sandboxes cannot reach private or in-cluster addresses (blocking RFC1918 ranges) unless routed through an egress proxy [porter/apps/egress-proxy.yaml:7-12]().

- **Egress Proxy Worker**: Declared in `porter/apps/egress-proxy.yaml` as a non-web worker running `/app/start.sh` with resource limits [porter/apps/egress-proxy.yaml:13-19]().
- **Proxy Pinning**: When `PORTER_SANDBOX_EGRESS_PROXY_URL` is set, `createPorterSandbox` configures sandbox egress settings to allow destinations exclusively matching the egress proxy host [src/sandbox/porter-sandbox.ts:91-142]().
- **Fail-Open Prevention**: A LoadBalancer Service must be placed in front of the egress proxy deployment; otherwise, sandbox egress runs fail-open [porter/apps/egress-proxy.yaml:7-12]().

Sources: `porter/apps/egress-proxy.yaml:1-20` [porter/apps/egress-proxy.yaml:1-19](), `src/sandbox/porter-sandbox.ts:91-151` [src/sandbox/porter-sandbox.ts:91-151](), `docs/porter.md:63-66` [docs/porter.md:63-66]()

---

## 4. Porter Application Manifests

Services in a Porter deployment are defined as individual v2 application manifests stored under `porter/apps/`. Because `porter apply` processes exactly one app file per invocation and ignores extra documents, each service resides in its own file [docs/porter.md:90-99]().

| App Manifest File | Service Type | Private Ingress | Role / Function |
| :--- | :--- | :--- | :--- |
| `porter/apps/core.yaml` | `web` | `true` | Headless core runtime API server [porter/apps/core.yaml:1-18]() |
| `porter/apps/auth.yaml` | `web` | `true` | Authentication broker and OIDC provider |
| `porter/apps/web-ui.yaml` | `web` | `true` | Web UI static server & client application bridge |
| `porter/apps/admin.yaml` | `web` | `true` | Administrative governance and observability dashboard |
| `porter/apps/portal.yaml` | `web` | `false` | Public-facing reverse proxy and routing gateway |
| `porter/apps/egress-proxy.yaml` | `worker` | `true` | Egress proxy gateway for sandbox network control [porter/apps/egress-proxy.yaml:1-19]() |

Sources: `docs/porter.md:90-105` [docs/porter.md:90-105](), `porter/apps/core.yaml:1-19` [porter/apps/core.yaml:1-18](), `porter/apps/egress-proxy.yaml:1-20` [porter/apps/egress-proxy.yaml:1-19]()

---

## 5. Configuration & Onboarding Guide

To configure a production deployment using Porter, environment variables must be supplied to the container runtimes either via Porter environment groups or helm configuration.

```bash
SANDBOX_BACKEND=porter
DEPLOY_PROVIDER=porter
PORTER_DEPLOY_API_TOKEN=<ADMIN-role-api-token>
PORTER_DEPLOY_PROJECT_ID=<project-id>
PORTER_DEPLOY_CLUSTER_ID=<cluster-id>
PORTER_SANDBOX_IMAGE=ghcr.io/porter-dev/qm-sandbox:latest
PORTER_DEPLOY_RUNNER_IMAGE=ghcr.io/porter-dev/qm-app-runner:latest
```

### Essential Onboarding Rules
1. **Cloud Account Linking**: Must be established on the Porter dashboard prior to provisioning clusters [docs/porter.md:42-53]().
2. **Admin API Token**: Must use an Admin-role token; Developer tokens fail mid-deployment with `PERMISSION_DENIED` [docs/porter.md:54-58]().
3. **Database Pre-provisioning**: Core hard-requires `DATABASE_URL` before boot for the auth broker single-use claim endpoint [docs/porter.md:67-74]().
4. **Administrator Grants**: Set `ADMIN_GRANTS=<email>:org_admin` and `AUTH_ALLOWED_EMAILS=<email>` prior to the first boot to prevent permanent lockouts from the admin console [docs/porter.md:75-80]().

Sources: `docs/porter.md:10-89` [docs/porter.md:10-89]()

---

# Page: Background Processes & Monitors

# Background Processes & Monitors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/monitor-smoke.ts](scripts/monitor-smoke.ts)
- [src/api/routes/egress-audit.ts](src/api/routes/egress-audit.ts)
- [src/auth/capability-token.ts](src/auth/capability-token.ts)
- [src/connectors/background-exec-broker.ts](src/connectors/background-exec-broker.ts)
- [src/core/orchestrator.ts](src/core/orchestrator.ts)
- [src/harness/mock-harness.ts](src/harness/mock-harness.ts)
- [src/monitors/monitor-broker.ts](src/monitors/monitor-broker.ts)
- [src/monitors/monitor-poller.ts](src/monitors/monitor-poller.ts)
- [src/processes/process-reaper.ts](src/processes/process-reaper.ts)
- [src/processes/process-registry.ts](src/processes/process-registry.ts)
- [src/security/security-posture.ts](src/security/security-posture.ts)
- [test/background-exec-broker.test.ts](test/background-exec-broker.test.ts)
- [test/monitor-broker.test.ts](test/monitor-broker.test.ts)
- [test/orchestrator.test.ts](test/orchestrator.test.ts)
- [test/security-posture.test.ts](test/security-posture.test.ts)

</details>



## Purpose & Scope
This page details QM's background execution and monitoring infrastructure. QM supports long-running shell processes inside isolated agent sandboxes, tracked via a durable process registry, controlled through an execution broker, cleaned up by an automated process reaper, and watched asynchronously by a monitor broker and poller that can wake agent conversations when events or output patterns occur.

---

## 1. Process Registry (`src/processes/process-registry.ts`)
The process registry tracks all long-running processes launched across sandboxes, categorizing them by kind (`build`, `dev-server`, or `background`) and state (`running`, `exited`, or `reaped`).

### Data Structures & Interface
Each process is represented by a `ProcessRecord` tracking its identifiers, lifecycle timestamps, expiration, and status [src/processes/process-registry.ts:13-24]():

```ts
export type ProcessKind = "build" | "dev-server" | "background";
export type ProcessStatus = "running" | "exited" | "reaped";

export interface ProcessRecord {
  processId: string;
  scopeId: string;
  sandboxId?: string;
  kind: ProcessKind;
  command: string;
  startedAt: number;
  expiresAt: number;
  status: ProcessStatus;
  sessionRef?: string;
  runId?: string;
}
```

The `ProcessRegistry` interface provides operations for registering, querying, updating status, and cleaning up records [src/processes/process-registry.ts:37-47]():
- `register(rec: NewProcessRecord): Promise<ProcessRecord>`
- `get(processId: string): Promise<ProcessRecord | null>`
- `listByScope(scopeId: string): Promise<ProcessRecord[]>`
- `liveByScope(scopeId: string, now?: number): Promise<ProcessRecord[]>`
- `markStatus(processId: string, status: ProcessStatus): Promise<boolean>`
- `listExpired(now?: number): Promise<ProcessRecord[]>`
- `delete(processId: string): Promise<void>`

The codebase provides both an in-memory implementation (`createMemoryProcessRegistry`) for tests and light instances [src/processes/process-registry.ts:65](), and a Postgres-backed implementation (`createPostgresProcessRegistry`) using a dedicated `process_sessions` table with schema migrations [src/processes/process-registry.ts:118-128]().

```mermaid
graph TD
    sub5["ProcessRegistry"]
    sub5 -->|InMemory| sub6["createMemoryProcessRegistry"]
    sub5 -->|Postgres| sub7["createPostgresProcessRegistry"]
    sub7 --> sub8["process_sessions Table"]
    sub6 --> sub9["Map<processId, ProcessRecord>"]

    Sources: src/processes/process-registry.ts
```

Sources: `src/processes/process-registry.ts`

---

## 2. Background Execution Broker (`src/connectors/background-exec-broker.ts`)
The background execution broker manages starting, polling, writing to stdin, and terminating background jobs within sandbox handles.

### Key Functions
- `handleFor(processId)`: Resolves sandbox handles for a given background job via the registry and sandbox provisioner [src/connectors/background-exec-broker.ts:88-94]().
- `start(handle, command, ttlMs)`: Redacts commands for logging, checks for existing running instances (reattaching if appropriate), registers the process, starts it in the sandbox with default clean environment variables (e.g., `PYTHONUNBUFFERED: "1"`), and performs an initial poll [src/connectors/background-exec-broker.ts:95-163]().
- `poll(handle, processId, opts)`: Reads incremental output chunks using byte cursors from the sandbox [src/connectors/background-exec-broker.ts:165-178]().
- `write(handle, processId, data)`: Forwards input data to the process's standard input [src/connectors/background-exec-broker.ts:64]().
- `stop(handle, processId, signal)`: Signals a process to terminate [src/connectors/background-exec-broker.ts:65]().

```mermaid
graph TD
    A["AgentTool"] -->|calls| B["BackgroundExecBroker"]
    B -->|queries| C["ProcessRegistry"]
    B -->|manages| D["ProcessSandbox"]
    D -->|starts/reads| E["Sandbox Process Session"]

    Sources: src/connectors/background-exec-broker.ts, src/processes/process-registry.ts
```

Sources: `src/connectors/background-exec-broker.ts`

---

## 3. Process Reaper & Lifecycle Management (`src/processes/process-reaper.ts`)
The process reaper runs periodically as a background sweeper to clean up expired or abandoned background jobs, ensuring resources do not leak.

### Implementation Details
- `createProcessReaper`: Accepts a `ProcessRegistry`, an interval, and optional hooks for killing and post-reap cleanup [src/processes/process-reaper.ts:49-54]().
- `sweep()`: Queries expired running processes using `registry.listExpired()`, invokes the kill hook, flips their status to `reaped`, and runs `onReaped` hooks [src/processes/process-reaper.ts:58-78]().
- `createReaperKillHook`: Gracefully terminates processes by issuing a `TERM` signal, awaiting exit within `termGraceMs`, and escalating to a `KILL` signal if survival persists [src/processes/process-reaper.ts:16-41]().

```mermaid
graph TD
    A["ProcessReaper Sweeper"] -->|leaderLease hold| B["registry.listExpired"]
    B -->|for each expired record| C["createReaperKillHook"]
    C -->|send TERM signal| D["Wait Term Grace"]
    D -->|if alive| E["send KILL signal"]
    C -->|markStatus reaped| F["ProcessRegistry"]

    Sources: src/processes/process-reaper.ts
```

Sources: `src/processes/process-reaper.ts`

---

## 4. Monitor Broker & Poller (`src/monitors/monitor-broker.ts`, `src/monitors/monitor-poller.ts`)
Monitors allow agents to arm "watches" on background processes. The monitor poller periodically evaluates active monitors, checks process output against compilation patterns, and dispatches wake requests when significant events occur.

### Monitor Poller Tick Cycle
- `tick(now)`: Evaluates active monitors across scopes, checking for new output, process exit, expiration, or quiet periods [src/monitors/monitor-poller.ts:25]().
- `compileMonitorPattern(pattern)`: Compiles custom regular expression or text matchers used to filter line outputs [src/monitors/monitor-poller.ts:56-61]().
- `runTrigger`: When an event fires (e.g., matching pattern output or process exit), the poller builds a wake envelope and fires a turn request back into the originating conversation thread [src/monitors/monitor-poller.ts:146-159]().

```mermaid
graph TD
    A["MonitorPoller Tick"] -->|fetches active monitors| B["MonitorStore"]
    B -->|reads output tail| C["BackgroundExecBroker / Sandbox"]
    C -->|matches pattern| D["compileMonitorPattern"]
    D -->|event detected| E["runTrigger"]
    E -->|dispatches wake request| F["Orchestrator Thread"]

    Sources: src/monitors/monitor-poller.ts, src/monitors/monitor-broker.ts
```

Sources: `src/monitors/monitor-poller.ts`, `src/monitors/monitor-broker.ts`, `src/triggers/run-trigger.ts`

---

## 5. Tracking & Awakening Data Flow
When a background process produces output or exits while being watched by a monitor, the system transitions from passive execution to active agent awakening:

1. **Output Accumulation**: The sandbox retains process output buffers accessible via cursor-based read functions.
2. **Poller Evaluation**: The `MonitorPoller` runs on an interval, polling recent output since the last cursor position.
3. **Pattern Matching**: Output lines are matched against the monitor's filter pattern.
4. **Wake Envelope Construction**: If a match or state change (exit/expiration) is detected, `buildEventWakeEnvelope` structures the context [src/monitors/monitor-poller.ts:103-118]().
5. **Turn Dispatch**: `runTrigger` injects the wake prompt back into the thread context, prompting the agent to act on the background development [src/monitors/monitor-poller.ts:146-159]().

```mermaid
sequenceDiagram
    participant P as MonitorPoller
    participant S as Sandbox / Broker
    participant M as MonitorStore
    participant T as RunTrigger / Orchestrator

    P->>M: list active monitors
    P->>S: read process output tail (since cursor)
    S-->>P: return chunks & process state
    P->>P: evaluate pattern matches / exit status
    alt Wake Criteria Met
        P->>T: runTrigger (dispatch wake request to thread)
        T->>T: execute agent turn with event envelope
    end

    Sources: src/monitors/monitor-poller.ts, src/triggers/run-trigger.ts
```

Sources: `src/monitors/monitor-poller.ts`, `src/triggers/run-trigger.ts`, `src/connectors/background-exec-broker.ts`

---

# Page: Skills, Memory & Background Work

# Skills, Memory & Background Work

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/acl/acl-store.ts](src/acl/acl-store.ts)
- [src/api/app-skills.ts](src/api/app-skills.ts)
- [src/skills/skill-store.ts](src/skills/skill-store.ts)
- [test/skill-grant-autoload.test.ts](test/skill-grant-autoload.test.ts)
- [test/skills-visible.test.ts](test/skills-visible.test.ts)

</details>



This section covers the four primary capability systems that empower agents to operate autonomously, persistently, and collaboratively within QM. While the core orchestrator manages the turn lifecycle, these subsystems provide the agent with specialized tools, long-term context, scheduled triggers, and loop-driven execution workflows.

## System Overview

The interaction between these systems allows an agent to transition from a stateless chat interface to a persistent teammate equipped with specialized capabilities and background autonomy. 

*   **Skills** provide the "verbs"—pre-defined capabilities and workflows that agents can discover and execute [src/skills/skill-store.ts:80-96]().
*   **Memory** provides the "context"—a durable record of facts, preferences, and history isolated by scope.
*   **Crons, Monitors & Triggers** provide the "autonomy"—the ability to schedule tasks, watch background processes, and wake agents based on environmental changes.
*   **Loops, Inbox & Ship Gate** provide the "coordination"—structured recurring workflows, item ledgers, and gated publishing mechanisms.

### Natural Language to Code Entity Mapping

The following diagram bridges how high-level agent concepts map to specific code entities within the runtime.

**Concept to Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A[""Learn a new skill""]
        B[""Remember this fact""]
        C[""Run this every morning""]
        D[""Run a recurring loop""]
    end

    subgraph "Code Entity Space"
        A1["SkillStore"]
        A2["SkillPackStore"]
        B1["MemoryService"]
        B2["NotebookGrammar"]
        C1["Scheduler"]
        C2["CronStore"]
        D1["LoopStore"]
        D2["LoopRunner"]
    end

    A --> A1
    A --> A2
    B --> B1
    B --> B2
    C --> C1
    C --> C2
    D --> D1
    D --> D2
```
**Sources:** [src/skills/skill-store.ts:80-96](), [src/acl/acl-store.ts:37-77]()

---

## Skills System

The Skills system is the mechanism for extending agent capabilities. Unlike raw sandbox tools, skills are structured packages containing prompts, tool definitions, and metadata. They follow a formal lifecycle from draft to published status and can be aggregated into "Skill Packs" imported via Git [src/api/app-skills.ts:98-104]().

QM distinguishes between built-in "seed skills" and user-defined skills. The system handles collision detection and materialization of these skills into the agent's prompt space based on the current scope's permissions [test/skills-visible.test.ts:39-48]().

For details on the skill lifecycle, frontmatter parsing, `SkillStore`, `PackStore`, and Git-based synchronization, see **[Skills System](#8.1)**.

**Skill Component Relationships**
```mermaid
flowchart LR
    subgraph "Storage"
        SS["SkillStore"]
        SPS["SkillPackStore"]
        SBS["SkillBundleStore"]
    end

    subgraph "Processing"
        SP["SkillPackFetcher"]
        SE["SkillSyncEngine"]
    end

    SP --> SPS
    SPS --> SE
    SE --> SS
    SS --> SBS
```
**Sources:** [src/skills/skill-store.ts:80-96](), [src/api/app-skills.ts:98-104]()

---

## Memory System

Memory in QM is structured as a "Notebook" of facts. The `MemoryService` manages how agents capture and recall information using a bullet-fact grammar [test/skill-grant-autoload.test.ts:28-70](). 

Memory is strictly isolated by `ScopeId`. A fact remembered in a private session is not visible in a shared channel unless explicitly promoted. The system supports various strategies, including per-turn capture and periodic consolidation, alongside provider relays [test/skills-visible.test.ts:39-48]().

For details on the notebook grammar, memory strategies, Postgres backend, and providers, see **[Memory System](#8.2)** and **[Memory Providers & Memorable Relay](#8.2.1)**.

**Memory Flow**
```mermaid
sequenceDiagram
    participant A as AgentOrchestrator
    participant M as MemoryService
    participant DB as PostgresMemoryStore

    A->>M: recall(scopeId)
    M->>DB: queryFacts
    DB-->>M: factsList
    M-->>A: formattedNotebook

    Note over A, M: Turn Execution

    A->>M: capture(newFacts)
    M->>M: parseNotebookGrammar
    M->>DB: upsertConsolidate
```
**Sources:** [src/skills/skill-store.ts:80-96](), [test/skills-visible.test.ts:39-48]()

---

## Crons, Monitors & Triggers

Background work allows QM to function as an active participant rather than a reactive responder. This is handled by interconnected components that schedule, monitor, and deliver notifications:

1.  **Crons:** Scheduled jobs managed by the `Scheduler` and backed by `pg-boss`.
2.  **Monitors:** A broker system that watches background processes using pattern matching.
3.  **Triggers & Delivery:** Mechanisms to wake the agent, routing results through the `DeliveryStore` to notify users across surfaces.

For details on the scheduler tick loop, job queuing, wake routing, and ambient surface cache, see **[Crons, Monitors & Triggers](#8.3)**.

**Background Execution Architecture**
```mermaid
graph TD
    subgraph "Core Process"
        SCH["SchedulerTick"]
        MB["MonitorBroker"]
    end

    subgraph "Queue and Persistence"
        PGB["pgBossQueue"]
        CS["CronStore"]
        DS["DeliveryStore"]
    end

    SCH --> PGB
    PGB --> CS
    MB --> DS
    DS -->|Wake| ORC["AgentOrchestrator"]
```
**Sources:** [src/skills/skill-store.ts:80-96](), [src/acl/acl-store.ts:37-77]()

---

## Loops, Inbox & Ship Gate

The `src/loops` subsystem provides structured execution loops, item ledgers, and deployment gating. It enables agents to run continuous background loops (such as inbox ingestion, review loops, or maintenance tasks) with safety governors and explicit output stores [src/api/app-skills.ts:98-104]().

Key components include the loop store and fire mechanism, runner daemon, governor policies, item ledgers, output stores, and ship gate grants that control when agent-produced code or artifacts can be deployed or published to production surfaces.

For details on loop execution, item views, real-time inbox synchronization, ship gates, and the web-ui inbox surface, see **[Loops, Inbox & Ship Gate](#8.4)**.

**Loop and Ship Gate Flow**
```mermaid
graph TD
    subgraph "Loop Subsystem"
        LS["LoopStore"]
        LR["LoopRunner"]
        GV["Governor"]
    end

    subgraph "Gating & Output"
        IL["ItemLedger"]
        OS["OutputStore"]
        SG["ShipGateGrants"]
    end

    LS --> LR
    LR --> GV
    GV --> IL
    IL --> OS
    OS --> SG
```
**Sources:** [src/skills/skill-store.ts:80-96](), [src/api/app-skills.ts:98-104]()

---

# Page: Skills System

# Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills-seed/email-draft-in-voice/SKILL.md](skills-seed/email-draft-in-voice/SKILL.md)
- [skills-seed/google-workspace/SKILL.md](skills-seed/google-workspace/SKILL.md)
- [skills-seed/google-workspace/scripts/gmail.py](skills-seed/google-workspace/scripts/gmail.py)
- [src/acl/acl-store.ts](src/acl/acl-store.ts)
- [src/api/app-skills.ts](src/api/app-skills.ts)
- [src/skills/skill-store.ts](src/skills/skill-store.ts)
- [test/gmail-mime.test.ts](test/gmail-mime.test.ts)
- [test/skill-grant-autoload.test.ts](test/skill-grant-autoload.test.ts)
- [test/skills-visible.test.ts](test/skills-visible.test.ts)

</details>



The Skills System provides a framework for defining, distributing, parsing, materializing, and executing agent capabilities. Skills package natural language instructions (`SKILL.md`), required capabilities, and bundled helper scripts into shareable units. The system manages the complete skill lifecycle from local drafts through peer review, publication, scoped discovery, name collision handling, and git-based pack synchronization.

Sources: `[src/skills/skill-store.ts:1-96]()`, `[src/api/app-skills.ts:1-21]()`

---

## Skill Lifecycle and Stores (`SkillStore`, `SkillPackStore`, `SkillBundleStore`)

Skills transition through four strict states within the `SkillStore`: `draft` → `reviewed` → `published` → `archived` [src/skills/skill-store.ts:7](). 

The `SkillStore` interface handles record persistence, cryptographic integrity verification via HMAC-SHA256 signatures over canonicalized manifests, capability grants, and scoped resolution:

```typescript
export interface SkillStore {
  create(input: { scopeId: ScopeId; manifest: SkillManifest; createdBy: string; pack?: Skill["pack"] }): Promise<Skill>;
  update(id: string, manifest: SkillManifest): Promise<Skill>;
  get(id: string): Promise<Skill | null>;
  list(): Promise<Skill[]>;
  verify(skill: Skill): boolean;
  review(id: string, reviewer: string, grantCapabilities: string[]): Promise<Skill>;
  publish(id: string): Promise<Skill>;
  archive(id: string): Promise<Skill>;
  restore(skill: Skill): Promise<void>;
  delete(id: string): Promise<void>;
  recordUse(id: string, at?: number): Promise<void>;
  resolve(name: string, orderedScopes: ScopeId[]): Promise<SkillResolution>;
  visibleFor(orderedScopes: ScopeId[], granted?: readonly GrantedSkillRef[]): Promise<SkillResolution[]>;
  promote(id: string, targetScopeId: ScopeId): Promise<Skill>;
  move(id: string, toScopeId: ScopeId): Promise<Skill>;
}
```
`[src/skills/skill-store.ts:80-96]()`

- **`SkillPackStore`**: Manages remote or local pack registrations, tracking upstream URLs, commit references, trust tiers, and import history logs.
- **`SkillBundleStore`**: Caches and indexes the aggregated file bundles associated with imported packs (`computeBundleHash`) for quick runtime lookups across scopes [src/api/app-skills.ts:153-160]().

Sources: `[src/skills/skill-store.ts:7-96]()`, `[src/api/app-skills.ts:153-160]()`

---

## Pack Fetcher and Skill-Sync Engine (`reconcilePack`)

External git-based skill packs are synchronized via the pack reconcile workflow defined in `src/api/app-skills.ts`. 

```mermaid
graph TD
    "reconcilePack" -->|"fetcher.fetch(pack)"| "GitPackFetcher"
    "GitPackFetcher" -->|"collectSharedBundle"| "SkillBundleStore"
    "reconcilePack" -->|"planIngest"| "ImportPlanner"
    "ImportPlanner" -->|"importPack"| "SkillStore"
    "SkillStore" -->|"archiveRemoved"| "ArchivedSkills"
    
    subgraph "Code Entity Space"
        "reconcilePack"["reconcilePack (src/api/app-skills.ts)"]
        "GitPackFetcher"["SkillPackFetcher (src/skills/pack-fetcher.ts)"]
        "SkillBundleStore"["SkillBundleStore (src/skills/skill-bundle-store.ts)"]
        "SkillStore"["SkillStore (src/skills/skill-store.ts)"]
    end
```
*Figure 1: Skill Pack Synchronization and Ingest Flow.*

Sources: `[src/api/app-skills.ts:98-160]()`

---

## Frontmatter Parsing, Materialization and Collision Detection

Skills rely on structured Markdown frontmatter parsed to extract metadata such as `name`, `description`, and `requiredCapabilities` [skills-seed/email-draft-in-voice/SKILL.md:1-6]().

### Materialization & Locks
To prevent race conditions during concurrent pack synchronization or skill deployment, mutations are guarded by advisory locks:
```typescript
function withSkillMutationLock<T>(deps: AppDeps, fn: () => Promise<T>): Promise<T> {
  return deps.advisoryLock?.withLock(SKILL_MATERIALIZATION_LOCK, fn) ?? fn();
}
```
`[src/api/app-skills.ts:94-96]()`

### Collision Detection
The system evaluates path collisions using `persistedSkillRecordPaths()` to ensure that imported or published skills do not overwrite existing files or native declarations within the target scope [src/api/app-skills.ts:41-48]().

Sources: `[src/api/app-skills.ts:9-10, 41-48, 94-96]`, `[skills-seed/email-draft-in-voice/SKILL.md:1-6]()`

---

## Skill Discovery, Resolution and Scope Shadowing

When an agent evaluates available capabilities, `visibleFor()` queries published skills across an ordered array of scopes (e.g., `[personalScope, orgScope]`) [src/skills/skill-store.ts:93]() and accounts for explicit skill grants [test/skill-grant-autoload.test.ts:72-104]().

```mermaid
graph TD
    "visibleFor" -->|"Read All Skills"| "SkillStore"
    "SkillStore" -->|"Filter Published"| "PublishedIndex"
    "PublishedIndex" -->|"Scope Hierarchy Check"| "ScopeFiltering"
    "ScopeFiltering" -->|"Detect Same-Name Collision"| "ShadowingResolution"
    "ShadowingResolution" -->|"Return SkillResolution[]"| "AgentContext"

    subgraph "Code Entity Space"
        "visibleFor"["visibleFor (src/skills/skill-store.ts)"]
        "SkillStore"["SkillStore (src/skills/skill-store.ts)"]
        "ScopeFiltering"["principalEntitledToScope (src/resolution/context-filter.ts)"]
        "ShadowingResolution"["resolveFromIndex (src/skills/skill-store.ts)"]
    end
```
*Figure 2: Scoped Skill Resolution and Shadowing Logic.*

- **Shadowing Rule**: Personal skills shadow organization-wide skills bearing the exact same name. The shadowed skill is preserved in the `.shadowed` array of the `SkillResolution` record rather than discarded [test/skills-visible.test.ts:50-61]().

Sources: `[src/skills/skill-store.ts:92-117]`, `[test/skills-visible.test.ts:39-123]`, `[test/skill-grant-autoload.test.ts:72-104]()`

---

## Built-In Packs (`skills-seed`)

QM ships with built-in seed packs in the `skills-seed/` directory that provide core operational workflows:
- **`update-qm`**: Syncs private forks from upstream repositories safely using fast-forward merges.
- **`upstream-pr`**: Executes path and identifier scrubbing before contributing patches back upstream.
- **`google-workspace`**: Integrates per-user OAuth tokens (`$VAULT_TOKEN_GMAIL_GOOGLEAPIS_COM`, `$VAULT_TOKEN_WWW_GOOGLEAPIS_COM`) via bundled Python helper scripts (`gmail.py`) designed to tunnel securely through sandbox HTTPS egress proxies `[skills-seed/google-workspace/SKILL.md:1-24]`, `[skills-seed/google-workspace/scripts/gmail.py:39-62]()`.
- **`email-draft-in-voice`**: Drafts Gmail messages conforming strictly to user voice profiles `[skills-seed/email-draft-in-voice/SKILL.md:1-32]()`.

Sources: `[skills-seed/google-workspace/SKILL.md:1-40]`, `[skills-seed/google-workspace/scripts/gmail.py:39-62]`, `[skills-seed/email-draft-in-voice/SKILL.md:1-32]()`

---

# Page: Memory System

# Memory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/memory/memorable/capture.ts](src/memory/memorable/capture.ts)
- [src/memory/memory-service.ts](src/memory/memory-service.ts)
- [src/memory/strategies/consolidation.ts](src/memory/strategies/consolidation.ts)
- [src/memory/strategies/scratch-promote.ts](src/memory/strategies/scratch-promote.ts)
- [test/memorable-capture.test.ts](test/memorable-capture.test.ts)
- [test/memory-strategy-consolidation.test.ts](test/memory-strategy-consolidation.test.ts)
- [test/memory-strategy-scratch-promote.test.ts](test/memory-strategy-scratch-promote.test.ts)
- [test/memory.test.ts](test/memory.test.ts)

</details>



## Purpose and Scope

The Memory System provides a durable, scope-isolated long-term storage mechanism for agents to persist facts, preferences, and context across sessions. It transforms unstructured conversational history into a structured "notebook" format using a specific grammar, allowing agents to recall relevant information during future turns without exhausting context windows.

For detailed coverage of provider routing, the Memorable provider and relay, injection mechanics, and memory benchmarks/e2e tests, see [Memory Providers & Memorable Relay](#8.2.1).

Sources: `src/memory/memory-service.ts:1-66()`, `src/memory/notebook.ts:1-40()`

---

## MemoryService Interface

The `MemoryService` is the primary interface for interacting with the memory system. It abstracts the underlying workspace storage and provides methods for capturing new memories, querying bullets, and recalling existing ones based on the current conversation scope.

The interface is defined in [src/memory/memory-service.ts:48-66](). Key methods include:
- `recall(scopeId: ScopeId, context?: MemoryRecallContext)`: Retrieves relevant memory entries for a given scope.
- `capture(scopeId: ScopeId, facts: string[], at: number, author?: string, context?: MemoryCaptureContext)`: Persists new or updated memory entries.
- `query(scopeId: ScopeId, q: string, limit?: number, context?: MemoryRecallContext)`: Searches through memory bullets matching query terms.
- `read(scopeId: ScopeId)`: Reads the raw notebook content.
- `replace(scopeId: ScopeId, content: string, author?: string)`: Overwrites the notebook content.

### Scope-Based Isolation
Memory is strictly partitioned by `ScopeId` [src/memory/memory-service.ts:2-64](). An agent working in a private DM has access to `personal` scope memory, while an agent in a channel or org uses corresponding scope memory. This ensures that personal preferences do not leak into shared workspaces and vice versa.

### Diagram: Memory System Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserFact[""User Preference Statement""]
        NotebookFile[""MEMORY.md Notebook""]
    end

    subgraph "Code Entity Space"
        Service[""MemoryService [src/memory/memory-service.ts]""]
        Queue[""KeyedQueue [src/util/async.ts]""]
        Workspace[""WorkspaceStore [src/workspace/workspace-store.ts]""]
    end

    UserFact --> NotebookFile
    NotebookFile -- "capture()" --> Service
    Service -- "perScope queue" --> Queue
    Queue -- "write/read" --> Workspace
```
**Sources:** `src/memory/memory-service.ts:1-179()`, `src/workspace/workspace-store.ts:1-50()`

---

## Notebook Grammar (`MEMORY.md`)

Memory is represented to the agent as a virtual `MEMORY.md` file [src/memory/memory-service.ts:7-8](). This file follows a specific bullet-point grammar where facts are recorded as markdown list items.

### Fact Structure & Folding
The system folds captured facts using helper functions in [src/memory/memory-service.ts:73-110]() to normalize entries, avoid duplicates, and attach capture dates.

| Element | Description |
| :--- | :--- |
| **Bullet** | A single fact or observation (e.g., `- (2026-06-10) User prefers Python for data scripts`). |
| **Folding** | `foldCapture()` strips redundant whitespace, checks existing items using `normalize()`, and appends dated bullets [src/memory/memory-service.ts:73-110](). |

### Diagram: Natural Language to Code Mapping (Notebook Parsing)
```mermaid
graph TD
    subgraph "Natural Language Space"
        NLBullet[""- (2026-06-10) Prefers terse replies""]
        Notebook[""MEMORY.md Content""]
    end

    subgraph "Code Entity Space"
        FoldCapture[""foldCapture() [src/memory/memory-service.ts]""]
        Normalize[""normalize() [src/memory/notebook.ts]""]
        WorkspaceStore[""WorkspaceStore.write() [src/workspace/workspace-store.ts]""]
    end

    NLBullet --> Notebook
    Notebook -- "parse & fold" --> FoldCapture
    FoldCapture -- "deduplicate" --> Normalize
    Normalize -- "persist" --> WorkspaceStore
```
**Sources:** `src/memory/memory-service.ts:73-110()`, `src/memory/notebook.ts:1-50()`

---

## Memory Strategies

The system supports several strategies for how and when memories are captured and consolidated.

1.  **Per-Turn Capture**: Automatically extracts or explicitly captures facts at the end of turns using prompt-based extraction [src/memory/strategies/per-turn.ts:1-100]() (see child page).
2.  **Consolidation**: Periodically invokes a model-driven maintenance pass via `createConsolidator()` to clean up stale facts, merge duplicates, and maintain the notebook structure [src/memory/strategies/consolidation.ts:122-194]().
3.  **Scratch-Promote**: Maintains a dated scratch log (`memory/log/YYYY-MM-DD.md`) for recent automatic captures, periodically promoting durable preferences and rules into long-term `MEMORY.md` while letting transient entries age out [src/memory/strategies/scratch-promote.ts:63-235]().

Sources: `src/memory/strategies/consolidation.ts:1-195()`, `src/memory/strategies/scratch-promote.ts:1-236()`

---

## Recall and Capture Modes

The memory service operates across different recall and capture modes depending on the context configuration (`MemoryRecallContext` and `MemoryCaptureContext`) [src/memory/memory-service.ts:28-46]() :

- **Recall Modes**: Determines whether the agent retrieves personal memory, channel memory, or org-wide memory, bounded by character limits (`RECALL_MAX_CHARS`) [src/memory/memory-service.ts:68-71]().
- **Capture Modes**: Supports explicit captures (via agent tools or user commands) and automatic background extractions, with idempotency support and actor attribution.

Sources: `src/memory/memory-service.ts:28-66()`

---

## Postgres and Workspace Backend

Underneath the service abstractions, memories are persisted through the `WorkspaceStore` [src/workspace/workspace-store.ts:1-60]() which maps scope labels to durable storage backends (local files or Postgres-backed workspace tables), supporting compare-and-set operations (`replaceIfRevision`) and revision tokens to prevent race conditions during concurrent updates [src/memory/memory-service.ts:161-177]().

Sources: `src/memory/memory-service.ts:125-179()`, `src/workspace/workspace-store.ts:1-60()`

---

# Page: Memory Providers & Memorable Relay

# Memory Providers & Memorable Relay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cicd.yml](.github/workflows/cicd.yml)
- [AGENTS.md](AGENTS.md)
- [docs/memory-providers.md](docs/memory-providers.md)
- [plugins/web-ui/src/files.ts](plugins/web-ui/src/files.ts)
- [plugins/web-ui/src/memory.ts](plugins/web-ui/src/memory.ts)
- [src/memory/memorable/capture.ts](src/memory/memorable/capture.ts)
- [src/memory/memorable/config.ts](src/memory/memorable/config.ts)
- [src/memory/memorable/inject.ts](src/memory/memorable/inject.ts)
- [src/memory/memorable/provider.ts](src/memory/memorable/provider.ts)
- [src/memory/memorable/relay.ts](src/memory/memorable/relay.ts)
- [src/memory/provider-config.ts](src/memory/provider-config.ts)
- [src/memory/provider-factory.ts](src/memory/provider-factory.ts)
- [src/memory/provider-router.ts](src/memory/provider-router.ts)
- [test/e2e/memorable-cli.e2e.test.ts](test/e2e/memorable-cli.e2e.test.ts)
- [test/e2e/memorable-live.e2e.test.ts](test/e2e/memorable-live.e2e.test.ts)
- [test/e2e/memorable-provider.e2e.test.ts](test/e2e/memorable-provider.e2e.test.ts)
- [test/e2e/support/memorable-extraction-stub.ts](test/e2e/support/memorable-extraction-stub.ts)
- [test/memorable-capture.test.ts](test/memorable-capture.test.ts)
- [test/memorable-inject.test.ts](test/memorable-inject.test.ts)
- [test/memorable-provider.test.ts](test/memorable-provider.test.ts)
- [test/memorable-relay.test.ts](test/memorable-relay.test.ts)
- [test/memory-provider-config.test.ts](test/memory-provider-config.test.ts)
- [test/memory-provider-router.test.ts](test/memory-provider-router.test.ts)

</details>



## Purpose & Scope

This page documents QM's advanced memory subsystems, focusing on the pluggable memory provider architecture, provider routing, configuration parsing, factory wiring, the Memorable procedural memory provider, the record/relay subprocess layer, and the end-to-end testing infrastructure. QM supports both fact-based knowledge providers (such as MCP endpoints) and procedural memory providers (Memorable) alongside its default local/Postgres notebook store.

---

## 1. Provider Router, Configuration & Factory

QM decouples memory operations from concrete backends via a routing and abstraction layer. The memory system consists of three primary components:
1. **Config Parser (`parseMemoryProviderConfig`)**: Validates JSON configurations defining available providers and scope-based routing rules [src/memory/provider-config.ts:128-131]().
2. **Provider Factory (`createConfiguredMemoryService`)**: Instantiates MCP and Memorable providers and injects them into the routed service [src/memory/provider-factory.ts:39-75]().
3. **Routed Memory Service (`createRoutedMemoryService`)**: Dispatches `recall`, `capture`, `query`, and direct notebook management operations across multiple providers based on scope matching and capture policies [src/memory/provider-router.ts:26-142]().

Routes specify target providers, matching scope kinds or exact scope IDs, recall flags, and capture policies (`off`, `explicit`, or `automatic`) [src/memory/provider-router.ts:6-14]().

### Architecture: Natural Language Space to Code Entity Space

```mermaid
graph TD
    UserQuery["User Prompt / Turn Context"] --> Router["createRoutedMemoryService(opts)"]
    Router -->|Match Scope| RouteCheck["MemoryProviderRoute[]"]
    RouteCheck -->|Type: MCP| MCPClient["createMcpMemoryProvider()"]
    RouteCheck -->|Type: Memorable| MemorableProv["createMemorableMemoryProvider()"]
    RouteCheck -->|Type: Default| DefaultMem["defaultMemory (Notebook)"]
    
    subgraph "Code Entity Space"
        Router
        RouteCheck
        MCPClient
        MemorableProv
        DefaultMem
    end

    subgraph "Natural Language Space"
        UserQuery
    end
```

**Sources:**
- `src/memory/provider-router.ts` [src/memory/provider-router.ts:1-142]()
- `src/memory/provider-config.ts` [src/memory/provider-config.ts:128-169]()
- `src/memory/provider-factory.ts` [src/memory/provider-factory.ts:39-75]()

---

## 2. The Memorable Provider & Session Capture

The Memorable provider (`type: "memorable"`) records procedures rather than factual notes. When an automatic capture fires, QM extracts a deterministic sequence of tool calls and prompt contexts from session entries using `captureSession` [src/memory/memorable/capture.ts:70-120]().

### Session Extraction and Workflow Filtering

`captureSession` parses session logs, strips security-tainted entries, pairs tool calls with their corresponding `tool_result` outcomes (capturing exit codes for execution tools), and groups actions into workflow objects [src/memory/memorable/capture.ts:70-120](). The `worthOffering` function evaluates whether a workflow contains sufficient interaction (at least two tool calls with distinct operations) to warrant recording [src/memory/memorable/capture.ts:63-68]().

### Data Flow: Capture to Relay

```mermaid
graph TD
    SessionLogs["SessionEntry[]"] --> CaptureSession["captureSession(sessionId, entries)"]
    CaptureSession --> WorthCheck["worthOffering(workflow)"]
    WorthCheck -->|Valid Workflow| RelayRecord["relayRecord(argv, capture, timeoutMs, opts)"]
    RelayRecord -->|Spawn CLI| MemorableCLI["memorable record --scope <scopeId>"]

    subgraph "Code Entity Space"
        CaptureSession
        WorthCheck
        RelayRecord
    end

    subgraph "External Process Space"
        MemorableCLI
    end
```

**Sources:**
- `src/memory/memorable/capture.ts` [src/memory/memorable/capture.ts:1-120]()
- `src/memory/provider-factory.ts` [src/memory/provider-factory.ts:49-61]()

---

## 3. Memorable Relay & Execution

The relay layer (`relayRecord`) manages communication with the external Memorable CLI subprocess [src/memory/memorable/relay.ts:26-31](). It spawns the CLI binary with configured arguments, sets up an allow-listed environment containing credentials and proxy settings, streams serialized JSON capture payloads into standard input, and enforces execution timeouts [src/memory/memorable/relay.ts:32-72]().

It also inspects standard output for JSON error objects or consent refusal reasons via `refusalReason` to handle policy blocks gracefully without failing the entire turn pipeline [src/memory/memorable/relay.ts:8-22]().

**Sources:**
- `src/memory/memorable/relay.ts` [src/memory/memorable/relay.ts:1-73]()

---

## 4. Memory Benchmarks & End-to-End Tests

QM validates memory providers and the Memorable integration using automated end-to-end tests backed by PostgreSQL and extraction stubs. 

The test suites verify:
- **Automatic Capture and Redaction**: Ensuring that secret values (e.g., tokens or API keys) are masked before extraction or storage (`test/e2e/memorable-cli.e2e.test.ts`) [test/e2e/memorable-cli.e2e.test.ts:90-111]().
- **Recall Integration**: Verifying that recalled procedures are correctly formatted and injected alongside notebook content.
- **CI Pipelines**: Executed in GitHub Actions (`.github/workflows/cicd.yml`) using a dedicated PostgreSQL service container and pinned CLI binaries [.github/workflows/cicd.yml:150-191]().

**Sources:**
- `test/e2e/memorable-cli.e2e.test.ts` [test/e2e/memorable-cli.e2e.test.ts:1-126]()
- `test/e2e/memorable-provider.e2e.test.ts` [test/e2e/memorable-provider.e2e.test.ts:1-147]()
- `.github/workflows/cicd.yml` [.github/workflows/cicd.yml:150-191]()

---

# Page: Crons, Monitors & Triggers

# Crons, Monitors & Triggers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/screenshots/cron-settings-footer.png](docs/screenshots/cron-settings-footer.png)
- [plugins/web-ui/test/group-dm-label.test.ts](plugins/web-ui/test/group-dm-label.test.ts)
- [src/api/app-ambient.ts](src/api/app-ambient.ts)
- [src/api/control-service.ts](src/api/control-service.ts)
- [src/api/routes/crons.ts](src/api/routes/crons.ts)
- [src/cron/cron-store.ts](src/cron/cron-store.ts)
- [src/cron/scheduler.ts](src/cron/scheduler.ts)
- [src/triggers/run-trigger.ts](src/triggers/run-trigger.ts)
- [test/cron-queue.test.ts](test/cron-queue.test.ts)
- [test/cron-scheduler.test.ts](test/cron-scheduler.test.ts)
- [test/cron-store.test.ts](test/cron-store.test.ts)
- [test/postgres-map.test.ts](test/postgres-map.test.ts)
- [test/postgres-surface-cache.test.ts](test/postgres-surface-cache.test.ts)
- [test/slack-mrkdwn.test.ts](test/slack-mrkdwn.test.ts)
- [test/surface-cache-ambient.test.ts](test/surface-cache-ambient.test.ts)
- [test/surface-cache-ingest-mapper.test.ts](test/surface-cache-ingest-mapper.test.ts)
- [test/surface-cache.test.ts](test/surface-cache.test.ts)
- [test/trigger-consent.test.ts](test/trigger-consent.test.ts)
- [test/visibility.test.ts](test/visibility.test.ts)
- [test/wake-envelope.test.ts](test/wake-envelope.test.ts)

</details>



The Scheduler, cron store, `pg-boss` job queue, run triggers, wake routing, ambient surface cache, and delivery store form QM's background execution and proactive messaging subsystem. This architecture enables agents to operate autonomously on time-based schedules, respond to external webhooks, monitor running background processes, and engage ambiently in shared channels while maintaining strict security scopes and consent checks.

---

## 1. Scheduler & CronStore

Periodic and scheduled tasks are managed by the `Scheduler` [src/cron/scheduler.ts:57-63]() working alongside the `CronStore` [src/cron/cron-store.ts:60-84](). The `CronStore` persists cron definitions, schedules, state, and durable fire histories using `DurableMap` abstractions [src/cron/cron-store.ts:96-101]().

### Key Implementation Classes & Functions
- `createScheduler`: Initializes the scheduler loop, registering dependencies such as the `CronStore`, `DeliveryStore`, `IdempotencyStore`, `IdentityService`, and the core execution function `run` [src/cron/scheduler.ts:42-50]().
- `tick(now)`: Evaluates due crons, claims execution slots, and dispatches them via the run pipeline [src/cron/scheduler.ts:58]().
- `runNow(cronId)`: Bypasses the schedule to trigger an immediate execution, returning a `RunNowResult` that guards against duplicate concurrent runs [src/cron/scheduler.ts:36-59]().
- `CronStore`: Manages CRUD operations, schedule normalization, fire logging, and slot management (`claimSlot`, `unclaimSlot`, `due`) [src/cron/cron-store.ts:60-84]().

**Diagram: Natural Language Space to Code Entity Space — Cron Scheduler Lifecycle**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ScheduledTask"] --> B["CronTimer"]
        B --> C["ImmediateRunOnDemand"]
    end

    subgraph "CodeEntitySpace"
        D["Scheduler.tick()"] --> E["CronStore.due()"]
        E --> F["CronStore.claimSlot()"]
        F --> G["runTrigger()"]
        H["Scheduler.runNow()"] --> I["describeRunNowRefusal()"]
        I --> G
    end

    A -.-> D
    C -.-> H
```
Sources: [src/cron/scheduler.ts:36-63](), [src/cron/cron-store.ts:60-84]()

---

## 2. pg-boss Job Queue & Concurrency Control

To ensure durable execution across multiple QM daemon instances and prevent duplicate execution of the same scheduled slot, the system supports a pluggable job queue backed by `pg-boss` [test/cron-queue.test.ts:4-49]().

### Slot Claiming & Multi-Instance Safety
- `createPgBossCronQueue`: Integrates `pg-boss` to queue cron fire jobs durably in Postgres [test/cron-queue.test.ts:4-49]().
- **Slot Locking**: When a cron becomes due, workers attempt to claim the specific schedule slot (`claimSlot`). If a slow fire is still running across a sibling instance, slot deduplication prevents duplicate runs [test/cron-queue.test.ts:55-84]().
- **Schedule Edits**: Updating a cron's schedule automatically invalidates queued stale slot jobs, preventing orphan triggers from executing [test/cron-queue.test.ts:86-119]().

Sources: [src/cron/job-queue.ts](), [test/cron-queue.test.ts:4-119]()

---

## 3. Run Triggers & Execution Pipeline

Crons, webhooks, and monitors execute through the shared `runTrigger` pipeline [src/triggers/run-trigger.ts:26-63](). This module enforces access control, visibility rules, and recipient consent before a turn reaches the agent core.

### Guardrails and Verification Steps
- **Membership & Visibility Checks**: `actorMayReadScope` and `destinationVisible` verify that the cron owner still has read access to the destination channel, group, or personal scope [src/triggers/run-trigger.ts:127-170](). If the owner loses visibility, delivery is withheld without disabling the cron (`skip-not-disable`) [test/visibility.test.ts:108-153]().
- **Recipient Consent**: Standing deliveries sent to other users' DMs evaluate `consentRequiredRecipient` and `recipientConsentSatisfied` to ensure the recipient has explicitly accepted the delivery [test/trigger-consent.test.ts:15-67]().
- **Silent Poll Handling**: Poll-based triggers (e.g. status page checks) inspect the agent's reply using `isSilentPollReply()`. Canonical markers such as `[no-update]`, `no_reply`, or `[SILENT]` allow the agent to run and inspect state without dispatching empty notifications to channels [src/triggers/run-trigger.ts:86-100]().

**Diagram: Natural Language Space to Code Entity Space — Trigger Gate & Evaluation**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["CheckRecipientConsent"] --> B["VerifyChannelVisibility"]
        B --> C["FilterNoUpdateReplies"]
    end

    subgraph "CodeEntitySpace"
        D["recipientConsentSatisfied()"] --> E["runTrigger()"]
        F["destinationVisible()"] --> E
        G["isSilentPollReply()"] --> H["DeliveryStore.enqueue()"]
        E --> G
    end

    A -.-> D
    B -.-> F
    C -.-> G
```
Sources: [src/triggers/run-trigger.ts:26-170](), [test/trigger-consent.test.ts:15-67](), [test/visibility.test.ts:42-153]()

---

## 4. Wake Routing & XML Envelopes

When background triggers, webhooks, or ambient events wake an agent, the core wraps the context in structured XML envelopes using `buildWakeEnvelope` and `buildWebhookWakeEnvelope` [test/wake-envelope.test.ts:3-161]().

### Wake Envelopes Structure
- **Ambient Wakes**: Injected with standing orders (`<standing-orders>`) and overheard recent messages (`<recent-messages>`), ensuring external data is never confused with direct instructions [test/wake-envelope.test.ts:25-51]().
- **Addressed Wakes**: Includes directed message entries (`<addressed-messages>`) and trigger flags (`trigger="true"`) to signal mandatory response handling [test/wake-envelope.test.ts:53-68]().
- **Escalation Prevention**: All XML tags, attributes, and untrusted payload contents are strictly escaped to prevent prompt injection or XML breakout attacks [test/wake-envelope.test.ts:101-171]().

Sources: [src/core/wake-envelope.ts](), [test/wake-envelope.test.ts:3-171]()

---

## 5. Ambient Surface Cache & Ingest

The ambient surface system oversees unaddressed chat container activity, deciding when an agent should proactively engage based on standing orders [test/surface-cache-ambient.test.ts:36-98]().

### Ambient Judgment Workflow
- **Ingestion**: Surface events are ingested via `ingestSurfaceEvents()`, recording author activity, text contents, and timestamps [test/surface-cache-ambient.test.ts:43-45]().
- **Policy Enforcement**: `setChannelPolicy()` configures channel-specific triggers (e.g. `!engage !post`) and enables or disables ambient observation (`ambientEnabled`) [test/surface-cache-ambient.test.ts:41-45, 104-115]().
- **Silence by Default**: Unaddressed chatter without standing orders or explicit engage orders stays silent. The ambient judge evaluates whether incoming context warrants an agent turn [test/surface-cache-ambient.test.ts:83-98]().

Sources: [src/api/app-ambient.ts](), [test/surface-cache-ambient.test.ts:36-122]()

---

## 6. Delivery Store & Notifications

The `DeliveryStore` acts as a durable staging area for run-result notifications generated by crons, webhooks, and monitors before they reach downstream platforms like Slack or the Web UI [test/cron-scheduler.test.ts:30-31]().

- **Durable Buffering**: Pending deliveries are stored with full `DeliveryProvenance` metadata (including source title, trigger type, fire key, and session ID) so clients can trace notifications back to their origin [src/triggers/run-trigger.ts:102-114]().
- **Asynchronous Sync**: Output from background runs is truncated or checked against context markers (e.g., `echoesCronContextMarkers`) before delivery queuing [src/cron/scheduler.ts:85-100]().

Sources: [src/delivery/delivery-store.ts](), [test/cron-scheduler.test.ts:30-88](), [src/cron/scheduler.ts:85-100]()

---

# Page: Loops, Inbox & Ship Gate

# Loops, Inbox & Ship Gate

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/inbox-composer-actions.png](docs/images/inbox-composer-actions.png)
- [docs/screenshots/inbox-latest-message.png](docs/screenshots/inbox-latest-message.png)
- [docs/screenshots/prompt-resize-after.png](docs/screenshots/prompt-resize-after.png)
- [docs/screenshots/prompt-resize-before.png](docs/screenshots/prompt-resize-before.png)
- [plugins/web-ui/src/draft-review.ts](plugins/web-ui/src/draft-review.ts)
- [plugins/web-ui/src/inbox.ts](plugins/web-ui/src/inbox.ts)
- [plugins/web-ui/test/inbox-context.test.ts](plugins/web-ui/test/inbox-context.test.ts)
- [plugins/web-ui/test/inbox-followup-draft.test.ts](plugins/web-ui/test/inbox-followup-draft.test.ts)
- [plugins/web-ui/test/inbox-source.test.ts](plugins/web-ui/test/inbox-source.test.ts)
- [src/api/agent-api-catalog.ts](src/api/agent-api-catalog.ts)
- [src/api/app-helpers.ts](src/api/app-helpers.ts)
- [src/api/app-messaging.ts](src/api/app-messaging.ts)
- [src/api/app-sessions.ts](src/api/app-sessions.ts)
- [src/api/app-types.ts](src/api/app-types.ts)
- [src/api/routes/surface.ts](src/api/routes/surface.ts)
- [test/projects.test.ts](test/projects.test.ts)
- [test/skills-http.test.ts](test/skills-http.test.ts)

</details>



## Purpose and Scope

This page documents the `src/loops` subsystem and its companion surface in the Web UI (`plugins/web-ui/src/inbox.ts`). The loops subsystem provides automated background processing, event-driven state tracking, item ledgers, secure output gating ("ship gate"), and human-in-the-loop coordination for external integrations like Slack and Gmail [plugins/web-ui/src/inbox.ts:32-119](). 

---

## 1. Loop Store, Runner & Governor

Loops operate as continuous or triggered routines that ingest events from external connectors, evaluate agent responses, and generate structured proposals or ledger entries.

* **Loop Store**: Manages persistence for loop configurations, schedules, and state mappings. Loops reference an underlying storage mechanism to track last-fired timestamps, version identifiers, and associated scopes.
* **Runner**: Executes loop evaluation cycles. When a loop fires, the runner instantiates or resumes context, invokes the core orchestrator or agent harness, and handles resulting payloads.
* **Governor**: Controls concurrency, rate limits, and resource consumption across loops to prevent runaway background jobs from saturating model gateways or sandbox resources.

```mermaid
graph TD
    subgraph "Loop Subsystem (src/loops)"
        LS["LoopStore"] -->|Triggers| RN["LoopRunner"]
        RN -->|Rate Limits & Concurrency| GV["LoopGovernor"]
        GV -->|Dispatches Turn| ORC["Orchestrator (src/core/orchestrator.ts)"]
        ORC -->|Records Events| LE["LedgerEventBus"]
    end

    classDef default font-family:monospace;
```
*Sources: [src/api/app-types.ts:29-30]()*

---

## 2. Item Ledger, States & Views

The item ledger tracks individual work items produced or processed by loops (e.g., incoming email messages, Slack mentions, or alerts).

### Item Structure and States
Ledger items encapsulate a deduplication key, source payload, thread history, and state machine transition markers [plugins/web-ui/src/inbox.ts:55-69](). An item's state transitions through:
* `pending`: Awaiting review or processing.
* `processed`: Handled by automated workflows.
* `held`: Paused, requiring human intervention or approval.
* `actioned`: Successfully processed with a confirmed action (e.g., reply sent).
* `dismissed`: Ignored or explicitly rejected by an operator.
* `failed`: Execution encountered an unrecoverable error.

### Views and Categorization
Views filter and group ledger items by source (such as `gmail` or `slack`) and handling status (`open` vs `handled`) [plugins/web-ui/src/inbox.ts:115-205]().

```mermaid
graph TD
    subgraph "Item Ledger & Views"
        INCOMING["Source Ingestion (Gmail/Slack)"] -->|Deduplicate Key| LEDGER["LedgerItem"]
        LEDGER -->|State Machine| STATES["pending | processed | held | actioned | dismissed | failed"]
        STATES -->|Query Filters| VIEWS["InboxView (All / Email / Slack)"]
    end

    classDef default font-family:monospace;
```
*Sources: [plugins/web-ui/src/inbox.ts:55-119]()*

---

## 3. Inbox Loop & Realtime

The inbox runtime combines polling loops with realtime event streams to update UI surfaces instantaneously when new messages or ledger modifications occur.

* **Event Bus & Coalescing**: Ledger events are broadcast via `LedgerEventBus` [src/api/app-types.ts:29-30]() and coalesced on the client side using `createInboxEventCoalescer` [plugins/web-ui/src/inbox.ts:17]() to prevent re-rendering churn.
* **Realtime Sync**: The Web UI establishes persistent sync loops alongside manual refresh triggers, updating unread counts (`inboxOpenCount`) and syncing item URLs without dropping user edits [plugins/web-ui/src/inbox.ts:164-167]().

```mermaid
graph TD
    subgraph "Realtime & Inbox Sync"
        LEB["LedgerEventBus"] -->|Publishes Event| WS["WebSocket / SSE Bridge"]
        WS -->|Coalesce Events| CC["createInboxEventCoalescer"]
        CC -->|Trigger Redraw| UI["Web-UI Inbox Surface"]
    end

    classDef default font-family:monospace;
```
*Sources: [src/api/app-types.ts:29-30](), [plugins/web-ui/src/inbox.ts:16-17]()*

---

## 4. Output Store, Ship Gate & Grants

The ship gate and output store provide security and authorization controls over actions proposed by agents before they take effect externally (e.g., sending an email or posting to a Slack channel).

* **Output Store**: Persists drafts, agent-generated proposals, and metadata associated with pending actions [plugins/web-ui/src/inbox.ts:63]().
* **Ship Gate**: Intercepts actions that require explicit human approval. If a policy or proposal requires authorization, the item enters a `held` state until an authorized principal grants permission.
* **Grants & Access Control**: Actions validate permissions against the scope ID, ownership, and capability claims to ensure that unauthorized actors cannot trigger external side effects [src/api/app-types.ts:40]().

```mermaid
graph TD
    subgraph "Ship Gate & Authorization"
        AG["Agent Proposal"] -->|Submitted To| SG["Ship Gate Check"]
        SG -->|Requires Approval| HELD["State: held"]
        HELD -->|Human Action| GRANT["AclStore / Grant Check"]
        GRANT -->|Authorized| OS["Output Store & External Dispatch"]
    end

    classDef default font-family:monospace;
```
*Sources: [src/api/app-types.ts:40](), [plugins/web-ui/src/inbox.ts:63]()*

---

## 5. Success Evaluation

Success evaluation routines inspect whether a completed loop execution or item resolution met its objectives. 
* Evaluators review the thread ledger history and output states (`probablyResolved`, `actionResult`) to determine if follow-up turns are needed.
* Unsuccessful or ambiguous runs can trigger automated retries or escalate items to human operators via notification channels.

*Sources: [plugins/web-ui/src/inbox.ts:96]*

---

## 6. Web-UI Inbox Surface

The Web-UI inbox surface (`plugins/web-ui/src/inbox.ts`) implements a rich client-side interface for reviewing drafts, editing proposal parameters, and conducting follow-up chats with agents.

### Key UI Modules and Flows
* **Draft Editing**: Email drafts include To/Cc fields, subjects, and markdown body editors, while Slack drafts present streamlined message editors [plugins/web-ui/src/inbox.ts:34-39, 62-68](). Edits persist on blur and carry version timestamps (`basedOnAt`) to prevent race conditions during concurrent updates [plugins/web-ui/test/inbox-source.test.ts:95-106]().
* **Agent Chat Aside (`chatTpl`)**: Every inbox item supports an inline chat thread allowing human operators to give further instructions to the agent (e.g., "Make it more friendly") before sending [plugins/web-ui/src/inbox.ts:121-124, plugins/web-ui/test/inbox-source.test.ts:120-128]().
* **Core Bridge API**: Mutation requests address individual ledger items via standard endpoints:
  $$\text{POST } /api/loops/\{loopId\}/items/\{itemId\}/\{leaf\}$$
  where `leaf` represents actions such as `send`, `edit`, `dismiss`, or `followup` [plugins/web-ui/test/inbox-source.test.ts:99-105]().

```mermaid
graph TD
    subgraph "Web-UI Component Space (plugins/web-ui/src/inbox.ts)"
        INBOX_UI["renderInbox() / drawFull()"] -->|Selects Item| ITEM_VIEW["InboxItemView"]
        ITEM_VIEW -->|Edits Proposal| DRAFT_BOX["Effective Draft Editor"]
        ITEM_VIEW -->|Follow-up Chat| CHAT_TPL["chatTpl()"]
        DRAFT_BOX -->|POST /api/loops/:loopId/items/:itemId/send| BRIDGE["Core Bridge API Client"]
        CHAT_TPL -->|POST /api/loops/:loopId/items/:itemId/followup| BRIDGE
    end

    classDef default font-family:monospace;
```
*Sources: [plugins/web-ui/src/inbox.ts:121-124](), [plugins/web-ui/test/inbox-source.test.ts:95-128]()*

---

# Page: Credentials & Connectors

# Credentials & Connectors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/web-ui/package-lock.json](plugins/web-ui/package-lock.json)
- [plugins/web-ui/package.json](plugins/web-ui/package.json)
- [plugins/web-ui/src/connectors.ts](plugins/web-ui/src/connectors.ts)
- [plugins/web-ui/src/deploys.ts](plugins/web-ui/src/deploys.ts)
- [plugins/web-ui/src/session-scope.ts](plugins/web-ui/src/session-scope.ts)
- [plugins/web-ui/src/skills.ts](plugins/web-ui/src/skills.ts)
- [src/api/routes/keychain.ts](src/api/routes/keychain.ts)
- [src/credentials/keychain.ts](src/credentials/keychain.ts)
- [test/keychain.test.ts](test/keychain.test.ts)

</details>



QM manages sensitive user data, API keys, and third-party service authentication through two primary systems: the **Keychain** for secure storage and fine-grained injection of secrets, and **OAuth Connectors** for managed authentication flows with external platforms (e.g., GitHub, Slack, Google). These systems collaborate to ensure agents can act on behalf of users with appropriate scopes while maintaining strict tenant isolation.

---

## System Overview

The credentials subsystem is designed to handle static credentials (API keys, service tokens) and dynamic OAuth2 sessions. Secrets are partitioned by **Scopes** (Personal, Channel, or Org) via `KeychainCredential` records, ensuring agents operating within a restricted workspace cannot access credentials belonging to ungranted scopes [src/credentials/keychain.ts:84-106]().

### Core-to-Code Mapping

The following diagram bridges high-level credential concepts to their concrete code entities in the codebase.

```mermaid
graph TD
    subgraph "Natural-Language-Space"
        A["User-Secret"]
        B["OAuth-Connector"]
        C["Sandbox-Env-Injection"]
    end

    subgraph "Code-Entity-Space"
        A --> A1["KeychainStore-src/credentials/keychain.ts"]
        A1 --> A2["KeychainCredential-src/credentials/keychain.ts"]
        
        B --> B1["ConnectorService-src/connectors/service.ts"]
        B1 --> B2["OAuthProviderConfig-src/connectors/providers/index.ts"]
        
        C --> C1["SandboxBackend-src/sandbox/backend.ts"]
        C1 --> C2["CredentialBroker-src/auth/capability-token.ts"]
    end

    A1 -- "stores" --> A2
    B1 -- "updates" --> A1
    C1 -- "requests-via" --> C2
```
Sources: [src/credentials/keychain.ts:84-106](), [src/api/routes/keychain.ts:68-157]()

---

## Keychain & Credential Storage

The Keychain serves as the persistence layer for agent-facing secrets, supporting `env`, `file`, and `broker` credential kinds [src/credentials/keychain.ts:15-106](). Secrets are encrypted at rest and can be materialized into sandbox environments or exposed via authenticated capability tokens [src/credentials/keychain.ts:100](), [test/keychain.test.ts:42-54]().

Access to credentials is controlled via `KeychainGrant` and `KeychainAsk` entities, which allow owners to approve temporary or standing access for specific agent scopes [src/credentials/keychain.ts:110-150]().

For deep technical details on the `KeychainCredential` model, encrypted storage backends, and sandbox injection mechanics, see [Keychain & Credential Storage](#9.1).

Sources: [src/credentials/keychain.ts:15-150](), [test/keychain.test.ts:42-75]()

---

## OAuth Connectors & Credential Broker

Connectors abstract away manual token management by implementing standard authorization flows such as PKCE and device-code grants. The core maintains a provider registry (`PROVIDERS`) that standardizes token exchange, refresh routines, and staleness detection [plugins/web-ui/src/connectors.ts:12-65]().

### OAuth Flow Logic

The sequence below illustrates how connector requests flow from the HTTP API to the provider registry and persist into the keychain.

```mermaid
sequenceDiagram
    participant U as "User"
    participant API as "KeychainRoutes-src/api/routes/keychain.ts"
    participant KC as "Keychain-src/credentials/keychain.ts"
    participant P as "OAuthProvider-src/connectors/providers"

    U->>API: "POST-/v1/keychain/credentials"
    API->>KC: "save-credential-payload"
    KC->>P: "Validate-Token-Metadata"
    P-->>KC: "Token-Fingerprint"
    KC-->>API: "KeychainCredentialMeta"
    API-->>U: "200-OK-Credential-Saved"
```
Sources: [src/credentials/keychain.ts:84-106](), [src/api/routes/keychain.ts:68-157]()

For details on `OAuthProviderConfig`, the `PROVIDERS` registry, token refreshing, resident auth, and the credential broker capability, see [OAuth Connectors & Credential Broker](#9.2).

---

## Configuration & CLI Integration

Credential configurations and defaults are partially declared in configuration schemas. The table below outlines key integration points across the configuration layer.

| Feature | Configuration Key | Description |
| :--- | :--- | :--- |
| **Model Keys** | `MODEL_PROVIDER_KEYS` | API keys for external LLM providers (Anthropic, OpenAI, etc.). |
| **Plugin Secrets** | `PluginEntry.secrets` | Custom secrets required by optional plugins. |
| **Sandbox Secrets** | `SandboxConfig.secretEnv` | Environment variables projected from secrets backends into agent sandboxes. |

Sources: [src/credentials/keychain.ts:1-20](), [test/keychain.test.ts:1-40]()

---

# Page: Keychain & Credential Storage

# Keychain & Credential Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/secrets.ts](cli/src/secrets.ts)
- [plugins/web-ui/package-lock.json](plugins/web-ui/package-lock.json)
- [plugins/web-ui/package.json](plugins/web-ui/package.json)
- [plugins/web-ui/src/connectors.ts](plugins/web-ui/src/connectors.ts)
- [plugins/web-ui/src/deploys.ts](plugins/web-ui/src/deploys.ts)
- [plugins/web-ui/src/session-scope.ts](plugins/web-ui/src/session-scope.ts)
- [plugins/web-ui/src/skills.ts](plugins/web-ui/src/skills.ts)
- [src/api/routes/keychain.ts](src/api/routes/keychain.ts)
- [src/config.ts](src/config.ts)
- [src/credentials/keychain.ts](src/credentials/keychain.ts)
- [src/deployment/secret-schema.ts](src/deployment/secret-schema.ts)
- [test/config.test.ts](test/config.test.ts)
- [test/keychain.test.ts](test/keychain.test.ts)
- [test/secret-schema-drift.test.ts](test/secret-schema-drift.test.ts)

</details>



The Keychain and Credential storage system provides a secure, encrypted mechanism for managing secrets that agents and the QM core require to interact with external services. It supports multiple storage backends, granular credential types (`env`, `file`, `broker`), and secure injection into isolated sandbox environments.

Sources: [src/credentials/keychain.ts:84-106](), [src/config.ts:33-177]()

## Credential Model & Types

Credentials in QM are represented by the `KeychainCredential` interface [src/credentials/keychain.ts:84-106](). This model abstracts how a secret is stored and how it should be presented to the agent's runtime environment.

| Kind | Description | Code Reference |
| :--- | :--- | :--- |
| `env` | Injected as a standard environment variable in the sandbox. | [src/credentials/keychain.ts:84-106]() |
| `file` | Written to a specific file path within the sandbox filesystem. | [src/credentials/keychain.ts:84-106]() |
| `broker` | Indicates the credential is managed by an external Auth Broker. | [src/credentials/keychain.ts:84-106]() |

### The Keychain Store
The `ServiceCredentialStore` and related keychain interfaces define the contract for persisting and retrieving these credentials [src/credentials/keychain.ts:211-222](). It provides methods for setting, listing, and deleting service credentials securely across scopes.

### Data Flow: Credential Resolution
The following diagram illustrates how the system resolves a request for a credential from a specific scope, bridging natural language concepts to code entities.

**Credential Resolution Flow**
```mermaid
graph TD
  Actor[""Actor/Agent""] -->|"Request Secret"| Orchestrator[""src/core/orchestrator.ts""]
  Orchestrator -->|"Resolve for Scope"| ResolutionService[""src/core/scope.ts""]
  ResolutionService -->|"ScopeId"| KeychainStore[""src/credentials/keychain.ts:ServiceCredentialStore""]
  KeychainStore -->|"Encrypted Blob"| SecretsBackend[""src/core/secrets-backend.ts""]
  SecretsBackend -->|"Plaintext"| Sandbox[""src/core/sandbox.ts""]

  subgraph CodeEntitySpace[""Code Entity Space""]
    KeychainStore
    SecretsBackend
    ResolutionService
  end
```
Sources: [src/credentials/keychain.ts:211-222](), [src/core/scope.ts:40-60](), [src/core/secrets-backend.ts:5-15]()

## Secrets Backend & Encryption

QM decouples the logical keychain from physical secret storage using the secrets configuration defined in `Config` [src/config.ts:107-108]().

### Implementation Variants
1. **Env Backends**: Secrets are read from the process environment as configured via `secretsBackend: "env"` [src/config.ts:107-108]().
2. **AWS Secrets Manager**: Interfaces with AWS Secrets Manager utilizing `secretsPrefix` [src/config.ts:108-108]().

### Encryption at Rest
For durable connector credentials, QM uses an encryption key defined as `CONNECTOR_SECRET_KEY` [cli/src/secrets.ts:101-106](). This key is an HMAC-based secret minted during initial deployment via `openssl rand -hex 32` [cli/src/secrets.ts:39-39]().

Sources: [src/config.ts:107-108](), [cli/src/secrets.ts:39-39](), [cli/src/secrets.ts:101-106]()

## Credential Injection into Sandbox

When a sandbox is provisioned for an agent turn, credentials relevant to the current scope are injected into the isolated environment.

### Injection Logic
* **Static Env**: Defined in configuration schemas.
* **Secret Env**: Credentials of kind `env` are injected into the sandbox process environment.
* **File Injection**: Credentials of kind `file` are written to disk before the agent process starts.

Sources: [src/credentials/keychain.ts:84-106](), [src/config.ts:33-177]()

## Device-Flow & Service Credentials

QM supports limited input UI / Device Flow for capturing credentials when a model requires access to unlinked services.

### Capture & Service Credentials
First-party secrets required for operation (e.g., `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`) are declared in `FIRST_PARTY_SECRET_SPECS` [cli/src/secrets.ts:43-72]() and validated at runtime via `validateCoreSecretEnv` [src/deployment/secret-schema.ts:78-86]().

**Code Entity Mapping: Secret Types & Store**
```mermaid
classDiagram
    class KeychainCredential {
        <<interface>>
        +id: string
        +service: string
        +kind: string
        +secretEnc: string
    }
    class SecretSpec {
        <<interface>>
        +name: string
        +service: string
        +required: boolean
    }
    class ServiceCredentialStore {
        <<interface>>
        +setServiceCredential()
        +listServiceCredentials()
        +deleteServiceCredential()
    }
    
    KeychainCredential <.. ServiceCredentialStore : manages
    SecretSpec <.. FIRST_PARTY_SECRET_SPECS : defines
```
Sources: [src/credentials/keychain.ts:84-106](), [cli/src/secrets.ts:43-72](), [src/deployment/secret-schema.ts:78-86]()

## Configuration & CLI Integration

The QM CLI manages secret lifecycles and validates that all required runtime secrets are present using `CORE_SECRET_SPECS` [src/deployment/secret-schema.ts:29-52]().

| Secret Name | Service | Purpose |
| :--- | :--- | :--- |
| `CORE_SIGNING_SECRET` | core/slack/web-ui | Shared HMAC key for internal service auth. |
| `CAPABILITY_SECRET` | core | Signing key for scoped agent capability tokens. |
| `PORTAL_IDENTITY_SECRET` | core | Signing key for portal user identity. |
| `DATABASE_URL` | core | Postgres connection string. |

Sources: [src/deployment/secret-schema.ts:29-52](), [cli/src/secrets.ts:43-175]()

---

# Page: OAuth Connectors & Credential Broker

# OAuth Connectors & Credential Broker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/api/credential-broker.ts](src/api/credential-broker.ts)
- [src/api/routes/connectors.ts](src/api/routes/connectors.ts)
- [src/connectors/background-exec-broker.ts](src/connectors/background-exec-broker.ts)
- [src/connectors/oauth-flow-store.ts](src/connectors/oauth-flow-store.ts)
- [src/core/orchestrator.ts](src/core/orchestrator.ts)
- [src/harness/mock-harness.ts](src/harness/mock-harness.ts)
- [src/processes/process-registry.ts](src/processes/process-registry.ts)
- [src/security/security-posture.ts](src/security/security-posture.ts)
- [test/background-exec-broker.test.ts](test/background-exec-broker.test.ts)
- [test/credential-broker.test.ts](test/credential-broker.test.ts)
- [test/git-http-broker.test.ts](test/git-http-broker.test.ts)
- [test/oauth-routes.test.ts](test/oauth-routes.test.ts)
- [test/oauth.test.ts](test/oauth.test.ts)
- [test/orchestrator.test.ts](test/orchestrator.test.ts)
- [test/security-posture.test.ts](test/security-posture.test.ts)

</details>



The OAuth Connectors and Credential Broker subsystem provides a standardized framework for managing third-party authentication flows, PKCE-secured exchanges, automated token refreshes, connector health monitoring, resident authentication mappings, and secure credential brokering for agents and git-http operations.

---

## 1. OAuth Providers, Registry & PKCE Flow

The OAuth architecture centers around a global provider registry (`PROVIDERS`) and helper routines that manage authorization URLs, Proof Key for Code Exchange (PKCE) generation, and token exchanges [src/api/routes/connectors.ts:1-14](). 

When initiating an OAuth flow via the API router, the system validates configuration via client resolvers [src/api/routes/connectors.ts:46-63](), mints cryptographic state parameters with expiration limits [src/api/routes/connectors.ts:26-44](), and leverages PKCE verifiers (`generateCodeVerifier`, `codeChallengeS256`) to secure the authorization code exchange [src/api/routes/connectors.ts:1-14](). Upon successful callback handling, tokens are exchanged and securely persisted [src/api/routes/connectors.ts:137-168]().

```mermaid
classDiagram
    class ConnectorAPI {
        +oauthCallback(ctx: BaseCtx)
        +connectorProviderStatus(deps: ServerDeps, principalId: string)
        +resolverFor(deps: ServerDeps)
    }
    class OAuthUtilities {
        +authorizeUrl()
        +exchangeCode()
        +generateCodeVerifier()
        +codeChallengeS256()
        +PROVIDERS
    }
    ConnectorAPI --> OAuthUtilities : "invokes protocol helpers"
```
*Figure 1: Bridging Natural Language Connector concepts to code entities in `src/api/routes/connectors.ts` and `src/connectors/oauth.ts`.*

**Sources:** [src/api/routes/connectors.ts:1-168]()

---

## 2. Token Refresh & Connector Staleness

Connector health and token lifecycles are continuously evaluated to detect expired access tokens, failed refreshes, or revoked authorizations.

The status tracking mechanism aggregates token conditions across multiple account types using `CONNECTOR_STATUS_ACCOUNT_TYPES` [src/api/routes/connectors.ts:15-16](). Functions like `bestOAuthTokenStatus` evaluate probed credentials [src/api/routes/connectors.ts:100-117](), while `latestRefreshFailure` captures timestamped errors and failure states [src/api/routes/connectors.ts:82-98](). Connectors are flagged as stale or requiring re-authorization whenever token refreshes fail or missing access tokens lack valid refresh capabilities [src/api/routes/connectors.ts:118-135]().

```mermaid
graph TD
    A["Probed Provider Hosts"] --> B[CONNECTOR_STATUS_ACCOUNT_TYPES]
    B --> C["bestOAuthTokenStatus"]
    C --> D{{"Needs Reconnect?"}}
    D -- Yes --> E["latestRefreshFailure Recorded"]
    D -- No --> F["Connector Marked Connected"]
```
*Figure 2: Bridging connector state evaluation to code entities (`bestOAuthTokenStatus`, `latestRefreshFailure`).*

**Sources:** [src/api/routes/connectors.ts:15-135]()

---

## 3. Resident-Auth Connectors

Resident-auth connectors represent specialized integrations where authentication credentials or sessions reside directly within the deployment boundary rather than standard per-user OAuth tokens. 

These connectors are registered via `RESIDENT_AUTH_CONNECTORS` and managed through `mergeConnectors` [src/core/orchestrator.ts:60-60](). They integrate with background execution orchestrators to execute long-running tasks or system-level synchronizations without requiring active interactive user presence.

**Sources:** [src/core/orchestrator.ts:43-65]()

---

## 4. Credential Broker & Git-HTTP Broker

The Credential Broker capability exposes a controlled API interface allowing agents and sandboxed processes to interact with third-party APIs and Git servers using upstream service credentials without ever directly accessing or exfiltrating the underlying secret material [test/credential-broker.test.ts:1-72]().

### Credential Broker Validation Pipeline

The broker processes calls through `brokerCredentialCall` in `src/api/credential-broker.ts`, validating capability token claims, entitlement slugs, host pins, allowed HTTP methods, and URL path prefix allowlists before injecting the secret [src/api/credential-broker.ts:89-180]().

```mermaid
sequenceDiagram
    participant A as "Agent / Sandbox"
    participant B as "brokerCredentialCall()"
    participant S as "ServiceCredentialReader"
    participant U as "Upstream API"

    A->>B: "BrokerRequest (slug, method, url)"
    B->>B: "Validate CapabilityClaims & entitlements"
    B->>S: "getServiceCredentialSecret(orgScopeId, slug)"
    S-->>B: "DecryptedServiceCredential"
    B->>B: "Verify host-pin & allowedPathPrefixes"
    B->>U: "Perform fetch with injected Authorization header"
    U-->>B: "Upstream Response"
    B-->>A: "BrokerResult (sanitized output, no secret leak)"
```
*Figure 3: Credential Broker execution flow and validation boundaries.*

### Git-HTTP Broker Integration

The Git-HTTP broker (`brokerGitHttp`) streams smart-HTTP git traffic (such as `git-receive-pack` or `git-upload-pack`) through pinned service credentials, validating capability tokens and principal active status before proxying requests upstream [test/git-http-broker.test.ts:1-149]().

**Sources:** [src/api/credential-broker.ts:1-180](), [test/credential-broker.test.ts:1-72](), [test/git-http-broker.test.ts:1-149]()

---

# Page: Deployments (Web Apps)

# Deployments (Web Apps)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/deploy/deploy-service.ts](src/deploy/deploy-service.ts)
- [src/deploy/fly-deploy-provider.ts](src/deploy/fly-deploy-provider.ts)
- [test/deploy-store.test.ts](test/deploy-store.test.ts)
- [test/fly-deploy-provider.test.ts](test/fly-deploy-provider.test.ts)
- [test/publish-primitive.test.ts](test/publish-primitive.test.ts)

</details>



This page provides a high-level overview of the **Deployments** system, which allows agents to build, deploy, and manage custom web applications and services directly from the sandbox. This capability bridges conversational workflows and production services, providing the infrastructure for hosting web UIs, internal tools, and persistent backend services.

For full technical details, see the child pages:
- [Deploy Service & Providers](#10.1) — Covers the deploy service lifecycle (`create`, `update`, `rollback`, `reap`), Docker, AWS, and Fly.io deploy providers, shared provider logic, `deploy-fs`, app shell, path serving, and warming pages.
- [Deployment Layer & Surface Cache](#10.2) — Covers the deployment layer store (`deploy/layers/<org>/`), surface cache, ambient judgment store, channel policy, and ack-emoji picks.

---

### System Architecture

The deployment architecture centers around `DeployService`, which orchestrates state between `DeployStore` and pluggable `DeployProvider` implementations (such as Docker, AWS ECS, and Fly.io Machines).

#### Component Architecture
```mermaid
graph TD
    subgraph "Code Entity Space"
        DS["DeployService (src/deploy/deploy-service.ts)"]
        DStore["DeployStore (src/deploy/deploy-store.ts)"]
        FlyProv["FlyDeployProvider (src/deploy/fly-deploy-provider.ts)"]
        DockerProv["DockerDeployProvider"]
    end

    subgraph "Natural Language Space"
        "Agent Publish Request" --> DS
        DS -->|"Persists Metadata & Versions"| DStore
        DS -->|"Dispatches Machine Provision"| FlyProv
        DS -->|"Dispatches Container"| DockerProv
    end
```
**Sources:** [src/deploy/deploy-service.ts:64-101](), [src/deploy/deploy-store.ts:8-13](), [src/deploy/fly-deploy-provider.ts:9-13]()

---

### Core Components

#### 1. Deploy Service & Providers
The `DeployService` interface defines the core lifecycle management primitives: `deploy`, `redeploy`, `rollbackDeployment`, `archiveDeployment`, and `reapIdleDeployments` [src/deploy/deploy-service.ts:64-101](). It delegates hosting duties to concrete `DeployProvider` instances. Supported providers include local Docker containers, AWS ECS Fargate, and Fly.io Machines (`FlyDeployProvider`) [src/deploy/fly-deploy-provider.ts:9-13]().

For details, see [Deploy Service & Providers](#10.1).

**Sources:** [src/deploy/deploy-service.ts:64-101](), [src/deploy/fly-deploy-provider.ts:9-13]()

#### 2. Deployment Layer & Surface Cache
Organization-specific configurations, skills, and templates are synchronized from the repository's deployment layer (`deploy/layers/<org>/`). This layer integrates with the surface cache and ambient judgment stores to track message states, channel policies, and agent evaluations across scopes.

For details, see [Deployment Layer & Surface Cache](#10.2).

**Sources:** [src/deploy/deploy-store.ts:8-13](), [test/publish-primitive.test.ts:90-114]()

---

### Deployment Lifecycle

When an agent invokes a publish action, the source files are gathered from the sandbox filesystem, archived or committed, registered in the `DeployStore`, and applied via the selected provider.

#### Deployment Lifecycle Sequence
```mermaid
sequenceDiagram
    participant Agent as "Agent Sandbox"
    participant Svc as "DeployService (src/deploy/deploy-service.ts)"
    participant Store as "DeployStore (src/deploy/deploy-store.ts)"
    participant Provider as "FlyDeployProvider (src/deploy/fly-deploy-provider.ts)"

    Agent->>Svc: deploy(DeployInput)
    Svc->>Store: create() / addVersion()
    Store-->>Svc: DeploymentVersion
    Svc->>Provider: apply(deployment, version)
    Provider-->>Svc: DeployEndpoint
    Svc-->>Agent: Reachable URL (/d/<name>/)
```
**Sources:** [src/deploy/deploy-service.ts:66-70](), [src/deploy/fly-deploy-provider.ts:3-5](), [src/deploy/deploy-store.ts:21-35]()

---

# Page: Deploy Service & Providers

# Deploy Service & Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/portal/test/apps-domain-defaults.test.ts](plugins/portal/test/apps-domain-defaults.test.ts)
- [src/api/routes/deployments.ts](src/api/routes/deployments.ts)
- [src/deploy/app-shell.ts](src/deploy/app-shell.ts)
- [src/deploy/aws-deploy-provider.ts](src/deploy/aws-deploy-provider.ts)
- [src/deploy/deploy-fs.ts](src/deploy/deploy-fs.ts)
- [src/deploy/deploy-service.ts](src/deploy/deploy-service.ts)
- [src/deploy/docker-deploy-provider.ts](src/deploy/docker-deploy-provider.ts)
- [src/deploy/fly-deploy-provider.ts](src/deploy/fly-deploy-provider.ts)
- [src/deploy/shared-deploy-provider.ts](src/deploy/shared-deploy-provider.ts)
- [test/deploy-app-shell.test.ts](test/deploy-app-shell.test.ts)
- [test/deploy-path-serving.test.ts](test/deploy-path-serving.test.ts)
- [test/deploy-store.test.ts](test/deploy-store.test.ts)
- [test/deploy-warming-page.test.ts](test/deploy-warming-page.test.ts)
- [test/docker-deploy-provider.test.ts](test/docker-deploy-provider.test.ts)
- [test/fly-deploy-provider.test.ts](test/fly-deploy-provider.test.ts)
- [test/publish-primitive.test.ts](test/publish-primitive.test.ts)

</details>



## Purpose & Scope
This page details the **Deploy Service** and its infrastructure providers within QM. It covers the complete deployment lifecycle (creation, updates, rollbacks, and reaping), concrete provider implementations (`DockerDeployProvider` and `AwsDeployProvider`), shared provider utilities (`waitAppReady`, `writeTree`), filesystem manipulation contracts (`deploy-fs`), the browser app shell, path serving security semantics, and warming pages.

---

## 1. Deploy Service Lifecycle & Store

The deploy service lifecycle is orchestrated by `createDeployService` defined in `src/deploy/deploy-service.ts`. It coordinates state mutations in the underlying store and applies infrastructure changes through the `DeployProvider` abstraction.

| Phase | Description | Key Code Symbols |
| :--- | :--- | :--- |
| **Create** | Registers a new deployment record, commits initial snapshot files, and provisions the container or microvm. | `DeployService.deploy()` [src/deploy/deploy-service.ts:66]() |
| **Update / Redeploy** | Commits a new immutable version with updated files, entrypoint, or environment variables and switches traffic. | `DeployService.redeploy()` [src/deploy/deploy-service.ts:67-70]() |
| **Rollback** | Points the active version pointer to a previously committed snapshot version. | `DeployService.rollbackDeployment()` [src/deploy/deploy-service.ts:73]() |
| **Reap** | Automatically garbage collects and destroys deployments idle beyond the TTL threshold. | `DeployService.reapIdleDeployments()` [src/deploy/deploy-service.ts:86]() |

**Figure 1: Deploy Service Lifecycle Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Req["Agent Publish Request"] --> Serv["DeployService Lifecycle"]
    end

    subgraph "Code Entity Space"
        Serv -- "store.create()" --> Store["DeployStore"]
        Serv -- "apply()" --> Prov["DeployProvider"]
        
        subgraph "Lifecycle Handlers"
            C["DeployService.deploy()"]
            U["DeployService.redeploy()"]
            R["DeployService.rollbackDeployment()"]
            P["DeployService.reapIdleDeployments()"]
        end
        
        Serv -.-> C
        Serv -.-> U
        Serv -.-> R
        Serv -.-> P
    end

    Serv["src/deploy/deploy-service.ts"]
    Store["src/deploy/deploy-store.ts"]
    Prov["src/deploy/deploy-provider.ts"]
```
**Sources:** [src/deploy/deploy-service.ts:64-101](), [src/deploy/deploy-store.ts:1-20]()

---

## 2. Infrastructure Providers

QM abstracts deployment environments behind the `DeployProvider` interface. Concrete implementations handle local development and production cloud execution.

### Docker Deploy Provider
The `DockerDeployProvider` (`src/deploy/docker-deploy-provider.ts`) manages containerized applications on a local Docker daemon. 
* **Port Allocation**: Dynamically allocates local host ports starting from a configurable base port (`basePort`, default `9200`) [src/deploy/docker-deploy-provider.ts:38-47]().
* **Isolated Networks**: Creates dedicated Docker networks (`agent-deploy-${id}-net`) per deployment to isolate app traffic and migrates legacy deployments off the shared `agent-deploynet` network [src/deploy/docker-deploy-provider.ts:58-101]().
* **Daemon Probing**: Provides `dockerDaemonFailure()` to verify Docker connectivity prior to execution [src/deploy/docker-deploy-provider.ts:22-33]().

### AWS Deploy Provider
The `AwsDeployProvider` (`src/deploy/aws-deploy-provider.ts`) handles execution on AWS serverless microVM infrastructure.
* **MicroVM API**: Interacts with the AWS microvm control plane via `createMicrovmApi()` [src/deploy/aws-deploy-provider.ts:93-99]().
* **State & Sync**: Integrates with Amazon S3 and Litestream for SQLite data persistence and automated snapshots across microVM lifecycles [src/deploy/aws-deploy-provider.ts:130-142]().

**Sources:** [src/deploy/docker-deploy-provider.ts:22-165](), [src/deploy/aws-deploy-provider.ts:91-153]()

---

## 3. Shared Provider Logic & deploy-fs

Common execution routines and filesystem helpers are shared across providers to ensure consistency during bundle extraction and health checking.

* **Read Tree & Normalization**: `readTree` and `normalizeRelPath` from `src/deploy/deploy-fs.ts` strip dangerous path traversal elements, omit Git metadata files (`.git`, `git~*`), and parse deployment trees [src/deploy/deploy-fs.ts:8-58]().
* **Write Tree**: `writeTree` from `src/deploy/shared-deploy-provider.ts` writes extracted files to absolute container paths [src/deploy/shared-deploy-provider.ts:38-46]().
* **App Readiness Probing**: `waitAppReady` polls the container HTTP port with a configurable timeout window, ensuring entrypoints correctly bind and respond before marking a deployment live [src/deploy/shared-deploy-provider.ts:15-36]().

**Sources:** [src/deploy/deploy-fs.ts:1-59](), [src/deploy/shared-deploy-provider.ts:1-46]()

---

## 4. App Shell, Path Serving & Warming Pages

Incoming HTTP traffic targeting deployed applications is processed by the Fastify routing layer (`src/api/routes/deployments.ts`), which handles proxying, path isolation, and warming pages.

**Figure 2: Request Proxying & Path Serving Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Browser["Browser Request (/d/app/...)"] --> Proxy["proxyDeployment()"]
    end

    subgraph "Code Entity Space"
        Proxy -- "verify" --> Auth["verifyOrReject()"]
        Proxy -- "reach" --> Reach["app.reachDeployment()"]
        Reach --> Shell["appShellHtml()"]
        Reach --> Warm["Warming Page Handler"]
        
        subgraph "Routing Modules"
            P["src/api/routes/deployments.ts"]
            S["src/deploy/app-shell.ts"]
            W["test/deploy-warming-page.test.ts"]
        end
        
        Proxy -.-> P
        Shell -.-> S
        Warm -.-> W
    end

    P["src/api/routes/deployments.ts"]
    S["src/deploy/app-shell.ts"]
```
**Sources:** [src/api/routes/deployments.ts:43-96](), [test/deploy-warming-page.test.ts:12-40]()

### Path Serving & Sandboxing
Requests arriving via `/d/{id}/{subPath}` are proxied with strict Content Security Policy (CSP) headers starting with `sandbox ` that explicitly omit `allow-same-origin` [test/deploy-path-serving.test.ts:83-94](). This prevents untrusted web apps from accessing portal cookies or local storage. Additionally, headers like `clear-site-data` are stripped to prevent malicious applications from logging out portal viewers [test/deploy-path-serving.test.ts:107-116]().

### App Shell Injection
When accessed with proper owner credentials via host-only cookies (`dpl_owner`), top-level document loads receive the management app shell (`__qmAppShell`), rendering the inner app inside a same-origin or sandboxed iframe alongside QM management controls [test/deploy-app-shell.test.ts:112-137]().

### Warming Pages
When a deployment endpoint hangs, is spinning up from scale-to-zero, or refuses connections during a browser document navigation, the proxy catches the timeout or connection error and returns a `503` warming page featuring a `retry-after` header and automated reload script rather than raw upstream JSON gateway errors [test/deploy-warming-page.test.ts:12-58]().

**Sources:** [src/api/routes/deployments.ts:43-143](), [test/deploy-app-shell.test.ts:112-167](), [test/deploy-path-serving.test.ts:83-174](), [test/deploy-warming-page.test.ts:12-90]()

---

# Page: Deployment Layer & Surface Cache

# Deployment Layer & Surface Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/sandbox-layer.ts](cli/src/sandbox-layer.ts)
- [cli/test/tool-descriptor.test.ts](cli/test/tool-descriptor.test.ts)
- [plugins/web-ui/test/group-dm-label.test.ts](plugins/web-ui/test/group-dm-label.test.ts)
- [src/api/app-ambient.ts](src/api/app-ambient.ts)
- [src/deployment/deployment-layer.ts](src/deployment/deployment-layer.ts)
- [test/deployment-layer-load.test.ts](test/deployment-layer-load.test.ts)
- [test/postgres-surface-cache.test.ts](test/postgres-surface-cache.test.ts)
- [test/slack-mrkdwn.test.ts](test/slack-mrkdwn.test.ts)
- [test/surface-cache-ambient.test.ts](test/surface-cache-ambient.test.ts)
- [test/surface-cache-ingest-mapper.test.ts](test/surface-cache-ingest-mapper.test.ts)
- [test/surface-cache.test.ts](test/surface-cache.test.ts)
- [test/wake-envelope.test.ts](test/wake-envelope.test.ts)

</details>



## Purpose & Scope

The Deployment Layer and Surface Cache subsystems manage organization-level tool and skill configurations (`deploy/layers/<org>/`), persistent Slack/surface message mirroring, channel policies, and ambient decision-making metadata. While the core runtime remains byte-identical across installations, the **Deployment Layer** lets private forks inject organization-specific tools, auth descriptors, and command approval rules. The **Surface Cache** provides a high-performance memory- or Postgres-backed mirror of conversation threads, channels, and metadata, powering rapid context retrieval and ambient worker dispatch.

Sources: `src/deployment/deployment-layer.ts:1-170](), `test/deployment-layer-load.test.ts:1-110]()

---

## Deployment Layer Store & Tool Descriptors

The Deployment Layer loads organization configuration and tool definitions from `deploy/layers/<org>/`. Tools are declared via `tool.json` files within tool directories, specifying execution binaries, installation file layouts, egress restrictions, authentication requirements, and command approval rules.

### Tool Descriptor Parsing & Validation

Tool descriptors are parsed via `parseToolDescriptor` in `src/deployment/deployment-layer.ts` (and mirrored in CLI tooling `cli/src/sandbox-layer.ts`). Each descriptor requires a unique, shell-inert `id` and validates installation targets, credential paths, and ReDoS-safe command patterns.

*   **Required Fields**: `id` (must match lowercase alphanumerics and hyphens for shell interpolation) [src/deployment/deployment-layer.ts:136-143]().
*   **Install Files**: Validates `install.files` entries to ensure sources reside beside `tool.json` and targets are restricted to `/usr/local/bin/` or `/usr/local/lib/` [src/deployment/deployment-layer.ts:59-91]().
*   **Credential Paths**: Enforces that `auth.credentialPaths` are `$HOME`-relative dotfiles/dot-directories without traversal segments or overlaps with built-in credentials [src/deployment/deployment-layer.ts:97-123]().

### Layer Loading & Command Rules

The function `loadDeploymentLayer` reads the layer directory, validates all tool descriptors, and aggregates command rules, hints, and advertised tools [test/deployment-layer-load.test.ts:39-58]().

```mermaid
graph TD
    subgraph "Filesystem Layer"
        A["deploy/layers/<org>/tools/<tool-id>/tool.json"] -->|Read & Parse| B["parseToolDescriptor()"]
    end

    subgraph "Deployment Runtime"
        B --> C["loadDeploymentLayer()"]
        C --> D["DeploymentLayer Structure"]
        D --> E["tools"]
        D --> F["connectors"]
        D --> G["commandRules"]
        D --> H["credentialPaths"]
    end

    subgraph "Policy Enforcement"
        G --> I["evaluateCommandWithLayer()"]
    end
```
Sources: `src/deployment/deployment-layer.ts:125-170](), `test/deployment-layer-load.test.ts:39-58]()

---

## Surface Cache & Ingest Mirroring

The Surface Cache maintains a local mirror of external messaging surfaces (such as Slack channels, DMs, and groups) to avoid API rate limits and enable fast agent context retrieval. It is implemented via abstract interfaces with both memory-backed (`createMemorySurfaceCache`) and Postgres-backed (`createPostgresSurfaceCache`) engines.

### Message Ingestion & Idempotency

Messages are ingested via `cache.ingest(...)`, which ensures idempotency per `(container, ts)` and implements last-writer-wins semantics based on change timestamps (`editedAt`) or deletion tombstones [test/surface-cache.test.ts:12-47](), [test/postgres-surface-cache.test.ts:20-36]().

*   **Idempotency**: Re-deliveries of identical messages update records without duplication [test/surface-cache.test.ts:12-19]().
*   **Monotonic Deletion**: Deletion tombstones permanently mask messages, preventing stale edits or re-deliveries from resurrecting them [test/surface-cache.test.ts:32-47]().
*   **Live Fallback**: On cache misses, `readMessages` can fall back to a live fetch handler if configured [test/surface-cache.test.ts:49-64]().

```mermaid
classDiagram
    class SurfaceCache {
        +ingest(messages[]): Promise<void>
        +readMessages(container, opts): Promise<CachedMessage[]>
        +markHandled(container, ts): Promise<void>
        +search(query): Promise<CachedMessage[]>
        +activeThreads(opts): Promise<ActiveThread[]>
        +members(container): Promise<string[]>
    }

    class MemorySurfaceCache {
        -Map messages
        -Map state
    }

    class PostgresSurfaceCache {
        -Pool pool
        +query()
    }

    SurfaceCache <|-- MemorySurfaceCache
    SurfaceCache <|-- PostgresSurfaceCache
```
Sources: `test/surface-cache.test.ts:3-64](), `test/postgres-surface-cache.test.ts:20-105]()

---

## Ambient Judgment Store & Channel Policy

The Ambient Judgment Store and Channel Policy subsystems work together to determine whether and when a background agent should proactively engage in unaddressed chat rooms or channels.

### Channel Policy & Bot Modes

Channel policies define standing orders (`orders`), ambient engagement flags (`ambientEnabled`), and bot handling rules (`bots`) [test/surface-cache-ambient.test.ts:41-119](). Bot policies support modes such as `ignore`, `rollup`, `action`, and `user`.

### Ambient Decision Flow

When new surface events are ingested, `createAmbientHelpers` evaluates whether the container warrants an ambient worker spawn [src/api/app-ambient.ts:23-52](). 

```mermaid
graph TD
    subgraph "Event Ingestion"
        A["Surface Events Ingested"] --> B["surfaceCache.ingest()"]
    end

    subgraph "Ambient Evaluation [src/api/app-ambient.ts]"
        B --> C["judgeAmbientContainer()"]
        C --> D["channelPolicy.get()"]
        D --> E{"Ambient Enabled & Standing Orders?"}
        E -->|No| F["Record 'ignore' Judgment"]
        E -->|Yes| G["Render Prompt with ambient-judge.ts"]
        G --> H["Spawn Ambient Worker Turn"]
    end
```
Sources: `test/surface-cache-ambient.test.ts:36-122](), `src/api/app-ambient.ts:23-151]()

---

## Ack-Emoji Picks & Delivery Integration

Agents and channels coordinate status visualization through acknowledgement emojis (ack-emoji picks) stored alongside channel metadata and event delivery queues.

*   **Deliveries**: Outbound messages are queued and polled via helper fixtures like `pollDeliveries` [test/surface-cache-ambient.test.ts:23-34]().
*   **Wake Envelopes**: Context passed to ambient or addressed workers is structured via `buildWakeEnvelope`, separating standing orders, recent messages, and instructions into secure XML envelopes [test/wake-envelope.test.ts:7-51]().

Sources: `test/surface-cache-ambient.test.ts:23-59](), `test/wake-envelope.test.ts:7-68]()

---

# Page: QM CLI & Deployment Workflow

# QM CLI & Deployment Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-cli.yml](.github/workflows/publish-cli.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [cli/README.md](cli/README.md)
- [test/release-workflows.test.ts](test/release-workflows.test.ts)

</details>



The QM CLI (`@yc-software/qm`) is the control-plane tool responsible for managing the lifecycle of a QM deployment [cli/README.md:1-31](). It enforces a strict **deployment directory contract**, ensuring that infrastructure, configuration, and agent capabilities (skills and tools) are versioned together and portable across different cloud providers [cli/README.md:3-6]().

The CLI bridges the **Natural Language Space** (where an agent or operator requests a deployment update) and the **Code Entity Space** (where Terraform modules are rendered, container images are pinned, and secrets are provisioned) [cli/README.md:8-19]().

Sources: [cli/README.md:1-34]()

## The Deployment Directory Contract

A QM deployment is defined by a specific directory structure. This directory is typically a standalone Git repository that pins the CLI version and contains all necessary configuration to reproduce the environment [cli/README.md:3-6]().

### Directory Schema
A standard deployment directory includes:
- `qm.config.jsonc`: The normative, non-secret configuration file [cli/README.md:38-38]().
- `package.json`: Pins the `@yc-software/qm` package version to ensure deterministic execution [cli/README.md:57-59]().
- `infra/`: Contains provider-specific infrastructure code (e.g., Terraform for AWS) [cli/README.md:53-53]().
- `sandbox/`: Definitions for agent tools and skills [cli/README.md:47-51]().
- `deployment.md`: An agent-consumable runbook for managing the deployment [cli/README.md:41-41]().

### Workflow Overview
The typical operator workflow involves initializing the directory, configuring secrets, and then using `up` to synchronize the state to the cloud [cli/README.md:8-19]().

```mermaid
graph TD
    subgraph "Local Environment"
        A["qm init"] --> B["qm setup / .env"]
        B --> C["qm check"]
        C --> D["qm plan"]
    end

    subgraph "Cloud Provider (AWS/Fly/Docker)"
        D --> E["qm up"]
        E --> F["Running Services (Core, UI, etc.)"]
        F --> G["qm status / logs"]
    end

    subgraph "Agent Interaction"
        H["Agent Skill: deploy-qm"] -- "triggers" --> D
    end
    
    Sources: [cli/README.md:8-19]()
```

Sources: [cli/README.md:35-83]()

## CLI Architecture & Command Registry

The CLI is a zero-dependency Node.js application that shells out to external tools such as Docker, Flyctl, the AWS CLI, and Git [cli/README.md:120-123](). 

### Core Commands
The CLI exposes a robust command registry ranging from local validation (`check`, `doctor`) to cloud orchestration (`up`, `down`, `rollback`) [cli/README.md:89-110]().

| Command | Purpose |
| :--- | :--- |
| `init` | Scaffolds a new deployment directory for a specific target [cli/README.md:92-92]() |
| `check` | Validates `qm.config.jsonc`, tools, and skills without network access [cli/README.md:63-63]() |
| `infra` | Manages provider-specific infrastructure rendering and builds [cli/README.md:95-95]() |
| `up` | Builds images and applies the deployment configuration to the target cloud provider [cli/README.md:64-64]() |
| `sandbox` | Validates and builds the agent execution environment [cli/README.md:108-108]() |

### Contract Export
The CLI provides a programmatic export via `@yc-software/qm/contract` [cli/README.md:136-140](). This allows other tools or CI suites to parse `qm.config.jsonc` and validate conformance against the schema version [cli/README.md:136-144]().

Sources: [cli/README.md:89-123](), [.github/workflows/publish-cli.yml:1-30]()

## From Natural Language to Deployment Code

The deployment workflow bridges high-level organizational requirements with concrete code entities and cloud infrastructure resources [cli/README.md:3-6]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        User["'Deploy QM to AWS for ACME org'"]
        Skill["Skill: deploy-qm"]
    end

    subgraph "Code Entity Space"
        Config["qm.config.jsonc"]
        Manifest["cli/manifest.json"]
        Provider["backends/registry.ts"]
        TF["infra/terraform.tfvars"]
    end

    User --> Skill
    Skill -- "executes" --> Config
    Config -- "referenced by" --> Provider
    Provider -- "pins digests from" --> Manifest
    Provider -- "renders" --> TF
    
    Sources: [cli/README.md:3-6](), [cli/manifest.json:1-10]()
```

Sources: [cli/README.md:1-34](), [cli/manifest.json:1-10]()

## Child Pages

For detailed technical specifications, refer to the following child pages:

- [CLI Commands & Contract](#11.1) — Covers the full command reference (from `init` to `rollback`), the `qm.config.jsonc` schema, and how contract versioning ensures compatibility between the CLI and the deployment directory [cli/README.md:35-144]().
- [Cloud Backends: Docker, Fly.io, AWS & Porter](#11.2) — Details the provider-specific logic, including Fly.io machine management, AWS ECS Fargate task definitions, RDS snapshotting logic during `up` [cli/README.md:66-79](), and the backend registry.
- [Deployment Skill & Reference Guides](#11.3) — Explains how the agent uses the `deploy-qm` skill to manage its own infrastructure, along with reference guides for configuring SMTP/Resend for email and Slack connector settings [cli/README.md:41-46]().

---
**Sources:**
- [cli/README.md:1-146]()
- [.github/workflows/publish-cli.yml:1-30]()
- [cli/manifest.json:1-10]()

---

# Page: CLI Commands & Contract

# CLI Commands & Contract

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-cli.yml](.github/workflows/publish-cli.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [cli/README.md](cli/README.md)
- [cli/src/backends/doctor.ts](cli/src/backends/doctor.ts)
- [cli/src/commands/check.ts](cli/src/commands/check.ts)
- [cli/src/config.ts](cli/src/config.ts)
- [cli/src/providers.ts](cli/src/providers.ts)
- [cli/src/secrets.ts](cli/src/secrets.ts)
- [cli/src/services.ts](cli/src/services.ts)
- [cli/test/config.test.ts](cli/test/config.test.ts)
- [cli/test/secrets.test.ts](cli/test/secrets.test.ts)
- [plugins/portal/src/oidc.ts](plugins/portal/src/oidc.ts)
- [plugins/portal/test/oidc.test.ts](plugins/portal/test/oidc.test.ts)
- [src/config.ts](src/config.ts)
- [src/deployment/secret-schema.ts](src/deployment/secret-schema.ts)
- [test/config.test.ts](test/config.test.ts)
- [test/release-workflows.test.ts](test/release-workflows.test.ts)
- [test/secret-schema-drift.test.ts](test/secret-schema-drift.test.ts)

</details>



This page documents the technical implementation of the QM CLI (`@yc-software/qm`), the schema and versioning for deployment directories (`qm.config.jsonc`), secret resolution and preflight/doctor validation logic, and the programmatic contract export (`@yc-software/qm/contract`).

---

## 1. CLI Architecture & Command Execution Flow

The QM CLI serves as the control-plane interface for operators and agents. The entry point [cli/src/cli.ts:43-69]() parses arguments and routes commands to corresponding modules under `cli/src/commands/`. Configuration parsing is handled by [cli/src/config.ts:184-201]() and secret evaluation by [cli/src/secrets.ts:29-37]().

The following diagram bridges user-facing command intents to concrete code entities in the codebase:

```mermaid
graph TD
    UserCmd["UserCommandIntent"] --> Main["cli.ts:main()"]
    Main --> Router{CommandRouter}
    
    Router -- "qm init" --> InitCmd["init.ts:initCommand()"]
    Router -- "qm check" --> CheckCmd["check.ts:runChecks()"]
    Router -- "qm up/plan" --> BackendReg["backends/registry.ts:resolveTarget()"]
    Router -- "qm doctor" --> DoctorCmd["backends/doctor.ts:runDoctor()"]
    Router -- "qm secrets push" --> SecretsCmd["secrets.ts:computedSecrets()"]

    CheckCmd --> CfgLoad["cli/src/config.ts:loadConfigAt()"]
    CheckCmd --> SecVal["src/deployment/secret-schema.ts:validateCoreSecretEnv()"]
    
    subD["Target Providers"]
    BackendReg --> Docker["backends/docker.ts"]
    BackendReg --> Fly["backends/fly.ts"]
    BackendReg --> Aws["backends/aws.ts"]
```
*Figure 1: Natural Language to Code Entity Mapping for CLI Execution Flow.*

**Sources:** [cli/src/cli.ts:43-69](), [cli/src/config.ts:184-201](), [cli/src/secrets.ts:29-37](), [src/deployment/secret-schema.ts:78-86]()

---

## 2. Deployment Directory Schema & Contract Versioning

A valid deployment directory requires a `qm.config.jsonc` file conforming to `CONTRACT_VERSION = 1` [cli/src/config.ts:27](). The loader function `loadConfigAt` enforces strict validation on top-level fields and unknown keys [cli/test/config.test.ts:45-73]().

### Top-Level Schema Properties

| Field | Type | Description |
| :--- | :--- | :--- |
| `contract` | `number` | Must match `CONTRACT_VERSION` (`1`) [cli/src/config.ts:27](). |
| `orgId` | `string` | Lowercase DNS label identifier for the organization [cli/src/config.ts:29-30](). |
| `publicUrl` | `string` | Valid HTTP/HTTPS origin URL reachable by clients [cli/test/config.test.ts:95-98](). |
| `target` | `Target` | Hosting substrate: `docker`, `fly`, or `aws` [cli/src/config.ts:18-22](). |
| `services` | `DeclaredServiceName[]` | List of services to run; must include `core` [cli/test/config.test.ts:45-58](). |
| `plugins` | `PluginEntry[]` | Optional array of plugins with image overrides and secret bindings [cli/src/config.ts:40-46](). |
| `env` | `Record<string, Record<string, string>>` | Plain environment variables per service [cli/src/config.ts:152](). |
| `secretEnv` | `Record<string, Record<string, string>>` | Secret environment variable references [cli/src/config.ts:153](). |

**Sources:** [cli/src/config.ts:25-166](), [cli/test/config.test.ts:45-73]()

---

## 3. Config, Secrets, Preflight & Doctor Logic

Runtime and deployment validation rely on secret schemas and preflight checks to guarantee that required environment variables, keys, and cloud backends are correctly configured.

### Secret Resolution & Enforcement
The core runtime secret rules are defined in `CORE_SECRET_SPECS` [src/deployment/secret-schema.ts:29-52]() and synchronized with the CLI's `FIRST_PARTY_SECRET_SPECS` [cli/src/secrets.ts:43-175](). The function `validateCoreSecretEnv` inspects a `NodeJS.ProcessEnv` object against active gating conditions (such as `NODE_ENV === "production"` or `SESSION_STORE === "postgres"`) and detects missing or placeholder values [src/deployment/secret-schema.ts:78-98]().

```mermaid
graph TD
    Env["NodeJS.ProcessEnv"] --> Validate["validateCoreSecretEnv()"]
    Validate --> CheckGates{Evaluate RuntimeSecretSpec Gates}
    CheckGates -- "production" --> ProdGate["Check NODE_ENV == production"]
    CheckGates -- "postgres" --> PgGate["Check SESSION_STORE == postgres"]
    CheckGates -- "model-anthropic" --> ModelGate["Check MODEL_PROVIDER == anthropic"]
    
    ProdGate --> IsInvalid{isInvalidSecret()}
    PgGate --> IsInvalid
    ModelGate --> IsInvalid
    
    IsInvalid -- "Missing/Placeholder/Weak" --> ReturnError["Return Missing Secret Names"]
    IsInvalid -- "Valid" --> ReturnEmpty["Return Empty Array []"]
```
*Figure 2: Secret Validation Data Flow.*

**Sources:** [src/deployment/secret-schema.ts:29-98](), [cli/src/secrets.ts:43-175]()

---

## 4. Command Reference & Lifecycle

The CLI provides lifecycle and management commands invoked via `qm <command>`:

- **`init [dir]`**: Scaffolds a new deployment directory including `qm.config.jsonc`, `.env`, and `deployment.md` [cli/README.md:92]().
- **`setup`**: Interactive onboarding wizard for configuring API keys, Slack connectors, and email auth.
- **`check [--json] [--live]`**: Validates config, computed secrets, tools, skills, and plugins without network access (`--live` hits endpoints) [cli/README.md:62, 93]().
- **`doctor`**: Runs read-only external prerequisite checks (Docker, Flyctl, AWS CLI, Git).
- **`plan` / `up [--yes]`**: Renders infrastructure templates and applies deployments. On AWS, `up` validates RDS point-in-time recovery lag prior to execution [cli/README.md:72-74]().
- **`down [--purge]`**: Tears down deployment workloads and optional volumes.
- **`rollback [--to revision]`**: Restores code and configuration revisions [cli/README.md:107]().
- **`sandbox build`**: Builds local validation images for the agent sandbox [cli/README.md:82]().

**Sources:** [cli/README.md:89-109](), [cli/src/backends/doctor.ts:1-30]()

---

## 5. The Deployment Layer Protocol

The deployment layer synchronizes tools and skills from the CLI workspace into the Core runtime via signed JSON bundles.

```mermaid
sequenceDiagram
    participant CLI as "CLI (deployment-layer.ts)"
    participant Core as "Core API (/v1/deployment-layer)"
    
    CLI->>CLI: "deploymentLayerBundle()"
    Note over CLI: Scans sandbox/tools & sandbox/skills
    CLI->>CLI: "signingHeaders(secret, method, path, body)"
    CLI->>Core: "PUT /v1/deployment-layer" (Signed JSON Bundle)
    Core->>Core: Verify Signature
    Core->>Core: Update Durable Store
    Core-->>CLI: 200 OK (DeploymentLayerSyncResult)
```
*Figure 3: Deployment Layer Sync Protocol Sequence.*

**Sources:** [cli/src/deployment-layer.ts:76-143](), [cli/src/commands/conformance.ts:35-48]()

---

## 6. Programmatic Contract Export (`@yc-software/qm/contract`)

External tools, CI pipelines, and agents import the programmatic contract export from `@yc-software/qm/contract` to interact with configuration schemas and sandbox validators without initializing heavy runtime plugins.

The mapping between external consumers and internal package functions is illustrated below:

```mermaid
graph TD
    Consumer["External Tool / CI Pipeline"] --> ContractExp["@yc-software/qm/contract"]
    
    ContractExp --> Loader["loadConfigAt() <br/> cli/src/config.ts"]
    ContractExp --> Validator["validateSandboxLayer() <br/> cli/src/deployment-layer.ts"]
    ContractExp --> EnvGen["sandboxCoreEnv() <br/> cli/src/config.ts"]
    ContractExp --> TypeExports["QmConfig, ToolDescriptor, SandboxValidation"]

    Loader --> ReturnConfig["Returns QmConfig & Path"]
    Validator --> ReturnVal["Returns Validation Errors/Warnings"]
    EnvGen --> ReturnEnv["Returns Container Environment Map"]
```
*Figure 4: Natural Language to Code Entity Mapping for Programmatic Contract Export.*

**Sources:** [cli/src/contract.ts:1-23](), [cli/src/config.ts:184-213](), [cli/src/deployment-layer.ts:76-93]()

---

# Page: Cloud Backends: Docker, Fly.io, AWS & Porter

# Cloud Backends: Docker, Fly.io, AWS & Porter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-package.yml](.github/workflows/release-package.yml)
- [aws/microvm-agent/Dockerfile](aws/microvm-agent/Dockerfile)
- [cli/package-lock.json](cli/package-lock.json)
- [cli/package.json](cli/package.json)
- [cli/src/backends/aws.ts](cli/src/backends/aws.ts)
- [cli/src/backends/docker.ts](cli/src/backends/docker.ts)
- [cli/src/backends/fly.ts](cli/src/backends/fly.ts)
- [cli/src/backends/registry.ts](cli/src/backends/registry.ts)
- [cli/src/backends/types.ts](cli/src/backends/types.ts)
- [cli/src/cli.ts](cli/src/cli.ts)
- [cli/src/util.ts](cli/src/util.ts)
- [cli/templates/aws/main.tf](cli/templates/aws/main.tf)
- [cli/templates/aws/microvm-agent/Dockerfile](cli/templates/aws/microvm-agent/Dockerfile)
- [cli/test/auth-broker.test.ts](cli/test/auth-broker.test.ts)
- [cli/test/aws.test.ts](cli/test/aws.test.ts)
- [cli/test/e2e/docker-lifecycle.e2e.test.ts](cli/test/e2e/docker-lifecycle.e2e.test.ts)
- [cli/test/fly-sandbox.test.ts](cli/test/fly-sandbox.test.ts)
- [cli/test/microvm-dockerfile.test.ts](cli/test/microvm-dockerfile.test.ts)
- [cli/test/providers.test.ts](cli/test/providers.test.ts)
- [cli/test/terraform.test.ts](cli/test/terraform.test.ts)
- [cli/test/util.test.ts](cli/test/util.test.ts)
- [deploy/helm/Chart.yaml](deploy/helm/Chart.yaml)
- [deploy/helm/templates/deployment.yaml](deploy/helm/templates/deployment.yaml)
- [deploy/helm/templates/secret.yaml](deploy/helm/templates/secret.yaml)
- [deploy/helm/values.yaml](deploy/helm/values.yaml)
- [eslint.config.mjs](eslint.config.mjs)
- [scripts/deploy-helm.sh](scripts/deploy-helm.sh)
- [src/sandbox/porter-client.ts](src/sandbox/porter-client.ts)
- [test/arga-provisioning.test.ts](test/arga-provisioning.test.ts)
- [test/live-slack/arga.ts](test/live-slack/arga.ts)

</details>



The QM CLI supports multiple hosting targets through a unified `Backend` interface and the `HostingProvider` registry, allowing the same application codebase to deploy locally via Docker, or to cloud environments like Fly.io, AWS (using Terraform, ECS Fargate, RDS, and Lambda MicroVMs), and Porter (Kubernetes). Each backend manages infrastructure provisioning, secret transport, image orchestration, and log tailing.

---

## Backend Registry & Provider Interface

The `HostingProvider` interface [cli/src/backends/registry.ts:49-63]() defines the operational capabilities, deployment layer transport, default environment variables, and config validation rules for each target. The concrete backends implement the `Backend` interface [cli/src/backends/types.ts:20-30](), exposing methods like `up`, `down`, `logs`, `status`, `rollback`, `doctor`, and `secretsPush`.

### Data Flow: CLI to Backend Dispatch

```mermaid
graph TD
    subgraph "CLI Invocation Space"
        CLI_UP["qm up"]
        CLI_LOGS["qm logs"]
        CLI_DOC["qm doctor"]
    end

    subgraph "Code Entity Space (cli/src/backends/)"
        REG["registry.ts: hostingProvider()"]
        B_DOCKER["docker.ts: dockerUp()"]
        B_FLY["fly.ts: flyUp()"]
        B_AWS["aws.ts: awsUp()"]
        B_REG["registry.ts: DeploymentLayerTransport"]
    end

    CLI_UP --> REG
    REG -- "target: 'docker'" --> B_DOCKER
    REG -- "target: 'fly'" --> B_FLY
    REG -- "target: 'aws'" --> B_AWS
    B_DOCKER --> B_REG
    B_FLY --> B_REG
    B_AWS --> B_REG

    subgraph "Execution Target Space"
        D_ENGINE["Docker Daemon"]
        F_API["Fly.io API / flyctl"]
        AWS_API["AWS ECS Fargate / RDS"]
    end

    B_DOCKER --> D_ENGINE
    B_FLY --> F_API
    B_AWS --> AWS_API
```
**Sources:** [cli/src/backends/registry.ts:38-64](), [cli/src/backends/types.ts:1-30]()

---

## Docker Backend

The local Docker backend uses Docker Compose or direct container spawning to manage the local stack. It reads environment variables directly from a local `.env` file without requiring external secret storage uploads.

### Key Functions & Implementation
- `dockerUp`: Orchestrates local image building (via `buildFrom` options) and container reconciliation [cli/src/backends/registry.ts:111-128]().
- `dockerDeploymentLayerTransport`: Communicates with the local core runtime over HTTP (`/v1/deployment-layer`) to sync tool and skill bundles [cli/src/backends/registry.ts:97]().
- **Secrets Management**: `secretsPush` is a no-op because Docker reads `.env` files directly during startup [cli/src/backends/registry.ts:140-142]().

**Sources:** [cli/src/backends/registry.ts:95-146]()

---

## Fly.io Backend

The Fly.io backend invokes `flyctl` to manage independent Fly applications for each service (`core`, `admin`, `auth`, `portal`, `web-ui`). It generates `.toml` configurations from templates in `cli/templates/fly/`.

### Key Functions
- `flyUp`: Orchestrates building, staging secrets, rendering app templates, and executing `fly deploy`.
- `flyDeploymentLayerTransport`: Executes signed requests directly on the core VM over `fly ssh console` using an HMAC signature generated with `CORE_SIGNING_SECRET` [cli/src/backends/fly.ts:66-102]().
- **Deployment ID & Secrets**: Utilizes a deployment identifier format (`qm-v2:<flyOrg>:<orgId>:<appPrefix>`) and stages secrets via `fly secrets set --stage` to prevent immediate container restarts until a full deploy occurs.

**Sources:** [cli/src/backends/fly.ts:1-102]()

---

## AWS Backend (Terraform, ECS Fargate, RDS, MicroVM Lambda)

The AWS backend relies on Terraform for durable persistent infrastructure (VPC, RDS PostgreSQL instance, ECS Cluster) and the AWS CLI for task definition lifecycle management and Lambda MicroVM images.

### AWS Infrastructure Architecture

```mermaid
graph LR
    subgraph "AWS Cloud VPC (aws_vpc.this)"
        ALB["Application Load Balancer (aws_lb.this)"]
        subgraph "ECS Fargate Cluster"
            CORE["Core Service Task"]
            PLUGINS["Plugin Services (Auth/Admin/Portal)"]
        end
        RDS["RDS PostgreSQL (aws_db_instance.this)"]
    end

    CF["CloudFront / Route53"] --> ALB
    ALB --> CORE
    ALB --> PLUGINS
    CORE --> RDS
    CORE -- "Sandbox Execution" --> LVM["Lambda MicroVMs (SquashFS)"]

    subgraph "Code Entity Space (cli/src/backends/)"
        AWS_TS["aws.ts: awsUp()"]
        TF_MAIN["terraform.tf: main.tf"]
        TF_VAR["terraform.tf: variables.tf"]
    end

    AWS_TS --> TF_MAIN
```
**Sources:** [cli/src/backends/aws.ts:1-138](), [cli/templates/aws/main.tf:1-190]()

### Key Components & Data Flow
1. **Terraform Scaffolding**: Renders `terraform.tfvars` from `QmConfig`, provisioning network topologies, security groups, and an `aws_db_instance` [cli/src/terraform.ts:10-26]().
2. **ECS Fargate**: Manages long-lived task definitions dynamically registered by the CLI during `awsUp`. Secrets are retrieved securely from AWS Secrets Manager [cli/src/backends/aws.ts:71-81]().
3. **Lambda MicroVM Sandbox**: Serves as an isolated sandbox backend where execution environments are bundled as SquashFS images inside Lambda microvm runtimes [cli/src/backends/aws.ts:171-202]().
4. **AWS Deployment Layer Transport**: Communicates with the core Fargate task through an HTTPS request routed through the Application Load Balancer (`awsPublicFrontDoor`), signing requests or falling back to AWS Secrets Manager for `CORE_SIGNING_SECRET` [cli/src/backends/aws.ts:71-122]().

**Sources:** [cli/src/backends/aws.ts:1-138](), [cli/templates/aws/main.tf:1-190](), [cli/src/terraform.ts:10-26]()

---

## Porter Backend & Kubernetes Integration

The Porter backend integrates QM with Kubernetes clusters managed via Porter (`porter-sandbox`, `porter-client`, and `porter-deploy-provider`). 

### Kubernetes & Helm Stack
- **Helm Chart (`deploy/helm/`)**: The standard Helm chart configures all services (`core`, `auth`, `web-ui`, `admin`, `portal`, `egress-proxy`), defining resource requests, security contexts (such as `NET_ADMIN` capabilities for the egress proxy), and secret environment mapping [deploy/helm/values.yaml:1-153]().
- **Porter Apps & Sandboxes**: `PORTER_DEPLOY_API_TOKEN`, `PORTER_DEPLOY_PROJECT_ID`, and `PORTER_DEPLOY_CLUSTER_ID` configure how sandbox pods and web app runners are provisioned dynamically [deploy/helm/values.yaml:28-37]().

**Sources:** [deploy/helm/values.yaml:1-153](), [src/sandbox/porter-client.ts:1-50]()

---

## Provider Scaffolds & Helm Deployment Stacks

The `ProviderScaffold` interface initializes new deployment directories by creating `qm.config.jsonc` and generating provider-specific configuration skeletons.

| Provider | Config Scaffolding | Secret Handling | Primary Compute |
| :--- | :--- | :--- | :--- |
| **Docker** | Local `.env` template [cli/src/provider-scaffold.ts:35-46]() | Direct file read | Local Docker Daemon |
| **Fly.io** | `fly.toml` files per service | `fly secrets set` | Fly Nomad / VMs |
| **AWS** | Terraform files (`main.tf`, `variables.tf`) | AWS Secrets Manager | ECS Fargate & Lambda |
| **Porter / K8s** | Helm values (`values.yaml`) & manifests | Kubernetes Secrets | Kubernetes Pods / Porter |

**Sources:** [cli/src/provider-scaffold.ts:1-153](), [deploy/helm/values.yaml:1-153]()

---

# Page: Deployment Skill & Reference Guides

# Deployment Skill & Reference Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.codex/skills/deploy-qm/references/porter.md](.codex/skills/deploy-qm/references/porter.md)
- [cli/src/commands/init.ts](cli/src/commands/init.ts)
- [cli/src/preflight.ts](cli/src/preflight.ts)
- [cli/src/provider-scaffold.ts](cli/src/provider-scaffold.ts)
- [cli/templates/deployment/deployment.md](cli/templates/deployment/deployment.md)
- [cli/templates/deployment/references/email.md](cli/templates/deployment/references/email.md)
- [cli/templates/deployment/references/porter.md](cli/templates/deployment/references/porter.md)
- [cli/test/init.test.ts](cli/test/init.test.ts)
- [cli/test/package.test.ts](cli/test/package.test.ts)
- [cli/test/preflight.test.ts](cli/test/preflight.test.ts)
- [cli/test/setup.test.ts](cli/test/setup.test.ts)
- [docs/getting-started.md](docs/getting-started.md)
- [plugins/chassis/src/claims.ts](plugins/chassis/src/claims.ts)
- [plugins/portal/src/session.ts](plugins/portal/src/session.ts)
- [porter/apps/egress-proxy.yaml](porter/apps/egress-proxy.yaml)
- [test/deployment-skill.test.ts](test/deployment-skill.test.ts)

</details>



## Purpose and Scope

This page details the technical implementation and operational workflows for deploying QM into production environments. It covers the `deploy-qm` skill, which enables agents to execute autonomous deployments via the authoritative `deployment.md` workflow, along with comprehensive reference guides for AWS, Fly.io, Porter, email transport configuration, and preflight validation.

Sources: [cli/templates/deployment/deployment.md:1-12](), [docs/getting-started.md:1-10]()

---

## Deployment Skill (deploy-qm)

The `deploy-qm` skill provides a structured interface for an agent to manage the deployment lifecycle of a QM instance using the `@yc-software/qm` CLI package (`runInit`, `runChecks`) rather than raw repository checkouts [cli/templates/deployment/deployment.md:62-70]().

### Data Flow: Agent-Led Deployment

The following diagram bridges the natural language space to code entities within the CLI scaffolding and command handlers.

**Diagram: Deployment Skill Execution Flow**
```mermaid
graph TD
    User[""User Intent: Deploy to Cloud""] --> Agent[""Agent Runtime""]
    Agent --> Skill[""deploy-qm Skill (SKILL.md)""]
    Skill --> Workflow[""deployment.md Workflow""]
    
    subgraph "Code Entity Space"
        Workflow --> CLI["""@yc-software/qm CLI"""]
        CLI --> Init[""runInit() in cli/src/commands/init.ts""]
        CLI --> Setup[""computedSecrets() in cli/src/secrets.ts""]
        CLI --> Preflight[""emailTransportPreflight() & flySandboxTokenPreflight() in cli/src/preflight.ts""]
    end
    
    Init --> Config[""qm.config.jsonc via loadConfigInDir()""]
    Setup --> Env["".env (600 permissions)""]
    Preflight --> Validation[""smtpVerify() & Fly API Probes""]
```
**Sources:** [cli/templates/deployment/deployment.md:62-86](), [cli/src/commands/init.ts:37-160](), [cli/src/preflight.ts:71-120]()

---

## The deployment.md Workflow

The `deployment.md` file serves as the technical contract for configuring and launching a QM instance.

### 1. Initialization and Configuration
Initialization writes out the configuration file and pins the CLI dependency.
- **Function:** `runInit()` [cli/src/commands/init.ts:37]() invoked via `qm init . --org <slug> --target <target>` [cli/templates/deployment/deployment.md:68]().
- **Output:** A `qm.config.jsonc` structured via `renderConfig()` [cli/src/provider-scaffold.ts:33]() containing `orgId`, `publicUrl`, `target`, and enabled `services` [cli/src/provider-scaffold.ts:34-88]().

### 2. Secret Management & Permissions
QM enforces strict permission checks on secret files:
- The `.env` file must enforce `600` permissions and be excluded via `.gitignore` [cli/templates/deployment/deployment.md:87-93]().
- `computedSecrets()` [cli/src/commands/init.ts:155]() and `renderEnvExample()` [cli/src/secrets.ts]() dictate required variables such as `CORE_SIGNING_SECRET`, `SKILL_SIGNING_SECRET`, and provider API keys [cli/test/init.test.ts:63-88]().

### 3. Identity and Sign-in Paths
QM supports multiple authentication configurations:
- **Built-in Auth Broker (`auth` service):** Emails single-use login links via SMTP or Resend.
- **Slack Sign-in:** Uses OIDC integration with a Slack App, bypassing traditional DNS requirements [cli/templates/deployment/deployment.md:131-139]().
- **External OIDC:** Standard OpenID Connect endpoint integration with custom JWKS URI and client credentials [cli/test/package.test.ts:156-159]().

Sources: [cli/templates/deployment/deployment.md:1-160](), [cli/src/commands/init.ts:37-160]()

---

## Provider Reference Guides

### Fly.io Deployment
The Fly.io target provisions application groups and tigress/postgres storage using Fly apps. Preflight checks validate access tokens against the Fly machines API via `flySandboxTokenPreflight()` [cli/src/preflight.ts:71-105]().

### AWS Deployment
AWS deployments utilize Terraform configurations (`infra/`) to provision ECS Fargate control planes, RDS databases, CloudFront edge distribution, and Lambda MicroVM execution sandboxes [cli/templates/deployment/provider-scaffold.ts:105-144]().

### Porter Deployment (Kubernetes)
Porter provisions QM inside a Kubernetes cluster using app manifests (`porter/apps/`) [cli/templates/deployment/references/porter.md:1-6](). 

**Diagram: Porter Egress Proxy Architecture**
```mermaid
graph LR
    subgraph "Natural Language Space"
        "Sandbox Egress Request"
    end

    subgraph "Code Entity Space (Porter Backend)"
        "Sandbox Egress Request" --> Proxy[""qm-egress-proxy worker (porter/apps/egress-proxy.yaml)""]
        Proxy --> StartScript["""/app/start.sh (Port 48080)"""]
        StartScript --> LoadBalancer[""LoadBalancer Service Policy"""]
    end
```
Sources: [porter/apps/egress-proxy.yaml:1-19](), [cli/templates/deployment/references/porter.md:1-46]()

---

## Email Transport & Preflight Reference

When configuring the built-in `auth` broker, administrators select between SMTP and Resend. Preflight validation is handled by `emailTransportPreflight()` and `smtpVerify()` in `cli/src/preflight.ts` [cli/src/preflight.ts:107-321]().

| Transport | Configuration Variables | Verification Mechanism |
| :--- | :--- | :--- |
| **SMTP** | `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD` | `smtpVerify()` authenticates without sending live mail [cli/test/preflight.test.ts:129-140]() |
| **Resend** | `RESEND_API_KEY`, `AUTH_EMAIL_FROM` | Resend API key validation call during `qm check` [cli/templates/deployment/references/email.md:37-51]() |

Sources: [cli/templates/deployment/references/email.md:1-130](), [cli/src/preflight.ts:107-321]()

---

# Page: Private Fork Workflow

# Private Fork Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [adrs/.gitkeep](adrs/.gitkeep)

</details>



QM is designed to be customized by organizations while maintaining a strict boundary between the shared **core** and organization-specific **layers**. A **private fork** is a standalone private repository that begins as a clone of `qm`, where all customizations are confined to the `deploy/layers/<org>/` directory [README.md:125-132](). This model allows engineers and agents to read the entire codebase together while keeping proprietary logic private and the core byte-identical to upstream.

This page provides a high-level overview of how to maintain this fork using specialized agent skills and Git strategies.

### The Fork Model and Layer Boundary

The primary rule of a private fork is the **layer boundary**. Every file outside of `deploy/layers/<org>/` is considered core (including `src/`, `plugins/`, `cli/`, `docs/`, and CI configurations) and should remain identical to the upstream repository at `yc-software/qm` [.claude/skills/update-qm/SKILL.md:8-12]().

#### Forking Strategy
A private fork should be created as a plain clone, not via GitHub's fork button. This ensures:
1. The repository can be made private even if the upstream is public [README.md:149-151]().
2. The object networks remain disconnected, preventing organization commits from being fetchable by SHA from the public repository [README.md:151-153]().

### Workflow Integration

The following diagram illustrates the relationship between the private fork, the upstream repository, and the specialized skills used to manage them.

**Private Fork Synchronization Architecture**
```mermaid
graph TD
  subgraph Upstream ["Upstream"]
    U_Main["main"]
  end

  subgraph Fork ["Private Fork"]
    F_Main["main"]
    F_Layer["deploy/layers/org"]
    F_Core["Core Files"]
    SyncBranch["sync-upstream"]
    TopicBranch["topic-branch"]
  end

  U_Main -- "update-qm" --> SyncBranch
  SyncBranch -- "PR" --> F_Main
  
  F_Main -- "upstream-pr" --> TopicBranch
  TopicBranch -- "PR" --> U_Main

  style F_Layer stroke-dasharray:5,5
```
Sources: [.claude/skills/update-qm/SKILL.md:8-17](), [.claude/skills/upstream-pr/SKILL.md:8-20]()

### Key Skills

#### update-qm: Syncing from Upstream
The `update-qm` skill is used to pull the latest features and fixes from the upstream core into the private fork. It follows a merge-never-rebase policy to preserve the fork's published history [.claude/skills/update-qm/SKILL.md:36-39]().

*   **Conflict Resolution:** Conflicts are only expected if the private fork has improperly edited core files. The resolution process involves moving those customizations into the organization's layer or preparing an upstream contribution [.claude/skills/update-qm/SKILL.md:59-67]().
*   **Verification:** The skill mandates running `npm run typecheck`, `npm test`, and `cli/bin/qm.ts check` to ensure compatibility with new deployment contract versions [.claude/skills/update-qm/SKILL.md:80-93]().

For details, see [update-qm: Syncing from Upstream](#12.1).

#### upstream-pr: Contributing Back to Upstream
When a fix or generic capability is developed within a private fork, the `upstream-pr` skill manages the process of contributing it back to the core while preventing Data Loss Prevention (DLP) leaks.

*   **Scrubbing Process:** The skill performs a multi-stage audit, scanning for organization identifiers, internal paths, and unauthorized binaries [.claude/skills/upstream-pr/SKILL.md:76-84]().
*   **Clean History:** It enforces cutting branches directly from `upstream/main` and cherry-picking specific commits to ensure no organizational history is leaked [.claude/skills/upstream-pr/SKILL.md:53-70]().

For details, see [upstream-pr: Contributing Back to Upstream](#12.2).

### Technical Constraints and Safety

To maintain the integrity of the private fork, several operations are strictly prohibited to avoid repository divergence or accidental exposure.

| Action | Risk |
| :--- | :--- |
| `git push --mirror` | Deletes organization-specific branches in the destination [.claude/skills/update-qm/SKILL.md:125-127](). |
| `git rebase main` | Rewrites history, breaking clones and deployment tracking [.claude/skills/update-qm/SKILL.md:38-39](). |
| Deleting upstream sides of conflicts | Silently diverges core, leading to larger conflicts later [.claude/skills/update-qm/SKILL.md:132-134](). |
| Using `gh` without `--repo` | May target the upstream repository for PRs or issue edits [.claude/skills/update-qm/SKILL.md:107-110](). |

**Code Entity to System Mapping**
```mermaid
graph LR
  subgraph CLI ["CLI Tooling"]
    QM_CLI["cli/bin/qm.ts"]
  end

  subgraph Skill ["Skill Definitions"]
    UpdateSkill[".claude/skills/update-qm/SKILL.md"]
    UpstreamSkill[".claude/skills/upstream-pr/SKILL.md"]
  end

  subgraph Config ["Contract & Config"]
    LayerConfig["deploy/layers/org/qm.config.jsonc"]
    LayerReadme["deploy/layers/README.md"]
  end

  UpdateSkill -- "Validates via" --> QM_CLI
  QM_CLI -- "Checks" --> LayerConfig
  UpstreamSkill -- "Defines boundary by" --> LayerReadme
```
Sources: [.claude/skills/update-qm/SKILL.md:87-93](), [.claude/skills/upstream-pr/SKILL.md:19-20]()

### Child Pages
- [update-qm: Syncing from Upstream](#12.1)
- [upstream-pr: Contributing Back to Upstream](#12.2)

---

# Page: update-qm: Syncing from Upstream

# update-qm: Syncing from Upstream

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cicd.yml](.github/workflows/cicd.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [adrs/.gitkeep](adrs/.gitkeep)
- [plugins/web-ui/src/files.ts](plugins/web-ui/src/files.ts)
- [plugins/web-ui/src/memory.ts](plugins/web-ui/src/memory.ts)
- [test/e2e/memorable-cli.e2e.test.ts](test/e2e/memorable-cli.e2e.test.ts)

</details>



The `update-qm` skill workflow governs how private forks ingest upstream updates from `yc-software/qm`. It defines remote verification, fast-forward sync execution, sync branch creation, the mandatory merge-never-rebase policy, conflict classification, contract version validation, and CI secret prerequisites.

Sources: `[AGENTS.md:76-100]`, `[README.md:140-154]()`

---

## Workflow Overview and Merge-Never-Rebase Policy

Private forks isolate organization-specific assets under `deploy/layers/<org>/` while keeping the core byte-identical to upstream `yc-software/qm`. To preserve branch history for production deployments and developer clones, the workflow enforces a strict **merge-never-rebase** policy. 

Before merging, the workflow verifies remotes (`origin` versus `upstream` pointing to `yc-software/qm`), pulls the latest changes from the fork's remote using `git pull --ff-only origin main`, creates a dedicated `sync-upstream-<yyyy-mm-dd>` branch, and merges `upstream/main`.

Sources: `[AGENTS.md:76-87]()`

### Diagram: Sync Operation Flow
```mermaid
graph TD
    subgraph "VerificationAndRemoteSetup"
        A["git remote -v"] --> B{"Is origin upstream?"}
        B -- "Yes" --> C["Stop: Cannot sync self"]
        B -- "No" --> D["Check upstream remote"]
        D --> E{"Exists?"}
        E -- "No" --> F["git remote add upstream"]
        E -- "Yes" --> G["git fetch upstream"]
    end

    subgraph "BranchSyncAndMerge"
        G --> H["git switch main"]
        H --> I["git pull --ff-only origin main"]
        I --> J["git switch -c sync-upstream-DATE"]
        J --> K["git merge upstream/main"]
    end

    subgraph "ValidationAndPush"
        K --> L{"Conflicts?"}
        L -- "Yes" --> M["Categorize and Resolve"]
        L -- "No" --> N["Run Verification Suite"]
        M --> N
        N --> O["node cli/bin/qm.ts check"]
        O --> P["git push and gh pr create"]
    end
```
Sources: `[AGENTS.md:76-90]()`

---

## Conflict Resolution Categories

When merging upstream changes into a private fork, conflicts occur if a file outside `deploy/layers/<org>/` was modified locally. The skill categorizes conflicts into two resolution paths:

| Conflict Category | Origin / Behavior | Resolution Action |
| :--- | :--- | :--- |
| **Improper Core Edit** | Customization applied directly to core files outside the layer directory. | Accept upstream state; extract the custom logic into `deploy/layers/<org>/`. |
| **General Improvement** | Fix or feature developed locally in the fork that benefits all users. | Retain fork modifications to keep the tree functional; schedule an upstream PR via `upstream-pr`. |

Sources: `[AGENTS.md:88-95]()`

---

## Verification and Contract Checks

After merging upstream changes and resolving any conflicts, the sync workflow executes a verification battery to ensure runtime compatibility and correct CLI/layer contracts.

### Validation Steps
1. **Typecheck & Tests**: Runs `npm run typecheck` and test shards via `.github/workflows/cicd.yml`.
2. **CLI Package Checks**: Executes package-level tests via `npm --prefix cli test`.
3. **Deployment Contract Validation**: Invokes the CLI validation utility to check the organization's layer configuration:
   `node cli/bin/qm.ts check --config deploy/layers/<org>/qm.config.jsonc`

### CI and Secret Requirements
When upstream CI updates workflows in `.github/workflows/cicd.yml`, private forks inherit these changes. If new pipeline definitions require cloud provider credentials (such as AWS, Fly.io, or Slack integrations) that are unconfigured in fork repository settings, automated test runs fail until those secrets are supplied.

Sources: `[.github/workflows/cicd.yml:14-91]`, `[.github/workflows/cicd.yml:150-193]()`

---

## Skill Architecture and Code Entity Mapping

The `update-qm` skill translates high-level sync instructions into concrete git commands, validation scripts, and contract checks against core subsystems.

### Diagram: Skill to Code Entity Mapping
```mermaid
classDiagram
    class UpdateQmSkill {
        +verifyRemote()
        +executeFastForward()
        +createSyncBranch()
        +mergeUpstream()
    }

    class GitSubsystem {
        +gitPullFFOnly()
        +gitMerge()
        +gitPush()
    }

    class CLIContractChecker {
        +validateConfig()
        +runCliTests()
    }

    class CIWorkflowRunner {
        +runTypecheck()
        +runPostgresTests()
    }

    UpdateQmSkill --> GitSubsystem : "Invokes CLI/Git"
    UpdateQmSkill --> CLIContractChecker : "Executes cli/bin/qm.ts check"
    UpdateQmSkill --> CIWorkflowRunner : "Triggers .github/workflows/cicd.yml"

    note for UpdateQmSkill "Private fork sync workflow"
    note for CLIContractChecker "Validates deploy/layers/<org>/ configuration"
```
Sources: `[.github/workflows/cicd.yml:14-193]`, `[AGENTS.md:76-100]()`

### Critical Safety Constraints
To maintain fork stability and prevent upstream data leaks, developers and agents must adhere to these operational limits:
* **No Force-Pushing Main**: Never rebase or force-push the fork's primary integration branch.
* **No Upstream Pollution**: Never push local organization branches or deployment history to the `upstream` remote.
* **No Silent Deletion**: Never resolve git conflicts by discarding upstream changes without relocating custom logic.
* **No Mirror Push**: `git push --mirror` is restricted strictly to initial repository cloning.

Sources: `[AGENTS.md:92-110]()`

---

# Page: upstream-pr: Contributing Back to Upstream

# upstream-pr: Contributing Back to Upstream

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-cli.yml](.github/workflows/publish-cli.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [adrs/.gitkeep](adrs/.gitkeep)
- [cli/README.md](cli/README.md)
- [test/release-workflows.test.ts](test/release-workflows.test.ts)

</details>



### Purpose and Scope

The `upstream-pr` skill defines the workflow for contributing code and patches from a private, disconnected fork back to the upstream `yc-software/qm` repository. Because private forks contain sensitive organizational material—specifically within the organizational layer and private environment configurations—this workflow enforces a strict isolation, branch hygiene, and multi-step scrubbing process to prevent Data Loss Prevention (DLP) incidents [README.md:140-148]().

Organizations customize QM using a private fork model where core runtime logic remains identical to upstream, and all organization-specific configuration, infrastructure, and custom tools reside in dedicated deployment layers [README.md:140-148](). The `upstream-pr` skill ensures that when a bug fix or feature is developed within a private fork, it can be safely extracted, audited, and submitted to the public core without leaking internal identifiers, binary assets, or proprietary organizational context [CONTRIBUTING.md:1-16]().

Sources: [README.md:140-148](), [CONTRIBUTING.md:1-16]()

---

### Workflow Architecture and Data Flow

The workflow transitions code from a potentially "dirty" private environment to a clean, upstream-compatible branch through an automated and manual audit pipeline.

```mermaid
flowchart TD
  subgraph "PrivateForkSpace"
    A["PrivateMainBranch"] --> B["CherryPickSHAs"]
    C["ModifiedOrUntrackedFiles"] --> D["CleanTreeCheck"]
  end
  subgraph "SanitizationPipeline"
    B --> E["OutgoingTextFile<br/>\".generated/upstream-pr/outgoing.txt\""]
    E --> F["PathScanTask"]
    E --> G["IdentifierScanTask<br/>DLP"]
    E --> H["BinaryAuditTask"]
    E --> I["SurfaceAuditTask"]
  end
  subgraph "UpstreamRepository"
    F & G & H & I --> J["SanitizedBranch"]
    J --> K["GitPushOrigin"]
    K --> L["GitHubPullRequest"]
  end
```

Sources: [README.md:140-148](), [CONTRIBUTING.md:1-16]()

---

### Branch Hygiene and Preparation

To avoid carrying the entire commit history of a private fork—which includes all organizational commits and private administrative actions—the skill requires cutting a new branch directly from the upstream tracking branch.

1. **Clean Tree Verification**: Before switching branches, the working tree must be entirely clean to prevent `git switch` or checkout operations from carrying over uncommitted organizational files or local environment artifacts [cli/README.md:35-65]().
2. **Upstream Basing**: The working branch is initialized directly from `upstream/main` rather than local organizational branches [README.md:140-148]().
3. **Cherry-picking**: Specific logic commits are cherry-picked onto the clean branch. If merge conflicts or historical entanglement are too complex, the target logic is manually reimplemented to ensure complete history separation [CONTRIBUTING.md:1-16]().

Sources: [README.md:140-148](), [cli/README.md:35-65](), [CONTRIBUTING.md:1-16]()

---

### The Scrub Process

The core of the upstream contribution skill is a four-step audit process. These scans operate across the full commit history of the new branch (`upstream/main..HEAD`) rather than just a net file diff, ensuring that files added and subsequently deleted within the same branch history are fully evaluated.

#### 1. Path Scanning
The skill verifies that no files within organizational deployment layers (such as `deploy/layers/`) are included in the branch tree. Any hit against protected paths results in an immediate halt and branch reconstruction [README.md:140-148]().

#### 2. Identifier Scan (DLP Strategy)
A sensitive term list is dynamically compiled by the operator, incorporating:
* Organization slugs and public URL hosts declared in configuration schemas [cli/README.md:35-65]().
* Secret variable names from `.env.example` and secret values from local `.env` files [cli/README.md:35-65]().
* Cloud account IDs and repository coordinates from infrastructure variable declarations [cli/README.md:35-65]().
* Proprietary tool identifiers from local sandbox definitions [cli/README.md:35-65]().

The skill uses `grep` routines to scan the aggregated commit history exported to `.generated/upstream-pr/outgoing.txt` for any matches against these DLP terms [README.md:140-148]().

#### 3. Binary Audit
Because binary files (such as images, compiled binaries, or archives) cannot be reliably scanned by text-based DLP regex patterns, the skill flags every binary file introduced in the commit history for manual operator review, justification, or permanent removal [README.md:140-148]().

#### 4. Surface Audit
This step covers metadata elements not stored directly within standard git file diffs:
* **Branch Names**: Must be free of internal project codes or proprietary nomenclature.
* **PR Metadata**: Issue descriptions and pull request titles must not contain internal hostnames, tenant names, or user IDs [CONTRIBUTING.md:1-16]().
* **Screenshots**: Any visual assets must be recreated using synthetic data or clean instances to avoid leaking UI-rendered organizational metrics or internal data [README.md:140-148]().

Sources: [README.md:140-148](), [cli/README.md:35-65](), [CONTRIBUTING.md:1-16]()

---

### Push and PR Procedure

The final push target depends on the configuration of the local git `origin` remote and whether the fork is connected or isolated.

```mermaid
flowchart LR
  subgraph "RemoteTargetMapping"
    RM1["UpstreamNative<br/>origin=yc-software/qm"] --> RP1["PushToOriginCore"]
    RM2["StandardGitHubFork<br/>origin=fork-repo"] --> RP2["PushAndCrossRepoPR"]
    RM3["DisconnectedPrivateFork<br/>origin=qm-private"] --> RP3["AddUpstreamRemoteAndPush"]
  end
  subgraph "CodeEntityAndArtifactSpace"
    CE1["ConfigSchema<br/>qm.config.jsonc"]
    CE2["EnvExample<br/>.env.example"]
    CE3["TerraformVars<br/>infra/terraform.tfvars"]
  end
  RM1 & RM2 & RM3 --> CE1
```

* **Upstream Native**: If `origin` points directly to `yc-software/qm`, the sanitized branch is pushed directly to `origin` [README.md:140-148]().
* **GitHub Fork**: If `origin` is a standard developer fork, code is pushed to `origin` and a cross-repository pull request is opened against upstream [README.md:140-148]().
* **Private Fork**: If the repository is fully disconnected, the operator must explicitly add the official upstream remote (`git remote add upstream ...`) and direct the push and pull request creation toward the upstream repository [README.md:140-148]().

Sources: [README.md:140-148]()

---

# Page: CI/CD & Release Pipeline

# CI/CD & Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cicd.yml](.github/workflows/cicd.yml)
- [.github/workflows/publish-cli.yml](.github/workflows/publish-cli.yml)
- [.github/workflows/release-package.yml](.github/workflows/release-package.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [AGENTS.md](AGENTS.md)
- [cli/README.md](cli/README.md)
- [deploy/helm/Chart.yaml](deploy/helm/Chart.yaml)
- [deploy/helm/templates/deployment.yaml](deploy/helm/templates/deployment.yaml)
- [deploy/helm/templates/secret.yaml](deploy/helm/templates/secret.yaml)
- [deploy/helm/values.yaml](deploy/helm/values.yaml)
- [eslint.config.mjs](eslint.config.mjs)
- [plugins/web-ui/src/files.ts](plugins/web-ui/src/files.ts)
- [plugins/web-ui/src/memory.ts](plugins/web-ui/src/memory.ts)
- [scripts/deploy-helm.sh](scripts/deploy-helm.sh)
- [src/sandbox/porter-client.ts](src/sandbox/porter-client.ts)
- [test/e2e/memorable-cli.e2e.test.ts](test/e2e/memorable-cli.e2e.test.ts)
- [test/release-workflows.test.ts](test/release-workflows.test.ts)

</details>



The QM repository utilizes GitHub Actions to automate testing, linting, typechecking, and the multi-stage release process. The pipeline ensures that the core runtime, CLI, and various plugins maintain high quality and that releases are cryptographically signed and correctly pinned.

## Pipeline Overview

The CI/CD infrastructure is divided into primary workflows:

1.  **CI/CD (`cicd.yml`)**: Triggered on every push and pull request. It executes the test suite (sharded for performance), typechecks the entire monorepo, lints, and validates the CLI contract [.github/workflows/cicd.yml:1-150]().
2.  **Release Package (`release-package.yml`)**: A reusable workflow that builds and signs Docker images for all QM services (core, web-ui, admin, portal, auth, egress-proxy, and sandbox-base) using `cosign` [.github/workflows/release-package.yml:1-35]().
3.  **Release (`release.yml`)**: The top-level orchestrator for cutting a new release. It coordinates preflight tag validation, image building, CLI publishing to npm with pinned digests, and creating the GitHub Release with resolved digests attached [.github/workflows/release.yml:1-101]().
4.  **Publish CLI (`publish-cli.yml`)**: Publishes the `@yc-software/qm` package to npm with provenance, pinning exact image digests in `cli/manifest.json` [.github/workflows/publish-cli.yml:1-110]().

Sources: [.github/workflows/cicd.yml:1-150](), [.github/workflows/release-package.yml:1-35](), [.github/workflows/release.yml:1-101](), [.github/workflows/publish-cli.yml:1-110]()

### Continuous Integration Flow

The `cicd.yml` workflow enforces strict quality gates:
*   **Sharded Core Tests**: Core tests are split into 5 shards to reduce execution time [.github/workflows/cicd.yml:29-52]().
*   **Postgres Tests**: A dedicated job runs integration tests against a real Postgres 16 instance to verify durability, cross-process locking, and memorable CLI e2e [.github/workflows/cicd.yml:150-191]().
*   **Linting & Knip**: Runs formatting checks, full-repo linting, Oxlint, and dead code analysis with knip [.github/workflows/cicd.yml:125-149]().
*   **Co-author Trailers Gate**: Rejects AI coauthor trailers and noreply addresses on pull requests [.github/workflows/cicd.yml:92-124]().

Sources: [.github/workflows/cicd.yml:29-191]()

### Release & Signing Architecture

QM releases prioritize provenance. Images are signed using OpenID Connect (OIDC) identities via GitHub Actions [.github/workflows/release-package.yml:56-62]().

Release Pipeline Flow
```mermaid
graph TD
    subgraph "GitHub Actions"
        A["release.yml"] --> B["preflight job"]
        B --> C["release-package.yml (images)"]
        C --> D["Build Docker Images & Cosign Sign OIDC"]
        D --> E["publish-cli.yml (cli)"]
        E --> F["Pin Digests in cli/manifest.json"]
        F --> G["NPM Publish @yc-software/qm (Provenance)"]
        G --> H["Create GitHub Release & Tag"]
    end
    
    subgraph "Registry Space"
        D -.-> GHCR["ghcr.io/yc-software/qm/*"]
        G -.-> NPM["npmjs.com/package/@yc-software/qm"]
    end
```
Sources: [.github/workflows/release.yml:11-101](), [.github/workflows/release-package.yml:36-69](), [.github/workflows/publish-cli.yml:31-107]()

## The CLI Publish Process

The `publish-cli.yml` workflow creates the `@yc-software/qm` npm package [.github/workflows/publish-cli.yml:32-107](). A critical step is pinning image digests: the CLI checks out and populates `cli/manifest.json` with the exact SHA256 digests of the Docker images built during the release [.github/workflows/publish-cli.yml:53-84](). This ensures that when a user installs the CLI and runs deployment commands, they reference the exact verified images.

Sources: [.github/workflows/publish-cli.yml:32-107](), [cli/README.md:21-29]()

## Test Infrastructure

The testing strategy encompasses unit tests, sharded core tests, Postgres integration tests, packaged-artifact tests, and end-to-end flows.

For details, see [Test Infrastructure](#13.1).

Sources: [.github/workflows/cicd.yml:1-191](), [test/release-workflows.test.ts:1-143]()

## Operational Scripts & Maintenance Jobs

The `scripts/` directory and operational tooling support local development, Helm chart packaging, database indexing, and smoke testing.

For details, see [Operational Scripts & Maintenance Jobs](#13.2).

Sources: [scripts/deploy-helm.sh:1-47](), [deploy/helm/values.yaml:1-153]()

---

# Page: Test Infrastructure

# Test Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/package-lock.json](cli/package-lock.json)
- [cli/package.json](cli/package.json)
- [cli/src/backends/docker.ts](cli/src/backends/docker.ts)
- [cli/src/backends/fly.ts](cli/src/backends/fly.ts)
- [cli/test/auth-broker.test.ts](cli/test/auth-broker.test.ts)
- [cli/test/e2e/docker-lifecycle.e2e.test.ts](cli/test/e2e/docker-lifecycle.e2e.test.ts)
- [cli/test/fly-sandbox.test.ts](cli/test/fly-sandbox.test.ts)
- [test/live-slack/scenarios.ts](test/live-slack/scenarios.ts)
- [test/support/fake-modal.ts](test/support/fake-modal.ts)

</details>



The QM test infrastructure validates the system across multiple architectural boundaries: core logic, CLI contracts, plugin integrations, support fakes, live-Slack fixtures, and end-to-end (e2e) agent behavior. Test execution relies heavily on Node.js's built-in test runner (`node --test`) across a sharded monorepo layout `[cli/package.json:41-44]()`.

## Test Organization & Execution Framework

Tests are partitioned across the monorepo according to component boundaries and deployment targets:

| Location | Test Type | Focus / Implementation |
| :--- | :--- | :--- |
| `test/` | Integration / Core | Headless core logic, orchestrator turns, and subsystem integration using Node.js test runner. |
| `cli/test/` | CLI / Contract | CLI command behavior, deployment provider logic (`docker.ts`, `fly.ts`, `aws.ts`), and cross-service environment wiring `[cli/package.json:41-44]()`. |
| `plugins/*/test/` | Plugin-specific | Surface-level logic, admin views, and Web UI components. |
| `test/e2e/` | End-to-End | Full container lifecycle `[cli/test/e2e/docker-lifecycle.e2e.test.ts:32-164]()` and multi-service smoke tests. |

Test commands are defined within package manifests, utilizing `node --test test/*.test.ts` and `node --test test/e2e/*.e2e.test.ts` `[cli/package.json:41-43]()`.

Sources: `[cli/package.json:36-45]()`, `[cli/test/e2e/docker-lifecycle.e2e.test.ts:32-35]()`

## Support Helpers and Fakes (`test/support/`)

To enable fast, hermetic unit testing of cloud and sandbox primitives without hitting external APIs, the test infrastructure provides robust in-memory fakes. A primary example is `installFakeModal` defined in `[test/support/fake-modal.ts:35-186]()`.

### `installFakeModal` Architecture
The `FakeModal` implementation emulates the Modal sandbox client interface (`ModalClient` and `ModalSession`) entirely in memory `[test/support/fake-modal.ts:21-33]()`. It tracks sandbox instances, manages virtual home directories on the local filesystem, simulates command execution via `spawn` / `spawnSync` against shell scripts `[test/support/fake-modal.ts:85-99]`, and supports optional snapshot/restore semantics for native home preservation `[test/support/fake-modal.ts:70-84]()`.

Title: Fake Modal Client Interaction
```mermaid
graph TD
    subgraph "Test Execution"
        A["Test Code"] -- "calls create()" --> B["FakeModalClient"]
        B -- "allocates record & home dir" --> C["ModalRecord"]
        A -- "runs command" --> D["ModalSession.runCommand()"]
        D -- "executes via sh" --> E["Host Shell Process"]
    end

    subgraph "State Management"
        C -- "snapshots home" --> F["Directory Checkpoint"]
        C -- "terminates" --> G["Filesystem Cleanup"]
    end

    E -- "returns stdout/stderr/exitCode" --> D
```
Sources: `[test/support/fake-modal.ts:21-186]()`

## Live-Slack Fixtures & Scenarios (`test/live-slack/`)

End-to-end integration tests that interact with real communication channels are housed under `test/live-slack/`. These scenarios validate complex multi-turn agent interactions, runtime model handoffs, and thread context isolation.

### Scenario Definitions
Scenarios such as `runtime-model-handoff`, `mention-reply`, `thread-context`, and `forward-file-to-dm` are defined in `[test/live-slack/scenarios.ts:21-145]()`. For instance, the `runtime-model-handoff` test verifies that an agent can inspect its runtime using tool primitives, switch models dynamically for a task lifetime, and record durable audit entries in session state `[test/live-slack/scenarios.ts:23-74]`.

Sources: `[test/live-slack/scenarios.ts:1-145]()`

## CLI & Deployment Integration E2E Tests (`cli/test/e2e/`)

The CLI test suite validates deployment workflows across backends. A key integration test file is `[cli/test/e2e/docker-lifecycle.e2e.test.ts:32-164]()`, which exercises the full container lifecycle under Docker.

### Docker Lifecycle Test Flow
1.  **Environment Preparation:** Staging a temporary directory (`dep`), writing configuration files via `writeConfig`, and generating test sentinel secrets `[cli/test/e2e/docker-lifecycle.e2e.test.ts:38-66]()`.
2.  **Stack Up:** Executing `runCli(["up", ...])` to build and start core, web-ui, admin, portal, Postgres, and plugins `[cli/test/e2e/docker-lifecycle.e2e.test.ts:73-84]()`.
3.  **Inspection & Assertions:** Inspecting Docker container mounts, environment variables, network aliases, and container security boundaries (e.g., verifying that local sandbox mode grants only core the host Docker socket) `[cli/test/e2e/docker-lifecycle.e2e.test.ts:86-100]()`.
4.  **Teardown & Cleanup:** Ensuring logs, status reporting, and purge capabilities function correctly `[cli/test/e2e/docker-lifecycle.e2e.test.ts:134-164]`.

Similarly, Fly.io configuration generation and secret isolation are verified in `[cli/test/fly-sandbox.test.ts:21-110]()` using `derivedTomlFor` and mock QmConfig fixtures.

Sources: `[cli/test/e2e/docker-lifecycle.e2e.test.ts:32-164]()`, `[cli/test/fly-sandbox.test.ts:21-110]()`

## CI Sandbox Infrastructure (`dev-ci`) & Postgres Pipelines

The test runner interacts with specialized infrastructure backends in CI environments:

* **Postgres-backed Tests:** Validating durability, advisory locks, cross-process coordination, and schema migrations against a running Postgres 16 instance.
* **`dev-ci` Routing Backend:** Orchestrating live QM instances inside CI runners, managing `cloudflared` tunnels for public webhook delivery, and parsing log streams to confirm readiness `[cli/src/backends/dev-ci.ts:18-100]()`.

Sources: `[cli/src/backends/dev-ci.ts:1-127]()`

---

# Page: Operational Scripts & Maintenance Jobs

# Operational Scripts & Maintenance Jobs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/commands/sandbox.ts](cli/src/commands/sandbox.ts)
- [fly/README.md](fly/README.md)
- [scripts/dev/cli.ts](scripts/dev/cli.ts)
- [scripts/dev/lib/sandbox.ts](scripts/dev/lib/sandbox.ts)
- [scripts/dev/lib/types.ts](scripts/dev/lib/types.ts)
- [scripts/lib/tape-retirement.ts](scripts/lib/tape-retirement.ts)
- [scripts/local-sandbox-build.sh](scripts/local-sandbox-build.sh)
- [scripts/monitor-smoke.ts](scripts/monitor-smoke.ts)
- [src/api/routes/egress-audit.ts](src/api/routes/egress-audit.ts)
- [src/auth/capability-token.ts](src/auth/capability-token.ts)
- [src/monitors/monitor-broker.ts](src/monitors/monitor-broker.ts)
- [test/monitor-broker.test.ts](test/monitor-broker.test.ts)
- [test/tape-retirement.test.ts](test/tape-retirement.test.ts)

</details>



This page details the operational scripts, maintenance jobs, development tooling, and build utilities housed in the `scripts/` directory and related utility packages at `cli/src/commands/sandbox.ts` and `fly/`. These tools orchestrate local development sandboxes, manage multi-slot developer environments, execute tape retirement/migration tasks, and run monitor integration smokes.

---

## 1. Dev CLI & Supervisor Architecture

The development tooling located in `scripts/dev/` provides a multi-slot supervisor and command-line interface (`scripts/dev/cli.ts`) that coordinates local development instances for core services (`core`, `web`, `admin`, `portal`). 

### Child Spec & Exit Codes
The dev CLI defines strict exit codes and child service specifications in `scripts/dev/lib/types.ts`:
- Exit codes categorize operational failures such as slot conflicts (`EXIT.slotStolen`), missing prerequisites (`EXIT.missingPrereq`), and supervisor unreachability (`EXIT.supervisorUnreachable`) [scripts/dev/lib/types.ts:1-13]().
- Services are ordered by startup dependencies via `CHILD_ORDER` (`["core", "web", "admin", "portal"]`) [scripts/dev/lib/types.ts:15-16]().
- The `StatusReport` interface aggregates status across ports, git SHAs, environment variables, sandbox configs, and child health monitors [scripts/dev/lib/types.ts:83-103]().

### CLI Commands & Slot Lifecycle
`scripts/dev/cli.ts` parses CLI arguments (`up`, `down`, `status`, `restart`, `canary`, `logs`, `doctor`) with options like `--json`, `--force`, `--strict`, and `--sandbox` [scripts/dev/cli.ts:48-85](). 
- `teardownLease` interacts with the supervisor daemon over a UNIX domain socket (`resolveSocketPath`) to issue a graceful `POST /shutdown` request, falling back to process tree termination if the supervisor is unresponsive [scripts/dev/cli.ts:131-140]().
- Slot allocation functions (`claimNext`, `claimPortSlot`) manage resource locks and ensure tokens exist before assigning a developer port slot [scripts/dev/cli.ts:163-194]().

```mermaid
title "Dev CLI Slot Acquisition & Supervisor Dispatch"
graph TD
    A["CLIUpCommand"] -->|Calls| B["claimNext"]
    B -->|Checks| C["poolStore"]
    C -->|Acquires| D["claimSlotLock"]
    D -->|Validates Tokens| E["slotValid"]
    E -->|Spawns Detached| F["SupervisorDaemon"]
    F -->|Sends POST /shutdown| G["teardownLease"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class A,B,C,D,E,F,G default;
```
*Sources: [scripts/dev/cli.ts:48-194](), [scripts/dev/lib/types.ts:1-123]()*

---

## 2. Sandbox Resolution & Docker Build Pipeline

Local sandboxing is configured through `scripts/dev/lib/sandbox.ts`, which evaluates the requested sandbox backend (`local`, `sprites`, `smolmachines`, `e2b`, `porter`, `agent37`, or `auto`) [scripts/dev/lib/sandbox.ts:25-35]().

### Local Sandbox Resolution
When `backend === "local"`:
1. It verifies that the local worktree supports local sandboxes by checking for `src/sandbox/local-sandbox.ts` [scripts/dev/lib/sandbox.ts:17-39]().
2. It asserts the Docker daemon is running via `ensureDockerDaemon` [scripts/dev/lib/sandbox.ts:42-45]().
3. It checks for the presence of the local sandbox image (`qm-sandbox-local:latest`) and warns if building is required [scripts/dev/lib/sandbox.ts:46-51]().

### Sandbox Image Build Script
The build script `scripts/local-sandbox-build.sh` orchestrates image construction:
- Computes an image fingerprint by importing `computeSandboxImageFingerprint` from `src/sandbox/local-sandbox.ts` [scripts/local-sandbox-build.sh:9-14]().
- Builds or pulls the shared base image (`qm-sandbox-base:dev` or Fly registry counterpart) using `fly/Dockerfile` [scripts/local-sandbox-build.sh:16-27]().
- Stacks `local/Dockerfile` on top of the base image, injecting the fingerprint build label and producing `qm-sandbox-local:latest` [scripts/local-sandbox-build.sh:29-32]().

```mermaid
title "Sandbox Image Build and Validation Flow"
graph TD
    A["LocalSandboxBuildScript"] -->|Computes Fingerprint| B["computeSandboxImageFingerprint"]
    B -->|Builds Base| C["FlyDockerfile"]
    C -->|Produces| D["qm-sandbox-base:dev"]
    D -->|Builds Layer| E["LocalDockerfile"]
    E -->|Tags Image| F["qm-sandbox-local:latest"]
    F -->|Validated by| G["cli/src/commands/sandbox.ts"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class A,B,C,D,E,F,G default;
```
*Sources: [scripts/dev/lib/sandbox.ts:9-64](), [scripts/local-sandbox-build.sh:1-34](), [cli/src/commands/sandbox.ts:1-195]()*, [fly/README.md:1-26]()*

---

## 3. Tape Retirement & Projection Backfill

To transition session history storage from legacy tape formats to projected structures, `scripts/lib/tape-retirement.ts` and `test/tape-retirement.test.ts` implement assessment, backfill, and parity validation utilities.

### Key Functions & Assessment Logic
- `assertProjectionUnderstandsRenderImports`: Validates that the current checkout's tape projection engine understands `render_import` anchor events before executing any backfill [scripts/lib/tape-retirement.ts:23-67]().
- `assessRenderImport`: Evaluates whether a session requires a render import by checking entry sequence gaps, total entry counts against `RENDER_IMPORT_MAX_ENTRIES`, and coverage parity [scripts/lib/tape-retirement.ts:75-94]().
- `appendRenderImport`: Appends legacy mirror records and commit anchors (`RENDER_IMPORT_EVENT`) to the session store [scripts/lib/tape-retirement.ts:96-126]().
- `classifyDivergences`: Categorizes discrepancies between projected sessions and tape records into classes such as `tool-payload`, `intra-turn-order`, `timestamp`, `overheard-mentions`, `coarse-gap`, and `taint-cleared` [scripts/lib/tape-retirement.ts:128-148]().

| Assessment Action | Condition | Outcome |
|---|---|---|
| `skip` (`empty`) | `latest < 0` | No actions taken; session is empty [scripts/lib/tape-retirement.ts:80-81]() |
| `skip` (`covered`) | `coverage >= latest` and projection covers latest | Already migrated [scripts/lib/tape-retirement.ts:84-86]() |
| `skip` (`oversize`) | `entries.length > RENDER_IMPORT_MAX_ENTRIES` | Refuses batch import due to size limit [scripts/lib/tape-retirement.ts:88-89]() |
| `import` | Valid coverage gap or missing scopes | Executes `appendRenderImport` [scripts/lib/tape-retirement.ts:91-94]() |

*Sources: [scripts/lib/tape-retirement.ts:1-150](), [test/tape-retirement.test.ts:1-183]()*

---

## 4. Monitor Smoke Tests & Background Broker

Integration testing for long-running monitors and background processes is performed by `scripts/monitor-smoke.ts`, backed by `src/monitors/monitor-broker.ts` and `test/monitor-broker.test.ts`.

### Monitor Broker & Pattern Compilation
`src/monitors/monitor-broker.ts` exposes the `MonitorBroker` interface, which handles background process watch registration, unwatching, and listing [src/monitors/monitor-broker.ts:34-41]().
- `compileMonitorPattern`: Parses and validates string patterns (supporting `^` and `$` anchors and literal alternatives) up to `MAX_PATTERN_CHARS` (256 bytes) [src/monitors/monitor-broker.ts:73-94]().
- `readBackgroundOutputTail`: Iteratively reads output chunks from background processes, keeping only the final bytes up to `maxBytes` [src/monitors/monitor-broker.ts:47-71]().

### Monitor Smoke Workflow
`scripts/monitor-smoke.ts` runs an end-to-end sandbox verification:
1. Provisions a Sprites sandbox [scripts/monitor-smoke.ts:55-115]().
2. Writes `job.sh` and `diffusion.py` into the workspace [scripts/monitor-smoke.ts:117-119]().
3. Starts a background job via the background execution broker (`broker.start`) [scripts/monitor-smoke.ts:121-123]().
4. Arms a pattern-filtered monitor using `monitorBroker.watch` looking for `^PHASE:|Traceback|ERROR|error:` [scripts/monitor-smoke.ts:126-133]().
5. Polls execution state via `monitorPoller.tick()` until exit, asserting that wake events land in the correct thread [scripts/monitor-smoke.ts:135-158]().

*Sources: [scripts/monitor-smoke.ts:1-160](), [src/monitors/monitor-broker.ts:1-170](), [test/monitor-broker.test.ts:1-175]()*

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/src/secrets.ts](cli/src/secrets.ts)
- [src/api/deps.ts](src/api/deps.ts)
- [src/api/routes/admin.ts](src/api/routes/admin.ts)
- [src/config.ts](src/config.ts)
- [src/connectors/background-exec-broker.ts](src/connectors/background-exec-broker.ts)
- [src/core/orchestrator.ts](src/core/orchestrator.ts)
- [src/core/orchestrator/types.ts](src/core/orchestrator/types.ts)
- [src/deployment/secret-schema.ts](src/deployment/secret-schema.ts)
- [src/harness/agent-tools.ts](src/harness/agent-tools.ts)
- [src/harness/harness-shared.ts](src/harness/harness-shared.ts)
- [src/harness/mock-harness.ts](src/harness/mock-harness.ts)
- [src/index.ts](src/index.ts)
- [src/processes/process-registry.ts](src/processes/process-registry.ts)
- [src/resolution/protocols/shared-core.md](src/resolution/protocols/shared-core.md)
- [src/security/security-posture.ts](src/security/security-posture.ts)
- [src/tools/primitives.ts](src/tools/primitives.ts)
- [src/wiring.ts](src/wiring.ts)
- [test/agent-tools.test.ts](test/agent-tools.test.ts)
- [test/background-exec-broker.test.ts](test/background-exec-broker.test.ts)
- [test/config.test.ts](test/config.test.ts)
- [test/harness-shared.test.ts](test/harness-shared.test.ts)
- [test/orchestrator.test.ts](test/orchestrator.test.ts)
- [test/secret-schema-drift.test.ts](test/secret-schema-drift.test.ts)
- [test/security-posture.test.ts](test/security-posture.test.ts)

</details>



This page defines codebase-specific terms, jargon, and domain concepts used within the QM repository. It serves as a technical reference for onboarding engineers to understand the implementation details, system boundaries, and data flow associated with these terms.

## Core Concepts

### Headless Core
The central Node.js application that serves as the execution engine of QM. It is "headless" because it provides no direct user interface, instead exposing a Fastify-based HTTP API for plugins (such as Slack and Web UI) and managing the agent orchestrator lifecycle [src/index.ts:12-39](). It coordinates identity, policy enforcement, scheduling, and agent execution.

### Harness
A model-agnostic abstraction layer that allows different LLM clients and execution runtimes to drive the QM core [src/config.ts:43](). Supported harnesses include `pi`, `opencode`, `codex`, and `claude` [src/config.ts:43](). The harness handles specific prompt formatting, context compaction, and tool-calling conventions of the underlying model providers [src/harness/mock-harness.ts:81-93]().

### Scope
The primary isolation boundary in QM. Every interaction, file, memory record, and sandbox is associated with a `ScopeId` [src/wiring.ts:89](). Scopes can be personal (associated with an individual user), tied to a channel, or scoped to an entire organization.
*   **Implementation:** Scopes are resolved for every execution turn to ensure that the agent operates strictly within authorized permissions and data boundaries [src/core/orchestrator.ts:12]().

### Turn
A single discrete exchange in a conversation where the agent receives input, optionally executes tools inside an isolated sandbox, and produces a structured response [test/orchestrator.test.ts:82-92](). The orchestrator manages the turn lifecycle, encompassing security screening, approval gating, tool dispatch, and memory capture [src/core/orchestrator.ts:84]().

### Tape
The immutable, append-only event log representing the history of a session (including user inputs, assistant thoughts, tool calls, tool results, and system entries) [src/core/orchestrator.ts:119](). Tape projection and folding mechanisms transform this raw event sequence into clean model contexts [src/harness/tape-fold.ts:109-110]().

### Reach
The cross-scope visibility and messaging subsystem (`src/resolution/scope-reach.ts`) that governs whether an agent or user can interact with assets, channels, or threads across different scope boundaries [src/core/orchestrator.ts:27-28]().

### Wake
The background trigger mechanism that awakens dormant agent sessions, crons, or background monitors via scheduled events or inbound webhooks [src/wiring.ts:128]().

Sources: [src/index.ts:12-39](), [src/config.ts:43](), [src/wiring.ts:89](), [src/core/orchestrator.ts:12](), [test/orchestrator.test.ts:82-92](), [src/harness/tape-fold.ts:109-110](), [src/resolution/scope-reach.ts:1-10]()

## Security & Governance

### Security Posture
A global or scope-level configuration governing agent autonomy and verification strictness [src/config.ts:44]().
*   **Strict:** Requires explicit human approval for all tool invocations [src/harness/mock-harness.ts:159-168]().
*   **Auto:** Automatically screens external data and tool results via an intermediate classifier before returning them to the model [src/security/security-posture.ts:82-92]().
*   **Dangerous:** Disables content screening and tool call pauses, relying solely on static command policies [src/security/security-posture.ts:1-25]().

### Command Policy
A set of deterministic matching rules evaluated against shell commands prior to execution in any sandbox environment [src/policy/command-policy.ts:1-20](). It intercepts potentially destructive commands (e.g., recursive deletes) even when operating under relaxed security postures [src/core/orchestrator.ts:2]().

### Capability Token
A short-lived, cryptographically signed token used to securely authorize distinct actions—such as accessing published applications, authenticating agent-authored webhooks, or authorizing egress proxy requests [src/core/orchestrator.ts:70-78]().

Sources: [src/config.ts:44](), [src/security/security-posture.ts:82-92](), [src/policy/command-policy.ts:1-20](), [src/core/orchestrator.ts:2](), [src/core/orchestrator.ts:70-78]()

## Loops, Delivery & Deployment

### Loop
An autonomous background agent loop (`src/loops/`) that executes scheduled or event-driven tasks, reviews items in an item ledger, and coordinates multi-step workflows without requiring immediate synchronous user input [src/wiring.ts:103-113]().

### Ship Gate
A governance checkpoint (`src/loops/ship-grant-store.ts`) that evaluates whether an agent-produced artifact, deployment, or output meets defined success criteria before it can be shipped or published to production [src/wiring.ts:112]().

### Deployment Layer
A bundled overlay of organization-specific configuration, protocol definitions, skills, and tools applied on top of the generic QM core [src/tools/primitives.ts:5](). Materialized and verified via the CLI before being deployed to the core API [src/config.ts:119]().

### Chassis
The shared plugin runtime (`plugins/chassis`) providing common HTTP helpers, routing wrappers, core client integrations, and security quarantine mechanisms used across all secondary UI and service plugins [src/api/deps.ts:1-70]().

Sources: [src/wiring.ts:103-113](), [src/tools/primitives.ts:5](), [src/config.ts:119](), [src/api/deps.ts:1-70]()

## System Components Mapping

### Natural Language to Code Entity Mapping (Deployment & Configuration)

This diagram maps deployment and configuration concepts to their underlying codebase structures.

"Deployment Configuration Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Deployment Config"]
        B["Hosting Target"]
        C["Deployment Layer"]
    end

    subgraph "Code Entity Space"
        A1["cli/src/secrets.ts: SecretSpec"]
        B1["src/config.ts: Config"]
        C1["src/deploy/deploy-service.ts: DeployService"]
    end

    A --> A1
    B --> B1
    C --> C1
    
    A1 --"validates"--> B1
    B1 --"drives"--> C1
```
Sources: [cli/src/secrets.ts:19-27](), [src/config.ts:33-177](), [src/deploy/deploy-service.ts:1-41]()

### Natural Language to Code Entity Mapping (Runtime Architecture)

This diagram bridges architectural runtime components to their precise module implementations.

"Runtime Architecture Mapping"
```mermaid
graph LR
    subgraph "Conceptual Component"
        Core["Headless Core"]
        Orchestrator["Agent Orchestrator"]
        Tools["Agent Tools"]
    end

    subgraph "Implementation Entity"
        CoreSvc["src/index.ts: buildApp"]
        OrcSvc["src/core/orchestrator.ts: Orchestrator"]
        ToolPrim["src/tools/primitives.ts: ToolContext"]
    end

    Core --> CoreSvc
    Orchestrator --> OrcSvc
    Tools --> ToolPrim
```
Sources: [src/index.ts:14](), [src/core/orchestrator.ts:159](), [src/tools/primitives.ts:179]()

## Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Durable by Default** | The architectural mandate that all state requiring longevity must be persisted in Postgres rather than ephemeral process memory. | [src/config.ts:39-40]() |
| **Socket Mode** | A persistent WebSocket connection method used by the Slack plugin to operate behind firewalls without public ingress endpoints. | [src/index.ts:73-91]() |
| **PI** | The primary coding agent harness used for general reasoning and tool execution. | [src/config.ts:43]() |
| **Codex** | A specialized harness integration for handling code-heavy model workflows. | [src/config.ts:43]() |
| **Org Slug** | The canonical lowercase identifier representing an organization namespace. | [src/config.ts:38]() |
| **Shadow Rollout** | An execution mode where security classification or proxy decisions are evaluated and logged without actively blocking requests. | [src/config.ts:154-159]() |

Sources: [src/config.ts:38-43](), [src/config.ts:154-159](), [src/index.ts:73-91]()