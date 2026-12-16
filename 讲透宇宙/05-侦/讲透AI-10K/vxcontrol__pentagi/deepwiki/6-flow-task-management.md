<!-- source: DeepWiki mcp.deepwiki.com · repo vxcontrol/pentagi · page 6 Flow & Task Management · fetched 2026-11-19 -->

# Flow & Trust / Flow & Task Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/cmd/installer/processor/docker.go](backend/cmd/installer/processor/docker.go)
- [backend/cmd/installer/wizard/models/docker_form.go](backend/cmd/installer/wizard/models/docker_form.go)
- [backend/docs/docker.md](backend/docs/docker.md)
- [backend/docs/flow_execution.md](backend/docs/flow_execution.md)
- [backend/pkg/controller/assistant.go](backend/pkg/controller/assistant.go)
- [backend/pkg/controller/flow.go](backend/pkg/controller/flow.go)
- [backend/pkg/docker/client.go](backend/pkg/docker/client.go)
- [backend/pkg/docker/client_test.go](backend/pkg/docker/client_test.go)
- [backend/pkg/tools/terminal.go](backend/pkg/tools/terminal.go)
- [backend/pkg/tools/terminal_test.go](backend/pkg/tools/terminal_test.go)
- [backend/pkg/tools/tools.go](backend/pkg/tools/tools.go)
- [examples/guides/vllm-qwen35-27b-fp8.md](examples/guides/vllm-qwen35-27b-fp8.md)
- [examples/proposals/evidence_chain.md](examples/proposals/evidence_chain.md)
- [examples/proposals/osint-integration-scenarios.md](examples/proposals/osint-integration-scenarios.md)

</details>



This document explains how PentAGI orchestrates penetration testing workflows through a hierarchical task decomposition system. The system breaks down high-level penetration testing goals (Flows) into executable work units (Tasks and Subtasks), managing their lifecycle through specialized AI agents and workers.

For information about:
- Individual agent implementations (Pentester, Coder, Searcher, etc.), see [AI Agent System](#7)
- Tool execution and handler architecture, see [Tools Framework](#8)
- LLM provider abstraction, see [LLM Provider System](#5)
- Database schema details, see [Data Model & Database Schema](#2.2)

---

## Task Hierarchy Overview

PentAGI organizes work into a three-level hierarchy: **Flows** contain **Tasks**, which contain **Subtasks**. Each level represents progressively more granular work units with distinct status lifecycles, coordinated by nesting worker controllers in the backend application.

### Entity Structure & Code Mapping

The following diagram bridges the high-level workflow concepts (Natural Language Space) to the actual database models and Go backend structures (Code Entity Space) defined in the `database` and `controller` packages.

```mermaid
erDiagram
    "database.Flow" ||--o{ "database.Task" : "contains"
    "database.Task" ||--o{ "database.Subtask" : "contains"
    "database.Flow" ||--o{ "database.Msgchain" : "tracks_conversations"
    "database.Flow" ||--o{ "database.Container" : "execution_environment"
    
    "database.Flow" {
        int64 ID PK
        string Status "created|running|waiting|finished|failed"
        string Title
        string Model
        string ModelProviderName
        string Language
        byte_slice Functions
        int64 UserID FK
        string TraceID
    }
    
    "database.Task" {
        int64 ID PK
        string Status
        string Title
        string Input "User original request"
        string Result "Final outcome"
        int64 FlowID FK
    }
    
    "database.Subtask" {
        int64 ID PK
        string Status
        string Title
        string Description
        string Result
        string Context
        int64 TaskID FK
    }
```

**Sources:** [backend/pkg/controller/flow.go:132-142](), [backend/pkg/controller/flow.go:207-216](), [backend/docs/flow_execution.md:7-11]()

### Worker Hierarchy

Execution is managed by a nested set of workers, each responsible for a specific level of the hierarchy:

| Worker Concept | Code Struct / Interface | Responsibility |
|----------------|-------------------------|----------------|
| Flow Worker | `controller.FlowWorker` (`controller.flowWorker`) | Manages the complete lifecycle of a Flow and coordinates Tasks. [backend/docs/flow_execution.md:14-14](), [backend/pkg/controller/flow.go:36-56]() |
| Task Worker | `controller.TaskController` | Executes individual Tasks, manages Subtask generation and refinement. [backend/docs/flow_execution.md:15-15](), [backend/pkg/controller/flow.go:59-59]() |
| Subtask Worker | `controller.SubtaskController` / Agent Loop | Handles execution of specific Subtasks via AI agents. [backend/docs/flow_execution.md:16-16]() |
| Assistant Worker | `controller.AssistantWorker` (`controller.assistantWorker`) | Manages interactive assistant mode; can control the Flow via injected `FlowWorker`. [backend/docs/flow_execution.md:17-17](), [backend/pkg/controller/assistant.go:29-39]() |

**Sources:** [backend/pkg/controller/flow.go:36-56](), [backend/pkg/controller/assistant.go:29-39](), [backend/docs/flow_execution.md:13-18]()

---

## Flow Provider Architecture

The `FlowProvider` interface defines the contract for orchestrating task workflows. It is initialized via the `ProviderController` and combines LLM provider capabilities with task management operations. 

For full technical details on the lifecycle, dependency injection, and service initialization, see [Flow Provider Architecture](#6.1).

### Flow Initialization & Worker Bridge

The following diagram illustrates how natural language flow requests bridge into the `controller.flowWorker` and `providers.FlowProvider` execution loop.

```mermaid
sequenceDiagram
    participant FC as controller.FlowController
    participant FW as controller.flowWorker
    participant DB as database.Querier
    participant FP as providers.FlowProvider
    participant EXEC as tools.FlowToolsExecutor

    FC->>FW: NewFlowWorker()
    FW->>DB: CreateFlow()
    FW->>EXEC: NewFlowToolsExecutor()
    FW->>FP: NewFlowProvider()
    FW->>DB: UpdateFlow() (with Title/Model/Language)
    FW->>FW: Start loop()
```

**Sources:** [backend/pkg/controller/flow.go:125-217](), [backend/pkg/controller/flow.go:35-54]()

---

## Task Generation & Subtask Refinement

Task generation is orchestrated by the **Generator Agent**, which decomposes a task into an ordered list of subtasks (max 15). The **Refiner Agent** later reviews and updates the planned subtask list after each subtask completion. 

For deep technical details on task decomposition, subtask generation, dynamic refinement rules, and patch operations, see [Task Generation & Subtask Refinement](#6.2).

### Refinement Operations
The system supports dynamic refinement through the `patch_flow_subtasks` tool (available to the Assistant) and internal Refiner logic. This allows for:
- **Adding** new subtasks based on discovered vulnerabilities.
- **Removing** redundant steps.
- **Modifying** or **Reordering** the remaining plan.

**Sources:** [backend/docs/flow_execution.md:27-27](), [backend/docs/flow_execution.md:79-79](), [backend/pkg/tools/tools.go:228-228]()

---

## Message Chains & Execution Context

**Message chains** store conversation history between the system and LLM providers. Each chain is associated with a specific agent interaction. The `FlowContext` aggregates components for execution, including the database querier, tool executor, and log providers. 

For information on conversation state management, tool call handling, logging (`msglog`/`aslog`), and context persistence, see [Message Chains & Execution Context](#6.3).

### Context Persistence
The `flowWorker` initializes several specialized log workers to track execution context:
- `FlowMsgLogWorker`: Persists LLM messages. [backend/pkg/controller/flow.go:115-115]()
- `FlowAgentLogWorker`: Tracks agent state changes. [backend/pkg/controller/flow.go:116-116]()
- `FlowTermLogWorker`: Captures terminal command outputs. [backend/pkg/controller/flow.go:118-118]()
- `FlowToolCallLogWorker`: Records tool invocation metadata. [backend/pkg/controller/flow.go:120-120]()

**Sources:** [backend/pkg/controller/flow.go:108-122](), [backend/pkg/controller/flow.go:211-217]()

---

## Template System & Prompts

All prompts are generated using a template system that renders agent-specific instructions with dynamic context. This includes system prompts for agents and user prompts containing task details. 

For details on variable substitution, prompt validation, system vs user prompts, and prompt customization, see [Template System & Prompts](#6.4).

### Prompt Management

The `newUserPrompter` function loads user-defined custom prompts from the database and overlays them onto compiled default templates. This ensures that even if a user hasn't customized a specific agent, the system falls back to a safe default.

```mermaid
graph LR
    subgraph "controller.newUserPrompter"
        DB_P["db.GetUserPrompts()"]
        DEF["templates.LoadDefaultPromptsMap()"]
        MERGE["buildUserPrompter()"]
        PROMPTER["templates.NewFlowPrompter()"]
    end

    DB_P --> MERGE
    DEF --> MERGE
    MERGE --> PROMPTER
```

**Sources:** [backend/pkg/controller/flow.go:203-206](), [backend/docs/flow_execution.md:86-86]()

---

## Execution Results & Reporting

When a subtask or task completes, results are delivered via specific tools:
- **Subtask Results**: Delivered by tools like `maintenance_result`, `code_result`, or `hack_result`. [backend/docs/flow_execution.md:67-69]()
- **Task Reports**: The **Reporter Agent** creates a comprehensive final report for completed tasks. [backend/docs/flow_execution.md:28-28]()
- **Evidence Verification**: A proposed **Cryptographic Evidence Chain** aims to make these reports verifiable against signed tool receipts. [examples/proposals/evidence_chain.md:21-25]()

**Sources:** [backend/docs/flow_execution.md:28-69](), [examples/proposals/evidence_chain.md:21-25]()

---

This document has covered the core orchestration mechanics of PentAGI's flow and task management system. For details on how individual agents execute their work, see [AI Agent System](#7). For information about the specific tools agents can invoke, see [Tools Framework](#8).

---

