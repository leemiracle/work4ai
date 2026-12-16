<!-- source: DeepWiki mcp.deepwiki.com · repo skypilot-org/skypilot · page 3 Execution Engine · fetched 2026-11-19 -->

# Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sky/backends/backend_utils.py](sky/backends/backend_utils.py)
- [sky/backends/cloud_vm_ray_backend.py](sky/backends/cloud_vm_ray_backend.py)
- [sky/cli.py](sky/cli.py)
- [sky/core.py](sky/core.py)
- [sky/execution.py](sky/execution.py)
- [sky/global_user_state.py](sky/global_user_state.py)
- [sky/utils/cli_utils/status_utils.py](sky/utils/cli_utils/status_utils.py)
- [tests/test_smoke.py](tests/test_smoke.py)

</details>



## Overview

The SkyPilot execution engine orchestrates the complete lifecycle of task execution, from resource optimization through job completion. The system is implemented primarily in [sky/execution.py]() and [sky/backends/cloud_vm_ray_backend.py](), coordinating cluster provisioning, distributed workload execution, and job monitoring across multiple clouds.

**Key Components:**

| Component | Primary File | Responsibility |
|-----------|-------------|----------------|
| Execution Layer | `sky/execution.py` | Stage-based execution orchestration |
| Backend | `sky/backends/cloud_vm_ray_backend.py` | Ray-based distributed execution |
| Provisioner | `sky/provision/provisioner.py` | Cloud-neutral VM provisioning logic |
| Remote Job Manager | `sky/skylet/job_lib.py` | Job lifecycle management on clusters |
| Log Streaming | `sky/skylet/log_lib.py` | Real-time log processing and streaming |

For task specification details, see [Task and DAG Specification](#2.2). For resource optimization, see [Resources and Multi-Cloud Optimization](#2.3). For managed job execution with fault tolerance, see [Managed Jobs and Services](#5).

## Execution Pipeline

The execution engine follows a stage-based pipeline defined by the `Stage` enum in [sky/execution.py:48-59](). Each stage represents a distinct phase in the task lifecycle.

```mermaid
graph TD
    _execute["_execute()<br/>Entry point"]
    _execute_dag["_execute_dag()<br/>DAG execution orchestrator"]
    
    CLONE_DISK["Stage.CLONE_DISK<br/>_maybe_clone_disk_from_cluster()"]
    OPTIMIZE["Stage.OPTIMIZE<br/>optimizer.Optimizer.optimize()"]
    PROVISION["Stage.PROVISION<br/>backend.provision()"]
    SYNC_WORKDIR["Stage.SYNC_WORKDIR<br/>backend.sync_workdir()"]
    SYNC_FILE_MOUNTS["Stage.SYNC_FILE_MOUNTS<br/>backend.sync_file_mounts()"]
    SETUP["Stage.SETUP<br/>backend.setup()"]
    PRE_EXEC["Stage.PRE_EXEC<br/>backend.pre_exec()"]
    EXEC["Stage.EXEC<br/>backend.execute()"]
    DOWN["Stage.DOWN<br/>backend.teardown()"]
    
    _execute --> _execute_dag
    _execute_dag --> CLONE_DISK
    CLONE_DISK --> OPTIMIZE
    OPTIMIZE --> PROVISION
    PROVISION --> SYNC_WORKDIR
    SYNC_WORKDIR --> SYNC_FILE_MOUNTS
    SYNC_FILE_MOUNTS --> SETUP
    SETUP --> PRE_EXEC
    PRE_EXEC --> EXEC
    EXEC --> DOWN
```

**Execution Stage Pipeline with Function Mapping**

| Stage | Purpose | Backend Method | Skippable |
|-------|---------|----------------|-----------|
| `CLONE_DISK` | Clone disk image from existing cluster | `_maybe_clone_disk_from_cluster()` | Yes |
| `OPTIMIZE` | Find optimal resources/cloud via `optimizer.Optimizer` | `optimizer.optimize()` | Yes if `task.best_resources` set |
| `PROVISION` | Provision cluster via cloud APIs | `backend.provision()` | Yes for existing clusters |
| `SYNC_WORKDIR` | Upload working directory to cluster | `backend.sync_workdir()` | Yes if no `task.workdir` |
| `SYNC_FILE_MOUNTS` | Mount files and storage | `backend.sync_file_mounts()` | Yes if no mounts |
| `SETUP` | Run setup commands | `backend.setup()` | Yes if `no_setup=True` |
| `PRE_EXEC` | Pre-execution tasks (autostop config) | `backend.pre_exec()` | No |
| `EXEC` | Execute task run commands | `backend.execute()` | No |
| `DOWN` | Tear down cluster | `backend.teardown()` | Yes if autostop configured |

The `_execute()` function at [sky/execution.py:158-237]() serves as the entry point, applying admin policies and delegating to `_execute_dag()` for actual execution. The pipeline supports partial execution by specifying a subset of stages, enabling operations like `sky exec` that skip setup steps.

Sources: [sky/execution.py:48-59](), [sky/execution.py:158-237](), [sky/execution.py:239-503]()

## CloudVmRayBackend

The `CloudVmRayBackend` class in [sky/backends/cloud_vm_ray_backend.py]() implements the primary execution backend for cloud VMs, managing Ray-based distributed execution and cluster lifecycle.

```mermaid
graph TB
    subgraph "Backend Interface"
        Backend["CloudVmRayBackend<br/>Implements backends.Backend"]
        provision["provision()"]
        sync_workdir["sync_workdir()"]
        sync_file_mounts["sync_file_mounts()"]
        setup["setup()"]
        execute["execute()"]
        teardown["teardown()"]
    end
    
    subgraph "Provisioning Layer"
        RetryingVmProvisioner["RetryingVmProvisioner<br/>Multi-region failover"]
        bulk_provision["provisioner.bulk_provision()"]
        RayUp["Ray up command<br/>via monkey-patched script"]
        ErrorHandlerV1["FailoverCloudErrorHandlerV1"]
    end
    
    subgraph "Code Generation"
        RayCodeGen["RayCodeGen<br/>Generates Ray execution code"]
        add_prologue["add_prologue()"]
        add_gang_scheduling["add_gang_scheduling_placement_group_and_setup()"]
        add_ray_task["add_ray_task()"]
        add_epilogue["add_epilogue()"]
    end
    
    subgraph "Resource Handle"
        CloudVmRayResourceHandle["CloudVmRayResourceHandle<br/>Cluster metadata"]
        cluster_yaml["cluster_yaml: str"]
        cluster_name_on_cloud["cluster_name_on_cloud: str"]
        launched_resources["launched_resources: Resources"]
    end
    
    Backend --> provision
    provision --> RetryingVmProvisioner
    RetryingVmProvisioner --> bulk_provision
    bulk_provision --> RayUp
    RetryingVmProvisioner --> ErrorHandlerV1
    
    Backend --> execute
    execute --> RayCodeGen
    RayCodeGen --> add_prologue
    RayCodeGen --> add_gang_scheduling
    RayCodeGen --> add_ray_task
    RayCodeGen --> add_epilogue
    
    provision --> CloudVmRayResourceHandle
    CloudVmRayResourceHandle --> cluster_yaml
    CloudVmRayResourceHandle --> cluster_name_on_cloud
    CloudVmRayResourceHandle --> launched_resources
```

**CloudVmRayBackend Architecture and Key Methods**

**Core Backend Methods:**

| Method | Line Range | Purpose |
|--------|-----------|---------|
| `provision()` | [sky/backends/cloud_vm_ray_backend.py:862-1190]() | Cluster provisioning with failover |
| `sync_workdir()` | [sky/backends/cloud_vm_ray_backend.py:1192-1256]() | Rsync working directory to cluster |
| `sync_file_mounts()` | [sky/backends/cloud_vm_ray_backend.py:1258-1350]() | Mount storage and files |
| `setup()` | [sky/backends/cloud_vm_ray_backend.py:1352-1447]() | Run setup commands |
| `execute()` | [sky/backends/cloud_vm_ray_backend.py:1449-1663]() | Execute task via Ray |
| `teardown()` | [sky/backends/cloud_vm_ray_backend.py:1665-1823]() | Terminate cluster resources |

**Key Components:**

- **RetryingVmProvisioner** ([sky/backends/cloud_vm_ray_backend.py:728-861]()): Implements multi-region/zone failover logic with automatic retry on capacity errors.
- **FailoverCloudErrorHandlerV1** ([sky/backends/cloud_vm_ray_backend.py:334-546]()): Parses cloud-specific errors and updates blocked resources list for the optimizer.
- **RayCodeGen**: Generates Python code that executes on Ray clusters with gang scheduling support.
- **CloudVmRayResourceHandle**: Stores cluster metadata including YAML config, cluster name, and launched resources.

Sources: [sky/backends/cloud_vm_ray_backend.py:1-244](), [sky/backends/cloud_vm_ray_backend.py:728-861](), [sky/backends/cloud_vm_ray_backend.py:862-1823](), [sky/provision/provisioner.py:122-132]()

## Remote Execution via Ray

Task execution on clusters uses dynamically generated Ray programs that coordinate distributed workloads with gang scheduling guarantees.

```mermaid
graph TB
    subgraph "Code Generation (Client)"
        execute["CloudVmRayBackend.execute()"]
        RayCodeGen["RayCodeGen class<br/>In-memory code builder"]
        add_prologue["add_prologue()"]
        add_gang_scheduling["add_gang_scheduling_placement_group_and_setup()"]
        add_ray_task["add_ray_task()"]
        add_epilogue["add_epilogue()"]
    end
    
    subgraph "Generated Program (Remote)"
        RayProgram["Generated Python code<br/>Submitted to Ray cluster"]
        PlacementGroup["ray.util.placement_group()<br/>Reserve num_nodes x resources"]
        RayRemoteTasks["@ray.remote tasks<br/>One per node"]
        run_bash_command["log_lib.run_bash_command_with_log()"]
        job_lib_update["job_lib.set_status()"]
    end
    
    subgraph "Job Database (Remote)"
        JobsDB["jobs.db SQLite<br/>Job status and metadata"]
        JobStatus["JobStatus: PENDING, RUNNING, SUCCEEDED, FAILED"]
    end
    
    execute --> RayCodeGen
    RayCodeGen --> add_prologue
    RayCodeGen --> add_gang_scheduling
    RayCodeGen --> add_ray_task
    RayCodeGen --> add_epilogue
    
    RayCodeGen --> RayProgram
    RayProgram --> PlacementGroup
    RayProgram --> RayRemoteTasks
    RayRemoteTasks --> run_bash_command
    RayProgram --> job_lib_update
    job_lib_update --> JobsDB
    JobsDB --> JobStatus
```

**Ray Code Generation and Execution Flow**

**Code Generation Process:**

The `RayCodeGen` class builds a Python program string through method calls:

1. **`add_prologue()`**: Imports `job_lib`, initializes status tracking, and sets job to `SETTING_UP`.
2. **`add_gang_scheduling_placement_group_and_setup()`**: Creates Ray placement group reserving `num_nodes` worth of resources, blocks until resources are available, and transitions job to `RUNNING`.
3. **`add_ray_task()`**: Defines `@ray.remote` decorated function that runs bash commands via `log_lib.run_bash_command_with_log()`, assigning node ranks and IPs.
4. **`add_epilogue()`**: Collects task results and updates job status to `SUCCEEDED` or `FAILED`.

**Gang Scheduling:**

Ray placement groups ensure all `num_nodes` are provisioned before execution starts. The generated code creates a placement group with bundle specifications matching the task's resource requirements. This prevents partial cluster provisioning and ensures tasks have exclusive access to reserved resources.

Sources: [sky/backends/cloud_vm_ray_backend.py:450-801](), [sky/skylet/log_lib.py:159-308](), [sky/skylet/job_lib.py:156-259]()

## Remote Job Management

The `job_lib` module provides persistent job management on remote clusters through a SQLite database and job scheduler, operating independently of client connections.

```mermaid
graph TB
    subgraph "Job Database Schema"
        jobs_table["jobs table<br/>Primary: job_id"]
        job_columns["job_id, job_name, username, submitted_at,<br/>status, run_timestamp, start_at, end_at,<br/>resources, pid, log_dir, metadata"]
        pending_jobs["pending_jobs table<br/>Queue for unscheduled jobs"]
    end
    
    subgraph "Job Lifecycle Functions"
        submit["submit()<br/>Insert INIT job"]
        set_status["set_status()<br/>Update job status"]
        update_status["update_status()<br/>Refresh from process state"]
    end
    
    subgraph "Job Status State Machine"
        INIT["JobStatus.INIT<br/>Job created, pid=0"]
        PENDING["JobStatus.PENDING<br/>Queued for resources"]
        SETTING_UP["JobStatus.SETTING_UP<br/>Running setup"]
        RUNNING["JobStatus.RUNNING<br/>Executing task"]
        SUCCEEDED["JobStatus.SUCCEEDED<br/>Completed successfully"]
        FAILED["JobStatus.FAILED<br/>Task failed"]
    end
    
    subgraph "Process Management"
        ProcessPID["pid: int<br/>Stored in jobs table"]
    end
    
    jobs_table --> job_columns
    jobs_table --> pending_jobs
    
    submit --> INIT
    INIT --> PENDING
    PENDING --> SETTING_UP
    SETTING_UP --> RUNNING
    RUNNING --> SUCCEEDED
    RUNNING --> FAILED
    
    set_status --> jobs_table
    update_status --> jobs_table
```

**Job Database and Lifecycle Management**

**Database Schema:**

The `jobs` table at [sky/skylet/job_lib.py:94-107]() tracks:

| Column | Type | Purpose |
|--------|------|---------|
| `job_id` | INTEGER PRIMARY KEY | Auto-incrementing job ID |
| `status` | TEXT | Current JobStatus value |
| `pid` | INTEGER | Driver process PID (0 if not started, >0 if started) |
| `log_dir` | TEXT | Path to log directory |
| `submitted_at` | FLOAT | Job submission timestamp |
| `start_at` | FLOAT | Timestamp when status became RUNNING |
| `end_at` | FLOAT | Timestamp when job terminated |

**Status Tracking:**

- `set_status()`: Updates job status in database with file-based locking.
- `update_status()`: Refreshes job status from actual process state (checks if PID alive, reads exit codes, etc.).
- Status transitions follow `JobStatus` enum values at [sky/skylet/job_lib.py:156-259]().

Sources: [sky/skylet/job_lib.py:55-127](), [sky/skylet/job_lib.py:156-259](), [sky/skylet/job_lib.py:439-587]()

## Cloud Provisioning and Templates

SkyPilot uses cloud-neutral VM provisioners and Jinja2 templates to manage infrastructure across different cloud providers.

```mermaid
graph LR
    subgraph "Provisioning System"
        RetryingVmProvisioner["RetryingVmProvisioner<br/>sky/backends/cloud_vm_ray_backend.py"]
        bulk_provision["bulk_provision()<br/>sky/provision/provisioner.py"]
        bootstrap_instances["provision.bootstrap_instances()"]
        run_instances["provision.run_instances()"]
    end
    
    subgraph "Template System"
        RayConfig["Ray Cluster YAML<br/>Jinja2 Templates"]
        AWSTemplate["aws-ray.yml.j2"]
        GCPTemplate["gcp-ray.yml.j2"]
    end
    
    subgraph "State Management"
        GlobalUserState["global_user_state.py<br/>SQLite Cluster State"]
        add_cluster["add_cluster()"]
        set_cluster_status["set_cluster_status()"]
    end
    
    RetryingVmProvisioner --> bulk_provision
    bulk_provision --> bootstrap_instances
    bulk_provision --> run_instances
    run_instances --> GlobalUserState
    GlobalUserState --> add_cluster
    GlobalUserState --> set_cluster_status
```

**Provisioning and State Management**

The `bulk_provision` function in [sky/provision/provisioner.py:128-138]() orchestrates the launch of instances. It handles:
- **Bootstrapping**: Resolving cloud-specific configurations from templates.
- **Instance Launch**: Calling `run_instances` to trigger the cloud provider API [sky/provision/provisioner.py:78-82]().
- **State Synchronization**: Updating `global_user_state.py` to reflect the cluster's existence and status (e.g., `INIT`, `UP`, `STOPPED`).

The `global_user_state` database at [sky/global_user_state.py:91-140]() defines the `cluster_table` schema, which acts as the source of truth for all clusters managed by the current user, storing handles, resource metadata, and autostop configurations.

Sources: [sky/provision/provisioner.py:128-138](), [sky/global_user_state.py:91-140](), [sky/backends/cloud_vm_ray_backend.py:728-861]()

---

