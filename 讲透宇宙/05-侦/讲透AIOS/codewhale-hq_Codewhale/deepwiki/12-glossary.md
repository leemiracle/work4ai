<!-- source: DeepWiki mcp.deepwiki.com · repo codewhale-hq/Codewhale · page 12 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.es-419.md](README.es-419.md)
- [README.id.md](README.id.md)
- [README.ja-JP.md](README.ja-JP.md)
- [README.ko-KR.md](README.ko-KR.md)
- [README.md](README.md)
- [README.pt-BR.md](README.pt-BR.md)
- [README.ru.md](README.ru.md)
- [README.uk.md](README.uk.md)
- [README.vi.md](README.vi.md)
- [README.zh-CN.md](README.zh-CN.md)
- [crates/command-contract/src/facets.rs](crates/command-contract/src/facets.rs)
- [crates/command-contract/src/handler.rs](crates/command-contract/src/handler.rs)
- [crates/command-contract/src/lib.rs](crates/command-contract/src/lib.rs)
- [crates/command-contract/src/tests.rs](crates/command-contract/src/tests.rs)
- [crates/protocol/src/runtime/mod.rs](crates/protocol/src/runtime/mod.rs)
- [crates/tui/src/commands/contract.rs](crates/tui/src/commands/contract.rs)
- [crates/tui/src/commands/groups/session/control_test_support.rs](crates/tui/src/commands/groups/session/control_test_support.rs)
- [crates/tui/src/commands/groups/session/mod.rs](crates/tui/src/commands/groups/session/mod.rs)
- [crates/tui/src/commands/groups/session/relay.rs](crates/tui/src/commands/groups/session/relay.rs)
- [crates/tui/src/commands/groups/session/remote_control.rs](crates/tui/src/commands/groups/session/remote_control.rs)
- [crates/tui/src/commands/groups/session/remote_env.rs](crates/tui/src/commands/groups/session/remote_env.rs)
- [crates/tui/src/commands/groups/session/rename.rs](crates/tui/src/commands/groups/session/rename.rs)
- [crates/tui/src/commands/groups/session/resume.rs](crates/tui/src/commands/groups/session/resume.rs)
- [crates/tui/src/commands/groups/session/session.rs](crates/tui/src/commands/groups/session/session.rs)
- [crates/tui/src/commands/groups/session/title.rs](crates/tui/src/commands/groups/session/title.rs)
- [crates/tui/src/commands/mod.rs](crates/tui/src/commands/mod.rs)
- [crates/tui/src/core/engine.rs](crates/tui/src/core/engine.rs)
- [crates/tui/src/core/engine/tests.rs](crates/tui/src/core/engine/tests.rs)
- [crates/tui/src/core/engine/tests/test_cases_13.rs](crates/tui/src/core/engine/tests/test_cases_13.rs)
- [crates/tui/src/core/engine/tool_catalog.rs](crates/tui/src/core/engine/tool_catalog.rs)
- [crates/tui/src/core/engine/tool_catalog/tests.rs](crates/tui/src/core/engine/tool_catalog/tests.rs)
- [crates/tui/src/core/engine/turn_loop.rs](crates/tui/src/core/engine/turn_loop.rs)
- [crates/tui/src/core/events.rs](crates/tui/src/core/events.rs)
- [crates/tui/src/remote_control.rs](crates/tui/src/remote_control.rs)
- [crates/tui/src/runtime_api.rs](crates/tui/src/runtime_api.rs)
- [crates/tui/src/runtime_api/sessions.rs](crates/tui/src/runtime_api/sessions.rs)
- [crates/tui/src/runtime_api/tests.rs](crates/tui/src/runtime_api/tests.rs)
- [crates/tui/src/runtime_threads.rs](crates/tui/src/runtime_threads.rs)
- [crates/tui/src/runtime_threads/tests.rs](crates/tui/src/runtime_threads/tests.rs)
- [crates/tui/src/todo_snapshot.rs](crates/tui/src/todo_snapshot.rs)
- [crates/tui/src/tools/subagent/mod.rs](crates/tui/src/tools/subagent/mod.rs)
- [crates/tui/src/tools/subagent/tests.rs](crates/tui/src/tools/subagent/tests.rs)
- [crates/tui/src/tui/ui/dispatch.rs](crates/tui/src/tui/ui/dispatch.rs)
- [docs/RUNTIME_API.md](docs/RUNTIME_API.md)
- [docs/SUBAGENTS.md](docs/SUBAGENTS.md)
- [docs/TOOL_SURFACE.md](docs/TOOL_SURFACE.md)
- [docs/zh_hans/FLEET.md](docs/zh_hans/FLEET.md)
- [docs/zh_hans/SUBAGENTS.md](docs/zh_hans/SUBAGENTS.md)
- [docs/zh_hans/TOOL_LIFECYCLE.md](docs/zh_hans/TOOL_LIFECYCLE.md)

</details>



## Purpose and Scope

This page defines Codewhale-specific technical terms, architecture primitives, protocol abstractions, and domain concepts used across the workspace crates (`crates/cli`, `crates/tui`, `crates/runtime-threads`, `crates/command-contract`, `crates/models`, etc.). Each entry provides precise architectural descriptions, data flows, and code entity pointers to facilitate navigation of the codebase.

Sources: [README.md:1-134](), [docs/RUNTIME_API.md:1-40]()

---

## Core Architecture and Execution Terms

### Turn
A single conversational or execution iteration consisting of prompt construction, model streaming, tool planning, approval evaluation, and tool execution. Managed by the streaming turn loop.
- **Code Pointers**: `codewhale_core::request::PrimaryTurnRequest` [crates/tui/src/core/engine/turn_loop.rs:27](), `TurnSpec`, `TurnContext` [crates/tui/src/core/engine.rs:88](), `turn_loop` module [crates/tui/src/core/engine/turn_loop.rs:1-172]().

### Thread
A durable, replayable container for a sequence of turns, items, and events supporting persistence and crash recovery.
- **Code Pointers**: `RuntimeThreadManager`, `ThreadRecord`, `ThreadDetail` [crates/tui/src/runtime_threads.rs:1-77]().

### Receipt
An immutable audit trail recording file edits, command execution, web calls, and MCP operations performed during turns or sessions.
- **Code Pointers**: `ApprovalReceiptStore` [crates/tui/src/core/engine.rs:27](), `ReconciliationReceipt` [crates/tui/src/tools/subagent/mod.rs:94]().

### Facet
A modular capability or context injection slice (such as workspace paths, mode policies, or cost tracking) passed into command handlers without coupling them directly to the concrete TUI `App` state.
- **Code Pointers**: `CommandContexts`, `ContextParts` [crates/command-contract/src/handler.rs](), `facets.rs` [crates/command-contract/src/facets.rs]().

### Route
The resolved binding of an LLM provider and model identity, including capabilities, pricing quotes, and active context limits.
- **Code Pointers**: `ResolvedRuntimeRoute`, `ValidatedRuntimeRoute`, `resolve_runtime_route` [crates/tui/src/core/engine.rs:38-41]().

### Wire Format
The serialized communication schema and payload translation layer between Codewhale internal types and external LLM provider APIs (Anthropic, OpenAI, custom OpenAI-compatible).
- **Code Pointers**: `CodewhaleClient` [crates/tui/src/client.rs](), `codewhale_models` [crates/tui/src/core/engine.rs:70-74]().

Sources: [crates/tui/src/core/engine/turn_loop.rs:1-172](), [crates/tui/src/runtime_threads.rs:1-77](), [crates/command-contract/src/handler.rs](), [crates/tui/src/core/engine.rs:27-74]()

---

## Multi-Agent, Tooling, and Runtime Terms

### Fleet
The multi-agent orchestration subsystem that manages worker subprocesses, job rosters, and coordination ledgers.
- **Code Pointers**: `FleetManager`, `FleetExecutor`, `FleetLedgerState` [crates/tui/src/runtime_api.rs:59-67]().

### Lane
An isolated execution stream or profile context assigned to sub-agents or worker tasks running under specific sandboxing and resource limits.
- **Code Pointers**: `WorkerRuntimeProfile` [crates/tui/src/worker_profile.rs](), `SubAgentExecutionLimits` [crates/tui/src/tools/subagent/mod.rs:56]().

### Skill
A discoverable package of custom instructions and asset files (`SKILL.md`) that extends the agent's capabilities when loaded into the session.
- **Code Pointers**: `SkillStateStore` [crates/tui/src/runtime_api.rs:85]().

### MCP (Model Context Protocol)
An open protocol enabling agents to connect to external tool servers and resources via stdio, SSE, or streamable HTTP transports.
- **Code Pointers**: `McpPool`, `McpConfig` [crates/tui/src/core/engine.rs:34](), `McpSupervisorUpdate` [crates/tui/src/core/engine.rs:34]().

### ACP (Agent Client Protocol)
A standardized control and editing protocol spoken over stdio to integrate Codewhale directly into text editors like Zed.
- **Code Pointers**: `codewhale serve --acp` [docs/RUNTIME_API.md:11]().

### RLM (Recursive Language Model)
A runtime VM hosting system using `rquickjs` to execute JavaScript-based automation workflows and recursive prompt evaluations.
- **Code Pointers**: `rlm_host.rs` [crates/tui/src/core/engine/tests/rlm_host.rs:82]().

Sources: [crates/tui/src/runtime_api.rs:59-85](), [crates/tui/src/core/engine.rs:34](), [docs/RUNTIME_API.md:1-20](), [crates/tui/src/core/engine/tests/rlm_host.rs:82]()

---

## UI, Navigation, and Ambient Terms

### Hotbar
A quick-access interface bar located in the TUI displaying contextual key actions, mode toggles, and shortcut prompts.
- **Code Pointers**: TUI keybinding and action mapping modules (`crates/tui/src/tui/`).

### Work Surface
The primary layout panel in the TUI that renders active terminal outputs, background shell runners, agent cards, and workspace file viewers.
- **Code Pointers**: Work surface model and renderer implementations (`crates/tui/src/tui/`).

### Compaction
The automated context compression and survival contract mechanism that summarizes historical turns to respect token window ceilings.
- **Code Pointers**: `CompactionConfig`, `PreparedCompactionEnvelope`, `compact_messages_safe` [crates/tui/src/core/engine.rs:29]().

### Elevation
The process of transitioning a session or workflow through permission gates or trust boundaries into higher privilege levels.
- **Code Pointers**: Workflow gates and policy escalation handlers (`crates/tui/src/commands/groups/core/`).

### Pet Mode
An ambient visualizer mode that renders an animated ASCII/particle whale indicating agent progress and current activity states directly in the terminal.
- **Code Pointers**: TUI pet watch and shared animation schema modules (`crates/tui/src/tui/`).

### Constitution
The governance layer and project rule definition document injected into system prompts to guide agent behavioral guardrails.
- **Code Pointers**: `open_constitution_manager` [crates/tui/src/commands/mod.rs:68](), profile constitution tests [crates/tui/src/core/engine/tests/profile_constitution.rs]().

### Gate
An admission, approval, or execution boundary policy check that intercepts risky tool calls, shell commands, or workflow step transitions.
- **Code Pointers**: `admission_gates` [crates/tui/src/core/engine/tests/admission_gates.rs](), `FleetDenialGuard` [crates/tui/src/core/engine/turn_loop.rs:46]().

Sources: [crates/tui/src/core/engine.rs:29](), [crates/tui/src/commands/mod.rs:68](), [crates/tui/src/core/engine/turn_loop.rs:46]()

---

## Architectural Mapping Diagrams

The following diagrams bridge natural language system concepts to underlying Rust code entities and modules.

### Diagram 1: Core Execution & Data Flow
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        T["Turn"]
        Th["Thread"]
        R["Route"]
        WF["Wire Format"]
    end

    subgraph CodeSpace["Code Entity Space"]
        PT["codewhale_core::request::PrimaryTurnRequest"]
        RTM["runtime_threads::RuntimeThreadManager"]
        RR["route_runtime::ResolvedRuntimeRoute"]
        CC["client::CodewhaleClient"]
    end

    T --> PT
    Th --> RTM
    R --> RR
    WF --> CC
```
Sources: [crates/tui/src/core/engine/turn_loop.rs:27](), [crates/tui/src/runtime_threads.rs:1-77](), [crates/tui/src/core/engine.rs:38-41](), [crates/tui/src/client.rs]()

### Diagram 2: Orchestration, Protocols & Governance
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        F["Fleet"]
        Mcp["MCP"]
        Rlm["RLM"]
        Const["Constitution"]
        Gate["Gate"]
    end

    subgraph CodeSpace["Code Entity Space"]
        FM["fleet::manager::FleetManager"]
        MP["mcp::McpPool"]
        RH["core::engine::tests::rlm_host"]
        OCM["commands::groups::core::open_constitution_manager"]
        FDG["core::engine::turn_loop::FleetDenialGuard"]
    end

    F --> FM
    Mcp --> MP
    Rlm --> RH
    Const --> OCM
    Gate --> FDG
```
Sources: [crates/tui/src/runtime_api.rs:59-67](), [crates/tui/src/core/engine.rs:34](), [crates/tui/src/core/engine/tests/rlm_host.rs:82](), [crates/tui/src/commands/mod.rs:68](), [crates/tui/src/core/engine/turn_loop.rs:46]()