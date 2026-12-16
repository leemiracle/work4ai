<!-- source: DeepWiki mcp.deepwiki.com · repo gastownhall/beads · page 2 Architecture · fetched 2026-11-13 -->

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

