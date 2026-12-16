<!-- source: DeepWiki mcp.deepwiki.com · repo charmbracelet/crush · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/config/FUTURE.md](docs/config/FUTURE.md)
- [docs/config/README.md](docs/config/README.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/agent/agent.go](internal/agent/agent.go)
- [internal/agent/coordinator.go](internal/agent/coordinator.go)
- [internal/app/app.go](internal/app/app.go)
- [internal/app/resolve_session_test.go](internal/app/resolve_session_test.go)
- [internal/cmd/root.go](internal/cmd/root.go)
- [internal/cmd/run.go](internal/cmd/run.go)
- [internal/config/clone_test.go](internal/config/clone_test.go)
- [internal/config/shellconfig_option_test.go](internal/config/shellconfig_option_test.go)
- [internal/event/event.go](internal/event/event.go)
- [internal/event/event_test.go](internal/event/event_test.go)
- [internal/event/identifier.go](internal/event/identifier.go)
- [internal/shellconfig/load_test.go](internal/shellconfig/load_test.go)
- [internal/shellconfig/options.go](internal/shellconfig/options.go)
- [internal/shellconfig/options_test.go](internal/shellconfig/options_test.go)
- [internal/shellconfig/register.go](internal/shellconfig/register.go)
- [internal/skills/builtin/crush-config/SKILL.md](internal/skills/builtin/crush-config/SKILL.md)

</details>



## Purpose and Scope

This document provides a comprehensive technical overview of Crush, a terminal-based AI coding assistant designed for software development [README.md:1-9](). It covers the system's high-level architecture, core runtime components, subsystem interactions, data flows, and configuration mechanics. This overview serves as the entry point for contributors and advanced users seeking to understand how the major system layers (`CLI`, `TUI`, `Agent`, `Tools`, `Config`, and `Storage`) interoperate.

For specific subsystem implementation details, refer to the respective modules:
- Initialization and command-line entry points: `internal/cmd/root.go` [internal/cmd/root.go:81-155]() and `internal/cmd/run.go` [internal/cmd/run.go:31-165]()
- Orchestration and lifecycle management: `internal/app/app.go` [internal/app/app.go:55-189]()
- Configuration persistence and merging: `internal/config/config.go` [internal/config/config.go:54-113]() and `docs/config/README.md` [docs/config/README.md:15-39]()
- Agent coordination and tool execution: `internal/agent/coordinator.go` [internal/agent/coordinator.go:118-149]() and `internal/agent/agent.go` [internal/agent/agent.go:136-170]()

Sources: [README.md:1-9](), [internal/cmd/root.go:81-155](), [internal/cmd/run.go:31-165](), [internal/app/app.go:55-189](), [internal/agent/coordinator.go:118-149]()

---

## What is Crush?

Crush is a terminal-first AI coding assistant written in Go [go.mod:1-3]() that bridges local developer workflows (such as source code repositories, language servers [internal/app/app.go:116](), shell execution [go.mod:75](), and Model Context Protocol servers [go.mod:49]()) with remote or local LLM providers [go.mod:10](). Built on top of the Charm ecosystem (using `bubbletea/v2` for the terminal user interface [go.mod:7](), `lipgloss/v2` for styling [go.mod:12](), and `fantasy` for model abstraction [go.mod:10]()), Crush operates in both interactive TUI mode [internal/cmd/root.go:110-154]() and non-interactive scripted/piped execution mode (`crush run`) [internal/cmd/run.go:31-164]().

Sources: [go.mod:1-77](), [internal/cmd/root.go:110-154](), [internal/cmd/run.go:31-164]()

---

## System Architecture

### High-Level Component Diagram

The following diagram bridges natural language subsystem descriptions to concrete code entities within the Crush codebase, illustrating how data and control flow across layers.

```mermaid
graph TB
    subgraph "CLIEntryLayer"
        Main["main.go"] --> RootCmd["cmd.rootCmd<br/>internal/cmd/root.go"]
        RootCmd --> RunCmd["cmd.runCmd<br/>internal/cmd/run.go"]
        RootCmd --> AppInit["app.New()<br/>internal/app/app.go"]
    end

    subgraph "ConfigurationAndStorageLayer"
        ConfigStore["config.ConfigStore<br/>internal/config"]
        CrushRC["shellconfig<br/>docs/config/README.md"]
        SQLite["sql.DB & db.Queries<br/>internal/db"]
        SessionSvc["session.Service<br/>internal/session"]
        MessageSvc["message.Service<br/>internal/message"]
    end

    subgraph "AgentSubsystem"
        Coordinator["agent.Coordinator<br/>internal/agent/coordinator.go"]
        SessionAgent["agent.SessionAgent<br/>internal/agent/agent.go"]
        FantasyProvider["fantasy.LanguageModel<br/>charm.land/fantasy"]
    end

    subgraph "ToolIntegrationLayer"
        BashTool["tools.NewBashTool<br/>internal/agent/tools/"]
        LSPManager["lsp.Manager<br/>internal/lsp"]
        MCPClient["mcp.Initialize<br/>internal/agent/tools/mcp"]
    end

    subgraph "UserInterfaceLayer"
        TUIModel["ui.UI<br/>internal/ui/model"]
        BubbleTea["tea.Program<br/>charm.land/bubbletea/v2"]
        ChatModel["ui.Chat<br/>internal/ui/model"]
    end

    RootCmd --> ConfigStore
    ConfigStore --> CrushRC
    AppInit --> SQLite
    SQLite --> SessionSvc
    SQLite --> MessageSvc
    AppInit --> Coordinator
    Coordinator --> SessionAgent
    SessionAgent --> FantasyProvider
    SessionAgent --> BashTool
    SessionAgent --> LSPManager
    SessionAgent --> MCPClient
    RootCmd --> TUIModel
    TUIModel --> BubbleTea
    TUIModel --> ChatModel
    TUIModel -.-> AppInit
```

**Description:** The architecture isolates concerns into clean boundaries. The CLI command router (`cmd.rootCmd`) [internal/cmd/root.go:82]() initializes the hierarchical configuration store (`config.ConfigStore`) and instantiates the application orchestrator (`app.App`) [internal/app/app.go:97](). The orchestrator owns database connections (`db.New`) [internal/app/app.go:98](), service singletons [internal/app/app.go:56-68](), and the agent coordinator (`agent.Coordinator`) [internal/app/app.go:63](). The interactive TUI (`ui.UI`) communicates with the app backend via asynchronous event broadcasting (`pubsub.Broker`) [internal/app/app.go:123]().

Sources: [internal/cmd/root.go:81-155](), [internal/app/app.go:55-189](), [internal/config/config.go:54-113](), [internal/agent/coordinator.go:118-149]()

### Subsystem Summary Table

| Subsystem | Primary Package | Key Structs / Interfaces | Responsibilities |
|---|---|---|---|
| **CLI & Entry** | `internal/cmd` | `rootCmd`, `runCmd` [internal/cmd/root.go:82](), [internal/cmd/run.go:31]() | Argument parsing, subcommand routing, workspace bootstrapping. |
| **App Orchestrator** | `internal/app` | `App` [internal/app/app.go:55]() | Central hub binding services, database pools, and lifecycle cleanup. |
| **Configuration** | `internal/config` | `ConfigStore`, `Config` [internal/config/config.go:54]() | Hierarchical merging of JSON config and Bash-based `crushrc` [docs/config/README.md:15](). |
| **Storage & Services** | `internal/db`, `internal/session` | `session.Service`, `message.Service` [internal/app/app.go:99-100]() | SQLite persistence (`ncruces/modernc` drivers) for sessions, messages, and file history. |
| **Agent Layer** | `internal/agent` | `Coordinator`, `SessionAgent` [internal/agent/coordinator.go:123](), [internal/agent/agent.go:168]() | Prompt queueing, LLM provider invocation, tool dispatch loops, auto-summarization. |
| **Tool System** | `internal/agent/tools` | `AgentTool`, `lsp.Manager`, `mcp` [internal/agent/tools/mcp](), [internal/lsp/] | Execution of bash scripts, file modifications, LSP diagnostics, and MCP tools. |
| **User Interface** | `internal/ui` | `ui.UI`, `Chat`, `Overlay` [internal/cmd/root.go:132]() | Bubble Tea v2 component hierarchy, chat viewport rendering, modal dialogs. |

Sources: [internal/cmd/root.go:82](), [internal/cmd/run.go:31](), [internal/app/app.go:55-116](), [internal/config/config.go:54-113](), [internal/agent/coordinator.go:123](), [internal/agent/agent.go:168]()

---

## Application Lifecycle & Data Flow

### Startup and Initialization Sequence

The following sequence diagram traces the execution path from process invocation through workspace setup, database initialization, and TUI or non-interactive execution.

```mermaid
sequenceDiagram
    participant User
    participant Main as "main.go"
    participant Cmd as "cmd.rootCmd"
    participant WS as "workspace.AppWorkspace"
    participant App as "app.App"
    participant DB as "db.Connect"

    User->>Main: "Execute binary"
    Main->>Cmd: "Execute()"
    Cmd->>WS: "setupWorkspaceWithProgressBar()"
    WS->>DB: "Connect(ctx, dataDir)"
    DB-->>WS: "*sql.DB connection pool"
    WS->>App: "app.New(ctx, conn, store, skills)"
    
    Note over App: "Initializes Services, LSPManager, MCP clients"
    
    App-->>WS: "*app.App orchestrator"
    WS-->>Cmd: "Workspace ready"
    
    alt Interactive TUI Mode
        Cmd->>TUI: "tea.NewProgram(ui.New(...))"
        TUI->>User: "Renders Bubble Tea Interface"
    else Non-Interactive Run Mode
        Cmd->>App: "RunNonInteractive(ctx, out, prompt, ...)"
        App->>Coordinator: "Run(...)"
        Coordinator-->>User: "Streams output to stdout"
    end
```

**Description:** When Crush starts, Cobra parses global flags (`--cwd`, `--data-dir`, `--debug`) [internal/cmd/root.go:56-58]() and establishes a workspace [internal/cmd/root.go:115](). The database connection is opened via `db.Connect` [internal/app/app.go:97](), followed by the instantiation of `app.App` [internal/app/app.go:97](). Background routines arm MCP initialization [internal/app/app.go:144-145](), track LSP servers [internal/app/app.go:116](), and check for updates [internal/app/app.go:139](). Depending on whether `crush run` or the root command was invoked, execution branches into either the Bubble Tea TUI event loop [internal/cmd/root.go:136-143]() or direct non-interactive agent streaming [internal/cmd/run.go:163]().

Sources: [internal/cmd/root.go:56-154](), [internal/cmd/run.go:137-164](), [internal/app/app.go:97-189]()

---

## Dependency Map

Crush relies on a robust set of first-party and open-source libraries managed via `go.mod`:

| Dependency Module | Purpose in Crush |
|---|---|
| `charm.land/bubbletea/v2` [go.mod:7]() | Drives the event-driven TUI architecture and screen rendering. |
| `charm.land/fantasy` [go.mod:10]() | Provides a unified inference and provider abstraction layer across LLMs. |
| `github.com/modelcontextprotocol/go-sdk` [go.mod:50]() | Implements Model Context Protocol clients for extensible tool/resource servers. |
| `mvdan.cc/sh/v3` [go.mod:75]() | POSIX-compliant shell interpreter powering the `bash` tool and `crushrc` config. |
| `modernc.org/sqlite` [go.mod:74]() | CGO-free pure-Go SQLite driver for session history and state persistence. |
| `github.com/spf13/cobra` [go.mod:60]() | Command-line flag parsing and subcommand routing. |

Sources: [go.mod:7-75]()

---

## Summary

Crush integrates modern terminal UI design with advanced agentic AI capabilities through:
1. **Central Orchestration**: `app.App` binds database sessions, messaging queues, permission validators, and background servers [internal/app/app.go:55-91]().
2. **Flexible Configuration**: Dual-support for traditional JSON configuration and dynamic Bash-based `crushrc` scripts [docs/config/README.md:8-15]().
3. **Agent Coordination**: `agent.Coordinator` and `agent.SessionAgent` manage message histories, context token thresholds, and multi-turn tool execution [internal/agent/coordinator.go:123](), [internal/agent/agent.go:168]().
4. **Extensible Tools**: Native integration with shell execution (`mvdan.cc/sh`), language servers (`lsp.Manager`), and Model Context Protocol servers (`mcp`) [internal/app/app.go:116](), [internal/app/app.go:144](), [go.mod:75]().

Sources: [internal/app/app.go:55-91](), [docs/config/README.md:8-15](), [internal/agent/coordinator.go:123](), [internal/agent/agent.go:168](), [go.mod:75]()

---

