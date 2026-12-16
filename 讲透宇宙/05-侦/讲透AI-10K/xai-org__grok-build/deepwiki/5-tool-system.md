<!-- source: DeepWiki mcp.deepwiki.com · repo xai-org/grok-build · page 5 Tool System · fetched 2026-11-19 -->

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)

</details>



The Grok Build tool system provides a foundational framework bridging large language model (LLM) reasoning outputs with concrete system actions. It facilitates a unified, structured interface to invoke and execute tools either **locally** inside the main process or **remotely** in a sandboxed environment managed via the Computer Hub. This system ensures efficient, extensible, and safe execution of operations, integrating progress streaming, permission gating, and session tracking.

At a high level, the Tool System consists of four principal crates:

- **`xai-tool-protocol`**: Defines JSON-RPC-based wire formats, wire-level structures such as `ToolErrorWire`, `FrameSeq`, `McpBlock`, and streaming specifications to enable coherent tool communication between components [crates/common/xai-tool-protocol/src/lib.rs:1-20]().

- **`xai-tool-runtime`**: Offers Rust traits, types, and infrastructure to implement tools with strong type safety, argument schema validation, streaming result capabilities, and execution abstractions [crates/common/xai-tool-runtime/src/lib.rs:1-20]().

- **`xai-computer-hub-core`**: Hosts the core mechanism for tool discovery, registration, and dispatch orchestration via the `CompoundResolver` and support for local and remote transports managing tool execution endpoints [crates/common/xai-computer-hub-core/src/lib.rs:1-20]().

- **`xai-grok-tools`**: Contains concrete implementations of built-in tools designed for development workflows, e.g., `bash`, `read_file`, `grep`, `search_replace`, and interactive tools like `ask_user_question`, as well as higher-level task/subagent orchestration tools [crates/codegen/xai-grok-tools/src/lib.rs:1-20]().

---

## Tool Execution Architecture

The overall flow begins with a natural language prompt from the assistant that includes JSON tool call requests. These calls are parsed and prepared by the `SessionActor` (in `xai-grok-shell`), which then dispatches them through the `CompoundResolver`. The resolver determines if tools will run **locally** or be proxied **remotely**. Local execution is synchronous Rust calls, whereas remote execution happens over JSON-RPC connections managed by remote transport layers.

Tool outputs are typically streamed back incrementally using `ToolStream` frames, enabling real-time feedback such as command progress or partial results.

```mermaid
%% Diagram: Mapping Natural Language to Tool Execution Entities

graph TD
    subgraph "Natural Language Space"
        ALM["Assistant Message<br/>(JSON Tool Call)"]
    end

    subgraph "Shell Layer: xai-grok-shell"
        SA["SessionActor::execute_tool_calls"]
        PTC["PreparedToolCall"]
    end

    subgraph "Core Dispatch: xai-computer-hub-core"
        CR["CompoundResolver"]
        LT["LocalTransport"]
        RT["RemoteTransport"]
    end

    subgraph "Runtime Layer: xai-tool-runtime"
        TR["Tool::run() / Tool::execute()"]
    end

    ALM -->|"Parse and prepare"| PTC
    PTC --> SA
    SA --> CR
    CR -->|Resolve locally| LT
    CR -->|Resolve remotely| RT
    LT --> TR
    RT --> RS["Remote Service (JSON-RPC)"]
    TR -->|"Return ToolStream"| SA
```

This architecture emphasizes strong separation of concerns: natural language interpretation in the shell, dispatch logic in the hub core, and execution details in the tool runtime. It supports extensibility by allowing user-defined or remote tools alongside built-in ones.

**Sources:**  
[crates/codegen/xai-grok-shell/src/session/acp_session_impl/tool_calls.rs:1-46](),  
[crates/common/xai-tool-protocol/src/lib.rs:1-20](),  
[crates/common/xai-computer-hub-core/src/lib.rs:1-20](),  
[crates/common/xai-tool-runtime/src/lib.rs:1-20]()  

---

## Subsystems

### Tool Protocol and Dispatch

The **Tool Protocol** defines a structured JSON-RPC communication dialect tuned for streaming tool interactions. It includes:
- `ToolErrorWire`: Wire-format errors for consistent error handling.
- `FrameSeq`: Incrementing sequences for streaming frames to keep order and consistency.
- `McpBlock`: Encapsulates multiplexed payloads.
- `StreamingSpec`: Metadata to specify streaming characteristics.
- `Transport` trait: Abstracts sending/receiving frames locally or remotely.
- Local vs Remote transports: Local are typically in-process synchronous calls; Remote use networked JSON-RPC with subscribe-before-send semantics to avoid lost streaming frames.

This protocol foundation allows the shell and other clients to interact with tools smoothly and enables tool progress to be sent progressively without loss.

*For technical details, see [Tool Protocol and Dispatch](#5.1).*

**Sources:** [crates/common/xai-tool-protocol/src/lib.rs:1-20](), [crates/common/xai-computer-hub-core/src/lib.rs:1-20]()  

---

### Built-in Tool Implementations

`xai-grok-tools` provides a curated library of tools optimized for development workflows:

- **Shell Tools:** `bash` tool for terminal command execution, utilizing `run_terminal_cmd`.
- **Filesystem Tools:** `read_file`, `grep`, `search_replace`.
- **Interaction Tools:** `ask_user_question` for human queries.
- **Task and Subagent Management:** A specialized `task` tool enables spawning autonomous subagents to perform sub-tasks in parallel or isolation, while `get_task_output` tool retrieves status/output, supporting blocking waits and timeouts.

These tools are implemented using the `xai-tool-runtime` traits, ensuring type-safe arguments and streaming response support.

*For comprehensive coverage, see [Built-in Tool Implementations](#5.2).*

**Sources:**  
[crates/codegen/xai-grok-tools/src/lib.rs:1-20](),  
[crates/common/xai-tool-types/src/task.rs:8-110](),  
[crates/codegen/xai-grok-tools/src/implementations/grok_build/task_output/mod.rs:1-50]()  

---

### Permission and Safety System

Tool invocation undergoes a multi-layer permission and safety validation pipeline before execution:

- Managed deny rules, configurable per-agent `permissionMode`, and monitored tools are checked by `SessionActor`.
- The system can intercept calls to critical tools (like those exiting plan mode) to solicit user approval via prompt cards.
- Modes like always-approve (YOLO) and folder trust settings influence enforcement.
- This pipeline ensures tools cannot perform unsafe or undesired actions without explicit consent or policy clearance.

*For implementation details, see [Permission and Safety System](#5.3).*

**Sources:**  
[crates/codegen/xai-grok-agent/src/lib.rs:1-20](),  
[crates/codegen/xai-grok-shell/src/session/acp_session_impl/tool_calls.rs:121-175]()  

---

### Hunk Tracker and File Change Tracking

`xai-hunk-tracker` is an actor responsible for monitoring file changes produced by tool executions. It attributes edits to specific agents/sessions, enabling features like:

- Context-aware diffs and visualizations of changes.
- Rewind support and session persistence with tracked file hunks.
- Correct attribution that helps audit tooling and agent activity.

This tracking is crucial for safely orchestrating and managing multi-agent edits without conflicts.

*For full specification, see [Hunk Tracker and File Change Tracking](#5.4).*

**Sources:**  
[crates/codegen/xai-hunk-tracker/src/lib.rs:1-20](),  
[crates/codegen/xai-grok-shell/src/lib.rs:1-20]()  

---

## Task and Subagent Execution

The `task` tool integrates multi-agent cooperative workflows:

```mermaid
%% Diagram: Task and Subagent Execution Model

graph LR
    subgraph "Parent Session"
        AgentA["Agent A (Parent)"]
    end

    subgraph "Subagent Execution"
        TaskTool["task tool (TaskToolInput)"]
        SubagentB["Agent B (Subagent)"]
        Isolation["Isolation Modes: worktree / none"]
        GetTaskOutputTool["get_task_output tool (TaskOutputToolInput)"]
    end

    AgentA -->|"calls"| TaskTool
    TaskTool -->|"spawns"| SubagentB
    SubagentB -->|"runs with"| Isolation
    AgentA -->|"polls status/output"| GetTaskOutputTool
    GetTaskOutputTool -->|"returns results"| AgentA
```

- The parent session invokes the `task` tool to asynchronously spawn a subagent performing dedicated work.
- The subagent runs in isolated modes, such as within a separate git worktree for filesystem isolation or sharing workspace context.
- The parent can query the status and output of these subtasks using `get_task_output`, with options for blocking waits or timeouts.

This mechanism supports scalable multi-agent orchestration within Grok Build.

**Sources:**  
[crates/common/xai-tool-types/src/task.rs:8-110](),  
[crates/codegen/xai-grok-shell/src/session/acp_session_impl/tool_calls.rs:65-76](),  
[crates/codegen/xai-grok-tools/src/implementations/grok_build/task_output/mod.rs:1-50]()  

---

## Tool Lifecycle Summary

| Phase          | Responsibility                                     | Key Code Entity / File                                                                        |
| -------------- | ------------------------------------------------ | --------------------------------------------------------------------------------------------- |
| **Discovery**  | Find and register available tools per agent      | `AgentDefinition::discovery` in `xai-grok-agent`                                             |
| **Validation** | Validate tool arguments against JSON Schema       | `Tool::Args` trait with `schemars::JsonSchema` in `xai-tool-runtime`                         |
| **Authorization** | Enforce permissions and safety guardrails      | `AwaitingApprovalGuard`, `permissionMode` checks in `SessionActor`                           |
| **Execution**  | Run tool logic locally or remotely                 | `Tool::run`, `CompoundResolver::InnerDispatchForResolver` in `xai-computer-hub-core`        |
| **Streaming**  | Stream incremental tool progress/results back     | `ToolStream`, `ToolOutputWire` in `xai-tool-runtime`                                         |

This lifecycle enables extensible, safe, and observable tool executions integrated smoothly with the ACP/shell and workspace ecosystems.

**Sources:**  
[crates/codegen/xai-grok-shell/src/session/acp_session_impl/tool_calls.rs:1-64](),  
[crates/common/xai-tool-protocol/src/lib.rs:1-20](),  
[crates/common/xai-computer-hub-core/src/lib.rs:1-20]()  

---

This page serves as a high-level overview. For detailed technical information, users should consult the following child pages:

- [Tool Protocol and Dispatch](#5.1) — Communication protocol internals, transport abstraction, and subscribe-before-send streaming model.
- [Built-in Tool Implementations](#5.2) — Concrete tools such as `bash`, `read_file`, `search_replace`, and sophisticated task/subagent tools.
- [Permission and Safety System](#5.3) — Safety checks, deny rules, auto-approval classifiers, prompt cards, and trust boundaries.
- [Hunk Tracker and File Change Tracking](#5.4) — Monitoring and attribution of file edits during agent sessions for precise versioning and rollback.

---

# Summary Diagram: Tool System Component Relationships and Workflow

```mermaid
graph LR
    subgraph "Natural Language Space"
        ALM["Assistant Message (JSON)"]
    end

    subgraph "Shell / Agent Layer"
        SA["SessionActor"]
        PTC["PreparedToolCall"]
        PAG["Permission & Safety Guards"]
        HT["Hunk Tracker"]
    end

    subgraph "Core Dispatch Layer"
        CR["CompoundResolver"]
        LT["LocalTransport"]
        RT["RemoteTransport"]
    end

    subgraph "Runtime Layer"
        TR["Tool Trait Implementations"]
        BUILTIN["Built-in Tools (xai-grok-tools)"]
    end

    ALM -->|parsing| SA
    SA --> PTC
    PTC --> PAG
    PAG --> CR
    CR --> LT
    CR --> RT
    LT --> TR
    RT --> TR
    TR --> BUILTIN
    BUILTIN --> HT
    HT --> SA
```

This diagram illustrates how natural language inputs flow through the shell and session layers, pass permission checks, get dispatched locally or remotely, execute via runtime interface implementations including built-in tools, and have their file changes tracked for session management.

**Sources:** Same as all above cited files.

---

