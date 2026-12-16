<!-- source: DeepWiki mcp.deepwiki.com · repo Skyvern-AI/skyvern · page 5 Workflow System · fetched 2026-11-19 -->

# Workflow System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skyvern/forge/sdk/db/id.py](skyvern/forge/sdk/db/id.py)
- [skyvern/forge/sdk/db/models.py](skyvern/forge/sdk/db/models.py)
- [skyvern/forge/sdk/db/utils.py](skyvern/forge/sdk/db/utils.py)
- [skyvern/forge/sdk/executor/async_executor.py](skyvern/forge/sdk/executor/async_executor.py)
- [skyvern/forge/sdk/routes/agent_protocol.py](skyvern/forge/sdk/routes/agent_protocol.py)
- [skyvern/forge/sdk/schemas/task_v2.py](skyvern/forge/sdk/schemas/task_v2.py)
- [skyvern/forge/sdk/schemas/tasks.py](skyvern/forge/sdk/schemas/tasks.py)
- [skyvern/forge/sdk/workflow/context_manager.py](skyvern/forge/sdk/workflow/context_manager.py)
- [skyvern/forge/sdk/workflow/models/block.py](skyvern/forge/sdk/workflow/models/block.py)
- [skyvern/forge/sdk/workflow/models/parameter.py](skyvern/forge/sdk/workflow/models/parameter.py)
- [skyvern/forge/sdk/workflow/models/workflow.py](skyvern/forge/sdk/workflow/models/workflow.py)
- [skyvern/forge/sdk/workflow/service.py](skyvern/forge/sdk/workflow/service.py)
- [skyvern/schemas/runs.py](skyvern/schemas/runs.py)
- [skyvern/services/block_service.py](skyvern/services/block_service.py)
- [skyvern/services/run_service.py](skyvern/services/run_service.py)
- [skyvern/services/task_v1_service.py](skyvern/services/task_v1_service.py)
- [skyvern/services/task_v2_service.py](skyvern/services/task_v2_service.py)
- [skyvern/services/workflow_service.py](skyvern/services/workflow_service.py)

</details>



The Workflow System in Skyvern is a core part of the platform responsible for defining, executing, and managing workflows composed of modular building blocks. These workflows orchestrate browser automation tasks driven by AI and user configurations. This section provides a high-level overview of the workflow execution architecture, key components, and their relationships, with pointers to deeper child pages.

---

## Overview

At its core, the Workflow System executes structured workflows defined by users or generated dynamically by AI. Each workflow consists of blocks representing discrete operations (e.g., navigation, extraction, conditionals) arranged in control flow patterns. Execution is managed through the central `WorkflowService`, which coordinates running blocks asynchronously, managing state, resolving parameters, and persisting execution details.

The system supports hierarchical workflows with nested loops and conditions, comprehensive parameterization, integration of credential and secret management, and both legacy and advanced task models (Task V1 and Task V2). Execution artifacts like screenshots, logs, and extracted data are stored for audit and debugging.

The system bridges the natural language world of user goals and AI plans into precise, typed code entities and runtime executions using a rich type system for blocks and parameters and a flexible database schema for persistence.

---

## High-Level Architecture

```mermaid
graph LR
    UserInput["User / AI Input (Goals, Parameters)"] --> WorkflowService["WorkflowService<br/>(skyvern/forge/sdk/workflow/service.py)"]
    WorkflowService --> AsyncExecutor["AsyncExecutor<br/>(skyvern/forge/sdk/executor/async_executor.py)"]
    AsyncExecutor --> BlockTypes["Block Type System<br/>(skyvern/forge/sdk/workflow/models/block.py)"]
    BlockTypes --> ParameterManager["Parameters & Context<br/>(skyvern/forge/sdk/workflow/context_manager.py)"]
    ParameterManager --> SecretMgmt["Secret & Credential Management<br/>(Bitwarden, 1Password, Azure Vault)"]
    AsyncExecutor --> TaskModels["Task Models:<br/>Task V1 & Task V2 (Cruise)<br/>(skyvern/services/task_v1_service.py,<br/>skyvern/services/task_v2_service.py)"]
    AsyncExecutor --> Persistence["Database Persistence<br/>(skyvern/forge/sdk/db/models.py,<br/>skyvern/forge/sdk/db/utils.py)"]
    Persistence --> Database["PostgreSQL Database"]
    
    style UserInput fill:#f9f,stroke:#333,stroke-width:1px
    style Database fill:#bbf,stroke:#333,stroke-width:1px
```

- `WorkflowService` orchestrates workflow run lifecycle, executes blocks in order, and handles retries or failure modes.
- `AsyncExecutor` performs asynchronous execution of blocks using concurrency primitives.
- `Block Types System` defines types like `TaskBlock`, `ForLoopBlock`, `ConditionalBlock`, and others that encapsulate execution logic.
- `Parameter and Context Management` resolves parameters including workflow-level, output, context, and credentials using Jinja2-based templating and secret vault integration.
- `Task Models` implement different task execution strategies: Task V1 legacy model and Task V2 (Cruise) for advanced autonomous agents.
- The `Persistence` layer stores workflow definitions, runs, block outputs, parameters, and artifacts, supporting versioning and multi-tenancy.

Sources: [skyvern/forge/sdk/workflow/service.py:1-183](), [skyvern/forge/sdk/workflow/models/block.py:1-149](), [skyvern/forge/sdk/workflow/context_manager.py:1-130](), [skyvern/services/task_v2_service.py:1-87](), [skyvern/forge/sdk/db/models.py:10-140]()

---

## Workflow Execution Service

The `WorkflowService` is the centerpiece service responsible for preparing, running, and managing workflows at runtime. It sets up workflow runs (`WorkflowRun`), creates and updates blocks within runs, handles block execution via the `AsyncExecutor`, and manages error handling and retries.

Key responsibilities include:

- Loading and validating workflow definitions.
- Initializing run context with parameters and secrets.
- Managing the main execution loop (`_execute_workflow_internal` [skyvern/forge/sdk/workflow/service.py:1000-1000]()) that dispatches blocks in sequence or control flow order.
- Interfacing with asynchronous executors to run blocks concurrently or sequentially.
- Persisting outputs, statuses, and artifacts to the database.

This service integrates deeply with context management and the block type system to resolve parameters, execute blocks, and collect results.

For detailed mechanics of workflow run setup, execution loop logic, block resolution, and orchestration, see the child page: [Workflow Execution Service](#5.1).

Sources: [skyvern/forge/sdk/workflow/service.py:1-183](), [skyvern/services/workflow_service.py:1-50]()

---

## Block Type System

Blocks are the modular execution units within workflows. The block type system defines a hierarchy of block classes embodying functionality and control flow, including but not limited to:

- `TaskBlock` [skyvern/forge/sdk/workflow/models/block.py:136-136](): Executes a single task (e.g., navigation, extraction).
- `ForLoopBlock` [skyvern/forge/sdk/workflow/models/block.py:142-142](): Repeats nested blocks over an iterable.
- `WhileLoopBlock` [skyvern/forge/sdk/workflow/models/block.py:150-150](): Loops while a condition holds.
- `ConditionalBlock` [skyvern/forge/sdk/workflow/models/block.py:139-139](): Executes branches based on condition evaluation.
- `NavigationBlock` [skyvern/forge/sdk/workflow/models/block.py:144-144](): Represents page navigations.
- `ExtractionBlock` [skyvern/forge/sdk/workflow/models/block.py:140-140](): Handles data extraction logic.
- `TextPromptBlock` [skyvern/forge/sdk/workflow/models/block.py:149-149](): For text-based prompt interactions.
- `TaskV2Block` [skyvern/forge/sdk/workflow/models/block.py:148-148](): The advanced block type supporting Task V2 model.

Each block defines its execution contract, including input parameters, outputs, and side effects. The system supports nested blocks enabling complex workflow structures.

For deep explanations of block implementations, execution patterns, and control flow blocks, see: [Block Type System](#5.2).

Sources: [skyvern/forge/sdk/workflow/models/block.py:1-149]()

---

## Parameter and Context Management

Workflow execution depends heavily on parameters that influence block behavior, outputs, and data flow. Parameters are typed and scoped, including:

- **Workflow Parameters**: Inputs provided to workflows, represented by `WorkflowParameter` [skyvern/forge/sdk/workflow/models/parameter.py:167-167]().
- **Context Parameters**: Metadata and runtime context, represented by `ContextParameter` [skyvern/forge/sdk/workflow/models/parameter.py:163-163]().
- **Credential Parameters**: Secrets resolved via integrated vaults, represented by `CredentialParameter` [skyvern/forge/sdk/workflow/models/parameter.py:164-164]() and its specialized types like `BitwardenLoginCredentialParameter` [skyvern/forge/sdk/workflow/models/parameter.py:159-159](), `OnePasswordCredentialParameter` [skyvern/forge/sdk/workflow/models/parameter.py:165-165](), and `AzureVaultCredentialParameter` [skyvern/forge/sdk/workflow/models/parameter.py:161-161]().
- **Output Parameters**: Variables produced by blocks, represented by `OutputParameter` [skyvern/forge/sdk/workflow/models/parameter.py:166-166]().

The system uses a `WorkflowRunContext` [skyvern/forge/sdk/workflow/context_manager.py:118-118]() to represent the current execution context, managing parameter values and supporting reference resolution using Jinja2 templating with strict validation via `jinja_sandbox_env` [skyvern/forge/sdk/workflow/context_manager.py:76-76]().

Secret management integrates with Bitwarden, 1Password, Azure Vault, and AWS Secrets Manager to fetch sensitive data securely. The `resolve_credential_parameter_binding` function [skyvern/forge/sdk/workflow/context_manager.py:101-105]() handles the resolution of credential IDs.

Context propagation and parameter substitution maintain execution consistency and enable dynamic parameter evaluation during runtime.

For full details on parameter types, templating, secret integration, and context lifecycle, see: [Parameter and Context Management](#5.3).

Sources: [skyvern/forge/sdk/workflow/context_manager.py:1-130](), [skyvern/forge/sdk/workflow/models/parameter.py:1-100]()

---

## Task Execution Models

Skyvern supports two primary task execution models within workflows:

- **Task V1**: The original task execution model based on the `TaskModel` [skyvern/forge/sdk/db/models.py:90-90](), `StepModel` [skyvern/forge/sdk/db/models.py:156-156](), and `ActionModel` [skyvern/forge/sdk/db/models.py:200-200](). It implements linear step execution with detailed action handlers, managed by `task_v1_service` [skyvern/services/task_v1_service.py:1-50]().

- **Task V2 (Cruise)**: A modern autonomous agent-like model implemented in `TaskV2Model` [skyvern/forge/sdk/db/models.py:219-219](). It supports multi-iteration planning, LLM-driven autonomous action planning, and complex goal achievement cycles, managed by `task_v2_service` [skyvern/services/task_v2_service.py:1-87](). The `_get_task_v2_llm_api_handler` function [skyvern/services/task_v2_service.py:137-139]() demonstrates its LLM integration.

The workflow engine integrates both task models, allowing workflows to invoke tasks using either legacy or advanced models depending on configuration and task type. The `WorkflowService` [skyvern/forge/sdk/workflow/service.py:1-183]() orchestrates the execution of `TaskBlock` [skyvern/forge/sdk/workflow/models/block.py:136-136]() and `TaskV2Block` [skyvern/forge/sdk/workflow/models/block.py:148-148]() types.

The task services handle task lifecycle, status tracking, termination, and integration with workflow block executions.

For detailed discussion of Task V1 vs Task V2, autonomous planning, and task lifecycle, see: [Task Execution Models](#5.4).

Sources: [skyvern/services/task_v1_service.py:1-50](), [skyvern/services/task_v2_service.py:1-87](), [skyvern/forge/sdk/workflow/service.py:200-350]()

---

## Database Schema and Persistence

Workflow system data persistence is implemented via SQLAlchemy ORM models connected to a PostgreSQL database. The `AgentDB` client provides an async interface for all database operations enabling transactional and safe data access.

### Key Schema Components

- `WorkflowModel` [skyvern/forge/sdk/db/models.py:270-270]() and `WorkflowRunModel` [skyvern/forge/sdk/db/models.py:300-300](): Store workflow definitions and execution runs with versioning.
- `WorkflowRunBlockModel` [skyvern/forge/sdk/db/models.py:330-330](): Stores individual block executions within workflow runs.
- `TaskModel` [skyvern/forge/sdk/db/models.py:90-90](), `StepModel` [skyvern/forge/sdk/db/models.py:156-156](), `ActionModel` [skyvern/forge/sdk/db/models.py:200-200](): Represent task executions and their steps/actions for Task V1.
- `TaskV2Model` [skyvern/forge/sdk/db/models.py:219-219](): Represents Task V2 execution data.
- `ArtifactModel` [skyvern/forge/sdk/db/models.py:350-350](): Stores references to screenshots, videos, HAR files, and other execution artifacts.
- `WorkflowParameterModel` [skyvern/forge/sdk/db/models.py:280-280]() and `WorkflowRunParameterModel` [skyvern/forge/sdk/db/models.py:310-310](): Store workflow parameter definitions and run-time parameter values.
- `OutputParameterModel` [skyvern/forge/sdk/db/models.py:290-290]() and `WorkflowRunOutputParameterModel` [skyvern/forge/sdk/db/models.py:320-320](): Store output parameter definitions and output values from runs.
- `OrganizationModel` [skyvern/forge/sdk/db/models.py:188-188]() and related auth token models support multi-tenancy and access control.

### Persistence Patterns

- All data modifications use async context managers for transactional safety.
- Conversion utilities in `skyvern/forge/sdk/db/utils.py` [skyvern/forge/sdk/db/utils.py:1-106]() translate between SQLAlchemy models and Pydantic schemas for seamless domain layer integration.
- Artifacts are linked via nullable foreign keys to various execution entities (tasks, steps, blocks).
- Workflow runs store hierarchical nested blocks, supporting loops and conditional structures.
- Versioning ensures immutability of workflow definitions while enabling updates.

### Persistence Component Diagram

```mermaid
graph TB
    AgentDB["AgentDB Client<br/>(skyvern/forge/sdk/db/client.py)"] --> AsyncSession["AsyncSession<br/>async_sessionmaker"]
    AsyncSession --> ORMModels["SQLAlchemy Models<br/>(skyvern/forge/sdk/db/models.py)"]
    ORMModels --> WorkflowModels["WorkflowModel<br/>WorkflowRunModel<br/>WorkflowRunBlockModel"]
    ORMModels --> TaskModels["TaskModel<br/>StepModel<br/>ActionModel"]
    ORMModels --> TaskV2Model["TaskV2Model"]
    ORMModels --> ParameterModels["WorkflowParameterModel<br/>WorkflowRunParameterModel<br/>OutputParameterModel"]
    ORMModels --> ArtifactModel["ArtifactModel"]
    ORMModels --> OrganizationModel["OrganizationModel"]
    AgentDB -- Converts --> SchemaModels["Pydantic Schemas<br/>(skyvern/forge/sdk/schemas/*.py)"]
    AgentDB --> Database["PostgreSQL"]
```

Sources: [skyvern/forge/sdk/db/models.py:80-148](), [skyvern/forge/sdk/db/utils.py:110-180](), [skyvern/forge/sdk/workflow/service.py:200-350]()

---

## Summary

The Workflow System brings together:

- A service layer orchestrating workflow runs and block execution.
- A sophisticated block type system enabling modular workflow construction.
- Rich parameter and context management supporting dynamic execution and credential security.
- Dual task execution models accommodating legacy and advanced autonomous agents.
- A robust persistence layer tracking workflow state, parameters, and artifacts.

For implementation details on these subsystems, visit the corresponding child pages:

- [Workflow Execution Service](#5.1)
- [Block Type System](#5.2)
- [Parameter and Context Management](#5.3)
- [Task Execution Models](#5.4)
- [Database Schema and Persistence](#5.5)

This layered modular design provides Skyvern with flexibility, scalability, and extensibility for managing complex AI-driven browser automation workflows.

---

*End of Section 5 — Workflow System*

---

