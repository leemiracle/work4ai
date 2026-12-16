# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/documentation.yaml](.github/ISSUE_TEMPLATE/documentation.yaml)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/ISSUE_TEMPLATE/feature_request.yaml](.github/ISSUE_TEMPLATE/feature_request.yaml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [RELATED.md](RELATED.md)
- [SECURITY.md](SECURITY.md)
- [ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java](ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java)
- [annotations-processor/README.md](annotations-processor/README.md)
- [build.gradle](build.gradle)
- [common/build.gradle](common/build.gradle)
- [common/src/main/java/org/conductoross/conductor/common/JsonSchemaValidator.java](common/src/main/java/org/conductoross/conductor/common/JsonSchemaValidator.java)
- [common/src/test/java/com/netflix/conductor/common/config/TestObjectMapperConfiguration.java](common/src/test/java/com/netflix/conductor/common/config/TestObjectMapperConfiguration.java)
- [core/build.gradle](core/build.gradle)
- [dependencies.gradle](dependencies.gradle)
- [docker/README.md](docker/README.md)
- [docker/docker-compose.yaml](docker/docker-compose.yaml)
- [docker/server/Dockerfile](docker/server/Dockerfile)
- [docker/server/bin/startup.sh](docker/server/bin/startup.sh)
- [docker/server/config/config-mysql.properties](docker/server/config/config-mysql.properties)
- [docker/server/config/config-postgres.properties](docker/server/config/config-postgres.properties)
- [docker/server/config/config-redis.properties](docker/server/config/config-redis.properties)
- [docker/server/config/config.properties](docker/server/config/config.properties)
- [docker/ui/Dockerfile](docker/ui/Dockerfile)
- [docker/ui/README.md](docker/ui/README.md)
- [docs/quickstart/index.md](docs/quickstart/index.md)
- [grpc/build.gradle](grpc/build.gradle)
- [mkdocs.yml](mkdocs.yml)
- [redis-api/build.gradle](redis-api/build.gradle)
- [rest/build.gradle](rest/build.gradle)
- [rest/src/main/resources/static/index.html](rest/src/main/resources/static/index.html)
- [rest/src/main/resources/static/logo.png](rest/src/main/resources/static/logo.png)
- [server/build.gradle](server/build.gradle)
- [server/src/main/java/com/netflix/conductor/Conductor.java](server/src/main/java/com/netflix/conductor/Conductor.java)
- [server/src/main/resources/application.properties](server/src/main/resources/application.properties)
- [settings.gradle](settings.gradle)
- [test-harness/build.gradle](test-harness/build.gradle)

</details>



This document provides a high-level introduction to Conductor, explaining its purpose as a microservices orchestration engine, its architectural design, core components, and deployment options. For detailed information about specific subsystems, refer to the child pages: [Key Concepts](#1.1), [System Architecture](#2), and subsequent sections.

## What is Conductor?

Conductor is an open-source, durable workflow engine built at [Netflix](https://netflixtechblog.com/netflix-conductor-a-microservices-orchestrator-2e8d4771bf40) for orchestrating microservices, AI agents, and durable workflows at internet scale [README.md:23-23](). It enables developers to define, execute, and monitor complex workflows that coordinate interactions between distributed services, external APIs, and LLM providers [README.md:73-73]().

The platform treats workflows as first-class citizens defined in JSON format, decoupling orchestration logic from business logic [README.md:80-80](). This separation allows workflows to evolve independently of the underlying microservices, enabling flexibility and resilience in distributed architectures.

**Key capabilities:**
- **Durable Execution**: Every step is persisted, surviving crashes and network failures [README.md:79-79]().
- **AI Agent Orchestration**: Native support for 14+ LLM providers, MCP tool calling, and vector databases [README.md:81-81]().
- **Polyglot Workers**: SDKs in Java, Python, Go, JavaScript, C#, Ruby, or Rust [README.md:85-85]().
- **Full Replayability**: Restart from the beginning or retry failed steps at any time [README.md:83-83]().
- **Internet Scale**: Battle-tested at companies like Netflix, Tesla, and LinkedIn [README.md:84-84]().

**Sources**: [README.md:23-86]()

## Problem Domain

Conductor addresses the complexity of coordinating work across distributed systems where:

1. **Service orchestration** requires defining execution order, conditional logic, loops, and parallel execution.
2. **Failure handling** must be automated with retries, timeouts, and fallback strategies [README.md:21-21]().
3. **State management** needs to persist across long-running workflows (hours/days) [README.md:79-79]().
4. **Observability** requires tracking execution progress and debugging failed workflows visually via the UI [README.md:38-38]().
5. **Decoupling** is necessary to prevent tight coupling between services [README.md:80-80]().

The platform provides a declarative model for defining workflows while handling the operational complexity of distributed execution and state persistence.

**Sources**: [README.md:21-86]()

## High-Level Architecture

Conductor follows a layered architecture with clear separation of concerns. It is built as a Spring Boot application [server/build.gradle:15-15]().

### Code-to-System Mapping
The following diagram bridges the natural language components to the specific code entities that implement them.

```mermaid
graph TB
    subgraph "API & Entrypoints"
        RestAPI["conductor-rest<br/>(REST Controllers)"]
        GrpcAPI["conductor-grpc-server<br/>(gRPC Services)"]
        Main["com.netflix.conductor.Conductor<br/>(Main Entrypoint)"]
    end
    
    subgraph "Core Orchestration Engine"
        WE["WorkflowExecutor<br/>(core module)"]
        DS["DeciderService<br/>(Decision Logic)"]
        ES["ExecutionService<br/>(Task/Workflow Ops)"]
        MS["MetadataService<br/>(Def Management)"]
    end
    
    subgraph "Execution & Persistence"
        Facade["ExecutionDAOFacade<br/>(DAO Orchestrator)"]
        EDAO["ExecutionDAO<br/>(Persistence Interface)"]
        MDAO["MetadataDAO<br/>(Metadata Interface)"]
        IDAO["IndexDAO<br/>(Search Interface)"]
    end

    Main --> RestAPI
    Main --> GrpcAPI
    RestAPI --> WE
    RestAPI --> ES
    GrpcAPI --> WE
    WE --> DS
    WE --> Facade
    ES --> Facade
    MS --> MDAO
    Facade --> EDAO
    Facade --> IDAO
```

**Sources**: [server/build.gradle:19-21](), [server/build.gradle:121-121](), [settings.gradle:21-23]()

## Core Components

The orchestration engine centers around four primary services that work together to execute workflows:

### WorkflowExecutor
The `WorkflowExecutor` manages the complete workflow lifecycle including starting workflows, updating task states, and scheduling tasks. It acts as the main coordinator that invokes decision logic to evaluate workflow state after each update.

### DeciderService
The `DeciderService` is the "brain" of Conductor. It evaluates the current workflow state against the workflow definition to determine which tasks should be scheduled next. It handles conditional logic, loops (e.g., `DO_WHILE` [README.md:111-111]()), and parallel execution.

### ExecutionService
The `ExecutionService` provides the API for task polling, task updates, and search operations. Workers poll this service for tasks, execute business logic, and report results back.

### MetadataService
The `MetadataService` manages workflow definitions, task definitions, and event handler configurations. It provides validation and CRUD operations for all metadata objects.

For details, see [Key Concepts](#1.1).

**Sources**: [server/build.gradle:19-21](), [settings.gradle:22-23]()

## Module Structure

Conductor uses a modular Gradle-based build system. All projects use Java 21 [build.gradle:48-53]().

```mermaid
graph TD
    subgraph "Foundation"
        Common["conductor-common"]
        Core["conductor-core"]
        Annotations["conductor-annotations"]
    end

    subgraph "Persistence Implementations"
        Redis["conductor-redis-persistence"]
        Postgres["conductor-postgres-persistence"]
        MySQL["conductor-mysql-persistence"]
        Cassandra["conductor-cassandra-persistence"]
        SQLite["conductor-sqlite-persistence"]
    end

    subgraph "Indexing (Build-time Selection)"
        ES7["conductor-es7-persistence"]
        ES8["conductor-es8-persistence"]
        OS2["conductor-os-persistence-v2"]
        OS3["conductor-os-persistence-v3"]
    end

    subgraph "AI & Agents"
        AI["conductor-ai"]
        AgentSpan["conductor-agentspan"]
    end

    Core --> Common
    Common --> Annotations
    Redis --> Core
    Postgres --> Core
    AI --> Core
    AgentSpan --> AI
```

**Sources**: [server/build.gradle:19-61](), [build.gradle:40-53](), [settings.gradle:14-81]()

## Persistence and Indexing

Conductor employs a pluggable persistence strategy. Operators can choose backends at build or runtime.

### Primary Storage
The system supports multiple relational and NoSQL backends:
- **Redis**: High-performance in-memory storage [server/build.gradle:44-44]().
- **PostgreSQL / MySQL**: ACID-compliant relational storage [server/build.gradle:46-47]().
- **Cassandra**: Distributed NoSQL for horizontal scalability [server/build.gradle:45-45]().
- **SQLite**: Default lightweight storage for local development [server/build.gradle:48-48](), [application.properties:17-17]().

### Indexing Layer
Indexing backends for search and analytics are selected at build-time via the `indexingBackend` property to avoid classpath conflicts [server/build.gradle:51-64]().
- **Elasticsearch (v7, v8)** [server/build.gradle:58-61]().
- **OpenSearch (v2, v3)** [server/build.gradle:53-57]().

**Sources**: [server/build.gradle:42-64](), [application.properties:16-19]()

## Deployment Options

### Quick Start
The easiest way to run Conductor is via the CLI or Docker:
- **CLI**: `conductor server start` [README.md:35-35]().
- **Docker**: `docker run -p 5000:5000 -p 8080:8080 conductoross/conductor:next` [README.md:67-67]().

### Building from Source
Conductor is a Spring Boot application [server/build.gradle:15-15](). It can be built using Gradle:
```shell
./gradlew build -x test
```
The server entrypoint is `com.netflix.conductor.Conductor` [server/build.gradle:121-121]().

**Sources**: [README.md:29-70](), [server/build.gradle:116-127](), [docker/server/Dockerfile:27-31]()

## Technology Stack

| Component | Technology | Version / Reference |
|-----------|-----------|---------|
| **Language** | Java | 21 [build.gradle:48-53]() |
| **Framework** | Spring Boot | 3.3.5 [build.gradle:24-24]() |
| **Build System** | Gradle | [build.gradle:1-25]() |
| **UI** | React / Node.js | v16+ [README.md:31-31]() |
| **Persistence** | Redis, Postgres, MySQL, Cassandra, SQLite | [server/build.gradle:43-48]() |
| **Indexing** | Elasticsearch, OpenSearch | [server/build.gradle:51-64]() |
| **AI Integration** | Spring AI | 1.1.2 [dependencies.gradle:91-91]() |
| **Protocols** | REST (Jersey/Spring), gRPC | [dependencies.gradle:30-59](), [grpc/build.gradle:34-36]() |

**Sources**: [build.gradle:24-53](), [dependencies.gradle:17-100](), [server/build.gradle:18-114]()

---

# Page: Key Concepts

# Key Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai/src/main/java/org/conductoross/conductor/ai/tasks/worker/A2AWorkers.java](ai/src/main/java/org/conductoross/conductor/ai/tasks/worker/A2AWorkers.java)
- [ai/src/test/java/org/conductoross/conductor/ai/a2a/A2AAgentWorkerTest.java](ai/src/test/java/org/conductoross/conductor/ai/a2a/A2AAgentWorkerTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/a2a/A2AEndToEndTest.java](ai/src/test/java/org/conductoross/conductor/ai/a2a/A2AEndToEndTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/a2a/A2AWorkerTestSupport.java](ai/src/test/java/org/conductoross/conductor/ai/a2a/A2AWorkerTestSupport.java)
- [ai/src/test/java/org/conductoross/conductor/ai/tasks/worker/A2AWorkersTest.java](ai/src/test/java/org/conductoross/conductor/ai/tasks/worker/A2AWorkersTest.java)
- [common/src/main/java/com/netflix/conductor/common/constraints/TaskTimeoutConstraint.java](common/src/main/java/com/netflix/conductor/common/constraints/TaskTimeoutConstraint.java)
- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/ExecutionMetadata.java](common/src/main/java/com/netflix/conductor/common/metadata/tasks/ExecutionMetadata.java)
- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskDef.java](common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskDef.java)
- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskExecLog.java](common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskExecLog.java)
- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskResult.java](common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskResult.java)
- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskType.java](common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskType.java)
- [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java](common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java)
- [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java](common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java)
- [common/src/main/java/com/netflix/conductor/common/run/TaskSummary.java](common/src/main/java/com/netflix/conductor/common/run/TaskSummary.java)
- [common/src/main/java/com/netflix/conductor/common/run/Workflow.java](common/src/main/java/com/netflix/conductor/common/run/Workflow.java)
- [common/src/main/java/com/netflix/conductor/common/run/WorkflowSummary.java](common/src/main/java/com/netflix/conductor/common/run/WorkflowSummary.java)
- [common/src/main/java/org/conductoross/conductor/core/execution/tasks/TaskCancellationHandler.java](common/src/main/java/org/conductoross/conductor/core/execution/tasks/TaskCancellationHandler.java)
- [common/src/test/java/com/netflix/conductor/common/tasks/TaskDefTest.java](common/src/test/java/com/netflix/conductor/common/tasks/TaskDefTest.java)
- [common/src/test/java/com/netflix/conductor/common/tasks/TaskTest.java](common/src/test/java/com/netflix/conductor/common/tasks/TaskTest.java)
- [common/src/test/java/com/netflix/conductor/common/workflow/WorkflowDefValidatorTest.java](common/src/test/java/com/netflix/conductor/common/workflow/WorkflowDefValidatorTest.java)
- [core/src/main/java/org/conductoross/conductor/core/execution/tasks/annotated/AnnotatedWorkflowSystemTask.java](core/src/main/java/org/conductoross/conductor/core/execution/tasks/annotated/AnnotatedWorkflowSystemTask.java)
- [core/src/test/java/org/conductoross/conductor/core/execution/tasks/annotated/TestAnnotatedWorkflowSystemTask.java](core/src/test/java/org/conductoross/conductor/core/execution/tasks/annotated/TestAnnotatedWorkflowSystemTask.java)
- [docs/devguide/how-tos/Workflows/handling-errors.md](docs/devguide/how-tos/Workflows/handling-errors.md)
- [docs/documentation/configuration/workflowdef/index.md](docs/documentation/configuration/workflowdef/index.md)
- [es7-persistence/src/main/resources/mappings_docType_workflow.json](es7-persistence/src/main/resources/mappings_docType_workflow.json)
- [es8-persistence/src/main/resources/template_workflow.json](es8-persistence/src/main/resources/template_workflow.json)
- [grpc/src/main/java/com/netflix/conductor/grpc/AbstractProtoMapper.java](grpc/src/main/java/com/netflix/conductor/grpc/AbstractProtoMapper.java)
- [grpc/src/main/proto/model/executionmetadata.proto](grpc/src/main/proto/model/executionmetadata.proto)
- [grpc/src/main/proto/model/startworkflowrequest.proto](grpc/src/main/proto/model/startworkflowrequest.proto)
- [grpc/src/main/proto/model/task.proto](grpc/src/main/proto/model/task.proto)
- [grpc/src/main/proto/model/taskdef.proto](grpc/src/main/proto/model/taskdef.proto)
- [grpc/src/main/proto/model/taskresult.proto](grpc/src/main/proto/model/taskresult.proto)
- [grpc/src/main/proto/model/tasksummary.proto](grpc/src/main/proto/model/tasksummary.proto)
- [grpc/src/main/proto/model/workflow.proto](grpc/src/main/proto/model/workflow.proto)
- [grpc/src/main/proto/model/workflowdef.proto](grpc/src/main/proto/model/workflowdef.proto)
- [grpc/src/main/proto/model/workflowsummary.proto](grpc/src/main/proto/model/workflowsummary.proto)
- [grpc/src/main/proto/model/workflowtask.proto](grpc/src/main/proto/model/workflowtask.proto)
- [os-persistence-v3/src/main/resources/mappings_docType_workflow.json](os-persistence-v3/src/main/resources/mappings_docType_workflow.json)

</details>



## Purpose and Scope

This page defines the fundamental concepts and terminology used throughout Conductor: workflows, tasks, workers, definitions, and the execution lifecycle. These concepts form the foundation for understanding how Conductor orchestrates distributed work. For details on the internal execution architecture, see [System Architecture](#2). For information on data structures, see [Data Models](#3).

---

## Core Entities

Conductor's architecture distinguishes between **definitions** (blueprints) and **runtime instances** (executions). Understanding this separation is essential to working with the system.

### Definitions vs Runtime Instances

```mermaid
graph TD
    subgraph DefinitionLayer["Definition Layer (Metadata)"]
        WD["WorkflowDef<br/>common.metadata.workflow.WorkflowDef"]
        TD["TaskDef<br/>common.metadata.tasks.TaskDef"]
        WT["WorkflowTask<br/>common.metadata.workflow.WorkflowTask"]
    end
    
    subgraph RuntimeLayer["Runtime Layer (Execution)"]
        W["Workflow<br/>common.run.Workflow"]
        T["Task<br/>common.metadata.tasks.Task"]
        TR["TaskResult<br/>common.metadata.tasks.TaskResult"]
    end
    
    WD -->|"instantiates"| W
    TD -->|"configures"| T
    WT -->|"specifies"| T
    W -->|"contains"| T
    T -->|"receives"| TR
```

**Sources:** 
- [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java:36-56]()
- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskDef.java:37-69]()
- [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java:40-57]()
- [common/src/main/java/com/netflix/conductor/common/run/Workflow.java:31-76]()
- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskResult.java:34-66]()

---

## Workflow

A **workflow** is an orchestration of multiple tasks executed in a defined sequence or pattern (sequential, parallel, conditional, etc.). Workflows have two representations:

| Aspect | Class | Purpose |
|--------|-------|---------|
| **Definition** | `WorkflowDef` | Blueprint defining task graph, timeouts, and configuration |
| **Runtime** | `Workflow` | Active instance with current state, task list, and execution history |

### Workflow Definition (WorkflowDef)

The `WorkflowDef` class defines:
- **Name and version** - Unique identifier for the workflow type [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java:44-51]()
- **Tasks** - List of `WorkflowTask` objects defining the task graph [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java:54-55]()
- **Timeout policies** - `timeoutSeconds`, `timeoutPolicy` (ALERT_ONLY, TIME_OUT_WF) [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java:83-87]()
- **Input/output parameters** - Templates for workflow I/O [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java:58-61]()
- **Failure Workflow** - Workflow to trigger if this workflow fails [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java:64]()

### Workflow Runtime (Workflow)

The `Workflow` class tracks the execution state:
- **Status** - Current state via `WorkflowStatus` enum (RUNNING, COMPLETED, FAILED, TIMED_OUT, TERMINATED, PAUSED) [common/src/main/java/com/netflix/conductor/common/run/Workflow.java:34-41]()
- **Tasks** - List of `Task` instances created during execution [common/src/main/java/com/netflix/conductor/common/run/Workflow.java:76]()
- **Variables** - Dynamic variables used for state management within the execution [common/src/main/java/com/netflix/conductor/common/run/Workflow.java:121]()

**Sources:**
- [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java:36-114]()
- [common/src/main/java/com/netflix/conductor/common/run/Workflow.java:31-130]()

---

## Task

A **task** is a unit of work within a workflow. Tasks can be simple tasks (executed by workers) or system tasks (executed by the engine).

### Task Definition (TaskDef)

The `TaskDef` class configures the behavior of a task type:
- **Retry behavior** - `retryCount`, `retryLogic` (FIXED, EXPONENTIAL_BACKOFF, LINEAR_BACKOFF), `retryDelaySeconds` [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskDef.java:40-51,65,86-89]()
- **Timeouts** - `timeoutSeconds`, `responseTimeoutSeconds` (heartbeat timeout) [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskDef.java:69,96]()
- **Rate limits** - `rateLimitPerFrequency`, `rateLimitFrequencyInSeconds` [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskDef.java:109-112]()

### Workflow Task (WorkflowTask)

The `WorkflowTask` class defines a task's instance configuration within a `WorkflowDef`:
- **Task reference name** - Unique identifier within the workflow [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java:48]()
- **Type** - Task type (e.g., SIMPLE, SUB_WORKFLOW, DECISION, DO_WHILE) [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java:57]()
- **Input parameters** - Map of input templates [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java:54]()
- **Looping** - `loopCondition` and `loopOver` for `DO_WHILE` tasks [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java:136-139]()

### Task Runtime (Task)

The `Task` class tracks the execution:
- **Status** - State of execution (SCHEDULED, IN_PROGRESS, COMPLETED, etc.) [common/src/test/java/com/netflix/conductor/common/tasks/TaskTest.java:44-45]()
- **Timing** - `scheduledTime`, `startTime`, `endTime`, `updateTime` [common/src/test/java/com/netflix/conductor/common/tasks/TaskTest.java:87-93]()
- **I/O** - `inputData` and `outputData` [common/src/test/java/com/netflix/conductor/common/tasks/TaskTest.java:125-126]()

**Sources:**
- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskDef.java:37-140]()
- [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java:40-164]()
- [common/src/test/java/com/netflix/conductor/common/tasks/TaskTest.java:40-158]()

---

## Task States and Transitions

Tasks transition through states defined in the `Task.Status` enum.

### Task State Diagram

```mermaid
stateDiagram-v2
    [*] --> SCHEDULED: Engine schedules task
    SCHEDULED --> IN_PROGRESS: Worker polls task
    IN_PROGRESS --> COMPLETED: Success reported
    IN_PROGRESS --> FAILED: Failure reported
    IN_PROGRESS --> TIMED_OUT: Timeout exceeded
    FAILED --> SCHEDULED: Retry logic (if retries > 0)
    TIMED_OUT --> SCHEDULED: Retry logic (if retries > 0)
    IN_PROGRESS --> CANCELED: Workflow terminated
    FAILED --> FAILED_WITH_TERMINAL_ERROR: Terminal failure reported
```

**Sources:**
- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskResult.java:37-43]()
- [common/src/test/java/com/netflix/conductor/common/tasks/TaskTest.java:44-61]()

---

## Workers and Task Results

**Workers** are external clients that poll for tasks and return results via `TaskResult`.

### TaskResult Structure

The `TaskResult` class is used by workers to update task status:
- **Status** - `COMPLETED`, `FAILED`, `FAILED_WITH_TERMINAL_ERROR`, `IN_PROGRESS` [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskResult.java:37-43]()
- **Output Data** - Map containing result values [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskResult.java:66]()
- **Callback After** - Seconds to wait before the task is available for polling again (useful for long-running tasks in `IN_PROGRESS` state) [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskResult.java:166-168]()
- **Logs** - List of `TaskExecLog` for debugging [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskResult.java:76]()

**Sources:**
- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskResult.java:34-210]()
- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskExecLog.java:22-38]()

---

## Summaries and Indexing

Conductor generates summary objects optimized for indexing and search (e.g., in Elasticsearch).

| Summary Class | Purpose |
|---------------|---------|
| `WorkflowSummary` | High-level view of workflow execution, including execution time and status [common/src/main/java/com/netflix/conductor/common/run/WorkflowSummary.java:35-112]() |
| `TaskSummary` | Detailed view of task execution, including queue wait times [common/src/main/java/com/netflix/conductor/common/run/TaskSummary.java:29-93]() |

**Sources:**
- [common/src/main/java/com/netflix/conductor/common/run/WorkflowSummary.java:35-164]()
- [common/src/main/java/com/netflix/conductor/common/run/TaskSummary.java:29-134]()

---

## Decision-Making Process

The orchestration engine uses a "decider" logic to evaluate the current state of a workflow.

### Code Entity Bridge

```mermaid
classDiagram
    class WorkflowDef {
        +String name
        +List~WorkflowTask~ tasks
    }
    class WorkflowTask {
        +String taskReferenceName
        +String type
        +Map inputParameters
    }
    class Task {
        +String taskId
        +Status status
        +Map inputData
    }
    class TaskResult {
        +String taskId
        +Status status
        +Map outputData
    }
    
    WorkflowDef "1" *-- "many" WorkflowTask : defines graph
    WorkflowTask ..> Task : instantiated as
    Task <.. TaskResult : updates state
```

**Sources:**
- [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java:36-56]()
- [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java:40-57]()
- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskResult.java:34-66]()
- [grpc/src/main/java/com/netflix/conductor/grpc/AbstractProtoMapper.java:10-28]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java](ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java)
- [build.gradle](build.gradle)
- [cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/dao/CassandraBaseDAO.java](cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/dao/CassandraBaseDAO.java)
- [common/build.gradle](common/build.gradle)
- [common/src/main/java/org/conductoross/conductor/common/JsonSchemaValidator.java](common/src/main/java/org/conductoross/conductor/common/JsonSchemaValidator.java)
- [common/src/test/java/com/netflix/conductor/common/config/TestObjectMapperConfiguration.java](common/src/test/java/com/netflix/conductor/common/config/TestObjectMapperConfiguration.java)
- [core/build.gradle](core/build.gradle)
- [core/src/main/java/com/netflix/conductor/core/config/ConductorCoreConfiguration.java](core/src/main/java/com/netflix/conductor/core/config/ConductorCoreConfiguration.java)
- [core/src/main/java/com/netflix/conductor/core/config/ConductorProperties.java](core/src/main/java/com/netflix/conductor/core/config/ConductorProperties.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/ExecutionConfig.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/ExecutionConfig.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/IsolatedTaskQueueProducer.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/IsolatedTaskQueueProducer.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskRegistry.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskRegistry.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorker.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorker.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorkerCoordinator.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorkerCoordinator.java)
- [core/src/main/java/com/netflix/conductor/core/utils/QueueUtils.java](core/src/main/java/com/netflix/conductor/core/utils/QueueUtils.java)
- [core/src/main/java/com/netflix/conductor/core/utils/SemaphoreUtil.java](core/src/main/java/com/netflix/conductor/core/utils/SemaphoreUtil.java)
- [core/src/main/java/com/netflix/conductor/core/utils/Utils.java](core/src/main/java/com/netflix/conductor/core/utils/Utils.java)
- [core/src/main/java/com/netflix/conductor/metrics/WorkflowMonitor.java](core/src/main/java/com/netflix/conductor/metrics/WorkflowMonitor.java)
- [core/src/main/java/org/conductoross/conductor/core/execution/ExecutorUtils.java](core/src/main/java/org/conductoross/conductor/core/execution/ExecutorUtils.java)
- [core/src/main/java/org/conductoross/conductor/core/listener/MetadataChangeListener.java](core/src/main/java/org/conductoross/conductor/core/listener/MetadataChangeListener.java)
- [core/src/main/java/org/conductoross/conductor/core/listener/MetadataChangeListenerStub.java](core/src/main/java/org/conductoross/conductor/core/listener/MetadataChangeListenerStub.java)
- [core/src/test/groovy/com/netflix/conductor/core/execution/tasks/IsolatedTaskQueueProducerSpec.groovy](core/src/test/groovy/com/netflix/conductor/core/execution/tasks/IsolatedTaskQueueProducerSpec.groovy)
- [core/src/test/java/com/netflix/conductor/core/execution/tasks/TestSystemTaskWorker.java](core/src/test/java/com/netflix/conductor/core/execution/tasks/TestSystemTaskWorker.java)
- [core/src/test/java/com/netflix/conductor/core/execution/tasks/TestSystemTaskWorkerCoordinator.java](core/src/test/java/com/netflix/conductor/core/execution/tasks/TestSystemTaskWorkerCoordinator.java)
- [core/src/test/java/com/netflix/conductor/core/utils/SemaphoreUtilTest.java](core/src/test/java/com/netflix/conductor/core/utils/SemaphoreUtilTest.java)
- [core/src/test/java/com/netflix/conductor/metrics/WorkflowMonitorTest.java](core/src/test/java/com/netflix/conductor/metrics/WorkflowMonitorTest.java)
- [core/src/test/java/org/conductoross/conductor/core/execution/ExecutorUtilsTest.java](core/src/test/java/org/conductoross/conductor/core/execution/ExecutorUtilsTest.java)
- [dependencies.gradle](dependencies.gradle)
- [grpc/build.gradle](grpc/build.gradle)
- [mkdocs.yml](mkdocs.yml)
- [redis-api/build.gradle](redis-api/build.gradle)
- [rest/build.gradle](rest/build.gradle)
- [scheduler/core/src/main/java/io/orkes/conductor/scheduler/config/SchedulerOssConfiguration.java](scheduler/core/src/main/java/io/orkes/conductor/scheduler/config/SchedulerOssConfiguration.java)
- [scheduler/core/src/main/java/io/orkes/conductor/scheduler/listener/ScheduleChangeListener.java](scheduler/core/src/main/java/io/orkes/conductor/scheduler/listener/ScheduleChangeListener.java)
- [scheduler/core/src/main/java/io/orkes/conductor/scheduler/listener/ScheduleChangeListenerStub.java](scheduler/core/src/main/java/io/orkes/conductor/scheduler/listener/ScheduleChangeListenerStub.java)
- [scheduler/core/src/main/java/io/orkes/conductor/scheduler/service/SchedulerService.java](scheduler/core/src/main/java/io/orkes/conductor/scheduler/service/SchedulerService.java)
- [scheduler/core/src/test/java/io/orkes/conductor/scheduler/service/SchedulerServiceTest.java](scheduler/core/src/test/java/io/orkes/conductor/scheduler/service/SchedulerServiceTest.java)
- [scheduler/core/src/testFixtures/java/io/orkes/conductor/scheduler/service/AbstractSchedulerServiceIntegrationTest.java](scheduler/core/src/testFixtures/java/io/orkes/conductor/scheduler/service/AbstractSchedulerServiceIntegrationTest.java)
- [server/build.gradle](server/build.gradle)
- [server/src/main/resources/application.properties](server/src/main/resources/application.properties)
- [settings.gradle](settings.gradle)
- [test-harness/build.gradle](test-harness/build.gradle)

</details>



## Purpose and Scope

This document describes the high-level architecture of Conductor, a microservices orchestration engine. It covers the layered structure of the system, core components responsible for workflow execution, data persistence strategies, and integration points. For detailed information about specific subsystems, see:
- Module organization and Gradle build structure: [Module Structure and Dependencies](#2.1)
- Workflow decision-making and task scheduling: [Workflow Execution Engine](#2.2)  
- Task polling and data access patterns: [Execution Service and Data Access](#2.3)
- Workflow and task definition management: [Metadata Management](#2.4)

---

## Layered Architecture

Conductor follows a layered architecture pattern with clear separation between the API surface, core orchestration logic, data access, and storage backends. The system is designed for pluggability, allowing operators to choose different persistence and indexing implementations without changing application code.

### System Layers

```mermaid
graph TB
    subgraph "API Layer - Port 8080"
        RestAPI["conductor-rest<br/>MetadataResource<br/>WorkflowResource<br/>TaskResource"]
        GrpcAPI["conductor-grpc-server<br/>WorkflowServiceImpl<br/>TaskServiceImpl"]
    end
    
    subgraph "Service Layer"
        ExecService["ExecutionService<br/>core/service/ExecutionService.java<br/>poll(), updateTask()"]
        MetaService["MetadataService<br/>core/service/MetadataService.java<br/>registerWorkflowDef()"]
    end
    
    subgraph "Core Orchestration Engine - conductor-core"
        WorkflowExec["WorkflowExecutor<br/>core/execution/WorkflowExecutorOps.java<br/>decide(), scheduleTask()"]
        DeciderSvc["DeciderService<br/>core/execution/DeciderService.java<br/>decide(), getNextTask()"]
        SystemTaskReg["SystemTaskRegistry<br/>HTTP, SubWorkflow, DoWhile"]
        Sweeper["WorkflowSweeper<br/>core/reconciliation/WorkflowSweeper.java"]
        SystemTaskWorkerCoord["SystemTaskWorkerCoordinator<br/>core/execution/tasks/SystemTaskWorkerCoordinator.java"]
    end
    
    subgraph "Data Access Facade"
        DAOFacade["ExecutionDAOFacade<br/>core/dal/ExecutionDAOFacade.java<br/>Dual-write coordinator"]
    end
    
    subgraph "DAO Interfaces - conductor-core"
        ExecDAO["ExecutionDAO<br/>dao/ExecutionDAO.java"]
        MetaDAO["MetadataDAO<br/>dao/MetadataDAO.java"]
        QueueDAO["QueueDAO<br/>dao/QueueDAO.java"]
        IndexDAO["IndexDAO<br/>dao/IndexDAO.java"]
    end
    
    subgraph "Persistence Implementations"
        RedisImpl["conductor-redis-persistence<br/>RedisExecutionDAO"]
        PostgresImpl["conductor-postgres-persistence<br/>PostgresExecutionDAO"]
        MySQLImpl["conductor-mysql-persistence<br/>MySQLExecutionDAO"]
        SQLiteImpl["conductor-sqlite-persistence<br/>SQLiteExecutionDAO"]
    end
    
    subgraph "Indexing Implementations - Build-time Selection"
        ES7["conductor-es7-persistence<br/>ES7PersistenceModule"]
        ES8["conductor-es8-persistence<br/>ES8PersistenceModule"]
        OS["conductor-os-persistence<br/>OSPersistenceModule"]
    end
    
    RestAPI --> ExecService
    RestAPI --> MetaService
    GrpcAPI --> ExecService
    
    ExecService --> WorkflowExec
    ExecService --> DAOFacade
    MetaService --> MetaDAO
    
    WorkflowExec --> DeciderSvc
    WorkflowExec --> DAOFacade
    WorkflowExec --> SystemTaskReg
    Sweeper --> WorkflowExec
    SystemTaskWorkerCoord --> WorkflowExec
    
    DAOFacade --> ExecDAO
    DAOFacade --> IndexDAO
    
    ExecDAO --> RedisImpl
    ExecDAO --> PostgresImpl
    ExecDAO --> MySQLImpl
    ExecDAO --> SQLiteImpl
    
    IndexDAO --> ES7
    IndexDAO --> ES8
    IndexDAO --> OS
    
    style WorkflowExec fill:#e1e1e1
    style DeciderSvc fill:#e1e1e1
    style DAOFacade fill:#d1d1d1
```

**Sources:** [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorkerCoordinator.java:37-70](), [server/build.gradle:18-82](), [server/src/main/resources/application.properties:16-20]()

---

## Core Orchestration Components

The orchestration engine consists of components that work together to execute workflows and reconcile state:

| Component | Location | Primary Responsibilities |
|-----------|----------|-------------------------|
| `WorkflowExecutor` | [core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutorOps.java:66-125]() | Lifecycle management, task scheduling, state transitions. |
| `DeciderService` | `core/src/main/java/com/netflix/conductor/core/execution/DeciderService.java` | State evaluation, next task determination, completion detection. |
| `WorkflowSweeper` | `core/src/main/java/com/netflix/conductor/core/reconciliation/WorkflowSweeper.java` | Background reconciliation, handling unacks, and triggering `decide()`. |
| `SystemTaskWorkerCoordinator` | [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorkerCoordinator.java:37-70]() | Manages polling for async system tasks (HTTP, Kafka, etc.) based on execution namespace. |
| `ExecutionDAOFacade` | `core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java` | Coordinating dual-writes between operational DB and Indexing. |

### Workflow Execution Flow

```mermaid
sequenceDiagram
    participant API as REST/gRPC API
    participant WE as WorkflowExecutorOps
    participant DS as DeciderService
    participant DAO as ExecutionDAOFacade
    participant Queue as QueueDAO
    
    API->>WE: startWorkflow(input)
    WE->>DAO: createWorkflow(WorkflowModel)
    WE->>WE: decide(workflowId)
    WE->>DS: decide(workflowModel)
    
    DS-->>WE: DeciderOutcome (tasksToBeScheduled)
    
    WE->>DAO: createTasks(tasks)
    
    alt System Task
        WE->>WE: executeSystemTask()
    else User Task
        WE->>Queue: push(taskId, queueName)
    end
    
    Note over API,Queue: Task Execution Phase
    
    API->>WE: updateTask(taskResult)
    WE->>DAO: updateTask(TaskModel)
    WE->>WE: decide(workflowId)
    
    DS-->>WE: isComplete=true
    WE->>DAO: updateWorkflow(COMPLETED)
    WE->>Queue: remove(DECIDER_QUEUE, workflowId)
```

The `WorkflowExecutorOps` acts as the coordinator, invoking `DeciderService.decide()` after every state change. System tasks are managed by internal workers coordinated by `SystemTaskWorkerCoordinator` which initializes polling for async tasks upon `ApplicationReadyEvent` [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorkerCoordinator.java:54-63]().

**Sources:** [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorkerCoordinator.java:54-63](), [core/src/main/java/com/netflix/conductor/core/config/ConductorProperties.java:109-126]()

---

## Data Access Layer

Conductor uses a DAO (Data Access Object) pattern with a facade that coordinates writes to both operational storage and search indexes.

### DAO Interface Hierarchy

| DAO Interface | Location | Purpose |
|---------------|----------|---------|
| `ExecutionDAO` | [core/src/main/java/com/netflix/conductor/dao/ExecutionDAO.java:23-216]() | CRUD operations for workflows and tasks. |
| `QueueDAO` | [core/src/main/java/com/netflix/conductor/dao/QueueDAO.java:23-100]() | Internal queueing for the decider and workers. |
| `IndexDAO` | [core/src/main/java/com/netflix/conductor/dao/IndexDAO.java:26-250]() | Search indexing and query operations. |
| `MetadataDAO` | `core/src/main/java/com/netflix/conductor/dao/MetadataDAO.java` | Storage for workflow and task definitions. |

**Sources:** [core/src/main/java/com/netflix/conductor/dao/ExecutionDAO.java:23-216](), [core/src/main/java/com/netflix/conductor/dao/QueueDAO.java:23-100](), [core/src/main/java/com/netflix/conductor/dao/IndexDAO.java:26-250]()

---

## Pluggable Storage and Indexing

Conductor supports multiple backends through Gradle module composition and Spring properties.

### Indexing Backend Selection
At build time, the indexing backend is selected via the `indexingBackend` property [server/build.gradle:51-64](). This prevents Lucene version conflicts between Elasticsearch and OpenSearch.

```gradle
def indexingBackend = project.findProperty('indexingBackend') ?: 'elasticsearch'

if (indexingBackend == 'opensearch3' || indexingBackend == 'os3') {
    implementation project(':conductor-os-persistence-v3')
} else if (indexingBackend == 'elasticsearch8' || indexingBackend == 'es8') {
    implementation project(':conductor-es8-persistence')
}
```

### Persistence Backends
Available persistence modules include Redis, Cassandra, Postgres, MySQL, and SQLite [server/build.gradle:43-48](). Default configuration uses SQLite for rapid local development [server/src/main/resources/application.properties:16-19]().

**Sources:** [server/build.gradle:43-64](), [server/src/main/resources/application.properties:16-19](), [settings.gradle:52-60]()

---

## Module Organization

The codebase is organized into functional modules to separate the engine from persistence, transport, and AI capabilities.

```mermaid
graph TB
    subgraph "Foundation"
        Common["conductor-common<br/>Models & JSON"]
        Annotations["conductor-annotations"]
    end
    
    subgraph "Core Logic"
        Core["conductor-core<br/>Engine Logic"]
        AI["conductor-ai<br/>LLM Integration"]
        AgentSpan["conductor-agentspan<br/>Embedded Agent Runtime"]
    end
    
    subgraph "Transport"
        Rest["conductor-rest"]
        Grpc["conductor-grpc-server"]
    end
    
    subgraph "Persistence"
        Relational["conductor-postgres-persistence<br/>conductor-mysql-persistence<br/>conductor-sqlite-persistence"]
        NoSQL["conductor-redis-persistence<br/>conductor-cassandra-persistence"]
    end
    
    Common --> Annotations
    Core --> Common
    AI --> Core
    AgentSpan --> AI
    Rest --> Core
    Grpc --> Core
    Relational --> Core
    NoSQL --> Core
    
    Server["conductor-server"] --> Rest
    Server --> Grpc
    Server --> Relational
    Server --> NoSQL
    Server --> AI
    Server --> AgentSpan
```

**Sources:** [settings.gradle:14-80](), [server/build.gradle:19-25](), [build.gradle:172-178]()

---

## Communication Protocols

Conductor supports multi-protocol interaction for both administration and worker execution:

1.  **REST API**: The primary interface for UI and management, using JSON serialization [server/build.gradle:92]().
2.  **gRPC**: Optimized for high-throughput worker communication using Protocol Buffers [grpc/build.gradle:33-36]().
3.  **Events**: Integration with external message brokers like AMQP, Kafka, and NATS for event-driven triggers [server/build.gradle:28-32]().

**Sources:** [grpc/build.gradle:48-76](), [server/build.gradle:28-32](), [server/build.gradle:92]()

---

# Page: Module Structure and Dependencies

# Module Structure and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java](ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java)
- [annotations-processor/build.gradle](annotations-processor/build.gradle)
- [build.gradle](build.gradle)
- [common/build.gradle](common/build.gradle)
- [common/src/main/java/org/conductoross/conductor/common/JsonSchemaValidator.java](common/src/main/java/org/conductoross/conductor/common/JsonSchemaValidator.java)
- [common/src/test/java/com/netflix/conductor/common/config/TestObjectMapperConfiguration.java](common/src/test/java/com/netflix/conductor/common/config/TestObjectMapperConfiguration.java)
- [core/build.gradle](core/build.gradle)
- [dependencies.gradle](dependencies.gradle)
- [es7-persistence/build.gradle](es7-persistence/build.gradle)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [grpc/build.gradle](grpc/build.gradle)
- [mkdocs.yml](mkdocs.yml)
- [os-persistence-v2/build.gradle](os-persistence-v2/build.gradle)
- [os-persistence-v3/build.gradle](os-persistence-v3/build.gradle)
- [redis-api/build.gradle](redis-api/build.gradle)
- [redis-persistence/build.gradle](redis-persistence/build.gradle)
- [rest/build.gradle](rest/build.gradle)
- [server/build.gradle](server/build.gradle)
- [server/src/main/resources/application.properties](server/src/main/resources/application.properties)
- [settings.gradle](settings.gradle)
- [springboot-bom-overrides.gradle](springboot-bom-overrides.gradle)
- [test-harness/build.gradle](test-harness/build.gradle)

</details>



## Purpose and Scope

This document describes Conductor's Gradle-based modular architecture, including the organization of modules, dependency relationships, build-time configuration, and version management. It explains how the codebase is partitioned into discrete modules that can be independently compiled and composed into different deployment configurations.

For information about the runtime orchestration engine components, see [Workflow Execution Engine](2.2). For persistence implementation details, see [Backend Implementations](4.2). For deployment and containerization, see [Docker Deployment](11.2).

---

## Module Organization

Conductor is structured as a multi-module Gradle project with clear separation of concerns. Modules are organized into functional categories: core engine, APIs, persistence implementations, indexing backends, AI capabilities, and server assemblies.

### High-Level Module Composition
The following diagram bridges the logical system names with the actual Gradle module names used in the codebase.

```mermaid
graph TB
    subgraph "Foundation & Core"
        Annotations["conductor-annotations"]
        Common["conductor-common"]
        Core["conductor-core"]
    end
    
    subgraph "Persistence (DAOs)"
        RedisPersist["conductor-redis-persistence"]
        PostgresPersist["conductor-postgres-persistence"]
        MySQLPersist["conductor-mysql-persistence"]
        CassandraPersist["conductor-cassandra-persistence"]
        SqlitePersist["conductor-sqlite-persistence"]
    end
    
    subgraph "Indexing & Search"
        ES7["conductor-es7-persistence"]
        ES8["conductor-es8-persistence"]
        OS2["conductor-os-persistence-v2"]
        OS3["conductor-os-persistence-v3"]
    end
    
    subgraph "Advanced Features"
        AI["conductor-ai"]
        AgentSpan["conductor-agentspan"]
        Scheduler["conductor-scheduler-core"]
        HTTPTask["conductor-http-task"]
        JQTask["conductor-json-jq-task"]
    end
    
    subgraph "Server Assembly"
        Server["conductor-server"]
    end

    Common --> Annotations
    Core --> Common
    
    RedisPersist --> Core
    PostgresPersist --> Core
    
    ES7 --> Core
    ES8 --> Core
    OS2 --> Core
    
    AI --> Core
    AgentSpan --> AI
    Scheduler --> Core
    
    Server --> Core
    Server --> AI
    Server --> AgentSpan
    Server --> Scheduler
    Server --> RedisPersist
    Server --> PostgresPersist
    Server --> ES7
```

**Sources**: [settings.gradle:14-90](), [server/build.gradle:18-84]()

---

## Core Modules

### conductor-annotations
Contains Java annotations used for Protocol Buffer generation and metadata processing.
**Sources**: [annotations-processor/build.gradle:7](), [settings.gradle:18]()

### conductor-common
The foundation module containing shared data models (e.g., `WorkflowDef`, `TaskDef`) and Jackson serialization configuration. It is published with **Java 21 compatibility** for client consumption [build.gradle:172-179]().

**Dependencies**:
| Dependency | Purpose |
|------------|---------|
| `conductor-annotations` | Protobuf code generation annotations [common/build.gradle:6]() |
| `jackson-databind` | JSON serialization [common/build.gradle:20]() |
| `json-path` | JSONPath query evaluation [common/build.gradle:26]() |
| `protobuf-java` | Protocol Buffer support [common/build.gradle:18]() |

**Sources**: [common/build.gradle:1-30]()

### conductor-core
The orchestration engine containing workflow execution logic.
**Key Components**:
- `WorkflowExecutor`: Manages workflow lifecycle.
- `DeciderService`: Evaluates workflow state.
- `SystemTaskRegistry`: Registry for system task implementations.

**Dependencies**:
| Dependency | Purpose |
|------------|---------|
| `conductor-common` | Data models [core/build.gradle:16]() |
| `graalvm-polyglot` | JavaScript and Python execution [core/build.gradle:51-55]() |
| `caffeine` | In-memory caching [core/build.gradle:41]() |
| `rxjava` | Reactive stream processing [core/build.gradle:37]() |

**Sources**: [core/build.gradle:1-84]()

---

## Indexing Modules: Build-Time Selection

Conductor supports multiple search indexing backends. To avoid Lucene version conflicts (e.g., between Elasticsearch and OpenSearch), only one indexing backend is typically active in a single build.

### Build-Time Selection Mechanism
The `indexingBackend` Gradle property in `server/build.gradle` controls which module is included:

```groovy
// server/build.gradle:51-64
def indexingBackend = project.findProperty('indexingBackend') ?: 'elasticsearch'

if (indexingBackend == 'opensearch3' || indexingBackend == 'os3') {
    implementation project(':conductor-os-persistence-v3')
} else if (indexingBackend == 'opensearch' || indexingBackend == 'os') {
    implementation project(':conductor-os-persistence')
    implementation project(':conductor-os-persistence-v2')
} else if (indexingBackend == 'elasticsearch8' || indexingBackend == 'es8') {
    implementation project(':conductor-es8-persistence')
} else if (indexingBackend == 'elasticsearch7' || indexingBackend == 'es7' || indexingBackend == 'elasticsearch') {
    implementation project(':conductor-es7-persistence')
} else {
    implementation project(':conductor-es7-persistence')
}
```

**Sources**: [server/build.gradle:51-64]()

---

## AI and Advanced Modules

### conductor-ai
A module providing LLM provider integrations (OpenAI, Anthropic, etc.) and AI-specific task types like `LLM_CHAT_COMPLETE`.
**Sources**: [server/build.gradle:22](), [settings.gradle:16]()

### conductor-agentspan
Embedded AgentSpan runtime providing REST controllers and agent services. It is activated when `conductor.integrations.ai.enabled=true`.
**Sources**: [server/build.gradle:23-25](), [settings.gradle:17]()

### conductor-scheduler-core
Provides time-based workflow scheduling. It has its own set of persistence modules (Redis, Postgres, MySQL, Cassandra, SQLite) located in the `scheduler/` directory.
**Sources**: [server/build.gradle:74-79](), [settings.gradle:84-89]()

---

## Server Assembly: conductor-server

The `conductor-server` module is the primary Spring Boot application that aggregates all modules into a deployable JAR. Its main class is `com.netflix.conductor.Conductor` [server/build.gradle:121]().

```mermaid
graph LR
    subgraph "Server Application [com.netflix.conductor.Conductor]"
        ServerMod["conductor-server"]
    end
    
    subgraph "Aggregated Dependencies"
        Core["conductor-core"]
        Rest["conductor-rest"]
        GRPC["conductor-grpc-server"]
        AI["conductor-ai"]
        AgentSpan["conductor-agentspan"]
        Sch["conductor-scheduler-core"]
    end
    
    subgraph "Event Systems"
        AMQP["conductor-amqp"]
        NATS["conductor-nats"]
        SQS["conductor-awssqs-event-queue"]
    end

    ServerMod --> Core
    ServerMod --> Rest
    ServerMod --> GRPC
    ServerMod --> AI
    ServerMod --> AgentSpan
    ServerMod --> Sch
    ServerMod --> AMQP
    ServerMod --> NATS
    ServerMod --> SQS
```

**Sources**: [server/build.gradle:18-84](), [server/build.gradle:120-127]()

---

## Build Configuration and Dependencies

### Dependency Management
External versions are centralized in `dependencies.gradle` [dependencies.gradle:17-100]() and managed via the Spring Boot BOM [build.gradle:96-101]().

| Key Dependency | Version | Source |
|------------|---------|---------|
| Java Toolchain | 21 | [build.gradle:48]() |
| Spring Boot | 3.3.5 | [build.gradle:24]() |
| GraalVM | 25.0.2 | [dependencies.gradle:54]() |
| Protobuf | 3.25.5 | [dependencies.gradle:47]() |
| gRPC | 1.73.0 | [dependencies.gradle:30]() |
| PostgreSQL | 42.7.2 | [dependencies.gradle:34]() |

### Pinned Dependencies
Certain dependencies are "pinned" to specific versions to avoid runtime conflicts or GraalVM capability-resolution issues.
- **Protobuf-java**: Pinned at 3.25.5 because 4.x conflicts with GraalVM polyglot 25.x [dependencies.gradle:42-47]().
- **GraalVM**: All artifacts must use the same version (`revGraalVM`) to prevent "polyglot version X is not compatible with Truffle Y" errors [dependencies.gradle:49-54]().
- **Jettison**: Strictly pinned at 1.5.4 [build.gradle:124-128]().

### Security Constraints
The build enforces minimum version floors for CVE-patched transitive dependencies:
- `tika-core`: 3.2.2 [build.gradle:133-135]()
- `mssql-jdbc`: 12.8.2.jre11 [build.gradle:139-141]()
- `commons-beanutils`: 1.11.0 [build.gradle:136-138]()

**Sources**: [build.gradle:40-143](), [dependencies.gradle:1-100]()

---

## Testing Infrastructure: conductor-test-harness

The `conductor-test-harness` uses Spock and Testcontainers to run integration tests against an embedded Conductor server.

**Key Features**:
- **Multi-Backend Testing**: Includes dependencies for Redis, Cassandra, ES7, and SQL backends [test-harness/build.gradle:4-15]().
- **Cloud Simulation**: Uses `LocalStack` for S3 and SQS testing [test-harness/build.gradle:43, 66-70]().
- **AgentSpan Testing**: Includes dedicated tasks for deterministic and real-engine E2E tests for AI agents [test-harness/build.gradle:87-107]().

**Sources**: [test-harness/build.gradle:1-126]()

---

# Page: Workflow Execution Engine

# Workflow Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/Task.java](common/src/main/java/com/netflix/conductor/common/metadata/tasks/Task.java)
- [core/src/main/java/com/netflix/conductor/core/execution/AsyncSystemTaskExecutor.java](core/src/main/java/com/netflix/conductor/core/execution/AsyncSystemTaskExecutor.java)
- [core/src/main/java/com/netflix/conductor/core/execution/DeciderService.java](core/src/main/java/com/netflix/conductor/core/execution/DeciderService.java)
- [core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutor.java](core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutor.java)
- [core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutorOps.java](core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutorOps.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/WorkflowSystemTask.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/WorkflowSystemTask.java)
- [core/src/main/java/com/netflix/conductor/core/reconciliation/WorkflowReconciler.java](core/src/main/java/com/netflix/conductor/core/reconciliation/WorkflowReconciler.java)
- [core/src/main/java/com/netflix/conductor/core/reconciliation/WorkflowSweeper.java](core/src/main/java/com/netflix/conductor/core/reconciliation/WorkflowSweeper.java)
- [core/src/main/java/com/netflix/conductor/dao/ExecutionDAO.java](core/src/main/java/com/netflix/conductor/dao/ExecutionDAO.java)
- [core/src/main/java/com/netflix/conductor/dao/IndexDAO.java](core/src/main/java/com/netflix/conductor/dao/IndexDAO.java)
- [core/src/main/java/com/netflix/conductor/service/ExecutionLockService.java](core/src/main/java/com/netflix/conductor/service/ExecutionLockService.java)
- [core/src/main/java/com/netflix/conductor/service/ExecutionService.java](core/src/main/java/com/netflix/conductor/service/ExecutionService.java)
- [core/src/main/java/org/conductoross/conductor/core/execution/SweeperProperties.java](core/src/main/java/org/conductoross/conductor/core/execution/SweeperProperties.java)
- [core/src/main/java/org/conductoross/conductor/core/execution/WorkflowSweeper.java](core/src/main/java/org/conductoross/conductor/core/execution/WorkflowSweeper.java)
- [core/src/test/groovy/com/netflix/conductor/core/execution/AsyncSystemTaskExecutorTest.groovy](core/src/test/groovy/com/netflix/conductor/core/execution/AsyncSystemTaskExecutorTest.groovy)
- [core/src/test/java/com/netflix/conductor/core/execution/TestDeciderOutcomes.java](core/src/test/java/com/netflix/conductor/core/execution/TestDeciderOutcomes.java)
- [core/src/test/java/com/netflix/conductor/core/execution/TestDeciderService.java](core/src/test/java/com/netflix/conductor/core/execution/TestDeciderService.java)
- [core/src/test/java/com/netflix/conductor/core/execution/TestWorkflowExecutor.java](core/src/test/java/com/netflix/conductor/core/execution/TestWorkflowExecutor.java)
- [core/src/test/java/com/netflix/conductor/core/reconciliation/TestWorkflowSweeper.java](core/src/test/java/com/netflix/conductor/core/reconciliation/TestWorkflowSweeper.java)
- [core/src/test/java/com/netflix/conductor/dao/ExecutionDAOTest.java](core/src/test/java/com/netflix/conductor/dao/ExecutionDAOTest.java)
- [core/src/test/java/com/netflix/conductor/service/ExecutionServiceTest.java](core/src/test/java/com/netflix/conductor/service/ExecutionServiceTest.java)
- [core/src/test/java/org/conductoross/conductor/core/execution/WorkflowSweeperTest.java](core/src/test/java/org/conductoross/conductor/core/execution/WorkflowSweeperTest.java)
- [docs/design/2026-07-09-lock-contention-decider-requeue.md](docs/design/2026-07-09-lock-contention-decider-requeue.md)
- [e2e/src/test/java/io/conductor/e2e/control/DynamicForkTests.java](e2e/src/test/java/io/conductor/e2e/control/DynamicForkTests.java)
- [e2e/src/test/java/io/conductor/e2e/control/SubWorkflowInlineTests.java](e2e/src/test/java/io/conductor/e2e/control/SubWorkflowInlineTests.java)
- [e2e/src/test/java/io/conductor/e2e/workflow/WorkflowRerunTests.java](e2e/src/test/java/io/conductor/e2e/workflow/WorkflowRerunTests.java)
- [e2e/src/test/java/io/conductor/e2e/workflow/WorkflowRetryTests.java](e2e/src/test/java/io/conductor/e2e/workflow/WorkflowRetryTests.java)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/DynamicForkJoinLockContentionSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/DynamicForkJoinLockContentionSpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/InlineSubWorkflowFromExpressionSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/InlineSubWorkflowFromExpressionSpec.groovy)

</details>



## Purpose and Scope

The Workflow Execution Engine is the core orchestration component of Conductor that manages workflow lifecycle, task scheduling, and execution decisions. This document covers the primary execution engine components including `WorkflowExecutor`, `DeciderService`, and `WorkflowSweeper`. 

The engine is responsible for evaluating the state of a workflow, determining which tasks to schedule next, handling task completions, and managing background maintenance to ensure no workflow remains stuck.

## Core Components

The workflow execution engine consists of several primary components that work together to orchestrate workflow execution:

### WorkflowExecutor Interface and Implementation

The `WorkflowExecutor` interface defines the contract for all workflow operations, while `WorkflowExecutorOps` provides the concrete implementation. The executor handles workflow lifecycle operations including starting, restarting, retrying, pausing, resuming, and terminating workflows.

**Key Operations:**
- `startWorkflow` - Initiates new workflow execution [core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutorOps.java:231-231]()
- `decide(String workflowId)` - Triggers workflow evaluation and task scheduling [core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutor.java:109-112]()
- `updateTask(TaskResult)` - Processes task completion results [core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutor.java:73-77]()
- `restart(String, boolean)` - Restarts terminated workflows [core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutor.java:59-60]()
- `retry(String, boolean)` - Retries failed workflows [core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutor.java:70-70]()
- `terminateWorkflow(String, String)` - Stops workflow execution [core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutor.java:124-124]()

**Core Execution Flow Diagram**

```mermaid
graph TB
    Client["Client Request"] --> WE["WorkflowExecutorOps"]
    WE --> DS["DeciderService.decide()"]
    DS --> DO["DeciderOutcome"]
    DO --> Schedule["Schedule Tasks"]
    DO --> Complete["Complete Workflow"]
    Schedule --> QueueDAO["QueueDAO.push()"]
    Schedule --> ExecutionDAOFacade["ExecutionDAOFacade.createTasks()"]
    Complete --> UpdateWorkflow["Update Workflow Status"]
    
    Background["WorkflowSweeper"] --> WE
    Background --> Maintenance["Background Maintenance"]
```
Sources: [core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutor.java:32-198](), [core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutorOps.java:74-134]()

### DeciderService

The `DeciderService` is responsible for workflow state evaluation and determining the next actions to take. It analyzes the current workflow state, evaluates task completion, handles retries, and decides which tasks to schedule next.

**Key Responsibilities:**
- Workflow state evaluation via `decide(WorkflowModel)` [core/src/main/java/com/netflix/conductor/core/execution/DeciderService.java:104-125]()
- Task retry logic and failure handling [core/src/main/java/com/netflix/conductor/core/execution/DeciderService.java:151-160]()
- Next task determination based on workflow definition
- Workflow completion detection [core/src/main/java/com/netflix/conductor/core/execution/DeciderService.java:53-56]()
- Timeout handling for workflows and tasks [core/src/main/java/com/netflix/conductor/core/execution/DeciderService.java:141-141]()

**Decision Process:**
The `DeciderService.decide()` method returns a `DeciderOutcome` that contains:
- `tasksToBeScheduled` - New tasks to be queued for execution
- `tasksToBeUpdated` - Existing tasks requiring status updates
- `isComplete` - Boolean indicating workflow completion

```mermaid
graph TB
    Input["WorkflowModel"] --> Decide["DeciderService.decide()"]
    Decide --> CheckTerminal{"Workflow Terminal?"}
    CheckTerminal -->|Yes| ReturnEmpty["Return Empty Outcome"]
    CheckTerminal -->|No| CheckTimeout["checkWorkflowTimeout()"]
    CheckTimeout --> CheckPaused{"Workflow Paused?"}
    CheckPaused -->|Yes| ReturnEmpty
    CheckPaused -->|No| ProcessTasks["Process Pending Tasks"]
    
    ProcessTasks --> CheckRetry["Check Task Retry"]
    CheckRetry --> FilterTasks["Filter Tasks to Schedule"]
    FilterTasks --> BuildOutcome["Build DeciderOutcome"]
    BuildOutcome --> Return["Return Outcome"]
```
Sources: [core/src/main/java/com/netflix/conductor/core/execution/DeciderService.java:104-160](), [core/src/main/java/com/netflix/conductor/core/execution/DeciderService.java:127-160]()

### WorkflowSweeper

The `WorkflowSweeper` provides background maintenance for workflow execution. It periodically processes workflows in the `DECIDER_QUEUE` to ensure they remain healthy and handles stale workflow detection.

**Key Responsibilities:**
- Periodic workflow evaluation via `WorkflowExecutor.decide()` [core/src/main/java/com/netflix/conductor/core/reconciliation/WorkflowSweeper.java:101-101]()
- Workflow repair and verification through `WorkflowRepairService` [core/src/main/java/com/netflix/conductor/core/reconciliation/WorkflowSweeper.java:96-99]()
- Queue management for completed workflows [core/src/main/java/com/netflix/conductor/core/reconciliation/WorkflowSweeper.java:104-104]()
- Lock acquisition via `ExecutionLockService` for safe concurrent processing [core/src/main/java/com/netflix/conductor/core/reconciliation/WorkflowSweeper.java:91-93]()

**Sweeper Process:**
```mermaid
graph TB
    Trigger["Sweeper Triggered"] --> Lock["ExecutionLockService.acquireLock()"]
    Lock --> Load["ExecutionDAOFacade.getWorkflowModel()"]
    Load --> Repair["WorkflowRepairService.verifyAndRepairWorkflowTasks()"]
    Repair --> Decide["WorkflowExecutorOps.decide()"]
    Decide --> CheckTerminal{"Workflow Terminal?"}
    CheckTerminal -->|Yes| RemoveQueue["QueueDAO.remove(DECIDER_QUEUE)"]
    CheckTerminal -->|No| Unack["unack()"]
    Unack --> Offset["Calculate Offset with Jitter"]
    RemoveQueue --> Release["ExecutionLockService.releaseLock()"]
    Offset --> Release
```
Sources: [core/src/main/java/com/netflix/conductor/core/reconciliation/WorkflowSweeper.java:86-131](), [core/src/main/java/com/netflix/conductor/core/reconciliation/WorkflowSweeper.java:139-160]()

## Component Integration and Execution Flow

The workflow execution engine components work together in a coordinated fashion:

**Complete Execution Flow Sequence:**

```mermaid
sequenceDiagram
    participant Client
    participant WE as WorkflowExecutorOps
    participant DS as DeciderService
    participant DAO as ExecutionDAOFacade
    participant Queue as QueueDAO
    participant Sweeper as WorkflowSweeper
    
    Client->>WE: startWorkflow()
    WE->>DS: decide(workflowModel)
    DS->>DS: evaluate workflow state
    DS->>WE: DeciderOutcome{tasksToSchedule}
    WE->>DAO: createTasks()
    WE->>Queue: push(taskIds)
    
    Note over Sweeper: Background Maintenance
    Sweeper->>WE: decide(workflowId)
    Sweeper->>Queue: setUnackTimeout()
    
    Client->>WE: updateTask(taskResult)
    WE->>DS: decide(workflowModel)
    DS->>WE: DeciderOutcome{isComplete=true}
    WE->>DAO: updateWorkflow(COMPLETED)
```

**Key Integration Points:**

| Component | Triggers | Triggered By | Primary Data Flow |
|-----------|----------|--------------|-------------------|
| `WorkflowExecutorOps` | `DeciderService.decide()` | Client requests, `WorkflowSweeper`, `ExecutionService` | Orchestrates all execution operations [core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutorOps.java:74-134]() |
| `DeciderService` | Task scheduling decisions | `WorkflowExecutorOps.decide()` calls | Evaluates workflow state → returns `DeciderOutcome` [core/src/main/java/com/netflix/conductor/core/execution/DeciderService.java:104-125]() |
| `ExecutionService` | `WorkflowExecutorOps.updateTask()` | Worker completion updates | Polls for tasks and processes updates [core/src/main/java/com/netflix/conductor/service/ExecutionService.java:54-62]() |
| `WorkflowSweeper` | Background maintenance | Scheduled intervals | Maintains workflow health → calls `WorkflowExecutorOps.decide()` [core/src/main/java/com/netflix/conductor/core/reconciliation/WorkflowSweeper.java:86-117]() |

Sources: [core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutorOps.java:107-119](), [core/src/main/java/com/netflix/conductor/core/reconciliation/WorkflowSweeper.java:64-78]()

## Task Scheduling and State Management

The execution engine manages task lifecycle through state management:

**Task State Transitions:**
- `SCHEDULED` → `IN_PROGRESS` → `COMPLETED/FAILED/TIMED_OUT`
- Tasks are moved to `COMPLETED` when the worker returns a successful `TaskResult` [common/src/main/java/com/netflix/conductor/common/metadata/tasks/Task.java:37-48]().
- Failed tasks may be retried based on `TaskDef` configuration evaluated by `DeciderService`.

**Scheduling Logic:**
The `DeciderService` implements complex scheduling logic that considers:
- Task dependencies and workflow graph structure.
- Retry policies and failure handling.
- Loop and iteration handling (e.g., `DO_WHILE`).

**Queue Management:**
Tasks are managed through queue operations:
- Priority-based scheduling via `QueueDAO.push()`.
- Timeout and postpone operations via `QueueDAO.postpone()` [core/src/main/java/com/netflix/conductor/service/ExecutionService.java:147-152]().
- Message cleanup via `QueueDAO.remove()` [core/src/main/java/com/netflix/conductor/service/ExecutionService.java:140-140]().

Sources: [core/src/main/java/com/netflix/conductor/service/ExecutionService.java:135-158](), [core/src/main/java/com/netflix/conductor/core/execution/DeciderService.java:104-125]()

## Error Handling and Recovery

**Execution Lock Service:**
The `ExecutionLockService` ensures safe concurrent access to workflows by providing distributed locking capabilities. This prevents race conditions when multiple threads attempt to process the same workflow simultaneously [core/src/main/java/com/netflix/conductor/core/reconciliation/WorkflowSweeper.java:91-93]().

**Workflow Repair:**
The optional `WorkflowRepairService` provides automatic repair capabilities by:
- Verifying task queue consistency.
- Re-queueing missing tasks.
- Ensuring the decider queue contains active workflows [core/src/main/java/com/netflix/conductor/core/reconciliation/WorkflowSweeper.java:96-99]().

**Timeout and Failure Handling:**
- Workflow-level timeouts are enforced by `DeciderService.checkWorkflowTimeout()` [core/src/main/java/com/netflix/conductor/core/execution/DeciderService.java:141-141]().
- Retry logic with exponential backoff and linear strategies defined in `TaskDef`.
- `WorkflowSweeper` handles "unacking" workflows with jitter to prevent thundering herd problems [core/src/main/java/com/netflix/conductor/core/reconciliation/WorkflowSweeper.java:118-131]().

Sources: [core/src/main/java/com/netflix/conductor/core/reconciliation/WorkflowSweeper.java:86-131](), [core/src/main/java/com/netflix/conductor/core/execution/DeciderService.java:141-141]()

---

# Page: Execution Service and Data Access

# Execution Service and Data Access

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/Task.java](common/src/main/java/com/netflix/conductor/common/metadata/tasks/Task.java)
- [common/src/main/java/com/netflix/conductor/common/model/BulkResponse.java](common/src/main/java/com/netflix/conductor/common/model/BulkResponse.java)
- [common/src/main/java/com/netflix/conductor/common/run/ExternalStorageLocation.java](common/src/main/java/com/netflix/conductor/common/run/ExternalStorageLocation.java)
- [common/src/main/java/com/netflix/conductor/common/utils/ExternalPayloadStorage.java](common/src/main/java/com/netflix/conductor/common/utils/ExternalPayloadStorage.java)
- [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java](core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java)
- [core/src/main/java/com/netflix/conductor/core/events/queue/DefaultEventQueueProcessor.java](core/src/main/java/com/netflix/conductor/core/events/queue/DefaultEventQueueProcessor.java)
- [core/src/main/java/com/netflix/conductor/core/execution/DeciderService.java](core/src/main/java/com/netflix/conductor/core/execution/DeciderService.java)
- [core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutor.java](core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutor.java)
- [core/src/main/java/com/netflix/conductor/core/utils/ExternalPayloadStorageUtils.java](core/src/main/java/com/netflix/conductor/core/utils/ExternalPayloadStorageUtils.java)
- [core/src/main/java/com/netflix/conductor/dao/ExecutionDAO.java](core/src/main/java/com/netflix/conductor/dao/ExecutionDAO.java)
- [core/src/main/java/com/netflix/conductor/dao/IndexDAO.java](core/src/main/java/com/netflix/conductor/dao/IndexDAO.java)
- [core/src/main/java/com/netflix/conductor/model/TaskModel.java](core/src/main/java/com/netflix/conductor/model/TaskModel.java)
- [core/src/main/java/com/netflix/conductor/model/WorkflowModel.java](core/src/main/java/com/netflix/conductor/model/WorkflowModel.java)
- [core/src/main/java/com/netflix/conductor/service/AdminService.java](core/src/main/java/com/netflix/conductor/service/AdminService.java)
- [core/src/main/java/com/netflix/conductor/service/AdminServiceImpl.java](core/src/main/java/com/netflix/conductor/service/AdminServiceImpl.java)
- [core/src/main/java/com/netflix/conductor/service/EventService.java](core/src/main/java/com/netflix/conductor/service/EventService.java)
- [core/src/main/java/com/netflix/conductor/service/EventServiceImpl.java](core/src/main/java/com/netflix/conductor/service/EventServiceImpl.java)
- [core/src/main/java/com/netflix/conductor/service/ExecutionService.java](core/src/main/java/com/netflix/conductor/service/ExecutionService.java)
- [core/src/main/java/com/netflix/conductor/service/TaskService.java](core/src/main/java/com/netflix/conductor/service/TaskService.java)
- [core/src/main/java/com/netflix/conductor/service/WorkflowBulkService.java](core/src/main/java/com/netflix/conductor/service/WorkflowBulkService.java)
- [core/src/main/java/com/netflix/conductor/service/WorkflowBulkServiceImpl.java](core/src/main/java/com/netflix/conductor/service/WorkflowBulkServiceImpl.java)
- [core/src/main/java/com/netflix/conductor/service/WorkflowService.java](core/src/main/java/com/netflix/conductor/service/WorkflowService.java)
- [core/src/main/java/com/netflix/conductor/service/WorkflowServiceImpl.java](core/src/main/java/com/netflix/conductor/service/WorkflowServiceImpl.java)
- [core/src/test/groovy/com/netflix/conductor/model/TaskModelSpec.groovy](core/src/test/groovy/com/netflix/conductor/model/TaskModelSpec.groovy)
- [core/src/test/groovy/com/netflix/conductor/model/WorkflowModelSpec.groovy](core/src/test/groovy/com/netflix/conductor/model/WorkflowModelSpec.groovy)
- [core/src/test/java/com/netflix/conductor/core/dal/ExecutionDAOFacadeTest.java](core/src/test/java/com/netflix/conductor/core/dal/ExecutionDAOFacadeTest.java)
- [core/src/test/java/com/netflix/conductor/core/execution/TestDeciderOutcomes.java](core/src/test/java/com/netflix/conductor/core/execution/TestDeciderOutcomes.java)
- [core/src/test/java/com/netflix/conductor/core/execution/TestDeciderService.java](core/src/test/java/com/netflix/conductor/core/execution/TestDeciderService.java)
- [core/src/test/java/com/netflix/conductor/core/execution/TestWorkflowExecutor.java](core/src/test/java/com/netflix/conductor/core/execution/TestWorkflowExecutor.java)
- [core/src/test/java/com/netflix/conductor/core/utils/ExternalPayloadStorageUtilsTest.java](core/src/test/java/com/netflix/conductor/core/utils/ExternalPayloadStorageUtilsTest.java)
- [core/src/test/java/com/netflix/conductor/dao/ExecutionDAOTest.java](core/src/test/java/com/netflix/conductor/dao/ExecutionDAOTest.java)
- [core/src/test/java/com/netflix/conductor/service/EventServiceTest.java](core/src/test/java/com/netflix/conductor/service/EventServiceTest.java)
- [core/src/test/java/com/netflix/conductor/service/TaskServiceTest.java](core/src/test/java/com/netflix/conductor/service/TaskServiceTest.java)
- [core/src/test/java/com/netflix/conductor/service/WorkflowServiceTest.java](core/src/test/java/com/netflix/conductor/service/WorkflowServiceTest.java)
- [rest/src/main/java/com/netflix/conductor/rest/controllers/WorkflowBulkResource.java](rest/src/main/java/com/netflix/conductor/rest/controllers/WorkflowBulkResource.java)

</details>



## Purpose and Scope

This document describes the `ExecutionService` class and its role as the primary service layer for task polling, workflow queries, and search operations. It explains how `ExecutionService` coordinates with the data access layer through the `ExecutionDAOFacade` dual-write pattern to maintain consistency between operational data stores and search indices.

For information about workflow orchestration and the `WorkflowExecutor`, see [2.2](). For detailed information about DAO interfaces, see [4.1](). For search indexing specifics, see [4.3]().

---

## ExecutionService Overview

The `ExecutionService` class serves as the service layer facade for all workflow execution data operations. It sits between the REST/gRPC API layer and the core orchestration engine, providing a unified interface for task polling, lifecycle management, and search.

### Component Dependencies

```mermaid
graph TB
    API["API Layer<br/>(REST/gRPC)"]
    ES["ExecutionService<br/>com.netflix.conductor.service.ExecutionService"]
    WE["WorkflowExecutor<br/>com.netflix.conductor.core.execution.WorkflowExecutor"]
    EDF["ExecutionDAOFacade<br/>com.netflix.conductor.core.dal.ExecutionDAOFacade"]
    QueueDAO["QueueDAO<br/>com.netflix.conductor.dao.QueueDAO"]
    ExternalStorage["ExternalPayloadStorage<br/>com.netflix.conductor.common.utils.ExternalPayloadStorage"]
    SystemTaskReg["SystemTaskRegistry<br/>com.netflix.conductor.core.execution.tasks.SystemTaskRegistry"]
    TaskStatusListener["TaskStatusListener<br/>com.netflix.conductor.core.listener.TaskStatusListener"]
    
    API --> ES
    ES --> WE
    ES --> EDF
    ES --> QueueDAO
    ES --> ExternalStorage
    ES --> SystemTaskReg
    ES --> TaskStatusListener
    
    EDF --> ExecDAO["ExecutionDAO<br/>com.netflix.conductor.dao.ExecutionDAO"]
    EDF --> IndexDAO["IndexDAO<br/>com.netflix.conductor.dao.IndexDAO"]
```

**Diagram: ExecutionService Dependencies**

The `ExecutionService` is initialized with the following primary dependencies [core/src/main/java/com/netflix/conductor/service/ExecutionService.java:70-92]():

| Dependency | Purpose |
|------------|---------|
| `WorkflowExecutor` | Delegates task updates and workflow state changes [core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutor.java:32-200]() |
| `ExecutionDAOFacade` | Coordinates writes between primary storage and indices [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java:63-112]() |
| `QueueDAO` | Manages task queues for polling and acknowledgment [core/src/main/java/com/netflix/conductor/dao/QueueDAO.java:1-100]() |
| `ExternalPayloadStorage` | Handles large payload storage in external systems [common/src/main/java/com/netflix/conductor/common/utils/ExternalPayloadStorage.java:1-50]() |
| `SystemTaskRegistry` | Identifies system tasks vs. worker-polled tasks [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskRegistry.java:1-50]() |
| `TaskStatusListener` | Notifies listeners of task state changes [core/src/main/java/com/netflix/conductor/core/listener/TaskStatusListener.java:1-30]() |

**Sources:** [core/src/main/java/com/netflix/conductor/service/ExecutionService.java:70-92]()

---

## Task Polling Mechanism

Task polling is the primary mechanism by which workers retrieve tasks. `ExecutionService` implements a polling algorithm that enforces concurrency limits, rate limits, and handles queue management.

### Polling Flow

```mermaid
sequenceDiagram
    participant Worker
    participant ES as "ExecutionService.poll()"
    participant QueueDAO as "QueueDAO"
    participant EDF as "ExecutionDAOFacade"
    participant TSL as "TaskStatusListener"
    
    Worker->>ES: "poll(taskType, workerId, domain, count, timeout)"
    ES->>ES: "Validate timeout ≤ MAX_POLL_TIMEOUT_MS (5000ms)"
    ES->>QueueDAO: "pop(queueName, count, timeout)"
    QueueDAO-->>ES: "List<taskId>"
    
    loop For each taskId
        ES->>EDF: "getTaskModel(taskId)"
        EDF-->>ES: "TaskModel"
        
        alt "Task is null or terminal"
            ES->>QueueDAO: "remove(queueName, taskId)"
        else "Exceeds concurrency limit"
            ES->>QueueDAO: "postpone(queueName, taskId, priority, delay)"
        else "Exceeds rate limit"
            ES->>QueueDAO: "postpone(queueName, taskId, priority, delay)"
        else "Valid task"
            ES->>ES: "Set status = IN_PROGRESS"
            ES->>ES: "Set startTime, workerId, increment pollCount"
            ES->>EDF: "updateTask(taskModel)"
            ES->>ES: "Add to result list"
        end
    end
    
    ES->>TSL: "onTaskInProgress(task)"
    ES->>EDF: "updateTaskLastPoll(taskType, domain, workerId)"
    ES-->>Worker: "List<Task>"
```

**Diagram: Task Polling Sequence**

**Sources:** [core/src/main/java/com/netflix/conductor/service/ExecutionService.java:111-220]()

### Concurrency and Rate Limiting

During polling, the service enforces limits before returning tasks:

**Concurrency Limit Check** [core/src/main/java/com/netflix/conductor/service/ExecutionService.java:145-158]():
The service checks if the task definition's `concurrencyLimit` is breached using `executionDAOFacade.exceedsInProgressLimit(taskModel)`. If breached, the message is postponed in the queue using `queueDAO.postpone`.

**Rate Limit Check** [core/src/main/java/com/netflix/conductor/service/ExecutionService.java:163-174]():
If `rateLimitPerFrequency` is configured, the service calls `executionDAOFacade.exceedsRateLimitPerFrequency(taskModel, taskDef)`.

**Sources:** [core/src/main/java/com/netflix/conductor/service/ExecutionService.java:145-174]()

---

## ExecutionDAOFacade: Dual-Write Pattern

The `ExecutionDAOFacade` coordinates writes to both the primary data store (`ExecutionDAO`) and the search index (`IndexDAO`).

### Architecture and Data Flow

```mermaid
graph TB
    ES["ExecutionService<br/>com.netflix.conductor.service.ExecutionService"]
    EDF["ExecutionDAOFacade<br/>com.netflix.conductor.core.dal.ExecutionDAOFacade"]
    ExecDAO["ExecutionDAO<br/>com.netflix.conductor.dao.ExecutionDAO"]
    IndexDAO["IndexDAO<br/>com.netflix.conductor.dao.IndexDAO"]
    
    ES -->|"updateTask()"| EDF
    ES -->|"createWorkflow()"| EDF
    
    EDF -->|"1. Synchronous Write"| ExecDAO
    EDF -->|"2. Parallel/Async Write"| IndexDAO
    
    EDF -->|"Read by ID"| ExecDAO
    EDF -->|"Search by Query"| IndexDAO
```

**Diagram: ExecutionDAOFacade Data Flow**

The facade provides methods that abstract the underlying storage details [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java:82-112]():

| Interface | Key Responsibilities |
|-----------|----------------------|
| `ExecutionDAO` | Persistence of `WorkflowModel` and `TaskModel` objects [core/src/main/java/com/netflix/conductor/dao/ExecutionDAO.java:23-205]() |
| `IndexDAO` | Indexing `WorkflowSummary` and `TaskSummary` for Lucene-style searching [core/src/main/java/com/netflix/conductor/dao/IndexDAO.java:26-205]() |

**Sources:** [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java:82-112]()

### Workflow Retrieval and Reconciliation

When retrieving a workflow, the facade first checks the primary `ExecutionDAO`. If not found, it attempts to retrieve it from the `IndexDAO` [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java:160-175]():

```java
private WorkflowModel getWorkflowModelFromDataStore(String workflowId, boolean includeTasks) {
    WorkflowModel workflow = executionDAO.getWorkflow(workflowId, includeTasks);
    if (workflow == null) {
        LOGGER.debug("Workflow {} not found in executionDAO, checking indexDAO", workflowId);
        workflow = indexDAO.getWorkflow(workflowId);
        // ... handle payload population from external storage
    }
    return workflow;
}
```

**Sources:** [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java:160-175]()

---

## Search and Query Operations

The `ExecutionService` leverages the `IndexDAO` for complex queries while using parallel streams to fetch full objects from the primary store for consistency.

### Search Implementation Pattern

```mermaid
sequenceDiagram
    participant ES as "ExecutionService"
    participant EDF as "ExecutionDAOFacade"
    participant IndexDAO as "IndexDAO"
    participant ExecDAO as "ExecutionDAO"
    
    ES->>EDF: "searchV2(query, freeText, ...)"
    EDF->>IndexDAO: "searchWorkflows(query, freeText, ...)"
    IndexDAO-->>EDF: "SearchResult<String> (ids)"
    
    loop Parallel Stream
        EDF->>ExecDAO: "getWorkflow(id)"
        ExecDAO-->>EDF: "WorkflowModel"
    end
    
    EDF-->>ES: "SearchResult<Workflow>"
```

**Diagram: Search and Fetch Pattern**

This pattern is implemented in `searchV2` [core/src/main/java/com/netflix/conductor/service/ExecutionService.java:436-460]():
1. Call `executionDAOFacade.searchWorkflows` to get a list of IDs from the index.
2. Use `.parallelStream()` to fetch full `Workflow` objects from the primary DAO.
3. Filter out any null results and adjust `totalHits` to ensure API consistency.

**Sources:** [core/src/main/java/com/netflix/conductor/service/ExecutionService.java:436-460]()

---

## Summary of Key Classes

| Class | Role |
|-------|------|
| `ExecutionService` | Entry point for task polling and execution data queries [core/src/main/java/com/netflix/conductor/service/ExecutionService.java:50]() |
| `ExecutionDAOFacade` | Orchestrator for multi-DAO operations and indexing logic [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java:63]() |
| `ExecutionDAO` | Interface for operational persistence (e.g., Redis, Postgres) [core/src/main/java/com/netflix/conductor/dao/ExecutionDAO.java:23]() |
| `IndexDAO` | Interface for search and indexing (e.g., Elasticsearch, OpenSearch) [core/src/main/java/com/netflix/conductor/dao/IndexDAO.java:26]() |

**Sources:** [core/src/main/java/com/netflix/conductor/service/ExecutionService.java:50](), [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java:63](), [core/src/main/java/com/netflix/conductor/dao/ExecutionDAO.java:23](), [core/src/main/java/com/netflix/conductor/dao/IndexDAO.java:26]()

---

# Page: Metadata Management

# Metadata Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/main/java/com/netflix/conductor/core/metadata/MetadataMapperService.java](core/src/main/java/com/netflix/conductor/core/metadata/MetadataMapperService.java)
- [core/src/main/java/com/netflix/conductor/dao/MetadataDAO.java](core/src/main/java/com/netflix/conductor/dao/MetadataDAO.java)
- [core/src/main/java/com/netflix/conductor/service/MetadataService.java](core/src/main/java/com/netflix/conductor/service/MetadataService.java)
- [core/src/main/java/com/netflix/conductor/service/MetadataServiceImpl.java](core/src/main/java/com/netflix/conductor/service/MetadataServiceImpl.java)
- [core/src/test/java/com/netflix/conductor/core/metadata/MetadataMapperServiceTest.java](core/src/test/java/com/netflix/conductor/core/metadata/MetadataMapperServiceTest.java)
- [core/src/test/java/com/netflix/conductor/service/MetadataServiceTest.java](core/src/test/java/com/netflix/conductor/service/MetadataServiceTest.java)
- [postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresMetadataDAO.java](postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresMetadataDAO.java)
- [postgres-persistence/src/test/java/com/netflix/conductor/postgres/dao/PostgresMetadataDAOTest.java](postgres-persistence/src/test/java/com/netflix/conductor/postgres/dao/PostgresMetadataDAOTest.java)
- [rest/src/main/java/com/netflix/conductor/rest/controllers/MetadataResource.java](rest/src/main/java/com/netflix/conductor/rest/controllers/MetadataResource.java)
- [rest/src/test/java/com/netflix/conductor/rest/controllers/MetadataResourceTest.java](rest/src/test/java/com/netflix/conductor/rest/controllers/MetadataResourceTest.java)
- [ui/src/data/workflow.js](ui/src/data/workflow.js)

</details>



## Purpose and Scope

This document describes Conductor's metadata management subsystem, which is responsible for storing and managing the definitions that control workflow orchestration. Metadata management handles three primary types of definitions:

1.  **Task Definitions** (`TaskDef`) - Define characteristics, timeout policies, retry logic, and rate limits for task types [core/src/main/java/com/netflix/conductor/service/MetadataService.java:22]().
2.  **Workflow Definitions** (`WorkflowDef`) - Define the structure, tasks, and flow of executable workflows [core/src/main/java/com/netflix/conductor/service/MetadataService.java:23]().
3.  **Event Handlers** (`EventHandler`) - Define how Conductor reacts to external events [core/src/main/java/com/netflix/conductor/service/MetadataService.java:21]().

For information about workflow execution and runtime state management, see [Workflow Execution Engine](2.2) and [Execution Service and Data Access](2.3).

---

## System Architecture

The metadata management subsystem operates as part of the Service Layer, providing definition management capabilities to the REST API layer and other services.

### Code Entity Space to System Names
The following diagram bridges the logical system names to specific code entities within the `MetadataService` ecosystem.

```mermaid
graph TB
    subgraph "API Layer"
        REST["MetadataResource<br/>(rest/controllers/MetadataResource.java)"]
    end
    
    subgraph "Service Layer"
        MSI["MetadataServiceImpl<br/>(service/MetadataServiceImpl.java)"]
        MMS["MetadataMapperService<br/>(core/metadata/MetadataMapperService.java)"]
    end
    
    subgraph "Data Access Layer"
        MDAO["MetadataDAO<br/>(dao/MetadataDAO.java)"]
        EHDAO["EventHandlerDAO<br/>(dao/EventHandlerDAO.java)"]
    end
    
    subgraph "Persistence Implementations"
        P_MDAO["PostgresMetadataDAO<br/>(postgres/dao/PostgresMetadataDAO.java)"]
        M_DAO_IF["MetadataDAO Interface<br/>(dao/MetadataDAO.java)"]
    end
    
    REST --> MSI
    MSI --> MDAO
    MSI --> EHDAO
    MMS --> MDAO
    MDAO -.-> P_MDAO
    MDAO -.-> M_DAO_IF
```
**Sources:** [core/src/main/java/com/netflix/conductor/service/MetadataServiceImpl.java:40-54](), [rest/src/main/java/com/netflix/conductor/rest/controllers/MetadataResource.java:43-49](), [core/src/main/java/com/netflix/conductor/core/metadata/MetadataMapperService.java:50-57]()

---

## Core Components

### MetadataService Interface
The `MetadataService` interface defines the primary contract for managing definitions. It utilizes Spring's `@Validated` annotation to enforce constraints on incoming metadata objects [core/src/main/java/com/netflix/conductor/service/MetadataService.java:32-33]().

| Operation Category | Key Methods | Purpose |
|:---|:---|:---|
| **Task Definitions** | `registerTaskDef`, `updateTaskDef`, `getTaskDef` | Lifecycle of `TaskDef` entities [core/src/main/java/com/netflix/conductor/service/MetadataService.java:38-62]() |
| **Workflow Definitions** | `registerWorkflowDef`, `updateWorkflowDef`, `getWorkflowDef` | Lifecycle of `WorkflowDef` entities [core/src/main/java/com/netflix/conductor/service/MetadataService.java:67-105]() |
| **Validation** | `validateWorkflowDef` | Validates definitions using JSR annotations without persistence [core/src/main/java/com/netflix/conductor/service/MetadataService.java:116-119]() |
| **Summaries** | `getWorkflowNamesAndVersions`, `getWorkflowVersions` | Lightweight metadata retrieval for UI/Discovery [core/src/main/java/com/netflix/conductor/service/MetadataService.java:102-176]() |

**Sources:** [core/src/main/java/com/netflix/conductor/service/MetadataService.java:33-177]()

### MetadataServiceImpl Implementation
`MetadataServiceImpl` coordinates between the service layer and the `MetadataDAO`.

- **Audit Tracking**: Uses `WorkflowContext.get().getClientApp()` to populate `createdBy` and `updatedBy` fields during registration and updates [core/src/main/java/com/netflix/conductor/service/MetadataServiceImpl.java:65-91]().
- **Change Listeners**: Notifies `MetadataChangeListener` on successful definition changes to allow for cache invalidation or external synchronization [core/src/main/java/com/netflix/conductor/service/MetadataServiceImpl.java:71-101]().
- **Bulk Operations**: Supports atomic-like updates for multiple workflow definitions, returning a `BulkResponse` with individual success/failure statuses [core/src/main/java/com/netflix/conductor/service/MetadataServiceImpl.java:135-147]().

---

## Metadata Mapping and Population

While `MetadataService` handles CRUD, `MetadataMapperService` is responsible for populating definitions into runtime objects. This ensures that a workflow execution has an immutable, consistent view of its definitions at the time of execution [core/src/main/java/com/netflix/conductor/core/metadata/MetadataMapperService.java:40-48]().

### Mapping Logic Flow
This diagram shows how `MetadataMapperService` populates definitions from the `MetadataDAO` into `WorkflowModel` entities.

```mermaid
sequenceDiagram
    participant WE as WorkflowExecutor
    participant MMS as MetadataMapperService
    participant MDAO as MetadataDAO
    
    WE->>MMS: populateWorkflowWithDefinitions(workflow)
    MMS->>MDAO: getWorkflowDef(name, version)
    MDAO-->>MMS: workflowDefinition
    
    loop For each WorkflowTask
        MMS->>MMS: populateWorkflowTaskWithDefinition(task)
        MMS->>MDAO: getTaskDef(taskName)
        MDAO-->>MMS: taskDefinition
        
        alt No TaskDef found
            MMS->>MMS: Create ad-hoc TaskDef (System Task check)
        end
    end
    
    MMS-->>WE: Populated WorkflowModel
```
**Sources:** [core/src/main/java/com/netflix/conductor/core/metadata/MetadataMapperService.java:93-139]()

- **Ad-hoc Definitions**: For non-`SIMPLE` tasks (system tasks like `WAIT`, `SET_VARIABLE`), if no explicit `TaskDef` exists, an ad-hoc definition is created with `retryCount` and `responseTimeoutSeconds` set to 0 to prevent engine retries [core/src/main/java/com/netflix/conductor/core/metadata/MetadataMapperService.java:128-133]().
- **Sub-workflow Resolution**: If a task is of type `SUB_WORKFLOW` and no version is specified, it automatically resolves to the latest version via `metadataDAO.getLatestWorkflowDef` [core/src/main/java/com/netflix/conductor/core/metadata/MetadataMapperService.java:141-150]().

---

## Validation and Constraints

Metadata management enforces integrity using JSR-303 Bean Validation.

### Mandatory Metadata
Validation behavior is influenced by `ConductorProperties`:
- **Owner Email**: If `properties.isOwnerEmailMandatory()` is true, `OwnerEmailMandatoryConstraint` ensures that definitions without an `ownerEmail` fail registration [core/src/main/java/com/netflix/conductor/service/MetadataServiceImpl.java:56-58]().
- **Task Definition Validation**: The service ensures task definitions have valid names and mandatory fields before calling `metadataDAO.createTaskDef` [core/src/test/java/com/netflix/conductor/service/MetadataServiceTest.java:135-148]().

**Sources:** [core/src/main/java/com/netflix/conductor/service/MetadataServiceImpl.java:55-58](), [core/src/test/java/com/netflix/conductor/service/MetadataServiceTest.java:135-161]()

---

## Data Access Layer

The `MetadataDAO` interface abstracts the underlying storage for metadata.

| Implementation | Characteristics |
|:---|:---|
| **PostgresMetadataDAO** | Implements a caching layer using `ConcurrentHashMap` for `TaskDef` objects, refreshed periodically by a `ScheduledExecutorService` [postgres/dao/PostgresMetadataDAO.java:44-62](). |
| **Relational Storage** | Uses tables like `meta_workflow_def` and `meta_task_def`. Workflow versions are managed by a `latest_version` flag in the DB [postgres/dao/PostgresMetadataDAO.java:154-156](). |

### Version Summary Optimization
To avoid performance overhead when listing workflow versions in the UI, `MetadataDAO` provides a `getWorkflowVersions` method. Persistence modules should override this to perform lightweight queries that avoid reading large `json_data` blobs [core/src/main/java/com/netflix/conductor/dao/MetadataDAO.java:106-127]().

**Sources:** [core/src/main/java/com/netflix/conductor/dao/MetadataDAO.java:24-128](), [postgres/src/main/java/com/netflix/conductor/postgres/dao/PostgresMetadataDAO.java:42-162]()

---

## UI and API Integration

The Conductor UI interacts with metadata through `MetadataResource` and React hooks.

- **Classifier Filtering**: The API supports filtering workflow definitions by "classifier" (e.g., distinguishing standard workflows from agent-based workflows) [rest/src/main/java/com/netflix/conductor/rest/controllers/MetadataResource.java:95-108]().
- **Workflow Names and Versions**: The `useWorkflowNamesAndVersions` hook fetches a map of workflow names to their available version summaries [ui/src/data/workflow.js:142-160]().
- **Persistence Hooks**: `useSaveWorkflow` handles the logic of switching between `POST` (new) and `PUT` (update) based on the `isNew` flag [ui/src/data/workflow.js:116-131]().

**Sources:** [rest/src/main/java/com/netflix/conductor/rest/controllers/MetadataResource.java:51-157](), [ui/src/data/workflow.js:67-172]()

---

# Page: Data Models

# Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/src/main/java/com/netflix/conductor/common/constraints/TaskTimeoutConstraint.java](common/src/main/java/com/netflix/conductor/common/constraints/TaskTimeoutConstraint.java)
- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/ExecutionMetadata.java](common/src/main/java/com/netflix/conductor/common/metadata/tasks/ExecutionMetadata.java)
- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskDef.java](common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskDef.java)
- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskExecLog.java](common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskExecLog.java)
- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskResult.java](common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskResult.java)
- [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java](common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java)
- [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java](common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java)
- [common/src/main/java/com/netflix/conductor/common/run/TaskSummary.java](common/src/main/java/com/netflix/conductor/common/run/TaskSummary.java)
- [common/src/main/java/com/netflix/conductor/common/run/Workflow.java](common/src/main/java/com/netflix/conductor/common/run/Workflow.java)
- [common/src/main/java/com/netflix/conductor/common/run/WorkflowSummary.java](common/src/main/java/com/netflix/conductor/common/run/WorkflowSummary.java)
- [common/src/test/java/com/netflix/conductor/common/tasks/TaskDefTest.java](common/src/test/java/com/netflix/conductor/common/tasks/TaskDefTest.java)
- [common/src/test/java/com/netflix/conductor/common/tasks/TaskTest.java](common/src/test/java/com/netflix/conductor/common/tasks/TaskTest.java)
- [common/src/test/java/com/netflix/conductor/common/workflow/WorkflowDefValidatorTest.java](common/src/test/java/com/netflix/conductor/common/workflow/WorkflowDefValidatorTest.java)
- [docs/devguide/how-tos/Workflows/handling-errors.md](docs/devguide/how-tos/Workflows/handling-errors.md)
- [docs/documentation/configuration/workflowdef/index.md](docs/documentation/configuration/workflowdef/index.md)
- [es7-persistence/src/main/resources/mappings_docType_workflow.json](es7-persistence/src/main/resources/mappings_docType_workflow.json)
- [es8-persistence/src/main/resources/template_workflow.json](es8-persistence/src/main/resources/template_workflow.json)
- [grpc/src/main/java/com/netflix/conductor/grpc/AbstractProtoMapper.java](grpc/src/main/java/com/netflix/conductor/grpc/AbstractProtoMapper.java)
- [grpc/src/main/proto/model/executionmetadata.proto](grpc/src/main/proto/model/executionmetadata.proto)
- [grpc/src/main/proto/model/startworkflowrequest.proto](grpc/src/main/proto/model/startworkflowrequest.proto)
- [grpc/src/main/proto/model/task.proto](grpc/src/main/proto/model/task.proto)
- [grpc/src/main/proto/model/taskdef.proto](grpc/src/main/proto/model/taskdef.proto)
- [grpc/src/main/proto/model/tasksummary.proto](grpc/src/main/proto/model/tasksummary.proto)
- [grpc/src/main/proto/model/workflow.proto](grpc/src/main/proto/model/workflow.proto)
- [grpc/src/main/proto/model/workflowdef.proto](grpc/src/main/proto/model/workflowdef.proto)
- [grpc/src/main/proto/model/workflowsummary.proto](grpc/src/main/proto/model/workflowsummary.proto)
- [grpc/src/main/proto/model/workflowtask.proto](grpc/src/main/proto/model/workflowtask.proto)
- [os-persistence-v3/src/main/resources/mappings_docType_workflow.json](os-persistence-v3/src/main/resources/mappings_docType_workflow.json)

</details>



## Purpose and Scope

This document describes the core data structures used throughout Conductor to represent workflows, tasks, and their execution states. These models form the foundation of Conductor's domain model and are used across all layers of the system - from API endpoints to persistence to worker communication.

For information about:
- How these models are used during workflow execution, see [Task and Workflow Runtime Models](#3.1)
- How workflow and task blueprints are defined, see [Workflow and Task Definitions](#3.2)
- How these models are persisted, see [Persistence Layer](#4)
- How these models are transmitted via gRPC, see [gRPC Protocol](#8.2)

---

## Model Categories

Conductor's data models are organized into three main categories:

| Category | Purpose | Examples | Location |
|----------|---------|----------|----------|
| **Definition Models** | Blueprint specifications for workflows and tasks | `WorkflowDef`, `WorkflowTask`, `TaskDef` | `common/src/main/java/com/netflix/conductor/common/metadata/` |
| **Runtime Models** | Live execution state of workflows and tasks | `Workflow`, `Task`, `TaskResult` | `common/src/main/java/com/netflix/conductor/common/` |
| **Summary Models** | Lightweight views for indexing and searching | `WorkflowSummary`, `TaskSummary` | `common/src/main/java/com/netflix/conductor/common/run/` |

**Sources:**
- [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java:36-114]()
- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskDef.java:37-152]()
- [common/src/main/java/com/netflix/conductor/common/run/Workflow.java:31-130]()
- [common/src/main/java/com/netflix/conductor/common/run/WorkflowSummary.java:35-112]()

---

## Core Data Model Relationships

The following diagram bridges the "Natural Language Space" (Concepts) to the "Code Entity Space" (Class Names and Files).

**Diagram: Entity Mapping and Relationships**

```mermaid
classDiagram
    class WorkflowDef["WorkflowDef [Workflow Definition]"] {
        +String name
        +int version
        +List~WorkflowTask~ tasks
        +Map~String,Object~ inputParameters
        +Map~String,Object~ outputParameters
        +TimeoutPolicy timeoutPolicy
        +long timeoutSeconds
    }
    
    class WorkflowTask["WorkflowTask [Task in Workflow]"] {
        +String name
        +String taskReferenceName
        +String type
        +Map~String,Object~ inputParameters
        +SubWorkflowParams subWorkflowParam
        +List~WorkflowTask~ loopOver
        +String loopCondition
    }
    
    class TaskDef["TaskDef [Task Definition]"] {
        +String name
        +int retryCount
        +long timeoutSeconds
        +TimeoutPolicy timeoutPolicy
        +RetryLogic retryLogic
    }
    
    class Workflow["Workflow [Runtime Workflow Instance]"] {
        +String workflowId
        +WorkflowStatus status
        +List~Task~ tasks
        +WorkflowDef workflowDefinition
    }
    
    class Task["Task [Runtime Task Instance]"] {
        +String taskId
        +String taskType
        +Status status
        +Map~String,Object~ inputData
        +Map~String,Object~ outputData
        +String workflowInstanceId
        +WorkflowTask workflowTask
        +ExecutionMetadata executionMetadata
    }
    
    class TaskResult["TaskResult [Worker Update]"] {
        +String taskId
        +String workflowInstanceId
        +Status status
        +Map~String,Object~ outputData
        +ExecutionMetadata executionMetadata
    }
    
    class ExecutionMetadata["ExecutionMetadata [Timing Data]"] {
        +Long serverSendTime
        +Long clientReceiveTime
        +Long executionStartTime
        +Long executionEndTime
    }
    
    WorkflowDef "1" --> "*" WorkflowTask : "getTasks() [WorkflowDef.java:165]"
    WorkflowTask "1" --> "0..1" TaskDef : "getTaskDefinition() [WorkflowTask.java:124]"
    Workflow "1" --> "*" Task : "getTasks() [Workflow.java:229]"
    Workflow "1" --> "1" WorkflowDef : "getWorkflowDefinition() [Workflow.java:107]"
    Task "1" --> "1" WorkflowTask : "getWorkflowTask() [Task.java:156]"
    Task "1" --> "0..1" ExecutionMetadata : "getExecutionMetadata() [Task.java:209]"
    TaskResult "1" --> "0..1" ExecutionMetadata : "getExecutionMetadata() [TaskResult.java:73]"
```

**Sources:**
- [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java:36-114]()
- [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java:40-187]()
- [common/src/main/java/com/netflix/conductor/common/run/Workflow.java:31-130]()
- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskResult.java:34-94]()
- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/ExecutionMetadata.java:25-50]()

---

## Definition Models

Definition models represent the **blueprints** for workflows and tasks. They are versioned, immutable configurations stored via `MetadataService`.

### WorkflowDef

The `WorkflowDef` class defines the structure and behavior of a workflow type.

**Key Fields:** [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java:36-120]()

| Field | Type | Purpose |
|-------|------|---------|
| `name` | `String` | Unique workflow name |
| `version` | `int` | Workflow version (default: 1) |
| `tasks` | `List<WorkflowTask>` | Ordered list of task definitions |
| `timeoutPolicy` | `TimeoutPolicy` | Behavior when timeout occurs: `TIME_OUT_WF`, `ALERT_ONLY` |
| `timeoutSeconds` | `long` | Workflow-level timeout |
| `ownerEmail` | `String` | Owner email (mandatory) |
| `variables` | `Map<String,Object>` | Global workflow variables |

**Sources:**
- [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java:36-120]()

### WorkflowTask

The `WorkflowTask` class defines a single task within a workflow. It is embedded in `WorkflowDef.tasks`.

**Key Fields:** [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java:40-187]()

| Field | Type | Purpose |
|-------|------|---------|
| `name` | `String` | Task definition name (or task type for system tasks) |
| `taskReferenceName` | `String` | Unique reference name within workflow |
| `type` | `String` | Task type (e.g., `SIMPLE`, `SUB_WORKFLOW`, `FORK_JOIN`) |
| `inputParameters` | `Map<String,Object>` | Input mapping with parameter references |
| `taskDefinition` | `TaskDef` | Inline task definition (optional) |
| `loopOver` | `List<WorkflowTask>` | Tasks to loop over (for `DO_WHILE` type) |

**Sources:**
- [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java:40-187]()

---

## Runtime Models

Runtime models represent the **live execution state** of workflows and tasks.

### Task Model

The `Task` class represents a single task instance during workflow execution.

**Task Status State Machine:** [common/src/main/java/com/netflix/conductor/common/metadata/tasks/Task.java:34-46]()

```mermaid
stateDiagram-v2
    [*] --> SCHEDULED: "DeciderService creates task"
    SCHEDULED --> IN_PROGRESS: "Worker polls task"
    IN_PROGRESS --> COMPLETED: "Worker returns TaskResult.Status.COMPLETED"
    IN_PROGRESS --> FAILED: "Worker returns TaskResult.Status.FAILED"
    IN_PROGRESS --> TIMED_OUT: "System timeout policy triggered"
    FAILED --> SCHEDULED: "RetryCount < MaxRetries"
    FAILED --> [*]: "Terminal"
    COMPLETED --> [*]: "Terminal"
```

**Task.Status Enum Properties:** [common/src/main/java/com/netflix/conductor/common/metadata/tasks/Task.java:34-71]()

| Status | Terminal | Successful | Retriable |
|--------|----------|------------|-----------|
| `SCHEDULED` | false | true | true |
| `IN_PROGRESS` | false | true | true |
| `COMPLETED` | true | true | true |
| `FAILED` | true | false | true |
| `FAILED_WITH_TERMINAL_ERROR` | true | false | false |
| `TIMED_OUT` | true | false | true |

**Sources:**
- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/Task.java:31-214]()
- [common/src/test/java/com/netflix/conductor/common/tasks/TaskTest.java:41-62]()

### TaskResult Model

The `TaskResult` class is used by workers to report task execution results back to Conductor.

**Constructor from Task:**
The `TaskResult(Task task)` constructor converts a `Task` to `TaskResult`, mapping certain statuses (e.g., `TIMED_OUT` to `FAILED`). [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskResult.java:96-122]()

**Sources:**
- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskResult.java:34-122]()

---

## Serialization and Transport

### Protobuf Serialization (gRPC)

The system uses Protocol Buffers for efficient transport. The mapping between Java entities and Proto messages is handled by `AbstractProtoMapper`.

**Diagram: Proto Mapping Space**

```mermaid
graph LR
    subgraph "Java Model Space (common module)"
        T["Task.java [common/.../tasks/Task.java]"]
        TR["TaskResult.java [common/.../tasks/TaskResult.java]"]
        WD["WorkflowDef.java [common/.../workflow/WorkflowDef.java]"]
        WT["WorkflowTask.java [common/.../workflow/WorkflowTask.java]"]
    end

    subgraph "Mapper Logic (grpc module)"
        M["AbstractProtoMapper.java [grpc/src/main/java/...]"]
    end

    subgraph "Proto Space (grpc module)"
        TP["task.proto [grpc/src/main/proto/model/...]"]
        TRP["taskresult.proto"]
        WDP["workflowdef.proto [grpc/src/main/proto/model/workflowdef.proto]"]
        WTP["workflowtask.proto [grpc/src/main/proto/model/workflowtask.proto]"]
    end

    T -- "toProto()" --> M --> TP
    TR -- "toProto()" --> M --> TRP
    WD -- "toProto()" --> M --> WDP
    WT -- "toProto()" --> M --> WTP
```

**Mapper Implementations:**
- `toProto(WorkflowDef)`: [grpc/src/main/java/com/netflix/conductor/grpc/AbstractProtoMapper.java:1203-1259]()
- `toProto(WorkflowTask)`: [grpc/src/main/java/com/netflix/conductor/grpc/AbstractProtoMapper.java:1286-1365]()

**Sources:**
- [grpc/src/main/java/com/netflix/conductor/grpc/AbstractProtoMapper.java:1-1365]()
- [grpc/src/main/proto/model/workflowdef.proto:1-43]()
- [grpc/src/main/proto/model/workflowtask.proto:1-55]()

---

## External Payload Storage

For large input/output data, Conductor supports external storage paths to avoid database bloat.

- `externalInputPayloadStoragePath`: [common/src/main/java/com/netflix/conductor/common/run/Workflow.java:110]()
- `externalOutputPayloadStoragePath`: [common/src/main/java/com/netflix/conductor/common/run/Workflow.java:111]()

**Sources:**
- [common/src/main/java/com/netflix/conductor/common/run/Workflow.java:110-111]()
- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskResult.java:79]()

---

# Page: Task and Workflow Runtime Models

# Task and Workflow Runtime Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai/src/main/java/org/conductoross/conductor/ai/tasks/worker/A2AWorkers.java](ai/src/main/java/org/conductoross/conductor/ai/tasks/worker/A2AWorkers.java)
- [ai/src/test/java/org/conductoross/conductor/ai/a2a/A2AAgentWorkerTest.java](ai/src/test/java/org/conductoross/conductor/ai/a2a/A2AAgentWorkerTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/a2a/A2AEndToEndTest.java](ai/src/test/java/org/conductoross/conductor/ai/a2a/A2AEndToEndTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/a2a/A2AWorkerTestSupport.java](ai/src/test/java/org/conductoross/conductor/ai/a2a/A2AWorkerTestSupport.java)
- [ai/src/test/java/org/conductoross/conductor/ai/tasks/worker/A2AWorkersTest.java](ai/src/test/java/org/conductoross/conductor/ai/tasks/worker/A2AWorkersTest.java)
- [common/src/main/java/com/netflix/conductor/common/constraints/TaskTimeoutConstraint.java](common/src/main/java/com/netflix/conductor/common/constraints/TaskTimeoutConstraint.java)
- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/ExecutionMetadata.java](common/src/main/java/com/netflix/conductor/common/metadata/tasks/ExecutionMetadata.java)
- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskDef.java](common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskDef.java)
- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskExecLog.java](common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskExecLog.java)
- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskResult.java](common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskResult.java)
- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskType.java](common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskType.java)
- [common/src/main/java/com/netflix/conductor/common/run/ExternalStorageLocation.java](common/src/main/java/com/netflix/conductor/common/run/ExternalStorageLocation.java)
- [common/src/main/java/com/netflix/conductor/common/utils/ExternalPayloadStorage.java](common/src/main/java/com/netflix/conductor/common/utils/ExternalPayloadStorage.java)
- [common/src/main/java/org/conductoross/conductor/core/execution/tasks/TaskCancellationHandler.java](common/src/main/java/org/conductoross/conductor/core/execution/tasks/TaskCancellationHandler.java)
- [common/src/test/java/com/netflix/conductor/common/tasks/TaskDefTest.java](common/src/test/java/com/netflix/conductor/common/tasks/TaskDefTest.java)
- [common/src/test/java/com/netflix/conductor/common/tasks/TaskTest.java](common/src/test/java/com/netflix/conductor/common/tasks/TaskTest.java)
- [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java](core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java)
- [core/src/main/java/com/netflix/conductor/core/events/queue/DefaultEventQueueProcessor.java](core/src/main/java/com/netflix/conductor/core/events/queue/DefaultEventQueueProcessor.java)
- [core/src/main/java/com/netflix/conductor/core/utils/ExternalPayloadStorageUtils.java](core/src/main/java/com/netflix/conductor/core/utils/ExternalPayloadStorageUtils.java)
- [core/src/main/java/com/netflix/conductor/model/TaskModel.java](core/src/main/java/com/netflix/conductor/model/TaskModel.java)
- [core/src/main/java/com/netflix/conductor/model/WorkflowModel.java](core/src/main/java/com/netflix/conductor/model/WorkflowModel.java)
- [core/src/main/java/org/conductoross/conductor/core/execution/tasks/annotated/AnnotatedWorkflowSystemTask.java](core/src/main/java/org/conductoross/conductor/core/execution/tasks/annotated/AnnotatedWorkflowSystemTask.java)
- [core/src/test/groovy/com/netflix/conductor/model/TaskModelSpec.groovy](core/src/test/groovy/com/netflix/conductor/model/TaskModelSpec.groovy)
- [core/src/test/groovy/com/netflix/conductor/model/WorkflowModelSpec.groovy](core/src/test/groovy/com/netflix/conductor/model/WorkflowModelSpec.groovy)
- [core/src/test/java/com/netflix/conductor/core/dal/ExecutionDAOFacadeTest.java](core/src/test/java/com/netflix/conductor/core/dal/ExecutionDAOFacadeTest.java)
- [core/src/test/java/com/netflix/conductor/core/utils/ExternalPayloadStorageUtilsTest.java](core/src/test/java/com/netflix/conductor/core/utils/ExternalPayloadStorageUtilsTest.java)
- [core/src/test/java/org/conductoross/conductor/core/execution/tasks/annotated/TestAnnotatedWorkflowSystemTask.java](core/src/test/java/org/conductoross/conductor/core/execution/tasks/annotated/TestAnnotatedWorkflowSystemTask.java)
- [grpc/src/main/proto/model/executionmetadata.proto](grpc/src/main/proto/model/executionmetadata.proto)
- [grpc/src/main/proto/model/task.proto](grpc/src/main/proto/model/task.proto)
- [grpc/src/main/proto/model/taskdef.proto](grpc/src/main/proto/model/taskdef.proto)
- [grpc/src/main/proto/model/taskresult.proto](grpc/src/main/proto/model/taskresult.proto)

</details>



## Purpose and Scope

This page documents the runtime data models that represent the execution state of tasks and workflows in Conductor. These models capture the dynamic state of running workflows and tasks, including their status, input/output data, timing information, and execution metadata.

**Runtime vs Definition Models**: This page focuses on the models that represent actual execution instances (`Task`, `TaskModel`, `WorkflowModel`, `TaskResult`, `ExecutionMetadata`). For the blueprint models that define workflow and task structure (`TaskDef`, `WorkflowDef`, `WorkflowTask`), see [Workflow and Task Definitions](#3.2).

---

## Task Model

The system uses two primary representations for tasks at runtime: `Task` (the common DTO used in APIs) and `TaskModel` (the internal representation used by the engine and persistence layer).

**Locations**:
- `Task`: [common/src/main/java/com/netflix/conductor/common/metadata/tasks/Task.java:31-1092]()
- `TaskModel`: [core/src/main/java/com/netflix/conductor/model/TaskModel.java:33-1002]()

### Task Class Structure

The `Task` model contains fields organized into several categories to track execution state:

```mermaid
graph TB
    Task["Task (common.metadata.tasks.Task)"]
    
    Identity["Identity Fields"]
    Status["Status & Lifecycle"]
    Data["Input/Output Data"]
    Timing["Timing Information"]
    Retry["Retry & Execution"]
    Workflow["Workflow Context"]
    Advanced["Advanced Features"]
    
    Task --> Identity
    Task --> Status
    Task --> Data
    Task --> Timing
    Task --> Retry
    Task --> Workflow
    Task --> Advanced
    
    Identity --> taskId["taskId<br/>String"]
    Identity --> taskType["taskType<br/>String"]
    Identity --> taskDefName["taskDefName<br/>String"]
    Identity --> referenceTaskName["referenceTaskName<br/>String"]
    
    Status --> status["status<br/>Task.Status enum"]
    Status --> executed["executed<br/>boolean"]
    Status --> reasonForIncompletion["reasonForIncompletion<br/>String"]
    
    Data --> inputData["inputData<br/>Map<String, Object>"]
    Data --> outputData["outputData<br/>Map<String, Object>"]
    Data --> externalInputPath["externalInputPayloadStoragePath"]
    Data --> externalOutputPath["externalOutputPayloadStoragePath"]
    
    Timing --> scheduledTime["scheduledTime<br/>long"]
    Timing --> startTime["startTime<br/>long"]
    Timing --> endTime["endTime<br/>long"]
    Timing --> updateTime["updateTime<br/>long"]
    
    Retry --> retryCount["retryCount<br/>int"]
    Retry --> retriedTaskId["retriedTaskId<br/>String"]
    Retry --> retried["retried<br/>boolean"]
    Retry --> pollCount["pollCount<br/>int"]
    
    Workflow --> workflowInstanceId["workflowInstanceId<br/>String"]
    Workflow --> workflowType["workflowType<br/>String"]
    Workflow --> workflowTask["workflowTask<br/>WorkflowTask"]
    Workflow --> seq["seq<br/>int"]
    
    Advanced --> iteration["iteration<br/>int (for loops)"]
    Advanced --> subWorkflowId["subWorkflowId<br/>String"]
    Advanced --> domain["domain<br/>String"]
    Advanced --> executionMetadata["executionMetadata<br/>ExecutionMetadata"]
```

**Sources**: [common/src/main/java/com/netflix/conductor/common/metadata/tasks/Task.java:73-209](), [core/src/main/java/com/netflix/conductor/model/TaskModel.java:71-213]()

### Task Status Enumeration

The `TaskModel.Status` enum defines the possible states of a task. Each status has boolean properties that determine engine behavior:

| Status | Terminal | Successful | Retriable | Description |
|--------|----------|------------|-----------|-------------|
| `IN_PROGRESS` | No | Yes | Yes | Task is currently executing |
| `SCHEDULED` | No | Yes | Yes | Task is queued and waiting for a worker |
| `COMPLETED` | Yes | Yes | Yes | Task completed successfully |
| `COMPLETED_WITH_ERRORS` | Yes | Yes | Yes | Task completed but with errors |
| `FAILED` | Yes | No | Yes | Task failed and can be retried |
| `FAILED_WITH_TERMINAL_ERROR` | Yes | No | No | Task failed permanently, no retries |
| `TIMED_OUT` | Yes | No | Yes | Task exceeded timeout and can be retried |
| `CANCELED` | Yes | No | No | Task was explicitly canceled |
| `SKIPPED` | Yes | Yes | No | Task was skipped by workflow logic |

**Key Properties** (defined at [core/src/main/java/com/netflix/conductor/model/TaskModel.java:46-68]()):
- **terminal**: If `true`, the task has reached a final state.
- **successful**: If `true`, the task is considered successful for workflow progression.
- **retriable**: If `true`, the task can be retried if it's in a failed/timeout state.

**Sources**: [core/src/main/java/com/netflix/conductor/model/TaskModel.java:35-69]()

---

## Workflow Model

The `WorkflowModel` is the internal representation of a workflow execution, tracking its status, variables, and constituent tasks.

**Location**: [core/src/main/java/com/netflix/conductor/model/WorkflowModel.java:29-650]()

### Workflow Status

Workflows follow a lifecycle defined by `WorkflowModel.Status` ([line 31-54]()):

| Status | Terminal | Successful | Description |
|--------|----------|------------|-------------|
| `RUNNING` | No | No | Workflow is active |
| `COMPLETED` | Yes | Yes | Workflow finished successfully |
| `FAILED` | Yes | No | Workflow failed due to task failure |
| `TIMED_OUT` | Yes | No | Workflow exceeded total timeout |
| `TERMINATED` | Yes | No | Workflow was manually stopped |
| `PAUSED` | No | Yes | Execution is suspended |

**Sources**: [core/src/main/java/com/netflix/conductor/model/WorkflowModel.java:31-54]()

---

## TaskResult Model

The `TaskResult` class is the model used by workers (via SDKs or API) to report the execution outcome of a task back to the Conductor server.

**Location**: [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskResult.java:32-364]()

### Status Mapping
Workers use a simplified `TaskResult.Status` which the engine maps to the internal `Task.Status` or `TaskModel.Status`.

| TaskResult.Status | Description |
|-------------------|-------------|
| `IN_PROGRESS` | Task is still running; used for long-running tasks. |
| `FAILED` | Task failed; retriable based on definition. |
| `FAILED_WITH_TERMINAL_ERROR` | Task failed; no retries allowed. |
| `COMPLETED` | Task completed successfully. |
| `CANCELED` | Task execution was canceled by the worker. |

**Sources**: [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskResult.java:37-43]()

---

## Execution Metadata and Payload Storage

Conductor handles large payloads (input/output) by offloading them to external storage (e.g., S3, Azure Blob) when they exceed configured thresholds.

### Payload Offloading
The `ExecutionDAOFacade` and `ExternalPayloadStorageUtils` manage this transition.

- **`verifyAndUpload`**: Checks payload size against thresholds like `properties.getTaskOutputPayloadSizeThreshold()` and uploads to `ExternalPayloadStorage` if necessary. [core/src/main/java/com/netflix/conductor/core/utils/ExternalPayloadStorageUtils.java:91-148]()
- **`downloadPayload`**: Retrieves the JSON map from the external path when the engine needs to process it. [core/src/main/java/com/netflix/conductor/core/utils/ExternalPayloadStorageUtils.java:68-79]()

### ExecutionMetadata
The `ExecutionMetadata` class captures operational timing data across the network boundary to measure latency and worker performance.

**Location**: [common/src/main/java/com/netflix/conductor/common/metadata/tasks/ExecutionMetadata.java:21-234]()

| Field | Purpose |
|-------|---------|
| `serverSendTime` | Time the server sent the task to the worker. |
| `clientReceiveTime` | Time the worker received the task. |
| `executionStartTime` | Time the worker actually started processing. |
| `executionEndTime` | Time the worker finished processing. |
| `clientSendTime` | Time the worker sent the result back to the server. |

**Sources**: [common/src/main/java/com/netflix/conductor/common/metadata/tasks/ExecutionMetadata.java:29-52]()

---

## Data Flow: Bridge from Code to Runtime Entities

The following diagram maps internal class interactions during a task update cycle, bridging worker-space `TaskResult` to engine-space `TaskModel`.

```mermaid
sequenceDiagram
    participant W as Worker (SDK)
    participant ES as ExecutionService
    participant EDF as ExecutionDAOFacade
    participant EDAO as ExecutionDAO
    participant IDAO as IndexDAO
    
    W->>ES: updateTask(TaskResult)
    Note over ES: Maps TaskResult (common) to TaskModel (core)
    ES->>EDF: updateTask(TaskModel)
    
    rect rgb(240, 240, 240)
    Note over EDF: ExecutionDAOFacade Orchestration
    EDF->>EDF: verifyAndUpload(taskModel, TASK_OUTPUT)
    EDF->>EDAO: updateTask(taskModel)
    EDF->>IDAO: indexTask(TaskSummary)
    end
    
    EDF-->>ES: void
    ES-->>W: taskId
```

**Sources**: [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java:63-112](), [core/src/main/java/com/netflix/conductor/core/utils/ExternalPayloadStorageUtils.java:91-123](), [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskResult.java:96-122]()

---

## Persistence and Data Access

The `ExecutionDAOFacade` acts as the primary entry point for managing these runtime models, coordinating between the primary store (`ExecutionDAO`) and the search index (`IndexDAO`).

- **Workflow Retrieval**: `getWorkflowModel` first checks `ExecutionDAO`. If not found, it attempts to recover the workflow from `IndexDAO` using the `rawJSON` field. [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java:136-159]()
- **Task Retrieval**: `getTask` fetches the task instance by ID from `ExecutionDAO`. [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java:271-273]()
- **Dual-Write Pattern**: Updates to runtime models are written to the primary `ExecutionDAO` for consistency and then asynchronously (or synchronously depending on configuration) indexed in `IndexDAO` for searchability. [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java:80-112]()

**Sources**: [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java:136-273]()

---

# Page: Workflow and Task Definitions

# Workflow and Task Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/src/main/java/com/netflix/conductor/common/constraints/NoSemiColonConstraint.java](common/src/main/java/com/netflix/conductor/common/constraints/NoSemiColonConstraint.java)
- [common/src/main/java/com/netflix/conductor/common/constraints/TaskReferenceNameUniqueConstraint.java](common/src/main/java/com/netflix/conductor/common/constraints/TaskReferenceNameUniqueConstraint.java)
- [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java](common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java)
- [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java](common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java)
- [common/src/main/java/com/netflix/conductor/common/run/TaskSummary.java](common/src/main/java/com/netflix/conductor/common/run/TaskSummary.java)
- [common/src/main/java/com/netflix/conductor/common/run/Workflow.java](common/src/main/java/com/netflix/conductor/common/run/Workflow.java)
- [common/src/main/java/com/netflix/conductor/common/run/WorkflowSummary.java](common/src/main/java/com/netflix/conductor/common/run/WorkflowSummary.java)
- [common/src/main/java/com/netflix/conductor/common/utils/ConstraintParamUtil.java](common/src/main/java/com/netflix/conductor/common/utils/ConstraintParamUtil.java)
- [common/src/main/java/com/netflix/conductor/common/utils/EnvUtils.java](common/src/main/java/com/netflix/conductor/common/utils/EnvUtils.java)
- [common/src/test/java/com/netflix/conductor/common/events/EventHandlerTest.java](common/src/test/java/com/netflix/conductor/common/events/EventHandlerTest.java)
- [common/src/test/java/com/netflix/conductor/common/run/TaskSummaryTest.java](common/src/test/java/com/netflix/conductor/common/run/TaskSummaryTest.java)
- [common/src/test/java/com/netflix/conductor/common/utils/ConstraintParamUtilTest.java](common/src/test/java/com/netflix/conductor/common/utils/ConstraintParamUtilTest.java)
- [common/src/test/java/com/netflix/conductor/common/workflow/WorkflowDefValidatorTest.java](common/src/test/java/com/netflix/conductor/common/workflow/WorkflowDefValidatorTest.java)
- [common/src/test/java/com/netflix/conductor/common/workflow/WorkflowTaskTest.java](common/src/test/java/com/netflix/conductor/common/workflow/WorkflowTaskTest.java)
- [core/src/main/java/com/netflix/conductor/core/events/ScriptEvaluator.java](core/src/main/java/com/netflix/conductor/core/events/ScriptEvaluator.java)
- [core/src/main/java/com/netflix/conductor/core/execution/evaluators/GraalJSEvaluator.java](core/src/main/java/com/netflix/conductor/core/execution/evaluators/GraalJSEvaluator.java)
- [core/src/main/java/com/netflix/conductor/core/execution/evaluators/JavascriptEvaluator.java](core/src/main/java/com/netflix/conductor/core/execution/evaluators/JavascriptEvaluator.java)
- [core/src/main/java/com/netflix/conductor/core/execution/evaluators/PythonEvaluator.java](core/src/main/java/com/netflix/conductor/core/execution/evaluators/PythonEvaluator.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/Inline.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/Inline.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/Lambda.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/Lambda.java)
- [core/src/main/java/com/netflix/conductor/validations/WorkflowTaskTypeConstraint.java](core/src/main/java/com/netflix/conductor/validations/WorkflowTaskTypeConstraint.java)
- [core/src/test/java/com/netflix/conductor/benchmark/BenchmarkScripts.java](core/src/test/java/com/netflix/conductor/benchmark/BenchmarkScripts.java)
- [core/src/test/java/com/netflix/conductor/benchmark/ScriptEngineBenchmark.java](core/src/test/java/com/netflix/conductor/benchmark/ScriptEngineBenchmark.java)
- [core/src/test/java/com/netflix/conductor/core/events/TestScriptEval.java](core/src/test/java/com/netflix/conductor/core/events/TestScriptEval.java)
- [core/src/test/java/com/netflix/conductor/core/execution/TestWorkflowDef.java](core/src/test/java/com/netflix/conductor/core/execution/TestWorkflowDef.java)
- [core/src/test/java/com/netflix/conductor/core/execution/tasks/InlineTest.java](core/src/test/java/com/netflix/conductor/core/execution/tasks/InlineTest.java)
- [core/src/test/java/com/netflix/conductor/validations/WorkflowDefConstraintTest.java](core/src/test/java/com/netflix/conductor/validations/WorkflowDefConstraintTest.java)
- [core/src/test/java/com/netflix/conductor/validations/WorkflowTaskTypeConstraintTest.java](core/src/test/java/com/netflix/conductor/validations/WorkflowTaskTypeConstraintTest.java)
- [docs/devguide/how-tos/Workflows/handling-errors.md](docs/devguide/how-tos/Workflows/handling-errors.md)
- [docs/documentation/configuration/workflowdef/index.md](docs/documentation/configuration/workflowdef/index.md)
- [es7-persistence/src/main/resources/mappings_docType_workflow.json](es7-persistence/src/main/resources/mappings_docType_workflow.json)
- [es8-persistence/src/main/resources/template_workflow.json](es8-persistence/src/main/resources/template_workflow.json)
- [grpc/src/main/java/com/netflix/conductor/grpc/AbstractProtoMapper.java](grpc/src/main/java/com/netflix/conductor/grpc/AbstractProtoMapper.java)
- [grpc/src/main/proto/model/startworkflowrequest.proto](grpc/src/main/proto/model/startworkflowrequest.proto)
- [grpc/src/main/proto/model/tasksummary.proto](grpc/src/main/proto/model/tasksummary.proto)
- [grpc/src/main/proto/model/workflow.proto](grpc/src/main/proto/model/workflow.proto)
- [grpc/src/main/proto/model/workflowdef.proto](grpc/src/main/proto/model/workflowdef.proto)
- [grpc/src/main/proto/model/workflowsummary.proto](grpc/src/main/proto/model/workflowsummary.proto)
- [grpc/src/main/proto/model/workflowtask.proto](grpc/src/main/proto/model/workflowtask.proto)
- [os-persistence-v3/src/main/resources/mappings_docType_workflow.json](os-persistence-v3/src/main/resources/mappings_docType_workflow.json)
- [server/src/main/resources/log4j2.xml](server/src/main/resources/log4j2.xml)
- [test-harness/src/test/resources/do_while_as_subtask_integration_test.json](test-harness/src/test/resources/do_while_as_subtask_integration_test.json)

</details>



## Purpose and Scope

This document describes the static definition models that define the structure and behavior of workflows and tasks in Conductor. These definitions are created by workflow authors and stored in the metadata layer, serving as templates from which runtime instances are created.

**Workflow Definitions** (`WorkflowDef`) specify the complete blueprint of a workflow, including its tasks, control flow, timeouts, and validation rules. **Task Definitions** (`TaskDef`) specify the characteristics of reusable task types, including retry policies and rate limits. **Workflow Tasks** (`WorkflowTask`) specify how individual tasks are configured within a workflow definition, including their inputs, type-specific parameters, and nesting for control flow constructs.

For information about runtime execution models (the instantiated workflows and tasks), see [Task and Workflow Runtime Models](#3.1). For information about how definitions are managed and validated, see [Metadata Management](#2.4).

---

## Definition Model Overview

The definition models form a hierarchical structure where `WorkflowDef` contains multiple `WorkflowTask` instances, each of which may reference a `TaskDef` and contain nested tasks for control flow constructs.

### Natural Language to Code Entity Mapping
The following diagram maps high-level orchestration concepts to their specific class implementations within the `com.netflix.conductor.common.metadata` packages.

Title: Definition Model Entity Mapping
```mermaid
graph TB
    subgraph "Natural Language Space"
        WFB["Workflow Blueprint"]
        TCF["Task Configuration"]
        RTT["Reusable Task Type"]
        VAL["Validation Rules"]
    end

    subgraph "Code Entity Space"
        WFB --- WorkflowDef["WorkflowDef (WorkflowDef.java)"]
        TCF --- WorkflowTask["WorkflowTask (WorkflowTask.java)"]
        RTT --- TaskDef["TaskDef (TaskDef.java)"]
        VAL --- Constraint["Constraint (WorkflowTaskTypeConstraint.java)"]
    end

    WorkflowDef -->|"tasks: List<WorkflowTask>"| WorkflowTask
    WorkflowTask -->|"taskDefinition: TaskDef"| TaskDef
    WorkflowTask -->|"subWorkflowParam"| SubWorkflowParams["SubWorkflowParams (SubWorkflowParams.java)"]
```
**Sources**: [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java:36-55](), [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java:40-141](), [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskDef.java:37-147]()

---

## WorkflowDef Structure

`WorkflowDef` represents the complete definition of a workflow and is stored in the metadata layer via `MetadataDAO`. It extends `Auditable` to track creation and update timestamps.

### Core Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | `String` | Yes | Unique workflow name, validated by `@ValidNameConstraint` [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java:41-44]() |
| `version` | `int` | Yes | Version number, defaults to 1 [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java:50]() |
| `description` | `String` | No | Human-readable description [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java:47]() |
| `tasks` | `List<WorkflowTask>` | Yes | Ordered list of tasks in the workflow [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java:55]() |
| `schemaVersion` | `int` | Yes | Must be 2 (enforced by `@Min` and `@Max` annotations) [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java:67-69]() |

### Input/Output Configuration

| Field | Type | Description |
|-------|------|-------------|
| `inputParameters` | `List<String>` | Names of expected input parameters [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java:58]() |
| `inputTemplate` | `Map<String, Object>` | Default input values or expressions [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java:93]() |
| `outputParameters` | `Map<String, Object>` | Output mapping expressions [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java:61]() |
| `variables` | `Map<String, Object>` | Global workflow variables accessible to all tasks [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java:90]() |
| `inputSchema` | `SchemaDef` | Optional JSON schema for input validation [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java:105]() |

### Timeout and Failure Handling

| Field | Type | Description |
|-------|------|-------------|
| `timeoutSeconds` | `long` | Time after which workflow is considered timed out [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java:87]() |
| `timeoutPolicy` | `TimeoutPolicy` | `TIME_OUT_WF` or `ALERT_ONLY` [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java:83]() |
| `failureWorkflow` | `String` | Name of workflow to trigger on failure [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java:64]() |
| `restartable` | `boolean` | Whether workflow can be restarted after completion [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java:73]() |

**Sources**: [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java:36-121](), [grpc/src/main/proto/model/workflowdef.proto:14-43]()

---

## WorkflowTask Structure

`WorkflowTask` defines how a task is configured within a workflow. Unlike `TaskDef` (which defines a reusable task type), `WorkflowTask` represents a specific instance of a task within a workflow's task graph.

### Core Configuration

| Field | Type | Description |
|-------|------|-------------|
| `name` | `String` | Task name referencing a `TaskDef` [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java:44]() |
| `taskReferenceName` | `String` | Unique reference name within workflow [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java:48]() |
| `type` | `String` | Task type (SIMPLE, HTTP, etc.), defaults to SIMPLE [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java:57]() |
| `inputParameters` | `Map<String, Object>` | Input mapping expressions [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java:54]() |
| `optional` | `boolean` | If true, workflow continues even if task fails [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java:121]() |
| `startDelay` | `int` | Seconds to wait before starting task [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java:108]() |
| `asyncComplete` | `boolean` | If true, task requires external completion signal [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java:133]() |

**Sources**: [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java:40-187](), [grpc/src/main/proto/model/workflowtask.proto:13-55]()

---

## Task Type-Specific Configuration

The `WorkflowTask` class includes fields that are only relevant for specific system task types or operators.

Title: Task Type Configuration Mapping
```mermaid
graph TD
    subgraph "com.netflix.conductor.common.metadata.workflow.WorkflowTask"
        WT["WorkflowTask Object"]
        WT -->|"type: DECISION"| DEC["decisionCases & evaluatorType"]
        WT -->|"type: DO_WHILE"| DW["loopCondition & loopOver"]
        WT -->|"type: FORK_JOIN"| FJ["forkTasks & joinOn"]
        WT -->|"type: SUB_WORKFLOW"| SW["subWorkflowParam"]
    end

    DEC --- CaseVal["evaluatorType: 'javascript' | 'value-param'"]
    DW --- LoopCond["loopCondition: JSONPath/Script"]
    SW --- SubParams["SubWorkflowParams (name, version)"]
```

### Specialized Configuration Fields

| Task Type | Field | Description |
|-----------|-------|-------------|
| **DECISION** | `decisionCases` | Map of case values to task lists [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java:90]() |
| **DECISION** | `evaluatorType` | Type of evaluator (e.g., `javascript`, `graaljs`) [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java:148]() |
| **DO_WHILE** | `loopCondition` | Script expression for loop termination [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java:136]() |
| **DO_WHILE** | `loopOver` | Tasks to execute inside the loop [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java:139]() |
| **SUB_WORKFLOW** | `subWorkflowParam` | Parameters for the child workflow [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java:112]() |
| **EVENT** | `sink` | Sink name for the event [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java:118]() |
| **JOIN** | `joinOn` | List of task reference names to join on [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java:115]() |
| **INLINE** | `expression` | The script to evaluate [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java:151]() |

**Sources**: [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java:88-164](), [grpc/src/main/proto/model/workflowtask.proto:25-54]()

---

## Script Evaluation in Definitions

Certain task types (like `INLINE` or `DECISION` with `javascript` evaluator) execute scripts defined in the metadata. Conductor uses GraalVM for high-performance script evaluation.

### ScriptEvaluator Configuration
The `ScriptEvaluator` manages a pool of GraalVM contexts to execute scripts safely and efficiently.

| Feature | Code Entity | Role |
|---------|-------------|------|
| **Engine** | `ENGINE` | Shared GraalVM Engine across contexts [core/src/main/java/com/netflix/conductor/core/events/ScriptEvaluator.java:55]() |
| **Context Pool** | `contextPool` | Queue of reusable `ScriptExecutionContext` objects [core/src/main/java/com/netflix/conductor/core/events/ScriptEvaluator.java:45]() |
| **Source Cache** | `SOURCE_CACHE` | Cache of compiled JS Sources to avoid re-parsing [core/src/main/java/com/netflix/conductor/core/events/ScriptEvaluator.java:85]() |

**Sources**: [core/src/main/java/com/netflix/conductor/core/events/ScriptEvaluator.java:28-154](), [core/src/main/java/com/netflix/conductor/core/execution/tasks/Inline.java:25-45]()

---

## Validation Constraints

Conductor uses custom validators to ensure definitions are semantically correct before they are stored.

### Workflow and Task Reference Validation
The `TaskReferenceNameUniqueConstraint` ensures that all tasks within a workflow have unique reference names.

| Validator Class | Role |
|-----------------|------|
| `TaskReferenceNameUniqueValidator` | Checks `taskReferenceName` uniqueness across the task list [common/src/main/java/com/netflix/conductor/common/constraints/TaskReferenceNameUniqueConstraint.java:35-36]() |
| `WorkflowTaskValidator` | Validates required fields based on `TaskType` (e.g., `sink` for `EVENT` tasks) [core/src/main/java/com/netflix/conductor/validations/WorkflowTaskTypeConstraint.java:71-119]() |

### Validation Logic for Specific Types
The `WorkflowTaskValidator` implements specific logic for different task types in `isValid` [core/src/main/java/com/netflix/conductor/validations/WorkflowTaskTypeConstraint.java:71-119]():

*   **EVENT**: Requires `sink` field [core/src/main/java/com/netflix/conductor/validations/WorkflowTaskTypeConstraint.java:125-134]().
*   **DECISION**: Requires `caseValueParam` or `caseExpression`, and `decisionCases` [core/src/main/java/com/netflix/conductor/validations/WorkflowTaskTypeConstraint.java:141-160]().
*   **DYNAMIC**: Requires `dynamicTaskNameParam` [core/src/main/java/com/netflix/conductor/validations/WorkflowTaskTypeConstraint.java:87-89]().
*   **DO_WHILE**: Requires `loopCondition` and `loopOver` [core/src/main/java/com/netflix/conductor/validations/WorkflowTaskTypeConstraint.java:105-107]().
*   **WAIT**: Validates input parameters like `duration` or `until` [core/src/main/java/com/netflix/conductor/validations/WorkflowTaskTypeConstraint.java:114-116]().

**Sources**: [core/src/main/java/com/netflix/conductor/validations/WorkflowTaskTypeConstraint.java:50-165](), [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java:35-36]()

---

## Serialization and Mapping

The system uses `AbstractProtoMapper` to convert between Java domain models and Protobuf messages for gRPC transport and persistence.

### Mapping Logic
The mapper handles bidirectional conversion for all metadata types:
*   **WorkflowDef**: Maps fields like `failure_workflow`, `timeout_policy`, and the `tasks` list [grpc/src/main/proto/model/workflowdef.proto:14-43]().
*   **WorkflowTask**: Maps nested structures including `decision_cases` and `loop_over` [grpc/src/main/proto/model/workflowtask.proto:13-55]().
*   **CacheConfig**: Maps `key` and `ttlInSecond` [grpc/src/main/java/com/netflix/conductor/grpc/AbstractProtoMapper.java:68-82]().

**Sources**: [grpc/src/main/java/com/netflix/conductor/grpc/AbstractProtoMapper.java:1-131](), [grpc/src/main/proto/model/workflowdef.proto:1-43](), [grpc/src/main/proto/model/workflowtask.proto:1-55]()

---

# Page: Persistence Layer

# Persistence Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/config/CassandraConfiguration.java](cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/config/CassandraConfiguration.java)
- [cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/dao/CassandraExecutionDAO.java](cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/dao/CassandraExecutionDAO.java)
- [cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/util/Statements.java](cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/util/Statements.java)
- [cassandra-persistence/src/test/groovy/com/netflix/conductor/cassandra/dao/CassandraEventHandlerDAOSpec.groovy](cassandra-persistence/src/test/groovy/com/netflix/conductor/cassandra/dao/CassandraEventHandlerDAOSpec.groovy)
- [cassandra-persistence/src/test/groovy/com/netflix/conductor/cassandra/dao/CassandraExecutionDAOSpec.groovy](cassandra-persistence/src/test/groovy/com/netflix/conductor/cassandra/dao/CassandraExecutionDAOSpec.groovy)
- [common/src/main/java/com/netflix/conductor/common/run/ExternalStorageLocation.java](common/src/main/java/com/netflix/conductor/common/run/ExternalStorageLocation.java)
- [common/src/main/java/com/netflix/conductor/common/utils/ExternalPayloadStorage.java](common/src/main/java/com/netflix/conductor/common/utils/ExternalPayloadStorage.java)
- [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java](core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java)
- [core/src/main/java/com/netflix/conductor/core/events/queue/DefaultEventQueueProcessor.java](core/src/main/java/com/netflix/conductor/core/events/queue/DefaultEventQueueProcessor.java)
- [core/src/main/java/com/netflix/conductor/core/utils/ExternalPayloadStorageUtils.java](core/src/main/java/com/netflix/conductor/core/utils/ExternalPayloadStorageUtils.java)
- [core/src/main/java/com/netflix/conductor/dao/QueueDAO.java](core/src/main/java/com/netflix/conductor/dao/QueueDAO.java)
- [core/src/main/java/com/netflix/conductor/model/TaskModel.java](core/src/main/java/com/netflix/conductor/model/TaskModel.java)
- [core/src/main/java/com/netflix/conductor/model/WorkflowModel.java](core/src/main/java/com/netflix/conductor/model/WorkflowModel.java)
- [core/src/test/groovy/com/netflix/conductor/model/TaskModelSpec.groovy](core/src/test/groovy/com/netflix/conductor/model/TaskModelSpec.groovy)
- [core/src/test/groovy/com/netflix/conductor/model/WorkflowModelSpec.groovy](core/src/test/groovy/com/netflix/conductor/model/WorkflowModelSpec.groovy)
- [core/src/test/java/com/netflix/conductor/core/dal/ExecutionDAOFacadeTest.java](core/src/test/java/com/netflix/conductor/core/dal/ExecutionDAOFacadeTest.java)
- [core/src/test/java/com/netflix/conductor/core/utils/ExternalPayloadStorageUtilsTest.java](core/src/test/java/com/netflix/conductor/core/utils/ExternalPayloadStorageUtilsTest.java)
- [e2e/src/test/java/io/conductor/e2e/task/ConcurrentExecLimitTests.java](e2e/src/test/java/io/conductor/e2e/task/ConcurrentExecLimitTests.java)
- [mysql-persistence/src/main/java/com/netflix/conductor/mysql/config/MySQLConfiguration.java](mysql-persistence/src/main/java/com/netflix/conductor/mysql/config/MySQLConfiguration.java)
- [mysql-persistence/src/main/java/com/netflix/conductor/mysql/dao/MySQLExecutionDAO.java](mysql-persistence/src/main/java/com/netflix/conductor/mysql/dao/MySQLExecutionDAO.java)
- [mysql-persistence/src/main/java/com/netflix/conductor/mysql/dao/MySQLQueueDAO.java](mysql-persistence/src/main/java/com/netflix/conductor/mysql/dao/MySQLQueueDAO.java)
- [postgres-persistence/src/main/java/com/netflix/conductor/postgres/config/PostgresConfiguration.java](postgres-persistence/src/main/java/com/netflix/conductor/postgres/config/PostgresConfiguration.java)
- [postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresExecutionDAO.java](postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresExecutionDAO.java)
- [postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresQueueDAO.java](postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresQueueDAO.java)
- [redis-persistence/src/main/java/com/netflix/conductor/redis/dao/RedisExecutionDAO.java](redis-persistence/src/main/java/com/netflix/conductor/redis/dao/RedisExecutionDAO.java)
- [redis-persistence/src/main/java/io/orkes/conductor/mq/dao/BaseRedisQueueDAO.java](redis-persistence/src/main/java/io/orkes/conductor/mq/dao/BaseRedisQueueDAO.java)
- [redis-persistence/src/test/java/com/netflix/conductor/redis/dao/RedisExecutionDAOTest.java](redis-persistence/src/test/java/com/netflix/conductor/redis/dao/RedisExecutionDAOTest.java)

</details>



## Purpose and Scope

The Persistence Layer provides a unified abstraction for storing and retrieving workflow execution data, task state, metadata definitions, and queue messages. This layer implements the Data Access Object (DAO) pattern to decouple Conductor's core execution logic from specific storage backends, enabling support for multiple database systems including Redis, PostgreSQL, MySQL, Cassandra, Elasticsearch, and OpenSearch.

This document covers the DAO interfaces, the `ExecutionDAOFacade` pattern, and the pluggable storage strategy.

*   For deep technical details on the interfaces, see [Data Access Layer](#4.1).
*   For details on available database backends, see [Backend Implementations](#4.2).
*   For information on search and log indexing, see [Search and Indexing](#4.3).

**Sources:** [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java:57-60](), [core/src/main/java/com/netflix/conductor/dao/QueueDAO.java:21-22]()

## Architecture Overview

The Persistence Layer is organized around several primary DAO interfaces. The `ExecutionDAOFacade` acts as a coordination layer, unifying access to execution state, rate limiting, and indexing operations.

### System Entity Mapping
The following diagram bridges the high-level persistence concepts to the specific code entities that implement them.

```mermaid
graph TB
    subgraph "Core Engine"
        WorkflowExecutor["WorkflowExecutor"]
    end
    
    subgraph "Facade Layer"
        ExecutionDAOFacade["ExecutionDAOFacade"]
    end
    
    subgraph "DAO Interfaces"
        ExecutionDAO["ExecutionDAO"]
        IndexDAO["IndexDAO"]
        QueueDAO["QueueDAO"]
        PollDataDAO["PollDataDAO"]
        RateLimitingDAO["RateLimitingDAO"]
    end
    
    subgraph "Backend Implementations"
        PostgresExecutionDAO["PostgresExecutionDAO"]
        RedisExecutionDAO["RedisExecutionDAO"]
        CassandraExecutionDAO["CassandraExecutionDAO"]
        PostgresQueueDAO["PostgresQueueDAO"]
    end
    
    WorkflowExecutor --> ExecutionDAOFacade
    
    ExecutionDAOFacade --> ExecutionDAO
    ExecutionDAOFacade --> IndexDAO
    ExecutionDAOFacade --> QueueDAO
    ExecutionDAOFacade --> PollDataDAO
    ExecutionDAOFacade --> RateLimitingDAO
    
    ExecutionDAO --- PostgresExecutionDAO
    ExecutionDAO --- RedisExecutionDAO
    ExecutionDAO --- CassandraExecutionDAO
    QueueDAO --- PostgresQueueDAO
```

**Sources:** [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java:70-79](), [postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresExecutionDAO.java:48-49](), [redis-persistence/src/main/java/com/netflix/conductor/redis/dao/RedisExecutionDAO.java:45-46](), [cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/dao/CassandraExecutionDAO.java:46-47]()

## ExecutionDAOFacade

The `ExecutionDAOFacade` is a critical component that manages the "dual-write" and "dual-read" logic between the primary execution storage and the indexing engine. It ensures that when a workflow or task is updated, the search index is also kept in sync.

### Dual-Write Pattern
When updating a workflow, the facade writes to the `ExecutionDAO` (the source of truth) and then triggers an update to the `IndexDAO`. This indexing can be configured to happen asynchronously using a `ScheduledThreadPoolExecutor` to minimize latency on the execution path.

[core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java:101-112]()

### Dual-Read Strategy
The facade provides a fallback mechanism during retrieval. In `getWorkflowModel`, if a workflow is not found in the primary `ExecutionDAO`, the facade attempts to fetch it from the `IndexDAO`. This is often used to retrieve archived workflows that have been purged from the primary store.

[core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java:153-160]()

**Sources:** [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java:63-134](), [core/src/test/java/com/netflix/conductor/core/dal/ExecutionDAOFacadeTest.java:98-112]()

## External Payload Storage

Conductor handles large JSON payloads by externalizing them when they exceed configured thresholds. This prevents the primary database from becoming bloated with large blobs.

*   **Thresholds:** Configured via `ConductorProperties` for task/workflow inputs and outputs. [core/src/main/java/com/netflix/conductor/core/utils/ExternalPayloadStorageUtils.java:99-123]()
*   **Verification:** The `ExternalPayloadStorageUtils` class checks payload sizes and uploads them to external storage (like S3) if they exceed the limit. [core/src/main/java/com/netflix/conductor/core/utils/ExternalPayloadStorageUtils.java:91-131]()
*   **Transparent Retrieval:** When `ExecutionDAOFacade` fetches a workflow or task, it automatically calls `populateWorkflowAndTaskPayloadData` to check for `externalInputPayloadStoragePath` and download the payload if necessary. [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java:136-139]()

### Large Payload Flow
The following sequence shows how `ExternalPayloadStorageUtils` interacts with the `ExternalPayloadStorage` interface.

```mermaid
sequenceDiagram
    participant Facade as "ExecutionDAOFacade"
    participant ExtUtil as "ExternalPayloadStorageUtils"
    participant S3 as "ExternalPayloadStorage (S3/GCS)"

    Facade->>ExtUtil: verifyAndUpload(entity, payloadType)
    ExtUtil->>ExtUtil: Check threshold (properties)
    ExtUtil->>S3: upload(path, inputStream, size)
    S3-->>ExtUtil: Storage Location
    ExtUtil-->>Facade: Update entity with external path
```

**Sources:** [core/src/main/java/com/netflix/conductor/core/utils/ExternalPayloadStorageUtils.java:43-91](), [common/src/main/java/com/netflix/conductor/common/utils/ExternalPayloadStorage.java:29-30]()

## Key Persistence Components

| Component | Interface/Class | Responsibility |
| :--- | :--- | :--- |
| **Execution State** | `ExecutionDAO` | Stores the runtime state of `WorkflowModel` and `TaskModel`. [core/src/main/java/com/netflix/conductor/dao/ExecutionDAO.java]() |
| **Search Index** | `IndexDAO` | Provides high-performance search across workflow summaries and task logs. [core/src/main/java/com/netflix/conductor/dao/IndexDAO.java]() |
| **Queuing** | `QueueDAO` | Manages the internal queues used for task scheduling and worker polling. [core/src/main/java/com/netflix/conductor/dao/QueueDAO.java:22]() |
| **Facade** | `ExecutionDAOFacade` | Orchestrates operations across multiple DAOs and handles payload externalization. [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java:63]() |
| **Payload Management** | `ExternalPayloadStorage` | Interface for offloading large JSON data to external object stores. [common/src/main/java/com/netflix/conductor/common/utils/ExternalPayloadStorage.java:29]() |

**Sources:** [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java:70-79](), [core/src/main/java/com/netflix/conductor/dao/QueueDAO.java:22]()

## Related Pages
- [Data Access Layer](#4.1) — Detailed documentation of the DAO interfaces (ExecutionDAO, MetadataDAO, QueueDAO).
- [Backend Implementations](#4.2) — Specific details on Redis, Postgres, MySQL, Cassandra, and SQLite.
- [Search and Indexing](#4.3) — How IndexDAO, Elasticsearch, and OpenSearch are utilized for searching.
- [Data Models](#3) — Understanding the `WorkflowModel` and `TaskModel` objects being persisted.

---

# Page: Data Access Layer

# Data Access Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/Task.java](common/src/main/java/com/netflix/conductor/common/metadata/tasks/Task.java)
- [common/src/main/java/com/netflix/conductor/common/run/ExternalStorageLocation.java](common/src/main/java/com/netflix/conductor/common/run/ExternalStorageLocation.java)
- [common/src/main/java/com/netflix/conductor/common/utils/ExternalPayloadStorage.java](common/src/main/java/com/netflix/conductor/common/utils/ExternalPayloadStorage.java)
- [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java](core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java)
- [core/src/main/java/com/netflix/conductor/core/events/queue/DefaultEventQueueProcessor.java](core/src/main/java/com/netflix/conductor/core/events/queue/DefaultEventQueueProcessor.java)
- [core/src/main/java/com/netflix/conductor/core/execution/DeciderService.java](core/src/main/java/com/netflix/conductor/core/execution/DeciderService.java)
- [core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutor.java](core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutor.java)
- [core/src/main/java/com/netflix/conductor/core/utils/ExternalPayloadStorageUtils.java](core/src/main/java/com/netflix/conductor/core/utils/ExternalPayloadStorageUtils.java)
- [core/src/main/java/com/netflix/conductor/dao/ExecutionDAO.java](core/src/main/java/com/netflix/conductor/dao/ExecutionDAO.java)
- [core/src/main/java/com/netflix/conductor/dao/IndexDAO.java](core/src/main/java/com/netflix/conductor/dao/IndexDAO.java)
- [core/src/main/java/com/netflix/conductor/dao/MetadataDAO.java](core/src/main/java/com/netflix/conductor/dao/MetadataDAO.java)
- [core/src/main/java/com/netflix/conductor/model/TaskModel.java](core/src/main/java/com/netflix/conductor/model/TaskModel.java)
- [core/src/main/java/com/netflix/conductor/model/WorkflowModel.java](core/src/main/java/com/netflix/conductor/model/WorkflowModel.java)
- [core/src/main/java/com/netflix/conductor/service/ExecutionService.java](core/src/main/java/com/netflix/conductor/service/ExecutionService.java)
- [core/src/main/java/com/netflix/conductor/service/MetadataService.java](core/src/main/java/com/netflix/conductor/service/MetadataService.java)
- [core/src/main/java/com/netflix/conductor/service/MetadataServiceImpl.java](core/src/main/java/com/netflix/conductor/service/MetadataServiceImpl.java)
- [core/src/test/groovy/com/netflix/conductor/model/TaskModelSpec.groovy](core/src/test/groovy/com/netflix/conductor/model/TaskModelSpec.groovy)
- [core/src/test/groovy/com/netflix/conductor/model/WorkflowModelSpec.groovy](core/src/test/groovy/com/netflix/conductor/model/WorkflowModelSpec.groovy)
- [core/src/test/java/com/netflix/conductor/core/dal/ExecutionDAOFacadeTest.java](core/src/test/java/com/netflix/conductor/core/dal/ExecutionDAOFacadeTest.java)
- [core/src/test/java/com/netflix/conductor/core/execution/TestDeciderOutcomes.java](core/src/test/java/com/netflix/conductor/core/execution/TestDeciderOutcomes.java)
- [core/src/test/java/com/netflix/conductor/core/execution/TestDeciderService.java](core/src/test/java/com/netflix/conductor/core/execution/TestDeciderService.java)
- [core/src/test/java/com/netflix/conductor/core/execution/TestWorkflowExecutor.java](core/src/test/java/com/netflix/conductor/core/execution/TestWorkflowExecutor.java)
- [core/src/test/java/com/netflix/conductor/core/utils/ExternalPayloadStorageUtilsTest.java](core/src/test/java/com/netflix/conductor/core/utils/ExternalPayloadStorageUtilsTest.java)
- [core/src/test/java/com/netflix/conductor/dao/ExecutionDAOTest.java](core/src/test/java/com/netflix/conductor/dao/ExecutionDAOTest.java)
- [core/src/test/java/com/netflix/conductor/service/MetadataServiceTest.java](core/src/test/java/com/netflix/conductor/service/MetadataServiceTest.java)
- [postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresMetadataDAO.java](postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresMetadataDAO.java)
- [postgres-persistence/src/test/java/com/netflix/conductor/postgres/dao/PostgresMetadataDAOTest.java](postgres-persistence/src/test/java/com/netflix/conductor/postgres/dao/PostgresMetadataDAOTest.java)
- [rest/src/main/java/com/netflix/conductor/rest/controllers/MetadataResource.java](rest/src/main/java/com/netflix/conductor/rest/controllers/MetadataResource.java)
- [rest/src/test/java/com/netflix/conductor/rest/controllers/MetadataResourceTest.java](rest/src/test/java/com/netflix/conductor/rest/controllers/MetadataResourceTest.java)
- [ui/src/data/workflow.js](ui/src/data/workflow.js)

</details>



## Purpose and Scope

The Data Access Layer provides a set of interface abstractions that separate the Conductor core engine from specific persistence implementations. This layer defines contracts for storing and retrieving workflow execution state, task data, search indices, and task queues. By abstracting persistence operations behind these interfaces, Conductor supports multiple backend implementations (Redis, PostgreSQL, MySQL, Cassandra, Elasticsearch, etc.) without modifying core business logic.

This page documents the DAO interface contracts and their responsibilities. For information about specific backend implementations and their configuration, see [Backend Implementations](#4.2). For details on how services interact with these DAOs, see [Execution Service and Data Access](#2.3).

**Sources:** [core/src/main/java/com/netflix/conductor/dao/ExecutionDAO.java:1-217](), [core/src/main/java/com/netflix/conductor/dao/IndexDAO.java:1-250](), [core/src/main/java/com/netflix/conductor/dao/QueueDAO.java:1-172]()

---

## DAO Interface Architecture

The persistence layer is organized around four primary DAO interfaces, each responsible for a distinct aspect of data management. The `ExecutionDAOFacade` provides a unified access point that combines multiple DAOs for simplified service layer interaction.

### Core DAO Interfaces

The following diagram maps high-level system components to their corresponding code entities within the Data Access Layer.

**Code Entity Mapping**
```mermaid
graph TB
    subgraph "Service Layer"
        ES["ExecutionService"]
        WE["WorkflowExecutor"]
        MS["MetadataService"]
    end
    
    subgraph "Facade Layer"
        FACADE["ExecutionDAOFacade<br/>(com.netflix.conductor.core.dal)"]
    end
    
    subgraph "DAO Interface Layer (com.netflix.conductor.dao)"
        EXEC["ExecutionDAO<br/>Workflow & Task State"]
        INDEX["IndexDAO<br/>Search & Indexing"]
        QUEUE["QueueDAO<br/>Task Queues"]
        META["MetadataDAO<br/>Definitions"]
    end
    
    subgraph "Implementation Layer"
        EXEC_IMPL["RedisExecutionDAO<br/>PostgresExecutionDAO<br/>MySQLExecutionDAO"]
        INDEX_IMPL["ElasticSearch7DAO<br/>OpenSearchDAO"]
        QUEUE_IMPL["DynoQueueDAO"]
        META_IMPL["MetadataDAO Impls"]
    end
    
    ES --> FACADE
    ES --> QUEUE
    WE --> FACADE
    MS --> META
    
    FACADE -- "delegates to" --> EXEC
    FACADE -- "delegates to" --> INDEX
    
    EXEC --> EXEC_IMPL
    INDEX --> INDEX_IMPL
    QUEUE --> QUEUE_IMPL
    META --> META_IMPL
```

**Interface Responsibilities:**

| Interface | Primary Responsibility | Key Operations |
|-----------|----------------------|----------------|
| `ExecutionDAO` | Workflow and task state persistence | CRUD operations on workflows/tasks, state queries |
| `IndexDAO` | Search and query operations | Index workflows/tasks, search with filters |
| `QueueDAO` | Task queue management | Push/pop tasks, queue size, acknowledgments |
| `MetadataDAO` | Definition storage | Store/retrieve workflow/task definitions |

**Sources:** [core/src/main/java/com/netflix/conductor/service/ExecutionService.java:70-81](), [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java:70-76](), [core/src/main/java/com/netflix/conductor/dao/ExecutionDAO.java:13-20]()

---

## ExecutionDAO - Workflow and Task State Management

The `ExecutionDAO` interface manages the primary execution state for workflows and tasks. It handles create, read, update, and delete operations, along with specialized queries for workflow execution tracking.

### Key Methods

```mermaid
graph LR
    subgraph "ExecutionDAO Interface"
        WF_OPS["Workflow Operations<br/>createWorkflow()<br/>updateWorkflow()<br/>getWorkflow()<br/>removeWorkflow()"]
        TASK_OPS["Task Operations<br/>createTasks()<br/>updateTask()<br/>getTask()<br/>removeTask()"]
        QUERY_OPS["Query Operations<br/>getRunningWorkflowIds()<br/>getPendingWorkflowsByType()<br/>getTasksForWorkflow()<br/>getPendingTasksForTaskType()"]
        EVENT_OPS["Event Operations<br/>addEventExecution()<br/>updateEventExecution()<br/>removeEventExecution()"]
    end
```

### Workflow Operations

**Create and Update:**
- `createWorkflow(WorkflowModel)` - Creates a new workflow instance [core/src/main/java/com/netflix/conductor/dao/ExecutionDAO.java:105]()
- `updateWorkflow(WorkflowModel)` - Updates an existing workflow's state [core/src/main/java/com/netflix/conductor/dao/ExecutionDAO.java:111]()
- `removeWorkflow(String workflowId)` - Deletes a workflow from storage [core/src/main/java/com/netflix/conductor/dao/ExecutionDAO.java:117]()
- `removeWorkflowWithExpiry(String workflowId, int ttlSeconds)` - Deletes workflow with TTL [core/src/main/java/com/netflix/conductor/dao/ExecutionDAO.java:123-126]()

**Retrieval:**
- `getWorkflow(String workflowId)` - Retrieves workflow without tasks [core/src/main/java/com/netflix/conductor/dao/ExecutionDAO.java:138]()
- `getWorkflow(String workflowId, boolean includeTasks)` - Optionally includes tasks sorted by sequence number [core/src/main/java/com/netflix/conductor/dao/ExecutionDAO.java:144-147]()
- `getRunningWorkflowIds(String workflowName, int version)` - Returns IDs of running workflows for a given definition [core/src/main/java/com/netflix/conductor/dao/ExecutionDAO.java:150-153]()

**Sources:** [core/src/main/java/com/netflix/conductor/dao/ExecutionDAO.java:102-180]()

### Task Operations

**Create and Update:**
- `createTasks(List<TaskModel>)` - Creates multiple tasks atomically; returns only successfully created tasks [core/src/main/java/com/netflix/conductor/dao/ExecutionDAO.java:48]()
- `updateTask(TaskModel)` - Updates task state, output, status [core/src/main/java/com/netflix/conductor/dao/ExecutionDAO.java:53]()
- `removeTask(String taskId)` - Deletes a task [core/src/main/java/com/netflix/conductor/dao/ExecutionDAO.java:75]()

**Retrieval:**
- `getTask(String taskId)` - Retrieves single task by ID [core/src/main/java/com/netflix/conductor/dao/ExecutionDAO.java:81]()
- `getTasks(List<String> taskIds)` - Batch retrieves multiple tasks [core/src/main/java/com/netflix/conductor/dao/ExecutionDAO.java:87]()
- `getTasksForWorkflow(String workflowId)` - All tasks for a workflow [core/src/main/java/com/netflix/conductor/dao/ExecutionDAO.java:99]()

**Sources:** [core/src/main/java/com/netflix/conductor/dao/ExecutionDAO.java:25-100]()

---

## IndexDAO - Search and Indexing

The `IndexDAO` interface provides search and indexing capabilities for workflows and tasks. It maintains secondary indices optimized for querying, separate from the primary state storage in `ExecutionDAO`.

### Index Operations

```mermaid
graph TB
    subgraph "IndexDAO Interface"
        SETUP["setup()<br/>Initialize indices"]
        
        WF_INDEX["Workflow Indexing<br/>indexWorkflow()<br/>asyncIndexWorkflow()<br/>updateWorkflow()<br/>removeWorkflow()"]
        
        TASK_INDEX["Task Indexing<br/>indexTask()<br/>asyncIndexTask()<br/>updateTask()<br/>removeTask()"]
        
        SEARCH["Search Operations<br/>searchWorkflows()<br/>searchWorkflowSummary()<br/>searchTasks()<br/>searchTaskSummary()"]
        
        LOGS["Task Logs<br/>addTaskExecutionLogs()<br/>getTaskExecutionLogs()"]
    end
```

### Search Methods

All search methods support SQL-like queries with free-text search, pagination, and sorting.

- `searchWorkflows(String query, String freeText, int start, int count, List<String> sort)` - Returns `SearchResult<String>` with workflow IDs [core/src/main/java/com/netflix/conductor/dao/IndexDAO.java:65-67]()
- `searchWorkflowSummary(String query, String freeText, int start, int count, List<String> sort)` - Returns `SearchResult<WorkflowSummary>` with full summaries [core/src/main/java/com/netflix/conductor/dao/IndexDAO.java:76-78]()

**Sources:** [core/src/main/java/com/netflix/conductor/dao/IndexDAO.java:58-100]()

---

## QueueDAO - Task Queue Management

The `QueueDAO` interface manages task distribution queues. It provides operations for enqueueing tasks, polling for tasks by workers, acknowledgments, and queue management.

### Push Operations

Tasks are added to queues with optional priority and delay:

- `push(String queueName, String id, long offsetTimeInSecond)` - Pushes message with default priority [core/src/main/java/com/netflix/conductor/dao/QueueDAO.java:30]()
- `push(String queueName, String id, int priority, long offsetTimeInSecond)` - Pushes with priority (0-99) [core/src/main/java/com/netflix/conductor/dao/QueueDAO.java:36]()
- `pushIfNotExists(String queueName, String id, int priority, long offsetTimeInSecond)` - Conditional push; returns false if exists [core/src/main/java/com/netflix/conductor/dao/QueueDAO.java:56]()

**Sources:** [core/src/main/java/com/netflix/conductor/dao/QueueDAO.java:27-69]()

### Poll Operations

Workers poll queues to retrieve tasks for execution:

- `pop(String queueName, int count, int timeout)` - Pops up to `count` message IDs, blocks for `timeout` milliseconds [core/src/main/java/com/netflix/conductor/dao/QueueDAO.java:74]()
- `pollMessages(String queueName, int count, int timeout)` - Pops full `Message` objects [core/src/main/java/com/netflix/conductor/dao/QueueDAO.java:80]()

**Sources:** [core/src/main/java/com/netflix/conductor/dao/QueueDAO.java:71-86]()

---

## ExecutionDAOFacade - Unified Access Pattern

The `ExecutionDAOFacade` provides a unified interface that combines `ExecutionDAO` and `IndexDAO` operations. Services interact primarily with this facade rather than directly with individual DAOs.

### Facade Interaction Diagram

The following diagram illustrates how the `ExecutionDAOFacade` coordinates writes between the primary `ExecutionDAO` and the secondary `IndexDAO`.

**Dual-Write Flow**
```mermaid
sequenceDiagram
    participant WE as "WorkflowExecutor"
    participant FACADE as "ExecutionDAOFacade"
    participant EDAO as "ExecutionDAO (Postgres/Redis)"
    participant IDAO as "IndexDAO (Elasticsearch)"
    
    WE->>FACADE: createWorkflow(WorkflowModel)
    FACADE->>EDAO: createWorkflow(WorkflowModel)
    Note right of EDAO: Primary Source of Truth
    EDAO-->>FACADE: workflowId
    
    FACADE->>FACADE: createWorkflowSummary(WorkflowModel)
    FACADE->>IDAO: indexWorkflow(WorkflowSummary)
    Note right of IDAO: Search Index
    
    FACADE-->>WE: workflowId
```

**Facade Responsibilities:**

1. **Dual Persistence**: Automatically updates both primary storage (`ExecutionDAO`) and search indices (`IndexDAO`) [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java:200-201]()
2. **Delayed Indexing**: Can schedule indexing updates with a delay via `scheduledThreadPoolExecutor` [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java:101-112]()
3. **Payload Management**: Handles external storage of large payloads using `ExternalPayloadStorageUtils` [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java:138]()

**Sources:** [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java:63-112](), [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java:200-211]()

---

## MetadataDAO - Definition Management

The `MetadataDAO` manages the storage of task and workflow definitions. It is primarily used by the `MetadataService`.

### Key Operations

- `createWorkflowDef(WorkflowDef)` - Registers a new workflow definition [core/src/main/java/com/netflix/conductor/dao/MetadataDAO.java:55]()
- `getWorkflowDef(String name, int version)` - Retrieves a specific version of a workflow [core/src/main/java/com/netflix/conductor/dao/MetadataDAO.java:43]()
- `getLatestWorkflowDef(String name)` - Retrieves the latest version of a workflow [core/src/main/java/com/netflix/conductor/dao/MetadataDAO.java:49]()
- `createTaskDef(TaskDef)` - Registers a new task definition [core/src/main/java/com/netflix/conductor/dao/MetadataDAO.java:23]()

**Sources:** [core/src/main/java/com/netflix/conductor/dao/MetadataDAO.java:18-60](), [core/src/main/java/com/netflix/conductor/service/MetadataServiceImpl.java:40-58]()

---

## Summary Table

| Interface | Key Responsibility | Primary Users | Critical Methods |
|-----------|-------------------|---------------|------------------|
| `ExecutionDAO` | Workflow/task state CRUD | WorkflowExecutor, ExecutionService | `createWorkflow()`, `updateTask()`, `getWorkflow()` |
| `IndexDAO` | Search and query | ExecutionService via facade | `searchWorkflows()`, `indexWorkflow()` |
| `QueueDAO` | Task distribution | ExecutionService | `push()`, `pop()`, `ack()` |
| `MetadataDAO` | Definition storage | MetadataService | `createWorkflowDef()`, `getTaskDef()` |
| `ExecutionDAOFacade` | Unified access | ExecutionService, WorkflowExecutor | `createWorkflow()`, `updateTask()` |

**Sources:** [core/src/main/java/com/netflix/conductor/service/ExecutionService.java:70-91](), [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java:63-112]()

---

# Page: Backend Implementations

# Backend Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cassandra-persistence/build.gradle](cassandra-persistence/build.gradle)
- [cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/config/CassandraConfiguration.java](cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/config/CassandraConfiguration.java)
- [cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/config/cache/CacheableEventHandlerDAO.java](cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/config/cache/CacheableEventHandlerDAO.java)
- [cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/config/cache/CacheableMetadataDAO.java](cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/config/cache/CacheableMetadataDAO.java)
- [cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/config/cache/CachingConfig.java](cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/config/cache/CachingConfig.java)
- [cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/dao/CassandraEventHandlerDAO.java](cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/dao/CassandraEventHandlerDAO.java)
- [cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/dao/CassandraExecutionDAO.java](cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/dao/CassandraExecutionDAO.java)
- [cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/dao/CassandraMetadataDAO.java](cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/dao/CassandraMetadataDAO.java)
- [cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/util/Statements.java](cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/util/Statements.java)
- [cassandra-persistence/src/test/groovy/com/netflix/conductor/cassandra/dao/CassandraEventHandlerDAOSpec.groovy](cassandra-persistence/src/test/groovy/com/netflix/conductor/cassandra/dao/CassandraEventHandlerDAOSpec.groovy)
- [cassandra-persistence/src/test/groovy/com/netflix/conductor/cassandra/dao/CassandraExecutionDAOSpec.groovy](cassandra-persistence/src/test/groovy/com/netflix/conductor/cassandra/dao/CassandraExecutionDAOSpec.groovy)
- [cassandra-persistence/src/test/groovy/com/netflix/conductor/cassandra/dao/CassandraMetadataDAOSpec.groovy](cassandra-persistence/src/test/groovy/com/netflix/conductor/cassandra/dao/CassandraMetadataDAOSpec.groovy)
- [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDefSummary.java](common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDefSummary.java)
- [core/src/main/java/com/netflix/conductor/dao/QueueDAO.java](core/src/main/java/com/netflix/conductor/dao/QueueDAO.java)
- [e2e/src/test/java/io/conductor/e2e/task/ConcurrentExecLimitTests.java](e2e/src/test/java/io/conductor/e2e/task/ConcurrentExecLimitTests.java)
- [es6-persistence/build.gradle](es6-persistence/build.gradle)
- [mysql-persistence/build.gradle](mysql-persistence/build.gradle)
- [mysql-persistence/src/main/java/com/netflix/conductor/mysql/config/MySQLConfiguration.java](mysql-persistence/src/main/java/com/netflix/conductor/mysql/config/MySQLConfiguration.java)
- [mysql-persistence/src/main/java/com/netflix/conductor/mysql/dao/MySQLExecutionDAO.java](mysql-persistence/src/main/java/com/netflix/conductor/mysql/dao/MySQLExecutionDAO.java)
- [mysql-persistence/src/main/java/com/netflix/conductor/mysql/dao/MySQLQueueDAO.java](mysql-persistence/src/main/java/com/netflix/conductor/mysql/dao/MySQLQueueDAO.java)
- [mysql-persistence/src/main/resources/db/migration/V1__initial_schema.sql](mysql-persistence/src/main/resources/db/migration/V1__initial_schema.sql)
- [mysql-persistence/src/main/resources/db/migration/V2__queue_message_timestamps.sql](mysql-persistence/src/main/resources/db/migration/V2__queue_message_timestamps.sql)
- [mysql-persistence/src/main/resources/db/migration/V3__queue_add_priority.sql](mysql-persistence/src/main/resources/db/migration/V3__queue_add_priority.sql)
- [mysql-persistence/src/main/resources/db/migration/V4__1009_Fix_MySQLExecutionDAO_Index.sql](mysql-persistence/src/main/resources/db/migration/V4__1009_Fix_MySQLExecutionDAO_Index.sql)
- [mysql-persistence/src/main/resources/db/migration/V5__correlation_id_index.sql](mysql-persistence/src/main/resources/db/migration/V5__correlation_id_index.sql)
- [mysql-persistence/src/main/resources/db/migration/V6__new_qm_index_with_priority.sql](mysql-persistence/src/main/resources/db/migration/V6__new_qm_index_with_priority.sql)
- [mysql-persistence/src/main/resources/db/migration/V7__new_queue_message_pk.sql](mysql-persistence/src/main/resources/db/migration/V7__new_queue_message_pk.sql)
- [mysql-persistence/src/main/resources/db/migration/V8__update_pk.sql](mysql-persistence/src/main/resources/db/migration/V8__update_pk.sql)
- [mysql-persistence/src/test/java/com/netflix/conductor/mysql/dao/MySQLExecutionDAOTest.java](mysql-persistence/src/test/java/com/netflix/conductor/mysql/dao/MySQLExecutionDAOTest.java)
- [mysql-persistence/src/test/java/com/netflix/conductor/mysql/dao/MySQLMetadataDAOTest.java](mysql-persistence/src/test/java/com/netflix/conductor/mysql/dao/MySQLMetadataDAOTest.java)
- [mysql-persistence/src/test/java/com/netflix/conductor/mysql/dao/MySQLQueueDAOTest.java](mysql-persistence/src/test/java/com/netflix/conductor/mysql/dao/MySQLQueueDAOTest.java)
- [postgres-persistence/build.gradle](postgres-persistence/build.gradle)
- [postgres-persistence/src/main/java/com/netflix/conductor/postgres/config/PostgresConfiguration.java](postgres-persistence/src/main/java/com/netflix/conductor/postgres/config/PostgresConfiguration.java)
- [postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresExecutionDAO.java](postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresExecutionDAO.java)
- [postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresQueueDAO.java](postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresQueueDAO.java)
- [postgres-persistence/src/main/resources/db/migration_postgres/V1__initial_schema.sql](postgres-persistence/src/main/resources/db/migration_postgres/V1__initial_schema.sql)
- [postgres-persistence/src/main/resources/db/migration_postgres/V2__1009_Fix_PostgresExecutionDAO_Index.sql](postgres-persistence/src/main/resources/db/migration_postgres/V2__1009_Fix_PostgresExecutionDAO_Index.sql)
- [postgres-persistence/src/main/resources/db/migration_postgres/V3__correlation_id_index.sql](postgres-persistence/src/main/resources/db/migration_postgres/V3__correlation_id_index.sql)
- [postgres-persistence/src/main/resources/db/migration_postgres/V4__new_qm_index_with_priority.sql](postgres-persistence/src/main/resources/db/migration_postgres/V4__new_qm_index_with_priority.sql)
- [postgres-persistence/src/main/resources/db/migration_postgres/V5__new_queue_message_pk.sql](postgres-persistence/src/main/resources/db/migration_postgres/V5__new_queue_message_pk.sql)
- [postgres-persistence/src/main/resources/db/migration_postgres/V6__update_pk.sql](postgres-persistence/src/main/resources/db/migration_postgres/V6__update_pk.sql)
- [postgres-persistence/src/test/java/com/netflix/conductor/postgres/dao/PostgresExecutionDAOTest.java](postgres-persistence/src/test/java/com/netflix/conductor/postgres/dao/PostgresExecutionDAOTest.java)
- [postgres-persistence/src/test/java/com/netflix/conductor/postgres/dao/PostgresQueueDAOTest.java](postgres-persistence/src/test/java/com/netflix/conductor/postgres/dao/PostgresQueueDAOTest.java)
- [redis-configuration/src/main/java/com/netflix/conductor/redis/config/RedisProperties.java](redis-configuration/src/main/java/com/netflix/conductor/redis/config/RedisProperties.java)
- [redis-persistence/src/main/java/com/netflix/conductor/redis/dao/RedisExecutionDAO.java](redis-persistence/src/main/java/com/netflix/conductor/redis/dao/RedisExecutionDAO.java)
- [redis-persistence/src/main/java/com/netflix/conductor/redis/dao/RedisMetadataDAO.java](redis-persistence/src/main/java/com/netflix/conductor/redis/dao/RedisMetadataDAO.java)
- [redis-persistence/src/main/java/io/orkes/conductor/mq/dao/BaseRedisQueueDAO.java](redis-persistence/src/main/java/io/orkes/conductor/mq/dao/BaseRedisQueueDAO.java)
- [redis-persistence/src/test/java/com/netflix/conductor/redis/dao/RedisExecutionDAOTest.java](redis-persistence/src/test/java/com/netflix/conductor/redis/dao/RedisExecutionDAOTest.java)
- [redis-persistence/src/test/java/com/netflix/conductor/redis/dao/RedisMetadataDAOTest.java](redis-persistence/src/test/java/com/netflix/conductor/redis/dao/RedisMetadataDAOTest.java)
- [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/config/SqliteConfiguration.java](sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/config/SqliteConfiguration.java)
- [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/config/SqliteProperties.java](sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/config/SqliteProperties.java)
- [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/dao/SqliteBaseDAO.java](sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/dao/SqliteBaseDAO.java)
- [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/dao/SqliteExecutionDAO.java](sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/dao/SqliteExecutionDAO.java)
- [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/dao/SqliteIndexDAO.java](sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/dao/SqliteIndexDAO.java)
- [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/dao/SqlitePollDataDAO.java](sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/dao/SqlitePollDataDAO.java)
- [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/dao/SqliteQueueDAO.java](sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/dao/SqliteQueueDAO.java)
- [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/util/ExecuteFunction.java](sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/util/ExecuteFunction.java)
- [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/util/Query.java](sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/util/Query.java)
- [sqlite-persistence/src/test/java/com/netflix/conductor/sqlite/dao/SqliteExecutionDAOTest.java](sqlite-persistence/src/test/java/com/netflix/conductor/sqlite/dao/SqliteExecutionDAOTest.java)
- [sqlite-persistence/src/test/java/com/netflix/conductor/sqlite/dao/SqlitePollDataTest.java](sqlite-persistence/src/test/java/com/netflix/conductor/sqlite/dao/SqlitePollDataTest.java)
- [sqlite-persistence/src/test/java/com/netflix/conductor/sqlite/dao/SqliteQueueDAOTest.java](sqlite-persistence/src/test/java/com/netflix/conductor/sqlite/dao/SqliteQueueDAOTest.java)

</details>



This page documents the supported persistence and indexing backends available in Conductor. Conductor provides pluggable backend implementations for state storage, search indexing, and task queuing, allowing deployment flexibility based on infrastructure requirements.

For information about the DAO interfaces that these backends implement, see [Data Access Layer](#4.1). For details on how the service layer interacts with persistence, see [Workflow Execution Engine](#2.2).

## Architecture Overview

The following diagram shows how backend implementations connect to the DAO interfaces:

```mermaid
graph TB
    subgraph "DAO Interfaces"
        ExecutionDAO["ExecutionDAO<br/>(Workflow/Task State)"]
        MetadataDAO["MetadataDAO<br/>(Definitions)"]
        IndexDAO["IndexDAO<br/>(Search/Query)"]
        QueueDAO["QueueDAO<br/>(Task Queues)"]
    end
    
    subgraph "State Storage Implementations"
        RedisExec["RedisExecutionDAO<br/>conductor-redis-persistence"]
        PostgresExec["PostgresExecutionDAO<br/>conductor-postgres-persistence"]
        MySQLExec["MySQLExecutionDAO<br/>conductor-mysql-persistence"]
        CassandraExec["CassandraExecutionDAO<br/>conductor-cassandra-persistence"]
        SQLiteExec["SqliteExecutionDAO<br/>conductor-sqlite-persistence"]
    end
    
    subgraph "Indexing Implementations"
        ES7Index["ElasticSearch7DAO<br/>conductor-es7-persistence"]
        OSIndex["OpenSearchDAO<br/>conductor-os-persistence"]
        PostgresIndex["PostgresIndexDAO<br/>conductor-postgres-persistence"]
        SQLiteIndex["SqliteIndexDAO<br/>conductor-sqlite-persistence"]
    end
    
    subgraph "Queue Implementations"
        RedisQueue["RedisQueueDAO<br/>Redis-based queues"]
        PostgresQueue["PostgresQueueDAO<br/>Postgres-based queues"]
        MySQLQueue["MySQLQueueDAO<br/>MySQL-based queues"]
        SQLiteQueue["SqliteQueueDAO<br/>SQLite-based queues"]
    end
    
    ExecutionDAO -.implemented by.-> RedisExec
    ExecutionDAO -.implemented by.-> PostgresExec
    ExecutionDAO -.implemented by.-> MySQLExec
    ExecutionDAO -.implemented by.-> CassandraExec
    ExecutionDAO -.implemented by.-> SQLiteExec
    
    MetadataDAO -.implemented by.-> RedisExec
    MetadataDAO -.implemented by.-> PostgresExec
    MetadataDAO -.implemented by.-> MySQLExec
    MetadataDAO -.implemented by.-> CassandraExec
    MetadataDAO -.implemented by.-> SQLiteExec
    
    IndexDAO -.implemented by.-> ES7Index
    IndexDAO -.implemented by.-> OSIndex
    IndexDAO -.implemented by.-> PostgresIndex
    IndexDAO -.implemented by.-> SQLiteIndex
    
    QueueDAO -.implemented by.-> RedisQueue
    QueueDAO -.implemented by.-> PostgresQueue
    QueueDAO -.implemented by.-> MySQLQueue
    QueueDAO -.implemented by.-> SQLiteQueue
```

**Sources:** [redis-persistence/src/main/java/com/netflix/conductor/redis/dao/RedisExecutionDAO.java:45-47](), [postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresExecutionDAO.java:48-49](), [cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/dao/CassandraExecutionDAO.java:46-47](), [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/config/SqliteConfiguration.java:141-171](), [postgres-persistence/src/main/java/com/netflix/conductor/postgres/config/PostgresConfiguration.java:121-129]()

## State Storage Backends

State storage backends implement `ExecutionDAO` and `MetadataDAO` interfaces to persist workflow execution state, task state, and workflow/task definitions.

### Redis (Default)

Redis provides fast in-memory storage. The implementation uses a `JedisProxy` [redis-persistence/src/main/java/com/netflix/conductor/redis/dao/RedisExecutionDAO.java:37]() to interact with Redis.

**Implementation Details:**
The `RedisExecutionDAO` [redis-persistence/src/main/java/com/netflix/conductor/redis/dao/RedisExecutionDAO.java]() manages data using specific key families:
- `TASK` [redis-persistence/src/main/java/com/netflix/conductor/redis/dao/RedisExecutionDAO.java:57](): Stores task details.
- `WORKFLOW` [redis-persistence/src/main/java/com/netflix/conductor/redis/dao/RedisExecutionDAO.java:58](): Stores workflow details.
- `SCHEDULED_TASKS` [redis-persistence/src/main/java/com/netflix/conductor/redis/dao/RedisExecutionDAO.java:56](): Tracks tasks scheduled for execution.

The `RedisMetadataDAO` [redis-persistence/src/main/java/com/netflix/conductor/redis/dao/RedisMetadataDAO.java]() uses a `ScheduledExecutorService` named `redis-metadata-cache-refresh` [redis-persistence/src/main/java/com/netflix/conductor/redis/dao/RedisMetadataDAO.java:65-66]() to periodically refresh `taskDefCache` [redis-persistence/src/main/java/com/netflix/conductor/redis/dao/RedisMetadataDAO.java:62]() and `workflowDefCache` [redis-persistence/src/main/java/com/netflix/conductor/redis/dao/RedisMetadataDAO.java:63]().

**Sources:** [redis-persistence/src/main/java/com/netflix/conductor/redis/dao/RedisExecutionDAO.java:51-62](), [redis-persistence/src/main/java/com/netflix/conductor/redis/dao/RedisMetadataDAO.java:62-92]()

### PostgreSQL

PostgreSQL backend provides ACID-compliant storage with schema management via Flyway.

**Configuration:**
- `conductor.db.type=postgres` [postgres-persistence/src/main/java/com/netflix/conductor/postgres/config/PostgresConfiguration.java:44]()
- Flyway migrations are located at `classpath:db/migration_postgres` [postgres-persistence/src/main/java/com/netflix/conductor/postgres/config/PostgresConfiguration.java:65]().

**Implementation Details:**
`PostgresExecutionDAO` [postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresExecutionDAO.java]() utilizes `withTransaction` [postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresExecutionDAO.java:146-147]() for atomic operations such as `createTasks` [postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresExecutionDAO.java:143](). It also implements `RateLimitingDAO` and `ConcurrentExecutionLimitDAO` [postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresExecutionDAO.java:48-49]().

**Sources:** [postgres-persistence/src/main/java/com/netflix/conductor/postgres/config/PostgresConfiguration.java:42-83](), [postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresExecutionDAO.java:48-53]()

### Cassandra

Cassandra is used for distributed, highly available storage.

**Implementation Details:**
`CassandraExecutionDAO` [cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/dao/CassandraExecutionDAO.java]() uses `PreparedStatement` objects for all major operations to ensure performance and security, such as `insertWorkflowStatement` [cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/dao/CassandraExecutionDAO.java:52]() and `selectTaskStatement` [cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/dao/CassandraExecutionDAO.java:57](). Consistency levels are configurable via `CassandraProperties` [cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/dao/CassandraExecutionDAO.java:93]().

**Sources:** [cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/dao/CassandraExecutionDAO.java:52-75, 91-115](), [cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/dao/CassandraMetadataDAO.java:61-77]()

### SQLite

SQLite provides a lightweight, file-based persistence option.

**Implementation Details:**
`SqliteConfiguration` [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/config/SqliteConfiguration.java]() optimizes SQLite for Conductor by enabling WAL mode (`PRAGMA journal_mode=WAL`) [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/config/SqliteConfiguration.java:74]() and setting a busy timeout of 30 seconds [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/config/SqliteConfiguration.java:78](). It uses Flyway for migrations from `classpath:db/migration_sqlite` [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/config/SqliteConfiguration.java:99]().

**Sources:** [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/config/SqliteConfiguration.java:52-92]()

## Queue Implementations

Queue storage is managed via the `QueueDAO` [core/src/main/java/com/netflix/conductor/dao/QueueDAO.java]() interface.

### PostgreSQL Queue
`PostgresQueueDAO` [postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresQueueDAO.java]() uses a `ScheduledExecutorService` [postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresQueueDAO.java:43]() to run `processAllUnacks` [postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresQueueDAO.java:58]() every 60 seconds. It supports priority-based pushing [postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresQueueDAO.java:94]().

### SQLite Queue
`SqliteQueueDAO` [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/dao/SqliteQueueDAO.java]() follows a similar pattern to Postgres, with a 60-second unack processor [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/dao/SqliteQueueDAO.java:43-61](). It uses `SqliteBaseDAO` for transaction management.

### Redis Queue
Redis queues typically leverage `BaseRedisQueueDAO` or the `orkes-conductor-queues` library.

**Sources:** [postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresQueueDAO.java:41-61](), [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/dao/SqliteQueueDAO.java:43-63](), [core/src/main/java/com/netflix/conductor/dao/QueueDAO.java:22-184]()

## Data Flow: Workflow Creation

The following diagram illustrates the flow from the DAO layer to the physical storage for a PostgreSQL backend.

```mermaid
sequenceDiagram
    participant Facade as "ExecutionDAOFacade"
    participant DAO as "PostgresExecutionDAO"
    participant DB as "PostgreSQL DB"

    Facade->>DAO: createTasks(List<TaskModel>)
    Note over DAO: [PostgresExecutionDAO.java:143]
    DAO->>DAO: withTransaction(connection)
    DAO->>DAO: addScheduledTask(connection, task, taskKey)
    Note over DAO: [PostgresExecutionDAO.java:156]
    DAO->>DB: INSERT INTO workflow_to_task...
    DAO->>DB: INSERT INTO task_in_progress...
    DAO->>DAO: updateTask(connection, task)
    Note over DAO: [PostgresExecutionDAO.java:172]
    DAO->>DB: UPDATE task SET json_data = ? ...
```

**Sources:** [postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresExecutionDAO.java:143-179]()

## Backend Comparison and Trade-offs

| Feature | Redis | Postgres | MySQL | Cassandra | SQLite |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Persistence Type** | In-Memory (Key-Value) | Relational (SQL) | Relational (SQL) | NoSQL (Column-family) | File-based (SQL) |
| **Transactionality** | Minimal | Full ACID | Full ACID | Tunable Consistency | Full ACID |
| **Queue Support** | Native (Lists/Sets) | Table-based | Table-based | External/Mock | Table-based |
| **Scaling** | Vertical/Cluster | Vertical/Read-Replicas | Vertical/Read-Replicas | Horizontal (Native) | N/A (Local) |
| **Primary Use Case** | High performance, low latency | Standard enterprise deployments | Standard enterprise deployments | Massive scale, multi-region | Dev/Test, AI agents |

### Configuration Mapping

Backends are selected using the `conductor.db.type` property.

```mermaid
graph LR
    Config["conductor.db.type"]
    Config -->|"redis"| Redis["RedisConfiguration"]
    Config -->|"postgres"| Postgres["PostgresConfiguration"]
    Config -->|"mysql"| MySQL["MySQLConfiguration"]
    Config -->|"cassandra"| Cassandra["CassandraConfiguration"]
    Config -->|"sqlite"| SQLite["SqliteConfiguration"]

    subgraph "Code Entities"
        Redis
        Postgres
        MySQL
        Cassandra
        SQLite
    end
```

**Sources:** [postgres-persistence/src/main/java/com/netflix/conductor/postgres/config/PostgresConfiguration.java:44](), [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/config/SqliteConfiguration.java:54](), [redis-persistence/src/main/java/com/netflix/conductor/redis/config/AnyRedisCondition.java]()

## Indexing and Search

While state storage manages the source of truth, `IndexDAO` implementations handle searchability.

- **PostgresIndexDAO**: Allows searching workflows using SQL `LIKE` or JSONB queries within the same Postgres instance [postgres-persistence/src/main/java/com/netflix/conductor/postgres/config/PostgresConfiguration.java:123-129]().
- **SqliteIndexDAO**: Provides basic search capabilities for SQLite-based deployments [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/config/SqliteConfiguration.java:170-171]().
- **Elasticsearch/OpenSearch**: High-performance full-text search (external modules).

**Sources:** [postgres-persistence/src/main/java/com/netflix/conductor/postgres/config/PostgresConfiguration.java:123-129](), [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/config/SqliteConfiguration.java:170-171]()

---

# Page: Search and Indexing

# Search and Indexing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentspan/src/main/java/org/conductoross/conductor/ai/agentspan/runtime/service/AgentService.java](agentspan/src/main/java/org/conductoross/conductor/ai/agentspan/runtime/service/AgentService.java)
- [agentspan/src/test/java/org/conductoross/conductor/ai/agentspan/runtime/compiler/WorkerRuntimeMetadataTest.java](agentspan/src/test/java/org/conductoross/conductor/ai/agentspan/runtime/compiler/WorkerRuntimeMetadataTest.java)
- [azureblob-storage/src/main/java/com/netflix/conductor/azureblob/config/AzureBlobProperties.java](azureblob-storage/src/main/java/com/netflix/conductor/azureblob/config/AzureBlobProperties.java)
- [cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/config/CassandraProperties.java](cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/config/CassandraProperties.java)
- [cassandra-persistence/src/main/resources/META-INF/additional-spring-configuration-metadata.json](cassandra-persistence/src/main/resources/META-INF/additional-spring-configuration-metadata.json)
- [es7-persistence/build.gradle](es7-persistence/build.gradle)
- [es7-persistence/src/main/java/com/netflix/conductor/es7/config/ElasticSearchProperties.java](es7-persistence/src/main/java/com/netflix/conductor/es7/config/ElasticSearchProperties.java)
- [es7-persistence/src/main/java/com/netflix/conductor/es7/dao/index/BulkRequestBuilderWrapper.java](es7-persistence/src/main/java/com/netflix/conductor/es7/dao/index/BulkRequestBuilderWrapper.java)
- [es7-persistence/src/main/java/com/netflix/conductor/es7/dao/index/BulkRequestWrapper.java](es7-persistence/src/main/java/com/netflix/conductor/es7/dao/index/BulkRequestWrapper.java)
- [es7-persistence/src/main/java/com/netflix/conductor/es7/dao/index/ElasticSearchRestDAOV7.java](es7-persistence/src/main/java/com/netflix/conductor/es7/dao/index/ElasticSearchRestDAOV7.java)
- [es7-persistence/src/test/java/com/netflix/conductor/es7/dao/index/TestElasticSearchRestDAOV7.java](es7-persistence/src/test/java/com/netflix/conductor/es7/dao/index/TestElasticSearchRestDAOV7.java)
- [mysql-persistence/src/main/java/com/netflix/conductor/mysql/config/MySQLProperties.java](mysql-persistence/src/main/java/com/netflix/conductor/mysql/config/MySQLProperties.java)
- [os-persistence-v2/build.gradle](os-persistence-v2/build.gradle)
- [os-persistence-v3/build.gradle](os-persistence-v3/build.gradle)
- [postgres-persistence/src/main/java/com/netflix/conductor/postgres/config/PostgresProperties.java](postgres-persistence/src/main/java/com/netflix/conductor/postgres/config/PostgresProperties.java)
- [postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresIndexDAO.java](postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresIndexDAO.java)
- [postgres-persistence/src/main/java/com/netflix/conductor/postgres/util/PostgresIndexQueryBuilder.java](postgres-persistence/src/main/java/com/netflix/conductor/postgres/util/PostgresIndexQueryBuilder.java)
- [postgres-persistence/src/test/java/com/netflix/conductor/postgres/dao/PostgresIndexDAOStatusChangeOnlyTest.java](postgres-persistence/src/test/java/com/netflix/conductor/postgres/dao/PostgresIndexDAOStatusChangeOnlyTest.java)
- [postgres-persistence/src/test/java/com/netflix/conductor/postgres/dao/PostgresIndexDAOTest.java](postgres-persistence/src/test/java/com/netflix/conductor/postgres/dao/PostgresIndexDAOTest.java)
- [postgres-persistence/src/test/java/com/netflix/conductor/postgres/util/PostgresIndexQueryBuilderTest.java](postgres-persistence/src/test/java/com/netflix/conductor/postgres/util/PostgresIndexQueryBuilderTest.java)
- [springboot-bom-overrides.gradle](springboot-bom-overrides.gradle)
- [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/util/SqliteIndexQueryBuilder.java](sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/util/SqliteIndexQueryBuilder.java)
- [sqlite-persistence/src/test/java/com/netflix/conductor/sqlite/dao/SqliteIndexDAOTest.java](sqlite-persistence/src/test/java/com/netflix/conductor/sqlite/dao/SqliteIndexDAOTest.java)
- [sqlite-persistence/src/test/java/com/netflix/conductor/sqlite/util/SqliteIndexQueryBuilderTest.java](sqlite-persistence/src/test/java/com/netflix/conductor/sqlite/util/SqliteIndexQueryBuilderTest.java)
- [test-harness/src/test/java/com/netflix/conductor/test/integration/agent/AgentSpanRegistrationEndToEndTest.java](test-harness/src/test/java/com/netflix/conductor/test/integration/agent/AgentSpanRegistrationEndToEndTest.java)
- [test-harness/src/test/java/com/netflix/conductor/test/integration/agent/ConductorAgentEndToEndTest.java](test-harness/src/test/java/com/netflix/conductor/test/integration/agent/ConductorAgentEndToEndTest.java)

</details>



This page documents Conductor's search and indexing layer, which provides fast querying capabilities for workflows, tasks, and execution logs. The indexing system operates alongside the primary data storage through a dual-write pattern coordinated by the `ExecutionDAOFacade`.

Key topics covered:
- The `IndexDAO` interface and its operations
- Elasticsearch vs OpenSearch backends, including versions 7, 8, and 2.x
- Build-time backend selection to avoid Lucene version conflicts
- SQL-based indexing for Postgres and SQLite
- Search query syntax and capabilities

---

## IndexDAO Interface

The `IndexDAO` interface defines the contract for all search and indexing operations in Conductor. It provides methods for indexing workflow and task data, searching across executions, and managing execution logs and event tracking.

Sources: [conductor-core/src/main/java/com/netflix/conductor/dao/IndexDAO.java:1-251]()

### Core Responsibilities

Title: IndexDAO Responsibilities
```mermaid
graph TB
    IndexDAO["IndexDAO Interface"]

    subgraph "Indexing Operations"
        IndexWF["indexWorkflow()<br/>asyncIndexWorkflow()"]
        IndexTask["indexTask()<br/>asyncIndexTask()"]
        UpdateWF["updateWorkflow()<br/>asyncUpdateWorkflow()"]
        UpdateTask["updateTask()<br/>asyncUpdateTask()"]
        RemoveWF["removeWorkflow()<br/>asyncRemoveWorkflow()"]
        RemoveTask["removeTask()<br/>asyncRemoveTask()"]
    end

    subgraph "Search Operations"
        SearchWF["searchWorkflows()<br/>searchWorkflowSummary()"]
        SearchTask["searchTasks()<br/>searchTaskSummary()"]
        WorkflowCount["getWorkflowCount()"]
        GetField["get(workflowId, key)"]
    end

    subgraph "Auxiliary Data"
        TaskLogs["addTaskExecutionLogs()<br/>getTaskExecutionLogs()"]
        Events["addEventExecution()<br/>getEventExecutions()"]
        Messages["addMessage()<br/>getMessages()"]
        Archive["searchArchivableWorkflows()"]
    end

    IndexDAO --> IndexWF
    IndexDAO --> IndexTask
    IndexDAO --> UpdateWF
    IndexDAO --> UpdateTask
    IndexDAO --> RemoveWF
    IndexDAO --> RemoveTask

    IndexDAO --> SearchWF
    IndexDAO --> SearchTask
    IndexDAO --> WorkflowCount
    IndexDAO --> GetField

    IndexDAO --> TaskLogs
    IndexDAO --> Events
    IndexDAO --> Messages
    IndexDAO --> Archive
```
Sources: [conductor-core/src/main/java/com/netflix/conductor/dao/IndexDAO.java:26-250]()

---

## Backend Implementations

Conductor supports multiple indexing backends. While Elasticsearch and OpenSearch are the primary search engines, SQL-based backends (Postgres and SQLite) provide an alternative by using specialized index tables and JSONB/JSON support.

### Architecture Overview

Title: Search Backend Architecture
```mermaid
graph TB
    subgraph "Core Layer"
        IndexDAO["IndexDAO Interface"]
        ExecutionDAOFacade["ExecutionDAOFacade"]
    end

    subgraph "Implementations"
        ES7["ElasticSearchRestDAOV7"]
        OS2["OpenSearch DAO (v2)"]
        PG["PostgresIndexDAO"]
        SL["SqliteIndexDAO"]
    end

    subgraph "Data Storage"
        ES_ENG["Elasticsearch 7.x/8.x"]
        OS_ENG["OpenSearch 2.x"]
        PG_DB["PostgreSQL (workflow_index table)"]
        SL_DB["SQLite (workflow_index table)"]
    end

    ExecutionDAOFacade --> IndexDAO
    IndexDAO -.-> ES7
    IndexDAO -.-> OS2
    IndexDAO -.-> PG
    IndexDAO -.-> SL

    ES7 --> ES_ENG
    OS2 --> OS_ENG
    PG --> PG_DB
    SL --> SL_DB
```
Sources: [es7-persistence/src/main/java/com/netflix/conductor/es7/dao/index/ElasticSearchRestDAOV7.java:61](), [postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresIndexDAO.java:43](), [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/dao/SqliteIndexDAO.java:43]()

### Elasticsearch and OpenSearch
Conductor manages different versions of search engines through distinct modules to avoid Lucene classpath conflicts.
- **Elasticsearch 7**: Uses `conductor-es7-persistence`. [es7-persistence/build.gradle:12-32]()
- **Elasticsearch 8**: Managed via `indexingBackend` property to override Spring Boot BOM versions. [springboot-bom-overrides.gradle:25-28]()
- **OpenSearch 2.x**: Uses `conductor-os-persistence-v2` with shaded clients to prevent version collisions. [os-persistence-v2/build.gradle:27-56]()
- **OpenSearch 3.x**: A work-in-progress module using the new `opensearch-java` 3.x API. [os-persistence-v3/build.gradle:1-5]()

### SQL-Based Indexing (Postgres & SQLite)
Postgres and SQLite implementations use a dedicated `workflow_index` and `task_index` table. These tables store metadata in columns and the full object in a JSON column (`JSONB` for Postgres, `JSON` for SQLite).

| Feature | Postgres Implementation | SQLite Implementation |
| :--- | :--- | :--- |
| **DAO Class** | `PostgresIndexDAO` | `SqliteIndexDAO` |
| **Query Builder** | `PostgresIndexQueryBuilder` | `SqliteIndexQueryBuilder` |
| **Workflow Table** | `workflow_index` | `workflow_index` |
| **JSON Column** | `json_data` (::JSONB) | `json_data` |
| **Upsert Logic** | `ON CONFLICT (workflow_id) DO UPDATE` | `ON CONFLICT (workflow_id) DO UPDATE` |

Sources: [postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresIndexDAO.java:84-121](), [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/dao/SqliteIndexDAO.java:84-121]()

---

## Build-time Selection

The indexing backend is selected at build-time using the `indexingBackend` Gradle property. This ensures that only the required Lucene dependencies are packaged.

```bash
# Build with OpenSearch 2.x
./gradlew build -PindexingBackend=opensearch2

# Build with Elasticsearch 8
./gradlew build -PindexingBackend=elasticsearch8
```
Sources: [springboot-bom-overrides.gradle:24-28](), [os-persistence-v2/build.gradle:47-53]()

---

## Search Query Capabilities

Search queries in Conductor support structured SQL-like filtering and, where supported by the backend, free-text search.

### Postgres Index Query Builder
The `PostgresIndexQueryBuilder` translates Conductor's internal search syntax into valid SQL. It supports:
- **Field Mapping**: Maps camelCase fields (e.g., `workflowId`) to snake_case columns (`workflow_id`). [postgres-persistence/src/main/java/com/netflix/conductor/postgres/util/PostgresIndexQueryBuilder.java:75]()
- **Operators**: Supports `=`, `>`, `<`, `IN`, and `LIKE` (via `*` wildcards). [postgres-persistence/src/main/java/com/netflix/conductor/postgres/util/PostgresIndexQueryBuilder.java:85-108]()
- **Full Text**: Optionally supports `to_tsquery` for full-text searches if enabled via `PostgresProperties`. [postgres-persistence/src/main/java/com/netflix/conductor/postgres/util/PostgresIndexQueryBuilder.java:92-94]()

### SQLite Index Query Builder
The `SqliteIndexQueryBuilder` provides similar functionality but tailored for SQLite syntax:
- **FTS5 Support**: Can use `MATCH` for full-text search. [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/util/SqliteIndexQueryBuilder.java:96-98]()
- **JSON Extract**: Uses `json_extract` for querying within the JSON data column. [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/util/SqliteIndexQueryBuilder.java:99-101]()

Title: Mapping Search Query to SQL
```mermaid
graph LR
    Input["'status IN (COMPLETED, RUNNING)'"]
    
    subgraph "PostgresIndexQueryBuilder.Condition"
        Parse["Pattern: CONDITION_REGEX"]
        Snake["camelToSnake('workflowId')"]
        Frag["getQueryFragment()"]
    end
    
    SQL["SELECT ... FROM workflow_index WHERE status = ANY(?)"]
    
    Input --> Parse
    Parse --> Snake
    Snake --> Frag
    Frag --> SQL
```
Sources: [postgres-persistence/src/main/java/com/netflix/conductor/postgres/util/PostgresIndexQueryBuilder.java:61-109](), [postgres-persistence/src/test/java/com/netflix/conductor/postgres/util/PostgresIndexQueryBuilderTest.java:151-163]()

---

## Asynchronous Indexing

`PostgresIndexDAO` and other implementations utilize a `ThreadPoolExecutor` to perform indexing operations asynchronously, preventing search engine latency from impacting the core workflow execution loop.

- **Pool Configuration**: Defaults to a core size of 6, with max pool size and queue size configurable via `PostgresProperties`. [postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresIndexDAO.java:48-79]()
- **Status Change Optimization**: If `onlyIndexOnStatusChange` is enabled, the DAO skips indexing updates if the workflow status has not changed, reducing database/search engine load. [postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresIndexDAO.java:93-95]()

Sources: [postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresIndexDAO.java:45-80](), [postgres-persistence/src/main/java/com/netflix/conductor/config/PostgresProperties.java:40-55]()

---

# Page: System Tasks

# System Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/main/java/com/netflix/conductor/core/execution/mapper/DecisionTaskMapper.java](core/src/main/java/com/netflix/conductor/core/execution/mapper/DecisionTaskMapper.java)
- [core/src/main/java/com/netflix/conductor/core/execution/mapper/DoWhileTaskMapper.java](core/src/main/java/com/netflix/conductor/core/execution/mapper/DoWhileTaskMapper.java)
- [core/src/main/java/com/netflix/conductor/core/execution/mapper/ExclusiveJoinTaskMapper.java](core/src/main/java/com/netflix/conductor/core/execution/mapper/ExclusiveJoinTaskMapper.java)
- [core/src/main/java/com/netflix/conductor/core/execution/mapper/ForkJoinDynamicTaskMapper.java](core/src/main/java/com/netflix/conductor/core/execution/mapper/ForkJoinDynamicTaskMapper.java)
- [core/src/main/java/com/netflix/conductor/core/execution/mapper/ForkJoinTaskMapper.java](core/src/main/java/com/netflix/conductor/core/execution/mapper/ForkJoinTaskMapper.java)
- [core/src/main/java/com/netflix/conductor/core/execution/mapper/InlineTaskMapper.java](core/src/main/java/com/netflix/conductor/core/execution/mapper/InlineTaskMapper.java)
- [core/src/main/java/com/netflix/conductor/core/execution/mapper/JoinTaskMapper.java](core/src/main/java/com/netflix/conductor/core/execution/mapper/JoinTaskMapper.java)
- [core/src/main/java/com/netflix/conductor/core/execution/mapper/JsonJQTransformTaskMapper.java](core/src/main/java/com/netflix/conductor/core/execution/mapper/JsonJQTransformTaskMapper.java)
- [core/src/main/java/com/netflix/conductor/core/execution/mapper/LambdaTaskMapper.java](core/src/main/java/com/netflix/conductor/core/execution/mapper/LambdaTaskMapper.java)
- [core/src/main/java/com/netflix/conductor/core/execution/mapper/SetVariableTaskMapper.java](core/src/main/java/com/netflix/conductor/core/execution/mapper/SetVariableTaskMapper.java)
- [core/src/main/java/com/netflix/conductor/core/execution/mapper/SwitchTaskMapper.java](core/src/main/java/com/netflix/conductor/core/execution/mapper/SwitchTaskMapper.java)
- [core/src/main/java/com/netflix/conductor/core/execution/mapper/TerminateTaskMapper.java](core/src/main/java/com/netflix/conductor/core/execution/mapper/TerminateTaskMapper.java)
- [core/src/main/java/com/netflix/conductor/core/execution/mapper/WaitTaskMapper.java](core/src/main/java/com/netflix/conductor/core/execution/mapper/WaitTaskMapper.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/DoWhile.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/DoWhile.java)
- [core/src/test/groovy/com/netflix/conductor/core/execution/tasks/DoWhileSpec.groovy](core/src/test/groovy/com/netflix/conductor/core/execution/tasks/DoWhileSpec.groovy)
- [core/src/test/java/com/netflix/conductor/core/execution/mapper/DoWhileTaskMapperTest.java](core/src/test/java/com/netflix/conductor/core/execution/mapper/DoWhileTaskMapperTest.java)
- [core/src/test/java/com/netflix/conductor/core/execution/mapper/ForkJoinDynamicTaskMapperTest.java](core/src/test/java/com/netflix/conductor/core/execution/mapper/ForkJoinDynamicTaskMapperTest.java)
- [core/src/test/java/com/netflix/conductor/core/execution/mapper/InlineTaskMapperTest.java](core/src/test/java/com/netflix/conductor/core/execution/mapper/InlineTaskMapperTest.java)
- [core/src/test/java/com/netflix/conductor/core/execution/mapper/LambdaTaskMapperTest.java](core/src/test/java/com/netflix/conductor/core/execution/mapper/LambdaTaskMapperTest.java)
- [core/src/test/java/com/netflix/conductor/core/execution/mapper/SwitchTaskMapperTest.java](core/src/test/java/com/netflix/conductor/core/execution/mapper/SwitchTaskMapperTest.java)
- [core/src/test/java/com/netflix/conductor/core/execution/tasks/DoWhileIntegrationTest.java](core/src/test/java/com/netflix/conductor/core/execution/tasks/DoWhileIntegrationTest.java)
- [core/src/test/java/com/netflix/conductor/core/execution/tasks/DoWhileTest.java](core/src/test/java/com/netflix/conductor/core/execution/tasks/DoWhileTest.java)
- [core/src/test/java/com/netflix/conductor/core/execution/tasks/TestLambda.java](core/src/test/java/com/netflix/conductor/core/execution/tasks/TestLambda.java)
- [test-harness/src/test/resources/do_while_five_loop_over_integration_test.json](test-harness/src/test/resources/do_while_five_loop_over_integration_test.json)
- [test-harness/src/test/resources/do_while_set_variable_fix.json](test-harness/src/test/resources/do_while_set_variable_fix.json)

</details>



System Tasks in Netflix Conductor are specialized task types that are executed internally by the Conductor engine, rather than being processed by external workers. These tasks provide core workflow orchestration capabilities like conditional logic, looping, parallel execution, and nested workflow management.

System tasks form an essential component of Conductor's workflow orchestration capabilities, enabling complex workflow patterns and control structures within workflow definitions.

## System Task Architecture

System tasks in Conductor are implemented as internal components that execute within the Conductor server. Unlike simple tasks that require external workers to poll and complete, system tasks are processed by Conductor's System Task Worker subsystem.

### System Task Worker Coordinator

The `SystemTaskWorkerCoordinator` [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorkerCoordinator.java:37-70]() is responsible for initializing and managing `SystemTaskWorker` instances for asynchronous system tasks. It identifies system tasks that are configured to run asynchronously and starts a dedicated polling mechanism for each. The coordinator ensures that system tasks are processed efficiently and in isolation if configured with an `executionNameSpace` [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorkerCoordinator.java:51-52]().

### System Task Worker

The `SystemTaskWorker` [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorker.java:38-190]() polls internal queues for system tasks and executes them. It uses an `ExecutorService` to process tasks concurrently, respecting configured thread counts and polling intervals. When a system task is polled, the `AsyncSystemTaskExecutor` [core/src/main/java/com/netflix/conductor/core/execution/AsyncSystemTaskExecutor.java:57-163]() is invoked to perform the actual execution logic.

System Task Architecture

```mermaid
flowchart TD
    subgraph "Conductor Server"
        STWC["SystemTaskWorkerCoordinator"]
        STW["SystemTaskWorker"]
        ASE["AsyncSystemTaskExecutor"]
        QDAO["QueueDAO"]
        WE["WorkflowExecutor"]
        WST["WorkflowSystemTask (abstract)"]
    end

    subgraph "System Task Implementations"
        DW["DoWhile extends WorkflowSystemTask"]
        SW["SubWorkflow extends WorkflowSystemTask"]
        Join["Join extends WorkflowSystemTask"]
        OtherST["Other System Tasks..."]
    end

    STWC -- "Initializes & Manages" --> STW
    STW -- "Polls for Tasks" --> QDAO
    QDAO -- "Returns Task IDs" --> STW
    STW -- "Executes Task via" --> ASE
    ASE -- "Loads Task & Workflow" --> WE
    ASE -- "Calls execute() on" --> WST
    WST <|-- DW
    WST <|-- SW
    WST <|-- Join
    WST <|-- OtherST
    ASE -- "Updates Task Status" --> WE
    WE -- "Persists Changes" --> QDAO
```

Sources:
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorkerCoordinator.java:37-70]()
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorker.java:38-190]()
- [core/src/main/java/com/netflix/conductor/core/execution/AsyncSystemTaskExecutor.java:57-163]()
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/WorkflowSystemTask.java:22-129]()
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/DoWhile.java:33-281]()

### Common Characteristics

All system tasks share common characteristics:

1. They extend the `WorkflowSystemTask` abstract class [core/src/main/java/com/netflix/conductor/core/execution/tasks/WorkflowSystemTask.java:22-129]().
2. They implement the `execute()` method to define task execution logic [core/src/main/java/com/netflix/conductor/core/execution/tasks/WorkflowSystemTask.java:54-56]().
3. They register themselves using a specific task type name, often via Spring's `@Component` annotation with the task type as the qualifier (e.g., `TASK_TYPE_DO_WHILE` for `DoWhile` task) [core/src/main/java/com/netflix/conductor/core/execution/tasks/DoWhile.java:36]().
4. They interact with the workflow executor (`WorkflowExecutor`) to handle workflow state changes [core/src/main/java/com/netflix/conductor/core/execution/tasks/WorkflowSystemTask.java:39-41]().
5. They operate on `TaskModel` and `WorkflowModel` objects passed to them [core/src/main/java/com/netflix/conductor/core/execution/tasks/WorkflowSystemTask.java:39-41]().

System Task Class Hierarchy

```mermaid
classDiagram
    class WorkflowSystemTask {
        <<abstract>>
        +execute(WorkflowModel, TaskModel, WorkflowExecutor) boolean
        +start(WorkflowModel, TaskModel, WorkflowExecutor) void
        +cancel(WorkflowModel, TaskModel, WorkflowExecutor) void
        +isAsync() boolean
        +getTaskType() String
    }
    
    class DoWhile {
        -ParametersUtils parametersUtils
        -ExecutionDAOFacade executionDAOFacade
        +execute(WorkflowModel, TaskModel, WorkflowExecutor) boolean
        +cancel(WorkflowModel, TaskModel, WorkflowExecutor) void
        -scheduleNextIteration(TaskModel, WorkflowModel, WorkflowExecutor) boolean
        -removeIterations(WorkflowModel, TaskModel, int) void
    }
    
    class Wait {
        +execute(WorkflowModel, TaskModel, WorkflowExecutor) boolean
    }

    WorkflowSystemTask <|-- DoWhile
    WorkflowSystemTask <|-- Wait
```

Sources:
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/WorkflowSystemTask.java:22-129]()
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/DoWhile.java:37-281]()

## Key System Tasks

### DO_WHILE Task

The `DO_WHILE` task implements loop functionality in workflows, allowing a set of tasks to be executed repeatedly until a specified condition evaluates to false. It supports iteration management, conditional evaluation via scripts, and cleanup of old iteration data using the `keepLastN` parameter [core/src/main/java/com/netflix/conductor/core/execution/tasks/DoWhile.java:133-145](). For details, see [DO_WHILE Task](#5.1).

Sources:
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/DoWhile.java:37-281]()
- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskType.java:34]()

### Other System Tasks

Conductor provides a rich set of other system tasks to handle various orchestration patterns:

*   **HTTP**: Makes HTTP calls to external services.
*   **LAMBDA**: Executes JavaScript code directly within the workflow [core/src/main/java/com/netflix/conductor/core/execution/mapper/LambdaTaskMapper.java:30-33]().
*   **INLINE**: Evaluates a JavaScript expression [core/src/main/java/com/netflix/conductor/core/execution/mapper/InlineTaskMapper.java:32-35]().
*   **SUB_WORKFLOW**: Executes another workflow as a sub-process.
*   **DECISION/SWITCH**: Implements conditional logic based on input [core/src/main/java/com/netflix/conductor/core/execution/mapper/SwitchTaskMapper.java:38-143]().
*   **FORK_JOIN**: Enables parallel execution of tasks and waits for their completion [core/src/main/java/com/netflix/conductor/core/execution/mapper/ForkJoinTaskMapper.java:37-115]().
*   **EVENT**: Publishes or waits for external events.
*   **WAIT**: Pauses workflow execution for a specified duration or until an external signal [core/src/main/java/com/netflix/conductor/core/execution/mapper/WaitTaskMapper.java:44-131]().
*   **SET_VARIABLE**: Sets or updates workflow variables.
*   **TERMINATE**: Terminates a workflow with a given status and reason.
*   **JSON_JQ_TRANSFORM**: Performs JSON transformations using JQ [core/src/main/java/com/netflix/conductor/core/execution/mapper/JsonJQTransformTaskMapper.java:33-77]().

For detailed documentation on these tasks, see [Other System Tasks](#5.2).

Sources:
- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskType.java:24-54]()

## Task Mapping

Task mapping is the process through which workflow tasks defined in a workflow definition are converted into executable task models. Each system task has a corresponding `TaskMapper` implementation that defines how a `WorkflowTask` becomes a `TaskModel`.

Task Mapper Interface and Implementations

```mermaid
classDiagram
    class TaskMapper {
        <<interface>>
        +getTaskType() String
        +getMappedTasks(TaskMapperContext) List~TaskModel~
    }
    
    class DoWhileTaskMapper {
        -MetadataDAO metadataDAO
        -ParametersUtils parametersUtils
        +getMappedTasks(TaskMapperContext) List~TaskModel~
    }
    
    class ForkJoinTaskMapper {
        +getMappedTasks(TaskMapperContext) List~TaskModel~
    }

    class SwitchTaskMapper {
        -Map~String, Evaluator~ evaluators
        +getMappedTasks(TaskMapperContext) List~TaskModel~
    }
    
    class WaitTaskMapper {
        -ParametersUtils parametersUtils
        +getMappedTasks(TaskMapperContext) List~TaskModel~
        -setCallbackAfter(TaskModel) void
    }
    
    TaskMapper <|-- DoWhileTaskMapper
    TaskMapper <|-- ForkJoinTaskMapper  
    TaskMapper <|-- SwitchTaskMapper
    TaskMapper <|-- WaitTaskMapper
    TaskMapper <|-- JsonJQTransformTaskMapper
```

The task mappers are responsible for setting appropriate properties like task status, input data, and isolation groups. For example, the `WaitTaskMapper` calculates the `callbackAfterSeconds` based on `duration` or `until` inputs [core/src/main/java/com/netflix/conductor/core/execution/mapper/WaitTaskMapper.java:87-130]().

Sources:
- [core/src/main/java/com/netflix/conductor/core/execution/mapper/DoWhileTaskMapper.java:37-102]()
- [core/src/main/java/com/netflix/conductor/core/execution/mapper/WaitTaskMapper.java:44-131]()
- [core/src/main/java/com/netflix/conductor/core/execution/mapper/SwitchTaskMapper.java:38-143]()
- [core/src/main/java/com/netflix/conductor/core/execution/mapper/ForkJoinTaskMapper.java:37-115]()
- [core/src/main/java/com/netflix/conductor/core/execution/mapper/JsonJQTransformTaskMapper.java:33-77]()

## Workflow Integration

System tasks integrate with the workflow execution engine through the following process:

1.  A workflow task of a system task type is defined in the workflow definition.
2.  The `DeciderService` calls the appropriate `TaskMapper` to convert this definition into a `TaskModel` [core/src/main/java/com/netflix/conductor/core/execution/mapper/DoWhileTaskMapper.java:64-101]().
3.  The `SystemTaskWorker` polls for the task and the `AsyncSystemTaskExecutor` executes the task using the appropriate system task implementation [core/src/main/java/com/netflix/conductor/core/execution/AsyncSystemTaskExecutor.java:63-163]().
4.  The system task updates the task status and may trigger further decisions by the engine.

System Task Execution Sequence

```mermaid
sequenceDiagram
    participant WE as WorkflowExecutor
    participant DS as DeciderService  
    participant TM as TaskMapper
    participant STWC as SystemTaskWorkerCoordinator
    participant STW as SystemTaskWorker
    participant ASE as AsyncSystemTaskExecutor
    participant ST as SystemTask
    
    WE->>DS: decide(workflowId)
    DS->>TM: getMappedTasks(TaskMapperContext)
    TM->>DS: List<TaskModel>
    DS->>WE: DeciderOutcome with tasks to schedule
    WE->>STWC: Registers async system tasks
    STWC->>STW: Starts polling for registered tasks
    STW->>ASE: execute(systemTask, taskId)
    ASE->>ST: execute(WorkflowModel, TaskModel, WorkflowExecutor)
    ST->>ASE: boolean (task completion status)
    ASE->>WE: Update task status
```

Sources:
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorkerCoordinator.java:55-58]()
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorker.java:94-153]()
- [core/src/main/java/com/netflix/conductor/core/execution/AsyncSystemTaskExecutor.java:63-163]()

## Summary

System tasks are core building blocks of Conductor workflows that provide essential orchestration capabilities. They enable advanced workflow patterns like loops, conditional execution, parallel processing, and nested workflows. Unlike regular tasks, system tasks are executed by the Conductor engine itself rather than external workers.

To use system tasks effectively in workflows:

1.  Understand the purpose and behavior of each system task type.
2.  Use the appropriate system task for your workflow needs.
3.  Configure the system tasks with the proper parameters (e.g., `loopCondition` for `DO_WHILE`).
4.  Consider the execution order and dependencies of system tasks.

The modular design of system tasks allows for complex workflow orchestration while maintaining separation of concerns and workflow readability.

---

# Page: DO_WHILE Task

# DO_WHILE Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/main/java/com/netflix/conductor/core/execution/mapper/DoWhileTaskMapper.java](core/src/main/java/com/netflix/conductor/core/execution/mapper/DoWhileTaskMapper.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/DoWhile.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/DoWhile.java)
- [core/src/test/groovy/com/netflix/conductor/core/execution/tasks/DoWhileSpec.groovy](core/src/test/groovy/com/netflix/conductor/core/execution/tasks/DoWhileSpec.groovy)
- [core/src/test/java/com/netflix/conductor/core/execution/mapper/DoWhileTaskMapperTest.java](core/src/test/java/com/netflix/conductor/core/execution/mapper/DoWhileTaskMapperTest.java)
- [core/src/test/java/com/netflix/conductor/core/execution/tasks/DoWhileIntegrationTest.java](core/src/test/java/com/netflix/conductor/core/execution/tasks/DoWhileIntegrationTest.java)
- [core/src/test/java/com/netflix/conductor/core/execution/tasks/DoWhileTest.java](core/src/test/java/com/netflix/conductor/core/execution/tasks/DoWhileTest.java)
- [docs/documentation/configuration/workflowdef/operators/do-while-task.md](docs/documentation/configuration/workflowdef/operators/do-while-task.md)
- [docs/documentation/configuration/workflowdef/operators/dynamic-fork-task.md](docs/documentation/configuration/workflowdef/operators/dynamic-fork-task.md)
- [docs/documentation/configuration/workflowdef/operators/dynamic-task.md](docs/documentation/configuration/workflowdef/operators/dynamic-task.md)
- [docs/documentation/configuration/workflowdef/operators/fork-task.md](docs/documentation/configuration/workflowdef/operators/fork-task.md)
- [docs/documentation/configuration/workflowdef/operators/index.md](docs/documentation/configuration/workflowdef/operators/index.md)
- [docs/documentation/configuration/workflowdef/operators/join-task.md](docs/documentation/configuration/workflowdef/operators/join-task.md)
- [docs/documentation/configuration/workflowdef/operators/set-variable-task.md](docs/documentation/configuration/workflowdef/operators/set-variable-task.md)
- [docs/documentation/configuration/workflowdef/operators/start-workflow-task.md](docs/documentation/configuration/workflowdef/operators/start-workflow-task.md)
- [docs/documentation/configuration/workflowdef/operators/switch-task.md](docs/documentation/configuration/workflowdef/operators/switch-task.md)
- [docs/documentation/configuration/workflowdef/operators/terminate-task.md](docs/documentation/configuration/workflowdef/operators/terminate-task.md)
- [docs/documentation/configuration/workflowdef/systemtasks/index.md](docs/documentation/configuration/workflowdef/systemtasks/index.md)
- [test-harness/src/test/resources/do_while_five_loop_over_integration_test.json](test-harness/src/test/resources/do_while_five_loop_over_integration_test.json)
- [test-harness/src/test/resources/do_while_set_variable_fix.json](test-harness/src/test/resources/do_while_set_variable_fix.json)

</details>



This document covers the `DO_WHILE` system task implementation in Conductor, which provides iterative loop functionality within workflows. The `DO_WHILE` task executes a set of sub-tasks repeatedly until a specified condition evaluates to false or a list is exhausted, similar to do-while and for-each loops in programming languages.

## Architecture Overview

The `DO_WHILE` task implementation consists of mapping logic for initial scheduling and execution logic for managing iterations.

### Code Entity Space to System Names

This diagram maps the code entities (classes and methods) to their functional roles within the `DO_WHILE` execution lifecycle.

```mermaid
graph TB
    subgraph "Task Mapping (Definition -> Runtime)"
        DWTM["DoWhileTaskMapper.java"]
        GMT["getMappedTasks()"]
    end
    
    subgraph "Execution Engine (Runtime Control)"
        DW["DoWhile.java"]
        EXEC["execute()"]
        SNI["scheduleNextIteration()"]
        RI["removeIterations()"]
    end
    
    subgraph "Evaluation Logic"
        SE["ScriptEvaluator.java"]
        EVB["evalBool()"]
        PU["ParametersUtils.java"]
    end
    
    subgraph "Persistence Interface"
        EDF["ExecutionDAOFacade.java"]
        RT["removeTask()"]
    end
    
    DWTM --> GMT
    GMT -- "Creates TaskModel" --> DW
    DW --> EXEC
    EXEC -- "Evaluates Condition" --> SE
    SE --> EVB
    EXEC -- "Triggers Next" --> SNI
    EXEC -- "Cleanup" --> RI
    RI -- "Deletes Task Records" --> EDF
    EDF --> RT

    style DWTM fill:none
    style DW fill:none
    style SE fill:none
    style EDF fill:none
```
**Sources:** [core/src/main/java/com/netflix/conductor/core/execution/tasks/DoWhile.java:37-47](), [core/src/main/java/com/netflix/conductor/core/execution/mapper/DoWhileTaskMapper.java:36-47]()

## Core Implementation

The `DoWhile` class extends `WorkflowSystemTask` and implements the core loop logic. It manages task execution within iterations and evaluates continuation conditions.

### Class Structure

| Component | Type | Purpose |
|-----------|------|---------|
| `DoWhile` | System Task | Main loop execution logic and iteration management [core/src/main/java/com/netflix/conductor/core/execution/tasks/DoWhile.java:37](). |
| `DoWhileTaskMapper` | Task Mapper | Maps workflow definition to task model and handles initial state [core/src/main/java/com/netflix/conductor/core/execution/mapper/DoWhileTaskMapper.java:37](). |
| `parametersUtils` | Dependency | Resolves input parameters for the loop and its sub-tasks [core/src/main/java/com/netflix/conductor/core/execution/tasks/DoWhile.java:41](). |
| `executionDAOFacade` | Dependency | Handles removal of old iteration tasks when `keepLastN` is used [core/src/main/java/com/netflix/conductor/core/execution/tasks/DoWhile.java:42](). |

The DoWhile task is registered as a Spring component with the task type `TASK_TYPE_DO_WHILE` [core/src/main/java/com/netflix/conductor/core/execution/tasks/DoWhile.java:36-37]().

## Loop Execution Flow

The `execute` method is the entry point for processing the task in each workflow evaluation cycle.

### Iteration State Machine

This diagram shows how the `DoWhile.execute()` method transitions between states based on the completion of sub-tasks and condition evaluation.

```mermaid
stateDiagram-v2
    [*] --> CheckRelevantTasks
    
    CheckRelevantTasks --> ScheduleFirstIteration : loopOverTasks.isEmpty()
    CheckRelevantTasks --> CheckIterationCompletion : tasksFound
    
    state ScheduleFirstIteration {
        [*] --> CheckListIteration
        CheckListIteration --> CompleteSuccess : ListIteration & EmptyItems
        CheckListIteration --> StartIteration1 : HasItems or CounterMode
        StartIteration1 --> [*] : scheduleNextIteration()
    }
    
    CheckIterationCompletion --> Wait : isIterationComplete() == false
    CheckIterationCompletion --> EvaluateLoop : isIterationComplete() == true
    
    EvaluateLoop --> HandleCleanup : condition == true
    EvaluateLoop --> CompleteSuccess : condition == false
    
    HandleCleanup --> StartNextIteration : removeIterations() (if keepLastN set)
    StartNextIteration --> [*] : increment iteration & scheduleNextIteration()
    
    CompleteSuccess --> [*] : markTaskSuccess()
```
**Sources:** [core/src/main/java/com/netflix/conductor/core/execution/tasks/DoWhile.java:56-169](), [core/src/main/java/com/netflix/conductor/core/execution/tasks/DoWhile.java:214-223]()

## Task Mapping Process

The `DoWhileTaskMapper` handles the creation of the `DO_WHILE` task model. It ensures the task is initialized in an `IN_PROGRESS` state [core/src/main/java/com/netflix/conductor/core/execution/mapper/DoWhileTaskMapper.java:87]().

### Mapping Logic
1. **Terminal Check**: If a task with the same reference name already exists and is terminal, it returns an empty list to avoid rescheduling [core/src/main/java/com/netflix/conductor/core/execution/mapper/DoWhileTaskMapper.java:70-74]().
2. **Definition Retrieval**: Fetches the `TaskDef` from metadata if available [core/src/main/java/com/netflix/conductor/core/execution/mapper/DoWhileTaskMapper.java:76-83]().
3. **Input Resolution**: Uses `ParametersUtils` to resolve input parameters from the workflow context [core/src/main/java/com/netflix/conductor/core/execution/mapper/DoWhileTaskMapper.java:93-99]().

**Sources:** [core/src/main/java/com/netflix/conductor/core/execution/mapper/DoWhileTaskMapper.java:64-101]()

## Condition Evaluation

Loop continuation is determined by evaluating JavaScript expressions or checking list exhaustion.

### Evaluation Context
The evaluation context includes:
- **Task Input**: Resolved using `ParametersUtils.getTaskInputV2()` [core/src/main/java/com/netflix/conductor/core/execution/tasks/DoWhile.java:242]().
- **Task Output**: Current iteration data [core/src/main/java/com/netflix/conductor/core/execution/tasks/DoWhile.java:243]().
- **Iteration Count**: Accessed via `$.doWhileTask['iteration']` [core/src/main/java/com/netflix/conductor/core/execution/tasks/DoWhile.java:245]().
- **Loop-over Task Outputs**: Combined outputs of all tasks within the loop for the current iteration [core/src/main/java/com/netflix/conductor/core/execution/tasks/DoWhile.java:244]().

**Sources:** [core/src/main/java/com/netflix/conductor/core/execution/tasks/DoWhile.java:232-280]()

## Iteration Management

### Iteration Completion Detection
The task determines if an iteration is complete by checking if all tasks belonging to the current iteration (identified by the `__i` suffix in `referenceTaskName`) have reached a terminal status [core/src/main/java/com/netflix/conductor/core/execution/tasks/DoWhile.java:179-212]().

### Iteration Cleanup (`keepLastN`)
For long-running loops, Conductor can prune old iteration data to save space:
1. **Input Parameter**: Users specify `keepLastN` in `inputParameters` [core/src/main/java/com/netflix/conductor/core/execution/tasks/DoWhile.java:133-136]().
2. **Output Pruning**: The task removes keys for old iterations from its own `outputData` [core/src/main/java/com/netflix/conductor/core/execution/tasks/DoWhile.java:139-141]().
3. **Database Pruning**: The `removeIterations` method calls `executionDAOFacade.removeTask()` for every sub-task instance belonging to the pruned iterations [core/src/main/java/com/netflix/conductor/core/execution/tasks/DoWhile.java:310-322]().

**Sources:** [core/src/main/java/com/netflix/conductor/core/execution/tasks/DoWhile.java:133-145](), [core/src/test/java/com/netflix/conductor/core/execution/tasks/DoWhileTest.java:59-70]()

## List Iteration Handling

`DO_WHILE` supports a specialized mode for iterating over a collection (`items` parameter):
- **Empty List**: If the list is empty, the task completes with `iteration: 0` without executing any sub-tasks [core/src/main/java/com/netflix/conductor/core/execution/tasks/DoWhile.java:98-106]().
- **Variable Injection**: In each iteration, the engine injects `loopItem` and `loopIndex` into the `DO_WHILE` task output, making them available to sub-tasks [core/src/main/java/com/netflix/conductor/core/execution/tasks/DoWhile.java:113](), [core/src/main/java/com/netflix/conductor/core/execution/tasks/DoWhile.java:335-343]().
- **Automatic Termination**: The loop automatically terminates once the `loopIndex` reaches the end of the `itemsList` [core/src/main/java/com/netflix/conductor/core/execution/tasks/DoWhile.java:232-240]().

**Sources:** [core/src/main/java/com/netflix/conductor/core/execution/tasks/DoWhile.java:98-115](), [core/src/main/java/com/netflix/conductor/core/execution/tasks/DoWhile.java:324-343]()

## Error Handling

| Scenario | Behavior |
|----------|----------|
| **Sub-task Failure** | The `DO_WHILE` task is marked as `FAILED`. The `failureReason` is aggregated from the failing sub-tasks [core/src/main/java/com/netflix/conductor/core/execution/tasks/DoWhile.java:120-130](). |
| **Script Error** | If the `loopCondition` script fails to evaluate, the task status is set to `FAILED_WITH_TERMINAL_ERROR` [core/src/main/java/com/netflix/conductor/core/execution/tasks/DoWhile.java:281-285](). |
| **Cancellation** | If the workflow is canceled, the `cancel` method sets the `DO_WHILE` task status to `CANCELED` [core/src/main/java/com/netflix/conductor/core/execution/tasks/DoWhile.java:51-53](). |

**Sources:** [core/src/main/java/com/netflix/conductor/core/execution/tasks/DoWhile.java:147-154](), [core/src/main/java/com/netflix/conductor/core/execution/tasks/DoWhile.java:281-285]()

---

# Page: Other System Tasks

# Other System Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/src/main/java/com/netflix/conductor/common/metadata/workflow/SubWorkflowParams.java](common/src/main/java/com/netflix/conductor/common/metadata/workflow/SubWorkflowParams.java)
- [common/src/test/java/com/netflix/conductor/common/workflow/SubWorkflowParamsTest.java](common/src/test/java/com/netflix/conductor/common/workflow/SubWorkflowParamsTest.java)
- [core/src/main/java/com/netflix/conductor/core/events/ScriptEvaluator.java](core/src/main/java/com/netflix/conductor/core/events/ScriptEvaluator.java)
- [core/src/main/java/com/netflix/conductor/core/events/SimpleActionProcessor.java](core/src/main/java/com/netflix/conductor/core/events/SimpleActionProcessor.java)
- [core/src/main/java/com/netflix/conductor/core/execution/StartWorkflowInput.java](core/src/main/java/com/netflix/conductor/core/execution/StartWorkflowInput.java)
- [core/src/main/java/com/netflix/conductor/core/execution/evaluators/GraalJSEvaluator.java](core/src/main/java/com/netflix/conductor/core/execution/evaluators/GraalJSEvaluator.java)
- [core/src/main/java/com/netflix/conductor/core/execution/evaluators/JavascriptEvaluator.java](core/src/main/java/com/netflix/conductor/core/execution/evaluators/JavascriptEvaluator.java)
- [core/src/main/java/com/netflix/conductor/core/execution/evaluators/PythonEvaluator.java](core/src/main/java/com/netflix/conductor/core/execution/evaluators/PythonEvaluator.java)
- [core/src/main/java/com/netflix/conductor/core/execution/mapper/DynamicTaskMapper.java](core/src/main/java/com/netflix/conductor/core/execution/mapper/DynamicTaskMapper.java)
- [core/src/main/java/com/netflix/conductor/core/execution/mapper/SimpleTaskMapper.java](core/src/main/java/com/netflix/conductor/core/execution/mapper/SimpleTaskMapper.java)
- [core/src/main/java/com/netflix/conductor/core/execution/mapper/StartWorkflowTaskMapper.java](core/src/main/java/com/netflix/conductor/core/execution/mapper/StartWorkflowTaskMapper.java)
- [core/src/main/java/com/netflix/conductor/core/execution/mapper/SubWorkflowTaskMapper.java](core/src/main/java/com/netflix/conductor/core/execution/mapper/SubWorkflowTaskMapper.java)
- [core/src/main/java/com/netflix/conductor/core/execution/mapper/UserDefinedTaskMapper.java](core/src/main/java/com/netflix/conductor/core/execution/mapper/UserDefinedTaskMapper.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/Event.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/Event.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/ExclusiveJoin.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/ExclusiveJoin.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/Inline.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/Inline.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/Join.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/Join.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/Lambda.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/Lambda.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/SetVariable.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/SetVariable.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/StartWorkflow.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/StartWorkflow.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/SubWorkflow.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/SubWorkflow.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/Terminate.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/Terminate.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/Wait.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/Wait.java)
- [core/src/main/java/com/netflix/conductor/core/utils/DateTimeUtils.java](core/src/main/java/com/netflix/conductor/core/utils/DateTimeUtils.java)
- [core/src/main/java/com/netflix/conductor/validations/WorkflowTaskTypeConstraint.java](core/src/main/java/com/netflix/conductor/validations/WorkflowTaskTypeConstraint.java)
- [core/src/test/groovy/com/netflix/conductor/core/execution/tasks/EventSpec.groovy](core/src/test/groovy/com/netflix/conductor/core/execution/tasks/EventSpec.groovy)
- [core/src/test/groovy/com/netflix/conductor/core/execution/tasks/StartWorkflowSpec.groovy](core/src/test/groovy/com/netflix/conductor/core/execution/tasks/StartWorkflowSpec.groovy)
- [core/src/test/java/com/netflix/conductor/benchmark/BenchmarkScripts.java](core/src/test/java/com/netflix/conductor/benchmark/BenchmarkScripts.java)
- [core/src/test/java/com/netflix/conductor/benchmark/ScriptEngineBenchmark.java](core/src/test/java/com/netflix/conductor/benchmark/ScriptEngineBenchmark.java)
- [core/src/test/java/com/netflix/conductor/core/events/TestDefaultEventProcessor.java](core/src/test/java/com/netflix/conductor/core/events/TestDefaultEventProcessor.java)
- [core/src/test/java/com/netflix/conductor/core/events/TestScriptEval.java](core/src/test/java/com/netflix/conductor/core/events/TestScriptEval.java)
- [core/src/test/java/com/netflix/conductor/core/events/TestSimpleActionProcessor.java](core/src/test/java/com/netflix/conductor/core/events/TestSimpleActionProcessor.java)
- [core/src/test/java/com/netflix/conductor/core/execution/mapper/DecisionTaskMapperTest.java](core/src/test/java/com/netflix/conductor/core/execution/mapper/DecisionTaskMapperTest.java)
- [core/src/test/java/com/netflix/conductor/core/execution/mapper/DynamicTaskMapperTest.java](core/src/test/java/com/netflix/conductor/core/execution/mapper/DynamicTaskMapperTest.java)
- [core/src/test/java/com/netflix/conductor/core/execution/mapper/EventTaskMapperTest.java](core/src/test/java/com/netflix/conductor/core/execution/mapper/EventTaskMapperTest.java)
- [core/src/test/java/com/netflix/conductor/core/execution/mapper/ForkJoinTaskMapperTest.java](core/src/test/java/com/netflix/conductor/core/execution/mapper/ForkJoinTaskMapperTest.java)
- [core/src/test/java/com/netflix/conductor/core/execution/mapper/JoinTaskMapperTest.java](core/src/test/java/com/netflix/conductor/core/execution/mapper/JoinTaskMapperTest.java)
- [core/src/test/java/com/netflix/conductor/core/execution/mapper/SimpleTaskMapperTest.java](core/src/test/java/com/netflix/conductor/core/execution/mapper/SimpleTaskMapperTest.java)
- [core/src/test/java/com/netflix/conductor/core/execution/mapper/SubWorkflowTaskMapperTest.java](core/src/test/java/com/netflix/conductor/core/execution/mapper/SubWorkflowTaskMapperTest.java)
- [core/src/test/java/com/netflix/conductor/core/execution/mapper/TerminateTaskMapperTest.java](core/src/test/java/com/netflix/conductor/core/execution/mapper/TerminateTaskMapperTest.java)
- [core/src/test/java/com/netflix/conductor/core/execution/mapper/UserDefinedTaskMapperTest.java](core/src/test/java/com/netflix/conductor/core/execution/mapper/UserDefinedTaskMapperTest.java)
- [core/src/test/java/com/netflix/conductor/core/execution/mapper/WaitTaskMapperTest.java](core/src/test/java/com/netflix/conductor/core/execution/mapper/WaitTaskMapperTest.java)
- [core/src/test/java/com/netflix/conductor/core/execution/tasks/EventQueueResolutionTest.java](core/src/test/java/com/netflix/conductor/core/execution/tasks/EventQueueResolutionTest.java)
- [core/src/test/java/com/netflix/conductor/core/execution/tasks/InlineTest.java](core/src/test/java/com/netflix/conductor/core/execution/tasks/InlineTest.java)
- [core/src/test/java/com/netflix/conductor/core/execution/tasks/TestSubWorkflow.java](core/src/test/java/com/netflix/conductor/core/execution/tasks/TestSubWorkflow.java)
- [core/src/test/java/com/netflix/conductor/core/utils/DateTimeUtilsTest.java](core/src/test/java/com/netflix/conductor/core/utils/DateTimeUtilsTest.java)
- [core/src/test/java/com/netflix/conductor/validations/WorkflowTaskTypeConstraintTest.java](core/src/test/java/com/netflix/conductor/validations/WorkflowTaskTypeConstraintTest.java)
- [docs/documentation/configuration/workflowdef/operators/sub-workflow-task.md](docs/documentation/configuration/workflowdef/operators/sub-workflow-task.md)
- [e2e/src/test/java/io/conductor/e2e/control/SubWorkflowScheduledRaceTests.java](e2e/src/test/java/io/conductor/e2e/control/SubWorkflowScheduledRaceTests.java)
- [e2e/src/test/java/io/conductor/e2e/task/RetryPolicyTests.java](e2e/src/test/java/io/conductor/e2e/task/RetryPolicyTests.java)
- [grpc/src/main/proto/model/subworkflowparams.proto](grpc/src/main/proto/model/subworkflowparams.proto)
- [json-jq-task/src/main/java/com/netflix/conductor/tasks/json/JsonJqTransform.java](json-jq-task/src/main/java/com/netflix/conductor/tasks/json/JsonJqTransform.java)
- [json-jq-task/src/test/java/com/netflix/conductor/tasks/json/JsonJqTransformTest.java](json-jq-task/src/test/java/com/netflix/conductor/tasks/json/JsonJqTransformTest.java)
- [polyglot-clients/README.md](polyglot-clients/README.md)
- [server/src/main/resources/log4j2.xml](server/src/main/resources/log4j2.xml)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/EventTaskSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/EventTaskSpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/JsonJQTransformSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/JsonJQTransformSpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/SetVariableTaskSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/SetVariableTaskSpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/StartWorkflowSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/StartWorkflowSpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/WaitTaskSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/WaitTaskSpec.groovy)
- [test-harness/src/test/resources/json_jq_transform_result_integration_test.json](test-harness/src/test/resources/json_jq_transform_result_integration_test.json)
- [test-harness/src/test/resources/sequential_json_jq_transform_integration_test.json](test-harness/src/test/resources/sequential_json_jq_transform_integration_test.json)
- [test-harness/src/test/resources/set_variable_workflow_integration_test.json](test-harness/src/test/resources/set_variable_workflow_integration_test.json)
- [test-harness/src/test/resources/simple_workflow_1_integration_test.json](test-harness/src/test/resources/simple_workflow_1_integration_test.json)
- [test-harness/src/test/resources/simple_workflow_3_integration_test.json](test-harness/src/test/resources/simple_workflow_3_integration_test.json)
- [test-harness/src/test/resources/simple_workflow_with_resp_time_out_integration_test.json](test-harness/src/test/resources/simple_workflow_with_resp_time_out_integration_test.json)
- [test-harness/src/test/resources/start_workflow_input.json](test-harness/src/test/resources/start_workflow_input.json)
- [test-harness/src/test/resources/workflow_that_starts_another_workflow.json](test-harness/src/test/resources/workflow_that_starts_another_workflow.json)

</details>



## Overview

Conductor provides a comprehensive set of built-in system tasks that handle common workflow patterns without requiring external workers. This page documents the system tasks beyond DO_WHILE (covered in page 5.1), including tasks for HTTP calls, nested workflows, control flow, parallel execution, event handling, and data transformation.

System tasks are executed directly by the Conductor server and are registered in the `SystemTaskRegistry`. They implement the `WorkflowSystemTask` interface and are managed by the `DeciderService` during workflow execution.

**Sources:** 
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskRegistry.java]()
- [core/src/main/java/com/netflix/conductor/core/execution/DeciderService.java:86-87]()

---

## System Task Registry and Architecture

The `SystemTaskRegistry` maintains a registry of all available system tasks and provides lookup capabilities.

```mermaid
graph TB
    subgraph "Registration"
        STR["SystemTaskRegistry"]
        WST1["WorkflowSystemTask<br/>(HTTP)"]
        WST2["WorkflowSystemTask<br/>(SubWorkflow)"]
        WST3["WorkflowSystemTask<br/>(Lambda)"]
        WST4["WorkflowSystemTask<br/>(Wait)"]
        WST5["WorkflowSystemTask<br/>(Event)"]
    end
    
    subgraph "Task Execution"
        DS["DeciderService"]
        WE["WorkflowExecutor"]
        TM["TaskModel"]
    end
    
    subgraph "Task Mappers"
        HTTPM["HTTPTaskMapper"]
        SWTM["SubWorkflowTaskMapper"]
        LTM["LambdaTaskMapper"]
        WTM["WaitTaskMapper"]
        ETM["EventTaskMapper"]
    end
    
    WST1 --> STR
    WST2 --> STR
    WST3 --> STR
    WST4 --> STR
    WST5 --> STR
    
    DS --> STR
    WE --> STR
    
    HTTPM --> TM
    SWTM --> TM
    LTM --> TM
    WTM --> TM
    ETM --> TM
    
    TM --> WE
    WE --> WST1
    WE --> WST2
```

**Diagram: System Task Registration and Execution Architecture**

The registry is built from Spring beans implementing `WorkflowSystemTask` and injected into both `DeciderService` and `WorkflowExecutor` for task scheduling and execution.

**Sources:**
- [core/src/test/java/com/netflix/conductor/core/execution/TestWorkflowExecutor.java:141-143]()
- [core/src/main/java/com/netflix/conductor/core/execution/DeciderService.java:86]()

---

## System Task Types Overview

| Task Type | Purpose | Async | Requires Worker | Mapper Class |
|-----------|---------|-------|-----------------|--------------|
| `HTTP` | Execute HTTP requests | Yes | No | `HTTPTaskMapper` |
| `LAMBDA` | Execute inline JavaScript | No | No | `LambdaTaskMapper` |
| `SUB_WORKFLOW` | Execute nested workflows | Yes | No | `SubWorkflowTaskMapper` |
| `DECISION` | Conditional branching (legacy) | No | No | `DecisionTaskMapper` |
| `SWITCH` | Conditional branching | No | No | `SwitchTaskMapper` |
| `FORK_JOIN` | Parallel execution with static branches | No | No | `ForkJoinTaskMapper` |
| `FORK_JOIN_DYNAMIC` | Parallel execution with dynamic branches | No | No | `ForkJoinDynamicTaskMapper` |
| `JOIN` | Wait for parallel tasks to complete | No | No | `JoinTaskMapper` |
| `EVENT` | Publish events to external systems | No | No | `EventTaskMapper` |
| `WAIT` | Delay workflow execution | No | No | `WaitTaskMapper` |
| `TERMINATE` | Terminate workflow execution | No | No | N/A (handled inline) |
| `JSON_JQ_TRANSFORM` | Transform JSON using JQ expressions | No | No | N/A |
| `INLINE` | Execute inline code | No | No | `InlineTaskMapper` |
| `SET_VARIABLE` | Set workflow variables | No | No | N/A |
| `START_WORKFLOW` | Start a new workflow | No | No | N/A |

**Sources:**
- [core/src/test/java/com/netflix/conductor/core/execution/TestWorkflowExecutor.java:94-143]()
- [core/src/main/java/com/netflix/conductor/core/execution/DeciderService.java:69]()
- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskType.java]()

---

## HTTP Task

The HTTP task executes HTTP requests to external services. It is marked as async, meaning it schedules the request and completes asynchronously.

### Configuration

HTTP tasks are configured through `WorkflowTask` with input parameters specifying the request details:

| Parameter | Description | Required |
|-----------|-------------|----------|
| `uri` | Target URL | Yes |
| `method` | HTTP method (GET, POST, PUT, DELETE) | Yes |
| `headers` | Request headers | No |
| `body` | Request body | No |
| `connectionTimeoutMillis` | Connection timeout | No |
| `readTimeoutMillis` | Read timeout | No |

### Behavior

```mermaid
sequenceDiagram
    participant WE as WorkflowExecutor
    participant HTTP as HTTP Task
    participant TM as TaskModel
    participant Queue as QueueDAO
    
    WE->>HTTP: start(workflow, task, executor)
    HTTP->>TM: Set status to SCHEDULED
    HTTP->>Queue: Push to task queue
    HTTP-->>WE: Task scheduled
    
    Note over TM: Worker polls and executes
    
    WE->>HTTP: execute(workflow, task, executor)
    HTTP->>TM: Check task status
    alt Task Complete
        HTTP-->>WE: return true
    else Task In Progress
        HTTP-->>WE: return false
    end
```

**Diagram: HTTP Task Execution Flow**

The HTTP task is async, so it returns control after scheduling and completes when a worker updates the task.

**Sources:**
- [core/src/test/java/com/netflix/conductor/core/execution/TestWorkflowExecutor.java:109-117]()
- [core/src/main/java/com/netflix/conductor/core/execution/mapper/HTTPTaskMapper.java]()
- [core/src/main/java/com/netflix/conductor/validations/WorkflowTaskTypeConstraint.java:93-95]()

---

## Lambda Task

The Lambda task executes inline JavaScript code within the workflow. It is synchronous and executes immediately using the `ScriptEvaluator`.

### Configuration

Lambda tasks accept a `scriptExpression` parameter containing JavaScript code.

### Execution

The Lambda task executes synchronously during the `start()` phase and completes immediately with the script output. It leverages GraalVM for execution if configured.

**Sources:**
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/Lambda.java]()
- [core/src/main/java/com/netflix/conductor/core/execution/mapper/LambdaTaskMapper.java]()
- [core/src/main/java/com/netflix/conductor/core/events/ScriptEvaluator.java:28-78]()

---

## Inline Task

The Inline task executes inline code using various evaluators (Javascript, GraalJS, Python, etc.).

### Configuration

Inline tasks require `expression` and `evaluatorType` in their input parameters.

```json
{
  "name": "inline_task",
  "taskReferenceName": "inline_ref",
  "type": "INLINE",
  "inputParameters": {
    "value": "${workflow.input.data}",
    "expression": "$.value.toUpperCase()",
    "evaluatorType": "javascript"
  }
}
```

### Execution

The `Inline` class validates that both `expression` and `evaluatorType` are present [core/src/main/java/com/netflix/conductor/core/execution/tasks/Inline.java:54-68](). It then uses the corresponding `Evaluator` from the injected map to compute the result [core/src/main/java/com/netflix/conductor/core/execution/tasks/Inline.java:70-83]().

**Sources:**
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/Inline.java:39-84]()
- [core/src/test/java/com/netflix/conductor/core/execution/tasks/InlineTest.java:60-88]()

---

## Sub-Workflow Task

The Sub-Workflow task enables nested workflow execution, allowing a parent workflow to start and monitor a child workflow as a single task.

### Key Features

- **Parent-Child Relationship**: Child workflows maintain references to their parent via `parentWorkflowId` and `parentWorkflowTaskId`.
- **Status Mapping**: Child workflow status is mapped to parent task status.
- **Async Completion**: The task is async-complete, not requiring polling.
- **Inline Definitions**: Supports both pre-registered and inline workflow definitions.

### Configuration

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `name` | String | Yes* | Name of the child workflow to execute |
| `version` | Integer | No | Specific version of the child workflow |
| `workflowDefinition` | Object | No | Inline workflow definition (WorkflowDef or DSL string) |
| `taskToDomain` | Map | No | Task-to-domain mapping for the child |
| `idempotencyKey` | String | No | Key for idempotent start |

**Sources:** 
- [common/src/main/java/com/netflix/conductor/common/metadata/workflow/SubWorkflowParams.java:28-186]()
- [core/src/main/java/com/netflix/conductor/core/execution/mapper/SubWorkflowTaskMapper.java:61-92]()

---

## Execution Lifecycle (Sub-Workflow)

### Start Phase

The start phase is triggered when the task transitions from `SCHEDULED` to execution.

```mermaid
sequenceDiagram
    participant WE as WorkflowExecutor
    participant SW as SubWorkflow
    participant OM as ObjectMapper
    participant SWI as StartWorkflowInput
    
    WE->>SW: start(workflow, task, executor)
    SW->>SW: Extract subWorkflowName/Version
    
    alt Has subWorkflowDefinition
        SW->>OM: convertValue(def, WorkflowDef.class)
        OM-->>SW: WorkflowDef
    end
    
    SW->>WE: startWorkflowIdempotent(StartWorkflowInput)
    
    alt Success
        WE-->>SW: subWorkflowModel
        SW->>SW: task.setSubWorkflowId(id)
        SW->>SW: updateTaskStatus(subWorkflow, task)
    end
```

**Sources:** 
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/SubWorkflow.java:56-111]()
- [core/src/test/java/com/netflix/conductor/core/execution/tasks/TestSubWorkflow.java:71-92]()

### Status Mapping

The SubWorkflow task maps child workflow status to parent task status:

| Child Workflow Status | Parent Task Status |
|-----------------------|-------------------|
| `RUNNING` / `PAUSED` | `IN_PROGRESS` |
| `COMPLETED` | `COMPLETED` |
| `FAILED` | `FAILED` |
| `TERMINATED` | `CANCELED` |
| `TIMED_OUT` | `TIMED_OUT` |

**Sources:** 
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/SubWorkflow.java:160-199]()

---

## Fork/Join Tasks

### Fork Task

The `FORK_JOIN` task initiates parallel execution. The `ForkJoinTaskMapper` ensures that a `JOIN` task follows in the workflow definition [core/src/main/java/com/netflix/conductor/core/execution/mapper/ForkJoinTaskMapper.java:103-106]().

### Join Task

The `Join` system task checks the status of all tasks specified in its `joinOn` list.

```mermaid
sequenceDiagram
    participant WE as WorkflowExecutor
    participant JOIN as Join Task
    participant TM as TaskModel
    
    WE->>JOIN: execute(workflow, task, executor)
    JOIN->>TM: Get "joinOn" tasks
    
    alt All tasks terminal
        alt Any non-optional failed
            JOIN->>TM: Set status: FAILED
        else All successful
            JOIN->>TM: Set status: COMPLETED
        end
        JOIN-->>WE: return true
    else Some running
        JOIN-->>WE: return false
    end
```

**Sources:**
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/Join.java:59-143]()
- [core/src/main/java/com/netflix/conductor/core/execution/mapper/JoinTaskMapper.java:38-75]()

---

## Event Task

The Event task publishes messages to external or internal queues.

### Configuration

Requires a `sink` parameter. If the sink starts with `conductor`, it uses internal queues [core/src/main/java/com/netflix/conductor/core/execution/tasks/Event.java:133-147]().

### Execution

1. **Start**: Sets status to `IN_PROGRESS` and computes the queue name [core/src/main/java/com/netflix/conductor/core/execution/tasks/Event.java:59-81]().
2. **Execute**: Publishes the message to the `ObservableQueue` [core/src/main/java/com/netflix/conductor/core/execution/tasks/Event.java:84-113]().

**Sources:**
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/Event.java:39-113]()
- [core/src/main/java/com/netflix/conductor/validations/WorkflowTaskTypeConstraint.java:122-136]()

---

## Wait Task

The Wait task pauses execution for a duration or until a timestamp.

### Configuration

Accepts `duration` (e.g., "10s") or `until` (ISO-8601). Validation ensures both are not provided simultaneously [core/src/main/java/com/netflix/conductor/validations/WorkflowTaskTypeConstraint.java:231-248]().

**Sources:**
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/Wait.java]()
- [core/src/main/java/com/netflix/conductor/core/execution/mapper/WaitTaskMapper.java:87-130]()

---

## JSON JQ Transform Task

Transforms JSON using JQ expressions.

### Execution

The task uses a `LoadingCache` to store compiled `JsonQuery` objects [json-jq-task/src/main/java/com/netflix/conductor/tasks/json/JsonJqTransform.java:51](). It applies the query to the task input and stores the result in `result` and `resultList` output fields [json-jq-task/src/main/java/com/netflix/conductor/tasks/json/JsonJqTransform.java:73-93]().

**Sources:**
- [json-jq-task/src/main/java/com/netflix/conductor/tasks/json/JsonJqTransform.java:39-105]()
- [core/src/main/java/com/netflix/conductor/validations/WorkflowTaskTypeConstraint.java:111-113]()

---

## SetVariable Task

Synchronously updates workflow variables.

### Execution

The task merges its `inputData` into the workflow's variables map [core/src/main/java/com/netflix/conductor/core/execution/tasks/SetVariable.java:35-42]().

**Sources:**
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/SetVariable.java:28-48]()

---

## Terminate Task

Explicitly ends a workflow.

### Configuration

Accepts `terminationStatus` (must be terminal), `reason`, and optional `workflowOutput` [core/src/main/java/com/netflix/conductor/core/execution/tasks/Terminate.java:62-85]().

**Sources:**
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/Terminate.java:39-85]()
- [core/src/main/java/com/netflix/conductor/validations/WorkflowTaskTypeConstraint.java:214-229]()

---

## StartWorkflow Task

Initiates a new workflow in a fire-and-forget manner.

### Execution

It constructs a `StartWorkflowInput` and calls `workflowExecutor.startWorkflow()`. The task completes immediately after the start call returns [core/src/main/java/com/netflix/conductor/core/execution/tasks/StartWorkflow.java:54-85]().

**Sources:**
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/StartWorkflow.java:35-85]()
- [core/src/test/groovy/com/netflix/conductor/core/execution/tasks/StartWorkflowSpec.groovy]()

---

# Page: Event System

# Event System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [amqp/build.gradle](amqp/build.gradle)
- [amqp/src/main/java/com/netflix/conductor/contribs/queue/amqp/AMQPConnection.java](amqp/src/main/java/com/netflix/conductor/contribs/queue/amqp/AMQPConnection.java)
- [amqp/src/main/java/com/netflix/conductor/contribs/queue/amqp/AMQPObservableQueue.java](amqp/src/main/java/com/netflix/conductor/contribs/queue/amqp/AMQPObservableQueue.java)
- [amqp/src/main/java/com/netflix/conductor/contribs/queue/amqp/config/AMQPEventQueueConfiguration.java](amqp/src/main/java/com/netflix/conductor/contribs/queue/amqp/config/AMQPEventQueueConfiguration.java)
- [amqp/src/main/java/com/netflix/conductor/contribs/queue/amqp/config/AMQPEventQueueProperties.java](amqp/src/main/java/com/netflix/conductor/contribs/queue/amqp/config/AMQPEventQueueProperties.java)
- [amqp/src/main/java/com/netflix/conductor/contribs/queue/amqp/config/AMQPEventQueueProvider.java](amqp/src/main/java/com/netflix/conductor/contribs/queue/amqp/config/AMQPEventQueueProvider.java)
- [amqp/src/main/java/com/netflix/conductor/contribs/queue/amqp/config/AMQPRetryPattern.java](amqp/src/main/java/com/netflix/conductor/contribs/queue/amqp/config/AMQPRetryPattern.java)
- [amqp/src/main/java/com/netflix/conductor/contribs/queue/amqp/util/AMQPConfigurations.java](amqp/src/main/java/com/netflix/conductor/contribs/queue/amqp/util/AMQPConfigurations.java)
- [amqp/src/main/java/com/netflix/conductor/contribs/queue/amqp/util/AMQPConstants.java](amqp/src/main/java/com/netflix/conductor/contribs/queue/amqp/util/AMQPConstants.java)
- [amqp/src/main/java/com/netflix/conductor/contribs/queue/amqp/util/AMQPSettings.java](amqp/src/main/java/com/netflix/conductor/contribs/queue/amqp/util/AMQPSettings.java)
- [amqp/src/test/java/com/netflix/conductor/contribs/queue/amqp/AMQPObservableQueueTest.java](amqp/src/test/java/com/netflix/conductor/contribs/queue/amqp/AMQPObservableQueueTest.java)
- [amqp/src/test/java/com/netflix/conductor/contribs/queue/amqp/AMQPSettingsTest.java](amqp/src/test/java/com/netflix/conductor/contribs/queue/amqp/AMQPSettingsTest.java)
- [awss3-storage/build.gradle](awss3-storage/build.gradle)
- [awss3-storage/src/main/java/com/netflix/conductor/s3/config/S3Configuration.java](awss3-storage/src/main/java/com/netflix/conductor/s3/config/S3Configuration.java)
- [awss3-storage/src/main/java/com/netflix/conductor/s3/storage/S3PayloadStorage.java](awss3-storage/src/main/java/com/netflix/conductor/s3/storage/S3PayloadStorage.java)
- [awssqs-event-queue/build.gradle](awssqs-event-queue/build.gradle)
- [awssqs-event-queue/src/main/java/com/netflix/conductor/sqs/config/SQSEventQueueConfiguration.java](awssqs-event-queue/src/main/java/com/netflix/conductor/sqs/config/SQSEventQueueConfiguration.java)
- [awssqs-event-queue/src/main/java/com/netflix/conductor/sqs/config/SQSEventQueueProperties.java](awssqs-event-queue/src/main/java/com/netflix/conductor/sqs/config/SQSEventQueueProperties.java)
- [awssqs-event-queue/src/main/java/com/netflix/conductor/sqs/config/SQSEventQueueProvider.java](awssqs-event-queue/src/main/java/com/netflix/conductor/sqs/config/SQSEventQueueProvider.java)
- [awssqs-event-queue/src/main/java/com/netflix/conductor/sqs/eventqueue/SQSObservableQueue.java](awssqs-event-queue/src/main/java/com/netflix/conductor/sqs/eventqueue/SQSObservableQueue.java)
- [awssqs-event-queue/src/test/java/com/netflix/conductor/sqs/eventqueue/SQSObservableQueueTest.java](awssqs-event-queue/src/test/java/com/netflix/conductor/sqs/eventqueue/SQSObservableQueueTest.java)
- [common/src/main/java/com/netflix/conductor/common/metadata/events/EventExecution.java](common/src/main/java/com/netflix/conductor/common/metadata/events/EventExecution.java)
- [common/src/main/java/com/netflix/conductor/common/metadata/events/EventHandler.java](common/src/main/java/com/netflix/conductor/common/metadata/events/EventHandler.java)
- [core/src/main/java/com/netflix/conductor/core/LifecycleAwareComponent.java](core/src/main/java/com/netflix/conductor/core/LifecycleAwareComponent.java)
- [core/src/main/java/com/netflix/conductor/core/config/SchedulerConfiguration.java](core/src/main/java/com/netflix/conductor/core/config/SchedulerConfiguration.java)
- [core/src/main/java/com/netflix/conductor/core/events/ActionProcessor.java](core/src/main/java/com/netflix/conductor/core/events/ActionProcessor.java)
- [core/src/main/java/com/netflix/conductor/core/events/DefaultEventProcessor.java](core/src/main/java/com/netflix/conductor/core/events/DefaultEventProcessor.java)
- [core/src/main/java/com/netflix/conductor/core/events/DefaultEventQueueManager.java](core/src/main/java/com/netflix/conductor/core/events/DefaultEventQueueManager.java)
- [core/src/main/java/com/netflix/conductor/core/events/EventQueues.java](core/src/main/java/com/netflix/conductor/core/events/EventQueues.java)
- [core/src/main/java/com/netflix/conductor/core/events/queue/ConductorObservableQueue.java](core/src/main/java/com/netflix/conductor/core/events/queue/ConductorObservableQueue.java)
- [core/src/main/java/com/netflix/conductor/core/events/queue/ObservableQueue.java](core/src/main/java/com/netflix/conductor/core/events/queue/ObservableQueue.java)
- [core/src/main/resources/META-INF/additional-spring-configuration-metadata.json](core/src/main/resources/META-INF/additional-spring-configuration-metadata.json)
- [core/src/test/java/com/netflix/conductor/core/events/MockObservableQueue.java](core/src/test/java/com/netflix/conductor/core/events/MockObservableQueue.java)
- [core/src/test/java/com/netflix/conductor/core/events/MockQueueProvider.java](core/src/test/java/com/netflix/conductor/core/events/MockQueueProvider.java)
- [core/src/test/java/com/netflix/conductor/core/utils/JsonUtilsTest.java](core/src/test/java/com/netflix/conductor/core/utils/JsonUtilsTest.java)
- [grpc/src/main/proto/model/dynamicforkjointask.proto](grpc/src/main/proto/model/dynamicforkjointask.proto)
- [grpc/src/main/proto/model/dynamicforkjointasklist.proto](grpc/src/main/proto/model/dynamicforkjointasklist.proto)
- [grpc/src/main/proto/model/eventexecution.proto](grpc/src/main/proto/model/eventexecution.proto)
- [grpc/src/main/proto/model/eventhandler.proto](grpc/src/main/proto/model/eventhandler.proto)
- [grpc/src/main/proto/model/polldata.proto](grpc/src/main/proto/model/polldata.proto)
- [grpc/src/main/proto/model/rerunworkflowrequest.proto](grpc/src/main/proto/model/rerunworkflowrequest.proto)
- [kafka-event-queue/README.md](kafka-event-queue/README.md)
- [kafka-event-queue/build.gradle](kafka-event-queue/build.gradle)
- [kafka-event-queue/src/main/java/com/netflix/conductor/kafkaeq/config/KafkaEventQueueConfiguration.java](kafka-event-queue/src/main/java/com/netflix/conductor/kafkaeq/config/KafkaEventQueueConfiguration.java)
- [kafka-event-queue/src/main/java/com/netflix/conductor/kafkaeq/config/KafkaEventQueueProperties.java](kafka-event-queue/src/main/java/com/netflix/conductor/kafkaeq/config/KafkaEventQueueProperties.java)
- [kafka-event-queue/src/main/java/com/netflix/conductor/kafkaeq/config/KafkaEventQueueProvider.java](kafka-event-queue/src/main/java/com/netflix/conductor/kafkaeq/config/KafkaEventQueueProvider.java)
- [kafka-event-queue/src/main/java/com/netflix/conductor/kafkaeq/eventqueue/KafkaObservableQueue.java](kafka-event-queue/src/main/java/com/netflix/conductor/kafkaeq/eventqueue/KafkaObservableQueue.java)
- [kafka-event-queue/src/main/resources/META-INF/additional-spring-configuration-metadata.json](kafka-event-queue/src/main/resources/META-INF/additional-spring-configuration-metadata.json)
- [kafka-event-queue/src/test/java/com/netflix/conductor/kafkaeq/eventqueue/KafkaObservableQueueTest.java](kafka-event-queue/src/test/java/com/netflix/conductor/kafkaeq/eventqueue/KafkaObservableQueueTest.java)
- [rest/src/main/java/com/netflix/conductor/rest/config/RequestMappingConstants.java](rest/src/main/java/com/netflix/conductor/rest/config/RequestMappingConstants.java)
- [rest/src/main/java/com/netflix/conductor/rest/controllers/QueueAdminResource.java](rest/src/main/java/com/netflix/conductor/rest/controllers/QueueAdminResource.java)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/S3ExternalPayloadStorageE2ESpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/S3ExternalPayloadStorageE2ESpec.groovy)
- [test-harness/src/test/java/com/netflix/conductor/test/config/LocalStackS3Configuration.java](test-harness/src/test/java/com/netflix/conductor/test/config/LocalStackS3Configuration.java)
- [test-harness/src/test/resources/application-s3test.properties](test-harness/src/test/resources/application-s3test.properties)
- [workflow-event-listener/build.gradle](workflow-event-listener/build.gradle)
- [workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/archive/ArchivingWithTTLWorkflowStatusListener.java](workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/archive/ArchivingWithTTLWorkflowStatusListener.java)
- [workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/archive/ArchivingWorkflowListenerConfiguration.java](workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/archive/ArchivingWorkflowListenerConfiguration.java)
- [workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/archive/ArchivingWorkflowListenerProperties.java](workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/archive/ArchivingWorkflowListenerProperties.java)
- [workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/archive/ArchivingWorkflowStatusListener.java](workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/archive/ArchivingWorkflowStatusListener.java)
- [workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/archive/ArchivingWorkflowToS3.java](workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/archive/ArchivingWorkflowToS3.java)
- [workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/conductorqueue/ConductorQueueStatusPublisher.java](workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/conductorqueue/ConductorQueueStatusPublisher.java)
- [workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/conductorqueue/ConductorQueueStatusPublisherConfiguration.java](workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/conductorqueue/ConductorQueueStatusPublisherConfiguration.java)
- [workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/conductorqueue/ConductorQueueStatusPublisherProperties.java](workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/conductorqueue/ConductorQueueStatusPublisherProperties.java)
- [workflow-event-listener/src/test/java/com/netflix/conductor/contribs/listener/ArchivingWorkflowStatusListenerTest.java](workflow-event-listener/src/test/java/com/netflix/conductor/contribs/listener/ArchivingWorkflowStatusListenerTest.java)
- [workflow-event-listener/src/test/java/com/netflix/conductor/test/listener/WorkflowStatusPublisherIntegrationTest.java](workflow-event-listener/src/test/java/com/netflix/conductor/test/listener/WorkflowStatusPublisherIntegrationTest.java)

</details>



## Purpose and Scope

The Event System enables Conductor to react to external events (such as messages from SQS, Kafka, or other message brokers) and internal state changes by executing configured actions. These actions include starting new workflows, completing tasks, terminating workflows, or updating workflow variables.

The system is designed to be pluggable, allowing Conductor to integrate with various messaging infrastructures while maintaining a consistent internal processing logic.

Sources:
- [core/src/main/java/com/netflix/conductor/core/events/DefaultEventProcessor.java:54-57]()
- [common/src/main/java/com/netflix/conductor/common/metadata/events/EventHandler.java:146-152]()

---

## Core Components

The Event System consists of several key components that work together to process events and execute actions:

| Component | Purpose | Key Classes |
|-----------|---------|-------------|
| **Event Handler** | Configuration defining how to respond to specific events | `EventHandler` [common/src/main/java/com/netflix/conductor/common/metadata/events/EventHandler.java:31-56]() |
| **Event Execution** | Runtime tracking of event handler execution | `EventExecution` [common/src/main/java/com/netflix/conductor/common/metadata/events/EventExecution.java:29-40]() |
| **Event Actions** | Specific actions triggered by events | `EventHandler.Action` [common/src/main/java/com/netflix/conductor/common/metadata/events/EventHandler.java:143-174](), `EventHandler.StartWorkflow` [common/src/main/java/com/netflix/conductor/common/metadata/events/EventHandler.java:299-304]() |
| **Event Processor** | Dispatches actions based on incoming messages | `DefaultEventProcessor` [core/src/main/java/com/netflix/conductor/core/events/DefaultEventProcessor.java:59-64]() |
| **Action Processor** | Executes specific actions defined in an event handler | `ActionProcessor` [core/src/main/java/com/netflix/conductor/core/events/ActionProcessor.java:19-23]() |
| **Event Queues** | Registry for internal and external observable event queues | `EventQueues` [core/src/main/java/com/netflix/conductor/core/events/EventQueues.java:30-37](), `ObservableQueue` [core/src/main/java/com/netflix/conductor/core/events/queue/ObservableQueue.java:23-37]() |

Sources:
- [common/src/main/java/com/netflix/conductor/common/metadata/events/EventHandler.java:143-174]()
- [core/src/main/java/com/netflix/conductor/core/events/DefaultEventProcessor.java:59-64]()
- [core/src/main/java/com/netflix/conductor/core/events/EventQueues.java:30-37]()
- [core/src/main/java/com/netflix/conductor/core/events/queue/ObservableQueue.java:21-88]()

---

## Event System Architecture

The following diagram illustrates the flow from external message reception to Conductor internal actions.

```mermaid
graph TB
    subgraph "External Event Sources"
        SQS["SQS Queue"]
        KAFKA["Kafka Topic"]
        AMQP["AMQP Exchange"]
    end
    
    subgraph "Event Queue Layer"
        EQP["EventQueueProvider"]
        OQ["ObservableQueue"]
        EQS["EventQueues"]
    end
    
    subgraph "Event Processing"
        DEP["DefaultEventProcessor"]
        AP["ActionProcessor"]
    end
    
    subgraph "Orchestration Engine"
        MS["MetadataService"]
        ES["ExecutionService"]
        WE["WorkflowExecutor"]
    end
    
    SQS -- "Messages" --> EQP
    KAFKA -- "Messages" --> EQP
    AMQP -- "Messages" --> EQP
    
    EQP -- "getQueue()" --> OQ
    OQ -- "Registers" --> EQS
    
    EQS -- "getQueue()" --> DEP
    DEP -- "handle(ObservableQueue, Message)" --> DEP
    
    DEP -- "getEventHandlersForEvent()" --> MS
    DEP -- "execute(Action, payload)" --> AP
    
    AP -- "startWorkflow()" --> WE
    AP -- "updateTask()" --> ES
    AP -- "terminateWorkflow()" --> ES
    
    DEP -- "addEventExecution()" --> ES
```

**Event Processing Flow:**

1.  **Queue Abstraction**: `EventQueueProvider` implementations (e.g., `SQSEventQueueProvider` [awssqs-event-queue/src/main/java/com/netflix/conductor/sqs/config/SQSEventQueueProvider.java:29-32](), `KafkaEventQueueProvider` [kafka-event-queue/src/main/java/com/netflix/conductor/kafkaeq/config/KafkaEventQueueProvider.java:29-32]()) provide `ObservableQueue` instances.
2.  **Event Polling**: The `DefaultEventProcessor` polls messages from these queues [core/src/main/java/com/netflix/conductor/core/events/DefaultEventProcessor.java:113-143]().
3.  **Condition Evaluation**: For each message, the processor retrieves active `EventHandler` definitions. If a `condition` is present, it is evaluated using registered `Evaluator` instances [core/src/main/java/com/netflix/conductor/core/events/DefaultEventProcessor.java:93-94]().
4.  **Action Execution**: The `ActionProcessor` executes the specific actions (e.g., `start_workflow`) [core/src/main/java/com/netflix/conductor/core/events/ActionProcessor.java:21-22]().
5.  **Tracking**: The system records the execution status in `EventExecution` objects via `ExecutionService` [core/src/main/java/com/netflix/conductor/core/events/DefaultEventProcessor.java:118-119]().

Sources:
- [core/src/main/java/com/netflix/conductor/core/events/DefaultEventProcessor.java:113-143]()
- [core/src/main/java/com/netflix/conductor/core/events/EventQueues.java:53-68]()
- [kafka-event-queue/src/main/java/com/netflix/conductor/kafkaeq/config/KafkaEventQueueProvider.java:29-32]()

---

## EventHandler Configuration

The `EventHandler` class defines the mapping between an event and the actions to take.

### EventHandler Structure

```mermaid
classDiagram
    class EventHandler {
        +String name
        +String event
        +String condition
        +List~Action~ actions
        +boolean active
        +String evaluatorType
    }
    
    class Action {
        +Type action
        +StartWorkflow start_workflow
        +TaskDetails complete_task
        +TaskDetails fail_task
        +TerminateWorkflow terminate_workflow
        +UpdateWorkflowVariables update_workflow_variables
        +boolean expandInlineJSON
    }
    
    EventHandler "1" --> "*" Action : contains
```

### Key Fields

| Field | Type | Description |
|-------|------|-------------|
| `name` | String | Unique name of the handler [common/src/main/java/com/netflix/conductor/common/metadata/events/EventHandler.java:61-63]() |
| `event` | String | Event URI in format `type:name` (e.g., `kafka:topic_name`) [common/src/main/java/com/netflix/conductor/common/metadata/events/EventHandler.java:75-77]() |
| `condition` | String | Script expression evaluated to determine if actions should run [common/src/main/java/com/netflix/conductor/common/metadata/events/EventHandler.java:89-91]() |
| `actions` | List | List of `Action` objects to execute [common/src/main/java/com/netflix/conductor/common/metadata/events/EventHandler.java:101-103]() |

Sources:
- [common/src/main/java/com/netflix/conductor/common/metadata/events/EventHandler.java:31-56]()
- [common/src/main/java/com/netflix/conductor/common/metadata/events/EventHandler.java:143-174]()

---

## Action Types

The `EventHandler.Action.Type` enum defines the operations supported by the event system [common/src/main/java/com/netflix/conductor/common/metadata/events/EventHandler.java:146-152]():

1.  **`start_workflow`**: Triggers a new workflow instance. Requires `StartWorkflow` configuration [common/src/main/java/com/netflix/conductor/common/metadata/events/EventHandler.java:299-304]().
2.  **`complete_task`**: Completes a task in a running workflow. Uses `TaskDetails` to locate the task [common/src/main/java/com/netflix/conductor/common/metadata/events/EventHandler.java:349-354]().
3.  **`fail_task`**: Fails a task in a running workflow.
4.  **`terminate_workflow`**: Terminates a workflow instance [common/src/main/java/com/netflix/conductor/common/metadata/events/EventHandler.java:391-396]().
5.  **`update_workflow_variables`**: Updates the variables of an existing workflow instance [common/src/main/java/com/netflix/conductor/common/metadata/events/EventHandler.java:423-428]().

Sources:
- [common/src/main/java/com/netflix/conductor/common/metadata/events/EventHandler.java:146-152]()
- [common/src/main/java/com/netflix/conductor/common/metadata/events/EventHandler.java:349-354]()

---

## Event Queue Implementations

Conductor supports multiple queue types via the `ObservableQueue` interface [core/src/main/java/com/netflix/conductor/core/events/queue/ObservableQueue.java:21-88]().

### Supported Queue Types

| Type | Implementation | Description |
|------|----------------|-------------|
| **Kafka** | `KafkaObservableQueue` | Consumes from Kafka topics [kafka-event-queue/src/main/java/com/netflix/conductor/kafkaeq/eventqueue/KafkaObservableQueue.java:43-44]() |
| **SQS** | `SQSObservableQueue` | Integrates with Amazon SQS [awssqs-event-queue/src/main/java/com/netflix/conductor/sqs/eventqueue/SQSObservableQueue.java:58-59]() |
| **AMQP** | `AMQPObservableQueue` | Supports RabbitMQ and other AMQP brokers [amqp/src/main/java/com/netflix/conductor/contribs/queue/amqp/AMQPObservableQueue.java:48-49]() |
| **Conductor** | `ConductorObservableQueue` | Internal queueing mechanism [core/src/main/java/com/netflix/conductor/core/events/queue/ConductorObservableQueue.java:30-31]() |

### Kafka Integration Example
To use Kafka, the property `conductor.event-queues.kafka.enabled` must be set to `true` [kafka-event-queue/README.md:74](). The event URI follows the pattern `kafka:topic_name` [kafka-event-queue/README.md:23]().

Sources:
- [kafka-event-queue/src/main/java/com/netflix/conductor/kafkaeq/eventqueue/KafkaObservableQueue.java:43-44]()
- [awssqs-event-queue/src/main/java/com/netflix/conductor/sqs/eventqueue/SQSObservableQueue.java:58-59]()
- [kafka-event-queue/README.md:23-30]()

---

## Event Execution Tracking

The system tracks every action taken in response to an event using `EventExecution` [common/src/main/java/com/netflix/conductor/common/metadata/events/EventExecution.java:29-40]().

### EventExecution Status Lifecycle

```mermaid
stateDiagram-v2
    [*] --> IN_PROGRESS: Message Received
    IN_PROGRESS --> COMPLETED: Action Successful
    IN_PROGRESS --> FAILED: Action Error
    IN_PROGRESS --> SKIPPED: Condition Not Met
```

| Status | Code Symbol | Description |
|--------|-------------|-------------|
| **IN_PROGRESS** | `Status.IN_PROGRESS` | Processing has started [common/src/main/java/com/netflix/conductor/common/metadata/events/EventExecution.java:32]() |
| **COMPLETED** | `Status.COMPLETED` | Action executed successfully [common/src/main/java/com/netflix/conductor/common/metadata/events/EventExecution.java:33]() |
| **FAILED** | `Status.FAILED` | Action failed during execution [common/src/main/java/com/netflix/conductor/common/metadata/events/EventExecution.java:34]() |
| **SKIPPED** | `Status.SKIPPED` | Handler condition was false [common/src/main/java/com/netflix/conductor/common/metadata/events/EventExecution.java:35]() |

Sources:
- [common/src/main/java/com/netflix/conductor/common/metadata/events/EventExecution.java:31-36]()
- [core/src/main/java/com/netflix/conductor/core/events/DefaultEventProcessor.java:128-143]()

---

## Configuration Properties

The event system behavior can be tuned via `application.properties`.

| Property | Default | Description |
|----------|---------|-------------|
| `conductor.default-event-processor.enabled` | `true` | Enables the event processing engine [core/src/main/resources/META-INF/additional-spring-configuration-metadata.json:74-79]() |
| `conductor.event-processor.thread-count` | `1` | Number of threads for executing actions [core/src/main/java/com/netflix/conductor/core/events/DefaultEventProcessor.java:96-107]() |
| `conductor.event-queues.sqs.enabled` | `false` | Enables AWS SQS support [awssqs-event-queue/src/main/java/com/netflix/conductor/sqs/config/SQSEventQueueConfiguration.java:44]() |
| `conductor.event-queues.kafka.enabled` | `false` | Enables Kafka support [kafka-event-queue/README.md:74]() |

Sources:
- [core/src/main/resources/META-INF/additional-spring-configuration-metadata.json:74-79]()
- [core/src/main/java/com/netflix/conductor/core/events/DefaultEventProcessor.java:96-107]()
- [awssqs-event-queue/src/main/java/com/netflix/conductor/sqs/config/SQSEventQueueConfiguration.java:44]()

---

# Page: Worker Framework

# Worker Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/dao/CassandraBaseDAO.java](cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/dao/CassandraBaseDAO.java)
- [core/src/main/java/com/netflix/conductor/core/config/ConductorProperties.java](core/src/main/java/com/netflix/conductor/core/config/ConductorProperties.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/ExecutionConfig.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/ExecutionConfig.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/IsolatedTaskQueueProducer.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/IsolatedTaskQueueProducer.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskRegistry.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskRegistry.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorker.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorker.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorkerCoordinator.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorkerCoordinator.java)
- [core/src/main/java/com/netflix/conductor/core/utils/QueueUtils.java](core/src/main/java/com/netflix/conductor/core/utils/QueueUtils.java)
- [core/src/main/java/com/netflix/conductor/core/utils/SemaphoreUtil.java](core/src/main/java/com/netflix/conductor/core/utils/SemaphoreUtil.java)
- [core/src/main/java/com/netflix/conductor/core/utils/Utils.java](core/src/main/java/com/netflix/conductor/core/utils/Utils.java)
- [core/src/main/java/com/netflix/conductor/metrics/WorkflowMonitor.java](core/src/main/java/com/netflix/conductor/metrics/WorkflowMonitor.java)
- [core/src/main/java/org/conductoross/conductor/core/execution/ExecutorUtils.java](core/src/main/java/org/conductoross/conductor/core/execution/ExecutorUtils.java)
- [core/src/test/groovy/com/netflix/conductor/core/execution/tasks/IsolatedTaskQueueProducerSpec.groovy](core/src/test/groovy/com/netflix/conductor/core/execution/tasks/IsolatedTaskQueueProducerSpec.groovy)
- [core/src/test/java/com/netflix/conductor/core/execution/tasks/TestSystemTaskWorker.java](core/src/test/java/com/netflix/conductor/core/execution/tasks/TestSystemTaskWorker.java)
- [core/src/test/java/com/netflix/conductor/core/execution/tasks/TestSystemTaskWorkerCoordinator.java](core/src/test/java/com/netflix/conductor/core/execution/tasks/TestSystemTaskWorkerCoordinator.java)
- [core/src/test/java/com/netflix/conductor/core/utils/SemaphoreUtilTest.java](core/src/test/java/com/netflix/conductor/core/utils/SemaphoreUtilTest.java)
- [core/src/test/java/com/netflix/conductor/metrics/WorkflowMonitorTest.java](core/src/test/java/com/netflix/conductor/metrics/WorkflowMonitorTest.java)
- [core/src/test/java/org/conductoross/conductor/core/execution/ExecutorUtilsTest.java](core/src/test/java/org/conductoross/conductor/core/execution/ExecutorUtilsTest.java)
- [docs/documentation/advanced/extend.md](docs/documentation/advanced/extend.md)
- [docs/documentation/advanced/externalpayloadstorage.md](docs/documentation/advanced/externalpayloadstorage.md)
- [docs/documentation/api/index.md](docs/documentation/api/index.md)
- [docs/documentation/clientsdks/csharp-sdk.md](docs/documentation/clientsdks/csharp-sdk.md)
- [docs/documentation/clientsdks/go-sdk.md](docs/documentation/clientsdks/go-sdk.md)
- [docs/documentation/clientsdks/index.md](docs/documentation/clientsdks/index.md)
- [docs/documentation/clientsdks/java-sdk.md](docs/documentation/clientsdks/java-sdk.md)
- [docs/documentation/clientsdks/js-sdk.md](docs/documentation/clientsdks/js-sdk.md)
- [docs/documentation/clientsdks/python-sdk.md](docs/documentation/clientsdks/python-sdk.md)
- [docs/resources/related.md](docs/resources/related.md)

</details>



The Worker Framework provides the client-side infrastructure for executing tasks in Conductor workflows. Workers are external processes that poll for tasks, execute business logic, and report results back to the Conductor server. This page provides an overview of the worker architecture, polling models, and the client SDK ecosystem.

**Related Pages:**
- See [Task Polling and Coordination](#7.1) for detailed coverage of `WorkflowTaskCoordinator` and the polling lifecycle
- See [Client SDKs](#7.2) for SDK-specific implementation details and integration patterns

## Overview

Workers in Conductor are client-side components that execute tasks within workflows. They operate independently of the Conductor server and follow a **pull-based model**:

1.  **Poll**: Workers request tasks from the server using `GET /tasks/poll/{taskType}` (REST) or equivalent gRPC calls.
2.  **Execute**: Workers run task-specific business logic.
3.  **Update**: Workers submit results via `POST /tasks` (REST) using `TaskResult` objects.

This architecture decouples task execution from workflow orchestration, enabling independent deployment, polyglot implementations, and horizontal scaling.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Worker Processes (External)"
        W1["Worker Instance 1<br/>taskType: 'encode_video'<br/>Java SDK"]
        W2["Worker Instance 2<br/>taskType: 'encode_video'<br/>Python SDK"]
        W3["Worker Instance 3<br/>taskType: 'send_notification'<br/>Go SDK"]
    end
    
    subgraph "Conductor Server"
        API["REST/gRPC API<br/>TaskResource"]
        ES["ExecutionService<br/>poll(), updateTask()"]
        QueueDAO["QueueDAO<br/>pop(), push()"]
        ExecDAO["ExecutionDAOFacade<br/>getTask(), updateTask()"]
    end
    
    W1 -->|"poll('encode_video')"| API
    W2 -->|"poll('encode_video')"| API
    W3 -->|"poll('send_notification')"| API
    API --> ES
    ES --> QueueDAO
    ES --> ExecDAO
    
    W1 -->|"updateTask(TaskResult)"| API
    W2 -->|"updateTask(TaskResult)"| API
    W3 -->|"updateTask(TaskResult)"| API
```

**Diagram: Worker Framework Architecture with Code Entity References**

Sources:
- [core/src/main/java/com/netflix/conductor/service/ExecutionService.java:100-208]()
- [core/src/main/java/com/netflix/conductor/dao/QueueDAO.java:20-60]()

## Worker Communication Flow

Workers interact with the Conductor server through a request-response cycle. The server exposes both REST and gRPC endpoints for task operations.

### Poll and Execute Sequence

```mermaid
sequenceDiagram
    participant W as "Worker<br/>(Client SDK)"
    participant API as "REST/gRPC API<br/>TaskResource"
    participant ES as "ExecutionService"
    participant QD as "QueueDAO"
    participant EDF as "ExecutionDAOFacade"
    
    W->>API: "GET /tasks/poll/{taskType}"
    API->>ES: "poll(taskType, workerId, domain)"
    ES->>QD: "pop(queueName, count, timeout)"
    QD-->>ES: "List<String> taskIds"
    ES->>EDF: "getTask(taskId)"
    EDF-->>ES: "TaskModel"
    ES->>EDF: "updateTask(status=IN_PROGRESS)"
    ES-->>API: "Task"
    API-->>W: "Task"
    
    Note over W: Execute business logic
    
    W->>API: "POST /tasks (TaskResult)"
    API->>ES: "updateTask(TaskResult)"
    ES->>EDF: "updateTask(TaskModel)"
    ES->>ES: "Trigger WorkflowExecutor.decide()"
    ES-->>API: "Updated TaskModel"
    API-->>W: "200 OK"
```

**Diagram: Worker Poll and Update Flow with Method Calls**

The flow demonstrates:
1.  `ExecutionService.poll()` retrieves tasks from `QueueDAO` and updates status to `IN_PROGRESS`.
2.  Workers execute business logic independently.
3.  `ExecutionService.updateTask()` persists results and triggers workflow progression.

Sources:
- [core/src/main/java/com/netflix/conductor/service/ExecutionService.java:100-208]()
- [core/src/main/java/com/netflix/conductor/service/ExecutionService.java:264-266]()

## Task Polling and Queue Management

Tasks are managed through `QueueDAO` operations. The queue name is constructed using `QueueUtils.getQueueName()` [core/src/main/java/com/netflix/conductor/core/utils/QueueUtils.java:48-66]() based on `taskType`, `domain`, `isolationGroupId`, and `executionNamespace`.

### Polling Process
The server-side polling mechanism follows these steps:
1.  **Queue Pop**: `QueueDAO.pop` extracts task IDs from the queue [core/src/main/java/com/netflix/conductor/service/ExecutionService.java:124-125]().
2.  **Validation**: Checks if task exists and passes concurrency/rate limits.
3.  **Status Update**: Sets `status = IN_PROGRESS` and records the `workerId` [core/src/main/java/com/netflix/conductor/service/ExecutionService.java:181-185]().
4.  **Persistence**: `ExecutionDAOFacade.updateTask()` saves the state before returning the task to the client.

### Queue Name Construction
The `QueueUtils` class provides utilities for constructing and parsing queue names [core/src/main/java/com/netflix/conductor/core/utils/QueueUtils.java:20-115](). A typical queue name follows the format `domain:taskType@executionNamespace-isolationGroupId`.

Sources:
- [core/src/main/java/com/netflix/conductor/core/utils/QueueUtils.java:48-66]()
- [core/src/main/java/com/netflix/conductor/service/ExecutionService.java:100-208]()

## TaskResult Model

The `TaskResult` class encapsulates the outcome of task execution submitted by workers [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskResult.java:31-325]().

### Status Values and Workflow Impact

| Status | Description | Workflow Impact |
|--------|-------------|-----------------|
| `COMPLETED` | Task succeeded | Workflow proceeds to next task |
| `FAILED` | Task failed | Retry if configured, else workflow fails |
| `FAILED_WITH_TERMINAL_ERROR` | Unrecoverable failure | Workflow fails without retry |
| `IN_PROGRESS` | Task still running | Worker will be called again after `callbackAfterSeconds` |

### Execution Logs
Workers can attach logs using `TaskExecLog` [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskExecLog.java:20-100](). These are stored via `ExecutionDAOFacade.addTaskExecutionLogs()` and used for debugging in the UI.

Sources:
- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskResult.java:31-325]()
- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskExecLog.java:20-100]()

## Client SDK Ecosystem

Conductor provides official SDKs in multiple languages to enable polyglot participation in workflows [docs/documentation/clientsdks/index.md:9-17]().

### Java SDK Example
The Java SDK provides the `Worker` interface and `TaskRunnerConfigurer` for automated polling [docs/documentation/clientsdks/java-sdk.md:72-148]().

```java
public class GreetWorker implements Worker {
    @Override
    public String getTaskDefName() { return "greet"; }

    @Override
    public TaskResult execute(Task task) {
        String name = (String) task.getInputData().get("name");
        TaskResult result = new TaskResult(task);
        result.setStatus(TaskResult.Status.COMPLETED);
        result.addOutputData("greeting", "Hello, " + name + "!");
        return result;
    }
}
```

Sources:
- [docs/documentation/clientsdks/java-sdk.md:72-148]()
- [docs/documentation/clientsdks/index.md:9-17]()

## System Task Workers

Conductor includes internal workers for built-in system tasks (e.g., HTTP, Lambda). These are managed within the server by the `SystemTaskWorkerCoordinator` [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorkerCoordinator.java:37-63]().

```mermaid
graph TD
    subgraph "Conductor Server"
        STWC["SystemTaskWorkerCoordinator<br/>@EventListener(ApplicationReadyEvent.class)"]
        STW["SystemTaskWorker<br/>pollAndExecute()"]
        STR["SystemTaskRegistry<br/>asyncSystemTasks"]
        QD["QueueDAO<br/>pop()"]
        ASTE["AsyncSystemTaskExecutor<br/>execute()"]
    end

    STWC -- "initializes" --> STR
    STWC -- "starts polling" --> STW
    STW -- "polls" --> QD
    STW -- "executes via" --> ASTE
    ASTE -- "logic in" --> WorkflowSystemTask[WorkflowSystemTask]
```

**Diagram: System Task Worker Architecture**

The `SystemTaskWorker` uses `ExecutionConfig` to manage thread pools and semaphores [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorker.java:57-74](). Configuration properties such as `conductor.app.systemTaskWorkerThreadCount` [core/src/main/java/com/netflix/conductor/core/config/ConductorProperties.java:109-110]() control the concurrency of these internal workers.

Sources:
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorkerCoordinator.java:37-63]()
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorker.java:76-157]()
- [core/src/main/java/com/netflix/conductor/core/config/ConductorProperties.java:109-113]()

---

# Page: Task Polling and Coordination

# Task Polling and Coordination

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/dao/CassandraBaseDAO.java](cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/dao/CassandraBaseDAO.java)
- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/Task.java](common/src/main/java/com/netflix/conductor/common/metadata/tasks/Task.java)
- [core/src/main/java/com/netflix/conductor/core/config/ConductorProperties.java](core/src/main/java/com/netflix/conductor/core/config/ConductorProperties.java)
- [core/src/main/java/com/netflix/conductor/core/execution/AsyncSystemTaskExecutor.java](core/src/main/java/com/netflix/conductor/core/execution/AsyncSystemTaskExecutor.java)
- [core/src/main/java/com/netflix/conductor/core/execution/DeciderService.java](core/src/main/java/com/netflix/conductor/core/execution/DeciderService.java)
- [core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutor.java](core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutor.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/ExecutionConfig.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/ExecutionConfig.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/IsolatedTaskQueueProducer.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/IsolatedTaskQueueProducer.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskRegistry.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskRegistry.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorker.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorker.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorkerCoordinator.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorkerCoordinator.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/WorkflowSystemTask.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/WorkflowSystemTask.java)
- [core/src/main/java/com/netflix/conductor/core/reconciliation/WorkflowReconciler.java](core/src/main/java/com/netflix/conductor/core/reconciliation/WorkflowReconciler.java)
- [core/src/main/java/com/netflix/conductor/core/reconciliation/WorkflowSweeper.java](core/src/main/java/com/netflix/conductor/core/reconciliation/WorkflowSweeper.java)
- [core/src/main/java/com/netflix/conductor/core/utils/QueueUtils.java](core/src/main/java/com/netflix/conductor/core/utils/QueueUtils.java)
- [core/src/main/java/com/netflix/conductor/core/utils/SemaphoreUtil.java](core/src/main/java/com/netflix/conductor/core/utils/SemaphoreUtil.java)
- [core/src/main/java/com/netflix/conductor/core/utils/Utils.java](core/src/main/java/com/netflix/conductor/core/utils/Utils.java)
- [core/src/main/java/com/netflix/conductor/dao/ExecutionDAO.java](core/src/main/java/com/netflix/conductor/dao/ExecutionDAO.java)
- [core/src/main/java/com/netflix/conductor/dao/IndexDAO.java](core/src/main/java/com/netflix/conductor/dao/IndexDAO.java)
- [core/src/main/java/com/netflix/conductor/metrics/WorkflowMonitor.java](core/src/main/java/com/netflix/conductor/metrics/WorkflowMonitor.java)
- [core/src/main/java/com/netflix/conductor/service/ExecutionLockService.java](core/src/main/java/com/netflix/conductor/service/ExecutionLockService.java)
- [core/src/main/java/com/netflix/conductor/service/ExecutionService.java](core/src/main/java/com/netflix/conductor/service/ExecutionService.java)
- [core/src/main/java/org/conductoross/conductor/core/execution/ExecutorUtils.java](core/src/main/java/org/conductoross/conductor/core/execution/ExecutorUtils.java)
- [core/src/main/java/org/conductoross/conductor/core/execution/SweeperProperties.java](core/src/main/java/org/conductoross/conductor/core/execution/SweeperProperties.java)
- [core/src/main/java/org/conductoross/conductor/core/execution/WorkflowSweeper.java](core/src/main/java/org/conductoross/conductor/core/execution/WorkflowSweeper.java)
- [core/src/test/groovy/com/netflix/conductor/core/execution/AsyncSystemTaskExecutorTest.groovy](core/src/test/groovy/com/netflix/conductor/core/execution/AsyncSystemTaskExecutorTest.groovy)
- [core/src/test/groovy/com/netflix/conductor/core/execution/tasks/IsolatedTaskQueueProducerSpec.groovy](core/src/test/groovy/com/netflix/conductor/core/execution/tasks/IsolatedTaskQueueProducerSpec.groovy)
- [core/src/test/java/com/netflix/conductor/core/execution/TestDeciderOutcomes.java](core/src/test/java/com/netflix/conductor/core/execution/TestDeciderOutcomes.java)
- [core/src/test/java/com/netflix/conductor/core/execution/TestDeciderService.java](core/src/test/java/com/netflix/conductor/core/execution/TestDeciderService.java)
- [core/src/test/java/com/netflix/conductor/core/execution/TestWorkflowExecutor.java](core/src/test/java/com/netflix/conductor/core/execution/TestWorkflowExecutor.java)
- [core/src/test/java/com/netflix/conductor/core/execution/tasks/TestSystemTaskWorker.java](core/src/test/java/com/netflix/conductor/core/execution/tasks/TestSystemTaskWorker.java)
- [core/src/test/java/com/netflix/conductor/core/execution/tasks/TestSystemTaskWorkerCoordinator.java](core/src/test/java/com/netflix/conductor/core/execution/tasks/TestSystemTaskWorkerCoordinator.java)
- [core/src/test/java/com/netflix/conductor/core/reconciliation/TestWorkflowSweeper.java](core/src/test/java/com/netflix/conductor/core/reconciliation/TestWorkflowSweeper.java)
- [core/src/test/java/com/netflix/conductor/core/utils/SemaphoreUtilTest.java](core/src/test/java/com/netflix/conductor/core/utils/SemaphoreUtilTest.java)
- [core/src/test/java/com/netflix/conductor/dao/ExecutionDAOTest.java](core/src/test/java/com/netflix/conductor/dao/ExecutionDAOTest.java)
- [core/src/test/java/com/netflix/conductor/metrics/WorkflowMonitorTest.java](core/src/test/java/com/netflix/conductor/metrics/WorkflowMonitorTest.java)
- [core/src/test/java/com/netflix/conductor/service/ExecutionServiceTest.java](core/src/test/java/com/netflix/conductor/service/ExecutionServiceTest.java)
- [core/src/test/java/org/conductoross/conductor/core/execution/ExecutorUtilsTest.java](core/src/test/java/org/conductoross/conductor/core/execution/ExecutorUtilsTest.java)
- [core/src/test/java/org/conductoross/conductor/core/execution/WorkflowSweeperTest.java](core/src/test/java/org/conductoross/conductor/core/execution/WorkflowSweeperTest.java)
- [docs/design/2026-07-09-lock-contention-decider-requeue.md](docs/design/2026-07-09-lock-contention-decider-requeue.md)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/DynamicForkJoinLockContentionSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/DynamicForkJoinLockContentionSpec.groovy)

</details>



## Purpose and Scope

This document details the mechanisms by which Conductor coordinates task execution, focusing on the polling loop for tasks, the lifecycle of tasks from scheduling to completion, and how results are reported back to the system. It covers the interaction between external workers and the `ExecutionService`, as well as the internal `SystemTaskWorkerCoordinator` for system tasks.

## Task Polling Loop

External workers interact with Conductor through a polling mechanism to retrieve tasks. The `ExecutionService` handles these polling requests by interacting with the `QueueDAO` and `ExecutionDAOFacade`.

### Polling Sequence

```mermaid
sequenceDiagram
    participant W["Worker"]
    participant ES["ExecutionService"]
    participant QD["QueueDAO"]
    participant EDAO["ExecutionDAOFacade"]
    participant M["Monitors"]

    W->>ES: "poll(taskType, workerId, domain, count, timeout)"
    ES->>QD: "pop(queueName, count, timeout)"
    alt "Tasks available"
        QD-->>ES: "List<taskId>"
        loop "For each taskId"
            ES->>EDAO: "getTaskModel(taskId)"
            alt "TaskModel exists and not terminal"
                ES->>EDAO: "exceedsInProgressLimit(taskModel)"
                alt "Exceeds limit"
                    ES->>QD: "postpone(queueName, taskId, priority, postponeSecs)"
                else "Within limit"
                    ES->>EDAO: "updateTask(taskModel)"
                    ES-->>W: "List<Task>"
                end
            else "TaskModel not found or terminal"
                ES->>QD: "remove(queueName, taskId)"
            end
        end
    else "No tasks available"
        QD-->>ES: "Empty list"
        ES-->>W: "Empty list"
    end
    alt "Error during poll"
        ES->>M: "recordTaskPollError(taskType, domain, exception)"
    end
```

1.  **Worker Polls**: An external worker initiates a poll request to `ExecutionService.poll()` [core/src/main/java/com/netflix/conductor/service/ExecutionService.java:94-112]().
2.  **Queue Pop**: `ExecutionService` calls `queueDAO.pop()` to retrieve task IDs from the relevant queue [core/src/main/java/com/netflix/conductor/service/ExecutionService.java:122]().
3.  **Task Validation**: For each `taskId`, `ExecutionService` fetches the `TaskModel` [core/src/main/java/com/netflix/conductor/service/ExecutionService.java:137]().
    *   If the task is terminal or missing, it is removed from the queue [core/src/main/java/com/netflix/conductor/service/ExecutionService.java:140]().
    *   **Concurrency Check**: `executionDAOFacade.exceedsInProgressLimit()` checks if the task definition's `concurrencyLimit` is reached [core/src/main/java/com/netflix/conductor/service/ExecutionService.java:145](). If so, the task is postponed [core/src/main/java/com/netflix/conductor/service/ExecutionService.java:147-151]().
4.  **Task Assignment**: If valid, the task is updated to `IN_PROGRESS` and returned to the worker [core/src/main/java/com/netflix/conductor/service/ExecutionService.java:181-184]().

Sources:
- [core/src/main/java/com/netflix/conductor/service/ExecutionService.java:94-184]()
- [core/src/main/java/com/netflix/conductor/dao/QueueDAO.java:44-46]()

## System Task Worker Coordination

Internal system tasks (e.g., HTTP, JSON_JQ_TRANSFORM) are managed by the `SystemTaskWorkerCoordinator`.

### System Task Execution Flow

```mermaid
sequenceDiagram
    participant STWC["SystemTaskWorkerCoordinator"]
    participant STW["SystemTaskWorker"]
    participant WST["WorkflowSystemTask"]
    participant WE["WorkflowExecutor"]
    participant QD["QueueDAO"]

    STWC->>STWC: "initSystemTaskExecutor() (ApplicationReadyEvent)"
    loop "For each async system task"
        STWC->>STW: "startPolling(systemTask)"
        STW->>QD: "pop(queueName, count, timeout)"
        STW->>WST: "execute(workflow, task, workflowExecutor)"
        alt "Task Completed"
            STW->>WE: "updateTask(taskResult)"
            STW->>WE: "decide(workflowId)"
        else "Task Pending (e.g. Wait/Join)"
            STW->>QD: "postpone(taskId, offset)"
        end
    end
```

1.  **Initialization**: `SystemTaskWorkerCoordinator` starts on `ApplicationReadyEvent` [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorkerCoordinator.java:54-55]().
2.  **Polling**: It triggers `SystemTaskWorker.startPolling()` for all registered asynchronous system tasks [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorkerCoordinator.java:56-58]().
3.  **Execution**: The `SystemTaskWorker` executes the task logic via the `WorkflowSystemTask` interface [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorker.java:100]().
4.  **Post-Execution**: If the task completes, `WorkflowExecutor.updateTask()` and `WorkflowExecutor.decide()` are called to progress the workflow [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorker.java:105-106]().

Sources:
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorkerCoordinator.java:37-70]()
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorker.java:70-120]()

## Task Lifecycle and Execution

The lifecycle of a task is governed by the `DeciderService` and the `WorkflowExecutor`.

### Task Scheduling

Tasks are scheduled during workflow evaluation. The `DeciderService` evaluates the workflow state and determines the next set of tasks to be scheduled [core/src/main/java/com/netflix/conductor/core/execution/DeciderService.java:104-125]().

1.  **Decide**: `WorkflowExecutor.decide()` is called when a workflow needs evaluation [core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutor.java:109-112]().
2.  **Mapping**: `DeciderService` uses `TaskMapper` implementations to transform `WorkflowTask` definitions into `TaskModel` instances [core/src/main/java/com/netflix/conductor/core/execution/DeciderService.java:70-102]().
3.  **Queueing**: Scheduled tasks are pushed to the `QueueDAO` via the `ExecutionDAOFacade` [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java:1-100]().

### Task Result Reporting

When a worker completes a task, it reports a `TaskResult` [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskResult.java:33]().

```mermaid
sequenceDiagram
    participant W["Worker"]
    participant ES["ExecutionService"]
    participant WE["WorkflowExecutor"]
    participant EDAO["ExecutionDAOFacade"]
    participant IDAO["IndexDAO"]

    W->>ES: "updateTask(taskResult)"
    ES->>WE: "updateTask(taskResult)"
    WE->>EDAO: "getTaskModel(taskId)"
    WE->>EDAO: "updateTask(taskModel)"
    WE->>IDAO: "asyncIndexTask(taskSummary)"
    WE->>WE: "decide(workflowId)"
```

1.  **Update**: `ExecutionService.updateTask()` receives the result [core/src/main/java/com/netflix/conductor/service/ExecutionService.java:200]().
2.  **Persistence**: `WorkflowExecutor` updates the `TaskModel` status (e.g., `COMPLETED`, `FAILED`) [core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutor.java:77]().
3.  **Indexing**: The task is indexed for search via `IndexDAO.asyncIndexTask()` [core/src/main/java/com/netflix/conductor/dao/IndexDAO.java:49-55]().
4.  **Progression**: The `WorkflowExecutor` immediately triggers a `decide()` call to schedule the next task in the workflow [core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutor.java:109]().

Sources:
- [core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutor.java:71-112]()
- [core/src/main/java/com/netflix/conductor/core/execution/DeciderService.java:104-150]()
- [core/src/main/java/com/netflix/conductor/dao/IndexDAO.java:49-55]()

## Workflow Reconciliation (Sweeper)

The `WorkflowSweeper` acts as a safety mechanism to ensure workflows don't get stuck due to missed events or queue failures.

1.  **Sweep**: The sweeper polls for active workflows and triggers a `decide()` call [core/src/main/java/com/netflix/conductor/core/reconciliation/WorkflowSweeper.java:86-102]().
2.  **Unack**: If a workflow is not terminal, it is "unacked" in the decider queue with a timeout (jittered) to ensure it is re-evaluated later [core/src/main/java/com/netflix/conductor/core/reconciliation/WorkflowSweeper.java:118-131]().
3.  **Repair**: The `WorkflowRepairService` may be invoked during a sweep to fix inconsistent task states [core/src/main/java/com/netflix/conductor/core/reconciliation/WorkflowSweeper.java:96-99]().

Sources:
- [core/src/main/java/com/netflix/conductor/core/reconciliation/WorkflowSweeper.java:51-131]()
- [core/src/main/java/com/netflix/conductor/core/config/ConductorProperties.java:43-53]()

## Key Data Models

| Entity | Role | Source |
| :--- | :--- | :--- |
| `TaskModel` | Internal representation of a task instance. | [core/src/main/java/com/netflix/conductor/model/TaskModel.java]() |
| `TaskResult` | Data transfer object for workers to report completion. | [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskResult.java:33]() |
| `WorkflowModel` | Internal representation of a workflow instance. | [core/src/main/java/com/netflix/conductor/model/WorkflowModel.java]() |
| `Task.Status` | Enum defining task lifecycle states (SCHEDULED, IN_PROGRESS, etc). | [common/src/main/java/com/netflix/conductor/common/metadata/tasks/Task.java:36-48]() |

Sources:
- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/Task.java:36-48]()
- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskResult.java:33-40]()

---

# Page: Client SDKs

# Client SDKs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/src/main/java/com/netflix/conductor/common/metadata/workflow/RerunWorkflowRequest.java](common/src/main/java/com/netflix/conductor/common/metadata/workflow/RerunWorkflowRequest.java)
- [common/src/main/java/com/netflix/conductor/common/metadata/workflow/StartWorkflowRequest.java](common/src/main/java/com/netflix/conductor/common/metadata/workflow/StartWorkflowRequest.java)
- [docs/documentation/advanced/extend.md](docs/documentation/advanced/extend.md)
- [docs/documentation/advanced/externalpayloadstorage.md](docs/documentation/advanced/externalpayloadstorage.md)
- [docs/documentation/api/index.md](docs/documentation/api/index.md)
- [docs/documentation/clientsdks/csharp-sdk.md](docs/documentation/clientsdks/csharp-sdk.md)
- [docs/documentation/clientsdks/go-sdk.md](docs/documentation/clientsdks/go-sdk.md)
- [docs/documentation/clientsdks/index.md](docs/documentation/clientsdks/index.md)
- [docs/documentation/clientsdks/java-sdk.md](docs/documentation/clientsdks/java-sdk.md)
- [docs/documentation/clientsdks/js-sdk.md](docs/documentation/clientsdks/js-sdk.md)
- [docs/documentation/clientsdks/python-sdk.md](docs/documentation/clientsdks/python-sdk.md)
- [docs/resources/related.md](docs/resources/related.md)
- [grpc-client/build.gradle](grpc-client/build.gradle)
- [grpc-client/src/main/java/com/netflix/conductor/client/grpc/ClientBase.java](grpc-client/src/main/java/com/netflix/conductor/client/grpc/ClientBase.java)
- [grpc-client/src/main/java/com/netflix/conductor/client/grpc/MetadataClient.java](grpc-client/src/main/java/com/netflix/conductor/client/grpc/MetadataClient.java)
- [grpc-client/src/main/java/com/netflix/conductor/client/grpc/TaskClient.java](grpc-client/src/main/java/com/netflix/conductor/client/grpc/TaskClient.java)
- [grpc-client/src/main/java/com/netflix/conductor/client/grpc/WorkflowClient.java](grpc-client/src/main/java/com/netflix/conductor/client/grpc/WorkflowClient.java)
- [grpc-server/src/main/java/com/netflix/conductor/grpc/server/service/EventServiceImpl.java](grpc-server/src/main/java/com/netflix/conductor/grpc/server/service/EventServiceImpl.java)
- [grpc-server/src/main/java/com/netflix/conductor/grpc/server/service/GRPCHelper.java](grpc-server/src/main/java/com/netflix/conductor/grpc/server/service/GRPCHelper.java)
- [grpc-server/src/main/java/com/netflix/conductor/grpc/server/service/MetadataServiceImpl.java](grpc-server/src/main/java/com/netflix/conductor/grpc/server/service/MetadataServiceImpl.java)
- [grpc-server/src/main/java/com/netflix/conductor/grpc/server/service/TaskServiceImpl.java](grpc-server/src/main/java/com/netflix/conductor/grpc/server/service/TaskServiceImpl.java)
- [grpc-server/src/main/java/com/netflix/conductor/grpc/server/service/WorkflowServiceImpl.java](grpc-server/src/main/java/com/netflix/conductor/grpc/server/service/WorkflowServiceImpl.java)
- [grpc/src/main/proto/grpc/event_service.proto](grpc/src/main/proto/grpc/event_service.proto)
- [grpc/src/main/proto/grpc/metadata_service.proto](grpc/src/main/proto/grpc/metadata_service.proto)
- [grpc/src/main/proto/grpc/search.proto](grpc/src/main/proto/grpc/search.proto)
- [grpc/src/main/proto/grpc/task_service.proto](grpc/src/main/proto/grpc/task_service.proto)
- [grpc/src/main/proto/grpc/workflow_service.proto](grpc/src/main/proto/grpc/workflow_service.proto)

</details>



This document describes the client SDK ecosystem for Conductor, which provides language-specific libraries for building task workers, managing workflows, and interacting with the Conductor server. These SDKs abstract the underlying REST and gRPC communication protocols, enabling developers to build distributed workflow applications in their preferred programming language.

For details on the underlying task polling and coordination mechanisms, see [Task Polling and Coordination](#7.1). For information about the communication protocols these SDKs use, see [Communication Protocols](#8).

---

## Available SDK Ecosystem

Conductor maintains official SDKs for multiple programming languages, each hosted in separate repositories to enable independent release cycles and language-specific tooling.

| SDK | Repository | Primary Protocol | Package Manager |
|-----|-----------|------------------|-----------------|
| **Java SDK** | [conductor-oss/java-sdk](https://github.com/conductor-oss/java-sdk) | REST, gRPC | Maven Central |
| **Python SDK** | [conductor-oss/python-sdk](https://github.com/conductor-oss/python-sdk) | REST | PyPI |
| **JavaScript/TypeScript SDK** | [conductor-oss/javascript-sdk](https://github.com/conductor-oss/javascript-sdk) | REST | npm |
| **Go SDK** | [conductor-oss/go-sdk](https://github.com/conductor-oss/go-sdk) | gRPC | Go modules |
| **C# SDK** | [conductor-oss/csharp-sdk](https://github.com/conductor-oss/csharp-sdk) | REST | NuGet |

The Conductor server exposes both REST (JSON over HTTP) and gRPC (Protocol Buffers) APIs. The gRPC implementation is defined in the `grpc` module using `.proto` files [grpc/src/main/proto/grpc/task_service.proto:1-47](), which are then implemented by services like `TaskServiceImpl` [grpc-server/src/main/java/com/netflix/conductor/grpc/server/service/TaskServiceImpl.java:40-43]() and `WorkflowServiceImpl` [grpc-server/src/main/java/com/netflix/conductor/grpc/server/service/WorkflowServiceImpl.java:42-43]().

**Sources:** [docs/documentation/clientsdks/java-sdk.md:5-8](), [grpc/src/main/proto/grpc/task_service.proto:14-47](), [grpc-server/src/main/java/com/netflix/conductor/grpc/server/service/TaskServiceImpl.java:40-43]()

---

## SDK Architecture and Core Components

The SDKs serve as the bridge between "Natural Language Space" (business logic) and "Code Entity Space" (Conductor's internal models).

```mermaid
graph TB
    subgraph "Application Code (Natural Language Space)"
        App["Application Business Logic"]
        WorkerImpl["Worker Implementation<br/>implements Worker interface"]
    end
    
    subgraph "Code Entity Space - SDK Client Layer"
        TC["TaskClient<br/>(com.netflix.conductor.client.grpc.TaskClient)"]
        WC["WorkflowClient<br/>(com.netflix.conductor.client.grpc.WorkflowClient)"]
        MC["MetadataClient<br/>(com.netflix.conductor.client.grpc.MetadataClient)"]
    end
    
    subgraph "Communication Layer"
        Stub["ServiceBlockingStub<br/>(TaskServiceBlockingStub)"]
        PM["ProtoMapper<br/>(com.netflix.conductor.grpc.ProtoMapper)"]
    end
    
    subgraph "Conductor Server"
        GRPC_S["TaskServiceImpl<br/>(com.netflix.conductor.grpc.server.service.TaskServiceImpl)"]
        ES["ExecutionService<br/>(com.netflix.conductor.service.ExecutionService)"]
    end
    
    App --> WC
    App --> MC
    App --> WorkerImpl
    
    WorkerImpl -.polls.-> TC
    TC --> Stub
    Stub --> GRPC_S
    GRPC_S --> ES
    
    TC -.uses.-> PM
    WC -.uses.-> PM
```

**SDK Component Architecture (gRPC Example)**

This diagram illustrates how the gRPC-based clients (like `TaskClient`) interact with the server. The `TaskClient` uses a `TaskServiceBlockingStub` [grpc-client/src/main/java/com/netflix/conductor/client/grpc/TaskClient.java:39]() to communicate with the `TaskServiceImpl` on the server [grpc-server/src/main/java/com/netflix/conductor/grpc/server/service/TaskServiceImpl.java:40](). Data conversion between internal models and Protobuf messages is handled by the `ProtoMapper` [grpc-server/src/main/java/com/netflix/conductor/grpc/server/service/TaskServiceImpl.java:43]().

**Sources:** [grpc-client/src/main/java/com/netflix/conductor/client/grpc/TaskClient.java:37-44](), [grpc-server/src/main/java/com/netflix/conductor/grpc/server/service/TaskServiceImpl.java:40-60](), [grpc-client/src/main/java/com/netflix/conductor/client/grpc/WorkflowClient.java:35-42]()

---

## Common SDK Capabilities

### Task Worker Registration

Workers implement the `Worker` interface [docs/documentation/clientsdks/java-sdk.md:77-92]() or use annotations like `@WorkerTask` [docs/documentation/clientsdks/java-sdk.md:204-220]().

```mermaid
sequenceDiagram
    participant Worker as Worker Implementation
    participant TC as TaskClient (gRPC/REST)
    participant Server as TaskServiceImpl (Server)
    participant ES as ExecutionService (Core)
    
    loop Polling
        TC->>Server: poll(PollRequest)
        Server->>ES: poll(taskType, workerId, domain, 1, timeout)
        ES-->>Server: List<Task>
        Server-->>TC: PollResponse (TaskPb)
        TC-->>Worker: Task (Converted via ProtoMapper)
    end
    
    Worker->>Worker: execute(Task)
    
    Worker->>TC: updateTask(TaskResult)
    TC->>Server: updateTask(UpdateTaskRequest)
    Server->>ES: updateTask(TaskResult)
```

**Task Worker Polling Cycle**

In the gRPC implementation, the `TaskClient.pollTask` method [grpc-client/src/main/java/com/netflix/conductor/client/grpc/TaskClient.java:59-72]() calls the server's `poll` RPC. The server's `TaskServiceImpl` delegates this to `ExecutionService.poll` [grpc-server/src/main/java/com/netflix/conductor/grpc/server/service/TaskServiceImpl.java:63-81]().

**Sources:** [grpc-client/src/main/java/com/netflix/conductor/client/grpc/TaskClient.java:59-72](), [grpc-server/src/main/java/com/netflix/conductor/grpc/server/service/TaskServiceImpl.java:63-81](), [docs/documentation/clientsdks/java-sdk.md:77-92]()

### Workflow Management

The `WorkflowClient` provides programmatic access to workflow lifecycle operations:

- **Start Workflow**: Uses `StartWorkflowRequest` [common/src/main/java/com/netflix/conductor/common/metadata/workflow/StartWorkflowRequest.java:27]() to initiate execution.
- **Get Status**: `getWorkflow` retrieves current execution state [grpc-client/src/main/java/com/netflix/conductor/client/grpc/WorkflowClient.java:67-77]().
- **Management**: Operations like `deleteWorkflow` [grpc-client/src/main/java/com/netflix/conductor/client/grpc/WorkflowClient.java:118-126]() allow cleaning up workflow history.

**Sources:** [grpc-client/src/main/java/com/netflix/conductor/client/grpc/WorkflowClient.java:55-58](), [grpc-client/src/main/java/com/netflix/conductor/client/grpc/WorkflowClient.java:67-77](), [common/src/main/java/com/netflix/conductor/common/metadata/workflow/StartWorkflowRequest.java:27-55]()

---

## Java SDK Integration

The Java SDK is the primary reference implementation.

### Dependency Configuration

The SDK requires Java 17+ [docs/documentation/clientsdks/java-sdk.md:38]().

**Gradle:**
```gradle
implementation 'org.conductoross:conductor-client:5.0.1'
```

**Maven:**
```xml
<dependency>
    <groupId>org.conductoross</groupId>
    <artifactId>conductor-client</artifactId>
    <version>5.0.1</version>
</dependency>
```

**Sources:** [docs/documentation/clientsdks/java-sdk.md:38-59]()

### Worker Implementation Patterns

Developers can implement workers using two primary patterns:

1.  **Interface Implementation**: Implement `Worker` and define `getTaskDefName()` and `execute(Task)` [docs/documentation/clientsdks/java-sdk.md:186-202]().
2.  **Annotation-based**: Use `@WorkerTask` on methods to automatically register them as workers [docs/documentation/clientsdks/java-sdk.md:204-220]().

**Sources:** [docs/documentation/clientsdks/java-sdk.md:183-220]()

---

## gRPC Client Implementation

The gRPC clients extend `ClientBase` [grpc-client/src/main/java/com/netflix/conductor/client/grpc/ClientBase.java]() and use `ProtoMapper` for data conversion.

```mermaid
graph LR
    subgraph "Client Entities (Code Entity Space)"
        TC["TaskClient"]
        WC["WorkflowClient"]
        MC["MetadataClient"]
    end

    subgraph "gRPC Stubs"
        TS["TaskServiceBlockingStub"]
        WS["WorkflowServiceBlockingStub"]
        MS["MetadataServiceBlockingStub"]
    end

    subgraph "Server Services"
        TSI["TaskServiceImpl"]
        WSI["WorkflowServiceImpl"]
        MSI["MetadataServiceImpl"]
    end

    TC --> TS
    WC --> WS
    MC --> MS
    
    TS -.network.-> TSI
    WS -.network.-> WSI
    MS -.network.-> MSI
```

**gRPC Client-Server Mapping**

The `MetadataClient` provides methods like `registerWorkflowDef` [grpc-client/src/main/java/com/netflix/conductor/client/grpc/MetadataClient.java:47-53]() which maps to `MetadataServiceImpl.createWorkflow` [grpc-server/src/main/java/com/netflix/conductor/grpc/server/service/MetadataServiceImpl.java:49-56]().

**Sources:** [grpc-client/src/main/java/com/netflix/conductor/client/grpc/TaskClient.java:39-44](), [grpc-client/src/main/java/com/netflix/conductor/client/grpc/WorkflowClient.java:37-42](), [grpc-client/src/main/java/com/netflix/conductor/client/grpc/MetadataClient.java:30-40]()

### Error Handling in gRPC

The `GRPCHelper` class on the server side manages the conversion of internal exceptions into gRPC `StatusException` instances [grpc-server/src/main/java/com/netflix/conductor/grpc/server/service/GRPCHelper.java:86-97](). It uses `DebugInfo` to include stack traces in the gRPC metadata trailers [grpc-server/src/main/java/com/netflix/conductor/grpc/server/service/GRPCHelper.java:88-94]().

**Sources:** [grpc-server/src/main/java/com/netflix/conductor/grpc/server/service/GRPCHelper.java:86-101]()

---

## Integration Patterns

### 1. Simple Task Polling
Workers use `TaskClient.pollTask` to retrieve work. The server-side `TaskServiceImpl` uses a default `POLL_TIMEOUT_MS` of 100ms [grpc-server/src/main/java/com/netflix/conductor/grpc/server/service/TaskServiceImpl.java:46](), while `MAX_POLL_TIMEOUT_MS` is capped at 5000ms [grpc-server/src/main/java/com/netflix/conductor/grpc/server/service/TaskServiceImpl.java:47]().

### 2. Batch Polling
For high-throughput scenarios, `batchPoll` allows retrieving multiple tasks in a single request [grpc-client/src/main/java/com/netflix/conductor/client/grpc/TaskClient.java:101-117](). The server streams these tasks back to the client [grpc/src/main/proto/grpc/task_service.proto:19]().

### 3. Workflow Definition and Execution
Workflows are defined using `WorkflowDef` [common/src/main/java/com/netflix/conductor/common/metadata/workflow/StartWorkflowRequest.java:47]() and registered via `MetadataClient`. Execution is triggered via `WorkflowClient.startWorkflow`, which returns a unique `workflowId` [grpc-client/src/main/java/com/netflix/conductor/client/grpc/WorkflowClient.java:55-58]().

**Sources:** [grpc-server/src/main/java/com/netflix/conductor/grpc/server/service/TaskServiceImpl.java:46-47](), [grpc-client/src/main/java/com/netflix/conductor/client/grpc/TaskClient.java:101-117](), [grpc-client/src/main/java/com/netflix/conductor/client/grpc/WorkflowClient.java:55-58]()

---

# Page: Communication Protocols

# Communication Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java](common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java)
- [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java](common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java)
- [common/src/main/java/com/netflix/conductor/common/run/TaskSummary.java](common/src/main/java/com/netflix/conductor/common/run/TaskSummary.java)
- [common/src/main/java/com/netflix/conductor/common/run/Workflow.java](common/src/main/java/com/netflix/conductor/common/run/Workflow.java)
- [common/src/main/java/com/netflix/conductor/common/run/WorkflowSummary.java](common/src/main/java/com/netflix/conductor/common/run/WorkflowSummary.java)
- [common/src/main/java/org/conductoross/conductor/model/SignalResponse.java](common/src/main/java/org/conductoross/conductor/model/SignalResponse.java)
- [common/src/test/java/com/netflix/conductor/common/workflow/WorkflowDefValidatorTest.java](common/src/test/java/com/netflix/conductor/common/workflow/WorkflowDefValidatorTest.java)
- [core/src/main/java/com/netflix/conductor/core/execution/NotificationResult.java](core/src/main/java/com/netflix/conductor/core/execution/NotificationResult.java)
- [core/src/main/java/com/netflix/conductor/service/TaskServiceImpl.java](core/src/main/java/com/netflix/conductor/service/TaskServiceImpl.java)
- [core/src/test/java/com/netflix/conductor/core/execution/NotificationResultTest.java](core/src/test/java/com/netflix/conductor/core/execution/NotificationResultTest.java)
- [docs/devguide/how-tos/Workflows/handling-errors.md](docs/devguide/how-tos/Workflows/handling-errors.md)
- [docs/documentation/configuration/workflowdef/index.md](docs/documentation/configuration/workflowdef/index.md)
- [e2e/src/test/java/io/conductor/e2e/task/SignalTaskTest.java](e2e/src/test/java/io/conductor/e2e/task/SignalTaskTest.java)
- [es7-persistence/src/main/resources/mappings_docType_workflow.json](es7-persistence/src/main/resources/mappings_docType_workflow.json)
- [es8-persistence/src/main/resources/template_workflow.json](es8-persistence/src/main/resources/template_workflow.json)
- [grpc/src/main/java/com/netflix/conductor/grpc/AbstractProtoMapper.java](grpc/src/main/java/com/netflix/conductor/grpc/AbstractProtoMapper.java)
- [grpc/src/main/proto/model/startworkflowrequest.proto](grpc/src/main/proto/model/startworkflowrequest.proto)
- [grpc/src/main/proto/model/tasksummary.proto](grpc/src/main/proto/model/tasksummary.proto)
- [grpc/src/main/proto/model/workflow.proto](grpc/src/main/proto/model/workflow.proto)
- [grpc/src/main/proto/model/workflowdef.proto](grpc/src/main/proto/model/workflowdef.proto)
- [grpc/src/main/proto/model/workflowsummary.proto](grpc/src/main/proto/model/workflowsummary.proto)
- [grpc/src/main/proto/model/workflowtask.proto](grpc/src/main/proto/model/workflowtask.proto)
- [os-persistence-v3/src/main/resources/mappings_docType_workflow.json](os-persistence-v3/src/main/resources/mappings_docType_workflow.json)
- [rest/src/main/java/com/netflix/conductor/rest/controllers/TaskResource.java](rest/src/main/java/com/netflix/conductor/rest/controllers/TaskResource.java)
- [rest/src/main/java/com/netflix/conductor/rest/controllers/WorkflowResource.java](rest/src/main/java/com/netflix/conductor/rest/controllers/WorkflowResource.java)
- [rest/src/main/java/com/netflix/conductor/rest/controllers/WorkflowSignalResponder.java](rest/src/main/java/com/netflix/conductor/rest/controllers/WorkflowSignalResponder.java)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/SignalTaskSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/SignalTaskSpec.groovy)
- [test-harness/src/test/resources/signal_sub_wf_child_integration_test.json](test-harness/src/test/resources/signal_sub_wf_child_integration_test.json)

</details>



Conductor provides two communication protocols for programmatic interaction with the server: REST and gRPC. Both protocols expose the same core functionality for managing workflows, tasks, and metadata, but differ in their serialization formats, performance characteristics, and client integration approaches.

## Protocol Overview

Conductor supports two primary communication protocols:

| Protocol | Serialization | Port | Primary Use Case |
|----------|--------------|------|------------------|
| **REST** | JSON over HTTP | 8080 | Web UIs, general clients, cross-language compatibility |
| **gRPC** | Protocol Buffers | Configured separately | High-performance Java clients, binary serialization benefits |

Both protocols are enabled by default in the Conductor server. The REST API is implemented using Spring MVC controllers, while gRPC services are implemented in the `grpc-server` module.

**Sources:** [rest/src/main/java/com/netflix/conductor/rest/controllers/TaskResource.java:54-56](), [grpc/src/main/java/com/netflix/conductor/grpc/AbstractProtoMapper.java:66-67]()

### Protocol Architecture

The following diagram illustrates how external clients interact with the internal service layer through the two protocol adapters.

```mermaid
graph TB
    subgraph "External Clients"
        WebUI["Web UI<br/>(React)"]
        JavaSDK["conductor-client<br/>(Java SDK)"]
        PythonSDK["conductor-python<br/>(Python SDK)"]
    end
    
    subgraph "API Layer - conductor-server"
        RestAPI["TaskResource<br/>WorkflowResource<br/>(REST Controllers)"]
        GrpcAPI["WorkflowServiceImpl<br/>TaskServiceImpl<br/>(gRPC Services)"]
    end
    
    subgraph "Serialization Logic"
        JsonSer["Jackson<br/>(JSON)"]
        ProtoBuf["AbstractProtoMapper<br/>(ProtoBuf)"]
    end
    
    subgraph "Core Service Layer"
        WorkflowService["WorkflowService"]
        TaskService["TaskService"]
        MetadataService["MetadataService"]
    end
    
    WebUI --> RestAPI
    PythonSDK --> RestAPI
    JavaSDK --> RestAPI
    JavaSDK -.gRPC.-> GrpcAPI
    
    RestAPI --> JsonSer
    GrpcAPI --> ProtoBuf
    
    JsonSer --> WorkflowService
    ProtoBuf --> WorkflowService
    JsonSer --> TaskService
    ProtoBuf --> TaskService
```

**Sources:** [rest/src/main/java/com/netflix/conductor/rest/controllers/TaskResource.java:58-64](), [rest/src/main/java/com/netflix/conductor/rest/controllers/WorkflowResource.java:63-71](), [grpc/src/main/java/com/netflix/conductor/grpc/AbstractProtoMapper.java:67-157]()

## REST API

The REST API provides HTTP-based access to Conductor functionality using JSON serialization. It is the primary interface used by the Web UI and most client SDKs. For details, see [REST API](#8.1).

### Endpoint Structure

The REST API is organized into resource-based endpoints using Spring MVC `@RestController` classes.

| Resource | Base Path | Key Operations | Example Controller |
|----------|-----------|----------------|--------------------|
| Workflow Execution | `/workflow` | Start, pause, resume, terminate workflows | `WorkflowResource` [rest/src/main/java/com/netflix/conductor/rest/controllers/WorkflowResource.java:59]() |
| Task Management | `/tasks` | Poll tasks, update task status, get details | `TaskResource` [rest/src/main/java/com/netflix/conductor/rest/controllers/TaskResource.java:55]() |

### Example: Polling and Updating Tasks
The `TaskResource` provides endpoints for workers to fetch and update work.

```java
@GetMapping("/poll/{tasktype}")
public ResponseEntity<Task> poll(
        @PathVariable("tasktype") String taskType,
        @RequestParam(value = "workerid", required = false) String workerId,
        @RequestParam(value = "domain", required = false) String domain) {
    return Optional.ofNullable(taskService.poll(taskType, workerId, domain))
            .map(ResponseEntity::ok)
            .orElse(ResponseEntity.noContent().build());
}
```
[rest/src/main/java/com/netflix/conductor/rest/controllers/TaskResource.java:66-76]()

**Sources:** [rest/src/main/java/com/netflix/conductor/rest/controllers/TaskResource.java:54-154](), [rest/src/main/java/com/netflix/conductor/rest/controllers/WorkflowResource.java:58-160]()

## gRPC Protocol

The gRPC protocol provides high-performance communication using Protocol Buffers. It is used for low-latency communication and benefits from binary serialization. For details, see [gRPC Protocol](#8.2).

### Protocol Buffer Message Mapping

The `AbstractProtoMapper` handles the bidirectional conversion between Java domain objects (from `conductor-common`) and Protocol Buffer messages.

```mermaid
graph LR
    subgraph "Java Domain (conductor-common)"
        WorkflowDef_J["WorkflowDef"]
        WorkflowTask_J["WorkflowTask"]
        Workflow_J["Workflow"]
        Task_J["Task"]
    end
    
    subgraph "Mapper (conductor-grpc)"
        Mapper["AbstractProtoMapper"]
    end
    
    subgraph "Proto Messages (conductor-proto)"
        WorkflowDef_P["WorkflowDefPb.WorkflowDef"]
        WorkflowTask_P["WorkflowTaskPb.WorkflowTask"]
        Workflow_P["WorkflowPb.Workflow"]
        Task_P["TaskPb.Task"]
    end
    
    WorkflowDef_J -- "toProto()" --> Mapper --> WorkflowDef_P
    WorkflowDef_P -- "fromProto()" --> Mapper --> WorkflowDef_J
    
    WorkflowTask_J -- "toProto()" --> Mapper --> WorkflowTask_P
    WorkflowTask_P -- "fromProto()" --> Mapper --> WorkflowTask_J

    Workflow_J -- "toProto()" --> Mapper --> Workflow_P
    Workflow_P -- "fromProto()" --> Mapper --> Workflow_J
```

**Sources:** [grpc/src/main/java/com/netflix/conductor/grpc/AbstractProtoMapper.java:1|67-157](), [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java:36](), [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java:40]()

### Key Conversion Logic
The mapper provides methods to convert complex structures, including nested tasks and maps of parameters.

| Entity | Java Class | Proto Message |
|--------|------------|---------------|
| Workflow Definition | `WorkflowDef` | `WorkflowDefPb.WorkflowDef` |
| Workflow Task | `WorkflowTask` | `WorkflowTaskPb.WorkflowTask` |
| Workflow Execution | `Workflow` | `WorkflowPb.Workflow` |
| Task Execution | `Task` | `TaskPb.Task` |
| Workflow Summary | `WorkflowSummary` | `WorkflowSummaryPb.WorkflowSummary` |

**Sources:** [grpc/src/main/java/com/netflix/conductor/grpc/AbstractProtoMapper.java:24-54](), [grpc/src/main/proto/model/workflowdef.proto:14](), [grpc/src/main/proto/model/workflowtask.proto:13]()

## Data Models and Serialization

Both protocols rely on the same underlying data models defined in `conductor-common`.

### Workflow and Task Definitions
`WorkflowDef` defines the structure of a workflow, including its version and a list of `WorkflowTask` objects.
[common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java:36-55]()

### Runtime State
`Workflow` and `Task` represent the active state of an execution. These models include fields for status, input/output data, and execution timing.
[common/src/main/java/com/netflix/conductor/common/run/Workflow.java:31-82](), [common/src/main/java/com/netflix/conductor/common/run/WorkflowSummary.java:35-70]()

### Complex Types
Input and output parameters are stored as `Map<String, Object>` in Java, which are mapped to `google.protobuf.Value` in the gRPC protocol to support arbitrary JSON-like structures.
[common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java:54](), [grpc/src/main/proto/model/workflowtask.proto:24]()

**Sources:** [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java:36-70](), [common/src/main/java/com/netflix/conductor/common/run/Workflow.java:31-61](), [grpc/src/main/proto/model/workflowdef.proto:14-43]()

---

# Page: REST API

# REST API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/src/main/java/com/netflix/conductor/common/model/BulkResponse.java](common/src/main/java/com/netflix/conductor/common/model/BulkResponse.java)
- [common/src/main/java/org/conductoross/conductor/model/SignalResponse.java](common/src/main/java/org/conductoross/conductor/model/SignalResponse.java)
- [core/src/main/java/com/netflix/conductor/core/execution/NotificationResult.java](core/src/main/java/com/netflix/conductor/core/execution/NotificationResult.java)
- [core/src/main/java/com/netflix/conductor/dao/MetadataDAO.java](core/src/main/java/com/netflix/conductor/dao/MetadataDAO.java)
- [core/src/main/java/com/netflix/conductor/service/AdminService.java](core/src/main/java/com/netflix/conductor/service/AdminService.java)
- [core/src/main/java/com/netflix/conductor/service/AdminServiceImpl.java](core/src/main/java/com/netflix/conductor/service/AdminServiceImpl.java)
- [core/src/main/java/com/netflix/conductor/service/EventService.java](core/src/main/java/com/netflix/conductor/service/EventService.java)
- [core/src/main/java/com/netflix/conductor/service/EventServiceImpl.java](core/src/main/java/com/netflix/conductor/service/EventServiceImpl.java)
- [core/src/main/java/com/netflix/conductor/service/MetadataService.java](core/src/main/java/com/netflix/conductor/service/MetadataService.java)
- [core/src/main/java/com/netflix/conductor/service/MetadataServiceImpl.java](core/src/main/java/com/netflix/conductor/service/MetadataServiceImpl.java)
- [core/src/main/java/com/netflix/conductor/service/TaskService.java](core/src/main/java/com/netflix/conductor/service/TaskService.java)
- [core/src/main/java/com/netflix/conductor/service/TaskServiceImpl.java](core/src/main/java/com/netflix/conductor/service/TaskServiceImpl.java)
- [core/src/main/java/com/netflix/conductor/service/WorkflowBulkService.java](core/src/main/java/com/netflix/conductor/service/WorkflowBulkService.java)
- [core/src/main/java/com/netflix/conductor/service/WorkflowBulkServiceImpl.java](core/src/main/java/com/netflix/conductor/service/WorkflowBulkServiceImpl.java)
- [core/src/main/java/com/netflix/conductor/service/WorkflowService.java](core/src/main/java/com/netflix/conductor/service/WorkflowService.java)
- [core/src/main/java/com/netflix/conductor/service/WorkflowServiceImpl.java](core/src/main/java/com/netflix/conductor/service/WorkflowServiceImpl.java)
- [core/src/test/java/com/netflix/conductor/core/execution/NotificationResultTest.java](core/src/test/java/com/netflix/conductor/core/execution/NotificationResultTest.java)
- [core/src/test/java/com/netflix/conductor/service/EventServiceTest.java](core/src/test/java/com/netflix/conductor/service/EventServiceTest.java)
- [core/src/test/java/com/netflix/conductor/service/MetadataServiceTest.java](core/src/test/java/com/netflix/conductor/service/MetadataServiceTest.java)
- [core/src/test/java/com/netflix/conductor/service/TaskServiceTest.java](core/src/test/java/com/netflix/conductor/service/TaskServiceTest.java)
- [core/src/test/java/com/netflix/conductor/service/WorkflowServiceTest.java](core/src/test/java/com/netflix/conductor/service/WorkflowServiceTest.java)
- [e2e/src/test/java/io/conductor/e2e/task/SignalTaskTest.java](e2e/src/test/java/io/conductor/e2e/task/SignalTaskTest.java)
- [postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresMetadataDAO.java](postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresMetadataDAO.java)
- [postgres-persistence/src/test/java/com/netflix/conductor/postgres/dao/PostgresMetadataDAOTest.java](postgres-persistence/src/test/java/com/netflix/conductor/postgres/dao/PostgresMetadataDAOTest.java)
- [redis-persistence/src/main/java/com/netflix/conductor/redis/dao/BaseDynoDAO.java](redis-persistence/src/main/java/com/netflix/conductor/redis/dao/BaseDynoDAO.java)
- [redis-persistence/src/main/java/com/netflix/conductor/redis/dao/RedisEventHandlerDAO.java](redis-persistence/src/main/java/com/netflix/conductor/redis/dao/RedisEventHandlerDAO.java)
- [redis-persistence/src/main/java/com/netflix/conductor/redis/dao/RedisPollDataDAO.java](redis-persistence/src/main/java/com/netflix/conductor/redis/dao/RedisPollDataDAO.java)
- [redis-persistence/src/main/java/com/netflix/conductor/redis/dao/RedisRateLimitingDAO.java](redis-persistence/src/main/java/com/netflix/conductor/redis/dao/RedisRateLimitingDAO.java)
- [redis-persistence/src/test/java/com/netflix/conductor/redis/dao/BaseDynoDAOTest.java](redis-persistence/src/test/java/com/netflix/conductor/redis/dao/BaseDynoDAOTest.java)
- [redis-persistence/src/test/java/com/netflix/conductor/redis/dao/RedisEventHandlerDAOTest.java](redis-persistence/src/test/java/com/netflix/conductor/redis/dao/RedisEventHandlerDAOTest.java)
- [redis-persistence/src/test/java/com/netflix/conductor/redis/dao/RedisPollDataDAOTest.java](redis-persistence/src/test/java/com/netflix/conductor/redis/dao/RedisPollDataDAOTest.java)
- [redis-persistence/src/test/java/com/netflix/conductor/redis/dao/RedisRateLimitDAOTest.java](redis-persistence/src/test/java/com/netflix/conductor/redis/dao/RedisRateLimitDAOTest.java)
- [rest/src/main/java/com/netflix/conductor/rest/controllers/ApplicationExceptionMapper.java](rest/src/main/java/com/netflix/conductor/rest/controllers/ApplicationExceptionMapper.java)
- [rest/src/main/java/com/netflix/conductor/rest/controllers/MetadataResource.java](rest/src/main/java/com/netflix/conductor/rest/controllers/MetadataResource.java)
- [rest/src/main/java/com/netflix/conductor/rest/controllers/TaskResource.java](rest/src/main/java/com/netflix/conductor/rest/controllers/TaskResource.java)
- [rest/src/main/java/com/netflix/conductor/rest/controllers/WorkflowBulkResource.java](rest/src/main/java/com/netflix/conductor/rest/controllers/WorkflowBulkResource.java)
- [rest/src/main/java/com/netflix/conductor/rest/controllers/WorkflowResource.java](rest/src/main/java/com/netflix/conductor/rest/controllers/WorkflowResource.java)
- [rest/src/main/java/com/netflix/conductor/rest/controllers/WorkflowSignalResponder.java](rest/src/main/java/com/netflix/conductor/rest/controllers/WorkflowSignalResponder.java)
- [rest/src/test/java/com/netflix/conductor/rest/controllers/ApplicationExceptionMapperTest.java](rest/src/test/java/com/netflix/conductor/rest/controllers/ApplicationExceptionMapperTest.java)
- [rest/src/test/java/com/netflix/conductor/rest/controllers/MetadataResourceTest.java](rest/src/test/java/com/netflix/conductor/rest/controllers/MetadataResourceTest.java)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/SignalTaskSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/SignalTaskSpec.groovy)
- [test-harness/src/test/resources/signal_sub_wf_child_integration_test.json](test-harness/src/test/resources/signal_sub_wf_child_integration_test.json)
- [ui/src/data/workflow.js](ui/src/data/workflow.js)

</details>



## Purpose and Scope

This document describes Conductor's REST API, which provides HTTP/JSON endpoints for managing workflow definitions, executing workflows, polling and updating tasks, configuring event handlers, and performing administrative operations. The REST API is the primary interface for external clients, the React UI, and most language SDKs to interact with Conductor's orchestration engine.

For information about the gRPC protocol alternative, see [gRPC Protocol](#8.2). For details about client SDKs that consume these APIs, see [Client SDKs](#7.2).

---

## REST API Architecture

### Technology Stack

The REST API is implemented using **Spring MVC** with the following components:

- **Framework**: Spring Boot with `@RestController` annotations [rest/src/main/java/com/netflix/conductor/rest/controllers/TaskResource.java:54]()
- **JSON Serialization**: Jackson `ObjectMapper` for request/response conversion
- **Validation**: Jakarta Bean Validation (`@Valid`, `@NotNull`, `@NotEmpty` annotations) [core/src/main/java/com/netflix/conductor/service/MetadataService.java:27-30]()
- **API Documentation**: OpenAPI 3.0 (Swagger) annotations via `io.swagger.v3.oas.annotations` [rest/src/main/java/com/netflix/conductor/rest/controllers/TaskResource.java:45]()
- **Exception Handling**: `@RestControllerAdvice` for global error mapping [rest/src/main/java/com/netflix/conductor/rest/controllers/ApplicationExceptionMapper.java:39]()

The API follows a layered architecture where REST controllers delegate to service interfaces, which in turn interact with the core engine and data access layer:

Title: REST API Service Layer Interaction
```mermaid
graph TB
    Client["HTTP Clients<br/>(UI, SDKs, curl)"]
    
    subgraph "REST Layer (Controllers)"
        MetadataResource["MetadataResource<br/>/api/metadata"]
        WorkflowResource["WorkflowResource<br/>/api/workflow"]
        TaskResource["TaskResource<br/>/api/tasks"]
        EventResource["EventResource<br/>/api/event"]
        AdminResource["AdminResource<br/>/api/admin"]
    end
    
    subgraph "Service Layer (Interfaces)"
        MetadataService["MetadataService"]
        WorkflowService["WorkflowService"]
        TaskService["TaskService"]
        EventService["EventService"]
        AdminService["AdminService"]
        WorkflowBulkService["WorkflowBulkService"]
    end
    
    subgraph "Core Engine & Persistence"
        WorkflowExecutor["WorkflowExecutor"]
        ExecutionService["ExecutionService"]
        MetadataDAO["MetadataDAO"]
        QueueDAO["QueueDAO"]
    end
    
    Client --> MetadataResource
    Client --> WorkflowResource
    Client --> TaskResource
    Client --> EventResource
    Client --> AdminResource
    
    MetadataResource --> MetadataService
    WorkflowResource --> WorkflowService
    WorkflowResource --> WorkflowBulkService
    TaskResource --> TaskService
    EventResource --> EventService
    AdminResource --> AdminService
    
    MetadataService --> MetadataDAO
    WorkflowService --> WorkflowExecutor
    WorkflowService --> ExecutionService
    TaskService --> ExecutionService
    TaskService --> QueueDAO
```

Sources: [rest/src/main/java/com/netflix/conductor/rest/controllers/TaskResource.java:58-64](), [rest/src/main/java/com/netflix/conductor/rest/controllers/WorkflowResource.java:63-71](), [core/src/main/java/com/netflix/conductor/service/TaskServiceImpl.java:49-55](), [core/src/main/java/com/netflix/conductor/service/WorkflowServiceImpl.java:43-54](), [core/src/main/java/com/netflix/conductor/service/MetadataServiceImpl.java:42-58]()

---

## API Categories

Conductor's REST API is organized into five primary resource categories:

| Resource | Base Path | Purpose | Primary Service |
|----------|-----------|---------|-----------------|
| **Metadata** | `/api/metadata` | Manage workflow and task definitions | `MetadataService` |
| **Workflow** | `/api/workflow` | Execute and monitor workflow instances | `WorkflowService`, `WorkflowBulkService` |
| **Task** | `/api/tasks` | Poll for tasks and update task results | `TaskService` |
| **Event** | `/api/event` | Configure event handlers | `EventService` |
| **Admin** | `/api/admin` | System administration and queue management | `AdminService` |

---

## Metadata API

The `MetadataResource` controller provides CRUD operations for workflow definitions (`WorkflowDef`) and task definitions (`TaskDef`).

### Workflow Definition Endpoints

| HTTP Method | Path | Operation | Description |
|-------------|------|-----------|-------------|
| `POST` | `/workflow` | `create()` | Register a new workflow definition [rest/src/main/java/com/netflix/conductor/rest/controllers/MetadataResource.java:51-71]() |
| `POST` | `/workflow/validate` | `validate()` | Validate a workflow definition without registering [rest/src/main/java/com/netflix/conductor/rest/controllers/MetadataResource.java:73-77]() |
| `PUT` | `/workflow` | `update()` | Update existing workflow definitions (bulk) [rest/src/main/java/com/netflix/conductor/rest/controllers/MetadataResource.java:79-83]() |
| `GET` | `/workflow/{name}` | `get()` | Retrieve workflow definition by name and optional version [rest/src/main/java/com/netflix/conductor/rest/controllers/MetadataResource.java:85-91]() |
| `GET` | `/workflow` | `getAll()` | Retrieve all workflow definitions [rest/src/main/java/com/netflix/conductor/rest/controllers/MetadataResource.java:93-108]() |
| `GET` | `/workflow/names-and-versions` | `getWorkflowNamesAndVersions()` | Get workflow names and version numbers only [rest/src/main/java/com/netflix/conductor/rest/controllers/MetadataResource.java:110-113]() |
| `GET` | `/workflow/latest-versions` | `getAllWorkflowsWithLatestVersions()` | Get latest version of each workflow [rest/src/main/java/com/netflix/conductor/rest/controllers/MetadataResource.java:132-135]() |
| `DELETE` | `/workflow/{name}/{version}` | `unregisterWorkflowDef()` | Remove a specific workflow version [rest/src/main/java/com/netflix/conductor/rest/controllers/MetadataResource.java:138-145]() |

### Task Definition Endpoints

| HTTP Method | Path | Operation | Description |
|-------------|------|-----------|-------------|
| `POST` | `/taskdefs` | `registerTaskDef()` | Register new task definitions (bulk) [rest/src/main/java/com/netflix/conductor/rest/controllers/MetadataResource.java:147-151]() |
| `PUT` | `/taskdefs` | `registerTaskDef()` | Update an existing task definition [rest/src/main/java/com/netflix/conductor/rest/controllers/MetadataResource.java:153-157]() |
| `GET` | `/taskdefs` | `getTaskDefs()` | Retrieve all task definitions [rest/src/main/java/com/netflix/conductor/rest/controllers/MetadataResource.java:159-163]() |
| `GET` | `/taskdefs/{tasktype}` | `getTaskDef()` | Retrieve a specific task definition [rest/src/main/java/com/netflix/conductor/rest/controllers/MetadataResource.java:165-169]() |

Sources: [rest/src/main/java/com/netflix/conductor/rest/controllers/MetadataResource.java:41-170](), [core/src/main/java/com/netflix/conductor/service/MetadataService.java:33-177]()

---

## Workflow API

The Workflow API handles workflow instance lifecycle operations including starting, pausing, resuming, restarting, terminating, and searching for workflow executions.

### Workflow Execution Flow

Title: Workflow Execution Sequence
```mermaid
sequenceDiagram
    participant Client["HTTP Client"]
    participant WorkflowResource["WorkflowResource"]
    participant WorkflowService["WorkflowServiceImpl"]
    participant WorkflowExecutor["WorkflowExecutor"]
    
    Client->>WorkflowResource: POST /workflow (StartWorkflowRequest)
    WorkflowResource->>WorkflowService: startWorkflow(request)
    WorkflowService->>WorkflowExecutor: startWorkflow(StartWorkflowInput)
    WorkflowExecutor-->>WorkflowService: workflowId
    WorkflowService-->>WorkflowResource: workflowId
    WorkflowResource-->>Client: workflowId
```

Sources: [rest/src/main/java/com/netflix/conductor/rest/controllers/WorkflowResource.java:73-79](), [core/src/main/java/com/netflix/conductor/service/WorkflowServiceImpl.java:62-64]()

### Workflow Endpoints

#### Individual Workflow Endpoints

| HTTP Method | Path | Purpose |
|-------------|------|---------|
| `POST` | `/workflow` | Start a new workflow execution using `StartWorkflowRequest` [rest/src/main/java/com/netflix/conductor/rest/controllers/WorkflowResource.java:73-79]() |
| `POST` | `/workflow/{name}` | Start a new workflow execution by name and version [rest/src/main/java/com/netflix/conductor/rest/controllers/WorkflowResource.java:81-92]() |
| `POST` | `execute/{name}/{version}` | Execute a workflow synchronously and wait for result [rest/src/main/java/com/netflix/conductor/rest/controllers/WorkflowResource.java:95-148]() |
| `GET` | `/{workflowId}` | Get workflow execution status by ID [core/src/main/java/com/netflix/conductor/service/WorkflowService.java:130-132]() |
| `GET` | `/{name}/correlated/{correlationId}` | Get workflows by correlation ID [rest/src/main/java/com/netflix/conductor/rest/controllers/WorkflowResource.java:150-160]() |
| `POST` | `/{workflowId}/signal` | Signal a workflow execution [rest/src/main/java/com/netflix/conductor/rest/controllers/WorkflowResource.java:252-273]() |

#### Bulk Workflow Endpoints

The `WorkflowBulkResource` handles operations on multiple workflows. The maximum number of workflow IDs allowed in a bulk request is `1000` [core/src/main/java/com/netflix/conductor/service/WorkflowBulkService.java:28]().

| HTTP Method | Path | Purpose |
|-------------|------|---------|
| `PUT` | `/bulk/pause` | Pause multiple workflows [core/src/main/java/com/netflix/conductor/service/WorkflowBulkService.java:30-36]() |
| `PUT` | `/bulk/resume` | Resume multiple workflows [core/src/main/java/com/netflix/conductor/service/WorkflowBulkService.java:38-44]() |
| `POST` | `/bulk/restart` | Restart multiple workflows [core/src/main/java/com/netflix/conductor/service/WorkflowBulkService.java:46-53]() |
| `POST` | `/bulk/retry` | Retry multiple workflows [core/src/main/java/com/netflix/conductor/service/WorkflowBulkService.java:55-61]() |
| `POST` | `/bulk/terminate` | Terminate multiple workflows [core/src/main/java/com/netflix/conductor/service/WorkflowBulkService.java:63-70]() |

Sources: [rest/src/main/java/com/netflix/conductor/rest/controllers/WorkflowResource.java:61-160](), [core/src/main/java/com/netflix/conductor/service/WorkflowBulkService.java:26-99]()

---

## Task API

The Task API enables workers to poll for pending tasks, update task results, and query task execution data.

### Task Polling Implementation

Title: Task Polling and Result Update
```mermaid
graph LR
    Worker["Task Worker"]
    TaskResource["TaskResource"]
    TaskService["TaskServiceImpl"]
    ExecutionService["ExecutionService"]
    QueueDAO["QueueDAO"]
    
    Worker -->|"1. poll()"| TaskResource
    TaskResource -->|"2. poll()"| TaskService
    TaskService -->|"3. getLastPollTask()"| ExecutionService
    ExecutionService -->|"4. pop()"| QueueDAO
    
    Worker -->|"5. updateTask()"| TaskResource
    TaskResource -->|"6. updateTask()"| TaskService
    TaskService -->|"7. updateTask()"| ExecutionService
```

Sources: [rest/src/main/java/com/netflix/conductor/rest/controllers/TaskResource.java:66-76](), [core/src/main/java/com/netflix/conductor/service/TaskServiceImpl.java:65-78](), [core/src/main/java/com/netflix/conductor/service/TaskServiceImpl.java:141-147]()

### Task Endpoints

| HTTP Method | Path | Purpose |
|-------------|------|---------|
| `GET` | `/poll/{tasktype}` | Poll for a single task of a certain type [rest/src/main/java/com/netflix/conductor/rest/controllers/TaskResource.java:66-76]() |
| `GET` | `/poll/batch/{tasktype}` | Batch poll for tasks [rest/src/main/java/com/netflix/conductor/rest/controllers/TaskResource.java:78-89]() |
| `POST` | `/` | Update a task result [rest/src/main/java/com/netflix/conductor/rest/controllers/TaskResource.java:91-96]() |
| `POST` | `/update-v2` | Update task and return the next available task [rest/src/main/java/com/netflix/conductor/rest/controllers/TaskResource.java:98-113]() |
| `POST` | `/{workflowId}/{taskRefName}/{status}/sync` | Update task synchronously and return updated workflow [rest/src/main/java/com/netflix/conductor/rest/controllers/TaskResource.java:127-152]() |
| `GET` | `/{taskId}/log` | Get task execution logs [core/src/main/java/com/netflix/conductor/service/TaskService.java:132-133]() |
| `GET` | `/queue/polldata` | Get the last poll data for all task types [core/src/main/java/com/netflix/conductor/service/TaskService.java:205]() |

Sources: [rest/src/main/java/com/netflix/conductor/rest/controllers/TaskResource.java:54-152](), [core/src/main/java/com/netflix/conductor/service/TaskService.java:34-215]()

---

## Error Handling and Validation

### Exception Mapping

Conductor uses `ApplicationExceptionMapper` to convert internal exceptions into standard HTTP responses.

| Exception Class | HTTP Status | Description |
|-----------------|-------------|-------------|
| `NotFoundException` | `404 Not Found` | Resource does not exist [rest/src/main/java/com/netflix/conductor/rest/controllers/ApplicationExceptionMapper.java:51]() |
| `ConflictException` | `409 Conflict` | Resource already exists [rest/src/main/java/com/netflix/conductor/rest/controllers/ApplicationExceptionMapper.java:52]() |
| `IllegalArgumentException`| `400 Bad Request` | Invalid input parameters [rest/src/main/java/com/netflix/conductor/rest/controllers/ApplicationExceptionMapper.java:53]() |
| `AccessForbiddenException`| `403 Forbidden` | Authorization failure [rest/src/main/java/com/netflix/conductor/rest/controllers/ApplicationExceptionMapper.java:57]() |
| `FileStorageException` | `413 Payload Too Large` | External storage error [rest/src/main/java/com/netflix/conductor/rest/controllers/ApplicationExceptionMapper.java:56]() |

### Request Validation

Service interfaces are annotated with `@Validated` [core/src/main/java/com/netflix/conductor/service/MetadataService.java:32](). Jakarta Bean Validation constraints are used extensively:

- **Metadata**: `WorkflowDef` and `TaskDef` are validated upon registration [core/src/main/java/com/netflix/conductor/service/MetadataService.java:38-41]().
- **Task Results**: `TaskResult` must not be null when updating [core/src/main/java/com/netflix/conductor/service/TaskService.java:97-98]().
- **Workflow Starts**: `StartWorkflowRequest` is validated for required fields [core/src/main/java/com/netflix/conductor/service/WorkflowService.java:45-47]().

Sources: [rest/src/main/java/com/netflix/conductor/rest/controllers/ApplicationExceptionMapper.java:47-58](), [core/src/main/java/com/netflix/conductor/service/MetadataService.java:32-41](), [core/src/main/java/com/netflix/conductor/service/TaskService.java:97-98]()

---

# Page: gRPC Protocol

# gRPC Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [annotations-processor/build.gradle](annotations-processor/build.gradle)
- [common/src/main/java/com/netflix/conductor/common/metadata/workflow/RerunWorkflowRequest.java](common/src/main/java/com/netflix/conductor/common/metadata/workflow/RerunWorkflowRequest.java)
- [common/src/main/java/com/netflix/conductor/common/metadata/workflow/StartWorkflowRequest.java](common/src/main/java/com/netflix/conductor/common/metadata/workflow/StartWorkflowRequest.java)
- [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java](common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java)
- [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java](common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java)
- [common/src/main/java/com/netflix/conductor/common/run/TaskSummary.java](common/src/main/java/com/netflix/conductor/common/run/TaskSummary.java)
- [common/src/main/java/com/netflix/conductor/common/run/Workflow.java](common/src/main/java/com/netflix/conductor/common/run/Workflow.java)
- [common/src/main/java/com/netflix/conductor/common/run/WorkflowSummary.java](common/src/main/java/com/netflix/conductor/common/run/WorkflowSummary.java)
- [common/src/test/java/com/netflix/conductor/common/workflow/WorkflowDefValidatorTest.java](common/src/test/java/com/netflix/conductor/common/workflow/WorkflowDefValidatorTest.java)
- [docs/devguide/how-tos/Workflows/handling-errors.md](docs/devguide/how-tos/Workflows/handling-errors.md)
- [docs/documentation/configuration/workflowdef/index.md](docs/documentation/configuration/workflowdef/index.md)
- [es7-persistence/src/main/resources/mappings_docType_workflow.json](es7-persistence/src/main/resources/mappings_docType_workflow.json)
- [es8-persistence/src/main/resources/template_workflow.json](es8-persistence/src/main/resources/template_workflow.json)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [grpc-client/build.gradle](grpc-client/build.gradle)
- [grpc-client/src/main/java/com/netflix/conductor/client/grpc/ClientBase.java](grpc-client/src/main/java/com/netflix/conductor/client/grpc/ClientBase.java)
- [grpc-client/src/main/java/com/netflix/conductor/client/grpc/MetadataClient.java](grpc-client/src/main/java/com/netflix/conductor/client/grpc/MetadataClient.java)
- [grpc-client/src/main/java/com/netflix/conductor/client/grpc/TaskClient.java](grpc-client/src/main/java/com/netflix/conductor/client/grpc/TaskClient.java)
- [grpc-client/src/main/java/com/netflix/conductor/client/grpc/WorkflowClient.java](grpc-client/src/main/java/com/netflix/conductor/client/grpc/WorkflowClient.java)
- [grpc-server/build.gradle](grpc-server/build.gradle)
- [grpc-server/src/main/java/com/netflix/conductor/grpc/server/GRPCServer.java](grpc-server/src/main/java/com/netflix/conductor/grpc/server/GRPCServer.java)
- [grpc-server/src/main/java/com/netflix/conductor/grpc/server/service/EventServiceImpl.java](grpc-server/src/main/java/com/netflix/conductor/grpc/server/service/EventServiceImpl.java)
- [grpc-server/src/main/java/com/netflix/conductor/grpc/server/service/GRPCHelper.java](grpc-server/src/main/java/com/netflix/conductor/grpc/server/service/GRPCHelper.java)
- [grpc-server/src/main/java/com/netflix/conductor/grpc/server/service/MetadataServiceImpl.java](grpc-server/src/main/java/com/netflix/conductor/grpc/server/service/MetadataServiceImpl.java)
- [grpc-server/src/main/java/com/netflix/conductor/grpc/server/service/TaskServiceImpl.java](grpc-server/src/main/java/com/netflix/conductor/grpc/server/service/TaskServiceImpl.java)
- [grpc-server/src/main/java/com/netflix/conductor/grpc/server/service/WorkflowServiceImpl.java](grpc-server/src/main/java/com/netflix/conductor/grpc/server/service/WorkflowServiceImpl.java)
- [grpc/src/main/java/com/netflix/conductor/grpc/AbstractProtoMapper.java](grpc/src/main/java/com/netflix/conductor/grpc/AbstractProtoMapper.java)
- [grpc/src/main/proto/grpc/event_service.proto](grpc/src/main/proto/grpc/event_service.proto)
- [grpc/src/main/proto/grpc/metadata_service.proto](grpc/src/main/proto/grpc/metadata_service.proto)
- [grpc/src/main/proto/grpc/search.proto](grpc/src/main/proto/grpc/search.proto)
- [grpc/src/main/proto/grpc/task_service.proto](grpc/src/main/proto/grpc/task_service.proto)
- [grpc/src/main/proto/grpc/workflow_service.proto](grpc/src/main/proto/grpc/workflow_service.proto)
- [grpc/src/main/proto/model/startworkflowrequest.proto](grpc/src/main/proto/model/startworkflowrequest.proto)
- [grpc/src/main/proto/model/tasksummary.proto](grpc/src/main/proto/model/tasksummary.proto)
- [grpc/src/main/proto/model/workflow.proto](grpc/src/main/proto/model/workflow.proto)
- [grpc/src/main/proto/model/workflowdef.proto](grpc/src/main/proto/model/workflowdef.proto)
- [grpc/src/main/proto/model/workflowsummary.proto](grpc/src/main/proto/model/workflowsummary.proto)
- [grpc/src/main/proto/model/workflowtask.proto](grpc/src/main/proto/model/workflowtask.proto)
- [os-persistence-v3/src/main/resources/mappings_docType_workflow.json](os-persistence-v3/src/main/resources/mappings_docType_workflow.json)

</details>



## Purpose and Scope

This document describes Conductor's gRPC API implementation, which provides an alternative to the REST API for high-performance communication with the Conductor server. The gRPC protocol uses Protocol Buffers for efficient binary serialization and supports bidirectional streaming, making it suitable for high-throughput scenarios.

For information about the REST API, see [REST API](). For details on client SDK usage, see [Client SDKs]().

## Overview

Conductor provides a gRPC API alongside its REST API. The gRPC implementation uses Protocol Buffers (protobuf) to define message schemas and automatically generate client code for multiple languages. The system maintains two parallel representations of data models:

1.  **Java POJOs** - Used internally and by the REST API.
2.  **Protocol Buffer Messages** - Used by the gRPC API.

The `AbstractProtoMapper` class provides bidirectional conversion between these representations.

```mermaid
graph TB
    subgraph "Client Side"
        Client["gRPC Client (e.g., TaskClient)"]
        ProtoMsg["Protobuf Messages (*Pb.java)"]
    end
    
    subgraph "Conductor Server (grpc-server module)"
        GRPC["GRPCServer"]
        Mapper["AbstractProtoMapper / ProtoMapper"]
        Services["Service Layer (WorkflowService, TaskService)"]
        JavaModels["Java POJOs (Task, Workflow, WorkflowDef)"]
    end
    
    subgraph "Protocol Definitions"
        ProtoFiles[".proto files (workflowdef.proto, task.proto)"]
    end
    
    Client -->|"Protobuf binary"| GRPC
    GRPC -->|"deserialize"| ProtoMsg
    ProtoMsg --> Mapper
    Mapper -->|"toProto() / fromProto()"| JavaModels
    JavaModels --> Services
    
    ProtoFiles -.generates.-> ProtoMsg
    ProtoFiles -.annotates.-> JavaModels
    
    style Mapper fill:#f9f,stroke:#333,stroke-width:2px
```

**Sources:**
- [grpc/src/main/java/com/netflix/conductor/grpc/AbstractProtoMapper.java:1-66]()
- [grpc-server/src/main/java/com/netflix/conductor/grpc/server/GRPCServer.java:1-30]()

## Protocol Buffer Definitions

Conductor defines its gRPC message schemas in `.proto` files. These files define the structure of all messages exchanged between clients and the server.

### Core Message Types

| Proto File | Purpose | Java Equivalent |
|------------|---------|-----------------|
| `workflowdef.proto` | Workflow definition schema | `WorkflowDef` |
| `workflowtask.proto` | Workflow task definition | `WorkflowTask` |
| `workflow.proto` | Runtime workflow state | `Workflow` |
| `task.proto` | Runtime task state | `Task` |
| `taskdef.proto` | Task definition schema | `TaskDef` |
| `startworkflowrequest.proto` | Workflow start request | `StartWorkflowRequest` |
| `workflowsummary.proto` | Workflow summary for indexing | `WorkflowSummary` |
| `tasksummary.proto` | Task summary for indexing | `TaskSummary` |

### Example: WorkflowDef Proto Definition

The `WorkflowDef` message demonstrates the protobuf structure:

```protobuf
message WorkflowDef {
    enum TimeoutPolicy {
        TIME_OUT_WF = 0;
        ALERT_ONLY = 1;
    }
    string name = 1;
    string description = 2;
    int32 version = 3;
    repeated WorkflowTask tasks = 4;
    repeated string input_parameters = 5;
    map<string, google.protobuf.Value> output_parameters = 6;
    string failure_workflow = 7;
    int32 schema_version = 8;
    bool restartable = 9;
    bool workflow_status_listener_enabled = 10;
    string owner_email = 11;
    WorkflowDef.TimeoutPolicy timeout_policy = 12;
    int64 timeout_seconds = 13;
    // ... additional fields
}
```

Key features:
-   **Field numbers** (1, 2, 3, etc.) ensure backward compatibility.
-   **Type mapping** to Protocol Buffer types (string, int32, bool, etc.).
-   **Nested enums** for status and policy types.
-   **Repeated fields** for lists.
-   **Map fields** for dynamic key-value pairs using `google.protobuf.Value`.

**Sources:**
- [grpc/src/main/proto/model/workflowdef.proto:14-43]()
- [grpc/src/main/proto/model/workflowtask.proto:13-55]()

### Common Protobuf Patterns

#### Dynamic JSON Values

Conductor uses `google.protobuf.Value` for fields that contain arbitrary JSON data:

```protobuf
map<string, google.protobuf.Value> input_parameters = 4;
map<string, google.protobuf.Value> output_parameters = 6;
```

This allows flexibility for workflow inputs/outputs while maintaining type safety at the protocol level.

**Sources:**
- [grpc/src/main/proto/model/workflowdef.proto:24-32]()
- [grpc/src/main/proto/model/workflowtask.proto:24-54]()

## Java to Protobuf Mapping

Java classes in the `common` module use annotations to drive Protocol Buffer generation and establish the mapping between Java POJOs and protobuf messages.

### Annotation-Based Mapping

The `@ProtoMessage` and `@ProtoField` annotations mark classes and fields for protobuf generation:

```java
@ProtoMessage
public class WorkflowDef extends Auditable {
    
    @ProtoField(id = 1)
    private String name;
    
    @ProtoField(id = 2)
    private String description;
    
    @ProtoField(id = 3)
    private int version = 1;
    
    @ProtoField(id = 4)
    private List<WorkflowTask> tasks = new LinkedList<>();
}
```

The `@ProtoField(id = N)` annotation:
-   Maps Java fields to protobuf field numbers.
-   Must maintain stable IDs for backward compatibility.
-   Allows fields to be added/deprecated without breaking existing clients.

**Sources:**
- [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java:34-57]()
- [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java:39-141]()

## AbstractProtoMapper

The `AbstractProtoMapper` class provides the core conversion logic between Java objects and Protocol Buffer messages. This class is generated by an annotation processor and contains methods for bidirectional conversion.

### Conversion Methods

#### toProto(): Java → Protobuf

Converts a Java object to its protobuf representation:

```java
public CacheConfigPb.CacheConfig toProto(CacheConfig from) {
    CacheConfigPb.CacheConfig.Builder to = CacheConfigPb.CacheConfig.newBuilder();
    if (from.getKey() != null) {
        to.setKey( from.getKey() );
    }
    to.setTtlInSecond( from.getTtlInSecond() );
    return to.build();
}
```

Key patterns:
-   **Null checking** for optional fields.
-   **Recursive conversion** for nested objects.
-   **Collection handling** with loops for lists and maps.

**Sources:**
- [grpc/src/main/java/com/netflix/conductor/grpc/AbstractProtoMapper.java:68-75]()

#### fromProto(): Protobuf → Java

Converts a protobuf message back to a Java object:

```java
public CacheConfig fromProto(CacheConfigPb.CacheConfig from) {
    CacheConfig to = new CacheConfig();
    to.setKey( from.getKey() );
    to.setTtlInSecond( from.getTtlInSecond() );
    return to;
}
```

**Sources:**
- [grpc/src/main/java/com/netflix/conductor/grpc/AbstractProtoMapper.java:77-82]()

### Handling Complex Types

#### Map and Value Conversion

Maps with `google.protobuf.Value` values require recursive mapping:

```java
// Java → Proto
for (Map.Entry<String, Object> pair : from.getInput().entrySet()) {
    to.putInput( pair.getKey(), toProto( pair.getValue() ) );
}

// Proto → Java
for (Map.Entry<String, Value> pair : from.getInputMap().entrySet()) {
    inputMap.put( pair.getKey(), fromProto( pair.getValue() ) );
}
```

**Sources:**
- [grpc/src/main/java/com/netflix/conductor/grpc/AbstractProtoMapper.java:95-97]()
- [grpc/src/main/java/com/netflix/conductor/grpc/AbstractProtoMapper.java:110-112]()

## gRPC Service Implementations

Conductor's gRPC server (`grpc-server` module) implements various gRPC services, mirroring the functionality of the REST API.

### Workflow Service

The `WorkflowServiceImpl` handles workflow-related operations by delegating to the internal `WorkflowService`.

```java
@Override
public void startWorkflow(
        StartWorkflowRequestPb.StartWorkflowRequest pbRequest,
        StreamObserver<WorkflowServicePb.StartWorkflowResponse> response) {

    final StartWorkflowRequest request = PROTO_MAPPER.fromProto(pbRequest);
    try {
        String id = workflowService.startWorkflow(
                        pbRequest.getName(),
                        GRPC_HELPER.optional(request.getVersion()),
                        request.getCorrelationId(),
                        request.getPriority(),
                        request.getInput(),
                        request.getExternalInputPayloadStoragePath(),
                        request.getTaskToDomain(),
                        request.getWorkflowDef());

        response.onNext(WorkflowServicePb.StartWorkflowResponse.newBuilder().setWorkflowId(id).build());
        response.onCompleted();
    } catch (Exception e) {
        GRPC_HELPER.onError(response, e);
    }
}
```

**Sources:**
- [grpc-server/src/main/java/com/netflix/conductor/grpc/server/service/WorkflowServiceImpl.java:43-90]()

### Task Service

The `TaskServiceImpl` handles task polling and updates.

```java
@Override
public void batchPoll(
        TaskServicePb.BatchPollRequest req, StreamObserver<TaskPb.Task> response) {
    try {
        List<Task> polledTasks = taskService.batchPoll(
                        req.getTaskType(),
                        req.getWorkerId(),
                        GRPC_HELPER.optional(req.getDomain()),
                        req.getCount(),
                        req.getTimeout());
        polledTasks.stream().map(PROTO_MAPPER::toProto).forEach(response::onNext);
        response.onCompleted();
    } catch (Exception e) {
        GRPC_HELPER.onError(response, e);
    }
}
```

**Sources:**
- [grpc-server/src/main/java/com/netflix/conductor/grpc/server/service/TaskServiceImpl.java:86-114]()

## Integration and Build System

The gRPC protocol relies on a complex build-time generation process.

```mermaid
graph LR
    subgraph "Build Phase"
        Gradle["Gradle Build"]
        AnnotProc["annotations-processor"]
        Protoc["Protobuf Compiler"]
    end
    
    subgraph "Artifacts"
        ModelProto["model/*.proto"]
        ProtoJava["*Pb.java (Generated)"]
        MapperGen["AbstractProtoMapper.java"]
    end
    
    Gradle --> AnnotProc
    Gradle --> Protoc
    AnnotProc --> ModelProto
    AnnotProc --> MapperGen
    Protoc --> ProtoJava
```

**Sources:**
- [annotations-processor/build.gradle:1-25]()
- [grpc-server/build.gradle:1-20]()

### Protocol Benefits

1.  **Binary Serialization**: Protocol Buffers provide a compact binary format that reduces network bandwidth compared to JSON.
2.  **Performance**: Faster serialization and deserialization compared to reflection-based JSON parsers.
3.  **Strict Contract**: The `.proto` files serve as a single source of truth for the API contract across different languages.
4.  **Backward Compatibility**: Protobuf field IDs allow adding new fields without breaking older clients.

**Sources:**
- [grpc/src/main/proto/model/workflowdef.proto:19-42]()
- [common/src/main/java/com/netflix/conductor/common/run/WorkflowSummary.java:35-113]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/docker-compose-ui-e2e.yaml](docker/docker-compose-ui-e2e.yaml)
- [scheduler/core/src/testFixtures/java/io/orkes/conductor/scheduler/config/AbstractSchedulerAutoConfigurationSmokeTest.java](scheduler/core/src/testFixtures/java/io/orkes/conductor/scheduler/config/AbstractSchedulerAutoConfigurationSmokeTest.java)
- [scheduler/postgres-persistence/src/main/java/org/conductoross/conductor/scheduler/postgres/config/PostgresSchedulerConfiguration.java](scheduler/postgres-persistence/src/main/java/org/conductoross/conductor/scheduler/postgres/config/PostgresSchedulerConfiguration.java)
- [ui-next/.gitignore](ui-next/.gitignore)
- [ui-next/.husky/pre-commit](ui-next/.husky/pre-commit)
- [ui-next/.npmrc](ui-next/.npmrc)
- [ui-next/README.md](ui-next/README.md)
- [ui-next/package.json](ui-next/package.json)
- [ui-next/pnpm-lock.yaml](ui-next/pnpm-lock.yaml)
- [ui-next/pnpm-workspace.yaml](ui-next/pnpm-workspace.yaml)
- [ui-next/vite.config.ts](ui-next/vite.config.ts)
- [ui/package-lock.json](ui/package-lock.json)
- [ui/package.json](ui/package.json)
- [ui/src/components/formik/FormikVersionDropdown.jsx](ui/src/components/formik/FormikVersionDropdown.jsx)
- [ui/src/pages/definition/SaveTaskDialog.jsx](ui/src/pages/definition/SaveTaskDialog.jsx)
- [ui/src/pages/definition/SaveWorkflowDialog.jsx](ui/src/pages/definition/SaveWorkflowDialog.jsx)
- [ui/src/pages/definition/WorkflowDefinition.jsx](ui/src/pages/definition/WorkflowDefinition.jsx)
- [ui/src/pages/execution/TaskDetails.jsx](ui/src/pages/execution/TaskDetails.jsx)
- [ui/yarn.lock](ui/yarn.lock)

</details>



## Purpose and Scope

The User Interface provides a web-based graphical interface for managing workflow and task definitions, monitoring workflow executions, and visualizing workflow structures in the Conductor system. This document describes the architecture, components, and integration patterns of the React-based ecosystem, which includes the classic UI and the next-generation `ui-next`.

For information about the REST API endpoints that the UI communicates with, see [REST API](#8.1). For details on workflow definition schemas and validation, see [Workflow and Task Definitions](#3.2). For comprehensive coverage of the UI's build system and deployment, see [UI Architecture and Build System](#9.1).

## Technology Stack

The UI ecosystem consists of two primary applications:

| Technology | Classic UI (`ui`) | UI-Next (`ui-next`) | Purpose |
|------------|-------------------|---------------------|---------|
| **Language** | JavaScript | TypeScript | Core logic |
| **Framework** | React 18.3.1 | React 18.3.1 | UI Library |
| **Styling** | Material-UI v4 | MUI v7 (@mui/material) | Design System |
| **State** | React Query v3 | React Query v3 + XState + Jotai | State Management |
| **Editor** | Monaco 0.44.0 | Monaco 0.55.1 | JSON/Code Editing |
| **Bundler** | Webpack (CRA) | Vite | Build Tooling |
| **Package Mgr** | Yarn 1.22.22 | pnpm 10.34.1 | Dependency Mgmt |

**Sources:** [ui/package.json:1-101](), [ui-next/package.json:1-201]()

## Application Architecture

```mermaid
graph TB
    subgraph "Client Space (Browser)"
        subgraph "Classic UI (ui/)"
            C_Router["react-router-dom v5"]
            C_Pages["WorkflowDefinition<br/>TaskDetails"]
            C_Viz["orkes-workflow-visualizer"]
        end

        subgraph "UI-Next (ui-next/)"
            N_Router["react-router v7"]
            N_Pages["ScheduleDefinitions<br/>WorkflowDefinition"]
            N_State["XState Machines<br/>Jotai Atoms"]
            N_Viz["reaflow / react-vis-timeline"]
        end
    end

    subgraph "Code Entity Space (Backend)"
        API["REST API<br/>MetadataResource<br/>WorkflowResource"]
        Auth["window.authConfig<br/>(public/context.js)"]
    end

    C_Pages -- "GET /api/metadata" --> API
    N_Pages -- "GET /api/workflow" --> API
    N_Pages -- "Config" --> Auth

    style C_Pages stroke-dasharray: 5 5
    style N_Pages stroke-dasharray: 5 5
```

**Sources:** [ui/package.json:28-44](), [ui-next/package.json:78-128](), [ui-next/README.md:36-44]()

## Component Hierarchy and Routing

The ecosystem uses different routing strategies. The classic UI uses `react-router-dom` v5 [ui/package.json:37](), while `ui-next` utilizes `react-router` v7 [ui-next/package.json:72]().

| Feature | Classic Route | UI-Next Route |
|--------------|-----------|---------|
| Workflow Search | `/workflowDef` | `/definitions/workflow` |
| Workflow Edit | `/workflowDef/:name/:version` | `/definitions/workflow/:name/:version` |
| Execution Detail | `/execution/:id` | `/executions/:id` |
| Schedulers | N/A | `/schedulers` |

**Sources:** [ui/src/pages/definition/WorkflowDefinition.jsx:105-114](), [ui-next/README.md:1-200]()

## Workflow Definition Editor

The `WorkflowDefinition` component provides a dual-pane interface for editing workflow definitions with simultaneous JSON editing and visual preview. For details, see [Workflow Definition Editor](#9.2).

### Editor Layout and State Management

```mermaid
graph TB
    subgraph "WorkflowDefinition.jsx"
        Editor["Monaco Editor<br/>(@monaco-editor/react)"]
        Viz["WorkflowVisualizerJson<br/>(orkes-workflow-visualizer)"]
        
        subgraph "Internal State"
            isModified["isModified (useState)"]
            jsonErrors["jsonErrors (useState)"]
            dispatch["workflowDefState (useReducer)"]
        end
        
        subgraph "Save Logic"
            SaveDialog["SaveWorkflowDialog.jsx"]
            UseSave["useSaveWorkflow (Hook)"]
        end
    end

    Editor -- "onChange" --> isModified
    Viz -- "onClick" --> Editor
    SaveDialog -- "mutate" --> UseSave
```

**Sources:** [ui/src/pages/definition/WorkflowDefinition.jsx:104-240](), [ui/src/pages/definition/SaveWorkflowDialog.jsx:85-103]()

### Key Interactions

- **Monaco Configuration**: Real-time validation is enabled via `configureMonaco` [ui/src/pages/definition/WorkflowDefinition.jsx:233-235]().
- **Sync Logic**: Clicking a node in the diagram triggers `handleWorkflowNodeClick`, which uses `editorRef.current.revealLineInCenter` to highlight the corresponding JSON [ui/src/pages/definition/WorkflowDefinition.jsx:255-275]().
- **Version Management**: `FormikVersionDropdown` allows switching between versions by fetching data via the `useWorkflowVersions` hook [ui/src/components/formik/FormikVersionDropdown.jsx:1-75]().

## Execution Monitoring

The `TaskDetails` component provides three views for monitoring workflow executions: diagram, task list, and timeline. For details, see [Execution Monitoring](#9.3).

### Monitoring Architecture

The component uses a `tabIndex` state to toggle between views [ui/src/pages/execution/TaskDetails.jsx:29-56]():
1. **Diagram View**: Uses `WorkflowVisualizerJson` with `executionMode={true}` [ui/src/pages/execution/TaskDetails.jsx:64-66]().
2. **Task List**: Renders the `TaskList` component with hierarchical task data [ui/src/pages/execution/TaskDetails.jsx:97-103]().
3. **Timeline**: Utilizes `react-vis-timeline-2` for a temporal view of task execution [ui/src/pages/execution/TaskDetails.jsx:106-111]().

**Sources:** [ui/src/pages/execution/TaskDetails.jsx:1-117]()

## UI-Next (Next-Generation UI)

`ui-next` is a modern TypeScript/React application located in the `ui-next/` directory. It is designed to be both a standalone app and an npm library [ui-next/README.md:1-4](). For details, see [UI-Next (Next-Generation UI)](#9.4).

### Key Architectural Features

- **State Machines**: Uses `xstate` for complex UI logic, such as the workflow editor state and flow manipulations [ui-next/package.json:127]().
- **Build System**: Powered by Vite for fast development and HMR [ui-next/package.json:183]().
- **Plugin Infrastructure**: Supports enterprise extensions via a plugin system that can register routes and components [ui-next/README.md:1-4]().
- **Testing**: Comprehensive suite including Vitest for unit tests and Playwright for E2E/Integration tests [ui-next/README.md:46-155]().
- **Runtime Config**: Loads configuration from `public/context.js` at startup, allowing environment changes without rebuilds [ui-next/README.md:36-44]().

### Scheduler Management
Unlike the classic UI, `ui-next` provides first-class support for the Conductor Scheduler, including views for viewing and managing cron-based workflow triggers [ui-next/package.json:79,95-96]().

**Sources:** [ui-next/package.json:1-201](), [ui-next/README.md:1-200]()

---

# Page: UI Architecture and Build System

# UI Architecture and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui/package-lock.json](ui/package-lock.json)
- [ui/package.json](ui/package.json)
- [ui/src/App.jsx](ui/src/App.jsx)
- [ui/src/components/DataTable.jsx](ui/src/components/DataTable.jsx)
- [ui/src/components/DateRangePicker.jsx](ui/src/components/DateRangePicker.jsx)
- [ui/src/components/Dropdown.jsx](ui/src/components/Dropdown.jsx)
- [ui/src/components/DropdownButton.jsx](ui/src/components/DropdownButton.jsx)
- [ui/src/components/Input.jsx](ui/src/components/Input.jsx)
- [ui/src/components/NavLink.jsx](ui/src/components/NavLink.jsx)
- [ui/src/components/formik/FormikCronEditor.jsx](ui/src/components/formik/FormikCronEditor.jsx)
- [ui/src/components/formik/FormikInput.jsx](ui/src/components/formik/FormikInput.jsx)
- [ui/src/components/formik/FormikJsonInput.jsx](ui/src/components/formik/FormikJsonInput.jsx)
- [ui/src/components/formik/FormikStatusDropdown.jsx](ui/src/components/formik/FormikStatusDropdown.jsx)
- [ui/src/components/formik/FormikSwitch.jsx](ui/src/components/formik/FormikSwitch.jsx)
- [ui/src/components/formik/FormikVersionDropdown.jsx](ui/src/components/formik/FormikVersionDropdown.jsx)
- [ui/src/components/formik/cron.css](ui/src/components/formik/cron.css)
- [ui/src/data/actions.js](ui/src/data/actions.js)
- [ui/src/data/bulkactions.js](ui/src/data/bulkactions.js)
- [ui/src/data/common.js](ui/src/data/common.js)
- [ui/src/data/misc.js](ui/src/data/misc.js)
- [ui/src/data/task.js](ui/src/data/task.js)
- [ui/src/index.js](ui/src/index.js)
- [ui/src/pages/definition/SaveTaskDialog.jsx](ui/src/pages/definition/SaveTaskDialog.jsx)
- [ui/src/pages/definition/SaveWorkflowDialog.jsx](ui/src/pages/definition/SaveWorkflowDialog.jsx)
- [ui/src/pages/definition/WorkflowDefinition.jsx](ui/src/pages/definition/WorkflowDefinition.jsx)
- [ui/src/pages/execution/ActionModule.jsx](ui/src/pages/execution/ActionModule.jsx)
- [ui/src/pages/execution/TaskDetails.jsx](ui/src/pages/execution/TaskDetails.jsx)
- [ui/src/pages/execution/TaskHuman.jsx](ui/src/pages/execution/TaskHuman.jsx)
- [ui/src/pages/execution/TaskHumanForm.jsx](ui/src/pages/execution/TaskHumanForm.jsx)
- [ui/src/pages/executions/BulkActionModule.jsx](ui/src/pages/executions/BulkActionModule.jsx)
- [ui/src/pages/kitchensink/KitchenSink.jsx](ui/src/pages/kitchensink/KitchenSink.jsx)
- [ui/src/pages/styles.js](ui/src/pages/styles.js)
- [ui/src/plugins/AppLogo.jsx](ui/src/plugins/AppLogo.jsx)
- [ui/src/plugins/CustomAppBarButtons.jsx](ui/src/plugins/CustomAppBarButtons.jsx)
- [ui/src/plugins/fetch.js](ui/src/plugins/fetch.js)
- [ui/src/theme/theme.js](ui/src/theme/theme.js)
- [ui/src/utils/path.js](ui/src/utils/path.js)
- [ui/yarn.lock](ui/yarn.lock)

</details>



This document describes the architecture of Conductor's web-based user interface and its build system. The UI is a React-based single-page application that provides workflow visualization, definition editing, execution monitoring, and administrative capabilities. This page covers the React technology stack, key dependencies, build configuration, and testing infrastructure.

For information about the backend API that this UI communicates with, see [Communication Protocols](#8).

## Technology Stack

The Conductor UI is built as a modern React single-page application using `react-scripts` (Create React App) as its build foundation. The core dependencies are managed via Yarn with lockfile version 1 [ui/package.json:47]().

### Core Framework Dependencies

| Technology | Version | Purpose | Package Name |
|------------|---------|---------|--------------|
| React | 18.3.1 | Core UI framework | `react`, `react-dom` [ui/package.json:28,31]() |
| React Scripts | 5.0.1 | Build toolchain and dev server | `react-scripts` [ui/package.json:39]() |
| Material-UI | 4.12.3 | Component library and design system | `@material-ui/core`, `@material-ui/icons`, `@material-ui/lab`, `@material-ui/styles` [ui/package.json:5-8]() |
| Monaco Editor | 0.44.0 | Code/JSON editing interface | `monaco-editor`, `@monaco-editor/react` [ui/package.json:9,23]() |
| React Router | 5.2.0 | Client-side routing | `react-router`, `react-router-dom` [ui/package.json:36-37]() |
| React Query | 3.19.4 | Data fetching and caching | `react-query` [ui/package.json:34]() |

### Visualization Dependencies

| Library | Version | Purpose |
|---------|---------|---------|
| `orkes-workflow-visualizer` | 1.1.1 | Workflow diagram rendering [ui/package.json:25]() |
| `d3` | 6.2.0 | Data visualization primitives [ui/package.json:13]() |
| `dagre-d3` | 0.6.4 | Directed graph layouts [ui/package.json:14]() |
| `recharts` | 2.11.0 | Chart components [ui/package.json:41]() |
| `react-vis-timeline-2` | 2.1.6 | Timeline visualization [ui/package.json:40]() |

### Form and State Management

| Library | Version | Purpose |
|---------|---------|---------|
| `formik` | 2.2.9 | Form state management [ui/package.json:17]() |
| `yup` | 0.32.11 | Schema validation [ui/package.json:48]() |
| `immutability-helper` | 3.1.1 | Immutable state updates [ui/package.json:19]() |
| `use-local-storage-state` | 10.0.0 | Persistent local state [ui/package.json:45]() |

**Sources:** [ui/package.json:4-49]()

## Component Architecture

The UI follows a hierarchical component architecture with clear separation between pages, shared components, and utilities.

```mermaid
graph TD
    App["App"] --> Router["React Router Switch"]
    Router --> Pages["Page Components"]
    Router --> Layout["Layout Components"]
    
    Pages --> WD["WorkflowDefinition"]
    Pages --> TD["TaskDefinition"] 
    Pages --> ED["TaskDetails"]
    Pages --> WS["WorkflowSearch"]
    
    WD --> Editor["Monaco Editor"]
    WD --> Visualizer["WorkflowVisualizerJson"]
    ED --> Timeline["Timeline"]
    ED --> TaskList["TaskList"]
    ED --> Visualizer
    
    Layout --> AppBar["Material-UI AppBar"]
    Layout --> Toolbar["Toolbar"]
    Layout --> NavLink["NavLink"]
    
    Shared["Shared Components"] --> Button["Button"]
    Shared --> Paper["Paper"]
    Shared --> Tabs["Tabs"]
    Shared --> DataTable["DataTable"]
    
    Pages --> Shared
    Layout --> Shared
```

**Sources:** [ui/src/App.jsx:107-171](), [ui/src/pages/definition/WorkflowDefinition.jsx:365-408](), [ui/src/pages/execution/TaskDetails.jsx:51-113]()

## Core Page Components

### WorkflowDefinition Component

The `WorkflowDefinition` component provides a split-pane interface for editing workflow JSON definitions alongside visual workflow diagrams.

```mermaid
graph LR
    WD["WorkflowDefinition"] --> CodePanel["workflowCodePanel"]
    WD --> GraphPanel["workflowGraph"]
    WD --> Resizer["resizer"]
    
    CodePanel --> Toolbar["Toolbar"]
    CodePanel --> MonacoEditor["Editor (Monaco)"]
    
    Toolbar --> VersionSelect["Select (Version)"]
    Toolbar --> SaveButton["Button (Save)"]
    Toolbar --> ResetButton["Button (Reset)"]
    
    GraphPanel --> PanZoomWrapper["PanAndZoomWrapper"]
    PanZoomWrapper --> WorkflowViz["WorkflowVisualizerJson"]
    
    MonacoEditor --> handleValidate["onValidate"]
    MonacoEditor --> handleEditorWillMount["beforeMount"]
```

Key state management includes:
- `workflowDefState` - UI layout state managed by `useReducer` [ui/src/pages/definition/WorkflowDefinition.jsx:116-119]().
- `isModified` - tracks unsaved changes [ui/src/pages/definition/WorkflowDefinition.jsx:109]().
- `jsonErrors` - validation error state [ui/src/pages/definition/WorkflowDefinition.jsx:110]().
- `decorations` - editor line highlighting [ui/src/pages/definition/WorkflowDefinition.jsx:111]().

**Sources:** [ui/src/pages/definition/WorkflowDefinition.jsx:72-231]()

### TaskDetails Component

The `TaskDetails` component provides tabbed views for workflow execution analysis with diagram, task list, and timeline views [ui/src/pages/execution/TaskDetails.jsx:52-56]().

```mermaid
graph TD
    TD["TaskDetails"] --> Tabs["Tabs Component"]
    
    Tabs --> DiagramTab["tabIndex 0: Diagram"]
    Tabs --> TaskListTab["tabIndex 1: Task List"] 
    Tabs --> TimelineTab["tabIndex 2: Timeline"]
    
    DiagramTab --> PanZoom["PanAndZoomWrapper"]
    PanZoom --> ExecViz["WorkflowVisualizerJson"]
    
    TaskListTab --> TaskList["TaskList Component"]
    TimelineTab --> Timeline["Timeline Component"]
    
    ExecViz --> onClick["onClick Handler"]
    onClick --> setSelectedTask["setSelectedTask"]
```

**Sources:** [ui/src/pages/execution/TaskDetails.jsx:22-116]()

## Workflow Visualization Components

### orkes-workflow-visualizer Integration

The UI uses `orkes-workflow-visualizer` (version 1.1.1) to render interactive workflow diagrams [ui/package.json:25]().

**WorkflowVisualizerJson Props:**

| Prop | Purpose |
|------|---------|
| `data` | Workflow definition or execution object [ui/src/pages/execution/TaskDetails.jsx:65]() |
| `executionMode` | Set to `true` for execution tracking [ui/src/pages/execution/TaskDetails.jsx:66]() |
| `onClick` | Handler for node selection [ui/src/pages/execution/TaskDetails.jsx:67]() |
| `subWorkflowFetcher` | Logic to fetch and expand sub-workflows [ui/src/pages/execution/TaskDetails.jsx:78]() |
| `handleLayoutChange` | Callback for diagram dimension updates [ui/src/pages/execution/TaskDetails.jsx:87]() |

**Sources:** [ui/src/pages/execution/TaskDetails.jsx:64-92](), [ui/src/pages/definition/WorkflowDefinition.jsx:393-408]()

### PanAndZoomWrapper Component

The `PanAndZoomWrapper` component wraps the visualizer to provide canvas manipulation capabilities using `@use-gesture/react` [ui/package.json:10](). Components maintain layout state to coordinate dimensions:

```javascript
const [layout, setLayout] = useState({ height: 0, width: 0 });

const handleSetLayout = (value) => {
  setLayout((prevLayout) => {
    if (prevLayout?.width === value?.width && prevLayout?.height === value?.height) {
      return prevLayout;
    }
    return value;
  });
};
```
**Sources:** [ui/src/pages/execution/TaskDetails.jsx:31-43](), [ui/src/pages/definition/WorkflowDefinition.jsx:123-135]()

## State Management and Data Flow

### API Interaction

The UI interacts with the backend via `fetchWithContext`, which handles base URL resolution and JSON parsing [ui/src/plugins/fetch.js:11-42]().

```mermaid
graph LR
    Component["React Component"] --> Hook["Data Hook (e.g., useWorkflowDef)"]
    Hook --> ReactQuery["React Query"]
    ReactQuery --> Fetch["fetchWithContext"]
    Fetch --> API["/api/metadata/workflow/..."]
    
    API --> JSON["JSON Response"]
    JSON --> Cache["React Query Cache"]
    Cache --> Component
```

**Sources:** [ui/src/plugins/fetch.js:11-42](), [ui/src/pages/definition/WorkflowDefinition.jsx:139-142]()

### Navigation and Routing

Routing is managed by `react-router-dom` [ui/package.json:37](). The `NavLink` component and `usePushHistory` hook wrap standard routing to preserve context such as the active `stack` [ui/src/components/NavLink.jsx:13-55]().

**Sources:** [ui/src/App.jsx:107-170](), [ui/src/components/NavLink.jsx:1-56]()

## Build and Testing System

### Scripts and Build Process

The project uses `react-scripts` for the build pipeline [ui/package.json:39]().

| Script | Command | Purpose |
|--------|---------|---------|
| `start` | `react-scripts start` | Local development server [ui/package.json:51]() |
| `build` | `react-scripts build` | Production bundle generation [ui/package.json:52]() |
| `test` | `react-scripts test` | Unit testing via Jest [ui/package.json:53]() |
| `prettier` | `prettier --write .` | Code formatting [ui/package.json:55]() |

### Testing Infrastructure

The UI employs Playwright for end-to-end and component testing [ui/package.json:87-88]().

- **E2E Tests**: Executed via `playwright test` [ui/package.json:58]().
- **Component Testing (CT)**: Executed via `playwright test --config=playwright-ct.config.ts` [ui/package.json:62]().
- **Legacy Support**: References to Cypress remain in `devDependencies` for backward compatibility [ui/package-lock.json:58-61]().

**Sources:** [ui/package.json:50-64](), [ui/package-lock.json:54-68]()

---

# Page: Workflow Definition Editor

# Workflow Definition Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/main/java/com/netflix/conductor/dao/MetadataDAO.java](core/src/main/java/com/netflix/conductor/dao/MetadataDAO.java)
- [core/src/main/java/com/netflix/conductor/service/MetadataService.java](core/src/main/java/com/netflix/conductor/service/MetadataService.java)
- [core/src/main/java/com/netflix/conductor/service/MetadataServiceImpl.java](core/src/main/java/com/netflix/conductor/service/MetadataServiceImpl.java)
- [core/src/test/java/com/netflix/conductor/service/MetadataServiceTest.java](core/src/test/java/com/netflix/conductor/service/MetadataServiceTest.java)
- [postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresMetadataDAO.java](postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresMetadataDAO.java)
- [postgres-persistence/src/test/java/com/netflix/conductor/postgres/dao/PostgresMetadataDAOTest.java](postgres-persistence/src/test/java/com/netflix/conductor/postgres/dao/PostgresMetadataDAOTest.java)
- [rest/src/main/java/com/netflix/conductor/rest/controllers/MetadataResource.java](rest/src/main/java/com/netflix/conductor/rest/controllers/MetadataResource.java)
- [rest/src/test/java/com/netflix/conductor/rest/controllers/MetadataResourceTest.java](rest/src/test/java/com/netflix/conductor/rest/controllers/MetadataResourceTest.java)
- [ui/package-lock.json](ui/package-lock.json)
- [ui/package.json](ui/package.json)
- [ui/src/components/formik/FormikVersionDropdown.jsx](ui/src/components/formik/FormikVersionDropdown.jsx)
- [ui/src/data/workflow.js](ui/src/data/workflow.js)
- [ui/src/pages/definition/SaveTaskDialog.jsx](ui/src/pages/definition/SaveTaskDialog.jsx)
- [ui/src/pages/definition/SaveWorkflowDialog.jsx](ui/src/pages/definition/SaveWorkflowDialog.jsx)
- [ui/src/pages/definition/WorkflowDefinition.jsx](ui/src/pages/definition/WorkflowDefinition.jsx)
- [ui/src/pages/execution/TaskDetails.jsx](ui/src/pages/execution/TaskDetails.jsx)
- [ui/yarn.lock](ui/yarn.lock)

</details>



The Workflow Editor provides an integrated environment for creating and modifying workflow definitions in Conductor. It combines a Monaco-based JSON editor with a synchronized visual diagram, enabling users to define workflow orchestration logic through both textual and graphical interfaces. The editor validates workflow definitions in real-time, manages versioning, and persists changes to the server.

For information about the overall UI architecture, see [UI Architecture and Build System](#9.1). For monitoring workflow execution after deployment, see [Execution Monitoring](#9.3).

## Purpose and Scope

This document covers the workflow definition editor implementation located at [ui/src/pages/definition/WorkflowDefinition.jsx:1-421](). The editor handles:

- JSON workflow definition editing with Monaco Editor
- Real-time syntax and schema validation
- Visual workflow diagram rendering and interaction
- Workflow save, reset, and version management operations
- Bidirectional navigation between code and diagram

## Editor Architecture

The Workflow Editor implements a split-pane interface with a resizable code editor panel and a visual diagram panel. The architecture follows a React component pattern with state management via `useReducer` and external data fetching via React Query hooks.

```mermaid
graph TB
    subgraph "WorkflowDefinition Component"
        WD["WorkflowDefinition.jsx<br/>(Main Component)"]
        
        subgraph "State Management"
            REDUCER["workflowDefStateReducer<br/>(Panel Width & Visibility)"]
            MODSTATE["isModified State<br/>(Track Changes)"]
            JSONERR["jsonErrors State<br/>(Validation Errors)"]
            DECORATIONS["decorations State<br/>(Editor Highlights)"]
        end
        
        subgraph "UI Components"
            TOOLBAR["Toolbar<br/>(Version Select, Save/Reset)"]
            MONACO["Monaco Editor<br/>(JSON Editing)"]
            VISUALIZER["WorkflowVisualizerJson<br/>(Diagram Display)"]
            RESIZER["Resize Handle<br/>(Adjust Panel Width)"]
            PANZOOM["PanAndZoomWrapper<br/>(Diagram Controls)"]
        end
        
        subgraph "Dialogs"
            SAVEDLG["SaveWorkflowDialog"]
            RESETDLG["ResetConfirmationDialog"]
        end
    end
    
    subgraph "Data Layer"
        WFDEF["useWorkflowDef Hook<br/>(Fetch Definition)"]
        WFVERSIONS["useWorkflowVersions Hook<br/>(List Versions)"]
        FETCHSUBWF["useFetchForWorkflowDefinition Hook<br/>(Sub-workflow Fetcher)"]
    end
    
    subgraph "Schema Validation"
        SCHEMA["configureMonaco<br/>(JSON Schema Setup)"]
        TEMPLATE["NEW_WORKFLOW_TEMPLATE"]
    end
    
    WD --> REDUCER
    WD --> MODSTATE
    WD --> JSONERR
    WD --> DECORATIONS
    
    WD --> TOOLBAR
    WD --> MONACO
    WD --> PANZOOM
    PANZOOM --> VISUALIZER
    WD --> RESIZER
    
    WD --> SAVEDLG
    WD --> RESETDLG
    
    WD --> WFDEF
    WD --> WFVERSIONS
    WD --> FETCHSUBWF
    
    MONACO --> SCHEMA
    WD --> TEMPLATE
    
    TOOLBAR -->|"Save Action"| SAVEDLG
    TOOLBAR -->|"Reset Action"| RESETDLG
    
    MONACO -->|"Validation Markers"| JSONERR
    VISUALIZER -->|"Click Event"| WD
    WD -->|"Scroll & Highlight"| MONACO
```

**Sources:** [ui/src/pages/definition/WorkflowDefinition.jsx:1-421]()

## Core Component Structure

The `WorkflowDefinition` component manages the editor's primary functionality through several key concerns:

| Concern | Implementation | Purpose |
|---------|---------------|---------|
| **Route Params** | `useRouteMatch()` at [ui/src/pages/definition/WorkflowDefinition.jsx:105]() | Extract `workflowName` and `workflowVersion` from URL |
| **State Reducer** | `workflowDefStateReducer` at [ui/src/pages/definition/WorkflowDefinition.jsx:85-102]() | Manage panel width and visibility via actions |
| **Data Fetching** | `useWorkflowDef()` at [ui/src/pages/definition/WorkflowDefinition.jsx:138-142]() | Load workflow definition from server |
| **Editor Reference** | `editorRef.current` at [ui/src/pages/definition/WorkflowDefinition.jsx:157]() | Access Monaco Editor API for programmatic control |
| **Modification Tracking** | `isModified` state at [ui/src/pages/definition/WorkflowDefinition.jsx:109]() | Track unsaved changes |
| **Validation State** | `jsonErrors` state at [ui/src/pages/definition/WorkflowDefinition.jsx:110]() | Store validation markers from Monaco |

**Sources:** [ui/src/pages/definition/WorkflowDefinition.jsx:85-157]()

## Monaco Editor Integration

The editor integrates Monaco Editor (the engine behind VS Code) for JSON editing with full language server capabilities. Monaco is configured with a custom JSON schema to provide workflow-specific validation and autocompletion.

### Editor Configuration

Monaco configuration occurs in two phases:

1. **Before Mount** (`handleEditorWillMount` at [ui/src/pages/definition/WorkflowDefinition.jsx:233-235]()): Calls `configureMonaco()` from [ui/src/schema/workflow.js]() to register the workflow JSON schema with Monaco's JSON language service. This enables validation against the workflow definition structure.

2. **On Mount** (`handleEditorDidMount` at [ui/src/pages/definition/WorkflowDefinition.jsx:237-239]()): Stores the editor instance in `editorRef.current` for programmatic access.

### Editor Options

The editor is configured with the following options at [ui/src/pages/definition/WorkflowDefinition.jsx:370-376]():

```javascript
options={{
  smoothScrolling: true,
  selectOnLineNumbers: true,
  minimap: {
    enabled: false,
  },
}}
```

The editor uses the constant `JSON_FILE_NAME` from [ui/src/schema/workflow.js]() as its file path identifier, which associates it with the registered JSON schema.

**Sources:** [ui/src/pages/definition/WorkflowDefinition.jsx:233-376](), [ui/src/schema/workflow.js]()

## Validation System

The editor provides real-time validation through Monaco's JSON language service. Validation occurs automatically as the user types, with errors displayed both inline and in a summary pill.

### Validation Flow

```mermaid
sequenceDiagram
    participant User
    participant Monaco as "Monaco Editor"
    participant Handler as "handleValidate"
    participant State as "jsonErrors State"
    participant UI as "Toolbar UI"
    
    User->>Monaco: "Type JSON content"
    Monaco->>Monaco: "Parse JSON<br/>Validate against schema"
    Monaco->>Handler: "onValidate(markers)"
    Handler->>State: "setJsonErrors(markers)"
    State->>UI: "Update validation pill"
    
    alt Has Errors
        UI->>UI: "Show red 'Validation' pill<br/>Disable Save button"
    else No Errors
        UI->>UI: "Enable Save button"
    end
```

The `handleValidate` function at [ui/src/pages/definition/WorkflowDefinition.jsx:241-243]() receives validation markers from Monaco and updates the `jsonErrors` state. The toolbar renders a validation pill at [ui/src/pages/definition/WorkflowDefinition.jsx:321-330]() when errors exist, and the Save button is disabled at [ui/src/pages/definition/WorkflowDefinition.jsx:334]() when `!_.isEmpty(jsonErrors)` is true.

**Sources:** [ui/src/pages/definition/WorkflowDefinition.jsx:241-243](), [ui/src/pages/definition/WorkflowDefinition.jsx:321-334]()

## Visual Diagram Integration

The editor displays a synchronized visual representation of the workflow using the `WorkflowVisualizerJson` component from the `orkes-workflow-visualizer` package (listed in [ui/package.json:25]()).

### Diagram Component

The visualizer is rendered at [ui/src/pages/definition/WorkflowDefinition.jsx:385-404]() with the following integration points:

| Property | Value | Purpose |
|----------|-------|---------|
| `data` | `workflowDef` | The parsed workflow definition object |
| `onClick` | `handleWorkflowNodeClick` | Handler for clicking diagram nodes |
| `subWorkflowFetcher` | `async (workflowName, version) => ...` | Fetches sub-workflow definitions for expansion |
| `handleLayoutChange` | `(value) => ...` | Receives layout dimensions for pan/zoom wrapper |

The diagram is wrapped in a `PanAndZoomWrapper` component at [ui/src/pages/definition/WorkflowDefinition.jsx:386]() which provides zoom and pan controls based on the diagram's layout dimensions. The `useFetchForWorkflowDefinition` hook at [ui/src/pages/definition/WorkflowDefinition.jsx:144]() provides the `fetchForWorkflowDefinition` and `extractSubWorkflowNames` utilities for handling sub-workflow fetching.

### Click-to-Code Navigation

When a user clicks a node in the diagram, the `handleWorkflowNodeClick` function at [ui/src/pages/definition/WorkflowDefinition.jsx:249-269]() implements reverse lookup from diagram to code:

1. Extracts the `node.ref` (task reference name) from the clicked node.
2. Searches the editor model for the pattern `"taskReferenceName": "${node.ref}"` using `editor.findMatches()` at [ui/src/pages/definition/WorkflowDefinition.jsx:251]().
3. Scrolls the editor to center the matching line via `revealLineInCenter()` at [ui/src/pages/definition/WorkflowDefinition.jsx:253-256]().
4. Highlights the line using `deltaDecorations()` at [ui/src/pages/definition/WorkflowDefinition.jsx:258-267]() with the CSS class `editorLineDecorator` defined at [ui/src/pages/definition/WorkflowDefinition.jsx:67-69]().

**Sources:** [ui/src/pages/definition/WorkflowDefinition.jsx:249-269](), [ui/src/pages/definition/WorkflowDefinition.jsx:385-404](), [ui/package.json:25](), [ui/src/pages/definition/WorkflowDefinition.jsx:144]()

## Split-Pane Layout and Resizing

The editor implements a custom resizable split-pane layout allowing users to adjust the relative widths of the code editor and diagram panels.

### Layout Structure

```mermaid
graph LR
    WRAPPER["wrapper div<br/>(Flexbox Container)"]
    CODEPANEL["workflowCodePanel div<br/>(Left Panel)"]
    RESIZER["resizer span<br/>(8px Drag Handle)"]
    GRAPHPANEL["workflowGraph div<br/>(Right Panel)"]
    
    WRAPPER --> CODEPANEL
    WRAPPER --> RESIZER
    WRAPPER --> GRAPHPANEL
    
    CODEPANEL -->|"Contains"| TOOLBAR_INNER["Toolbar"]
    CODEPANEL -->|"Contains"| EDITOR["Monaco Editor"]
    
    GRAPHPANEL -->|"Contains"| DIAGRAM["PanAndZoomWrapper<br/>with WorkflowVisualizerJson"]
```

The layout classes are defined at [ui/src/pages/definition/WorkflowDefinition.jsx:31-70]() using Material-UI's `makeStyles`. The `workflowCodePanel` width is controlled by the reducer state `workflowCodePanelWidth` (default `"50%"` at [ui/src/pages/definition/WorkflowDefinition.jsx:117]()).

### Resize Mechanism

Resizing is implemented through mouse event handlers at [ui/src/pages/definition/WorkflowDefinition.jsx:161-180]():

1. **Mouse Down** on resizer: Attaches `mousemove` and `mouseup` listeners.
2. **Mouse Move**: Calculates new width via `e.clientX - boundingClientRect.x` with minimum of `minCodePanelWidth` (500px at [ui/src/pages/definition/WorkflowDefinition.jsx:30]()).
3. **Dispatch Action**: Updates reducer state with `UPDATE_CODE_PANEL_WIDTH` action.
4. **Mouse Up**: Removes event listeners.

The toggle button at [ui/src/pages/definition/WorkflowDefinition.jsx:347-356]() dispatches `TOGGLE_GRAPH_PANEL` to show/hide the diagram panel entirely.

**Sources:** [ui/src/pages/definition/WorkflowDefinition.jsx:30-180](), [ui/src/pages/definition/WorkflowDefinition.jsx:347-356]()

## Save and Reset Operations

The editor provides save and reset operations with confirmation dialogs for modified workflows.

### Save Workflow Flow

```mermaid
sequenceDiagram
    participant User
    participant Editor as "WorkflowDefinition"
    participant Dialog as "SaveWorkflowDialog"
    participant API as "API (via Dialog)"
    participant Server as "Conductor Server"
    
    User->>Editor: "Click Save button"
    Editor->>Editor: "handleOpenSave()"
    Editor->>Dialog: "Open with current JSON"
    User->>Dialog: "Confirm save"
    Dialog->>API: "PUT /metadata/workflow"
    API->>Server: "Save workflow definition"
    Server-->>API: "Success response"
    API-->>Dialog: "Success"
    Dialog->>Editor: "handleSaveSuccess(name, version)"
    Editor->>Editor: "setIsModified(false)<br/>refetchVersions()<br/>navigate or refetchWorkflow()"
```

The save operation begins at [ui/src/pages/definition/WorkflowDefinition.jsx:206-214]() where `handleOpenSave` creates a `saveDialog` state object containing:
- `original`: The original fetched JSON (or empty string for new workflows).
- `originalObj`: The original workflow definition object (or null).
- `modified`: The current editor content via `editorRef.current.getValue()`.

The `SaveWorkflowDialog` component handles the actual API call (via `useSaveWorkflow` in [ui/src/data/workflow.js:116-131]()) and success callback `handleSaveSuccess` at [ui/src/pages/definition/WorkflowDefinition.jsx:220-230]().

### Reset Workflow Flow

The reset operation at [ui/src/pages/definition/WorkflowDefinition.jsx:183-203]() either:
- Resets to the current fetched version if `version === workflowVersion` by setting the editor value to `workflowJson` at [ui/src/pages/definition/WorkflowDefinition.jsx:194]().
- Navigates to a different version if `version !== workflowVersion` using `navigate()` at [ui/src/pages/definition/WorkflowDefinition.jsx:197-199]().

The `ResetConfirmationDialog` is shown at [ui/src/pages/definition/WorkflowDefinition.jsx:279-283]() when the user has unsaved changes (`isModified` is true).

**Sources:** [ui/src/pages/definition/WorkflowDefinition.jsx:183-230](), [ui/src/data/workflow.js:116-131]()

## Version Management

The editor supports viewing and switching between different versions of a workflow definition through a version selector dropdown.

### Version Selection Component

The version selector at [ui/src/pages/definition/WorkflowDefinition.jsx:299-314]() renders:
- A `Select` component with "Latest Version" as the default display.
- Menu items for each available version with timestamps.
- Calls `handleResetVersion(version)` on selection change.

Version data is fetched via the `useWorkflowVersions` hook at [ui/src/pages/definition/WorkflowDefinition.jsx:152-153](), which returns an array of versions for the workflow.

### Version Timestamps

The `timestampRenderer` from [ui/src/utils/helpers.js]() is used at [ui/src/pages/definition/WorkflowDefinition.jsx:309]() to display the `createTime` of each version.

### URL-based Version Routing

The editor uses URL parameters to determine which version to display:
- `workflowName` from `params.name` at [ui/src/pages/definition/WorkflowDefinition.jsx:113]().
- `workflowVersion` from `params.version` at [ui/src/pages/definition/WorkflowDefinition.jsx:114]() (undefined for latest).

Changing versions navigates to `/workflowDef/${workflowName}` (latest) or `/workflowDef/${workflowName}/${version}` (specific version) at [ui/src/pages/definition/WorkflowDefinition.jsx:196-199]().

**Sources:** [ui/src/pages/definition/WorkflowDefinition.jsx:113-199](), [ui/src/pages/definition/WorkflowDefinition.jsx:299-314]()

## Data Persistence (Backend)

The UI interacts with the `MetadataResource` controller to persist definitions.

| Operation | UI Hook | REST Endpoint | Controller Method |
|-----------|---------|---------------|-------------------|
| **Save (New)** | `useSaveWorkflow` | `POST /metadata/workflow` | `MetadataResource.create` [rest/src/main/java/com/netflix/conductor/rest/controllers/MetadataResource.java:51-71]() |
| **Update** | `useSaveWorkflow` | `PUT /metadata/workflow` | `MetadataResource.update` [rest/src/main/java/com/netflix/conductor/rest/controllers/MetadataResource.java:79-83]() |
| **Fetch Def** | `useWorkflowDef` | `GET /metadata/workflow/{name}` | `MetadataResource.get` [rest/src/main/java/com/netflix/conductor/rest/controllers/MetadataResource.java:86-91]() |
| **Fetch Versions** | `useWorkflowVersions` | `GET /metadata/workflow/{name}/versions` | `MetadataResource.getWorkflowVersions` [rest/src/main/java/com/netflix/conductor/rest/controllers/MetadataResource.java:127-130]() |

The `MetadataResource` delegates these calls to the `MetadataService` [core/src/main/java/com/netflix/conductor/service/MetadataService.java:33-177](), which performs validation and persists data via the `MetadataDAO` [core/src/main/java/com/netflix/conductor/dao/MetadataDAO.java:24-128]().

**Sources:** [rest/src/main/java/com/netflix/conductor/rest/controllers/MetadataResource.java:51-130](), [core/src/main/java/com/netflix/conductor/service/MetadataService.java:33-177](), [core/src/main/java/com/netflix/conductor/dao/MetadataDAO.java:24-128]()

## State Management Actions

The `workflowDefStateReducer` at [ui/src/pages/definition/WorkflowDefinition.jsx:85-102]() handles primary layout state updates:

### Action Types

The action types are defined at [ui/src/pages/definition/WorkflowDefinition.jsx:72-83]():

```javascript
const actions = {
  NEW_SAVE_COMPLETE: 1,
  SAVE_COMPLETE: 2,
  CONFIRMATION_DIALOG_OPEN: 3,
  CONFIRMATION_DIALOG_CLOSE: 4,
  UPDATE_CODE_PANEL_WIDTH: 5,
  UPDATE_MODIFIED: 6,
  TOGGLE_GRAPH_PANEL: 7,
  SAVE_COMPLETE_CLOSE: 8,
  SAVE_CONFIRMATION_CLOSE: 9,
  SAVE_CONFIRMATION_OPEN: 10,
};
```

The reducer implements handlers for `TOGGLE_GRAPH_PANEL` at [ui/src/pages/definition/WorkflowDefinition.jsx:87-92]() and `UPDATE_CODE_PANEL_WIDTH` at [ui/src/pages/definition/WorkflowDefinition.jsx:93-98]().

**Sources:** [ui/src/pages/definition/WorkflowDefinition.jsx:72-102]()

---

# Page: Execution Monitoring

# Execution Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/main/java/com/netflix/conductor/core/execution/evaluators/ValueParamEvaluator.java](core/src/main/java/com/netflix/conductor/core/execution/evaluators/ValueParamEvaluator.java)
- [ui/package-lock.json](ui/package-lock.json)
- [ui/package.json](ui/package.json)
- [ui/src/components/KeyValueTable.jsx](ui/src/components/KeyValueTable.jsx)
- [ui/src/components/ReactJson.jsx](ui/src/components/ReactJson.jsx)
- [ui/src/components/diagram/TaskPointer.d.ts](ui/src/components/diagram/TaskPointer.d.ts)
- [ui/src/components/diagram/TaskResult.d.ts](ui/src/components/diagram/TaskResult.d.ts)
- [ui/src/components/diagram/WorkflowDAG.js](ui/src/components/diagram/WorkflowDAG.js)
- [ui/src/components/diagram/WorkflowGraph.jsx](ui/src/components/diagram/WorkflowGraph.jsx)
- [ui/src/components/diagram/diagram.scss](ui/src/components/diagram/diagram.scss)
- [ui/src/components/formik/FormikVersionDropdown.jsx](ui/src/components/formik/FormikVersionDropdown.jsx)
- [ui/src/components/index.js](ui/src/components/index.js)
- [ui/src/pages/definition/SaveTaskDialog.jsx](ui/src/pages/definition/SaveTaskDialog.jsx)
- [ui/src/pages/definition/SaveWorkflowDialog.jsx](ui/src/pages/definition/SaveWorkflowDialog.jsx)
- [ui/src/pages/definition/WorkflowDefinition.jsx](ui/src/pages/definition/WorkflowDefinition.jsx)
- [ui/src/pages/definitions/Header.jsx](ui/src/pages/definitions/Header.jsx)
- [ui/src/pages/definitions/Task.jsx](ui/src/pages/definitions/Task.jsx)
- [ui/src/pages/definitions/Workflow.jsx](ui/src/pages/definitions/Workflow.jsx)
- [ui/src/pages/execution/Execution.jsx](ui/src/pages/execution/Execution.jsx)
- [ui/src/pages/execution/ExecutionInputOutput.jsx](ui/src/pages/execution/ExecutionInputOutput.jsx)
- [ui/src/pages/execution/ExecutionJson.jsx](ui/src/pages/execution/ExecutionJson.jsx)
- [ui/src/pages/execution/ExecutionSummary.jsx](ui/src/pages/execution/ExecutionSummary.jsx)
- [ui/src/pages/execution/RightPanel.jsx](ui/src/pages/execution/RightPanel.jsx)
- [ui/src/pages/execution/TaskDetails.jsx](ui/src/pages/execution/TaskDetails.jsx)
- [ui/src/pages/execution/TaskList.jsx](ui/src/pages/execution/TaskList.jsx)
- [ui/src/pages/execution/TaskSummary.jsx](ui/src/pages/execution/TaskSummary.jsx)
- [ui/src/pages/execution/Timeline.jsx](ui/src/pages/execution/Timeline.jsx)
- [ui/src/pages/executions/ResultsTable.jsx](ui/src/pages/executions/ResultsTable.jsx)
- [ui/src/pages/executions/TaskSearch.jsx](ui/src/pages/executions/TaskSearch.jsx)
- [ui/src/pages/executions/WorkflowSearch.jsx](ui/src/pages/executions/WorkflowSearch.jsx)
- [ui/src/pages/kitchensink/Examples.jsx](ui/src/pages/kitchensink/Examples.jsx)
- [ui/src/pages/misc/TaskQueue.jsx](ui/src/pages/misc/TaskQueue.jsx)
- [ui/src/pages/workbench/RunHistory.tsx](ui/src/pages/workbench/RunHistory.tsx)
- [ui/src/pages/workbench/WorkbenchForm.jsx](ui/src/pages/workbench/WorkbenchForm.jsx)
- [ui/src/utils/helpers.js](ui/src/utils/helpers.js)
- [ui/yarn.lock](ui/yarn.lock)

</details>



## Purpose and Scope

This document describes the Conductor UI's execution monitoring capabilities, which enable users to visualize and inspect running or completed workflow executions. The execution monitoring interface provides three distinct views for analyzing workflow state: a visual Diagram view, a detailed Task List, and a Timeline view showing temporal execution patterns.

For information about the overall UI architecture and component structure, see [UI Architecture and Build System](#9.1). For workflow definition editing capabilities, see [Workflow Definition Editor](#9.2).

## Overview

The execution monitoring system displays real-time and historical workflow execution data through an interactive interface. Users can inspect individual task states, view execution timelines, and navigate between related tasks and workflows. The monitoring views fetch workflow execution data from the REST API via the `useWorkflow` hook [ui/src/pages/execution/Execution.jsx:120-124]() and render it using specialized visualization libraries.

**Sources:** [ui/src/pages/execution/TaskDetails.jsx:1-116](), [ui/src/pages/execution/Execution.jsx:117-146]()

## Component Architecture

The execution monitoring interface is structured around a tabbed component hierarchy that coordinates multiple visualization modes. The `Execution` page serves as the parent container, managing the `WorkflowDAG` instance [ui/src/pages/execution/Execution.jsx:134-137]() and task selection state.

```mermaid
graph TB
    ExecutionPage["Execution Page<br/>ui/src/pages/execution/Execution.jsx"]
    TaskDetails["TaskDetails Component<br/>ui/src/pages/execution/TaskDetails.jsx"]
    RightPanel["RightPanel Component<br/>ui/src/pages/execution/RightPanel.jsx"]
    Tabs["Material-UI Tabs<br/>View Selector"]
    
    DiagramView["Diagram View<br/>Tab Index 0"]
    TaskListView["Task List View<br/>Tab Index 1"]
    TimelineView["Timeline View<br/>Tab Index 2"]
    
    WorkflowVisualizer["WorkflowVisualizerJson<br/>orkes-workflow-visualizer"]
    TaskList["TaskList Component<br/>ui/src/pages/execution/TaskList.jsx"]
    Timeline["Timeline Component<br/>ui/src/pages/execution/Timeline.jsx"]
    
    PanAndZoom["PanAndZoomWrapper<br/>ui/src/components/diagram/PanAndZoomWrapper"]
    
    ExecutionPage --> TaskDetails
    ExecutionPage --> RightPanel
    TaskDetails --> Tabs
    
    Tabs --> DiagramView
    Tabs --> TaskListView
    Tabs --> TimelineView
    
    DiagramView --> PanAndZoom
    PanAndZoom --> WorkflowVisualizer
    TaskListView --> TaskList
    TimelineView --> Timeline
    
    ExecutionPage -.manages.-> SelectedTask["selectedTask state"]
    TaskDetails -.manages.-> TabIndex["tabIndex state"]
```

**Key State Management:**

| State Variable | Type | Purpose |
|---------------|------|---------|
| `tabIndex` | number | Controls which visualization view is active (0=Diagram, 1=Task List, 2=Timeline) [ui/src/pages/execution/TaskDetails.jsx:29]() |
| `selectedTask` | object | Tracks the currently selected task by reference name, persisted in URL via `rison` [ui/src/pages/execution/Execution.jsx:132-146]() |
| `dag` | `WorkflowDAG` | Graph representation of the execution [ui/src/pages/execution/Execution.jsx:134-137]() |
| `layout` | object | Maintains diagram dimensions for pan/zoom operations [ui/src/pages/execution/TaskDetails.jsx:31-43]() |

**Sources:** [ui/src/pages/execution/TaskDetails.jsx:22-116](), [ui/src/pages/execution/Execution.jsx:117-186]()

## Diagram View

The Diagram view renders an interactive visual representation of workflow execution using the `WorkflowVisualizerJson` component.

### Diagram Rendering Flow

```mermaid
sequenceDiagram
    participant User
    participant TaskDetails as "TaskDetails Component"
    participant Visualizer as "WorkflowVisualizerJson"
    participant SubWorkflow as "subWorkflowFetcher"
    participant API as "REST API"
    
    User->>TaskDetails: Select Diagram tab
    TaskDetails->>TaskDetails: Set tabIndex to 0
    TaskDetails->>Visualizer: Pass execution data
    Visualizer->>Visualizer: Render workflow graph
    
    alt SubWorkflow Node Present
        Visualizer->>SubWorkflow: Fetch subworkflow definition
        SubWorkflow->>API: GET /metadata/workflow/{name}
        API-->>SubWorkflow: WorkflowDef
        SubWorkflow-->>Visualizer: Definition data
        Visualizer->>Visualizer: Render nested workflow
    end
    
    User->>Visualizer: Click task node
    Visualizer->>TaskDetails: onClick(event, nodeData)
    TaskDetails->>TaskDetails: setSelectedTask({ ref: selectedTaskRefName })
```

### Task Selection Logic

The diagram handles task selection differently based on task status:

**For PENDING tasks:**
```javascript
const selectedTaskRefName = 
  data?.data?.task?.executionData?.status === "PENDING"
    ? pendingTaskSelection(data?.data?.task)?.workflowTask?.taskReferenceName
    : // fallback to iteration logic
```
[ui/src/pages/execution/TaskDetails.jsx:68-74]()

The `pendingTaskSelection` helper [ui/src/utils/helpers.js:141-147]() extracts relevant data for tasks that are in a `PENDING` state. For executed tasks, `taskWithLatestIteration` [ui/src/utils/helpers.js:102-139]() finds the most recent execution attempt.

**Sources:** [ui/src/pages/execution/TaskDetails.jsx:58-95](), [ui/src/utils/helpers.js:102-147]()

### WorkflowDAG Logic

The `WorkflowDAG` class [ui/src/components/diagram/WorkflowDAG.js:4-14]() constructs a graph model from either a definition or an execution object. It maps execution statuses to nodes [ui/src/components/diagram/WorkflowDAG.js:87-94]() and determines which branches were taken in `SWITCH` or `DECISION` tasks by evaluating `outputData.evaluationResult` or `outputData.caseOutput` [ui/src/components/diagram/WorkflowDAG.js:96-114]().

**Sources:** [ui/src/components/diagram/WorkflowDAG.js:4-183]()

## Task Details and Right Panel

When a task is selected, the `RightPanel` component [ui/src/pages/execution/RightPanel.jsx:33-39]() displays comprehensive execution details.

### Right Panel Tabs
The panel includes several tabs for deep inspection:
- **Summary**: Key-value table showing task type, status, execution ID, and timings [ui/src/pages/execution/TaskSummary.jsx:6-21]().
- **Input/Output**: Renders JSON data using the `ReactJson` component [ui/src/pages/execution/RightPanel.jsx:169-190]().
- **Logs**: Displays task-specific execution logs [ui/src/pages/execution/RightPanel.jsx:194-196]().
- **JSON**: The full unabridged task execution result [ui/src/pages/execution/RightPanel.jsx:197-202]().
- **Definition**: The task definition as it existed at runtime [ui/src/pages/execution/RightPanel.jsx:203-208]().

### Iteration and Retry Navigation
If a task has been retried or has multiple iterations (e.g., in a `DO_WHILE` loop), `RightPanel` provides dropdowns to navigate between specific instances [ui/src/pages/execution/RightPanel.jsx:91-113]().

**Sources:** [ui/src/pages/execution/RightPanel.jsx:115-215](), [ui/src/pages/execution/TaskSummary.jsx:6-134]()

## Task List and Timeline Views

### Task List View
The Task List view [ui/src/pages/execution/TaskList.jsx]() presents tasks in a tabular format. It receives the `execution.tasks` array and allows selection by clicking on task rows, which triggers the `setSelectedTask` callback [ui/src/pages/execution/TaskDetails.jsx:96-104]().

### Timeline View
The Timeline view [ui/src/pages/execution/Timeline.jsx]() uses `react-vis-timeline-2` to display tasks chronologically. It maps `task.startTime` and `task.endTime` to duration bars [ui/src/pages/execution/TaskDetails.jsx:105-112]().

**Sources:** [ui/src/pages/execution/TaskDetails.jsx:96-112](), [ui/package.json:40]()

## Sub-Workflow Navigation

Conductor supports deep navigation into sub-workflows. 

1.  **Diagram Navigation**: The `WorkflowVisualizerJson` uses `subWorkflowFetcher` to load nested definitions [ui/src/pages/execution/TaskDetails.jsx:78-86]().
2.  **Summary Links**: In `TaskSummary`, if a task is of type `SUB_WORKFLOW`, links are provided to both the sub-workflow definition and the specific execution instance ID [ui/src/pages/execution/TaskSummary.jsx:95-117]().
3.  **Parent Link**: The main `Execution` header provides a link to the `parentWorkflowId` if the current workflow is itself a sub-workflow [ui/src/pages/execution/Execution.jsx:215-224]().

**Sources:** [ui/src/pages/execution/TaskSummary.jsx:95-117](), [ui/src/pages/execution/Execution.jsx:215-224]()

---

# Page: UI-Next (Next-Generation UI)

# 9.4 UI-Next (Next-Generation UI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ui-next/e2e/__snapshots__/workflow-execution-search-filters.spec.ts/execution-search-sql-mode-desktop.png](ui-next/e2e/__snapshots__/workflow-execution-search-filters.spec.ts/execution-search-sql-mode-desktop.png)
- [ui-next/e2e/__snapshots__/workflow-execution-search-filters.spec.ts/execution-search-sql-mode-laptop.png](ui-next/e2e/__snapshots__/workflow-execution-search-filters.spec.ts/execution-search-sql-mode-laptop.png)
- [ui-next/e2e/__snapshots__/workflow-execution-search-filters.spec.ts/execution-search-with-multiple-filters-desktop.png](ui-next/e2e/__snapshots__/workflow-execution-search-filters.spec.ts/execution-search-with-multiple-filters-desktop.png)
- [ui-next/e2e/__snapshots__/workflow-execution-search-filters.spec.ts/execution-search-with-multiple-filters-laptop.png](ui-next/e2e/__snapshots__/workflow-execution-search-filters.spec.ts/execution-search-with-multiple-filters-laptop.png)
- [ui-next/e2e/__snapshots__/workflow-execution-search-filters.spec.ts/execution-search-with-multiple-filters-mobile.png](ui-next/e2e/__snapshots__/workflow-execution-search-filters.spec.ts/execution-search-with-multiple-filters-mobile.png)
- [ui-next/e2e/__snapshots__/workflow-execution-search-filters.spec.ts/execution-search-with-multiple-filters-tablet.png](ui-next/e2e/__snapshots__/workflow-execution-search-filters.spec.ts/execution-search-with-multiple-filters-tablet.png)
- [ui-next/e2e/workflow-execution-search-filters.spec.ts](ui-next/e2e/workflow-execution-search-filters.spec.ts)
- [ui-next/public/context.js](ui-next/public/context.js)
- [ui-next/src/commonServices/execution.ts](ui-next/src/commonServices/execution.ts)
- [ui-next/src/components/FlatMapForm/ConductorAutocompleteVariables.tsx](ui-next/src/components/FlatMapForm/ConductorAutocompleteVariables.tsx)
- [ui-next/src/components/StatusBadge.tsx](ui-next/src/components/StatusBadge.tsx)
- [ui-next/src/components/StatusTagChip.tsx](ui-next/src/components/StatusTagChip.tsx)
- [ui-next/src/components/WorkflowStatusBadge.tsx](ui-next/src/components/WorkflowStatusBadge.tsx)
- [ui-next/src/components/features/auth/AuthProvider.tsx](ui-next/src/components/features/auth/AuthProvider.tsx)
- [ui-next/src/components/features/flow/components/RichAddTaskMenu/AddTaskSidebar.tsx](ui-next/src/components/features/flow/components/RichAddTaskMenu/AddTaskSidebar.tsx)
- [ui-next/src/components/features/flow/components/RichAddTaskMenu/QuickAddMenu.tsx](ui-next/src/components/features/flow/components/RichAddTaskMenu/QuickAddMenu.tsx)
- [ui-next/src/components/features/flow/components/RichAddTaskMenu/iconsForTaskTypes.ts](ui-next/src/components/features/flow/components/RichAddTaskMenu/iconsForTaskTypes.ts)
- [ui-next/src/components/features/flow/components/RichAddTaskMenu/state/actions.ts](ui-next/src/components/features/flow/components/RichAddTaskMenu/state/actions.ts)
- [ui-next/src/components/features/flow/components/RichAddTaskMenu/taskGenerator.ts](ui-next/src/components/features/flow/components/RichAddTaskMenu/taskGenerator.ts)
- [ui-next/src/components/features/flow/components/shapes/TaskCard/CardAttemptsBadge.test.tsx](ui-next/src/components/features/flow/components/shapes/TaskCard/CardAttemptsBadge.test.tsx)
- [ui-next/src/components/features/flow/components/shapes/TaskCard/CardIcon.jsx](ui-next/src/components/features/flow/components/shapes/TaskCard/CardIcon.jsx)
- [ui-next/src/components/features/flow/components/shapes/TaskCard/CardLabel.jsx](ui-next/src/components/features/flow/components/shapes/TaskCard/CardLabel.jsx)
- [ui-next/src/components/features/flow/components/shapes/TaskCard/TaskCard.tsx](ui-next/src/components/features/flow/components/shapes/TaskCard/TaskCard.tsx)
- [ui-next/src/components/features/flow/components/shapes/TaskCard/__snapshots__/CardAttemptsBadge.test.tsx.snap](ui-next/src/components/features/flow/components/shapes/TaskCard/__snapshots__/CardAttemptsBadge.test.tsx.snap)
- [ui-next/src/components/features/flow/components/shapes/TaskCard/helpers.test.ts](ui-next/src/components/features/flow/components/shapes/TaskCard/helpers.test.ts)
- [ui-next/src/components/features/flow/components/shapes/TaskCard/helpers.ts](ui-next/src/components/features/flow/components/shapes/TaskCard/helpers.ts)
- [ui-next/src/components/features/tags/AddTagDialog.tsx](ui-next/src/components/features/tags/AddTagDialog.tsx)
- [ui-next/src/components/features/tags/ReplaceTagsInput.tsx](ui-next/src/components/features/tags/ReplaceTagsInput.tsx)
- [ui-next/src/components/features/tags/tagUtils.ts](ui-next/src/components/features/tags/tagUtils.ts)
- [ui-next/src/components/integrationIconMap.ts](ui-next/src/components/integrationIconMap.ts)
- [ui-next/src/components/providers/sidebar/SidebarItem.tsx](ui-next/src/components/providers/sidebar/SidebarItem.tsx)
- [ui-next/src/components/providers/sidebar/UiSidebar.tsx](ui-next/src/components/providers/sidebar/UiSidebar.tsx)
- [ui-next/src/components/providers/sidebar/types.ts](ui-next/src/components/providers/sidebar/types.ts)
- [ui-next/src/components/ui/ClipboardCopy.tsx](ui-next/src/components/ui/ClipboardCopy.tsx)
- [ui-next/src/components/ui/ConductorSliderStateless.tsx](ui-next/src/components/ui/ConductorSliderStateless.tsx)
- [ui-next/src/components/ui/TagChip.tsx](ui-next/src/components/ui/TagChip.tsx)
- [ui-next/src/components/ui/buttons/DropdownButton.tsx](ui-next/src/components/ui/buttons/DropdownButton.tsx)
- [ui-next/src/pages/agent/RunAgent.tsx](ui-next/src/pages/agent/RunAgent.tsx)
- [ui-next/src/pages/agent/executions/AgentSearch.tsx](ui-next/src/pages/agent/executions/AgentSearch.tsx)
- [ui-next/src/pages/agent/executions/DatePickerComponent.tsx](ui-next/src/pages/agent/executions/DatePickerComponent.tsx)
- [ui-next/src/pages/agent/index.ts](ui-next/src/pages/agent/index.ts)
- [ui-next/src/pages/definition/EditorPanel/TaskFormTab/TaskFormContent.tsx](ui-next/src/pages/definition/EditorPanel/TaskFormTab/TaskFormContent.tsx)
- [ui-next/src/pages/definition/EditorPanel/TaskFormTab/forms/LLMFormFields/LLMAutocompleteVariables.tsx](ui-next/src/pages/definition/EditorPanel/TaskFormTab/forms/LLMFormFields/LLMAutocompleteVariables.tsx)
- [ui-next/src/pages/definition/EditorPanel/TaskFormTab/forms/LLMFormFields/LLMFormFieldsWrapper.tsx](ui-next/src/pages/definition/EditorPanel/TaskFormTab/forms/LLMFormFields/LLMFormFieldsWrapper.tsx)
- [ui-next/src/pages/definition/EditorPanel/TaskFormTab/forms/LLMFormFields/state/actions.ts](ui-next/src/pages/definition/EditorPanel/TaskFormTab/forms/LLMFormFields/state/actions.ts)
- [ui-next/src/pages/definition/EditorPanel/TaskFormTab/forms/LLMFormFields/state/machine.ts](ui-next/src/pages/definition/EditorPanel/TaskFormTab/forms/LLMFormFields/state/machine.ts)
- [ui-next/src/pages/definition/EditorPanel/TaskFormTab/forms/LLMFormFields/state/services.ts](ui-next/src/pages/definition/EditorPanel/TaskFormTab/forms/LLMFormFields/state/services.ts)
- [ui-next/src/pages/definition/EditorPanel/TaskFormTab/forms/LLMFormFields/state/types.ts](ui-next/src/pages/definition/EditorPanel/TaskFormTab/forms/LLMFormFields/state/types.ts)
- [ui-next/src/pages/definition/EditorPanel/TaskFormTab/forms/LLMTextCompleteTaskForm.tsx](ui-next/src/pages/definition/EditorPanel/TaskFormTab/forms/LLMTextCompleteTaskForm.tsx)
- [ui-next/src/pages/definition/EditorPanel/TaskFormTab/forms/MCPTaskForm.tsx](ui-next/src/pages/definition/EditorPanel/TaskFormTab/forms/MCPTaskForm.tsx)
- [ui-next/src/pages/definition/EventHandler/eventhandlers/state/services.ts](ui-next/src/pages/definition/EventHandler/eventhandlers/state/services.ts)
- [ui-next/src/pages/definition/WorkflowDefinition.tsx](ui-next/src/pages/definition/WorkflowDefinition.tsx)
- [ui-next/src/pages/definition/errorInspector/state/schemaValidator.ts](ui-next/src/pages/definition/errorInspector/state/schemaValidator.ts)
- [ui-next/src/pages/definition/state/action.ts](ui-next/src/pages/definition/state/action.ts)
- [ui-next/src/pages/definition/state/guards.test.ts](ui-next/src/pages/definition/state/guards.test.ts)
- [ui-next/src/pages/definition/state/guards.ts](ui-next/src/pages/definition/state/guards.ts)
- [ui-next/src/pages/definition/state/hook.ts](ui-next/src/pages/definition/state/hook.ts)
- [ui-next/src/pages/definition/state/machine.ts](ui-next/src/pages/definition/state/machine.ts)
- [ui-next/src/pages/definition/task/form/TaskDefinitionForm.tsx](ui-next/src/pages/definition/task/form/TaskDefinitionForm.tsx)
- [ui-next/src/pages/definitions/EventHandler.tsx](ui-next/src/pages/definitions/EventHandler.tsx)
- [ui-next/src/pages/definitions/Scheduler/Schedules.tsx](ui-next/src/pages/definitions/Scheduler/Schedules.tsx)
- [ui-next/src/pages/definitions/Task.tsx](ui-next/src/pages/definitions/Task.tsx)
- [ui-next/src/pages/definitions/Workflow.tsx](ui-next/src/pages/definitions/Workflow.tsx)
- [ui-next/src/pages/definitions/dialog/CloneScheduleDialog.tsx](ui-next/src/pages/definitions/dialog/CloneScheduleDialog.tsx)
- [ui-next/src/pages/execution/Execution.tsx](ui-next/src/pages/execution/Execution.tsx)
- [ui-next/src/pages/execution/RightPanel/CollapsibleIterationList.tsx](ui-next/src/pages/execution/RightPanel/CollapsibleIterationList.tsx)
- [ui-next/src/pages/execution/RightPanel/DoWhileIteration.test.tsx](ui-next/src/pages/execution/RightPanel/DoWhileIteration.test.tsx)
- [ui-next/src/pages/execution/RightPanel/DoWhileIteration.tsx](ui-next/src/pages/execution/RightPanel/DoWhileIteration.tsx)
- [ui-next/src/pages/execution/RightPanel/InlineTaskIterations.tsx](ui-next/src/pages/execution/RightPanel/InlineTaskIterations.tsx)
- [ui-next/src/pages/execution/RightPanel/IterationSection.test.tsx](ui-next/src/pages/execution/RightPanel/IterationSection.test.tsx)
- [ui-next/src/pages/execution/RightPanel/IterationSection.tsx](ui-next/src/pages/execution/RightPanel/IterationSection.tsx)
- [ui-next/src/pages/execution/RightPanel/RightPanel.tsx](ui-next/src/pages/execution/RightPanel/RightPanel.tsx)
- [ui-next/src/pages/execution/Timeline.tsx](ui-next/src/pages/execution/Timeline.tsx)
- [ui-next/src/pages/execution/helpers.ts](ui-next/src/pages/execution/helpers.ts)
- [ui-next/src/pages/execution/state/constants.ts](ui-next/src/pages/execution/state/constants.ts)
- [ui-next/src/pages/execution/state/guards.ts](ui-next/src/pages/execution/state/guards.ts)
- [ui-next/src/pages/execution/state/hook.ts](ui-next/src/pages/execution/state/hook.ts)
- [ui-next/src/pages/execution/state/machine.ts](ui-next/src/pages/execution/state/machine.ts)
- [ui-next/src/pages/executions/TaskSearch.tsx](ui-next/src/pages/executions/TaskSearch.tsx)
- [ui-next/src/pages/executions/WorkflowSearch.tsx](ui-next/src/pages/executions/WorkflowSearch.tsx)
- [ui-next/src/pages/scheduler/Schedule.tsx](ui-next/src/pages/scheduler/Schedule.tsx)
- [ui-next/src/pages/scheduler/hooks/useWorkflowConfig.ts](ui-next/src/pages/scheduler/hooks/useWorkflowConfig.ts)
- [ui-next/src/pages/scheduler/schedulerHooks.ts](ui-next/src/pages/scheduler/schedulerHooks.ts)
- [ui-next/src/plugins/registry/registry.ts](ui-next/src/plugins/registry/registry.ts)
- [ui-next/src/plugins/registry/types.ts](ui-next/src/plugins/registry/types.ts)
- [ui-next/src/routes/__tests__/router.test.tsx](ui-next/src/routes/__tests__/router.test.tsx)
- [ui-next/src/routes/routes.tsx](ui-next/src/routes/routes.tsx)
- [ui-next/src/types/Integrations.ts](ui-next/src/types/Integrations.ts)
- [ui-next/src/types/Prompts.ts](ui-next/src/types/Prompts.ts)
- [ui-next/src/types/RemoteServiceTypes.ts](ui-next/src/types/RemoteServiceTypes.ts)
- [ui-next/src/types/TaskType.ts](ui-next/src/types/TaskType.ts)
- [ui-next/src/utils/constants/common.ts](ui-next/src/utils/constants/common.ts)
- [ui-next/src/utils/fieldHelpers.tsx](ui-next/src/utils/fieldHelpers.tsx)
- [ui-next/src/utils/flags.ts](ui-next/src/utils/flags.ts)
- [ui-next/src/utils/helpers.ts](ui-next/src/utils/helpers.ts)
- [ui-next/src/utils/hooks/useGetSchedulerDefinitions.ts](ui-next/src/utils/hooks/useGetSchedulerDefinitions.ts)
- [ui-next/src/utils/humanizeStatus.test.ts](ui-next/src/utils/humanizeStatus.test.ts)
- [ui-next/src/utils/pluralizeResults.test.ts](ui-next/src/utils/pluralizeResults.test.ts)
- [ui-next/src/utils/query.ts](ui-next/src/utils/query.ts)
- [ui-next/src/utils/utils.ts](ui-next/src/utils/utils.ts)

</details>



## Purpose and Scope

The `ui-next` is the next-generation user interface for Conductor, implemented as a TypeScript/React application. It offers a modern, modular, and extensible architecture designed to provide a richer user experience for defining workflows, monitoring executions, managing schedules, and extending UI capabilities via plugins.

This page documents the architecture of the `ui-next` application, focusing in depth on:

- The overall application architecture and key libraries.
- The state machine-based workflow definition editor and validation.
- The scheduler UI and its form/code duality.
- The plugin system for extending UI functionalities.
- Differences and improvements over the classic UI.

---

## 1. Architecture Overview

The UI-Next application is built using React (v18) with TypeScript for type safety. It leverages several cutting-edge libraries and design patterns:

- **XState State Machines:** The core of the editor and form workflows is modeled using state machines, improving clarity, maintainability, and predictable state transitions [ui-next/src/pages/definition/state/machine.ts:1-50]().
- **Material-UI (MUI):** Provides consistent UI components and theming [ui-next/src/pages/definition/EditorPanel/TaskFormTab/TaskFormContent.tsx:1-5]().
- **React Router:** Handles all routing of the single-page app, defining core OSS routes and allowing enterprise plugin routes [ui-next/src/routes/routes.tsx:1-264]().
- **Plugins:** An extensible registry system that supports registering routes, UI components (task forms), and functionality extensions [ui-next/src/plugins/registry/types.ts:1-14]().
- **Monaco Editor:** Rich JSON editing experience within workflow and schedule editors [ui-next/src/pages/scheduler/Schedule.tsx:1-12]().
- **Data Fetching Hooks:** Utilizes React Query and custom hooks for asynchronous backend interaction and caching [ui-next/src/utils/query.ts:1-25]().

### Core Module Dependencies

Key dependencies ensure modular, strongly-typed development, enabling rich UI state control combined with robust editing features. The system uses `ajv` for high-performance JSON schema validation of workflow and task definitions [ui-next/src/pages/definition/errorInspector/state/schemaValidator.ts:1-33]().

**Sources:** [ui-next/src/pages/definition/EditorPanel/TaskFormTab/TaskFormContent.tsx:1-5](), [ui-next/src/routes/routes.tsx:1-264](), [ui-next/src/plugins/registry/types.ts:1-14](), [ui-next/src/pages/definition/errorInspector/state/schemaValidator.ts:1-33]().

---

## 2. State Machine-Based Workflow Editor

The workflow definition editor in `ui-next` centralizes its logic around [XState](https://xstate.js.org/), which models complex UI state and user interactions as explicit state machines.

### Core Concepts

- **Definition Machine:** Controls global workflow definition loading, saving, and editing states [ui-next/src/pages/definition/state/machine.ts:1-50]().
- **Form Machines:** Nested state actors for individual forms, especially the task form editor [ui-next/src/pages/definition/EditorPanel/TaskFormTab/state/index.ts:1-20]().
- **Context:** Holds the current workflow definition, task details, and UI flags.
- **Selectors:** `xstate/react` selectors observe machine context slices for UI reactivity [ui-next/src/pages/definition/EditorPanel/TaskFormTab/TaskFormContent.tsx:3-4]().

### Task Forms and Validation

The editor uses the `getTaskForm()` function to map task types to React components. This system integrates with the `pluginRegistry`, allowing enterprise tasks to register custom forms, falling back to core OSS forms like `HTTPTaskForm` or `SimpleTaskForm` [ui-next/src/pages/definition/EditorPanel/TaskFormTab/TaskFormContent.tsx:91-213]().

Validation is handled by `schemaValidator.ts`, which uses `ajv` to identify errors in both the workflow root and specific tasks [ui-next/src/pages/definition/errorInspector/state/schemaValidator.ts:38-42]().

#### Workflow Editor Components & State Machines

```mermaid
flowchart LR
  subgraph WorkflowEditor["Workflow Editor UI"]
    EP["EditorPanel.tsx"]
    GP["GraphPanel"]
    TForm["TaskFormContent.tsx"]
    AP["AssistantPanel"]
  end

  subgraph StateMachines["XState State Machines"]
    DM["WorkflowEditContext (machine.ts)"]
    FM["TaskFormContext (state/index.ts)"]
  end

  EP -- "useContext" --> DM
  TForm -- "useContext" --> FM
  FM -- "getTaskForm()" --> "forms/ (TaskFormContent.tsx)"
  EP -- "renders" --> GP & TForm & AP

  classDef ui fill:#fff,stroke:#000
  class WorkflowEditor ui
  class StateMachines ui
```

**Sources:** [ui-next/src/pages/definition/state/machine.ts:1-50](), [ui-next/src/pages/definition/EditorPanel/TaskFormTab/TaskFormContent.tsx:91-213](), [ui-next/src/pages/definition/errorInspector/state/schemaValidator.ts:38-42]().

---

## 3. Scheduler UI: Form and Code Modes

The Scheduler UI provides a rich interface to define and manage time-based workflow schedules driven by cron expressions [ui-next/src/pages/definitions/Scheduler/Schedules.tsx:69-74]().

### Features

- **Cron Visualization:** Uses `cronstrue` to provide human-readable descriptions of cron strings [ui-next/src/pages/definitions/Scheduler/Schedules.tsx:107-116]().
- **Dual-mode Editing:** Guided form input via `Schedule.tsx` and JSON code editing via `ScheduleDiffEditor.tsx` [ui-next/src/pages/scheduler/Schedule.tsx:40-42]().
- **Data Transformation:** Functions like `codeToFormData()` and `formToCodeData()` convert data between the editor and the form state [ui-next/src/pages/scheduler/Schedule.tsx:43-48]().

### Scheduler UI Data Flow

```mermaid
flowchart LR
  subgraph SchedulerUI["Scheduler UI (Schedule.tsx)"]
    CronSec["CronExpressionSection.tsx"]
    WorkflowSec["WorkflowConfigSection.tsx"]
    DiffEditor["ScheduleDiffEditor.tsx"]
  end

  subgraph Hooks["Custom Hooks (schedulerHooks.ts)"]
    UseSched["useSchedule"]
    UseSaveSched["useSaveSchedule"]
    UseSchedState["useScheduleState"]
  end

  "Schedule.tsx" --> CronSec & WorkflowSec & DiffEditor
  "Schedule.tsx" -- "query" --> UseSched
  "Schedule.tsx" -- "mutation" --> UseSaveSched
  "Schedule.tsx" -- "state" --> UseSchedState

  UseSched -- "fetchWithContext" --> "Backend API"
  UseSaveSched -- "mutate" --> "Backend API"

  classDef ui fill:#fff,stroke:#000
  class SchedulerUI ui
  class Hooks ui
```

**Sources:** [ui-next/src/pages/definitions/Scheduler/Schedules.tsx:69-116](), [ui-next/src/pages/scheduler/Schedule.tsx:1-48](), [ui-next/src/pages/scheduler/schedulerHooks.ts:1-50]().

---

## 4. Plugin System

The `ui-next` supports an extensible plugin system via the `pluginRegistry`. This allows for deep customization without modifying the core codebase [ui-next/src/plugins/registry/types.ts:1-14]().

### Contributed Functionality
Plugins can register:
- **Routes:** Authenticated and public `RouteObject` instances [ui-next/src/plugins/registry/types.ts:121-142]().
- **Sidebar Items:** Menu items with custom icons and badges [ui-next/src/plugins/registry/types.ts:115-160]().
- **Task Forms:** Custom React components for specific task types in the editor [ui-next/src/plugins/registry/types.ts:45-50]().
- **Auth Providers:** Components that wrap the application to provide authentication (e.g., OIDC, Okta) [ui-next/src/plugins/registry/types.ts:176-181]().
- **Search Providers:** Global search extensions for specific entity types [ui-next/src/plugins/registry/types.ts:217-230]().

The `pluginRegistry` implementation uses a singleton pattern and caches results for performance [ui-next/src/plugins/registry/registry.ts:33-80]().

**Sources:** [ui-next/src/plugins/registry/types.ts:1-230](), [ui-next/src/plugins/registry/registry.ts:1-80]().

---

## 5. Execution Monitoring

The execution view provides a detailed breakdown of workflow and task status. The `RightPanel` is the primary interface for inspecting task details during execution [ui-next/src/pages/execution/RightPanel/RightPanel.tsx:70-75]().

- **Task Tabs:** Provides Summary, Input, Output, JSON, and Logs tabs for each task [ui-next/src/pages/execution/RightPanel/RightPanel.tsx:30-38]().
- **Plugin Panels:** Task-specific execution panels can be registered via plugins (e.g., for AI tasks or specialized workers) [ui-next/src/pages/execution/RightPanel/RightPanel.tsx:155-157]().
- **Iteration Support:** For `DO_WHILE` tasks, the panel allows navigating through different iterations [ui-next/src/pages/execution/RightPanel/RightPanel.tsx:99-100]().

**Sources:** [ui-next/src/pages/execution/RightPanel/RightPanel.tsx:30-157]().

---

## 6. Differences from Classic UI

| Feature | Classic UI | UI-Next |
| :--- | :--- | :--- |
| **Language** | JavaScript | TypeScript (Strict Mode) |
| **State Management** | Redux / Local State | XState (Finite State Machines) |
| **Workflow Editor** | Basic JSON/Graph | Modular, Plugin-aware, Schema-validated |
| **Extensibility** | Hardcoded | Registry-based Plugin System |
| **Scheduler** | Basic Forms | Dual Form/Code mode with Cron Preview |
| **Validation** | Server-side mostly | Client-side `ajv` schema validation |

**Sources:** [ui-next/package.json:1-50](), [ui-next/src/plugins/registry/types.ts:1-14](), [ui-next/src/pages/definition/errorInspector/state/schemaValidator.ts:29-36]().

---

# Page: Monitoring and Metrics

# Monitoring and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [core/src/main/java/com/netflix/conductor/metrics/MetricsCollector.java](core/src/main/java/com/netflix/conductor/metrics/MetricsCollector.java)
- [core/src/main/java/com/netflix/conductor/metrics/Monitors.java](core/src/main/java/com/netflix/conductor/metrics/Monitors.java)
- [core/src/test/java/com/netflix/conductor/metrics/MetricsCollectorTest.java](core/src/test/java/com/netflix/conductor/metrics/MetricsCollectorTest.java)
- [core/src/test/java/com/netflix/conductor/metrics/MonitorsTest.java](core/src/test/java/com/netflix/conductor/metrics/MonitorsTest.java)
- [docker/README.md](docker/README.md)
- [docker/docker-compose.yaml](docker/docker-compose.yaml)
- [docker/server/Dockerfile](docker/server/Dockerfile)
- [docker/server/bin/startup.sh](docker/server/bin/startup.sh)
- [docker/server/config/config-mysql.properties](docker/server/config/config-mysql.properties)
- [docker/server/config/config-postgres.properties](docker/server/config/config-postgres.properties)
- [docker/server/config/config-redis.properties](docker/server/config/config-redis.properties)
- [docker/server/config/config.properties](docker/server/config/config.properties)
- [docker/ui/Dockerfile](docker/ui/Dockerfile)
- [docker/ui/README.md](docker/ui/README.md)
- [redis-configuration/build.gradle](redis-configuration/build.gradle)
- [scheduler/core/build.gradle](scheduler/core/build.gradle)
- [server/src/main/java/com/netflix/conductor/Conductor.java](server/src/main/java/com/netflix/conductor/Conductor.java)
- [task-status-listener/src/main/java/com/netflix/conductor/contribs/listener/StatusNotifierNotificationProperties.java](task-status-listener/src/main/java/com/netflix/conductor/contribs/listener/StatusNotifierNotificationProperties.java)
- [task-status-listener/src/main/java/com/netflix/conductor/contribs/listener/TaskStatusPublisher.java](task-status-listener/src/main/java/com/netflix/conductor/contribs/listener/TaskStatusPublisher.java)
- [task-status-listener/src/test/java/com/netflix/conductor/contribs/listener/TaskStatusPublisherTest.java](task-status-listener/src/test/java/com/netflix/conductor/contribs/listener/TaskStatusPublisherTest.java)
- [workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/statuschange/StatusChangePublisher.java](workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/statuschange/StatusChangePublisher.java)
- [workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/statuschange/StatusChangePublisherConfiguration.java](workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/statuschange/StatusChangePublisherConfiguration.java)
- [workflow-event-listener/src/test/java/com/netflix/conductor/contribs/listener/statuschange/StatusChangePublisherTest.java](workflow-event-listener/src/test/java/com/netflix/conductor/contribs/listener/statuschange/StatusChangePublisherTest.java)

</details>



## Introduction

Conductor provides comprehensive monitoring and metrics capabilities to track the health, performance, and operational characteristics of workflows and tasks. The metrics system is built on **Micrometer**, a vendor-neutral application metrics facade that supports integration with multiple monitoring systems including Prometheus, Datadog, CloudWatch, and others.

The metrics cover workflow execution, task processing, queue operations, and system health. All metrics are collected through the `Monitors` class, which provides a static API to record operational data throughout the engine [core/src/main/java/com/netflix/conductor/metrics/Monitors.java:42-190]().

Sources: [core/src/main/java/com/netflix/conductor/metrics/Monitors.java:13-42](), [core/src/main/java/com/netflix/conductor/metrics/MetricsCollector.java:1-30]()

## Metrics Architecture

### Overview

Conductor's metrics architecture uses Micrometer's `CompositeMeterRegistry` pattern. This allows metrics to be published to multiple monitoring backends simultaneously. The `MetricsCollector` class initializes this composite registry and registers all configured exporters [core/src/main/java/com/netflix/conductor/metrics/Monitors.java:45-51]().

**Metrics Architecture Diagram**

```mermaid
graph TB
    subgraph ServiceLayer["Service Layer"]
        WE["WorkflowExecutor"]
        ES["ExecutionService"]
        DS["DeciderService"]
        SCP["StatusChangePublisher"]
    end
    
    subgraph MetricsFacade["Metrics Facade"]
        MON["Monitors.java<br/>Static API"]
    end
    
    subgraph MicrometerCore["Micrometer Core"]
        MC["MetricsCollector.java<br/>@Component"]
        CMR["CompositeMeterRegistry<br/>registry"]
        SMR["SimpleMeterRegistry<br/>(Internal Cache)"]
    end
    
    subgraph Exporters["Exporters - Conditional @Bean"]
        PROM["PrometheusMeterRegistry"]
        DD["DatadogMeterRegistry"]
        CW["CloudWatchMeterRegistry"]
        LOG["LoggingMeterRegistry"]
    end
    
    WE --> MON
    ES --> MON
    DS --> MON
    SCP --> MON
    
    MON --> CMR
    MC --> CMR
    CMR --> SMR
    
    CMR --> PROM
    CMR --> DD
    CMR --> CW
    CMR --> LOG
```

Sources: [core/src/main/java/com/netflix/conductor/metrics/Monitors.java:45-64](), [core/src/main/java/com/netflix/conductor/metrics/MetricsCollector.java:23-45]()

### Core Components

**Monitors Class**
The `Monitors` class is the primary entry point for instrumentation. It maintains cached instances of counters, timers, gauges, and distribution summaries in concurrent maps to ensure high-performance recording [core/src/main/java/com/netflix/conductor/metrics/Monitors.java:67-73]().

**MetricsCollector**
The `MetricsCollector` is a Spring-managed component that wires the `MeterRegistry` beans into the static `Monitors` registry [core/src/main/java/com/netflix/conductor/metrics/MetricsCollector.java:32-45](). It ensures that even if external registries (like Prometheus) are not yet ready, metrics are not dropped by utilizing an internal `SimpleMeterRegistry` [core/src/main/java/com/netflix/conductor/metrics/Monitors.java:47-51]().

**Metric Entity Association**

```mermaid
classDiagram
    class Monitors {
        +getCounter(name, tags)$ Counter
        +getTimer(name, tags)$ Timer
        +getGauge(name, tags)$ AtomicDouble
        +recordQueueWaitTime(taskType, time)$
        +recordTaskExecutionTime(taskType, time, status)$
        +recordWorkflowCompletion(name, time, status)$
        +recordWebhookPublishSuccess(type, name, status)$
    }
    
    class MetricsCollector {
        -CompositeMeterRegistry compositeRegistry
        +MetricsCollector(List~MeterRegistry~ registries)
    }

    class StatusChangePublisher {
        -BlockingQueue~WorkflowModel~ blockingQueue
        +onWorkflowCompleted(workflow)
    }

    Monitors <.. StatusChangePublisher : calls recordWebhookPublishSuccess
    MetricsCollector --> Monitors : addMeterRegistry()
```

Sources: [core/src/main/java/com/netflix/conductor/metrics/Monitors.java:76-185](), [workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/statuschange/StatusChangePublisher.java:77-80]()

## Key Metric Types

Conductor tracks several categories of metrics to provide visibility into the orchestration engine.

### Workflow Execution Metrics
Recorded during the lifecycle of a workflow execution.

| Metric Name | Type | Description | Tags |
|:---|:---|:---|:---|
| `workflow_completion` | Timer | Time taken for a workflow to complete | `workflowName`, `status`, `version` |
| `workflow_failure` | Counter | Number of failed workflows | `workflowName`, `status`, `version` |
| `workflow_start_error` | Counter | Errors during workflow initiation | `workflowName`, `errorType` |

Sources: [core/src/main/java/com/netflix/conductor/metrics/Monitors.java:188-190]()

### Task and Worker Metrics
Critical for understanding worker performance and queue health.

| Metric Name | Type | Description | Tags |
|:---|:---|:---|:---|
| `task_queue_wait` | Timer | Time a task spends in the queue before being polled | `taskType` |
| `task_execution` | Timer | Time taken by a worker to execute the task | `taskType`, `status` |
| `task_poll` | Counter | Rate of task polling by workers | `taskType`, `domain` |
| `task_poll_error` | Counter | Errors during task polling | `taskType` |

Sources: [core/src/main/java/com/netflix/conductor/metrics/Monitors.java:180-185]()

### Webhook and Listener Metrics
Tracks the health of status change notifications and external listeners.

| Metric Name | Type | Description | Tags |
|:---|:---|:---|:---|
| `webhook_publish_success` | Counter | Successful status notifications sent | `type`, `name`, `status` |
| `webhook_publish_failure` | Counter | Failed status notifications | `type`, `name`, `error` |
| `webhook_queue_depth` | Gauge | Number of notifications pending in the internal buffer | `type` |

Sources: [workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/statuschange/StatusChangePublisher.java:77-99](), [core/src/main/java/com/netflix/conductor/metrics/Monitors.java:190-210]()

## Configuration and Exporters

### Prometheus Integration
Prometheus is commonly used with Conductor. It is enabled via Spring Boot properties and exposed through the `/actuator/prometheus` endpoint.

```properties
# Example configuration for Prometheus
conductor.metrics-prometheus.enabled=true
management.endpoints.web.exposure.include=prometheus
```
Sources: [docker/server/config/config-mysql.properties:25-26]()

### Persistence Specific Metrics
Different persistence backends may contribute specific metrics. For example, Redis-based deployments track connection pool health and command latency through Micrometer's standard instrumentation.

| Backend | Implementation Detail |
|:---|:---|
| **Redis** | Uses `micrometer-core` for tracking Jedis/Lettuce connection pools [redis-configuration/build.gradle:9-10]() |
| **SQL** | Standard Spring Boot DataSource metrics for connection counts and query times |

### Configuration via Environment
Configuration can be passed through a properties file specified by `CONDUCTOR_CONFIG_FILE` [server/src/main/java/com/netflix/conductor/Conductor.java:109-115]().

```bash
# Starting Conductor with a specific config file containing metrics settings
java -DCONDUCTOR_CONFIG_FILE=/app/config/config-mysql.properties -jar conductor-server.jar
```
Sources: [docker/server/bin/startup.sh:33](), [server/src/main/java/com/netflix/conductor/Conductor.java:109-126]()

## Operational Monitoring Best Practices

1. **Queue Depth**: Monitor `task_queue_depth` (exposed via `Monitors.recordQueueDepth`) to identify bottlenecks where workers are not keeping up with the task generation rate.
2. **Error Rates**: Alert on `workflow_server_error` which tracks internal exceptions within the Conductor server, tagged by class and method name [core/src/main/java/com/netflix/conductor/metrics/Monitors.java:172-175]().
3. **Webhook Latency**: If using `StatusChangePublisher`, monitor the `webhook_queue_depth` gauge. A rising value indicates that the external notification endpoint is slow or unreachable [workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/statuschange/StatusChangePublisher.java:38-41]().

Sources: [core/src/main/java/com/netflix/conductor/metrics/Monitors.java:172-175](), [workflow-event-listener/src/main/java/com/netflix/conductor/contribs/listener/statuschange/StatusChangePublisher.java:117-120]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/deprecate-standalone.yml](.github/workflows/deprecate-standalone.yml)
- [.github/workflows/generate_gh_pages.yml](.github/workflows/generate_gh_pages.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/publish_build.yaml](.github/workflows/publish_build.yaml)
- [.github/workflows/publish_s3.yaml](.github/workflows/publish_s3.yaml)
- [.github/workflows/ui-next-ci.yml](.github/workflows/ui-next-ci.yml)
- [.github/workflows/ui-next-integration-ci.yml](.github/workflows/ui-next-integration-ci.yml)
- [README.md](README.md)
- [deploy.gradle](deploy.gradle)
- [docker/README.md](docker/README.md)
- [docker/conductor-standalone-deprecation/Dockerfile](docker/conductor-standalone-deprecation/Dockerfile)
- [docker/conductor-standalone-deprecation/dockerhub-description.md](docker/conductor-standalone-deprecation/dockerhub-description.md)
- [docker/docker-compose.yaml](docker/docker-compose.yaml)
- [docker/server/Dockerfile](docker/server/Dockerfile)
- [docker/server/bin/startup.sh](docker/server/bin/startup.sh)
- [docker/server/config/config-mysql.properties](docker/server/config/config-mysql.properties)
- [docker/server/config/config-postgres.properties](docker/server/config/config-postgres.properties)
- [docker/server/config/config-redis.properties](docker/server/config/config-redis.properties)
- [docker/server/config/config.properties](docker/server/config/config.properties)
- [docker/ui/Dockerfile](docker/ui/Dockerfile)
- [docker/ui/README.md](docker/ui/README.md)
- [server/src/main/java/com/netflix/conductor/Conductor.java](server/src/main/java/com/netflix/conductor/Conductor.java)

</details>



This document provides an overview of deployment options and operational considerations for Conductor. The platform supports multiple deployment patterns from local development to production environments, with pluggable persistence backends configured at runtime.

**Related pages:**
- [Build System and Dependencies](#11.1) — Explain Gradle configuration, dependency version management, module composition, and build tasks
- [Docker Deployment](#11.2) — Document multi-stage Docker builds, Docker Compose configurations, environment variables, and container orchestration
- [Configuration](#11.3) — Document application.properties, conditional bean configuration, persistence/indexing selection, and Spring Boot integration
- [CI/CD Pipeline](#11.4) — Document GitHub Actions workflows: continuous integration, Maven Central publication, Docker image publishing, and release management

## Deployment Overview

Conductor can be deployed in several ways depending on operational requirements:

| Deployment Method | Use Case | Components |
|-------------------|----------|------------|
| CLI Quickstart | Evaluation, Local Testing | `conductor-cli` (npm) |
| Docker Compose | Local development, testing | Pre-configured stacks with persistence |
| Docker Container | Production / Orchestration | `conductoross/conductor:next` image |
| Source Build | Custom builds | Gradle-based compilation (Java 21) |

The primary distribution is the `conductoross/conductor` Docker image, which bundles the Spring Boot application (port 8080) and the `ui-next` React UI served by nginx (port 5000) into a single container. Persistence backends (Redis, PostgreSQL, MySQL, Cassandra) and indexing engines (Elasticsearch 7, OpenSearch 2/3) are configured through property files selected via the `CONFIG_PROP` environment variable.

Sources: [README.md:33-38](), [README.md:63-68](), [docker/server/Dockerfile:57-85](), [docker/README.md:12-31]()

### Deployment Architecture and Configuration Resolution

**Deployment Component Mapping**

```mermaid
graph TB
    subgraph "Orchestration Layer"
        CLI["conductor-cli<br/>'conductor server start'"]
        DC1["docker-compose.yaml"]
        DC2["docker-compose-postgres.yaml"]
    end
    
    subgraph "conductor:server Container"
        STARTUP["/app/startup.sh<br/>ENTRYPOINT"]
        CONFIG_SELECT{"CONFIG_PROP<br/>env variable"}
        PROPS_REDIS["config-redis.properties<br/>conductor.db.type=redis_standalone"]
        PROPS_PG["config-postgres.properties<br/>conductor.db.type=postgres"]
        JAVA["java -jar conductor-server.jar<br/>com.netflix.conductor.Conductor<br/>:8080"]
        NGINX["nginx<br/>/usr/share/nginx/html<br/>:5000"]
    end
    
    subgraph "Persistence Services"
        REDIS["conductor-redis<br/>redis:6.2.3-alpine<br/>:6379"]
        PG["conductor-postgres<br/>postgres<br/>:5432"]
        ES["conductor-elasticsearch<br/>elasticsearch:7.17.11<br/>:9200"]
    end
    
    subgraph "Build Artifacts"
        GRADLE["./gradlew build<br/>-PindexingBackend=elasticsearch"]
        BOOTJAR["conductor-server-boot.jar<br/>mainClass: com.netflix.conductor.Conductor"]
    end
    
    CLI -->|"Downloads & Runs"| BOOTJAR
    DC1 -->|"CONFIG_PROP=config-redis.properties"| STARTUP
    DC2 -->|"CONFIG_PROP=config-postgres.properties"| STARTUP
    
    STARTUP --> CONFIG_SELECT
    CONFIG_SELECT -->|Redis| PROPS_REDIS
    CONFIG_SELECT -->|Postgres| PROPS_PG
    
    PROPS_REDIS --> JAVA
    PROPS_PG --> JAVA
    STARTUP --> NGINX
    
    JAVA -->|depends_on| REDIS
    JAVA -->|depends_on| PG
    JAVA -->|depends_on| ES
    
    GRADLE --> BOOTJAR
```

This diagram shows how configuration selection flows from deployment tools through environment variables to the Spring Boot application. The `CONFIG_PROP` environment variable selects property files that configure `conductor.db.type` and other Spring properties, which activate different `@ConditionalOnProperty` beans.

Sources: [docker/docker-compose.yaml:4-10](), [docker/server/Dockerfile:70-85](), [docker/README.md:26-32](), [README.md:33-45]()

## Deployment Patterns

### Local Quickstart
For the fastest setup, use the Conductor CLI. This downloads the latest server JAR and runs it locally:

```shell
npm install -g @conductor-oss/conductor-cli
conductor server start
```

Sources: [README.md:33-36]()

### Docker Compose
Pre-configured Docker Compose stacks provide complete environments with persistence and indexing:

| Configuration File | Backend Stack |
|--------------------|---------------|
| `docker-compose.yaml` | Redis + Elasticsearch 7 |
| `docker-compose-postgres.yaml` | Postgres + Elasticsearch 7 |
| `docker-compose-redis-os2.yaml` | Redis + OpenSearch 2.x |

```bash
# Start with default stack
docker compose -f docker/docker-compose.yaml up
```

Sources: [docker/docker-compose.yaml:40-68](), [docker/README.md:47-54]()

### CI/CD Pipeline and Artifacts
Conductor utilizes GitHub Actions for continuous integration and multi-platform distribution.

**Pipeline to Code Association**

```mermaid
graph LR
    subgraph "GitHub Actions"
        CI_YML[".github/workflows/ci.yml"]
        PUB_BUILD[".github/workflows/publish_build.yaml"]
        PUB_MAVEN[".github/workflows/publish.yml"]
    end

    subgraph "Build Tasks"
        GRADLE_BUILD["./gradlew build"]
        GRADLE_PUB["./gradlew publish"]
        PNPM_BUILD["pnpm build<br/>(ui-next)"]
    end

    subgraph "Output Entities"
        DOCKER_IMG["conductoross/conductor:next"]
        MAVEN_ART["Maven Central<br/>Artifacts"]
        S3_JAR["S3: conductor-server-latest.jar"]
    end

    CI_YML --> GRADLE_BUILD
    PUB_BUILD --> PNPM_BUILD
    PNPM_BUILD --> GRADLE_BUILD
    GRADLE_BUILD --> DOCKER_IMG
    PUB_MAVEN --> GRADLE_PUB
    GRADLE_PUB --> MAVEN_ART
```

Sources: [.github/workflows/ci.yml:87-93](), [.github/workflows/publish_build.yaml:57-66](), [.github/workflows/publish.yml:35-40]()

## Operational Considerations

### Resource Management
- **Java 21**: The system requires a Java 21 runtime. CI builds use Zulu JDK 21.
- **Memory**: The UI build requires significant memory (`NODE_OPTIONS=--max-old-space-size=4096`).
- **Disk Space**: CI workflows include steps to free disk space on runners (`/usr/share/dotnet`, `/usr/local/lib/android`), indicating a substantial build footprint.

Sources: [.github/workflows/ci.yml:61-72](), [.github/workflows/publish_build.yaml:62](), [docker/server/Dockerfile:12]()

### Health and Monitoring
- **Healthcheck**: The Docker image includes a health check using `curl` against `http://localhost:8080/health`.
- **Nginx**: Used in the Docker image to serve the `ui-next` static assets and proxy API requests.

Sources: [docker/server/Dockerfile:83](), [docker/server/Dockerfile:78]()

### Persistence Configuration
The `conductor.db.type` property is the primary switch for backend selection. Supported types include `postgres`, `redis_standalone`, `mysql`, and `cassandra`.

Sources: [docker/README.md:26-31](), [docker/server/config/config.properties:10-31]()

---

# Page: Build System and Dependencies

# Build System and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java](ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java)
- [annotations-processor/build.gradle](annotations-processor/build.gradle)
- [build.gradle](build.gradle)
- [common/build.gradle](common/build.gradle)
- [common/src/main/java/org/conductoross/conductor/common/JsonSchemaValidator.java](common/src/main/java/org/conductoross/conductor/common/JsonSchemaValidator.java)
- [common/src/test/java/com/netflix/conductor/common/config/TestObjectMapperConfiguration.java](common/src/test/java/com/netflix/conductor/common/config/TestObjectMapperConfiguration.java)
- [core/build.gradle](core/build.gradle)
- [dependencies.gradle](dependencies.gradle)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [grpc/build.gradle](grpc/build.gradle)
- [mkdocs.yml](mkdocs.yml)
- [redis-api/build.gradle](redis-api/build.gradle)
- [rest/build.gradle](rest/build.gradle)
- [server/build.gradle](server/build.gradle)
- [server/src/main/resources/application.properties](server/src/main/resources/application.properties)
- [settings.gradle](settings.gradle)
- [test-harness/build.gradle](test-harness/build.gradle)

</details>



This document describes Conductor's Gradle-based build system, dependency management strategy, module compilation targets, and build-time configuration mechanisms. It covers how the multi-module project is structured, how dependency versions are centrally managed, how different persistence and indexing backends are selected at build time, and how artifacts are produced.

For information about the module structure and how modules depend on each other, see [System Architecture](). For deployment-specific build configurations like Docker and CI/CD, see [Docker Deployment]() and [CI/CD Pipeline]().

---

## Build Tool and Project Structure

Conductor uses **Gradle 8.14.3** as its build automation tool with a multi-module project structure. The root `build.gradle` file configures common settings for all modules, while individual modules define their specific dependencies and build configurations.

### Root Build Configuration

The root [build.gradle:1-170]() applies several key plugins and configurations to all subprojects:

```mermaid
graph TB
    subgraph "Root Build Configuration"
        RootBuild["build.gradle<br/>(Root)"]
        Plugins["Gradle Plugins"]
        AllProjects["allprojects { }"]
        SubProjects["subprojects { }"]
    end
    
    subgraph "Applied Plugins"
        SpringBoot["org.springframework.boot<br/>Version 3.3.5"]
        DepMgmt["io.spring.dependency-management<br/>Version 1.1.7"]
        Spotless["com.diffplug.spotless<br/>Version 6.25.0"]
        JavaPlugin["java-library"]
        MavenPublish["maven-publish"]
        Signing["signing"]
    end
    
    subgraph "Global Settings"
        Java21["Java Toolchain 21<br/>sourceCompatibility<br/>targetCompatibility"]
        GroupId["group = 'org.conductoross'"]
        Repos["repositories { mavenCentral() }"]
    end
    
    RootBuild --> Plugins
    RootBuild --> AllProjects
    RootBuild --> SubProjects
    
    Plugins --> SpringBoot
    Plugins --> DepMgmt
    Plugins --> Spotless
    Plugins --> JavaPlugin
    Plugins --> MavenPublish
    Plugins --> Signing
    
    AllProjects --> Java21
    AllProjects --> GroupId
    AllProjects --> Repos
```

**Sources:** [build.gradle:16-55](), [gradle/wrapper/gradle-wrapper.properties:3-3]()

### Key Build Properties

| Property | Value | Purpose |
|----------|-------|---------|
| `group` | `org.conductoross` | Maven group ID for all artifacts [build.gradle:55-55]() |
| `java.toolchain.languageVersion` | `21` | JDK version used for compilation [build.gradle:48-48]() |
| `sourceCompatibility` | `VERSION_21` | Java source compatibility level [build.gradle:52-52]() |
| `targetCompatibility` | `VERSION_21` | Java bytecode target level [build.gradle:53-53]() |
| `tomcat.version` | `10.1.54` | Embedded Tomcat version override [build.gradle:30-30]() |

The root build also applies external Gradle scripts that centralize configuration:
- [dependencies.gradle:1-100]() - Centralized version property definitions.
- `springboot-bom-overrides.gradle` - Spring Boot BOM version overrides [build.gradle:37-37]().

**Sources:** [build.gradle:36-38](), [build.gradle:40-55]()

---

## Dependency Version Management

Conductor uses a centralized dependency version management strategy. All version numbers are defined as extension properties in `dependencies.gradle`, which are then referenced throughout module-specific build files.

### Major Dependency Versions

| Dependency | Version Variable | Version | Module Usage |
|------------|------------------|---------|--------------|
| Spring Boot | Plugin | `3.3.5` | All modules (BOM) [build.gradle:24-24]() |
| Guava | `revGuava` | `33.2.1-jre` | core, persistence modules [dependencies.gradle:31-31]() |
| gRPC | `revGrpc` | `1.73.0` | grpc, grpc-client, grpc-server [dependencies.gradle:30-30]() |
| PostgreSQL Driver | `revPostgres` | `42.7.2` | postgres-persistence, server [dependencies.gradle:34-34]() |
| Redis Jedis | `revJedis` | `6.0.0` | redis-persistence, server [dependencies.gradle:58-58]() |
| Protocol Buffers | `revProtoBuf` | `3.25.5` | common, grpc modules [dependencies.gradle:47-47]() |
| GraalVM | `revGraalVM` | `25.0.2` | core (Polyglot) [dependencies.gradle:54-54]() |
| Micrometer | `revMicrometer` | `1.14.6` | server, core [dependencies.gradle:79-79]() |
| Testcontainers | `revTestContainer` | `1.21.4` | Test modules [dependencies.gradle:75-75]() |
| Spock Framework | `revSpock` | `2.4-M4-groovy-4.0` | Test harness [dependencies.gradle:73-73]() |

**Sources:** [dependencies.gradle:17-100]()

### Security and Compatibility Constraints

The build system enforces strict resolution strategies to address CVEs and maintain runtime compatibility:
- **Jackson Alignment**: Forces all `com.fasterxml.jackson.*` modules to version `2.17.0` to avoid `ClassNotFoundException` [build.gradle:64-68]().
- **LZ4 Capability Resolution**: Forces Gradle to prefer the canonical `org.lz4` artifact to resolve capability conflicts between `at.yawk.lz4` and `org.lz4` [build.gradle:78-87]().
- **Pinned Dependencies**: `jettison` is strictly pinned to `1.5.4` [build.gradle:124-128](), and `protobuf-java` is pinned to `3.x` to avoid GraalVM polyglot conflicts [dependencies.gradle:42-47]().

**Sources:** [build.gradle:57-89](), [build.gradle:122-128](), [dependencies.gradle:42-54]()

---

## Backend Selection Mechanism

Conductor supports multiple persistence and indexing backends. The build system uses a **build-time selection mechanism** via Gradle properties to choose which indexing backend to include in the final server artifact.

### Indexing Backend Selection

The `indexingBackend` Gradle property in [server/build.gradle:51-64]() determines the specific module included. This prevents classpath conflicts between different versions of Lucene used by Elasticsearch and OpenSearch.

```mermaid
graph TB
    BuildTime["Build-Time Decision Point"]
    Property["Gradle Property:<br/>-PindexingBackend=VALUE"]
    
    ES7Default["Default: 'elasticsearch'"]
    ES8Value["Value: 'es8'"]
    OSValue["Value: 'os'"]
    OS3Value["Value: 'os3'"]
    
    ES7Module["conductor-es7-persistence"]
    ES8Module["conductor-es8-persistence"]
    OSModule["conductor-os-persistence"]
    OS3Module["conductor-os-persistence-v3"]
    
    ServerJar["conductor-server-boot.jar"]
    
    BuildTime --> Property
    Property --> ES7Default --> ES7Module
    Property --> ES8Value --> ES8Module
    Property --> OSValue --> OSModule
    Property --> OS3Value --> OS3Module
    
    ES7Module --> ServerJar
    ES8Module --> ServerJar
    OSModule --> ServerJar
    OS3Module --> ServerJar
```

**Sources:** [server/build.gradle:51-64]()

---

## Module-Specific Build Configurations

### Core Module Dependencies

The `conductor-core` module includes the orchestration engine and critical dependencies for expression evaluation and polyglot execution.

[core/build.gradle:15-84]():
- **GraalVM Polyglot**: Used for executing JavaScript and Python. All artifacts (`polyglot`, `js`, `js-scriptengine`, `python`, `graal-sdk`, `truffle-runtime`) are pinned to the same version (`revGraalVM`) to prevent Truffle version mismatches [core/build.gradle:50-58]().
- **Caffeine**: High-performance caching for workflow definitions [core/build.gradle:41-41]().
- **RxJava**: Used for internal event streaming and task management [core/build.gradle:37-37]().

**Sources:** [core/build.gradle:15-84](), [dependencies.gradle:49-54]()

### Server Module Assembly

The `conductor-server` module acts as the **assembly point**, bringing together the engine, API, and pluggable backends.

```mermaid
graph TB
    subgraph "conductor-server Assembly"
        Server["com.netflix.conductor.Conductor"]
    end
    
    subgraph "API & Core"
        Rest["conductor-rest"]
        GrpcSrv["conductor-grpc-server"]
        Core["conductor-core"]
        AI["conductor-ai"]
        Agents["conductor-agentspan"]
    end
    
    subgraph "Persistence"
        Redis["conductor-redis-persistence"]
        PG["conductor-postgres-persistence"]
        SQLite["conductor-sqlite-persistence"]
        Cassandra["conductor-cassandra-persistence"]
    end
    
    subgraph "Events"
        AMQP["conductor-amqp"]
        Kafka["conductor-kafka-event-queue"]
        NATS["conductor-nats"]
    end
    
    Server --> Rest
    Server --> GrpcSrv
    Server --> Core
    Server --> AI
    Server --> Agents
    Server --> Redis
    Server --> PG
    Server --> SQLite
    Server --> Cassandra
    Server --> AMQP
    Server --> Kafka
    Server --> NATS
```

**Sources:** [server/build.gradle:18-87](), [server/build.gradle:121-121]()

---

## Build Tasks and Artifacts

### Artifact Types

| Artifact | Task | Description |
|----------|------|-------------|
| **Executable JAR** | `bootJar` | The Spring Boot fat JAR for the server [server/build.gradle:120-127]() |
| **Library JAR** | `jar` | Standard JARs for modules like `conductor-server` [server/build.gradle:116-118]() |
| **Generated Protos** | `generateProto` | Compiles `.proto` files into Java/gRPC stubs [grpc/build.gradle:61-77]() |
| **Example JAR** | `exampleJar` | JAR containing examples for the annotation processor [annotations-processor/build.gradle:19-22]() |

### Protocol Buffer Generation

The `conductor-common` module defines a `protogen` task that uses the `ProtoGenTask` class to generate `.proto` files and Java gRPC stubs from annotated POJOs.

[common/build.gradle:45-58]():
```gradle
task protogen(dependsOn: jar, type: JavaExec) {
    classpath configurations.annotationsProcessorCodegen
    mainClass = "com.netflix.conductor.annotationsprocessor.protogen.ProtoGenTask"
    args(
            "conductor.proto",
            "com.netflix.conductor.proto",
            "github.com/netflix/conductor/client/gogrpc/conductor/model",
            "${rootDir}/grpc/src/main/proto",
            "${rootDir}/grpc/src/main/java/com/netflix/conductor/grpc",
            "com.netflix.conductor.grpc",
            jar.archivePath,
            "com.netflix.conductor.common",
    )
}
```

The `conductor-grpc` module uses the `protobuf-gradle-plugin` and pins `protoc` to version `3.25.5` to match the `protobuf-java` runtime [grpc/build.gradle:45-77]().

**Sources:** [common/build.gradle:45-58](), [grpc/build.gradle:45-77]()

---

## Test Harness and Integration Testing

The `conductor-test-harness` module provides a comprehensive suite for end-to-end testing against an embedded server.

### Specialized Test Tasks

| Task | Description |
|------|-------------|
| `test` | Standard tests, excluding `agentspan-live-e2e` and `file-storage-integration` [test-harness/build.gradle:81-85](), [test-harness/build.gradle:111-115](). |
| `agentspanDeterministicE2E` | Runs AgentSpan E2E tests without external LLM providers [test-harness/build.gradle:87-96](). |
| `agentspanRealE2E` | Runs AgentSpan E2E tests against live LLM providers [test-harness/build.gradle:98-107](). |
| `fileStorageIntegrationTest` | Tests for S3/Azure/GCS backends (requires Docker) [test-harness/build.gradle:117-126](). |

### Functional Test Dependency Management

Functional tests require a "stripped" version of `conductor-client` to avoid classpath conflicts where the client's fat JAR shadows local `conductor-common` classes.

[test-harness/build.gradle:154-162]():
The build system resolves `conductor-client:5.0.1` in isolation and removes the conflicting `com/netflix/conductor/common/**` classes before including it in the test classpath.

**Sources:** [test-harness/build.gradle:81-126](), [test-harness/build.gradle:142-162]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/publish-next.yaml](.github/workflows/publish-next.yaml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/cohere/CohereChatModel.java](ai/src/main/java/org/conductoross/conductor/ai/providers/cohere/CohereChatModel.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/cohere/api/CohereApi.java](ai/src/main/java/org/conductoross/conductor/ai/providers/cohere/api/CohereApi.java)
- [ai/src/test/java/org/conductoross/conductor/ai/providers/cohere/CohereAITest.java](ai/src/test/java/org/conductoross/conductor/ai/providers/cohere/CohereAITest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/providers/cohere/CohereChatModelMediaTest.java](ai/src/test/java/org/conductoross/conductor/ai/providers/cohere/CohereChatModelMediaTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/vectordb/SqliteVectorDBAutoConfigurationTest.java](ai/src/test/java/org/conductoross/conductor/ai/vectordb/SqliteVectorDBAutoConfigurationTest.java)
- [ai/src/test/resources/a2a/durable-demo/README.md](ai/src/test/resources/a2a/durable-demo/README.md)
- [ai/src/test/resources/a2a/durable-demo/run-durable-demo.sh](ai/src/test/resources/a2a/durable-demo/run-durable-demo.sh)
- [ai/src/test/resources/a2a/interop-demo/run-interop-demo.sh](ai/src/test/resources/a2a/interop-demo/run-interop-demo.sh)
- [ai/src/test/resources/media/melon7391.png](ai/src/test/resources/media/melon7391.png)
- [build_ui.sh](build_ui.sh)
- [build_ui_next.sh](build_ui_next.sh)
- [docker/README.md](docker/README.md)
- [docker/docker-compose-mysql.yaml](docker/docker-compose-mysql.yaml)
- [docker/docker-compose-postgres-e2e.yaml](docker/docker-compose-postgres-e2e.yaml)
- [docker/docker-compose-postgres-es7.yaml](docker/docker-compose-postgres-es7.yaml)
- [docker/docker-compose-postgres.yaml](docker/docker-compose-postgres.yaml)
- [docker/docker-compose-redis-os.yaml](docker/docker-compose-redis-os.yaml)
- [docker/docker-compose-redis-os2.yaml](docker/docker-compose-redis-os2.yaml)
- [docker/docker-compose-redis-os3.yaml](docker/docker-compose-redis-os3.yaml)
- [docker/docker-compose.yaml](docker/docker-compose.yaml)
- [docker/server/Dockerfile](docker/server/Dockerfile)
- [docker/server/Dockerfile.next](docker/server/Dockerfile.next)
- [docker/server/bin/startup.sh](docker/server/bin/startup.sh)
- [docker/server/config/config-mysql.properties](docker/server/config/config-mysql.properties)
- [docker/server/config/config-postgres.properties](docker/server/config/config-postgres.properties)
- [docker/server/config/config-redis.properties](docker/server/config/config-redis.properties)
- [docker/server/config/config.properties](docker/server/config/config.properties)
- [docker/server/libs/.gitignore](docker/server/libs/.gitignore)
- [docker/ui/Dockerfile](docker/ui/Dockerfile)
- [docker/ui/README.md](docker/ui/README.md)
- [e2e/src/test/java/io/conductor/e2e/task/LLMChatCompleteTests.java](e2e/src/test/java/io/conductor/e2e/task/LLMChatCompleteTests.java)
- [e2e/src/test/resources/assets/melon7391.png](e2e/src/test/resources/assets/melon7391.png)
- [postgres-persistence/src/main/java/com/netflix/conductor/postgres/util/PostgresQueueListener.java](postgres-persistence/src/main/java/com/netflix/conductor/postgres/util/PostgresQueueListener.java)
- [postgres-persistence/src/main/java/com/netflix/conductor/postgres/util/QueueStats.java](postgres-persistence/src/main/java/com/netflix/conductor/postgres/util/QueueStats.java)
- [postgres-persistence/src/main/resources/db/migration_postgres_notify/V10.1__notify.sql](postgres-persistence/src/main/resources/db/migration_postgres_notify/V10.1__notify.sql)
- [postgres-persistence/src/test/java/com/netflix/conductor/postgres/util/PostgresQueueListenerTest.java](postgres-persistence/src/test/java/com/netflix/conductor/postgres/util/PostgresQueueListenerTest.java)
- [server/src/main/java/com/netflix/conductor/Conductor.java](server/src/main/java/com/netflix/conductor/Conductor.java)

</details>



This document describes the Docker-based deployment architecture for Conductor, including the multi-stage build process, available Docker Compose configurations, and runtime configuration strategies.

## Overview

Conductor provides a containerized environment that bundles the server application (Java Spring Boot) and the next-generation UI (ui-next) into a single image. The deployment supports multiple persistence backends and indexing options, configurable at runtime via property files and environment variables.

The deployment strategy utilizes:
- **Multi-stage Dockerfile**: Optimizes image size by separating build-time dependencies from the runtime environment.
- **Docker Compose**: Orchestrates the server with dependencies like Redis, PostgreSQL, MySQL, Elasticsearch, and OpenSearch.
- **Dynamic Configuration**: Backend selection is managed via the `conductor.db.type` and `conductor.indexing.type` properties.

**Sources:** [docker/README.md:1-40](), [docker/server/Dockerfile:1-87](), [README.md:63-68]()

## Docker Image Architecture

### Multi-Stage Build Process

The Conductor server image is built using three distinct stages to ensure that build tools (Gradle, Node.js/pnpm) are not included in the final production image.

```mermaid
graph TB
    subgraph BuilderStage["Stage 0: Builder (Java 21)"]
        B_SRC["Source Code<br/>/conductor"]
        B_GRADLE["./gradlew build<br/>-PindexingBackend"]
        B_JAR["conductor-server-boot.jar<br/>/server/build/libs"]
    end
    
    subgraph UIBuilderStage["Stage 1: UI Builder (Node LTS)"]
        U_SRC["UI Source<br/>/conductor/ui-next"]
        U_PNPM["pnpm install<br/>pnpm build"]
        U_ASSETS["React Build Output<br/>/conductor/ui-next/dist"]
    end
    
    subgraph FinalStage["Stage 2: Final Image (Debian)"]
        F_RUNTIME["JRE 21 + Nginx"]
        F_LIBS["/app/libs/conductor-server.jar"]
        F_UI["/usr/share/nginx/html"]
        F_NGINX["/etc/nginx/conf.d/default.conf"]
        F_START["/app/startup.sh"]
    end
    
    B_SRC --> B_GRADLE
    B_GRADLE --> B_JAR
    
    U_SRC --> U_PNPM
    U_PNPM --> U_ASSETS
    
    B_JAR -.copy.-> F_LIBS
    U_ASSETS -.copy.-> F_UI
    F_START --> F_RUNTIME
```

**Sources:** [docker/server/Dockerfile:9-87]()

### Build Stage Details

1.  **Builder Stage**: Uses `azul/zulu-openjdk-debian:21`. It supports a `PREBUILT` argument to skip the Gradle build if artifacts are already provided in `docker/server/libs/`. Otherwise, it executes `./gradlew build` while excluding tests and spotless checks to speed up the process [docker/server/Dockerfile:12-31]().
2.  **UI Builder Stage**: Uses `node:lts`. It enables `corepack` to use `pnpm`. It builds the `ui-next` application, which provides the modern workflow orchestration interface [docker/server/Dockerfile:37-53]().
3.  **Final Stage**: Uses `debian:stable-slim`. It installs `openjdk-21-jre-headless` and `nginx`. The Java application is placed in `/app/libs/conductor-server.jar`, and UI assets are served from `/usr/share/nginx/html` [docker/server/Dockerfile:57-82]().

### Build Arguments

| Argument | Description | Default |
| :--- | :--- | :--- |
| `PREBUILT` | If `true`, skips compilation and uses existing JARs. | `false` |
| `INDEXING_BACKEND` | Build-time selection for indexing (e.g., `elasticsearch`, `opensearch`). | `elasticsearch` |
| `YARN_OPTS` | Additional flags for package managers (historically yarn, now applied to pnpm via args). | None |

**Sources:** [docker/server/Dockerfile:14-15](), [docker/server/Dockerfile:39-40](), [docker/README.md:76-79]()

## Docker Compose Configurations

Conductor provides several Compose files to facilitate local development and testing with different infrastructure stacks.

### Stack Variants

| File | Primary DB | Indexing | Purpose |
| :--- | :--- | :--- | :--- |
| `docker-compose.yaml` | Redis 6.2 | ES 7.17 | Default stack (Standalone Redis) |
| `docker-compose-postgres.yaml` | Postgres 16 | Postgres | Full Postgres-based persistence |
| `docker-compose-mysql.yaml` | MySQL | ES 7.17 | MySQL storage with Redis queues |
| `docker-compose-redis-os2.yaml` | Redis 6.2 | OpenSearch 2 | Redis storage with OpenSearch 2.x |
| `docker-compose-redis-os3.yaml` | Redis 6.2 | OpenSearch 3 | Redis storage with OpenSearch 3.x |

**Sources:** [docker/README.md:47-55](), [docker/docker-compose.yaml:1-41](), [docker/docker-compose-postgres.yaml:1-66]()

### Container Networking and Links

The Conductor server container uses `links` to alias dependency containers, allowing configuration properties to remain consistent across different environments.

```mermaid
graph LR
    subgraph "Internal Docker Network"
        SVR["conductor-server<br/>(Service)"]
        RS["conductor-redis<br/>(Alias: rs)"]
        ES["conductor-elasticsearch<br/>(Alias: es)"]
        PG["conductor-postgres<br/>(Alias: postgresdb)"]
    end
    
    SVR -- "port 6379" --> RS
    SVR -- "port 9200" --> ES
    SVR -- "port 5432" --> PG
    
    USER["Host User"] -- "port 8000 (API) / 8127 (UI)" --> SVR
```

**Sources:** [docker/docker-compose.yaml:19-28](), [docker/docker-compose-postgres.yaml:22-30]()

## Runtime Configuration

### Startup Script (`startup.sh`)

The container's entrypoint is `/app/startup.sh`. This script performs the following:
1.  Starts **Nginx** in the background to serve the UI assets [docker/server/bin/startup.sh:21]().
2.  Determines the configuration file based on the `CONFIG_PROP` environment variable. If not set, it defaults to a built-in configuration (typically using SQLite) [docker/server/bin/startup.sh:27-34]().
3.  Launches the Java application using `java ${JAVA_OPTS} -DCONDUCTOR_CONFIG_FILE=/app/config/$CONFIG_PROP -jar conductor-server.jar` [docker/server/bin/startup.sh:33]().

### Environment Variables

| Variable | Usage |
| :--- | :--- |
| `CONFIG_PROP` | The name of the properties file in `/app/config/` to use. |
| `JAVA_OPTS` | JVM parameters (e.g., `-Xmx2g`, `-Dpolyglot.engine.WarnInterpreterOnly=false`). |
| `conductor.db.type` | Defines the persistence backend (`postgres`, `redis_standalone`, `mysql`, `cassandra`). |
| `conductor.indexing.type` | Defines the indexing backend (`elasticsearch`, `postgres`, `opensearch`). |
| `ANTHROPIC_API_KEY` | Forwarded for AI/LLM task support in specific compose stacks. |

**Sources:** [docker/server/bin/startup.sh:25-34](), [docker/README.md:26-31](), [docker/docker-compose-postgres.yaml:9-11](), [server/src/main/java/com/netflix/conductor/Conductor.java:109-113]()

## Persistence Configuration Examples

### Redis Standalone
Configured via `config-redis.properties`. It sets `conductor.db.type=redis_standalone` and `conductor.queue.type=redis_standalone`. It also enables a Redis-based lock for workflow execution [docker/server/config/config-redis.properties:3-13]().

### MySQL with Redis Queues
Configured via `config-mysql.properties`. This hybrid setup uses MySQL for state storage (`conductor.db.type=mysql`) but relies on Redis for high-performance queuing (`conductor.queue.type=redis_standalone`) [docker/server/config/config-mysql.properties:2-11]().

### PostgreSQL
Configured via `config-postgres.properties`. It can be used for both primary storage and indexing by setting `conductor.indexing.type=postgres`. This removes the requirement for an external Elasticsearch cluster [docker/server/config/config.properties:26-34]().

**Sources:** [docker/server/config/config-mysql.properties:1-23](), [docker/server/config/config.properties:22-43]()

## Health and Monitoring

### Container Health Checks
The server container includes a health check that polls the `/health` endpoint every 60 seconds. Docker Compose uses this to determine when the server is ready to accept traffic [docker/server/Dockerfile:83](), [docker/docker-compose.yaml:21-25]().

### Metrics
Prometheus metrics are typically enabled in the Docker configurations via `conductor.metrics-prometheus.enabled=true`, exposing the `/prometheus` endpoint for scraping via Spring Boot's actuator [docker/server/config/config-mysql.properties:25-26]().

**Sources:** [docker/docker-compose.yaml:21-25](), [docker/server/config/config-mysql.properties:24-26]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java](ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java)
- [azureblob-storage/README.md](azureblob-storage/README.md)
- [azureblob-storage/build.gradle](azureblob-storage/build.gradle)
- [build.gradle](build.gradle)
- [common/build.gradle](common/build.gradle)
- [common/src/main/java/org/conductoross/conductor/common/JsonSchemaValidator.java](common/src/main/java/org/conductoross/conductor/common/JsonSchemaValidator.java)
- [common/src/test/java/com/netflix/conductor/common/config/TestObjectMapperConfiguration.java](common/src/test/java/com/netflix/conductor/common/config/TestObjectMapperConfiguration.java)
- [core/build.gradle](core/build.gradle)
- [dependencies.gradle](dependencies.gradle)
- [docker/server/config/config-redis-os.properties](docker/server/config/config-redis-os.properties)
- [docs/devguide/running/deploy.md](docs/devguide/running/deploy.md)
- [grpc/build.gradle](grpc/build.gradle)
- [mkdocs.yml](mkdocs.yml)
- [redis-api/build.gradle](redis-api/build.gradle)
- [redis-configuration/README.md](redis-configuration/README.md)
- [redis-configuration/src/test/java/com/netflix/conductor/redis/config/RedisSentinelConfigurationTest.java](redis-configuration/src/test/java/com/netflix/conductor/redis/config/RedisSentinelConfigurationTest.java)
- [redis-lock/build.gradle](redis-lock/build.gradle)
- [redis-lock/src/main/java/com/netflix/conductor/redislock/config/RedisHealthIndicator.java](redis-lock/src/main/java/com/netflix/conductor/redislock/config/RedisHealthIndicator.java)
- [redis-lock/src/main/java/com/netflix/conductor/redislock/config/RedisLockConfiguration.java](redis-lock/src/main/java/com/netflix/conductor/redislock/config/RedisLockConfiguration.java)
- [redis-lock/src/main/java/com/netflix/conductor/redislock/config/RedisLockProperties.java](redis-lock/src/main/java/com/netflix/conductor/redislock/config/RedisLockProperties.java)
- [redis-lock/src/main/resources/META-INF/additional-spring-configuration-metadata.json](redis-lock/src/main/resources/META-INF/additional-spring-configuration-metadata.json)
- [redis-lock/src/test/java/com/netflix/conductor/redis/lock/RedisLockTest.java](redis-lock/src/test/java/com/netflix/conductor/redis/lock/RedisLockTest.java)
- [redis-lock/src/test/java/com/netflix/conductor/redislock/config/RedisHealthIndicatorTest.java](redis-lock/src/test/java/com/netflix/conductor/redislock/config/RedisHealthIndicatorTest.java)
- [rest/build.gradle](rest/build.gradle)
- [server/build.gradle](server/build.gradle)
- [server/src/main/resources/META-INF/additional-spring-configuration-metadata.json](server/src/main/resources/META-INF/additional-spring-configuration-metadata.json)
- [server/src/main/resources/application.properties](server/src/main/resources/application.properties)
- [settings.gradle](settings.gradle)
- [test-harness/build.gradle](test-harness/build.gradle)

</details>



## Purpose and Scope

This document describes Conductor's application configuration system, including property files, Spring Boot integration, conditional bean wiring, and backend selection mechanisms. It covers how to configure databases, indexing backends, queues, metrics exporters, and other runtime behaviors.

For information about the build system and Gradle module composition, see [Module Structure and Dependencies](#2.1). For Docker-specific deployment configuration, see [Docker Deployment](#11.2).

---

## Configuration Loading Mechanism

Conductor is built on Spring Boot 3.3.5 [build.gradle:24](). It uses a hierarchical configuration system with support for external property files and environment-based overrides.

### Spring Boot Integration and Build Metadata

The application is packaged as a Spring Boot executable JAR with the main class `com.netflix.conductor.Conductor` [server/build.gradle:121](). During the build process, the `bootBuildInfo` task generates metadata about the build version and title, which is included in the final artifact [server/build.gradle:139-143]().

### Dependency Management and Versioning

Conductor uses a centralized dependency management strategy defined in `dependencies.gradle`. This file acts as a Single Source of Truth for versions of external libraries like Spring AI, Redis clients, and database drivers [dependencies.gradle:17-100]().

Title: Configuration and Dependency Resolution
```mermaid
graph TD
    subgraph "Build Entity Space"
        B_ROOT["build.gradle (root)"]
        B_DEP["dependencies.gradle"]
        B_SRV["server/build.gradle"]
    end

    subgraph "Code Entity Space"
        C_MAIN["com.netflix.conductor.Conductor"]
        C_PROPS["application.properties"]
    end

    B_ROOT -- "apply from" --> B_DEP
    B_SRV -- "implementation" --> C_MAIN
    C_MAIN -- "loads" --> C_PROPS
    B_DEP -- "defines revSpringDoc" --> B_SRV
    B_DEP -- "defines revJedis" --> B_SRV
```

**Sources**: [build.gradle:1-25](), [dependencies.gradle:17-100](), [server/build.gradle:120-143]()

---

## Core Application Properties

### Database and Persistence Configuration

The `conductor.db.type` property selects the primary persistence implementation. This is typically configured in `application.properties`.

| Property Value | Implementation | Description |
|----------------|----------------|-------------|
| `redis` | Redis | Standard Redis persistence. |
| `postgres` | PostgreSQL | SQL persistence with Flyway support [server/build.gradle:98](). |
| `mysql` | MySQL | SQL persistence for MySQL. |
| `cassandra` | Cassandra | High-scale NoSQL persistence. |
| `sqlite` | SQLite | Embedded database for lightweight deployments [server/src/main/resources/application.properties:17](). |

**SQLite Configuration (Default)**:
By default, Conductor is configured to use SQLite for database, queue, and indexing [server/src/main/resources/application.properties:16-19]().
- `spring.datasource.url`: `jdbc:sqlite:c123.db?busy_timeout=15000&journal_mode=WAL` [server/src/main/resources/application.properties:16]().
- `conductor.db.type`: `sqlite` [server/src/main/resources/application.properties:17]().

**Redis Configuration**:
Redis persistence is managed through properties defining hosts and namespaces.
- `conductor.redis.workflowNamespacePrefix`: Namespace for workflow keys [server/src/main/resources/application.properties:47]().
- `conductor.redis.hosts`: Semicolon-separated list of `host:port:rack` [server/src/main/resources/application.properties:43]().

**Sources**: [server/src/main/resources/application.properties:14-66](), [server/build.gradle:42-49]()

---

### Indexing Backend Selection

Conductor supports multiple indexing backends (Elasticsearch and OpenSearch). The selection is performed at **build-time** via the `indexingBackend` project property to avoid classpath conflicts between different Lucene versions [server/build.gradle:50-51]().

Title: Build-Time Indexing Backend Selection
```mermaid
graph TD
    subgraph "Gradle Build Logic"
        P_IDX["project.findProperty('indexingBackend')"]
        COND{"Switch Backend"}
    end

    subgraph "Modules"
        M_ES7["conductor-es7-persistence"]
        M_ES8["conductor-es8-persistence"]
        M_OS2["conductor-os-persistence-v2"]
        M_OS3["conductor-os-persistence-v3"]
    end

    P_IDX --> COND
    COND -- "elasticsearch8/es8" --> M_ES8
    COND -- "opensearch3/os3" --> M_OS3
    COND -- "default/es7" --> M_ES7
```

- **Elasticsearch**: Supports versions 7 and 8 [server/build.gradle:58-61]().
- **OpenSearch**: Supports versions 2 and 3 [server/build.gradle:53-57]().

**Sources**: [server/build.gradle:50-64](), [server/src/main/resources/application.properties:67-76]()

---

## Distributed Locking and Concurrency

Conductor uses distributed locking to ensure workflow execution consistency across multiple server nodes.

### Redis Lock Configuration
The `conductor-redis-lock` module provides locking capabilities using Redisson. Configuration is managed via `RedisLockProperties` [redis-lock/src/main/java/com/netflix/conductor/redislock/config/RedisLockProperties.java:17-18]().

| Property | Default | Description |
|----------|---------|-------------|
| `conductor.redis-lock.serverType` | `SINGLE` | Options: `SINGLE`, `CLUSTER`, `SENTINEL` [redis-lock/src/main/java/com/netflix/conductor/redislock/config/RedisLockProperties.java:168-172](). |
| `conductor.redis-lock.serverAddress` | `redis://127.0.0.1:6379` | Address of the Redis server [redis-lock/src/main/java/com/netflix/conductor/redislock/config/RedisLockProperties.java:24](). |
| `conductor.redis-lock.namespace` | `""` | Namespace prefix for lock keys [redis-lock/src/main/java/com/netflix/conductor/redislock/config/RedisLockProperties.java:36](). |
| `conductor.redis-lock.ignoreLockingExceptions` | `false` | If true, continues execution even if locking fails [redis-lock/src/main/java/com/netflix/conductor/redislock/config/RedisLockProperties.java:57](). |

**Sources**: [redis-lock/src/main/java/com/netflix/conductor/redislock/config/RedisLockProperties.java:17-173](), [server/build.gradle:65-66]()

---

## AI and LLM Integration

The AI module is activated when `conductor.integrations.ai.enabled=true` [server/build.gradle:22-25](). It leverages Spring AI [dependencies.gradle:91]() and provides specialized helpers for interacting with Large Language Models.

### LLMHelper and Task Execution
`LLMHelper` is the core utility class that orchestrates calls to LLM providers like OpenAI or Anthropic. It handles:
- **Chat Completion**: `chatComplete()` function for text generation [ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java:111-142]().
- **Image Generation**: `generateImage()` function for visual content [ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java:143-165]().
- **Token Logging**: Tracks usage via `TokenUsageLog` and reports it back to the system [ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java:129-141]().

**Sources**: [ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java:86-165](), [server/build.gradle:22-25]()

---

## Metrics and Monitoring

Conductor integrates with Micrometer to export system metrics to various backends. The Prometheus exporter is enabled by default [server/src/main/resources/application.properties:167]().

| Property | Default | Description |
|----------|---------|-------------|
| `conductor.metrics-prometheus.enabled` | `true` | Enables the Prometheus registry [server/src/main/resources/application.properties:167](). |
| `management.endpoints.web.exposure.include` | `health,info,prometheus` | Exposes Actuator endpoints [server/src/main/resources/application.properties:168](). |
| `management.endpoint.health.show-details` | `always` | Provides detailed health check info [server/src/main/resources/application.properties:170](). |

Supported registries include CloudWatch, Azure Monitor, and Prometheus [server/build.gradle:82-84]().

**Sources**: [server/src/main/resources/application.properties:166-174](), [server/build.gradle:82-84]()

---

## Scheduler Configuration

The scheduler subsystem allows for time-based workflow triggers. It is enabled via `conductor.scheduler.enabled=true` [server/src/main/resources/application.properties:27]().

The scheduler requires its own persistence backend, which is typically matched to the main database type [server/build.gradle:73-79]().
- **Persistence Modules**: `conductor-scheduler-redis-persistence`, `conductor-scheduler-postgres-persistence`, etc. [settings.gradle:84-89]().

**Sources**: [server/src/main/resources/application.properties:27](), [server/build.gradle:73-80](), [settings.gradle:84-89]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/deprecate-standalone.yml](.github/workflows/deprecate-standalone.yml)
- [.github/workflows/generate_gh_pages.yml](.github/workflows/generate_gh_pages.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/publish_build.yaml](.github/workflows/publish_build.yaml)
- [.github/workflows/publish_s3.yaml](.github/workflows/publish_s3.yaml)
- [.github/workflows/release_draft.yml](.github/workflows/release_draft.yml)
- [.github/workflows/ui-next-ci.yml](.github/workflows/ui-next-ci.yml)
- [.github/workflows/ui-next-integration-ci.yml](.github/workflows/ui-next-integration-ci.yml)
- [conductor-clients/README.md](conductor-clients/README.md)
- [deploy.gradle](deploy.gradle)
- [docker/conductor-standalone-deprecation/Dockerfile](docker/conductor-standalone-deprecation/Dockerfile)
- [docker/conductor-standalone-deprecation/dockerhub-description.md](docker/conductor-standalone-deprecation/dockerhub-description.md)

</details>



This document describes Conductor's continuous integration and deployment pipeline implemented using GitHub Actions. It covers automated build, test, and publishing workflows that ensure code quality and deliver artifacts to distribution channels, including Maven Central, Docker Hub, and S3.

---

## Overview

Conductor's CI/CD pipeline is implemented entirely through GitHub Actions workflows located in [.github/workflows/](), providing automated validation, testing, artifact publishing, and documentation deployment. The pipeline supports:

- Automated builds for every push and pull request with multi-database test matrices.
- Publishing to Maven Central for library modules.
- Docker image creation and publication for the Conductor Server.
- Aggregated test reporting and coverage analysis.
- Documentation site deployment via GitHub Pages.

---

## CI Workflow Architecture

The main CI workflow is defined in [.github/workflows/ci.yml:1-191]() and consists of change detection, building, and parallelized testing.

```mermaid
flowchart TB
    subgraph "Trigger Events"
        PUSH["Push to main"]
        PR["Pull Request"]
        DISPATCH["workflow_dispatch"]
        SCHEDULE["Schedule (Nightly)"]
    end
    
    subgraph "CI Pipeline Jobs"
        DETECT["detect-changes<br/>(paths-filter)"]
        
        subgraph "build Job"
            JAVA1["Setup Zulu JDK 21"]
            BUILD["./gradlew build<br/>-x test"]
            JACOCO["Jacoco Aggregated Report"]
        end
        
        subgraph "unit-test Job"
            TEST_LOGIC{"Persistence<br/>Changed?"}
            FULL_TEST["./gradlew test"]
            LITE_TEST["./gradlew test<br/>-x *persistence:test"]
        end

        subgraph "test-harness Job"
            HARNESS["./gradlew :conductor-test-harness:test"]
        end
    end
    
    subgraph "Outputs"
        TESTREPORT["JUnit Test Reports"]
        COVERAGE["Jacoco Coverage"]
        ARTIFACTS["Build Artifacts"]
    end
    
    PUSH --> DETECT
    PR --> DETECT
    
    DETECT --> build
    DETECT --> unit-test
    unit-test --> TEST_LOGIC
    TEST_LOGIC -- "Yes / Nightly" --> FULL_TEST
    TEST_LOGIC -- "No" --> LITE_TEST
    
    build --> JACOCO
    JACOCO --> COVERAGE
    unit-test --> TESTREPORT
    build --> ARTIFACTS
```

**Sources:** [.github/workflows/ci.yml:1-191]()

---

## Java Backend Build and Testing

The CI pipeline uses Zulu JDK 21 and Gradle for all backend tasks.

### Build and Test Strategy

| Step | Action | Purpose |
|------|--------|---------|
| Change Detection | `dorny/paths-filter` | Optimizes CI by identifying if persistence or UI modules changed [.github/workflows/ci.yml:28-52]() |
| JDK Setup | `actions/setup-java@v5` | Installs Zulu JDK 21 [.github/workflows/ci.yml:68-72]() |
| Cache | `actions/cache@v5` | Caches Gradle and SonarCloud data [.github/workflows/ci.yml:73-86]() |
| Gradle Build | `./gradlew build -x test` | Compiles code and packages JARs without running tests [.github/workflows/ci.yml:93]() |
| Selective Testing | `unit-test` job | Skips heavy persistence tests if no persistence code changed, unless it's a nightly or manual run [.github/workflows/ci.yml:148-178]() |

### Test-Harness Integration

The `test-harness` job [.github/workflows/ci.yml:191-196]() runs integration tests. The workflow specifically forces Docker API version `1.44` to ensure compatibility with the environment's Docker daemon [.github/workflows/ci.yml:145]().

**Sources:** [.github/workflows/ci.yml:1-191]()

---

## Publishing to Maven Central

The publishing workflow [.github/workflows/publish.yml:1-45]() handles library distribution to Maven Central.

### Version Resolution and Promotion

The workflow extracts version numbers from the GitHub release tag by stripping the "v" prefix [.github/workflows/publish.yml:37-38](). It uses the `promoteToMavenCentral` task defined in `deploy.gradle` to finalize the release.

```mermaid
flowchart TD
    START["Release Event / Manual Trigger"]
    JDK["Setup Zulu JDK 21"]
    PUB["./gradlew publish<br/>-PmavenCentral"]
    SIGN["PGP Signing<br/>(In-Memory)"]
    PROMOTE["promoteToMavenCentral<br/>(REST API Call)"]
    
    START --> JDK
    JDK --> PUB
    PUB --> SIGN
    SIGN --> PROMOTE
```

### Automatic Promotion Logic
The `promoteToMavenCentral` task in [deploy.gradle:76-126]() performs the following:
1. Encodes Sonatype credentials as a Base64 token [.deploy.gradle:92]().
2. Searches for open staging repositories at Sonatype [.deploy.gradle:95-100]().
3. Iterates through open repositories and sends a POST request to the promotion endpoint with `publishing_type=automatic` [.deploy.gradle:103-112]().

**Sources:** [.github/workflows/publish.yml:1-45](), [deploy.gradle:1-131]()

---

## Docker Image and Server Distribution

Conductor publishes Docker images for the Conductor Server using multi-arch builds.

### Conductor Server Build
The `publish-docker` job in [.github/workflows/publish.yml:46-114]() and the `publish_build.yaml` workflow [.github/workflows/publish_build.yaml:15-101]() build the server:
1. **Builds UI-Next**: Uses `pnpm build` in the `ui-next` directory and copies the `dist` to the server's static resources [.github/workflows/publish_build.yaml:57-66]().
2. **Builds Backend**: Runs `./gradlew :conductor-server:build` [.github/workflows/publish_build.yaml:49]().
3. **Multi-Arch Docker Build**: Uses `docker/build-push-action` to build for `linux/arm64` and `linux/amd64` [.github/workflows/publish_build.yaml:85-91]().
4. **Tagging**: Images are tagged as `conductoross/conductor:${VERSION}` and `orkesio/orkes-conductor-community:${VERSION}` [.github/workflows/publish_build.yaml:94-97]().

### S3 Publishing
A dedicated workflow [.github/workflows/publish_s3.yaml:1-85]() allows publishing versioned and "latest" server JARs to an AWS S3 bucket. This involves running `build_ui_next.sh` and building the `bootJar` [.github/workflows/publish_s3.yaml:57-61]().

**Sources:** [.github/workflows/publish.yml:46-114](), [.github/workflows/publish_build.yaml:1-101](), [.github/workflows/publish_s3.yaml:1-85]()

---

## Release Management

### Release Drafter
The [.github/workflows/release_draft.yml:1-23]() workflow uses the `release-drafter` action to maintain a draft release on every push to `main`. It automatically categorizes pull requests and updates the changelog.

### Documentation Deployment
The [.github/workflows/generate_gh_pages.yml:1-26]() workflow triggers on pushes to `main`. It uses `mkdocs-deploy-gh-pages` to build the site from the repository and deploy it to the `gh-pages` branch.

### Standalone Deprecation
A specific workflow [.github/workflows/deprecate-standalone.yml:1-45]() manages the deprecation of the old `conductor-standalone` image on Docker Hub, pushing a `:deprecated` tag that prints a warning message when run [.docker/conductor-standalone-deprecation/Dockerfile:1-20]().

**Sources:** [.github/workflows/release_draft.yml:1-23](), [.github/workflows/generate_gh_pages.yml:1-26](), [.github/workflows/deprecate-standalone.yml:1-45](), [docker/conductor-standalone-deprecation/Dockerfile:1-20]()

---

## UI CI/CD (UI-Next)

The modern UI (`ui-next`) has specialized validation pipelines for linting, testing, and integration.

### UI-Next Validation Steps
The `lint-format-test` job in [.github/workflows/ui-next-ci.yml:21-61]() executes:
1. **Environment**: Node.js 22 and `pnpm` 10.32.0 [.github/workflows/ui-next-ci.yml:31-40]().
2. **Quality Checks**: Runs `pnpm prettier:check`, `pnpm lint`, and `pnpm typecheck` [.github/workflows/ui-next-ci.yml:47-55]().
3. **Unit Tests**: Executes Vitest via `pnpm test` [.github/workflows/ui-next-ci.yml:56-57]().

### UI Integration Testing
The `e2e-integration` job [.github/workflows/ui-next-integration-ci.yml:21-106]() runs Playwright tests against a real Conductor server:
1. **Build Server Image**: Builds a local `conductor:server` Docker image [.github/workflows/ui-next-integration-ci.yml:80-86]().
2. **Playwright Setup**: Installs Chromium and OS-level dependencies [.github/workflows/ui-next-integration-ci.yml:60-68]().
3. **Execution**: Runs `pnpm test:e2e:integration` [.github/workflows/ui-next-integration-ci.yml:95-96]().

**Sources:** [.github/workflows/ui-next-ci.yml:1-84](), [.github/workflows/ui-next-integration-ci.yml:1-106]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/documentation/advanced/postgresql.md](docs/documentation/advanced/postgresql.md)
- [kafka/build.gradle](kafka/build.gradle)
- [kafka/src/test/groovy/com/netflix/conductor/test/integration/KafkaPublishTaskSpec.groovy](kafka/src/test/groovy/com/netflix/conductor/test/integration/KafkaPublishTaskSpec.groovy)
- [kafka/src/test/resources/application-integrationtest.properties](kafka/src/test/resources/application-integrationtest.properties)
- [postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresPollDataDAO.java](postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresPollDataDAO.java)
- [postgres-persistence/src/main/resources/db/migration_postgres/V10__poll_data_check.sql](postgres-persistence/src/main/resources/db/migration_postgres/V10__poll_data_check.sql)
- [postgres-persistence/src/test/java/com/netflix/conductor/postgres/dao/PostgresPollDataDAOCacheTest.java](postgres-persistence/src/test/java/com/netflix/conductor/postgres/dao/PostgresPollDataDAOCacheTest.java)
- [postgres-persistence/src/test/java/com/netflix/conductor/postgres/dao/PostgresPollDataDAONoCacheTest.java](postgres-persistence/src/test/java/com/netflix/conductor/postgres/dao/PostgresPollDataDAONoCacheTest.java)
- [test-harness/src/test/groovy/com/netflix/conductor/test/base/AbstractResiliencySpecification.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/base/AbstractResiliencySpecification.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/base/AbstractSpecification.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/base/AbstractSpecification.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/DecisionTaskSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/DecisionTaskSpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/DoWhileSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/DoWhileSpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/DynamicForkJoinSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/DynamicForkJoinSpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/ExternalPayloadStorageSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/ExternalPayloadStorageSpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/FailureWorkflowSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/FailureWorkflowSpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/ForkJoinSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/ForkJoinSpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/HierarchicalForkJoinSubworkflowRerunSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/HierarchicalForkJoinSubworkflowRerunSpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/HierarchicalForkJoinSubworkflowRestartSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/HierarchicalForkJoinSubworkflowRestartSpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/HierarchicalForkJoinSubworkflowRetrySpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/HierarchicalForkJoinSubworkflowRetrySpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/LambdaAndTerminateTaskSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/LambdaAndTerminateTaskSpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/NestedForkJoinSubWorkflowSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/NestedForkJoinSubWorkflowSpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/SimpleWorkflowSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/SimpleWorkflowSpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/SubWorkflowRestartSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/SubWorkflowRestartSpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/SubWorkflowRetrySpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/SubWorkflowRetrySpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/SubWorkflowSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/SubWorkflowSpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/SwitchTaskSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/SwitchTaskSpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/SystemTaskSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/SystemTaskSpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/TaskLimitsWorkflowSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/TaskLimitsWorkflowSpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/WorkflowAndTaskConfigurationSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/WorkflowAndTaskConfigurationSpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/resiliency/QueueResiliencySpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/resiliency/QueueResiliencySpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/resiliency/TaskResiliencySpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/resiliency/TaskResiliencySpec.groovy)
- [test-harness/src/test/groovy/com/netflix/conductor/test/util/WorkflowTestUtil.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/util/WorkflowTestUtil.groovy)
- [test-harness/src/test/java/com/netflix/conductor/ConductorTestApp.java](test-harness/src/test/java/com/netflix/conductor/ConductorTestApp.java)
- [test-harness/src/test/java/com/netflix/conductor/test/integration/TestHarnessAbstractEndToEndTest.java](test-harness/src/test/java/com/netflix/conductor/test/integration/TestHarnessAbstractEndToEndTest.java)
- [test-harness/src/test/java/com/netflix/conductor/test/integration/http/ForkJoinSyncModeIntegrationTest.java](test-harness/src/test/java/com/netflix/conductor/test/integration/http/ForkJoinSyncModeIntegrationTest.java)
- [test-harness/src/test/java/com/netflix/conductor/test/utils/MockExternalPayloadStorage.java](test-harness/src/test/java/com/netflix/conductor/test/utils/MockExternalPayloadStorage.java)
- [test-harness/src/test/java/com/netflix/conductor/test/utils/MockExternalPayloadStorageTest.java](test-harness/src/test/java/com/netflix/conductor/test/utils/MockExternalPayloadStorageTest.java)
- [test-harness/src/test/resources/application-integrationtest.properties](test-harness/src/test/resources/application-integrationtest.properties)
- [test-harness/src/test/resources/dynamic_fork_join_integration_test.json](test-harness/src/test/resources/dynamic_fork_join_integration_test.json)
- [test-harness/src/test/resources/fork_join_sync_mode_integration_test.json](test-harness/src/test/resources/fork_join_sync_mode_integration_test.json)
- [test-harness/src/test/resources/fork_join_sync_nested_integration_test.json](test-harness/src/test/resources/fork_join_sync_nested_integration_test.json)
- [test-harness/src/test/resources/fork_join_sync_optional_fail_integration_test.json](test-harness/src/test/resources/fork_join_sync_optional_fail_integration_test.json)
- [test-util/build.gradle](test-util/build.gradle)
- [test-util/src/test/groovy/com/netflix/conductor/test/base/AbstractSpecification.groovy](test-util/src/test/groovy/com/netflix/conductor/test/base/AbstractSpecification.groovy)
- [test-util/src/test/java/com/netflix/conductor/ConductorTestApp.java](test-util/src/test/java/com/netflix/conductor/ConductorTestApp.java)
- [test-util/src/test/java/com/netflix/conductor/test/integration/AbstractEndToEndTest.java](test-util/src/test/java/com/netflix/conductor/test/integration/AbstractEndToEndTest.java)
- [test-util/src/test/java/com/netflix/conductor/test/integration/grpc/AbstractGrpcEndToEndTest.java](test-util/src/test/java/com/netflix/conductor/test/integration/grpc/AbstractGrpcEndToEndTest.java)

</details>



## Purpose and Scope

This document describes Conductor's testing infrastructure, covering the `test-harness` module for integration testing, unit testing strategies for core components, test infrastructure using Testcontainers, and the Spock/Groovy test suite. For information about building the project from source, see [Build System and Dependencies](). For details on the core workflow execution logic being tested, see [Workflow Execution Engine]().

---

## Test Architecture Overview

Conductor employs a multi-layered testing strategy that separates unit tests (located within each module) from integration tests (consolidated in the `test-harness` module). Unit tests typically use JUnit and Spring Test, while integration tests leverage Spock/Groovy and Testcontainers to validate end-to-end behavior against real infrastructure.

### Testing Layers

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        Unit["Unit Testing"]
        Integ["Integration Testing"]
        Resil["Resilience Testing"]
    end

    subgraph "Code_Entity_Space"
        direction TB
        JUnit["JUnit / Mockito"]
        Spock["Spock / Groovy Specs"]
        TContainers["Testcontainers (Redis/Postgres)"]
        Harness["test-harness module"]
        SpecBase["AbstractSpecification"]
        WUtil["WorkflowTestUtil"]
    end

    Unit --> JUnit
    Integ --> Spock
    Integ --> Harness
    Integ --> TContainers
    Resil --> SpecBase
    
    Harness --> SpecBase
    SpecBase --> WUtil
```

**Sources:** [test-harness/src/test/groovy/com/netflix/conductor/test/base/AbstractSpecification.groovy:13-43](), [test-harness/src/test/util/WorkflowTestUtil.groovy:55-56]()

---

## Test Harness Module

The `test-harness` module is the primary location for integration tests that require a running Conductor instance. It uses the `ConductorTestApp` [test-harness/src/test/java/com/netflix/conductor/ConductorTestApp.java:24]() to bootstrap a Spring Boot environment.

### Integration Test Stack

Integration tests are written in **Groovy** using the **Spock Framework**. This allows for expressive, BDD-style testing of complex workflow scenarios.

| Component | Technology | Role |
|-----------|------------|------|
| **Base Class** | `AbstractSpecification` | Provides common setup, Testcontainers lifecycle, and autowired services [test-harness/src/test/groovy/com/netflix/conductor/test/base/AbstractSpecification.groovy:44](). |
| **Assertions** | `PollingConditions` | Handles asynchronous assertions with timeouts (default 10s) [test-harness/src/test/groovy/com/netflix/conductor/test/base/AbstractSpecification.groovy:72](). |
| **Infrastructure** | `Testcontainers` | Spins up Redis and other dependencies for the duration of the test [test-harness/src/test/groovy/com/netflix/conductor/test/base/AbstractSpecification.groovy:46-52](). |
| **Utility** | `WorkflowTestUtil` | Helper for registering definitions, polling, and completing tasks [test-harness/src/test/groovy/com/netflix/conductor/test/util/WorkflowTestUtil.groovy:56](). |

**Sources:** [test-harness/src/test/groovy/com/netflix/conductor/test/base/AbstractSpecification.groovy:36-43](), [test-harness/src/test/util/WorkflowTestUtil.groovy:37-54]()

---

## Integration Testing Strategies

### Workflow Initialization and Cleanup
Tests typically inherit from `AbstractSpecification`. The `setup()` method in specific specs (e.g., `DoWhileSpec`) registers required workflow definitions [test-harness/src/test/groovy/com/netflix/conductor/test/integration/DoWhileSpec.groovy:37-49](). The `cleanup()` method in the base class ensures a clean state by clearing workflows after each test [test-harness/src/test/groovy/com/netflix/conductor/test/base/AbstractSpecification.groovy:88-90]().

### Workflow Simulation Lifecycle
A standard integration test follows this flow:
1. **Start Workflow**: Uses `workflowExecutor.startWorkflow()` via helper methods [test-harness/src/test/groovy/com/netflix/conductor/test/base/AbstractSpecification.groovy:96-100]().
2. **Poll and Complete**: Uses `workflowTestUtil.pollAndCompleteTask()` to simulate worker behavior [test-harness/src/test/groovy/com/netflix/conductor/test/integration/DoWhileSpec.groovy:77]().
3. **Verify State**: Inspects `workflowExecutionService.getExecutionStatus()` to assert on task status, iterations, and variables [test-harness/src/test/groovy/com/netflix/conductor/test/integration/DoWhileSpec.groovy:60-74]().

### Resilience Testing
The `AbstractResiliencySpecification` and its implementations (like `QueueResiliencySpec`) test system behavior when underlying infrastructure (e.g., `QueueDAO`) fails. These tests often use Mockito Spies to inject `TransientException` and verify that the API layer handles them correctly [test-harness/src/test/groovy/com/netflix/conductor/test/resiliency/QueueResiliencySpec.groovy:66-82]().

**Sources:** [test-harness/src/test/groovy/com/netflix/conductor/test/integration/DoWhileSpec.groovy:51-150](), [test-harness/src/test/groovy/com/netflix/conductor/test/resiliency/QueueResiliencySpec.groovy:47-109]()

---

## Testcontainers Usage

Conductor uses Testcontainers to ensure tests run against real instances of Redis, Postgres, and other backends.

### Redis Configuration
In `AbstractSpecification`, a static Redis container is started and its port is dynamically mapped to Spring properties:
```groovy
static {
    redis = new GenericContainer<>(DockerImageName.parse("redis:6.2-alpine"))
            .withExposedPorts(6379)
    redis.start()
}

@DynamicPropertySource
static void dynamicProperties(DynamicPropertyRegistry registry) {
    registry.add("conductor.redis.hosts", () -> "localhost:${redis.getFirstMappedPort()}:us-east-1c")
}
```
**Sources:** [test-harness/src/test/groovy/com/netflix/conductor/test/base/AbstractSpecification.groovy:46-86]()

### Persistence Testing
Module-specific tests like `PostgresPollDataDAONoCacheTest` use Flyway to manage schema migrations before running tests against a Postgres container [postgres-persistence/src/test/java/com/netflix/conductor/postgres/dao/PostgresPollDataDAONoCacheTest.java:51-69]().

---

## Spock/Groovy Integration Tests

Spock specs provide a structured way to test complex orchestration features.

### Do-While Loop Testing
The `DoWhileSpec` validates the `DO_WHILE` system task, checking iteration counts and task statuses within the loop [test-harness/src/test/groovy/com/netflix/conductor/test/integration/DoWhileSpec.groovy:29]().

```mermaid
sequenceDiagram
    participant Spec as "DoWhileSpec"
    participant Engine as "WorkflowExecutor"
    participant Util as "WorkflowTestUtil"
    participant DB as "Redis (Testcontainer)"

    Spec->>Util: "startWorkflow('do_while_five_loop_over')"
    Util->>Engine: "startWorkflow()"
    Engine->>DB: "Persist WorkflowModel/Task"
    Spec->>Util: "pollAndCompleteTask('integration_task_1')"
    Util->>DB: "Update Task Status"
    Spec->>Engine: "getExecutionStatus()"
    Engine->>Spec: "status: RUNNING, iteration: 1"
```

**Sources:** [test-harness/src/test/groovy/com/netflix/conductor/test/integration/DoWhileSpec.groovy:51-130](), [test-harness/src/test/util/WorkflowTestUtil.groovy:77-100]()

### External Payload Storage Testing
`ExternalPayloadStorageSpec` validates the system's ability to handle large payloads by offloading them to external storage (mocked via `MockExternalPayloadStorage`).

**Key Code Entities:**
- `MockExternalPayloadStorage`: Implements `ExternalPayloadStorage` using local file system for tests [test-harness/src/test/java/com/netflix/conductor/test/utils/MockExternalPayloadStorage.java:45]().
- `pollAndCompleteLargePayloadTask`: Utility method to simulate workers handling large outputs [test-harness/src/test/groovy/com/netflix/conductor/test/integration/ExternalPayloadStorageSpec.groovy:102]().

**Sources:** [test-harness/src/test/groovy/com/netflix/conductor/test/integration/ExternalPayloadStorageSpec.groovy:80-138](), [test-harness/src/test/java/com/netflix/conductor/test/utils/MockExternalPayloadStorage.java:60-98]()

---

## Hierarchical and Complex Workflows

Conductor's test suite includes comprehensive scenarios for nested and complex structures.

### Hierarchical Fork/Join
Specs like `HierarchicalForkJoinSubworkflowRestartSpec` and `HierarchicalForkJoinSubworkflowRetrySpec` test deep nesting of workflows. They verify that failing a task in a leaf sub-workflow correctly propagates the failure up the hierarchy and that restarts or retries work at the correct level.

- **Restart**: Tests the ability to restart a failed root workflow and ensure child sub-workflows are handled correctly [test-harness/src/test/groovy/com/netflix/conductor/test/integration/HierarchicalForkJoinSubworkflowRestartSpec.groovy:78-151]().
- **Retry**: Validates that retrying a failed task within a sub-workflow allows the entire hierarchy to eventually complete [test-harness/src/test/groovy/com/netflix/conductor/test/integration/HierarchicalForkJoinSubworkflowRetrySpec.groovy:82-148]().
- **Rerun**: Specifically tests the `RerunWorkflowRequest` logic in hierarchical structures [test-harness/src/test/groovy/com/netflix/conductor/test/integration/HierarchicalForkJoinSubworkflowRerunSpec.groovy:79-150]().

**Sources:** [test-harness/src/test/groovy/com/netflix/conductor/test/integration/HierarchicalForkJoinSubworkflowRestartSpec.groovy:35-151](), [test-harness/src/test/groovy/com/netflix/conductor/test/integration/HierarchicalForkJoinSubworkflowRetrySpec.groovy:36-148]()

---

## Utility Classes for Testing

### WorkflowTestUtil
This component is autowired into Specs and provides high-level abstractions for common test operations:
- `registerTaskDef`: Registers `TaskDef` objects required for integration tasks [test-harness/src/test/util/WorkflowTestUtil.groovy:87]().
- `pollAndCompleteTask`: Polls the queue via `workflowExecutionService.poll`, acknowledges the task, and updates it to `COMPLETED` [test-harness/src/test/util/WorkflowTestUtil.groovy:45]().
- `verifyPolledAndAcknowledgedTask`: Asserts that a task was correctly retrieved from the queue and acknowledged [test-harness/src/test/util/WorkflowTestUtil.groovy:46]().
- `getPersistedTaskDefinition`: Retrieves a `TaskDef` from `MetadataService` to verify persistence [test-harness/src/test/util/WorkflowTestUtil.groovy:43]().

**Sources:** [test-harness/src/test/util/WorkflowTestUtil.groovy:56-158]()

---

# Page: Scheduler

# Scheduler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [core/src/main/java/com/netflix/conductor/core/config/ConductorCoreConfiguration.java](core/src/main/java/com/netflix/conductor/core/config/ConductorCoreConfiguration.java)
- [core/src/main/java/org/conductoross/conductor/core/listener/MetadataChangeListener.java](core/src/main/java/org/conductoross/conductor/core/listener/MetadataChangeListener.java)
- [core/src/main/java/org/conductoross/conductor/core/listener/MetadataChangeListenerStub.java](core/src/main/java/org/conductoross/conductor/core/listener/MetadataChangeListenerStub.java)
- [scheduler/core/src/main/java/io/orkes/conductor/scheduler/config/SchedulerOssConfiguration.java](scheduler/core/src/main/java/io/orkes/conductor/scheduler/config/SchedulerOssConfiguration.java)
- [scheduler/core/src/main/java/io/orkes/conductor/scheduler/listener/ScheduleChangeListener.java](scheduler/core/src/main/java/io/orkes/conductor/scheduler/listener/ScheduleChangeListener.java)
- [scheduler/core/src/main/java/io/orkes/conductor/scheduler/listener/ScheduleChangeListenerStub.java](scheduler/core/src/main/java/io/orkes/conductor/scheduler/listener/ScheduleChangeListenerStub.java)
- [scheduler/core/src/main/java/io/orkes/conductor/scheduler/service/SchedulerService.java](scheduler/core/src/main/java/io/orkes/conductor/scheduler/service/SchedulerService.java)
- [scheduler/core/src/test/java/io/orkes/conductor/scheduler/service/SchedulerServiceTest.java](scheduler/core/src/test/java/io/orkes/conductor/scheduler/service/SchedulerServiceTest.java)
- [scheduler/core/src/testFixtures/java/io/orkes/conductor/scheduler/service/AbstractSchedulerServiceIntegrationTest.java](scheduler/core/src/testFixtures/java/io/orkes/conductor/scheduler/service/AbstractSchedulerServiceIntegrationTest.java)
- [ui-next/src/pages/definitions/Scheduler/Schedules.tsx](ui-next/src/pages/definitions/Scheduler/Schedules.tsx)
- [ui-next/src/pages/definitions/dialog/CloneScheduleDialog.tsx](ui-next/src/pages/definitions/dialog/CloneScheduleDialog.tsx)
- [ui-next/src/pages/execution/RightPanel/IterationSection.test.tsx](ui-next/src/pages/execution/RightPanel/IterationSection.test.tsx)
- [ui-next/src/pages/execution/RightPanel/IterationSection.tsx](ui-next/src/pages/execution/RightPanel/IterationSection.tsx)
- [ui-next/src/pages/scheduler/Schedule.tsx](ui-next/src/pages/scheduler/Schedule.tsx)
- [ui-next/src/pages/scheduler/schedulerHooks.ts](ui-next/src/pages/scheduler/schedulerHooks.ts)
- [ui-next/src/utils/constants/common.ts](ui-next/src/utils/constants/common.ts)
- [ui-next/src/utils/hooks/useGetSchedulerDefinitions.ts](ui-next/src/utils/hooks/useGetSchedulerDefinitions.ts)

</details>



The Scheduler subsystem in Conductor provides a time-based workflow triggering mechanism. It allows users to define recurring schedules using cron expressions to automate the execution of workflows. The subsystem handles schedule management, persistence of schedule definitions, and the actual triggering of workflow instances based on the defined time intervals.

### High-Level Architecture

The scheduler is composed of a core engine that evaluates cron expressions and a pluggable persistence layer that stores schedule metadata. It integrates with the standard Conductor workflow execution engine to start workflows when a schedule trigger occurs.

#### System Component Mapping
The following diagram maps the logical scheduler components to their corresponding entities in the codebase.

```mermaid
graph TD
    subgraph "API_&_UI_Space"
        A["/api/scheduler/schedules"] 
        B["ui-next/src/pages/scheduler/Schedule.tsx"]
    end

    subgraph "Core_Logic_Space"
        C["io.orkes.conductor.scheduler.service.SchedulerService"]
        D["io.orkes.conductor.scheduler.model.CronSchedule"]
        E["io.orkes.conductor.scheduler.model.WorkflowSchedule"]
    end

    subgraph "Persistence_Space"
        F["io.orkes.conductor.dao.scheduler.SchedulerDAO"]
        G["io.orkes.conductor.dao.archive.SchedulerArchivalDAO"]
    end

    B -- "JSON/REST" --> A
    A -- "Calls" --> C
    C -- "Uses" --> D
    C -- "Uses" --> E
    C -- "Persists via" --> F
    C -- "Archives via" --> G
```
**Sources:** [scheduler/core/src/main/java/io/orkes/conductor/scheduler/service/SchedulerService.java:81-89](), [ui-next/src/pages/scheduler/Schedule.tsx:50-71](), [ui-next/src/utils/hooks/useGetSchedulerDefinitions.ts:8-9]()

---

### Schedule Definitions and Models

A schedule is defined by a `WorkflowSchedule` (or `IScheduleDto` in the UI) which encapsulates the timing logic and the specific workflow request to be executed.

| Field | Description | Code Entity |
|:---|:---|:---|
| **Name** | Unique identifier for the schedule | `name` [ui-next/src/pages/scheduler/Schedule.tsx:51]() |
| **Cron Expression** | Standard cron string for timing | `cronExpression` [ui-next/src/pages/scheduler/Schedule.tsx:53]() |
| **Workflow Request** | The definition of the workflow to start | `startWorkflowRequest` [ui-next/src/pages/scheduler/Schedule.tsx:70]() |
| **Status** | Whether the schedule is active or paused | `paused` [ui-next/src/pages/scheduler/Schedule.tsx:54]() |
| **Catchup** | Whether to run missed instances on restart | `runCatchupScheduleInstances` [ui-next/src/pages/scheduler/Schedule.tsx:55]() |

#### Data Flow: UI to Persistence
The `ui-next` module uses specialized hooks and transformers to manage the schedule lifecycle, from form input to API submission.

```mermaid
sequenceDiagram
    participant UI as Schedule.tsx
    participant Hooks as schedulerHooks.ts
    participant Trans as scheduleTransformers.ts
    participant API as SchedulerService (Backend)

    UI->>Trans: formToCodeData(scheduleState)
    Trans-->>UI: Partial<ScheduleType>
    UI->>Hooks: useSaveSchedule(mutate)
    Hooks->>API: POST /scheduler/schedules?overwrite=true
    API-->>Hooks: 200 OK / 404 / 409
```
**Sources:** [ui-next/src/pages/scheduler/Schedule.tsx:161-196](), [ui-next/src/pages/scheduler/schedulerHooks.ts:56-90](), [ui-next/src/pages/scheduler/utils/scheduleTransformers.ts:1-48]()

---

### Scheduler Core and Service
The core logic resides in the `conductor-scheduler-core` module. The `SchedulerService` manages the lifecycle of schedules, including creation, updates, and the polling mechanism that identifies schedules ready for execution.

Key responsibilities include:
* **Cron Evaluation**: Using `CronExpression` to calculate the next run time based on the defined `zoneId` [scheduler/core/src/main/java/io/orkes/conductor/scheduler/service/SchedulerService.java:33-72]().
* **Execution Loop**: Background polling services (`sesMain` and `sesArchival`) that process schedule triggers and archival records [scheduler/core/src/main/java/io/orkes/conductor/scheduler/service/SchedulerService.java:103-135]().
* **Workflow Triggering**: Integration with `WorkflowService` to initiate workflow instances [scheduler/core/src/main/java/io/orkes/conductor/scheduler/service/SchedulerService.java:83]().

For details, see [Scheduler Core and Service](#13.1).

**Sources:** [scheduler/core/src/main/java/io/orkes/conductor/scheduler/service/SchedulerService.java:69-136]()

---

### Scheduler Persistence and Configuration
The scheduler supports multiple pluggable backends to store schedule definitions and execution state. These are implemented via the `SchedulerDAO` interface.

#### Supported Persistence Backends
The following implementations are typically available via conditional configuration:
* **Redis**: Monitored via `RedisMonitor` to prevent execution during memory-critical states [scheduler/core/src/main/java/io/orkes/conductor/scheduler/service/SchedulerService.java:122-125]().
* **Relational Backends**: Implementations for Postgres, MySQL, and SQLite.

Configuration is managed via `SchedulerProperties`, allowing tuning of `pollingInterval`, `pollBatchSize`, and `schedulerTimeZone` [scheduler/core/src/main/java/io/orkes/conductor/scheduler/service/SchedulerService.java:86-125]().

For details, see [Scheduler Persistence and Configuration](#13.2).

**Sources:** [scheduler/core/src/main/java/io/orkes/conductor/scheduler/service/SchedulerService.java:106-136](), [scheduler/core/src/test/java/io/orkes/conductor/scheduler/service/SchedulerServiceTest.java:84-96]()

---

### User Interface
The Next-Generation UI (`ui-next`) provides a comprehensive interface for managing schedules. It includes:
* **Schedule List**: A searchable table of all defined schedules with status indicators (Active/Paused) and next run times [ui-next/src/pages/definitions/Scheduler/Schedules.tsx:102-214]().
* **Cron Editor**: Integration with `cronstrue` to provide human-readable descriptions of cron expressions [ui-next/src/pages/definitions/Scheduler/Schedules.tsx:104-119]().
* **Cloning and Management**: Support for cloning existing schedules and handling name conflicts [ui-next/src/pages/definitions/dialog/CloneScheduleDialog.tsx:38-102]().

**Sources:** [ui-next/src/pages/definitions/Scheduler/Schedules.tsx:102-214](), [ui-next/src/pages/scheduler/Schedule.tsx:73-107](), [ui-next/src/utils/hooks/useGetSchedulerDefinitions.ts:45-86]()

---

# Page: Scheduler Core and Service

# Scheduler Core and Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/dao/CassandraBaseDAO.java](cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/dao/CassandraBaseDAO.java)
- [core/src/main/java/com/netflix/conductor/core/config/ConductorCoreConfiguration.java](core/src/main/java/com/netflix/conductor/core/config/ConductorCoreConfiguration.java)
- [core/src/main/java/com/netflix/conductor/core/config/ConductorProperties.java](core/src/main/java/com/netflix/conductor/core/config/ConductorProperties.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/ExecutionConfig.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/ExecutionConfig.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/IsolatedTaskQueueProducer.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/IsolatedTaskQueueProducer.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskRegistry.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskRegistry.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorker.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorker.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorkerCoordinator.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorkerCoordinator.java)
- [core/src/main/java/com/netflix/conductor/core/utils/QueueUtils.java](core/src/main/java/com/netflix/conductor/core/utils/QueueUtils.java)
- [core/src/main/java/com/netflix/conductor/core/utils/SemaphoreUtil.java](core/src/main/java/com/netflix/conductor/core/utils/SemaphoreUtil.java)
- [core/src/main/java/com/netflix/conductor/core/utils/Utils.java](core/src/main/java/com/netflix/conductor/core/utils/Utils.java)
- [core/src/main/java/com/netflix/conductor/metrics/WorkflowMonitor.java](core/src/main/java/com/netflix/conductor/metrics/WorkflowMonitor.java)
- [core/src/main/java/org/conductoross/conductor/core/execution/ExecutorUtils.java](core/src/main/java/org/conductoross/conductor/core/execution/ExecutorUtils.java)
- [core/src/main/java/org/conductoross/conductor/core/listener/MetadataChangeListener.java](core/src/main/java/org/conductoross/conductor/core/listener/MetadataChangeListener.java)
- [core/src/main/java/org/conductoross/conductor/core/listener/MetadataChangeListenerStub.java](core/src/main/java/org/conductoross/conductor/core/listener/MetadataChangeListenerStub.java)
- [core/src/test/groovy/com/netflix/conductor/core/execution/tasks/IsolatedTaskQueueProducerSpec.groovy](core/src/test/groovy/com/netflix/conductor/core/execution/tasks/IsolatedTaskQueueProducerSpec.groovy)
- [core/src/test/java/com/netflix/conductor/core/execution/tasks/TestSystemTaskWorker.java](core/src/test/java/com/netflix/conductor/core/execution/tasks/TestSystemTaskWorker.java)
- [core/src/test/java/com/netflix/conductor/core/execution/tasks/TestSystemTaskWorkerCoordinator.java](core/src/test/java/com/netflix/conductor/core/execution/tasks/TestSystemTaskWorkerCoordinator.java)
- [core/src/test/java/com/netflix/conductor/core/utils/SemaphoreUtilTest.java](core/src/test/java/com/netflix/conductor/core/utils/SemaphoreUtilTest.java)
- [core/src/test/java/com/netflix/conductor/metrics/WorkflowMonitorTest.java](core/src/test/java/com/netflix/conductor/metrics/WorkflowMonitorTest.java)
- [core/src/test/java/org/conductoross/conductor/core/execution/ExecutorUtilsTest.java](core/src/test/java/org/conductoross/conductor/core/execution/ExecutorUtilsTest.java)
- [scheduler/core/src/main/java/io/orkes/conductor/scheduler/config/SchedulerOssConfiguration.java](scheduler/core/src/main/java/io/orkes/conductor/scheduler/config/SchedulerOssConfiguration.java)
- [scheduler/core/src/main/java/io/orkes/conductor/scheduler/listener/ScheduleChangeListener.java](scheduler/core/src/main/java/io/orkes/conductor/scheduler/listener/ScheduleChangeListener.java)
- [scheduler/core/src/main/java/io/orkes/conductor/scheduler/listener/ScheduleChangeListenerStub.java](scheduler/core/src/main/java/io/orkes/conductor/scheduler/listener/ScheduleChangeListenerStub.java)
- [scheduler/core/src/main/java/io/orkes/conductor/scheduler/service/SchedulerService.java](scheduler/core/src/main/java/io/orkes/conductor/scheduler/service/SchedulerService.java)
- [scheduler/core/src/test/java/io/orkes/conductor/scheduler/service/SchedulerServiceTest.java](scheduler/core/src/test/java/io/orkes/conductor/scheduler/service/SchedulerServiceTest.java)
- [scheduler/core/src/testFixtures/java/io/orkes/conductor/scheduler/service/AbstractSchedulerServiceIntegrationTest.java](scheduler/core/src/testFixtures/java/io/orkes/conductor/scheduler/service/AbstractSchedulerServiceIntegrationTest.java)

</details>



The Scheduler subsystem in Conductor provides a time-based trigger mechanism to automate workflow execution. It leverages cron expressions to schedule recurring workflows with precise timing control, supporting catch-up logic, paused states, and timezone-aware execution.

## Scheduler Service and Data Flow

The `SchedulerService` acts as the primary orchestrator for managing schedule metadata and lifecycle operations. It extends `LifecycleAwareComponent` and manages two internal `ScheduledExecutorService` pools: one for the main polling loop and another for archival operations [scheduler/core/src/main/java/io/orkes/conductor/scheduler/service/SchedulerService.java:69-136]().

### Workflow Schedule Lifecycle
A schedule progresses through several states and configuration updates:
1.  **Creation**: A `WorkflowSchedule` is defined with a `cronExpression` and a `StartWorkflowRequest` [scheduler/core/src/main/java/io/orkes/conductor/scheduler/model/WorkflowSchedule.java:27-44]().
2.  **Validation**: The system validates the cron expression using Spring's `CronExpression` utility [scheduler/core/src/main/java/io/orkes/conductor/scheduler/service/SchedulerService.java:33]().
3.  **Persistence**: The schedule is stored via the pluggable `SchedulerDAO` implementation [scheduler/core/src/main/java/io/orkes/conductor/scheduler/service/SchedulerService.java:82]().
4.  **Execution**: The polling loop identifies schedules due for execution, triggers the workflow via `WorkflowService`, and updates the `lastRunTime` and `nextRunTime` [scheduler/core/src/main/java/io/orkes/conductor/scheduler/service/SchedulerService.java:82-88]().

### Code Entity Space Mapping

The following diagram maps the high-level scheduling concepts to their specific implementation classes and data structures.

"Scheduler Core Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        Schedule["Schedule Definition"]
        Trigger["Cron Trigger"]
        Execution["Workflow Trigger"]
    end

    subgraph "Code Entity Space"
        WorkflowScheduleModel["WorkflowScheduleModel (DTO)"]
        WorkflowSchedule["WorkflowSchedule (Entity)"]
        SchedulerDAO["SchedulerDAO (Interface)"]
        StartWorkflowRequest["StartWorkflowRequest"]
        CronSchedule["CronSchedule (Helper)"]
    end

    Schedule --- WorkflowScheduleModel
    Schedule --- WorkflowSchedule
    Trigger --- CronSchedule
    Trigger --- SchedulerDAO
    Execution --- StartWorkflowRequest

    WorkflowScheduleModel -->|converted from| WorkflowSchedule
    WorkflowSchedule -->|contains| StartWorkflowRequest
    CronSchedule -->|calculates next| WorkflowSchedule
```
**Sources:** [scheduler/core/src/main/java/io/orkes/conductor/scheduler/service/SchedulerService.java:56-60](), [scheduler/core/src/main/java/io/orkes/conductor/scheduler/model/WorkflowSchedule.java:27-44]()

## Scheduler Components

### SchedulerDAO
The `SchedulerDAO` is the persistence interface for schedules. It defines methods for updating schedules, retrieving schedules by name, and searching for schedules due for execution [scheduler/core/src/main/java/io/orkes/conductor/scheduler/service/SchedulerService.java:119](). Implementations are selected at runtime based on the configured persistence backend (e.g., Redis, Postgres, MySQL).

### WorkflowSchedule Model
The core data structure representing a schedule includes:
*   **Name**: Unique identifier for the schedule.
*   **Cron Expression**: A standard cron string used to calculate future execution times [scheduler/core/src/main/java/io/orkes/conductor/scheduler/model/WorkflowSchedule.java:32]().
*   **Paused**: Boolean flag to temporarily stop execution [scheduler/core/src/main/java/io/orkes/conductor/scheduler/model/WorkflowSchedule.java:34]().
*   **Run Catchup**: If true, the scheduler will trigger missed instances that occurred while the system was down or the schedule was paused [scheduler/core/src/main/java/io/orkes/conductor/scheduler/model/WorkflowSchedule.java:33]().
*   **Start Workflow Request**: The `StartWorkflowRequest` template used to initiate the workflow [scheduler/core/src/main/java/io/orkes/conductor/scheduler/model/WorkflowSchedule.java:37]().

## Polling and Execution Loop

The scheduler operates on a polling mechanism using `sesMain` (ScheduledExecutorService) that evaluates schedules against the current system time provided by `SchedulerTimeProvider` [scheduler/core/src/main/java/io/orkes/conductor/scheduler/service/SchedulerService.java:132-135]().

"Scheduler Execution Flow"
```mermaid
sequenceDiagram
    participant S as "SchedulerService"
    participant D as "SchedulerDAO"
    participant Q as "QueueDAO"
    participant W as "WorkflowService"
    
    loop Every pollingInterval
        S->>Q: pop("conductor_system_scheduler", batchSize)
        Q-->>S: List of schedule names
        loop For each schedule name
            S->>D: getSchedule(name)
            D-->>S: WorkflowSchedule
            Note over S: Check if nextRunTime <= now
            S->>W: startWorkflow(schedule.startWorkflowRequest)
            W-->>S: workflowId
            S->>D: updateSchedule(nextRunTime, lastRunTime)
        end
    end
```
**Sources:** [scheduler/core/src/main/java/io/orkes/conductor/scheduler/service/SchedulerService.java:77-88](), [scheduler/core/src/main/java/io/orkes/conductor/scheduler/service/SchedulerService.java:132-136]()

### Dynamic Jitter and Backoff
The `SchedulerService` implements an AIMD (Additive Increase, Multiplicative Decrease) algorithm to manage throughput via `burstEstimate`. It calculates dynamic jitter for polling to prevent "thundering herd" issues when multiple scheduler instances are running [scheduler/core/src/main/java/io/orkes/conductor/scheduler/service/SchedulerService.java:97-101]().

## Configuration and Properties

The scheduler behavior is controlled via `SchedulerProperties`, which includes settings for thread counts, polling intervals, and timezones.

| Property | Description | Default |
| :--- | :--- | :--- |
| `pollingInterval` | Interval between poll cycles | 100ms |
| `pollBatchSize` | Number of schedules to process per batch | 1 |
| `schedulerTimeZone` | Timezone for cron evaluation | UTC |
| `pollingThreadCount` | Threads dedicated to workflow triggers | 1 |
| `archivalThreadCount` | Threads dedicated to cleaning up old records | 1 |

**Sources:** [scheduler/core/src/main/java/io/orkes/conductor/scheduler/service/SchedulerService.java:124-135](), [scheduler/core/src/test/java/io/orkes/conductor/scheduler/service/SchedulerServiceTest.java:84-95]()

## Related Systems: System Task Workers
While the Scheduler triggers workflows, the `SystemTaskWorker` and `SystemTaskWorkerCoordinator` manage the execution of asynchronous system tasks (like HTTP or JSON_JQ_TRANSFORM). These workers poll queues defined by `QueueUtils.getQueueName` and execute tasks using an `AsyncSystemTaskExecutor` [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorker.java:38-44](), [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorkerCoordinator.java:37-43]().

**Sources:** [core/src/main/java/com/netflix/conductor/core/execution/tasks/SystemTaskWorker.java:38-74](), [core/src/main/java/com/netflix/conductor/core/utils/QueueUtils.java:26-32]()

---

# Page: Scheduler Persistence and Configuration

# Scheduler Persistence and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/config/CassandraConfiguration.java](cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/config/CassandraConfiguration.java)
- [cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/dao/CassandraExecutionDAO.java](cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/dao/CassandraExecutionDAO.java)
- [cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/util/Statements.java](cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/util/Statements.java)
- [cassandra-persistence/src/test/groovy/com/netflix/conductor/cassandra/dao/CassandraEventHandlerDAOSpec.groovy](cassandra-persistence/src/test/groovy/com/netflix/conductor/cassandra/dao/CassandraEventHandlerDAOSpec.groovy)
- [cassandra-persistence/src/test/groovy/com/netflix/conductor/cassandra/dao/CassandraExecutionDAOSpec.groovy](cassandra-persistence/src/test/groovy/com/netflix/conductor/cassandra/dao/CassandraExecutionDAOSpec.groovy)
- [core/src/main/java/com/netflix/conductor/core/config/ConductorCoreConfiguration.java](core/src/main/java/com/netflix/conductor/core/config/ConductorCoreConfiguration.java)
- [core/src/main/java/com/netflix/conductor/dao/QueueDAO.java](core/src/main/java/com/netflix/conductor/dao/QueueDAO.java)
- [core/src/main/java/org/conductoross/conductor/core/listener/MetadataChangeListener.java](core/src/main/java/org/conductoross/conductor/core/listener/MetadataChangeListener.java)
- [core/src/main/java/org/conductoross/conductor/core/listener/MetadataChangeListenerStub.java](core/src/main/java/org/conductoross/conductor/core/listener/MetadataChangeListenerStub.java)
- [e2e/src/test/java/io/conductor/e2e/task/ConcurrentExecLimitTests.java](e2e/src/test/java/io/conductor/e2e/task/ConcurrentExecLimitTests.java)
- [mysql-persistence/src/main/java/com/netflix/conductor/mysql/config/MySQLConfiguration.java](mysql-persistence/src/main/java/com/netflix/conductor/mysql/config/MySQLConfiguration.java)
- [mysql-persistence/src/main/java/com/netflix/conductor/mysql/dao/MySQLExecutionDAO.java](mysql-persistence/src/main/java/com/netflix/conductor/mysql/dao/MySQLExecutionDAO.java)
- [mysql-persistence/src/main/java/com/netflix/conductor/mysql/dao/MySQLQueueDAO.java](mysql-persistence/src/main/java/com/netflix/conductor/mysql/dao/MySQLQueueDAO.java)
- [postgres-persistence/src/main/java/com/netflix/conductor/postgres/config/PostgresConfiguration.java](postgres-persistence/src/main/java/com/netflix/conductor/postgres/config/PostgresConfiguration.java)
- [postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresExecutionDAO.java](postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresExecutionDAO.java)
- [postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresQueueDAO.java](postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresQueueDAO.java)
- [redis-persistence/src/main/java/com/netflix/conductor/redis/dao/RedisExecutionDAO.java](redis-persistence/src/main/java/com/netflix/conductor/redis/dao/RedisExecutionDAO.java)
- [redis-persistence/src/main/java/io/orkes/conductor/mq/dao/BaseRedisQueueDAO.java](redis-persistence/src/main/java/io/orkes/conductor/mq/dao/BaseRedisQueueDAO.java)
- [redis-persistence/src/test/java/com/netflix/conductor/redis/dao/RedisExecutionDAOTest.java](redis-persistence/src/test/java/com/netflix/conductor/redis/dao/RedisExecutionDAOTest.java)
- [scheduler/core/src/main/java/io/orkes/conductor/scheduler/config/SchedulerOssConfiguration.java](scheduler/core/src/main/java/io/orkes/conductor/scheduler/config/SchedulerOssConfiguration.java)
- [scheduler/core/src/main/java/io/orkes/conductor/scheduler/listener/ScheduleChangeListener.java](scheduler/core/src/main/java/io/orkes/conductor/scheduler/listener/ScheduleChangeListener.java)
- [scheduler/core/src/main/java/io/orkes/conductor/scheduler/listener/ScheduleChangeListenerStub.java](scheduler/core/src/main/java/io/orkes/conductor/scheduler/listener/ScheduleChangeListenerStub.java)
- [scheduler/core/src/main/java/io/orkes/conductor/scheduler/service/SchedulerService.java](scheduler/core/src/main/java/io/orkes/conductor/scheduler/service/SchedulerService.java)
- [scheduler/core/src/test/java/io/orkes/conductor/scheduler/service/SchedulerServiceTest.java](scheduler/core/src/test/java/io/orkes/conductor/scheduler/service/SchedulerServiceTest.java)
- [scheduler/core/src/testFixtures/java/io/orkes/conductor/scheduler/service/AbstractSchedulerServiceIntegrationTest.java](scheduler/core/src/testFixtures/java/io/orkes/conductor/scheduler/service/AbstractSchedulerServiceIntegrationTest.java)
- [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/config/SqliteConfiguration.java](sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/config/SqliteConfiguration.java)
- [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/config/SqliteProperties.java](sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/config/SqliteProperties.java)
- [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/dao/SqliteBaseDAO.java](sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/dao/SqliteBaseDAO.java)
- [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/dao/SqliteExecutionDAO.java](sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/dao/SqliteExecutionDAO.java)
- [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/dao/SqliteIndexDAO.java](sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/dao/SqliteIndexDAO.java)
- [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/dao/SqlitePollDataDAO.java](sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/dao/SqlitePollDataDAO.java)
- [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/dao/SqliteQueueDAO.java](sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/dao/SqliteQueueDAO.java)
- [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/util/ExecuteFunction.java](sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/util/ExecuteFunction.java)
- [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/util/Query.java](sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/util/Query.java)
- [sqlite-persistence/src/test/java/com/netflix/conductor/sqlite/dao/SqliteExecutionDAOTest.java](sqlite-persistence/src/test/java/com/netflix/conductor/sqlite/dao/SqliteExecutionDAOTest.java)
- [sqlite-persistence/src/test/java/com/netflix/conductor/sqlite/dao/SqlitePollDataTest.java](sqlite-persistence/src/test/java/com/netflix/conductor/sqlite/dao/SqlitePollDataTest.java)
- [sqlite-persistence/src/test/java/com/netflix/conductor/sqlite/dao/SqliteQueueDAOTest.java](sqlite-persistence/src/test/java/com/netflix/conductor/sqlite/dao/SqliteQueueDAOTest.java)

</details>



The Conductor Scheduler subsystem provides a time-based trigger mechanism for workflows. To support production-grade reliability, the scheduler utilizes pluggable persistence backends to store cron-based schedules and execution state. This ensures that schedules are maintained across server restarts and can be managed via the REST API.

## Pluggable Persistence Backends

Conductor supports multiple database technologies for scheduler persistence. These backends are implemented as separate modules and are selected at runtime via Spring Boot's conditional configuration based on the `conductor.db.type` property.

### Supported Backends

The following modules provide the DAO implementations for different databases:

| Backend | Module | Description |
| :--- | :--- | :--- |
| **Redis** | `redis-persistence` | High-performance, in-memory persistence using `JedisProxy` [redis-persistence/src/main/java/com/netflix/conductor/redis/dao/RedisExecutionDAO.java:66-72](). |
| **Postgres** | `postgres-persistence` | Relational persistence using PostgreSQL with Flyway migrations [postgres-persistence/src/main/java/com/netflix/conductor/postgres/config/PostgresConfiguration.java:61-83](). |
| **MySQL** | `mysql-persistence` | Relational persistence using MySQL. |
| **Cassandra** | `cassandra-persistence` | Distributed NoSQL persistence using the Datastax driver [cassandra-persistence/src/main/java/com/netflix/conductor/cassandra/config/CassandraConfiguration.java:48-67](). |
| **SQLite** | `sqlite-persistence` | Local file-based persistence using WAL mode for concurrency [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/config/SqliteConfiguration.java:69-92](). |

### Data Flow and Architecture

The scheduler core interacts with the persistence layer through the `SchedulerDAO` interface. The `SchedulerService` coordinates between the API layer and the DAO to manage the lifecycle of a `WorkflowSchedule`.

Title: Scheduler Persistence Data Flow
```mermaid
graph TD
    subgraph "API Layer"
        REST["SchedulerResource"]
    end

    subgraph "Service Layer"
        SS["SchedulerService"]
    end

    subgraph "Persistence Layer (Pluggable)"
        SDAO["SchedulerDAO Interface"]
        RP["RedisExecutionDAO"]
        PP["PostgresExecutionDAO"]
        CP["CassandraExecutionDAO"]
        SP["SqliteExecutionDAO"]
    end

    REST --> SS
    SS --> SDAO
    SDAO --> RP
    SDAO --> PP
    SDAO --> CP
    SDAO --> SP
```
Sources: [scheduler/core/src/main/java/io/orkes/conductor/scheduler/service/SchedulerService.java:1-50](), [postgres-persistence/src/main/java/com/netflix/conductor/postgres/dao/PostgresExecutionDAO.java:48-50](), [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/dao/SqliteExecutionDAO.java:48-50]()

## Configuration and Properties

The scheduler and its persistence layers are configured via specific properties classes and standard Spring Boot `application.properties`.

### Key Configuration Properties

Configuration is managed through Spring's `@EnableConfigurationProperties` and `@ConditionalOnProperty` annotations.

| Property | Class | Description |
| :--- | :--- | :--- |
| `conductor.db.type` | N/A | Global switch for persistence type (e.g., `postgres`, `redis`, `sqlite`) [postgres-persistence/src/main/java/com/netflix/conductor/postgres/config/PostgresConfiguration.java:44]() |
| `conductor.postgres.*` | `PostgresProperties` | PostgreSQL specific settings like schema and experimental notify [postgres-persistence/src/main/java/com/netflix/conductor/postgres/config/PostgresProperties.java:1-30]() |
| `conductor.sqlite.*` | `SqliteProperties` | SQLite specific settings [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/config/SqliteProperties.java:1-25]() |
| `conductor.redis.*` | `RedisProperties` | Redis TTL and connection settings [redis-persistence/src/main/java/com/netflix/conductor/redis/config/RedisProperties.java:1-30]() |

Sources: [postgres-persistence/src/main/java/com/netflix/conductor/postgres/config/PostgresConfiguration.java:43-48](), [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/config/SqliteConfiguration.java:52-57](), [redis-persistence/src/main/java/com/netflix/conductor/redis/dao/RedisExecutionDAO.java:70-74]()

## Spring Conditional Configuration

Conductor uses Spring Boot's conditional bean registration to instantiate the correct persistence backend at runtime. This prevents multiple DAO beans from conflicting.

### Implementation Pattern

Each persistence module contains a configuration class (e.g., `PostgresConfiguration`, `SqliteConfiguration`) that uses `@ConditionalOnProperty` to activate only when its specific database type is selected.

Title: Persistence Backend Activation
```mermaid
classDiagram
    class PostgresConfiguration {
        +flywayForPrimaryDb() Flyway
        +postgresExecutionDAO() PostgresExecutionDAO
    }
    class SqliteConfiguration {
        +initializeSqlite() void
        +sqliteExecutionDAO() SqliteExecutionDAO
    }
    class RedisExecutionDAO {
        <<Component>>
    }

    PostgresConfiguration ..> PostgresExecutionDAO : "@ConditionalOnProperty(name=\"conductor.db.type\", havingValue=\"postgres\")"
    SqliteConfiguration ..> SqliteExecutionDAO : "@ConditionalOnProperty(name=\"conductor.db.type\", havingValue=\"sqlite\")"
    RedisExecutionDAO ..> AnyRedisCondition : "@Conditional(AnyRedisCondition.class)"

    style PostgresConfiguration stroke-dasharray: 5 5
    style SqliteConfiguration stroke-dasharray: 5 5
```

### Database Initialization and Migrations

For RDBMS backends, Conductor utilizes Flyway to manage schema versioning.
- **PostgreSQL**: Loads migrations from `db/migration_postgres` [postgres-persistence/src/main/java/com/netflix/conductor/postgres/config/PostgresConfiguration.java:65]().
- **SQLite**: Loads migrations from `db/migration_sqlite` and optimizes the connection using `PRAGMA journal_mode=WAL` and `PRAGMA busy_timeout=30000` [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/config/SqliteConfiguration.java:74-99]().
- **Redis**: Uses key-family constants like `SCHEDULED_TASKS` and `WORKFLOW_DEF_TO_WORKFLOWS` to organize data within the key-value store [redis-persistence/src/main/java/com/netflix/conductor/redis/dao/RedisExecutionDAO.java:51-62]().

Sources: [postgres-persistence/src/main/java/com/netflix/conductor/postgres/config/PostgresConfiguration.java:61-83](), [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/config/SqliteConfiguration.java:69-107](), [redis-persistence/src/main/java/com/netflix/conductor/redis/dao/RedisExecutionDAO.java:51-62]()

---

# Page: AI and LLM Integration

# AI and LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai/README.md](ai/README.md)
- [ai/build.gradle](ai/build.gradle)
- [ai/examples/README.md](ai/examples/README.md)
- [ai/src/main/java/org/conductoross/conductor/ai/AIModel.java](ai/src/main/java/org/conductoross/conductor/ai/AIModel.java)
- [ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java](ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java)
- [ai/src/main/java/org/conductoross/conductor/ai/ModelConfiguration.java](ai/src/main/java/org/conductoross/conductor/ai/ModelConfiguration.java)
- [ai/src/main/java/org/conductoross/conductor/ai/document/HttpDocumentLoader.java](ai/src/main/java/org/conductoross/conductor/ai/document/HttpDocumentLoader.java)
- [ai/src/main/java/org/conductoross/conductor/ai/http/AIHttpClients.java](ai/src/main/java/org/conductoross/conductor/ai/http/AIHttpClients.java)
- [ai/src/main/java/org/conductoross/conductor/ai/mcp/MCPService.java](ai/src/main/java/org/conductoross/conductor/ai/mcp/MCPService.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/anthropic/Anthropic.java](ai/src/main/java/org/conductoross/conductor/ai/providers/anthropic/Anthropic.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/anthropic/AnthropicChatModel.java](ai/src/main/java/org/conductoross/conductor/ai/providers/anthropic/AnthropicChatModel.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/anthropic/AnthropicChatOptions.java](ai/src/main/java/org/conductoross/conductor/ai/providers/anthropic/AnthropicChatOptions.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/anthropic/api/AnthropicMessagesApi.java](ai/src/main/java/org/conductoross/conductor/ai/providers/anthropic/api/AnthropicMessagesApi.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/gemini/GeminiVertex.java](ai/src/main/java/org/conductoross/conductor/ai/providers/gemini/GeminiVertex.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/gemini/GeminiVideoModel.java](ai/src/main/java/org/conductoross/conductor/ai/providers/gemini/GeminiVideoModel.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/litellm/LiteLLM.java](ai/src/main/java/org/conductoross/conductor/ai/providers/litellm/LiteLLM.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/litellm/LiteLLMConfiguration.java](ai/src/main/java/org/conductoross/conductor/ai/providers/litellm/LiteLLMConfiguration.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/openai/OpenAI.java](ai/src/main/java/org/conductoross/conductor/ai/providers/openai/OpenAI.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/openai/OpenAIVideoModel.java](ai/src/main/java/org/conductoross/conductor/ai/providers/openai/OpenAIVideoModel.java)
- [ai/src/main/java/org/conductoross/conductor/ai/tasks/mapper/ChatCompleteTaskMapper.java](ai/src/main/java/org/conductoross/conductor/ai/tasks/mapper/ChatCompleteTaskMapper.java)
- [ai/src/main/java/org/conductoross/conductor/ai/vectordb/pinecone/PineconeDB.java](ai/src/main/java/org/conductoross/conductor/ai/vectordb/pinecone/PineconeDB.java)
- [ai/src/main/java/org/conductoross/conductor/ai/video/Video.java](ai/src/main/java/org/conductoross/conductor/ai/video/Video.java)
- [ai/src/test/java/org/conductoross/conductor/ai/LLMHelperChatCompleteTest.java](ai/src/test/java/org/conductoross/conductor/ai/LLMHelperChatCompleteTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/integration/AIModelIntegrationTest.java](ai/src/test/java/org/conductoross/conductor/ai/integration/AIModelIntegrationTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/mapper/AIModelTaskMapperPreviousResponseIdTest.java](ai/src/test/java/org/conductoross/conductor/ai/mapper/AIModelTaskMapperPreviousResponseIdTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/providers/anthropic/AnthropicAdaptiveThinkingTest.java](ai/src/test/java/org/conductoross/conductor/ai/providers/anthropic/AnthropicAdaptiveThinkingTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/providers/anthropic/AnthropicChatModelMediaTest.java](ai/src/test/java/org/conductoross/conductor/ai/providers/anthropic/AnthropicChatModelMediaTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/providers/anthropic/AnthropicTest.java](ai/src/test/java/org/conductoross/conductor/ai/providers/anthropic/AnthropicTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/tasks/worker/LLMWorkersTest.java](ai/src/test/java/org/conductoross/conductor/ai/tasks/worker/LLMWorkersTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/video/VideoMemoryTest.java](ai/src/test/java/org/conductoross/conductor/ai/video/VideoMemoryTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/video/VideoProviderMemoryTest.java](ai/src/test/java/org/conductoross/conductor/ai/video/VideoProviderMemoryTest.java)
- [build.gradle](build.gradle)
- [common/build.gradle](common/build.gradle)
- [common/src/main/java/org/conductoross/conductor/common/JsonSchemaValidator.java](common/src/main/java/org/conductoross/conductor/common/JsonSchemaValidator.java)
- [common/src/test/java/com/netflix/conductor/common/config/TestObjectMapperConfiguration.java](common/src/test/java/com/netflix/conductor/common/config/TestObjectMapperConfiguration.java)
- [core/build.gradle](core/build.gradle)
- [dependencies.gradle](dependencies.gradle)
- [grpc/build.gradle](grpc/build.gradle)
- [mkdocs.yml](mkdocs.yml)
- [redis-api/build.gradle](redis-api/build.gradle)
- [rest/build.gradle](rest/build.gradle)
- [server/build.gradle](server/build.gradle)
- [server/src/main/resources/application.properties](server/src/main/resources/application.properties)
- [settings.gradle](settings.gradle)
- [test-harness/build.gradle](test-harness/build.gradle)
- [test-harness/src/test/java/com/netflix/conductor/test/integration/ai/AIReasoningEndToEndTest.java](test-harness/src/test/java/com/netflix/conductor/test/integration/ai/AIReasoningEndToEndTest.java)

</details>



The Conductor AI module provides native orchestration capabilities for Large Language Models (LLMs), Vector Databases, and Agentic runtimes. It allows developers to build complex AI-native workflows by treating LLM interactions, embedding generation, semantic searches, and agent execution as standard task types within a Conductor workflow.

The module leverages `spring-ai` [dependencies.gradle:91-91]() and [ai/build.gradle:74-79]() to provide a unified interface for interacting with diverse AI providers while managing state, retries, and token usage tracking at the orchestration layer.

### Core Architecture

The AI module is integrated into the Conductor engine as a set of system tasks and workers. The `LLMHelper` [ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java:86-86]() class serves as the primary bridge between Conductor task execution and the underlying AI models, handling prompt variable replacement [ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java:122-124](), media storage, and token logging.

**AI Integration Flow**

This diagram illustrates how a workflow task definition is translated into an LLM provider request through the internal AI module components.

| Component | Code Entity | Role |
|-----------|-------------|------|
| **AI Task Type** | `LLM_CHAT_COMPLETE` | System task identifier for chat completions |
| **Model Bridge** | `AIModel` | Interface for provider-specific logic (e.g., `OpenAI`, `Anthropic`) |
| **Helper** | `LLMHelper` | Orchestrates model calls, variable substitution, and logging |
| **Agent Runtime** | `AgentSpan` | Embedded runtime for agentic execution and A2A protocol |

#### System Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space (Workflow Def)"
        WD["Workflow Definition"]
        LLM_TASK["LLM_CHAT_COMPLETE Task"]
        AGENT_TASK["AGENT Task"]
    end

    subgraph "Code Entity Space (Conductor AI Module)"
        LH["LLMHelper"]
        AIM["AIModel (Interface)"]
        ASR["AgentSpan Runtime"]
        AC["AgentCompiler"]
        OAI["OpenAI / Anthropic / Gemini"]
    end

    WD --> LLM_TASK
    WD --> AGENT_TASK
    LLM_TASK -- "chatComplete()" --> LH
    AGENT_TASK -- "execute()" --> ASR
    ASR -- "compile()" --> AC
    LH -- "getChatModel()" --> AIM
    AIM -- "Implementation" --> OAI
```
Sources: [ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java:111-120](), [ai/src/main/java/org/conductoross/conductor/ai/AIModel.java:27-27](), [server/build.gradle:22-25](), [settings.gradle:16-17]()

---

### LLM Providers and Task Types

Conductor supports a wide array of LLM providers including OpenAI, Anthropic, Google Gemini, AWS Bedrock, Mistral AI, and LiteLLM [ai/build.gradle:74-79](). These integrations are exposed through specialized system tasks:

*   **`LLM_CHAT_COMPLETE`**: For multi-turn conversations, tool calling, and reasoning [ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java:111-116]().
*   **`GENERATE_IMAGE` / `GENERATE_VIDEO`**: For multimodal content generation [ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java:143-148]().
*   **`LLM_GENERATE_EMBEDDINGS`**: For converting text into vector representations.

For details on input schemas, supported models, and provider-specific configurations, see [LLM Providers and Task Types](#14.1).

---

### Vector Databases and MCP Integration

To support Retrieval-Augmented Generation (RAG), the AI module includes support for vector storage and the Model Context Protocol (MCP).

*   **Vector DBs**: Built-in support for `pgvector` (Postgres), Pinecone, MongoDB Atlas, and a local `sqlite-vec` extension [ai/build.gradle:100-108]().
*   **MCP**: Integration with Model Context Protocol servers via `MCPService` [ai/src/main/java/org/conductoross/conductor/ai/mcp/MCPService.java:16-16](), enabling discovery and execution of external tools.
*   **SQL Integration**: A specialized JDBC worker allows workflows to interact with structured data as part of the reasoning chain.

#### Vector and Tooling Integration
```mermaid
graph LR
    subgraph "Conductor AI"
        MS["MCPService"]
        VDB["VectorDB (Interface)"]
    end

    subgraph "External Providers"
        MCPS["MCP Server"]
        PC["Pinecone / MongoDB"]
        PGV["pgvector (Postgres)"]
    end

    MS -- "Call Tool" --> MCPS
    VDB -- "Search/Index" --> PC
    VDB -- "Vector Ops" --> PGV
```
Sources: [ai/src/main/java/org/conductoross/conductor/ai/mcp/MCPService.java:44-44](), [ai/build.gradle:98-108](), [dependencies.gradle:93-98]()

For details on vector search tasks and MCP tool calling, see [Vector Databases and MCP Integration](#14.2).

---

### AgentSpan: Embedded Agent Runtime

`AgentSpan` is an embedded runtime within Conductor that facilitates high-level agent orchestration. It introduces the `AgentConfig` model, which is transformed into executable `WorkflowDef` structures by the `AgentCompiler`.

*   **A2A Protocol**: Support for Agent-to-Agent communication, allowing agents to call other agents as tools.
*   **Skill Management**: Dynamic discovery and binding of capabilities to agents.
*   **Guardrails**: Execution-time safety checks and input/output validation.

The `conductor-agentspan` module is activated via configuration and provides REST controllers for agent management [server/build.gradle:23-25]().

For details on agent compilation, skills, and the A2A protocol, see [AgentSpan: Embedded Agent Runtime and A2A Protocol](#14.3).

---

### Token Usage and Logging

The `LLMHelper` captures token usage metrics (prompt, completion, and total tokens) for every execution [ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java:129-137](). This data is passed to a `tokenUsageLogger` [ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java:139-139]() to enable monitoring, cost tracking, and quota management across all AI tasks.

Sources: [ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java:129-141](), [ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java:159-168]()

---

# Page: LLM Providers and Task Types

# LLM Providers and Task Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai/README.md](ai/README.md)
- [ai/build.gradle](ai/build.gradle)
- [ai/examples/README.md](ai/examples/README.md)
- [ai/src/main/java/org/conductoross/conductor/ai/AIModel.java](ai/src/main/java/org/conductoross/conductor/ai/AIModel.java)
- [ai/src/main/java/org/conductoross/conductor/ai/ModelConfiguration.java](ai/src/main/java/org/conductoross/conductor/ai/ModelConfiguration.java)
- [ai/src/main/java/org/conductoross/conductor/ai/document/HttpDocumentLoader.java](ai/src/main/java/org/conductoross/conductor/ai/document/HttpDocumentLoader.java)
- [ai/src/main/java/org/conductoross/conductor/ai/http/AIHttpClientConfiguration.java](ai/src/main/java/org/conductoross/conductor/ai/http/AIHttpClientConfiguration.java)
- [ai/src/main/java/org/conductoross/conductor/ai/http/AIHttpClientProperties.java](ai/src/main/java/org/conductoross/conductor/ai/http/AIHttpClientProperties.java)
- [ai/src/main/java/org/conductoross/conductor/ai/http/AIHttpClients.java](ai/src/main/java/org/conductoross/conductor/ai/http/AIHttpClients.java)
- [ai/src/main/java/org/conductoross/conductor/ai/http/RetryInterceptor.java](ai/src/main/java/org/conductoross/conductor/ai/http/RetryInterceptor.java)
- [ai/src/main/java/org/conductoross/conductor/ai/mcp/MCPService.java](ai/src/main/java/org/conductoross/conductor/ai/mcp/MCPService.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/anthropic/Anthropic.java](ai/src/main/java/org/conductoross/conductor/ai/providers/anthropic/Anthropic.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/anthropic/AnthropicChatModel.java](ai/src/main/java/org/conductoross/conductor/ai/providers/anthropic/AnthropicChatModel.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/anthropic/AnthropicChatOptions.java](ai/src/main/java/org/conductoross/conductor/ai/providers/anthropic/AnthropicChatOptions.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/anthropic/api/AnthropicMessagesApi.java](ai/src/main/java/org/conductoross/conductor/ai/providers/anthropic/api/AnthropicMessagesApi.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/gemini/GeminiChatModel.java](ai/src/main/java/org/conductoross/conductor/ai/providers/gemini/GeminiChatModel.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/gemini/GeminiVertex.java](ai/src/main/java/org/conductoross/conductor/ai/providers/gemini/GeminiVertex.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/gemini/GeminiVideoModel.java](ai/src/main/java/org/conductoross/conductor/ai/providers/gemini/GeminiVideoModel.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/gemini/api/GeminiApi.java](ai/src/main/java/org/conductoross/conductor/ai/providers/gemini/api/GeminiApi.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/huggingface/HuggingFace.java](ai/src/main/java/org/conductoross/conductor/ai/providers/huggingface/HuggingFace.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/huggingface/HuggingFaceConfiguration.java](ai/src/main/java/org/conductoross/conductor/ai/providers/huggingface/HuggingFaceConfiguration.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/litellm/LiteLLM.java](ai/src/main/java/org/conductoross/conductor/ai/providers/litellm/LiteLLM.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/litellm/LiteLLMConfiguration.java](ai/src/main/java/org/conductoross/conductor/ai/providers/litellm/LiteLLMConfiguration.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/openai/OpenAI.java](ai/src/main/java/org/conductoross/conductor/ai/providers/openai/OpenAI.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/openai/OpenAIVideoModel.java](ai/src/main/java/org/conductoross/conductor/ai/providers/openai/OpenAIVideoModel.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/openai/api/OpenAIResponsesApi.java](ai/src/main/java/org/conductoross/conductor/ai/providers/openai/api/OpenAIResponsesApi.java)
- [ai/src/main/java/org/conductoross/conductor/ai/tasks/mapper/AIModelTaskMapper.java](ai/src/main/java/org/conductoross/conductor/ai/tasks/mapper/AIModelTaskMapper.java)
- [ai/src/main/java/org/conductoross/conductor/ai/tasks/mapper/ChatCompleteTaskMapper.java](ai/src/main/java/org/conductoross/conductor/ai/tasks/mapper/ChatCompleteTaskMapper.java)
- [ai/src/main/java/org/conductoross/conductor/ai/vectordb/pinecone/PineconeDB.java](ai/src/main/java/org/conductoross/conductor/ai/vectordb/pinecone/PineconeDB.java)
- [ai/src/main/java/org/conductoross/conductor/ai/video/Video.java](ai/src/main/java/org/conductoross/conductor/ai/video/Video.java)
- [ai/src/test/java/org/conductoross/conductor/ai/LLMHelperChatCompleteTest.java](ai/src/test/java/org/conductoross/conductor/ai/LLMHelperChatCompleteTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/integration/AIModelIntegrationTest.java](ai/src/test/java/org/conductoross/conductor/ai/integration/AIModelIntegrationTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/mapper/AIModelTaskMapperPreviousResponseIdTest.java](ai/src/test/java/org/conductoross/conductor/ai/mapper/AIModelTaskMapperPreviousResponseIdTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/models/ToolSpecTest.java](ai/src/test/java/org/conductoross/conductor/ai/models/ToolSpecTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/providers/anthropic/AnthropicAdaptiveThinkingTest.java](ai/src/test/java/org/conductoross/conductor/ai/providers/anthropic/AnthropicAdaptiveThinkingTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/providers/anthropic/AnthropicChatModelMediaTest.java](ai/src/test/java/org/conductoross/conductor/ai/providers/anthropic/AnthropicChatModelMediaTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/providers/anthropic/AnthropicTest.java](ai/src/test/java/org/conductoross/conductor/ai/providers/anthropic/AnthropicTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/providers/azureopenai/AzureOpenAITest.java](ai/src/test/java/org/conductoross/conductor/ai/providers/azureopenai/AzureOpenAITest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/providers/gemini/GeminiChatModelMediaTest.java](ai/src/test/java/org/conductoross/conductor/ai/providers/gemini/GeminiChatModelMediaTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/providers/gemini/GeminiChatModelReasoningTest.java](ai/src/test/java/org/conductoross/conductor/ai/providers/gemini/GeminiChatModelReasoningTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/providers/huggingface/HuggingFaceConfigurationTest.java](ai/src/test/java/org/conductoross/conductor/ai/providers/huggingface/HuggingFaceConfigurationTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/providers/huggingface/HuggingFaceTest.java](ai/src/test/java/org/conductoross/conductor/ai/providers/huggingface/HuggingFaceTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/providers/openai/OpenAITest.java](ai/src/test/java/org/conductoross/conductor/ai/providers/openai/OpenAITest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/tasks/worker/LLMWorkersTest.java](ai/src/test/java/org/conductoross/conductor/ai/tasks/worker/LLMWorkersTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/video/VideoMemoryTest.java](ai/src/test/java/org/conductoross/conductor/ai/video/VideoMemoryTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/video/VideoProviderMemoryTest.java](ai/src/test/java/org/conductoross/conductor/ai/video/VideoProviderMemoryTest.java)
- [test-harness/src/test/java/com/netflix/conductor/test/integration/ai/AIReasoningEndToEndTest.java](test-harness/src/test/java/com/netflix/conductor/test/integration/ai/AIReasoningEndToEndTest.java)
- [ui-next/src/pages/definition/EditorPanel/HeadActionButtons.tsx](ui-next/src/pages/definition/EditorPanel/HeadActionButtons.tsx)
- [ui-next/src/pages/definition/EditorPanel/TaskFormTab/forms/AgentTaskForm.tsx](ui-next/src/pages/definition/EditorPanel/TaskFormTab/forms/AgentTaskForm.tsx)
- [ui-next/src/pages/definition/EditorPanel/TaskFormTab/forms/ConductorFlexibleAutoCompleteVariables.tsx](ui-next/src/pages/definition/EditorPanel/TaskFormTab/forms/ConductorFlexibleAutoCompleteVariables.tsx)
- [ui-next/src/pages/definition/EditorPanel/TaskFormTab/forms/GenerateAudioTaskForm.tsx](ui-next/src/pages/definition/EditorPanel/TaskFormTab/forms/GenerateAudioTaskForm.tsx)
- [ui-next/src/pages/definition/EditorPanel/TaskFormTab/forms/GenerateImageTaskForm.tsx](ui-next/src/pages/definition/EditorPanel/TaskFormTab/forms/GenerateImageTaskForm.tsx)
- [ui-next/src/pages/definition/EditorPanel/TaskFormTab/forms/GenerateVideoTaskForm.tsx](ui-next/src/pages/definition/EditorPanel/TaskFormTab/forms/GenerateVideoTaskForm.tsx)
- [ui-next/src/pages/definition/EditorPanel/TaskFormTab/forms/LLMChatCompleteTaskForm.tsx](ui-next/src/pages/definition/EditorPanel/TaskFormTab/forms/LLMChatCompleteTaskForm.tsx)
- [ui-next/src/pages/definition/EditorPanel/TaskFormTab/forms/LLMIndexDocumentTaskForm.tsx](ui-next/src/pages/definition/EditorPanel/TaskFormTab/forms/LLMIndexDocumentTaskForm.tsx)
- [ui-next/src/pages/definition/EditorPanel/TaskFormTab/forms/LLMSearchEmbeddingsTaskForm.tsx](ui-next/src/pages/definition/EditorPanel/TaskFormTab/forms/LLMSearchEmbeddingsTaskForm.tsx)
- [ui-next/src/pages/definition/errorInspector/state/types.ts](ui-next/src/pages/definition/errorInspector/state/types.ts)

</details>



The Conductor AI module integrates microservices orchestration with Large Language Models (LLMs) and Vector Databases. It provides a suite of built-in system tasks that abstract the complexities of provider-specific APIs (like OpenAI, Anthropic, or Gemini) into standard workflow components. This allows developers to build AI-native workflows that handle multi-turn conversations, media generation, and semantic search without writing custom worker code for each provider [ai/README.md:1-4]().

## Supported LLM Providers

Conductor supports a broad ecosystem of LLM providers through the `AIModel` interface [ai/src/main/java/org/conductoross/conductor/ai/AIModel.java:19-19](). These integrations are implemented using a mix of `spring-ai` and provider-specific REST clients based on OkHttp for advanced features like reasoning and thinking tokens [ai/src/main/java/org/conductoross/conductor/ai/providers/anthropic/AnthropicChatModel.java:54-63]().

| Provider | Chat | Embeddings | Image Gen | Audio Gen | Video Gen | Key Models |
|:---|:---:|:---:|:---:|:---:|:---:|:---|
| **OpenAI** | ✅ | ✅ | ✅ | ✅ | ✅ | GPT-4o, DALL-E-3, Sora-2 [ai/src/main/java/org/conductoross/conductor/ai/providers/openai/OpenAI.java:47-64]() |
| **Anthropic** | ✅ | ❌ | ❌ | ❌ | ❌ | Claude 3.5 Sonnet, Claude 4 [ai/src/main/java/org/conductoross/conductor/ai/providers/anthropic/Anthropic.java:34-42]() |
| **Google Gemini** | ✅ | ✅ | ✅ | ✅ | ✅ | Gemini 2.5 Flash, Imagen, Veo [ai/src/main/java/org/conductoross/conductor/ai/providers/gemini/GeminiVertex.java:49-60]() |
| **AWS Bedrock** | ✅ | ✅ | ❌ | ❌ | ❌ | Claude 3.x, Llama 3.x [ai/README.md:25-25]() |
| **Mistral AI** | ✅ | ✅ | ❌ | ❌ | ❌ | Mistral Large, Mixtral [ai/README.md:26-26]() |
| **Azure OpenAI** | ✅ | ✅ | ✅ | ❌ | ❌ | GPT-4o, DALL-E-3 [ai/README.md:24-24]() |
| **Ollama** | ✅ | ✅ | ❌ | ❌ | ❌ | Llama 3.x (Local) [ai/README.md:31-31]() |
| **Grok** | ✅ | ❌ | ❌ | ❌ | ❌ | Grok-3 [ai/README.md:28-28]() |

**Sources:** [ai/README.md:17-33](), [ai/build.gradle:74-80](), [ai/src/main/java/org/conductoross/conductor/ai/providers/openai/OpenAI.java:47-64]()

## AI Task Types

AI tasks in Conductor are registered as system tasks. The module provides specialized mappers and workers to handle the lifecycle of these tasks, including the translation of generic Conductor `Task` objects into provider-specific payloads.

### Core AI Tasks

| Task Name | Task Type | Purpose |
|:---|:---|:---|
| `LLM_CHAT_COMPLETE` | `LLM_CHAT_COMPLETE` | Multi-turn conversational AI with tool calling [ai/README.md:69-71]() |
| `LLM_TEXT_COMPLETE` | `LLM_TEXT_COMPLETE` | Single prompt text completion [ai/README.md:106-108]() |
| `LLM_GENERATE_EMBEDDINGS`| `LLM_GENERATE_EMBEDDINGS` | Convert text to vector vectors [ai/README.md:129-131]() |
| `GENERATE_IMAGE` | `GENERATE_IMAGE` | Text-to-image generation [ai/README.md:149-151]() |
| `GENERATE_AUDIO` | `GENERATE_AUDIO` | Text-to-speech synthesis [ai/README.md:56-56]() |
| `GENERATE_VIDEO` | `GENERATE_VIDEO` | Text/Image-to-video (Asynchronous) [ai/README.md:57-57]() |

**Sources:** [ai/README.md:48-65](), [ai/src/main/java/org/conductoross/conductor/ai/tasks/mapper/ChatCompleteTaskMapper.java:36-36]()

## Implementation and Data Flow

Conductor uses a shared `OkHttpClient` for all AI provider calls, configured with generous timeouts (default 600s read timeout) to accommodate long-running reasoning and generation tasks [ai/src/main/java/org/conductoross/conductor/ai/http/AIHttpClientProperties.java:33-59]().

### AI Entity Mapping
This diagram bridges the "Natural Language Space" (user prompts) to the "Code Entity Space" (classes and interfaces).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Chat Message"]
        B["Image Generation Prompt"]
    end

    subgraph "Code Entity Space"
        direction TB
        C["ChatCompletion (DTO)"] -- "encapsulates" --> D["AIModel (Interface)"]
        D -- "implemented by" --> E["OpenAI"]
        D -- "implemented by" --> F["Anthropic"]
        D -- "implemented by" --> G["GeminiVertex"]
        
        E -- "calls" --> E1["OpenAIResponsesApi"]
        F -- "calls" --> F1["AnthropicMessagesApi"]
        G -- "calls" --> G1["GeminiApi"]
    end

    A --> C
    B --> C
```
**Sources:** [ai/src/main/java/org/conductoross/conductor/ai/AIModel.java:19-19](), [ai/src/main/java/org/conductoross/conductor/ai/providers/openai/OpenAI.java:53-57](), [ai/src/main/java/org/conductoross/conductor/ai/providers/anthropic/Anthropic.java:50-53](), [ai/src/main/java/org/conductoross/conductor/ai/providers/gemini/GeminiChatModel.java:46-53]()

### Chat Completion Data Flow
The following sequence shows how `LLM_CHAT_COMPLETE` handles multi-turn logic and provider abstraction.

```mermaid
sequenceDiagram
    participant WE as "WorkflowExecutor"
    participant CTM as "ChatCompleteTaskMapper"
    participant AM as "AIModel Implementation"
    participant CM as "ChatModel (Spring AI Adapter)"
    participant API as "Provider REST API"

    WE->>CTM: getMappedTasks(workflow, taskDef)
    CTM->>CTM: buildMessages(history, currentPrompt)
    WE->>AM: getChatOptions(ChatCompletion)
    AM-->>WE: return AnthropicChatOptions/OpenAIResponsesChatOptions
    WE->>CM: call(Prompt)
    CM->>API: POST /v1/messages (via OkHttp)
    API-->>CM: MessagesResponse
    CM-->>WE: ChatResponse (Standardized)
```
**Sources:** [ai/src/main/java/org/conductoross/conductor/ai/tasks/mapper/ChatCompleteTaskMapper.java:36-60](), [ai/src/main/java/org/conductoross/conductor/ai/providers/anthropic/AnthropicChatModel.java:66-74](), [ai/src/main/java/org/conductoross/conductor/ai/providers/gemini/GeminiChatModel.java:56-170]()

## Input/Output Schemas

### LLM_CHAT_COMPLETE
This task supports advanced features like "Thinking" (reasoning) tokens and Tool Calling [ai/README.md:69-92]().

**Inputs:**
* `llmProvider` (String, Required): Provider name (e.g., `openai`, `anthropic`) [ai/README.md:77-77]().
* `messages` (Array, Required): Conversation history [ai/README.md:79-79]().
* `thinkingTokenLimit` (Integer, Optional): Token budget for internal reasoning (Anthropic/Gemini) [ai/README.md:88-88]().
* `tools` (Array, Optional): List of `ToolSpec` objects for function calling [ai/src/main/java/org/conductoross/conductor/ai/model/ToolSpec.java:23-23]().

**Outputs:**
* `result` (String): The generated text [ai/README.md:97-97]().
* `reasoning` (String): Internal thoughts/reasoning if supported and requested [ai/src/test/java/com/netflix/conductor/test/integration/ai/AIReasoningEndToEndTest.java:141-143]().
* `tokenUsed` (Integer): Total token count [ai/README.md:99-99]().

### GENERATE_IMAGE
**Inputs:** [ai/README.md:153-162]()
* `prompt` (String, Required): Description of the image.
* `width` / `height` (Integer, Optional): Dimensions.
* `aspectRatio` (String, Optional): e.g., `16:9`.

**Outputs:** [ai/README.md:165-168]()
* `media` (Array): List of `Media` objects containing `url` or `b64Json`.

## Advanced Provider Features

### Anthropic Thinking Mode
Anthropic models support a `thinking` block. If `thinkingTokenLimit` is provided in the input, Conductor configures the `AnthropicChatOptions` with `thinking.type.adaptive` or `thinking.type.enabled` depending on the model version [ai/src/main/java/org/conductoross/conductor/ai/providers/anthropic/AnthropicChatModel.java:117-136]().

### Assistant Prefill
Anthropic models (Claude 4.6+) do not support assistant message prefill. Conductor's `Anthropic` provider explicitly declares `supportsAssistantPrefill() = false` to prevent the `ChatCompleteTaskMapper` from injecting trailing assistant messages in loops [ai/src/main/java/org/conductoross/conductor/ai/providers/anthropic/Anthropic.java:73-74]().

**Sources:** [ai/src/main/java/org/conductoross/conductor/ai/providers/anthropic/Anthropic.java:34-149](), [ai/src/main/java/org/conductoross/conductor/ai/providers/openai/OpenAI.java:47-150](), [ai/src/main/java/org/conductoross/conductor/ai/http/AIHttpClientConfiguration.java:31-56]()

---

# Page: Vector Databases and MCP Integration

# Vector Databases and MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ai/README.md](ai/README.md)
- [ai/build.gradle](ai/build.gradle)
- [ai/examples/README.md](ai/examples/README.md)
- [ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java](ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java)
- [ai/src/main/java/org/conductoross/conductor/ai/ModelConfiguration.java](ai/src/main/java/org/conductoross/conductor/ai/ModelConfiguration.java)
- [ai/src/main/java/org/conductoross/conductor/ai/http/AIHttpClients.java](ai/src/main/java/org/conductoross/conductor/ai/http/AIHttpClients.java)
- [ai/src/main/java/org/conductoross/conductor/ai/mcp/MCPService.java](ai/src/main/java/org/conductoross/conductor/ai/mcp/MCPService.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/gemini/GeminiVertex.java](ai/src/main/java/org/conductoross/conductor/ai/providers/gemini/GeminiVertex.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/gemini/GeminiVideoModel.java](ai/src/main/java/org/conductoross/conductor/ai/providers/gemini/GeminiVideoModel.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/litellm/LiteLLM.java](ai/src/main/java/org/conductoross/conductor/ai/providers/litellm/LiteLLM.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/litellm/LiteLLMConfiguration.java](ai/src/main/java/org/conductoross/conductor/ai/providers/litellm/LiteLLMConfiguration.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/openai/OpenAI.java](ai/src/main/java/org/conductoross/conductor/ai/providers/openai/OpenAI.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/openai/OpenAIVideoModel.java](ai/src/main/java/org/conductoross/conductor/ai/providers/openai/OpenAIVideoModel.java)
- [ai/src/main/java/org/conductoross/conductor/ai/vectordb/pinecone/PineconeDB.java](ai/src/main/java/org/conductoross/conductor/ai/vectordb/pinecone/PineconeDB.java)
- [ai/src/main/java/org/conductoross/conductor/ai/video/Video.java](ai/src/main/java/org/conductoross/conductor/ai/video/Video.java)
- [ai/src/test/java/org/conductoross/conductor/ai/video/VideoMemoryTest.java](ai/src/test/java/org/conductoross/conductor/ai/video/VideoMemoryTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/video/VideoProviderMemoryTest.java](ai/src/test/java/org/conductoross/conductor/ai/video/VideoProviderMemoryTest.java)
- [build.gradle](build.gradle)
- [common/build.gradle](common/build.gradle)
- [common/src/main/java/org/conductoross/conductor/common/JsonSchemaValidator.java](common/src/main/java/org/conductoross/conductor/common/JsonSchemaValidator.java)
- [common/src/test/java/com/netflix/conductor/common/config/TestObjectMapperConfiguration.java](common/src/test/java/com/netflix/conductor/common/config/TestObjectMapperConfiguration.java)
- [core/build.gradle](core/build.gradle)
- [dependencies.gradle](dependencies.gradle)
- [grpc/build.gradle](grpc/build.gradle)
- [mkdocs.yml](mkdocs.yml)
- [redis-api/build.gradle](redis-api/build.gradle)
- [rest/build.gradle](rest/build.gradle)
- [server/build.gradle](server/build.gradle)
- [server/src/main/resources/application.properties](server/src/main/resources/application.properties)
- [settings.gradle](settings.gradle)
- [test-harness/build.gradle](test-harness/build.gradle)
- [ui-next/src/components/features/flow/components/RichAddTaskMenu/QuickAddMenu.tsx](ui-next/src/components/features/flow/components/RichAddTaskMenu/QuickAddMenu.tsx)
- [ui-next/src/components/features/flow/components/RichAddTaskMenu/iconsForTaskTypes.ts](ui-next/src/components/features/flow/components/RichAddTaskMenu/iconsForTaskTypes.ts)
- [ui-next/src/components/features/flow/components/RichAddTaskMenu/state/actions.ts](ui-next/src/components/features/flow/components/RichAddTaskMenu/state/actions.ts)
- [ui-next/src/components/features/flow/components/RichAddTaskMenu/taskGenerator.ts](ui-next/src/components/features/flow/components/RichAddTaskMenu/taskGenerator.ts)
- [ui-next/src/components/features/flow/components/shapes/TaskCard/CardIcon.jsx](ui-next/src/components/features/flow/components/shapes/TaskCard/CardIcon.jsx)
- [ui-next/src/components/features/flow/components/shapes/TaskCard/CardLabel.jsx](ui-next/src/components/features/flow/components/shapes/TaskCard/CardLabel.jsx)
- [ui-next/src/components/features/flow/components/shapes/TaskCard/TaskCard.tsx](ui-next/src/components/features/flow/components/shapes/TaskCard/TaskCard.tsx)
- [ui-next/src/components/integrationIconMap.ts](ui-next/src/components/integrationIconMap.ts)
- [ui-next/src/pages/definition/EditorPanel/TaskFormTab/TaskFormContent.tsx](ui-next/src/pages/definition/EditorPanel/TaskFormTab/TaskFormContent.tsx)
- [ui-next/src/pages/definition/EditorPanel/TaskFormTab/forms/MCPTaskForm.tsx](ui-next/src/pages/definition/EditorPanel/TaskFormTab/forms/MCPTaskForm.tsx)
- [ui-next/src/types/Integrations.ts](ui-next/src/types/Integrations.ts)
- [ui-next/src/types/TaskType.ts](ui-next/src/types/TaskType.ts)

</details>



This page documents Conductor's integration with Vector Databases for Retrieval-Augmented Generation (RAG) patterns, the Model Context Protocol (MCP) for tool discovery and execution, and the specialized JDBC worker for relational data access within AI workflows.

## Vector Database Integration

Conductor provides system tasks to interact with vector databases, enabling workflows to index text data as embeddings and perform similarity searches. This is primarily handled via the `LLM_INDEX_TEXT` and `LLM_SEARCH_INDEX` task types [ui-next/src/pages/definition/EditorPanel/TaskFormTab/TaskFormContent.tsx:174-179]().

### Implementation and Data Flow

The `LLMHelper` class serves as the central orchestration point for embedding generation and vector operations [ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java:86-109](). When a vector task is executed, Conductor utilizes the `generateEmbeddings` method to convert text into numerical vectors using the configured LLM provider [ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java:143-164]().

### Supported Providers
Conductor supports multiple vector database backends, integrated via the AI module:
*   **pgvector**: Leverages PostgreSQL's vector extension for storing and querying embeddings [dependencies.gradle:94]().
*   **Pinecone**: A managed cloud-native vector database supported via the `PineconeDB` implementation [ai/src/main/java/org/conductoross/conductor/ai/vectordb/pinecone/PineconeDB.java:1-20]() and `pinecone` client [dependencies.gradle:98]().
*   **MongoDB Atlas**: Utilizes MongoDB's vector search capabilities [dependencies.gradle:93]().

**Vector Task Data Flow**

```mermaid
graph TD
    subgraph "Conductor Engine"
        A["WorkflowExecutor"] --> B["LLM_INDEX_TEXT Task"]
        A --> C["LLM_SEARCH_INDEX Task"]
    end

    subgraph "AI Module (LLMHelper)"
        B --> D["generateEmbeddings()"]
        C --> D
        D --> E["LLM Provider (OpenAI/Anthropic)"]
    end

    subgraph "Vector Storage"
        B --> F["Vector Store Interface"]
        C --> F
        F --> G["pgvector"]
        F --> H["Pinecone"]
        F --> I["MongoDB Atlas"]
    end

    E -- "Returns Float Vector" --> D
    D -- "Vector Data" --> F
```
Sources: [ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java:143-164](), [ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java:86-109](), [dependencies.gradle:93-98]()

---

## MCP Integration (Model Context Protocol)

Conductor integrates with the Model Context Protocol (MCP) to allow LLMs to interact with external tools and data sources dynamically. This integration is exposed through two primary task types: `LIST_MCP_TOOLS` and `CALL_MCP_TOOL` [ui-next/src/pages/definition/EditorPanel/TaskFormTab/TaskFormContent.tsx:194-197]().

### MCP Task Components
*   **LIST_MCP_TOOLS**: Queries an MCP server to discover available function specifications (schemas) that an LLM can invoke.
*   **CALL_MCP_TOOL**: Executes a specific tool on an MCP server using parameters typically generated by an LLM during a `CHAT_COMPLETE` task.

The `MCPService` manages the lifecycle of MCP server connections and tool invocations [ai/src/main/java/org/conductoross/conductor/ai/mcp/MCPService.java:1-25]().

**Natural Language to Code Entity Space: MCP Execution**

| System Concept | Code Entity / Symbol | Role |
| :--- | :--- | :--- |
| Tool Definition | `org.conductoross.conductor.ai.model.ToolSpec` | Defines the schema and metadata for an MCP tool [ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java:39]() |
| Tool Execution | `org.conductoross.conductor.ai.model.ToolCall` | Represents a specific invocation request for a tool [ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java:38]() |
| MCP Service | `org.conductoross.conductor.ai.mcp.MCPService` | Core service for managing MCP server interactions [ai/src/main/java/org/conductoross/conductor/ai/mcp/MCPService.java:1-25]() |
| UI Form | `CallMcpToolTaskForm` | React component for configuring MCP tool calls [ui-next/src/pages/definition/EditorPanel/TaskFormTab/TaskFormContent.tsx:49]() |

Sources: [ai/src/main/java/org/conductoross/conductor/ai/LLMHelper.java:32-40](), [ui-next/src/pages/definition/EditorPanel/TaskFormTab/TaskFormContent.tsx:48-49](), [dependencies.gradle:96]()

---

## JDBC Worker

The `JDBC` worker is a specialized worker that allows workflows to execute synchronous SQL queries against registered relational databases [ui-next/src/pages/definition/EditorPanel/TaskFormTab/TaskFormContent.tsx:161](). This is often used in AI pipelines to fetch context for prompts or to persist LLM-generated structured data.

### Core Components

*   **JDBC Task Type**: Identified in the UI and engine as `JDBC` [ui-next/src/types/TaskType.ts:1-20]().
*   **JDBCTaskForm**: The React-based configuration interface for defining SQL queries and connection parameters [ui-next/src/pages/definition/EditorPanel/TaskFormTab/TaskFormContent.tsx:18]().
*   **JDBC Drivers**: Supported drivers include Postgres [dependencies.gradle:34](), MySQL [server/build.gradle:47](), and SQLite [dependencies.gradle:95]().

### JDBC Execution Logic

The system facilitates interaction with various relational backends:
1.  **Postgres**: Integrated via the `conductor-postgres-persistence` module [server/build.gradle:46]() and the `revPostgres` driver [dependencies.gradle:34]().
2.  **SQLite**: Often used for local testing or lightweight indexing, configured via `conductor.db.type=sqlite` [server/src/main/resources/application.properties:17]().
3.  **MySQL**: Supported via the `conductor-mysql-persistence` module [server/build.gradle:47]().

**JDBC Worker Architecture**

```mermaid
graph LR
    subgraph "UI/Configuration Layer"
        A["JDBCTaskForm"] -- "defines" --> B["WorkflowTask (type: JDBC)"]
    end

    subgraph "Server Layer"
        B -- "scheduled by" --> C["WorkflowExecutor"]
        C -- "delegates to" --> D["JDBC Module"]
    end

    subgraph "Persistence/Drivers"
        D -- "SQL Query" --> E["PostgreSQL Driver"]
        D -- "SQL Query" --> F["MySQL Driver"]
        D -- "SQL Query" --> G["SQLite Driver"]
    end

    E -- "Result Set" --> D
    F -- "Result Set" --> D
    G -- "Result Set" --> D
    D -- "JSON Output" --> C
```

### Configuration
Relational databases are configured in `application.properties`. For example, SQLite is configured with specific WAL modes and busy timeouts [server/src/main/resources/application.properties:16](). Persistence for AI-related metadata can be isolated to specific backends like Postgres or MySQL by setting `conductor.db.type` [server/src/main/resources/application.properties:17]().

**Code Entity Mapping: JDBC Integration**

| Code Symbol | File Path | Responsibility |
| :--- | :--- | :--- |
| `TaskType.JDBC` | `ui-next/src/types/TaskType.ts` | Enum constant for identifying JDBC tasks. |
| `JDBCTaskForm` | `ui-next/src/pages/definition/EditorPanel/TaskFormTab/forms/index.ts` | Form component for SQL task definition. |
| `revPostgres` | `dependencies.gradle:34` | Version pin for the PostgreSQL JDBC driver. |
| `sqliteJdbc` | `dependencies.gradle:95` | Version pin for the SQLite JDBC driver. |

Sources: [server/build.gradle:46-48](), [dependencies.gradle:34-95](), [server/src/main/resources/application.properties:16-17](), [ui-next/src/pages/definition/EditorPanel/TaskFormTab/TaskFormContent.tsx:160-162]()

---

# Page: AgentSpan: Embedded Agent Runtime and A2A Protocol

# AgentSpan: Embedded Agent Runtime and A2A Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentspan/src/main/java/org/conductoross/conductor/ai/agentspan/runtime/compiler/GuardrailCompiler.java](agentspan/src/main/java/org/conductoross/conductor/ai/agentspan/runtime/compiler/GuardrailCompiler.java)
- [agentspan/src/main/java/org/conductoross/conductor/ai/agentspan/runtime/service/AgentService.java](agentspan/src/main/java/org/conductoross/conductor/ai/agentspan/runtime/service/AgentService.java)
- [agentspan/src/main/java/org/conductoross/conductor/ai/agentspan/runtime/util/JavaScriptBuilder.java](agentspan/src/main/java/org/conductoross/conductor/ai/agentspan/runtime/util/JavaScriptBuilder.java)
- [agentspan/src/test/java/org/conductoross/conductor/ai/agentspan/runtime/compiler/GuardrailCompilerTest.java](agentspan/src/test/java/org/conductoross/conductor/ai/agentspan/runtime/compiler/GuardrailCompilerTest.java)
- [agentspan/src/test/java/org/conductoross/conductor/ai/agentspan/runtime/compiler/GuardrailToolCallShortCircuitScriptTest.java](agentspan/src/test/java/org/conductoross/conductor/ai/agentspan/runtime/compiler/GuardrailToolCallShortCircuitScriptTest.java)
- [agentspan/src/test/java/org/conductoross/conductor/ai/agentspan/runtime/compiler/Issue1323GuardrailToolCallBindingTest.java](agentspan/src/test/java/org/conductoross/conductor/ai/agentspan/runtime/compiler/Issue1323GuardrailToolCallBindingTest.java)
- [agentspan/src/test/java/org/conductoross/conductor/ai/agentspan/runtime/compiler/WorkerRuntimeMetadataTest.java](agentspan/src/test/java/org/conductoross/conductor/ai/agentspan/runtime/compiler/WorkerRuntimeMetadataTest.java)
- [agentspan/src/test/java/org/conductoross/conductor/ai/agentspan/runtime/util/Issue1323GuardrailToolCallMisfireTest.java](agentspan/src/test/java/org/conductoross/conductor/ai/agentspan/runtime/util/Issue1323GuardrailToolCallMisfireTest.java)
- [ai/README.md](ai/README.md)
- [ai/build.gradle](ai/build.gradle)
- [ai/examples/README.md](ai/examples/README.md)
- [ai/src/main/java/org/conductoross/conductor/ai/ModelConfiguration.java](ai/src/main/java/org/conductoross/conductor/ai/ModelConfiguration.java)
- [ai/src/main/java/org/conductoross/conductor/ai/http/AIHttpClients.java](ai/src/main/java/org/conductoross/conductor/ai/http/AIHttpClients.java)
- [ai/src/main/java/org/conductoross/conductor/ai/mcp/MCPService.java](ai/src/main/java/org/conductoross/conductor/ai/mcp/MCPService.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/gemini/GeminiVertex.java](ai/src/main/java/org/conductoross/conductor/ai/providers/gemini/GeminiVertex.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/gemini/GeminiVideoModel.java](ai/src/main/java/org/conductoross/conductor/ai/providers/gemini/GeminiVideoModel.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/litellm/LiteLLM.java](ai/src/main/java/org/conductoross/conductor/ai/providers/litellm/LiteLLM.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/litellm/LiteLLMConfiguration.java](ai/src/main/java/org/conductoross/conductor/ai/providers/litellm/LiteLLMConfiguration.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/openai/OpenAI.java](ai/src/main/java/org/conductoross/conductor/ai/providers/openai/OpenAI.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/openai/OpenAIVideoModel.java](ai/src/main/java/org/conductoross/conductor/ai/providers/openai/OpenAIVideoModel.java)
- [ai/src/main/java/org/conductoross/conductor/ai/tasks/worker/A2AWorkers.java](ai/src/main/java/org/conductoross/conductor/ai/tasks/worker/A2AWorkers.java)
- [ai/src/main/java/org/conductoross/conductor/ai/vectordb/pinecone/PineconeDB.java](ai/src/main/java/org/conductoross/conductor/ai/vectordb/pinecone/PineconeDB.java)
- [ai/src/main/java/org/conductoross/conductor/ai/video/Video.java](ai/src/main/java/org/conductoross/conductor/ai/video/Video.java)
- [ai/src/test/java/org/conductoross/conductor/ai/a2a/A2AAgentWorkerTest.java](ai/src/test/java/org/conductoross/conductor/ai/a2a/A2AAgentWorkerTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/a2a/A2AEndToEndTest.java](ai/src/test/java/org/conductoross/conductor/ai/a2a/A2AEndToEndTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/a2a/A2AWorkerTestSupport.java](ai/src/test/java/org/conductoross/conductor/ai/a2a/A2AWorkerTestSupport.java)
- [ai/src/test/java/org/conductoross/conductor/ai/tasks/worker/A2AWorkersTest.java](ai/src/test/java/org/conductoross/conductor/ai/tasks/worker/A2AWorkersTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/video/VideoMemoryTest.java](ai/src/test/java/org/conductoross/conductor/ai/video/VideoMemoryTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/video/VideoProviderMemoryTest.java](ai/src/test/java/org/conductoross/conductor/ai/video/VideoProviderMemoryTest.java)
- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskType.java](common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskType.java)
- [common/src/main/java/org/conductoross/conductor/core/execution/tasks/TaskCancellationHandler.java](common/src/main/java/org/conductoross/conductor/core/execution/tasks/TaskCancellationHandler.java)
- [core/src/main/java/org/conductoross/conductor/core/execution/tasks/annotated/AnnotatedWorkflowSystemTask.java](core/src/main/java/org/conductoross/conductor/core/execution/tasks/annotated/AnnotatedWorkflowSystemTask.java)
- [core/src/test/java/org/conductoross/conductor/core/execution/tasks/annotated/TestAnnotatedWorkflowSystemTask.java](core/src/test/java/org/conductoross/conductor/core/execution/tasks/annotated/TestAnnotatedWorkflowSystemTask.java)
- [grpc/src/main/proto/model/taskresult.proto](grpc/src/main/proto/model/taskresult.proto)
- [postgres-persistence/src/main/java/com/netflix/conductor/postgres/util/PostgresIndexQueryBuilder.java](postgres-persistence/src/main/java/com/netflix/conductor/postgres/util/PostgresIndexQueryBuilder.java)
- [postgres-persistence/src/test/java/com/netflix/conductor/postgres/util/PostgresIndexQueryBuilderTest.java](postgres-persistence/src/test/java/com/netflix/conductor/postgres/util/PostgresIndexQueryBuilderTest.java)
- [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/util/SqliteIndexQueryBuilder.java](sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/util/SqliteIndexQueryBuilder.java)
- [sqlite-persistence/src/test/java/com/netflix/conductor/sqlite/dao/SqliteIndexDAOTest.java](sqlite-persistence/src/test/java/com/netflix/conductor/sqlite/dao/SqliteIndexDAOTest.java)
- [sqlite-persistence/src/test/java/com/netflix/conductor/sqlite/util/SqliteIndexQueryBuilderTest.java](sqlite-persistence/src/test/java/com/netflix/conductor/sqlite/util/SqliteIndexQueryBuilderTest.java)
- [test-harness/src/test/java/com/netflix/conductor/test/integration/agent/AgentSpanRegistrationEndToEndTest.java](test-harness/src/test/java/com/netflix/conductor/test/integration/agent/AgentSpanRegistrationEndToEndTest.java)
- [test-harness/src/test/java/com/netflix/conductor/test/integration/agent/ConductorAgentEndToEndTest.java](test-harness/src/test/java/com/netflix/conductor/test/integration/agent/ConductorAgentEndToEndTest.java)

</details>



AgentSpan is the embedded runtime environment within Conductor designed to execute, manage, and orchestrate AI agents. It bridges the gap between high-level agent configurations and the underlying Conductor workflow engine by compiling agentic behaviors into executable `WorkflowDef` structures. Furthermore, it implements the **Agent-to-Agent (A2A)** protocol, allowing Conductor-hosted agents to interact with external agents and exposing them via standardized interfaces.

## 1. Agent Runtime Architecture

The AgentSpan runtime operates as a layer above the core orchestration engine. It utilizes the `AgentCompiler` to transform declarative `AgentConfig` objects into standard Conductor `WorkflowDef` objects. This allows agents to benefit from the engine's native scalability, retries, and state management.

### Data Flow: Configuration to Execution

```mermaid
graph TD
    subgraph "Natural Language & Config Space"
        A["AgentConfig (JSON/YAML)"] --> B["AgentCompiler"]
    end

    subgraph "Code Entity Space"
        B --> C["WorkflowDef (Generated)"]
        C --> D["WorkflowExecutor"]
        D --> E["AGENT TaskType"]
        E --> F["A2AWorkers (AnnotatedSystemTaskWorker)"]
    end

    subgraph "Execution Output"
        F --> G["Remote Agent (via A2A)"]
        F --> H["Internal LLM Task"]
    end
```
**Sources:** `ai/src/main/java/org/conductoross/conductor/ai/tasks/worker/A2AWorkers.java:72-75`(), `common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskType.java:55-57`()

## 2. AgentCompiler and Skill Management

The `AgentCompiler` is responsible for interpreting an agent's definition, including its tools (skills), guardrails, and model configurations.

*   **Skill Management:** Skills are mapped to Conductor task types. These can be `SIMPLE` workers, `HTTP` tasks, or specialized AI tasks like `CALL_MCP_TOOL`.
*   **Guardrails:** The `GuardrailCompiler` injects logic into the workflow to validate inputs and outputs. It often uses `INLINE` tasks with JavaScript evaluation to enforce safety or formatting constraints [agentspan/src/main/java/org/conductoross/conductor/ai/agentspan/runtime/compiler/GuardrailCompiler.java:15-30]().
*   **Multi-Agent Orchestration:** Agents can call other agents using the `AGENT` task type, enabling hierarchical or collaborative multi-agent patterns.

**Sources:** `agentspan/src/main/java/org/conductoross/conductor/ai/agentspan/runtime/compiler/GuardrailCompiler.java`(), `agentspan/src/main/java/org/conductoross/conductor/ai/agentspan/runtime/util/JavaScriptBuilder.java`()

## 3. A2A (Agent-to-Agent) Protocol

The A2A protocol provides a standardized way for agents to communicate regardless of their underlying implementation. Conductor implements this via the `A2AWorkers` class, which handles the `AGENT`, `GET_AGENT_CARD`, and `CANCEL_AGENT` task types.

### Key Task Types

| Task Type | Class/Method | Description |
| :--- | :--- | :--- |
| `AGENT` | `A2AWorkers.agent()` | Executes a call to a remote or local agent. Supports long-polling and SSE streaming. |
| `GET_AGENT_CARD` | `A2AWorkers.getAgentCard()` | Retrieves the "Agent Card" (metadata/capabilities) from a remote endpoint. |
| `CANCEL_AGENT` | `A2AWorkers.cancelAgent()` | Signals a remote agent to terminate a specific execution. |

**Sources:** `ai/src/main/java/org/conductoross/conductor/ai/tasks/worker/A2AWorkers.java:118-155`(), `common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskType.java:89-91`()

### Implementation Detail: A2AWorkers
The `A2AWorkers` class is an `AnnotatedSystemTaskWorker` that acts as a bridge to the `A2AService`. It handles the complexities of asynchronous communication, including push-notification callbacks for long-running agent tasks [ai/src/main/java/org/conductoross/conductor/ai/tasks/worker/A2AWorkers.java:72-88]().

## 4. Multi-Agent Orchestration and Guardrails

AgentSpan supports complex orchestration patterns where a "Supervisor" agent coordinates multiple "Sub-agents". 

### Guardrail Execution Flow
Guardrails are implemented using a short-circuit pattern. If a guardrail task (typically a `JSON_JQ_TRANSFORM` or `INLINE` task) detects a violation, the `WorkflowExecutor` can route the workflow to a terminal state or a retry loop.

```mermaid
sequenceDiagram
    participant W as WorkflowExecutor
    participant G as Guardrail (Inline Task)
    participant A as Agent (LLM Task)
    
    W->>G: Execute Input Guardrail
    alt Validation Passed
        G-->>W: Success
        W->>A: Execute Agent Logic
        A-->>W: LLM Response
        W->>G: Execute Output Guardrail
    else Validation Failed
        G-->>W: FAILED_WITH_TERMINAL_ERROR
    end
```
**Sources:** `agentspan/src/main/java/org/conductoross/conductor/ai/agentspan/runtime/compiler/GuardrailCompiler.java`(), `core/src/main/java/org/conductoross/conductor/core/execution/tasks/annotated/AnnotatedWorkflowSystemTask.java:128-132`()

## 5. Persistence and Indexing for Agents

Agents are indexed specifically to allow for hierarchical searching. The `PostgresIndexQueryBuilder` and `SqliteIndexQueryBuilder` include logic to handle the `classifier=agent` filter, which enables the UI to display agent hierarchies correctly.

*   **Recursive Queries:** In Postgres, a `WITH RECURSIVE` query is used to fetch agent children below their parents using the `agentHierarchy` field [postgres-persistence/src/main/java/com/netflix/conductor/postgres/util/PostgresIndexQueryBuilder.java:53-69]().
*   **Fields:** Standard indexed fields for agents include `workflow_id`, `classifier`, and `parent_workflow_id` [sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/util/SqliteIndexQueryBuilder.java:42-55]().

**Sources:** `postgres-persistence/src/main/java/com/netflix/conductor/postgres/util/PostgresIndexQueryBuilder.java`(), `sqlite-persistence/src/main/java/com/netflix/conductor/sqlite/util/SqliteIndexQueryBuilder.java`()

## 6. REST API for Agent Management

The runtime exposes endpoints for managing the agent lifecycle:

1.  **Registration:** `POST /api/agents` - Compiles the `AgentConfig` and registers the resulting `WorkflowDef`.
2.  **Execution:** `POST /api/agents/{name}/execute` - Starts a workflow instance classified as an agent.
3.  **Card Retrieval:** `GET /api/agents/{name}/card` - Returns the `AgentCard` for the specified agent.

**Sources:** `agentspan/src/main/java/org/conductoross/conductor/ai/agentspan/runtime/service/AgentService.java`(), `ai/src/main/java/org/conductoross/conductor/ai/tasks/worker/A2AWorkers.java:118-126`()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ai/README.md](ai/README.md)
- [ai/build.gradle](ai/build.gradle)
- [ai/examples/README.md](ai/examples/README.md)
- [ai/src/main/java/org/conductoross/conductor/ai/ModelConfiguration.java](ai/src/main/java/org/conductoross/conductor/ai/ModelConfiguration.java)
- [ai/src/main/java/org/conductoross/conductor/ai/http/AIHttpClients.java](ai/src/main/java/org/conductoross/conductor/ai/http/AIHttpClients.java)
- [ai/src/main/java/org/conductoross/conductor/ai/mcp/MCPService.java](ai/src/main/java/org/conductoross/conductor/ai/mcp/MCPService.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/gemini/GeminiVertex.java](ai/src/main/java/org/conductoross/conductor/ai/providers/gemini/GeminiVertex.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/gemini/GeminiVideoModel.java](ai/src/main/java/org/conductoross/conductor/ai/providers/gemini/GeminiVideoModel.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/litellm/LiteLLM.java](ai/src/main/java/org/conductoross/conductor/ai/providers/litellm/LiteLLM.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/litellm/LiteLLMConfiguration.java](ai/src/main/java/org/conductoross/conductor/ai/providers/litellm/LiteLLMConfiguration.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/openai/OpenAI.java](ai/src/main/java/org/conductoross/conductor/ai/providers/openai/OpenAI.java)
- [ai/src/main/java/org/conductoross/conductor/ai/providers/openai/OpenAIVideoModel.java](ai/src/main/java/org/conductoross/conductor/ai/providers/openai/OpenAIVideoModel.java)
- [ai/src/main/java/org/conductoross/conductor/ai/vectordb/pinecone/PineconeDB.java](ai/src/main/java/org/conductoross/conductor/ai/vectordb/pinecone/PineconeDB.java)
- [ai/src/main/java/org/conductoross/conductor/ai/video/Video.java](ai/src/main/java/org/conductoross/conductor/ai/video/Video.java)
- [ai/src/test/java/org/conductoross/conductor/ai/video/VideoMemoryTest.java](ai/src/test/java/org/conductoross/conductor/ai/video/VideoMemoryTest.java)
- [ai/src/test/java/org/conductoross/conductor/ai/video/VideoProviderMemoryTest.java](ai/src/test/java/org/conductoross/conductor/ai/video/VideoProviderMemoryTest.java)
- [common/src/main/java/com/netflix/conductor/common/metadata/tasks/Task.java](common/src/main/java/com/netflix/conductor/common/metadata/tasks/Task.java)
- [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java](common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java)
- [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java](common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java)
- [common/src/main/java/com/netflix/conductor/common/run/TaskSummary.java](common/src/main/java/com/netflix/conductor/common/run/TaskSummary.java)
- [common/src/main/java/com/netflix/conductor/common/run/Workflow.java](common/src/main/java/com/netflix/conductor/common/run/Workflow.java)
- [common/src/main/java/com/netflix/conductor/common/run/WorkflowSummary.java](common/src/main/java/com/netflix/conductor/common/run/WorkflowSummary.java)
- [common/src/test/java/com/netflix/conductor/common/workflow/WorkflowDefValidatorTest.java](common/src/test/java/com/netflix/conductor/common/workflow/WorkflowDefValidatorTest.java)
- [core/src/main/java/com/netflix/conductor/core/execution/AsyncSystemTaskExecutor.java](core/src/main/java/com/netflix/conductor/core/execution/AsyncSystemTaskExecutor.java)
- [core/src/main/java/com/netflix/conductor/core/execution/DeciderService.java](core/src/main/java/com/netflix/conductor/core/execution/DeciderService.java)
- [core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutor.java](core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutor.java)
- [core/src/main/java/com/netflix/conductor/core/execution/tasks/WorkflowSystemTask.java](core/src/main/java/com/netflix/conductor/core/execution/tasks/WorkflowSystemTask.java)
- [core/src/main/java/com/netflix/conductor/core/reconciliation/WorkflowReconciler.java](core/src/main/java/com/netflix/conductor/core/reconciliation/WorkflowReconciler.java)
- [core/src/main/java/com/netflix/conductor/core/reconciliation/WorkflowSweeper.java](core/src/main/java/com/netflix/conductor/core/reconciliation/WorkflowSweeper.java)
- [core/src/main/java/com/netflix/conductor/dao/ExecutionDAO.java](core/src/main/java/com/netflix/conductor/dao/ExecutionDAO.java)
- [core/src/main/java/com/netflix/conductor/dao/IndexDAO.java](core/src/main/java/com/netflix/conductor/dao/IndexDAO.java)
- [core/src/main/java/com/netflix/conductor/service/ExecutionLockService.java](core/src/main/java/com/netflix/conductor/service/ExecutionLockService.java)
- [core/src/main/java/com/netflix/conductor/service/ExecutionService.java](core/src/main/java/com/netflix/conductor/service/ExecutionService.java)
- [core/src/main/java/org/conductoross/conductor/core/execution/SweeperProperties.java](core/src/main/java/org/conductoross/conductor/core/execution/SweeperProperties.java)
- [core/src/main/java/org/conductoross/conductor/core/execution/WorkflowSweeper.java](core/src/main/java/org/conductoross/conductor/core/execution/WorkflowSweeper.java)
- [core/src/test/groovy/com/netflix/conductor/core/execution/AsyncSystemTaskExecutorTest.groovy](core/src/test/groovy/com/netflix/conductor/core/execution/AsyncSystemTaskExecutorTest.groovy)
- [core/src/test/java/com/netflix/conductor/core/execution/TestDeciderOutcomes.java](core/src/test/java/com/netflix/conductor/core/execution/TestDeciderOutcomes.java)
- [core/src/test/java/com/netflix/conductor/core/execution/TestDeciderService.java](core/src/test/java/com/netflix/conductor/core/execution/TestDeciderService.java)
- [core/src/test/java/com/netflix/conductor/core/execution/TestWorkflowExecutor.java](core/src/test/java/com/netflix/conductor/core/execution/TestWorkflowExecutor.java)
- [core/src/test/java/com/netflix/conductor/core/reconciliation/TestWorkflowSweeper.java](core/src/test/java/com/netflix/conductor/core/reconciliation/TestWorkflowSweeper.java)
- [core/src/test/java/com/netflix/conductor/dao/ExecutionDAOTest.java](core/src/test/java/com/netflix/conductor/dao/ExecutionDAOTest.java)
- [core/src/test/java/com/netflix/conductor/service/ExecutionServiceTest.java](core/src/test/java/com/netflix/conductor/service/ExecutionServiceTest.java)
- [core/src/test/java/org/conductoross/conductor/core/execution/WorkflowSweeperTest.java](core/src/test/java/org/conductoross/conductor/core/execution/WorkflowSweeperTest.java)
- [docker/README.md](docker/README.md)
- [docker/docker-compose.yaml](docker/docker-compose.yaml)
- [docker/server/Dockerfile](docker/server/Dockerfile)
- [docker/server/bin/startup.sh](docker/server/bin/startup.sh)
- [docker/server/config/config-mysql.properties](docker/server/config/config-mysql.properties)
- [docker/server/config/config-postgres.properties](docker/server/config/config-postgres.properties)
- [docker/server/config/config-redis.properties](docker/server/config/config-redis.properties)
- [docker/server/config/config.properties](docker/server/config/config.properties)
- [docker/ui/Dockerfile](docker/ui/Dockerfile)
- [docker/ui/README.md](docker/ui/README.md)
- [docs/design/2026-07-09-lock-contention-decider-requeue.md](docs/design/2026-07-09-lock-contention-decider-requeue.md)
- [docs/devguide/how-tos/Workflows/handling-errors.md](docs/devguide/how-tos/Workflows/handling-errors.md)
- [docs/documentation/configuration/workflowdef/index.md](docs/documentation/configuration/workflowdef/index.md)
- [es7-persistence/src/main/resources/mappings_docType_workflow.json](es7-persistence/src/main/resources/mappings_docType_workflow.json)
- [es8-persistence/src/main/resources/template_workflow.json](es8-persistence/src/main/resources/template_workflow.json)
- [grpc/src/main/java/com/netflix/conductor/grpc/AbstractProtoMapper.java](grpc/src/main/java/com/netflix/conductor/grpc/AbstractProtoMapper.java)
- [grpc/src/main/proto/model/startworkflowrequest.proto](grpc/src/main/proto/model/startworkflowrequest.proto)
- [grpc/src/main/proto/model/tasksummary.proto](grpc/src/main/proto/model/tasksummary.proto)
- [grpc/src/main/proto/model/workflow.proto](grpc/src/main/proto/model/workflow.proto)
- [grpc/src/main/proto/model/workflowdef.proto](grpc/src/main/proto/model/workflowdef.proto)
- [grpc/src/main/proto/model/workflowsummary.proto](grpc/src/main/proto/model/workflowsummary.proto)
- [grpc/src/main/proto/model/workflowtask.proto](grpc/src/main/proto/model/workflowtask.proto)
- [os-persistence-v3/src/main/resources/mappings_docType_workflow.json](os-persistence-v3/src/main/resources/mappings_docType_workflow.json)
- [server/src/main/java/com/netflix/conductor/Conductor.java](server/src/main/java/com/netflix/conductor/Conductor.java)
- [test-harness/src/test/groovy/com/netflix/conductor/test/integration/DynamicForkJoinLockContentionSpec.groovy](test-harness/src/test/groovy/com/netflix/conductor/test/integration/DynamicForkJoinLockContentionSpec.groovy)

</details>



This glossary provides technical definitions and code pointers for terms, jargon, and domain concepts specific to the Conductor codebase. It is intended to help onboarding engineers navigate the relationships between system architecture and the underlying Java implementation.

## Core Domain Entities

### Workflow
A "Workflow" is a stateful execution of a directed acyclic graph (DAG) of tasks. In the code, it exists in two forms: the definition (`WorkflowDef`) and the runtime instance (`WorkflowModel`).

*   **WorkflowDef**: The blueprint containing the metadata, version, and the list of `WorkflowTask` objects to be executed. [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java:36-55]()
*   **WorkflowModel**: The runtime state of a workflow execution, including its current status, input/output data, and the list of tasks executed so far. [core/src/main/java/com/netflix/conductor/model/WorkflowModel.java]()
*   **WorkflowTask**: A specific step within a `WorkflowDef`. It defines the task type, input parameters, and control flow logic (e.g., optional, retry logic). [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java:40-160]()

### Task
The fundamental unit of work. Tasks are either "System Tasks" (executed by the engine) or "Worker Tasks" (polled and executed by external clients).

*   **TaskDef**: The template for a task, defining its timeouts, retry counts, and rate limits. [common/src/main/java/com/netflix/conductor/common/metadata/tasks/TaskDef.java]()
*   **TaskModel**: The runtime instance of a task within a workflow. It tracks `startTime`, `endTime`, `status`, and `pollCount`. [core/src/main/java/com/netflix/conductor/model/TaskModel.java]()
*   **Task Status**: Defined by the `Task.Status` enum, indicating if a task is `IN_PROGRESS`, `COMPLETED`, `FAILED`, `TIMED_OUT`, or `SKIPPED`. [common/src/main/java/com/netflix/conductor/common/metadata/tasks/Task.java:36-73]()

### Natural Language to Code Entity Mapping: Workflow Lifecycle

The following diagram maps high-level workflow actions to the primary service methods and models that handle them.

**Diagram: "Workflow Lifecycle Mapping"**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Start Workflow"]
        B["Decide Next Step"]
        C["Update Task Result"]
    end

    subgraph "Code Entity Space"
        A --> START["WorkflowExecutor.startWorkflow(StartWorkflowInput)"]
        B --> DECIDE["DeciderService.decide(WorkflowModel)"]
        C --> UPDATE["WorkflowExecutor.updateTask(TaskResult)"]
        
        START -.-> WM["WorkflowModel"]
        DECIDE -.-> DO["DeciderOutcome"]
        UPDATE -.-> TM["TaskModel"]
    end
```
**Sources:** [core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutor.java:32-196](), [core/src/main/java/com/netflix/conductor/core/execution/DeciderService.java:104-125]()

---

## Orchestration Components

### Decider Service
The "brain" of Conductor. It evaluates the current state of a workflow against its definition to determine the next set of tasks to schedule or whether the workflow should transition to a terminal state.

*   **Decide Logic**: The `decide` method iterates through the workflow's tasks, checks for timeouts, and uses `TaskMappers` to generate new `TaskModel` instances. [core/src/main/java/com/netflix/conductor/core/execution/DeciderService.java:104-150]()
*   **DeciderOutcome**: A container object returned by the decider containing the list of tasks to be scheduled and tasks to be updated. [core/src/main/java/com/netflix/conductor/core/execution/DeciderService.java:130-131]()

### Workflow Executor
The operational interface for managing workflow lifecycles. It handles the persistence of state changes and coordination between the `DeciderService` and the `ExecutionDAO`.

*   **Key Functions**: `restart`, `retry`, `terminateWorkflow`, and `pauseWorkflow`. [core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutor.java:59-159]()
*   **Task Updates**: The `updateTask` method is the entry point for worker results, which then triggers a new "decide" loop. [core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutor.java:77-77]()

### Task Mapper
A component responsible for taking a `WorkflowTask` definition and mapping it to one or more `TaskModel` instances based on the current execution context.

*   **Implementations**: Different mappers exist for `DECISION`, `SWITCH`, `FORK`, and `JOIN` tasks. [core/src/test/java/com/netflix/conductor/core/execution/TestWorkflowExecutor.java:172-174]()

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **DAO** | Data Access Object. Interfaces for persisting metadata and execution state. | [core/src/main/java/com/netflix/conductor/dao/ExecutionDAO.java]() |
| **ExecutionDAOFacade** | A facade that coordinates between the primary `ExecutionDAO` and the `IndexDAO` for dual-writes. | [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java]() |
| **External Payload Storage** | A mechanism to store large JSON inputs/outputs in S3/GCS instead of the primary DB to prevent performance degradation. | [core/src/main/java/com/netflix/conductor/service/ExecutionService.java:58-58]() |
| **Indexing Backend** | The search engine (Elasticsearch or OpenSearch) used for workflow searching and historical analysis. | [docker/server/Dockerfile:15-15]() |
| **System Task** | A task executed internally by the Conductor server (e.g., HTTP, JSON_JQ, SUB_WORKFLOW). | [core/src/main/java/com/netflix/conductor/core/execution/tasks/WorkflowSystemTask.java]() |
| **ProtoMapper** | Logic used to convert between internal Java POJOs and gRPC/Protocol Buffer messages. | [grpc/src/main/java/com/netflix/conductor/grpc/AbstractProtoMapper.java:67-68]() |
| **Sweeper** | A background reconciliation process that identifies workflows that have stalled and re-queues them for evaluation. | [core/src/main/java/com/netflix/conductor/core/reconciliation/WorkflowSweeper.java:51-62]() |

---

## Agentic & AI Concepts

### AgentSpan
The embedded agent runtime in Conductor that allows defining autonomous agents that can think, act, and use tools.

*   **AgentConfig**: The configuration model for an agent, including its LLM provider, tools, and guardrails. [core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutor.java:18-20]()
*   **MCP (Model Context Protocol)**: A protocol used to discover and call tools (functions) from external servers. [README.md:92-107]()

### LLM Provider
A native integration with Large Language Model services (e.g., OpenAI, Anthropic, Gemini).

*   **OpenAI Implementation**: Handles chat completion requests and tool calling for OpenAI models. [ai/src/main/java/org/conductoross/conductor/ai/providers/openai/OpenAI.java]()

---

## Infrastructure and Build

### Build-time Backend Selection
Conductor allows selecting different persistence and indexing backends at build time using Gradle properties.

*   **Indexing Selection**: The `INDEXING_BACKEND` argument in the Dockerfile determines the search implementation included in the build. [docker/server/Dockerfile:15-15]()
*   **Docker Build**: Uses a multi-stage build to compile the Java server and the `ui-next` React application. [docker/server/Dockerfile:12-87]()

### Metrics and Monitoring
The system uses Micrometer for metrics collection, accessible via the `Monitors` class.

*   **Counters and Timers**: Used to track workflow execution time, task poll rates, and server errors. [core/src/main/java/com/netflix/conductor/metrics/Monitors.java]()

### Architecture to Code Entity Mapping: Persistence & Polling

This diagram shows how the `ExecutionService` interacts with the `QueueDAO` and `ExecutionDAOFacade` during the task polling lifecycle.

**Diagram: "Task Polling Data Flow"**
```mermaid
sequenceDiagram
    participant W as "Worker (SDK)"
    participant ES as "ExecutionService"
    participant Q as "QueueDAO"
    participant ED as "ExecutionDAOFacade"

    W->>ES: "poll(taskType, workerId)"
    ES->>Q: "pop(queueName, count, timeout)"
    Q-->>ES: "List<taskId>"
    loop For each taskId
        ES->>ED: "getTaskModel(taskId)"
        ED-->>ES: "TaskModel"
        ES->>ED: "exceedsInProgressLimit(taskModel)"
        Note over ES: "If limit exceeded, call queueDAO.postpone()"
    end
    ES-->>W: "List<Task>"
```
**Sources:** [core/src/main/java/com/netflix/conductor/service/ExecutionService.java:94-158](), [core/src/main/java/com/netflix/conductor/core/dal/ExecutionDAOFacade.java]()

---

**Sources:** [core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutor.java](), [core/src/main/java/com/netflix/conductor/core/execution/DeciderService.java](), [core/src/main/java/com/netflix/conductor/service/ExecutionService.java](), [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowDef.java](), [common/src/main/java/com/netflix/conductor/common/metadata/workflow/WorkflowTask.java](), [docker/server/Dockerfile](), [core/src/main/java/com/netflix/conductor/core/reconciliation/WorkflowSweeper.java]()