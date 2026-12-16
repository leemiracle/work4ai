<!-- source: DeepWiki mcp.deepwiki.com · repo Gentleman-Programming/engram · page 5 Internal Architecture · fetched 2026-11-19 -->

# Internal Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DOCS.md](DOCS.md)
- [internal/mcp/mcp.go](internal/mcp/mcp.go)
- [internal/mcp/mcp_test.go](internal/mcp/mcp_test.go)
- [internal/server/server.go](internal/server/server.go)
- [internal/server/server_e2e_test.go](internal/server/server_e2e_test.go)
- [internal/server/server_test.go](internal/server/server_test.go)
- [internal/store/store.go](internal/store/store.go)
- [internal/store/store_test.go](internal/store/store_test.go)

</details>



## Purpose and Scope

This page provides a high-level map of Engram’s internal components and how they relate. It is a parent page: subsystem details belong in the linked child pages.

Engram’s `internal/store` package describes itself as the persistent memory engine used by the HTTP server, MCP server, CLI, and plugins. The HTTP and MCP packages expose different client interfaces over that shared store, while sync and lifecycle concerns connect the local engine to other processes and remote services. [internal/store/store.go:1-6]()

For user-facing interfaces and commands, see [User Interfaces](#3). For agent integrations, see [Agent Integration](#4). For implementation details, see [Store Module (SQLite + FTS5)](#5.1), [Git Sync (Local Collaboration)](#5.2), [Cloud Sync (Mutation-Based)](#5.3), [TUI Implementation](#5.4), [Data Model and Schema](#5.5), [Conflict Detection and LLM Integration](#5.6), and [Daemon and Server Lifecycle](#5.7). [DOCS.md:29-45]()

Sources: [internal/store/store.go:1-6](), [DOCS.md:29-45]()

---

## Component Architecture

Engram’s internal architecture centers on the store and the interfaces that use it. The MCP package provides an MCP server, and the HTTP server package provides an HTTP API; the HTTP server also exposes integration points for sync status and semantic conflict scanning. [internal/mcp/mcp.go:1-5](), [internal/server/server.go:1-5](), [internal/server/server.go:46-77]()

### Core Package Structure

**Diagram: Client Interfaces and Store Integration**

```mermaid
graph TB
    Agent["Natural language: agent memory request"]
    MCP["internal/mcp/mcp.go"]
    HTTPClient["Natural language: plugin or HTTP client request"]
    Server["internal/server/server.go"]
    CLI["cmd/engram: CLI"]
    TUI["internal/tui: TUI"]
    Store["internal/store/store.go: Store"]
    Sync["Git sync and cloud sync"]
    Daemon["Daemon and server lifecycle"]

    Agent --> MCP
    HTTPClient --> Server
    MCP --> Store
    Server --> Store
    CLI --> Store
    TUI --> Store
    Store --> Sync
    Daemon --> Server
```

Sources: [internal/store/store.go:1-6](), [internal/mcp/mcp.go:1-5](), [internal/server/server.go:1-5](), [internal/server/server.go:46-77]()

The store is the shared persistence boundary named by the package documentation. The server accepts a `*store.Store`, records its instance identity, and can be configured with sync-status and semantic-runner providers. The latter are injected to avoid a direct dependency from `internal/server` on the LLM package. [internal/store/store.go:1-6](), [internal/server/server.go:70-77](), [internal/server/server.go:79-123]()

| Architecture concern | Code entity | Role at this level |
|---|---|---|
| Persistent memory | `internal/store` | Shared memory engine used by other interfaces. [internal/store/store.go:1-6]() |
| Agent-facing protocol | `internal/mcp` | Exposes memory tools through MCP stdio. [internal/mcp/mcp.go:1-5]() |
| HTTP interface | `internal/server` | Provides the JSON HTTP API and receives the store dependency. [internal/server/server.go:1-5](), [internal/server/server.go:79-123]() |
| Sync status | `SyncStatusProvider` | Lets the HTTP server surface sync status without importing the autosync implementation directly. [internal/server/server.go:46-68]() |
| Semantic conflict integration | `SemanticRunnerFactory`, `SemanticPromptBuilder` | Inject semantic-scan dependencies into the server. [internal/server/server.go:70-77]() |
| Process lifecycle | Daemon and server lifecycle | Covered in [Daemon and Server Lifecycle](#5.7). [DOCS.md:25-27]() |

Sources: [internal/store/store.go:1-6](), [internal/mcp/mcp.go:1-5](), [internal/server/server.go:1-5](), [internal/server/server.go:46-77](), [internal/server/server.go:79-123](), [DOCS.md:25-27]()

---

## Store Engine Architecture

The store package identifies itself as Engram’s persistent memory engine and states that the HTTP server, MCP server, CLI, and plugins use it. Its public operations and persistence details are covered in [Store Module (SQLite + FTS5)](#5.1); complete schema and migration details are covered in [Data Model and Schema](#5.5). [internal/store/store.go:1-6]()

The surrounding interfaces depend on the store rather than defining separate memory engines: the MCP package imports `internal/store`, and `server.New` receives a `*store.Store`. [internal/mcp/mcp.go:31-38](), [internal/server/server.go:114-123]()

Sources: [internal/store/store.go:1-6](), [internal/mcp/mcp.go:31-38](), [internal/server/server.go:114-123]()

### Natural Language Requests and Code Entities

This map connects common system responsibilities to identifiers that can be searched in the codebase. It is a navigation aid, not a complete call graph.

**Diagram: Agent Memory Request to Store Entry Points**

```mermaid
flowchart LR
    Save["Natural language: save a memory"]
    Search["Natural language: search memory"]
    MCP["internal/mcp/mcp.go"]
    SaveTool["mem_save"]
    SearchTool["mem_search"]
    Store["internal/store/store.go: Store"]
    HTTP["internal/server/server.go: Server"]
    Routes["Server.routes"]
    Persist["SQLite-backed store operations"]

    Save --> MCP
    Search --> MCP
    MCP --> SaveTool
    MCP --> SearchTool
    SaveTool --> Store
    SearchTool --> Store
    HTTP --> Routes
    Routes --> Store
    Store --> Persist
```

Sources: [internal/mcp/mcp.go:1-5](), [internal/mcp/mcp.go:31-38](), [internal/server/server.go:1-5](), [internal/server/server.go:79-123]()

### Data Hygiene and Upserts

Deduplication, topic-key behavior, revision tracking, and related memory hygiene belong to the store implementation. See [Store Module (SQLite + FTS5)](#5.1) for those mechanisms and [Data Model and Schema](#5.5) for the schema that supports them. [internal/store/store.go:1-6]()

Sources: [internal/store/store.go:1-6]()

---

## Sync Systems

Engram documents separate Git-based and cloud-based sync paths. The cloud autosync manager can be connected to the HTTP server through `SyncStatusProvider`, which lets the server report status without importing the manager directly. The protocol and persistence details are covered in [Git Sync (Local Collaboration)](#5.2) and [Cloud Sync (Mutation-Based)](#5.3). [internal/server/server.go:46-68]()

**Diagram: Sync Responsibilities and Server Status Boundary**

```mermaid
flowchart LR
    Store["internal/store/store.go: Store"]
    Git["Git sync: local collaboration"]
    Cloud["Cloud sync: mutation-based"]
    Manager["autosync.Manager"]
    Provider["server.SyncStatusProvider"]
    Server["internal/server/server.go: Server"]
    Status["HTTP sync status"]

    Store --> Git
    Store --> Cloud
    Cloud --> Manager
    Manager --> Provider
    Provider --> Server
    Server --> Status
```

Sources: [internal/store/store.go:1-6](), [internal/server/server.go:46-68]()

### Git Sync: Local Collaboration

Git sync is a distinct local-collaboration subsystem. Its chunk export/import flow and repository workflow are detailed in [Git Sync (Local Collaboration)](#5.2). [internal/store/store.go:1-6]()

Sources: [internal/store/store.go:1-6]()

### Cloud Sync: Mutation-Based

Cloud sync is represented at the HTTP boundary by the `SyncStatusProvider` interface and `SyncStatus` response shape. The mutation journal, autosync manager, transport, and push/pull behavior are covered in [Cloud Sync (Mutation-Based)](#5.3). [internal/server/server.go:46-68]()

Sources: [internal/server/server.go:46-68]()

---

## Conflict Detection and LLM Integration

The HTTP server defines injection points for semantic conflict scanning: `SemanticRunnerFactory` resolves a store-level semantic runner, and `SemanticPromptBuilder` constructs prompts for observation pairs. This keeps the server package from importing the LLM implementation directly. The detection pipeline and judging behavior are detailed in [Conflict Detection and LLM Integration](#5.6). [internal/server/server.go:70-77]()

Sources: [internal/server/server.go:70-77]()

---

## TUI Implementation

The TUI is a separate interface surface in Engram’s documentation. Its Bubbletea model, update loop, view rendering, screen routing, and pagination details belong in [TUI Implementation](#5.4). [DOCS.md:25-27]()

Sources: [DOCS.md:25-27]()

---

## Data Model and Schema

The store is the persistence engine for Engram’s memory system. This page keeps the data model at a high level; the complete schema, migrations, and compatibility details belong in [Data Model and Schema](#5.5). [internal/store/store.go:1-6]()

Sources: [internal/store/store.go:1-6]()

---

## Daemon and Server Lifecycle

The HTTP `Server` owns an `http.Server`, a listener, and lifecycle-related state. It also supports configuration for daemon identity, session-owned authentication, listener readiness, and callbacks after successful local writes. These are server integration points; startup, ownership, probing, and shutdown flows are covered in [Daemon and Server Lifecycle](#5.7). [internal/server/server.go:79-112](), [internal/server/server.go:126-155]()

Sources: [internal/server/server.go:79-112](), [internal/server/server.go:126-155]()

---

