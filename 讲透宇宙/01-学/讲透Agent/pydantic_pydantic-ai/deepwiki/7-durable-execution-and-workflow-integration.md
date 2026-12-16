<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai · page 7 Durable Execution and Workflow Integration · fetched 2026-11-13 -->

# Durable Execution and Workflow Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/durable_execution/dbos.md](docs/durable_execution/dbos.md)
- [docs/durable_execution/prefect.md](docs/durable_execution/prefect.md)
- [docs/durable_execution/temporal.md](docs/durable_execution/temporal.md)
- [pydantic_ai_slim/pydantic_ai/.agents/skills/building-pydantic-ai-agents/references/ORCHESTRATION-AND-INTEGRATIONS.md](pydantic_ai_slim/pydantic_ai/.agents/skills/building-pydantic-ai-agents/references/ORCHESTRATION-AND-INTEGRATIONS.md)
- [pydantic_ai_slim/pydantic_ai/_run_context.py](pydantic_ai_slim/pydantic_ai/_run_context.py)
- [pydantic_ai_slim/pydantic_ai/durable_exec/_base.py](pydantic_ai_slim/pydantic_ai/durable_exec/_base.py)
- [pydantic_ai_slim/pydantic_ai/durable_exec/_toolset.py](pydantic_ai_slim/pydantic_ai/durable_exec/_toolset.py)
- [pydantic_ai_slim/pydantic_ai/durable_exec/dbos/_durability.py](pydantic_ai_slim/pydantic_ai/durable_exec/dbos/_durability.py)
- [pydantic_ai_slim/pydantic_ai/durable_exec/dbos/_operation_backend.py](pydantic_ai_slim/pydantic_ai/durable_exec/dbos/_operation_backend.py)
- [pydantic_ai_slim/pydantic_ai/durable_exec/prefect/_cache_policies.py](pydantic_ai_slim/pydantic_ai/durable_exec/prefect/_cache_policies.py)
- [pydantic_ai_slim/pydantic_ai/durable_exec/prefect/_durability.py](pydantic_ai_slim/pydantic_ai/durable_exec/prefect/_durability.py)
- [pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_activity_execution.py](pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_activity_execution.py)
- [pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_durability.py](pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_durability.py)
- [pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_model_errors.py](pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_model_errors.py)
- [pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_operation_backend.py](pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_operation_backend.py)
- [pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_run_context.py](pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_run_context.py)
- [scripts/durable_exec_contract.json](scripts/durable_exec_contract.json)
- [tests/durable_exec/temporal/_shared.py](tests/durable_exec/temporal/_shared.py)
- [tests/durable_exec/temporal/conftest.py](tests/durable_exec/temporal/conftest.py)
- [tests/durable_exec/temporal/test_agent.py](tests/durable_exec/temporal/test_agent.py)
- [tests/durable_exec/temporal/test_child_workflows.py](tests/durable_exec/temporal/test_child_workflows.py)
- [tests/durable_exec/temporal/test_durability.py](tests/durable_exec/temporal/test_durability.py)
- [tests/durable_exec/temporal/test_model_and_serialization.py](tests/durable_exec/temporal/test_model_and_serialization.py)
- [tests/durable_exec/temporal/test_toolsets.py](tests/durable_exec/temporal/test_toolsets.py)
- [tests/durable_exec/test_dbos.py](tests/durable_exec/test_dbos.py)
- [tests/durable_exec/test_durable_exec_compat.py](tests/durable_exec/test_durable_exec_compat.py)
- [tests/durable_exec/test_durable_operation.py](tests/durable_exec/test_durable_operation.py)
- [tests/durable_exec/test_prefect.py](tests/durable_exec/test_prefect.py)
- [tests/durable_exec/test_temporal_skip_gating.py](tests/durable_exec/test_temporal_skip_gating.py)
- [tests/harness/step_persistence/test_durable_step_persistence.py](tests/harness/step_persistence/test_durable_step_persistence.py)

</details>



This page explains the durable execution integrations for Pydantic AI agents, including support for **Temporal**, **DBOS**, **Prefect**, **Restate**, **Airflow**, and **Kitaru**. These integrations enable fault-tolerant, long-running agent executions by offloading model requests and tool calls to managed activities, steps, or tasks that support automatic retries, state persistence, and recovery.

For information about the base agent system, see [Core Agent System](#2).

## Overview

Durable execution transforms standard agents into workflow-compatible entities that can survive process crashes and transient failures. The framework has evolved from using "Wrapper Agents" (like `TemporalAgent` or `DBOSAgent`) to a more composable **Capabilities** system using classes like `TemporalDurability`, `DBOSDurability`, and `PrefectDurability`. These capabilities wrap model requests, tool executions, and MCP server communications to route them appropriately through the workflow orchestrators. Outside durable workflows, the agent behaves as a normal agent without overhead.

The following diagrams map high-level workflow concepts to the specific code entities used in the Pydantic AI implementation.

### Orchestration Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        WF["Durable Workflow"]
        STEP["Atomic Step / Activity"]
        CTX["Execution Context"]
    end

    subgraph "Code Entity Space"
        T_DUR["TemporalDurability"]
        D_DUR["DBOSDurability"]
        P_DUR["PrefectDurability"]
        
        T_MODEL["TemporalModel"]
        D_MODEL["DBOSModel"]
        P_MODEL["PrefectModel"]
        
        T_RC["TemporalRunContext"]
        D_RC["deserialize_run_context"]
    end

    WF --- T_DUR
    WF --- D_DUR
    WF --- P_DUR
    
    STEP --- T_MODEL
    STEP --- D_MODEL
    STEP --- P_MODEL
    
    CTX --- T_RC
    CTX --- D_RC
```
Sources: [pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_durability.py:146-150](), [pydantic_ai_slim/pydantic_ai/durable_exec/dbos/_durability.py:60-63](), [pydantic_ai_slim/pydantic_ai/durable_exec/prefect/_durability.py:43-63](), [pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_run_context.py:1-50]()

### Execution Lifecycle Mapping

```mermaid
graph LR
    subgraph "Natural Language Space"
        RUN["Agent Run"]
        TOOL["Tool Execution"]
        MODEL["Model Request"]
    end

    subgraph "Code Entity Space"
        AGENT_RUN["Agent.run"]
        TOOL_CALL["AbstractToolset.call_tool"]
        MODEL_REQ["Model.request"]
        
        T_ACT["temporalio.activity.defn"]
        D_STEP["dbos.DBOS.step"]
        P_TASK["prefect.task"]
    end

    RUN --> AGENT_RUN
    TOOL --> TOOL_CALL
    MODEL --> MODEL_REQ

    AGENT_RUN -- "Offloaded to" --> T_ACT
    TOOL_CALL -- "Offloaded to" --> D_STEP
    MODEL_REQ -- "Offloaded to" --> P_TASK
```
Sources: [pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_toolset.py:1-50](), [pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_durability.py:146-150](), [pydantic_ai_slim/pydantic_ai/durable_exec/dbos/_durability.py:60-63](), [pydantic_ai_slim/pydantic_ai/durable_exec/prefect/_durability.py:43-63]()


---

## Temporal Integration (#7.1)

[Temporal](https://temporal.io) is a popular [durable execution](https://docs.temporal.io/evaluate/understanding-temporal#durable-execution) platform that's natively supported by Pydantic AI. It uses durable workflows and activities to ensure reliable, fault-tolerant long-running program execution. Pydantic AI integrates natively with Temporal, enabling agents to offload model requests, tool calls, and MCP server communication to Temporal activities, while the coordination logic runs inside Temporal workflows.

### How It Works

- **Temporal workflows** ([`workflow.defn`](https://docs.temporal.io/workflow-definition)) represent the deterministic, replayable control flow (encoding the agent run loop).
- **Temporal activities** ([`activity.defn`](https://docs.temporal.io/activities)) execute non-deterministic and I/O-bound tasks — like model requests and tool executions.
- Temporal preserves workflow state on its server, enabling automatic retries and crash recovery.
- Agents become durable when run inside a Temporal workflow; outside workflows, execution is normal and non-durable.
- Attach the `TemporalDurability` capability ([pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_durability.py:146-150]()) to an agent to enable this routing transparently.

For details, see [Temporal Integration](#7.1).

### Key Code Entities

- `TemporalDurability` ([pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_durability.py:146-150]()): Capability class handling routing of I/O.
- `PydanticAIWorkflow`: Base workflow class coordinating agent runs.
- `PydanticAIPlugin`: Temporal plugin for serialization and sandboxing.

Sources: [docs/durable_execution/temporal.md:1-130](), [pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_durability.py:146-150]()


---

## DBOS Integration (#7.2)

[DBOS](https://www.dbos.dev/) is a lightweight [durable execution](https://docs.dbos.dev/architecture) library that checkpoints workflow state into a SQL database (Postgres or SQLite). Pydantic AI integrates with DBOS through the `DBOSDurability` capability ([pydantic_ai_slim/pydantic_ai/durable_exec/dbos/_durability.py:60-63]()) to make agent runs durable inside DBOS workflows.

### How It Works

- DBOS workflows require deterministic logic and checkpoint state, while steps can perform the I/O-bound, non-deterministic parts.
- Model requests and MCP communication are wrapped in steps decorated by `@DBOS.step`.
- Agents run as durable runs when executed inside a `@DBOS.workflow`.
- The `DBOSDurability` capability automatically discovers the agent's model, name, and toolsets and routes accordingly.
- Outside a workflow, the agent acts as a normal, non-durable agent.

For details, see [DBOS Integration](#7.2).

### Key Code Entities

- `DBOSDurability` ([pydantic_ai_slim/pydantic_ai/durable_exec/dbos/_durability.py:60-63]()): The composable capability wrapping durable execution through DBOS steps.
- Legacy `DBOSAgent` wrapper-agent (deprecated, superseded by the capability).

### Architecture Diagram

```mermaid
graph TD
    Client["Clients (HTTP, RPC, Kafka, etc.)"] --> App["Application Servers"]
    App --> PydanticAI_DBOS["Pydantic AI + DBOS"]
    PydanticAI_DBOS --> DB["Database (Postgres/SQLite)"]
    subgraph PydanticAI_DBOS
        WF["Workflows (Agent Run Loop)"]
        Steps["Steps (Tool, MCP, Model)"]
        Queues["Queues, Cron Jobs, Messaging"]
    end
    Queues --> DB
    WF --> Steps
    Steps --> DB
```
Sources: [docs/durable_execution/dbos.md:23-45](), [pydantic_ai_slim/pydantic_ai/durable_exec/dbos/_durability.py:60-63]()

Sources: [docs/durable_execution/dbos.md:1-123](), [pydantic_ai_slim/pydantic_ai/durable_exec/dbos/_durability.py:60-138]()


---

## Prefect, Restate, Airflow, and Kitaru Integration (#7.3)

### Prefect Integration

Prefect provides a Python-first workflow orchestration system with transactional semantics. The `PrefectDurability` capability enables Pydantic AI agents to run model requests, tool calls, and MCP communication inside Prefect flows and tasks.

- **Flows** ([`@flow`](https://docs.prefect.io/v3/concepts/flows/)) correspond to durable agent runs.
- **Tasks** ([`@task`](https://docs.prefect.io/v3/concepts/tasks/)) represent model requests, tool executions, and MCP steps.
- Prefect tasks support caching, retries, and monitoring.
- The `PrefectDurability` capability transparently routes calls when the agent runs inside Prefect flows.

### Other Orchestration Systems

Pydantic AI also supports integration with other platforms:

- **Restate**: Lightweight durable execution runtime based on event journaling.
- **Apache Airflow**: Batch-oriented orchestration for agent workflows.
- **Kitaru**: Workflow orchestration with a temporal model.

For details, see [Prefect, Restate, Airflow, and Kitaru Integration](#7.3).

### Architecture Diagram

```mermaid
graph LR
    PrefectServer["Prefect Server or Cloud (Scheduling, UI)"]
    PrefectServer --> AppProcess["Application Process"]
    AppProcess --> Flow["Flow (Agent.run)"]
    Flow --> Task_Model["Task (Model API)"]
    Flow --> Task_Tool["Task (Tool)"]
    Flow --> Task_MCP["Task (MCP Tool)"]
    Task_Model --> ResultStorage["Result Storage (Local FS, S3, etc.)"]
    Task_Tool --> ResultStorage
    Task_MCP --> ResultStorage
    ResultStorage --> ExternalAPIs["External APIs, databases, services"]
```
Sources: [docs/durable_execution/prefect.md:21-55]()

Sources: [docs/durable_execution/prefect.md:1-110]()

---

## Durable Capabilities and Operations (#7.4)

The `durable_exec` capability-operation layer provides a foundational abstraction for integrating Pydantic AI agents with various workflow orchestrators. This layer ensures that core agent functionalities like model requests and tool calls are executed durably and replay-safely across different backends.

### How It Works

- **Capability-Operation Layer**: This layer defines how agent operations (e.g., `Model.request`, `AbstractToolset.call_tool`) are transformed into durable units (activities, steps, tasks) specific to each orchestrator.
- **Operation Backends**: Each orchestrator (Temporal, DBOS, Prefect) provides a concrete implementation of `DurableOperationBackend` ([pydantic_ai_slim/pydantic_ai/durable_exec/_operation_backend.py:107-110]()) that handles the execution and state management of these durable units.
- **Replay Safety**: The system ensures that capabilities maintain replay-safe behavior, meaning that re-executing a durable unit with the same inputs yields the same results, crucial for fault tolerance and recovery.
- **`BaseDurabilityCapability`**: This abstract class ([pydantic_ai_slim/pydantic_ai/durable_exec/_base.py:191-194]()) provides the common framework for all durable execution capabilities, managing the wrapping of models and toolsets.

For details, see [Durable Capabilities and Operations](#7.4).

### Key Code Entities

- `BaseDurabilityCapability` ([pydantic_ai_slim/pydantic_ai/durable_exec/_base.py:191-194]()): Abstract base class for all durability capabilities.
- `DurableOperationBackend` ([pydantic_ai_slim/pydantic_ai/durable_exec/_operation_backend.py:107-110]()): Interface for orchestrator-specific operation execution.
- `DurabilityEngineSpec` ([pydantic_ai_slim/pydantic_ai/durable_exec/_spec.py:1-108]()): Specifies engine-specific behaviors and configurations.

Sources: [pydantic_ai_slim/pydantic_ai/durable_exec/_base.py:191-194](), [pydantic_ai_slim/pydantic_ai/durable_exec/_operation_backend.py:107-110](), [pydantic_ai_slim/pydantic_ai/durable_exec/_spec.py:1-108]()

---

## Agent-to-Agent Communication (A2A) (#7.5)

The Agent-to-Agent (A2A) protocol enables inter-agent interoperability, task delegation, and artifact sharing. This communication pattern is useful for multi-agent systems requiring task management across different environments.

> **Warning:** The built-in A2A support is deprecated in favor of the newer `fasta2a` package.

For details, see [Agent-to-Agent Communication (A2A)](#7.5).

---

## Comparison of Durable Execution Capabilities

| Feature               | Temporal                                | DBOS                                    | Prefect                                |
|-----------------------|---------------------------------------|----------------------------------------|---------------------------------------|
| **Capability Class**   | `TemporalDurability` ([pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_durability.py:146-150]()) | `DBOSDurability` ([pydantic_ai_slim/pydantic_ai/durable_exec/dbos/_durability.py:60-63]()) | `PrefectDurability` |
| **Primary Durable Unit**| Activity (`@temporalio.activity.defn`) | Step (`@DBOS.step`)                    | Task (`@prefect.task`)                |
| **Persistence Layer** | Temporal Server                       | Relational Database (Postgres, SQLite) | Result Storage (Local FS, S3, etc.)  |
| **Typical Runtime**    | Workflow + Activities                  | Workflows + Steps                      | Flows + Tasks                        |
| **Retry and Recovery**| Workflow and activity retries, replay| Step checkpointing and restart       | Transactional tasks with caching    |

---

For detailed usage, patterns, and code examples, see the respective child pages:

- [Temporal Integration](#7.1)
- [DBOS Integration](#7.2)
- [Prefect, Restate, Airflow, and Kitaru Integration](#7.3)
- [Durable Capabilities and Operations](#7.4)
- [Agent-to-Agent Communication (A2A)](#7.5)

---

Sources:
[docs/durable_execution/temporal.md](),
[docs/durable_execution/dbos.md](),
[docs/durable_execution/prefect.md](),
[pydantic_ai_slim/pydantic_ai/durable_exec/_base.py:191-194](),
[pydantic_ai_slim/pydantic_ai/durable_exec/_operation_backend.py:107-110](),
[pydantic_ai_slim/pydantic_ai/durable_exec/_spec.py:1-108](),
[pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_durability.py:146-150](),
[pydantic_ai_slim/pydantic_ai/durable_exec/dbos/_durability.py:60-63]()

---

