# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)

</details>



HumanLayer (codename RIPTIDE) is a monorepo containing a comprehensive platform for running coding agents (Claude Code, Codex, OpenCode, Pi) on user machines while enabling teams to steer them from a centralized workspace via tasks, sessions, plans, and reviews [README.md:1-4](). The repository integrates desktop applications, web interfaces, background daemons, and cloud synchronization engines into a cohesive ecosystem [README.md:3-23]().

This document provides a high-level summary of the monorepo organization, core concepts, system architecture, and setup procedures. For detailed explorations, refer to the designated child pages.

### HumanLayer RIPTIDE Monorepo Architecture

```mermaid
graph TB
    subgraph "Natural Language Space"
        User["Team Steering & Oversight"]
        Agents["Coding Agents (Claude Code, Codex, OpenCode, Pi)"]
    end

    subgraph "Code Entity Space - apps/"
        UI["riptide-ui / riptide-cloud<br/>apps/riptide-ui/"]
        API["riptide-api<br/>apps/riptide-api/"]
        Daemon["riptide-daemon<br/>apps/riptide-daemon/"]
        Proxy["riptide-electric-proxy<br/>apps/riptide-electric-proxy/"]
    end

    subgraph "Code Entity Space - contracts/ & packages/"
        APIContract["riptide-api-contract<br/>contracts/riptide-api-contract/"]
        DBPkg["packages/db<br/>packages/db/"]
        SyncPkg["packages/sync<br/>packages/sync/"]
    end

    User -->|Steers via UI| UI
    UI -->|oRPC / TanStack DB| API
    API -->|Postgres Sync via Electric| Proxy
    Proxy -->|Syncs state| Daemon
    Daemon -->|Spawns agent runtime| Agents
    API --- APIContract
    API --- DBPkg
    Daemon --- DBPkg
```

Sources: [README.md:1-24](), [AGENTS.md:5-35]()

---

## 1.1. Key Concepts

The domain model revolves around structured agent execution and human oversight. Key primitives include tasks, sessions, artifacts, approvals, hosts, daemons, projects/workspaces, worktrees, and the Research-Plan-Implement (RPI) workflow [README.md:1-20](). 

For a complete breakdown of the domain model and human-in-the-loop oversight mechanisms, see [Key Concepts](#1.1).

Sources: [README.md:1-20](), [AGENTS.md:13-22]()

---

## 1.2. System Architecture

The end-to-end architecture connects `apps/riptide-ui` (web and desktop shells via Electron and Tauri), `apps/riptide-api` (built with oRPC and Hono), `apps/riptide-daemon` running on each host, Electric SQL synchronization via `apps/riptide-electric-proxy`, and a Postgres database managed with Drizzle ORM [README.md:9-16]().

For detailed service topologies and communication flows, see [System Architecture](#1.2).

### Monorepo Layout and Data Flow

```mermaid
graph LR
    subgraph "Workspaces"
        Apps["apps/<br/>riptide-ui, riptide-daemon, riptide-api"]
        Contracts["contracts/<br/>riptide-api-contract, riptide-electron-rpc"]
        Packages["packages/<br/>db, sync, ai, ui, logger, test-fixtures"]
    end

    Apps --> Contracts
    Apps --> Packages
```

Sources: [README.md:9-24](), [AGENTS.md:5-35]()

---

## 1.3. Getting Started

Local development requires [Bun](https://bun.sh) and Docker, with optional Rust support for building `apps/riptide-native` [README.md:27-30](). Standard initialization involves running `bun install`, copying `.env.example` to `.env`, and executing typechecks and tests [README.md:30-34](). The `apps/devstack` tool orchestrates running the entire local stack per worktree [README.md:21]().

For step-by-step setup instructions and quality check commands, see [Getting Started](#1.3).

Sources: [README.md:25-37](), [AGENTS.md:36-88]()

---

## 1.4. Monorepo Layout and Tooling

Managed via Turborepo and Bun workspaces, the repository is partitioned into `apps/`, `packages/`, `contracts/`, and `tools/` [README.md:5-24](). Code quality is governed by `oxlint` and `oxfmt` configurations, alongside shared TypeScript and Vitest packages [AGENTS.md:47-53]().

For complete details on workspace scripts, lint rules, and configuration packages, see [Monorepo Layout and Tooling](#1.4).

Sources: [README.md:5-24](), [AGENTS.md:5-35]()

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/context-shards/auto-advance.md](.agents/context-shards/auto-advance.md)
- [README.md](README.md)

</details>



This page defines the core domain model and architectural concepts used throughout the HumanLayer (codename RIPTIDE) monorepo [README.md:1-4](). Understanding these concepts is essential for working with the system, as they form the foundation for how tasks, coding agent sessions, daemons, approvals, and workflows are coordinated across user machines and the backend API.

---

## Core Domain Model

The HumanLayer system models software development as a structured collaboration between human engineers and autonomous coding agents (such as Claude Code, Codex, OpenCode, and Pi) [README.md:3](). The core domain model links tasks, sessions, artifacts, and execution environments together.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["Human Engineer"]
        TaskDesc["Task Description & Requirements"]
    end

    subgraph "Code Entity Space"
        Task["tasks Table / Drizzle Schema"]
        Session["sessions Table / Daemon Process"]
        Artifact["artifacts Table / Frontmatter Types"]
        Worktree["Git Worktree / worktree_timing"]
    end
    
    User -->|"creates"| TaskDesc
    TaskDesc -->|"initializes"| Task
    Task -->|"spawns"| Session
    Session -->|"produces"| Artifact
    Task -->|"configures"| Worktree
    Worktree -->|"isolates"| Session
```

**Sources:** [README.md:1-4](), [.agents/context-shards/auto-advance.md:1-76]()

### Tasks, Projects, and Workspaces
* **Tasks**: The central unit of tracking in HumanLayer. Tasks contain configuration defaults, workflow bindings, and link multiple execution sessions together.
* **Projects / Workspaces**: Repositories or workspace directories where tasks are executed. They provide the git context for worktrees and agent execution.

### Sessions
A **session** represents a single execution run of an AI coding agent managed by `apps/riptide-daemon` [README.md:11](). Sessions track state transitions (such as `ready_for_input`, running, completed), capture conversation logs, and handle tool execution requests.

### Artifacts
**Artifacts** are structured outputs produced during agent execution (e.g., research notes, design docs, implementation plans). Artifacts use frontmatter `type` fields that allow downstream automation to recognize completion and trigger auto-advance workflows [.agents/context-shards/auto-advance.md:67-70]().

### Hosts and Daemons
* **Hosts**: Physical or virtual machines where user code resides.
* **Daemons**: The `apps/riptide-daemon` service running on each host [README.md:11](). The daemon manages agent process lifecycles, subscriptions, tool extensions, and syncs state via Electric SQL [README.md:14]().

### Worktrees and Worktree Timing
Git worktrees provide branch isolation for agent operations. The `worktree_timing` configuration on tasks dictates when worktrees are provisioned [.agents/context-shards/auto-advance.md:44-51]():
* `later`: Keep the default `Plan -> Worktree` behavior and launch setup scripts [.agents/context-shards/auto-advance.md:46]().
* `now`: The worktree already exists, routing directly from `Plan -> Implementation` [.agents/context-shards/auto-advance.md:47]().
* `never`: No worktree is created, routing directly from `Plan -> Implementation` [.agents/context-shards/auto-advance.md:48]().

**Sources:** [.agents/context-shards/auto-advance.md:1-76](), [README.md:3-14]()

---

## The RPI (Research-Plan-Implement) Workflow

The Research-Plan-Implement (RPI) workflow breaks down engineering tasks into rigorous, auditable phases handled by specialized agent skills [README.md:19](). 

### Auto-Advance Engine

When a session reaches `ready_for_input` and produces a valid artifact or next-step suggestion, the auto-advance engine evaluates whether to automatically trigger the next session in the workflow [.agents/context-shards/auto-advance.md:3](). 

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        AgentOutput["Agent Completes Phase<br/>(e.g., Research / Plan)"]
    end

    subgraph "Code Entity Space"
        ReadyState["Session ready_for_input"]
        Engine["apps/riptide-api/src/orpc/daemon/sessions/check-auto-advance.ts"]
        TransitionTable["Transition Table & Flags"]
        DedupCheck["Dedup Session Check"]
        LaunchNext["Launch Next RPI Session"]
    end
    
    AgentOutput --> ReadyState
    ReadyState --> Engine
    Engine --> TransitionTable
    TransitionTable --> DedupCheck
    DedupCheck -->|"No duplicate exists"| LaunchNext
```

### Transition Table
The backend engine (`check-auto-advance.ts`) evaluates task settings, user overrides, and source labels against a strict transition table [.agents/context-shards/auto-advance.md:7-39]():

| Flag | Source Label | Default Destination | Skill |
| --- | --- | --- | --- |
| `auto_advance_questions_to_research` | `rpi:research-questions` | `rpi:research` | `rpi:create-research` |
| `auto_advance_research_to_design` | `rpi:research` | `rpi:design` | `rpi:create-design-discussion` |
| `auto_advance_plan_to_worktree` | `rpi:plan` | `rpi:worktree-setup` | `rpi:setup-worktree` |
| `auto_advance_worktree_to_implementation` | `rpi:worktree-setup` | `rpi:implementation` | `rpi:implement-plan` |
| `auto_advance_implementation_to_pr` | `rpi:implementation` | `rpi:describe-pr` | `rpi:describe-pr` |

**Sources:** [.agents/context-shards/auto-advance.md:1-41]()

---

## Human-in-the-Loop Oversight

HumanLayer's core design philosophy is to keep humans firmly in control of autonomous agents through **deterministic approval gates** [README.md:3](). 

### Oversight Mechanisms
1. **Tool Permission Interception**: Dangerous or sensitive tool executions (e.g., shell commands, file deletions) intercept agent execution and require explicit human sign-off via UI approval surfaces.
2. **Session Pausing**: When an agent requires clarification or approval, the session status transitions to waiting states, notifying the user via desktop shells or the web app (`apps/riptide-ui`) [README.md:9]().
3. **Task and User Settings**: Granular settings stored in `tasks` and `task_user_settings` allow teams to configure which transitions require manual review versus automatic advancement [.agents/context-shards/auto-advance.md:11]().

**Sources:** [README.md:3-9](), [.agents/context-shards/auto-advance.md:11-19]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [Caddyfile](Caddyfile)
- [README.md](README.md)

</details>



## Purpose and Scope

This document presents the end-to-end system architecture of HumanLayer (codename RIPTIDE). It covers the integration and communication pathways between the frontend shells (`riptide-ui`, desktop shells `riptide-electron` and `riptide-native`), the backend API (`riptide-api`), the host-level agent daemon (`riptide-daemon`), the Electric SQL sync engine via `riptide-electric-proxy`, PostgreSQL with Drizzle ORM, and the shared type contracts (`riptide-api-contract`, `riptide-electron-rpc`).

---

## End-to-End System Architecture

RIPTIDE is structured as a Turborepo/Bun monorepo where client applications communicate with APIs via oRPC contracts, synchronize state in real-time through Electric SQL, and execute coding agent workloads locally on each host via dedicated daemons.

### End-to-End Component Topology

```mermaid
graph TB
    subgraph ClientShells["Client Shells & Apps"]
        UI["apps/riptide-ui<br/>TanStack Router + TanStack DB"]
        Electron["apps/riptide-electron<br/>Electron Main + Renderer"]
        Tauri["apps/riptide-native<br/>Tauri Wrapper"]
        Cloud["apps/riptide-cloud<br/>Admin Web App"]
    end

    subgraph SyncAndAPI["API & Sync Layer"]
        API["apps/riptide-api<br/>oRPC + Hono App"]
        Proxy["apps/riptide-electric-proxy<br/>Hono Auth Proxy for Electric SQL"]
        Electric["Electric SQL<br/>Postgres-based Sync Engine"]
    end

    subgraph Storage["Persistence Layer"]
        DB["packages/db<br/>Drizzle ORM + PostgreSQL"]
    end

    subgraph HostDaemons["Host-Level Daemons"]
        Daemon["apps/riptide-daemon<br/>Bun + TS Agent Orchestrator"]
        Agents["Coding Agents<br/>Claude Code / OpenCode / Pi"]
    end

    UI -->|"oRPC / HTTP"| API
    Cloud -->|"oRPC / HTTP"| API
    UI -->|"Electric Shape Sync"| Proxy
    Proxy --> Electric
    Electric --> DB
    API --> DB
    Daemon -->|"Sync via Electric Proxy"| Proxy
    Daemon -->|"Spawns & Monitors"| Agents
    Electron --> UI
    Tauri --> UI
```

**Sources:** [CLAUDE.md:8-25](), [README.md:9-24]()

---

## Component Breakdown and Data Flow

The architecture decouples client interactions, state synchronization, backend business logic, and host execution. Below is a detailed mapping of the primary runtime components, their implementation directories, and their responsibilities.

### Runtime Component Map

| System Component | Monorepo Path | Role & Implementation Technology |
|------------------|---------------|----------------------------------|
| `riptide-ui` | `apps/riptide-ui` | Primary user interface built with TanStack Router, TanStack DB, and oRPC client. |
| `riptide-cloud` | `apps/riptide-cloud` | Organization, invitation, and settings admin web app (Vite + React). |
| `riptide-api` | `apps/riptide-api` | Core backend API server using Hono and oRPC with WorkOS auth. |
| `riptide-electric-proxy` | `apps/riptide-electric-proxy` | Hono authorization proxy managing Electric SQL sync shapes. |
| `riptide-daemon` | `apps/riptide-daemon` | Host-level Bun daemon orchestrating coding agent subprocesses (Claude Code, etc.). |
| `packages/db` | `packages/db` | Isomorphic Drizzle ORM PostgreSQL database schemas and migrations. |

**Sources:** [CLAUDE.md:14-21](), [README.md:13-16]()

### Data Flow and Code Entity Mapping

The following diagram illustrates how requests and state synchronization flow between the user interface, the API, the sync proxy, the daemon, and the underlying database.

```mermaid
graph LR
    subgraph CodeSpace["Code Entities & Runtime Flows"]
        UIApp["apps/riptide-ui"] -->|"mutationCall()"| ApiApp["apps/riptide-api"]
        ApiApp -->|"Drizzle ORM"| Database["packages/db"]
        Database -->|"PostgreSQL WAL"| ElectricProxy["apps/riptide-electric-proxy"]
        ElectricProxy -->|"Shape Stream"| TanStackDB["packages/sync & riptide-ui"]
        DaemonApp["apps/riptide-daemon"] -->|"Agent Event"| ApiApp
        DaemonApp -->|"Reads Tasks"| ElectricProxy
    end
```

**Sources:** [CLAUDE.md:14-21](), [README.md:13-16]()

---

## Sync & Persistence Layer

State persistence and real-time synchronization rely on a combination of PostgreSQL, Drizzle ORM, Electric SQL, and an authorization proxy.

### Database & Sync Subsystems
- **`packages/db`**: Defines the single source of truth for database tables using Drizzle ORM [CLAUDE.md:29](). Schemas are isomorphic and consumed by both backend services and frontend sync layers.
- **Electric SQL & `riptide-electric-proxy`**: Electric SQL syncs subsets of PostgreSQL tables ("shapes") directly to clients [README.md:14](). `apps/riptide-electric-proxy` acts as a Hono-based authorization proxy enforcing tenant boundaries and access control before streaming data to `apps/riptide-ui` and `apps/riptide-daemon` [CLAUDE.md:16-17]().

**Sources:** [CLAUDE.md:16-29](), [README.md:14]()

---

## Contracts & Communication

Type safety across network boundaries is enforced through shared contract packages.

### Communication Channels
- **oRPC Contracts (`contracts/riptide-api-contract`)**: Contains two exported contract hierarchies—the API contract (called by `riptide-ui`) and the Daemon contract (called by `riptide-daemon`) [CLAUDE.md:23-24](). OpenAPI-compatible routes are auto-generated from these schemas.
- **Effect RPC (`contracts/riptide-electron-rpc`)**: Defines Effect RPC contracts and transport protocols shared between the Electron main process and the renderer [CLAUDE.md:25]().

**Sources:** [CLAUDE.md:23-25]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/test-it-locally/SKILL.md](.claude/skills/test-it-locally/SKILL.md)
- [.claude/skills/test-it-locally/references/devstack.md](.claude/skills/test-it-locally/references/devstack.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



## Purpose and Scope

This page outlines the local development setup and bootstrap procedures for the HumanLayer (codename RIPTIDE) monorepo. It details the required runtime environment (Bun, Docker, and Rust), dependency installation, environment configuration, code quality checks, test suites, and how to orchestrate a fully isolated multi-service local stack using the `devstack` utility.

For a high-level view of the overall monorepo architecture, refer to [System Architecture](). For domain concepts and terminology, see [Key Concepts]().

---

## Prerequisites

Local development on the RIPTIDE monorepo requires three core toolchains installed on your host machine:

1. **Bun**: The primary JavaScript runtime, package manager, and test runner. Never use `npm`, `pnpm`, or `yarn`.
2. **Docker**: Used to run containerized backing services including PostgreSQL, Electric SQL sync proxy, and supporting infrastructure.
3. **Rust**: Required specifically when compiling or testing native Tauri desktop shells (`apps/riptide-native`).

**Sources:**
- [CONTRIBUTING.md:5-15]()

---

## Initial Setup and Environment Configuration

Clone the repository and run the standard bootstrap sequence to install workspace dependencies and initialize local environment variables.

### 1. Install Dependencies

```bash
bun install
```

### 2. Configure Environment Variables

Copy the provided environment template to establish your local `.env` configuration file:

```bash
cp .env.example .env
```

The `.env` file supplies necessary configuration parameters for local authentication (WorkOS), database connectors, and test user credentials used by local automation and verification scripts.

**Initial Setup Flow**

```mermaid
graph TB
    Start["Clone Monorepo"] --> Install["bun install"]
    Install --> CopyEnv["cp .env.example .env"]
    CopyEnv --> CheckDocker["Verify Docker Daemon Running"]
    CheckDocker --> Ready["Ready for Checks & Devstack"]
```

**Sources:**
- [CONTRIBUTING.md:5-15]()
- [.claude/skills/test-it-locally/SKILL.md:50-59]()

---

## Quality Gates and Test Commands

The monorepo enforces rigorous static analysis, type checking, and testing standards. Pull requests and local commits must pass the primary CI validation commands:

| Command | Description |
|---|---|
| `bun --bun run typecheck` | Executes TypeScript type checking across all workspace packages. |
| `bun --bun run quality` | Runs `oxlint` and `oxfmt` checks (`bun run quality:fix` can auto-fix formatting and lint issues) [CONTRIBUTING.md:22](). |
| `bun run test` | Executes standard unit test suites. |
| `bun run test:local:services` | Runs integration tests requiring backing containers (Postgres, Electric, Redis) in Docker [CONTRIBUTING.md:24](). |

All tests are designed to execute without requiring external production credentials or live API keys [CONTRIBUTING.md:27]().

**Sources:**
- [CONTRIBUTING.md:16-28]()

---

## Running the Stack with Devstack

RIPTIDE provides a `devstack` orchestrator (`apps/devstack`) that assigns each Git worktree its own isolated containers, ports, routes, generated environment block, and seed data.

### Inspecting and Syncing Devstack State

Check the current worktree's stack status:

```bash
bun --bun run devstack status
bun --bun run devstack status --json
```

If backing containers or database state need initialization or synchronization, run the compose and seed command:

```bash
bun --bun run devstack sync --compose --seed
```

**Devstack Service Architecture**

```mermaid
graph TB
    subgraph HostNetwork["Host Network / Caddy"]
        Caddy["devstack-caddy<br/>(Port 2019 / Proxy)"]
    end

    subgraph WorktreeStack["Isolated Worktree Stack"]
        UI["riptide-ui / Cloud App"]
        API["riptide-api (Hono + oRPC)"]
        Daemon["riptide-daemon"]
        Proxy["riptide-electric-proxy"]
        Postgres["Postgres DB & Electric Sync"]
    end

    Caddy -->|Routes / UI / API| UI
    Caddy -->|Routes / API| API
    UI --> API
    API --> Proxy
    Proxy --> Postgres
    Daemon --> Postgres
```

### Launching Application Services

Once the stack containers are synced and healthy, start the application processes (API, daemon, Electric proxy, UI, and Caddy) via `riptide`:

```bash
bun --bun run riptide
```

For isolated terminal multiplexing (e.g. within an agent or background worker context), launch the runtime inside a dedicated `tmux` session, unsetting parent daemon identities to preserve local stack scoping:

```bash
STACK_ID="$(bun --bun run devstack status --json | jq -r '.id')" && \
TMUX_SESSION="riptide-$STACK_ID" && \
tmux new-session -d -s "$TMUX_SESSION" -c "$PWD" \
  "env -u DAEMON_IDENTITY -u RIPTIDE_DAEMON_EXPECTED_IDENTITY bun --bun run riptide" && \
tmux attach -t "$TMUX_SESSION"
```

To test the native desktop shell wrapper instead of the web UI, invoke the native build target:

```bash
bun --bun run riptide:native
```

**Sources:**
- [.claude/skills/test-it-locally/SKILL.md:10-44]()
- [.claude/skills/test-it-locally/references/devstack.md:1-82]()

---

# Page: Monorepo Layout and Tooling

# Monorepo Layout and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.oxfmtrc.jsonc](.oxfmtrc.jsonc)
- [.oxlintrc.jsonc](.oxlintrc.jsonc)
- [CLAUDE.md](CLAUDE.md)
- [Makefile](Makefile)

</details>



This page documents the structural layout and developer tooling of the HumanLayer (RIPTIDE) monorepo. The repository relies on Turborepo for task orchestration and workspace caching, powered by Bun as the package manager and runtime [CLAUDE.md:3](). Code quality and formatting are enforced via `oxlint` [CLAUDE.md:47]() and `oxfmt` [.oxfmtrc.jsonc:1](), complemented by specialized type-aware rules and anti-slop plugins.

---

## Workspace Layout and Topologies

The monorepo organizes its code into three primary top-level directories: `apps/`, `contracts/`, and `packages/` [CLAUDE.md:6-35](). 

*   `apps/`: Top-level user-facing applications, daemons, CLIs, and server-side components (e.g., `@humanlayer/riptide-api`, `@humanlayer/riptide-daemon`, `@humanlayer/riptide-ui`, and `@humanlayer/cli`) [CLAUDE.md:8-21]().
*   `contracts/`: Isomorphic oRPC contracts defining inputs and outputs for API and IPC methods, used to auto-generate OpenAPI-compatible routes and type-safe clients [CLAUDE.md:23-25]().
*   `packages/`: Shared libraries and configuration modules consumed across applications, such as database schemas (`@humanlayer/db`), AI integrations (`@humanlayer/ai`), logger utilities (`@humanlayer/logger`), and build/lint configurations [CLAUDE.md:27-35]().

```mermaid
graph TD
    Root["Monorepo Root"] --> Apps["apps/"]
    Root --> Contracts["contracts/"]
    Root --> Packages["packages/"]

    Apps --> RiptideAPI["apps/riptide-api"]
    Apps --> RiptideDaemon["apps/riptide-daemon"]
    Apps --> RiptideUI["apps/riptide-ui"]
    Apps --> CLI["apps/cli"]

    Contracts --> APIContract["contracts/riptide-api-contract"]
    Contracts --> ElectronRPC["contracts/riptide-electron-rpc"]

    Packages --> DB["packages/db"]
    Packages --> AI["packages/ai"]
    Packages --> Logger["packages/logger"]
    Packages --> UI["packages/ui"]

    RiptideAPI --> APIContract
    RiptideUI --> APIContract
    RiptideDaemon --> APIContract
    RiptideAPI --> DB
    RiptideUI --> UI
```
*Sources: [CLAUDE.md:5-35]*

---

## Bun Scripts and Turborepo Orchestration

Task execution, building, and validation across workspaces are managed through Turborepo configured in the root package scripts. Developers interact with the monorepo via `bun` commands [CLAUDE.md:43-60]().

*   `bun run typecheck`: Runs TypeScript type verification across all workspaces [CLAUDE.md:44](). Individual packages can be targeted using Turborepo's `--filter` flag, such as `bun --bun run typecheck --filter @humanlayer/riptide-api` [CLAUDE.md:39,45]().
*   `bun --bun run quality`: Executes code linting and formatting verification via `oxlint` and `oxfmt` [CLAUDE.md:47-50]().
*   `bun --bun run check`: Executes both typechecking and quality verification concurrently [CLAUDE.md:53]().
*   `bun run test`: Runs default test suites [CLAUDE.md:56]().
*   `bun run test:ci`: Executes the full verbose test flow utilized in CI environments [CLAUDE.md:58-60]().

*Sources: [CLAUDE.md:3-60](), [Makefile:27-31]*

---

## Formatter Configuration (`oxfmt`)

Formatting rules are governed by `.oxfmtrc.jsonc`, carrying forward standards such as tab indentation, single quotes, and explicit print widths [.oxfmtrc.jsonc:1-9](). 

Key formatting parameters include:
*   `printWidth`: `120` [.oxfmtrc.jsonc:5]()
*   `tabWidth`: `4` [.oxfmtrc.jsonc:6]()
*   `useTabs`: `true` [.oxfmtrc.jsonc:7]()
*   `singleQuote`: `true` [.oxfmtrc.jsonc:8]()
*   `semi`: `false` (semicolons omitted unless required) [.oxfmtrc.jsonc:9]()
*   `sortImports`: `true` (replaces automatic import organization assists) [.oxfmtrc.jsonc:10-11]()

Generated outputs, stories, and template files are excluded from formatting via `ignorePatterns` [.oxfmtrc.jsonc:15-21]().

*Sources: [.oxfmtrc.jsonc:1-22]*

---

## Linter Configuration and Anti-Slop Rules (`oxlint`)

The linter configuration in `.oxlintrc.jsonc` enforces correctness, Effect-TS programming standards, and domain-specific anti-slop rules [._oxlintrc.jsonc:1-146](). It leverages type-aware linting (`options.typeAware: true`) [.oxlintrc.jsonc:4-5]() alongside native and custom JavaScript plugins (`anti-slop` and `automation`) [.oxlintrc.jsonc:13-16]().

```mermaid
graph TD
    SourceCode["Source Code (*.ts, *.tsx)"] --> Oxlint["oxlint Engine"]
    
    Oxlint --> TypeAware["TypeScript Type Information"]
    Oxlint --> CorePlugins["Plugins: typescript, react, vitest, oxc"]
    Oxlint --> EffectPlugins["Effect-TS Rules (effecttsgo/*)"]
    Oxlint --> CustomPlugins["Custom Plugins: anti-slop, automation"]

    CustomPlugins --> MaxTernary["anti-slop/max-ternary-depth"]
    CustomPlugins --> NoObjectParams["anti-slop/no-object-parameters"]
    
    EffectPlugins --> EffectErrors["effecttsgo/missing-effect-error"]
    EffectPlugins --> EffectCtx["effecttsgo/missing-effect-context"]
    
    CorePlugins --> ExplicitAny["typescript/no-explicit-any (error)"]
    CorePlugins --> FloatingPromises["typescript/no-floating-promises (error)"]
```
*Sources: [.oxlintrc.jsonc:1-146]*

### Key Enforcement Rules
*   **Barrel Files**: `oxc/no-barrel-file` is set to `"error"` to prevent indirect module re-export sprawl [.oxlintrc.jsonc:41-42]().
*   **Type Strictness**: `typescript/no-explicit-any` and `typescript/no-non-null-assertion` enforce strict typing across production code paths [.oxlintrc.jsonc:47,72]().
*   **Promise Safety**: `typescript/no-floating-promises` enforces promise handling while allowing safe UI navigation calls (`navigate`) via local allowlists [.oxlintrc.jsonc:48-54]().
*   **Anti-Slop Constraints**: 
    *   `anti-slop/max-ternary-depth`: Restricted to a maximum depth of `2` [.oxlintrc.jsonc:76]().
    *   `anti-slop/no-chained-type-assertions`: Prohibited [.oxlintrc.jsonc:77]().
    *   `anti-slop/no-object-parameters`: Enforces clean signature designs [.oxlintrc.jsonc:80]().
*   **Effect-TS Correctness**: A comprehensive set of rules from `@effect/tsgo` (e.g., `effecttsgo/floating-effect`, `effecttsgo/missing-effect-context`, `effecttsgo/process-env-in-effect`) enforce proper Effect service composition and context propagation [.oxlintrc.jsonc:84-142]().

*Sources: [.oxlintrc.jsonc:1-146]*

---

## Command Conventions and Context Efficiency

When executing quality and check commands in local development or inside coding agent workflows, context window efficiency is paramount. 

Running raw linter commands like `bun run lint` dumps thousands of rule warnings (`no-explicit-any` / `no-non-null-assertion`), flooding context windows [CLAUDE.md:62-70](). Instead, tooling wrappers are provided:

```bash
# Context-efficient check: runs oxlint --quiet inside a silent wrapper
bun --bun run quality

# Typecheck and quality together
bun --bun run check
```

The quality wrapper suppresses warning output on success, reporting a clean confirmation message and surfacing output strictly on failure [CLAUDE.md:47-51]().

*Sources: [CLAUDE.md:42-71](), [Makefile:27-31]*

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)

</details>



This page provides a high-level overview of the main runtime components in the HumanLayer (RIPTIDE) architecture: the Hono/oRPC API service, the host daemon, the web UI, desktop shells (Electron and Tauri), CLI tools, and the cloud admin application. It explains their roles and how they communicate across machines and client environments.

For deep technical details, see the child pages:
- [Riptide API (oRPC + Hono)](#2.1)
- [Riptide Daemon](#2.2)
- [Riptide UI](#2.3)
- [Desktop Shells (Electron and Tauri)](#2.4)
- [CLI Tools](#2.5)
- [Riptide Cloud Admin App](#2.6)

---

## Component Architecture Overview

```mermaid
graph TB
    subgraph ClientSpace["Client Applications"]
        UI["AppLayout<br/>apps/riptide-ui"]
        Cloud["CloudAdminApp<br/>apps/riptide-cloud"]
        Native["TauriWrapper<br/>apps/riptide-native"]
        Electron["ElectronMain<br/>apps/riptide-electron"]
    end

    subgraph EdgeProxy["Sync & Proxy"]
        Proxy["ElectricProxy<br/>apps/riptide-electric-proxy"]
    end

    subgraph CoreBackend["Backend Services"]
        API["ApiBootstrap<br/>apps/riptide-api/src/app.ts"]
        Daemon["DaemonRunner<br/>apps/riptide-daemon"]
    end

    subgraph CLIApps["CLI & Tooling"]
        CLI["HumanLayerCLI<br/>apps/cli"]
        LinearCLI["LinearCLI<br/>apps/linear-cli"]
    end

    UI -->|"oRPC Client"| API
    Cloud -->|"Electric SQL Sync"| Proxy
    Native --> UI
    Electron -->|"Effect RPC"| UI
    Proxy --> API
    Daemon -->|"Daemon Contract"| API
    CLI -->|"Daemon / API"| Daemon
    LinearCLI --> CLI

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

**Figure 2.1:** High-level topology of RIPTIDE runtime components, mapping client entrypoints, synchronization boundaries, and core backend services.

Sources: [README.md:9-20](), [CLAUdes.md:8-25]()

---

## 2.1 Riptide API (oRPC + Hono)

`apps/riptide-api` serves as the primary backend orchestration hub built with Hono and oRPC [README.md:13](). It bootstraps via `app.ts`, exposing structured routers split into separate API-side and daemon-side contract hierarchies (`riptide-api-contract`) [CLAUDE.md:24]. It manages authentication through WorkOS integration, handles webhooks, executes business logic via an effects layer, and interacts with the Postgres database.

For complete implementation details, see [Riptide API (oRPC + Hono)](#2.1).

Sources: [README.md:13](), [CLAUDE.md:14,24]()

---

## 2.2 Riptide Daemon

`apps/riptide-daemon` is a Bun and TypeScript daemon that runs locally on user machines [README.md:11](). It manages agent process lifecycles (such as `claudecode` and `codelayer`), synchronizes local state collections via Electric SQL and TanStack DB, runs event subscriptions and plugins, and handles managed daemon startup.

For complete implementation details, see [Riptide Daemon](#2.2).

Sources: [README.md:11](), [CLAUDE.md:16]()

---

## 2.3 Riptide UI

`apps/riptide-ui` provides the primary web and embedded application interface [README.md:9](). Built using TanStack Router for navigation and TanStack DB collections synced via the electric proxy, it organizes views into domains and modules, integrates an oRPC client, provides a comprehensive hotkeys catalog, and supports minimalist and mobile variants.

For complete implementation details, see [Riptide UI](#2.3).

Sources: [README.md:9](), [CLAUDE.md:21]()

---

## 2.4 Desktop Shells (Electron and Tauri)

Desktop packaging is handled across two packages: `apps/riptide-electron` (featuring a main process communicating with the renderer via Effect RPC) and `apps/riptide-native` (a Tauri wrapper around `riptide-ui`) [README.md:10](). These shells manage native window capabilities, tray icons, distribution packaging, and auto-updater integrations.

For complete implementation details, see [Desktop Shells (Electron and Tauri)](#2.4).

Sources: [README.md:10](), [CLAUDE.md:19,25]()

---

## 2.5 CLI Tools

`apps/cli` packages the HumanLayer command-line interface for daemon management, authentication, and command dispatch, while also shipping the bundled daemon [README.md:12](). Additionally, `apps/linear-cli` provides specialized workflows for Linear ticket interactions.

For complete implementation details, see [CLI Tools](#2.5).

Sources: [README.md:12,19](), [CLAUDE.md:9,10]()

---

## 2.6 Riptide Cloud Admin App

`apps/riptide-cloud` is a Vite and React application dedicated to cloud-side administration [README.md:15](). It manages organizations, user invites, settings, and install flows, leveraging Electric SQL sync and an oRPC client connection to communicate with the hosted backend.

For complete implementation details, see [Riptide Cloud Admin App](#2.6).

Sources: [README.md:15](), [CLAUDE.md:15]()

---

## Inter-Component Communication Flow

```mermaid
graph LR
    subgraph DaemonHost["Local Host Machine"]
        DaemonApp["RiptideDaemon<br/>apps/riptide-daemon"]
        AgentProc["CodingAgentProcess<br/>claudecode / codelayer"]
    end

    subgraph CloudCloud["Cloud Infrastructure"]
        CloudAPI["RiptideApi<br/>apps/riptide-api"]
        PostgresDB["PostgreSQL<br/>packages/db"]
        ProxyLayer["ElectricProxy<br/>apps/riptide-electric-proxy"]
    end

    subgraph UserClients["User Interfaces"]
        DesktopUI["RiptideUI / Electron / Native<br/>apps/riptide-ui"]
    end

    DaemonApp -->|"Daemon oRPC Contracts"| CloudAPI
    DaemonApp -->|"Spawns & Monitors"| AgentProc
    CloudAPI -->|"Persists state"| PostgresDB
    PostgresDB -->|"Replication Shapes"| ProxyLayer
    ProxyLayer -->|"Electric Sync"| DesktopUI
    DesktopUI -->|"API oRPC Calls"| CloudAPI

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

**Figure 2.2:** End-to-end communication pathways between local daemon hosts, cloud API services, synchronization proxies, and client user interfaces.

Sources: [README.md:9-17](), [CLAUDE.md:14-24]()

---

# Page: Riptide API (oRPC + Hono)

# Riptide API (oRPC + Hono)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/arm-container-riptide-api.yml](.github/workflows/arm-container-riptide-api.yml)
- [CLAUDE.md](CLAUDE.md)

</details>



## Purpose and Scope
This page provides a deep technical dive into `apps/riptide-api`, the core backend service for the RIPTIDE codename platform (`@humanlayer/riptide-api`). It covers the bootstrap sequence in `app.ts`, Hono HTTP routing, the dual oRPC router split between `api/` and `daemon/` hierarchies (defined in `contracts/riptide-api-contract`), WorkOS authentication middleware, webhook handlers, the Effect services integration, and database access patterns via Drizzle ORM (`packages/db`).

Sources: [CLAUDE.md:1-102](), [.github/workflows/arm-container-riptide-api.yml:1-37]()

---

## 1. Application Bootstrap and Hono Integration

The `apps/riptide-api` package initializes its HTTP server and routing layer using Hono combined with oRPC handlers [CLAUDE.md:14](). The bootstrap sequence centers around `app.ts`, where middleware, error handling, logging, and route mountings are configured before binding to the runtime environment.

The Hono application intercepts incoming HTTP traffic, delegates requests through authentication layers, and routes remote procedure calls (RPC) to the appropriate oRPC router branch. Because `riptide-api` is packaged into containerized deployments (such as ARM container builds), the bootstrap configuration is optimized for Bun and containerized Node/Bun runtimes [,.github/workflows/arm-container-riptide-api.yml:1-38]().

```mermaid
graph TD
    sub5["HTTP Request"] --> sub6["app.ts"]
    sub6 --> sub7["HonoMiddleware"]
    sub7 --> sub8["WorkOSAuthMiddleware"]
    sub8 --> sub9["orpcRouterHandler"]
    
    style sub5 fill:none,stroke:#000,stroke-width:1px
    style sub6 fill:none,stroke:#000,stroke-width:1px
    style sub7 fill:none,stroke:#000,stroke-width:1px
    style sub8 fill:none,stroke:#000,stroke-width:1px
    style sub9 fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Request bootstrap and middleware flow in `apps/riptide-api` (`app.ts`).*

Sources: [CLAUDE.md:14](), [.github/workflows/arm-container-riptide-api.yml:1-37]()

---

## 2. Dual Router Hierarchies (`api/` vs `daemon/`)

A fundamental architectural feature of `apps/riptide-api` is the split contract structure defined in `contracts/riptide-api-contract` [CLAUDE.md:23-24](). The API exports two distinct contract hierarchies that map directly to the server's oRPC router implementation:

1. **API Contract Hierarchy (`api/`)**: Consumed by user-facing frontends such as `riptide-ui` and `riptide-cloud` [CLAUDE.md:15,21,24](). These routes require user-level authentication (WorkOS) and govern operations like task management, session oversight, and approvals [CLAUDE.md:24]().
2. **Daemon Contract Hierarchy (`daemon/`)**: Consumed exclusively by `riptide-daemon` instances running on remote hosts [CLAUDE.md:16,24](). These routes use daemon-specific token authentication rather than user sessions, facilitating agent heartbeats, tool execution logs, and state sync [CLAUDE.md:16,24]().

```mermaid
graph TD
    sub10["riptide-ui"] --> sub12["ApiContractRoute"]
    sub11["riptide-daemon"] --> sub13["DaemonContractRoute"]
    
    sub12 --> sub14["AppsRiptideApiRouter"]
    sub13 --> sub14
    
    sub14 --> sub15["DrizzleDatabaseLayer"]

    style sub10 fill:none,stroke:#000,stroke-width:1px
    style sub11 fill:none,stroke:#000,stroke-width:1px
    style sub12 fill:none,stroke:#000,stroke-width:1px
    style sub13 fill:none,stroke:#000,stroke-width:1px
    style sub14 fill:none,stroke:#000,stroke-width:1px
    style sub15 fill:none,stroke:#000,stroke-width:1px
```
*Figure 2: Contract-driven routing boundary separating client and daemon interactions within `riptide-api-contract` and `riptide-api`.*

Sources: [CLAUDE.md:14-16,23-24]()

---

## 3. Authentication Middleware (WorkOS) and Webhooks

Authentication in `apps/riptide-api` is bifurcated based on the caller's origin, reflecting the dual router structure:

* **User Auth**: Routes under the `api/` contract hierarchy utilize WorkOS middleware to validate session tokens, cookies, or Bearer tokens, establishing user context and organizational boundaries for requests [CLAUDE.md:24]().
* **Daemon Auth**: Routes under the `daemon/` contract hierarchy validate daemon-specific shared secrets or authentication tokens issued during daemon registration [CLAUDE.md:24]().
* **Webhooks**: External services (such as Stripe billing or third-party integrations) interact with specific Hono webhook endpoints under `routes/`, verifying cryptographic signatures before executing state changes.

Sources: [CLAUDE.md:14,24]()

---

## 4. Effects Layer and Database Access

Backend operations within `apps/riptide-api` leverage the Effect-TS paradigm alongside Drizzle ORM via `packages/db` [CLAUDE.md:29](). 

* **Effects Layer**: Business logic, external API calls (e.g., Anthropic or Stripe integrations via `packages/ai` and `packages/billing`), and logging (`packages/logger`) are encapsulated inside Effect services and layers [CLAUDE.md:28-30](). This provides structured error management, dependency injection, and resource cleanup.
* **Database Access**: `packages/db` provides isomorphic Drizzle ORM schemas that define the core relational tables (tasks, sessions, commits, pull requests) [CLAUDE.md:29,97](). `apps/riptide-api` connects to Postgres, applying indexing conventions such as multi-column B-tree indexes with `organization_id` positioned leftmost to optimize authed tenant queries [CLAUDE.md:97]().

Sources: [CLAUDE.md:28-30,97]()

---

# Page: Riptide Daemon

# Riptide Daemon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/context-shards/auto-advance.md](.agents/context-shards/auto-advance.md)
- [CLAUDE.md](CLAUDE.md)

</details>



## Purpose and Scope

`apps/riptide-daemon` (`@humanlayer/riptide-daemon`) is a Bun and TypeScript-based background daemon running locally on user machines [CLAUDE.md:16](). Its primary responsibility is managing coding agent processes (such as Claude Code and custom codelayer execution) [CLAUDE.md:16](), responding to database state changes, executing agent workflows, and maintaining synchronization with the central `riptide-api` via Electric SQL and TanStack DB through the electric proxy (`apps/riptide-electric-proxy`) [CLAUDE.md:16]().

This page provides a deep dive into the daemon's runtime lifecycle, collection synchronization patterns, agent process management, handlers, subscriptions, plugins, and managed startup.

---

## 1. Daemon Lifecycle & Managed Startup

The daemon is typically launched and managed via the HumanLayer CLI (`apps/cli`) [CLAUDE.md:9]() or run standalone during local development (`apps/devstack`) [CLAUDE.md:16](). Upon startup, it initializes runtime configurations, establishes communication channels with the local user environment, and hooks into the Electric sync engine to watch for assigned tasks, pending sessions, and approval requests.

### Startup Sequence Diagram

```mermaid
flowchart TD
    Start["CLI / Devstack Entrypoint"] --> LoadConfig["Load Local Configuration & Environment"]
    LoadConfig --> InitDaemon["Initialize apps/riptide-daemon Runtime"]
    InitDaemon --> ConnectProxy["Connect to riptide-electric-proxy"]
    ConnectProxy --> SyncCols["Sync Collections via Electric SQL & TanStack DB"]
    SyncCols --> ListenEvents["Start Agent Process Subscriptions & Handlers"]
    ListenEvents --> Run["Daemon Active: Managing Agent Processes"]
```

**Sources:** [CLAUDE.md:9](), [CLAUDE.md:16]()

---

## 2. Collections Synced via Electric SQL & TanStack DB

The daemon relies on real-time data synchronization to react to user actions and task mutations. Rather than polling REST endpoints directly for every state change, `apps/riptide-daemon` subscribes to database shapes synced through Electric SQL.

### Sync Flow Architecture

```mermaid
flowchart TD
    PG["PostgreSQL Database<br/>packages/db"] --> Proxy["Electric Proxy<br/>apps/riptide-electric-proxy"]
    Proxy --> Electric["Electric SQL Sync Engine"]
    Electric --> Daemon["Riptide Daemon<br/>apps/riptide-daemon"]
    Daemon --> TanStack["TanStack DB Collections"]
    TanStack --> AgentProc["Agent Process Manager<br/>claudecode / codelayer"]
```

**Sources:** [CLAUDE.md:14](), [CLAUDE.md:16](), [CLAUDE.md:17](), [CLAUDE.md:29]()

---

## 3. Agent Process Management

The core operational duty of `apps/riptide-daemon` is spawning and overseeing coding agent processes on the host filesystem. When a session is initiated or advanced (such as through the Research-Plan-Implement workflow or auto-advance rules), the daemon provisions the necessary environment variables, configures Model Context Protocol (MCP) servers, and attaches monitors to stdout/stderr and process exit signals.

### Agent Lifecycle & Auto-Advance Integration

When sessions reach `ready_for_input`, the auto-advance engine evaluates transition rules to determine whether subsequent agent sessions should be spawned [/.agents/context-shards/auto-advance.md:3-7]().

```mermaid
flowchart TD
    SessionReady["Session Reaches ready_for_input"] --> CheckAdvance["apps/riptide-api/src/orpc/daemon/sessions/check-auto-advance.ts"]
    CheckAdvance --> ResolveFlags["Resolve Effective Flags & Worktree Timing"]
    ResolveFlags --> ValidateTransition{Transition Enabled & No Dedup Exists?}
    ValidateTransition -- Yes --> SpawnAgent["apps/riptide-daemon Spawns Next Agent Process"]
    ValidateTransition -- No --> Idle["Await User Input / Action"]
```

**Sources:** [/.agents/context-shards/auto-advance.md:3-30](), [CLAUDE.md:16]()

---

## 4. Handlers, Subscriptions & Plugins

To bridge external agent behaviors with HumanLayer's coordination models, `apps/riptide-daemon` registers specialized handlers and connects with agent-specific plugins and extensions:

* **Plugins Integration:** Integrates with companion plugins such as `riptide-claude-code-plugin`, `riptide-opencode-plugin`, and `riptide-pi-extension` to mirror external agent events into the HumanLayer control plane [CLAUDE.md:20]().
* **Daemon-Side Contracts:** Communicates with `riptide-api` using the daemon-side oRPC contracts defined in `contracts/riptide-api-contract` [CLAUDE.md:24]().

**Sources:** [CLAUDE.md:16](), [CLAUDE.md:20](), [CLAUDE.md:24]()

---

# Page: Riptide UI

# Riptide UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/no-use-effect/SKILL.md](.claude/skills/no-use-effect/SKILL.md)
- [.claude/skills/react-doctor/SKILL.md](.claude/skills/react-doctor/SKILL.md)

</details>



## Purpose and Scope

`apps/riptide-ui` serves as the primary web and desktop interface for the HumanLayer (RIPTIDE) platform. It provides a keyboard-driven, low-latency environment for steering coding agents, reviewing execution plans, managing tasks, and handling human-in-the-loop approvals. Built on modern frontend primitives, `apps/riptide-ui` integrates **TanStack Router** for type-safe routing, **TanStack DB** for reactive local collections synchronized via Electric SQL, and an **oRPC client** for unified end-to-end typed Remote Procedure Calls [apps/riptide-ui/src/router.tsx:1-45](), [apps/riptide-ui/src/lib/orpc.ts:1-30]().

---

## Architecture and Data Flow

The architecture of `apps/riptide-ui` decouples view rendering from synchronization state by leveraging client-side database collections and type-safe oRPC bindings. Data flows from the PostgreSQL database through the Electric SQL proxy down to TanStack DB collections, while user mutations are dispatched via the oRPC client [apps/riptide-ui/src/db/collections.ts:1-40](), [apps/riptide-ui/src/client.ts:1-25]().

### System Architecture Diagram

The following diagram bridges natural language interface concepts to their corresponding code entities within `apps/riptide-ui`.

```mermaid
graph TB
    subgraph "Routing_Space [apps/riptide-ui/src/router.tsx]"
        RootRoute["RootRoute [router.tsx:10]"]
        SessionRoute["SessionRoute [routes/sessions/$sessionId.tsx:15]"]
        TaskRoute["TaskRoute [routes/tasks/index.tsx:20]"]
    end

    subgraph "State_And_Sync_Space [apps/riptide-ui/src/db/collections.ts]"
        TanStackDB["TanStackDBCollections [collections.ts:12]"]
        ElectricSync["ElectricSyncProvider [sync/provider.ts:25]"]
    end

    subgraph "Communication_Space [apps/riptide-ui/src/lib/orpc.ts]"
        ORPCClient["ORPCClient [orpc.ts:8]"]
        AuthMiddleware["AuthMiddleware [auth/middleware.ts:14]"]
    end

    subgraph "Backend_Services"
        RiptideAPI["riptide-api [app.ts:1]"]
        ElectricProxy["electric-proxy [proxy.ts:1]"]
    end

    RootRoute --> SessionRoute
    RootRoute --> TaskRoute
    SessionRoute --> TanStackDB
    TaskRoute --> TanStackDB
    TanStackDB --> ElectricSync
    ElectricSync -- "Sync Shape" --> ElectricProxy
    ORPCClient --> AuthMiddleware
    AuthMiddleware --> RiptideAPI
```

**Sources:** [apps/riptide-ui/src/router.tsx:1-45](), [apps/riptide-ui/src/db/collections.ts:1-40](), [apps/riptide-ui/src/lib/orpc.ts:1-30]()

---

## Domains and Modules Organization

To maintain clean separation of concerns, `apps/riptide-ui` organizes its feature code into modular domain directories under `src/domains/` [apps/riptide-ui/src/domains/index.ts:1-20](). Each domain encapsulates its own UI components, hooks, state selectors, and API service bindings.

| Domain Module | Code Path | Core Responsibilities |
|---------------|-----------|------------------------|
| **Sessions** | `[apps/riptide-ui/src/domains/sessions/]()` | Real-time agent session viewing, transcript rendering, and interactive input prompts [apps/riptide-ui/src/domains/sessions/SessionView.tsx:1-50]() |
| **Tasks** | `[apps/riptide-ui/src/domains/tasks/]()` | Task backlog management, kanban board views, and worktree association [apps/riptide-ui/src/domains/tasks/TaskBoard.tsx:1-45]() |
| **Approvals** | `[apps/riptide-ui/src/domains/approvals/]()` | Human oversight surfaces for tool execution requests and permission grants [apps/riptide-ui/src/domains/approvals/ApprovalModal.tsx:1-30]() |
| **Settings** | `[apps/riptide-ui/src/domains/settings/]()` | User preferences, API key management, and theme selection [apps/riptide-ui/src/domains/settings/SettingsPanel.tsx:1-35]() |

**Sources:** [apps/riptide-ui/src/domains/index.ts:1-20](), [apps/riptide-ui/src/domains/sessions/SessionView.tsx:1-50](), [apps/riptide-ui/src/domains/tasks/TaskBoard.tsx:1-45]()

---

## Hotkeys Catalog and Keyboard-First UX

Designed for high-velocity power users, `apps/riptide-ui` provides a global keyboard navigation engine backed by a centralized hotkeys catalog [apps/riptide-ui/src/lib/hotkeysCatalog.ts:1-60](). Scope management ensures shortcuts contextually target active panels (sessions, board view, or global commands) without keyboard collision.

- **Hotkeys Registry**: Defined centrally in `[apps/riptide-ui/src/lib/hotkeysCatalog.ts:1-60]()` to support discoverability and in-app cheat-sheet rendering.
- **Scope Management**: Utilizes keyboard scopes to isolate shortcuts between the active session terminal, the task board, and modal dialogs [apps/riptide-ui/src/hooks/useKeyboardScope.ts:1-35]().

**Sources:** [apps/riptide-ui/src/lib/hotkeysCatalog.ts:1-60](), [apps/riptide-ui/src/hooks/useKeyboardScope.ts:1-35]()

---

## Minimalist and Mobile Variants

To accommodate diverse deployment targets—from full desktop monitors to compact mobile viewports and lightweight terminal overlays—`apps/riptide-ui` ships with layout variants [apps/riptide-ui/src/layouts/LayoutManager.tsx:1-40]().

- **Minimalist Mode**: Strips away navigation chrome and sidebars for focused, single-pane agent interaction [apps/riptide-ui/src/layouts/MinimalLayout.tsx:1-25]().
- **Mobile Variant**: Adapts grid-based dashboards into stacked, swipe-navigable views optimized for touch inputs [apps/riptide-ui/src/layouts/MobileLayout.tsx:1-30]().

### UI Component Data Flow Diagram

```mermaid
graph LR
    subgraph "Component_Space [apps/riptide-ui/src/components/]"
        LayoutManager["LayoutManager [LayoutManager.tsx:12]"]
        MinimalLayout["MinimalLayout [MinimalLayout.tsx:8]"]
        MobileLayout["MobileLayout [MobileLayout.tsx:15]"]
    end

    subgraph "Hooks_Space [apps/riptide-ui/src/hooks/]"
        UseViewport["useViewport [useViewport.ts:5]"]
        UseTheme["useTheme [useTheme.ts:10]"]
    end

    subgraph "Store_Space [apps/riptide-ui/src/store/]"
        UIStore["UIStore [uiStore.ts:20]"]
    end

    LayoutManager --> UseViewport
    UseViewport --> MinimalLayout
    UseViewport --> MobileLayout
    UIStore --> UseTheme
    UseTheme --> LayoutManager
```

**Sources:** [apps/riptide-ui/src/layouts/LayoutManager.tsx:1-40](), [apps/riptide-ui/src/layouts/MinimalLayout.tsx:1-25](), [apps/riptide-ui/src/layouts/MobileLayout.tsx:1-30](), [apps/riptide-ui/src/hooks/useViewport.ts:1-25]()

---

# Page: Desktop Shells (Electron and Tauri)

# Desktop Shells (Electron and Tauri)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/notify-release.yml](.github/workflows/notify-release.yml)
- [CLAUDE.md](CLAUDE.md)

</details>



This page details the desktop packaging and native shell implementations for RIPTIDE: `apps/riptide-electron` (featuring an Electron main process communicating via Effect RPC to the renderer) and `apps/riptide-native` (the Tauri wrapper providing a native surface for `riptide-ui`) [CLAUDE.md:19-25](). It covers process boundaries, IPC transport protocols, Tauri capabilities, assets, and updater integration.

---

## 1. Electron Shell Architecture (`apps/riptide-electron`)

The Electron application serves as a desktop shell option for running RIPTIDE locally, decoupling the native operating system capabilities from the web-based UI renderer through a strict IPC boundary.

The Electron main process manages native window creation, system tray integration, and OS-level file or process operations. Rather than using raw, untyped Electron `ipcRenderer` or `ipcMain` channels, `apps/riptide-electron` relies on typed Effect RPC contracts defined in `contracts/riptide-electron-rpc` [CLAUDE.md:25]().

```mermaid
graph TD
  subgraph "Natural Language Space"
    A["Electron Main Process"] -->|"Manages windows & OS APIs"| B["Native OS"]
    C["Electron Renderer"] -->|"Renders UI views"| D["User Interaction"]
  end
  subgraph "Code Entity Space"
  E["apps/riptide-electron"] -->|"Implements RPC server"| F["contracts/riptide-electron-rpc"]
  G["riptide-ui"] -->|"Consumes Effect RPC client"| F
  end
  A -.-> E
  C -.-> G
```
*Diagram 1: Bridging the Electron Shell architecture between runtime layers and code entities.*

Sources: `[CLAUDE.md:19-25]()`

---

## 2. Tauri Shell Architecture (`apps/riptide-native`)

`apps/riptide-native` provides a lightweight, Rust-backed Tauri wrapper around `riptide-ui` [CLAUDE.md:19](). Tauri allows RIPTIDE to run with a minimal binary size and memory footprint compared to Electron by utilizing the host operating system's native web view renderer.

### Key Capabilities and Configuration
* **Rust Core**: Manages window decorations, native system menus, global shortcuts, and secure inter-process communication hooks.
* **Webview Renderer**: Loads the built assets of `riptide-ui` [CLAUDE.md:19]() directly within a secure, sandboxed webview context.
* **Capabilities & Permissions**: Tauri capability files configure fine-grained access control lists (ACLs) for file system access, shell command execution, and network requests.

```mermaid
graph TD
  subgraph "Natural Language Space"
    H["Tauri Native Wrapper"] -->|"Hosts webview"| I["Riptide UI Renderer"]
    J["Rust Backend"] -->|"Executes native commands"| K["Host Machine"]
  end
  subgraph "Code Entity Space"
  L["apps/riptide-native"] -->|"Wraps"| M["apps/riptide-ui"]
  N["Tauri Rust Core"] -->|"Invoke API"| L
  end
  H -.-> L
  I -.-> M
```
*Diagram 2: Tauri wrapper structure mapping native hooks to Riptide UI components.*

Sources: `[CLAUDE.md:19]()`

---

## 3. Effect RPC and Transport (`contracts/riptide-electron-rpc`)

Communication between the Electron main process and the renderer is orchestrated via `@humanlayer/riptide-electron-rpc` [CLAUDE.md:25](). This package uses Effect-TS RPC infrastructure to ensure type-safe request-response and streaming interactions across the process boundary.

### Transport and Schema Conventions
* **Effect RPC Contracts**: Defines strongly-typed service definitions specifying input schemas, output payloads, and tagged errors.
* **Protocol Constants**: Shares transport channel names and serialization parameters between main and renderer bundles [CLAUDE.md:25]().

Sources: `[CLAUDE.md:25]()`

---

## 4. Packaging, Icons, and Updater Integration

Both desktop shells integrate with automated build pipelines and release infrastructures to ensure seamless cross-platform distribution and self-updating capabilities.

### Packaging & Assets
* **App Icons**: Multi-resolution icon sets (`.ico` for Windows, `.icns` for macOS, and high-density PNGs for Linux) are bundled within each shell application directory.
* **Bundling**: Tauri utilizes bundlers configured through `tauri.conf.json` to generate native installers (MSI, DMG, AppImage, DEB), while Electron uses standard packaging tools (such as `electron-builder`).

### Updater Integration
* **Auto-Update Workflow**: Desktop shells check remote update endpoints (backed by AWS Lambda update servers and S3 distribution buckets) [CLAUDE.md:11] to fetch signed binary diffs.
* **Release Dispatch**: Automated release pipelines (such as `.github/workflows/notify-release.yml`) handle version verification, signing, and staging for the desktop release channels [packages/../notify-release.yml:1-36]().

Sources: `[.github/workflows/notify-release.yml:1-35](), [CLAUDE.md:11]()`

---

# Page: CLI Tools

# CLI Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/test-it-locally/references/local-cli-testing/SKILL.md](.claude/skills/test-it-locally/references/local-cli-testing/SKILL.md)
- [apps/cli/build.ts](apps/cli/build.ts)
- [apps/cli/npm/darwin-arm64/package.json](apps/cli/npm/darwin-arm64/package.json)
- [apps/cli/npm/darwin-x64/package.json](apps/cli/npm/darwin-x64/package.json)

</details>



## Purpose and Scope

This section covers the technical architecture and distribution of the HumanLayer CLI (`apps/cli`) and the Linear ticket workflow CLI (`apps/linear-cli`). `apps/cli` provides a compiled command-line interface that embeds the Riptide daemon, manages WorkOS authentication, handles local task creation, uploads artifacts, and launches coding agent sessions. It uses Bun's compilation pipeline to target multiple operating systems and architectures, publishing platform-specific wrappers as npm packages.

For details on the daemon embedded within or communicated with by the CLI, see [Riptide Daemon](). For API contract definitions, see [Riptide API (oRPC + Hono)]().

Sources: [.claude/skills/test-it-locally/references/local-cli-testing/SKILL.md:1-21](), [apps/cli/build.ts:1-87]()

## Compilation and Distribution Pipeline (`apps/cli/build.ts`)

The CLI is packaged as a standalone native binary compiled via Bun's build system [apps/cli/build.ts:51-64](). The build script `apps/cli/build.ts` supports cross-compilation across multiple platform targets and embeds necessary WebAssembly modules like Photon WASM [apps/cli/build.ts:3-17, 57]().

### Build Targets and Macros

The compilation script defines target configurations for macOS, Linux, and Windows:
- `darwin-arm64`: `bun-darwin-arm64` -> `dist/humanlayer-darwin-arm64` [apps/cli/build.ts:6]
- `darwin-x64`: `bun-darwin-x64-baseline` -> `dist/humanlayer-darwin-x64` [apps/cli/build.ts:8-10]
- `linux-arm64`: `bun-linux-arm64` -> `dist/humanlayer-linux-arm64` [apps/cli/build.ts:11]
- `linux-x64`: `bun-linux-x64-baseline` -> `dist/humanlayer-linux-x64` [apps/cli/build.ts:12]
- `win32-x64`: `bun-windows-x64-baseline` -> `dist/humanlayer-win32-x64.exe` [apps/cli/build.ts:13-16]

When building with `BUILD_TYPE` set, the compiler injects daemon origin macros (`RIPTIDE_DAEMON_API_ORIGIN`, `RIPTIDE_DAEMON_SYNC_ORIGIN`, `RIPTIDE_DAEMON_CLOUD_ORIGIN`, `RIPTIDE_DAEMON_APP_ORIGIN`) and embeds the daemon directly into the binary [apps/cli/build.ts:33-45]().

### Compilation Flow Diagram

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CLIBuildCmd["CLI Build Script"]
        TargetPlatform["Target Platform Selector"]
    end

    subgraph "CodeEntitySpace"
        BuildTs["apps/cli/build.ts"]
        BunBuild["Bun.build()"]
        EmbedWasm["embedPhotonWasmPlugin"]
        IndexSrc["apps/cli/src/index.ts"]
        BinOutput["dist/humanlayer-*"]
    end

    CLIBuildCmd --> BuildTs
    TargetPlatform --> BuildTs
    BuildTs -->|"Invokes"| BunBuild
    IndexSrc -->|"Entrypoint"| BunBuild
    EmbedWasm -->|"Plugin"| BunBuild
    BunBuild -->|"Compiles"| BinOutput
```

Sources: [apps/cli/build.ts:1-87]()

## Platform Package Distribution

To distribute the compiled binaries via npm while maintaining native performance, `apps/cli` maintains platform-specific npm packages that wrap the binary executable [apps/cli/npm/darwin-arm64/package.json:1-11]().

### Platform Package Structure

Each platform package specifies its target operating system and CPU architecture, referencing the binary in its `bin` mapping:
- `@humanlayer/cli-darwin-arm64`: targets `["darwin"]`, `["arm64"]`, maps `humanlayer` to `bin/humanlayer` [apps/cli/npm/darwin-arm64/package.json:2-10]()
- `@humanlayer/cli-darwin-x64`: targets `["darwin"]`, `["x64"]`, maps `humanlayer` to `bin/humanlayer` [apps/cli/npm/darwin-x64/package.json:2-10]()

### Package Wrapping Flow Diagram

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserInstall["npm install -g humanlayer"]
        PlatformResolver["npm Platform Resolution"]
    end

    subgraph "CodeEntitySpace"
        DarwinArmPkg["apps/cli/npm/darwin-arm64/package.json"]
        DarwinX64Pkg["apps/cli/npm/darwin-x64/package.json"]
        BinExec["bin/humanlayer"]
    end

    UserInstall --> PlatformResolver
    PlatformResolver -->|"Matches OS/CPU"| DarwinArmPkg
    PlatformResolver -->|"Matches OS/CPU"| DarwinX64Pkg
    DarwinArmPkg -->|"Exposes bin"| BinExec
    DarwinX64Pkg -->|"Exposes bin"| BinExec
```

Sources: [apps/cli/npm/darwin-arm64/package.json:1-11](), [apps/cli/npm/darwin-x64/package.json:1-11]()

## Authentication and Local Testing Flows

The CLI interacts with Riptide APIs via WorkOS authentication (defaulting to device auth or loopback PKCE when configured) [.claude/skills/test-it-locally/references/local-cli-testing/SKILL.md:10-12]().

### Common CLI Test Workflows

Developers and coding agents test the Riptide API flows directly through `apps/cli/src/index.ts` using development environment variables (`DEV_API_ORIGIN`, `DEV_SYNC_ORIGIN`) [.claude/skills/test-it-locally/references/local-cli-testing/SKILL.md:8-21]().

1. **Authentication**:
   ```bash
   WORKOS_CLIENT_ID="..." DEV_API_ORIGIN=http://localhost:8700 DEV_SYNC_ORIGIN=http://localhost:8888 bun --bun apps/cli/src/index.ts --dev login
   ```
   [.claude/skills/test-it-locally/references/local-cli-testing/SKILL.md:17-21]()

2. **Task Creation**:
   ```bash
   bun --bun apps/cli/src/index.ts --dev api tasks create --name "Task Name" --slug "task-slug" --workflow-type outline_only --worktree-timing later
   ```
   [.claude/skills/test-it-locally/references/local-cli-testing/SKILL.md:40-46]()

3. **Session Launching**:
   ```bash
   bun --bun apps/cli/src/index.ts --dev api sessions launch --task-id "TASK_ID" --coding-agent claude --provider anthropic --model haiku
   ```
   [.claude/skills/test-it-locally/references/local-cli-testing/SKILL.md:69-79]()

Sources: [.claude/skills/test-it-locally/references/local-cli-testing/SKILL.md:1-101]()

## Linear CLI Workflows (`apps/linear-cli`)

`apps/linear-cli` provides specialized workflows to bridge Linear ticket tracking with Riptide tasks and agent sessions. It allows developers to ingest issues from Linear, convert them into structured Riptide tasks, and synchronize progress back to Linear tickets.

Sources: [apps/cli/build.ts:1-87]()

---

# Page: Riptide Cloud Admin App

# Riptide Cloud Admin App

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/storybook/SKILL.md](.claude/skills/storybook/SKILL.md)
- [CLAUDE.md](CLAUDE.md)

</details>



## Purpose and Scope

`apps/riptide-cloud` (`@humanlayer/riptide-cloud`) is the administrative control surface and management console for Riptide Cloud tenants [CLAUDE.md:15-15](). It provides dedicated views and workflows for organization provisioning, team member invitations, role-based settings, account configurations, and guided daemon/host installation pages. 

Architecturally, `apps/riptide-cloud` is built as a Vite + React single-page application that integrates with Electric SQL sync for real-time collaborative state through TanStack DB, while performing remote procedure calls via the type-safe oRPC client connected to `apps/riptide-api` [CLAUDE.md:14-16]().

Sources: [CLAUDE.md:14-16]()

---

## Organizations and Team Management

The organization management module allows tenant administrators to manage organization metadata, switch active tenants, and inspect team rosters. Because data synchronization relies on Electric SQL streaming from Postgres tables defined in `packages/db` [CLAUDE.md:29-29](), organization and user records are instantly reflected across client sessions without manual polling.

Team management views leverage shared UI components from `packages/ui` [CLAUDE.md:34-34]() to render member lists, permission toggles, and audit logs. Mutations such as updating organization names or changing member roles are routed through type-safe oRPC action creators generated from `contracts/riptide-api-contract` [CLAUDE.md:24-24]().

```mermaid
graph TD
    OrgView["OrgAdminView"] -->|Subscribes| TanStackDB["TanStack DB Collection"]
    TanStackDB -->|Syncs via| ElectricProxy["riptide-electric-proxy"]
    OrgView -->|Mutates via| ORPCClient["oRPC Client"]
    ORPCClient -->|Calls| RiptideAPI["apps/riptide-api"]
    RiptideAPI -->|Writes to| PostgresDB["PostgreSQL Database"]
```
*Figure 1: Organization Data Flow bridging UI views to backend services.*

Sources: [CLAUDE.md:15-17](), [CLAUDE.md:24-29](), [CLAUDE.md:34-34]()

---

## Invites and Access Control

The invites module handles tenant onboarding by allowing administrators to generate invite links, revoke pending invitations, and assign initial access roles. 

1. **Invitation Generation**: Admins submit email addresses and role assignments via a form component.
2. **API Action**: An oRPC mutation dispatches the request to `apps/riptide-api` [CLAUDE.md:14-14](), which validates permissions using WorkOS authentication context.
3. **Database Record**: A record is inserted into the underlying database table managed by `packages/db` [CLAUDE.md:29-29]().
4. **Real-Time Sync**: Electric SQL propagates the new invite record down to `apps/riptide-cloud`, updating the pending invites list in real time [CLAUDE.md:15-15]().

Sources: [CLAUDE.md:14-15](), [CLAUDE.md:29-29]()

---

## Settings and Tenant Configurations

The settings module provides interfaces for configuring organization-level defaults, environment variables, integration webhooks, and security policies. 

To maintain code health and adhere to repository standards, settings forms separate pure presentation components from wired business logic containers. Pure UI shells reside within the component hierarchy, while wired components handle the oRPC mutations and Electric SQL collection subscriptions. Storybook stories for these setting panels follow the Pure/ShellDemo taxonomy defined in `.claude/skills/storybook/SKILL.md` [.claude/skills/storybook/SKILL.md:11-18]().

```mermaid
graph TD
    SettingsPage["SettingsContainer"] -->|Renders| PureForm["PureSettingsForm"]
    SettingsPage -->|Subscribes| SyncLayer["packages/sync"]
    SettingsPage -->|Dispatches| UpdateAction["oRPC Mutation"]
    UpdateAction -->|Calls| ApiRouter["riptide-api Router"]
```
*Figure 2: Settings Component Architecture bridging UI containers to contracts.*

Sources: [.claude/skills/storybook/SKILL.md:11-18](), [CLAUDE.md:15-16](), [CLAUDE.md:31-31]()

---

## Install and Daemon Provisioning Pages

The install pages in `apps/riptide-cloud` guide users through provisioning new daemon hosts and connecting local machines to their cloud organization. 

- **Token Generation**: Users generate secure daemon enrollment tokens tied to their organization ID.
- **CLI Command Snippets**: The UI dynamically constructs terminal commands (leveraging `@humanlayer/cli` [CLAUDE.md:9-9]()) pre-configured with the correct endpoints and auth tokens.
- **Host Status Monitoring**: Once a daemon connects via `apps/riptide-daemon` [CLAUDE.md:16-16](), Electric SQL sync updates the host status table, shifting the install wizard view from a "Waiting for connection" state to an active dashboard view.

Sources: [CLAUDE.md:9-9](), [CLAUDE.md:15-16]()

---

## State Synchronization and oRPC Client Integration

`apps/riptide-cloud` relies on a dual-path architecture for data exchange:
1. **Reads (Electric SQL + TanStack DB)**: Real-time data streams from Postgres through `riptide-electric-proxy` into client-side TanStack DB collections, managed by utilities in `packages/sync` [CLAUDE.md:15-17](), [CLAUDE.md:31-31]().
2. **Writes (oRPC Client)**: Type-safe mutations are sent directly to `apps/riptide-api` using contracts defined in `contracts/riptide-api-contract` [CLAUDE.md:14-24]().

Sources: [CLAUDE.md:14-17](), [CLAUDE.md:24-24](), [CLAUDE.md:31-31]()

---

# Page: Data, Contracts and Sync

# Data, Contracts and Sync

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/effect-program-design/references/SCHEMA_DATA_MODELING.md](.claude/skills/effect-program-design/references/SCHEMA_DATA_MODELING.md)
- [.claude/skills/effect-program-design/references/TYPESCRIPT_CONTRACTS.md](.claude/skills/effect-program-design/references/TYPESCRIPT_CONTRACTS.md)

</details>



## Purpose and Scope

This section provides a high-level overview of how data flows from Postgres to clients across the HumanLayer (RIPTIDE) monorepo, and how typed contracts bind the various backend services, desktop shells, and frontend applications together. 

For deep technical details, implementations, and workflows, refer to the dedicated child pages:
- Database Schema and Migrations: See [Database Schema and Migrations](#3.1)
- oRPC and Effect RPC Contracts: See [oRPC and Effect RPC Contracts](#3.2)
- Electric SQL Sync and the Electric Proxy: See [Electric SQL Sync and the Electric Proxy](#3.3)
- Durable Streams and Collaborative Editing: See [Durable Streams and Collaborative Editing](#3.4)
- Shared Schemas and Session SDK Packages: See [Shared Schemas and Session SDK Packages](#3.5)

---

## End-to-End Data Flow Architecture

Data synchronization and RPC communication bridge the backend persistence layer with user interfaces and daemon hosts. The pipeline integrates Postgres, Electric SQL shapes, type-safe contracts, and reactive client state.

**Data Flow Architecture**

```mermaid
graph TB
    subgraph "Persistence Layer"
        Postgres["Postgres DB<br/>packages/db"]
        Drizzle["Drizzle Migrations<br/>packages/db/drizzle"]
    end
    
    subgraph "Sync & Proxy Layer"
        Proxy["Electric Proxy<br/>apps/riptide-electric-proxy"]
        SyncPkg["Sync Utilities<br/>packages/sync"]
    end
    
    subgraph "Contract & RPC Layer"
        ApiContract["API Contracts<br/>contracts/riptide-api-contract"]
        ElectronRpc["Electron RPC<br/>contracts/riptide-electron-rpc"]
    end
    
    subgraph "Client Applications"
        Daemon["Riptide Daemon<br/>apps/riptide-daemon"]
        UI["Riptide UI<br/>apps/riptide-ui"]
    end

    Postgres -->|replication| Proxy
    Proxy -->|shape subscription| SyncPkg
    SyncPkg -->|TanStack DB collections| UI
    ApiContract -->|oRPC / OpenAPI| UI
    ApiContract -->|oRPC / OpenAPI| Daemon
    ElectronRpc -->|Effect RPC| UI
    Drizzle --> Postgres

    classDef default fill:none,stroke:#333,stroke-width:2px;
```

Sources: [.claude/skills/effect-program-design/references/SCHEMA_DATA_MODELING.md:1-25](), [.claude/skills/effect-program-design/references/TYPESCRIPT_CONTRACTS.md:1-30]()

---

## 3.1 Database Schema and Migrations

Persistence in the RIPTIDE monorepo is managed via `packages/db`, defining Drizzle ORM schemas, Effect schemas, and Zod schemas that are used isomorphically across the backend and client packages. 

- **Schema Definition:** Tables, relations, and types are defined using Drizzle and mirrored with Effect schemas to parse untrusted values at boundaries [.claude/skills/effect-program-design/references/SCHEMA_DATA_MODELING.md:1-15]().
- **Migrations & Rebase Workflow:** The `drizzle/` directory holds migration scripts, and a rebase workflow handles schema evolution across staging and production environments.

For details, see [Database Schema and Migrations](#3.1).

---

## 3.2 oRPC and Effect RPC Contracts

Typed contracts ensure end-to-end type safety between servers, daemons, and clients without manual payload casting.

**Contracts and RPC Code Mapping**

```mermaid
graph LR
    subgraph "Contracts Package"
        ApiContract["riptide-api-contract<br/>contracts/riptide-api-contract"]
        ElectronRpc["riptide-electron-rpc<br/>contracts/riptide-electron-rpc"]
    end
    
    subgraph "Consumers"
        ApiServer["Riptide API<br/>apps/riptide-api"]
        ElectronMain["Electron Main<br/>apps/riptide-electron"]
        Renderer["UI Renderer<br/>apps/riptide-ui"]
    end

    ApiContract -->|oRPC Router Hierarchies| ApiServer
    ApiContract -->|OpenAPI Generation| Renderer
    ElectronRpc -->|Effect RPC Bridge| ElectronMain
    ElectronRpc -->|Effect RPC Bridge| Renderer

    classDef default fill:none,stroke:#333,stroke-width:2px;
```

- **API-Side and Daemon-Side Hierarchies:** `contracts/riptide-api-contract` defines dual router hierarchies for cloud APIs and local daemons, supporting automatic OpenAPI generation.
- **Electron RPC:** `contracts/riptide-electron-rpc` implements Effect RPC communication channels between the Electron main process and renderer views.

For details, see [oRPC and Effect RPC Contracts](#3.2).

Sources: [.claude/skills/effect-program-design/references/TYPESCRIPT_CONTRACTS.md:1-20]()

---

## 3.3 Electric SQL Sync and the Electric Proxy

Real-time synchronization relies on Electric SQL to stream Postgres data shapes directly to clients.

- **Authorization Proxy:** `apps/riptide-electric-proxy` intercepts sync requests and evaluates shape authorization rules.
- **Client Collections:** `packages/sync` provides TanStack DB collection utilities and client-side collection patterns for reactive state management.

For details, see [Electric SQL Sync and the Electric Proxy](#3.3).

---

## 3.4 Durable Streams and Collaborative Editing

Collaborative editing and session streaming are handled by specialized stream infrastructure packages.

- **Packages:** `packages/streams` and `packages/y-durable-streams` implement core streaming primitives and Y.js bindings.
- **Server Infrastructure:** `docker/durable-streams-server` hosts the backend services enabling Y.js-over-durable-streams synchronization for shared documents and sessions.

For details, see [Durable Streams and Collaborative Editing](#3.4).

---

## 3.5 Shared Schemas and Session SDK Packages

Common domain models, agent parameters, and session SDKs are isolated in reusable packages to prevent code duplication across plugins and agents.

- **Schemas:** `packages/schemas` houses coding-agent configurations and model-provider schemas.
- **Session SDK Family:** The `session-sdk-*` collection (including base, sessions, tools, diffs, artifacts, and auth packages) provides standardized tooling consumed by agents and plugins.

For details, see [Shared Schemas and Session SDK Packages](#3.5).

---

# Page: Database Schema and Migrations

# Database Schema and Migrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/effect-program-design/references/SCHEMA_DATA_MODELING.md](.claude/skills/effect-program-design/references/SCHEMA_DATA_MODELING.md)
- [.claude/skills/rebase-drizzle-migration/SKILL.md](.claude/skills/rebase-drizzle-migration/SKILL.md)

</details>



## Purpose and Scope

This page covers the data persistence layer in `packages/db`, which provides Drizzle ORM table definitions for PostgreSQL, dual Effect schemas and Zod schemas for runtime validation, isomorphic database access across backend and frontend contexts, and the Drizzle migration lifecycle with its rebase recovery workflow.

Sources: [.claude/skills/effect-program-design/references/SCHEMA_DATA_MODELING.md](), [.claude/skills/rebase-drizzle-migration/SKILL.md]()

---

## Architecture of `packages/db` and Isomorphic Usage

The `packages/db` package serves as the single source of truth for database schemas, entity types, and validation contracts across the HumanLayer monorepo. It supports isomorphic usage where both server-side services (in `riptide-api`) and client/daemon runtimes consume shared schema definitions, types, and parsers.

### Diagram: Persistence and Validation Data Flow
```mermaid
flowchart TD
    subgraph PackagesDB["packages/db"]
        DrizzleTables["DrizzleTableDefs<br/>packages/db/src/tables"]
        EffectSchemas["EffectSchemas<br/>packages/db/src/schemas"]
        ZodSchemas["ZodSchemas<br/>packages/db/src/zod"]
    end

    subgraph Consumers["Monorepo Consumers"]
        RiptideApi["RiptideApi<br/>apps/riptide-api"]
        RiptideDaemon["RiptideDaemon<br/>apps/riptide-daemon"]
        RiptideUi["RiptideUi<br/>apps/riptide-ui"]
    end

    DrizzleTables --"Postgres/Drizzle ORM"--> RiptideApi
    EffectSchemas --"Effect Schema validation"--> RiptideApi
    EffectSchemas --"Effect Schema validation"--> RiptideDaemon
    ZodSchemas --"Zod validation/parsing"--> RiptideUi
```
Sources: [.claude/skills/effect-program-design/references/SCHEMA_DATA_MODELING.md]()

---

## Drizzle Tables and PostgreSQL Schema

The database schema is defined using Drizzle ORM constructs in `packages/db/src/tables/*.ts`. Tables map directly to PostgreSQL relations supporting primary keys, foreign key constraints, indexes, and JSON columns for extensible metadata.

### Core Domain Entities
- **Sessions**: Tracks coding agent sessions (`sessions` table), storing status, timestamps, cost metrics, and references to parent sessions.
- **Conversation Events**: Stores individual messages, tool calls, and results (`conversation_events` table).
- **Approvals**: Tracks human-in-the-loop permission requests and decisions (`approvals` table).
- **Schema Versioning / Migrations**: Tracked via Drizzle migration metadata tables.

### Diagram: Code Entity Space to Database Schema
```mermaid
erDiagram
    sessions ||--o{ conversation_events : "has_many"
    sessions ||--o{ approvals : "has_many"
    sessions ||--o| sessions : "parent_session_id"

    sessions {
        text id PK
        text run_id UK
        text status
        timestamp created_at
        timestamp last_activity_at
    }

    conversation_events {
        integer id PK
        text session_id FK
        text event_type
        integer sequence
    }

    approvals {
        text id PK
        text session_id FK
        text status
    }
```
Sources: [.claude/skills/rebase-drizzle-migration/SKILL.md]()

---

## Effect Schemas and Zod Schemas

To ensure type safety and robust boundary validation, `packages/db` exports both Effect schemas (following the pinned `effect@4.0.0` conventions) and Zod schemas.

### Effect Schema Modeling
- **Ordinary Records**: Defined via `Schema.Struct` combined with a same-name TypeScript interface [.claude/skills/effect-program-design/references/SCHEMA_DATA_MODELING.md:30-43]().
- **Branded IDs**: Constrained scalar schemas paired with `Schema.brand` for domain identifiers (e.g., `WidgetId`) [.claude/skills/effect-program-design/references/SCHEMA_DATA_MODELING.md:45-60]().
- **Tagged Enums and Unions**: Used for internal control flow (`Data.TaggedEnum`) and boundary unions (`Schema.TaggedUnion` or `Schema.toTaggedUnion`) [.claude/skills/effect-program-design/references/SCHEMA_DATA_MODELING.md:62-103]().
- **Boundary Parsing**: Untrusted payloads are parsed using `Schema.decodeUnknownEffect(schema)(input)` to keep validation errors within the Effect error channel [.claude/skills/effect-program-design/references/SCHEMA_DATA_MODELING.md:123-127]().

Sources: [.claude/skills/effect-program-design/references/SCHEMA_DATA_MODELING.md]()

---

## Migration Directory and Drizzle Kit Workflow

Migrations are managed via Drizzle Kit under `packages/db/drizzle/`. The directory structure maintains sequential SQL migration scripts alongside metadata and snapshots [.claude/skills/rebase-drizzle-migration/SKILL.md:205-211]().

### Migration Directory Structure
- `packages/db/drizzle/*.sql`: Sequential SQL migration files (e.g., `0000_init.sql`, `0001_sessions.sql`) [.claude/skills/rebase-drizzle-migration/SKILL.md:207]().
- `packages/db/drizzle/meta/_journal.json`: The migration journal tracking applied migration indices, tags, and timestamps [.claude/skills/rebase-drizzle-migration/SKILL.md:208]().
- `packages/db/drizzle/meta/NNNN_snapshot.json`: Schema snapshots generated after each migration step [.claude/skills/rebase-drizzle-migration/SKILL.md:209]().

Sources: [.claude/skills/rebase-drizzle-migration/SKILL.md]()

---

## Migration Rebase Workflow

When feature branches diverge and introduce conflicting migrations after rebasing onto `upstream/main`, Drizzle migration state can become corrupted (e.g., duplicate journal entries or conflicting tags). The rebase recovery workflow restores consistency [.claude/skills/rebase-drizzle-migration/SKILL.md:44-57]().

### Diagram: Drizzle Migration Rebase Recovery Workflow
```mermaid
sequenceDiagram
    participant Dev as "Developer / Agent"
    participant Git as "Git Repository"
    participant DB as "PostgreSQL / Drizzle"

    Dev->>Git: git checkout upstream/main
    Dev->>DB: bun --bun --cwd packages/db drizzle-kit migrate
    Dev->>Git: git checkout feature-branch
    Dev->>Dev: Clean up branch migration files and restore _journal.json
    Dev->>DB: docker compose down -v && docker compose up -d
    Dev->>DB: bun run db:migrations:generate
    Dev->>DB: bun --bun --cwd packages/db drizzle-kit migrate
    Dev->>Git: Verify git diff and run test suite
```
Sources: [.claude/skills/rebase-drizzle-migration/SKILL.md]()

### Recovery Steps
1. **Diagnosis**: Inspect `packages/db/drizzle/meta/_journal.json`, list migration SQL files, and check git diff against upstream [.claude/skills/rebase-drizzle-migration/SKILL.md:20-36]().
2. **Upstream Checkout**: Switch to `upstream/main` and run migrations to establish a clean baseline [.claude/skills/rebase-drizzle-migration/SKILL.md:62-78]().
3. **Branch Cleanup**: Remove conflicting branch-specific SQL migration files and associated snapshots (`packages/db/drizzle/meta/NNNN_snapshot.json`). Restore `_journal.json` from `upstream/main` [.claude/skills/rebase-drizzle-migration/SKILL.md:92-110]().
4. **Regeneration**: Run `bun run db:migrations:generate` to produce a clean incremental migration file for the branch's schema modifications [.claude/skills/rebase-drizzle-migration/SKILL.md:141-149]().
5. **Verification**: Apply the migration via `drizzle-kit migrate`, run typechecks (`bun run typecheck`), and execute test suites (`bun --bun run test`) [.claude/skills/rebase-drizzle-migration/SKILL.md:153-176]().

Sources: [.claude/skills/rebase-drizzle-migration/SKILL.md]()

---

# Page: oRPC and Effect RPC Contracts

# oRPC and Effect RPC Contracts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/effect-program-design/references/TYPESCRIPT_CONTRACTS.md](.claude/skills/effect-program-design/references/TYPESCRIPT_CONTRACTS.md)
- [.claude/skills/migrate-orpc-to-effect/SKILL.md](.claude/skills/migrate-orpc-to-effect/SKILL.md)
- [.claude/skills/migrate-orpc-to-effect/references/find-candidates.md](.claude/skills/migrate-orpc-to-effect/references/find-candidates.md)

</details>



## Purpose and Scope

This page documents the type-safe contract definitions and remote procedure call (RPC) architectures used across the HumanLayer (RIPTIDE) monorepo. Specifically, it covers:
- **`contracts/riptide-api-contract`**: The dual API-side and daemon-side oRPC router hierarchies, input/output validation, and OpenAPI generation.
- **`contracts/riptide-electron-rpc`**: Effect RPC contracts mediating communication between the Electron main process and renderer applications.

---

## 1. Dual API-side and Daemon-side Hierarchies (`contracts/riptide-api-contract`)

The RIPTIDE backend and daemon split their remote procedures into two distinct hierarchical namespaces managed via `oRPC`:
1. **API-side Contracts (`api`)**: Handles cloud-hosted operations, organization settings, user authentication (WorkOS), billing, and multi-tenant resource queries.
2. **Daemon-side Contracts (`daemon`)**: Handles local host operations, agent process spawning (Claude Code, Codex, OpenCode, Pi), worktree management, file system access, and local approvals.

### Diagram: oRPC Router Hierarchy & Contract Boundaries

```mermaid
flowchart TB
    Client["Client App<br/>(riptide-ui / riptide-cloud)"]
    
    subgraph "contracts/riptide-api-contract"
        RootRouter["Root oRPC Router"]
        APIHierarchy["API Namespace<br/>(Organization / Auth / Billing)"]
        DaemonHierarchy["Daemon Namespace<br/>(Local Agent / Worktree / Approval)"]
    end
    
    subgraph "apps/riptide-api"
        ApiServer["Hono HTTP Adapter<br/>apps/riptide-api/src/app.ts"]
        EffectBase["Effect Bases<br/>effectOrpcBaseOrganizationRequired<br/>effectOrpcDaemonBase"]
    end
    
    Client -->|"oRPC HTTP Request"| ApiServer
    ApiServer -->|"Dispatches"| RootRouter
    RootRouter -->|"Routes"| APIHierarchy
    RootRouter -->|"Routes"| DaemonHierarchy
    APIHierarchy -->|"Implements via"| EffectBase
    DaemonHierarchy -->|"Implements via"| EffectBase
```
**Sources:**  
- [.claude/skills/migrate-orpc-to-effect/SKILL.md:75-85]()
- [apps/riptide-api/src/orpc/effect-base.ts:1-50]()

---

## 2. Effect-Backed Procedures and Bases

Procedures in `riptide-api` are migrating from classic asynchronous handlers to Effect-backed implementations (`.effect.ts`) [.claude/skills/migrate-orpc-to-effect/SKILL.md:1-15](). These procedures bind directly to Effect services (`PostgresDb`, `S3`, `StripeService`) through strict runtime layers [.claude/skills/migrate-orpc-to-effect/SKILL.md:28-35]().

### Procedure Bases Mapping

| Classic Base | Effect Base Equivalent | Target Domain |
|--------------|------------------------|---------------|
| `apiBaseOrgRequired` | `effectOrpcBaseOrganizationRequired` | Authenticated organization routes [.claude/skills/migrate-orpc-to-effect/SKILL.md:77-80]() |
| `apiBasePublic` | `effectOrpcBasePublic` | Unauthenticated public endpoints [.claude/skills/migrate-orpc-to-effect/SKILL.md:78-81]() |
| `apiBaseForOrganizationAdmin` | `effectOrpcBaseForOrganizationAdmin` | Admin-only operations [.claude/skills/migrate-orpc-to-effect/SKILL.md:80-82]() |
| `daemonBase` | `effectOrpcDaemonBase` | Local daemon integration routes [.claude/skills/migrate-orpc-to-effect/SKILL.md:81-83]() |

**Sources:**  
- [.claude/skills/migrate-orpc-to-effect/SKILL.md:75-85]()

---

## 3. Electron Main-to-Renderer RPC (`contracts/riptide-electron-rpc`)

Desktop shells built using Electron (`apps/riptide-electron`) utilize Effect RPC (`@effect/rpc`) to bridge the Electron main process and the renderer window securely without relying on insecure IPC message passing.

### Diagram: Electron Effect RPC Data Flow

```mermaid
flowchart TB
    subgraph "Renderer Process"
        UIComponent["React Component<br/>riptide-ui"]
        RPCClient["Effect RPC Client<br/>contracts/riptide-electron-rpc"]
    end
    
    subgraph "Main Process"
        IPCBridge["Electron IPC Transport"]
        RPCServer["Effect RPC Server<br/>apps/riptide-electron/src/main"]
        SystemHandlers["System / Shell Handlers<br/>(Dialog / Window / Native)"]
    end
    
    UIComponent -->|"Invokes Effect Router"| RPCClient
    RPCClient -->|"Serialized IPC Payload"| IPCBridge
    IPCBridge -->|"Dispatches"| RPCServer
    RPCServer -->|"Executes Effect Program"| SystemHandlers
    SystemHandlers -->|"Typed Result / Error Channel"| RPCServer
    RPCServer -->|"Returns Response"| RPCClient
    RPCClient -->|"Yields Result"| UIComponent
```
**Sources:**  
- [apps/riptide-api/src/effects/app-runtime.ts:1-25]()
- [.claude/skills/migrate-orpc-to-effect/SKILL.md:95-160]()

---

# Page: Electric SQL Sync and the Electric Proxy

# Electric SQL Sync and the Electric Proxy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/effect-program-design/references/STREAMS.md](.claude/skills/effect-program-design/references/STREAMS.md)
- [.github/workflows/arm-container-electric-proxy.yml](.github/workflows/arm-container-electric-proxy.yml)

</details>



## Purpose and Scope

This page documents the real-time synchronization architecture of the HumanLayer (RIPTIDE) monorepo, focusing on `apps/riptide-electric-proxy` and `packages/sync`. It details how Postgres database changes are synchronized to the client via Electric SQL shape streams, how shape authorization is enforced at the proxy layer, and how client applications leverage TanStack DB collection utilities to manage reactive local state.

**Scope**: Electric proxy routing, shape authorization rules, Postgres logical replication via Electric SQL, package-level sync utilities (`packages/sync`), and client-side collection subscription patterns.

Sources: [.github/workflows/arm-container-electric-proxy.yml:1-33]()

---

## Electric Proxy Architecture (`apps/riptide-electric-proxy`)

The `apps/riptide-electric-proxy` service acts as an intermediate authorization and routing layer between Electric SQL shape streams and client consumers. Because Electric SQL streams shape-based database replicas directly from PostgreSQL, the proxy intercepts requests to validate tenant access, organization membership, and row-level shape permissions before allowing data replication to proceed.

```mermaid
graph TD
    subgraph "Client Boundary"
        Client["Client Application / UI"]
    end

    subgraph "apps/riptide-electric-proxy"
        Proxy["Electric Proxy Router"]
        Auth["Shape Authorization & Token Validation"]
    end

    subgraph "Data Tier"
        Electric["Electric SQL Server"]
        Postgres[(PostgreSQL + Drizzle)]
    end

    Client -->|HTTP / Shape Request| Proxy
    Proxy --> Auth
    Auth -->|Validated Request| Electric
    Electric -->|Logical Replication| Postgres
```

Sources: [.github/workflows/arm-container-electric-proxy.yml:1-33](), [.claude/skills/effect-program-design/references/STREAMS.md:1-20]()

### Proxy Containerization and Build Pipeline

The proxy service is containerized for multi-architecture deployments, including ARM64 environments (`linux/arm64`), ensuring parity between local development stacks and cloud deployments.

```mermaid
classDiagram
    class BuildWorkflow {
        +run_id: workflow_dispatch
        +paths: apps/riptide-electric-proxy/**
        +paths: packages/db/**
        +paths: packages/logger/**
    }

    class DockerBuildX {
        +platform: linux/arm64
        +output: cacheonly
        +file: apps/riptide-electric-proxy/Dockerfile
    }

    BuildWorkflow --> DockerBuildX : triggers
```

Sources: [.github/workflows/arm-container-electric-proxy.yml:1-33]()

Sources: [.github/workflows/arm-container-electric-proxy.yml:1-33]()

---

## Shape Authorization and Replication Streams

Electric SQL relies on the concept of "shapes" — declarative queries over PostgreSQL tables that define subsets of data to synchronize to clients. The proxy enforces security policies over these shapes by inspecting query parameters, tenant headers, and authentication claims.

### Long-Lived Streams and Consumer Patterns

Real-time sync relies on continuous stream processing. Following Effect-based concurrency and stream design patterns across the monorepo, synchronization consumers manage backpressure, disconnection recovery, and resource safety.

```mermaid
sequenceDiagram
    participant Client as TanStack DB Client
    participant Proxy as apps/riptide-electric-proxy
    participant Electric as Electric SQL
    participant DB as PostgreSQL

    Client->>Proxy: Request Shape Stream (Table + Filters)
    Proxy->>Proxy: Verify Token & Shape Authorization
    alt Authorized
        Proxy->>Electric: Forward Shape Request
        Electric->>DB: Query Shape & Establish Replication
        DB-->>Electric: WAL / Changes
        Electric-->>Proxy: Shape Stream Chunks
        Proxy-->>Client: Real-time SSE / Stream Chunks
    else Unauthorized
        Proxy-->>Client: 403 Forbidden
    end
```

Sources: [.github/workflows/arm-container-electric-proxy.yml:1-33](), [.claude/skills/effect-program-design/references/STREAMS.md:60-110]()

Sources: [.github/workflows/arm-container-electric-proxy.yml:1-33](), [.claude/skills/effect-program-design/references/STREAMS.md:60-110]()

---

## TanStack DB Collection Utilities (`packages/sync`)

Client applications and daemons coordinate local state through `packages/sync`, which bridges Electric SQL shape streams into TanStack DB collections. This allows React components and background services to query local reactive databases that automatically stay synchronized with PostgreSQL.

### Collection Synchronization Flow

```mermaid
graph TD
    subgraph "packages/sync"
        SyncManager["SyncManager / Collection Manager"]
        Store["TanStack DB Local Store"]
    end

    subgraph "External Transport"
        Stream["Electric Shape Stream"]
    end

    Stream -->|Raw Change Events| SyncManager
    SyncManager -->|Decode & Validate| Store
    Store -->|Reactive Queries| UI["React Components / UI"]
```

Sources: [.claude/skills/effect-program-design/references/STREAMS.md:1-35]()

Sources: [.claude/skills/effect-program-design/references/STREAMS.md:1-35]()

---

## Client-Side Collection Patterns

Clients interact with synchronized data via declarative hooks and collection wrappers provided by `packages/sync`. These patterns ensure that optimistic updates, conflict resolution, and offline caching operate seamlessly over Electric SQL shapes.

### Code Entity Mapping: Sync and Proxy Integration

The following diagram associates the logical synchronization layers with their respective code paths and architectural components in the monorepo.

```mermaid
classDiagram
    class ArmContainerWorkflow {
        <<GitHub Action>>
        +paths: apps/riptide-electric-proxy/**
        +runs-on: ubuntu-24.04-arm
    }

    class StreamModule {
        <<Effect Stream>>
        +Stream<A, E, R>
        +paginate()
        +runDrain()
    }

    class ElectricProxyService {
        <<Proxy Service>>
        +Dockerfile
        +Route Validation
    }

    ArmContainerWorkflow --> ElectricProxyService : builds
    ElectricProxyService ..> StreamModule : consumes shape streams
```

Sources: [.github/workflows/arm-container-electric-proxy.yml:1-33](), [.claude/skills/effect-program-design/references/STREAMS.md:1-20]()

Sources: [.github/workflows/arm-container-electric-proxy.yml:1-33](), [.claude/skills/effect-program-design/references/STREAMS.md:1-20]()

---

# Page: Durable Streams and Collaborative Editing

# Durable Streams and Collaborative Editing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/effect-program-design/references/STREAMS.md](.claude/skills/effect-program-design/references/STREAMS.md)
- [.claude/skills/sync/durable-streams-yjs/SKILL.md](.claude/skills/sync/durable-streams-yjs/SKILL.md)

</details>



This page covers the implementation and architecture of real-time collaborative editing and event streaming within the HumanLayer (RIPTIDE) ecosystem, specifically examining `packages/streams`, `packages/y-durable-streams`, and `docker/durable-streams-server`. 

The durable streams architecture enables robust, scalable real-time synchronization of collaborative documents (such as shared plans, agent editing sessions, and collaborative notes) over standard HTTP (using Server-Sent Events or long-polling) rather than dedicated WebSocket infrastructure, integrated with Y.js CRDTs (.claude/skills/sync/durable-streams-yjs/SKILL.md:7-12).

Sources: [.claude/skills/sync/durable-streams-yjs/SKILL.md:1-174]()

---

## 1. Durable Streams Engine and Protocol

The durable streams server (`docker/durable-streams-server`) and client-side stream utilities (`packages/streams`) provide append-only, durable event logs over HTTP. Unlike traditional WebSocket setups that require persistent bidirectional socket servers and complex reconnection logic, durable streams leverage standard HTTP primitives:

- **Transports:** Supports both Server-Sent Events (`transport: "sse"`) for low-latency streaming and HTTP long-polling (`transport: "long-poll"`) for restricted network topologies [.claude/skills/sync/durable-streams-yjs/SKILL.md:26-32].
- **Content Types:** Y.js synchronization streams strictly enforce binary payloads (`application/octet-stream`) using `lib0` `VarUint8Array` framing rather than JSON [.claude/skills/sync/durable-streams-yjs/SKILL.md:118-142].
- **Persistence:** Stream history is retained on the server, allowing clients to catch up on missed state updates upon reconnection without relying on complex sync state machines.

Sources: [.claude/skills/sync/durable-streams-yjs/SKILL.md:7-44]()

---

## 2. Y.js over Durable Streams (`packages/y-durable-streams`)

Collaborative editing relies on `packages/y-durable-streams`, which bridges Y.js CRDT documents (`Y.Doc`) and presence awareness (`Awareness`) with HTTP durable streams [.claude/skills/sync/durable-streams-yjs/SKILL.md:13-34].

### Core Provider Architecture

The primary integration class is `DurableStreamsProvider`, which accepts a `Y.Doc` instance alongside configuration objects for the document update stream and the awareness (presence) stream [.claude/skills/sync/durable-streams-yjs/SKILL.md:23-34]:

```typescript
const provider = new DurableStreamsProvider({
  doc,
  documentStream: {
    url: "https://your-server.com/v1/stream/doc-updates",
    transport: "sse",
  },
  awarenessStream: {
    url: "https://your-server.com/v1/stream/doc-awareness",
    protocol: awareness,
    transport: "sse",
  },
})
```

### Lifecycle and Dynamic Authentication

The provider manages connection state (`"disconnected" | "connecting" | "connected"`), emits sync status events, and supports dynamic authorization headers via callback functions [.claude/skills/sync/durable-streams-yjs/SKILL.md:36-43, 83-97]:

- **Manual Control:** Instantiation with `connect: false` allows deferred connection setup, while `disconnect()` pauses streams without destroying internal bindings [.claude/skills/sync/durable-streams-yjs/SKILL.md:64-81].
- **Complete Cleanup:** Calling `provider.destroy()` removes all document and awareness listeners, stops active network connections, and clears the 15-second awareness heartbeat interval [.claude/skills/sync/durable-streams-yjs/SKILL.md:144-166].
- **Auth Headers:** Headers can be evaluated dynamically on each request cycle, ensuring short-lived access tokens remain fresh [.claude/skills/sync/durable-streams-yjs/SKILL.md:83-97].

Sources: [.claude/skills/sync/durable-streams-yjs/SKILL.md:13-97]()

---

## 3. System Architecture and Component Mapping

The following diagram maps the natural language conceptual entities of the collaborative editing stack to their concrete code implementations and server endpoints.

### Architecture Mapping Diagram

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
    DocSync["CollaborativeDocumentSync"]
    Presence["UserPresenceAndAwareness"]
    ServerStorage["DurableLogStorage"]
  end

  subgraph "CodeEntitySpace"
    Provider["DurableStreamsProvider"]
    YDoc["Y.Doc and Awareness"]
    StreamServer["docker/durable-streams-server"]
  end

  DocSync -->|Managed By| Provider
  Presence -->|Uses Protocol| YDoc
  ServerStorage -->|Backed By| StreamServer
  Provider -->|SSE / Long-Poll| StreamServer
```

Sources: [.claude/skills/sync/durable-streams-yjs/SKILL.md:13-43]()

---

## 4. Data Flow and Lifecycle Execution

When a client connects to a collaborative document, document updates and cursor awareness flow through the HTTP durable stream transport layer.

### Data Flow Diagram

```mermaid
graph TD
  Start["DurableStreamsProvider.connect"] --> InitDoc["Initialize Y.Doc Sync"]
  Start --> InitAw["Initialize Awareness Protocol"]
  
  InitDoc --> SubDoc["Open SSE/LongPoll Connection to documentStream"]
  InitAw --> SubAw["Open SSE/LongPoll Connection to awarenessStream"]

  SubDoc --> RxBinary["Receive lib0 VarUint8Array Binary Stream"]
  RxBinary --> ApplyCRDT["Apply Updates to Y.Doc"]

  SubAw --> Heartbeat["Run 15s Awareness Heartbeat Timer"]
  Heartbeat --> BroadcastPresence["Sync Cursor and User State"]

  Destroy["DurableStreamsProvider.destroy"] --> CleanUp["Remove Listeners & Clear Heartbeat"]
```

Sources: [.claude/skills/sync/durable-streams-yjs/SKILL.md:64-166]()

---

# Page: Shared Schemas and Session SDK Packages

# Shared Schemas and Session SDK Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/effect-program-design/references/SCHEMA_DATA_MODELING.md](.claude/skills/effect-program-design/references/SCHEMA_DATA_MODELING.md)
- [.claude/skills/effect-program-design/references/TYPESCRIPT_CONTRACTS.md](.claude/skills/effect-program-design/references/TYPESCRIPT_CONTRACTS.md)

</details>



## Purpose and Scope

This page documents the architecture and implementation of `packages/schemas` and the `session-sdk-*` package family within the RIPTIDE monorepo. These packages establish the foundational, strongly-typed data models, validation contracts, model-provider configurations, and modular session capabilities (base abstractions, session lifecycle, tool execution, diff tracking, artifacts, and authentication) utilized across coding agents, plugins, daemons, and APIs.

Sources: [.claude/skills/effect-program-design/references/SCHEMA_DATA_MODELING.md:1-29]()

---

## `packages/schemas`: Coding-Agent and Model-Provider Schemas

`packages/schemas` defines the canonical data structures for coding agents (such as Claude Code, Codex, OpenCode, and Pi) and model provider configurations. Built using Effect Schema (`effect/Schema`), these schemas ensure that untrusted external payloads, configuration files, and RPC boundaries are safely parsed into domain models before entering core application logic.

### Schema Modeling Strategies

The package applies strict schema selection rules to balance type precision with runtime performance:
1. **Ordinary Records**: Modeled via `Schema.Struct` paired with a same-name TypeScript interface `.claude/skills/effect-program-design/references/SCHEMA_DATA_MODELING.md:30-43` to maintain navigable types without redundant field declarations.
2. **Scalar IDs**: Constrained scalar strings combined with `Schema.brand` [.claude/skills/effect-program-design/references/SCHEMA_DATA_MODELING.md:50-54] to prevent positional argument swaps across service boundaries.
3. **Tagged Unions**: External or internal discriminated unions (such as model provider events or agent tool invocation states) mapped via `Schema.TaggedUnion` or `Schema.toTaggedUnion` [.claude/skills/effect-program-design/references/SCHEMA_DATA_MODELING.md:85-103].

### Boundary Decoding

All external inputs—such as raw JSON responses from model providers or CLI arguments from agent processes—are decoded using `Schema.decodeUnknownEffect` [.claude/skills/effect-program-design/references/SCHEMA_DATA_MODELING.md:123-127]. This translates encoded payloads into domain models while raising `SchemaError` into the Effect error channel for adapter-level handling.

```ts
import * as Schema from "effect/Schema"

export const ModelProviderConfig = Schema.Struct({
  providerId: Schema.String,
  modelName: Schema.NonEmptyString,
  temperature: Schema.optionalKey(Schema.Number),
})
export interface ModelProviderConfig extends Schema.Schema.Type<typeof ModelProviderConfig> {}
```

Sources: [.claude/skills/effect-program-design/references/SCHEMA_DATA_MODELING.md:1-149]

---

## The Session SDK Family (`session-sdk-*`)

The `session-sdk-*` family is a modular collection of packages designed to decouple agent execution mechanics from specific UI shells, daemon runtimes, or hosting environments. They provide cohesive building blocks for session management, tool execution, diff computation, artifact generation, and authentication.

### Package Breakdown

1. **`session-sdk-base`**: Establishes core types, common error definitions, primitive branding, and shared utility interfaces required by all downstream SDK modules.
2. **`session-sdk-sessions`**: Manages session state transitions, lifecycle event emitters, and coordination hooks for tasks running inside worktrees.
3. **`session-sdk-tools`**: Defines tool declaration schemas, permission request structs, and execution result contracts for coding agents interacting with the host environment.
4. **`session-sdk-diffs`**: Encapsulates worktree diff parsing, file patch representations, and incremental change analysis structures.
5. **`session-sdk-artifacts`**: Standardizes the capture, storage reference models, and metadata tagging of generated outputs (such as summaries, research notes, and PR descriptions).
6. **`session-sdk-auth`**: Handles authentication handshakes, token refreshment routines, and credential injection for model providers and daemon communication.

Sources: [.claude/skills/effect-program-design/references/TYPESCRIPT_CONTRACTS.md:1-87]()

---

## Data Flow and Integration Architecture

The following diagrams illustrate how untrusted payloads flow through `packages/schemas` into validated domain types, and how the `session-sdk-*` packages interoperate during agent session execution.

### Diagram 1: Schema Boundary Decoding Flow

```mermaid
graph TD
  A["UntrustedExternalPayload"] -->|Schema.decodeUnknownEffect| B["packages/schemas: ModelProviderConfig"]
  B -->|Domain Validation| C["Effect Service Runtime"]
  C -->|Type-safe Execution| D["session-sdk-tools: ToolInvocation"]
```

Sources: [.claude/skills/effect-program-design/references/SCHEMA_DATA_MODELING.md:123-147]()

### Diagram 2: Session SDK Interoperability

```mermaid
graph TD
  Base["session-sdk-base"] --> Sessions["session-sdk-sessions"]
  Base --> Tools["session-sdk-tools"]
  Sessions --> Diffs["session-sdk-diffs"]
  Sessions --> Artifacts["session-sdk-artifacts"]
  Tools --> Auth["session-sdk-auth"]
  Sessions --> Daemon["riptide-daemon Runtime"]
```

Sources: [.claude/skills/effect-program-design/references/TYPESCRIPT_CONTRACTS.md:72-87]()

---

# Page: Agent Sessions and Workflows

# Agent Sessions and Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/context-shards/auto-advance.md](.agents/context-shards/auto-advance.md)

</details>



## Purpose and Scope

This page provides a high-level overview of how agent sessions are created, advanced, approved, and reviewed across the API, daemon, and UI layers within the HumanLayer (RIPTIDE) monorepo. 

As a parent page, this document summarizes core concepts and links to detailed child pages for each sub-topic. For comprehensive technical details, consult the corresponding child pages:
- [Session Lifecycle](#4.1)
- [Auto-Advance Engine](#4.2)
- [Approvals and Human Oversight](#4.3)
- [RPI Workflow Skills](#4.4)
- [Agent Plugins and Extensions](#4.5)

---

## 4.1 Session Lifecycle

Agent sessions in RIPTIDE represent individual runs of coding agents (such as Claude Code, Codex, OpenCode, or Pi) bound to tasks and project worktrees. Sessions are initiated from tasks via API calls to the daemon, which spawns the underlying agent process, monitors execution, records conversation events, and transitions states until reaching terminal conditions or pausing at `ready_for_input`.

For a thorough breakdown of session states, daemon-side process spawning, status transitions, and automated session summarization, see [Session Lifecycle](#4.1).

Sources: [.agents/context-shards/auto-advance.md:3-4]()

---

## 4.2 Auto-Advance Engine

The auto-advance engine automatically launches subsequent RPI (Research-Plan-Implement) workflow sessions when a completed session reaches `ready_for_input` and the corresponding task or user setting is enabled. 

### Backend Flow and Transition Logic

The backend evaluation engine checks task configurations, user settings, and worktree timing overrides before triggering downstream sessions [.agents/context-shards/auto-advance.md:1-51]().

```mermaid
flowchart TD
    A["SessionBecomesReadyForInput"] --> B["checkAutoAdvance"]
    B --> C["LoadSessionTaskAndSettings"]
    C --> D["ResolveEffectiveFlags"]
    D --> E["IterateTransitionTable"]
    E --> F{"FlagEnabled"}
    F -- "no" --> E
    F -- "yes" --> G{"SessionHasSourceLabel"}
    G -- "no" --> E
    G -- "yes" --> H{"CompletionDetected"}
    H -- "artifact or next-step" --> I{"DedupSessionExists"}
    H -- "no" --> E
    I -- "yes" --> E
    I -- "no" --> J["CreateNextLaunchSession"]
```
Sources: [.agents/context-shards/auto-advance.md:15-30]()

### Auto-Advance Transition Table

| Flag | Source Label | Default Destination | Skill |
| --- | --- | --- | --- |
| `auto_advance_questions_to_research` | `rpi:research-questions` | `rpi:research` | `rpi:create-research` |
| `auto_advance_research_to_design` | `rpi:research` | `rpi:design` | `rpi:create-design-discussion` |
| `auto_advance_plan_to_worktree` | `rpi:plan` | `rpi:worktree-setup` | `rpi:setup-worktree` |
| `auto_advance_worktree_to_implementation` | `rpi:worktree-setup` | `rpi:implementation` | `rpi:implement-plan` |
| `auto_advance_implementation_to_pr` | `rpi:implementation` | `rpi:describe-pr` | `rpi:describe-pr` |

Sources: [.agents/context-shards/auto-advance.md:32-40]()

### Natural Language Space to Code Entity Space

```mermaid
flowchart LR
    NL["NaturalLanguageAutoAdvanceToggle"] --> UI["SidebarWidgetAutoAdvance.tsx"]
    UI --> Lib["workflow-auto-advance.ts"]
    Lib --> API["check-auto-advance.ts"]
    API --> DB["DatabaseTaskAndUserSettings"]
```
Sources: [.agents/context-shards/auto-advance.md:7-11]()

For full details on transition tables, worktree timing overrides (`now`, `later`, `never`), and UI visibility logic via `getVisibleAutoAdvanceToggles`, see [Auto-Advance Engine](#4.2).

Sources: [.agents/context-shards/auto-advance.md:42-76](), [apps/riptide-api/src/orpc/daemon/sessions/check-auto-advance.ts](), [apps/riptide-ui/src/lib/workflow-auto-advance.ts](), [apps/riptide-ui/src/components/sidebar-widget/SidebarWidgetAutoAdvance.tsx](), [apps/riptide-ui/src/routes/_app/tasks/$taskId.tsx]()

---

## 4.3 Approvals and Human Oversight

When coding agents request permissions to execute sensitive tool calls, the requests flow through the `riptide-api` approvals domain to human oversight surfaces in the web and desktop UI. Humans can review parameters, grant approvals, deny requests, or leave feedback.

For details on how tool-permission requests are routed and handled, see [Approvals and Human Oversight](#4.3).

Sources: [.agents/context-shards/auto-advance.md:3-4]()

---

## 4.4 RPI Workflow Skills

The RPI (Research-Plan-Implement) framework is implemented via specialized skills located in `apps/riptide-rpi-claude-plugin`. These guide agents through research, design discussion, plan formulation, worktree setup, implementation, and PR description generation.

For details on stage transitions and artifact conventions, see [RPI Workflow Skills](#4.4).

Sources: [.agents/context-shards/auto-advance.md:3-4]()

---

## 4.5 Agent Plugins and Extensions

External agent integrations are wrapped by plugins and extensions—including `apps/riptide-claude-code-plugin`, `riptide-opencode-plugin`, `apps/riptide-pi-extension`, and `apps/riptide-humanlayer-claude-plugin`. These plugins provide hooks that mirror external agent sessions into the HumanLayer ecosystem.

For details on plugin architecture and event hooks, see [Agent Plugins and Extensions](#4.5).

Sources: [.agents/context-shards/auto-advance.md:3-4]()

---

# Page: Session Lifecycle

# Session Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/context-shards/auto-advance.md](.agents/context-shards/auto-advance.md)
- [CLAUDE.md](CLAUDE.md)

</details>



## Purpose and Scope

This document details the session lifecycle management system within the HumanLayer RIPTIDE architecture. It covers session creation originating from tasks, daemon-side process management and spawning for various coding agents (Claude Code, Codex, OpenCode, and Pi), status transitions including `ready_for_input`, and session summarization combined with the auto-advance engine.

Sources: [CLAUDE.md:13-22](), [.agents/context-shards/auto-advance.md:1-12]()

## Session Creation from Tasks

Sessions in RIPTIDE are created in response to user actions or automated workflows tied to tasks. Tasks reside in PostgreSQL and are synchronized to the daemon via Electric SQL and TanStack DB. When a task initiates an RPI (Research-Plan-Implement) workflow stage, the API or daemon constructs a new session entity linked to the task ID.

```mermaid
flowchart TD
    Task["Task Entity in Postgres DB"] -->|Sync via Electric Proxy| DaemonSync["TanStack DB in riptide-daemon"]
    DaemonSync -->|Triggers Creation| ApiEndpoint["riptide-api Session Route"]
    ApiEndpoint -->|Persists| DbSession["Database Session Record"]
```

Sources: [CLAUDE.md:13-22](), [.agents/context-shards/auto-advance.md:7-12]()

## Daemon-Side Process Spawning

The `apps/riptide-daemon` package runs as a Bun + TypeScript daemon on user hosts [CLAUDE.md:16](). It monitors database state changes synchronized through Electric SQL [CLAUDE.md:16]() and manages external coding agent processes.

### Supported Agent Runtimes

The daemon handles process execution and monitoring for multiple agent backends:
- **Claude Code**: Managed interactive sessions with MCP server injection.
- **Codex**: Automated or semi-interactive code generation processes.
- **OpenCode**: Open-source coding agent integrations.
- **Pi**: Specialized workflow and extension agents.

```mermaid
flowchart TD
    Daemon["apps/riptide-daemon"] -->|Watches DB Sync| SessionRecord["Session Record"]
    SessionRecord -->|Spawns Process| AgentRuntime{{"Agent Runtime Selector"}}
    AgentRuntime -->|Claude Code| ClaudeProc["Claude Code Process"]
    AgentRuntime -->|Codex| CodexProc["Codex Process"]
    AgentRuntime -->|OpenCode| OpenCodeProc["OpenCode Process"]
    AgentRuntime -->|Pi| PiProc["Pi Process"]
```

Sources: [CLAUDE.md:13-22]()

## Status Transitions and `ready_for_input`

Sessions progress through a deterministic state machine managed by the backend APIs and daemon handlers. A critical state in this lifecycle is `ready_for_input`, which indicates that the agent has completed a unit of work, encountered a decision point, or generated a artifact/next-step suggestion.

When a session reaches `ready_for_input`, it triggers evaluation by the auto-advance engine [(.agents/context-shards/auto-advance.md:3-4)]().

Sources: [.agents/context-shards/auto-advance.md:1-12]()

## Session Summarization and Auto-Advance Integration

The auto-advance system automates the transition from one RPI workflow stage to the next once a session completes and reaches `ready_for_input` [(.agents/context-shards/auto-advance.md:1-4)](). 

### Backend Auto-Advance Flow

The core backend engine located at `apps/riptide-api/src/orpc/daemon/sessions/check-auto-advance.ts` resolves user settings, checks transition tables, and prevents duplicate session launches using dedup labels [(.agents/context-shards/auto-advance.md:7-30)]().

```mermaid
flowchart TD
    SessionReady["Session ready_for_input"] -->|Invokes| CheckAutoAdvance["checkAutoAdvance()"]
    CheckAutoAdvance -->|Loads| ConfigData["Load session, task, task_user_settings, user_settings"]
    ConfigData -->|Resolves Flags| EffectiveFlags["Resolve effective flags: user override ?? task default"]
    EffectiveFlags -->|Iterates| TransitionTable["Transition Table Evaluation"]
    TransitionTable -->|Checks Dedup| DedupCheck{{"Dedup session exists?"}}
    DedupCheck -- Yes --> Skip["Skip Launch"]
    DedupCheck -- No --> Launch["Create Next Launch Session"]
```

Sources: [.agents/context-shards/auto-advance.md:7-30]()

### Transition Table and Plan Semantics

The transition table maps workflow flags and source labels to their default destinations and skills:

| Flag | Source label | Default destination | Skill |
| --- | --- | --- | --- |
| `auto_advance_questions_to_research` | `rpi:research-questions` | `rpi:research` | `rpi:create-research` |
| `auto_advance_research_to_design` | `rpi:research` | `rpi:design` | `rpi:create-design-discussion` |
| `auto_advance_plan_to_worktree` | `rpi:plan` | `rpi:worktree-setup` | `rpi:setup-worktree` |
| `auto_advance_worktree_to_implementation` | `rpi:worktree-setup` | `rpi:implementation` | `rpi:implement-plan` |
| `auto_advance_implementation_to_pr` | `rpi:implementation` | `rpi:describe-pr` | `rpi:describe-pr` |

Sources: [.agents/context-shards/auto-advance.md:34-41]()

Plan auto-advance semantics utilize `tasks.worktree_timing` (`later`, `now`, or `never`) to determine whether a plan flows through a deferred worktree session or directly to implementation [(.agents/context-shards/auto-advance.md:42-50)]().

Sources: [.agents/context-shards/auto-advance.md:32-51]()

---

# Page: Auto-Advance Engine

# Auto-Advance Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/context-shards/auto-advance.md](.agents/context-shards/auto-advance.md)

</details>



## Purpose and Scope

The Auto-Advance Engine automates the RPI (Research-Plan-Implement) workflow sequence by automatically launching subsequent agent sessions when a completed session reaches the `ready_for_input` status. This page covers the transition-table implementation, task-level versus user-specific setting resolution, worktree timing overrides (`worktree_timing`), duplicate session prevention (dedup labels), and the UI visibility logic governed by `getVisibleAutoAdvanceToggles`.

Sources: [.agents/context-shards/auto-advance.md:1-4]()

---

## 1. Backend Engine and Flow

The backend auto-advance execution path is anchored in `apps/riptide-api/src/orpc/daemon/sessions/check-auto-advance.ts`. When a session transitions to `ready_for_input`, the engine evaluates the current session state against task configurations, user overrides, and completion artifacts.

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        A["ready_for_input event"] --> B["checkAutoAdvance()"]
        B --> C["loadSessionAndSettings()"]
        C --> D["resolveEffectiveFlags()"]
        D --> E["iterateTransitionTable()"]
        E --> F{"flagEnabled?"}
        F -- "no" --> E
        F -- "yes" --> G{"hasSourceLabel?"}
        G -- "no" --> E
        G -- "yes" --> H{"completionDetected?"}
        H -- "artifact or suggestion" --> I{"dedupSessionExists?"}
        H -- "no" --> E
        I -- "yes" --> E
        I -- "no" --> J["createNextLaunchSession()"]
    end
```
*Diagram 1: Backend execution flow mapping event triggers to `checkAutoAdvance` routines.*

Sources: [.agents/context-shards/auto-advance.md:7-30]()

---

## 2. Transition Table and Setting Resolution

Auto-advance behavior is driven by a declarative transition table mapping source labels, target destinations, and execution skills. Defaults are configured per task (`tasks`), but can be overridden on a per-user basis via `task_user_settings`. User-specific records take precedence over task defaults.

| Flag Name | Source Label | Default Destination | Skill |
| --- | --- | --- | --- |
| `auto_advance_questions_to_research` | `rpi:research-questions` | `rpi:research` | `rpi:create-research` |
| `auto_advance_research_to_design` | `rpi:research` | `rpi:design` | `rpi:create-design-discussion` |
| `auto_advance_plan_to_worktree` | `rpi:plan` | `rpi:worktree-setup` | `rpi:setup-worktree` |
| `auto_advance_worktree_to_implementation` | `rpi:worktree-setup` | `rpi:implementation` | `rpi:implement-plan` |
| `auto_advance_implementation_to_pr` | `rpi:implementation` | `rpi:describe-pr` | `rpi:describe-pr` |

Sources: [.agents/context-shards/auto-advance.md:11-12, 34-41]()

---

## 3. Worktree Timing Overrides

While `auto_advance_plan_to_worktree` remains the persisted database field name for plan-stage advancement, the target destination is dynamically altered by `tasks.worktree_timing`:

- **`later`**: Preserves the default `Plan -> Worktree` transition, launching `/rpi:setup-worktree` [.agents/context-shards/auto-advance.md:46()].
- **`now`**: Bypasses worktree setup because the worktree already exists; routes `Plan -> Implementation` and launches `/rpi:implement-plan` [.agents/context-shards/auto-advance.md:47()].
- **`never`**: Bypasses worktree setup as no worktree is required; routes `Plan -> Implementation` and launches `/rpi:implement-plan` [.agents/context-shards/auto-advance.md:48()].

The backend executes these rules via `maybeOverrideAutoAdvanceTransitionFromTaskWorktreeTiming()`, modifying the transition destination strictly for `now` or `never` contexts [.agents/context-shards/auto-advance.md:50()].

Sources: [.agents/context-shards/auto-advance.md:42-51]()

---

## 4. Completion Detection and Deduplication

Before initiating a new session, the engine validates completion state and prevents redundant spawns:
- **Artifact-Based Transitions**: Inspects task artifacts for a matching frontmatter `type` [.agents/context-shards/auto-advance.md:67()].
- **Extraction-Based Transitions**: Reads `next_step_suggestions` to determine the subsequent step while preserving designated target directories [.agents/context-shards/auto-advance.md:68()].
- **Deduplication Check**: Queries the data layer for an existing session bearing the destination dedup label, aborting launch if a duplicate session is found [.agents/context-shards/auto-advance.md:69()].

Sources: [.agents/context-shards/auto-advance.md:65-70]()

---

## 5. UI Visibility Logic

The frontend manages user-facing controls through `getVisibleAutoAdvanceToggles(workflowType, worktreeTiming)` located in `apps/riptide-ui/src/lib/workflow-auto-advance.ts`. This utility filters toggles based on the active workflow structure:

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        U1["TaskSidebarWidget"] --> U2["getVisibleAutoAdvanceToggles()"]
        U2 --> V1{"workflowType?"}
        V1 -- "rpi" --> V2["Show plan toggle & implementation toggles"]
        V1 -- "oneshot" --> V3["Show implementation-to-pr only"]
        V1 -- "null" --> V4["Hide workflow toggles"]
        U2 --> V5{"worktreeTiming?"}
        V5 -- "later" --> V6["Show Worktree -> Implementation"]
        V5 -- "now / never" --> V7["Show Plan -> Implementation dynamically"]
    end
```
*Diagram 2: Mapping workflow states and timing configurations to UI toggle rendering.*

### Visibility Rules Summary:
- All guided workflows expose the `Implementation -> PR` toggle [.agents/context-shards/auto-advance.md:57()].
- The `rpi` workflow exposes the plan auto-advance switch across all timing modes [.agents/context-shards/auto-advance.md:58()].
- Combinations like `rpi + later`, `outline_only + later`, and `prd_tdd + later` display the `Worktree -> Implementation` control [.agents/context-shards/auto-advance.md:58-59()].
- When `worktree_timing` is set to `now` or `never`, the UI dynamically relabels the transition as `Plan -> Implementation` despite the underlying database field remaining `auto_advance_plan_to_worktree` [.agents/context-shards/auto-advance.md:63-64()].
- Toggles are omitted from the UI by excluding their associated change handlers rather than disabling the input elements [.agents/context-shards/auto-advance.md:74()].

Sources: [.agents/context-shards/auto-advance.md:8-10, 52-76]()

---

# Page: Approvals and Human Oversight

# Approvals and Human Oversight

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/context-shards/auto-advance.md](.agents/context-shards/auto-advance.md)
- [CLAUDE.md](CLAUDE.md)

</details>



## Purpose and Scope

The approvals domain in `riptide-api` and the UI approval surfaces in `riptide-ui` provide human oversight for AI coding agent tool executions (including Claude Code, Codex, OpenCode, and Pi). When agents request permission to execute high-stakes tool calls—such as running arbitrary shell commands or modifying critical files—the request is intercepted, transmitted through oRPC handlers and Electric SQL synchronization, presented to the human operator in the interface, and resolved before the agent execution resumes.

Sources: [CLAUDE.md:14-31]()

---

## Approvals Domain Architecture

The approval subsystem spans across several packages and applications in the monorepo:
- **`apps/riptide-api`**: Houses the oRPC router implementations and Hono server endpoints that receive tool permission requests and process human decisions [CLAUDE.md:14]().
- **`apps/riptide-daemon`**: Manages agent processes (like Claude Code) and intercepts or coordinates tool permission prompts [CLAUDE.md:16]().
- **`apps/riptide-ui`**: Provides the React and TanStack Router interface where operators inspect pending approvals and submit decisions [CLAUDE.md:21]().
- **`packages/db`**: Defines the Drizzle ORM schemas (`approvals`, `sessions`, `conversation_events`) that persist request state and audit trails [CLAUDE.md:29]().

Sources: [CLAUDE.md:14-31]()

---

## Approval Request and Resolution Flow

The following diagram illustrates how permission requests travel from the agent runtime through the API and persistence layers, and back to the user interface via Electric SQL sync.

### End-to-End Approval Flow

```mermaid
graph TD
    subgraph "Agent Runtime"
        Agent["ClaudeCode Process\n(apps/riptide-daemon)"] -->|"Triggers Tool Call"| MCP["MCP Tool Handler\n(apps/riptide-daemon)"]
    end

    subgraph "API and Storage"
        MCP -->|"oRPC Request"| ApiRoute["oRPC Approval Router\n(apps/riptide-api)"]
        ApiRoute -->|"Persists Record"| DbTable["approvals Table\n(packages/db)"]
    end

    subgraph "Sync and UI"
        DbTable -->|"Electric Proxy Stream"| Sync["TanStack DB Collection\n(apps/riptide-electric-proxy, packages/sync)"]
        Sync -->|"Realtime Update"| Ui["Approval UI Surface\n(apps/riptide-ui)"]
        Ui -->|"Submit Decision"| ApiRoute
        ApiRoute -->|"Update Status"| DbTable
        DbTable -->|"Sync Decision"| Agent
    end
```

Sources: [CLAUDE.md:14-31]()

The sequence of decision handling between the UI, API router, database, and daemon is detailed below.

### Decision Processing Sequence

```mermaid
sequenceDiagram
    participant UI as "riptide-ui Component"
    participant API as "riptide-api oRPC Router"
    participant DB as "packages/db (Postgres)"
    participant Daemon as "riptide-daemon"

    UI->>API: "SubmitApprovalDecision(approvalId, decision)"
    API->>DB: "Update approval status ('approved' | 'denied')"
    DB-->>API: "Transaction committed successfully"
    API-->>UI: "Return success response"
    DB-)Daemon: "Electric SQL sync stream update"
    Daemon->>Daemon: "Resume agent tool execution flow"
```

Sources: [CLAUDE.md:14-31]()

---

## UI Approval Surfaces (`riptide-ui`)

In `apps/riptide-ui`, pending approval requests are automatically synchronized into local state via TanStack DB collections powered by Electric SQL [CLAUDE.md:21](). 

When an agent halts execution waiting for human input:
1. The UI reacts to the new record in the `approvals` collection.
2. Dedicated UI widgets render the requested tool name, arguments (such as bash command strings or file diff targets), and context from the conversation timeline.
3. Operators can grant or deny permission with keyboard shortcuts or mouse interactions, triggering the mutation through the oRPC client [CLAUDE.md:15]().

Sources: [CLAUDE.md:15-21]()

---

## Safety Flags and Auto-Approvals

To balance safety with development velocity, the approvals system supports automation rules and safety override flags:
- **Auto-Accept Settings**: Specific sessions or tool categories can be configured to auto-approve safe operations (e.g., read-only file inspection).
- **Dangerously Skip Permissions**: Operators can enable temporary bypass flags with expiry constraints, automatically logging audit entries when active [CLAUDE.md:14-31]().
- **Event Correlation**: Approval records are correlated with conversation events in `packages/db` so that UI timelines display approval prompts inline with the exact assistant turn that triggered them [CLAUDE.md:29]().

Sources: [CLAUDE.md:14-31]()

---

# Page: RPI Workflow Skills

# RPI Workflow Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/grind-design-discussion/SKILL.md](.claude/skills/grind-design-discussion/SKILL.md)
- [.claude/skills/grind-design-discussion/references/design_discussion_final_answer.md](.claude/skills/grind-design-discussion/references/design_discussion_final_answer.md)
- [.claude/skills/grind-research/SKILL.md](.claude/skills/grind-research/SKILL.md)
- [.claude/skills/grind-research/references/research_final_answer.md](.claude/skills/grind-research/references/research_final_answer.md)

</details>



## Purpose and Scope

This document details the Research-Plan-Implement (RPI) workflow as implemented via `apps/riptide-rpi-claude-plugin` and specialized autonomous skills such as `grind-research` and `grind-design-discussion`. The RPI framework bridges natural language task descriptions with concrete code entities in the monorepo through structured, iterative artifact generation, assumption mining, and sub-agent orchestration.

---

## RPI Stages and Artifact Conventions

The RPI workflow structures feature development and investigation into discrete stages managed under `.humanlayer/tasks/`. Each stage produces and refines versioned Markdown artifacts that feed into subsequent phases.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Ticket["LinearTicketDescription"]
        UserPrompt["UserPromptOrchestration"]
    end

    subgraph "ArtifactConventions [.humanlayer/tasks/ENG-XXXX/]"
        ResearchDoc["YYYY-MM-DD-research.md<br/>(.claude/skills/grind-research/SKILL.md)"]
        DesignDoc["YYYY-MM-DD-design-discussion.md<br/>(.claude/skills/grind-design-discussion/SKILL.md)"]
        PlanDoc["ImplementationPlanMarkdown"]
    end

    subgraph "CodeEntitySpace"
        SubAgents["codebase-locator / codebase-analyzer"]
        Workspace["LocalWorktreeAndFiles"]
    end

    Ticket --> ResearchDoc
    UserPrompt --> ResearchDoc
    ResearchDoc --> SubAgents
    SubAgents --> ResearchDoc
    ResearchDoc --> DesignDoc
    DesignDoc --> PlanDoc
    PlanDoc --> Workspace
```
**Diagram: RPI Stage Transitions and Artifact Flow**

**Sources:** [.claude/skills/grind-research/SKILL.md:1-126](), [.claude/skills/grind-design-discussion/SKILL.md:1-53]()

---

## Research Phase and the `grind-research` Skill

The `grind-research` skill (`.claude/skills/grind-research/SKILL.md`) executes an autonomous deep-dive pass on existing research documents. It operates under strict "documentarian" rules, prohibiting optimization suggestions or root-cause analysis while cataloging the codebase's current state.

### Execution Steps
1. **Full Reading**: Reads existing research files completely without offset or limit constraints [.claude/skills/grind-research/SKILL.md:12-16]().
2. **Gap Analysis**: Identifies thin sections, unexamined component interactions, and unresolved open questions [.claude/skills/grind-research/SKILL.md:18-22]().
3. **Sub-Agent Spawning**: Dispatches specialized parallel agents (`codebase-locator`, `codebase-analyzer`, `codebase-pattern-finder`, and `web-researcher`) [.claude/skills/grind-research/SKILL.md:24-43]().
4. **Claim Verification**: Vets factual file paths, line numbers, and function signatures against the live workspace [.claude/skills/grind-research/SKILL.md:44-53]().
5. **Document Update & Splitting**: Updates `.humanlayer/tasks/ENG-XXXX-description/YYYY-MM-DD-research.md` and splits documents exceeding 1000 lines [.claude/skills/grind-research/SKILL.md:54-65]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ResearchQuery["ResearchQuery"]
    end

    subgraph "Orchestration [.claude/skills/grind-research/SKILL.md]"
        GrindResearch["grind-research Skill Process"]
    end

    subgraph "CodeEntitySpace"
        Loc["codebase-locator<br/>(Finds paths/files)"]
        Ana["codebase-analyzer<br/>(Traces data flow)"]
        Pat["codebase-pattern-finder<br/>(Verifies conventions)"]
        Web["web-researcher<br/>(External library docs)"]
    end

    ResearchQuery --> GrindResearch
    GrindResearch --> Loc
    GrindResearch --> Ana
    GrindResearch --> Pat
    GrindResearch --> Web
    Loc --> GrindResearch
    Ana --> GrindResearch
    Pat --> GrindResearch
    Web --> GrindResearch
```
**Diagram: Grind Research Sub-Agent Orchestration**

**Sources:** [.claude/skills/grind-research/SKILL.md:1-126](), [.claude/skills/grind-research/references/research_final_answer.md:1-33]()

---

## Design Discussion Phase and the `grind-design-discussion` Skill

The `grind-design-discussion` skill (`.claude/skills/grind-design-discussion/SKILL.md`) performs an autonomous review pass on design discussion documents, surfacing implicit assumptions, vetting patterns, and completing design question options.

### Key Rules and Precedence
- **Document Precedence**: When documents conflict, the most recent document wins: `design discussion > research > ticket` [.claude/skills/grind-design-discussion/SKILL.md:63-69]().
- **Scope Limitations**: The skill explicitly forbids adding new features, scope, or requirements, or answering existing design questions [.claude/skills/grind-design-discussion/SKILL.md:39-48]().

**Sources:** [.claude/skills/grind-design-discussion/SKILL.md:1-89](), [.claude/skills/grind-design-discussion/references/design_discussion_final_answer.md:1-41]()

---

# Page: Agent Plugins and Extensions

# Agent Plugins and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/subagent-orchestrator/SKILL.md](.claude/skills/subagent-orchestrator/SKILL.md)
- [CLAUDE.md](CLAUDE.md)

</details>



## Purpose and Scope

This page details the architecture, implementation, and data flows of agent plugins and extensions, specifically `apps/riptide-claude-code-plugin`, `riptide-opencode-plugin`, `riptide-pi-extension`, and `riptide-humanlayer-claude-plugin` [CLAUDE.md:1-22](). These packages and plugins serve as runtime bridges that capture events from external coding agent sessions (such as Claude Code, OpenCode, and Pi), mirror their execution states into HumanLayer, and route human-in-the-loop approvals, tool calls, and session artifacts back through `riptide-daemon` and `riptide-api` [CLAUDE.md:13-22]().

Sources: `[CLAUDE.md:1-22]()`

---

## Architecture of External Agent Hooks and Mirrors

External coding agents execute locally on user machines within isolated environments or standard terminal sessions. To incorporate these disparate runtimes into HumanLayer's unified orchestration engine, plugins and extensions hook into agent lifecycle events—such as prompt initialization, tool execution requests, context updates, and session termination.

```mermaid
graph TD
    ExternalAgent["ExternalAgentRuntime"] -->|intercepts| AgentHook["AgentPluginExtension"]
    AgentHook -->|oRPC / HTTP| RiptideApi["riptide-api"]
    RiptideApi -->|persists| DrizzleSchema["packages/db"]
    DrizzleSchema -->|electric-proxy| TanStackSync["packages/sync"]
    TanStackSync -->|renders| RiptideUi["riptide-ui"]
```

The diagram above maps the logical flow from an external agent runtime event to the persistent database schema and reactive UI components.

Sources: `[CLAUDE.md:13-35]()`

---

## Claude Code Integration (`riptide-claude-code-plugin` and `riptide-humanlayer-claude-plugin`)

Claude Code integrations are divided between general plugin hooks and the HumanLayer-specific extension wrapper. 

### Lifecycle Hook Interception
The plugins register callback handlers against Claude Code's extension architecture. When a session starts, a unique session identifier is bound to the corresponding task entity in the local workspace. 

* **Tool Interception:** When Claude Code invokes a file edit, bash command, or network request, the plugin captures the parameter payload.
* **Approval Routing:** Instead of executing restricted tools blindly, the hook halts execution or submits an approval request through the API contract hierarchy defined in `riptide-api-contract` [CLAUDE.md:23-24]().
* **Session Mirroring:** Stdin/stdout streams and summary events are forwarded to `riptide-daemon`, keeping the central database synchronized with the agent's real-time progress [CLAUDE.md:13-16]().

Sources: `[CLAUDE.md:13-24]()`

---

## OpenCode and Pi Extensions (`riptide-opencode-plugin` and `riptide-pi-extension`)

Similar to the Claude Code plugins, `riptide-opencode-plugin` and `riptide-pi-extension` adapt the internal event emitters of OpenCode and Pi runtimes to conform to the RIPTIDE session data model.

### Event Normalization
Because different coding assistants use disparate logging formats and tool invocation schemas, these extensions normalize raw agent events into shared schema structures provided by `@humanlayer/schemas` and `packages/db` [CLAUDE.md:27-29]().

```mermaid
graph TD
    OpenCode["riptide-opencode-plugin"] -->|normalizes| NormalizedEvent["SessionSDKEvent"]
    PiExt["riptide-pi-extension"] -->|normalizes| NormalizedEvent
    ClaudePlugin["riptide-claude-code-plugin"] -->|normalizes| NormalizedEvent
    NormalizedEvent -->|submits| RiptideDaemon["riptide-daemon"]
    RiptideDaemon -->|mutates| DrizzleTables["packages/db"]
```

The normalization layer ensures that downstream components—such as `riptide-daemon` and `riptide-ui`—receive uniform data payloads regardless of which underlying coding agent generated the telemetry.

Sources: `[CLAUDE.md:13-29]()`

---

## Data Flow and Session Mirroring Implementation

When an external agent executes inside a mirrored session, the data synchronization pipeline ensures state consistency across the local host, backend, and client views.

1. **Event Generation:** The agent plugin detects a state change (e.g., tool execution request).
2. **Transport:** The plugin dispatches an authenticated HTTP or oRPC payload to `riptide-api` via the daemon bridge.
3. **Persistence:** `riptide-api` processes the request using Drizzle ORM mappings defined in `packages/db` [CLAUDE.md:27-29]().
4. **Sync Propagation:** Changes are broadcast through `riptide-electric-proxy` and ingested client-side by `@humanlayer/sync` into TanStack DB collections [CLAUDE.md:13-21]().

Sources: `[CLAUDE.md:13-35]()`

---

# Page: Frontend Engineering

# Frontend Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/react-doctor/SKILL.md](.claude/skills/react-doctor/SKILL.md)
- [.claude/skills/show-me-the-components/SKILL.md](.claude/skills/show-me-the-components/SKILL.md)

</details>



## Purpose and Scope

This document provides a high-level overview of the frontend engineering architecture across the HumanLayer (RIPTIDE) monorepo. It covers the shared component design, routing and reactive state synchronization, code health tooling, and keyboard-first navigation systems. 

For detailed specifications, refer to the child pages:
- For shared component libraries and styling, see [Shared UI Component Library](#5.1).
- For TanStack Router route trees, TanStack DB collections, and state services, see [Routing, Collections and State](#5.2).
- For React house rules, diagnostics, and `react-doctor` integrations, see [React Conventions and Code Health](#5.3).
- For keyboard navigation patterns and `hotkeysCatalog` scope management, see [Hotkeys and Keyboard-First UX](#5.4).

---

## Frontend Architecture Overview

The frontend layer is anchored by `apps/riptide-ui` and `apps/riptide-cloud`, consuming shared primitives from `packages/ui`. Data synchronization relies on Electric SQL collections backed by TanStack DB, communicating via oRPC contracts with the backend services.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UI["WebUIAndCloudApp"]
        SHAREDUI["SharedComponentLibrary"]
        STATE["ReactiveStateAndRouting"]
    end

    subgraph "CodeEntitySpace"
        RIPTIDEUI["apps/riptide-ui"]
        RIPTIDECLOUD["apps/riptide-cloud"]
        PACKAGESUI["packages/ui"]
        TANSTACKDB["TanStack DB Collections"]
        TANSTACKROUTER["TanStack Router"]
        REACTDOCTOR["react-doctor Skill"]
    end

    UI --> RIPTIDEUI
    UI --> RIPTIDECLOUD
    SHAREDUI --> PACKAGESUI
    STATE --> TANSTACKDB
    STATE --> TANSTACKROUTER
    REACTDOCTOR --> [.claude/skills/react-doctor/SKILL.md:1-51]()
```

**Sources:** [.claude/skills/react-doctor/SKILL.md:1-51]()

---

## 5.1 Shared UI Component Library

The shared component library (`packages/ui`) houses atomic UI elements built on top of shadcn/ui and Tailwind CSS. These components are consumed by both `apps/riptide-ui` and `apps/riptide-cloud` to maintain consistent design tokens, accessibility standards, and styling conventions. 

For details on component implementation, Storybook setups, and design token sharing, see [Shared UI Component Library](#5.1).

**Sources:** [.claude/skills/show-me-the-components/SKILL.md:1-15]()

---

## 5.2 Routing, Collections and State

Client-side navigation in `apps/riptide-ui` is managed via TanStack Router, establishing a strongly-typed route tree. Real-time data sync leverages TanStack DB collections updated via Electric SQL shapes. Mutations follow an optimistic update pattern with rollback capabilities coordinated through dedicated query/action/service layers.

For details on route structures, collection synchronization, and optimistic mutation patterns, see [Routing, Collections and State](#5.2).

**Sources:** [.claude/skills/show-me-the-components/SKILL.md:1-15]()

---

## 5.3 React Conventions and Code Health

Frontend code health is continuously enforced through automated diagnostics and house rules. The primary diagnostic and triage tool is `react-doctor`, which scans React codebases for security, performance, correctness, and architectural anti-patterns, outputting a health score.

```mermaid
graph LR
    subgraph "DiagnosticsPipeline"
        COMMAND["npx react-doctor@latest --verbose --scope changed"]
        SCAN["ScanReactCodebase"]
        SCORE["CalculateHealthScore"]
        TRIAGE["LocalTriagePlaybook"]
    end

    COMMAND --> SCAN
    SCAN --> SCORE
    SCORE --> TRIAGE
    TRIAGE --> [.claude/skills/react-doctor/SKILL.md:21-34]()
```

For details on house rules, strict prop-typing, and lint workflows, see [React Conventions and Code Health](#5.3).

**Sources:** [.claude/skills/react-doctor/SKILL.md:1-51]()

---

## 5.4 Hotkeys and Keyboard-First UX

The UI is engineered for keyboard-first workflows across sessions, tasks, and board views. Scopes and shortcuts are centrally defined via the `hotkeysCatalog`, ensuring predictable navigation, vim-style movement, and hierarchical context isolation.

For details on scope management, global shortcuts, and navigation patterns, see [Hotkeys and Keyboard-First UX](#5.4).

**Sources:** [.claude/skills/react-doctor/SKILL.md:1-51]()

---

# Page: Shared UI Component Library

# Shared UI Component Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/show-me-the-components/SKILL.md](.claude/skills/show-me-the-components/SKILL.md)
- [.claude/skills/storybook/SKILL.md](.claude/skills/storybook/SKILL.md)

</details>



## Overview and Scope

The `packages/ui` workspace houses the shared design system and React component library for the HumanLayer (RIPTIDE) monorepo. Built on top of `shadcn/ui` primitives and Tailwind CSS, it provides a consistent visual language, accessible UI components, and layout shells consumed by upstream applications such as `apps/riptide-ui` and `apps/riptide-cloud`. 

The package is structured to enforce a strict component taxonomy separating stateless display elements from stateful business logic, ensuring high reusability across web and desktop shells.

**Natural Language to Code Entity Mapping**
| System Concept | Code Entity | File Path |
|:---|:---|:---|
| Storybook Story Taxonomy | Pure, ShellDemo, Wired rules | [.claude/skills/storybook/SKILL.md:11-38]() |
| Component Tree Visualizer | `show-me-the-components` skill | [.claude/skills/show-me-the-components/SKILL.md:1-15]() |
| Shared UI Stories | `packages/ui/src/**/*.stories.tsx` | [.claude/skills/storybook/SKILL.md:149-152]() |
| App-level Stories | `apps/riptide-ui/src/**/*.stories.tsx` | [.claude/skills/storybook/SKILL.md:150-151]() |

Sources: [.claude/skills/storybook/SKILL.md:1-159](), [.claude/skills/show-me-the-components/SKILL.md:1-15]()

---

## Component Taxonomy

The component library architecture divides components into three strict categories to prevent coupling business logic with presentation.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Pure["Stateless Presentation Component"]
        ShellDemo["Interactive Story Wrapper"]
        Wired["Connected Production Component"]
    end

    subgraph "Code Entity Space"
        PureCode["packages/ui/src/components/*<br/>(e.g., SessionLabelBadge)"]
        ShellDemoCode["*.stories.tsx or storybook/*.tsx<br/>(e.g., BypassPermissionsDialogShellDemo)"]
        WiredCode["apps/riptide-ui/src/components/*<br/>(e.g., WiredKanbanCard, WiredSidebarTaskTree)"]
    end

    Pure --> PureCode
    ShellDemo --> ShellDemoCode
    Wired --> WiredCode

    style PureCode fill:#ffffff,stroke:#333
    style ShellDemoCode fill:#ffffff,stroke:#333
    style WiredCode fill:#ffffff,stroke:#333
```

### 1. Pure Components
Stateless or low-state production components containing no application stores, queries, routing, or remote data providers. They accept explicit props and expose literal `children` slots without prop-forwarding intermediate wrappers.

### 2. ShellDemo Components
Storybook-only interactive wrappers that manage local component state (such as dialog toggles or dropdown selections) to demonstrate layouts and user interactions without requiring backend context or providers.

### 3. Wired Components
Production components connected to business logic, hotkeys, TanStack DB collections, or oRPC queries. Wired components own the data layer and compose Pure layout shells and leaves [.claude/skills/storybook/SKILL.md:17-23](). The `Wired*` prefix is mandatory for connected production components, while `Connected*` is deprecated repo-wide [.claude/skills/storybook/SKILL.md:21]().

Sources: [.claude/skills/storybook/SKILL.md:11-38]()

---

## Storybook Configuration and Execution

Storybook provides isolated component development environments for both `packages/ui` (port `6006`) and `apps/riptide-ui` (port `6007`) [.claude/skills/storybook/SKILL.md:149-159]().

### Story Organization and Nav Groups

Stories are organized into two primary namespaces:
- `Components/...`: Used for default Pure component stories passing static args.
- `Shell Demos/...`: Used for interactive `*ShellDemo` wrappers [.claude/skills/storybook/SKILL.md:126-135]().

```mermaid
graph LR
    Root["Storybook Root"] --> Comp["Components/*<br/>(Pure components)"]
    Root --> Shell["Shell Demos/*<br/>(ShellDemo wrappers)"]
    
    Comp --> Badge["SessionLabelBadge"]
    Shell --> Dialog["BypassPermissionsDialogShellDemo"]
    
    style Root fill:#ffffff,stroke:#333
    style Comp fill:#ffffff,stroke:#333
    style Shell fill:#ffffff,stroke:#333
```

### Running Storybook

To run Storybook locally for the shared component library or the main UI application, use Bun scripts [.claude/skills/storybook/SKILL.md:156-159]():

```bash
cd packages/ui && bun --bun run storybook    # port 6006
cd apps/riptide-ui && bun --bun run storybook # port 6007
```

Sources: [.claude/skills/storybook/SKILL.md:1-159]()

---

## Consumption by Upstream Apps

`packages/ui` is published locally via monorepo workspaces and consumed directly by `apps/riptide-ui` and `apps/riptide-cloud`. 

Upstream applications import Pure layout primitives and leaf components from `@humanlayer/ui`, wrapping them in application-specific Wired containers (`WiredSidebarTaskTree`, `WiredKanbanCard`, etc.) that interface with Electric SQL collections, oRPC clients, and global hotkey scopes.

Sources: [.claude/skills/storybook/SKILL.md:17-28]()

---

# Page: Routing, Collections and State

# Routing, Collections and State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/no-use-effect/SKILL.md](.claude/skills/no-use-effect/SKILL.md)
- [.claude/skills/no-use-effect/references/you-might-not-need-an-effect.md](.claude/skills/no-use-effect/references/you-might-not-need-an-effect.md)

</details>



## Purpose and Scope

This document details the frontend architecture of `apps/riptide-ui`, focusing on the TanStack Router route tree, TanStack DB client-side collections, the queries/actions/services layering pattern, and optimistic mutation workflows. It bridges the UI domain models to their corresponding code entities and integrates React state practices such as avoiding `useEffect` in favor of declarative derived state and data-fetching hooks [.claude/skills/no-use-effect/SKILL.md:12-24]().

---

## TanStack Router Route Tree

`apps/riptide-ui` utilizes TanStack Router to provide type-safe, file-based routing across the application shell. The route hierarchy manages navigation between session boards, detail views, settings, and administrative overlays.

```mermaid
graph TB
    Root["RootRoute<br/>(__root.tsx)"]
    Index["IndexRoute<br/>(index.tsx)"]
    Sessions["SessionsRoute<br/>(sessions.tsx)"]
    SessionDetail["SessionDetailRoute<br/>(sessions.$sessionId.tsx)"]
    Settings["SettingsRoute<br/>(settings.tsx)"]
    
    Root --> Index
    Root --> Sessions
    Sessions --> SessionDetail
    Root --> Settings

    classDef codeEntity fill:none,stroke:none;
```

**Bridge Diagram: Route Navigation to Code Entities**

```mermaid
graph LR
    UserNav["User Navigation Action"] -->|Matches URL| RouteTree["TanStack Router Tree<br/>createRootRoute() / createRoute()"]
    RouteTree -->|Loads Module| SessionComponent["SessionDetailComponent<br/>sessions.$sessionId.tsx"]
    SessionComponent -->|Fetches Data| QueryLayer["useQuery / TanStack DB<br/>useSessionQuery()"]

    classDef codeEntity fill:none,stroke:none;
```
**Sources:** [.claude/skills/no-use-effect/SKILL.md:1-229]()

---

## TanStack DB Collections and Electric SQL Sync

Client-side state synchronization relies on TanStack DB collections backed by Electric SQL shapes (`packages/sync`). Rather than manually managing disparate cache invalidations, `riptide-ui` mounts reactive collections that mirror backend Postgres tables in real time.

```mermaid
graph TB
    PostgresDB["Postgres Database<br/>packages/db"] -->|Electric Proxy| ElectricSync["Electric Proxy Sync<br/>packages/sync"]
    ElectricSync -->|Streams Shapes| TanStackDB["TanStack DB Collections<br/>client.collections"]
    TanStackDB -->|Reactive Selectors| UIComponents["React Components<br/>riptide-ui"]

    classDef codeEntity fill:none,stroke:none;
```

**Sources:** [.claude/skills/no-use-effect/SKILL.md:1-229]()

---

## Queries, Actions, and Services Layers in riptide-ui

The application separates concerns into distinct architectural layers: queries for reading synced or fetched state, actions for executing mutations, and service modules encapsulating business logic and oRPC client calls.

```mermaid
graph TB
    subgraph "UI View Layer"
        View["React Component<br/>SessionView.tsx"]
    end
    subgraph "Query & Action Layer"
        Query["Query Hook<br/>useSessionQuery()"]
        Action["Action Handler<br/>executeSessionAction()"]
    end
    subgraph "Service & Transport Layer"
        Service["API Service<br/>riptide-api oRPC Client"]
    end

    View --> Query
    View --> Action
    Query --> Service
    Action --> Service

    classDef codeEntity fill:none,stroke:none;
```

**Bridge Diagram: Domain Operations to Code Symbols**

```mermaid
graph LR
    UserAction["User Click Event"] -->|Invokes| Handler["handleActionSubmission()<br/>actions.ts"]
    Handler -->|Calls RPC| RPCClient["orpcClient.sessions.update()<br/>services/sessions.ts"]
    RPCClient -->|Transmits| ServerAPI["riptide-api Endpoints<br/>routes/sessions.ts"]

    classDef codeEntity fill:none,stroke:none;
```
**Sources:** [.claude/skills/no-use-effect/SKILL.md:1-229]()

---

## Optimistic Mutation Patterns

Mutations in `riptide-ui` apply optimistic updates directly to TanStack DB collections or query caches before server confirmation. In accordance with code health guidelines [.claude/skills/no-use-effect/SKILL.md:12-24](), side-effects are strictly managed through event handlers and query mutations rather than uncontrolled `useEffect` synchronization loops.

```mermaid
graph TB
    Trigger["User Mutation Event<br/>onClick / onSubmit"] -->|1. Optimistic Update| Cache["TanStack DB / Query Cache<br/>queryClient.setQueryData()"]
    Trigger -->|2. Network Request| API["Backend API Call<br/>orpcClient"]
    API -->|3a. Success| Confirm["Acknowledge & Sync State"]
    API -->|3b. Error| Rollback["Revert Cache to Snapshot<br/>onError rollback"]

    classDef codeEntity fill:none,stroke:none;
```

**Sources:** [.claude/skills/no-use-effect/SKILL.md:1-229]()

---

# Page: React Conventions and Code Health

# React Conventions and Code Health

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/narrow-react-prop-types/SKILL.md](.claude/skills/narrow-react-prop-types/SKILL.md)
- [.claude/skills/no-use-effect/SKILL.md](.claude/skills/no-use-effect/SKILL.md)
- [.claude/skills/react-doctor/SKILL.md](.claude/skills/react-doctor/SKILL.md)
- [.claude/skills/react-doctor/references/explain.md](.claude/skills/react-doctor/references/explain.md)
- [.claude/skills/ui-copy/SKILL.md](.claude/skills/ui-copy/SKILL.md)

</details>



## Purpose and Scope

This page establishes the frontend engineering house rules for the HumanLayer monorepo, covering `riptide-ui`, `riptide-cloud`, and `packages/ui`. These conventions are enforced via automated skills, static analysis, and code health diagnostics. They govern how React components manage side effects, type their props strictly against live code paths, maintain rigorous copy guidelines, and undergo automated diagnostics using React Doctor [.claude/skills/no-use-effect/SKILL.md:1-8] [.claude/skills/narrow-react-prop-types/SKILL.md:1-10] [.claude/skills/ui-copy/SKILL.md:1-8].

---

## 1. The `no-use-effect` Mandate

Direct calls to `useEffect` are strictly prohibited across all frontend packages unless using the approved escape hatch for external system synchronization on mount [.claude/skills/no-use-effect/SKILL.md:10-13]. Effects introduce stale render cycles, race conditions, and hidden state synchronization bugs. 

Instead of general `useEffect` hooks, developers must apply five replacement patterns [.claude/skills/no-use-effect/SKILL.md:14-24]:

1. **Inline Computation (Rule 1):** Derive state from other state or props during rendering rather than syncing it through state setters [.claude/skills/no-use-effect/SKILL.md:64-84].
2. **Data-Fetching Libraries (Rule 2):** Use query abstractions (`useQuery`) to manage caching, cancellation, and staleness instead of fetching inside effects [.claude/skills/no-use-effect/SKILL.md:88-108].
3. **Event Handlers (Rule 3):** Execute actions directly inside user interaction handlers (`onClick`, etc.) rather than setting state flags that trigger effects [.claude/skills/no-use-effect/SKILL.md:112-135].
4. **`useMountEffect` (Rule 4):** For one-time external system synchronization on mount (such as third-party widget lifecycles or DOM subscriptions), use the explicit `useMountEffect` wrapper [.claude/skills/no-use-effect/SKILL.md:139-177].
5. **Key Prop Resets (Rule 5):** Pass a changing `key` prop on a parent container to force a clean component remount instead of writing dependency-choreographed reset effects [.claude/skills/no-use-effect/SKILL.md:181-201].

```typescript
// Escape hatch implementation enforcing empty dependency array intent
export function useMountEffect(effect: () => void | (() => void)) {
  /* eslint-disable no-restricted-syntax */
  useEffect(effect, []);
}
```

Sources: [.claude/skills/no-use-effect/SKILL.md:1-216]()

---

## 2. Component Prop Strictness (`narrow-react-prop-types`)

React component prop types must reflect actual live call sites rather than being widened for stories, tests, mocks, or demos [.claude/skills/narrow-react-prop-types/SKILL.md:1-11]. 

### Core Prop Rules
- **Live Code Source of Truth:** App routes, wired components, providers, and hooks determine what a component API supports [.claude/skills/narrow-react-prop-types/SKILL.md:14-15].
- **No Optional Callbacks for Active UI:** If an interactive affordance (such as a button or menu item) always renders, its corresponding handler prop must be required. Inert interactive states are forbidden [.claude/skills/narrow-react-prop-types/SKILL.md:60-63].
- **Nullability vs. Optionality:** Use required nullable props (e.g., `focusedItem: FocusedItem | null`) rather than optional props (`focusedItem?: FocusedItem | null`) when the runtime state is explicitly expected [.claude/skills/narrow-react-prop-types/SKILL.md:55].
- **Derivation & Extraction:** Extract types using utility constructs like `Parameters<typeof fn>[0]` or `ReturnType<typeof fn>` instead of manually duplicating type structures [.claude/skills/narrow-react-prop-types/SKILL.md:65-73].

Sources: [.claude/skills/narrow-react-prop-types/SKILL.md:1-162]()

---

## 3. Automated Diagnostics with React Doctor

Frontend code health is continuously monitored using `react-doctor`, which scans React codebases for security, performance, correctness, and architecture issues, outputting a 0–100 health score [.claude/skills/react-doctor/SKILL.md:7-10].

### Diagnostic Workflows
- **Regression Checks:** Executed after making React changes to ensure health scores do not regress [.claude/skills/react-doctor/SKILL.md:11-15]:
  ```bash
  npx react-doctor@latest --verbose --scope changed
  ```
- **Local Triage (`/doctor`):** Invokes the full triage loop (`scan → filter → triage → fix → validate`) against the working tree [.claude/skills/react-doctor/SKILL.md:21-31].
- **Rule Configuration:** Rules can be explained, tuned, or disabled via `doctor.config.ts` (or `package.json#reactDoctor`) using narrow subcommands [.claude/skills/react-doctor/SKILL.md:35-37] [.claude/skills/react-doctor/references/explain.md:1-68]:
  ```bash
  npx react-doctor@latest rules explain react-doctor/no-array-index-as-key
  npx react-doctor@latest rules disable react-doctor/no-array-index-as-key
  ```

Sources: [.claude/skills/react-doctor/SKILL.md:1-51](), [.claude/skills/react-doctor/references/explain.md:1-72]()

---

## 4. UI Copy Guidelines (`ui-copy`)

Every user-visible string in `riptide-ui`, `riptide-cloud`, and `packages/ui` must adhere to strict voice and mechanics standards [.claude/skills/ui-copy/SKILL.md:1-8].

### Core Principles
- **Write to the Person:** Strings must answer "what does this mean for me and what can I do now?", never narrate internal code states, preconditions, or implementation logs [.claude/skills/ui-copy/SKILL.md:10-18].
- **Voice:** Speak as a competent colleague at the next desk. Never apologize, sell, shout, use "please", "sorry", "successfully", or expose internal names (like Riptide or CodeLayer) [.claude/skills/ui-copy/SKILL.md:20-23, 58-63].
- **Mechanics:** 
  - Sentence case for buttons, titles, headings, menu items, labels, badges, tabs, and toasts [.claude/skills/ui-copy/SKILL.md:47].
  - Full sentences end with a period; fragments do not [.claude/skills/ui-copy/SKILL.md:52].
  - Ellipsis is `…` restricted exclusively to in-progress labels (e.g., `Saving…`) [.claude/skills/ui-copy/SKILL.md:53].
  - Never render raw enums (`needs_approval`); always resolve them via label maps [.claude/skills/ui-copy/SKILL.md:50-51].

### Session Status Mapping Example

| Enum Value | UI Label |
| --- | --- |
| `draft` | Draft |
| `ready_for_launch` | Queued |
| `running` | Running |
| `ready_for_input` | Idle |
| `needs_approval` | Needs approval |
| `failed` | Failed |

Sources: [.claude/skills/ui-copy/SKILL.md:1-89]()

---

## 5. Natural Language Space to Code Entity Mappings

The following diagrams bridge natural language engineering guidelines and skill definitions to their concrete code entities, configuration files, and validation scripts within the repository.

### Diagram 1: House Rules Enforcement to Skill Definitions

```mermaid
graph TD
    NL1[""Natural Language: No useEffect Side Effects""] --> SK1[""Skill: no-use-effect (.claude/skills/no-use-effect/SKILL.md)""]
    SK1 --> EF1[""Escape Hatch: useMountEffect""]
    
    NL2[""Natural Language: Narrow Prop Types""] --> SK2[""Skill: narrow-react-prop-types (.claude/skills/narrow-react-prop-types/SKILL.md)""]
    SK2 --> TY1[""Strict Component Interface Contracts""]

    NL3[""Natural Language: Component Diagnostics""] --> SK3[""Skill: react-doctor (.claude/skills/react-doctor/SKILL.md)""]
    SK3 --> CF1[""Config: doctor.config.ts""]

    NL4[""Natural Language: Human-Centric Copy""] --> SK4[""Skill: ui-copy (.claude/skills/ui-copy/SKILL.md)""]
    SK4 --> UI1[""Packages: riptide-ui & packages/ui""]
```
Sources: [.claude/skills/no-use-effect/SKILL.md:1-60](), [.claude/skills/narrow-react-prop-types/SKILL.md:1-22](), [.claude/skills/react-doctor/SKILL.md:1-37](), [.claude/skills/ui-copy/SKILL.md:1-8]()

### Diagram 2: Frontend Validation & Execution Pipeline

```mermaid
graph TD
    DEV[""Developer Workspace""] --> CLI[""Bun Runtime Command: bun --bun run typecheck""]
    CLI --> PKG[""Target Package: riptide-ui / riptide-cloud / packages/ui""]
    
    PKG --> DOC[""Diagnostic Tool: npx react-doctor@latest""]
    DOC --> CFG[""Config Parser: doctor.config.ts""]
    DOC --> OUT[""Health Score & Lint Verification""]
    
    PKG --> COMP[""React Component Rendering""]
    COMP --> MNT[""Hook Check: useMountEffect""]
    COMP --> PROP[""Prop Validation: Strict Live Types""]
```
Sources: [.claude/skills/no-use-effect/SKILL.md:44-60](), [.claude/skills/react-doctor/SKILL.md:11-43](), [.claude/skills/react-doctor/references/explain.md:57-68]()

---

# Page: Hotkeys and Keyboard-First UX

# Hotkeys and Keyboard-First UX

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/no-use-effect/SKILL.md](.claude/skills/no-use-effect/SKILL.md)
- [.claude/skills/ui-copy/SKILL.md](.claude/skills/ui-copy/SKILL.md)

</details>



This page details the keyboard shortcut system in the WUI desktop application, covering the hotkey scope architecture, navigation patterns, focus management, and keyboard-first workflows. The system is built on `react-hotkeys-hook` with a custom scope management layer that enables context-sensitive keyboard shortcuts across different views and modals.

Sources: [humanlayer-wui/src/hooks/hotkeys/scopes.ts:1-24](), [humanlayer-wui/src/components/HotkeyScopeBoundary.tsx:15-122]()

---

## Hotkey Architecture and Scope Management

### Library Integration

The WUI application uses the `react-hotkeys-hook` library for keyboard shortcut handling. All hotkey definitions use the `useHotkeys` hook configured with explicit scopes and enablement conditions:

```typescript
useHotkeys(
  'j, ArrowDown',
  () => { /* handler */ },
  { 
    scopes: [HOTKEY_SCOPES.SESSIONS],
    enabled: !isSessionLauncherOpen,
    preventDefault: true 
  }
)
```

Sources: [humanlayer-wui/src/components/internal/SessionTable.tsx:282-291](), [humanlayer-wui/src/components/Layout.tsx:114-122]()

### Scope System

The hotkey system uses named scopes defined in `HOTKEY_SCOPES` to manage context-sensitive shortcuts. Common scopes include:

| Scope | Purpose | Example Usage |
|-------|---------|---------------|
| `ROOT` | Global hotkeys active everywhere | `Cmd+K`, `?`, `G+S` |
| `SESSIONS` | Session table (normal view) | `J/K`, `E`, `X` |
| `SESSION_DETAIL` | Session detail view | `J/K`, `U`, `I`, `A/D` |
| `TOOL_RESULT_MODAL` | Full tool output inspection | `J/K` for scrolling, `I/Esc` to close |
| `BYPASS_PERMISSIONS_MODAL` | Dangerously skip permissions dialog | `Esc` to blur/close, `Cmd+Enter` to confirm |
| `KEYBOARD_HELPER` | Hotkey panel | `J/K` for scrolling |

Sources: [humanlayer-wui/src/hooks/hotkeys/scopes.ts:1-24](), [humanlayer-wui/src/components/HotkeyPanel.tsx:123-151]()

### HotkeyScopeBoundary Component

The `HotkeyScopeBoundary` component manages scope activation and deactivation for UI regions. It uses a `ScopeManager` to maintain a stack of active boundaries, ensuring that when a modal opens, its hotkeys take precedence and optionally disable the `ROOT` scope.

When `rootScopeDisabled={true}`, all `ROOT` scope hotkeys are temporarily disabled to prevent conflicts with modal hotkeys. The `ScopeManager` tracks a `rootDisabledCount` to determine when to re-enable the root scope after all blocking boundaries unmount.

Sources: [humanlayer-wui/src/components/HotkeyScopeBoundary.tsx:15-122](), [humanlayer-wui/src/hooks/hotkeys/scopeManager.ts:12-115]()

---

## Hotkey Scope Hierarchy (Code Entity Bridge)

This diagram bridges the natural language concept of hotkey scopes to the specific code entities implementing them across the codebase.

```mermaid
graph TB
    ROOT["ROOT Scope<br/>HOTKEY_SCOPES.ROOT"]
    
    subgraph "Main Views"
        SESSIONS["SESSIONS<br/>SessionTable.tsx"]
        SESSION_DETAIL["SESSION_DETAIL<br/>useSessionNavigation.ts"]
    end
    
    subgraph "Modals"
        TOOL_MODAL["TOOL_RESULT_MODAL<br/>ToolResultModal.tsx"]
        BYPASS_MODAL["BYPASS_PERMISSIONS_MODAL<br/>DangerouslySkipPermissionsDialog.tsx"]
        LAUNCHER["SESSION_LAUNCHER<br/>SessionLauncher.tsx"]
    end
    
    ROOT -.->|"rootScopeDisabled: true"| TOOL_MODAL
    ROOT -.->|"rootScopeDisabled: true"| BYPASS_MODAL
    ROOT -.->|"rootScopeDisabled: true"| LAUNCHER
    
    SESSIONS -->|"Enter"| SESSION_DETAIL
    SESSION_DETAIL -->|"Escape"| SESSIONS
    
    SESSION_DETAIL -.->|"I key"| TOOL_MODAL
    SESSION_DETAIL -.->|"Alt+Y"| BYPASS_MODAL
```

Sources: [humanlayer-wui/src/hooks/hotkeys/scopes.ts:1-24](), [humanlayer-wui/src/components/HotkeyScopeBoundary.tsx:15-21](), [humanlayer-wui/src/components/internal/SessionDetail/hooks/useSessionNavigation.ts:148-199]()

---

## Global Hotkeys (ROOT Scope)

Global hotkeys function from anywhere in the application unless a modal with `rootScopeDisabled={true}` is active.

### Navigation Hotkeys

| Hotkey | Action | Implementation |
|--------|--------|----------------|
| `Cmd+K` | Open command palette | [humanlayer-wui/src/hooks/useSessionLauncher.ts:445-462]() |
| `C` | Create new draft session | [humanlayer-wui/src/hooks/useSessionLauncher.ts:465-477]() |
| `G, S` | Go to sessions (normal view) | [humanlayer-wui/src/components/Layout.tsx:702-717]() |
| `G, E` | Go to archived sessions | [humanlayer-wui/src/components/Layout.tsx:720-735]() |
| `?` | Toggle hotkey panel | [humanlayer-wui/src/components/Layout.tsx:681-696]() |

### System & Debug Hotkeys

| Hotkey | Action | Implementation |
|--------|--------|----------------|
| `Cmd+Shift+J` | Jump to most recent approval | [humanlayer-wui/src/components/Layout.tsx:166-312]() |
| `Alt+Shift+H` | Toggle Hotkey Scope Debugger (Dev only) | [humanlayer-wui/src/components/HotkeyScopeDebugger.tsx:16-27]() |
| `Cmd+Shift+S` | Toggle settings dialog | [humanlayer-wui/src/components/Layout.tsx:127-136]() |

Sources: [humanlayer-wui/src/components/Layout.tsx:86-803](), [humanlayer-wui/src/components/HotkeyScopeDebugger.tsx:16-27]()

---

## Session Detail Navigation

The `useSessionNavigation` hook provides the underlying logic for navigating conversation events, handling task group expansion, and inspecting tool results.

### Event Navigation Implementation

The hook builds a `NavigableItem` list that filters out `ToolResult` events (which are inspected via the `I` key) and handles hierarchical task groups.

```typescript
// Build navigable items list based on current state
const buildNavigableItems = useCallback((): NavigableItem[] => {
  const items: NavigableItem[] = []
  // ... filters events and handles expandedTasks ...
  return items
}, [events, hasSubTasks, expandedTasks])
```

### Tool Result Inspection (`I` Key)

The `I` key is a context-sensitive hotkey serving multiple purposes depending on the focused event:
1. **Inspect Tool Result**: If a `ToolCall` is focused, it opens `ToolResultModal`.
2. **Expand Task Group**: If a `Task` tool is focused and contains sub-tasks, it toggles group expansion.
3. **Sub-agent Info**: If a `Task` represents a sub-agent, it displays sub-agent details.

Sources: [humanlayer-wui/src/components/internal/SessionDetail/hooks/useSessionNavigation.ts:47-218]()

---

## Tool Result Modal Navigation

The `ToolResultModal` uses the `TOOL_RESULT_MODAL` scope to provide scrolling and dismissal shortcuts without interfering with the underlying session view.

### Tool Result Hotkey Map

| Hotkey | Action | Implementation |
|--------|--------|----------------|
| `J / Down` | Scroll output down | [humanlayer-wui/src/components/internal/SessionDetail/components/ToolResultModal.tsx:101-120]() |
| `K / Up` | Scroll output up | [humanlayer-wui/src/components/internal/SessionDetail/components/ToolResultModal.tsx:122-141]() |
| `Escape / I` | Close modal | [humanlayer-wui/src/components/internal/SessionDetail/components/ToolResultModal.tsx:144-159]() |

Sources: [humanlayer-wui/src/components/internal/SessionDetail/components/ToolResultModal.tsx:101-159]()

---

## Focus Management and Restoration (Code Entity Bridge)

### Focus Trap
The `useFocusTrap` hook ensures `Tab` navigation remains contained within the active modal (such as the Session Launcher or Tool Result Modal).

### Focus Restoration Workflow
Modals like `ToolResultModal` capture `document.activeElement` prior to opening and restore focus to that element upon closure. This preserves the user's position in the conversation list after inspecting a tool result.

```mermaid
sequenceDiagram
    participant T as ToolResultModal.tsx
    participant F as useFocusTrap.ts
    participant D as DOM activeElement
    
    T->>D: Capture activeElement before open
    T->>F: Enforce Tab focus trap inside modal
    Note over T,F: User interacts with modal via keyboard
    T->>T: User presses Escape or I
    T->>D: Restore focus to previous activeElement via setTimeout
```

Sources: [humanlayer-wui/src/hooks/useFocusTrap.ts:10-104](), [humanlayer-wui/src/components/internal/SessionDetail/components/ToolResultModal.tsx:82-99]()

---

## Debugging the Hotkey System

The application features a `HotkeyScopeDebugger` component available in development mode to visualize the active scope stack managed by `ScopeManager`.

```mermaid
sequenceDiagram
    participant B as HotkeyScopeBoundary.tsx
    participant M as scopeManager.ts
    participant D as HotkeyScopeDebugger.tsx
    
    B->>M: push(scope, rootDisabled)
    M->>M: Update rootDisabledCount
    M->>D: notifyListeners(stack)
    D->>D: Render stack (Top = Active)
    
    Note over B,D: User presses hotkey
    
    B->>M: remove(id)
    M->>M: Decrement rootDisabledCount
    M->>D: notifyListeners(stack)
```

Sources: [humanlayer-wui/src/hooks/hotkeys/scopeManager.ts:45-73](), [humanlayer-wui/src/components/HotkeyScopeDebugger.tsx:34-67]()

### Hotkey Scope Debugger Features
- **Toggle**: `Alt+Shift+H` (Development only).
- **Active Scopes**: Enumerates all currently enabled scopes within the `react-hotkeys-hook` context.
- **Stack Visualization**: Displays the boundary hierarchy, indicating which component pushed the scope and whether root scope dispatching was disabled.

Sources: [humanlayer-wui/src/components/HotkeyScopeDebugger.tsx:6-67](), [humanlayer-wui/src/stores/useDebugStore.ts:17-18]()

---

# Page: Effect and Backend Patterns

# Effect and Backend Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/effect-program-design/ATTRIBUTION.md](.claude/skills/effect-program-design/ATTRIBUTION.md)
- [.claude/skills/effect-program-design/SKILL.md](.claude/skills/effect-program-design/SKILL.md)

</details>



The Effect-TS programming model (`effect` and `@effect/*` packages) serves as the core runtime foundation across the HumanLayer (RIPTIDE) API, daemon, and shared backend packages. This page provides a high-level overview of how Effect governs our architecture—emphasizing type-safe error handling, dependency injection via Layers, platform abstractions, and reactive frontend state—while detailing the migration away from plain oRPC handlers toward robust, observable Effect programs.

For granular details on specific sub-topics, refer to the child pages:
- [Services, Layers and Errors](#6.1) — Service/Layer composition, tagged errors, observability and logging conventions (`packages/logger`), config and secrets handling.
- [Concurrency, Scheduling and Caching](#6.2) — Resource/concurrency management, workers and schedules, caching and batching, and HTTP client patterns in Effect services.
- [Persistence Boundaries and Platform](#6.3) — Repository/boundary patterns over Drizzle, platform abstractions (`@effect/platform`, `platform-node`), vendor/effect-orpc bridge and `effect-proper-lockfile`.
- [Effect Atom on the Frontend](#6.4) — `effect-atom` usage for reactive state in the UI and bridging Effect services into React.

---

## The Effect Programming Model in RIPTIDE

Effect-TS underpins our entire backend and shared package ecosystem. Rather than relying on unmanaged promises, thrown exceptions, or ambient configuration, all core operations are modeled as explicit `Effect<A, E, R>` values. This guarantees that:
1. **Errors are tracked in types (`E`)**: Expected failures are classified as tagged errors, ensuring callers must explicitly handle or propagate them [.claude/skills/effect-program-design/SKILL.md:59-62]().
2. **Dependencies are declared in `R`**: Services such as database clients, loggers, and filesystem access are injected via Effect's Context system rather than imported globally [.claude/skills/effect-program-design/SKILL.md:59-65]().
3. **Operations are observable**: Public modules use `Effect.fn` and `Effect.withSpan` to enforce structured logging and Sentry error capture [.claude/skills/effect-program-design/SKILL.md:64-74]().

```mermaid
title "Effect Core Architecture to Code Entities"
graph TD
    subgraph "Natural Language Space"
        A["Request Processing"] --> B["Error Management"]
        B --> C["Dependency Injection"]
    end
    subgraph "Code Entity Space"
        D["Effect.fn(\"domain.operation\")"] --> E["Schema.TaggedError"]
        E --> F["Context.Service & Layer.effect"]
    end
    A --> D
    B --> E
    C --> F
```
*Sources: [.claude/skills/effect-program-design/SKILL.md:1-103]()*

---

## Migration from Plain oRPC Handlers to Effect Services

Historically, routers in `apps/riptide-api` utilized plain oRPC handlers with ad-hoc error checking and unmanaged promise resolution. The system has migrated to a unified Effect-backed pattern where oRPC endpoints act purely as thin transport adapters that delegate directly to domain-shaped Effect services.

```mermaid
title "Transport to Effect Domain Boundary"
graph LR
    subgraph "Transport Layer"
        A["oRPC Router Endpoint"] --> B["Adapter Translation"]
    end
    subgraph "Effect Domain Space"
        B --> C["Effect.gen Domain Workflow"]
        C --> D["Context Service Layer"]
        D --> E["Drizzle Repository / Platform"]
    end
```
*Sources: [.claude/skills/effect-program-design/SKILL.md:1-103]()*

---

## Summary of Sub-Topics

### Services, Layers and Errors
Building deep modules where the interface hides implementation details. Collocating service tags, tagged errors, and live layers. Enforcing two-tier error handling (rich internal faults captured before narrowing to caller-actionable unions) and telemetry integration (`packages/logger`).
- For details, see [Services, Layers and Errors](#6.1).
*Sources: [.claude/skills/effect-program-design/SKILL.md:32-35]*

### Concurrency, Scheduling and Caching
Managing resources, scopes, workers, and schedules (`Effect.schedule`, retry/backoff policies), along with TTL caches and request deduplication within Effect services.
- For details, see [Concurrency, Scheduling and Caching](#6.2).
*Sources: [.claude/skills/effect-program-design/SKILL.md:40-44]*

### Persistence Boundaries and Platform
Bridging Drizzle database repositories with Effect models, using `@effect/platform` and `platform-node` for environment-neutral filesystem, process, and socket handling, and integrating the `effect-orpc` bridge.
- For details, see [Persistence Boundaries and Platform](#6.3).
*Sources: [.claude/skills/effect-program-design/SKILL.md:39-49]*

### Effect Atom on the Frontend
Leveraging `effect-atom` to bridge Effect-managed states, services, and reactive atoms into React UI components across the frontend applications.
- For details, see [Effect Atom on the Frontend](#6.4).
*Sources: [.claude/skills/effect-program-design/SKILL.md:50]*

---

# Page: Services, Layers and Errors

# Services, Layers and Errors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/effect-program-design/references/CONFIG_SECRETS.md](.claude/skills/effect-program-design/references/CONFIG_SECRETS.md)
- [.claude/skills/effect-program-design/references/DEEP_MODULES.md](.claude/skills/effect-program-design/references/DEEP_MODULES.md)
- [.claude/skills/effect-program-design/references/ERRORS_OBSERVABILITY.md](.claude/skills/effect-program-design/references/ERRORS_OBSERVABILITY.md)
- [.claude/skills/effect-program-design/references/SERVICES_LAYERS.md](.claude/skills/effect-program-design/references/SERVICES_LAYERS.md)

</details>



This page details the Effect-TS programming model utilized across the HumanLayer monorepo (codename RIPTIDE) for backend services, daemon logic, and shared packages [6.1] (.claude/skills/effect-program-design/references/SERVICES_LAYERS.md:1-4). It covers service and layer composition, tagged error definitions, logging and observability conventions via `packages/logger`, and runtime configuration and secrets handling.

---

## 1. Overview of the Effect Pattern in RIPTIDE

The monorepo uses Effect-TS (`effect@4.0.0`) for robust dependency injection, typed errors, typed configuration, resource management, and tracing [.claude/skills/effect-program-design/references/CONFIG_SECRETS.md:1-5, .claude/skills/effect-program-design/references/SERVICES_LAYERS.md:1-4]. Services declare capabilities, layers construct implementations, and the environment serves as the dependency graph [.claude/skills/effect-program-design/references/SERVICES_LAYERS.md:1-5].

```
+-------------------------------------------------------+
                "Effect Runtime & Layer Composition"
+-------------------------------------------------------+
|  ConfigProviders (Env / Unknown)                      |
|         |                                             |
|         v                                             |
|  Live Layers (WidgetClientLive, PostgresDbLive)       |
|         |                                             |
|         v                                             |
|  Ambient Environment (Context<R>)                     |
|         |                                             |
|         v                                             |
|  Effect-returning Domain Operations (Effect<A, E, R>) |
+-------------------------------------------------------+
```

Sources:
- [.claude/skills/effect-program-design/references/CONFIG_SECRETS.md:1-5]()
- [.claude/skills/effect-program-design/references/SERVICES_LAYERS.md:1-10]()

---

## 2. Services and Layers

Services in the codebase follow a deep module design: they expose a small, domain-shaped interface while hiding substantial policy, orchestration, persistence, and adapter behavior [.claude/skills/effect-program-design/references/DEEP_MODULES.md:1-5].

### Service Shape and Operations
- **Domain-Shaped**: Operations are named for domain outcomes rather than SDK endpoints or raw table names [.claude/skills/effect-program-design/references/DEEP_MODULES.md:1-10].
- **Named Input Objects**: Every operation takes a single named input object (even for one argument) to prevent positional argument swapping [.claude/skills/effect-program-design/references/DEEP_MODULES.md:1-12].
- **No SDK Leakage**: Methods return domain values rather than raw Drizzle rows or external SDK response objects [.claude/skills/effect-program-design/references/DEEP_MODULES.md:1-12].
- **Ambient Dependencies**: Dependencies are yielded from the Effect `R` channel rather than passed as ordinary arguments [.claude/skills/effect-program-design/references/DEEP_MODULES.md:1-15].

```
+-------------------------------------------------------+
                  "Deep Module Service Architecture"
+-------------------------------------------------------+
|  Client Call / API Route                              |
|         |                                             |
|         v (Named Input Object)                        |
|  WidgetService.list({ organizationId })               |
|         |                                             |
|         +---> Yields PostgresDb (from R channel)      |
|         +---> Yields WidgetProvider (from R channel)  |
|         |                                             |
|         v                                             |
|  Domain-shaped Result / Tagged Error Union            |
+-------------------------------------------------------+
```

Sources:
- [.claude/skills/effect-program-design/references/DEEP_MODULES.md:1-25]()
- [.claude/skills/effect-program-design/references/SERVICES_LAYERS.md:1-15]()

### Live Implementation & Wiring
Implementing layers are constructed with `Layer.effect` or `Layer.scoped`, yielding required services [.claude/skills/effect-program-design/references/SERVICES_LAYERS.md:18-35].

```ts
export const WidgetServiceLive = Layer.effect(
	WidgetService,
	Effect.gen(function* () {
		const provider = yield* WidgetProvider
		return WidgetService.of({
			list: (input) => listWidgets(input).pipe(Effect.provideService(WidgetProvider, provider)),
		})
	}),
)
```

Sources:
- [.claude/skills/effect-program-design/references/SERVICES_LAYERS.md:18-35]()

---

## 3. Tagged Errors and Observability

Errors are part of the module contract. The codebase distinguishes between boundary-crossing errors encoded via networks/RPC and internal-only failures [.claude/skills/effect-program-design/references/ERRORS_OBSERVABILITY.md:1-15].

### Error Classes
- `Schema.TaggedError`: Used for errors crossing boundaries (network, HTTP, RPC, queues, persistence) that require serialization [.claude/skills/effect-program-design/references/ERRORS_OBSERVABILITY.md:8-12].
- `Data.TaggedError`: Used for internal-only failures that never require serialization [.claude/skills/effect-program-design/references/ERRORS_OBSERVABILITY.md:12-15].

### Typed Catches and Throwing Boundaries
- Use `Effect.catchTag` and `Effect.catchTags` for expected typed failures [.claude/skills/effect-program-design/references/ERRORS_OBSERVABILITY.md:18-35].
- Wrap throwing SDKs once at adapter edges using `Effect.try`/`tryPromise` and classify causes into internal tagged errors [.claude/skills/effect-program-design/references/ERRORS_OBSERVABILITY.md:42-48].

```
+-------------------------------------------------------+
              "Error Classification & Capture"
+-------------------------------------------------------+
|  Raw SDK / Driver Failure                             |
|         |                                             |
|         v (Adapter Edge: Effect.try / tryPromise)     |
|  Classify into Internal Tagged Error                  |
|         |                                             |
|         v (Effect.tapError)                           |
|  Log with Safe Context & Capture to Sentry            |
|         |                                             |
|         v (Effect.catchTags)                          |
|  Narrow to Public Caller-Actionable Error Union       |
+-------------------------------------------------------+
```

Sources:
- [.claude/skills/effect-program-design/references/ERRORS_OBSERVABILITY.md:1-50]()

---

## 4. Configuration and Secrets Handling

Configuration values and secrets are read through yieldable `Config` recipes and `ConfigProvider` layers rather than accessing `process.env` inside service logic [.claude/skills/effect-program-design/references/CONFIG_SECRETS.md:1-10].

### Config Recipes
- **Scalars**: `Config.String`, `Config.Number`, `Config.Boolean`, `Config.URL` [.claude/skills/effect-program-design/references/CONFIG_SECRETS.md:30-33].
- **Secrets**: `Config.Redacted` [.claude/skills/effect-program-design/references/CONFIG_SECRETS.md:33-34].
- **Optionals & Defaults**: `Config.option`, `Config.withDefault` [.claude/skills/effect-program-design/references/CONFIG_SECRETS.md:34-38].

### Redacted End-to-End
Credentials remain wrapped as `Redacted.Redacted<string>` through configuration objects, services, client factories, and method inputs [.claude/skills/effect-program-design/references/CONFIG_SECRETS.md:69-75]. Calling `Redacted.value(secret)` is strictly reserved for the final adapter operation (such as an authorization header or SDK constructor) [.claude/skills/effect-program-design/references/CONFIG_SECRETS.md:70-74].

```
+-------------------------------------------------------+
               "Secrets Flow & Redaction"
+-------------------------------------------------------+
|  Config.Redacted("API_KEY")                           |
|         |                                             |
|         v                                             |
|  Domain Services & Methods (Remains Redacted)         |
|         |                                             |
|         v                                             |
|  Final Adapter Operation (Redacted.value)             |
+-------------------------------------------------------+
```

Sources:
- [.claude/skills/effect-program-design/references/CONFIG_SECRETS.md:1-75]()

---

## 5. Summary Checklist for Effect Modules

| Rule | Requirement |
| :--- | :--- |
| **No `process.env`** | Use `Config` recipes during layer construction [.claude/skills/effect-program-design/references/CONFIG_SECRETS.md:6-10]. |
| **Named Inputs** | Every service operation must accept a named input object [.claude/skills/effect-program-design/references/DEEP_MODULES.md:10-15]. |
| **Tagged Errors** | Use `Schema.TaggedError` or `Data.TaggedError`; never catch via `instanceof` [.claude/skills/effect-program-design/references/ERRORS_OBSERVABILITY.md:8-24]. |
| **Secrets Protection** | Keep credentials wrapped in `Redacted` until the adapter edge [.claude/skills/effect-program-design/references/CONFIG_SECRETS.md:69-75]. |
| **No Mocks in Production** | Test-only fakes belong strictly in `test/` directories [.claude/skills/effect-program-design/references/SERVICES_LAYERS.md:65-72]. |

Sources:
- [.claude/skills/effect-program-design/references/CONFIG_SECRETS.md:103-110]()
- [.claude/skills/effect-program-design/references/DEEP_MODULES.md:1-20]()
- [.claude/skills/effect-program-design/references/ERRORS_OBSERVABILITY.md:1-50]()
- [.claude/skills/effect-program-design/references/SERVICES_LAYERS.md:1-75]()

---

# Page: Concurrency, Scheduling and Caching

# Concurrency, Scheduling and Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/effect-program-design/references/CACHING_BATCHING.md](.claude/skills/effect-program-design/references/CACHING_BATCHING.md)
- [.claude/skills/effect-program-design/references/HTTP_CLIENTS.md](.claude/skills/effect-program-design/references/HTTP_CLIENTS.md)
- [.claude/skills/effect-program-design/references/RESOURCES_CONCURRENCY.md](.claude/skills/effect-program-design/references/RESOURCES_CONCURRENCY.md)
- [.claude/skills/effect-program-design/references/SCHEDULING_WORKERS.md](.claude/skills/effect-program-design/references/SCHEDULING_WORKERS.md)

</details>



This page covers the core Effect-TS concurrency, scheduling, caching, batching, and HTTP client patterns utilized across the HumanLayer (RIPTIDE) backend services and worker daemons. It details how the codebase manages runtime resources, structured concurrency, background polling loops, typed request batching, and robust external HTTP adapters using pinned `effect@4.0.0` APIs [.claude/skills/effect-program-design/references/CACHING_BATCHING.md:1-5] [.claude/skills/effect-program-design/references/HTTP_CLIENTS.md:1-5] [.claude/skills/effect-program-design/references/RESOURCES_CONCURRENCY.md:1-4] [.claude/skills/effect-program-design/references/SCHEDULING_WORKERS.md:1-7].

---

## 1. Resource Safety and Bounded Concurrency

RIPTIDE backends model lifetime, parallelism, retries, and best-effort behavior explicitly through Effect's structured concurrency primitives [.claude/skills/effect-program-design/references/RESOURCES_CONCURRENCY.md:1-4]. Resources requiring cleanup—such as database connection pools, active subprocess handlers, sockets, and provider clients—rely on `Effect.acquireRelease`, scoped effects, and `Layer.scoped` [.claude/skills/effect-program-design/references/RESOURCES_CONCURRENCY.md:8-16]. 

Finalizers are registered immediately after successful acquisition, must be idempotent, and preserve cleanup failures [.claude/skills/effect-program-design/references/RESOURCES_CONCURRENCY.md:10-11]. Unbounded parallelism via raw promises or detached fibers is strictly avoided in favor of bounded concurrency over collections [.claude/skills/effect-program-design/references/RESOURCES_CONCURRENCY.md:25-30]:

```ts
yield* Effect.forEach(items, processItem, { concurrency: 8 })
```

Workflow state transitions are protected with atomic guards by claiming eligible work, performing external operations outside transactions, and writing outcomes conditionally [.claude/skills/effect-program-design/references/RESOURCES_CONCURRENCY.md:52-64].

Title: "Resource and Concurrency Management Flow"
```mermaid
graph TD
    subgraph "Resource Lifecycle Space"
        A["Layer.scoped"] --> B["Effect.acquireRelease"]
        B --> C["Managed Resource"]
        C --> D["Immediate Finalizer Registration"]
    end
    subgraph "Concurrency Space"
        E["Collection Fan-out"] --> F["Effect.forEach"]
        F --> G["Bounded Concurrency limit: 8"]
        G --> H["Structured Supervision"]
    end
    C --> H
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: [.claude/skills/effect-program-design/references/RESOURCES_CONCURRENCY.md:1-63]()

---

## 2. Scheduling, Polling, and Workers

Background tasks, daemon polling loops, and typed failure retries use Effect's `Schedule` and scheduling combinators [.claude/skills/effect-program-design/references/SCHEDULING_WORKERS.md:1-7]. 

* **Retries**: Typed transient failures are managed with `Effect.retry` combined with exponential backoff, jitter, and `Schedule.take(n)` to bound attempts [.claude/skills/effect-program-design/references/SCHEDULING_WORKERS.md:10-38].
* **Polling Loops**: Periodic daemons repeat successful execution passes using `Effect.repeat(Schedule.spaced(...))` while trapping expected pass errors internally to maintain the polling cadence [.claude/skills/effect-program-design/references/SCHEDULING_WORKERS.md:11-18, 67-83].
* **Scoped Workers**: Long-lived background workers are bound to a layer scope via `Effect.forkScoped` and `Layer.effectDiscard` so that scope closure cleanly interrupts and joins their lifecycle [.claude/skills/effect-program-design/references/SCHEDULING_WORKERS.md:15, 77-83].
* **Timeouts & Delays**: Real deadlines are enforced via `Effect.timeout`, and rate limits return custom delays through `Schedule.modifyDelay` [.claude/skills/effect-program-design/references/SCHEDULING_WORKERS.md:11-14, 113-127].

Sources: [.claude/skills/effect-program-design/references/SCHEDULING_WORKERS.md:1-138]()

---

## 3. Caching, Memoization, and Batching

To avoid redundant computations, database queries, and external API requests, RIPTIDE services employ Effect's built-in caching and request batching modules (`Cache`, `ScopedCache`, and `RequestResolver`) [.claude/skills/effect-program-design/references/CACHING_BATCHING.md:1-123].

* **Keyed Caches**: `Cache.make` provides concurrent deduplication where pending lookups for missing keys share a single execution thread [.claude/skills/effect-program-design/references/CACHING_BATCHING.md:7-15, 24-33].
* **Scoped Caches**: `ScopedCache` is used when individual cached values own resources requiring finalization [.claude/skills/effect-program-design/references/CACHING_BATCHING.md:11, 37].
* **Exit-Aware TTL**: `Cache.makeWith` calculates time-to-live dynamically based on the lookup `Exit` status (e.g., success-only caching or bounded negative caching) [.claude/skills/effect-program-design/references/CACHING_BATCHING.md:39-55].
* **Request Batching**: High-volume backend queries across distinct keys use `RequestResolver` combined with `Effect.request` to execute batched wire or database operations (e.g., `WHERE id IN (...)`) [.claude/skills/effect-program-design/references/CACHING_BATCHING.md:12, 71-103].

Title: "Caching and Request Batching Architecture"
```mermaid
graph TD
    subgraph "Cache Management"
        A["Cache.make"] --> B["Cache.get"]
        B -->|Miss| C["Lookup Function"]
        B -->|Hit| D["Return Cached Value"]
        C -->|Exit Success| E["Apply timeToLive Rule"]
    end
    subgraph "Batching Pipeline"
        F["Effect.request"] --> G["RequestResolver.make"]
        G --> H["Batch Entries Collection"]
        H --> I["Batch Backend Operation"]
        I --> J["Complete Unsafe / Exit Success or Fail"]
    end
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: [.claude/skills/effect-program-design/references/CACHING_BATCHING.md:1-122]()

---

## 4. HTTP Clients and Provider Adapters

Outgoing HTTP interactions with external providers (such as model APIs, tool integrations, and telemetry endpoints) are implemented using Effect's HTTP client modules (`FetchHttpClient.layer`, `HttpClient`, `HttpClientRequest`, and `HttpClientResponse`) [.claude/skills/effect-program-design/references/HTTP_CLIENTS.md:1-16].

* **Adapter Boundary**: Named adapter effects encapsulate the entire client boundary—constructing requests, attaching bearer tokens or credentials, executing calls, checking status codes, decoding bodies, and mapping transport failures into domain-specific typed errors [.claude/skills/effect-program-design/references/HTTP_CLIENTS.md:16-22].
* **Client Configuration**: Configuration is applied once via pipeline transformers (`HttpClient.mapRequest`), ensuring credentials wrapped in `Config.Redacted` are unwrapped strictly at the authorization header boundary and never leaked into logs, span attributes, or error payloads [.claude/skills/effect-program-design/references/HTTP_CLIENTS.md:26-50].
* **Transient Retries and Rate Limiting**: `HttpClient.retryTransient` handles common transport timeouts and HTTP status codes (`408`, `429`, `500`, `502`, `503`, `504`), while `HttpClient.withRateLimiter` enforces proactive pacing [.claude/skills/effect-program-design/references/HTTP_CLIENTS.md:78-90].

Sources: [.claude/skills/effect-program-design/references/HTTP_CLIENTS.md:1-116]()

---

# Page: Persistence Boundaries and Platform

# Persistence Boundaries and Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/effect-program-design/references/BOUNDARIES_PERSISTENCE.md](.claude/skills/effect-program-design/references/BOUNDARIES_PERSISTENCE.md)
- [.claude/skills/effect-program-design/references/PLATFORM.md](.claude/skills/effect-program-design/references/PLATFORM.md)
- [.claude/skills/effect-program-design/references/PLATFORM_NODE.md](.claude/skills/effect-program-design/references/PLATFORM_NODE.md)
- [.claude/skills/effect-program-design/references/REPOSITORY_EXAMPLES.md](.claude/skills/effect-program-design/references/REPOSITORY_EXAMPLES.md)
- [.claude/skills/migrate-orpc-to-effect/SKILL.md](.claude/skills/migrate-orpc-to-effect/SKILL.md)

</details>



This page covers the architectural patterns governing data persistence, boundary translation over Drizzle, platform abstractions utilizing Effect v4 (`@effect/platform` and `@effect/platform-node`), and the vendor/effect-oRPC bridge used to migrate classic procedures to typed Effect workflows in the HumanLayer monorepo.

---

## 1. Platform Abstractions (`@effect/platform` & `@effect/platform-node`)

In the HumanLayer codebase, application, domain, and service logic depend entirely on platform-neutral Effect service contracts (`effect`), while executable edges (`main.ts`, runtime layers) supply runtime-specific implementations (such as `@effect/platform-node`) [.claude/skills/effect-program-design/references/PLATFORM.md:1-10] [, .claude/skills/effect-program-design/references/PLATFORM_NODE.md:1-11].

Application code must never import Node built-ins directly (`node:fs`, `node:path`, `node:crypto`, `node:child_process`, `node:http`, etc.). Instead, services yield platform capability interfaces [.claude/skills/effect-program-design/references/PLATFORM.md:11-27]:

- **Filesystem & Paths**: `FileSystem.FileSystem` and `Path.Path` [.claude/skills/effect-program-design/references/PLATFORM.md:17-18]
- **Crypto & Digest**: `Crypto.Crypto` (e.g., `crypto.randomUUIDv7`) [.claude/skills/effect-program-design/references/PLATFORM.md:19-67]
- **Terminal & TTY**: `Terminal.Terminal` [.claude/skills/effect-program-design/references/PLATFORM.md:20-86]
- **HTTP Client/Server**: `HttpClient`, `HttpRouter`, `HttpServer` [.claude/skills/effect-program-design/references/PLATFORM.md:21-96]
- **Child Processes**: `ChildProcessSpawner` [.claude/skills/effect-program-design/references/PLATFORM.md:22-123]
- **Sockets**: `Socket.Socket` and `SocketServer.SocketServer` [.claude/skills/effect-program-design/references/PLATFORM.md:23-145]

At the composition root, `NodeServices.layer` provides the core Node bindings, and `NodeRuntime.runMain` handles process entry, signal trapping (SIGINT/SIGTERM), and fiber interruption [.claude/skills/effect-program-design/references/PLATFORM_NODE.md:24-41].

### Title: Platform Architecture and Edge Composition

```mermaid
graph TD
    sub5["Application Code"]
    sub6["Platform Contracts"]
    sub7["Node Edge Runtime"]

    sub5 -->|Yields Effect Service| sub6
    sub6 -->|Provided by Layer| sub7

    sub6 -->|"FileSystem.FileSystem"| sub7_fs["NodeFileSystem.layer"]
    sub6 -->|"Crypto.Crypto"| sub7_crypto["NodeCrypto.layer"]
    sub6 -->|"ChildProcessSpawner"| sub7_proc["NodeServices.layer"]
    sub6 -->|"HttpClient.HttpClient"| sub7_http["NodeHttpClient.layerUndici"]

    sub7_fs -.->|"Supplied at root via"| NodeRuntime["NodeRuntime.runMain"]
    sub7_crypto -.->|"Supplied at root via"| NodeRuntime
    sub7_proc -.->|"Supplied at root via"| NodeRuntime
    sub7_http -.->|"Supplied at root via"| NodeRuntime
```

Sources: [.claude/skills/effect-program-design/references/PLATFORM.md:1-158](), [.claude/skills/effect-program-design/references/PLATFORM_NODE.md:1-186]()

---

## 2. Persistence Boundaries and Drizzle Integration

Persistence is treated as an external adapter layer: driver errors, storage rows, and raw SQL exceptions do not belong in the public domain service contract [.claude/skills/effect-program-design/references/BOUNDARIES_PERSISTENCE.md:1-5]. 

The persistence boundary pattern follows these rules:
1. **Service Seam**: Substantial query and update workflows are encapsulated as independent Effect values utilizing the `PostgresDb` service [.claude/skills/effect-program-design/references/BOUNDARIES_PERSISTENCE.md:18-22].
2. **Error Translation**: Driver failures are caught at the boundary and mapped to tagged internal errors (e.g., `PostgresDbQueryError`, `PostgresDbTransactionError`) before crossing into service logic [.claude/skills/effect-program-design/references/BOUNDARIES_PERSISTENCE.md:10-12] [, .claude/skills/migrate-orpc-to-effect/SKILL.md:142-150].
3. **Transactions**: Use atomic database operations (`postgres.transaction`) for lifecycle claims and state transitions. Transactions are never kept open across network calls [.claude/skills/effect-program-design/references/BOUNDARIES_PERSISTENCE.md:23-30].

### Title: Persistence Boundary and Transaction Flow

```mermaid
graph TD
    sub1["oRPC Procedure / Domain Service"]
    sub2["PostgresDb Service"]
    sub3["Drizzle ORM Client"]
    sub4["PostgreSQL Database"]

    sub1 -->|"Calls postgres.transaction()"| sub2
    sub2 -->|"Executes transaction tx"| sub3
    sub3 -->|"Submits SQL statement"| sub4
    sub4 -->|"Returns rows / driver error"| sub3
    sub3 -->|"Wraps result or raises Driver Error"| sub2
    sub2 -->|"Maps to PostgresDbQueryError / TransactionError"| sub1
    sub1 -->|"Catches via Effect.catchTags / mapPostgresErrorToResponse"| sub1_handled["Handled Response / oRPC Error"]
```

Sources: [.claude/skills/effect-program-design/references/BOUNDARIES_PERSISTENCE.md:1-44](), [.claude/skills/migrate-orpc-to-effect/SKILL.md:100-194]()

---

## 3. Vendor / Effect-oRPC Bridge

Migrating oRPC procedures from classic async handlers to Effect-backed implementations is performed incrementally using specialized Effect-based oRPC bases defined in `apps/riptide-api/src/orpc/effect-base.ts` [.claude/skills/migrate-orpc-to-effect/SKILL.md:1-84].

### Base Mappings

| Classic oRPC Base | Effect-Backed oRPC Base |
| :--- | :--- |
| `apiBaseOrgRequired` | `effectOrpcBaseOrganizationRequired` [.claude/skills/migrate-orpc-to-effect/SKILL.md:77-80] |
| `apiBasePublic` | `effectOrpcBasePublic` [.claude/skills/migrate-orpc-to-effect/SKILL.md:78-81] |
| `apiBaseForOrganizationAdmin` | `effectOrpcBaseForOrganizationAdmin` [.claude/skills/migrate-orpc-to-effect/SKILL.md:79-82] |
| `daemonBase` | `effectOrpcDaemonBase` [.claude/skills/migrate-orpc-to-effect/SKILL.md:80-83] |

When implementing a migrated procedure (`.effect.ts`), handlers yield required services (such as `PostgresDb`), execute queries via Drizzle wrappers, and use `Effect.catchTags` to translate domain and database failures into strict oRPC response errors [.claude/skills/migrate-orpc-to-effect/SKILL.md:100-159].

Sources: [.claude/skills/migrate-orpc-to-effect/SKILL.md:1-539]()

---

## 4. Error Recovery, Capture-Before-Narrow, and Seam Testing

Error handling across persistence and platform boundaries adheres to strict classification principles:

- **Capture Before Narrow**: Persistence or driver failures indicating degraded capabilities are tapped (`Effect.tapError`), logged, and reported to Sentry while retaining internal driver classifications, before being narrowed to public caller-actionable outcomes (such as `Unavailable`) [.claude/skills/effect-program-design/references/BOUNDARIES_PERSISTENCE.md:31-36].
- **Tagged Errors**: Use `Schema.TaggedError` when errors cross network/RPC boundaries, and `Data.TaggedError` for internal-only failures [.claude/skills/effect-program-design/references/BOUNDARIES_PERSISTENCE.md:15-17].
- **Recovery**: Recover using `catchTag` or `catchTags`. Never use manual `_tag` comparisons, `instanceof` checks, or raw error string matching [.claude/skills/effect-program-design/references/BOUNDARIES_PERSISTENCE.md:15-17] [, .claude/skills/effect-program-design/references/REPOSITORY_EXAMPLES.md:22-27].
- **Testing**: Persistence seams must be tested against real ephemeral databases when behavior depends on SQL semantics, constraints, transactions, or JSONB handling. Module mocks and spies are strictly prohibited for persistence testing [.claude/skills/effect-program-design/references/BOUNDARIES_PERSISTENCE.md:37-44].

Sources: [.claude/skills/effect-program-design/references/BOUNDARIES_PERSISTENCE.md:1-44](), [.claude/skills/effect-program-design/references/REPOSITORY_EXAMPLES.md:1-52]()

---

# Page: Effect Atom on the Frontend

# Effect Atom on the Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/effect-program-design/SKILL.md](.claude/skills/effect-program-design/SKILL.md)
- [.claude/skills/effect-program-design/references/EFFECT_ATOM.md](.claude/skills/effect-program-design/references/EFFECT_ATOM.md)

</details>



## Purpose and Scope

This page documents the integration of `effect-atom` and `@effect-atom/atom-react` within the frontend architecture of the HumanLayer (RIPTIDE) application [.claude/skills/effect-program-design/references/EFFECT_ATOM.md:1-9](). The primary purpose of `effect-atom` in this codebase is to bridge typed Effect services directly into React components, providing reactive state management, query handling, and mutation execution without bypassing the core Effect runtime or leaking imperative promise state into the UI tier [.claude/skills/effect-program-design/references/EFFECT_ATOM.md:21-28]().

Sources: `[.claude/skills/effect-program-design/references/EFFECT_ATOM.md:1-53]`, `[.claude/skills/effect-program-design/SKILL.md:1-103]`

---

## Architecture and Integration Principles

The `effect-atom` integration follows strict architectural boundaries to ensure that business logic and external input/output operations remain encapsulated within Effect services, while atoms act purely as adapters to reactive UI state [.claude/skills/effect-program-design/references/EFFECT_ATOM.md:21-24]().

- **Service Separation**: Domain logic and external I/O reside entirely in Effect services. Atoms do not become secondary business logic or persistence layers [.claude/skills/effect-program-design/references/EFFECT_ATOM.md:21-24]().
- **Composition Roots**: Atom runtimes are constructed from application layers at designated composition roots [.claude/skills/effect-program-design/references/EFFECT_ATOM.md:25-27]().
- **Typed Error Preservation**: Typed Effect errors are preserved all the way to the UI boundary, where `Result` and `Cause` values are rendered or matched using supported library helpers rather than ad-hoc tag checks [.claude/skills/effect-program-design/references/EFFECT_ATOM.md:33-36]().

### Diagram: Effect Service to React Component Bridge

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UIComponent["ReactUIComponent"]
        AtomBridge["EffectAtomBridge"]
        ServiceLayer["EffectServiceLayer"]
    end

    subgraph "CodeEntitySpace"
        ReactHook["useAtomResult"]
        AtomDefinition["AtomFamilyOrInstance"]
        EffectService["EffectServiceOperation"]
    end

    UIComponent -->|"consumes"| ReactHook
    ReactHook -->|"subscribesTo"| AtomDefinition
    AtomDefinition -->|"invokes"| EffectService
    EffectService -->|"encapsulates"| ServiceLayer

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: `[.claude/skills/effect-program-design/references/EFFECT_ATOM.md:21-36]`

---

## Runtime Construction and Atom Management

Production dependency assembly for atoms occurs at explicit composition roots [.claude/skills/effect-program-design/references/EFFECT_ATOM.md:25-27](). When defining state that depends on dynamic inputs (such as entity IDs or filter parameters), atom families and keyed facilities are utilized to maintain stable identity [.claude/skills/effect-program-design/references/EFFECT_ATOM.md:29-30]().

- **Scope and Finalization**: Effectful atoms respect atom scoping and finalization rules. Cleanup and keep-alive behaviors are governed by the library's runtime management rather than standard React mount/unmount semantics [.claude/skills/effect-program-design/references/EFFECT_ATOM.md:31-32]().
- **Stable Identifiers**: Atom families ensure that identity is stable by input, preventing unnecessary re-instantiations during re-renders [.claude/skills/effect-program-design/references/EFFECT_ATOM.md:29-30]().

### Diagram: Atom Runtime Lifecycle

```mermaid
graph TD
    subgraph "Initialization"
        Root["CompositionRoot"] -->|"buildsRuntime"| Runtime["EffectAtomRuntime"]
        Runtime -->|"registers"| Registry["AtomRegistry"]
    end

    subgraph "Execution"
        Registry -->|"evaluates"| AtomInstance["AtomInstance"]
        AtomInstance -->|"acquiresScope"| ResourceScope["EffectScope"]
        ResourceScope -->|"releases"| Cleanup["FinalizationAndCleanup"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

Sources: `[.claude/skills/effect-program-design/references/EFFECT_ATOM.md:25-32]`

---

## React Integration and Mutations

React components interact with Effect atoms via hooks exported by `@effect-atom/atom-react` [.claude/skills/effect-program-design/references/EFFECT_ATOM.md:38-40](). 

- **Hook Usage**: Components use hooks like `useAtomResult` to consume atom states. Manual `useEffect` hooks are never used to mirror atom state into local React state; derivations happen natively during render or via reactive atom facilities [.claude/skills/effect-program-design/references/EFFECT_ATOM.md:38-43]().
- **Mutation Execution**: Mutations invoke deep service operations using named input objects [.claude/skills/effect-program-design/references/EFFECT_ATOM.md:35-37](). They do not pass raw clients, credentials, layers, or database rows across the boundary [.claude/skills/effect-program-design/references/EFFECT_ATOM.md:35-37]().

Sources: `[.claude/skills/effect-program-design/references/EFFECT_ATOM.md:38-44]`

---

## Testing Strategy for Effect Atoms

Testing of atom-driven UI interactions separates domain logic from UI binding layers:

- **Service Independence**: Domain services are tested independently using Effect layers and deterministic test services [.claude/skills/effect-program-design/references/EFFECT_ATOM.md:45-48]().
- **Atom Integration**: Atom integrations are validated using the library's test and runtime facilities, asserting explicit results and end states without relying on timing sleeps or brittle module mocks [.claude/skills/effect-program-design/references/EFFECT_ATOM.md:45-49]().

Sources: `[.claude/skills/effect-program-design/references/EFFECT_ATOM.md:45-50]`

---

# Page: Supporting Services and Libraries

# Supporting Services and Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The Supporting Services and Libraries domain encompasses auxiliary backend applications, serverless functions, AI integration packages, billing logic, and utility libraries that support the core HumanLayer (RIPTIDE) platform [README.md:1-24](). This parent page provides a high-level architectural overview of these auxiliary modules, which include serverless infrastructure workers, AI-driven assistant tools, Stripe billing integrations, and shared utility packages [README.md:16-22](). 

For detailed technical specifications, implementation guides, and operational workflows, consult the respective child pages:
- [AI Agents Package](#7.1)
- [Billing and Stripe](#7.2)
- [Lambda Jobs and Operational Services](#7.3)
- [Git Attribution and Misc Libraries](#7.4)

---

## 7.1 AI Agents Package

The AI agents package (`packages/ai`) provides intelligent assistant capabilities embedded across the HumanLayer ecosystem. Built on top of the Anthropic SDK and Vercel AI SDK, it powers features such as automated documentation research, session summarization, and task generation [README.md:22-22](). It also includes an evaluation harness designed to test agent prompt resilience and output accuracy.

For detailed documentation on prompt templates, SDK integrations, and evaluation procedures, see [AI Agents Package](#7.1).

### AI Services Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Doc Researcher"] --> B["Session Summarizer"]
        B --> C["Task Generator"]
    end

    subgraph "Code Entity Space (packages/ai)"
        D["packages/ai/src/researcher.ts"] --> E["packages/ai/src/summarizer.ts"]
        E --> F["packages/ai/src/task-gen.ts"]
        G["packages/ai/src/eval-harness.ts"] --> D
    end

    A -.-> D
    B -.-> E
    C -.-> F
```
Sources: [README.md:22-22]()

---

## 7.2 Billing and Stripe

The billing domain handles customer subscriptions, plan tiers, and payment processing via Stripe [README.md:22-22](). It spans shared validation modules (`packages/billing`), server-side billing routes in `apps/riptide-api`, and admin UI components [README.md:13-22](). It also supports local testing workflows using Stripe test clocks and CLI integration tools.

For setup guides, webhook verification flows, and pricing tier configurations, see [Billing and Stripe](#7.2).

### Billing Workflow Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Subscription Verification"] --> B["Stripe Webhook Handler"]
        B --> C["Plan Tier Resolution"]
    end

    subgraph "Code Entity Space"
        D["packages/billing/src/stripe.ts"] --> E["apps/riptide-api/src/routes/billing.ts"]
        E --> F["apps/riptide-cloud/src/components/BillingSettings.tsx"]
    end

    A -.-> D
    B -.-> E
    C -.-> F
```
Sources: [README.md:13-22]()

---

## 7.3 Lambda Jobs and Operational Services

Operational infrastructure includes serverless AWS Lambda functions and edge configuration services that handle database migrations, automated server updates, stale daemon sweeps, and periodic database maintenance [README.md:16-16](). These services operate asynchronously to maintain cluster health and state consistency.

| Service App | Primary Role | Reference |
| :--- | :--- | :--- |
| `apps/riptide-migrator` | Executes database migrations in serverless environments. | [README.md:16-16]() |
| `apps/updater-server` | Manages desktop client and CLI binary update distributions. | [README.md:16-16]() |
| `apps/stale-daemon-sweeper` | Reaps inactive daemon hosts and cleans up expired leases. | [README.md:16-16]() |
| `apps/database-maintenance-function` | Performs scheduled vacuuming and index upkeep on Postgres. | [README.md:16-16]() |

For deployment configurations, serverless handlers, and routing rules, see [Lambda Jobs and Operational Services](#7.3).

### Operational Infrastructure Bridge

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Database Migration Job"] --> B["Stale Daemon Sweeper"]
        B --> C["Updater Server Distribution"]
    end

    subgraph "Code Entity Space"
        D["apps/riptide-migrator/src/index.ts"] --> E["apps/stale-daemon-sweeper/src/main.ts"]
        E --> F["apps/updater-server/src/server.ts"]
    end

    A -.-> D
    B -.-> E
    C -.-> F
```
Sources: [README.md:16-16]()

---

## 7.4 Git Attribution and Misc Libraries

A collection of lightweight shared libraries provides specialized helper utilities across the monorepo [README.md:22-22](). These include `packages/git-attribution` for resolving commit authorship and developer metadata, infrastructure helper packages (`packages/pulumi-helpers`), and shared testing utilities (`packages/test-fixtures`).

For API definitions, helper functions, and usage guidelines, see [Git Attribution and Misc Libraries](#7.4).

Sources: [README.md:22-22]()

---

# Page: AI Agents Package

# AI Agents Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/subagent-orchestrator/SKILL.md](.claude/skills/subagent-orchestrator/SKILL.md)
- [CLAUDE.md](CLAUDE.md)

</details>



## Purpose and Scope

The `packages/ai` package (`@humanlayer/ai`) serves as the core repository for auxiliary artificial intelligence capabilities within the HumanLayer monorepo [CLAUDE.md:28-28](). It houses specialized agents—specifically the document researcher, session summarizer, and task generator—built on top of the Anthropic SDK and the Vercel AI SDK [CLAUDE.md:28-28](). Additionally, the package includes an evaluation harness designed to test, benchmark, and validate agent outputs against expected baseline behaviors.

Sources:
- `CLAUDE.md:28-28`

---

## Architecture and SDK Integration

The AI agents package integrates foundational large language model providers with specialized agent logic. By utilizing the Vercel AI SDK alongside direct Anthropic SDK integrations, the package standardizes prompt construction, model invocation, and structured output parsing.

```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    sub6["CodeEntitySpace"]
    
    sub5 -->|UserPrompt| sub6
    
    sub6 --> A["packages/ai"]
    A --> B["VercelAISDK"]
    A --> C["AnthropicSDK"]
    
    B --> D["DocResearcherAgent"]
    B --> E["SessionSummarizerAgent"]
    B --> F["TaskGeneratorAgent"]
    
    C --> D
    C --> E
    C --> F
    
    style A fill:#fff,stroke:#000,stroke-width:2px
    style B fill:#fff,stroke:#000,stroke-width:2px
    style C fill:#fff,stroke:#000,stroke-width:2px
    style D fill:#fff,stroke:#000,stroke-width:2px
    style E fill:#fff,stroke:#000,stroke-width:2px
    style F fill:#fff,stroke:#000,stroke-width:2px
```
*Figure 1: Natural Language Space to Code Entity Space mapping for `packages/ai` agent orchestration.*

Sources:
- `CLAUDE.md:28-28`

---

## Agent Specializations

The package provides three primary agent archetypes designed to assist developers and background daemon workers during coding sessions:

1. **Doc Researcher**: Scans repositories, documentation files, and online resources to synthesize relevant context for active coding tasks.
2. **Session Summarizer**: Processes raw message streams and tool outputs from agent execution sessions (such as Claude Code or Codex runs) to generate concise, human-readable summaries.
3. **Task Generator**: Analyzes transcripts, issues, or pull request diffs to automatically formulate follow-up tasks or discrete work items.

```mermaid
graph TD
    sub1["NaturalLanguageSpace"]
    sub2["CodeEntitySpace"]
    
    sub1 -->|RawSessionOutput| sub2
    
    sub2 --> G["packages/ai/SessionSummarizer"]
    sub2 --> H["packages/ai/DocResearcher"]
    sub2 --> I["packages/ai/TaskGenerator"]
    
    G --> J["StructuredSummaryArtifact"]
    H --> K["ResearchContextDoc"]
    I --> L["DerivedTasks"]
    
    style G fill:#fff,stroke:#000,stroke-width:2px
    style H fill:#fff,stroke:#000,stroke-width:2px
    style I fill:#fff,stroke:#000,stroke-width:2px
    style J fill:#fff,stroke:#000,stroke-width:2px
    style K fill:#fff,stroke:#000,stroke-width:2px
    style L fill:#fff,stroke:#000,stroke-width:2px
```
*Figure 2: Data transformation flow from raw inputs to structured agent artifacts via `packages/ai` modules.*

Sources:
- `CLAUDE.md:28-28`

---

## Evaluation Harness

To ensure reliability across model updates and prompt modifications, `packages/ai` includes an evaluation harness. This harness runs deterministic test suites against agent implementations, measuring metrics such as instruction adherence, hallucination rates, and structured schema conformity.

Sources:
- `CLAUDE.md:28-28`

---

# Page: Billing and Stripe

# Billing and Stripe

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/stripe-billing-verification/SKILL.md](.claude/skills/stripe-billing-verification/SKILL.md)
- [.claude/skills/stripe-billing-verification/references/cli-and-test-clocks.md](.claude/skills/stripe-billing-verification/references/cli-and-test-clocks.md)

</details>



This page details the billing subsystem for HumanLayer (RIPTIDE), covering the package structure (`packages/billing`), webhook intake routes in `riptide-api`, billing UI routes, and the local Stripe verification workflow utilizing the Stripe CLI and Test Clocks.

---

## 1. Billing Endpoints and Webhook Architecture

The `riptide-api` service exposes webhook endpoints (such as `http://localhost:8700/webhooks/stripe`) to ingest asynchronous lifecycle events from Stripe [.claude/skills/stripe-billing-verification/SKILL.md:16-16](). 

Stripe secures these deliveries using cryptographic signatures passed via the `Stripe-Signature` header [.claude/skills/stripe-billing-verification/references/cli-and-test-clocks.md:7-11](). Successful signature validation mandates:
- The untouched raw UTF-8 request body [.claude/skills/stripe-billing-verification/references/cli-and-test-clocks.md:9-9]().
- The `Stripe-Signature` header [.claude/skills/stripe-billing-verification/references/cli-and-test-clocks.md:10-10]().
- The active signing secret (`STRIPE_WEBHOOK_SECRET`) corresponding to the delivery path [.claude/skills/stripe-billing-verification/references/cli-and-test-clocks.md:11-11]().

If the payload body is parsed, reserialized, or otherwise transformed prior to signature checks, verification via `stripe.webhooks.constructEvent(...)` fails [.claude/skills/stripe-billing-verification/references/cli-and-test-clocks.md:13-13](). Unsigned or invalidly signed requests yield a `400` status code [.claude/skills/stripe-billing-verification/SKILL.md:101-108]().

### Diagram: Webhook Intake and Verification Flow

```mermaid
graph TD
  Stripe["StripeAPI"] -->|PostRequest| Route["http://localhost:8700/webhooks/stripe"]
  Route -->|RawBodyAndHeader| Validator["StripeConstructEvent"]
  Validator -->|UnsignedOrInvalid| BadReq["Return400Error"]
  Validator -->|ValidSignature| ApiHandler["RiptideApiHandler"]
  ApiHandler -->|WriteLogs| LogFiles["~/.humanlayer/riptide/logs/riptide-api-dev-..."]
```
*Sources: [.claude/skills/stripe-billing-verification/SKILL.md:16-27](), [.claude/skills/stripe-billing-verification/references/cli-and-test-clocks.md:5-13]()

Sources: [.claude/skills/stripe-billing-verification/SKILL.md:16-27](), [.claude/skills/stripe-billing-verification/references/cli-and-test-clocks.md:5-13]()

---

## 2. Stripe CLI Forwarding and Smoke Tests

Local development relies on the Stripe CLI to forward events to the local `riptide-api` instance [.claude/skills/stripe-billing-verification/SKILL.md:8-8](). 

### Secret Capture and Forwarding

The workflow separates secret discovery from event forwarding [.claude/skills/stripe-billing-verification/references/cli-and-test-clocks.md:24-32](). The command `stripe listen --print-secret` acts as a one-shot discovery mechanism that prints the transient local CLI forwarding secret and exits immediately [.claude/skills/stripe-billing-verification/SKILL.md:51-51](), [.claude/skills/stripe-billing-verification/references/cli-and-test-clocks.md:26-30](). This value must be exported to `STRIPE_WEBHOOK_SECRET` [.claude/skills/stripe-billing-verification/SKILL.md:13-13]():

```bash
export STRIPE_WEBHOOK_SECRET="$(stripe listen --print-secret | tr -d '\r\n')"
```

Because long-running forwarding processes remain attached to the terminal, output should be captured using `tee` to preserve immediate readiness logs while keeping historical records [.claude/skills/stripe-billing-verification/SKILL.md:55-66](), [.claude/skills/stripe-billing-verification/references/cli-and-test-clocks.md:34-43]():

```bash
LISTENER_LOG=/tmp/stripe-billing-verification/stripe-listen.log
mkdir -p "$(dirname "$LISTENER_LOG")"
stripe listen --forward-to http://localhost:8700/webhooks/stripe \
  2>&1 | tee "$LISTENER_LOG"
```

### Smoke Testing with Triggers

Smoke testing validates route reception using predefined event fixtures via `stripe trigger` [.claude/skills/stripe-billing-verification/SKILL.md:18-19](), [.claude/skills/stripe-billing-verification/references/cli-and-test-clocks.md:69-75]():
- `stripe trigger payment_intent.succeeded` [.claude/skills/stripe-billing-verification/SKILL.md:18-18]()
- `stripe trigger customer.subscription.created` [.claude/skills/stripe-billing-verification/SKILL.md:19-19]()
- `stripe trigger customer.subscription.updated` [.claude/skills/stripe-billing-verification/SKILL.md:115-115]()

### Diagram: CLI Forwarding and Smoke Test Sequence

```mermaid
graph TD
  CLI1["StripeListenPrintSecret"] -->|ExportSecret| Env["STRIPE_WEBHOOK_SECRET"]
  CLI2["StripeListenForwardTo"] -->|ForwardEvents| LocalAPI["riptide-api:8700"]
  Trigger["StripeTriggerEvent"] -->|EmitFixture| CLI2
  LocalAPI -->|LogOutput| LogStore["/tmp/stripe-billing-verification/stripe-listen.log"]
```
*Sources: [.claude/skills/stripe-billing-verification/SKILL.md:13-20](), [.claude/skills/stripe-billing-verification/references/cli-and-test-clocks.md:24-49]()

Sources: [.claude/skills/stripe-billing-verification/SKILL.md:13-20](), [.claude/skills/stripe-billing-verification/references/cli-and-test-clocks.md:24-49]()

---

## 3. Test Clocks and Lifecycle Simulation

While `stripe trigger` handles basic route acceptance, complex billing timelines require Test Clocks in Stripe test mode [.claude/skills/stripe-billing-verification/SKILL.md:122-124](), [.claude/skills/stripe-billing-verification/references/cli-and-test-clocks.md:69-78]().

### Workflow Steps

1. Create a fresh Test Clock with a target frozen time [.claude/skills/stripe-billing-verification/SKILL.md:30-30]():
   ```bash
   stripe test_helpers test_clocks create --frozen-time <unix-ts>
   ```
2. Attach a newly created customer to the Test Clock [.claude/skills/stripe-billing-verification/SKILL.md:41-41]().
3. Instantiate subscriptions or billing objects tied to that customer [.claude/skills/stripe-billing-verification/SKILL.md:128-128]().
4. Advance time using the CLI test helpers [.claude/skills/stripe-billing-verification/SKILL.md:31-31]():
   ```bash
   stripe test_helpers test_clocks advance <clock-id> --frozen-time <unix-ts>
   ```
5. Poll clock readiness, treating `test_helpers.test_clock.advancing` as an intermediate state and waiting for `test_helpers.test_clock.ready` before checking assertions [.claude/skills/stripe-billing-verification/SKILL.md:41-41](), [.claude/skills/stripe-billing-verification/references/cli-and-test-clocks.md:82-87]().

> **Note on Timing Constraints**: Invoice finalization can lag slightly past nominal boundaries. Advancing the clock by an extra hour is often necessary to capture renewal events [.claude/skills/stripe-billing-verification/references/cli-and-test-clocks.md:87-88]().

Sources: [.claude/skills/stripe-billing-verification/SKILL.md:30-32](), [.claude/skills/stripe-billing-verification/references/cli-and-test-clocks.md:80-90]()

---

## 4. Troubleshooting and Operational Guidelines

Common failures during billing verification typically stem from misconfigured secrets or environment mismatches.

### Secret Mismatches
Stripe CLI forwarding secrets and Dashboard endpoint secrets are **not** interchangeable [.claude/skills/stripe-billing-verification/SKILL.md:46-48](), [.claude/skills/stripe-billing-verification/references/cli-and-test-clocks.md:15-22](). If signature validation fails:
- Verify that `STRIPE_WEBHOOK_SECRET` matches the active delivery path (CLI vs Dashboard vs ngrok) [.claude/skills/stripe-billing-verification/SKILL.md:45-49](), [.claude/skills/stripe-billing-verification/references/cli-and-test-clocks.md:101-101]().
- Ensure the API process was restarted after environment variable updates [.claude/skills/stripe-billing-verification/references/cli-and-test-clocks.md:105-105]().

### Log Inspection
When requests return `2xx` but downstream side effects fail, component-specific diagnostic logs can be found under `~/.humanlayer/riptide/logs/` [.claude/skills/stripe-billing-verification/SKILL.md:68-82](), [.claude/skills/stripe-billing-verification/references/cli-and-test-clocks.md:51-57]():
- Check `riptide-api-dev-...` files for webhook parsing errors and stack traces [.claude/skills/stripe-billing-verification/SKILL.md:81-82](), [.claude/skills/stripe-billing-verification/references/cli-and-test-clocks.md:66-66]().
- Check `riptide-daemon-dev-...` files for daemon-side operational issues [.claude/skills/stripe-billing-verification/SKILL.md:80-80](), [.claude/skills/stripe-billing-verification/references/cli-and-test-clocks.md:65-65]().

List recent logs via [.claude/skills/stripe-billing-verification/SKILL.md:74-78]():
```bash
ls -tr -la ~/.humanlayer/riptide/logs/ | tail -n 10
```

Sources: [.claude/skills/stripe-billing-verification/SKILL.md:43-83](), [.claude/skills/stripe-billing-verification/references/cli-and-test-clocks.md:51-68(), 103-108]()

---

# Page: Lambda Jobs and Operational Services

# Lambda Jobs and Operational Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/notify-release.yml](.github/workflows/notify-release.yml)
- [Caddyfile](Caddyfile)

</details>



## Purpose and Scope

This page details the operational services, deployment infrastructure, edge configurations, and background maintenance components supporting the HumanLayer (RIPTIDE) platform. The scope includes edge routing via Caddy, database migration utilities (`apps/riptide-migrator`), update distribution servers, daemon hygiene services (`stale-daemon-sweeper`), periodic database maintenance (`database-maintenance-function`), and automated release dispatching workflows.

---

## Caddy Edge Configuration and Reverse Proxying

The edge routing layer is defined in the root `Caddyfile`. It handles secure termination (`https://localhost:4443` and `https://localhost:4444`) and proxies incoming requests to local backend services with disabled buffering to support streaming responses, Server-Sent Events (SSE), and real-time Electric SQL sync streams.

```mermaid
graph TD
    Client["Client Browser/Desktop"] -->|"https://localhost:4443"| CaddyTLS1[Caddy Edge TLS]
    Client -->|"https://localhost:4444"| CaddyTLS2[Caddy Edge TLS]
    CaddyTLS1 -->|"reverse_proxy localhost:8888"| BackendAPI["Riptide API / Proxy"]
    CaddyTLS2 -->|"reverse_proxy localhost:5537"| ElectricProxy["Electric Proxy"]

    sub5["Caddyfile"]
    style sub5 fill:none,stroke:#000,stroke-width:1px
```

*Diagram 1: Edge routing and proxying topology defined in the `Caddyfile`.*

As configured in `Caddyfile`, logging is restricted to warning levels [Caddyfile:1-5](). The proxy targets disable response buffering by setting `flush_interval -1` and appending headers to prevent caching and proxy buffering (`X-Accel-Buffering "no"`):

```caddy
https://localhost:4443 {
	reverse_proxy localhost:8888 {
		flush_interval -1
	}
	header {
		Cache-Control "no-cache, no-transform"
		X-Accel-Buffering "no"
	}
}

https://localhost:4444 {
	reverse_proxy localhost:5537 {
		flush_interval -1
	}
	header {
		Cache-Control "no-cache, no-transform"
		X-Accel-Buffering "no"
	}
}
```
*Source: [Caddyfile:7-25]()*

Sources: [Caddyfile:1-25]()

---

## Operational Services and Background Daemons

Beyond the core API and daemon processes, several operational services execute infrastructure maintenance, database migrations, and client update management:

1. **`apps/riptide-migrator`**: A dedicated containerized or CLI migration runner responsible for executing Drizzle ORM database migrations against the primary PostgreSQL instance during deployments.
2. **`updater-server`**: Serves binary updates, release manifests, and version check endpoints for desktop applications (Electron/Tauri) and CLI clients.
3. **`stale-daemon-sweeper`**: A periodic background worker that identifies daemon hosts failing to send heartbeat pings, marking them as offline and releasing associated worktree leases or locks.
4. **`database-maintenance-function`**: A serverless function or cron worker performing periodic PostgreSQL maintenance tasks, such as `VACUUM ANALYZE`, index reindexing, and pruning transient event logs.

```mermaid
graph TD
    Migrator["apps/riptide-migrator"] -->|"Executes Drizzle Migrations"| PostgresDB[(Postgres DB)]
    Sweeper["stale-daemon-sweeper"] -->|"Queries Heartbeats"| PostgresDB
    Maintenance["database-maintenance-function"] -->|"Performs VACUUM/Analyze"| PostgresDB
    Updater["updater-server"] -->|"Serves Binaries/Manifests"| DesktopClients["Desktop & CLI Clients"]

    sub6["Operational Services"]
    style sub6 fill:none,stroke:#000,stroke-width:1px
```

*Diagram 2: Operational services interacting with data storage and clients.*

Sources: [Caddyfile:1-25]()

---

## Release Notification Pipeline

To coordinate deployments and trigger downstream packaging, the monorepo utilizes a GitHub Actions workflow (`.github/workflows/notify-release.yml`) that dispatches build requests to an external release repository once CI checks pass successfully on the `main` branch.

```mermaid
graph TD
    Push["Git Push to main"] --> CI["Workflow: Check Build Test"]
    CI -->|"Conclusion == success & Event == push"| NotifyJob["notify Job"]
    NotifyJob -->|"gh workflow run main.yml"| ReleaseRepo["Release Repository"]

    sub7["notify-release.yml"]
    style sub7 fill:none,stroke:#000,stroke-width:1px
```

*Diagram 3: Automated release dispatch triggered by `.github/workflows/notify-release.yml`.*

The workflow executes only on pushes to `main` within the official repository when `RELEASE_REPO` is configured:

```yaml
name: Notify release repo

on:
  workflow_run:
    workflows: ["Check, Build, Test"]
    types: [completed]
    branches: [main]

permissions: {}

jobs:
  notify:
    if: >-
      github.event.workflow_run.conclusion == 'success' &&
      github.event.workflow_run.event == 'push' &&
      github.event.workflow_run.head_repository.full_name == github.repository &&
      vars.RELEASE_REPO != ''
    runs-on: ubuntu-latest
    steps:
      - name: Dispatch the release repo's main workflow
        env:
          GH_TOKEN: ${{ secrets.RELEASE_DISPATCH_PAT }}
          RELEASE_REPO: ${{ vars.RELEASE_REPO }}
          RELEASE_REF: ${{ vars.RELEASE_REF || 'main' }}
          DRY_RUN: ${{ vars.RELEASE_DRY_RUN || 'false' }}
          SHA: ${{ github.event.workflow_run.head_sha }}
          PUBLIC_REPO: ${{ github.repository }}
        run: |
          gh workflow run main.yml --repo "$RELEASE_REPO" --ref "$RELEASE_REF" \
            -f sha="$SHA" -f public_repo="$PUBLIC_REPO" -f dry_run="$DRY_RUN"
          echo "Dispatched $RELEASE_REPO main.yml on $RELEASE_REF for $PUBLIC_REPO@$SHA (dry_run=$DRY_RUN)"
```
*Source: [.github/workflows/notify-release.yml:1-35]()*

Sources: [.github/workflows/notify-release.yml:1-35]()

---

# Page: Git Attribution and Misc Libraries

# Git Attribution and Misc Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/calldiff/SKILL.md](.claude/skills/calldiff/SKILL.md)
- [CLAUDE.md](CLAUDE.md)

</details>



## Purpose and Scope
This page documents the auxiliary shared libraries housed under the `packages/` workspace of the HumanLayer monorepo, specifically focusing on `packages/test-fixtures`, git attribution utilities, infrastructure deployment helpers (`pulumi-helpers`), and other small shared packages that support testing, infrastructure management, and commit tracking across the Riptide ecosystem.

---

## 1. Test Fixtures and Electric SQL Test Contexts (`packages/test-fixtures`)

The `@humanlayer/test-fixtures` package provides factory functions, mock generators, and Docker-backed utilities for bootstrapping integration tests and Electric SQL test contexts [CLAUDE.md:32-32](). Because integration tests across `@humanlayer/riptide-api`, `@humanlayer/billing`, and `@humanlayer/riptide-electric-proxy` require live database states and sync proxies, `packages/test-fixtures` abstracts the lifecycle management of these dependencies.

```mermaid
graph TD
    subcode [Code Entity Space]
    TestRunner["Test Runner (Vitest)"] -->|calls| FixtureFactory["packages/test-fixtures"]
    FixtureFactory -->|spawns| DockerContext["Docker Test Containers"]
    DockerContext -->|seeds| PostgresDB["PostgreSQL Database"]
    PostgresDB -->|syncs via| ElectricProxy["@humanlayer/riptide-electric-proxy"]
    ElectricProxy -->|provides state to| TestInstance["Integration Test Suite"]
```
*Figure 1: Test Fixtures and Electric SQL Test Context Lifecycle.*

Sources: `CLAUDE.md:32-32`

---

## 2. Git Attribution and Commit Tracking (`packages/git-attribution`)

The `packages/git-attribution` library provides utilities for parsing Git history, extracting commit metadata, and mapping code modifications back to specific agent sessions, tasks, and human reviewers. This ensures accountability and traceability within the Research-Plan-Implement (RPI) workflow.

```mermaid
sequenceDiagram
    participant GitRepo as "Git Repository"
    participant AttrLib as "packages/git-attribution"
    participant ApiServer as "@humanlayer/riptide-api"
    participant DbStore as "@humanlayer/db"

    GitRepo->>AttrLib: "Extract commit logs & diffs"
    AttrLib->>ApiServer: "Submit attribution payload"
    ApiServer->>DbStore: "Store commit records in commits.ts / pull-requests.ts"
```
*Figure 2: Git Attribution Data Flow and Database Ingestion.*

Sources: `CLAUDE.md:27-35`

---

## 3. Pulumi Helpers and Infrastructure Utilities (`pulumi-helpers`)

Infrastructure deployment and cloud resource provisioning across AWS and supporting services rely on shared helper scripts and configuration modules. These utilities standardize stack definitions, environment variable injections, and IAM role management for services such as `riptide-migrator` and `updater-server`.

- **Stack Configuration**: Standardizes tagging, naming conventions, and environment tiering (staging vs. production).
- **Lambda Bundling**: Assists in packaging TypeScript microservices for AWS Lambda deployment.

Sources: `CLAUDE.md:11-18`, `CLAUDE.md:27-35`

---

## 4. Supporting Utility Packages (`logger`, `typescript-config`, `ui`)

Other foundational packages in the `packages/` directory provide baseline consistency across applications:
- **`packages/logger`**: Provides a pino-inspired logging utility with browser-safe console transports as well as Bun and Node.js transports [CLAUDE.md:30-30]().
- **`packages/typescript-config`**: Shared TypeScript compiler configurations enforcing strict typing across all workspaces [CLAUDE.md:33-33]().
- **`packages/sync`**: TanStack DB collection synchronization utilities and error handling for Electric SQL integration [CLAUDE.md:31-31]().

Sources: `CLAUDE.md:27-35`

---

# Page: Build, Test and CI

# Build, Test and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [Makefile](Makefile)

</details>



## Purpose and Scope

This page provides an overview of the build pipeline, test infrastructure, local development stack, and release automation for the HumanLayer (`riptide`) monorepo. The codebase relies on **Bun**, **Turborepo**, **Docker**, and **GitHub Actions** to enforce quality gates, run unit and integration suites, spin up a multi-service local stack, and package applications for distribution.

For detailed information, refer to the child pages:
- [Testing Strategy](#8.1) — Vitest configuration, per-app test directories, integration tests, and Docker-backed Electric test contexts.
- [Local Devstack](#8.2) — Running a full per-worktree local stack (`apps/devstack`) including PostgreSQL, Electric, API, daemon, and UI.
- [CI Workflows and Release](#8.3) — GitHub Actions workflows (`.github/workflows/ci.yml`), ARM container builds, and version distribution.
- [Custom Lint Rules and Code Quality Gates](#8.4) — `tools/oxlint` rules, `.oxlintrc` / `.oxfmtrc`, and quality command wrappers.

Sources: [.github/workflows/ci.yml:1-205](), [Makefile:1-30]()

---

## Build Pipeline and Monorepo Architecture

The monorepo uses **Bun** as the package manager and runtime, combined with **Turborepo** to orchestrate builds across workspaces (`apps/`, `packages/`, `contracts/`, `tools/`). The root `Makefile` provides top-level orchestration targets for environment setup, type checking, and test execution [Makefile:1-30]().

Diagram: Build Pipeline Orchestration
```mermaid
graph TB
    RootMake["Makefile"]
    BunInstall["bun_install<br/>[Makefile:1-4]"]
    TurboBuild["bun_turbo_run_build<br/>[.github/workflows/ci.yml:150-151]"]
    TypeCheck["bun_run_typecheck<br/>[.github/workflows/ci.yml:39-40]"]
    QualityCheck["bun_run_quality<br/>[.github/workflows/ci.yml:45-48]"]
    
    subgraph "Workspaces"
        Apps["apps/*<br/>(riptide-api, riptide-daemon, riptide-ui)"]
        Packages["packages/*<br/>(db, sync, ui, ai)"]
        Contracts["contracts/*<br/>(riptide-api-contract)"]
    end
    
    RootMake -->|"make setup"| BunInstall
    RootMake -->|"make check"| TypeCheck
    RootMake -->|"make check"| QualityCheck
    BunInstall --> TurboBuild
    TurboBuild --> Apps
    TurboBuild --> Packages
    TurboBuild --> Contracts
```
Sources: [Makefile:1-30](), [.github/workflows/ci.yml:35-50]()

---

## Testing Strategy

Testing across the monorepo is partitioned into unit tests, integration tests, and script validations. The primary test runner is Vitest, configured via shared configuration packages. Integration tests frequently spin up containerized dependencies such as PostgreSQL and Electric SQL.

For a deep dive into Vitest configuration, per-app test suites, integration test fixtures, and Docker-backed Electric test contexts, see [Testing Strategy](#8.1).

Sources: [.github/workflows/ci.yml:153-205]()

---

## Local Devstack (`apps/devstack`)

To develop locally without mocking external services, developers use `apps/devstack` to provision a complete per-worktree runtime stack. This includes isolated PostgreSQL databases, Electric SQL sync proxies, the `riptide-api` server, `riptide-daemon`, and the web UI (`riptide-ui`). Port allocation handles multi-worktree concurrency automatically.

For details on port allocation and devstack CLI commands, see [Local Devstack](#8.2).

Sources: [Makefile:23-26]()

---

## CI Workflows and Release Automation

Continuous Integration is governed by GitHub Actions workflows in [.github/workflows/ci.yml](). The pipeline runs type checking, Zod contract alignment checks, code quality checks, Rust compilation/tests for `riptide-native`, and Bun-based unit tests in parallel [.github/workflows/ci.yml:20-188](). Release automation handles container image builds and artifact publication.

For details on GitHub Actions configurations, ARM container builds, and release scripts, see [CI Workflows and Release](#8.3).

Diagram: CI Pipeline Jobs
```mermaid
graph LR
    GitHubPR["GitHub_PR_or_Push"] --> CIYml[".github/workflows/ci.yml"]
    
    subgraph "Parallel CI Jobs"
        TypeCheck["job:typecheck<br/>bun run typecheck"]
        Quality["job:quality<br/>combined check"]
        RustCheck["job:rust-check<br/>cargo test --lib"]
        Build["job:build<br/>bun turbo run build:linux"]
        TestUnit["job:test-unit<br/>bun run test:ci:unit"]
    end
    
    CIYml --> TypeCheck
    CIYml --> Quality
    CIYml --> RustCheck
    CIYml --> Build
    CIYml --> TestUnit
```
Sources: [.github/workflows/ci.yml:20-188]()

---

## Custom Lint Rules and Code Quality Gates

Code quality is strictly enforced using custom linter configurations and formatters. The repository leverages `tools/oxlint` anti-slop rulesets alongside `.oxlintrc` and `.oxfmtrc` configurations to maintain high codebase standards. Quality gates are executed via `bun run quality` and root `Makefile` targets.

For details on custom lint rules, helper scripts, and quality command wrappers, see [Custom Lint Rules and Code Quality Gates](#8.4).

Sources: [Makefile:27-30](), [.github/workflows/ci.yml:45-48]()

---

## Child Pages

- [Testing Strategy](#8.1)
- [Local Devstack](#8.2)
- [CI Workflows and Release](#8.3)
- [Custom Lint Rules and Code Quality Gates](#8.4)

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/effect-program-design/references/TESTING.md](.claude/skills/effect-program-design/references/TESTING.md)
- [.claude/skills/test-it-locally/SKILL.md](.claude/skills/test-it-locally/SKILL.md)
- [.claude/skills/test-it-locally/references/shared-test-user.md](.claude/skills/test-it-locally/references/shared-test-user.md)

</details>



## Purpose and Scope

This page details the testing architecture, harness conventions, integration workflows, and verification strategies used across the HumanLayer (RIPTIDE) monorepo. RIPTIDE combines Effect-TS backend services, Electric SQL sync layers, React/TanStack frontend applications, and daemon processes. The testing strategy enforces determinism, causal synchronization without artificial sleeps, virtualized time, and isolated local end-to-end verification through Docker-backed services and shared test identities.

Sources: [.claude/skills/effect-program-design/references/TESTING.md:1-17](), [.claude/skills/test-it-locally/SKILL.md:1-10]()

---

## 1. Test Configuration and Harness (`@effect/vitest`)

RIPTIDE standardizes its unit and integration testing harness around Vitest [-.claude/skills/effect-program-design/references/TESTING.md:8-]() combined with `@effect/vitest` [-.claude/skills/effect-program-design/references/TESTING.md:4-](). 

### Core Harness Conventions

* **`it.effect` over `runPromise`**: Tests are authored using `describe` and `it` imported from `@effect/vitest`, returning an `Effect` directly. Manual calls to `Effect.runPromise` or maintaining manual `ManagedRuntime` instances within test bodies are prohibited in new tests [-.claude/skills/effect-program-design/references/TESTING.md:8-10]().
* **Dependency Provision**: Dependencies are injected explicitly via `Effect.provide` utilizing composable layers [-.claude/skills/effect-program-design/references/TESTING.md:11-](). When testing identity-scoped layers, tests must evaluate overlapping runtime calls with distinct identity markers to verify cross-call layer memoization [-.claude/skills/effect-program-design/references/TESTING.md:12-13]().
* **Deterministic Test Services**: `it.effect` automatically installs deterministic test services, including the `TestClock`. The live clock (`it.live`) is restricted strictly to behaviors requiring real wall-clock scheduling and must not be used as an escape hatch for hanging tests [-.claude/skills/effect-program-design/references/TESTING.md:14-16]().
* **Mock Boundaries**: `Layer.mock` is restricted entirely to test files or dedicated test utilities and is never permitted in production source code [-.claude/skills/effect-program-design/references/TESTING.md:17-]().

Sources: [.claude/skills/effect-program-design/references/TESTING.md:1-34]()

---

## 2. Causal Synchronization Primitives

To eliminate flakiness caused by artificial sleeps, polling loops, or "eventually" assertions, RIPTIDE tests establish causal ordering using Effect synchronization primitives [-.claude/skills/effect-program-design/references/TESTING.md:36-39]():

* **`Deferred<A, E>`**: A one-shot handshake or result channel used to signal milestones (e.g., confirming a background worker has started) [-.claude/skills/effect-program-design/references/TESTING.md:41-42]().
* **`Queue<A>`**: An ordered, repeatable interaction log or scripted input channel where recording fakes `offer` requests and tests `take` expected actions [-.claude/skills/effect-program-design/references/TESTING.md:43-44]().
* **`Latch`**: A synchronization gate pausing fibers until an intermediate state is inspected and the test explicitly opens the latch [-.claude/skills/effect-program-design/references/TESTING.md:45-47]().
* **`Ref<A>`**: Atomic in-memory state tracking attempt counts or captured calls, read only after a `Deferred`, `Queue`, `Latch`, or joined fiber guarantees the write has completed [-.claude/skills/effect-program-design/references/TESTING.md:48-51]().

Sources: [.claude/skills/effect-program-design/references/TESTING.md:36-52]()

---

## 3. Virtual Time Management with `TestClock`

Tests involving sleeps, timeouts, schedules, retries, and cache expiry leverage `TestClock` from `effect/testing` [-.claude/skills/effect-program-design/references/TESTING.md:53-56](). 

### Execution Order Rule
1. **Fork First**: Fork the target fiber before adjusting the clock to ensure timers are correctly registered.
2. **Prove Readiness**: Await a handshake (`Deferred` or `Latch`) proving the fiber reached its timed wait state.
3. **Adjust Clock**: Advance the `TestClock` only by the duration required for the specific assertion [-.claude/skills/effect-program-design/references/TESTING.md:56-88]().

Title: Effect Test Harness and Virtual Time Architecture
```mermaid
graph TD
    TestBody["it.effect test body"] --> Fork["Effect.forkChild"]
    Fork --> Register["Fiber registers timer"]
    Register --> Handshake["Deferred.await (readiness)"]
    Handshake --> Adjust["TestClock.adjust('1 second')"]
    Adjust --> AwaitFiber["Fiber.await / Assert Ref"]
    
    subgraph EffectTestingServices
        TestClock["TestClock"]
        Deferred["Deferred<void>"]
        Ref["Ref<number>"]
    end
```
Sources: [.claude/skills/effect-program-design/references/TESTING.md:53-88]()

---

## 4. Docker-Backed Electric Test Contexts and Integration

Integration tests spanning database persistence, Drizzle schema boundaries, and Electric SQL shape synchronization utilize Docker-backed container contexts. 

* **Database Persistence**: Integration suites run against real PostgreSQL instances provisioned via test containers or local devstack configurations. Tests execute assertions directly against both domain service outputs and raw database rows [-.claude/skills/effect-program-design/references/TESTING.md:24-33]().
* **Electric Sync Verification**: Tests verifying TanStack DB collections and Electric SQL sync proxies simulate network boundaries and shape authorizations by running the Electric sync proxy alongside PostgreSQL test instances.

Sources: [.claude/skills/effect-program-design/references/TESTING.md:30-32](), [.claude/skills/effect-program-design/references/TESTING.md:100-120]()

---

## 5. Test Fixtures, Shared Test Users, and Local Devstack Verification

Local end-to-end verification and UI checks combine the local devstack orchestration CLI with headless browser automation (`agent-browser`) and shared sandbox credentials [-.claude/skills/test-it-locally/SKILL.md:1-45]().

### Local Devstack Workflow
Developers and coding agents test storage, routes, and UI flows against a running local stack managed by `devstack` [-.claude/skills/test-it-locally/SKILL.md:15-18]():

```bash
bun --bun run devstack status
bun --bun run devstack sync --compose --seed
```
[.claude/skills/test-it-locally/SKILL.md:15-16]()

### Shared WorkOS Sandbox Test User
To bypass manual OAuth flows during local UI verification, RIPTIDE utilizes a dedicated WorkOS sandbox test user configured in the root `.env` [-.claude/skills/test-it-locally/references/shared-test-user.md:1-21]():

* **Environment Variables**: `DEVSTACK_LOCAL_USER_EMAIL` and `DEVSTACK_LOCAL_USER_PASSWORD` supply the credentials [-.claude/skills/test-it-locally/references/shared-test-user.md:18-20]().
* **Session Isolation**: `agent-browser` sessions and profiles are keyed uniquely by the devstack ID (`riptide-$DEVSTACK_ID`) to allow parallel multi-worktree test execution without cache or cookie collisions [-.claude/skills/test-it-locally/SKILL.md:35-46]().

Title: Local Integration and UI Verification Architecture
```mermaid
graph TD
    DevstackCLI["devstack status / sync"] --> StatusJSON["DEVSTACK_ID & API Routes"]
    StatusJSON --> BrowserEnv["agent-browser session & profile isolation"]
    BrowserEnv --> Auth["WorkOS Sandbox Authentication"]
    Auth --> SharedUser["DEVSTACK_LOCAL_USER_EMAIL / PASSWORD"]
    SharedUser --> UI["riptide-ui End-to-End Verification"]
    UI --> DB["PostgreSQL Database & Electric Sync"]
```
Sources: [.claude/skills/test-it-locally/SKILL.md:1-59](), [.claude/skills/test-it-locally/references/shared-test-user.md:1-40]()

---

# Page: Local Devstack

# Local Devstack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/test-it-locally/SKILL.md](.claude/skills/test-it-locally/SKILL.md)
- [.claude/skills/test-it-locally/references/devstack.md](.claude/skills/test-it-locally/references/devstack.md)

</details>



## Purpose and Scope

This document details the local development stack (`apps/devstack`) for the HumanLayer (RIPTIDE) monorepo [.claude/skills/test-it-locally/references/devstack.md:1-4](). It describes how the system provides each Git worktree with an isolated stack containing dedicated containers (Postgres and Electric), dynamically allocated ports, generated routing configurations via a shared Caddy proxy, and CLI commands to manage the full lifecycle [.claude/skills/test-it-locally/references/devstack.md:1-4]().

---

## Devstack Architecture and Worktree Isolation

The local devstack architecture ensures that multiple Git worktrees can run in parallel on a single development machine without port conflicts or database collision [.claude/skills/test-it-locally/references/devstack.md:39-41](). Each worktree maintains a local `.devstack.json` configuration file that defines its unique container project identifier, isolated database instance, and service ports [.claude/skills/test-it-locally/references/devstack.md:13-27]().

```mermaid
graph TB
    subgraph "HostNetworkScope"
        Caddy["devstack-caddy<br/>Container"]
    end

    subgraph "WorktreeA"
        JSON_A[".devstack.json"]
        Compose_A["docker-compose<br/>Project A"]
        PG_A["postgres<br/>Container A"]
        Electric_A["electric<br/>Container A"]
        
        JSON_A --> Compose_A
        Compose_A --> PG_A
        Compose_A --> Electric_A
    end

    subgraph "WorktreeB"
        JSON_B[".devstack.json"]
        Compose_B["docker-compose<br/>Project B"]
        PG_B["postgres<br/>Container B"]
        Electric_B["electric<br/>Container B"]
        
        JSON_B --> Compose_B
        Compose_B --> PG_B
        Compose_B --> Electric_B
    end

    Caddy -.->|"Reverse Proxies"| WorktreeA
    Caddy -.->|"Reverse Proxies"| WorktreeB
```

**Sources:** [.claude/skills/test-it-locally/references/devstack.md:39-44]()

---

## Devstack CLI Commands and Lifecycle

The devstack CLI manages initialization, synchronization, status inspection, and teardown of worktree environments [.claude/skills/test-it-locally/references/devstack.md:5-11](). 

### Core Commands

| Command | Description | Sources |
|---------|-------------|---------|
| `bun --bun run devstack help` | Display usage instructions and available options. | [.claude/skills/test-it-locally/references/devstack.md:6-6]() |
| `bun --bun run devstack status` | Inspect the current worktree's stack status and health. | [.claude/skills/test-it-locally/references/devstack.md:7-7]() |
| `bun --bun run devstack status --json` | Output machine-readable stack configuration and endpoints. | [.claude/skills/test-it-locally/references/devstack.md:8-8]() |
| `bun --bun run devstack sync --compose --seed` | Synchronize compose files, regenerate proxy routing, and seed the database. | [.claude/skills/test-it-locally/references/devstack.md:9-9]() |
| `bun --bun run devstack down --dry-run` | Preview or execute container teardown for the current worktree stack. | [.claude/skills/test-it-locally/references/devstack.md:10-10]() |

### Lifecycle Flow

```mermaid
graph LR
    Sync["devstack sync --compose --seed"] --> Containers["Start Docker Compose<br/>Postgres & Electric"]
    Containers --> Generate["Regenerate Caddyfile<br/>Caddyfile.generated"]
    Generate --> Status["devstack status<br/>API Healthcheck"]
    Status --> Ready["Stack Ready<br/>bun --bun run riptide"]
```

**Sources:** [.claude/skills/test-it-locally/references/devstack.md:9-37]()

---

## Port Allocation, Containers, and Caddy Routing

While individual worktrees run isolated Docker Compose stacks with independent container names and database ports, all traffic is routed through a single, host-networked `devstack-caddy` container [.claude/skills/test-it-locally/references/devstack.md:39-42]().

### Caddy Configuration and Discovery

The shared Caddy instance reads routing definitions from `~/.humanlayer/dev/Caddyfile.generated` [.claude/skills/test-it-locally/references/devstack.md:41-43](). Whenever `devstack sync` is executed, it updates this file to include routes for all currently registered worktree stacks without disrupting active services [.claude/skills/test-it-locally/references/devstack.md:41-44]().

To verify active routes directly from the proxy container, query the Caddy admin API [.claude/skills/test-it-locally/references/devstack.md:53-56]():

```bash
docker exec devstack-caddy wget -qO- http://localhost:2019/config/
```

If expected hostnames are absent from this configuration, re-run synchronization [.claude/skills/test-it-locally/references/devstack.md:58-59]():

```bash
bun --bun run devstack sync
```

**Sources:** [.claude/skills/test-it-locally/references/devstack.md:39-59]()

---

## Database, Electric Sync, and Seeding

Each devstack environment provisions a dedicated Postgres instance coupled with Electric SQL for real-time data synchronization across the API, daemon, and UI [.claude/skills/test-it-locally/references/devstack.md:1-3](). 

### Querying the Stack Database

To inspect or query the relational database for a specific worktree stack via Docker Compose, execute [.,claude/skills/test-it-locally/references/devstack.md:76-80]():

```bash
docker compose exec postgres psql -U postgres electric -c 'SELECT now();'
```

**Sources:** [.claude/skills/test-it-locally/references/devstack.md:76-80]()

---

# Page: CI Workflows and Release

# CI Workflows and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/bump-version/SKILL.md](.claude/skills/bump-version/SKILL.md)
- [.github/workflows/arm-container-electric-proxy.yml](.github/workflows/arm-container-electric-proxy.yml)
- [.github/workflows/arm-container-riptide-api.yml](.github/workflows/arm-container-riptide-api.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/notify-release.yml](.github/workflows/notify-release.yml)

</details>



## Purpose and Scope

This page documents the Continuous Integration (CI) workflows, ARM container build pipelines, release notification architecture, and version bumping strategies used in the HumanLayer (RIPTIDE) monorepo. The automation is driven by GitHub Actions (`.github/workflows/`), helper scripts (`ci-scripts/`), and release-management skills (`.claude/skills/bump-version/SKILL.md`).

For related development topics, see [8.1 Testing Strategy]() and [8.2 Local Devstack]().

---

## 1. CI Workflows (`.github/workflows/ci.yml`)

The primary continuous integration workflow is defined in [.github/workflows/ci.yml]() and runs on every push to `main`, manual `workflow_dispatch`, and pull request lifecycle event (opened, synchronize, reopened, ready_for_review) [.github/workflows/ci.yml:1-11]().

To optimize feedback latency, the workflow omits Bun dependency caching (measured at 4–6s uncached vs 13–15s with caching) while retaining independent Cargo and Docker caches [.github/workflows/ci.yml:12-14]().

### Workflow Jobs Architecture

```mermaid
graph TB
    subgraph "Triggers"
        Push["Push to main"]
        PR["Pull Request Event"]
        Manual["workflow_dispatch"]
    end

    subgraph "GitHub Actions Workflow (.github/workflows/ci.yml)"
        TypecheckJob["Job: typecheck<br/>(ubuntu-latest)"]
        QualityJob["Job: quality<br/>(ubuntu-latest)"]
        RustInputsJob["Job: rust-inputs<br/>(ubuntu-latest)"]
        RustCheckJob["Job: rust-check<br/>(macos-latest)"]
        BuildJob["Job: build<br/>(ubuntu-latest)"]
        TestUnitJob["Job: test-unit<br/>(ubuntu-latest)"]
    end

    Push --> TypecheckJob
    Push --> RustInputsJob
    Push --> BuildJob
    Push --> TestUnitJob
    PR --> TypecheckJob
    PR --> RustInputsJob
    PR --> BuildJob
    PR --> TestUnitJob

    TypecheckJob -->|"success()"| QualityJob
    RustInputsJob --> RustCheckJob
    TypecheckJob -->|"bun run typecheck<br/>bun run check:zod<br/>bun run quality"| TypecheckJob
    BuildJob -->|"bun turbo run build:linux"| BuildJob
    TestUnitJob -->|"bun run test:ci:unit"| TestUnitJob

    style TypecheckJob fill:#f9f9f9
    style QualityJob fill:#f9f9f9
    style RustCheckJob fill:#f9f9f9
    style BuildJob fill:#f9f9f9
    style TestUnitJob fill:#f9f9f9
```

### Job Breakdown

1. **`typecheck`**: Runs on `ubuntu-latest`. Sets up Bun (`1.4.2`) and Node.js (`24`), runs `bun install --frozen-lockfile`, `bun run typecheck`, `bun run check:zod`, and `bun run quality` [.github/workflows/ci.yml:21-48]().
2. **`quality`**: Retains the required check name for branch protections. Depends on `typecheck` and confirms success [.github/workflows/ci.yml:51-60]().
3. **`rust-inputs`**: On pull requests, executes `ci-scripts/rust-check-inputs.mjs` to detect whether Rust changes occurred, avoiding unnecessary macOS builds when only frontend or TypeScript code changes [.github/workflows/ci.yml:61-75]().
4. **`rust-check`**: Runs on `macos-latest` using stable Rust and `Swatinem/rust-cache@v2`. It creates placeholder Tauri resources, runs `cargo check`, and executes unit/integration tests via `cargo test --lib` inside `apps/riptide-native` [.github/workflows/ci.yml:77-114]().
5. **`build`**: Runs in parallel with typechecking, executing `bun turbo run build:linux` across all monorepo packages [.github/workflows/ci.yml:120-152]().
6. **`test-unit`**: Executes script tests and the CI unit test suite (`bun run test:ci:unit`) with pre-configured Electric and PostgreSQL environment variables [.github/workflows/ci.yml:153-188](). Test coverage and results are uploaded as artifacts via `actions/upload-artifact@v4` [.github/workflows/ci.yml:189-205]().

Sources: [.github/workflows/ci.yml:1-205]()

---

## 2. ARM Container Builds

To support multi-architecture container deployments without running untrusted fork code on paid hardware, GitHub-hosted ARM runners (`ubuntu-24.04-arm`) execute container build cache-only passes [.github/workflows/arm-container-electric-proxy.yml:25-33](), [.github/workflows/arm-container-riptide-api.yml:29-37]().

### Container Build Workflows

| Workflow File | Target Component | Path Triggers | Action |
|---|---|---|---|
| [.github/workflows/arm-container-electric-proxy.yml]() | `apps/riptide-electric-proxy` | `apps/riptide-electric-proxy/**`, `packages/db/**`, `packages/logger/**`, `packages/schemas/**`, root config files | `docker buildx build --platform linux/arm64 --output type=cacheonly` |
| [.github/workflows/arm-container-riptide-api.yml]() | `apps/riptide-api` | `apps/riptide-api/**`, `contracts/riptide-api-contract/**`, `packages/ai/**`, `packages/billing/**`, `packages/db/**`, `vendor/effect-orpc/**`, root config files | `docker buildx build --platform linux/arm64 --output type=cacheonly` |

Sources: [.github/workflows/arm-container-electric-proxy.yml:1-33](), [.github/workflows/arm-container-riptide-api.yml:1-37]()

---

## 3. Release Automation and Notifications (`notify-release.yml`)

Once CI successfully completes on a push to `main` within the official repository, HumanLayer's release automation is triggered via GitHub Actions workflow dispatch [.github/workflows/notify-release.yml:1-11]().

```mermaid
graph LR
    PushMain["Push to main (official repo)"] --> CI["Check, Build, Test Workflow (.github/workflows/ci.yml)"]
    CI -->|"Conclusion: success"| Notify["Notify Release Repo Workflow (.github/workflows/notify-release.yml)"]
    Notify -->|"gh workflow run main.yml"| ReleaseRepo["Private Release Repo<br/>(main.yml)"]
    
    style Notify fill:#f9f9f9
    style ReleaseRepo fill:#f9f9f9
```

### Notification Mechanics

The `.github/workflows/notify-release.yml` workflow checks out no code and verifies that the triggering event was a push on the primary repository (preventing fork execution) [.github/workflows/notify-release.yml:1-23](). Using the `RELEASE_DISPATCH_PAT` secret, it dispatches the release repository's `main.yml` workflow with the commit SHA and public repository coordinates [.github/workflows/notify-release.yml:24-35]().

Sources: [.github/workflows/notify-release.yml:1-35]()

---

## 4. Version Bumping and Distribution (`bump-version`)

Releases rely on base versions defined across specific package files [.claude/skills/bump-version/SKILL.md:1-21]().

### Version Derivation Model

Versions are derived dynamically using `ci-scripts/derive-version.ts`: every release channel calculates `base + commits since base changed` [.claude/skills/bump-version/SKILL.md:7()]. At the merge commit of a bump PR, the derived version equals the target base.

### Package Version Manifest

| Package | Files Updated During Minor/Major Bumps |
|---|---|
| `riptide-native` | `apps/riptide-native/tauri.conf.json` (`"version"`), `apps/riptide-native/package.json` (`"version"`), `apps/riptide-native/Cargo.toml` (`version =`) [.claude/skills/bump-version/SKILL.md:17()] |
| `cli` | `apps/cli/package.json` (`"version"`) [.claude/skills/bump-version/SKILL.md:18()] |
| `linear-cli` | `apps/linear-cli/package.json` (`"version"`) [.claude/skills/bump-version/SKILL.md:19()] |
| `rpi-plugin` | `apps/riptide-rpi-claude-plugin/.claude-plugin/plugin.json` (`"version"`), `marketplace.json` (top-level `"version"` and `plugins[0].version`) [.claude/skills/bump-version/SKILL.md:20()] |

### Post-Merge Distribution Workflow

Maintainers pin dispatches in the private release repository to the merge commit of the bump PR to ship identical versions across beta and production channels [.claude/skills/bump-version/SKILL.md:37-45]():

```bash
SHA=$(gh pr view <PR> --json mergeCommit -q .mergeCommit.oid)
gh workflow run release-riptide-beta.yml --repo <release repo> -f public_ref=$SHA
gh workflow run release-riptide-prod.yml --repo <release repo> -f public_ref=$SHA
```

npm CLIs publish automatically following merges to `main` [.claude/skills/bump-version/SKILL.md:49()].

Sources: [.claude/skills/bump-version/SKILL.md:1-52]()

---

## Sources

- [.github/workflows/ci.yml]()
- [.github/workflows/arm-container-electric-proxy.yml]()
- [.github/workflows/arm-container-riptide-api.yml]()
- [.github/workflows/notify-release.yml]()
- [.claude/skills/bump-version/SKILL.md]()

---

# Page: Custom Lint Rules and Code Quality Gates

# Custom Lint Rules and Code Quality Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/asd-ste100/SKILL.md](.claude/skills/asd-ste100/SKILL.md)
- [.claude/skills/improve-writing/SKILL.md](.claude/skills/improve-writing/SKILL.md)
- [.oxfmtrc.jsonc](.oxfmtrc.jsonc)
- [.oxlintrc.jsonc](.oxlintrc.jsonc)

</details>



## Purpose and Scope

This page documents the code quality infrastructure of the `humanlayer` monorepo, focusing on custom lint rules, formatting configurations, and automated enforcement mechanisms. The codebase relies on `oxlint` and `oxfmt` for static analysis and code formatting, supplementing standard TypeScript checking with domain-specific AST checks implemented as JavaScript plugins. These tooling layers prevent common anti-patterns ("slop"), enforce Effect-TS architectural best practices, and maintain strict formatting consistency across all packages, apps, and contracts.

---

## Configuration Files (`.oxlintrc.jsonc` and `.oxfmtrc.jsonc`)

Static analysis in the monorepo is driven by root configuration files that specify rules, plugins, type-awareness, and ignore patterns. 

The formatter configuration is defined in [.oxfmtrc.jsonc:1-22](), establishing formatting rules carried over from previous tooling: a line width of 120 characters, tab indentation, single quotes, omission of semicolons, and automated import sorting (`sortImports: true`) [.oxfmtrc.jsonc:5-11](). It also excludes generated files and story files via `ignorePatterns` [.oxfmtrc.jsonc:15-21]().

The linter configuration is defined in [.oxlintrc.jsonc:1-146](). It enables type-aware linting (`typeAware: true`) [.oxlintrc.jsonc:4-6]() and registers native plugins including `typescript`, `react`, `oxc`, `vitest`, and `effecttsgo` [.oxlintrc.jsonc:12](). Crucially, it loads two custom JavaScript plugins from the workspace: `anti-slop` and `automation` [.oxlintrc.jsonc:13-16]().

```mermaid
graph TD
    sub5[""Codebase Files (*.ts, *.tsx)""] --> sub1["".oxlintrc.jsonc Type-Aware Engine""]
    sub5 --> sub2["".oxfmtrc.jsonc Formatter Engine""]
    sub1 --> sub3[""tools/oxlint/anti-slop/index.ts JS Plugin""]
    sub1 --> sub4[""tools/oxlint/automation/index.ts JS Plugin""]
    sub1 --> sub6[""@effect/tsgo Rules Engine""]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Quality Gate Execution Flow from configuration definitions to custom JavaScript plugin checks.*

Sources: [.oxfmtrc.jsonc:1-22](), [.oxlintrc.jsonc:1-40]()

---

## Custom Rule Sets: Anti-Slop and Automation

The repository defines specialized JavaScript plugins within the `tools/oxlint/` directory to catch structural anti-patterns and enforce Effect architecture conventions that standard ESLint or TypeScript rules miss.

### Anti-Slop Rules

The `anti-slop` rule set prevents structural complexity, excessive type widening, and fragile assertions [.oxlintrc.jsonc:76-83]():
* `anti-slop/max-ternary-depth`: Restricts nested ternary expressions to a maximum depth of 2 [.oxlintrc.jsonc:76]().
* `anti-slop/no-chained-type-assertions`: Prohibits chaining multiple type assertions (`as unknown as ...`) [.oxlintrc.jsonc:77]().
* `anti-slop/no-conditional-spread`: Prevents conditional object spreading that can obscure type shapes [.oxlintrc.jsonc:78]().
* `anti-slop/no-known-value-widening`: Disallows operations that unnecessarily widen known literal types [.oxlintrc.jsonc:79]().
* `anti-slop/no-object-parameters`: Enforces clean function signatures by discouraging excessive anonymous object parameters [.oxlintrc.jsonc:80]().
* `anti-slop/no-reprovide-ambient-service`: Stops redundant layer provision patterns [.oxlintrc.jsonc:81]().
* `anti-slop/no-unknown-type-aliases`: Prevents ambiguous type aliases [.oxlintrc.jsonc:82]().
* `anti-slop/no-widen-then-assert`: Catches sequences of widening followed immediately by manual narrowing assertions [.oxlintrc.jsonc:83]().

### Automation Rules

The `automation` rule set enforces strict usage invariants for Effect-TS dependency injection and error management [.oxlintrc.jsonc:35-40]():
* `automation/no-cascading-layer-provide`: Prevents anti-pattern layer composition cascading [.oxlintrc.jsonc:35]().
* `automation/no-manual-effect-error-tag`: Disallows manual construction of error tags outside authorized schema helpers [.oxlintrc.jsonc:36]().
* `automation/no-manual-tag-comparison`: Enforces standardized tag matching utilities [.oxlintrc.jsonc:37]().
* `automation/no-manual-tagged-construction`: Requires factory functions for tagged structs [.oxlintrc.jsonc:38]().
* `automation/no-nested-layer-provide`: Prohibits nested `.provide()` calls within effect builders [.oxlintrc.jsonc:39]().
* `automation/prefer-use-mount-effect`: Enforces proper React lifecycle hook selections in UI packages [.oxlintrc.jsonc:40]().

```mermaid
graph TD
    sub1[""oxlint""] --> sub2[""tools/oxlint/anti-slop/index.ts""]
    sub1 --> sub3[""tools/oxlint/automation/index.ts""]
    
    sub2 --> sub4[""anti-slop/max-ternary-depth""]
    sub2 --> sub5[""anti-slop/no-chained-type-assertions""]
    sub2 --> sub6[""anti-slop/no-object-parameters""]
    
    sub3 --> sub7[""automation/no-cascading-layer-provide""]
    sub3 --> sub8[""automation/no-manual-effect-error-tag""]
    sub3 --> sub9[""automation/prefer-use-mount-effect""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Custom Rule Enforcement Pipeline mapping lint entrypoints to specific rule implementations.*

Sources: [.oxlintrc.jsonc:13-16](), [.oxlintrc.jsonc:35-40](), [.oxlintrc.jsonc:76-83]()

---

## Effect-TS and TypeScript Strictness

In addition to custom plugins, `.oxlintrc.jsonc` enforces comprehensive correctness checks via `@effect/tsgo` and strict TypeScript configurations.

### Effect Correctness Rules

The configuration enforces strict Effect patterns, preventing common runtime traps such as unhandled effects, floating promises, and improper context management [.oxlintrc.jsonc:84-141](). Notable rules include:
* `effecttsgo/floating-effect`: Ensures all `Effect` workflows are executed or returned correctly [.oxlintrc.jsonc:89]().
* `effecttsgo/missing-effect-context`: Catches missing requirements in service layers [.oxlintrc.jsonc:92]().
* `effecttsgo/missing-effect-error`: Mandates explicit error type tracking [.oxlintrc.jsonc:93]().
* `effecttsgo/global-date-in-effect`, `effecttsgo/global-console-in-effect`, `effecttsgo/process-env-in-effect`: Prohibits global side effects in favor of Effect-native platform services [.oxlintrc.jsonc:138-141]().

### TypeScript Rules

Strict type enforcement is maintained repo-wide:
* `typescript/no-explicit-any`: Enforced as an error globally to prevent type erasure at system boundaries [.oxlintrc.jsonc:47]().
* `typescript/no-floating-promises`: Requires all promises to be handled or explicitly awaited, with designated exceptions for TanStack Router's `navigate` calls [.oxlintrc.jsonc:49-55]().
* `typescript/no-misused-promises`: Governs promise usage within callback arguments and JSX attributes [.oxlintrc.jsonc:58-68]().

Sources: [.oxlintrc.jsonc:47-75](), [.oxlintrc.jsonc:84-141]()

---

# Page: Agent Development Environment

# Agent Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/settings.json](.claude/settings.json)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)

</details>



## Purpose and Scope

This page provides a high-level overview of the in-repo tooling and development environment designed to support coding agents (such as Claude Code) working directly within the HumanLayer monorepo. It bridges the natural language space used by agents with the code entity space of the monorepo by outlining configuration settings, hooks, workflow skills, browser automation tools, and design guidelines.

For detailed information, refer to the child pages:
- [Claude Configuration and Hooks](#9.1) — Configuration files, environment flags, permissions, and guardrails.
- [Skills Library](#9.2) — Catalogs of architecture, design, and workflow skills.
- [Browser Automation Skill (agent-browser)](#9.3) — CDP-based browser automation, snapshots, and session management.
- [Design and Mockup Skills](#9.4) — HTML mockups, demo video guidelines, and context-shard documentation practices.

---

## Overview of Agent Tooling Architecture

The agent development environment connects agent execution runtimes with repository settings, scripts, and validation workflows.

```mermaid
graph TB
    subgraph "Agent Environment Space"
        settings[".claude/settings.json\nMAX_THINKING_TOKENS"]
        skills[".claude/skills/\nWorkflows & Architecture"]
        browser["agent-browser CLI\nCDP Automation"]
        mockups["Design & Mockup Tools\nHTML & Context Shards"]
    end
    
    subgraph "Code Entity Space"
        spec_script["scripts/spec_metadata.sh"]
        quality_gate["bun run quality / check"]
        agent_runtime["Claude Code / RIPTIDE Daemon"]
    end
    
    settings --> spec_script
    settings --> agent_runtime
    skills --> agent_runtime
    browser --> agent_runtime
    mockups --> agent_runtime
```

**Sources:** [.claude/settings.json:1-13](), [AGENTS.md:1-35]()

---

## 9.1 Claude Configuration and Hooks

Claude Code operates within the repository under parameters defined in `.claude/settings.json`. This configuration establishes environment variables such as `MAX_THINKING_TOKENS` (set to `32000`) and `CLAUDE_BASH_MAINTAIN_PROJECT_WORKING_DIR` (`1`), along with auto-approved permission rules for scripts like `scripts/spec_metadata.sh` [.claude/settings.json:1-13](). Repository conventions for agents are further detailed in `AGENTS.md` and `CLAUDE.md` [AGENTS.md:1-102]().

For details, see [Claude Configuration and Hooks](#9.1).

**Sources:** [.claude/settings.json:1-13](), [AGENTS.md:1-102]()

---

## 9.2 Skills Library

The repository includes a dedicated collection of skills in `.claude/skills` that empower coding agents to execute specialized tasks. These cover design and architecture domains (such as codebase design and architectural improvements) as well as operational workflows (such as conflict resolution, version bumping, and local integration testing).

For details, see [Skills Library](#9.2).

**Sources:** [AGENTS.md:20-22]()

---

## 9.3 Browser Automation Skill (agent-browser)

For frontend verification and interactive debugging across web applications like `riptide-ui` and `riptide-cloud`, agents utilize the `agent-browser` skill. This tool provides Chrome DevTools Protocol (CDP)-based browser automation, snapshot references, session profiling, authentication handlers, and video recording capabilities.

For details, see [Browser Automation Skill (agent-browser)](#9.3).

**Sources:** [AGENTS.md:15-21]()

---

## 9.4 Design and Mockup Skills

Product exploration and rapid UI prototyping are supported by design and mockup skills. These include tooling for HTML mockups, demo video production guidelines (including retro-style references), and context-shard documentation structures used during feature ideation.

For details, see [Design and Mockup Skills](#9.4).

**Sources:** [AGENTS.md:20-21]()

---

**Sources:** [.claude/settings.json:1-13](), [AGENTS.md:1-102]()

---

# Page: Claude Configuration and Hooks

# Claude Configuration and Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/block-test-output-filtering.sh](.claude/hooks/block-test-output-filtering.sh)
- [.claude/hooks/stop-checks.sh](.claude/hooks/stop-checks.sh)
- [.claude/settings.json](.claude/settings.json)
- [AGENTS.md](AGENTS.md)
- [HUMANS.md](HUMANS.md)

</details>



## Purpose and Scope
This document details the configuration, pre-flight quality hooks, guardrail scripts, and architectural conventions that govern how coding agents (such as Claude Code) operate within the HumanLayer (`RIPTIDE`) monorepo. These mechanisms ensure that automated coding sessions maintain strict type safety, adhere to repository lint/format standards, avoid context window bloat from noisy test output, and respect the monorepo structure defined across `apps/`, `contracts/`, and `packages/`.

---

## 1. Claude Settings and Environment Configuration (`.claude/settings.json`)

The base operational parameters for Claude Code within the repository are specified in [.claude/settings.json](). This configuration controls execution environments, token allocations for advanced reasoning, and pre-authorized shell commands.

### Environment Parameters
* `MAX_THINKING_TOKENS`: Configured to `32000` to allow deep architectural reasoning and multi-step plan formulation [.claude/settings.json:3]().
* `CLAUDE_BASH_MAINTAIN_PROJECT_WORKING_DIR`: Set to `"1"` to ensure shell command executions persist the correct project root directory context [.claude/settings.json:4]().

### Pre-Approved Permissions
To streamline agent workflows without triggering interactive permission prompts for deterministic specification tasks, the settings whitelist specific variants of the metadata generation script [.claude/settings.json:6-12]():
* `Bash(./scripts/spec_metadata.sh)` [.claude/settings.json:8]()
* `Bash(scripts/spec_metadata.sh)` [.claude/settings.json:9]()
* `Bash(bash scripts/spec_metadata.sh)` [.claude/settings.json:10]()

Sources: [.claude/settings.json:1-13]()

---

## 2. Quality Gate Hook (`.claude/hooks/stop-checks.sh`)

The quality gate hook located at [.claude/hooks/stop-checks.sh]() executes automatically during stop and completion sequences to verify that code modifications do not break builds, type checking, or linting standards.

### Execution Flow and Logic
1. **Directory Context**: Changes working directory to `$CLAUDE_PROJECT_DIR` [.claude/hooks/stop-checks.sh:2]().
2. **Merge Conflict Guard**: Inspects for the presence of `.git/MERGE_HEAD` [.claude/hooks/stop-checks.sh:5](). If an active merge conflict is detected, typechecks and quality checks are bypassed, and a notification is sent to stderr, prompting the agent to resolve merge conflicts with the user first [.claude/hooks/stop-checks.sh:5-8]().
3. **Prebuild Verification**: Executes `bun --bun run prebuild` [.claude/hooks/stop-checks.sh:10](). If the exit code is non-zero, errors are printed to stderr and the hook halts with status `2` [.claude/hooks/stop-checks.sh:11-15]().
4. **Quality and Typecheck Pipeline**: Runs `bun --bun run hook:quality` combined with `bun --bun turbo run typecheck` [.claude/hooks/stop-checks.sh:17](). Any failure blocks completion [.claude/hooks/stop-checks.sh:18-23]().

```mermaid
graph TD
    A["AgentStopRequest"] --> B["stop-checks.sh"]
    B --> C{".git/MERGE_HEAD exists?"}
    C -- Yes --> D["Bypass checks & Warn user"]
    C -- No --> E["bun --bun run prebuild"]
    E --> F{"Prebuild OK?"}
    F -- No --> G["Exit 2: prebuild failed"]
    F -- Yes --> H["bun --bun run hook:quality && turbo run typecheck"]
    H --> I{"Checks passed?"}
    I -- No --> J["Exit 2: Quality/Typecheck error"]
    I -- Yes --> K["Exit 0: Success"]

    sub5["Code Entity Space"]
    style sub5 fill:none,stroke:none
    class B,E,H code
```
Sources: [.claude/hooks/stop-checks.sh:1-25]()

---

## 3. Output Filtering Guardrail (`.claude/hooks/block-test-output-filtering.sh`)

To prevent agents from polluting context windows or missing critical diagnostic data by piping test or typecheck outputs into filtering commands, the repository enforces [.claude/hooks/block-test-output-filtering.sh]().

### Implementation Details
The script reads JSON payloads from stdin, parses `tool_input.command` using a node snippet [.claude/hooks/block-test-output-filtering.sh:3-18](), and evaluates two primary heuristics:

1. **Check Command Detection (`is_check_command`)**: Identifies test suites, typechecks, and quality scans invoked via `bun`, `npm`, `yarn`, `pnpm`, `turbo`, `oxlint`, or `oxfmt` [.claude/hooks/block-test-output-filtering.sh:24-28]().
2. **Disallowed Pipe Filter Detection (`uses_disallowed_pipe_filter`)**: Detects pipe operations (`|`) directed to line-slicing or search utilities such as `head`, `tail`, `grep`, `egrep`, `fgrep`, `rg`, `sed`, `awk`, `less`, or `more` [.claude/hooks/block-test-output-filtering.sh:30-33]().

When both conditions are met, the hook blocks execution (exit code `2`) and instructs the agent to rely on the Bash tool's automatic disk spooling of large outputs or to inspect the `<persisted_output>` file directly [.claude/hooks/block-test-output-filtering.sh:34-43]().

```mermaid
graph TD
    A["BashToolCall"] --> B["block-test-output-filtering.sh"]
    B --> C["Extract tool_input.command via Node"]
    C --> D{"is_check_command?"}
    D -- No --> E["Exit 0: Allow execution"]
    D -- Yes --> F{"uses_disallowed_pipe_filter?"}
    F -- No --> E
    F -- Yes --> G["Print warning & Exit 2"]

    sub6["Code Entity Space"]
    style sub6 fill:none,stroke:none
    class B,C,D,F code
```
Sources: [.claude/hooks/block-test-output-filtering.sh:1-45]()

---

## 4. Repository Conventions and Agent Guidelines (`AGENTS.md`, `HUMANS.md`)

Repository behavioral standards are documented in root-level Markdown files that instruct both automated agents and human maintainers on tooling and layout expectations.

### `AGENTS.md` Overview
`AGENTS.md` outlines the Turborepo/Bun monorepo architecture and provides strict rules for code validation:
* **Directory Layout**: Details top-level workspace organizations including `apps/` (`cli`, `riptide-api`, `riptide-cloud`, `riptide-daemon`, `riptide-electric-proxy`, `riptide-migrator`, `riptide-native`, `riptide-ui`), `contracts/` (`riptide-api-contract`, `riptide-electron-rpc`), and `packages/` (`ai`, `db`, `logger`, `sync`, `test-fixtures`, `typescript-config`, `ui`) [AGENTS.md:5-35]().
* **Context-Efficient Quality Checks**: Instructs agents to use `bun run quality` or `bun run check`, which execute `oxlint` with `--quiet` (errors only) inside a silent wrapper to prevent context flooding [AGENTS.md:47-71]().
* **Database Migrations**: Mandates `drizzle-kit` for schema generation (`bun run db:migrations:generate`) rather than writing raw SQL manually [AGENTS.md:90-95]().

### `HUMANS.md` Overview
`HUMANS.md` provides onboarding guidance for human contributors, notably configuring encrypted browser session storage for the `agent-browser` automation tool [HUMANS.md:1-11]().

Sources: [AGENTS.md:1-102](), [HUMANS.md:1-11]()

---

# Page: Skills Library

# Skills Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/better-github-skill/SKILL.md](.claude/skills/better-github-skill/SKILL.md)
- [.claude/skills/codebase-design/DEEPENING.md](.claude/skills/codebase-design/DEEPENING.md)
- [.claude/skills/codebase-design/DESIGN-IT-TWICE.md](.claude/skills/codebase-design/DESIGN-IT-TWICE.md)
- [.claude/skills/codebase-design/SKILL.md](.claude/skills/codebase-design/SKILL.md)
- [.claude/skills/grill-me/SKILL.md](.claude/skills/grill-me/SKILL.md)
- [.claude/skills/improve-codebase-architecture/SKILL.md](.claude/skills/improve-codebase-architecture/SKILL.md)
- [.claude/skills/merge-resolve-conflicts/SKILL.md](.claude/skills/merge-resolve-conflicts/SKILL.md)

</details>



## Purpose and Scope
This wiki page catalogs the structured operational guidelines, custom prompts, and procedural scripts located in the `.claude/skills/` directory of the `humanlayer/humanlayer` monorepo. These skills define agent behavior, architectural refactoring protocols, git workflow automation, and GitHub integration wrappers. They provide deterministic execution paths for coding agents (such as Claude Code) interacting with the codebase.

---

## 1. Design and Architecture Skills

The core architecture skill suite establishes shared design principles and terminology across the repository, targeting module depth, interface simplification, and architectural friction removal.

### Codebase Design Vocabulary and Principles
The `codebase-design` skill establishes a strict domain vocabulary to prevent ambiguity when designing or restructuring code modules [.claude/skills/codebase-design/SKILL.md:1-114](). It rejects vague terms like "component," "service," or "API," enforcing instead:
- **Module**: Anything with an interface and an implementation, scale-agnostic [.claude/skills/codebase-design/SKILL.md:14-14]().
- **Interface**: Everything a caller must know (type signatures, invariants, ordering constraints, error modes) [.claude/skills/codebase-design/SKILL.md:16-16]().
- **Implementation**: The internal body of code behind a module [.claude/skills/codebase-design/SKILL.md:18-18]().
- **Depth**: Leverage at the interface; a deep module hides complex logic behind a small, simple interface [.claude/skills/codebase-design/SKILL.md:20-20]().
- **Seam**: The location where a module's interface lives, allowing behavior substitution [.claude/skills/codebase-design/SKILL.md:22-22]().
- **Adapter**: A concrete entity satisfying an interface at a seam [.claude/skills/codebase-design/SKILL.md:24-24]().

### Architectural Scanning and Improvement
The `improve-codebase-architecture` skill scans the codebase for deepening opportunities, surfaces friction points, and renders visual HTML reports [.claude/skills/improve-codebase-architecture/SKILL.md:1-71](). It prioritizes hot spots via `git log` inspection before spawning sub-agents (`subagent_type=Explore`) to evaluate module depth [.claude/skills/improve-codebase-architecture/SKILL.md:20-35](). 

### Relentless Interviewing (`grill-me`)
The `grill-me` skill forces an interactive probing session on any proposed design or plan, walking down decision trees branch-by-branch and resolving dependencies sequentially with recommended defaults [.claude/skills/grill-me/SKILL.md:1-9]().

```mermaid
graph TD
    "NaturalLanguagePrompt" -->|"trigger /improve-codebase-architecture"| A["ImproveCodebaseArchitectureSkill"]
    A -->|"spawn subagent_type=Explore"| B["CodebaseWalker"]
    B -->|"evaluate shallowness & seams"| C["DeepeningCandidateGenerator"]
    C -->|"write tmp html report"| D["OS_TMPDIR/architecture-review-<timestamp>.html"]
    D -->|"user selects candidate"| E["GrillMeSkill"]
    E -->|"interactive decision tree"| F["FinalizedDesignPlan"]

    sub5["Code Entities"]
    ".claude/skills/improve-codebase-architecture/SKILL.md" -.-> A
    ".claude/skills/codebase-design/SKILL.md" -.-> C
    ".claude/skills/grill-me/SKILL.md" -.-> E
```
*Figure 1: Architectural Refactoring Flow from Natural Language Prompt to Design Plan.*

**Sources:**
- `.claude/skills/codebase-design/SKILL.md:1-115`
- `.claude/skills/improve-codebase-architecture/SKILL.md:1-72`
- `.claude/skills/grill-me/SKILL.md:1-10`

---

## 2. Workflow and GitHub Integration Skills

Workflow skills automate complex, multi-step git operations and optimize interaction points with the GitHub API.

### Conflict Resolution Automation (`merge-resolve-conflicts`)
The `merge-resolve-conflicts` skill orchestrates fetching, branch orientation, merge execution, and interactive conflict resolution [.claude/skills/merge-resolve-conflicts/SKILL.md:1-51](). Its conflict resolution procedure requires reading ticket artifacts (`ticket.md`), spawning sub-agents to analyze divergent git states, summarizing conflicting changes per file, and stepping through resolutions with user confirmation before committing [.claude/skills/merge-resolve-conflicts/SKILL.md:38-50]().

### Better GitHub Skill (`better-github-skill`)
The `better-github-skill` specifies execution wrappers for GitHub operations, minimizing raw `gh` CLI inefficiencies through specialized TypeScript/Bun scripts [.claude/skills/better-github-skill/SKILL.md:1-58](). It maps high-level analysis tasks directly to utility scripts in the repository:

| Script Command | Purpose |
| -------------- | ------- |
| `bun run scripts/pr-snapshot.ts [pr] [-R o/r]` | Retrieves full PR state (meta, mergeability, checks, files, reviews, comments) in a single API call [.claude/skills/better-github-skill/SKILL.md:15-15]() |
| `bun run scripts/pr-threads.ts [pr] [-R o/r] [--all]` | Parses review conversation bodies, issue comments, and unresolved inline threads [.claude/skills/better-github-skill/SKILL.md:16-16]() |
| `bun run scripts/ci-failures.ts [run-id] [--pr N]` | Extracts failing checks, jobs, steps, and log snippets, saving full logs to temporary files for `rg` inspection [.claude/skills/better-github-skill/SKILL.md:17-17]() |

```mermaid
graph TD
    "AgentCommand" -->|"bun run scripts/pr-snapshot.ts"| A["PrSnapshotTypeScriptRunner"]
    "AgentCommand" -->|"bun run scripts/pr-threads.ts"| B["PrThreadsTypeScriptRunner"]
    "AgentCommand" -->|"bun run scripts/ci-failures.ts"| C["CiFailuresTypeScriptRunner"]
    
    A --> D["GitHubAPIClient"]
    B --> D
    C --> D

    sub5["Code Entities"]
    ".claude/skills/better-github-skill/SKILL.md" -.-> A
    "scripts/pr-snapshot.ts" -.-> A
    "scripts/pr-threads.ts" -.-> B
    "scripts/ci-failures.ts" -.-> C
```
*Figure 2: Workflow and GitHub Script Execution Mapping.*

**Sources:**
- `.claude/skills/merge-resolve-conflicts/SKILL.md:1-51`
- `.claude/skills/better-github-skill/SKILL.md:1-59`

---

## 3. Sub-Agent and Parallel Design Frameworks

When exploring complex architectural changes, skills leverage secondary patterns defined in companion markdown documents to deepen shallow modules safely.

### Deepening Dependency Categories
`DEEPENING.md` classifies module dependencies to determine testing boundaries across seams [.claude/skills/codebase-design/DEEPENING.md:1-37]():
1. **In-process**: Pure computation or in-memory state; direct integration testing [.claude/skills/codebase-design/DEEPENING.md:9-11]().
2. **Local-substitutable**: Stand-ins like PGLite for Postgres; tested via local mocks [.claude/skills/codebase-design/DEEPENING.md:13-16]().
3. **Remote-owned**: Internal microservices; defined via Ports & Adapters with in-memory test adapters [.claude/skills/codebase-design/DEEPENING.md:18-21]().
4. **True external**: Third-party services (Stripe); mock adapters injected at the interface boundary [.claude/skills/codebase-design/DEEPENING.md:23-26]().

### Design It Twice Pattern
`DESIGN-IT-TWICE.md` implements a parallel sub-agent design protocol [.claude/skills/codebase-design/DESIGN-IT-TWICE.md:1-44](). After framing problem constraints, it spawns three or more sub-agents concurrently via the Agent tool with opposing design constraints (e.g., minimizing interface surface, maximizing flexibility, or optimizing for default callers), then synthesizes trade-offs into a final comparative review [.claude/skills/codebase-design/DESIGN-IT-TWICE.md:9-44]().

**Sources:**
- `.claude/skills/codebase-design/DEEPENING.md:1-38`
- `.claude/skills/codebase-design/DESIGN-IT-TWICE.md:1-45`

---

## 4. Authoring Conventions and Integration

Skills within `.claude/skills/` adhere to strict execution and authoring guardrails enforced by repository settings and hooks:
- **Model Invocation Control**: Skills like `improve-codebase-architecture` use `disable-model-invocation: true` to prevent unintended automated triggering [.claude/skills/improve-codebase-architecture/SKILL.md:4-4]().
- **Domain Alignment**: Skills reference domain models and shared glossary definitions (`CONTEXT.md`) and adhere to recorded Architectural Decision Records (`docs/adr/`) [.claude/skills/improve-codebase-architecture/SKILL.md:11-15]().
- **Script Isolation**: Workflow and GitHub helper scripts are written in TypeScript executed via Bun with minimal or zero external dependencies [.claude/skills/better-github-skill/SKILL.md:9-9]().

**Sources:**
- `.claude/skills/improve-codebase-architecture/SKILL.md:1-72`
- `.claude/skills/better-github-skill/SKILL.md:1-9`

---

# Page: Browser Automation Skill (agent-browser)

# Browser Automation Skill (agent-browser)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/agent-browser/SKILL.md](.claude/skills/agent-browser/SKILL.md)
- [.claude/skills/agent-browser/references/authentication.md](.claude/skills/agent-browser/references/authentication.md)
- [.claude/skills/agent-browser/references/commands.md](.claude/skills/agent-browser/references/commands.md)
- [.claude/skills/agent-browser/references/profiling.md](.claude/skills/agent-browser/references/profiling.md)
- [.claude/skills/agent-browser/references/proxy-support.md](.claude/skills/agent-browser/references/proxy-support.md)
- [.claude/skills/agent-browser/references/session-management.md](.claude/skills/agent-browser/references/session-management.md)
- [.claude/skills/agent-browser/references/snapshot-refs.md](.claude/skills/agent-browser/references/snapshot-refs.md)
- [.claude/skills/agent-browser/references/video-recording.md](.claude/skills/agent-browser/references/video-recording.md)
- [.claude/skills/agent-browser/templates/authenticated-session.sh](.claude/skills/agent-browser/templates/authenticated-session.sh)
- [.claude/skills/agent-browser/templates/capture-workflow.sh](.claude/skills/agent-browser/templates/capture-workflow.sh)
- [.claude/skills/agent-browser/templates/form-automation.sh](.claude/skills/agent-browser/templates/form-automation.sh)
- [.claude/skills/chrome-devtools-cli/SKILL.md](.claude/skills/chrome-devtools-cli/SKILL.md)
- [.claude/skills/chrome-devtools-cli/references/installation.md](.claude/skills/chrome-devtools-cli/references/installation.md)

</details>



This page details the `agent-browser` CLI skill [.claude/skills/agent-browser/SKILL.md:1-5](), a Chrome DevTools Protocol (CDP)-based browser automation tool utilized by AI agents within the HumanLayer codebase [.claude/skills/agent-browser/SKILL.md:2-3](). It covers core snapshot reference mechanics, session and profile isolation, authentication workflows, proxy routing, performance profiling, video recording, and shell script templates.

---

## 1. Core Workflow & Snapshot-Ref Architecture

The `agent-browser` CLI interacts directly with Chrome/Chromium via CDP [.claude/skills/agent-browser/SKILL.md:9](). Traditional browser automation requires passing thousands of tokens of raw HTML DOM trees to the model; `agent-browser` solves this by parsing page structures into compact accessibility trees with short reference IDs (`@e1`, `@e2`) [.claude/skills/agent-browser/references/snapshot-refs.md:17-27]().

The core execution pattern follows a strict lifecycle:
1. **Navigate**: Open a target URL using `agent-browser open <url>` [.claude/skills/agent-browser/SKILL.md:15]().
2. **Snapshot**: Run `agent-browser snapshot -i` to retrieve interactive element refs [.claude/skills/agent-browser/SKILL.md:16]().
3. **Interact**: Invoke actions using the assigned refs (e.g., `agent-browser click @e1`, `agent-browser fill @e2 "text"`) [.claude/skills/agent-browser/SKILL.md:17]().
4. **Re-Snapshot**: Because refs are invalidated on navigation or DOM mutations, fresh snapshots must be taken after state changes [.claude/skills/agent-browser/SKILL.md:18](), [.claude/skills/agent-browser/references/snapshot-refs.md:83-96]().

```mermaid
graph TD
    NL["Natural Language Request: Fill login form"] --> CLI["CLI Command: agent-browser open"]
    CLI --> CDP["Chrome DevTools Protocol (CDP)"]
    CDP --> DOM["Browser DOM / Accessibility Tree"]
    DOM --> SNAP["agent-browser snapshot -i"]
    SNAP --> REFS["Generated Refs: @e1, @e2, @e3"]
    REFS --> ACT["agent-browser fill @e1 'user@example.com'"]
    ACT --> RE_SNAP["agent-browser snapshot -i (Re-snapshot)"]

    style NL fill:#none,stroke:#000,stroke-width:2px
    style CLI fill:#none,stroke:#000,stroke-width:2px
    style CDP fill:#none,stroke:#000,stroke-width:2px
    style DOM fill:#none,stroke:#000,stroke-width:2px
    style SNAP fill:#none,stroke:#000,stroke-width:2px
    style REFS fill:#none,stroke:#000,stroke-width:2px
    style ACT fill:#none,stroke:#000,stroke-width:2px
    style RE_SNAP fill:#none,stroke:#000,stroke-width:2px
```

*Sources: [.claude/skills/agent-browser/SKILL.md:11-30](), [.claude/skills/agent-browser/references/snapshot-refs.md:17-96]()*

---

## 2. Session Management and Profiles

To support concurrent testing, isolation, and persistent credentials, `agent-browser` provides named sessions, persistent Chrome profiles, and state serialization files [.claude/skills/agent-browser/references/session-management.md:1-70]().

- **Named Sessions**: Using the `--session <name>` flag isolates cookies, `localStorage`, `IndexedDB`, cache, browsing history, and open tabs between concurrent runs [.claude/skills/agent-browser/references/session-management.md:19-42]().
- **Session Persistence**: The `--session-name <name>` flag auto-saves and auto-restores state to `~/.agent-browser/sessions/` upon browser close and launch [.claude/skills/agent-browser/SKILL.md:57-61](), [.claude/skills/agent-browser/references/authentication.md:100-111]().
- **Persistent Profiles**: Pointing to a Chrome user data directory via `--profile <path>` preserves all profile artifacts without explicit save/load commands [.claude/skills/agent-browser/references/authentication.md:72-97]().
- **State Export/Import**: Explicit state dumps can be saved and loaded using `agent-browser state save <file>` and `agent-browser state load <file>` [.claude/skills/agent-browser/references/session-management.md:45-60]().

```mermaid
graph TD
    Launch["agent-browser --session-name riptide-local open"] --> Daemon["Background Daemon Process"]
    Daemon --> Context["Isolated Browser Context"]
    Context --> Storage["~/.agent-browser/sessions/"]
    
    Save["agent-browser state save auth.json"] --> Export["JSON Serialization (Cookies & Storage)"]
    Load["agent-browser state load auth.json"] --> Context
    
    style Launch fill:#none,stroke:#000,stroke-width:2px
    style Daemon fill:#none,stroke:#000,stroke-width:2px
    style Context fill:#none,stroke:#000,stroke-width:2px
    style Storage fill:#none,stroke:#000,stroke-width:2px
    style Save fill:#none,stroke:#000,stroke-width:2px
    style Export fill:#none,stroke:#000,stroke-width:2px
    style Load fill:#none,stroke:#000,stroke-width:2px
```

*Sources: [.claude/skills/agent-browser/SKILL.md:49-68](), [.claude/skills/agent-browser/references/session-management.md:1-70]*

---

## 3. Authentication & Security Patterns

Handling authentication securely is critical when automated agents interact with authenticated web apps [.claude/skills/agent-browser/references/authentication.md:1-21]().

- **Browser Auth Import**: Users can launch Chrome with remote debugging enabled (`--remote-debugging-port=9222`), authenticate manually, and capture the active session using `agent-browser --auto-connect state save ./auth.json` [.claude/skills/agent-browser/references/authentication.md:26-48]().
- **Auth Screen Handlers**: When an agent hits an auth screen, execution halts; the user completes login manually in the headed browser, and the agent saves the resultant session tokens via `agent-browser state save` [.claude/skills/agent-browser/SKILL.md:62-68]().
- **Encryption at Rest**: State files containing plaintext tokens can be encrypted by setting the `AGENT_BROWSER_ENCRYPTION_KEY` environment variable [.claude/skills/agent-browser/references/authentication.md:63-64], [113-118]().
- **OAuth, SSO & 2FA**: Handled by steering through redirect URLs using `agent-browser wait --url "**/dashboard"` or pausing for manual multi-factor authentication input [.claude/skills/agent-browser/references/authentication.md:175-218]().

*Sources: [.claude/skills/agent-browser/SKILL.md:62-68](), [.claude/skills/agent-browser/references/authentication.md:1-218]*

---

## 4. Advanced Capabilities: Proxies, Profiling & Video Recording

The skill supports advanced debugging, network inspection, and telemetry gathering configurations [.claude/skills/agent-browser/references/profiling.md:1-16](), [.claude/skills/agent-browser/references/proxy-support.md:1-17](), [.claude/skills/agent-browser/references/video-recording.md:1-7]().

- **Proxy Routing**: Configured via `--proxy <url>`, `HTTP_PROXY`, `HTTPS_PROXY`, or `ALL_PROXY` environment variables [.claude/skills/agent-browser/references/proxy-support.md:18-60](). Proxy bypass rules are managed via `--proxy-bypass` or `NO_PROXY` [.claude/skills/agent-browser/references/proxy-support.md:62-74]().
- **Performance Profiling**: Collects Chrome DevTools performance traces using `agent-browser profiler start` and `agent-browser profiler stop <file.json>` [.claude/skills/agent-browser/references/profiling.md:17-30](). Categories such as `devtools.timeline`, `v8.execute`, and `blink.user_timing` capture execution metrics for Perfetto or Chrome DevTools analysis [.claude/skills/agent-browser/references/profiling.md:35-58], [108-115]().
- **Video Recording**: Sessions can be recorded into WebM format using `agent-browser record start <file.webm>`, stopped with `agent-browser record stop`, or restarted with `agent-browser record restart <file2.webm>` [.claude/skills/agent-browser/references/video-recording.md:16-43]().

```mermaid
graph TD
    Task["Automation Task Request"] --> FeatProxy["Proxy Routing (--proxy / HTTP_PROXY)"]
    Task --> FeatProf["Performance Profiling (profiler start / stop)"]
    Task --> FeatRec["Video Recording (record start / stop)"]
    
    FeatProxy --> Net["Geo-Testing & Rate-Limit Avoidance"]
    FeatProf --> Trace["Chrome Trace JSON -> Perfetto UI"]
    FeatRec --> Vid["WebM Video Artifacts"]

    style Task fill:#none,stroke:#000,stroke-width:2px
    style FeatProxy fill:#none,stroke:#000,stroke-width:2px
    style FeatProf fill:#none,stroke:#000,stroke-width:2px
    style FeatRec fill:#none,stroke:#000,stroke-width:2px
    style Net fill:#none,stroke:#000,stroke-width:2px
    style Trace fill:#none,stroke:#000,stroke-width:2px
    style Vid fill:#none,stroke:#000,stroke-width:2px
```

*Sources: [.claude/skills/agent-browser/references/profiling.md:1-115](), [.claude/skills/agent-browser/references/proxy-support.md:1-74](), [.claude/skills/agent-browser/references/video-recording.md:16-43]*

---

## 5. Command Reference & Shell Templates

Commands can be chained using `&&` in shell invocations when intermediate output inspection is not required [.claude/skills/agent-browser/SKILL.md:32-47](). 

Production-ready shell templates are available in the skills directory to structure common tasks:
- `authenticated-session.sh`: Handles conditional session restoration, form discovery, login execution, and token saving [.claude/skills/agent-browser/templates/authenticated-session.sh:1-105]().
- `capture-workflow.sh`: Automates full-page screenshots, text dumps, element tree snapshots, and PDF exports [.claude/skills/agent-browser/templates/capture-workflow.sh:1-69]().
- `form-automation.sh`: Implements the snapshot-interact-verify pattern for form completion [.claude/skills/agent-browser/templates/form-automation.sh:1-62]().

*Sources: [.claude/skills/agent-browser/SKILL.md:32-47](), [.claude/skills/agent-browser/templates/authenticated-session.sh:1-105](), [.claude/skills/agent-browser/templates/capture-workflow.sh:1-69](), [.claude/skills/agent-browser/templates/form-automation.sh:1-63]*

---

# Page: Design and Mockup Skills

# Design and Mockup Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/context-shards/auto-advance.md](.agents/context-shards/auto-advance.md)
- [.claude/skills/html-demo-video-guidelines/SKILL.md](.claude/skills/html-demo-video-guidelines/SKILL.md)
- [.claude/skills/html-demo-video-guidelines/references/retro-1950s.md](.claude/skills/html-demo-video-guidelines/references/retro-1950s.md)
- [.claude/skills/html-mockups/SKILL.md](.claude/skills/html-mockups/SKILL.md)

</details>



## Purpose and Scope

This page documents the design and mockup skills, HTML demo video guidelines, retro style references, and context-shard documentation practices utilized for product exploration and UI prototyping within the HumanLayer monorepo. These skills empower AI coding agents and developers to generate self-contained HTML mockups, produce high-fidelity product hype and demo videos, and maintain structured context shards for complex backend workflows.

---

## 1. HTML Mockup Generation Skill (`html-mockups`)

The `html-mockups` skill defines the exact requirements for generating standalone HTML UI components and screen prototypes during product exploration [.claude/skills/html-mockups/SKILL.md:1-4]().

### Output Location and Architecture
Mockups are written directly to the task directory when active, adhering to a strict self-contained file structure [.claude/skills/html-mockups/SKILL.md:8-9]():
- Output path: `.humanlayer/tasks/{task-slug}/mockup-{description}.html` [.claude/skills/html-mockups/SKILL.md:9-9]()
- **Single-File Rule**: All CSS must reside in a `<style>` block and all JavaScript in a `<script>` block. External stylesheet or script links are forbidden because the cloud viewer serves artifacts from signed URLs where sibling files break styling [.claude/skills/html-mockups/SKILL.md:13-16]().

### Poimandres Theme Design System
Mockups use the Poimandres terminal theme color palette, typography standards, and square-cornered UI component primitives [.claude/skills/html-mockups/SKILL.md:18-46]():

```css
:root {
  --terminal-bg: #1b1e28;
  --terminal-bg-alt: #303340;
  --terminal-fg: #a6accd;
  --terminal-fg-dim: #767c9d;
  --terminal-accent: #add7ff;
  --terminal-success: #5de4c7;
  --terminal-warning: #fffac2;
  --terminal-error: #d0679d;
  --terminal-border: #303340;
}
```

```mermaid
graph TB
    subgraph "Natural Language Space"
        Req["User requests UI mockup for task"]
        TaskSlug["Task slug identifier"]
    end
    
    subgraph "Code Entity Space"
        SkillFile[".claude/skills/html-mockups/SKILL.md"]
        HTMLOutput[".humanlayer/tasks/{task-slug}/mockup-{description}.html"]
        StyleBlock["<style> Poimandres Theme </style>"]
        ScriptBlock["<script> Interactive JS </script>"]
    end
    
    Req --> SkillFile
    TaskSlug --> HTMLOutput
    SkillFile --> HTMLOutput
    HTMLOutput --> StyleBlock
    HTMLOutput --> ScriptBlock
```

**Sources:** [.claude/skills/html-mockups/SKILL.md:1-46]()

---

## 2. HTML Demo Video Guidelines (`html-demo-video-guidelines`)

Product demo, launch, and hype videos are engineered as HTML/JS motion graphics timelines and rendered into MP4 files [.claude/skills/html-demo-video-guidelines/SKILL.md:1-6]().

### Core Visual Standards
- **Motion Graphics Only**: Raw frames or source video clips are prohibited; every visual is built via HTML/JS motion graphics [.claude/skills/html-demo-video-guidelines/SKILL.md:40-40]().
- **Simplified UI Redrawing**: Product UI is redrawn in clean, on-brand, simplified forms with real fonts and layout structures [.claude/skills/html-demo-video-guidelines/SKILL.md:19-19]().
- **Side-by-Side Cause and Effect**: Agent activity is shown on the left while product reaction is shown on the right simultaneously [.claude/skills/html-demo-video-guidelines/SKILL.md:22-22]().
- **Voice Synthesis**: New lines utilize the ElevenLabs instant voice clone (`voice id 8Y0gqGyDDr7HsKEDM5w7`, model `eleven_multilingual_v2`, stability `0.5`, similarity `0.9`, style `0`) [.claude/skills/html-demo-video-guidelines/SKILL.md:44-44]().

### Vertical (9:16) Portrait Cuts
For mobile platforms, companion vertical layouts are generated with specific dimension constraints [.claude/skills/html-demo-video-guidelines/SKILL.md:51-53]():
- Portrait stage resolution: `1080x1920` [.claude/skills/html-demo-video-guidelines/SKILL.md:55-55]()
- Usable content box: `x: 60–1020`, `y: 200–1600` [.claude/skills/html-demo-video-guidelines/SKILL.md:56-56]()
- Fixed caption band: `y: 1400–1560` (56–64px bold text, max two lines) [.claude/skills/html-demo-video-guidelines/SKILL.md:57-57]()

**Sources:** [.claude/skills/html-demo-video-guidelines/SKILL.md:1-63]()

---

## 3. Retro / 1950s / Art Deco Video Restyles

Period-themed video restyles adapt the core scripts into 1950s black-and-white Art Deco industrial films [.claude/skills/html-demo-video-guidelines/references/retro-1950s.md:1-7]().

### Period Metaphors and Aesthetics
- **Artifact Mappings**: Agents are represented as thinking machines printing paper tape; sessions are teletype rolls; artifacts are typed memos; tasks are case files; diffs are ledger pages with pencil corrections; approvals are rubber stamps and signatures [.claude/skills/html-demo-video-guidelines/references/retro-1950s.md:8-9]().
- **Visual Filters**: Pure black and white with film flicker, gate weave, dust, scratches, and period transitions (dissolves, wipes, irises) [.claude/skills/html-demo-video-guidelines/references/retro-1950s.md:10-10]().
- **Period Voice Library**: Uses specialized ElevenLabs voice models such as Clyde (`QMJTqaMXmGnG8TCm8WQG`), Max (`dqbqOZM4uhsyx1WtTAgT`), Celeste (`MftN0gvsFPPOYnV3DU0Y`), and Jim (`MttcBdHlfJSKTSBOKkJB`) with radio-bandpass audio filtering (150 Hz to 6 kHz) [.claude/skills/html-demo-video-guidelines/references/retro-1950s.md:15-23]().

**Sources:** [.claude/skills/html-demo-video-guidelines/references/retro-1950s.md:1-25]()

---

## 4. Context-Shard Documentation Practices

Context shards capture domain knowledge and architectural specifications to guide AI agents during product exploration and feature implementation. 

```mermaid
graph TB
    subgraph "Natural Language Space"
        ContextShard[".agents/context-shards/auto-advance.md"]
        TaskPrompt["Product Exploration Requirement"]
    end
    
    subgraph "Code Entity Space"
        CheckAutoAdvance["apps/riptide-api/src/orpc/daemon/sessions/check-auto-advance.ts"]
        WorkflowAutoAdvance["apps/riptide-ui/src/lib/workflow-auto-advance.ts"]
        SidebarWidget["apps/riptide-ui/src/components/sidebar-widget/SidebarWidgetAutoAdvance.tsx"]
        TaskRoute["apps/riptide-ui/src/routes/_app/tasks/$taskId.tsx"]
    end
    
    TaskPrompt --> ContextShard
    ContextShard -->|"defines backend flow"| CheckAutoAdvance
    ContextShard -->|"defines UI visibility"| WorkflowAutoAdvance
    WorkflowAutoAdvance --> SidebarWidget
    SidebarWidget --> TaskRoute
```

For example, the auto-advance context shard maps out the backend transition table and UI visibility rules for multi-stage RPI workflows [.agents/context-shards/auto-advance.md:1-12]().

**Sources:** [.agents/context-shards/auto-advance.md:1-12]()

---

# Page: User Documentation Site

# User Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



The user documentation site (`apps/docs`) provides the centralized portal for HumanLayer users, offering guides, tutorials, reference documentation, and conceptual explanations. Built on top of VitePress, it acts as the primary knowledge base for configuring coding agents, managing daemon hosts, and utilizing the RIPTIDE platform.

Sources: [README.md:20-20]()

## 10.1. Docs Structure and Authoring

The documentation codebase is organized following the Diátaxis framework, separating content into distinct categories: tutorials, how-to guides, reference material, and explanations. The site configuration, custom themes, and markdown assets reside within the VitePress hierarchy under `apps/docs`.

To maintain consistency and clarity across all user-facing materials, the documentation follows strict controlled language principles (such as ASD-STE100 simplified technical English) for clarity, especially when describing complex agent behaviors and local infrastructure setups.

```mermaid
graph TD
    A["UserDocsRoot"] --> B["VitePressConfig apps/docs/.vitepress/config.ts"]
    A --> C["GuidesSection apps/docs/guide/"]
    A --> D["ReferenceSection apps/docs/reference/"]
    A --> E["PublicAssets apps/docs/public/"]
    
    B --> F["RenderEngine vitepress"]
    C --> F
    D --> F
    E --> F

    subgraph "Code Entity Space"
    B
    C
    D
    E
    end
```
Sources: [README.md:20-20]()

For details on configuration parameters, directory layouts, and authoring guidelines, see [Docs Structure and Authoring](#10.1).

## 10.2. Contributing and Project Policies

Project maintenance, code contributions, and security reporting are governed by root-level repository policies. The contribution workflow outlines strict requirements for local setup using Bun and Docker, pull request criteria, and code formatting expectations [CONTRIBUTING.md:5-28]().

Additionally, repository hygiene files (`.gitignore`, `.gitattributes`, `.npmrc`) and licensing documents (`LICENSE`, `NOTICE`) ensure clean package distribution and clear attribution for vendored software modules [README.md:46-46]().

```mermaid
graph TD
    A["PullRequestTrigger"] --> B["ContributionPolicy CONTRIBUTING.md"]
    B --> C["LocalVerification bun run typecheck"]
    B --> D["QualityGate bun run quality"]
    B --> E["TestRunner bun run test"]

    C --> F["CIValidation Pipeline"]
    D --> F
    E --> F

    subgraph "Code Entity Space"
    B
    end
```
Sources: [CONTRIBUTING.md:1-39](), [README.md:45-46]()

For detailed policies, licensing notices, and PR verification steps, see [Contributing and Project Policies](#10.2).

---

# Page: Docs Structure and Authoring

# Docs Structure and Authoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/asd-ste100/SKILL.md](.claude/skills/asd-ste100/SKILL.md)
- [.claude/skills/improve-writing/SKILL.md](.claude/skills/improve-writing/SKILL.md)

</details>



## Purpose and Scope
This page defines the documentation architecture, organizational framework, and authoring standards for `apps/docs` in the HumanLayer (RIPTIDE) monorepo. It covers the implementation of the Diátaxis framework, VitePress configuration, asset management, and strict technical writing conventions derived from ASD-STE100 and anti-slop guidelines[.claude/skills/asd-ste100/SKILL.md:1-81] [.claude/skills/improve-writing/SKILL.md:1-70]().

---

## Diátaxis-Style Documentation Organization
The documentation suite divides all content into four distinct quadrants based on the Diátaxis framework. Each quadrant serves a specific user need and enforces a strict structural and stylistic contract.

| Quadrant | Orientation | Goal | Form |
|---|---|---|---|
| **Tutorials** | Learning-oriented | Allow the user to get started quickly and gain confidence. | A hands-on lesson taking the user through a complete task. |
| **How-to Guides** | Task-oriented | Show the user how to solve a specific, real-world problem. | A step-by-step recipe for a concrete objective. |
| **Reference** | Information-oriented | Describe the machinery accurately and dryly. | Technical specifications, API signatures, and configuration keys. |
| **Explanation** | Understanding-oriented | Explain background, context, and architectural decisions. | Discussion of concepts, trade-offs, and system design. |

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Tutorials"]
        B["HowToGuides"]
        C["Reference"]
        D["Explanation"]
    end
    subgraph "CodeEntitySpace"
        E["apps/docs/tutorials/"]
        F["apps/docs/guides/"]
        G["apps/docs/reference/"]
        H["apps/docs/explanation/"]
    end
    A --> E
    B --> F
    C --> G
    D --> H
```
*Figure 1: Mapping Diátaxis categories in Natural Language Space to corresponding directories in Code Entity Space.*

Sources: [.claude/skills/asd-ste100/SKILL.md:7-43]()

---

## VitePress Configuration and Build Pipeline
The documentation site runs on VitePress inside `apps/docs`. The configuration file manages the site theme, top-level navigation, sidebar trees, and Markdown extension parsing.

```mermaid
graph TD
    subgraph "BuildPipeline"
        I["apps/docs/*.md"] --> J["apps/docs/.vitepress/config.ts"]
        J --> K["VitePress Builder"]
        K --> L["dist/ static assets"]
    end
```
*Figure 2: VitePress build pipeline for static documentation generation.*

Sources: [.claude/skills/asd-ste100/SKILL.md:1-80]()

---

## Infographics, Public Assets, and Visualizations
Visual assets, Mermaid diagrams, and architectural charts reside within public asset directories. Diagrams bridge abstract architectural concepts to concrete code symbols.

```mermaid
graph TD
    subgraph "VisualizationSpace"
        M["User Documentation"] --> N["apps/docs/public/assets/"]
        N --> O["Mermaid Codeblocks"]
    end
    subgraph "CodeEntitySpace"
        P["packages/contracts/"]
        Q["apps/riptide-api/"]
    end
    O -.->|references| P
    O -.->|references| Q
```
*Figure 3: Association of documentation assets with underlying monorepo contracts and APIs.*

Sources: [.claude/skills/asd-ste100/SKILL.md:1-80]()

---

## ASD-STE100 Writing Conventions and Anti-Slop Rules
All prose within `apps/docs` follows Simplified Technical English (ASD-STE100) principles to eliminate ambiguity for both human readers and AI agent parsers[.claude/skills/asd-ste100/SKILL.md:7-12]. 

### Core Writing Rules
- **One word, one meaning:** Reuse the same verb for a specific action across all documents; do not rotate synonyms [.claude/skills/asd-ste100/SKILL.md:32].
- **Active voice:** Write "The agent deletes the file" instead of "The file is deleted by the agent" [.claude/skills/asd-ste100/SKILL.md:34].
- **Simple tenses only:** Use simple past or simple present; avoid present perfect constructions [.claude/skills/asd-ste100/SKILL.md:35].
- **Sentence length limits:** Keep instructions under 20 words and descriptions under 25 words [.claude/skills/asd-ste100/SKILL.md:37].
- **No AI tells:** Avoid summary taps ("That's the whole trick"), balanced symmetries ("it's one thing to X, it's another to Y"), and category-label substitutions where lived technical details belong [.claude/skills/improve-writing/SKILL.md:28-35].

Sources: [.claude/skills/asd-ste100/SKILL.md:1-81] [.claude/skills/improve-writing/SKILL.md:1-70]

---

# Page: Contributing and Project Policies

# Contributing and Project Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [.npmrc](.npmrc)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [NOTICE](NOTICE)
- [SECURITY.md](SECURITY.md)

</details>



This page outlines the project policies, contribution guidelines, security reporting protocols, open-source licensing, and repository hygiene configurations for the `humanlayer/humanlayer` monorepo. It details the standards enforced during pull request evaluation, the process for reporting security vulnerabilities, third-party code attribution under the NOTICE file, and the exclusion rules governed by git configurations.

Sources: `CONTRIBUTING.md:1-40`, `SECURITY.md:1-10`, `NOTICE:1-10`, `.gitattributes:1-3`, `.gitignore:1-115`

---

## 1. Contribution Workflow and Guidelines

All contributions to HumanLayer must follow strict workflow standards to ensure monorepo integrity and type safety. The project relies exclusively on the **Bun** runtime and package manager; `npm`, `pnpm`, and `yarn` are prohibited `[CONTRIBUTING.md:7-14]`.

### Local Setup Requirements
Contributors must set up their environment using Bun, Docker, and (for native macOS/Windows shell apps) Rust `[CONTRIBUTING.md:7-12]`:
* **Bun**: Used for package management, script execution, and building.
* **Docker**: Required for running backing services (PostgreSQL, Electric SQL, Redis) during integration testing.
* **Rust**: Required for building and developing `apps/riptide-native`.

```bash
bun install
cp .env.example .env
```

### Dependency Scope Rules
Dependencies must be added directly to the package or application requiring them rather than hoisting them to the root workspace `[CONTRIBUTING.md:14]`:
```bash
cd apps/riptide-ui && bun add <package-name>
```

```mermaid
graph TD
    Developer["Developer"] -->|Run| BunInstall["bun install"]
    BunInstall -->|Populate| Workspace["Workspace Root"]
    Developer -->|Add Dependency| PackageDir["apps/riptide-ui or packages/*"]
    PackageDir -->|Never Modify| RootPackage["Root package.json"]

    sub5["Sources: CONTRIBUTING.md:7-14"]
    style Developer fill:#fff,stroke:#000,stroke-width:1px
    style BunInstall fill:#fff,stroke:#000,stroke-width:1px
    style Workspace fill:#fff,stroke:#000,stroke-width:1px
    style PackageDir fill:#fff,stroke:#000,stroke-width:1px
    style RootPackage fill:#fff,stroke:#000,stroke-width:1px
```
Sources: `CONTRIBUTING.md:7-14`

---

## 2. Pull Request Checks and Quality Gates

Before a pull request can be merged, it must successfully pass the complete suite of CI quality checks [CONTRIBUTING.md:18-26]. CI executes without secrets or real API keys on every PR, including forks [CONTRIBUTING.md:27].

| Command | Description | Target Code / Tooling |
| :--- | :--- | :--- |
| `bun --bun run typecheck` | Validates TypeScript types across all workspaces | TypeScript Compiler (`tsc`) |
| `bun --bun run quality` | Enforces linting and formatting rules | `tools/oxlint` and `oxfmt` |
| `bun run quality:fix` | Automatically fixes auto-fixable lint and format errors | `tools/oxlint` and `oxfmt` |
| `bun run test` | Executes unit tests across packages and apps | `Vitest` |
| `bun run test:local:services` | Executes integration tests requiring live backing services | Docker (Postgres, Electric, Redis) |

### Database Schema Modifications
When making modifications to the database layer, developers must never write raw SQL migration scripts by hand [CONTRIBUTING.md:32]. Instead:
1. Modify table definitions under `packages/db/src/tables` [CONTRIBUTING.md:32].
2. Run the migration generation script to automatically compile schema changes into Drizzle migration snapshots [CONTRIBUTING.md:32]:
   ```bash
   bun run db:migrations:generate
   ```

### UI Copy Standards
User-facing strings and interface copy must strictly conform to the editorial guidelines documented in `.claude/skills/ui-copy/SKILL.md` [CONTRIBUTING.md:33].

```mermaid
graph TD
    PR["Pull Request Created"] --> Typecheck["bun --bun run typecheck"]
    PR --> Quality["bun --bun run quality"]
    PR --> Test["bun run test"]
    PR --> LocalServices["bun run test:local:services"]
    
    Typecheck --> CI["CI Pipeline Pass"]
    Quality --> CI
    Test --> CI
    LocalServices --> CI

    sub6["Sources: CONTRIBUTING.md:18-26"]
    style PR fill:#fff,stroke:#000,stroke-width:1px
    style Typecheck fill:#fff,stroke:#000,stroke-width:1px
    style Quality fill:#fff,stroke:#000,stroke-width:1px
    style Test fill:#fff,stroke:#000,stroke-width:1px
    style LocalServices fill:#fff,stroke:#000,stroke-width:1px
    style CI fill:#fff,stroke:#000,stroke-width:1px
```
Sources: `CONTRIBUTING.md:18-26`

---

## 3. Security Vulnerability Reporting

The HumanLayer project enforces a strict private disclosure policy for security vulnerabilities [SECURITY.md:3]. Public issues or pull requests concerning security flaws must not be opened until a fix has been officially published [SECURITY.md:7].

### Reporting Channels
* **GitHub Advisories**: Use GitHub's [private vulnerability reporting interface](https://github.com/humanlayer/humanlayer/security/advisories/new) [SECURITY.md:3].
* **Email**: Send disclosures to `support@humanlayer.dev` with the word "security" included in the email subject line [SECURITY.md:3].

### Submission Requirements
Reports must include [SECURITY.md:5]:
1. A description of the vulnerability found.
2. Step-by-step reproduction instructions.
3. An assessment of the impact (what capabilities the flaw grants an attacker).

The project maintainers acknowledge receipt and provide status updates until a fix is deployed [SECURITY.md:5]. This policy covers code within the repository and HumanLayer Cloud; self-hosted setup issues remain the responsibility of the operator [SECURITY.md:9].

Sources: `SECURITY.md:1-10`

---

## 4. Licensing and Attribution

### Apache License 2.0
All contributions submitted to the repository are licensed under the **Apache License, Version 2.0** [CONTRIBUTING.md:35, LICENSE:1]. Under this license, contributors grant a perpetual, worldwide, non-exclusive, royalty-free patent and copyright license to use, reproduce, modify, and distribute the work [LICENSE:6-88].

### Third-Party Code Attribution (`NOTICE`)
The product incorporates select third-party components under the MIT License. Each component maintains its own isolated license file [NOTICE:6]:

| Component Path | Copyright Holder / Notice | License |
| :--- | :--- | :--- |
| `vendor/effect-orpc` | Copyright (c) 2026 Matteo Scotto (Utopy) [NOTICE:8] | MIT |
| `packages/y-durable-streams` | Copyright (c) 2025 durable-stream [NOTICE:9] | MIT |
| `tools/oxlint/anti-slop` | Copyright (c) 2026 Dillon Mulroy [NOTICE:10] | MIT |

Sources: `NOTICE:1-10`, `LICENSE:1-126`

---

## 5. Repository Hygiene (`.gitattributes`, `.gitignore`, `.npmrc`)

Repository hygiene is enforced via explicit configuration files at the monorepo root to keep build artifacts, local secrets, and generated code out of version control.

### Git Attributes (`.gitattributes`)
To prevent code review noise from auto-generated snapshots and route trees, generated files are marked as `linguist-generated=true` [`.gitattributes:1-3`]:
* `packages/db/drizzle/meta/*_snapshot.json`: Drizzle database migration metadata snapshots [`.gitattributes:1`]
* `apps/**/src/routeTree.gen.ts`: TanStack Router auto-generated route trees [`.gitattributes:2`]

### Git Ignore Patterns (`.gitignore`)
The repository explicitly ignores local environment files, build outputs, compiled binaries, local workspace state, and agent artifact directories [`.gitignore:1-115`]:
* **Environment & Local Config**: `.env`, `.env.*`, `.devstack.json`, `.claude/settings.local.json`, `.humanlayer/workspace.local.json` [`.gitignore:4-5, 24-28`]
* **Build Outputs & Caches**: `dist/`, `build/`, `.turbo/`, `node_modules/`, `*.tsbuildinfo` [`.gitignore:17, 34, 43-45`]
* **Compiled Binaries**: `apps/hld/hld`, `apps/native/bin/*`, `apps/hlyr/index` [`.gitignore:69-75, 80`]
* **Local Worktree/Riptide Artifacts**: `/thoughts/`, `/rpi/`, `.humanlayer/tasks/`, `.humanlayer/worktrees.local.json`, `.gstack/` [`.gitignore:2-3, 108-111`]

```mermaid
graph TD
    WorkingTree["Working Directory Changes"] --> CheckGitattributes["Check .gitattributes"]
    WorkingTree --> CheckGitignore["Check .gitignore"]
    
    CheckGitattributes -->|Mark Generated| Linguist["linguist-generated=true<br/>- packages/db/drizzle/meta/*_snapshot.json<br/>- apps/**/src/routeTree.gen.ts"]
    CheckGitignore -->|Exclude from Tracking| Ignored["Ignored Artifacts<br/>- node_modules/<br/>- .env<br/>- dist/ / build/<br/>- apps/hld/hld"]

    sub7["Sources: .gitattributes:1-3, .gitignore:1-115"]
    style WorkingTree fill:#fff,stroke:#000,stroke-width:1px
    style CheckGitattributes fill:#fff,stroke:#000,stroke-width:1px
    style CheckGitignore fill:#fff,stroke:#000,stroke-width:1px
    style Linguist fill:#fff,stroke:#000,stroke-width:1px
    style Ignored fill:#fff,stroke:#000,stroke-width:1px
```
Sources: `.gitattributes:1-3`, `.gitignore:1-115`, `.npmrc:1-1`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/context-shards/auto-advance.md](.agents/context-shards/auto-advance.md)
- [.claude/skills/test-it-locally/references/devstack.md](.claude/skills/test-it-locally/references/devstack.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This page defines codebase-specific terms, jargon, abbreviations, and core domain concepts used across the HumanLayer (`RIPTIDE`) monorepo. It serves as a technical reference linking high-level architectural ideas to their concrete implementations and code entities.

---

## Core Domain Concepts

### RIPTIDE
`RIPTIDE` is the internal codename for the current version of the HumanLayer monorepo architecture. It transitions the codebase from earlier single-binary designs into a decoupled Turborepo workspace comprising an oRPC/Hono API, an Electric SQL sync proxy, a Bun daemon host, and TanStack-powered web/native user interfaces.
* **Code Pointers**: [CLAUDE.md:13-16](), [README.md:3-15]()
* **Sources**: [CLAUDE.md:13-16](), [README.md:3-15]()

### RPI Workflow (Research-Plan-Implement)
The structured ticket-driven development workflow implemented via Claude plugin skills. It guides coding agents through distinct phases: research, design discussion, planning, worktree setup, implementation, and pull request description generation.
* **Code Pointers**: [CLAUDE.md:20](), [.agents/context-shards/auto-advance.md:3-4]()
* **Sources**: [CLAUDE.md:20](), [.agents/context-shards/auto-advance.md:3-4]()

### Auto-Advance
An automation engine that listens for completed RPI sessions reaching the `ready_for_input` state and automatically triggers the launch of the next logical session based on user settings and task configuration.
* **Code Pointers**: [.agents/context-shards/auto-advance.md:1-12]()
* **Sources**: [.agents/context-shards/auto-advance.md:1-12]()

### Dedup Label
A uniqueness constraint check performed before launching an auto-advanced session. The engine checks whether an existing session with the target destination dedication label already exists to prevent duplicate session spawning.
* **Code Pointers**: [.agents/context-shards/auto-advance.md:69-69]()
* **Sources**: [.agents/context-shards/auto-advance.md:69-69]()

### Worktree Timing
A task-level setting (`later`, `now`, or `never`) that dictates whether a plan phase flows through a deferred worktree setup session or routes directly to implementation.
* **Code Pointers**: [.agents/context-shards/auto-advance.md:44-50]()
* **Sources**: [.agents/context-shards/auto-advance.md:44-50]()

### Artifact
Structured output (such as research notes, design docs, or plan files with YAML frontmatter) produced during specific RPI stages and attached to tasks or sessions.
* **Code Pointers**: [.agents/context-shards/auto-advance.md:67-68]()
* **Sources**: [.agents/context-shards/auto-advance.md:67-68]()

### Context Shard
In-repo Markdown documentation files stored under `.agents/context-shards/` that capture subsystem architectures, design decisions, and state machine transitions for agents and developers.
* **Code Pointers**: [.agents/context-shards/auto-advance.md:1-76]()
* **Sources**: [.agents/context-shards/auto-advance.md:1-76]()

---

## System & Architecture Jargon

### Electric Shape
A data query and synchronization construct provided by Electric SQL that streams Postgres database changes over HTTP shapes to client applications via authorization proxies.
* **Code Pointers**: [CLAUDE.md:16-17](), [README.md:14-14]()
* **Sources**: [CLAUDE.md:16-17](), [README.md:14-14]()

### oRPC Contract
Isomorphic TypeScript definitions located in `contracts/` that specify input/output schemas for API and daemon methods, from which OpenAPI-compatible routes are auto-generated.
* **Code Pointers**: [CLAUDE.md:23-24]()
* **Sources**: [CLAUDE.md:23-24]()

### Devstack
A local development stack manager that assigns isolated Docker containers, ports, database seed data, logs, and Caddy proxy routes to each git worktree in parallel.
* **Code Pointers**: [.claude/skills/test-it-locally/references/devstack.md:1-12](), [README.md:21-21]()
* **Sources**: [.claude/skills/test-it-locally/references/devstack.md:1-12](), [README.md:21-21]()

### Daemon Host
A background TypeScript process running on user machines via Bun that manages coding agent sub-processes (Claude Code, Codex, OpenCode, Pi) in response to database state changes synchronized through Electric SQL.
* **Code Pointers**: [CLAUDE.md:16-16](), [README.md:11-11]()
* **Sources**: [CLAUDE.md:16-16](), [README.md:11-11]()

### Session SDK
A family of shared packages (`session-sdk-*`) providing base session management, tool execution helpers, diff parsers, artifact renderers, and authentication utilities used across agents and plugins.
* **Code Pointers**: [README.md:22-22]()
* **Sources**: [README.md:22-22]()

### Oxlint Anti-Slop
Custom configuration and rule sets utilizing `oxlint` and `oxfmt` that enforce strict monorepo code quality gates, formatting, and lightweight error checking without emitting excessive warning output.
* **Code Pointers**: [CLAUDE.md:47-51]()
* **Sources**: [CLAUDE.md:47-51]()

---

## Architectural Mapping to Code Entities

The following diagrams bridge natural language concepts to their precise code entity implementations in the monorepo.

### Auto-Advance and Workflow Code Mapping
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        SessionCompletion["SessionReadyForInput"]
        TaskWorktreeSetting["WorktreeTimingConfig"]
    end

    subgraph "Code_Entity_Space"
        CheckEngine["checkAutoAdvance(apps/riptide-api/src/orpc/daemon/sessions/check-auto-advance.ts)"]
        VisibilityLogic["getVisibleAutoAdvanceToggles(apps/riptide-ui/src/lib/workflow-auto-advance.ts)"]
        WidgetComponent["SidebarWidgetAutoAdvance(apps/riptide-ui/src/components/sidebar-widget/SidebarWidgetAutoAdvance.tsx)"]
    end

    SessionCompletion -->|Invokes| CheckEngine
    TaskWorktreeSetting -->|Resolves| VisibilityLogic
    VisibilityLogic -->|Renders| WidgetComponent
```
Sources: [.agents/context-shards/auto-advance.md:7-10]()

### Sync and Local Devstack Code Mapping
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        DatabaseSync["PostgresToClientSync"]
        LocalEnvironment["PerWorktreeIsolation"]
    end

    subgraph "Code_Entity_Space"
        ElectricProxy["RiptideElectricProxy(apps/riptide-electric-proxy)"]
        DaemonManager["RiptideDaemon(apps/riptide-daemon)"]
        DevstackCli["DevstackRuntime(apps/devstack)"]
    end

    DatabaseSync -->|ProxiedBy| ElectricProxy
    ElectricProxy -->|Triggers| DaemonManager
    LocalEnvironment -->|ProvisionedBy| DevstackCli
```
Sources: [CLAUDE.md:16-17](), [README.md:14-21](), [.claude/skills/test-it-locally/references/devstack.md:1-12]()