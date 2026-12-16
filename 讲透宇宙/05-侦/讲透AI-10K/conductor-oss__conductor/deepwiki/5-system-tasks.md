<!-- source: DeepWiki mcp.deepwiki.com · repo conductor-oss/conductor · page 5 System Tasks · fetched 2026-11-19 -->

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

