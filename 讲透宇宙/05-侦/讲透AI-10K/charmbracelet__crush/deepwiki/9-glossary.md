<!-- source: DeepWiki mcp.deepwiki.com · repo charmbracelet/crush · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/agent/agent.go](internal/agent/agent.go)
- [internal/agent/coordinator.go](internal/agent/coordinator.go)
- [internal/app/testing.go](internal/app/testing.go)
- [internal/backend/session.go](internal/backend/session.go)
- [internal/client/proto.go](internal/client/proto.go)
- [internal/config/config.go](internal/config/config.go)
- [internal/config/load.go](internal/config/load.go)
- [internal/config/load_test.go](internal/config/load_test.go)
- [internal/config/store.go](internal/config/store.go)
- [internal/config/store_test.go](internal/config/store_test.go)
- [internal/message/content.go](internal/message/content.go)
- [internal/proto/message.go](internal/proto/message.go)
- [internal/proto/proto.go](internal/proto/proto.go)
- [internal/pubsub/events.go](internal/pubsub/events.go)
- [internal/server/events.go](internal/server/events.go)
- [internal/server/proto.go](internal/server/proto.go)
- [internal/ui/chat/assistant.go](internal/ui/chat/assistant.go)
- [internal/ui/chat/messages.go](internal/ui/chat/messages.go)
- [internal/ui/chat/tools.go](internal/ui/chat/tools.go)
- [internal/ui/chat/user.go](internal/ui/chat/user.go)
- [internal/ui/model/chat.go](internal/ui/model/chat.go)
- [internal/ui/model/keys.go](internal/ui/model/keys.go)
- [internal/ui/model/ui.go](internal/ui/model/ui.go)
- [internal/ui/styles/quickstyle.go](internal/ui/styles/quickstyle.go)
- [internal/ui/styles/styles.go](internal/ui/styles/styles.go)
- [internal/workspace/app_workspace.go](internal/workspace/app_workspace.go)
- [internal/workspace/client_workspace.go](internal/workspace/client_workspace.go)
- [internal/workspace/workspace.go](internal/workspace/workspace.go)
- [schema.json](schema.json)

</details>



This glossary defines codebase-specific terms, technical jargon, abbreviations, and domain concepts used across Crush. It serves as an onboarding reference mapping high-level architectural concepts to precise Go source code entities, file paths, and runtime data flows for agent, TUI, configuration, tools, LSP, MCP, hooks, herdr, and infrastructure components.

Sources: [go.mod:1-78](), [internal/agent/agent.go:1-8]()

---

## System-Wide & Core Infrastructure Terms

### Agent
The high-level orchestration layer responsible for processing user prompts, managing conversation state, executing tool loops, and interacting with LLM providers via the `fantasy` framework.
*   **Code Entities:** `internal/agent.Coordinator` [internal/agent/coordinator.go:111-142](), `internal/agent.SessionAgentCall` [internal/agent/agent.go:84-161]().
*   **Implementation:** Crush uses a `Coordinator` to manage conversation sessions across the application [internal/agent/coordinator.go:144-177](). Each active session is driven by session agent logic which executes the reasoning loop, manages prompt queues, handles token limits, and integrates security hooks.

### App
The central orchestrator struct that wires together core persistence services, background workers, event brokers, and the application runtime lifecycle.
*   **Code Entities:** `internal/app.App` [internal/app/app.go:55-91]().
*   **Implementation:** The `App` struct owns database connections, the agent coordinator, the LSP manager, skills discovery, and a `pubsub.Broker` for distributing Bubble Tea messages and run notifications.

### Session
A persistent conversation context stored in SQLite. Sessions track prompt history, file attachments, and active token states, supporting child sessions spawned via agent delegation.
*   **Code Entities:** `internal/session.Service` [internal/agent/coordinator.go:146]().
*   **Implementation:** Sessions are managed through database access patterns over SQLite (`ncruces/modernc` or `modernc.org/sqlite`) [go.mod:52,75](). The coordinator tracks busy states and execution queues per session ID.

### Tool
An executable capability provided to the Agent to interact with the execution environment (e.g., file system manipulation, shell execution, language servers, or remote MCP tools).
*   **Code Entities:** `fantasy.AgentTool` [internal/agent/agent.go:30](), `internal/ui/chat.ToolMessageItem` [internal/ui/chat/tools.go:56-67]().
*   **Implementation:** Tools implement the `fantasy.AgentTool` interface. Execution is gated by permission services, which evaluate auto-approval rules, hooks, and security bypasses.

### ConfigStore
A thread-safe runtime wrapper around the static `Config` struct that manages dynamic variable resolution, provider setup, disk persistence, and hot-reload watchers.
*   **Code Entities:** `internal/config.Config` [internal/config/config.go:70-129](), `internal/config.ProviderConfig` [internal/config/config.go:93-147]().
*   **Implementation:** Manages configuration layering (global, workspace, and project-local overrides) with copy-on-write semantics protected by concurrency primitives.

### VariableResolver
An interface responsible for expanding environment variables, secrets, and shell commands embedded within configuration fields (such as MCP headers or provider API keys).
*   **Code Entities:** `internal/config.ProviderConfig.ExtraHeaders` [internal/config/config.go:114-120]().

### YOLO Mode
A security bypass configuration flag that instructs the permission service to automatically approve all tool execution requests without prompting the user.
*   **Code Entities:** `internal/ui/model.uiInputMode` [internal/ui/model/ui.go:133-139]().

### csync
A utility package providing concurrency-safe data structures (maps, slices, lazy containers, and atomic values) used across agent loops and state stores.
*   **Code Entities:** `internal/csync.Value` [internal/agent/coordinator.go:167]().
*   **Implementation:** Used extensively inside coordination layers to safely coordinate concurrent worker states, message queues, and active context tokens across goroutines.

Sources: [internal/agent/coordinator.go:111-177](), [internal/config/config.go:70-147](), [internal/ui/model/ui.go:133-139]()

---

## Subsystem & Domain Jargon

### LSP (Language Server Protocol)
The protocol used by Crush to provide code intelligence (diagnostics, references, definitions) to agents and tools.
*   **Code Entities:** `internal/lsp.Manager`, `internal/config.LSPConfig` [schema.json:172-234]().
*   **Implementation:** Managed by `lsp.Manager`, tracking server life cycles and file watchers using transport libraries.

### MCP (Model Context Protocol)
An open standard for connecting AI models to external data sources, prompts, and tools via `stdio`, `sse`, or `http` transports.
*   **Code Entities:** `internal/config.MCPs` [schema.json:89-92](), `internal/agent/tools/mcp` [go.mod:51]().
*   **Implementation:** Initialization is asynchronous and guarded by synchronization primitives to prevent race conditions during startup.

### Hyper
Charm's hosted AI provider and gateway service, offering unified multi-model access, billing management, and zero data retention (ZDR).
*   **Code Entities:** `internal/agent/hyper` [internal/agent/coordinator.go:25](), `internal/config.ProviderConfig` [internal/config/config.go:93-147]().
*   **Implementation:** Embeds default model configurations and supports automated OAuth token refreshing.

### Hooks
User-defined shell scripts or commands that execute prior to tool invocation (`PreToolUse`) to inspect, modify, or block tool inputs.
*   **Code Entities:** `internal/config.HookConfig` [schema.json:146-171]().
*   **Implementation:** Validated during configuration loading and evaluated dynamically before tool runners execute.

### Herdr
A terminal multiplexer integration layer that reports real-time agent execution state and event notifications over Unix sockets or named pipes.
*   **Code Entities:** `github.com/charmbracelet/crush` [go.mod:1]().
*   **Implementation:** Initialized when running inside a herdr-managed pane to bridge permission requests, notifications, and run completions.

### Bubble Tea TUI
The terminal user interface architecture built on Bubble Tea v2, managing view states, focus redirection, layout rendering, and input event routing.
*   **Code Entities:** `charm.land/bubbletea/v2` [go.mod:7](), `internal/ui/model.uiState` [internal/ui/model/ui.go:123-131]().
*   **Implementation:** The `UI` struct handles modal overlay dialogs, chat viewports, and background event subscriptions.

Sources: [go.mod:7-51](), [internal/config/config.go:93-147](), [schema.json:89-92,146-234]()

---

## Technical Mapping Diagrams

### Agent Execution Logic Mapping
This diagram maps high-level user prompt processing to specific Go functions and types across the agent coordination layer, bridging natural language concepts to the codebase.

Title: "Agent Execution Logic Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        A[""User submits prompt in TUI or CLI""]
        B[""Agent coordinates tool execution loop""]
        C[""Results returned and stored in history""]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        A1["internal/agent.Coordinator.Run"]
        A2["internal/agent.SessionAgentCall"]
        B1["charm.land/fantasy.Agent"]
        B2["internal/ui/chat.ToolMessageItem"]
        C1["internal/config.ConfigStore"]
    end

    A --> A1
    A1 --> A2
    B --> B1
    B1 --> B2
    C --> C1
    
    A2 -- "Dispatches" --> B1
    B1 -- "Invokes" --> B2
    B2 -- "PersistsVia" --> C1
```
Sources: [internal/agent/coordinator.go:111-142](), [internal/agent/agent.go:84-161]()

### Configuration Loading & Initialization Mapping
This diagram bridges the concept of bootstrapping Crush to its underlying initialization functions and configuration stores.

Title: "Configuration Loading and Initialization Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        Start[""User executes crush command""]
        Cfg[""Load and merge configuration files""]
        Init[""Initialize app services and databases""]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space"]
        E1["internal/config.Load"]
        E2["internal/config.ConfigStore"]
        E3["internal/config.ProviderConfig"]
        E4["internal/config.SelectedModel"]
    end

    Start --> E1
    Cfg --> E2
    Init --> E3
    
    E1 -- "Calls" --> E2
    E2 -- "Populates" --> E3
    E3 -- "Configures" --> E4
```
Sources: [internal/config/config.go:49-91](), [internal/config/load.go:56-149]()

---

## Abbreviations Table

| Abbreviation | Full Term | Context | Code Pointer |
| :--- | :--- | :--- | :--- |
| **TUI** | Terminal User Interface | Bubble Tea interface layer | `charm.land/bubbletea/v2` [go.mod:7]() |
| **LSP** | Language Server Protocol | Code intelligence integration | `internal/lsp` [schema.json:93-96]() |
| **MCP** | Model Context Protocol | External tool and data standard | `internal/agent/tools/mcp` [go.mod:51]() |
| **CWD** | Current Working Directory | Workspace directory context | `internal/config` [internal/config/config.go:25]() |
| **VCR** | Video Cassette Recorder | LLM HTTP testing recorder | `charm.land/x/vcr` [go.mod:14]() |
| **ZDR** | Zero Data Retention | Privacy mode for Hyper | `internal/agent/hyper` [internal/agent/coordinator.go:25]() |
| **YOLO** | You Only Look Once | Auto-approval permission mode | `internal/ui/model` [internal/ui/model/ui.go:133-139]() |

Sources: [go.mod:7-14](), [internal/config/config.go:25](), [internal/ui/model/ui.go:133-139](), [schema.json:93-96]()