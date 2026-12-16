<!-- source: DeepWiki mcp.deepwiki.com · repo Hmbown/CodeWhale · page 3 Core Engine & Turn Loop · fetched 2026-11-19 -->

# Core Engine & Turn Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui/src/core/engine.rs](crates/tui/src/core/engine.rs)
- [crates/tui/src/core/engine/context.rs](crates/tui/src/core/engine/context.rs)
- [crates/tui/src/core/engine/tests.rs](crates/tui/src/core/engine/tests.rs)
- [crates/tui/src/core/engine/tool_catalog.rs](crates/tui/src/core/engine/tool_catalog.rs)
- [crates/tui/src/core/engine/turn_loop.rs](crates/tui/src/core/engine/turn_loop.rs)
- [crates/tui/src/core/ops.rs](crates/tui/src/core/ops.rs)
- [crates/tui/src/runtime_threads.rs](crates/tui/src/runtime_threads.rs)

</details>



The **Core Engine** is the central orchestrator of CodeWhale, responsible for managing the lifecycle of LLM interactions, tool execution, and state persistence. It operates as a background task that communicates with the TUI or HTTP API via asynchronous channels, ensuring the interface remains responsive during long-running model "thinking" or tool execution phases [crates/tui/src/core/engine.rs:1-8]().

### System Architecture

The engine bridges the gap between **Natural Language Space** (user prompts, model reasoning) and **Code Entity Space** (files, shell commands, LSP diagnostics).

#### High-Level Component Flow
The following diagram illustrates how the `Engine` coordinates between the user and the underlying system resources.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Input"]
        LLM["LlmClient (DeepSeek/NIM/etc)"]
    end

    subgraph "Core Engine Space"
        EH["EngineHandle"]
        Engine["Engine Loop (spawn_engine)"]
        TC["TurnContext"]
        SM["Session / WorkingSet"]
    end

    subgraph "Code Entity Space"
        TR["ToolRegistry"]
        LSP["LspManager"]
        FS["File System"]
        Proc["SharedShellManager"]
    end

    User -->|Op::SendMessage| EH
    EH -->|mpsc| Engine
    Engine <-->|MessageRequest| LLM
    Engine -->|handle_deepseek_turn| TC
    TC -->|call| TR
    TR -->|exec| FS
    TR -->|exec| Proc
    Engine -->|post-edit hooks| LSP
    LSP -.->|diagnostics| SM
    SM -.->|context| Engine
```
Sources: [crates/tui/src/core/engine.rs:1-8](), [crates/tui/src/core/engine/turn_loop.rs:196-200](), [crates/tui/src/core/ops.rs:80-124](), [crates/tui/src/runtime_threads.rs:31-31]()

---

### Core Subsystems

The engine's functionality is partitioned into several specialized subsystems that handle the complexities of long-running agentic workflows.

#### 1. Engine Lifecycle & Event System
The `Engine` is initialized via `spawn_engine`, which returns an `EngineHandle` [crates/tui/src/runtime_threads.rs:31-31](). This handle allows the UI to send operations (`Op`) [crates/tui/src/core/ops.rs:80-124]() such as sending messages, canceling tasks, or "steering" the model mid-turn via `rx_steer` [crates/tui/src/core/engine/turn_loop.rs:240-250](). The engine emits `Event` variants [crates/tui/src/core/events.rs:32-32]() to provide real-time updates on message deltas, tool progress, and turn completion.

For details, see [Engine Lifecycle & Event System](#3.1).

#### 2. Turn Loop & Tool Execution
The `handle_deepseek_turn` [crates/tui/src/core/engine/turn_loop.rs:196-200]() function is the primary state machine. It manages the iterative process of:
1. Constructing the model request with current context and tools [crates/tui/src/core/engine/turn_loop.rs:1-6]().
2. Streaming the response with transparent retries for transient disconnects [crates/tui/src/core/engine/turn_loop.rs:1-6]().
3. Parsing and executing tool calls, including built-in advanced tools like `tool_search` [crates/tui/src/core/engine/tool_catalog.rs:28-29]() and `multi_tool_use.parallel` [crates/tui/src/core/engine/tool_catalog.rs:23-23]().
4. Resuming turns based on sub-agent completions [crates/tui/src/core/engine/turn_loop.rs:204-214]().

For details, see [Turn Loop & Tool Execution](#3.2).

#### 3. Session & Thread Persistence
CodeWhale uses a durable runtime based on `RuntimeThreadManager`. This system persists `ThreadRecord` [crates/tui/src/runtime_threads.rs:196-220](), `TurnRecord` [crates/tui/src/runtime_threads.rs:223-248](), and `TurnItemRecord` [crates/tui/src/runtime_threads.rs:251-274]() into a flat-file database structure. This allows for session recovery, forking threads, and detailed usage aggregation across multiple turns. It supports schema versioning to prevent silent mis-replays [crates/tui/src/runtime_threads.rs:130-130]().

For details, see [Session & Thread Persistence](#3.3).

#### 4. Context Management & Compaction
To stay within model token limits, the engine employs logic to track and summarize context. It monitors token usage and triggers compaction when thresholds are met, using `effective_max_output_tokens` [crates/tui/src/core/engine/context.rs:43-60]() to calculate budgets. It also handles surgical message removal via the purge system [crates/tui/src/core/engine.rs:42-42]() and manages tool output truncation to prevent context overflow [crates/tui/src/core/engine/context.rs:86-101]().

For details, see [Context Management & Compaction](#3.4).

---

### Engine State Mapping

The following diagram maps internal engine state structures to the code entities they manage within the workspace.

```mermaid
classDiagram
    class Engine {
        +Session session
        +LlmClient deepseek_client
        +SharedSubAgentManager subagent_manager
        +handle_deepseek_turn()
    }
    class Session {
        +Vec~Message~ messages
        +WorkingSet working_set
        +PathBuf workspace
    }
    class ThreadRecord {
        +String id
        +String model
        +PathBuf workspace
        +u32 schema_version
    }
    class ToolRegistry {
        +Vec~Tool~ tool_catalog
        +RuntimeToolServices services
    }

    Engine *-- Session : [crates/tui/src/core/engine.rs:73-73]()
    Engine *-- ThreadRecord : [crates/tui/src/runtime_threads.rs:196-220]()
    Engine *-- ToolRegistry : [crates/tui/src/core/engine.rs:60-60]()
```
Sources: [crates/tui/src/core/engine.rs:1-73](), [crates/tui/src/runtime_threads.rs:196-220](), [crates/tui/src/core/engine/turn_loop.rs:196-200]()

### Key Data Structures

| Struct | Purpose | File Reference |
| :--- | :--- | :--- |
| `Engine` | Main background coordinator and state owner. | [crates/tui/src/core/engine.rs:1-73]() |
| `Op` | Operations submitted to the engine (e.g., `SendMessage`). | [crates/tui/src/core/ops.rs:80-124]() |
| `ThreadRecord` | Persisted metadata for a conversation thread. | [crates/tui/src/runtime_threads.rs:196-220]() |
| `StructuredState` | Snapshot of parent state for forked sub-agents. | [crates/tui/src/core/engine.rs:80-88]() |
| `EngineEvent` | Events emitted by the engine to update the UI. | [crates/tui/src/core/events.rs:32-32]() |
| `TurnItemRecord` | Individual message or tool call record in a turn. | [crates/tui/src/runtime_threads.rs:251-274]() |
| `RuntimeThreadManager` | Manages durable thread lifecycle and persistence. | [crates/tui/src/runtime_threads.rs:1-10]() |

Sources: [crates/tui/src/core/engine.rs:1-88](), [crates/tui/src/runtime_threads.rs:1-274](), [crates/tui/src/core/ops.rs:80-124]()

---

