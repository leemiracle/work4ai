<!-- source: DeepWiki mcp.deepwiki.com · repo skypilot-org/skypilot · page 5 Managed Jobs and Services · fetched 2026-11-19 -->

# Managed Jobs and Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sky/jobs/constants.py](sky/jobs/constants.py)
- [sky/jobs/controller.py](sky/jobs/controller.py)
- [sky/jobs/recovery_strategy.py](sky/jobs/recovery_strategy.py)
- [sky/jobs/runtime.py](sky/jobs/runtime.py)
- [sky/jobs/scheduler.py](sky/jobs/scheduler.py)
- [sky/jobs/server/core.py](sky/jobs/server/core.py)
- [sky/jobs/state.py](sky/jobs/state.py)
- [sky/jobs/utils.py](sky/jobs/utils.py)
- [sky/serve/__init__.py](sky/serve/__init__.py)
- [sky/serve/autoscalers.py](sky/serve/autoscalers.py)
- [sky/serve/constants.py](sky/serve/constants.py)
- [sky/serve/controller.py](sky/serve/controller.py)
- [sky/serve/load_balancer.py](sky/serve/load_balancer.py)
- [sky/serve/load_balancing_policies.py](sky/serve/load_balancing_policies.py)
- [sky/serve/replica_managers.py](sky/serve/replica_managers.py)
- [sky/serve/serve_state.py](sky/serve/serve_state.py)
- [sky/serve/serve_utils.py](sky/serve/serve_utils.py)
- [sky/serve/server/impl.py](sky/serve/server/impl.py)
- [sky/serve/service.py](sky/serve/service.py)
- [sky/serve/service_spec.py](sky/serve/service_spec.py)
- [sky/utils/db/migration_utils.py](sky/utils/db/migration_utils.py)
- [tests/unit_tests/test_jobs_utils.py](tests/unit_tests/test_jobs_utils.py)
- [tests/unit_tests/test_sky/jobs/test_utils.py](tests/unit_tests/test_sky/jobs/test_utils.py)
- [tests/unit_tests/test_sky/skylet/test_managed_jobs_service.py](tests/unit_tests/test_sky/skylet/test_managed_jobs_service.py)

</details>



## Purpose and Scope

This document provides an overview of SkyPilot's fault-tolerant execution systems: **Managed Jobs** and **SkyServe**. These systems provide automatic recovery, monitoring, and orchestration for long-running batch jobs and service deployments. 

Managed Jobs enable fault-tolerant execution of batch workloads with automatic recovery from preemptions and failures. SkyServe extends this functionality to provide managed service deployments with load balancing, auto-scaling, and replica management.

For details on the job controller implementation and scheduling logic, see [Job Controller and Scheduler](#5.2). For recovery mechanisms and failure handling, see [Recovery Strategies and Failure Handling](#5.3). For service-specific features, see [SkyServe Service Deployment](#5.4).

## System Overview

**Managed Jobs** provide fault-tolerant batch job execution with the following characteristics:

- **Automatic Recovery**: Jobs are automatically recovered from preemptions, failures, and spot instance interruptions [sky/jobs/recovery_strategy.py:1-7]().
- **Controller Process**: A dedicated controller process monitors job execution and orchestrates recovery [sky/jobs/controller.py:152-173]().
- **State Persistence**: Job state is persisted in a database (`spot_jobs_db`) for durability across controller failures [sky/jobs/state.py:71-118]().
- **Resource Management**: A scheduler coordinates concurrent job launches based on available resources and priority [sky/jobs/scheduler.py:1-42]().

**SkyServe** extends managed jobs to provide service deployments with:

- **Replica Management**: Multiple replicas of a service across regions/clouds [sky/serve/replica_managers.py:1-40]().
- **Load Balancing**: Traffic routing and distribution across healthy replicas [sky/serve/service.py:23-28]().
- **Auto-scaling**: Dynamic scaling based on load and custom policies [sky/serve/service_spec.py:21-48]().
- **Rolling Updates**: Version management and gradual rollouts [sky/serve/serve_utils.py:104-109]().

Both systems share common infrastructure including the controller process model, state management, and recovery strategies.

Sources: [sky/jobs/utils.py:1-85](), [sky/jobs/state.py:71-162](), [sky/serve/serve_utils.py:1-60](), [sky/serve/service_spec.py:21-48]()

## High-Level Architecture

Managed Jobs System Architecture:

```mermaid
graph TB
    subgraph "Client / API Server"
        User["User"]
        launch["sky.jobs.launch()<br/>sky/jobs/server/core.py"]
    end
    
    subgraph "Controller Infrastructure"
        ControllerCluster["Jobs Controller Cluster<br/>sky-jobs-controller-*"]
        Scheduler["scheduler.maybe_start_controllers()<br/>sky/jobs/scheduler.py"]
        JobDB[("Job State DB<br/>spot_table + job_info_table<br/>sky/jobs/state.py")]
    end
    
    subgraph "Job Execution"
        JobController1["JobController(job_id=1)<br/>sky/jobs/controller.py"]
        JobController2["JobController(job_id=2)"]
        
        RecoveryStrategy["StrategyExecutor<br/>sky/jobs/recovery_strategy.py"]
    end
    
    subgraph "User Job Clusters"
        UserCluster1["Job Cluster 1"]
        UserCluster2["Job Cluster 2<br/>(or pool cluster)"]
    end
    
    subgraph "State Tracking"
        StatusMonitor["update_managed_jobs_statuses()<br/>daemon<br/>sky/jobs/utils.py"]
    end
    
    User --> launch
    launch --> ControllerCluster
    
    ControllerCluster --> Scheduler
    ControllerCluster --> JobDB
    
    Scheduler --> JobController1
    Scheduler --> JobController2
    
    JobController1 --> RecoveryStrategy
    JobController2 --> RecoveryStrategy
    
    RecoveryStrategy --> UserCluster1
    RecoveryStrategy --> UserCluster2
    
    RecoveryStrategy -.->|"relaunch on preemption"| UserCluster1
    
    StatusMonitor --> JobDB
    StatusMonitor -.->|"detect dead controllers"| JobController1
    
    JobController1 --> JobDB
    JobController2 --> JobDB
```

**Key Components:**

- **JobController**: Each managed job gets its own controller instance (class `JobController` in [sky/jobs/controller.py:152-185]()) that monitors execution and orchestrates recovery.
- **Scheduler**: Allocates controller slots based on CPU/memory limits using `controller_utils.get_number_of_jobs_controllers()` [sky/jobs/scheduler.py:194-264]().
- **StrategyExecutor**: Implements recovery strategies with automatic relaunch on preemption [sky/jobs/recovery_strategy.py:81-121]().
- **State DB**: Tracks job status (`ManagedJobStatus`), schedule state (`ManagedJobScheduleState`), and controller PIDs [sky/jobs/state.py:71-162]().
- **Status Monitor**: Background daemon `update_managed_jobs_statuses()` that checks for dead controllers and updates job status to `FAILED_CONTROLLER` if needed [sky/jobs/utils.py:481-662]().

Sources: [sky/jobs/controller.py:152-185](), [sky/jobs/scheduler.py:1-42](), [sky/jobs/recovery_strategy.py:81-142](), [sky/jobs/utils.py:481-662]()

## Managed Jobs Components

### Job Submission and State

When a user submits a managed job, the following flow occurs:

1. **Job Creation**: A new job entry is created in the `spot_table` and `job_info_table` with `PENDING` status.
2. **Scheduler Notification**: The scheduler is notified via `maybe_start_controllers()` to start a controller process if resources are available [sky/jobs/scheduler.py:194-264]().
3. **Controller Launch**: A `JobController` instance is created that owns the job's lifecycle.

The managed job state is tracked in two main database tables:

| Table | Purpose | Key Columns |
|-------|---------|-------------|
| `spot_table` | Task-level state | `job_id`, `task_id`, `status`, `start_at`, `end_at`, `recovery_count` [sky/jobs/state.py:71-118]() |
| `job_info_table` | Job-level metadata | `spot_job_id`, `schedule_state`, `controller_pid`, `dag_yaml_content`, `pool` [sky/jobs/state.py:120-162]() |

Sources: [sky/jobs/state.py:71-162](), [sky/jobs/scheduler.py:266-314]()

### Job Controller Process

The `JobController` class manages a single managed job. Each controller is initialized with shared scheduler coordination primitives [sky/jobs/controller.py:152-185]().

**JobController Execution Flow:**

```mermaid
sequenceDiagram
    participant Scheduler as "scheduler.maybe_start_controllers()"
    participant Controller as "JobController"
    participant DAG as "_get_dag(job_id)"
    participant Task as "_run_one_task()"
    participant Strategy as "StrategyExecutor"
    participant Backend as "CloudVmRayBackend"
    participant State as "managed_job_state"
    
    Scheduler->>Controller: Create controller process
    Controller->>DAG: Load job DAG from DB [sky/jobs/controller.py:91-103]
    DAG-->>Controller: dag.tasks
    Controller->>Task: Execute each task in sequence
    
    Task->>State: set_starting_async(job_id, task_id)
    Task->>Strategy: StrategyExecutor.launch()
    Strategy->>Strategy: scheduled_launch() context manager
    Strategy->>Backend: sky.launch cluster [sky/jobs/recovery_strategy.py:221-233]
    Backend-->>Strategy: cluster_name, job_id_on_cluster
    Strategy->>State: set_started_async(job_id, task_id)
    
    loop Monitor Job
        Task->>Backend: get_job_status(cluster_name, job_id)
        alt Job Preempted/Failed
            Task->>Strategy: recover()
        end
    end
    
    Task->>State: set_succeeded_async() or set_failed()
```

**Key Methods:**

| Method | Purpose |
|--------|---------|
| `__init__` | Initialize controller for a job with shared locks [sky/jobs/controller.py:152-185]() |
| `_run_one_task` | Execute a single task with monitoring and recovery [sky/jobs/controller.py:326-360]() |
| `_cleanup_cluster` | Terminate cluster when job completes [sky/jobs/utils.py:178-199]() |

The controller runs inside an `asyncio` event loop. Multiple controllers coordinate via the shared `starting` set to limit concurrent launches [sky/jobs/controller.py:68-86]().

Sources: [sky/jobs/controller.py:152-185](), [sky/jobs/recovery_strategy.py:81-142](), [sky/jobs/utils.py:178-199]()

### Scheduler and Resource Limits

The scheduler in [sky/jobs/scheduler.py:1-42]() controls when jobs are allowed to start based on resource limits:

**Resource Limits:**

1. **Launch Parallelism**: Maximum concurrent `sky.launch` operations. Controlled by `controller_utils.LAUNCHES_PER_WORKER` and throttled via `scheduled_launch()` [sky/jobs/scheduler.py:317-380]().
2. **Job Parallelism**: Maximum concurrent running controller processes. Calculated by `controller_utils.get_number_of_jobs_controllers()` [sky/jobs/scheduler.py:194-264]().
3. **Pool Capacity**: For pool-based jobs, workers are allocated from a shared pool cluster [sky/jobs/state.py:154-157]().

**Schedule State Machine:**

The `ManagedJobScheduleState` enum in `sky/jobs/state.py` defines scheduler states:

```mermaid
stateDiagram-v2
    [*] --> INACTIVE: Job created
    INACTIVE --> WAITING: submit_job()
    WAITING --> LAUNCHING: start_controller()
    LAUNCHING --> ALIVE: sky.launch completes
    ALIVE --> ALIVE_WAITING: Recovery or next task
    LAUNCHING --> DONE: Job completes
    ALIVE --> DONE: Job completes
    DONE --> [*]
```

Sources: [sky/jobs/scheduler.py:1-42](), [sky/jobs/state.py:624-687](), [sky/jobs/scheduler.py:317-380]()

## Managed Job Status Lifecycle

The `ManagedJobStatus` enum defines the job status from the user's perspective. Key terminal statuses include `SUCCEEDED`, `FAILED`, `FAILED_CONTROLLER`, and `CANCELLED` [sky/jobs/state.py:382-446]().

The status transitions are managed by state update functions in `sky/jobs/state.py`:
- `set_pending()`: Initial submission [sky/jobs/state.py:734-754]().
- `set_starting_async()`: Controller begins launch [sky/jobs/state.py:864-889]().
- `set_started_async()`: Job begins running on cluster [sky/jobs/state.py:891-916]().
- `set_succeeded_async()`: Job completes successfully [sky/jobs/state.py:918-936]().
- `set_failed()`: Job fails with specific failure type [sky/jobs/state.py:961-995]().

Sources: [sky/jobs/state.py:382-995](), [sky/jobs/controller.py:152-185]()

## Consolidation Mode

Managed jobs can run in two deployment modes determined by `is_consolidation_mode()` in [sky/jobs/utils.py:214-256]():

### Normal Mode (Default)
- Controller runs on a dedicated VM cluster (`sky-jobs-controller-*`).
- Cluster is launched via `sky.launch` when the first job is submitted.
- Used when `jobs.controller.consolidation_mode: false` in config.

### Consolidation Mode
- Controller runs as a local process on the API server host (no separate cluster).
- Multiple controller processes run directly on the host machine.
- Job submission happens locally via `subprocess_utils.launch_new_process_tree()` [sky/jobs/scheduler.py:153-177]().
- Used when `jobs.controller.consolidation_mode: true` in config.

**Key Differences:**

| Aspect | Normal Mode | Consolidation Mode |
|--------|-------------|-------------------|
| Controller Location | Separate VM cluster | API server host |
| Job Submission | Via Ray job API | Local process spawn |
| Recovery | Via cluster restart | Via `ha_recovery_for_consolidation_mode()` [sky/jobs/utils.py:258-328]() |

Sources: [sky/jobs/utils.py:214-256](), [sky/jobs/scheduler.py:153-177](), [sky/jobs/utils.py:258-328]()

## Job Pools

Jobs can be submitted to a **pool** — a shared cluster that runs multiple jobs sequentially or concurrently [sky/serve/server/impl.py:140-144]().

Pool-based jobs:
- Are submitted to a specific pool name via the `pool` parameter.
- Do not launch their own clusters; they use shared workers.
- Have a `job_id_on_pool_cluster` tracking the job ID on the pool [sky/jobs/state.py:156-158]().

Sources: [sky/jobs/state.py:154-158](), [sky/serve/server/impl.py:140-144]()

## SkyServe Services

SkyServe provides managed service deployments built on top of the managed jobs infrastructure. A service consists of a **Service Controller**, a **Load Balancer**, and multiple **Replicas** [sky/serve/service.py:1-4]().

Key SkyServe APIs in `sky/serve/server/impl.py`:

| Function | Purpose |
|----------|---------|
| `up()` | Launch a new service or pool [sky/serve/server/impl.py:140-144]() |
| `_cleanup()` | Terminate a service and its replicas [sky/serve/service.py:141-143]() |

Services extend managed jobs by providing replica management across regions/clouds for high availability and auto-scaling based on load [sky/serve/service_spec.py:21-48]().

Sources: [sky/serve/server/impl.py:140-144](), [sky/serve/service_spec.py:21-48](), [sky/serve/service.py:1-4]()

## Database Schema

The managed jobs database schema is defined using SQLAlchemy in [sky/jobs/state.py:71-162]().

### spot_table (Task-Level State)
Stores fine-grained task information [sky/jobs/state.py:71-118]():
- `job_id`: Unique identifier (PK).
- `spot_job_id`: Job ID grouping tasks.
- `status`: `ManagedJobStatus` enum.
- `recovery_count`: Number of recoveries.

### job_info_table (Job-Level Metadata)
Stores job-level metadata [sky/jobs/state.py:120-162]():
- `spot_job_id`: Job ID (PK).
- `schedule_state`: `ManagedJobScheduleState` enum.
- `controller_pid`: PID of the controller process.
- `pool`: Pool name if applicable.

Sources: [sky/jobs/state.py:71-162](), [sky/utils/db/migration_utils.py:36-38]()

## Log Management

Managed jobs implement automatic log garbage collection and retention.

- **Task Log GC**: Deletes task logs after a retention period (default: 30 days for events) [sky/jobs/state.py:52-55]().
- **Controller Log GC**: Truncates controller logs for finished jobs [sky/jobs/state.py:160-162]().
- **Consolidation Mode Lock**: Uses a file lock `CONSOLIDATION_MODE_LOCK_ID` to ensure only one API server handles recovery [sky/jobs/constants.py:20-23]().

Sources: [sky/jobs/state.py:51-162](), [sky/jobs/constants.py:20-23]()

## Recovery and Failure Handling

The `StrategyExecutor` class in [sky/jobs/recovery_strategy.py:81-142]() orchestrates cluster launches and recoveries:

- **Initial Launch**: `launch()` starts the cluster for the first time.
- **Recovery**: Handles relaunching after preemption or failure based on `max_restarts_on_errors` [sky/jobs/recovery_strategy.py:131-136]().
- **Cleanup**: `terminate_cluster()` terminates clusters on job completion [sky/jobs/utils.py:178-199]().

For detailed recovery strategies and failure handling logic, see [Recovery Strategies and Failure Handling](#5.3).

Sources: [sky/jobs/recovery_strategy.py:81-142](), [sky/jobs/utils.py:178-199]()

---

