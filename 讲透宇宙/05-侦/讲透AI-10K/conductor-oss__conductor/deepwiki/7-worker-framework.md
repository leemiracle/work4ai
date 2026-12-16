<!-- source: DeepWiki mcp.deepwiki.com · repo conductor-oss/conductor · page 7 Worker Framework · fetched 2026-11-19 -->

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

