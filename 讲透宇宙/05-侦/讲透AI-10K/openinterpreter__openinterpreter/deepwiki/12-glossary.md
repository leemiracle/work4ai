<!-- source: DeepWiki mcp.deepwiki.com · repo openinterpreter/openinterpreter · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/Cargo.lock](codex-rs/Cargo.lock)
- [codex-rs/Cargo.toml](codex-rs/Cargo.toml)
- [codex-rs/README.md](codex-rs/README.md)
- [codex-rs/app-server-client/Cargo.toml](codex-rs/app-server-client/Cargo.toml)
- [codex-rs/app-server-client/src/lib.rs](codex-rs/app-server-client/src/lib.rs)
- [codex-rs/app-server-client/src/remote.rs](codex-rs/app-server-client/src/remote.rs)
- [codex-rs/app-server-protocol/schema/json/ClientRequest.json](codex-rs/app-server-protocol/schema/json/ClientRequest.json)
- [codex-rs/app-server-protocol/schema/json/ServerNotification.json](codex-rs/app-server-protocol/schema/json/ServerNotification.json)
- [codex-rs/app-server-protocol/schema/json/codex_app_server_protocol.schemas.json](codex-rs/app-server-protocol/schema/json/codex_app_server_protocol.schemas.json)
- [codex-rs/app-server-protocol/schema/json/codex_app_server_protocol.v2.schemas.json](codex-rs/app-server-protocol/schema/json/codex_app_server_protocol.v2.schemas.json)
- [codex-rs/app-server-protocol/schema/typescript/ClientRequest.ts](codex-rs/app-server-protocol/schema/typescript/ClientRequest.ts)
- [codex-rs/app-server-protocol/schema/typescript/v2/index.ts](codex-rs/app-server-protocol/schema/typescript/v2/index.ts)
- [codex-rs/app-server-protocol/src/protocol/common.rs](codex-rs/app-server-protocol/src/protocol/common.rs)
- [codex-rs/app-server-protocol/src/protocol/v2/tests.rs](codex-rs/app-server-protocol/src/protocol/v2/tests.rs)
- [codex-rs/app-server/Cargo.toml](codex-rs/app-server/Cargo.toml)
- [codex-rs/app-server/README.md](codex-rs/app-server/README.md)
- [codex-rs/app-server/src/bespoke_event_handling.rs](codex-rs/app-server/src/bespoke_event_handling.rs)
- [codex-rs/app-server/src/in_process.rs](codex-rs/app-server/src/in_process.rs)
- [codex-rs/app-server/src/lib.rs](codex-rs/app-server/src/lib.rs)
- [codex-rs/app-server/src/main.rs](codex-rs/app-server/src/main.rs)
- [codex-rs/app-server/src/message_processor.rs](codex-rs/app-server/src/message_processor.rs)
- [codex-rs/app-server/src/transport.rs](codex-rs/app-server/src/transport.rs)
- [codex-rs/app-server/tests/suite/v2/connection_handling_websocket.rs](codex-rs/app-server/tests/suite/v2/connection_handling_websocket.rs)
- [codex-rs/app-server/tests/suite/v2/mod.rs](codex-rs/app-server/tests/suite/v2/mod.rs)
- [codex-rs/cli/Cargo.toml](codex-rs/cli/Cargo.toml)
- [codex-rs/cli/src/debug_sandbox.rs](codex-rs/cli/src/debug_sandbox.rs)
- [codex-rs/cli/src/lib.rs](codex-rs/cli/src/lib.rs)
- [codex-rs/cli/src/main.rs](codex-rs/cli/src/main.rs)
- [codex-rs/config/src/config_toml.rs](codex-rs/config/src/config_toml.rs)
- [codex-rs/config/src/profile_toml.rs](codex-rs/config/src/profile_toml.rs)
- [codex-rs/config/src/schema.rs](codex-rs/config/src/schema.rs)
- [codex-rs/core-api/src/lib.rs](codex-rs/core-api/src/lib.rs)
- [codex-rs/core/Cargo.toml](codex-rs/core/Cargo.toml)
- [codex-rs/core/config.schema.json](codex-rs/core/config.schema.json)
- [codex-rs/core/src/agent/control.rs](codex-rs/core/src/agent/control.rs)
- [codex-rs/core/src/agent/control_tests.rs](codex-rs/core/src/agent/control_tests.rs)
- [codex-rs/core/src/codex_delegate.rs](codex-rs/core/src/codex_delegate.rs)
- [codex-rs/core/src/codex_thread.rs](codex-rs/core/src/codex_thread.rs)
- [codex-rs/core/src/config/config_tests.rs](codex-rs/core/src/config/config_tests.rs)
- [codex-rs/core/src/config/mod.rs](codex-rs/core/src/config/mod.rs)
- [codex-rs/core/src/lib.rs](codex-rs/core/src/lib.rs)
- [codex-rs/core/src/session/config_lock.rs](codex-rs/core/src/session/config_lock.rs)
- [codex-rs/core/src/session/handlers.rs](codex-rs/core/src/session/handlers.rs)
- [codex-rs/core/src/session/mod.rs](codex-rs/core/src/session/mod.rs)
- [codex-rs/core/src/session/review.rs](codex-rs/core/src/session/review.rs)
- [codex-rs/core/src/session/session.rs](codex-rs/core/src/session/session.rs)
- [codex-rs/core/src/session/tests.rs](codex-rs/core/src/session/tests.rs)
- [codex-rs/core/src/session/tests/guardian_tests.rs](codex-rs/core/src/session/tests/guardian_tests.rs)
- [codex-rs/core/src/session/turn_context.rs](codex-rs/core/src/session/turn_context.rs)
- [codex-rs/core/src/state/service.rs](codex-rs/core/src/state/service.rs)
- [codex-rs/core/src/thread_manager.rs](codex-rs/core/src/thread_manager.rs)
- [codex-rs/core/src/thread_manager_tests.rs](codex-rs/core/src/thread_manager_tests.rs)
- [codex-rs/core/src/thread_rollout_truncation.rs](codex-rs/core/src/thread_rollout_truncation.rs)
- [codex-rs/core/src/thread_rollout_truncation_tests.rs](codex-rs/core/src/thread_rollout_truncation_tests.rs)
- [codex-rs/exec/Cargo.toml](codex-rs/exec/Cargo.toml)
- [codex-rs/exec/src/event_processor.rs](codex-rs/exec/src/event_processor.rs)
- [codex-rs/exec/src/event_processor_with_human_output.rs](codex-rs/exec/src/event_processor_with_human_output.rs)
- [codex-rs/exec/src/main.rs](codex-rs/exec/src/main.rs)
- [codex-rs/features/src/feature_configs.rs](codex-rs/features/src/feature_configs.rs)
- [codex-rs/features/src/lib.rs](codex-rs/features/src/lib.rs)
- [codex-rs/features/src/tests.rs](codex-rs/features/src/tests.rs)
- [codex-rs/mcp-server/Cargo.toml](codex-rs/mcp-server/Cargo.toml)
- [codex-rs/mcp-server/src/codex_tool_runner.rs](codex-rs/mcp-server/src/codex_tool_runner.rs)
- [codex-rs/mcp-server/src/main.rs](codex-rs/mcp-server/src/main.rs)
- [codex-rs/protocol/src/protocol.rs](codex-rs/protocol/src/protocol.rs)
- [codex-rs/thread-manager-sample/src/main.rs](codex-rs/thread-manager-sample/src/main.rs)
- [codex-rs/tools/src/tool_config.rs](codex-rs/tools/src/tool_config.rs)
- [codex-rs/tools/src/tool_config_tests.rs](codex-rs/tools/src/tool_config_tests.rs)
- [codex-rs/tui/Cargo.toml](codex-rs/tui/Cargo.toml)
- [codex-rs/tui/src/app.rs](codex-rs/tui/src/app.rs)
- [codex-rs/tui/src/app_event.rs](codex-rs/tui/src/app_event.rs)
- [codex-rs/tui/src/bottom_pane/chat_composer.rs](codex-rs/tui/src/bottom_pane/chat_composer.rs)
- [codex-rs/tui/src/bottom_pane/mod.rs](codex-rs/tui/src/bottom_pane/mod.rs)
- [codex-rs/tui/src/bottom_pane/textarea.rs](codex-rs/tui/src/bottom_pane/textarea.rs)
- [codex-rs/tui/src/chatwidget.rs](codex-rs/tui/src/chatwidget.rs)
- [codex-rs/tui/src/chatwidget/tests.rs](codex-rs/tui/src/chatwidget/tests.rs)
- [codex-rs/tui/src/lib.rs](codex-rs/tui/src/lib.rs)
- [codex-rs/tui/src/main.rs](codex-rs/tui/src/main.rs)
- [codex-rs/tui/src/slash_command.rs](codex-rs/tui/src/slash_command.rs)
- [codex-rs/tui/src/status_indicator_widget.rs](codex-rs/tui/src/status_indicator_widget.rs)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the Open Interpreter (Codex) repository. It serves as a technical reference for onboarding engineers to understand the internal language and architectural components of the system.

## Core Concepts

### Thread & Session
A **Thread** represents a persistent conversation history identified by a `ThreadId`. A **Session** is the active runtime instance associated with a thread.
*   **ThreadManager**: The central coordinator for starting, resuming, and forking threads [codex-rs/core/src/thread_manager.rs:1-20]().
*   **CodexThread**: The core entity representing the state and history of a conversation [codex-rs/core/src/codex_thread.rs:1-10]().

Sources: [codex-rs/core/src/thread_manager.rs](), [codex-rs/core/src/codex_thread.rs]()

### Turn
A single exchange in the conversation. A turn starts when a user provides input and ends when the agent finishes its response (including all intermediate tool calls).
*   **TurnStatus**: An enum tracking the progress of a turn (e.g., `Idle`, `Running`, `Completed`, `Error`) [codex-rs/app-server-protocol/src/protocol/common.rs:115-120]().
*   **Steer**: The act of providing additional input or instructions to an active, running turn [codex-rs/app-server/src/message_processor.rs:100-100]().

Sources: [codex-rs/app-server-protocol/src/protocol/common.rs](), [codex-rs/app-server/src/message_processor.rs]()

### Rollout
A serialized log of a session's events, typically stored as a `.jsonl` file. It allows for perfect reconstruction of a session state for resuming or forking.
*   **RolloutItem**: A single entry in the rollout log [codex-rs/protocol/src/protocol.rs:170-170]().
*   **thread-store**: The crate responsible for persisting and loading rollout data [codex-rs/Cargo.toml:127-127]().

Sources: [codex-rs/protocol/src/protocol.rs](), [codex-rs/Cargo.toml]()

## UI & TUI Terms

### HistoryCell
The fundamental unit of rendering in the TUI. Each message, tool call, or system notification is wrapped in a `HistoryCell`.
*   **Implementation**: Defined as a trait `HistoryCell` which provides `display_lines` for the main viewport and `transcript_lines` for the overlay [codex-rs/tui/src/history_cell.rs:116-142]().
*   **Active Cell**: A transient cell that mutates in-place during streaming (e.g., as text is being typed by the LLM) [codex-rs/tui/src/chatwidget.rs:7-10]().

Sources: [codex-rs/tui/src/history_cell.rs](), [codex-rs/tui/src/chatwidget.rs]()

### ChatComposer
The state machine managing the bottom-pane input area in the TUI.
*   **TextArea**: The underlying widget for text entry [codex-rs/tui/src/bottom_pane/chat_composer.rs:5-5]().
*   **PasteBurst**: A mechanism to handle rapid sequences of character events from terminals that don't support bracketed paste, common on Windows [codex-rs/tui/src/bottom_pane/chat_composer.rs:81-90]().

Sources: [codex-rs/tui/src/bottom_pane/chat_composer.rs](), [codex-rs/tui/src/bottom_pane/textarea.rs]()

### Transcript Overlay
A full-screen view (triggered by `Ctrl+T`) that shows the "raw" history of the conversation, including hidden tool outputs and system logs.
*   **Logic**: Managed via `App::overlay_forward_event` [codex-rs/tui/src/chatwidget.rs:12-13]().

Sources: [codex-rs/tui/src/chatwidget.rs]()

## Tooling & Execution

### MCP (Model Context Protocol)
An open standard that enables AI models to interact with external tools and data sources.
*   **codex-mcp**: The crate implementing the MCP client and server logic [codex-rs/Cargo.toml:214-214]().
*   **McpServerElicitationRequest**: A request from the app server to the TUI to elicit information for an MCP server [codex-rs/app-server-protocol/src/protocol/common.rs:100-100]().

Sources: [codex-rs/Cargo.toml](), [codex-rs/app-server-protocol/src/protocol/common.rs]()

### Tool Registry
The system that maps LLM function calls to internal Rust code execution.
*   **ToolRegistryBuilder**: Used to register and configure available tools based on the model's capabilities [codex-rs/core/src/agent/control.rs:100-100]().
*   **DiscoverableTool**: Tools that the agent can "find" in its environment without being explicitly pre-configured [codex-rs/core/src/agent/control.rs:100-100]().

Sources: [codex-rs/core/src/agent/control.rs]()

### Exec Policy
A security layer that governs what shell commands or file operations the agent is allowed to perform.
*   **ExecPolicyManager**: Evaluates commands against a set of rules (safe, unsafe, forbid) [codex-rs/execpolicy/src/lib.rs:1-10]().

Sources: [codex-rs/execpolicy/src/lib.rs]()

## Architectural Diagrams

### Natural Language to Code Entity Mapping (Turn Lifecycle)
The following diagram illustrates how a user's natural language request traverses the system to trigger specific code entities.

**Turn Execution Flow**
```mermaid
graph TD
    User["User (Natural Language)"] -- "Enters Text" --> Composer["ChatComposer (codex-rs/tui/src/bottom_pane/chat_composer.rs)"]
    Composer -- "AppEvent::Submit (codex-rs/tui/src/app_event.rs)" --> App["App Loop (codex-rs/tui/src/app.rs)"]
    App -- "ClientRequest::TurnStart (codex-rs/app-server-protocol/schema/json/ClientRequest.json)" --> MsgProc["CodexMessageProcessor (codex-rs/app-server/src/message_processor.rs)"]
    MsgProc -- "Session::start_turn (codex-rs/core/src/session/session.rs)" --> CoreSession["Session (codex-rs/core/src/session/mod.rs)"]
    CoreSession -- "AgentControl::spawn (codex-rs/core/src/agent/control.rs)" --> Agent["Agent (codex-rs/core/src/agent/control.rs)"]
    Agent -- "LLM Tool Call" --> ToolRouter["ToolRouter (codex-rs/core/src/agent/control.rs)"]
    ToolRouter -- "Dispatch" --> ToolHandler["ToolHandler (e.g., ShellHandler)"]
    ToolHandler -- "Execute" --> Exec["ExecManager (codex-rs/exec/src/lib.rs)"]
```
Sources: [codex-rs/tui/src/app.rs:1-20](), [codex-rs/app-server/src/message_processor.rs:1-10](), [codex-rs/core/src/session/session.rs:1-10](), [codex-rs/core/src/agent/control.rs:1-10](), [codex-rs/exec/src/lib.rs:1-10]()

### TUI Component Architecture
Mapping the visual TUI elements to their respective Rust structs and traits.

**TUI Visual to Code Mapping**
```mermaid
graph LR
    subgraph "Visual Terminal"
        MainView["Main Chat Area"]
        InputArea["Bottom Input Bar"]
        StatusLine["Status/Spinner Bar"]
    end

    subgraph "Code Entities"
        MainView --- ChatWidget["ChatWidget (codex-rs/tui/src/chatwidget.rs)"]
        ChatWidget --- HistoryCell["HistoryCell Trait (codex-rs/tui/src/history_cell.rs)"]
        InputArea --- ChatComposer["ChatComposer (codex-rs/tui/src/bottom_pane/chat_composer.rs)"]
        StatusLine --- StatusIndicatorWidget["StatusIndicatorWidget (codex-rs/tui/src/status_indicator_widget.rs)"]
    end

    HistoryCell --> UserHistoryCell["UserHistoryCell (codex-rs/tui/src/history_cell.rs)"]
    HistoryCell --> AssistantHistoryCell["AssistantHistoryCell (codex-rs/tui/src/history_cell.rs)"]
    HistoryCell --> ExecCell["ExecCell (codex-rs/tui/src/exec_cell.rs)"]
```
Sources: [codex-rs/tui/src/chatwidget.rs:1-10](), [codex-rs/tui/src/history_cell.rs:1-10](), [codex-rs/tui/src/bottom_pane/chat_composer.rs:1-10](), [codex-rs/tui/src/status_indicator_widget.rs:1-10]()

## Domain Terms Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Compaction** | The process of summarizing old conversation history to stay within LLM token limits. | [codex-rs/core/src/session/turn_context.rs:1-10]() |
| **Harness** | A specific prompt template or behavioral wrapper for a model (e.g., `claude-code`, `swe-agent`). | [codex-rs/core/src/config/mod.rs:87-87]() |
| **Guardian** | A specialized sub-agent that reviews proposed actions for security or policy violations. | [codex-rs/protocol/src/protocol.rs:75-75]() |
| **Skill** | A high-level abstraction for a set of tools or capabilities, often defined in `SKILL.md`. | [codex-rs/core-skills/src/lib.rs:1-10]() |
| **App Server** | The background daemon that manages sessions and provides a JSON-RPC API for clients. | [codex-rs/app-server/README.md:1-10]() |
| **Backtrack** | The logic used to "undo" parts of a conversation or return to a previous state. | [codex-rs/tui/src/app_backtrack.rs:1-10]() |
| **Feature Flag** | A mechanism to enable or disable specific functionalities, often controlled via configuration. | [codex-rs/features/src/lib.rs:1-10]() |
| **StateRuntime** | The component responsible for managing the SQLite database for persistent session data. | [codex-rs/state/src/lib.rs:1-10]() |
| **MultitoolCli** | The main entry point for the command-line interface, dispatching to various subcommands. | [codex-rs/cli/src/main.rs:109-124]() |

Sources: [codex-rs/core/src/session/turn_context.rs](), [codex-rs/core/src/config/mod.rs](), [codex-rs/protocol/src/protocol.rs](), [codex-rs/core-skills/src/lib.rs](), [codex-rs/app-server/README.md](), [codex-rs/tui/src/app_backtrack.rs](), [codex-rs/features/src/lib.rs](), [codex-rs/state/src/lib.rs](), [codex-rs/cli/src/main.rs]()