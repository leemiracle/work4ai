<!-- source: DeepWiki mcp.deepwiki.com · repo charmbracelet/crush · page 3 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/app/app.go](internal/app/app.go)
- [internal/app/resolve_session_test.go](internal/app/resolve_session_test.go)
- [internal/app/testing.go](internal/app/testing.go)
- [internal/backend/session.go](internal/backend/session.go)
- [internal/client/proto.go](internal/client/proto.go)
- [internal/cmd/root.go](internal/cmd/root.go)
- [internal/cmd/run.go](internal/cmd/run.go)
- [internal/event/event.go](internal/event/event.go)
- [internal/event/event_test.go](internal/event/event_test.go)
- [internal/event/identifier.go](internal/event/identifier.go)
- [internal/message/content.go](internal/message/content.go)
- [internal/proto/message.go](internal/proto/message.go)
- [internal/proto/proto.go](internal/proto/proto.go)
- [internal/pubsub/events.go](internal/pubsub/events.go)
- [internal/server/events.go](internal/server/events.go)
- [internal/server/proto.go](internal/server/proto.go)
- [internal/workspace/app_workspace.go](internal/workspace/app_workspace.go)
- [internal/workspace/client_workspace.go](internal/workspace/client_workspace.go)
- [internal/workspace/workspace.go](internal/workspace/workspace.go)

</details>



This page describes how Crush's major runtime components fit together: the central `app.App` struct (`[internal/app/app.go:59-104]()`), its owned services, the pubsub event broker (`[internal/app/app.go:78]()`), and the two distinct execution paths—interactive TUI mode (`[internal/cmd/root.go:85-180]`) and non-interactive execution (`[internal/cmd/run.go:31-165]`).

For the full startup and shutdown sequence, see [Application Lifecycle](#3.1). For configuration management, see [Configuration System](#3.2). For database models and services, see [Database and Services](#3.3). For event propagation, see [Event System](#3.4). For session persistence and resolution, see [Session Management](#3.5). For tool access control, see [Permission System](#3.6). For concurrent primitives, see [Concurrent Data Structures](#3.7). For file system utilities, see [File System Utilities](#3.8). For server mode, see [Server Mode and Backend](#3.9).

---

## Component Overview

The runtime is organized around a single `app.App` struct defined in `[internal/app/app.go:59-104]()` that owns all persistence and agent services, wires up an internal event broker (`[internal/app/app.go:78]()`), and drives either a Bubble Tea TUI program (`[internal/cmd/root.go:153-158]`) or a headless non-interactive loop (`[internal/cmd/run.go:180-212]()`). This is unified under the `workspace.Workspace` abstraction (`[internal/workspace/app_workspace.go:34-37]()`, `[internal/workspace/client_workspace.go:43-71]()`), allowing the UI or API layers to interact with either a local `AppWorkspace` or a remote `ClientWorkspace`.

### Title: Runtime Component Map
```mermaid
graph TD
  CLI["\"cmd.rootCmd / cmd.runCmd (internal/cmd)\""]
  WS["\"workspace.Workspace (internal/workspace)\""]
  AppStruct["\"app.App (internal/app/app.go)\""]
  AgentCoord["\"agent.Coordinator (internal/agent)\""]
  SessionSvc["\"session.Service (internal/session)\""]
  MessageSvc["\"message.Service (internal/message)\""]
  HistorySvc["\"history.Service (internal/history)\""]
  PermSvc["\"permission.Service (internal/permission)\""]
  FileSvc["\"filetracker.Service (internal/filetracker)\""]
  LSPMgr["\"lsp.Manager (internal/lsp)\""]
  EventBus["\"app.events *pubsub.Broker[tea.Msg]\""]
  TeaProgram["\"tea.Program\""]
  TUIModel["\"ui.Model (internal/ui/model)\""]
  SQLite["\"sql.DB (internal/db)\""]

  CLI --> WS
  WS -- "Local" --> AppWS["\"workspace.AppWorkspace\""]
  WS -- "Remote" --> Client["\"client.Client\""]
  AppStruct --> AgentCoord
  AppStruct --> SessionSvc
  AppStruct --> MessageSvc
  AppStruct --> HistorySvc
  AppStruct --> PermSvc
  AppStruct --> FileSvc
  AppStruct --> LSPMgr
  AppStruct --> EventBus
  EventBus --> TeaProgram
  TeaProgram --> TUIModel
  SessionSvc --> SQLite
  MessageSvc --> SQLite
  HistorySvc --> SQLite
  FileSvc --> SQLite
```
Sources: [internal/app/app.go:59-104](), [internal/workspace/app_workspace.go:34-46](), [internal/workspace/client_workspace.go:43-71]()

---

## The `App` Struct and Owned Services

`app.App` is the central runtime object (`[internal/app/app.go:59-104]()`). All major services are fields on this struct and are constructed once during startup via `app.New()` (`[internal/app/app.go:110-184]()`).

| Field | Type | Role | Code Entity |
|---|---|---|---|
| `Sessions` | `session.Service` | Manage conversation sessions | `[internal/app/app.go:60]()` |
| `Messages` | `message.Service` | Handle storage and retrieval of chat turns | `[internal/app/app.go:61]()` |
| `History` | `history.Service` | Track file edit history for rollbacks | `[internal/app/app.go:62]()` |
| `Permissions` | `permission.Service` | Gate tool execution and handle prompts | `[internal/app/app.go:63]()` |
| `Questions` | `question.Service` | Manage interactive question batches | `[internal/app/app.go:64]()` |
| `FileTracker` | `filetracker.Service` | Record files touched by the agent | `[internal/app/app.go:65]()` |
| `AgentCoordinator` | `agent.Coordinator` | Orchestrate LLM provider sessions and tools | `[internal/app/app.go:68]()` |
| `LSPManager` | `*lsp.Manager` | Manage Language Server Protocol clients | `[internal/app/app.go:70]()` |
| `events` | `*pubsub.Broker[tea.Msg]` | Internal event fan-in broker | `[internal/app/app.go:78]()` |

Sources: [internal/app/app.go:59-78]()

`app.New()` accepts a connected `*sql.DB`, a `*config.ConfigStore`, and a `*skills.Manager` (`[internal/app/app.go:110]()`). It instantiates database-backed services using `db.New(conn)` (`[internal/app/app.go:111-116]()`), sets up hooks and permissions (`[internal/app/app.go:121-128]()`), and arms MCP and LSP managers (`[internal/app/app.go:138]()`).

For details, see [Database and Services](#3.3), [Configuration System](#3.2), and [Application Lifecycle](#3.1).

Sources: [internal/app/app.go:110-184]()

---

## Execution Paths

Crush supports two primary execution paths: interactive TUI mode via `rootCmd` (`[internal/cmd/root.go:85-180]()`) and non-interactive execution via `runCmd` (`[internal/cmd/run.go:31-165]()`). These paths are unified under the `workspace.Workspace` abstraction (`[internal/workspace/app_workspace.go:34-46]`, `[internal/workspace/client_workspace.go:43-71]()`).

### Title: Execution Path Flow and Code Entities
```mermaid
flowchart TD
  main["\"main.main()\""]
  execute["\"cmd.Execute()\""]
  setupWS["\"setupWorkspaceWithProgressBar(cmd) (internal/cmd)\""]
  
  main --> execute
  execute --> setupWS

  setupWS -- "Local" --> AppWS["\"workspace.AppWorkspace (internal/workspace)\""]
  setupWS -- "Remote" --> ClientWS["\"workspace.ClientWorkspace (internal/workspace)\""]

  AppWS --> appNew["\"app.New() (internal/app)\""]
  ClientWS --> clientConnect["\"client.New() (internal/client)\""]

  subgraph InteractivePath["\"Interactive Path (cmd.rootCmd)\""]
    uiModel["\"ui.New() (internal/ui/model)\""]
    teaProgram["\"tea.NewProgram()\""]
    wsSubscribe["\"ws.Subscribe()\""]
    programRun["\"program.Run()\""]
    uiModel --> teaProgram
    teaProgram --> wsSubscribe
    teaProgram --> programRun
  end

  subgraph NonInteractivePath["\"Non-Interactive Path (cmd.runCmd)\""]
    runNI["\"app.RunNonInteractive()\""]
    agentRun["\"AgentCoordinator.Run()\""]
    runNI --> agentRun
  end
```
Sources: [internal/cmd/root.go:115-166](), [internal/cmd/run.go:104-163](), [internal/app/app.go:110](), [internal/workspace/app_workspace.go:34-46](), [internal/workspace/client_workspace.go:43-71]()

### Interactive Path
1. The root CLI command executes `setupWorkspaceWithProgressBar` in `[internal/cmd/root.go:129]()`, returning a `workspace.Workspace`.
2. It constructs the `ui.Model` and initializes a `tea.Program` (`[internal/cmd/root.go:146-158]()`).
3. `ws.Subscribe(program)` spawns a subscriber routine that listens for workspace events and translates them into Bubble Tea messages (`[internal/cmd/root.go:160]()`).
4. `program.Run()` starts the interactive TUI loop (`[internal/cmd/root.go:166]()`).

Sources: [internal/cmd/root.go:117-179]()

### Non-Interactive Path
1. The `run` command (`runCmd`) evaluates input from arguments or stdin via `MaybePrependStdin` (`[internal/cmd/run.go:85]()`).
2. It determines whether to communicate via client/server mode or directly against a local app instance (`[internal/cmd/run.go:104-163]()`).
3. The prompt is executed via `AgentCoordinator.Run` within the session context, streaming tokens directly to output writers (`[internal/app/app.go:68]`, `[internal/cmd/run.go:163]()`).

Sources: [internal/cmd/run.go:68-164](), [internal/app/app.go:59-78]()

For details, see [Server Mode and Backend](#3.9).

---

## Sub-Topics and Child Pages

The core architecture spans several dedicated subsystems, documented in detail in the following child pages:

- **Application Lifecycle** ([Application Lifecycle](#3.1)): Traces startup and shutdown flows (`main()`, `Execute()`, `setupApp()`, `app.New()`, graceful teardown).
- **Configuration System** ([Configuration System](#3.2)): Covers `config.Load()`, `ConfigStore` locking, variable resolution, and persistence (`[internal/config]`).
- **Database and Services** ([Database and Services](#3.3)): Documents SQLite setup, goose migrations, sqlc queries (`[internal/db]`), and domain services (`[internal/session]`, `[internal/message]`, `[internal/history]`).
- **Event System** ([Event System](#3.4)): Explains the pubsub event broker (`[internal/pubsub]`), fan-in wiring, and forwarding to Bubble Tea.
- **Session Management** ([Session Management](#3.5)): Details session creation, persistence, statistics accumulation, and hash prefix resolution.
- **Permission System** ([Permission System](#3.6)): Details `permission.Service`, request/notification types, and YOLO mode (`[internal/permission]`).
- **Concurrent Data Structures** ([Concurrent Data Structures](#3.7)): Covers the `csync` package (`Map`, `Slice`, `Value`) locking strategies (`[internal/csync]`).
- **File System Utilities** ([File System Utilities](#3.8)): Documents `fsext`, `filepathext`, `home`, and diff helpers (`[internal/fsext]`).
- **Server Mode and Backend** ([Server Mode and Backend](#3.9)): Explains Crush server, `backend.Backend`, workspaces, and the v1 HTTP/SSE API (`[internal/server]`, `[internal/backend]`).

Sources: [internal/app/app.go:59-104](), [internal/workspace/app_workspace.go:34-46]()

---

