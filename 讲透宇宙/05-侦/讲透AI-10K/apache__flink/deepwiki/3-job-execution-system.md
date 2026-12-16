<!-- source: DeepWiki mcp.deepwiki.com · repo apache/flink · page 3 Job Execution System · fetched 2026-11-19 -->

# Job Execution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flink-clients/src/main/java/org/apache/flink/client/deployment/ClusterClientJobClientAdapter.java](flink-clients/src/main/java/org/apache/flink/client/deployment/ClusterClientJobClientAdapter.java)
- [flink-clients/src/main/java/org/apache/flink/client/deployment/application/ApplicationDispatcherLeaderProcessFactoryFactory.java](flink-clients/src/main/java/org/apache/flink/client/deployment/application/ApplicationDispatcherLeaderProcessFactoryFactory.java)
- [flink-clients/src/main/java/org/apache/flink/client/deployment/application/EmbeddedJobClient.java](flink-clients/src/main/java/org/apache/flink/client/deployment/application/EmbeddedJobClient.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/Dispatcher.java](flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/Dispatcher.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/DispatcherFactory.java](flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/DispatcherFactory.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/DispatcherGateway.java](flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/DispatcherGateway.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/DispatcherServices.java](flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/DispatcherServices.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/SessionDispatcherFactory.java](flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/SessionDispatcherFactory.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/StandaloneDispatcher.java](flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/StandaloneDispatcher.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/TriggerSavepointMode.java](flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/TriggerSavepointMode.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/runner/AbstractDispatcherLeaderProcess.java](flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/runner/AbstractDispatcherLeaderProcess.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/runner/DefaultDispatcherGatewayServiceFactory.java](flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/runner/DefaultDispatcherGatewayServiceFactory.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/runner/DefaultDispatcherRunnerFactory.java](flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/runner/DefaultDispatcherRunnerFactory.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/runner/DispatcherLeaderProcessFactoryFactory.java](flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/runner/DispatcherLeaderProcessFactoryFactory.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/runner/DispatcherRunnerFactory.java](flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/runner/DispatcherRunnerFactory.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/runner/SessionDispatcherLeaderProcessFactory.java](flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/runner/SessionDispatcherLeaderProcessFactory.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/runner/SessionDispatcherLeaderProcessFactoryFactory.java](flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/runner/SessionDispatcherLeaderProcessFactoryFactory.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/entrypoint/component/DefaultDispatcherResourceManagerComponentFactory.java](flink-runtime/src/main/java/org/apache/flink/runtime/entrypoint/component/DefaultDispatcherResourceManagerComponentFactory.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/executiongraph/AccessExecutionGraph.java](flink-runtime/src/main/java/org/apache/flink/runtime/executiongraph/AccessExecutionGraph.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/executiongraph/ArchivedExecutionGraph.java](flink-runtime/src/main/java/org/apache/flink/runtime/executiongraph/ArchivedExecutionGraph.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/executiongraph/DefaultExecutionGraph.java](flink-runtime/src/main/java/org/apache/flink/runtime/executiongraph/DefaultExecutionGraph.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/executiongraph/DefaultExecutionGraphBuilder.java](flink-runtime/src/main/java/org/apache/flink/runtime/executiongraph/DefaultExecutionGraphBuilder.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/executiongraph/Execution.java](flink-runtime/src/main/java/org/apache/flink/runtime/executiongraph/Execution.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/executiongraph/ExecutionGraph.java](flink-runtime/src/main/java/org/apache/flink/runtime/executiongraph/ExecutionGraph.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/executiongraph/ExecutionGraphID.java](flink-runtime/src/main/java/org/apache/flink/runtime/executiongraph/ExecutionGraphID.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/executiongraph/ExecutionVertex.java](flink-runtime/src/main/java/org/apache/flink/runtime/executiongraph/ExecutionVertex.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/executiongraph/InternalExecutionGraphAccessor.java](flink-runtime/src/main/java/org/apache/flink/runtime/executiongraph/InternalExecutionGraphAccessor.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/executiongraph/SpeculativeExecutionVertex.java](flink-runtime/src/main/java/org/apache/flink/runtime/executiongraph/SpeculativeExecutionVertex.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/jobmaster/factories/DefaultJobMasterServiceProcessFactory.java](flink-runtime/src/main/java/org/apache/flink/runtime/jobmaster/factories/DefaultJobMasterServiceProcessFactory.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/jobmaster/slotpool/PhysicalSlotProvider.java](flink-runtime/src/main/java/org/apache/flink/runtime/jobmaster/slotpool/PhysicalSlotProvider.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/minicluster/MiniClusterJobClient.java](flink-runtime/src/main/java/org/apache/flink/runtime/minicluster/MiniClusterJobClient.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/rest/handler/job/checkpoints/CheckpointConfigHandler.java](flink-runtime/src/main/java/org/apache/flink/runtime/rest/handler/job/checkpoints/CheckpointConfigHandler.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/rest/messages/checkpoints/CheckpointConfigInfo.java](flink-runtime/src/main/java/org/apache/flink/runtime/rest/messages/checkpoints/CheckpointConfigInfo.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/scheduler/DefaultExecutionDeployer.java](flink-runtime/src/main/java/org/apache/flink/runtime/scheduler/DefaultExecutionDeployer.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/scheduler/DefaultExecutionGraphFactory.java](flink-runtime/src/main/java/org/apache/flink/runtime/scheduler/DefaultExecutionGraphFactory.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/scheduler/DefaultScheduler.java](flink-runtime/src/main/java/org/apache/flink/runtime/scheduler/DefaultScheduler.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/scheduler/ExecutionDeployer.java](flink-runtime/src/main/java/org/apache/flink/runtime/scheduler/ExecutionDeployer.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/scheduler/ExecutionGraphFactory.java](flink-runtime/src/main/java/org/apache/flink/runtime/scheduler/ExecutionGraphFactory.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/scheduler/ExecutionGraphHandler.java](flink-runtime/src/main/java/org/apache/flink/runtime/scheduler/ExecutionGraphHandler.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/scheduler/ExecutionSlotAllocator.java](flink-runtime/src/main/java/org/apache/flink/runtime/scheduler/ExecutionSlotAllocator.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/scheduler/SimpleExecutionSlotAllocator.java](flink-runtime/src/main/java/org/apache/flink/runtime/scheduler/SimpleExecutionSlotAllocator.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/scheduler/SlotSharingExecutionSlotAllocator.java](flink-runtime/src/main/java/org/apache/flink/runtime/scheduler/SlotSharingExecutionSlotAllocator.java)
- [flink-runtime/src/main/java/org/apache/flink/runtime/webmonitor/RestfulGateway.java](flink-runtime/src/main/java/org/apache/flink/runtime/webmonitor/RestfulGateway.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/dispatcher/AbstractDispatcherTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/dispatcher/AbstractDispatcherTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/dispatcher/DispatcherCleanupITCase.java](flink-runtime/src/test/java/org/apache/flink/runtime/dispatcher/DispatcherCleanupITCase.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/dispatcher/DispatcherResourceCleanupTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/dispatcher/DispatcherResourceCleanupTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/dispatcher/DispatcherTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/dispatcher/DispatcherTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/dispatcher/TestingDispatcher.java](flink-runtime/src/test/java/org/apache/flink/runtime/dispatcher/TestingDispatcher.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/dispatcher/TestingPartialDispatcherServices.java](flink-runtime/src/test/java/org/apache/flink/runtime/dispatcher/TestingPartialDispatcherServices.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/dispatcher/runner/DefaultDispatcherRunnerITCase.java](flink-runtime/src/test/java/org/apache/flink/runtime/dispatcher/runner/DefaultDispatcherRunnerITCase.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/dispatcher/runner/ZooKeeperDefaultDispatcherRunnerTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/dispatcher/runner/ZooKeeperDefaultDispatcherRunnerTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/entrypoint/ClusterEntrypointTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/entrypoint/ClusterEntrypointTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/executiongraph/ArchivedExecutionGraphTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/executiongraph/ArchivedExecutionGraphTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/executiongraph/SpeculativeExecutionVertexTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/executiongraph/SpeculativeExecutionVertexTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/executiongraph/TestingDefaultExecutionGraphBuilder.java](flink-runtime/src/test/java/org/apache/flink/runtime/executiongraph/TestingDefaultExecutionGraphBuilder.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/jobmaster/slotpool/PhysicalSlotProviderImplWithDefaultSlotSelectionStrategyTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/jobmaster/slotpool/PhysicalSlotProviderImplWithDefaultSlotSelectionStrategyTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/jobmaster/slotpool/PhysicalSlotProviderImplWithSpreadOutStrategyTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/jobmaster/slotpool/PhysicalSlotProviderImplWithSpreadOutStrategyTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/jobmaster/slotpool/SlotPoolBatchSlotRequestTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/jobmaster/slotpool/SlotPoolBatchSlotRequestTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/rest/handler/legacy/utils/ArchivedExecutionGraphBuilder.java](flink-runtime/src/test/java/org/apache/flink/runtime/rest/handler/legacy/utils/ArchivedExecutionGraphBuilder.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/rest/messages/checkpoints/CheckpointConfigInfoTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/rest/messages/checkpoints/CheckpointConfigInfoTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/scheduler/DefaultExecutionDeployerTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/scheduler/DefaultExecutionDeployerTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/scheduler/DefaultExecutionGraphFactoryTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/scheduler/DefaultExecutionGraphFactoryTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/scheduler/SimpleExecutionSlotAllocatorTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/scheduler/SimpleExecutionSlotAllocatorTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/scheduler/SlotSharingExecutionSlotAllocatorTest.java](flink-runtime/src/test/java/org/apache/flink/runtime/scheduler/SlotSharingExecutionSlotAllocatorTest.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/scheduler/TestExecutionSlotAllocator.java](flink-runtime/src/test/java/org/apache/flink/runtime/scheduler/TestExecutionSlotAllocator.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/scheduler/TestingPhysicalSlotProvider.java](flink-runtime/src/test/java/org/apache/flink/runtime/scheduler/TestingPhysicalSlotProvider.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/scheduler/adaptive/StateTrackingMockExecutionGraph.java](flink-runtime/src/test/java/org/apache/flink/runtime/scheduler/adaptive/StateTrackingMockExecutionGraph.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/webmonitor/TestingDispatcherGateway.java](flink-runtime/src/test/java/org/apache/flink/runtime/webmonitor/TestingDispatcherGateway.java)
- [flink-runtime/src/test/java/org/apache/flink/runtime/webmonitor/TestingRestfulGateway.java](flink-runtime/src/test/java/org/apache/flink/runtime/webmonitor/TestingRestfulGateway.java)

</details>



## Purpose and Scope

The Job Execution System is responsible for managing the complete lifecycle of Flink jobs from submission to completion, including job scheduling, execution coordination, resource management, and cleanup. This system handles both session mode jobs and application mode deployments, ensuring fault tolerance and efficient resource utilization across the Flink cluster.

For information about the streaming processing execution model within jobs, see [Streaming Processing](#4). For details about job scheduling and resource allocation, see [Adaptive Scheduler](#3.2).

## Core Architecture

The job execution system is built around several key components that work together to manage job lifecycles:

```mermaid
graph TB
    subgraph "Job Submission Layer"
        Client["Client"]
        REST["REST API"]
        UI["Web UI"]
    end
    
    subgraph "Dispatcher Layer" 
        Dispatcher["Dispatcher"]
        DispatcherGateway["DispatcherGateway"]
        Bootstrap["DispatcherBootstrap"]
    end
    
    subgraph "Job Management"
        JobManagerRunnerRegistry["JobManagerRunnerRegistry"]
        JobManagerRunner["JobManagerRunner"]
        JobMaster["JobMaster"]
    end
    
    subgraph "Persistence & Recovery"
        ExecutionPlanWriter["ExecutionPlanWriter"]
        JobResultStore["JobResultStore"]
        HAServices["HighAvailabilityServices"]
    end
    
    subgraph "Resource Management"
        ResourceCleaner["ResourceCleaner"]
        CleanupRunner["CleanupRunner"]
        BlobServer["BlobServer"]
    end
    
    Client --> DispatcherGateway
    REST --> DispatcherGateway
    UI --> DispatcherGateway
    DispatcherGateway --> Dispatcher
    Bootstrap --> Dispatcher
    
    Dispatcher --> JobManagerRunnerRegistry
    Dispatcher --> ExecutionPlanWriter
    Dispatcher --> JobResultStore
    
    JobManagerRunnerRegistry --> JobManagerRunner
    JobManagerRunner --> JobMaster
    
    Dispatcher --> ResourceCleaner
    ResourceCleaner --> CleanupRunner
    ResourceCleaner --> BlobServer
    
    HAServices --> ExecutionPlanWriter
    HAServices --> JobResultStore
```

**Sources:** [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/Dispatcher.java:140-150](), [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/DispatcherGateway.java:1-30](), [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/JobManagerRunnerRegistry.java:1-30]()

## Dispatcher Component

The `Dispatcher` serves as the central coordination point for job execution, implementing the `DispatcherGateway` interface to provide job management operations:

```mermaid
graph LR
    subgraph "Dispatcher Core"
        submitJob["submitJob()"]
        cancelJob["cancelJob()"]
        listJobs["listJobs()"]
        requestJob["requestJob()"]
    end
    
    subgraph "Job Registry"
        JobManagerRunnerRegistry["JobManagerRunnerRegistry"]
        isRegistered["isRegistered()"]
        register["register()"]
        get["get()"]
    end
    
    subgraph "Persistence"
        ExecutionPlanWriter["ExecutionPlanWriter"]
        putExecutionPlan["putExecutionPlan()"]
        removeExecutionPlan["removeExecutionPlan()"]
    end
    
    subgraph "Lifecycle Management"
        createJobMasterRunner["createJobMasterRunner()"]
        runJob["runJob()"]
        handleJobManagerRunnerResult["handleJobManagerRunnerResult()"]
    end
    
    submitJob --> putExecutionPlan
    submitJob --> createJobMasterRunner
    createJobMasterRunner --> runJob
    runJob --> register
    
    cancelJob --> get
    listJobs --> JobManagerRunnerRegistry
    requestJob --> get
```

**Sources:** [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/Dispatcher.java:522-562](), [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/Dispatcher.java:650-672](), [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/Dispatcher.java:674-716]()

### Job Submission Flow

The job submission process follows a well-defined sequence that ensures proper validation, persistence, and execution. When a job is submitted, the `Dispatcher` first checks if the job is already in a globally terminal state [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/Dispatcher.java:525-535](). If not, it persists the `ExecutionPlan` (formerly `JobGraph`) and starts a `JobManagerRunner` [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/Dispatcher.java:540-555]().

```mermaid
sequenceDiagram
    participant Client
    participant DispatcherGateway
    participant Dispatcher
    participant ExecutionPlanWriter
    participant JobManagerRunnerFactory
    participant JobManagerRunner
    participant JobManagerRunnerRegistry

    Client->>DispatcherGateway: submitJob(executionPlan, timeout)
    DispatcherGateway->>Dispatcher: submitJob()
    
    Dispatcher->>Dispatcher: isInGloballyTerminalState(jobId)
    
    alt Job not terminated
        Dispatcher->>Dispatcher: internalSubmitJob(executionPlan)
        Dispatcher->>ExecutionPlanWriter: putExecutionPlan(executionPlan)
        Dispatcher->>JobManagerRunnerFactory: createJobManagerRunner()
        JobManagerRunnerFactory-->>Dispatcher: jobManagerRunner
        Dispatcher->>JobManagerRunner: start()
        Dispatcher->>JobManagerRunnerRegistry: register(jobManagerRunner)
        Dispatcher-->>Client: Acknowledge
    else Job already terminated
        Dispatcher-->>Client: DuplicateJobSubmissionException
    end
```

For details on the creation of the `JobGraph` and routing to the `JobMaster`, see [Job Submission and Dispatcher](#3.1).

**Sources:** [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/Dispatcher.java:522-562](), [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/Dispatcher.java:592-613](), [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/Dispatcher.java:644-648]()

## Execution Graph and Task Deployment

Once a job is accepted, it is represented as an `ExecutionGraph`. The `DefaultExecutionGraph` decomposes the job into parallel subtasks represented by `ExecutionVertex` [flink-runtime/src/main/java/org/apache/flink/runtime/executiongraph/ExecutionVertex.java:60-61](). Each vertex tracks its state through `Execution` objects [flink-runtime/src/main/java/org/apache/flink/runtime/executiongraph/Execution.java:122-123]().

The `DefaultExecutionGraphBuilder` is the primary utility for transforming a `JobGraph` into an executable graph [flink-runtime/src/main/java/org/apache/flink/runtime/executiongraph/DefaultExecutionGraphBuilder.java:77-104](). During deployment, the `TaskDeploymentDescriptorFactory` creates the necessary data structures to ship the task to a `TaskManager` [flink-runtime/src/main/java/org/apache/flink/runtime/executiongraph/DefaultExecutionGraphBuilder.java:133-145]().

For details on task lifecycle and execution threads, see [Task Execution](#3.3).

**Sources:** [flink-runtime/src/main/java/org/apache/flink/runtime/executiongraph/DefaultExecutionGraph.java:135-138](), [flink-runtime/src/main/java/org/apache/flink/runtime/executiongraph/ExecutionVertex.java:60-61](), [flink-runtime/src/main/java/org/apache/flink/runtime/executiongraph/Execution.java:122-123]()

## Application Mode Execution

In Application Mode, the user's `main()` method is executed on the cluster. The `Dispatcher` supports this by handling `AbstractApplication` types [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/Dispatcher.java:42-45]().

### Application Lifecycle Management

The application mode handles different execution scenarios and provides proper cleanup:

| Scenario | Handling | Code Entity |
|----------|----------|---------------|
| Application Submission | Starts a `JobManagerRunner` for the application | `Dispatcher#runApplication` [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/Dispatcher.java:1120-1135]() |
| Result Storage | Stores the result of an application execution | `ApplicationResultStore` [flink-runtime/src/main/java/org/apache/flink/runtime/highavailability/ApplicationResultStore.java:1-30]() |
| Recovery | Recovers applications from a persistent store | `ApplicationStore` [flink-runtime/src/main/java/org/apache/flink/runtime/jobmanager/ApplicationStore.java:1-30]() |

**Sources:** [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/Dispatcher.java:1120-1135](), [flink-runtime/src/test/java/org/apache/flink/runtime/dispatcher/DispatcherResourceCleanupTest.java:137-140]()

## Resource Management and Cleanup

The job execution system implements comprehensive resource cleanup through the `ResourceCleaner` infrastructure. The `DispatcherResourceCleanerFactory` creates cleaners for both local (Dispatcher-specific) and global (cluster-wide) resources [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/cleanup/DispatcherResourceCleanerFactory.java:57-60]().

```mermaid
graph TB
    subgraph "Cleanup Coordination"
        DispatcherResourceCleanerFactory["DispatcherResourceCleanerFactory"]
        DefaultResourceCleaner["DefaultResourceCleaner"]
        ResourceCleaner["ResourceCleaner"]
    end
    
    subgraph "Local Cleanup"
        JobManagerRunnerRegistry["JobManagerRunnerRegistry"]
        ExecutionPlanWriter["ExecutionPlanWriter"] 
        BlobServer["BlobServer"]
        JobManagerMetricGroup["JobManagerMetricGroup"]
    end
    
    subgraph "Global Cleanup"
        HighAvailabilityServices["HighAvailabilityServices"]
        CheckpointResourcesCleanupRunner["CheckpointResourcesCleanupRunner"]
    end
    
    subgraph "Cleanup Execution"
        RetryStrategy["RetryStrategy"]
        ComponentMainThreadExecutor["ComponentMainThreadExecutor"]
        cleanupAsync["cleanupAsync()"]
    end
    
    DispatcherResourceCleanerFactory --> DefaultResourceCleaner
    DefaultResourceCleaner --> ResourceCleaner
    
    ResourceCleaner --> JobManagerRunnerRegistry
    ResourceCleaner --> ExecutionPlanWriter
    ResourceCleaner --> BlobServer
    ResourceCleaner --> JobManagerMetricGroup
    
    ResourceCleaner --> HighAvailabilityServices
    ResourceCleaner --> CheckpointResourcesCleanupRunner
    
    DefaultResourceCleaner --> RetryStrategy
    DefaultResourceCleaner --> ComponentMainThreadExecutor
    DefaultResourceCleaner --> cleanupAsync
```

**Sources:** [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/cleanup/DispatcherResourceCleanerFactory.java:44-103](), [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/Dispatcher.java:58-61]()

## Batch and Adaptive Scheduling

Flink supports specialized scheduling for different workloads:
- **Adaptive Scheduler**: Automatically adjusts job parallelism based on available slots. For details, see [Adaptive Scheduler](#3.2).
- **Adaptive Batch Scheduler**: Specifically optimized for batch jobs, allowing for dynamic parallelism determination. It uses the `SpeculativeExecutionVertex` to handle slow tasks by launching concurrent attempts [flink-runtime/src/main/java/org/apache/flink/runtime/executiongraph/SpeculativeExecutionVertex.java:44-46](). For details, see [Batch Scheduling and Speculative Execution](#3.4).

**Sources:** [flink-runtime/src/main/java/org/apache/flink/runtime/scheduler/DefaultScheduler.java:85-98](), [flink-runtime/src/main/java/org/apache/flink/runtime/executiongraph/SpeculativeExecutionVertex.java:79-84]()

## Fault Tolerance and Recovery

The system provides robust fault tolerance through job result persistence and recovery mechanisms. The `JobResultStore` tracks terminal job states to ensure that cleanup and recovery can happen reliably across Dispatcher restarts [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/Dispatcher.java:74-75]().

The `DefaultScheduler` coordinates the restart of failed tasks using a `FailoverStrategy` and `RestartBackoffTimeStrategy` [flink-runtime/src/main/java/org/apache/flink/runtime/scheduler/DefaultScheduler.java:114-129]().

**Sources:** [flink-runtime/src/main/java/org/apache/flink/runtime/dispatcher/Dispatcher.java:402-407](), [flink-runtime/src/main/java/org/apache/flink/runtime/scheduler/DefaultScheduler.java:93-100]()

---

