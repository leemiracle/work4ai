<!-- source: DeepWiki mcp.deepwiki.com · repo Gentleman-Programming/engram · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/ci-scanner.sh](.github/scripts/ci-scanner.sh)
- [README.md](README.md)
- [cmd/engram/cloud.go](cmd/engram/cloud.go)
- [cmd/engram/main.go](cmd/engram/main.go)
- [cmd/engram/main_extra_test.go](cmd/engram/main_extra_test.go)
- [cmd/engram/main_test.go](cmd/engram/main_test.go)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- [docs/CODEBASE-GUIDE.md](docs/CODEBASE-GUIDE.md)
- [docs/codebase/reference-map.md](docs/codebase/reference-map.md)
- [docs/codebase/repository-map.md](docs/codebase/repository-map.md)

</details>



## Purpose and Scope

Engram is a local-first persistent memory system for AI coding agents. This parent page introduces its purpose, agent-agnostic interfaces, local storage, and optional sync; the child pages cover the details. [README.md:10-10](), [docs/CODEBASE-GUIDE.md:7-7]()

For the value proposition and session continuity, see [What is Engram?](#1.1). To install Engram and try a first save-and-search cycle, see [Quick Start Guide](#1.2). For the system flow from agents through the binary to storage and sync, see [Architecture Overview](#1.3).

**Sources:** [README.md:10-10](), [docs/CODEBASE-GUIDE.md:7-7]()

---

## What is Engram?

Engram gives coding agents a way to save and retrieve project memory instead of relying only on information in the current session. Its documented model centers on agent-selected memories: agents call `mem_save` after significant work, and Engram persists those memories for later retrieval. [README.md:42-46](), [docs/ARCHITECTURE.md:26-38]()

Engram is designed to work across agent platforms. Integrations can connect through MCP, HTTP, or host-specific plugins; the agent-facing tools and core memory behavior are provided by the Engram runtime rather than requiring each agent to own a separate memory store. [README.md:70-87](), [docs/CODEBASE-GUIDE.md:15-23](), [docs/CODEBASE-GUIDE.md:41-43]()

**Sources:** [README.md:42-46](), [README.md:70-87](), [docs/ARCHITECTURE.md:26-38](), [docs/CODEBASE-GUIDE.md:15-23](), [docs/CODEBASE-GUIDE.md:41-43]()

---

## System Architecture

The `engram` binary brings together user-facing interfaces and the local runtime. CLI commands, the MCP server, the local JSON API, and the terminal UI connect to `internal/store`, which owns local persistence; optional sync components extend that local system for collaboration. [cmd/engram/main.go:1-11](), [docs/CODEBASE-GUIDE.md:17-38]()

**Diagram: Agent and Interface Paths to Local Storage**

```mermaid
flowchart LR
    Agent["AI coding agent"]
    Plugin["Agent plugin"]
    MCP["internal/mcp"]
    API["internal/server"]
    CLI["cmd/engram CLI"]
    TUI["internal/tui"]
    Store["internal/store"]
    SQLite["SQLite + FTS5"]

    Agent --> Plugin
    Agent -->|"MCP stdio"| MCP
    Plugin -->|"local API"| API
    CLI --> Store
    MCP --> Store
    API --> Store
    TUI --> Store
    Store --> SQLite
```

Sources: [docs/CODEBASE-GUIDE.md:15-28](), [docs/CODEBASE-GUIDE.md:41-43](), [cmd/engram/main.go:1-11]()

### Core Components

| Area | Code entities | Role |
|---|---|---|
| Runtime and commands | `cmd/engram` | CLI entry point and composition of runtime components. [docs/CODEBASE-GUIDE.md:17-23]() |
| Agent interface | `internal/mcp` | Exposes `mem_*` tools to MCP clients. [docs/CODEBASE-GUIDE.md:20-21]() |
| Local API | `internal/server` | Provides the local JSON API. [docs/CODEBASE-GUIDE.md:20-22]() |
| Local persistence | `internal/store` | SQLite-backed memory data, including sessions, observations, prompts, relations, and sync mutations. [docs/CODEBASE-GUIDE.md:25-28]() |
| Git-friendly sync | `internal/sync` | Handles chunk-oriented sync and transport. [docs/CODEBASE-GUIDE.md:29-30]() |
| Cloud sync | `internal/cloud/autosync`, `internal/cloud/remote` | Coordinates optional background push/pull and remote transport. [docs/CODEBASE-GUIDE.md:29-38]() |
| Cloud runtime | `internal/cloud/cloudserver`, `internal/cloud/cloudstore` | Provides cloud HTTP services and PostgreSQL persistence. [docs/CODEBASE-GUIDE.md:33-38]() |

Sources: [docs/CODEBASE-GUIDE.md:17-38]()

**Diagram: Memory Concepts Mapped to Code Entities**

```mermaid
flowchart LR
    Work["Coding work"]
    Session["sessions"]
    Memory["observations"]
    Prompt["prompts"]
    Search["FTS5"]
    Store["internal/store"]
    DB["SQLite"]

    Work -->|"grouped as"| Session
    Work -->|"captured as"| Memory
    Work -->|"may include"| Prompt
    Session --> Store
    Memory --> Store
    Prompt --> Store
    Store --> DB
    Memory --> Search
```

Sources: [docs/CODEBASE-GUIDE.md:25-28](), [docs/ARCHITECTURE.md:26-38]()

---

## Data Model and Storage

The local store is the foundation of Engram’s memory system. Its core data includes sessions, observations, prompts, relations, and sync mutations; SQLite and FTS5 support local persistence and search. [docs/CODEBASE-GUIDE.md:25-28](), [docs/CODEBASE-GUIDE.md:41-43]()

Agents can use the MCP tools to capture and retrieve memory. The architecture documentation describes a progressive retrieval flow: search for compact results, inspect surrounding session events with `mem_timeline`, then fetch full observation content with `mem_get_observation` when needed. [docs/ARCHITECTURE.md:66-68](), [docs/ARCHITECTURE.md:72-80]()

For the entities and their relationships, see [Sessions and Observations](#2.1); for retrieval behavior, see [Progressive Disclosure Pattern](#2.3). The store implementation and schema are covered in [Store Module (SQLite + FTS5)](#5.1) and [Data Model and Schema](#5.5).

**Sources:** [docs/CODEBASE-GUIDE.md:25-28](), [docs/CODEBASE-GUIDE.md:41-43](), [docs/ARCHITECTURE.md:66-80]()

---

## Sync and Collaboration

Local SQLite is the source of truth; cloud is described as optional replication and shared access rather than the owner of local data. Engram provides both Git-friendly chunk sync and cloud sync, with cloud autosync coordinating background push and pull through remote transport. [docs/CODEBASE-GUIDE.md:29-43]()

**Diagram: Local Data and Optional Sync Paths**

```mermaid
flowchart LR
    Store["internal/store"]
    SQLite["SQLite"]
    GitSync["internal/sync"]
    Autosync["internal/cloud/autosync"]
    Remote["internal/cloud/remote"]
    CloudServer["internal/cloud/cloudserver"]
    CloudStore["internal/cloud/cloudstore"]
    Postgres["PostgreSQL"]

    Store --> SQLite
    SQLite --> GitSync
    SQLite --> Autosync
    Autosync --> Remote
    Remote -->|"HTTP"| CloudServer
    CloudServer --> CloudStore
    CloudStore --> Postgres
```

Sources: [docs/CODEBASE-GUIDE.md:25-38](), [docs/CODEBASE-GUIDE.md:41-43]()

For implementation details, see [Git Sync (Local Collaboration)](#5.2) and [Cloud Sync (Mutation-Based)](#5.3). For deployment and cloud services, see [Engram Cloud](#6).

**Sources:** [docs/CODEBASE-GUIDE.md:29-43]()

---

## Next Steps

- **[What is Engram?](#1.1)** — Explore the core value proposition and persistent memory model.
- **[Quick Start Guide](#1.2)** — Install Engram, configure an agent, and try memory capture and retrieval.
- **[Architecture Overview](#1.3)** — Follow the high-level flow from agent interfaces to local storage and sync.

**Sources:** [README.md:10-10](), [docs/CODEBASE-GUIDE.md:45-57]()

---

