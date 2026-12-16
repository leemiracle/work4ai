<!-- source: DeepWiki mcp.deepwiki.com · repo openai/codex · page 10 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/app-server/src/bespoke_event_handling.rs](codex-rs/app-server/src/bespoke_event_handling.rs)
- [codex-rs/config/src/config_toml.rs](codex-rs/config/src/config_toml.rs)
- [codex-rs/config/src/profile_toml.rs](codex-rs/config/src/profile_toml.rs)
- [codex-rs/config/src/schema.rs](codex-rs/config/src/schema.rs)
- [codex-rs/config/src/types.rs](codex-rs/config/src/types.rs)
- [codex-rs/core-api/src/lib.rs](codex-rs/core-api/src/lib.rs)
- [codex-rs/core/config.schema.json](codex-rs/core/config.schema.json)
- [codex-rs/core/src/codex_delegate.rs](codex-rs/core/src/codex_delegate.rs)
- [codex-rs/core/src/codex_delegate_tests.rs](codex-rs/core/src/codex_delegate_tests.rs)
- [codex-rs/core/src/codex_thread.rs](codex-rs/core/src/codex_thread.rs)
- [codex-rs/core/src/compact.rs](codex-rs/core/src/compact.rs)
- [codex-rs/core/src/compact_remote_v2.rs](codex-rs/core/src/compact_remote_v2.rs)
- [codex-rs/core/src/compact_remote_v2_attempt.rs](codex-rs/core/src/compact_remote_v2_attempt.rs)
- [codex-rs/core/src/compact_tests.rs](codex-rs/core/src/compact_tests.rs)
- [codex-rs/core/src/config/config_tests.rs](codex-rs/core/src/config/config_tests.rs)
- [codex-rs/core/src/config/mod.rs](codex-rs/core/src/config/mod.rs)
- [codex-rs/core/src/function_tool.rs](codex-rs/core/src/function_tool.rs)
- [codex-rs/core/src/lib.rs](codex-rs/core/src/lib.rs)
- [codex-rs/core/src/session/handlers.rs](codex-rs/core/src/session/handlers.rs)
- [codex-rs/core/src/session/mod.rs](codex-rs/core/src/session/mod.rs)
- [codex-rs/core/src/session/session.rs](codex-rs/core/src/session/session.rs)
- [codex-rs/core/src/session/tests.rs](codex-rs/core/src/session/tests.rs)
- [codex-rs/core/src/session/tests/guardian_tests.rs](codex-rs/core/src/session/tests/guardian_tests.rs)
- [codex-rs/core/src/session/turn.rs](codex-rs/core/src/session/turn.rs)
- [codex-rs/core/src/session/turn_context.rs](codex-rs/core/src/session/turn_context.rs)
- [codex-rs/core/src/state/turn.rs](codex-rs/core/src/state/turn.rs)
- [codex-rs/core/src/tasks/compact.rs](codex-rs/core/src/tasks/compact.rs)
- [codex-rs/core/src/tasks/mod.rs](codex-rs/core/src/tasks/mod.rs)
- [codex-rs/core/src/tasks/regular.rs](codex-rs/core/src/tasks/regular.rs)
- [codex-rs/core/src/tasks/review.rs](codex-rs/core/src/tasks/review.rs)
- [codex-rs/core/src/thread_manager.rs](codex-rs/core/src/thread_manager.rs)
- [codex-rs/core/src/thread_manager_tests.rs](codex-rs/core/src/thread_manager_tests.rs)
- [codex-rs/core/src/tools/code_mode/delegate.rs](codex-rs/core/src/tools/code_mode/delegate.rs)
- [codex-rs/core/src/tools/code_mode/delegate_tests.rs](codex-rs/core/src/tools/code_mode/delegate_tests.rs)
- [codex-rs/core/src/tools/code_mode/execute_handler.rs](codex-rs/core/src/tools/code_mode/execute_handler.rs)
- [codex-rs/core/src/tools/code_mode/mod.rs](codex-rs/core/src/tools/code_mode/mod.rs)
- [codex-rs/core/src/tools/code_mode/telemetry.rs](codex-rs/core/src/tools/code_mode/telemetry.rs)
- [codex-rs/core/src/tools/code_mode/wait_handler.rs](codex-rs/core/src/tools/code_mode/wait_handler.rs)
- [codex-rs/core/src/tools/context.rs](codex-rs/core/src/tools/context.rs)
- [codex-rs/core/src/tools/context_tests.rs](codex-rs/core/src/tools/context_tests.rs)
- [codex-rs/core/src/tools/handlers/dynamic.rs](codex-rs/core/src/tools/handlers/dynamic.rs)
- [codex-rs/core/src/tools/handlers/dynamic_tests.rs](codex-rs/core/src/tools/handlers/dynamic_tests.rs)
- [codex-rs/core/src/tools/handlers/mcp.rs](codex-rs/core/src/tools/handlers/mcp.rs)
- [codex-rs/core/src/tools/handlers/mcp_search_tests.rs](codex-rs/core/src/tools/handlers/mcp_search_tests.rs)
- [codex-rs/core/src/tools/handlers/tool_search.rs](codex-rs/core/src/tools/handlers/tool_search.rs)
- [codex-rs/core/src/tools/parallel.rs](codex-rs/core/src/tools/parallel.rs)
- [codex-rs/core/src/tools/registry.rs](codex-rs/core/src/tools/registry.rs)
- [codex-rs/core/src/tools/registry_tests.rs](codex-rs/core/src/tools/registry_tests.rs)
- [codex-rs/core/src/tools/router.rs](codex-rs/core/src/tools/router.rs)
- [codex-rs/core/src/tools/router_tests.rs](codex-rs/core/src/tools/router_tests.rs)
- [codex-rs/core/src/tools/spec_plan.rs](codex-rs/core/src/tools/spec_plan.rs)
- [codex-rs/core/src/tools/spec_plan_strict_third_party_tests.rs](codex-rs/core/src/tools/spec_plan_strict_third_party_tests.rs)
- [codex-rs/core/src/tools/spec_plan_tests.rs](codex-rs/core/src/tools/spec_plan_tests.rs)
- [codex-rs/core/src/tools/tool_dispatch_trace_tests.rs](codex-rs/core/src/tools/tool_dispatch_trace_tests.rs)
- [codex-rs/core/tests/suite/app_tool_exposure.rs](codex-rs/core/tests/suite/app_tool_exposure.rs)
- [codex-rs/core/tests/suite/app_tool_exposure_strict_tests.rs](codex-rs/core/tests/suite/app_tool_exposure_strict_tests.rs)
- [codex-rs/core/tests/suite/compact.rs](codex-rs/core/tests/suite/compact.rs)
- [codex-rs/core/tests/suite/dynamic_tool_cancellation.rs](codex-rs/core/tests/suite/dynamic_tool_cancellation.rs)
- [codex-rs/core/tests/suite/scenarios.rs](codex-rs/core/tests/suite/scenarios.rs)
- [codex-rs/core/tests/suite/scenarios_strict_3p_cache.rs](codex-rs/core/tests/suite/scenarios_strict_3p_cache.rs)
- [codex-rs/core/tests/suite/snapshots/all__suite__scenarios__strict_3p_cache__strict_3p_mcp_catalog_cache.snap](codex-rs/core/tests/suite/snapshots/all__suite__scenarios__strict_3p_cache__strict_3p_mcp_catalog_cache.snap)
- [codex-rs/features/src/feature_configs.rs](codex-rs/features/src/feature_configs.rs)
- [codex-rs/features/src/lib.rs](codex-rs/features/src/lib.rs)
- [codex-rs/features/src/tests.rs](codex-rs/features/src/tests.rs)
- [codex-rs/protocol/src/protocol.rs](codex-rs/protocol/src/protocol.rs)
- [codex-rs/rollout-trace/README.md](codex-rs/rollout-trace/README.md)
- [codex-rs/rollout-trace/src/tool_dispatch.rs](codex-rs/rollout-trace/src/tool_dispatch.rs)
- [codex-rs/thread-manager-sample/src/main.rs](codex-rs/thread-manager-sample/src/main.rs)
- [codex-rs/tui/src/local_settings.rs](codex-rs/tui/src/local_settings.rs)
- [codex-rs/tui/src/local_settings_tests.rs](codex-rs/tui/src/local_settings_tests.rs)

</details>



## Purpose and Scope

This page defines codebase-specific terms, jargon, abbreviations, and architectural entities used throughout the Codex system. It serves as a technical reference for onboarding engineers to understand the mapping between conceptual system components and their concrete implementations in Rust.

Sources: [codex-rs/protocol/src/protocol.rs:1-4]()

---

## Core System Entities

### Codex / Session
The primary agent engine that manages the lifecycle of a session. It coordinates model interactions, tool execution, and state persistence.
- **Implementation**: `Session` is the primary handle for managing individual conversation logic, turn execution, and state transitions [codex-rs/core/src/session/session.rs:74-121]().
- **Data Flow**: It processes model interactions and manages the submission queue/event stream loop asynchronously [codex-rs/protocol/src/protocol.rs:1-4]().

Sources: [codex-rs/core/src/session/session.rs:74-121](), [codex-rs/protocol/src/protocol.rs:1-4]()

### Thread
A logical conversation container. A single Codex session can manage multiple threads, including a primary chat thread and sub-agent threads for specialized tasks like review or research.
- **Implementation**: Managed by thread infrastructure (`ThreadManager`), which handles spawning, resuming, and forking conversation branches [codex-rs/core/src/thread_manager.rs:1-5]() [codex-rs/core/src/thread_manager.rs:82-82]().
- **Identification**: Referenced by `ThreadId`, a unique conversation branch identifier [codex-rs/protocol/src/protocol.rs:22-22]().

Sources: [codex-rs/core/src/thread_manager.rs:1-5](), [codex-rs/core/src/thread_manager.rs:82-82](), [codex-rs/protocol/src/protocol.rs:22-22]()

### Turn
A single interaction in a conversation, usually composed of a user input followed by the agent's response.
- **Context Management**: Encapsulated in structures like `TurnEnvironment` and step settings, which manage the working directory, injected prompt fragments, and override metadata [codex-rs/core/src/session/turn.rs:48-52](), [codex-rs/core/src/session/mod.rs:59-62]().
- **Environment Selection**: Controlled by `TurnEnvironmentSelection`, enabling the agent to target different execution environments or sandboxes [codex-rs/protocol/src/protocol.rs:111-111]().

Sources: [codex-rs/core/src/session/turn.rs:48-52](), [codex-rs/core/src/session/mod.rs:59-62](), [codex-rs/protocol/src/protocol.rs:111-111]()

### Op (Operation) / Submission
An atomic command sent from frontend to the core engine, representing user intents or control commands.
- **Implementation**: Codex uses an asynchronous communication pattern via submission queues and event streams [codex-rs/protocol/src/protocol.rs:1-5]().
- **Turn Input**: `TurnInputSubmission` structures the payload for initiating or steering conversation turns [codex-rs/protocol/src/protocol.rs:69-69]().

Sources: [codex-rs/protocol/src/protocol.rs:1-5](), [codex-rs/protocol/src/protocol.rs:69-69]()

### EventMsg / ServerNotification
The communication mechanism from the core engine to clients. It streams granular updates like token generation, tool invocations, and error reports.
- **Implementation**: Core events are translated into JSON-RPC notifications via bespoke event handling and message processing in the App Server [codex-rs/protocol/src/protocol.rs:116-116]().

Sources: [codex-rs/protocol/src/protocol.rs:116-116]()

---

## Architectural Mapping: Natural Language to Code

These diagrams bridge user-facing concepts in natural language to the exact code entities responsible for them.

### User Interaction to Code Entity Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserMsg[""Run ls in this directory""]
        Approval[""Yes, I approve the shell command""]
        SlashCmd[""/review this PR""]
    end

    subgraph "CodeEntitySpace"
        OpSubmit["TurnInputSubmission"]
        OpApprove["AskForApproval"]
        CodexEngine["Session"]
        ParsedCmd["ParsedCommand"]
        ShellHandler["ExecCommandHandler"]
    end

    UserMsg -->|"TUI/CLI Input"| OpSubmit
    Approval -->|"UI Approval Prompt"| OpApprove
    SlashCmd -->|"SlashCommand Parser"| ParsedCmd
    
    OpSubmit --> CodexEngine
    OpApprove --> CodexEngine
    ParsedCmd --> CodexEngine
    CodexEngine --> ShellHandler
```
**Explanation:**  
- Natural language inputs like user commands or approvals are parsed and wrapped as protocol operations (`TurnInputSubmission`, `AskForApproval`).  
- These operations enter the `Session` engine, which manages session state, model calls, and dispatch.  
- Inside the engine, specialized handlers like `ExecCommandHandler` execute the actual commands, e.g., running shell commands.

Sources: [codex-rs/protocol/src/protocol.rs:69-69](), [codex-rs/codex-rs/core/src/codex_thread.rs:46-46](), [codex-rs/core/src/session/session.rs:74-121](), [codex-rs/protocol/src/protocol.rs:59-59](), [codex-rs/core/src/session/tests.rs:142-142]()

### System Component to Code Entity Mapping
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        History["Conversation History"]
        Sandbox["Security Sandbox"]
        ToolReg["Tool Registry"]
        AgentRole["Agent Roles"]
    end

    subgraph "CodeEntitySpace"
        RolloutRecorder["RolloutRecorder"]
        FileSystemSandboxPolicy["FileSystemSandboxPolicy"]
        ToolRegistry["ToolRegistry"]
        AgentRoleToml["AgentRoleToml"]
    end

    History --- RolloutRecorder
    Sandbox --- FileSystemSandboxPolicy
    ToolReg --- ToolRegistry
    AgentRole --- AgentRoleToml
```
**Explanation:**  
- Conversation histories are persisted and managed by `RolloutRecorder` for replay and state recovery.  
- Sandbox enforcement for filesystem and network permissions is implemented via `FileSystemSandboxPolicy`.  
- Tools are registered and configured in `ToolRegistry`.  
- Agent roles governing agent capabilities and behavior are defined and parsed into structured config representations.

Sources: [codex-rs/core/src/session/tests.rs:131-131](), [codex-rs/protocol/src/protocol.rs:119-119](), [codex-rs/core/src/session/tests.rs:48-48](), [codex-rs/core/config.schema.json:9-33]()

---

## Technical Terms & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Active Turn** | The turn currently in execution by the agent engine, managing the ongoing interaction. | [codex-rs/core/src/session/tests.rs:133-133]() |
| **Bespoke Event** | Specialized custom event transformations performed by the App Server to convert core events into frontend notifications. | [codex-rs/protocol/src/protocol.rs:114-114]() |
| **Compaction** | Process of summarizing conversation history to fit within token limits, performed both locally and remotely. | [codex-rs/core/src/session/turn.rs:12-15]() |
| **Elicitation** | Request to the user for credentials or configuration to enable features or server access, e.g., MCP server login. | [codex-rs/protocol/src/protocol.rs:23-24]() |
| **Guardian** | A risk-assessing sub-agent that intercepts tool calls to review for possible denial or approval before execution. | [codex-rs/protocol/src/protocol.rs:95-102]() |
| **MCP (Model Context Protocol)** | Protocol to integrate external servers exposing tools and resources, enabling richer model context and tooling. | [codex-rs/core/src/thread_manager.rs:29-29]() |
| **Rollout** | An append-only event log capturing the entire history of a session for replay, analysis, and recovery. | [codex-rs/core/src/session/tests.rs:131-131]() |
| **Sandbox** | OS-level sandboxing/enforcement mechanisms (Landlock, Seatbelt, Windows Token) used to isolate tool execution environments. | [codex-rs/protocol/src/protocol.rs:119-119]() |
| **Skill** | Modular sets of tools and instructions developed under `.codex/skills` directory, injected into agent context. | [codex-rs/core/src/session/turn.rs:128-132]() |
| **App Server** | The JSON-RPC interface for IDE integration and remote session management. | [codex-rs/core/src/session/session.rs:14-14]() |
| **Unified Exec** | System managing background execution processes and terminal sessions for tools requesting shell execution. | [codex-rs/core/src/session/session.rs:74-121]() |

Sources: [codex-rs/core/src/session/tests.rs:133-133](), [codex-rs/protocol/src/protocol.rs:114-114](), [codex-rs/core/src/session/turn.rs:12-15](), [codex-rs/protocol/src/protocol.rs:23-24](), [codex-rs/protocol/src/protocol.rs:95-102](), [codex-rs/core/src/thread_manager.rs:29-29](), [codex-rs/protocol/src/protocol.rs:119-119](), [codex-rs/core/src/session/turn.rs:128-132](), [codex-rs/core/src/session/session.rs:14-14](), [codex-rs/core/src/session/session.rs:74-121]()

---

## Data Flow: Event Processing Pipeline

Codex adopts an asynchronous event-driven pattern with several stages translating core runtime events into frontend notifications.

### Event Processing Sequence
```mermaid
sequenceDiagram
    participant Core as "Session"
    participant AppServer as "AppServer"
    participant MessageProcessor as "MessageProcessor"

    Core->>AppServer: "Emits ResponseEvent"
    AppServer->>MessageProcessor: "Transform event based on type and context"
    MessageProcessor->>Client: "Dispatch notifications over protocol"
```

**Explanation:**  
- The core engine emits raw protocol events reflecting changes to conversation state.  
- AppServer applies translations converting internal events into domain-specific notifications.  
- Notifications are dispatched over the protocol layers to clients for rendering or interaction.

Sources: [codex-rs/core/src/session/session.rs:74-85]()

---

## Configuration Terms

| Term | Description | Code Pointer |
| :--- | :--- | :--- |
| **Config Layer** | A single configuration input source (CLI args, env vars, config files) combined into stacks managed by config loaders. | [codex-rs/core/src/config/mod.rs:12-14]() |
| **Managed Features** | Feature flags controlling capabilities at runtime; staged gradual rollout and toggling. | [codex-rs/core/src/session/mod.rs:29-29]() |
| **Personality** | A model behavior modifier adjusting tone or style (e.g., "concise"). | [codex-rs/protocol/src/protocol.rs:29-29]() |
| **Permission Profile** | Defines granted permissions (filesystem, network) for sessions, restricting tool capabilities. | [codex-rs/protocol/src/protocol.rs:51-51]() |
| **Auth Mode** | Method of authentication with external providers (e.g., API key, ChatGPT OAuth). | [codex-rs/core/src/config/mod.rs:82-82]() |
| **Trust Level** | User or project trust categorization influencing allowed automations. | [codex-rs/core/src/config/mod.rs:119-119]() |

Sources: [codex-rs/core/src/config/mod.rs:12-14](), [codex-rs/core/src/session/mod.rs:29-29](), [codex-rs/protocol/src/protocol.rs:29-29](), [codex-rs/protocol/src/protocol.rs:51-51](), [codex-rs/core/src/config/mod.rs:82-82](), [codex-rs/core/src/config/mod.rs:119-119]()