<!-- source: DeepWiki mcp.deepwiki.com · repo harnessclaw/harnessclaw-engine · page 3 Multi-Agent System · fetched 2026-11-13 -->

# Multi-Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/definition.go](internal/agent/definition.go)
- [internal/agent/result.go](internal/agent/result.go)
- [internal/agent/service.go](internal/agent/service.go)
- [internal/agent/spawner.go](internal/agent/spawner.go)
- [internal/engine/dispatch_test.go](internal/engine/dispatch_test.go)
- [internal/engine/l1_test.go](internal/engine/l1_test.go)
- [internal/tool/agenttool/agenttool.go](internal/tool/agenttool/agenttool.go)
- [internal/tool/agenttool/agenttool_test.go](internal/tool/agenttool/agenttool_test.go)
- [internal/tool/restrictions.go](internal/tool/restrictions.go)
- [internal/tool/specialists/input.go](internal/tool/specialists/input.go)
- [internal/tool/specialists/specialists_test.go](internal/tool/specialists/specialists_test.go)

</details>



The `harnessclaw-engine` employs a structured multi-agent architecture designed to decompose complex user requests into manageable, specialized tasks. This system follows a three-tier hierarchy that separates high-level interaction, tactical orchestration, and leaf-level execution.

### Three-Tier Hierarchy

The system organizes agents into three distinct tiers to ensure separation of concerns and prevent context dilution. The `Tier` type in the codebase governs which driver is used for execution [internal/agent/definition.go:11-30]().

| Tier | Role Name | Code Identifier | Responsibility |
| :--- | :--- | :--- | :--- |
| **L1** | **Emma** | `EmmaProfile` | User-facing persona. Focuses on clarification, intent detection, and final response delivery. [internal/engine/l1_test.go:18-21]() |
| **L2** | **Specialists / Orchestrators** | `TierCoordinator` | Tactical planning and task decomposition. Dispatches work to L3 workers via the `Task` tool. [internal/agent/definition.go:23-30]() |
| **L3** | **Workers** | `TierSubAgent` | Leaf executors (e.g., `writer`, `researcher`). Strict "no-dispatch" rule; must submit results via `SubmitTaskResult`. [internal/agent/definition.go:29-30]() |

#### Agent Hierarchy and Communication Flow
This diagram illustrates how the different tiers interact through specific tool calls and the `AgentSpawner` interface.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Message"]
    end

    subgraph "L1: User Interaction"
        Emma["QueryEngine (Emma)"]
    end

    subgraph "L2: Orchestration"
        Spec["Specialists Tool"]
        Planner["Planner Sub-agent"]
    end

    subgraph "L3: Execution"
        Worker["Worker (e.g. Researcher)"]
    end

    User -->|"ProcessMessage()"| Emma
    Emma -->|"Specialists(task) Tool"| Spec
    Spec -->|"Task(instruction) Tool"| Worker
    Spec -.->|"Uses"| Planner
    
    %% Code Entity Links
    Emma -.->|"[internal/engine/l1_test.go:15-45]()"| Emma
    Spec -.->|"[internal/tool/specialists/input.go:38-51]()"| Spec
    Worker -.->|"[internal/agent/definition.go:29-30]()"| Worker
```
**Sources:** [internal/agent/definition.go:11-30](), [internal/tool/specialists/input.go:38-51](), [internal/engine/l1_test.go:125-165]()

---

### Agent Definitions and Registry

Every agent in the system is backed by an `AgentDefinition`. These definitions specify the agent's identity, allowed tools, and operational constraints.

*   **AgentDefinition**: A schema-driven structure defining `Tier`, `Skills`, `AllowedTools`, and `OutputSchema` [internal/agent/definition.go:46-160]().
*   **Registry**: The `AgentDefinitionRegistry` manages the lifecycle of these definitions, supporting built-ins and dynamic loading from YAML [internal/agent/service.go:108-140]().
*   **AgentService**: Provides CRUD operations and synchronizes the persistent store with the in-memory registry [internal/agent/service.go:18-35]().
*   **Tier Enforcement**: The `TierSubAgent` (L3) requires an `OutputSchema` to drive the `SubmitTaskResult` tool's validation [internal/agent/definition.go:124-128]().

For details on schema validation and the CRUD API, see **[Agent Definitions and Registry](#3.1)**.

**Sources:** [internal/agent/definition.go:46-160](), [internal/agent/service.go:18-140]()

---

### Spawning and Coordination

Agents are instantiated via the `AgentSpawner` interface. The engine implements this interface to run sub-agent query loops [internal/agent/spawner.go:17-22]().

#### Synchronous Spawning (`SpawnSync`)
When an L1 or L2 agent calls a tool that requires a sub-agent (like the `Task` tool), the engine performs a `SpawnSync` [internal/tool/agenttool/agenttool.go:190-200]().
1.  **Configuration**: A `SpawnConfig` defines the prompt, model, `Fork` mode (context inheritance), and `ExpectedOutputs` contract [internal/agent/spawner.go:25-132]().
2.  **Contract Enforcement**: For L3 agents, `ExpectedOutputs` restricts the `SubmitTaskResult` schema, ensuring the agent delivers required artifacts before terminating [internal/agent/spawner.go:92-103]().
3.  **Result Capture**: A `SpawnResult` captures the `Summary`, `Deliverables` (files), `Usage` metrics, and any `ContractFailures` [internal/agent/result.go:6-101]().

#### Coordination Logic
The system uses specialized tools to bridge tiers:
*   **Specialists Tool**: Emma's primary way to delegate complex work to L2 coordinators [internal/tool/specialists/input.go:13-21]().
*   **Task Tool**: The L2's mechanism to spawn L3 workers. It supports both synchronous and asynchronous execution [internal/tool/agenttool/agenttool.go:29-32]().

For details on DAG execution and the Planner, see **[Orchestration and Planning](#3.2)**.

**Sources:** [internal/agent/spawner.go:17-151](), [internal/agent/result.go:6-113](), [internal/tool/agenttool/agenttool.go:29-200]()

---

### Messaging and Async Execution

The engine supports background agent execution to handle long-running tasks without blocking the main interaction.

*   **Async Spawning**: The `Task` tool can launch agents in background mode if `RunInBackground` is set, returning an `agent_id` immediately [internal/tool/agenttool/agenttool.go:157-187]().
*   **Tool Filtering**: Async agents are restricted to a specific whitelist of tools (e.g., `Read`, `WebSearch`, `Bash`) to ensure safety during unattended execution [internal/tool/restrictions.go:103-121]().
*   **Teammate Agents**: In-process teammates have expanded tool access, including task management and messaging tools like `SendMessage` [internal/tool/restrictions.go:123-132]().

For details on the MessageBroker and TeamManager, see **[Async Agents and Messaging](#3.3)**.

#### Code Entity Mapping: Agent Dispatch
This diagram maps the logical flow of a dispatch to the underlying Go types and functions.

```mermaid
graph LR
    subgraph "Engine Components"
        QE["QueryEngine"]
        Reg["AgentDefinitionRegistry"]
    end

    subgraph "Execution Flow"
        Call["SpawnSync(cfg)"]
        Res["SpawnResult"]
    end

    subgraph "Data Contracts"
        Def["AgentDefinition"]
        Cfg["SpawnConfig"]
    end

    QE -->|"implements"| Call
    Call -->|"returns"| Res
    Call -->|"uses"| Cfg
    Cfg -->|"looks up"| Reg
    Reg -->|"contains"| Def

    %% Code Entity Links
    QE -.->|"[internal/engine/dispatch_test.go:49-54]()"| QE
    Call -.->|"[internal/agent/spawner.go:21]()"| Call
    Def -.->|"[internal/agent/definition.go:46]()"| Def
    Res -.->|"[internal/agent/result.go:6]()"| Res
```
**Sources:** [internal/agent/spawner.go:17-132](), [internal/agent/result.go:6-101](), [internal/tool/agenttool/agenttool.go:97-117]()

---

