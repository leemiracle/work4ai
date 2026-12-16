<!-- source: DeepWiki mcp.deepwiki.com · repo esengine/DeepSeek-Reasonix · page 2 Core Engine · fetched 2026-11-19 -->

# Core Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/frontend-next/src/port/wire.ts](desktop/frontend-next/src/port/wire.ts)
- [internal/assembly/boot/effect_markdown_only_turn_test.go](internal/assembly/boot/effect_markdown_only_turn_test.go)
- [internal/assembly/boot/effect_supporting_verification_test.go](internal/assembly/boot/effect_supporting_verification_test.go)
- [internal/assembly/boot/effect_unversioned_prose_test.go](internal/assembly/boot/effect_unversioned_prose_test.go)
- [internal/contract/event/event.go](internal/contract/event/event.go)
- [internal/contract/eventwire/wire.go](internal/contract/eventwire/wire.go)
- [internal/frontend/cli/run_flag_surface_test.go](internal/frontend/cli/run_flag_surface_test.go)
- [internal/runtime/agent/agent.go](internal/runtime/agent/agent.go)
- [internal/runtime/agent/agent_config.go](internal/runtime/agent/agent_config.go)
- [internal/runtime/agent/agent_options.go](internal/runtime/agent/agent_options.go)
- [internal/runtime/agent/final_readiness.go](internal/runtime/agent/final_readiness.go)
- [internal/runtime/agent/final_readiness_test.go](internal/runtime/agent/final_readiness_test.go)
- [internal/runtime/agent/run_loop.go](internal/runtime/agent/run_loop.go)
- [internal/runtime/agent/supporting_verification_test.go](internal/runtime/agent/supporting_verification_test.go)
- [internal/runtime/agent/taskstate.go](internal/runtime/agent/taskstate.go)
- [internal/runtime/agent/taskstate_test.go](internal/runtime/agent/taskstate_test.go)
- [internal/runtime/agent/workspace_scan.go](internal/runtime/agent/workspace_scan.go)
- [internal/runtime/agent/workspace_scan_test.go](internal/runtime/agent/workspace_scan_test.go)
- [internal/safety/evidence/obligation.go](internal/safety/evidence/obligation.go)
- [internal/safety/evidence/prose_scope.go](internal/safety/evidence/prose_scope.go)
- [internal/safety/evidence/prose_scope_test.go](internal/safety/evidence/prose_scope_test.go)
- [internal/safety/evidence/supporting_verification_test.go](internal/safety/evidence/supporting_verification_test.go)
- [tools/repolint/wireparity.go](tools/repolint/wireparity.go)

</details>



The Core Engine is the central orchestration layer of Reasonix. It manages the lifecycle of a session, coordinates between LLM providers and the tool system, and drives the iterative plan-execute-reason loop [internal/session/control/controller.go:1-10](). The engine is designed to be transport-agnostic, allowing the same backend logic to drive the terminal TUI, desktop webview, or HTTP/SSE servers, with each frontend driving the `Controller` identically and rendering its event stream [internal/session/control/controller.go:1-10]().

### Execution Architecture

The execution stack is structured around a `control.Controller` session driver that owns an execution `agent.Agent` [internal/session/control/controller_deps.go:34-35](). Configuration-driven boot logic initializes these components and wires them to an event sink [internal/assembly/boot/build.go:106-129]().

Diagram: Engine Component Relationship
```mermaid
graph TD
    subgraph "Frontend Space"
        TUI["BubbleteaTUI"]
        Desktop["ReasonixStudioDesktop"]
        Serve["HTTPServeHub"]
    end

    subgraph "Assembly (internal/assembly/boot)"
        BOOT["boot.Build"]
    end

    subgraph "Core Engine (internal/session/control)"
        CTRL["control.Controller"]
        SINK["event.Sink"]
    end

    subgraph "Execution Layer (internal/runtime/agent)"
        AGT["agent.Agent"]
        LOOP["agent.Run"]
    end

    subgraph "External Space"
        PROV["provider.Provider"]
        TOOLREG["tool.Registry"]
    end

    BOOT -->|"Constructs"| CTRL
    TUI -->|"Commands"| CTRL
    Desktop -->|"Commands"| CTRL
    Serve -->|"Commands"| CTRL
    
    CTRL -->|"Drives"| AGT
    CTRL -->|"Calls"| LOOP
    AGT -->|"Executes"| LOOP
    LOOP -->|"Calls"| PROV
    LOOP -->|"Dispatches"| TOOLREG
    
    AGT -.->|"Emits Events"| SINK
    SINK -.->|"Typed Events"| TUI
    SINK -.->|"Typed Events"| Desktop
    SINK -.->|"Typed Events"| Serve
```
Sources: [internal/session/control/controller.go:1-10](), [internal/session/control/controller_deps.go:34-35](), [internal/assembly/boot/build.go:106-129](), [internal/runtime/agent/agent.go:1-3](), [internal/runtime/agent/run_loop.go:1-3](), [internal/contract/provider/provider.go:1-3](), [internal/contract/tool/tool.go:1-3]()

---

### Core Subsystems

#### 1. Agent Run Loop
The `agent.Agent` struct manages single-model iterations via its `Run` loop [internal/runtime/agent/agent.go:1026-1040](). It handles sampling attempts (`maxSamplingAttempts`), parallel versus serial tool dispatch (`execute_one` vs `execute_batch`), nested invocations, interrupted recovery, output budgeting, and response boundaries [internal/runtime/agent/run_loop.go:48-50](), [internal/runtime/agent/agent.go:1026-1040](). The `turnRuntime` struct holds the transient state for a single `Agent.Run` call [internal/runtime/agent/turnruntime.go:15-89]().

For details, see [Agent Run Loop](#2.1).
Sources: [internal/runtime/agent/agent.go:1026-1040](), [internal/runtime/agent/run_loop.go:48-50](), [internal/runtime/agent/turnruntime.go:15-89]()

#### 2. Context Compaction
When conversations approach provider context limits, the engine triggers automated compaction passes. It evaluates thresholds, executes summary projections, and commits pruned message archives while maintaining prefix-cache stability. The `control.Controller` manages the memory manager which handles the memory snapshot and pending turn-tail notes queue [internal/session/control/controller_deps.go:85-88]().

For details, see [Context Compaction](#2.2).
Sources: [internal/session/control/controller_deps.go:85-88]()

#### 3. Controller & Session Driver
The `control.Controller` acts as the transport-agnostic session driver, supporting methods like `Send`, `Submit`, `Run`, `Approve`, and `Cancel` [internal/session/control/controller.go:1-10](). It manages approval gating, goal tracking, attachment processing, and the turn events ledger. The `controllerDeps` struct holds the immutable dependencies passed during construction [internal/session/control/controller_deps.go:33-138](). Turn projection is handled across the control package [internal/session/control/turn_projection.go:47-70]().

For details, see [Controller & Session Driver](#2.3).
Sources: [internal/session/control/controller.go:1-10](), [internal/session/control/controller_deps.go:33-138](), [internal/session/control/turn_projection.go:47-70]()

#### 4. Provider Interface & LLM Backends
LLM backends are abstracted behind the `provider.Provider` interface and factory registry [internal/contract/provider/provider.go:29-44](). Implementations support OpenAI-compatible and Anthropic APIs, Responses API parsing, reasoning protocols, tool pairing sanitization, and schema canonicalization. Boot resolution handles provider selection [internal/assembly/boot/build.go:63]().

For details, see [Provider Interface & LLM Backends](#2.4).
Sources: [internal/contract/provider/provider.go:29-44](), [internal/assembly/boot/build.go:63]()

#### 5. Event System
The engine communicates state changes through the `event.Event` hierarchy and `event.Sink` interface [internal/contract/event/event.go:23-97](). Frontends ingest structured DTOs from `eventwire`, allowing robust UI rendering, coalescing, and telemetry tracking. The `deferredStreamSink` in the agent's run loop buffers events until reasoning is available or for recovery attempts [internal/runtime/agent/run_loop.go:57-69]().

For details, see [Event System](#2.5).
Sources: [internal/contract/event/event.go:23-97](), [internal/runtime/agent/run_loop.go:57-69]()

#### 6. Sessions, Checkpoints & Persistence
Sessions combine an in-memory message model with an append-only DAG event log and CAS snapshot protocols. The `control.Controller` manages checkpoint managers for snapshot-based rewind bookkeeping and memory snapshots [internal/session/control/controller.go:144-145](), [internal/session/control/controller_deps.go:85-88](). The `sessionstore` package defines how transient blocks are handled for persistence and display [internal/state/sessionstore/preview.go:19-37]().

For details, see [Sessions, Checkpoints & Persistence](#2.6).
Sources: [internal/session/control/controller.go:144-145](), [internal/session/control/controller_deps.go:85-88](), [internal/state/sessionstore/preview.go:19-37]()

#### 7. Auto Guard & Recovery System
The auto guard and recovery subsystem features internal recovery gates, safety reviewers, and a guardian safety sub-agent equipped with circuit breakers to salvage corrupted transcripts or handle policy violations. The `control.Controller` holds a recovery gate and guardian session [internal/session/control/controller_deps.go:37-39](). The `agent.Agent`'s `turnRuntime` tracks readiness recovery for audit purposes [internal/runtime/agent/turnruntime.go:51-54]().

For details, see [Auto Guard & Recovery System](#2.7).
Sources: [internal/session/control/controller_deps.go:37-39](), [internal/runtime/agent/turnruntime.go:51-54]()

---

### Data Flow: Natural Language to Code Execution

This diagram illustrates how a user command flows from the frontend controller down to the agent runner, provider backend, and tool execution registry using exact codebase symbols.

Diagram: Natural Language to Code Execution Data Flow
```mermaid
sequenceDiagram
    participant User as "User"
    participant Ctrl as "control.Controller"
    participant Agt as "agent.Agent"
    participant Prov as "provider.Provider"
    participant ToolReg as "tool.Registry"

    User->>Ctrl: "Send(ctx, input)"
    Ctrl->>Ctrl: "runWithRunner(ctx, input)"
    Ctrl->>Agt: "Run(ctx, input)"
    Agt->>Prov: "Stream(ctx, req)"
    Prov-->>Agt: "Chunk{Type: ChunkToolCall, ToolCall}"
    Agt->>Ctrl: "ApprovalRequest"
    Ctrl-->>Agt: "Approved"
    Agt->>ToolReg: "Execute(ctx, args)"
    ToolReg-->>Agt: "ToolOutput"
    Agt->>Prov: "Stream(ctx, req with ToolResult)"
    Prov-->>Agt: "Chunk{Type: ChunkText, Text}"
    Agt->>Ctrl: "Event{Kind: Text}"
```
Sources: [internal/session/control/controller.go:1-10](), [internal/runtime/agent/agent.go:1026-1040](), [internal/contract/provider/provider.go:29-44](), [internal/contract/tool/tool.go:1-3]()

---

### Subsystem Summary Table

| Subsystem | Responsibility | Key Code Entity |
| :--- | :--- | :--- |
| **Agent Run Loop** | Execution loop and tool dispatch | `agent.Agent` [internal/runtime/agent/agent.go:1-10]() |
| **Controller** | Session driver and command routing | `control.Controller` [internal/session/control/controller.go:1-10]() |
| **Provider** | LLM backend abstraction | `provider.Provider` [internal/contract/provider/provider.go:29-44]() |
| **Event System** | Typed stream and frontend sync | `event.Sink` [internal/contract/event/event.go:23-97]() |
| **Persistence** | DAG event logs and CAS snapshots | `checkpoint` [internal/state/checkpoint/checkpoint.go:1-10]() |
| **Recovery** | Safety gates and auto-guard | `recovery` [internal/session/control/controller_deps.go:37-39]() |

Sources: [internal/runtime/agent/agent.go:1-10](), [internal/session/control/controller.go:1-10](), [internal/contract/provider/provider.go:29-44](), [internal/contract/event/event.go:23-97](), [internal/state/checkpoint/checkpoint.go:1-10](), [internal/session/control/controller_deps.go:37-39]()

---

### Child Pages

- [Agent Run Loop](#2.1) — Agent struct, `run_loop`/`turnruntime`, sampling attempts, `execute_one` vs `execute_batch` dispatch, nested invoke, interrupted recovery, output budget, response boundaries, errors and cancellation.
- [Context Compaction](#2.2) — `compact.go` thresholds and planning, context manager/receipts, context overflow, summary retry and failure codes, compaction notices surfaced to frontends.
- [Controller & Session Driver](#2.3) — `internal/session/control`: `port`/`turn_submit`/`turn_entry`, inbox and steering, approval orchestration, cancel ordering, admission guard, write authority, turn projection, slash dispatch.
- [Provider Interface & LLM Backends](#2.4) — Provider interface and factory registry; OpenAI, Anthropic and Responses API implementations; streaming, continuation and terminal calls, retry/stream-interrupt, tool args, effort, pricing/billing catalogs.
- [Event System](#2.5) — `internal/contract/event` hierarchy, notice codes, `eventwire` DTOs, sinks and history projection, how events reach TUI, serve SSE and desktop.
- [Sessions, Checkpoints & Persistence](#2.6) — `internal/state`: `sessionstore` DAG log and saves, branches, `trustedstate` object cache and file ids, checkpoints, `sessioninbox`, memory stores, migration and recovery archives.
- [Auto Guard & Recovery System](#2.7) — `internal/runtime/recovery` and guardian safety sub-agent, interrupted recovery precedence, stream failure recovery, orphan inbox recovery, integration with the permission gate.

---

