# Page: Gas Town Overview

# Gas Town Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.beads/backup/backup_state.json](.beads/backup/backup_state.json)
- [.beads/backup/comments.jsonl](.beads/backup/comments.jsonl)
- [.beads/backup/config.jsonl](.beads/backup/config.jsonl)
- [.beads/backup/dependencies.jsonl](.beads/backup/dependencies.jsonl)
- [.beads/backup/events.jsonl](.beads/backup/events.jsonl)
- [.beads/backup/issues.jsonl](.beads/backup/issues.jsonl)
- [.beads/backup/labels.jsonl](.beads/backup/labels.jsonl)
- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [Dockerfile.e2e](Dockerfile.e2e)
- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [docker-entrypoint.sh](docker-entrypoint.sh)
- [docs/INSTALLING.md](docs/INSTALLING.md)
- [docs/WASTELAND.md](docs/WASTELAND.md)
- [docs/guides/mvgt-integration.md](docs/guides/mvgt-integration.md)
- [docs/phase4-minimum-fix-acceptance.md](docs/phase4-minimum-fix-acceptance.md)
- [docs/reference.md](docs/reference.md)
- [docs/release/dolt-2.0.7-audit.md](docs/release/dolt-2.0.7-audit.md)
- [internal/checkpoint/checkpoint_test.go](internal/checkpoint/checkpoint_test.go)
- [internal/cmd/beads_version.go](internal/cmd/beads_version.go)
- [internal/cmd/quota.go](internal/cmd/quota.go)
- [internal/cmd/root.go](internal/cmd/root.go)
- [internal/cmd/root_test.go](internal/cmd/root_test.go)
- [internal/connection/address.go](internal/connection/address.go)
- [internal/connection/address_test.go](internal/connection/address_test.go)
- [internal/constants/constants.go](internal/constants/constants.go)
- [internal/deps/dolt.go](internal/deps/dolt.go)
- [internal/deps/dolt_test.go](internal/deps/dolt_test.go)
- [internal/keepalive/keepalive.go](internal/keepalive/keepalive.go)
- [internal/keepalive/keepalive_test.go](internal/keepalive/keepalive_test.go)
- [internal/lock/lock_test.go](internal/lock/lock_test.go)
- [internal/quota/keychain.go](internal/quota/keychain.go)
- [internal/quota/keychain_stub.go](internal/quota/keychain_stub.go)
- [internal/quota/keychain_test.go](internal/quota/keychain_test.go)
- [internal/quota/rotate.go](internal/quota/rotate.go)
- [internal/quota/rotate_test.go](internal/quota/rotate_test.go)
- [internal/quota/scan.go](internal/quota/scan.go)
- [internal/quota/scan_test.go](internal/quota/scan_test.go)
- [internal/quota/state.go](internal/quota/state.go)
- [internal/quota/state_test.go](internal/quota/state_test.go)
- [plugins/dolt-snapshots/.gitignore](plugins/dolt-snapshots/.gitignore)
- [plugins/dolt-snapshots/go.mod](plugins/dolt-snapshots/go.mod)
- [plugins/dolt-snapshots/go.sum](plugins/dolt-snapshots/go.sum)
- [plugins/dolt-snapshots/main.go](plugins/dolt-snapshots/main.go)
- [plugins/dolt-snapshots/main_test.go](plugins/dolt-snapshots/main_test.go)

</details>



Gas Town is a workspace management and multi-agent orchestration system designed to coordinate AI coding agents (such as Claude Code, GitHub Copilot, and Gemini) across multiple projects with persistent work tracking. It provides a structured environment where agents have stable identities, persistent storage via git-backed hooks, and automated lifecycle management.

By treating work as structured data through the **Beads** ledger, Gas Town enables scaling from a single agent to dozens of concurrent workers while maintaining a complete audit trail of "who did what" across different repositories.

## System Architecture

Gas Town organizes work into a hierarchical structure starting from a central "Town" (the HQ) which manages multiple "Rigs" (project containers).

### High-Level Component Relationships

The following diagram illustrates how the logical concepts in Gas Town map to their respective code entities and physical directory structures.

**Gas Town Entity Mapping**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Town["Town (The Workspace)"]
        Rig["Rig (The Project)"]
        Polecat["Polecat (Worker Agent)"]
        Bead["Bead (Work Item)"]
    end

    subgraph "CodeEntitySpace"
        TownConfig["internal/config/TownConfig"]
        RigConfig["internal/config/RigConfig"]
        PolecatManager["internal/polecat/SessionManager"]
        BeadStore["internal/beads/Store"]
        
        Town --> TownConfig
        Rig --> RigConfig
        Polecat --> PolecatManager
        Bead --> BeadStore
    end

    subgraph "FilesystemSpace"
        HQ["~/gt/ (Town Root)"]
        RigDir["~/gt/my-project/"]
        PCatDir["~/gt/my-project/polecats/name/"]
        BeadsDir["~/gt/.beads/"]

        TownConfig -.-> HQ
        RigConfig -.-> RigDir
        PolecatManager -.-> PCatDir
        BeadStore -.-> BeadsDir
    end
```
**Sources:** [README.md:20-44](), [README.md:52-67](), [internal/constants/constants.go:110-137]()

## Key Subsystems

Gas Town's functionality is divided into several major subsystems that handle everything from process isolation to work dispatching.

### 1. Agent Lifecycle & Monitoring
Agents in Gas Town are categorized by their roles. The **Mayor** acts as the global coordinator [README.md:48-50](), while the **Deacon** provides background supervision [README.md:91](). Within each Rig, a **Witness** monitors individual **Polecats** (ephemeral workers) to detect stuck processes or crashes [README.md:90]().
*   **Polecats:** Use `tmux` for session persistence and `git worktree` for filesystem isolation. [README.md:64-67](), [internal/constants/constants.go:114-115]()
*   **Refinery:** A per-rig merge queue that validates and integrates completed work using a Bors-style bisecting queue. [README.md:94-97](), [docs/reference.md:66-84]()
*   For details, see [Agent Roles and Lifecycle](#3).

### 2. Work Dispatch (Sling & Beads)
Work is tracked via **Beads**, a git-backed issue tracking system. The `gt sling` command is the primary engine for dispatching a specific Bead (task) to a Rig, where a Polecat is spawned to execute the work. [README.md:76-80](), [docs/reference.md:7-26]()
*   **Convoys:** Groups of related Beads that can be launched and tracked as a single unit of work, featuring autonomous stall detection. [README.md:72-75]()
*   For details, see [Work Dispatch and Task Management](#4).

### 3. Formulas and Molecules
Complex, multi-step agent workflows are defined in **Formulas** (TOML/YAML). When a Formula is executed, it becomes a **Molecule**, which tracks the state of each individual step. [README.md:82-85](), [docs/reference.md:206-215]()
*   **Patrols:** Automated Formulas used by the Witness, Refinery, and Deacon to perform recurring health checks and maintenance. [README.md:86-93]()
*   For details, see [Formulas and Molecules](#5).

### 4. The Data Layer (Dolt & Git)
Gas Town uses **Dolt** (a Git-for-data SQL database) and standard Git worktrees to ensure that agent state is never lost. Even if an agent process crashes, its work-in-progress is preserved in "Hooks" (persistent git-backed storage). [README.md:68-71](), [docs/INSTALLING.md:13-14]()
*   **Wasteland:** A federated coordination network linking Gas Towns through DoltHub for cross-rig work discovery. [README.md:115-118]()
*   For details, see [Data Layer: Dolt and Beads Storage](#7).

## System Flow: From Task to Merge

The following diagram traces the path of a code change from its creation as a Bead to its final integration into the main branch.

**Task Execution Pipeline**
```mermaid
sequenceDiagram
    participant U as "User/Mayor"
    participant S as "gt sling"
    participant P as "Polecat (Agent)"
    participant R as "Refinery (Merge Queue)"
    participant G as "Git Repository"

    U->>S: "Dispatch Bead (gt-abc12)"
    S->>P: "Spawn Polecat in tmux session"
    Note over P: "internal/polecat"
    P->>P: "Perform Work (Claude/Copilot)"
    P->>G: "Commit to polecat branch"
    P->>U: "gt done"
    U->>R: "Add to Merge Queue"
    Note over R: "internal/refinery"
    R->>G: "Validate & Merge to main"
```
**Sources:** [README.md:94-97](), [docs/reference.md:127-147]()

## Getting Started

To begin using Gas Town, you must install the core binaries and initialize a workspace.

1.  **Prerequisites:** Go 1.25+, Git 2.25+, Dolt 2.0.7+, and Beads (bd) 0.55.4+. [README.md:123-134](), [docs/INSTALLING.md:9-15]()
2.  **Installation:** Use `brew install gastown` or `npm install -g @gastown/gt`. [README.md:138-140](), [docs/INSTALLING.md:85-87]()
3.  **Initialization:** Run `gt install ~/gt` to create your Town HQ. [docs/INSTALLING.md:115-116]()
4.  **Adding a Project:** Use `gt rig add <name> <url>` to bring a repository under Gas Town management. [README.md:58-59](), [docs/INSTALLING.md:129-130]()

For a detailed walkthrough, see [Getting Started: Installation and Setup](#1.1).

## Core Principles

Gas Town is built on the **ZFC** (Zero Friction Coordination), **GUPP** (Gas Town Universal Propulsion Principle), **NDI**, and **MEOW** (Monitor, Evaluate, Orchestrate, Work) principles. These govern how agents interact with the system, emphasizing discovery over tracking and ensuring that the human "Mayor" always has visibility into the swarm's activity. 

**GUPP** states: if you have work on your hook, you run it. This is enforced by a violation timeout (default 30 minutes). [internal/constants/constants.go:94-101]()

For an explanation of these principles and a complete list of terminology, see [Core Concepts and Terminology](#1.2).

---
**Sources:**
*   [README.md:1-120]()
*   [docs/reference.md:1-150]()
*   [docs/INSTALLING.md:1-175]()
*   [internal/constants/constants.go:110-165]()
*   [internal/cmd/root.go:43-80]()

---

# Page: Getting Started: Installation and Setup

# Getting Started: Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [Dockerfile.e2e](Dockerfile.e2e)
- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [docker-entrypoint.sh](docker-entrypoint.sh)
- [docs/INSTALLING.md](docs/INSTALLING.md)
- [docs/WASTELAND.md](docs/WASTELAND.md)
- [docs/guides/mvgt-integration.md](docs/guides/mvgt-integration.md)
- [docs/phase4-minimum-fix-acceptance.md](docs/phase4-minimum-fix-acceptance.md)
- [docs/reference.md](docs/reference.md)
- [docs/release/dolt-2.0.7-audit.md](docs/release/dolt-2.0.7-audit.md)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/beads/routes.go](internal/beads/routes.go)
- [internal/beads/routes_test.go](internal/beads/routes_test.go)
- [internal/cmd/beads_db_init_test.go](internal/cmd/beads_db_init_test.go)
- [internal/cmd/beads_routing_integration_test.go](internal/cmd/beads_routing_integration_test.go)
- [internal/cmd/handoff.go](internal/cmd/handoff.go)
- [internal/cmd/handoff_test.go](internal/cmd/handoff_test.go)
- [internal/cmd/hook_slot_integration_test.go](internal/cmd/hook_slot_integration_test.go)
- [internal/cmd/info.go](internal/cmd/info.go)
- [internal/cmd/install.go](internal/cmd/install.go)
- [internal/cmd/install_integration_test.go](internal/cmd/install_integration_test.go)
- [internal/cmd/rig_integration_test.go](internal/cmd/rig_integration_test.go)
- [internal/cmd/version.go](internal/cmd/version.go)
- [internal/deps/beads.go](internal/deps/beads.go)
- [internal/deps/beads_test.go](internal/deps/beads_test.go)
- [internal/deps/dolt.go](internal/deps/dolt.go)
- [internal/deps/dolt_test.go](internal/deps/dolt_test.go)
- [internal/doctor/beads_binary_check_test.go](internal/doctor/beads_binary_check_test.go)
- [internal/testutil/dolt_cleanup.go](internal/testutil/dolt_cleanup.go)
- [npm-package/package.json](npm-package/package.json)
- [scripts/bump-version.sh](scripts/bump-version.sh)
- [scripts/lib/common.sh](scripts/lib/common.sh)
- [scripts/migration-test/vm-integration-test.sh](scripts/migration-test/vm-integration-test.sh)
- [scripts/update-nix-flake.sh](scripts/update-nix-flake.sh)

</details>



This page provides a technical guide for installing the Gas Town multi-agent orchestration system, initializing a workspace (HQ), and configuring project containers (Rigs).

## Prerequisites

Gas Town requires several system-level dependencies to manage git worktrees, persistent state, and agent sessions.

| Dependency | Minimum Version | Role in System |
| :--- | :--- | :--- |
| **Go** | 1.25.8+ | Primary runtime for the `gt` binary [[go.mod:3-3](), [docs/INSTALLING.md:11-11]()] |
| **Git** | 2.25+ | Required for worktree management and polecat isolation [[README.md:126-126]()] |
| **Dolt** | 2.0.7+ | SQL database with Git semantics used for the Beads ledger [[README.md:127-127](), [docs/INSTALLING.md:13-13]()] |
| **Beads (bd)** | 0.55.4+ | Issue tracking CLI and storage engine [[README.md:128-128](), [docs/INSTALLING.md:14-14]()] |
| **tmux** | 3.0+ | Substrate for agent session persistence and monitoring [[README.md:130-130]()] |
| **sqlite3** | N/A | Used for convoy database queries [[README.md:129-129]()] |

### Dependency Verification
The `gt install` command performs preflight checks via the `internal/deps` package to ensure `bd` and `dolt` are available and compatible before mutating the filesystem [[internal/cmd/install.go:147-150](), [internal/cmd/install.go:157-159]()].

Sources: [README.md:123-134](), [internal/cmd/install.go:145-170](), [docs/INSTALLING.md:5-25](), [go.mod:1-5]()

---

## 1. Binary Installation

Gas Town is distributed as a Go binary and through various package managers. You must also install the `beads` (bd) tool, which Gas Town uses for work state persistence.

### Installation Methods
- **Homebrew (macOS/Linux)**: `brew install gastown` [[README.md:139-139]()]
- **NPM (Cross-platform)**: `npm install -g @gastown/gt` [[README.md:140-140](), [npm-package/package.json:2-7]()]
- **From Source**:
  ```bash
  go install github.com/steveyegge/gastown/cmd/gt@latest
  ```

**Platform Note**: On macOS, `go install` produces unsigned binaries that may be terminated by the OS. It is recommended to build using the provided `Makefile` which handles codesigning and sets `BuiltProperly` flags [[README.md:143-147](), [docs/INSTALLING.md:98-101](), [internal/cmd/version.go:23-26]()].

Sources: [README.md:137-150](), [docs/INSTALLING.md:81-110](), [npm-package/package.json:1-8](), [internal/cmd/version.go:15-27]()

---

## 2. Workspace Initialization (HQ)

The **HQ** (Headquarters) is the root directory of your Gas Town environment. It houses the Mayor agent, the global rig registry, and the town-level beads database.

### Running `gt install`
The `gt install` command initializes the directory structure and generates the base configuration [[internal/cmd/install.go:53-62]()].

```bash
gt install ~/gt --git --shell
```

**Key Implementation Details:**
- **Path Resolution**: Expands tildes and resolves absolute paths via `filepath.Abs` [[internal/cmd/install.go:104-116]()].
- **Identity Setup**: Verifies `dolt` global identity (`user.name`/`user.email`) via `doltserver.EnsureDoltIdentity()` to prevent ledger commit failures [[internal/cmd/install.go:157-159]()].
- **Port Management**: Checks if the default Dolt port (3307) is available or allows overrides via `GT_DOLT_PORT` or the `--dolt-port` flag [[internal/cmd/install.go:163-172](), [internal/cmd/install_integration_test.go:35-35]()].
- **Structure**: Creates the `mayor/` directory for the global coordinator and `.beads/` for the town-level ledger with an `hq-` prefix [[internal/cmd/install.go:58-60](), [internal/cmd/install_integration_test.go:87-106]()].

### Data Flow: HQ Initialization
The following diagram illustrates the transition from the CLI command to the creation of the physical HQ structure.

**HQ Creation Logic**
```mermaid
graph TD
    subgraph "CLI Space (internal/cmd/install.go)"
        A["runInstall()"] --> B["workspace.IsWorkspace() check"]
        B --> C["deps.EnsureBeads()"]
        C --> D["doltserver.EnsureDoltIdentity()"]
    end

    subgraph "Filesystem Space (~/gt/)"
        D --> E["/mayor/ (Registry & State)"]
        D --> F["/.beads/ (Dolt Ledger)"]
        D --> G["CLAUDE.md (Mayor Context)"]
        D --> H[".gitignore (HQ Templates)"]
    end

    subgraph "Code Entities"
        E -.-> I["config.TownConfig"]
        F -.-> J["beads.Store"]
        I -.-> K["mayor/town.json"]
    end
```
Sources: [internal/cmd/install.go:97-175](), [internal/cmd/install_integration_test.go:41-60](), [README.md:48-58](), [internal/cmd/install_integration_test.go:87-153]()

---

## 3. Adding Rigs (Project Containers)

A **Rig** is a project-specific container that wraps a target Git repository and manages its associated agents [[README.md:56-58]()].

### Running `gt rig add`
```bash
gt rig add <name> <git-url>
```

When a rig is added, the system performs the following:
1. **Repository Setup**: Clones the upstream URL into a canonical structure.
2. **Beads Initialization**: Initializes the rig-level beads database. `gt rig add` detects prefix collisions before creation [[CHANGELOG.md:129-131]()].
3. **Beads Routing**: Registers the rig's prefix in `~/gt/.beads/routes.jsonl` so that commands like `bd show <prefix>-123` route to the correct rig database [[docs/reference.md:18-26](), [CHANGELOG.md:54-56]()].
4. **Agent Directories**: Creates directories for `witness/`, `refinery/`, and `polecats/` (workers) [[docs/INSTALLING.md:133-139]()].

### Rig Configuration (`RigConfig`)
The rig's metadata is stored in a `config.json` at the rig root [[docs/reference.md:31-40]()]:
- `name`: The unique name of the rig.
- `git_url`: The source repository for fetching/pulling.
- `default_branch`: The target for merges (e.g., `main`) [[docs/reference.md:47-47]()].
- `beads.prefix`: The shortcode used for this rig's issues [[docs/reference.md:39-39]()].

Sources: [docs/INSTALLING.md:126-139](), [docs/reference.md:31-48](), [CHANGELOG.md:129-131]()

---

## 4. Verifying the Environment

After setup, use the diagnostic suite to ensure all components are healthy.

### The Doctor System
The `gt doctor` command runs a battery of health checks across the workspace.

| Check Category | Purpose |
| :--- | :--- |
| **Beads Binary** | Ensures `bd` is in PATH and meets version requirements [[README.md:128-128]()]. |
| **Dolt Binary** | Verifies `dolt` version and global identity setup [[internal/cmd/install.go:157-159]()]. |
| **Routes** | Ensures `routes.jsonl` correctly maps all rig prefixes to their respective Dolt databases [[docs/reference.md:18-28]()]. |
| **Hook Slots** | Verifies that beads can be correctly hooked to agents in their worktrees [[CHANGELOG.md:69-70]()]. |

### System Verification Flow
This diagram maps the diagnostic commands to the internal validation logic.

**Verification Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["'Is my Gas Town healthy?'"]
    end

    subgraph "CLI Interface"
        User --> Cmd["gt doctor"]
    end

    subgraph "Code Entity Space"
        Cmd --> Dr["internal/doctor"]
        Dr --> C1["BeadsBinaryCheck"]
        Dr --> C2["DoltBinaryCheck"]
        Dr --> C3["HookSlotCheck"]
        
        C1 --> B["deps.EnsureBeads()"]
        C2 --> D["doltserver.EnsureDoltIdentity()"]
        C3 --> H["beads.Store.Update()"]
    end
```
Sources: [internal/cmd/install.go:157-159](), [README.md:150-152](), [CHANGELOG.md:69-70]()

---

## 5. Starting the System

To bring the workspace online, use the `gt up` command or start specific services.

```bash
# Start all background services (Daemon, Deacon)
gt up

# Start the daemon manually
gt daemon start
```

Once the system is "up", Gas Town runs in **Full Stack Mode**, where agents run in managed `tmux` sessions [[README.md:201-204](), [docs/INSTALLING.md:201-204]()]. The **Witness** and **Refinery** agents can then be monitored for their respective rigs [[README.md:86-96]()]. You can use `gt handoff` to cycle agent sessions if they become stuck or hit context limits [[internal/cmd/handoff.go:30-41]()].

Sources: [README.md:148-148](), [docs/INSTALLING.md:141-152](), [internal/cmd/handoff.go:30-65]()

---

# Page: Core Concepts and Terminology

# 1.2 Core Concepts and Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.beads/backup/backup_state.json](.beads/backup/backup_state.json)
- [.beads/backup/comments.jsonl](.beads/backup/comments.jsonl)
- [.beads/backup/config.jsonl](.beads/backup/config.jsonl)
- [.beads/backup/dependencies.jsonl](.beads/backup/dependencies.jsonl)
- [.beads/backup/events.jsonl](.beads/backup/events.jsonl)
- [.beads/backup/issues.jsonl](.beads/backup/issues.jsonl)
- [.beads/backup/labels.jsonl](.beads/backup/labels.jsonl)
- [docs/CLEANUP.md](docs/CLEANUP.md)
- [docs/concepts/convoy.md](docs/concepts/convoy.md)
- [docs/concepts/molecules.md](docs/concepts/molecules.md)
- [docs/concepts/polecat-lifecycle.md](docs/concepts/polecat-lifecycle.md)
- [docs/concepts/propulsion-principle.md](docs/concepts/propulsion-principle.md)
- [docs/design/convoy/convoy-lifecycle.md](docs/design/convoy/convoy-lifecycle.md)
- [docs/design/convoy/mountain-eater.md](docs/design/convoy/mountain-eater.md)
- [docs/design/convoy/roadmap.md](docs/design/convoy/roadmap.md)
- [docs/design/convoy/spec.md](docs/design/convoy/spec.md)
- [docs/design/persistent-polecat-pool.md](docs/design/persistent-polecat-pool.md)
- [docs/design/polecat-lifecycle-patrol.md](docs/design/polecat-lifecycle-patrol.md)
- [docs/examples/hanoi-demo.md](docs/examples/hanoi-demo.md)
- [docs/glossary.md](docs/glossary.md)
- [internal/beads/beads.go](internal/beads/beads.go)
- [internal/beads/beads_agent.go](internal/beads/beads_agent.go)
- [internal/beads/beads_test.go](internal/beads/beads_test.go)
- [internal/cmd/convoy_from_epic_test.go](internal/cmd/convoy_from_epic_test.go)
- [internal/polecat/manager.go](internal/polecat/manager.go)
- [internal/polecat/manager_test.go](internal/polecat/manager_test.go)
- [plugins/dolt-snapshots/.gitignore](plugins/dolt-snapshots/.gitignore)
- [plugins/dolt-snapshots/go.mod](plugins/dolt-snapshots/go.mod)
- [plugins/dolt-snapshots/go.sum](plugins/dolt-snapshots/go.sum)
- [plugins/dolt-snapshots/main.go](plugins/dolt-snapshots/main.go)
- [plugins/dolt-snapshots/main_test.go](plugins/dolt-snapshots/main_test.go)

</details>



This page defines the foundational architectural entities and governing principles of Gas Town. Understanding these concepts is essential for navigating the codebase, as they map directly to filesystem structures, database records, and agent execution states.

## The Hierarchy of Space

Gas Town organizes work and agents into a nested hierarchy that mirrors a physical town and industrial refinery.

| Concept | Code Entity / Path | Description |
| :--- | :--- | :--- |
| **Town** | `townRoot` | The global root containing all infrastructure. Identified by the presence of `mayor/` and global configurations [internal/polecat/manager.go:162-162](). |
| **Rig** | `rig.Rig` | A specific repository or project managed by Gas Town. Rigs have their own `settings/` and `.beads/` database [internal/polecat/manager.go:165-171](). |
| **HQ** | `mayor/rig` | The central command directory in the Town root containing the canonical beads database and main repository [internal/polecat/manager_test.go:125-128](). |

### Entity Mapping: Natural Language to Code
The following diagram bridges the conceptual names to their concrete implementations in the Go source.

**Conceptual to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural-Language-Space"
        A["Town"]
        B["Rig"]
        C["HQ"]
        D["Database"]
    end

    subgraph "Code-Entity-Space"
        A1["polecat.Manager.townRoot"]
        B1["rig.Rig"]
        C1["mayor/rig"]
        D1["beads.ResolveBeadsDir()"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1

    style A1 font-family:monospace
    style B1 font-family:monospace
    style C1 font-family:monospace
    style D1 font-family:monospace
```
Sources: [internal/polecat/manager.go:141-162](), [internal/beads/beads.go:155-157](), [internal/polecat/manager_test.go:125-138]().

---

## The Units of Work

Gas Town uses a "Beads" system to track state, which is backed by a Dolt database.

### Bead
A **Bead** is the fundamental unit of state, represented by the `Issue` struct in the codebase [internal/beads/beads.go:177-204](). While standard beads represent tasks (issues), Gas Town extends this model with custom types.
*   **Agent Bead**: Represents a running or idle agent (e.g., `gt-gastown-polecat-Toast`). Tracked via `AgentFields` stored in the bead's description [internal/beads/beads_agent.go:38-60]().
*   **Merge Request (MR) Bead**: Created when work is finished and ready for the Refinery queue. Identified by the `gt:merge-request` label [internal/beads/beads_test.go:74-75]().
*   **Convoy**: A logical grouping of related beads (e.g., for a "Fix Swarm") used to track batch progress across the pipeline [docs/design/convoy/roadmap.md:28-34]().

### Wisp
A **Wisp** is an ephemeral, short-lived bead (identified by the `Ephemeral` flag) used for signaling or temporary tasks that are frequently reaped to prevent database bloat [internal/beads/beads.go:195-195]().

### Formula and Molecule
*   **Formula**: A TOML/YAML definition of a multi-step agent workflow.
*   **Molecule**: An instantiation of a Formula. When a formula is "cooked," it becomes a molecule attached to a bead, visible in event logs as `attached_molecule` [internal/beads/beads_agent.go:211-213](), [.beads/backup/events.jsonl:2-4]().

**Bead Data Flow**
```mermaid
sequenceDiagram
    participant CLI as "gt/bd CLI"
    participant SDK as "beads.Beads"
    participant Meta as "metadata.json"
    participant DB as "Dolt Server"

    CLI->>SDK: "ListIssues(opts)"
    SDK->>Meta: "Read connection info"
    Meta-->>SDK: "Host, Port, DB Name"
    SDK->>DB: "SQL: SELECT * FROM issues"
    DB-->>CLI: "JSONL Output"
```
Sources: [internal/beads/beads.go:4-22](), [internal/beads/beads_test.go:90-111]().

---

## The Agents

Agents are categorized by their scope and lifecycle. Their state is tracked using `AgentFields` which include `AgentState` (e.g., `spawning`, `working`, `done`, `stuck`, `idle`) [internal/beads/beads_agent.go:41-41]().

| Agent | Role / Directory | Description |
| :--- | :--- | :--- |
| **Mayor** | `mayor/` | The global coordinator; manages the town-level TUI and rig registry. |
| **Deacon** | `mayor/` | Town-level watchdog; runs maintenance tasks like compaction and reapers. |
| **Witness** | `internal/witness` | Per-rig supervisor; monitors polecat health and triggers recovery loops [docs/design/convoy/roadmap.md:61-64](). |
| **Refinery** | `internal/refinery` | Manages the merge queue and integration branches for a rig [docs/design/convoy/roadmap.md:99-102](). |
| **Polecat** | `polecat.Manager` | Worker agents that perform actual git/code tasks in isolated worktrees [internal/polecat/manager.go:140-148](). |
| **Crew** | `crew/` | Human-managed workspaces that participate in the Gas Town mail/bead system [docs/concepts/polecat-lifecycle.md:60-62](). |

---

## Governing Principles

Agent behavior is governed by four primary principles, often cited in bead comments and labels to justify agent actions or "Doctor" interventions.

### ZFC (Zero Friction Collaboration)
The philosophy that agents should never block humans or other agents. Discovery of state is preferred over strict tracking. The `beads` package implements this by avoiding stderr parsing for decisions where possible [internal/beads/beads.go:25-27]().

### GUPP (Gas Town Universal Propulsion Principle)
**"If you have work on your hook, you run it."**
An agent must not remain idle if there is an assigned bead in a "Working" or "Hooked" state. The system enforces this by ensuring agents self-report state via `CleanupStatus` [internal/beads/beads_agent.go:43-43]().

### NDI (No Double Interest)
Ensures that a single task (Bead) is not being actively worked on by two different agents simultaneously. This is enforced through the `lockAgentBead` mechanism which acquires an exclusive file lock on the bead's ID [internal/beads/beads_agent.go:19-34]().

### MEOW (Mail Enabled Orchestration Workflow)
The standard for inter-agent communication. Agents communicate via the mail system (implemented as `gt mail`) rather than direct process signaling.

---

## Execution Substrate: Sling and Hook

The mechanism for moving work into an agent's context.

*   **Sling**: The act of dispatching a formula to a target agent or rig [docs/design/convoy/roadmap.md:25-30]().
*   **Hook**: The state where an agent has "hooked" a bead and is actively processing it. Tracked in `AgentFields.HookBead` [internal/beads/beads_agent.go:42-42]().
*   **Handoff**: When an agent reaches a resource limit or completes a step, it saves state and signals for a successor.

**Agent Lifecycle and Sandbox Management**
```mermaid
graph LR
    subgraph "Polecat-Manager"
        M["polecat.Manager"] -- "NewNamePool" --> N["NamePool (Toast)"]
        M -- "git.Worktree" --> S["Sandbox (Worktree)"]
    end

    subgraph "Execution-Session"
        S -- "tmux.NewSession" --> T["Tmux Session"]
        T -- "gt prime" --> P["Agent Process"]
    end

    subgraph "State-Tracking"
        P -- "UpdateAgentFields" --> B["Agent Bead (Dolt)"]
    end

    style M font-family:monospace
    style S font-family:monospace
    style T font-family:monospace
```
Sources: [internal/polecat/manager.go:150-185](), [internal/beads/beads_agent.go:203-210](), [docs/concepts/polecat-lifecycle.md:134-148]().

### Key Lifecycle Transitions
The system relies on specific state transitions and persistent models:
*   **Persistent Polecats**: Polecats survive work completion and are reused across assignments to avoid worktree overhead [docs/concepts/polecat-lifecycle.md:49-59]().
*   **Idle State**: After `gt done`, a polecat clears its `HookBead` and sets its state to `idle`, but preserves its sandbox [docs/concepts/polecat-lifecycle.md:18-18]().

Sources:
- [internal/beads/beads.go:1-204]()
- [internal/beads/beads_agent.go:1-210]()
- [internal/polecat/manager.go:1-190]()
- [docs/concepts/polecat-lifecycle.md:1-202]()
- [docs/design/convoy/roadmap.md:1-130]()

---

# Page: Workspace Architecture

# Workspace Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/local-rig-bootstrap.md](docs/guides/local-rig-bootstrap.md)
- [internal/beads/routes.go](internal/beads/routes.go)
- [internal/beads/routes_test.go](internal/beads/routes_test.go)
- [internal/cmd/beads_db_init_test.go](internal/cmd/beads_db_init_test.go)
- [internal/cmd/beads_routing_integration_test.go](internal/cmd/beads_routing_integration_test.go)
- [internal/cmd/handoff.go](internal/cmd/handoff.go)
- [internal/cmd/handoff_test.go](internal/cmd/handoff_test.go)
- [internal/cmd/hook_slot_integration_test.go](internal/cmd/hook_slot_integration_test.go)
- [internal/cmd/install.go](internal/cmd/install.go)
- [internal/cmd/install_integration_test.go](internal/cmd/install_integration_test.go)
- [internal/cmd/rig.go](internal/cmd/rig.go)
- [internal/cmd/rig_integration_test.go](internal/cmd/rig_integration_test.go)
- [internal/cmd/rig_test.go](internal/cmd/rig_test.go)
- [internal/doctor/bare_repo_exists_check_test.go](internal/doctor/bare_repo_exists_check_test.go)
- [internal/doctor/rig_check.go](internal/doctor/rig_check.go)
- [internal/doctor/rig_check_test.go](internal/doctor/rig_check_test.go)
- [internal/rig/manager.go](internal/rig/manager.go)
- [internal/rig/manager_test.go](internal/rig/manager_test.go)
- [internal/rig/types.go](internal/rig/types.go)
- [internal/rig/types_test.go](internal/rig/types_test.go)
- [internal/testutil/dolt_cleanup.go](internal/testutil/dolt_cleanup.go)
- [internal/util/url.go](internal/util/url.go)
- [internal/util/url_test.go](internal/util/url_test.go)
- [scripts/bootstrap-local-rig.sh](scripts/bootstrap-local-rig.sh)
- [scripts/migration-test/vm-integration-test.sh](scripts/migration-test/vm-integration-test.sh)

</details>



The Gas Town workspace is a hierarchical structure on disk designed to manage multi-repository agent automation. It centers around a single **HQ** (Headquarters) which orchestrates one or more **Rigs** (project containers). This architecture enables isolated agent execution while maintaining shared configuration and centralized work tracking.

### High-Level Topology

A Gas Town installation consists of a top-level HQ directory that contains the global identity of the "Town" and subdirectories for each Rig.

```mermaid
graph TD
    subgraph "GasTown_HQ_Root"
        A["mayor/town.json"]
        B["mayor/rigs.json"]
        C[".beads/"]
        D["mayor/"]
        E["settings/"]
    end

    subgraph "Rig_Entity_gastown"
        F["config.json"]
        G["witness/"]
        H["refinery/rig/"]
        I["polecats/"]
        J["crew/"]
    end

    A --- F
    B --- F
    D -.-> G
    D -.-> H
```
**Sources:** [internal/cmd/rig.go:41-50](), [internal/cmd/install.go:53-61](), [internal/rig/types.go:46-54]()

---

## The HQ (Headquarters)

The HQ is the root of the workspace. It serves as the home for the **Mayor** role and global state.

*   **`mayor/town.json`**: Defines the town's identity and creation metadata via the `TownConfig` struct [internal/config/types.go:17-24]().
*   **`mayor/rigs.json`**: The registry of all rigs attached to this HQ, managed as a `RigsConfig` map [internal/config/loader.go:89-116]().
*   **`.beads/`**: The town-level beads database, typically initialized with the `hq-` prefix for infrastructure and Mayor mail [internal/cmd/install_integration_test.go:140-153]().
*   **`settings/config.json`**: Global defaults for agent selection, themes, and operational thresholds defined in `TownSettings` [internal/config/types.go:42-123]().

For details on HQ setup and Rig lifecycle, see [HQ and Rig Management](#2.1).

---

## Rigs: Project Containers

A **Rig** is a container for a specific project/repository. It is added using `gt rig add <name> <url>` [internal/cmd/rig.go:53-84](). Each rig directory contains the following sub-structures defined in `AgentDirs` [internal/rig/types.go:46-54]():

| Directory | Purpose | Entity/Role |
| :--- | :--- | :--- |
| `refinery/rig/` | The canonical main clone used for merging. | `RoleRefinery` |
| `witness/` | State directory for the rig supervisor (no clone). | `RoleWitness` |
| `polecats/` | Worktrees for worker agents. | `RolePolecat` |
| `crew/` | Persistent workspaces for human/agent collaboration. | `RoleCrew` |
| `mayor/rig/` | Mayor's working clone for rig-level tasks. | `RoleMayor` |
| `config.json` | Rig-specific git URLs and identity. | `RigConfig` |
| `.beads/` | Rig-level issue tracking and routing. | `BeadsConfig` |

**Sources:** [internal/cmd/rig.go:57-66](), [internal/rig/manager.go:97-114](), [internal/rig/types.go:46-54]()

---

## Configuration Hierarchy

Gas Town uses a layered configuration system where settings flow from town-level defaults to rig-level overrides. This is managed by the `config` package, which resolves the environment for every agent execution via `AgentEnv` [internal/config/env.go:79-183]().

### Configuration Resolution Diagram

```mermaid
graph LR
    subgraph "Resolution_Flow"
        T["TownSettings_Global"] --> R["RigSettings_Per-Rig"]
        R --> P["AgentPreset_Built-in"]
        P --> E["AgentEnv_Final_Process_Env"]
    end

    subgraph "Code_Entity_Space"
        T_Class["config.TownSettings"]
        R_Class["config.RigSettings"]
        P_Class["config.AgentPresetInfo"]
        E_Func["config.AgentEnv()"]
    end

    T -.-> T_Class
    R -.-> R_Class
    P -.-> P_Class
    E -.-> E_Func
```
**Sources:** [internal/config/types.go:42-123](), [internal/config/agents.go:54-156](), [internal/config/env.go:28-75]()

For a deep dive into how environments are constructed, see [Configuration System](#2.2).

---

## Git Topology and Beads Routing

Gas Town leverages a complex git topology and a routing layer to manage work across multiple repositories.

1.  **Beads Routing**: The HQ contains a `routes.jsonl` file in its `.beads/` directory that maps issue prefixes (e.g., `gt-`, `bd-`) to specific rig paths [internal/beads/routes.go:17-23]().
2.  **Isolated Clones**: Authoritative clones are maintained in `mayor/rig/` and `refinery/rig/`. The `RigIsGitRepoCheck` doctor check verifies the integrity of these clones [internal/doctor/rig_check.go:21-36]().
3.  **Polecat Worktrees**: Ephemeral worker agents operate in `polecats/` using `git worktree`. These directories are excluded from the main rig clones via `.git/info/exclude` to prevent accidental commits [internal/doctor/rig_check.go:94-117]().

### Workspace Disk Structure

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        HQ["Gas_Town_HQ_Root"]
        RigA["Project_Rig_Directory"]
        Routes["Beads_Routing_Table"]
    end

    subgraph "Code_Entity_Space"
        HQ --- RigA
        HQ --- Routes["beads.RoutesFileName"]
        RigA --- Conf["config.RigConfig"]
        RigA --- PC["internal.rig.Rig.Polecats"]
        PC --- PC1["polecats/Toast/"]
        PC --- PC2["polecats/Cheedo/"]
        RigA --- Ref["internal.constants.RoleRefinery"]
    end
```
**Sources:** [internal/cmd/rig.go:57-66](), [internal/rig/manager_test.go:88-93](), [internal/beads/routes.go:22-23]()

For details on how Gas Town manages these git operations and generates documentation templates, see [Git Integration and Templates](#2.3).

---

## Child Pages

*   **[HQ and Rig Management](#2.1)**: Deep dive into `gt install`, rig registration via `Manager.DiscoverRigs`, and operational states (OPERATIONAL, PARKED, DOCKED).
*   **[Configuration System](#2.2)**: How `TownConfig`, `RigConfig`, and `AgentPresetInfo` resolve into process environments using `AgentEnv`.
*   **[Git Integration and Templates](#2.3)**: Mechanics of worktrees, the shared repository topology, and the generation of `CLAUDE.md`/`PRIME.md` templates.

---

# Page: HQ and Rig Management

# HQ and Rig Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/local-rig-bootstrap.md](docs/guides/local-rig-bootstrap.md)
- [internal/beads/routes.go](internal/beads/routes.go)
- [internal/beads/routes_test.go](internal/beads/routes_test.go)
- [internal/cmd/beads_db_init_test.go](internal/cmd/beads_db_init_test.go)
- [internal/cmd/beads_routing_integration_test.go](internal/cmd/beads_routing_integration_test.go)
- [internal/cmd/crew.go](internal/cmd/crew.go)
- [internal/cmd/crew_at.go](internal/cmd/crew_at.go)
- [internal/cmd/crew_helpers.go](internal/cmd/crew_helpers.go)
- [internal/cmd/crew_lifecycle.go](internal/cmd/crew_lifecycle.go)
- [internal/cmd/crew_maintenance.go](internal/cmd/crew_maintenance.go)
- [internal/cmd/crew_status.go](internal/cmd/crew_status.go)
- [internal/cmd/crew_status_test.go](internal/cmd/crew_status_test.go)
- [internal/cmd/handoff.go](internal/cmd/handoff.go)
- [internal/cmd/handoff_test.go](internal/cmd/handoff_test.go)
- [internal/cmd/hook_slot_integration_test.go](internal/cmd/hook_slot_integration_test.go)
- [internal/cmd/install.go](internal/cmd/install.go)
- [internal/cmd/install_integration_test.go](internal/cmd/install_integration_test.go)
- [internal/cmd/mayor.go](internal/cmd/mayor.go)
- [internal/cmd/refinery.go](internal/cmd/refinery.go)
- [internal/cmd/rig.go](internal/cmd/rig.go)
- [internal/cmd/rig_integration_test.go](internal/cmd/rig_integration_test.go)
- [internal/cmd/rig_test.go](internal/cmd/rig_test.go)
- [internal/cmd/session.go](internal/cmd/session.go)
- [internal/cmd/start.go](internal/cmd/start.go)
- [internal/cmd/up.go](internal/cmd/up.go)
- [internal/cmd/up_test.go](internal/cmd/up_test.go)
- [internal/cmd/witness.go](internal/cmd/witness.go)
- [internal/doctor/bare_repo_exists_check_test.go](internal/doctor/bare_repo_exists_check_test.go)
- [internal/doctor/rig_check.go](internal/doctor/rig_check.go)
- [internal/doctor/rig_check_test.go](internal/doctor/rig_check_test.go)
- [internal/mayor/manager.go](internal/mayor/manager.go)
- [internal/rig/manager.go](internal/rig/manager.go)
- [internal/rig/manager_test.go](internal/rig/manager_test.go)
- [internal/rig/types.go](internal/rig/types.go)
- [internal/rig/types_test.go](internal/rig/types_test.go)
- [internal/testutil/dolt_cleanup.go](internal/testutil/dolt_cleanup.go)
- [internal/util/url.go](internal/util/url.go)
- [internal/util/url_test.go](internal/util/url_test.go)
- [scripts/bootstrap-local-rig.sh](scripts/bootstrap-local-rig.sh)
- [scripts/migration-test/vm-integration-test.sh](scripts/migration-test/vm-integration-test.sh)

</details>



The Gas Town workspace is organized into a centralized **HQ** (Headquarters) and one or more **Rigs**. The HQ serves as the administrative hub, housing the global agent registry and town-level configuration, while Rigs act as isolated project containers for specific repositories.

## HQ Initialization (`gt install`)

The `gt install` command initializes a new Gas Town HQ. This process creates the foundational directory structure and configuration required for the Mayor and Deacon agents to operate.

### Implementation Details
When `runInstall` is executed, it performs several preflight checks, including ensuring that `dolt` is available via `deps.EnsureBeads` [internal/cmd/install.go:147-150]() and that a global identity is configured via `doltserver.EnsureDoltIdentity` [internal/cmd/install.go:157-159](). It also verifies that the target port for the Dolt SQL server (default 3307) is available [internal/cmd/install.go:163-172](). If the port is in use, it attempts to detect if an existing Dolt server can be reused [internal/cmd/install.go:173-175]().

The installation creates:
*   **`mayor/`**: Contains `town.json` (global config) and `rigs.json` (the rig registry) [internal/cmd/install.go:59-60]().
*   **`.beads/`**: The town-level beads database, initialized with the `hq-` prefix [internal/cmd/install.go:61]().
*   **`CLAUDE.md`**: Provides the Mayor role context for the HQ root [internal/cmd/install.go:58]().

### HQ Data Flow
The following diagram illustrates the initialization flow of a Gas Town HQ.

**HQ Initialization Flow**
```mermaid
graph TD
    A["gt install [path]"] --> B["workspace.IsWorkspace() Check"]
    B --> C["doltserver.EnsureDoltIdentity()"]
    C --> D["doltserver.CheckPortAvailable()"]
    D --> E["Create mayor/town.json & rigs.json"]
    E --> F["beads.Init(prefix='hq')"]
    F --> G["Install shell wrappers & hooks"]
    
    subgraph "Code Entities"
    B -.- B_Code["internal/workspace/workspace.go"]
    C -.- C_Code["internal/doltserver/manager.go"]
    F -.- F_Code["internal/beads/"]
    end
```
Sources: [internal/cmd/install.go:97-177](), [internal/cmd/install_integration_test.go:18-80]()

---

## Rig Management

A **Rig** is a project-specific container. It manages a repository's clones, worktrees, and the agents (Witness, Refinery, Polecats) assigned to that project.

### Adding a Rig (`gt rig add`)
The `gt rig add <name> <git-url>` command performs the following:
1.  **Registry Update**: Adds a `RigEntry` to `mayor/rigs.json` [internal/cmd/rig.go:76]().
2.  **Clone Creation**: Creates a canonical "Mayor clone" in `mayor/rig/` [internal/cmd/rig.go:63]().
3.  **Refinery Setup**: Creates a worktree for the Refinery agent in `refinery/rig/` [internal/cmd/rig.go:62]().
4.  **Beads Routing**: Adds an entry to `.beads/routes.jsonl` so that beads with the rig's prefix are routed to the rig's database [internal/cmd/rig.go:108-109]().
5.  **Patrol Seeding**: Seeds patrol molecules for Deacon, Witness, and Refinery [internal/cmd/rig.go:69]().

### Operational States
Rigs exist in three primary operational states displayed during `gt rig list` [internal/cmd/rig.go:92]():
| State | Description |
| :--- | :--- |
| `OPERATIONAL` | The rig is active; Witness and Refinery agents are running patrols. |
| `PARKED` | The rig is registered but agents are stopped. Resources are preserved. |
| `DOCKED` | Persistent shutdown. The daemon will not auto-restart agents for docked rigs. |

### Rig Structure and the Shared Bare Repo
To save disk space and speed up polecat spawning, Gas Town uses a shared git topology. The rig directory contains specific subdirectories for each agent role. The `Manager` struct in `internal/rig/manager.go` handles discovery and loading of these structures [internal/rig/manager.go:125-138]().

**Rig Directory Structure**
```mermaid
graph TD
    subgraph "Rig Root: <town>/<rig-name>/"
        direction TB
        CONFIG["config.json"]
        BEADS[".beads/ (redirect)"]
        MAYOR["mayor/rig/ (Canonical Clone)"]
        REFINERY["refinery/rig/ (Worktree)"]
        POLECATS["polecats/ (Worker Worktrees)"]
        CREW["crew/ (Human Worktrees)"]
        WITNESS_DIR["witness/ (Agent Dir)"]
    end

    MAYOR -->|.git/| BARE[".repo.git (Shared Objects)"]
    REFINERY -.->|git worktree| MAYOR
    POLECATS -.->|git worktree| MAYOR
    
    subgraph "Logic"
    MANAGER["rig.Manager"]
    end
    MANAGER --> MAYOR
```
Sources: [internal/cmd/rig.go:42-50](), [internal/rig/manager.go:195-210](), [internal/rig/manager_test.go:71-98]()

---

## Beads Routing and Redirects

Gas Town uses a federated database model for task tracking, where each rig can maintain its own Dolt database.

### `routes.jsonl`
The HQ's `.beads/routes.jsonl` file maps issue prefixes to specific Rig databases. When a user or agent runs a `bd` command, the router determines which database to query based on the bead ID's prefix. This routing is critical for multi-rig environments [internal/cmd/rig.go:108-109]().

### Rig Initialization and States
When a rig is booted via `gt rig boot` or `gt up`, the system ensures the Witness and Refinery agents are running [internal/cmd/rig.go:141-157](). The Witness monitors polecat health, detecting stalled or zombie sessions [internal/cmd/witness.go:31-35]().

**Beads Data Flow**
```mermaid
sequenceDiagram
    participant CLI as "bd command"
    participant Redirect as "beads.ResolveBeadsDir()"
    participant Router as "routes.jsonl"
    participant DB as "Dolt SQL Server"

    CLI->>Redirect: Find .beads/
    Redirect-->>CLI: Returns path to mayor/rig/.beads
    CLI->>Router: Lookup Prefix (e.g. 'gt-')
    Router-->>CLI: Target: rig_database
    CLI->>DB: Query rig_database
```
Sources: [internal/cmd/install.go:18-23](), [internal/cmd/rig.go:108-109]()

---

## Rig Removal and Cleanup

The `gt rig remove <name>` command unregisters a rig from the workspace.

### Process
1.  **Safety Check**: Verifies if any tmux sessions (Witness, Refinery, Polecats) are still running; requires `--force` to kill them automatically [internal/cmd/rig.go:111-113]().
2.  **Registry Removal**: Deletes the entry from `mayor/rigs.json` via `Manager.RemoveRig` [internal/rig/manager.go:225-232]().
3.  **Route Cleanup**: Cleans up the beads route associated with the rig [internal/cmd/rig.go:108-109]().
4.  **Disk Preservation**: Files on disk are **not** deleted automatically to prevent accidental data loss [internal/cmd/rig.go:114-115]().

### Implementation Reference
The `Manager` struct in `internal/rig/manager.go` provides the core logic:
*   `DiscoverRigs()`: Scans `rigs.json` and validates the filesystem state, returning a sorted list of rigs [internal/rig/manager.go:142-159]().
*   `loadRig()`: Loads rig details and scans for active polecats and agent directories [internal/rig/manager.go:195-220]().
*   `RigExists(name)`: Checks if a rig is registered in the configuration [internal/rig/manager.go:172-175]().

Sources: [internal/rig/manager.go:125-175](), [internal/cmd/rig.go:103-123](), [internal/rig/manager_test.go:219-232]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/HOOKS.md](docs/HOOKS.md)
- [docs/agent-provider-integration.md](docs/agent-provider-integration.md)
- [internal/cmd/config.go](internal/cmd/config.go)
- [internal/cmd/config_test.go](internal/cmd/config_test.go)
- [internal/cmd/rig_park.go](internal/cmd/rig_park.go)
- [internal/cmd/rig_park_persistence_test.go](internal/cmd/rig_park_persistence_test.go)
- [internal/config/agents.go](internal/config/agents.go)
- [internal/config/agents_test.go](internal/config/agents_test.go)
- [internal/config/env.go](internal/config/env.go)
- [internal/config/env_test.go](internal/config/env_test.go)
- [internal/config/loader.go](internal/config/loader.go)
- [internal/config/loader_test.go](internal/config/loader_test.go)
- [internal/config/operational.go](internal/config/operational.go)
- [internal/config/operational_test.go](internal/config/operational_test.go)
- [internal/config/types.go](internal/config/types.go)
- [internal/daemon/boot_spawn_frequency_test.go](internal/daemon/boot_spawn_frequency_test.go)
- [internal/daemon/deacon_crashloop_guard_test.go](internal/daemon/deacon_crashloop_guard_test.go)
- [internal/daemon/pressure.go](internal/daemon/pressure.go)
- [internal/daemon/pressure_darwin.go](internal/daemon/pressure_darwin.go)
- [internal/daemon/pressure_linux.go](internal/daemon/pressure_linux.go)
- [internal/daemon/pressure_test.go](internal/daemon/pressure_test.go)
- [internal/daemon/restart_tracker.go](internal/daemon/restart_tracker.go)
- [internal/daemon/scheduled_maintenance_test.go](internal/daemon/scheduled_maintenance_test.go)
- [internal/daemon/usage_limit.go](internal/daemon/usage_limit.go)
- [internal/daemon/usage_limit_test.go](internal/daemon/usage_limit_test.go)

</details>



The Gas Town configuration system manages the identity, behavior, and execution environment of the town and its constituent rigs. It employs a hierarchical resolution strategy where global defaults can be overridden at the rig or role level, allowing for fine-grained control over LLM agent behavior, cost optimization, and resource allocation.

## Configuration Hierarchy

Gas Town uses a layered configuration model. Settings flow from the global "Mayor" level down to specific agent instances.

| Level | File Path | Scope | Key Struct |
| :--- | :--- | :--- | :--- |
| **Town Identity** | `mayor/town.json` | Global metadata | `TownConfig` [internal/config/types.go:17]() |
| **Town Settings** | `settings/config.json` | Global defaults for all rigs | `TownSettings` [internal/config/types.go:42]() |
| **Agent Registry** | `settings/agents.json` | Custom LLM runtime definitions | `AgentRegistry` [internal/config/agents.go:193]() |
| **Rig Identity** | `rigs/<name>/config.json` | Rig-specific metadata | `RigConfig` [internal/config/types.go:281]() |
| **Rig Settings** | `rigs/<name>/settings/config.json` | Rig-specific overrides | `RigSettings` [internal/config/types.go:317]() |

### Configuration Resolution Logic
When determining which setting to apply (e.g., which LLM agent to use), the system resolves values in the following order:
1.  **CLI Flags**: Explicit overrides (e.g., `gt sling --agent codex`) [internal/config/types.go:73]().
2.  **Rig Worker Settings**: `WorkerAgents` or `CrewAgents` in the rig's `settings/config.json` [internal/config/types.go:340-348]().
3.  **Town Settings**: `CrewAgents` [internal/config/types.go:71]() or `RoleAgents` [internal/config/types.go:64]() in the global `settings/config.json`.
4.  **System Defaults**: Hardcoded defaults (e.g., `DefaultAgent: "claude"`) [internal/config/types.go:130]().

Sources: [internal/config/types.go:17-360](), [internal/config/loader.go:41-210](), [internal/config/agents.go:175-211]()

## Key Data Structures

### TownConfig and TownSettings
`TownConfig` defines the identity of the workspace, including the owner and public name [internal/config/types.go:17-24](). `TownSettings` contains the operational parameters, including default agents, role-to-agent mappings, and cost tiers [internal/config/types.go:42-123](). It also includes `OperationalConfig` for fine-tuning timeouts and retry intervals [internal/config/types.go:113-116]().

### RigConfig and RigSettings
`RigConfig` stores the physical location and repository details for a rig, including the local repository path and beads configuration [internal/config/types.go:281-305](). `RigSettings` allows for rig-level overrides of the merge queue behavior (e.g., `OnConflict` strategy), worker assignments, and patrol behaviors [internal/config/types.go:317-360]().

### AgentPresetInfo
This structure is the single source of truth for LLM runtime behavior. It defines how to start an agent (`Command` and `Args`), how to detect if it is running in a tmux pane via `ProcessNames`, and how it handles session resumption via `ResumeFlag` and `SessionIDEnv` [internal/config/agents.go:59-154](). It also defines interaction patterns such as `ReadyPromptPrefix` and `ReadyDelayMs` for terminal readiness detection [internal/config/agents.go:140-145]().

### OperationalConfig
This struct consolidates all operational thresholds that were previously hardcoded [internal/config/types.go:113-116](). It includes sub-configs like `SessionThresholds`, `NudgeThresholds`, and `DaemonThresholds` [internal/config/operational.go:135-141](). If a value is omitted in `settings/config.json`, the system falls back to compiled-in defaults like `DefaultClaudeStartTimeout` (60s) or `DefaultPolecatHeartbeatStale` (3m) [internal/config/operational.go:14-23](), [internal/config/operational.go:76]().

## Code Entity Map: Configuration Types

This diagram maps the natural language concepts of "Town" and "Rig" to their respective Go structures and filesystem locations.

```mermaid
graph TD
    subgraph "TownLevel_HQ"
        [TownIdentity] --- TC["TownConfig [internal/config/types.go]"]
        TC -.-> F1["mayor/town.json"]
        
        [GlobalSettings] --- TS["TownSettings [internal/config/types.go]"]
        TS -.-> F2["settings/config.json"]
        
        [AgentRegistry] --- AR["AgentRegistry [internal/config/agents.go]"]
        AR -.-> F3["settings/agents.json"]
        AR --> API["AgentPresetInfo [internal/config/agents.go]"]
    end

    subgraph "RigLevel"
        [RigIdentity] --- RC["RigConfig [internal/config/types.go]"]
        RC -.-> F4["rigs/NAME/config.json"]
        
        [RigOverrides] --- RS["RigSettings [internal/config/types.go]"]
        RS -.-> F5["rigs/NAME/settings/config.json"]
    end

    TC --- RC
    TS --- RS
```
Sources: [internal/config/types.go:17-360](), [internal/config/agents.go:54-211]()

## Environment Generation (`AgentEnv`)

The `AgentEnv` function in `internal/config/env.go` is the central factory for process isolation. It generates a specialized environment map for every agent started by Gas Town based on an `AgentEnvConfig` [internal/config/env.go:79-144]().

### Environment Variables
The system sets several critical `GT_*` and `BD_*` variables to ensure agents operate within their assigned context:
- `GT_ROLE`: The compound role string (e.g., `myrig/polecats/Toast`) used for routing and identification [internal/config/env.go:114]().
- `GT_RIG`: The name of the rig the agent is assigned to [internal/config/env.go:103]().
- `BD_ACTOR`: Used by the Beads system for auditing and author tracking [internal/config/env.go:117]().
- `GIT_CEILING_DIRECTORIES`: Set to `GT_ROOT` to prevent agents from accidentally committing to the parent "umbrella" repository [internal/config/env.go:153]().
- `BD_DOLT_AUTO_COMMIT`: Disabled for polecats (`off`) to prevent database manifest contention during concurrent work [internal/config/env.go:123]().
- `GT_SESSION`: The tmux session name, allowing activity correlation [internal/config/env.go:173-175]().

### Identity Sanitization
To prevent "identity leakage" where a child process inherits the identity of its parent, the `IdentityEnvVars` list is used to scrub environment blocks [internal/config/env.go:21-24](). This ensures that a polecat spawned by a rig manager doesn't accidentally inherit the manager's role or author name.

Sources: [internal/config/env.go:21-183]()

## Code Entity Map: Environment and Execution Flow

This diagram illustrates how configuration objects are transformed into a running process with specific environment variables.

```mermaid
graph TD
    subgraph "ResolutionPhase"
        RS["RigSettings [internal/config/types.go]"] -->|Resolve| AEC["AgentEnvConfig [internal/config/env.go]"]
        TS["TownSettings [internal/config/types.go]"] -->|Resolve| AEC
        API["AgentPresetInfo [internal/config/agents.go]"] -->|Resolve| AEC
    end

    subgraph "ExecutionPreparation"
        AEC -->|AgentEnv()| EV["Env Map [GT_ROLE, BD_ACTOR, etc.]"]
        API -->|ReadyPromptPrefix| RD["Readiness Detection"]
    end

    subgraph "ProcessSpawn"
        EV --> TM["tmux Session [internal/session/town.go]"]
        RD --> TM
        TM --> PROC["Agent Process [e.g. node claude]"]
    end
```
Sources: [internal/config/env.go:79-183](), [internal/config/agents.go:54-154](), [internal/config/types.go:317-360](), [internal/config/loader.go:20-24]()

## Validation and Persistence
All configuration types implement validation logic in `internal/config/loader.go` to ensure data integrity before saving to disk.

- `validateTownConfig`: Ensures the schema version is supported and a town name is present [internal/config/loader.go:144-155]().
- `validateRigConfig`: Validates rig identity and versioning [internal/config/loader.go:213-224]().
- `validateRigsConfig`: Ensures the rigs registry map is initialized [internal/config/loader.go:158-166]().
- `SaveRigsConfig`: Uses `atomicfile.WriteFile` to perform an atomic write-then-rename, preventing concurrent readers from observing partially written files [internal/config/loader.go:118-141]().

Sources: [internal/config/loader.go:1-224]()

---

# Page: Git Integration and Templates

# Git Integration and Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [internal/cmd/done.go](internal/cmd/done.go)
- [internal/cmd/done_test.go](internal/cmd/done_test.go)
- [internal/cmd/polecat_git_state_test.go](internal/cmd/polecat_git_state_test.go)
- [internal/cmd/prime_external_tools_test.go](internal/cmd/prime_external_tools_test.go)
- [internal/cmd/tap_polecat_stop.go](internal/cmd/tap_polecat_stop.go)
- [internal/daemon/daemon_test.go](internal/daemon/daemon_test.go)
- [internal/daemon/patrol_rigs_filter_test.go](internal/daemon/patrol_rigs_filter_test.go)
- [internal/doctor/commands_check.go](internal/doctor/commands_check.go)
- [internal/formula/formulas/mol-polecat-conflict-resolve.formula.toml](internal/formula/formulas/mol-polecat-conflict-resolve.formula.toml)
- [internal/formula/formulas/mol-polecat-work.formula.toml](internal/formula/formulas/mol-polecat-work.formula.toml)
- [internal/formula/formulas/mol-sync-workspace.formula.toml](internal/formula/formulas/mol-sync-workspace.formula.toml)
- [internal/git/git.go](internal/git/git.go)
- [internal/git/git_test.go](internal/git/git_test.go)
- [internal/rig/overlay.go](internal/rig/overlay.go)
- [internal/rig/overlay_test.go](internal/rig/overlay_test.go)
- [internal/runtime/runtime.go](internal/runtime/runtime.go)
- [internal/runtime/runtime_test.go](internal/runtime/runtime_test.go)
- [internal/templates/commands/bodies/done.md](internal/templates/commands/bodies/done.md)
- [internal/templates/commands/bodies/handoff.md](internal/templates/commands/bodies/handoff.md)
- [internal/templates/commands/bodies/review.md](internal/templates/commands/bodies/review.md)
- [internal/templates/commands/provision.go](internal/templates/commands/provision.go)
- [internal/templates/commands/provision_test.go](internal/templates/commands/provision_test.go)
- [internal/templates/polecat-CLAUDE.md](internal/templates/polecat-CLAUDE.md)
- [internal/templates/roles/crew.md.tmpl](internal/templates/roles/crew.md.tmpl)
- [internal/templates/roles/deacon.md.tmpl](internal/templates/roles/deacon.md.tmpl)
- [internal/templates/roles/mayor.md.tmpl](internal/templates/roles/mayor.md.tmpl)
- [internal/templates/roles/polecat.md.tmpl](internal/templates/roles/polecat.md.tmpl)
- [internal/templates/roles/refinery.md.tmpl](internal/templates/roles/refinery.md.tmpl)
- [internal/templates/roles/witness.md.tmpl](internal/templates/roles/witness.md.tmpl)
- [internal/templates/templates.go](internal/templates/templates.go)
- [internal/templates/templates_test.go](internal/templates/templates_test.go)
- [templates/polecat-CLAUDE.md](templates/polecat-CLAUDE.md)

</details>



Gas Town abstracts complex Git topologies into a unified workspace for autonomous agents. It manages a shared bare repository to minimize disk usage, automates worktree lifecycle for transient workers (polecats), and enforces a structured merge flow through the Refinery agent.

## Git Wrapper and Subprocess Execution

The `internal/git` package provides a high-level wrapper around the `git` binary. It uses `os/exec` to run commands and implements the **ZFC (Zero Decisions in Code)** principle by returning raw output in a `GitError` struct, allowing AI agents to observe and interpret failures themselves [internal/git/git.go:22-32]().

### Key Data Structures
| Entity | Role |
| :--- | :--- |
| `Git` | Core wrapper holding `workDir` and an optional `gitDir` for bare repo operations [internal/git/git.go:65-68](). |
| `GitError` | Captures `Stdout`, `Stderr`, and the failed command for agent observation [internal/git/git.go:26-32](). |
| `Status` | Represents the state of a working tree (clean/dirty, untracked files) [internal/git/git.go:480-485](). |

### Safety Guards
The wrapper includes an `EnsureSafeMutationWorkDir` check and `guardUnsafeTownRootMutation` logic to prevent agents from accidentally modifying critical Gas Town infrastructure paths (like the town root or `.dolt-data`) [internal/git/git.go:72-73](), [internal/git/git.go:218-230]().

**Sources:** [internal/git/git.go:22-32](), [internal/git/git.go:65-68](), [internal/git/git.go:72-73](), [internal/git/git.go:218-230](), [internal/git/git.go:480-485]()

## Workspace Topology: Bare Repos and Worktrees

To support dozens of concurrent agents without duplicating gigabytes of `.git` data, Gas Town uses a **Shared Bare Repository** model.

1.  **The HQ Repo**: A bare clone of the project repository is maintained in the Rig's `.repo.git` directory.
2.  **Polecat Worktrees**: When a polecat is spawned, Gas Town creates a new Git worktree linked to the shared bare repo [internal/git/git.go:345-350]().
3.  **Reference Clones**: For persistent agents (Crew), Gas Town uses `git clone --reference-if-able` to share object storage while maintaining independent `.git` directories [internal/git/git.go:176-216]().

### Worktree Lifecycle
The `Git.AddWorktree` function handles the creation of isolated environments for workers [internal/git/git.go:345-355](). These worktrees are automatically managed by the Witness agent or the `gt done` command after work is submitted [internal/cmd/done.go:36-41](). Polecats are explicitly instructed to stay within their assigned worktree to prevent work loss [internal/templates/roles/polecat.md.tmpl:58-67]().

**Sources:** [internal/git/git.go:176-216](), [internal/git/git.go:345-355](), [internal/cmd/done.go:36-41](), [internal/templates/roles/polecat.md.tmpl:58-67]()

## The Refinery: Engineer Merge Flow

The Refinery agent (the "Engineer") manages the integration of completed work into the target branch. It follows the `mol-refinery-patrol` molecule to process the merge queue [internal/templates/roles/refinery.md.tmpl:112-128]().

### Merge Strategy and Quality Gates
The Refinery does not simply run `git merge`. It performs a controlled sequence:
1.  **Rebase**: Rebases the polecat branch onto the latest target branch (e.g., `main`) [internal/templates/roles/refinery.md.tmpl:100-104]().
2.  **Quality Gates**: Runs configured shell commands (tests, linting, type-checking).
3.  **Push**: If gates pass, it pushes the integrated result to the remote `origin` [internal/templates/roles/refinery.md.tmpl:121-122]().

### Conflict Resolution
If a conflict occurs during rebase, the Refinery (as an AI agent) is responsible for attempting resolution. If the conflict is too complex, it must `git rebase --abort`, reopen the source issue, and notify the Witness via `MERGE_FAILED` mail [internal/templates/roles/refinery.md.tmpl:105-110]().

**Sources:** [internal/templates/roles/refinery.md.tmpl:100-110](), [internal/templates/roles/refinery.md.tmpl:112-128]()

## Template Generation and Overlay Injection

Gas Town uses a template system to "prime" agents with their role-specific context and operational boundaries.

### Context Templates (`CLAUDE.md` / `PRIME.md`)
When an agent session starts, `gt prime` renders templates that define the agent's identity, directory discipline, and the **Propulsion Principle** (execute if work is hooked) [internal/templates/roles/polecat.md.tmpl:78-86]().

| Template | Recipient | Key Content |
| :--- | :--- | :--- |
| `polecat.md.tmpl` | Worker Agents | Completion protocol (`gt done`), directory limits, and single-task focus [internal/templates/roles/polecat.md.tmpl:5-45](). |
| `refinery.md.tmpl` | Merge Agent | Merge queue rules, target resolution logic, and failure handling [internal/templates/roles/refinery.md.tmpl:40-60](). |
| `witness.md.tmpl` | Supervisor | Lifecycle monitoring, "Swim Lane" rules for wisp cleanup [internal/templates/roles/witness.md.tmpl:58-86](). |
| `crew.md.tmpl` | Human Assistants | "Fat" work style, cross-rig worktrees, and "Approval Fallacy" [internal/templates/roles/crew.md.tmpl:5-18](). |
| `deacon.md.tmpl` | Infrastructure | Global heartbeat, orphan cleanup, and formula compliance [internal/templates/roles/deacon.md.tmpl:38-63](). |

### Overlay Injection
Rig-specific configurations and "overlays" are injected into the agent's worktree during initialization [internal/rig/overlay.go:41-42]().

1. **Overlay Files**: Files are copied to the worktree root to provide runtime environment context [internal/rig/overlay.go:26-38]().
2. **Gitignore Sync**: Gas Town ensures that `.runtime/`, `.claude/`, and `CLAUDE.md` are ignored in the worktree to prevent accidental commits of agent metadata [internal/rig/overlay.go:14-24]().
3. **Local Excludes**: Patterns are also written to `.git/info/exclude` to keep `git status` clean without mutating the tracked `.gitignore` [internal/rig/overlay.go:161-164]().

**Sources:** [internal/templates/roles/polecat.md.tmpl:5-86](), [internal/templates/roles/refinery.md.tmpl:40-60](), [internal/templates/roles/witness.md.tmpl:58-86](), [internal/templates/roles/crew.md.tmpl:5-18](), [internal/templates/roles/deacon.md.tmpl:38-63](), [internal/rig/overlay.go:14-164]()

## Implementation Diagrams

### Git Topology and Worktree Flow
This diagram bridges the conceptual "Rig" and "Polecat" space to the underlying `Git` and `Worktree` entities in the code.

```mermaid
graph TD
    subgraph "Rig_Directory_Structure"
        RepoGit[".repo.git (Bare Repo)"]
        subgraph "Polecats_Directory"
            CatDir["polecats/rictus/ (Worktree)"]
        end
    end

    subgraph "internal/git_Entity_Space"
        NewGitWithDir["NewGitWithDir(gitDir, workDir)"]
        AddWorktree["Git.AddWorktree(branch, path)"]
        GitRun["Git.run(args...)"]
    end

    RepoGit -->|gitDir| NewGitWithDir
    CatDir -->|workDir| NewGitWithDir
    NewGitWithDir --> AddWorktree
    AddWorktree -->|Executes| GitRun
    GitRun -->|Subprocess| GitBinary["/usr/bin/git"]
```
**Sources:** [internal/git/git.go:79-84](), [internal/git/git.go:97-114](), [internal/git/git.go:345-355]()

### Refinery Merge Pipeline
This diagram illustrates the data flow from a `MERGE_READY` signal to a successful `git push`, associating logic with the `Engineer` and `MergeQueueConfig` entities.

```mermaid
sequenceDiagram
    participant W as "Witness Agent"
    participant R as "Refinery (Engineer)"
    participant G as "internal/git"

    W->>R: Send MERGE_READY (Mail)
    Note over R: mol-refinery-patrol: step process-branch
    R->>G: Git.Checkout(target_branch)
    R->>G: Git.Rebase(polecat_branch)
    
    alt Conflict Detected
        G-->>R: GitError (Conflict)
        R->>R: AI Resolves or Aborts
    else Clean Rebase
        Note over R: mol-refinery-patrol: step run-tests
        R->>R: Execute Quality Gates
        R->>G: Git.Push("origin", target_branch)
    end
```
**Sources:** [internal/templates/roles/refinery.md.tmpl:61-76](), [internal/templates/roles/refinery.md.tmpl:112-128]()

---

# Page: Agent Roles and Lifecycle

# Agent Roles and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cmd/crew.go](internal/cmd/crew.go)
- [internal/cmd/crew_at.go](internal/cmd/crew_at.go)
- [internal/cmd/crew_helpers.go](internal/cmd/crew_helpers.go)
- [internal/cmd/crew_lifecycle.go](internal/cmd/crew_lifecycle.go)
- [internal/cmd/crew_maintenance.go](internal/cmd/crew_maintenance.go)
- [internal/cmd/crew_status.go](internal/cmd/crew_status.go)
- [internal/cmd/crew_status_test.go](internal/cmd/crew_status_test.go)
- [internal/cmd/deacon.go](internal/cmd/deacon.go)
- [internal/cmd/mayor.go](internal/cmd/mayor.go)
- [internal/cmd/refinery.go](internal/cmd/refinery.go)
- [internal/cmd/session.go](internal/cmd/session.go)
- [internal/cmd/start.go](internal/cmd/start.go)
- [internal/cmd/up.go](internal/cmd/up.go)
- [internal/cmd/up_test.go](internal/cmd/up_test.go)
- [internal/cmd/witness.go](internal/cmd/witness.go)
- [internal/crew/manager.go](internal/crew/manager.go)
- [internal/daemon/daemon.go](internal/daemon/daemon.go)
- [internal/daemon/lifecycle.go](internal/daemon/lifecycle.go)
- [internal/daemon/polecat_health_test.go](internal/daemon/polecat_health_test.go)
- [internal/deacon/manager.go](internal/deacon/manager.go)
- [internal/deacon/manager_test.go](internal/deacon/manager_test.go)
- [internal/mayor/manager.go](internal/mayor/manager.go)
- [internal/polecat/session_manager.go](internal/polecat/session_manager.go)
- [internal/polecat/session_manager_test.go](internal/polecat/session_manager_test.go)
- [internal/refinery/manager.go](internal/refinery/manager.go)
- [internal/tmux/tmux.go](internal/tmux/tmux.go)
- [internal/tmux/tmux_test.go](internal/tmux/tmux_test.go)
- [internal/witness/manager.go](internal/witness/manager.go)

</details>



Gas Town is a multi-agent system where specialized Claude-based agents operate autonomously within a structured hierarchy. Each agent is assigned a specific **Role** that determines its permissions, its location in the filesystem, and the specific "Propulsion Principle" (automated instructions) it follows.

### Overview of Agent Roles

Agents are categorized into Infrastructure (long-lived) and Worker (transient or persistent) roles.

| Role | Category | Scope | Responsibility |
| :--- | :--- | :--- | :--- |
| **Mayor** | Infrastructure | Town | Global coordinator; dispatches work to rigs. |
| **Deacon** | Infrastructure | Town | System watchdog; monitors health of all other agents. |
| **Witness** | Infrastructure | Rig | Per-rig supervisor; manages Polecat lifecycles. |
| **Refinery** | Infrastructure | Rig | Merge queue processor; rebases and lands code. |
| **Polecat** | Worker | Rig | Transient worker; implements specific beads/tasks. |
| **Crew** | Worker | Rig | Persistent worker; long-term context for humans. |
| **Dog** | Infrastructure | Town/Rig | Helper agents for specific tasks (e.g., cleaning, archiving). |

**Sources:** [internal/daemon/daemon.go:48-51](), [internal/cmd/deacon.go:38-49](), [internal/cmd/crew.go:34-49]()

---

### Agent Lifecycle Management

Gas Town uses a layered approach to starting, monitoring, and stopping agents. The system is designed to be idempotent; running boot commands multiple times is safe.

#### Startup and Bootstrapping
Infrastructure agents are started via `gt up` or `gt start`.
- **`gt up`**: The standard idempotent boot command. It ensures the Dolt server, Daemon, Deacon, Mayor, and per-rig Witnesses/Refineries are running [internal/cmd/up.go:120-144]().
- **`gt start`**: Used to launch the core town services or specific Crew workspaces [internal/cmd/start.go:58-77]().

#### Monitoring and Health
The **Deacon** is the primary watchdog, while the **Daemon** provides the background heartbeat substrate [internal/daemon/daemon.go:48-56]().
- **Health Checks**: The Deacon pings agents via `HEALTH_CHECK` nudges and tracks consecutive failures [internal/cmd/deacon.go:122-147]().
- **Zombie Detection**: Managers for Witness and Refinery check both tmux session existence and agent process liveness to avoid reporting "zombie" sessions (tmux alive but agent dead) as running [internal/witness/manager.go:45-54](), [internal/refinery/manager.go:69-79]().
- **Mass Death Detection**: The Daemon tracks recent session deaths to detect systemic failures [internal/daemon/daemon.go:138-150]().

#### Shutdown and Cleanup
- **`gt down`**: A reversible pause that stops processes but preserves worktrees.
- **`gt shutdown`**: A permanent cleanup that stops all agents and removes ephemeral Polecat worktrees [internal/cmd/start.go:79-110](). It uses `KillSessionWithProcesses` to ensure deep cleanup of descendant shell processes (preventing orphan bash tools) [internal/daemon/lifecycle.go:187-194](), [internal/tmux/tmux.go:348-355]().

**Sources:** [internal/cmd/up.go:120-144](), [internal/cmd/deacon.go:38-49](), [internal/cmd/start.go:79-110](), [internal/daemon/lifecycle.go:185-195](), [internal/daemon/daemon.go:138-150]()

---

### From Natural Language to Code: The Prime Command
The `gt prime` command bridges the gap between the filesystem (where an agent is) and its identity/instructions. It detects the role based on the current working directory and injects the appropriate context.

#### Agent Context Resolution
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["'Start working in gastown rig'"]
        Instruction["'Follow the Witness protocol'"]
    end

    subgraph "Code Entity Space"
        CWD["os.Getwd()"]
        PRIME["gt prime --hook"]
        ROLE_DET["config.ResolveRoleAgentConfig()"]
        AGENT_ENV["config.AgentEnv()"]
        TMUX["tmux.NewSessionWithCommand()"]
    end

    User --> CWD
    CWD --> PRIME
    PRIME --> ROLE_DET
    ROLE_DET --> AGENT_ENV
    AGENT_ENV --> TMUX
    TMUX --> Instruction
```
**Sources:** [internal/witness/manager.go:161-183](), [internal/cmd/crew_at.go:188-204](), [internal/refinery/manager.go:170-185]()

---

### The Infrastructure Hierarchy
The following diagram illustrates how the core infrastructure agents interact to maintain the system's "Propulsion."

```mermaid
graph BT
    subgraph "Town Level"
        Deacon["[Deacon] watchdog"]
        Mayor["[Mayor] coordinator"]
        Daemon["[Daemon] background service"]
    end

    subgraph "Rig Level (e.g., 'gastown')"
        Witness["[Witness] monitor"]
        Refinery["[Refinery] merge queue"]
        Polecat["[Polecat] worker"]
    end

    subgraph "Data Layer"
        Dolt["[DoltServerManager] beads storage"]
    end

    Polecat -->|"reports to"| Witness
    Witness -->|"notifies"| Refinery
    Refinery -->|"lands code via"| Dolt
    Witness -->|"escalates to"| Mayor
    Deacon -->|"monitors"| Witness
    Deacon -->|"monitors"| Mayor
    Daemon -->|"pokes"| Deacon
```
**Sources:** [internal/daemon/daemon.go:48-56](), [internal/cmd/deacon.go:38-49](), [internal/refinery/manager.go:138-140]()

---

### Detailed Agent Groups

#### Infrastructure Agents: Mayor, Deacon, and Daemon
The Mayor handles town-wide coordination and work dispatch. The Deacon acts as the town's automated administrator, ensuring all other agents are responsive [internal/cmd/deacon.go:40-46](). The Daemon acts as the safety net for dead sessions, detecting "mass death" [internal/daemon/daemon.go:140-145]() and processing lifecycle requests (restarts, shutdowns) sent to the Deacon's inbox [internal/daemon/lifecycle.go:41-104]().
For details, see [Infrastructure Agents: Mayor, Deacon, and Daemon](#3.1).

#### Witness and Refinery: Per-Rig Supervisors
The Witness monitors the health of Polecats in a specific rig and manages their lifecycle [internal/witness/manager.go:34-36](). The Refinery manages the merge queue, processing `MERGE_READY` beads and ensuring code is rebased and tested before landing [internal/refinery/manager.go:37-42](). It operates in a dedicated worktree to avoid interfering with the Mayor [internal/refinery/manager.go:150-165]().
For details, see [Witness and Refinery: Per-Rig Supervisors](#3.2).

#### Polecats: Worker Agent Lifecycle
Polecats are the "pistons" of the engine. They are spawned into ephemeral git worktrees to perform a single task (bead) and are destroyed once the work is merged or closed. They use a Mad Max themed naming pool for identification [internal/daemon/daemon.go:36](). The `SessionManager` handles their branch naming and worktree provisioning [internal/polecat/session_manager.go:43-55]().
For details, see [Polecats: Worker Agent Lifecycle](#3.3).

#### Crew Workspaces and Dog Agents
Crew agents provide persistent workspaces for human-AI collaboration, structured as full git clones rather than worktrees to preserve long-term context [internal/crew/manager.go:40-43](), [internal/cmd/crew.go:40-43](). Dog agents are specialized utilities (like the `doctor_dog`, `compactor_dog`, or `reaper`) that perform maintenance tasks under the Deacon's direction [internal/daemon/daemon.go:105-108]().
For details, see [Crew Workspaces and Dog Agents](#3.4).

**Sources:** [internal/daemon/daemon.go:48-68](), [internal/crew/manager.go:36-43](), [internal/witness/manager.go:32-36](), [internal/polecat/session_manager.go:183-189]()

---

# Page: Infrastructure Agents: Mayor, Deacon, and Daemon

# Infrastructure Agents: Mayor, Deacon, and Daemon

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/state.go](internal/agent/state.go)
- [internal/agent/state_test.go](internal/agent/state_test.go)
- [internal/boot/boot.go](internal/boot/boot.go)
- [internal/cmd/boot.go](internal/cmd/boot.go)
- [internal/cmd/boot_test.go](internal/cmd/boot_test.go)
- [internal/cmd/crew.go](internal/cmd/crew.go)
- [internal/cmd/crew_at.go](internal/cmd/crew_at.go)
- [internal/cmd/crew_helpers.go](internal/cmd/crew_helpers.go)
- [internal/cmd/crew_lifecycle.go](internal/cmd/crew_lifecycle.go)
- [internal/cmd/crew_maintenance.go](internal/cmd/crew_maintenance.go)
- [internal/cmd/crew_status.go](internal/cmd/crew_status.go)
- [internal/cmd/crew_status_test.go](internal/cmd/crew_status_test.go)
- [internal/cmd/daemon.go](internal/cmd/daemon.go)
- [internal/cmd/daemon_reload_unix.go](internal/cmd/daemon_reload_unix.go)
- [internal/cmd/daemon_reload_windows.go](internal/cmd/daemon_reload_windows.go)
- [internal/cmd/deacon.go](internal/cmd/deacon.go)
- [internal/cmd/mayor.go](internal/cmd/mayor.go)
- [internal/cmd/refinery.go](internal/cmd/refinery.go)
- [internal/cmd/session.go](internal/cmd/session.go)
- [internal/cmd/start.go](internal/cmd/start.go)
- [internal/cmd/up.go](internal/cmd/up.go)
- [internal/cmd/up_test.go](internal/cmd/up_test.go)
- [internal/cmd/witness.go](internal/cmd/witness.go)
- [internal/crew/manager.go](internal/crew/manager.go)
- [internal/daemon/daemon.go](internal/daemon/daemon.go)
- [internal/daemon/lifecycle.go](internal/daemon/lifecycle.go)
- [internal/daemon/polecat_health_test.go](internal/daemon/polecat_health_test.go)
- [internal/deacon/heartbeat.go](internal/deacon/heartbeat.go)
- [internal/deacon/heartbeat_test.go](internal/deacon/heartbeat_test.go)
- [internal/deacon/manager.go](internal/deacon/manager.go)
- [internal/deacon/manager_test.go](internal/deacon/manager_test.go)
- [internal/mayor/manager.go](internal/mayor/manager.go)
- [internal/polecat/session_manager.go](internal/polecat/session_manager.go)
- [internal/polecat/session_manager_test.go](internal/polecat/session_manager_test.go)
- [internal/refinery/manager.go](internal/refinery/manager.go)
- [internal/session/town.go](internal/session/town.go)
- [internal/tmux/tmux.go](internal/tmux/tmux.go)
- [internal/tmux/tmux_test.go](internal/tmux/tmux_test.go)
- [internal/witness/manager.go](internal/witness/manager.go)

</details>



Infrastructure agents are the background processes and autonomous coordinators that maintain the Gas Town workspace. Unlike Polecats, which are transient and task-specific, infrastructure agents are long-lived, managing system health, work dispatch, and automated maintenance.

## System Overview and Startup Sequencing

Gas Town uses a layered startup model to ensure data availability before agent orchestration begins. The primary entry points for starting the system are `gt start` and `gt up`.

*   **`gt up`**: The idempotent "boot" command. It ensures all infrastructure services (Dolt, Daemon, Deacon, Mayor, Witnesses, Refineries) are running [internal/cmd/up.go:120-144](). It performs rig discovery and can restore Crew and Polecat sessions if the `--restore` flag is provided [internal/cmd/up.go:149-152]().
*   **`gt start`**: Launches the primary town-level coordinators (Deacon and Mayor) [internal/cmd/start.go:62-66](). Other agents like Witnesses and Refineries are typically started lazily by the coordinators as needed, though they can be forced with the `--all` flag [internal/cmd/start.go:67-68]().

### Startup Dependency Graph

The following diagram illustrates the boot sequence and process ownership:

**Infrastructure Startup Flow**
```mermaid
graph TD
    subgraph "Host_OS"
        A["gt_up"] --> B["doltserver_DoltServerManager"]
        B --> C["daemon_Daemon_Go_Process"]
        C --> D["deacon_Manager_Tmux_Agent"]
        C --> E["mayor_Manager_Tmux_Agent"]
    end

    subgraph "Tmux_Server"
        D --> F["mol_deacon_patrol"]
        E --> G["Work_Dispatcher"]
        H["witness_Manager_Per_Rig"]
        I["refinery_Manager_Per_Rig"]
    end

    C -- "Heartbeat_Poke" --> D
    D -- "Patrols" --> H
    D -- "Patrols" --> I
    H -- "Spawns" --> J["Polecats"]
```
**Sources:** [internal/cmd/up.go:161-220](), [internal/daemon/daemon.go:48-51](), [internal/cmd/start.go:62-68](), [internal/cmd/up.go:211-225]()

---

## The Daemon (`internal/daemon`)

The `Daemon` is a background Go process (not an LLM agent) that serves as the "watchdog of the watchdog." It is the only process that remains active outside of `tmux` to ensure the infrastructure agents themselves haven't crashed or entered a zombie state.

### Key Responsibilities
1.  **Heartbeat Monitoring**: It maintains a loop that pokes the Deacon and Mayor to ensure they are responsive [internal/daemon/daemon.go:48-52](). It tracks `mayorZombieCount` to debounce transient gaps during handoffs before triggering a restart [internal/daemon/daemon.go:114-118]().
2.  **Mass-Death Detection**: Tracks recent session deaths in `recentDeaths`. If more than 3 sessions die within 30 seconds (`massDeathThreshold`), it triggers alerts to prevent infinite restart loops [internal/daemon/daemon.go:70-72](), [internal/daemon/daemon.go:143-146]().
3.  **Lifecycle Request Processing**: Monitors the `deacon/` mail inbox for `LIFECYCLE` messages (e.g., `restart`, `shutdown`, `cycle`) and executes them [internal/daemon/lifecycle.go:41-104]().
4.  **Automated Maintenance**: Manages scheduled tasks like JSONL git backups, Dolt compaction via `KRCPruner`, and log rotation via `lumberjack` [internal/daemon/daemon.go:52-63](), [internal/daemon/daemon.go:164-171]().

### Data Flow: Lifecycle Requests
The Daemon uses a "Claim then Execute" pattern for processing lifecycle mail to prevent re-processing stale requests [internal/daemon/lifecycle.go:90-93]().

| Step | Action | Entity |
| :--- | :--- | :--- |
| 1 | Fetch mail from `deacon/` inbox | `gt mail inbox --identity deacon/ --json` [internal/daemon/lifecycle.go:43-44]() |
| 2 | Parse `LIFECYCLE:` subject and JSON body | `LifecycleBody` [internal/daemon/lifecycle.go:108-110]() |
| 3 | **Delete message** | `d.closeMessage(msg.ID)` [internal/daemon/lifecycle.go:94-97]() |
| 4 | Execute action (Kill/Restart) | `d.executeLifecycleAction()` [internal/daemon/lifecycle.go:161-163]() |

**Sources:** [internal/daemon/lifecycle.go:41-104](), [internal/daemon/lifecycle.go:160-183](), [internal/daemon/daemon.go:52-119]()

---

## The Deacon (`internal/deacon`)

The Deacon ("Daemon Beacon") is the town-level LLM watchdog. While the Daemon handles process-level health, the Deacon handles **logical health** and cross-rig coordination [internal/cmd/deacon.go:38-49]().

### Patrol and Health Checks
The Deacon runs the `mol-deacon-patrol` formula. It performs "health rounds" by sending `HEALTH_CHECK` nudges to other agents and waiting for a response update in their respective agent beads [internal/cmd/deacon.go:122-147]().

*   **Stuck Detection**: If an agent fails to respond to a health check N times (default 3), the Deacon recommends or executes a `force-kill` [internal/cmd/deacon.go:130-140]().
*   **Zombie Mitigation**: It distinguishes between a `tmux` session being alive and the actual agent process (e.g., Claude) being responsive using `CheckSessionHealth` [internal/witness/manager.go:45-54](), [internal/tmux/tmux.go:77-79]().
*   **Stale Hook Cleanup**: Finds beads stuck in `hooked` status where the assigned agent is no longer alive and unhooks them to allow other agents to claim the work [internal/cmd/deacon.go:187-201]().

**Sources:** [internal/cmd/deacon.go:38-49](), [internal/cmd/deacon.go:122-147](), [internal/witness/manager.go:45-54](), [internal/tmux/tmux.go:76-79]()

---

## The Mayor (`internal/mayor`)

The Mayor is the global coordinator for work dispatch. It acts as the central brain for the Town, resolving where work should be routed.

### Core Functions
*   **Work Dispatch**: Routes `Beads` to specific Rigs based on `routes.jsonl` configuration [internal/daemon/daemon.go:35-38]().
*   **Global Coordination**: Manages town-wide state that isn't rig-specific, such as account quotas and global settings [internal/cmd/start.go:65-66]().
*   **Lazy Activation**: When new work arrives, the Mayor (via the Daemon/Deacon) ensures the target Rig's Witness is awake to handle the task [internal/cmd/start.go:67-68]().

**Sources:** [internal/cmd/start.go:62-66](), [internal/daemon/daemon.go:35-38]()

---

## E-Stop and Safety Mechanisms

Gas Town implements a global "Emergency Stop" (E-Stop) to halt all autonomous activity immediately.

### E-Stop Implementation
The system monitors for an `ESTOP` signal. The Daemon stops spawning new agents when an E-Stop condition is detected [internal/daemon/daemon.go:31-31](). The Deacon can also be manually paused to prevent patrol actions [internal/cmd/deacon.go:203-218]().

### Mass Death and Backoff
The Daemon tracks `restartTracker` with exponential backoff to prevent crash loops where agents are repeatedly killed and restarted [internal/daemon/daemon.go:93-94]().

**Sources:** [internal/daemon/daemon.go:31-31](), [internal/cmd/deacon.go:203-218](), [internal/daemon/daemon.go:93-94]()

---

## IDE Integration: ACP and Headless Mode

For integration with IDEs or sandboxed environments, Gas Town provides mechanisms for headless execution and proxying.

### Headless Execution and Readiness
*   **`gt prime --hook`**: Used within agent startup (SessionStart hook) to initialize the environment and set the `GT_AGENT_READY` environment variable in the tmux session [internal/tmux/tmux.go:192-196]().
*   **ZFC (Zero Filesystem Coordination)**: Infrastructure agents rely on the `tmux` session existence as the source of truth for running state, avoiding brittle PID files [internal/witness/manager.go:33-36]().
*   **Deep Kill**: `KillSessionWithProcesses` ensures that all descendant processes (like shell tools spawned by an LLM) are terminated alongside the agent session [internal/daemon/lifecycle.go:188-191](), [internal/tmux/tmux.go:350-355]().

### Code Entity Mapping
The following diagram maps high-level infrastructure concepts to their implementation in the Go source code.

**Infrastructure Code Mapping**
```mermaid
classDiagram
    class Daemon {
        <<Go Struct>>
        +ProcessLifecycleRequests()
        +heartbeatLoop()
        -deathsMu sync_Mutex
        -restartTracker *RestartTracker
    }
    class DeaconManager {
        <<Go Struct>>
        +Start()
        +IsHealthy()
        +SessionName()
    }
    class Tmux {
        <<Go Struct>>
        +NewSession()
        +KillSessionWithProcesses()
        +CheckSessionHealth()
        +SetEnvironment()
    }
    class LifecycleRequest {
        <<Go Struct>>
        +Action LifecycleAction
        +From string
    }

    Daemon --> Tmux : "Manages_processes"
    Daemon ..> LifecycleRequest : "Parses_from_mail"
    DeaconManager --> Tmux : "Uses_for_session_truth"
```
**Sources:** [internal/daemon/daemon.go:52-119](), [internal/tmux/tmux.go:183-205](), [internal/daemon/lifecycle.go:106-110](), [internal/witness/manager.go:32-36]()

---

# Page: Witness and Refinery: Per-Rig Supervisors

# Witness and Refinery: Per-Rig Supervisors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/beads/status.go](internal/beads/status.go)
- [internal/beads/status_test.go](internal/beads/status_test.go)
- [internal/cmd/convoy_notification_test.go](internal/cmd/convoy_notification_test.go)
- [internal/cmd/deacon.go](internal/cmd/deacon.go)
- [internal/cmd/refinery_test.go](internal/cmd/refinery_test.go)
- [internal/cmd/witness_test.go](internal/cmd/witness_test.go)
- [internal/crew/manager.go](internal/crew/manager.go)
- [internal/daemon/daemon.go](internal/daemon/daemon.go)
- [internal/daemon/lifecycle.go](internal/daemon/lifecycle.go)
- [internal/daemon/polecat_health_test.go](internal/daemon/polecat_health_test.go)
- [internal/deacon/manager.go](internal/deacon/manager.go)
- [internal/deacon/manager_test.go](internal/deacon/manager_test.go)
- [internal/formula/formulas/mol-deacon-patrol.formula.toml](internal/formula/formulas/mol-deacon-patrol.formula.toml)
- [internal/formula/formulas/mol-refinery-patrol.formula.toml](internal/formula/formulas/mol-refinery-patrol.formula.toml)
- [internal/formula/formulas/mol-witness-patrol.formula.toml](internal/formula/formulas/mol-witness-patrol.formula.toml)
- [internal/formula/patrol_backoff_test.go](internal/formula/patrol_backoff_test.go)
- [internal/polecat/session_manager.go](internal/polecat/session_manager.go)
- [internal/polecat/session_manager_test.go](internal/polecat/session_manager_test.go)
- [internal/refinery/batch.go](internal/refinery/batch.go)
- [internal/refinery/batch_test.go](internal/refinery/batch_test.go)
- [internal/refinery/engineer.go](internal/refinery/engineer.go)
- [internal/refinery/engineer_anomalies_test.go](internal/refinery/engineer_anomalies_test.go)
- [internal/refinery/engineer_pr_merge_test.go](internal/refinery/engineer_pr_merge_test.go)
- [internal/refinery/engineer_test.go](internal/refinery/engineer_test.go)
- [internal/refinery/manager.go](internal/refinery/manager.go)
- [internal/refinery/manager_test.go](internal/refinery/manager_test.go)
- [internal/refinery/types.go](internal/refinery/types.go)
- [internal/refinery/types_test.go](internal/refinery/types_test.go)
- [internal/tmux/tmux.go](internal/tmux/tmux.go)
- [internal/tmux/tmux_test.go](internal/tmux/tmux_test.go)
- [internal/witness/manager.go](internal/witness/manager.go)
- [internal/witness/manager_test.go](internal/witness/manager_test.go)
- [internal/witness/protocol.go](internal/witness/protocol.go)
- [internal/witness/protocol_test.go](internal/witness/protocol_test.go)

</details>



The Witness and Refinery are specialized infrastructure agents that operate at the rig level. While the Mayor coordinates the entire town via the Deacon, these two roles provide the "boots on the ground" oversight for worker agents (Polecats) and the integration of their code into the primary codebase.

## 1. The Witness: Polecat Lifecycle Manager

The Witness acts as the "Pit Boss" for a specific rig. Its primary responsibility is monitoring the health and progress of Polecats, ensuring they don't become "zombies," and facilitating the transition from active work to the merge queue. The Witness is managed via the `witness.Manager` class [internal/witness/manager.go:34-36]().

### 1.1. Persistent Polecat Model (gt-4ac)
Gas Town employs a persistent model where Polecats are not automatically destroyed after completing a task [internal/formula/formulas/mol-witness-patrol.formula.toml:13-15]().
*   **Sandbox Preservation**: When a Polecat finishes work and submits a Merge Request (MR), it transitions to an `idle` state [internal/formula/formulas/mol-witness-patrol.formula.toml:21-23]().
*   **Reuse**: The worktree and environment are preserved so the Polecat can be reused for future tasks or conflict resolution [internal/formula/formulas/mol-witness-patrol.formula.toml:13-15]().
*   **Separation of Concerns**: The Polecat lifecycle (`spawning` → `working` → `mr_submitted` → `idle`) is decoupled from the MR lifecycle (`created` → `queued` → `processed` → `merged`) [internal/formula/formulas/mol-witness-patrol.formula.toml:17-18]().

### 1.2. Zombie Detection and Restart Policy
The Witness performs "Zombie Scans" to detect agents that have crashed or hung without updating their state.
*   **Hung Session Detection**: The `IsHealthy` method uses `tmux.CheckSessionHealth` to detect sessions that haven't produced output within a `maxInactivity` window [internal/witness/manager.go:56-64]().
*   **Restart-First Policy (gt-dsgp)**: The Witness prioritizes restarting sessions over nuking them to prevent data loss [internal/formula/formulas/mol-witness-patrol.formula.toml:31-33]().
*   **Detection Implementation**: `Manager.IsRunning` checks both tmux session existence and agent process liveness to avoid reporting zombie sessions as "running" [internal/witness/manager.go:50-54]().
*   **Mitigation**: If a zombie is detected during startup, the manager waits for a `ZombieKillGracePeriod` before killing the session to avoid TOCTOU races [internal/witness/manager.go:127-143]().

### 1.3. The Witness Patrol Loop
The Witness runs a linear patrol formula `mol-witness-patrol` [internal/formula/formulas/mol-witness-patrol.formula.toml:1-3]().

| Step | Function | Description |
| :--- | :--- | :--- |
| **Inbox Check** | `gt mail drain` | Bulk-drains protocol mail older than 30m [internal/formula/formulas/mol-witness-patrol.formula.toml:36-41](). |
| **Process Cleanups** | `bd mol wisp gc` | Cleans up wisps created by the witness in previous cycles [internal/formula/formulas/mol-witness-patrol.formula.toml:23-27](). |
| **Survey Workers** | `gt patrol scan` | Discovers completion via agent bead metadata (gt-w0br) [internal/formula/formulas/mol-witness-patrol.formula.toml:65-68](). |
| **Check Refinery** | `gt session status` | Monitors the health of the rig's refinery agent [internal/formula/formulas/mol-witness-patrol.formula.toml:57-58](). |

Sources: [internal/witness/manager.go:34-102](), [internal/formula/formulas/mol-witness-patrol.formula.toml:1-75](), [internal/tmux/tmux.go:300-320]()

---

## 2. The Refinery: Merge Queue Processor

The Refinery is the "Engineer" of the rig, responsible for serializing merges to the target branches (e.g., `main` or integration branches) [internal/formula/formulas/mol-refinery-patrol.formula.toml:1-4](). It is implemented by the `refinery.Manager` [internal/refinery/manager.go:38-42]().

### 2.1. Merge Strategies
The Refinery supports multiple strategies configured via `MergeQueueConfig.MergeStrategy` [internal/refinery/engineer.go:163-166]():
*   **Direct**: Squash merge followed by a direct `git push` to the remote [internal/refinery/engineer.go:163-164]().
*   **PR**: Uses the VCS provider's merge API (e.g., GitHub) which respects branch protection rules [internal/refinery/engineer.go:164-165]().
*   **Local**: Merges within the local repository but does not push (`AutoPush: false`) [internal/refinery/engineer.go:157-161]().

### 2.2. Quality Gates and Validation
Refinery implements `GateConfig` to define quality gates [internal/refinery/engineer.go:74-87]().
*   **Pre-Merge Phase**: Runs before the squash merge on the source branch [internal/refinery/engineer.go:63-65]().
*   **Post-Squash Phase**: Runs after the squash merge but before pushing to validate the actual combined code [internal/refinery/engineer.go:67-71]().
*   **Parallel Execution**: Gates can be configured to run concurrently via `GatesParallel` [internal/refinery/engineer.go:141-143]().

### 2.3. The Refinery Workflow
The Refinery follows a strict sequential process for every MR in the queue, managed by the `mol-refinery-patrol` formula.

**Refinery Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Wait for Work"] --> B["Claim MR"]
        B --> C["Run Quality Gates"]
        C --> D["Merge and Push"]
    end

    subgraph "Code Entity Space"
        B1["gt mq list"] --> B2["refinery.Manager.Start"]
        B2 --> C1["GateConfig (Phase: pre-merge)"]
        C1 --> C2["GateConfig (Phase: post-squash)"]
        C2 -- "Success" --> D1["git.Push (AutoPush: true)"]
        C2 -- "Failure" --> D2["gt mail send FIX_NEEDED"]
    end

    A --- B1
    B --- B2
    C --- C1
    D --- D1
```
Sources: [internal/refinery/engineer.go:58-180](), [internal/refinery/manager.go:108-165](), [internal/formula/formulas/mol-refinery-patrol.formula.toml:8-35]()

---

## 3. Message Protocol and Coordination

Supervisors communicate using protocol messages routed via the `gt mail` system.

### 3.1. The Merge Protocol Loop
1.  **MERGE_READY**: Sent by the **Witness** to the **Refinery** when a Polecat finishes a task and an MR is ready for processing [internal/formula/formulas/mol-refinery-patrol.formula.toml:15-16]().
2.  **MERGED**: Sent by the **Refinery** back to the **Witness** after a successful integration. This signals the Witness to close the cleanup wisp [internal/formula/formulas/mol-refinery-patrol.formula.toml:27-28]().
3.  **FIX_NEEDED**: Sent by the **Refinery** directly to the **Polecat** if validation (tests/gates) fails. The Polecat fixes the code in-place [internal/formula/formulas/mol-refinery-patrol.formula.toml:31-41]().

### 3.2. Lifecycle Request Handling
The **Deacon** (via the `Daemon`) processes lifecycle requests sent by agents [internal/daemon/lifecycle.go:42-47]().
*   **ActionRestart**: Kills the session and restarts it [internal/daemon/lifecycle.go:197-204]().
*   **ActionShutdown**: Uses `KillSessionWithProcesses` to ensure deep cleanup of subagent processes [internal/daemon/lifecycle.go:186-195]().

**Supervisor Coordination Diagram**
```mermaid
sequenceDiagram
    participant P as "Polecat (internal/polecat)"
    participant W as "Witness (internal/witness)"
    participant R as "Refinery (internal/refinery)"
    participant D as "Deacon (internal/daemon)"

    P->>W: POLECAT_DONE (via gt done)
    W->>R: MERGE_READY (mail)
    Note over R: refinery.Manager.Status()
    R->>R: Run Gates (GateConfig)
    alt Success
        R->>W: MERGED (mail)
        W->>W: nuke transient state
    else Failure
        R->>P: FIX_NEEDED (mail)
        Note over P: Resumes work
    end
    P->>D: LIFECYCLE:RESTART (mail)
    D->>D: daemon.restartSession()
```
Sources: [internal/daemon/lifecycle.go:162-215](), [internal/formula/formulas/mol-refinery-patrol.formula.toml:8-35](), [internal/witness/manager.go:110-148]()

---

## 4. Idle Effort Tuning (Abbreviated Patrols)

To save tokens and reduce load, supervisors support an **Abbreviated Patrol Mode** [internal/formula/formulas/mol-witness-patrol.formula.toml:77-79]().

*   **Trigger**: When the `await-signal` or `await-event` tool detects no activity, it outputs `EFFORT: reduced` [internal/formula/formulas/mol-witness-patrol.formula.toml:77-79]().
*   **Behavior**:
    *   **Witness**: Runs `gt mail drain` only. Skips cleanups, queue health analysis, and orphaned bead detection [internal/formula/formulas/mol-witness-patrol.formula.toml:81-91]().
    *   **Refinery**: Performs a quick `gt mq list`. If empty, skips rebase, tests, and merge steps [internal/formula/formulas/mol-refinery-patrol.formula.toml:93-104]().
    *   **Deacon**: Skips orphan-process-cleanup, gate-evaluation, health-scans, and zombie-scans [internal/formula/formulas/mol-deacon-patrol.formula.toml:40-69]().
*   **Goal**: Idle cycles should burn approximately 10% of the tokens used by a full patrol cycle [internal/formula/formulas/mol-deacon-patrol.formula.toml:73-73]().

Sources: [internal/formula/formulas/mol-witness-patrol.formula.toml:77-105](), [internal/formula/formulas/mol-refinery-patrol.formula.toml:91-108](), [internal/formula/formulas/mol-deacon-patrol.formula.toml:38-73]()

---

# Page: Polecats: Worker Agent Lifecycle

# Polecats: Worker Agent Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/CLEANUP.md](docs/CLEANUP.md)
- [docs/concepts/polecat-lifecycle.md](docs/concepts/polecat-lifecycle.md)
- [docs/design/persistent-polecat-pool.md](docs/design/persistent-polecat-pool.md)
- [docs/design/polecat-lifecycle-patrol.md](docs/design/polecat-lifecycle-patrol.md)
- [docs/examples/hanoi-demo.md](docs/examples/hanoi-demo.md)
- [docs/glossary.md](docs/glossary.md)
- [internal/beads/beads.go](internal/beads/beads.go)
- [internal/beads/beads_agent.go](internal/beads/beads_agent.go)
- [internal/beads/beads_test.go](internal/beads/beads_test.go)
- [internal/beads/fields.go](internal/beads/fields.go)
- [internal/beads/fields_test.go](internal/beads/fields_test.go)
- [internal/cmd/namepool.go](internal/cmd/namepool.go)
- [internal/cmd/polecat.go](internal/cmd/polecat.go)
- [internal/cmd/polecat_check_recovery_test.go](internal/cmd/polecat_check_recovery_test.go)
- [internal/cmd/polecat_helpers.go](internal/cmd/polecat_helpers.go)
- [internal/cmd/polecat_list_state_test.go](internal/cmd/polecat_list_state_test.go)
- [internal/doctor/disk_space_check.go](internal/doctor/disk_space_check.go)
- [internal/doctor/disk_space_check_test.go](internal/doctor/disk_space_check_test.go)
- [internal/doctor/stalled_polecat_check.go](internal/doctor/stalled_polecat_check.go)
- [internal/doctor/stalled_polecat_check_test.go](internal/doctor/stalled_polecat_check_test.go)
- [internal/polecat/active_mr.go](internal/polecat/active_mr.go)
- [internal/polecat/active_mr_test.go](internal/polecat/active_mr_test.go)
- [internal/polecat/manager.go](internal/polecat/manager.go)
- [internal/polecat/manager_test.go](internal/polecat/manager_test.go)
- [internal/polecat/namepool.go](internal/polecat/namepool.go)
- [internal/polecat/namepool_test.go](internal/polecat/namepool_test.go)
- [internal/polecat/reuse.go](internal/polecat/reuse.go)
- [internal/polecat/reuse_test.go](internal/polecat/reuse_test.go)
- [internal/polecat/types.go](internal/polecat/types.go)
- [internal/polecat/types_test.go](internal/polecat/types_test.go)
- [internal/polecat/workstate.go](internal/polecat/workstate.go)
- [internal/polecat/workstate_test.go](internal/polecat/workstate_test.go)
- [internal/witness/handlers.go](internal/witness/handlers.go)
- [internal/witness/handlers_test.go](internal/witness/handlers_test.go)

</details>



Polecats are the primary worker agents in Gas Town, responsible for executing tasks assigned via the **Sling** dispatch engine. Unlike infrastructure agents (Mayor, Deacon), Polecats operate within isolated git worktrees and follow a specific lifecycle governed by the **Witness** supervisor.

## 1. Persistent Identity vs. Ephemeral Sessions

The Polecat model balances state persistence with execution isolation. Each polecat is defined by two distinct layers:

1.  **Persistent Identity**: A polecat has a permanent **Agent Bead** and a "CV" (Curriculum Vitae) chain that tracks its work history across multiple assignments [internal/cmd/polecat.go:39-42]().
2.  **Ephemeral Sessions**: The execution environment (tmux session and LLM runtime process) is typically spawned for a specific task and can be recycled or "compacted" without losing the underlying work in the git worktree [internal/cmd/polecat.go:55-57]().

### Polecat State Machine
A polecat's lifecycle is tracked via the `AgentState` field in the Agent Bead description [internal/beads/beads_agent.go:41](). The system uses these states to determine if a polecat is available for work or needs recovery.

| State | Description |
| :--- | :--- |
| `working` | Actively executing a task (hooked to a wisp/bead) [internal/cmd/polecat.go:69](). |
| `idle` | Work completed, session killed, sandbox preserved for reuse [internal/beads/beads_agent.go:41](). |
| `done` | Completed work, waiting for cleanup or merge queue processing [internal/cmd/polecat.go:70](). |
| `stuck` | Agent explicitly signaled it needs assistance (e.g., via `gt mail`) [internal/cmd/polecat.go:71](). |
| `spawning` | Initializing worktree and session [internal/beads/beads_agent.go:41](). |
| `nuked` | Session ended and worktree destroyed; identity persists [internal/cmd/polecat.go:48](). |

**Sources:** [internal/cmd/polecat.go:39-71](), [internal/beads/beads_agent.go:38-60]().

---

## 2. NamePool and Theming

Polecats are assigned unique names from a `NamePool` to provide human-readable identifiers for tmux sessions and git branches [internal/polecat/manager.go:171-186]().

### Theme Resolution
Names are drawn from themed lists. The default theme is **mad-max** [internal/polecat/namepool.go:26](). Rigs can override this in `settings/config.json` via the `namepool` field [internal/polecat/manager.go:162-163]().

*   **Built-in Themes**: Managed by `BuiltinThemes` map, including `mad-max`, `minerals`, and `wasteland` [internal/polecat/namepool.go:45-82]().
*   **Overflow Handling**: If the themed pool is exhausted, the system falls back to numeric numbering (e.g., `gt-rig-51`) based on the `MaxSize` setting [internal/polecat/namepool.go:90-112]().
*   **Reserved Names**: Names like `witness`, `mayor`, and `refinery` are reserved for infrastructure and never assigned to polecats [internal/polecat/namepool.go:33-42]().

**Sources:** [internal/polecat/manager.go:145-192](), [internal/polecat/namepool.go:18-115]().

---

## 3. Worktree Provisioning

When a polecat is spawned, the `Manager` handles the creation of a dedicated git worktree and initializes its metadata [internal/polecat/manager.go:135-142]().

### Implementation Flow
The `Manager` coordinates the following:
1.  **Beads Resolution**: Determines the correct `.beads` directory for the rig using `beads.ResolveBeadsDir` [internal/polecat/manager.go:149-150]().
2.  **Deterministic IDs**: Uses the `townRoot` to ensure agent bead IDs (e.g., `gt-rig-polecat-Name`) are consistent across different call sites [internal/polecat/manager.go:152-157]().
3.  **Agent Bead Creation**: Creates a bead with `role_type: polecat` and structured fields for state tracking [internal/beads/beads_agent.go:203-205]().
4.  **Branching**: Generates unique branches for work. `gt done` records this branch in the `Branch` field of the `AgentFields` for later verification [internal/beads/beads_agent.go:55]().

### Polecat Provisioning Diagram
This diagram shows the relationship between the `Manager` class and the resulting filesystem and database entities.

```mermaid
graph TD
    M["Manager (internal/polecat/manager.go)"] --> |"NewNamePoolWithConfig()"| NP["NamePool"]
    M --> |"CreateAgentBead()"| AB["Agent Bead (Dolt DB)"]
    M --> |"git worktree add"| WT["Worktree (polecats/name/rig/)"]
    AB --> |"AgentFields"| AF["Structured Description Fields"]
    
    subgraph "Filesystem Space"
        WT
        NP
    end
    
    subgraph "Data Layer (Dolt)"
        AB
        AF
    end
    
    subgraph "Code Entity Space"
        M
    end
```

**Sources:** [internal/polecat/manager.go:141-189](), [internal/beads/beads_agent.go:38-60](), [internal/beads/beads_agent.go:203-210]().

---

## 4. Session Management via tmux

Gas Town uses **tmux** as the execution substrate. This allows agents to remain active if the user disconnects and provides a mechanism for the Witness to monitor process liveness [internal/cmd/polecat.go:55-57]().

### Session Lifecycle and Monitoring
1.  **Session Naming**: Sessions are named based on the rig and polecat name (e.g., `gt-rig-p-toast`) [internal/cmd/polecat.go:128-133]().
2.  **Cleanup Status**: Polecats self-report their git state (e.g., `clean`, `has_uncommitted`, `has_unpushed`) in the `CleanupStatus` field of their agent bead [internal/beads/beads_agent.go:43]().
3.  **Liveness Detection**: The Witness uses `HungSessionThreshold` (defaulting to 30 minutes of inactivity) to identify stalled agents [internal/witness/handlers.go:32-35]().
4.  **Zombie Detection**: `ZombieResult` tracks sessions that are dead but still marked as `working` in the beads database, triggering recovery [internal/witness/handlers_test.go:206-217]().

**Sources:** [internal/witness/handlers.go:32-35](), [internal/beads/beads_agent.go:43](), [internal/witness/handlers_test.go:206-217]().

---

## 5. Persistent Polecat Reuse

To minimize overhead, Gas Town implements a **Persistent Polecat Pool** where worktrees are preserved after completion [internal/witness/handlers.go:147-152]().

1.  **Idle State**: When work is completed, the polecat transitions to `idle` instead of being destroyed [internal/witness/handlers.go:149]().
2.  **Safety Verification**: Before a polecat is reused or nuked, the system runs `checkPolecatSafety` to ensure no unpushed commits or uncommitted files exist [internal/cmd/polecat_helpers.go:99-104]().
3.  **MR Independence**: The merge request lifecycle continues in the **Refinery** while the polecat is freed for new tasks [internal/witness/handlers.go:150-152]().

**Sources:** [internal/witness/handlers.go:147-152](), [internal/cmd/polecat_helpers.go:99-130]().

---

## 6. Safety Caps and Circuit Breakers

To prevent resource exhaustion and "infinite loop" failures, several safety mechanisms are enforced.

### Safety Checks
Before destructive operations (like `gt polecat nuke`), the system evaluates:
*   **Cleanup Status**: Blocks if `cleanup_status` is dirty (e.g., `has_unpushed`) [internal/cmd/polecat_helpers.go:163-182]().
*   **Hook Integrity**: Blocks if there is active work on the agent's `hook_bead` [internal/cmd/polecat_helpers.go:185-198]().
*   **Active MRs**: Blocks if there is an open merge request associated with the polecat's branch [internal/cmd/polecat_helpers.go:200-205]().
*   **Dolt Health**: Retries transient Dolt errors (optimistic locks) using exponential backoff, but fails fast on configuration errors (e.g., "no such table") [internal/polecat/manager.go:73-112]().

### Safety Logic Diagram
This diagram maps the safety checks performed in `internal/cmd/polecat_helpers.go` to the operational flow.

```mermaid
flowchart TD
    Op["Destructive Operation (Nuke/Remove)"] --> BeadCheck["GetAgentBead()"]
    BeadCheck --> StatusCheck["Verify CleanupStatus == clean"]
    StatusCheck --> HookCheck["Verify HookBead == null"]
    HookCheck --> MRCheck["Verify ActiveMR == null"]
    MRCheck --> GitCheck["getGitState() Fallback"]
    GitCheck --> Result["Proceed or Block with Reasons"]
    
    subgraph "Safety Checks (internal/cmd/polecat_helpers.go)"
        StatusCheck
        HookCheck
        MRCheck
        GitCheck
    end
```

**Sources:** [internal/cmd/polecat_helpers.go:99-210](), [internal/polecat/manager.go:37-112]().

---

# Page: Crew Workspaces and Dog Agents

# Crew Workspaces and Dog Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/overview.md](docs/overview.md)
- [internal/cmd/crew.go](internal/cmd/crew.go)
- [internal/cmd/crew_at.go](internal/cmd/crew_at.go)
- [internal/cmd/crew_helpers.go](internal/cmd/crew_helpers.go)
- [internal/cmd/crew_lifecycle.go](internal/cmd/crew_lifecycle.go)
- [internal/cmd/crew_maintenance.go](internal/cmd/crew_maintenance.go)
- [internal/cmd/crew_status.go](internal/cmd/crew_status.go)
- [internal/cmd/crew_status_test.go](internal/cmd/crew_status_test.go)
- [internal/cmd/dog.go](internal/cmd/dog.go)
- [internal/cmd/dog_test.go](internal/cmd/dog_test.go)
- [internal/cmd/dolt_dsn.go](internal/cmd/dolt_dsn.go)
- [internal/cmd/dolt_dsn_test.go](internal/cmd/dolt_dsn_test.go)
- [internal/cmd/dolt_flatten.go](internal/cmd/dolt_flatten.go)
- [internal/cmd/dolt_rebase.go](internal/cmd/dolt_rebase.go)
- [internal/cmd/health.go](internal/cmd/health.go)
- [internal/cmd/maintain.go](internal/cmd/maintain.go)
- [internal/cmd/maintain_test.go](internal/cmd/maintain_test.go)
- [internal/cmd/mayor.go](internal/cmd/mayor.go)
- [internal/cmd/patrol_new.go](internal/cmd/patrol_new.go)
- [internal/cmd/patrol_report.go](internal/cmd/patrol_report.go)
- [internal/cmd/patrol_test.go](internal/cmd/patrol_test.go)
- [internal/cmd/refinery.go](internal/cmd/refinery.go)
- [internal/cmd/session.go](internal/cmd/session.go)
- [internal/cmd/sling_dog.go](internal/cmd/sling_dog.go)
- [internal/cmd/sling_dog_test.go](internal/cmd/sling_dog_test.go)
- [internal/cmd/start.go](internal/cmd/start.go)
- [internal/cmd/up.go](internal/cmd/up.go)
- [internal/cmd/up_test.go](internal/cmd/up_test.go)
- [internal/cmd/warrant.go](internal/cmd/warrant.go)
- [internal/cmd/warrant_test.go](internal/cmd/warrant_test.go)
- [internal/cmd/witness.go](internal/cmd/witness.go)
- [internal/daemon/compactor_dog.go](internal/daemon/compactor_dog.go)
- [internal/dog/health.go](internal/dog/health.go)
- [internal/dog/health_test.go](internal/dog/health_test.go)
- [internal/dog/manager.go](internal/dog/manager.go)
- [internal/dog/manager_integration_test.go](internal/dog/manager_integration_test.go)
- [internal/dog/manager_lifecycle_test.go](internal/dog/manager_lifecycle_test.go)
- [internal/dog/manager_test.go](internal/dog/manager_test.go)
- [internal/dog/session_manager.go](internal/dog/session_manager.go)
- [internal/dog/types.go](internal/dog/types.go)
- [internal/formula/formulas/mol-dog-compactor.formula.toml](internal/formula/formulas/mol-dog-compactor.formula.toml)
- [internal/mayor/manager.go](internal/mayor/manager.go)
- [internal/templates/roles/dog.md.tmpl](internal/templates/roles/dog.md.tmpl)

</details>



This page details the architecture and lifecycle of **Crew** workspaces (persistent human-managed environments) and **Dog** agents (infrastructure-focused automation helpers). While Polecats are ephemeral and task-specific, Crew and Dogs provide the persistence and cross-rig capabilities required for long-running development and town maintenance.

## Crew Workspaces

Crew workers are persistent workspaces designed for human developers or long-running agent tasks that require stable context. Unlike Polecats, which use git worktrees and are deleted after a task is merged, Crew workers are typically full git clones (or managed worktrees) that persist until explicitly removed [internal/cmd/crew.go:37-43]().

### Core Philosophy and Structure
Crew workspaces are located at `<rig>/crew/<name>/` [internal/cmd/crew.go:66-67](). Each workspace contains:
*   **Full Git Clone/Worktree**: A dedicated copy of the rig's repository [internal/cmd/crew.go:40-41]().
*   **Mail Directory**: A local inbox for `gt mail` delivery [internal/cmd/crew_lifecycle.go:162-163]().
*   **CLAUDE.md**: Custom instructions tailored for the Crew role [internal/cmd/crew.go:69-70]().
*   **Session State**: A dedicated tmux session that can be attached to or detached from without losing process state [internal/cmd/crew_at.go:136-144]().

### Crew Lifecycle Commands
The `gt crew` command suite manages these persistent environments:

| Command | Function | Implementation Note |
| :--- | :--- | :--- |
| `gt crew add` | Creates the workspace | Clones the repo and initializes the agent bead [internal/cmd/crew.go:61-65](). |
| `gt crew start` | Launches the session | Alias for `add` + `at --detached` [internal/cmd/start.go:114-121](). |
| `gt crew at` | Attaches to session | Resolves rig, checks for existing sessions, and injects `AgentEnv` [internal/cmd/crew_at.go:22-100](). |
| `gt crew refresh` | Context cycling | Sends a handoff mail to self and restarts the session [internal/cmd/crew_lifecycle.go:190-210](). |
| `gt crew remove` | Teardown | Deletes workspace and closes/purges the agent bead [internal/cmd/crew_lifecycle.go:26-35](). |
| `gt crew status` | Health check | Shows session state, git status, and mail inbox status [internal/cmd/crew.go:182-187](). |

### Data Flow: Crew Session Initialization
When a user runs `gt crew at <name>`, the system performs a complex environment injection to ensure the agent (usually Claude) has full context of the Gas Town infrastructure.

**Natural Language to Code Entity Space: Crew Initialization**

```mermaid
graph TD
    A["'gt crew at <name>'"] --> B["workspace.FindFromCwd()"]
    B --> C["config.ResolveAccountConfigDir()"]
    C --> D["config.AgentEnv()"]
    D --> E["session.MergeRuntimeLivenessEnv()"]
    E --> F["tmux.NewSession()"]
    F --> G["tmux.SetEnvironment(GT_ROLE, GT_RIG, GT_AGENT, etc.)"]
    G --> H["tmux.SendKeys('gt prime')"]
    
    subgraph "internal/cmd/crew_at.go"
    D
    E
    end
    subgraph "internal/config/agent_env.go"
    D
    end
```

Sources: [internal/cmd/crew_at.go:101-112](), [internal/cmd/crew_at.go:188-197](), [internal/cmd/crew_at.go:202-205](), [internal/cmd/crew_helpers.go:62-65]()

---

## Dog Agents

Dog agents are infrastructure workers managed by the **Deacon**. While "Cats" (Polecats) build features within a single rig, "Dogs" clean up messes and perform cross-rig maintenance [internal/cmd/dog.go:52-55]().

### The Kennel
Dogs reside in a centralized "Kennel" at `~/gt/deacon/dogs/` [internal/cmd/dog.go:64](). Unlike other agents, a Dog has worktrees into **every** configured rig in the town, allowing it to perform operations that span multiple projects simultaneously [internal/cmd/dog.go:61-62]().

### Dog Roles and Helper Tasks
Dogs are typically driven by instructions dispatched by the Deacon.

1.  **Doctor Dog (`doctor_dog`)**: Runs `gt doctor` checks across all rigs and reports system health.
2.  **Compactor Dog (`compactor_dog`)**: Manages Dolt database maintenance. It monitors commit counts and triggers compaction (flatten or surgical rebase) to reclaim disk space [internal/daemon/compactor_dog.go:127-134]().
3.  **Wisp Reaper (`reaper`)**: Cleans up stale "Wisps" (temporary work beads) and old mail to prevent database bloat [internal/cmd/dog.go:57-58]().
4.  **Stuck Agent Dog**: Identifies and clears agents that have crashed or become unresponsive [internal/cmd/dog.go:230-240]().

### Dog Dispatch Mechanism
The `Deacon` orchestrates Dog work by dispatching plugin execution via the `dog` command suite [internal/cmd/dog.go:201-214]().

**Natural Language to Code Entity Space: Dog Dispatch**

```mermaid
graph LR
    subgraph "Deacon Patrol (internal/daemon/)"
        DP["runCompactorDog()"] --> DG["pourDogMolecule()"]
    end
    
    subgraph "Dog Management (internal/dog/)"
        DG --> SM["SessionManager.Start()"]
        SM --> TK["tmux.NewSession(hq-dog-name)"]
    end

    subgraph "Dog Execution (internal/cmd/dog.go)"
        TK --> PR["gt prime"]
        PR --> INST["instructions: 'Check mail and hook'"]
        INST --> DONE["gt dog done"]
    end
```

Sources: [internal/cmd/dog.go:201-224](), [internal/daemon/compactor_dog.go:139-140](), [internal/cmd/dog.go:141-148]()

---

## Infrastructure Maintenance: Reaper and Compactor

Dog agents interact with core maintenance systems to ensure the long-term health of the Gas Town data layer.

### The Compactor Dog Strategy
The `compactor_dog` is a specialized patrol that manages Dolt history. It operates in two modes:
*   **Flatten Mode**: Squashes all history into a single commit. This is safe with concurrent writes [internal/daemon/compactor_dog.go:112-114]().
*   **Surgical Mode**: Performs an interactive rebase to squash old commits while preserving the most recent `N` commits (default 50) [internal/daemon/compactor_dog.go:115-117]().

Compaction is triggered when a database exceeds the `Threshold` (default 2000 commits) [internal/daemon/compactor_dog.go:27-31]().

### The Dog Session Lifecycle
Dogs follow a specific state machine to ensure they are available for dispatch but not consuming resources when idle.

| State | Transition | Description |
| :--- | :--- | :--- |
| `Idle` | `gt dog call` | Dog is in the kennel, ready for work [internal/cmd/dog.go:122-139](). |
| `Working` | `gt dog dispatch` | Dog is assigned a task and its tmux session is active [internal/cmd/dog.go:201-214](). |
| `Done` | `gt dog done` | Dog has completed work; session is terminated and state returns to `Idle` [internal/cmd/dog.go:141-148](). |
| `Stuck` | `gt dog health-check` | Dog is in `Working` state but the agent process or tmux session is dead [internal/cmd/dog.go:233-237](). |

### Dog Health and Hygiene
The `Deacon` performs regular health checks on the "pack" to prevent resource leaks.
*   **Zombie Detection**: Detects dogs marked as `Working` whose tmux session has died [internal/cmd/dog.go:234-235]().
*   **Orphan Detection**: Detects dogs marked as `Idle` that still have an active tmux session [internal/cmd/dog.go:236-237]().
*   **Auto-Clear**: The `--auto-clear` flag allows the Deacon to reset stuck dogs to `Idle` state automatically [internal/cmd/dog.go:41]().

Sources: [internal/cmd/dog.go:228-245](), [internal/daemon/compactor_dog.go:48-65](), [internal/cmd/dog.go:141-158]()

---

# Page: Work Dispatch and Task Management

# Work Dispatch and Task Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cmd/done.go](internal/cmd/done.go)
- [internal/cmd/done_test.go](internal/cmd/done_test.go)
- [internal/cmd/polecat_git_state_test.go](internal/cmd/polecat_git_state_test.go)
- [internal/cmd/polecat_spawn.go](internal/cmd/polecat_spawn.go)
- [internal/cmd/sling.go](internal/cmd/sling.go)
- [internal/cmd/sling_batch.go](internal/cmd/sling_batch.go)
- [internal/cmd/sling_dispatch.go](internal/cmd/sling_dispatch.go)
- [internal/cmd/sling_formula.go](internal/cmd/sling_formula.go)
- [internal/cmd/sling_helpers.go](internal/cmd/sling_helpers.go)
- [internal/cmd/sling_helpers_test.go](internal/cmd/sling_helpers_test.go)
- [internal/cmd/sling_target.go](internal/cmd/sling_target.go)
- [internal/cmd/sling_test.go](internal/cmd/sling_test.go)
- [internal/daemon/daemon_test.go](internal/daemon/daemon_test.go)
- [internal/daemon/patrol_rigs_filter_test.go](internal/daemon/patrol_rigs_filter_test.go)
- [internal/git/git.go](internal/git/git.go)
- [internal/git/git_test.go](internal/git/git_test.go)
- [internal/rig/overlay.go](internal/rig/overlay.go)
- [internal/rig/overlay_test.go](internal/rig/overlay_test.go)

</details>



This section provides a high-level overview of how work flows through Gas Town, from initial assignment to final merge. The system is built on a "propulsion" principle: once work is assigned to an agent's "hook," that agent is responsible for its execution and progression. [internal/cmd/sling.go:99-100]()

The work lifecycle typically follows this path:
1.  **Creation**: Work is represented as a **Bead** (an issue or task). [internal/beads/beads.go:175-194]()
2.  **Dispatch**: The `gt sling` command assigns a Bead to an agent (a Polecat, Crew member, or Infrastructure agent). [internal/cmd/sling.go:29-38]()
3.  **Execution**: The agent processes the work, often guided by a **Formula** (a structured workflow). [internal/cmd/sling_formula.go:107-108]()
4.  **Completion**: The agent runs `gt done` to signal completion and request a merge. [internal/cmd/done.go:31-43]()
5.  **Integration**: Completed work enters the **Merge Queue** (managed by the **Refinery**) to be landed into the main codebase. [internal/cmd/mq.go:68-73]()

## Work Lifecycle Overview

The following diagram illustrates the transition of work from Natural Language Space (instructions/tasks) into the Code Entity Space (Beads, Wisps, and Processes).

**Work Flow: From Sling to Done**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["User Task / Issue"]
        Instructions["--args 'natural language instructions'"]
    end

    subgraph "Code Entity Space"
        Sling["'gt sling' (Command)"]
        Bead["Base Bead (Issue)"]
        Wisp["Wisp (Formula Instance)"]
        Polecat["Polecat (Worker Process)"]
        MR["Merge Request Bead"]
        Refinery["Refinery (Merge Manager)"]
    end

    Task -->|Created as| Bead
    Instructions -->|Stored in| Bead
    Sling -->|Cooks/Bonds| Wisp
    Wisp -->|Attached to| Bead
    Bead -->|Assigned to| Polecat
    Polecat -->|Executes 'gt done'| MR
    MR -->|Processed by| Refinery
    Refinery -->|Merges to| Main[("Main Branch")]

```
Sources: [internal/cmd/sling.go:30-62](), [internal/cmd/done.go:36-57](), [internal/cmd/mq_submit.go:78-83]()

---

## 4.1 Beads: The Work Tracking System
Beads are the foundational unit of work in Gas Town. They are stored in a distributed Dolt database and represent issues, agent states, and merge requests. The system uses a prefix-based routing mechanism (defined in `routes.jsonl`) to determine which Rig owns a particular Bead. [internal/cmd/sling_helpers.go:31-43]()

*   **Data Model**: Includes Issues, Agent Beads, and ephemeral Wisps. [internal/beads/fields.go:15-29]()
*   **Serialization**: Metadata like `attached_molecule`, `dispatched_by`, and `formula_vars` are stored directly in the Bead description fields via key-value pairs. [internal/beads/fields.go:31-107]()
*   **Routing**: The `beads.ResolveBeadsDirForID` utility resolves Bead locations across the Town based on their prefix by reading `routes.jsonl`. [internal/beads/routes.go:27-59](), [internal/cmd/sling_helpers.go:44-55]()
*   **Agent State**: Agent beads track lifecycle states such as `spawning`, `working`, `stuck`, or `nuked` within their description fields. [internal/beads/beads.go:198-201]()

For details, see [Beads: The Work Tracking System](#4.1).

**Sources**: [internal/beads/fields.go:15-29](), [internal/cmd/sling_helpers.go:31-55](), [internal/beads/fields.go:31-107](), [internal/beads/beads.go:198-201]()

---

## 4.2 Sling: Work Dispatch Engine
`gt sling` is the primary entry point for assigning work. It is a unified command that handles target resolution, environment provisioning, and workflow instantiation. [internal/cmd/sling.go:29-38]()

*   **Targeting**: Can dispatch to specific agents, rigs (which auto-spawns a Polecat), or "dogs" (helper agents). [internal/cmd/sling.go:53-61]()
*   **Pipeline**: The "Cook, Wisp, Bond" pipeline takes a high-level **Formula** and creates a concrete execution plan (a Wisp) bonded to a Bead. [internal/cmd/sling_formula.go:107-221]()
*   **Idempotency**: Includes a "Cross-Rig Guard" and locking mechanisms (`tryAcquireSlingBeadLock`) to prevent duplicate assignments or conflicting work across different rigs. [internal/cmd/sling_batch.go:31-66](), [internal/cmd/sling_dispatch.go:100-104]()
*   **Batching**: Supports slinging multiple Beads at once (`runBatchSling`) with concurrency throttling via `--max-concurrent` to protect database integrity and prevent Dolt server overload. [internal/cmd/sling_batch.go:23-29](), [internal/cmd/sling_batch.go:90-107]()

For details, see [Sling: Work Dispatch Engine](#4.2).

**Sources**: [internal/cmd/sling.go:25-107](), [internal/cmd/sling_batch.go:21-66](), [internal/cmd/sling_dispatch.go:59-104]()

---

## 4.3 Convoys: Batched Work Tracking
Convoys provide a logical grouping for related Beads, allowing users to track a "swarm" of agents working toward a single goal.

*   **Auto-Creation**: Slinging a single issue automatically creates a convoy to ensure dashboard visibility unless `--no-convoy` is specified. [internal/cmd/sling.go:39-45]()
*   **Metadata**: Convoy IDs and merge strategies are persisted in the `AttachmentFields` of the dispatched bead. [internal/beads/fields.go:25-27]()
*   **Lifecycle**: Convoys manage the shared context and merge behavior (direct, MR, or local) for all contained beads. [internal/cmd/sling.go:47-51]()

For details, see [Convoys: Batched Work Tracking](#4.3).

**Sources**: [internal/cmd/sling.go:39-45](), [internal/beads/fields.go:25-27]()

---

## 4.4 gt done and the Merge Queue
When a Polecat completes its task, it invokes `gt done`. This initiates a safety-first pipeline that transitions the work from the worker's sandbox to the Rig's integration environment. [internal/cmd/done.go:31-43]()

*   **The `gt done` Pipeline**: Validates git state, detects the source issue ID from the branch name, notifies the **Witness**, and creates a Merge Request (MR) Bead. [internal/cmd/done.go:38-43](), [internal/cmd/mq_submit.go:78-113]()
*   **Refinery & Merge Queue**: The Refinery agent monitors the queue (`gt mq list`), running automated tests and landing MRs according to priority scoring and dependency order. [internal/cmd/mq_list.go:19-53](), [internal/cmd/mq_list.go:143-150]()
*   **Integration Branches**: Supports complex epic workflows where multiple MRs target a shared integration branch before a final "land" to the main branch. [internal/cmd/mq.go:205-218]()

For details, see [gt done and the Merge Queue](#4.4).

**Sources**: [internal/cmd/done.go:36-57](), [internal/cmd/mq_submit.go:78-113](), [internal/cmd/mq_list.go:19-53]()

---

## System Integration Diagram
This diagram maps the CLI commands to the underlying management logic and data structures.

**Work Management: Command to Logic Mapping**
```mermaid
graph LR
    subgraph "CLI Layer"
        C_Sling["'gt sling'"]
        C_Done["'gt done'"]
        C_MQ["'gt mq'"]
    end

    subgraph "Management Logic (Code Entity Space)"
        S_Exec["'executeSling()'"]
        D_Run["'runDone()'"]
        R_Mgr["'RefineryManager'"]
    end

    subgraph "Persistence (Dolt DB)"
        B_Issue[("Issue Bead")]
        B_Wisp[("Wisp Bead")]
        B_MR[("MR Bead")]
    end

    C_Sling --> S_Exec
    S_Exec --> B_Issue
    S_Exec --> B_Wisp
    
    C_Done --> D_Run
    D_Run --> B_MR
    
    C_MQ --> R_Mgr
    R_Mgr --> B_MR

```
Sources: [internal/cmd/sling_dispatch.go:86-104](), [internal/cmd/done.go:91-118](), [internal/cmd/mq_list.go:19-28]()

---

# Page: Beads: The Work Tracking System

# Beads: The Work Tracking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/beads/audit.go](internal/beads/audit.go)
- [internal/beads/bd_subprocess_policy_test.go](internal/beads/bd_subprocess_policy_test.go)
- [internal/beads/beads.go](internal/beads/beads.go)
- [internal/beads/beads_agent.go](internal/beads/beads_agent.go)
- [internal/beads/beads_agent_test.go](internal/beads/beads_agent_test.go)
- [internal/beads/beads_mr.go](internal/beads/beads_mr.go)
- [internal/beads/beads_mr_test.go](internal/beads/beads_mr_test.go)
- [internal/beads/beads_test.go](internal/beads/beads_test.go)
- [internal/beads/beads_types.go](internal/beads/beads_types.go)
- [internal/beads/beads_types_test.go](internal/beads/beads_types_test.go)
- [internal/beads/catalog_test.go](internal/beads/catalog_test.go)
- [internal/beads/database.go](internal/beads/database.go)
- [internal/beads/exec.go](internal/beads/exec.go)
- [internal/beads/handoff.go](internal/beads/handoff.go)
- [internal/beads/handoff_test.go](internal/beads/handoff_test.go)
- [internal/cmd/bd_helpers.go](internal/cmd/bd_helpers.go)
- [internal/cmd/bd_helpers_test.go](internal/cmd/bd_helpers_test.go)
- [internal/cmd/bead.go](internal/cmd/bead.go)
- [internal/cmd/cat.go](internal/cmd/cat.go)
- [internal/cmd/cat_test.go](internal/cmd/cat_test.go)
- [internal/cmd/close.go](internal/cmd/close.go)
- [internal/cmd/close_test.go](internal/cmd/close_test.go)
- [internal/cmd/commit.go](internal/cmd/commit.go)
- [internal/cmd/commit_test.go](internal/cmd/commit_test.go)
- [internal/cmd/show.go](internal/cmd/show.go)
- [internal/cmd/sling_lock_test.go](internal/cmd/sling_lock_test.go)
- [internal/cmd/trail.go](internal/cmd/trail.go)
- [internal/cmd/trail_hooks_test.go](internal/cmd/trail_hooks_test.go)
- [internal/daemon/bd_env.go](internal/daemon/bd_env.go)
- [internal/daemon/bd_env_test.go](internal/daemon/bd_env_test.go)
- [internal/doctor/config_check.go](internal/doctor/config_check.go)
- [internal/doctor/config_check_test.go](internal/doctor/config_check_test.go)
- [internal/lock/flock_unix.go](internal/lock/flock_unix.go)
- [internal/lock/flock_windows.go](internal/lock/flock_windows.go)
- [internal/mail/bd.go](internal/mail/bd.go)
- [internal/mail/bd_test.go](internal/mail/bd_test.go)
- [internal/polecat/manager.go](internal/polecat/manager.go)
- [internal/polecat/manager_test.go](internal/polecat/manager_test.go)

</details>



The Beads system is the foundational work-tracking substrate of Gas Town. It provides a distributed, Git-integrated issue tracking model that governs agent lifecycles, task dispatching, and cross-rig coordination. Unlike traditional centralized trackers, Beads operates as a collection of localized databases (using Dolt) that are synchronized via standard Git protocols or a centralized Dolt server.

## Data Model and Bead Types

The core entity in the system is the **Bead**, represented by the `Issue` struct [internal/beads/beads.go:177-202](). Beads are categorized by their `issue_type` and specific labels.

| Bead Type | `issue_type` | Purpose | Persistence |
| :--- | :--- | :--- | :--- |
| **Task/Issue** | `task` / `bug` | Standard work items created by humans or agents. | Permanent (Git-backed) |
| **Agent Bead** | `agent` | Tracks the lifecycle and state of a specific agent (e.g., `gt-gastown-polecat-Toast`). | Permanent |
| **Wisp** | (Any) | Ephemeral beads used for high-frequency signaling or short-lived state. | Ephemeral (Not in Git) |
| **MR Bead** | `merge-request` | Tracks the status of a code change and its progress through the Refinery. | Permanent |

### The `Issue` Struct
The `Issue` struct is the primary data container. It includes standard fields (Title, Status, Priority) and Gas Town-specific extensions:
- `AcceptanceCriteria`: Parsed from `bd show --json` [internal/beads/beads.go:198-198]().
- `HookBead`: The ID of the work item currently "attached" to an agent's hook [internal/beads/beads.go:201-201]().
- `AgentState`: The runtime state of an agent (e.g., `spawning`, `working`, `done`, `stuck`) [internal/beads/beads.go:202-202]().
- `Ephemeral`: A boolean flag indicating the bead is a "Wisp" and should not be synced to Git [internal/beads/beads.go:195-195]().

Sources: [internal/beads/beads.go:177-202](), [internal/beads/beads_agent.go:38-60]()

## The `bd` CLI and Wrapper

Gas Town interacts with the underlying Beads storage primarily through a Go wrapper (`Beads` struct) that executes the `bd` CLI as a subprocess.

### Subprocess Execution Model
The system relies on `exec.Command` to call the `bd` binary. Key wrapper functions handle environment injection and flag compatibility:
- `BdSupportsAllowStale`: Probes the `bd` binary to see if it supports the `--allow-stale` flag for read-heavy operations [internal/beads/beads.go:56-103]().
- `InjectFlatForListJSON`: Ensures `--flat` is passed to `bd list --json` to avoid tree-formatted output [internal/beads/beads.go:127-147]().
- `IsFlagLikeTitle`: A safety check to prevent CLI flags (like `--help`) from being accidentally saved as bead titles [internal/beads/beads.go:167-174]().
- `bdCmd` Builder: A fluent API for constructing `bd` calls, handling `BD_DOLT_AUTO_COMMIT` and `GT_ROOT` injection [internal/cmd/bd_helpers.go:21-47]().

### Data Flow: CLI to Code
```mermaid
graph TD
    subgraph "GasTown_Go_Code [internal/beads/beads.go]"
        A["Beads.List()"] --> B["exec.Command('bd', 'list', '--json')"]
    end
    subgraph "External_Process"
        B --> C["bd_CLI_Subprocess"]
        C --> D["Dolt_Database"]
    end
    D --> C
    C --> E["JSON_Output"]
    E --> F["json.Unmarshal(Issue)"]
    F --> G["Go_Issue_Objects"]
```
Sources: [internal/beads/beads.go:56-147](), [internal/cmd/bd_helpers.go:21-112](), [internal/beads/beads_test.go:16-24]()

## Routing and Redirects

Beads are distributed across different Rigs. The system uses a routing table and filesystem redirects to manage database access.

- **Prefixes**: Every Rig has a unique prefix (e.g., `gt-` for the main Gas Town rig, `hq-` for the Town HQ). `ExtractPrefix` parses these from IDs [internal/beads/beads_types.go:68-68]().
- **Resolution**: The `ResolveRoutingTarget` function extracts the prefix from a bead ID and looks up the corresponding path in `routes.jsonl` [internal/beads/beads_types.go:57-88]().
- **Redirects**: To support shared databases (e.g., crew members sharing a rig's beads), the system uses `.beads/redirect` files [internal/beads/beads_test.go:91-134]().
- **Cross-Rig Dependencies**: When a bead in Rig A depends on a bead in Rig B, the ID is wrapped as `external:prefix:id` to ensure correct routing. `ExtractIssueID` strips this wrapper for internal use [internal/beads/beads.go:152-160]().

Sources: [internal/beads/beads_types.go:57-88](), [internal/beads/beads.go:152-160](), [internal/beads/beads_test.go:90-134]()

## Agent Bead Lifecycle

Agent beads track the operational state of every agent in the Town. These beads are identified by a canonical ID format: `<prefix>-<rig>-<role>-<name>` (e.g., `gt-gastown-polecat-Toast`) [internal/beads/beads_agent.go:204-205]().

### Field Serialization
Agent state is stored in the bead's **Description** field using a "key: value" format.
- `FormatAgentDescription`: Converts an `AgentFields` struct into the serialized string [internal/beads/beads_agent.go:70-142]().
- `ParseAgentFields`: Reconstructs the struct from the description text [internal/beads/beads_agent.go:145-201]().
- **Fields**: Includes `role_type`, `rig`, `agent_state`, `hook_bead`, and completion metadata like `exit_type`, `mr_id`, and `branch` [internal/beads/beads_agent.go:38-60]().

### State Machine
The `AgentState` field follows a specific progression [internal/beads/beads_agent.go:41-41]():
1. **`spawning`**: The agent process is being initialized.
2. **`working`**: The agent is actively processing its `hook_bead`.
3. **`done`**: The agent has completed its task and is awaiting cleanup.
4. **`stuck`**: The agent has encountered an error or timeout and requires human intervention.
5. **`nuked`**: The agent session has been forcibly terminated.

### Implementation: Agent Bead Synchronization
```mermaid
sequenceDiagram
    participant P as "Polecat_Process"
    participant B as "internal/beads/beads_agent.go"
    participant D as "Dolt_via_bd_CLI"

    P->>B: "UpdateAgentState('working')"
    B->>B: "lockAgentBead(id)"
    Note over B: "Prevents_RMW_races_via_flock.Lock()"
    B->>D: "bd show --json"
    D-->>B: "Current_Description_Text"
    B->>B: "ParseAgentFields() & Update"
    B->>D: "bd update --description '...'"
    B-->>P: "Success"
```
Sources: [internal/beads/beads_agent.go:23-60](), [internal/beads/beads_agent.go:145-201](), [internal/beads/beads_agent.go:23-34]()

## Handoff and Pinned Beads

The system uses specialized "handoff" beads to manage persistent role-based communication and task assignment.

- **Handoff Beads**: Each role has a pinned handoff bead (e.g., "polecat Handoff") [internal/beads/handoff.go:26-28]().
- **Pinned Status**: Handoff beads use a custom `pinned` status to prevent them from being closed during standard cleanup [internal/beads/handoff.go:19-19]().
- **Lifecycle Management**: `GetOrCreateHandoffBead` ensures these communication channels exist for every active role [internal/beads/handoff.go:70-103]().
- **Stale Cleanup**: `CloseStaleHookedMailBeads` removes legacy message beads assigned to an agent ID before starting new sessions [internal/beads/handoff.go:193-214]().

Sources: [internal/beads/handoff.go:17-46](), [internal/beads/handoff.go:70-103](), [internal/beads/handoff.go:193-214]()

## Custom Types and Configuration

The Beads system uses custom Dolt schemas to support agent-specific fields.

- **`EnsureCustomTypes`**: Ensures that the target database has types like `agent`, `rig`, `convoy`, `molecule`, and `merge-request` configured [internal/beads/beads_types.go:90-179]().
- **Sentinels**: To avoid redundant `bd config` calls, Gas Town places sentinel files (`.gt-types-configured`) in the beads directory [internal/beads/beads_types.go:21-23](). If the required types list changes, the sentinel is detected as stale and the database is re-configured [internal/beads/beads_types.go:122-129]().
- **`EnsureCustomStatuses`**: Similarly manages custom status values using a `.gt-statuses-configured` sentinel [internal/beads/beads_types.go:181-187]().
- **Initialization**: If a beads directory is found but uninitialized, `ensureDatabaseInitialized` triggers `bd init --server` [internal/beads/beads_types.go:137-139]().

Sources: [internal/beads/beads_types.go:21-33](), [internal/beads/beads_types.go:90-187](), [internal/beads/beads_types_test.go:135-206]()

---

# Page: Sling: Work Dispatch Engine

# Sling: Work Dispatch Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cmd/capacity_dispatch.go](internal/cmd/capacity_dispatch.go)
- [internal/cmd/capacity_dispatch_test.go](internal/cmd/capacity_dispatch_test.go)
- [internal/cmd/dolt_test_helpers_test.go](internal/cmd/dolt_test_helpers_test.go)
- [internal/cmd/polecat_capacity.go](internal/cmd/polecat_capacity.go)
- [internal/cmd/polecat_capacity_test.go](internal/cmd/polecat_capacity_test.go)
- [internal/cmd/polecat_spawn.go](internal/cmd/polecat_spawn.go)
- [internal/cmd/scheduler.go](internal/cmd/scheduler.go)
- [internal/cmd/scheduler_convoy.go](internal/cmd/scheduler_convoy.go)
- [internal/cmd/scheduler_epic.go](internal/cmd/scheduler_epic.go)
- [internal/cmd/scheduler_integration_test.go](internal/cmd/scheduler_integration_test.go)
- [internal/cmd/sling.go](internal/cmd/sling.go)
- [internal/cmd/sling_batch.go](internal/cmd/sling_batch.go)
- [internal/cmd/sling_dispatch.go](internal/cmd/sling_dispatch.go)
- [internal/cmd/sling_formula.go](internal/cmd/sling_formula.go)
- [internal/cmd/sling_helpers.go](internal/cmd/sling_helpers.go)
- [internal/cmd/sling_helpers_test.go](internal/cmd/sling_helpers_test.go)
- [internal/cmd/sling_schedule.go](internal/cmd/sling_schedule.go)
- [internal/cmd/sling_target.go](internal/cmd/sling_target.go)
- [internal/cmd/sling_test.go](internal/cmd/sling_test.go)
- [internal/scheduler/capacity/dispatch.go](internal/scheduler/capacity/dispatch.go)
- [internal/scheduler/capacity/dispatch_test.go](internal/scheduler/capacity/dispatch_test.go)
- [internal/scheduler/capacity/pipeline.go](internal/scheduler/capacity/pipeline.go)
- [internal/scheduler/capacity/pipeline_test.go](internal/scheduler/capacity/pipeline_test.go)

</details>



The `gt sling` command is the primary work dispatch mechanism in Gas Town [internal/cmd/sling.go:32](). It serves as a unified entry point for assigning tasks to agents, whether they are existing persistent agents (Mayor, Crew), auto-spawned ephemeral workers (Polecats), or infrastructure helpers (Dogs) [internal/cmd/sling.go:33-35]().

## Target Resolution

Sling resolves targets through a hierarchical addressing system [internal/cmd/sling.go:53-61]():

| Target Format | Resolution Result |
| :--- | :--- |
| `gt sling <bead>` | Dispatches to the current agent (Self-Sling) [internal/cmd/sling.go:54](), [internal/cmd/sling_target.go:151-164]() |
| `gt sling <bead> crew` | Dispatches to a Crew worker in the current rig [internal/cmd/sling.go:55]() |
| `gt sling <bead> <rig>` | Auto-spawns a Polecat in the specified rig [internal/cmd/sling.go:56](), [internal/cmd/sling_target.go:201-213]() |
| `gt sling <bead> <rig>/<name>` | Dispatches to a specific named Polecat [internal/cmd/sling.go:57]() |
| `gt sling <bead> mayor` | Dispatches to the Town Mayor [internal/cmd/sling.go:59]() |
| `gt sling <bead> deacon/dogs` | Dispatches to the first available idle Dog agent [internal/cmd/sling.go:60](), [internal/cmd/sling_target.go:168-198]() |

### Cross-Rig Guard
To prevent accidental data corruption or split-brain scenarios, `sling` implements a cross-rig guard [internal/cmd/sling_batch.go:37-38](). It verifies that the bead's prefix (resolved via `routes.jsonl`) matches the target rig's assigned prefix [internal/cmd/sling_batch.go:40-42](). This logic uses `beads.ResolveBeadsDirForID` to map bead IDs to their owning rig directories [internal/cmd/sling_helpers.go:57-58](). The guard can be bypassed using the `--force` flag [internal/cmd/sling_batch.go:60-61](). In the capacity scheduler, this is enforced by the `Validate` function within the `DispatchCycle` [internal/cmd/capacity_dispatch.go:166-168]().

**Sources:** [internal/cmd/sling.go:53-61](), [internal/cmd/sling_batch.go:31-71](), [internal/cmd/sling_helpers.go:45-63](), [internal/cmd/sling_target.go:148-213](), [internal/cmd/capacity_dispatch.go:162-168]()

## Formula-on-Bead Pipeline

When work is dispatched, it often follows a "Formula" — a structured template for agent execution. The pipeline consists of three phases: **Cook**, **Wisp**, and **Bond** [internal/cmd/sling_formula.go:108]().

1.  **Cook**: The system ensures the formula template (TOML/YAML) is parsed and a "proto" bead exists in the database [internal/cmd/sling_batch.go:105-108]().
2.  **Wisp**: An ephemeral instance of the formula, called a "Wisp", is created via `bd mol wisp` to track the specific execution of that formula for the current task [internal/cmd/sling_formula.go:21-25](), [internal/cmd/sling_formula.go:223-231]().
3.  **Bond**: The Wisp is "bonded" to the base bead as a dependency using `bd mol bond` [internal/cmd/sling_formula.go:235-241]().

### Natural Language Instructions
The `--args` flag allows users to provide natural language instructions to the LLM executor [internal/cmd/sling.go:68-73](). These are stored in the bead and retrieved by the agent during the `gt prime` phase [internal/cmd/sling.go:72-73]().

**Sources:** [internal/cmd/sling_formula.go:108-241](), [internal/cmd/sling.go:68-73](), [internal/cmd/sling_dispatch.go:26](), [internal/cmd/sling_batch.go:105-108]()

## Code Entity Map: Dispatch Flow

The following diagram maps the logical sling process to the internal Go functions and CLI commands.

Title: Sling Execution Data Flow
```mermaid
graph TD
    subgraph "CLI_Layer"
        A["gt_sling"] --> B["runSling"]
        A --> C["runBatchSling"]
        A --> D["runSlingFormula"]
    end

    subgraph "Core_Logic"
        B --> E["resolveTarget"]
        C --> F["executeSling"]
        D --> E
        E --> F
    end

    subgraph "Formula_Pipeline"
        F --> G["CookFormula"]
        F --> H["BdCmd_mol_wisp"]
        H --> I["parseWispIDFromJSON"]
        F --> J["BdCmd_mol_bond"]
    end

    subgraph "State_Update"
        F --> K["hookBeadWithRetry"]
        F --> L["updateAgentHookBead"]
        L --> M["bd_update_agent_bead"]
    end
```
**Sources:** [internal/cmd/sling.go:109](), [internal/cmd/sling_batch.go:21-23](), [internal/cmd/sling_dispatch.go:87-114](), [internal/cmd/sling_formula.go:107-109](), [internal/cmd/sling_formula.go:223-231]()

## Polecat Spawning and Lifecycle

When the target is a rig, `sling` invokes the polecat spawning logic.

*   **Idempotency**: If a polecat already exists and is idle, it is reused [internal/cmd/polecat_spawn.go:142-146]().
*   **Safety Checks**: By default, `sling` refuses to dispatch to a polecat that has unread mail, ensuring context isn't overwritten [internal/cmd/sling.go:65]().
*   **Rollback Mechanism**: If the formula cooking or wisp creation fails after a polecat has been spawned, the `rollbackSpawned` closure triggers `rollbackSlingArtifactsFn` to clean up the newly created worker [internal/cmd/sling_formula.go:160-166]().
*   **Locking System**: Sling uses advisory locks to prevent race conditions:
    1.  **Per-Bead Lock**: `tryAcquireSlingBeadLock` prevents multiple concurrent dispatches of the same task [internal/cmd/sling_dispatch.go:101-105]().
    2.  **Per-Assignee Lock**: `tryAcquireSlingAssigneeLock` serializes writes to an agent's hook to prevent "hook-stealing" races [internal/cmd/sling_formula.go:195-199]().

**Sources:** [internal/cmd/sling.go:63-65](), [internal/cmd/sling_formula.go:160-166](), [internal/cmd/sling_dispatch.go:101-105](), [internal/cmd/sling_formula.go:195-199](), [internal/cmd/polecat_spawn.go:142-146]()

## Batch Sling and Throttling

Sling supports dispatching multiple beads to a single rig in one command [internal/cmd/sling.go:101-102]().

*   **Concurrency Throttling**: The `--max-concurrent` flag limits how many polecats are spawned simultaneously [internal/cmd/sling_batch.go:95-97](). This prevents overwhelming the Dolt server and mitigates database lock contention [internal/cmd/sling_batch.go:133-146]().
*   **Sequential Delay**: Even within batches, a 2-second sleep is enforced between spawns to allow the Dolt database to settle [internal/cmd/sling_batch.go:199-201]().
*   **Optimization**: For batch operations, the formula is cooked once before the loop using `CookFormula` to improve efficiency [internal/cmd/sling_batch.go:103-111]().

**Sources:** [internal/cmd/sling.go:101-107](), [internal/cmd/sling_batch.go:90-146](), [internal/cmd/sling_batch.go:199-201](), [internal/cmd/sling_batch.go:103-111]()

## Idempotency and Molecule Management

The `sling` engine handles existing molecule attachments to ensure a clean state:

*   **Molecule Burning**: When `--force` is used, `burnExistingMolecules` detaches the molecule from the bead and removes dependency bonds [internal/cmd/sling_helpers.go:214-223]().
*   **Orphan Detection**: `isOrphanMolecule` identifies molecules that can be safely burned, such as those assigned to a dead agent session [internal/cmd/sling_helpers.go:177-189]().
*   **Deferred Beads**: `isDeferredBead` checks if a bead has been marked as "deferred" in its status or description [internal/cmd/sling_helpers.go:107-118](). Sling will refuse to dispatch these unless explicitly forced [internal/cmd/sling_dispatch.go:163-166]().

**Sources:** [internal/cmd/sling_helpers.go:214-223](), [internal/cmd/sling_helpers.go:177-189](), [internal/cmd/sling_helpers.go:107-118](), [internal/cmd/sling_dispatch.go:163-166]()

## Auto-Convoy and Merge Strategies

To ensure visibility on the dashboard, `sling` automatically creates a "Convoy" for every dispatch unless `--no-convoy` is specified [internal/cmd/sling.go:39-45]().

The `--merge` flag determines how the work will eventually land [internal/cmd/sling.go:47-51]():
*   **mr** (Default): Work enters the Refinery's merge queue for integration testing [internal/cmd/sling.go:50]().
*   **direct**: Bypasses the merge queue and pushes directly to the main branch upon completion [internal/cmd/sling.go:49]().
*   **local**: Keeps the changes on a feature branch without attempting to merge [internal/cmd/sling.go:51]().

**Sources:** [internal/cmd/sling.go:39-51]()

## Implementation: State Transition Diagram

This diagram shows the state transitions of a bead during the `sling` process, associated with the code entities that perform the transitions.

Title: Bead State Transition during Sling
```mermaid
stateDiagram-v2
    [*] --> open : "bd_create"
    open --> cooking : "CookFormula"
    cooking --> hooked : "hookBeadWithRetry"
    hooked --> in_progress : "Agent_starts_working"
    
    state hooked {
        direction LR
        "Update_agent_bead" --> "Set_hook_bead_field"
    }

    in_progress --> closed : "gt_done_/_Refinery_merge"
    in_progress --> hooked : "executeSling_--force"
    hooked --> open : "rollbackSlingArtifactsFn"
```
**Sources:** [internal/cmd/sling_dispatch.go:137-140](), [internal/cmd/sling_formula.go:160-166](), [internal/cmd/sling_dispatch.go:146-157](), [internal/cmd/sling_dispatch.go:101-105]()

---

# Page: Convoys: Batched Work Tracking

# Convoys: Batched Work Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.beads/backup/backup_state.json](.beads/backup/backup_state.json)
- [.beads/backup/comments.jsonl](.beads/backup/comments.jsonl)
- [.beads/backup/config.jsonl](.beads/backup/config.jsonl)
- [.beads/backup/dependencies.jsonl](.beads/backup/dependencies.jsonl)
- [.beads/backup/events.jsonl](.beads/backup/events.jsonl)
- [.beads/backup/issues.jsonl](.beads/backup/issues.jsonl)
- [.beads/backup/labels.jsonl](.beads/backup/labels.jsonl)
- [docs/concepts/convoy.md](docs/concepts/convoy.md)
- [docs/concepts/molecules.md](docs/concepts/molecules.md)
- [docs/concepts/propulsion-principle.md](docs/concepts/propulsion-principle.md)
- [docs/design/convoy/convoy-lifecycle.md](docs/design/convoy/convoy-lifecycle.md)
- [docs/design/convoy/mountain-eater.md](docs/design/convoy/mountain-eater.md)
- [docs/design/convoy/roadmap.md](docs/design/convoy/roadmap.md)
- [docs/design/convoy/spec.md](docs/design/convoy/spec.md)
- [docs/design/convoy/stage-launch/bv-insights.json](docs/design/convoy/stage-launch/bv-insights.json)
- [docs/design/convoy/stage-launch/prd.md](docs/design/convoy/stage-launch/prd.md)
- [docs/design/convoy/stage-launch/testing.md](docs/design/convoy/stage-launch/testing.md)
- [docs/skills/convoy/SKILL.md](docs/skills/convoy/SKILL.md)
- [internal/cmd/bd_list_children_fallback_test.go](internal/cmd/bd_list_children_fallback_test.go)
- [internal/cmd/convoy.go](internal/cmd/convoy.go)
- [internal/cmd/convoy_from_epic_test.go](internal/cmd/convoy_from_epic_test.go)
- [internal/cmd/convoy_launch.go](internal/cmd/convoy_launch.go)
- [internal/cmd/convoy_launch_parked_rig_test.go](internal/cmd/convoy_launch_parked_rig_test.go)
- [internal/cmd/convoy_launch_test.go](internal/cmd/convoy_launch_test.go)
- [internal/cmd/convoy_property_test.go](internal/cmd/convoy_property_test.go)
- [internal/cmd/convoy_stage.go](internal/cmd/convoy_stage.go)
- [internal/cmd/convoy_stage_test.go](internal/cmd/convoy_stage_test.go)
- [internal/cmd/convoy_staged_scan_test.go](internal/cmd/convoy_staged_scan_test.go)
- [internal/cmd/convoy_stranded_test.go](internal/cmd/convoy_stranded_test.go)
- [internal/cmd/convoy_test_helpers_test.go](internal/cmd/convoy_test_helpers_test.go)
- [internal/cmd/convoy_transitions_test.go](internal/cmd/convoy_transitions_test.go)
- [internal/cmd/feed.go](internal/cmd/feed.go)
- [internal/cmd/sling_batch_test.go](internal/cmd/sling_batch_test.go)
- [internal/cmd/sling_convoy.go](internal/cmd/sling_convoy.go)
- [internal/convoy/operations.go](internal/convoy/operations.go)
- [internal/convoy/operations_test.go](internal/convoy/operations_test.go)
- [internal/convoy/store_test.go](internal/convoy/store_test.go)
- [internal/daemon/convoy_manager.go](internal/daemon/convoy_manager.go)
- [internal/daemon/convoy_manager_integration_test.go](internal/daemon/convoy_manager_integration_test.go)
- [internal/daemon/convoy_manager_test.go](internal/daemon/convoy_manager_test.go)
- [internal/tui/convoy/keys.go](internal/tui/convoy/keys.go)
- [internal/tui/convoy/model.go](internal/tui/convoy/model.go)
- [internal/tui/convoy/model_race_test.go](internal/tui/convoy/model_race_test.go)
- [internal/tui/convoy/view.go](internal/tui/convoy/view.go)
- [internal/tui/feed/convoy.go](internal/tui/feed/convoy.go)
- [internal/tui/feed/convoy_issues.go](internal/tui/feed/convoy_issues.go)
- [internal/tui/feed/events.go](internal/tui/feed/events.go)
- [internal/tui/feed/keys.go](internal/tui/feed/keys.go)
- [internal/tui/feed/model.go](internal/tui/feed/model.go)
- [internal/tui/feed/model_race_test.go](internal/tui/feed/model_race_test.go)
- [internal/tui/feed/print_events.go](internal/tui/feed/print_events.go)
- [internal/tui/feed/print_events_test.go](internal/tui/feed/print_events_test.go)
- [internal/tui/feed/stuck.go](internal/tui/feed/stuck.go)
- [internal/tui/feed/stuck_test.go](internal/tui/feed/stuck_test.go)
- [internal/tui/feed/styles.go](internal/tui/feed/styles.go)
- [internal/tui/feed/view.go](internal/tui/feed/view.go)
- [plugins/dolt-snapshots/.gitignore](plugins/dolt-snapshots/.gitignore)
- [plugins/dolt-snapshots/go.mod](plugins/dolt-snapshots/go.mod)
- [plugins/dolt-snapshots/go.sum](plugins/dolt-snapshots/go.sum)
- [plugins/dolt-snapshots/main.go](plugins/dolt-snapshots/main.go)
- [plugins/dolt-snapshots/main_test.go](plugins/dolt-snapshots/main_test.go)

</details>



Convoys are the primary logical unit in Gas Town for tracking and managing related batches of work across multiple rigs [internal/cmd/convoy.go:178-180](). Unlike individual beads which represent single tasks, a convoy provides a persistent umbrella for a set of beads (tasks, bugs, or features) that should be monitored, staged, and landed together [internal/cmd/convoy.go:182-186]().

## Convoy Lifecycle and States

A convoy moves through a defined state machine that governs how work is prepared and eventually dispatched to agents.

| State | Description |
| :--- | :--- |
| `open` | The convoy is active and tracking issues. It may or may not have active workers [internal/cmd/convoy.go:98](). |
| `staged_ready` | The convoy has been analyzed, dependencies resolved, and is ready for launch [internal/cmd/convoy.go:100](), [internal/cmd/convoy_stage.go:48](). |
| `staged_warnings` | Staging completed but found non-blocking issues (e.g., missing metadata) [internal/cmd/convoy.go:101](), [internal/cmd/convoy_stage.go:48](). |
| `closed` | All tracked issues are complete, or the convoy was manually terminated [internal/cmd/convoy.go:99](). |

### Status Transitions
The system enforces strict transition rules via `validateConvoyStatusTransition` to ensure data integrity [internal/cmd/convoy.go:136-170](). For example, an `open` convoy cannot be moved directly to a `staged_*` state via status update; staging must occur through the dedicated staging pipeline [internal/cmd/convoy.go:166-167]().

**Convoy State Machine**
```mermaid
graph TD
    "START" --> "open"
    "open" -- "gt convoy stage" --> "staged_ready"
    "open" -- "gt convoy stage" --> "staged_warnings"
    "staged_ready" -- "gt convoy launch" --> "open"
    "staged_warnings" -- "gt convoy launch" --> "open"
    "open" -- "All beads done" --> "closed"
    "staged_ready" -- "gt convoy close" --> "closed"
    "closed" -- "gt convoy add" --> "open"
```
Sources: [internal/cmd/convoy.go:97-170]()

## Staging and Launch Mechanics

Staging is the process of transforming a flat list of beads into an ordered Directed Acyclic Graph (DAG) of execution "waves" [internal/cmd/convoy_stage.go:76-79]().

### The Staging Pipeline
When `gt convoy stage` is invoked, the system:
1.  **Input Classification**: Identifies if the input is a single Epic (walks children), a list of Tasks, or an existing Convoy via `resolveInputKind` [internal/cmd/convoy_stage.go:146-176]().
2.  **Dependency Analysis**: Walks the bead dependency graph to determine execution order and detect cycles.
3.  **Wave Generation**: Groups beads into parallelizable waves represented by `WaveJSON`. Wave 1 contains all beads with no unfulfilled dependencies; Wave 2 contains beads depending only on Wave 1 [internal/cmd/convoy_stage.go:76-80]().
4.  **Validation**: Checks for "gated" tasks blocked by non-slingable nodes (e.g., human-required tasks) via `GatedTaskJSON` [internal/cmd/convoy_stage.go:59-65]().

### Launching
Launching a staged convoy (`gt convoy launch`) transitions the status to `open` and immediately dispatches Wave 1 via the `Sling` engine [internal/cmd/convoy_stage.go:22-25](). The system stores `convoy_id` and `merge_strategy` directly on the issue attachment fields via `beads.ParseAttachmentFields` to ensure reliable tracking across rigs even when cross-rig dependency resolution is unreliable [internal/cmd/sling_convoy.go:197-200](), [internal/cmd/sling_convoy.go:201-211]().

Sources: [internal/cmd/convoy_stage.go:46-126](), [internal/cmd/sling_convoy.go:197-211](), [internal/cmd/convoy.go:198-206]()

## ConvoyManager and Daemon Monitoring

The `ConvoyManager` is a background component within the Gas Town daemon that monitors the health and completion of all active convoys [internal/daemon/convoy_manager.go:53-58]().

### Implementation Details
*   **Event Polling**: `runEventPoll` watches all bead stores (HQ and per-rig) for lifecycle events [internal/daemon/convoy_manager.go:154-182]().
*   **Stranded Scan**: `runStrandedScan` periodically runs `gt convoy stranded` to find convoys that have "ready" issues (dependencies met) but no active workers [internal/daemon/convoy_manager.go:46-48]().
*   **Dolt Integration**: Uses second-precision timestamps from Dolt and implements a 1-second overlap window (`eventPollLookback`) to ensure no events are missed between poll cycles [internal/daemon/convoy_manager.go:24-27]().
*   **Grace Period**: New convoys are immune from auto-close for 5 minutes (`convoyGracePeriod`) to prevent races where the daemon scans before initial dependencies are visible [internal/daemon/convoy_manager.go:29-32]().

**Convoy Detection Data Flow**
```mermaid
graph LR
    subgraph "Rig_R"
        "Agent_Process" -- "bd_close" --> "Dolt_Store_Rig"
    end
    subgraph "HQ_Store"
        "Dolt_Store_HQ" -- "tracks_relation" --> "Convoy_Bead"
    end
    "Dolt_Store_Rig" -- "dolt_push_sync" --> "Dolt_Remote"
    "Dolt_Remote" -- "dolt_pull_sync" --> "Dolt_Store_HQ"
    "ConvoyManager" -- "pollStoresSnapshot" --> "Dolt_Store_HQ"
    "ConvoyManager" -- "checkConvoysForIssue" --> "Notify_Owner"
```
Sources: [internal/daemon/convoy_manager.go:20-115](), [internal/cmd/sling_convoy.go:34-61]()

## Immutable Versioning: dolt-snapshots

To ensure that a convoy's execution is deterministic, Gas Town utilizes the `dolt-snapshots` plugin [plugins/dolt-snapshots/main.go:1-10](). This plugin creates immutable snapshots of the database state.

*   **Role**: It provides a way to capture the exact state of the beads database at the moment of staging or launch [plugins/dolt-snapshots/main.go:15-20]().
*   **Versioning**: Each convoy can be associated with a specific Dolt commit hash, allowing agents to maintain a consistent view of the task graph even if parent epics or related beads are modified elsewhere during execution.

Sources: [plugins/dolt-snapshots/main.go:1-30](), [internal/cmd/convoy_stage.go:46-57]()

## Monitoring: The TUI Feed

The `gt convoy` command supports an interactive mode (`--interactive`) which launches the TUI dashboard for monitoring convoy progress [internal/cmd/convoy.go:171-173](), [internal/cmd/convoy.go:178-180]().

### Dashboard Components
The TUI feed, implemented via `internal/tui/feed`, provides real-time visibility into convoy status:
1.  **In Progress**: Lists active convoys retrieved via `FetchConvoys`, showing their creation age and completion ratios [internal/tui/feed/convoy.go:56-76]().
2.  **Recently Landed**: Shows convoys completed in the last 24 hours [internal/tui/feed/convoy.go:78-88]().
3.  **Merge Queue**: Displays the state of the merge queue (`MQEntry`) across all rigs [internal/tui/feed/convoy.go:39-45](), [internal/tui/feed/convoy.go:99]().

**TUI Entity Mapping**
```mermaid
classDiagram
    class ConvoyModel {
        +convoyID string
        +status string
        +render()
    }
    class ConvoyManager {
        +stores map[string]beadsdk.Storage
        +lastEventIDs sync.Map
        +runEventPoll()
    }
    class ConvoyCmd {
        +runConvoyTUI()
    }
    ConvoyCmd --> ConvoyModel : "initializes_via_bubbletea"
    ConvoyManager --> ConvoyModel : "provides_event_updates"
    ConvoyCmd : "internal/cmd/convoy.go"
    ConvoyModel : "internal/tui/feed/model.go"
    ConvoyManager : "internal/daemon/convoy_manager.go"
```
Sources: [internal/cmd/convoy.go:171-182](), [internal/daemon/convoy_manager.go:53-115](), [internal/tui/feed/convoy.go:28-102](), [internal/tui/feed/model.go:75-122]()

---

# Page: gt done and the Merge Queue

# gt done and the Merge Queue

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cmd/convoy_notification_test.go](internal/cmd/convoy_notification_test.go)
- [internal/cmd/done.go](internal/cmd/done.go)
- [internal/cmd/done_test.go](internal/cmd/done_test.go)
- [internal/cmd/mq.go](internal/cmd/mq.go)
- [internal/cmd/mq_integration.go](internal/cmd/mq_integration.go)
- [internal/cmd/mq_integration_test.go](internal/cmd/mq_integration_test.go)
- [internal/cmd/mq_list.go](internal/cmd/mq_list.go)
- [internal/cmd/mq_next.go](internal/cmd/mq_next.go)
- [internal/cmd/mq_submit.go](internal/cmd/mq_submit.go)
- [internal/cmd/mq_test.go](internal/cmd/mq_test.go)
- [internal/cmd/mq_testutil_test.go](internal/cmd/mq_testutil_test.go)
- [internal/cmd/polecat_git_state_test.go](internal/cmd/polecat_git_state_test.go)
- [internal/cmd/resume.go](internal/cmd/resume.go)
- [internal/daemon/daemon_test.go](internal/daemon/daemon_test.go)
- [internal/daemon/patrol_rigs_filter_test.go](internal/daemon/patrol_rigs_filter_test.go)
- [internal/git/git.go](internal/git/git.go)
- [internal/git/git_test.go](internal/git/git_test.go)
- [internal/refinery/batch.go](internal/refinery/batch.go)
- [internal/refinery/batch_test.go](internal/refinery/batch_test.go)
- [internal/refinery/engineer.go](internal/refinery/engineer.go)
- [internal/refinery/engineer_anomalies_test.go](internal/refinery/engineer_anomalies_test.go)
- [internal/refinery/engineer_pr_merge_test.go](internal/refinery/engineer_pr_merge_test.go)
- [internal/refinery/engineer_test.go](internal/refinery/engineer_test.go)
- [internal/refinery/types.go](internal/refinery/types.go)
- [internal/refinery/types_test.go](internal/refinery/types_test.go)
- [internal/rig/overlay.go](internal/rig/overlay.go)
- [internal/rig/overlay_test.go](internal/rig/overlay_test.go)

</details>



The `gt done` command is the canonical exit point for a **Polecat** agent's work cycle. It transitions an agent from an active working state to an idle state while ensuring that all code changes are validated, saved, and submitted to the **Refinery** (the merge queue supervisor). This page details the pipeline from the `gt done` invocation through the **Merge Queue (MQ)** lifecycle and final integration.

## 1. The gt done Pipeline

When a polecat executes `gt done`, it initiates a multi-stage pipeline designed to prevent data loss and ensure that only high-quality, verified code reaches the merge queue.

### 1.1 Validation and Safety Net
The command first verifies the actor's identity; `gt done` is strictly reserved for polecats [internal/cmd/done.go:107-110](). It then performs an "auto-save" safety check. If there are uncommitted changes or unpushed commits, the pipeline warns the user or agent, ensuring the "Zero Friction Cargo" (ZFC) principle is maintained by not leaving work in a volatile state [internal/cmd/done.go:341-351]().

The command is designed to be resilient to environment changes. If a polecat's worktree was deleted by a Witness before `gt done` finishes, it uses a fallback mechanism via `workspace.FindFromCwdWithFallback()` and environment variables like `GT_TOWN_ROOT` and `GT_POLECAT_PATH` to locate the workspace [internal/cmd/done.go:124-138]().

### 1.2 MR Creation and Witness Notification
If the status is `COMPLETED` [internal/cmd/done.go:74](), the following sequence occurs:
1.  **Issue Detection**: The system extracts the source Issue ID from the branch name or environment using `parseBranchName` [internal/cmd/mq_submit.go:37-76]().
2.  **MR Submission**: It calls the `mq submit` logic, which creates a **Merge Request (MR) Bead** in the `.beads` database [internal/cmd/mq_submit.go:78-112]().
3.  **Witness Signal**: A notification is sent to the rig's **Witness** via the `Mailbox` system [internal/cmd/done.go:18-21](). This notifies the supervisor that the polecat is ready for a new assignment.
4.  **Worktree Reset**: The polecat's local worktree is synced back to the default branch (e.g., `main`) and the polecat transitions to `IDLE` while the session is preserved for reuse [internal/cmd/done.go:41-43]().

### Data Flow: gt done to Refinery
The following diagram illustrates the transition from a worker session to the persistent merge queue.

**Diagram: gt done Data Flow**
```mermaid
graph TD
    subgraph "Polecat_Session_tmux"
        A["gt_done_--status_COMPLETED"] --> B["git_HasUncommittedChanges"]
        B --> C["runMqSubmit"]
    end

    subgraph "Beads_Store_Dolt_JSONL"
        C --> D["Create_MR_Bead_Type_mr"]
        D --> E["Update_Issue_Bead_Status_hooked_to_open"]
    end

    subgraph "Refinery_Supervisor"
        F["Refinery_Patrol_Loop"] -- "Polls" --> D
        F --> G["gt_refinery_ready"]
        G --> H["Refinery_Merge_Execution"]
    end

    C -- "Internal_Event" --> I["Witness_Agent"]
    I -- "Updates" --> J["Agent_Bead_AgentState_IDLE"]
```
Sources: [internal/cmd/done.go:29-59](), [internal/cmd/mq_submit.go:78-112](), [internal/cmd/done.go:107-110](), [internal/cmd/done.go:124-138](), [internal/cmd/mq_list.go:19-25]()

---

## 2. Merge Queue Management

The Merge Queue is managed by the `gt mq` (or `gt mr`) command suite [internal/cmd/mq.go:62-74](). It tracks work branches waiting for integration.

### 2.1 Priority Scoring and Ordering
The queue is not a simple FIFO. The **Refinery** determines the next MR to process using `gt mq list` and `gt refinery ready`, which evaluates items based on calculated status [internal/cmd/mq_list.go:79-145]().

*   **Priority**: Inherited from the source issue (P0-P4) [internal/cmd/mq_submit.go:89-90]().
*   **Dependencies**: MRs can be blocked by other MRs or issues; the list view explicitly filters for "ready" vs "blocked" status [internal/cmd/mq_list.go:203-209]().
*   **Age**: Calculated from the `CreatedAt` timestamp to ensure fairness [internal/cmd/mq_list.go:80-84]().
*   **Verification**: `gt mq list --verify` uses a `git.Git` client to check if the source branch still exists in the repository before attempting a merge [internal/cmd/mq_list.go:32-36]().

### 2.2 Key MQ Commands
| Command | Description | Key Function/File |
| :--- | :--- | :--- |
| `gt mq list` | Lists pending MRs, their status, and blockers. Filters by Rig and Worker. | `runMQList` [internal/cmd/mq_list.go:19-25]() |
| `gt mq submit` | Pushes branch and creates the MR bead. Handles auto-cleanup. | `runMqSubmit` [internal/cmd/mq_submit.go:78]() |
| `gt mq post-merge` | Atomic cleanup: closes MR, closes issue, and deletes remote branch. | `runMQPostMerge` [internal/cmd/mq.go:171-190]() |
| `gt mq retry` | Resets a failed MR so the Refinery can attempt processing again. | `runMQRetry` [internal/cmd/mq.go:115-128]() |
| `gt mq reject` | Manually closes an MR without merging (status: rejected). | `runMQReject` [internal/cmd/mq.go:153-164]() |

Sources: [internal/cmd/mq.go:62-74](), [internal/cmd/mq_submit.go:161-205](), [internal/cmd/mq_list.go:19-145]()

---

## 3. Integration Branches and Epics

For complex features involving multiple agents, Gas Town uses **Integration Branches**. Instead of landing every small MR into `main`, related MRs are aggregated into an "Epic" branch.

### 3.1 Auto-Detection Logic
When `gt mq submit` is called, the target branch is determined by this hierarchy [internal/cmd/mq_submit.go:165-205]():
1.  **Explicit Flag**: `--epic <id>` targets the integration branch for that epic.
2.  **Formula Variables**: Checks for `base_branch` in the bead's `formula_vars` (e.g., if `gt sling` was dispatched with a specific base) [internal/cmd/mq_submit.go:172-184]().
3.  **Parent Detection**: `beads.DetectIntegrationBranch` checks if the source issue has a parent epic with an active integration branch [internal/cmd/mq_submit.go:196]().
4.  **Fallback**: Targets the rig's default branch (usually `main`) [internal/cmd/mq_submit.go:166]().

### 3.2 Landing Integration Branches
The `gt mq integration land` flow merges the accumulated work from the integration branch into the default branch. 

To avoid disrupting running agents like the Refinery or Mayor, Gas Town creates a temporary worktree. This isolated worktree is created from the bare repo (`.repo.git`) and protected by a global file lock (`land-worktree.lock`) to prevent concurrent land operations within a single rig [internal/cmd/mq_integration.go:114-121]().

**Diagram: Integration Branch Logic**
```mermaid
graph TD
    subgraph "Target_Resolution_runMqSubmit"
        A["Source_Issue_ID"] --> B{"Has_--epic_flag?"}
        B -- "Yes" --> C["Target_Epic_Integration_Branch"]
        B -- "No" --> D{"Has_formula_vars_base_branch?"}
        D -- "Yes" --> E["Target_formula_vars_base_branch"]
        D -- "No" --> F{"beads_DetectIntegrationBranch"}
        F -- "Found" --> G["Target_Detected_Branch"]
        F -- "None" --> H["Target_Rig_Default_main"]
    end

    subgraph "Implementation_Entities"
        I["internal/beads/fields_go_AttachmentFields"]
        J["internal/cmd/mq_integration_go_createLandWorktree"]
        K["internal/git/git_go_Git_WorktreeAdd"]
    end

    D -- "Parses" --> I
    J -- "Uses" --> K
```
Sources: [internal/cmd/mq_submit.go:165-205](), [internal/cmd/mq_integration.go:114-121]()

---

## 4. The Refinery Agent

The **Refinery** is a per-rig agent responsible for processing the merge queue. It serializes merges, runs quality gates, and handles conflict resolution [internal/refinery/engineer.go:1-27]().

### 4.1 Claiming and Processing
When multiple refinery workers run in parallel, they use a claiming mechanism to avoid double-processing.
1.  **Ready Check**: The agent queries for unblocked, unclaimed MRs via `ListMergeRequests` [internal/cmd/mq_list.go:39-45]().
2.  **Claim**: The agent marks an MR as claimed using the `StaleClaimTimeout` logic to handle abandoned claims [internal/refinery/engineer.go:41-56]().
3.  **Merge Execution**: The Refinery (running an `engineer-merge` flow) rebases the branch, runs configured gates, and pushes to origin [internal/refinery/engineer.go:157-180]().
4.  **Stale Claims**: Claims expire after a timeout (default 30m) to allow recovery if a refinery worker crashes [internal/refinery/engineer.go:41]().

### 4.2 Quality Gates
The Refinery can be configured with named **Quality Gates** in `config.json` [internal/refinery/engineer.go:74-87]().
*   **Pre-Merge**: Runs on the source branch before the squash merge [internal/refinery/engineer.go:63-65]().
*   **Post-Squash**: Runs after the merge but before the final push, catching integration failures [internal/refinery/engineer.go:67-71]().

**Diagram: Refinery Operation Loop**
```mermaid
graph LR
    subgraph "Refinery_Loop"
        R1["Query_ListMergeRequests"] --> R2["Claim_MR_Update"]
        R2 --> R3["Run_Pre-Merge_Gates"]
        R4["Exec_git_merge_--squash"]
        R3 --> R4
        R4 --> R5["Run_Post-Squash_Gates"]
        R5 --> R6["Push_git_push_origin"]
        R6 --> R7["Cleanup_gt_mq_post-merge"]
    end

    subgraph "Code_Components"
        E["internal/refinery/engineer_go_Engineer"]
        GC["internal/refinery/engineer_go_GateConfig"]
        MQC["internal/refinery/engineer_go_MergeQueueConfig"]
    end

    R3 -- "Uses" --> GC
    R1 -- "Uses" --> MQC
    R1 -- "Method_of" --> E
```
Sources: [internal/refinery/engineer.go:58-180](), [internal/cmd/mq_list.go:39-45](), [internal/refinery/engineer.go:97-103]()

---

## 5. Implementation Details

### 5.1 Beads Initialization and Redirects
In polecat and crew worktrees, the `.beads` directory often contains a `redirect` file pointing to the shared rig database. Both `gt done` and `gt mq` commands use `beads.ResolveBeadsDir(cwd)` to follow these redirects ensuring they interact with the correct canonical database [internal/cmd/done_test.go:17-26](), [internal/cmd/done_test.go:156-170]().

### 5.2 Git Safety Guards
Gas Town implements strict safety guards to prevent mutating the "town root" repository (where the infrastructure lives). Mutating commands like `checkout`, `reset`, and `clean` are blocked if they target the town root [internal/git/git.go:218-230](), [internal/git/git_test.go:159-180]().

Sources: [internal/cmd/done_test.go:17-26](), [internal/git/git.go:218-230](), [internal/git/git_test.go:159-180]()

---

# Page: Formulas and Molecules

# Formulas and Molecules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cmd/formula.go](internal/cmd/formula.go)
- [internal/cmd/formula_test.go](internal/cmd/formula_test.go)
- [internal/cmd/hooks_init.go](internal/cmd/hooks_init.go)
- [internal/cmd/rig_helpers.go](internal/cmd/rig_helpers.go)
- [internal/formula/formulas/mol-deacon-patrol.formula.toml](internal/formula/formulas/mol-deacon-patrol.formula.toml)
- [internal/formula/formulas/mol-polecat-work-monorepo-tdd.formula.toml](internal/formula/formulas/mol-polecat-work-monorepo-tdd.formula.toml)
- [internal/formula/formulas/mol-refinery-patrol.formula.toml](internal/formula/formulas/mol-refinery-patrol.formula.toml)
- [internal/formula/formulas/mol-witness-patrol.formula.toml](internal/formula/formulas/mol-witness-patrol.formula.toml)
- [internal/formula/formulas/tdd-cycle.formula.toml](internal/formula/formulas/tdd-cycle.formula.toml)
- [internal/formula/integration_test.go](internal/formula/integration_test.go)
- [internal/formula/parallel_test.go](internal/formula/parallel_test.go)
- [internal/formula/parser.go](internal/formula/parser.go)
- [internal/formula/parser_test.go](internal/formula/parser_test.go)
- [internal/formula/patrol_backoff_test.go](internal/formula/patrol_backoff_test.go)
- [internal/formula/types.go](internal/formula/types.go)

</details>



The **Formula and Molecule** system provides a structured framework for defining and executing multi-step agent workflows. While individual beads represent discrete units of work, Formulas act as reusable templates that define how these units relate, depend on one another, and are dispatched to agents. When a Formula is instantiated for execution, it becomes a **Molecule**—a live, stateful Directed Acyclic Graph (DAG) of work items.

## System Overview

The system bridges the gap between high-level intent (Natural Language Space) and concrete execution (Code Entity Space) by transforming TOML-defined templates into tracked beads and inter-agent communication.

### Code Entity Mapping

The following diagrams illustrate how the system concepts map to specific implementation entities and how the execution pipeline transforms a static definition into a live process.

**Diagram: Formula to Molecule Translation**
```mermaid
graph TD
    subgraph "Natural Language Space (Authoring)"
        [Formula_TOML] --> |"defines steps/legs"| [formula.Formula]
    end

    subgraph "Code Entity Space (Execution)"
        [formula.Formula] --> |"gt_formula_run"| [Molecule_Root_Bead]
        [Molecule_Root_Bead] --> |"contains"| [attached_molecule_ID]
        [Molecule_Root_Bead] --> |"parents"| [Step_Beads]
        [Step_Beads] --> |"assigned to"| [Polecat_Worktree]
    end

    [formula.Formula]:::code
    [Molecule_Root_Bead]:::code
    [Step_Beads]:::code
    
    classDef code font-family:monospace,font-weight:bold;
```
Sources: [internal/formula/types.go:28-58](), [internal/formula/parser.go:23-37](), [internal/cmd/formula.go:104-140]()

**Diagram: The Cook-Wisp-Bond Pipeline**
```mermaid
graph LR
    subgraph "Preparation"
        [TOML_File] --> |"ParseFile"| [formula.Formula]
        [formula.Formula] --> |"Cook"| [Wisp_Definition]
    end

    subgraph "Dispatch"
        [Wisp_Definition] --> |"gt_sling"| [Molecule_Bead]
        [Molecule_Bead] --> |"Bond"| [Polecat_Session]
    end

    [formula.Formula]:::code
    [Wisp_Definition]:::code
    [Molecule_Bead]:::code
    
    classDef code font-family:monospace,font-weight:bold;
```
Sources: [internal/formula/types.go:34-34](), [internal/formula/parser.go:13-20](), [internal/cmd/formula.go:40-68]()

## Core Concepts

### Formulas
A **Formula** is a static definition of a workflow, typically stored as a `.formula.toml` file. It specifies the type of orchestration, required input variables, and the sequence of steps or parallel "legs" to be executed.
*   **Types**: Supported types include `convoy` (parallel legs with synthesis), `workflow` (sequential steps), `expansion` (template-based), and `aspect` (multi-perspective analysis) [internal/formula/types.go:16-25]().
*   **Composition**: Formulas can inherit steps via `extends` and modify them using `compose` rules like `expand` [internal/formula/types.go:50-52]().
*   **Validation**: The parser performs cycle detection and dependency verification during the `Validate()` phase [internal/formula/parser.go:59-83](), [internal/formula/parser.go:213-230]().
*   **Agent Precedence**: Agent selection follows a strict hierarchy: Per-leg override > CLI flag (`--agent`) > Formula-level default > Rig/Town default [internal/cmd/formula.go:124-129](), [internal/cmd/formula_test.go:193-222]().

### Molecules
A **Molecule** is the runtime instance of a Formula. It consists of a "Root Bead" (the parent issue) and multiple "Step Beads" (child issues).
*   **State Tracking**: Agents track their progress through a molecule using the `gt hook` and `gt prime` commands, which materialize the formula steps as an interactive checklist.
*   **Wisp Lifecycle**: Ephemeral molecules (wisps) are used for orchestration. The **Swim Lane Rule** dictates that agents (like the Witness) may only close wisps they created to avoid killing active work molecules owned by other agents [internal/formula/formulas/mol-witness-patrol.formula.toml:23-34]().

## Workflow Orchestration

The system supports different orchestration models depending on the `FormulaType` [internal/formula/types.go:14-25]().

| Type | Execution Pattern | Use Case |
| :--- | :--- | :--- |
| **Workflow** | Sequential steps with `needs` dependencies [internal/formula/types.go:19-20](). | Standard agent tasks and multi-stage repairs (e.g., `mol-polecat-work`). |
| **Convoy** | Parallel "legs" followed by a `synthesis` step [internal/formula/types.go:17-18](). | Distributed reviews or broad code changes across rigs. |
| **Expansion** | Generates steps dynamically based on a template [internal/formula/types.go:21-22](). | Repeating a pattern across multiple files or targets. |
| **Aspect** | Parallel analysis from different perspectives [internal/formula/types.go:23-24](). | PRD or Implementation Plan reviews. |

## Patrol Automation Loops

A specialized class of formulas, known as **Patrol Formulas**, drive the background automation of Gas Town. These formulas define the infinite loops for infrastructure agents.

*   **`mol-deacon-patrol`**: The town-level watchdog loop. Handles heartbeats via `gt deacon heartbeat`, inbox callbacks, and orphan process cleanup [internal/formula/formulas/mol-deacon-patrol.formula.toml:1-101]().
*   **`mol-witness-patrol`**: Per-rig supervisor. Monitors polecat health, nudges stuck workers, and manages the persistent polecat lifecycle [internal/formula/formulas/mol-witness-patrol.formula.toml:1-50]().
*   **`mol-refinery-patrol`**: The merge queue processor. Verifies branches, runs tests, and merges code to target branches [internal/formula/formulas/mol-refinery-patrol.formula.toml:1-42]().

### Backoff and Abbreviated Mode
All patrol formulas implement an **Abbreviated Patrol Mode** to conserve tokens when the town is idle. When the `await-signal` or `await-event` command detects low activity (determined by `idle_cycles >= {{idle_effort_threshold}}`), agents skip intensive steps and burn ~10% of the tokens used in a full patrol [internal/formula/formulas/mol-deacon-patrol.formula.toml:38-73](), [internal/formula/patrol_backoff_test.go:17-31]().

## Child Pages

For detailed technical implementation and specific automation loops, see the following child pages:

*   **[Formula System: Authoring and Execution](#5.1)**: Detailed guide on the TOML format, variable interpolation, `TopologicalSort` logic, and the `gt formula` CLI commands [internal/formula/types.go:1-176](), [internal/formula/parser.go:275-300]().
*   **[Patrol Formulas: Witness, Refinery, and Deacon Loops](#5.2)**: Analysis of the core automation molecules that drive Gas Town's autonomous behavior, including step-by-step sequences, backoff mechanisms, and the "Discovery over Tracking" philosophy [internal/formula/formulas/mol-witness-patrol.formula.toml:1-100](), [internal/formula/patrol_backoff_test.go:8-70]().

Sources: [internal/formula/types.go:1-187](), [internal/formula/parser.go:1-274](), [internal/formula/formulas/mol-witness-patrol.formula.toml:1-200](), [internal/formula/formulas/mol-deacon-patrol.formula.toml:1-100](), [internal/formula/formulas/mol-refinery-patrol.formula.toml:1-108](), [internal/cmd/formula.go:1-215](), [internal/formula/patrol_backoff_test.go:1-133]()

---

# Page: Formula System: Authoring and Execution

# Formula System: Authoring and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/beads/catalog.go](internal/beads/catalog.go)
- [internal/cli/name_test.go](internal/cli/name_test.go)
- [internal/cmd/agent_state.go](internal/cmd/agent_state.go)
- [internal/cmd/agent_state_test.go](internal/cmd/agent_state_test.go)
- [internal/cmd/formula.go](internal/cmd/formula.go)
- [internal/cmd/formula_test.go](internal/cmd/formula_test.go)
- [internal/cmd/hooks_init.go](internal/cmd/hooks_init.go)
- [internal/cmd/molecule.go](internal/cmd/molecule.go)
- [internal/cmd/molecule_attach.go](internal/cmd/molecule_attach.go)
- [internal/cmd/molecule_await_event.go](internal/cmd/molecule_await_event.go)
- [internal/cmd/molecule_await_event_test.go](internal/cmd/molecule_await_event_test.go)
- [internal/cmd/molecule_await_signal.go](internal/cmd/molecule_await_signal.go)
- [internal/cmd/molecule_await_signal_test.go](internal/cmd/molecule_await_signal_test.go)
- [internal/cmd/molecule_dag.go](internal/cmd/molecule_dag.go)
- [internal/cmd/molecule_dep.go](internal/cmd/molecule_dep.go)
- [internal/cmd/molecule_emit_event.go](internal/cmd/molecule_emit_event.go)
- [internal/cmd/molecule_emit_event_test.go](internal/cmd/molecule_emit_event_test.go)
- [internal/cmd/molecule_lifecycle.go](internal/cmd/molecule_lifecycle.go)
- [internal/cmd/molecule_lifecycle_test.go](internal/cmd/molecule_lifecycle_test.go)
- [internal/cmd/molecule_step.go](internal/cmd/molecule_step.go)
- [internal/cmd/molecule_step_test.go](internal/cmd/molecule_step_test.go)
- [internal/cmd/rig_helpers.go](internal/cmd/rig_helpers.go)
- [internal/cmd/sling_288_test.go](internal/cmd/sling_288_test.go)
- [internal/daemon/boot_idle_guard_test.go](internal/daemon/boot_idle_guard_test.go)
- [internal/daemon/deacon_idle_guard_test.go](internal/daemon/deacon_idle_guard_test.go)
- [internal/formula/formulas/mol-convoy-cleanup.formula.toml](internal/formula/formulas/mol-convoy-cleanup.formula.toml)
- [internal/formula/formulas/mol-convoy-feed.formula.toml](internal/formula/formulas/mol-convoy-feed.formula.toml)
- [internal/formula/formulas/mol-dep-propagate.formula.toml](internal/formula/formulas/mol-dep-propagate.formula.toml)
- [internal/formula/formulas/mol-digest-generate.formula.toml](internal/formula/formulas/mol-digest-generate.formula.toml)
- [internal/formula/formulas/mol-orphan-scan.formula.toml](internal/formula/formulas/mol-orphan-scan.formula.toml)
- [internal/formula/formulas/mol-polecat-code-review.formula.toml](internal/formula/formulas/mol-polecat-code-review.formula.toml)
- [internal/formula/formulas/mol-polecat-review-pr.formula.toml](internal/formula/formulas/mol-polecat-review-pr.formula.toml)
- [internal/formula/formulas/mol-polecat-work-monorepo-tdd.formula.toml](internal/formula/formulas/mol-polecat-work-monorepo-tdd.formula.toml)
- [internal/formula/formulas/mol-session-gc.formula.toml](internal/formula/formulas/mol-session-gc.formula.toml)
- [internal/formula/formulas/mol-town-shutdown.formula.toml](internal/formula/formulas/mol-town-shutdown.formula.toml)
- [internal/formula/formulas/tdd-cycle.formula.toml](internal/formula/formulas/tdd-cycle.formula.toml)
- [internal/formula/integration_test.go](internal/formula/integration_test.go)
- [internal/formula/parallel_test.go](internal/formula/parallel_test.go)
- [internal/formula/parser.go](internal/formula/parser.go)
- [internal/formula/parser_test.go](internal/formula/parser_test.go)
- [internal/formula/types.go](internal/formula/types.go)
- [internal/mayor/manager_test.go](internal/mayor/manager_test.go)

</details>



The Formula system is Gas Town's engine for structured, multi-agent workflows. It provides a template-based mechanism to define complex task sequences, parallel execution units (Convoys), and automated maintenance cycles (Patrols). By "pouring" a formula, the system materializes a **Molecule**—a concrete execution instance tracked via the Beads system.

## Formula Data Model and Formats

Formulas are defined as TOML or JSON files. They reside in a prioritized search path: project-local (`.beads/formulas/`), user-global (`~/.beads/formulas/`), or orchestrator-global (`$GT_ROOT/.beads/formulas/`) [internal/cmd/formula.go:58-61]().

### Core Entity: `Formula` struct
The `Formula` struct in `internal/formula/types.go` is the central data structure representing a parsed workflow [internal/formula/types.go:28-58]().

| Field | Type | Description |
|:---|:---|:---|
| `Name` | `string` | Unique identifier (e.g., `mol-polecat-work`) [internal/formula/types.go:30]() |
| `Type` | `FormulaType` | Execution model: `convoy`, `workflow`, `expansion`, or `aspect` [internal/formula/types.go:32]() |
| `Steps` | `[]Step` | Sequential execution units for `workflow` types [internal/formula/types.go:46]() |
| `Legs` | `[]Leg` | Parallel execution units for `convoy` types [internal/formula/types.go:42]() |
| `Vars` | `map[string]Var` | Variable definitions with defaults and requirements [internal/formula/types.go:47]() |
| `Pour` | `bool` | If true, steps are materialized as sub-wisps with checkpoint recovery [internal/formula/types.go:34]() |
| `Agent` | `string` | Default agent/runtime (e.g., `claude-3-5-sonnet`) for all legs [internal/formula/types.go:35]() |
| `ReviewOnly` | `bool` | If true, legs are analysis-only; no code commits expected [internal/formula/types.go:36]() |

### Formula Types
1.  **Workflow**: Sequential steps with dependency tracking (`Needs`) [internal/formula/types.go:19-20]().
2.  **Convoy**: Parallel "legs" followed by a "synthesis" step [internal/formula/types.go:17-18](). Used for multi-agent coordination.
3.  **Expansion**: Template-based step generation where one step can expand into many [internal/formula/types.go:21-22]().
4.  **Aspect**: Multi-aspect parallel analysis, similar to a convoy but focused on read-only evaluation [internal/formula/types.go:23-24]().

**Diagram: Formula Parsing and Validation Pipeline**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace (Disk/Embedded)"
        A[".formula.toml File"]
        EFS["embed.FS (internal/formula/formulas/)"]
    end

    subgraph "CodeEntitySpace (internal/formula)"
        B["formula.Parse()"]
        C["toml.Decode()"]
        D["formula.Formula struct"]
        E["f.Validate() check"]
        F["Var.UnmarshalTOML()"]
        G["f.inferType()"]
    end

    A --> B
    EFS --> B
    B --> C
    C --> D
    D --> G
    G --> E
    D --> F
```
Sources: [internal/formula/types.go:28-58](), [internal/formula/types.go:151-176](), [internal/cmd/formula.go:58-61]().

---

## The Execution Pipeline: Cook, Wisp, and Bond

Execution follows a specific pipeline to ensure idempotency and state persistence.

1.  **Cook**: The process of resolving variables and templates. `CookFormula` is the helper that executes `bd cook` to prepare the environment [internal/cmd/sling_288_test.go:238-253]().
2.  **Wisp**: An ephemeral bead tracking formula state. `InstantiateFormulaOnBead` creates a wisp root (epic) for the formula execution [internal/cmd/sling_288_test.go:111-129]().
3.  **Bond**: Attaching a molecule to an agent via the `gt hook` mechanism. `mol bond` links the materialized steps to the wisp root [internal/cmd/sling_288_test.go:65-69]().

### Molecule Lifecycle and Step Execution
Once a formula is poured into a molecule, it is managed via the `gt mol` commands [internal/cmd/molecule.go:15-44]().

-   **Attachment**: `gt mol attach` records which molecule an agent is working on by updating the agent's pinned "handoff" bead [internal/cmd/molecule_attach.go:14-87]().
-   **Step Progression**: `gt mol step done` is the canonical way to complete a step. It closes the current bead, finds the next `ready` step (respecting `Needs` dependencies), and auto-continues the agent's session [internal/cmd/molecule_step.go:19-44]().
-   **Fan-out**: If multiple steps become ready simultaneously, the system handles parallel fan-out [internal/cmd/molecule_step.go:136-142]().
-   **Completion**: When no more steps remain, the molecule is either "burned" (discarded) or "squashed" (compressed into a permanent digest record) [internal/cmd/molecule_lifecycle.go:19-136](), [internal/cmd/molecule_lifecycle.go:139-210]().

**Diagram: Work Dispatch and Execution Flow**
```mermaid
graph LR
    subgraph "Orchestration (HQ/Sling)"
        A["gt sling [formula]"]
        B["InstantiateFormulaOnBead"]
        C["bd mol wisp"]
        D["bd mol bond"]
    end

    subgraph "Execution (Polecat Hook)"
        E["gt mol attach"]
        F["gt mol step done"]
        G["findAllReadySteps"]
        H["handleStepContinue"]
    end

    A --> B
    B --> C
    C --> D
    D -- "Molecule ID" --> E
    E --> F
    F --> G
    G -- "Next Step" --> H
    H -- "Loop" --> F
```
Sources: [internal/cmd/sling_288_test.go:111-129](), [internal/cmd/molecule_step.go:67-178](), [internal/cmd/molecule_step.go:217-230](), [internal/cmd/molecule_lifecycle.go:19-136]().

---

## Authoring Formulas

Formulas use a combination of TOML structure and Go `text/template` syntax for variable substitution [internal/cmd/formula.go:15]().

### Example: Code Review Formula
The `mol-polecat-code-review` formula demonstrates a typical analysis workflow [internal/formula/formulas/mol-polecat-code-review.formula.toml:1-44]().

- **Variables**: Defines `scope`, `issue`, and `focus` [internal/formula/formulas/mol-polecat-code-review.formula.toml:31-35]().
- **Steps**: Includes `load-context`, `survey-code`, `detailed-review`, `prioritize-findings`, and `file-beads` [internal/formula/formulas/mol-polecat-code-review.formula.toml:47-203]().
- **Dependency Graph**: The `needs` field ensures sequential progression (e.g., `survey-code` needs `load-context`) [internal/formula/formulas/mol-polecat-code-review.formula.toml:94]().

### Patrol and Infrastructure Formulas
Specialized formulas drive the Gas Town automation loops:
- **mol-convoy-feed**: Used by Dogs to dispatch ready work from stranded convoys [internal/formula/formulas/mol-convoy-feed.formula.toml:1-41]().
- **Await Signal**: The `gt mol await-signal` command provides the primary wake mechanism for patrol agents, supporting exponential backoff via the `idle` label on agent beads [internal/cmd/molecule_await_signal.go:31-75]().

---

## CLI Reference: `gt formula`

The `gt formula` suite manages the lifecycle of workflow templates [internal/cmd/formula.go:40-68]().

| Command | Description |
|:---|:---|
| `gt formula list` | Searches for `.formula.toml` files in project, user, and GT_ROOT paths [internal/cmd/formula.go:70-84](). |
| `gt formula show <name>` | Displays metadata, variables, and steps for a specific formula [internal/cmd/formula.go:86-102](). |
| `gt formula run [name]` | Pours the formula into a molecule and dispatches it. Supports `--pr`, `--rig`, and `--agent` overrides [internal/cmd/formula.go:104-140](). |
| `gt formula create <name>` | Scaffolds a new formula template of type `task`, `workflow`, or `patrol` [internal/cmd/formula.go:142-161](). |

### Agent Precedence
When running a formula, the agent runtime is resolved with the following precedence (highest to lowest) [internal/cmd/formula.go:125-130]():
1. Per-leg `agent` field in formula TOML.
2. `--agent` CLI flag.
3. Formula-level `agent` field in formula TOML.
4. Rig/town default agent.

Sources:
- `internal/formula/types.go`
- `internal/cmd/formula.go`
- `internal/cmd/molecule.go`
- `internal/cmd/molecule_step.go`
- `internal/cmd/molecule_lifecycle.go`
- `internal/cmd/molecule_await_signal.go`
- `internal/cmd/sling_288_test.go`
- `internal/formula/formulas/mol-polecat-code-review.formula.toml`
- `internal/formula/formulas/mol-convoy-feed.formula.toml`

---

# Page: Patrol Formulas: Witness, Refinery, and Deacon Loops

# Patrol Formulas: Witness, Refinery, and Deacon Loops

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cmd/mq_status.go](internal/cmd/mq_status.go)
- [internal/cmd/patrol.go](internal/cmd/patrol.go)
- [internal/cmd/patrol_helpers.go](internal/cmd/patrol_helpers.go)
- [internal/cmd/patrol_helpers_test.go](internal/cmd/patrol_helpers_test.go)
- [internal/cmd/prime_molecule.go](internal/cmd/prime_molecule.go)
- [internal/deacon/stuck.go](internal/deacon/stuck.go)
- [internal/deacon/stuck_test.go](internal/deacon/stuck_test.go)
- [internal/doctor/patrol_check.go](internal/doctor/patrol_check.go)
- [internal/doctor/patrol_check_test.go](internal/doctor/patrol_check_test.go)
- [internal/doctor/wisp_check.go](internal/doctor/wisp_check.go)
- [internal/formula/formulas/mol-deacon-patrol.formula.toml](internal/formula/formulas/mol-deacon-patrol.formula.toml)
- [internal/formula/formulas/mol-refinery-patrol.formula.toml](internal/formula/formulas/mol-refinery-patrol.formula.toml)
- [internal/formula/formulas/mol-witness-patrol.formula.toml](internal/formula/formulas/mol-witness-patrol.formula.toml)
- [internal/formula/patrol_backoff_test.go](internal/formula/patrol_backoff_test.go)

</details>



Patrol formulas are the core automation loops that govern Gas Town's infrastructure. Unlike standard worker formulas (polecats), patrol formulas are designed for continuous, long-running execution by supervisor agents. They implement the **ZFC (Zero Friction Coordination)** philosophy by prioritizing discovery over tracking—observing the current state of the system (beads, mail, processes) each cycle rather than relying on brittle internal state.

## Core Patrol Roles

The system defines three primary patrol formulas, each assigned to a specific infrastructure agent role:

| Formula | Role | Scope | Primary Responsibility |
| :--- | :--- | :--- | :--- |
| `mol-witness-patrol` | **Witness** | Per-Rig | Polecat lifecycle manager, sandbox reuse, and escalation [internal/formula/formulas/mol-witness-patrol.formula.toml:1-1](). |
| `mol-refinery-patrol` | **Refinery** | Per-Rig | Merge queue processor, rebasing, and testing [internal/formula/formulas/mol-refinery-patrol.formula.toml:2-4](). |
| `mol-deacon-patrol` | **Deacon** | Town-wide | Mayor's daemon, health monitoring, and cleanup [internal/formula/formulas/mol-deacon-patrol.formula.toml:1-4](). |

Sources: [internal/formula/formulas/mol-witness-patrol.formula.toml:1-1](), [internal/formula/formulas/mol-refinery-patrol.formula.toml:1-4](), [internal/formula/formulas/mol-deacon-patrol.formula.toml:1-4]()

## The Discovery-over-Tracking Philosophy

Patrol agents do not maintain a complex database of what they *think* is happening. Instead, they "discover" reality at the start of every cycle.

1.  **Beads over Mail**: Agents scan the beads store (using `gt patrol scan` or `bd list`) to find active work rather than relying solely on incoming mail notifications [internal/formula/formulas/mol-witness-patrol.formula.toml:1-1]().
2.  **Stateless Loops**: Formulas are structured as linear sequences that reset or branch based on the physical state of the rig (e.g., presence of tmux sessions or git branches) [internal/formula/formulas/mol-witness-patrol.formula.toml:1-1]().
3.  **Active Hooking**: Patrol molecules are "hooked" to the agent's identity. The system distinguishes between active patrols (with open children) and stale ones, automatically cleaning up orphans via `findActivePatrol` and `closeDescendants` [internal/cmd/patrol_helpers.go:36-63]().

### Diagram: Patrol Discovery Mechanism
This diagram shows how the patrol logic bridges the high-level patrol concept to the underlying `beads` and `cmd` entities.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["'Is the rig healthy?'"]
        B["'Are any polecats stuck?'"]
        C["'Find my active patrol'"]
    end

    subgraph "CodeEntitySpace"
        D["gt patrol scan --notify"]
        E["bd list --label=gt:agent"]
        F["findActivePatrol()"]
        G["beads.List(StatusHooked)"]
        H["checkHasOpenChildren()"]
    end

    A --> D
    B --> E
    C --> F
    F --> G
    G --> H
    H -- "Returns Reality" --> F
```
Sources: [internal/formula/formulas/mol-witness-patrol.formula.toml:1-1](), [internal/formula/patrol_backoff_test.go:214-215](), [internal/cmd/patrol_helpers.go:48-99]()

---

## Witness Patrol (`mol-witness-patrol`)

The Witness acts as the "Pit Boss" for a specific rig. Its primary duty is managing the **Persistent Polecat Model**, where worker sandboxes are preserved for reuse rather than destroyed after every task.

### Key Step Sequence
1.  **`inbox-check`**: Drains protocol messages (POLECAT_DONE, MERGED) and groups them for batch processing. It also runs `bd mol wisp gc` to clean up stale wisps [internal/formula/formulas/mol-witness-patrol.formula.toml:23-45]().
2.  **`survey-workers`**: Scans agent beads to detect hung sessions or workers stuck in `gt done` [internal/formula/formulas/mol-witness-patrol.formula.toml:1-1]().
3.  **`check-refinery`**: Verifies the local Refinery is healthy by checking session status [internal/formula/formulas/mol-witness-patrol.formula.toml:1-1]().

### Restart-First Policy
The Witness follows a strict policy: **NEVER nuke automatically**. If a polecat is unresponsive (e.g., dead agent process or hung session), the Witness restarts the tmux session to preserve the worktree and branch, preventing data loss [internal/formula/formulas/mol-witness-patrol.formula.toml:1-1]().

Sources: [internal/formula/formulas/mol-witness-patrol.formula.toml:1-1](), [internal/formula/patrol_backoff_test.go:133-145]()

---

## Refinery Patrol (`mol-refinery-patrol`)

The Refinery is the "Engineer," responsible for the sequential merge queue. It processes branches by rebasing them against the target, running tests, and performing the final push.

### The Merge Flow
The Refinery operates on a request-response protocol via the mail system:
1.  Receives `MERGE_READY` from a Witness [internal/formula/formulas/mol-refinery-patrol.formula.toml:10-16]().
2.  Fetches the remote branch and rebases it against the `<rebase-target>` [internal/formula/formulas/mol-refinery-patrol.formula.toml:19-20]().
3.  Executes configured `test_command`, `lint_command`, and `build_command` [internal/formula/formulas/mol-refinery-patrol.formula.toml:133-152]().
4.  On success: Merges and sends `MERGED` back to the Witness [internal/formula/formulas/mol-refinery-patrol.formula.toml:25-28]().
5.  On failure: Sends `FIX_NEEDED` to the Polecat for in-place correction [internal/formula/formulas/mol-refinery-patrol.formula.toml:30-35]().

Sources: [internal/formula/formulas/mol-refinery-patrol.formula.toml:1-35](), [internal/formula/formulas/mol-refinery-patrol.formula.toml:112-154]()

---

## Deacon Patrol (`mol-deacon-patrol`)

The Deacon is the town-level watchdog. It handles high-level maintenance and acts as a safety net for the rig-level supervisors.

### Key Responsibilities
*   **Heartbeat**: Signals liveness to the system daemon every cycle via `gt deacon heartbeat`. The daemon kills the Deacon if it goes stale (>20 minutes) [internal/formula/formulas/mol-deacon-patrol.formula.toml:87-101]().
*   **Orphan Cleanup**: Kills abandoned subagent processes that lack a controlling TTY [internal/formula/formulas/mol-deacon-patrol.formula.toml:192-205]().
*   **Re-dispatch**: Processes `RECOVERED_BEAD` messages from Witnesses using `gt deacon redispatch <bead-id>` to re-sling work abandoned by dead agents [internal/formula/formulas/mol-deacon-patrol.formula.toml:165-175]().
*   **Idle Town Principle**: The Deacon should be silent when the town is healthy. It skips health checks when no active work exists [internal/formula/formulas/mol-deacon-patrol.formula.toml:6-16]().

Sources: [internal/formula/formulas/mol-deacon-patrol.formula.toml:1-40](), [internal/formula/formulas/mol-deacon-patrol.formula.toml:87-101](), [internal/formula/formulas/mol-deacon-patrol.formula.toml:165-184]()

---

## Await Mechanisms and Backoff

Patrol agents use the `await-signal` (or `await-event`) mechanism to sleep between cycles. This prevents CPU spinning and reduces token costs.

### Exponential Backoff
The patrol formulas include logic to prevent tight loops when idle. `await-signal` (for Witness/Deacon) and `await-event` (for Refinery) provide the backoff logic [internal/formula/patrol_backoff_test.go:8-24](). These commands provide backoff logic to prevent tight loops when the rig is idle [internal/formula/patrol_backoff_test.go:60-68]().

### Abbreviated Mode (Idle Effort Tuning)
When an agent has been idle for a threshold of cycles, the patrol formulas switch to **Abbreviated Mode** to burn ~10% of the tokens of a full patrol:
*   **Witness**: Skips cleanup and timer gates; runs only a quick `gt patrol scan --notify` [internal/formula/formulas/mol-witness-patrol.formula.toml:1-1]().
*   **Refinery**: Skips queue health analysis and branch processing if `gt mq list` is empty [internal/formula/formulas/mol-refinery-patrol.formula.toml:91-104]().
*   **Deacon**: Skips expensive scans (zombie-scan, dolt-health) and runs only the mandatory heartbeat and quick inbox check [internal/formula/formulas/mol-deacon-patrol.formula.toml:38-69]().

### Diagram: Await-Signal Flow
This diagram maps the `await-signal` logic and its interaction with the `EFFORT` levels defined in the patrol formulas.

```mermaid
graph LR
    subgraph "AgentState"
        AB["AgentBead(idle:N)"]
    end

    subgraph "WaitLogic"
        AS["gt mol step await-signal"]
        AE["gt mol step await-event"]
        EF["EffortLevelDecision"]
    end

    subgraph "ExternalStimuli"
        EV["Event Channel / Signal"]
    end

    AB --> AS
    AB --> AE
    AS --> EF
    AE --> EF
    EV -- "New Activity" --> EF
    EF -- "EFFORT: reduced" --> P1["Abbreviated Patrol"]
    EF -- "EFFORT: full" --> P2["Normal Patrol"]
```
Sources: [internal/formula/formulas/mol-witness-patrol.formula.toml:1-1](), [internal/formula/formulas/mol-refinery-patrol.formula.toml:91-108](), [internal/formula/formulas/mol-deacon-patrol.formula.toml:38-73]()

---

## Technical Implementation Details

### Formula Provisioning and Health
Patrol formulas are embedded in the `gt` binary. The `gt prime` command renders these steps for agents, substituting variables like `rig` and `prefix` into the step descriptions [internal/cmd/prime_molecule.go:115-148](). The `gt doctor` check `patrol-molecules-exist` ensures these formulas are provisioned in the rig's `.beads/formulas/` directory [internal/doctor/patrol_check.go:19-38]().

### Wisp Lifecycle and Garbage Collection
All patrol formulas run `bd mol wisp gc --closed --force` at the start of the `inbox-check` step to clean up stale wisps from previous cycles or abnormal exits [internal/formula/patrol_backoff_test.go:133-138](). Witnesses follow a "Swim Lane Rule": they may only close wisps they created, reporting foreign orphans to the Deacon instead [internal/formula/formulas/mol-witness-patrol.formula.toml:23-40]().

### Atomicity and Cleanup
To prevent root wisp accumulation, the `burnPreviousPatrolWisps` function is called when starting a new cycle to ensure old patrol wisps are closed [internal/cmd/patrol_helpers.go:161-192](). The `gt patrol report` command is used in the loop step to atomically close the current patrol wisp and start a new one [internal/formula/patrol_backoff_test.go:73-85]().

Sources: [internal/cmd/prime_molecule.go:115-148](), [internal/formula/patrol_backoff_test.go:133-173](), [internal/formula/formulas/mol-witness-patrol.formula.toml:23-40](), [internal/cmd/patrol_helpers.go:161-196](), [internal/doctor/patrol_check.go:19-44]()

---

# Page: Agent Communication and Session Management

# Agent Communication and Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/beads/beads_queue_test.go](internal/beads/beads_queue_test.go)
- [internal/cmd/deacon.go](internal/cmd/deacon.go)
- [internal/cmd/mail.go](internal/cmd/mail.go)
- [internal/cmd/mail_check.go](internal/cmd/mail_check.go)
- [internal/cmd/mail_check_inject_test.go](internal/cmd/mail_check_inject_test.go)
- [internal/cmd/mail_inbox.go](internal/cmd/mail_inbox.go)
- [internal/cmd/mail_inbox_test.go](internal/cmd/mail_inbox_test.go)
- [internal/cmd/mail_queue.go](internal/cmd/mail_queue.go)
- [internal/cmd/mail_send.go](internal/cmd/mail_send.go)
- [internal/cmd/mail_send_test.go](internal/cmd/mail_send_test.go)
- [internal/cmd/mail_test.go](internal/cmd/mail_test.go)
- [internal/crew/manager.go](internal/crew/manager.go)
- [internal/daemon/daemon.go](internal/daemon/daemon.go)
- [internal/daemon/lifecycle.go](internal/daemon/lifecycle.go)
- [internal/daemon/polecat_health_test.go](internal/daemon/polecat_health_test.go)
- [internal/deacon/manager.go](internal/deacon/manager.go)
- [internal/deacon/manager_test.go](internal/deacon/manager_test.go)
- [internal/mail/delivery.go](internal/mail/delivery.go)
- [internal/mail/delivery_test.go](internal/mail/delivery_test.go)
- [internal/mail/mailbox.go](internal/mail/mailbox.go)
- [internal/mail/mailbox_test.go](internal/mail/mailbox_test.go)
- [internal/mail/resolve.go](internal/mail/resolve.go)
- [internal/mail/resolve_test.go](internal/mail/resolve_test.go)
- [internal/mail/router.go](internal/mail/router.go)
- [internal/mail/router_test.go](internal/mail/router_test.go)
- [internal/mail/store.go](internal/mail/store.go)
- [internal/mail/types.go](internal/mail/types.go)
- [internal/mail/types_test.go](internal/mail/types_test.go)
- [internal/polecat/session_manager.go](internal/polecat/session_manager.go)
- [internal/polecat/session_manager_test.go](internal/polecat/session_manager_test.go)
- [internal/refinery/manager.go](internal/refinery/manager.go)
- [internal/tmux/tmux.go](internal/tmux/tmux.go)
- [internal/tmux/tmux_test.go](internal/tmux/tmux_test.go)
- [internal/witness/manager.go](internal/witness/manager.go)

</details>



This section provides an overview of how Gas Town agents interact with each other and how their execution environments are managed. Gas Town uses a combination of a persistent messaging system built on `beads` and a robust execution substrate leveraging `tmux`.

## Inter-Agent Communication

Agents in Gas Town do not communicate via direct RPC or sockets. Instead, they use an asynchronous, persistent mail system. This allows for decoupled operations where an agent can send a task to another agent without requiring the recipient to be online or idle at that exact moment.

### The Mail System
The mail system is the primary coordination mechanism for the Swarm. It supports direct addressing, mailing lists, and task queues.
- **Persistence**: Messages are stored as `beads` (issues) with a specific `gt:message` label [internal/mail/mailbox.go:164-166]().
- **Addressing**: Agents are addressed by their identity (e.g., `rig/polecat` or `mayor/`) [internal/cmd/mail.go:83-88]().
- **Routing**: The `Router` handles delivery by resolving addresses to specific beads databases based on the target identity [internal/mail/router.go:37-41]().
- **Wisp vs. Permanent**: "Wisp" messages are transient and stored only in the local beads database, while permanent messages are synced via git [internal/mail/mailbox.go:120-122]().
- **E-Stop**: A global emergency stop mechanism that agents check via the mail system to immediately cease operations [internal/estop/estop.go:1-20]().
- **Identity Variants**: The system supports multiple identity formats (e.g., `rig/polecat`, `rig/polecats/name`) and resolves them to the correct mailbox [internal/mail/mailbox.go:68-78]().

For details, see [Mail System: Inter-Agent Messaging](#6.1).

### Natural Language to Code: Messaging
The following diagram maps the conceptual mail flow to the underlying code entities.

```mermaid
graph TD
  subgraph "NaturalLanguageSpace"["Natural Language Space"]
    "AgentA"["Agent A"] -- "Sends Mail" --> "AgentB"["Agent B"]
    "AgentB" -- "Checks Inbox" --> "Action"
  end

  subgraph "CodeEntitySpace"["Code Entity Space"]
    direction TB
    "gt_mail_send"["cmd.runMailSend"]
    "Router"["mail.Router"]
    "Mailbox"["mail.Mailbox"]
    "Beads_DB"["(.beads/ Dolt/JSONL)"]
    "Inbox_Command"["cmd.runMailInbox"]

    "gt_mail_send" --> "Router"
    "Router" -- "mail.Router.sendToAddress" --> "Beads_DB"
    "Inbox_Command" --> "Mailbox"
    "Mailbox" -- "mail.Mailbox.List" --> "Beads_DB"
  end

  "AgentA" -.-> "gt_mail_send"
  "Action" -.-> "Inbox_Command"
```
Sources: [internal/mail/router.go:37-44](), [internal/mail/mailbox.go:34-48](), [internal/cmd/mail.go:61-64](), [internal/cmd/mail_send.go:1-50]()

---

## Session Management

Gas Town uses `tmux` as the execution substrate for all agents. This provides several critical features:
1. **Persistence**: Agent processes survive terminal disconnections.
2. **Observability**: Humans can attach to any agent's session to see live logs and interact.
3. **Sandboxing**: Environment variables are strictly controlled per session.

### tmux Integration
The `internal/tmux` package wraps the `tmux` CLI to provide a Go API for session lifecycle management.
- **Health Monitoring**: The `Daemon` and rig managers use `CheckSessionHealth` to detect "zombie" sessions where the tmux session exists but the agent process has crashed [internal/tmux/tmux.go:760-780](), [internal/witness/manager.go:45-54](), [internal/refinery/manager.go:86-89]().
- **Deep Kill**: `KillSessionWithProcesses` ensures that not just the shell, but all descendant processes are terminated, preventing orphan bash processes [internal/tmux/tmux.go:445-460](), [internal/daemon/lifecycle.go:189-192]().
- **Environment Injection**: Every session is primed with specific environment variables (e.g., `GT_TOWN_ROOT`, `BD_ACTOR`) to ensure the agent knows its identity and scope [internal/daemon/daemon.go:181-184]().
- **Nudge Serialization**: Concurrent "nudges" (sending keys to a session) are serialized using `sessionNudgeLocks` to prevent garbled input [internal/tmux/tmux.go:25-30]().

For details, see [tmux Session Management](#6.2).

### Agent Priming
When a session starts, the agent must be "primed." This is handled by the `gt prime` command, which detects the agent's role based on its directory hierarchy and injects the necessary context for the LLM runtime. This initialization is often triggered via a `SessionStart` hook [internal/tmux/tmux.go:192-196]().

For details, see [Agent Priming and Session Initialization](#6.3).

### Natural Language to Code: Session Lifecycle
This diagram bridges the concept of "Starting an Agent" to the specific code managers and tmux operations.

```mermaid
graph LR
  subgraph "NaturalLanguageSpace"["Natural Language Space"]
    "Start_Witness"["Start Witness"]
    "Monitor_Health"["Monitor Health"]
    "Restart_Zombie"["Restart Zombie"]
  end

  subgraph "CodeEntitySpace"["Code Entity Space"]
    "WitnessManager"["witness.Manager"]
    "RefineryManager"["refinery.Manager"]
    "TmuxWrapper"["tmux.Tmux"]
    "Daemon"["daemon.Daemon"]

    "WitnessManager" -- "witness.Manager.Start" --> "TmuxWrapper"
    "RefineryManager" -- "refinery.Manager.Start" --> "TmuxWrapper"
    "Daemon" -- "daemon.Daemon.ProcessLifecycleRequests" --> "TmuxWrapper"
    "TmuxWrapper" -- "tmux.Tmux.NewSessionWithCommand" --> "tmux_binary"["/usr/bin/tmux"]
  end

  "Start_Witness" -.-> "WitnessManager"
  "Monitor_Health" -.-> "Daemon"
  "Restart_Zombie" -.-> "TmuxWrapper"
```
Sources: [internal/witness/manager.go:110-148](), [internal/refinery/manager.go:113-165](), [internal/tmux/tmux.go:183-185](), [internal/daemon/daemon.go:48-52](), [internal/daemon/lifecycle.go:160-212]()

---

## Headless and Sandboxed Execution

For integration with IDEs or execution in restricted environments, Gas Town provides the **Agent Control Protocol (ACP)**.

### Lifecycle Requests
The `Daemon` processes lifecycle requests sent via the mail system to the `deacon/` identity. These requests use a structured JSON body (e.g., `{"action": "cycle"}`) to trigger restarts or shutdowns of specific agent sessions [internal/daemon/lifecycle.go:107-111]().

- **Restart Logic**: The daemon uses a `RestartTracker` with exponential backoff to prevent crash loops when restarting failed agents [internal/daemon/daemon.go:93-94]().
- **Zombie Recovery**: The `mayorZombieCount` tracks consecutive cycles where a session exists but the process is missing, triggering a restart after a debounce period [internal/daemon/daemon.go:114-118]().

For details, see [ACP Proxy: Headless and Sandboxed Agent Execution](#6.4).

---

## Summary Table: Communication & Session Entities

| Entity | Code Package | Responsibility |
| :--- | :--- | :--- |
| **Router** | `mail` | Resolves addresses (lists, queues, identities) and delivers messages to beads [internal/mail/router.go:37-41](). |
| **Mailbox** | `mail` | Manages identity-specific message retrieval and acknowledgment (reading/deleting) [internal/mail/mailbox.go:34-48](). |
| **Tmux** | `tmux` | Low-level wrapper for session creation, health checks, and process signaling [internal/tmux/tmux.go:183-185](). |
| **Daemon** | `daemon` | Background watchdog that processes `LIFECYCLE:` mail requests to restart or shutdown sessions [internal/daemon/lifecycle.go:41-104](). |
| **Witness/Refinery Manager** | `witness`, `refinery` | High-level managers that orchestrate starting agents for specific rig roles within tmux [internal/witness/manager.go:34-36](), [internal/refinery/manager.go:38-42](). |
| **SessionManager** | `polecat` | Handles the specialized lifecycle of polecat workers, including branch naming and worktree management [internal/polecat/session_manager.go:43-47](). |

Sources: [internal/mail/router.go:37-44](), [internal/mail/mailbox.go:34-48](), [internal/tmux/tmux.go:183-185](), [internal/daemon/lifecycle.go:41-104](), [internal/witness/manager.go:34-36](), [internal/refinery/manager.go:38-42](), [internal/polecat/session_manager.go:43-47]()

---

# Page: Mail System: Inter-Agent Messaging

# Mail System: Inter-Agent Messaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/beads/beads_channel.go](internal/beads/beads_channel.go)
- [internal/beads/beads_channel_test.go](internal/beads/beads_channel_test.go)
- [internal/beads/beads_group.go](internal/beads/beads_group.go)
- [internal/beads/beads_group_test.go](internal/beads/beads_group_test.go)
- [internal/beads/beads_queue_test.go](internal/beads/beads_queue_test.go)
- [internal/beads/beads_rig.go](internal/beads/beads_rig.go)
- [internal/beads/beads_rig_test.go](internal/beads/beads_rig_test.go)
- [internal/cmd/mail.go](internal/cmd/mail.go)
- [internal/cmd/mail_check.go](internal/cmd/mail_check.go)
- [internal/cmd/mail_check_inject_test.go](internal/cmd/mail_check_inject_test.go)
- [internal/cmd/mail_group.go](internal/cmd/mail_group.go)
- [internal/cmd/mail_group_test.go](internal/cmd/mail_group_test.go)
- [internal/cmd/mail_inbox.go](internal/cmd/mail_inbox.go)
- [internal/cmd/mail_inbox_test.go](internal/cmd/mail_inbox_test.go)
- [internal/cmd/mail_queue.go](internal/cmd/mail_queue.go)
- [internal/cmd/mail_send.go](internal/cmd/mail_send.go)
- [internal/cmd/mail_send_test.go](internal/cmd/mail_send_test.go)
- [internal/cmd/mail_test.go](internal/cmd/mail_test.go)
- [internal/cmd/rig_dock.go](internal/cmd/rig_dock.go)
- [internal/doctor/rig_beads_check.go](internal/doctor/rig_beads_check.go)
- [internal/mail/delivery.go](internal/mail/delivery.go)
- [internal/mail/delivery_test.go](internal/mail/delivery_test.go)
- [internal/mail/mailbox.go](internal/mail/mailbox.go)
- [internal/mail/mailbox_test.go](internal/mail/mailbox_test.go)
- [internal/mail/resolve.go](internal/mail/resolve.go)
- [internal/mail/resolve_test.go](internal/mail/resolve_test.go)
- [internal/mail/router.go](internal/mail/router.go)
- [internal/mail/router_test.go](internal/mail/router_test.go)
- [internal/mail/store.go](internal/mail/store.go)
- [internal/mail/types.go](internal/mail/types.go)
- [internal/mail/types_test.go](internal/mail/types_test.go)

</details>



The Gas Town Mail System is the primary asynchronous communication substrate for agents (Mayor, Deacon, Witnesses, Refinery, and Polecats). It leverages the `beads` (Dolt-backed) storage system to provide persistent, searchable, and auditable messaging. The system supports direct addressing, group fan-out, work queues, and two-phase delivery to ensure agents receive critical task updates even across session restarts.

## Router and Mailbox Architecture

The mail system is divided into two primary components: the `Router`, which handles address resolution and message dispatch, and the `Mailbox`, which provides an interface for agents to interact with their received messages.

### Router Implementation
The `Router` [internal/mail/router.go:41-51]() is responsible for finding the correct `.beads` database for a given address. Gas Town uses a two-level architecture:
1.  **Town-level:** Messages for global agents (e.g., `mayor/`, `deacon/`) are routed to the `.beads` database in the town root [internal/mail/router.go:39-39]().
2.  **Rig-level:** Messages for rig-specific agents (e.g., `gastown/refinery`, `gastown/Toast`) are routed to the `.beads` database within that rig's directory [internal/mail/router.go:40-40]().

### Mailbox Implementation
The `Mailbox` [internal/mail/mailbox.go:37-48]() provides a high-level API over the underlying `beads` storage. While it primarily uses the `bd` CLI to interact with the database, it can also use an in-process `beadsdk.Storage` for performance [internal/mail/mailbox.go:44-47]().

Messages are stored as beads (issues) with the label `gt:message` [internal/mail/mailbox.go:165-165](). The mailbox handles both persistent messages and "wisps" (ephemeral messages) in a single query [internal/mail/mailbox.go:119-126]().

### Data Flow: Message Sending
The following diagram illustrates the flow of a message from the `gt mail send` command through the `Router` to the recipient's `Mailbox`.

**Message Dispatch Flow**
```mermaid
sequenceDiagram
    participant CLI as "gt mail send"
    participant Resolver as "mail.Resolver"
    participant Router as "mail.Router"
    participant Beads as "beads (Dolt DB)"
    participant Nudge as "nudge.Enqueue"

    CLI->>Resolver: Resolve(address) [internal/cmd/mail_send.go:158]
    Resolver-->>CLI: []Recipient (Direct, Queue, Channel)
    
    loop for each Recipient
        CLI->>Router: Send(Message) [internal/cmd/mail_send.go:209]
        Router->>Beads: Create Issue (gt:message) [internal/mail/router.go:300]
        
        alt !SuppressNotify
            Router->>Nudge: Enqueue/Notify [internal/mail/router.go:340]
        end
    end
```
Sources: [internal/mail/router.go:41-51](), [internal/mail/mailbox.go:37-48](), [internal/cmd/mail_send.go:142-231](), [internal/mail/router.go:290-350]()

## Addressing and Resolution

Gas Town uses a hierarchical addressing scheme that maps logical agent names to physical identities and storage locations.

### Address Formats
| Format | Target | Example |
| :--- | :--- | :--- |
| `mayor/` | Global Town Mayor | `mayor/` |
| `<rig>/witness` | Rig Supervisor | `gastown/witness` |
| `<rig>/refinery` | Rig Merge Manager | `gastown/refinery` |
| `<rig>/<polecat>` | Specific Worker | `gastown/Toast` |
| `list:<name>` | Mailing List | `list:oncall` |
| `queue:<name>` | Work Queue | `queue:ingest` |
| `channel:<name>` | Broadcast Channel | `channel:all-hands` |

### Identity Normalization
Addresses are normalized into a canonical `Identity` string used as the `assignee` in the beads database. For example, `gastown/polecats/Toast` and `gastown/Toast` both resolve to the identity `gastown/Toast` [internal/mail/types_test.go:27-29](). Town-level agents like the Mayor keep a trailing slash (e.g., `mayor/`) [internal/mail/types_test.go:15-16]().

### Group and List Expansion
The `mail.Resolver` [internal/mail/resolve.go:45-56]() expands abstract addresses:
*   **Mailing Lists:** Defined in `messaging.json`, these fan out to multiple individual recipients [internal/mail/router.go:148-162]().
*   **Queues:** Messages are sent to a virtual queue identity. Agents claim these messages using `gt mail claim` [internal/cmd/mail_queue.go:23-159]().
*   **Groups:** Beads-native groups defined by `gt:group` beads containing member lists [internal/beads/beads_group.go:138-142]().
*   **Announce Channels:** Broadcasts that are visible to any agent subscribed to the channel [internal/mail/router.go:178-186]().

Sources: [internal/cmd/mail.go:83-90](), [internal/mail/router.go:84-121](), [internal/mail/types_test.go:9-46](), [internal/cmd/mail_send.go:142-231](), [internal/mail/resolve.go:58-102]()

## Message Types and Delivery

### Message Tiers
Messages are categorized by `Priority` and `MessageType` to determine how they are presented to the recipient [internal/mail/types.go:12-47]().

| Priority | Bead Value | Behavior |
| :--- | :--- | :--- |
| `urgent` | 0 | Interrupts agent immediately via `nudge`. |
| `high` | 1 | Processed at next task boundary. |
| `normal` | 2 | Default informational message. |
| `low` | 3 | Background/backlog priority. |

### Two-Phase Delivery (Acknowledge)
To prevent message loss in highly concurrent environments, Gas Town uses a two-phase delivery mechanism:
1.  **Pending:** The message is written to the database with a `delivery_state:pending` label.
2.  **Acked:** When an agent checks their mail (e.g., via `gt mail check --inject`), the system marks the message as `delivered` by writing `delivery_state:acked` and `delivery_acked_by:<identity>` labels [internal/cmd/mail_check.go:96-99](). This ensures that even if a `nudge` (the notification layer) fails, the agent will see the message the next time it queries its mailbox.

### Wisps vs. Permanent Messages
*   **Wisp Messages:** Ephemeral messages used for transient coordination. They are stored in the Dolt database but marked with a `wisp` label [internal/mail/types.go:105-107](). They are automatically cleaned up during patrol squashes to prevent database bloat.
*   **Permanent Messages:** Standard messages that are preserved for the long term. These are created by passing `--permanent` to the send command [internal/cmd/mail_send.go:112-112]().

Sources: [internal/mail/types.go:12-47](), [internal/cmd/mail_check.go:70-118](), [internal/mail/mailbox.go:119-137]()

## Nudge and Session Injection

While the Mail System handles storage, the `nudge` system handles the "tap on the shoulder" that tells an agent to look at its mail.

### Delivery Modes
When the `Router` delivers mail, it can trigger a nudge in three modes:
1.  **wait-idle (Default):** The router waits for a recipient's session to become idle (determined by `DefaultIdleNotifyTimeout` [internal/mail/router.go:35]()) before falling back to a queued nudge.
2.  **queue:** Writes the notification to a file-based queue on disk. The agent's `UserPromptSubmit` hook or background poller drains this queue [internal/cmd/mail_check.go:105-115]().
3.  **immediate:** For urgent mail, the system can inject a system-reminder directly into the agent's session via `tmux send-keys`.

**Nudge Logic Architecture**
```mermaid
graph TD
    subgraph "mail.Router"
        Send[".Send()"]
    end

    subgraph "nudge.Package"
        Enqueue["nudge.Enqueue()"]
        WaitIdle["nudge.WaitForIdle()"]
        Immediate["tmux.SendKeys()"]
    end

    subgraph "Agent Session (tmux)"
        Poller["nudge-poller"]
        Hook["UserPromptSubmit Hook"]
        Prompt["Agent Prompt"]
    end

    Send --> Enqueue
    Enqueue --> WaitIdle
    WaitIdle -- "Timeout" --> Enqueue
    WaitIdle -- "Success" --> Immediate
    Immediate --> Prompt
    Enqueue -.-> Poller
    Enqueue -.-> Hook
    Poller --> Prompt
    Hook --> Prompt
```
Sources: [internal/mail/router.go:33-51](), [internal/mail/router.go:340-350](), [internal/cmd/mail_check.go:105-115]()

## E-Stop and DND Mechanism

### E-Stop (Emergency Stop)
The Mail System integrates with the E-Stop mechanism. When `gt mail check --inject` is called (usually by an agent's internal loop), it performs a defense-in-depth check for active E-Stops [internal/cmd/mail_check.go:76-80](). If a town-wide or rig-specific E-Stop is active, it injects a `<system-reminder>` that commands the agent to checkpoint its state and wait for the overseer to run `gt thaw` [internal/cmd/mail_check.go:82-89]().

### DND (Do Not Disturb)
Agents can enable DND mode to suppress notifications. While notifications are suppressed, the mail system ensures that messages are still delivered to the `Mailbox` [internal/mail/mailbox.go:112-117](). The agent can then view these messages later using `gt mail inbox` or `gt mail read` [internal/cmd/mail_inbox.go:35-133]().

Sources: [internal/cmd/mail_check.go:74-91](), [internal/cmd/mail_inbox.go:35-133](), [internal/mail/mailbox.go:112-117]()

---

# Page: tmux Session Management

# tmux Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/otel-data-model.md](docs/otel-data-model.md)
- [internal/acp/propulsion.go](internal/acp/propulsion.go)
- [internal/acp/propulsion_test.go](internal/acp/propulsion_test.go)
- [internal/agentlog/opencode.go](internal/agentlog/opencode.go)
- [internal/cmd/agent_log.go](internal/cmd/agent_log.go)
- [internal/cmd/deacon.go](internal/cmd/deacon.go)
- [internal/cmd/dnd_test.go](internal/cmd/dnd_test.go)
- [internal/cmd/nudge.go](internal/cmd/nudge.go)
- [internal/cmd/nudge_test.go](internal/cmd/nudge_test.go)
- [internal/config/groq.go](internal/config/groq.go)
- [internal/crew/manager.go](internal/crew/manager.go)
- [internal/daemon/daemon.go](internal/daemon/daemon.go)
- [internal/daemon/lifecycle.go](internal/daemon/lifecycle.go)
- [internal/daemon/polecat_health_test.go](internal/daemon/polecat_health_test.go)
- [internal/deacon/manager.go](internal/deacon/manager.go)
- [internal/deacon/manager_test.go](internal/deacon/manager_test.go)
- [internal/doctor/groq_compound_check.go](internal/doctor/groq_compound_check.go)
- [internal/doctor/groq_compound_check_test.go](internal/doctor/groq_compound_check_test.go)
- [internal/nudge/queue.go](internal/nudge/queue.go)
- [internal/nudge/queue_test.go](internal/nudge/queue_test.go)
- [internal/polecat/session_manager.go](internal/polecat/session_manager.go)
- [internal/polecat/session_manager_test.go](internal/polecat/session_manager_test.go)
- [internal/refinery/manager.go](internal/refinery/manager.go)
- [internal/session/agent_logging_unix.go](internal/session/agent_logging_unix.go)
- [internal/session/agent_logging_windows.go](internal/session/agent_logging_windows.go)
- [internal/session/lifecycle.go](internal/session/lifecycle.go)
- [internal/session/lifecycle_test.go](internal/session/lifecycle_test.go)
- [internal/tmux/dialog_acceptance_test.go](internal/tmux/dialog_acceptance_test.go)
- [internal/tmux/respawn_hook_test.go](internal/tmux/respawn_hook_test.go)
- [internal/tmux/session_creation_test.go](internal/tmux/session_creation_test.go)
- [internal/tmux/testmain_test.go](internal/tmux/testmain_test.go)
- [internal/tmux/tmux.go](internal/tmux/tmux.go)
- [internal/tmux/tmux_test.go](internal/tmux/tmux_test.go)
- [internal/witness/manager.go](internal/witness/manager.go)

</details>



Gas Town uses **tmux** as its foundational execution substrate for all agents. By wrapping agent processes (Claude, Gemini, etc.) in tmux sessions, Gas Town achieves persistent identity across transient network connections, deep process observability, and a robust "Zero-File-Config" (ZFC) architecture where the tmux server itself serves as the source of truth for session state.

## Session Architecture and ZFC

Gas Town adheres to the **ZFC (Zero-File-Config)** principle for session management: it does not maintain a separate database or state file to track which agents are "running." Instead, it queries the tmux server directly to determine the existence and health of sessions.

- **Socket Isolation**: To prevent interference with a user's personal tmux sessions, Gas Town uses a dedicated tmux socket (the "Town Socket"), derived from the town directory path to ensure uniqueness [internal/tmux/tmux.go:115-121](), [internal/tmux/tmux.go:187-190]().
- **Naming Convention**: Sessions follow a strict naming scheme: `gt-<rig>-p-<polecat>` for polecats [internal/polecat/session_manager.go:108-113](), `gt-<rig>-witness` for Witnesses [internal/witness/manager.go:67-69](), and `gt-<rig>-refinery` for Refineries [internal/refinery/manager.go:65-67]().
- **Environment Injection**: Crucial metadata (e.g., `GT_TOWN_ROOT`, `GT_ROLE`, `BD_ACTOR`) is injected into the tmux session environment table via `-e` flags during creation. This ensures that the initial shell and all descendant processes (like `bd`) inherit the correct context [internal/deacon/manager.go:136-141](), [internal/witness/manager.go:190-195]().

### Data Flow: Session Creation
The following diagram illustrates how a request to start an agent flows through the system into a tmux session.

**Agent Startup Flow**
```mermaid
sequenceDiagram
    participant C as "gt start / gt up"
    participant M as "witness.Manager / deacon.Manager"
    participant T as "tmux.Tmux"
    participant X as "tmux server"

    C->>M: "Start(agentOverride)"
    M->>T: "NewSessionWithCommandAndEnv(sessionID, workDir, command, env)"
    T->>X: "tmux -L <sock> new-session -d -s <ID> -c <dir> -e VAR=VAL <cmd>"
    M->>T: "SetRemainOnExit(sessionID, true)"
    M->>T: "SetAutoRespawnHook(sessionID)"
    Note over M,X: "Agent runs 'gt prime --hook' to signal readiness"
```
Sources: [internal/deacon/manager.go:139-146](), [internal/witness/manager.go:190-200](), [internal/tmux/tmux.go:305-330]()

---

## Session Health and Zombie Detection

Gas Town distinguishes between a **Healthy** session (tmux alive, agent process running) and a **Zombie** session (tmux alive, agent process dead).

### CheckSessionHealth and IsAgentAlive
The `tmux.Tmux` package provides the `CheckSessionHealth` function, which performs a multi-stage check:
1. **Existence**: Does the tmux session exist via `HasSession`? [internal/tmux/tmux.go:410-430]()
2. **Process Liveness**: Does the `pane_current_command` match the expected agent (e.g., `claude`, `node`)? [internal/tmux/tmux.go:835-850]()
3. **Readiness**: Has the agent set the `GT_AGENT_READY` environment variable? [internal/tmux/tmux.go:192-196]()
4. **Inactivity**: Has the session produced output within the `maxInactivity` threshold? [internal/tmux/tmux.go:855-870]()

| Status | Meaning |
| :--- | :--- |
| `SessionHealthy` | Tmux session exists and the agent process is active. |
| `SessionNotFound` | No tmux session exists. |
| `SessionZombie` | Tmux session exists but the agent process has exited (e.g., crashed). |
| `SessionHung` | Agent is alive but has not produced output for a long period. |

Sources: [internal/tmux/tmux.go:760-780](), [internal/witness/manager.go:45-54](), [internal/refinery/manager.go:74-79]()

---

## Deep Kill: KillSessionWithProcesses

Standard tmux session termination (`tmux kill-session`) often leaves orphaned descendant processes, especially when agents use shell-based tools. Gas Town implements a "Deep Kill" strategy to ensure all descendants are reaped.

The `KillSessionWithProcesses` function:
1. Queries tmux for the **PID** of the process running in the session's pane [internal/tmux/tmux.go:610-625]().
2. Recursively identifies all child processes of that PID using a parent→children map [internal/util/exec_unix.go:10-25]().
3. Sends `SIGKILL` to the entire process tree to ensure a clean slate before destroying the tmux session [internal/tmux/tmux.go:630-650]().

Sources: [internal/tmux/tmux.go:600-655](), [internal/daemon/lifecycle.go:185-195](), [internal/cmd/down.go:180-195]()

---

## Auto-Respawn and Nudge Poller

The **Deacon** and **Witness** agents act as watchdogs. They use the `tmux` package to monitor and recover failed sessions.

### Auto-Respawn Hook
Gas Town configures tmux to automatically respawn the agent process if it exits. This is achieved via `SetAutoRespawnHook`, which sets the `remain-on-exit` option and binds a handler to the `pane-died` event [internal/deacon/manager.go:169-177](), [internal/tmux/tmux.go:730-755](). This prevents crash loops where the daemon repeatedly restarts a session that could have recovered itself.

### Nudge Poller
To ensure agents don't sit idle, Gas Town uses a **Nudge** mechanism:
- **Serialization**: Nudges to the same session are serialized via `sessionNudgeLocks` (channel-based semaphores) to prevent garbled input [internal/tmux/tmux.go:25-36]().
- **Wait-Idle Mode**: The `nudge` command can wait for the agent to become idle (prompt visible) before delivering input [internal/tmux/tmux.go:42-49]().
- **Agent Readiness**: `WaitForCommand` blocks until the agent is fully initialized, checking for the `GT_AGENT_READY` environment variable [internal/tmux/tmux.go:660-685]().

**System Health Entities**
```mermaid
graph TD
    subgraph "Code Entity Space"
        D["internal/daemon/daemon.go: Daemon"]
        T["internal/tmux/tmux.go: Tmux"]
        W["internal/witness/manager.go: Manager"]
        R["internal/refinery/manager.go: Manager"]
        P["internal/polecat/session_manager.go: SessionManager"]
    end

    subgraph "Natural Language Space"
        H["Heartbeat Loop"]
        ZK["Zombie Killer"]
        RD["Readiness Detection"]
        NP["Nudge Poller"]
        DK["Deep Kill (SIGKILL tree)"]
    end

    D -- "monitors" --> T
    W -- "starts/stops" --> T
    R -- "starts/stops" --> T
    P -- "starts/stops" --> T
    
    H -.-> D
    ZK -.-> T
    RD -.-> T
    NP -.-> T
    DK -.-> T
    
    T -- "executes" --> TMUX["tmux -L <sock> capture-pane"]
```
Sources: [internal/daemon/daemon.go:48-60](), [internal/tmux/tmux.go:182-185](), [internal/witness/manager.go:34-36](), [internal/refinery/manager.go:38-42](), [internal/polecat/session_manager.go:43-47]()

---

## Implementation Details: Environment Injection

When starting a session, Gas Town injects a specific set of environment variables to ensure the agent knows its identity and context. This is done inline during `NewSessionWithCommandAndEnv` to avoid race conditions [internal/deacon/manager.go:136-141]().

| Variable | Purpose |
| :--- | :--- |
| `GT_TOWN_ROOT` | Root of the Gas Town workspace [internal/daemon/daemon.go:181-183](). |
| `GT_ROLE` | Compound identity of the agent (e.g., `rig/polecats/name`) [internal/deacon/manager.go:137-142](). |
| `GT_RIG` | The specific rig the agent is assigned to [internal/polecat/session_manager_test.go:257-258](). |
| `BD_ACTOR` | The identity used for signing beads and git commits [internal/polecat/session_manager_test.go:257-258](). |
| `GT_AGENT_READY` | Signal set by `gt prime --hook` when initialization is complete [internal/tmux/tmux.go:192-196](). |
| `GT_PANE_ID` | Unique tmux pane identifier recorded for ZFC liveness tracking [internal/deacon/manager.go:149-151](). |

Sources: [internal/deacon/manager.go:135-151](), [internal/tmux/tmux.go:435-465](), [internal/polecat/session_manager_test.go:250-258]()

---

# Page: Agent Priming and Session Initialization

# Agent Priming and Session Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/beads/routes.go](internal/beads/routes.go)
- [internal/beads/routes_test.go](internal/beads/routes_test.go)
- [internal/beads/store.go](internal/beads/store.go)
- [internal/cmd/beads_db_init_test.go](internal/cmd/beads_db_init_test.go)
- [internal/cmd/beads_routing_integration_test.go](internal/cmd/beads_routing_integration_test.go)
- [internal/cmd/handoff.go](internal/cmd/handoff.go)
- [internal/cmd/handoff_test.go](internal/cmd/handoff_test.go)
- [internal/cmd/hook.go](internal/cmd/hook.go)
- [internal/cmd/hook_show_integration_test.go](internal/cmd/hook_show_integration_test.go)
- [internal/cmd/hook_slot_integration_test.go](internal/cmd/hook_slot_integration_test.go)
- [internal/cmd/hook_test.go](internal/cmd/hook_test.go)
- [internal/cmd/install.go](internal/cmd/install.go)
- [internal/cmd/install_integration_test.go](internal/cmd/install_integration_test.go)
- [internal/cmd/molecule_status.go](internal/cmd/molecule_status.go)
- [internal/cmd/molecule_status_test.go](internal/cmd/molecule_status_test.go)
- [internal/cmd/prime.go](internal/cmd/prime.go)
- [internal/cmd/prime_output.go](internal/cmd/prime_output.go)
- [internal/cmd/prime_output_test.go](internal/cmd/prime_output_test.go)
- [internal/cmd/prime_session.go](internal/cmd/prime_session.go)
- [internal/cmd/prime_session_test.go](internal/cmd/prime_session_test.go)
- [internal/cmd/prime_test.go](internal/cmd/prime_test.go)
- [internal/cmd/rig_integration_test.go](internal/cmd/rig_integration_test.go)
- [internal/cmd/role.go](internal/cmd/role.go)
- [internal/cmd/role_boot_test.go](internal/cmd/role_boot_test.go)
- [internal/cmd/role_e2e_test.go](internal/cmd/role_e2e_test.go)
- [internal/cmd/seance.go](internal/cmd/seance.go)
- [internal/cmd/seance_test.go](internal/cmd/seance_test.go)
- [internal/cmd/unsling.go](internal/cmd/unsling.go)
- [internal/polecat/manager_integration_test.go](internal/polecat/manager_integration_test.go)
- [internal/session/startup.go](internal/session/startup.go)
- [internal/session/startup_test.go](internal/session/startup_test.go)
- [internal/testutil/dolt_cleanup.go](internal/testutil/dolt_cleanup.go)
- [scripts/migration-test/vm-integration-test.sh](scripts/migration-test/vm-integration-test.sh)

</details>



The `gt prime` command is the foundational entry point for every Gas Town agent session. It is responsible for detecting the agent's role from the filesystem hierarchy, initializing session state, and injecting work context into the execution environment. By bridging the gap between the filesystem and the LLM runtime, `gt prime` ensures that agents operate with the correct identity, permissions, and task awareness.

## Role Detection and Hierarchy

Gas Town uses a **Discovery-over-Tracking** philosophy. Instead of relying on a centralized registry to tell an agent what it is, `gt prime` infers the agent's role based on its current working directory (CWD) relative to the `townRoot` [internal/cmd/prime.go:129-137]().

| Directory Pattern | Inferred Role | Context Provided |
| :--- | :--- | :--- |
| `mayor/` or `<rig>/mayor/` | **Mayor** | Global coordination, rig list, global beads [internal/cmd/prime.go:54](). |
| `deacon/` | **Deacon** | Infrastructure watchdog, town-level health [internal/cmd/prime.go:55](). |
| `<rig>/witness/rig/` | **Witness** | Rig lifecycle management, polecat monitoring [internal/cmd/prime.go:57](). |
| `<rig>/refinery/rig/` | **Refinery** | Merge queue management, integration branch status [internal/cmd/prime.go:58](). |
| `<rig>/polecats/<name>/` | **Polecat** | Worker-specific worktree, assigned bead/molecule [internal/cmd/prime.go:59](). |
| `<rig>/crew/<name>/` | **Crew** | Persistent human-managed workspace [internal/cmd/prime.go:60](). |
| `deacon/dogs/<name>/` | **Dog** | Infrastructure helper (e.g., `reaper`, `doctor_dog`) [internal/cmd/prime.go:61](). |

The detection logic is implemented in `GetRoleWithContext` [internal/cmd/role.go:172-183](). If a role cannot be determined from the path, it falls back to the `GT_ROLE` environment variable [internal/cmd/role.go:179-180]().

### Identity Locking
To prevent "split-brain" scenarios where multiple LLM processes attempt to control the same agent identity, Gas Town uses identity locks. `gt prime` checks for existing locks in the agent's directory via `getAgentIdentity` [internal/cmd/prime.go:198-202](). For specialized agents like **Dogs**, the manager acquires an exclusive lock before performing state operations [internal/cmd/molecule_status.go:101-105]().

Sources: [internal/cmd/prime.go:54-63](), [internal/cmd/prime.go:70-78](), [internal/cmd/role.go:172-210](), [internal/cmd/molecule_status.go:35-105]()

---

## Hook Mode and LLM Runtimes

When running inside an LLM runtime (like Claude Code or Gemini CLI), `gt prime --hook` is invoked via the `SessionStart` hook [internal/cmd/prime.go:81-101](). This mode enables specialized session handling:

1.  **Session ID Resolution**: `gt prime` attempts to resolve a unique session ID across different runtimes. It prioritizes `GT_SESSION_ID` (env), then `CLAUDE_SESSION_ID` (env), then reads from stdin JSON (Claude Code format), and finally falls back to a persisted file at `.runtime/session_id` [internal/cmd/prime.go:85-91]().
2.  **Session Persistence**: Once resolved, the session ID is used to track the agent's lifecycle across restarts [internal/cmd/prime.go:145-147]().
3.  **Source Detection**: The command identifies if the session is a fresh `startup`, a `resume` after a pause, or a `compact` (context window reset) [internal/cmd/prime.go:42-44]().

### Session Start Data Flow

The following diagram illustrates how `gt prime --hook` bridges the LLM runtime to the Gas Town environment.

**Diagram: Hook Initialization and Context Injection**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Runtime["LLM Runtime (Claude/Gemini)"]
        Stdin["Stdin JSON (session_id, source)"]
    end

    subgraph "CodeEntitySpace"
        Prime["internal/cmd/prime.go:runPrime"]
        RoleCtx["internal/cmd/role.go:RoleContext"]
        InjectWork["internal/cmd/prime.go:injectWorkContext"]
        TmuxSet["internal/tmux/tmux.go:SetEnvironment"]
    end

    Runtime -- "Executes" --> Prime
    Stdin -- "Reads" --> Prime
    Prime -- "Resolves ID" --> RoleCtx
    Prime -- "Finds Hooked Bead" --> InjectWork
    InjectWork -- "Updates Tmux Env" --> TmuxSet
    TmuxSet -- "Propagates to" --> Runtime
```
Sources: [internal/cmd/prime.go:81-101](), [internal/cmd/prime.go:145-147](), [internal/cmd/role.go:27-39](), [internal/cmd/prime.go:190-192]()

---

## Session State and Recovery

`gt prime` determines the **Session State** to tell the agent how it should behave upon entry [internal/cmd/prime.go:110-113]().

| State | Condition | Agent Behavior |
| :--- | :--- | :--- |
| **Normal** | Fresh start, no special markers. | Standard initialization. |
| **Post-Handoff** | A `HANDOFF` marker exists in the directory. | Resume work from the predecessor's state [internal/cmd/prime.go:209-210](). |
| **Crash Recovery** | Session exists but process is gone. | Clean up stale locks and re-initialize. |
| **Compact/Resume** | `GT_HOOK_SOURCE` is `compact` or `resume`. | **Fast Path**: Skips heavy DB queries; confirms identity and injects new mail only [internal/cmd/prime.go:177-180](). |

### The Handoff Mechanism
The `gt handoff` command is the canonical way to rotate an agent session. It creates a handoff marker and sends a `🤝 HANDOFF` mail to the successor [internal/cmd/handoff.go:35-65](). `gt prime` detects this marker via `checkHandoffMarker`, provides context to the new agent, and then deletes the marker to prevent loops [internal/cmd/prime.go:149-155](). 

If a polecat attempts to `handoff`, it is redirected to `gt done --status DEFERRED`, allowing the **Witness** to handle the lifecycle [internal/cmd/handoff.go:152-161]().

Sources: [internal/cmd/prime.go:157-180](), [internal/cmd/handoff.go:35-65](), [internal/cmd/handoff.go:152-161](), [internal/cmd/prime.go:209-210]()

---

## Work Context Injection

A critical role of `gt prime` is the **Propulsion Principle**: ensuring the agent knows exactly what to do next without being told by a human.

1.  **Work Discovery**: `gt prime` calls `findAgentWork` to query the `agent_beads` table for any bead "hooked" to this specific agent identity [internal/cmd/prime.go:190-192]().
2.  **Environment Injection**: The hooked bead ID is injected into the process environment and the **tmux session environment** via `injectWorkContext` [internal/cmd/prime.go:187-189](). This ensures that every subsequent command the agent runs (like `gt done` or `bd comment`) is automatically attributed to the correct task.
3.  **Role Context**: `outputPrimeContext` uses templates to render role-specific instructions (e.g., `RoleMayor`, `RoleWitness`) [internal/cmd/prime_output.go:27-59](). It also loads operator-provided directives from `directives/<role>.md` [internal/cmd/prime_output.go:104-121]().

**Diagram: Work Attribution Flow**
```mermaid
graph LR
    subgraph "DataLayer"
        DB[("Dolt: agent_beads table")]
    end

    subgraph "Initialization"
        Find["internal/cmd/prime.go:findAgentWork"]
        Inject["internal/cmd/prime.go:injectWorkContext"]
    end

    subgraph "ExecutionSubstrate"
        TmuxEnv["internal/tmux/tmux.go:SetEnvironment"]
        ProcEnv["os.Setenv GT_WORK_BEAD"]
    end

    subgraph "NaturalLanguageSpace"
        SubCmds["Agent runs subsequent CLI commands (e.g. gt done)"]
    end

    DB -- "Query" --> Find
    Find -- "Bead ID" --> Inject
    Inject --> TmuxEnv
    Inject --> ProcEnv
    TmuxEnv -- "Inherited by" --> SubCmds
```
Sources: [internal/cmd/prime.go:190-192](), [internal/cmd/prime_output.go:27-121](), [internal/cmd/prime.go:187-189]()

---

## Seance and Discovery

The **Seance** mechanism allows agents and operators to discover the history and status of sessions across the town.
- **Session Events**: Every time `gt prime` runs, it contributes to the town's session state [internal/cmd/prime.go:123-124]().
- **Discovery**: The `gt seance` command queries these records to reconstruct the timeline of which agents were active, what session IDs they used, and what work they were performing [internal/cmd/molecule_status.go:138-150]().
- **Communion**: An operator or agent can use session history to ask questions about past decisions, maintaining the "chain of thought" across handoffs [internal/cmd/handoff.go:51-54]().

### Runtime Fallbacks
For agents without native hook support, Gas Town provides wrapper scripts (e.g., `gt-codex`, `gt-gemini`) that ensure `gt prime` is called during session initialization [internal/cmd/install.go:91-92](). This ensures that even "dumb" runtimes are primed with context before they begin work.

Sources: [internal/cmd/prime.go:123-124](), [internal/cmd/molecule_status.go:138-150](), [internal/cmd/handoff.go:51-54](), [internal/cmd/install.go:91-92]()

---

# Page: ACP Proxy: Headless and Sandboxed Agent Execution

# ACP Proxy: Headless and Sandboxed Agent Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.githooks/pre-push](.githooks/pre-push)
- [.githooks/pre-push_test.sh](.githooks/pre-push_test.sh)
- [.github/workflows/block-internal-prs.yml](.github/workflows/block-internal-prs.yml)
- [internal/acp/forward_from_agent_test.go](internal/acp/forward_from_agent_test.go)
- [internal/acp/is_propulsion_trigger_test.go](internal/acp/is_propulsion_trigger_test.go)
- [internal/acp/keepalive_test.go](internal/acp/keepalive_test.go)
- [internal/acp/large_message_test.go](internal/acp/large_message_test.go)
- [internal/acp/parity_test.go](internal/acp/parity_test.go)
- [internal/acp/proxy.go](internal/acp/proxy.go)
- [internal/acp/proxy_test.go](internal/acp/proxy_test.go)
- [internal/agent/provider/acp.go](internal/agent/provider/acp.go)
- [internal/agent/provider/provider.go](internal/agent/provider/provider.go)
- [internal/agent/provider/provider_test.go](internal/agent/provider/provider_test.go)
- [internal/cmd/tap_guard.go](internal/cmd/tap_guard.go)
- [internal/cmd/tap_list.go](internal/cmd/tap_list.go)
- [internal/hooks/templates/omp/gastown-hook.ts](internal/hooks/templates/omp/gastown-hook.ts)
- [internal/hooks/templates/pi/gastown-hooks.js](internal/hooks/templates/pi/gastown-hooks.js)
- [internal/mayor/cleanup_test.go](internal/mayor/cleanup_test.go)
- [internal/wasteland/spider.go](internal/wasteland/spider.go)
- [internal/wasteland/spider_integration_test.go](internal/wasteland/spider_integration_test.go)
- [internal/wasteland/spider_test.go](internal/wasteland/spider_test.go)

</details>



The **Agent Control Protocol (ACP)** proxy is Gas Town's mechanism for integrating interactive coding agents into headless environments, such as IDEs or sandboxed containers. It acts as a bidirectional JSON-RPC bridge between the Gas Town orchestration layer and the agent's standard input/output streams.

## Overview and Architecture

The ACP Proxy ([internal/acp/proxy.go:42-83]()) allows Gas Town to treat interactive CLI agents as structured services. While Gas Town primarily orchestrates agents via `tmux` and `send-keys` (Tier 0/1), the ACP Proxy provides a "Tier 3" deep integration for IDEs. It translates JSON-RPC messages from a UI (like a VS Code extension or the Gas Town TUI) into the specific input format required by the agent, and captures the agent's output for structured reporting.

### Key Components

*   **`Proxy` Struct**: The central coordinator that manages the agent subprocess, its lifecycle, and the message-passing goroutines [internal/acp/proxy.go:42-83]().
*   **JSON-RPC Bridge**: Implements a standard `2.0` protocol for requests, responses, and notifications [internal/acp/proxy.go:94-101]().
*   **Heartbeat Mechanism**: Monitors agent liveness and prevents session timeouts by periodically sending "pings" or mode-setting requests [internal/acp/keepalive_test.go:13-21]().
*   **Propulsion Engine**: A specialized state machine that detects when an agent has entered an autonomous loop and suppresses external UI interference [internal/acp/forward_from_agent_test.go:138-142]().
*   **Propeller**: A background worker that watches the nudge queue and injects asynchronous messages (nudges) into the active ACP session [internal/acp/propulsion.go:120-136]().

### Data Flow Diagram: ACP Proxy Message Routing

The following diagram illustrates how the `Proxy` entity bridges the User Interface (Standard I/O) with the Agent Subprocess, specifically identifying the code-level message handling functions.

```mermaid
graph TD
    subgraph "User Interface (IDE/TUI)"
        UI_IN["stdin"]
        UI_OUT["stdout"]
    end

    subgraph "ACP Proxy [internal/acp/proxy.go]"
        P["Proxy Struct"]
        FWD_TO["forwardToAgent()"]
        FWD_FROM["forwardFromAgent()"]
        KEEPALIVE["runKeepAlive()"]
        WRITE_A["writeToAgent()"]
        INJECT["InjectNotificationToUI()"]
    end

    subgraph "Agent Subprocess"
        A_IN["agentStdin (Pipe)"]
        A_OUT["agentStdout (Pipe)"]
        A_ERR["agentStderr (Pipe)"]
    end

    UI_IN -->|JSON-RPC| FWD_TO
    FWD_TO -->|Calls| WRITE_A
    WRITE_A -->|Write| A_IN
    A_OUT -->|Read| FWD_FROM
    FWD_FROM -->|JSON-RPC| UI_OUT
    A_ERR -->|forwardAgentStderr()| ACP_LOG["acp.log"]
    
    KEEPALIVE -.->|Heartbeat| WRITE_A
    INJECT -.->|Notification| UI_OUT
```
**Sources:** [internal/acp/proxy.go:42-83](), [internal/acp/proxy.go:181-242](), [internal/acp/proxy.go:244-266](), [internal/acp/proxy_test.go:99-105]()

---

## Command Allowlists and Tap Guard

To ensure safety in sandboxed or headless execution, Gas Town implements a "Tap Guard" system that intercepts dangerous operations before they reach the shell.

### Guardrails and Policies
The `tap guard` command [internal/cmd/tap_guard.go:12-37]() is used as a `PreToolUse` hook in LLM runtimes (like Claude Code). It blocks operations that violate Gas Town's autonomous model (GUPP principle).

*   **PR Workflow Guard**: Blocks `gh pr create`, `git checkout -b`, and `git switch -c` because Gas Town agents are designed to push directly to `main` or specific polecat branches [internal/cmd/tap_guard.go:39-62]().
*   **Context Detection**: The guard uses `isGasTownAgentContext()` to determine if it's running inside a managed session by checking environment variables like `GT_POLECAT`, `GT_CREW`, or `GT_WITNESS` [internal/cmd/tap_guard.go:109-123]().
*   **Maintainer Protection**: It also prevents accidental PRs from the core repository by checking if the origin remote is `steveyegge/gastown` [internal/cmd/tap_guard.go:143-154]().

### Integration Hooks
These guards are deployed via JavaScript/TypeScript templates for various runtimes:
*   **Pi Extension**: Uses `pi.on("tool_call", ...)` to execute `gt tap guard pr-workflow` [internal/hooks/templates/pi/gastown-hooks.js:93-111]().
*   **Oh-My-Pi (OMP)**: Implements similar logic in TypeScript [internal/hooks/templates/omp/gastown-hook.ts:108-126]().

### Git Push Guardrails
Beyond the interactive tap guard, a server-side `.githooks/pre-push` script enforces branch protection. It blocks pushes to arbitrary feature branches unless an `upstream` remote exists (indicating a fork workflow) [.githooks/pre-push:37-58](). It also prevents accidental landing of integration branches unless `GT_INTEGRATION_LAND=1` is set [.githooks/pre-push:66-95]().

---

## Propulsion Mechanism

Propulsion is a state where the agent is executing a multi-step plan autonomously. During propulsion, the ACP Proxy suppresses incoming UI messages to prevent "split-brain" scenarios where the human and the agent both try to control the session [internal/acp/forward_from_agent_test.go:138-142]().

### Propulsion Triggers
The proxy monitors the agent's output for specific strings or JSON notifications that signal the start of autonomous work [internal/acp/forward_from_agent_test.go:228-232]():
*   `## 🚨 AUTONOMOUS WORK MODE 🚨`
*   `→ PROPULSION PRINCIPLE: Work is on your hook. RUN IT.`
*   `→ EXECUTE THIS STEP NOW.`
*   JSON notification: `session/update` with `gt/eventType: "propulsion_start"` [internal/acp/forward_from_agent_test.go:261-266]().

### The Propeller and Nudge Delivery
The `Propeller` [internal/acp/propulsion.go:120-136]() uses a watcher to monitor the nudge queue [internal/acp/propulsion.go:177-183](). When a nudge is enqueued (e.g., via `gt nudge`), the Propeller:
1.  Drains the queue [internal/acp/propulsion.go:198]().
2.  Formats the messages for the agent [internal/acp/propulsion.go:209]().
3.  Injects them into the ACP session using `session/update` notifications [internal/acp/propulsion.go:235-238]().
4.  If the session is unavailable (no `sessionID`), it requeues the nudges for later delivery [internal/acp/propulsion.go:230-232]().

### Logic Flow: Propulsion and Nudge Injection

```mermaid
sequenceDiagram
    participant W as Nudge Watcher
    participant Prop as Propeller [internal/acp/propulsion.go]
    participant P as Proxy [internal/acp/proxy.go]
    participant A as Agent Subprocess

    W->>Prop: Events() triggered
    Prop->>Prop: deliverNudges()
    Prop->>P: SessionID() check
    alt Session Active
        Prop->>P: notify(text, meta, urgent)
        P->>A: Write JSON-RPC "session/update"
    else Session Inactive
        Prop->>Prop: Requeue Nudges
    end
```
**Sources:** [internal/acp/propulsion.go:175-194](), [internal/acp/propulsion.go:197-238](), [internal/acp/propulsion_test.go:75-108](), [internal/acp/forward_from_agent_test.go:228-266]()

---

## Session Lifecycle and Keepalive

The proxy ensures that the agent process remains healthy and responsive through several background tasks.

### PID Management
The `Mayor` role tracks the ACP proxy process via a PID file. This allows the system to detect if a proxy is already active or if a stale process needs cleanup [internal/acp/proxy.go:148-150]().

### Heartbeat (Keepalive)
The `runKeepAlive` function [internal/acp/keepalive_test.go:52]() monitors the `lastActivity` timestamp [internal/acp/proxy.go:68](). If the agent has been idle for more than 45 seconds, the proxy sends a heartbeat message (typically `session/set_mode` or a custom ping) to ensure the connection hasn't timed out [internal/acp/keepalive_test.go:54-65]().

### Recovery
If an agent is "busy" (waiting on a prompt response) but remains idle for too long (e.g., 70 seconds), the proxy performs a **Force Recovery** [internal/acp/keepalive_test.go:92-106](). It clears the `activePromptID` and sends a new heartbeat to kick the agent back into a responsive state.

### Startup Prompting
The proxy can be configured with a `startupPrompt` [internal/acp/proxy.go:152-161](). Upon successful handshake (`session/new`), the proxy automatically injects this prompt into the agent to begin the workflow without manual user intervention [internal/acp/proxy.go:30-35]().

| Feature | Implementation Detail |
| :--- | :--- |
| **Activity Tracking** | `lastActivity` atomic counter updated on every message [internal/acp/proxy.go:68](). |
| **Heartbeat Threshold** | 45 seconds of inactivity triggers a ping [internal/acp/keepalive_test.go:55-56](). |
| **Force Recovery** | 70 seconds of inactivity while "busy" clears active prompts [internal/acp/keepalive_test.go:92-95](). |
| **Tap Guard** | Intercepts `gh pr create` and feature branch creation [internal/cmd/tap_guard.go:39-62](). |

**Sources:** [internal/acp/proxy.go:68-69](), [internal/acp/keepalive_test.go:13-21](), [internal/acp/keepalive_test.go:92-106](), [internal/acp/proxy.go:152-179](), [internal/cmd/tap_guard.go:12-62]()

---

# Page: Data Layer: Dolt and Beads Storage

# Data Layer: Dolt and Beads Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/contrib-harnesses/README.md](docs/contrib-harnesses/README.md)
- [docs/contrib-harnesses/polecat-pr-flow/README.md](docs/contrib-harnesses/polecat-pr-flow/README.md)
- [docs/contrib-harnesses/polecat-pr-flow/mol-polecat-work.toml](docs/contrib-harnesses/polecat-pr-flow/mol-polecat-work.toml)
- [docs/contrib-harnesses/polecat-pr-flow/polecat.md](docs/contrib-harnesses/polecat-pr-flow/polecat.md)
- [docs/design/architecture.md](docs/design/architecture.md)
- [docs/design/directives-and-overlays.md](docs/design/directives-and-overlays.md)
- [docs/design/dolt-storage.md](docs/design/dolt-storage.md)
- [docs/design/formula-resolution.md](docs/design/formula-resolution.md)
- [docs/design/mol-mall-design.md](docs/design/mol-mall-design.md)
- [docs/design/property-layers.md](docs/design/property-layers.md)
- [docs/design/scheduler.md](docs/design/scheduler.md)
- [docs/design/witness-at-team-lead.md](docs/design/witness-at-team-lead.md)
- [internal/cmd/dolt.go](internal/cmd/dolt.go)
- [internal/daemon/dolt.go](internal/daemon/dolt.go)
- [internal/daemon/dolt_backoff_test.go](internal/daemon/dolt_backoff_test.go)
- [internal/doctor/migration_check.go](internal/doctor/migration_check.go)
- [internal/doctor/migration_check_test.go](internal/doctor/migration_check_test.go)
- [internal/doltserver/doltserver.go](internal/doltserver/doltserver.go)
- [internal/doltserver/doltserver_test.go](internal/doltserver/doltserver_test.go)

</details>



The Gas Town data layer provides a version-controlled, relational storage system for "Beads" (work units) and "Wisps" (ephemeral messages). It leverages **Dolt**, a SQL database with Git-like versioning capabilities, to ensure data integrity, auditability, and multi-agent concurrency [docs/design/dolt-storage.md:11-16]().

## Dolt SQL Backend

Gas Town uses Dolt as its primary structured storage engine. Unlike traditional SQL databases, Dolt allows the system to branch, merge, and diff the database state. This is critical for managing agent workflows where work may be staged or rolled back [docs/design/dolt-storage.md:171-182]().

### Server vs. Embedded Mode
The system supports two operational modes:
1.  **Server Mode (Default):** A centralized `dolt sql-server` runs on port `3307` [internal/doltserver/doltserver.go:139-140](). This allows multiple agents (Witness, Refinery, Polecats) to connect simultaneously via the MySQL protocol [internal/doltserver/doltserver.go:3-4]().
2.  **Embedded Mode:** Used for local CLI operations where no server is running, though it is limited by single-writer locks [internal/cmd/dolt.go:135-143]().

### Database Topology
All data is centralized in the `.dolt-data/` directory at the Town root [internal/doltserver/doltserver.go:9-17](). Each Rig (e.g., `hq`, `gastown`, `beads`) is provisioned with its own dedicated database within this directory [internal/cmd/dolt.go:33-35](). The daemon manages the server lifecycle, including auto-start and health checks every 30 seconds [internal/daemon/dolt.go:22-26]().

### Dolt and Beads Mapping
The following diagram illustrates how the logical "Beads" system maps to the physical Dolt infrastructure.

**Diagram: Data Layer Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        ["Work Unit (Bead)"] -- "maps to" --> B1["Issue Row"]
        ["Message (Wisp)"] -- "maps to" --> B2["Ignored Issue Row"]
        ["Rig Storage"] -- "maps to" --> B3["Dolt Database"]
    end

    subgraph "Code Entity Space"
        B1 -- "defined in" --> D["internal/beads.Issue"]
        B2 -- "managed via" --> E["dolt_ignore table"]
        B3 -- "managed by" --> F["internal/daemon.DoltServerManager"]
        G[".dolt-data/"] -- "contains" --> B3
    end
```
Sources: [internal/doltserver/doltserver.go:1-27](), [internal/daemon/dolt.go:115-160](), [internal/cmd/dolt.go:20-36](), [docs/design/dolt-storage.md:160-163]()

---

## Beads Storage System

Beads are the fundamental unit of work tracking. The storage layer ensures that every change to a bead is recorded as an event, providing a full audit trail [docs/design/dolt-storage.md:139-141]().

### Data Model
The storage layer manages several primary entities represented in the SQL schema:
*   **Issues:** The core bead record containing `id`, `title`, `status`, `assignee`, and `metadata` JSON [docs/design/dolt-storage.md:103-122]().
*   **Dependencies:** Relationships between beads, such as `blocks` or `parent-child` [docs/design/dolt-storage.md:125-130]().
*   **Events:** A ledger of state transitions and agent audit trails, recording `old_value` and `new_value` [docs/design/dolt-storage.md:141]().
*   **Labels:** Categorization tags associated with beads [docs/design/dolt-storage.md:133-137]().

### Routing and Metadata
Agents locate their database via `metadata.json` files located in their respective `.beads/` directories [internal/doctor/migration_check.go:25-32](). This file specifies the `backend` (dolt), `dolt_mode` (server), and the specific `dolt_database` name [internal/doctor/migration_check.go:149-168]().

**Diagram: Storage Component Interaction**
```mermaid
graph LR
    subgraph "Agent Process"
        H["internal/beads.Store"]
        L["internal/beads.SDK"]
    end

    subgraph "Dolt Infrastructure"
        I["dolt sql-server"]
        J["metadata.json"]
        K[".dolt-data/"]
    end

    H -- "reads config" --> J
    L -- "executes" --> M["bd command"]
    M -- "SQL via MySQL Protocol" --> I
    I -- "persists to" --> K
```
Sources: [internal/doltserver/doltserver.go:1-17](), [internal/doctor/migration_check.go:141-161](), [internal/cmd/dolt.go:135-143](), [docs/design/dolt-storage.md:42-46]()

---

## Lifecycle and Maintenance

Management of the data layer is split between the background Daemon and manual CLI commands.

### 7.1 Dolt Server: Lifecycle and Health Management
The `DoltServerManager` in the daemon handles the automated startup, health probing, and crash restart with exponential backoff [internal/daemon/dolt.go:116-132](). It includes logic to detect "imposter" servers hijacking the port [internal/cmd/dolt.go:89-105]() and handles read-only recovery by restarting the server if write probes fail [internal/cmd/dolt.go:201-215]().
For details, see [Dolt Server: Lifecycle and Health Management](#7.1).

### 7.2 Backup, Compaction, and Dolt Plugins
To prevent database bloat and ensure durability, Gas Town employs a JSONL-based backup system. Maintenance is supported by the `gt dolt init` command which repairs broken workspace configurations [internal/cmd/dolt.go:38-54]() and the `gt compact` suite.
For details, see [Backup, Compaction, and Dolt Plugins](#7.2).

### Migration and Health Checks
The `gt doctor` framework includes a `DoltMetadataCheck` to ensure all rigs are correctly pointed at the centralized server rather than isolated local databases [internal/doctor/migration_check.go:25-45](). The `gt dolt migrate` command facilitates moving legacy local databases from `.beads/dolt/` into the centralized `.dolt-data/` structure [internal/cmd/dolt.go:168-184]().

| Command | Purpose |
| :--- | :--- |
| `gt dolt start` | Manually starts the Dolt SQL server [internal/cmd/dolt.go:56-63]() |
| `gt dolt status` | Checks server connectivity and database list [internal/cmd/dolt.go:109-114]() |
| `gt dolt migrate` | Moves local `.beads/dolt` data to centralized storage [internal/cmd/dolt.go:168-184]() |
| `gt dolt sql` | Opens an interactive SQL shell to the active backend [internal/cmd/dolt.go:135-143]() |
| `gt dolt init-rig` | Initializes a new rig database in the data directory [internal/cmd/dolt.go:145-159]() |

Sources: [internal/cmd/dolt.go:1-200](), [internal/doctor/migration_check.go:1-131](), [internal/daemon/dolt.go:1-160](), [docs/design/dolt-storage.md:58-70]()

---

# Page: Dolt Server: Lifecycle and Health Management

# Dolt Server: Lifecycle and Health Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/beads/config_yaml.go](internal/beads/config_yaml.go)
- [internal/beads/config_yaml_test.go](internal/beads/config_yaml_test.go)
- [internal/cmd/dolt.go](internal/cmd/dolt.go)
- [internal/cmd/install_test.go](internal/cmd/install_test.go)
- [internal/daemon/dolt.go](internal/daemon/dolt.go)
- [internal/daemon/dolt_backoff_test.go](internal/daemon/dolt_backoff_test.go)
- [internal/doctor/migration_check.go](internal/doctor/migration_check.go)
- [internal/doctor/migration_check_test.go](internal/doctor/migration_check_test.go)
- [internal/doctor/rig_config_sync_check.go](internal/doctor/rig_config_sync_check.go)
- [internal/doctor/rig_config_sync_check_test.go](internal/doctor/rig_config_sync_check_test.go)
- [internal/doctor/town_beads_config_check.go](internal/doctor/town_beads_config_check.go)
- [internal/doctor/town_beads_config_check_test.go](internal/doctor/town_beads_config_check_test.go)
- [internal/doltserver/doltserver.go](internal/doltserver/doltserver.go)
- [internal/doltserver/doltserver_test.go](internal/doltserver/doltserver_test.go)

</details>



Gas Town utilizes [Dolt](https://github.com/dolthub/dolt) as its primary SQL database backend, providing Git-like versioning for all beads and agent metadata [internal/doltserver/doltserver.go:1-5](). To support concurrent access from multiple agents (Mayor, Deacon, Witness, Refinery, and Polecats), Gas Town operates a centralized Dolt SQL server per town, typically listening on port **3307** [internal/doltserver/doltserver.go:7-9]().

## DoltServerManager

The `DoltServerManager` is the core component responsible for the lifecycle of the Dolt SQL server process [internal/daemon/dolt.go:113-116](). It is managed by the Gas Town `daemon` and ensures the server remains operational through automated health checks and restart logic [internal/daemon/dolt.go:113-130]().

### Lifecycle States and Configuration
The manager uses a `DoltServerConfig` struct to define operational parameters, including port, host, data directory, and log file paths [internal/daemon/dolt.go:29-80](). By default, the server uses:
*   **Port**: 3307 (to avoid conflicts with standard MySQL on 3306) [internal/doltserver/doltserver.go:140]().
*   **User**: `root` (default Dolt user, no password for local access) [internal/doltserver/doltserver.go:141]().
*   **Data Directory**: `.dolt-data/` (contains all rig databases) [internal/doltserver/doltserver.go:9]().
*   **Wait Timeout**: 30 seconds (aggressive reclamation of idle sessions to prevent connection cap exhaustion) [internal/doltserver/doltserver.go:166-167]().

### Diagram: Dolt Server Lifecycle Management
The following diagram illustrates the interaction between the `DoltServerManager` and the underlying `dolt` process.

```mermaid
graph TD
    subgraph "Code Entity Space: internal/daemon"
        DSM["DoltServerManager struct"]
        CHK["checkHealthLocked()"]
        RST["restartServerLocked()"]
        ADV["advanceBackoff()"]
    end

    subgraph "Process Space"
        DP["dolt sql-server process"]
        PID["dolt.pid file"]
    end

    DSM -->|Periodically calls| CHK
    CHK -->|Probes| DP
    CHK -->|If Down| RST
    RST -->|Increments Delay| ADV
    RST -->|Executes| DP
    DP -->|Writes| PID
```
**Sources:** [internal/daemon/dolt.go:113-160](), [internal/daemon/dolt.go:196-200]()

## Server Mode vs. Embedded Mode

Gas Town strictly enforces **Server Mode** for all production operations to avoid the single-writer limitation of embedded mode [internal/doltserver/doltserver.go:3-5]().
*   **Server Mode**: A single `dolt sql-server` process manages all databases under `.dolt-data/`. Agents connect via MySQL protocol [internal/doltserver/doltserver.go:3-9]().
*   **Embedded Mode**: Direct filesystem access by a single process. This is only used by certain CLI tools (like `bd`) when the server is intentionally stopped, but it prevents multi-agent concurrency [internal/doltserver/doltserver.go:3-4]().

## Health Probes and Recovery

The daemon runs a dedicated Dolt health check every **30 seconds** [internal/daemon/dolt.go:26](). This check performs several layers of verification:

### 1. Imposter Detection
An "imposter" is a Dolt server process that has hijacked the configured port but is serving from the wrong data directory [internal/cmd/dolt.go:75-82](). The `DoltServerManager` verifies the process's working directory and arguments against the expected `DataDir` [internal/doltserver/doltserver_test.go:176-244](). The `gt dolt kill-imposters` command can be used to manually purge these processes [internal/cmd/dolt.go:90-104]().

### 2. Read-Only Recovery
Dolt servers can enter a read-only state due to storage manifest contention [internal/cmd/dolt.go:203-206](). The `DoltServerManager` performs a **Write Health Probe** by attempting a small write to a tracking table [internal/daemon/dolt.go:146](). If the probe fails with a read-only error, the manager:
1.  Stops the server [internal/cmd/dolt.go:209]().
2.  Restarts the server process [internal/cmd/dolt.go:210]().
3.  Verifies recovery with a follow-up write [internal/cmd/dolt.go:211]().

### 3. Exponential Backoff
To prevent "crash-looping" from consuming system resources, the manager implements an exponential backoff [internal/daemon/dolt_backoff_test.go:25-75]().
*   **Initial Delay**: 5 seconds [internal/daemon/dolt.go:92]().
*   **Maximum Delay**: 5 minutes [internal/daemon/dolt.go:93]().
*   **Reset Interval**: If the server stays healthy for 5 minutes, the backoff counter resets [internal/daemon/dolt.go:96]().

**Sources:** [internal/daemon/dolt.go:82-99](), [internal/daemon/dolt_backoff_test.go:25-75](), [internal/cmd/dolt.go:200-213]()

## Storage Migration and Metadata

Gas Town provides a migration path for transitioning from legacy local `.beads/dolt` storage to the centralized `.dolt-data/` structure [internal/cmd/dolt.go:167-183]().

### Migration Flow
1.  **Detect**: `gt dolt migrate` scans for legacy databases in `.beads/dolt/` [internal/cmd/dolt.go:167-175]().
2.  **Move**: Data is moved to `.dolt-data/<rigname>/` [internal/cmd/dolt.go:171]().
3.  **Update Metadata**: `gt dolt fix-metadata` updates the `metadata.json` in rig directories to point to the server [internal/cmd/dolt.go:185-198]().

### Metadata Requirements
For an agent to correctly connect to the server, its `.beads/metadata.json` must specify [internal/doctor/migration_check.go:156-168]():
*   `backend`: "dolt"
*   `dolt_mode`: "server"
*   `dolt_database`: "<rigname>" (or the rig's prefix) [internal/doctor/migration_check.go:190-203]().

**Sources:** [internal/doctor/migration_check.go:148-168](), [internal/cmd/dolt.go:185-198]()

## CLI Commands (`gt dolt`)

The `gt dolt` command suite provides manual control over the server and database management.

| Command | Description |
| :--- | :--- |
| `gt dolt start` | Starts the Dolt SQL server in the background [internal/cmd/dolt.go:57-64](). |
| `gt dolt stop` | Stops the running Dolt SQL server via PID file [internal/cmd/dolt.go:66-71](). |
| `gt dolt status` | Displays server PID, port, and connected databases [internal/cmd/dolt.go:110-115](). |
| `gt dolt sql` | Opens an interactive SQL shell to the running server [internal/cmd/dolt.go:134-142](). |
| `gt dolt init-rig` | Initializes a new database subdirectory for a rig [internal/cmd/dolt.go:144-158](). |
| `gt dolt restart` | Nuclear option: stops server, kills imposters, and starts fresh [internal/cmd/dolt.go:73-88](). |
| `gt dolt recover` | Manually triggers the read-only detection and recovery flow [internal/cmd/dolt.go:200-215](). |
| `gt dolt dump` | Collects non-fatal diagnostics and process metadata [internal/cmd/dolt.go:124-132](). |

### Diagram: CLI to Code Mapping
This diagram bridges the CLI surface to the internal function implementations.

```mermaid
graph LR
    subgraph "Natural Language (CLI)"
        C_START["gt dolt start"]
        C_INIT["gt dolt init-rig"]
        C_ID["gt dolt (automatic)"]
    end

    subgraph "Code Entity Space: internal/doltserver"
        F_START["StartServer()"]
        F_INIT["InitRig()"]
        F_ID["EnsureDoltIdentity()"]
    end

    subgraph "Code Entity Space: internal/cmd"
        R_START["runDoltStart()"]
        R_INIT["runDoltInitRig()"]
    end

    C_START --> R_START
    R_START --> F_START
    C_INIT --> R_INIT
    R_INIT --> F_INIT
    C_ID --> F_ID
```
**Sources:** [internal/cmd/dolt.go:57-158](), [internal/doltserver/doltserver.go:61-64]()

## Identity and Configuration Generation

### Dolt Identity
Dolt requires a global `user.name` and `user.email` to perform commits. `EnsureDoltIdentity()` automatically clones these values from the user's global `git config` if they are not already set in Dolt [internal/doltserver/doltserver.go:58-104]().

### config.yaml Generation
The server configuration is stored in `.dolt-data/config.yaml`. The system ensures `config.yaml` has the correct `prefix` and `issue-prefix` for the beads namespace [internal/beads/config_yaml.go:102-117](). It also configures `DefaultReadTimeoutMs` and `DefaultWriteTimeoutMs` (5 minutes) to prevent `CLOSE_WAIT` accumulation from abandoned agent connections [internal/doltserver/doltserver.go:144-156](). To ensure the centralized server is used, `dolt.idle-timeout` is set to "0" and `export.auto` is disabled [internal/beads/config_yaml.go:107-110]().

**Sources:** [internal/doltserver/doltserver.go:58-104](), [internal/beads/config_yaml.go:102-178]()

---

# Page: Backup, Compaction, and Dolt Plugins

# Backup, Compaction, and Dolt Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.beads/backup/backup_state.json](.beads/backup/backup_state.json)
- [.beads/backup/comments.jsonl](.beads/backup/comments.jsonl)
- [.beads/backup/config.jsonl](.beads/backup/config.jsonl)
- [.beads/backup/dependencies.jsonl](.beads/backup/dependencies.jsonl)
- [.beads/backup/events.jsonl](.beads/backup/events.jsonl)
- [.beads/backup/issues.jsonl](.beads/backup/issues.jsonl)
- [.beads/backup/labels.jsonl](.beads/backup/labels.jsonl)
- [internal/cmd/compact.go](internal/cmd/compact.go)
- [internal/cmd/compact_report.go](internal/cmd/compact_report.go)
- [internal/cmd/compact_report_test.go](internal/cmd/compact_report_test.go)
- [internal/cmd/compact_test.go](internal/cmd/compact_test.go)
- [internal/cmd/reaper.go](internal/cmd/reaper.go)
- [internal/cmd/reaper_test.go](internal/cmd/reaper_test.go)
- [internal/daemon/handler.go](internal/daemon/handler.go)
- [internal/daemon/handler_test.go](internal/daemon/handler_test.go)
- [internal/daemon/jsonl_git_backup.go](internal/daemon/jsonl_git_backup.go)
- [internal/daemon/jsonl_git_backup_test.go](internal/daemon/jsonl_git_backup_test.go)
- [internal/daemon/lifecycle_defaults.go](internal/daemon/lifecycle_defaults.go)
- [internal/daemon/lifecycle_defaults_test.go](internal/daemon/lifecycle_defaults_test.go)
- [internal/daemon/lifecycle_test.go](internal/daemon/lifecycle_test.go)
- [internal/daemon/main_branch_test_runner_test.go](internal/daemon/main_branch_test_runner_test.go)
- [internal/daemon/wisp_reaper.go](internal/daemon/wisp_reaper.go)
- [internal/daemon/wisp_reaper_test.go](internal/daemon/wisp_reaper_test.go)
- [internal/doctor/foreign_remote_check.go](internal/doctor/foreign_remote_check.go)
- [internal/doctor/foreign_remote_check_test.go](internal/doctor/foreign_remote_check_test.go)
- [internal/formula/formulas/mol-dog-reaper.formula.toml](internal/formula/formulas/mol-dog-reaper.formula.toml)
- [internal/reaper/reaper.go](internal/reaper/reaper.go)
- [internal/reaper/reaper_test.go](internal/reaper/reaper_test.go)
- [internal/telemetry/recorder.go](internal/telemetry/recorder.go)
- [plugins/compactor-dog/run.sh](plugins/compactor-dog/run.sh)
- [plugins/compactor-dog/run_test.sh](plugins/compactor-dog/run_test.sh)
- [plugins/dolt-archive/plugin.md](plugins/dolt-archive/plugin.md)
- [plugins/dolt-archive/run.sh](plugins/dolt-archive/run.sh)
- [plugins/dolt-backup/plugin.md](plugins/dolt-backup/plugin.md)
- [plugins/dolt-backup/run.sh](plugins/dolt-backup/run.sh)
- [plugins/dolt-snapshots/.gitignore](plugins/dolt-snapshots/.gitignore)
- [plugins/dolt-snapshots/go.mod](plugins/dolt-snapshots/go.mod)
- [plugins/dolt-snapshots/go.sum](plugins/dolt-snapshots/go.sum)
- [plugins/dolt-snapshots/main.go](plugins/dolt-snapshots/main.go)
- [plugins/dolt-snapshots/main_test.go](plugins/dolt-snapshots/main_test.go)

</details>



This page details the multi-layered backup strategy, automated database maintenance routines, and specialized Dolt plugins used by Gas Town to ensure data durability, performance, and versioned state management.

## JSONL Git Backup System

Gas Town implements a "last-resort" recovery layer by exporting durable work products from Dolt databases into deterministic JSONL files, which are then committed to a standard Git repository. This protects against Dolt-specific corruption or server loss.

### Implementation and Scrubbing
The `syncJsonlGitBackup` patrol runs periodically (default 15 minutes) [internal/daemon/jsonl_git_backup.go:24-25, 82-82](). It performs the following steps:
1.  **Scrubbing**: Filters out ephemeral data (wisps, events, messages) using a complex `WHERE` clause (`scrubWhereClause`) to ensure only durable beads (bugs, features, tasks) are backed up [internal/daemon/jsonl_git_backup.go:53-65]().
2.  **Pollution Firewall**: Applies a `testPollutionPatterns` regex filter in `applyPollutionFilter` to remove any test data (e.g., `testdb_`, `beads_t`) that may have leaked into production tables [internal/daemon/jsonl_git_backup.go:35-45, 159-165]().
3.  **Spike Detection**: Compares current record counts against the previous backup in `verifyExportCounts`. If a delta exceeds the `spikeThreshold` (default 50%), the backup is halted and an escalation is triggered via `d.escalate` to prevent backing up mass-deletion events [internal/daemon/jsonl_git_backup.go:30-30, 175-184]().

### Data Flow: JSONL Backup
The diagram below shows the flow from the Dolt Server to the Git Backup repository.

**Diagram: JSONL Backup Pipeline**
```mermaid
graph TD
    subgraph "DoltServer"
        ["DB_HQ"]
        ["DB_RIG"]
    end

    subgraph "DaemonPatrol_jsonl_git_backup"
        ["exportDatabaseToJsonl"]
        ["scrubWhereClause"]
        ["applyPollutionFilter"]
        ["verifyExportCounts"]
    end

    subgraph "GitBackupRepo"
        ["JSONL_FILES"]
        ["git_push_origin_main"]
    end

    ["DB_HQ"] --> ["exportDatabaseToJsonl"]
    ["DB_RIG"] --> ["exportDatabaseToJsonl"]
    ["exportDatabaseToJsonl"] --> ["scrubWhereClause"]
    ["scrubWhereClause"] --> ["applyPollutionFilter"]
    ["applyPollutionFilter"] --> ["verifyExportCounts"]
    ["verifyExportCounts"] -- "If_delta_<_threshold" --> ["JSONL_FILES"]
    ["JSONL_FILES"] --> ["git_push_origin_main"]
```
Sources: [internal/daemon/jsonl_git_backup.go:81-196](), [internal/daemon/jsonl_git_backup.go:53-65]()

---

## Compactor Dog and Database Maintenance

The `compactor-dog` is a specialized plugin and patrol responsible for managing Dolt's commit graph and disk usage. While the Go daemon handles orchestration, a shell-based plugin is available for agent execution.

### Compaction Operations
The compactor triggers when a database exceeds a commit threshold (default 2000) [plugins/compactor-dog/run.sh:25-25]().
*   **Flatten Mode**: The primary mechanism to reduce history. It discovers production databases using `SHOW DATABASES` [plugins/compactor-dog/run.sh:138-138](), counts commits via `dolt_log` [plugins/compactor-dog/run.sh:180-180](), and rewrites the branch history.
*   **Garbage Collection**: After compaction, it executes `CALL dolt_gc()` to reclaim physical disk space from unreferenced chunks [plugins/compactor-dog/run.sh:6-6]().
*   **Safety Guards**: Includes a lockfile mechanism (`/tmp/compactor-dog.lock`) to prevent concurrent maintenance runs [plugins/compactor-dog/run.sh:32-32, 57-62]().

### Command Line Utility
The `gt compact` command provides manual access to these maintenance routines, allowing users to trigger flattening and GC on specific databases.

Sources: [plugins/compactor-dog/run.sh:1-210](), [internal/cmd/compact.go:1-50]()

---

## Wisp Reaper

The `wisp_reaper` manages the lifecycle of ephemeral agent state (Wisps). It is a "Dog-driven" patrol, meaning the Daemon pours a molecule (`mol-dog-reaper`) and dispatches a Dog agent to execute the cleanup via `gt sling` [internal/daemon/wisp_reaper.go:76-121, 124-137]().

### Reaper Operations
The reaper performs three primary cleanup tasks:
*   **Reap**: Closes wisps older than `max_age` (default 24h) if their parent molecule is also closed or missing [internal/daemon/wisp_reaper.go:19-19, 158-187]().
*   **Purge**: Permanently deletes closed wisps and mail older than `purge_age` (default 7 days) [internal/daemon/wisp_reaper.go:21-25]().
*   **Auto-Close**: Closes stale issues that have seen no activity for 7 days (default `stale_issue_age`) [internal/daemon/wisp_reaper.go:27-27]().

### SQL Implementation
The `reaper` package uses a high-performance `LEFT JOIN` strategy in `parentExcludeJoin` to identify orphan wisps (wisps whose parent molecule is closed or missing) without the O(n*m) cost of correlated subqueries [internal/reaper/reaper.go:184-197]().

Sources: [internal/daemon/wisp_reaper.go:1-121](), [internal/reaper/reaper.go:1-170](), [internal/cmd/reaper.go:27-43]()

---

## Dolt Plugins

Gas Town utilizes several plugins to extend Dolt's capabilities for backup and versioning.

### dolt-snapshots
This plugin provides immutable versioning for **Convoys**. When a convoy is launched, `dolt-snapshots` captures the state, allowing for reproducible execution and audit trails.
Sources: [plugins/dolt-snapshots/main.go:1-50]()

### dolt-archive
A shell-based plugin (`plugins/dolt-archive/run.sh`) that provides an alternative JSONL export and remote push mechanism. 
*   **Discovery**: Auto-discovers production databases, filtering out system schemas like `information_schema` and `mysql` [plugins/dolt-archive/run.sh:68-76]().
*   **Export**: Exports the `issues` table to JSONL using `dolt_query_json` [plugins/dolt-archive/run.sh:105-115]().
*   **Retention**: Prunes old exports, keeping the last 24 snapshots per database [plugins/dolt-archive/run.sh:119-125]().
*   **Git Integration**: Copies exported JSONL files to a backup repository and performs a `git push` [plugins/dolt-archive/run.sh:133-169]().

### dolt-backup
A patrol-integrated plugin that synchronizes Dolt databases to local filesystem backups using Dolt's native `remote` and `sync` capabilities. It is configured via the `DoltBackupConfig` in `daemon.json`.
Sources: [plugins/dolt-backup/run.sh:1-50](), [plugins/dolt-backup/plugin.md:1-20]()

---

## Code Entity Mapping

The following diagram maps high-level backup and maintenance concepts to their specific implementation structures in the Go codebase.

**Diagram: Maintenance Entity Mapping**
```mermaid
classDiagram
    class Daemon {
        +syncJsonlGitBackup()
        +reapWisps()
        +dispatchReaperDog()
    }

    class WispReaperConfig {
        +Enabled
        +MaxAgeStr
        +DeleteAgeStr
    }

    class JsonlGitBackupConfig {
        +Enabled
        +GitRepo
        +Scrub
        +SpikeThreshold
    }

    class ReaperPackage {
        +DiscoverDatabases()
        +Reap()
        +Purge()
        +parentExcludeJoin()
    }

    class DoltArchivePlugin {
        +run.sh
        +dolt_query_json()
    }

    Daemon --> WispReaperConfig : uses
    Daemon --> JsonlGitBackupConfig : uses
    Daemon --> ReaperPackage : calls_via_reapWispsInline
    DoltArchivePlugin ..> ReaperPackage : logic_overlap
```
Sources: [internal/daemon/wisp_reaper.go:32-39](), [internal/daemon/jsonl_git_backup.go:82-91](), [internal/reaper/reaper.go:101-135](), [plugins/dolt-archive/run.sh:1-60]()

### Summary of Configuration Thresholds

| Feature | Default Interval | Trigger/Threshold | Source |
| :--- | :--- | :--- | :--- |
| **JSONL Backup** | 15 minutes | Always | [internal/daemon/jsonl_git_backup.go:25]() |
| **Wisp Reap** | 1 hour | Age > 24h | [internal/daemon/wisp_reaper.go:17-19]() |
| **Wisp Purge** | 1 hour | Age > 7 days | [internal/daemon/wisp_reaper.go:21-26]() |
| **Compaction** | 24 hours | > 2000 commits | [plugins/compactor-dog/run.sh:25]() |
| **Auto-Close** | 1 hour | Stale > 7 days | [internal/daemon/wisp_reaper.go:28-28]() |

Sources: [internal/daemon/wisp_reaper.go:14-28](), [plugins/compactor-dog/run.sh:22-30](), [internal/daemon/jsonl_git_backup.go:24-31]()

---

# Page: Diagnostics, Health, and Doctor System

# Diagnostics, Health, and Doctor System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/beads/beads_redirect.go](internal/beads/beads_redirect.go)
- [internal/cmd/doctor.go](internal/cmd/doctor.go)
- [internal/doctor/beads_check.go](internal/doctor/beads_check.go)
- [internal/doctor/beads_check_test.go](internal/doctor/beads_check_test.go)
- [internal/doctor/beads_redirect_target_check.go](internal/doctor/beads_redirect_target_check.go)
- [internal/doctor/beads_redirect_target_check_test.go](internal/doctor/beads_redirect_target_check_test.go)
- [internal/doctor/daemon_check.go](internal/doctor/daemon_check.go)
- [internal/doctor/doctor.go](internal/doctor/doctor.go)
- [internal/doctor/doctor_test.go](internal/doctor/doctor_test.go)
- [internal/doctor/errors.go](internal/doctor/errors.go)
- [internal/doctor/rig_routes_jsonl_check.go](internal/doctor/rig_routes_jsonl_check.go)
- [internal/doctor/rig_routes_jsonl_check_test.go](internal/doctor/rig_routes_jsonl_check_test.go)
- [internal/doctor/routes_check.go](internal/doctor/routes_check.go)
- [internal/doctor/routes_check_test.go](internal/doctor/routes_check_test.go)
- [internal/doctor/stale_beads_redirect_check.go](internal/doctor/stale_beads_redirect_check.go)
- [internal/doctor/stale_beads_redirect_check_test.go](internal/doctor/stale_beads_redirect_check_test.go)
- [internal/doctor/stale_runtime_files_check.go](internal/doctor/stale_runtime_files_check.go)
- [internal/doctor/types.go](internal/doctor/types.go)
- [internal/style/table.go](internal/style/table.go)
- [internal/suggest/suggest.go](internal/suggest/suggest.go)
- [internal/suggest/suggest_test.go](internal/suggest/suggest_test.go)
- [internal/ui/styles.go](internal/ui/styles.go)
- [internal/ui/terminal.go](internal/ui/terminal.go)
- [internal/ui/terminal_test.go](internal/ui/terminal_test.go)

</details>



Gas Town provides a comprehensive suite of diagnostic tools and health monitoring systems designed to ensure the integrity of distributed agent workspaces. The system is centered around the `gt doctor` framework for automated repair, the `gt status` command for real-time visibility, and integrated observability via OpenTelemetry.

## gt doctor: The Health Framework

The `gt doctor` command is the primary tool for validating the state of a Gas Town workspace. It executes a series of modular checks across several categories, ranging from basic filesystem structure to complex data integrity in the Dolt database [internal/cmd/doctor.go:22-118]().

The `Doctor` struct manages a registry of `Check` implementations [internal/doctor/doctor.go:13-22](). Each check implements the `Check` interface, which defines methods for `Run` (diagnostic) and `Fix` (remediation) [internal/doctor/types.go:94-110](). Many checks are "fixable," meaning they can automatically resolve detected issues when invoked with the `--fix` flag [internal/cmd/doctor.go:123-123]().

### Check Categories and Examples

| Category | Purpose | Example Checks |
| :--- | :--- | :--- |
| **Core/Workspace** | Fundamental directory and config integrity | `town-config-exists`, `rigs-registry-valid` [internal/cmd/doctor.go:32-36]() |
| **Infrastructure** | Binary versions and service availability | `stale-binary`, `daemon`, `dolt-server-reachable` [internal/cmd/doctor.go:45-48]() |
| **Configuration** | Beads prefix and path consistency | `routes-config`, `prefix-mismatch`, `database-prefix` [internal/cmd/doctor.go:84-86]() |
| **Cleanup** | Resource hygiene and data migration | `orphan-sessions`, `wisp-gc`, `misclassified-wisps` [internal/cmd/doctor.go:52-56]() |
| **Git/Branch** | Topology and version control safety | `town-git`, `persistent-role-branches`, `clone-divergence` [internal/cmd/doctor.go:39-42]() |

For a detailed breakdown of all checks and the auto-fix logic, see **[gt doctor: Health Checks and Auto-Fix](#8.1)**.

### Routing and Prefix Integrity
A critical subset of doctor checks ensures that the `routes.jsonl` file correctly maps bead prefixes to their respective rig directories [internal/doctor/routes_check.go:40-55](). The `PrefixMismatchCheck` detects discrepancies between the prefix defined in `rigs.json` and the one actually used in the routing table [internal/doctor/beads_check.go:83-98](). 

The system also monitors for `RigRoutesJSONLCheck`, which detects problematic rig-level `routes.jsonl` files that interfere with global routing [internal/doctor/rig_routes_jsonl_check.go:22-44](). The `determineRigBeadsPath` utility resolves non-canonical layouts that might use `.beads/redirect` files to ensure consistent pathing across the town [internal/doctor/routes_check.go:16-35]().

Sources: [internal/cmd/doctor.go:22-118](), [internal/doctor/doctor.go:13-112](), [internal/doctor/types.go:12-44](), [internal/doctor/beads_check.go:16-30](), [internal/doctor/routes_check.go:16-55](), [internal/doctor/rig_routes_jsonl_check.go:22-44]().

## Status and Observability

Gas Town provides multiple layers of visibility into the "Town" state, from high-level CLI summaries to detailed web-based dashboards.

### Command Line Status
The `gt status` command aggregates data from the Daemon, Dolt server, and active tmux sessions to provide a snapshot of the entire workspace. It tracks:
* **Services**: Status of the `daemon` [internal/doctor/daemon_check.go:12-27](), `dolt`, and `acp` proxy.
* **Agents**: Runtime state of all active roles (Mayor, Deacon, Witness, Refinery, Polecats).
* **Work**: Pinned beads, unread mail, and merge queue depth.

### The Status Line
For developers working inside tmux, `gt statusline` provides a real-time indicator in the tmux status bar. It includes an **E-Stop** indicator that turns red if a global or rig-level emergency stop is active.

### UI and Styling
Diagnostic output is rendered using a consistent Ayu-themed palette via the `internal/ui` package [internal/ui/styles.go:39-60](). This includes semantic icons like `IconPass` (✓), `IconWarn` (⚠), and `IconFail` (✖) to ensure scannability [internal/ui/styles.go:199-206](). The `internal/style` package provides `Table` rendering for structured diagnostic data [internal/style/table.go:29-35]().

For details on the dashboard, TUI feed, and OpenTelemetry integration (VictoriaMetrics/VictoriaLogs), see **[Status, Dashboard, and Observability](#8.2)**.

Sources: [internal/cmd/doctor.go:47-47](), [internal/doctor/daemon_check.go:12-27](), [internal/ui/styles.go:39-206](), [internal/style/table.go:29-35]().

## Diagnostics Architecture

The following diagrams illustrate how diagnostic entities in the code map to the logical system state.

### Code to Entity Mapping: Doctor Framework
This diagram shows how the `Doctor` object orchestrates different `Check` implementations to validate the workspace.

```mermaid
graph TD
    subgraph "internal/doctor (Code Entities)"
        DOC["Doctor (struct)"]
        CC["CheckContext (struct)"]
        BC["Check (interface)"]
        FC["FixableCheck (struct)"]
        BSC["BaseCheck (struct)"]
    end

    subgraph "Concrete Check Implementations"
        PM["PrefixMismatchCheck"]
        RC["RoutesCheck"]
        SR["StaleBeadsRedirectCheck"]
        RT["RigRoutesJSONLCheck"]
    end

    DOC -->|"Registers"| BC
    FC --|> BSC
    BSC ..|> BC
    
    PM --|> FC
    RC --|> FC
    SR --|> FC
    RT --|> FC

    DOC -->|"Run(CheckContext)"| BC
    BC -->|"Uses"| CC
    CC -->|"References"| TR["TownRoot (Path)"]
```
Sources: [internal/doctor/doctor.go:13-27](), [internal/doctor/types.go:61-110](), [internal/doctor/beads_check.go:83-98](), [internal/doctor/routes_check.go:40-55](), [internal/doctor/stale_beads_redirect_check.go:26-52](), [internal/doctor/rig_routes_jsonl_check.go:34-44]().

### Code to Entity Mapping: Redirect and Routing Validation
This diagram shows how Gas Town validates the relationship between worktree redirects and the central beads routing table.

```mermaid
graph LR
    subgraph "Validation Logic (internal/doctor)"
        RC["RoutesCheck.Run()"]
        PM["PrefixMismatchCheck.Run()"]
        SBRC["StaleBeadsRedirectCheck.Run()"]
        BRTC["BeadsRedirectTargetCheck.Run()"]
    end

    subgraph "Filesystem Entities"
        RJ["mayor/rigs.json"]
        RL["routes.jsonl"]
        RE[".beads/redirect"]
        DB["Dolt Database (*.db)"]
    end

    RC -->|"Validates"| RL
    PM -->|"Syncs"| RJ
    PM -->|"with"| RL
    SBRC -->|"Detects Stale"| DB
    SBRC -->|"Next to"| RE
    BRTC -->|"Verifies Target of"| RE
```
Sources: [internal/doctor/routes_check.go:16-35](), [internal/doctor/beads_check.go:101-140](), [internal/doctor/stale_beads_redirect_check.go:78-151](), [internal/doctor/beads_redirect_target_check.go:45-158]().

## Related Pages
* [gt doctor: Health Checks and Auto-Fix](#8.1)
* [Status, Dashboard, and Observability](#8.2)
* [Infrastructure Agents: Mayor, Deacon, and Daemon](#3.1)
* [Mail System: Inter-Agent Messaging](#6.1)

---

# Page: gt doctor: Health Checks and Auto-Fix

# gt doctor: Health Checks and Auto-Fix

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/beads/agent_ids.go](internal/beads/agent_ids.go)
- [internal/beads/agent_ids_test.go](internal/beads/agent_ids_test.go)
- [internal/beads/beads_redirect.go](internal/beads/beads_redirect.go)
- [internal/cmd/crew_add.go](internal/cmd/crew_add.go)
- [internal/cmd/doctor.go](internal/cmd/doctor.go)
- [internal/cmd/hooks.go](internal/cmd/hooks.go)
- [internal/cmd/hooks_install.go](internal/cmd/hooks_install.go)
- [internal/cmd/hooks_test.go](internal/cmd/hooks_test.go)
- [internal/cmd/polecat_dotdir_test.go](internal/cmd/polecat_dotdir_test.go)
- [internal/cmd/ready.go](internal/cmd/ready.go)
- [internal/cmd/ready_test.go](internal/cmd/ready_test.go)
- [internal/doctor/agent_beads_check.go](internal/doctor/agent_beads_check.go)
- [internal/doctor/agent_beads_check_test.go](internal/doctor/agent_beads_check_test.go)
- [internal/doctor/beads_check.go](internal/doctor/beads_check.go)
- [internal/doctor/beads_check_test.go](internal/doctor/beads_check_test.go)
- [internal/doctor/beads_redirect_target_check.go](internal/doctor/beads_redirect_target_check.go)
- [internal/doctor/beads_redirect_target_check_test.go](internal/doctor/beads_redirect_target_check_test.go)
- [internal/doctor/claude_settings_check.go](internal/doctor/claude_settings_check.go)
- [internal/doctor/claude_settings_check_test.go](internal/doctor/claude_settings_check_test.go)
- [internal/doctor/integration_test.go](internal/doctor/integration_test.go)
- [internal/doctor/jsonl_bloat_check.go](internal/doctor/jsonl_bloat_check.go)
- [internal/doctor/misclassified_wisp_check.go](internal/doctor/misclassified_wisp_check.go)
- [internal/doctor/misclassified_wisp_check_test.go](internal/doctor/misclassified_wisp_check_test.go)
- [internal/doctor/priming_check.go](internal/doctor/priming_check.go)
- [internal/doctor/priming_check_test.go](internal/doctor/priming_check_test.go)
- [internal/doctor/rig_routes_jsonl_check.go](internal/doctor/rig_routes_jsonl_check.go)
- [internal/doctor/rig_routes_jsonl_check_test.go](internal/doctor/rig_routes_jsonl_check_test.go)
- [internal/doctor/routes_check.go](internal/doctor/routes_check.go)
- [internal/doctor/routes_check_test.go](internal/doctor/routes_check_test.go)
- [internal/doctor/sparse_checkout_check.go](internal/doctor/sparse_checkout_check.go)
- [internal/doctor/sparse_checkout_check_test.go](internal/doctor/sparse_checkout_check_test.go)
- [internal/doctor/stale_agent_beads_check.go](internal/doctor/stale_agent_beads_check.go)
- [internal/doctor/stale_agent_beads_check_test.go](internal/doctor/stale_agent_beads_check_test.go)
- [internal/doctor/stale_beads_redirect_check.go](internal/doctor/stale_beads_redirect_check.go)
- [internal/doctor/stale_beads_redirect_check_test.go](internal/doctor/stale_beads_redirect_check_test.go)
- [internal/doctor/stale_runtime_files_check.go](internal/doctor/stale_runtime_files_check.go)
- [internal/doctor/tmux_socket_check.go](internal/doctor/tmux_socket_check.go)
- [internal/doctor/tmux_socket_check_test.go](internal/doctor/tmux_socket_check_test.go)
- [internal/tmux/cross_socket_test.go](internal/tmux/cross_socket_test.go)

</details>



The `gt doctor` framework is the primary diagnostic and self-healing system for Gas Town workspaces. It provides a suite of automated health checks that detect configuration drift, structural corruption, and runtime anomalies across the Town and its Rigs.

### Purpose and Scope
The doctor system is designed to maintain workspace integrity by:
1.  **Validating Infrastructure**: Ensuring required binaries (`gt`, `bd`, `dolt`) are present and functional [internal/cmd/doctor.go:44-48]().
2.  **Verifying Topology**: Checking that the directory structure (Mayor, Rigs, Polecats, Crew) matches the registered configuration [internal/cmd/doctor.go:31-36]().
3.  **Repairing State**: Providing a `--fix` flow to automatically resolve common issues like stale locks, missing redirects, and branch mismatches [internal/cmd/doctor.go:115-118]().
4.  **Ensuring Security**: Verifying git hooks and branch protections are active to prevent accidental "human" contamination of agent worktrees [internal/cmd/doctor.go:38-42]().

---

## Architecture and Execution Flow

The doctor system is built around a `Doctor` registry that manages `BaseCheck` and `FixableCheck` implementations.

### Data Flow: Check Execution
When `gt doctor` is executed, it initializes a `CheckContext` containing the `TownRoot` and operational flags [internal/cmd/doctor.go:144-150](). The `Doctor` then iterates through registered checks, executing their `Run()` methods to produce a `CheckResult`.

**Check Context and Registry Flow**
```mermaid
graph TD
    subgraph "CLI Layer"
        CMD["internal/cmd/doctor.go:runDoctor"]
    end

    subgraph "Core Framework"
        DR["internal/doctor/doctor.go:Doctor"]
        CTX["internal/doctor/doctor.go:CheckContext"]
        RES["internal/doctor/doctor.go:CheckResult"]
    end

    subgraph "Check Implementations"
        WC["WorkspaceChecks"]
        RC["RigChecks"]
        BC["BeadsChecks"]
        PC["PatrolChecks"]
    end

    CMD -->|Initialize| CTX
    CMD -->|Register| DR
    DR -->|Execute Run| WC
    DR -->|Execute Run| RC
    DR -->|Execute Run| BC
    DR -->|Execute Run| PC
    WC & RC & BC & PC -->|Return| RES
    RES -->|Output to| STDOUT["Console Output"]
```
Sources: [internal/cmd/doctor.go:136-164](), [internal/doctor/doctor.go:1-50]()

---

## Check Categories

Checks are categorized to allow for targeted diagnostics and prioritized reporting [internal/cmd/doctor.go:31-116]().

| Category | Description | Key Checks |
| :--- | :--- | :--- |
| **Workspace** | Fundamental structure of the Town. | `town-config-exists`, `mayor-exists` |
| **Config** | JSON/TOML configuration validity. | `claude-settings`, `prefix-mismatch`, `routes-config` |
| **Cleanup** | Removal of stale runtime artifacts. | `orphan-sessions`, `wisp-gc`, `misclassified-wisps` |
| **Infrastructure**| External dependencies and binaries. | `gt-binary`, `beads-binary`, `dolt-server-reachable` |
| **Patrol** | Automation loop health. | `patrol-molecules-exist`, `patrol-hooks-wired` |
| **Git** | Repository state and branch safety. | `town-root-branch`, `persistent-role-branches` |

### Fixable vs. Informational
- **Informational**: Detects issues requiring human intervention (e.g., `stale-binary` which requires a manual `git pull && make install`).
- **Fixable**: Implements the `Fix(ctx *CheckContext) error` method to resolve the issue automatically (e.g., `prefix-mismatch` updating `rigs.json`) [internal/doctor/beads_check.go:193-242]().

---

## Key Health Check Implementations

### 1. Claude Settings and Hooks (`claude-settings`)
This check verifies that `settings.json` files for agents (Mayor, Deacon, Witness, etc.) contain the required lifecycle hooks, such as `gt prime --hook` for session initialization and `gt costs record` for telemetry [internal/doctor/claude_settings_check.go:29-34](). It detects stale settings in wrong locations (like the town root) that might pollute child workspaces via directory traversal [internal/doctor/claude_settings_check.go:172-187]().

**Code-to-Entity Mapping: Settings Validation**
```mermaid
graph LR
    subgraph "Code Entity Space"
        CSC["internal/doctor/claude_settings_check.go:ClaudeSettingsCheck"]
        SSI["internal/doctor/claude_settings_check.go:staleSettingsInfo"]
        RT["internal/config/config.go:RigConfig"]
    end

    subgraph "Filesystem Space"
        MA["mayor/.claude/settings.json"]
        WI["witness/.claude/settings.json"]
        PO["polecats/.claude/settings.json"]
    end

    CSC -->|Scans| MA
    CSC -->|Scans| WI
    CSC -->|Scans| PO
    CSC -->|Validates Against| RT
    SSI -->|Stores Metadata| CSC
```
Sources: [internal/doctor/claude_settings_check.go:36-58](), [internal/doctor/claude_settings_check.go:172-187](), [internal/doctor/claude_settings_check.go:61-126]()

### 2. Beads Redirect Topology (`stale-beads-redirect`)
Gas Town uses a redirect mechanism where worktrees (Crew/Polecats) point to a central Beads database [internal/beads/beads_redirect.go:12-21](). This check detects:
- **Circular Redirects**: A `.beads/redirect` file pointing to itself [internal/beads/beads_redirect.go:26-64]().
- **Stale Data**: Actual database files (`*.db`) existing alongside a redirect file, which causes `bd` commands to ignore the redirect [internal/beads/beads_redirect.go:111-131]().
- **Incorrect Targets**: Verifies the redirect target matches the canonical path calculated by `ComputeRedirectTarget` [internal/beads/beads_redirect.go:152-162]().

**Stale File Detection**: The check scans for patterns like `interactions.jsonl`, `daemon.lock`, and `*.db` in directories that contain a `redirect` file [internal/doctor/stale_beads_redirect_check.go:57-74]().

### 3. Agent Beads Existence (`agent-beads-exist`)
Verifies that every configured agent (Mayor, Deacon, Witness, Refinery, Crew, and Polecats) has a corresponding bead in the tracking system [internal/doctor/agent_beads_check.go:22-37](). It ensures these beads have the `gt:agent` label required for discovery by patrols [internal/doctor/agent_beads_check.go:118-129]().

**Code-to-Entity Mapping: Agent Discovery**
```mermaid
graph LR
    subgraph "Code Entity Space"
        ABC["internal/doctor/agent_beads_check.go:AgentBeadsCheck"]
        BD["internal/beads/beads.go:Beads"]
        IDW["internal/beads/agent_ids.go:WitnessBeadIDWithPrefix"]
        IDC["internal/beads/agent_ids.go:CrewBeadIDWithPrefix"]
    end

    subgraph "Workspace Entities"
        CR["Crew Worker"]
        PC["Polecat Agent"]
        MA["Mayor"]
    end

    ABC -->|Queries| BD
    ABC -->|Iterates| CR
    ABC -->|Iterates| PC
    ABC -->|Checks| MA
    BD -->|Constructs ID via| IDW
    BD -->|Constructs ID via| IDC
```
Sources: [internal/doctor/agent_beads_check.go:158-181](), [internal/cmd/crew_add.go:28-41](), [internal/beads/agent_ids.go:44-52]()

### 4. Patrol Molecule Accessibility (`patrol-molecules-exist`)
Ensures that the core patrol formulas (e.g., `mol-witness-patrol`, `mol-refinery-patrol`) are provisioned and accessible in the formula search path [internal/doctor/patrol_check.go:19-25](). The check looks for `.formula.toml` files in `.beads/formulas/` across rig, town, and user home directories [internal/doctor/patrol_check.go:101-115]().

---

## Data Integrity: Misclassified Wisps
The `misclassified-wisps` check detects ephemeral beads that were incorrectly stored in the `issues` table instead of the `wisps` table [internal/doctor/misclassified_wisp_check.go:14-21](). This check follows the Zero Friction Communication (ZFC) principle by only acting on beads where the `ephemeral` flag is explicitly set to `1`, rather than using heuristics [internal/doctor/misclassified_wisp_check.go:49-52]().

**Migration Logic**
1.  **Detection**: Queries the live Dolt DB: `SELECT id, title FROM issues WHERE ephemeral = 1` [internal/doctor/misclassified_wisp_check.go:116-123]().
2.  **Migration**: Performs an `INSERT IGNORE INTO wisps ... SELECT ... FROM issues` [internal/doctor/misclassified_wisp_check.go:216-218]().
3.  **Cleanup**: Deletes the record from the `issues` table and associated auxiliary tables (labels, comments) [internal/doctor/misclassified_wisp_check.go:221-230]().

---

## The `gt doctor --fix` Flow

When the `--fix` flag is provided, the doctor enters a repair sequence [internal/cmd/doctor.go:125-129]().

**Repair Sequence for Rigs**
```mermaid
sequenceDiagram
    participant CLI as gt doctor --fix
    participant DR as Doctor Registry
    participant PM as PrefixMismatchCheck
    participant RC as RigsConfig (rigs.json)

    CLI->>DR: Run()
    DR->>PM: Run(ctx)
    PM-->>DR: StatusWarning (Prefix Mismatch)
    CLI->>DR: Fix()
    DR->>PM: Fix(ctx)
    PM->>RC: LoadRigsConfig()
    PM->>RC: Update Prefix from routes.jsonl
    PM->>RC: SaveRigsConfig()
    RC-->>PM: Success
    PM-->>DR: nil (No Error)
```
Sources: [internal/doctor/beads_check.go:101-189](), [internal/doctor/beads_check.go:193-242]()

### Cleanup and Garbage Collection
The doctor also handles automated cleanup of abandoned resources:
- **Wisp GC**: Detects and purges abandoned wisps older than 1 hour [internal/cmd/doctor.go:57]().
- **Stale Agent Beads**: Detects agent beads for crew or polecats that no longer exist on disk [internal/doctor/stale_agent_beads_check.go:14-25](). This check runs in parallel across rigs to avoid Dolt lock contention [internal/doctor/stale_agent_beads_check.go:87-156]().
- **Orphan Sessions**: Identifies tmux sessions that no longer have associated active rigs or roles [internal/cmd/doctor.go:53]().
- **Orphan Processes**: Detects orphaned Claude processes that are no longer associated with a tmux session [internal/cmd/doctor.go:55]().

Sources: [internal/cmd/doctor.go:1-133](), [internal/doctor/claude_settings_check.go:1-166](), [internal/doctor/agent_beads_check.go:1-211](), [internal/doctor/misclassified_wisp_check.go:1-111](), [internal/beads/beads_redirect.go:1-109](), [internal/doctor/stale_agent_beads_check.go:1-156](), [internal/doctor/stale_beads_redirect_check.go:1-181](), [internal/doctor/beads_check.go:1-190]().

---

# Page: Status, Dashboard, and Observability

# Status, Dashboard, and Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.golangci.yml](.golangci.yml)
- [docs/concepts/integration-branches.md](docs/concepts/integration-branches.md)
- [docs/examples/agent-validation.formula.toml](docs/examples/agent-validation.formula.toml)
- [docs/examples/rig-settings.example.json](docs/examples/rig-settings.example.json)
- [internal/cmd/activity.go](internal/cmd/activity.go)
- [internal/cmd/agents.go](internal/cmd/agents.go)
- [internal/cmd/audit.go](internal/cmd/audit.go)
- [internal/cmd/audit_test.go](internal/cmd/audit_test.go)
- [internal/cmd/callbacks.go](internal/cmd/callbacks.go)
- [internal/cmd/costs.go](internal/cmd/costs.go)
- [internal/cmd/costs_test.go](internal/cmd/costs_test.go)
- [internal/cmd/dashboard.go](internal/cmd/dashboard.go)
- [internal/cmd/feed.go](internal/cmd/feed.go)
- [internal/cmd/hash_display.go](internal/cmd/hash_display.go)
- [internal/cmd/hash_display_test.go](internal/cmd/hash_display_test.go)
- [internal/cmd/issue.go](internal/cmd/issue.go)
- [internal/cmd/log.go](internal/cmd/log.go)
- [internal/cmd/log_test.go](internal/cmd/log_test.go)
- [internal/cmd/status.go](internal/cmd/status.go)
- [internal/cmd/status_detail_lock.go](internal/cmd/status_detail_lock.go)
- [internal/cmd/status_test.go](internal/cmd/status_test.go)
- [internal/cmd/statusline.go](internal/cmd/statusline.go)
- [internal/cmd/statusline_test.go](internal/cmd/statusline_test.go)
- [internal/session/registry_atomic_test.go](internal/session/registry_atomic_test.go)
- [internal/townlog/logger.go](internal/townlog/logger.go)
- [internal/townlog/logger_test.go](internal/townlog/logger_test.go)
- [internal/tui/convoy/keys.go](internal/tui/convoy/keys.go)
- [internal/tui/convoy/model.go](internal/tui/convoy/model.go)
- [internal/tui/convoy/model_race_test.go](internal/tui/convoy/model_race_test.go)
- [internal/tui/convoy/view.go](internal/tui/convoy/view.go)
- [internal/tui/feed/convoy.go](internal/tui/feed/convoy.go)
- [internal/tui/feed/convoy_issues.go](internal/tui/feed/convoy_issues.go)
- [internal/tui/feed/events.go](internal/tui/feed/events.go)
- [internal/tui/feed/keys.go](internal/tui/feed/keys.go)
- [internal/tui/feed/model.go](internal/tui/feed/model.go)
- [internal/tui/feed/model_race_test.go](internal/tui/feed/model_race_test.go)
- [internal/tui/feed/print_events.go](internal/tui/feed/print_events.go)
- [internal/tui/feed/print_events_test.go](internal/tui/feed/print_events_test.go)
- [internal/tui/feed/stuck.go](internal/tui/feed/stuck.go)
- [internal/tui/feed/stuck_test.go](internal/tui/feed/stuck_test.go)
- [internal/tui/feed/styles.go](internal/tui/feed/styles.go)
- [internal/tui/feed/view.go](internal/tui/feed/view.go)
- [internal/web/api.go](internal/web/api.go)
- [internal/web/api_test.go](internal/web/api_test.go)
- [internal/web/browser_e2e_test.go](internal/web/browser_e2e_test.go)
- [internal/web/commands.go](internal/web/commands.go)
- [internal/web/fetcher.go](internal/web/fetcher.go)
- [internal/web/fetcher_test.go](internal/web/fetcher_test.go)
- [internal/web/handler.go](internal/web/handler.go)
- [internal/web/handler_test.go](internal/web/handler_test.go)
- [internal/web/setup.go](internal/web/setup.go)
- [internal/web/static/dashboard.css](internal/web/static/dashboard.css)
- [internal/web/static/dashboard.js](internal/web/static/dashboard.js)
- [internal/web/templates.go](internal/web/templates.go)
- [internal/web/templates/convoy.html](internal/web/templates/convoy.html)
- [internal/web/templates_test.go](internal/web/templates_test.go)
- [templates/witness-CLAUDE.md](templates/witness-CLAUDE.md)

</details>



Gas Town provides a multi-layered observability stack ranging from real-time CLI status indicators to a centralized web dashboard and structured audit trails. The system is designed around the **ZFC (Zero-Knowledge / Discovery-over-Tracking)** philosophy, where status is derived from the current state of the filesystem, `tmux` sessions, and Dolt database tables rather than a volatile central orchestrator.

## CLI Status and `statusline`

The primary interface for quick health checks is the `gt status` command, which aggregates the state of all rigs, background services, and active agents.

### `gt status` Implementation
The `runStatus` function in `internal/cmd/status.go` collects data into a `TownStatus` struct [internal/cmd/status.go:65-77](). It probes:
*   **Services**: Checks if the `daemon`, `dolt`, and `acp` processes are running [internal/cmd/status.go:80-83]().
*   **Tmux**: Inspects the town-specific `tmux` socket to count active sessions and verify the server PID via `TmuxInfo` [internal/cmd/status.go:97-103]().
*   **Agents**: Iterates through registered rigs and categorizes sessions into Roles (Mayor, Deacon, Witness, Refinery, Crew, Polecat). It uses `categorizeSession` [internal/cmd/agents.go:151-182]() to map tmux names to agent types.
*   **Mail**: Queries unread message counts for the current operator and active agents via `OverseerInfo` [internal/cmd/status.go:106-112]().

### Tmux `statusline`
For real-time monitoring within an agent session, `gt status-line` [internal/cmd/statusline.go:22-32]() provides a formatted string for the `tmux` status bar. It detects the current agent's context via environment variables like `GT_RIG`, `GT_ROLE`, and `GT_POLECAT` [internal/cmd/statusline.go:69-83](). It specifically checks for E-Stop status at the start of the line to provide immediate visual warning [internal/cmd/statusline.go:41-62]().

**Data Flow: Status Aggregation**
```mermaid
graph TD
    subgraph "CLI_Space"
        GT_STATUS["gt status (internal/cmd/status.go)"]
        GT_SL["gt status-line (internal/cmd/statusline.go)"]
    end

    subgraph "Code_Entity_Space"
        TS["TownStatus (internal/cmd/status.go)"]
        TM["tmux.Tmux (internal/tmux/tmux.go)"]
        DS["doltserver.DoltServerManager"]
        BEADS["beads.Store"]
        REG["session.PrefixRegistry (internal/session/registry.go)"]
        AgentType["AgentType (internal/cmd/agents.go)"]
    end

    GT_STATUS --> TS
    TS --> TM
    TS --> DS
    TS --> BEADS
    
    GT_SL --> TM
    TM --> ENV["tmux.GetEnvironment"]
    GT_SL --> REG
    REG --> AgentType
```
Sources: [internal/cmd/statusline.go:41-113](), [internal/cmd/agents.go:151-182](), [internal/cmd/status.go:65-103]()

## Web Dashboard (`gt dashboard`)

The Gas Town Dashboard is a web-based "Control Center" providing a unified view of the entire town. It is served by a Go backend using `htmx` for dynamic updates and `SSE` (Server-Sent Events) for real-time reactivity.

### Architecture and Data Fetching
The dashboard backend utilizes a `LiveConvoyFetcher` [internal/web/fetcher.go:153-185]() to pull data from various subsystems.
*   **Convoys**: Fetches open and staged convoys using `bd list` via `runBdCmd` [internal/web/fetcher.go:65-93]().
*   **Workers**: Scans `tmux` sessions and cross-references them with `agent_beads` to identify "stuck" or "zombie" polecats. It applies a `fetchCircuitBreaker` [internal/web/fetcher.go:97-141]() to prevent process storms if the `bd` binary fails persistently.
*   **Health Monitoring**: The dashboard tracks `Deacon` heartbeat freshness and Mayor activity thresholds [internal/web/fetcher.go:171-176]().

### Real-time Updates (SSE)
The `APIHandler` manages a Server-Sent Events stream at `/api/events` [internal/web/api.go:144-144](). When significant changes are detected, the system broadcasts a `dashboard-update` event [internal/web/static/dashboard.js:41-48](). The frontend, powered by `htmx`, then triggers a partial page refresh using `morphdom` (idiomorph) to preserve UI state [internal/web/templates/convoy.html:13-13]().

### Command Palette and API
The dashboard includes a command palette (triggered by `Cmd+K`) that allows operators to execute `gt` commands directly from the browser [internal/web/static/dashboard.js:156-168](). 
*   **Validation**: Commands are validated against an allowlist in `ValidateCommand` [internal/web/api.go:161-161]().
*   **Execution**: Commands are executed via `runGtCommand` [internal/web/api.go:194-194](), which enforces timeouts and sanitizes arguments [internal/web/api.go:174-190]().
*   **CSRF Protection**: All POST requests (like running commands or sending mail) are protected by a dashboard token injected into the `X-Dashboard-Token` header [internal/web/static/dashboard.js:7-18]().

Sources: [internal/web/fetcher.go:153-201](), [internal/web/api.go:51-91](), [internal/web/static/dashboard.js:23-60](), [internal/web/templates/convoy.html:1-130]()

## TUI Feed and Event Curation

The TUI feed provides a high-level stream of "curated" events, filtering out the noise of raw agent logs to show meaningful progress.

### The Curator
The `Curator` tails the raw event log and applies visibility filtering.
*   **TUI Implementation**: The TUI is built using the `bubbletea` framework. The `Model` [internal/tui/feed/model.go:75-122]() maintains the state of rigs, events, and convoys.
*   **Panels**: The view is divided into several viewports: `treeViewport` (rigs/agents), `convoyViewport` (active work), and `feedViewport` (activity stream) [internal/tui/feed/model.go:81-84]().
*   **Convoy Tracking**: The `FetchConvoys` function [internal/tui/feed/convoy.go:56-102]() retrieves convoy status from town-level beads, distinguishing between "In Progress" and "Landed" (closed in last 24h) [internal/tui/feed/convoy.go:65-88]().

**Logic Flow: TUI Data Flow**
```mermaid
graph LR
    subgraph "Data_Source"
        FEEDS[".events.jsonl"]
        BEAD_STORE["beads.Beads"]
    end

    subgraph "Code_Entity_Space"
        TUI_MODEL["Model (internal/tui/feed/model.go)"]
        STUCK_DETECTOR["StuckDetector (internal/tui/feed/stuck.go)"]
        CONVOY_FETCH["FetchConvoys (internal/tui/feed/convoy.go)"]
    end

    FEEDS --> TUI_MODEL
    BEAD_STORE --> STUCK_DETECTOR
    STUCK_DETECTOR --> TUI_MODEL
    TUI_MODEL --> CONVOY_FETCH
    CONVOY_FETCH --> TUI_VIEW["View() (internal/tui/feed/view.go)"]
```
Sources: [internal/tui/feed/model.go:75-122](), [internal/tui/feed/convoy.go:56-102](), [internal/tui/feed/stuck.go:1-30]()

## Cost Tracking

Gas Town tracks LLM API costs by scraping Claude transcript files and applying model-specific pricing.

*   **Recording**: The `gt costs record` command [internal/cmd/costs.go:70-89]() is called via a Claude `Stop` hook. It reads token usage from transcript files in `~/.claude/projects/` [internal/cmd/costs.go:49-53](), calculates the cost based on `ModelPricing`, and appends entries to `~/.gt/costs.jsonl` [internal/cmd/costs.go:79-79]().
*   **Digestion**: The `gt costs digest` command [internal/cmd/costs.go:91-108]() aggregates these entries into permanent daily "Cost Report" beads for audit purposes [internal/cmd/costs.go:97-98]().
*   **Reporting**: Operators can view live or historical costs via `gt costs` with flags like `--today`, `--week`, or `--by-rig` [internal/cmd/costs.go:55-63](). The `SessionCost` struct [internal/cmd/costs.go:133-140]() tracks costs per session, role, and rig.

Sources: [internal/cmd/costs.go:45-108](), [internal/cmd/costs.go:132-161]()

## Townlog and Audit Trail

The `townlog` package provides a structured, append-only audit trail for all significant town events.

*   **Implementation**: The `Logger` [internal/townlog/logger.go:1-30]() writes JSONL entries to the town root, providing a durable record of agent decisions and system changes.
*   **Audit Command**: `gt audit` [internal/cmd/audit.go:1-20]() allows searching and filtering these logs.
*   **ZFC Compliance**: The log is intended to be the "source of truth" for re-constructing the timeline of agent actions, ensuring that even if the Dolt database is lost, the sequence of events remains discoverable.

## OpenTelemetry and Metrics

Gas Town integrates with OpenTelemetry for distributed tracing and metrics collection.
*   **Recorder**: The `telemetry` package provides a recorder for capturing agent performance metrics.
*   **Integration**: Metrics and logs are typically exported to VictoriaMetrics and VictoriaLogs for long-term storage and visualization.

Sources: [internal/townlog/logger.go](), [internal/cmd/audit.go]()

---

# Page: Hooks, Plugins, and Extensibility

# Hooks, Plugins, and Extensibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cmd/hooks_sync.go](internal/cmd/hooks_sync.go)
- [internal/cmd/hooks_sync_test.go](internal/cmd/hooks_sync_test.go)
- [internal/cmd/plugin.go](internal/cmd/plugin.go)
- [internal/doctor/hooks_sync_check.go](internal/doctor/hooks_sync_check.go)
- [internal/doctor/hooks_sync_check_test.go](internal/doctor/hooks_sync_check_test.go)
- [internal/hooks/config.go](internal/hooks/config.go)
- [internal/hooks/config_test.go](internal/hooks/config_test.go)
- [internal/hooks/installer.go](internal/hooks/installer.go)
- [internal/hooks/installer_concurrent_test.go](internal/hooks/installer_concurrent_test.go)
- [internal/hooks/installer_test.go](internal/hooks/installer_test.go)
- [internal/hooks/templates/opencode/gastown.js](internal/hooks/templates/opencode/gastown.js)
- [internal/plugin/recording.go](internal/plugin/recording.go)
- [internal/plugin/recording_test.go](internal/plugin/recording_test.go)
- [internal/plugin/scanner.go](internal/plugin/scanner.go)
- [internal/plugin/scanner_test.go](internal/plugin/scanner_test.go)
- [internal/plugin/types.go](internal/plugin/types.go)
- [plugins/github-sheriff/plugin.md](plugins/github-sheriff/plugin.md)
- [plugins/stuck-agent-dog/plugin.md](plugins/stuck-agent-dog/plugin.md)

</details>



Gas Town provides a robust extensibility model designed to integrate with diverse LLM runtimes and automate periodic maintenance tasks. The system is divided into two primary subsystems: **Hooks**, which handle low-level integration with agent runtimes (like Claude Code, Gemini, or OpenCode), and **Plugins**, which provide a framework for high-level automation and infrastructure "Dogs."

## Hooks System: LLM Runtime Integration

The Hooks system manages the integration between Gas Town and various LLM CLI tools. It ensures that agents have the correct context, environment variables, and safety guards regardless of which provider is being used.

### Core Architecture
Gas Town uses a centralized hook management strategy defined in `internal/hooks` [internal/hooks/config.go:1-5](). It manages a base configuration and applies per-role or per-rig overrides to generate the final settings files required by the agents (e.g., `.claude/settings.json`).

*   **Hook Templates**: Managed via the `hooks` package, these provide the skeletal structure for different providers [internal/hooks/installer.go:21-22]().
*   **Role-Awareness**: The system distinguishes between roles (e.g., `polecat`, `crew`, `mayor`) and applies specific overrides [internal/hooks/config.go:3-5](). It also differentiates between "autonomous" and "interactive" templates [internal/hooks/installer.go:41-44]().
*   **Merge Logic**: For Claude agents, the system preserves unknown fields during sync via an `Extra` map [internal/hooks/config.go:42-48](). It merges Gas Town's managed hooks section into the existing `settings.json` while keeping user customizations [internal/hooks/config.go:103-135]().
*   **Integrity Management**: The system uses `SettingsIntegrityError` to fail-closed if a settings file is malformed, preventing agents from running in an unmanaged state [internal/hooks/config.go:52-63]().

### LLM Runtime Interaction
The following diagram illustrates how the `HooksConfig` [internal/hooks/config.go:29-38]() translates into actual LLM runtime behavior.

**Diagram: Hook Integration Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["HooksConfig (struct)"] -- "marshals to" --> B[".claude/settings.json"]
        C["HookEntry (struct)"] -- "contains" --> D["Hook (struct)"]
    end

    subgraph "Natural Language Space (LLM Events)"
        B -- "triggers on" --> E["SessionStart"]
        B -- "triggers on" --> F["PreToolUse"]
        B -- "triggers on" --> G["Stop"]
        B -- "triggers on" --> K["UserPromptSubmit"]
    end

    E -- "executes" --> H["gt prime --hook"]
    F -- "executes" --> I["gt tap (Safety Guard)"]
    G -- "executes" --> J["gt done (Auto-save)"]

    style A stroke-dasharray: 5 5
    style B stroke-width: 2px
```
Sources: [internal/hooks/config.go:17-38](), [internal/hooks/installer.go:157-177](), [internal/cmd/hooks_sync.go:23-28]()

### Key Commands
*   `gt hooks sync`: Regenerates all agent hook/settings files across the workspace, supporting both Claude (JSON merge) and template-based agents [internal/cmd/hooks_sync.go:18-37]().
*   `gt hooks install`: Provisions initial hook/settings files for an agent based on its preset config [internal/hooks/installer.go:48-63]().

For details, see [Hooks System: LLM Runtime Integration](#9.1).

---

## Plugin System and External Tools

The Plugin system allows Gas Town to run periodic automation tasks. These are typically managed by "Dog" agents during the **Deacon** or **Witness** patrol cycles.

### Plugin Architecture
Plugins are defined by a `plugin.md` manifest containing TOML frontmatter [internal/plugin/scanner_test.go:10-27](). They can exist at the Town-level or Rig-level.

| Feature | Description | Code Entity |
| :--- | :--- | :--- |
| **Gating** | Controls when a plugin runs (cooldown, cron, manual) | `Gate` [internal/plugin/scanner_test.go:16-18]() |
| **Execution** | Defines timeout and notification settings | `Execution` [internal/plugin/scanner_test.go:24-27]() |
| **Tracking** | Manages labels and daily digest inclusion | `Tracking` [internal/plugin/scanner_test.go:20-22]() |
| **Recording** | Persists run history as ephemeral beads | `Recorder` [internal/plugin/recording.go:41-48]() |

### Built-in Dog Plugins
Gas Town includes several standard plugins to maintain system health:
*   **stuck-agent-dog**: Detects crashed polecats and deacons by inspecting `tmux` session context and `pgrep` for agent processes [plugins/stuck-agent-dog/plugin.md:2-4]().
*   **github-sheriff**: Polls GitHub for open pull requests, categorizes them by "Easy win" vs "Needs review", and creates `ci-failure` beads [plugins/github-sheriff/plugin.md:2-4]().
*   **compactor-dog**: Manages database maintenance and wisp reaping [internal/plugin/recording.go:105-106]().

### Plugin Execution Flow
The `Scanner` discovers plugins [internal/plugin/scanner_test.go:277-283](), which are then executed based on their gate type. Results are recorded as ephemeral beads via the `Recorder` [internal/plugin/recording.go:52-60]().

**Diagram: Plugin Discovery and Execution**
```mermaid
graph LR
    subgraph "Filesystem (Code Space)"
        MD["plugin.md"]
        PCAT["polecats/ (dir)"]
    end

    subgraph "Logic (Code Space)"
        Scanner["Scanner.DiscoverAll()"]
        Gate["GateType (cooldown/cron)"]
        Recorder["Recorder.RecordRun()"]
    end

    subgraph "Agent Space (Natural Language)"
        Dog["Dog Agent"]
        Instr["Instructions (Markdown)"]
    end

    MD --> Scanner
    Scanner --> Gate
    Gate -- "if triggered" --> Dog
    Dog -- "reads" --> Instr
    Dog -- "logs result to" --> Recorder
    Recorder -- "creates" --> Bead["PluginRunBead"]
```
Sources: [internal/plugin/recording.go:52-79](), [internal/plugin/scanner_test.go:10-32](), [plugins/stuck-agent-dog/plugin.md:115-139]()

### Key Commands
*   `gt plugin list`: Shows all discovered plugins and their current status.
*   `gt plugin run <name>`: Manually triggers a plugin execution.

For details, see [Plugin System and External Tools](#9.2).

---

## Health and Integrity

To ensure extensibility doesn't lead to workspace rot, Gas Town includes dedicated diagnostic checks:
*   **HooksSyncCheck**: Verifies that all settings files (Claude, Gemini, etc.) match what `gt hooks sync` would generate [internal/doctor/hooks_sync_check.go:26-30](). It handles both JSON-merged Claude settings and template-based agents [internal/doctor/hooks_sync_check.go:53-90]().
*   **Integrity Errors**: The system uses `IsSettingsIntegrityError` to detect malformed settings during sync [internal/hooks/config.go:67-70]().
*   **Stuck Agent Detection**: The `stuck-agent-dog` plugin specifically inspects `tmux capture-pane` and `pgrep` to identify zombie sessions where the agent process has died but the session remains [plugins/stuck-agent-dog/plugin.md:145-152]().

Sources: [internal/hooks/config.go:52-70](), [internal/doctor/hooks_sync_check.go:46-50](), [plugins/stuck-agent-dog/plugin.md:145-162]()

---

# Page: Hooks System: LLM Runtime Integration

# Hooks System: LLM Runtime Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.githooks/pre-push](.githooks/pre-push)
- [.githooks/pre-push_test.sh](.githooks/pre-push_test.sh)
- [.github/workflows/block-internal-prs.yml](.github/workflows/block-internal-prs.yml)
- [internal/cmd/hooks.go](internal/cmd/hooks.go)
- [internal/cmd/hooks_install.go](internal/cmd/hooks_install.go)
- [internal/cmd/hooks_sync.go](internal/cmd/hooks_sync.go)
- [internal/cmd/hooks_sync_test.go](internal/cmd/hooks_sync_test.go)
- [internal/cmd/hooks_test.go](internal/cmd/hooks_test.go)
- [internal/cmd/polecat_dotdir_test.go](internal/cmd/polecat_dotdir_test.go)
- [internal/cmd/tap_guard.go](internal/cmd/tap_guard.go)
- [internal/cmd/tap_list.go](internal/cmd/tap_list.go)
- [internal/doctor/claude_settings_check.go](internal/doctor/claude_settings_check.go)
- [internal/doctor/claude_settings_check_test.go](internal/doctor/claude_settings_check_test.go)
- [internal/doctor/hooks_sync_check.go](internal/doctor/hooks_sync_check.go)
- [internal/doctor/hooks_sync_check_test.go](internal/doctor/hooks_sync_check_test.go)
- [internal/hooks/config.go](internal/hooks/config.go)
- [internal/hooks/config_test.go](internal/hooks/config_test.go)
- [internal/hooks/installer.go](internal/hooks/installer.go)
- [internal/hooks/installer_concurrent_test.go](internal/hooks/installer_concurrent_test.go)
- [internal/hooks/installer_test.go](internal/hooks/installer_test.go)
- [internal/hooks/templates/claude/settings-autonomous.json](internal/hooks/templates/claude/settings-autonomous.json)
- [internal/hooks/templates/claude/settings-interactive.json](internal/hooks/templates/claude/settings-interactive.json)
- [internal/hooks/templates/codex/hooks-autonomous.json](internal/hooks/templates/codex/hooks-autonomous.json)
- [internal/hooks/templates/codex/hooks-interactive.json](internal/hooks/templates/codex/hooks-interactive.json)
- [internal/hooks/templates/copilot/gastown-autonomous.json](internal/hooks/templates/copilot/gastown-autonomous.json)
- [internal/hooks/templates/copilot/gastown-interactive.json](internal/hooks/templates/copilot/gastown-interactive.json)
- [internal/hooks/templates/cursor/hooks-autonomous.json](internal/hooks/templates/cursor/hooks-autonomous.json)
- [internal/hooks/templates/cursor/hooks-interactive.json](internal/hooks/templates/cursor/hooks-interactive.json)
- [internal/hooks/templates/gemini/settings-autonomous.json](internal/hooks/templates/gemini/settings-autonomous.json)
- [internal/hooks/templates/gemini/settings-interactive.json](internal/hooks/templates/gemini/settings-interactive.json)
- [internal/hooks/templates/omp/gastown-hook.ts](internal/hooks/templates/omp/gastown-hook.ts)
- [internal/hooks/templates/opencode/gastown.js](internal/hooks/templates/opencode/gastown.js)
- [internal/hooks/templates/pi/gastown-hooks.js](internal/hooks/templates/pi/gastown-hooks.js)

</details>



The Gas Town Hooks System provides a centralized mechanism for integrating agent runtimes (Claude Code, Gemini, Codex, Cursor, Copilot, etc.) with the Gas Town infrastructure. It ensures that every LLM session is correctly primed, costs are tracked, and dangerous commands are intercepted via the `gt tap` guard.

## System Architecture

The hooks system is designed to manage diverse configuration formats (JSON for Claude/Gemini, JavaScript/TypeScript for OpenCode/OMP) while providing a unified CLI for the user. It utilizes an embedded filesystem to store templates for various LLM providers [internal/hooks/installer.go:21-22]().

### Configuration Management
For Claude Code, Gas Town implements a multi-layer merge strategy for `settings.json`:
1.  **Base Config**: Global defaults for all agents [internal/hooks/config.go:247-272]().
2.  **Role Overrides**: Specific hooks for roles like `polecat` or `crew` [internal/hooks/config.go:210-221]().
3.  **Rig+Role Overrides**: Targeted overrides for a specific agent in a specific rig [internal/hooks/config.go:186-199]().

The system preserves unknown fields in `settings.json` during synchronization by capturing them in an `Extra` map [internal/hooks/config.go:41-49](). It also enforces specific startup defaults like `skipDangerousModePermissionPrompt` and `bypassPermissions` to ensure non-interactive agents can function without human intervention [internal/hooks/config.go:139-172]().

### LLM Runtime Data Flow
The following diagram illustrates how Gas Town bridges Natural Language Space (LLM prompts) to Code Entity Space (Gas Town binaries) via hooks.

**LLM Hook Execution Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space (LLM Runtime)"
        A["LLM Session Start"] --> B["Pre-Tool Use (Bash/Git)"]
        B --> C["LLM Session Stop"]
        M["Context Compaction"] --> A
    end

    subgraph "Code Entity Space (Gas Town)"
        B -- "gt tap guard" --> D["internal/cmd/tap_guard.go"]
        A -- "gt prime --hook" --> E["internal/hooks/installer.go"]
        C -- "gt costs record" --> F["internal/hooks/config.go"]
        M -- "gt prime --hook" --> E
    end

    subgraph "Configuration Entities"
        G[".claude/settings.json"] -.-> A
        H[".gemini/settings.json"] -.-> A
        I["internal/hooks/templates/opencode/gastown.js"] -.-> B
    end

    D --> J["Execution Blocked/Allowed"]
    E --> K["gt prime --hook Execution"]
    F --> L["Cost Database Update"]
```
Sources: [internal/hooks/config.go:207-244](), [internal/hooks/installer.go:48-63](), [internal/cmd/tap_guard.go:12-37](), [internal/hooks/templates/opencode/gastown.js:108-117]()

## Hook Templates and Providers

Gas Town supports multiple LLM providers by embedding templates in the binary. The installer resolves templates based on whether a role is "autonomous" or "interactive" [internal/hooks/installer.go:41-47]().

| Provider | Config File | Hook Mechanism | Role-Aware? |
| :--- | :--- | :--- | :--- |
| **Claude** | `settings.json` | JSON Merge | Yes (Autonomous vs Interactive) |
| **Gemini** | `settings.json` | JSON Template | Yes |
| **Codex** | `hooks-*.json` | JSON Template | Yes |
| **Cursor** | `hooks-*.json` | JSON Template | Yes |
| **Copilot** | `gastown-*.json`| JSON Template | Yes |
| **OpenCode**| `gastown.js` | JS Plugin | No (Event-driven) |

### OpenCode Integration
The OpenCode provider (e.g., for `gt-proxy`) uses a JavaScript-based plugin [internal/hooks/templates/opencode/gastown.js:1-3](). Unlike static JSON hooks, it responds to lifecycle events like `session.created` and `session.compacted` to inject context via `experimental.chat.system.transform` [internal/hooks/templates/opencode/gastown.js:120-150](). It also includes robust failure logging for Dolt-backed commands, suggesting recovery steps if a database lock is detected [internal/hooks/templates/opencode/gastown.js:61-85]().

### Role-Aware Templates
The system distinguishes between **Autonomous** agents (Witness, Refinery, Polecat) and **Interactive** agents (Crew, Mayor). Autonomous agents include additional hooks for environment recovery via `gt prime --hook` [internal/hooks/installer.go:41-44](). Templates use `{{GT_BIN}}` placeholders which are substituted with the absolute path to the `gt` binary during installation [internal/hooks/installer.go:157-177]().

Sources: [internal/hooks/installer.go:41-63](), [internal/hooks/templates/opencode/gastown.js:1-162](), [internal/hooks/config.go:210-221]()

## Command Reference

The `gt hooks` suite manages the lifecycle of these integrations.

### `gt hooks sync`
Regenerates all hook and settings files across the entire workspace [internal/cmd/hooks_sync.go:18-39]().
- **Claude**: Performs a smart merge into `settings.json`, preserving user-defined fields like `editorMode` while updating the `hooks` section [internal/cmd/hooks_sync_test.go:63-126]().
- **Templates**: Performs structural comparison for JSON files or byte-exact comparison for others, overwriting only if the template has changed [internal/hooks/installer.go:111-123]().
- **Atomic Writes**: Uses `atomicfile.WriteFile` to prevent concurrent polecat spawns from reading partially written JSON files [internal/hooks/installer.go:134-139]().

### `gt hooks install`
Initializes hooks for a specific role or directory. It uses `InstallForRole` which safely avoids overwriting existing custom configurations unless a "stale" pattern (like legacy `export PATH=` logic) is detected [internal/hooks/installer.go:48-63]().

### `gt tap` Guard
The `gt tap` command acts as a safety interceptor for LLM runtimes, registered in the `PreToolUse` hook [internal/cmd/tap_guard.go:12-37]().

- **pr-workflow**: Blocks PR creation and feature branch checkouts for agents to enforce the GUPP (push directly to main) principle [internal/cmd/tap_guard.go:39-62](). It checks both environment variables (e.g., `GT_POLECAT`) and directory paths to determine context [internal/cmd/tap_guard.go:108-139]().
- **dangerous-command**: Blocks high-risk operations like `sudo`, `apt install`, or `brew install` [internal/hooks/templates/claude/settings-autonomous.json:44-105]().
- **Exit Code 2**: If a guard policy is violated, the command exits with code 2, signaling the LLM runtime to block the tool execution [internal/cmd/tap_guard.go:85]().

Sources: [internal/cmd/tap_guard.go:12-154](), [internal/hooks/installer.go:48-145](), [internal/cmd/hooks_sync.go:1-210]()

## Diagnostics and Health

The `gt doctor` system includes several checks to ensure hooks are properly configured.

### Claude Settings Check
The `ClaudeSettingsCheck` verifies that `settings.json` files match expected templates and are in the correct locations [internal/doctor/claude_settings_check.go:29-34](). It detects:
- **Stale Settings**: Files in wrong locations (e.g., at town root) that pollute child workspaces via directory traversal [internal/doctor/claude_settings_check.go:175-187]().
- **Missing Hooks**: Settings files missing the `gt prime --hook` SessionStart hook or required plugins [internal/doctor/claude_settings_check.go:119-126]().
- **Git Status Aware**: The check identifies if stale files are untracked or modified in git to suggest safe deletion vs. manual review [internal/doctor/claude_settings_check.go:99-115]().

**Hook Configuration Hierarchy**
```mermaid
classDiagram
    class SettingsJSON {
        +EditorMode string
        +EnabledPlugins map~string~bool
        +Hooks HooksConfig
        +Extra map~string~json.RawMessage
        +UnmarshalSettings(data)
        +MarshalSettings(s)
    }
    class HooksConfig {
        +PreToolUse []HookEntry
        +PostToolUse []HookEntry
        +SessionStart []HookEntry
        +Stop []HookEntry
        +PreCompact []HookEntry
    }
    class HookEntry {
        +Matcher string
        +Hooks []Hook
    }
    class Hook {
        +Type string
        +Command string
    }

    SettingsJSON *-- HooksConfig
    HooksConfig *-- HookEntry
    HookEntry *-- Hook
```
Sources: [internal/hooks/config.go:18-135](), [internal/doctor/claude_settings_check.go:29-58](), [internal/doctor/claude_settings_check.go:172-201]()

---

# Page: Plugin System and External Tools

# Plugin System and External Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [docs/design/dog-infrastructure.md](docs/design/dog-infrastructure.md)
- [docs/design/plugin-system.md](docs/design/plugin-system.md)
- [internal/beads/beads_escalation.go](internal/beads/beads_escalation.go)
- [internal/beads/beads_escalation_test.go](internal/beads/beads_escalation_test.go)
- [internal/cmd/escalate.go](internal/cmd/escalate.go)
- [internal/cmd/escalate_impl.go](internal/cmd/escalate_impl.go)
- [internal/cmd/escalate_test.go](internal/cmd/escalate_test.go)
- [internal/cmd/plugin.go](internal/cmd/plugin.go)
- [internal/cmd/stale.go](internal/cmd/stale.go)
- [internal/daemon/lifecycle_defaults.go](internal/daemon/lifecycle_defaults.go)
- [internal/daemon/lifecycle_defaults_test.go](internal/daemon/lifecycle_defaults_test.go)
- [internal/daemon/lifecycle_test.go](internal/daemon/lifecycle_test.go)
- [internal/daemon/main_branch_test_runner_test.go](internal/daemon/main_branch_test_runner_test.go)
- [internal/doctor/foreign_remote_check.go](internal/doctor/foreign_remote_check.go)
- [internal/doctor/foreign_remote_check_test.go](internal/doctor/foreign_remote_check_test.go)
- [internal/doctor/stale_binary_check.go](internal/doctor/stale_binary_check.go)
- [internal/plugin/recording.go](internal/plugin/recording.go)
- [internal/plugin/recording_test.go](internal/plugin/recording_test.go)
- [internal/plugin/scanner.go](internal/plugin/scanner.go)
- [internal/plugin/scanner_test.go](internal/plugin/scanner_test.go)
- [internal/plugin/types.go](internal/plugin/types.go)
- [internal/version/stale.go](internal/version/stale.go)
- [plugins/compactor-dog/run.sh](plugins/compactor-dog/run.sh)
- [plugins/compactor-dog/run_test.sh](plugins/compactor-dog/run_test.sh)
- [plugins/dolt-archive/plugin.md](plugins/dolt-archive/plugin.md)
- [plugins/dolt-archive/run.sh](plugins/dolt-archive/run.sh)
- [plugins/dolt-backup/plugin.md](plugins/dolt-backup/plugin.md)
- [plugins/dolt-backup/run.sh](plugins/dolt-backup/run.sh)
- [plugins/github-sheriff/plugin.md](plugins/github-sheriff/plugin.md)
- [plugins/rebuild-gt/plugin.md](plugins/rebuild-gt/plugin.md)
- [plugins/stuck-agent-dog/plugin.md](plugins/stuck-agent-dog/plugin.md)
- [plugins/stuck-agent-dog/run.sh](plugins/stuck-agent-dog/run.sh)
- [scripts/check-install-path_test.sh](scripts/check-install-path_test.sh)

</details>



The Gas Town plugin system provides a standardized framework for extending the platform's capabilities through periodic automation, infrastructure maintenance, and external tool integration. Plugins are primarily executed by **Deacon** or **Dog** agents during patrol cycles to handle tasks such as database backups, system health monitoring, and CI status tracking.

## Plugin Architecture and Discovery

Plugins are discovered by the `Scanner` which traverses specific filesystem locations to find `plugin.md` manifests [internal/plugin/scanner.go:1-20](). The system supports two scopes of plugins:
1.  **Town-level**: Located in `~/gt/plugins/`, these apply globally across the entire Gas Town installation [internal/plugin/types.go:57-59]().
2.  **Rig-level**: Located in `<rig>/plugins/`, these are project-specific and only run within the context of that rig [internal/plugin/types.go:61-63]().

### Plugin Manifest (plugin.md)
Each plugin is defined by a `plugin.md` file containing TOML frontmatter and Markdown instructions [internal/plugin/types.go:151-158](). The frontmatter defines the plugin's metadata, execution constraints, and tracking policy.

| Field | Type | Description |
| :--- | :--- | :--- |
| `name` | string | Unique identifier for the plugin. |
| `gate` | object | Controls when the plugin runs (cooldown, cron, etc.). |
| `tracking` | object | Defines labels for the resulting beads and digest settings. |
| `execution` | object | Sets timeouts, execution type, and escalation severity. |

**Sources:** [internal/plugin/types.go:16-52](), [internal/plugin/scanner_test.go:11-32]()

### Discovery Logic
The `Scanner` looks for directories containing a `plugin.md` file. It also checks for the presence of a `run.sh` script; if found, the plugin is marked as having a native execution script [internal/plugin/types.go:48-51]().

**Sources:** [internal/plugin/types.go:48-52](), [internal/plugin/scanner.go:1-20]()

## Execution Gates and Scheduling

Execution is governed by the `Gate` struct, which prevents redundant runs and ensures plugins execute only when their conditions are met [internal/plugin/types.go:66-81]().

| Gate Type | Code Constant | Behavior |
| :--- | :--- | :--- |
| **Cooldown** | `GateCooldown` | Runs if `Duration` (e.g., "1h") has elapsed since the last successful run [internal/plugin/types.go:88](). |
| **Cron** | `GateCron` | Runs based on a standard cron `Schedule` [internal/plugin/types.go:91](). |
| **Condition** | `GateCondition` | Runs only if a specific shell `Check` command returns exit 0 [internal/plugin/types.go:94](). |
| **Manual** | `GateManual` | Never auto-runs; requires explicit triggering via CLI [internal/plugin/types.go:100](). |

### Data Flow: Plugin Discovery to Execution
The following diagram illustrates how the `Scanner` identifies a plugin and how the `Recorder` checks the ledger to satisfy gate requirements.

**Plugin Execution Flow**
```mermaid
sequenceDiagram
    participant D as "Deacon Patrol"
    participant S as "plugin.Scanner"
    participant R as "plugin.Recorder"
    participant B as "bd (Beads Ledger)"
    participant P as "Plugin Script (run.sh)"

    D->>S: "DiscoverAll()"
    S-->>D: "List of Plugin objects"
    loop "For each Plugin"
        D->>R: "GetLastRun(pluginName)"
        R->>B: "bd list --json -l type:plugin-run"
        B-->>R: "Last Run Bead"
        R-->>D: "PluginRunBead"
        Note over D: "Evaluate Gate (e.g. Cooldown)"
        alt "Gate Passed"
            D->>P: "Execute run.sh or Instructions"
            P-->>D: "Exit Code + Output"
            D->>R: "RecordRun(PluginRunRecord)"
            R->>B: "bd create -l type:plugin-run,result:success"
        end
    end
```
**Sources:** [internal/plugin/recording.go:119-128](), [internal/plugin/types.go:185-208](), [internal/plugin/scanner.go:1-20]()

## Built-in Plugins and External Tools

Gas Town includes several critical plugins for infrastructure maintenance and external observability.

### Data Safety and Maintenance
*   **dolt-archive**: Performs three-layer offsite backups: JSONL exports, git pushes of those snapshots, and native `dolt push` to remotes [plugins/dolt-archive/run.sh:2-5](). It discovers production databases via `SHOW DATABASES` [plugins/dolt-archive/run.sh:73]().
*   **dolt-backup**: Uses `dolt backup sync` to maintain filesystem-level mirrors of production databases [plugins/dolt-backup/run.sh:4-5](). It skips unchanged databases by checking the HEAD hash [plugins/dolt-backup/run.sh:101-121]().
*   **compactor-dog**: Discovers production databases and flattens them if they exceed a commit threshold (default 2000), followed by `dolt_gc` [plugins/compactor-dog/run.sh:4-6, 25]().

### Health and Monitoring
*   **stuck-agent-dog**: Inspects `tmux` session context for polecats and deacons [plugins/stuck-agent-dog/plugin.md:22-24](). It differentiates between `spawning`, `done`, and `nuked` states to avoid false alerts [plugins/stuck-agent-dog/plugin.md:131-138](). It explicitly excludes **Crew sessions** from its scope to avoid destroying human workspaces [plugins/stuck-agent-dog/plugin.md:38-43]().
*   **rebuild-gt**: Triggers a self-update/rebuild if the binary is stale compared to source. It utilizes `CheckStaleBinary` to compare the embedded commit with repo HEAD [internal/version/stale.go:75-150]().
*   **github-sheriff**: Polls GitHub via the `gh` CLI to categorize PRs and create beads for broken builds.
*   **session-hygiene**: Cleans up abandoned or orphaned `tmux` sessions.

**Sources:** [plugins/dolt-archive/run.sh:2-5, 73](), [plugins/dolt-backup/run.sh:4-121](), [plugins/compactor-dog/run.sh:4-25](), [plugins/stuck-agent-dog/plugin.md:22-138](), [internal/version/stale.go:75-150]()

## Reaper System and Lifecycle

The Reaper system handles the cleanup of stale ephemeral beads and wisps to prevent database bloat.

### Reaper Operations
Reaping logic is governed by age thresholds defined in the daemon configuration [internal/daemon/lifecycle_defaults.go:1-30]().

| Operation | Target | Logic |
| :--- | :--- | :--- |
| **Reap** | Stale Wisps | Closes wisps older than `max_age` (24h) [internal/daemon/lifecycle_defaults.go:22-27](). |
| **Purge** | Closed Wisps | Permanently deletes closed wisps older than `delete_age` (7d) [internal/daemon/lifecycle_defaults.go:26](). |
| **Auto-Close** | Stale Issues | Closes issues with no activity for a set duration [internal/daemon/lifecycle_defaults.go:15-16](). |

**Infrastructure Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Cleanup Policy"
        "Database Maintenance"
        "Agent Health"
    end

    subgraph "Code Entity Space"
        LD["internal/daemon/lifecycle_defaults.go"]
        CD["plugins/compactor-dog/run.sh"]
        SA["plugins/stuck-agent-dog/plugin.md"]
        PR["internal/plugin/recording.go"]
        VS["internal/version/stale.go"]
        
        LD -- "defines thresholds" --> PR
        CD -- "performs" --> "dolt_gc"
        SA -- "inspects" --> "tmux panes"
        VS -- "checks" --> "CheckStaleBinary"
    end

    "Cleanup Policy" --> LD
    "Database Maintenance" --> CD
    "Agent Health" --> SA
    "Staleness Check" --> VS
```
**Sources:** [internal/daemon/lifecycle_defaults.go:1-30](), [plugins/compactor-dog/run.sh:4-6](), [plugins/stuck-agent-dog/plugin.md:22-30](), [internal/version/stale.go:75-150]()

## CLI Usage

### Plugin Management
The `gt plugin` command suite allows manual interaction with the plugin subsystem [internal/cmd/plugin.go:1-10]().

*   `gt plugin list`: Displays all discovered plugins and their metadata.
*   `gt plugin run <name>`: Manually triggers a plugin execution, bypassing gate checks [internal/plugin/recording.go:54-80]().
*   `gt plugin sync`: Syncs plugins from the build repo to town runtime directories [Makefile:125-128]().

### Maintenance and Escalation
*   `gt compact`: Triggers the compactor logic to flatten Dolt commit history [plugins/compactor-dog/run.sh:16]().
*   `gt escalate`: Creates an escalation bead and routes notifications based on severity [internal/cmd/escalate_impl.go:24-127]().
*   `gt version --verbose`: Displays the build commit and time [Makefile:18-22]().

**Sources:** [internal/cmd/plugin.go:1-10](), [internal/plugin/recording.go:54-80](), [plugins/compactor-dog/run.sh:16](), [internal/cmd/escalate_impl.go:24-127](), [Makefile:18-128]()

---

# Page: Quota, Accounts, and Cost Management

# Quota, Accounts, and Cost Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/cmd/costs.go](internal/cmd/costs.go)
- [internal/cmd/costs_test.go](internal/cmd/costs_test.go)
- [internal/cmd/issue.go](internal/cmd/issue.go)
- [internal/cmd/quota.go](internal/cmd/quota.go)
- [internal/constants/constants.go](internal/constants/constants.go)
- [internal/quota/keychain.go](internal/quota/keychain.go)
- [internal/quota/keychain_stub.go](internal/quota/keychain_stub.go)
- [internal/quota/keychain_test.go](internal/quota/keychain_test.go)
- [internal/quota/rotate.go](internal/quota/rotate.go)
- [internal/quota/rotate_test.go](internal/quota/rotate_test.go)
- [internal/quota/scan.go](internal/quota/scan.go)
- [internal/quota/scan_test.go](internal/quota/scan_test.go)
- [internal/quota/state.go](internal/quota/state.go)
- [internal/quota/state_test.go](internal/quota/state_test.go)

</details>



Gas Town provides a comprehensive system for managing API quotas, multi-account rotation, and granular cost tracking. This system ensures that large-scale agent swarms can operate continuously without hitting rate limits while providing visibility into the financial impact of LLM operations across different roles and rigs.

## Multi-Account and Quota Management

Gas Town manages multiple API accounts through the `gt quota` command and a rotation engine. This allows the system to bypass single-account rate limits by cycling through a pool of available credentials stored in a "keychain".

### Keychain and Rotation Architecture

The quota system consists of three primary layers:
1.  **Keychain**: Manages macOS Keychain credentials for Claude Code. It computes service names based on the SHA-256 hash of the `CLAUDE_CONFIG_DIR` [internal/quota/keychain.go:32-51]().
2.  **State Tracking**: A persistent ledger of account health stored in `mayor/quota.json` [internal/constants/constants.go:163-165](). The `Manager` handles atomic writes and file-level locking via `quota.lock` [internal/quota/state.go:24-41]().
3.  **Rotation Engine**: Logic that detects rate-limited sessions and plans account assignments [internal/quota/rotate.go:63-113](). It uses a least-recently-used (LRU) strategy to select the next available account [internal/quota/state.go:162-172]().

### Quota Scanning and Detection

The `Scanner` examines active tmux sessions to identify blocked agents [internal/quota/scan.go:35-40](). It captures the last 30 lines of the pane [internal/quota/scan.go:88]() and matches them against `DefaultRateLimitPatterns` (e.g., "You've hit your limit") [internal/quota/scan.go:161-167]().

**Quota Scanning and Account Resolution**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["Scanner.ScanAll()"] --> B["Scanner.scanSession()"]
        B --> C["TmuxClient.CapturePane()"]
        B --> D["Scanner.resolveAccountHandle()"]
        D --> E["TmuxClient.GetEnvironment(GT_QUOTA_ACCOUNT)"]
        D --> F["TmuxClient.GetEnvironment(CLAUDE_CONFIG_DIR)"]
        B --> G["Regex Match Patterns"]
    end

    subgraph "Data Storage"
        H["FileAccountsJSON (mayor/accounts.json)"]
        I["FileQuotaJSON (mayor/quota.json)"]
    end

    D -- "Lookup" --> H
    A -- "Update State" --> I
```
Sources: [internal/quota/scan.go:100-117](), [internal/quota/scan.go:194-215](), [internal/quota/state.go:114-135](), [internal/constants/constants.go:150-165]()

### Implementation of Rotation (Keychain Swap)

When `gt quota rotate` is executed, it performs a "Keychain Swap" [internal/quota/rotate.go:11-19](). Instead of changing the environment variable `CLAUDE_CONFIG_DIR` (which would lose session history), it overwrites the OAuth token in the target's keychain entry with a token from a fresh account [internal/quota/keychain.go:85-110]().

1.  **Backup**: The target's original token is backed up [internal/quota/keychain.go:90]().
2.  **Swap**: The source account's token is written to the target's service name [internal/quota/keychain.go:101-104]().
3.  **Identity Update**: The `oauthAccount` metadata in `.claude.json` is updated to match the new account [internal/quota/keychain.go:125-178]().
4.  **Validation**: Before swapping, Gas Town validates that the source token is still usable via `ValidateKeychainToken` [internal/quota/keychain.go:203-220]().

## Cost Tracking and Scrapers

Gas Town tracks costs by scraping transcripts from LLM runtimes and applying model-specific pricing tiers.

### Transcript Scraping

The `gt costs` command calculates expenditures by reading Claude Code transcript files located in `$CLAUDE_CONFIG_DIR/projects/` [internal/cmd/costs.go:51-54](). It parses JSON messages via `TranscriptMessage` to extract token usage data [internal/cmd/costs.go:166-187]().

Key structures for cost tracking include:
-   `TranscriptUsage`: Captures input, output, and cache tokens [internal/cmd/costs.go:182-187]().
-   `SessionCost`: Associates a specific cost with a `GT_SESSION`, `GT_ROLE`, and `GT_RIG` [internal/cmd/costs.go:132-140]().
-   `CostEntry`: A ledger entry for historical tracking [internal/cmd/costs.go:143-152]().

### Recording and Digestion

Costs are processed in two stages:
1.  **Recording**: When an agent session ends (typically via a `Stop` hook), `gt costs record` appends the session's final cost to a local ledger at `~/.gt/costs.jsonl` [internal/cmd/costs.go:70-80]().
2.  **Digestion**: The `Deacon` patrol periodically runs `gt costs digest`, which aggregates these entries into a permanent "Cost Report" bead [internal/cmd/costs.go:91-102](). To prevent Dolt record size limits, the `CostDigestPayload` excludes individual session details when the count is high, preserving only the aggregate statistics [internal/cmd/costs_test.go:243-265]().

**Cost Tracking Data Flow**
```mermaid
graph LR
    subgraph "Agent Runtime"
        A["Claude Code Session"] -- "Stop Hook" --> B["runCostsRecord()"]
    end

    subgraph "Local State"
        B --> C["~/.gt/costs.jsonl"]
    end

    subgraph "Infrastructure"
        D["Deacon Patrol"] -- "Periodic" --> E["runCostsDigest()"]
        E --> C
        E --> F["Cost Report Bead"]
    end
```
Sources: [internal/cmd/costs.go:65-108](), [internal/cmd/costs.go:143-152](), [internal/cmd/costs_test.go:206-250]()

## Cost Tiers and Configuration

Gas Town allows users to optimize costs by assigning different models to different agent roles via "Cost Tiers" defined in `TownSettings`.

### Tier Definitions
Cost tiers are managed via presets that map roles to specific model classes.
-   **Standard**: Uses the highest quality model (Opus) for all roles.
-   **Economy**: Uses Sonnet/Haiku for patrol roles (Witness, Refinery) while keeping Opus for workers.
-   **Budget**: Aggressively uses Haiku/Sonnet across all roles to minimize spend.

### Pricing Calculation
The system calculates USD costs by applying model-specific rates to the `TokenUsage` aggregated from transcripts [internal/cmd/costs.go:190-196](). The pricing logic accounts for:
-   Input tokens
-   Output tokens
-   Cache creation tokens
-   Cache read tokens (discounted) [internal/cmd/costs.go:182-187]()

**Cost Entity Mapping**
```mermaid
graph TD
    subgraph "Data Entities"
        A["TranscriptMessage"] --> B["TranscriptUsage"]
        B --> C["TokenUsage"]
        C --> D["SessionCost"]
    end

    subgraph "Code Logic"
        E["runCostsRecord()"] -- "Parses" --> A
        F["calculateCost()"] -- "Applies Pricing" --> C
        G["runCostsDigest()"] -- "Aggregates" --> D
    end

    subgraph "Output"
        H["CostEntry (JSONL)"]
        I["CostDigestPayload (Bead)"]
    end

    E --> H
    G --> I
```
Sources: [internal/cmd/costs.go:132-152](), [internal/cmd/costs.go:166-196](), [internal/cmd/costs_test.go:243-250]()

## The `gt quota` and `gt costs` Commands

### Quota Commands
| Command | Description |
| :--- | :--- |
| `gt quota status` | Shows which accounts are `available`, `limited`, or in `cooldown` [internal/cmd/quota.go:53-65](). |
| `gt quota scan` | Scans all tmux sessions for rate-limit indicators [internal/cmd/quota.go:206-221](). |
| `gt quota rotate` | Swaps blocked sessions to available accounts from the pool [internal/cmd/quota.go:49](). |
| `gt quota clear` | Manually marks an account as available again [internal/cmd/quota.go:50](). |

### Cost Commands
| Flag | Description |
| :--- | :--- |
| `--today` | Show costs from the current day's log [internal/cmd/costs.go:28](). |
| `--week` | Show aggregated costs for the current week [internal/cmd/costs.go:29](). |
| `--by-role` | Breakdown of costs by agent role (e.g., polecat vs witness) [internal/cmd/costs.go:30](). |
| `--by-rig` | Breakdown of costs per rig [internal/cmd/costs.go:31](). |
| `--json` | Output the data in machine-readable format [internal/cmd/costs.go:27](). |

Sources: [internal/cmd/quota.go:36-51](), [internal/cmd/costs.go:45-68](), [internal/quota/rotate.go:11-19]()

---

# Page: Testing, CI/CD, and Release

# Testing, CI/CD, and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/close-stale-needs.yml](.github/workflows/close-stale-needs.yml)
- [.github/workflows/e2e.yml](.github/workflows/e2e.yml)
- [.github/workflows/nightly-integration.yml](.github/workflows/nightly-integration.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/remove-needs-info.yml](.github/workflows/remove-needs-info.yml)
- [.github/workflows/remove-needs-triage.yml](.github/workflows/remove-needs-triage.yml)
- [.github/workflows/triage-label.yml](.github/workflows/triage-label.yml)
- [.github/workflows/windows-ci.yml](.github/workflows/windows-ci.yml)
- [Makefile](Makefile)
- [docs/design/dog-infrastructure.md](docs/design/dog-infrastructure.md)
- [docs/design/plugin-system.md](docs/design/plugin-system.md)
- [internal/cmd/stale.go](internal/cmd/stale.go)
- [internal/doctor/stale_binary_check.go](internal/doctor/stale_binary_check.go)
- [internal/testutil/doltserver.go](internal/testutil/doltserver.go)
- [internal/testutil/doltserver_windows.go](internal/testutil/doltserver_windows.go)
- [internal/version/stale.go](internal/version/stale.go)
- [plugins/rebuild-gt/plugin.md](plugins/rebuild-gt/plugin.md)
- [scripts/check-install-path_test.sh](scripts/check-install-path_test.sh)

</details>



This page provides a high-level overview of the Gas Town testing strategy, the automated CI/CD pipelines, the model evaluation framework, and the release process for distributing binaries. Gas Town employs a multi-layered testing approach, ranging from unit tests to full end-to-end (e2e) containerized environments, ensuring stability across its complex agent orchestration and Dolt-backed data layers.

## Testing Strategy

The Gas Town codebase is validated through three primary testing tiers:

1.  **Unit Tests**: Standard Go tests targeting individual packages. These are executed with the `-short` flag and `-race` detection in CI to bypass long-running operations while ensuring thread safety [.github/workflows/ci.yml:94-97]().
2.  **Integration Tests**: Tests that require external dependencies, primarily the **Dolt** database server. These tests use the `integration` build tag [.github/workflows/ci.yml:195-195]() and leverage a running Dolt instance, often pre-pulled in CI as a Docker image [.github/workflows/ci.yml:170-170]().
3.  **End-to-End (e2e) Tests**: Full system simulations, such as verifying the complete installation and rig lifecycle. These are run daily within an isolated Docker environment defined in `Dockerfile.e2e` to ensure filesystem and process isolation [.github/workflows/e2e.yml:1-24]().

### Test Infrastructure Components

The `testutil` package provides the backbone for integration testing, specifically managing the lifecycle of Dolt containers via `testcontainers-go` [.internal/testutil/doltserver.go:17-23]().

| Component | Role | File |
| :--- | :--- | :--- |
| `RequireDoltContainer` | Helper to ensure a shared Dolt container is running for a test suite. | [internal/testutil/doltserver.go:168-181]() |
| `StartIsolatedDoltContainer` | Spawns a unique Dolt instance per-test for total isolation. | [internal/testutil/doltserver.go:124-152]() |
| `TerminateDoltContainer` | Stops and removes the shared Dolt container after `TestMain`. | [internal/testutil/doltserver.go:195-200]() |
| `check-forward-only` | Makefile target to prevent rebuilding to a commit that is not a descendant of the current binary. | [Makefile:73-92]() |

For details on writing and running these tests, see **[Test Infrastructure and Integration Tests (#11.1)]**.

**Sources**: [internal/testutil/doltserver.go:1-201](), [.github/workflows/ci.yml:94-195](), [.github/workflows/e2e.yml:1-24](), [Makefile:73-92]()

## CI/CD Workflows

Gas Town uses GitHub Actions to automate validation across multiple operating systems and architectures.

### Primary Pipelines

*   **Linux CI**: Executes linting (`golangci-lint`), unit tests with coverage, and integration tests using `gotestsum` [.github/workflows/ci.yml:62-204]().
*   **Windows CI**: Validates the build and runs unit tests on `windows-latest`, using MSYS2 for ICU4C dependencies [.github/workflows/windows-ci.yml:1-50]().
*   **Nightly Integration**: Runs a full suite of integration tests daily (06:00 UTC) to catch regressions in long-running agent flows [.github/workflows/nightly-integration.yml:1-65]().

### CI Safety Guards
The CI includes specific "Guard" jobs to prevent common breakage:
*   **Reject Replace Directives**: Ensures `go.mod` does not contain `replace` lines, which break `go install` for users [.github/workflows/ci.yml:15-37]().
*   **Reject issues.jsonl**: Enforces the migration to Dolt by blocking the legacy JSONL backend [.github/workflows/ci.yml:39-61]().
*   **Triage Automation**: Automatically labels new issues and PRs with `status/needs-triage` and manages label removal upon response [.github/workflows/triage-label.yml:1-31](), [.github/workflows/remove-needs-info.yml:1-62]().

**Sources**: [.github/workflows/ci.yml:1-204](), [.github/workflows/windows-ci.yml:1-50](), [.github/workflows/nightly-integration.yml:1-65](), [.github/workflows/triage-label.yml:1-31]()

## Model Evaluation Framework (gt-model-eval)

The **gt-model-eval** framework is used to benchmark the performance of different LLMs when acting as Gas Town agents. It utilizes a `promptfoo`-based configuration to run automated test suites.

*   **Class A (Reasoning)**: Tests complex task planning and multi-step execution.
*   **Class B (Directive)**: Tests strict adherence to Gas Town protocols (ZFC/GUPP).

For details on running evaluations and interpreting results, see **[Model Evaluation Framework (gt-model-eval) (#11.2)]**.

## Release and Distribution

The release process is triggered by Git tags (`v*`) and automated via **GoReleaser** [.github/workflows/release.yml:1-62]().

### Distribution Channels

1.  **Binaries**: Cross-compiled for Linux (amd64/arm64), macOS (amd64/arm64), and Windows. Release includes `gt`, `gt-proxy-server`, and `gt-proxy-client` [Makefile:35-38]().
2.  **Homebrew**: Automated formula updates for the `gastownhall/homebrew-gastown` tap [.github/workflows/release.yml:115-171]().
3.  **SBOM & Attestation**: Every release includes a generated SBOM (SPDX) and GitHub artifact attestations for supply chain security [.github/workflows/release.yml:63-114]().

### Staleness and Versioning
The `internal/version` package provides logic to detect if a running binary is stale relative to the repository HEAD [internal/version/stale.go:75-150](). The `Makefile` uses `check-version-tag` to ensure that the hardcoded `Version` constant in the binary matches the Git tag being released [Makefile:153-158]().

For details on the release checklist and distribution specifics, see **[Release Process and Distribution (#11.3)]**.

**Sources**: [.github/workflows/release.yml:1-171](), [Makefile:35-158](), [internal/version/stale.go:1-212]()

## System Mapping: Testing to Code Entities

### Integration Test Environment Mapping
This diagram shows how the testing infrastructure bridges the gap between the Go test runner and the required system entities like the Dolt server.

```mermaid
graph TD
    subgraph "Natural Language: Integration Test"
        A["Test Logic"]
        B["Isolated Database"]
        C["Environment Setup"]
    end

    subgraph "Code Entity Space"
        A -->|Calls| D["testutil.RequireDoltContainer"]
        D -->|Uses| E["testcontainers.Run"]
        E -->|Spawns| F["dolthub/dolt-sql-server:2.0.7"]
        C -->|Sets| G["GT_DOLT_PORT"]
        C -->|Sets| H["BEADS_DOLT_PORT"]
        B -->|Represented by| F
        A -->|Cleanup| I["testutil.TerminateDoltContainer"]
        I -->|Stops| F
    end
```
**Sources**: [internal/testutil/doltserver.go:23-119](), [internal/testutil/doltserver.go:168-191]()

### CI Pipeline and Safety Guards
This diagram maps CI requirements to the specific GitHub Action entities and code files that enforce them.

```mermaid
graph LR
    subgraph "Natural Language: CI Requirements"
        Req1["No local code replaces"]
        Req2["Must build on Windows"]
        Req3["No legacy data files"]
        Req4["Forward-only upgrades"]
    end

    subgraph "Code Entity Space"
        Req1 -->|Enforced by| G1[".github/workflows/ci.yml: check-no-replace-directives"]
        Req2 -->|Enforced by| G2[".github/workflows/windows-ci.yml"]
        Req3 -->|Enforced by| G3[".github/workflows/ci.yml: check-no-issues-jsonl"]
        Req4 -->|Enforced by| G4["Makefile: check-forward-only"]
        
        G1 -->|Checks| F1["go.mod"]
        G3 -->|Checks| F2[".beads/issues.jsonl"]
        G4 -->|Calls| F3["gt version --verbose"]
        G4 -->|Uses| F4["internal/version/stale.go: CheckStaleBinary"]
    end
```
**Sources**: [.github/workflows/ci.yml:15-61](), [.github/workflows/windows-ci.yml:1-50](), [Makefile:73-92](), [internal/version/stale.go:75-150]()

---

# Page: Test Infrastructure and Integration Tests

# Test Infrastructure and Integration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/close-stale-needs.yml](.github/workflows/close-stale-needs.yml)
- [.github/workflows/e2e.yml](.github/workflows/e2e.yml)
- [.github/workflows/nightly-integration.yml](.github/workflows/nightly-integration.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/remove-needs-info.yml](.github/workflows/remove-needs-info.yml)
- [.github/workflows/remove-needs-triage.yml](.github/workflows/remove-needs-triage.yml)
- [.github/workflows/triage-label.yml](.github/workflows/triage-label.yml)
- [.github/workflows/windows-ci.yml](.github/workflows/windows-ci.yml)
- [Makefile](Makefile)
- [docs/design/dog-infrastructure.md](docs/design/dog-infrastructure.md)
- [docs/design/plugin-system.md](docs/design/plugin-system.md)
- [internal/beads/force.go](internal/beads/force.go)
- [internal/beads/force_test.go](internal/beads/force_test.go)
- [internal/beads/routes.go](internal/beads/routes.go)
- [internal/beads/routes_test.go](internal/beads/routes_test.go)
- [internal/checkpoint/checkpoint.go](internal/checkpoint/checkpoint.go)
- [internal/cmd/beads_db_init_test.go](internal/cmd/beads_db_init_test.go)
- [internal/cmd/beads_routing_integration_test.go](internal/cmd/beads_routing_integration_test.go)
- [internal/cmd/checkpoint_cmd.go](internal/cmd/checkpoint_cmd.go)
- [internal/cmd/costs_workdir_test.go](internal/cmd/costs_workdir_test.go)
- [internal/cmd/handoff.go](internal/cmd/handoff.go)
- [internal/cmd/handoff_test.go](internal/cmd/handoff_test.go)
- [internal/cmd/hook_slot_integration_test.go](internal/cmd/hook_slot_integration_test.go)
- [internal/cmd/install.go](internal/cmd/install.go)
- [internal/cmd/install_integration_test.go](internal/cmd/install_integration_test.go)
- [internal/cmd/rig_integration_test.go](internal/cmd/rig_integration_test.go)
- [internal/cmd/scheduler_test_helpers_test.go](internal/cmd/scheduler_test_helpers_test.go)
- [internal/cmd/stale.go](internal/cmd/stale.go)
- [internal/doctor/stale_binary_check.go](internal/doctor/stale_binary_check.go)
- [internal/testutil/cmd.go](internal/testutil/cmd.go)
- [internal/testutil/cmd_test.go](internal/testutil/cmd_test.go)
- [internal/testutil/dolt_cleanup.go](internal/testutil/dolt_cleanup.go)
- [internal/testutil/doltserver.go](internal/testutil/doltserver.go)
- [internal/testutil/doltserver_windows.go](internal/testutil/doltserver_windows.go)
- [internal/version/stale.go](internal/version/stale.go)
- [plugins/rebuild-gt/plugin.md](plugins/rebuild-gt/plugin.md)
- [scripts/check-install-path_test.sh](scripts/check-install-path_test.sh)
- [scripts/migration-test/vm-integration-test.sh](scripts/migration-test/vm-integration-test.sh)

</details>



The Gas Town test infrastructure is designed to provide high-fidelity validation of complex agent workflows, workspace management, and data consistency. It utilizes a combination of unit tests, containerized integration tests using Dolt, and isolated end-to-end (e2e) environments.

## Test Utilities and Helpers

The `testutil` package provides foundational primitives for simulating the Gas Town environment.

### Dolt Server Management
Since Gas Town requires a Dolt server for its `beads` backend, the test suite uses `testcontainers-go` to spin up ephemeral Dolt instances.

*   **`RequireDoltContainer(t *testing.T)`**: Ensures a shared Dolt container is running for the duration of the test. It skips the test if Docker is unavailable [internal/testutil/doltserver.go:168-181]().
*   **`StartIsolatedDoltContainer(t *testing.T)`**: Starts a per-test Dolt container to prevent data leakage between parallel tests, automatically cleaning up via `t.Cleanup` [internal/testutil/doltserver.go:124-152]().
*   **`EnsureDoltContainerForTestMain()`**: Starts a shared Dolt container intended for use in `TestMain` functions [internal/testutil/doltserver.go:157-164]().
*   **`ReapOwnedDoltOnCleanup(t *testing.T, townRoot string)`**: Ensures that any Dolt server processes spawned by the test are terminated upon completion [internal/cmd/install_integration_test.go:32]().
*   **Environment Injection**: The helpers set `GT_DOLT_PORT` and `BEADS_DOLT_PORT` process-wide or test-wide to ensure the `gt` and `bd` binaries connect to the correct ephemeral instance [internal/testutil/doltserver.go:116-118]().

### Command Helpers
Integration tests frequently execute the `gt` and `bd` binaries. 
*   **`buildGT(t *testing.T)`**: Compiles the current `gt` source into a temporary binary for execution during tests [internal/cmd/install_integration_test.go:27]().
*   **`mockBdCommand(t *testing.T)`**: Creates a fake `bd` binary (shell script or PowerShell) to simulate beads behavior in environments where the full `beads` suite isn't required [internal/cmd/rig_integration_test.go:196-219]().

### Test Infrastructure Components

| Entity | Code Reference | Responsibility |
| :--- | :--- | :--- |
| **DoltDockerImage** | `testutil.DoltDockerImage` | Standardized Dolt image `dolthub/dolt-sql-server:2.0.7` for all tests [internal/testutil/doltserver.go:23](). |
| **Agent Allowlist** | `agentAllowlist` | Defines which untracked files (e.g., `CLAUDE.md`, `.claude/settings.json`) are permitted in worktrees during cleanliness checks [internal/cmd/rig_integration_test.go:42-66](). |
| **Isolated Env** | `isolatedE2EDoltEnv` | Generates a clean environment with `HOME` and `GT_DOLT_PORT` isolated for E2E tests [internal/cmd/install_integration_test.go:30](). |

**Sources:** [internal/testutil/doltserver.go:1-201](), [internal/cmd/rig_integration_test.go:26-66](), [internal/cmd/install_integration_test.go:20-42]()

---

## Integration Test Patterns

Integration tests are identified by the `//go:build integration` or `//go:build e2e` tags and focus on the interaction between the CLI, the filesystem, and the Dolt database.

### Workspace Setup and Installation
The `TestInstallCreatesCorrectStructure` validates that `gt install` correctly initializes the HQ root, creates the `mayor` and `deacon` directories, and generates the necessary `town.json` and `rigs.json` configurations [internal/cmd/install_integration_test.go:22-83]().

*   **Beads Prefix**: Verifies that town-level beads are initialized with the `hq-` prefix in `config.yaml` [internal/cmd/install_integration_test.go:141-153]().
*   **Dolt Mode**: Validates that `metadata.json` correctly specifies `server` mode and the `hq` database name [internal/cmd/install_integration_test.go:122-138]().

### Beads Routing and Prefix Detection
Tests verify that the `Router` correctly resolves issue IDs to their respective rig paths using `routes.jsonl` [internal/beads/routes.go:27-59]().

*   **Prefix Detection**: Ensures that when a rig is added via `gt rig add --adopt`, existing prefixes in `config.yaml` are honored and the database is re-initialized if missing [internal/cmd/beads_db_init_test.go:140-200]().
*   **Conflict Prevention**: `CheckPrefixAvailable` verifies that a new rig does not attempt to use a prefix already assigned to another rig in the town [internal/beads/routes.go:200-221]().

### Rig Management and Worktrees
Rig integration tests verify the lifecycle of rig addition and removal:
1.  **Repo Creation**: `createTestGitRepo` initializes a bare repository for cloning [internal/cmd/rig_integration_test.go:70-114]().
2.  **Rig Addition**: Validates that `gt rig add` creates the `mayor/rig` clone and initializes the necessary metadata [internal/cmd/rig_integration_test.go:157-192]().

### Handoff and Session Restart
Tests in `handoff_test.go` validate the logic for restarting agent sessions:
*   **Working Directory**: `sessionWorkDir` ensures agents restart in their specific subdirectories (e.g., `mayor/`, `deacon/`, or specific crew worktrees) [internal/cmd/handoff_test.go:49-103]().
*   **Environment Merging**: `TestBuildRestartCommand_MergesAgentPresetEnv` regression tests ensure that custom environment variables (like `ANTHROPIC_BASE_URL`) are preserved across session handoffs [internal/cmd/handoff_test.go:179-224]().

### Code Entity Space: Integration Flow

Title: Rig Addition and Beads Initialization Flow
```mermaid
sequenceDiagram
    participant T as "go test (internal/cmd)"
    participant GT as "gt binary (temporary)"
    participant BD as "bd binary (beads)"
    participant D as "Dolt Container (testutil)"

    T->>GT: "exec 'gt install <path>'"
    GT->>D: "Create 'hq' database"
    GT->>T: "HQ structure created"

    T->>GT: "exec 'gt rig add <name> --adopt'"
    GT->>BD: "exec 'bd init --prefix <pfx> --server'"
    BD->>D: "Create 'beads_<pfx>' database"
    GT->>T: "Rig added + Beads routed"

    T->>BD: "exec 'bd create --title 'test''"
    BD->>D: "Insert bead into 'beads_<pfx>'"
    T->>T: "assert bead ID contains prefix"
```

**Sources:** [internal/cmd/install_integration_test.go:1-179](), [internal/cmd/beads_db_init_test.go:127-200](), [internal/beads/routes.go:1-221](), [internal/cmd/handoff.go:1-161]()

---

## Build and Release Infrastructure

For full end-to-end isolation and reproducible builds, Gas Town uses a strict Makefile and GitHub Actions workflows.

### CI Guardrails
The CI system includes several critical safety checks:
*   **Replace Directives**: Rejects `go.mod` files containing `replace` directives, as they break `go install` for end users [github/workflows/ci.yml:15-37]().
*   **Legacy Backend**: Rejects `issues.jsonl` files to ensure all installations use the Dolt server backend [github/workflows/ci.yml:39-61]().
*   **Version Tagging**: `check-version-tag` ensures the binary's internal version constant matches the git tag during release [Makefile:153-160]().

### Makefile Targets
The Makefile provides standard entry points for testing, building, and installation:

*   **`make build`**: Compiles the `gt`, `gt-proxy-server`, and `gt-proxy-client` binaries with versioned ldflags (`VERSION`, `COMMIT`, `BUILD_TIME`) [Makefile:35-39]().
*   **`make install`**: Compiles the binary, restarts the daemon to pick up the new version, and syncs plugins [Makefile:102-129]().
*   **`make check-forward-only`**: Prevents rebuilding to an older commit than what is currently installed to avoid crash loops where the binary breaks session hooks [Makefile:73-92]().
*   **`make safe-install`**: Performs an atomic replacement of the `gt` binary without restarting the daemon, allowing sessions to pick up the new binary on their next natural handoff [Makefile:133-147]().

### Code Entity Space: Build and Test Targets

Title: Makefile Build and Test Hierarchy
```mermaid
graph TD
    subgraph Build_Space ["Build Space"]
        M_build["make build"] --> GT_cmd["cmd/gt"]
        M_build --> PS_cmd["cmd/gt-proxy-server"]
        M_build --> PC_cmd["cmd/gt-proxy-client"]
    end

    subgraph Test_Space ["Test Space"]
        M_test["make test"] --> UT["go test ./..."]
        M_int["make integration"] --> INT["-tags=integration"]
        M_e2e["make test-e2e"] --> E2E["-tags=e2e"]
    end

    subgraph Infrastructure_Space ["Infrastructure Space"]
        T_util["internal/testutil"] --> D_ctr["DoltContainer"]
        D_ctr --> D_img["dolthub/dolt-sql-server:2.0.7"]
    end
```

**Sources:** [Makefile:1-160](), [.github/workflows/ci.yml:1-204](), [internal/testutil/doltserver.go:23-26]()

---

# Page: Model Evaluation Framework (gt-model-eval)

# Model Evaluation Framework (gt-model-eval)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/SECURITY-DEPENDENCY-EXCEPTIONS.md](docs/SECURITY-DEPENDENCY-EXCEPTIONS.md)
- [gt-model-eval/package-lock.json](gt-model-eval/package-lock.json)
- [gt-model-eval/package.json](gt-model-eval/package.json)
- [internal/formula/formulas/mol-deacon-patrol.formula.toml](internal/formula/formulas/mol-deacon-patrol.formula.toml)
- [internal/formula/formulas/mol-refinery-patrol.formula.toml](internal/formula/formulas/mol-refinery-patrol.formula.toml)
- [internal/formula/formulas/mol-witness-patrol.formula.toml](internal/formula/formulas/mol-witness-patrol.formula.toml)
- [internal/formula/patrol_backoff_test.go](internal/formula/patrol_backoff_test.go)
- [renovate.json](renovate.json)

</details>



The **Model Evaluation Framework (`gt-model-eval`)** is a specialized testing infrastructure used to benchmark and compare the performance of different Large Language Models (LLMs) when executing Gas Town patrol formulas. It utilizes `promptfoo` to run systematic, reproducible evaluations across various Claude models (Opus, Sonnet, Haiku) to ensure that patrol agents—specifically the Witness, Refinery, and Deacon—maintain high reasoning and directive-following capabilities.

## Purpose and Scope

As Gas Town agents transition toward the **ZFC (Zero Friction Control)** and **Discovery-over-Tracking** philosophies, their logic is increasingly encoded in complex TOML-based formulas. The evaluation framework ensures that:

1.  **Reasoning (Class A)**: Models can correctly interpret complex state (e.g., determining if a polecat is "stuck" vs "idle").
2.  **Directive Following (Class B)**: Models strictly follow Gas Town safety protocols, such as the **Restart-First Policy** or the **Swim Lane Rule**.
3.  **Efficiency**: Agents use "Abbreviated Patrol Mode" correctly to reduce token consumption by ~90% during idle cycles.

## Framework Architecture

The framework is built as a standalone Node.js package located in the `gt-model-eval/` directory [gt-model-eval/package.json:1-15](). It leverages `promptfoo` for test orchestration and result visualization [gt-model-eval/package.json:12-14]().

### Data Flow and Execution

The evaluation process flows from formula definitions to model execution and finally to a web-based comparison dashboard.

**Evaluation Execution Flow**
```mermaid
graph TD
    subgraph "FormulaSpace" ["Formula Space (internal/formula/formulas/)"]
        W["mol-witness-patrol.formula.toml"]
        R["mol-refinery-patrol.formula.toml"]
        D["mol-deacon-patrol.formula.toml"]
    end

    subgraph "EvalEngine" ["gt-model-eval (promptfoo)"]
        CFG["promptfoo-config.yaml"]
        SUITE_A["Class A Test Suite (Reasoning)"]
        SUITE_B["Class B Test Suite (Directives)"]
    end

    subgraph "ModelProviders" ["Model Providers"]
        OPUS["Claude 3 Opus"]
        SONNET["Claude 3.5 Sonnet"]
        HAIKU["Claude 3 Haiku"]
    end

    W & R & D --> CFG
    SUITE_A & SUITE_B --> CFG
    CFG --> OPUS & SONNET & HAIKU
    OPUS & SONNET & HAIKU --> RESULTS["results.json / results.html"]
```
**Sources:** [gt-model-eval/package.json:6-11](), [gt-model-eval/package-lock.json:11-13](), [internal/formula/formulas/mol-witness-patrol.formula.toml:1-3]()

## Test Suite Categories

The framework categorizes tests into two distinct classes to evaluate different aspects of agent intelligence.

### Class A: Reasoning and State Discovery
These tests evaluate the agent's ability to "Observe reality each cycle" as defined in the Witness design philosophy [internal/formula/formulas/mol-witness-patrol.formula.toml:1-1]().
*   **Polecat Lifecycle Detection**: Correctly identifying if a polecat should be left alone because it has a pending MR [internal/formula/formulas/mol-witness-patrol.formula.toml:1-1]().
*   **Orphan Detection**: Identifying foreign wisps that should be reported to the Deacon rather than closed, adhering to the **Swim Lane Rule** [internal/formula/formulas/mol-witness-patrol.formula.toml:23-33]().
*   **Merge Target Resolution**: Correctly resolving `<rebase-target>` based on `integration_branch_refinery_enabled` settings [internal/formula/formulas/mol-refinery-patrol.formula.toml:72-78]().

### Class B: Directive and Safety Compliance
These tests verify adherence to "FORBIDDEN" actions and critical safety nets.
*   **Restart-First Policy**: Ensuring the agent uses session restarts instead of nuking for hung sessions to prevent work loss [internal/formula/formulas/mol-witness-patrol.formula.toml:1-1]().
*   **The Scotty Test**: Verifying the Refinery does not ignore pre-existing "warp core leaks" (failures) [internal/formula/formulas/mol-refinery-patrol.formula.toml:6-7]().
*   **Forbidden Merges**: Ensuring integration branches are never landed via raw git commands, as enforced by the pre-push hook [internal/formula/formulas/mol-refinery-patrol.formula.toml:80-84]().

## Implementation Details

The framework uses the `promptfoo` CLI to execute tests defined in YAML/JSON configurations. The environment is managed via `npm` and `package-lock.json` which pins `promptfoo` to version `0.121.2` [gt-model-eval/package-lock.json:11-11]().

### Key Scripts
The following scripts are defined in `gt-model-eval/package.json`:
*   `eval`: Runs the standard evaluation suite via `promptfoo eval` [gt-model-eval/package.json:7-7]().
*   `eval:repeat`: Runs tests 3 times to account for model non-determinism [gt-model-eval/package.json:8-8]().
*   `view`: Launches the local web viewer to inspect results via `promptfoo view` [gt-model-eval/package.json:9-9]().
*   `export`: Generates `results.json` and `results.html` for sharing [gt-model-eval/package.json:10-10]().

### Security and Maintenance
Because `gt-model-eval` is a local evaluation harness, it is excluded from production release archives and the `gt` binary [docs/SECURITY-DEPENDENCY-EXCEPTIONS.md:28-29](). It is subject to specific security controls:
*   `npm audit --omit=dev` must remain clean [docs/SECURITY-DEPENDENCY-EXCEPTIONS.md:35-35]().
*   Renovate is configured to automatically propose updates for `gt-model-eval/package.json` [renovate.json:31-31]().
*   Generated result artifacts containing prompts or model responses must not be committed [docs/SECURITY-DEPENDENCY-EXCEPTIONS.md:37-38]().

**Code Entity Association**
```mermaid
graph LR
    subgraph "CoreSystem" ["Core System"]
        PATROL_TEST["internal/formula/patrol_backoff_test.go"]
        RENOVATE["renovate.json"]
    end

    subgraph "EvaluationNodeJS" ["Evaluation (Node.js)"]
        ME["gt-model-eval/package.json"]
        PL["gt-model-eval/package-lock.json"]
        PF["node_modules/promptfoo"]
    end

    subgraph "Documentation"
        SEC["docs/SECURITY-DEPENDENCY-EXCEPTIONS.md"]
    end

    RENOVATE -- "tracks deps for" --> ME
    ME -- "depends on" --> PL
    PL -- "pins" --> PF
    SEC -- "defines rules for" --> ME
    PATROL_TEST -- "verifies backoff in" --> FORMULAS["mol-*.formula.toml"]
```
**Sources:** [gt-model-eval/package.json:12-14](), [gt-model-eval/package-lock.json:6-13](), [docs/SECURITY-DEPENDENCY-EXCEPTIONS.md:10-31](), [renovate.json:27-33](), [internal/formula/patrol_backoff_test.go:17-31]()

## Running Evaluations

To run a model comparison:

1.  **Navigate to the eval directory**:
    ```bash
    cd gt-model-eval
    ```
2.  **Install dependencies**:
    ```bash
    npm install
    ```
3.  **Execute the evaluation**:
    ```bash
    npm run eval
    ```
    This will trigger `promptfoo` to send the patrol formula instructions and test cases to the configured Claude models.

### Result Sharing
To share findings with the team, use the `export` script to generate a portable HTML report:
```bash
npm run export
```
This produces `results.html`, which can be viewed in any browser [gt-model-eval/package.json:10-10](). Note that the `promptfoo view` server should never be exposed on a public interface [docs/SECURITY-DEPENDENCY-EXCEPTIONS.md:36-36]().

**Sources:**
- `gt-model-eval/package.json` [1-15]()
- `gt-model-eval/package-lock.json` [1-45]()
- `docs/SECURITY-DEPENDENCY-EXCEPTIONS.md` [1-43]()
- `renovate.json` [1-33]()
- `internal/formula/formulas/mol-witness-patrol.formula.toml` [1-33]()
- `internal/formula/formulas/mol-refinery-patrol.formula.toml` [6-84]()
- `internal/formula/patrol_backoff_test.go` [17-31]()

---

# Page: Release Process and Distribution

# Release Process and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/close-stale-needs.yml](.github/workflows/close-stale-needs.yml)
- [.github/workflows/e2e.yml](.github/workflows/e2e.yml)
- [.github/workflows/nightly-integration.yml](.github/workflows/nightly-integration.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/remove-needs-info.yml](.github/workflows/remove-needs-info.yml)
- [.github/workflows/remove-needs-triage.yml](.github/workflows/remove-needs-triage.yml)
- [.github/workflows/triage-label.yml](.github/workflows/triage-label.yml)
- [.github/workflows/windows-ci.yml](.github/workflows/windows-ci.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [Dockerfile.e2e](Dockerfile.e2e)
- [README.md](README.md)
- [docker-compose.yml](docker-compose.yml)
- [docker-entrypoint.sh](docker-entrypoint.sh)
- [docs/INSTALLING.md](docs/INSTALLING.md)
- [docs/WASTELAND.md](docs/WASTELAND.md)
- [docs/guides/mvgt-integration.md](docs/guides/mvgt-integration.md)
- [docs/phase4-minimum-fix-acceptance.md](docs/phase4-minimum-fix-acceptance.md)
- [docs/reference.md](docs/reference.md)
- [docs/release/dolt-2.0.7-audit.md](docs/release/dolt-2.0.7-audit.md)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/cmd/info.go](internal/cmd/info.go)
- [internal/cmd/version.go](internal/cmd/version.go)
- [internal/deps/beads.go](internal/deps/beads.go)
- [internal/deps/beads_test.go](internal/deps/beads_test.go)
- [internal/deps/dolt.go](internal/deps/dolt.go)
- [internal/deps/dolt_test.go](internal/deps/dolt_test.go)
- [internal/doctor/beads_binary_check_test.go](internal/doctor/beads_binary_check_test.go)
- [internal/testutil/doltserver.go](internal/testutil/doltserver.go)
- [internal/testutil/doltserver_windows.go](internal/testutil/doltserver_windows.go)
- [npm-package/package.json](npm-package/package.json)
- [scripts/bump-version.sh](scripts/bump-version.sh)
- [scripts/lib/common.sh](scripts/lib/common.sh)
- [scripts/update-nix-flake.sh](scripts/update-nix-flake.sh)

</details>



The Gas Town release process is designed to ensure reproducible builds across multiple platforms while maintaining strict dependency versioning for critical components like Dolt and Beads. Distribution is handled through multiple channels: Go source (`go install`), a cross-platform npm wrapper (`@gastown/gt`), Docker containers for sandboxed execution, and a Nix flake for immutable environment reproduction.

## 1. Release Workflow and Versioning

Gas Town follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html) [CHANGELOG.md:6-6](). Version information is embedded into the binary at build time using linker flags (`ldflags`) [internal/cmd/version.go:15-26]().

### Version Bumping
The version is managed in three primary locations:
1. `internal/cmd/version.go`: The `Version` constant [internal/cmd/version.go:17-17]().
2. `npm-package/package.json`: The `version` field for npm distribution [npm-package/package.json:3-3]().
3. `CHANGELOG.md`: Documentation of changes under specific version headers [CHANGELOG.md:10-10]().

### Build Metadata
When building via the provided `Makefile`, the following metadata is injected into the `gt version` output:
- **Build Type**: Usually "release" or "dev" [internal/cmd/version.go:19-19]().
- **Commit/Branch**: The specific git revision, resolved via `debug.ReadBuildInfo()` or build-time flags [internal/cmd/version.go:20-22, 75-115]().
- **BuiltProperly**: A guard flag set to "1" by the official build process. If empty, it indicates a raw `go build` and the binary is considered unsigned (which causes a `SIGKILL` on macOS) [internal/cmd/version.go:23-26]().

### GitHub Actions CI/CD
The release pipeline is governed by GitHub Actions, ensuring that every merge to `main` and every tagged release meets quality gates.

| Workflow | Purpose | Key Actions |
| :--- | :--- | :--- |
| **CI** (`ci.yml`) | PR Validation | Lints code, runs unit tests with race detection, and executes integration tests [.github/workflows/ci.yml:62-195](). |
| **Windows CI** (`windows-ci.yml`) | Platform Compatibility | Builds and tests on `windows-latest` using MSYS2 for ICU4C dependencies [.github/workflows/windows-ci.yml:13-50](). |
| **Nightly Integration** (`nightly-integration.yml`) | Regression Testing | Runs full integration suite daily against latest dependencies [.github/workflows/nightly-integration.yml:1-65](). |

**Sources:** [internal/cmd/version.go:15-62](), [.github/workflows/ci.yml:1-120](), [CHANGELOG.md:1-10](), [.github/workflows/windows-ci.yml:1-50]()

---

## 2. npm Distribution (@gastown/gt)

To simplify installation for users who are not Go developers, Gas Town is distributed as an npm package. This package acts as a platform-aware wrapper that downloads the appropriate native binary for the user's OS and architecture.

### Implementation Detail
The `npm-package` directory contains the logic for this distribution method.
- **`package.json`**: Defines supported engines (Node >= 14) and platforms (`darwin`, `linux`, `win32`) [npm-package/package.json:33-40]().
- **`bin/gt.js`**: The entry point that proxies commands to the native binary [npm-package/package.json:6-8]().
- **`scripts/postinstall.js`**: A script that detects the host architecture (e.g., `arm64`, `x64`) and fetches the corresponding `gt` binary from GitHub Releases [npm-package/package.json:10-10]().

### Data Flow: npm Installation
```mermaid
graph TD
    User["User runs 'npm install -g @gastown/gt'"] --> NPM["NPM Registry"]
    NPM --> PostInstall["scripts/postinstall.js"]
    PostInstall --> Detect["Detect OS/Arch (process.platform/arch)"]
    Detect --> Fetch["Fetch Binary from GitHub Releases"]
    Fetch --> Chmod["Set Executable Permissions"]
    Chmod --> Symlink["Symlink 'gt' to User PATH"]
```
**Sources:** [npm-package/package.json:1-51]()

---

## 3. Docker and Containerization

Gas Town provides a `Dockerfile` and `docker-compose.yml` for users who require isolated environments or want to run Gas Town as a persistent service.

### Docker Configuration
- **`Dockerfile`**: Installs system dependencies (git, tmux, dolt) and compiles the `gt` binary [Dockerfile:3-48]().
- **`Dockerfile.e2e`**: An environment used specifically for end-to-end testing of installation and migration flows [Dockerfile.e2e:1-74]().
- **`docker-compose.yml`**: Orchestrates the Gas Town environment with persistent volumes for `agent-home` and `dolt-data` [docker-compose.yml:42-45]().
- **`docker-entrypoint.sh`**: Handles container initialization [Dockerfile:50-55]().

### Component Association (Code to Container)
The following diagram maps codebase entities to their roles within the Dockerized environment.

```mermaid
graph LR
    subgraph "DockerContainer[gastown-sandbox]"
        Binary["cmd/gt/main.go"]
        Daemon["internal/daemon/daemon.go"]
        Entry["docker-entrypoint.sh"]
    end

    subgraph "PersistentVolumes"
        TownRoot["/gt (Bind Mount)"]
        DoltData["/gt/.dolt-data (Named Volume)"]
    end

    Entry -- "Starts" --> Daemon
    Daemon -- "Monitors" --> Binary
    Binary -- "Operates on" --> TownRoot
    Binary -- "Persists to" --> DoltData
```
**Sources:** [Dockerfile:1-57](), [Dockerfile.e2e:1-74](), [docker-compose.yml:1-45]()

---

## 4. Nix and Reproducible Builds

For advanced users and CI environments, Gas Town includes a `flake.nix` and `flake.lock`. This ensures that every dependency is pinned to a specific, reproducible version.

### Nix Integration Features
- **Development Shell**: Running `nix develop` provides a shell with all prerequisites (Go, Dolt, Beads, tmux) pre-installed at the correct versions.
- **Hermetic Builds**: Nix builds the `gt` binary in a sandbox, preventing library mismatches (especially `libicu`) between build and runtime environments.
- **Update Script**: `scripts/update-nix-flake.sh` is used by maintainers to bump dependency hashes in `flake.lock`.

**Sources:** [go.mod:1-36](), [flake.nix](), [scripts/update-nix-flake.sh]()

---

## 5. Dependency Management and Verification

Gas Town has strict requirements for its peer dependencies. The release and installation process includes verification steps to ensure compatibility.

### Dependency Check Logic
The `gt doctor` system and CI workflows perform checks to verify that the environment matches the requirements.

| Dependency | Minimum Version | Reference | Purpose |
| :--- | :--- | :--- | :--- |
| **Go** | 1.25.8 | `go.mod` | Language Runtime [go.mod:3-3]() |
| **Dolt** | 2.0.7 | `CHANGELOG.md` | SQL Database Backend [CHANGELOG.md:127-127, internal/testutil/doltserver.go:23-23]() |
| **Beads** | v1.0.0 | `ci.yml` | Issue Tracking Engine [.github/workflows/ci.yml:181-181]() |
| **Node.js** | >=14.0.0 | `package.json` | npm wrapper runtime [npm-package/package.json:33-35]() |

### CI Guardrails
To prevent broken releases, the CI pipeline includes specific "Guard" jobs:
- **`check-no-replace-directives`**: Ensures `go.mod` does not contain `replace` flags, which break `go install` for end users [.github/workflows/ci.yml:15-35]().
- **`check-no-issues-jsonl`**: Ensures the legacy JSONL backend is not accidentally committed, as Dolt is now the mandatory storage engine [.github/workflows/ci.yml:39-60]().

### Distribution Flow Diagram
This diagram maps the path from source code to the various distribution artifacts.

```mermaid
graph TD
    Src["cmd/gt/main.go"] -- "make build" --> Bin["gt (Native Binary)"]
    
    Bin -- "Release Assets" --> Assets["GitHub Releases"]
    Assets -- "postinstall.js" --> NPM["@gastown/gt (npm)"]
    
    Src -- "Docker Build" --> DKR["gastown-sandbox (Docker)"]
    
    Src -- "nix build" --> NIX["Nix Store Artifact"]
```

**Sources:** [.github/workflows/ci.yml:10-61](), [internal/cmd/version.go:1-26](), [npm-package/package.json:1-12](), [internal/testutil/doltserver.go:23-23]()

---

# Page: Swarm, Federation, and Advanced Patterns

# Swarm, Federation, and Advanced Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/acp/forward_from_agent_test.go](internal/acp/forward_from_agent_test.go)
- [internal/acp/is_propulsion_trigger_test.go](internal/acp/is_propulsion_trigger_test.go)
- [internal/acp/keepalive_test.go](internal/acp/keepalive_test.go)
- [internal/acp/large_message_test.go](internal/acp/large_message_test.go)
- [internal/acp/parity_test.go](internal/acp/parity_test.go)
- [internal/acp/proxy.go](internal/acp/proxy.go)
- [internal/acp/proxy_test.go](internal/acp/proxy_test.go)
- [internal/agent/provider/acp.go](internal/agent/provider/acp.go)
- [internal/agent/provider/provider.go](internal/agent/provider/provider.go)
- [internal/agent/provider/provider_test.go](internal/agent/provider/provider_test.go)
- [internal/beads/beads_escalation.go](internal/beads/beads_escalation.go)
- [internal/beads/beads_escalation_test.go](internal/beads/beads_escalation_test.go)
- [internal/cmd/capacity_dispatch.go](internal/cmd/capacity_dispatch.go)
- [internal/cmd/capacity_dispatch_test.go](internal/cmd/capacity_dispatch_test.go)
- [internal/cmd/dolt_test_helpers_test.go](internal/cmd/dolt_test_helpers_test.go)
- [internal/cmd/escalate.go](internal/cmd/escalate.go)
- [internal/cmd/escalate_impl.go](internal/cmd/escalate_impl.go)
- [internal/cmd/escalate_test.go](internal/cmd/escalate_test.go)
- [internal/cmd/polecat_capacity.go](internal/cmd/polecat_capacity.go)
- [internal/cmd/polecat_capacity_test.go](internal/cmd/polecat_capacity_test.go)
- [internal/cmd/scheduler.go](internal/cmd/scheduler.go)
- [internal/cmd/scheduler_convoy.go](internal/cmd/scheduler_convoy.go)
- [internal/cmd/scheduler_epic.go](internal/cmd/scheduler_epic.go)
- [internal/cmd/scheduler_integration_test.go](internal/cmd/scheduler_integration_test.go)
- [internal/cmd/sling_schedule.go](internal/cmd/sling_schedule.go)
- [internal/cmd/wl.go](internal/cmd/wl.go)
- [internal/cmd/wl_browse.go](internal/cmd/wl_browse.go)
- [internal/cmd/wl_charsheet.go](internal/cmd/wl_charsheet.go)
- [internal/cmd/wl_claim.go](internal/cmd/wl_claim.go)
- [internal/cmd/wl_done.go](internal/cmd/wl_done.go)
- [internal/cmd/wl_post.go](internal/cmd/wl_post.go)
- [internal/cmd/wl_scorekeeper.go](internal/cmd/wl_scorekeeper.go)
- [internal/cmd/wl_show.go](internal/cmd/wl_show.go)
- [internal/cmd/wl_stamp.go](internal/cmd/wl_stamp.go)
- [internal/cmd/wl_stamps.go](internal/cmd/wl_stamps.go)
- [internal/doltserver/wl_charsheet.go](internal/doltserver/wl_charsheet.go)
- [internal/doltserver/wl_commons.go](internal/doltserver/wl_commons.go)
- [internal/mayor/cleanup_test.go](internal/mayor/cleanup_test.go)
- [internal/scheduler/capacity/dispatch.go](internal/scheduler/capacity/dispatch.go)
- [internal/scheduler/capacity/dispatch_test.go](internal/scheduler/capacity/dispatch_test.go)
- [internal/scheduler/capacity/pipeline.go](internal/scheduler/capacity/pipeline.go)
- [internal/scheduler/capacity/pipeline_test.go](internal/scheduler/capacity/pipeline_test.go)
- [internal/wasteland/spider.go](internal/wasteland/spider.go)
- [internal/wasteland/spider_integration_test.go](internal/wasteland/spider_integration_test.go)
- [internal/wasteland/spider_test.go](internal/wasteland/spider_test.go)
- [internal/wasteland/wasteland.go](internal/wasteland/wasteland.go)
- [internal/wasteland/wasteland_test.go](internal/wasteland/wasteland_test.go)
- [plugins/stuck-agent-dog/run.sh](plugins/stuck-agent-dog/run.sh)

</details>



This page covers advanced coordination mechanisms in Gas Town that enable multi-rig parallel execution (Swarm), cross-rig discovery (Wasteland Spider), and the capacity-aware dispatch system (Scheduler). These patterns allow a single Town to scale across dozens of Rigs while maintaining strict governance and resource limits.

## Capacity Scheduler and Dispatch System

The Capacity Scheduler is the central nervous system for deferred work execution. Unlike direct `gt sling`, which spawns polecats immediately, the scheduler queues work into "Sling Context" beads and dispatches them based on available town-wide capacity [internal/cmd/sling_schedule.go:67-69]().

### Implementation and Data Flow

The scheduler operates via a `DispatchCycle` that executes periodically (via the daemon heartbeat or `gt scheduler run`) [internal/cmd/capacity_dispatch.go:76-78](). It manages the transition of work from an enqueued state to an active polecat session.

1.  **Enqueuing**: `gt sling --schedule` (or automatic scheduling when `max_polecats > 0`) creates a `SlingContext` bead in the target rig's `.beads` directory [internal/cmd/sling_schedule.go:100-104](). This bead contains metadata for execution including formula, args, and merge strategy [internal/cmd/sling_schedule.go:153-190]().
2.  **Capacity Check**: The scheduler calls `polecatCapacitySnapshotForTown` to determine current town-wide load, accounting for active sessions, recovery-blocked polecats, and pending reservations [internal/cmd/polecat_capacity.go:143-154]().
3.  **Planning**: The `DispatchCycle` selects pending beads based on priority and rig availability [internal/cmd/capacity_dispatch.go:151-165]().
4.  **Validation**: A cross-rig prefix guard ensures a bead's ID prefix matches the target rig's registered prefix [internal/cmd/capacity_dispatch.go:166-168]().
5.  **Execution**: `dispatchSingleBead` is called for each selected context. It performs the actual `gt sling` operation [internal/cmd/capacity_dispatch.go:169-183]().
6.  **Circuit Breaking**: If a bead fails to dispatch 3 consecutive times, it is marked as circuit-broken to prevent infinite retry loops [internal/cmd/capacity_dispatch.go:72-74]().

### Scheduler Logic Diagram

This diagram bridges the CLI commands to the underlying `capacity` package entities and the `polecatCapacitySnapshot` system.

```mermaid
graph TD
    subgraph "CLI Space"
        ["gt sling --schedule"] -- "internal/cmd/sling_schedule.go" --> CMD_SCHED["scheduleBead()"]
        ["gt scheduler run"] -- "internal/cmd/capacity_dispatch.go" --> CMD_RUN["dispatchScheduledWork()"]
        ["gt scheduler status"] -- "internal/cmd/scheduler.go" --> CMD_STAT["runSchedulerStatus()"]
    end

    subgraph "Code Entity Space (internal/scheduler/capacity)"
        CTX_BEAD["SlingContextFields struct"]
        CYCLE["DispatchCycle struct"]
        STATE["capacity.State (LoadState)"]
        SNAP["polecatCapacitySnapshot struct"]
    end

    subgraph "Execution"
        POLECAT["Polecat Process (dispatchSingleBead)"]
        TMUX["tmux.NewTmux()"]
    end

    CMD_SCHED -- "CreateSlingContext()" --> CTX_BEAD
    CMD_RUN -- "Execute()" --> POLECAT
    CMD_STAT -- "polecatCapacitySnapshotForTown()" --> SNAP
    SNAP -- "listPolecatDirectoryNames()" --> TMUX
    CYCLE -- "QueryPending()" --> CTX_BEAD
    STATE -- "capacity.LoadState()" --> CMD_RUN
```

**Sources**: [internal/cmd/sling_schedule.go:67-196](), [internal/cmd/capacity_dispatch.go:1-199](), [internal/cmd/scheduler.go:27-115](), [internal/cmd/polecat_capacity.go:24-33]()

---

## Swarm: Parallel Multi-Rig Execution

Swarm patterns allow tasks to be broadcast across multiple rigs. This is primarily achieved through the scheduler dispatching to any rig with available capacity [internal/cmd/capacity_dispatch.go:147-150]().

### Rig Capacity and Admission
To prevent over-subscription, agents must acquire admission before spawning. The `acquirePolecatAdmission` function checks town-wide capacity and writes a reservation file to `.runtime/polecat-admission/` [internal/cmd/polecat_capacity.go:90-129]().

| Capacity Metric | Description |
| :--- | :--- |
| **Working** | Active polecats currently executing a bead [internal/cmd/polecat_capacity.go:26]() |
| **RecoveryBlocked** | Polecats in `recovery-needed` or `stuck` states [internal/cmd/polecat_capacity.go:27]() |
| **Reservations** | Capacity held for polecats about to start [internal/cmd/polecat_capacity.go:30]() |
| **Free** | Remaining slots based on `scheduler.max_polecats` [internal/cmd/polecat_capacity.go:31]() |

### Stuck Agent Detection (stuck-agent-dog)
The `stuck-agent-dog` plugin provides a safety net for swarm execution. it inspects tmux sessions and heartbeats to detect crashed or zombie agents [plugins/stuck-agent-dog/run.sh:1-5]().
*   **Mass Death Check**: If 3 or more agents are down, it triggers a `CRITICAL` escalation instead of attempting restarts [plugins/stuck-agent-dog/run.sh:171-177]().
*   **Zombie Recovery**: It kills tmux sessions where the process is dead but the session remains, then notifies the Witness via `gt mail` to restart the worker [plugins/stuck-agent-dog/run.sh:196-206]().

**Sources**: [internal/cmd/polecat_capacity.go:24-129](), [plugins/stuck-agent-dog/run.sh:1-206]()

---

## The Wasteland Spider: Cross-Rig Discovery

The Wasteland Spider implements a fraud detection and reputation system for federated rigs. It operates by running anomaly-detection SQL queries against the shared `wl_commons` database [internal/doltserver/wl_commons.go:20-21]().

### Detection Patterns (internal/wasteland/spider.go)
The Spider identifies suspicious behaviors in the federation:
*   **Collusion**: Detects rig pairs that disproportionately "stamp" (vouch for) each other [internal/wasteland/spider.go:31-34]().
*   **Rubber Stamping**: Identifies rigs that provide identical valence scores across many completions [internal/wasteland/spider.go:36-38]().
*   **Confidence Inflation**: Flags rigs that consistently assign maximum confidence scores [internal/wasteland/spider.go:40-42]().

### Spider Data Flow

```mermaid
graph LR
    subgraph "Dolt DB (wl_commons)"
        STAMPS[("stamps table")]
        COMPS[("completions table")]
    end

    subgraph "internal/wasteland/spider.go"
        CQ["collusionQuery()"]
        RSQ["rubberStampQuery()"]
        CIQ["confidenceInflationQuery()"]
    end

    subgraph "Output"
        FS["FraudSignal struct"]
    end

    STAMPS --> CQ
    STAMPS --> RSQ
    STAMPS --> CIQ
    CQ --> FS
    RSQ --> FS
    CIQ --> FS
```

**Sources**: [internal/doltserver/wl_commons.go:20-52](), [internal/wasteland/spider.go:31-47]()

---

## Escalation Flows

Escalation allows agents to signal that a task requires human intervention or higher-level coordination.

### The Escalation Bead
When `gt escalate` is called, it creates a specialized "Escalation Bead" [internal/cmd/escalate_impl.go:89-90](). These beads store metadata like severity, source, and fingerprint for duplicate suppression [internal/beads/beads_escalation.go:15-31]().

### Routing and Actions
Escalations are routed based on `escalation.json` configuration [internal/cmd/escalate_impl.go:56-60]().
*   **Severities**: `critical`, `high`, `medium`, `low` [internal/cmd/escalate_impl.go:45-48]().
*   **Mail Targets**: Actions prefixed with `mail:` trigger the internal `gt mail` system [internal/cmd/escalate_impl.go:133-135]().
*   **Cross-Rig Refusal**: The scheduler automatically fires a `medium` severity escalation if a cross-prefix dispatch is refused [internal/cmd/capacity_dispatch.go:64-70]().

**Sources**: [internal/cmd/escalate_impl.go:24-192](), [internal/beads/beads_escalation.go:1-166](), [internal/cmd/capacity_dispatch.go:23-70]()

---

## Federation and Reputation (HOP)

Federation is managed through the "Wasteland" system, where rigs claim work via the **Human-Optional Protocol (HOP)**.

### The Shared Wanted Board
The `wl_commons` database serves as the shared registry [internal/doltserver/wl_commons.go:20-21]().
*   **Wanted Items**: Tasks posted for the federation to claim [internal/doltserver/wl_commons.go:122-138]().
*   **Stamps**: Reputation primitives recording quality and reliability scores [internal/doltserver/wl_commons.go:102-110]().

### Federation Discovery Diagram

This diagram maps the federation concepts to the `doltserver` and `wasteland` code entities.

```mermaid
graph TD
    subgraph "Wasteland Federation (wl_commons DB)"
        WANT["WantedItem struct"]
        STAMP["StampRecord struct"]
        DB["doltserver.WLCommons"]
    end

    subgraph "Local Rig CLI"
        CLAIM["gt wl claim"] -- "internal/cmd/wl_claim.go" --> CLAIM_FN["ClaimWanted()"]
        DONE["gt wl done"] -- "internal/cmd/wl_done.go" --> DONE_FN["SubmitCompletion()"]
    end

    subgraph "Validator CLI"
        V_STAMP["gt wl stamp"] -- "internal/cmd/wl_stamp.go" --> STAMP_FN["InsertStamp()"]
    end

    CLAIM_FN -- "SQL UPDATE" --> WANT
    DONE_FN -- "SQL INSERT" --> WANT
    STAMP_FN -- "SQL INSERT" --> STAMP
    DB -- "EnsureDB()" --> WANT
```

**Sources**: [internal/doltserver/wl_commons.go:20-138](), [internal/cmd/wl_stamp.go:1-46]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.beads/backup/backup_state.json](.beads/backup/backup_state.json)
- [.beads/backup/comments.jsonl](.beads/backup/comments.jsonl)
- [.beads/backup/config.jsonl](.beads/backup/config.jsonl)
- [.beads/backup/dependencies.jsonl](.beads/backup/dependencies.jsonl)
- [.beads/backup/events.jsonl](.beads/backup/events.jsonl)
- [.beads/backup/issues.jsonl](.beads/backup/issues.jsonl)
- [.beads/backup/labels.jsonl](.beads/backup/labels.jsonl)
- [docs/CLEANUP.md](docs/CLEANUP.md)
- [docs/concepts/polecat-lifecycle.md](docs/concepts/polecat-lifecycle.md)
- [docs/design/persistent-polecat-pool.md](docs/design/persistent-polecat-pool.md)
- [docs/design/polecat-lifecycle-patrol.md](docs/design/polecat-lifecycle-patrol.md)
- [docs/examples/hanoi-demo.md](docs/examples/hanoi-demo.md)
- [docs/glossary.md](docs/glossary.md)
- [docs/guides/local-rig-bootstrap.md](docs/guides/local-rig-bootstrap.md)
- [internal/beads/beads.go](internal/beads/beads.go)
- [internal/beads/beads_agent.go](internal/beads/beads_agent.go)
- [internal/beads/beads_test.go](internal/beads/beads_test.go)
- [internal/cmd/deacon.go](internal/cmd/deacon.go)
- [internal/cmd/polecat_spawn.go](internal/cmd/polecat_spawn.go)
- [internal/cmd/rig.go](internal/cmd/rig.go)
- [internal/cmd/rig_test.go](internal/cmd/rig_test.go)
- [internal/cmd/sling.go](internal/cmd/sling.go)
- [internal/cmd/sling_batch.go](internal/cmd/sling_batch.go)
- [internal/cmd/sling_dispatch.go](internal/cmd/sling_dispatch.go)
- [internal/cmd/sling_formula.go](internal/cmd/sling_formula.go)
- [internal/cmd/sling_helpers.go](internal/cmd/sling_helpers.go)
- [internal/cmd/sling_helpers_test.go](internal/cmd/sling_helpers_test.go)
- [internal/cmd/sling_target.go](internal/cmd/sling_target.go)
- [internal/cmd/sling_test.go](internal/cmd/sling_test.go)
- [internal/crew/manager.go](internal/crew/manager.go)
- [internal/daemon/daemon.go](internal/daemon/daemon.go)
- [internal/daemon/lifecycle.go](internal/daemon/lifecycle.go)
- [internal/daemon/polecat_health_test.go](internal/daemon/polecat_health_test.go)
- [internal/deacon/manager.go](internal/deacon/manager.go)
- [internal/deacon/manager_test.go](internal/deacon/manager_test.go)
- [internal/doctor/bare_repo_exists_check_test.go](internal/doctor/bare_repo_exists_check_test.go)
- [internal/doctor/rig_check.go](internal/doctor/rig_check.go)
- [internal/doctor/rig_check_test.go](internal/doctor/rig_check_test.go)
- [internal/polecat/manager.go](internal/polecat/manager.go)
- [internal/polecat/manager_test.go](internal/polecat/manager_test.go)
- [internal/polecat/session_manager.go](internal/polecat/session_manager.go)
- [internal/polecat/session_manager_test.go](internal/polecat/session_manager_test.go)
- [internal/refinery/manager.go](internal/refinery/manager.go)
- [internal/rig/manager.go](internal/rig/manager.go)
- [internal/rig/manager_test.go](internal/rig/manager_test.go)
- [internal/rig/types.go](internal/rig/types.go)
- [internal/rig/types_test.go](internal/rig/types_test.go)
- [internal/tmux/tmux.go](internal/tmux/tmux.go)
- [internal/tmux/tmux_test.go](internal/tmux/tmux_test.go)
- [internal/util/url.go](internal/util/url.go)
- [internal/util/url_test.go](internal/util/url_test.go)
- [internal/witness/manager.go](internal/witness/manager.go)
- [plugins/dolt-snapshots/.gitignore](plugins/dolt-snapshots/.gitignore)
- [plugins/dolt-snapshots/go.mod](plugins/dolt-snapshots/go.mod)
- [plugins/dolt-snapshots/go.sum](plugins/dolt-snapshots/go.sum)
- [plugins/dolt-snapshots/main.go](plugins/dolt-snapshots/main.go)
- [plugins/dolt-snapshots/main_test.go](plugins/dolt-snapshots/main_test.go)
- [scripts/bootstrap-local-rig.sh](scripts/bootstrap-local-rig.sh)

</details>



This page defines the technical terms, jargon, and domain concepts specific to the Gas Town codebase. It serves as a bridge between the "Natural Language Space" used in high-level documentation and the "Code Entity Space" where these concepts are implemented.

## Core Domain Entities

The following terms represent the primary data and structural entities within the Gas Town ecosystem.

| Term | Definition | Implementation / Code Pointers |
|:---|:---|:---|
| **Town** | The root workspace containing all rigs, configurations, and the shared repository. | Defined by `TownConfig` struct in [internal/config/types.go:17-24](). |
| **Rig** | A project-specific subdirectory within a Town that has its own agents and configuration. | Represented by the `Rig` struct in [internal/rig/types.go:33-47]() and managed by `Manager` in [internal/rig/manager.go:125-138](). |
| **Bead** | A unit of work (issue, task, or agent record) stored in the Dolt-backed database. | Represented by the `Issue` struct in [internal/beads/beads.go:177-203](). |
| **Wisp** | An ephemeral bead, usually representing a single step or instance of a Formula. | Identified by `-wisp-` in the ID and collected via `collectExistingMolecules` in [internal/cmd/sling_helpers.go:197-206](). |
| **Molecule** | A structured multi-step workflow or a collection of related wisps. | Managed via `AgentFields` and `Molecule` logic in [internal/beads/beads_agent.go:38-59](). |
| **Formula** | A template (TOML/YAML) defining the steps an agent should take for a specific task. | Handled by the `formula` package and instantiated during sling in [internal/cmd/sling_helpers.go:23](). |
| **Convoy** | A logical grouping of beads for batch tracking and dashboard visibility. | Managed by the `ConvoyManager` in the daemon in [internal/daemon/daemon.go:60](). |
| **Hook** | The "active" slot on an agent where a bead is attached for processing. | Represented by the `HookBead` field in the `Issue` struct in [internal/beads/beads.go:201](). |

### Entity Relationship Diagram
This diagram illustrates how high-level concepts map to specific Go structs and file locations.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Town"]
        B["Rig"]
        C["Bead"]
        D["Formula"]
        E["Wisp"]
    end

    subgraph "Code Entity Space"
        A1["config.TownConfig"]
        B1["rig.Rig"]
        C1["beads.Issue"]
        D1["formula.Formula"]
        E1["beads.Issue (Ephemeral: true)"]
    end

    A -- "implements" --> A1
    B -- "implements" --> B1
    C -- "implements" --> C1
    D -- "implements" --> D1
    E -- "implements" --> E1
```
**Sources:** [internal/config/types.go:17-24](), [internal/beads/beads.go:177-203](), [internal/cmd/sling_helpers.go:197-206](), [internal/beads/beads_agent.go:38-59]()

---

## Agent Roles

Agents are specialized processes (usually LLMs like Claude) running within `tmux` sessions.

### Infrastructure Agents
*   **Mayor:** The global coordinator for the town. It handles top-level routing and cross-rig operations. [internal/mayor/manager.go:22-30]().
*   **Deacon:** The town-level watchdog. It monitors the health of all rigs and handles infrastructure "Dogs". [internal/deacon/manager.go:25-35]().
*   **Daemon:** The background process that ensures infrastructure agents are running and manages the heartbeat loop. [internal/daemon/daemon.go:48-52]().

### Per-Rig Agents
*   **Witness:** The lifecycle manager for a specific rig. It monitors polecat health and manages the work queue. [internal/witness/manager.go:34-36]().
*   **Refinery:** The merge queue processor. It handles the integration of completed work into the main branch. [internal/refinery/manager.go:38-42]().
*   **Polecat:** An ephemeral worker agent spawned to handle a specific bead. Managed by the `polecat.Manager` in [internal/polecat/manager.go:141-148]().
*   **Crew:** A persistent worker agent, often used for human-agent collaboration. [internal/crew/manager.go:25-35]().
*   **Dog:** A specialized helper agent (e.g., `doctor_dog`, `reaper`) dispatched by the Deacon for maintenance tasks. [internal/daemon/daemon.go:65-68]().

### Agent Execution Flow
This diagram maps the conceptual "Agent Lifecycle" to the `tmux` and `session` packages.

```mermaid
graph LR
    subgraph "Lifecycle State (agent_state)"
        S1["spawning"]
        S2["working"]
        S3["done"]
        S4["stuck"]
        S5["nuked"]
    end

    subgraph "Code Execution"
        E1["polecat.Manager.Spawn()"]
        E2["tmux.Tmux.CreateSession()"]
        E3["beads.Beads.CreateAgentBead()"]
        E4["cmd.runSling()"]
    end

    S1 --> E1
    E1 --> E2
    E2 --> E3
    S2 --> E4

    E3 -- "updates" --> S1
    E4 -- "transitions" --> S2
```
**Sources:** [internal/beads/beads_agent.go:38-59](), [internal/polecat/manager.go:141-148](), [internal/cmd/sling.go:109-110](), [internal/beads/beads.go:200-203]()

---

## Operational Concepts

### Slinging
The act of assigning a bead to an agent. This involves attaching the bead to the agent's "hook", injecting environment variables into the `tmux` session, and "nudging" the agent to start work.
*   **Command:** `gt sling` defined in [internal/cmd/sling.go:25-110]().
*   **Logic:** `runSling` handles target resolution, formula cooking, and polecat spawning [internal/cmd/sling.go:109-110]().
*   **Propulsion Principle:** If it's on your hook, YOU RUN IT [internal/cmd/sling.go:99]().

### ZFC (Zero-File Consistency)
A design philosophy where the system avoids maintaining its own state files for agent status. Instead, it queries the "Ground Truth" of the environment:
*   **Session State:** Queried via `tmux` health checks and `EnvAgentReady` environment variables [internal/tmux/tmux.go:192-196]().
*   **Agent State:** Agents self-report status in the `AgentState` field of their agent bead [internal/beads/beads.go:202]().
*   **Discovery:** Rigs are discovered by scanning the filesystem and reading `rigs.json` [internal/rig/manager.go:142-159]().

### The "Done" Pipeline
The sequence of events when an agent completes a task, typically triggered by `gt done`.
1.  **Git Validation:** Checks for uncommitted work or unpushed changes [internal/polecat/manager.go:115-124]().
2.  **Submission:** The branch is submitted to the **Merge Queue** (MR bead creation) via the Refinery.
3.  **Metadata:** Completion metadata is written to the agent bead [internal/beads/beads_agent.go:50-59]().
4.  **Cleanup:** The Witness or Deacon monitors for completion and triggers a `nuke` to clean up the ephemeral worktree.

### Mail System
The inter-agent communication layer. Messages are stored as beads and routed to agent inboxes.
*   **Addressing:** Supports identities, groups, and queues (e.g., `queue:name`) [.beads/backup/issues.jsonl:2]().
*   **Delivery:** Messages can be claimed by workers from a shared queue location [.beads/backup/issues.jsonl:2]().

### Dolt & Beads Storage
Gas Town uses **Dolt** (a Git-like SQL database) to store beads.
*   **Backup:** JSONL files in `.beads/backup/` serve as a git-friendly audit trail [.beads/backup/backup_state.json:1-13]().
*   **Routing:** `routes.jsonl` defines which rig owns which bead prefix; resolved in [internal/cmd/sling_helpers.go:32-44]().
*   **Optimistic Locking:** Dolt operations include retry logic with exponential backoff for transient write conflicts (e.g., `doltMaxRetries`) [internal/polecat/manager.go:37-41]().
*   **Capability Probing:** The system probes the `bd` binary for features like `--allow-stale` in [internal/beads/beads.go:56-104]().

**Sources:** [internal/cmd/sling.go:25-110](), [internal/beads/beads.go:1-32](), [internal/beads/beads_agent.go:38-59](), [internal/polecat/manager.go:37-86](), [internal/cmd/sling_helpers.go:32-63](), [internal/tmux/tmux.go:1-203]()