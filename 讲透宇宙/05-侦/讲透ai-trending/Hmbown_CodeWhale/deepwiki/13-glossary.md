<!-- source: DeepWiki mcp.deepwiki.com · repo Hmbown/CodeWhale · page 13 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.ja-JP.md](README.ja-JP.md)
- [README.md](README.md)
- [README.vi.md](README.vi.md)
- [README.zh-CN.md](README.zh-CN.md)
- [crates/tui/CHANGELOG.md](crates/tui/CHANGELOG.md)
- [crates/tui/locales/en.json](crates/tui/locales/en.json)
- [crates/tui/locales/es-419.json](crates/tui/locales/es-419.json)
- [crates/tui/locales/ja.json](crates/tui/locales/ja.json)
- [crates/tui/locales/ko.json](crates/tui/locales/ko.json)
- [crates/tui/locales/pt-BR.json](crates/tui/locales/pt-BR.json)
- [crates/tui/locales/vi.json](crates/tui/locales/vi.json)
- [crates/tui/locales/zh-Hans.json](crates/tui/locales/zh-Hans.json)
- [crates/tui/locales/zh-Hant.json](crates/tui/locales/zh-Hant.json)
- [crates/tui/src/commands/groups/core/workflow.rs](crates/tui/src/commands/groups/core/workflow.rs)
- [crates/tui/src/commands/mod.rs](crates/tui/src/commands/mod.rs)
- [crates/tui/src/config_ui.rs](crates/tui/src/config_ui.rs)
- [crates/tui/src/core/engine.rs](crates/tui/src/core/engine.rs)
- [crates/tui/src/core/engine/context.rs](crates/tui/src/core/engine/context.rs)
- [crates/tui/src/core/engine/tests.rs](crates/tui/src/core/engine/tests.rs)
- [crates/tui/src/core/engine/tool_catalog.rs](crates/tui/src/core/engine/tool_catalog.rs)
- [crates/tui/src/core/engine/turn_loop.rs](crates/tui/src/core/engine/turn_loop.rs)
- [crates/tui/src/core/ops.rs](crates/tui/src/core/ops.rs)
- [crates/tui/src/localization.rs](crates/tui/src/localization.rs)
- [crates/tui/src/prompts.rs](crates/tui/src/prompts.rs)
- [crates/tui/src/prompts/approvals/auto.md](crates/tui/src/prompts/approvals/auto.md)
- [crates/tui/src/prompts/approvals/never.md](crates/tui/src/prompts/approvals/never.md)
- [crates/tui/src/prompts/approvals/suggest.md](crates/tui/src/prompts/approvals/suggest.md)
- [crates/tui/src/prompts/compact.md](crates/tui/src/prompts/compact.md)
- [crates/tui/src/prompts/modes/agent.md](crates/tui/src/prompts/modes/agent.md)
- [crates/tui/src/prompts/modes/operate.md](crates/tui/src/prompts/modes/operate.md)
- [crates/tui/src/prompts/modes/plan.md](crates/tui/src/prompts/modes/plan.md)
- [crates/tui/src/prompts/modes/yolo.md](crates/tui/src/prompts/modes/yolo.md)
- [crates/tui/src/prompts/personalities/calm.md](crates/tui/src/prompts/personalities/calm.md)
- [crates/tui/src/runtime_threads.rs](crates/tui/src/runtime_threads.rs)
- [crates/tui/src/tools/subagent/mod.rs](crates/tui/src/tools/subagent/mod.rs)
- [crates/tui/src/tools/subagent/tests.rs](crates/tui/src/tools/subagent/tests.rs)
- [crates/tui/src/tui/app.rs](crates/tui/src/tui/app.rs)
- [crates/tui/src/tui/approval.rs](crates/tui/src/tui/approval.rs)
- [crates/tui/src/tui/footer_ui.rs](crates/tui/src/tui/footer_ui.rs)
- [crates/tui/src/tui/setup/mod.rs](crates/tui/src/tui/setup/mod.rs)
- [crates/tui/src/tui/sidebar.rs](crates/tui/src/tui/sidebar.rs)
- [crates/tui/src/tui/ui.rs](crates/tui/src/tui/ui.rs)
- [crates/tui/src/tui/ui/tests.rs](crates/tui/src/tui/ui/tests.rs)
- [crates/tui/src/tui/underwater.rs](crates/tui/src/tui/underwater.rs)
- [crates/tui/src/tui/widgets/mod.rs](crates/tui/src/tui/widgets/mod.rs)
- [docs/MODES.md](docs/MODES.md)
- [docs/SUBAGENTS.md](docs/SUBAGENTS.md)
- [docs/TOOL_SURFACE.md](docs/TOOL_SURFACE.md)
- [web/lib/facts.generated.ts](web/lib/facts.generated.ts)

</details>



This page defines the core terminology, technical jargon, and domain-specific concepts used throughout the CodeWhale codebase. It serves as a bridge between the natural language descriptions in documentation and the specific data structures and functions in the source code.

## Core Concepts

### The Engine
The background coordinator for all LLM interactions. It manages the lifecycle of a conversation, tool execution, and state persistence.
*   **Engine**: The main orchestrator struct that runs the background loop. Defined in [crates/tui/src/core/engine.rs:196-220]().
*   **EngineHandle**: The public interface used by the TUI or API to send operations (`Op`) to the engine. [crates/tui/src/core/engine.rs:59-59]().
*   **Turn Loop**: The state machine that manages a single exchange with the LLM, including pre-flight checks, streaming response handling, and recursive tool calls. Implemented in `handle_deepseek_turn`. [crates/tui/src/core/engine.rs:3-9]().
*   **Op**: Operations sent to the engine to steer its behavior (e.g., `UserMessage`, `Cancel`, `Purge`). [crates/tui/src/core/ops.rs:61-61]().

Sources: [crates/tui/src/core/engine.rs:1-60](), [crates/tui/src/core/ops.rs:61-75]()

### The Constitution
A hierarchical set of rules that governs agent behavior and provides a "Hierarchy of Law" for resolving conflicting instructions.
*   **Constitution**: The global ruleset loaded as a composable layer. Managed via `/constitution` command. [crates/tui/src/localization.rs:208-208]().
*   **PromptSessionContext**: A struct carrying the runtime metadata required to assemble a specific prompt, including locale, model ID, and memory blocks. [crates/tui/src/prompts.rs:18-50]().
*   **Hierarchy of Law**: The nine-tier framework (Constitution, Case Command, Local Law, etc.) described in the base prompt. [README.md:64-66]().

Sources: [crates/tui/src/prompts.rs:18-50](), [crates/tui/src/localization.rs:208-208](), [README.md:64-66]()

### Operational Modes
The system operates in distinct modes that restrict the available tool surface and approval requirements.
*   **Plan**: Read-only strategy and exploration mode. [crates/tui/src/tui/app.rs:171-171]().
*   **Agent**: The standard implementation mode (formerly "Act"). [crates/tui/src/tui/app.rs:166-166]().
*   **Operate**: Orchestration mode focused on sub-agent fan-out and delegation. [crates/tui/src/tui/app.rs:172-172]().
*   **YOLO**: Legacy compatibility alias; resolves to `Agent` mode with bypassed approvals. [crates/tui/src/tui/app.rs:170-170]().

Sources: [crates/tui/src/tui/app.rs:164-173](), [CHANGELOG.md:165-173]()

## Technical Jargon & Abbreviations

| Term | Definition | Relevant Code |
| :--- | :--- | :--- |
| **ACP** | Agent Control Protocol. A JSON-RPC stdio adapter for editors. | [README.md:67-69]() |
| **LSP** | Language Server Protocol. Used for post-edit diagnostics and hooks. | [crates/tui/src/tui/ui.rs:62-62]() |
| **MCP** | Model Context Protocol. Standard for external tool integration. | [crates/tui/src/core/engine.rs:34-34]() |
| **RLM** | Recursive Language Model. Persistent Python REPL sessions. | [crates/tui/src/tui/ui.rs:108-108]() |
| **TUI** | Terminal User Interface. The primary interactive interface. | [crates/tui/src/tui/ui.rs:1-1]() |
| **NIM** | NVIDIA Inference Microservices. A supported LLM provider. | [README.md:52-53]() |
| **Underwater** | The 0.8.68 TUI redesign featuring a unified ledger and "ombre" aesthetics. | [CHANGELOG.md:17-23]() |

Sources: [crates/tui/src/tui/ui.rs:1-110](), [CHANGELOG.md:17-23](), [README.md:52-69]()

## System Architecture Diagrams

### From Intent to Execution (Natural Language to Code)
This diagram maps how a user's natural language request is transformed into specific code entities and executed.

```mermaid
graph TD
    User["User Input (Natural Language)"] -->|"/submit"| App["App::handle_action"]
    App["crates/tui/src/tui/app.rs"] -->|Op::UserMessage| Engine["Engine::run_loop"]
    Engine["crates/tui/src/core/engine.rs"] -->|TurnContext| Turn["handle_deepseek_turn"]
    Turn -->|PromptAssembly| Prompt["prompts::compose_prompt"]
    Prompt["crates/tui/src/prompts.rs"] -->|SystemPrompt| Client["DeepSeekClient::create_message"]
    Client["crates/tui/src/client.rs"] -->|Delta Stream| Event["EngineEvent::MessageDelta"]
    
    subgraph "Code Entity Space"
        App
        Engine
        Prompt
        Client
    end
```
Sources: [crates/tui/src/core/engine.rs:1-60](), [crates/tui/src/prompts.rs:1-50](), [crates/tui/src/tui/app.rs:1-173]()

### Context & Persistence Model
How the system manages the conversation history and project context across memory and disk.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Transcript["Chat Transcript"]
        Plan["Project Strategy"]
        Context["Context Window"]
        Handoff["Handoff Artifact"]
    end

    subgraph "Code Entity Space"
        HistoryCell["HistoryCell (crates/tui/src/tui/history.rs)"]
        Compactor["compact_messages_safe (crates/tui/src/compaction.rs)"]
        RuntimeThreadManager["RuntimeThreadManager (crates/tui/src/runtime_threads.rs)"]
        HandoffPath[".codewhale/handoff.md"]
        SeamManager["SeamManager (crates/tui/src/seam_manager.rs)"]
    end

    Transcript --> HistoryCell
    HistoryCell --> RuntimeThreadManager
    Context --> Compactor
    Compactor --> SeamManager
    Handoff --> HandoffPath
```
Sources: [crates/tui/src/prompts.rs:73-73](), [crates/tui/src/core/engine.rs:27-45](), [crates/tui/src/tui/app.rs:30-31]()

## Domain Concepts

### Compaction
The process of reducing conversation history to fit within a model's context window.
*   **Logic**: Executed in the engine using `compact_messages_safe`. [crates/tui/src/core/engine.rs:27-29]().
*   **SeamManager**: Manages layered context and archived blocks during compaction. [crates/tui/src/core/engine.rs:45-45]().

Sources: [crates/tui/src/core/engine.rs:27-45]()

### Sub-Agents
Independent engine instances spawned to handle delegated tasks.
*   **SharedSubAgentManager**: Manages the fleet of background agents. [crates/tui/src/core/engine.rs:51-53]().
*   **Mailbox**: An event stream for inter-agent communication. [crates/tui/src/tools/subagent/mod.rs:51-53]().
*   **Resident Leases**: Mechanism for agents to hold exclusive locks on files to prevent conflicts. [crates/tui/src/tools/subagent/mod.rs:58-71]().
*   **SubAgentCheckpoint**: Step-by-step state persistence for recovery. [crates/tui/src/tools/subagent/mod.rs:120-128]().

Sources: [crates/tui/src/core/engine.rs:51-53](), [crates/tui/src/tools/subagent/mod.rs:51-128]()

### Working Set
The set of files currently active in the conversation context.
*   **WorkingSet Struct**: Tracks file changes and provides summaries for the system prompt. [crates/tui/src/core/engine.rs:64-64]().
*   **Summary Block**: Generated for the system prompt to describe the current repository state. [crates/tui/src/core/engine.rs:100-100]().

Sources: [crates/tui/src/core/engine.rs:64-100]()

### Fleet & Workflow
The control plane for durable multi-worker agent runs.
*   **Fleet**: Durable configuration layer managing worker roles and profiles. [CHANGELOG.md:51-54]().
*   **WhaleFlow**: Starlark-based workflow orchestration that plans bigger jobs into resumable lanes. [README.md:58-59]().

Sources: [CHANGELOG.md:51-54](), [README.md:58-59]()

## Configuration & Constants

*   **Default Model**: `DEFAULT_TEXT_MODEL` used in engine and app configuration. [crates/tui/src/tui/app.rs:18-19]().
*   **Handoff Path**: `.codewhale/handoff.md`. [crates/tui/src/prompts.rs:73-73]().
*   **Max Sub-agents**: `MAX_SUBAGENTS` constant for concurrency capping. [crates/tui/src/tools/subagent/mod.rs:28-28]().
*   **Response Budget**: `SUBAGENT_RESPONSE_MAX_TOKENS` (16,384) for tool call arguments. [crates/tui/src/tools/subagent/mod.rs:103-103]().

Sources: [crates/tui/src/tui/app.rs:18-19](), [crates/tui/src/prompts.rs:73-73](), [crates/tui/src/tools/subagent/mod.rs:28-103]()