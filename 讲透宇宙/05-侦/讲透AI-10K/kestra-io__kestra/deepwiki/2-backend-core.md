<!-- source: DeepWiki mcp.deepwiki.com · repo kestra-io/kestra · page 2 Backend Core · fetched 2026-11-19 -->

# Backend Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/src/main/java/io/kestra/core/metrics/MetricConfig.java](core/src/main/java/io/kestra/core/metrics/MetricConfig.java)
- [core/src/main/java/io/kestra/core/metrics/MetricRegistry.java](core/src/main/java/io/kestra/core/metrics/MetricRegistry.java)
- [core/src/main/java/io/kestra/core/runners/Worker.java](core/src/main/java/io/kestra/core/runners/Worker.java)
- [core/src/main/java/io/kestra/core/runners/WorkerTask.java](core/src/main/java/io/kestra/core/runners/WorkerTask.java)
- [core/src/main/java/io/kestra/core/runners/WorkerTaskResult.java](core/src/main/java/io/kestra/core/runners/WorkerTaskResult.java)
- [core/src/main/java/io/kestra/core/runners/WorkerTaskRunning.java](core/src/main/java/io/kestra/core/runners/WorkerTaskRunning.java)
- [core/src/main/java/io/kestra/core/server/Metric.java](core/src/main/java/io/kestra/core/server/Metric.java)
- [core/src/main/java/io/kestra/plugin/core/flow/Loop.java](core/src/main/java/io/kestra/plugin/core/flow/Loop.java)
- [core/src/test/java/io/kestra/core/metrics/MetricRegistryTest.java](core/src/test/java/io/kestra/core/metrics/MetricRegistryTest.java)
- [core/src/test/java/io/kestra/core/runners/AbstractRunnerTest.java](core/src/test/java/io/kestra/core/runners/AbstractRunnerTest.java)
- [core/src/test/java/io/kestra/core/runners/WorkerTaskRunningTest.java](core/src/test/java/io/kestra/core/runners/WorkerTaskRunningTest.java)
- [core/src/test/java/io/kestra/plugin/core/flow/LoopCaseTest.java](core/src/test/java/io/kestra/plugin/core/flow/LoopCaseTest.java)
- [executor/src/main/java/io/kestra/executor/DefaultExecutor.java](executor/src/main/java/io/kestra/executor/DefaultExecutor.java)
- [executor/src/main/java/io/kestra/executor/ExecutorContext.java](executor/src/main/java/io/kestra/executor/ExecutorContext.java)
- [executor/src/main/java/io/kestra/executor/ExecutorService.java](executor/src/main/java/io/kestra/executor/ExecutorService.java)
- [executor/src/main/java/io/kestra/executor/handler/ExecutionEventMessageHandler.java](executor/src/main/java/io/kestra/executor/handler/ExecutionEventMessageHandler.java)
- [executor/src/main/java/io/kestra/executor/handler/ExecutionKilledExecutionMessageHandler.java](executor/src/main/java/io/kestra/executor/handler/ExecutionKilledExecutionMessageHandler.java)
- [executor/src/main/java/io/kestra/executor/handler/LoopExecutionEventMessageHandler.java](executor/src/main/java/io/kestra/executor/handler/LoopExecutionEventMessageHandler.java)
- [executor/src/main/java/io/kestra/executor/handler/MultipleConditionEventMessageHandler.java](executor/src/main/java/io/kestra/executor/handler/MultipleConditionEventMessageHandler.java)
- [executor/src/main/java/io/kestra/executor/handler/SubflowExecutionEndMessageHandler.java](executor/src/main/java/io/kestra/executor/handler/SubflowExecutionEndMessageHandler.java)
- [executor/src/main/java/io/kestra/executor/handler/SubflowExecutionResultMessageHandler.java](executor/src/main/java/io/kestra/executor/handler/SubflowExecutionResultMessageHandler.java)
- [executor/src/main/java/io/kestra/executor/handler/WorkerTaskResultMessageHandler.java](executor/src/main/java/io/kestra/executor/handler/WorkerTaskResultMessageHandler.java)
- [executor/src/test/java/io/kestra/executor/ExecutorContextTest.java](executor/src/test/java/io/kestra/executor/ExecutorContextTest.java)
- [executor/src/test/java/io/kestra/executor/handler/LoopExecutionEventMessageHandlerTest.java](executor/src/test/java/io/kestra/executor/handler/LoopExecutionEventMessageHandlerTest.java)
- [jdbc-h2/src/test/java/io/kestra/runner/h2/H2QueueLagCalculationTest.java](jdbc-h2/src/test/java/io/kestra/runner/h2/H2QueueLagCalculationTest.java)

</details>



The Backend Core encompasses the execution engine, API layer, and data persistence components that power Kestra's workflow orchestration. This document provides an architectural overview of how executions are orchestrated, managed through APIs, and persisted to the database.

For detailed information about specific subsystems:
- Execution orchestration mechanics: see [Execution Orchestration](#2.1)
- REST API endpoints and webhooks: see [Execution API and Webhooks](#2.2)
- Input handling and validation: see [Input Resolution and Validation](#2.3)
- Database persistence: see [Data Persistence Layer](#2.4)
- Distributed infrastructure and gRPC: see [Distributed Worker and Controller Infrastructure](#2.5)
- Scheduler and Trigger evaluation: see [Scheduler and Trigger System](#2.6)
- Flow model and YAML parsing: see [Flow Model and Validation](#2.7)
- Variable rendering and Pebble: see [RunContext and Pebble Templating](#2.8)
- Internal storage and KV store: see [Storage, KV Store, and Namespace Files](#2.9)
- Plugin architecture: see [Plugin System and Documentation Generation](#2.10)
- Script execution and Docker: see [Script Tasks and Task Runners](#2.11)
- Log and metric indexing: see [Indexer and Log/Metric Pipeline](#2.12)

## Architecture Overview

The Backend Core is organized into three primary layers: the **Execution Engine** (orchestration), the **Service Layer** (business logic), and the **Persistence Layer** (data storage). These layers communicate through message queues and gRPC for asynchronous, distributed execution.

### Component Architecture

```mermaid
graph TB
    subgraph "API Layer"
        EC["ExecutionController<br/>(webserver)"]
        WebhookEndpoints["Webhook Endpoints<br/>POST/GET/PUT /webhook"]
    end
    
    subgraph "Service Layer"
        ES["ExecutionService<br/>(core)"]
        FIO["FlowInputOutput<br/>(core)"]
        WS["WebhookService<br/>(core)"]
        CS["ConditionService<br/>(core)"]
        SS["SLAService<br/>(core)"]
        FS["FlowService<br/>(core)"]
    end
    
    subgraph "Execution Engine"
        DE["DefaultExecutor<br/>(executor)"]
        ExecSvc["ExecutorService<br/>(executor)"]
        FU["FlowableUtils<br/>(core)"]
        DS["DefaultScheduler<br/>(scheduler)"]
        WJD["WorkerJobDispatcher<br/>(worker-controller)"]
    end
    
    subgraph "Message Queues & gRPC"
        EQ["executionQueue<br/>DispatchQueueInterface<Execution>"]
        WJQ["workerJobQueue<br/>DispatchQueueInterface<WorkerJob>"]
        WTRQ["workerTaskResultQueue<br/>DispatchQueueInterface<WorkerTaskResult>"]
KQ["killQueue<br/>BroadcastQueueInterface<ExecutionKilled>"]
        TEQ["triggerEventQueue<br/>DispatchQueueInterface<TriggerEvent>"]
        GRPC["gRPC<br/>(worker-controller)"]
    end
    
    subgraph "Worker Infrastructure"
        WA["WorkerAgent<br/>(worker)"]
        WJE["WorkerJobExecutor<br/>(worker)"]
        W["Worker<br/>(core)"]
    end
    
    subgraph "Persistence Layer"
        ER["ExecutionRepositoryInterface<br/>(core)"]
        FR["FlowRepositoryInterface<br/>(core)"]
        TR["TriggerRepositoryInterface<br/>(core)"]
        DB[("Database<br/>H2/MySQL/PostgreSQL")]
    end
    
    EC --> ES
    EC --> FIO
    WebhookEndpoints --> WS
    WS --> ES
    
    ES --> EQ
    ES --> ER
    
    EQ --> DE
    DE --> ExecSvc
    ExecSvc --> FU
    DE --> WJQ
    DE --> ER
    DE --> FR
    DE --> SS
    DE --> TEQ
    
    DS --> TEQ
    TEQ --> DE
    
    WJQ --> GRPC
    GRPC --> WA
    WA --> WJE
    WJE --> WTRQ
    
    WTRQ --> DE
    KQ --> DE
    
    ER --> DB
    FR --> DB
    TR --> DB
    FS --> FR
```

**Component Architecture: Backend Core layers and message flow**

Sources: [core/src/main/java/io/kestra/core/runners/Worker.java:10-34](), [executor/src/main/java/io/kestra/executor/ExecutorService.java:54-135](), [executor/src/main/java/io/kestra/executor/DefaultExecutor.java:60-116](), [core/src/main/java/io/kestra/core/metrics/MetricRegistry.java:67-88]()

### Core Components

| Component | Module | Purpose |
|-----------|--------|---------|
| `DefaultExecutor` | `executor` | Central orchestrator consuming queues and coordinating execution lifecycle [executor/src/main/java/io/kestra/executor/DefaultExecutor.java:64-64](). |
| `ExecutorService` | `executor` | Core flow processing logic, determines task execution order and handles concurrency limits [executor/src/main/java/io/kestra/executor/ExecutorService.java:56-56](). |
| `ExecutionController` | `webserver` | REST API for triggering, monitoring, and managing executions. |
| `ExecutionService` | `core` | Business logic for execution operations like restart, replay, and resume. |
| `FlowInputOutput` | `core` | Input validation, resolution, and file upload handling. |
| `RunContext` | `core` | Context for task execution, providing access to variables and storage. |
| `Worker` | `core` | Interface for task execution services, managing running jobs [core/src/main/java/io/kestra/core/runners/Worker.java:10-10](). |
| `DefaultScheduler` | `scheduler` | Evaluates triggers and schedules flow executions. |
| `WorkerJobDispatcher` | `worker-controller` | Dispatches `WorkerJob` instances to available `WorkerAgent`s via gRPC. |

Sources: [executor/src/main/java/io/kestra/executor/ExecutorService.java:56-135](), [core/src/main/java/io/kestra/core/runners/Worker.java:10-34](), [executor/src/main/java/io/kestra/executor/DefaultExecutor.java:64-64]()

## Execution Flow

The execution lifecycle follows a queue-based, event-driven pattern that enables distributed, fault-tolerant workflow execution.

### Execution Lifecycle Flow

```mermaid
sequenceDiagram
    participant User
    participant EC as ExecutionController
    participant FIO as FlowInputOutput
    participant ES as ExecutionService
    participant EQ as executionQueue
    participant DE as DefaultExecutor
    participant ExecSvc as ExecutorService
    participant WJQ as workerJobQueue
    participant WJD as WorkerJobDispatcher
    participant WA as WorkerAgent
    participant WJE as WorkerJobExecutor
    participant WTRQ as workerTaskResultQueue
    
    User->>EC: POST /executions/{namespace}/{id}
    EC->>FIO: readExecutionInputs()
    FIO-->>EC: Validated inputs
    EC->>ES: Execution.newExecution()
    ES->>EQ: emit(Execution)
    EC-->>User: 201 Created
    
    EQ->>DE: receive(Execution)
    DE->>ExecSvc: process(ExecutorContext)
    ExecSvc-->>DE: ExecutorContext with workerTasks
    
    loop For each task
        DE->>WJQ: emit(WorkerJob)
        WJQ->>WJD: receive(WorkerJob)
        WJD->>WA: gRPC dispatch(WorkerJob)
        WA->>WJE: execute()
        WJE->>WTRQ: emit(WorkerTaskResult)
        WTRQ->>DE: receive(WorkerTaskResult)
        DE->>ExecSvc: process with result
    end
```

**Execution Lifecycle: Flow from trigger to completion**

Sources: [core/src/main/java/io/kestra/core/models/executions/Execution.java:151-218](), [executor/src/main/java/io/kestra/executor/ExecutorService.java:137-175](), [executor/src/main/java/io/kestra/executor/DefaultExecutor.java:135-174]()

### Execution States

The `State` class defines the execution and task run lifecycle.

| State | Type | Description |
|-------|------|-------------|
| `CREATED` | Initial | Execution created, waiting to be processed. |
| `RUNNING` | Running | Task or flow actively executing [executor/src/main/java/io/kestra/executor/ExecutorService.java:154-154](). |
| `PAUSED` | Paused | Execution paused, awaiting resume. |
| `SUCCESS` | Terminal | Execution completed successfully [core/src/test/java/io/kestra/core/runners/AbstractRunnerTest.java:107-107](). |
| `FAILED` | Terminal | Execution failed [core/src/test/java/io/kestra/core/runners/AbstractRunnerTest.java:139-139](). |
| `QUEUED` | Concurrency | Execution is queued due to concurrency limits [executor/src/main/java/io/kestra/executor/ExecutorService.java:129-129](). |

Sources: [core/src/main/java/io/kestra/core/models/flows/State.java:1-50](), [executor/src/main/java/io/kestra/executor/ExecutorService.java:129-129]()

## Queue and Messaging Infrastructure

The Backend Core uses specialized queues to coordinate distributed execution. All queues implement `DispatchQueueInterface<T>` or `BroadcastQueueInterface<T>`.

| Queue Name | Message Type | Purpose |
|------------|--------------|---------|
| `executionQueue` | `Execution` | Main execution lifecycle events [executor/src/main/java/io/kestra/executor/DefaultExecutor.java:67-67](). |
| `logsQueue` | `LogEntry` | Streaming logs from workers to the indexer [core/src/test/java/io/kestra/core/runners/AbstractRunnerTest.java:44-44](). |
| `killQueue` | `ExecutionKilled` | Execution termination requests [executor/src/main/java/io/kestra/executor/DefaultExecutor.java:81-81](). |
| `workerJobQueue` | `WorkerJob` | Jobs dispatched from the executor to workers [executor/src/main/java/io/kestra/executor/DefaultExecutor.java:69-69](). |
| `workerTaskResultQueue` | `WorkerTaskResult` | Results from workers back to the executor [executor/src/main/java/io/kestra/executor/DefaultExecutor.java:79-79](). |
| `triggerEventQueue` | `TriggerEvent` | Events related to trigger evaluation and scheduling [executor/src/main/java/io/kestra/executor/DefaultExecutor.java:114-114](). |

Sources: [core/src/test/java/io/kestra/core/runners/AbstractRunnerTest.java:44-102](), [executor/src/main/java/io/kestra/executor/DefaultExecutor.java:67-114]()

## Data Models

### Execution Model
The `Execution` class represents a single workflow execution instance [core/src/main/java/io/kestra/core/models/executions/Execution.java:56-56](). It contains the state, task runs, and inputs/outputs.

```java
// core/src/main/java/io/kestra/core/models/executions/Execution.java:56-138
public class Execution implements SoftDeletable<Execution>, TenantInterface, HasUID, DispatchEvent {
    String id;
    String namespace;
    String flowId;
    Integer flowRevision;
    List<TaskRun> taskRunList;
    Map<String, Object> inputs;
    Map<String, Object> outputs;
    State state;
    ExecutionTrigger trigger;
    // ...
}
```

### Metrics and Monitoring
Kestra exposes extensive metrics through the `MetricRegistry` for both Workers and the Controller infrastructure.

| Metric Name | Description |
|-------------|-------------|
| `worker.running.count` | Number of tasks currently running inside the Worker [core/src/main/java/io/kestra/core/metrics/MetricRegistry.java:39-40](). |
| `controller.job.dispatched.total` | Total number of jobs dispatched to workers [core/src/main/java/io/kestra/core/metrics/MetricRegistry.java:78-79](). |
| `executor.execution.queued.count` | Number of executions queued due to concurrency limits [executor/src/main/java/io/kestra/executor/ExecutorService.java:130-132](). |

Sources: [core/src/main/java/io/kestra/core/metrics/MetricRegistry.java:31-88](), [executor/src/main/java/io/kestra/executor/ExecutorService.java:130-132]()

## Build and Dependency Management

The project uses a Gradle multi-module structure with a centralized Platform BOM (Bill of Materials).

- **Platform BOM**: Defined in `platform/build.gradle`, it manages versions for all internal and external dependencies [platform/build.gradle:1-125]().
- **Core Module**: The `core` module contains the primary domain models and runner interfaces [core/build.gradle:16-55]().
- **Executor Module**: Contains the default orchestration logic [executor/src/main/java/io/kestra/executor/ExecutorService.java:56-56]().

Sources: [platform/build.gradle:1-125](), [core/build.gradle:1-97](), [build.gradle:88-186]()

---

