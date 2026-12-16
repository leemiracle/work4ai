<!-- source: DeepWiki mcp.deepwiki.com · repo gastownhall/gastown · page 1 Gas Town Overview · fetched 2026-11-19 -->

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

