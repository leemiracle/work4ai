<!-- source: DeepWiki mcp.deepwiki.com · repo apache/flink · page 14 Libraries and Advanced APIs · fetched 2026-11-19 -->

# Libraries and Advanced APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content.zh/docs/dev/datastream/event-time/generating_watermarks.md](docs/content.zh/docs/dev/datastream/event-time/generating_watermarks.md)
- [docs/content.zh/docs/dev/datastream/execution/execution_configuration.md](docs/content.zh/docs/dev/datastream/execution/execution_configuration.md)
- [docs/content.zh/docs/dev/datastream/execution/parallel.md](docs/content.zh/docs/dev/datastream/execution/parallel.md)
- [docs/content.zh/docs/dev/datastream/sinks.md](docs/content.zh/docs/dev/datastream/sinks.md)
- [docs/content.zh/docs/dev/datastream/sources.md](docs/content.zh/docs/dev/datastream/sources.md)
- [docs/content.zh/docs/ops/state/task_failure_recovery.md](docs/content.zh/docs/ops/state/task_failure_recovery.md)
- [docs/content/docs/dev/datastream/event-time/generating_watermarks.md](docs/content/docs/dev/datastream/event-time/generating_watermarks.md)
- [docs/content/docs/dev/datastream/execution/execution_configuration.md](docs/content/docs/dev/datastream/execution/execution_configuration.md)
- [docs/content/docs/dev/datastream/execution/parallel.md](docs/content/docs/dev/datastream/execution/parallel.md)
- [docs/content/docs/dev/datastream/sinks.md](docs/content/docs/dev/datastream/sinks.md)
- [docs/content/docs/dev/datastream/sources.md](docs/content/docs/dev/datastream/sources.md)
- [docs/content/docs/ops/state/task_failure_recovery.md](docs/content/docs/ops/state/task_failure_recovery.md)
- [docs/layouts/shortcodes/generated/expert_fault_tolerance_section.html](docs/layouts/shortcodes/generated/expert_fault_tolerance_section.html)
- [docs/layouts/shortcodes/generated/exponential_delay_restart_strategy_configuration.html](docs/layouts/shortcodes/generated/exponential_delay_restart_strategy_configuration.html)
- [docs/layouts/shortcodes/generated/restart_strategy_configuration.html](docs/layouts/shortcodes/generated/restart_strategy_configuration.html)
- [docs/static/fig/dev/datastream/SupportsPostCommitTopology.png](docs/static/fig/dev/datastream/SupportsPostCommitTopology.png)
- [docs/static/fig/dev/datastream/SupportsPreCommitTopology.png](docs/static/fig/dev/datastream/SupportsPreCommitTopology.png)
- [docs/static/fig/dev/datastream/SupportsPreWriteTopology.png](docs/static/fig/dev/datastream/SupportsPreWriteTopology.png)
- [flink-core/src/main/java/org/apache/flink/configuration/RestartStrategyOptions.java](flink-core/src/main/java/org/apache/flink/configuration/RestartStrategyOptions.java)
- [flink-core/src/main/java/org/apache/flink/util/concurrent/FutureUtils.java](flink-core/src/main/java/org/apache/flink/util/concurrent/FutureUtils.java)
- [flink-core/src/test/java/org/apache/flink/util/concurrent/ConjunctFutureTest.java](flink-core/src/test/java/org/apache/flink/util/concurrent/ConjunctFutureTest.java)
- [flink-core/src/test/java/org/apache/flink/util/concurrent/ExponentialBackoffRetryStrategyTest.java](flink-core/src/test/java/org/apache/flink/util/concurrent/ExponentialBackoffRetryStrategyTest.java)
- [flink-core/src/test/java/org/apache/flink/util/concurrent/FixedRetryStrategyTest.java](flink-core/src/test/java/org/apache/flink/util/concurrent/FixedRetryStrategyTest.java)
- [flink-core/src/test/java/org/apache/flink/util/concurrent/FutureUtilsTest.java](flink-core/src/test/java/org/apache/flink/util/concurrent/FutureUtilsTest.java)
- [flink-runtime-web/src/test/java/org/apache/flink/runtime/webmonitor/LeaderRetrievalHandlerTest.java](flink-runtime-web/src/test/java/org/apache/flink/runtime/webmonitor/LeaderRetrievalHandlerTest.java)
- [flink-runtime-web/src/test/java/org/apache/flink/runtime/webmonitor/WebMonitorUtilsTest.java](flink-runtime-web/src/test/java/org/apache/flink/runtime/webmonitor/WebMonitorUtilsTest.java)
- [flink-runtime-web/src/test/java/org/apache/flink/runtime/webmonitor/handlers/AllowNonRestoredStateQueryParameterTest.java](flink-runtime-web/src/test/java/org/apache/flink/runtime/webmonitor/handlers/AllowNonRestoredStateQueryParameterTest.java)
- [flink-runtime-web/src/test/java/org/apache/flink/runtime/webmonitor/handlers/JarDeleteHeadersTest.java](flink-runtime-web/src/test/java/org/apache/flink/runtime/webmonitor/handlers/JarDeleteHeadersTest.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/scheduler/stopwithsavepoint/StopWithSavepointStoppingException.java](flink-runtime/src/main/java/org/apache/flink/runtime/scheduler/stopwithsavepoint/StopWithSavepointStoppingException.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/scheduler/stopwithsavepoint/StopWithSavepointTerminationHandlerImpl.java](flink-runtime/src/main/java/org/apache/flink/runtime/scheduler/stopwithsavepoint/StopWithSavepointTerminationHandlerImpl.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/state/InternalPriorityQueue.java](flink-runtime/src/main/java/org/apache/flink/runtime/state/InternalPriorityQueue.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/jobmanager/BlobsCleanupITCase.java](flink-runtime/src/test/java/org/apache/flink/runtime/jobmanager/BlobsCleanupITCase.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/scheduler/stopwithsavepoint/StopWithSavepointTerminationHandlerImplTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/scheduler/stopwithsavepoint/StopWithSavepointTerminationHandlerImplTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/testutils/CommonTestUtils.java](flink-runtime/src/test/java/org/apache/flink/runtime/testutils/CommonTestUtils.java)
- [flink-test-utils-parent/flink-test-utils/src/main/java/org/apache/flink/streaming/util/TestStreamEnvironment.java](flink-test-utils-parent/flink-test-utils/src/main/java/org/apache/flink/streaming/util/TestStreamEnvironment.java)
- [flink-tests/src/test/java/org/apache/flink/runtime/jobmaster/JobMasterITCase.java](flink-tests/src/test/java/org/apache/flink/runtime/jobmaster/JobMasterITCase.java)
- [flink-tests/src/test/java/org/apache/flink/test/checkpointing/AutoRescalingITCase.java](flink-tests/src/test/java/org/apache/flink/test/checkpointing/AutoRescalingITCase.java)
- [flink-tests/src/test/java/org/apache/flink/test/checkpointing/CoStreamCheckpointingITCase.java](flink-tests/src/test/java/org/apache/flink/test/checkpointing/CoStreamCheckpointingITCase.java)
- [flink-tests/src/test/java/org/apache/flink/test/checkpointing/EventTimeWindowCheckpointingITCase.java](flink-tests/src/test/java/org/apache/flink/test/checkpointing/EventTimeWindowCheckpointingITCase.java)
- [flink-tests/src/test/java/org/apache/flink/test/checkpointing/KeyedStateCheckpointingITCase.java](flink-tests/src/test/java/org/apache/flink/test/checkpointing/KeyedStateCheckpointingITCase.java)
- [flink-tests/src/test/java/org/apache/flink/test/checkpointing/RecoveredStateFilteringLargeRecordITCase.java](flink-tests/src/test/java/org/apache/flink/test/checkpointing/RecoveredStateFilteringLargeRecordITCase.java)
- [flink-tests/src/test/java/org/apache/flink/test/checkpointing/RescaleCheckpointManuallyITCase.java](flink-tests/src/test/java/org/apache/flink/test/checkpointing/RescaleCheckpointManuallyITCase.java)
- [flink-tests/src/test/java/org/apache/flink/test/checkpointing/RescalingITCase.java](flink-tests/src/test/java/org/apache/flink/test/checkpointing/RescalingITCase.java)
- [flink-tests/src/test/java/org/apache/flink/test/checkpointing/SavepointFormatITCase.java](flink-tests/src/test/java/org/apache/flink/test/checkpointing/SavepointFormatITCase.java)
- [flink-tests/src/test/java/org/apache/flink/test/checkpointing/SavepointITCase.java](flink-tests/src/test/java/org/apache/flink/test/checkpointing/SavepointITCase.java)
- [flink-tests/src/test/java/org/apache/flink/test/checkpointing/TimersSavepointITCase.java](flink-tests/src/test/java/org/apache/flink/test/checkpointing/TimersSavepointITCase.java)
- [flink-tests/src/test/java/org/apache/flink/test/recovery/SimpleRecoveryExponentialDelayRestartStrategyITBase.java](flink-tests/src/test/java/org/apache/flink/test/recovery/SimpleRecoveryExponentialDelayRestartStrategyITBase.java)
- [flink-tests/src/test/java/org/apache/flink/test/recovery/SimpleRecoveryFailureRateStrategyITBase.java](flink-tests/src/test/java/org/apache/flink/test/recovery/SimpleRecoveryFailureRateStrategyITBase.java)
- [flink-tests/src/test/java/org/apache/flink/test/recovery/SimpleRecoveryFixedDelayRestartStrategyITBase.java](flink-tests/src/test/java/org/apache/flink/test/recovery/SimpleRecoveryFixedDelayRestartStrategyITBase.java)
- [flink-tests/src/test/java/org/apache/flink/test/recovery/UpdateJobResourceRequirementsRecoveryITCase.java](flink-tests/src/test/java/org/apache/flink/test/recovery/UpdateJobResourceRequirementsRecoveryITCase.java)
- [flink-tests/src/test/java/org/apache/flink/test/scheduling/AdaptiveSchedulerITCase.java](flink-tests/src/test/java/org/apache/flink/test/scheduling/AdaptiveSchedulerITCase.java)
- [flink-tests/src/test/java/org/apache/flink/test/scheduling/UpdateJobResourceRequirementsITCase.java](flink-tests/src/test/java/org/apache/flink/test/scheduling/UpdateJobResourceRequirementsITCase.java)
- [flink-tests/src/test/java/org/apache/flink/test/state/ChangelogCompatibilityITCase.java](flink-tests/src/test/java/org/apache/flink/test/state/ChangelogCompatibilityITCase.java)
- [flink-tests/src/test/java/org/apache/flink/test/state/ChangelogRecoveryCachingITCase.java](flink-tests/src/test/java/org/apache/flink/test/state/ChangelogRecoveryCachingITCase.java)
- [flink-tests/src/test/java/org/apache/flink/test/state/ChangelogRescalingITCase.java](flink-tests/src/test/java/org/apache/flink/test/state/ChangelogRescalingITCase.java)

</details>



This page provides a high-level overview of Flink's specialized libraries and advanced APIs that extend the core DataStream and Table/SQL processing capabilities. These tools allow for complex pattern recognition, offline state manipulation, and external state access.

## Complex Event Processing (CEP)

Flink CEP is a library designed to detect event patterns in data streams. It allows users to define complex sequences of events (patterns) and react to them. The library is built on top of the DataStream API and uses a Non-Deterministic Finite Automaton (NFA) engine to match patterns across streams.

Key concepts include:
*   **Pattern API**: A fluent interface to define matching conditions, sequences, and repetitions.
*   **PatternStream**: The result of applying a pattern to a `DataStream`, which can then be processed using `select` or `flatSelect` functions.
*   **NFA Engine**: The underlying execution model that handles state transitions as events arrive.

For details, see [Complex Event Processing (CEP)](#14.1).

**Sources:**
* `flink-tests/src/test/java/org/apache/flink/test/checkpointing/EventTimeWindowCheckpointingITCase.java` (Context on event-time processing used in CEP)

---

## State Processing API

The State Processing API (`flink-state-processing-api`) provides a way to read, write, and modify Flink savepoints and checkpoints offline using the DataSet or DataStream API (in batch mode). This is particularly useful for bootstrapping state for a new job, auditing existing state for compliance, or migrating state across different versions or configurations.

### Key Components

| Component | Responsibility |
| :--- | :--- |
| `SavepointReader` | Loads an existing savepoint to read operator state as a DataStream. |
| `SavepointWriter` | Creates a new savepoint or modifies an existing one by adding/replacing operator state. |
| `OperatorState` | Represents the non-keyed state within a savepoint. |
| `KeyedState` | Represents the keyed state, allowing access to values by key. |

### Savepoint Lifecycle Diagram

This diagram illustrates how the State Processing API interacts with the Flink runtime entities like `Savepoint` and `JobGraph`.

```mermaid
graph TD
    subgraph "Offline Processing"
        A["External Data (S3/HDFS)"] --> B["SavepointWriter"]
        B --> C["New Savepoint File"]
    end

    subgraph "Flink Runtime"
        C --> D["JobGraph (SavepointRestoreSettings)"]
        D --> E["TaskExecutor (State Restoration)"]
    end

    subgraph "Analysis"
        F["Existing Savepoint"] --> G["SavepointReader"]
        G --> H["DataStream/Batch Analysis"]
    end
```

For details, see [State Processing API](#14.2).

**Sources:**
* [flink-tests/src/test/java/org/apache/flink/test/checkpointing/SavepointITCase.java:55-55]() (SavepointRestoreSettings)
* [flink-tests/src/test/java/org/apache/flink/test/checkpointing/SavepointITCase.java:41-41]() (SavepointFormatType)
* [flink-tests/src/test/java/org/apache/flink/test/checkpointing/RescaleCheckpointManuallyITCase.java:77-78]() (Loading checkpoints for manual scaling)

---

## Queryable State

Queryable state allows external applications to query the internal state of a Flink job directly, without needing to sink that data to an external database. This turns Flink into a distributed key-value store where the "database" is updated in real-time by the streaming application.

*   **Queryable State Client**: An external Java client used to send asynchronous queries to the Flink cluster.
*   **State Descriptor**: Queries must provide the `StateDescriptor` (e.g., `ValueStateDescriptor`) to identify the type of state being accessed.

**Sources:**
* [flink-tests/src/test/java/org/apache/flink/test/checkpointing/AutoRescalingITCase.java:24-27]() (Usage of ListState and ValueState descriptors)
* [flink-tests/src/test/java/org/apache/flink/test/checkpointing/SavepointITCase.java:27-30]() (State descriptors used in state management)

---

## Advanced State Features and Rescaling

Advanced APIs in Flink also handle the evolution of jobs, such as changing parallelism (rescaling) or switching state backends. Flink supports rescaling from both savepoints and checkpoints, redistributing keyed and operator state across new task instances.

### Rescaling and Compatibility

Flink's runtime ensures that state remains consistent even when the number of tasks changes. This is handled by the `KeyGroupRangeAssignment` logic for keyed state and redistribution strategies for operator state.

```mermaid
graph LR
    subgraph "State Management Entities"
        SR["SavepointReader"]
        CR["CheckpointCoordinator"]
        SBS["StateBackend (RocksDB/HashMap)"]
    end

    subgraph "Execution Entities"
        TV["JobVertex"]
        TSM["TaskStateManager"]
    end

    CR -- "Triggers" --> SBS
    SBS -- "Persists to" --> SR
    SR -- "Restores" --> TSM
    TSM -- "Informs" --> TV
```

**Sources:**
* [flink-tests/src/test/java/org/apache/flink/test/checkpointing/AutoRescalingITCase.java:48-48]() (KeyGroupRangeAssignment)
* [flink-tests/src/test/java/org/apache/flink/test/checkpointing/RescaleCheckpointManuallyITCase.java:154-160]() (Logic for testing rescaling from checkpoints)
* [flink-tests/src/test/java/org/apache/flink/test/state/ChangelogCompatibilityITCase.java:64-66]() (Changelog state backend compatibility and recovery)
* [flink-runtime/src/test/java/org/apache/flink/runtime/testutils/CommonTestUtils.java:24-25]() (Checkpoint statistics and snapshots)

---

