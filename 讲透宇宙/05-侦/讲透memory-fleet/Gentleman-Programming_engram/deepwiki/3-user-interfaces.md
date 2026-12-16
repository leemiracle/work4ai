<!-- source: DeepWiki mcp.deepwiki.com · repo Gentleman-Programming/engram · page 3 User Interfaces · fetched 2026-11-19 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cmd/engram/cloud.go](cmd/engram/cloud.go)
- [cmd/engram/main.go](cmd/engram/main.go)
- [cmd/engram/main_extra_test.go](cmd/engram/main_extra_test.go)
- [cmd/engram/main_test.go](cmd/engram/main_test.go)
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)

</details>



Engram exposes five distinct interfaces to the same underlying memory system: a **Command Line Interface** for scripting and manual operations, an **MCP Server** for AI agent integration, an **HTTP API** for plugins and programmatic access, a **Terminal User Interface** for interactive browsing, and an **Obsidian Integration** for knowledge graph visualization. All interfaces read and write to the same SQLite database via the shared `store.Store` engine [cmd/engram/main.go:44]().

This page provides an overview of each interface and their relationships. For detailed documentation of specific commands, tools, endpoints, or screens, see the child pages.

---

## Architecture Overview

All interfaces (except the Obsidian plugin itself) are exposed by the same Go binary. The command dispatcher in `cmd/engram/main.go` routes to the appropriate handler based on the first argument [cmd/engram/main.go:1-12]().

### Interface Routing and Core Binding Architecture

```mermaid
graph TB
    CLI["cmd/engram/main.go"] -->|"dispatches"| HandlerCLI["CLI Handlers"]
    CLI -->|"serve"| ServerHTTP["server.Server<br/>internal/server/server.go"]
    CLI -->|"mcp"| ServerMCP["mcp.Server<br/>internal/mcp/"]
    CLI -->|"tui"| ModelTUI["tui.Model<br/>internal/tui/model.go"]
    CLI -->|"obsidian"| ExporterObsidian["obsidian.Exporter<br/>internal/obsidian/"]

    ServerHTTP --> EngineStore["store.Store<br/>internal/store/"]
    ServerMCP --> EngineStore
    ModelTUI --> EngineStore
    ExporterObsidian --> EngineStore
    EngineStore --> SQLiteDB[("engram.db<br/>SQLite + FTS5")]
```

Sources: [cmd/engram/main.go:1-150](), [internal/server/server.go:1-50]()

| Interface | Entrypoint | Runtime Model | Primary Use Case |
|-----------|-----------|---------------|------------------|
| **CLI** | `engram <cmd>` | Single execution | Scripting, manual operations, one-off queries |
| **HTTP** | `engram serve` | Long-lived (Port 7437) | Plugin integration, session tracking, webhooks |
| **MCP** | `engram mcp` | Long-lived stdio | AI agent communication (Claude Code, Cursor, etc.) |
| **TUI** | `engram tui` | Interactive session | Human browsing, exploration, debugging |
| **Obsidian** | `engram obsidian` | Watcher or Export | Knowledge graph visualization and second brain |

---

## Command Line Interface (CLI)

The CLI provides direct access to memory operations via terminal commands. `cmd/engram/main.go` dispatches to commands like `search`, `save`, `timeline`, `context`, `stats`, `export`, and `import` [cmd/engram/main.go:5-10](). It also manages the `setup` command for installing agent-specific plugins [cmd/engram/main.go:43]() and the `cloud` subcommand tree for mutation-based sync.

For details, see [Command Line Interface (CLI)](#3.1).

Sources: [cmd/engram/main.go:3-118]()

---

## MCP Server (Agent Interface)

The MCP server exposes memory tools to AI coding agents via stdio transport [cmd/engram/main.go:6](). It implements the Model Context Protocol, allowing agents to perform semantic searches, save observations, and manage session context. The server can be configured with specific tool profiles to restrict available capabilities [cmd/engram/main.go:75-78]().

For details, see [MCP Server (Agent Interface)](#3.2).

Sources: [cmd/engram/main.go:69-78]()

---

## HTTP API Reference

The HTTP server provides a RESTful interface for the local runtime [cmd/engram/main.go:5](). It includes endpoints for session management, observation CRUD, and system stats. It supports optional Bearer-token authentication and serves as the backend for the Cloud dashboard when running in cloud mode.

### HTTP API Routing to Store Implementation

```mermaid
graph LR
    subgraph "HTTP Routing"
        RouteSessions["POST /sessions<br/>internal/server/server.go"]
        RouteObs["POST /observations<br/>internal/server/server.go"]
        RouteSearch["GET /search<br/>internal/server/server.go"]
    end

    subgraph "Store Layer"
        MethodCreateSession["CreateSession()<br/>internal/store/store.go"]
        MethodAddObservation["AddObservation()<br/>internal/store/store.go"]
        MethodSearch["Search()<br/>internal/store/store.go"]
    end

    RouteSessions --> MethodCreateSession
    RouteObs --> MethodAddObservation
    RouteSearch --> MethodSearch
```

Sources: [cmd/engram/main.go:39-45](), [internal/server/server.go:1-100]()

For details, see [HTTP API Reference](#3.3).

Sources: [cmd/engram/main.go:39-45](), [cmd/engram/main.go:65-67]()

---

## Terminal User Interface (TUI)

The TUI is a keyboard-driven interface built with the `bubbletea` framework [internal/tui/model.go:1](). It features a central view router for navigating between the Dashboard, Search Results, Observation Details, and Session Browsing.

- **Navigation**: Uses Vim-style `j/k` keys for navigation. Global quit is mapped to `ctrl+c`.
- **Dashboard**: Displays high-level stats including total sessions, observations, and project lists.
- **Styles**: Uses a color palette defined in `internal/tui/styles.go` [internal/tui/styles.go:5-21]().
- **Screens**: Includes specialized screens for cloud configuration, status, and enrollment.

For details, see [Terminal User Interface (TUI)](#3.4).

Sources: [cmd/engram/main.go:47](), [internal/tui/model.go:1-50]()

---

## Obsidian Integration

The Obsidian integration allows users to visualize their Engram memories as a knowledge graph. It supports two modes:
1. **Export**: One-time generation of Markdown files from the SQLite store via `newObsidianExporter` [cmd/engram/main.go:40]().
2. **Watcher**: Real-time sync that updates an Obsidian vault as new memories are saved via the obsidian internal package [cmd/engram/main.go:40]().

The integration leverages an exporter to transform relational data into linked Markdown files suitable for Obsidian's graph view.

For details, see [Obsidian Integration](#3.5).

Sources: [cmd/engram/main.go:40]()

---

