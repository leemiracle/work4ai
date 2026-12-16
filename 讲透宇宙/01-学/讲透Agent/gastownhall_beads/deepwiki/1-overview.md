<!-- source: DeepWiki mcp.deepwiki.com · repo gastownhall/beads · page 1 Overview · fetched 2026-11-13 -->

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

