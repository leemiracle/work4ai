<!-- source: DeepWiki mcp.deepwiki.com · repo pachyderm/pachyderm · page 4 Pipeline Processing System (PPS) · fetched 2026-11-28 -->

# Pipeline Processing System (PPS)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [proto-docs.json](proto-docs.json)
- [proto-docs.md](proto-docs.md)
- [python-sdk/pachyderm_sdk/api/pfs/__init__.py](python-sdk/pachyderm_sdk/api/pfs/__init__.py)
- [python-sdk/pachyderm_sdk/api/pjs/__init__.py](python-sdk/pachyderm_sdk/api/pjs/__init__.py)
- [python-sdk/pachyderm_sdk/api/pps/__init__.py](python-sdk/pachyderm_sdk/api/pps/__init__.py)
- [src/client/option.go](src/client/option.go)
- [src/client/pfs_file.go](src/client/pfs_file.go)
- [src/internal/client/pfs.go](src/internal/client/pfs.go)
- [src/internal/client/pps.go](src/internal/client/pps.go)
- [src/internal/jsonschema/BUILD.bazel](src/internal/jsonschema/BUILD.bazel)
- [src/internal/jsonschema/pfs_v2/CommitInfo.schema.json](src/internal/jsonschema/pfs_v2/CommitInfo.schema.json)
- [src/internal/jsonschema/pfs_v2/CommitSetInfo.schema.json](src/internal/jsonschema/pfs_v2/CommitSetInfo.schema.json)
- [src/internal/jsonschema/pps_v2/PipelineInfo.schema.json](src/internal/jsonschema/pps_v2/PipelineInfo.schema.json)
- [src/internal/jsonschema/pps_v2/PipelineInfos.schema.json](src/internal/jsonschema/pps_v2/PipelineInfos.schema.json)
- [src/internal/ppsutil/util.go](src/internal/ppsutil/util.go)
- [src/openapi/pachyderm_api.swagger.json](src/openapi/pachyderm_api.swagger.json)
- [src/pfs/pfs.pb.validate.go](src/pfs/pfs.pb.validate.go)
- [src/pfs/pfs.pb.zap.go](src/pfs/pfs.pb.zap.go)
- [src/pjs/pjs.pb.go](src/pjs/pjs.pb.go)
- [src/pjs/pjs.pb.validate.go](src/pjs/pjs.pb.validate.go)
- [src/pjs/pjs.pb.zap.go](src/pjs/pjs.pb.zap.go)
- [src/pjs/pjs.proto](src/pjs/pjs.proto)
- [src/pps/pps.pb.go](src/pps/pps.pb.go)
- [src/pps/pps.pb.validate.go](src/pps/pps.pb.validate.go)
- [src/pps/pps.pb.zap.go](src/pps/pps.pb.zap.go)
- [src/pps/pps.proto](src/pps/pps.proto)
- [src/server/pps/server/api_server_test.go](src/server/pps/server/api_server_test.go)
- [src/server/pps/server/infra_driver.go](src/server/pps/server/infra_driver.go)
- [src/server/pps/server/kube_driver.go](src/server/pps/server/kube_driver.go)
- [src/server/pps/server/master.go](src/server/pps/server/master.go)
- [src/server/pps/server/monitor.go](src/server/pps/server/monitor.go)
- [src/server/pps/server/pipeline_controller.go](src/server/pps/server/pipeline_controller.go)
- [src/server/pps/server/pipeline_state_driver.go](src/server/pps/server/pipeline_state_driver.go)
- [src/server/pps/server/poller.go](src/server/pps/server/poller.go)
- [src/server/pps/server/s3g_sidecar.go](src/server/pps/server/s3g_sidecar.go)
- [src/server/pps/server/s3g_sidecar_test.go](src/server/pps/server/s3g_sidecar_test.go)
- [src/server/worker/common/common.go](src/server/worker/common/common.go)
- [src/server/worker/common/common.pb.go](src/server/worker/common/common.pb.go)
- [src/server/worker/common/common.proto](src/server/worker/common/common.proto)
- [src/server/worker/datum/datum.go](src/server/worker/datum/datum.go)
- [src/server/worker/datum/iterator.go](src/server/worker/datum/iterator.go)
- [src/server/worker/datum/iterator_bench_test.go](src/server/worker/datum/iterator_bench_test.go)
- [src/server/worker/datum/iterator_test.go](src/server/worker/datum/iterator_test.go)
- [src/server/worker/datum/option.go](src/server/worker/datum/option.go)
- [src/server/worker/driver/driver.go](src/server/worker/driver/driver.go)
- [src/server/worker/driver/driver_test.go](src/server/worker/driver/driver_test.go)
- [src/server/worker/driver/driver_unix.go](src/server/worker/driver/driver_unix.go)
- [src/server/worker/driver/driver_windows.go](src/server/worker/driver/driver_windows.go)
- [src/server/worker/logs/logger.go](src/server/worker/logs/logger.go)
- [src/server/worker/pipeline/service/BUILD.bazel](src/server/worker/pipeline/service/BUILD.bazel)
- [src/server/worker/pipeline/service/service.go](src/server/worker/pipeline/service/service.go)
- [src/server/worker/pipeline/transform/common_test.go](src/server/worker/pipeline/transform/common_test.go)
- [src/server/worker/pipeline/transform/registry.go](src/server/worker/pipeline/transform/registry.go)
- [src/server/worker/pipeline/transform/status.go](src/server/worker/pipeline/transform/status.go)
- [src/server/worker/pipeline/transform/transform_test.go](src/server/worker/pipeline/transform/transform_test.go)
- [src/server/worker/pipeline/transform/worker.go](src/server/worker/pipeline/transform/worker.go)
- [src/server/worker/stats/stats_test.go](src/server/worker/stats/stats_test.go)
- [src/typescript/pfs/pfs.pb.ts](src/typescript/pfs/pfs.pb.ts)
- [src/typescript/pjs/pjs.pb.ts](src/typescript/pjs/pjs.pb.ts)
- [src/typescript/pps/pps.pb.ts](src/typescript/pps/pps.pb.ts)

</details>



The Pipeline Processing System (PPS) is the core component of Pachyderm responsible for executing data transformations. It manages the lifecycle of pipelines, schedules and executes jobs, and coordinates the worker processes that run user code on data. This document explains the architecture and operations of PPS, focusing on its internal components and how they interact.

For information about creating and managing pipelines from a user perspective, see [Pipeline Concepts](#4.1) and [Pipeline Specification](#4.2).

## Architecture Overview

PPS consists of several key components that work together to process data through user-defined pipelines:

```mermaid
graph TD
    subgraph "PPS Control Plane"
        PPSMaster["ppsMaster"] -->|"Spawns & Manages"| PipelineCtrl["pipelineController"]
        PPSMaster -->|"Manages"| Poller["Pipeline Poller"]
        PPSMaster -->|"Monitors"| PodPoller["Pod Poller"]
        PipelineCtrl -->|"Controls"| KubeDriver["InfraDriver (Kubernetes)"]
        PipelineCtrl -->|"Updates"| StateDriver["PipelineStateDriver"]
    end

    subgraph "State Management"
        StateDriver -->|"Reads/Writes"| PipelineInfo["PipelineInfo DB"]
        StateDriver -->|"Manages"| States["Pipeline States"]
        States --> STARTING["STARTING"]
        States --> RUNNING["RUNNING"]
        States --> RESTARTING["RESTARTING"]
        States --> FAILURE["FAILURE"]
        States --> PAUSED["PAUSED"]
        States --> STANDBY["STANDBY"]
        States --> CRASHING["CRASHING"]
    end

    subgraph "Pipeline Execution"
        KubeDriver -->|"Creates"| Workers["Worker Pods"]
        Workers -->|"Contains"| UserContainer["User Container"]
        Workers -->|"Contains"| SidecarContainer["Sidecar Container"]
        SidecarContainer --> S3G["S3 Gateway (optional)"]
        Workers -->|"Process"| Datums["Datums"]
    end

    subgraph "Resource Access"
        Workers -->|"Reads From"| PFSInput["PFS Input Data"]
        Workers -->|"Writes To"| PFSOutput["PFS Output Repo"]
    end
```

Sources: [src/server/pps/server/master.go:138-225](https://github.com/pachyderm/pachyderm/blob/master/src/server/pps/server/master.go), [src/server/pps/server/pipeline_controller.go:214-257](https://github.com/pachyderm/pachyderm/blob/master/src/server/pps/server/pipeline_controller.go)

### Key Components

1. **PPS Master**: The central controller that manages the entire PPS subsystem. It spawns pipeline controllers and manages various monitors.

2. **Pipeline Controller**: Manages individual pipeline lifecycles, handling state transitions, scaling operations, and resource management.

3. **Infrastructure Driver**: Abstracts interactions with Kubernetes to create and manage pipeline worker resources.

4. **Pipeline State Driver**: Handles state transitions and persistence for pipelines.

5. **Worker Pods**: The Kubernetes pods that execute user code on data chunks (datums).

Sources: [src/server/pps/server/master.go:104-136](https://github.com/pachyderm/pachyderm/blob/master/src/server/pps/server/master.go), [src/server/pps/server/pipeline_controller.go:214-257](https://github.com/pachyderm/pachyderm/blob/master/src/server/pps/server/pipeline_controller.go)

## Pipeline Lifecycle

A pipeline goes through various states throughout its lifetime. The Pipeline Controller monitors and manages these state transitions:

```mermaid
stateDiagram-v2
    [*] --> STARTING: CreatePipeline
    
    STARTING --> RUNNING: Resources Ready
    STARTING --> STANDBY: Autoscaling & No Input
    STARTING --> PAUSED: Pipeline Stopped
    
    RUNNING --> STANDBY: No Commits to Process
    RUNNING --> CRASHING: Worker Failures
    RUNNING --> PAUSED: User Stops Pipeline
    RUNNING --> RESTARTING: RC Missing
    
    STANDBY --> RUNNING: New Commit Arrives
    STANDBY --> PAUSED: User Stops Pipeline
    
    CRASHING --> RUNNING: Workers Healthy
    CRASHING --> PAUSED: User Stops Pipeline
    
    PAUSED --> RUNNING: User Starts Pipeline
    PAUSED --> STANDBY: Autoscaling & Started
    
    RESTARTING --> RUNNING: Resources Recreated
    
    RUNNING --> FAILURE: Unrecoverable Error
    STANDBY --> FAILURE: Unrecoverable Error
    CRASHING --> FAILURE: Unrecoverable Error
    RESTARTING --> FAILURE: Unrecoverable Error
    
    FAILURE --> [*]: Pipeline Deleted
    PAUSED --> [*]: Pipeline Deleted
    RUNNING --> [*]: Pipeline Deleted
    STANDBY --> [*]: Pipeline Deleted
```

Sources: [src/pps/pps.proto:212-252](https://github.com/pachyderm/pachyderm/blob/master/src/pps/pps.proto), [src/server/pps/server/pipeline_controller.go:389-486](https://github.com/pachyderm/pachyderm/blob/master/src/server/pps/server/pipeline_controller.go)

### Pipeline State Descriptions

| State | Description |
|-------|-------------|
| `PIPELINE_STARTING` | Initial state after pipeline creation. PipelineInfo and spec commit exist, but resources may not be fully created. |
| `PIPELINE_RUNNING` | Pipeline is running normally with all required resources created. |
| `PIPELINE_RESTARTING` | Pipeline is restarting after an error. In exponential backoff before retry. |
| `PIPELINE_FAILURE` | Pipeline has encountered unrecoverable errors and won't be retried. Requires manual intervention. |
| `PIPELINE_PAUSED` | Pipeline has been explicitly stopped by the user. |
| `PIPELINE_STANDBY` | Pipeline is functional but has no data to process. Used with auto-scaling to save resources. |
| `PIPELINE_CRASHING` | Pipeline's workers are failing or unable to come up. May resolve itself. |

Sources: [src/pps/pps.proto:212-252](https://github.com/pachyderm/pachyderm/blob/master/src/pps/pps.proto)

## Job Execution Flow

When a new commit is created in a pipeline's input repository, PPS creates and executes a job to process that data:

```mermaid
sequenceDiagram
    participant PFS as "PFS System"
    participant PPS as "PPS Master"
    participant PC as "Pipeline Controller"
    participant Monitor as "Pipeline Monitor"
    participant Worker as "Worker Pods"
    participant Output as "Output Repository"
    
    PFS->>PPS: New Commit Notification
    Note over PPS,PC: If pipeline in STANDBY
    Monitor->>PC: Wake Pipeline (STANDBY->RUNNING)
    PC->>Worker: Scale Up Workers
    
    PPS->>+Worker: Create Job
    Worker->>Worker: Load JobInfo
    Worker->>Worker: Wait for Input Commits Ready
    Worker->>Worker: Update Job State to RUNNING
    
    Note over Worker: Process Datums
    Worker->>Worker: Create Parallel Datums
    Worker->>Worker: Create Datum Sets
    Worker->>Worker: Process Datum Sets
    
    alt No errors during processing
        Worker->>Output: Store Output
        Worker->>PPS: Update Job Stats
        Worker->>-PPS: Set Job to SUCCESS
    else Errors during processing
        Worker->>PPS: Set Job to FAILURE
    end
```

Sources: [src/server/worker/driver/driver.go:106-204](https://github.com/pachyderm/pachyderm/blob/master/src/server/worker/driver/driver.go), [src/server/worker/pipeline/transform/registry.go:106-204](https://github.com/pachyderm/pachyderm/blob/master/src/server/worker/pipeline/transform/registry.go), [src/server/pps/server/monitor.go:86-241](https://github.com/pachyderm/pachyderm/blob/master/src/server/pps/server/monitor.go)

### Job States

Jobs progress through various states during execution:

| State | Description |
|-------|-------------|
| `JOB_CREATED` | Initial state when job is created |
| `JOB_STARTING` | Job is starting but not yet processing data |
| `JOB_RUNNING` | Job is actively processing datums |
| `JOB_EGRESSING` | Job is egressing data to external storage |
| `JOB_FINISHING` | Job is completing successful execution |
| `JOB_SUCCESS` | Job has completed successfully |
| `JOB_FAILURE` | Job has failed due to errors |
| `JOB_KILLED` | Job was manually stopped |
| `JOB_UNRUNNABLE` | Job cannot run due to upstream pipeline failures |

Sources: [src/pps/pps.proto:32-45](https://github.com/pachyderm/pachyderm/blob/master/src/pps/pps.proto)

## Worker Architecture

Workers are the components responsible for executing user code on datums. Each worker runs in a Kubernetes pod with at least two containers:

```mermaid
graph TD
    subgraph "Worker Pod"
        User["User Container"]
        Sidecar["Sidecar Container"]
        
        Sidecar -->|"Manages"| InputData["Input Data"]
        Sidecar -->|"Monitors"| User
        Sidecar -->|"Collects"| Logs["User Logs"]
        
        User -->|"Reads"| InputDir["/pfs/inputRepo"]
        User -->|"Writes"| OutputDir["/pfs/out"]
        
        subgraph "Optional Components"
            S3Gateway["S3 Gateway"]
            Sidecar -->|"May run"| S3Gateway
            S3Gateway -->|"Serves"| S3API["S3 API"]
        end
    end
    
    subgraph "Kubernetes"
        ResourceMgmt["Resource Management"]
        ResourceMgmt -->|"Applies"| ResourceLimits["Resource Limits"]
        ResourceLimits -->|"Constrains"| User
        ResourceLimits -->|"Constrains"| Sidecar
    end
    
    subgraph "Storage"
        InputData -->|"Fetched from"| PFS["PFS Storage"]
        OutputDir -->|"Committed to"| PFS
    end
```

Sources: [src/server/worker/driver/driver.go:58-102](https://github.com/pachyderm/pachyderm/blob/master/src/server/worker/driver/driver.go), [src/server/pps/server/s3g_sidecar.go:35-107](https://github.com/pachyderm/pachyderm/blob/master/src/server/pps/server/s3g_sidecar.go)

### Worker Components

1. **User Container**: Executes the user-defined code on input data.

2. **Sidecar Container**: Manages the worker's lifecycle, including:
   - Fetching input data
   - Monitoring the user container
   - Collecting logs
   - Uploading output data

3. **S3 Gateway (Optional)**: Provides S3-compatible API access to pipeline data when `s3: true` is specified in input repository configurations.

Sources: [src/server/worker/driver/driver.go:63-102](https://github.com/pachyderm/pachyderm/blob/master/src/server/worker/driver/driver.go), [src/server/pps/server/s3g_sidecar.go:35-107](https://github.com/pachyderm/pachyderm/blob/master/src/server/pps/server/s3g_sidecar.go)

## Datum Processing

Datums are the basic units of parallelization in Pachyderm. The system distributes datums across available workers for processing:

```mermaid
graph TD
    subgraph "Datum Flow"
        Input["Input Repositories"] -->|"Create"| DI["Datum Iterator"]
        DI -->|"Partitions"| DS["Datum Sets"]
        DS -->|"Assigned to"| Workers["Worker Pods"]
        Workers -->|"Process each"| Datums["Individual Datums"]
        Datums -->|"Output combines to"| Job["Job Output"]
    end
    
    subgraph "Datum States"
        D_Unknown["UNKNOWN"]
        D_Starting["STARTING"]
        D_Skipped["SKIPPED"]
        D_Success["SUCCESS"]
        D_Failed["FAILED"]
        D_Recovered["RECOVERED"]
    end
    
    subgraph "Datum Processing Steps"
        Workers -->|"Step 1"| Download["Download Input"]
        Download -->|"Step 2"| Process["Process Datum"]
        Process -->|"Step 3"| Upload["Upload Output"]
    end
```

Sources: [src/server/worker/datum/datum.go:1-20](https://github.com/pachyderm/pachyderm/blob/master/src/server/worker/datum/datum.go), [src/server/worker/datum/iterator.go:27-35](https://github.com/pachyderm/pachyderm/blob/master/src/server/worker/datum/iterator.go), [src/pps/pps.proto:102-131](https://github.com/pachyderm/pachyderm/blob/master/src/pps/pps.proto)

### Datum-Related Concepts

1. **Datum**: A logical unit of data to be processed together, such as a single file or a group of files.

2. **Datum Set**: A collection of datums that are processed together for efficiency.

3. **Datum Iterator**: Iterates through input repositories to identify and create datums.

4. **Datum States**:
   - `UNKNOWN`: Initial or not part of a job
   - `STARTING`: Datum processing is starting
   - `SKIPPED`: Datum was skipped (output already exists)
   - `SUCCESS`: Datum processed successfully
   - `FAILED`: Datum processing failed
   - `RECOVERED`: Datum recovered from a previous failure

Sources: [src/pps/pps.proto:102-131](https://github.com/pachyderm/pachyderm/blob/master/src/pps/pps.proto), [src/server/worker/datum/iterator.go:27-35](https://github.com/pachyderm/pachyderm/blob/master/src/server/worker/datum/iterator.go)

## S3 Gateway Integration

PPS includes a feature to serve pipeline data through an S3-compatible API, allowing tools that use S3 to directly access data:

```mermaid
graph TD
    subgraph "S3 Gateway System"
        S3Master["s3gSidecar (Master)"] -->|"Watches"| Jobs["Jobs"]
        S3Master -->|"Creates per-job"| K8sService["Kubernetes Service"]
        
        Worker["Worker Pod"] -->|"Runs"| S3Instance["s3gSidecar (Instance)"]
        S3Instance -->|"Serves"| S3API["S3 API"]
        
        Client["S3 Client"] -->|"Connects to"| K8sService
        K8sService -->|"Routes to"| S3API
    end
    
    subgraph "Data Access Paths"
        S3API -->|"Input Data"| InputPath["http://<pipeline>-s3.<namespace>/<job-id>.<input>/*"]
        S3API -->|"Output Data"| OutputPath["http://<pipeline>-s3.<namespace>/<job-id>.out/*"]
    end
```

Sources: [src/server/pps/server/s3g_sidecar.go:35-164](https://github.com/pachyderm/pachyderm/blob/master/src/server/pps/server/s3g_sidecar.go), [src/pps/pps.proto:100-127](https://github.com/pachyderm/pachyderm/blob/master/src/pps/pps.proto)

### S3 Gateway Features

1. **Per-Job S3 Endpoints**: Each job gets its own S3 endpoint for accessing input and output data.

2. **Input Repository Access**: When a PFS input has `s3: true` set, the data is served via S3 API rather than mounted.

3. **S3 Output Mode**: When `s3_out: true` is set on a pipeline, workers provide an S3 endpoint for writing output data.

Sources: [src/server/pps/server/s3g_sidecar.go:35-107](https://github.com/pachyderm/pachyderm/blob/master/src/server/pps/server/s3g_sidecar.go), [src/pps/pps.proto:100-127](https://github.com/pachyderm/pachyderm/blob/master/src/pps/pps.proto)

## Pipeline Monitoring System

PPS includes multiple monitoring subsystems to ensure pipelines operate correctly:

```mermaid
graph TD
    subgraph "PPS Monitoring"
        Master["PPS Master"]
        
        Master -->|"Starts"| PipelinePoller["Pipeline Poller"]
        Master -->|"Starts"| PodPoller["Pod Poller"]
        Master -->|"Starts"| PipelineWatcher["Pipeline Watcher"]
        
        PipelineCtrl["Pipeline Controller"] -->|"Starts"| PipelineMonitor["Pipeline Monitor"]
        PipelineCtrl -->|"Starts when needed"| CrashingMonitor["Crashing Monitor"]
        
        PipelinePoller -->|"Polls"| PipelinesDB["Pipelines Collection"]
        PodPoller -->|"Polls"| K8sPods["Kubernetes Pods"]
        PipelineWatcher -->|"Watches"| PipelineEvents["Pipeline Events"]
        
        PipelineMonitor -->|"Manages"| Standby["Standby Mode"]
        PipelineMonitor -->|"Creates"| CronCommits["Cron Commits"]
        
        CrashingMonitor -->|"Checks"| WorkerHealth["Worker Health"]
        CrashingMonitor -->|"Recovers from"| CrashState["CRASHING State"]
    end
```

Sources: [src/server/pps/server/poller.go:26-72](https://github.com/pachyderm/pachyderm/blob/master/src/server/pps/server/poller.go), [src/server/pps/server/monitor.go:28-62](https://github.com/pachyderm/pachyderm/blob/master/src/server/pps/server/monitor.go)

### Monitoring Components

1. **Pipeline Poller**: Periodically checks the state of pipelines and triggers updates.

2. **Pod Poller**: Monitors Kubernetes pods for worker status changes.

3. **Pipeline Watcher**: Watches for changes to pipeline specifications.

4. **Pipeline Monitor**: Manages pipeline-specific features:
   - Standby mode activation/deactivation based on input commits
   - Cron input processing
   - Job monitoring

5. **Crashing Monitor**: Specifically watches pipelines in the CRASHING state to detect when they recover.

Sources: [src/server/pps/server/poller.go:26-72](https://github.com/pachyderm/pachyderm/blob/master/src/server/pps/server/poller.go), [src/server/pps/server/monitor.go:86-258](https://github.com/pachyderm/pachyderm/blob/master/src/server/pps/server/monitor.go)

## Autoscaling

PPS includes an autoscaling system that scales workers up when there's work to do and down when idle:

```mermaid
graph TD
    subgraph "Autoscaling System"
        Monitor["Pipeline Monitor"] -->|"Monitors"| Commits["Input Commits"]
        
        Commits -->|"New commit"| ScaleUp["Scale Up Pipeline"]
        ScaleUp -->|"Sets"| Running["PIPELINE_RUNNING"]
        
        Monitor -->|"No commits"| ScaleDown["Scale Down Pipeline"]
        ScaleDown -->|"Sets"| Standby["PIPELINE_STANDBY"]
        
        Running -->|"Creates"| WorkerPods["Worker Pods (parallelism)"]
        Standby -->|"Scales to"| ZeroWorkers["0 Worker Pods"]
    end
```

Sources: [src/server/pps/server/monitor.go:86-241](https://github.com/pachyderm/pachyderm/blob/master/src/server/pps/server/monitor.go), [src/server/pps/server/pipeline_controller.go:388-474](https://github.com/pachyderm/pachyderm/blob/master/src/server/pps/server/pipeline_controller.go)

### Autoscaling Process

1. When a pipeline has `autoscaling: true` set, it begins in the STANDBY state with zero workers.

2. When a new commit arrives on an input repository, the pipeline transitions to RUNNING and scales up workers.

3. After processing all available commits, the pipeline returns to STANDBY and scales down workers.

4. The `scaleUpInterval` property controls the minimum time between scale-up operations to prevent rapid scaling.

Sources: [src/server/pps/server/monitor.go:102-233](https://github.com/pachyderm/pachyderm/blob/master/src/server/pps/server/monitor.go), [src/server/pps/server/pipeline_controller.go:591-607](https://github.com/pachyderm/pachyderm/blob/master/src/server/pps/server/pipeline_controller.go)

## Key Interfaces and Data Structures

### Driver Interfaces

PPS uses two main driver interfaces to abstract underlying infrastructure:

1. **InfraDriver**: Manages Kubernetes resources for pipelines
   - Creates and updates ReplicationControllers
   - Creates pipeline resources
   - Manages worker scaling

2. **PipelineStateDriver**: Manages pipeline state
   - Fetches pipeline state
   - Sets state with transactions
   - Manages state transitions

Sources: [src/server/pps/server/pipeline_controller.go:61-85](https://github.com/pachyderm/pachyderm/blob/master/src/server/pps/server/pipeline_controller.go), [src/server/worker/driver/driver.go:58-90](https://github.com/pachyderm/pachyderm/blob/master/src/server/worker/driver/driver.go)

### Core Data Structures

| Structure | Description |
|-----------|-------------|
| `Pipeline` | Reference to a pipeline (project and name) |
| `PipelineInfo` | Complete pipeline specification and status |
| `Job` | Reference to a specific job (pipeline and ID) |
| `JobInfo` | Complete job details including status |
| `Transform` | Defines the user code to execute |
| `PFSInput` | Specifies a PFS repository input configuration |
| `DatumSetSpec` | Controls how datums are grouped for processing |

Sources: [src/pps/pps.proto:334-486](https://github.com/pachyderm/pachyderm/blob/master/src/pps/pps.proto), [src/pps/pps.proto:274-319](https://github.com/pachyderm/pachyderm/blob/master/src/pps/pps.proto)

## Conclusion

The Pipeline Processing System (PPS) is the core data processing engine within Pachyderm. It manages the complete lifecycle of pipelines - from creation to execution to scaling and monitoring. By breaking down processing into pipelines and datums, PPS enables efficient parallel processing of data while maintaining a consistent and reliable execution environment.

For more detailed information about specific aspects of the PPS system, refer to the related wiki pages:
- [Pipeline Concepts](#4.1)
- [Pipeline Specification](#4.2)
- [Pipeline Controller](#4.3)
- [Worker Architecture](#4.4)

---

