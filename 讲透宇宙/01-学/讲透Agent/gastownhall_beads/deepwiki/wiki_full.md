# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agent/workflows/resolve-beads-conflict.md](.agent/workflows/resolve-beads-conflict.md)
- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [AGENTS.md](AGENTS.md)
- [AGENT_INSTRUCTIONS.md](AGENT_INSTRUCTIONS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [PR_MAINTAINER_GUIDELINES.md](PR_MAINTAINER_GUIDELINES.md)
- [README.md](README.md)
- [cmd/bd/info.go](cmd/bd/info.go)
- [cmd/bd/onboard.go](cmd/bd/onboard.go)
- [cmd/bd/onboard_test.go](cmd/bd/onboard_test.go)
- [cmd/bd/version.go](cmd/bd/version.go)
- [default.nix](default.nix)
- [integrations/beads-mcp/pyproject.toml](integrations/beads-mcp/pyproject.toml)
- [integrations/beads-mcp/src/beads_mcp/__init__.py](integrations/beads-mcp/src/beads_mcp/__init__.py)
- [npm-package/package.json](npm-package/package.json)

</details>



Beads (`bd`) is a distributed, graph-issue tracker engineered primarily for **AI agents** and collaborative human-machine coding workflows [README.md:1-16](). It leverages a version-controlled SQL database powered by [Dolt](https://github.com/dolthub/dolt) to provide a persistent, structured memory for managing tasks, dependencies, and project knowledge [README.md:1-16](). 

By replacing unstructured markdown lists and TODOs with a dependency-aware graph and durable data, Beads enables rich sub-task hierarchies, persistent task state, and dynamic discovery of claimable work across multiple machines with minimal conflict [README.md:15-16,52-68]().

Sources:
- `README.md:1-68`

---

## Key Design Principles

- **Agent-First Architecture:**  
  Beads is designed to work seamlessly with AI agents by outputting structured JSON (`--json`) and providing commands like `bd ready` for discovering claimable work automatically [README.md:52-57](), [AGENTS.md:161-175]().

- **Distributed and Local-First:**  
  Each user or agent maintains a full local copy of the issue database. Synchronization is handled via Dolt's Git-like push and pull capabilities [README.md:62-68]().

- **Zero-Conflict Hash-Based IDs:**  
  Issue IDs are generated deterministically as hash-based strings (e.g., `bd-a1b2`) to prevent merge collisions during parallel agent workflows [README.md:64]().

- **Embedded Default Storage:**  
  Dolt runs embedded in-process by default with locking support for single-writer safety, eliminating external database server requirements for typical setups [README.md:129-140]().

- **Hierarchical Task Structure:**  
  Tasks support epics, tasks, and sub-tasks with dotted notation (e.g., `bd-a3f8.1.1`), enabling granular work breakdown and traceability [README.md:83-87](), [cmd/bd/info.go:184-212]().

Sources:
- `README.md:52-140`
- `AGENTS.md:161-175`
- `cmd/bd/info.go:184-212`

---

## System Components at a Glance

The following table summarizes the major architectural layers and their corresponding codebase locations.

### Diagram: Architectural Subsystems Layout
```mermaid
flowchart TB
    CLI["CLI<br/>(cmd/bd/)"] --> StorageLayer["Storage Abstraction<br/>(internal/storage/)"]
    StorageLayer --> CoreTypes["Core Data Types<br/>(internal/types/)"]
    StorageLayer --> DoltDB["Dolt Database<br/>(.beads/embeddeddolt/)"]
    MCPServer["MCP Server<br/>(integrations/beads-mcp/)"] --> StorageLayer
    HTTPAPI["HTTP API<br/>(internal/httpapi/)"] --> StorageLayer

    subgraph "User / Agent Interaction"
       CLI
       MCPServer
       HTTPAPI
    end
```

Sources:
- `cmd/bd/main.go:1-50`
- `cmd/bd/init.go:1-35`
- `internal/storage/dolt/store.go:1-53`
- `integrations/beads-mcp/pyproject.toml:1-40`
- `internal/doltserver/doltserver.go:1-45`

| Layer                      | Code Location                  | Responsibility                                           |
|----------------------------|--------------------------------|---------------------------------------------------------|
| **CLI Interface**           | `cmd/bd/`                      | Primary command-line interface (`cmd/bd/main.go`, `cmd/bd/init.go`) |
| **Storage Abstraction**     | `internal/storage/`            | Interface binding to storage backends (`internal/storage/dolt/store.go`) |
| **Dolt Storage Backend**    | `internal/storage/dolt/`       | SQL database with native version control                |
| **Agent MCP Server**        | `integrations/beads-mcp/`      | Model Context Protocol python server (`integrations/beads-mcp/pyproject.toml`) |
| **Server & Daemon Layer**   | `internal/doltserver/`         | Lifecycle management for `dolt sql-server` (`internal/doltserver/doltserver.go`) |

Sources:
- `cmd/bd/main.go:1-50`
- `cmd/bd/init.go:1-35`
- `internal/storage/dolt/store.go:1-53`
- `integrations/beads-mcp/pyproject.toml:1-40`
- `internal/doltserver/doltserver.go:1-45`

---

## Bridging Agent Intent to Code Entities

Agents and users express intent through natural language instructions that map directly onto CLI routines and underlying storage logic.

### Diagram: Natural Language to Code Entity Space - Issue Workflows
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A[""What work is ready?""]
        B[""Log a new bug""]
        C[""Close a finished task""]
        D[""Remember project insight""]
        E[""Sync with other machines""]
    end

    subgraph "CodeEntitySpace"
        A -->|invokes| F["bd_ready<br/>(cmd/bd/ready.go)"]
        B -->|invokes| G["bd_create<br/>(cmd/bd/create.go)"]
        C -->|invokes| H["bd_close<br/>(cmd/bd/close.go)"]
        D -->|invokes| I["bd_remember<br/>(cmd/bd/remember.go)"]
        E -->|invokes| J["bd_sync<br/>(cmd/bd/sync.go)"]
    end

    subgraph "InternalAPI"
        F -.-> K["types.WorkFilter"]
        G -.-> L["types.Issue"]
        H -.-> M["types.Issue"]
        I -.-> N["types.Issue"]
        J -.-> O["storage.DoltStorage"]
    end

    subgraph "StorageLayer"
        K & L & M & N & O --> P["dolt.DoltStore"]
        P --> Q[".beads/embeddeddolt/"]
    end
```

Sources:
- `cmd/bd/main.go:156-180`
- `internal/storage/dolt/store.go:1-53`

### Diagram: Natural Language to Code Entity Space - Diagnostic and Admin Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A[""Check system health""]
        B[""Show database info""]
        C[""Install git hooks""]
    end

    subgraph "CodeEntitySpace"
        A -->|invokes| F["bd_doctor<br/>(cmd/bd/doctor.go)"]
        B -->|invokes| G["bd_info<br/>(cmd/bd/info.go)"]
        C -->|invokes| H["bd_hooks<br/>(cmd/bd/hooks.go)"]
    end

    subgraph "StorageLayer"
        F & G & H --> P["dolt.DoltStore"]
    end
```

Sources:
- `cmd/bd/info.go:14-35`
- `cmd/bd/version.go:27-77`

---

## Major Subsystems

### 1. Command-Line Interface (CLI)
Located in `cmd/bd/`, the CLI provides commands for managing the issue lifecycle, configuration, diagnostics, and workflow automation. It is structured using Cobra and supports flags for machine-readable output [cmd/bd/version.go:27-77](), [cmd/bd/info.go:14-35]().

For details, see [Getting Started](#1.1) and [CLI Command Reference](#3).

Sources:
- `cmd/bd/version.go:27-77`
- `cmd/bd/info.go:14-35`

### 2. Dolt Storage Backend
Powered by Dolt (`internal/storage/dolt/store.go`), Beads supports both embedded in-process storage and shared server configurations [internal/storage/dolt/store.go:1-53](), [internal/doltserver/doltserver.go:1-45]().

For details, see [Architecture](#2).

Sources:
- `internal/storage/dolt/store.go:1-53`
- `internal/doltserver/doltserver.go:1-45`

### 3. AI Agent Integration
The system integrates with AI tools via the Model Context Protocol server (`integrations/beads-mcp/pyproject.toml`), setup recipes (`AGENTS.md`), and HTTP automation endpoints [integrations/beads-mcp/pyproject.toml:1-40](), [AGENTS.md:1-50]().

For details, see [AI Agent Integration](#5).

Sources:
- `integrations/beads-mcp/pyproject.toml:1-40`
- `AGENTS.md:1-50`

---

## Data Flow Overview: CLI Command to Persistent Storage

### Diagram: CLI Command Execution Sequence
```mermaid
sequenceDiagram
    participant Agent as "AI Agent / Human"
    participant CLI as "bd CLI (cmd/bd)"
    participant Storage as "storage.DoltStorage"
    participant DoltDB as "Dolt Database"

    Agent->>CLI: "bd create 'New Task'"
    CLI->>Storage: "CreateIssue(ctx, issue)"
    Storage->>DoltDB: "INSERT INTO issues ..."
    DoltDB-->>Storage: "Confirm row inserted"
    Storage->>CLI: "Created issue bd-a1b2"
    CLI->>Agent: "Issue bd-a1b2 created."
```

Sources:
- `internal/storage/dolt/store.go:1-53`

---

## Child Pages for Deeper Exploration

- **[Getting Started](#1.1)** — Installation methods, initialization with `bd init`, and quickstart workflows.
- **[Core Concepts](#1.2)** — Fundamental vocabulary, dependency types, statuses, priorities, and federation model.
- **[Architecture](#2)** — Two-layer architecture, data flow, schema migrations, and internal packages.
- **[CLI Command Reference](#3)** — Comprehensive documentation of all command groups.
- **[Workspace Setup and Configuration](#4)** — Initialization, `bd doctor`, configuration layering, and git hooks.
- **[AI Agent Integration](#5)** — MCP server, setup recipes, and multi-agent coordination patterns.
- **[External Tracker Integrations](#6)** — Sync with third-party trackers like Jira, GitHub, and GitLab.
- **[Developer Guide](#7)** — Project structure, build system, testing, and CI/CD.
- **[Troubleshooting and Recovery](#8)** — Common failure modes, recovery paths, and diagnostics.
- **[Glossary](#9)** — Codebase terminology and domain concepts.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildflags](.buildflags)
- [.devcontainer/setup.sh](.devcontainer/setup.sh)
- [.github/scripts/embedded-cmd-test-shards.txt](.github/scripts/embedded-cmd-test-shards.txt)
- [.github/scripts/embedded-test-shard.sh](.github/scripts/embedded-test-shard.sh)
- [cmd/bd/bootstrap_embedded_test.go](cmd/bd/bootstrap_embedded_test.go)
- [cmd/bd/compact_embedded_test.go](cmd/bd/compact_embedded_test.go)
- [cmd/bd/config_embedded_test.go](cmd/bd/config_embedded_test.go)
- [cmd/bd/context_embedded_test.go](cmd/bd/context_embedded_test.go)
- [cmd/bd/doctor_gastown_guard.go](cmd/bd/doctor_gastown_guard.go)
- [cmd/bd/errors.go](cmd/bd/errors.go)
- [cmd/bd/explicit_db_nodb_test.go](cmd/bd/explicit_db_nodb_test.go)
- [cmd/bd/hooks_embedded_test.go](cmd/bd/hooks_embedded_test.go)
- [cmd/bd/info_embedded_test.go](cmd/bd/info_embedded_test.go)
- [cmd/bd/init_contributor.go](cmd/bd/init_contributor.go)
- [cmd/bd/init_embedded_test.go](cmd/bd/init_embedded_test.go)
- [cmd/bd/init_team.go](cmd/bd/init_team.go)
- [cmd/bd/kv_embedded_test.go](cmd/bd/kv_embedded_test.go)
- [cmd/bd/memory.go](cmd/bd/memory.go)
- [cmd/bd/memory_embedded_test.go](cmd/bd/memory_embedded_test.go)
- [cmd/bd/migration_freeze_gate_test.go](cmd/bd/migration_freeze_gate_test.go)
- [cmd/bd/onboard_embedded_test.go](cmd/bd/onboard_embedded_test.go)
- [cmd/bd/prime_embedded_test.go](cmd/bd/prime_embedded_test.go)
- [cmd/bd/quickstart_embedded_test.go](cmd/bd/quickstart_embedded_test.go)
- [cmd/bd/where.go](cmd/bd/where.go)
- [cmd/bd/where_embedded_test.go](cmd/bd/where_embedded_test.go)
- [cmd/bd/where_test.go](cmd/bd/where_test.go)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [install.ps1](install.ps1)
- [internal/beads/beads_inherited_artifacts_test.go](internal/beads/beads_inherited_artifacts_test.go)
- [internal/migration/freeze.go](internal/migration/freeze.go)
- [overlay.nix](overlay.nix)
- [packages.nix](packages.nix)
- [scripts/check-build-tags.sh](scripts/check-build-tags.sh)
- [scripts/check-go-install-guidance.sh](scripts/check-go-install-guidance.sh)
- [scripts/cross-version-smoke-test.sh](scripts/cross-version-smoke-test.sh)
- [scripts/install.sh](scripts/install.sh)
- [scripts/verify-cgo.sh](scripts/verify-cgo.sh)

</details>



## Purpose and Scope
This page covers installation methods across supported platforms, repository initialization via `bd init`, actor and role configuration, and the quickstart workflow for Beads (`bd`), a distributed graph issue tracker designed for AI-supervised coding workflows.

---

## Installation

Beads provides multiple installation vectors across macOS, Linux, Windows, and FreeBSD. The `bd` CLI relies on a Dolt storage backend, operating either in embedded mode or connected via an external server.

### Package Managers

| Method      | Platforms        | Command                                      | Notes                                   |
|-------------|------------------|----------------------------------------------|-----------------------------------------|
| Homebrew    | macOS, Linux     | `brew install beads`                         | Recommended; handles PATH and updates   |
| npm         | JS/Node.js       | `npm install -g @beads/bd`                   | Ecosystem-native install                |
| Nix         | macOS, Linux     | `nix profile install github:gastownhall/beads` | Declarative package management via `flake.nix` [flake.nix:1-71]() |

Sources: [flake.nix:1-71]()

### Script-Based Installation

For quick setups or CI/CD pipelines, Beads provides automated shell (`scripts/install.sh`) and PowerShell (`install.ps1`) installers. These installers detect platform architectures, verify release archives against official `checksums.txt` assets, and handle binary configuration [scripts/install.sh:1-148](), [install.ps1:1-121]().

*   **Unix / macOS / Linux:**
    ```bash
    curl -fsSL https://raw.githubusercontent.com/gastownhall/beads/main/scripts/install.sh | bash
    ```
*   **Windows PowerShell:**
    ```powershell
    irm https://raw.githubusercontent.com/gastownhall/beads/main/install.ps1 | iex
    ```

Installation behaviors can be controlled via environment variables such as `BEADS_INSTALL_RESIGN_MACOS=1` for ad-hoc macOS signing overrides [scripts/install.sh:168-199]() or `BEADS_INSTALL_SKIP_GOINSTALL=1` [install.ps1:8-8]().

Sources: [scripts/install.sh:1-199](), [install.ps1:1-121]()

### Go Toolchain Install

`go install` supports explicit build tags controlling CGO and dependency constraints. Building with `-tags gms_pure_go` is standard for cross-platform portability [cmd/bd/explicit_db_nodb_test.go:55-55]().

```bash
CGO_ENABLED=1 go install -tags gms_pure_go github.com/steveyegge/beads/cmd/bd@latest
```

Sources: [cmd/bd/explicit_db_nodb_test.go:55-55]()

---

## First-Time Initialization with `bd init`

The `bd init` command bootstraps Beads issue tracking inside a target git repository by creating the `.beads/` directory structure, configuring storage parameters, and injecting baseline metadata.

### Initialization Pipeline and Safety Guards

- **Safety Guards:** Prevents accidental overwriting of initialized workspaces unless appropriate force flags are provided [cmd/bd/init_embedded_test.go:150-187]().
- **Contributor Setup Wizard:** For forked workflows or read-only clones, `bd init --contributor` invokes `runContributorWizard` [cmd/bd/init_contributor.go:17-18]() to route local planning issues to an external directory (e.g., `~/.beads-planning`) [cmd/bd/init_contributor.go:113-146]().
- **Storage Initialization:** Provisions either an embedded Dolt database directory [cmd/bd/explicit_db_nodb_test.go:122-128]() or links to a server-mode backend configuration via `configfile.Config` [cmd/bd/explicit_db_nodb_test.go:129-140]().

### Initialization Architecture Diagram

```mermaid
graph TD
    UserCmd["User: bd init [--contributor]"] --> CLI["cmd/bd main package"]

    subgraph "Initialization Pipeline Code Entity Space"
        CLI --> InitCmd["cmd/bd init command"]
        InitCmd --> CheckDir["os.Stat(.beads)"]
        CheckDir --> ContribCheck{"--contributor flag?"}
        
        ContribCheck -- "Yes" --> ContribWizard["cmd/bd/init_contributor.go: runContributorWizard()"]
        ContribCheck -- "No" --> StdInit["Standard Workspace Initialization"]
        
        ContribWizard --> PlanningRepo["Create planning repository in ~/.beads-planning"]
        StdInit --> DoltSetup["internal/storage/embeddeddolt or doltserver"]
        DoltSetup --> SaveConfig["configfile.Config.Save()"]
    end

    PlanningRepo --> Complete["Workspace Ready"]
    SaveConfig --> Complete
```
Sources: [cmd/bd/init_contributor.go:17-207](), [cmd/bd/explicit_db_nodb_test.go:111-151]()

---

## Role Configuration

Beads tracks actor identities and operational permissions for synchronization and multi-agent governance.

### Maintainer vs Contributor Roles

- **Maintainer:** Has direct write access to the main project repository's issue database.
- **Contributor:** Managed via `runContributorWizard` [cmd/bd/init_contributor.go:18-18](), which checks fork setups (`detectForkSetup` [cmd/bd/init_contributor.go:55-55]()) and write access (`checkPushAccess` [cmd/bd/init_contributor.go:85-85]()), isolating experimental planning issues into an external tracking store.

### Dolt Collaboration Modes

Workspaces can operate under distinct operational modes configured in `configfile.Config` [cmd/bd/explicit_db_nodb_test.go:129-140]():
- **Embedded Mode:** Runs Dolt within the process boundary using an exclusive filesystem lock.
- **Server Mode (`configfile.DoltModeServer`):** Connects to a running database server instance using configuration parameters such as `DoltServerHost` and `DoltDatabase` [cmd/bd/explicit_db_nodb_test.go:131-133]().

Sources: [cmd/bd/init_contributor.go:17-109](), [cmd/bd/explicit_db_nodb_test.go:129-151]()

---

## Quickstart Workflow

Once initialized, users and AI agents interact with the repository using standard `bd` subcommands. Location and workspace metadata can be queried using `bd where` [cmd/bd/where.go:25-37]().

### Step 1: Locate Active Beads Workspace
```bash
bd where
```
The `bd where` command executes `resolveWhereBeadsDir` [cmd/bd/where.go:118-124]() and `resolveWhereDatabasePath` [cmd/bd/where.go:126-128]() to return structured JSON or plain path information via `WhereResult` [cmd/bd/where.go:18-23]().

### Step 2: Create and Inspect Work
```bash
bd create "Implement feature X" -p 0
bd ready
```
Creates a P0 issue and queries unblocked tasks ready for immediate execution.

### Step 3: Claim and Update Tasks
```bash
bd update <issue-id> --claim
```
Atomically assigns the task to the resolved actor and updates its state to in-progress.

### Runtime and Storage Interaction Flow

```mermaid
graph LR
    User["User / Agent CLI Command"] --> WhereCmd["cmd/bd/where.go: whereCmd"]
    
    subgraph "Code Entity Resolution Space"
        WhereCmd --> ResolveDir["cmd/bd/where.go: resolveWhereBeadsDir()"]
        WhereCmd --> ResolveDB["cmd/bd/where.go: resolveWhereDatabasePath()"]
        ResolveDir --> WhereRes["cmd/bd/where.go: WhereResult struct"]
        ResolveDB --> StoreContext["internal/storage/DoltStorage interface"]
    end
    
    StoreContext --> StorageBackend["Embedded / Server Dolt Storage"]
```
Sources: [cmd/bd/where.go:18-128](), [cmd/bd/where_test.go:18-71]()

---

## Glossary

| Term | Definition |
|----------------------|---------------------------------------------------------------------------------|
| **Beads (`bd`)** | Distributed graph issue tracker built on Dolt. |
| **Contributor Wizard**| Interactive setup routine (`runContributorWizard`) [cmd/bd/init_contributor.go:18-18]() configuring external planning repositories. |
| **WhereResult** | Struct holding active workspace path, prefix, and database path metadata [cmd/bd/where.go:18-23](). |
| **Embedded Mode** | In-process execution mode for the Dolt storage backend [cmd/bd/explicit_db_nodb_test.go:129-140](). |

Sources: [cmd/bd/init_contributor.go:17-21](), [cmd/bd/where.go:18-23](), [cmd/bd/explicit_db_nodb_test.go:129-140]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/bd/create.go](cmd/bd/create.go)
- [cmd/bd/export_obsidian.go](cmd/bd/export_obsidian.go)
- [cmd/bd/list.go](cmd/bd/list.go)
- [cmd/bd/mol.go](cmd/bd/mol.go)
- [cmd/bd/mol_bond.go](cmd/bd/mol_bond.go)
- [cmd/bd/mol_burn.go](cmd/bd/mol_burn.go)
- [cmd/bd/mol_current.go](cmd/bd/mol_current.go)
- [cmd/bd/mol_progress.go](cmd/bd/mol_progress.go)
- [cmd/bd/mol_ready_gated.go](cmd/bd/mol_ready_gated.go)
- [cmd/bd/mol_ready_gated_flag_test.go](cmd/bd/mol_ready_gated_flag_test.go)
- [cmd/bd/mol_ready_gated_test.go](cmd/bd/mol_ready_gated_test.go)
- [cmd/bd/mol_show.go](cmd/bd/mol_show.go)
- [cmd/bd/mol_squash.go](cmd/bd/mol_squash.go)
- [cmd/bd/mol_test.go](cmd/bd/mol_test.go)
- [cmd/bd/pour.go](cmd/bd/pour.go)
- [cmd/bd/ready.go](cmd/bd/ready.go)
- [cmd/bd/show.go](cmd/bd/show.go)
- [cmd/bd/show_proxied_server.go](cmd/bd/show_proxied_server.go)
- [cmd/bd/template.go](cmd/bd/template.go)
- [cmd/bd/wisp.go](cmd/bd/wisp.go)
- [internal/types/types.go](internal/types/types.go)
- [internal/types/types_test.go](internal/types/types_test.go)
- [internal/ui/styles.go](internal/ui/styles.go)
- [internal/ui/styles_test.go](internal/ui/styles_test.go)
- [internal/validation/bead.go](internal/validation/bead.go)
- [internal/validation/bead_test.go](internal/validation/bead_test.go)

</details>



This wiki page defines the fundamental vocabulary and conceptual framework of the Beads (`bd`) ecosystem. It details the mapping between **Natural Language Space** (how users and agents describe work) and **Code Entity Space** (how the system represents and processes that work within the codebase and the Dolt database).

---

## The Bead (Issue)

A **Bead** (represented by the `types.Issue` struct) is the primary unit of trackable work in Beads. Unlike traditional issue trackers that rely on sequential integers, Beads use hash-based identifiers or hierarchical IDs to prevent collisions in distributed, multi-agent environments.

### Identity and Content

- The unique identifier is held in the `ID` string field `[internal/types/types.go:21]()`.  
- `ContentHash` stores an internal SHA256 hash of canonical issue content `[internal/types/types.go:22]()`.  
- Concurrency control is governed by `RowVersion`, an opaque `int64` token mapped to the SQL `row_lock` column `[internal/types/types.go:75-96]()`.  
- Metadata fields include human-readable strings such as `Title`, `Description`, `Design`, `AcceptanceCriteria`, and `Notes` `[internal/types/types.go:25-30]()`.  
- Lease tracking fields (`LeaseExpiresAt`, `HeartbeatAt`, and `LeaseGrantedNode`) manage claim time-to-live (TTL) and liveness for agents leasing work items `[internal/types/types.go:56-72]()`.

### Key Attributes Table

| Field               | Code Symbol         | Description                                                                                             |
|---------------------|---------------------|---------------------------------------------------------------------------------------------------------|
| **ID**              | `ID string`         | Unique bead identifier (e.g., `bd-x12ea`) `[internal/types/types.go:21]()`.                                |
| **ContentHash**     | `ContentHash string`| SHA256 hash of canonical content (internal, non-serialized) `[internal/types/types.go:22]().`               |
| **Status**          | `Status`            | Workflow state enum: `open`, `in_progress`, `blocked`, `deferred`, `closed`, `pinned`, `hooked` `[internal/types/types.go:33]()`. |
| **Priority**        | `Priority int`      | Integer priority where 0 indicates P0/critical issues `[internal/types/types.go:34]()`.                   |
| **Type**            | `IssueType`         | Classification enum (`bug`, `feature`, `task`, `epic`, `molecule`, `gate`, `message`) `[internal/types/types.go:35]()`. |
| **Assignee**        | `Assignee string`   | Current human or agent responsible for the issue `[internal/types/types.go:43]()`.                          |
| **LeaseExpiresAt**  | `*time.Time`        | Expiration time for active agent claims `[internal/types/types.go:62]()`.                                  |
| **Metadata**        | `json.RawMessage`   | Arbitrary JSON metadata for extension points `[internal/types/types.go:109]()`.                           |

Sources: `[internal/types/types.go:17-115]()`, `[internal/types/types_test.go:220-235]()`

---

## Relationships and Dependencies

Beads form a directed acyclic graph (DAG) through explicit dependency records, capturing essential workflow and hierarchical topology.

### Dependency Types

Dependencies encode semantic relationships used by query engines and routers:

- `DepParentChild`: Hierarchical parent-child associations (e.g., epics and sub-tasks) `[cmd/bd/template.go:145]()`.
- `DepBlocks` / `DepBlockedBy`: Hard execution dependencies affecting readiness.
- `DepRelatesTo`: Association for informational graph traversal.
- `DepDuplicateOf`: Marks issues as duplicates.
- `DepSupersededBy`: Marks obsolescence or replacement.
- `DepRepliesTo`: Links messages or comments.

### Ready Logic

The `bd ready` command and underlying query APIs compute actionable work (**ready beads**) based on dependencies and statuses:
- Only issues with `Status=open` and `IsBlocked=false` are considered ready `[cmd/bd/ready.go:25-26]()`.
- The `IsBlocked` attribute is a persisted readiness projection `[internal/types/types.go:36-40]()`.
- Issues deferred until a future date (`DeferUntil`) are hidden until that time elapses `[internal/types/types.go:100]()`.

Sources: `[internal/types/types.go:135-166]()`, `[cmd/bd/ready.go:20-42]()`, `[cmd/bd/template.go:130-176]()`

---

## Molecules, Wisps, and Formulas

Beads supports higher-order constructs to manage complex workflows and ephemeral operational data.

### Formulas

A **Formula** represents a declarative template defining structured workflows with variables and steps. It is processed by `bd cook` and `bd pour` to instantiate issue graphs dynamically `[cmd/bd/template.go:14-45]()`.

### Molecules

A **Molecule** is a composition of multiple bonded beads representing a multi-step workflow or swarm of tasks. Managed via the `bd mol` command family, molecules support operations like `pour`, `wisp`, `bond`, `squash`, and `burn` `[cmd/bd/wisp.go:30-74]()`, `[cmd/bd/mol_bond.go:18-76]()`.

### Wisps

**Wisps** are ephemeral issues used for transient or internal coordination data.
- They live in a separate table (`wisps`) marked with Dolt's `dolt_ignored` directive to avoid history bloat `[cmd/bd/wisp.go:37-38]()`.
- Wisps are flagged by either `Ephemeral=true` or `NoHistory=true` `[internal/types/types.go:186-187]()` (mutually exclusive per validation tests `[internal/types/types_test.go:189-191]()`).

Sources: `[cmd/bd/template.go:35-73]()`, `[cmd/bd/wisp.go:19-74]()`, `[cmd/bd/mol_bond.go:18-76]()`, `[internal/types/types.go:186-191]()`

---

## Statuses and Priorities

### Statuses

Statuses represent the lifecycle state of a bead and are strongly typed with built-in and custom validation `[internal/types/types.go:33]()`, `[cmd/bd/create.go:173-176]()`. Built-in statuses include `open`, `in_progress`, `blocked`, `deferred`, `closed`, `pinned`, and `hooked`.

### Priorities

Priorities are integer values ranking importance from `0` (P0/critical) to `4` (P4/lowest), supporting both numeric and `P`-prefixed strings (`P0`-`P4`) `[internal/types/types.go:34]()`, `[internal/validation/bead.go:14-27]()`.

Sources: `[internal/types/types.go:33-40]()`, `[internal/validation/bead.go:11-53]()`, `[internal/validation/bead_test.go:10-55]()`

---

## The HOP Federation Model

Beads is designed for distributed, federated issue tracking across humans, organizations, and platforms, encapsulated by the **HOP** (Human-Org-Platform) model:
- **Human**: Tracked by `Owner` (git author email) and `Assignee` `[internal/types/types.go:43-44]()`.
- **Organization/System**: Identified by `SourceSystem` marking origin platforms (e.g., Jira, GitHub, Linear) `[internal/types/types.go:104]()`.
- **Platform/Agent**: Recorded in `CreatedBy`, `Assignee`, and session fields like `ClosedBySession` `[internal/types/types.go:49,54]()`.
- **External References**: `ExternalRef` links local beads to third-party tracker artifacts (`gh-42`, `jira-ABC`) `[internal/types/types.go:103]()`.

Sources: `[internal/types/types.go:43-54]()`, `[internal/types/types.go:103-105]()`

---

## System Mapping: Natural Language to Code

### Diagram: Issue Creation Data Flow (Natural Language to Code Space)
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        CmdInput["bd create 'Implement login'"] --> FlagParse["cmd/bd/create.go:runE"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        FlagParse --> GatherInput["cmd/bd/create.go:gatherCreateInput()"]
        GatherInput --> IssueStruct["internal/types.Issue struct"]
        IssueStruct --> ValidateIssue["internal/types.Issue.Validate()"]
        ValidateIssue --> StorageRoute{"isWisp / Ephemeral?"}
        StorageRoute -- "false" --> IssuesTable["internal/storage/dolt (issues table)"]
        StorageRoute -- "true" --> WispsTable["internal/storage/dolt (wisps table)"]
    end
```
Sources: `[cmd/bd/create.go:46-70]()`, `[internal/types/types.go:17-41]()`, `[internal/types/types_test.go:220-235]()`

### Diagram: Ready Work Resolution Flow (Natural Language to Code Space)
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        ReadyCmd["bd ready --claim"] --> ReadyRun["cmd/bd/ready.go:runE"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        ReadyRun --> GatherReady["cmd/bd/ready.go:gatherReadyInput()"]
        GatherReady --> WorkFilter["internal/types.WorkFilter struct"]
        WorkFilter --> ClaimerAPI["storage.ReadyClaimer.ClaimNext()"]
        ClaimerAPI --> SQLQuery["SELECT FROM issues WHERE status='open' AND is_blocked=0"]
        SQLQuery --> LeaseCAS["Compare-and-set Lease & State Update"]
    end
```
Sources: `[cmd/bd/ready.go:42-158]()`, `[internal/types/types.go:36-40]()`

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/bd/dolt.go](cmd/bd/dolt.go)
- [cmd/bd/dolt_test.go](cmd/bd/dolt_test.go)
- [cmd/bd/init.go](cmd/bd/init.go)
- [cmd/bd/init_test.go](cmd/bd/init_test.go)
- [cmd/bd/jira.go](cmd/bd/jira.go)
- [cmd/bd/jira_test.go](cmd/bd/jira_test.go)
- [cmd/bd/main.go](cmd/bd/main.go)
- [internal/configfile/configfile.go](internal/configfile/configfile.go)
- [internal/configfile/configfile_test.go](internal/configfile/configfile_test.go)
- [internal/doltserver/doltserver.go](internal/doltserver/doltserver.go)
- [internal/doltserver/doltserver_test.go](internal/doltserver/doltserver_test.go)
- [internal/doltserver/servermode.go](internal/doltserver/servermode.go)
- [internal/jira/client.go](internal/jira/client.go)
- [internal/jira/client_test.go](internal/jira/client_test.go)
- [internal/jira/fieldmapper.go](internal/jira/fieldmapper.go)
- [internal/jira/retry_test.go](internal/jira/retry_test.go)
- [internal/jira/tracker.go](internal/jira/tracker.go)
- [internal/jira/tracker_test.go](internal/jira/tracker_test.go)
- [internal/jira/types.go](internal/jira/types.go)
- [internal/storage/dolt/store.go](internal/storage/dolt/store.go)
- [internal/storage/role_accessor_decorator_test.go](internal/storage/role_accessor_decorator_test.go)
- [internal/storage/storage.go](internal/storage/storage.go)
- [internal/telemetry/role_accessor_decorator_test.go](internal/telemetry/role_accessor_decorator_test.go)
- [internal/telemetry/storage.go](internal/telemetry/storage.go)
- [issue_roles_external_test.go](issue_roles_external_test.go)

</details>



Purpose: Overview of the two-layer architecture (CLI + Dolt database), data flow from commands through storage to remotes, and key internal packages. Links to child pages.

Beads (`bd`) employs a two-layer architecture designed to provide a robust, version-controlled issue tracking system optimized for AI agents. This design cleanly separates the user-facing Command Line Interface (CLI) from a powerful storage backend powered by **Dolt**, a Git-like versioned SQL database. This separation allows Beads to manage issues, dependencies, and labels with auditability, branching, and merging semantics similar to Git while enabling distributed multi-agent collaboration through native sync and federation mechanisms.

---

## System Overview

The following diagram illustrates the high-level flow of data from CLI commands through Beads' storage abstraction into the underlying Dolt database, including lifecycle management and federated routing.

### Figure 1: System Architecture and Data Flow
```mermaid
graph TD
    subgraph "CLI_Layer"
        A[""cmd/bd/main.go""]
        B["Cobra_Commands"]
        A --> B
        B --> C["Store_Initialization_&_Lifecycle"]
    end

    subgraph "Storage_Layer"
        C --> D["storage.Storage"]
        D --> E["dolt.DoltStore"]
    end

    subgraph "Dolt_Database_Layer"
        E --> F["dolt_sql-server"]
        F --> G["".beads/dolt/""]
    end

    subgraph "Lifecycle_&_Sync_Management"
        F <--- H["Dolt_Remotes_&_Peer_Sync"]
        B --> I["doltserver"]
        I -- "Controls_lifecycle" --> F
    end

    subgraph "Federation_&_Multi-Repo_Routing"
        B -.-> J["RoutedStorage"]
        J -.-> K["routes.jsonl_&_redirect"]
    end
```

**Sources:** [cmd/bd/main.go:49-130](), [internal/storage/storage.go:109-150](), [internal/doltserver/doltserver.go:1-45]()

---

## Core Layers

### 1. CLI and Application Logic

The CLI entry point resides in `cmd/bd/main.go`, which organizes commands with [Cobra](https://github.com/spf13/cobra). Key responsibilities include:

- **Graceful Cancellation:** Context handling for signal-aware shutdown of long-running commands [cmd/bd/main.go:58-62]().
- **Actor Identification:** Resolves the user/agent identity ("actor") for command attribution [cmd/bd/main.go:54]().
- **Store Lifecycle:** Initializes the storage backend (embedded Dolt or external SQL server) according to configuration and manages its lifecycle [cmd/bd/main.go:55]().
- **Automatic Commit:** After any state-changing command, triggers a Dolt commit to ensure durable, auditable writes [cmd/bd/main.go:102-106]().
- **Workspace Discovery & Redirects:** Locates the `.beads` directory via environment variables or upward directory search [internal/configfile/configfile.go:78-123]().

**Sources:** [cmd/bd/main.go:49-130](), [internal/configfile/configfile.go:78-123]()

---

### 2. Storage Abstraction Layer

Beads abstracts persistence cleanly in the `internal/storage` package. This isolates high-level issue operations from backend specifics.

- **Primary Interface:** `storage.Storage` offers guarded issue lifecycle APIs including atomic create, update, claim, close, delete, dependency management, and query roles [internal/storage/storage.go:109-150]().
- **Role Accessors:** The interface splits into specialized roles (e.g., `issueops.Lifecycle`, `issueops.Reader`, `issueops.Claimer`) accessed via methods on the main Storage interface.
- **Optimistic Concurrency:** Supports compare-and-swap update semantics to safely handle concurrent modifications [internal/storage/storage.go:104-108]().
- **Error Vocabulary:** Standardized error sentinels imported from `issueops` unify error handling across components [internal/storage/storage.go:21-39]().

**Sources:** [internal/storage/storage.go:21-150]()

---

### 3. Dolt Backend

Beads uses Dolt as its versioned SQL engine, providing Git-like branching, merging, and cell-level conflict resolution for issue data.

- **Embedded Mode:** Runs the Dolt engine in-process, opening lightweight short-lived SQL transactions to reduce contention and enable fast single-writer access for typical CLI use [internal/storage/dolt/store.go:1-13]().
- **Server Mode:** Optionally connects over TCP to an external `dolt sql-server` process, supporting multiple concurrent clients [cmd/bd/dolt.go:37-42]().
- **Remote Operations:** Supports native Dolt remotes including `push` and `pull`, enabling distributed collaboration across machines and agents without data conversion layers [cmd/bd/dolt.go:55-58]().

**Sources:** [internal/storage/dolt/store.go:1-13](), [cmd/bd/dolt.go:31-64]()

---

## Data Model and Flow

### Bridging Natural Language Concepts to Code Entities

This diagram maps Beads' conceptual, user-facing entities to the concrete Go code interfaces and types that implement them, aiding developers navigating the codebase or building extensions.

### Figure 2: Natural Language to Code Entity Mapping
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        Issue[""Issue""]
        Dependency[""Dependency""]
        Sync[""Sync""]
        Transaction[""Transaction""]
    end

    subgraph "Code_Entity_Space"
        IssueStruct["types.Issue"]
        DependencyStruct["types.Dependency"]
        SyncStore["storage.Storage"]
        TxInterface["database/sql.Tx"]
    end

    Issue --> IssueStruct
    Dependency --> DependencyStruct
    Sync --> SyncStore
    Transaction --> TxInterface

    IssueStruct --> TypesPkg["internal/types"]
    SyncStore --> StoragePkg["internal/storage"]
    TxInterface --> SqlPkg["database/sql"]
```

**Sources:** [internal/storage/storage.go:15](), [internal/storage/storage.go:109-150]()

---

## Major Subsystems with Child Pages

- ### [Data Model and Types](#2.1)
  
  Deep dive into core data types like `Issue`, `Dependency`, `EntityRef`, content hashing, and query interfaces. Details on built-in statuses, types, validations, and the `issueops`/`backend` extension APIs reside here. For details, see [Data Model and Types](#2.1).

- ### [Dolt Storage Backend](#2.2)
  
  Comprehensive coverage of the Dolt backend: the `DoltStore` implementation, lifecycle management for embedded and server modes, schema migrations, configuration files, and connection reuse strategies. For details, see [Dolt Storage Backend](#2.2).

- ### [Multi-Repo Routing and Federation](#2.3)
  
  Explores multi-repository federated setups with routing configuration, fallback mechanisms, worktree depth resolution, external IDs, and peer-to-peer sync protocols. For details, see [Multi-Repo Routing and Federation](#2.3).

- ### [RPC and Daemon Layer](#2.4)
  
  Describes the internal RPC server and database proxy that mediates between commands and the Dolt backend, background daemon event loop scheduling, and concurrent flush mechanisms. For details, see [RPC and Daemon Layer](#2.4).

- ### [HTTP API and `bd serve`](#2.5)
  
  Covers the OpenAPI-specified HTTP server (`internal/httpapi`), routes, problem+json error formatting, claim endpoints, role checks, and the `bd serve` command lifecycle. For details, see [HTTP API and `bd serve`](#2.5).

---

## Internal Package Summary

| Package Path                  | Responsibility                                                                                                  |
|------------------------------|----------------------------------------------------------------------------------------------------------------|
| `cmd/bd`                     | CLI entry point, Cobra command organization, storage lifecycle management, and actor attribution [cmd/bd/main.go:1-130]() |
| `internal/types`              | Core data types including `Issue`, `Dependency`, and entity references [internal/storage/storage.go:15]() |
| `internal/storage`            | Storage interfaces with role accessors, optimistic concurrency, decorators, and error definitions [internal/storage/storage.go:1-150]() |
| `internal/configfile`         | Workspace configuration and `metadata.json` lifecycle management [internal/configfile/configfile.go:1-123]() |
| `internal/storage/dolt`       | Dolt SQL database implementation, transactions, and query execution [internal/storage/dolt/store.go:1-53]() |
| `internal/doltserver`         | Controls external Dolt SQL server lifecycle, port allocation, and process management [internal/doltserver/doltserver.go:1-45]() |
| `issueops`                   | Public domain API for guarded issue lifecycle operations and error sentinels [internal/storage/storage.go:21-39]() |

**Sources:** [cmd/bd/main.go:1-130](), [internal/storage/storage.go:1-150](), [internal/configfile/configfile.go:1-123](), [internal/storage/dolt/store.go:1-53](), [internal/doltserver/doltserver.go:1-45]()

---

# Page: Data Model and Types

# Data Model and Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/conformance/dependency_editor_contract.go](backend/conformance/dependency_editor_contract.go)
- [backend/conformance/releaser_contract.go](backend/conformance/releaser_contract.go)
- [beads.go](beads.go)
- [cmd/bd/create.go](cmd/bd/create.go)
- [cmd/bd/export_obsidian.go](cmd/bd/export_obsidian.go)
- [cmd/bd/list.go](cmd/bd/list.go)
- [cmd/bd/ready.go](cmd/bd/ready.go)
- [cmd/bd/serve_read_revision_proxied_integration_test.go](cmd/bd/serve_read_revision_proxied_integration_test.go)
- [cmd/bd/serve_reads_parity_integration_test.go](cmd/bd/serve_reads_parity_integration_test.go)
- [cmd/bd/show.go](cmd/bd/show.go)
- [cmd/bd/show_details_json_test.go](cmd/bd/show_details_json_test.go)
- [cmd/bd/show_proxied_server.go](cmd/bd/show_proxied_server.go)
- [cmd/bd/show_unit_helpers.go](cmd/bd/show_unit_helpers.go)
- [cmd/bd/show_unit_helpers_test.go](cmd/bd/show_unit_helpers_test.go)
- [errors_test.go](errors_test.go)
- [internal/beads/beads.go](internal/beads/beads.go)
- [internal/beads/beads_test.go](internal/beads/beads_test.go)
- [internal/storage/dolt/claim_verify.go](internal/storage/dolt/claim_verify.go)
- [internal/storage/dolt/claim_verify_test.go](internal/storage/dolt/claim_verify_test.go)
- [internal/storage/dolt/dependencies_extended_test.go](internal/storage/dolt/dependencies_extended_test.go)
- [internal/storage/dolt/dependency_editor_contract_test.go](internal/storage/dolt/dependency_editor_contract_test.go)
- [internal/storage/dolt/issue_operations_claim_verify_test.go](internal/storage/dolt/issue_operations_claim_verify_test.go)
- [internal/storage/dolt/wisp_infra_dep_test.go](internal/storage/dolt/wisp_infra_dep_test.go)
- [internal/storage/dolt/wisps_cycle_test.go](internal/storage/dolt/wisps_cycle_test.go)
- [internal/storage/domain/db/dependency.go](internal/storage/domain/db/dependency.go)
- [internal/storage/domain/db/issue.go](internal/storage/domain/db/issue.go)
- [internal/storage/domain/db/issue_test.go](internal/storage/domain/db/issue_test.go)
- [internal/storage/domain/dependency.go](internal/storage/domain/dependency.go)
- [internal/storage/domain/issue.go](internal/storage/domain/issue.go)
- [internal/storage/embeddeddolt/dependencies_test.go](internal/storage/embeddeddolt/dependencies_test.go)
- [internal/storage/embeddeddolt/dependency_editor_contract_test.go](internal/storage/embeddeddolt/dependency_editor_contract_test.go)
- [internal/storage/issueops/dependencies.go](internal/storage/issueops/dependencies.go)
- [internal/storage/issueops/dependencies_test.go](internal/storage/issueops/dependencies_test.go)
- [internal/storage/issueops/errors.go](internal/storage/issueops/errors.go)
- [internal/storage/issueops/identity.go](internal/storage/issueops/identity.go)
- [internal/storage/issueops/identity_parity_test.go](internal/storage/issueops/identity_parity_test.go)
- [internal/storage/issueops/public_create.go](internal/storage/issueops/public_create.go)
- [internal/storage/uow/dependency_editor_contract_test.go](internal/storage/uow/dependency_editor_contract_test.go)
- [internal/types/types.go](internal/types/types.go)
- [internal/types/types_test.go](internal/types/types_test.go)
- [internal/ui/styles.go](internal/ui/styles.go)
- [internal/ui/styles_test.go](internal/ui/styles_test.go)
- [internal/validation/bead.go](internal/validation/bead.go)
- [internal/validation/bead_test.go](internal/validation/bead_test.go)
- [internal/validation/issue.go](internal/validation/issue.go)
- [internal/validation/issue_test.go](internal/validation/issue_test.go)
- [issueops/dependencyeditor.go](issueops/dependencyeditor.go)
- [issueops/releaser.go](issueops/releaser.go)

</details>



This page provides a comprehensive technical overview of the core data structures and types used in Beads (`bd`), focusing on the `Issue` struct (`types.Issue`), dependency representation, validation, content hashing, filtering/query interfaces, and the public `issueops`/`backend` extension APIs. These components form the foundation for work item tracking, AI agent coordination, and multi-repo federation.

Sources: [internal/types/types.go:1-2](), [beads.go:1-14]()

---

## The `Issue` Struct

The `Issue` struct is the canonical work item entity, representing everything from bugs to ephemeral agent messages. It is defined in [internal/types/types.go:19-142]().

### Structure Overview

- **Core Identification**
  - `ID` (`string`): Globally unique identifier. [internal/types/types.go:21]()
  - `ContentHash` (`string`): Internal SHA256 hash of canonical content (excluded from JSON); used for merge and sync deduplication. [internal/types/types.go:22]()

- **Issue Content**
  - Textual fields capturing work item details: `Title`, `Description`, `Design`, `AcceptanceCriteria`, and `Notes`. [internal/types/types.go:25-29]()
  - `SpecID` links to external specifications or documents. [internal/types/types.go:30]()

- **Status & Workflow**
  - `Status` (`Status` enum): Lifecycle state (`open`, `in_progress`, `blocked`, `deferred`, `closed`, `pinned`, `hooked`). [internal/types/types.go:33]()
  - `Priority` (`int` 0–4): Numerical priority where 0 denotes highest (P0/critical). [internal/types/types.go:34]()
  - `IssueType` (`IssueType` enum): Work classification (`bug`, `feature`, `task`, `epic`, `molecule`, `gate`). [internal/types/types.go:35]()
  - `IsBlocked` (`bool`): Persisted readiness projection included in journal snapshots. [internal/types/types.go:40]()

- **Assignment**
  - `Assignee` and `Owner`: Identify responsible actors; `Owner` is used for CV attribution (Git author email). [internal/types/types.go:43-44]()
  - `EstimatedMinutes` (`*int`): Effort estimate. [internal/types/types.go:45]()

- **Timestamps & Leasing**
  - Timestamps: `CreatedAt`, `UpdatedAt`, `StartedAt`, `ClosedAt`, `CloseReason`, `ClosedBySession`. [internal/types/types.go:48-54]()
  - Leasing metadata: `LeaseExpiresAt`, `HeartbeatAt`, `LeaseGrantedNode`. [internal/types/types.go:62-72]()

- **Concurrency & Scheduling**
  - `RowVersion` (`int64`): Optimistic concurrency token mapped from the internal `row_lock` column (`json:"-"`). [internal/types/types.go:75-96]()
  - `DueAt` and `DeferUntil`: Scheduled deadlines and visibility gating. [internal/types/types.go:99-100]()

- **External Integration & Metadata**
  - `ExternalRef`, `SourceSystem`, and `Metadata` (`json.RawMessage`). [internal/types/types.go:103-109]()

Sources: [internal/types/types.go:19-142]()

### Diagram: Natural Language to Code Entity Mapping (Issue & Storage)

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NLWorkItem["Work Item / Ticket"]
        NLStorage["Database Table / Store"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        CodeIssue["types.Issue struct\ninternal/types/types.go"]
        CodeRepo["domain.IssueSQLRepository\ninternal/storage/domain/issue.go"]
    end

    NLWorkItem -->|"represented by"| CodeIssue
    NLStorage -->|"accessed via"| CodeRepo
```

Sources: [internal/types/types.go:19-142](), [internal/storage/domain/issue.go:39-104]()

---

## Content Hash Computation

The `ComputeContentHash()` method deterministically assembles substantive, non-transient, and content-defining fields into a SHA256 hash of serialized JSON. This hash is key for merge and sync deduplication across federated copies.

Sources: [internal/storage/domain/db/issue.go:61-63]()

---

## Dependency and Relational Data

Dependencies capture explicit graph relations between issues, modeling blocker and parent-child relationships.

### The `Dependency` Struct

The `Dependency` struct links an issue (`IssueID`) to a target entity (`DependsOnID`) with a typed edge.

- Target columns use a polymorphic design with three separate target ID columns (`depends_on_issue_id`, `depends_on_wisp_id`, `depends_on_external`). [internal/storage/issueops/dependencies.go:24-33]()
- Cross-prefix dependency detection distinguishes external dependencies from local dependencies via `IsExternalDepTarget()`. [internal/storage/issueops/dependencies.go:83-86]()
- Cycle detection and validation are enforced transactionally within the storage layer (`issueops.AddDependencyInTx`). [internal/storage/issueops/dependencies.go:158-159]()

Sources: [internal/storage/issueops/dependencies.go:16-126](), [internal/storage/domain/db/dependency.go:53-110]()

### Diagram: Natural Language to Code Entity Mapping (Dependencies)

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NLBlocking["Blocking Edge / Dependency"]
        NLQuery["Ready Work Search"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        CodeDep["types.Dependency struct\ninternal/storage/issueops/dependencies.go"]
        CodeWorkFilter["types.WorkFilter struct\ninternal/types/types.go"]
    end

    NLBlocking -->|"modeled by"| CodeDep
    NLQuery -->|"filtered by"| CodeWorkFilter
```

Sources: [internal/storage/issueops/dependencies.go:16-33](), [internal/types/types.go:362-382]()

---

## Validation

Validation rules ensure data integrity across CLI input, API requests, and storage mutations, tested thoroughly in [internal/types/types_test.go:12-236]().

| Field | Constraints | Source |
|---|---|---|
| **Title** | Required, non-empty, max 500 chars | [internal/types/types_test.go:32-53]() |
| **Priority** | Integer in range 0 - 4 | [internal/types/types_test.go:55-77]() |
| **Status** | Must be built-in or part of configured custom statuses | [internal/types/types_test.go:238-286]() |
| **IssueType** | Must be known issue type or normalized alias | [internal/types/types_test.go:91-101]() |
| **EstimatedMinutes** | Must be nil or >= 0 | [internal/types/types_test.go:103-114]() |
| **Closed State** | `closed` issues require `ClosedAt`; non-closed must NOT have `ClosedAt` | [internal/types/types_test.go:128-139]() |
| **Ephemeral/NoHistory** | Both flags cannot be set together | [internal/types/types_test.go:179-191]() |

Sources: [internal/types/types_test.go:12-236]()

---

## Extension APIs: `issueops` and `backend`

Beads exposes layered APIs for extending and interacting programmatically with its storage and operational layer.

### Public Extension APIs

- **`beads.Storage`**: Main consumer surface interface for storage operations and transactions [beads.go:33-37]().
- **`issueops` package**: Defines guarded operation roles such as `Reader`, `Lifecycle`, `Claimer`, and `ReadyClaimer`.
- **`backend` package**: Provides out-of-tree storage backend conformance contracts (`backend/conformance/releaser_contract.go`).

Sources: [beads.go:33-141](), [backend/conformance/releaser_contract.go:1-50]()

---

## Summary Diagram: Issue Resolution and Query Flow

```mermaid
sequenceDiagram
    participant CLI as "cmd_bd_list"
    participant Storage as "storage_DoltStorage"
    participant Repo as "domain_IssueSQLRepository"
    participant DB as "Dolt_Database"

    CLI->>Storage: GetReadyWorkWithCounts(ctx, filter)
    Storage->>Repo: GetReadyWork(ctx, filter)
    Repo->>DB: ExecuteSQLSelect(ready_work_query)
    DB-->>Repo: ResultSet
    Repo-->>Storage: SearchCountsPage
    Storage-->>CLI: []IssueWithCounts
```

Sources: [cmd/bd/list.go:187-199](), [internal/storage/domain/issue.go:75-76]()

---

# Page: Dolt Storage Backend

# Dolts Storage Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [beads_cgo.go](beads_cgo.go)
- [beads_nocgo.go](beads_nocgo.go)
- [cmd/bd/doctor/circuit.go](cmd/bd/doctor/circuit.go)
- [cmd/bd/mol_embedded_test.go](cmd/bd/mol_embedded_test.go)
- [cmd/bd/promote_embedded_test.go](cmd/bd/promote_embedded_test.go)
- [cmd/bd/resolve_dolt_server_connection_test.go](cmd/bd/resolve_dolt_server_connection_test.go)
- [cmd/bd/show_current_test.go](cmd/bd/show_current_test.go)
- [cmd/bd/store_factory.go](cmd/bd/store_factory.go)
- [cmd/bd/store_factory_nocgo.go](cmd/bd/store_factory_nocgo.go)
- [cmd/bd/store_factory_test.go](cmd/bd/store_factory_test.go)
- [cmd/bd/where_cgo_test.go](cmd/bd/where_cgo_test.go)
- [internal/doltserver/portsource_invariant_test.go](internal/doltserver/portsource_invariant_test.go)
- [internal/doltserver/portsources_test.go](internal/doltserver/portsources_test.go)
- [internal/doltserver/probe.go](internal/doltserver/probe.go)
- [internal/doltserver/probe_test.go](internal/doltserver/probe_test.go)
- [internal/storage/dolt/circuit.go](internal/storage/dolt/circuit.go)
- [internal/storage/dolt/circuit_test.go](internal/storage/dolt/circuit_test.go)
- [internal/storage/dolt/concurrent_test.go](internal/storage/dolt/concurrent_test.go)
- [internal/storage/dolt/config.go](internal/storage/dolt/config.go)
- [internal/storage/dolt/dependencies.go](internal/storage/dolt/dependencies.go)
- [internal/storage/dolt/dolt_test.go](internal/storage/dolt/dolt_test.go)
- [internal/storage/dolt/ephemeral_routing.go](internal/storage/dolt/ephemeral_routing.go)
- [internal/storage/dolt/errors.go](internal/storage/dolt/errors.go)
- [internal/storage/dolt/errors_test.go](internal/storage/dolt/errors_test.go)
- [internal/storage/dolt/events.go](internal/storage/dolt/events.go)
- [internal/storage/dolt/fsck_test.go](internal/storage/dolt/fsck_test.go)
- [internal/storage/dolt/indeterminate_commit_test.go](internal/storage/dolt/indeterminate_commit_test.go)
- [internal/storage/dolt/initschema_pool_poison_test.go](internal/storage/dolt/initschema_pool_poison_test.go)
- [internal/storage/dolt/issues.go](internal/storage/dolt/issues.go)
- [internal/storage/dolt/labels.go](internal/storage/dolt/labels.go)
- [internal/storage/dolt/open.go](internal/storage/dolt/open.go)
- [internal/storage/dolt/open_test.go](internal/storage/dolt/open_test.go)
- [internal/storage/dolt/portsource_propagation_test.go](internal/storage/dolt/portsource_propagation_test.go)
- [internal/storage/dolt/queries.go](internal/storage/dolt/queries.go)
- [internal/storage/dolt/rename.go](internal/storage/dolt/rename.go)
- [internal/storage/dolt/rename_test.go](internal/storage/dolt/rename_test.go)
- [internal/storage/dolt/retry_test.go](internal/storage/dolt/retry_test.go)
- [internal/storage/dolt/schema.go](internal/storage/dolt/schema.go)
- [internal/storage/dolt/schema_parity_test.go](internal/storage/dolt/schema_parity_test.go)
- [internal/storage/dolt/store_unit_test.go](internal/storage/dolt/store_unit_test.go)
- [internal/storage/dolt/transaction.go](internal/storage/dolt/transaction.go)
- [internal/storage/dolt/wisps.go](internal/storage/dolt/wisps.go)
- [internal/storage/embeddeddolt/cache.go](internal/storage/embeddeddolt/cache.go)
- [internal/storage/embeddeddolt/cache_test.go](internal/storage/embeddeddolt/cache_test.go)
- [internal/storage/embeddeddolt/store.go](internal/storage/embeddeddolt/store.go)
- [internal/storage/embeddeddolt/store_stub.go](internal/storage/embeddeddolt/store_stub.go)
- [internal/storage/embeddeddolt/transaction.go](internal/storage/embeddeddolt/transaction.go)
- [internal/storage/rowid/rowid_test.go](internal/storage/rowid/rowid_test.go)
- [internal/storage/schema/aux_row_id_backfill.go](internal/storage/schema/aux_row_id_backfill.go)
- [internal/storage/schema/aux_row_id_backfill_test.go](internal/storage/schema/aux_row_id_backfill_test.go)
- [internal/storage/schema/content_hash_test.go](internal/storage/schema/content_hash_test.go)
- [internal/storage/schema/cursor_reality_test.go](internal/storage/schema/cursor_reality_test.go)
- [internal/storage/schema/lock_test.go](internal/storage/schema/lock_test.go)
- [internal/storage/schema/migrations/ignored/0009_aux_row_id_rekey_marker.up.sql](internal/storage/schema/migrations/ignored/0009_aux_row_id_rekey_marker.up.sql)
- [internal/storage/schema/schema.go](internal/storage/schema/schema.go)
- [internal/storage/schema/schema_skew_test.go](internal/storage/schema/schema_skew_test.go)
- [internal/storage/schema/schema_test.go](internal/storage/schema/schema_test.go)
- [internal/storage/uow/team_server_integration_test.go](internal/storage/uow/team_server_integration_test.go)
- [internal/storage/uow/team_server_schema.go](internal/storage/uow/team_server_schema.go)
- [internal/storage/uow/team_server_schema_test.go](internal/storage/uow/team_server_schema_test.go)
- [release-gates/be-tqwx-schema-migrations-pool-poison-gate.md](release-gates/be-tqwx-schema-migrations-pool-poison-gate.md)

</details>



## Purpose and Scope

This page details the implementation of Beads's primary storage engine, [Dolt](https://github.com/dolthub/dolt), focusing on the `DoltStore` and `EmbeddedDoltStore` implementations, transaction handling, wisp routing, server lifecycle management, schema migrations, configuration mechanics, and circuit breaker fault tolerance.

---

## DoltStore Implementation and Transactions

Beads interacts with Dolt primarily through the `DoltStore` implementation in `internal/storage/dolt/store.go`, which implements `storage.DoltStorage` and related capability interfaces. 

### Connection Management and Concurrency

To prevent connection pooling issues and working-set staleness in Dolt server mode, operations pin a single connection for the duration of a transaction, ensuring that SQL statements, local configuration changes, and `DOLT_COMMIT` commands execute on the same session state [internal/storage/dolt/transaction.go:158-164]().

### Transaction Management (`doltTransaction`)

Transactions coordinate regular versioned tables and unversioned/ignored wisp tables (`wisps`, `wisp_labels`, `wisp_dependencies`, `wisp_events`, `wisp_comments`). The `doltTransaction` struct implements `storage.Transaction` and routes table operations to either `regularTx` or `ignoredTx` depending on whether the target is a versioned entity or a wisp [internal/storage/dolt/transaction.go:23-51]().

Title: Transaction Routing and Execution
```mermaid
graph TD
  subgraph NaturalLanguageSpace
    N1["LogicalTransaction"]
    N2["VersionedTables"]
    N3["IgnoredWispTables"]
    N4["DoltVersionCommit"]
  end

  subgraph CodeEntitySpace
    C1["doltTransaction\n(internal/storage/dolt/transaction.go)"]
    C2["regularTx\n(internal/storage/dolt/transaction.go)"]
    C3["ignoredTx\n(internal/storage/dolt/transaction.go)"]
    C4["doltAddAndCommit\n(internal/storage/dolt/transaction.go)"]
  end

  N1 --> C1
  C1 -->|RoutesTo| C2
  C1 -->|RoutesTo| C3
  C1 -->|Triggers| C4

  C2 -->|Modifies| N2
  C3 -->|Modifies| N3
  C4 -->|Commits| N4
```

Sources: [internal/storage/dolt/transaction.go:23-147]()

---

## Wisps and Ephemeral Routing

Wisps represent ephemeral or transient issues (such as chat logs, agent scratchpads, or infrastructure markers) that bypass Dolt version history to eliminate bloat. They reside in `dolt_ignored` tables.

- **Routing Logic:** `DoltStore` inspects issue attributes (`Ephemeral`, `NoHistory`, `WispType`, or infrastructure types) to determine whether an issue belongs in the `issues` or `wisps` table [internal/storage/dolt/issues.go:37-40]().
- **Existence Checks:** `isActiveWisp` and `batchWispExists` query the `wisps` table to handle both `-wisp-` ID patterns and explicit custom IDs [internal/storage/dolt/ephemeral_routing.go:44-64](), [internal/storage/dolt/ephemeral_routing.go:138-175]().
- **Promoting Wisps:** `PromoteFromEphemeral` transitions an issue from the `wisps` table to the permanent `issues` table, clearing its ephemeral flag [internal/storage/dolt/ephemeral_routing.go:198-202]().

Sources: [internal/storage/dolt/issues.go:37-40](), [internal/storage/dolt/ephemeral_routing.go:44-175]()

---

## Server Lifecycle Management

Beads manages the Dolt SQL server process lifecycle automatically when running in server mode via the `internal/doltserver` package.

- **Port Allocation:** When no explicit port is configured, the server binds to an ephemeral OS port (`:0`) to avoid collisions, recording the assigned port in `dolt-server.port` and its process ID in `dolt-server.pid`.
- **Shared Server Mode:** Enabled via `BEADS_DOLT_SHARED_SERVER=1` or `dolt.shared-server: true`, allowing multiple local repositories to share a single `dolt sql-server` process on a shared port (default 3308).

Sources: [internal/doltserver/doltserver.go:1-175](), [internal/storage/dolt/store.go:77-132]()

---

## Embedded versus Server Mode

Beads supports two operational storage modes:

| Mode | Implementation Package | Description |
| :--- | :--- | :--- |
| **Embedded Mode** | `internal/storage/embeddeddolt` | Runs Dolt in-process using the embedded Go engine library (requires CGO). Opens short-lived connections per operation to minimize write-lock contention [internal/storage/embeddeddolt/store.go:35-44](). |
| **Server Mode** | `internal/storage/dolt` | Connects to an external or auto-started `dolt sql-server` process via MySQL protocol [internal/storage/dolt/store.go:150-198](). |

### Embedded Open Intents

`EmbeddedDoltStore` uses an `openIntent` classification to control how open-time schema validations and migrations behave:
- `openStrict`: Default behavior; aborts on pending migrations or dirty tables [internal/storage/embeddeddolt/store.go:73-76]().
- `openReadOnlyCommand`: Relaxes migration checks for read-only CLI commands [internal/storage/embeddeddolt/store.go:77-81]().
- `openWorkingSetReconcile`: Relaxes checks during working-set reconciliation commands (e.g., `bd dolt commit`) [internal/storage/embeddeddolt/store.go:82-88]().

Sources: [internal/storage/embeddeddolt/store.go:35-88](), [internal/storage/dolt/store.go:150-198]()

---

## Schema Migrations and Drift Detection

Schema migrations keep the Dolt database structure aligned with the binary's expectations using `schema_migrations` and `ignored_schema_migrations` tracking tables [internal/storage/schema/schema.go:1-50]().

- **Forward Drift (Schema Skew):** Occurs when the database schema version is *ahead* of the binary (`*SchemaSkewError`) [internal/storage/schema/schema.go:85-116]().
- **Backward Drift (Schema Behind):** Occurs when the database is *behind* the binary and opened in read-only mode (`*SchemaBehindError`) [internal/storage/schema/schema.go:169-178]().

Sources: [internal/storage/schema/schema.go:1-180]()

---

## Configfile System and Credentials

Project configuration is maintained in `.beads/metadata.json` via `configfile.Config` [internal/configfile/configfile.go:16-56](). 

- **Gateway Authentication:** During `bd init`, if `BEADS_DOLT_CREDENTIAL_COMMAND` is configured, Beads fetches short-lived gateway tokens and bypasses local schema bootstrapping to integrate with enterprise or hosted database proxy infrastructure [cmd/bd/init.go:37-77]().

Sources: [internal/configfile/configfile.go:16-56](), [cmd/bd/init.go:37-155]()

---

## Circuit Breakers and Fault Tolerance

To prevent cascading failures during transient Dolt outages, `DoltStore` incorporates circuit breaker wrappers around write operations (`withCircuitWrite`) and exponential backoff retry logic (`withRetryTx`) [internal/storage/dolt/transaction.go:1-105](). If connection errors spike, the circuit breaker opens to fail fast until recovery.

Sources: [internal/storage/dolt/queries.go:61-76](), [internal/storage/dolt/transaction.go:1-147]()

---

## Architecture Summary

Title: Storage Backend Component Architecture
```mermaid
graph LR
  subgraph NaturalLanguageSpace
    NL1["ClientCLICommand"]
    NL2["TransactionGuard"]
    NL3["WispRoutingPlane"]
    NL4["SchemaMigrationRunner"]
  end

  subgraph CodeEntitySpace
    CE1["DoltStore\n(internal/storage/dolt/store.go)"]
    CE2["EmbeddedDoltStore\n(internal/storage/embeddeddolt/store.go)"]
    CE3["doltTransaction\n(internal/storage/dolt/transaction.go)"]
    CE4["schema package\n(internal/storage/schema/schema.go)"]
  end

  NL1 --> CE1
  NL1 --> CE2
  CE1 --> CE3
  CE2 --> CE4
  CE3 --> CE4
```

Sources: [internal/storage/dolt/store.go:150-198](), [internal/storage/embeddeddolt/store.go:35-88](), [internal/storage/dolt/transaction.go:23-147](), [internal/storage/dolt/issues.go:23-66](), [internal/storage/schema/schema.go:1-180]()

---

# Page: Multi-Repo Routing and Federation

# Multi-Repo Routing and Federation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/bd/compact_test.go](cmd/bd/compact_test.go)
- [cmd/bd/create_form.go](cmd/bd/create_form.go)
- [cmd/bd/create_form_test.go](cmd/bd/create_form_test.go)
- [cmd/bd/create_routing_test.go](cmd/bd/create_routing_test.go)
- [cmd/bd/doctor/role.go](cmd/bd/doctor/role.go)
- [cmd/bd/doctor/role_test.go](cmd/bd/doctor/role_test.go)
- [cmd/bd/doctor/suppress.go](cmd/bd/doctor/suppress.go)
- [cmd/bd/doctor/suppress_test.go](cmd/bd/doctor/suppress_test.go)
- [cmd/bd/federation.go](cmd/bd/federation.go)
- [cmd/bd/federation_nocgo.go](cmd/bd/federation_nocgo.go)
- [cmd/bd/find_duplicates.go](cmd/bd/find_duplicates.go)
- [cmd/bd/sync_remote.go](cmd/bd/sync_remote.go)
- [cmd/bd/sync_remote_test.go](cmd/bd/sync_remote_test.go)
- [cmd/bd/todo.go](cmd/bd/todo.go)
- [cmd/bd/utils_unit_test.go](cmd/bd/utils_unit_test.go)
- [cmd/bd/worktree_cmd.go](cmd/bd/worktree_cmd.go)
- [cmd/bd/worktree_cmd_test.go](cmd/bd/worktree_cmd_test.go)
- [cmd/bd/worktree_test.go](cmd/bd/worktree_test.go)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/beads/context.go](internal/beads/context.go)
- [internal/beads/context_test.go](internal/beads/context_test.go)
- [internal/compact/compactor.go](internal/compact/compactor.go)
- [internal/compact/compactor_unit_test.go](internal/compact/compactor_unit_test.go)
- [internal/compact/git.go](internal/compact/git.go)
- [internal/compact/git_test.go](internal/compact/git_test.go)
- [internal/compact/haiku.go](internal/compact/haiku.go)
- [internal/compact/haiku_test.go](internal/compact/haiku_test.go)
- [internal/git/gitdir.go](internal/git/gitdir.go)
- [internal/git/jujutsu_test.go](internal/git/jujutsu_test.go)
- [internal/routing/routing.go](internal/routing/routing.go)
- [internal/routing/routing_test.go](internal/routing/routing_test.go)
- [internal/storage/dolt/cli_transfer_timeout_test.go](internal/storage/dolt/cli_transfer_timeout_test.go)
- [internal/storage/dolt/compact.go](internal/storage/dolt/compact.go)
- [internal/storage/dolt/credentials.go](internal/storage/dolt/credentials.go)
- [internal/storage/dolt/credentials_test.go](internal/storage/dolt/credentials_test.go)
- [internal/storage/dolt/federation.go](internal/storage/dolt/federation.go)
- [internal/storage/dolt/federation_test.go](internal/storage/dolt/federation_test.go)
- [internal/storage/dolt/git_remote_shared_server_test.go](internal/storage/dolt/git_remote_shared_server_test.go)
- [internal/storage/dolt/git_remote_test.go](internal/storage/dolt/git_remote_test.go)
- [internal/storage/dolt/lease_test.go](internal/storage/dolt/lease_test.go)
- [internal/storage/dolt/schema_migration_dirty_test.go](internal/storage/dolt/schema_migration_dirty_test.go)
- [internal/storage/dolt/schema_version_test.go](internal/storage/dolt/schema_version_test.go)
- [internal/storage/issueops/update_test.go](internal/storage/issueops/update_test.go)
- [internal/storage/versioned.go](internal/storage/versioned.go)
- [internal/testutil/testdoltcommon.go](internal/testutil/testdoltcommon.go)
- [release-gates/be-39ss-cloud-auth-routing-test-speedup-gate.md](release-gates/be-39ss-cloud-auth-routing-test-speedup-gate.md)
- [release-gates/be-al8j-dolt-sql-argv-e2big-gate.md](release-gates/be-al8j-dolt-sql-argv-e2big-gate.md)
- [scripts/test-git-remote.sh](scripts/test-git-remote.sh)

</details>



Beads supports multi-repository workflows through an integrated mechanism involving directory discovery, prefix-based routing, and a peer-to-peer federation protocol. This enables multiple distinct Git repositories, called "towns" and "rigs," to interoperate within a unified issue-tracking system. The core components enabling this are `FindDatabasePath`, the `routes.jsonl` routing table, and `RoutedStorage`, together with federation features in the Dolt storage backend.

---

## Database Path Resolution

### Overview

The `FindDatabasePath` function is central to determining which Dolt database should back any given `bd` command invocation. This functionality allows Beads to seamlessly support multi-repositories by resolving the correct data source dynamically depending on the current directory and project setup.

### Mechanism

- **Discovery Process:** Starting from the current directory, `FindDatabasePath` walks upward searching for a `.beads/` directory, which denotes the root of a Beads project workspace. If found, it returns the absolute path to that directory's embedded Dolt database, typically `.beads/dolt` [internal/git/gitdir.go:96-102]().
- **Redirect Files:** Beads supports redirect files inside the `.beads/` directory. These allow rigs—local repositories having their own source but sharing a backend with a town—to redirect their database path to another `.beads` directory, enabling data sharing while preserving separate working trees [internal/git/gitdir.go:104-119]().
- **Worktree Awareness:** The system detects if the current directory is a Git worktree through `IsWorktree()`, which compares Git directory paths (`--git-dir` vs `--git-common-dir`) to determine if it is a linked worktree or a main repo [internal/git/gitdir.go:195-201]().
- **Canonical Git Paths:** Beads uses Git commands (`git rev-parse --git-common-dir`) via `GetGitCommonDir()` to get the common repository directory path used for hooks, refs, and worktree registrations [internal/git/gitdir.go:104-119]().

### Database Path Resolution Flow Diagram

```mermaid
graph TD
    CWD["CurrentWorkingdirectory"] --> FDP["beads.FindDatabasePath"]
    FDP --> BeadsDir["LocateBeadsDir"]
    BeadsDir --> ResolveRedir["beads.ResolveRedirect"]
    ResolveRedir --> Meta["CaptureSourceDoltDatabase"]
    ResolveRedir --> Follow["beads.FollowRedirect"]
    Follow -- "redirect exists" --> RedirectTarget["RedirectToSharedBeadsTarget"]
    Follow -- "no redirect" --> LocalBeadsDir["UseLocalBeadsDirectory"]
    RedirectTarget --> Validate["VerifyTargetContainsBeadsFiles"]
    LocalBeadsDir --> WorktreeCheck["git.GetGitCommonDir"]
    WorktreeCheck --> DbPath["ResolveCanonicalDatabasePath"]
```

Sources:
- [internal/git/gitdir.go:96-119]()
- [internal/git/gitdir.go:195-201]()

---

## Prefix-Based Routing of Issue IDs

### Overview

Beads implements sophisticated prefix-based routing to support multiple repository towns. Each issue ID contains a prefix that identifies the town responsible for hosting that issue. The routing system uses the `routes.jsonl` configuration and dynamic code logic to forward queries for a given prefixed issue ID to the correct repository backend.

### Routing Resolution

- When resolving an issue ID with a prefix (for example, `hr-8wn.1`), Beads queries the routing table loaded from the `routes.jsonl` JSON Lines file. This file maps town prefixes (e.g., `"hr-"`) to filesystem paths or database names for their Dolt stores [internal/routing/routing_test.go:15-87]().
- Lookup functions are split between read-only and mutation operations, opening routed backends appropriately to allow changes to commit back to the correct repository [internal/routing/routing_test.go:138-237]().

### Routing Lookup Flow Diagram

```mermaid
graph LR
    UserReq["UserRequestsIssueID"] -->|Try local lookup| LocalStore["LocalDoltStore"]
    LocalStore -- "Not Found" --> PrefixRoute["LookupRoutesJsonlForPrefix"]
    PrefixRoute -- "Found" --> ExternalStore["OpenRoutedStoreTargetRepo"]
    PrefixRoute -- "Not Found" --> AutoRoute["TryAutoRoutingForeignContributors"]
    AutoRoute -- "Not Found" --> ErrNotFound["ReturnStorageErrNotFound"]
```

Sources:
- [internal/routing/routing_test.go:15-87]()
- [internal/routing/routing_test.go:138-237]()

---

## Peer-to-Peer Federation Sync Protocol

### Overview

To aid multi-repository collaboration without centralized servers, Beads uses Dolt's built-in Git-based version control features in a peer-to-peer federation model. Each `DoltStore` supports pushing and pulling changes from configured peer remotes ("towns" or "rigs"). This replication is performed via either direct SQL procedure calls or fallback CLI commands and includes handling merge conflicts and credentials securely.

### Federated Storage APIs

- The `DoltStore` struct implements federation methods such as `PushTo(ctx, peer)` and `PullFrom(ctx, peer)` to synchronize with peers [internal/storage/dolt/federation.go:36-77]().
- **PushTo:** Delegates to `pushRefToPeer`. For git-protocol remotes, uses the Dolt CLI subprocess as a fallback to avoid socket timeouts, injecting credentials into environment variables transparently [internal/storage/dolt/federation.go:42-63]().
- **PullFrom:** Ensures auto-commit of any local pending changes before pulling, and triggers `finishPeerPull` and `recomputeBlockedAfterPull` upon success [internal/storage/dolt/federation.go:79-168]().

### Merge Conflict Handling

- Conflicts surfaced during `PullFrom` are detected via explicit `MergeConflictsError` or by inspecting Dolt's conflict tables in `peerPullOutcome` [internal/storage/dolt/federation.go:140-154]().
- When a non-conflicted pull completes, `finishPeerPull` triggers recomputation of transitive `is_blocked` states [internal/storage/dolt/federation.go:160-168]().

### Secure Credential Management

- Credentials for peer remotes are encrypted with AES-GCM and stored via `initCredentialKey` [internal/storage/dolt/credentials.go:53-108]() and `encryptWithKey` / `decryptWithKey` [internal/storage/dolt/credentials.go:198-206]().
- During CLI-based Dolt transfer commands, credentials are injected via environment variables (`DOLT_REMOTE_USER`, `DOLT_REMOTE_PASSWORD`) along with checksum settings like `AWS_RESPONSE_CHECKSUM_VALIDATION` [internal/storage/dolt/credentials_test.go:45-70]().

### Federation Sync Sequence Diagram

```mermaid
sequenceDiagram
    participant Store as DoltStoreLocal
    participant Peer as RemotePeerTownOrRig
    participant CLI as DoltCliSubprocess

    Store->>Store: ensureCredentialKey
    Store->>Store: withPeerCredentials
    Store->>CLI: prepareDoltCLITransferCommand
    Note over CLI: Inject DOLT_REMOTE_USER and PASSWORD env vars
    CLI->>Peer: ExecuteDoltPushPullFetch
    Peer-->>CLI: DataTransferredOverNetwork
    CLI-->>Store: ExitStatusAndErrors
    Store->>Store: peerPullOutcomeDetectsConflicts
    alt no conflict
        Store->>Store: finishPeerPull
        Store->>Store: recomputeBlockedAfterPull
    else conflict
        Store-->>User: NotifyConflictsForManualResolution
    end
```

Sources:
- [internal/storage/dolt/federation.go:36-168]()
- [internal/storage/dolt/credentials.go:53-108]()
- [internal/storage/dolt/credentials.go:198-206]()
- [internal/storage/dolt/credentials_test.go:45-70]()

---

## Summary Diagrams Bridging Concepts to Code Entities

### Database Discovery and Routing

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        DISC["DatabaseDiscovery"]
        REDIR["BackendRedirectResolution"]
        ROUTE["PrefixBasedRouting"]
    end

    subgraph "CodeEntitySpace"
        FINDDB["git.GetGitCommonDir"]
        RESREDIR["git.GetGitDir"]
        ROUTE_ISSUE["routing.DetermineTargetRepo"]
        PREFIX_ROUTE["routing.DetectUserRole"]
    end

    DISC --> FINDDB
    DISC --> RESREDIR
    REDIR --> RESREDIR
    ROUTE --> ROUTE_ISSUE
    ROUTE --> PREFIX_ROUTE
```

Sources:
- [internal/git/gitdir.go:96-119]()
- [internal/routing/routing_test.go:15-87]()

### Federation Sync and Credential Management

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        SYNC["PeerSynchronization"]
        AUTH["CredentialEncryptionAndInjection"]
        CLI_SUB["DoltCliSubprocessProxy"]
    end

    subgraph "CodeEntitySpace"
        PULL["DoltStore.PullFrom"]
        PUSH["DoltStore.PushTo"]
        ENC["encryptWithKey"]
        INIT_KEY["DoltStore.initCredentialKey"]
        CLI_CMD["prepareDoltCLITransferCommand"]
    end

    SYNC --> PULL
    SYNC --> PUSH
    AUTH --> ENC
    AUTH --> INIT_KEY
    CLI_SUB --> CLI_CMD
```

Sources:
- [internal/storage/dolt/federation.go:36-77]()
- [internal/storage/dolt/credentials.go:53-108]()
- [internal/storage/dolt/credentials.go:198-206]()
- [internal/storage/dolt/credentials_test.go:72-101]()

---

# Page: RPC and Daemon Layer

# RPC and Daemon Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/proxied-local-smoke.yml](.github/workflows/proxied-local-smoke.yml)
- [cmd/bd/close_proxied_integration_test.go](cmd/bd/close_proxied_integration_test.go)
- [cmd/bd/close_proxied_server.go](cmd/bd/close_proxied_server.go)
- [cmd/bd/db_proxy_child.go](cmd/bd/db_proxy_child.go)
- [cmd/bd/dolt_worktree_remote_test.go](cmd/bd/dolt_worktree_remote_test.go)
- [cmd/bd/fs_adapters.go](cmd/bd/fs_adapters.go)
- [cmd/bd/init_proxied_server.go](cmd/bd/init_proxied_server.go)
- [cmd/bd/init_proxied_server_test.go](cmd/bd/init_proxied_server_test.go)
- [cmd/bd/init_templates.go](cmd/bd/init_templates.go)
- [cmd/bd/proxied_local_helpers_test.go](cmd/bd/proxied_local_helpers_test.go)
- [cmd/bd/proxied_local_lifecycle_linux_test.go](cmd/bd/proxied_local_lifecycle_linux_test.go)
- [cmd/bd/proxied_local_listener_policy_linux_test.go](cmd/bd/proxied_local_listener_policy_linux_test.go)
- [cmd/bd/proxied_server.go](cmd/bd/proxied_server.go)
- [cmd/bd/proxied_server_test.go](cmd/bd/proxied_server_test.go)
- [cmd/bd/reopen_proxied_integration_test.go](cmd/bd/reopen_proxied_integration_test.go)
- [cmd/bd/reopen_proxied_server.go](cmd/bd/reopen_proxied_server.go)
- [cmd/bd/serve_server_mode_integration_test.go](cmd/bd/serve_server_mode_integration_test.go)
- [cmd/bd/uow_factory.go](cmd/bd/uow_factory.go)
- [cmd/bd/uow_factory_server_mode_test.go](cmd/bd/uow_factory_server_mode_test.go)
- [cmd/bd/uow_factory_test.go](cmd/bd/uow_factory_test.go)
- [cmd/bd/update_close_policy_proxied_integration_test.go](cmd/bd/update_close_policy_proxied_integration_test.go)
- [cmd/bd/update_multi_id_exit_test.go](cmd/bd/update_multi_id_exit_test.go)
- [cmd/bd/update_proxied_integration_test.go](cmd/bd/update_proxied_integration_test.go)
- [cmd/bd/update_proxied_server.go](cmd/bd/update_proxied_server.go)
- [cmd/bd/update_proxied_server_test.go](cmd/bd/update_proxied_server_test.go)
- [internal/configfile/proxied_server_client_info.go](internal/configfile/proxied_server_client_info.go)
- [internal/storage/dbproxy/pidfile/pidfile.go](internal/storage/dbproxy/pidfile/pidfile.go)
- [internal/storage/dbproxy/pidfile/pidfile_test.go](internal/storage/dbproxy/pidfile/pidfile_test.go)
- [internal/storage/dbproxy/proxy/endpoint.go](internal/storage/dbproxy/proxy/endpoint.go)
- [internal/storage/dbproxy/proxy/endpoint_mismatch_test.go](internal/storage/dbproxy/proxy/endpoint_mismatch_test.go)
- [internal/storage/dbproxy/proxy/endpoint_unix.go](internal/storage/dbproxy/proxy/endpoint_unix.go)
- [internal/storage/dbproxy/proxy/endpoint_windows.go](internal/storage/dbproxy/proxy/endpoint_windows.go)
- [internal/storage/dbproxy/proxy/server.go](internal/storage/dbproxy/proxy/server.go)
- [internal/storage/dbproxy/proxy/server_epoch_internal_test.go](internal/storage/dbproxy/proxy/server_epoch_internal_test.go)
- [internal/storage/dbproxy/proxy/server_test.go](internal/storage/dbproxy/proxy/server_test.go)
- [internal/storage/dbproxy/proxy/shutdown.go](internal/storage/dbproxy/proxy/shutdown.go)
- [internal/storage/dolt/socket_fallback_test.go](internal/storage/dolt/socket_fallback_test.go)
- [internal/storage/domain/beads.go](internal/storage/domain/beads.go)
- [internal/storage/domain/db/ddl.go](internal/storage/domain/db/ddl.go)
- [internal/storage/domain/db/issue_mergeops_test.go](internal/storage/domain/db/issue_mergeops_test.go)
- [internal/storage/domain/fs/beads.go](internal/storage/domain/fs/beads.go)
- [internal/storage/domain/fs/beads_test.go](internal/storage/domain/fs/beads_test.go)
- [internal/storage/domain/fs/suite_test.go](internal/storage/domain/fs/suite_test.go)
- [internal/storage/embeddeddolt/update_mergeops_test.go](internal/storage/embeddeddolt/update_mergeops_test.go)
- [internal/storage/fs/provider.go](internal/storage/fs/provider.go)
- [internal/storage/schema/converged.go](internal/storage/schema/converged.go)
- [internal/storage/schema/converged_test.go](internal/storage/schema/converged_test.go)
- [internal/storage/schema/lock.go](internal/storage/schema/lock.go)
- [internal/storage/uow/dolt_sql_provider.go](internal/storage/uow/dolt_sql_provider.go)
- [internal/storage/uow/dolt_sql_provider_lock_test.go](internal/storage/uow/dolt_sql_provider_lock_test.go)
- [internal/storage/uow/doltserver_provider.go](internal/storage/uow/doltserver_provider.go)
- [internal/storage/uow/doltserver_provider_test.go](internal/storage/uow/doltserver_provider_test.go)
- [internal/storage/uow/errors.go](internal/storage/uow/errors.go)
- [internal/storage/uow/external_doltserver_provider.go](internal/storage/uow/external_doltserver_provider.go)
- [internal/storage/uow/external_doltserver_provider_test.go](internal/storage/uow/external_doltserver_provider_test.go)
- [internal/storage/uow/notifying_parity_test.go](internal/storage/uow/notifying_parity_test.go)
- [internal/storage/uow/version_reconcile_integration_test.go](internal/storage/uow/version_reconcile_integration_test.go)

</details>



This page details the internal RPC and database proxy architecture that Beads (`bd`) employs to mediate between CLI commands and the Dolt backend. It covers the background daemon process (`db-proxy-child`), the Unit of Work (`UOW`) transactional concurrency provider, proxied command execution variants, and synchronization primitives.

---

## Layer Purpose and Scope

- **Background Daemon (`db-proxy-child`):** A long-lived child process managing a local TCP proxy that fronts the Dolt SQL server backend. It handles process spawning, idle timeouts, ephemeral port allocation, and connection multiplexing [cmd/bd/db_proxy_child.go:34-78]().
- **Unit of Work (UOW) Concurrency Layer:** Provides transactional database sessions with connection pinning, query execution, and session management via `doltSQLProvider` and `doltServerTx` [internal/storage/uow/dolt_sql_provider.go:30-52,146-167]().
- **Proxied Command Seams:** CLI operations such as updates and closures delegate to specialized proxied handlers that obtain issue lifecycle interfaces from the active UOW provider [cmd/bd/update_proxied_server.go:72-81](), [cmd/bd/close_proxied_server.go:206-215]().

Sources: [cmd/bd/db_proxy_child.go:34-78](), [internal/storage/uow/dolt_sql_provider.go:30-52,146-167](), [cmd/bd/update_proxied_server.go:72-81](), [cmd/bd/close_proxied_server.go:206-215]()

---

## Architecture Overview and Code Entity Mapping

Beads separates the CLI invocation from the database storage engine by introducing a background proxy daemon (`db-proxy-child`) and transactional UOW providers. 

### Data Flow and Code Entity Mapping

The following diagram bridges natural language system concepts to their concrete Go code entities across the CLI, UOW factory, proxy daemon, and storage layers:

```mermaid
graph TD
  subgraph CLI["CLI Command Execution"]
    A["bd update" --> B["cmd/bd/update_proxied_server.go:runUpdateProxiedServer()"]]
    C["bd init" --> D["cmd/bd/init_proxied_server.go:runInitProxiedServer()"]]
  end

  subgraph Factory["UOW & Binary Factory"]
    D --> E["cmd/bd/uow_factory.go:resolveAndProbeDolt()"]
    E --> F["cmd/bd/uow_factory.go:sqlServerUOWTopology"]
    F --> G["internal/storage/uow/doltserver_provider.go:NewDoltServerUOWProvider()"]
  end

  subgraph Daemon["Proxy Daemon Process"]
    G --> H["cmd/bd/db_proxy_child.go:dbProxyChildCmd"]
    H --> I["cmd/bd/db_proxy_child.go:newDatabaseServer()"]
  end

  subgraph Storage["Transactional UOW Layer"]
    G --> J["internal/storage/uow/dolt_sql_provider.go:doltSQLProvider"]
    J --> K["internal/storage/uow/dolt_sql_provider.go:BeginTx()"]
    K --> L["internal/storage/uow/dolt_sql_provider.go:doltServerTx"]
  end

  B --> J
```

Sources: [cmd/bd/update_proxied_server.go:18-68](), [cmd/bd/init_proxied_server.go:51-83](), [cmd/bd/uow_factory.go:66-113,125-138](), [internal/storage/uow/doltserver_provider.go:16-31](), [cmd/bd/db_proxy_child.go:34-90](), [internal/storage/uow/dolt_sql_provider.go:30-52,146-167]()

---

## Background Daemon (`db-proxy-child`)

The `db-proxy-child` command runs a long-lived per-root TCP proxy [cmd/bd/db_proxy_child.go:37-39](). It is spawned via fork+exec by the parent `bd` process and manages the underlying database server [cmd/bd/db_proxy_child.go:38]().

### Implementation Details

- **Backend Validation:** Validates the backend type (such as `proxy.BackendLocalServer` or `proxy.BackendExternal`) using `backend.Validate()` [cmd/bd/db_proxy_child.go:45-48]().
- **Server Initialization:** Constructs the database server instance via `newDatabaseServer()`, which dispatches to `server.NewDoltServer()` or `server.NewExternalDoltServer()` [cmd/bd/db_proxy_child.go:80-90]().
- **Proxy Server Loop:** Wraps the database server in a `proxy.ProxyServer` instance configured with root directory, port, idle timeout, and stop epoch parameters, running via `ListenAndServe()` [cmd/bd/db_proxy_child.go:63-75]().
- **Configuration Management:** Configuration files and settings are validated and ensured via `ensureProxiedServerConfig()` and `validateProxiedServerConfig()` [cmd/bd/proxied_server.go:108-116,185-201]().

Sources: [cmd/bd/db_proxy_child.go:34-90](), [cmd/bd/proxied_server.go:108-116,185-201]()

---

## Unit of Work (UOW) and Transaction Architecture

The UOW layer abstracts raw SQL connections into transactional units with automatic connection pinning and lifecycle management.

### Core Structures and Methods

- **`doltSQLProvider`:** Implements `UnitOfWorkProvider`, `TxProvider`, and `storage.EventsJournalConfigurer` [internal/storage/uow/dolt_sql_provider.go:30-52,128-131](). It tracks branch configurations, active database handles, endpoint strings, team-server flags, and event journal status [internal/storage/uow/dolt_sql_provider.go:30-52]().
- **Transaction Begin (`BeginTx`):** Pins a single connection from the underlying `sql.DB` pool, executes `START TRANSACTION;`, and binds an event journal scope if enabled, returning a `doltServerTx` wrapper [internal/storage/uow/dolt_sql_provider.go:146-167]().
- **Managed vs. External Provisioning:** `NewDoltServerUOWProvider` sets up directories, retrieves proxy server endpoints via `proxy.GetCreateDatabaseProxyServerEndpoint()`, and opens schema connections [internal/storage/uow/doltserver_provider.go:16-75]().

### UOW Construction and Transaction Code Mapping

```mermaid
graph LR
  subgraph Factory["UOW Factory Space"]
    TP["cmd/bd/uow_factory.go:sqlServerUOWTopology"] --> NDP["internal/storage/uow/doltserver_provider.go:NewDoltServerUOWProvider()"]
  end

  subgraph Provider["Provider Domain Space"]
    NDP --> DSP["internal/storage/uow/dolt_sql_provider.go:doltSQLProvider.NewUOW()"]
    DSP --> BTX["internal/storage/uow/dolt_sql_provider.go:BeginTx()"]
  end

  subgraph Transaction["Transactional State Space"]
    BTX --> DST["internal/storage/uow/dolt_sql_provider.go:doltServerTx"]
    DST --> SQ["Database Connection sql.Conn & START TRANSACTION"]
  end
```

Sources: [cmd/bd/uow_factory.go:125-138](), [internal/storage/uow/doltserver_provider.go:16-75](), [internal/storage/uow/dolt_sql_provider.go:30-52,133-167]()

---

## Proxied Command Variants & Lifecycle Seams

Certain CLI operations provide dedicated proxied variants that interface directly with the UOW provider's issue lifecycle and batch closer capabilities rather than executing standalone local logic.

### Proxied Update and Close Handlers

- **Proxied Issue Lifecycle Resolution:** `proxiedIssueLifecycle()` retrieves an `issueops.Lifecycle` reader/writer from the initialized `uowProvider` [cmd/bd/update_proxied_server.go:72-81]().
- **Batch Closure:** `runCloseProxiedServer()` resolves closure reasons and uses `proxiedBatchCloser()` to execute `CloseBatch()` in a single transactional request [cmd/bd/close_proxied_server.go:72-120,206-215]().

Sources: [cmd/bd/update_proxied_server.go:72-81](), [cmd/bd/close_proxied_server.go:72-120,206-215]()

---

## Concurrency, Locking, and Schema Migration

Database schema initialization and concurrent access are regulated through database-scoped locking and bootstrap capabilities.

### Migration Locking and Fresh Bootstrap

- **Named Locks:** `MigrationLockName()` generates a localized, length-bounded advisory lock key (`bd_schema_init:<databaseName>`) for Dolt/MySQL synchronization [internal/storage/schema/lock.go:43-52]().
- **Fresh Bootstrap Heal Capability:** `CaptureFreshBootstrapHealCapability()` verifies pristine state (`dolt_log` count of 1, empty `dolt_status`) and returns a one-shot authorization token (`FreshBootstrapHealCapability`) to safely handle interrupted database initializations [internal/storage/schema/lock.go:88-149]().

Sources: [internal/storage/schema/lock.go:43-52,88-149]()

---

# Page: HTTP API and `bd serve`

# HTTP API and `bd serve`

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/conformance/audit_dependencies_readiness.go](backend/conformance/audit_dependencies_readiness.go)
- [cmd/bd/list_footer_counts_test.go](cmd/bd/list_footer_counts_test.go)
- [cmd/bd/list_helpers_test.go](cmd/bd/list_helpers_test.go)
- [cmd/bd/list_proxied_server.go](cmd/bd/list_proxied_server.go)
- [cmd/bd/list_show_filter_modes.go](cmd/bd/list_show_filter_modes.go)
- [cmd/bd/list_tree.go](cmd/bd/list_tree.go)
- [cmd/bd/serve.go](cmd/bd/serve.go)
- [cmd/bd/serve_proxied_integration_test.go](cmd/bd/serve_proxied_integration_test.go)
- [cmd/bd/serve_source_test.go](cmd/bd/serve_source_test.go)
- [cmd/bd/serve_store_identity_test.go](cmd/bd/serve_store_identity_test.go)
- [internal/httpapi/apigen/types.gen.go](internal/httpapi/apigen/types.gen.go)
- [internal/httpapi/claim.go](internal/httpapi/claim.go)
- [internal/httpapi/doc.go](internal/httpapi/doc.go)
- [internal/httpapi/problem.go](internal/httpapi/problem.go)
- [internal/httpapi/reads.go](internal/httpapi/reads.go)
- [internal/httpapi/reads_test.go](internal/httpapi/reads_test.go)
- [internal/httpapi/roles_test.go](internal/httpapi/roles_test.go)
- [internal/httpapi/routes.go](internal/httpapi/routes.go)
- [internal/httpapi/server.go](internal/httpapi/server.go)
- [internal/httpapi/server_test.go](internal/httpapi/server_test.go)
- [internal/httpapi/spec/openapi.v0.yaml](internal/httpapi/spec/openapi.v0.yaml)
- [internal/httpapi/spec_parity_test.go](internal/httpapi/spec_parity_test.go)
- [internal/workapi/list.go](internal/workapi/list.go)
- [internal/workapi/list_golden_test.go](internal/workapi/list_golden_test.go)
- [internal/workapi/list_pinned_test.go](internal/workapi/list_pinned_test.go)
- [internal/workapi/list_ready_status_test.go](internal/workapi/list_ready_status_test.go)
- [internal/workapi/ready.go](internal/workapi/ready.go)
- [internal/workapi/sort.go](internal/workapi/sort.go)
- [internal/workapi/testdata/list_filter_golden.json](internal/workapi/testdata/list_filter_golden.json)
- [issueops/reader.go](issueops/reader.go)
- [issueops/reader_ready_scope.go](issueops/reader_ready_scope.go)

</details>



The `internal/httpapi` package provides a loopback HTTP server (`bd serve`) that exposes the core work contract of Beads over an OpenAPI-specified REST interface [internal/httpapi/spec/openapi.v0.yaml:1-26](). It is designed for automation clients, CI/CD pipelines, and AI agent rigs that would otherwise incur the latency and overhead of forking a `bd` subprocess per command [cmd/bd/serve.go:60-61]().

---

## 1. Spec-First Architecture and Code Generation

The system follows a strict **spec-first** design model [internal/httpapi/spec/openapi.v0.yaml:17](). The single source of truth for the wire contract is the hand-written OpenAPI v3.0.3 specification located at `internal/httpapi/spec/openapi.v0.yaml` [internal/httpapi/spec/openapi.v0.yaml:1-5](). 

Go types, request envelopes, and parameter bindings under `internal/httpapi/apigen` are automatically generated from this document using `oapi-codegen` via `make api-gen` [internal/httpapi/spec/openapi.v0.yaml:4](). Hand-writing wire structs is strictly prohibited to avoid drift between documentation and implementation. Compile-time assertions in `internal/httpapi/pinning.go` guard against generated type flattening or composition corruption [internal/httpapi/spec/openapi.v0.yaml:7-16]().

```mermaid
graph TD
    Spec[""OpenAPI Spec<br/>internal/httpapi/spec/openapi.v0.yaml""] -->|make api-gen| Codegen[""oapi-codegen v2.6.0""]
    Codegen --> Types[""Generated Go Types<br/>internal/httpapi/apigen/types.gen.go""]
    Types --> Server[""HTTP Handler Logic<br/>internal/httpapi/server.go""]
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Sources: [internal/httpapi/spec/openapi.v0.yaml:1-17](), [internal/httpapi/apigen/types.gen.go:1-14]()

---

## 2. The `bd serve` Command and Server Lifecycle

The `bd serve` command runs an HTTP server bound to loopback by default (`127.0.0.1:0` for an ephemeral port, or an operator-specified address) [cmd/bd/serve.go:57-68](). 

### Operational Envelopes and Limits
To protect the local workspace from resource exhaustion, `internal/httpapi/server.go` enforces strict concurrency and timing bounds [internal/httpapi/server.go:39-110]():
* **`maxInflight = 16`**: Limits handlers that touch the database via a request-wide concurrency semaphore. Because every unit of work pins one SQL/Dolt connection, this also caps steady-state database connection counts [internal/httpapi/server.go:46-50]().
* **`maxConns = 64`**: Bounds accepted TCP connections at the transport layer using `golang.org/x/net/netutil` to prevent socket starvation [internal/httpapi/server.go:51-55]().
* **`requestDeadline = 60s`**: Whole-request backstop covering semaphore acquisition, unit-of-work execution, and query processing [internal/httpapi/server.go:63]().
* **`writeStallTimeout = 30s`**: Binds stalled writes by rolling forward a deadline before every chunk, preventing slow clients from pinning database slots indefinitely [internal/httpapi/server.go:92-101]().

### Authentication and Security Posture
* **Bearer Tokens**: Optional and disabled by default on loopback [cmd/bd/serve.go:88-90](). When configured via `--auth-token-file` (or `BEADS_SERVE_TOKEN_FILE`), all endpoints except `GET /healthz` require an `Authorization: Bearer <token>` header [cmd/bd/serve.go:34-47,88-91](). The token file is dynamically re-read to support zero-downtime rotation [cmd/bd/serve.go:91-98]().
* **Non-Loopback Binding**: Binding to external interfaces via `--allow-non-loopback` strictly requires authentication unless `--insecure-no-auth` is explicitly passed [cmd/bd/serve.go:104-107]().
* **Host Header Rebinding Defense**: Incoming requests are validated against a strict allowlist of loopback names and configured `--allowed-host` flags [cmd/bd/serve.go:109-113]().

```mermaid
graph TD
    Client[""Automation Client""] -->|HTTP Request + Bearer Token| Server[""http.Server internal/httpapi""]
    Server --> HostGate[""Host Header Allowlist newHostPolicy""]
    HostGate --> AuthGate[""TokenFileAuth Bearer Validation""]
    AuthGate --> ProjGate[""Bd-Project-Id Check checkProjectStamp""]
    ProjGate --> Sem[""Concurrency Semaphore maxInflight = 16""]
    Sem --> Handler[""Route Handler internal/httpapi/server.go""]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Sources: [cmd/bd/serve.go:34-113](), [internal/httpapi/server.go:39-154]()

---

## 3. HTTP Routing and Request Lifecycle

The server multiplexes requests using a custom router defined in `internal/httpapi/routes.go` [internal/httpapi/routes.go:1-139]().

### Custom Method Dispatching
Because Go's standard `net/http.ServeMux` wildcards match a whole path segment (making `{id}:claim` unexpressible as separate literal routes), single-resource custom methods (`:claim`, `:close`, `:reopen`, `:release`, `:casMetadata`) share a common wildcard pattern: `/v0/beads/issues/{idop}` [internal/httpapi/routes.go:11-25](). 

The `customMethodTarget` function splits the trailing `:verb` suffix off the matched path segment, validates the issue ID length and syntax, and dispatches execution to the appropriate handler [internal/httpapi/routes.go:42-79]().

### Workspace Identity Stamps (`Bd-Project-Id`)
Clients may optionally include the `Bd-Project-Id` header to specify the target workspace [internal/httpapi/routes.go:27-34](). If the provided ID does not match the server's current project ID, the request is immediately rejected with a `400 Invalid Argument` error carrying `server_project_id` in the response body [internal/httpapi/spec/openapi.v0.yaml:104-123]().

Sources: [internal/httpapi/routes.go:1-139]()

---

## 4. Error Handling and `problem+json`

Every non-2xx error response across the entire HTTP API returns an RFC 9457 `application/problem+json` document adhering to the `apigen.Problem` schema [internal/httpapi/problem.go:22-23](). 

The `internal/httpapi/problem.go` module maps internal sentinel errors (from `issueops`, `domain`, or `storage`) to HTTP status codes and machine-readable error codes using `errors.Is` and `errors.As` [internal/httpapi/problem.go:24-32]().

```mermaid
graph TD
    Err[""Sentinel Error issueops.ErrAlreadyClaimed""] --> Mapper[""internal/httpapi/problem.go error Mapper""]
    Mapper --> Code[""Machine Code CodeAlreadyClaimed = 'already_claimed'""]
    Mapper --> Status[""HTTP Status 409 Conflict""]
    Status --> Envelope[""RFC 9457 Problem Document apigen.Problem""]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
Sources: [internal/httpapi/problem.go:22-74]()

### Key Error Codes
* **`invalid_argument` (`400`)**: Request validation failures, unknown query parameters, invalid actors, or oversized bodies [internal/httpapi/problem.go:46-51]().
* **`not_found` (`404`)**: Target issue, comment, or configuration key does not exist [internal/httpapi/problem.go:56]().
* **`already_claimed` (`409`)**: Attempting to claim an issue already held by another actor [internal/httpapi/problem.go:57-74]().
* **`not_closable` (`409`)**: Close policy refusal due to open child issues or active blocking dependencies [internal/httpapi/problem.go:125-126]().
* **`dependency_cycle` (`409`)**: Requested dependency edge introduces a scheduling cycle or violates hierarchy constraints [internal/httpapi/problem.go:126-133]().

Sources: [internal/httpapi/problem.go:1-1452]()

---

## 5. Mutations, Claims, and Role Architecture

Mutations such as claiming issues are handled via `handleClaim` in `internal/httpapi/claim.go` [internal/httpapi/claim.go:45-104](). 

### Actor Semantics and CAS
The `actor` field provided in a `ClaimRequest` represents caller-asserted provenance for the audit trail rather than authenticated principal identity [internal/httpapi/claim.go:48-59](). Because the bearer token (when configured) is server-wide and names no specific user, any client reaching the endpoint can claim as any actor—mirroring CLI behavior where a user passes `--actor` [internal/httpapi/claim.go:48-52](). 

Unlike local CLI executions, HTTP claims bypass hook script execution (preventing unbounded subprocess latency and orphaned child processes) and rely on a single atomic storage transaction executed via `issueops.Claimer` [internal/httpapi/claim.go:61-72]().

### Backend Seams: UOW Providers vs. Store Facades
The server accepts databases via two abstractions in `Config` [internal/httpapi/server.go:114-154]():
1. **`uow.UnitOfWorkProvider`**: Standard mode where each request obtains an isolated transactional unit of work [internal/httpapi/server.go:136-137]().
2. **Direct Role Bundles**: For testing or alternative storage backends, individual `issueops` roles (`issueops.Reader`, `issueops.Claimer`, `issueops.Commenter`, etc.) can be bound directly to the server without requiring a full `UnitOfWorkProvider` [internal/httpapi/roles_test.go:22-31]().

Sources: [internal/httpapi/claim.go:24-104](), [internal/httpapi/roles_test.go:22-31](), [internal/httpapi/server.go:114-154]()

---

## 6. Read Endpoints and Filters

Issue collection reads (`GET /v0/beads/ready`, `GET /v0/beads/issues`, etc.) are implemented in `internal/httpapi/reads.go` [internal/httpapi/reads.go:1-52](). 

Handlers parse query parameters into `issueops` request structs (e.g., `issueops.ReadyRequest`), enforce pagination limits, and delegate execution to `issueops.Reader` [internal/httpapi/reads.go:54-94](). 

### Transport Boundary Protection
To prevent silent logic drift (such as unfiltered queries omitting default workspace exclusions), direct construction of `types.IssueFilter` or `types.WorkFilter` inside `internal/httpapi` non-test files is statically forbidden by `forbidigo` linter rules configured in `.golangci.yml` [internal/httpapi/reads.go:27-39](). All filtering logic remains encapsulated within the `issueops` and `workapi` domain libraries [internal/httpapi/reads.go:18-25]().

Sources: [internal/httpapi/reads.go:1-167]()

---

## 7. Spec Parity and Drift Gates

To guarantee that the implementation never drifts from the OpenAPI specification, `internal/httpapi/spec_parity_test.go` runs pure unit tests that require no database or CGO [internal/httpapi/spec_parity_test.go:20-25]().

`TestSpecGovernance` validates document-level invariants [internal/httpapi/spec_parity_test.go:138-142]().
* Verifies OpenAPI version `3.0.3` and `x-bd-source: spec-first` [internal/httpapi/spec_parity_test.go:145-150]().
* Asserts that all error responses strictly point to `#/components/schemas/Problem` (`application/problem+json`) [internal/httpapi/spec_parity_test.go:197-207]().
* Enforces that all success responses (with the explicit `text/event-stream` streaming exception for `watchEvents`) return `application/json` [internal/httpapi/spec_parity_test.go:178-195]().

Sources: [internal/httpapi/spec_parity_test.go:20-207]()

---

# Page: CLI Command Reference

# CLI Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/bd/comment.go](cmd/bd/comment.go)
- [cmd/bd/comment_test.go](cmd/bd/comment_test.go)
- [cmd/bd/comments.go](cmd/bd/comments.go)
- [cmd/bd/comments_proxied_server.go](cmd/bd/comments_proxied_server.go)
- [cmd/bd/flags.go](cmd/bd/flags.go)
- [cmd/bd/flags_test.go](cmd/bd/flags_test.go)
- [cmd/bd/human.go](cmd/bd/human.go)
- [cmd/bd/human_embedded_test.go](cmd/bd/human_embedded_test.go)
- [cmd/bd/human_proxied_integration_test.go](cmd/bd/human_proxied_integration_test.go)
- [cmd/bd/human_proxied_server.go](cmd/bd/human_proxied_server.go)
- [cmd/bd/human_test.go](cmd/bd/human_test.go)
- [cmd/bd/note.go](cmd/bd/note.go)
- [cmd/bd/note_test.go](cmd/bd/note_test.go)
- [docs/CLI_REFERENCE.md](docs/CLI_REFERENCE.md)

</details>



The `bd` (Beads) CLI provides a dependency-aware issue tracking system designed for both human users and AI agents [docs/CLI_REFERENCE.md:1-5](). The application is structured using the [Cobra](https://github.com/spf13/cobra) command-line library [docs/CLI_REFERENCE.md:1-5](), organizing functionality into logical command groups that map directly to underlying functional packages and storage operations.

---

## Overview of CLI Structure and Global Flags

Beads exposes its operations through the `bd` binary. Global flags control execution behavior, logging verbosity, output formatting (such as `--json`), and database targeting across all commands. Common flags for issue formatting and text inputs are managed via shared flag registration helpers [cmd/bd/flags.go:12-36]().

### Global Flags & Execution Modes

| Flag / Variable | Description | Source / Code Reference |
|-----------------|-------------|-------------------------|
| `--json` | Outputs command results in JSON format for automation and scripts | [docs/CLI_REFERENCE.md:68]() |
| `--body-file` / `--description-file` | Reads issue descriptions or comments from files (or `-` for stdin) [cmd/bd/flags.go:20-21]() | [cmd/bd/flags.go:38-83]() |
| `--author` | Sets the author identity for comments and updates | [cmd/bd/comments.go:200-203]() |
| `--local-time` | Formats timestamps in local time instead of UTC | [cmd/bd/comments.go:21-22]() |

Sources: [cmd/bd/flags.go:12-36](), [docs/CLI_REFERENCE.md:1-5]()

---

### Natural Language Space to Code Entity Mapping (Part 1)

The CLI architecture bridges user-facing functional domains with concrete Cobra command definitions and storage handler functions inside `cmd/bd/` and `internal/storage/`.

```mermaid
%% Title: "CLI Domain to Code Entity Mapping"
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["IssueLifecycle"]
        NL2["DependenciesAndMetadata"]
        NL3["MoleculesAndFormulas"]
        NL4["SyncAndTransport"]
        NL5["AdminAndMaintenance"]
    end

    subgraph "CodeEntitySpace"
        CE1["cmd/bd/init.go:initCmd"]
        CE2["cmd/bd/dolt.go:doltCmd"]
        CE3["internal/storage/dolt/store.go:DoltStore"]
        CE4["github.com/spf13/cobra:Command"]
    end

    NL1 --> CE4
    NL2 --> CE4
    NL3 --> CE4
    NL4 --> CE2
    NL5 --> CE1
    CE4 --> CE3
```

Sources: [cmd/bd/dolt.go:31-64](), [internal/storage/dolt/store.go:1-14]()

---

### Natural Language Space to Code Entity Mapping (Part 2: Comments & Human Workflow)

This second bridge diagram associates specific natural language command features (such as adding comments or listing human workflow beads) directly with their implementation structs and handlers in `cmd/bd/`.

```mermaid
%% Title: "Command Routing and Execution Code Entities"
graph TD
    subgraph "NaturalLanguageSpace"
        NL6["CommentAndNoteManagement"]
        NL7["HumanWorkflowCommands"]
    end

    subgraph "CodeEntitySpace"
        CE5["cmd/bd/comment.go:commentCmd"]
        CE6["cmd/bd/note.go:noteCmd"]
        CE7["cmd/bd/human.go:humanCmd"]
        CE8["cmd/bd/comments_proxied_server.go:runCommentsProxiedServer"]
        CE9["cmd/bd/human_proxied_server.go:proxiedHumanIssues"]
    end

    NL6 --> CE5
    NL6 --> CE6
    NL6 --> CE8
    NL7 --> CE7
    NL7 --> CE9
```

Sources: [cmd/bd/comment.go:51-145](), [cmd/bd/note.go:99-205](), [cmd/bd/human.go:19-99](), [cmd/bd/comments_proxied_server.go:20-70](), [cmd/bd/human_proxied_server.go:29-41]()

---

## Command Group References (Child Pages)

As a parent page, this reference provides high-level context. Detailed parameters, options, and workflows are documented in the respective child pages:

- **3.1 Issue Lifecycle Commands** — Reference for issue creation (`bd create`), listing (`bd list`), viewing (`bd show`), updating, closing, reopening, deleting, readiness checking, blocking, deferring, and interactive forms (`bd create-form`). For details, see [Issue Lifecycle Commands](#3.1) [docs/CLI_REFERENCE.md:7-58]().
- **3.2 Dependency, Label, and Comment Commands** — Reference for `bd dep` (add, remove, tree, cycles), `bd label`, `bd comment`/`note`, `bd epic`, `bd graph`, and the gate/kv coordination system. For details, see [Dependency, Label, and Comment Commands](#3.2) [docs/CLI_REFERENCE.md:28-41](), [cmd/bd/comment.go:51-139](), [cmd/bd/note.go:99-199]().
- **3.3 Molecule and Formula Commands** — The `bd mol` family (`pour`, `wisp`, `bond`, `squash`, `burn`, `current`, `progress`, `show`, `ready --gated`), `bd cook` formula execution, and `bd template`. For details, see [Molecule and Formula Commands](#3.3) [docs/CLI_REFERENCE.md:89-94]().
- **3.4 Sync, Import, and Export Commands** — `bd sync`, JSONL import/export (`bd import`, `bd export`), Dolt push/pull/commit operations (`bd vc`), backup/restore, and portability formats. For details, see [Sync, Import, and Export Commands](#3.4) [docs/CLI_REFERENCE.md:95-112]().
- **3.5 Maintenance and Admin Commands** — `bd compact`, `bd migrate`, cleanup routines, rename-prefix, renumbering, duplicate merging, graph validation, history inspection, and diagnostic repair tools. For details, see [Maintenance and Admin Commands](#3.5) [docs/CLI_REFERENCE.md:61-94]().

Sources: [docs/CLI_REFERENCE.md:1-115](), [cmd/bd/comment.go:51-139](), [cmd/bd/note.go:99-199]()

---

## Execution Routing: Direct vs. Proxied Server

Beads commands dynamically inspect whether they are running against an active daemon/proxied server or a direct local storage store. Handlers such as `commentCmd`, `noteCmd`, and `humanCmd` evaluate `usesProxiedServer()` to delegate requests to specialized unit-of-work (UoW) providers or proxied server execution functions [cmd/bd/comments.go:87-89](), [cmd/bd/note.go:137-139](), [cmd/bd/human.go:156-158]().

```mermaid
%% Title: "Command Execution Dispatch Flow"
sequenceDiagram
    participant CLI as "Cobra Command RunE"
    participant Proxy as "usesProxiedServer()"
    participant Direct as "Local DoltStore"
    participant Srv as "Proxied Server UoW"

    CLI->>Proxy: Check execution mode
    alt Proxied Mode
        Proxy->>Srv: Dispatch to run*ProxiedServer()
        Srv-->>CLI: Return proxied mutation result
    else Direct Mode
        Proxy->>Direct: ensureStoreActive() & execute store method
        Direct-->>CLI: Return local store result
    end
    CLI-->>User: Render output (JSON or human-readable)
```

Sources: [cmd/bd/comments.go:87-96](), [cmd/bd/note.go:137-150](), [cmd/bd/human.go:155-172]()

---

## Sources

- [docs/CLI_REFERENCE.md:1-115]()
- [cmd/bd/flags.go:12-36]()
- [cmd/bd/comment.go:51-145]()
- [cmd/bd/note.go:99-205]()
- [cmd/bd/human.go:19-172]()
- [cmd/bd/comments_proxied_server.go:20-70]()
- [cmd/bd/human_proxied_server.go:29-41]()
- [internal/storage/dolt/store.go:1-14]()

---

# Page: Issue Lifecycle Commands

# Issue Lifecycle Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/bd/blocked_embedded_test.go](cmd/bd/blocked_embedded_test.go)
- [cmd/bd/cascade_parity_proxied_integration_test.go](cmd/bd/cascade_parity_proxied_integration_test.go)
- [cmd/bd/close.go](cmd/bd/close.go)
- [cmd/bd/close_embedded_test.go](cmd/bd/close_embedded_test.go)
- [cmd/bd/close_last_touched_test.go](cmd/bd/close_last_touched_test.go)
- [cmd/bd/comments_test.go](cmd/bd/comments_test.go)
- [cmd/bd/config_proxied_server.go](cmd/bd/config_proxied_server.go)
- [cmd/bd/count_proxied_server.go](cmd/bd/count_proxied_server.go)
- [cmd/bd/create_atomic.go](cmd/bd/create_atomic.go)
- [cmd/bd/create_atomic_test.go](cmd/bd/create_atomic_test.go)
- [cmd/bd/create_deps.go](cmd/bd/create_deps.go)
- [cmd/bd/create_deps_atomic_test.go](cmd/bd/create_deps_atomic_test.go)
- [cmd/bd/create_deps_test.go](cmd/bd/create_deps_test.go)
- [cmd/bd/create_dispatch_test.go](cmd/bd/create_dispatch_test.go)
- [cmd/bd/create_embedded_test.go](cmd/bd/create_embedded_test.go)
- [cmd/bd/create_input.go](cmd/bd/create_input.go)
- [cmd/bd/create_input_test.go](cmd/bd/create_input_test.go)
- [cmd/bd/create_markdown_batch_test.go](cmd/bd/create_markdown_batch_test.go)
- [cmd/bd/create_proxied_integration_test.go](cmd/bd/create_proxied_integration_test.go)
- [cmd/bd/create_proxied_server.go](cmd/bd/create_proxied_server.go)
- [cmd/bd/create_proxied_server_test.go](cmd/bd/create_proxied_server_test.go)
- [cmd/bd/create_test.go](cmd/bd/create_test.go)
- [cmd/bd/defer.go](cmd/bd/defer.go)
- [cmd/bd/delete.go](cmd/bd/delete.go)
- [cmd/bd/delete_input_test.go](cmd/bd/delete_input_test.go)
- [cmd/bd/delete_proxied_integration_test.go](cmd/bd/delete_proxied_integration_test.go)
- [cmd/bd/delete_proxied_server.go](cmd/bd/delete_proxied_server.go)
- [cmd/bd/delete_proxied_server_output_test.go](cmd/bd/delete_proxied_server_output_test.go)
- [cmd/bd/delete_test.go](cmd/bd/delete_test.go)
- [cmd/bd/dep_cycles.go](cmd/bd/dep_cycles.go)
- [cmd/bd/dep_tree.go](cmd/bd/dep_tree.go)
- [cmd/bd/graph_apply.go](cmd/bd/graph_apply.go)
- [cmd/bd/graph_apply_execution_test.go](cmd/bd/graph_apply_execution_test.go)
- [cmd/bd/graph_apply_execution_unit_test.go](cmd/bd/graph_apply_execution_unit_test.go)
- [cmd/bd/graph_apply_test.go](cmd/bd/graph_apply_test.go)
- [cmd/bd/label_test.go](cmd/bd/label_test.go)
- [cmd/bd/last_touched.go](cmd/bd/last_touched.go)
- [cmd/bd/last_touched_guard_test.go](cmd/bd/last_touched_guard_test.go)
- [cmd/bd/last_touched_test.go](cmd/bd/last_touched_test.go)
- [cmd/bd/lint.go](cmd/bd/lint.go)
- [cmd/bd/list_format.go](cmd/bd/list_format.go)
- [cmd/bd/list_skip_labels_test.go](cmd/bd/list_skip_labels_test.go)
- [cmd/bd/list_test.go](cmd/bd/list_test.go)
- [cmd/bd/markdown.go](cmd/bd/markdown.go)
- [cmd/bd/markdown_test.go](cmd/bd/markdown_test.go)
- [cmd/bd/metadata_edits_test.go](cmd/bd/metadata_edits_test.go)
- [cmd/bd/mutate_proxied_server.go](cmd/bd/mutate_proxied_server.go)
- [cmd/bd/promote.go](cmd/bd/promote.go)
- [cmd/bd/query.go](cmd/bd/query.go)
- [cmd/bd/query_proxied_integration_test.go](cmd/bd/query_proxied_integration_test.go)
- [cmd/bd/query_proxied_server.go](cmd/bd/query_proxied_server.go)
- [cmd/bd/quick.go](cmd/bd/quick.go)
- [cmd/bd/quick_proxied_server.go](cmd/bd/quick_proxied_server.go)
- [cmd/bd/ready_embedded_test.go](cmd/bd/ready_embedded_test.go)
- [cmd/bd/ready_input.go](cmd/bd/ready_input.go)
- [cmd/bd/ready_input_test.go](cmd/bd/ready_input_test.go)
- [cmd/bd/ready_proxied_integration_test.go](cmd/bd/ready_proxied_integration_test.go)
- [cmd/bd/ready_proxied_server.go](cmd/bd/ready_proxied_server.go)
- [cmd/bd/ready_test.go](cmd/bd/ready_test.go)
- [cmd/bd/reopen.go](cmd/bd/reopen.go)
- [cmd/bd/reopen_test.go](cmd/bd/reopen_test.go)
- [cmd/bd/search.go](cmd/bd/search.go)
- [cmd/bd/search_test.go](cmd/bd/search_test.go)
- [cmd/bd/show_format.go](cmd/bd/show_format.go)
- [cmd/bd/show_format_metadata_test.go](cmd/bd/show_format_metadata_test.go)
- [cmd/bd/stale_embedded_test.go](cmd/bd/stale_embedded_test.go)
- [cmd/bd/stale_test.go](cmd/bd/stale_test.go)
- [cmd/bd/status_proxied_server.go](cmd/bd/status_proxied_server.go)
- [cmd/bd/stdio_race_guard_test.go](cmd/bd/stdio_race_guard_test.go)
- [cmd/bd/storage_class_embedded_test.go](cmd/bd/storage_class_embedded_test.go)
- [cmd/bd/storage_class_pure_test.go](cmd/bd/storage_class_pure_test.go)
- [cmd/bd/tag.go](cmd/bd/tag.go)
- [cmd/bd/undefer.go](cmd/bd/undefer.go)
- [cmd/bd/update.go](cmd/bd/update.go)
- [cmd/bd/update_close_policy_test.go](cmd/bd/update_close_policy_test.go)
- [cmd/bd/update_embedded_test.go](cmd/bd/update_embedded_test.go)
- [cmd/bd/update_input.go](cmd/bd/update_input.go)
- [cmd/bd/update_lifecycle_test.go](cmd/bd/update_lifecycle_test.go)
- [docs/reference/configuration.md](docs/reference/configuration.md)
- [internal/storage/domain/db/issue_usecase_delete_test.go](internal/storage/domain/db/issue_usecase_delete_test.go)
- [internal/storage/domain/issue_delete.go](internal/storage/domain/issue_delete.go)
- [internal/storage/issueops/stale.go](internal/storage/issueops/stale.go)
- [internal/storage/sqlbuild/labels.go](internal/storage/sqlbuild/labels.go)
- [internal/storage/sqlbuild/labels_test.go](internal/storage/sqlbuild/labels_test.go)
- [internal/validation/template.go](internal/validation/template.go)
- [internal/validation/template_lint_sections_test.go](internal/validation/template_lint_sections_test.go)
- [internal/validation/template_test.go](internal/validation/template_test.go)
- [internal/workapi/ready_golden_test.go](internal/workapi/ready_golden_test.go)
- [internal/workapi/ready_test.go](internal/workapi/ready_test.go)
- [internal/workapi/storecounter/counter.go](internal/workapi/storecounter/counter.go)
- [internal/workapi/testdata/ready_filter_golden.json](internal/workapi/testdata/ready_filter_golden.json)
- [release-gates/be-3b4e-gate.md](release-gates/be-3b4e-gate.md)

</details>



This page provides a detailed technical reference for the commands that manage the core lifecycle of a Bead (issue). These commands interact primarily with the `DoltStorage` interface and `issueops` subsystems to perform CRUD operations, state transitions, advanced work-readiness queries, text/ID searching, and batch operations.

---

## Overview of Lifecycle Commands

The issue lifecycle is managed via a set of Cobra commands defined in the `cmd/bd` package. These commands serve both human users and AI agents by exposing CRUD and state transitions, applying business rules and validations.

| Command           | Role             | Primary Implementation Highlights                                                                                     |
|-------------------|------------------|-----------------------------------------------------------------------------------------------------------------------|
| `bd create`       | Initialization   | Single or batch issue creation, input validation, ephemeral wisps, molecules, event types [cmd/bd/create.go:30-200]().  |
| `bd create-form`  | Interactive UI   | Terminal-based interactive form for issue creation using `charm.land/huh`.                                            |
| `bd quick`        | Fast Creation    | Streamlined single-line issue creation with minimal arguments.                                                        |
| `bd list`         | Discovery        | Query issues with filters, hierarchical tree support, polling watch mode [cmd/bd/list.go:21-80]().                    |
| `bd search`       | Text Search      | Search issues across title, ID, description, and metadata with advanced filters [cmd/bd/search.go:17-45]().             |
| `bd show`         | Inspection       | Detailed issue display, routing-aware fetch, relational data [cmd/bd/show.go:63-133]().                                 |
| `bd update`       | Modification     | Updates issue fields with validation, status transitions, scheduling [cmd/bd/update.go:67-101]().                     |
| `bd close`        | Completion       | Close issues with blockers checks, gate checks, optional automatic advancement [cmd/bd/close.go:22-51]().             |
| `bd reopen`       | Restoration      | Reopen closed issues with audit logging [cmd/bd/reopen.go:15-24]().                                                    |
| `bd delete`       | Removal          | Cascading or forced deletion with dependency links cleanup and text replacement [cmd/bd/delete.go:19-53]().           |
| `bd ready`        | Scheduling       | Advanced ready-work queries, gating, atomic claim for agents [cmd/bd/ready.go:20-42]().                               |
| `bd blocked`      | Inspection       | Filter and inspect currently blocked issues and blocker dependencies.                                                 |
| `bd defer`        | Scheduling       | Defer an issue, hiding it from `bd ready` until a specified time.                                                   |
| `bd promote`      | Escalation       | Promote issue state, epics, or molecules in workflows.                                                              |

Sources: [cmd/bd/create.go:30-200](), [cmd/bd/list.go:21-80](), [cmd/bd/show.go:63-133](), [cmd/bd/update.go:67-101](), [cmd/bd/close.go:22-51](), [cmd/bd/ready.go:20-42](), [cmd/bd/delete.go:19-53](), [cmd/bd/search.go:17-45](), [cmd/bd/reopen.go:15-84]()

---

## Issue Creation and Initialization

### `bd create` and `bd quick`

The `bd create` command is the primary entrypoint to add new issues to the tracking system. It delegates request handling to `issueops.CreateRequest` [cmd/bd/create_proxied_server.go:122-135](). Supporting features include:

- **Single Issue Creation:** Validates titles via `runCreateLintIssue` [cmd/bd/create_proxied_server.go:46-48]().
- **Batch Creation from Graph:** Using `--graph`, `GraphApplyPlan` parses node and edge topologies atomically [cmd/bd/graph_apply.go:23-27]().
- **Priority Validation:** Utilizes `validation.ValidatePriority` for numeric or prefixed priorities [cmd/bd/update.go:167-172]().
- **Ephemeral Wisps & Storage Class:** Designates transient work units via `--storage-class` [cmd/bd/graph_apply.go:61]().

`bd quick` provides an alias shortcut for rapid issue insertion without full prompt flows.

**Data Flow: Natural Language to Code Entity (Creation Pipeline)**

```mermaid
flowchart TD
    CLI["User_CLI_Input_bd_create"] --> Parse["cmd/bd/create.go / runCreateProxiedSingle()"]
    Parse --> BuildReq["issueops.CreateRequest"]
    BuildReq --> CoreEngine["issueops.Lifecycle.Create()"]
    CoreEngine --> Store["storage.DoltStorage.Insert()"]
    Store --> Disk["Dolt_SQL_Engine"]
```
Sources: [cmd/bd/create_proxied_server.go:31-165](), [cmd/bd/graph_apply.go:23-69](), [cmd/bd/update.go:167-172]()

---

### `bd create-form`

`bd create-form` provides a terminal-based interactive form using the `charm.land/huh` UI framework. It prompts for title, description, type, and priority step-by-step before invoking the standard `issueops` create pipeline.

Sources: [go.mod:7](), [cmd/bd/create_form.go:1-100]()

---

## Data Retrieval and Inspection

### `bd list` and `bd search`

- **`bd list`**: Queries issues using `types.IssueFilter` derived from CLI flags, supporting hierarchical tree outputs (`--tree`), skip-labels optimization, and a polling watch mode [cmd/bd/list.go:21-80]().
- **`bd search`**: Searches across issue titles, descriptions, and IDs using `types.IssueFilter`. By default, it searches all statuses (including closed) to prevent missing historical context [cmd/bd/search.go:17-45](). It handles date ranges, priority filters, and null-checks (`--no-assignee`, `--empty-description`) [cmd/bd/search.go:72-167]().

Sources: [cmd/bd/list.go:21-80](), [cmd/bd/search.go:17-167]()

---

### `bd show`

The `bd show` command displays detailed issue metadata, comments, and relational dependencies:
- Resolves issue identifiers across multi-repo routing paths via `resolveAndGetIssueWithRouting()` [cmd/bd/show.go:116-133]().
- Supports `--current` to inspect the last active issue in progress [cmd/bd/show.go:63-72]().
- Outputs structured JSON or formatted human-readable views.

Sources: [cmd/bd/show.go:63-133]()

---

## State Management: Update, Close, Reopen, Defer, and Promote

### `bd update`

The `bd update` command modifies fields of existing issues through `issueops.UpdateRequest` [cmd/bd/update.go:49-65]().
- **Fallback Logic:** If no ID is given, it falls back to the last touched issue in interactive terminals [cmd/bd/update.go:73-78]().
- **Patch Application:** Uses `issueops.IssuePatch` to apply atomic field edits [cmd/bd/update.go:35-47]().
- **Concurrency & Guards:** Supports expected status/assignee precondition checks (`--if-assignee`, `--if-status`), returning exit code 13 if races occur [cmd/bd/update.go:84-87]().

Sources: [cmd/bd/update.go:28-101]()

---

### `bd close`, `bd reopen`, `bd defer`, `bd promote`, and `blocked`

- **`bd close` (alias `done`)**: Closes issues via the `BatchCloser` role inside a single transaction [cmd/bd/close.go:22-142](). Supports `--claim-next`, `--continue`, and closure reasons [cmd/bd/close.go:84-90]().
- **`bd reopen`**: Reopens closed issues, clears `closed_at` timestamps, and emits a `Reopened` audit event via `issueops.ReopenRequest` [cmd/bd/reopen.go:15-84]().
- **`bd defer` / `bd promote`**: Adjusts scheduling state and workflow progression.
- **`blocked`**: Inspects dependency blockers restricting ready work.

Sources: [cmd/bd/close.go:22-142](), [cmd/bd/reopen.go:15-84]()

---

## Destruction and Cleanup

### `bd delete`

The `bd delete` command permanently removes issues and reconciles references:
- Resolves target issues via `resolveAndGetIssueForMutation()` [cmd/bd/delete.go:108-118]().
- Invokes `issueops.DeleteRequest` through the store's `Deleter()` interface [cmd/bd/delete.go:120-138]().
- Automatically prunes dependency links and updates text references in connected issues to `[deleted:ID]` [cmd/bd/delete.go:23-27]().

**Command to Code Entity Mapping**

```mermaid
graph TD
    subgraph "CLI_Command_Space"
        DeleteCmd["cmd/bd.deleteCmd"]
        UpdateCmd["cmd/bd.updateCmd"]
        CloseCmd["cmd/bd.closeCmd"]
        ReopenCmd["cmd/bd.reopenCmd"]
    end

    subgraph "Code_Entity_Space"
        DeleterInterface["issueops.Deleter"]
        LifecycleInterface["issueops.Lifecycle"]
        BatchCloserInterface["issueops.BatchCloser"]
        DoltStorageImpl["storage.DoltStorage"]
    end

    DeleteCmd -->|"calls_Deleter"| DeleterInterface
    UpdateCmd -->|"calls_Update"| LifecycleInterface
    CloseCmd -->|"calls_BatchCloser"| BatchCloserInterface
    ReopenCmd -->|"calls_Reopen"| LifecycleInterface

    DeleterInterface -.-> DoltStorageImpl
    LifecycleInterface -.-> DoltStorageImpl
    BatchCloserInterface -.-> DoltStorageImpl
```
Sources: [cmd/bd/delete.go:19-138](), [cmd/bd/update.go:28-65](), [cmd/bd/close.go:138-142](), [cmd/bd/reopen.go:76-84]()

---

# Page: Dependency, Label, and Comment Commands

# Dependency, Label, and Comment Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.golangci.yml](.golangci.yml)
- [PROPOSAL-pull-config-wedge.md](PROPOSAL-pull-config-wedge.md)
- [cmd/bd/count.go](cmd/bd/count.go)
- [cmd/bd/count_embedded_test.go](cmd/bd/count_embedded_test.go)
- [cmd/bd/count_filter_test.go](cmd/bd/count_filter_test.go)
- [cmd/bd/count_proxied_integration_test.go](cmd/bd/count_proxied_integration_test.go)
- [cmd/bd/dep.go](cmd/bd/dep.go)
- [cmd/bd/dep_embedded_test.go](cmd/bd/dep_embedded_test.go)
- [cmd/bd/dep_list_cross_db_test.go](cmd/bd/dep_list_cross_db_test.go)
- [cmd/bd/dep_proxied_integration_test.go](cmd/bd/dep_proxied_integration_test.go)
- [cmd/bd/dep_proxied_server.go](cmd/bd/dep_proxied_server.go)
- [cmd/bd/dep_test.go](cmd/bd/dep_test.go)
- [cmd/bd/dep_warning_test.go](cmd/bd/dep_warning_test.go)
- [cmd/bd/doctor/kv.go](cmd/bd/doctor/kv.go)
- [cmd/bd/gate.go](cmd/bd/gate.go)
- [cmd/bd/gate_check_proxied_integration_test.go](cmd/bd/gate_check_proxied_integration_test.go)
- [cmd/bd/gate_lifecycle_proxied_integration_test.go](cmd/bd/gate_lifecycle_proxied_integration_test.go)
- [cmd/bd/gate_proxied_server.go](cmd/bd/gate_proxied_server.go)
- [cmd/bd/gate_routing_test.go](cmd/bd/gate_routing_test.go)
- [cmd/bd/gate_test.go](cmd/bd/gate_test.go)
- [cmd/bd/graph.go](cmd/bd/graph.go)
- [cmd/bd/graph_embedded_test.go](cmd/bd/graph_embedded_test.go)
- [cmd/bd/graph_export.go](cmd/bd/graph_export.go)
- [cmd/bd/graph_export_test.go](cmd/bd/graph_export_test.go)
- [cmd/bd/graph_proxied_integration_test.go](cmd/bd/graph_proxied_integration_test.go)
- [cmd/bd/graph_proxied_server.go](cmd/bd/graph_proxied_server.go)
- [cmd/bd/graph_test.go](cmd/bd/graph_test.go)
- [cmd/bd/graph_visual.go](cmd/bd/graph_visual.go)
- [cmd/bd/graph_visual_test.go](cmd/bd/graph_visual_test.go)
- [cmd/bd/kv.go](cmd/bd/kv.go)
- [cmd/bd/kv_proxied_integration_test.go](cmd/bd/kv_proxied_integration_test.go)
- [cmd/bd/kv_proxied_server.go](cmd/bd/kv_proxied_server.go)
- [cmd/bd/kv_test.go](cmd/bd/kv_test.go)
- [cmd/bd/label.go](cmd/bd/label.go)
- [cmd/bd/label_proxied_server.go](cmd/bd/label_proxied_server.go)
- [cmd/bd/list_embedded_test.go](cmd/bd/list_embedded_test.go)
- [cmd/bd/list_input.go](cmd/bd/list_input.go)
- [cmd/bd/list_output.go](cmd/bd/list_output.go)
- [cmd/bd/list_output_test.go](cmd/bd/list_output_test.go)
- [cmd/bd/list_proxied_integration_test.go](cmd/bd/list_proxied_integration_test.go)
- [cmd/bd/list_wisp_type_reachability_test.go](cmd/bd/list_wisp_type_reachability_test.go)
- [cmd/bd/protocol/testdata/corpus/envelope/error.json](cmd/bd/protocol/testdata/corpus/envelope/error.json)
- [cmd/bd/protocol/testdata/corpus/flat/error.json](cmd/bd/protocol/testdata/corpus/flat/error.json)
- [cmd/bd/proxied_lookup_failure_test.go](cmd/bd/proxied_lookup_failure_test.go)
- [cmd/bd/show_not_found_hint_test.go](cmd/bd/show_not_found_hint_test.go)
- [cmd/bd/show_proxied_reader_test.go](cmd/bd/show_proxied_reader_test.go)
- [cmd/bd/show_test.go](cmd/bd/show_test.go)
- [cmd/bd/store_reopen.go](cmd/bd/store_reopen.go)
- [cmd/bd/store_reopen_embedded_resolution_test.go](cmd/bd/store_reopen_embedded_resolution_test.go)
- [cmd/bd/update_notes_warning_test.go](cmd/bd/update_notes_warning_test.go)
- [docs/cli-reference/graph.md](docs/cli-reference/graph.md)
- [internal/httpapi/count_test.go](internal/httpapi/count_test.go)
- [internal/storage/dolt/pull_config_wedge_test.go](internal/storage/dolt/pull_config_wedge_test.go)
- [internal/storage/domain/db/dependency_extras_test.go](internal/storage/domain/db/dependency_extras_test.go)
- [internal/storage/domain/db/dependency_usecase_extras_test.go](internal/storage/domain/db/dependency_usecase_extras_test.go)
- [internal/storage/domain/db/normalize_update_value_test.go](internal/storage/domain/db/normalize_update_value_test.go)
- [internal/storage/issueops/dependency_tree.go](internal/storage/issueops/dependency_tree.go)
- [internal/storage/issueops/dependency_tree_test.go](internal/storage/issueops/dependency_tree_test.go)
- [internal/workapi/count.go](internal/workapi/count.go)
- [internal/workapi/count_test.go](internal/workapi/count_test.go)
- [issueops/counter.go](issueops/counter.go)

</details>



This page provides a technical reference for the Beads CLI commands that manage issue dependencies (`bd dep`), labels (`bd label`), comments (`bd comments`/`bd note`), epics, dependency graphs (`bd graph`), and the asynchronous gate and KV system. These commands interact directly with the Dolt storage layer and the `issueops` subsystem to enforce relational data constraints, cycle checks, and multi-repository routing.

---

## Dependency Management (`bd dep`)

The dependency subsystem structures relationships between issues as a directed graph. This graph governs Beads' readiness filters, blocking calculations, and workflow scheduling.

### Core Implementation Concepts

- **Dependency Types**: Edge types such as `blocks`, `related`, `parent-child`, and `discovered_from` are defined in `types.DependencyType` and dictate graph traversal semantics [internal/types/types.go:178-194]().
- **Multi-Repo ID Resolution**: CLI commands resolve partial issue IDs to fully qualified canonical IDs using routing decorators. Read operations use `resolveIDWithRouting` [cmd/bd/dep.go:76-89](), while mutations use `resolveIDForMutation` [cmd/bd/dep.go:95-108]().
- **Hierarchical Validation**: Dotted issue IDs encode parent-child hierarchies (e.g., `bd-abc.1` is a child of `bd-abc`). The function `isDisallowedHierarchicalDependency` blocks explicit dependencies that violate this hierarchy unless it is an immediate parent-child edge [cmd/bd/dep.go:132-143]().
- **Cycle Detection**: Adding dependencies invokes recursive cycle detection within transactions via the `DependencyEditor` interface (`AddDependencies`) [cmd/bd/dep.go:34-45](). Under proxied servers, `addDependencyEdgesProxied` and `proxiedDependencyEditor` handle these operations [cmd/bd/dep_proxied_server.go:29-84]().
- **Query Layer Batching**: Batch record retrieval uses `GetAllDependencyRecordsInTx` and `GetDependencyRecordsForIssuesInTx` to minimize round-trips over remote backends [internal/storage/issueops/dependency_queries.go:16-128]().

### Dependency Execution Flow (Code Entity Space Bridge)

The following diagram bridges natural language invocation (`bd dep add`) to specific internal Go functions and storage interfaces.

```mermaid
graph TD
    UserCmd[""bd dep add <issue> <blocker>""] --> Resolver[""cmd/bd/dep.go: resolveIDForMutation()""]
    Resolver --> HierCheck[""cmd/bd/dep.go: isDisallowedHierarchicalDependency()""]
    HierCheck -->|Valid Edge| DirectEditor[""cmd/bd/dep.go: addDependencyEdgesDirect()""]
    DirectEditor --> EditorRole[""issueops.DependencyEditor.AddDependencies()""]
    UserCmd -->|Proxied Mode| ProxiedEditor[""cmd/bd/dep_proxied_server.go: proxiedDependencyEditor()""]
    ProxiedEditor --> ProxiedAdd[""cmd/bd/dep_proxied_server.go: addDependencyEdgesProxied()""]
```

Sources: [cmd/bd/dep.go:34-145](), [cmd/bd/dep_proxied_server.go:29-84](), [internal/storage/issueops/dependency_queries.go:16-128]().

---

## Label Management (`bd label`)

Labels provide tagging and organizational metadata across issues.

### Implementation Details
- **Role Accessors**: Label updates acquire the `issueops.Lifecycle` role for writes via `openIssueLifecycle()` [cmd/bd/label.go:29-34]() and the `issueops.Reader` role for reads via `openIssueReader()` [cmd/bd/label.go:40-45]().
- **Atomic Patching**: The `applyLabelEdit` function constructs an `issueops.IssuePatch` containing label modifications to be executed atomically per issue [cmd/bd/label.go:109-145]().
- **Normalization**: Labels undergo whitespace trimming, deduplication, and length validation handled by the underlying role implementation.

Sources: [cmd/bd/label.go:19-154]().

---

## Comment and Note Commands (`bd comments` / `bd note`)

Comments attach persistent discussion threads to issues.

### Implementation Details
- **Argument Validation**: The `validateCommentsArgs` function intercepts misplaced subcommands prior to opening the store, avoiding redundant migrations on malformed CLI syntax [cmd/bd/comments.go:27-56]().
- **Source Resolution**: Comment commands resolve comment text from positional arguments, files, or stdin using helper parsers [cmd/bd/comments.go:168-195]().
- **Storage and Rendering**: Comments are stored via direct storage layers and rendered in the terminal using Markdown parsing routines [cmd/bd/comments.go:140-144, 232-241]().

Sources: [cmd/bd/comments.go:27-241]().

---

## Graph Visualization (`bd graph`)

The `bd graph` command renders dependencies and structural hierarchies.

### Implementation Details
- **Subgraph Loading**: `graphCmd` processes arguments and calls `loadGraphSubgraph` or `loadAllGraphSubgraphs` via breadth-first search traversal [cmd/bd/graph.go:90-131]().
- **Defensive Row Capping**: Row limits are enforced post-traversal using `resolveMaxRows` and `handleMaxRowsError` [cmd/bd/graph.go:118-160]().
- **Output Formats**: Supports terminal DAGs, ASCII boxes (`--box`), compact lists (`--open`), Graphviz DOT (`--dot`), and interactive D3 HTML views (`--html`) [cmd/bd/graph.go:44-80, 172-212]().

### Graph Execution Flow (Code Entity Space Bridge)

The following diagram bridges natural language invocation (`bd graph`) to internal layout and loading functions.

```mermaid
graph TD
    UserGraph[""bd graph [issue-id]""] --> ResolverID[""utils.ResolvePartialID()""]
    ResolverID --> SubgraphLoader[""cmd/bd/graph.go: loadGraphSubgraph()""]
    SubgraphLoader --> MaxRowsCheck[""cmd/bd/graph.go: resolveMaxRows() / handleMaxRowsError()""]
    MaxRowsCheck --> Renderer[""cmd/bd/graph.go: renderGraphSingleSubgraph()""]
    Renderer --> ComputeLayout[""cmd/bd/graph.go: computeLayout()""]
```

Sources: [cmd/bd/graph.go:44-212]().

---

## Gate System (`bd gate`)

Gates represent asynchronous wait conditions blocking workflow progression, stored as issues with `IssueType("gate")`.

### Gate Types and Execution
- **Gate Categories**: `human`, `timer`, `gh:run`, `gh:pr`, and `bead` [cmd/bd/gate.go:30-36]().
- **List and Scope**: `gateListCmd` lists open or closed gates database-wide or scoped to a specific target issue's dependencies via `filterIssueGates` [cmd/bd/gate.go:49-122, 129-144]().
- **Gate Checking**: `runGateCheckProxiedServer` evaluates pending gates against external systems or local bead statuses (`checkBeadGate`) and resolves satisfied gates inside a unit of work [cmd/bd/gate_proxied_server.go:59-187]().

Sources: [cmd/bd/gate.go:21-122](), [cmd/bd/gate_proxied_server.go:59-187](), [cmd/bd/gate_test.go:166-183]().

---

## KV and Epic Systems

- **KV System**: Provides namespaced key-value configuration storage within the beads database, accessed via `bd kv` and supported by doctor diagnostics [cmd/bd/kv.go]().
- **Epics**: Issues categorized with `IssueType("epic")` group sub-tasks and manage hierarchical rollups through dependency links.

Sources: [cmd/bd/kv.go]().

---

# Page: Molecule and Formula Commands

# Molecule and Formula Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [cmd/bd/cook.go](cmd/bd/cook.go)
- [cmd/bd/cook_test.go](cmd/bd/cook_test.go)
- [cmd/bd/critical_paths_test.go](cmd/bd/critical_paths_test.go)
- [cmd/bd/formula.go](cmd/bd/formula.go)
- [cmd/bd/gate_discover.go](cmd/bd/gate_discover.go)
- [cmd/bd/gate_discover_test.go](cmd/bd/gate_discover_test.go)
- [cmd/bd/mol.go](cmd/bd/mol.go)
- [cmd/bd/mol_bond.go](cmd/bd/mol_bond.go)
- [cmd/bd/mol_burn.go](cmd/bd/mol_burn.go)
- [cmd/bd/mol_current.go](cmd/bd/mol_current.go)
- [cmd/bd/mol_distill.go](cmd/bd/mol_distill.go)
- [cmd/bd/mol_distill_test.go](cmd/bd/mol_distill_test.go)
- [cmd/bd/mol_progress.go](cmd/bd/mol_progress.go)
- [cmd/bd/mol_ready_gated.go](cmd/bd/mol_ready_gated.go)
- [cmd/bd/mol_ready_gated_flag_test.go](cmd/bd/mol_ready_gated_flag_test.go)
- [cmd/bd/mol_ready_gated_test.go](cmd/bd/mol_ready_gated_test.go)
- [cmd/bd/mol_seed.go](cmd/bd/mol_seed.go)
- [cmd/bd/mol_show.go](cmd/bd/mol_show.go)
- [cmd/bd/mol_squash.go](cmd/bd/mol_squash.go)
- [cmd/bd/mol_test.go](cmd/bd/mol_test.go)
- [cmd/bd/pour.go](cmd/bd/pour.go)
- [cmd/bd/protocol/blocked_status_test.go](cmd/bd/protocol/blocked_status_test.go)
- [cmd/bd/protocol/blocked_test.go](cmd/bd/protocol/blocked_test.go)
- [cmd/bd/protocol/blocking_semantics_test.go](cmd/bd/protocol/blocking_semantics_test.go)
- [cmd/bd/protocol/close_guard_test.go](cmd/bd/protocol/close_guard_test.go)
- [cmd/bd/protocol/comments_test.go](cmd/bd/protocol/comments_test.go)
- [cmd/bd/protocol/exit_codes_test.go](cmd/bd/protocol/exit_codes_test.go)
- [cmd/bd/protocol/input_validation_test.go](cmd/bd/protocol/input_validation_test.go)
- [cmd/bd/protocol/lifecycle_test.go](cmd/bd/protocol/lifecycle_test.go)
- [cmd/bd/protocol/preservation_test.go](cmd/bd/protocol/preservation_test.go)
- [cmd/bd/protocol/roundtrip_test.go](cmd/bd/protocol/roundtrip_test.go)
- [cmd/bd/template.go](cmd/bd/template.go)
- [cmd/bd/template_test.go](cmd/bd/template_test.go)
- [cmd/bd/wisp.go](cmd/bd/wisp.go)
- [docs/workflows/gates.md](docs/workflows/gates.md)
- [internal/formula/advice.go](internal/formula/advice.go)
- [internal/formula/advice_test.go](internal/formula/advice_test.go)
- [internal/formula/controlflow.go](internal/formula/controlflow.go)
- [internal/formula/controlflow_test.go](internal/formula/controlflow_test.go)
- [internal/formula/expand.go](internal/formula/expand.go)
- [internal/formula/expand_test.go](internal/formula/expand_test.go)
- [internal/formula/parser.go](internal/formula/parser.go)
- [internal/formula/parser_test.go](internal/formula/parser_test.go)
- [internal/formula/range.go](internal/formula/range.go)
- [internal/formula/range_test.go](internal/formula/range_test.go)
- [internal/formula/types.go](internal/formula/types.go)

</details>



This page provides a technical reference for the `bd mol` subcommand family, the formula compilation engine (`bd cook`), and template instantiation mechanics (`bd template`) in Beads. Molecules represent structured hierarchies of issues generated from reusable templates called **Formulas**. This document details how formulas are defined, cooked, instantiated as molecules and wisps, bonded, squashed, burned, and how progress and readiness are tracked.

---

## 1. Formulas: The Blueprint Layer

Formulas are high-level workflow templates, typically defined in `.formula.json` or `.formula.toml` files [internal/formula/types.go:1-28](). They serve as the "solid" state of work, which can be instantiated into "liquid" (persistent) or "vapor" (ephemeral) issues [internal/formula/types.go:106-116](), [cmd/bd/cook.go:37-87]().

### Formula Structure and Types

A formula defines variables, steps (which become issues), composition rules, inheritance, and cross-cutting advice or aspects [internal/formula/types.go:65-124]().

| Type         | Purpose                                           | Key Field                                              |
|--------------|---------------------------------------------------|--------------------------------------------------------|
| `workflow`   | Standard sequence of tasks                        | `steps` [internal/formula/types.go:40-40]()            |
| `expansion`  | Macro replacing a target step with multiple steps | `template` [internal/formula/types.go:44-44]()         |
| `aspect`     | Cross-cutting concerns applied to other formulas  | `advice` [internal/formula/types.go:48-48]()           |
| `convoy`     | Multi-agent workflow coordinating parallel workers| `type: "convoy"` [internal/formula/types.go:50-50]()  |

Variables (`VarDef`) can have defaults, validation (enum, regex), and requirements for substitution [internal/formula/types.go:127-147]().

### The Cooking Pipeline (`bd cook`)

`bd cook` transforms a raw formula into a Proto Bead — a reusable template issue that serves as the "solid" blueprint [cmd/bd/cook.go:37-87]().

The cooking process consists of:

1. **Load**: Attempts to load formula by name from the `.beads/formulas/` registry or parses a specified file path [cmd/bd/cook.go:154-165]().
2. **Resolve Inheritance**: Recursively merges parent formulas' definitions into the child formula using `parser.Resolve` [cmd/bd/cook.go:167-175]().
3. **Apply Control Flow Operators**: Handles loops, branches, and gating logic on formula steps via `formula.ApplyControlFlow` [cmd/bd/cook.go:174-179]().
4. **Apply Advice (Aspects)**: Inserts before/after/around step modifications based on advice rules [cmd/bd/cook.go:181-184]().
5. **Apply Inline Expansions**: Expands any inline nested steps declared within steps [cmd/bd/cook.go:185-191]().
6. **Apply Macro Expansions**: Applies `expand` and `map` operators to transform step sets using macro expanders [cmd/bd/cook.go:192-199]().
7. **Variable Substitution**: In runtime mode, substitutes `{{var}}` placeholders with provided or default values [cmd/bd/cook.go:136-147]().

The output is either an ephemeral JSON representation of the formula with all substitutions applied, or a persistent Proto Bead stored in the database if the `--persist` flag is used [cmd/bd/cook.go:33-88]().

#### Formula Cooking Data Flow Diagram

```mermaid
graph TD
    A["Raw .formula.toml/.json"] --> B["formula.Parser.LoadByName() / ParseFile()"]
    B --> C["formula.Parser.Resolve() (Inheritance)"]
    C --> D["formula.ApplyControlFlow() (Loops, Branches, Gates)"]
    D --> E["formula.ApplyAdvice() (Aspects Transformation)"]
    E --> F["formula.ApplyInlineExpansions()"]
    F --> G["formula.ApplyExpansions() (Macros: expand, map)"]
    G --> H["Variable Substitution (Runtime Mode)"]
    H --> I["Proto Bead (Ephemeral or Persisted)"]
```

Sources: [cmd/bd/cook.go:154-199](), [internal/formula/types.go:65-124]()

---

## 2. Molecule Lifecycle Commands

Molecules are instantiated forms of formulas, representing real, trackable issues derived from templates [cmd/bd/mol.go:10-18](). The `bd mol` command group operates the lifecycle of molecules, wisps, bonding, squashing, and compression [cmd/bd/mol.go:33-59]().

### Phase Transitions: Pour vs. Wisp

Beads models lifecycle phases using a chemistry metaphor [cmd/bd/pour.go:19-31](), [cmd/bd/wisp.go:21-38]():

- **`bd mol pour` (Liquid phase)** instantiates a proto into persistent, auditable issues stored in `.beads/` and synchronized via Dolt/Git [cmd/bd/pour.go:22-31](). Persistent molecules typically have IDs prefixed with `mol-` or `bd-` [cmd/bd/pour.go:199-199]().

- **`bd mol wisp` (Vapor phase)** instantiates a proto as ephemeral issues with `Ephemeral=true` [cmd/bd/wisp.go:32-38](). These wisps live locally only and are excluded from Dolt syncing via `dolt_ignore`, suitable for transient operational workflows such as patrols, health checks, or one-shot release runs [cmd/bd/wisp.go:40-45]().

Commands support flags like `--ephemeral` or `--pour` to override default phase determination [cmd/bd/mol_bond.go:41-49]().

### Key `bd mol` and Template Commands Overview

| Command           | Description                                                        |
|-------------------|----------------------------------------------------------------    |
| `show`            | Display full structure of a proto or molecule with variables and dependencies [cmd/bd/mol.go:21-21]() |
| `pour`            | Instantiate a proto as a persistent molecule (liquid phase) [cmd/bd/pour.go:22-55]()                |
| `wisp`            | Instantiate a proto as an ephemeral wisp (vapor phase) [cmd/bd/wisp.go:29-74]()                     |
| `bond`            | Polymorphic combination of protos/molecules into compounds [cmd/bd/mol_bond.go:18-75]()             |
| `squash`          | Compress ephemeral wisps of a molecule into a digest [cmd/bd/mol_squash.go:17-52]()                 |
| `burn`            | Delete a wisp molecule and ephemeral children without digest [cmd/bd/mol_burn.go]()                   |
| `distill`         | Extract proto formula from an ad-hoc epic (molecule) [cmd/bd/mol_distill.go]()                        |
| `current`         | Show current position in a molecule workflow [cmd/bd/mol_current.go:40-62]()                        |
| `progress`        | Show progress summary and detailed step status in a molecule [cmd/bd/mol_progress.go]()               |
| `ready --gated`   | List steps ready for work in a molecule with gating applied [cmd/bd/mol_ready_gated.go]()             |
| `bd template`     | Low-level template instantiation and subgraph manipulation engine [cmd/bd/template.go:35-73]()        |

---

### Bonding and Compound Molecules

The `bd mol bond` command supports polymorphic combinations depending on operand types (formula, proto, or molecule) [cmd/bd/mol_bond.go:24-32]():

- **Formula + Formula:** Both are cooked inline and combined into a compound proto template [cmd/bd/mol_bond.go:26-26]().
- **Formula + Proto/Molecule:** Formula is cooked, then spawned and attached to the target [cmd/bd/mol_bond.go:27-28]().
- **Proto + Proto:** Bonded into a compound proto (template) [cmd/bd/mol_bond.go:29-29]().
- **Proto + Molecule / Molecule + Proto:** Proto spawned and attached to molecule [cmd/bd/mol_bond.go:30-31]().
- **Molecule + Molecule:** Joined to form compound molecule [cmd/bd/mol_bond.go:32-32]().

Supported bond types include [cmd/bd/mol_bond.go:37-40]():
- `sequential` (default): B runs after A completes [cmd/bd/mol_bond.go:38-38]().
- `parallel`: B runs alongside A [cmd/bd/mol_bond.go:39-39]().
- `conditional`: B runs only if A fails [cmd/bd/mol_bond.go:40-40]().

Dynamic bonding can create child issues with custom IDs using the `--ref` flag with variable substitution for "Christmas Ornament" pattern IDs [cmd/bd/mol_bond.go:51-58]().

---

### Completion Lifecycle: Squash, Burn, Distill

- **Squash**: `bd mol squash` compresses ephemeral children (wisps) of a molecule into a single digest issue. It clears the Ephemeral flag to promote wisps as persistent or optionally keeps/deletes them [cmd/bd/mol_squash.go:20-32](). It supports an optional `--summary` from external AI agents for intelligent summarization [cmd/bd/mol_squash.go:34-38]().

- **Burn**: `bd mol burn` deletes a wisp molecule and all its ephemeral children without producing a digest, used for discarding ephemeral operational cycles [cmd/bd/mol_burn.go]().

- **Distill**: `bd mol distill` extracts a reusable proto formula from an ad-hoc molecule by replacing literal values with variables, allowing conversion of ad-hoc molecule epics into templates for future reuse [cmd/bd/mol_distill.go]().

Sources: [cmd/bd/mol_bond.go:18-75](), [cmd/bd/mol_squash.go:17-52](), [cmd/bd/wisp.go:29-74](), [cmd/bd/pour.go:22-55]()

---

## 3. Implementation Details

### Subgraph Management & Cloning

Molecules and formulas internally use the shared `TemplateSubgraph` abstraction, representing the root issue plus all descendants and their internal dependencies [cmd/bd/template.go:35-44]().

```mermaid
classDiagram
    class TemplateSubgraph {
        +types.Issue Root
        +types.Issue[] Issues
        +types.Dependency[] Dependencies
        +map[string]*types.Issue IssueMap
        +map[string]formula.VarDef VarDefs
        +string Phase
        +bool Pour
    }
    class CloneOptions {
        +map[string]string Vars
        +string Assignee
        +string Actor
        +bool Ephemeral
        +string Prefix
        +string ParentID
        +string ChildRef
        +string AttachToID
        +types.DependencyType AttachDepType
        +bool RootOnly
    }
    TemplateSubgraph ..> CloneOptions : "used by cloneSubgraph"
```

The function `loadTemplateSubgraph` loads a molecule or proto and all descendants using two complementary strategies with cycle detection [cmd/bd/template.go:83-124]():

- **Explicit Dependency Traversal:** Uses `GetDependentsWithMetadata()` with a filter on `DepParentChild` dependency type [cmd/bd/template.go:138-147]().
- **Hierarchical ID Matching:** Scans for IDs matching the pattern `parentID.N` (e.g., `gt-abc.1`) to catch children missing explicit dependencies [cmd/bd/template.go:172-180]().

This mechanism prevents cycles via a `visited` map to avoid OOM from unbounded recursion [cmd/bd/template.go:104-107]().

---

### Variable Substitution and Instantiation

Template variables use the pattern `{{varName}}` and are substituted in titles, descriptions, and metadata fields during cooking and spawning [cmd/bd/template.go:32-33](), [cmd/bd/cook.go:136-147]().

Instantiation options (`CloneOptions`) allow controlling variable values, assignees, ephemeral flags, ID prefixing, and dynamic bonding attachments (`ParentID`, `ChildRef`, `AttachToID`, and dependency type) [cmd/bd/template.go:53-73]().

Spawning is implemented by `spawnMolecule` and `spawnMoleculeWithOptions`, which wrap `cloneSubgraph` to create real issues from the proto template [cmd/bd/mol.go:70-85]().

---

### Progress Tracking via `bd mol current`

The `bd mol current` command provides a status report of where work stands in a molecule workflow, identifying current, next, completed, blocked, and pending steps [cmd/bd/mol_current.go:40-62]().

Core logic includes:

1. Load molecule subgraph via `loadTemplateSubgraph` [cmd/bd/mol_current.go:168-171]().
2. Analyze step readiness using parallel analysis that considers internal dependencies [cmd/bd/mol_current.go:184-186]().
3. Collect and label steps with statuses: `done`, `current`, `ready`, `blocked`, `pending` [cmd/bd/mol_current.go:194-220]().
4. Sort steps in dependency order for output.
5. Output either summary for large molecules or detailed step-by-step status, controlled by `LargeMoleculeThreshold` (default 100) [cmd/bd/mol_current.go:19-20](), [cmd/bd/mol_current.go:112-115]().

#### Molecule Current Progress Flow Diagram

```mermaid
graph TD
    CLI["bd mol current <id>"] --> LoadSubgraph["loadTemplateSubgraph()"]
    LoadSubgraph --> Analyze["analyzeMoleculeParallel()"]
    Analyze --> LabelSteps["Label steps: done, current, ready, blocked, pending"]
    LabelSteps --> Sort["Sort steps by dependency order"]
    Sort --> Render["Render MoleculeProgress output"]
```

Sources: [cmd/bd/mol_current.go:40-225](), [cmd/bd/template.go:35-124]()

---

## 4. Summary Table: Mapping Natural Language to Code Entities

```mermaid
graph TD
    subgraph NaturalLanguage
        NLFormula["Formula (Template)"]
        NLProto["Proto (Uninstantiated Template)"]
        NLMolecule["Molecule (Instantiated Issue Hierarchy)"]
        NLWisp["Wisp (Ephemeral Molecule)"]
        NLCompound["Compound (Bonded Molecules)"]
        NLBonding["Bonding (Combine Operation)"]
        NLProgress["Progress Tracking"]
    end

    subgraph CodeEntities
        Parser["formula.Parser (internal/formula/parser.go)"]
        FormulaStruct["formula.Formula (internal/formula/types.go)"]
        CookCmd["cookCmd (cmd/bd/cook.go)"]
        LoadSubgraph["loadTemplateSubgraph() (cmd/bd/template.go)"]
        CloneSubgraph["cloneSubgraph() (cmd/bd/template.go)"]
        SpawnMolecule["spawnMolecule() (cmd/bd/mol.go)"]
        WispCmd["wispCmd (cmd/bd/wisp.go)"]
        MolPourCmd["pourCmd (cmd/bd/pour.go)"]
        MolBondCmd["molBondCmd (cmd/bd/mol_bond.go)"]
        MolSquashCmd["molSquashCmd (cmd/bd/mol_squash.go)"]
        MolCurrentCmd["molCurrentCmd (cmd/bd/mol_current.go)"]
    end

    NLFormula --> Parser
    NLFormula --> FormulaStruct
    NLFormula --> CookCmd
    NLProto --> LoadSubgraph
    NLMolecule --> LoadSubgraph
    NLMolecule --> CloneSubgraph
    NLMolecule --> SpawnMolecule
    NLWisp --> WispCmd
    NLMolecule --> MolPourCmd
    NLBonding --> MolBondCmd
    NLMolecule --> MolSquashCmd
    NLProgress --> MolCurrentCmd
```

Sources: [cmd/bd/cook.go:33-88](), [cmd/bd/mol.go:33-85](), [cmd/bd/mol_bond.go:18-75](), [cmd/bd/mol_current.go:40-62](), [cmd/bd/mol_squash.go:17-52](), [cmd/bd/pour.go:22-55](), [cmd/bd/template.go:35-124](), [cmd/bd/wisp.go:29-74](), [internal/formula/parser.go:1-50](), [internal/formula/types.go:65-124]()

---

## 5. Implementation Notes

- **Phases and Ephemeral Flag:** Wisps have `Ephemeral=true` and are excluded from Dolt sync. Poured molecules have `Ephemeral=false` and are synced. Most commands accept flags `--ephemeral` or `--pour` to override default behavior [cmd/bd/mol_bond.go:41-49]().

- **Legacy vs Formula-based Protos:** `bd mol pour` and `bd mol wisp` attempt to interpret the operand as a formula name (to cook inline via `resolveAndCookFormulaWithVars`) or as a legacy proto bead stored in the database [cmd/bd/pour.go:118-153](), [cmd/bd/wisp.go:201-205]().

- **AI Agent Integration:** `bd mol squash` supports a `--summary` flag for external agents (e.g., Claude Code) to provide AI-generated digests, leaving Beads as a pure tool without embedded AI [cmd/bd/mol_squash.go:34-38](), [cmd/bd/mol_squash.go:181-182]().

- **Formula Registry:** The `formula.Parser` searches for formulas in `.beads/formulas/` relative to the project root, current working directory, and search paths [internal/formula/parser.go:1-50](), [cmd/bd/cook.go:154-165]().

Sources: [cmd/bd/cook.go:33-199](), [cmd/bd/mol.go:33-85](), [cmd/bd/mol_bond.go:18-75](), [cmd/bd/mol_current.go:40-225](), [cmd/bd/mol_squash.go:17-182](), [cmd/bd/pour.go:22-153](), [cmd/bd/template.go:35-124](), [cmd/bd/wisp.go:29-210](), [internal/formula/types.go:65-124]()

---

# Page: Sync, Import, and Export Commands

# Sync, Import, and Export Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/conformance/audit_molecule_wisp_batch_iter.go](backend/conformance/audit_molecule_wisp_batch_iter.go)
- [backend/conformance/importer_contract.go](backend/conformance/importer_contract.go)
- [cmd/bd/backup.go](cmd/bd/backup.go)
- [cmd/bd/backup_auto.go](cmd/bd/backup_auto.go)
- [cmd/bd/backup_auto_test.go](cmd/bd/backup_auto_test.go)
- [cmd/bd/backup_dolt.go](cmd/bd/backup_dolt.go)
- [cmd/bd/backup_dolt_test.go](cmd/bd/backup_dolt_test.go)
- [cmd/bd/backup_export.go](cmd/bd/backup_export.go)
- [cmd/bd/backup_restore.go](cmd/bd/backup_restore.go)
- [cmd/bd/backup_restore_test.go](cmd/bd/backup_restore_test.go)
- [cmd/bd/backup_status_test.go](cmd/bd/backup_status_test.go)
- [cmd/bd/backup_test.go](cmd/bd/backup_test.go)
- [cmd/bd/config_get_backup_enabled_embedded_test.go](cmd/bd/config_get_backup_enabled_embedded_test.go)
- [cmd/bd/config_get_backup_enabled_test.go](cmd/bd/config_get_backup_enabled_test.go)
- [cmd/bd/doctor_pollution.go](cmd/bd/doctor_pollution.go)
- [cmd/bd/dolt_autocommit.go](cmd/bd/dolt_autocommit.go)
- [cmd/bd/dolt_autocommit_config.go](cmd/bd/dolt_autocommit_config.go)
- [cmd/bd/dolt_autocommit_integration_test.go](cmd/bd/dolt_autocommit_integration_test.go)
- [cmd/bd/dolt_autocommit_test.go](cmd/bd/dolt_autocommit_test.go)
- [cmd/bd/dolt_autopush.go](cmd/bd/dolt_autopush.go)
- [cmd/bd/dolt_autopush_test.go](cmd/bd/dolt_autopush_test.go)
- [cmd/bd/edit.go](cmd/bd/edit.go)
- [cmd/bd/export.go](cmd/bd/export.go)
- [cmd/bd/export_auto.go](cmd/bd/export_auto.go)
- [cmd/bd/export_auto_missing_store_test.go](cmd/bd/export_auto_missing_store_test.go)
- [cmd/bd/export_auto_test.go](cmd/bd/export_auto_test.go)
- [cmd/bd/import.go](cmd/bd/import.go)
- [cmd/bd/import_chunking_embedded_test.go](cmd/bd/import_chunking_embedded_test.go)
- [cmd/bd/import_chunking_test.go](cmd/bd/import_chunking_test.go)
- [cmd/bd/import_from_jsonl_test.go](cmd/bd/import_from_jsonl_test.go)
- [cmd/bd/import_shared.go](cmd/bd/import_shared.go)
- [cmd/bd/import_shared_unit_test.go](cmd/bd/import_shared_unit_test.go)
- [cmd/bd/init_safety.go](cmd/bd/init_safety.go)
- [cmd/bd/init_safety_help.go](cmd/bd/init_safety_help.go)
- [cmd/bd/init_safety_test.go](cmd/bd/init_safety_test.go)
- [cmd/bd/sync.go](cmd/bd/sync.go)
- [cmd/bd/sync_git.go](cmd/bd/sync_git.go)
- [cmd/bd/sync_git_test.go](cmd/bd/sync_git_test.go)
- [cmd/bd/sync_test.go](cmd/bd/sync_test.go)
- [cmd/bd/test_dolt_server_cgo_test.go](cmd/bd/test_dolt_server_cgo_test.go)
- [cmd/bd/test_helpers_test.go](cmd/bd/test_helpers_test.go)
- [cmd/bd/test_repo_beads_guard_test.go](cmd/bd/test_repo_beads_guard_test.go)
- [docs/RECOVERY.md](docs/RECOVERY.md)
- [internal/storage/batch.go](internal/storage/batch.go)
- [internal/storage/diff_store.go](internal/storage/diff_store.go)
- [internal/storage/directory_size.go](internal/storage/directory_size.go)
- [internal/storage/directory_size_test.go](internal/storage/directory_size_test.go)
- [internal/storage/dolt/active_database_size_test.go](internal/storage/dolt/active_database_size_test.go)
- [internal/storage/dolt/blocked_full_repair_test.go](internal/storage/dolt/blocked_full_repair_test.go)
- [internal/storage/dolt/history.go](internal/storage/dolt/history.go)
- [internal/storage/dolt/versioned.go](internal/storage/dolt/versioned.go)
- [internal/storage/dolt/versioned_test.go](internal/storage/dolt/versioned_test.go)
- [internal/storage/embeddeddolt/active_database_size_test.go](internal/storage/embeddeddolt/active_database_size_test.go)
- [internal/storage/embeddeddolt/reject_stale_upsert_test.go](internal/storage/embeddeddolt/reject_stale_upsert_test.go)
- [internal/storage/issueops/blocked_consistency.go](internal/storage/issueops/blocked_consistency.go)
- [internal/storage/issueops/blocked_consistency_test.go](internal/storage/issueops/blocked_consistency_test.go)
- [internal/storage/issueops/create.go](internal/storage/issueops/create.go)
- [internal/storage/issueops/create_test.go](internal/storage/issueops/create_test.go)
- [internal/storage/leg_contract_wiring_test.go](internal/storage/leg_contract_wiring_test.go)
- [internal/storage/uow/importer_contract_test.go](internal/storage/uow/importer_contract_test.go)
- [internal/storage/uow/importer_uow_test.go](internal/storage/uow/importer_uow_test.go)
- [internal/storage/versioncontrolops/backup.go](internal/storage/versioncontrolops/backup.go)
- [internal/storage/versioncontrolops/backup_test.go](internal/storage/versioncontrolops/backup_test.go)
- [internal/testutil/dockercontext.go](internal/testutil/dockercontext.go)
- [internal/testutil/dockercontext_test.go](internal/testutil/dockercontext_test.go)
- [release-gates/be-358n-hermetic-init-env-metrics-guard-gate.md](release-gates/be-358n-hermetic-init-env-metrics-guard-gate.md)
- [release-gates/be-y1jo-dolt-diff-export-gate.md](release-gates/be-y1jo-dolt-diff-export-gate.md)
- [release-gates/be-yjp4z-viper-singleton-test-isolation-gate.md](release-gates/be-yjp4z-viper-singleton-test-isolation-gate.md)
- [test/docsync/docsync_test.go](test/docsync/docsync_test.go)

</details>



This page provides full technical documentation for Beads' synchronization, data portability, import/export subsystems, automated background tasks (auto-export, autocommit, autopush), and backup/restore workflows. Beads uses a dual-layer strategy combining high-level Git/Dolt federation via `bd sync` and a newline-delimited JSON (JSONL) portability format.

---

## 1. JSONL Portability Format

Beads uses JSONL as its interoperability and offline snapshot format.

- Each line represents a single standalone JSON object mapping to an issue, complete with embedded metadata, labels, comments, and dependency edges [cmd/bd/export.go:27-29](), [cmd/bd/export.go:199-211]().
- Memory records (`bd remember`) are serialized with `"_type":"memory"` and are round-tripped cleanly through export and import pipelines [cmd/bd/import.go:33-35]().
- Canonical exports include a provenance and schema header line (e.g., `_schema: "beads-jsonl/1"`) that is automatically skipped by import routines [cmd/bd/import_from_jsonl_test.go:111-141]().
- Zero-value timestamps are sanitized during serialization to prevent JSON marshaling errors [cmd/bd/export.go:207-210]().

Sources: [cmd/bd/export.go:27-211](), [cmd/bd/import.go:33-55](), [cmd/bd/import_from_jsonl_test.go:111-141]()

---

## 2. Import and Export Commands (`bd import`, `bd export`)

### 2.1 `bd export` Implementation
`bd export` gathers issues from the active storage backend, filtering out ephemeral wisps and infrastructure nodes (such as agents, roles, and messages) by default [cmd/bd/export.go:142-156](). When operating under the proxied server architecture, `runExport` executes inside a read-only transaction (`uow.RunTxRead`) to guarantee snapshot consistency across issues, labels, comments, and dependencies [cmd/bd/export.go:89-100](). File output uses `atomicfile.Create` to perform temp-file writes followed by an atomic rename, preventing truncated output on interruption or crash [cmd/bd/export.go:117-127]().

Sources: [cmd/bd/export.go:22-104](), [cmd/bd/export.go:117-156]()

### 2.2 `bd import` and Chunked SQL Upserts
`bd import` reads JSONL input from stdin, explicit file paths, or the configured `import.path` under `.beads/` [cmd/bd/import.go:25-32](). 

- **Chunked Transactions:** To prevent holding write locks on the underlying database for too long, large imports are split into batches of `importChunkSize` (default 250 issues) with an `importInterChunkPause` (150ms) between transactions [cmd/bd/import_shared.go:21-43]().
- **Stale Guards:** Implements a dual stale-update guard: a pre-filter (`filterStaleImportIssues`) and an in-transaction conditional SQL update (`InsertIssueIfNew` / `RejectStaleUpserts`) that drops incoming rows whose `updated_at` timestamp is older than the stored row [cmd/bd/import_shared.go:123-168](), [internal/storage/issueops/create.go:131-144](). The `--allow-stale` flag bypasses this safeguard to restore older snapshots [cmd/bd/import.go:115-116](), [cmd/bd/import_shared.go:66-72]().

Sources: [cmd/bd/import.go:22-118](), [cmd/bd/import_shared.go:21-176](), [internal/storage/issueops/create.go:131-144]()

### Diagram: Import and Export Data Flow
```mermaid
graph TD
    NaturalLanguageSpace[""Natural Language Space""] --> JSONL_IN[""JSONLInputOrStdin""]
    NaturalLanguageSpace --> JSONL_OUT[""ExportedJSONLFile""]

    CodeEntitySpace[""Code Entity Space (cmd/bd & internal/storage)""] --> RUN_IMPORT[""runImport (import.go)""]
    CodeEntitySpace --> RUN_EXPORT[""runExport (export.go)""]
    CodeEntitySpace --> CORE_IMPORT[""importIssuesCore (import_shared.go)""]
    CodeEntitySpace --> BATCH_WRITE[""CreateIssuesWithFullOptions (issueops/create_batch.go)""]
    CodeEntitySpace --> UPSERT_SQL[""InsertIssueIfNew (issueops/helpers.go)""]
    CodeEntitySpace --> SEARCH_STORE[""SearchIssues (DoltStorage)""]

    JSONL_IN -- "Reads stream" --> RUN_IMPORT
    RUN_IMPORT -- "Parses structs" --> CORE_IMPORT
    CORE_IMPORT -- "Chunks (250 rows)" --> BATCH_WRITE
    BATCH_WRITE -- "UPSERT condition" --> UPSERT_SQL
    UPSERT_SQL -- "Enforces updated_at guard" --> SEARCH_STORE

    SEARCH_STORE -- "Filtered slice" --> RUN_EXPORT
    RUN_EXPORT -- "atomicfile.Create" --> JSONL_OUT
```
Sources: [cmd/bd/import.go:142-165](), [cmd/bd/import_shared.go:138-152](), [cmd/bd/export.go:79-176](), [internal/storage/issueops/create.go:131-144]()

---

## 3. Synchronization and Git Integration (`bd sync`)

### 3.1 `bd sync` Mechanics and Exit Codes
The `bd sync` command executes a multi-attempt pull-merge-push synchronization lifecycle orchestrated by `runSyncLoop`:

1. **Pre-flight Conflict Check:** Queries the database for unmerged conflict tables before initiating network operations [cmd/bd/sync_test.go:189-204]().
2. **Pull & Merge:** Fetches remote changes and merges them into the active branch [cmd/bd/sync.go:153-160]().
3. **Blocked-State Recomputation:** Recomputes `is_blocked` graph properties across issues [cmd/bd/sync.go:164-168]().
4. **Push with Retries:** Publishes local changes, retrying up to `defaultSyncAttempts` (3) times if a push race occurs [cmd/bd/sync.go:47-50]().

The verb returns precise numeric exit codes to let external automation branch without parsing stdout [cmd/bd/sync.go:25-45]():
- `0`: Synced successfully (or no action needed).
- `1`: Transport, auth, or storage error.
- `2` (`ExitSyncConflict`): Merge conflict encountered; halted without pushing.
- `3` (`ExitSyncRetriesExhausted`): Transient push race retries exhausted.
- `4` (`ExitSyncDirtyStuck`): Persistent graph conflict or dirty working set blocking repair.

Sources: [cmd/bd/sync.go:25-170](), [cmd/bd/sync_test.go:189-204]()

### 3.2 Git and Dolt Remote Helpers
Git integration helpers handle remote URL translation and data reference discovery:
- `gitURLToDoltRemote` converts standard HTTPS, SSH, and SCP-style Git remotes into Dolt-compatible remote URIs (prefixed with `git+`) [cmd/bd/sync_git.go:136-138]().
- `gitRemoteHasDoltDataRef` probes remotes for `refs/dolt/data` using `git ls-remote` with a 10-second timeout [cmd/bd/sync_git.go:100-125]().

Sources: [cmd/bd/sync_git.go:100-138]()

### Diagram: `bd sync` Execution Flow
```mermaid
graph TD
    NaturalLanguageSpace[""Natural Language Space""] --> USER_CMD[""User bd sync Command""]

    CodeEntitySpace[""Code Entity Space (cmd/bd)""] --> SYNC_MAIN[""runSyncLoop (sync.go)""]
    CodeEntitySpace --> PULL_OP[""pull (versioncontrolops)""]
    CodeEntitySpace --> CONFLICT_CHECK[""conflicts (issueops)""]
    CodeEntitySpace --> RECOMPUTE_OP[""recompute (blocked_consistency)""]
    CodeEntitySpace --> PUSH_OP[""push (versioncontrolops)""]

    USER_CMD -- "Invokes" --> SYNC_MAIN
    SYNC_MAIN -- "1. Pre-flight check" --> CONFLICT_CHECK
    CONFLICT_CHECK -- "No conflicts" --> PULL_OP
    PULL_OP -- "2. Pull remote" --> RECOMPUTE_OP
    RECOMPUTE_OP -- "3. Recompute graph" --> PUSH_OP
    PUSH_OP -- "4. Push / Retry (max 3)" --> SYNC_MAIN
```
Sources: [cmd/bd/sync.go:25-170](), [cmd/bd/sync_test.go:159-184]()

---

## 4. Auto-Commit, Auto-Push, and Auto-Export

Beads supports background automation features configured via project settings:

- **Auto-Export (`maybeAutoExport`):** Periodically serializes issue state into a git-tracked JSONL file [cmd/bd/export_auto.go:65-71](). It uses change detection via `storeStateHash` and respects `export.interval` (default 60s) [cmd/bd/export_auto.go:108-123](). For performance, it attempts an incremental re-encode using `dolt_diff()`, falling back to a full export if changed rows exceed `incrementalExportThreshold` (5000) [cmd/bd/export_auto.go:25-30](), [cmd/bd/export_auto.go:170-176]().
- **Autocommit & Autopush:** Automatically commits uncommitted table edits and pushes them upstream when configured.

Sources: [cmd/bd/export_auto.go:25-176]()

---

## 5. Backup, Restore, and Auto-Import

### 5.1 `bd backup` and `bd restore`
- **Backup (`runBackupExport`):** Uses Dolt's native storage backup capabilities to export full commit history and branch data into `.beads/backup/`, tracking watermarks in `backup_state.json` [cmd/bd/backup_export.go:19-23](), [cmd/bd/backup_export.go:127-155]().
- **Restore (`runBackupRestore`):** Restores a database from a Dolt backup directory [cmd/bd/backup_restore.go:20-32](). Post-restore execution invokes `syncProjectIDFromDB` to synchronize metadata identifiers [cmd/bd/backup_restore.go:100-105]().

Sources: [cmd/bd/backup_export.go:19-185](), [cmd/bd/backup_restore.go:20-159]()

### 5.2 Auto-Import Upgrade Recovery
The auto-import subsystem bootstraps newly initialized databases from legacy JSONL persistence files. It relies on a stamp file (`.beads/.auto-import-issues.jsonl`) to ensure execution occurs exactly once, applying `ConflictSkip: true` to prevent overwriting concurrently created local issues [cmd/bd/import_shared.go:60-65]().

Sources: [cmd/bd/import_shared.go:60-65]()

---

# Page: Maintenance and Admin Commands

# Maintenance and Admin Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.test-skip](.test-skip)
- [cmd/bd/admin.go](cmd/bd/admin.go)
- [cmd/bd/branch.go](cmd/bd/branch.go)
- [cmd/bd/cleanup.go](cmd/bd/cleanup.go)
- [cmd/bd/compact.go](cmd/bd/compact.go)
- [cmd/bd/compact_dolt.go](cmd/bd/compact_dolt.go)
- [cmd/bd/create_notes_test.go](cmd/bd/create_notes_test.go)
- [cmd/bd/detect_pollution.go](cmd/bd/detect_pollution.go)
- [cmd/bd/diff.go](cmd/bd/diff.go)
- [cmd/bd/doctor/hooks_path_test.go](cmd/bd/doctor/hooks_path_test.go)
- [cmd/bd/dolt_embedded_test.go](cmd/bd/dolt_embedded_test.go)
- [cmd/bd/duplicate.go](cmd/bd/duplicate.go)
- [cmd/bd/duplicates.go](cmd/bd/duplicates.go)
- [cmd/bd/duplicates_test.go](cmd/bd/duplicates_test.go)
- [cmd/bd/epic_test.go](cmd/bd/epic_test.go)
- [cmd/bd/flatten.go](cmd/bd/flatten.go)
- [cmd/bd/flatten_embedded_test.go](cmd/bd/flatten_embedded_test.go)
- [cmd/bd/gc.go](cmd/bd/gc.go)
- [cmd/bd/gc_embedded_test.go](cmd/bd/gc_embedded_test.go)
- [cmd/bd/gc_prune.go](cmd/bd/gc_prune.go)
- [cmd/bd/gc_prune_test.go](cmd/bd/gc_prune_test.go)
- [cmd/bd/history.go](cmd/bd/history.go)
- [cmd/bd/history_embedded_test.go](cmd/bd/history_embedded_test.go)
- [cmd/bd/lint_embedded_test.go](cmd/bd/lint_embedded_test.go)
- [cmd/bd/purge_embedded_test.go](cmd/bd/purge_embedded_test.go)
- [cmd/bd/relate.go](cmd/bd/relate.go)
- [cmd/bd/rename_prefix.go](cmd/bd/rename_prefix.go)
- [cmd/bd/rename_prefix_embedded_test.go](cmd/bd/rename_prefix_embedded_test.go)
- [cmd/bd/rename_prefix_repair_test.go](cmd/bd/rename_prefix_repair_test.go)
- [cmd/bd/rename_prefix_rewrite_test.go](cmd/bd/rename_prefix_rewrite_test.go)
- [cmd/bd/rename_prefix_test.go](cmd/bd/rename_prefix_test.go)
- [cmd/bd/repair_deps_test.go](cmd/bd/repair_deps_test.go)
- [cmd/bd/repo.go](cmd/bd/repo.go)
- [cmd/bd/reset.go](cmd/bd/reset.go)
- [cmd/bd/reset_global_guard_test.go](cmd/bd/reset_global_guard_test.go)
- [cmd/bd/reset_hook_ownership_test.go](cmd/bd/reset_hook_ownership_test.go)
- [cmd/bd/sql.go](cmd/bd/sql.go)
- [cmd/bd/sql_proxied_server.go](cmd/bd/sql_proxied_server.go)
- [cmd/bd/stale.go](cmd/bd/stale.go)
- [cmd/bd/status.go](cmd/bd/status.go)
- [cmd/bd/status_embedded_test.go](cmd/bd/status_embedded_test.go)
- [cmd/bd/status_test.go](cmd/bd/status_test.go)
- [cmd/bd/storage_chain.go](cmd/bd/storage_chain.go)
- [cmd/bd/storage_chain_test.go](cmd/bd/storage_chain_test.go)
- [cmd/bd/types_embedded_test.go](cmd/bd/types_embedded_test.go)
- [cmd/bd/uninstall_config_test.go](cmd/bd/uninstall_config_test.go)
- [cmd/bd/vc.go](cmd/bd/vc.go)
- [cmd/bd/vc_recompute_test.go](cmd/bd/vc_recompute_test.go)
- [docs/recovery/uninstalling.md](docs/recovery/uninstalling.md)
- [internal/molecules/molecules.go](internal/molecules/molecules.go)
- [internal/molecules/molecules_test.go](internal/molecules/molecules_test.go)
- [internal/storage/dolt/commit_all_test.go](internal/storage/dolt/commit_all_test.go)
- [internal/storage/dolt/merge_strategy_test.go](internal/storage/dolt/merge_strategy_test.go)
- [internal/storage/dolt/prune_remote_refs_test.go](internal/storage/dolt/prune_remote_refs_test.go)
- [internal/storage/embeddeddolt/commit_all_cgo_test.go](internal/storage/embeddeddolt/commit_all_cgo_test.go)
- [internal/storage/embeddeddolt/federation.go](internal/storage/embeddeddolt/federation.go)
- [internal/storage/embeddeddolt/federation_credentials_test.go](internal/storage/embeddeddolt/federation_credentials_test.go)
- [internal/storage/embeddeddolt/merge_strategy_test.go](internal/storage/embeddeddolt/merge_strategy_test.go)
- [internal/storage/embeddeddolt/version_control.go](internal/storage/embeddeddolt/version_control.go)
- [internal/storage/issueops/epic_closure.go](internal/storage/issueops/epic_closure.go)
- [internal/storage/version_control.go](internal/storage/version_control.go)
- [internal/storage/versioncontrolops/compact.go](internal/storage/versioncontrolops/compact.go)
- [internal/storage/versioncontrolops/flatten.go](internal/storage/versioncontrolops/flatten.go)
- [internal/storage/versioncontrolops/remoterefs.go](internal/storage/versioncontrolops/remoterefs.go)
- [internal/storage/versioncontrolops/version_control.go](internal/storage/versioncontrolops/version_control.go)

</details>



Maintenance and administrative commands in Beads provide essential tools for database optimization, data integrity validation, schema migrations, and advanced diagnostics. These commands are primarily used by project maintainers and administrators to ensure the long-term health, performance, and consistency of the Dolt storage backend and the Beads issue tracking system.

---

## 1. Compaction and Space Optimization

Beads offers multiple approaches to reclaim disk space and manage database growth:
- **Semantic Compaction (`bd compact`):** Summarizes old closed issues by replacing verbose content with concise summaries, shrinking database text size while preserving issue metadata [cmd/bd/compact.go:39-48]().
- **Dolt Commit Compaction (`bd compact --dolt` / `bd flatten`):** Squashes old Dolt version history commits into a single base commit to reduce repository size [cmd/bd/compact_dolt.go:18-44]().
- **Physical Garbage Collection (`bd gc`):** Prunes unreachable data and runs Dolt garbage collection to free disk space [cmd/bd/compact_dolt.go:189-194]().

### `bd compact`

The `bd compact` command performs semantic compaction or Dolt commit squashing depending on flags [cmd/bd/compact.go:39-84](), [cmd/bd/compact_dolt.go:18-44]().

#### Key Operational Modes
- **Analyze (`--analyze`):** Exports candidates for agent review without modifying data [cmd/bd/compact.go:50]().
- **Apply (`--apply`):** Accepts an agent-provided summary for a specific issue ID (`--id` and `--summary`) [cmd/bd/compact.go:51, 73-74]().
- **Auto (`--auto`):** AI-powered semantic compaction requiring API keys (`ANTHROPIC_API_KEY`, `MINIMAX_API_KEY`, or `ai.api_key`) [cmd/bd/compact.go:52, 176-179]().
- **Dolt (`--dolt`):** Squashes old commit history or runs `DoltGC` on the `.beads/dolt` directory [cmd/bd/compact.go:59-64](), [cmd/bd/compact_dolt.go:171-194]().

Diagram: CLI-to-Code Mapping for Compaction Services
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
    CLI_Compact["bd compact --auto"]
    CLI_Dolt["bd compact --dolt"]
    CLI_GC["bd gc"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    CompactorEngine["compact.Compactor"]
    DoltCompactor["storage.Compactor"]
    DoltGC["storage.GarbageCollector"]
    Store["storage.DoltStorage"]
    end

    CLI_Compact -->|calls| CompactorEngine
    CompactorEngine -->|reads/writes| Store
    CLI_Dolt -->|calls| DoltCompactor
    DoltCompactor -->|updates| Store
    CLI_GC -->|invokes| DoltGC
    DoltGC -->|prunes| Store
```
Sources: [cmd/bd/compact.go:39-84](), [cmd/bd/compact_dolt.go:18-44]()

---

## 2. Database Migration, Cleanup, and Reset

### `bd migrate`

The `bd migrate` command manages database schema migrations, metadata updates, and version upgrades across different Beads releases. It verifies metadata like `bd_version`, `repo_id`, and `clone_id`, and automatically initializes missing configuration cells such as `issue_prefix`.

### `bd cleanup`

The `bd cleanup` command permanently deletes closed issues to reduce database size [cmd/bd/cleanup.go:21-26]().
- **Flags:** `--older-than <days>`, `--ephemeral` (for closed wisps), `--cascade` (for dependent issues), and `--force` [cmd/bd/cleanup.go:187-192]().
- **Safety:** Pinned issues are automatically protected and skipped from cleanup sweeps [cmd/bd/cleanup.go:104-113]().

### `bd reset`

The `bd reset` command removes all local Beads data, configuration directories (`.beads`), sync worktrees, and managed Git hooks [cmd/bd/reset.go:17-26]().
- By default, `bd reset` runs in dry-run preview mode [cmd/bd/reset.go:27](). `--force` is required to execute deletion [cmd/bd/reset.go:39]().
- **Safety Check (`refuseGlobalBeadsDir`):** Prevents repo-scoped resets from accidentally destroying user-global `~/.beads` directories when run outside a project workspace [cmd/bd/reset.go:185-200]().

Diagram: Reset Pipeline Architecture
```mermaid
graph TD
    ResetCLI["runReset"] --> FindDir["beads.FindBeadsDir"]
    FindDir --> CheckGlobal["refuseGlobalBeadsDir"]
    CheckGlobal --> Collect["collectResetItems"]
    Collect --> Perform["performReset"]
```
Sources: [cmd/bd/cleanup.go:21-50](), [cmd/bd/reset.go:17-103]()

---

## 3. Data Integrity, Duplicates, Renaming, and Repair

### `bd rename-prefix`

Globally renames the prefix portion of all issue IDs and updates text references across all database fields [cmd/bd/rename_prefix.go:23-28]().
- Enforces strict prefix syntax rules (lowercase letters, numbers, must end with a hyphen) [cmd/bd/rename_prefix.go:36-40]().
- Detects multiple prefixes (corrupted databases) and supports `--repair` to consolidate them [cmd/bd/rename_prefix.go:42-45, 101-117]().

### `bd duplicates`

Finds and groups issues with identical content hashes (title, description, design, acceptance criteria) [cmd/bd/duplicates.go:14-19]().
- Suggests merge targets based on reference counts and lexicographical ID order [cmd/bd/duplicates.go:20-23]().
- Supports `--auto-merge` and `--dry-run` to execute or preview consolidation [cmd/bd/duplicates.go:25-27, 63-66]().

### `bd validate`, `bd repair-deps`, `bd orphans`, and `bd renumber`

- **`bd validate`:** Checks internal consistency of issues, dependency graphs, and detects cycles or structural anomalies.
- **`bd repair-deps`:** Automatically fixes broken dependency links and missing back-references.
- **`bd orphans`:** Scans for orphaned issues or wisps lacking valid parent-child associations or molecule bindings.
- **`bd renumber`:** Reassigns sequential IDs to resolve gaps or sequence conflicts.

Diagram: Duplicate Detection and Resolution Flow
```mermaid
graph TD
    DupCLI["duplicatesCmd"] --> Search["store.SearchIssues"]
    Search --> Group["findDuplicateGroups"]
    Group --> Scores["buildStructuralScores"]
    Scores --> Merge["executeDuplicateMerges"]
```
Sources: [cmd/bd/rename_prefix.go:23-52](), [cmd/bd/duplicates.go:14-68]()

---

## 4. Version Control, History, and Raw SQL

### `bd vc merge`

Manages version control merges between branches within the Dolt database. Supports conflict resolution strategies (`--strategy ours` or `--strategy theirs`) via `storage.StrategicMerger` [cmd/bd/vc.go:61-100]().

### `bd sql`

Executes raw SQL queries directly against the underlying Dolt database engine [cmd/bd/sql.go:14-18]().
- Read queries (`SELECT`, `SHOW`, etc.) return formatted tables, CSV (`--csv`), or JSON [cmd/bd/sql.go:74-144]().
- Write queries report rows affected [cmd/bd/sql.go:211-225]().
- Relies on `storage.RawDBAccessor` to access the underlying `*sql.DB` instance [cmd/bd/sql.go:63-67]().

### `bd history`, `bd repo`, and Views (`bd stale`, `bd status`)

- **`bd history`:** Displays chronological audit trails of issue modifications from Dolt version commits.
- **`bd repo`:** Manages multi-repository hydration settings in `.beads/config.yaml` (`bd repo add`, `bd repo list`, `bd repo remove`) [cmd/bd/repo.go:18-40]().
- **`bd stale` & `bd status`:** Diagnostic views tracking un-updated issues and database statistics [cmd/bd/stale.go:14-22](), [cmd/bd/status.go:36-42]().

Diagram: Admin Commands and Storage Capability Interfaces
```mermaid
classDiagram
    class sqlCmd {
        +UnderlyingDB()
        +QueryContext()
        +ExecContext()
    }
    class vcMergeCmd {
        +MergeWithStrategy()
    }
    class repoCmd {
        +AddRepo()
        +RemoveRepo()
        +ListRepos()
    }
    class RawDBAccessor {
        <<interface>>
        +UnderlyingDB() *sql.DB
    }
    class StrategicMerger {
        <<interface>>
        +MergeWithStrategy()
    }

    sqlCmd ..> RawDBAccessor
    vcMergeCmd ..> StrategicMerger
```
Sources: [cmd/bd/vc.go:61-100](), [cmd/bd/sql.go:14-67](), [cmd/bd/repo.go:18-40]()

---

# Page: Workspace Setup and Configuration

# Workspace Setup and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/bd/audit.go](cmd/bd/audit.go)
- [cmd/bd/auto_import_upgrade.go](cmd/bd/auto_import_upgrade.go)
- [cmd/bd/auto_import_upgrade_test.go](cmd/bd/auto_import_upgrade_test.go)
- [cmd/bd/auto_import_upgrade_unit_test.go](cmd/bd/auto_import_upgrade_unit_test.go)
- [cmd/bd/bootstrap.go](cmd/bd/bootstrap.go)
- [cmd/bd/bootstrap_guard_test.go](cmd/bd/bootstrap_guard_test.go)
- [cmd/bd/bootstrap_noninteractive_test.go](cmd/bd/bootstrap_noninteractive_test.go)
- [cmd/bd/bootstrap_test.go](cmd/bd/bootstrap_test.go)
- [cmd/bd/config.go](cmd/bd/config.go)
- [cmd/bd/config_setmany_test.go](cmd/bd/config_setmany_test.go)
- [cmd/bd/config_test.go](cmd/bd/config_test.go)
- [cmd/bd/config_validate_key_test.go](cmd/bd/config_validate_key_test.go)
- [cmd/bd/migrate_force_test.go](cmd/bd/migrate_force_test.go)
- [cmd/bd/prompt.go](cmd/bd/prompt.go)
- [internal/audit/audit.go](internal/audit/audit.go)
- [internal/audit/audit_test.go](internal/audit/audit_test.go)
- [internal/audit/concurrency_test.go](internal/audit/concurrency_test.go)
- [internal/config/config.go](internal/config/config.go)
- [internal/config/config_test.go](internal/config/config_test.go)
- [internal/config/sync.go](internal/config/sync.go)
- [internal/config/sync_test.go](internal/config/sync_test.go)
- [internal/config/yaml_config.go](internal/config/yaml_config.go)
- [internal/config/yaml_config_test.go](internal/config/yaml_config_test.go)

</details>



This section covers the lifecycle of a Beads workspace, from initial creation and health monitoring to the multi-layered configuration system that governs tool behavior. For detailed technical exploration, refer to the child pages:
- [Initialization and Doctor](#4.1)
- [Configuration System](#4.2)
- [Git Hooks and Version Tracking](#4.3)

---

## Overview

A Beads workspace is defined by the presence of a `.beads/` directory within a project root [internal/config/config.go:157-160](). This directory contains the database backend, configuration files (`metadata.json` and `config.yaml`), and runtime state. The system includes automated workspace health diagnostics via `bd doctor` and non-destructive recovery via `bd bootstrap` [cmd/bd/bootstrap.go:101-130]().

### Workspace Entity Map

This diagram bridges natural language workspace setup concepts to their implementing code entities.

**Workspace Entity Map**

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Init["Initialization_and_Bootstrap"]
        Health["Workspace_Diagnostics"]
        Config["Configuration_Management"]
        Hooks["Git_Hook_Integration"]
    end

    subgraph "Code_Entity_Space"
        InitCmd["cmd/bd/init.go::initCmd"]
        BootstrapCmd["cmd/bd/bootstrap.go::bootstrapCmd"]
        DoctorCmd["cmd/bd/doctor.go::doctorCmd"]
        ConfigViper["internal/config/config.go::Initialize"]
        ConfigSet["cmd/bd/config.go::configSetCmd"]
    end

    Init --> InitCmd
    Init --> BootstrapCmd
    Health --> DoctorCmd
    Config --> ConfigViper
    Config --> ConfigSet
```

Sources: [cmd/bd/init.go:1-112](), [cmd/bd/bootstrap.go:101-130](), [internal/config/config.go:56-70](), [cmd/bd/config.go:118-124]()

---

## Initialization and Doctor

The workspace initialization pipeline (`bd init` / `bd bootstrap`) sets up database backends, config files, and directory layouts. The `bd bootstrap` command provides non-destructive setup for fresh clones, supporting automated detection of remotes, JSONL backups, or embedded storage [cmd/bd/bootstrap.go:101-130]().

The `bd doctor` diagnostic framework scans workspace health and offers automated fixes for environmental issues or missing metadata.

For deep technical details, see [Initialization and Doctor](#4.1).

Sources: [cmd/bd/init.go:1-150](), [cmd/bd/bootstrap.go:101-130](), [cmd/bd/init_test.go:137-174]()

---

## Configuration System

Beads uses a two-layer configuration architecture combining tool-level Viper configuration (flags, environment variables, and `config.yaml` files) with project-level key-value settings stored directly in the database via `bd config` [cmd/bd/config.go:24-30](). 

Startup configurations and sensitive credentials (such as API tokens) are strictly segregated into YAML-only keys to prevent leakage when databases are pushed to remotes [internal/config/yaml_config.go:16-107](), [internal/config/yaml_config.go:164-179]().

### Configuration Subsystem Mapping

This diagram maps configuration management concepts to their underlying code entities.

**Configuration Subsystem Mapping**

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Precedence["Multi_Layer_Precedence"]
        YamlKeys["Startup_YAML_Only_Keys"]
        Secrets["Secret_Key_Protection"]
    end

    subgraph "Code_Entity_Space"
        ViperInit["internal/config/config.go::Initialize"]
        YamlCheck["internal/config/yaml_config.go::IsYamlOnlyKey"]
        SecretCheck["internal/config/yaml_config.go::IsSecretKey"]
    end

    Precedence --> ViperInit
    YamlKeys --> YamlCheck
    Secrets --> SecretCheck
```

Sources: [internal/config/config.go:56-97](), [internal/config/yaml_config.go:16-126](), [internal/config/yaml_config.go:164-179]()

For comprehensive details on config keys, precedence rules, and the `bd config` interface, see [Configuration System](#4.2).

---

## Git Hooks and Version Tracking

Beads integrates with Git lifecycle events (`pre-commit`, `post-merge`, `pre-push`, and `post-checkout`) to maintain synchronization and enforce workspace invariants. Version tracking via git-ignored local metadata files detects binary updates and triggers automatic migrations or recovery flows on startup.

For full operational details on Git hooks, hook runners, version tracking, and the `bd upgrade` command, see [Git Hooks and Version Tracking](#4.3).

Sources: [internal/configfile/configfile.go:65-70](), [cmd/bd/main.go:49-74]()

---

This page serves as the parent overview of workspace setup topics. For deep technical exploration, follow the child page links below:

- [Initialization and Doctor](#4.1)
- [Configuration System](#4.2)
- [Git Hooks and Version Tracking](#4.3)

---

# Page: Initialization and Doctor

# Initialization and Doctor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/test-strategy.md](.claude/test-strategy.md)
- [cmd/bd/config_worktree_test.go](cmd/bd/config_worktree_test.go)
- [cmd/bd/doctor.go](cmd/bd/doctor.go)
- [cmd/bd/doctor/agent.go](cmd/bd/doctor/agent.go)
- [cmd/bd/doctor/agent_test.go](cmd/bd/doctor/agent_test.go)
- [cmd/bd/doctor/artifacts.go](cmd/bd/doctor/artifacts.go)
- [cmd/bd/doctor/artifacts_test.go](cmd/bd/doctor/artifacts_test.go)
- [cmd/bd/doctor/backend.go](cmd/bd/doctor/backend.go)
- [cmd/bd/doctor/bare_parent_fallback_test.go](cmd/bd/doctor/bare_parent_fallback_test.go)
- [cmd/bd/doctor/claude.go](cmd/bd/doctor/claude.go)
- [cmd/bd/doctor/claude_test.go](cmd/bd/doctor/claude_test.go)
- [cmd/bd/doctor/config_values.go](cmd/bd/doctor/config_values.go)
- [cmd/bd/doctor/config_values_test.go](cmd/bd/doctor/config_values_test.go)
- [cmd/bd/doctor/cross_table.go](cmd/bd/doctor/cross_table.go)
- [cmd/bd/doctor/database.go](cmd/bd/doctor/database.go)
- [cmd/bd/doctor/database_test.go](cmd/bd/doctor/database_test.go)
- [cmd/bd/doctor/dep_keys.go](cmd/bd/doctor/dep_keys.go)
- [cmd/bd/doctor/dolt.go](cmd/bd/doctor/dolt.go)
- [cmd/bd/doctor/dolt_test.go](cmd/bd/doctor/dolt_test.go)
- [cmd/bd/doctor/federation.go](cmd/bd/doctor/federation.go)
- [cmd/bd/doctor/fix/artifacts.go](cmd/bd/doctor/fix/artifacts.go)
- [cmd/bd/doctor/fix/artifacts_test.go](cmd/bd/doctor/fix/artifacts_test.go)
- [cmd/bd/doctor/fix/config_values.go](cmd/bd/doctor/fix/config_values.go)
- [cmd/bd/doctor/fix/database_integrity.go](cmd/bd/doctor/fix/database_integrity.go)
- [cmd/bd/doctor/fix/dep_keys_test.go](cmd/bd/doctor/fix/dep_keys_test.go)
- [cmd/bd/doctor/fix/maintenance.go](cmd/bd/doctor/fix/maintenance.go)
- [cmd/bd/doctor/fix/maintenance_cgo_test.go](cmd/bd/doctor/fix/maintenance_cgo_test.go)
- [cmd/bd/doctor/fix/metadata_dolt_test.go](cmd/bd/doctor/fix/metadata_dolt_test.go)
- [cmd/bd/doctor/fix/migrate.go](cmd/bd/doctor/fix/migrate.go)
- [cmd/bd/doctor/fix/migrate_import_test.go](cmd/bd/doctor/fix/migrate_import_test.go)
- [cmd/bd/doctor/fix/remotes_test.go](cmd/bd/doctor/fix/remotes_test.go)
- [cmd/bd/doctor/git.go](cmd/bd/doctor/git.go)
- [cmd/bd/doctor/git_test.go](cmd/bd/doctor/git_test.go)
- [cmd/bd/doctor/gitignore.go](cmd/bd/doctor/gitignore.go)
- [cmd/bd/doctor/gitignore_test.go](cmd/bd/doctor/gitignore_test.go)
- [cmd/bd/doctor/installation.go](cmd/bd/doctor/installation.go)
- [cmd/bd/doctor/installation_test.go](cmd/bd/doctor/installation_test.go)
- [cmd/bd/doctor/integrity.go](cmd/bd/doctor/integrity.go)
- [cmd/bd/doctor/integrity_test.go](cmd/bd/doctor/integrity_test.go)
- [cmd/bd/doctor/maintenance.go](cmd/bd/doctor/maintenance.go)
- [cmd/bd/doctor/maintenance_cgo_test.go](cmd/bd/doctor/maintenance_cgo_test.go)
- [cmd/bd/doctor/maintenance_test.go](cmd/bd/doctor/maintenance_test.go)
- [cmd/bd/doctor/migration_validation.go](cmd/bd/doctor/migration_validation.go)
- [cmd/bd/doctor/migration_validation_test.go](cmd/bd/doctor/migration_validation_test.go)
- [cmd/bd/doctor/perf_dolt.go](cmd/bd/doctor/perf_dolt.go)
- [cmd/bd/doctor/perf_dolt_test.go](cmd/bd/doctor/perf_dolt_test.go)
- [cmd/bd/doctor/quick_test.go](cmd/bd/doctor/quick_test.go)
- [cmd/bd/doctor/server.go](cmd/bd/doctor/server.go)
- [cmd/bd/doctor/server_backend_test.go](cmd/bd/doctor/server_backend_test.go)
- [cmd/bd/doctor/server_test.go](cmd/bd/doctor/server_test.go)
- [cmd/bd/doctor/shared_store.go](cmd/bd/doctor/shared_store.go)
- [cmd/bd/doctor/shared_store_test.go](cmd/bd/doctor/shared_store_test.go)
- [cmd/bd/doctor/validation_test.go](cmd/bd/doctor/validation_test.go)
- [cmd/bd/doctor/version.go](cmd/bd/doctor/version.go)
- [cmd/bd/doctor/version_test.go](cmd/bd/doctor/version_test.go)
- [cmd/bd/doctor_agent.go](cmd/bd/doctor_agent.go)
- [cmd/bd/doctor_artifacts.go](cmd/bd/doctor_artifacts.go)
- [cmd/bd/doctor_fix.go](cmd/bd/doctor_fix.go)
- [cmd/bd/doctor_health.go](cmd/bd/doctor_health.go)
- [cmd/bd/doctor_health_smoke_test.go](cmd/bd/doctor_health_smoke_test.go)
- [cmd/bd/doctor_test.go](cmd/bd/doctor_test.go)
- [cmd/bd/doctor_validate.go](cmd/bd/doctor_validate.go)
- [cmd/bd/doctor_validate_test.go](cmd/bd/doctor_validate_test.go)
- [cmd/bd/preflight.go](cmd/bd/preflight.go)
- [cmd/bd/preflight_test.go](cmd/bd/preflight_test.go)
- [cmd/bd/thanks.go](cmd/bd/thanks.go)
- [engdocs/messaging.md](engdocs/messaging.md)
- [internal/beads/sqlite_database_path_test.go](internal/beads/sqlite_database_path_test.go)
- [internal/git/gitdir_test.go](internal/git/gitdir_test.go)
- [internal/storage/dolt/filters_test.go](internal/storage/dolt/filters_test.go)
- [internal/storage/dolt/mixed_table_lifecycle_test.go](internal/storage/dolt/mixed_table_lifecycle_test.go)

</details>



The `bd init`, `bd bootstrap`, and `bd doctor` commands form the foundational grounding and health-management subsystem of Beads. While `bd init` provisions a brand-new workspace [cmd/bd/init.go:35-140](), `bd bootstrap` offers a non-destructive database setup for fresh clones and recovery [cmd/bd/bootstrap.go:101-130](), and `bd doctor` serves as a comprehensive diagnostic and auto-fix framework [cmd/bd/doctor.go:68-158](), [cmd/bd/doctor_fix.go:56-111]().

---

## Workspace Initialization: `bd init` and `bd bootstrap`

The `bd init` command sets up Beads in the current directory by creating the `.beads/` directory, initializing the Dolt database backend, configuring metadata, and grooming environment settings including Git hooks and `.gitignore` management [cmd/bd/init.go:35-140]().

### Initialization Pipeline (`bd init`) Detail

1. **Safety Guards**  
   `bd init` first checks if a `.beads/` directory or Dolt database already exists to prevent destructive overwrites. Without explicit flags like `--force`, it aborts if prior initialization is detected [cmd/bd/init.go:101-109](). The `--init-if-missing` flag provides idempotency for scripting [cmd/bd/init.go:231-236]().

2. **Path Resolution**  
   Beads uses well-defined internal path resolution to anchor its data and metadata in `.beads/` at the project root [internal/configfile/configfile.go:36](), [cmd/bd/doctor/gitignore.go:12-14]().

3. **Storage Setup**  
   The core storage mechanism initialized is the Dolt database backend (`.beads/dolt/`). `bd init` provisions the initial schema, applies migrations, and sets a unique issue prefix [internal/configfile/configfile.go:21-22](), [internal/configfile/configfile.go:41-51]().

4. **Metadata Injection**  
   Metadata such as the sanitized `issue_prefix` and a UUID `ProjectID` are injected into Dolt storage configuration and `.beads/metadata.json` [cmd/bd/init.go:80-112](), [cmd/bd/init.go:140-165]().

5. **Environment Grooming**  
   * **`.beads/.gitignore`**: Canonical ignore patterns are ensured via `EnsureGitignoreForBeadsDir` [cmd/bd/doctor/gitignore.go:183-229](), excluding Dolt internals (`dolt/`, `embeddeddolt/`, `proxieddb/`), SQLite/ephemeral files, sockets (`bd.sock`), and lockfiles [cmd/bd/doctor/gitignore.go:12-94](). It is updated append-only to preserve local user additions [cmd/bd/doctor/gitignore.go:183-229]().  
   * **Git Hooks**: Recommended hooks are installed to automate synchronization [cmd/bd/init.go:79]().

### Non-Destructive Recovery: `bd bootstrap`

Unlike `bd init --force`, `bd bootstrap` never deletes existing issues [cmd/bd/bootstrap.go:101-130](). It auto-detects the appropriate action:
- If `sync.remote` is configured, it clones from the remote.
- If git origin has Dolt data (`refs/dolt/data`), it clones from git [cmd/bd/bootstrap.go:152-176]().
- If a backup exists in `.beads/backup/*.jsonl`, it restores from backup.
- If no database exists, it creates a fresh one.

Sources: [cmd/bd/init.go:35-165](), [cmd/bd/bootstrap.go:101-190](), [cmd/bd/doctor/gitignore.go:12-229](), [internal/configfile/configfile.go:21-51]().

---

### Initialization and Bootstrap Flow Diagram

Title: `bd init` and `bd bootstrap` Pipeline
```mermaid
graph TD
  subgraph "CLI_Layer"
    INIT["initCmd"]
    BOOT["bootstrapCmd"]
  end

  subgraph "Path_and_Env_Resolution"
    INIT --> PATH_RESOLVE["ResolveBeadsDirForRepo"]
    BOOT --> BOOT_DETECT["detectBootstrapAction"]
  end

  subgraph "Safety_Checks"
    PATH_RESOLVE --> CHECK_EXISTING["CheckExistingBeadsDir"]
    CHECK_EXISTING -- "If exists & no --force" --> ABORT["AbortInit"]
  end

  subgraph "Storage_Setup"
    CHECK_EXISTING -- "Proceed" --> DOLT_INIT["dolt.NewFromConfigWithCLIOptions"]
    BOOT_DETECT -- "Action: init/restore" --> DOLT_INIT
    DOLT_INIT --> DOLT_DB[".beads/dolt/ directory initialized"]
    DOLT_INIT --> METADATA_WRITE["resolveInitProjectID"]
  end

  subgraph "Environment_Setup"
    METADATA_WRITE --> GITIGNORE["EnsureGitignoreForBeadsDir"]
    METADATA_WRITE --> GIT_HOOKS["InstallGitHooks"]
    GITIGNORE --> GITIGNORE_FILE[".beads/.gitignore file"]
    GIT_HOOKS --> HOOKS_DIR[".git/hooks/*"]
  end
```
Sources: [cmd/bd/init.go:35-165](), [cmd/bd/bootstrap.go:101-190](), [cmd/bd/doctor/gitignore.go:183-229]().

---

## Diagnostic Framework: `bd doctor`

The `bd doctor` command implements a diagnostic, auditing, and optional auto-fix framework [cmd/bd/doctor.go:68-158](). Each check returns a `doctorCheck` struct containing a status: `statusOK`, `statusWarning`, or `statusError` [cmd/bd/doctor.go:20-33]().

### Check Categories and Responsibilities

| Category       | Responsibility                                            | Representative Checks / Functions                          |
|----------------|----------------------------------------------------------|-----------------------------------------------------------|
| **Core**       | Installation state, DB availability and migration health | `CheckInstallation` [cmd/bd/doctor/installation.go](), `RunDoltHealthChecks` [cmd/bd/doctor/dolt.go:121-127](), `CheckDoltFormat` [cmd/bd/doctor/database.go:28-58]() |
| **Data**       | Issue duplication, pollution, and schema integrity       | `CheckSchemaCompatibility` [cmd/bd/doctor/database.go:169-195](), `CheckIDFormat` [cmd/bd/doctor/integrity.go:23-48]() |
| **Maintenance**| Cleanup stale issues, molecule state                      | `CheckStaleClosedIssues` [cmd/bd/doctor/maintenance.go:34-66](), `CheckStaleMolecules` [cmd/bd/doctor/maintenance.go:131-147]() |
| **Runtime**    | Dolt server availability and connection state            | `CheckDoltServerReachable` [cmd/bd/doctor/server.go](), `RunDoltHealthChecks` [cmd/bd/doctor/dolt.go:121-127]() |
| **Git & Fed**  | Git hooks, `.gitignore`, and federation remotes          | `CheckGitHooks` [cmd/bd/doctor/git.go:43-52](), `CheckGitignore` [cmd/bd/doctor/gitignore.go:143-177](), `CheckLegacyCLIRemotes` [cmd/bd/doctor/federation.go:53-173]() |

### Automated Fixes (`--fix` Flag)

The doctor fix subsystem applies automated repairs for common issues via `applyFixes` and `applyFixList` [cmd/bd/doctor_fix.go:56-111]():
- **Gitignore issues**: repairs canonical patterns or appends missing ones using `EnsureGitignoreForBeadsDir` [cmd/bd/doctor/gitignore.go:183-229]().
- **Database integrity fixes**: resolves schema drift, migration inconsistencies, and orphaned dependencies [cmd/bd/doctor/validation.go:36-50]().

Fixes can be applied interactively (`applyFixesInteractive`) [cmd/bd/doctor_fix.go:114-201]() or automatically when `--yes` is specified [cmd/bd/doctor_fix.go:83-106](). The function `orderDoctorFixes` ensures fixes apply in a dependency-aware sequence—notably ensuring dependency recomputation runs after graph mutations [cmd/bd/doctor_fix.go:208-210]().

Sources: [cmd/bd/doctor.go:68-158](), [cmd/bd/doctor_fix.go:56-210](), [cmd/bd/doctor/gitignore.go:143-229](), [cmd/bd/doctor/database.go:28-58]().

---

### Diagnostic to Code Mapping Diagram

Title: `bd doctor` Diagnostic and Fix Mapping
```mermaid
graph LR
  subgraph "Doctor_CLI_Layer"
    DR["doctorCmd"]
  end

  subgraph "System_Checks"
    DR --> CHECK_INST["CheckInstallation"]
    DR --> CHECK_DOLT["RunDoltHealthChecks"]
    DR --> CHECK_CYCLES["CheckDependencyCycles"]
    DR --> CHECK_GITIGNORE["CheckGitignore"]
  end

  subgraph "Code_Entities"
    CHECK_INST --> INST_FILE["cmd/bd/doctor/installation.go"]
    CHECK_DOLT --> DOLT_FILE["cmd/bd/doctor/dolt.go"]
    CHECK_CYCLES --> INTEGRITY_FILE["cmd/bd/doctor/integrity.go"]
    CHECK_GITIGNORE --> GITIGNORE_FILE["cmd/bd/doctor/gitignore.go"]

    DOLT_FILE --> OPEN_DOLT_DB["openDoltDB"]
    INTEGRITY_FILE --> LOAD_EDGES["loadDependencyEdges"]
  end

  subgraph "Fix_Subsystem"
    FIXER["applyFixes"]
    FIXER --> ORDER_FIXES["orderDoctorFixes"]
    ORDER_FIXES --> FIX_GITIGNORE["EnsureGitignoreForBeadsDir"]
  end
```
Sources: [cmd/bd/doctor.go:68-158](), [cmd/bd/doctor_fix.go:56-210](), [cmd/bd/doctor/dolt.go:21-127](), [cmd/bd/doctor/gitignore.go:143-229](), [cmd/bd/doctor/integrity.go:121-182]().

---

## `.beads/` Directory Structure

The `.beads/` directory anchors local workspace storage, config, and runtime artifacts.

| Path                         | Purpose                                                   | Git Tracked?               |
|------------------------------|----------------------------------------------------------|---------------------------|
| `.beads/dolt/`               | Dolt database storage (tables, chunks, branches)          | No                        |
| `.beads/metadata.json`       | Project metadata, versioning, database config             | Yes                       |
| `.beads/config.yaml`         | Workspace-level config file (team-shared configuration)   | Usually                   |
| `.beads/bd.sock`             | Unix domain socket used for CLI-daemon communication      | No                        |
| `.beads/redirect`            | Worktree redirect file with relative `.beads` path        | No                        |
| `.beads/.env`                | Per-project environment file with Dolt credentials        | No                        |
| `.beads/.gitignore`          | Ignore file excluding Dolt internals, runtime files       | No                        |

### Redirect and Tracking Safety

For Git worktrees, `.beads/redirect` contains a relative path pointing to the primary `.beads/` directory of the main repository [cmd/bd/doctor/gitignore.go:41-43](). This file must never be committed to Git to avoid broken paths across different clones [cmd/bd/doctor/gitignore.go:41-43]().

### Dolt Server Lifecycle and Port Management

- **Port Allocation**: The local Dolt SQL server allocates an available port and writes the chosen port to `dolt-server.port` within `.beads/` [cmd/bd/doctor/gitignore.go:131]().
- **State Files**: The server writes its process ID to `dolt-server.pid` and execution logs to `dolt-server.log` inside `.beads/` for lifecycle management [cmd/bd/doctor/gitignore.go:128-129]().

Sources: [cmd/bd/doctor/gitignore.go:12-141]().

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/bd/auto_import_upgrade.go](cmd/bd/auto_import_upgrade.go)
- [cmd/bd/auto_import_upgrade_test.go](cmd/bd/auto_import_upgrade_test.go)
- [cmd/bd/auto_import_upgrade_unit_test.go](cmd/bd/auto_import_upgrade_unit_test.go)
- [cmd/bd/config.go](cmd/bd/config.go)
- [cmd/bd/config_setmany_test.go](cmd/bd/config_setmany_test.go)
- [cmd/bd/config_test.go](cmd/bd/config_test.go)
- [cmd/bd/config_validate_key_test.go](cmd/bd/config_validate_key_test.go)
- [cmd/bd/prompt.go](cmd/bd/prompt.go)
- [cmd/bd/proxied_integration_helpers_test.go](cmd/bd/proxied_integration_helpers_test.go)
- [internal/config/config.go](internal/config/config.go)
- [internal/config/config_test.go](internal/config/config_test.go)
- [internal/config/sync.go](internal/config/sync.go)
- [internal/config/sync_test.go](internal/config/sync_test.go)
- [internal/config/yaml_config.go](internal/config/yaml_config.go)
- [internal/config/yaml_config_test.go](internal/config/yaml_config_test.go)
- [internal/storage/domain/child_counter.go](internal/storage/domain/child_counter.go)
- [internal/storage/domain/comment.go](internal/storage/domain/comment.go)
- [internal/storage/domain/config.go](internal/storage/domain/config.go)
- [internal/storage/domain/db/child_counter.go](internal/storage/domain/db/child_counter.go)
- [internal/storage/domain/db/child_counter_test.go](internal/storage/domain/db/child_counter_test.go)
- [internal/storage/domain/db/comment.go](internal/storage/domain/db/comment.go)
- [internal/storage/domain/db/comment_test.go](internal/storage/domain/db/comment_test.go)
- [internal/storage/domain/db/comment_usecase_test.go](internal/storage/domain/db/comment_usecase_test.go)
- [internal/storage/domain/db/config.go](internal/storage/domain/db/config.go)
- [internal/storage/domain/db/config_test.go](internal/storage/domain/db/config_test.go)
- [internal/storage/domain/db/dolt.go](internal/storage/domain/db/dolt.go)
- [internal/storage/domain/db/events_test.go](internal/storage/domain/db/events_test.go)
- [internal/storage/domain/db/issue_usecase_test.go](internal/storage/domain/db/issue_usecase_test.go)
- [internal/storage/domain/db/label.go](internal/storage/domain/db/label.go)
- [internal/storage/domain/db/label_test.go](internal/storage/domain/db/label_test.go)
- [internal/storage/domain/label.go](internal/storage/domain/label.go)
- [internal/storage/uow/uow.go](internal/storage/uow/uow.go)

</details>



The Beads configuration system provides a two-layer architecture designed to cleanly separate global user preferences and startup settings from project-specific integration data and workflow states. This separation ensures that machine-local environment flags (such as output formatting or logging verbosity) remain decoupled from repository-scoped metadata, while project-critical integration parameters travel securely with the database via version control.

---

## 1. Configuration Layers

Beads manages configuration across three distinct mechanisms:

| Layer | System | Scope | Storage | Primary Use |
|---|---|---|---|---|
| **Tool-Level** | Viper | User/Global | YAML config files (`config.yaml`), env vars (`BEADS_*`), CLI flags | CLI behavior, startup environment, credential safety |
| **Project-Level** | `bd config` | Project | Dolt Database (`config` table) via `ConfigSQLRepository` | External integrations, custom statuses, claim pools |
| **Workspace-Level** | Metadata | Workspace | `.beads/metadata.json` | Physical database connection parameters, project UUID |

### 1.1 Tool-Level Configuration (Viper)

Tool-level configuration is managed by the `internal/config` package using [Viper](https://github.com/spf13/viper/) [internal/config/config.go:11-16](). It initializes early during application startup via `config.Initialize()` [internal/config/config.go:56-57](), handling bootstrap parameters and local environment preferences before database connections are established.

**Precedence Order (Highest to Lowest):**
1. **Command-Line Flags:** Explicit flags passed directly to cobra commands (e.g., `--json`, `--db`, `--actor`).
2. **Environment Variables:** Variables prefixed with `BEADS_` or `BD_` [internal/config/config.go:100-104]().
3. **Configuration Files:** Merged sequentially from lowest to highest priority [internal/config/config.go:62-97]():
   - Legacy user configuration (`<home>/.beads/config.yaml`) [internal/config/config.go:69]().
   - Native OS user configuration (`os.UserConfigDir()/bd/config.yaml`) [internal/config/config.go:68]().
   - Documented user configuration (`<home>/.config/bd/config.yaml`) [internal/config/config.go:67]().
   - Project-level local overrides (`<working-directory>/.beads/config.yaml`) [internal/config/config.go:157-178]().
   - Environment-specified config dir (`$BEADS_DIR/config.yaml`) [internal/config/config.go:67]().

Sources: [internal/config/config.go:11-179]()

### 1.2 Project-Level Configuration (`bd config`)

Project-level configurations are stored in the Dolt database's `config` table [internal/storage/domain/config.go:16-19]() and managed through `ConfigSQLRepository` and `ConfigUseCase` [internal/storage/domain/config.go:11-30](). These settings version alongside issues and sync across replicas via `bd dolt push` and `bd dolt pull`.

- **YAML-Only Keys:** Certain bootstrap and identity settings (such as `no-db`, `json`, `node_id`, and `dolt.shared-server`) must be stored in `config.yaml` rather than the database [internal/config/yaml_config.go:23-107](). This prevents chicken-and-egg startup faults where database access is required to read configuration parameters needed to open the database [cmd/bd/config_test.go:159-203]().
- **Secret Safety:** API keys, tokens, and credentials (e.g., `github.token`, `linear.api_key`, `jira.api_token`) are strictly prohibited from entering the Dolt database to prevent accidental public publication during git/dolt remoting [internal/config/yaml_config.go:97-107](). `config.IsSecretKey()` evaluates keys dynamically to enforce this boundary [internal/config/yaml_config.go:164-179](), and `config.CheckSecretKeyGitSafety()` rejects commits or writes of secrets into git-tracked files [cmd/bd/config.go:162-167]().

Sources: [cmd/bd/config.go:24-180](), [internal/config/yaml_config.go:23-179](), [internal/storage/domain/config.go:11-65]()

---

## 2. System Architecture and Data Flow

### 2.1 Configuration Resolution Flow

```mermaid
graph TD
    UserIntent["\"I want to configure my Jira project and enable JSON mode\""] --> CLI["cobra.Command cmd/bd/config.go"]
    CLI --> ViperInit["config.Initialize internal/config/config.go"]
    CLI --> YamlCheck["config.IsYamlOnlyKey internal/config/yaml_config.go"]
    YamlCheck -->|"Is Yaml-Only or Secret"| WriteYAML["os.WriteFile config.yaml"]
    YamlCheck -->|"Is Project Setting"| SecretCheck["config.IsSecretKey internal/config/yaml_config.go"]
    SecretCheck -->|"Safe"| DoltRepo["ConfigSQLRepository internal/storage/domain/config.go"]
    DoltRepo -->|"SetConfig(ctx, key, val)"| DBStore["DoltStore internal/storage/dolt/store.go"]
    DBStore -->|"INSERT INTO config"| SQLTable[("Dolt SQL Table: config")]
```
Sources: [internal/config/config.go:56-65](), [internal/config/yaml_config.go:23-126](), [cmd/bd/config.go:118-180](), [internal/storage/domain/config.go:16-19]()

### 2.2 Startup & Bootstrap Configuration Flow

```mermaid
graph TD
    StartIntent["\"Start bd CLI command in workspace\""] --> RootCmd["ExecuteCmd cmd/bd/main.go"]
    RootCmd --> InitConfig["config.Initialize internal/config/config.go"]
    InitConfig -->|"Merge config.yaml files"| ViperState["viper.Viper State"]
    RootCmd --> ReadMeta["configfile.Load internal/configfile/configfile.go"]
    ReadMeta -->|"Load metadata.json"| MetaStruct["configfile.Config"]
    MetaStruct --> CheckDb["storage.NewDoltStorage internal/storage/dolt/store.go"]
```
Sources: [internal/config/config.go:56-205](), [internal/storage/dolt/store.go:130-155]()

---

## 3. Supported Settings Reference

### 3.1 Global Tool Settings (Viper / YAML-Only)

These parameters must reside in `config.yaml` or be provided via environment variables (`BEADS_*`).

| Key | Default | Description |
|---|---|---|
| `json` | `false` | Enable machine-readable JSON output format [internal/config/yaml_config.go:26](). |
| `actor` | `""` | Default identity string recorded in audit trails [internal/config/yaml_config.go:38](). |
| `no-db` | `false` | Bypass database initialization for offline utility commands [internal/config/yaml_config.go:25](). |
| `dolt.shared-server` | `false` | Utilize a shared singleton Dolt SQL server instance under `~/.beads/shared-server/` [internal/config/yaml_config.go:91](). |
| `dolt.debug` | `false` | Enable Dolt server debug logging (`--loglevel=debug`) and CPU profiling [internal/config/yaml_config.go:95](). |
| `sync.remote` | `""` | Primary Dolt-compatible remote sync URL [internal/config/yaml_config.go:53](). |
| `federation.sovereignty` | `""` | Federation sovereignty tier (`T1`, `T2`, `T3`, `T4`) [internal/config/sync.go:31-42](). |

Sources: [internal/config/yaml_config.go:23-107](), [internal/config/sync.go:28-92]()

### 3.2 Project Settings (`bd config`)

Stored persistently in the database `config` table and shared via repository sync.

| Namespace | Description |
|---|---|
| `jira.*` | Jira integration properties (`jira.url`, `jira.project`, `jira.api_token`) [cmd/bd/config.go:35](). |
| `linear.*` | Linear integration settings (`linear.team_id`, `linear.api_key`) [cmd/bd/config_test.go:123-124](). |
| `github.*` | GitHub integration settings (`github.org`, `github.token`) [cmd/bd/config_test.go:124](). |
| `status.custom` | Comma-separated custom status definitions for pipelines [cmd/bd/config.go:68-76](). |
| `claim.pools` | Alias pools for pseudo-assignee task distribution [cmd/bd/config.go:78-88](). |
| `doctor.suppress.*` | Mute specific `bd doctor` health checks by slug [cmd/bd/config.go:90-96](). |
| `export.auto` | Throttled JSONL auto-export configuration [cmd/bd/config.go:47-58](). |

Sources: [cmd/bd/config.go:24-112](), [cmd/bd/config_test.go:113-157]()

---

## 4. Implementation Details

### 4.1 Secret Key Detection and Redaction

The `config.IsSecretKey()` function acts as a security control used by both CLI write guards and HTTP API redaction layers [internal/config/yaml_config.go:150-179](). It combines substring pattern matching with token segment parsing:

- **Substrings:** Any configuration key containing patterns like `api_key`, `secret`, `token`, `password`, `passwd`, `credential`, or `private_key` is classified as sensitive [internal/config/yaml_config.go:131-134]().
- **Segments:** Dot, underscore, and hyphen delimited segments (e.g., `key`, `pat`, `auth`, `bearer`, `cert`) are checked to avoid false positives on words like `issue.path` or `commit.author` [internal/config/yaml_config.go:139-148]().

Sources: [internal/config/yaml_config.go:128-179]()

### 4.2 YAML-Only Key Enforcement

The function `config.IsYamlOnlyKey()` evaluates whether a configuration property must bypass database storage [internal/config/yaml_config.go:109-126](). Exact matches (such as `no-db`, `json`, `node_id`) as well as entire namespace prefixes (`routing.`, `sync.`, `git.`, `dolt.`, `backup.`, `export.`, `metrics.`) are routed directly to `config.yaml` modification routines [internal/config/yaml_config.go:23-126]().

Sources: [internal/config/yaml_config.go:23-126](), [internal/config/yaml_config_test.go:14-72]()

---

# Page: Git Hooks and Version Tracking

# Git Hooks and Version Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/bd/doctor/fix/hooks.go](cmd/bd/doctor/fix/hooks.go)
- [cmd/bd/doctor/fix/hooks_test.go](cmd/bd/doctor/fix/hooks_test.go)
- [cmd/bd/hooks.go](cmd/bd/hooks.go)
- [cmd/bd/init_git_hooks.go](cmd/bd/init_git_hooks.go)
- [cmd/bd/init_hooks_test.go](cmd/bd/init_hooks_test.go)
- [cmd/bd/legacy_upgrade_guard.go](cmd/bd/legacy_upgrade_guard.go)
- [cmd/bd/legacy_upgrade_guard_test.go](cmd/bd/legacy_upgrade_guard_test.go)
- [cmd/bd/legacy_upgrade_guard_witness_test.go](cmd/bd/legacy_upgrade_guard_witness_test.go)
- [cmd/bd/version_tracking.go](cmd/bd/version_tracking.go)
- [cmd/bd/version_tracking_test.go](cmd/bd/version_tracking_test.go)
- [docs/getting-started/upgrading.md](docs/getting-started/upgrading.md)

</details>



Beads (`bd`) integrates tightly with Git by managing Git hooks for workspace automation, ensuring issue tracking data consistency, and facilitating upgrade-aware migrations and workspace guards. This page provides full technical details on the supported Git hooks, the hook runner mechanism, version tracking for CLI upgrades, the `bd upgrade` command, and legacy upgrade safeguards.

---

## Managed Git Hooks

Beads installs and manages several Git hooks that integrate into common Git workflows to automate syncing, validation, and context refreshes.

### Supported Hooks

The `managedHookNames` slice defines the Git hooks managed by Beads: [cmd/bd/hooks.go:22-25]()

- `pre-commit`: Runs before commits to sync any pending Beads changes.
- `post-merge`: Runs after merges or pulls to refresh database state.
- `pre-push`: Runs before pushes to validate database consistency.
- `post-checkout`: Runs after branch checkouts to refresh local workspace context.
- `prepare-commit-msg`: Runs to inject or validate commit messages.

These cover essential Git lifecycle points to maintain synchronization and correctness in the Beads workspace.

Sources: [cmd/bd/hooks.go:22-25]()

---

### Hook Injection and Section Markers

Each managed hook script created by Beads contains a *managed* section delimited with versioned markers: [cmd/bd/hooks.go:33-36]()

```
# --- BEGIN BEADS INTEGRATION v<version> ---
# This section is managed by beads. Do not remove these markers.
... beads-managed content ...
# --- END BEADS INTEGRATION v<version> ---
```

- Only the content inside these markers is managed and replaced by Beads. [cmd/bd/hooks.go:33-36]()
- User content outside the markers is preserved to allow coexistence with manual or other tool hooks. [cmd/bd/hooks.go:33-36]()
- Each marker line embeds the current `bd` CLI version for upgrade detection and management. [cmd/bd/hooks.go:38-46]()

The functions that generate these marker lines are `hookSectionBeginLine()` and `hookSectionEndLine()`. [cmd/bd/hooks.go:38-46]()

Sources: [cmd/bd/hooks.go:33-46]()

---

### Hook Execution Wrapper with Resilience

Beads generates hook content using the `generateHookSection(hookName string)` function. [cmd/bd/hooks.go:58-73]() This returns a self-contained shell script section that orchestrates executing `bd hooks run <hookName>` with the following logic:

1. **Check `bd` CLI Availability**: Verifies presence of the `bd` binary in `PATH` to avoid failures if absent. [cmd/bd/hooks.go:76-76]()
2. **Set Environment Variable**: Exports `BD_GIT_HOOK=1` to identify the hook execution context inside `bd`. [cmd/bd/hooks.go:77-77]()
3. **Timeout Enforcement**: Attempts enforcing a soft timeout around the `bd hooks run` execution using:
   - GNU `timeout` or `gtimeout` (checked by version substring to avoid Windows `timeout.exe`). [cmd/bd/hooks.go:90-105]()
   - Perl `alarm` as a fallback. [cmd/bd/hooks.go:106-112]()
   
   The timeout defaults to 300 seconds (5 minutes) [cmd/bd/hooks.go:56-56]() and can be overridden by the `BEADS_HOOK_TIMEOUT` environment variable. [cmd/bd/hooks.go:78-78]()
4. **Exit Code Handling**:
   - If the hook times out (exit code 124 for coreutils, 142 for Perl), it logs a warning and proceeds without blocking Git. [cmd/bd/hooks.go:121-124]()
   - If the database is uninitialized (exit code 3), it logs a skipping message and exits successfully to avoid blocking operations. [cmd/bd/hooks.go:125-128]()
   - Other non-zero exit codes are propagated to block Git operations. [cmd/bd/hooks.go:129-129]()

Sources: [cmd/bd/hooks.go:56-132]()

---

### Hook Installation Algorithm

The primary function that installs Git hooks is `installGitHooks()`. [cmd/bd/init_git_hooks.go:132-132]() It performs installation as inline shell scripts with section markers and handles existing hooks safely by chaining them.

**Installation workflow:**

- Locate the Git hooks directory using `git.GetGitHooksDir()`. [cmd/bd/init_git_hooks.go:21-21]()
- Detect existing hooks via `detectExistingHooks()`, which reads hook files and sets flags if they exist, are Beads hooks, or belong to a pre-commit framework. [cmd/bd/init_git_hooks.go:101-129]()
- If existing hooks are non-Beads, rename them to `<hook>.old` to preserve them. [cmd/bd/init_git_hooks.go:159-171]()
- For each managed hook:
  - If chaining is needed, construct a script that first calls the `.old` hook. [cmd/bd/init_git_hooks.go:207-211]()
  - Inject the Beads-managed section generated by `generateHookSection()`. [cmd/bd/hooks.go:58-73]()
- Normalize line endings to LF to avoid Git hook errors on Windows. [cmd/bd/init_git_hooks.go:185-186]()

**Diagram: Git Hook Installation and Chaining Logic (Code Space Mapping)**

```mermaid
graph TD
    Start["installGitHooks()"] --> Detect["detectExistingHooks()"]
    Detect --> Check{"Hook exists & non-bd?"}
    Check -- Yes --> Rename["Rename to <hook>.old"]
    Check -- No --> WriteNew["Write new hook with generateHookSection()"]
    Rename --> Build["buildPreCommitHook() / buildPostMergeHook()"]
    WriteNew --> Build
    Build --> Write["os.WriteFile() with 0700 perm"]

    subgraph "Code Entities"
    Start --> I1["cmd/bd/init_git_hooks.go:installGitHooks()"]
    Detect --> I2["cmd/bd/init_git_hooks.go:detectExistingHooks()"]
    Build --> I3["cmd/bd/hooks.go:generateHookSection()"]
    end
```
Sources: [cmd/bd/init_git_hooks.go:101-205](), [cmd/bd/hooks.go:58-139]()

---

### Detection of External Hook Managers

Beads detects external Git hook management tools to avoid conflicts and assist diagnostic tooling.

- Uses `preCommitFrameworkPattern` to identify frameworks like `pre-commit` or `prek` by scanning for markers like `"pre-commit run"`. [cmd/bd/init_git_hooks.go:14-17]()
- The `DetectExternalHookManagers()` function checks for known config files (e.g., `lefthook.yml`, `.husky`). [cmd/bd/doctor/fix/hooks.go:59-80]()
- `DetectActiveHookManager()` reads existing hooks to determine which manager installed them based on signature patterns. [cmd/bd/doctor/fix/hooks.go:115-160]()

Sources: [cmd/bd/init_git_hooks.go:14-17](), [cmd/bd/doctor/fix/hooks.go:32-160]()

---

## Version Tracking and Upgrade Detection

Beads tracks the CLI version used in each workspace to trigger notifications and automatic migrations.

### Version Tracking Components

- **`.local_version`**: A gitignored file in `.beads/` storing the last `bd` version used locally. [cmd/bd/version_tracking.go:20-23]()
- **`trackBdVersion()`**: Reads `.local_version`, compares it to the current binary `Version` using `doctor.CompareVersions()`, and sets `versionUpgradeDetected`. [cmd/bd/version_tracking.go:28-69]()
- **`trackBdVersionPreview()`**: Performs detection without persisting changes to `.local_version` so preview commands do not consume upgrade signals prematurely. [cmd/bd/version_tracking.go:46-48]()
- **`maybeShowUpgradeNotification()`**: Displays a one-time notification suggesting `bd upgrade review` and `bd doctor`. [cmd/bd/version_tracking.go:146-163]()

### Automatic Migration Trigger

When an upgrade is detected, `autoMigrateOnVersionBump()` is called before opening the database. [cmd/bd/version_tracking.go:165-176]() It:
1. Loads project configuration from `metadata.json`. [cmd/bd/version_tracking.go:185-189]()
2. Confirms the backend is Dolt. [cmd/bd/version_tracking.go:193-196]()
3. Skips migration if in proxied server mode. [cmd/bd/version_tracking.go:198-201]()

**Diagram: Version Tracking and Automatic Migration Flow (Code Space Mapping)**

```mermaid
sequenceDiagram
    participant CLI as "bd CLI entrypoint"
    participant VTrack as "trackBdVersion()"
    participant FileIO as "readLocalVersion() / writeLocalVersion()"
    participant AutoMigrate as "autoMigrateOnVersionBump()"

    CLI->>VTrack: Invokes version tracking check
    VTrack->>FileIO: readLocalVersion(.local_version)
    FileIO-->>VTrack: Returns previous version string
    VTrack->>VTrack: CompareVersions(current, previous)
    alt Upgrade detected
        VTrack->>AutoMigrate: Triggers schema/config migration
        AutoMigrate-->>CLI: Prepares upgraded store
        VTrack->>FileIO: writeLocalVersion(.local_version, current)
    end
```
Sources: [cmd/bd/version_tracking.go:28-201]()

---

### Legacy Upgrade Guard

The `guardLegacyUpgradeWorkspace(beadsDir string)` function rejects reviewed pre-Dolt and legacy-Dolt workspace shapes before command setup can track versions or construct stores. [cmd/bd/legacy_upgrade_guard.go:20-25]() It classifies metadata, regular SQLite files, and local version witnesses (`.local_version`) to ensure historical layouts (such as classic SQLite workspaces or pre-1.0 server Dolt configurations) are safely guarded against silent schema corruption. [cmd/bd/legacy_upgrade_guard.go:20-88]()

Sources: [cmd/bd/legacy_upgrade_guard.go:20-88]()

---

### Version History and Upgrade Review

Beads maintains a change log in the `versionChanges` slice. [cmd/bd/version_tracking.go:102-103]()

- `getVersionsSince(sinceVersion string)` returns all versions chronologically newer than the specified version by searching `versionChanges` and reversing the result to chronological order. [cmd/bd/version_tracking.go:104-142]()
- This powers the `bd upgrade review` logic to show users what changed since their last recorded version.

Sources: [cmd/bd/version_tracking.go:98-142]()

---

## The `bd upgrade` Command

The `bd upgrade` command group helps users manage the upgrade lifecycle. The `bd upgrade review` subcommand displays a chronological list of version changes using `getVersionsSince()`. This is intended to inform users of schema changes, new features, or required manual steps after a binary update.

Sources: [cmd/bd/version_tracking.go:104-142](), [docs/getting-started/upgrading.md:109-110]()

---

## Summary Diagram: Architecture Overview

```mermaid
flowchart TD
    subgraph "Git Hook Subsystem"
        GHDir["GitHooksDir"]
        Detect["detectExistingHooks()"]
        Install["installGitHooks()"]
        Section["generateHookSection()"]
        Detect -->|Chains| Install
        Section -->|Injects| Install
    end

    subgraph "Version Tracking Subsystem"
        VerFile[".local_version"]
        Track["trackBdVersion()"]
        Migrate["autoMigrateOnVersionBump()"]
        Guard["guardLegacyUpgradeWorkspace()"]
        Track -->|Detects| Migrate
        Track -->|Reads/Writes| VerFile
        Guard -->|Protects| Migrate
    end

    CLI["bd CLI"] --> Track
    CLI --> Install
    CLI --> Guard
    Migrate -->|Dolt| DB[("Dolt Storage")]
```
Sources: [cmd/bd/hooks.go:1-132](), [cmd/bd/version_tracking.go:1-215](), [cmd/bd/init_git_hooks.go:1-205](), [cmd/bd/legacy_upgrade_guard.go:1-88]()

---

# Page: AI Agent Integration

# AI Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agent/workflows/resolve-beads-conflict.md](.agent/workflows/resolve-beads-conflict.md)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.github/scripts/proxied-cmd-test-shards.txt](.github/scripts/proxied-cmd-test-shards.txt)
- [AGENTS.md](AGENTS.md)
- [AGENT_INSTRUCTIONS.md](AGENT_INSTRUCTIONS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [PR_MAINTAINER_GUIDELINES.md](PR_MAINTAINER_GUIDELINES.md)
- [README.md](README.md)
- [cmd/bd/direct_mode.go](cmd/bd/direct_mode.go)
- [cmd/bd/onboard.go](cmd/bd/onboard.go)
- [cmd/bd/onboard_test.go](cmd/bd/onboard_test.go)
- [cmd/bd/prime.go](cmd/bd/prime.go)
- [cmd/bd/prime_proxied_integration_test.go](cmd/bd/prime_proxied_integration_test.go)
- [cmd/bd/prime_proxied_server.go](cmd/bd/prime_proxied_server.go)
- [cmd/bd/prime_test.go](cmd/bd/prime_test.go)
- [cmd/bd/swarm.go](cmd/bd/swarm.go)
- [cmd/bd/swarm_proxied_integration_test.go](cmd/bd/swarm_proxied_integration_test.go)
- [cmd/bd/swarm_proxied_server.go](cmd/bd/swarm_proxied_server.go)
- [cmd/bd/swarm_ready_fronts_test.go](cmd/bd/swarm_ready_fronts_test.go)

</details>



This parent wiki page provides an overview of how Beads is designed for AI-native development. It covers the Prime Single Source of Truth (SSOT) pattern, the Model Context Protocol (MCP) server, the recipe-based setup system, and multi-agent coordination patterns [README.md:15-25](), [AGENTS.md:121-160](). 

Beads treats AI agents as first-class citizens, providing structured JSON output, atomic claim mechanisms to prevent race conditions during parallel execution, and session completion protocols to guarantee work is tracked and pushed [README.md:15-25](), [AGENTS.md:121-160]().

For detailed instructions, architecture, and implementation specifics, refer to the child pages:
- [MCP Server (beads-mcp)](#5.1)
- [Agent Setup Recipes](#5.2)
- [Multi-Agent Coordination Patterns](#5.3)
- [Plugin System (Claude Code and Codex)](#5.4)

Sources: [README.md:15-25](), [AGENTS.md:121-160]()

---

## Prime SSOT Pattern

The `bd prime` command is the central mechanism for maintaining agent context [cmd/bd/prime.go:85-90](). It outputs essential Beads workflow context in an AI-optimized Markdown format tailored for AI agents and their task workflows [cmd/bd/prime.go:85-90]().

- **Adaptive Output**: Automatically detects MCP server presence (`isMCPActive()`) to provide either brief workflow reminders (~50 tokens in MCP mode) or a full CLI command reference (~1-2k tokens in standalone CLI mode) [cmd/bd/prime.go:91-94](), [cmd/bd/prime.go:156-162]().
- **Memory Injection**: Injects project-wide persistent memories stored via `bd remember "insight"`. Supports caps on the number or size of memories (`--max-memories`, `--max-memory-chars`) to stay within context length budgets [cmd/bd/prime.go:78-79](), [cmd/bd/prime.go:114-123]().
- **Stealth Mode**: Omits git commands from session close instructions when the `no-git-ops` configuration is enabled (`primeStealthMode`) [cmd/bd/prime.go:99-102](), [cmd/bd/prime.go:164-164]().
- **Custom Overrides**: Supports a `.beads/PRIME.md` file (`readCustomPrimeContent()`) to override the default workflow text while retaining memory injections [cmd/bd/prime.go:108-110](), [cmd/bd/prime.go:189-198]().

### Diagram: Prime SSOT Data Flow

Figure: Prime context assembly data flow involving detection, profiles, and memory formatting.

```mermaid
graph TD
    User["User/Agent Request"] --> Agent["AI Agent Context Window"]
    Agent -- "Triggers" --> PrimeCmd["cmd/bd/prime.go: primeCmd"]
    PrimeCmd --> MCPDetect["isMCPActive()"]
    PrimeCmd --> ProfileCfg["config.AgentProfile"]
    PrimeCmd --> CustomPrime["readCustomPrimeContent()"]
    PrimeCmd --> MemoryFetch["formatMemoriesForPrime()"]
    PrimeCmd --> OutputGen["outputPrimeContextWithOptions()"]
    OutputGen -- "Injected Into" --> Agent
```

Sources: [cmd/bd/prime.go:85-208]()

---

## MCP Server (`beads-mcp`)

The Model Context Protocol (MCP) Server is a Python-based service (`beads-mcp`) that enables AI models—such as Claude—to interact directly with the Beads issue database, providing a native, API-based interface to query, create, update, and claim issues without manual CLI steps [README.md:11]().

- **Tool Integration**: MCP exposes Beads operations as tools for AI agents, enabling workflow automation with real-time context sync.
- **Client Architecture**: MCP clients (`bd_client` and `bd_daemon_client`) coordinate between the MCP server and the `bd` CLI binary, ensuring state consistency.
- **Workspace Auto-Detection**: Automatically detects the active Beads workspace and repository context for accurate scoping.

For full installation instructions, configuration for Claude Desktop and VS Code, supported tools, and client architecture details, see **[MCP Server (beads-mcp)](#5.1)**.

Sources: [README.md:11]()

---

## Agent Setup Recipes

Beads features a recipe-based setup system via the `bd setup` command, injecting workflow instructions, hooks, and policy profiles into AI coding tools [README.md:38-41]().

- **Marker-Based Injection**: Uses integration markers (`<!-- BEGIN BEADS INTEGRATION -->`) to safely insert or update managed sections within agent instruction files like `AGENTS.md` or `CLAUDE.md` [AGENTS.md:160-161]().
- **Tool-Specific Recipes**: Supports a range of AI coding agents—including Claude Code, Cursor, Aider, Codex, Factory—with tailored setup instructions and lifecycle hook configurations [README.md:45-47]().
- **Profile Management**: Provides profiles (`conservative`, `minimal`, `team-maintainer`) configured via `config.AgentProfile` to control agent authority over git operations [cmd/bd/prime.go:102-106]().

### Diagram: Setup Recipe Workflow

Figure: Setup orchestration pipeline translating user configuration goals into agent instructions.

```mermaid
graph TD
    Goal["User Intent: Configure Agent Tools"] --> SetupCmd["cmd/bd/setup.go: setupCmd"]
    SetupCmd --> AgentsFile["config.AgentsFile()"]
    SetupCmd --> PrimeCmd["cmd/bd/prime.go: primeCmd"]
    SetupCmd --> InitCmd["cmd/bd/init.go: initCmd"]
```

For detailed recipes, supported tools, hook lifecycle management, and `bd prime`/`bd onboard` usage, see **[Agent Setup Recipes](#5.2)**.

Sources: [README.md:38-47](), [AGENTS.md:160-161](), [cmd/bd/prime.go:102-106](), [cmd/bd/onboard.go:58-60]()

---

## Multi-Agent Coordination Patterns

Beads supports coordination of multiple AI agents working concurrently across repositories and shared tasks [README.md:75-75](), [cmd/bd/swarm.go:22-27]().

- **Work Claiming**: The atomic `bd update <id> --claim` command allows one agent to claim a task, updating assignee and status in one step to prevent race conditions [README.md:75-75]().
- **Swarm Molecules**: Grouping agents into swarm molecules (`types.MolTypeSwarm`) enables distributed task swarm coordination [cmd/bd/swarm.go:22-27](), [cmd/bd/swarm.go:90-92]().
- **Ready Fronts**: The `bd swarm validate` command (`swarmValidateCmd`) analyzes dependency graphs to identify "waves" of parallel work (`ReadyFront`) that can be executed concurrently [cmd/bd/swarm.go:35-35](), [cmd/bd/swarm.go:135-155]().
- **Repo Context Routing**: Guarantees that AI agents operate on the correct Beads database across multi-repo environments.

For comprehensive patterns, claims management, leases, and multi-repo routing, see **[Multi-Agent Coordination Patterns](#5.3)**.

Sources: [README.md:75-75](), [cmd/bd/swarm.go:22-92](), [cmd/bd/swarm.go:135-155]()

---

## Plugin System (Claude Code and Codex)

Beads provides a shared plugin package (`plugins/beads`) allowing deep integration with AI coding environments [README.md:38-39]().

- **Shared Skill Tree**: Unified skill tree for Claude Code and Codex, reusing common commands and logic.
- **Lifecycle Hooks**: Integration with session events (`SessionStart`, `PreCompact`) to trigger `bd prime` context injections [cmd/bd/prime.go:95-96]().
- **`bd codex-hook` Command**: Dedicated CLI tool managing Codex-specific lifecycle interactions.
- **Project Assets**: Manages `.claude/` project assets and marketplace integration.

For full details on plugin architecture, lifecycle hook usage, and marketplace setup, see **[Plugin System (Claude Code and Codex)](#5.4)**.

Sources: [README.md:38-39](), [cmd/bd/prime.go:95-96]()

---

### Child Pages

- **[MCP Server (beads-mcp)](#5.1)** — The Python MCP server: installation, client configuration, available tools, bd_client architecture, workspace auto-detection.
- **[Agent Setup Recipes](#5.2)** — The recipe-based `bd setup` system injecting Beads instructions into AI coding tools; marker-based injection, profiles, `bd prime`, `bd onboard`, rules audit.
- **[Multi-Agent Coordination Patterns](#5.3)** — Work claiming, swarm molecules, leases/reclaim, agent beads and rigs, memory/context commands, cross-repo routing for multi-agent towns.
- **[Plugin System (Claude Code and Codex)](#5.4)** — The shared `plugins/beads` package: skill tree, Codex lifecycle hooks, `bd codex-hook`, marketplace entry, and `.claude/` project assets.

Sources:
- [README.md:1-130]()
- [AGENTS.md:1-162]()
- [cmd/bd/prime.go:85-208]()
- [cmd/bd/swarm.go:19-155]()
- [cmd/bd/onboard.go:41-107]()

---

# Page: MCP Server (beads-mcp)

# MCP Server (beads-mcp)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [integrations/beads-mcp/README.md](integrations/beads-mcp/README.md)
- [integrations/beads-mcp/src/beads_mcp/bd_client.py](integrations/beads-mcp/src/beads_mcp/bd_client.py)
- [integrations/beads-mcp/src/beads_mcp/config.py](integrations/beads-mcp/src/beads_mcp/config.py)
- [integrations/beads-mcp/src/beads_mcp/models.py](integrations/beads-mcp/src/beads_mcp/models.py)
- [integrations/beads-mcp/src/beads_mcp/server.py](integrations/beads-mcp/src/beads_mcp/server.py)
- [integrations/beads-mcp/src/beads_mcp/tools.py](integrations/beads-mcp/src/beads_mcp/tools.py)
- [integrations/beads-mcp/tests/test_bd_client.py](integrations/beads-mcp/tests/test_bd_client.py)
- [integrations/beads-mcp/tests/test_bd_client_integration.py](integrations/beads-mcp/tests/test_bd_client_integration.py)
- [integrations/beads-mcp/tests/test_config.py](integrations/beads-mcp/tests/test_config.py)
- [integrations/beads-mcp/tests/test_mcp_server_integration.py](integrations/beads-mcp/tests/test_mcp_server_integration.py)
- [integrations/beads-mcp/tests/test_tools.py](integrations/beads-mcp/tests/test_tools.py)
- [integrations/beads-mcp/uv.lock](integrations/beads-mcp/uv.lock)

</details>



The `beads-mcp` package implements the Model Context Protocol (MCP) server in Python, providing an AI-optimized interface for interacting with the Beads (`bd`) issue tracker [integrations/beads-mcp/src/beads_mcp/server.py:1](). It exposes the full functionality of the `bd` CLI to MCP-compliant clients such as Claude Desktop, VS Code, and Sourcegraph Amp via a rich set of registered tools [integrations/beads-mcp/src/beads_mcp/server.py:42-63](). This enables AI agents to manage issues, dependencies, and workspace metadata programmatically with efficient context management [integrations/beads-mcp/src/beads_mcp/server.py:3-11]().

---

## Overview and Purpose

`beads-mcp` serves as the centralized Prime Single Source of Truth (SSOT) server for AI agents working with Beads issues [integrations/beads-mcp/README.md:3](). It facilitates tight integration between `bd` and AI workflows by implementing the MCP server using Python's `fastmcp` framework [integrations/beads-mcp/src/beads_mcp/server.py:25](). The server applies several context engineering optimizations to reduce token consumption:

- **Lazy tool schema loading** via `discover_tools()` and `get_tool_info()` to minimize context sent to agents [integrations/beads-mcp/src/beads_mcp/server.py:4-11]().
- **Minimal issue models** like `IssueMinimal` for list views to reduce context size by approximately 80% [integrations/beads-mcp/src/beads_mcp/models.py:42-58]().
- **Result compaction** for large queries when results exceed `BEADS_MCP_COMPACTION_THRESHOLD` (default: 20 issues) [integrations/beads-mcp/src/beads_mcp/server.py:6-102]().
- **On-demand full details** through explicit `show()` commands [integrations/beads-mcp/src/beads_mcp/server.py:7]().

Sources: [integrations/beads-mcp/src/beads_mcp/server.py:1-135](), [integrations/beads-mcp/src/beads_mcp/models.py:42-58](), [integrations/beads-mcp/README.md:1-5]()

---

## Architecture and Data Flow

The MCP server acts as a stateless Python layer wrapping calls to the `bd` CLI tool. It handles request routing, workspace auto-detection, client connection pooling, and validation of data models, exposing a suite of tools available as MCP endpoints [integrations/beads-mcp/src/beads_mcp/server.py:42-65](), [integrations/beads-mcp/src/beads_mcp/tools.py:45-50]().

### MCP Server Request Flow Diagram

Title: MCP Request Flow and System Boundary Bridge

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserPrompt["UserPrompt"]
        AIAgent["AIAgentLLM"]
    end

    subgraph "CodeEntitySpace"
        Server["server.py:FastMCP"]
        Tools["tools.py:beads_list_issues"]
        Client["bd_client.py:BdCliClient"]
        Models["models.py:IssueMinimal"]
    end

    subgraph "ExecutionEnvironment"
        Subprocess["asyncio.create_subprocess_exec"]
        BDCLI["cmd/bd CLI executable"]
        DoltStorage["DoltStorageBackend"]
    end

    UserPrompt -->|UserInstruction| AIAgent
    AIAgent -->|ToolInvocation| Server
    Server -->|DispatchRequest| Tools
    Tools -->|InvokeClient| Client
    Client -->|ExecuteCommand| Subprocess
    Subprocess -->|SpawnBinary| BDCLI
    BDCLI -->|PersistState| DoltStorage

    Models -.->|ValidateTypes| Client
    Models -.->|SerializePayload| Server
```

Sources: [integrations/beads-mcp/src/beads_mcp/server.py:124-135](), [integrations/beads-mcp/src/beads_mcp/tools.py:11-34](), [integrations/beads-mcp/src/beads_mcp/bd_client.py:100-231](), [integrations/beads-mcp/src/beads_mcp/models.py:42-58]()

---

### Workspace Auto-Detection

To handle projects comprising multiple repositories ("towns," "rigs"), `beads-mcp` includes a robust workspace auto-detection mechanism [integrations/beads-mcp/src/beads_mcp/tools.py:146-196]():

- **Request Scoping**: Utilizes a `ContextVar` named `current_workspace` scoped per MCP request to correlate each request with its intended workspace root [integrations/beads-mcp/src/beads_mcp/tools.py:45]().
- **Tree Discovery**: Recursively walks up directory hierarchies via `_find_beads_db_in_tree` to discover a `.beads` directory containing project files (`metadata.json`, `config.yaml`, or dolt databases) [integrations/beads-mcp/src/beads_mcp/tools.py:75-98](), [integrations/beads-mcp/src/beads_mcp/tools.py:146-196]().
- **Redirect Support**: Follows `.beads/redirect` files to shared project roots, which is essential for agent/worker directory structures [integrations/beads-mcp/src/beads_mcp/tools.py:101-143]().
- **Connection Pooling**: Maintains a `_connection_pool` keyed by workspace root to efficiently reuse `BdClientBase` instances [integrations/beads-mcp/src/beads_mcp/tools.py:48-49]().
- **Fallback Logic**: Falls back to environment variable `BEADS_WORKING_DIR` or persistent context if an explicit workspace is not provided on calls [integrations/beads-mcp/src/beads_mcp/server.py:186-205]().

Sources: [integrations/beads-mcp/src/beads_mcp/tools.py:45-196](), [integrations/beads-mcp/src/beads_mcp/server.py:186-205]()

---

## Implementation Details

### Client and Tool Architecture

Interaction with Beads is encapsulated through the `BdClientBase` abstract interface with a concrete implementation `BdCliClient` [integrations/beads-mcp/src/beads_mcp/bd_client.py:100-231](). This client executes the `bd` CLI as an asynchronous subprocess, captures JSON output, and applies validation and error handling [integrations/beads-mcp/src/beads_mcp/bd_client.py:53-99]().

Tools like `beads_list_issues`, `beads_create_issue`, and others are implemented as async functions that [integrations/beads-mcp/src/beads_mcp/tools.py:1-40]():
1. Acquire a client instance from the `_connection_pool`, keyed by workspace [integrations/beads-mcp/src/beads_mcp/tools.py:48-49]().
2. Use workspace routing context to ensure commands target the correct project [integrations/beads-mcp/src/beads_mcp/server.py:186-205]().
3. Call the appropriate client method (e.g., `client.list_issues()`) [integrations/beads-mcp/src/beads_mcp/bd_client.py:109]().
4. Return strongly typed Pydantic models to the MCP server [integrations/beads-mcp/src/beads_mcp/models.py:42-167]().

### Client Class Hierarchy and Tool Mapping

Title: Client and Tool Architecture Mapping

```mermaid
classDiagram
    class BdClientBase {
        <<abstract>>
        +ready(params: ReadyWorkParams) list[Issue]
        +list_issues(params: ListIssuesParams) list[Issue]
        +show(params: ShowIssueParams) Issue
        +create(params: CreateIssueParams) Issue
        +update(params: UpdateIssueParams) Issue
        +claim(params: ClaimIssueParams) Issue
        +close(params: CloseIssueParams) list[Issue]
        +reopen(params: ReopenIssueParams) list[Issue]
    }

    class BdCliClient {
        -bd_path: str
        -beads_dir: str
        -beads_db: str
        -working_dir: str
        +_run_command(cmd, *args) dict
        +ready(params) list[Issue]
        +list_issues(params) list[Issue]
    }

    class ToolsModule {
        +beads_list_issues()
        +beads_create_issue()
        +beads_claim_issue()
        +beads_ready_work()
    }

    BdClientBase <|-- BdCliClient : "implements"
    ToolsModule --> BdClientBase : "uses_pool_client"
```

Sources: [integrations/beads-mcp/src/beads_mcp/bd_client.py:100-239](), [integrations/beads-mcp/src/beads_mcp/tools.py:11-48]()

---

### Key Functions and Classes

| Entity Name                | Source File                                      | Description                                                                                          |
|----------------------------|--------------------------------------------------|------------------------------------------------------------------------------------------------------|
| `FastMCP`                  | `server.py`                                      | Main MCP server instance managing registered tools and providing instructions [integrations/beads-mcp/src/beads_mcp/server.py:124](). |
| `BdClientBase`             | `bd_client.py`                                   | Abstract base defining all supported client operations for `bd` CLI interaction [integrations/beads-mcp/src/beads_mcp/bd_client.py:100](). |
| `BdCliClient`              | `bd_client.py`                                   | Concrete implementation of `BdClientBase` running the `bd` CLI as a subprocess [integrations/beads-mcp/src/beads_mcp/bd_client.py:231](). |
| `with_workspace`           | `server.py`                                      | Async decorator that sets the `current_workspace` `ContextVar` for routing [integrations/beads-mcp/src/beads_mcp/server.py:175](). |
| `IssueMinimal`             | `models.py`                                      | Lightweight Pydantic model for compact issue lists used in context optimization [integrations/beads-mcp/src/beads_mcp/models.py:42](). |
| `_resolve_beads_redirect`  | `tools.py`                                       | Follows `.beads/redirect` symbolic links for shared project setups [integrations/beads-mcp/src/beads_mcp/tools.py:101](). |
| `_find_beads_db_in_tree`   | `tools.py`                                       | Walks up directory to find `.beads` project directories [integrations/beads-mcp/src/beads_mcp/tools.py:146](). |
| `_sanitize_issue_deps`     | `bd_client.py`                                   | Sanitizes raw dependency records in JSON output to conform to MCP schema [integrations/beads-mcp/src/beads_mcp/bd_client.py:34](). |

Sources: [integrations/beads-mcp/src/beads_mcp/server.py:124](), [integrations/beads-mcp/src/beads_mcp/bd_client.py:34-231](), [integrations/beads-mcp/src/beads_mcp/tools.py:101-196]()

---

## Installation and Client Configuration

The `beads-mcp` MCP server is packaged as a Python project requiring Python 3.10 or greater [integrations/beads-mcp/uv.lock:3](). It can be installed using `uv` or `pip` [integrations/beads-mcp/README.md:12-20]():

```bash
# Using uv (recommended)
uv tool install beads-mcp

# Or using pip
pip install beads-mcp
```

Clients such as Claude Desktop integrate the server by updating configuration files (e.g., `claude_desktop_config.json`) [integrations/beads-mcp/README.md:22-32]():

```json
{
  "mcpServers": {
    "beads": {
      "command": "beads-mcp"
    }
  }
}
```

Sources: [integrations/beads-mcp/uv.lock:3](), [integrations/beads-mcp/README.md:10-32]()

---

## Configuration and Available Tools

The MCP server is configured via environment variables validated through `Config` using `pydantic-settings` [integrations/beads-mcp/src/beads_mcp/config.py:9-30]().

| Environment Variable             | Default  | Description                                                        |
|--------------------------------|----------|--------------------------------------------------------------------|
| `BEADS_PATH`                   | `bd`     | Filesystem path to the `bd` CLI executable [integrations/beads-mcp/src/beads_mcp/config.py:34](). |
| `BEADS_MCP_COMPACTION_THRESHOLD` | `20`     | Compact results when issue count exceeds this threshold [integrations/beads-mcp/src/beads_mcp/server.py:102](). |
| `BEADS_MCP_PREVIEW_COUNT`      | `5`      | Number of issues shown in compacted previews [integrations/beads-mcp/src/beads_mcp/server.py:103](). |
| `BEADS_WORKING_DIR`            | `None`   | Working directory override for `bd` commands [integrations/beads-mcp/src/beads_mcp/config.py:40](). |
| `BEADS_ACTOR`                  | `None`   | Actor name used in auditing changes [integrations/beads-mcp/src/beads_mcp/config.py:37](). |

The server registers a complete suite of tools supporting core issue lifecycle operations [integrations/beads-mcp/src/beads_mcp/server.py:42-63]():

| Tool Function                 | Description                                                      |
|-------------------------------|------------------------------------------------------------------|
| `beads_init`                  | Initialize a new beads database [integrations/beads-mcp/src/beads_mcp/tools.py:17](). |
| `beads_quickstart`            | Provide an onboarding quickstart guide [integrations/beads-mcp/src/beads_mcp/tools.py:20](). |
| `beads_list_issues`           | Enumerate issues with optional filters [integrations/beads-mcp/src/beads_mcp/tools.py:19](). |
| `beads_show_issue`            | Show full details of an individual issue [integrations/beads-mcp/src/beads_mcp/tools.py:23](). |
| `beads_create_issue`          | Create a new issue [integrations/beads-mcp/src/beads_mcp/tools.py:16](). |
| `beads_update_issue`          | Update fields of an existing issue [integrations/beads-mcp/src/beads_mcp/tools.py:25](). |
| `beads_close_issue`           | Close one or more issues [integrations/beads-mcp/src/beads_mcp/tools.py:15](). |
| `beads_reopen_issue`          | Reopen closed issues [integrations/beads-mcp/src/beads_mcp/tools.py:22](). |
| `beads_claim_issue`           | Atomically claim an issue for work [integrations/beads-mcp/src/beads_mcp/tools.py:14](). |
| `beads_ready_work`            | List ready-to-work-on (unblocked) issues [integrations/beads-mcp/src/beads_mcp/tools.py:21](). |
| `beads_add_dependency`        | Add a dependency relationship between issues [integrations/beads-mcp/src/beads_mcp/tools.py:11](). |
| `beads_repair_deps`           | Detect and fix orphaned dependency references [integrations/beads-mcp/src/beads_mcp/bd_client.py:194-203](). |
| `beads_validate`              | Run database validation checks [integrations/beads-mcp/src/beads_mcp/bd_client.py:218-223](). |

Sources: [integrations/beads-mcp/src/beads_mcp/config.py:9-40](), [integrations/beads-mcp/src/beads_mcp/server.py:42-63](), [integrations/beads-mcp/src/beads_mcp/tools.py:11-25](), [integrations/beads-mcp/src/beads_mcp/bd_client.py:194-223]()

---

# Page: Agent Setup Recipes

# Agent Setup Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/proxied-cmd-test-shards.txt](.github/scripts/proxied-cmd-test-shards.txt)
- [FEDERATION-SETUP.md](FEDERATION-SETUP.md)
- [cmd/bd/direct_mode.go](cmd/bd/direct_mode.go)
- [cmd/bd/init_agent.go](cmd/bd/init_agent.go)
- [cmd/bd/prime.go](cmd/bd/prime.go)
- [cmd/bd/prime_proxied_integration_test.go](cmd/bd/prime_proxied_integration_test.go)
- [cmd/bd/prime_proxied_server.go](cmd/bd/prime_proxied_server.go)
- [cmd/bd/prime_test.go](cmd/bd/prime_test.go)
- [cmd/bd/setup.go](cmd/bd/setup.go)
- [cmd/bd/setup/agents.go](cmd/bd/setup/agents.go)
- [cmd/bd/setup/agents_marker_test.go](cmd/bd/setup/agents_marker_test.go)
- [cmd/bd/setup/claude.go](cmd/bd/setup/claude.go)
- [cmd/bd/setup/claude_test.go](cmd/bd/setup/claude_test.go)
- [cmd/bd/setup/codex.go](cmd/bd/setup/codex.go)
- [cmd/bd/setup/codex_test.go](cmd/bd/setup/codex_test.go)
- [cmd/bd/setup/factory.go](cmd/bd/setup/factory.go)
- [cmd/bd/setup/factory_test.go](cmd/bd/setup/factory_test.go)
- [cmd/bd/setup/gemini.go](cmd/bd/setup/gemini.go)
- [cmd/bd/setup/gemini_test.go](cmd/bd/setup/gemini_test.go)
- [cmd/bd/setup/mux.go](cmd/bd/setup/mux.go)
- [cmd/bd/setup/opencode.go](cmd/bd/setup/opencode.go)
- [cmd/bd/setup/opencode_test.go](cmd/bd/setup/opencode_test.go)
- [cmd/bd/setup_test.go](cmd/bd/setup_test.go)
- [cmd/bd/swarm.go](cmd/bd/swarm.go)
- [cmd/bd/swarm_proxied_integration_test.go](cmd/bd/swarm_proxied_integration_test.go)
- [cmd/bd/swarm_proxied_server.go](cmd/bd/swarm_proxied_server.go)
- [cmd/bd/swarm_ready_fronts_test.go](cmd/bd/swarm_ready_fronts_test.go)
- [internal/recipes/recipes.go](internal/recipes/recipes.go)
- [internal/recipes/recipes_test.go](internal/recipes/recipes_test.go)
- [internal/recipes/template.go](internal/recipes/template.go)
- [internal/templates/agents/agents_test.go](internal/templates/agents/agents_test.go)
- [internal/templates/agents/defaults/agents.md.tmpl](internal/templates/agents/defaults/agents.md.tmpl)
- [internal/templates/agents/defaults/beads-section-minimal.md](internal/templates/agents/defaults/beads-section-minimal.md)
- [internal/templates/agents/defaults/beads-section.md](internal/templates/agents/defaults/beads-section.md)
- [internal/templates/agents/render.go](internal/templates/agents/render.go)
- [internal/templates/agents/render_test.go](internal/templates/agents/render_test.go)

</details>



The Beads agent setup system is a **recipe-based architecture** designed to inject operational context and workflow instructions into AI coding tools. Using the `bd setup` command (`cmd/bd/setup.go`), developers configure AI agents such as Claude Code, Gemini CLI, Cursor, Aider, Junie, OpenCode, Codex, and Factory to interact correctly with the Beads issue tracking system. This process maintains the **single source of truth (SSOT)** and enforces prescribed session completion protocols, commonly referred to as the "Landing the Plane" pattern.

Sources:
- [cmd/bd/setup.go:29-59]()
- [internal/templates/agents/defaults/agents.md.tmpl:1-176]()

---

## The `bd prime` Single Source of Truth

At the heart of agent integration lies the `bd prime` command (`cmd/bd/prime.go`). This command emits an AI-optimized, Markdown-formatted workflow context that serves as the **SSOT** for instructing AI agents on how to engage safely and effectively with the Beads workflow in the repository.

### Adaptive Output Modes

`bd prime` dynamically adapts its output based on environment detection and explicit flags:

- **MCP Mode**: Detects if the Model Context Protocol (MCP) server is active and emits concise workflow reminders (~50 tokens) for efficient context injection [cmd/bd/prime.go:91-92]().
- **CLI Mode**: Provides a comprehensive command reference (~1-2k tokens) for CLI environments or tools without native hook integration [cmd/bd/prime.go:93-94]().
- **Stealth Mode**: Triggered with `--stealth` or the `no-git-ops` configuration key, this mode suppresses git commands (e.g., commit, push) in session close instructions to maintain control over version control operations [cmd/bd/prime.go:99-101](), [cmd/bd/prime.go:164-164]().
- **Memories-Only Mode**: Activated with `--memories-only`, outputs just persistent AI memories for lightweight context injections suited to session-start hooks [cmd/bd/prime.go:111-112](), [cmd/bd/prime.go:171-182]().
- **Hook JSON Mode**: Using `--hook-json` formats output inside the JSON envelope required by Claude Code and Gemini CLI for their session start events [cmd/bd/prime.go:138-143]().

### Context Resolution Logic

When assembling instructions, `bd prime` uses a prioritized search to locate contextual workflow documents [cmd/bd/prime.go:189-199]():

1. `.beads/PRIME.md` in the current working directory if present.
2. `PRIME.md` located in the resolved `.beads` directory for the workspace.
3. Global fallback at `~/.config/beads/PRIME.md` [cmd/bd/prime.go:67-83]().
4. Default built-in template, rendered dynamically if no files are found.

Sources:
- [cmd/bd/prime.go:38-143]()
- [cmd/bd/prime.go:155-202]()

---

## Recipe-Based Injection Architecture

The `bd setup` command (`cmd/bd/setup.go`) orchestrates AI tool integration through an extensible recipe system (`internal/recipes/recipes.go`). Each recipe defines where and how beads workflow instructions and hooks are injected into a target environment.

### Recipe Structure and Profiles

Each recipe declares the target files, integration types, and default profiles to use when rendering agent instructions:

| Profile | Target Tools | Content Description |
|---------|--------------|---------------------|
| **Minimal** | Claude Code, Gemini CLI, Copilot CLI | Small snippet pointing to `bd prime` plus quick reference [cmd/bd/setup/claude.go:27](), [internal/templates/agents/defaults/agents.md.tmpl:3-25](). |
| **Full** | Factory, Codex, Mux, OpenCode | Full command reference with rich issue tracking, workflow rules, and lifecycle details [cmd/bd/setup/agents.go:81](), [internal/templates/agents/defaults/agents.md.tmpl:51-145](). |

### Policy Profiles (Agent Authority Levels)

Beyond instruction verbosity, the system supports **policy profiles** controlling agent authority during session closure, set via the `agent.profile` config key [internal/templates/agents/defaults/agents.md.tmpl:147-154]().

- **conservative** (default): Agents only track tasks via `bd`. They do not perform git commits, pushes, or Dolt synchronization unless explicitly granted permission [internal/templates/agents/defaults/agents.md.tmpl:151-151]().
- **minimal**: Same authority as conservative, optimized for small instruction footprints [internal/templates/agents/defaults/agents.md.tmpl:152-152]().
- **team-maintainer**: When explicitly enabled in the repository, agents may autonomously close beads, execute quality gates, and perform git/Dolt push operations at handoff [internal/templates/agents/defaults/agents.md.tmpl:153-154]().

### Marker-Based Injection

A key feature of recipe injections is **marker-based injection**, where Beads inserts or updates a managed section within a target Markdown file, delineated by clearly defined comment markers (`cmd/bd/setup/agents.go`):

```markdown
<!-- BEGIN BEADS INTEGRATION v:1 profile:full hash:bacef91e -->
... injected content ...
<!-- END BEADS INTEGRATION -->
```

This marker block is both idempotent and self-versioning, allowing safe repeated updates without corrupting user content [cmd/bd/setup/agents.go:19-22](), [internal/templates/agents/defaults/agents.md.tmpl:50](). Injection skips symlinked agent files to prevent corruption of linked shared instruction files [cmd/bd/setup/agents.go:105-117]().

Sources:
- [cmd/bd/setup.go:33-54]()
- [cmd/bd/setup/agents.go:19-74]()
- [cmd/bd/setup/agents.go:98-179]()

---

## Implementation Data Flow

Title: "Setup Data Flow and Code Entity Association"

```mermaid
graph TD
    UserCmd["bd_setup_<recipe>"] -->|Calls| SetupLogic["runSetup() (cmd/bd/setup.go)"]
    SetupLogic -->|Lookup Recipe| RecipeRegistry["recipes.GetAllRecipes() (internal/recipes/recipes.go)"]
    SetupLogic -->|Call recipe runner| ClaudeInstaller["runClaudeRecipe() (cmd/bd/setup/claude.go)"]
    SetupLogic -->|Call recipe runner| AgentsInstaller["installAgents() (cmd/bd/setup/agents.go)"]
    AgentsInstaller --> Renderer["RenderSectionWithOpts() (internal/templates/agents/render.go)"]
    Renderer -->|Reads Templates| DefaultFull["beads-section.md"]
    Renderer -->|Reads Templates| DefaultMin["beads-section-minimal.md"]
    ClaudeInstaller -->|Updates settings| ClaudeSettings[".claude/settings.json"]
    AgentsInstaller -->|Writes with markers| AgentFiles["AGENTS.md | CLAUDE.md"]
```

Sources:
- [cmd/bd/setup.go:61-103]()
- [cmd/bd/setup/agents.go:98-179]()
- [internal/templates/agents/render.go:1-50]()

---

## Specific Tool Recipes

### Claude Code Integration (`bd setup claude`)

Claude Code requires both marker injection and native hook integration (`cmd/bd/setup/claude.go`):

- **Hook Installation**: `bd setup claude` modifies `.claude/settings.json` to register a `bd prime --hook-json` command on the `SessionStart` event, ensuring up-to-date workflow context is injected automatically [cmd/bd/setup/claude.go:62-94]().
- **Redirect Logic**: If `CLAUDE.md` is a thin stub that imports `AGENTS.md` via `@-include` syntax, Beads redirects the managed block to `AGENTS.md` instead of duplicating it [cmd/bd/setup/claude.go:105-132]().
- **Legacy Cleanup**: Removes outdated beads blocks from `CLAUDE.md` once the redirect to `AGENTS.md` is active [cmd/bd/setup/claude.go:139-157]().

### IDE Integrations (Cursor, Windsurf, Cody, Kiro)

IDE-focused recipes write rule files directly into tool configuration directories:
- **Cursor**: `.cursor/rules/beads.mdc` [cmd/bd/setup.go:39-40]().
- **Windsurf**: `.windsurf/rules/beads.md`.
- **Kiro**: steering guidance (`bd setup kiro`) [cmd/bd/setup.go:41]().

Sources:
- [cmd/bd/setup/claude.go:62-157]()
- [cmd/bd/setup.go:39-54]()

---

## Technical Bridge: Natural Language to Code Entities

Title: "Policy and Profile Configuration to Code Mapping"

```mermaid
classDiagram
    class Recipe {
        +Name string
        +Paths []string
        +Type RecipeType
        +Profile Profile
    }
    class AgentProfile {
        <<enumeration>>
        Conservative
        Minimal
        TeamMaintainer
    }
    class ConfigSystem {
        +agent.profile
        +prime.max-memories
        +no-git-ops
    }
    class PrimeOutput {
        +outputPrimeContextWithOptions()
        +formatMemoriesForPrime()
    }

    Recipe --> AgentProfile : "governs instruction verbosity and git authority wording"
    ConfigSystem --> AgentProfile : "user-configured agent profile"
    ConfigSystem --> PrimeOutput : "control content emitted/filtered"
    PrimeOutput --> Recipe : "injected into instructions and hooks"

    note for PrimeOutput "Defined in cmd/bd/prime.go"
    note for Recipe "Defined in internal/recipes/recipes.go"
```

Sources:
- [cmd/bd/prime.go:102-105]()
- [cmd/bd/prime.go:201-208]()
- [internal/recipes/recipes.go:1-66]()

---

## Summary

- The Beads agent setup system uses **recipes** to manage injection of AI workflow instructions into various coding tools.
- Central to the system is `bd prime`, which outputs the **single source of truth** instructions, adapting to execution contexts and user policies.
- Injection uses **marker-based sections** within Markdown instruction files (e.g., `AGENTS.md`, `CLAUDE.md`), ensuring idempotency and versioning.
- Native hook support exists for tools like Claude Code, enabling auto-injection on agent session start via `settings.json`.

Sources:
- [cmd/bd/prime.go:38-143]()
- [cmd/bd/setup.go:29-103]()
- [cmd/bd/setup/agents.go:19-179]()
- [cmd/bd/setup/claude.go:17-210]()

---

# Page: Multi-Agent Coordination Patterns

# Multi-Agent Coordination Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/bd/bootstrap_embedded_test.go](cmd/bd/bootstrap_embedded_test.go)
- [cmd/bd/compact_embedded_test.go](cmd/bd/compact_embedded_test.go)
- [cmd/bd/config_embedded_test.go](cmd/bd/config_embedded_test.go)
- [cmd/bd/context_embedded_test.go](cmd/bd/context_embedded_test.go)
- [cmd/bd/doctor/multirepo.go](cmd/bd/doctor/multirepo.go)
- [cmd/bd/doctor/multirepo_test.go](cmd/bd/doctor/multirepo_test.go)
- [cmd/bd/doctor/perf.go](cmd/bd/doctor/perf.go)
- [cmd/bd/doctor_gastown_guard.go](cmd/bd/doctor_gastown_guard.go)
- [cmd/bd/dolt_autostart_lifecycle_integration_test.go](cmd/bd/dolt_autostart_lifecycle_integration_test.go)
- [cmd/bd/errors.go](cmd/bd/errors.go)
- [cmd/bd/explicit_db_nodb_test.go](cmd/bd/explicit_db_nodb_test.go)
- [cmd/bd/gitlab_integration_test.go](cmd/bd/gitlab_integration_test.go)
- [cmd/bd/hooks_embedded_test.go](cmd/bd/hooks_embedded_test.go)
- [cmd/bd/import_prefix_test.go](cmd/bd/import_prefix_test.go)
- [cmd/bd/info_embedded_test.go](cmd/bd/info_embedded_test.go)
- [cmd/bd/init_cancel_e2e_test.go](cmd/bd/init_cancel_e2e_test.go)
- [cmd/bd/init_contributor.go](cmd/bd/init_contributor.go)
- [cmd/bd/init_embedded_test.go](cmd/bd/init_embedded_test.go)
- [cmd/bd/init_noninteractive_test.go](cmd/bd/init_noninteractive_test.go)
- [cmd/bd/init_team.go](cmd/bd/init_team.go)
- [cmd/bd/kv_embedded_test.go](cmd/bd/kv_embedded_test.go)
- [cmd/bd/memory.go](cmd/bd/memory.go)
- [cmd/bd/memory_embedded_test.go](cmd/bd/memory_embedded_test.go)
- [cmd/bd/migration_freeze_gate_test.go](cmd/bd/migration_freeze_gate_test.go)
- [cmd/bd/onboard_embedded_test.go](cmd/bd/onboard_embedded_test.go)
- [cmd/bd/prime_embedded_test.go](cmd/bd/prime_embedded_test.go)
- [cmd/bd/protocol/lease_claim_test.go](cmd/bd/protocol/lease_claim_test.go)
- [cmd/bd/quickstart_embedded_test.go](cmd/bd/quickstart_embedded_test.go)
- [cmd/bd/reclaim.go](cmd/bd/reclaim.go)
- [cmd/bd/reclaim_test.go](cmd/bd/reclaim_test.go)
- [cmd/bd/scripttest_test.go](cmd/bd/scripttest_test.go)
- [cmd/bd/test_helpers_integration_test.go](cmd/bd/test_helpers_integration_test.go)
- [cmd/bd/testdata/auto_export.txt](cmd/bd/testdata/auto_export.txt)
- [cmd/bd/where.go](cmd/bd/where.go)
- [cmd/bd/where_embedded_test.go](cmd/bd/where_embedded_test.go)
- [cmd/bd/where_test.go](cmd/bd/where_test.go)
- [docs/multi-agent/federation.md](docs/multi-agent/federation.md)
- [internal/beads/beads_inherited_artifacts_test.go](internal/beads/beads_inherited_artifacts_test.go)
- [internal/beads/beads_integration_test.go](internal/beads/beads_integration_test.go)
- [internal/beads/routing_integration_test.go](internal/beads/routing_integration_test.go)
- [internal/compact/compactor_test.go](internal/compact/compactor_test.go)
- [internal/migration/freeze.go](internal/migration/freeze.go)
- [internal/storage/embeddeddolt/lease_replica_test.go](internal/storage/embeddeddolt/lease_replica_test.go)
- [internal/storage/issueops/lease.go](internal/storage/issueops/lease.go)
- [internal/storage/issueops/lease_replica_test.go](internal/storage/issueops/lease_replica_test.go)
- [internal/testutil/fixtures/fixtures.go](internal/testutil/fixtures/fixtures.go)
- [internal/testutil/fixtures/fixtures_test.go](internal/testutil/fixtures/fixtures_test.go)
- [issueops/claimer.go](issueops/claimer.go)
- [issueops/commenter.go](issueops/commenter.go)
- [test/conformance/roundtrip_test.go](test/conformance/roundtrip_test.go)

</details>



This page provides detailed technical patterns and implementation specifics for coordinating multiple AI agents in Beads. It covers core mechanisms such as atomic work claiming using leases, swarm molecules, ready fronts, ephemeral patrol cycles (wisps), agent prime context injection, persistent memory layers, and cross-repo routing for multi-agent towns [internal/storage/issueops/lease.go:19-126](), [docs/multi-agent/federation.md:193-206]().

---

## Work Claiming, Leases, and Reclaim Protocol

In multi-agent setups, preventing conflicting concurrent work on the same issue is critical. Beads coordinates access via an atomic claiming protocol integrated directly into commands like `ready` and `update` [internal/storage/issueops/lease.go:45-71]().

### Atomic Claiming and Row Locking
Agents claim work using a transaction-safe lease system. The keystone of dead-worker recovery and race detection in the Dolt storage backend is the `row_lock` cell [internal/storage/issueops/lease.go:45-58]():

- Dolt lacks native row locking and merges concurrent commits cell-by-cell. To prevent a reclaim operation from silently reverting an issue that an owner just closed, any write mutating status, assignee, or `started_at` must rewrite `row_lock` to a fresh random `int64` token [internal/storage/issueops/lease.go:45-71]().
- This forces Dolt to surface serialization conflicts (`1213`/`1205`), which transaction retry loops catch and replay [internal/storage/issueops/lease.go:67-70]().
- The default claim duration is governed by `DefaultLeaseTTL` (5 minutes), which can be overridden dynamically using context functional options [internal/storage/issueops/lease.go:19-35]().

### Heartbeats and Dead-Worker Reclaim
Workers maintain active claims by issuing heartbeats. If a worker dies or stalls, heartbeats stop, the `lease_expires_at` timestamp lapses, and `bd reclaim` transitions the issue back to `ready` status [cmd/bd/reclaim.go:19-32]().

<Note>
In federated multi-repo environments, lease tables are strictly clone-local and never replicate. Synchronization over the bridge only propagates issue status and assignee states, making grace windows and lease TTLs load-bearing relative to sync frequency [docs/multi-agent/federation.md:193-206]().
</Note>

Sources:
- [internal/storage/issueops/lease.go:19-126]()
- [docs/multi-agent/federation.md:193-206]()
- [cmd/bd/reclaim.go:19-32]()

---

## Swarm Molecules and Ready Fronts

Swarm molecules facilitate the coordination of complex epics where multiple agents work in parallel on non-conflicting tasks structured as a Directed Acyclic Graph (DAG) [cmd/bd/swarm.go:30-60]().

### Swarm Analysis and Ready Fronts
- An epic and its children are analyzed by `analyzeEpicForSwarm` to compute dependencies and identify **Ready Fronts** (waves of parallelizable work) [cmd/bd/swarm.go:45-49]().
- The `SwarmAnalysis` struct captures the entire structural report, including parallelism limits, estimated sessions, and warnings [cmd/bd/swarm.go:30-42]().
- The `bd swarm validate` command inspects the epic for incorrect dependency directions, missing dependencies, cycles, and disconnected subgraphs [cmd/bd/swarm.go:136-152]().

Sources:
- [cmd/bd/swarm.go:30-60]()
- [cmd/bd/swarm.go:136-220]()

---

## Agent Rigs, Patrol Cycles (Wisps), and Memory Integration

Higher-level agent operations leverage wisps, prime context injection, and the persistent memory storage plane [cmd/bd/prime.go:85-123](), [cmd/bd/memory.go:26-78]().

### Ephemeral Wisps (Vapor Phase)
Recurring operational agent loops (patrols) use **Wisps** (`Ephemeral=true`) [cmd/bd/wisp.go:32-69](). Wisps are stored in lightweight parallel tables (`wisp_dependencies`), preventing pollution of the primary issue backlog. They undergo lifecycle transitions via `bd mol wisp`, execution, and final cleanup via **Burning** (deletion) or **Squashing** (promotion to a persistent digest) [cmd/bd/wisp.go:32-69]().

### Prime Context Injection
To prevent agents from losing workflow track after context window compactions, `bd prime` outputs customized markdown context:
- Adapts output size depending on whether the Model Context Protocol (MCP) server is active [cmd/bd/prime.go:91-94]().
- Injects persistent memories from `bd remember` and respects policy profiles (`agent.profile`, such as `conservative` or `team-maintainer`) [cmd/bd/prime.go:102-112]().

### Persistent Memory Commands
Agents store and recall long-term notes via `bd remember`, `bd memories`, and `bd forget` [cmd/bd/memory.go:26-78](). The underlying storage accessor is resolved dynamically depending on direct CLI mode or proxied server mode via `openMemories` [cmd/bd/memory.go:26-34]().

Sources:
- [cmd/bd/prime.go:85-123]()
- [cmd/bd/memory.go:26-78]()
- [cmd/bd/wisp.go:32-69]()

---

## Cross-Repo Routing and Multi-Agent Towns

Coordination across distinct repositories ("towns") is achieved through bonding and pouring commands [cmd/bd/mol_bond.go:18-71](), [cmd/bd/pour.go:22-50]().

- **Polymorphic Bonding**: `bd mol bond` handles complex cross-context entity joins (`proto+mol` or `mol+mol`) [cmd/bd/mol_bond.go:24-32]().
- **Dynamic References**: The "Christmas Ornament" pattern enables agents to spawn scoped sub-tasks using explicit reference overrides (`--ref`) [cmd/bd/mol_bond.go:51-58]().
- **Pouring**: `bd mol pour` transforms solid issue templates into liquid, persistent operational beads within shared repositories [cmd/bd/pour.go:17-31]().

Sources:
- [cmd/bd/mol_bond.go:18-71]()
- [cmd/bd/pour.go:22-50]()

---

## Diagram: Swarm and Claiming Coordination Architecture

This diagram bridges natural language concepts of parallel work waves and conflict-free issue claims to their underlying Go code structures.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        ParallelWaves["Parallel Work Waves"]
        AtomicClaim["Exclusive Agent Claim"]
    end

    subgraph "Code_Entity_Space"
        ParallelWaves --> ReadyFrontStruct["ReadyFront struct (cmd/bd/swarm.go:45)"]
        ReadyFrontStruct --> SwarmAnalysisStruct["SwarmAnalysis struct (cmd/bd/swarm.go:30)"]
        AtomicClaim --> LeaseTTLConst["DefaultLeaseTTL (internal/storage/issueops/lease.go:26)"]
        AtomicClaim --> RowLockFunc["RowLockClause() (internal/storage/issueops/lease.go:107)"]
    end

    SwarmAnalysisStruct --> WaveExecution["Wave Execution"]
    WaveExecution --> AgentClaim["bd ready --claim"]
    AgentClaim --> RowLockFunc
```

Sources:
- [cmd/bd/swarm.go:30-49]()
- [internal/storage/issueops/lease.go:26-109]()

---

## Diagram: Wisp and Memory Injection Flow

This diagram illustrates how ephemeral operations (wisps) and persistent agent memories flow into the prime context injection pipeline.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        AgentPrompt["Agent Session Start"]
        OperationalLoop["Recurring Patrol"]
        LongTermInsight["Saved Insight"]
    end

    subgraph "Code_Entity_Space"
        AgentPrompt --> PrimeCmd["primeCmd (cmd/bd/prime.go:85)"]
        OperationalLoop --> WispStruct["Ephemeral Wisp (cmd/bd/wisp.go:32)"]
        LongTermInsight --> MemoriesAPI["memoryops.Memories (cmd/bd/memory.go:26)"]
    end

    WispStruct -- "bd mol wisp" --> Execution["Wisp Execution"]
    Execution -- "bd mol squash" --> Digest["Persistent Digest"]
    MemoriesAPI --> PrimeCmd
    PrimeCmd --> InjectedContext["Injected AI Prompt Context"]
```

Sources:
- [cmd/bd/prime.go:85-123]()
- [cmd/bd/memory.go:26-58]()
- [cmd/bd/wisp.go:32-69]()

---

# Page: Plugin System (Claude Code and Codex)

# Plugin System (Claude Code and Codex)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [CHANGELOG.md](CHANGELOG.md)
- [cmd/bd/info.go](cmd/bd/info.go)
- [cmd/bd/setup.go](cmd/bd/setup.go)
- [cmd/bd/setup/claude.go](cmd/bd/setup/claude.go)
- [cmd/bd/setup/claude_test.go](cmd/bd/setup/claude_test.go)
- [cmd/bd/setup/codex.go](cmd/bd/setup/codex.go)
- [cmd/bd/setup/codex_test.go](cmd/bd/setup/codex_test.go)
- [cmd/bd/setup/factory.go](cmd/bd/setup/factory.go)
- [cmd/bd/setup/gemini.go](cmd/bd/setup/gemini.go)
- [cmd/bd/setup/gemini_test.go](cmd/bd/setup/gemini_test.go)
- [cmd/bd/setup/mux.go](cmd/bd/setup/mux.go)
- [cmd/bd/setup/opencode.go](cmd/bd/setup/opencode.go)
- [cmd/bd/setup/opencode_test.go](cmd/bd/setup/opencode_test.go)
- [cmd/bd/setup_test.go](cmd/bd/setup_test.go)
- [cmd/bd/version.go](cmd/bd/version.go)
- [default.nix](default.nix)
- [integrations/beads-mcp/pyproject.toml](integrations/beads-mcp/pyproject.toml)
- [integrations/beads-mcp/src/beads_mcp/__init__.py](integrations/beads-mcp/src/beads_mcp/__init__.py)
- [internal/recipes/recipes.go](internal/recipes/recipes.go)
- [internal/recipes/recipes_test.go](internal/recipes/recipes_test.go)
- [npm-package/package.json](npm-package/package.json)

</details>



The purpose of this page is to document the shared `plugins/beads` package, the unified skill tree, Codex lifecycle hooks, the `bd codex-hook` command interface, marketplace registration, and `.claude/` project assets. These mechanisms integrate AI coding assistants—primarily Claude Code and Codex—with the Beads issue tracker workspace.

---

## Shared Skill Tree and Template Architecture

Claude Code, Codex, and related agent integrations share a consolidated skill tree defined within the shared plugin infrastructure [cmd/bd/setup/claude.go:21-27](). This tree maps core issue tracking workflows into AI instruction files (`CLAUDE.md`, `AGENTS.md`, or editor-specific rule files) [cmd/bd/setup/claude.go:21-27]().

The rendering pipeline supports profiles to manage content density:
- **`full`**: Emits a comprehensive CLI reference, issue states, and prioritization rules.
- **`minimal`**: Emits a compact pointer optimized for in-memory context management using `agents.ProfileMinimal` [cmd/bd/setup/claude.go:24-28]().

Key implementation characteristics include:
- **Plugin Packaging**: The `plugins/beads` directory houses shared assets and resource templates [.claude-plugin/marketplace.json:7-14]().
- **Marketplace Metadata**: The `.claude-plugin/marketplace.json` manifest defines the `beads` plugin (version `1.2.2`) pointing to `./plugins/beads` [.claude-plugin/marketplace.json:7-14]().
- **Recipe Management**: The `bd setup` command leverages `internal/recipes` to provision tool configurations [cmd/bd/setup.go:10-15](), executing specific built-in recipes like `claude` and `codex` [cmd/bd/setup.go:211-230]().
- **Atomic Settings Management**: Workspace configuration writes use `writeSettingsIfChanged` to prevent unnecessary file modification timestamps and preserve POSIX formatting [cmd/bd/setup/claude.go:85-94]().

```mermaid
graph "NaturalLanguageToCodeSpace" {
    "Configure Claude Plugin" --> RECIPE_CLAUDE[""cmd/bd/setup/claude.go: runClaudeRecipe""]
    "Configure Codex Skill" --> RECIPE_CODEX[""cmd/bd/setup.go: runCodexRecipe""]
    "Manage Settings JSON" --> SETTINGS_WRITE[""cmd/bd/setup/claude.go: writeSettingsIfChanged""]
    "Resolve Import Stubs" --> STUB_CHECK[""cmd/bd/setup/claude.go: isAgentsImportStub""]
}
```

Sources:
[.claude-plugin/marketplace.json:7-14](), [cmd/bd/setup/claude.go:21-94](), [cmd/bd/setup.go:10-15]()

---

## Lifecycle Hooks and Context Persistence

Lifecycle hooks maintain synchronization between the active agent context and the Beads database state, mitigating context loss during conversational compaction.

### Event Definitions
- **SessionStart**: Triggered when an agent session begins, executing `bd prime` to ingest issue single-source-of-truth metadata [cmd/bd/setup/claude_test.go:79-80]().
- **PreCompact**: Invoked prior to context compression to preserve high-priority state.
- **PostCompact**: Invoked after compression to reconcile agent memory.
- **UserPromptSubmit**: Fires on user input for dynamic context injection.

### Hook Management and Settings
The CLI mutates configuration files under `.claude/settings.json` or `~/.claude/settings.json`. The helper function `addHookCommand` verifies existing hooks and registers missing event handlers without duplicating entries [cmd/bd/setup/claude_test.go:68-180]().

Sources:
[cmd/bd/setup/claude_test.go:68-180](), [cmd/bd/setup.go:211-230]()

---

## Codex Integration and `bd codex-hook`

Codex environments utilize specialized skill definitions and native event handling hooks provisioned via `bd setup codex` [cmd/bd/setup.go:218-219](). 

### Execution Flow
The `bd codex-hook` subcommand interprets JSON payloads dispatched by the Codex runner, translating agent lifecycle transitions into appropriate Beads commands. Workspace settings paths are resolved through internal utilities, supporting both project-local (`.claude/settings.json`) and global (`~/.claude/settings.json`) installations [cmd/bd/setup/claude.go:62-73]().

```mermaid
graph "CodexIntegrationFlow" {
    CODEX_RUNNER[""Codex CLI Lifecycle""] --> HOOK_CMD[""cmd/bd/setup/codex.go: runCodexRecipe""]
    HOOK_CMD --> SETTINGS_MOD[""cmd/bd/setup/claude.go: addHookCommand""]
    SETTINGS_MOD --> AGENTS_WRITE[""AGENTS.md Guidance Injection""]
}
```

Sources:
[cmd/bd/setup.go:218-219](), [cmd/bd/setup/claude.go:62-73]()

---

## Marketplace Entry and Project Assets

Beads distributes its Claude integration package through a local marketplace manifest structure located at `.claude-plugin/marketplace.json`.

### Marketplace Manifest Structure
| Field | Value | Source Reference |
| :--- | :--- | :--- |
| Name | `beads-marketplace` | [.claude-plugin/marketplace.json:2-3]() |
| Owner | `Steve Yegge` | [.claude-plugin/marketplace.json:4-6]() |
| Plugin Name | `beads` | [.claude-plugin/marketplace.json:8-10]() |
| Source | `./plugins/beads` | [.claude-plugin/marketplace.json:9-11]() |
| Version | `1.2.2` | [.claude-plugin/marketplace.json:11-13]() |

Project-level assets (.claude/) are managed using deterministic helper routines such as `projectSettingsPath` and `globalSettingsPath` to locate and validate JSON configuration blocks [cmd/bd/setup/claude.go:62-73]().

Sources:
[.claude-plugin/marketplace.json:1-15](), [cmd/bd/setup/claude.go:62-73]()

---

## Agent Configuration and Runtime Flow

```mermaid
graph "ConfigurationToRuntimeFlow" {
    BD_SETUP[""cmd/bd/setup.go: runSetup""] --> RECIPE_LOOKUP[""cmd/bd/setup.go: lookupSetupRecipe""]
    RECIPE_LOOKUP --> MARKETPLACE["".claude-plugin/marketplace.json""]
    RECIPE_LOOKUP --> PLUGINS_DIR[""plugins/beads/""]
    RECIPE_LOOKUP --> CLAUDE_MD[""CLAUDE.md / AGENTS.md""]

    MARKETPLACE --> AGENT_EXE[""Claude / Codex Agent""]
    PLUGINS_DIR --> AGENT_EXE
    CLAUDE_MD --> AGENT_EXE
    
    AGENT_EXE -->|""Check State""| BD_INFO[""cmd/bd/info.go: infoCmd""]
    AGENT_EXE -->|""Manage Hooks""| BD_SETUP_CLAUDE[""cmd/bd/setup/claude.go: writeSettingsIfChanged""]
}
```

Sources:
[cmd/bd/setup.go:61-103](), [cmd/bd/setup/claude.go:85-94](), [cmd/bd/info.go:14-35](), [.claude-plugin/marketplace.json:1-15]()

---

## Summary

The plugin architecture unifies AI agent interactions across Claude Code and Codex. By leveraging the shared `plugins/beads` package, the `internal/recipes` configuration engine, and automated hook management in `cmd/bd/setup/claude.go`, Beads ensures reliable context synchronization across developer sessions.

Sources:
[.claude-plugin/marketplace.json:1-15](), [cmd/bd/setup/claude.go:21-94](), [cmd/bd/setup.go:61-103]()

---

# Page: External Tracker Integrations

# External Tracker Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/bd/linear.go](cmd/bd/linear.go)
- [cmd/bd/linear_test.go](cmd/bd/linear_test.go)
- [cmd/bd/sync_is_scoped_test.go](cmd/bd/sync_is_scoped_test.go)
- [cmd/bd/sync_push_pull.go](cmd/bd/sync_push_pull.go)
- [examples/linear-workflow/README.md](examples/linear-workflow/README.md)
- [internal/linear/client.go](internal/linear/client.go)
- [internal/linear/client_test.go](internal/linear/client_test.go)
- [internal/linear/fieldmapper.go](internal/linear/fieldmapper.go)
- [internal/linear/idempotency.go](internal/linear/idempotency.go)
- [internal/linear/idempotency_test.go](internal/linear/idempotency_test.go)
- [internal/linear/mapping.go](internal/linear/mapping.go)
- [internal/linear/mapping_test.go](internal/linear/mapping_test.go)
- [internal/linear/parent_reconcile.go](internal/linear/parent_reconcile.go)
- [internal/linear/parent_reconcile_test.go](internal/linear/parent_reconcile_test.go)
- [internal/linear/tracker.go](internal/linear/tracker.go)
- [internal/linear/tracker_test.go](internal/linear/tracker_test.go)
- [internal/linear/types.go](internal/linear/types.go)
- [internal/storage/dolt/metadata_schema_test.go](internal/storage/dolt/metadata_schema_test.go)
- [internal/tracker/engine.go](internal/tracker/engine.go)
- [internal/tracker/engine_test.go](internal/tracker/engine_test.go)
- [internal/tracker/tracker.go](internal/tracker/tracker.go)
- [internal/tracker/types.go](internal/tracker/types.go)
- [scripts/repro-dolt-hang/INCIDENT-REPORT.md](scripts/repro-dolt-hang/INCIDENT-REPORT.md)
- [scripts/repro-dolt-hang/main.go](scripts/repro-dolt-hang/main.go)

</details>



## Purpose and Scope

Beads provides a unified framework for bidirectional synchronization with third-party issue tracking systems. This integration layer enables teams to use `bd` locally with high performance and AI-friendly primitives while synchronizing seamlessly with centralized enterprise trackers. 

This page serves as a high-level overview of the external tracker integrations supported by Beads, explaining how the shared synchronization engine [internal/tracker/engine.go:115-132]() coordinates with tracker-specific adapters [internal/linear/tracker.go:25-32](). Detailed implementation guides, command references, and field mapping specifics are maintained on the child pages:
- **[Jira Integration](#6.1)**
- **[GitLab, Linear, GitHub, Azure DevOps, and Notion Integrations](#6.2)**

---

## Integration Architecture Overview

Beads uses a common synchronization engine (`tracker.Engine`) that implements a standardized **Pull → Detect → Resolve → Push** workflow across all supported backends [internal/tracker/engine.go:112-146](). Each third-party platform provides a dedicated adapter implementing the `tracker.IssueTracker` interface, handling platform-specific APIs, authentication modes, and type mappings [internal/linear/tracker.go:25-32]().

The relationship between user interaction, execution entrypoints, and core engine code entities is illustrated below:

**Integration Component Mapping**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserCmd["User CLI Command (e.g., bd linear sync)"]
        ExternalAPI["External Tracker API (Linear GraphQL API)"]
    end

    subgraph "Code_Entity_Space"
        RunSync["cmd/bd/linear.go: runLinearSync"]
        Engine["internal/tracker/engine.go: Engine"]
        TrackerInterface["internal/tracker/tracker.go: IssueTracker"]
        LinearTracker["internal/linear/tracker.go: Tracker"]
        LinearClient["internal/linear/client.go: Client"]
        Store["internal/storage/storage.go: Storage"]
    end

    UserCmd --> RunSync
    RunSync --> Engine
    Engine --> TrackerInterface
    TrackerInterface <|-- LinearTracker
    LinearTracker --> LinearClient
    LinearClient --> ExternalAPI
    Engine --> Store
```
Sources: [cmd/bd/linear.go:95-158](), [internal/tracker/engine.go:112-146](), [internal/linear/tracker.go:25-32](), [internal/linear/client.go:131-158]()

---

## Sync Engine Core Pattern

The shared `tracker.Engine` coordinates all synchronization steps, ensuring consistent behavior across different issue tracking platforms [internal/tracker/engine.go:112-146](). It relies on optional callback structs (`PullHooks` and `PushHooks`) to customize behavior per tracker, such as content hashing to prevent API quota exhaustion [internal/tracker/engine.go:43-110]().

| Phase | Description | Code Reference |
| :--- | :--- | :--- |
| **Detect** | Identifies local and remote updates since the last synchronization timestamp. | [internal/tracker/engine.go:115-132]() |
| **Resolve** | Evaluates conflicts using timestamp ordering, explicit flags (`--prefer-local`), or remote overrides. | [internal/tracker/types.go:181-187]() |
| **Pull** | Imports remote issues, mapping their fields and relationships into local beads storage. | [internal/tracker/engine.go:43-64]() |
| **Push** | Exports local issues to the external tracker, applying exclusions and caching state IDs. | [internal/tracker/engine.go:66-110]() |

Sources: [internal/tracker/engine.go:43-132](), [internal/tracker/types.go:181-187]()

---

## Supported Third-Party Trackers

### Jira Integration
The Jira integration supports bidirectional synchronization with Jira Cloud and On-Premise instances using REST APIs, handling Atlassian Document Format (ADF) for rich text descriptions and custom JQL filter queries.
*   **Commands**: `bd jira sync`, `bd jira status`, `bd jira push`, `bd jira pull` [cmd/bd/sync_push_pull.go:53-75]()
*   For details, see [Jira Integration](#6.1).

Sources: [cmd/bd/sync_push_pull.go:53-75]()

### GitLab, Linear, GitHub, Azure DevOps, and Notion Integrations
These platforms share the same underlying `tracker.Engine` architecture while providing tailored clients and mappers:
*   **Linear**: Supports multi-team configurations (`linear.team_ids`), OAuth client-credentials or API key authentication, milestone reconstruction, and rate-limit circuit breakers [cmd/bd/linear.go:27-52](), [internal/linear/tracker.go:44-117](), [internal/linear/client.go:238-257]().
*   **GitHub / GitLab**: Supports repository-scoped issue and merge request synchronization.
*   **Azure DevOps (ADO)**: Integrates work item tracking fields with beads types.
*   **Notion**: Maps database properties and page content to local issues.
*   For details, see [GitLab, Linear, GitHub, Azure DevOps, and Notion Integrations](#6.2).

Sources: [cmd/bd/linear.go:27-52](), [internal/linear/tracker.go:44-117](), [internal/linear/client.go:238-257]()

---

 సౌ**Configuration and Initialization Flow**

External trackers are initialized dynamically based on project configuration (`bd config`) or environment variables [internal/linear/tracker.go:44-117](). The initialization workflow loads authentication tokens, resolves project or team selectors, and constructs the mapping config layer.

**Tracker Initialization and Config Architecture**
```mermaid
graph LR
    subgraph "Code_Entity_Space"
        Storage["internal/storage/storage.go: Storage"]
        IssueTracker["internal/tracker/tracker.go: IssueTracker"]
        LinearTracker["internal/linear/tracker.go: Tracker"]
        MappingCfg["internal/linear/mapping.go: MappingConfig"]
    end

    IssueTracker <|-- LinearTracker : "implements"
    LinearTracker --> Storage : "GetConfig"
    LinearTracker --> MappingCfg : "LoadMappingConfig"
```
Sources: [internal/linear/tracker.go:44-117](), [internal/tracker/tracker.go:1-25]()

---

# Child Pages

- **[Jira Integration](#6.1)** — Bidirectional sync with Jira: `bd jira` commands, client implementations, field mapping, conflict resolution, and the tracker engine interface.
- **[GitLab, Linear, GitHub, Azure DevOps, and Notion Integrations](#6.2)** — Bidirectional sync with GitLab (`bd gitlab`), Linear (`bd linear`), GitHub (`bd github`), Azure DevOps (`bd ado`), and Notion (`bd notion`): client implementations, type mapping, conflict handling, sync commands, and configuration.

---

# Page: Jira Integration

# Jira Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/bd/jira.go](cmd/bd/jira.go)
- [cmd/bd/jira_test.go](cmd/bd/jira_test.go)
- [internal/jira/client.go](internal/jira/client.go)
- [internal/jira/client_test.go](internal/jira/client_test.go)
- [internal/jira/fieldmapper.go](internal/jira/fieldmapper.go)
- [internal/jira/retry_test.go](internal/jira/retry_test.go)
- [internal/jira/tracker.go](internal/jira/tracker.go)
- [internal/jira/tracker_test.go](internal/jira/tracker_test.go)
- [internal/jira/types.go](internal/jira/types.go)
- [internal/storage/role_accessor_decorator_test.go](internal/storage/role_accessor_decorator_test.go)
- [internal/storage/storage.go](internal/storage/storage.go)
- [internal/telemetry/role_accessor_decorator_test.go](internal/telemetry/role_accessor_decorator_test.go)
- [internal/telemetry/storage.go](internal/telemetry/storage.go)
- [issue_roles_external_test.go](issue_roles_external_test.go)

</details>



The Jira integration provides a bidirectional synchronization engine between local Beads issues and external Jira projects. It leverages the generic `tracker.Engine` framework, allowing users to import issues from Jira, export local Beads issues to Jira, and resolve conflicts using timestamp-based or other strategies.

This page documents the `bd jira` commands, the Jira client, the field mapping between Jira and Beads, conflict resolution strategies, and the interface between the Jira tracker and the generic tracker engine.

---

## Overview and Configuration

The Jira integration is implemented in the `internal/jira` package and registered with the global tracker registry via an `init` function [internal/jira/tracker.go:18-22](). It supports communication with Jira REST API versions 2 and 3 using a dedicated `Client` [internal/jira/client.go:103-122]().

### Tracker Implementation

- **`jira.Tracker`**: Implements `tracker.IssueTracker` interface and provides Jira-specific logic such as building JQL queries, handling pagination, updating issues, and managing workflow transitions [internal/jira/tracker.go:25-36]().
- **`jira.Client`**: Handles HTTP interactions with Jira REST API, supporting both basic authentication and API tokens [internal/jira/client.go:103-109]().
- **`jira.jiraFieldMapper`**: Maps fields between Jira’s JSON API format and Beads’ internal types, including priority, status, and issue type mapping [internal/jira/fieldmapper.go:12-19]().

### Configuration Keys

The following keys configure the Jira integration (settable via `bd config set` or environment variables):

| Key | Environment Variable | Description |
|:---|:---|:---|
| `jira.url` | `JIRA_URL` | Base Jira instance URL (e.g., `https://company.atlassian.net`) [internal/jira/tracker.go:64-68]() |
| `jira.project` | `JIRA_PROJECT` | Jira project key (e.g., `PROJ`), can be singular [internal/jira/tracker.go:73-75]() |
| `jira.projects` | `JIRA_PROJECTS` | Comma-separated list of project keys (multi-project support) [internal/jira/tracker.go:72-75]() |
| `jira.api_token` | `JIRA_API_TOKEN` | Jira API Token for authentication [internal/jira/tracker.go:81-84]() |
| `jira.username` | `JIRA_USERNAME` | Jira username or email address [internal/jira/tracker.go:80]() |
| `jira.api_version` | `JIRA_API_VERSION` | API version ("2" or "3"), defaults to "3" [internal/jira/tracker.go:88-93]() |
| `jira.pull_jql` | `JIRA_PULL_JQL` | Optional JQL filter fragment appended to Jira queries during pull [internal/jira/tracker.go:196-198]() |
| `jira.push_prefix` | - | Comma-separated list of Beads ID prefixes. Only issues with these prefixes will be pushed to Jira [cmd/bd/jira.go:28-29](). |
| `jira.status_map.*` | - | Custom mapping for status names (e.g., `jira.status_map.open "To Do"`) [internal/jira/tracker.go:98-107]() |
| `jira.type_map.*` | - | Custom mapping for issue types (e.g., `jira.type_map.bug "Bug"`) [internal/jira/tracker.go:109-118]() |
| `jira.priority_map.*` | - | Custom mapping for priorities (e.g., `jira.priority_map.0 "Highest"`) [internal/jira/tracker.go:120-129]() |
| `jira.custom_fields.*` | - | Global custom fields for Jira issues [internal/jira/tracker.go:131-161]() |
| `jira.custom_fields.<JiraType>.<FieldName>` | - | Custom fields specific to a Jira issue type [internal/jira/tracker.go:150-158](). |

Sources: [internal/jira/tracker.go:61-171](), [internal/jira/client.go:103-109](), [cmd/bd/jira.go:22-29]()

---

## Architecture and Data Flow

The Jira integration bridges natural language concepts and command invocations to concrete Go code entities in the `internal/jira` and `internal/tracker` packages.

### System Components and Code Entities

```mermaid
graph TD
    CLI["cmd/bd/jira.go:runJiraSync"] -->|"initializes"| Tracker["internal/jira.Tracker"]
    CLI -->|"creates engine"| Engine["internal/tracker.Engine"]
    Engine -->|"calls FetchIssues/PushIssue"| Tracker
    Tracker -->|"wraps HTTP API"| Client["internal/jira.Client"]
    Tracker -->|"translates fields"| Mapper["internal/jira.jiraFieldMapper"]
    Client -->|"executes HTTP requests"| JiraAPI["Jira REST API v2/v3"]
```
Sources: [cmd/bd/jira.go:98-167](), [internal/jira/tracker.go:25-36](), [internal/jira/client.go:103-122](), [internal/jira/fieldmapper.go:12-19]()

The synchronization layer is layered as follows:
- **CLI Layer**: Defines `bd jira` commands in `cmd/bd/jira.go` [cmd/bd/jira.go:44-67]().
- **Engine Layer**: Generic synchronization logic orchestrating pulling, conflict detection/resolution, and pushing.
- **Jira Tracker**: Implements Jira-specific behavior: constructing JQL queries, calling the Jira REST API client, applying field mapping, and handling workflow transitions [internal/jira/tracker.go:182-225]().
- **Jira Client**: Low-level HTTP client capable of fetching, creating, and updating Jira issues with support for pagination [internal/jira/client.go:166-233]().
- **Field Mapper**: Converts between Beads issue fields and Jira API fields [internal/jira/fieldmapper.go:157-188]().

Sources: [internal/jira/tracker.go:24-33](), [cmd/bd/jira.go:44-67](), [internal/jira/client.go:21-26]()

---

## Synchronization Logic

The synchronization cascade is managed by `tracker.Engine.Sync`, following these phases:

1. **Conflict Detection**
   When both pull and push are enabled (bidirectional sync), the engine detects conflicts between local and remote changes by comparing updated timestamps.

2. **Pull (Import)**
   The Jira tracker constructs a JQL query incorporating project keys and optional user-provided JQL fragments [internal/jira/tracker.go:183-213](). It fetches issues from Jira via the client, converts each to Beads format via the field mapper, and imports them into the local store [internal/jira/tracker.go:215-225]().

3. **Push (Export)**
   For new issues, creation is invoked. For existing issues, updates modify fields and manage workflow transitions. The `jira.push_prefix` configuration allows filtering which local Beads issues are pushed to Jira based on their ID prefix [cmd/bd/jira.go:28-29]().

4. **Conflict Resolution**
   Conflicts can be resolved by timestamp (default), always preferring local (Beads), or always preferring external (Jira) versions.

Sources: [internal/jira/tracker.go:182-261](), [cmd/bd/jira.go:28-29]()

---

## Field Mapping and Type Conversion

Mapping between Jira’s API representation and Beads issues is handled by `jiraFieldMapper` [internal/jira/fieldmapper.go:12-19]().

### Priority and Status Mapping

Beads uses integer priorities 0 (Critical) through 4 (Backlog). Jira uses named priorities like "Highest", "High", etc.

| Beads Priority | Default Jira Priority Name |
|:---|:---|
| 0 (Critical) | "Highest" [internal/jira/fieldmapper.go:33-34]() |
| 1 (High) | "High" [internal/jira/fieldmapper.go:35-36]() |
| 2 (Medium) | "Medium" [internal/jira/fieldmapper.go:37-38]() |
| 3 (Low) | "Low" [internal/jira/fieldmapper.go:39-40]() |
| 4 (Backlog) | "Lowest" [internal/jira/fieldmapper.go:41-42]() |

Similarly, status mapping converts Jira statuses like "To Do", "In Progress", "Done" to Beads `Status` enums [internal/jira/fieldmapper.go:73-93]().

### Custom Fields

Custom fields may be set globally or per Jira issue type. These are loaded during Tracker initialization and injected into issue create/update payloads [internal/jira/tracker.go:131-168]().

### Description Conversion (Plain Text <-> ADF)

Jira API v3 uses Atlassian Document Format (ADF), a structured JSON format, while Beads uses plain text.

- **Pull**: `DescriptionToPlainText` converts ADF JSON into plain text.
- **Push**: `PlainTextToADF` converts plain text into an ADF JSON document with paragraphs.

Sources: [internal/jira/fieldmapper.go:21-155](), [internal/jira/tracker.go:131-168](), [internal/jira/fieldmapper.go:190-202]()

---

## Workflow Status Transitions

Jira requires explicit transitions to move issues between workflow states. The Jira tracker handles this by checking the allowed transitions for an issue and executing the one that matches the target status name via `internal/jira.Client.GetIssueTransitions` and `internal/jira.Client.TransitionIssue`.

### Synchronization and Transition Flow

```mermaid
sequenceDiagram
    participant E as "internal/tracker.Engine"
    participant T as "internal/jira.Tracker"
    participant C as "internal/jira.Client"
    participant J as "Jira REST API"

    E->>T: "UpdateIssue(ctx, ti)"
    T->>C: "UpdateIssue(ctx, key, fields)"
    C->>J: "PUT /rest/api/{v}/issue/{key}"
    T->>C: "GetIssue(ctx, key)"
    C->>J: "GET /rest/api/{v}/issue/{key}"
    T->>T: "Compare status and field mappings"
    alt Status Mismatch
        T->>C: "GetIssueTransitions(ctx, key)"
        C->>J: "GET /rest/api/{v}/issue/{key}/transitions"
        T->>T: "Find transition ID matching target status"
        T->>C: "TransitionIssue(ctx, key, transitionID)"
        C->>J: "POST /rest/api/{v}/issue/{key}/transitions"
    end
```
Sources: [internal/jira/tracker.go:230-261](), [internal/jira/client.go:273-305]()

---

## Client Resilience and Retries

The Jira `Client` handles HTTP interactions and pagination [internal/jira/client.go:166-233](). It is designed to handle API version differences (v2 vs v3) particularly in pagination strategies and description formatting [internal/jira/client.go:125-131](). 

### Resilience Features
- **Retries**: The client implements exponential backoff with retries for transient failures like rate limiting or service unavailability.
- **Pagination**: Handles JQL search pagination using `nextPageToken` for v3 and `startAt` for v2 [internal/jira/client.go:166-230]().

Sources: [internal/jira/client.go:103-400](), [internal/jira/client.go:166-230]()

---

# Page: GitLab, Linear, GitHub, Azure DevOps, and Notion Integrations

# GitLab, Linear, GitHub, Azure DevOps, and Notion Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/bd/gitlab.go](cmd/bd/gitlab.go)
- [cmd/bd/gitlab_test.go](cmd/bd/gitlab_test.go)
- [cmd/bd/linear.go](cmd/bd/linear.go)
- [cmd/bd/linear_test.go](cmd/bd/linear_test.go)
- [cmd/bd/sync_is_scoped_test.go](cmd/bd/sync_is_scoped_test.go)
- [cmd/bd/sync_push_pull.go](cmd/bd/sync_push_pull.go)
- [examples/linear-workflow/README.md](examples/linear-workflow/README.md)
- [internal/gitlab/client.go](internal/gitlab/client.go)
- [internal/gitlab/client_test.go](internal/gitlab/client_test.go)
- [internal/gitlab/fieldmapper.go](internal/gitlab/fieldmapper.go)
- [internal/gitlab/links.go](internal/gitlab/links.go)
- [internal/gitlab/links_test.go](internal/gitlab/links_test.go)
- [internal/gitlab/mapping.go](internal/gitlab/mapping.go)
- [internal/gitlab/mapping_test.go](internal/gitlab/mapping_test.go)
- [internal/gitlab/tracker.go](internal/gitlab/tracker.go)
- [internal/gitlab/tracker_state_test.go](internal/gitlab/tracker_state_test.go)
- [internal/gitlab/tracker_test.go](internal/gitlab/tracker_test.go)
- [internal/gitlab/types.go](internal/gitlab/types.go)
- [internal/gitlab/types_test.go](internal/gitlab/types_test.go)
- [internal/linear/client.go](internal/linear/client.go)
- [internal/linear/client_test.go](internal/linear/client_test.go)
- [internal/linear/fieldmapper.go](internal/linear/fieldmapper.go)
- [internal/linear/idempotency.go](internal/linear/idempotency.go)
- [internal/linear/idempotency_test.go](internal/linear/idempotency_test.go)
- [internal/linear/mapping.go](internal/linear/mapping.go)
- [internal/linear/mapping_test.go](internal/linear/mapping_test.go)
- [internal/linear/parent_reconcile.go](internal/linear/parent_reconcile.go)
- [internal/linear/parent_reconcile_test.go](internal/linear/parent_reconcile_test.go)
- [internal/linear/tracker.go](internal/linear/tracker.go)
- [internal/linear/tracker_test.go](internal/linear/tracker_test.go)
- [internal/linear/types.go](internal/linear/types.go)
- [internal/storage/dolt/metadata_schema_test.go](internal/storage/dolt/metadata_schema_test.go)
- [internal/tracker/engine.go](internal/tracker/engine.go)
- [internal/tracker/engine_test.go](internal/tracker/engine_test.go)
- [internal/tracker/tracker.go](internal/tracker/tracker.go)
- [internal/tracker/types.go](internal/tracker/types.go)
- [scripts/repro-dolt-hang/INCIDENT-REPORT.md](scripts/repro-dolt-hang/INCIDENT-REPORT.md)
- [scripts/repro-dolt-hang/main.go](scripts/repro-dolt-hang/main.go)

</details>



## Purpose and Scope

This page documents the technical implementation of bidirectional synchronization between Beads (`bd`) and external issue trackers, focusing on **GitLab**, **Linear**, **GitHub**, **Azure DevOps (ADO)**, and **Notion**. These integrations allow teams to use Beads as an offline-capable, local-first workflow engine while maintaining a synchronized source of truth on collaborative SaaS platforms. All tracker integrations are built on top of a shared synchronization engine (`internal/tracker/engine.go`) that standardizes conflict detection, state mapping, and push/pull orchestration.

Sources: [internal/tracker/engine.go:115-146](), [cmd/bd/gitlab.go:25-45](), [cmd/bd/linear.go:27-92]()

---

## Shared Synchronization Engine

The core synchronization logic across all supported external trackers is centralized in the `Engine` struct [internal/tracker/engine.go:115-132](). The engine implements a consistent **Pull → Detect → Resolve → Push** workflow [internal/tracker/engine.go:149-201]().

### Sync Lifecycle and Hooks

1.  **Pull Phase**: Fetches remote issues via `Tracker.FetchIssues` or `Tracker.FetchIssuesSince` and imports/updates them in local storage through `doPull` [internal/tracker/engine.go:319-387](). Trackers can customize ID generation via `PullHooks.GenerateID` and pre-processing via `PullHooks.TransformIssue` [internal/tracker/engine.go:41-64]().
2.  **Conflict Detection**: Compares local and remote modification timestamps against the last synchronization watermark using `DetectConflicts` [internal/tracker/engine.go:204-257]().
3.  **Conflict Resolution**: Resolves concurrent modifications using strategies like `prefer-newer`, `prefer-local`, or `prefer-external` via `resolveConflicts` [internal/tracker/engine.go:260-316]().
4.  **Push Phase**: Exports local creations and modifications back to the remote tracker via `doPush` [internal/tracker/engine.go:484-585](). It optimizes network utilization using `PushHooks.ContentHash` to short-circuit remote fetches when local content matches the cached fingerprint [internal/tracker/engine.go:78-88]().

Title: Sync Engine and Platform Client Mapping
```mermaid
graph TD
    subgraph "CLI_Layer"
        GL_CMD["cmd/bd/gitlab.go: runGitLabSync"]
        LN_CMD["cmd/bd/linear.go: runLinearSync"]
    end

    subgraph "Sync_Engine_Space"
        ENGINE["internal/tracker/engine.go: Engine"]
        RESOLVER["internal/tracker/engine.go: resolveConflicts"]
        STORE["internal/tracker/engine.go: lifecycleStorage"]
        PULL_HOOKS["internal/tracker/engine.go: PullHooks"]
        PUSH_HOOKS["internal/tracker/engine.go: PushHooks"]
    end

    subgraph "Implementation_Space"
        GL_TRACKER["internal/gitlab/tracker.go: Tracker"]
        LN_TRACKER["internal/linear/tracker.go: Tracker"]
        
        GL_CLIENT["internal/gitlab/client.go: Client"]
        LN_CLIENT["internal/linear/client.go: Client"]
    end

    GL_CMD --> ENGINE
    LN_CMD --> ENGINE
    
    ENGINE --> GL_TRACKER
    ENGINE --> LN_TRACKER
    
    ENGINE --> PULL_HOOKS
    ENGINE --> PUSH_HOOKS
    
    GL_TRACKER --> GL_CLIENT
    LN_TRACKER --> LN_CLIENT
    
    ENGINE <--> STORE
    ENGINE --> RESOLVER
```

Sources: [internal/tracker/engine.go:115-146](), [internal/tracker/engine.go:41-110](), [cmd/bd/gitlab.go:60-61](), [cmd/bd/linear.go:157-158](), [internal/linear/tracker.go:26-32](), [internal/linear/tracker.go:44-117]()

---

## GitLab Integration

The GitLab integration uses a REST-based `gitlab.Client` [internal/gitlab/client.go:18-27]() and supports project-level and group-level issue synchronization [internal/gitlab/client.go:78-83]().

-   **Configuration**: Managed via `bd config` or environment variables such as `GITLAB_TOKEN`, `GITLAB_PROJECT_ID`, and `GITLAB_GROUP_ID` [cmd/bd/gitlab.go:39-44]().
-   **Pagination & Retries**: Handles paginated REST responses using `X-Next-Page` headers [internal/gitlab/client_test.go:136-168]() and implements exponential backoff with `Retry-After` header parsing for transient failures and rate limits [internal/gitlab/client.go:112-189]().
-   **Dependency Mapping**: Maps GitLab issue links (`blocks`, `is_blocked_by`, `relates_to`) to Beads dependencies using `IssueLink` structs [internal/gitlab/types.go:139-144]().
-   **Field Mapping**: Translates GitLab states (`opened`, `closed`, `reopened`) and metadata (labels, milestones, assignees) to Beads equivalents via `gitlab/fieldmapper.go`.

Sources: [cmd/bd/gitlab.go:25-45](), [internal/gitlab/client.go:18-27](), [internal/gitlab/client.go:112-189](), [internal/gitlab/client_test.go:136-168](), [internal/gitlab/types.go:139-144]()

---

## Linear Integration

Linear integration interacts with Linear's GraphQL API [internal/linear/client.go:23-114]() and supports multi-team topologies.

-   **Multi-Team Support**: The `Tracker` struct maintains a map of `Client` instances keyed by Team ID, allowing batch sync operations across multiple teams in a single execution [internal/linear/tracker.go:27-30](), [internal/linear/tracker.go:91-113]().
-   **Rate Limiting & Circuit Breaker**: Implements `rateLimitState` to monitor remaining API quota headers and trips a circuit breaker (`ErrRateLimitExhausted`) when quota falls below a configurable floor (default 100) [internal/linear/client.go:238-257](), [internal/linear/types.go:38-40]().
-   **Idempotency**: Prevents duplicate issue creation during network interruptions by injecting stable idempotency markers derived from issue metadata via `CreateIssueIdempotent` [internal/linear/tracker.go:218-223]().
-   **Field & State Mapping**: Configurable priority mappings (Linear 0–4 to Beads 0–4) and state mappings are managed via `MappingConfig` [internal/linear/mapping.go:129-163]().
-   **Description Formatting**: Aggregates structured fields (Acceptance Criteria, Design, Notes) into Linear markdown descriptions using `BuildLinearDescription` [internal/linear/mapping.go:26-38]().

Sources: [internal/linear/client.go:23-114](), [internal/linear/client.go:238-257](), [internal/linear/tracker.go:27-30](), [internal/linear/tracker.go:91-113](), [internal/linear/tracker.go:218-223](), [internal/linear/types.go:38-40](), [internal/linear/mapping.go:26-38](), [internal/linear/mapping.go:129-163]()

---

## Conflict Handling and Resolution

When an issue is modified both locally and remotely since the last synchronization, the engine detects and resolves conflicts according to user-selected flags or default timestamp heuristics.

### Resolution Strategies

Strategies are configured via CLI flags or config variables processed by `getConflictStrategy` [cmd/bd/gitlab.go:120-142]():

| Flag | Behavior | Code Enum |
| :--- | :--- | :--- |
| `--prefer-local` | Local Beads version always wins | `ConflictStrategyPreferLocal` |
| `--prefer-external` | Remote tracker version always wins | `ConflictStrategyPreferGitLab` |
| `--prefer-newer` | Most recent `UpdatedAt` timestamp wins (default) | `ConflictStrategyPreferNewer` |

### Conflict Detection Data Flow

Title: Conflict Resolution Logic
```mermaid
graph LR
    subgraph "Conflict_Detection"
        LOCAL["internal/types/issue.go: UpdatedAt"]
        REMOTE["internal/tracker/types.go: TrackerIssue.UpdatedAt"]
        LAST_SYNC["internal/storage/storage.go: GetConfig('last_sync')"]
    end
    
    LOCAL -- "> LAST_SYNC" --> POTENTIAL_CONFLICT["Potential Conflict"]
    REMOTE -- "> LAST_SYNC" --> POTENTIAL_CONFLICT
    POTENTIAL_CONFLICT -- "Both True" --> CONFLICT_STATE["internal/tracker/engine.go: DetectConflicts"]
    CONFLICT_STATE -- "Strategy: PreferNewer" --> WINNER["Latest Timestamp Wins"]
```

Sources: [cmd/bd/gitlab.go:107-142](), [internal/tracker/engine.go:204-257]()

---

## Summary Table of Tracker Integrations

| Tracker | CLI Command | Implementation Package | Protocol |
| :--- | :--- | :--- | :--- |
| GitLab | `bd gitlab sync` | `internal/gitlab` | REST v4 |
| Linear | `bd linear sync` | `internal/linear` | GraphQL |
| Jira | `bd jira sync` | `internal/jira` | REST |

Sources: [cmd/bd/gitlab.go:48-61](), [cmd/bd/linear.go:95-158](), [internal/tracker/engine.go:115-146]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agent/workflows/resolve-beads-conflict.md](.agent/workflows/resolve-beads-conflict.md)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [AGENTS.md](AGENTS.md)
- [AGENT_INSTRUCTIONS.md](AGENT_INSTRUCTIONS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [PR_MAINTAINER_GUIDELINES.md](PR_MAINTAINER_GUIDELINES.md)
- [README.md](README.md)
- [RELEASING.md](RELEASING.md)
- [cmd/bd/onboard.go](cmd/bd/onboard.go)
- [cmd/bd/onboard_test.go](cmd/bd/onboard_test.go)
- [engdocs/CI_CLEANUP_PLAN.md](engdocs/CI_CLEANUP_PLAN.md)
- [engdocs/LINTING.md](engdocs/LINTING.md)
- [npm-package/scripts/postinstall.js](npm-package/scripts/postinstall.js)
- [npm-package/test/integration.test.js](npm-package/test/integration.test.js)
- [scripts/README.md](scripts/README.md)
- [scripts/bump-version.sh](scripts/bump-version.sh)
- [scripts/ci/fmt-check.sh](scripts/ci/fmt-check.sh)
- [scripts/ci/pr-lint.sh](scripts/ci/pr-lint.sh)
- [scripts/pr-preflight.sh](scripts/pr-preflight.sh)
- [scripts/pr_preflight_test.go](scripts/pr_preflight_test.go)
- [scripts/prlintmake/prlintmake_test.go](scripts/prlintmake/prlintmake_test.go)
- [scripts/test.sh](scripts/test.sh)
- [scripts/test_script_test.go](scripts/test_script_test.go)
- [scripts/upgrade-smoke-test.sh](scripts/upgrade-smoke-test.sh)

</details>



The **Beads** (`bd`) codebase is a Go-based system designed for high-performance issue tracking and AI agent coordination. It leverages a dual-layer architecture: a CLI frontend built with Cobra and a specialized Dolt (SQL-with-Git) storage backend.

This guide provides a high-level overview aimed at contributors, covering the project structure, build system, testing philosophy, CI/CD pipelines, release process, and observability. For detailed instructions on each area, see the linked child pages.

---

## Development Environment

Beads requires **Go 1.26+** (as specified in `go.mod` [Makefile:79-82]() and enforced by `GOTOOLCHAIN` in the build system [Makefile:81-82]()) and utilizes **CGO** for its embedded database engine to interact with Dolt efficiently [Makefile:73-73]().

### System Dependencies

- **C Compiler:** Required for the embedded Dolt database engine. Unix-like systems typically use `gcc` or `clang`, while Windows requires a MinGW-w64 toolchain [Makefile:73-73](), [Makefile:95-120]().
- **ICU Policy:** Production builds use the `gms_pure_go` build tag [Makefile:89-89]() to substitute ICU-backed regex with Go's standard library. This eliminates shared-library runtime dependencies, making release binaries portable across Linux distros [Makefile:84-88](), [Makefile:129-134]().
- **Git:** Required for running the test suite, as many integration tests manipulate repositories directly [AGENT_INSTRUCTIONS.md:65-72]().

### Build System

The build is managed via a `Makefile`, which abstracts platform nuances and enforces build flags for consistency:

- `make build` compiles the `bd` binary with build tag `gms_pure_go` and embeds the git commit hash [Makefile:93-127]().
- `make install` compiles and installs the binary locally to `~/.local/bin` (or `$USERPROFILE/.local/bin` on Windows) [Makefile:55-62]().
- `make doctor-build` diagnoses the local environment for common build traps, such as missing C compilers or incorrect `GOFLAGS` [Makefile:135-158]().

#### Development Environment Diagram: Mapping Natural Language Intents to Build Commands

```mermaid
graph TD
    subgraph "Natural-Language-Space"
        ["Build bd CLI"]
        ["Run Tests"]
        ["Check Environment"]
    end

    subgraph "Code-Entity-Space"
        ["Makefile: build target"]
        ["Makefile: test target"]
        ["Makefile: doctor-build target"]
        ["go build -tags gms_pure_go ./cmd/bd"]
        ["scripts/test.sh"]
        ["go env GOFLAGS"]
    end

    ["Build bd CLI"] -->|invokes| ["Makefile: build target"]
    ["Run Tests"] -->|invokes| ["Makefile: test target"]
    ["Check Environment"] -->|invokes| ["Makefile: doctor-build target"]

    ["Makefile: build target"] -->|executes| ["go build -tags gms_pure_go ./cmd/bd"]
    ["Makefile: test target"] -->|executes| ["scripts/test.sh"]
    ["Makefile: doctor-build target"] -->|checks| ["go env GOFLAGS"]
```
Sources: [Makefile:93-127](), [Makefile:135-158](), [CONTRIBUTING.md:19-30]()

---

## Testing Philosophy and Conformance

Beads applies a multi-tiered testing strategy designed to maintain data integrity, architectural correctness, and cross-platform stability.

- **Fast CLI Testing:** The test suite utilizes in-process testing patterns to achieve high coverage without the overhead of repeated process spawning [AGENT_INSTRUCTIONS.md:78-82]().
- **Isolation:** Developers are strictly instructed to use disposable working directories and `t.TempDir()` to prevent polluting production databases [AGENT_INSTRUCTIONS.md:31-62]().
- **Test Runner:** The `scripts/test.sh` script is the canonical entry point, handling build flags, environment isolation via `beads_test_env_enter`, and automatic skipping of known broken tests listed in `.test-skip` [scripts/test.sh:1-29](), [scripts/test.sh:180-194]().
- **Backend Conformance:** Storage backends implement strict contract suites (`backend/` and `issueops/`) verifying role bundles and operations.

For comprehensive testing practices including build tags (`gms_pure_go`/CGO), unit/integration/Dolt tests, testutil helpers, the regression framework, Oracle A differential harness, and backend conformance suites, see [Building and Testing](#7.1).
Sources: [AGENT_INSTRUCTIONS.md:31-82](), [scripts/test.sh:1-195](), [scripts/README.md:22-34](), [CONTRIBUTING.md:132-135]()

---

## CI/CD and Release Process

The project uses automated pipelines on GitHub Actions paired with GoReleaser for packaging and distribution.

- **CI Pipelines:** Execute core logic tests, policy checks, and package validation for MCP (Python) and npm [Makefile:46-48](), [scripts/README.md:5-20]().
- **Release Automation:** Routine releases are handled via the `beads-release` formula or release scripts, which automate versioning, tagging, and multi-channel publishing [RELEASING.md:29-41](), [scripts/bump-version.sh:1-38]().
- **Multi-Platform Packaging:** Binaries and packages are published for GitHub releases, Homebrew, PyPI (`beads-mcp`), npm (`@beads/bd`), and Nix/Winget integration paths [RELEASING.md:20-28]().
- **Package Gates:** Release critical package gates (`make ci-package-mcp` and `make ci-package-npm`) must pass before publishing artifacts to PyPI or npm [RELEASING.md:173-183](), [scripts/README.md:40-48]().

For detailed GitHub Actions workflows, GoReleaser configurations, version bumping scripts, packaging targets, release gates, and the complete release checklist, see [CI/CD and Release Process](#7.2).
Sources: [RELEASING.md:1-240](), [scripts/README.md:91-154](), [npm-package/scripts/postinstall.js:1-150]()

---

## Observability and Telemetry

Beads integrates OpenTelemetry to provide insight into its runtime behavior and storage operations.

- **Metrics Export:** Metrics can be enabled via OTLP by setting the `BD_OTEL_METRICS_URL` environment variable.
- **Metric Types:** Available metrics include storage operation counts, command latency, and resource utilization.
- **Audit Logging:** Structured audit logs capture sensitive command execution and state mutations.

Further configuration, metric definitions, OTLP exporters, and the recommended local observability stack are detailed in [Observability and Telemetry](#7.3).
Sources: [cmd/bd/onboard.go:9-10]()

---

## Documentation, Examples, and Library Usage

Beads maintains comprehensive documentation and examples to support developers embedding the tool or building extensions:

- **Docs Site:** Built with Mintlify using source files in `docs/` and metadata in `docs.json`, accompanied by tooling in `tools/docsmint` and internal developer docs under `engdocs/`.
- **Examples Directory:** Contains reference formulas, agent patterns, Go extension samples, and library embedding examples via `beads.go`.

For full details on the docs site generation, engdocs, the `examples/` directory, and programmatic embedding of Beads as a Go library, see [Docs Site, Examples, and Library Usage](#7.4).
Sources: [README.md:13-15](), [AGENT_INSTRUCTIONS.md:17-25]()

---

## Project Structure and Code Entity Mapping

### Code Entity Mapping: Build and Release Infrastructure

This diagram bridges conceptual release requirements to the specific implementation entities in the codebase:

```mermaid
graph LR
    subgraph "Natural-Language-Space"
        ["Version Bumping"]
        ["Binary Packaging"]
        ["Package Validation"]
    end

    subgraph "Code-Entity-Space"
        ["scripts/update-versions.sh"]
        ["beads-release formula"]
        ["GoReleaser"]
        ["make ci-package-mcp"]
        ["make ci-package-npm"]
    end

    ["Version Bumping"] -->|handled by| ["scripts/update-versions.sh"]
    ["Version Bumping"] -->|orchestrated by| ["beads-release formula"]
    ["Binary Packaging"] -->|managed by| ["GoReleaser"]
    ["Package Validation"] -->|executed via| ["make ci-package-mcp"]
    ["Package Validation"] -->|executed via| ["make ci-package-npm"]
```
Sources: [scripts/bump-version.sh:1-38](), [RELEASING.md:43-52](), [Makefile:47-47](), [scripts/README.md:40-48]()

---

## Summary and Next Steps for Contributors

- **Environment Setup:** Run `make build` and `make doctor-build` to verify your toolchain [Makefile:93-158]().
- **Testing:** Use `make test` for general verification. Ensure you have `git` and a C compiler available [CONTRIBUTING.md:14-14]().
- **Coding Standards:** Follow `go.mod` requirements and ensure `make ci-pr-lint` passes with zero findings [AGENT_INSTRUCTIONS.md:9-15](), [CONTRIBUTING.md:62-81]().
- **Maintainer Policy:** Before triaging or merging PRs, review the [Maintainer PR Guidelines](PR_MAINTAINER_GUIDELINES.md) to ensure contributor protection and attribution [PR_MAINTAINER_GUIDELINES.md:1-28]().

For detailed technical instructions and scripts, please follow the links to the child pages:

- [Building and Testing](#7.1)
  - [Backend Conformance Suite](#7.1.1)
- [CI/CD and Release Process](#7.2)
- [Observability and Telemetry](#7.3)
- [Docs Site, Examples, and Library Usage](#7.4)

---

# Page: Building and Testing

# Building and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [RELEASING.md](RELEASING.md)
- [beads_test.go](beads_test.go)
- [cmd/bd/backup_embedded_test.go](cmd/bd/backup_embedded_test.go)
- [cmd/bd/branch_embedded_test.go](cmd/bd/branch_embedded_test.go)
- [cmd/bd/cli_coverage_show_test.go](cmd/bd/cli_coverage_show_test.go)
- [cmd/bd/cli_fast_test.go](cmd/bd/cli_fast_test.go)
- [cmd/bd/conflicts_conclude_integration_test.go](cmd/bd/conflicts_conclude_integration_test.go)
- [cmd/bd/dep_cycles_test.go](cmd/bd/dep_cycles_test.go)
- [cmd/bd/doctor/dolt_e2e_test.go](cmd/bd/doctor/dolt_e2e_test.go)
- [cmd/bd/doctor/dolt_phantom_test.go](cmd/bd/doctor/dolt_phantom_test.go)
- [cmd/bd/doctor/fix/suite_temp_test.go](cmd/bd/doctor/fix/suite_temp_test.go)
- [cmd/bd/doctor/fix/testmain_cgo_test.go](cmd/bd/doctor/fix/testmain_cgo_test.go)
- [cmd/bd/doctor/fix/testmain_nocgo_test.go](cmd/bd/doctor/fix/testmain_nocgo_test.go)
- [cmd/bd/doctor/suite_temp_test.go](cmd/bd/doctor/suite_temp_test.go)
- [cmd/bd/doctor/testmain_nocgo_test.go](cmd/bd/doctor/testmain_nocgo_test.go)
- [cmd/bd/export_embedded_test.go](cmd/bd/export_embedded_test.go)
- [cmd/bd/export_test.go](cmd/bd/export_test.go)
- [cmd/bd/federation_embedded_test.go](cmd/bd/federation_embedded_test.go)
- [cmd/bd/import_embedded_test.go](cmd/bd/import_embedded_test.go)
- [cmd/bd/main_errors_test.go](cmd/bd/main_errors_test.go)
- [cmd/bd/prompt_test.go](cmd/bd/prompt_test.go)
- [cmd/bd/protocol/helpers_test.go](cmd/bd/protocol/helpers_test.go)
- [cmd/bd/protocol/json_contract_test.go](cmd/bd/protocol/json_contract_test.go)
- [cmd/bd/remote_migrate_gate_test.go](cmd/bd/remote_migrate_gate_test.go)
- [cmd/bd/restore_embedded_test.go](cmd/bd/restore_embedded_test.go)
- [cmd/bd/schema_skew_test.go](cmd/bd/schema_skew_test.go)
- [cmd/bd/test_helpers_pure_test.go](cmd/bd/test_helpers_pure_test.go)
- [cmd/bd/vc_embedded_test.go](cmd/bd/vc_embedded_test.go)
- [engdocs/CI_CLEANUP_PLAN.md](engdocs/CI_CLEANUP_PLAN.md)
- [engdocs/LINTING.md](engdocs/LINTING.md)
- [internal/molecules/testmain_test.go](internal/molecules/testmain_test.go)
- [internal/storage/dolt/conformance_test.go](internal/storage/dolt/conformance_test.go)
- [internal/storage/dolt/dolt_benchmark_purge_test.go](internal/storage/dolt/dolt_benchmark_purge_test.go)
- [internal/storage/dolt/dolt_benchmark_test.go](internal/storage/dolt/dolt_benchmark_test.go)
- [internal/storage/dolt/history_test.go](internal/storage/dolt/history_test.go)
- [internal/storage/dolt/iter_dependents.go](internal/storage/dolt/iter_dependents.go)
- [internal/storage/dolt/iter_issues.go](internal/storage/dolt/iter_issues.go)
- [internal/storage/dolt/labels_test.go](internal/storage/dolt/labels_test.go)
- [internal/storage/dolt/testmain_test.go](internal/storage/dolt/testmain_test.go)
- [internal/storage/embeddeddolt/cmd/main.go](internal/storage/embeddeddolt/cmd/main.go)
- [internal/storage/embeddeddolt/concurrency_test.go](internal/storage/embeddeddolt/concurrency_test.go)
- [internal/storage/embeddeddolt/conformance_test.go](internal/storage/embeddeddolt/conformance_test.go)
- [internal/storage/embeddeddolt/create_issue_test.go](internal/storage/embeddeddolt/create_issue_test.go)
- [internal/storage/embeddeddolt/open.go](internal/storage/embeddeddolt/open.go)
- [internal/storage/embeddeddolt/open_stub.go](internal/storage/embeddeddolt/open_stub.go)
- [internal/storage/embeddeddolt/open_test.go](internal/storage/embeddeddolt/open_test.go)
- [internal/storage/embeddeddolt/schema.go](internal/storage/embeddeddolt/schema.go)
- [internal/storage/embeddeddolt/schema_test.go](internal/storage/embeddeddolt/schema_test.go)
- [internal/storage/embeddeddolt/test_fixture_test.go](internal/storage/embeddeddolt/test_fixture_test.go)
- [internal/storage/schema/migrations/0052_add_date_indexes.down.sql](internal/storage/schema/migrations/0052_add_date_indexes.down.sql)
- [internal/storage/schema/migrations/0052_add_date_indexes.up.sql](internal/storage/schema/migrations/0052_add_date_indexes.up.sql)
- [internal/storage/sqlbuild/filter_test.go](internal/storage/sqlbuild/filter_test.go)
- [internal/testutil/suite_temp.go](internal/testutil/suite_temp.go)
- [internal/testutil/suite_temp_test.go](internal/testutil/suite_temp_test.go)
- [internal/testutil/testdoltbranch.go](internal/testutil/testdoltbranch.go)
- [internal/testutil/testdoltbranch_test.go](internal/testutil/testdoltbranch_test.go)
- [internal/testutil/testdoltserver.go](internal/testutil/testdoltserver.go)
- [internal/testutil/testdoltserver_env_test.go](internal/testutil/testdoltserver_env_test.go)
- [internal/testutil/testdoltserver_windows.go](internal/testutil/testdoltserver_windows.go)
- [internal/tracker/testmain_test.go](internal/tracker/testmain_test.go)
- [npm-package/scripts/postinstall.js](npm-package/scripts/postinstall.js)
- [npm-package/test/integration.test.js](npm-package/test/integration.test.js)
- [release-gates/be-79jh-dolt-testcontainer-ambient-port-gate.md](release-gates/be-79jh-dolt-testcontainer-ambient-port-gate.md)
- [release-gates/be-r3ysh-testmain-dead-teardown-gate.md](release-gates/be-r3ysh-testmain-dead-teardown-gate.md)
- [release-gates/be-vc1m-purge-dropped-database-gate.md](release-gates/be-vc1m-purge-dropped-database-gate.md)
- [scripts/README.md](scripts/README.md)
- [scripts/bump-version.sh](scripts/bump-version.sh)
- [scripts/ci/fmt-check.sh](scripts/ci/fmt-check.sh)
- [scripts/ci/pr-lint.sh](scripts/ci/pr-lint.sh)
- [scripts/pr-preflight.sh](scripts/pr-preflight.sh)
- [scripts/pr_preflight_test.go](scripts/pr_preflight_test.go)
- [scripts/prlintmake/prlintmake_test.go](scripts/prlintmake/prlintmake_test.go)
- [scripts/test.sh](scripts/test.sh)
- [scripts/test_script_test.go](scripts/test_script_test.go)
- [scripts/upgrade-smoke-test.sh](scripts/upgrade-smoke-test.sh)
- [test/testmainconvention/testmain_convention_test.go](test/testmainconvention/testmain_convention_test.go)
- [tests/regression/BASELINE_VERSION](tests/regression/BASELINE_VERSION)
- [tests/regression/DISCOVERY.md](tests/regression/DISCOVERY.md)
- [tests/regression/discovery_test.go](tests/regression/discovery_test.go)
- [tests/regression/regression_test.go](tests/regression/regression_test.go)
- [tests/regression/scenarios_test.go](tests/regression/scenarios_test.go)

</details>



This page provides technical details on the build system, testing infrastructure, and regression framework for the `bd` CLI. The codebase utilizes a multi-layered testing strategy including fast in-process CLI tests, Docker-based Dolt integration tests, and differential regression testing against baseline binaries.

For backend storage verification contracts and role bundles, see [Backend Conformance Suite](#7.1.1).

---

## Building from Source

The `bd` CLI is written in Go and requires the Go toolchain version specified in `go.mod`. The build process is orchestrated via a `Makefile`, which handles CGO requirements, platform-specific adjustments, and build tags [Makefile:1-97]().

### Build Configuration

- **CGO_ENABLED=1**: Mandatory for the embedded Dolt database backend. Without CGO, builds will fail with "dolt backend requires CGO" [Makefile:64-73]().
- **gms_pure_go**: This build tag instructs `go-mysql-server` to use Go's standard library regex implementation instead of the ICU-backed `go-icu-regex`. This eliminates the ICU shared-library runtime dependency, making release binaries portable across Linux distros [Makefile:84-89]().
- **GIT_BUILD**: The build injects the current short Git commit hash into the binary via `-ldflags="-X main.Build=$(GIT_BUILD)"` for version tracking [Makefile:54,98,100,107,112,122]().

| Variable | Purpose | Citation |
| -------- | ------- | -------- |
| `CGO_ENABLED=1` | Enables CGO for embedded Dolt support | [Makefile:73]() |
| `gms_pure_go` | Build tag to use Go regex instead of ICU | [Makefile:89]() |
| `GOTOOLCHAIN` | Forced to `go.mod` version to ensure matching toolchain versions | [Makefile:79-82]() |

### Building the Binary

To build the executable locally, run:

```bash
make build
```

This command compiles the `bd` CLI and produces a `bd` binary (or `bd.exe` on Windows) in the repository root directory [Makefile:93-127](). On macOS, the built binary is automatically code signed [Makefile:123-126](). Developers can use `make doctor-build` to diagnose common CGO/ICU build traps [Makefile:135-159]().

**Sources:** [Makefile:1-159]()

---

## Testing Infrastructure

The Beads codebase implements a layered test suite that includes unit tests, fast CLI integration tests, Dolt integration tests using Docker, and regression tests.

### Dolt Integration and Docker

Integration tests validate interaction with the Dolt storage backend by running Dolt SQL server instances inside Docker containers.

#### Dolt Container Management

- `internal/testutil/testdoltserver.go` manages Dolt container lifecycle using `testcontainers-go` [internal/testutil/testdoltserver.go:17-21]().
- **Readiness Checks**: `checkDolt()` verifies Docker availability (`isDockerAvailable`) and image caching (`isDoltImageCached`) before running tests [internal/testutil/testdoltserver.go:100-124]().
- **Startup Probes**: `waitForDoltReady` polls the server with a bounded context to ensure the SQL engine is actually ready to serve queries, not just listening on the port [internal/testutil/testdoltserver.go:197-211]().

#### Shared Database and Branching

To eliminate the overhead of `CREATE DATABASE` per test, the suite uses **branch-per-test isolation**.
- `SetupSharedTestDB` initializes a shared database named `dolt_pkg_shared` [internal/storage/dolt/testmain_test.go:109-110]().
- `initSharedSchema` creates a store on the shared DB, sets config, and commits so that all subsequent branches inherit the full schema [internal/storage/dolt/testmain_test.go:143-175]().

#### Dolt Integration Test Flow

Diagram: Dolt Integration Lifecycle
```mermaid
graph TD
    subgraph "TestLifecycle[testutil]"
        A["checkDolt()"] --> B{"Is Ready?"}
        B -- "Yes" --> C["startDoltContainer()"]
        C --> D["dolt.Run(DoltDockerImage)"]
        D --> E["waitForDoltReady(port)"]
    end

    subgraph "StoreInit[internal/storage/dolt]"
        F["TestMain"] --> G["initSharedSchema(port)"]
        G --> H["MaterializeLocalTableSchemasForBranchTests"]
        H --> I["Branch-per-test isolation"]
    end

    style A fill:none,stroke:#333,stroke-width:2px
    style B fill:none,stroke:#333,stroke-width:2px
    style C fill:none,stroke:#333,stroke-width:2px
    style D fill:none,stroke:#333,stroke-width:2px
    style E fill:none,stroke:#333,stroke-width:2px
    style F fill:none,stroke:#333,stroke-width:2px
    style G fill:none,stroke:#333,stroke-width:2px
    style H fill:none,stroke:#333,stroke-width:2px
    style I fill:none,stroke:#333,stroke-width:2px
```
**Sources:** [internal/testutil/testdoltserver.go:1-211](), [internal/storage/dolt/testmain_test.go:1-175](), [beads_test.go:27-43]()

### Fast CLI Tests

The `cmd/bd/cli_fast_test.go` suite provides fast, in-process CLI tests by directly calling `rootCmd.Execute()` [cmd/bd/cli_fast_test.go:144-220]().
- **Performance**: These tests are significantly faster than `exec.Command()` because they avoid process spawn overhead [cmd/bd/cli_fast_test.go:20-21,144-146]().
- **State Management**: `inProcessMutex` serializes execution to prevent race conditions with Cobra's global state [cmd/bd/cli_fast_test.go:29,151-152]().
- **Database Template**: `initTemplateDB()` creates a single pre-initialized Dolt database using `exec.Command()` once, which is then copied for each test via `setupCLITestDB()` to avoid repeated `bd init` calls [cmd/bd/cli_fast_test.go:35-65,96-113](). This optimization saves approximately 2 seconds per test [cmd/bd/cli_fast_test.go:35-37]().
- **Cleanup**: `createTempDirWithCleanup()` handles temporary directories and retries cleanup to manage SQLite file locks [cmd/bd/cli_fast_test.go:115-142]().

Diagram: Fast CLI Test Execution
```mermaid
graph TD
    A["Test Function"] --> B["setupCLITestDB(t)"]
    B --> C{"templateDBDir exists?"}
    C -- "No" --> D["initTemplateDB()"]
    D --> E["exec.Command(testBD, 'init')"]
    C -- "Yes" --> F["copyDir(templateDBDir, tmpDir)"]
    F --> G["runBDInProcess(t, tmpDir, args...)"]
    G --> H["inProcessMutex.Lock()"]
    H --> I["rootCmd.SetArgs(args)"]
    I --> J["rootCmd.Execute()"]
    J --> K["Reset global state (store, dbPath, etc.)"]
    K --> L["inProcessMutex.Unlock()"]
    L --> M["Capture stdout/stderr"]
```
**Sources:** [cmd/bd/cli_fast_test.go:1-233]()

### `testutil` Helpers

The `internal/testutil` package provides common utilities for testing:
- `testutil.EnsureDoltContainerForTestMain()`: Ensures a Dolt container is running for tests that require it [beads_test.go:31]().
- `testutil.TerminateDoltContainer()`: Cleans up the Dolt container after tests [beads_test.go:34]().
- `testutil.RequireDoltBinary()`: Skips tests if the `dolt` binary is not found [beads_test.go:48]().
- `testutil.DoltContainerCrashed()`: Checks if the Dolt container has crashed [cmd/bd/export_test.go:25]().

**Sources:** [beads_test.go:1-61](), [cmd/bd/export_test.go:21-27]()

---

## Regression and Differential Testing

Ensuring backward compatibility and correctness over releases is managed with specialized regression test harnesses.

### Oracle A Differential Testing

The regression suite implements differential testing between a **baseline** binary (pinned version) and the **candidate** binary (current worktree build) [tests/regression/regression_test.go:3-7]().
- **Baseline Management**: `getBaseline()` automatically downloads and extracts the pinned baseline version specified in `BASELINE_VERSION` from GitHub Releases [tests/regression/regression_test.go:164-204]().
- **Snapshot and Diff**: Each test scenario runs against both binaries in isolated workspaces. State is captured, volatile fields like timestamps are normalized, and the results are diffed to ensure parity [tests/regression/regression_test.go:5-7]().

### Bug Discovery Tests

`tests/regression/discovery_test.go` contains tests discovered during manual regression testing [tests/regression/discovery_test.go:3-7]().
- **Unique Prefix Isolation**: `uniquePrefix(dir)` returns a deterministic FNV hash of the workspace directory to avoid cross-contamination on shared Dolt servers [tests/regression/discovery_test.go:23-29]().
- **Reproduction Cases**: Includes specific tests for known issues, such as GH#1954 where the dependency tree failed to show children [tests/regression/discovery_test.go:115-136]().

#### Regression Testing Mapping

Diagram: Regression Testing Architecture
```mermaid
graph LR
    subgraph "NaturalLanguageSpace[Requirements]"
        N1["Verify bug fixes persist"]
        N2["Isolate test environment"]
        N3["Differential parity"]
    end

    subgraph "CodeEntitySpace[Implementation]"
        C1["tests/regression/discovery_test.go"]
        C2["testMainInner(m)"]
        C3["tests/regression/regression_test.go"]
        C4["uniquePrefix(dir)"]
        C5["getBaseline()"]
    end

    N1 --> C1
    N2 --> C2
    N3 --> C3
    C1 --> C4
    C3 --> C5
```
**Sources:** [tests/regression/regression_test.go:1-204](), [tests/regression/discovery_test.go:1-136]()

---

## Release Process and Stability Gates

The release process is heavily automated but requires clearing multiple stability gates to ensure production readiness.

### Release Gates

1. **Upgrade Smoke Tests**: `make test-upgrade` (invoking `scripts/upgrade-smoke-test.sh`) validates that existing data survives binary upgrades [RELEASING.md:88]().
2. **Differential Regression**: `make test-regression` ensures no behavior regressions against the baseline [RELEASING.md:89]().
3. **CI Package Gates**: Automated workflows like `ci-package-mcp` and `ci-package-npm` validate artifacts before publishing [RELEASING.md:173-182]().

### Release Automation

The recommended workflow uses the `beads-release` formula/molecule [scripts/bump-version.sh:6-19]().
- **Version Bumping**: `scripts/bump-version.sh` updates version constants across CLI, MCP server, npm package, and git hooks [RELEASING.md:153-165]().
- **Distribution**: Binaries are built via `goreleaser`, while the MCP server is published to PyPI and the Node.js wrapper to npm [RELEASING.md:20-28]().
- **npm Post-install**: The npm package uses `scripts/postinstall.js` to detect platform/arch and download the appropriate binary from GitHub releases [npm-package/scripts/postinstall.js:14-54]().

For detailed backend conformance suites and role contracts, see [Backend Conformance Suite](#7.1.1).

**Sources:** [RELEASING.md:1-230](), [scripts/bump-version.sh:1-38](), [npm-package/scripts/postinstall.js:1-54]()

---

# Page: Backend Conformance Suite

# Backend Conformance Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/backend.go](backend/backend.go)
- [backend/completeness_test.go](backend/completeness_test.go)
- [backend/conformance/audit.go](backend/conformance/audit.go)
- [backend/conformance/audit_config_metadata_slots_repomtime.go](backend/conformance/audit_config_metadata_slots_repomtime.go)
- [backend/conformance/audit_issue-lifecycle.go](backend/conformance/audit_issue-lifecycle.go)
- [backend/conformance/audit_labels-comments-events.go](backend/conformance/audit_labels-comments-events.go)
- [backend/conformance/audit_search-counts-stats.go](backend/conformance/audit_search-counts-stats.go)
- [backend/conformance/claim.go](backend/conformance/claim.go)
- [backend/conformance/conformance.go](backend/conformance/conformance.go)
- [backend/conformance/deleter_contract.go](backend/conformance/deleter_contract.go)
- [backend/conformance/issue_operations_contract.go](backend/conformance/issue_operations_contract.go)
- [backend/conformance/issue_operations_staging.go](backend/conformance/issue_operations_staging.go)
- [backend/conformance/lifecycle_close_reopen_contract.go](backend/conformance/lifecycle_close_reopen_contract.go)
- [backend/conformance/lifecycle_create_contract.go](backend/conformance/lifecycle_create_contract.go)
- [backend/conformance/reader_contract.go](backend/conformance/reader_contract.go)
- [backend/conformance/reclaim_scope.go](backend/conformance/reclaim_scope.go)
- [backend/conformance/role_bundle.go](backend/conformance/role_bundle.go)
- [backend/conformance/role_bundle_cases.go](backend/conformance/role_bundle_cases.go)
- [backend/conformance/role_bundle_test.go](backend/conformance/role_bundle_test.go)
- [backend/conformance/search_paging.go](backend/conformance/search_paging.go)
- [backend/conformance/transaction_parity.go](backend/conformance/transaction_parity.go)
- [engdocs/ADDING_AN_ISSUEOPS_ROLE.md](engdocs/ADDING_AN_ISSUEOPS_ROLE.md)
- [internal/storage/dolt/deleter_contract_test.go](internal/storage/dolt/deleter_contract_test.go)
- [internal/storage/dolt/issue_operations_contract_test.go](internal/storage/dolt/issue_operations_contract_test.go)
- [internal/storage/dolt/lifecycle_close_reopen_contract_test.go](internal/storage/dolt/lifecycle_close_reopen_contract_test.go)
- [internal/storage/dolt/lifecycle_create_contract_test.go](internal/storage/dolt/lifecycle_create_contract_test.go)
- [internal/storage/dolt/lifecycle_role_hooks_test.go](internal/storage/dolt/lifecycle_role_hooks_test.go)
- [internal/storage/dolt/reader_contract_test.go](internal/storage/dolt/reader_contract_test.go)
- [internal/storage/embeddeddolt/deleter_contract_test.go](internal/storage/embeddeddolt/deleter_contract_test.go)
- [internal/storage/embeddeddolt/issue_operations_contract_test.go](internal/storage/embeddeddolt/issue_operations_contract_test.go)
- [internal/storage/embeddeddolt/lifecycle_close_reopen_contract_test.go](internal/storage/embeddeddolt/lifecycle_close_reopen_contract_test.go)
- [internal/storage/embeddeddolt/reader_contract_test.go](internal/storage/embeddeddolt/reader_contract_test.go)
- [internal/storage/issueops/create_batch.go](internal/storage/issueops/create_batch.go)
- [internal/storage/issueops/delete_role.go](internal/storage/issueops/delete_role.go)
- [internal/storage/uow/batch_creator.go](internal/storage/uow/batch_creator.go)
- [internal/storage/uow/deleter.go](internal/storage/uow/deleter.go)
- [internal/storage/uow/deleter_contract_test.go](internal/storage/uow/deleter_contract_test.go)
- [internal/storage/uow/issue_operations_contract_test.go](internal/storage/uow/issue_operations_contract_test.go)
- [internal/storage/uow/lifecycle_close_reopen_contract_test.go](internal/storage/uow/lifecycle_close_reopen_contract_test.go)
- [internal/storage/uow/reader_contract_test.go](internal/storage/uow/reader_contract_test.go)
- [internal/workapi/delete.go](internal/workapi/delete.go)
- [internal/workapi/delete_test.go](internal/workapi/delete_test.go)
- [issueops/deleter.go](issueops/deleter.go)

</details>



## Purpose and Scope

The `backend/conformance/` package and its associated role-bundle suites define the rigorous conformance contract that all storage backends (`dolt`, `embeddeddolt`, and `uow`) must satisfy [backend/conformance/conformance.go:1-78](). This wiki page details the architecture of the conformance suite, its two testing tiers (Raw Surface and Role Contracts), auditing mechanisms for semantic parity, and the step-by-step developer guide for adding a new `issueops` role.

---

## 1. The Two Conformance Tiers

The conformance framework is split into two distinct verification tiers to ensure both raw storage driver correctness and high-level issue operations semantics.

```mermaid
graph TD
    subgraph "Conformance Suite [backend/conformance/conformance.go]"
        A[RunAll] --> B["Raw-Surface Storage CRUD & Queries"]
        A --> C["RunUnsupportedContract"]
        D[Role Contracts] --> E["RoleContractBundle Dispatch Table"]
        E --> F["Deleter, Lifecycle, BatchApplier, etc."]
    end
    subgraph "Backends Under Test"
        G[DoltStore] --> A
        H[EmbeddedDoltStore] --> A
        I[UnitOfWorkProvider] --> E
    end

    style A fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
```
*Diagram 1: Conformance suite architecture linking raw surface and role tiers to storage backends.*

Sources: [backend/conformance/conformance.go:1-78](), [backend/conformance/role_bundle_cases.go:1-57]()

### Tier 1: The Portable Raw-Surface Suite (`RunAll`)
`RunAll` drives a storage implementation's core methods directly through `storage.DoltStorage` interfaces: issue CRUD, search and counts, dependency graph handling, labels, comments, config metadata, and transaction handling [backend/conformance/conformance.go:6-12](). 

It also evaluates backend capability support using `RunUnsupportedContract`, which inspects a backend's unsupported method allowlist and asserts that calling those methods returns a typed `storage.ErrUnsupported` with matching operation names [backend/conformance/conformance.go:101-162]().

### Tier 2: The Role-Contract Tier (`RoleContractBundle`)
Rather than calling store methods directly, the role tier drives semantic contracts through capability-specific interfaces defined in `issueops/` (e.g., `Deleter`, `Lifecycle`, `BatchCreator`, `BatchApplier`) [backend/conformance/role_bundle_cases.go:15-57](). 

These contracts are registered in a central dispatch table (`roleContractCases`), ensuring complete test coverage across every role method [backend/conformance/role_bundle_cases.go:5-14]().

---

## 2. Storage Backend Implementation and Wiring

To be certified, a storage backend must wire its fixtures into the conformance suite. Three core backends implement these hooks:

1. **`dolt`**: The standard process-backed Dolt SQL server store.
2. **`embeddeddolt`**: The CGO-enabled embedded Dolt database engine [internal/storage/embeddeddolt/deleter_contract_test.go:1-17]().
3. **`uow`**: The higher-level Unit-of-Work domain provider [internal/storage/uow/issue_operations_contract_test.go:117-166]().

```mermaid
sequenceDiagram
    participant T as "testing.T"
    participant C as "conformance.RunDeleter..."
    participant F as "DeleterFixture"
    participant S as "publicops.Deleter"

    T->>C: "RunDeleterRefusesAMalformedRequest(t, ctx, fixture)"
    C->>F: "Deleter.Delete(ctx, invalidRequest)"
    F->>S: "Execute Delete Operation"
    S-->>F: "ErrValidation / Result{Deleted: 0}"
    F-->>C: "Assert Error & Zero Count"
    C-->>T: "Pass / Fail"
```
*Diagram 2: Execution flow of a role contract test case through the DeleterFixture.*

Sources: [backend/conformance/deleter_contract.go:49-120](), [internal/storage/embeddeddolt/deleter_contract_test.go:99-116]()

Each role provides a dedicated fixture struct (e.g., `DeleterFixture`, `LifecycleCloseReopenFixture`) containing closure hooks for seeding data, querying scalars, and observing history [backend/conformance/deleter_contract.go:49-90]().

Sources: [backend/conformance/deleter_contract.go:49-90](), [internal/storage/embeddeddolt/deleter_contract_test.go:99-116](), [internal/storage/uow/issue_operations_contract_test.go:117-166]()

---

## 3. Audit Suites and Semantic Parity

In addition to standard CRUD contracts, `backend/conformance/` contains specialized audit suites (such as `audit_search-counts-stats.go` and `audit_issue-lifecycle.go`) that enforce complex database behavior against an embedded-Dolt oracle [backend/conformance/audit_search-counts-stats.go:12-24]().

| Audit Suite File | Focus Area | Key Invariants Enforced |
| :--- | :--- | :--- |
| `audit_search-counts-stats.go` | Counts, Search, Statistics | Dependency aggregation (`SearchCountsSQL`), priority distribution, NULLS-LAST ordering rules [backend/conformance/audit_search-counts-stats.go:12-49]() |
| `audit_issue-lifecycle.go` | Cascades & Orphans | Deletion cascades, orphan guards, wisp/durable cross-plane integrity [backend/conformance/deleter_contract.go:27-32]() |
| `audit_config_metadata_slots_repomtime.go` | Config & Metadata | Slot validation, repository mtime tracking, infra type vocabulary replacement |

Sources: [backend/conformance/audit_search-counts-stats.go:12-49](), [backend/conformance/deleter_contract.go:27-32]()

---

## 4. Adding a New IssueOps Role

When extending Beads with new capabilities, contributors must adhere to strict architectural rules. The governing principle is: **A new capability gets a new role interface and a new accessor. Never append a method to an existing role [engdocs/ADDING_AN_ISSUEOPS_ROLE.md:3-5]()**.

### Design Questions
Before writing code, verify:
1. **Is it a different question?** (Not just a filter, but a fundamentally different shape of answer) [engdocs/ADDING_AN_ISSUEOPS_ROLE.md:16-23]().
2. **Is it reached through a substrate?** (Provided via an accessor on a store or unit-of-work provider) [engdocs/ADDING_AN_ISSUEOPS_ROLE.md:24-28]().
3. **Does a sibling already answer this? and do both survive the answer?** (Ensure it is not a redundant shim over existing capabilities, and that both the new and existing roles remain independently useful) [engdocs/ADDING_AN_ISSUEOPS_ROLE.md:34-58]().

### The 13-Step Implementation Checklist
1. **The leaf contract.** Create `issueops/<role>.go` with request/result structs and the interface, including a doc comment as a specification [engdocs/ADDING_AN_ISSUEOPS_ROLE.md:92-101]().
2. **The shared request→filter builder.** If the role takes a filter-shaped request, create a builder beside its siblings in `internal/workapi/` (e.g., `count.go`) [engdocs/ADDING_AN_ISSUEOPS_ROLE.md:102-107]().
3. **The store-backed body.** Implement the core logic in `internal/workapi/store<role>/`. If the body needs a transaction, it moves to `internal/storage/issueops/` (e.g., `cycle_report.go`) [engdocs/ADDING_AN_ISSUEOPS_ROLE.md:108-121]().
4. **Domain/UoW integration.** Wire the new capability into the `internal/storage/domain/` use cases and `internal/storage/uow/` provider.
5. **Accessor wiring.** Add the capability accessor method to `storage.DoltStorage` and the `UnitOfWork` interface.
6. **Conformance test fixture.** Define the test fixture struct in `backend/conformance/<role>_contract.go` (e.g., `DeleterFixture` [backend/conformance/deleter_contract.go:49-90]()).
7. **Semantic test cases.** Write exhaustive test functions (`Run<Role>...`) within the contract file, covering all error branches, success paths, and edge cases [backend/conformance/deleter_contract.go:92-120]().
8. **Dolt wiring.** Create a test file (e.g., `internal/storage/dolt/<role>_contract_test.go`) that calls the conformance tests, providing a `newDolt<Role>Fixture` function [internal/storage/dolt/deleter_contract_test.go:10-93]().
9. **Embedded Dolt wiring.** Create a test file (e.g., `internal/storage/embeddeddolt/<role>_contract_test.go`) that calls the conformance tests, providing a `newEmbedded<Role>Fixture` function [internal/storage/embeddeddolt/deleter_contract_test.go:12-97]().
10. **Unit-of-work wiring.** Create a test file (e.g., `internal/storage/uow/<role>_contract_test.go`) that calls the conformance tests, providing a `newUOW<Role>Fixture` function [internal/storage/uow/issue_operations_contract_test.go:15-113]().
11. **Coverage gate verification.** Ensure `role_coverage_gate_test.go` recognizes the new role methods and that all methods are covered by tests.
12. **CLI Command Binding.** Expose the role's functionality via a Cobra command in `cmd/bd/`.
13. **HTTP API / RPC Integration.** Expose endpoints via `internal/httpapi/` if the role needs to be accessible over HTTP or RPC.

Sources: [engdocs/ADDING_AN_ISSUEOPS_ROLE.md:1-121]()

---

# Page: CI/CD and Release Process

# CI/CD and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.beads/formulas/beads-release.formula.toml](.beads/formulas/beads-release.formula.toml)
- [.github/scripts/server-storage-test-shard.sh](.github/scripts/server-storage-test-shard.sh)
- [.github/scripts/server-storage-test-shards.txt](.github/scripts/server-storage-test-shards.txt)
- [.github/workflows/ci-measurements.yml](.github/workflows/ci-measurements.yml)
- [.github/workflows/conformance.yml](.github/workflows/conformance.yml)
- [.github/workflows/cross-version-smoke.yml](.github/workflows/cross-version-smoke.yml)
- [.github/workflows/docs-mintlify.yml](.github/workflows/docs-mintlify.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/migration-test.yml](.github/workflows/migration-test.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/nix-build.yml](.github/workflows/nix-build.yml)
- [.github/workflows/pr-risk.yml](.github/workflows/pr-risk.yml)
- [.github/workflows/pr.yml](.github/workflows/pr.yml)
- [.github/workflows/regression.yml](.github/workflows/regression.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test-pypi.yml](.github/workflows/test-pypi.yml)
- [.github/workflows/update-flake-lock.yml](.github/workflows/update-flake-lock.yml)
- [.github/workflows/update-vendor-hash.yml](.github/workflows/update-vendor-hash.yml)
- [.goreleaser.yml](.goreleaser.yml)
- [cmd/bd/telemetry_scrub_test.go](cmd/bd/telemetry_scrub_test.go)
- [cmd/bd/winres/manifest.xml](cmd/bd/winres/manifest.xml)
- [cmd/bd/winres/winres.json](cmd/bd/winres/winres.json)
- [engdocs/CI_REQUIRED_CHECK_TOPOLOGY.md](engdocs/CI_REQUIRED_CHECK_TOPOLOGY.md)
- [engdocs/DOC_INVENTORY.md](engdocs/DOC_INVENTORY.md)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [overlay.nix](overlay.nix)
- [packages.nix](packages.nix)
- [release-gates/be-23f3-gate.md](release-gates/be-23f3-gate.md)
- [release-gates/be-42tlj-gate.md](release-gates/be-42tlj-gate.md)
- [release-gates/be-pp7e-gate.md](release-gates/be-pp7e-gate.md)
- [scripts/ci_capability_selector_test.go](scripts/ci_capability_selector_test.go)
- [scripts/ci_workflow_apt_get_timeout_test.go](scripts/ci_workflow_apt_get_timeout_test.go)
- [scripts/ci_workflow_test.go](scripts/ci_workflow_test.go)
- [scripts/conformance.sh](scripts/conformance.sh)
- [scripts/conformance_script_test.go](scripts/conformance_script_test.go)
- [scripts/pull_dolt_image_test.go](scripts/pull_dolt_image_test.go)
- [scripts/release.sh](scripts/release.sh)
- [scripts/release_script_test.go](scripts/release_script_test.go)

</details>



This page describes the automated pipelines, release orchestration, and version management systems used to build, test, and distribute the Beads (`bd`) CLI and its associated integration packages (`beads-mcp`, `@beads/bd`, Nix, and Winget packaging).

## Continuous Integration (CI)

The Beads project uses GitHub Actions workflows to enforce code quality, version consistency, and cross-platform compatibility for every push and pull request.

### CI Tiers and Policies

The project implements a tiered CI system to balance speed with thoroughness:

1.  **Version Consistency**: The `verify-version-consistency` job in [.github/workflows/release.yml:29-47]() ensures that the Git tag matches the hardcoded `Version` constant in `cmd/bd/version.go` before any release artifacts are built, and validates documentation snapshots via `scripts/check-versions.sh` [.github/workflows/release.yml:48-50]().
2.  **Package Gates**: Release-critical packages are validated through dedicated gates:
    *   `release-package-mcp` builds and validates the Python MCP package using `uv` [.github/workflows/release.yml:51-75]().
    *   `release-package-npm` validates the npm wrapper package [.github/workflows/release.yml:84-104]().
3.  **Migration Hygiene**: Every PR and push to `main` triggers `scripts/check-migration-hygiene.sh` to detect duplicate version numbers, nondeterministic SQL, and illegal edits to frozen migration files [.github/workflows/main.yml:39-50]().
4.  **Pure-Go Enforcement**: To prevent ICU-linkage regressions, the `check-cmd-bd-puregeo-tests` job compiles the `cmd/bd` test binary with `CGO_ENABLED=0` and runs a subset of tests that exercise pure-Go code paths [.github/workflows/main.yml:151-180]().
5.  **Flake Maintenance**: A weekly scheduled workflow updates the `flake.lock` file and creates a pull request to keep build inputs current [.github/workflows/update-flake-lock.yml:1-66]().

Sources:
- [.github/workflows/release.yml:29-104]()
- [.github/workflows/main.yml:39-180]()
- [.github/workflows/update-flake-lock.yml:1-66]()

### Regression and Nightly Testing

The project maintains stability through a "Release Stability Gate" and nightly full-test runs:

*   **Nightly Full Tests**: Executes the full test suite with race detection and coverage reporting [.github/workflows/nightly.yml:1-94]().
*   **Upgrade Smoke Tests**: Ensures the new version can successfully load data from previous releases via `scripts/upgrade-smoke-test.sh` [.github/workflows/cross-version-smoke.yml:1-88](). This workflow dynamically resolves previous release versions from GitHub releases to create a matrix of tests [.github/workflows/cross-version-smoke.yml:69-88]().
*   **Differential Regression**: The `regression.yml` workflow runs differential regression tests between a baseline version and the current candidate [.github/workflows/regression.yml:17-74](). It pulls the `dolthub/dolt-sql-server` image to avoid cleanup races in embedded mode [.github/workflows/regression.yml:106-112]().
*   **CGO and ICU Validation**: Release binaries are checked for unexpected ICU runtime dependencies via `scripts/verify-cgo.sh` to ensure portability across Linux distributions [.github/workflows/release.yml:175-181](), [.goreleaser.yml:36,58,103]().

Sources:
- [.github/workflows/nightly.yml:1-94]()
- [.github/workflows/cross-version-smoke.yml:1-88]()
- [.github/workflows/cross-version-smoke.yml:69-88]()
- [.github/workflows/regression.yml:17-112]()
- [.github/workflows/release.yml:175-181]()
- [.goreleaser.yml:36,58,103]()

---

## Release Orchestration

Beads uses **GoReleaser** to automate compilation, signing, and distribution of binaries across various platforms.

### GoReleaser Configuration (`.goreleaser.yml`)

The configuration is designed for cross-compilation with CGO support where necessary to embed Dolt dependencies and includes artifact signing and metadata embedding.

#### Build Targets and CGO Usage

| ID | OS | Arch | CGO Enabled | Notes |
|:---|:---|:-----|:------------|:------|
| `bd-linux-amd64` | Linux | amd64 | Yes | Uses system `gcc` [.goreleaser.yml:15-21](). |
| `bd-linux-arm64` | Linux | arm64 | Yes | Uses `aarch64-linux-gnu-gcc` [.goreleaser.yml:38-43](). |
| `bd-android-arm64` | Android | arm64 | No | Pure Go build for Termux [.goreleaser.yml:60-64](). |
| `bd-windows-amd64` | Windows | amd64 | Yes | Uses `x86_64-w64-mingw32-gcc` + Authenticode signing via `scripts/sign-windows.sh` [.goreleaser.yml:81-87](), [.goreleaser.yml:104-106](). Windows PE resources are embedded using `go-winres` via `scripts/gen-winres.sh` hook [.goreleaser.yml:11-12](), which uses `cmd/bd/winres/manifest.xml` and `cmd/bd/winres/winres.json` for metadata. |
| `bd-windows-arm64` | Windows | arm64 | No | Pure Go build, also signed via `scripts/sign-windows.sh` [.goreleaser.yml:108-112](), [.goreleaser.yml:128-130](). |
| `bd-freebsd-amd64` | FreeBSD | amd64 | No | Pure Go build [.goreleaser.yml:132-140](). |

Sources:
- [.goreleaser.yml:1-149]()
- [.goreleaser.yml:11-12]()
- [.goreleaser.yml:104-106]()
- [.goreleaser.yml:128-130]()
- [cmd/bd/winres/manifest.xml:1-34]()
- [cmd/bd/winres/winres.json:1-32]()

---

### Release Workflow (`.github/workflows/release.yml`)

The release workflow is triggered on git tags matching `v*` and coordinates validation, build, and publishing steps [.github/workflows/release.yml:1-10]():

1.  **Verify Version Consistency**: Validates the git tag matches the `Version` value in `cmd/bd/version.go` via [.github/workflows/release.yml:29-47]().
2.  **Package Gates**:
    - Runs `release-package-mcp` to build and validate the MCP Python package [.github/workflows/release.yml:51-75]().
    - Runs `release-package-npm` to validate the npm package [.github/workflows/release.yml:84-104]().
3.  **GoReleaser Build and Publish**: Executes GoReleaser to build binaries across targets, including cross-compilation toolchain setup and signing tools installation [.github/workflows/release.yml:107-174]().
4.  **macOS Build**: A dedicated job on `macos-latest` builds with `CGO_ENABLED=1` for native Dolt support [.github/workflows/release.yml:188-206]().
5.  **Homebrew Update**: Generates an updated Homebrew formula and pushes it to the `gastownhall/homebrew-beads` tap [.github/workflows/release.yml:207-239]().
6.  **PyPI Publish**: The `beads-mcp` Python package (`integrations/beads-mcp/pyproject.toml`) is published using `twine` [.github/workflows/release.yml:240-269]().
7.  **npm Publish**: The npm package `@beads/bd` (`npm-package/package.json`) is published [.github/workflows/release.yml:270-298]().
8.  **Winget Publish**: The Windows Winget manifest is updated via pull request to `microsoft/winget-pkgs` [.github/workflows/release.yml:299-330]().

Sources:
- [.github/workflows/release.yml:1-330]()
- [cmd/bd/version.go:19]()
- [integrations/beads-mcp/pyproject.toml:1-12]()
- [npm-package/package.json:1-10]()

---

### Version Bumping and Release Formula

The project uses the `beads-release` formula (`.beads/formulas/beads-release.formula.toml`) to orchestrate release workflows, superseding legacy scripts.

The workflow spans four phases:
- **Phase 1 (Prep & Push)**: Preflight checks (clean git, worktree verification), documentation updates (`CHANGELOG.md`, `cmd/bd/version.go`), version bumps across all components (`integrations/beads-mcp/pyproject.toml`, `integrations/beads-mcp/src/beads_mcp/__init__.py`, `npm-package/package.json`, `default.nix`), and Git operations [.beads/formulas/beads-release.formula.toml:59-236]().
- **Phase 2 (Gate)**: The `await-ci` step blocks until the GitHub Actions `release.yml` workflow completes [.beads/formulas/beads-release.formula.toml:25-27]().
- **Phase 3 (Verification)**: Parallel verification of GitHub release, npm package, PyPI package, and Homebrew core formula [.beads/formulas/beads-release.formula.toml:28-29]().
- **Phase 4 (Installation)**: Local installation update and cleanup of stale Dolt orphans [.beads/formulas/beads-release.formula.toml:31-34]().

#### Version Data Flow and Code Entity Mapping Diagram

This diagram bridges natural language release targets to specific configuration files and code entities in the repository.

```mermaid
graph TD
    BUMP_SCRIPT["beads-release formula or release script"] --> V_GO["cmd/bd/version.go: Version"]
    BUMP_SCRIPT --> V_PY_PROJ["integrations/beads-mcp/pyproject.toml: version"]
    BUMP_SCRIPT --> V_PY_INIT["integrations/beads-mcp/src/beads_mcp/__init__.py: __version__"]
    BUMP_SCRIPT --> V_JS["npm-package/package.json: version"]
    BUMP_SCRIPT --> V_NIX["flake.nix: version"]
    BUMP_SCRIPT --> V_CHANGELOG["CHANGELOG.md"]

    V_GO --> BIN["main.Version / ldflags"]
    V_PY_PROJ --> PYPI["PyPI: beads-mcp"]
    V_JS --> NPM["npm: @beads/bd"]
    V_NIX --> NIX_PKG["Nix buildModule"]
    V_CHANGELOG --> RELEASE_NOTES["GitHub Release Notes"]

    style BUMP_SCRIPT stroke-width:2px
    style V_GO stroke-width:2px
    style V_PY_PROJ stroke-width:2px
    style V_JS stroke-width:2px
```
Sources:
- [.beads/formulas/beads-release.formula.toml:1-236]()
- [cmd/bd/version.go:1-25]()
- [integrations/beads-mcp/pyproject.toml:1-5]()
- [integrations/beads-mcp/src/beads_mcp/__init__.py:1-7]()
- [npm-package/package.json:1-5]()
- [flake.nix:1-71]()

---

### CI/CD System Map and Code Entity Mapping

The following diagram maps GitHub Actions workflow files and Makefile targets to their corresponding validation scripts and output distribution endpoints.

```mermaid
graph TD
    subgraph "Workflows [.github/workflows/]"
        W_REL["release.yml"]
        W_MAIN["main.yml"]
        W_PR["pr.yml"]
        W_NIGHTLY["nightly.yml"]
        W_CROSS_VERSION["cross-version-smoke.yml"]
        W_NIX_UPDATE["update-flake-lock.yml"]
    end

    subgraph "Build & Packaging Configs/Scripts"
        GR[".goreleaser.yml"]
        VCONS["scripts/check-versions.sh"]
        MCP_MAKE["make ci-package-mcp"]
        NPM_MAKE["make ci-package-npm"]
        MIG_CHECK["scripts/check-migration-hygiene.sh"]
        CGO_VERIFY["scripts/verify-cgo.sh"]
        WINRES_GEN["scripts/gen-winres.sh"]
        WIN_SIGN["scripts/sign-windows.sh"]
        NIX_FLAKE["flake.nix"]
    end

    subgraph "Distribution Channels"
        GH_REL["GitHub Releases"]
        HOMEBREW["Homebrew Tap"]
        PYPI["PyPI Registry"]
        NPM["npm Registry"]
        WINGET["Winget pkgs"]
        NIX_PKGS["Nix Packages"]
    end

    W_REL -- "tag push v*" --> GR
    W_REL --> VCONS
    W_REL --> MCP_MAKE
    W_REL --> NPM_MAKE
    W_REL --> CGO_VERIFY
    W_REL --> WINRES_GEN
    W_REL --> WIN_SIGN

    W_MAIN --> MIG_CHECK
    W_PR --> MIG_CHECK
    W_PR --> W_CROSS_VERSION

    W_NIX_UPDATE -- "scheduled / manual" --> NIX_FLAKE

    GR --> GH_REL
    W_REL --> HOMEBREW
    W_REL --> PYPI
    W_REL --> NPM
    W_REL --> WINGET
    NIX_FLAKE --> NIX_PKGS

    style W_REL stroke-width:2px
    style GR stroke-width:2px
    style MCP_MAKE stroke-width:2px
    style NPM_MAKE stroke-width:2px
```
Sources:
- [.github/workflows/release.yml:1-330]()
- [.github/workflows/main.yml:1-180]()
- [.github/workflows/pr.yml:1-172]()
- [.github/workflows/nightly.yml:1-94]()
- [.github/workflows/cross-version-smoke.yml:1-88]()
- [.github/workflows/update-flake-lock.yml:1-66]()
- [.goreleaser.yml:1-149]()
- [flake.nix:1-71]()

---

### Step-by-Step Release Checklist

1.  **Prepare**: Update `CHANGELOG.md` with release notes and commit to `main`.
2.  **Orchestrate Release**: Run the release molecule:
    ```bash
    bd mol wisp create beads-release --var version=X.Y.Z
    ```
    This triggers Phase 1: preflight, version bumping, and pushing the tag [.beads/formulas/beads-release.formula.toml:11-17]().
3.  **Monitor CI**: The molecule blocks at the `await-ci` gate [.beads/formulas/beads-release.formula.toml:25-27](). Monitor the GitHub Actions `release.yml` workflow [.github/workflows/release.yml:1-330]().
4.  **Verify**: Once CI finishes, the molecule resumes for Phase 3 verification (GitHub, npm, PyPI, Homebrew) [.beads/formulas/beads-release.formula.toml:28-30]().
5.  **Finalize**: The molecule completes Phase 4: local installation update and cleaning up orphan processes [.beads/formulas/beads-release.formula.toml:31-34]().

Sources:
- [.beads/formulas/beads-release.formula.toml:1-236]()
- [.github/workflows/release.yml:1-330]()

---

# Page: Observability and Telemetry

# Observability and Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/bd/audit.go](cmd/bd/audit.go)
- [cmd/bd/bootstrap.go](cmd/bd/bootstrap.go)
- [cmd/bd/bootstrap_guard_test.go](cmd/bd/bootstrap_guard_test.go)
- [cmd/bd/bootstrap_noninteractive_test.go](cmd/bd/bootstrap_noninteractive_test.go)
- [cmd/bd/bootstrap_test.go](cmd/bd/bootstrap_test.go)
- [cmd/bd/migrate_force_test.go](cmd/bd/migrate_force_test.go)
- [internal/audit/audit.go](internal/audit/audit.go)
- [internal/audit/audit_test.go](internal/audit/audit_test.go)
- [internal/audit/concurrency_test.go](internal/audit/concurrency_test.go)
- [internal/metrics/flusher.go](internal/metrics/flusher.go)
- [internal/metrics/machineid.go](internal/metrics/machineid.go)
- [internal/metrics/machineid_test.go](internal/metrics/machineid_test.go)
- [internal/metrics/metrics.go](internal/metrics/metrics.go)
- [internal/metrics/metrics_test.go](internal/metrics/metrics_test.go)
- [internal/metrics/prune.go](internal/metrics/prune.go)
- [internal/metrics/prune_test.go](internal/metrics/prune_test.go)
- [internal/metrics/spawn.go](internal/metrics/spawn.go)
- [internal/metrics/spawn_reap_test.go](internal/metrics/spawn_reap_test.go)
- [internal/metrics/spawn_throttle_test.go](internal/metrics/spawn_throttle_test.go)

</details>



This page details the integration of OpenTelemetry (OTel) and auditing within Beads (`bd`), explaining how metrics export is enabled, the range of available metrics and storage instrumentation (`InstrumentedStorage`), the OTLP exporter, append-only audit logging (`internal/audit`), and the recommended local observability stack.

---

## Overview

Beads uses OpenTelemetry as its core observability layer alongside an append-only JSONL audit sidecar. The telemetry system is designed to be best-effort, ensuring that monitoring or export failures do not impede normal database or CLI functionality.

Key subsystems:
- **Command Lifecycle Tracking:** Each `bd` command execution creates a root telemetry event via `metrics.NewCommandEvent` [cmd/bd/bootstrap.go:134-139]().
- **Storage Instrumentation (`InstrumentedStorage`):** Wraps underlying storage layers to emit counters, duration histograms, and tracing spans for database operations [internal/telemetry/storage.go:19-37]().
- **Audit Logging (`internal/audit`):** Records interaction and field-change events in `.beads/interactions.jsonl` [internal/audit/audit.go:21-54]().
- **Hard Opt-in/Opt-out:** Users can manage metrics and audit settings via configuration flags and environment variables.

Sources: [cmd/bd/bootstrap.go:134-139](), [internal/telemetry/storage.go:19-37](), [internal/audit/audit.go:21-54]()

---

## Configuration and Enablement

Telemetry and auditing are configured via environment variables and configuration files, with strict precedence rules to respect user preferences.

### Configuration Variables
- **`BD_DISABLE_METRICS`**: Environment variable to completely disable OTel telemetry collection [internal/metrics/metrics.go:14]().
- **`BEADS_METRICS_ENDPOINT`**: Specifies the OTLP metrics HTTP or gRPC endpoint [internal/metrics/flusher.go:14](). Defaults to `https://gastownhall-eventsapi.com/mp/collect` [internal/metrics/metrics.go:22]().
- **`BD_AUDIT_ENABLED`** / **`audit.enabled`**: Controls the optional JSONL interaction sidecar (`.beads/interactions.jsonl`) [internal/audit/audit.go:67-72]().
- **`BEADS_ACTOR`**: Defines the actor attribute in telemetry and audit logs, identifying the active user or agent.

### Precedence Rules
Metrics and audit settings honor user-global configuration over project-local overrides to prevent a repository from forcing telemetry on a user who has opted out.

Sources: [internal/metrics/metrics.go:14](), [internal/metrics/flusher.go:14](), [internal/metrics/metrics.go:22](), [internal/audit/audit.go:67-72]()

---

## Storage-Level Telemetry (`InstrumentedStorage`)

To monitor database performance without coupling storage drivers to OTel directly, Beads provides `InstrumentedStorage` [internal/telemetry/storage.go:29-37](). 

### Key Components
- **`WrapStorage(s storage.DoltStorage)`**: Decorates a Dolt storage instance with telemetry wrappers only when telemetry is enabled [internal/telemetry/storage.go:41-68]().
- **Exported Metrics**:
  - `bd.storage.operations`: Counter tracking total storage operations executed [internal/telemetry/storage.go:46-48]().
  - `bd.storage.operation.duration`: Histogram tracking storage operation latency in milliseconds [internal/telemetry/storage.go:49-52]().
  - `bd.storage.errors`: Counter tracking total storage operation errors [internal/telemetry/storage.go:53-55]().
  - `bd.issue.count`: Gauge tracking current number of issues by status [internal/telemetry/storage.go:56-58]().
- **Tracing Spans**: Every storage call (e.g., `CreateIssue`, `GetIssue`, `UpdateIssueChecked`) starts a child span under `storage.<OperationName>` with attributes like `bd.actor` and `bd.issue.id` [internal/telemetry/storage.go:75-83]().

Sources: [internal/telemetry/storage.go:19-166]()

---

## Audit Logging Sidecar (`internal/audit`)

In addition to first-class event tables in the database, Beads maintains an append-only JSONL sidecar for agent and CLI interactions under `.beads/interactions.jsonl` [internal/audit/audit.go:21-23]().

### Key Functions
- **`audit.Enabled()`**: Checks `BD_AUDIT_ENABLED` env var or `audit.enabled` config [internal/audit/audit.go:67-72]().
- **`audit.Append(e *Entry)`**: Atomically appends an `Entry` struct (supporting command, LLM prompt/response, tool execution, and labeling metadata) as a single JSON line [internal/audit/audit.go:108-155](). The `Entry` struct [internal/audit/audit.go:29-54]() is intentionally flexible, using `Kind` and typed fields for common cases, and `Extra` for everything else. Each entry is assigned a unique ID generated using `newID()` [internal/audit/audit.go:190-197]() from `crypto/rand`, ensuring no collision even with concurrent writers [internal/audit/concurrency_test.go:13-27]().
- **`audit.LogFieldChange(...)`**: Best-effort helper logging field mutations (status, assignee, priority changes) with optional reasons [internal/audit/audit.go:170-188]().

Sources: [internal/audit/audit.go:1-197](), [internal/audit/concurrency_test.go:13-27]()

---

## Telemetry Event Flushing

Telemetry events are collected in a local queue and flushed asynchronously by a detached child process. This design ensures that event collection does not block the main `bd` command execution.

### Event Queue Management
- **`eventkit.FileEmitter`**: Events are written to files in a local directory (`~/.beads/eventsData`) [internal/metrics/metrics.go:69-72]().
- **`MaybeSpawnFlusher()`**: Called after each command execution to check if a flusher process should be spawned [internal/metrics/metrics.go:124]().
- **`flusherDue()`**: Determines if a flusher needs to be spawned based on the age of the `.last-flush` marker file and the presence of queued events or prune-eligible orphaned temporary files [internal/metrics/spawn.go:76-84](). The marker file (`.last-flush`) [internal/metrics/spawn.go:63]() is updated by `touchFlushMarker()` [internal/metrics/spawn.go:142]() to throttle spawns to `flushInterval` (5 minutes) [internal/metrics/spawn.go:55]().
- **`RunSendMetrics()`**: The entry point for the detached flusher child process [internal/metrics/flusher.go:23](). It prunes old events and then attempts to upload them.

### Pruning and Throttling
- **`PruneQueue()`**: Before uploading, the flusher prunes the event queue [internal/metrics/flusher.go:46](). It removes events older than `pruneTTL` (7 days) [internal/metrics/prune.go:19]() and caps the queue size at `maxQueueFiles` (10,000 files) and `maxQueueBytes` (64 MiB) [internal/metrics/prune.go:27-28](), dropping the oldest events first [internal/metrics/prune.go:50-51]().
- **`EnvIsFlusher`**: An environment variable (`BD_IS_FLUSHER`) [internal/metrics/spawn.go:18]() is set on the child process to prevent it from spawning further flushers, avoiding an unbounded process chain.
- **Test Mode (`BEADS_TEST_MODE`)**: Telemetry spawning is disabled in test mode to prevent interference with test cleanup [internal/metrics/spawn.go:25-31]().

### Mermaid Diagram: Telemetry Event Lifecycle

```mermaid
graph TD
    A[bd Command Execution] --> B{metrics.MaybeSpawnFlusher()};
    B --> C{metrics.shouldSpawnFlusher()?};
    C -- "No (e.g., BD_IS_FLUSHER=1, BEADS_TEST_MODE=1, BD_DISABLE_EVENT_FLUSH=1)" --> D[Exit];
    C -- "Yes" --> E{metrics.flusherDue()?};
    E -- "No (e.g., fresh .last-flush marker, no queued events)" --> D;
    E -- "Yes" --> F[Spawn Detached Child Process];
    F --> G[Child Process: bd send-metrics];
    G --> H[metrics.RunSendMetrics()];
    H --> I[metrics.PruneQueue()];
    I -- "Pruned events" --> J[Check metrics.Enabled()];
    J -- "No (telemetry disabled)" --> D;
    J -- "Yes (telemetry enabled)" --> K[Upload Events to OTLP Endpoint];
    K --> L[metrics.touchFlushMarker()];
    L --> D;

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [internal/metrics/metrics.go:69-72](), [internal/metrics/metrics.go:124](), [internal/metrics/spawn.go:76-84](), [internal/metrics/spawn.go:63](), [internal/metrics/spawn.go:142](), [internal/metrics/spawn.go:55](), [internal/metrics/flusher.go:23](), [internal/metrics/flusher.go:46](), [internal/metrics/prune.go:19](), [internal/metrics/prune.go:27-28](), [internal/metrics/prune.go:50-51](), [internal/metrics/spawn.go:18](), [internal/metrics/spawn.go:25-31]()

---

## Data Flow and Architecture

### Mermaid Diagram: Natural Language Space to Code Entity Space (Storage Telemetry)

```mermaid
graph TD
  subgraph "Natural_Language_Space [Telemetry and Audit Concepts]"
    StorageOp["Storage Operation Tracking"]
    MetricCollection["OTel Metric Counters & Histograms"]
    AuditSidecar["Audit JSONL Sidecar"]
  end

  subgraph "Code_Entity_Space [Internal Packages]"
    InstStorage["InstrumentedStorage struct [internal/telemetry/storage.go]"]
    WrapFn["WrapStorage() [internal/telemetry/storage.go]"]
    AuditPkg["audit.Append() [internal/audit/audit.go]"]
    LogChange["audit.LogFieldChange() [internal/audit/audit.go]"]

    StorageOp --> InstStorage
    InstStorage --> WrapFn
    AuditSidecar --> AuditPkg
    AuditSidecar --> LogChange
  end
```
Sources: [internal/telemetry/storage.go:29-68](), [internal/audit/audit.go:108-188]()

---

### Mermaid Diagram: Telemetry Data Path to Backend

```mermaid
graph TD
  subgraph "BD_PROCESS [CLI / Daemon Runtime]"
    Command["Cobra Command RunE [cmd/bd/bootstrap.go]"]
    MetricsInit["metrics.Init() [internal/metrics/metrics.go]"]
    MetricsGlobal["metrics.Global() [internal/metrics/metrics.go]"]
    Storage["InstrumentedStorage [internal/telemetry/storage.go]"]
    CloseAndFlush["metrics.CloseAndFlush() [internal/metrics/metrics.go]"]
  end

  subgraph "OTEL_EXPORTER [OTLP]"
    FlusherChild["Detached Child Process: bd send-metrics"]
    RunSendMetrics["metrics.RunSendMetrics() [internal/metrics/flusher.go]"]
    FileEmitter["eventkit.FileEmitter (local queue) [internal/metrics/metrics.go]"]
    FileFlusher["eventkit.FileFlusher (upload logic) [internal/metrics/flusher.go]"]
    GA4Transport["ga4tx.New (GA4/OTLP HTTP) [internal/metrics/flusher.go]"]
  end

  subgraph "OBSERVABILITY_STACK [Backend]"
    VM["VictoriaMetrics"]
    Grafana["Grafana"]
  end

  Command -- "Initializes Collector" --> MetricsInit
  MetricsInit -- "Sets Global Collector" --> MetricsGlobal
  Command -- "Creates CommandEvent" --> MetricsGlobal
  Storage -- "Emits Spans and Histograms" --> MetricsGlobal
  MetricsGlobal -- "Queues Events to Disk" --> FileEmitter
  Command -- "Triggers Flush" --> CloseAndFlush
  CloseAndFlush -- "Spawns" --> FlusherChild
  FlusherChild --> RunSendMetrics
  RunSendMetrics -- "Reads from" --> FileEmitter
  RunSendMetrics -- "Uploads via" --> FileFlusher
  FileFlusher -- "Sends to" --> GA4Transport
  GA4Transport -- "HTTP/Protobuf" --> VM
  VM -- "PromQL" --> Grafana
```
Sources: [cmd/bd/bootstrap.go:134-139](), [internal/metrics/metrics.go:40-88](), [internal/metrics/metrics.go:90-91](), [internal/metrics/metrics.go:118-125](), [internal/metrics/metrics.go:69-72](), [internal/metrics/flusher.go:23-80](), [internal/metrics/flusher.go:60-64](), [internal/telemetry/storage.go:75-95]()

---

## Maintenance and Diagnostics

### Verification
To verify the telemetry payload shape without a fully configured backend collector, developers can inspect example payloads using CLI diagnostics or unit tests covering `metrics` emission.

Sources: [cmd/bd/bootstrap.go:134-139](), [internal/telemetry/storage.go:19-68]()

---

# Page: Docs Site, Examples, and Library Usage

# Docs Site, Examples, and Library Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/conformance/dependency_editor_contract.go](backend/conformance/dependency_editor_contract.go)
- [beads.go](beads.go)
- [docs/CLI_REFERENCE.md](docs/CLI_REFERENCE.md)
- [docs/core-concepts/hash-ids.md](docs/core-concepts/hash-ids.md)
- [docs/docs.json](docs/docs.json)
- [docs/getting-started/ide-setup.md](docs/getting-started/ide-setup.md)
- [docs/integrations/index.md](docs/integrations/index.md)
- [docs/integrations/kiro.md](docs/integrations/kiro.md)
- [docs/multi-agent/bucket-federation.md](docs/multi-agent/bucket-federation.md)
- [docs/multi-agent/index.md](docs/multi-agent/index.md)
- [docs/multi-agent/multi-repo-migration.md](docs/multi-agent/multi-repo-migration.md)
- [docs/recovery/history-squash.md](docs/recovery/history-squash.md)
- [docs/recovery/index.md](docs/recovery/index.md)
- [docs/reference/advanced.md](docs/reference/advanced.md)
- [docs/reference/index.md](docs/reference/index.md)
- [docs/workflows/index.md](docs/workflows/index.md)
- [errors_test.go](errors_test.go)
- [examples/bd-example-extension-go/README.md](examples/bd-example-extension-go/README.md)
- [examples/bd-example-extension-go/go.mod](examples/bd-example-extension-go/go.mod)
- [examples/bd-example-extension-go/go.sum](examples/bd-example-extension-go/go.sum)
- [examples/bd-example-extension-go/main.go](examples/bd-example-extension-go/main.go)
- [examples/library-usage/README.md](examples/library-usage/README.md)
- [examples/library-usage/go.mod](examples/library-usage/go.mod)
- [examples/library-usage/go.sum](examples/library-usage/go.sum)
- [examples/library-usage/main.go](examples/library-usage/main.go)
- [examples/library-usage/main_test.go](examples/library-usage/main_test.go)
- [internal/beads/beads.go](internal/beads/beads.go)
- [internal/beads/beads_test.go](internal/beads/beads_test.go)
- [internal/storage/dolt/dependency_editor_contract_test.go](internal/storage/dolt/dependency_editor_contract_test.go)
- [internal/storage/dolt/wisp_infra_dep_test.go](internal/storage/dolt/wisp_infra_dep_test.go)
- [internal/storage/embeddeddolt/dependency_editor_contract_test.go](internal/storage/embeddeddolt/dependency_editor_contract_test.go)
- [internal/storage/issueops/errors.go](internal/storage/issueops/errors.go)
- [internal/storage/issueops/public_create.go](internal/storage/issueops/public_create.go)
- [internal/storage/journalscan/journalscan.go](internal/storage/journalscan/journalscan.go)
- [internal/storage/journalscan/journalscan_test.go](internal/storage/journalscan/journalscan_test.go)
- [internal/storage/schema/migrations/0064_create_events_journal.down.sql](internal/storage/schema/migrations/0064_create_events_journal.down.sql)
- [internal/storage/schema/migrations/0064_create_events_journal.up.sql](internal/storage/schema/migrations/0064_create_events_journal.up.sql)
- [internal/storage/schema/migrations/ignored/0022_create_events_journal.up.sql](internal/storage/schema/migrations/ignored/0022_create_events_journal.up.sql)
- [internal/storage/uow/dependency_editor_contract_test.go](internal/storage/uow/dependency_editor_contract_test.go)
- [issueops/dependencyeditor.go](issueops/dependencyeditor.go)
- [plugins/beads/skills/beads/commands/rename-prefix.md](plugins/beads/skills/beads/commands/rename-prefix.md)
- [scripts/build-examples.sh](scripts/build-examples.sh)

</details>



This page covers the technical layout of the Beads documentation site (`docs/`, `docs.json`), the validation and minting toolchains (`tools/docsmint`), engineering design docs (`engdocs`), the standalone example suite (`examples/`), and the mechanisms for embedding Beads as a programmatic Go library via `internal/beads/beads.go` [internal/beads/beads.go:1-8]().

---

## 1. Documentation Architecture and Mintlify Site

The documentation site is structured for Mintlify, configured via `docs/docs.json` (or root-level `docs/docs.json`), and maintained alongside the codebase. It comprises standard Markdown guides, API references, architecture deep dives, and automated validation scripts.

*   **Mintlify Configuration (`docs.json`)**: Defines navigation hierarchies, tab configurations, branding, and versioning targets for the hosted documentation portal [docs/docs.json:1-221]().
*   **Documentation Toolchain (`tools/docsmint`)**: Contains internal utilities and linters that verify cross-references, check command parity against `bd help --all`, and validate frontmatter. The `docs/CLI_REFERENCE.md` file, for instance, is generated from `bd help --all` output [docs/CLI_REFERENCE.md:1-3]().
*   **Engineering Design Docs (`engdocs`)**: Repository-level specifications detailing complex subsystems (such as federation protocols, hash IDs, and multi-agent topologies) before implementation.

```mermaid
graph TD
    subgraph "Natural Language Space"
        DocRoot["MintlifyPortal docs/docs.json"]
        MarkdownGuides["CoreGuides docs/core-concepts/"]
        DesignSpecs["EngineeringDocs engdocs/"]
        CLIRef["CLI Reference docs/CLI_REFERENCE.md"]
    end

    subgraph "Code Entity Space"
        ConfigEngine["configfile.Load internal/configfile/configfile.go:82-123"]
        CLIParser["rootCmd cmd/bd/main.go"]
        StorageEngine["dolt.Store internal/storage/dolt/store.go"]
        DocsmintTool["tools/docsmint"]
    end

    DocRoot -->| "DefinesNav" | MarkdownGuides
    DocRoot -->| "Configures" | CLIRef
    MarkdownGuides -->| "DocumentsAPI" | CLIParser
    DesignSpecs -->| "Specifies" | StorageEngine
    CLIParser -->| "AccessesConfig" | ConfigEngine
    DocsmintTool -->| "Generates/Validates" | CLIRef
    DocsmintTool -->| "Validates" | MarkdownGuides

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: `docs/docs.json`, `docs/CLI_REFERENCE.md:1-3`, `internal/configfile/configfile.go`, `internal/storage/dolt/store.go`*

---

## 2. Examples Directory and Extension Suite

The `examples/` directory provides standalone reference implementations demonstrating how third-party tools, agents, and custom extensions integrate with Beads.

*   **`examples/library-usage/`**: A fully functional Go program showing how to import Beads packages, locate databases via environment overrides or workspace traversal, and execute queries programmatically [examples/library-usage/main.go](). It demonstrates using the `beads.Storage` interface for various operations like `GetReadyWork` [examples/library-usage/README.md:46-50]().
*   **`examples/bd-example-extension-go/`**: Demonstrates how to build an external binary extension that wraps or extends `bd` CLI behavior using `internal/beads` [internal/beads/beads.go:1-8]() or direct database interaction. This example illustrates schema extension, foreign key integration, and dual-layer access (Beads API + direct SQL) [examples/bd-example-extension-go/README.md:9-12]().
*   **Build Verification (`scripts/build-examples.sh`)**: A CI script that compiles all examples against the current codebase state to prevent interface drift and API regressions.

```mermaid
graph TD
    subgraph "Natural Language Space"
        ExampleDocs["ExampleReadme examples/library-usage/README.md"]
        ExtensionGuide["ExtensionGuide examples/bd-example-extension-go/README.md"]
    end

    subgraph "Code Entity Space"
        LibraryMain["LibraryMain examples/library-usage/main.go"]
        ExtensionMain["ExtensionMain examples/bd-example-extension-go/main.go"]
        BuildScript["BuildScript scripts/build-examples.sh"]
        BeadsLib["beads.Storage interface beads.go:37"]
    end

    ExampleDocs -->| "Describes" | LibraryMain
    ExtensionGuide -->| "Describes" | ExtensionMain
    BuildScript -->| "Compiles" | LibraryMain
    BuildScript -->| "Compiles" | ExtensionMain
    LibraryMain -->| "Uses" | BeadsLib
    ExtensionMain -->| "Uses" | BeadsLib

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: `examples/library-usage/main.go`, `examples/library-usage/README.md:46-50`, `examples/bd-example-extension-go/main.go`, `examples/bd-example-extension-go/README.md:9-12`, `scripts/build-examples.sh`, `beads.go:37`*

---

## 3. Embedding Beads as a Go Library

Downstream Go applications can embed Beads to manage local workspaces, resolve database paths across Git worktrees, and query issues programmatically without spawning the `bd` CLI subprocess. The `beads` package [beads.go:1-13]() provides a minimal public API for this purpose.

### Workspace Discovery and Redirection

When embedding Beads, library callers typically interact with `internal/beads` to handle `.beads/redirect` files and locate the active database backend.

*   `beads.ResolveRedirect(beadsDir string)`: Inspects workspace metadata, follows `.beads/redirect` pointers, and preserves source database identities across shared multi-repo configurations [internal/beads/beads.go:66-93](). This function captures the `dolt_database` field from `metadata.json` before following a redirect [internal/beads/beads.go:75-82]().
*   `beads.FollowRedirect(beadsDir string)`: Resolves relative or absolute path redirections pointing to centralized Dolt stores [internal/beads/beads.go:105-147](). It supports a single level of redirection to prevent loops [internal/beads/beads.go:103-104]().

### Core `beads.Storage` Interface

The `beads.Storage` interface [beads.go:37]() defines the programmatic API for interacting with the Beads database. It provides methods for issue management, dependency tracking, label manipulation, and querying ready work.

Key methods include:
*   `CreateIssue(ctx, issue, actor)`: Creates a new issue.
*   `UpdateIssueChecked(ctx, id, updates, actor, opts)`: Updates an issue with optional optimistic concurrency control using `opts.ExpectedVersion` [beads.go:83-87]().
*   `CloseIssue(ctx, id, reason, actor)`: Closes an issue.
*   `GetReadyWork(ctx, filter)`: Retrieves issues that are ready for work based on a `WorkFilter` [beads.go:60-70]().
*   `AddDependency(ctx, dep, actor)`: Adds a dependency between issues. `DependencyAddOptions` [beads.go:52-64]() allows skipping cycle checks for bulk graph writers.
*   `MergeMetadata(ctx, issueID, key, value, actor)`: Atomically merges a key-value pair into an issue's metadata JSON [examples/library-usage/README.md:140-142]().

### Embedding Data Flow Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        LibraryConcept["EmbeddedGoLibrary EmbeddingBeadsAsLibrary"]
    end

    subgraph "Code Entity Space"
        CallerMain["CallerMain examples/library-usage/main.go"]
        BeadsLibPackage["beads package beads.go"]
        StorageInterface["beads.Storage interface beads.go:37"]
        ResolveRedir["beads.ResolveRedirect internal/beads/beads.go:66-93"]
        FollowRedir["beads.FollowRedirect internal/beads/beads.go:105-147"]
        FindDBPath["beads.FindDatabasePath internal/beads/beads.go:223"]
        OpenBestAvailable["beads.OpenBestAvailable beads.go:200"]
        DoltStoreImpl["dolt.Store internal/storage/dolt/store.go"]
    end

    LibraryConcept -->| "ImplementedBy" | CallerMain
    CallerMain -->| "Uses" | BeadsLibPackage
    BeadsLibPackage -->| "Exposes" | StorageInterface
    CallerMain -->| "DiscoversDBPath via" | FindDBPath
    FindDBPath -->| "Uses" | ResolveRedir
    ResolveRedir -->| "Invokes" | FollowRedir
    CallerMain -->| "OpensStorage via" | OpenBestAvailable
    OpenBestAvailable -->| "Returns" | StorageInterface
    StorageInterface <|-- DoltStoreImpl

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: `internal/beads/beads.go:66-147`, `internal/beads/beads.go:223`, `beads.go:1-13`, `beads.go:37`, `beads.go:52-64`, `beads.go:83-87`, `beads.go:60-70`, `beads.go:200`, `examples/library-usage/main.go`, `examples/library-usage/README.md:140-142`, `internal/storage/dolt/store.go`*

---

# Page: Troubleshooting and Recovery

# Troubleshooting and Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/bd/duplicates_proxied_integration_test.go](cmd/bd/duplicates_proxied_integration_test.go)
- [cmd/bd/hooks_timeout_process_test.go](cmd/bd/hooks_timeout_process_test.go)
- [docs/architecture/dolt.md](docs/architecture/dolt.md)
- [docs/architecture/index.md](docs/architecture/index.md)
- [docs/cli-reference/mol.md](docs/cli-reference/mol.md)
- [docs/core-concepts/graph-links.md](docs/core-concepts/graph-links.md)
- [docs/core-concepts/index.md](docs/core-concepts/index.md)
- [docs/getting-started/installation.md](docs/getting-started/installation.md)
- [docs/getting-started/quickstart.md](docs/getting-started/quickstart.md)
- [docs/getting-started/sync-setup.md](docs/getting-started/sync-setup.md)
- [docs/integrations/aider.md](docs/integrations/aider.md)
- [docs/integrations/azure-devops.md](docs/integrations/azure-devops.md)
- [docs/integrations/claude-code-plugin.md](docs/integrations/claude-code-plugin.md)
- [docs/integrations/github-copilot.md](docs/integrations/github-copilot.md)
- [docs/integrations/junie.md](docs/integrations/junie.md)
- [docs/recovery/sync-failures.md](docs/recovery/sync-failures.md)
- [docs/reference/faq.md](docs/reference/faq.md)
- [docs/reference/git-integration.md](docs/reference/git-integration.md)
- [docs/reference/json-schema.md](docs/reference/json-schema.md)
- [docs/reference/troubleshooting.md](docs/reference/troubleshooting.md)
- [engdocs/design/otel/otel-data-model.md](engdocs/design/otel/otel-data-model.md)
- [engdocs/staged-for-removal/DOLT-BACKEND.md](engdocs/staged-for-removal/DOLT-BACKEND.md)
- [test/docsync/doltpin_test.go](test/docsync/doltpin_test.go)

</details>



This page provides a high-level overview of common failure modes in Beads (`bd`) and the paths available for recovery. As a distributed system built on a version-controlled SQL backend (Dolt), troubleshooting often involves verifying the health of the local database server, resolving synchronization conflicts, or repairing data integrity.

## Diagnostic Framework

The primary tool for diagnosing issues is the `bd doctor` command [cmd/bd/doctor.go:68-71](). It runs a comprehensive suite of health checks covering installation integrity, database versioning, schema compatibility, file permissions, and environment configuration [cmd/bd/doctor.go:78-90](). The command supports various modes, including performance diagnostics (`--perf`), focused check targeting (`--check`), server mode checks (`--server`), migration validation (`--migration`), and AI agent-tailored output (`--agent`) [cmd/bd/doctor.go:98-155]().

### Debugging Subsystems

For deep troubleshooting, Beads supports specific environment variables that enable verbose logging for key subsystems. These provide insights when investigating intermittent or complex failures.

| Variable | Subsystem | Purpose | Output Location |
| :--- | :--- | :--- | :--- |
| `BD_DEBUG` | General | Enables general debug logging | stderr |
| `BD_DEBUG_RPC` | RPC/Server | Logs communication between CLI and Dolt server | stderr |
| `BD_DEBUG_SYNC` | Sync | Debugs timestamp protection and sync conflicts | stderr |
| `BD_DEBUG_ROUTING`| Routing | Debugs multi-repo resolution and rig mapping | stderr |

For details on using these variables and interpreting their output, see [Diagnosing Problems](#8.1).

Sources: [cmd/bd/doctor.go:19-63]()

---

## Common Failure Modes

### Dolt Server and Connectivity

Beads stores issue data in a Dolt SQL database. Common connection-related failure modes include:

*   **Circuit Breaker Triggered:** When the Dolt server is unreachable or appears down, a circuit breaker activates to prevent CLI commands from hanging. This behavior is instrumented with `bd.db.circuit_trips_total` and `bd.db.circuit_rejected_total` metrics [engdocs/design/otel/otel-data-model.md:31-32]().
*   **Server Mode Health Checks:** Running `bd doctor --server` performs specific connectivity and schema validations against the Dolt server instance, including host/port reachability, version checks, and connection pool health [cmd/bd/doctor.go:129-136]().
*   **Database Locked:** This can occur if the Dolt server is running in embedded mode and another `bd` process holds a file lock, or if a `bd` process has hung [docs/reference/troubleshooting.md:103-115]().
*   **Dolt Journal Corruption:** After an unclean shutdown, the Dolt server might report `possible data loss detected in journal file at offset ...: corrupted journal` [docs/reference/troubleshooting.md:164-170](). This requires specific recovery steps, often involving moving aside the corrupted data directory and re-bootstrapping from a remote [docs/reference/troubleshooting.md:178-184]().

### Data Integrity and Environment Issues

*   **Gitignore Drift:** The file `.beads/.gitignore` must contain required patterns to prevent committing local-only runtime files like `dolt/`, `ephemeral.sqlite3`, or `daemon.*` [cmd/bd/doctor/gitignore.go:112-139](). Missing patterns can lead to repository pollution [cmd/bd/doctor/gitignore.go:157-168]().
*   **Outdated Git Hooks:** Git hooks managed by `bd` (e.g., `pre-commit`, `post-merge`, `pre-push`) may become outdated. `bd doctor` detects version mismatches and suggests updates via `bd hooks install --force` [cmd/bd/doctor/git.go:150-162]().
*   **Graph Integrity:** Deep graph validation with `bd doctor --deep` detects parent-child relationship inconsistencies, circular dependency chains, and invalid agent bead states [cmd/bd/doctor.go:119-128]().
*   **Dolt Format Incompatibility:** Detects old databases created by pre-0.56 versions that may be incompatible with the current server-only architecture [cmd/bd/doctor/database.go:28-50]().
*   **Corrupted Database:** Physical corruption (disk failures, power loss) requires rebuilding from a Dolt remote or backup. Logical consistency issues (ID collisions) are handled by `bd doctor --fix` [docs/reference/troubleshooting.md:135-159]().

### Troubleshooting Code-to-Entity Mapping

The diagram below bridges high-level troubleshooting concepts to the concrete code entities responsible for health checks and fixes.

**Beads Diagnostic Architecture**

```mermaid
graph TD
    subgraph "CLI_Entrypoint"
        bd_doctor["bd doctor"] --> cmd_bd_doctor_go["cmd/bd/doctor.go"]
        bd_doctor_fix["bd doctor --fix"] --> cmd_bd_doctor_fix_go["cmd/bd/doctor_fix.go"]
    end

    subgraph "Check_Logic_Packages"
        CheckGitignore["CheckGitignore"] --> cmd_bd_doctor_gitignore_go["cmd/bd/doctor/gitignore.go"]
        CheckGitHooks["CheckGitHooks"] --> cmd_bd_doctor_git_go["cmd/bd/doctor/git.go"]
        CheckDatabaseVersion["CheckDatabaseVersion"] --> cmd_bd_doctor_database_go["cmd/bd/doctor/database.go"]
        CheckDoltServer["CheckDoltServer"] --> cmd_bd_doctor_server_go["cmd/bd/doctor/server.go"]
    end

    subgraph "Persistent_Artifacts"
        metadata_json["metadata.json"]
        git_hooks_dir[".git/hooks/"]
        beads_gitignore[".beads/.gitignore"]
        dolt_server_log[".beads/dolt-server.log"]
        dolt_db_dir[".beads/dolt/"]
        embeddeddolt_db_dir[".beads/embeddeddolt/"]
        SQL_Tables["Dolt SQL Tables (issues, dependencies)"]
    end

    cmd_bd_doctor_go --> CheckGitignore
    cmd_bd_doctor_go --> CheckGitHooks
    cmd_bd_doctor_go --> CheckDatabaseVersion
    cmd_bd_doctor_go --> CheckDoltServer

    CheckGitignore --> beads_gitignore
    CheckGitHooks --> git_hooks_dir
    CheckDatabaseVersion --> metadata_json
    CheckDoltServer --> dolt_server_log
    CheckDoltServer --> dolt_db_dir
    CheckDoltServer --> embeddeddolt_db_dir

    cmd_bd_doctor_fix_go --> dolt_server_log
    cmd_bd_doctor_fix_go --> dolt_db_dir
    cmd_bd_doctor_fix_go --> embeddeddolt_db_dir
    cmd_bd_doctor_fix_go --> beads_gitignore
    cmd_bd_doctor_fix_go --> git_hooks_dir
    cmd_bd_doctor_fix_go --> SQL_Tables
```

Sources: [cmd/bd/doctor.go:68-155](), [cmd/bd/doctor/gitignore.go:141-175](), [cmd/bd/doctor/git.go:42-70](), [cmd/bd/doctor_fix.go:208-225](), [cmd/bd/doctor/database.go:62-90](), [cmd/bd/doctor/server.go:1-100]()

---

## Recovery Paths

### Automated Repairs

The `bd doctor --fix` command attempts to automatically repair detected issues in a prioritized, dependency-aware order [cmd/bd/doctor_fix.go:208-225]().

*   **Interactive:** `bd doctor --fix --interactive` lets users review and approve fixes individually [cmd/bd/doctor_fix.go:114-132]().
*   **Dry Run:** Preview the changes without applying them using `bd doctor --dry-run` [cmd/bd/doctor_fix.go:19-54]().
*   **Agent Mode:** Outputs ZFC-compliant diagnostics via `EnrichForAgent` with remediation commands for AI agents [cmd/bd/doctor/agent.go:36-67]().
*   **Fresh Clone Recovery:** For fresh clones missing a database, `doctor --fix` can create a new Dolt store and import issues from `issues.jsonl` using `DatabaseVersionWithBdVersion` [cmd/bd/doctor/fix/migrate.go:32-96]().

### Data Recovery and Maintenance

*   **Automated Backups:** Automated fixes for data corruption move bad data to `*.corrupt.backup/` directories [cmd/bd/doctor/gitignore.go:72-73]().
*   **Gitignore Repair:** `FixGitignore` restores the canonical `.beads/.gitignore` template and ensures secure `0600` file permissions [cmd/bd/doctor/gitignore.go:226-238]().
*   **Database Repair:** The `DatabaseVersion` fix updates version metadata in-process to avoid lock contention [cmd/bd/doctor/fix/migrate.go:26-50]().
*   **Backup and Restore:** `bd backup` creates a Dolt-native backup, and `bd backup restore` can recover from it [docs/reference/troubleshooting.md:158-159]().
*   **Dolt Merge Conflict Resolution:** When `bd dolt pull` or `bd sync` encounters conflicts, Dolt's merge capabilities are used. `bd` may fall back to a hard reset if a merge cannot be settled [docs/architecture/dolt.md:113-115]().

### Recovery Entity Mapping

The following diagram maps common problem states to the internal recovery logic and resulting repaired states.

**Recovery Entity Mapping**

```mermaid
graph LR
    subgraph "Problem_State"
        StaleLockFiles["Stale *.lock Files"]
        OutdatedGitHooks["Outdated Git Hooks"]
        OutdatedBeadsGitignore["Outdated .beads/.gitignore"]
        MissingDoltDB["Missing Dolt DB"]
        CorruptedDoltJournal["Corrupted Dolt Journal"]
        DatabaseLocked["Database Locked"]
    end

    subgraph "Recovery_Logic_Functions"
        ApplyFixList["applyFixList (cmd/bd/doctor_fix.go)"]
        FixGitignore["FixGitignore (cmd/bd/doctor/gitignore.go)"]
        BdHooksInstall["bd hooks install (cmd/bd/doctor/git.go)"]
        DatabaseVersionFix["DatabaseVersion (cmd/bd/doctor/fix/migrate.go)"]
        ManualDoltDataMove["Manual Data Move (mv .beads/dolt ...)"]
        BdDoltStop["bd dolt stop"]
        KillBdProcesses["Kill hanging bd processes"]
    end

    subgraph "Result_State"
        LockfilesCleared["Lockfiles Cleared"]
        UpdatedHooks["Updated Hooks"]
        UpdatedGitignore["Updated Gitignore"]
        DoltStoreCreated["Dolt Store Created/Re-bootstrapped"]
        JournalRepaired["Journal Repaired (via re-bootstrap)"]
        DatabaseUnlocked["Database Unlocked"]
    end

    StaleLockFiles --> ApplyFixList
    ApplyFixList --> LockfilesCleared

    OutdatedBeadsGitignore --> FixGitignore
    FixGitignore --> UpdatedGitignore

    OutdatedGitHooks --> BdHooksInstall
    BdHooksInstall --> UpdatedHooks

    MissingDoltDB --> DatabaseVersionFix
    DatabaseVersionFix --> DoltStoreCreated

    CorruptedDoltJournal --> ManualDoltDataMove
    ManualDoltDataMove --> DoltStoreCreated
    
    DatabaseLocked --> BdDoltStop
    DatabaseLocked --> KillBdProcesses
    BdDoltStop --> DatabaseUnlocked
    KillBdProcesses --> DatabaseUnlocked
```

Sources: [cmd/bd/doctor/gitignore.go:177-229](), [cmd/bd/doctor_fix.go:208-225](), [cmd/bd/doctor/git.go:150-162](), [cmd/bd/doctor/fix/migrate.go:26-96](), [docs/reference/troubleshooting.md:106-115](), [docs/reference/troubleshooting.md:178-184]()

---

## Child Pages

*   **[Diagnosing Problems](#8.1)** — Detailed use of `bd doctor`, diagnostic environment variables, circuit breaker behavior, stale lock cleanup, and the `doctor fix` subsystem for automated health restoration.
*   **[Migration and Data Recovery](#8.2)** — Handling database transitions (legacy SQLite to Dolt), schema skew and remote migrate gates, hash-ID migration, broken migration repair, backup/restore workflows, and conflict resolution during Dolt merges.

Sources: [cmd/bd/doctor.go:1-63](), [cmd/bd/doctor_fix.go:1-219](), [cmd/bd/doctor/gitignore.go:1-140](), [cmd/bd/doctor/git.go:1-191](), [cmd/bd/doctor/fix/migrate.go:1-132](), [cmd/bd/doctor/agent.go:1-143]()

---

# Page: Diagnosing Problems

# Diagnosing Problems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/bd/doctor.go](cmd/bd/doctor.go)
- [cmd/bd/doctor/agent.go](cmd/bd/doctor/agent.go)
- [cmd/bd/doctor/agent_test.go](cmd/bd/doctor/agent_test.go)
- [cmd/bd/doctor/circuit.go](cmd/bd/doctor/circuit.go)
- [cmd/bd/doctor/config_values.go](cmd/bd/doctor/config_values.go)
- [cmd/bd/doctor/config_values_test.go](cmd/bd/doctor/config_values_test.go)
- [cmd/bd/doctor/database.go](cmd/bd/doctor/database.go)
- [cmd/bd/doctor/database_test.go](cmd/bd/doctor/database_test.go)
- [cmd/bd/doctor/deep.go](cmd/bd/doctor/deep.go)
- [cmd/bd/doctor/deep_test.go](cmd/bd/doctor/deep_test.go)
- [cmd/bd/doctor/fix/common.go](cmd/bd/doctor/fix/common.go)
- [cmd/bd/doctor/fix/database_config.go](cmd/bd/doctor/fix/database_config.go)
- [cmd/bd/doctor/fix/database_config_test.go](cmd/bd/doctor/fix/database_config_test.go)
- [cmd/bd/doctor/fix/database_integrity.go](cmd/bd/doctor/fix/database_integrity.go)
- [cmd/bd/doctor/fix/e2e_test.go](cmd/bd/doctor/fix/e2e_test.go)
- [cmd/bd/doctor/fix/fix_edge_cases_test.go](cmd/bd/doctor/fix/fix_edge_cases_test.go)
- [cmd/bd/doctor/fix/fix_test.go](cmd/bd/doctor/fix/fix_test.go)
- [cmd/bd/doctor/fix/migrate.go](cmd/bd/doctor/fix/migrate.go)
- [cmd/bd/doctor/fix/untracked.go](cmd/bd/doctor/fix/untracked.go)
- [cmd/bd/doctor/fix/validation.go](cmd/bd/doctor/fix/validation.go)
- [cmd/bd/doctor/fix/validation_test.go](cmd/bd/doctor/fix/validation_test.go)
- [cmd/bd/doctor/git.go](cmd/bd/doctor/git.go)
- [cmd/bd/doctor/git_test.go](cmd/bd/doctor/git_test.go)
- [cmd/bd/doctor/gitignore.go](cmd/bd/doctor/gitignore.go)
- [cmd/bd/doctor/gitignore_test.go](cmd/bd/doctor/gitignore_test.go)
- [cmd/bd/doctor/installation.go](cmd/bd/doctor/installation.go)
- [cmd/bd/doctor/installation_test.go](cmd/bd/doctor/installation_test.go)
- [cmd/bd/doctor/integrity.go](cmd/bd/doctor/integrity.go)
- [cmd/bd/doctor/integrity_path_cgo_test.go](cmd/bd/doctor/integrity_path_cgo_test.go)
- [cmd/bd/doctor/shared_store.go](cmd/bd/doctor/shared_store.go)
- [cmd/bd/doctor/shared_store_test.go](cmd/bd/doctor/shared_store_test.go)
- [cmd/bd/doctor/test_helpers_test.go](cmd/bd/doctor/test_helpers_test.go)
- [cmd/bd/doctor/validation.go](cmd/bd/doctor/validation.go)
- [cmd/bd/doctor_agent.go](cmd/bd/doctor_agent.go)
- [cmd/bd/doctor_fix.go](cmd/bd/doctor_fix.go)
- [cmd/bd/doctor_test.go](cmd/bd/doctor_test.go)
- [cmd/bd/main_test.go](cmd/bd/main_test.go)
- [engdocs/messaging.md](engdocs/messaging.md)
- [internal/beads/beads_coverage_test.go](internal/beads/beads_coverage_test.go)
- [internal/beads/beads_hash_multiclone_test.go](internal/beads/beads_hash_multiclone_test.go)
- [internal/beads/fingerprint.go](internal/beads/fingerprint.go)
- [internal/beads/fingerprint_test.go](internal/beads/fingerprint_test.go)
- [internal/doltserver/probe.go](internal/doltserver/probe.go)
- [internal/doltserver/probe_test.go](internal/doltserver/probe_test.go)
- [internal/storage/dolt/circuit.go](internal/storage/dolt/circuit.go)
- [internal/storage/dolt/circuit_test.go](internal/storage/dolt/circuit_test.go)
- [internal/storage/dolt/concurrent_test.go](internal/storage/dolt/concurrent_test.go)
- [internal/storage/dolt/errors.go](internal/storage/dolt/errors.go)
- [internal/storage/dolt/errors_test.go](internal/storage/dolt/errors_test.go)
- [internal/storage/dolt/fsck_test.go](internal/storage/dolt/fsck_test.go)
- [internal/storage/dolt/indeterminate_commit_test.go](internal/storage/dolt/indeterminate_commit_test.go)
- [internal/storage/dolt/retry_test.go](internal/storage/dolt/retry_test.go)

</details>



This page details the diagnostic and recovery subsystems in Beads (`bd`). It covers the `bd doctor` framework, debug observability through environment variables, performance diagnostics, lock file management, circuit breaker behavior, and the automated doctor fix engine.

## The Doctor Framework

The `bd doctor` command is the primary entry point for diagnosing health issues in a Beads workspace [cmd/bd/doctor.go:68-164](). It performs a multi-layered check of the environment, including:

- Presence and correctness of the `.beads/` directory [cmd/bd/doctor.go:79]().
- Database version and migration status [cmd/bd/doctor.go:80]().
- Schema compatibility (required tables and columns) [cmd/bd/doctor.go:81]().
- Backend type detection [cmd/bd/doctor/database.go:60-65]().
- File and directory permissions [cmd/bd/doctor.go:85]().
- Circular dependencies [cmd/bd/doctor.go:86]().
- Git hooks presence and validity [cmd/bd/doctor/git.go:43-191]().
- `.beads/.gitignore` content correctness [cmd/bd/doctor/gitignore.go:141-175]().
- Metadata version tracking [cmd/bd/doctor.go:89]().
- Detection of test pollution or orphaned issues [cmd/bd/doctor.go:113-118]() via `CheckOrphanedDependencies` [cmd/bd/doctor/validation.go:36-50]() and `CheckDuplicateIssues` [cmd/bd/doctor/validation.go:114-131]().
- Claude plugin and MCP server integration [cmd/bd/doctor.go:84]().

Diagnostics are aggregated into a `doctorResult` struct [cmd/bd/doctor.go:35-43]() and reported either as human-readable text, JSON for automation, or agent-friendly verbose diagnostics [cmd/bd/doctor.go:144-156](). The command supports interactive and scripted “fix” operations (`--fix`, `--yes`, `--interactive`, `--dry-run`) [cmd/bd/doctor_fix.go:19-201]().

### Check Categories and Implementation

Each diagnostic check returns a `DoctorCheck` struct signaling status (`ok`, `warning`, or `error`), descriptive message, optional detailed info, and a remediation fix suggestion [cmd/bd/doctor.go:26-33]().

| Category | Description | Key Code Entities |
|---|---|---|
| **Core** | Installation and connectivity | `doctor.CheckInstallation`, `doctor.RunDoltHealthChecks` [cmd/bd/doctor/database.go:60-65]() |
| **Data** | Schema, issue IDs, integrity | `doctor.CheckIDFormat`, `doctor.CheckDependencyCycles`, `doctor.CheckOrphanedDependencies` [cmd/bd/doctor/validation.go:36]() |
| **Runtime** | Locks, server status, PID files | `doctor.RunDoltHealthChecks` [cmd/bd/doctor/database.go:60-65]() |
| **Maintenance** | Cleanup and Git configuration | `doctor.CheckGitignore`, `doctor.CheckGitHooks`, `doctor.CheckMigrationReadiness` |
| **Federation**| Remote API and sync health | `doctor.CheckFederationRemotesAPI`, `doctor.CheckLegacyCLIRemotes` |

#### Doctor Diagnostic Pipeline

The overall architecture assembles data from multiple subsystems and surfaces status for each domain:

Title: "Doctor Diagnostic Pipeline"
```mermaid
graph TD
    subgraph "CLI Layer"
        CMD["doctorCmd"] --> RUN["runDiagnostics()"]
    end

    subgraph "Check Providers"
        RUN --> INST["CheckInstallation()"]
        RUN --> IGNORE["CheckGitignore()"]
        RUN --> DOLT["RunDoltHealthChecks()"]
        RUN --> GIT["CheckGitHooks()"]
        RUN --> FED["CheckFederationRemotesAPI()"]
    end

    subgraph "Storage Access"
        DOLT --> DCONN["openDoltConn()"]
        DCONN --> MYSQL["_ github.com/go-sql-driver/mysql"]
    end

    subgraph "Output Formatters"
        RUN --> TEXT["Text UI (Default)"]
        RUN --> JSON["doctorResult (JSON)"]
        RUN --> AGENT["Agent Mode (--agent)"]
    end

    INST -- "Checks .beads/" --> FS[".beads/ directory"]
    IGNORE -- "Validates patterns" --> GFILE[".beads/.gitignore"]
    DCONN -- "MySQL Protocol" --> SERVER["Dolt SQL Server"]
```
Sources: [cmd/bd/doctor.go:19-164](), [cmd/bd/doctor/database.go:60-65](), [cmd/bd/doctor/gitignore.go:141-175](), [cmd/bd/doctor/git.go:43-191]().

## Debug Environment Variables

Beads supports several environment variables that increase debugging verbosity or modify runtime behavior for diagnosis:

| Env Variable | Purpose | Code Reference |
|---|---|---|
| `BD_DEBUG` | Enables general debug logging across CLI and internal packages | `internal/debug/debug.go` |
| `BD_DEBUG_RPC` | Logs internal RPC requests and responses between CLI and Dolt server | Internal RPC layer |
| `BD_DEBUG_SYNC` | Traces the Dolt sync protocol and import/export sync logic | Internal sync layer |
| `BD_DEBUG_ROUTING` | Traces multi-repo routing logic (`FindDatabasePath`) | Internal routing layer |
| `BEADS_DOLT_PASSWORD` | Password for Dolt SQL server authentication | `internal/configfile/config.go` |
| `BEADS_DOLT_SERVER_PORT` | Override to Dolt server TCP port | `internal/configfile/config.go` |
| `BEADS_HOOK_TIMEOUT` | Sets the soft deadline for git hooks (default 300s) | `cmd/bd/hooks.go` |
| `BD_GIT_HOOK` | Flag set when running inside a git hook to prevent re-entrant loops | `cmd/bd/hooks.go` |

Sources: [cmd/bd/main_test.go:117-158]().

## Performance Diagnostics

When invoked with the `--perf` flag, `bd doctor` executes `RunDoltPerformanceDiagnostics` to run performance-focused diagnostic queries on the Dolt backend, returning metrics via `DoltPerfMetrics`.

- **Timing metrics:** Measures connection time (`ConnectionTime`), issue listing (`ListOpenTime`), and query execution times via `measureQueryTime`.
- **System info:** Collects OS, architecture, Go version (`GoVersion`), and Dolt version (`DoltVersion`).
- **CPU Profiling:** Generates a CPU profile artifact (e.g., `beads-dolt-perf-YYYY-MM-DD.prof`) when `enableProfiling` is true.

Sources: [cmd/bd/doctor.go:98-104]().

## Lock File Management

Beads uses several lock files to ensure safe concurrent operation. Stale locks can prevent commands from starting or database access.

### Canonical Lock and Runtime Files

`GitignoreTemplate` defines the canonical `.beads/.gitignore` entries for all runtime and lock files [cmd/bd/doctor/gitignore.go:12-93]().

| File Path | Purpose | Code Reference |
|---|---|---|
| `.beads/bd.sock.startlock` | Synchronizes daemon socket startup | [cmd/bd/doctor/gitignore.go:19]() |
| `.beads/.sync.lock` | Single `bd sync` concurrency lock | [cmd/bd/doctor/gitignore.go:47]() |
| `.beads/dolt-server.lock` | Dolt SQL server process lock | [cmd/bd/doctor/gitignore.go:65]() |
| `.beads/.exclusive-lock` | Exclusive DB operation lock | [cmd/bd/doctor/gitignore.go:22]() |
| `.beads/dolt-server.pid` | PID file for auto-started Dolt server process | [cmd/bd/doctor/gitignore.go:63]() |
| `.beads/*.gate.lock*` | Physical-root workspace gate locks | [cmd/bd/doctor/gitignore.go:51]() |

### Stale Lock File Cleanup

`bd doctor --fix` automatically prunes stale lock files. The fix subsystem sorts "Lock Files" early in the execution order to ensure subsequent checks can access the database [cmd/bd/doctor_fix.go:208-216]().

Sources: [cmd/bd/doctor/gitignore.go:12-139](), [cmd/bd/doctor_fix.go:203-240]().

## Circuit Breaker Behavior

Beads employs a file-based circuit breaker pattern managed by `circuitBreaker` in the Dolt storage layer to prevent CLI hangs when the server is unresponsive [internal/storage/dolt/circuit.go:67-88]().

- **Failure Threshold:** Trips after `circuitFailureThreshold` (5 consecutive connection failures) [internal/storage/dolt/circuit.go:31]().
- **Cooldown:** Stays open for `circuitCooldown` (5 seconds) before allowing a probe [internal/storage/dolt/circuit.go:39]().
- **Stale TTL:** Breaker state is considered stale after `circuitStaleTTL` (5 minutes) of inactivity [internal/storage/dolt/circuit.go:46]().
- **Storage:** State is stored under `circuitBreakerDir()` (`os.TempDir()/beads-circuit/`) [internal/storage/dolt/circuit.go:111-113](), scoped per project/database to prevent cross-worktree interference (GH#3140) [internal/storage/dolt/circuit.go:75-88]().

The `bd doctor --fix` command can reset the circuit breaker state by clearing these files [cmd/bd/doctor_fix.go:217]().

Sources: [internal/storage/dolt/circuit.go:21-62](), [internal/storage/dolt/circuit.go:75-88](), [cmd/bd/doctor_fix.go:217]().

## The Doctor Fix Subsystem

The fix subsystem provides automated remediation of detected issues via packages such as `fix` [cmd/bd/doctor/fix/validation.go:23](). It supports dry-runs, interactive confirmation, and automatic application [cmd/bd/doctor_fix.go:19-201]().

### Priority Execution Order

Fixes are sorted via `orderDoctorFixes` to ensure dependencies are met (e.g., fixing permissions before database writes) [cmd/bd/doctor_fix.go:208-240]().

1.  **Gitignore:** Fixes `.beads/.gitignore` [cmd/bd/doctor/gitignore.go:226-229]().
2.  **Lock Files:** Clears stale runtime locks [cmd/bd/doctor_fix.go:216]().
3.  **Circuit Breaker:** Resets backend circuit breakers [cmd/bd/doctor_fix.go:217]().
4.  **Database Integrity:** Repairs orphaned dependencies via `OrphanedDependencies` [cmd/bd/doctor/fix/validation.go:23]() and recomputes blocked states [cmd/bd/doctor_fix.go:221-222]().

### Fix Implementation Example: Gitignore Repair

The fix for an outdated `.beads/.gitignore` appends missing required patterns while preserving local additions [cmd/bd/doctor/gitignore.go:177-227]().

Title: "Gitignore Fix Data Flow"
```mermaid
sequenceDiagram
    participant D as "doctorCmd"
    participant G as "CheckGitignore()"
    participant FS as "FileSystem"
    D->>G: "EnsureGitignoreForBeadsDir()"
    G->>FS: "os.ReadFile(.beads/.gitignore)"
    alt Outdated Patterns
        G->>FS: "os.WriteFile(Append Missing Patterns)"
    end
    alt Insecure Permissions
        G->>FS: "os.Chmod(0600)"
    end
    G-->>D: "Return status"
```

Sources: [cmd/bd/doctor_fix.go:56-201](), [cmd/bd/doctor/gitignore.go:177-229]().

## Agent-Facing Diagnostics

When run with `--agent`, `bd doctor` outputs structured diagnostics designed for AI agent consumption [cmd/bd/doctor.go:144-156]().

Instead of simple pass/fail messages, agent mode provides:
- **Observed State:** What the system actually looks like [cmd/bd/doctor.go:147]().
- **Expected State:** What it should look like [cmd/bd/doctor.go:148]().
- **Explanation:** Full prose context about the issue [cmd/bd/doctor.go:149]().
- **Commands:** Exact remediation commands to run [cmd/bd/doctor.go:150]().
- **Source Files:** Pointers to the codebase for investigation [cmd/bd/doctor.go:151]().

Sources: [cmd/bd/doctor.go:144-156]().

## System to Code Entity Mapping

Title: "Diagnostic Subsystem Code Mapping"
```mermaid
graph TD
    subgraph "CLI Entry"
        DoctorCmd["doctorCmd"] --> RunDiag["runDiagnostics()"]
    end

    subgraph "Check Functions"
        RunDiag --> CheckGit["CheckGitHooks()"]
        RunDiag --> CheckIgnore["CheckGitignore()"]
        RunDiag --> CheckDolt["RunDoltHealthChecks()"]
        RunDiag --> CheckCycles["CheckDependencyCycles()"]
        RunDiag --> CheckPerf["RunDoltPerformanceDiagnostics()"]
    end

    subgraph "Remediation Engine"
        RunDiag --> ApplyFixes["applyFixes()"]
        ApplyFixes --> OrderFixes["orderDoctorFixes()"]
        OrderFixes --> EnsureIgnore["EnsureGitignoreForBeadsDir()"]
        OrderFixes --> FixOrphan["fix.OrphanedDependencies()"]
    end

    subgraph "Runtime Protection"
        CheckDolt --> Conn["openDoltConn()"]
        Conn --> Breaker["circuitBreaker"]
        RunDiag --> Timeout["hookTimeoutSeconds"]
    end
```

Sources: [cmd/bd/doctor.go:68-164](), [cmd/bd/doctor_fix.go:19-240](), [cmd/bd/doctor/gitignore.go:141-229](), [cmd/bd/doctor/database.go:60-65](), [cmd/bd/doctor/git.go:43-191](), [internal/storage/dolt/circuit.go:82]().

---

# Page: Migration and Data Recovery

# Migration and Data Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/bd/backup.go](cmd/bd/backup.go)
- [cmd/bd/backup_auto.go](cmd/bd/backup_auto.go)
- [cmd/bd/backup_auto_test.go](cmd/bd/backup_auto_test.go)
- [cmd/bd/backup_dolt.go](cmd/bd/backup_dolt.go)
- [cmd/bd/backup_dolt_test.go](cmd/bd/backup_dolt_test.go)
- [cmd/bd/backup_export.go](cmd/bd/backup_export.go)
- [cmd/bd/backup_restore.go](cmd/bd/backup_restore.go)
- [cmd/bd/backup_restore_test.go](cmd/bd/backup_restore_test.go)
- [cmd/bd/backup_status_test.go](cmd/bd/backup_status_test.go)
- [cmd/bd/backup_test.go](cmd/bd/backup_test.go)
- [cmd/bd/config_get_backup_enabled_embedded_test.go](cmd/bd/config_get_backup_enabled_embedded_test.go)
- [cmd/bd/config_get_backup_enabled_test.go](cmd/bd/config_get_backup_enabled_test.go)
- [cmd/bd/conflicts_test.go](cmd/bd/conflicts_test.go)
- [cmd/bd/context_cmd_test.go](cmd/bd/context_cmd_test.go)
- [cmd/bd/doctor/fresh_clone_server.go](cmd/bd/doctor/fresh_clone_server.go)
- [cmd/bd/doctor/fresh_clone_server_test.go](cmd/bd/doctor/fresh_clone_server_test.go)
- [cmd/bd/doctor/git_hygiene_test.go](cmd/bd/doctor/git_hygiene_test.go)
- [cmd/bd/doctor/legacy.go](cmd/bd/doctor/legacy.go)
- [cmd/bd/doctor/legacy_test.go](cmd/bd/doctor/legacy_test.go)
- [cmd/bd/doctor/migration_skew.go](cmd/bd/doctor/migration_skew.go)
- [cmd/bd/doctor/migration_skew_dolt_test.go](cmd/bd/doctor/migration_skew_dolt_test.go)
- [cmd/bd/doctor/migration_skew_embedded_test.go](cmd/bd/doctor/migration_skew_embedded_test.go)
- [cmd/bd/doctor/migration_skew_test.go](cmd/bd/doctor/migration_skew_test.go)
- [cmd/bd/doctor_migrate_fix_test.go](cmd/bd/doctor_migrate_fix_test.go)
- [cmd/bd/doctor_repair_chaos_test.go](cmd/bd/doctor_repair_chaos_test.go)
- [cmd/bd/doctor_repair_test.go](cmd/bd/doctor_repair_test.go)
- [cmd/bd/edit.go](cmd/bd/edit.go)
- [cmd/bd/init_guard.go](cmd/bd/init_guard.go)
- [cmd/bd/init_guard_test.go](cmd/bd/init_guard_test.go)
- [cmd/bd/migrate.go](cmd/bd/migrate.go)
- [cmd/bd/migrate_embedded_test.go](cmd/bd/migrate_embedded_test.go)
- [cmd/bd/migrate_test.go](cmd/bd/migrate_test.go)
- [cmd/bd/remote_migrate_gate.go](cmd/bd/remote_migrate_gate.go)
- [internal/storage/directory_size.go](internal/storage/directory_size.go)
- [internal/storage/directory_size_test.go](internal/storage/directory_size_test.go)
- [internal/storage/dolt/active_database_size_test.go](internal/storage/dolt/active_database_size_test.go)
- [internal/storage/dolt/connection_pool_test.go](internal/storage/dolt/connection_pool_test.go)
- [internal/storage/dolt/dolt_sql_large_script_test.go](internal/storage/dolt/dolt_sql_large_script_test.go)
- [internal/storage/dolt/federation_pull_settle_test.go](internal/storage/dolt/federation_pull_settle_test.go)
- [internal/storage/dolt/issues_conflict_test.go](internal/storage/dolt/issues_conflict_test.go)
- [internal/storage/dolt/post_migration_pool_heal_integration_test.go](internal/storage/dolt/post_migration_pool_heal_integration_test.go)
- [internal/storage/dolt/pull_branch_tracking_integration_test.go](internal/storage/dolt/pull_branch_tracking_integration_test.go)
- [internal/storage/dolt/pull_branch_tracking_test.go](internal/storage/dolt/pull_branch_tracking_test.go)
- [internal/storage/dolt/pull_conflict_test.go](internal/storage/dolt/pull_conflict_test.go)
- [internal/storage/dolt/remote_migrate_gate_test.go](internal/storage/dolt/remote_migrate_gate_test.go)
- [internal/storage/dolt/schema_cli_parity_integration_test.go](internal/storage/dolt/schema_cli_parity_integration_test.go)
- [internal/storage/dolt/smart_remote_migrate_gate_test.go](internal/storage/dolt/smart_remote_migrate_gate_test.go)
- [internal/storage/dolt/transaction_borrow_test.go](internal/storage/dolt/transaction_borrow_test.go)
- [internal/storage/embeddeddolt/active_database_size_test.go](internal/storage/embeddeddolt/active_database_size_test.go)
- [internal/storage/embeddeddolt/pull_settle_test.go](internal/storage/embeddeddolt/pull_settle_test.go)
- [internal/storage/embeddeddolt/remote_migrate_gate_test.go](internal/storage/embeddeddolt/remote_migrate_gate_test.go)
- [internal/storage/issueops/row_lock_guard_test.go](internal/storage/issueops/row_lock_guard_test.go)
- [internal/storage/schema/cli_migrations.go](internal/storage/schema/cli_migrations.go)
- [internal/storage/schema/cli_prepared_ddl.go](internal/storage/schema/cli_prepared_ddl.go)
- [internal/storage/schema/cli_prepared_ddl_test.go](internal/storage/schema/cli_prepared_ddl_test.go)
- [internal/storage/schema/content_skew.go](internal/storage/schema/content_skew.go)
- [internal/storage/schema/content_skew_test.go](internal/storage/schema/content_skew_test.go)
- [internal/storage/schema/migration_content_hashes.go](internal/storage/schema/migration_content_hashes.go)
- [internal/storage/schema/remote_migrate_gate.go](internal/storage/schema/remote_migrate_gate.go)
- [internal/storage/schema/remote_migrate_gate_test.go](internal/storage/schema/remote_migrate_gate_test.go)
- [internal/storage/schema/smart_remote_migrate_gate.go](internal/storage/schema/smart_remote_migrate_gate.go)
- [internal/storage/schema/smart_remote_migrate_gate_test.go](internal/storage/schema/smart_remote_migrate_gate_test.go)
- [internal/storage/versioncontrolops/automerge.go](internal/storage/versioncontrolops/automerge.go)
- [internal/storage/versioncontrolops/automerge_test.go](internal/storage/versioncontrolops/automerge_test.go)
- [internal/storage/versioncontrolops/backup.go](internal/storage/versioncontrolops/backup.go)
- [internal/storage/versioncontrolops/backup_test.go](internal/storage/versioncontrolops/backup_test.go)
- [internal/storage/versioncontrolops/conflicts.go](internal/storage/versioncontrolops/conflicts.go)
- [internal/storage/versioncontrolops/conflicts_test.go](internal/storage/versioncontrolops/conflicts_test.go)
- [internal/storage/versioncontrolops/fastforward.go](internal/storage/versioncontrolops/fastforward.go)
- [internal/storage/versioncontrolops/fastforward_test.go](internal/storage/versioncontrolops/fastforward_test.go)
- [internal/storage/versioncontrolops/mergesettle.go](internal/storage/versioncontrolops/mergesettle.go)
- [release-gates/be-krza3-schema-parity-pool-heal-gate.md](release-gates/be-krza3-schema-parity-pool-heal-gate.md)
- [release-gates/be-yjp4z-viper-singleton-test-isolation-gate.md](release-gates/be-yjp4z-viper-singleton-test-isolation-gate.md)
- [scripts/check-migration-hygiene.sh](scripts/check-migration-hygiene.sh)

</details>



This page details the technical implementation of database schema and metadata migrations, remote migration safety gates, Dolt-native backup and restore pipelines, merge conflict resolution, and initialization safety mechanisms in Beads (`bd`).

---

## 1. Database Schema and Metadata Migration

The `bd migrate` command manages versioning and metadata updates for the Dolt backend, evolving the database schema to match the requirements of the running CLI binary [cmd/bd/migrate.go:19-23]().

### 1.1 Implementation Flow

When `bd migrate` executes without subcommands, it invokes `handleDoltMetadataUpdate` [cmd/bd/migrate.go:106-110](). The core execution flow involves:

1.  **Store Retrieval**: Obtains the active storage backend interface via `getStore()` [cmd/bd/migrate.go:112-122]().
2.  **Metadata Inspection**: Reads key metadata records from the Dolt storage layer:
    -   `bd_version`: The binary version recorded when the database was last updated.
    -   `repo_id`: Unique identifier assigned to the repository.
    -   `clone_id`: Unique identifier for the local clone [cmd/bd/migrate.go:124-126]().
3.  **Version Validation**: Compares current metadata against the binary's `Version` constant [cmd/bd/migrate.go:128-130]().
4.  **Issue Prefix Detection**: If the `issue_prefix` configuration key is missing, it heuristically detects the prefix from existing issues using `utils.ExtractIssuePrefix` [cmd/bd/migrate.go:183-198]().
5.  **Metadata Persistence**: Updates `bd_version` to the current binary version and populates missing identifiers [cmd/bd/migrate.go:200-212]().

### Migration Logic Flow Diagram

```mermaid
graph TD
    subgraph "CLI Space"
        A["migrateCmd [cmd/bd/migrate.go:19]"]
        B["handleDoltMetadataUpdate [cmd/bd/migrate.go:106]"]
    end

    subgraph "Code Entity Space"
        C["getStore() [cmd/bd/migrate.go:112]"]
        D["store.GetLocalMetadata() [cmd/bd/migrate.go:124]"]
        E["utils.ExtractIssuePrefix() [cmd/bd/migrate.go:187]"]
        F["store.SetLocalMetadata() [cmd/bd/migrate.go:200]"]
    end

    A --> B
    B --> C
    B --> D
    B --> E
    B --> F
```

Sources: [cmd/bd/migrate.go:19-212]()

---

## 2. Schema Skew, Forward Drift, and Remote Migration Gates

Beads strictly monitors database schema versions to prevent executing queries against incompatible or out-of-sync database layouts.

### 2.1 Schema Skew Guards

-   **Forward Drift**: Returned when the database schema version is ahead of the binary's known version, preventing older CLI binaries from corrupting newer schemas.
-   **Remote Migration Gate**: On a remote-backed database with pending schema migrations, `bd` refuses to migrate in-place [cmd/bd/migrate.go:37-39](). Independent migrations across multiple clones would fork the schema, causing `bd dolt pull` merge failures. Operators must confirm single-migrator status using `--force` or set the environment variable `BD_ALLOW_REMOTE_MIGRATE=1` [cmd/bd/migrate.go:40-42](). The `RemoteMigrateGateError` struct [internal/storage/schema/remote_migrate_gate.go:36-83]() provides detailed information about the migration state, including the current and latest versions, pending migrations, and the decision made by the smart gate (e.g., "adopt", "adopt-ff", "fork-skew") [internal/storage/schema/remote_migrate_gate.go:122-134]().
-   **Dirty Table Guard**: Prevents schema application if critical tables (such as `dependencies`) contain uncommitted local modifications.

Sources: [cmd/bd/migrate.go:37-43](), [internal/storage/schema/remote_migrate_gate.go:36-134]()

---

## 3. Dolt-Native Backup and Data Recovery

Beads supports high-fidelity **Dolt-native backups** that preserve full commit history, branches, working sets, and metadata.

### 3.1 Backup Export Pipeline

The `runBackupExport` function manages database backups [cmd/bd/backup_export.go:127-185]():
-   **Change Detection**: Compares the current Dolt commit hash with the watermark stored in `backup_state.json` [cmd/bd/backup_export.go:140-147]().
-   **Storage Interface**: Delegates to the `BackupStore` interface's `BackupDatabase()` method [cmd/bd/backup_export.go:150-155]().
-   **Atomic Operations**: Utilizes `atomicWriteFile` [cmd/bd/backup_export.go:96-123]() to perform crash-safe writes to state files via temporary file staging and atomic renaming.

### 3.2 Restore Pipeline

The `bd backup restore` command restores a database snapshot [cmd/bd/backup_restore.go:17-74]():
-   **Force Overwriting**: The `--force` flag permits overwriting an existing database instance [cmd/bd/backup_restore.go:77-77]().
-   **Project ID Synchronization**: `syncProjectIDFromDB()` updates local workspace metadata (`metadata.json`) to match the restored database's `_project_id`, preventing session identity mismatches [cmd/bd/backup_restore.go:137-159]().
-   **Remote Registration**: Registers the restore path as the default backup remote [cmd/bd/backup_restore.go:121-133]().

### Backup & Restore Architecture Diagram

```mermaid
graph LR
    subgraph "Backup Logic"
        A["runBackupExport() [cmd/bd/backup_export.go:127]"]
        B["store.GetCurrentCommit() [cmd/bd/backup_export.go:140]"]
        C["BackupStore.BackupDatabase() [cmd/bd/backup_export.go:155]"]
    end

    subgraph "Restore Logic"
        D["runBackupRestore() [cmd/bd/backup_restore.go:82]"]
        E["BackupStore.RestoreDatabase() [cmd/bd/backup_restore.go:92]"]
        F["syncProjectIDFromDB() [cmd/bd/backup_restore.go:137]"]
    end

    A --> B
    B --> C
    D --> E
    E --> F
```

Sources: [cmd/bd/backup_export.go:96-185](), [cmd/bd/backup_restore.go:17-159]()

---

## 4. Dolt Merge Conflict Resolution and Pull Strategies

When syncing or pulling changes from remotes or peer repositories, conflicting edits can occur in the underlying Dolt tables.

### 4.1 Pull with Strategy

The version control subsystem provides robust pull operations via `PullWithStrategy`:
-   **Fetch Phase**: Fetches upstream refs securely with environment variable safeguards [internal/storage/versioncontrolops/remotes.go:118-128]().
-   **Merge & Settle**: Invokes `MergeAndSettleWithStrategy`, which applies automatic resolution logic or honors operator escape-hatch strategies (`"ours"` or `"theirs"`) when conflict auto-resolution declines occur [internal/storage/versioncontrolops/remotes.go:130-134]().

### 4.2 Merge Conflict Settlement

The `MergeAndSettle` and `SettleMerge` functions [internal/storage/versioncontrolops/mergesettle.go:48-78]() are central to handling Dolt merge conflicts. They are designed to work in both server-mode (within an explicit `*sql.Tx`) and embedded mode (on a pinned autocommit connection).

The process involves:
1.  **Session Flags**: Setting `@@dolt_allow_commit_conflicts = 1` and `@@dolt_force_transaction_commit = 1` to allow conflicted merges to land in the working set for subsequent repair [internal/storage/versioncontrolops/mergesettle.go:65-70]().
2.  **Dolt Merge**: Executing `CALL DOLT_MERGE(?)` [internal/storage/versioncontrolops/mergesettle.go:72-77]().
3.  **Auto-Resolution**: `TryAutoResolveMergeConflicts` attempts to resolve safe conflict classes automatically. This includes:
    -   Metadata conflicts (GH#2466).
    -   Audit-only dependency edges (GH#4259).
    -   `schema_migrations` vintage rows (bd-6dnrw.29).
    -   Convergent `kv.memory.*` config rows (GH#2474).
4.  **FK Cascade Repair**: Repairs foreign key cascade violations (bd-6dnrw.4).
5.  **Conflict Reporting**: If conflicts remain after auto-resolution, a `MergeConflictsError` [internal/storage/versioncontrolops/mergesettle.go:87-104]() is returned, indicating that operator intervention is required. The merge is aborted, and the working set is restored to its pre-merge state.
6.  **Strategy Override**: `MergeAndSettleWithStrategy` allows specifying an `"ours"` or `"theirs"` strategy to resolve conflicts that `TryAutoResolveMergeConflicts` would otherwise decline, preventing an abort [internal/storage/versioncontrolops/mergesettle.go:59-62]().

### Merge Conflict Resolution Flow Diagram

```mermaid
graph TD
    A[Start Merge] --> B{Set Dolt Session Flags};
    B --> C[CALL DOLT_MERGE(?)];
    C --> D{Merge Error?};
    D -- No --> E[SettleMerge(mergeErr=nil)];
    D -- Yes --> E[SettleMerge(mergeErr)];
    E --> F{TryAutoResolveMergeConflicts()};
    F -- Resolved --> G{Repair FK Violations};
    F -- Unresolved --> H{Strategy Specified?};
    H -- Yes (ours/theirs) --> I[Apply Strategy Resolution];
    H -- No --> J[Abort Merge & Restore Working Set];
    J --> K[Return MergeConflictsError];
    G --> L[Commit Changes];
    I --> L;
    L --> M[End Merge];
```

Sources: [internal/storage/versioncontrolops/mergesettle.go:48-136]()

---

## 5. Initialization Safety, Fresh Clones, and Broken Migration Repair

Workspace initialization includes guards to prevent accidental data destruction and properly handle cloned repositories where storage directories are gitignored.

### 5.1 Fresh Clone Bootstrap

-   **Metadata Presence**: On a fresh clone, `metadata.json` is tracked by Git, but the `dolt/` database directory is gitignored. Initialization guards recognize this state, allowing `bd init` or `bd bootstrap` to safely reconstruct the local database from a remote URL [cmd/bd/init_guard_test.go:144-181]().
-   **Path Validation**: `BootstrapFromRemoteWithDB` validates database names to prevent directory traversal attacks or accidental deletion of pre-existing repositories during cleanup [internal/storage/dolt/bootstrap.go:48-92]().

### 5.2 Legacy Migration Detection

The `bd doctor` command includes checks for legacy configurations and usage patterns that might indicate a need for migration or optimization:
-   **Legacy Beads Slash Commands**: `CheckLegacyBeadsSlashCommands` detects old `/beads:*` slash commands in agent documentation (e.g., `AGENTS.md`, `CLAUDE.md`). It warns users about their token inefficiency and recommends migrating to `bd prime` hooks [cmd/bd/doctor/legacy.go:40-89]().
-   **Legacy MCP Tool References**: `CheckLegacyMCPToolReferences` identifies direct references to MCP tool names (e.g., `mcp__beads_beads__list`) in documentation. It suggests replacing these with standard CLI commands and leveraging `bd prime` hooks for better token efficiency [cmd/bd/doctor/legacy.go:97-151]().

These checks help users transition from older, less efficient AI agent integration methods to the current recommended patterns, improving performance and reducing token consumption.

Sources: [cmd/bd/init_guard_test.go:144-181](), [internal/storage/dolt/bootstrap.go:34-92](), [cmd/bd/doctor/legacy.go:40-151]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agent/workflows/resolve-beads-conflict.md](.agent/workflows/resolve-beads-conflict.md)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [AGENTS.md](AGENTS.md)
- [AGENT_INSTRUCTIONS.md](AGENT_INSTRUCTIONS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [PR_MAINTAINER_GUIDELINES.md](PR_MAINTAINER_GUIDELINES.md)
- [README.md](README.md)
- [cmd/bd/create.go](cmd/bd/create.go)
- [cmd/bd/export_obsidian.go](cmd/bd/export_obsidian.go)
- [cmd/bd/list.go](cmd/bd/list.go)
- [cmd/bd/onboard.go](cmd/bd/onboard.go)
- [cmd/bd/onboard_test.go](cmd/bd/onboard_test.go)
- [cmd/bd/ready.go](cmd/bd/ready.go)
- [cmd/bd/show.go](cmd/bd/show.go)
- [cmd/bd/show_current_test.go](cmd/bd/show_current_test.go)
- [cmd/bd/show_proxied_server.go](cmd/bd/show_proxied_server.go)
- [internal/storage/dolt/config.go](internal/storage/dolt/config.go)
- [internal/storage/dolt/dependencies.go](internal/storage/dolt/dependencies.go)
- [internal/storage/dolt/dolt_test.go](internal/storage/dolt/dolt_test.go)
- [internal/storage/dolt/ephemeral_routing.go](internal/storage/dolt/ephemeral_routing.go)
- [internal/storage/dolt/events.go](internal/storage/dolt/events.go)
- [internal/storage/dolt/issues.go](internal/storage/dolt/issues.go)
- [internal/storage/dolt/labels.go](internal/storage/dolt/labels.go)
- [internal/storage/dolt/queries.go](internal/storage/dolt/queries.go)
- [internal/storage/dolt/rename.go](internal/storage/dolt/rename.go)
- [internal/storage/dolt/rename_test.go](internal/storage/dolt/rename_test.go)
- [internal/storage/dolt/schema.go](internal/storage/dolt/schema.go)
- [internal/storage/dolt/schema_parity_test.go](internal/storage/dolt/schema_parity_test.go)
- [internal/storage/dolt/transaction.go](internal/storage/dolt/transaction.go)
- [internal/storage/dolt/wisps.go](internal/storage/dolt/wisps.go)
- [internal/storage/embeddeddolt/transaction.go](internal/storage/embeddeddolt/transaction.go)
- [internal/types/types.go](internal/types/types.go)
- [internal/types/types_test.go](internal/types/types_test.go)
- [internal/ui/styles.go](internal/ui/styles.go)
- [internal/ui/styles_test.go](internal/ui/styles_test.go)
- [internal/validation/bead.go](internal/validation/bead.go)
- [internal/validation/bead_test.go](internal/validation/bead_test.go)

</details>



This page provides technical definitions for codebase-specific terms, domain concepts, and architectural jargon used within the Beads (`bd`) project. It serves as a bridge between high-level documentation and the underlying Go implementation.

## Purpose and Scope
The glossary documents the canonical vocabulary used across the Beads codebase, CLI, and documentation. It maps natural-language architectural concepts directly to Go structs, interface contracts, tables, and command entry points.

---

## Core Concepts

### Bead (Issue)
The fundamental unit of work or data in the system. While often referred to as an "issue" in the CLI, the underlying data structure is the `Issue` struct. Beads are identified by a unique hash-based ID (e.g., `bd-a1b2`) to prevent merge collisions and are stored in a Dolt-powered versioned database.
*   **Implementation:** `Issue` struct in [internal/types/types.go:19-142]().
*   **Data Flow:** Created via `bd create` [cmd/bd/create.go:46-54](), stored in the `issues` table in Dolt.
*   **Content Consistency:** Uses a `ContentHash` field [internal/types/types.go:22-22]() to ensure identical content produces identical hashes across all clones.
Sources: [internal/types/types.go:19-142](), [cmd/bd/create.go:46-54](), [README.md:61-68]()

### Molecule (Mol)
A collection of related Beads, often representing a higher-level work unit like a feature, a sprint, or a swarm of agents. Molecules can be "poured" from templates or "bonded" from existing beads. They support hierarchical IDs for epics (e.g., `bd-a3f8.1`).
*   **Key Types:** `swarm`, `patrol`, `work`.
*   **Implementation:** Managed via the molecules package and `bd mol` subcommands. The `IssueType` or molecule-specific routing fields classify the molecule type [internal/types/types.go:35-35]().
Sources: [internal/types/types.go:35-35](), [README.md:81-88](), [cmd/bd/create.go:169-170]()

### Wisp (Ephemeral Bead)
A lightweight, ephemeral Bead that is typically not synced via Git. Wisps are used for high-frequency updates like heartbeats, pings, or agent state transitions that do not require long-term persistence in the main history.
*   **Implementation:** Controlled by the `Ephemeral` and `NoHistory` fields in the `Issue` struct [internal/types/types.go:39-40](). Wisps route to the `wisps` table instead of `issues` [internal/storage/dolt/issues.go:37-40]().
*   **Storage:** Stored in separate `dolt_ignored` tables (e.g., `wisps`, `wisp_labels`, `wisp_dependencies`) [internal/storage/dolt/wisps.go:15-19]().
Sources: [internal/types/types.go:39-40](), [internal/storage/dolt/issues.go:37-40](), [internal/storage/dolt/wisps.go:15-19]()

### Formula
A declarative template (usually YAML) used to generate Molecules. Formulas define steps, advice, and dependencies that are "cooked" into live Beads.
*   **Implementation:** Handled by the internal formula execution engine and `bd cook`.
Sources: [README.md:40-41]()

---

## Architectural Terms

### Dolt Storage Backend
The primary storage implementation for Beads. It uses [Dolt](https://github.com/dolthub/dolt), a MySQL-compatible database with Git-like versioning capabilities (branch, merge, push, pull).
*   **Implementation:** Managed via the `internal/storage/dolt` package [internal/storage/dolt/queries.go:1-14]().
*   **Role:** Manages SQL connections, transactions, schema migrations, and version control operations.
Sources: [README.md:127-140](), [internal/storage/dolt/queries.go:1-14]()

### Storage Modes
Beads supports two primary ways of interacting with the Dolt backend:
*   **Embedded Mode (Default):** Dolt runs in-process. No external server is needed. Data lives locally in `.beads/embeddeddolt/`.
*   **Server Mode:** Connects to an external `dolt sql-server`. This is required for multiple concurrent writers.
Sources: [README.md:129-136]()

### Work Leases
A mechanism for reclaiming work from dead agents. Claims carry a lease with a TTL; agents must provide a heartbeat to keep the claim.
*   **Implementation:** `LeaseExpiresAt` [internal/types/types.go:62-62]() and `HeartbeatAt` [internal/types/types.go:63-63]() fields in the `Issue` struct.
*   **Replica Awareness:** The `LeaseGrantedNode` [internal/types/types.go:64-72]() prevents one replica from prematurely reverting a lease granted by another.
Sources: [internal/types/types.go:56-72]()

### Sync Federation
The `bd sync` command implements a federation loop: pull -> conflict check -> recompute blockers -> push. It handles distributed peer-to-peer workspace routing.
Sources: [README.md:24-25]()

---

## Technical Mapping: Natural Language to Code

The following diagrams illustrate how domain concepts map to specific entities in the Go codebase.

### Diagram 1: Data Model Mapping
This diagram bridges the conceptual "Bead" and "Wisp" to the actual Go types and storage tables.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        N1["Issue / Task"] --> N2["struct types.Issue"]
        N3["Epic (Hierarchical)"] --> N2
        N4["Wisp (Ephemeral)"] --> N2
    end

    subgraph "Code_Entity_Space"
        C1["struct types.Issue"]
        C2["struct types.Dependency"]
    end

    subgraph "Database_Space_Dolt"
        D1["table 'issues'"]
        D2["table 'dependencies'"]
        D3["table 'wisps'"]
        D4["table 'wisp_dependencies'"]
    end

    C1 -->|"Default Storage"| D1
    C1 -->|"If Ephemeral=true or NoHistory"| D3
    C1 -->|"Dependencies slice"| C2
    C2 -->|"Regular Dependency"| D2
    C2 -->|"Wisp Dependency"| D4
```
Sources: [internal/types/types.go:19-142](), [internal/storage/dolt/issues.go:37-40](), [internal/storage/dolt/dependencies.go:40-43]()

### Diagram 2: CLI Command to Internal Action
This diagram maps core CLI commands to their implementation entry points and underlying storage handlers.

```mermaid
graph LR
    subgraph "CLI_Command_Space"
        CLI1["bd create"]
        CLI2["bd list"]
        CLI3["bd show"]
        CLI4["bd ready"]
    end

    subgraph "Implementation_Space"
        IMP1["cmd/bd/create.go:createCmd"]
        IMP2["cmd/bd/list.go:listCmd"]
        IMP3["cmd/bd/show.go:showCmd"]
        IMP4["cmd/bd/ready.go:readyCmd"]
    end

    subgraph "Logic_Operation_Space"
        LOG1["issueops.CreateIssueInTxWithResult"]
        LOG2["issueops.SearchIssuesWithCountsInTx"]
        LOG3["storage.IssueReader.Get"]
        LOG4["issueops.GetReadyWorkInTx"]
    end

    CLI1 --> IMP1 --> LOG1
    CLI2 --> IMP2 --> LOG2
    CLI3 --> IMP3 --> LOG3
    CLI4 --> IMP4 --> LOG4
```
Sources: [cmd/bd/create.go:46-54](), [cmd/bd/list.go:153-180](), [cmd/bd/show.go:29-37](), [cmd/bd/ready.go:20-42]()

---

## Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Actor** | The entity (human or agent) performing an action, tracked in audit logs. | [internal/types/types.go:49-49]() |
| **Owner** | The human responsible for a Bead, typically derived from Git author email. | [internal/types/types.go:44-44]() |
| **Claim** | Atomically setting an `Assignee` and changing status to `in_progress`. | [README.md:75-75](), [internal/types/types.go:43-43]() |
| **Compaction** | Semantic "memory decay" that summarizes old closed tasks to save context window. | [internal/types/types.go:112-116](), [README.md:65-65]() |
| **Row Version** | Opaque optimistic-concurrency token used for CAS (Compare-And-Swap) updates. | [internal/types/types.go:96-96]() |
| **Lease** | A time-limited claim on an issue to prevent zombie `in_progress` tasks. | [internal/types/types.go:62-72]() |
| **Content Hash** | SHA256 hash of canonical issue content ensuring deterministic cross-clone identity. | [internal/types/types.go:22-22]() |
| **Wisp Type** | Classification string indicating ephemerality or infra-level usage. | [internal/storage/dolt/issues.go:37-40]() |
| **`bd init`** | Command to initialize a Beads workspace in a project directory. | [README.md:33-33]() |
| **`bd prime`** | Command for agents to get workflow context and command guidance. | [README.md:78-78]() |
| **`bd ready`** | Command to list issues that are open and have no active blockers. | [README.md:73-73](), [cmd/bd/ready.go:20-42]() |
| **`bd show`** | Command to display detailed information about one or more issues. | [README.md:76-76](), [cmd/bd/show.go:29-37]() |
| **`bd update --claim`** | Command to atomically claim a ready task, setting assignee and status. | [README.md:75-75]() |
| **`bd close`** | Command to mark an issue as closed. | [README.md:23-23]() |
| **`bd dep add`** | Command to add a dependency between issues. | [README.md:74-74]() |
| **`bd remember`** | Command to store persistent project memory for `bd prime`. | [README.md:79-79]() |
| **`AGENTS.md`** | Markdown file providing instructions and guidance for AI agents. | [README.md:33-41](), [AGENTS.md:1-290]() |
| **`--stealth` mode** | `bd init` option to use Beads locally without committing files to the main repo. | [README.md:89-89]() |
| **`--contributor` mode** | `bd init` option for contributors to route planning issues to a separate repo. | [README.md:93-94]() |
| **`issueops`** | Internal package providing core issue operations logic, often transaction-scoped. | [internal/storage/dolt/queries.go:17-18]() |
| **`withReadTx`** | Internal DoltStore method to execute a function within a read-only SQL transaction. | [internal/storage/dolt/queries.go:20-24]() |
| **`withCircuitWrite`** | Internal DoltStore method to execute a function within a write transaction, respecting circuit breaker state. | [internal/storage/dolt/issues.go:23-26]() |
| **`doltAddAndCommit`** | Internal DoltStore method to stage specified tables and commit changes to Dolt. | [internal/storage/dolt/issues.go:59-62]() |
| **`doltTransaction`** | Internal struct implementing `storage.Transaction` for Dolt, managing regular and ignored transactions. | [internal/storage/dolt/transaction.go:23-43]() |
| **`isCrossPrefixDep`** | Function to check if two issue IDs belong to different prefixes (different rigs). | [internal/storage/dolt/dependencies.go:14-17]() |
| **`dolt_ignored` tables** | Dolt tables (e.g., `wisps`, `wisp_labels`) whose changes are not tracked by Dolt's version control. | [internal/storage/dolt/wisps.go:15-19]() |

Sources: [internal/types/types.go:1-142](), [README.md:1-140](), [internal/storage/dolt/issues.go:37-40](), [cmd/bd/create.go:46-54](), [cmd/bd/list.go:153-180](), [cmd/bd/show.go:29-37](), [cmd/bd/ready.go:20-42](), [AGENTS.md:1-290](), [internal/storage/dolt/queries.go:17-18](), [internal/storage/dolt/queries.go:20-24](), [internal/storage/dolt/issues.go:23-26](), [internal/storage/dolt/issues.go:59-62](), [internal/storage/dolt/transaction.go:23-43](), [internal/storage/dolt/dependencies.go:14-17](), [internal/storage/dolt/wisps.go:15-19]()