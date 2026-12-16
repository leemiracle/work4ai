<!-- source: DeepWiki mcp.deepwiki.com · repo PrimeIntellect-ai/prime-agent · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/pa-cli/src/print_boundary/tests.rs](crates/pa-cli/src/print_boundary/tests.rs)
- [crates/pa-cli/src/print_goal.rs](crates/pa-cli/src/print_goal.rs)
- [crates/pa-cli/src/print_runtime.rs](crates/pa-cli/src/print_runtime.rs)
- [crates/pa-cli/src/print_runtime/faux.rs](crates/pa-cli/src/print_runtime/faux.rs)
- [crates/pa-cli/src/print_session_command.rs](crates/pa-cli/src/print_session_command.rs)
- [crates/pa-core/src/session_engine/engine.rs](crates/pa-core/src/session_engine/engine.rs)
- [crates/pa-core/src/session_engine/engine/tests.rs](crates/pa-core/src/session_engine/engine/tests.rs)
- [crates/pa-core/tests/abort_kernel_cell.rs](crates/pa-core/tests/abort_kernel_cell.rs)
- [crates/pa-core/tests/turn_boundary_kernel.rs](crates/pa-core/tests/turn_boundary_kernel.rs)
- [crates/pa-daemon/src/agent_engine.rs](crates/pa-daemon/src/agent_engine.rs)
- [crates/pa-daemon/src/agent_engine/lifecycle.rs](crates/pa-daemon/src/agent_engine/lifecycle.rs)
- [crates/pa-daemon/src/registry.rs](crates/pa-daemon/src/registry.rs)
- [crates/pa-daemon/src/supervisor.rs](crates/pa-daemon/src/supervisor.rs)
- [crates/pa-daemon/src/supervisor/adoption.rs](crates/pa-daemon/src/supervisor/adoption.rs)
- [crates/pa-daemon/src/supervisor/routing.rs](crates/pa-daemon/src/supervisor/routing.rs)
- [crates/pa-daemon/src/supervisor/spawn_record_tests.rs](crates/pa-daemon/src/supervisor/spawn_record_tests.rs)
- [crates/pa-daemon/src/supervisor/supervision.rs](crates/pa-daemon/src/supervisor/supervision.rs)
- [crates/pa-daemon/src/supervisor/tests.rs](crates/pa-daemon/src/supervisor/tests.rs)
- [crates/pa-daemon/src/supervisor/update_restart.rs](crates/pa-daemon/src/supervisor/update_restart.rs)
- [crates/pa-daemon/src/supervisor/worker_lifecycle.rs](crates/pa-daemon/src/supervisor/worker_lifecycle.rs)
- [crates/pa-daemon/src/update_prepare.rs](crates/pa-daemon/src/update_prepare.rs)

</details>



## Purpose and Scope
This page provides a high-level architectural overview of Prime Agent, covering its multi-process topology (`CLI client` → `Supervisor daemon` → `Worker` → `Python kernel`), prompt execution lifecycle, and the interaction between major subsystems.

For deep dives into individual layers, refer to the child pages:
- [Supervisor Daemon](#2.1) — pa-daemon supervisor: socket ownership, accept loop, worker lifecycle, adoption of persisted workers, routing, registry, leases, journals, backpressure, update restarts.
- [Worker Process and Command Dispatch](#2.2) — The per-session worker: serve/connection handshake, EventPump broadcast, command dispatch table, session create/attach/detach/kill, passivation and recovery.
- [Session Engine (pa-core)](#2.3) — SessionEngine trait and AgentSessionEngine: system prompt assembly, message construction, runtime wiring, model resolution, retries and error classification, telemetry hooks.
- [IPython Kernel and Python Runtime](#2.4) — Kernel manager (spawn, events, execution, teardown), provisioner, venv bootstrap, orphan journal, snapshot/resume, and the prime-agent-runtime rlm.repl/bash protocol.
- [RLM: Recursive Language Model Subagents](#2.5) — RLM programming model: rlm.spawn/collect, subagent registry and factory, harness module, machine library, child session hosting in the daemon, ledger, usage attribution, agent messaging and observation, depth limits and quiescence.

Sources: [crates/pa-daemon/src/supervisor.rs:1-4](), [crates/pa-cli/src/print_runtime.rs:21-78]()

---

## System Topology

Prime Agent is designed as a multi-process, daemon-backed system that maintains persistent state across distinct process boundaries to support background execution, recursive subagents, and session reattachment.

### High-Level Execution Flow
1.  **Client Layer**: The user interacts via the CLI interface (`pa-cli`), which dispatches commands to the daemon or runs in print/ACP/RPC modes [crates/pa-cli/src/print_runtime.rs:21-78]().
2.  **Supervisor Layer**: A background daemon (`Supervisor`) manages worker lifecycles, session registries, and command routing over JSONL Unix sockets [crates/pa-daemon/src/supervisor.rs:1-5](), [crates/pa-daemon/src/supervisor/routing.rs:62-84]().
3.  **Worker Layer**: Each session runs in an isolated worker process represented by a `ResidentWorker`, hosting the `AgentSessionEngine` [crates/pa-daemon/src/registry.rs:94-112](), [crates/pa-daemon/src/agent_engine/lifecycle.rs:32-40]().
4.  **Kernel Layer**: The session engine coordinates an IPython kernel and the `prime-agent-runtime` environment to execute code and maintain state [crates/pa-core/src/session_engine/engine.rs:114-125]().

### Process Topology Diagram
This diagram bridges Natural Language Space to Code Entity Space, illustrating the process boundaries and primary control components.

```mermaid
graph TD
  subgraph "ClientProcess"
    CLI["pa-cli::PrintRuntime"]
  end

  subgraph "DaemonProcess"
    CLI -- "JSONL Unix Socket" --> Supervisor["pa-daemon::Supervisor"]
    Supervisor -- "Spawns and Supervises" --> ResidentWorker["pa-daemon::ResidentWorker"]
  end

  subgraph "WorkerProcess"
    ResidentWorker --> AgentSessionEngine["pa-core::AgentSessionEngine"]
    AgentSessionEngine -- "Manages" --> IPythonKernel["IPythonKernel"]
  end

  subgraph "PythonRuntime"
    IPythonKernel -- "Executes Protocol" --> PythonRuntime["prime-agent-runtime"]
  end

  style IPythonKernel stroke-dasharray: 5 5
```
Sources: [crates/pa-daemon/src/supervisor.rs:1-5](), [crates/pa-daemon/src/registry.rs:94-112](), [crates/pa-core/src/session_engine/engine.rs:114-125](), [crates/pa-cli/src/print_runtime.rs:21-78]()

---

## Architectural Layers

### 1. Supervisor Daemon
The `pa-daemon` crate implements the supervisor process (`Supervisor`). It is responsible for socket ownership, managing an accept loop for incoming client connections, and overseeing the lifecycle of worker processes. This includes launching workers (`Supervisor::launch_worker`), connecting, watching, and restarting workers, as well as adopting persisted workers (`Supervisor::adopt_persisted_workers`) after a daemon restart [crates/pa-daemon/src/supervisor.rs:1-5](), [crates/pa-daemon/src/supervisor/worker_lifecycle.rs:106-111](), [crates/pa-daemon/src/supervisor/adoption.rs:105-110](). It also handles routing client commands (`Supervisor::route_command`) to the correct worker, maintaining a session registry (`SessionRegistry`), and managing backpressure [crates/pa-daemon/src/ supervisor/routing.rs:62-70]().
- For details, see [Supervisor Daemon](#2.1).

Sources: [crates/pa-daemon/src/supervisor.rs:1-5](), [crates/pa-daemon/src/supervisor/worker_lifecycle.rs:106-111](), [crates/pa-daemon/src/supervisor/adoption.rs:105-110](), [crates/pa-daemon/src/supervisor/routing.rs:62-70]()

### 2. Worker Process and Command Dispatch
Each active session is managed by a dedicated worker process wrapping `ResidentWorker` and driven by the command dispatch table [crates/pa-daemon/src/registry.rs:94-112](). The worker handles the connection handshake with the supervisor, broadcasts events via an event pump, and dispatches incoming commands. It handles session creation, attachment, detachment, termination, passivation, and recovery [crates/pa-daemon/src/supervisor/worker_lifecycle.rs:32-103]().
- For details, see [Worker Process and Command Dispatch](#2.2).

Sources: [crates/pa-daemon/src/registry.rs:94-112](), [crates/pa-daemon/src/supervisor/worker_lifecycle.rs:32-103]()

### 3. Session Engine (pa-core)
The `pa-core::SessionEngine` configuration and `AgentSessionEngine` define the core logic for an agent session [crates/pa-core/src/session_engine/engine.rs:25-114](). This includes assembling layered system prompts, constructing messages, wiring the runtime, resolving models through `EngineModelSelection`, handling retries and error classification, and integrating telemetry hooks [crates/pa-daemon/src/agent_engine/lifecycle.rs:32-50]().
- For details, see [Session Engine (pa-core)](#2.3).

Sources: [crates/pa-core/src/session_engine/engine.rs:25-114](), [crates/pa-daemon/src/agent_engine/lifecycle.rs:32-50]()

### 4. IPython Kernel and Python Runtime
This layer is responsible for managing the IPython kernel lifecycle, including spawning, event handling, execution, and teardown [crates/pa-core/src/session_engine/engine.rs:85-95](). It handles virtual environment bootstrapping, orphan process reaped journals (`reap_worker_orphan_processes`), and the `prime-agent-runtime` communication protocol [crates/pa-daemon/src/supervisor/supervision.rs:34-45]().
- For details, see [IPython Kernel and Python Runtime](#2.4).

Sources: [crates/pa-core/src/session_engine/engine.rs:85-95](), [crates/pa-daemon/src/supervisor/supervision.rs:34-45]()

### 5. RLM: Recursive Language Model Subagents
The RLM programming model allows for the creation and management of subagents using `rlm.spawn` and `rlm.collect` operations, subagent registries, and execution harnesses [crates/pa-core/src/session_engine/engine.rs:48-60](). The daemon hosts child sessions, tracks usage attribution via `RlmChildUsageStore`, handles agent messaging and observation, and enforces recursion depth limits [crates/pa-core/src/session_engine/engine.rs:48-60]().
- For details, see [RLM: Recursive Language Model Subagents](#2.5).

Sources: [crates/pa-core/src/session_engine/engine.rs:48-60]()

---

## Prompt Execution Flow

When a prompt is submitted through the client interface, it flows through the supervisor routing layer into the worker engine, where tool calls are dispatched to the IPython kernel and subsequent turns are automatically scheduled.

### Code Entity Interaction Diagram
```mermaid
sequenceDiagram
    participant CLI as "pa-cli::PrintRuntime"
    participant Supervisor as "pa-daemon::Supervisor"
    participant Worker as "pa-daemon::ResidentWorker"
    participant Engine as "pa-core::AgentSessionEngine"
    participant Kernel as "IPythonKernel"
    participant Runtime as "prime-agent-runtime"

    CLI->>Supervisor: "DaemonCommand::Create"
    Supervisor->>Worker: "route_command()"
    Worker->>Engine: "handle_prompt()"
    Engine->>Engine: "build_system_prompt()"
    Engine->>Engine: "agent.call_provider()"
    Engine->>Kernel: "execute_request()"
    Kernel->>Runtime: "execute_code()"
    Runtime-->>Kernel: "execution_result"
    Kernel-->>Engine: "tool_output"
    Engine-->>Worker: "PromptOutcome"
    Worker-->>Supervisor: "WorkerReply"
    Supervisor-->>CLI: "DaemonResponse"
```
Sources: [crates/pa-daemon/src/supervisor/routing.rs:62-70](), [crates/pa-daemon/src/registry.rs:94-112](), [crates/pa-core/src/session_engine/engine.rs:114-125]()

---

