<!-- source: DeepWiki mcp.deepwiki.com · repo gastownhall/beads · page 9 Glossary · fetched 2026-11-13 -->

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