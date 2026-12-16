<!-- source: DeepWiki mcp.deepwiki.com · repo RightNow-AI/openfang · page 3 Agent System · fetched 2026-11-16 -->

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openfang-kernel/src/heartbeat.rs](crates/openfang-kernel/src/heartbeat.rs)
- [crates/openfang-kernel/src/kernel.rs](crates/openfang-kernel/src/kernel.rs)
- [crates/openfang-kernel/src/registry.rs](crates/openfang-kernel/src/registry.rs)
- [crates/openfang-kernel/src/wizard.rs](crates/openfang-kernel/src/wizard.rs)
- [crates/openfang-runtime/src/agent_context.rs](crates/openfang-runtime/src/agent_context.rs)
- [crates/openfang-runtime/src/lib.rs](crates/openfang-runtime/src/lib.rs)
- [crates/openfang-runtime/src/prompt_builder.rs](crates/openfang-runtime/src/prompt_builder.rs)
- [crates/openfang-types/src/agent.rs](crates/openfang-types/src/agent.rs)

</details>



The OpenFang agent system provides a unified orchestration layer for spawning, managing, and executing autonomous and reactive AI agents. The system abstracts model providers, tool execution, and session persistence into a standardized lifecycle managed by the `OpenFangKernel` [crates/openfang-kernel/src/kernel.rs:60-149]().

For deep dives into specific subsystems, see the following child pages:
*   [Agent Lifecycle and Execution](#3.1) — Spawning process, execution loops, state management, and the heartbeat monitor.
*   [Agent Configuration Reference](#3.2) — `AgentManifest` schema, `AgentIntent` wizardry, and the 30+ bundled templates.
*   [Tool System and Capabilities](#3.3) — Permission gates, `ToolProfile` filtering, and capability grants.
*   [Memory and Sessions](#3.4) — SQLite persistence, `context.md` loading, and shared KV stores.
*   [Workflows and Automation](#3.5) — Multi-step plans, cron triggers, and approval flows.

---

## Agents vs. Hands

OpenFang distinguishes between **Agents** (flexible, conversation-driven units) and **Hands** (pre-configured, autonomous capability packages).

| Feature | Agent | Hand |
| :--- | :--- | :--- |
| **Definition** | `AgentManifest` (TOML) [crates/openfang-types/src/agent.rs:242-260]() | `HandRegistry` [crates/openfang-kernel/src/kernel.rs:128]() |
| **Trigger** | Reactive (User/API) or Scheduled [crates/openfang-types/src/agent.rs:228-240]() | Event-driven / Autonomous [crates/openfang-kernel/src/kernel.rs:77-78]() |
| **Persistence** | Session-based history [crates/openfang-types/src/agent.rs:149-171]() | Global capability state |
| **Location** | `agents/` directory templates | Compiled into `openfang-hands` crate |

Sources: [crates/openfang-kernel/src/kernel.rs:60-149](), [crates/openfang-types/src/agent.rs:1-240]()

---

## Agent Structure and Identity

An agent is an instance of an `AgentManifest`. When spawned, the `OpenFangKernel` assigns a unique `AgentId` [crates/openfang-types/src/agent.rs:111-127]() and registers it in the `AgentRegistry` [crates/openfang-kernel/src/registry.rs:8-15]().

### Core Components
*   **Identity**: Defined by `name`, `system_prompt`, and personality files like `SOUL.md` and `IDENTITY.md` which are assembled by the `PromptBuilder` [crates/openfang-runtime/src/prompt_builder.rs:71-180]().
*   **Module Type**: Determines execution environment (e.g., `builtin:chat`, `wasm`, or `python`) [crates/openfang-kernel/src/kernel.rs:26-28]().
*   **Context Refresh**: Agents can load a `context.md` file per-turn to ingest external updates from cron jobs or scripts [crates/openfang-runtime/src/agent_context.rs:52-89]().
*   **Capabilities**: A security manifest defining which tools, network patterns, and memory namespaces the agent can access [crates/openfang-types/src/agent.rs:169]().

### Model Routing
Agents can use a `ModelRoutingConfig` to dynamically switch models based on query complexity, using `simple_threshold` and `complex_threshold` to optimize performance and cost [crates/openfang-types/src/agent.rs:42-67]().

**Diagram: Agent Entity Mapping**

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        UserMsg["'Write a script'"]
        AgentIdentity["'Senior Coder'"]
        NLIntent["Natural Language Intent"]
    end

    subgraph "Code Entity Space"
        AK["OpenFangKernel"]
        AM["AgentManifest"]
        AL["run_agent_loop"]
        AS["AgentState"]
        SW["SetupWizard"]
        
        AK -- "manages" --> AM
        AM -- "defines" --> AS
        UserMsg -- "triggers" --> AL
        AL -- "reads" --> AgentIdentity
        NLIntent -- "processed by" --> SW
        SW -- "generates" --> AM
    end

    [crates/openfang-kernel/src/kernel.rs:60-149]()
    [crates/openfang-types/src/agent.rs:172-186]()
    [crates/openfang-runtime/src/agent_loop.rs:17-19]()
    [crates/openfang-kernel/src/wizard.rs:50-150]()
```

Sources: [crates/openfang-kernel/src/kernel.rs:1-149](), [crates/openfang-types/src/agent.rs:41-147](), [crates/openfang-kernel/src/wizard.rs:1-150]()

---

## Lifecycle and Execution Modes

The kernel tracks agents through five primary states: `Created`, `Running`, `Suspended`, `Terminated`, and `Crashed` [crates/openfang-types/src/agent.rs:172-186]().

### Execution Modes (`AgentMode`)
The operational mode determines tool availability at runtime:
*   **Observe**: Read-only; no tools allowed [crates/openfang-types/src/agent.rs:192]().
*   **Assist**: Restricted to read-only tools like `file_read`, `web_search`, and `memory_recall` [crates/openfang-types/src/agent.rs:193-195]().
*   **Full**: Unrestricted access to all granted tools [crates/openfang-types/src/agent.rs:196-198]().

### Scheduling Patterns (`ScheduleMode`)
*   **Reactive**: Wakes on message [crates/openfang-types/src/agent.rs:231]().
*   **Periodic**: Runs on a `cron` schedule [crates/openfang-types/src/agent.rs:233]().
*   **Proactive**: Monitors conditions/thresholds to act autonomously [crates/openfang-types/src/agent.rs:235]().

### Heartbeat and Recovery
For 24/7 operation, the `HeartbeatMonitor` periodically checks the `last_active` timestamp of agents [crates/openfang-kernel/src/heartbeat.rs:1-10](). If an agent becomes unresponsive or enters a `Crashed` state, the `RecoveryTracker` manages automatic restarts up to a configured `max_recovery_attempts` [crates/openfang-kernel/src/heartbeat.rs:74-121]().

**Diagram: Execution Flow and State Transitions**

```mermaid
stateDiagram-v2
    [*] --> "Created" : "spawn_agent()"
    "Created" --> "Running" : "run_agent_loop()"
    "Running" --> "Suspended" : "pause()"
    "Suspended" --> "Running" : "resume()"
    "Running" --> "Crashed" : "LlmError / Runtime Panic"
    "Crashed" --> "Running" : "Heartbeat Recovery"
    "Running" --> "Terminated" : "kill_agent()"
    "Terminated" --> [*]

    note right of "Running"
        "AgentMode::filter_tools()"
        "ScheduleMode::Periodic"
        "check_agents() monitor"
    end
```

Sources: [crates/openfang-kernel/src/kernel.rs:17-36](), [crates/openfang-types/src/agent.rs:172-236](), [crates/openfang-kernel/src/heartbeat.rs:139-186]()

---

## Capability and Tool Enforcement

Security is enforced via the `CapabilityManager` [crates/openfang-kernel/src/kernel.rs:65-66](). Before any tool is executed in the `run_agent_loop`, the system checks the agent's manifest against the requested action.

*   **Tool Filtering**: The `AgentMode::filter_tools` function strips unauthorized tools from the LLM's view [crates/openfang-types/src/agent.rs:202-223]().
*   **Autonomous Guardrails**: For 24/7 agents, `AutonomousConfig` defines `max_iterations`, `quiet_hours`, and `max_restarts` to prevent runaway loops [crates/openfang-types/src/agent.rs:69-95]().
*   **Hook System**: The kernel supports `HookEvent` types (e.g., `BeforeToolCall`, `AfterToolCall`) allowing external logic to intercept or block agent actions [crates/openfang-types/src/agent.rs:98-109]().

For details on tool implementation, see [Tool System and Capabilities](#3.3).

Sources: [crates/openfang-kernel/src/kernel.rs:65-66](), [crates/openfang-types/src/agent.rs:188-223](), [crates/openfang-types/src/agent.rs:98-109]()

---

