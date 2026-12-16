<!-- source: DeepWiki mcp.deepwiki.com · repo apache/flink · page 4 Streaming Processing · fetched 2026-11-19 -->

# Streaming Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/layouts/shortcodes/generated/execution_configuration.html](docs/layouts/shortcodes/generated/execution_configuration.html)
- [flink-connectors/flink-connector-base/src/test/java/org/apache/flink/connector/base/sink/writer/AsyncSinkWriterThrottlingTest.java](flink-connectors/flink-connector-base/src/test/java/org/apache/flink/connector/base/sink/writer/AsyncSinkWriterThrottlingTest.java)
- [flink-core/src/main/java/org/apache/flink/api/common/BatchShuffleMode.java](flink-core/src/main/java/org/apache/flink/api/common/BatchShuffleMode.java)
- [flink-core/src/main/java/org/apache/flink/api/common/cache/DistributedCache.java](flink-core/src/main/java/org/apache/flink/api/common/cache/DistributedCache.java)
- [flink-core/src/main/java/org/apache/flink/api/connector/sink2/Committer.java](flink-core/src/main/java/org/apache/flink/api/connector/sink2/Committer.java)
- [flink-core/src/main/java/org/apache/flink/api/connector/sink2/CommitterInitContext.java](flink-core/src/main/java/org/apache/flink/api/connector/sink2/CommitterInitContext.java)
- [flink-core/src/main/java/org/apache/flink/api/connector/sink2/CommittingSinkWriter.java](flink-core/src/main/java/org/apache/flink/api/connector/sink2/CommittingSinkWriter.java)
- [flink-core/src/main/java/org/apache/flink/api/connector/sink2/Sink.java](flink-core/src/main/java/org/apache/flink/api/connector/sink2/Sink.java)
- [flink-core/src/main/java/org/apache/flink/api/connector/sink2/SinkWriter.java](flink-core/src/main/java/org/apache/flink/api/connector/sink2/SinkWriter.java)
- [flink-core/src/main/java/org/apache/flink/api/connector/sink2/StatefulSinkWriter.java](flink-core/src/main/java/org/apache/flink/api/connector/sink2/StatefulSinkWriter.java)
- [flink-core/src/main/java/org/apache/flink/api/connector/sink2/SupportsCommitter.java](flink-core/src/main/java/org/apache/flink/api/connector/sink2/SupportsCommitter.java)
- [flink-core/src/main/java/org/apache/flink/api/connector/sink2/SupportsWriterState.java](flink-core/src/main/java/org/apache/flink/api/connector/sink2/SupportsWriterState.java)
- [flink-core/src/main/java/org/apache/flink/api/connector/sink2/WriterInitContext.java](flink-core/src/main/java/org/apache/flink/api/connector/sink2/WriterInitContext.java)
- [flink-core/src/main/java/org/apache/flink/configuration/ExecutionOptions.java](flink-core/src/main/java/org/apache/flink/configuration/ExecutionOptions.java)
- [flink-dstl/flink-dstl-dfs/src/main/java/org/apache/flink/changelog/fs/DuplicatingStateChangeFsUploader.java](flink-dstl/flink-dstl-dfs/src/main/java/org/apache/flink/changelog/fs/DuplicatingStateChangeFsUploader.java)
- [flink-libraries/flink-state-processing-api/src/main/java/org/apache/flink/state/api/runtime/SavepointTaskStateManager.java](flink-libraries/flink-state-processing-api/src/main/java/org/apache/flink/state/api/runtime/SavepointTaskStateManager.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/executiongraph/JobInformation.java](flink-runtime/src/main/java/org/apache/flink/runtime/executiongraph/JobInformation.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/executiongraph/TaskInformation.java](flink-runtime/src/main/java/org/apache/flink/runtime/executiongraph/TaskInformation.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/rest/messages/job/SubtaskExecutionAttemptAccumulatorsInfo.java](flink-runtime/src/main/java/org/apache/flink/runtime/rest/messages/job/SubtaskExecutionAttemptAccumulatorsInfo.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/state/ChangelogTaskLocalStateStore.java](flink-runtime/src/main/java/org/apache/flink/runtime/state/ChangelogTaskLocalStateStore.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/state/LocalRecoveryConfig.java](flink-runtime/src/main/java/org/apache/flink/runtime/state/LocalRecoveryConfig.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/state/TaskExecutorLocalStateStoresManager.java](flink-runtime/src/main/java/org/apache/flink/runtime/state/TaskExecutorLocalStateStoresManager.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/state/TaskLocalStateStoreImpl.java](flink-runtime/src/main/java/org/apache/flink/runtime/state/TaskLocalStateStoreImpl.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/state/TaskStateManager.java](flink-runtime/src/main/java/org/apache/flink/runtime/state/TaskStateManager.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/state/TaskStateManagerImpl.java](flink-runtime/src/main/java/org/apache/flink/runtime/state/TaskStateManagerImpl.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/state/changelog/ChangelogStateBackendLocalHandle.java](flink-runtime/src/main/java/org/apache/flink/runtime/state/changelog/ChangelogStateBackendLocalHandle.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/state/changelog/LocalChangelogRegistry.java](flink-runtime/src/main/java/org/apache/flink/runtime/state/changelog/LocalChangelogRegistry.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/state/changelog/LocalChangelogRegistryImpl.java](flink-runtime/src/main/java/org/apache/flink/runtime/state/changelog/LocalChangelogRegistryImpl.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/state/heap/HeapSnapshotStrategy.java](flink-runtime/src/main/java/org/apache/flink/runtime/state/heap/HeapSnapshotStrategy.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/taskexecutor/TaskManagerServices.java](flink-runtime/src/main/java/org/apache/flink/runtime/taskexecutor/TaskManagerServices.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/taskexecutor/TaskManagerServicesConfiguration.java](flink-runtime/src/main/java/org/apache/flink/runtime/taskexecutor/TaskManagerServicesConfiguration.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/dispatcher/JobMasterTester.java](flink-runtime/src/test/java/org/apache/flink/runtime/dispatcher/JobMasterTester.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/state/ChangelogTaskLocalStateStoreTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/state/ChangelogTaskLocalStateStoreTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/state/TaskExecutorLocalStateStoresManagerTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/state/TaskExecutorLocalStateStoresManagerTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/state/TaskLocalStateStoreImplTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/state/TaskLocalStateStoreImplTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/state/TaskStateManagerImplTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/state/TaskStateManagerImplTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/state/TestLocalRecoveryConfig.java](flink-runtime/src/test/java/org/apache/flink/runtime/state/TestLocalRecoveryConfig.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/state/TestTaskStateManager.java](flink-runtime/src/test/java/org/apache/flink/runtime/state/TestTaskStateManager.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/state/TestTaskStateManagerBuilder.java](flink-runtime/src/test/java/org/apache/flink/runtime/state/TestTaskStateManagerBuilder.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/state/changelog/LocalChangelogRegistryTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/state/changelog/LocalChangelogRegistryTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/taskexecutor/TaskManagerServicesBuilder.java](flink-runtime/src/test/java/org/apache/flink/runtime/taskexecutor/TaskManagerServicesBuilder.java)
- [flink-streaming-java/src/test/java/org/apache/flink/streaming/api/environment/StreamExecutionEnvironmentTest.java](flink-streaming-java/src/test/java/org/apache/flink/streaming/api/environment/StreamExecutionEnvironmentTest.java)
- [flink-streaming-java/src/test/java/org/apache/flink/streaming/api/graph/StreamGraphGeneratorBatchExecutionTest.java](flink-streaming-java/src/test/java/org/apache/flink/streaming/api/graph/StreamGraphGeneratorBatchExecutionTest.java)
- [flink-streaming-java/src/test/java/org/apache/flink/streaming/api/graph/StreamGraphGeneratorTest.java](flink-streaming-java/src/test/java/org/apache/flink/streaming/api/graph/StreamGraphGeneratorTest.java)
- [flink-streaming-java/src/test/java/org/apache/flink/streaming/api/graph/StreamingJobGraphGeneratorTest.java](flink-streaming-java/src/test/java/org/apache/flink/streaming/api/graph/StreamingJobGraphGeneratorTest.java)
- [flink-streaming-java/src/test/java/org/apache/flink/streaming/runtime/tasks/LocalStateForwardingTest.java](flink-streaming-java/src/test/java/org/apache/flink/streaming/runtime/tasks/LocalStateForwardingTest.java)
- [flink-streaming-java/src/test/java/org/apache/flink/streaming/runtime/tasks/StreamTaskTest.java](flink-streaming-java/src/test/java/org/apache/flink/streaming/runtime/tasks/StreamTaskTest.java)
- [flink-streaming-java/src/test/java/org/apache/flink/streaming/util/TestExpandingSink.java](flink-streaming-java/src/test/java/org/apache/flink/streaming/util/TestExpandingSink.java)

</details>



This page provides an overview of Flink's streaming execution model, focusing on the `StreamTask` architecture, operator chaining, and event-driven processing. It serves as the entry point for understanding how data flows through a Flink streaming job at the task level.

For deep dives into specific subsystems, see the following child pages:
- [Stream Task Architecture](#4.1) — Detailed breakdown of `StreamTask` variants, operator chaining logic, and task coordination.
- [Mailbox Processing](#4.2) — The event loop mechanism for processing data, timers, and control events.
- [Network Stack and Data Exchange](#4.3) — How data is partitioned and transferred between tasks via `ResultPartition` and `InputGate`.
- [DataStream API v2](#4.4) — Overview of the next-generation DataStream API and its execution environment.

## Core Architecture Overview

Flink's streaming processing is built around the `StreamTask` abstraction, which serves as the execution container for stream operators. The architecture follows a layered approach where streaming tasks execute within the broader Flink runtime task management system.

### Main Components Interaction

```mermaid
graph TB
    subgraph "Runtime Layer [flink-runtime]"
        Task["Task [Task.java]"]
        TaskManagerServices["TaskManagerServices [TaskManagerServices.java]"]
        Environment["Environment [Environment.java]"]
    end
    
    subgraph "Streaming Layer [flink-streaming-java]"
        StreamTask["StreamTask [StreamTask.java]"]
        OperatorChain["OperatorChain"]
        StreamOperator["StreamOperator [StreamOperator.java]"]
    end
    
    subgraph "Execution Infrastructure"
        Mailbox["TaskMailbox"]
        MailboxProcessor["MailboxProcessor"]
        InputProcessor["StreamInputProcessor"]
        Output["Output [Output.java]"]
    end
    
    subgraph "State & Checkpointing"
        StateManager["TaskStateManager [TaskStateManager.java]"]
        LocalStore["TaskLocalStateStore [TaskLocalStateStore.java]"]
        ChangelogManager["TaskExecutorStateChangelogStoragesManager"]
    end
    
    Task --> StreamTask
    Environment --> StreamTask
    TaskManagerServices --> StateManager
    
    StreamTask --> OperatorChain
    StreamTask --> Mailbox
    StreamTask --> InputProcessor
    
    OperatorChain --> StreamOperator
    
    Mailbox --> MailboxProcessor
    InputProcessor --> Output
    
    StreamTask --> StateManager
    StateManager --> LocalStore
    StateManager --> ChangelogManager
```
Sources: [flink-runtime/src/main/java/org/apache/flink/runtime/taskexecutor/TaskManagerServices.java:77-126](), [flink-runtime/src/main/java/org/apache/flink/runtime/state/TaskStateManager.java:31-50](), [flink-streaming-java/src/test/java/org/apache/flink/streaming/runtime/tasks/StreamTaskTest.java:19-50](), [flink-streaming-java/src/test/java/org/apache/flink/streaming/api/operators/StreamOperator.java:1-55]()

## StreamTask Lifecycle

The `StreamTask` follows a well-defined lifecycle managed through state transitions in the `Task` class. It transitions from `CREATED` to `RUNNING` and eventually to `FINISHED`, `FAILED`, or `CANCELED`.

| State | Description |
| :--- | :--- |
| **CREATED** | Task object instantiated on the TaskManager. |
| **DEPLOYING** | Network and resource environment being set up. |
| **INITIALIZING** | `StreamTask` restoring state via `TaskStateManager` and initializing operators. |
| **RUNNING** | Main mailbox loop processing data and events. |
| **FINISHED** | Task completed successfully after processing all input. |

The transition to `RUNNING` occurs when `Task.run()` invokes the `StreamTask` implementation. During initialization, the task interacts with `TaskStateManager` to recover local state if `StateRecoveryOptions.LOCAL_RECOVERY` is enabled.

Sources: [flink-runtime/src/main/java/org/apache/flink/runtime/state/TaskExecutorLocalStateStoresManager.java:70-74](), [flink-runtime/src/main/java/org/apache/flink/runtime/taskexecutor/TaskManagerServicesConfiguration.java:84-86](), [flink-streaming-java/src/test/java/org/apache/flink/streaming/runtime/tasks/StreamTaskTest.java:151-155]()

## Mailbox Execution Model

The `StreamTask` uses a mailbox-based execution model to ensure thread-safe coordination. Instead of complex locking, all actions (data processing, timer firing, checkpointing) are wrapped as "mails" and executed by a single thread in the `MailboxProcessor`.

- **Main Thread**: Executes the mailbox loop.
- **Mailbox**: A prioritized queue of tasks using `MailboxExecutor`.
- **Asynchronous Tasks**: External threads (like network threads or async I/O) enqueue mails to trigger actions on the main thread.

For details on prioritization and the event loop, see [Mailbox Processing](#4.2).

Sources: [flink-streaming-java/src/test/java/org/apache/flink/streaming/runtime/tasks/StreamTaskTest.java:24-25](), [flink-streaming-java/src/test/java/org/apache/flink/streaming/runtime/tasks/StreamTaskTest.java:110-111]()

## Network Stack and Data Exchange

Data exchange between tasks is handled by the network stack. Upstream tasks write to a `ResultPartitionWriter`, while downstream tasks consume from an `InputGate`.

```mermaid
graph LR
    subgraph "Upstream Task"
        Op["StreamOperator"]
        RPW["ResultPartitionWriter [ResultPartitionWriter.java]"]
    end
    
    subgraph "Network Transport"
        Shuffle["ShuffleEnvironment [ShuffleEnvironment.java]"]
    end
    
    subgraph "Downstream Task"
        IG["InputGate [InputGate.java]"]
        ST["StreamTask"]
    end
    
    Op --> RPW
    RPW --> Shuffle
    Shuffle --> IG
    IG --> ST
```

Flink supports different `RuntimeExecutionMode` settings (STREAMING vs BATCH), which influence how these partitions behave (pipelined vs blocking). This is configured via `ExecutionOptions.RUNTIME_MODE`.

Sources: [flink-core/src/main/java/org/apache/flink/configuration/ExecutionOptions.java:41-47](), [flink-runtime/src/main/java/org/apache/flink/runtime/taskexecutor/TaskManagerServices.java:132-133](), [flink-streaming-java/src/test/java/org/apache/flink/streaming/runtime/tasks/StreamTaskTest.java:63-67]()

## DataStream API v2

The codebase includes the next iteration of the streaming API, located in `flink-datastream-api`. This API provides refined abstractions for stream partitioning and execution.

- **ExecutionEnvironment**: The entry point for configuring and executing jobs.
- **Stream Types**: Introduction of specialized stream types like `KeyedPartitionStream` to provide better type safety for keyed operations.
- **Sinks**: Implementation of the new `Sink` (v2) interface, supporting `SupportsCommitter` and `SupportsWriterState` for exactly-once semantics.

For details on the new API structure and its implementation, see [DataStream API v2](#4.4).

Sources: [flink-streaming-java/src/test/java/org/apache/flink/streaming/api/environment/StreamExecutionEnvironmentTest.java:70-73](), [flink-core/src/main/java/org/apache/flink/api/connector/sink2/Sink.java:38-48](), [flink-core/src/main/java/org/apache/flink/api/connector/sink2/SupportsCommitter.java:1-25]()

## Testing and Verification

Streaming tasks and graphs are verified using extensive test suites. `StreamGraphGenerator` ensures that transformations are correctly converted into an executable graph, while `StreamTaskTest` validates the runtime behavior of tasks including checkpointing and state restoration.

Sources: [flink-streaming-java/src/test/java/org/apache/flink/streaming/api/graph/StreamGraphGeneratorTest.java:112-124](), [flink-streaming-java/src/test/java/org/apache/flink/streaming/runtime/tasks/StreamTaskTest.java:1-19]()

---

