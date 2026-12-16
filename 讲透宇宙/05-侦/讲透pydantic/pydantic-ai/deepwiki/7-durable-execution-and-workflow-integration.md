<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai · page 7 Durable Execution and Workflow Integration · fetched 2026-11-25 -->

# Durable Execution and Workflow Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/durable_execution/backends.md](docs/durable_execution/backends.md)
- [docs/durable_execution/dbos.md](docs/durable_execution/dbos.md)
- [docs/durable_execution/prefect.md](docs/durable_execution/prefect.md)
- [docs/durable_execution/temporal.md](docs/durable_execution/temporal.md)
- [pydantic_ai_slim/pydantic_ai/.agents/skills/building-pydantic-ai-agents/references/ORCHESTRATION-AND-INTEGRATIONS.md](pydantic_ai_slim/pydantic_ai/.agents/skills/building-pydantic-ai-agents/references/ORCHESTRATION-AND-INTEGRATIONS.md)
- [pydantic_ai_slim/pydantic_ai/durable_exec/__init__.py](pydantic_ai_slim/pydantic_ai/durable_exec/__init__.py)
- [pydantic_ai_slim/pydantic_ai/durable_exec/_base.py](pydantic_ai_slim/pydantic_ai/durable_exec/_base.py)
- [pydantic_ai_slim/pydantic_ai/durable_exec/_capability_operation.py](pydantic_ai_slim/pydantic_ai/durable_exec/_capability_operation.py)
- [pydantic_ai_slim/pydantic_ai/durable_exec/_toolset.py](pydantic_ai_slim/pydantic_ai/durable_exec/_toolset.py)
- [pydantic_ai_slim/pydantic_ai/durable_exec/_utils.py](pydantic_ai_slim/pydantic_ai/durable_exec/_utils.py)
- [pydantic_ai_slim/pydantic_ai/durable_exec/dbos/_durability.py](pydantic_ai_slim/pydantic_ai/durable_exec/dbos/_durability.py)
- [pydantic_ai_slim/pydantic_ai/durable_exec/dbos/_operation_backend.py](pydantic_ai_slim/pydantic_ai/durable_exec/dbos/_operation_backend.py)
- [pydantic_ai_slim/pydantic_ai/durable_exec/prefect/_durability.py](pydantic_ai_slim/pydantic_ai/durable_exec/prefect/_durability.py)
- [pydantic_ai_slim/pydantic_ai/durable_exec/prefect/_operation_backend.py](pydantic_ai_slim/pydantic_ai/durable_exec/prefect/_operation_backend.py)
- [pydantic_ai_slim/pydantic_ai/durable_exec/temporal/__init__.py](pydantic_ai_slim/pydantic_ai/durable_exec/temporal/__init__.py)
- [pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_durability.py](pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_durability.py)
- [pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_model_errors.py](pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_model_errors.py)
- [pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_operation_backend.py](pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_operation_backend.py)
- [scripts/durable_exec_contract.json](scripts/durable_exec_contract.json)
- [tests/durable_exec/temporal/_shared.py](tests/durable_exec/temporal/_shared.py)
- [tests/durable_exec/temporal/conftest.py](tests/durable_exec/temporal/conftest.py)
- [tests/durable_exec/temporal/test_agent.py](tests/durable_exec/temporal/test_agent.py)
- [tests/durable_exec/temporal/test_child_workflows.py](tests/durable_exec/temporal/test_child_workflows.py)
- [tests/durable_exec/temporal/test_durability.py](tests/durable_exec/temporal/test_durability.py)
- [tests/durable_exec/temporal/test_model_and_serialization.py](tests/durable_exec/temporal/test_model_and_serialization.py)
- [tests/durable_exec/temporal/test_toolsets.py](tests/durable_exec/temporal/test_toolsets.py)
- [tests/durable_exec/test_capability_durable_operation.py](tests/durable_exec/test_capability_durable_operation.py)
- [tests/durable_exec/test_dbos.py](tests/durable_exec/test_dbos.py)
- [tests/durable_exec/test_durable_exec_compat.py](tests/durable_exec/test_durable_exec_compat.py)
- [tests/durable_exec/test_durable_operation.py](tests/durable_exec/test_durable_operation.py)
- [tests/durable_exec/test_prefect.py](tests/durable_exec/test_prefect.py)
- [tests/durable_exec/test_temporal_skip_gating.py](tests/durable_exec/test_temporal_skip_gating.py)

</details>



This page explains the durable execution integrations for Pydantic AI agents, including support for **Temporal**, **DBOS**, **Prefect**, **Restate**, **Airflow**, and **Kitaru**. These integrations enable fault-tolerant, long-running agent executions by offloading model requests and tool calls to managed activities, steps, or tasks that support automatic retries, state persistence, and recovery.

For information about the base agent system, see [Core Agent System](#2).

## Overview

Durable execution transforms standard agents into workflow-compatible entities that can survive process crashes and transient failures. The framework has evolved from using legacy wrapper agents to a composable **Capabilities** system using classes like `TemporalDurability`, `DBOSDurability`, and `PrefectDurability`. These capabilities wrap model requests, tool executions, and MCP server communications to route them appropriately through workflow orchestrators. Outside durable workflows, the agent behaves as a normal agent without overhead.

### Orchestration Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        WF["DurableWorkflow"]
        STEP["AtomicStepOrActivity"]
        CTX["ExecutionContext"]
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
        RUN["AgentRun"]
        TOOL["ToolExecution"]
        MODEL["ModelRequest"]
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

[Temporal](https://temporal.io) is a popular durable execution platform natively supported by Pydantic AI. It uses durable workflows and activities to ensure reliable, fault-tolerant long-running program execution. Pydantic AI integrates natively with Temporal, enabling agents to offload model requests, tool calls, and MCP server communication to Temporal activities, while the coordination logic runs inside Temporal workflows.

For details, see [Temporal Integration](#7.1).

Sources: [docs/durable_execution/temporal.md:1-130](), [pydantic_ai_slim/pydantic_ai/durable_exec/temporal/_durability.py:146-150]()


---

## DBOS Integration (#7.2)

[DBOS](https://www.dbos.dev/) is a lightweight durable execution library that checkpoints workflow state into a SQL database (Postgres or SQLite). Pydantic AI integrates with DBOS through the `DBOSDurability` capability to make agent runs durable inside DBOS workflows.

For details, see [DBOS Integration](#7.2).

Sources: [docs/durable_execution/dbos.md:1-123](), [pydantic_ai_slim/pydantic_ai/durable_exec/dbos/_durability.py:60-138]()


---

## Prefect, Restate, Airflow, and Kitaru Integration (#7.3)

Prefect provides a Python-first workflow orchestration system with transactional semantics. The `PrefectDurability` capability enables Pydantic AI agents to run model requests, tool calls, and MCP communication inside Prefect flows and tasks. Additional integrations cover Restate, Airflow, and Kitaru for flexible workflow orchestration.

For details, see [Prefect, Restate, Airflow, and Kitaru Integration](#7.3).

Sources: [docs/durable_execution/prefect.md:1-110]()


---

## Durable Capabilities and Operations (#7.4)

The `durable_exec` capability-operation layer provides a foundational abstraction for integrating Pydantic AI agents with various workflow orchestrators. This layer ensures that core agent functionalities like model requests and tool calls are executed durably and replay-safely across different backends.

For details, see [Durable Capabilities and Operations](#7.4).

Sources: [pydantic_ai_slim/pydantic_ai/durable_exec/_base.py:191-194](), [pydantic_ai_slim/pydantic_ai/durable_exec/_operation_backend.py:107-110](), [pydantic_ai_slim/pydantic_ai/durable_exec/_spec.py:1-108]()


---

## Agent-to-Agent Communication (A2A) (#7.5)

The Agent-to-Agent (A2A) protocol enables inter-agent interoperability, task delegation, and artifact sharing. 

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

