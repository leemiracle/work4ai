<!-- source: DeepWiki mcp.deepwiki.com · repo openinterpreter/openinterpreter · page 3 Core Agent Architecture · fetched 2026-11-13 -->

# Core Agent Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codex-rs/Cargo.lock](codex-rs/Cargo.lock)
- [codex-rs/Cargo.toml](codex-rs/Cargo.toml)
- [codex-rs/README.md](codex-rs/README.md)
- [codex-rs/app-server/Cargo.toml](codex-rs/app-server/Cargo.toml)
- [codex-rs/app-server/src/main.rs](codex-rs/app-server/src/main.rs)
- [codex-rs/app-server/src/transport.rs](codex-rs/app-server/src/transport.rs)
- [codex-rs/app-server/tests/suite/v2/connection_handling_websocket.rs](codex-rs/app-server/tests/suite/v2/connection_handling_websocket.rs)
- [codex-rs/cli/Cargo.toml](codex-rs/cli/Cargo.toml)
- [codex-rs/cli/src/debug_sandbox.rs](codex-rs/cli/src/debug_sandbox.rs)
- [codex-rs/cli/src/lib.rs](codex-rs/cli/src/lib.rs)
- [codex-rs/cli/src/main.rs](codex-rs/cli/src/main.rs)
- [codex-rs/core/Cargo.toml](codex-rs/core/Cargo.toml)
- [codex-rs/core/src/agent/control.rs](codex-rs/core/src/agent/control.rs)
- [codex-rs/core/src/agent/control_tests.rs](codex-rs/core/src/agent/control_tests.rs)
- [codex-rs/core/src/codex_delegate.rs](codex-rs/core/src/codex_delegate.rs)
- [codex-rs/core/src/codex_thread.rs](codex-rs/core/src/codex_thread.rs)
- [codex-rs/core/src/lib.rs](codex-rs/core/src/lib.rs)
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
- [codex-rs/exec/src/main.rs](codex-rs/exec/src/main.rs)
- [codex-rs/mcp-server/Cargo.toml](codex-rs/mcp-server/Cargo.toml)
- [codex-rs/mcp-server/src/main.rs](codex-rs/mcp-server/src/main.rs)
- [codex-rs/tools/src/tool_config.rs](codex-rs/tools/src/tool_config.rs)
- [codex-rs/tools/src/tool_config_tests.rs](codex-rs/tools/src/tool_config_tests.rs)
- [codex-rs/tui/Cargo.toml](codex-rs/tui/Cargo.toml)
- [codex-rs/tui/src/lib.rs](codex-rs/tui/src/lib.rs)
- [codex-rs/tui/src/main.rs](codex-rs/tui/src/main.rs)

</details>



The core of Open Interpreter (the `codex-rs/core` library) is designed around a multi-layered orchestration system that manages the lifecycle of conversational AI agents. It bridges high-level natural language interactions with low-level system execution, providing robust state management, history persistence, and multi-agent coordination.

## Core Components

The architecture is built upon four primary entities that manage the flow of data and control:

| Component | Responsibility |
| :--- | :--- |
| `ThreadManager` | The top-level entry point for managing all threads. It handles starting, resuming, and forking conversations. |
| `CodexThread` | A handle to a specific conversation. It provides the interface for submitting operations (`Op`) and receiving events. |
| `Session` | The internal engine of a thread. It maintains the event loop, manages tool execution, and coordinates between the model and the system. |
| `AgentControl` | The control plane for multi-agent operations, allowing sessions to spawn sub-agents and manage inter-agent communication. |

### System Logic to Code Entity Mapping

The following diagram illustrates how the conceptual "Natural Language Space" (where the user and model interact) is translated into the "Code Entity Space" within the Rust core.

**Diagram: Architectural Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Input"]
        Model["LLM Response"]
        Goal["User Goal"]
    end

    subgraph "Code Entity Space (codex-rs/core)"
        TM["ThreadManager [codex-rs/core/src/thread_manager.rs]"]
        CT["CodexThread [codex-rs/core/src/codex_thread.rs]"]
        S["Session [codex-rs/core/src/session/mod.rs]"]
        AC["AgentControl [codex-rs/core/src/agent/control.rs]"]
        ST["SessionState [codex-rs/core/src/session/mod.rs]"]
    end

    User -->|submit| CT
    CT -->|Op| S
    S -->|run_turn| ST
    Model -->|ResponseItem| S
    S -->|spawn_agent| AC
    AC -->|new_thread| TM
    Goal -->|GoalRuntimeEvent| CT
```
Sources: [codex-rs/core/src/thread_manager.rs:123-126](), [codex-rs/core/src/codex_thread.rs:28-32](), [codex-rs/core/src/agent/control.rs:95-109](), [codex-rs/core/src/session/mod.rs:34-49]()

---

## Thread and Session Lifecycle
The `ThreadManager` is responsible for the global state of all active and archived threads [codex-rs/core/src/thread_manager.rs:181-182](). It utilizes a `ThreadStore` to persist rollouts and metadata [codex-rs/core/src/thread_manager.rs:73-74](). A `Session` represents the active execution of a thread [codex-rs/core/src/session/session.rs:29-32](), holding `SessionServices` (tools, auth, models) and `SessionState` (history, rate limits) [codex-rs/core/src/session/session.rs:34-47]().

Turns are executed as `SessionTask` implementations, such as `RegularTask` for standard chat or `ReviewTask` for internal self-correction [codex-rs/core/src/tasks.rs:186-209]().

For details, see [Thread and Session Lifecycle](#3.1).

Sources: [codex-rs/core/src/thread_manager.rs:181-182](), [codex-rs/core/src/session/session.rs:29-47](), [codex-rs/core/src/tasks.rs:186-209]()

---

## Context Management and Compaction
Context is managed by the `ContextManager`, which maintains a history of `ResponseItem` entities [codex-rs/core/src/context_manager.rs:21-23](). To stay within model token limits, the system employs an automated compaction strategy. When the token limit is reached, a `CompactTask` is triggered to summarize or truncate history while preserving essential information like the system prompt and recent turns [codex-rs/core/src/compact_token_budget.rs:1-5]().

For details, see [Context Management and Compaction](#3.2).

Sources: [codex-rs/core/src/context_manager.rs:21-23](), [codex-rs/core/src/compact_token_budget.rs:1-5]()

---

## Model Client and API Communication
The `ModelClient` handles the abstraction over various LLM providers (OpenAI, Anthropic, Bedrock, etc.) [codex-rs/core/src/client.rs:1-3](). It transforms the internal `ContextManager` history into the provider-specific prompt format. Communication is typically handled via Server-Sent Events (SSE) or WebSockets, streaming `ResponseEvent` messages back to the `Session` loop for processing [codex-rs/core/src/client_common.rs:19-22]().

For details, see [Model Client and API Communication](#3.3).

Sources: [codex-rs/core/src/client.rs:1-3](), [codex-rs/core/src/client_common.rs:19-22]()

---

## Multi-Agent System
Open Interpreter supports a sophisticated multi-agent hierarchy managed by `AgentControl` [codex-rs/core/src/agent/control.rs:95-109](). Agents can spawn sub-agents to delegate complex tasks (e.g., an "Explorer" agent searching the web for a "Worker" agent) [codex-rs/core/src/agent/control.rs:59-65](). This system uses `InterAgentCommunication` envelopes to pass messages and control between threads [codex-rs/core/src/agent/control.rs:180-181]().

**Diagram: Multi-Agent Spawn Flow**
```mermaid
sequenceDiagram
    participant P as "Parent Session"
    participant AC as "AgentControl [codex-rs/core/src/agent/control.rs]"
    participant TM as "ThreadManager [codex-rs/core/src/thread_manager.rs]"
    participant C as "Child Session"

    P->>AC: spawn_agent(config, initial_op)
    AC->>TM: start_thread(config)
    TM-->>AC: NewThread (ThreadId)
    AC->>C: Initialize Session
    C-->>P: SubAgentSource Event
```
Sources: [codex-rs/core/src/agent/control.rs:169-183](), [codex-rs/core/src/codex_delegate.rs:65-74](), [codex-rs/core/src/thread_manager.rs:123-126]()

For details, see [Multi-Agent System](#3.4).

---

## Memories Subsystem
The memory system allows the agent to persist knowledge across different threads. It operates in a two-phase pipeline:
1.  **Extraction**: During or after a turn, a background task extracts key facts from the rollout [codex-rs/memories/write/src/lib.rs:1-5]().
2.  **Consolidation**: Facts are periodically merged into a global `MEMORY.md` file or a specialized vector store [codex-rs/memories/write/src/lib.rs:10-15]().

Relevant memories are then injected back into the system prompt of future turns to provide long-term continuity [codex-rs/memories/read/src/lib.rs:1-5]().

For details, see [Memories Subsystem](#3.5).

Sources: [codex-rs/memories/write/src/lib.rs:1-5](), [codex-rs/memories/write/src/lib.rs:10-15](), [codex-rs/memories/read/src/lib.rs:1-5]()

---

