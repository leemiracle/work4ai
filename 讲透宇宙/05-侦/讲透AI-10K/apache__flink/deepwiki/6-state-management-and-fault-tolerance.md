<!-- source: DeepWiki mcp.deepwiki.com · repo apache/flink · page 6 State Management and Fault Tolerance · fetched 2026-11-19 -->

# State Management and Fault Tolerance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/layouts/shortcodes/generated/checkpoint_file_merging_section.html](docs/layouts/shortcodes/generated/checkpoint_file_merging_section.html)
- [docs/layouts/shortcodes/generated/checkpointing_configuration.html](docs/layouts/shortcodes/generated/checkpointing_configuration.html)
- [docs/layouts/shortcodes/generated/common_checkpointing_section.html](docs/layouts/shortcodes/generated/common_checkpointing_section.html)
- [docs/layouts/shortcodes/generated/common_state_backends_section.html](docs/layouts/shortcodes/generated/common_state_backends_section.html)
- [docs/layouts/shortcodes/generated/expert_checkpointing_section.html](docs/layouts/shortcodes/generated/expert_checkpointing_section.html)
- [docs/layouts/shortcodes/generated/state_backend_configuration.html](docs/layouts/shortcodes/generated/state_backend_configuration.html)
- [docs/layouts/shortcodes/generated/state_latency_track_configuration.html](docs/layouts/shortcodes/generated/state_latency_track_configuration.html)
- [docs/layouts/shortcodes/generated/state_latency_tracking_section.html](docs/layouts/shortcodes/generated/state_latency_tracking_section.html)
- [docs/layouts/shortcodes/generated/state_recovery_configuration.html](docs/layouts/shortcodes/generated/state_recovery_configuration.html)
- [flink-core/src/main/java/org/apache/flink/configuration/CheckpointingOptions.java](flink-core/src/main/java/org/apache/flink/configuration/CheckpointingOptions.java)
- [flink-core/src/main/java/org/apache/flink/configuration/StateBackendOptions.java](flink-core/src/main/java/org/apache/flink/configuration/StateBackendOptions.java)
- [flink-core/src/main/java/org/apache/flink/configuration/StateLatencyTrackOptions.java](flink-core/src/main/java/org/apache/flink/configuration/StateLatencyTrackOptions.java)
- [flink-core/src/main/java/org/apache/flink/configuration/StateRecoveryOptions.java](flink-core/src/main/java/org/apache/flink/configuration/StateRecoveryOptions.java)
- [flink-core/src/test/java/org/apache/flink/configuration/CheckpointingOptionsTest.java](flink-core/src/test/java/org/apache/flink/configuration/CheckpointingOptionsTest.java)
- [flink-core/src/test/java/org/apache/flink/util/concurrent/ManuallyTriggeredScheduledExecutor.java](flink-core/src/test/java/org/apache/flink/util/concurrent/ManuallyTriggeredScheduledExecutor.java)
- [flink-dstl/flink-dstl-dfs/src/main/java/org/apache/flink/changelog/fs/FsStateChangelogOptions.java](flink-dstl/flink-dstl-dfs/src/main/java/org/apache/flink/changelog/fs/FsStateChangelogOptions.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/Checkpoint.java](flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/Checkpoint.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/CheckpointCoordinator.java](flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/CheckpointCoordinator.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/CheckpointFailureManager.java](flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/CheckpointFailureManager.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/CheckpointFailureReason.java](flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/CheckpointFailureReason.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/CheckpointPlan.java](flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/CheckpointPlan.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/CheckpointStatsTracker.java](flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/CheckpointStatsTracker.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/CheckpointsCleaner.java](flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/CheckpointsCleaner.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/CompletedCheckpoint.java](flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/CompletedCheckpoint.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/CompletedCheckpointStore.java](flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/CompletedCheckpointStore.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/DeactivatedCheckpointCompletedCheckpointStore.java](flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/DeactivatedCheckpointCompletedCheckpointStore.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/DefaultCheckpointPlan.java](flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/DefaultCheckpointPlan.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/DefaultCheckpointPlanCalculator.java](flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/DefaultCheckpointPlanCalculator.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/FinishedOperatorSubtaskState.java](flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/FinishedOperatorSubtaskState.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/FinishedTaskStateProvider.java](flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/FinishedTaskStateProvider.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/FullyFinishedOperatorState.java](flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/FullyFinishedOperatorState.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/OperatorState.java](flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/OperatorState.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/PendingCheckpoint.java](flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/PendingCheckpoint.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/VertexFinishedStateChecker.java](flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/VertexFinishedStateChecker.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/executiongraph/ExecutionGraphUtils.java](flink-runtime/src/main/java/org/apache/flink/runtime/executiongraph/ExecutionGraphUtils.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/jobgraph/tasks/CheckpointCoordinatorConfiguration.java](flink-runtime/src/main/java/org/apache/flink/runtime/jobgraph/tasks/CheckpointCoordinatorConfiguration.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/state/metrics/LatencyTrackingStateConfig.java](flink-runtime/src/main/java/org/apache/flink/runtime/state/metrics/LatencyTrackingStateConfig.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/CheckpointCoordinatorFailureTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/CheckpointCoordinatorFailureTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/CheckpointCoordinatorMasterHooksTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/CheckpointCoordinatorMasterHooksTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/CheckpointCoordinatorRestoringTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/CheckpointCoordinatorRestoringTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/CheckpointCoordinatorTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/CheckpointCoordinatorTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/CheckpointCoordinatorTestingUtils.java](flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/CheckpointCoordinatorTestingUtils.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/CheckpointCoordinatorTriggeringTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/CheckpointCoordinatorTriggeringTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/CheckpointFailureManagerTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/CheckpointFailureManagerTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/CheckpointIDCounterTestBase.java](flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/CheckpointIDCounterTestBase.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/CheckpointStateRestoreTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/CheckpointStateRestoreTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/CompletedCheckpointStoreTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/CompletedCheckpointStoreTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/DefaultCheckpointPlanTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/DefaultCheckpointPlanTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/DefaultCompletedCheckpointStoreTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/DefaultCompletedCheckpointStoreTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/FailoverStrategyCheckpointCoordinatorTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/FailoverStrategyCheckpointCoordinatorTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/PendingCheckpointTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/PendingCheckpointTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/StandaloneCheckpointIDCounterTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/StandaloneCheckpointIDCounterTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/StandaloneCompletedCheckpointStoreTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/StandaloneCompletedCheckpointStoreTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/TestingCompletedCheckpointStore.java](flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/TestingCompletedCheckpointStore.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/ZKCheckpointIDCounterMultiServersTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/ZKCheckpointIDCounterMultiServersTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/ZooKeeperCheckpointIDCounterITCase.java](flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/ZooKeeperCheckpointIDCounterITCase.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/ZooKeeperCompletedCheckpointStoreITCase.java](flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/ZooKeeperCompletedCheckpointStoreITCase.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/ZooKeeperCompletedCheckpointStoreTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/ZooKeeperCompletedCheckpointStoreTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/metadata/CheckpointMetadataTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/checkpoint/metadata/CheckpointMetadataTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/util/ZooKeeperUtilsTreeCacheTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/util/ZooKeeperUtilsTreeCacheTest.java)
- [flink-tests/src/test/java/org/apache/flink/test/checkpointing/CheckpointFailureManagerITCase.java](flink-tests/src/test/java/org/apache/flink/test/checkpointing/CheckpointFailureManagerITCase.java)

</details>



Flink's state management and fault tolerance mechanisms are crucial for building robust and reliable stream processing applications. This page provides a high-level overview of how Flink achieves exactly-once guarantees through its distributed checkpointing system, various state backends, and recovery processes.

For detailed information on specific components, please refer to the linked child pages.

## Checkpointing for Fault Tolerance

Flink's core fault tolerance mechanism is **checkpointing**, which periodically takes consistent snapshots of the entire application state. These checkpoints allow Flink to recover the state of an application to a consistent point in time in case of failures, ensuring exactly-once processing semantics.

The process involves coordinating all tasks in a distributed job to synchronously capture their state and write it to a durable storage. Upon recovery, the job can be restarted from the latest successful checkpoint, restoring the state of all operators and resuming processing from that point.

For details on how checkpoints are orchestrated and managed, see [Checkpoint Coordinator](#6.1).

Sources: [flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/CheckpointCoordinator.java:96-101](), [flink-core/src/main/java/org/apache/flink/configuration/CheckpointingOptions.java:43-63]()

## State Backends

State backends are responsible for how Flink's state is stored, both during normal operation and when checkpoints are taken. They determine where the working state resides (e.g., TaskManager memory, RocksDB) and how checkpointed state is materialized and persisted.

Flink offers several built-in state backends, including:
- `HashMapStateBackend`: Stores state in the Java heap.
- `EmbeddedRocksDBStateBackend`: Stores state in an embedded RocksDB instance.
- `ForStStateBackend`: An experimental backend optimized for disaggregated state.

For an in-depth look at the available state backends and their configurations, see [State Backends](#6.2).

Sources: [docs/layouts/shortcodes/generated/common_state_backends_section.html:12-16](), [flink-core/src/main/java/org/apache/flink/configuration/CheckpointingOptions.java:65-96]()

## Task State Management

Each task in a Flink job manages its own local state. During a checkpoint, these tasks participate by taking a snapshot of their current state and sending it to the `CheckpointCoordinator` for aggregation and persistence. The `TaskStateManager` plays a central role in this process, coordinating with the task's operators to capture their state and handling the restoration of state during recovery.

Flink also supports prioritized local recovery, where tasks can attempt to recover from local state copies before falling back to remote storage, further speeding up recovery times.

For a detailed explanation of how tasks manage and participate in state operations, see [Task State Management](#6.3).

Sources: [flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/PendingCheckpoint.java:74-82](), [flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/CheckpointCoordinator.java:957-965]()

## Changelog State Backend and DSTL

The Changelog state backend (`flink-statebackend-changelog`) is an advanced state backend designed to improve checkpointing performance, especially under high throughput or large state scenarios. It works in conjunction with the Distributed State Transaction Log (DSTL).

Instead of writing full state snapshots to durable storage for every checkpoint, the Changelog state backend records state changes (a changelog) to a persistent log. This allows for much faster "incremental" checkpoints, as only the changes since the last full checkpoint need to be written. 

For a comprehensive understanding of the Changelog state backend and DSTL, see [Changelog State Backend and DSTL](#6.4).

Sources: [flink-dstl/flink-dstl-dfs/src/main/java/org/apache/flink/changelog/fs/FsStateChangelogOptions.java:24-30]()

## Architecture Overview

The state management system centers around the `CheckpointCoordinator` which orchestrates distributed snapshots across all tasks in a streaming job. The coordinator manages the lifecycle from checkpoint initiation through completion and storage.

### Checkpoint System Entities
The following diagram maps the high-level concepts to the specific code entities responsible for them.

```mermaid
graph TB
    subgraph "Coordination Layer (flink-runtime)"
        CC["CheckpointCoordinator"]
        CPC["DefaultCheckpointPlanCalculator"]
        CFM["CheckpointFailureManager"]
    end
    
    subgraph "Checkpoint Lifecycle"
        PC["PendingCheckpoint"]
        COMP["CompletedCheckpoint"]
        CST["CheckpointStatsTracker"]
    end
    
    subgraph "Storage & Persistence"
        CCS["CompletedCheckpointStore"]
        CSL["CheckpointStorageLocation"]
        SB["StateBackend"]
    end
    
    subgraph "State Representation"
        OS["OperatorState"]
        TSS["TaskStateSnapshot"]
        MS["MasterState"]
    end
    
    CC --> CPC
    CC --> CFM
    CC --> PC
    PC --> COMP
    CC --> CST
    COMP --> CCS
    CC --> CSL
    COMP --> OS
    OS --> TSS
    COMP --> MS
```

Sources: [flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/CheckpointCoordinator.java:100-150](), [flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/PendingCheckpoint.java:74-126](), [flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/CheckpointStatsTracker.java:31-45]()

## Checkpoint Coordination Process

The `CheckpointCoordinator` manages the end-to-end checkpoint process through several phases: triggering, acknowledgment collection, and finalization.

### Execution Flow in Code
This diagram traces the logical flow through the primary methods in the coordination layer.

```mermaid
graph TD
    subgraph "Trigger Phase"
        TR["CheckpointCoordinator.triggerCheckpoint()"]
        CPP["DefaultCheckpointPlanCalculator.calculateCheckpointPlan()"]
        CPC["CheckpointCoordinator.createPendingCheckpoint()"]
    end
    
    subgraph "Execution Phase"
        TT["CheckpointCoordinator.triggerTasks()"]
        OCC["OperatorCoordinator.checkpointCoordinator()"]
    end
    
    subgraph "Acknowledgment Phase"
        ACK["CheckpointCoordinator.receiveAcknowledgeMessage()"]
        TA["PendingCheckpoint.acknowledgeTask()"]
        AR["TaskAcknowledgeResult"]
    end
    
    subgraph "Completion Phase"
        FC["CheckpointCoordinator.finalizeCheckpoint()"]
        ACS["CompletedCheckpointStore.addCheckpointAndSubsumeOldestOne()"]
    end
    
    TR --> CPP
    CPP --> CPC
    CPC --> TT
    CPC --> OCC
    TT --> ACK
    ACK --> TA
    TA --> AR
    AR --> FC
    FC --> ACS
```

Sources: [flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/CheckpointCoordinator.java:546-628](), [flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/PendingCheckpoint.java:385-462](), [flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/DefaultCheckpointPlanCalculator.java:88-99]()

## Checkpoint Storage and Persistence

Completed checkpoints are persisted through the `CompletedCheckpointStore` interface, with different implementations for various storage backends and high availability setups.

| Implementation | Description |
|----------------|-------------|
| `StandaloneCompletedCheckpointStore` | Simple in-memory store for non-HA setups. |
| `ZooKeeperCompletedCheckpointStore` | Stores checkpoint metadata in ZooKeeper for HA. |
| `DefaultCompletedCheckpointStore` | Standard implementation for persistent storage. |

The `CheckpointsCleaner` handles the asynchronous disposal of state handles when checkpoints are subsumed or the job is terminated.

Sources: [flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/CompletedCheckpointStore.java:32-128](), [flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/CheckpointCoordinator.java:122-123]()

## Failure Handling and Recovery

The checkpoint system includes comprehensive failure handling through the `CheckpointFailureManager`. It tracks consecutive failures and decides whether to trigger a job failover based on the `tolerableCpFailureNumber`.

```mermaid
graph TD
    subgraph "Failure Handling"
        CFM["CheckpointFailureManager.handleCheckpointException()"]
        CFR["CheckpointFailureReason"]
    end
    
    subgraph "Recovery"
        REST["CheckpointCoordinator.restoreLatestCheckpointedState()"]
        VFS["VertexFinishedStateChecker"]
    end
    
    CFM --> CFR
    CFR --> REST
    REST --> VFS
```

Sources: [flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/CheckpointFailureManager.java:93-127](), [flink-runtime/src/main/java/org/apache/flink/runtime/checkpoint/CheckpointCoordinator.java:1600-1650]()

## Configuration and Tuning

Key checkpointing options are defined in `CheckpointingOptions` and `CheckpointCoordinatorConfiguration`.

| Key | Default | Description |
|-----|---------|-------------|
| `execution.checkpointing.interval` | (none) | Interval between checkpoints. |
| `execution.checkpointing.mode` | `EXACTLY_ONCE` | Consistency guarantee. |
| `execution.checkpointing.timeout` | 10 min | Time after which a checkpoint is aborted. |
| `execution.checkpointing.max-concurrent-checkpoints` | 1 | Max overlapping checkpoints. |

Sources: [flink-core/src/main/java/org/apache/flink/configuration/CheckpointingOptions.java:100-115](), [docs/layouts/shortcodes/generated/checkpointing_configuration.html:12-58]()

---

