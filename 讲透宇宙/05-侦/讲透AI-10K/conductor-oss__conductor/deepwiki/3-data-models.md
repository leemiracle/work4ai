<!-- source: DeepWiki mcp.deepwiki.com · repo conductor-oss/conductor · page 3 Data Models · fetched 2026-11-19 -->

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

